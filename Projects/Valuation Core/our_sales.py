#!/usr/bin/env python3
"""
our_sales.py — "What do WE actually sell this for?"  (Valuation Core, built 2026-11-30)
====================================================================================

WHY THIS EXISTS
---------------
The pawn walk graded intake against eBay ACTIVE listings x0.88 and took the LOWER of
that and a thin internal comp. Preston's notes on the 11/23-11/28 walks showed the
result: a DeWalt DCG413 grinder valued at $35 (we have sold two for $95), a Kobalt
KXNA 224B-03 nailer at $40 (we sold one for $120), an HP 14-DQ laptop at $57 (we sell
them for $85-130). Every one of those "overpays" was a correct loan. Preston prices the
way the stores price: what a pre-owned one sells for on OUR counter. So does Joshua's
margin target (50% of what we sell it for).

The Bravo Warehouse now holds every item we sold in 2026 (item_master, with Bravo's own
MANUFACTURER and MODEL fields) plus the daily sold feed back to 5/2025 (item_sales).
This module turns that into the first, most trusted valuation source:

    est value = recency-weighted median of what we actually got (sold price, after
                discount) for the same model, across all five stores.

MATCH TIERS (most specific wins; confidence decides whether the walk may flag)
  model   same brand + same model key (DCG413 = DCG413B: a trailing 1-2 letter suffix
          is Bravo's bare-tool / colour code)          n>=2 high, n=1 medium
  family  same brand + same category + model keys share a 5+ character prefix
          (14-DQ0760DX ~ 14-DQ0054DX)                  n>=3 medium, else low
  brand   same brand + same category                    low  (shown, never flags)

GUARDS
  * Gun vs non-gun never cross (a pistol never comps against its magazine).
  * Accessory categories (Magazine, Battery, Charger, Holster, Parts...) only comp
    against accessory categories.
  * Sales at under 25% of the tag or under $3 are transfers/give-aways — dropped.
  * Read-only on the warehouse. Fails soft: no database -> every call returns None and
    the caller falls back to its old sources.

DIAMONDS
  diamond_value(desc, category) compares a diamond piece with total diamond weight
  >= 0.25 ct against our own sales of the same Bravo category within a carat band.
  Preston: melt is what he approves against "except where quality diamonds are
  involved" (KB approval-form-melt-vs-resale). Callers keep melt as the floor.

CLI
  python3 our_sales.py "DEWALT MODEL DCG413" "Disc Grinder"
  python3 our_sales.py --diamond "1.8DWT 14K-Y/G, 1-MARQUISE CUT DIAMOND 1.01CTW" "Lady's Diamond Solitaire Ring"
"""
from __future__ import annotations
import os, re, sys, sqlite3, datetime, statistics

_HERE = os.path.dirname(os.path.abspath(__file__))
_DB_CANDIDATES = [
    os.environ.get("VP_WAREHOUSE_DB", ""),
    os.path.join(os.path.dirname(_HERE), "Bravo Warehouse", "bravo_warehouse.sqlite"),
    "/Users/joshuadavis/Documents/Claude/Projects/Bravo Warehouse/bravo_warehouse.sqlite",
]

HALF_LIFE_FAST = 182.0     # electronics / tools: ~6 months
HALF_LIFE_SLOW = 365.0
_FAST_RE = re.compile(r'\b(TV|LAPTOP|NETBOOK|TABLET|PHONE|CONSOLE|PLAYSTATION|XBOX|SWITCH|CAMERA|'
                      r'COMPUTER|MONITOR|DRONE|SPEAKER|HEADPHONE|SMART|DRILL|DRIVER|WRENCH|SAW|'
                      r'GRINDER|SANDER|NAILER|TRIMMER|BLOWER|MOWER|TOOL)', re.I)

GUN_CAT_RE = re.compile(r'PISTOL|RIFLE|SHOTGUN|REVOLVER|BLACK POWDER|MUZZLE|FIREARM|DERRINGER|'
                        r'RECEIVER - FIREARM|AR-?15', re.I)
ACC_CAT_RE = re.compile(r'MAGAZINE|HOLSTER|ACCESSOR|PART|BATTER|CHARGER|BIT|BLADE|AMMUNITION|AMMO|'
                        r'SCOPE|OPTIC|SIGHT|CASE|GAME\b|GAMES|CONTROLLER|CABLE|ATTACHMENT|STRAP|BAND\b|'
                        r'CHAIN SAW CHAIN|BAR\b|COVER|MOUNT', re.I)

