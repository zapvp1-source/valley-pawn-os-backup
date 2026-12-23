#!/usr/bin/env python3
"""vp_phone_rules.py — THE counting rules for missed calls, callbacks and unanswered texts (Joshua, 2026-12-22).

One home for the rules in fleet/PHONE_TEXT_COUNTING_RULES.md so every report, alert and scorecard counts the same
way. People are managed on these numbers. If a job needs to know "was that a store miss?", "did staff answer?",
"is this text asking for something?" it imports this module; it does not write its own version.

Used by: call_week_grade.py (weekly Phone & Text Review), texting_scorecard.py (daily), chekkit_unanswered.py
(morning / end-of-day 10-minute checks), chekkit_api.is_staff / text_status (zoom_missed_alert.py, missed_call_report.py).
stdlib only; no network, no Slack. The judge needs an `ask` function from the caller (vp_ai lives with the caller).

  miss_kind(result, total_secs)   'quick' (caller hung up quickly) | 'overflow' (sent to overflow within seconds) | 'rang' (rang out = the store-side miss)
  is_staff_msg(m)                 a text typed by a named employee (account-owner / no-sender texts are automated)
  is_auto_msg(m), is_visit_msg(m) automated text; automated text that only goes out after a recorded transaction
  no_request(m)                   reason string when a customer message cannot be "asking for something" (STOP, thanks, tapback...), else ''
  thread_text(msgs, i)            compact transcript around customer message i, for the judge
  judge_threads(cands, cache_dir, ask, ...)   one cached verdict per thread: waiting | not_waiting (+ reason)
Message dicts may be raw Chekkit API rows (createdAt) or the weekly dump rows (t).
"""
import datetime as dt, json, os, re, time
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
QUICK_HANGUP_SECS = 31     # abandoned, total length <= this  -> caller hung up quickly (menu ~13 s + under ~20 s ringing)
QUICK_OVERFLOW_SECS = 35   # overflowed, total length <= this -> sent to overflow within seconds (phones never rang out)
MENU_SECS = 13             # phone menu length; only used for ring seconds when a call has no saved call path
KIND_LABEL = {"quick": "caller hung up quickly", "overflow": "sent to overflow within seconds", "rang": "rang out"}

AUTOMATION_SENDERS = {"joshua davis"}   # Chekkit shows the account owner on webhook / campaign / AI texts; no sender = Facebook auto-replies
STOP_WORDS = {"stop", "stopall", "stop all", "unsubscribe", "remove me", "stop texting me", "cancel", "end", "quit", "start", "unstop", "oops"}
ACK_PHRASES = ("thank you so much", "thank you very much", "thanks so much", "thanks a lot", "thank you", "thanks", "thankyou", "thank u", "thx", "ty",
               "you're welcome", "youre welcome", "your welcome", "no problem", "no worries", "sounds good", "sounds great", "will do", "got it",
               "have a good day", "have a great day", "have a nice day", "have a good one", "have a good night", "have a good evening", "have a great weekend",
               "you too", "okay", "ok", "kk", "k", "great", "perfect", "awesome", "cool", "much", "again", "sir", "ma'am", "maam", "man", "and", "so")
GREET_RX = re.compile(r"^(hey|hi|hello|yo|good (morning|afternoon|evening))( there)?$")
TAPBACK_RX = re.compile(r"^\W*(liked|loved|emphasized|emphasised|laughed at|disliked|questioned|reacted)\b.{0,12}[“\"”]|^\W{0,16}\s*to\s*[“\"”]", re.I | re.S)
VISIT_MARKERS = ("thanks for coming in", "thanks for choosing valley pawn", "leave us a quick review", "leaving us a quick review")   # sent only after a recorded transaction
TEXT_BATCH = 10


def p10(n):
    d = "".join(ch for ch in str(n or "") if ch.isdigit())
    if len(d) == 11 and d.startswith("1"):
        d = d[1:]
    return d if len(d) == 10 else None


def miss_kind(result, total_secs):
    """A call logged as missed is one of three. Only 'rang' is a store-side miss."""
    r = (result or "").strip().lower().replace(" ", "_").replace("-", "_")
    try:
        secs = int(float(total_secs or 0))
    except (TypeError, ValueError):
        secs = 0
    if r == "abandoned" and secs <= QUICK_HANGUP_SECS:
        return "quick"
    if r == "overflowed" and secs <= QUICK_OVERFLOW_SECS:
        return "overflow"
    return "rang"


