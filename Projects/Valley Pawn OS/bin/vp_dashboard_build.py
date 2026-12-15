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
DAYS_ITEMS = 14       # days of every sold / taken-in item (Vortex drill-down to the counter)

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
            "inv_start": r2(g("inv_start")), "cogs": r2(abs(g("cos_amt"))), "lay_bal": r2(g("lay_bal_end")), "lay_n": int(g("lay_n_end")),
            "refined_n": int(abs(g("refined_qty"))), "refined_amt": r2(abs(g("refined_amt"))),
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
                keep = dict(have or {})      # a near-complete partial keeps its loan / inventory / volume figures
                keep.update({"through": (have or {}).get("through") or m + "-28", "full": True,
                             "net": r2(v["net_revenue"]), "net_only": True, "partial_detail": bool(have)})
                months.setdefault(m, {})[s] = keep
    for m in sorted(hist)[-3:]:
        for s in STORES:
            a = ((hist.get(m) or {}).get(s) or {}).get("net_revenue")
            b = ((months.get(m) or {}).get(s) or {}).get("net")
            if a is not None and b is not None and months[m][s]["full"] and not months[m][s].get("net_only"):
                check.append({"month": m, "store": s, "published": r2(a), "dashboard": b, "ok": abs(a - b) < 1.0})
    return {"months": months, "inventory": inv, "warehouse_built": built, "check": check}


def roster():
    """Active store employees by store, for close-out / return sign-offs in Vortex (Gusto roster;
    corporate and marketing staff are not store sign-offs)."""
    d = jload(os.path.join(OS_DIR, "hr/ROSTER.json"), {}) or {}
    by_name = {v: k for k, v in NAMES.items()}
    out = {s: [] for s in STORES}
    for e in d.get("employees") or []:
        s = by_name.get(e.get("department"))
        if not s or e.get("terminated"):
            continue
        parts = (e.get("name") or "").split()
        first = (e.get("preferred") or (parts[0] if parts else "")).strip()
        out[s].append(" ".join([first] + parts[1:]).strip())
    return {s: sorted(v) for s, v in out.items()}


def staff():
    """Store staff with title and hire date (training tracker in Vortex). Hire dates: Gusto pull kept in
    fleet/state/vortex/hire_dates.json, then the bonus program's monthly rosters."""
    d = jload(os.path.join(OS_DIR, "hr/ROSTER.json"), {}) or {}
    hire = {}
    for m in sorted(glob.glob(os.path.join(PROJ, "Bonus Program/data/*/roster.json"))):
        for e in jload(m, []) or []:
            if e.get("uuid") and e.get("hire_date"):
                hire[e["uuid"]] = e["hire_date"]
    hire.update({k: v for k, v in (jload(os.path.join(STATE, "../vortex/hire_dates.json"), {}) or {}).items() if not k.startswith("_")})
    by_name = {v: k for k, v in NAMES.items()}
    out = []
    for e in d.get("employees") or []:
        s = by_name.get(e.get("department"))
        if not s or e.get("terminated"):
            continue
        parts = (e.get("name") or "").split()
        first = (e.get("preferred") or (parts[0] if parts else "")).strip()
        out.append({"name": " ".join([first] + parts[1:]).strip(), "store": s, "title": e.get("title") or "",
                    "hire_date": hire.get(e.get("gusto_uuid"))})
    return sorted(out, key=lambda x: (x["store"], x["name"]))


