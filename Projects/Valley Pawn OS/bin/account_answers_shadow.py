#!/usr/bin/env python3
"""account_answers_shadow.py - SHADOW ONLY: what the account / in-stock answer engine WOULD reply to real
Chekkit customer texts. Sends nothing, ever (no send code in this file). Built 2026-12-19 (FLEET_INTAKE 12/18 11:20).

  --replay DAYS   run every customer message of the last DAYS days through the engine (end-to-end test)
  (no args)       live shadow: new customer messages since last run (state in fleet/state/account_answers_shadow.json)
Output: fleet/ai_responder/account-shadow-YYYY-MM-DD.md (last-4 of phone only; account amounts masked)
        + summary JSON fleet/state/account_answers_shadow_summary.json
Flow per message:
  stock question ("do you have a ps5")         -> instock.search()
  account question (loan / layaway / due / payment / balance)
     message has name + birthday                -> answer.answer(phone, name, birthday, practice=False)
     otherwise                                  -> would ask: "reply with your full name and birthday (MM/DD)"
  anything else                                 -> left to the existing AI responder (not this job)
"""
import collections, datetime as dt, json, os, re, sys, time
OS_DIR = os.path.expanduser("~/Documents/Claude/Projects/Valley Pawn OS")
AA = os.path.expanduser("~/Documents/Claude/Projects/Communcations/account_answers")
sys.path.insert(0, os.path.join(OS_DIR, "bin")); sys.path.insert(0, AA)
import chekkit_api as ck, answer as A, instock as I
STATE = os.path.join(OS_DIR, "fleet", "state", "account_answers_shadow.json")
SUMMARY = os.path.join(OS_DIR, "fleet", "state", "account_answers_shadow_summary.json")
OUTDIR = os.path.join(OS_DIR, "fleet", "ai_responder")
ACCT_RE = re.compile(r"\b(my (loans?|pawns?|layaways?|tickets?|account|payments?|items?|stuff)|past due|due date|new date|"
                     r"extend|extension|how much (do i owe|is my|to (pay|get) (it|my|them) (out|back))|pay ?off (on|for) my|"
                     r"am i (good|late|behind)|is (it|my \w+) (late|due)|this past due)\b", re.I)
NEWLOAN_RE = re.compile(r"\b(get|getting|want|need) (a|an)? ?loan\b|\bloan (on|for|against) (my|this|it|these|them|all)|"
                        r"how much (of a |on a |for a )?loan|loan i could get|pawn (price|value)|sell and pawn", re.I)
QUESTION_RE = re.compile(r"\?|^(when|what|how|can|could|is|am|do|does|did|will|would)\b|\b(can i|could i|do i|am i|is it|is my|is this)\b", re.I)
UPSET_RE = re.compile(r"\b(aggressive|ridiculous|scam|rip ?off|lawyer|report you|bbb|don'?t sell|dont sell|please don'?t|wont get|won'?t get)\b", re.I)
REACTION_RE = re.compile(r"^[\u200b\u200c\u200d\s]*(\S{1,3}[\u200b\u200c\u200d\s]*to \u201c|removed |liked |loved |emphasized |laughed at |disliked )", re.I)
STOCK_RE = re.compile(r"\b(?:(do|did) (you|y'?all|u)( guys| all)? (have|had|got|carry|sell)|(have|had) any .{1,40} (in stock|for sale)|"
                      r"wondering if (you|y'?all|u)( guys)? (have|had|got)|got any|in stock|y'?all have|you guys have|"
                      r"looking for (a|an|any|some)\b|is the .{2,40} still (there|available)|still have the)\b", re.I)
MONEY_RE = re.compile(r"\$\s?\d|\b(for|around|like|atleast|at least|about) \d{2,5}\b|\bquote\b|\bbudget\b|"
                      r"\b(sell|pawn|loan)\b", re.I)
BDAY_RE = re.compile(r"\b(\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.? \d{1,2}(?:,? \d{4})?)\b", re.I)
NAMEBDAY_RE = re.compile(r"^\s*(?:(?:my )?name is |it'?s |this is )?([A-Za-z][A-Za-z'\-]+(?: [A-Za-z][A-Za-z'\-.]*){1,3})[ ,.;:-]+(?:(?:my )?(?:birthday|bday|dob|born)(?: is)?[ :]*)?"
                         r"(\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.? \d{1,2}(?:,? \d{4})?)\s*\.?\s*$", re.I)
ASK = "To look up your account, reply with your full name and birthday (MM/DD). (Automated reply)"
CUT = re.compile(r"\s+(in stock|for sale|and|or|for|at|that|which|with|to|right now|today|by any chance)\b.*$|[?.!,].*$", re.I)

def stock_query(t):
    m = re.search(r"\bis (?:the|that|this) (.{2,40}?) still\b", t, re.I) or \
        re.search(r"\b(?:have|had|got|carry|sell|looking for|still have)\s+(?:an?y?\s+|a\s+|an\s+|the\s+|some\s+)?([a-z0-9][a-z0-9 \-']{1,60})", t, re.I)
    q = m.group(1) if m else t
    return CUT.sub("", q).strip()

