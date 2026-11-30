#!/usr/bin/env python3
"""vp_dashboard_build.py — builds the data behind the Valley Pawn Dashboard app (built 2026-11-29, Joshua:
"we still need a better way to view our data ... do it on my computer, do not change anything in Slack").

READ ONLY everywhere. Never posts, never edits a report, never touches Bravo. Sources:
  1. Bravo Warehouse/bravo_warehouse.sqlite   -> monthly + month-to-date money by store (End of Month reports),
                                                 inventory on hand
  2. Sold Margin Review / Discount Outlier Review / Pawn Walks  daily/*summary.json + *.xlsx
                                              -> daily scoreboard, trends and every flagged item
  3. The reports themselves, as published (read from the report channels; nothing is written back)
                                              -> the library: every report, with history
Output: <out>/data.js  (window.VPD = {...}) written atomically. The page (index.html) only reads it.

    vp_dashboard_build.py [--out DIR] [--no-archive] [--backfill]
State: Valley Pawn OS/fleet/state/vp_dashboard/   (xlsx cache, report archive, last pull times)
A section that fails keeps its previous data (never blanks the page) and is listed in build.json.
"""
import datetime as dt
import glob
import json
import os
import re
import sqlite3
import sys
import time

HOME = os.path.expanduser("~")
PROJ = os.path.join(HOME, "Documents/Claude/Projects")
OS_DIR = os.path.join(PROJ, "Valley Pawn OS")
STATE = os.path.join(OS_DIR, "fleet/state/vp_dashboard")
ARCH = os.path.join(STATE, "archive")
WH = os.path.join(PROJ, "Bravo Warehouse/bravo_warehouse.sqlite")
STORES = ["CUL", "HAR", "LEX", "ROA", "WAY"]
NAMES = {"CUL": "Culpeper", "HAR": "Harrisonburg", "LEX": "Lexington", "ROA": "Roanoke", "WAY": "Waynesboro"}
JOSHUA = "U03BB52MDSA"
DAYS_DAILY = 150      # days of daily history in the page
DAYS_FLAGS = 21       # days of item-level flags in the page
DAYS_LIBRARY = 120    # days of report history in the page

# report channel -> page area. Anything not listed lands in "More".
AREAS = [
    ("daily", "Daily operations", ["pawn-walks", "sold-review", "discount-review", "items-to-price", "jewlery-counts",
                                   "daily-funds-reconcilation", "basics", "general", "chekkit-messages-missed",
                                   "voicemails-calls-missed", "items-to-markdown", "deal-of-the-week"]),
    ("weekly", "Scoreboard", ["store-performance", "employee-performance", "layaway-review", "aged-inventory-review",
                              "first-payment-default", "ffl-transfer-performance", "weekly-returns-summary",
                              "scrap-rankings", "new-customers", "mobilepawn-participation", "ebay-performance", "loan-review",
                              "monthly-gun-audit", "google-reviews"]),
    ("marketing", "Marketing", ["website", "email-campiagns", "social-media", "blog-posts", "ai-marketing",
                                "chekkit-updates", "vp-studio-queue"]),
    ("leadership", "Leadership", ["ceo-briefs", "company-performance", "timekeeping-summary", "bonus-goals",
                                  "registered-agent", "airbnb", "dm-joshua"]),
]
EXTRA_CHANNELS = {"timekeeping-summary": "C0AN6TNA4ES", "bonus-goals": "C04TXF0KGNL"}
# notices Joshua has said he does not want to see (2026-11-16) — never shown in the library
DROP_TITLES = ("Shop refreshed", "Retail page deals refreshed", "Asset recovery artifact refreshed")

errors = []


def note(section, e):
    errors.append({"section": section, "error": str(e)[:300]})
    sys.stderr.write("[%s] %s\n" % (section, e))


def jload(p, default=None):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def jdump(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, p)