def ops():
    """Store to-do lists Vortex shows on Home and in Tasks & audits: items to price (daily pull),
    loans 75+ days past due (weekly pull), company gold settlements. Newest file per store; a file the
    cloud drive evicted is downloaded and retried, else the last good copy is kept."""
    import csv, subprocess
    out_dir = os.path.join(PROJ, "Bravo Data Extraction/output")
    cache_p = os.path.join(STATE, "ops_cache.json")
    cache = jload(cache_p, {}) or {}

    def _rows(q):
        for k in range(6):
            try:
                with open(q, newline="", encoding="utf-8-sig", errors="replace") as f:
                    return list(csv.DictReader(f, delimiter="\t" if q.endswith(".tsv") else ","))
            except OSError:
                if k == 0 and os.path.exists("/usr/bin/brctl"):
                    subprocess.run(["/usr/bin/brctl", "download", q], capture_output=True, timeout=30)
                time.sleep(4)
        raise OSError("could not read " + os.path.basename(q))

    def _m(x):
        try:
            return float((x or "").replace("$", "").replace(",", "").strip() or 0)
        except ValueError:
            return 0.0

    def newest(pattern):
        fs = glob.glob(os.path.join(out_dir, pattern))
        return max(fs, key=lambda q: (os.path.basename(q)[:10], os.path.getmtime(q))) if fs else None

    for s in STORES:
        q = newest("????-??-??_%s_items-to-price.csv" % s)
        key = "price_" + s
        if q and (cache.get(key) or {}).get("file") != os.path.basename(q):
            try:
                rows = _rows(q)
                items = []
                for r in rows:
                    try:
                        d0 = dt.datetime.strptime((r.get("Date") or "").strip(), "%m/%d/%Y").date().isoformat()
                    except ValueError:
                        d0 = None
                    items.append({"no": (r.get("Number") or "").strip(), "cat": r.get("Category"), "desc": r.get("Description"),
                                  "type": r.get("Type"), "cost": r2(_m(r.get("Cost"))), "date": d0})
                items.sort(key=lambda r: r["date"] or "")
                cache[key] = {"file": os.path.basename(q), "as_of": os.path.basename(q)[:10], "items": items}
            except Exception as e:
                note("items to price %s" % s, e)
        q = newest("????-??-??_%s_loans-75-days-past-due.csv" % s)
        key = "l75_" + s
        if q and (cache.get(key) or {}).get("file") != os.path.basename(q):
            try:
                rows = _rows(q)
                r0 = rows[0] if rows else {}
                cache[key] = {"file": os.path.basename(q), "as_of": os.path.basename(q)[:10],
                              "n": int(_m(r0.get("count"))), "amt": r2(_m(r0.get("dollar_sum")))}
            except Exception as e:
                note("loans 75 %s" % s, e)
    jdump(cache_p, cache)
    res = {"price": {}, "loans75": {}}
    for s in STORES:
        if cache.get("price_" + s):
            c = cache["price_" + s]
            res["price"][s] = {"as_of": c["as_of"], "items": c["items"]}
        if cache.get("l75_" + s):
            c = cache["l75_" + s]
            res["loans75"][s] = {"as_of": c["as_of"], "n": c["n"], "amt": c["amt"]}
    gold = {}
    for m in sorted(glob.glob(os.path.join(PROJ, "Bonus Program/data/*/gold_settlements.json")))[-13:]:
        g = jload(m, {}) or {}
        mo = os.path.basename(os.path.dirname(m))
        gold[mo] = {"usd": r2(g.get("total_gold_usd") or 0), "dwt": r2(sum((x.get("pre_melt_dwt") or 0) for x in g.get("settlements") or []))}
    res["gold"] = gold
    return res