def decide(phone, name_on_thread, text):
    t = (text or "").strip()
    if not t or t == "[sent photo(s)]":
        return "skip", "", "empty/photo"
    if REACTION_RE.search(t):
        return "skip", "", "reaction to our text"
    nb = NAMEBDAY_RE.match(t)
    if nb:   # the customer's reply to our ASK: "John Smith 3/20"
        r = A.answer(phone, nb.group(1), nb.group(2), practice=False)
        return "account", (r.get("text") or ""), r.get("reason", "verified")
    if ACCT_RE.search(t) and not NEWLOAN_RE.search(t):
        if UPSET_RE.search(t) or len(t) > 220:
            return "account", "", "upset or long - staff"
        if not QUESTION_RE.search(t):
            return "account", "", "statement, not a question - no reply"
        return "account", ASK, "asked for name + birthday"
    if STOCK_RE.search(t) and not MONEY_RE.search(t):
        q = stock_query(t)
        if not q or len(q.split()) > 5:
            return "stock", "", "could not tell the item - staff"
        r = I.search(q)
        return "stock", (r.get("text") or ""), r.get("reason", "%s matches" % r.get("matches"))
    return "other", "", "left to existing responder"

def mask(s):
    return re.sub(r"\$[\d,]+\.\d\d", "$***", s)

def collect(since):
    out = []
    for code in ("CUL", "HAR", "LEX", "ROA", "WAY"):
        for phone10, c in ck.conversations_since(code, since, max_pages=30).items():
            for m in ck.messages(code, c["id"]):
                if m.get("sender") != "customer": continue
                when = ck.ts(m.get("createdAt"))
                if not when or when < since: continue
                out.append({"store": code, "phone": phone10, "name": ((c.get("customer") or {}).get("name") or "").strip(),
                            "text": (m.get("text") or "").strip() or ("[sent photo(s)]" if m.get("media") else ""),
                            "channel": m.get("channel") or "sms", "id": str(m.get("id")), "when": when})
            time.sleep(0.3)
    return sorted(out, key=lambda x: x["when"])

CACHE = os.path.expanduser("~/Library/Logs/valleypawn/account_answers/replay_cache.json")   # local only, not synced

def main():
    replay = "--replay" in sys.argv
    now = dt.datetime.now(dt.timezone.utc)
    st = {}
    try: st = json.load(open(STATE))
    except Exception: pass
    if replay:
        since = now - dt.timedelta(days=float(sys.argv[sys.argv.index("--replay") + 1]))
    else:
        since = dt.datetime.fromisoformat(st["last"]) if st.get("last") else now - dt.timedelta(minutes=30)
    if "--from-cache" in sys.argv:
        msgs = json.load(open(CACHE))
        for m in msgs: m["when"] = dt.datetime.fromisoformat(m["when"])
    else:
        msgs = collect(since)
        if replay:
            os.makedirs(os.path.dirname(CACHE), exist_ok=True)
            json.dump(msgs, open(CACHE, "w"), default=str)
    seen = set(st.get("seen", []))
    os.makedirs(OUTDIR, exist_ok=True)
    tag = "replay" if replay else now.astimezone().strftime("%Y-%m-%d")
    path = os.path.join(OUTDIR, "account-shadow-%s.md" % tag)
    counts, chans, reasons, samples = collections.Counter(), collections.Counter(), collections.Counter(), []
    with open(path, "a" if not replay else "w") as f:
        if replay: f.write("# Account/in-stock answers - SHADOW replay of %s .. %s (nothing sent)\n\n" % (since.date(), now.date()))
        for m in msgs:
            if not replay and m["id"] in seen: continue
            kind, reply, why = decide(m["phone"], m["name"], m["text"])
            counts[kind] += 1; chans[m["channel"]] += 1
            if kind in ("account", "stock"):
                reasons["%s: %s" % (kind, why)] += 1
                f.write("## %s %s ...%s via %s [%s]\n> %s\n\nWOULD REPLY (%s): %s\n\n" % (
                    m["when"].astimezone().strftime("%m/%d %H:%M"), m["store"], m["phone"][-4:], m["channel"], kind,
                    m["text"][:300].replace("\n", " "), why, mask(reply).replace("\n", " / ") or "(nothing - hand to staff)"))
                if len(samples) < 40: samples.append({"kind": kind, "text": m["text"][:160], "why": why, "reply": mask(reply)[:300]})
            seen.add(m["id"])
    json.dump({"ran": now.isoformat(), "mode": "replay" if replay else "shadow", "since": since.isoformat(), "messages": len(msgs),
               "by_kind": counts, "by_channel": chans, "outcomes": reasons, "samples": samples, "file": path},
              open(SUMMARY, "w"), indent=1, default=str)
    if not replay:
        st = {"last": now.isoformat(), "seen": sorted(seen)[-5000:]}
        json.dump(st, open(STATE, "w"))
    print(json.dumps({"messages": len(msgs), "by_kind": counts, "by_channel": chans}, default=str))

if __name__ == "__main__":
    main()
