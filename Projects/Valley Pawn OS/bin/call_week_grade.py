#!/usr/bin/env python3
"""call_week_grade.py — the weekly Phone & Text Review, native (no Cowork session, no screen).

WHY (comms review 2026-10-20): the Sep 28–Oct 18 review was the single most actionable thing the business
produced (Joshua posted its findings to #general 10/20), and it still depended on a hand-run session reading
1,790 calls with 41 subagents. "Local scheduled-task creation is now blocked on this Mac" (CHANGELOG 10/18),
so the weekly cadence never started. This agent does the whole job on the Mac every Monday:

  1. PULL      call_week_review.py --since/--until (read-only Zoom S2S: call history, recordings index,
               local whisper transcripts through the existing harvester). Skipped when the week folder is
               already complete.
  2. GRADE     every recorded call's transcript -> the SAME JSON row the hand review used
               (Call Analysis/week_2026-09-28/review_*.json schema), via vp_ai (Claude API, Keychain key),
               8 calls per request, cached per call in week_<since>/grades/<zoom id>.json (re-runs resume).
               Silent / <12-word transcripts are classed without an API call.
  3. STATS     missed-while-open, callbacks, never-reached, by store (store hours from
               fleet/missed_call_text_config.json — the one file that drives every hours decision).
  4. TEXTS     read-only Chekkit API audit per store for the week: conversations, customer messages with no
               staff answer by Sunday night, automated (AI / missed-call) texts, STOPs.
  5. WRITE     numbers table + cross-store themes + per-store bullets (one verbatim quote each) + texts,
               narrative drafted by vp_ai from the graded rows ONLY (it never sees audio and is told so),
               rendered to HTML and PDF (Playwright/Chrome, headless, its own temp profile — never pw-vp).
               Copies the PDF into Drive for Desktop "Call Reviews" when that folder exists.
  6. DELIVER   3–5 plain lines + the PDF path through fleet/outbox (ops bot DM to Joshua). Output is for
               Joshua ONLY — it names staff and customers; never a channel. One CHANGELOG line.

  call_week_grade.py                      last Mon–Sun, full run (DM at the end)
  call_week_grade.py --since 2026-10-12 --until 2026-10-18
  call_week_grade.py --render             everything except the DM/CHANGELOG line
  call_week_grade.py --max-calls 40       grade only the first N calls (smoke test; marks the run partial)
  call_week_grade.py --no-pull            never call Zoom (use what is on disk); texts come from week/text_threads.json when it exists
  call_week_grade.py --save-paths --save-threads --since .. --until ..   backfill a week's call paths / text threads and exit
  call_week_grade.py --corrected "what changed" --since .. --until ..    re-issue a delivered week as a corrected edition (no DM)
COUNTING RULES (2026-12-22, Joshua: people are managed on these numbers) — see "3. stats" and "4. texts" below and
Call Analysis/weekly/WEEKLY_CUSTOMER_COMMS_AUDIT_SPEC.md "Measurement rules — verified 2026-12-22". Acceptance test:
  call_week_grade.py --since 2026-12-14 --until 2026-12-20 --no-pull --render   must give, CUL HAR WAY LEX ROA:
  logged missed 12 15 6 7 5 · hung up quickly 6 4 2 0 5 · overflow within seconds 2 0 3 0 0 · rang out 4 11 1 7 0 ·
  rang out while on another call 0 7 0 0 - · store-side missed callers 6 9 4 4 0 · reached same day 2 8 4 2 - ·
  later 1 1 0 1 - · never 3 0 0 1 - · texts truly unanswered 0 1 2 0 0 (HAR Thu 12/17 11:23 AM, WAY Wed 12/16 2:18 PM,
  WAY Fri 12/18 5:10 PM). If a change to this file breaks those numbers, the change is wrong.
Rule 18: if transcripts are missing for more than 10% of recordings, or any store's grading failed, the
numbers are still written but the DM says plainly what is incomplete; a failed PDF leaves the HTML.
stdlib only + vp_ai + (optional) playwright. Logs never carry customer names or numbers (last-4 only).
"""
import argparse, collections, datetime as dt, glob, json, os, re, shutil, subprocess, sys, time
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OS_DIR = os.path.dirname(HERE)
PROJECTS = os.path.dirname(OS_DIR)
CA = os.path.join(PROJECTS, "Call Analysis")
PIPE = os.path.join(PROJECTS, "Zoom Call Pipeline")
TX = os.path.join(PIPE, "out", "transcripts")
FLEET = os.path.join(OS_DIR, "fleet")
CONFIG = os.path.join(FLEET, "missed_call_text_config.json")
ET = ZoneInfo("America/New_York")
UTC = dt.timezone.utc
JOSHUA = "U03BB52MDSA"
TASK = "weekly-phone-text-review"
STORES = ["CUL", "HAR", "WAY", "LEX", "ROA"]
NAMES = {"CUL": "Culpeper", "HAR": "Harrisonburg", "WAY": "Waynesboro", "LEX": "Lexington", "ROA": "Roanoke",
         "PRE": "Preston", "UNK": "Preston"}
EXT = {"802": "HAR", "805": "HAR", "803": "WAY", "806": "WAY", "807": "LEX", "804": "LEX",
       "808": "CUL", "810": "CUL", "809": "ROA", "812": "ROA", "813": "PRE"}
MISS = {"no_answer", "abandoned", "voicemail", "hang_up", "overflowed", "busy", "ring_timeout", "missed", "timeout", "rejected"}
BATCH = 8
TEXT_BUDGET_SECS = 1800  # 2026-12-07: hard ceiling on the Chekkit read (see save_threads()); a slow day measured ~18 min. 2026-12-22: 20 -> 30 min, the dump now
                         # keeps every thread active in the week (needed to see staff texts to missed callers); a normal day takes ~13 min.
MODEL = "claude-sonnet-5-5"

SCHEMA = {
    "call": "int (the CALL number in the header)", "type": "customer|employee_internal|vendor_business|voicemail_outbound|spam_robocall|wrong_number|silent_or_unintelligible",
    "intent": "loan_payment_or_extension|loan_payoff_or_redeem|sell_item|pawn_loan_new|buy_item|item_availability_or_price|firearm|gold_silver_jewelry|layaway|follow_up_on_item|hours_location|complaint|other",
    "category": "item category or none", "item": "short item description or empty",
    "outcome": "deal_or_customer_coming_in|payment_or_extension_handled|info_given|unresolved_callback_promised|unresolved_no_help|turned_away_we_dont_take|declined_price_or_condition|not_in_stock|voicemail_left|n/a",
    "turned_away_reason": "why we said no, or empty", "qualifying_questions": "true|false|null (sell/pawn calls only: did staff ask brand/model/condition/what comes with it)",
    "offered_loan_vs_buy": "true|false|null (sell/pawn calls only)", "staff_name": "first name of the employee on the call or empty",
    "service_rating": "1-5 or null (customer calls only)", "flags": "list from the FLAG LIST, empty if none",
    "summary": "one or two plain sentences, name the staff member", "quote": "one short verbatim line from the transcript that best shows the issue or the praise, or empty"}
FLAGS = ["past-due loan handled against policy", "promised callback", "excellent handling worth praising", "odd/weird conversation",
         "unverified caller given loan/account/collateral details", "stolen-property or police matters", "customer complaint or angry customer",
         "wrong or made-up policy/hours", "long hold", "personal call on store line", "low cash / can't fund", "FFL/background-check handling issues",
         "lost sale due to our process", "gossip or inappropriate talk on the line", "firearm details confirmed to unverified caller",
         "staff badmouthing company/coworkers/management", "price quote given by phone without seeing the item", "customer told to use the app instead of being helped"]
POLICY = """Policy context (Full Circle Finance Inc DBA Valley Pawn, 5 Virginia stores):
- Loans (CEO decision 2026-10-25, supersedes the 10/24 deck reading): a loan is due on its due date. There is NO grace period — any mention of a "grace period" (e.g. "five-day grace period", "you have a few days of grace") to a customer is a FLAG ("wrong or made-up policy/hours"). A late fee applies on the 6th day past due — saying so is CORRECT. Internal timeline (staff only, read from Bravo, never quoted to customers as a promise): held through 30 days past due, eligible to pull on day 31, done by day 61; a first-payment default is expired at once. A customer asking how long we will hold it should hear "Your loan is due on its due date." Staff may NOT promise a hold on a past-due loan, quote "two months", "60 days", "75 days", "75 days and you're fine", or any hold/date not read from Bravo; payments (CEO correction 2026-10-25): the minimum payment is the extension (current charges, new 30-day term); a customer MAY pay more than the extension, in the store, and the extra goes toward principal (smaller loan, smaller next charge) — offering, explaining or taking a payment above the extension toward principal is CORRECT; promising or offering to take a payment SMALLER than the extension (e.g. "just put something on it", "pay $20 now and the rest Friday") is a FLAG; the payoff redeems the item. The MobilePawn app takes extensions only (debit card, $1.99 per payment); principal paydowns and payoffs are in store — telling a customer they can pay off or pay down in the app is a FLAG. Taking a card number by phone is a FLAG. Payments and extensions BEFORE the due date are normal.
- FLAG "past-due loan handled against policy" (2026-10-25) is ONLY for a past-due/loan call that breaks the rules above: promising or agreeing to hold a past-due item, or giving any hold length or date not read from Bravo ("two months", "60 days", "75 days", "you're fine till...", "nothing gets pulled until..."); any promise that runs past day 61 past due; promising a hold on a first-payment default (a loan that never had a payment); offering or taking a payment smaller than the extension ("just put something on it", splitting the extension across paydays); a wrong late-fee quote (no late fee after day 5, a fee before the 6th day past due, or a rate/amount that is not read from Bravo/the ticket); telling the customer about a grace period. It is NOT a flag to: read the due date and days past due from Bravo, tell a customer inside the 30-day hold that the item is still here, note the day the customer says they will come in (that is the script), remind a customer before or on the due date, quote the extension or payoff from Bravo, or take an extension/payoff. Use this flag only when the transcript shows the violation; do not use it just because a loan is past due.
- Account details (balance, items, due dates, loan status) only to the verified account holder — ALL THREE of full name + date of birth + the phone number on file must match — or to a person with a signed power of attorney on file. Never to a spouse, relative, parent, friend or someone "calling for" the holder otherwise, never to an unverified "police/ATF" caller — take a number and have a manager verify. Never confirm a firearm by phone (flag "firearm details confirmed to unverified caller"). Giving details after only a name, only a DOB, or name + DOB without the phone match is a FLAG ("unverified caller given loan/account/collateral details").
- Police/ATF/law-enforcement callers: be friendly and cooperative, get the caller's name, badge number and department, then call back through the department's MAIN number (not a number the caller gives) before sharing ANY customer, loan or item information, and tell the Manager. Taking those details and calling back is CORRECT; giving customer/loan/item details to a caller who says they are police before that callback is a FLAG ("unverified caller given loan/account/collateral details") and also "stolen-property or police matters".
- Want-list: Valley Pawn has NO want-list. For a request we cannot fill, staff take the caller's name and number and call them when one comes in (and may check the other four stores). Not taking a name and number on an unfilled request is "lost sale due to our process"; telling a customer they are "on our want-list" is not a flag by itself if a name and number were taken.
- We do not take cell phones. Handguns 21+, long guns 18+. No firearm returns. 30-day warranty on retail. Layaway: deposit then a payment at least every 30 days.
- Staff should ask qualifying questions on sell/pawn calls (brand, model, condition, what comes with it) and offer a loan as well as a buy. Phone price quotes without seeing the item are discouraged.
- Hours: Culpeper/Roanoke/Waynesboro/Harrisonburg Mon-Fri 10-6, Sat 10-5; Lexington Mon Tue Thu Fri Sat 10-6 (closed Wed); all closed Sunday.
- The free MobilePawn app (thevalleypawn.com/app) takes extensions only, by debit card, $1.99 per payment; payoffs and payments toward principal are in the store."""