def mt(m):
    """Message time (aware, ET) from a dump row ('t') or a raw Chekkit row ('createdAt')."""
    s = m.get("t") or m.get("createdAt") or ""
    try:
        return dt.datetime.fromisoformat(str(s).replace("Z", "+00:00")).astimezone(ET)
    except Exception:
        return None


_VORTEX_ACTIONS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fleet", "state", "vortex", "waiting", "actions.jsonl")
_vortex_cache = {"mtime": None, "rows": []}


def _vortex_texts():
    """Texts a store employee sent from Vortex (Customers waiting). Chekkit shows them under the account owner, so they
    would look automated; fleet/state/vortex/waiting/actions.jsonl is the record that a person sent them."""
    try:
        mtime = os.path.getmtime(_VORTEX_ACTIONS)
    except OSError:
        return []
    if mtime != _vortex_cache["mtime"]:
        rows = []
        try:
            for line in open(_VORTEX_ACTIONS):
                try:
                    a = json.loads(line)
                except ValueError:
                    continue
                if a.get("action") == "text" and a.get("ok") and not a.get("test") and a.get("body"):
                    try:
                        at = dt.datetime.fromisoformat(str(a.get("at")).replace("Z", "+00:00"))
                    except Exception:
                        continue
                    rows.append((plain(a["body"])[:120], at))
        except OSError:
            rows = []
        _vortex_cache.update(mtime=mtime, rows=rows)
    return _vortex_cache["rows"]


def is_staff_msg(m):
    """A text a person at the store sent: typed in Chekkit by a named employee, or sent from Vortex by an employee
    (logged in actions.jsonl). Texts under the account owner's name or with no sender are otherwise automated."""
    if m.get("sender") != "business":
        return False
    sb = (m.get("sentBy") or "").strip().lower()
    if sb and sb not in AUTOMATION_SENDERS:
        return True
    rows = _vortex_texts()
    if rows:
        body, t = plain(m.get("text"))[:120], mt(m)
        if body and t:
            return any(b and (body.startswith(b[:100]) or b.startswith(body[:100])) and abs((t - at).total_seconds()) <= 900 for b, at in rows)
    return False


def is_auto_msg(m):
    return m.get("sender") in ("business", "ai") and not is_staff_msg(m)


def is_visit_msg(m):
    return is_auto_msg(m) and any(k in (m.get("text") or "").lower() for k in VISIT_MARKERS)


def plain(t):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9' ]+", " ", (t or "").lower().replace("’", "'"))).strip()


def no_request(m):
    """Deterministic: this customer message cannot be 'asking for something'. Returns a reason or ''."""
    raw = (m.get("text") or "").strip()
    pl = plain(raw)
    if not raw:
        return ""                                  # photo only: needs the thread read in context
    if pl in STOP_WORDS:
        return "STOP / opt-out"
    if TAPBACK_RX.search(raw):
        return "tapback"
    if not re.search(r"[a-z0-9]", pl):
        return "emoji only"
    if "sent from my car" in pl or pl.startswith("i'm driving") or pl.startswith("im driving"):
        return "auto-responder"
    if GREET_RX.match(pl):
        return "greeting only"
    rest = " " + pl + " "
    for ph in ACK_PHRASES:
        rest = rest.replace(" " + ph + " ", "  ")
    if not rest.strip():
        return "thanks / ok"
    return ""


def thread_text(msgs, last_i, upto=None):
    """Compact transcript for the judge: up to 14 messages before customer message last_i, and everything after
    (or only what came before `upto`, an aware datetime, when the question is about a point in time)."""
    lines = []
    for i, m in enumerate(msgs[max(0, last_i - 14):], max(0, last_i - 14)):
        t = mt(m)
        if upto and t and i > last_i and t > upto:
            break
        who = {"customer": "CUSTOMER", "event": "SYSTEM", "note": "STAFF NOTE"}.get(m.get("sender")) or ("STAFF" if is_staff_msg(m) else "AUTO")
        body = (m.get("text") or "").replace("\n", " / ").replace('"', "'")[:500] + (" [photo]" if m.get("media") else "")
        lines.append("%s%s %s: %s" % (">>> " if i == last_i else "", t.strftime("%a %m/%d/%Y %I:%M %p") if t else "?", who, body))
    return "\n".join(lines)


