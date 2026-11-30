#!/usr/bin/env python3
"""Study 1: days to sell and profit after cost of money, by store, source and category. Read-only on the warehouse.
Usage: study1_days_to_sell.py [--rate 0.10] [--from 2026-01-01] [--json out.json]"""
import sqlite3, shutil, os, sys, json, statistics, collections, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
WH = os.path.join(os.path.dirname(HERE), "bravo_warehouse.sqlite")
a = sys.argv[1:]
RATE = float(a[a.index("--rate") + 1]) if "--rate" in a else 0.10
D0 = a[a.index("--from") + 1] if "--from" in a else "2026-01-01"
tmp = os.path.expanduser("~/whtmp"); os.makedirs(tmp, exist_ok=True)
shutil.copy(WH, tmp + "/study.sqlite"); db = sqlite3.connect(tmp + "/study.sqlite"); db.row_factory = sqlite3.Row
def days(d1, d2):
    return (datetime.date.fromisoformat(d2) - datetime.date.fromisoformat(d1)).days
# newest pull per item
rows = db.execute("""SELECT i.* FROM item_master i JOIN (SELECT store, item_no, MAX(win_end) w FROM item_master GROUP BY 1,2) m
  ON m.store=i.store AND m.item_no=i.item_no AND m.w=i.win_end WHERE i.status='SOLD' AND i.status_date>=?""", (D0,)).fetchall()
# ticket lookup (made date, close date)
tk = {}
for r in db.execute("SELECT store, ticket_no, date_made, closing_date, status, basis FROM loan_outcomes"):
    k = (r["store"], r["ticket_no"]); cur = tk.get(k)
    if cur is None or (r["closing_date"] and not cur[1]): tk[k] = (r["date_made"], r["closing_date"], r["status"])
def group(src, typ):
    if src in ("SKU", "PURCHASE", "MISC. SALE"): return "New goods"
    if src == "PAWN": return "Forfeited pawn"
    if src == "BUY": return "Bought from public"
    return "Other"
def bucket(d):
    return "0-30" if d <= 30 else "31-90" if d <= 90 else "91-180" if d <= 180 else "181-365" if d <= 365 else "366+"
items = []; skipped = collections.Counter()
for r in rows:
    g = group(r["source"], r["type"])
    cost, price, q = r["cost"], r["last_sold_price"], r["qty"] or 1
    if g == "New goods": skipped["new goods (stock-number items, no single cost date)"] += 1; continue
    if q and q > 1: skipped["multi-quantity"] += 1; continue
    if not price or price <= 0: skipped["no sale price"] += 1; continue
    if cost is None: skipped["no cost"] += 1; continue
    t = r["last_ticket_no"] or ""
    tno = t[:-3] if len(t) > 3 and t[-3] == "-" and t[-2:].isdigit() else t
    made = closed = None
    if tno and (r["store"], tno) in tk: made, closed, _ = tk[(r["store"], tno)]
    start = r["date_to_inventory"]; basis = "inventory date"
    if not start:
        start = (made if g == "Bought from public" else closed) or None; basis = "ticket date"
    if not start: skipped["no start date (older than loaded ticket history)"] += 1; continue
    d = days(start, r["status_date"])
    if d < 0: skipped["sold before start date (returns, relists)"] += 1; continue
    # money is out from the buy date for bought goods (includes the hold), from forfeiture for pawns
    cap_start = made if (g == "Bought from public" and made and made <= start) else start
    cd = max(days(cap_start, r["status_date"]), 0)
    carry = cost * RATE * cd / 365.0
    items.append(dict(store=r["store"], group=g, cat=r["category"] or "(none)", cost=cost, price=price, days=d, capdays=cd, carry=carry, gp=price - cost, net=price - cost - carry, bucket=bucket(d), month=r["status_date"][:7]))
def summ(lst):
    n = len(lst)
    if not n: return None
    c = sum(x["cost"] for x in lst); p = sum(x["price"] for x in lst); cy = sum(x["carry"] for x in lst)
    ds = sorted(x["days"] for x in lst)
    return dict(n=n, cost=round(c), sales=round(p), gp=round(p - c), margin=round((p - c) / p, 3) if p else None, carry=round(cy), net=round(p - c - cy), med_days=ds[n // 2], avg_days=round(sum(ds) / n), wavg_days=round(sum(x["days"] * x["cost"] for x in lst) / c) if c else None, pct_over_180=round(sum(1 for x in ds if x > 180) / n, 3), roi_annual=round((p - c) / c * 365 / max(sum(x["capdays"] * x["cost"] for x in lst) / c, 1), 2) if c else None, losers=sum(1 for x in lst if x["net"] < 0))
def by(key):
    g = collections.defaultdict(list)
    for x in items: g[key(x)].append(x)
    return {k: summ(v) for k, v in sorted(g.items(), key=lambda kv: str(kv[0]))}
out = dict(rate=RATE, since=D0, sold_rows=len(rows), used=len(items), skipped=dict(skipped), months=sorted(set(x["month"] for x in items)),
           all=summ(items), by_store=by(lambda x: x["store"]), by_group=by(lambda x: x["group"]), by_bucket=by(lambda x: x["bucket"]),
           by_store_bucket={f"{k[0]}|{k[1]}": v for k, v in by(lambda x: (x["store"], x["bucket"])).items()},
           by_group_bucket={f"{k[0]}|{k[1]}": v for k, v in by(lambda x: (x["group"], x["bucket"])).items()})
cats = by(lambda x: x["cat"]); out["by_category"] = {k: v for k, v in cats.items() if v["n"] >= 30}
if "--json" in a: json.dump(out, open(a[a.index("--json") + 1], "w"), indent=1)
else: print(json.dumps({k: out[k] for k in ("rate", "since", "sold_rows", "used", "skipped", "months", "all", "by_store", "by_group", "by_bucket")}, indent=1))
