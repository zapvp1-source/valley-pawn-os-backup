#!/usr/bin/env python3
"""One-off: send a verified account answer to a customer the live bot missed (Joshua approves each). Usage: STORE LAST4 "Full Name" BIRTHDAY
Aborts if staff already replied in the thread after the customer's last message. Records a receipt."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import account_answers_shadow as S, chekkit_api as ck
code, last4, name, bday = sys.argv[1:5]
conv = next((c for c in (ck.get(code, "/v1/conversations?limit=50") or {}).get("conversations") or []
             if (ck.digits10((c.get("customer") or {}).get("phone")) or "").endswith(last4)), None)
if not conv: sys.exit("no thread")
phone = ck.digits10(conv["customer"]["phone"]); msgs = ck.messages(code, conv["id"])
last_cust = max(i for i, m in enumerate(msgs) if m.get("sender") == "customer")
if any(m.get("sender") == "business" and not ck.is_automated(m) for m in msgs[last_cust + 1:]):
    sys.exit("ABORT: staff already replied")
r = S.A.answer(phone, name, bday, practice=False)
if r.get("action") != "answer": sys.exit("ABORT: not verified (%s)" % r.get("reason"))
text = r["text"] + " (Automated reply)"
print(S.maybe_send(code, phone, (conv.get("customer") or {}).get("name") or "", "account", text, "verified (manual resend, Joshua 12/21)", "manual-" + last4))
print(text)
