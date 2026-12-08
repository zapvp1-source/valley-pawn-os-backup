#!/usr/bin/env python3
"""weekbrief.py — one-pass "what's lined up" brief from the Unified Search index (2026-12-07).

Joshua: "I want all my info at my fingertips without asking several times." This reads the
calendar, texts and mail for one topic and one date range in a single pass, READ-ONLY.

  python3 weekbrief.py --topic "bald rock,verona,282" [--days 7] [--back 14] [--start YYYY-MM-DD]
                       [--db /path/to/index.db] [--no-mail] [--all-calendars]

  --topic   comma-separated words; a text thread or email is included when any word appears
  --days    how far ahead the calendar section looks (default 7, from --start or today)
  --back    how many days back texts and mail are read (default 14)
From a session (device_bash): --db "$HOME/mnt/unified-search/index.db"

Sections: CALENDAR (every event in range) / CALLS (the phone log) / TEXT THREADS (the whole recent thread with each
person or business that mentioned the topic, newest last) / MAIL (matching messages, newest first).
Vendor time windows usually live in the TEXT section; calendar entries Joshua typed himself are
often placeholders at 8 or 9 AM. Report both and say which is which.
"""
import os, sys, time, sqlite3, argparse, datetime

HOME = os.path.expanduser("~")
DEFAULT_DB = os.path.join(HOME, "Documents/Claude/Projects/Unified Search/index.db")
NOISE_CALS = ("Scheduled Reminders", "Valley Pawn Operations", "Gusto: Valley Pawn reminders", "Birthdays")


def lt(ts, fmt="%a %m/%d %I:%M %p"):
    return datetime.datetime.fromtimestamp(ts).strftime(fmt)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--topic", default="")
    p.add_argument("--days", type=int, default=7)
    p.add_argument("--back", type=int, default=14)
    p.add_argument("--start")
    p.add_argument("--db", default=DEFAULT_DB)
    p.add_argument("--no-mail", action="store_true")
    p.add_argument("--all-calendars", action="store_true")
    a = p.parse_args()
    words = [w.strip().lower() for w in a.topic.split(",") if w.strip()]
    day0 = datetime.datetime.strptime(a.start, "%Y-%m-%d") if a.start else \
        datetime.datetime.combine(datetime.date.today(), datetime.time())
    t0 = int(time.mktime(day0.timetuple())); t1 = t0 + a.days * 86400
    since = int(time.time()) - a.back * 86400
    c = sqlite3.connect("file:%s?mode=ro" % a.db, uri=True, timeout=60)
    meta = dict(c.execute("SELECT k,v FROM meta"))

    def fresh(k):
        v = meta.get(k)
        return lt(int(v), "%m/%d %I:%M %p") if v else "NOT BUILT"
    print("INDEX FRESHNESS  calendar %s | texts %s | mail %s" % (
        fresh("calendar_indexed_at"), fresh("msgs_indexed_at"), fresh("mail_recent_at") if meta.get("mail_recent_at") else fresh("mail_indexed_at")))
    try:
        ga = meta.get("guesty_source_at")
        d0 = day0.strftime("%Y-%m-%d"); d1 = (day0 + datetime.timedelta(days=a.days)).strftime("%Y-%m-%d")
        print("\n=== GUESTY (282 Bald Rock) guests %s to %s   [booking data pulled %s] ===" % (
            d0, d1, lt(int(ga), "%m/%d %I:%M %p") if ga else "NEVER"))
        rows = c.execute("SELECT when_text, guest, channel, guests, code FROM guesty WHERE status='confirmed' "
                         "AND check_in < ? AND check_out > ? ORDER BY check_in", (d1, d0)).fetchall()
        for r in rows:
            print("  %s  %s  %s  %s guests  %s" % r)
        if not rows:
            print("  no guests in the house in this window")
        nx = c.execute("SELECT when_text, guest, channel FROM guesty WHERE status='confirmed' AND check_in >= ? "
                       "ORDER BY check_in LIMIT 1", (d1,)).fetchone()
        if nx:
            print("  next arrival after the window: %s  %s  %s" % nx)
    except sqlite3.OperationalError:
        print("\n=== GUESTY: not indexed yet ===")

    print("\n=== CALENDAR %s to %s ===" % (day0.strftime("%a %m/%d"), lt(t1 - 1, "%a %m/%d")))
    try:
        for wt, cal, title, loc, notes in c.execute(
                "SELECT when_text,calendar_name,title,location,substr(notes,1,160) FROM calendar "
                "WHERE start>=? AND start<? ORDER BY start", (t0, t1)):
            if not a.all_calendars and cal in NOISE_CALS:
                continue
            print("%-34s [%s] %s%s" % (wt, cal, title.strip(), ("  @ " + loc) if loc else ""))
    except sqlite3.OperationalError as e:
        print("calendar not available:", e)

    print("\n=== TEXT THREADS mentioning the topic (last %d days) ===" % a.back)
    rows = list(c.execute("SELECT ts,from_me,person,handle,body FROM msgs WHERE ts>? ORDER BY ts", (since,)))
    hit = []
    for ts, me, person, handle, body in rows:
        b = (body or "").lower()
        if handle and words and any(w in b for w in words) and handle not in hit:
            hit.append(handle)
    for h in hit:
        thread = [r for r in rows if r[3] == h]
        name = next((r[2] for r in thread if r[2] and not r[1]), None) or thread[0][2] or h
        print("\n--- %s (%s) ---" % (name, h))
        for ts, me, person, handle, body in thread[-25:]:
            print("%s  %s  %s" % (lt(ts, "%m/%d %I:%M %p"), "ME " if me else "IN ", (body or "").replace("\n", " ")[:500]))
    if not hit:
        print("(none)")

    print("\n=== CALLS (last %d days, newest first) ===" % a.back)
    try:
        topic_people = set()
        for h in hit:
            d = "".join(ch for ch in h if ch.isdigit())[-10:]
            if d:
                topic_people.add(d)
        n = 0
        for person, number, direction, wt in c.execute(
                "SELECT person,number,direction,when_text FROM calls WHERE ts>? ORDER BY ts DESC", (since,)):
            d = "".join(ch for ch in (number or "") if ch.isdigit())[-10:]
            star = "*" if d in topic_people else " "
            print("%s %-9s %-34s %s  %s" % (star, direction, wt, number, person))
            n += 1
            if n >= 80:
                break
        if not n:
            print("(none)")
        else:
            print("(* = same number as a text thread above)")
    except sqlite3.OperationalError as e:
        print("call log not available:", e)

    if not a.no_mail:
        print("\n=== MAIL mentioning the topic (last %d days, newest first) ===" % a.back)
        seen, out = set(), []
        for ts, subj, sender, mb, body in c.execute(
                "SELECT ts,subject,sender,mailbox,substr(body,1,400) FROM mail WHERE ts>?", (since,)):
            if "spam" in (mb or "").lower() or "trash" in (mb or "").lower():
                continue
            s = ((subj or "") + " " + (body or "")).lower()
            if words and any(w in s for w in words):
                k = (subj, sender, ts)
                if k not in seen:
                    seen.add(k); out.append((ts, sender, subj, body))
        for ts, sender, subj, body in sorted(out, reverse=True)[:60]:
            print("%s | %s | %s\n      %s" % (lt(ts, "%m/%d %I:%M %p"), (sender or "")[:45], (subj or "")[:90],
                                              (body or "").replace("\n", " ")[:200]))
        if not out:
            print("(none)")


if __name__ == "__main__":
    main()
