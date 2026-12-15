#!/usr/bin/env python3
"""goldilocks_mail.py - the ONE shared sender for every email Claude / fleet automations generate (built 2026-12-14).

Joshua's standing rule (12/14/26): every automated email must come from Goldilocks <goldilocks@fcfpawn.com> so it
is easy to spot. Agents call this helper instead of building their own Mail.app / SMTP code.

HOW IT SENDS
  Apple Mail on this Mac (background, no screen control), through the jdavis@fcfpawn.com Google Workspace account
  that Mail already has. No password or token of its own: Mail's existing account does the SMTP sign-in.
  From address:
    * goldilocks@fcfpawn.com, once Mail lists it as a sending address (it is an alias on jdavis@ in Google
      Workspace + a Gmail "Send mail as" entry + added to the jdavis@fcfpawn.com account's Email Address field
      in Mail > Settings > Accounts). Detected automatically on every send.
    * until then: "Goldilocks <jdavis@fcfpawn.com>" - the display name reads Goldilocks, the address is jdavis@.
      The result says which one was used ("from_mode": "goldilocks" | "interim-jdavis").

USE FROM PYTHON
  sys.path.insert(0, BIN); import goldilocks_mail
  r = goldilocks_mail.send("jdavis@fcfpawn.com", "Subject", "Plain-text body", attachments=[...], cc=None,
                           task="my-agent")
  -> {"ok": True, "delivered": True, "from": "...", "from_mode": "...", "subject": "...", "to": [...], ...}
     "ok" is True only once the message has LEFT Apple Mail's Outbox (checked for up to 90 s). If it is still
     queued, ok=False, queued=True and "error" explains (Mail sends it later by itself - do not resend).
     Raises GoldilocksMailError when Mail refuses the message outright.
USE FROM SHELL
  /usr/bin/python3 goldilocks_mail.py --to jdavis@fcfpawn.com --subject "..." --body-file /path.txt [--attach f]...
  /usr/bin/python3 goldilocks_mail.py --check          # prints which From address would be used
LEDGER  fleet/state/goldilocks_mail/sent.jsonl (one line per send: time, task, to, subject, from_mode; no body)
"""
import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import tempfile

HOME = os.path.expanduser("~")
OS_DIR = os.path.join(HOME, "Documents/Claude/Projects/Valley Pawn OS")
STATE = os.path.join(OS_DIR, "fleet/state/goldilocks_mail")
LEDGER = os.path.join(STATE, "sent.jsonl")
NAME = "Goldilocks"
GOLDILOCKS = "goldilocks@fcfpawn.com"
INTERIM = "jdavis@fcfpawn.com"           # Mail account the interim From rides on (display name still "Goldilocks")


class GoldilocksMailError(RuntimeError):
    pass