def ops3():
    """Vortex round 3 (Joshua 12/2): count reconciliation against Bravo (jewelry + guns), scrap-tagged inventory,
    layaways with no payment in 30 days, and each salesperson's retail profit month to date (bonus potential)."""
    import csv, subprocess
    if os.path.join(OS_DIR, "bin") not in sys.path:
        sys.path.insert(0, os.path.join(OS_DIR, "bin"))
    out_dir = os.path.join(PROJ, "Bravo Data Extraction/output")
    cache_p = os.path.join(STATE, "ops3_cache.json")
    cache = jload(cache_p, {}) or {}

    def _read(q, delim=None):
        for k in range(6):
            try:
                with open(q, newline="", encoding="utf-8-sig", errors="replace") as f:
                    txt = f.read()
                return txt
            except OSError:
                if k == 0 and os.path.exists("/usr/bin/brctl"):
                    subprocess.run(["/usr/bin/brctl", "download", q], capture_output=True, timeout=30)
                time.sleep(4)
        raise OSError("could not read " + os.path.basename(q))

    def _m(x):
        try:
            return float((x or "").replace("$", "").replace(",", "").strip() or 0)
        except ValueError:
            return 0.0

    def _tsv(q):
        return list(csv.DictReader(_read(q).splitlines(), delimiter="\t"))

    def _instock(d, st):
        for kind in ("instock-detail", "instock-all"):
            q = os.path.join(out_dir, "%s_%s_%s.tsv" % (d, st, kind))
            if os.path.exists(q) and os.path.getsize(q) > 200:
                return q
        return None

    HG = re.compile(r"pistol|revolver|derringer", re.I)
    LG = re.compile(r"^(rifle|shotgun)$|receiver|frame", re.I)
    res = {"recon": {}, "scrap": {}, "layaway": {}, "assoc": {}}
    today = dt.date.today()
    # 1. Bravo's own count at close, per day, for the last 10 days
    try:
        import importlib
        jn = importlib.import_module("jewelry_nightly")
    except Exception as e:
        jn = None
        note("recon import", e)
    for back in range(1, 11):
        d = today - dt.timedelta(days=back)
        ds = d.isoformat()
        for st in STORES:
            key = "rc_%s_%s" % (ds, st)
            c = cache.get(key) or {}
            if c.get("done"):
                res["recon"].setdefault(ds, {})[st] = c["v"]
                continue
            v = {}
            if jn:
                try:
                    exp, why = jn.expected(d, st)
                    if exp:
                        v["jewelry"] = exp
                except Exception as e:
                    note("recon jewelry %s %s" % (st, ds), e)
            q = _instock(ds, st)
            if q:
                try:
                    hg = lg = 0
                    for r in _tsv(q):
                        if (r.get("Status") or "").strip().upper() != "INVENTORY":
                            continue
                        cat = (r.get("Category") or "").strip()
                        if HG.search(cat):
                            hg += 1
                        elif LG.search(cat):
                            lg += 1
                    v["guns"] = {"hg": hg, "lg": lg}
                except Exception as e:
                    note("recon guns %s %s" % (st, ds), e)
            if v:
                res["recon"].setdefault(ds, {})[st] = v
            cache[key] = {"done": "jewelry" in v and "guns" in v and back > 1, "v": v}
    for k in [k for k in cache if k.startswith("rc_") and k[3:13] < (today - dt.timedelta(days=12)).isoformat()]:
        cache.pop(k, None)
    # 2. scrap-tagged inventory on hand (newest on-shelf list) and 3. layaways with no payment in 30 days
    for st in STORES:
        fs = sorted(glob.glob(os.path.join(out_dir, "????-??-??_%s_instock-*.tsv" % st)), reverse=True)
        fs = [q for q in fs if os.path.getsize(q) > 200]
        if fs:
            q = fs[0]
            if (cache.get("scrap_" + st) or {}).get("file") != os.path.basename(q):
                try:
                    cats = {}
                    for r in _tsv(q):
                        cat = (r.get("Category") or "").strip()
                        if (r.get("Status") or "").strip().upper() == "INVENTORY" and re.search(r"\bscrap\b", cat, re.I):
                            c = cats.setdefault(cat, {"n": 0, "cost": 0.0})
                            c["n"] += 1
                            c["cost"] = r2(c["cost"] + _m(r.get("Cost")))
                    cache["scrap_" + st] = {"file": os.path.basename(q), "as_of": os.path.basename(q)[:10],
                                            "n": sum(c["n"] for c in cats.values()), "cost": r2(sum(c["cost"] for c in cats.values())), "cats": cats}
                except Exception as e:
                    note("scrap %s" % st, e)
        if cache.get("scrap_" + st):
            c = cache["scrap_" + st]
            res["scrap"][st] = {k: c[k] for k in ("as_of", "n", "cost", "cats")}
        fs = sorted(glob.glob(os.path.join(out_dir, "????-??-??_%s_layaway-detail-all-active.tsv" % st)), reverse=True)
        if fs:
            q = fs[0]
            if (cache.get("lay_" + st) or {}).get("file") != os.path.basename(q):
                try:
                    asof = dt.date.fromisoformat(os.path.basename(q)[:10])
                    late, seen, n_all = [], set(), 0
                    for r in _tsv(q):
                        no = re.sub(r"-\d+$", "", (r.get("Layaway Number") or "").strip())
                        if not no or no in seen:
                            continue
                        seen.add(no)
                        n_all += 1
                        lp = (r.get("Last Payment") or "").strip()
                        try:
                            lpd = dt.datetime.strptime(lp, "%m/%d/%Y").date()
                        except ValueError:
                            lpd = None
                        age = int(_m(r.get("Age")))
                        days = (asof - lpd).days if lpd else age
                        if days > 30:
                            late.append({"no": no, "who": (r.get("Customer") or "").strip(), "last": lpd.isoformat() if lpd else None,
                                         "days": days, "amt": r2(_m(r.get("Layaway Amount")))})
                    late.sort(key=lambda x: -x["days"])
                    cache["lay_" + st] = {"file": os.path.basename(q), "as_of": asof.isoformat(), "active": n_all,
                                          "n": len(late), "amt": r2(sum(x["amt"] for x in late)), "late": late}
                except Exception as e:
                    note("layaway %s" % st, e)
        if cache.get("lay_" + st):
            c = cache["lay_" + st]
            res["layaway"][st] = {k: c[k] for k in ("as_of", "active", "n", "amt", "late")}
    # 4. salespeople: retail sales and retail gross profit this month (Bravo Employee Activity, month to date)
    try:
        import vp_people
        rules = jload(os.path.join(PROJ, "Bonus Program/bonus_rules.json"), {}) or {}
        ignore = set(rules.get("bravo_ignore_codes") or [])
        mo = today.replace(day=1) if today.day > 1 else (today.replace(day=1) - dt.timedelta(days=1)).replace(day=1)
        for st in STORES:
            fs = sorted(glob.glob(os.path.join(out_dir, "%s-??_%s_employee-activity-range.csv" % (mo.strftime("%Y-%m"), st))), reverse=True)
            for q in fs:
                txt = _read(q)
                m = re.search(r"(\d{1,2})/(\d{1,2})/(\d{4})\s*-\s*(\d{1,2})/(\d{1,2})/(\d{4})", txt)
                if not m or int(m.group(2)) != 1 or int(m.group(1)) != mo.month:
                    continue
                thru = dt.date(int(m.group(6)), int(m.group(4)), int(m.group(5))).isoformat()
                rows = list(csv.reader(txt.splitlines()))
                hi = next((i for i, r in enumerate(rows) if r and r[0].strip() == "Employee"), None)
                if hi is None:
                    continue
                H = [h.strip() for h in rows[hi]]
                ppl = []
                for r in rows[hi + 1:]:
                    if not r or " - " not in (r[0] or ""):
                        continue
                    code, name = [x.strip() for x in r[0].split(" - ", 1)]
                    if code in ignore or code in ("SYSTEM", "FREE1"):
                        continue
                    if vp_people.is_davis(name):
                        continue
                    try:
                        who = vp_people.resolve(name, st)
                    except Exception:
                        who = None
                    if not isinstance(who, dict):      # not on the current roster (left, or not an employee)
                        continue
                    R = dict(zip(H, r))
                    gp, sales = _m(R.get("Retail Gross Profit")), _m(R.get("Retail Sales Excluding Fees"))
                    ppl.append({"name": vp_people.display_name(name, st), "title": who.get("title") or "", "sales": r2(sales), "gp": r2(gp),
                                "loans": r2(_m(R.get("New Loans"))), "buys": r2(_m(R.get("New Buys + Bought Loans"))), "psc": r2(_m(R.get("Pawn Service Charges"))),
                                "layaways": r2(_m(R.get("New Layaways"))), "total": r2(_m(R.get("Total Productivity")))})
                ppl.sort(key=lambda x: -x["gp"])
                res["assoc"][st] = {"month": mo.strftime("%Y-%m"), "through": thru, "people": ppl}
                break
    except Exception as e:
        note("assoc", e)
    jdump(cache_p, cache)
    return res


