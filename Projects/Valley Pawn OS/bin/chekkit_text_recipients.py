#!/usr/bin/env python3
"""chekkit_text_recipients.py [--since YYYY-MM-DD] -- READ-ONLY, GET only (2026-12-07, Joshua: "can we audit the
effectiveness of the texts?"). For every outbound campaign/automated text since the date writes one row
(phone, sent date-time, kind, masked first words, inbound reply within 72h y/n, opt-out reply within 72h y/n) to
Loan Reminder Texts/effect/recipients_<STORE>.csv on this Mac only. Hand-typed staff texts are skipped. No sends,
no edits, no Slack."""
import sys, os, re, csv, threading, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chekkit_api as ck
UTC = dt.timezone.utc
since_s = sys.argv[sys.argv.index("--since") + 1] if "--since" in sys.argv else "2026-08-01"
SINCE = dt.datetime.fromisoformat(since_s).replace(tzinfo=UTC)
OUTD = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "Loan Reminder Texts", "effect")
os.makedirs(OUTD, exist_ok=True)
STOPS = re.compile(r"\b(stop|stopall|unsubscribe|cancel|quit|end|remove|opt.?out)\b", re.I)


def kind(m):
    s = m.get("sender"); t = (m.get("text") or "").strip().lower()
    if s != "business": return None
    if "buys gold" in t or ("gold" in t and "silver" in t): return "gold"
    if "(automated reply" in t: return None
    if "missed your call" in t: return "missed_call"
    if t.startswith("hi from valley pawn in") or "need cash? no credit check" in t: return "winback"
    if "happy birthday" in t: return "birthday"
    if "happy anniversary" in t: return "anniversary"
    if "thanks for coming in! shop and make payments" in t: return "app_invite"
    if "layaway payment is past due" in t: return "layaway_late"
    if "layaway payment is due" in t: return "layaway_notice"
    if "past due. call or text us here" in t: return "past_due"
    if re.search(r"your (loan|\d+ loans).* (is|are) due ", t): return "courtesy"
    if "review" in t and ("google" in t or "leave" in t or "http" in t): return "review_invite"
    if "shop" in t and ("ebay" in t or "online" in t or "/shop" in t or "pay your loan from your phone" in t): return "shop_online"
    if (m.get("sentBy") or "") in ("Joshua Davis", ""): return "other_campaign"
    return None


def pat(t):
    t = re.sub(r"https?://\S+", "<link>", (t or "").strip().lower()); t = re.sub(r"\d", "#", t)
    return " ".join(t.split()[:8])[:80]


def store(code):
    path = os.path.join(OUTD, "recipients_%s.csv" % code); n = 0; before = None
    with open(path + ".tmp", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["phone", "sent_at", "kind", "pattern", "replied72h", "stop72h"])
        for _ in range(900):
            try: b = ck.get(code, "/v1/conversations?limit=50" + ("&before=" + before if before else "")) or {}
            except Exception as e: print(code, "ERROR", str(e)[:100]); break
            convs = b.get("conversations") or []; stop = False
            for c in convs:
                last = ck.ts(c.get("lastMessageAt"))
                if last and last < SINCE: stop = True; continue
                ph = ck.digits10((c.get("customer") or {}).get("phone"))
                if not ph: continue
                try: msgs = (ck.get(code, "/v1/conversations/%s/messages?limit=500" % (c.get("id") or c.get("_id"))) or {}).get("messages") or []
                except Exception: continue
                rows = sorted(((ck.ts(m.get("createdAt")), m) for m in msgs if ck.ts(m.get("createdAt"))), key=lambda x: x[0])
                inb = [(t, (m.get("text") or "")) for t, m in rows if m.get("sender") == "customer"]
                for t, m in rows:
                    if t < SINCE: continue
                    k = kind(m)
                    if not k: continue
                    win = [x for (ti, x) in inb if t < ti <= t + dt.timedelta(hours=72)]
                    w.writerow([ph, t.astimezone().isoformat(timespec="minutes"), k, pat(m.get("text")), "y" if win else "n", "y" if any(STOPS.search(x) for x in win) else "n"]); n += 1
            nb = b.get("nextBefore")
            if stop or not nb or nb == before or not convs: break
            before = nb
    os.replace(path + ".tmp", path); print(code, "rows", n)


th = [threading.Thread(target=store, args=(c,)) for c in ("CUL", "HAR", "LEX", "ROA", "WAY")]
[t.start() for t in th]; [t.join() for t in th]
