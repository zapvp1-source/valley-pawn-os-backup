#!/usr/bin/env python3
"""Add mail that arrived since the nightly rebuild to the Unified Search index (added 2026-12-07).

Joshua, 2026-12-07: "we want all info indexed and available to me at any time." The mail corpus
was only rebuilt at 03:30, so a message from this morning was invisible to the index until the
next night. This script closes that gap. It runs every 30 minutes from the launchd agent
com.valleypawn.usearch-cal (through ~/bin/vp-runner's Full Disk Access), never from a session.

What it does, and what it never does:
  * INSERT-ONLY. It never deletes or rewrites a row in `mail`. The nightly full rebuild
    (usearch.py mail) stays the source of truth and replaces everything each night.
  * Finds .emlx files CREATED after the last nightly rebuild (file birth time), parses them with
    the same parse_emlx() the nightly uses, and inserts the ones not added yet.
  * Remembers what it added in the plain table mail_recent_seen(path); that table is cleared
    whenever the nightly rebuild's timestamp changes.
  * Files born in the 90 minutes before the nightly finished may or may not have been in its
    scan, so those are checked against the index once (one pass over stored paths) before insert.
  * Does not touch meta.mail_count (the nightly shrink guard's baseline).
  meta: mail_recent_at = last successful run (epoch), mail_recent_added = rows added since nightly.
Exit 0 = ok (including "nothing new"); 3 = the mail folder was unreadable.
"""
import os, sys, time, sqlite3

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import usearch

DB = os.environ.get("USEARCH_DB") or usearch.DB
MAIL = os.environ.get("USEARCH_MAIL_DIR") or usearch.MAIL
usearch.MAIL = MAIL
MARGIN = 5400          # seconds before mail_indexed_at that need the exact check
MAXNEW = 20000         # safety cap: more than this in one day means something is off; skip


LOGF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mailrecent.log")
_print = print


def print(msg):  # every status line also lands beside the script, where a session can read it
    _print(msg, flush=True)
    try:
        with open(LOGF, "a") as f:
            f.write(str(msg) + "\n")
    except OSError:
        pass


def born(st):
    return getattr(st, "st_birthtime", None) or st.st_mtime


def scan(cutoff):
    """All .emlx created after cutoff. Only stats files inside folders modified after cutoff."""
    out, dirs_seen, stack = [], 0, [MAIL]
    while stack:
        d = stack.pop()
        try:
            fresh = os.stat(d).st_mtime >= cutoff
            with os.scandir(d) as it:
                for e in it:
                    try:
                        if e.is_dir(follow_symlinks=False):
                            stack.append(e.path)
                        elif fresh and e.name.endswith(".emlx"):
                            b = born(e.stat(follow_symlinks=False))
                            if b >= cutoff:
                                out.append((e.path, b))
                    except OSError:
                        pass
            dirs_seen += 1
        except OSError:
            pass
    return out, dirs_seen


def main():
    t0 = time.time()
    stamp = time.strftime("%Y-%m-%d %H:%M:%S")
    c = sqlite3.connect(DB, timeout=120)
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("CREATE TABLE IF NOT EXISTS mail_recent_seen(path TEXT PRIMARY KEY, added INTEGER)")
    meta = dict(c.execute("SELECT k, v FROM meta WHERE k IN ('mail_indexed_at','mail_recent_base')"))
    base = int(meta.get("mail_indexed_at") or 0)
    if not base:
        print("%s no nightly mail index yet; nothing to do" % stamp); return 0
    if str(base) != meta.get("mail_recent_base"):
        c.execute("DELETE FROM mail_recent_seen")
        c.execute("INSERT OR REPLACE INTO meta VALUES('mail_recent_base',?)", (str(base),))
        c.execute("INSERT OR REPLACE INTO meta VALUES('mail_recent_added','0')")
        c.commit()
    cutoff = base - MARGIN
    found, dirs_seen = scan(cutoff)
    if dirs_seen < 5:
        print("%s ABORT: mail folder unreadable (%d folders seen under %s)" % (stamp, dirs_seen, MAIL))
        return 3
    seen = set(r[0] for r in c.execute("SELECT path FROM mail_recent_seen"))
    todo = [(p, b) for p, b in found if p not in seen]
    if len(todo) > MAXNEW:
        print("%s SKIP: %d new files exceeds cap %d; leaving it to the nightly rebuild" % (stamp, len(todo), MAXNEW))
        return 0
    edge = [p for p, b in todo if b < base]
    if edge:
        want = set(edge)
        have = set()
        for (p,) in c.execute("SELECT path FROM mail"):
            if p in want:
                have.add(p)
                if len(have) == len(want):
                    break
        todo = [(p, b) for p, b in todo if p not in have]
        c.executemany("INSERT OR IGNORE INTO mail_recent_seen VALUES(?,?)", [(p, int(t0)) for p in have])
    rows, marks = [], []
    for p, b in todo:
        r = usearch.parse_emlx(p)
        marks.append((p, int(t0)))
        if r:
            rows.append(r)
    if rows:
        c.executemany("INSERT INTO mail VALUES(?,?,?,?,?,?,?,?,?)", rows)
    c.executemany("INSERT OR IGNORE INTO mail_recent_seen VALUES(?,?)", marks)
    tot = c.execute("SELECT count(*) FROM mail_recent_seen").fetchone()[0]
    c.execute("INSERT OR REPLACE INTO meta VALUES('mail_recent_at',?)", (str(int(time.time())),))
    c.execute("INSERT OR REPLACE INTO meta VALUES('mail_recent_added',?)", (str(tot),))
    c.commit()
    print("%s mail-recent: +%d new messages (%d files since nightly, %d folders, %.1fs)"
          % (stamp, len(rows), len(found), dirs_seen, time.time() - t0))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        import traceback
        print("%s CRASH\n%s" % (time.strftime("%Y-%m-%d %H:%M:%S"), traceback.format_exc()))
        sys.exit(1)