def ops4():
    """Vortex round 4 (Joshua 12/3): spot prices for Ask Goldilocks / melt calculator, each store's call list
    (loans about to forfeit + layaways with no payment in 30 days, with the customer's phone), and the People page
    (clock-ins, dress code, phone grades, employee activity). Files only; no Bravo contact, nothing posted."""
    import csv, subprocess
    out_dir = os.path.join(PROJ, "Bravo Data Extraction/output")

    def _read(q):
        for k in range(6):
            try:
                with open(q, newline="", encoding="utf-8-sig", errors="replace") as f:
                    return f.read()
            except OSError:
                if k == 0 and os.path.exists("/usr/bin/brctl"):
                    subprocess.run(["/usr/bin/brctl", "download", q], capture_output=True, timeout=30)
                time.sleep(4)
        raise OSError("could not read " + os.path.basename(q))

    def _m(x):
        try:
            return float((x or "").replace("$", "").replace(",", "").strip() or 0)
        except ValueError:
            return 0.0

    def _d(x):
        try:
            return dt.datetime.strptime((x or "").strip(), "%m/%d/%Y").date()
        except ValueError:
            return None
    res = {}
    try:
        sp = json.loads(_read(os.path.join(OS_DIR, "spot_prices.json")))
        res["spot"] = {k: sp.get(k) for k in ("gold_usd_per_ozt", "silver_usd_per_ozt", "platinum_usd_per_ozt", "updated_at") if k in sp}
    except Exception as e:
        note("spot", e)
    today = dt.date.today()
    calls = {}
    for st in STORES:
        phones = {}
        fs2 = sorted(glob.glob(os.path.join(out_dir, "????-??-??_%s_forfeiture-winback-comparison-contacts.csv" % st)), reverse=True)
        if fs2:
            try:
                for r in csv.DictReader(_read(fs2[0]).splitlines()):
                    nm = re.sub(r"\s+", " ", (r.get("Name") or "").strip().upper())
                    if nm and (r.get("Phone") or "").strip():
                        phones[nm] = r["Phone"].strip()
            except Exception as e:
                note("contacts %s" % st, e)
        fs = sorted(glob.glob(os.path.join(out_dir, "????-??-??_%s_reminder-phones.csv" % st)), reverse=True)
        if fs:
            try:
                for r in csv.DictReader(_read(fs[0]).splitlines()):
                    nm = re.sub(r"\s+", " ", ((r.get("first_name") or "") + " " + (r.get("last_name") or "")).strip().upper())
                    if nm and r.get("phone") and not (r.get("dnt") or "").strip():
                        phones[nm] = r["phone"].strip()          # newer list wins
            except Exception as e:
                note("phones %s" % st, e)
        items = []
        fs = sorted(glob.glob(os.path.join(out_dir, "????-??-??_%s_loan-reminders.csv" % st)), reverse=True)
        fs = [q for q in fs if os.path.getsize(q) > 100]
        if fs:
            try:
                asof = dt.date.fromisoformat(os.path.basename(fs[0])[:10])
                seen = set()
                for r in csv.DictReader(_read(fs[0]).splitlines()):
                    if (r.get("Disposition") or "").strip().upper() != "ON LOAN":
                        continue
                    pull, due = _d(r.get("Pull Date")), _d(r.get("Due Date"))
                    if not pull or not due or due >= today or not (0 <= (pull - today).days <= 7):
                        continue
                    tk = (r.get("Ticket Number") or "").strip()
                    if tk in seen:
                        continue
                    seen.add(tk)
                    cust = re.sub(r"\s+", " ", (r.get("Customer") or "").strip().upper())
                    items.append({"kind": "loan", "key": tk, "who": cust.title(), "phone": phones.get(cust), "amt": r2(_m(r.get("Loan Amount"))),
                                  "what": (r.get("Full Description") or r.get("Category") or "")[:80], "due": due.isoformat(), "pull": pull.isoformat(),
                                  "last": _d(r.get("Last Payment")).isoformat() if _d(r.get("Last Payment")) else None, "asof": asof.isoformat()})
            except Exception as e:
                note("forfeit list %s" % st, e)
        lay = (jload(os.path.join(STATE, "ops3_cache.json"), {}) or {}).get("lay_" + st) or {}
        for x in lay.get("late") or []:
            cust = re.sub(r"\s+", " ", (x.get("who") or "").upper())
            items.append({"kind": "layaway", "key": x["no"], "who": cust.title(), "phone": phones.get(cust), "amt": x.get("amt"),
                          "last": x.get("last"), "days": x.get("days"), "asof": lay.get("as_of")})
        items.sort(key=lambda i: (0 if i["kind"] == "loan" else 1, i.get("pull") or "", -(i.get("amt") or 0)))
        calls[st] = items
    res["calls"] = calls
    # People: clock-ins (Gusto, 10:15 check), dress code (cameras, 10:30), phone grades (weekly call review), activity
    ppl = {"clockin": None, "dress": [], "phone": None}
    try:
        ck = jload(os.path.join(OS_DIR, "fleet/state/clockin/last_run.json"), {}) or {}
        roster = (jload(os.path.join(OS_DIR, "fleet/state/clockin/roster.json"), {}) or {}).get("people") or {}
        by = {v: k for k, v in NAMES.items()}
        rows = ck.get("rows") or {}
        ppl["clockin"] = {"checked": ck.get("checked"),
                          "in": [{"name": n, "time": t, "store": by.get(roster.get(n))} for n, t, _r in rows.get("in") or []],
                          "out": [{"name": n, "store": by.get(roster.get(n))} for n in rows.get("out") or []]}
    except Exception as e:
        note("clockin", e)
    try:
        by = {v: k for k, v in NAMES.items()}
        for p in sorted(glob.glob(os.path.join(OS_DIR, "fleet/state/dress_code/20??-??-??/assessment.json")))[-14:]:
            a = jload(p, {}) or {}
            day = os.path.basename(os.path.dirname(p))
            for store, v in (a.get("assessments") or {}).items():
                ppl["dress"].append({"date": day, "store": by.get(store), "seen": v.get("employees_visible"), "violation": bool(v.get("violation")),
                                     "text": v.get("violation_text") or "", "feed": bool(v.get("feed_visible"))})
    except Exception as e:
        note("dress", e)
    try:
        weeks = sorted(glob.glob(os.path.join(PROJ, "Call Analysis/week_20??-??-??/review_native.json")))
        if weeks:
            wk = os.path.basename(os.path.dirname(weeks[-1]))[5:]
            calls_ = json.loads(_read(weeks[-1]))
            stats = json.loads(_read(os.path.join(os.path.dirname(weeks[-1]), "stats_native.json")))
            per = {}
            for c in calls_:
                if c.get("store") not in STORES or not c.get("staff_name") or c.get("type") in ("employee_internal",):
                    continue
                k = (c["store"], c["staff_name"])
                d = per.setdefault(k, {"store": c["store"], "name": c["staff_name"], "calls": 0, "rated": 0, "score": 0.0, "qq": 0, "qq_n": 0, "flags": 0})
                d["calls"] += 1
                if isinstance(c.get("service_rating"), (int, float)):
                    d["rated"] += 1; d["score"] += c["service_rating"]
                if c.get("qualifying_questions") is not None:
                    d["qq_n"] += 1; d["qq"] += 1 if c["qualifying_questions"] else 0
                d["flags"] += len([f for f in (c.get("flags") or []) if f])
            # names in transcripts are first names as heard on the call: keep only ones that match a current
            # employee of that store (first or preferred name), merged under the roster name
            team = {}
            for e in staff():
                fn = e["name"].split()[0].lower()
                team.setdefault(e["store"], []).append((fn, e["name"]))
            merged = {}
            for d in per.values():
                nm = d["name"].strip().lower()
                hit = [full for fn, full in team.get(d["store"], []) if nm == fn or (len(nm) >= 3 and (fn.startswith(nm) or nm.startswith(fn))) or len(os.path.commonprefix([nm, fn])) >= 4]
                if len(hit) != 1 or not vp_people_ok(hit[0]):
                    continue
                m = merged.setdefault((d["store"], hit[0]), {"store": d["store"], "name": hit[0], "calls": 0, "rated": 0, "score": 0.0, "qq": 0, "qq_n": 0, "flags": 0})
                for k in ("calls", "rated", "score", "qq", "qq_n", "flags"):
                    m[k] += d[k]
            staff_ = []
            for d in merged.values():
                staff_.append({"store": d["store"], "name": d["name"], "calls": d["calls"], "rating": round(d["score"] / d["rated"], 1) if d["rated"] else None,
                               "qq_pct": round(d["qq"] / d["qq_n"], 2) if d["qq_n"] else None, "flags": d["flags"]})
            st_ = {s: {k: (stats.get(s) or {}).get(k) for k in ("in", "ans", "miss_open", "never", "median_cb_min")} for s in STORES}
            ppl["phone"] = {"week": wk, "staff": sorted(staff_, key=lambda x: (x["store"], -(x["rating"] or 0))), "stores": st_}
    except Exception as e:
        note("phone grades", e)
    res["people"] = ppl
    return res