def r2(x):
    return None if x is None else round(float(x), 2)


# ───────────────────────────────────────────────────────────── 1. money by month (End of Month reports)
def money():
    con = sqlite3.connect("file:%s?mode=ro&immutable=1" % WH.replace(" ", "%20"), uri=True)
    con.row_factory = sqlite3.Row
    rows = con.execute("select * from eom_report").fetchall()
    best = {}
    for r in rows:
        d1, d2 = r["d1"], r["d2"]
        if not d1 or not d2 or d1[:7] != d2[:7] or d1[8:] != "01" or r["store"] not in STORES:
            continue          # only windows that start on the 1st and stay inside one month
        key = (r["store"], d1[:7])
        cur = best.get(key)
        rank = (1 if r["full_month"] else 0, d2, r["pulled"] or "")
        if cur is None or rank > cur[0]:
            best[key] = (rank, r)
    months = {}
    for (store, m), (_rk, r) in best.items():
        def g(k):
            try:
                return float(r[k] or 0)
            except Exception:
                return 0.0
        pawn = g("instore_interest") + g("instore_fees") + g("instore_misc")
        months.setdefault(m, {})[store] = {
            "through": r["d2"], "full": bool(r["full_month"]),
            "net": r2(g("sales_profit") + pawn),          # = "net revenue" in the CEO scorecard / bonus history
            "sales": r2(g("sales_total")), "sales_profit": r2(g("sales_profit")), "pawn_income": r2(pawn),
            "new_loans": r2(g("new_loans_amt")), "new_loans_n": int(g("new_loans_n")),
            "buys": r2(g("buys_amt")), "buys_n": int(g("buys_n")),
            "redeemed": r2(g("redemptions_principal")), "loan_bal": r2(g("loan_end")), "inv_cost": r2(g("inv_end")),
        }
    inv = {}
    try:
        snap = con.execute("select max(snap_date) from inventory_snapshot").fetchone()[0]
        for s, n, c, p in con.execute("select store,count(*),sum(cost),sum(price) from inventory_snapshot "
                                      "where snap_date=? and status='INVENTORY' group by 1", (snap,)):
            inv[s] = {"items": n, "cost": r2(c), "price": r2(p)}
        inv = {"as_of": snap, "stores": inv}
    except Exception as e:
        note("inventory", e)
    built = None
    try:
        built = con.execute("select built_at from build_info").fetchone()[0]
    except Exception:
        pass
    con.close()
    # self-check against the figures the bonus program / CEO scorecard already published
    check = []
    hist = jload(os.path.join(PROJ, "Bonus Program/data/history.json"), {}) or {}
    for m, per in hist.items():      # a month with no End of Month file on disk: use the published net revenue
        for s in STORES:
            v = (per or {}).get(s) or {}
            have = months.get(m, {}).get(s)
            stale_partial = have is not None and not have["full"] and m < dt.date.today().strftime("%Y-%m")
            if v.get("net_revenue") is not None and (have is None or stale_partial) and re.match(r"^\d{4}-\d{2}$", m):
                months.setdefault(m, {})[s] = {"through": m + "-28", "full": True, "net": r2(v["net_revenue"]), "net_only": True}
    for m in sorted(hist)[-3:]:
        for s in STORES:
            a = ((hist.get(m) or {}).get(s) or {}).get("net_revenue")
            b = ((months.get(m) or {}).get(s) or {}).get("net")
            if a is not None and b is not None and months[m][s]["full"] and not months[m][s].get("net_only"):
                check.append({"month": m, "store": s, "published": r2(a), "dashboard": b, "ok": abs(a - b) < 1.0})
    return {"months": months, "inventory": inv, "warehouse_built": built, "check": check}


