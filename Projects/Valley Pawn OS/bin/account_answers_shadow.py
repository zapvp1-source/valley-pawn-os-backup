#!/usr/bin/env python3
"""account_answers_shadow.py - LIVE for stores in fleet/account_answers_config.json live_stores (12/20: ROA), SHADOW elsewhere: what the account / in-stock answer engine WOULD reply to real
Chekkit customer texts. Sends only via maybe_send() for live stores; respects the fleet publish guard, staff numbers, a daily cap and an ask cooldown. Built 2026-12-19 (FLEET_INTAKE 12/18 11:20).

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
                     r"am i (good|late|behind)|is (it|my \w+) (late|due)|this past due|when (was|is) (it|that|this|mine) due|what (do )?i owe|"
                     r"how much longer can you hold|how much (do i need|will it be|is it|would it be) to (hold|take|get|pick|keep)|"
                     r"(can|may|could) i (pay|make (a|my) payment)|(ok|okay|alright) (if i|to) pay|"
                     r"pay(ing)? .{0,30}if (that'?s|thats|it'?s) (ok|okay|alright)|check on (a|my) pawn|"
                     r"(have|got) (\w+ ){0,2}(loans?|pawns?) with you|(on|in) pawn|pawned (there|with you|here))\b", re.I)
NEWLOAN_RE = re.compile(r"\b(get|getting|want|need) (a|an)? ?loan\b|\bloan (on|for|against) (my|this|it|these|them|all)|"
                        r"how much (of a |on a |for a )?loan|loan i could get|pawn (price|value)|sell and pawn", re.I)
QUESTION_RE = re.compile(r"\?|if (that'?s|thats|it'?s) (ok|okay|alright)|\bcan you tell me\b|\blooking for them\b|"
                         r"^(when|what|how|can|could|is|am|do|does|did|will|would|may)\b|\b(can i|could i|may i|do i|am i|is it|is my|is this)\b", re.I)
UPSET_RE = re.compile(r"\b(aggressive|ridiculous|scam|rip ?off|lawyer|report you|bbb|don'?t sell|dont sell|please don'?t|wont get|won'?t get)\b", re.I)
REACTION_RE = re.compile(r"^[\u200b\u200c\u200d\s]*(\S{1,3}[\u200b\u200c\u200d\s]*to \u201c|removed |liked |loved |emphasized |laughed at |disliked )", re.I)
STOCK_RE = re.compile(r"\b(?:(do|did) (you|y'?all|u)( guys| all)? (have|had|got|carry|sell)|(have|had) any .{1,40} (in stock|for sale)|"
                      r"wondering if (you|y'?all|u)( guys)? (have|had|got)|got any|in stock|y'?all have|you guys have|"
                      r"looking for (a|an|any|some|used|new|cheap)\b|happen to have|might have|what \w+ do (you|y'?all) (currently )?have|"
                      r"prices? on (a|an|the|your)\b|is the .{2,40} still (there|available)|still have the)\b", re.I)
MONEY_RE = re.compile(r"\$\s?\d|\b(for|around|like|atleast|at least|about) \d{2,5}\b|\bquote\b|\bbudget\b|"
                      r"\b(sell|pawn|loan)\b", re.I)
BDAY_RE = re.compile(r"\b(\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.? \d{1,2}(?:st|nd|rd|th)?(?:,? \d{4})?)\b", re.I)
NAMEBDAY_RE = re.compile(r"^\s*(?:(?:my )?name is |it'?s |this is )?([A-Za-z][A-Za-z'\-]+(?: [A-Za-z][A-Za-z'\-.]*){1,3})[ ,.;:-]+(?:(?:my )?(?:birthday|bday|dob|born)(?: is)?[ :]*)?"
                         r"(\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.? \d{1,2}(?:,? \d{4})?)\s*\.?\s*$", re.I)
GUN_RE = re.compile(r"\b(guns?|rifles?|pistols?|shotguns?|firearms?|revolvers?|handguns?|ammo|muzzleloaders?)\b", re.I)
FAIL = "Sorry, I couldn't match that name and birthday to an account on this number. Please call the store at {PHONE} and a team member will help. (Automated reply)"
ASK = "To look up your account, reply with your full name and birthday (MM/DD). (Automated reply)"
CUT = re.compile(r"\s+(in stock|for sale|and|or|for|at|that|which|with|to|right now|today|by any chance|under|less than|below|up to|budget|around)\b.*$|\s*\$.*$|[?.!,].*$", re.I)

def stock_query(t):
    m = re.search(r"\bwhat (\w+) do (?:you|y'?all) (?:currently )?have", t, re.I) or \
        re.search(r"\bprices? on (?:an?\s+|the\s+|your\s+)?([a-z0-9][a-z0-9 \-']{1,30})", t, re.I) or \
        re.search(r"\bis (?:the|that|this) (.{2,40}?) still\b", t, re.I) or \
        re.search(r"\b(?:happen to have|might have|have|had|got|carry|sell|looking for|still have)\s+(?:an?y?\s+|a\s+|an\s+|the\s+|some\s+|used\s+|new\s+|cheap\s+)?([a-z0-9][a-z0-9 \-']{1,60})", t, re.I)
    q = m.group(1) if m else t
    return CUT.sub("", q).strip()

FILLER = re.compile(r"(?i)\b(my|name|is|i'?m|im|it'?s|its|this|birthday|bday|dob|born|on|and|date|of|birth|the|hi|hello|hey|thanks|thank|you|ok|okay)\b")
ASK_NAME = "Thanks! Please also reply with your full name. (Automated reply)"
ASK_BDAY = "Thanks! Please also reply with your birthday (MM/DD). (Automated reply)"

def parse_reply(t):
    """(name, birthday) from a reply to our ask, in any order/format; either may be None."""
    b = BDAY_RE.search(t or "")
    rest = BDAY_RE.sub(" ", t or "") if b else (t or "")
    rest = FILLER.sub(" ", re.sub(r"[^A-Za-z' \-]", " ", rest))
    words = [w for w in rest.split() if len(w) > 1 or w.isalpha()]
    name = " ".join(words[:4]) if 2 <= len(words) <= 5 else None
    return name, (b.group(1) if b else None)

def after_ask(phone, texts):
    """Customer texts since our ask -> (kind, reply, why). Never silent once they answer with a birthday."""
    joined = " ".join(x for x in texts if x).strip()
    if "?" in joined and not BDAY_RE.search(joined):
        return None   # they asked something new -> normal handling
    name, bday = parse_reply(joined)
    if bday and name:
        r = A.answer(phone, name, bday, practice=False)
        if r.get("action") != "answer":
            return "account", FAIL, "after ask: " + r.get("reason", "not verified")
        return "account", r["text"] + " (Automated reply)", "verified"
    if bday and not name:
        return "account", ASK_NAME, "after ask: birthday without name"
    if name and not bday:
        return "account", "", "after ask: name only - waiting for birthday"
    return None

def decide(phone, name_on_thread, text, store=None):
    t = (text or "").strip()
    if not t or t == "[sent photo(s)]":
        return "skip", "", "empty/photo"
    if REACTION_RE.search(t):
        return "skip", "", "reaction to our text"
    nb = NAMEBDAY_RE.match(t)
    if nb:   # the customer's reply to our ASK: "John Smith 3/20"
        r = A.answer(phone, nb.group(1), nb.group(2), practice=False)
        if r.get("action") != "answer":
            return "account", FAIL, r.get("reason", "not verified")
        return "account", r["text"] + " (Automated reply)", "verified"
    if ACCT_RE.search(t) and not NEWLOAN_RE.search(t):
        if GUN_RE.search(t):
            return "account", "", "firearm on the account - staff (never confirm we hold someone's gun)"
        if UPSET_RE.search(t) or len(t) > 220:
            return "account", "", "upset or long - staff"
        if not QUESTION_RE.search(t):
            return "account", "", "statement, not a question - no reply"
        return "account", ASK, "asked for name + birthday"
    hm = re.search(r"\bhow much (?:is|are|for) (?:the|that|those|this|your|a|an) (.{2,40}?)(?: you| y'?all| for sale| in stock|\?|$)", t, re.I)
    if hm and not re.search(r"\b(worth|give me|get for|offer|pawn|loan|sell)\b", t, re.I):
        r = I.search(hm.group(1), home=store)
        return "stock", ((r.get("text") or "") + (" (Automated reply)" if r.get("text") else "")), r.get("reason", "%s matches" % r.get("matches"))
    budgeted = re.search(r"\b(budget|under|less than|up to)\b", t, re.I)
    if STOCK_RE.search(t) and (budgeted or not MONEY_RE.search(t)):
        q = stock_query(t) + ((" " + budgeted.group(0) + " " + (re.search(r"\$?\s?\d{2,5}", t[budgeted.start():]) or re.search("x", "x")).group(0)) if budgeted else "")
        if not q or len(q.split()) > 5:
            return "stock", "", "could not tell the item - staff"
        r = I.search(q, home=store)
        return "stock", ((r.get("text") or "") + (" (Automated reply)" if r.get("text") else "")), r.get("reason", "%s matches" % r.get("matches"))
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

LAT = os.path.join(OS_DIR, "fleet", "state", "account_answers_latency.jsonl")
CFG = os.path.join(OS_DIR, "fleet", "account_answers_config.json")
SENTST = os.path.expanduser("~/Library/Logs/valleypawn/account_answers/sent_state.json")   # local, hashed phones only
RECEIPTS = os.path.join(OS_DIR, "fleet", "receipts", "account-answers.jsonl")
STORE_PHONE = {"CUL": "(540) 445-5510", "HAR": "(540) 574-4500", "LEX": "(540) 461-8349", "ROA": "(540) 562-0776", "WAY": "(540) 221-6346"}

def live_cfg():
    try: return json.load(open(CFG))
    except Exception: return {"live_stores": []}

def owns(store, phone, name, text, received=None):
    """For the AI responder. True = this engine already replied to this customer (skip for good).
    "defer" = this engine will answer it but has not sent yet (message under 90 s old): skip this run only.
    False = answer it as usual (also if this engine failed to send within 90 s). 12/21: was a guess, which left a customer unanswered."""
    if store not in live_cfg().get("live_stores", []):
        return False
    try:
        import hashlib
        hk = hashlib.sha256(phone.encode()).hexdigest()[:20]
        st = json.load(open(SENTST)) if os.path.exists(SENTST) else {}
        rec = dt.datetime.fromisoformat(received).timestamp() if received else time.time()
        if st.get("sent", {}).get(hk, 0) >= rec - 5:
            return True
        if bool(decide(phone, name, text, store)[1]) and time.time() - rec < 90:
            return "defer"
        return False
    except Exception:
        return False

def _post(code, phone, name, message):
    import urllib.request, urllib.error
    body = {"phone": "+1" + phone, "message": message}
    if name: body["name"] = name
    req = urllib.request.Request("https://api.chekkit.io/v1/messages", data=json.dumps(body).encode(), method="POST",
                                 headers={"Authorization": "Bearer " + ck.token(code), "Content-Type": "application/json", "User-Agent": "ValleyPawnOps/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, ""
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:160]
    except Exception as e:
        return 0, str(e)[:160]

def maybe_send(code, phone, name, kind, reply, why, msg_id):
    """Live reply for live stores. Returns a short outcome string."""
    import hashlib
    cfg = live_cfg()
    if code not in cfg.get("live_stores", []) or not reply:
        return "shadow"
    try:
        import chekkit_ai_responder as R
        if R.guard_armed(): return "held: fleet publish guard"
        if phone in R.staff_numbers(R.load_json(R.MCT_CFG, {})) and phone not in {re.sub(r"\D", "", x)[-10:] for x in cfg.get("test_numbers", [])}:
            return "skipped: staff number"
    except Exception as e:
        return "held: guard check failed %s" % str(e)[:60]
    st = {}
    try: st = json.load(open(SENTST))
    except Exception: pass
    day = dt.datetime.now().strftime("%Y-%m-%d")
    if st.get("day") != day: st["day"], st["count"] = day, 0
    if st["count"] >= cfg.get("max_sends_per_day", 80): return "held: daily cap"
    hk = hashlib.sha256(phone.encode()).hexdigest()[:20]
    if reply == ASK:
        last = st.setdefault("asked", {}).get(hk)
        if last and time.time() - last < cfg.get("ask_cooldown_hours", 12) * 3600:
            return "skipped: already asked this customer recently"
    reply = reply.replace("{PHONE}", STORE_PHONE.get(code, "your store"))
    status, err = _post(code, phone, name, reply)
    ok = 200 <= status < 300
    if ok:
        st["count"] += 1
        if reply == ASK: st.setdefault("asked", {})[hk] = time.time()
        st.setdefault("sent", {})[hk] = time.time()
    os.makedirs(os.path.dirname(SENTST), exist_ok=True); json.dump(st, open(SENTST, "w"))
    with open(RECEIPTS, "a") as f:
        f.write(json.dumps({"task": "account-answers", "ts": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "surface": "chekkit",
                            "target": "chekkit-api:%s" % code, "ok": ok, "kind": kind, "why": why, "ph4": phone[-4:], "msg": msg_id,
                            "status": status, "note": err}) + "\n")
    return "SENT" if ok else "send failed %s" % status

def watch(interval=3.0):
    """Persistent loop (launchd KeepAlive): newest 10 conversations per store every `interval` seconds; a conversation
    whose newest message is a new customer message is handled immediately. Logs seconds-to-catch per message."""
    hwm = {c: dt.datetime.now(dt.timezone.utc) for c in ("CUL", "HAR", "LEX", "ROA", "WAY")}
    seen = collections.deque(maxlen=5000)
    pending = {}   # phone -> (store, since, name) : gave a name after our ask, no birthday yet
    hb = {"started": dt.datetime.now(dt.timezone.utc).isoformat(), "cycles": 0, "errors": 0, "messages": 0, "last_error": ""}
    last_hb = 0
    while True:
        t0 = time.time()
        hb["cycles"] += 1
        if t0 - last_hb >= 60:
            hb["last_poll"] = dt.datetime.now(dt.timezone.utc).isoformat()
            json.dump(hb, open(os.path.join(OS_DIR, "fleet", "state", "account_answers_watch.json"), "w"), indent=1)
            last_hb = t0
        for code in hwm:
            try:
                convs = (ck.get(code, "/v1/conversations?limit=10", retries=1) or {}).get("conversations") or []
            except Exception as e:
                hb["errors"] += 1; hb["last_error"] = "%s %s" % (code, str(e)[:120])
                time.sleep(2); continue
            for c in convs:
                last = ck.ts(c.get("lastMessageAt"))
                lm = c.get("lastMessage") or {}
                if not last or last <= hwm[code] or lm.get("sender") != "customer":
                    continue
                try:
                    msgs = ck.messages(code, c["id"])
                except Exception:
                    continue
                for m in msgs:
                    when = ck.ts(m.get("createdAt"))
                    if m.get("sender") != "customer" or not when or when <= hwm[code] or str(m.get("id")) in seen:
                        continue
                    seen.append(str(m.get("id"))); hb["messages"] += 1
                    phone = ck.digits10((c.get("customer") or {}).get("phone")) or ""
                    text = (m.get("text") or "").strip() or ("[sent photo(s)]" if m.get("media") else "")
                    cname = ((c.get("customer") or {}).get("name") or "")
                    # 12/21: replies to our ask (any format, any number of texts) are verified together; never silent.
                    ask_i = max([i for i, x in enumerate(msgs) if x.get("sender") == "business" and "full name and birthday" in (x.get("text") or "")] or [-1])
                    res = None
                    if ask_i >= 0 and (when - (ck.ts(msgs[ask_i].get("createdAt")) or when)).total_seconds() < 1800:
                        after = msgs[ask_i + 1:]
                        last_biz = max([i for i, x in enumerate(after) if x.get("sender") == "business"] or [-1])
                        if last_biz < 0 or "Please also reply" in (after[last_biz].get("text") or ""):
                            res = after_ask(phone, [(x.get("text") or "").strip() for x in after if x.get("sender") == "customer"])
                    if res:
                        kind, reply, why = res
                        if why.endswith("waiting for birthday"):
                            pending[phone] = (code, time.time(), cname)
                        else:
                            pending.pop(phone, None)
                    else:
                        kind, reply, why = decide(phone, cname, text, code)
                    outcome = maybe_send(code, phone, cname, kind, reply, why, str(m.get("id"))) if kind in ("account", "stock") else "n/a"
                    caught = (dt.datetime.now(dt.timezone.utc) - when).total_seconds()
                    with open(LAT, "a") as f:
                        f.write(json.dumps({"at": when.isoformat(), "store": code, "channel": m.get("channel"), "caught_s": round(caught, 1), "kind": kind, "outcome": outcome}) + "\n")
                    if kind in ("account", "stock"):
                        path = os.path.join(OUTDIR, "account-shadow-%s.md" % dt.datetime.now().strftime("%Y-%m-%d"))
                        with open(path, "a") as f:
                            f.write("## %s %s ...%s via %s [%s] caught in %.0fs [%s]\n> %s\n\nREPLY (%s): %s\n\n" % (
                                when.astimezone().strftime("%m/%d %H:%M:%S"), code, phone[-4:], m.get("channel"), kind, caught, outcome,
                                text[:300].replace("\n", " "), why, mask(reply).replace("\n", " / ") or "(nothing - hand to staff)"))
            newest = max([ck.ts(c.get("lastMessageAt")) for c in convs if ck.ts(c.get("lastMessageAt"))] or [hwm[code]])
            hwm[code] = max(hwm[code], newest)
        for ph, (st_code, since, nm) in list(pending.items()):
            if time.time() - since > 120:
                pending.pop(ph, None)
                out = maybe_send(st_code, ph, nm, "account", ASK_BDAY, "after ask: name only for 2 min", "timer-" + ph[-4:])
                with open(LAT, "a") as f:
                    f.write(json.dumps({"at": dt.datetime.now(dt.timezone.utc).isoformat(), "store": st_code, "channel": "timer", "caught_s": 0, "kind": "account", "outcome": out}) + "\n")
        time.sleep(max(0.0, interval - (time.time() - t0)))

def selfcheck():
    """Host check: the AI responder's hook really sees this engine (a silent import failure would mean double replies)."""
    import chekkit_ai_responder as R
    cases = [("ROA", "Do you have any dewalt drills?", True), ("ROA", "When was it due?", True), ("CUL", "Do you have any dewalt drills?", "CUL" in live_cfg().get("live_stores", [])),
             ("ROA", "thanks!", False), ("ROA", "Can I bring in a tv", False)]
    bad = 0
    for st, t, want in cases:
        got = bool(R._acct_answers_owns({"store": st, "phone": "5405550000", "name": "", "text": t}))
        print("%s %-5s %-24s responder-skips=%s" % ("OK " if got == want else "BAD", st, t, got)); bad += got != want
    print("live_stores", live_cfg().get("live_stores"), "accounts as_of", A.sqlite3.connect(os.path.join(AA, "accounts.sqlite")).execute("select v from meta where k='as_of'").fetchone()[0])
    print("RESULT", "PASS" if not bad else "FAIL")

if __name__ == "__main__":
    if "--selfcheck" in sys.argv:
        selfcheck(); sys.exit(0)
    if "--watch" in sys.argv:
        watch()
    else:
        main()
