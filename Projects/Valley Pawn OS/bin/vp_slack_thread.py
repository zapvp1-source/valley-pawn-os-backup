#!/usr/bin/env python3
"""vp_slack_thread.py - post a file's text as a THREAD REPLY through the ops bot (Goldilocks).

  vp_slack_thread.py <channel_id> <thread_ts> --file <path>

Added 2026-12-23 (Joshua: replies to Preston in #preston-goldilocks must come from Goldilocks, not
from his own account). Additive: reuses vp_slack.py's token, formatting, dry-run guard and receipt;
vp_slack.py itself is unchanged. Called by outbox_flush.sh when an envelope carries "thread_ts".
Exit 0 = Slack accepted it. Non-zero = not delivered (reason on stderr).
"""
import os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vp_slack as v


def main(a):
    if len(a) != 4 or a[2] != "--file":
        sys.exit(__doc__)
    ch, ts, path = a[0], a[1].strip(), a[3]
    if not re.match(r"^\d{9,11}\.\d{1,6}$", ts):
        sys.exit("bad thread_ts: " + ts)
    text = open(path, encoding="utf-8").read()
    if not text.strip():
        sys.exit("refusing to post empty text")
    if os.environ.get("VP_SLACK_RAW") != "1":
        text = v.to_mrkdwn(text)
    surface = "slack-dm" if ch.startswith("D") else "slack"
    if v.dryrun_intercept(surface, ch, text):
        return
    r = v.call("chat.postMessage", {"channel": ch, "thread_ts": ts, "text": text, "unfurl_links": False})
    if not r.get("ok"):
        v.receipt(surface, ch, False, len(text.encode()), "chat.postMessage(thread): " + r.get("error", "?"))
        sys.exit("chat.postMessage(thread): " + r.get("error", "?"))
    v.receipt(surface, ch, True, len(text.encode()), text.strip().splitlines()[0][:120])
    print(r.get("ts", ""))


if __name__ == "__main__":
    main(sys.argv[1:])