# ───────────────────────────────────────────────────────────── 2. daily reviews
def _xlsx_rows(path, sheet_word, header_first="Store"):
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        ws = next((w for w in wb.worksheets if sheet_word.lower() in w.title.lower()), None)
        if ws is None:
            return []
        hdr, out = None, []
        for row in ws.iter_rows(values_only=True):
            if hdr is None:
                if row and row[0] == header_first:
                    hdr = [str(c) if c is not None else "" for c in row]
                continue
            if not row or row[0] not in STORES:
                if hdr and (not row or all(c is None for c in row)):
                    continue
                if hdr and row and row[0] not in STORES:
                    break          # a second table (totals / notes) starts here
                continue
            out.append({hdr[i]: row[i] for i in range(min(len(hdr), len(row))) if hdr[i]})
        return out
    finally:
        wb.close()


def _f(v):
    try:
        return float(v)
    except Exception:
        return None


def daily():
    cache_p = os.path.join(STATE, "xlsx_cache.json")
    cache = jload(cache_p, {}) or {}
    cutoff = (dt.date.today() - dt.timedelta(days=DAYS_DAILY)).isoformat()
    flag_cut = (dt.date.today() - dt.timedelta(days=DAYS_FLAGS)).isoformat()
    kinds = [("sold", "Sold Margin Review/daily", "_sold_review"),
             ("discount", "Discount Outlier Review/daily", "_discount_review"),
             ("intake", "Pawn Walks/daily", "_intake_margin")]
    days = {}
    used = set()
    for kind, folder, stem in kinds:
        for sp in sorted(glob.glob(os.path.join(PROJ, folder, "*%s_summary.json" % stem))):
            day = os.path.basename(sp)[:10]
            if day < cutoff:
                continue
            s = jload(sp)
            if not s or not isinstance(s.get("stores"), dict) or not s["stores"]:
                continue
            xp = os.path.join(PROJ, folder, "%s%s.xlsx" % (day, stem))
            ck = "%s|%s" % (kind, day)
            ent = cache.get(ck)
            mt = os.path.getmtime(xp) if os.path.exists(xp) else 0
            if (not ent or ent.get("mt") != mt) and mt:
                ent = {"mt": mt, "flags": [], "money": {}}
                try:
                    if kind == "sold":
                        for r in _xlsx_rows(xp, "Items"):
                            c, p = _f(r.get("Cost")), _f(r.get("Sale Price"))
                            if p is None:
                                continue
                            m = ent["money"].setdefault(r["Store"], {"rev": 0.0, "profit": 0.0})
                            m["rev"] += p
                            m["profit"] += p - (c or 0.0)
                        for r in _xlsx_rows(xp, "Flags"):
                            ent["flags"].append({"store": r["Store"], "no": r.get("Ticket/Inv #"), "cat": r.get("Category"),
                                                 "desc": r.get("Description"), "cost": _f(r.get("Cost")),
                                                 "sale": _f(r.get("Sale Price")), "margin": _f(r.get("Margin")),
                                                 "days": r.get("Days On Shelf"), "crit": bool(r.get("Critical?"))})
                    elif kind == "discount":
                        for r in _xlsx_rows(xp, "Flags"):
                            ent["flags"].append({"store": r["Store"], "no": r.get("Item #"), "cat": r.get("Category"),
                                                 "desc": r.get("Description"), "ticket": _f(r.get("Ticket")),
                                                 "sale": _f(r.get("Sale")), "pct": _f(r.get("Discount %")),
                                                 "off": _f(r.get("Discount $")), "loss": bool(r.get("Into a Loss?"))})
                    else:
                        for r in _xlsx_rows(xp, "Flags"):
                            ent["flags"].append({"store": r["Store"], "no": r.get("Ticket"), "cat": r.get("Category"),
                                                 "desc": r.get("Description"), "who": r.get("Associate"),
                                                 "paid": _f(r.get("Cost Paid")), "value": _f(r.get("Est Value")),
                                                 "margin": _f(r.get("Margin")), "over": _f(r.get("Overpaid By"))})
                except Exception as e:
                    note("xlsx %s %s" % (kind, day), e)
                    ent = cache.get(ck) or ent
                cache[ck] = ent
            used.add(ck)
            d = days.setdefault(day, {})
            st = {}
            for code in STORES:
                v = s["stores"].get(code)
                if not v:
                    continue
                if kind == "sold":
                    mm = ((ent or {}).get("money") or {}).get(code) or {}
                    st[code] = {"items": v.get("items"), "margin": v.get("avg_margin"), "flags": v.get("flags", 0),
                                "crit": v.get("critical", 0), "rev": r2(mm.get("rev")), "profit": r2(mm.get("profit"))}
                elif kind == "discount":
                    st[code] = {"items": v.get("items"), "pct": v.get("wtd_avg_discount_pct"),
                                "off": r2(v.get("total_discount_dollars")), "flags": v.get("flags", 0),
                                "loss": v.get("into_loss", 0)}
                else:
                    st[code] = {"items": v.get("total_items"), "margin": v.get("avg_margin"), "flags": v.get("flags", 0)}
            blk = {"stores": st}
            if kind == "discount":
                blk["ytd"] = s.get("ytd_by_store")
                blk["ytd_total"] = s.get("ytd_total_discount_dollars")
            if day >= flag_cut and ent:
                blk["flag_rows"] = ent.get("flags") or []
            d[kind] = blk
    cache = {k: v for k, v in cache.items() if k in used}
    jdump(cache_p, cache)
    return days


