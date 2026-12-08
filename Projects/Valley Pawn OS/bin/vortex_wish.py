#!/usr/bin/env python3
"""vortex_wish.py — customer wish list matcher for Vortex (built 2026-12-07, Joshua: "when people come in looking for
items and we dont have them we can get name and number and call them when something like that comes in").
Called by vortex_live.py every 30 min. Reads the open wishes (GET /api/machine/wishes) and Bravo's newest on-shelf lists
(Bravo Data Extraction/output: <date>_ALL_instock.csv, or a newer <date>_<ST>_instock-all.tsv per store), finds items
that look like what each customer asked for, and pushes snapshot part "wishmatch". Read-only: never calls or texts anyone.
Rules: the wish's own store, plus every store when the customer said another store is fine. At the own store only items
that arrived after the wish was taken (or the day before) count; at other stores anything on the shelf counts.
Every key word of the wish must appear in the item (category + description + maker + model); price must be within
the customer's limit (+10%). Up to 5 items per wish, newest first."""
import csv, datetime as dt, glob, hashlib, json, os, re
OUT = os.path.expanduser("~/Documents/Claude/Projects/Bravo Data Extraction/output")
STATE = os.path.expanduser("~/Documents/Claude/Projects/Valley Pawn OS/fleet/state/vortex_wish.json")
STORES = ["CUL", "HAR", "LEX", "ROA", "WAY"]
STOP = set("a an the and or for with of in on to any some used new good nice like kind type size color colour set pair one two "
           "looking want wants need needs please maybe around about under over cheap best".split())
ACC = set("game controller accessory accessorie case holster charger cord cable battery part manual remote strap cover box mount sling magazine".split())
SYN = {"playstation": "ps", "ps5": "ps5", "ps4": "ps4", "xbox": "xbox", "chainsaw": "saw", "chain": "chain", "tv": "tv", "television": "tv",
       "necklace": "necklace", "neck": "necklace", "ring": "ring", "rings": "ring", "guitars": "guitar", "pistols": "pistol", "rifles": "rifle"}


def words(t):
    out = []
    for w in re.findall(r"[a-z0-9]+(?:[.\-][a-z0-9]+)*", (t or "").lower()):
        w = SYN.get(w, w)
        if w in STOP or len(w) < 2 and not w.isdigit():
            continue
        if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]
        out.append(w)
    return out


def _money(x):
    try:
        return float(str(x).replace("$", "").replace(",", "").strip() or 0)
    except ValueError:
        return 0.0


def _date(x):
    x = (x or "").strip()
    for f in ("%Y-%m-%d", "%m/%d/%Y"):
        try:
            return dt.datetime.strptime(x[:10], f).date().isoformat()
        except ValueError:
            pass
    return ""


def inventory():
    """{store: [item]} from the newest list per store, and the oldest list date used."""
    files = {}
    for p in glob.glob(os.path.join(OUT, "*_ALL_instock.csv")):
        d = os.path.basename(p)[:10]
        for s in STORES:
            if d > files.get(s, ("", ""))[0]:
                files[s] = (d, p)
    for p in glob.glob(os.path.join(OUT, "*_instock-all.tsv")):
        b = os.path.basename(p); d, s = b[:10], b[11:14]
        if s in STORES and d > files.get(s, ("", ""))[0]:
            files[s] = (d, p)
    inv, cache = {}, {}
    for s, (d, p) in files.items():
        rows = cache.get(p)
        if rows is None:
            with open(p, encoding="utf-8-sig", errors="replace", newline="") as fh:
                rows = list(csv.DictReader(fh, delimiter="\t" if p.endswith(".tsv") else ","))
            cache[p] = rows
        items = []
        for r in rows:
            if p.endswith(".csv") and r.get("Store Code") != s:
                continue
            if (r.get("Status") or "").strip().upper() != "INVENTORY":
                continue
            no = r.get("Item Number") or r.get("Number") or ""
            desc = (r.get("Description") or "").strip()
            text = " ".join([r.get("Category") or "", desc, r.get("Manufacturer") or "", r.get("Model") or ""])
            items.append({"store": s, "no": no.strip(), "desc": desc[:80], "cat": (r.get("Category") or "").strip(),
                          "cw": set(words(r.get("Category") or "")),
                          "price": _money(r.get("Price")), "since": _date(r.get("In Inventory Since") or r.get("Date")),
                          "w": set(words(text))})
        inv[s] = items
    return inv, (min(d for d, _ in files.values()) if files else None)


def match(wish, inv):
    D = wish.get("data") or {}
    brand = list(dict.fromkeys(words(D.get("brand", ""))))
    need = [w for w in dict.fromkeys(words(D.get("want", ""))) if w not in brand]
    if not need and not brand:
        return []
    wants_acc = bool((set(need) | set(brand)) & ACC)
    slack = 1 if len(need) >= 3 else 0          # long descriptions: one word may be worded differently on the tag
    mx = D.get("max") or None
    taken = wish.get("date") or ""
    since_floor = (dt.date.fromisoformat(taken) - dt.timedelta(days=1)).isoformat() if taken else ""
    stores = STORES if D.get("any_store") else [wish["store"]]
    hits = []
    for s in stores:
        for it in inv.get(s, []):
            has = lambda w: any(w == x or (len(w) > 3 and x.startswith(w)) for x in it["w"])
            if not all(has(w) for w in brand) or sum(not has(w) for w in need) > slack:
                continue
            if not wants_acc and it["cw"] & ACC:
                continue  # asked for the thing itself, not a game/case/part for it
            if mx and it["price"] and it["price"] > float(mx) * 1.10:
                continue
            if s == wish["store"] and it["since"] and since_floor and it["since"] < since_floor:
                continue  # already on our own shelf when the wish was taken: the store would have offered it
            hits.append(it)
    hits.sort(key=lambda i: (i["store"] != wish["store"], i["since"] and -int(i["since"].replace("-", "")) or 0))
    return [{k: v for k, v in i.items() if k not in ("w", "cw")} for i in hits[:5]]


def push_if_changed(vx, sec, log):
    W = vx("GET", "/api/machine/wishes", sec=sec).get("wishes", [])
    inv, inv_date = inventory()
    out = {}
    for w in W:
        m = match(w, inv)
        if m:
            out[w["id"]] = {"store": w["store"], "items": m}
    body = {"built": dt.datetime.now().astimezone().isoformat(), "inv_date": inv_date, "matches": out}
    h = hashlib.sha256(json.dumps([inv_date, out], sort_keys=True).encode()).hexdigest()
    old = json.load(open(STATE)).get("hash") if os.path.exists(STATE) else None
    if h == old:
        return 0
    vx("POST", "/api/ingest", {"parts": {"wishmatch": body}}, sec=sec)
    json.dump({"hash": h, "at": body["built"], "wishes": len(W), "matched": len(out)}, open(STATE, "w"))
    log("wish list: %d open, %d with a match (shelf lists %s)" % (len(W), len(out), inv_date))
    return len(out)


if __name__ == "__main__":
    inv, d = inventory()
    print("lists from", d, {s: len(v) for s, v in inv.items()})
    for t in [("CUL", "ps5", "", True), ("ROA", "chainsaw", "stihl", True), ("HAR", "pistol", "glock 19", True), ("WAY", "14k gold cross necklace", "", True), ("WAY", "ps5 game", "", True)]:
        w = {"id": "x", "store": t[0], "date": "2026-11-01", "data": {"want": t[1], "brand": t[2], "any_store": t[3]}}
        r = match(w, inv); print(t[1], len(r), [(i["store"], i["desc"], i["price"], i["since"]) for i in r[:3]])
