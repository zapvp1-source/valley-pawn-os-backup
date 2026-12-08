#!/usr/bin/env python3
"""Index Contacts and the phone call log into the Unified Search index (added 2026-12-07).

Joshua, 2026-12-07: "we want all info indexed and available to me at any time." That day a
session could not tell him which vendor had called, and an unknown number (Bradley Plumbing)
cost several rounds. Both sources are read READ-ONLY and are TCC-protected, so this runs from
the launchd agent (through ~/bin/vp-runner's Full Disk Access), never from a chat session.

  contacts  <- ~/Library/Application Support/AddressBook/Sources/*/AddressBook-v22.abcddb
               (same store msgindex.py already uses to name texters)
               FTS5: contacts(name, org, phones, emails, addresses, note, uid UNINDEXED)
  calls     <- ~/Library/Application Support/CallHistoryDB/CallHistory.storedata
               FTS5: calls(person, number, direction, when_text, kind,
                           ts UNINDEXED, duration UNINDEXED, answered UNINDEXED, uid UNINDEXED)
               direction = incoming | outgoing | missed ; ts = Unix epoch ; duration = seconds
               person = the contact name for that number when one exists, else ''.
               The Mac only holds the calls iCloud keeps in Recents (about the last few months).

Each corpus rebuilds in ONE transaction and has a shrink guard, and each is independent: a
failure in one never blocks the other. Usage: peopleindex.py [contacts|calls]  (no arg = both).
Exit 0 = everything asked for succeeded; 3 = a source was unreadable or the guard tripped.
"""
import os, re, sys, glob, time, sqlite3, datetime

HOME = os.path.expanduser("~")
PROJ = os.path.join(HOME, "Documents/Claude/Projects/Unified Search")
DB = os.environ.get("USEARCH_DB") or os.path.join(PROJ, "index.db")
AB_GLOB = os.environ.get("USEARCH_AB_GLOB") or os.path.join(
    HOME, "Library/Application Support/AddressBook/Sources/*/AddressBook-v22.abcddb")
CALLS = os.environ.get("USEARCH_CALLS_DB") or os.path.join(
    HOME, "Library/Application Support/CallHistoryDB/CallHistory.storedata")
APPLE = 978307200
FLOOR = float(os.environ.get("USEARCH_SHRINK_FLOOR", "0.5"))


def norm_phone(s):
    d = re.sub(r"\D", "", s or "")
    return d[-10:] if len(d) >= 10 else d


def text(v):
    if v is None:
        return ""
    if isinstance(v, bytes):
        try:
            return v.decode("utf-8", "ignore")
        except Exception:
            return ""
    return str(v)


def cols(c, table):
    try:
        return [r[1] for r in c.execute("PRAGMA table_info(%s)" % table)]
    except Exception:
        return []


def guard(c, corpus, found):
    if os.environ.get("USEARCH_ALLOW_SHRINK") == "1":
        return True
    row = c.execute("SELECT v FROM meta WHERE k=?", (corpus + "_count",)).fetchone()
    prev = int(row[0]) if row and row[0] else 0
    if found == 0 or (prev > 0 and found < prev * FLOOR):
        print("SHRINK GUARD TRIPPED — ABORT %s: scan found %d items but %d are indexed. "
              "Index left untouched." % (corpus, found, prev), flush=True)
        return False
    return True


def replace(c, corpus, nvals, rows):
    try:
        c.execute("BEGIN")
        c.execute("DELETE FROM %s" % corpus)
        c.executemany("INSERT INTO %s VALUES(%s)" % (corpus, ",".join("?" * nvals)), rows)
        c.execute("INSERT OR REPLACE INTO meta VALUES(?,?)", (corpus + "_indexed_at", str(int(time.time()))))
        c.execute("INSERT OR REPLACE INTO meta VALUES(?,?)", (corpus + "_count", str(len(rows))))
        c.commit()
        return True
    except Exception as ex:
        c.rollback()
        print("%s FAILED (rolled back, index untouched): %s" % (corpus.upper(), ex), flush=True)
        return False


# ---------------- contacts ----------------
def scan_contacts():
    people, book = {}, {}
    for path in glob.glob(AB_GLOB):
        try:
            a = sqlite3.connect("file:%s?mode=ro" % path, uri=True, timeout=30)
            rc = cols(a, "ZABCDRECORD")
            want = [x for x in ("ZFIRSTNAME", "ZLASTNAME", "ZORGANIZATION", "ZNICKNAME", "ZJOBTITLE") if x in rc]
            for row in a.execute("SELECT Z_PK,%s FROM ZABCDRECORD" % ",".join(want)):
                d = dict(zip(want, row[1:]))
                name = " ".join(x for x in (d.get("ZFIRSTNAME"), d.get("ZLASTNAME")) if x)
                if d.get("ZNICKNAME"):
                    name = (name + " (" + d["ZNICKNAME"] + ")").strip()
                org = " ".join(x for x in (d.get("ZORGANIZATION"), d.get("ZJOBTITLE")) if x)
                if not (name or org):
                    continue
                people[(path, row[0])] = {"name": name or org, "org": org, "phones": [], "emails": [],
                                          "addr": [], "note": ""}
            for owner, num, label in a.execute("SELECT ZOWNER,ZFULLNUMBER,ZLABEL FROM ZABCDPHONENUMBER"):
                p = people.get((path, owner))
                if p and num:
                    p["phones"].append(num)
                    k = norm_phone(num)
                    if k:
                        book[k] = p["name"] if (not p["org"] or p["org"] in p["name"]) else "%s (%s)" % (p["name"], p["org"])
            for owner, addr in a.execute("SELECT ZOWNER,ZADDRESS FROM ZABCDEMAILADDRESS"):
                p = people.get((path, owner))
                if p and addr:
                    p["emails"].append(addr)
            try:
                for owner, st, city, state, zc in a.execute(
                        "SELECT ZOWNER,ZSTREET,ZCITY,ZSTATE,ZZIPCODE FROM ZABCDPOSTALADDRESS"):
                    p = people.get((path, owner))
                    if p:
                        p["addr"].append(" ".join(x for x in (st, city, state, zc) if x))
            except Exception:
                pass
            try:
                for owner, note in a.execute("SELECT ZCONTACT,ZTEXT FROM ZABCDNOTE"):
                    p = people.get((path, owner))
                    if p and note:
                        p["note"] = text(note)[:4000]
            except Exception:
                pass
            a.close()
        except Exception as ex:
            print("  WARN: contacts store %s unreadable: %s" % (path, ex), flush=True)
    rows = [(p["name"][:300], p["org"][:300], " | ".join(p["phones"])[:1000], " | ".join(p["emails"])[:1000],
             " | ".join(p["addr"])[:2000], p["note"], "%s:%s" % (os.path.basename(os.path.dirname(k[0])), k[1]))
            for k, p in people.items()]
    return rows, book