# ───────────────────────────────────────────────────────────── 3. report library
def _channels():
    eo = jload(os.path.join(OS_DIR, "fleet/expected_outputs.json"), {}) or {}
    ch = {}
    for e in eo.get("entries", []):
        o, cid = e.get("output", ""), e.get("channel_id")
        m = re.match(r"slack:#([a-z0-9\-_]+)", o)
        if m and cid and cid[0] in "CG":
            mv = re.search(r"-> #([a-z0-9\-_]+)", str(e.get("_moved", "")))
            name = mv.group(1) if mv else m.group(1)
            if cid not in ch.values():
                ch.setdefault(name, cid)
    for n, cid in EXTRA_CHANNELS.items():
        if cid and cid not in ch.values():
            ch.setdefault(n, cid)
    for n, cid in (jload(os.path.join(STATE, "discovered_channels.json"), {}) or {}).items():
        if cid not in ch.values():
            ch.setdefault(n, cid)
    return ch


def _discover(vp_slack):
    """Names listed in AREAS that have no known id yet: ask Slack which channels the bot is in (read-only).
    Also the bot's own DM with Joshua (flag notes, weekly digests). Any refusal is simply skipped."""
    found = jload(os.path.join(STATE, "discovered_channels.json"), {}) or {}
    want = {n for _k, _l, names in AREAS for n in names} - set(_channels())
    try:
        cur = None
        for _ in range(6):
            p = {"types": "public_channel,private_channel", "limit": 200, "exclude_archived": "true"}
            if cur:
                p["cursor"] = cur
            r = vp_slack.call("users.conversations", params=p)
            if not r.get("ok"):
                break
            for c in r.get("channels", []):
                if c.get("name") in want:
                    found[c["name"]] = c["id"]
            cur = (r.get("response_metadata") or {}).get("next_cursor")
            if not cur:
                break
    except Exception:
        pass
    try:
        dm = vp_slack.dm_channel(JOSHUA)
        if dm:
            found["dm-joshua"] = dm
    except BaseException:
        pass
    jdump(os.path.join(STATE, "discovered_channels.json"), found)


def _is_report(m):
    if m.get("subtype") in ("channel_join", "channel_leave", "channel_topic", "channel_purpose", "channel_name",
                            "pinned_item", "bot_add", "bot_remove", "channel_archive", "tombstone"):
        return False
    text = m.get("text") or ""
    if len(text.strip()) < 80:
        return False
    if m.get("bot_id") or m.get("subtype") == "bot_message" or m.get("app_id"):
        return True
    return m.get("user") == JOSHUA and "Sent using" in text[-60:]