def vp_people_ok(name):
    try:
        if os.path.join(OS_DIR, "bin") not in sys.path:
            sys.path.insert(0, os.path.join(OS_DIR, "bin"))
        import vp_people
        return not vp_people.is_davis(name) and "preston" not in name.lower()
    except Exception:
        return "davis" not in name.lower()


def items():
    """Every item in stock (newest in-stock pull per store) with Bravo detail from the item master,
    so the Vortex eBay desk fills a listing from just the Bravo item number."""
    import csv, subprocess
    out_dir = os.path.join(PROJ, "Bravo Data Extraction/output")
    cache_p = os.path.join(STATE, "items_cache.json")
    cache = jload(cache_p, {}) or {}

    def _m(x):
        try:
            return float((x or "").replace("$", "").replace(",", "").strip() or 0)
        except ValueError:
            return 0.0
    for s in STORES:
        fs = glob.glob(os.path.join(out_dir, "????-??-??_%s_instock-all.tsv" % s))
        if not fs:
            continue
        q = max(fs, key=lambda x: (os.path.basename(x)[:10], os.path.getmtime(x)))
        if (cache.get(s) or {}).get("file") == os.path.basename(q):
            continue
        rows = None
        for k in range(6):
            try:
                with open(q, newline="", encoding="utf-8-sig", errors="replace") as f:
                    rows = list(csv.DictReader(f, delimiter="\t"))
                break
            except OSError:
                if k == 0 and os.path.exists("/usr/bin/brctl"):
                    subprocess.run(["/usr/bin/brctl", "download", q], capture_output=True, timeout=30)
                time.sleep(4)
        if rows is None:
            note("items %s" % s, "could not read " + os.path.basename(q))
            continue
        cache[s] = {"file": os.path.basename(q), "rows": [[(r.get("Number") or "").strip(), r.get("Category") or "", r.get("Description") or "",
                                                            r2(_m(r.get("Cost"))), r2(_m(r.get("Price"))), r.get("Date") or ""] for r in rows if (r.get("Status") or "").strip().upper() == "INVENTORY"]}
    jdump(cache_p, cache)
    master = {}
    try:
        con = sqlite3.connect("file:%s?mode=ro&immutable=1" % WH.replace(" ", "%20"), uri=True)
        for st, no, man, model, mt, mp, mw, jw, q2, sku, loc in con.execute(
                "select store,item_no,manufacturer,model,metal_type,metal_purity,metal_weight,jewelry_weight,quality,sku,location from item_master"):
            master[(st, no)] = [man or "", model or "", mt or "", mp or "", mw or "", jw or "", q2 or "", sku or "", loc or ""]
        con.close()
    except Exception as e:
        note("item master", e)
    out = []
    for s in STORES:
        for no, cat, desc, cost, price, d0 in (cache.get(s) or {}).get("rows") or []:
            m = master.get((s, no)) or [""] * 9
            out.append([s, no, cat, desc, cost, price, d0] + m)
    return {"cols": ["store", "no", "cat", "desc", "cost", "price", "date", "brand", "model", "metal", "purity", "metal_wt", "jewelry_wt", "quality", "sku", "location"],
            "rows": out}