def build_contacts(c):
    rows, book = scan_contacts()
    print("found %d contacts" % len(rows), flush=True)
    c.execute("""CREATE VIRTUAL TABLE IF NOT EXISTS contacts USING fts5(
        name, org, phones, emails, addresses, note, uid UNINDEXED, tokenize="porter unicode61")""")
    c.commit()
    if not guard(c, "contacts", len(rows)):
        return False, book
    ok = replace(c, "contacts", 7, rows)
    if ok:
        print("CONTACTS DONE: %d indexed" % len(rows), flush=True)
    return ok, book


# ---------------- calls ----------------
def scan_calls(book):
    if not os.path.exists(CALLS):
        print("CALLS: store not found at %s" % CALLS, flush=True)
        return None
    try:
        a = sqlite3.connect("file:%s?mode=ro" % CALLS, uri=True, timeout=30)
        rc = cols(a, "ZCALLRECORD")
    except Exception as ex:
        print("CALLS: store unreadable: %s" % ex, flush=True)
        return None
    if not rc:
        print("CALLS: store unreadable or ZCALLRECORD missing (permission?)", flush=True)
        return None

    def col(name, default="NULL"):
        return name if name in rc else default
    # newer macOS keeps the number in a ZHANDLE table joined through Z_<n>REMOTEPARTICIPANTHANDLES
    handles = {}
    try:
        jt = [r[0] for r in a.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%REMOTEPARTICIPANTHANDLES'")]
        if jt:
            jc = cols(a, jt[0])
            rec = next((x for x in jc if "REMOTEPARTICIPANTCALLS" in x), None)
            han = next((x for x in jc if "REMOTEPARTICIPANTHANDLES" in x), None)
            if rec and han:
                for rid, val in a.execute("SELECT j.%s, h.ZVALUE FROM %s j JOIN ZHANDLE h ON h.Z_PK = j.%s" % (rec, jt[0], han)):
                    handles.setdefault(rid, text(val))
    except Exception:
        pass
    rows = []
    q = "SELECT Z_PK,%s,%s,%s,%s,%s,%s,%s,%s FROM ZCALLRECORD" % (
        col("ZADDRESS"), col("ZDATE"), col("ZDURATION"), col("ZORIGINATED"), col("ZANSWERED"),
        col("ZNAME"), col("ZCALLTYPE"), col("ZUNIQUE_ID"))
    for pk, addr, date, dur, orig, ans, name, ctype, uid in a.execute(q):
        if date is None:
            continue
        number = text(addr).strip() or handles.get(pk, "")
        ts = int(date + APPLE)
        dur = int(dur or 0)
        direction = "outgoing" if orig else ("incoming" if ans else "missed")
        person = book.get(norm_phone(number), "") or text(name).strip()
        kind = {1: "phone", 8: "FaceTime video", 16: "FaceTime audio"}.get(ctype, "phone")
        try:
            wt = datetime.datetime.fromtimestamp(ts).strftime("%a %Y-%m-%d %I:%M %p")
        except Exception:
            continue
        wt += "  %d min %02d sec" % (dur // 60, dur % 60) if dur else "  (not connected)"
        rows.append((person[:300], number[:100], direction, wt, kind, ts, dur, 1 if ans else 0, text(uid) or str(pk)))
    a.close()
    return rows


def build_calls(c, book):
    rows = scan_calls(book)
    if rows is None:
        return False
    print("found %d calls" % len(rows), flush=True)
    c.execute("""CREATE VIRTUAL TABLE IF NOT EXISTS calls USING fts5(
        person, number, direction, when_text, kind,
        ts UNINDEXED, duration UNINDEXED, answered UNINDEXED, uid UNINDEXED, tokenize="unicode61")""")
    c.commit()
    if not guard(c, "calls", len(rows)):
        return False
    ok = replace(c, "calls", 9, rows)
    if ok:
        print("CALLS DONE: %d indexed" % len(rows), flush=True)
    return ok


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else "both"
    c = sqlite3.connect(DB, timeout=180)
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT)")
    c.commit()
    ok, book = True, {}
    if what in ("both", "contacts"):
        good, book = build_contacts(c)
        ok = ok and good
    else:
        _, book = scan_contacts()
    if what in ("both", "calls"):
        ok = build_calls(c, book) and ok
    sys.exit(0 if ok else 3)


if __name__ == "__main__":
    main()