# ---------------------------------------------------------------- helpers
def log(msg):
    print(dt.datetime.now(ET).strftime("%H:%M:%S"), msg, flush=True)


def ledger(sentence, needs="no"):
    with open(os.path.join(FLEET, "FAILURE_LEDGER.md"), "a") as f:
        f.write("| %s (native) | %s | %s | NEEDS_HUMAN: %s | OPEN |\n" % (dt.datetime.now(ET).strftime("%Y-%m-%d %H:%M ET"), TASK, sentence, needs))


def last_week(today=None):
    today = today or dt.datetime.now(ET).date()
    mon = today - dt.timedelta(days=today.weekday() + 7)
    return mon, mon + dt.timedelta(days=6)


def et(s):
    try:
        return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(ET)
    except Exception:
        return None


def l4(n):
    d = "".join(c for c in str(n or "") if c.isdigit())
    return "…" + d[-4:] if d else "…?"


def cfg():
    return json.load(open(CONFIG))


def during_hours(t, s):
    if t.weekday() not in s.get("days", []):
        return False
    o = dt.time.fromisoformat(s.get("open", "10:00"))
    c = dt.time.fromisoformat(s.get("close_by_weekday", {}).get(str(t.weekday()), s.get("close", "18:00")))
    return o <= t.time() < c


# ---------------------------------------------------------------- 1. pull
def pull(since, until, d, allow_pull):
    st = {}
    try:
        st = json.load(open(os.path.join(d, "status.json")))
    except Exception:
        pass
    have = os.path.exists(os.path.join(d, "call_history.json")) and os.path.exists(os.path.join(d, "recordings_index.json"))
    if have and st.get("phase") == "done" and st.get("until") == until:
        log("pull: week folder complete, skipping Zoom"); return True
    if not allow_pull:
        log("pull: --no-pull and folder incomplete"); return have
    import importlib.util
    spec = importlib.util.spec_from_file_location("cwr", os.path.join(HERE, "call_week_review.py"))
    cwr = importlib.util.module_from_spec(spec); spec.loader.exec_module(cwr)
    log("pull: call_week_review.work %s..%s (transcribes locally, can take ~1h)" % (since, until))
    cwr.work(since, until)
    try:
        st = json.load(open(os.path.join(d, "status.json")))
    except Exception:
        st = {}
    return st.get("phase") == "done"



# ---------------------------------------------------------------- 1b. week inputs saved to disk (2026-12-22)
# Joshua 12/22: people are managed on these numbers. Two inputs were never kept, so nothing could be re-checked:
#   call_paths.json    Zoom's per-leg call path for EVERY call of the week (exact ring seconds, who rang, overflow
#                      cause). Before this only the last ~2 days could be read back.
#   text_threads.json  every Chekkit conversation with a customer message in the week, ALL its messages
#                      (sender, sentBy, channel, time, text). texts() and the unanswered list are computed from it.
# Both are written during the normal pull; --save-paths / --save-threads backfill a week; --no-pull reads the files.
PATHS_FILE = "call_paths.json"
THREADS_FILE = "text_threads.json"


def save_paths(d):
    """GET /phone/call_history/{id} for every row of call_history.json -> week/call_paths.json {id: [hops]}.
    Resumes (ids already saved are skipped). Read-only Zoom S2S. Returns (saved, errors)."""
    hist = json.load(open(os.path.join(d, "call_history.json")))
    p = os.path.join(d, PATHS_FILE)
    try:
        have = json.load(open(p))
    except Exception:
        have = {}
    sys.path.insert(0, PIPE)
    from zoom_ingest import api_get
    errs = new = 0
    for r in hist:
        cid = r.get("id")
        if not cid or cid in have:
            continue
        det = None
        for attempt in range(3):
            try:
                det = api_get("/phone/call_history/" + cid); break
            except Exception as e:
                code = getattr(e, "code", None)
                if code in (400, 404):
                    break
                time.sleep(2 + 4 * attempt)
        if det is None:
            errs += 1; continue
        hops = [{k: v for k, v in hp.items() if k not in ("caller_name", "callee_name")} for hp in (det.get("call_path") or [])]
        have[cid] = hops; new += 1
        if new % 100 == 0:
            json.dump(have, open(p + ".tmp", "w")); os.replace(p + ".tmp", p)
            log("paths: %d saved" % len(have))
        time.sleep(0.12)
    json.dump(have, open(p + ".tmp", "w")); os.replace(p + ".tmp", p)
    log("paths: %d of %d calls have a saved call path (%d new, %d errors)" % (len(have), len(hist), new, errs))
    return len(have), errs


