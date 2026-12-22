#!/usr/bin/env python3
"""Customer account answers - nightly lookup table (2026-12-19, FLEET_INTAKE 2026-12-18 11:20).

Builds accounts.sqlite from files the Bravo pipeline ALREADY pulls every night (no new Bravo work):
  <date>_<STORE>_loan-reminders.csv            open loans: ticket, item, amount, loan date, due date, customer
  <date>_<STORE>_reminder-phones.csv           customer name -> phone (last 120 days of loan customers)
  <date>_<STORE>_layaway-detail-panel.csv      active layaways: item, total, BALANCE, next due, final due
Uses the newest date for which all five stores have all three files. Read-only on the inputs.
Extra phone sources (same ones the loan-reminder planner uses, newest file per customer name wins):
  *_<STORE>_forfeiture-winback-comparison-contacts.csv (weekly, full customer list), *_<STORE>_chekkit-invites-range.csv
Birthday: *_<STORE>_forfeiture-winback-comparison-birthdays.csv (weekly). Bravo gives MONTH + DAY only, no year.
"""
import csv, glob, json, os, re, sqlite3, sys, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "..", "..", "Bravo Data Extraction", "output")
DB = os.path.join(HERE, "accounts.sqlite")
STORES = ["CUL", "HAR", "LEX", "ROA", "WAY"]
STORE_NAMES = {"CUL": "Culpeper", "HAR": "Harrisonburg", "LEX": "Lexington", "ROA": "Roanoke", "WAY": "Waynesboro"}
KINDS = ["loan-reminders.csv", "reminder-phones.csv", "layaway-detail-panel.csv"]

def digits(p):
    d = re.sub(r"\D", "", p or "")
    return d[-10:] if len(d) >= 10 else ""

def name_key(n):
    return " ".join(re.sub(r"[^A-Z ]", " ", (n or "").upper()).split())

def money(s):
    s = (s or "").replace("$", "").replace(",", "").strip()
    try: return round(float(s), 2)
    except ValueError: return None

def mdy(s):
    try: return dt.datetime.strptime((s or "").strip(), "%m/%d/%Y").date().isoformat()
    except ValueError: return None

CORE = ["loan-reminders.csv", "layaway-detail-panel.csv"]   # 12/21: phones come from every list on disk, so a late phone file never holds a build

def newest_per_store(out_dir):
    """{store: newest date that has that store's loan + layaway files}. Stores refresh independently (12/21: a late
    Roanoke file held every store on Saturday's data until 10:29)."""
    out = {}
    for st in STORES:
        ds = sorted({os.path.basename(f)[:10] for f in glob.glob(os.path.join(out_dir, "20??-??-??_%s_loan-reminders.csv" % st))}, reverse=True)
        for d in ds:
            if all(os.path.exists(os.path.join(out_dir, f"{d}_{st}_{k}")) for k in CORE):
                out[st] = d; break
    return out

def signature(out_dir):
    """What the build depends on; unchanged signature = nothing to do."""
    per = newest_per_store(out_dir)
    extra = []
    for pat in ("*_forfeiture-winback-comparison-contacts.csv", "*_chekkit-invites-range.csv", "*_reminder-phones.csv", "*_forfeiture-winback-comparison-birthdays.csv"):
        fs = glob.glob(os.path.join(out_dir, pat)); extra.append(max([os.path.getmtime(f) for f in fs] or [0]))
    cfgp = os.path.join(HERE, "..", "..", "Valley Pawn OS", "fleet", "account_answers_config.json")
    extra.append(os.path.getmtime(cfgp) if os.path.exists(cfgp) else 0)
    return json.dumps([per, extra])

def newest_complete_date(out_dir):
    dates = sorted({os.path.basename(f)[:10] for f in glob.glob(os.path.join(out_dir, "20??-??-??_*_loan-reminders.csv"))}, reverse=True)
    for d in dates:
        if all(os.path.exists(os.path.join(out_dir, f"{d}_{s}_{k}")) for s in STORES for k in KINDS):
            return d
    return None

def parse_panel(texts):
    parts = [p.rsplit("@", 2)[0] for p in texts.split("|")]
    out, i = {}, 0
    while i < len(parts):
        if parts[i].endswith(":"):
            lab = parts[i][:-1]
            val = parts[i + 1] if i + 1 < len(parts) and not parts[i + 1].endswith(":") else ""
            out.setdefault(lab, val); i += 2 if val else 1
        else:
            i += 1
    return out