_UNIT_TOK = re.compile(r'^\d+(?:\.\d+)?(?:MM|GA|GAUGE|LR|WMR|V|VOLT|VOLTS|TB|GB|MB|IN|INCH|OZ|LB|LBS|W|WATT|'
                       r'MAH|AH|CC|HP|FT|K|KG|G|DWT|CTW|CT|PSI|AMP|A|RPM|GALLON|GAL|QT|MP|HZ|P|X)$')
_JUNK_MODEL = {"", "NONE", "NA", "N/A", "UNKNOWN", "UNK", "OTHER", "MISC", "GENERIC", "VARIOUS", "NO MODEL"}


def _alnum(s: str) -> str:
    return re.sub(r'[^A-Z0-9]', '', (s or '').upper())


def brand_key(s: str) -> str:
    """'SMITH & WESSON' -> 'SMITHW'; 'HEWLETT PACKARD' -> 'HEWLET'. First 6 alnum chars."""
    return _alnum(s)[:6]


def _model_tokens(text: str) -> list[str]:
    """Model-ish keys inside free text: digit-bearing tokens >= 3 chars that are not units/calibers."""
    out = []
    for raw in re.split(r'[\s,/()]+', (text or '').upper()):
        t = raw.strip('.-*"\'')
        if not t or not any(ch.isdigit() for ch in t):
            continue
        if _UNIT_TOK.match(t) or re.match(r'^\d{1,2}(?:\.\d+)?$', t):
            continue
        k = _alnum(t)
        if len(k) >= 3 and not re.fullmatch(r'(19|20)\d\d', k):
            out.append(k)
    return out


def model_keys_from_model_field(model: str) -> list[str]:
    """Model keys, best first. 'SD9 VE' -> SD9VE, SD9 · 'HP LAPTOP 14-DQ0760DX' -> 14DQ0760DX, ...
    A plain word in the text ('LAPTOP', 'WEEDEATER', 'DIVER') makes the glued-together key
    useless as a lead key, so digit tokens lead and the glued key goes last."""
    m = (model or '').upper().strip()
    if m in _JUNK_MODEL:
        return []

    def ok(k):
        return 3 <= len(k) <= 24 and any(ch.isdigit() for ch in k)

    def wordy(t):
        return any(w.isalpha() and len(w) >= 3 for w in re.split(r'[\s\-]+', t))

    lead, tail = [], []
    whole = _alnum(m)
    (tail if wordy(m) else lead).append(whole)
    for part in re.split(r'[/,]', m):                       # 'DCS356/DCF787/DCD777'
        p = _alnum(part)
        (tail if wordy(part) else lead).append(p)
    lead += _model_tokens(m)
    out = []
    for k in lead + tail:
        if ok(k) and k not in out:
            out.append(k)
    return out


def parse_intake(desc: str) -> tuple[str, list[str]]:
    """Bravo intake writes 'BRAND MODEL model text, SERIAL NUMBER ..., ...'.
    Returns (brand_key, model keys, best first)."""
    d = (desc or '').upper()
    head = re.split(r',', d, 1)[0]
    head = re.sub(r'\bSERIAL\s*(NUMBER|NO\.?|#)?\s*[A-Z0-9-]*', ' ', head)
    if ' MODEL ' in f' {head} ':
        brand, model = re.split(r'\bMODEL\b', head, 1)
    else:
        parts = head.split()
        brand, model = (parts[0] if parts else ''), ' '.join(parts[1:])
    model = re.sub(r'\s+-\s+.*$', '', model).strip()     # 'DCB606 - FLEXVOLT 20V/60V ...' -> 'DCB606'
    keys = model_keys_from_model_field(model)
    return brand_key(brand), keys


def _same_model(a: str, b: str) -> bool:
    if a == b:
        return True
    s, l = (a, b) if len(a) <= len(b) else (b, a)
    return len(s) >= 3 and l.startswith(s) and len(l) - len(s) <= 2 and l[len(s):].isalpha()


def _strong(k: str) -> bool:
    has_d = any(ch.isdigit() for ch in k)
    has_a = any(ch.isalpha() for ch in k)
    return (has_d and has_a and len(k) >= 4) or (k.isdigit() and len(k) >= 5)


def _family(a: str, b: str) -> bool:
    """Same model line: a shared prefix of 5+ chars covering half the shorter key AND the whole
    first run of digits (14DQ0760DX ~ 14DQ0054DX yes; QUEST3512GB ~ QUEST2128GB no)."""
    n = _lcp(a, b)
    if n < 5 or n < 0.5 * min(len(a), len(b)):
        return False
    m = re.search(r'\d+', a if len(a) <= len(b) else b)
    return bool(m) and m.end() <= n


