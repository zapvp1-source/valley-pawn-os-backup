#!/usr/bin/env python3
"""Read-only: last N messages of one store's Chekkit thread with a phone (for live tests). Usage: STORE PHONE10 [N]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chekkit_api as ck
code, ph, n = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 10
for c in (ck.get(code, "/v1/conversations?limit=50") or {}).get("conversations") or []:
    if (ck.digits10((c.get("customer") or {}).get("phone")) or "").endswith(ph):
        for m in ck.messages(code, c["id"])[-n:]:
            print(m.get("createdAt", "")[:19], m.get("sender"), "|", (m.get("text") or "").replace("\n", " / "))
        break
else:
    print("no thread found")
