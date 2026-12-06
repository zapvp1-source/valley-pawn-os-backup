#!/usr/bin/env python3
"""vortex_owner.py — owner P&L for Vortex (built 2026-12-03, Joshua: "owner layer ... profit and loss").
Called by vortex_live.py (hourly). READ-ONLY QuickBooks pull (qbo_api.report ProfitAndLoss by Class), one call per
month from Jan of last year to this month. Past months are cached and fully re-pulled once a day; the current and
previous month every run. Pushed to Vortex as snapshot part "owner", which only owner logins can read.
Columns map from QuickBooks classes: Culpeper..Waynesboro, Corporate, Not Specified (NA), TOTAL (ALL)."""
import datetime as dt, json, os, sys, time
QBO_DIR = os.path.expanduser("~/Documents/Claude/Projects/Quickbooks Set UP")
sys.path.insert(0, QBO_DIR)
STATE = os.path.expanduser("~/Documents/Claude/Projects/Valley Pawn OS/fleet/state/vortex_owner")
COLS = {"Culpeper": "CUL", "Harrisonburg": "HAR", "Lexington": "LEX", "Roanoke": "ROA", "Waynesboro": "WAY",
        "Corporate": "CORP", "Not Specified": "NA", "TOTAL": "ALL"}
GROUPS = {"Store Payroll": "exp_payroll", "Store Occupancy": "exp_occupancy", "Store Bank & Processing": "exp_bank",
          "Store Admin": "exp_admin", "Advertising & Marketing": "exp_marketing", "Store Software & Apps": "exp_software"}


def _num(x):
    try:
        return float(str(x).replace(",", "")) if x not in (None, "") else 0.0
    except ValueError:
        return 0.0


def parse(j):
    titles = [c.get("ColTitle", "") for c in j["Columns"]["Column"]]
    found, sums = {}, {}

    def vals(cd):
        return {COLS[t]: _num(cd[i].get("value")) for i, t in enumerate(titles) if t in COLS and i < len(cd)}

    def walk(rows, parent):
        for r in rows:
            if r.get("type") == "Section" or "Summary" in r or "Rows" in r:
                lab = (r.get("Header") or {}).get("ColData", [{}])[0].get("value") or r.get("group") or ""
                if "Rows" in r:
                    walk(r["Rows"].get("Row", []), lab)
                if "Summary" in r:
                    sums.setdefault(lab, (vals(r["Summary"]["ColData"]), parent))
            else:
                cd = r.get("ColData", [])
                if cd:
                    found.setdefault(cd[0].get("value", ""), (vals(cd), parent))
    walk(j["Rows"].get("Row", []), "")
    g = lambda k: (sums.get(k) or found.get(k) or ({}, ""))[0]
    keys = list(COLS.values())
    sub = lambda a, *bs: {c: a.get(c, 0) - sum(b.get(c, 0) for b in bs) for c in keys}
    out = {"income_gold": found.get("Gold Revenue", ({},))[0], "income_psc": found.get("Pawn Service Charges", ({},))[0],
           "income_retail": found.get("Retail Sales", ({},))[0],
           "income": g("Income"), "cogs": g("Cost of Goods Sold"),
           "gross": g("GrossProfit"), "exp_store": g("1 - Store Level Expenses"), "exp_corp": g("2 - Corporate Expenses"),
           "expenses": g("Expenses"), "other_net": g("NetOtherIncome"), "net": g("NetIncome")}
    out["income_other"] = sub(out["income"], out["income_gold"], out["income_psc"], out["income_retail"])
    for lab, key in GROUPS.items():
        out[key] = g(lab)
    out["exp_store_other"] = sub(out["exp_store"], *[out[k] for k in GROUPS.values()])
    out["exp_other"] = sub(out["expenses"], out["exp_store"], out["exp_corp"])
    return {k: {c: round(v.get(c, 0), 2) for c in keys if abs(v.get(c, 0)) >= 0.005} for k, v in out.items()}


def months_wanted(today):
    m = dt.date(today.year - 1, 1, 1)
    while m <= today:
        yield m
        m = (m.replace(day=28) + dt.timedelta(days=4)).replace(day=1)


def build(log=print):
    import qbo_api as q
    os.makedirs(STATE, exist_ok=True)
    cache_p = os.path.join(STATE, "months.json")
    cache = json.load(open(cache_p)) if os.path.exists(cache_p) else {"months": {}, "full_at": 0}
    today = dt.date.today()
    full = time.time() - cache.get("full_at", 0) > 20 * 3600
    ms = list(months_wanted(today))
    pulled = 0
    for m in ms:
        key = m.strftime("%Y-%m")
        recent = m >= (today.replace(day=1) - dt.timedelta(days=1)).replace(day=1)
        if key in cache["months"] and not full and not recent:
            continue
        end = min((m.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1), today)
        j = q.report("ProfitAndLoss", m.isoformat(), end.isoformat(), summarize_column_by="Classes")
        cache["months"][key] = parse(j)
        pulled += 1
    if full:
        cache["full_at"] = time.time()
    cache["months"] = {k: v for k, v in cache["months"].items() if k >= ms[0].strftime("%Y-%m")}
    closed = None
    try:
        p = q.query("select * from Preferences")
        closed = ((p[0] if isinstance(p, list) and p else {}).get("AccountingInfoPrefs") or {}).get("BookCloseDate")
    except Exception:
        pass
    json.dump(cache, open(cache_p, "w"))
    log("owner P&L: pulled %d month(s)%s" % (pulled, " (full refresh)" if full else ""))
    return {"built": dt.datetime.now().astimezone().isoformat(), "source": "QuickBooks", "closed": closed, "months": cache["months"]}


if __name__ == "__main__":
    d = build()
    print(json.dumps({k: d["months"][k]["net"].get("ALL") for k in sorted(d["months"])}, indent=0))