JUDGE_SYSTEM = """You audit text-message threads between customers and Valley Pawn (five pawn stores). People are managed on the result, so be exact and literal.
For each thread decide ONE thing: after the customer's LAST message (the line marked >>>, read together with the customer lines just before it), did the store still owe that customer an answer from a person?
Lines are labelled CUSTOMER, STAFF (a store employee typed it), AUTO (an automated text: AI reply, missed-call text, reminder, campaign), STAFF NOTE and SYSTEM. [photo] marks a picture you cannot see.

verdict "waiting" — choose only when one of these is true:
  asked_question          the customer's last message asks a question or asks for a price, an offer, information or help, and no STAFF line and no complete AUTO answer followed.
  answered_store_question the customer gave what the store (STAFF or AUTO) had asked for — photos, model, condition, sell-or-pawn, the price they want, yes/no — and is now waiting for the store's offer or answer.
verdict "not_waiting" — choose when one of these is true:
  automated_reply_answered an AUTO line AFTER the last customer message fully and correctly answered it and nothing more was needed from a person. Examples: a balance / amount-owed / due-date / account question answered with 'we cannot share account details by text, please call the store' (that is company policy and a complete answer); hours or address given; told the item must be seen in person. IGNORE the standard closing tag '(Automated reply - a team member will follow up.)' — it is on every automated text and is not a promise. BUT if the AUTO line's own sentences say the team will text an offer, will confirm, will check, or will get back about this request, the customer is still waiting: that is "waiting", not this.
  store_already_answered   STAFF had already given the store's answer or offer before the last customer message, and the last message adds no new question (for example a photo or a remark sent after 'come on in').
  coming_in                the customer says they will come in, bring it in, stop by, or pay on a stated day.
  declined                 the customer turned down the store's offer or price, said never mind, or said they will let it go — including a polite 'if you can do better let me know'.
  thanks_or_ack            thanks, ok, a reaction, a sign-off.
  vendor_or_spam           a sales pitch, a text from another business, a wrong number, an automated message from some other company.
  job_seeker_answered      someone asking about a job who was already answered.
  no_request               a greeting with nothing else, a complaint or parting remark with no question, or a statement that asks for nothing.
Use the transcript only. Never guess what a photo shows.
Return ONLY a JSON list, one object per thread, in the order given: {"id": "<thread id>", "verdict": "waiting" or "not_waiting", "reason": "<one code from above>", "note": "<12 words or fewer, plain>"}.
JSON RULES: valid JSON only, no markdown fence, no double quote characters inside any string value."""


def judge_threads(cands, cache_dir, ask, names=None, log=None):
    """cands: [{'id','key','store','text'}] -> {key: {'verdict','reason','note'}}. One verdict per thread +
    last-message time, cached in cache_dir so a rerun gives the same answer. ask(prompt, system, tag) -> list of dicts."""
    os.makedirs(cache_dir, exist_ok=True)
    out, todo = {}, []
    for c_ in cands:
        f = os.path.join(cache_dir, re.sub(r"[^A-Za-z0-9_.-]", "_", c_["key"]) + ".json")
        c_["_f"] = f
        try:
            out[c_["key"]] = json.load(open(f)); continue
        except Exception:
            todo.append(c_)
    for i in range(0, len(todo), TEXT_BATCH):
        batch = todo[i:i + TEXT_BATCH]
        prompt = "Judge these %d threads.\n\n%s" % (len(batch), "\n\n".join(
            "=== THREAD id %s | %s\n%s" % (c_["id"], (names or {}).get(c_["store"], c_["store"]), c_["text"]) for c_ in batch))
        got = None
        for attempt in range(3):
            try:
                got = ask(prompt, JUDGE_SYSTEM, "txt%d-a%d" % (i // TEXT_BATCH + 1, attempt + 1)); break
            except Exception as e:
                if log:
                    log("texts: judge batch %d attempt %d failed %s: %s" % (i // TEXT_BATCH + 1, attempt + 1, type(e).__name__, str(e)[:120]))
                time.sleep(5 + 10 * attempt)
        by_id = {str(g.get("id")): g for g in (got or []) if isinstance(g, dict)}
        for c_ in batch:
            g = by_id.get(str(c_["id"]))
            if not g or g.get("verdict") not in ("waiting", "not_waiting"):
                continue
            row = {"verdict": g["verdict"], "reason": str(g.get("reason") or ""), "note": str(g.get("note") or "")[:160]}
            out[c_["key"]] = row
            json.dump(row, open(c_["_f"], "w"))
    return out