def save_threads(since, until, d):
    """Read-only Chekkit dump -> week/text_threads.json. Every conversation active since Monday 00:00 ET that has
    a customer message inside the week, with ALL of its messages (so what happened after the week is visible)."""
    import chekkit_api as ck
    start = dt.datetime.combine(since, dt.time(0), ET).astimezone(UTC)
    end = dt.datetime.combine(until + dt.timedelta(days=1), dt.time(0), ET).astimezone(UTC)
    out = {"since": since.isoformat(), "until": until.isoformat(), "generated_at": dt.datetime.now(UTC).isoformat(timespec="seconds"), "stores": {}}
    budget_end = time.time() + TEXT_BUDGET_SECS
    for code in STORES:
        o = {"threads": [], "error": ""}
        out["stores"][code] = o
        if time.time() > budget_end:
            o["error"] = "skipped: text audit time budget (%d min) exhausted" % (TEXT_BUDGET_SECS // 60); continue
        try:
            convs, before = [], None
            for _ in range(40):   # own paging (ck.conversations_since keys by phone and drops web chat / Facebook threads)
                b = ck.get(code, "/v1/conversations?limit=50" + ("&before=" + before if before else "")) or {}
                page = b.get("conversations") or []
                stop = False
                for c in page:
                    t = ck.ts(c.get("lastMessageAt"))
                    if t and t < start:
                        stop = True; continue
                    convs.append(c)
                nb = b.get("nextBefore")
                if stop or not page or not nb or nb == before:
                    break
                before = nb
                time.sleep(0.3)
            for c in convs:
                if time.time() > budget_end:
                    o["error"] = "partial: text audit time budget (%d min) exhausted" % (TEXT_BUDGET_SECS // 60); break
                cid = c.get("id") or c.get("_id") or ""
                msgs = ck.get(code, "/v1/conversations/%s/messages?limit=500" % cid).get("messages") or []
                if not any((ck.ts(m.get("createdAt")) or start) >= start for m in msgs if m.get("createdAt")):
                    continue
                cu = c.get("customer") or {}
                o["threads"].append({"id": cid, "phone": cu.get("phone"), "assignee": c.get("assignee"), "status": c.get("status"),
                                     "messages": [{"t": m.get("createdAt"), "sender": m.get("sender"), "sentBy": m.get("sentBy"),
                                                   "channel": m.get("channel"), "text": m.get("text") or "", "media": bool(m.get("media"))}
                                                  for m in sorted(msgs, key=lambda m: m.get("createdAt") or "")]})
                time.sleep(0.2)
        except Exception as e:
            o["error"] = "%s: %s" % (type(e).__name__, str(e)[:120])
        log("threads: %s %d active since the week began%s" % (code, len(o["threads"]), (" (" + o["error"] + ")") if o["error"] else ""))
    p = os.path.join(d, THREADS_FILE)
    json.dump(out, open(p + ".tmp", "w"), indent=1); os.replace(p + ".tmp", p)
    return out


# ---------------------------------------------------------------- JSON hardening (restart 2026-10-20)
# First smoke (job 20261020-1358-callweek-smoke2): 2 of 4 batches died "Expecting ',' delimiter" — the
# model put a raw double quote inside the verbatim `quote` / `summary` strings. Fix: tell it not to, parse
# tolerantly (escape stray quotes inside strings), fall back to one-object-per-line, keep the raw text
# of anything that still fails under week_<since>/grades/_raw_fail_*.txt for the next person.
def _repair_json(txt):
    """Escape double quotes that sit INSIDE a string value (the model quoting a caller verbatim)."""
    out, ins, esc, i, n = [], False, False, 0, len(txt)
    while i < n:
        c = txt[i]
        if ins:
            if esc:
                out.append(c); esc = False
            elif c == "\\":
                out.append(c); esc = True
            elif c == '"':
                j = i + 1
                while j < n and txt[j] in " \t\r\n":
                    j += 1
                end = j >= n or txt[j] in ":}]"
                if not end and j < n and txt[j] == ",":
                    k = j + 1
                    while k < n and txt[k] in " \t\r\n":
                        k += 1
                    end = k >= n or txt[k] in '"{[-0123456789' or txt.startswith(("true", "false", "null"), k)
                if end:
                    out.append(c); ins = False
                else:
                    out.append('\\"')
            else:
                out.append(c)
        else:
            if c == '"':
                ins = True
            out.append(c)
        i += 1
    return "".join(out)


def ask_rows(prompt, system, d, tag):
    import vp_ai
    raw = vp_ai.ask(prompt, system=system, model=MODEL, max_tokens=8000)
    m = re.search(r"(\[.*\]|\{.*\})", raw, re.S)
    body = m.group(1) if m else raw
    for cand in (body, _repair_json(body)):
        try:
            got = json.loads(cand, strict=False)
            return [got] if isinstance(got, dict) else got
        except Exception:
            pass
    rows = []  # one object per line / per {...} block
    for blk in re.findall(r"\{[^{}]*\}", raw, re.S):
        for cand in (blk, _repair_json(blk)):
            try:
                rows.append(json.loads(cand, strict=False)); break
            except Exception:
                continue
    if rows:
        log("grade: %s parsed %d rows after repair" % (tag, len(rows)))
        return rows
    try:
        gdir = os.path.join(d, "grades"); os.makedirs(gdir, exist_ok=True)
        open(os.path.join(gdir, "_raw_fail_%s_%s.txt" % (tag, dt.datetime.now(ET).strftime("%H%M%S"))), "w").write(raw)
    except Exception:
        pass
    raise ValueError("no parseable JSON rows")


# ---------------------------------------------------------------- 2. grade
def calls_index(d):
    idx = json.load(open(os.path.join(d, "recordings_index.json")))
    for r in idx:
        r["_t"] = et(r.get("date_time")) or dt.datetime.now(ET)
    idx.sort(key=lambda r: r["_t"])
    for n, r in enumerate(idx, 1):
        r["n"] = n
        r["store"] = r.get("store") if r.get("store") in STORES else "PRE"
    return idx


def transcripts(idx):
    files = {}
    for f in glob.glob(os.path.join(TX, "2026-*", "*.json")):
        files[os.path.basename(f)[:-5]] = f
    out, missing = {}, []
    for r in idx:
        f = files.get(r["id"])
        if not f:
            missing.append(r["id"]); continue
        try:
            t = json.load(open(f))
            out[r["id"]] = (t.get("transcript") or "").strip()
        except Exception:
            missing.append(r["id"])
    return out, missing


def header(r):
    return "=== CALL %d | %s | %s | %s | %ds | other %s | zoom id %s" % (
        r["n"], NAMES.get(r["store"], r["store"]), r["_t"].strftime("%a %m/%d %I:%M %p"), r["direction"], r["duration_s"], l4(r.get("other_number")), r["id"])


def silent_row(r):
    return {"call": r["n"], "store": r["store"], "time": r["_t"].strftime("%a %m/%d %I:%M %p"), "dir": r["direction"], "dur": r["duration_s"],
            "zoom_id": r["id"], "type": "silent_or_unintelligible", "intent": "other", "category": "none", "item": "", "outcome": "n/a",
            "turned_away_reason": "", "qualifying_questions": None, "offered_loan_vs_buy": None, "staff_name": "", "service_rating": None,
            "flags": [], "summary": "No usable audio.", "quote": ""}


def grade(idx, tx, d, max_calls=None):
    import vp_ai
    gdir = os.path.join(d, "grades"); os.makedirs(gdir, exist_ok=True)
    todo, rows, failed = [], {}, 0
    sel = idx[:max_calls] if max_calls else idx
    for r in sel:
        p = os.path.join(gdir, r["id"] + ".json")
        if os.path.exists(p):
            try:
                rows[r["id"]] = json.load(open(p)); continue
            except Exception:
                pass
        t = tx.get(r["id"])
        if t is None:
            continue
        if len(t.split()) < 12:
            rows[r["id"]] = silent_row(r); json.dump(rows[r["id"]], open(p, "w")); continue
        todo.append(r)
    log("grade: %d cached/silent, %d to grade" % (len(rows), len(todo)))
    system = ("You are reviewing transcribed phone calls for the owner of Valley Pawn. You only have machine transcripts (no audio). "
              "Be factual and specific; name the staff member when the transcript gives a name; never invent. Return ONLY a JSON list, one object per call, "
              "with exactly these keys: " + json.dumps(SCHEMA) + "\nJSON RULES: valid JSON only, no markdown fence; inside any string value never use a double quote character — use single quotes when quoting what someone said; no trailing commas.\nFLAG LIST: " + json.dumps(FLAGS) + "\n" + POLICY)
    for i in range(0, len(todo), BATCH):
        batch = todo[i:i + BATCH]
        prompt = "\n\n".join(header(r) + "\n" + tx[r["id"]][:6000] for r in batch)
        got = None
        for attempt in range(3):
            try:
                got = ask_rows("Review these %d calls. Return a JSON list with one object per CALL number, in order.\n\n%s" % (len(batch), prompt),
                               system, d, "b%d-a%d" % (i // BATCH + 1, attempt + 1))
                break
            except Exception as e:
                log("grade: batch %d attempt %d failed %s: %s" % (i // BATCH + 1, attempt + 1, type(e).__name__, str(e)[:120]))
                time.sleep(5 + 10 * attempt)
        by_n = {}
        for g in got or []:
            try:
                by_n[int(g.get("call"))] = g
            except Exception:
                pass
        for r in batch:
            g = by_n.get(r["n"])
            if not g:
                failed += 1; continue
            row = silent_row(r)
            for k in SCHEMA:
                if k in g and k != "call":
                    row[k] = g[k]
            if not isinstance(row.get("flags"), list):
                row["flags"] = []
            try:
                row["service_rating"] = int(row["service_rating"]) if row.get("service_rating") not in (None, "", "null") else None
            except Exception:
                row["service_rating"] = None
            rows[r["id"]] = row
            json.dump(row, open(os.path.join(gdir, r["id"] + ".json"), "w"))
        if (i // BATCH) % 10 == 0:
            log("grade: %d/%d" % (min(i + BATCH, len(todo)), len(todo)))
        time.sleep(0.5)
    out = [rows[r["id"]] for r in sel if r["id"] in rows]
    json.dump(out, open(os.path.join(d, "review_native.json"), "w"), indent=1)
    return out, failed


# ---------------------------------------------------------------- 3. stats
# REWRITTEN 2026-12-22 (Joshua: people are managed on these numbers; FLEET_INTAKE 12/22 09:55 + 12/55).
# Rules: Call Analysis/weekly/WEEKLY_CUSTOMER_COMMS_AUDIT_SPEC.md, "Measurement rules — verified 2026-12-22".
#   * Store is keyed by the store PHONE NUMBER (did in missed_call_text_config.json), not the extension. Since the
#     phone menu went live, store outgoing calls are logged under the menu extensions 815-819, so the old EXT map
#     put every callback in "?" and the report said "Called back 0".
#   * Every open-hours miss is one of: caller hung up quickly (abandoned, total <= 31 s) / sent to overflow within
#     seconds (overflowed, total <= 35 s) / rang out (everything else). Only "rang out" is the store-side miss.
#   * Each missed caller is counted once per store. Quick hang-ups are left out. Reached = the store called that
#     number, or the caller got through on a later call, or a staff text went out after the miss.
# The rules themselves live in ONE module shared by every phone/text job: bin/vp_phone_rules.py (2026-12-22, Joshua:
# "make sure the methodology is standard across the board").
import vp_phone_rules as R
QUICK_HANGUP_SECS, QUICK_OVERFLOW_SECS, MENU_SECS = R.QUICK_HANGUP_SECS, R.QUICK_OVERFLOW_SECS, R.MENU_SECS
_p10 = R.p10


def load_paths(d):
    try:
        return json.load(open(os.path.join(d, PATHS_FILE)))
    except Exception:
        return {}


def load_threads(d):
    try:
        return json.load(open(os.path.join(d, THREADS_FILE)))
    except Exception:
        return None


def staff_texts_by_phone(threads, visits=False):
    """{(store, phone10): [aware datetimes]} from the saved thread dump: staff (not automated) texts, or with
    visits=True the automated texts that only go out after a recorded transaction in the store ("thanks for
    coming in", review invitation) — proof the customer was served in person after the miss."""
    out = collections.defaultdict(list)
    if not threads:
        return out
    for code, o in (threads.get("stores") or {}).items():
        for th in (o or {}).get("threads") or []:
            p = _p10(th.get("phone"))
            if not p:
                continue
            for m in th.get("messages") or []:
                if (_is_visit_msg(m) if visits else _is_staff_msg(m)):
                    t = et(m.get("t") or "")
                    if t:
                        out[(code, p)].append(t)
    return out


def miss_kind(r):
    """quick = caller hung up quickly; overflow = sent to overflow within seconds; rang = rang out (store-side miss)."""
    return R.miss_kind(r.get("call_result"), r.get("duration"))


def load_calls(d, c):
    """call_history.json rows annotated with store (by phone number), other party, open-hours flag, exact ring
    start/seconds from the saved call path, and when staff were on the line. Returns (rows, paths)."""
    hist = json.load(open(os.path.join(d, "call_history.json")))
    stores = c["stores"]
    paths = load_paths(d)
    did = {v.get("did"): k for k, v in stores.items() if v.get("did")}
    learned = {}   # menu/queue extension -> store, learned from this week's rows that carry the store number
    for r in hist:
        for dn, en in ((r.get("callee_did_number"), r.get("callee_ext_number")), (r.get("caller_did_number"), r.get("caller_ext_number")),
                       (r.get("callee_did_number"), r.get("ivr_ar_ext")), (r.get("caller_did_number"), r.get("ivr_ar_ext"))):
            if dn in did and en:
                learned.setdefault(str(en), did[dn])

    def store(r):
        inbound = r.get("direction") == "inbound"
        dn = r.get("callee_did_number") if inbound else r.get("caller_did_number")
        e = str((r.get("callee_ext_number") if inbound else r.get("caller_ext_number")) or "")
        return did.get(dn) or EXT.get(e) or learned.get(e) or "?"

    def other(r):
        return (r.get("caller_did_number") or r.get("caller_number")) if r.get("direction") == "inbound" else (r.get("callee_did_number") or r.get("callee_number"))

    def secs(a, b):
        a, b = et(a or ""), et(b or "")
        return (b - a).total_seconds() if a and b else None

    for r in hist:
        r["_t"] = et(r.get("start_time")) or dt.datetime.now(ET)
        r["_e"] = et(r.get("end_time") or "") or (r["_t"] + dt.timedelta(seconds=int(r.get("duration") or 0)))
        r["_s"] = store(r); r["_o"] = other(r); r["_p"] = _p10(r["_o"])
        r["_inb"] = r.get("direction") == "inbound"
        r["_queue"] = r["_inb"] and r.get("callee_ext_type") == "call_queue"      # reached the store's phones (not ended at the menu)
        r["_menu_end"] = r["_inb"] and r.get("callee_ext_type") == "auto_receptionist"
        r["_open"] = r["_s"] in stores and during_hours(r["_t"], stores[r["_s"]])
        hops = paths.get(r.get("id")) or []
        qh = [hp for hp in hops if hp.get("callee_ext_type") == "call_queue" and hp.get("event") != "overflow"]
        mh = [hp for hp in hops if hp.get("event") == "ring_to_member"]
        r["_has_path"] = bool(hops)
        if qh:
            r["_ring_t"] = et(qh[0].get("start_time") or "") or r["_t"]
            r["_ring_secs"] = round(sum(secs(hp.get("start_time"), hp.get("end_time")) or 0 for hp in qh))
        else:
            r["_ring_t"] = r["_t"] + dt.timedelta(seconds=MENU_SECS if r.get("ivr_ar_ext") else 0)
            r["_ring_secs"] = max(0, int(r.get("duration") or 0) - (MENU_SECS if r.get("ivr_ar_ext") else 0))
        r["_member_rang"] = bool(mh) if hops else None
        # when staff were actually on the line (for "already on another call")
        if r["_inb"]:
            ans = [hp for hp in hops if hp.get("callee_ext_type") in ("user", "common_area") and hp.get("result") == "answered"]
            r["_live"] = ((et(ans[0].get("answer_time") or ans[0].get("start_time") or "") or r["_t"], r["_e"]) if ans
                          else ((r["_t"], r["_e"]) if r.get("call_result") == "answered" else None))
        else:
            r["_live"] = (r["_t"], r["_e"])   # dialing or talking: the phone is in a staff member's hand
    return hist, paths


def stats(d, c, threads=None):
    hist, paths = load_calls(d, c)
    stores = c["stores"]
    S = collections.defaultdict(collections.Counter)
    for r in hist:
        s = S[r["_s"]]
        if not r["_inb"]:
            s["out"] += 1; continue
        if r["_menu_end"]:            # ended at the phone menu: never reached the store's phones (was in no report)
            if r["_open"]:
                s["menu_served" if r.get("call_result") in ("ivr_hours", "ivr_app_link") else "menu_hangup"] += 1
            continue
        s["in"] += 1
        if r["_open"]:
            s["in_open"] += 1
            if r.get("call_result") in MISS:
                s["miss_open"] += 1
            else:
                s["ans"] += 1; s["ans_secs"] += int(r.get("duration") or 0)
        else:
            s["closed"] += 1

    staff_txt = staff_texts_by_phone(threads)
    visit_txt = staff_texts_by_phone(threads, visits=True)
    misses = sorted((r for r in hist if r["_queue"] and r["_open"] and r.get("call_result") in MISS and r["_s"] in STORES), key=lambda r: r["_t"])
    detail = []
    for m in misses:
        k = miss_kind(m); s = S[m["_s"]]
        s["miss_" + k] += 1
        busy = None
        if k == "rang":
            # was the store already on another call when this one started ringing the store's phones?
            busy = any(r is not m and r["_s"] == m["_s"] and r["_live"] and r["_live"][0] <= m["_ring_t"] < r["_live"][1] for r in hist)
            s["rang_busy"] += bool(busy)
        detail.append({"store": m["_s"], "time": m["_t"].strftime("%a %m/%d %I:%M:%S %p"), "caller": l4(m["_o"]), "result": m.get("call_result"),
                       "total_secs": int(m.get("duration") or 0), "ring_secs": m["_ring_secs"], "ring_exact": m["_has_path"],
                       "phones_rang": m["_member_rang"], "kind": {"quick": "caller hung up quickly", "overflow": "sent to overflow within seconds", "rang": "rang out"}[k],
                       "on_another_call": busy})

    # ---- each store-side missed caller once (quick hang-ups left out); status follows their LAST miss of the week
    callers = collections.OrderedDict()
    for m in misses:
        if miss_kind(m) == "quick" or not m["_o"]:
            continue
        callers.setdefault((m["_s"], m["_o"]), []).append(m)
    lag = collections.defaultdict(list); caller_rows = []
    for (st_, num), ms in callers.items():
        last = ms[-1]; s = S[st_]; s["missed_callers"] += 1
        after = [r for r in hist if r["_o"] == num and r["_t"] > last["_t"] and r["_s"] in (st_, "PRE")]
        ev = [(r["_t"], "store called back") for r in after if not r["_inb"]]
        ev += [(r["_t"], "caller got through on a later call") for r in after if r["_queue"] and r.get("call_result") not in MISS] 
        ev += [(t, "staff text") for t in staff_txt.get((st_, _p10(num)), []) if t > last["_t"]]
        # came into the store afterwards: the after-visit text only goes out once a transaction is recorded. The text is
        # sent the next morning, so a visit is never counted as same-day (it cannot be told apart from next-day).
        ev += [(t, "came into the store (recorded visit)") for t in visit_txt.get((st_, _p10(num)), []) if t > last["_t"] + dt.timedelta(hours=1)]
        ev.sort(key=lambda x: x[0])
        if not ev:
            status, how, when = "never", "", ""
        else:
            t0, how = ev[0]
            status = "same_day" if t0.date() == last["_t"].date() else "later"
            when = t0.strftime("%a %m/%d %I:%M %p")
            if how == "store called back":
                lag[st_].append((t0 - last["_t"]).total_seconds() / 60)
        s["reach_" + status] += 1
        s[{"store called back": "cb", "caller got through on a later call": "again", "staff text": "texted", "came into the store (recorded visit)": "visited", "": "never"}[how]] += 1
        caller_rows.append({"store": st_, "caller": l4(num), "misses": len(ms), "last_miss": last["_t"].strftime("%a %m/%d %I:%M %p"),
                            "status": status, "reached_by": how, "reached_at": when})

    worst = collections.defaultdict(lambda: [0, 0])
    for r in hist:
        if r["_queue"] and r["_open"] and r["_s"] in STORES:
            k = (r["_t"].strftime("%a %m/%d"), r["_s"]); worst[k][0] += 1
            worst[k][1] += (r.get("call_result") in MISS and miss_kind(r) == "rang")
    out = {}
    for s in STORES + ["PRE"]:
        x = S[s]
        L = sorted(lag[s])
        out[s] = dict(x) | {"cb": x["cb"], "again": x["again"], "texted": x["texted"], "visited": x["visited"], "never": x["never"],
                            "miss_quick": x["miss_quick"], "miss_overflow": x["miss_overflow"], "miss_rang": x["miss_rang"], "rang_busy": x["rang_busy"],
                            "missed_callers": x["missed_callers"], "reach_same_day": x["reach_same_day"], "reach_later": x["reach_later"], "reach_never": x["reach_never"],
                            "median_cb_min": round(L[len(L) // 2]) if L else None}
    out["_worst_days"] = [{"day": k[0], "store": k[1], "in": v[0], "missed": v[1]} for k, v in sorted(worst.items(), key=lambda kv: -kv[1][1])[:6] if v[1]]
    out["_misses"] = detail
    out["_missed_callers"] = caller_rows
    out["_basis"] = {"store_keyed_by": "phone number (DID)", "call_paths_saved": len(paths), "calls": len(hist),
                     "ring_seconds": "exact (Zoom call path)" if paths else "derived from total length",
                     "staff_texts_joined": threads is not None, "rules": "WEEKLY_CUSTOMER_COMMS_AUDIT_SPEC.md — Measurement rules verified 2026-12-22"}
    return out


# ---------------------------------------------------------------- 4. texts (Chekkit thread dump, read-only)
# REWRITTEN 2026-12-22. The old rule ("no staff text after the customer's last message") flagged 43 threads for
# Dec 14-20; 3 were truly unanswered. It counted STOPs, thanks, tapbacks, vendor solicitations, threads finished by
# phone, and threads where the customer simply had the last word. New rule (spec, verified 12/22):
#   a thread is unanswered ONLY if the customer's last message of the week asks for something (a question, or the
#   details/price/photos the store asked for, so they are waiting on the store) AND none of these followed:
#   a staff text · a staff call to or from that number · a staff note or a review invitation (a recorded call, visit
#   or purchase) · a correct automated answer that needed nothing more. An automated reply whose own wording says the
#   team will text an offer / confirm / follow up does NOT close the thread.
# Every unanswered thread is listed with the message, the time and who closed it, so it can be checked before
# anyone is spoken to. Judgement calls (does the last message ask for something? did the automated reply fully
# answer it?) are made once per thread by vp_ai and cached in week/text_grades/<thread>.json, so reruns are stable.
_mt, _is_staff_msg, _is_auto_msg, _is_visit_msg, _plain, _no_request = R.mt, R.is_staff_msg, R.is_auto_msg, R.is_visit_msg, R.plain, R.no_request


def _thread_text(th, last_i):
    return R.thread_text(th["messages"], last_i)


def _judge_threads(cands, d):
    """One cached verdict per thread (week/text_grades/). Rules and prompt: vp_phone_rules.JUDGE_SYSTEM."""
    return R.judge_threads(cands, os.path.join(d, "text_grades"), lambda prompt, system, tag: ask_rows(prompt, system, d, tag), NAMES, log)


def get_threads(since, until, d, fetch):
    """The week's thread dump: fresh from Chekkit when fetch is allowed (and saved), else the saved file."""
    if fetch:
        try:
            return save_threads(since, until, d)
        except Exception as e:
            log("texts: thread dump failed %s: %s — using the saved file if any" % (type(e).__name__, str(e)[:120]))
    return load_threads(d)


def texts(since, until, d, c, threads):
    """Per-store text numbers + the list of truly unanswered threads, computed from the saved thread dump."""
    if not threads:
        return {}
    start = dt.datetime.combine(since, dt.time(0), ET)
    end = dt.datetime.combine(until + dt.timedelta(days=1), dt.time(0), ET)
    try:
        calls, _p = load_calls(d, c)
    except Exception:
        calls = []
    by_phone = collections.defaultdict(list)
    for r in calls:
        if r.get("_p"):
            by_phone[r["_p"]].append(r)
    exclude = {_p10(n) for n in c.get("exclude_numbers", [])}
    out, cands, pend = {}, [], []
    for code in STORES:
        src = (threads.get("stores") or {}).get(code) or {}
        o = {"conversations": 0, "customer_threads": 0, "customer_msgs": 0, "unanswered_threads": 0, "old_rule_flagged": 0, "automated": 0, "campaign_texts": 0,
             "stops": 0, "ai_replies": 0, "error": src.get("error", "") if src else "no thread dump for this store", "unanswered": [], "closed_how": {}}
        how = collections.Counter()
        for th in src.get("threads") or []:
            ms = [m for m in th.get("messages") or [] if _mt(m)]
            wk = [m for m in ms if start <= _mt(m) < end]
            if not wk:
                continue
            p10 = _p10(th.get("phone"))
            if p10 and p10 in exclude:
                continue                                           # staff / owner phones (tests) are not customers
            o["conversations"] += 1
            cust = [m for m in wk if m.get("sender") == "customer"]
            o["customer_msgs"] += len(cust)
            _am = lambda m: _is_auto_msg(m) and any(k in (m.get("text") or "").lower() for k in ("automated reply", "sorry we missed your call", "thanks for reaching out"))
            o["automated"] += sum(1 for m in wk if _am(m))                      # AI replies + missed-call texts (what the table row says)
            o["campaign_texts"] += sum(1 for m in wk if _is_auto_msg(m) and not _am(m))   # reminders, birthday, review invites, blasts
            o["ai_replies"] += sum(1 for m in wk if _is_auto_msg(m) and "automated reply" in (m.get("text") or "").lower())
            o["stops"] += sum(1 for m in cust if _plain(m.get("text")) in ("stop", "stopall", "stop texting me", "unsubscribe", "remove me"))
            if not cust:
                continue
            o["customer_threads"] += 1
            last = cust[-1]; li = ms.index(last); lt = _mt(last)
            after = ms[li + 1:]
            if not any(_is_staff_msg(m) for m in after) and _plain(last.get("text")) not in ("thanks", "thank you", "ok", "okay", "stop"):
                o["old_rule_flagged"] += 1                        # what the pre-12/22 rule would have counted (kept for comparison only)
            closes = [m for m in after if m.get("sender") == "event" and "closed this conversation" in (m.get("text") or "")]
            closed_by = (closes[-1].get("sentBy") or "") if closes else ""
            closed_at = _mt(closes[-1]).strftime("%a %m/%d %I:%M %p") if closes else ""
            # ---- what followed the customer's last message
            staff_txt = next((m for m in after if _is_staff_msg(m)), None)
            staff_call = next((r for r in sorted(by_phone.get(p10, []), key=lambda r: r["_t"]) if r["_e"] > lt and r["_s"] in (code, "PRE")
                               and ((not r["_inb"] and r.get("call_result") == "connected") or (r["_queue"] and r.get("call_result") not in MISS))), None) if p10 else None
            note = next((m for m in after if m.get("sender") == "note"), None)
            invite = next((m for m in after if _is_visit_msg(m)), None)
            nr = _no_request(last)
            if nr:
                how["not a request: " + nr] += 1; continue
            if staff_txt:
                how["staff text"] += 1; continue
            if staff_call:
                how["staff call"] += 1; continue
            if note:
                how["staff note (call / visit / purchase recorded)"] += 1; continue
            if invite:
                how["recorded visit (after-visit text followed)"] += 1; continue
            burst = []
            for m in reversed(ms[:li + 1]):
                if m.get("sender") == "customer":
                    burst.insert(0, m)
                elif m.get("sender") in ("business", "ai"):
                    break
            msg = " / ".join(((m.get("text") or "").strip() or "[photo]") for m in burst[-4:])[:220]
            key = "%s_%s_%s" % (code, th.get("id"), (last.get("t") or "")[:19])
            cands.append({"id": th.get("id"), "key": key, "store": code, "text": _thread_text({"messages": ms}, li)})
            pend.append((code, key, {"store": code, "customer": l4(th.get("phone")) if th.get("phone") else "(no number)", "channel": {"phone": "text", "webchat": "web chat", "facebook": "Facebook"}.get(last.get("channel"), last.get("channel") or "text"),
                                     "time": lt.strftime("%a %m/%d %I:%M %p"), "message": msg, "closed_by": closed_by, "closed_at": closed_at}))
        o["_how"] = how
        out[code] = o
    verdicts = _judge_threads(cands, d) if cands else {}
    for code, key, row in pend:
        v = verdicts.get(key)
        o = out[code]
        if v is None:
            o["error"] = (o["error"] + "; " if o["error"] else "") + "1 thread could not be judged (listed as unanswered so it gets checked)"
            v = {"verdict": "waiting", "reason": "not_judged", "note": "could not be judged automatically"}
        if v["verdict"] == "waiting":
            try:
                first = (row["closed_by"] or "").split(" ")[0]
                if row["closed_by"] and not _staff_ok(first, code):
                    row["closed_by"] = "a team member"
            except Exception:
                row["closed_by"] = "a team member" if row["closed_by"] else ""
            row["why"] = {"asked_question": "customer asked, nobody answered", "answered_store_question": "customer sent what we asked for, no offer or answer followed",
                          "not_judged": "could not be judged automatically"}.get(v["reason"], v["reason"])
            row["note"] = v.get("note", "")
            o["unanswered"].append(row); o["unanswered_threads"] += 1
        else:
            o["_how"]["not a request: " + v["reason"].replace("_", " ")] += 1
    for code in STORES:
        o = out[code]
        o["closed_how"] = dict(o.pop("_how").most_common())
        o["unanswered"].sort(key=lambda r: dt.datetime.strptime(r["time"][4:], "%m/%d %I:%M %p"))
    return out


# ---------------------------------------------------------------- 5. aggregate + narrative
def aggregate(rows):
    agg = {}
    for s in STORES + ["PRE"]:
        rs = [r for r in rows if r.get("store") == s]
        cu = [r for r in rs if r.get("type") == "customer"]
        sl = [r for r in cu if r.get("intent") in ("sell_item", "pawn_loan_new")]
        rt = [r["service_rating"] for r in cu if isinstance(r.get("service_rating"), int)]
        fl = collections.Counter(f for r in rs for f in (r.get("flags") or []))
        agg[s] = {"recorded": len(rs), "customer": len(cu),
                  "deals": sum(r.get("outcome") == "deal_or_customer_coming_in" for r in cu),
                  "callback_promised": sum(r.get("outcome") == "unresolved_callback_promised" for r in cu),
                  "no_help": sum(r.get("outcome") == "unresolved_no_help" for r in cu),
                  "turned_away": sum(r.get("outcome") in ("turned_away_we_dont_take", "declined_price_or_condition") for r in cu),
                  "not_in_stock": sum(r.get("outcome") == "not_in_stock" for r in cu),
                  "sell_calls": len(sl), "qualifying": sum(r.get("qualifying_questions") is True for r in sl),
                  "loan_offered": sum(r.get("offered_loan_vs_buy") is True for r in sl),
                  "rating": round(sum(rt) / len(rt), 2) if rt else None,
                  "intents": collections.Counter(r.get("intent") for r in cu).most_common(6),
                  "flags": fl.most_common(14),
                  "staff": collections.Counter(r.get("staff_name") for r in cu if r.get("staff_name")).most_common(6),
                  "holds_past_due": fl.get("past-due loan handled against policy", 0) + fl.get("hold/extension past due after Oct 1", 0),   # old label kept so pre-10/25 grade caches still count
                  "unverified": fl.get("unverified caller given loan/account/collateral details", 0) + fl.get("firearm details confirmed to unverified caller", 0),
                  "turned": [(r.get("item", "")[:30], r.get("turned_away_reason", "")[:40]) for r in cu if r.get("outcome") in ("turned_away_we_dont_take", "declined_price_or_condition")][:20]}
    return agg


def _ask_meta(prompt, system, max_tokens):
    """vp_ai.ask plus the stop reason (restart 2026-10-20: a narrative came back cut off at ~6.5k chars with
    no error — we need to know whether that was max_tokens). Same key, same endpoint, nothing else."""
    import vp_ai, urllib.request
    # 2026-10-25: every narrative since 10/24 hit max_tokens with only 1-4k chars of text — the output budget was being
    # spent on non-text (thinking) blocks. Ask with thinking disabled and a larger budget; if the API rejects the
    # thinking field, retry once without it. Block types are logged so the next failure is diagnosable.
    import urllib.error
    def _call(with_off):
        body = {"model": MODEL, "max_tokens": max_tokens, "system": system, "messages": [{"role": "user", "content": prompt}]}
        if with_off:
            body["thinking"] = {"type": "disabled"}
        req = urllib.request.Request(vp_ai.API, data=json.dumps(body).encode(), method="POST", headers={
            "content-type": "application/json", "x-api-key": vp_ai.key(), "anthropic-version": "2023-06-01"})
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.load(r)
    try:
        resp = _call(False)   # 10/25 test: the API returns 400 for thinking=disabled on this model, so just give it room
    except urllib.error.HTTPError as e:
        if e.code != 400:
            raise
        log("narrative: API error %s, retrying once" % e.code)
        resp = _call(False)
    kinds = collections.Counter(b.get("type") for b in resp.get("content", []))
    log("narrative: content blocks %s" % dict(kinds))
    txt = "".join(b.get("text", "") for b in resp.get("content", []) if b.get("type") == "text")
    return txt, resp.get("stop_reason"), (resp.get("usage") or {}).get("output_tokens")


def narrative(since, until, st, agg, rows, tx_stats, partial_note, d_=None):
    import vp_ai
    flagged = {}
    for s in STORES + ["PRE"]:
        fr = [r for r in rows if r.get("store") == s and (r.get("flags") or r.get("outcome") in ("unresolved_no_help", "unresolved_callback_promised"))]
        fr.sort(key=lambda r: (-len(r.get("flags") or []), r.get("call", 0)))
        flagged[s] = [{"call": r.get("call"), "time": r.get("time"), "staff": r.get("staff_name"), "flags": r.get("flags"),
                       "summary": (r.get("summary") or "")[:300], "quote": (r.get("quote") or "")[:200]} for r in fr[:45]]
    for s_ in flagged.values():  # the model copies these verbatim — strip double quotes so its JSON stays valid (restart 2026-10-20)
        for f_ in s_:
            f_["summary"] = (f_["summary"] or "").replace('"', "'"); f_["quote"] = (f_["quote"] or "").replace('"', "'")
    facts = {"week": "%s – %s" % (since.strftime("%b %d"), until.strftime("%b %d, %Y")), "phone_stats": st, "graded": agg, "texts": tx_stats, "flagged_calls": flagged}
    system = ("You write the weekly Phone & Text Review for the owner of Valley Pawn (5 stores). Audience: the owner only. Plain language, "
              "no jargon, no hedging, name staff members as the data names them. Use ONLY the facts given (machine transcripts, no audio); "
              "quotes must be copied from the 'quote' fields verbatim. JSON RULES: valid JSON only, no markdown fence; never put a double quote character inside a string value — use single quotes for quoted speech. Every store section gets 3-6 bullets: the biggest problems first, "
              "one 'Praise:' bullet last when the data supports it. Return ONLY JSON: {\"cross_store\": [{\"head\": str, \"body\": str}] (3-5 items), "
              "\"stores\": {\"CUL\": [{\"head\": str, \"body\": str}], \"HAR\": [...], \"WAY\": [...], \"LEX\": [...], \"ROA\": [...]}, "
              "\"texts\": [{\"head\": str, \"body\": str}] (2-4 items), \"top3\": [str, str, str] (the three things the owner should act on this week, one line each)}. "
              "Keep every body under 70 words; the whole answer must stay under 2,500 words."
              "\nHOW THE PHONE AND TEXT NUMBERS ARE COUNTED (verified 2026-12-22 — people are managed on these, state them exactly): in phone_stats, miss_open is every call LOGGED as missed; "
              "miss_quick = the caller hung up quickly (NOT a store miss, never blame a store for these); miss_overflow = sent to overflow within seconds (cause unknown, not charged to the store); "
              "miss_rang = rang out, the ONLY store-side miss; rang_busy = rang-out calls that came in while the store was already on another call; missed_callers = store-side missed callers, each counted once; "
              "reach_same_day / reach_later / reach_never = whether that caller was called back, got through later, was texted by staff or came into the store afterwards; cb = callers the store called back. "
              "In texts, unanswered_threads is the count of threads where the customer asked for something and nobody answered, and 'unanswered' lists each one — use only those; old_rule_flagged is a retired count, never mention it. "
              "Call numbers are store-level and do not identify a person. Never say a store 'never calls back' unless cb is 0 AND reach_never is above 0."
              "\nCURRENT POLICY (2026-10-25) — describe a violation only against these rules; never state a rule that is not here (there is no 'no holds since Oct 1' rule):\n" + POLICY)
    for attempt in range(3):
        try:
            raw, stop, otok = _ask_meta("Write this week's review from these facts.%s\n\n%s" % ((" NOTE: " + partial_note) if partial_note else "", json.dumps(facts, default=str)[:180000]),
                                        system, 40000)
            log("narrative: stop_reason=%s output_tokens=%s chars=%d" % (stop, otok, len(raw)))
            if stop == "max_tokens":
                raise ValueError("narrative cut off at max_tokens")
            m = re.search(r"(\{.*\})", raw, re.S)
            body = m.group(1) if m else raw
            try:
                return json.loads(body, strict=False)
            except Exception:
                try:
                    return json.loads(_repair_json(body), strict=False)  # stray double quotes inside prose (restart 2026-10-20)
                except Exception:
                    open(os.path.join(d_, "_raw_fail_narrative_%d.txt" % (attempt + 1)), "w").write(raw)
                    raise
        except Exception as e:
            log("narrative attempt %d failed: %s" % (attempt + 1, str(e)[:160])); time.sleep(10)
    return None


# ---------------------------------------------------------------- 6. render
def pct(a, b):
    return "%d (%d%%)" % (a, round(100.0 * a / b)) if b else str(a)


def html_doc(since, until, st, agg, tx, nar, n_rows, partial_note, edition_note=""):
    def esc(x):
        return (str(x) if x is not None else "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    row = lambda label, vals: "<tr><td class='l'>%s</td>%s</tr>" % (label, "".join("<td>%s</td>" % esc(v) for v in vals))   # labels are ours (may hold a span); values are escaped
    g = lambda s, k: st[s].get(k) or 0
    dash = lambda s, k, base: g(s, k) if g(s, base) else "–"     # no rang-out misses / no missed callers -> nothing to rate
    sub = lambda label: "<span class='in'>– %s</span>" % label
    T = [row("Calls in while open", [g(s, "in_open") for s in STORES]),
         row("Logged as missed", [g(s, "miss_open") for s in STORES]),
         row(sub("caller hung up quickly (not a store miss)"), [g(s, "miss_quick") for s in STORES]),
         row(sub("sent to overflow within seconds"), [g(s, "miss_overflow") for s in STORES]),
         row(sub("rang out (the store-side miss)"), [pct(g(s, "miss_rang"), g(s, "in_open")) for s in STORES]),
         row("Rang out while the store was on another call", [dash(s, "rang_busy", "miss_rang") for s in STORES]),
         row("Store-side missed callers (each counted once)", [g(s, "missed_callers") for s in STORES]),
         row(sub("reached same day"), [dash(s, "reach_same_day", "missed_callers") for s in STORES]),
         row(sub("reached later"), [dash(s, "reach_later", "missed_callers") for s in STORES]),
         row(sub("never reached"), [dash(s, "reach_never", "missed_callers") for s in STORES]),
         row("Store called the missed caller back (median minutes)", ["%s (%s)" % (g(s, "cb"), st[s].get("median_cb_min") if st[s].get("median_cb_min") is not None else "–") if g(s, "missed_callers") else "–" for s in STORES]),
         row("Calls that ended at the phone menu (hung up / got hours or app link)", ["%d / %d" % (g(s, "menu_hangup"), g(s, "menu_served")) for s in STORES]),
         row("Past-due loans handled against policy", [agg[s]["holds_past_due"] for s in STORES]),
         row("Account/firearm details given w/o a real ID check", [agg[s]["unverified"] for s in STORES]),
         row("Sell/pawn calls with qualifying questions", ["%d of %d" % (agg[s]["qualifying"], agg[s]["sell_calls"]) for s in STORES]),
         row("Callbacks promised / customers not helped", ["%d / %d" % (agg[s]["callback_promised"], agg[s]["no_help"]) for s in STORES]),
         row("Average service rating (1-5)", [agg[s]["rating"] if agg[s]["rating"] is not None else "–" for s in STORES])]
    if tx:
        T += [row("Text conversations / customer msgs", ["%d / %d" % (tx[s]["conversations"], tx[s]["customer_msgs"]) if s in tx and not tx[s].get("error") else "–" for s in STORES]),
              row("Text threads truly unanswered", [tx[s]["unanswered_threads"] if s in tx and not tx[s].get("error") else "–" for s in STORES]),
              row("Automated texts (AI + missed-call) / STOPs", ["%d / %d" % (tx[s]["automated"], tx[s]["stops"]) if s in tx and not tx[s].get("error") else "–" for s in STORES])]
    def bullets(items):
        return "".join("<li><b>%s</b> %s</li>" % (esc(i.get("head", "")), esc(i.get("body", ""))) for i in (items or []))
    nar = nar or {}
    sections = "".join("<h2>%s</h2><ul>%s</ul>" % (NAMES[s].upper(), bullets((nar.get("stores") or {}).get(s))) for s in STORES)
    worst = ", ".join("%s %s %d of %d" % (w["store"], w["day"], w["missed"], w["in"]) for w in st.get("_worst_days", [])[:4]) or "none"
    never_rows = [r for r in st.get("_missed_callers", []) if r.get("status") == "never"]
    never_html = ("<table><tr><th>Store</th><th>Caller</th><th>Last missed call</th><th>Missed calls this week</th></tr>%s</table>" % "".join(
        "<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (esc(NAMES[r["store"]]), esc(r["caller"]), esc(r["last_miss"]), esc(r["misses"])) for r in never_rows)
        ) if never_rows else "<div>None. Every store-side missed caller was called back, got through later, was texted by staff, or came in.</div>"
    un_rows = [r for s in STORES for r in ((tx or {}).get(s) or {}).get("unanswered", [])]
    un_html = ("<table><tr><th>Store</th><th>When</th><th>Customer</th><th>Their last message</th><th>What happened</th></tr>%s</table>" % "".join(
        "<tr><td>%s</td><td>%s</td><td>%s (%s)</td><td>%s</td><td>%s</td></tr>" % (
            esc(NAMES[r["store"]]), esc(r["time"]), esc(r["customer"]), esc(r["channel"]), esc(r["message"]),
            esc(("Closed by %s %s with no reply" % (r["closed_by"], r["closed_at"])) if r.get("closed_by") else "Still open, no reply")) for r in un_rows)
        ) if un_rows else ("<div>None.</div>" if tx else "<div>Text threads were not read this week.</div>")
    tx_err = "; ".join("%s: %s" % (NAMES[s], tx[s]["error"]) for s in STORES if tx and s in tx and tx[s].get("error"))
    return """<html><head><meta charset='utf-8'><style>
body{font-family:Calibri,Helvetica,Arial,sans-serif;font-size:10pt;color:#222;margin:0.55in 0.7in}
h1{color:#2D1A5E;font-size:18pt;margin:0} .brand{color:#0099DD;font-weight:bold;font-size:9pt} .sub{color:#595959;font-size:9.5pt;margin-bottom:6pt}
h2{color:#0099DD;font-size:11.5pt;margin:10pt 0 3pt} table{border-collapse:collapse;width:100%%;margin:4pt 0} td,th{border:1px solid #999;padding:2pt 4pt;font-size:9pt}
th{background:#2D1A5E;color:#fff} td.l{width:36%%} .in{padding-left:12pt;color:#444} ul{margin:2pt 0 2pt 14pt;padding:0} li{margin:0 0 3pt 0} b{color:#2D1A5E} .foot{color:#595959;font-size:8pt;margin-top:8pt}
.top{background:#F2F0F8;border-left:4px solid #2D1A5E;padding:6pt 8pt;margin:6pt 0}
</style></head><body>
<div class='brand'>VALLEY PAWN</div><h1>Phone &amp; Text Review — by Store</h1>
<div class='sub'>%s – %s &nbsp;·&nbsp; %d recorded calls read, all 5 stores &nbsp;·&nbsp; For Joshua only%s</div>%s
<div class='top'><b>Three things to act on this week</b><ol>%s</ol></div>
<h2>THE NUMBERS</h2><table><tr><th></th>%s</tr>%s</table>
<div class='foot'>How these are counted (rules verified 12/22/2026): a call logged as missed is split three ways. Caller hung up quickly = the caller hung up within about 20 seconds of ringing (total call 31 s or less). Sent to overflow within seconds = the call left the store's phones in under about 20 seconds (total 35 s or less). Rang out = everything else, and it is the only line that is a store-side miss. Each missed caller is counted once; quick hang-ups are left out. Reached = the store called them, or they got through on a later call, or a staff member texted them after the miss, or they came into the store afterwards (a recorded visit). A text thread is unanswered only when the customer's last message asked for something and no staff text, staff call, recorded visit or complete automated answer followed. Ring times: %s. Worst days for rang-out calls: %s. Store hours come from fleet/missed_call_text_config.json. Call numbers are store-level; they do not identify a person.</div>
<h2>MISSED CALLERS NEVER REACHED</h2>%s
<h2>TEXT THREADS LEFT UNANSWERED</h2>%s%s
<div class='foot'>Check each thread in Chekkit before speaking to anyone. Not in the data: walk-in traffic at the time, calls from personal cell phones, who was on shift.</div>
<h2>WHAT CUTS ACROSS EVERY STORE</h2><ul>%s</ul>
%s
<h2>TEXTS (Chekkit)</h2><ul>%s</ul>
<div class='foot'>Quotes come from machine transcripts. Play the audio in Zoom (Phone → Recordings) before acting. Every call's row is in review_native.json in the week folder.</div>
</body></html>""" % (since.strftime("%b %d"), until.strftime("%b %d, %Y"), n_rows, (" · " + esc(partial_note)) if partial_note else "",
                     ("<div class='top'><b>CORRECTED EDITION.</b> %s</div>" % esc(edition_note)) if edition_note else "",
                     "".join("<li>%s</li>" % esc(t) for t in (nar.get("top3") or [])), "".join("<th>%s</th>" % NAMES[s] for s in STORES), "".join(T),
                     esc((st.get("_basis") or {}).get("ring_seconds", "")), esc(worst), never_html, un_html,
                     ("<div class='foot'>Text audit incomplete: %s</div>" % esc(tx_err)) if tx_err else "",
                     bullets(nar.get("cross_store")), sections, bullets(nar.get("texts")))


def to_pdf(html_path, pdf_path):
    try:
        from playwright.sync_api import sync_playwright
    except Exception as e:
        log("pdf: playwright missing (%s)" % e); return False
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(channel="chrome", headless=True)
            pg = b.new_page()
            pg.goto("file://" + html_path)
            pg.pdf(path=pdf_path, format="Letter", print_background=True, margin={"top": "0.3in", "bottom": "0.3in", "left": "0.3in", "right": "0.3in"})
            b.close()
        return os.path.getsize(pdf_path) > 1000
    except Exception as e:
        log("pdf: failed %s: %s" % (type(e).__name__, str(e)[:160])); return False


def drive_copy(pdf_path):
    cloud = os.path.expanduser("~/Library/CloudStorage")
    for root in glob.glob(os.path.join(cloud, "GoogleDrive-*")):
        for base in ("My Drive", "Shared drives"):
            top = os.path.join(root, base)
            if not os.path.isdir(top):
                continue
            for cur, dirs, _f in os.walk(top):
                if cur[len(top):].count(os.sep) >= 4:
                    dirs[:] = []
                if "Call Reviews" in dirs:
                    dst = os.path.join(cur, "Call Reviews", os.path.basename(pdf_path))
                    shutil.copy2(pdf_path, dst); return dst
    # no folder yet: create one under the first My Drive
    for root in glob.glob(os.path.join(cloud, "GoogleDrive-jdavis@fcfpawn.com")) + glob.glob(os.path.join(cloud, "GoogleDrive-*")):
        top = os.path.join(root, "My Drive")
        if os.path.isdir(top):
            os.makedirs(os.path.join(top, "Call Reviews"), exist_ok=True)
            dst = os.path.join(top, "Call Reviews", os.path.basename(pdf_path))
            shutil.copy2(pdf_path, dst); return dst
    return None


def deliver(since, until, nar, pdf, drive_dst, d, partial_note, render):
    lines = ["Phone & Text Review for %s – %s is ready." % (since.strftime("%b %d"), until.strftime("%b %d"))]
    for t in (nar or {}).get("top3", [])[:3]:
        lines.append("• " + str(t))
    if partial_note:
        lines.append("Incomplete: " + partial_note)
    lines.append("PDF: " + (("Google Drive › My Drive › Call Reviews › " + os.path.basename(drive_dst)) if drive_dst else pdf))
    txt = "\n".join(lines)
    stamp = dt.datetime.now(ET).strftime("%Y%m%d-%H%M%S")
    tpath = os.path.join(FLEET, "outbox", "%s-joshua-%s.txt" % (TASK, stamp))
    if render:
        print("=== DM (render only)\n" + txt); return
    mark = os.path.join(d, "_delivered.json")   # 2026-12-07: a rerun of an already-delivered week must not DM twice
    if os.path.exists(mark):
        log("deliver: already DM'd for this week (%s) — skipping the DM" % mark); return
    os.makedirs(os.path.join(FLEET, "outbox"), exist_ok=True)
    open(tpath, "w").write(txt)
    json.dump({"ts": stamp, "pdf": os.path.basename(pdf)}, open(mark, "w"))
    json.dump({"channel": JOSHUA, "file": tpath}, open(tpath[:-4] + ".json", "w"))
    with open(os.path.join(OS_DIR, "CHANGELOG.md"), "r+") as f:
        body = f.read(); f.seek(0)
        f.write("## %s (weekly phone & text review, native)\n\n- weekly-phone-text-review: %s–%s graded (%s), DM'd to Joshua%s\n\n%s" % (
            dt.datetime.now(ET).strftime("%Y-%m-%d"), since, until, os.path.basename(pdf), (" — " + partial_note) if partial_note else "", body))



# ---------------------------------------------------------------- current staff only, never a Davis (Joshua 2026-10-21)
_NICK = {"JOEY": "JOSEPH", "JOE": "JOSEPH", "SANDY": "SANDI", "CHAD": "CHADD", "BENJI": "BENJIE", "BENJY": "BENJIE", "BEN": "BENJIE"}


def _staff_ok(first, store):
    """A transcript first name (or nickname) is kept only if it is ONE current, non-Davis roster person in that
    store's department (any department for PRE/unknown). Unknown/ambiguous = dropped (bin/vp_people.py rule)."""
    import vp_people
    t = re.sub(r"[^A-Z]", "", (first or "").upper())
    if not t:
        return False
    t = _NICK.get(t, t)
    dept = NAMES.get(store) if store in STORES else None

    def hits(pool):
        h = []
        for e in pool:
            for f in {e["_first"], e["_pref"]}:
                if t == f or (len(t) >= 3 and (f.startswith(t) or (len(f) >= 4 and t.startswith(f[:4])))):
                    h.append(e); break
        return h
    staff = vp_people.current_staff()
    local = hits([e for e in staff if dept and (e.get("department") or "") == dept])
    if len(local) == 1:
        return vp_people.is_reportable(local[0]["name"])
    every = hits(staff)   # e.g. Preston on a store call: must be ONE person fleet-wide, and not a Davis
    return len(every) == 1 and vp_people.is_reportable(every[0]["name"])


def _people_scrub(rows):
    """Drop non-current / Davis staff names from graded rows before anything is aggregated or written: the
    staff_name goes blank and that name is replaced by 'a staff member' in summary/quote. Call counts stay."""
    import vp_people
    dropped = []
    out = []
    fam = sorted({f for e in vp_people.current_staff() if vp_people.is_davis(e["name"]) for f in (e["_first"], e["_pref"])})
    davis_rx = re.compile(r"(?i)\b(?:%s)\s+davis\b" % "|".join(map(re.escape, fam))) if fam else None
    for r in rows:
        r = dict(r)
        for k in ("summary", "quote"):   # Davis FAMILY names only (roster) — a customer named Davis stays
            if r.get(k) and davis_rx and davis_rx.search(r[k]):
                r[k] = davis_rx.sub("a team member", r[k])
        n = (r.get("staff_name") or "").strip()
        if n and not _staff_ok(n, r.get("store")):
            dropped.append((n, "not current staff / Davis / unmatched (%s)" % r.get("store")))
            r["staff_name"] = ""
            for k in ("summary", "quote"):
                if r.get(k):
                    r[k] = re.sub(r"\b%s\b" % re.escape(n), "a staff member", r[k])
        out.append(r)
    vp_people._log("weekly-phone-text-review", dropped)
    return out

# ---------------------------------------------------------------- acceptance check (2026-12-22)
VERIFIED_2026_12_14 = {"miss_open": [12, 15, 6, 7, 5], "miss_quick": [6, 4, 2, 0, 5], "miss_overflow": [2, 0, 3, 0, 0], "miss_rang": [4, 11, 1, 7, 0],
                       "rang_busy": [0, 7, 0, 0, 0], "missed_callers": [6, 9, 4, 4, 0], "reach_same_day": [2, 8, 4, 2, 0], "reach_later": [1, 1, 0, 1, 0],
                       "reach_never": [3, 0, 0, 1, 0], "texts_unanswered": [0, 1, 2, 0, 0]}


def check(since, until, d):
    """Read-only: the counts for a week from the files on disk. Writes nothing (thread verdicts already cached are reused;
    a thread never judged before is judged and cached). Exit 1 when the verified Dec 14-20 numbers no longer come out."""
    c = cfg()
    threads = load_threads(d)
    st = stats(d, c, threads)
    tx = texts(since, until, d, c, threads) if threads else {}
    got = {k: [st[s].get(k) or 0 for s in STORES] for k in VERIFIED_2026_12_14 if k != "texts_unanswered"}
    got["texts_unanswered"] = [(tx.get(s) or {}).get("unanswered_threads", "?") for s in STORES]
    print("%-18s %s" % ("", "  ".join(STORES)))
    bad = 0
    for k, v in got.items():
        exp = VERIFIED_2026_12_14[k] if since.isoformat() == "2026-12-14" else None
        flag = "" if exp is None else ("  ok" if v == exp else "  MISMATCH, verified %s" % exp)
        bad += bool(exp is not None and v != exp)
        print("%-18s %s%s" % (k, "  ".join("%3s" % x for x in v), flag))
    for s in STORES:
        for r in (tx.get(s) or {}).get("unanswered", []):
            print("unanswered: %s %s %s closed by %s" % (s, r["time"], r["customer"], r.get("closed_by") or "nobody"))
    print("CHECK %s" % ("FAILED" if bad else "ok"))
    return 1 if bad else 0


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since"); ap.add_argument("--until"); ap.add_argument("--render", action="store_true")
    ap.add_argument("--week-dir", help="grade into this folder instead of Call Analysis/week_<since> (re-grades: copy the inputs there first, old grades stay untouched)")
    ap.add_argument("--max-calls", type=int); ap.add_argument("--no-pull", action="store_true"); ap.add_argument("--no-texts", action="store_true")
    ap.add_argument("--check", action="store_true", help="count calls and texts from what is on disk, print the table, write nothing. For 2026-12-14..20 it also compares with the verified numbers and exits 1 on any difference")
    ap.add_argument("--corrected", metavar="NOTE", help="re-issue an already delivered week as a CORRECTED EDITION: the earlier report files are kept in week/superseded_<today>/, NOTE is printed under the title, the Drive copy is replaced, no DM is sent")
    ap.add_argument("--save-paths", action="store_true", help="backfill week/call_paths.json from Zoom (read-only) and exit")
    ap.add_argument("--save-threads", action="store_true", help="backfill week/text_threads.json from Chekkit (read-only) and exit")
    a = ap.parse_args()
    if a.since and a.until:
        since, until = dt.date.fromisoformat(a.since), dt.date.fromisoformat(a.until)
    else:
        since, until = last_week()
    d = a.week_dir or os.path.join(CA, "week_%s" % since.isoformat()); os.makedirs(d, exist_ok=True)
    log("week %s..%s -> %s" % (since, until, d))
    if a.check:
        return check(since, until, d)
    if a.save_paths or a.save_threads:
        if a.save_paths:
            save_paths(d)
        if a.save_threads:
            save_threads(since, until, d)
        return 0
    notes = []
    ok = pull(since.isoformat(), until.isoformat(), d, not a.no_pull)
    if not ok:
        notes.append("Zoom pull/transcription did not finish — numbers below use what was on disk")
    if not os.path.exists(os.path.join(d, "recordings_index.json")):
        ledger("The weekly phone review could not read the week's call list from Zoom, so nothing was produced.")
        print("no recordings index"); return 2
    idx = calls_index(d)
    tx, missing = transcripts(idx)
    log("calls %d, transcripts missing %d" % (len(idx), len(missing)))
    if idx and len(missing) > 0.1 * len(idx):
        notes.append("%d of %d calls have no transcript" % (len(missing), len(idx)))
    rows, failed = grade(idx, tx, d, a.max_calls)
    if failed:
        rows2, failed = grade(idx, tx, d, a.max_calls)   # one retry pass: cached calls are skipped, only the misses re-run
        rows = rows2 or rows
    if failed and failed > 0.02 * max(len(idx), 1):      # Rule 18 only when it changes the picture (>2% of calls)
        notes.append("%d calls could not be graded" % failed)
    if a.max_calls:
        notes.append("smoke test: only the first %d calls graded" % a.max_calls)
    c = cfg()
    if not a.no_pull:
        try:
            save_paths(d)       # Zoom's per-leg call path for every call of the week -> exact ring seconds (2026-12-22)
        except Exception as e:
            log("paths: not saved (%s: %s) — ring seconds will be derived from total length" % (type(e).__name__, str(e)[:120]))
    threads = None
    if not a.no_texts:
        # fresh Chekkit read on a normal run; with --no-pull the saved week/text_threads.json is used when present
        threads = get_threads(since, until, d, fetch=not (a.no_pull and os.path.exists(os.path.join(d, THREADS_FILE))))
        if threads is None:
            notes.append("text threads could not be read — text figures and staff-text follow-ups are missing")
    st = stats(d, c, threads)
    if a.corrected:
        for n_ in ("stats_native.json", "texts_native.json"):
            if os.path.exists(os.path.join(d, n_)) and not os.path.exists(os.path.join(d, n_ + ".prev")):
                shutil.copy2(os.path.join(d, n_), os.path.join(d, n_ + ".prev"))
    json.dump(st, open(os.path.join(d, "stats_native.json"), "w"), indent=1, default=str)
    try:
        rows = _people_scrub(rows)
    except Exception as e:   # vp_people.RosterHold -> no DM (Rule 18), one ledger row
        if type(e).__name__ != "RosterHold":
            raise
        ledger("The weekly phone review was not sent: %s." % e)
        print("roster hold: %s" % e); return 2
    agg = aggregate(rows)
    txs = {} if (a.no_texts or not threads) else texts(since, until, d, c, threads)
    json.dump(txs, open(os.path.join(d, "texts_native.json"), "w"), indent=1)
    for s_ in STORES:
        if txs and txs.get(s_, {}).get("error"):
            notes.append("%s text audit: %s" % (NAMES[s_], txs[s_]["error"]))
    partial = "; ".join(notes)
    nar = narrative(since, until, st, agg, rows, txs, partial, d)
    if nar is None:
        notes.append("narrative could not be written (numbers table only)"); partial = "; ".join(notes)
    tag = "%s_%s" % (since.strftime("%b%d"), until.strftime("%b%d"))
    html_path = os.path.join(d, "Phone_Text_Review_By_Store_%s.html" % tag)
    pdf_path = os.path.join(d, "Phone_Text_Review_By_Store_%s.pdf" % tag)
    if a.corrected:   # keep the edition that was already delivered, once (a second corrected run never overwrites that copy)
        keep = os.path.join(d, "superseded_%s" % dt.datetime.now(ET).strftime("%Y%m%d"))
        if not os.path.isdir(keep):
            os.makedirs(keep)
            for f_ in (html_path, pdf_path, os.path.join(d, "stats_native.json.prev"), os.path.join(d, "texts_native.json.prev")):
                if os.path.exists(f_):
                    shutil.copy2(f_, os.path.join(keep, os.path.basename(f_).replace(".prev", "")))
    open(html_path, "w").write(html_doc(since, until, st, agg, txs, nar, len(rows), partial, a.corrected or ""))
    have_pdf = to_pdf(html_path, pdf_path)
    out = pdf_path if have_pdf else html_path
    drive_dst = None
    if have_pdf and not a.render:
        try:
            drive_dst = drive_copy(pdf_path)
        except Exception as e:
            log("drive copy failed: %s" % e)
    json.dump({"since": since.isoformat(), "until": until.isoformat(), "calls": len(idx), "graded": len(rows), "failed": failed, "pdf": out,
               "drive": drive_dst, "notes": notes, "finished": dt.datetime.now(ET).isoformat(timespec="seconds")},
              open(os.path.join(d, "review_status.json"), "w"), indent=1)
    if a.corrected and not a.render:
        json.dump({"at": dt.datetime.now(ET).isoformat(timespec="seconds"), "note": a.corrected, "pdf": os.path.basename(out), "drive": drive_dst},
                  open(os.path.join(d, "_corrected.json"), "w"), indent=1)
        with open(os.path.join(OS_DIR, "CHANGELOG.md"), "r+") as f:
            body = f.read(); f.seek(0)
            f.write("## %s (weekly phone & text review, corrected edition) [Fleet MGMT Agent]\n\n- weekly-phone-text-review: %s–%s re-issued as a corrected edition (%s); Drive copy replaced, earlier files kept in the week folder under superseded_*. No DM.\n\n%s" % (
                dt.datetime.now(ET).strftime("%Y-%m-%d"), since, until, os.path.basename(out), body))
        log("done (corrected edition, no DM): %s" % out)
        return 0
    deliver(since, until, nar, out, drive_dst, d, partial, a.render)
    log("done: %s" % out)
    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