def academy():
    p = os.path.join(STATE, "../vortex/academy_catalog.json")
    return jload(p, []) or []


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
    item_cut = (dt.date.today() - dt.timedelta(days=DAYS_ITEMS)).isoformat()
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
            if (not ent or ent.get("mt") != mt or (kind != "discount" and "items" not in ent) or (kind == "discount" and ent.get("v") != 2)) and mt:
                ent = {"mt": mt, "flags": [], "money": {}, "items": []}
                try:
                    if kind == "sold":
                        for r in _xlsx_rows(xp, "Items"):
                            c, p = _f(r.get("Cost")), _f(r.get("Sale Price"))
                            if p is None:
                                continue
                            m = ent["money"].setdefault(r["Store"], {"rev": 0.0, "profit": 0.0})
                            m["rev"] += p
                            m["profit"] += p - (c or 0.0)
                            ent["items"].append({"store": r["Store"], "no": r.get("Ticket/Inv #"), "cat": r.get("Category"),
                                                 "desc": r.get("Description"), "cost": c, "sale": p,
                                                 "margin": _f(r.get("Margin")), "days": r.get("Days On Shelf")})
                        for r in _xlsx_rows(xp, "Flags"):
                            ent["flags"].append({"store": r["Store"], "no": r.get("Ticket/Inv #"), "cat": r.get("Category"),
                                                 "desc": r.get("Description"), "cost": _f(r.get("Cost")),
                                                 "sale": _f(r.get("Sale Price")), "margin": _f(r.get("Margin")),
                                                 "days": r.get("Days On Shelf"), "crit": bool(r.get("Critical?"))})
                    elif kind == "discount":
                        # Preston 12/14: show the allowed discount for the item's age next to each flag
                        age = {}
                        for r in _xlsx_rows(xp, "Items"):
                            age[(r.get("Store"), str(r.get("Item #") or ""))] = (r.get("Days Old"), _f(r.get("OK Discount %")))
                        for r in _xlsx_rows(xp, "Flags"):
                            dd, ok = age.get((r["Store"], str(r.get("Item #") or "")), (None, None))
                            ent["flags"].append({"store": r["Store"], "no": r.get("Item #"), "cat": r.get("Category"),
                                                 "desc": r.get("Description"), "ticket": _f(r.get("Ticket")),
                                                 "sale": _f(r.get("Sale")), "pct": _f(r.get("Discount %")),
                                                 "off": _f(r.get("Discount $")), "loss": bool(r.get("Into a Loss?")),
                                                 "days": dd, "ok": ok})
                        ent["v"] = 2
                    else:
                        for r in _xlsx_rows(xp, "Items"):
                            ent["items"].append({"store": r["Store"], "no": r.get("Ticket"), "cat": r.get("Category"),
                                                 "desc": r.get("Description"), "who": r.get("Associate"),
                                                 "kind": r.get("Kind"), "paid": _f(r.get("Cost Paid")),
                                                 "value": _f(r.get("Est Value")), "margin": _f(r.get("Margin"))})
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
            if day >= item_cut and ent and kind != "discount" and "items" in ent:
                blk["items"] = ent["items"]
            d[kind] = blk
    cache = {k: v for k, v in cache.items() if k in used}
    jdump(cache_p, cache)
    return days


