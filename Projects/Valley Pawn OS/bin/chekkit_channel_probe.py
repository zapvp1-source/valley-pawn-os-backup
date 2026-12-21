#!/usr/bin/env python3
"""Read-only: which channels (sms / webchat / facebook / instagram / google) each store's Chekkit inbox received in
the last N days, from each conversation's last message + a sample of messages. Also tries the integrations endpoints. 2026-12-20."""
import collections, datetime as dt, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chekkit_api as ck
days = int(sys.argv[1]) if len(sys.argv) > 1 else 90
since = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)
for code in ("CUL", "HAR", "LEX", "ROA", "WAY"):
    convs = ck.conversations_since(code, since, max_pages=60)
    ch, keys, newest = collections.Counter(), collections.Counter(), {}
    for c in convs.values():
        lm = c.get("lastMessage") or {}
        k = lm.get("channel") or c.get("channel") or c.get("source") or "?"
        ch[k] += 1
        for kk in c.keys(): keys[kk] += 1
        t = c.get("lastMessageAt") or ""
        if t > newest.get(k, ""): newest[k] = t
    print(code, "conversations", len(convs), "channels", dict(ch), "newest", newest)
    print("   conversation fields:", sorted(keys)[:30])
    for path in ("/v1/integrations", "/v1/channels", "/v1/locations", "/v1/location", "/v1/me"):
        try:
            b = ck.get(code, path, retries=0); print("  ", path, "->", json.dumps(b)[:400])
        except Exception as e:
            print("  ", path, "->", str(e)[:60])
        time.sleep(1.1)
