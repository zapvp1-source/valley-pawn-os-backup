#!/usr/bin/env python3
"""Index Apple Calendar into the Unified Search index (added 2026-12-07, Joshua's ask).

Apple Calendar is Joshua's calendar of record. It holds every account he sees in the
Calendar app: iCloud (Family, Work, Calendar), Google (jdavis@fcfpawn.com, Valley Pawn
Operations), Gusto, "Found in Mail" (flights, hotels, car rentals), Birthdays, and the
"Scheduled Reminders" overlay. Reads the Calendar store READ-ONLY:
  ~/Library/Group Containers/group.com.apple.calendar/Calendar.sqlitedb
(TCC-protected; the launchd agent reads it through ~/bin/vp-runner's Full Disk Access).

One row per OCCURRENCE: recurring events are expanded from Apple's own OccurrenceCache
(about 2 years back to 2 years ahead). Older one-off events that are outside that cache
are added from CalendarItem so history stays searchable.

Writes the `calendar` FTS5 table in index.db. Columns:
  title, location, notes, calendar_name, when_text   (searchable)
  start, end, all_day, uid                           (UNINDEXED; start/end are Unix epoch)
`when_text` is local time, e.g. "Wed 2026-12-09 10:00 AM-12:00 PM" or "Thu 2026-12-10 (all day)".
For an all-day event `start` is local midnight of that date.

Safety: the whole rebuild is ONE transaction (DELETE + INSERT commit together), and a
shrink guard aborts before any write if the scan returns 0 rows or under half the last count.
Never edits the Calendar store.
"""
import os, sys, time, sqlite3, datetime

HOME = os.path.expanduser("~")
PROJ = os.path.join(HOME, "Documents/Claude/Projects/Unified Search")
DB = os.environ.get("USEARCH_DB") or os.path.join(PROJ, "index.db")
CAL = os.environ.get("USEARCH_CAL_DB") or os.path.join(
    HOME, "Library/Group Containers/group.com.apple.calendar/Calendar.sqlitedb")
APPLE = 978307200          # seconds between 1970-01-01 and 2001-01-01
MAXTEXT = 20000
FLOOR = float(os.environ.get("USEARCH_SHRINK_FLOOR", "0.5"))


def when_text(start_apple, end_apple, all_day):
    try:
        if all_day:
            d = datetime.datetime.utcfromtimestamp(start_apple + APPLE)
            return d.strftime("%a %Y-%m-%d") + " (all day)", int(time.mktime(d.date().timetuple()))
        s = datetime.datetime.fromtimestamp(start_apple + APPLE)
        txt = s.strftime("%a %Y-%m-%d %I:%M %p")
        if end_apple:
            e = datetime.datetime.fromtimestamp(end_apple + APPLE)
            txt += "-" + (e.strftime("%I:%M %p") if e.date() == s.date() else e.strftime("%a %Y-%m-%d %I:%M %p"))
        return txt, int(start_apple + APPLE)
    except Exception:
        return "", 0


def scan():
    c = sqlite3.connect("file:%s?mode=ro" % CAL, uri=True, timeout=60)
    rows, seen = [], set()
    base = """SELECT ci.ROWID, ci.summary, loc.title, loc.address, ci.description, cal.title,
                     ci.all_day, ci.UUID, %s
              FROM %s
              LEFT JOIN Calendar cal ON cal.ROWID = ci.calendar_id
              LEFT JOIN Location loc ON loc.ROWID = ci.location_id"""
    # 1) every occurrence Apple has expanded (recurring events included)
    q1 = base % ("oc.occurrence_date, oc.occurrence_end_date",
                 "OccurrenceCache oc JOIN CalendarItem ci ON ci.ROWID = oc.event_id")
    # 2) one-off events outside the cache window (older history)
    q2 = (base % ("ci.start_date, ci.end_date", "CalendarItem ci")) + \
         " WHERE ci.start_date IS NOT NULL AND NOT EXISTS (SELECT 1 FROM OccurrenceCache o WHERE o.event_id = ci.ROWID)"
    for q in (q1, q2):
        for rid, summ, ltitle, laddr, desc, calname, all_day, uuid, s, e in c.execute(q):
            if s is None or not (summ or desc):
                continue
            key = (rid, int(s))
            if key in seen:
                continue
            seen.add(key)
            wt, start_epoch = when_text(s, e, all_day)
            if not start_epoch:
                continue
            end_epoch = int(e + APPLE) if e else start_epoch
            loc = " ".join(x for x in (ltitle, laddr) if x and x != ltitle or x == ltitle and x)
            if ltitle and laddr and laddr.startswith(ltitle):
                loc = laddr
            rows.append(((summ or "")[:1000], (loc or "")[:1000], (desc or "")[:MAXTEXT],
                         (calname or "")[:300], wt, start_epoch, end_epoch,
                         1 if all_day else 0, "%s:%d" % (uuid or rid, int(s))))
    c.close()
    return rows


def build():
    t0 = time.time()
    if not os.path.exists(CAL):
        print("CALENDAR ABORT: store not found at %s" % CAL, flush=True)
        sys.exit(3)
    rows = scan()
    print("found %d calendar occurrences" % len(rows), flush=True)

    c = sqlite3.connect(DB, timeout=180)
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("""CREATE VIRTUAL TABLE IF NOT EXISTS calendar USING fts5(
        title, location, notes, calendar_name, when_text,
        start UNINDEXED, end UNINDEXED, all_day UNINDEXED, uid UNINDEXED,
        tokenize="porter unicode61")""")
    c.execute("CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT)")
    c.commit()

    # shrink guard (same rule as the other corpora): never wipe on an empty or implausibly small scan
    if os.environ.get("USEARCH_ALLOW_SHRINK") != "1":
        row = c.execute("SELECT v FROM meta WHERE k='calendar_count'").fetchone()
        prev = int(row[0]) if row and row[0] else 0
        if len(rows) == 0 or (prev > 0 and len(rows) < prev * FLOOR):
            print("SHRINK GUARD TRIPPED — ABORT calendar: scan found %d items but %d are indexed. "
                  "Index left untouched." % (len(rows), prev), flush=True)
            sys.exit(3)

    try:
        c.execute("BEGIN")
        c.execute("DELETE FROM calendar")
        c.executemany("INSERT INTO calendar VALUES(?,?,?,?,?,?,?,?,?)", rows)
        c.execute("INSERT OR REPLACE INTO meta VALUES('calendar_indexed_at',?)", (str(int(time.time())),))
        c.execute("INSERT OR REPLACE INTO meta VALUES('calendar_count',?)", (str(len(rows)),))
        c.commit()
    except Exception as ex:
        c.rollback()
        print("CALENDAR FAILED (rolled back, index untouched): %s" % ex, flush=True)
        sys.exit(1)
    print("CALENDAR DONE: %d occurrences indexed in %ds" % (len(rows), time.time() - t0), flush=True)


if __name__ == "__main__":
    build()