def archive(backfill=False):
    """Append new report posts per channel to STATE/archive/<name>.jsonl. Read-only on Slack."""
    sys.path.insert(0, os.path.join(OS_DIR, "bin"))
    import vp_slack
    os.makedirs(ARCH, exist_ok=True)
    _discover(vp_slack)
    st_p = os.path.join(STATE, "archive_state.json")
    st = jload(st_p, {}) or {}
    now = time.time()
    floor = now - 200 * 86400
    for name, cid in sorted(_channels().items()):
        cs = st.setdefault(name, {"id": cid, "last_ts": "0", "pulled": 0, "filled": False})
        cs["id"] = cid
        need_fill = backfill or not cs.get("filled")
        if not need_fill and now - cs.get("pulled", 0) < 50 * 60:
            continue
        got, cursor, pages = [], None, 0
        last_ts = float(cs.get("last_ts") or 0)
        try:
            while pages < (12 if need_fill else 2):
                p = {"channel": cid, "limit": 200}
                if cursor:
                    p["cursor"] = cursor
                r = vp_slack.call("conversations.history", params=p)
                if not r.get("ok"):
                    raise RuntimeError(r.get("error"))
                pages += 1
                msgs = r.get("messages", [])
                got += msgs
                oldest = min([float(m.get("ts", 0)) for m in msgs] or [0])
                cursor = (r.get("response_metadata") or {}).get("next_cursor")
                if not cursor or not msgs:
                    break
                if need_fill and oldest < floor:
                    break
                if not need_fill and oldest <= last_ts:
                    break
                time.sleep(1.2)
            cs.pop("error", None)
        except Exception as e:
            cs["error"] = str(e)[:80]
            cs["pulled"] = now
            continue
        path = os.path.join(ARCH, name + ".jsonl")
        seen = set()
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                for line in f:
                    try:
                        seen.add(json.loads(line)["ts"])
                    except Exception:
                        pass
        new = [m for m in got if _is_report(m) and m.get("ts") not in seen and float(m["ts"]) >= floor]
        new.sort(key=lambda m: float(m["ts"]))
        if new:
            with open(path, "a", encoding="utf-8") as f:
                for m in new:
                    f.write(json.dumps({"ts": m["ts"], "text": m.get("text") or "",
                                        "by": "claude" if m.get("user") == JOSHUA else "bot"}, ensure_ascii=False) + "\n")
            cs["last_ts"] = max(cs.get("last_ts", "0"), new[-1]["ts"], key=float)
        cs["pulled"] = now
        cs["filled"] = True
        time.sleep(0.6)
    jdump(st_p, st)
    return st


_STRIP = re.compile(r"^[\s>•\-\*_~`#:]+|[\s\*_~`]+$")


def _title(text):
    for line in text.splitlines():
        t = re.sub(r":[a-z0-9_+\-]+:", "", line)
        t = re.sub(r"<[^|>]+\|([^>]+)>", r"\1", t)
        t = _STRIP.sub("", t).replace("*", "").replace("_", " ").strip()
        t = re.sub(r"^[^\w$#(]+", "", t)
        t = t.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
        t = re.sub(r"^(valley pawn)\s*[—–\-:|·]*\s*", "", t, flags=re.I).strip() or t
        if len(t) >= 4:
            return t[:110]
    return "Report"


_MONTHS = (r"\b(Mon|Tue|Tues|Wed|Thu|Thur|Thurs|Fri|Sat|Sun)(day|sday|nesday|rsday|urday)?\b|"
           r"\b(Jan(uary)?|Feb(ruary)?|Mar(ch)?|Apr(il)?|May|Jun(e)?|Jul(y)?|Aug(ust)?|Sep(t)?(ember)?|Oct(ober)?|"
           r"Nov(ember)?|Dec(ember)?)\b")


