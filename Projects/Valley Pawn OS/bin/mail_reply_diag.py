#!/usr/bin/env python3
"""READ-ONLY: why does scrap_closeout_monthly.find_reply not see a reply? usage: mail_reply_diag.py <token>"""
import sys, glob, os, sqlite3, datetime as dt
tok = sys.argv[1] if len(sys.argv) > 1 else "GC-2026-11"
H = os.path.expanduser("~")
envs = glob.glob(f"{H}/Library/Mail/V*/MailData/Envelope Index")
print("envelope index files:", [(e, os.path.getsize(e), dt.datetime.fromtimestamp(os.path.getmtime(e)).isoformat(timespec="minutes")) for e in envs])
if not envs: sys.exit(0)
c = sqlite3.connect("file:%s?mode=ro" % envs[0].replace(" ", "%20"), uri=True)
n, mx = c.execute("select count(*), max(date_received) from messages").fetchone()
print("messages:", n, "newest:", dt.datetime.fromtimestamp(mx) if mx else None)
q = ("select m.ROWID, s.subject, a.address, m.date_received, m.mailbox from messages m left join subjects s on s.ROWID=m.subject "
     "left join addresses a on a.ROWID=m.sender where s.subject like ? order by m.date_received")
rows = list(c.execute(q, (f"%{tok}%",)))
print("rows matching token:", len(rows))
for rowid, subj, addr, ts, mb in rows:
    url = c.execute("select url from mailboxes where ROWID=?", (mb,)).fetchone()
    hits = glob.glob(f"{os.path.dirname(os.path.dirname(envs[0]))}/**/{rowid}.emlx", recursive=True) + glob.glob(f"{os.path.dirname(os.path.dirname(envs[0]))}/**/{rowid}.partial.emlx", recursive=True)
    print(rowid, "|", subj, "|", addr, "|", dt.datetime.fromtimestamp(ts), "|", (url or [""])[0][:70], "| emlx:", [os.path.basename(h) for h in hits])

if len(sys.argv) > 2 and sys.argv[2] == "verdict":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import json, scrap_closeout_monthly as m
    st = json.load(open(f"{H}/Documents/Claude/Projects/Valley Pawn OS/fleet/state/scrap_closeout/2026-11.json"))
    print("find_reply verdict (read-only):", m.find_reply(tok, st["sent_ts"]))
