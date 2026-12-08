#!/usr/bin/env python3
"""Index Guesty reservations and the per-property vendor list into Unified Search (added 2026-12-07).

Joshua, 2026-12-07: "create the vendor list per property, and the guesty index."

  vendors  <- Unified Search/vendors.csv  (THE master list; edit that file, the index follows)
              FTS5: vendors(property, trade, company, contact, phone, email, status, notes)
  guesty   <- the newer of:
                ~/Library/CloudStorage/GoogleDrive-jdavis@fcfpawn.com/My Drive/Bald Rock Data/guesty_snapshot.json
                    (written hourly by com.valleypawn.guesty-pull once the Guesty API keys are saved)
                Unified Search/guesty_seed.tsv   (hand pull from the signed-in Guesty app)
              FTS5: guesty(guest, code, channel, status, when_text, property,
                           check_in UNINDEXED, check_out UNINDEXED, guests UNINDEXED,
                           payout UNINDEXED, fare UNINDEXED)
              check_in / check_out are YYYY-MM-DD. meta.guesty_source_at = when the data was pulled
              from Guesty (epoch); meta.guesty_source = which file was used. ALWAYS read
              guesty_source_at before trusting it: the seed file does not update itself.

Each table rebuilds in one transaction; an empty source never wipes a table. Exit 0 ok, 3 on a guard.
"""
import os, sys, csv, json, time, sqlite3, datetime

HOME = os.path.expanduser("~")
PROJ = os.path.dirname(os.path.abspath(__file__))
DB = os.environ.get("USEARCH_DB") or os.path.join(PROJ, "index.db")
VENDORS = os.environ.get("USEARCH_VENDORS") or os.path.join(PROJ, "vendors.csv")
SEED = os.environ.get("USEARCH_GUESTY_SEED") or os.path.join(PROJ, "guesty_seed.tsv")
SNAP = os.environ.get("USEARCH_GUESTY_SNAP") or os.path.join(
    HOME, "Library/CloudStorage/GoogleDrive-jdavis@fcfpawn.com/My Drive/Bald Rock Data/guesty_snapshot.json")
PROPERTY = "282 Bald Rock"
CH = {"airbnb2": "Airbnb", "airbnb": "Airbnb", "vrbolite": "VRBO", "homeaway2": "VRBO", "vrbo": "VRBO",
      "manual": "Direct", "website": "Direct", "be-api": "Direct"}


def when(ci, co):
    try:
        a = datetime.date.fromisoformat(ci); b = datetime.date.fromisoformat(co)
        return "%s to %s (%d nights)" % (a.strftime("%a %Y-%m-%d"), b.strftime("%a %Y-%m-%d"), (b - a).days)
    except Exception:
        return "%s to %s" % (ci, co)


def from_seed():
    rows = []
    for line in open(SEED, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line or line.startswith("#"):
            continue
        p = line.split("|")
        if len(p) < 9:
            continue
        ci, co, st, code, src, g, name, pay, fare = p[:9]
        rows.append((name, code, CH.get(src.lower(), src), st, when(ci, co), PROPERTY, ci, co, g, pay, fare))
    return rows, int(os.stat(SEED).st_mtime)


def from_snap():
    j = json.load(open(SNAP, encoding="utf-8"))
    rows = []
    for r in j.get("reservations") or []:
        ci = (r.get("checkInDateLocalized") or r.get("checkIn") or "")[:10]
        co = (r.get("checkOutDateLocalized") or r.get("checkOut") or "")[:10]
        if not ci:
            continue
        src = ((r.get("integration") or {}).get("platform") or r.get("source") or "")
        m = r.get("money") or {}
        rows.append(((r.get("guest") or {}).get("fullName") or "", r.get("confirmationCode") or "",
                     CH.get(str(src).lower(), str(src)), r.get("status") or "", when(ci, co), PROPERTY, ci, co,
                     str(r.get("guestsCount") or ""), str(m.get("hostPayout") or ""), str(m.get("fareAccommodation") or "")))
    try:
        at = int(datetime.datetime.fromisoformat(j["pulled_at"]).timestamp())
    except Exception:
        at = int(os.stat(SNAP).st_mtime)
    return rows, at


def guesty(c):
    best = None
    for name, fn, path in (("guesty_snapshot.json", from_snap, SNAP), ("guesty_seed.tsv", from_seed, SEED)):
        if os.path.exists(path):
            try:
                rows, at = fn()
                if rows and (best is None or at > best[1]):
                    best = (rows, at, name)
            except Exception as e:
                print("  guesty: could not read %s (%s)" % (name, e))
    if not best:
        print("  guesty: no readable source; table left as is"); return 3
    rows, at, name = best
    c.execute("""CREATE VIRTUAL TABLE IF NOT EXISTS guesty USING fts5(guest, code, channel, status, when_text, property,
        check_in UNINDEXED, check_out UNINDEXED, guests UNINDEXED, payout UNINDEXED, fare UNINDEXED,
        tokenize="porter unicode61")""")
    c.execute("DELETE FROM guesty")
    c.executemany("INSERT INTO guesty VALUES(?,?,?,?,?,?,?,?,?,?,?)", rows)
    for k, v in (("guesty_indexed_at", int(time.time())), ("guesty_count", len(rows)), ("guesty_source_at", at), ("guesty_source", name)):
        c.execute("INSERT OR REPLACE INTO meta VALUES(?,?)", (k, str(v)))
    c.commit()
    print("  guesty: %d reservations from %s (pulled %s)" % (len(rows), name, time.strftime("%m/%d %I:%M %p", time.localtime(at))))
    return 0


def vendors(c):
    if not os.path.exists(VENDORS):
        print("  vendors: vendors.csv missing; table left as is"); return 3
    rows = [(r.get("property", ""), r.get("trade", ""), r.get("company", ""), r.get("contact", ""), r.get("phone", ""),
             r.get("email", ""), r.get("status", ""), r.get("notes", "")) for r in csv.DictReader(open(VENDORS, encoding="utf-8"))
            if (r.get("property") or "").strip()]
    old = c.execute("SELECT v FROM meta WHERE k='vendors_count'").fetchone()
    if not rows or (old and len(rows) < 0.5 * int(old[0])):
        print("  vendors: GUARD, %d rows read vs %s indexed; table left as is" % (len(rows), old and old[0])); return 3
    c.execute("""CREATE VIRTUAL TABLE IF NOT EXISTS vendors USING fts5(property, trade, company, contact, phone, email,
        status, notes, tokenize="porter unicode61")""")
    c.execute("DELETE FROM vendors")
    c.executemany("INSERT INTO vendors VALUES(?,?,?,?,?,?,?,?)", rows)
    for k, v in (("vendors_indexed_at", int(time.time())), ("vendors_count", len(rows))):
        c.execute("INSERT OR REPLACE INTO meta VALUES(?,?)", (k, str(v)))
    c.commit()
    print("  vendors: %d rows" % len(rows))
    return 0


def main():
    print(time.strftime("%Y-%m-%d %H:%M:%S") + " propindex")
    c = sqlite3.connect(DB, timeout=120)
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT)")
    rc = 0
    for fn in (guesty, vendors):
        try:
            rc = max(rc, fn(c))
        except Exception as e:
            c.rollback(); rc = 3
            print("  %s FAILED: %s" % (fn.__name__, e))
    return rc


if __name__ == "__main__":
    sys.exit(main())