def build(out_dir=OUT_DIR, db=DB):
    per = newest_per_store(out_dir)
    if len(per) < len(STORES):
        sys.exit("FATAL: a store has no loan + layaway files at all: %s" % sorted(set(STORES) - set(per)))
    d = min(per.values())
    tmp = db + ".tmp"
    if os.path.exists(tmp): os.remove(tmp)
    c = sqlite3.connect(tmp)
    c.executescript("""
    CREATE TABLE meta(k TEXT PRIMARY KEY, v TEXT);
    CREATE TABLE customers(store TEXT, name TEXT, name_key TEXT, phone TEXT, email TEXT, dnt TEXT, dob TEXT);
    CREATE TABLE loans(store TEXT, ticket TEXT, customer_key TEXT, customer TEXT, item TEXT, category TEXT,
                       amount REAL, loan_date TEXT, due_date TEXT, pull_date TEXT, last_payment TEXT, status TEXT);
    CREATE TABLE layaways(store TEXT, number TEXT, customer_key TEXT, customer TEXT, item TEXT, total REAL,
                          balance REAL, next_due TEXT, final_due TEXT, last_payment TEXT);
    CREATE INDEX ix_cust_phone ON customers(phone); CREATE INDEX ix_cust_name ON customers(store, name_key);
    CREATE INDEX ix_loan_cust ON loans(store, customer_key); CREATE INDEX ix_lay_cust ON layaways(store, customer_key);
    """)
    counts = {}
    for s in STORES:
        base = os.path.join(out_dir, f"{per[s]}_{s}_")
        people = {}   # name_key -> [name, phone, email, dnt, file mtime]
        srcs = [(f"*_{s}_forfeiture-winback-comparison-contacts.csv", "Name", "Phone", "E-Mail"),
                (f"*_{s}_chekkit-invites-range.csv", "first_name", "phone", "email"),
                (f"*_{s}_reminder-phones.csv", "first_name", "phone", "email")]
        for pat, nc, pc, ec in srcs:
            for fp in glob.glob(os.path.join(out_dir, pat)):
                mt = os.path.getmtime(fp)
                with open(fp, newline="", encoding="utf-8-sig") as f:
                    for r in csv.DictReader(f):
                        nm = (r.get(nc, "") + " " + r.get("last_name", "")).strip()
                        k, ph = name_key(nm), digits(r.get(pc))
                        if k and ph and (k not in people or mt > people[k][4]):
                            people[k] = [nm, ph, r.get(ec, ""), r.get("dnt", ""), mt]
        bdays, bmt = {}, {}
        for fp in glob.glob(os.path.join(out_dir, f"*_{s}_forfeiture-winback-comparison-birthdays.csv")):
            mt = os.path.getmtime(fp)
            with open(fp, newline="", encoding="utf-8-sig") as f:
                for r in csv.DictReader(f):
                    k, b = name_key(r.get("Name")), (r.get("Birthday") or "").strip()
                    try: b = dt.datetime.strptime(b, "%B %d").strftime("%m-%d")
                    except ValueError: b = ""
                    if k and b and mt >= bmt.get(k, 0): bdays[k], bmt[k] = b, mt
        rows = [(s, v[0], k, v[1], v[2], v[3], bdays.get(k)) for k, v in people.items()]
        c.executemany("INSERT INTO customers VALUES(?,?,?,?,?,?,?)", rows)
        with open(base + "loan-reminders.csv", newline="", encoding="utf-8-sig") as f:
            lrows = [(s, r["Ticket Number"], name_key(r["Customer"]), r["Customer"], r["Full Description"], r["Category"],
                      money(r["Loan Amount"]), mdy(r["Disposition Date"]), mdy(r["Due Date"]), mdy(r["Pull Date"]),
                      mdy(r.get("Last Payment")), r["Disposition"]) for r in csv.DictReader(f)
                     if (r.get("Disposition") or "").upper() == "ON LOAN"]
        c.executemany("INSERT INTO loans VALUES(?,?,?,?,?,?,?,?,?,?,?,?)", lrows)
        with open(base + "layaway-detail-panel.csv", newline="", encoding="utf-8-sig") as f:
            yrows = []
            for r in csv.DictReader(f):
                p = parse_panel(r["texts"])
                yrows.append((s, p.get("Layaway Number", r["layaway"]), name_key(p.get("Customer")), p.get("Customer"),
                              p.get("Tag Description"), money(p.get("Layaway Amount")), money(p.get("Balance")),
                              mdy(p.get("Next Due")), mdy(p.get("Due Date")), mdy(p.get("Last Payment"))))
        c.executemany("INSERT INTO layaways VALUES(?,?,?,?,?,?,?,?,?,?)", yrows)
        counts[s] = (len(rows), len(lrows), len(yrows))
    # Internal test account(s) (Joshua 12/20) - never in Bravo; see fleet/account_answers_config.json test_accounts
    try:
        tcfg = json.load(open(os.path.join(HERE, "..", "..", "Valley Pawn OS", "fleet", "account_answers_config.json")))
    except Exception:
        tcfg = {}
    today = dt.date.fromisoformat(d)
    iso = lambda n: (today + dt.timedelta(days=n)).isoformat()
    for t in tcfg.get("test_accounts", []):
        k = name_key(t["name"])
        c.execute("INSERT INTO customers VALUES(?,?,?,?,?,?,?)", (t["store"], t["name"], k, digits(t["phone"]), "", "", t["birthday"]))
        for L in t.get("loans", []):
            c.execute("INSERT INTO loans VALUES(?,?,?,?,?,?,?,?,?,?,?,?)", (t["store"], L["ticket"], k, t["name"], L["item"], L.get("category", "Test"),
                      L["amount"], iso(-L["loan_days_ago"]), iso(L["due_in_days"]), iso(L["due_in_days"] + 16), None, "ON LOAN"))
        for Y in t.get("layaways", []):
            c.execute("INSERT INTO layaways VALUES(?,?,?,?,?,?,?,?,?,?)", (t["store"], Y["number"], k, t["name"], Y["item"], Y["total"],
                      Y["balance"], iso(Y["next_due_in_days"]), iso(Y["final_due_in_days"]), None))
    c.executemany("INSERT INTO meta VALUES(?,?)", [("test_accounts", str(len(tcfg.get("test_accounts", [])))), ("as_of", d), ("built", dt.datetime.now().isoformat(timespec="seconds")),
                                                   ("dob_loaded", "month_day"), ("as_of_by_store", json.dumps(per)), ("signature", signature(out_dir)), ("counts", repr(counts))])
    c.commit(); c.close(); os.replace(tmp, db)
    return d, counts

if __name__ == "__main__":
    d, counts = build()
    print("as_of", d)
    for s, (cu, lo, la) in counts.items():
        print(f"{s}: customers {cu}, open loans {lo}, active layaways {la}")