# ───────────────────────────────────────────────────────────── 2b. store view extras (goal, trailing 12, to-dos)
def store_extras():
    out = {"targets": {}, "trail": {}, "todo": {}}
    for p in glob.glob(os.path.join(PROJ, "Bonus Program/data/*/targets.json")):
        m = os.path.basename(os.path.dirname(p))
        t = (jload(p, {}) or {}).get("targets")
        if re.match(r"^\d{4}-\d{2}$", m) and isinstance(t, dict):
            out["targets"][m] = {s: float(t[s]) for s in STORES if t.get(s) is not None}
    # trailing 12 months and year to date, this year vs last, as of the last closed month (same files the CEO scorecard uses)
    try:
        cache_p = os.path.join(STATE, "trail_cache.json")
        cache = jload(cache_p, {}) or {}
        root = os.path.join(PROJ, "Bravo Data Extraction/output/monthly-analytics")
        for folder in sorted((d for d in os.listdir(root) if re.match(r"^\d{4}-\d{2}$", d)), reverse=True):
            kinds = ("t12m-current", "t12m-prior", "ytd-current", "ytd-prior")
            files = {(k, s): os.path.join(root, folder, "%s_%s.xlsx" % (k, s)) for k in kinds for s in STORES}
            if not all(os.path.exists(f) for f in files.values()):
                continue
            sig = "%s|%d" % (folder, int(max(os.path.getmtime(f) for f in files.values())))
            if cache.get("sig") != sig:
                sys.path.insert(0, os.path.join(PROJ, "Bonus Program/bin"))
                import bonus_engine as be
                vals = {}
                for (k, s), f in files.items():
                    vals.setdefault(s, {})[k] = be.parse_eom(f)["net_revenue"]
                cache = {"sig": sig, "month": folder, "stores": vals}
                jdump(cache_p, cache)
            out["trail"] = {"month": cache["month"], "stores": cache["stores"]}
            break
    except Exception as e:
        note("trail", e)
    try:
        con = sqlite3.connect("file:%s?mode=ro&immutable=1" % WH.replace(" ", "%20"), uri=True)
        ud = con.execute("select max(snap_date) from unpriced_snapshot").fetchone()[0]
        up = {s: {"n": 0, "cost": 0.0} for s in STORES}
        for s, n, c in con.execute("select store,count(*),sum(cost) from unpriced_snapshot where snap_date=? group by 1", (ud,)):
            if s in up:
                up[s] = {"n": n, "cost": r2(c)}
        ld = con.execute("select max(snap_date) from layaway_snapshot").fetchone()[0]
        lay = {s: {"n": 0, "late": []} for s in STORES}
        for s, no, cust, due in con.execute("select store,layaway_no,customer,next_due from layaway_snapshot where snap_date=? "
                                            "and next_due is not null and next_due<>'' and next_due<? order by next_due", (ld, ld)):
            base = re.sub(r"-\d+$", "", no or "")
            if s in lay and base not in lay[s].setdefault("_seen", set()):
                lay[s]["_seen"].add(base)
                lay[s]["n"] += 1
                if len(lay[s]["late"]) < 5:
                    lay[s]["late"].append({"no": base, "who": cust, "due": due})
        con.close()
        for v in lay.values():
            v.pop("_seen", None)
        out["todo"] = {"unpriced": {"as_of": ud, "stores": up}, "layaway": {"as_of": ld, "stores": lay}}
    except Exception as e:
        note("todo", e)
    try:      # markdown list per store (same rule as the weekly Markdown check: in stock a year+, no sale price)
        import csv, subprocess
        mdir = os.path.join(PROJ, "Bravo Data Extraction/output")
        cache_p = os.path.join(STATE, "markdown_cache.json")
        cache = jload(cache_p, {}) or {}

        def _read(q):
            # files the cloud drive has evicted fail with "Resource deadlock avoided" until downloaded again
            for k in range(8):
                try:
                    with open(q, newline="", encoding="utf-8-sig", errors="replace") as f:
                        return list(csv.DictReader(f))
                except OSError:
                    if k == 0 and os.path.exists("/usr/bin/brctl"):
                        subprocess.run(["/usr/bin/brctl", "download", q], capture_output=True, timeout=30)
                    time.sleep(4)
            raise OSError("could not read " + os.path.basename(q))

        def _m(x):
            try:
                return float((x or "").replace("$", "").replace(",", "").strip() or 0)
            except ValueError:
                return 0.0
        md, stamps = {}, {}
        for s in STORES:
            fs = sorted(glob.glob(os.path.join(mdir, "*_%s_markdown-verification.csv" % s)),
                        key=lambda q: (os.path.basename(q)[:10], os.path.getmtime(q)), reverse=True)
            for q in fs[:1]:
                as_of = os.path.basename(q)[:10]
                if (cache.get(s) or {}).get("as_of") == as_of:
                    break
                try:
                    rows = _read(q)
                except Exception as e:
                    note("markdown %s" % s, e)
                    break
                ref = dt.date.fromisoformat(as_of)
                items = []
                for row in rows:
                    if (row.get("Status") or "").strip().upper() != "INVENTORY" or _m(row.get("Sale Price")) != 0.0:
                        continue
                    try:
                        d0 = dt.datetime.strptime((row.get("Date") or "").strip(), "%m/%d/%Y").date()
                    except ValueError:
                        continue
                    if (ref - d0).days < 365:
                        continue
                    items.append({"no": (row.get("Number") or "").strip(), "cat": row.get("Category"),
                                  "desc": row.get("Description"), "price": r2(_m(row.get("Price"))), "date": d0.isoformat()})
                items.sort(key=lambda r: -r["price"])
                cache[s] = {"as_of": as_of, "n": len(items), "items": items}
            if cache.get(s):
                md[s] = cache[s]
                stamps[s] = cache[s]["as_of"]
        jdump(cache_p, cache)
        # Preston 12/14: check markdowns off from Bravo. Ticket price on the list day vs the price in tonight's
        # in-stock pull: lower = marked down in Bravo; missing from in-stock = sold or out of stock.
        def _instock(st, on_or_before=None):
            fs = [q for q in glob.glob(os.path.join(mdir, "????-??-??_%s_instock-all.tsv" % st))
                  if on_or_before is None or os.path.basename(q)[:10] <= on_or_before]
            if not fs:
                return None, None
            q = max(fs, key=lambda x: (os.path.basename(x)[:10], os.path.getmtime(x)))
            for k in range(6):
                try:
                    with open(q, newline="", encoding="utf-8-sig", errors="replace") as f:
                        return os.path.basename(q)[:10], {(r.get("Number") or "").strip(): _m(r.get("Price"))
                                                          for r in csv.DictReader(f, delimiter="\t")
                                                          if (r.get("Status") or "").strip().upper() == "INVENTORY"}
                except OSError:
                    if k == 0 and os.path.exists("/usr/bin/brctl"):
                        subprocess.run(["/usr/bin/brctl", "download", q], capture_output=True, timeout=30)
                    time.sleep(4)
            return None, None
        for s, v in list(md.items()):
            try:
                b_day, base = _instock(s, v.get("as_of"))
                n_day, now = _instock(s)
                if not base or not now or n_day <= (b_day or ""):
                    if base:
                        md[s] = dict(v, items=[dict(r, price=r.get("price") or r2(base.get(r["no"]) or 0)) for r in v.get("items") or []])
                    continue
                its, auto = [], {}
                for r in v.get("items") or []:
                    p0 = base.get(r["no"]) or r.get("price") or 0
                    r = dict(r, price=r2(p0))
                    if r["no"] not in now:
                        auto[r["no"]] = {"how": "gone", "on": n_day}
                    elif p0 and now[r["no"]] < p0 - 0.009:
                        auto[r["no"]] = {"how": "lower", "from": r2(p0), "to": r2(now[r["no"]]), "on": n_day}
                    its.append(r)
                md[s] = dict(v, items=its, bravo=auto, bravo_as_of=n_day)
            except Exception as e:
                note("markdown auto %s" % s, e)
        if md:
            out["todo"]["markdown"] = {"as_of": max(stamps.values()), "stores": md}
    except Exception as e:
        note("markdown", e)
    if "markdown" not in out["todo"]:      # keep the last good list rather than blanking the store's screen
        prev_md = ((jload(os.path.join(STATE, "last_data.json"), {}) or {}).get("store", {}).get("todo", {}) or {}).get("markdown")
        if prev_md:
            out["todo"]["markdown"] = prev_md
    return out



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
            return (c if c[:1].isupper() or c[1:2].isupper() else c[:1].upper() + c[1:])[:60]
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
    try:      # lets an open window pick up a new page layout by itself
        data["ui"] = int(os.path.getmtime(os.path.join(out_dir, "index.html")))
    except Exception:
        pass
    for key, fn in (("money", money), ("days", daily), ("store", store_extras), ("roster", roster), ("staff", staff), ("academy", academy), ("ops", ops), ("items", items)):
        try:
            data[key] = fn()
        except Exception as e:
            note(key, e)
            data[key] = prev.get(key) or {}
    try:
        data["ops"].update(ops4())
    except Exception as e:
        note("ops4", e)
    try:
        data["ops"].update(ops3())
    except Exception as e:
        note("ops3", e)
        for k in ("recon", "scrap", "layaway", "assoc"):
            if k in (prev.get("ops") or {}):
                data["ops"][k] = prev["ops"][k]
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
    jdump(os.path.join(STATE, "last_data.json"), {k: data[k] for k in ("money", "days", "store", "roster", "staff", "academy", "ops")})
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