def _clean(t):
    t = re.sub(_MONTHS, "", t)
    t = re.sub(r"\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}(/\d{2,4})?|\b\d{1,4}(st|nd|rd|th)?\b", "", t)
    return re.sub(r"\s{2,}", " ", t).strip(" ,.-—–:·|()")


def _series(title):
    """Group posts of the same report: the title with its date / week / store part removed."""
    if title.startswith("Nice job Team"):
        return "New Google review alerts"
    parts = [p for p in re.split(r"\s[—–\-|·]\s|\s\(|:\s", title) if p.strip()]
    for p in parts:
        c = _clean(p)
        if len(c) >= 4:
            return (c[:1].upper() + c[1:])[:60]
    return title[:60]


def library():
    cutoff = time.time() - DAYS_LIBRARY * 86400
    area_of = {}
    for key, _label, names in AREAS:
        for n in names:
            area_of[n] = key
    out = {}
    known = set(_channels())
    for path in sorted(glob.glob(os.path.join(ARCH, "*.jsonl"))):
        name = os.path.basename(path)[:-6]
        if name not in known:
            continue
        posts = []
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    m = json.loads(line)
                except Exception:
                    continue
                if float(m["ts"]) < cutoff:
                    continue
                text = re.sub(r"\n*\*?_?Sent using_?\*?\s*(<[^>]+>|\S+)?\s*$", "", m["text"]).rstrip()
                t = _title(text)
                if t.startswith(DROP_TITLES):
                    continue
                posts.append({"ts": int(float(m["ts"])), "title": t, "series": _series(t), "text": text})
        if posts:
            posts.sort(key=lambda p: -p["ts"])
            out[name] = {"area": area_of.get(name, "more"), "posts": posts}
    return out


# ───────────────────────────────────────────────────────────── main
def main():
    a = sys.argv[1:]
    out_dir = a[a.index("--out") + 1] if "--out" in a else os.path.join(HOME, ".vp-studio/vp-dashboard")
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(STATE, exist_ok=True)
    prev = jload(os.path.join(STATE, "last_data.json"), {}) or {}
    data = {"built": dt.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"), "stores": STORES, "names": NAMES,
            "areas": [[k, l] for k, l, _n in AREAS] + [["more", "More"]]}
    for key, fn in (("money", money), ("days", daily)):
        try:
            data[key] = fn()
        except Exception as e:
            note(key, e)
            data[key] = prev.get(key) or {}
    arch_state = {}
    if "--no-archive" not in a:
        try:
            arch_state = archive("--backfill" in a)
        except SystemExit as e:        # vp_slack exits when there is no token (e.g. a bridge session)
            note("archive", "no access: %s" % e)
        except Exception as e:
            note("archive", e)
    try:
        data["library"] = library()
    except Exception as e:
        note("library", e)
        data["library"] = prev.get("library") or {}
    jdump(os.path.join(STATE, "last_data.json"), {k: data[k] for k in ("money", "days")})
    tmp = os.path.join(out_dir, "data.js.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write("window.VPD=")
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";")
    os.replace(tmp, os.path.join(out_dir, "data.js"))
    jdump(os.path.join(STATE, "build.json"), {
        "built": data["built"], "errors": errors, "months": len(data.get("money", {}).get("months", {})),
        "days": len(data.get("days", {})), "channels": {k: len(v["posts"]) for k, v in data.get("library", {}).items()},
        "channel_errors": {k: v["error"] for k, v in arch_state.items() if v.get("error")},
        "check": data.get("money", {}).get("check")})
    print("built %s — months %d, days %d, report channels %d, errors %d" % (
        data["built"], len(data.get("money", {}).get("months", {})), len(data.get("days", {})),
        len(data.get("library", {})), len(errors)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