def _lcp(a: str, b: str) -> int:
    n = 0
    for x, y in zip(a, b):
        if x != y:
            break
        n += 1
    return n


def _wmedian(pairs):
    """pairs: [(value, weight)] -> weighted median."""
    pairs = sorted(pairs)
    tot = sum(w for _, w in pairs)
    acc = 0.0
    for v, w in pairs:
        acc += w
        if acc >= tot / 2.0:
            return v
    return pairs[-1][0]


class OurSales:
    def __init__(self, ref_date: datetime.date | None = None, db_path: str | None = None,
                 exclude_after: datetime.date | None = None):
        self.ref = ref_date or datetime.date.today()
        self.exclude_after = exclude_after or self.ref   # never use sales on/after the graded day
        self.db = None
        self.rows: list[dict] = []
        self.by_key: dict[str, list[int]] = {}
        self.by_brand_cat: dict[tuple, list[int]] = {}
        self.ok = False
        for p in ([db_path] if db_path else []) + _DB_CANDIDATES:
            if p and os.path.exists(p):
                self.db = p
                break
        if self.db:
            try:
                self._load()
                self.ok = bool(self.rows)
            except Exception as ex:                          # fail soft
                self.error = str(ex)
                self.ok = False

    # ── load ───────────────────────────────────────────────────────────────────
    def _load(self):
        con = sqlite3.connect(f"file:{self.db}?mode=ro", uri=True)
        seen = set()
        cut = self.exclude_after.isoformat()
        q1 = ("select store,item_no,status_date,category,description,manufacturer,model,price,last_sold_price "
              "from item_master where status='SOLD' and last_sold_price>0 and status_date < ?")
        for st, no, dt, cat, desc, mfr, model, tag, sold in con.execute(q1, (cut,)):
            k = (st, no, dt)
            if k in seen:
                continue
            seen.add(k)
            keys = model_keys_from_model_field(model) or _model_tokens(desc)
            self._add(st, dt, cat, desc, brand_key(mfr or (desc or '').split(' ')[0]), keys, tag, sold)
        q2 = ("select store,item_no,sold_date,category,description,tag_price,sold_price from item_sales "
              "where sold_price>0 and sold_date < ?")
        for st, no, dt, cat, desc, tag, sold in con.execute(q2, (cut,)):
            k = (st, no, dt)
            if k in seen:
                continue
            seen.add(k)
            words = (desc or '').upper().split()
            b = brand_key(' '.join(words[:2])) if words and len(words[0]) <= 3 else brand_key(words[0] if words else '')
            self._add(st, dt, cat, desc, b, _model_tokens(desc), tag, sold)
        con.close()

    def _add(self, store, date, cat, desc, brand, keys, tag, sold):
        try:
            sold = float(sold or 0); tag = float(tag or 0)
        except Exception:
            return
        if sold < 3 or (tag and sold < 0.25 * tag):
            return
        try:
            age = (self.ref - datetime.date.fromisoformat(str(date)[:10])).days
        except Exception:
            age = 400
        i = len(self.rows)
        self.rows.append({"store": store, "date": str(date)[:10], "cat": (cat or '').strip(),
                          "desc": desc or '', "dk": _alnum(desc), "brand": brand, "keys": keys, "tag": tag,
                          "sold": sold, "age": max(age, 0)})
        for k in set(keys):
            self.by_key.setdefault(k, []).append(i)
        if brand and cat:
            self.by_brand_cat.setdefault((brand, cat.strip().upper()), []).append(i)

    # ── guards ─────────────────────────────────────────────────────────────────
    @staticmethod
    def _compatible(q_cat: str, c_cat: str) -> bool:
        qg, cg = bool(GUN_CAT_RE.search(q_cat or '')), bool(GUN_CAT_RE.search(c_cat or ''))
        if qg != cg:
            return False
        qa, ca = bool(ACC_CAT_RE.search(q_cat or '')), bool(ACC_CAT_RE.search(c_cat or ''))
        return qa == ca

    @staticmethod
    def _brand_ok(brand: str, row: dict, keys: list[str]) -> bool:
        """The comp must really be this item: its brand matches (or the key is long enough to be
        brand-unique) AND its own description names the brand or the model. Bravo stock numbers
        get reused — WAY sold guitar strings filed under model DCB206."""
        if brand and row["brand"] and row["brand"] != brand and not any(len(k) >= 6 for k in keys):
            return False
        dk = row.get("dk") or ""
        if not dk:
            return True
        return (bool(brand) and brand[:5] in dk) or any(k in dk for k in keys if len(k) >= 4) \
            or any(k[:len(k) - 1] in dk for k in keys if len(k) >= 5)

    def _stats(self, idx: list[int], desc: str, category: str, tier: str) -> dict:
        hl = HALF_LIFE_FAST if _FAST_RE.search(f"{desc} {category}") else HALF_LIFE_SLOW
        rs = [self.rows[i] for i in idx]
        pairs = [(r["sold"], 0.5 ** (r["age"] / hl)) for r in rs]
        vals = sorted(r["sold"] for r in rs)
        tags = [r["tag"] for r in rs if r["tag"]]
        n = len(rs)
        med = _wmedian(pairs)
        lo = vals[max(0, int(round(0.25 * (n - 1))))]
        hi = vals[min(n - 1, int(round(0.75 * (n - 1))))]
        cv = (statistics.pstdev(vals) / statistics.mean(vals)) if n >= 2 and statistics.mean(vals) else None
        recent = sorted(rs, key=lambda r: r["date"], reverse=True)[:4]
        return {"value": round(med, 2), "n": n, "tier": tier, "low": round(lo, 2), "high": round(hi, 2),
                "cv": round(cv, 3) if cv is not None else None,
                "tag_median": round(statistics.median(tags), 2) if tags else None,
                "last_date": recent[0]["date"] if recent else None,
                "examples": [f"{r['store']} {r['date']} ${r['sold']:,.0f}" for r in recent]}

    # ── main lookup ────────────────────────────────────────────────────────────
    def value(self, desc: str, category: str) -> dict | None:
        """None = no opinion. Otherwise {value, n, tier, conf, low, high, tag_median, examples, basis}."""
        if not self.ok:
            return None
        brand, keys = parse_intake(desc)
        if not keys:
            return None
        cat_u = (category or '').strip().upper()

        # tier 1: same model. A key is "strong" when it can identify a model on its own
        # (letters+digits, 4+ chars, or 5+ digits). 'M20' or '45' never match alone.
        strong = [k for k in keys if _strong(k)] or keys[:1]
        hit: set[int] = set()
        for k in strong:
            hit.update(self.by_key.get(k, []))
            for kk, ids in self._keys_with_prefix(k[:3]):
                if _same_model(k, kk):
                    hit.update(ids)
        model_ids = [i for i in hit
                     if self._brand_ok(brand, self.rows[i], strong)
                     and self._compatible(category, self.rows[i]["cat"])
                     and any(_same_model(k, rk) for k in strong for rk in self.rows[i]["keys"])]
        # prefer the same Bravo category when the model matched across categories
        same_cat = [i for i in model_ids if self.rows[i]["cat"].upper() == cat_u]
        if same_cat:
            model_ids = same_cat
        if model_ids:
            st = self._stats(model_ids, desc, category, "model")
            st["conf"] = "high" if st["n"] >= 2 else "medium"
            st["basis"] = f"our sales, same model (n={st['n']})"
            if st["n"] == 1 and brand:
                # one sale can be a clearance or a damaged unit: if it sits far below what this
                # brand sells for in this category, show it but do not let it flag on its own.
                bc = [i for i in self.by_brand_cat.get((brand, cat_u), [])
                      if self._compatible(category, self.rows[i]["cat"])]
                if len(bc) >= 5:
                    bmed = statistics.median(self.rows[i]["sold"] for i in bc)
                    if st["value"] < 0.5 * bmed:
                        st["conf"] = "low"
                        st["basis"] += f"; single sale far below brand median ${bmed:,.0f}"
            return st

        # tier 2: family (same brand + same category, 5+ char shared model prefix)
        k0 = strong[0] if strong else keys[0]
        if len(k0) >= 5 and brand:
            fam = [i for i in self.by_brand_cat.get((brand, cat_u), [])
                   if self._brand_ok(brand, self.rows[i], strong)
                   and any(_family(k0, rk) for rk in self.rows[i]["keys"])]
            if fam:
                st = self._stats(fam, desc, category, "family")
                tight = st["cv"] is not None and st["cv"] <= 0.45
                st["conf"] = "medium" if (st["n"] >= 3 and tight) else "low"
                st["basis"] = f"our sales, same model family (n={st['n']})"
                return st

        # tier 3: brand + category (display only)
        bc = self.by_brand_cat.get((brand, cat_u), []) if brand else []
        if len(bc) >= 3:
            st = self._stats(bc, desc, category, "brand")
            st["conf"] = "low"
            st["basis"] = f"our sales, same brand+category (n={st['n']})"
            return st
        return None

    def _keys_with_prefix(self, p: str):
        if not hasattr(self, "_pfx"):
            self._pfx: dict[str, list[str]] = {}
            for k in self.by_key:
                self._pfx.setdefault(k[:3], []).append(k)
        for k in self._pfx.get(p, []):
            yield k, self.by_key[k]

    # ── diamonds ───────────────────────────────────────────────────────────────
    _CTW = re.compile(r'(?:(\d+)\s*-\s*[A-Z ]*?DIAMONDS?\s+|(\d+)\s*DIAS?\s+)?(\d*\.\d+|\d+(?:\.\d+)?)\s*CTW', re.I)

    @staticmethod
    def diamond_ctw(desc: str) -> tuple[float, float]:
        """(total diamond ctw, largest single-stone ctw estimate) from an intake description.
        Intake: '1-EMERALD CUT DIAMOND 0.20CTW, 32-ROUND BRILLIANT CUT DIAMOND 0.32CTW'."""
        d = (desc or '').upper()
        tot, big = 0.0, 0.0
        for seg in d.split(','):
            m = re.search(r'(\d+)\s*-\s*[A-Z \-]*?DIAMOND[S]?\s+(\d*\.?\d+)\s*CTW', seg)
            if m:
                cnt, ct = int(m.group(1)), float(m.group(2))
                tot += ct
                big = max(big, ct / max(cnt, 1))
        return round(tot, 3), round(big, 3)

    @staticmethod
    def _sale_ctw(desc: str) -> float | None:
        m = re.search(r'(\d*\.\d+|\d+(?:\.\d+)?)\s*CTW', (desc or '').upper())
        return float(m.group(1)) if m else None

    def diamond_value(self, desc: str, category: str) -> dict | None:
        if not self.ok:
            return None
        tot, big = self.diamond_ctw(desc)
        if tot <= 0:
            return None
        cat_u = (category or '').strip().upper()
        silver = 'SILVER' in cat_u or 'SILV' in (desc or '').upper()

        def pool(cat_pred, lo, hi):
            out = []
            for i, r in enumerate(self.rows):
                c = r["cat"].upper()
                if 'DIAMOND' not in c or ('SILVER' in c) != silver or not cat_pred(c):
                    continue
                ct = self._sale_ctw(r["desc"])
                if ct is None or not (lo <= ct <= hi):
                    continue
                out.append(i)
            return out

        ids = pool(lambda c: c == cat_u, tot * 0.75, tot * 1.35)
        tier = "diamond-cat"
        if len(ids) < 3:
            kind = 'RING' if 'RING' in cat_u else ('NECKLACE' if 'NECKLACE' in cat_u else
                   ('EARRING' if 'EARRING' in cat_u else ('BRACELET' if 'BRACELET' in cat_u else
                   ('PENDANT' if 'PENDANT' in cat_u else ''))))
            if kind:
                ids = pool(lambda c: kind in c, tot * 0.75, tot * 1.35)
                tier = "diamond-type"
        if not ids:
            return None
        st = self._stats(ids, desc, category, tier)
        st["conf"] = "medium" if st["n"] >= 3 else "low"
        st["basis"] = f"our diamond sales, {tot:.2f}ct band (n={st['n']})"
        st["ctw"], st["largest_stone"] = tot, big
        return st


_SINGLETON: dict = {}


def get(ref_date: datetime.date | None = None) -> OurSales:
    key = (ref_date or datetime.date.today()).isoformat()
    if key not in _SINGLETON:
        _SINGLETON.clear()
        _SINGLETON[key] = OurSales(ref_date=ref_date)
    return _SINGLETON[key]


if __name__ == "__main__":
    a = sys.argv[1:]
    os_ = OurSales()
    print(f"db={os_.db} ok={os_.ok} rows={len(os_.rows):,} keys={len(os_.by_key):,}")
    if a and a[0] == "--diamond":
        print(os_.diamond_ctw(a[1]), os_.diamond_value(a[1], a[2] if len(a) > 2 else ""))
    elif a:
        print(parse_intake(a[0]))
        print(os_.value(a[0], a[1] if len(a) > 1 else ""))