def mail_addresses():
    r = subprocess.run(["/usr/bin/osascript", "-e",
                        'tell application "Mail" to get email addresses of every account'],
                       capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        raise GoldilocksMailError("Apple Mail did not answer: " + r.stderr.strip()[:200])
    return [a.strip().lower() for a in r.stdout.split(",") if a.strip()]


def sender():
    """Return (From header, mode)."""
    addrs = mail_addresses()
    if GOLDILOCKS in addrs:
        return "%s <%s>" % (NAME, GOLDILOCKS), "goldilocks"
    if INTERIM in addrs:
        return "%s <%s>" % (NAME, INTERIM), "interim-jdavis"
    raise GoldilocksMailError("neither %s nor %s is a sending address in Apple Mail" % (GOLDILOCKS, INTERIM))


_SCRIPT = '''on run argv
  set theFrom to item 1 of argv
  set theSubject to item 2 of argv
  set theBody to read (POSIX file (item 3 of argv)) as «class utf8»
  set toList to item 4 of argv
  set ccList to item 5 of argv
  set AppleScript's text item delimiters to ","
  tell application "Mail"
    set msg to make new outgoing message with properties {subject:theSubject, content:theBody & return, sender:theFrom, visible:false}
    tell msg
      repeat with a in text items of toList
        if (a as string) is not "" then make new to recipient at end of to recipients with properties {address:(a as string)}
      end repeat
      repeat with a in text items of ccList
        if (a as string) is not "" then make new cc recipient at end of cc recipients with properties {address:(a as string)}
      end repeat
      repeat with i from 6 to count of argv
        make new attachment with properties {file name:(POSIX file (item i of argv) as alias)} at after the last paragraph
      end repeat
    end tell
    delay 2
    send msg
  end tell
  return "sent"
end run'''


def _norm(x):
    if not x:
        return []
    if isinstance(x, str):
        x = x.split(",")
    return [a.strip() for a in x if a and a.strip()]


def send(to, subject, body, attachments=None, cc=None, task="unknown"):
    to, cc = _norm(to), _norm(cc)
    attachments = [os.path.abspath(a) for a in (attachments or [])]
    if not to:
        raise GoldilocksMailError("no recipient")
    for a in attachments:
        if not os.path.isfile(a):
            raise GoldilocksMailError("attachment not found: " + a)
    frm, mode = sender()
    bp = tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8")
    try:
        bp.write(body)
        bp.close()
        r = subprocess.run(["/usr/bin/osascript", "-", frm, subject, bp.name, ",".join(to), ",".join(cc)] + attachments,
                           input=_SCRIPT, text=True, capture_output=True, timeout=180)
    finally:
        try:
            os.unlink(bp.name)
        except OSError:
            pass
    if r.returncode != 0 or "sent" not in r.stdout:
        raise GoldilocksMailError("Apple Mail send failed: " + (r.stderr.strip() or r.stdout.strip())[:300])
    # Mail's "send" only hands the message to the Outbox. Confirm it actually left (2026-12-14: after the Mac move the
    # Google accounts in Mail were signed out and the first send sat in the Outbox while "send" reported success).
    left = _left_outbox(subject)
    rec = {"sent_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "task": task, "to": to, "cc": cc,
           "subject": subject, "from": frm, "from_mode": mode, "attachments": len(attachments),
           "delivered": left, "queued": not left}
    try:
        os.makedirs(STATE, exist_ok=True)
        with open(LEDGER, "a") as f:
            f.write(json.dumps(rec) + "\n")
    except OSError:
        pass
    rec["ok"] = left
    if not left:
        rec["error"] = ("still in Apple Mail's Outbox after %ds - Mail cannot reach the mail server (usually the "
                        "jdavis@fcfpawn.com Google account in Mail needs signing in again); it goes out by itself once "
                        "that is fixed" % OUTBOX_WAIT)
    return rec


OUTBOX_WAIT = 90


def _left_outbox(subject, wait=None):
    import time
    wait = OUTBOX_WAIT if wait is None else wait
    q = subject.replace("\\", "\\\\").replace('"', '\\"')
    t0 = time.time()
    while True:
        r = subprocess.run(["/usr/bin/osascript", "-e",
                            'tell application "Mail" to count (messages of outbox whose subject is "%s")' % q],
                           capture_output=True, text=True, timeout=60)
        if r.returncode == 0 and r.stdout.strip() == "0":
            return True
        if time.time() - t0 > wait:
            return False
        time.sleep(5)


def main():
    ap = argparse.ArgumentParser(description="Send an email as Goldilocks (shared fleet sender).")
    ap.add_argument("--to", action="append", default=[])
    ap.add_argument("--cc", action="append", default=[])
    ap.add_argument("--subject")
    ap.add_argument("--body")
    ap.add_argument("--body-file")
    ap.add_argument("--attach", action="append", default=[])
    ap.add_argument("--task", default=os.environ.get("VP_TASK", "cli"))
    ap.add_argument("--check", action="store_true", help="print the From address that would be used, send nothing")
    a = ap.parse_args()
    try:
        if a.check:
            frm, mode = sender()
            print(json.dumps({"from": frm, "from_mode": mode}))
            return 0
        if not a.subject or not (a.body or a.body_file):
            ap.error("--subject and --body/--body-file are required")
        body = a.body if a.body is not None else open(a.body_file, encoding="utf-8").read()
        r = send(a.to, a.subject, body, a.attach, a.cc, a.task)
        print(json.dumps(r))
        return 0 if r["ok"] else 2
    except GoldilocksMailError as e:
        print(json.dumps({"ok": False, "error": str(e)}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
