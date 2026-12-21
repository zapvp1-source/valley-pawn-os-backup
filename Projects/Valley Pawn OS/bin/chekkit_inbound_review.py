#!/usr/bin/env python3
"""Read-only review dump (2026-12-20):
 1) every cached customer message of the 14-day replay with the engine's decision -> fleet/state/inbound_review.jsonl
    (last-4 of phone only) so ALL message types can be checked, not just the ones the engine acted on
 2) unanswered customer conversations per store, last 14 days: newest message is the customer's and it is > 1 hour old,
    plus how long first replies took -> fleet/state/unanswered_by_store.json"""
import collections, datetime as dt, json, os, sys, time
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, B)
import account_answers_shadow as S, chekkit_api as ck
OUT = os.path.join(os.path.dirname(B), "fleet", "state")
msgs = json.load(open(S.CACHE))
with open(os.path.join(OUT, "inbound_review.jsonl"), "w") as f:
    for m in msgs:
        k, r, w = S.decide(m["phone"], m["name"], m["text"])
        f.write(json.dumps({"store": m["store"], "ph4": m["phone"][-4:], "ch": m["channel"], "when": m["when"][:16],
                            "kind": k, "why": w, "text": (m["text"] or "")[:400]}) + "\n")
now = dt.datetime.now(dt.timezone.utc); since = now - dt.timedelta(days=14)
res = {}
for code in ("CUL", "HAR", "LEX", "ROA", "WAY"):
    convs = ck.conversations_since(code, since, max_pages=40)
    tot = unans = 0; waits = []; samples = []
    for c in convs.values():
        lm = c.get("lastMessage") or {}
        tot += 1
        t = ck.ts(c.get("lastMessageAt"))
        if lm.get("sender") == "customer" and t and (now - t).total_seconds() > 3600 and not S.REACTION_RE.search(lm.get("text") or "") \
           and not S.__dict__.get("is_ender", lambda x: False)(lm.get("text")):
            unans += 1
            if len(samples) < 8: samples.append({"ph4": ck.digits10((c.get("customer") or {}).get("phone"))[-4:], "at": t.isoformat()[:16], "text": (lm.get("text") or "")[:120]})
    res[code] = {"conversations_14d": tot, "unanswered_over_1h": unans, "samples": samples}
    time.sleep(1)
json.dump(res, open(os.path.join(OUT, "unanswered_by_store.json"), "w"), indent=1)
print(json.dumps({k: (v["conversations_14d"], v["unanswered_over_1h"]) for k, v in res.items()}))
