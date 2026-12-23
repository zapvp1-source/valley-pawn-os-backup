#!/usr/bin/env python3
"""vortex_waiting.py — the Vortex "Customers waiting" panel (built 2026-12-22, approved by Joshua 12/22:
Life OS/SETTLED.md three 12/22 lines; FLEET_INTAKE rows 12/22 13:45, 13:50, 13:55, 14:00).

ONE list per store of every customer waiting on that store, on every channel, oldest first:
  missed calls not called back · Chekkit texts, web chat, Facebook / Instagram (by channel) · reviews owed ·
  eBay buyer messages · eBay offers · eBay orders to ship · eBay returns and cases · customer emails to the store inbox.
Pushed to Vortex as part "waiting" (/api/ingest). Stores answer from Vortex; this module carries out the replies
that go out by text (Chekkit POST /v1/messages) and by email from the store inbox (Apple Mail on this Mac). eBay replies/offers keep going through bin/vortex_ebay.py.

HOW IT RUNS (no new launchd agent): bin/vortex_live.py (every 60 s, 8 AM-9 PM) calls run():
  every run    replies typed in Vortex (entries kind=wreply, status=queued) are sent and logged
  every 5 min  the list is rebuilt in a separate process (--build) so Ask Goldilocks never waits on it

RULES (Joshua 12/22: people are managed on this data; it must be right)
  * Conversations are counted (buyer + item / one customer thread), never single messages.
  * Waiting = the customer's last message asks for something and no store reply, call or correct automatic answer
    followed. Not waiting: thanks, ok, remarks, STOP, system notices, a buyer who then bought or sent a proper offer.
    Texts use the SAME functions as the 12/22 text-count fix in bin/call_week_grade.py (imported, not copied).
  * Deadline: answered the same open day, never past 24 hours; returns, cases and offers the day they arrive.
  * Every line counted is listed with who, what, when. Every conversation NOT counted is kept with the reason
    (fleet/state/vortex/waiting/excluded.json and the leadership view) so it can be checked.
  * Nothing customer-facing goes out except replies a store typed, and the two approved offer replies.

OFFERS TYPED AS MESSAGES (Joshua approved the wording 12/22; never turns Best Offer on — eBay hard rule 2):
  listing takes offers  -> OFFER_ON     offers off, and every video game / console / accessory -> OFFER_OFF
  once per buyer per item; live at the stores in config auto_offer.live_stores (Lexington first); every other store
  is a dry run (logged, nothing sent) until 3 clean days have passed, then all stores.
ITEM QUESTIONS: a reply is DRAFTED from the listing for the store to send or edit. Never sent automatically
  (11/19 test: 7 auto-answers, 7 wrong). If the listing cannot answer it, a manager task is created.
RETURNS / CASES: each new one becomes a same-day task for the store manager, Preston copied in Vortex.

Files (all under fleet/state/vortex/waiting/): last.json (what was pushed) · excluded.json · state.json ·
  cache.json · actions.jsonl (every send) · ebay_conv_log.json (weekly audit feed) · build.log
CLI:  --build [--force] [--dry]   rebuild and push (dry = print, push nothing, send nothing)
      --act                       send queued replies now
      --probe ebay|texts|reviews|mail|returns [STORE]   read-only look at what a source returns
      --week YYYY-MM-DD           weekly audit rows (eBay) for the week starting that Monday
      --test-text STORE PHONE "message"   one test text through the same send path (logged)
      --test-email STORE ADDRESS "subject" "message"   one test email from the store inbox (logged)
Failures: one line in build.log; a source that fails keeps its last good list. Never Slack.
"""
import datetime as dt, hashlib, html, json, os, re, sqlite3, subprocess, sys, time, glob
import urllib.error, urllib.request
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ET = ZoneInfo("America/New_York")
UTC = dt.timezone.utc
OS_DIR = os.path.dirname(HERE)
VSTATE = os.path.join(OS_DIR, "fleet/state/vortex")
WDIR = os.path.join(VSTATE, "waiting")
CONFIG = os.path.join(OS_DIR, "fleet/vortex_waiting_config.json")
VORTEX = "https://vortex-wq2.pages.dev"
STORES = [("CUL", "Culpeper"), ("HAR", "Harrisonburg"), ("LEX", "Lexington"), ("ROA", "Roanoke"), ("WAY", "Waynesboro")]
NAMES = dict(STORES)
OFFER_ON = "Thanks for your interest! Please send your offer with the Make Offer button on the listing and we'll answer it right away."
OFFER_OFF = "Thanks for your interest! The price is as listed."
DEFAULTS = {"auto_offer": {"live_stores": ["LEX"], "started": "2026-12-22", "expand_after_clean_days": 3, "max_age_hours": 24},
            "text_window_days": 7, "email_window_days": 7, "review_window_days": 90, "ebay_window_days": 14,
            "email_skip_senders": [], "build_minutes": 5,
            "email_send": False}   # reply-by-email from the store inbox: stays off (the line opens the inbox instead) until a test email is proven to leave Apple Mail
STORE_MAIL = {"culpeper@fcfpawn.com": "CUL", "waynesboro@fcfpawn.com": "WAY", "harrisonburg@fcfpawn.com": "HAR",
              "lexington@fcfpawn.com": "LEX", "roanoke@fcfpawn.com": "ROA"}
PERSONAL_DOMAINS = ("gmail.com", "yahoo.com", "aol.com", "hotmail.com", "outlook.com", "icloud.com", "me.com", "mac.com",
                    "comcast.net", "verizon.net", "live.com", "msn.com", "att.net", "ymail.com", "protonmail.com")
THANKS_RE = re.compile(r"^(ok(ay)?|k|thanks?( you)?( so much| again)?|thx|ty|great|perfect|super|awesome|got it|will do|sounds good|no problem|appreciate it)[\s,.!:)]*((thanks?|thank you)( so much| again)?)?[\s.!]*$", re.I)
OFFER_RE = re.compile(r"[$£€]\s?\d|\boffer|\boferta|\btake \d|\baccept|\bbest price|\blowest|\bacept|how about \d|\bwould you (take|do)\b|\bi'?ll give|^\s*\d{2,5}(\.\d{2})?\s*\??\s*$", re.I)
VIDEO_GAME_RE = re.compile(r"video games? & consoles|video game|consoles?\b|nintendo|playstation|\bps[1-5]\b|xbox|sega|game ?boy|gamecube|\bwii\b|\bswitch\b.*(console|game)|atari", re.I)
os.makedirs(WDIR, exist_ok=True)


# ───────────────────────────────────────────────────────── small helpers
def now_et():
    return dt.datetime.now(ET)


def now_utc():
    return dt.datetime.now(UTC)


def blog(*a):
    line = now_et().strftime("%Y-%m-%d %H:%M:%S ") + " ".join(str(x) for x in a)
    try:
        p = os.path.join(WDIR, "build.log")
        if os.path.exists(p) and os.path.getsize(p) > 1500000:
            os.replace(p, p + ".1")
        with open(p, "a") as f:
            f.write(line + "\n")
    except OSError:
        pass
    print(line, flush=True)


def jload(p, d):
    try:
        with open(p) as f:
            return json.load(f)
    except Exception:
        return d


def jsave(p, o):
    tmp = p + ".tmp"
    with open(tmp, "w") as f:
        json.dump(o, f, separators=(",", ":"), default=str)
    os.replace(tmp, p)


def cfg():
    c = json.loads(json.dumps(DEFAULTS))
    u = jload(CONFIG, None)
    if u is None:
        try:
            with open(CONFIG, "w") as f:
                json.dump(dict(DEFAULTS, _about="Settings for bin/vortex_waiting.py (Vortex Customers waiting panel, 2026-12-22). auto_offer.live_stores = stores where the two approved eBay offer replies really send; every other store is a dry run until expand_after_clean_days clean days have passed since 'started'."), f, indent=1)
        except OSError:
            pass
        return c
    for k, v in u.items():
        if isinstance(v, dict) and isinstance(c.get(k), dict):
            c[k].update(v)
        else:
            c[k] = v
    return c


def secret():
    return subprocess.run(["security", "find-generic-password", "-s", "vp-vortex-ingest", "-w"], capture_output=True, text=True).stdout.strip()


def vx(method, path, body=None, sec=None):
    args = ["/usr/bin/curl", "-sS", "--fail-with-body", "-m", "120", "-X", method, "-K", "-", VORTEX + path]
    if body is not None:
        tmp = os.path.join(WDIR, ".body.%d.json" % os.getpid())
        with open(tmp, "w") as f:
            json.dump(body, f, separators=(",", ":"), default=str)
        args[7:7] = ["--data-binary", "@" + tmp]
    r = subprocess.run(args, input='header = "Authorization: Bearer %s"\nheader = "content-type: application/json"\n' % sec, capture_output=True, text=True)
    if body is not None:
        try:
            os.remove(tmp)
        except OSError:
            pass
    if r.returncode != 0:
        raise RuntimeError("vortex %s %s: %s %s" % (method, path, r.stderr.strip()[:160], r.stdout.strip()[:160]))
    return json.loads(r.stdout or "{}")


def pts(s):
    try:
        return dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except Exception:
        return None


def p10(n):
    d = "".join(c for c in str(n or "") if c.isdigit())
    if len(d) == 11 and d.startswith("1"):
        d = d[1:]
    return d if len(d) == 10 else None


def fmt_phone(n):
    d = p10(n)
    return "(%s) %s-%s" % (d[:3], d[3:6], d[6:]) if d else str(n or "")


# ───────────────────────────────────────────────────────── store hours and the deadline rule
def hours(code, day):
    try:
        import chekkit_unanswered as cu
        return cu.hours(code, day)
    except Exception:
        wd = day.weekday()
        if wd == 6 or (wd == 2 and code in ("HAR", "LEX")):
            return None
        return (dt.time(10), dt.time(18))


def deadline(code, t):
    """Answered the same open day, never past 24 hours. A message that arrives in the last 30 minutes before
    close, after close or on a closed day is due by close of the next open day — capped at 24 hours."""
    t = t.astimezone(ET)
    cap = t + dt.timedelta(hours=24)
    day = t.date()
    for i in range(0, 5):
        d = day + dt.timedelta(days=i)
        h = hours(code, d)
        if not h:
            continue
        close = dt.datetime.combine(d, h[1], ET)
        if i == 0 and t > close - dt.timedelta(minutes=30):
            continue
        return min(close, cap)
    return cap


def item(code, kind, key, who, what, since, **kw):
    since = since or now_utc()
    dl = kw.pop("deadline", None) or deadline(code, since)
    o = {"id": "%s:%s:%s" % (kind, code, key), "ch": kind, "who": (who or "")[:80], "what": (what or "")[:400],
         "since": since.astimezone(ET).isoformat(timespec="seconds"), "deadline": dl.astimezone(ET).isoformat(timespec="seconds"),
         "over": now_utc() > dl}
    o.update({k: v for k, v in kw.items() if v not in (None, "", [])})
    return o


# ───────────────────────────────────────────────────────── AI (cached) with deterministic fallbacks
def ai_json(prompt, system, max_tokens=1500):
    import vp_ai
    return vp_ai.ask_json(prompt, system=system, max_tokens=max_tokens)


EBAY_JUDGE = """You sort eBay buyer messages for Valley Pawn (five pawn stores selling on eBay). People are managed on the result, so be exact and literal.
For each conversation you get the item title and the buyer's unanswered messages in order (the LAST line is the newest). Decide whether the store still owes this buyer an answer.
needs_reply true ONLY when the buyer's last message (read with the lines just before it) asks for something not yet answered: a question about the item, a price or offer, shipping, an order, a return, a request to do something.
needs_reply false for: thanks, ok, an acknowledgement, a sign-off, a remark or complaint that asks nothing, a message saying never mind / no longer interested, or text that is plainly an eBay system notice.
kind: "offer" (the buyer proposes a price, or asks for a lower or best price) | "item_question" (about the item itself: condition, what is included, specs, photos, availability) | "order" (about something already bought: shipping, tracking, cancel, a problem, a return) | "other".
only_offer true when the unanswered messages are nothing but a price offer or a request for a better price, with no other question in them.
lang: "en", "es" or "other" (the language the buyer wrote in).
Return ONLY a JSON list, one object per conversation in the order given: {"id": "<id>", "needs_reply": true/false, "kind": "...", "only_offer": true/false, "lang": "..", "why": "<8 words or fewer>"}.
Valid JSON only, no markdown fence."""

DRAFT_SYSTEM = """You draft a reply for a Valley Pawn store employee to send to an eBay buyer. The employee will read it, edit it and send it; it is never sent automatically.
Use ONLY the facts in the listing below. Never guess, never add a fact that is not in the listing, never promise anything (a price, a discount, a ship date, a test, extra photos).
If the listing answers the buyer's question, write a short, friendly answer (1-3 sentences) in the same language the buyer wrote in (Spanish gets Spanish), ending with "Thank you!" (or "¡Gracias!").
If the listing does NOT contain the answer (the buyer asks for something that has to be checked on the item itself, a photo, a test, a measurement, a shipping exception, a price decision), set can_answer false and say in 'need', in 20 words or fewer, exactly what someone has to look at or decide.
Never agree to or discuss a price offer; never mention Best Offer.
Return ONLY JSON: {"can_answer": true/false, "reply": "<the draft, or empty>", "need": "<what has to be checked, or empty>"}"""


def ebay_classify(convs, cache):
    """convs: [{'mid','title','lines':[str]}] -> {mid: {...}}; cached per newest message id."""
    out, todo = {}, []
    for c in convs:
        hit = cache.get("ej:" + c["mid"])
        if hit:
            out[c["mid"]] = hit
        elif THANKS_RE.match((c["lines"][-1] or "").strip()):
            out[c["mid"]] = cache["ej:" + c["mid"]] = {"needs_reply": False, "kind": "other", "only_offer": False, "lang": "en", "why": "thanks / ok", "by": "rule"}
        else:
            todo.append(c)
    for i in range(0, len(todo), 12):
        batch = todo[i:i + 12]
        prompt = "\n\n".join("=== CONVERSATION id %s\nItem: %s\n%s" % (c["mid"], c["title"] or "(no item)", "\n".join("BUYER: " + (l or "")[:700] for l in c["lines"][-5:])) for c in batch)
        got = None
        try:
            got = ai_json("Sort these %d conversations.\n\n%s" % (len(batch), prompt), EBAY_JUDGE, 2500)
        except Exception as e:
            blog("ebay judge failed:", type(e).__name__, str(e)[:120])
        by = {str(g.get("id")): g for g in (got if isinstance(got, list) else [got] if isinstance(got, dict) else []) if isinstance(g, dict)}
        for c in batch:
            g = by.get(str(c["mid"]))
            if g and isinstance(g.get("needs_reply"), bool):
                row = {"needs_reply": g["needs_reply"], "kind": str(g.get("kind") or "other"), "only_offer": bool(g.get("only_offer")),
                       "lang": str(g.get("lang") or "en"), "why": str(g.get("why") or "")[:80], "by": "ai"}
                out[c["mid"]] = cache["ej:" + c["mid"]] = row
            else:   # unsure = count it (and do not cache, so it is judged again next run)
                txt = " ".join(c["lines"])
                out[c["mid"]] = {"needs_reply": True, "kind": "offer" if OFFER_RE.search(txt) else "other", "only_offer": False, "lang": "en", "why": "could not be judged, counted so it gets checked", "by": "fallback"}
    return out


# ───────────────────────────────────────────────────────── eBay
def ebay_load():
    import vortex_ebay as ve
    ve.TOKS, ve.KEYS = ve.load_tokens()
    return ve


def ebay_headers(ve, tok, days, folder=None):
    n = now_utc()
    heads, page, pages = [], 1, 1
    while page <= min(pages, 5):
        r = ve.call(tok, "GetMyMessages", "%s<StartTime>%s</StartTime><EndTime>%s</EndTime><DetailLevel>ReturnHeaders</DetailLevel>"
                    "<Pagination><EntriesPerPage>200</EntriesPerPage><PageNumber>%d</PageNumber></Pagination>"
                    % (("<FolderID>%d</FolderID>" % folder) if folder is not None else "", ve.iso(n - dt.timedelta(days=days)), ve.iso(n), page))
        if ve.ack(r) not in ("Success", "Warning"):
            raise RuntimeError("GetMyMessages: %s" % ve.errs(r)[:2])
        for m in r.iter(ve.q("Message")):
            heads.append({"id": ve.T(m, "MessageID"), "sender": ve.T(m, "Sender", "") or "", "to": ve.T(m, "RecipientUserID", "") or ve.T(m, "SendToName", "") or "",
                          "subject": ve.T(m, "Subject", "") or "", "received": ve.T(m, "ReceiveDate"),
                          "replied": (ve.T(m, "Replied", "") or "").lower() == "true", "item_id": ve.T(m, "ItemID"),
                          "item_title": ve.T(m, "ItemTitle"), "folder": ve.T(m, "Folder/FolderID")})
        pages = int(ve.T(r, "PaginationResult/TotalNumberOfPages", "1") or 1)
        page += 1
    return heads


def ebay_bodies(ve, tok, ids):
    out = {}
    for i in range(0, len(ids), 10):
        try:
            r = ve.call(tok, "GetMyMessages", "<DetailLevel>ReturnMessages</DetailLevel><MessageIDs>%s</MessageIDs>"
                        % "".join("<MessageID>%s</MessageID>" % x for x in ids[i:i + 10]), retries=2)
        except Exception as e:
            blog("ebay bodies failed:", str(e)[:100])
            continue
        for mm in r.iter(ve.q("Message")):
            txt = ve.T(mm, "Text", "") or ""
            txt = re.sub(r"(?is)<(script|style).*?</\1>", " ", txt)
            txt = html.unescape(re.sub(r"<[^>]+>", " ", txt))
            txt = re.sub(r"\s+", " ", txt).strip()
            g = re.search(r"New message from:\s*\S+\s*\(\s*[\d,]+\s*\)\s*(.+?)(?:\s*-->|\s+Reply\s|$)", txt, re.I)
            out[ve.T(mm, "MessageID")] = {"text": (g.group(1) if g else txt)[:1200], "ext_id": ve.T(mm, "ExternalMessageID")}
    return out


def ebay_item(ve, tok, item_id, cache):
    k = "it:" + str(item_id)
    hit = cache.get(k)
    if hit and time.time() - hit.get("at", 0) < 12 * 3600:
        return hit
    r = ve.call(tok, "GetItem", "<ItemID>%s</ItemID><DetailLevel>ReturnAll</DetailLevel><IncludeItemSpecifics>true</IncludeItemSpecifics>" % item_id, retries=2)
    it = r.find(ve.q("Item"))
    if it is None:
        info = {"at": time.time(), "found": False}
    else:
        desc = ve.T(it, "Description", "") or ""
        desc = re.sub(r"(?is)<(script|style).*?</\1>", " ", desc)
        desc = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", desc))).strip()
        spec = {}
        for nv in it.iter(ve.q("NameValueList")):
            nm = nv.findtext(ve.q("Name"), "")
            vals = [v.text for v in nv.findall(ve.q("Value")) if v.text]
            if nm and vals:
                spec[nm] = ", ".join(vals)[:120]
        bo = it.find(ve.q("BestOfferDetails"))
        info = {"at": time.time(), "found": True, "title": ve.T(it, "Title", ""), "category": ve.T(it, "PrimaryCategory/CategoryName", "") or "",
                "best_offer": (bo is not None and (bo.findtext(ve.q("BestOfferEnabled"), "") or "").lower() == "true"),
                "status": ve.T(it, "SellingStatus/ListingStatus", ""), "price": ve.T(it, "SellingStatus/CurrentPrice", ""),
                "condition": ve.T(it, "ConditionDisplayName", "") or "", "condition_note": ve.T(it, "ConditionDescription", "") or "",
                "specifics": dict(list(spec.items())[:40]), "description": desc[:2500], "sku": ve.T(it, "SKU", "") or "",
                "url": ve.T(it, "ListingDetails/ViewItemURL", "") or ("https://www.ebay.com/itm/%s" % item_id)}
    cache[k] = info
    return info


def is_video_game(info):
    return bool(VIDEO_GAME_RE.search((info.get("category") or "") + " | " + (info.get("title") or "")))


def ebay_draft(conv_text, info, lang, cache, mid):
    k = "dr:" + mid
    if k in cache:
        return cache[k]
    listing = ("Title: %s\nPrice: $%s\nCondition: %s%s\nItem specifics: %s\nDescription: %s"
               % (info.get("title"), info.get("price"), info.get("condition"), (" — " + info["condition_note"]) if info.get("condition_note") else "",
                  "; ".join("%s: %s" % kv for kv in (info.get("specifics") or {}).items()) or "(none)", info.get("description") or "(none)"))
    try:
        g = ai_json("LISTING\n%s\n\nBUYER WROTE (language: %s)\n%s" % (listing, lang, conv_text[:1500]), DRAFT_SYSTEM, 700)
        d = {"can_answer": bool(g.get("can_answer")), "reply": str(g.get("reply") or "")[:1200], "need": str(g.get("need") or "")[:240]}
        if d["can_answer"] and not d["reply"].strip():
            d["can_answer"] = False
        cache[k] = d
        return d
    except Exception as e:
        blog("draft failed:", type(e).__name__, str(e)[:100])
        return None


def postorder(tok, path):
    req = urllib.request.Request("https://api.ebay.com/post-order/v2/" + path, headers={
        "Authorization": "TOKEN " + tok, "X-EBAY-C-MARKETPLACE-ID": "EBAY_US", "Accept": "application/json", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=45) as r:
        return json.loads(r.read().decode() or "{}")


def _val(o, *path):
    for p in path:
        o = o.get(p) if isinstance(o, dict) else None
    return o.get("value") if isinstance(o, dict) and "value" in o else o


def ebay_cases(tok, code, old_notices):
    """Open returns, item-not-received requests and cases. eBay's own lists first (Post-Order API, read only);
    if eBay will not answer that way, fall back to the return/case notices in the store's eBay inbox."""
    rows, ok = [], False
    since = (now_utc() - dt.timedelta(days=45)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    try:
        d = postorder(tok, "return/search?limit=50&creation_date_range_from=" + since)
        for m in d.get("members") or []:
            st = str(m.get("state") or "") + " " + str(m.get("status") or "")
            closed = "CLOSED" in st.upper()
            ci = m.get("creationInfo") or {}
            due_act = str((m.get("sellerResponseDue") or {}).get("activityDue") or "")
            with_buyer = bool(re.search(r"READY_TO_SHIP|READY_FOR_SHIPPING|ITEM_SHIPPED|WAITING_FOR_RETURN|BUYER", str(m.get("state") or "") + " " + str(m.get("status") or ""), re.I)) and not re.search(r"DELIVERED", st, re.I)
            rows.append({"type": "return", "sub": "return", "with_buyer": with_buyer, "id": str(m.get("returnId")), "closed": closed, "state": st.strip(), "buyer": m.get("buyerLoginName") or "",
                         "item_id": str(((ci.get("item") or {}).get("itemId")) or ""), "opened": _val(ci, "creationDate"),
                         "due": _val(m, "sellerResponseDue", "respondByDate"), "what": (ci.get("reason") or "").replace("_", " ").lower() + ((": " + ci["comments"]["content"]) if isinstance(ci.get("comments"), dict) and ci["comments"].get("content") else "")})
        d = postorder(tok, "inquiry/search?limit=50")
        for m in d.get("members") or []:
            st = str(m.get("inquiryStatusEnum") or m.get("status") or "")
            rows.append({"type": "case", "sub": "inquiry", "with_buyer": "BUYER" in st.upper(), "id": str(m.get("inquiryId")), "closed": "CLOSED" in st.upper(), "state": st, "buyer": m.get("buyer") or "",
                         "item_id": str(m.get("itemId") or ""), "opened": _val(m, "creationDate"), "due": _val(m, "respondByDate"), "what": "item not received request"})
        d = postorder(tok, "casemanagement/search?limit=50")
        for m in d.get("members") or []:
            st = str(m.get("caseStatusEnum") or m.get("status") or "")
            rows.append({"type": "case", "sub": "case", "with_buyer": "BUYER" in st.upper(), "id": str(m.get("caseId")), "closed": "CLOSED" in st.upper(), "state": st, "buyer": m.get("buyer") or "",
                         "item_id": str(m.get("itemId") or ""), "opened": _val(m, "creationDate"), "due": _val(m, "respondByDate"), "what": "case opened with eBay"})
        ok = True
    except Exception as e:
        blog("%s post-order lists unavailable (%s) — using inbox notices" % (code, str(e)[:90]))
    if ok:
        return rows, "ebay"
    # fallback: group the inbox notices by request/case number; newest subject decides open or closed
    grp = {}
    for n in sorted(old_notices or [], key=lambda n: n.get("received") or ""):
        m = re.search(r"(\d{9,12})", n.get("subject") or "")
        if not m:
            continue
        g = grp.setdefault(m.group(1), {"type": "return" if n["kind"] == "Return" else "case", "id": m.group(1), "first": n, "last": n, "title": n.get("item_title")})
        g["last"] = n
        if n["kind"] == "Case":
            g["type"] = "case"
        g["title"] = g["title"] or n.get("item_title")
    for g in grp.values():
        subj = g["last"].get("subject") or ""
        closed = bool(re.search(r"closed|final decision|resolved|refund(ed)? ", subj, re.I))
        rows.append({"type": g["type"], "id": g["id"], "closed": closed, "state": subj[:120], "buyer": "", "item_id": "", "title": g["title"],
                     "opened": g["first"].get("received"), "due": None, "what": subj[:160]})
    return rows, "notices"


def ebay_build(C, cache, st, V, dry):
    """-> {code: {'items': [...], 'excluded': [...], 'audit': {...}}} ; raises per store are caught by the caller."""
    ve = ebay_load()
    last = jload(os.path.join(VSTATE, "ebay_last.json"), {})
    convlog = jload(os.path.join(WDIR, "ebay_conv_log.json"), {})
    out = {}
    live = set(auto_offer_live_stores(C, st))
    for code, name in STORES:
        tok = ve.TOKS.get(name.lower())
        E = (last.get("stores") or {}).get(code) or {}
        items, excl = [], []
        if not tok:
            continue
        try:
            inbox = ebay_headers(ve, tok, C["ebay_window_days"])
            try:
                sent = ebay_headers(ve, tok, C["ebay_window_days"], folder=1)
            except Exception as e:
                sent = []
                blog(code, "sent folder unreadable:", str(e)[:80])
            try:
                ol = ve.orders(tok, 21)
            except Exception as e:
                ol = []
                blog(code, "orders unreadable:", str(e)[:80])
            bought = {}
            for o in ol:
                b = (ve.T(o, "BuyerUserID", "") or "").lower()
                t = pts(ve.T(o, "CreatedTime") or "")
                for iid in ve.TT(o, "ItemID"):
                    if b and t:
                        bought[(b, iid)] = max(bought.get((b, iid), t), t)
            offers_by = {((o.get("buyer") or "").lower(), o.get("item_id")) for o in E.get("offers") or []}
            convs = {}
            for h in inbox:
                s = (h["sender"] or "").strip().lower()
                if s in ve.EBAY_SENDERS or s.startswith("ebay") or h["folder"] not in (None, "0"):
                    continue
                key = (s, h["item_id"] or re.sub(r"^re:\s*", "", h["subject"] or "", flags=re.I))
                convs.setdefault(key, []).append(h)
            sent_by = {}
            for h in sent:       # eBay files our own replies as "Re: <buyer> sent a message about <item> #<id>"
                g = re.match(r"^(?:re:\s*)+(\S+) sent a message about", h["subject"] or "", re.I)
                to = (g.group(1) if g else (h["to"] or "")).strip().lower()
                if to:
                    sent_by.setdefault(to, []).append(h)
                if h["item_id"]:
                    sent_by.setdefault("#" + h["item_id"], []).append(h)
            cands = []
            for (buyer, ikey), ms in convs.items():
                ms.sort(key=lambda h: h["received"] or "")
                lastm = ms[-1]
                run = []
                for m in reversed(ms):
                    if m["replied"]:
                        break
                    run.insert(0, m)
                rec = {"store": code, "buyer": buyer, "item_id": lastm["item_id"], "title": lastm["item_title"], "received": (run[0] if run else lastm)["received"],
                       "last_msg": lastm["received"], "n": len(ms)}
                lt = pts(lastm["received"])
                why = None
                if lastm["replied"] or not run:
                    why = ("replied in eBay", "store")
                else:
                    sm = [x for x in sent_by.get(buyer, []) if pts(x["received"]) and lt and pts(x["received"]) > lt and (not lastm["item_id"] or not x["item_id"] or x["item_id"] == lastm["item_id"])]
                    if not sm and lastm["item_id"]:   # a reply whose subject names nobody: same item, written after the buyer's last message, and no other buyer is open on that item
                        others = [k for k in convs if k[1] == lastm["item_id"] and k[0] != buyer]
                        if not others:
                            sm = [x for x in sent_by.get("#" + lastm["item_id"], []) if pts(x["received"]) and lt and pts(x["received"]) > lt and not re.match(r"^(?:re:\s*)+\S+ sent a message about", x["subject"] or "", re.I)]
                    bt = bought.get((buyer, lastm["item_id"]))
                    cleared = V["noreply"].get(lastm["id"]) or next((V["noreply"][m["id"]] for m in run if m["id"] in V["noreply"]), None)
                    if sm:
                        why = ("store wrote to the buyer afterwards", "store"); rec["answered_at"] = sm[0]["received"]
                    elif bt and lt and bt > lt:
                        why = ("buyer then bought the item", "bought")
                    elif (buyer, lastm["item_id"]) in offers_by:
                        why = ("buyer then sent a proper offer (on the offers line)", "offer")
                    elif cleared:
                        why = ("marked no reply needed in Vortex by %s" % (cleared or "the store"), "cleared")
                if why:
                    excl.append({"who": buyer, "what": re.sub(r"\s*#\d+$", "", lastm["subject"])[:140], "when": lastm["received"], "why": why[0], "ch": "ebay_msg"})
                    rec["closed"] = why[1]
                else:
                    cands.append((buyer, ms, run, rec))
                _convlog(convlog, rec)
            # bodies + judgement for the conversations that are still open
            ids = [m["id"] for _, _, run, _ in cands for m in run[-4:] if m["id"]]
            bodies = ebay_bodies(ve, tok, ids[:120])
            judge_in = []
            for buyer, ms, run, rec in cands:
                lines = [(bodies.get(m["id"]) or {}).get("text") or re.sub(r"\s*#\d+$", "", m["subject"]) for m in run[-4:]]
                judge_in.append({"mid": run[-1]["id"], "title": run[-1]["item_title"], "lines": lines})
            verdicts = ebay_classify(judge_in, cache)
            for (buyer, ms, run, rec), ji in zip(cands, judge_in):
                lastm = run[-1]
                v = verdicts.get(lastm["id"]) or {"needs_reply": True, "kind": "other", "only_offer": False, "lang": "en"}
                text = " / ".join(l for l in ji["lines"] if l)[:400]
                rec["kind"] = v["kind"]
                if not v["needs_reply"]:
                    excl.append({"who": buyer, "what": text[:160], "when": lastm["received"], "why": "not a request: " + (v.get("why") or "thanks / remark"), "ch": "ebay_msg"})
                    rec["closed"] = "no_request"
                    _convlog(convlog, rec)
                    continue
                ext = (bodies.get(lastm["id"]) or {}).get("ext_id")
                info = None
                if lastm["item_id"]:
                    try:
                        info = ebay_item(ve, tok, lastm["item_id"], cache)
                    except Exception as e:
                        blog(code, "GetItem failed", lastm["item_id"], str(e)[:80])
                since = pts(run[0]["received"]) or now_utc()
                # ---- offers typed as messages: the two approved replies
                if v["kind"] == "offer" and v["only_offer"] and OFFER_RE.search(text) and info and info.get("found") and info.get("status", "Active") == "Active" and ext:
                    body = OFFER_OFF if (is_video_game(info) or not info.get("best_offer")) else OFFER_ON
                    okey = "%s|%s|%s" % (code, buyer, lastm["item_id"])
                    age_h = (now_utc() - (pts(lastm["received"]) or now_utc())).total_seconds() / 3600
                    done = st.setdefault("auto_offer_sent", {})
                    if okey not in done and age_h <= C["auto_offer"]["max_age_hours"]:
                        is_live = code in live and not dry
                        res = {"store": code, "buyer": buyer, "item_id": lastm["item_id"], "title": lastm["item_title"], "buyer_wrote": text[:300],
                               "reply": body, "why": "video game / console / accessory" if is_video_game(info) else ("listing takes offers" if info.get("best_offer") else "offers off"),
                               "live": is_live, "action": "auto_offer_reply"}
                        if is_live:
                            try:
                                inner = ("<ItemID>%s</ItemID><MemberMessage><Body>%s</Body><DisplayToPublic>false</DisplayToPublic><EmailCopyToSender>true</EmailCopyToSender>"
                                         "<ParentMessageID>%s</ParentMessageID><RecipientID>%s</RecipientID></MemberMessage>"
                                         % (ve.X(lastm["item_id"]), ve.X(body), ve.X(ext), ve.X(lastm["sender"])))
                                r = ve.call(tok, "AddMemberMessageRTQ", inner)
                                res["ack"] = ve.ack(r); res["errors"] = ve.errs(r)[:3]
                                res["ok"] = res["ack"] in ("Success", "Warning")
                            except Exception as e:
                                res["ok"] = False; res["errors"] = [str(e)[:160]]
                            if not res["ok"]:
                                st["auto_offer_errors"] = st.get("auto_offer_errors", 0) + 1
                        else:
                            res["ok"] = None
                        actlog(res)
                        if not dry:
                            done[okey] = {"at": now_utc().isoformat(), "live": is_live, "ok": res["ok"]}
                        if is_live and res["ok"]:
                            excl.append({"who": buyer, "what": text[:160], "when": lastm["received"], "why": "automatic offer reply sent (approved wording)", "ch": "ebay_msg"})
                            rec["closed"] = "auto_offer"; rec["answered_at"] = now_utc().isoformat()
                            _convlog(convlog, rec)
                            continue
                # ---- a draft from the listing for item questions (never sent automatically)
                draft = None
                if v["kind"] == "item_question" and info and info.get("found"):
                    draft = ebay_draft(text, info, v.get("lang") or "en", cache, lastm["id"])
                    if draft and not draft["can_answer"]:
                        tk = "q|%s|%s" % (code, lastm["id"])
                        if tk not in st.setdefault("tasks", {}) and not dry:
                            if make_task(code, tk, "eBay buyer question the listing can't answer — %s" % (lastm["item_title"] or "item")[:70],
                                         "Buyer %s asked: \"%s\"\n\nWhat has to be checked: %s\n\nAnswer the buyer from Home › Customers waiting (or eBay desk › Messages) today."
                                         % (buyer, text[:300], draft.get("need") or "look at the item"), today_iso()):
                                st["tasks"][tk] = now_utc().isoformat()
                items.append(item(code, "ebay_msg", lastm["id"], lastm["sender"], text, since, item=(lastm["item_title"] or "")[:90], n=len(run),
                                  sub=v["kind"], lang=v.get("lang") if v.get("lang") != "en" else None,
                                  act={"type": "ebay_reply", "msg_id": lastm["id"], "ext_id": ext, "buyer": lastm["sender"], "item_id": lastm["item_id"]} if ext else {"type": "open", "url": "https://mesg.ebay.com/mesgweb/ViewMessages/0", "label": "Open eBay messages"},
                                  draft=(draft or {}).get("reply") if draft and draft.get("can_answer") else None,
                                  need=(draft or {}).get("need") if draft and not draft.get("can_answer") else None,
                                  url=(info or {}).get("url")))
                _convlog(convlog, rec)
            # ---- offers, orders to ship (already synced by vortex_ebay every 10 minutes)
            for o in E.get("offers") or []:
                exp = pts(o.get("expires"))
                since = (exp - dt.timedelta(hours=48)) if exp else now_utc()
                dl = min(deadline(code, since), exp) if exp else None
                items.append(item(code, "ebay_offer", o.get("offer_id"), o.get("buyer"), "Offered $%.2f on %s (asking $%.2f)%s" % (o.get("price") or 0, o.get("title") or "", o.get("ask") or 0, (" — \"%s\"" % o["message"]) if o.get("message") else ""),
                                  since, deadline=dl, item=o.get("title"), expires=o.get("expires"),
                                  act={"type": "ebay_offer", "offer_id": o.get("offer_id"), "item_id": o.get("item_id"), "price": o.get("price"), "ask": o.get("ask")}))
            oseen, cur = st.setdefault("offers_seen", {}), set()
            for o in E.get("offers") or []:
                k = "%s|%s" % (code, o.get("offer_id"))
                cur.add(k)
                oseen.setdefault(k, {"expires": o.get("expires"), "buyer": o.get("buyer"), "first_seen": now_utc().isoformat()})
            for k, v in oseen.items():
                if k.startswith(code + "|") and k not in cur and "gone" not in v:
                    v["gone"] = now_utc().isoformat()
                    ex_ = pts(v.get("expires"))
                    v["expired"] = bool(ex_ and now_utc() >= ex_ - dt.timedelta(minutes=15))
            for o in E.get("to_ship") or []:
                sb = pts(o.get("ship_by"))
                items.append(item(code, "ebay_ship", o.get("order"), o.get("buyer"), "Ship: %s" % (o.get("title") or ""), pts(o.get("paid")) or now_utc(), deadline=sb,
                                  item=o.get("title"), act={"type": "go", "go": "#/ebay/ship", "label": "Mark shipped"}))
            # ---- returns and cases
            rows, src = ebay_cases(tok, code, E.get("notices"))
            seen_cases = st.setdefault("cases", {})
            for r in rows:
                ck_ = "%s|%s" % (code, r["id"])
                rec = seen_cases.get(ck_)
                if not rec:
                    rec = seen_cases[ck_] = {"store": code, "type": r["type"], "id": r["id"], "first_seen": now_utc().isoformat(), "opened": r.get("opened")}
                rec["state"] = r.get("state"); rec["closed"] = bool(r["closed"]); rec["sub"] = r.get("sub") or r["type"]; rec["opened"] = r.get("opened") or rec.get("opened")
                if r["closed"]:
                    rec.setdefault("closed_seen", now_utc().isoformat())
                    continue
                if r.get("with_buyer"):
                    excl.append({"who": r.get("buyer") or "eBay buyer", "what": "%s %s (%s)" % ("Return" if r["type"] == "return" else "Case", r["id"], (r.get("state") or "").lower().replace("_", " ")), "when": r.get("opened"), "why": "open, but the next step is the buyer's (nothing for the store to do yet)", "ch": "ebay_return" if r["type"] == "return" else "ebay_case"})
                    continue
                title = r.get("title")
                if not title and r.get("item_id"):
                    try:
                        title = (ebay_item(ve, tok, r["item_id"], cache) or {}).get("title")
                    except Exception:
                        title = None
                opened = pts(r.get("opened")) or pts(rec["first_seen"])
                label = "Return request" if r["type"] == "return" else "Case / item not received"
                due = pts(r.get("due"))
                dl = min(deadline(code, opened), due) if due else deadline(code, opened)
                tk = "c|" + ck_
                if tk not in st.setdefault("tasks", {}) and not dry:
                    if make_task(code, tk, "eBay %s %s — answer it today" % (label.lower(), r["id"]),
                                 "%s on %s%s.\n%s\n\nOpen eBay › Resolution Center and respond today. A return or case left without our response counts against the store's seller level.%s\n\nCopied: Preston."
                                 % (label, title or "an eBay order", (" from " + r["buyer"]) if r.get("buyer") else "", (r.get("what") or "").strip()[:300],
                                    ("\nRespond by " + due.astimezone(ET).strftime("%a %-m/%-d")) if due else ""), today_iso(), cc="Preston", kind=r["type"]):
                        st["tasks"][tk] = now_utc().isoformat()
                        rec["task"] = True
                items.append(item(code, "ebay_return" if r["type"] == "return" else "ebay_case", r["id"], r.get("buyer") or "eBay buyer",
                                  "%s %s%s" % (label, r["id"], (": " + r["what"]) if r.get("what") else ""), opened, deadline=dl, item=title,
                                  act={"type": "open", "url": "https://resolutioncenter.ebay.com/", "label": "Open eBay Resolution Center"}, src=src))
            out[code] = {"items": items, "excluded": excl, "counts": {"conversations": len(convs), "headers": len(inbox)},
                         "seller": E.get("seller") or {}}
        except Exception as e:
            blog(code, "ebay build failed:", type(e).__name__, str(e)[:160])
            out[code] = {"error": str(e)[:160]}
    if not dry:
        cut = (now_utc() - dt.timedelta(days=70)).isoformat()
        jsave(os.path.join(WDIR, "ebay_conv_log.json"), {k: v for k, v in convlog.items() if (v.get("last_seen") or "") >= cut})
    return out


def _convlog(log_, rec):
    """Lifecycle of each eBay conversation (buyer + item + first unanswered message) for the weekly audit."""
    k = "%s|%s|%s|%s" % (rec["store"], rec["buyer"], rec.get("item_id") or "", rec.get("received") or "")
    o = log_.get(k) or {"store": rec["store"], "buyer": rec["buyer"], "item_id": rec.get("item_id"), "title": (rec.get("title") or "")[:90],
                        "received": rec.get("received"), "first_seen": now_utc().isoformat()}
    o["last_seen"] = now_utc().isoformat()
    if rec.get("kind"):
        o["kind"] = rec["kind"]
    if rec.get("closed") and not o.get("closed"):
        o["closed"] = rec["closed"]
        o["answered_at"] = rec.get("answered_at") or (now_utc().isoformat() if o.get("was_open") else None)
    if not rec.get("closed"):
        o["was_open"] = True
        o.pop("closed", None); o.pop("answered_at", None)
    log_[k] = o


def auto_offer_live_stores(C, st):
    a = C["auto_offer"]
    live = list(a.get("live_stores") or [])
    try:
        started = dt.date.fromisoformat(a.get("started"))
        if (now_et().date() - started).days >= int(a.get("expand_after_clean_days", 3)) and not st.get("auto_offer_errors"):
            live = [c for c, _ in STORES]
    except Exception:
        pass
    return live


# ───────────────────────────────────────────────────────── Chekkit: texts, web chat, Facebook / Instagram
AUTO_REPLY_MARKERS = ("automated reply", "thanks for reaching out", "thanks for texting", "we'll text you back", "a team member", "team will")


def _maybe_waiting(c):
    """From the conversation list alone: could a customer still be waiting here? The customer had the last word, or
    Chekkit still shows the conversation open, or the last message is an automated reply to something they wrote."""
    lm = c.get("lastMessage") or {}
    if lm.get("sender") == "customer" or c.get("open"):
        return True
    t = (lm.get("text") or "").lower()
    return any(k in t for k in AUTO_REPLY_MARKERS)


CH_MAP = {"phone": "text", "sms": "text", "webchat": "webchat", "facebook": "facebook", "instagram": "instagram", "google": "google"}


def texts_build(C, cache, st, V, calls_by_phone):
    import chekkit_api as ck
    import chekkit_unanswered as cu
    try:
        import call_week_grade as cwg          # the 12/22 text-count fix lives there; same functions, not a copy
    except Exception as e:
        cwg = None
        blog("call_week_grade not importable (%s) — simple rule used" % str(e)[:80])
    start = now_utc() - dt.timedelta(days=C["text_window_days"])
    out, cands, pend = {}, [], []
    import threading
    lock = threading.Lock()

    def one(code):
        items, excl = [], []
        tc = cache.setdefault("threads_" + code, {})
        try:
            S = cu.Store(code)
            convs, before = [], None
            for _i in range(40):
                b = S.get("/v1/conversations?limit=50" + ("&before=" + before if before else "")) or {}
                page = b.get("conversations") or []
                stop = False
                for c in page:
                    t = ck.ts(c.get("lastMessageAt"))
                    if t and t < start:
                        stop = True
                        continue
                    convs.append(c)
                nb = b.get("nextBefore")
                if stop or not page or not nb or nb == before:
                    break
                before = nb
            fetched, partial, t_start = 0, False, time.time()
            for c in convs:
                cid = c.get("id") or c.get("_id") or ""
                lm = c.get("lastMessageAt") or ""
                hit = tc.get(cid)
                if not hit or hit.get("lm") != lm:
                    if not _maybe_waiting(c):        # last word was the store's (a staff text or a campaign): nobody is waiting, do not read the thread
                        tc.pop(cid, None)
                        continue
                    if time.time() - t_start > 420:  # keep one build short; the rest are read on the next run and the store keeps its last good list
                        partial = True
                        continue
                    msgs = (S.get("/v1/conversations/%s/messages?limit=500" % cid) or {}).get("messages") or []
                    fetched += 1
                    ms = [{"t": m.get("createdAt"), "sender": m.get("sender"), "sentBy": m.get("sentBy"), "channel": m.get("channel"),
                           "text": m.get("text") or "", "media": bool(m.get("media"))} for m in sorted(msgs, key=lambda m: m.get("createdAt") or "")]
                    cu_ = c.get("customer") or {}
                    hit = tc[cid] = {"lm": lm, "store": code, "phone": cu_.get("phone"), "name": cu_.get("name"), "ms": ms[-40:], "seen": time.time()}
                hit["seen"] = time.time()
                ms = hit["ms"]
                cust = [m for m in ms if m.get("sender") == "customer"]
                if not cust:
                    continue
                last = cust[-1]
                lt = pts(last.get("t"))
                if not lt or lt < start:
                    continue
                li = ms.index(last)
                after = ms[li + 1:]
                ph = p10(hit.get("phone"))
                who = (hit.get("name") or "").strip() or fmt_phone(hit.get("phone")) or "Customer"
                chn = CH_MAP.get(str(last.get("channel") or "phone").lower(), "text")
                burst = []
                for m in reversed(ms[:li + 1]):
                    if m.get("sender") == "customer":
                        burst.insert(0, m)
                    elif m.get("sender") in ("business", "ai"):
                        break
                msg = " / ".join(((m.get("text") or "").strip() or "[photo]") for m in burst[-4:])[:300]
                key = "%s:%s" % (cid, (last.get("t") or "")[:19])
                iid = "text:%s:%s" % (code, key) if chn == "text" else "%s:%s:%s" % (chn, code, key)
                ex = lambda why: excl.append({"who": who, "what": msg[:160], "when": last.get("t"), "why": why, "ch": chn})
                if cwg:
                    nr = cwg._no_request(last)
                    staff = next((m for m in after if cwg._is_staff_msg(m)), None)
                    note = next((m for m in after if m.get("sender") == "note"), None)
                    visit = next((m for m in after if cwg._is_visit_msg(m)), None)
                else:
                    nr = "thanks / ok" if cu.kind(last) != "real" else ""
                    staff = next((m for m in after if cu.staff_reply({"sender": m["sender"], "sentBy": m["sentBy"], "text": m["text"]})), None)
                    note = visit = None
                vsent = V["sent_keys"].get(iid) or (ph and next((s for s in V["sent_phone"].get((code, ph), []) if pts(s) and pts(s) > lt), None))
                call = ph and next((t for t in calls_by_phone.get((code, ph), []) if t > lt), None)
                cleared = V["cleared"].get(iid)
                if nr:
                    ex("not a request: " + nr); continue
                if staff:
                    ex("staff text followed (%s)" % (staff.get("sentBy") or "staff")); continue
                if vsent:
                    ex("answered from Vortex"); continue
                if call:
                    ex("staff call with that number followed"); continue
                if note:
                    ex("staff note recorded (call / visit / purchase)"); continue
                if visit:
                    ex("recorded visit (after-visit text followed)"); continue
                if cleared:
                    ex("cleared in Vortex by %s: %s" % (cleared.get("employee") or "the store", cleared.get("result_label") or cleared.get("result") or "")); continue
                tt = cwg._thread_text({"messages": ms}, li) if cwg else msg
                with lock:
                    cands.append({"id": cid, "key": "%s_%s_%s" % (code, cid, (last.get("t") or "")[:19]), "store": code, "text": tt})
                    pend.append((code, cands[-1]["key"], iid, chn, who, msg, lt, hit.get("phone"), cid, hit.get("name")))
            cut = time.time() - 9 * 86400
            for k in [k for k, v in tc.items() if v.get("seen", 0) < cut]:
                tc.pop(k, None)
            out[code] = {"items": items, "excluded": excl, "counts": {"threads": len(convs), "read": fetched}}
            if partial:
                out[code] = {"error": "still reading this store's text threads (first pass)", "partial": True}
        except Exception as e:
            blog(code, "texts build failed:", type(e).__name__, str(e)[:160])
            out[code] = {"error": str(e)[:160]}

    th = [threading.Thread(target=one, args=(c,)) for c, _ in STORES]
    [t.start() for t in th]
    [t.join() for t in th]
    verdicts = {}
    if cands:
        try:    # a thread the weekly audit already judged keeps that verdict here (same key), so the two never disagree
            gdir = os.path.join(WDIR, "text_grades")
            os.makedirs(gdir, exist_ok=True)
            for c_ in cands:
                fn = re.sub(r"[^A-Za-z0-9_.-]", "_", c_["key"]) + ".json"
                if not os.path.exists(os.path.join(gdir, fn)):
                    hits = sorted(glob.glob(os.path.join(os.path.dirname(OS_DIR), "Call Analysis", "week_*", "text_grades", fn)))
                    if hits:
                        with open(hits[-1]) as fsrc, open(os.path.join(gdir, fn), "w") as fdst:
                            fdst.write(fsrc.read())
        except Exception as e:
            blog("audit verdict reuse skipped:", str(e)[:80])
        if cwg:
            try:
                verdicts = cwg._judge_threads(cands, WDIR)
            except Exception as e:
                blog("text judge failed:", type(e).__name__, str(e)[:120])
    for code, key, iid, chn, who, msg, lt, phone, cid, name in pend:
        o = out.get(code)
        if not o or "items" not in o:
            continue
        v = verdicts.get(key) or {"verdict": "waiting", "reason": "not_judged", "note": "could not be judged automatically, listed so it gets checked"}
        if v["verdict"] != "waiting":
            o["excluded"].append({"who": who, "what": msg[:160], "when": lt.isoformat(), "why": "not a request: " + str(v.get("reason") or "").replace("_", " "), "ch": chn})
            continue
        act = {"type": "text", "phone": phone, "name": name, "conv_id": cid} if chn == "text" and p10(phone) else {"type": "open", "url": "https://dashboard.chekkit.io/", "label": "Open Chekkit to reply"}
        o["items"].append(item(code, iid.split(":")[0], iid.split(":", 2)[2], who, msg, lt, phone=fmt_phone(phone) if p10(phone) else None,
                               note={"asked_question": None, "answered_store_question": "sent what we asked for — waiting on our answer", "not_judged": "could not be judged automatically"}.get(v.get("reason")),
                               act=act))
    return out


# ───────────────────────────────────────────────────────── missed calls (list kept by vortex_live every 5 minutes)
def zoom_calls_by_phone(days):
    """{(code, phone10): [aware datetimes]} of connected store calls (store called them, or they got through)."""
    out = {}
    try:
        import zoom_missed_alert as z
        mct = z.mct
        cfgm = mct.load_json(mct.CONFIG, None)
        now = now_utc()
        tok = mct.zoom_token(now)
        calls = mct.zoom_calls(tok, (now.astimezone(ET).date() - dt.timedelta(days=days)).isoformat(), now.astimezone(ET).date().isoformat())
        stores = cfgm.get("stores") or {}
        missed = {mct.norm(x) for x in cfgm.get("missed_results") or []}
        for c in calls:
            inbound = mct.norm(c.get("direction")) == "inbound"
            res = mct.norm(c.get("call_result"))
            # same test as the weekly audit: the store called them and connected, or they called and were not missed
            if (inbound and (not res or res in missed)) or (not inbound and res not in z.ANSWERED):
                continue
            n = p10(c.get("caller_did_number") if inbound else c.get("callee_did_number"))
            t = mct.parse_ts(c.get("start_time"))
            if not n or not t:
                continue
            code = mct.store_for(c, stores) if inbound else None
            if not code:
                own = p10(c.get("callee_did_number") if inbound else c.get("caller_did_number"))
                code = next((k for k, s in stores.items() if p10(s.get("did")) == own), None)
            for k in ([code] if code else [k for k in stores]):
                out.setdefault((k, n), []).append(t)
    except Exception as e:
        blog("zoom call list unavailable:", type(e).__name__, str(e)[:120])
    return out


def call_kinds():
    """Today's missed calls split the way fleet/PHONE_TEXT_COUNTING_RULES.md says (Joshua 12/22): 'quick' = caller hung up
    (abandoned, 31 s or less), 'overflow' = sent to overflow within seconds (35 s or less), 'rang' = rang out — the only
    store-side miss. -> {(code, phone10): kind}; a caller with any rang-out call today is 'rang'."""
    out = {}
    try:
        import zoom_missed_alert as z
        mct = z.mct
        cfgm = mct.load_json(mct.CONFIG, None)
        stores = cfgm.get("stores") or {}
        missed = {mct.norm(x) for x in cfgm.get("missed_results") or []}
        now = now_utc()
        today = now.astimezone(ET).date().isoformat()
        for c in mct.zoom_calls(mct.zoom_token(now), today, today):
            res = mct.norm(c.get("call_result"))
            if mct.norm(c.get("direction")) != "inbound" or res not in missed:
                continue
            n, code = p10(c.get("caller_did_number")), mct.store_for(c, stores)
            if not n or not code:
                continue
            try:
                dur = int(float(c.get("duration") or 0))
            except (TypeError, ValueError):
                dur = 0
            k = "quick" if res == "abandoned" and dur <= 31 else "overflow" if res == "overflowed" and dur <= 35 else "rang"
            if out.get((code, n)) != "rang":
                out[(code, n)] = k
    except Exception as e:
        blog("call split unavailable:", type(e).__name__, str(e)[:100])
    return out


def calls_build(V):
    live = jload(os.path.join(VSTATE, "live_state.json"), {})
    out = {}
    kinds = call_kinds() if any((live.get("calls") or {}).values()) else {}
    at = pts(live.get("at_calls"))
    fresh = at and (now_utc() - at).total_seconds() < 3 * 3600
    for code, _ in STORES:
        items, excl = [], []
        for c in ((live.get("calls") or {}).get(code) or []) if fresh else []:
            t = pts(c.get("at")) or now_utc()
            ph = p10(c.get("phone"))
            iid = "call:%s:%s:%s" % (code, ph or c.get("phone"), t.astimezone(ET).date().isoformat())
            what = "Missed call at %s%s%s%s" % (t.astimezone(ET).strftime("%-I:%M %p"), (", called %d times" % c["times"]) if (c.get("times") or 1) > 1 else "",
                                              ", left a voicemail" if c.get("vm") else "", " — then texted us" if c.get("texted_back") else "")
            cl = V["cleared"].get(iid)
            if cl:
                excl.append({"who": fmt_phone(ph), "what": what, "when": t.isoformat(), "why": "call-back logged in Vortex by %s: %s" % (cl.get("employee") or "the store", cl.get("result_label") or cl.get("result") or ""), "ch": "call"})
                continue
            if V["sent_keys"].get(iid) or (ph and next((s for s in V["sent_phone"].get((code, ph), []) if pts(s) and pts(s) > t), None)):
                excl.append({"who": fmt_phone(ph), "what": what, "when": t.isoformat(), "why": "texted from Vortex", "ch": "call"})
                continue
            tries = V["tries"].get(iid)
            kind = kinds.get((code, ph))
            soft = kind in ("quick", "overflow")
            items.append(item(code, "call", iid.split(":", 2)[2], fmt_phone(ph) if ph else str(c.get("phone")), what, t, phone=fmt_phone(ph) if ph else None,
                              soft=True if soft else None, miss=kind,
                              note=("The caller hung up within about 20 seconds of ringing — not counted as a store miss. Call back if you can." if kind == "quick" else
                                    "The call left the store's phones within seconds (overflow) — not charged to the store. Call back if you can." if kind == "overflow" else None),
                              act={"type": "call", "phone": c.get("phone")}))
        out[code] = {"items": items, "excluded": excl}
    return out


# ───────────────────────────────────────────────────────── reviews owed
def reviews_build(C):
    import chekkit_api as ck
    out = {}
    cut = now_utc() - dt.timedelta(days=C["review_window_days"])
    for code, _ in STORES:
        items, old, oldest = [], 0, None
        try:
            for plat in ("google", "facebook"):
                page = 1
                while page <= 6:
                    b = ck.get(code, "/v1/reviews?platform=%s&unanswered=true&limit=50&page=%d" % (plat, page)) or {}
                    for r in b.get("reviews") or []:
                        if r.get("reply"):
                            continue
                        t = ck.ts(r.get("createdAt")) or ck.ts(r.get("date")) or now_utc()
                        if t < cut:
                            old += 1
                            oldest = min(oldest or t, t)
                            continue
                        rt = r.get("rating")
                        rv = r.get("reviewer") if isinstance(r.get("reviewer"), dict) else {}
                        who = r.get("reviewerName") or r.get("authorName") or r.get("author") or r.get("name") or rv.get("name") or rv.get("displayName")
                        if isinstance(who, dict):
                            who = who.get("name") or who.get("displayName")
                        txt = (r.get("text") or r.get("comment") or r.get("content") or r.get("body") or "").strip()
                        stars = ("%s★ " % int(rt)) if isinstance(rt, (int, float)) else ("recommends · " if r.get("recommendationType") == "positive" else "does not recommend · " if r.get("recommendationType") == "negative" else "")
                        low = (isinstance(rt, (int, float)) and rt <= 3) or r.get("recommendationType") == "negative"
                        items.append(item(code, "review", "%s-%s" % (plat, r.get("id") or r.get("_id") or hashlib.md5((str(who) + txt).encode()).hexdigest()[:10]), str(who or "A customer"),
                                          "%s%s review: %s" % (stars, plat.capitalize(), txt[:260] or "(no words, rating only)"), t, low=True if low else None,
                                          act={"type": "open", "url": "https://dashboard.chekkit.io/", "label": "Open Chekkit › Reviews to reply"}))
                    if not b.get("hasMore"):
                        break
                    page += 1
                    time.sleep(1.1)
                time.sleep(1.1)
            if old:
                items.append(item(code, "review", "older", "%d older review%s" % (old, "s" if old > 1 else ""), "Reviews from more than %d days ago that never got a reply" % C["review_window_days"], oldest,
                                  act={"type": "open", "url": "https://dashboard.chekkit.io/", "label": "Open Chekkit › Reviews to reply"}))
            out[code] = {"items": items, "excluded": []}
        except Exception as e:
            blog(code, "reviews build failed:", type(e).__name__, str(e)[:160])
            out[code] = {"error": str(e)[:160]}
    return out


MAIL_JUDGE = """An email arrived in a Valley Pawn store inbox (a pawn shop). Decide whether it is a CUSTOMER (or a member of the public) asking the store for something that a store employee should answer: a question about an item, a loan, a layaway, hours, a purchase, a complaint, a request.
customer_request false for: a vendor or sales pitch, a price list, spam, a newsletter, an automated notice, a job board, a message from a store employee, or an email that asks for nothing.
Return ONLY JSON: {"customer_request": true/false, "why": "<8 words or fewer>"}"""


# ───────────────────────────────────────────────────────── customer email to the store inbox (Apple Mail index, read only)
def mail_build(C, V, cache=None):
    out = {code: {"items": [], "excluded": []} for code, _ in STORES}
    envs = glob.glob(os.path.expanduser("~/Library/Mail/V*/MailData/Envelope Index"))
    if not envs:
        raise RuntimeError("no Apple Mail index on this machine")
    c = sqlite3.connect("file:%s?mode=ro" % envs[0].replace(" ", "%20"), uri=True)
    tabs = {r[0] for r in c.execute("select name from sqlite_master where type='table'")}
    mcols = {r[1] for r in c.execute("PRAGMA table_info(messages)")}
    rcols = [r[1] for r in c.execute("PRAGMA table_info(recipients)")] if "recipients" in tabs else []
    rmsg = "message" if "message" in rcols else ("message_id" if "message_id" in rcols else None)
    radr = "address" if "address" in rcols else ("address_id" if "address_id" in rcols else None)
    if not rmsg or not radr:
        raise RuntimeError("mail index has no usable recipients table")
    summ = "summaries" in tabs and "summary" in mcols
    t0 = int((now_utc() - dt.timedelta(days=C["email_window_days"])).timestamp())
    q = ("select distinct m.ROWID, s.subject, a.address, a.comment, m.date_received, ra.address, m.flags%s "
         "from messages m left join subjects s on s.ROWID=m.subject left join addresses a on a.ROWID=m.sender "
         "join recipients r on r.%s=m.ROWID join addresses ra on ra.ROWID=r.%s %s"
         "where lower(ra.address) in (%s) and m.date_received >= ? order by m.date_received"
         % (", su.summary" if summ else "", rmsg, radr, "left join summaries su on su.ROWID=m.summary " if summ else "", ",".join("'%s'" % a for a in STORE_MAIL)))
    rows = list(c.execute(q, (t0,)))
    # replies we can see: anything from an @fcfpawn.com address to that customer after their email
    rq = ("select lower(ra.address), max(m.date_received) from messages m left join addresses a on a.ROWID=m.sender "
          "join recipients r on r.%s=m.ROWID join addresses ra on ra.ROWID=r.%s where lower(a.address) like '%%@fcfpawn.com' and m.date_received >= ? group by lower(ra.address)" % (rmsg, radr))
    replied = dict(c.execute(rq, (t0,)))
    seen = {}
    skip = {s.lower() for s in C.get("email_skip_senders") or []}
    staff = set()
    try:
        for e in (jload(os.path.join(OS_DIR, "hr", "ROSTER.json"), {}).get("employees") or []):
            nm = re.sub(r"[^a-z]", "", (e.get("name") or "").lower())
            if len(nm) >= 6:
                staff.add(nm)
            for k in ("email", "personal_email"):
                if e.get(k):
                    skip.add(str(e[k]).lower())
    except Exception:
        pass
    for row in rows:
        rowid, subj, sender, sname, ts_, to, flags = row[:7]
        snippet = row[7] if summ and len(row) > 7 else ""
        sender = (sender or "").lower()
        code = STORE_MAIL.get((to or "").lower())
        if not code or not sender.endswith(PERSONAL_DOMAINS) or sender in skip:
            continue
        if re.search(r"no-?reply|do-?not-?reply|mailer-daemon|notification", sender):
            continue
        seen[(code, sender)] = (rowid, subj or "(no subject)", sname, ts_, flags or 0, snippet or "")
    for (code, sender), (rowid, subj, sname, ts_, flags, snippet) in seen.items():
        t = dt.datetime.fromtimestamp(ts_, UTC)
        iid = "email:%s:%s" % (code, rowid)
        who = (sname or "").strip() or sender
        what = ("%s — %s" % (subj, re.sub(r"\s+", " ", snippet)[:220])) if snippet else subj
        ex = lambda why: out[code]["excluded"].append({"who": who, "what": what[:160], "when": t.isoformat(), "why": why, "ch": "email"})
        local = re.sub(r"[^a-z]", "", sender.split("@")[0])
        if any(n in local or local in n for n in staff if len(local) >= 6):
            ex("from a team member, not a customer"); continue
        if int(flags) & 4:
            ex("replied (mail shows it answered)"); continue
        if replied.get(sender, 0) > ts_:
            ex("a store email to them followed"); continue
        cl = V["cleared"].get(iid)
        if cl:
            ex("cleared in Vortex by %s: %s" % (cl.get("employee") or "the store", cl.get("result_label") or cl.get("result") or "")); continue
        jk = "mj:%s" % rowid
        v = (cache or {}).get(jk)
        if v is None:
            try:
                g = ai_json("To: Valley Pawn %s store inbox\nFrom: %s <%s>\nSubject: %s\nStart of the email: %s" % (NAMES[code], who, sender, subj, snippet[:600]), MAIL_JUDGE, 200)
                v = {"customer": bool(g.get("customer_request")), "why": str(g.get("why") or "")[:80]}
                if cache is not None:
                    cache[jk] = v
            except Exception as e:
                blog("mail judge failed:", str(e)[:80])
                v = {"customer": True, "why": "could not be judged, listed so it gets checked"}
        if not v["customer"]:
            ex("not a customer request: " + (v.get("why") or "vendor / automated")); continue
        out[code]["items"].append(item(code, "email", str(rowid), who, what, t, email=sender,
                                       act={"type": "email", "email": sender, "subject": subj, "url": "https://mail.google.com/"} if C.get("email_send") else
                                           {"type": "open", "url": "https://mail.google.com/", "label": "Open the store inbox to reply"}))
    return out


# ───────────────────────────────────────────────────────── what stores did in Vortex (replies, logged call-backs, cleared lines)
RESULT_LABELS = {"reached": "Called back — talked to them", "message": "Called back — left a message", "noanswer": "Called back — no answer",
                 "answered": "Already answered another way", "noneed": "No reply needed"}
CLOSING = {"reached", "answered", "noneed"}


def vortex_marks(sec):
    V = {"cleared": {}, "tries": {}, "sent_keys": {}, "sent_phone": {}, "noreply": {}}
    try:
        since = (now_utc() - dt.timedelta(days=15)).isoformat()
        for e in vx("GET", "/api/export?since=" + since.replace("+", "%2B"), sec=sec).get("entries", []):
            D = e.get("data") or {}
            if e.get("kind") == "wlog":
                D = dict(D, result_label=RESULT_LABELS.get(D.get("result"), D.get("result")), at=e.get("created_at"))
                if D.get("result") in CLOSING:
                    V["cleared"][D.get("key")] = D
                else:
                    V["tries"][D.get("key")] = D
            elif e.get("kind") == "wreply" and e.get("status") == "done":
                V["sent_keys"][D.get("key")] = e.get("updated_at")
                ph = p10(D.get("phone"))
                if ph:
                    V["sent_phone"].setdefault((e.get("store"), ph), []).append(e.get("updated_at"))
            elif e.get("kind") == "ebay_action" and D.get("action") == "noreply" and D.get("msg_id"):
                V["noreply"][D["msg_id"]] = D.get("by") or e.get("created_by")
    except Exception as e:
        blog("vortex marks unreadable:", str(e)[:120])
    for a in tail_actions(400):   # texts this module sent (the Chekkit thread shows them under the account owner)
        if a.get("action") == "text" and a.get("ok") and p10(a.get("phone")):
            V["sent_phone"].setdefault((a.get("store"), p10(a["phone"])), []).append(a.get("at"))
    return V


def make_task(code, wkey, title, details, due, cc=None, kind=None):
    try:
        sec = secret()
        r = vx("POST", "/api/machine/entry", {"kind": "task", "store": code, "data": {"title": title[:140], "type": "other", "due": due, "details": details[:1500], "wkey": wkey,
                                                                                  "by_system": "Customers waiting", **({"cc": cc} if cc else {}), **({"ebay_kind": kind} if kind else {})}}, sec=sec)
        blog("task", code, wkey, "created" if r.get("created") else "already there")
        return True
    except Exception as e:
        blog("task create failed:", wkey, str(e)[:120])
        return False


def today_iso():
    return now_et().date().isoformat()


# ───────────────────────────────────────────────────────── sends (logged, every one)
def actlog(entry):
    entry["at"] = now_utc().isoformat()
    with open(os.path.join(WDIR, "actions.jsonl"), "a") as f:
        f.write(json.dumps(entry, default=str) + "\n")


def tail_actions(n):
    try:
        with open(os.path.join(WDIR, "actions.jsonl")) as f:
            return [json.loads(l) for l in f.readlines()[-n:] if l.strip()]
    except Exception:
        return []


def send_text(code, phone, name, body):
    """Chekkit POST /v1/messages — a text from the store's own number (same call as winback_texts.py)."""
    import chekkit_api as ck
    tok = ck.token(code)
    if not tok:
        return False, "no Chekkit token for %s" % code
    d = p10(phone)
    if not d:
        return False, "not a 10-digit phone number"
    payload = {"phone": "+1" + d, "message": body[:1500]}
    if name:
        payload["name"] = name
    req = urllib.request.Request("https://api.chekkit.io/v1/messages", data=json.dumps(payload).encode(), method="POST",
                                 headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json", "User-Agent": "ValleyPawnOps/1.0"})
    err = ""
    for _ in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return 200 <= r.status < 300, "sent (%d)" % r.status
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(int(e.headers.get("Retry-After") or 5))
                continue
            return False, "Chekkit said %d: %s" % (e.code, e.read().decode()[:160])
        except Exception as e:
            err = str(e)[:120]
            time.sleep(3)
    return False, err or "no answer from Chekkit"


STORE_ADDR = {v: k for k, v in STORE_MAIL.items()}


def send_email(code, to, subject, body):
    """An email from the store's own inbox (the five store accounts are in Apple Mail on this Mac). Same AppleScript and
    the same left-the-Outbox check as bin/goldilocks_mail.py; the From line is the store, not Goldilocks."""
    import tempfile
    import goldilocks_mail as gm
    addr = STORE_ADDR.get(code)
    if not addr or addr not in gm.mail_addresses():
        return False, "the %s store inbox is not a sending address in Apple Mail" % NAMES.get(code, code)
    if not re.match(r"^[^@\s,;]+@[^@\s,;]+\.[A-Za-z]{2,}$", to or ""):
        return False, "not an email address"
    bp = tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8")
    try:
        bp.write(body)
        bp.close()
        r = subprocess.run(["/usr/bin/osascript", "-", "Valley Pawn %s <%s>" % (NAMES[code], addr), subject[:200], bp.name, to, ""],
                           input=gm._SCRIPT, text=True, capture_output=True, timeout=180)
    finally:
        try:
            os.unlink(bp.name)
        except OSError:
            pass
    if r.returncode != 0 or "sent" not in r.stdout:
        return False, "Apple Mail could not send it: " + (r.stderr.strip() or r.stdout.strip())[:200]
    if not gm._left_outbox(subject[:200], wait=60):
        return False, "still in Mail's Outbox (the store mail account may need signing in again); it goes out by itself once that is fixed"
    return True, "sent from " + addr


def act(vxf, sec, log):
    """Replies typed in Vortex (kind=wreply, queued). Only texts are sent here; eBay replies are ebay_action entries
    handled by vortex_ebay.py. A reply is only sent to a phone number that is on that store's current list."""
    q = [e for e in vxf("GET", "/api/machine/queue", sec=sec).get("entries", []) if e.get("kind") == "wreply"]
    if not q:
        return 0
    last = jload(os.path.join(WDIR, "last.json"), {})
    for e in q:
        D, code = e.get("data") or {}, e.get("store")
        body = (D.get("body") or "").strip()
        known = {p10(i.get("phone")) for i in ((last.get("stores") or {}).get(code) or {}).get("items", []) if i.get("phone")}
        ok, res = False, ""
        if D.get("channel") == "email":
            emails = {(i.get("email") or "").lower() for i in ((last.get("stores") or {}).get(code) or {}).get("items", []) if i.get("ch") == "email"}
            if not body:
                res = "Nothing to send."
            elif (D.get("email") or "").lower() not in emails:
                res = "That email is no longer on the waiting list (it may have been answered already)."
            else:
                subj = (D.get("subject") or "your message to Valley Pawn").strip()
                ok, res = send_email(code, D.get("email"), subj if subj.lower().startswith("re:") else "Re: " + subj, body)
            actlog({"action": "email", "store": code, "entry": e["id"], "key": D.get("key"), "email": D.get("email"), "body": body, "by": D.get("employee") or e.get("created_by"), "ok": ok, "result": res})
            try:
                vxf("POST", "/api/machine/update", {"id": e["id"], "status": "done" if ok else "failed", "data": {"result": "Sent from the store inbox" if ok else res}}, sec=sec)
            except Exception as ex:
                log("waiting reply update failed:", ex)
            log("waiting email reply", code, "sent" if ok else "FAILED: " + res)
            continue
        if D.get("channel") != "text":
            res = "This channel cannot be sent from Vortex yet."
        elif not body:
            res = "Nothing to send."
        elif p10(D.get("phone")) not in known:
            res = "That number is no longer on the waiting list (it may have been answered already)."
        else:
            ok, res = send_text(code, D.get("phone"), D.get("name"), body)
        actlog({"action": "text", "store": code, "entry": e["id"], "key": D.get("key"), "phone": D.get("phone"), "body": body, "by": D.get("employee") or e.get("created_by"), "ok": ok, "result": res})
        try:
            vxf("POST", "/api/machine/update", {"id": e["id"], "status": "done" if ok else "failed", "data": {"result": "Sent as a text from the store number" if ok else res}}, sec=sec)
        except Exception as ex:
            log("waiting reply update failed:", ex)
        log("waiting reply", code, "sent" if ok else "FAILED: " + res)
    return len(q)


# ───────────────────────────────────────────────────────── build + push
SOURCES = (("ebay", 10), ("texts", 10), ("calls", 5), ("reviews", 60), ("mail", 15))


def build(force=False, dry=False, only=None):
    C = cfg()
    st = jload(os.path.join(WDIR, "state.json"), {})
    cache = jload(os.path.join(WDIR, "cache.json"), {})
    parts = jload(os.path.join(WDIR, "parts.json"), {})
    sec = secret()
    V = vortex_marks(sec)
    due = lambda k, mins: force or time.time() - st.get("t_" + k, 0) >= mins * 60 - 20
    calls_by_phone = None
    for key, mins in SOURCES:
        if only and key not in only:
            continue
        if not due(key, mins):
            continue
        t0 = time.time()
        try:
            if key == "ebay":
                res = ebay_build(C, cache, st, V, dry)
            elif key == "texts":
                if calls_by_phone is None:
                    calls_by_phone = zoom_calls_by_phone(C["text_window_days"])
                res = texts_build(C, cache, st, V, calls_by_phone)
            elif key == "calls":
                res = calls_build(V)
            elif key == "reviews":
                res = reviews_build(C)
            else:
                res = {} if now_et().hour < 6 else mail_build(C, V, cache)
            old = parts.get(key) or {}
            for code, _ in STORES:      # a store that failed keeps its last good list
                if "items" not in (res.get(code) or {}):
                    if old.get(code) and "items" in old[code]:
                        res[code] = dict(old[code], stale=True, error=(res.get(code) or {}).get("error"))
            parts[key] = res
            st["t_" + key] = time.time()
            st["at_" + key] = now_et().isoformat(timespec="seconds")
            blog("%s: %s (%.0fs)" % (key, {c: len((res.get(c) or {}).get("items") or []) for c, _ in STORES}, time.time() - t0))
        except Exception as e:
            st["t_" + key] = time.time() - mins * 60 + 180
            blog(key, "FAILED:", type(e).__name__, str(e)[:200])
    order = {k: i for i, k in enumerate(["ebay_case", "ebay_return", "call", "text", "webchat", "facebook", "instagram", "google", "ebay_msg", "ebay_offer", "ebay_ship", "email", "review"])}
    out = {"built": now_et().isoformat(timespec="seconds"), "at": {k: st.get("at_" + k) for k, _ in SOURCES}, "stores": {},
           "auto_offer": {"live": auto_offer_live_stores(C, st), "started": C["auto_offer"].get("started")}}
    for code, _ in STORES:
        items, excl, errs = [], [], {}
        for key, _m in SOURCES:
            p = (parts.get(key) or {}).get(code) or {}
            for i in p.get("items") or []:
                i = dict(i)
                i["over"] = False if i.get("soft") else bool(pts(i.get("deadline")) and now_utc() > pts(i["deadline"]))
                if V["cleared"].get(i["id"]) and i["ch"] not in ("ebay_offer", "ebay_ship"):
                    cl = V["cleared"][i["id"]]
                    excl.append({"who": i["who"], "what": i["what"][:160], "when": i["since"], "why": "cleared in Vortex by %s: %s" % (cl.get("employee") or "the store", cl.get("result_label") or ""), "ch": i["ch"]})
                    continue
                items.append(i)
            excl += p.get("excluded") or []
            if p.get("error"):
                errs[key] = p["error"]
        items.sort(key=lambda i: i["since"])
        by = {}
        for i in items:
            by[i["ch"]] = by.get(i["ch"], 0) + 1
        out["stores"][code] = {"items": items, "by": by, "n": len(items), "over": sum(1 for i in items if i["over"]),
                               "excluded": sorted(excl, key=lambda x: str(x.get("when") or ""), reverse=True)[:80], "errors": errs,
                               "seller": ((parts.get("ebay") or {}).get(code) or {}).get("seller") or {}}
    if dry:
        jsave(os.path.join(WDIR, "cache.json"), cache)
        print(json.dumps({c: {"n": s["n"], "by": s["by"], "over": s["over"], "errors": s["errors"]} for c, s in out["stores"].items()}, indent=1))
        for c, s in out["stores"].items():
            for i in s["items"]:
                print("  %s %-11s %-22s %s | %s%s" % (c, i["ch"], i["who"][:22], i["since"][5:16], i["what"][:110], "  [OVER]" if i["over"] else ""))
            for x in s["excluded"][:60]:
                print("  %s (not counted) %-10s %-20s %s | %s  <- %s" % (c, x.get("ch"), str(x.get("who"))[:20], str(x.get("when"))[5:16], str(x.get("what"))[:70], x.get("why")))
        return out
    jsave(os.path.join(WDIR, "parts.json"), parts)
    jsave(os.path.join(WDIR, "cache.json"), cache)
    jsave(os.path.join(WDIR, "state.json"), st)
    jsave(os.path.join(WDIR, "last.json"), out)
    jsave(os.path.join(WDIR, "excluded.json"), {c: s["excluded"] for c, s in out["stores"].items()})
    h = hashlib.sha256(json.dumps(out["stores"], sort_keys=True, default=str).encode()).hexdigest()
    if h != st.get("hash") or time.time() - st.get("t_push", 0) > 900:
        vx("POST", "/api/ingest", {"parts": {"waiting": out}}, sec=sec)
        st["hash"], st["t_push"] = h, time.time()
        jsave(os.path.join(WDIR, "state.json"), st)
    snap_day(out)
    return out


def snap_day(out):
    """One small line per build for the weekly audit: how many were waiting / past deadline, per store per channel."""
    try:
        p = os.path.join(WDIR, "history_%s.jsonl" % now_et().strftime("%Y-%m"))
        row = {"at": out["built"], "stores": {c: {"n": s["n"], "over": s["over"], "by": s["by"]} for c, s in out["stores"].items()}}
        with open(p, "a") as f:
            f.write(json.dumps(row) + "\n")
    except OSError:
        pass


def ebay_waiting_ids(code, max_age_min=45):
    """The eBay message ids (newest message of each waiting conversation) on the current list for one store, or None
    when the list is stale or the eBay part failed — so bin/ebay_inbox_alert.py reports the same conversations (one number)."""
    last = jload(os.path.join(WDIR, "last.json"), {})
    b = pts(last.get("built"))
    X = (last.get("stores") or {}).get(code)
    if not b or not X or (now_utc() - b).total_seconds() > max_age_min * 60 or (X.get("errors") or {}).get("ebay"):
        return None
    return {i["act"]["msg_id"] for i in X.get("items") or [] if i.get("ch") == "ebay_msg" and (i.get("act") or {}).get("msg_id")} | \
           {i["id"].split(":", 2)[2] for i in X.get("items") or [] if i.get("ch") == "ebay_msg"}


# ───────────────────────────────────────────────────────── called by vortex_live.py every 60 s
def run(vxf, sec, log, st=None):
    try:
        act(vxf, sec, log)
    except Exception as e:
        log("waiting replies:", type(e).__name__, str(e)[:160])
    C = cfg()
    mark = os.path.join(WDIR, ".last_spawn")
    try:
        age = time.time() - os.path.getmtime(mark)
    except OSError:
        age = 1e9
    if age < C.get("build_minutes", 5) * 60 - 5:
        return
    open(mark, "w").write(str(time.time()))
    lf = open(os.path.join(WDIR, "spawn.log"), "a")
    subprocess.Popen([sys.executable or "/usr/bin/python3", os.path.abspath(__file__), "--build"], stdout=lf, stderr=subprocess.STDOUT, start_new_session=True, cwd=HERE)


def locked_build(force, dry, only=None):
    lock = os.path.join(WDIR, ".build.lock")
    try:
        if os.path.isdir(lock) and time.time() - os.path.getmtime(lock) > 25 * 60:
            os.rmdir(lock)
        os.mkdir(lock)
    except OSError:
        print("another build is running")
        return 0
    try:
        build(force=force, dry=dry, only=only)
    finally:
        try:
            os.rmdir(lock)
        except OSError:
            pass
    return 0


# ───────────────────────────────────────────────────────── weekly audit feed (eBay rows per store)
def week_rows(monday):
    start = dt.datetime.combine(monday, dt.time(0), ET)
    end = start + dt.timedelta(days=7)
    log_ = jload(os.path.join(WDIR, "ebay_conv_log.json"), {})
    st = jload(os.path.join(WDIR, "state.json"), {})
    last = jload(os.path.join(VSTATE, "ebay_last.json"), {})
    acts = tail_actions(100000)
    vacts = []
    try:
        with open(os.path.join(VSTATE, "ebay_actions.jsonl")) as f:
            vacts = [json.loads(l) for l in f if l.strip()]
    except Exception:
        pass
    out = {"week": monday.isoformat(), "built": now_et().isoformat(timespec="seconds"), "stores": {}, "unanswered": []}
    ship = {}
    try:        # late shipment rate, straight from eBay's order list: paid in the week, shipped after the ship-by time (or still unshipped past it)
        ve = ebay_load()
        for code, name in STORES:
            n = late = 0
            for o in ve.orders(ve.TOKS[name.lower()], 40):
                paid = pts(ve.T(o, "PaidTime") or "")
                if not paid or not (start <= paid.astimezone(ET) < end) or (ve.T(o, "CancelStatus", "") or "").lower().startswith("cancelcomplete"):
                    continue
                svc = ve.TT(o, "ShippingService")
                if svc and all(ve.PICKUP_RE.search(x) for x in svc):
                    continue
                hb = [x for x in (pts(x) for x in ve.TT(o, "HandleByTime")) if x]
                shipped = pts(ve.T(o, "ShippedTime") or "")
                n += 1
                if hb and ((shipped and shipped > min(hb)) or (not shipped and now_utc() > min(hb))):
                    late += 1
            ship[code] = {"orders": n, "late": late, "rate": round(late / n, 3) if n else None}
    except Exception as e:
        blog("week: order list unavailable:", str(e)[:100])
    for code, name in STORES:
        rows = [r for r in log_.values() if r["store"] == code and pts(r.get("received")) and start <= pts(r["received"]).astimezone(ET) < end
                and r.get("closed") not in ("no_request",)]
        asked = [r for r in rows if r.get("was_open") or r.get("closed") in ("store", "auto_offer", "cleared")]
        hrs = []
        for r in asked:
            a, b = pts(r.get("received")), pts(r.get("answered_at"))
            if a and b and r.get("closed") in ("store", "auto_offer"):
                hrs.append((b - a).total_seconds() / 3600)
        hrs.sort()
        still = [r for r in asked if not r.get("closed")]
        cases = [c for c in (st.get("cases") or {}).values() if c["store"] == code and pts(c.get("opened") or c.get("first_seen")) and start <= pts(c.get("opened") or c.get("first_seen")).astimezone(ET) < end]
        inwk = lambda a: pts(a.get("at")) and start <= pts(a["at"]).astimezone(ET) < end
        S = (last.get("stores") or {}).get(code) or {}
        out["stores"][code] = {
            "messages_received": len(asked), "answered_within_24h": sum(1 for h in hrs if h <= 24), "median_hours_to_reply": round(hrs[len(hrs) // 2], 1) if hrs else None,
            "still_waiting_at_week_end": len(still), "auto_offer_replies": sum(1 for a in acts if a.get("action") == "auto_offer_reply" and a.get("store") == code and a.get("live") and a.get("ok") and inwk(a)),
            "offers_answered": sum(1 for a in vacts if a.get("action") == "offer" and a.get("store") == code and a.get("ack") in ("Success", "Warning") and inwk(a)),
            "offers_expired": len([k for k, v in (st.get("offers_seen") or {}).items() if k.startswith(code + "|") and v.get("expired") and pts(v.get("expires")) and start <= pts(v["expires"]).astimezone(ET) < end]),
            "returns_opened": sum(1 for c in cases if c.get("type") == "return"), "cases_opened": sum(1 for c in cases if c.get("type") == "case"),
            "cases_escalated_to_ebay": sum(1 for c in cases if c.get("sub") == "case"), "cases_closed_by_ebay_support": sum(1 for c in cases if c.get("closed") and re.search(r"final decision|closed with a refund|CS_CLOSED", str(c.get("state") or ""), re.I)),
            "orders_paid_in_week": (ship.get(code) or {}).get("orders"), "shipped_late": (ship.get(code) or {}).get("late"), "late_shipment_rate": (ship.get(code) or {}).get("rate"),
            "orders_to_ship_now": len(S.get("to_ship") or []), "late_now": sum(1 for o in S.get("to_ship") or [] if o.get("late")),
            "seller_level": (S.get("seller") or {}).get("level"), "below_standard_on": (S.get("seller") or {}).get("below") or []}
        for r in still:
            out["unanswered"].append({"store": code, "who": r["buyer"], "item": r.get("title"), "when": r.get("received"), "kind": r.get("kind")})
    p = os.path.join(WDIR, "ebay_week_%s.json" % monday.isoformat())
    jsave(p, out)
    print(json.dumps(out, indent=1))
    return out


# ───────────────────────────────────────────────────────── probes (read only)
def probe(what, store):
    codes = [store] if store else [c for c, _ in STORES]
    if what == "ebay":
        ve = ebay_load()
        for code in codes:
            tok = ve.TOKS[NAMES[code].lower()]
            h = ebay_headers(ve, tok, 14)
            try:
                s = ebay_headers(ve, tok, 14, folder=1)
            except Exception as e:
                s = []
                print("sent folder:", e)
            print(code, "inbox headers", len(h), "sent headers", len(s))
            for x in s[:6]:
                print("   SENT", x)
    elif what == "returns":
        ve = ebay_load()
        for code in codes:
            tok = ve.TOKS[NAMES[code].lower()]
            for path in ("return/search?limit=5", "inquiry/search?limit=5", "casemanagement/search?limit=5"):
                try:
                    d = postorder(tok, path)
                    print(code, path, "->", json.dumps(d)[:900])
                except urllib.error.HTTPError as e:
                    print(code, path, "-> HTTP", e.code, e.read().decode()[:300])
                except Exception as e:
                    print(code, path, "->", type(e).__name__, str(e)[:200])
    elif what == "texts":
        import chekkit_api as ck
        for code in codes:
            b = ck.get(code, "/v1/conversations?limit=3")
            for c in b.get("conversations") or []:
                c2 = dict(c)
                print(code, "CONV keys", sorted(c2.keys()))
                print("   ", json.dumps(c2)[:700])
                ms = ck.messages(code, c.get("id"))
                if ms:
                    print("    MSG keys", sorted(ms[-1].keys()), json.dumps(ms[-1])[:500])
                break
    elif what == "reviews":
        import chekkit_api as ck
        for code in codes:
            for plat in ("google", "facebook"):
                b = ck.get(code, "/v1/reviews?platform=%s&unanswered=true&limit=2" % plat)
                rs = b.get("reviews") or []
                print(code, plat, len(rs), "hasMore", b.get("hasMore"), json.dumps(rs[:1])[:700])
                time.sleep(1.1)
    elif what == "mail":
        r = mail_build(cfg(), {"cleared": {}})
        for code, o in r.items():
            print(code, "waiting", len(o["items"]), "not counted", len(o["excluded"]))
            for i in o["items"]:
                print("   ", i["since"][:16], i["who"][:30], "|", i["what"][:100])
            for x in o["excluded"]:
                print("    (not counted)", str(x["when"])[:16], x["who"][:30], "|", x["what"][:60], "<-", x["why"])
    return 0


def main(a):
    if "--build" in a:
        only = None
        if "--only" in a:
            only = a[a.index("--only") + 1].split(",")
        return locked_build("--force" in a, "--dry" in a, only)
    if "--act" in a:
        sec = secret()
        return act(vx, sec, blog) and 0
    if "--probe" in a:
        i = a.index("--probe")
        return probe(a[i + 1], a[i + 2] if len(a) > i + 2 else None)
    if "--week" in a:
        week_rows(dt.date.fromisoformat(a[a.index("--week") + 1]))
        return 0
    if "--test-email" in a:
        i = a.index("--test-email")
        code, to, subj, body = a[i + 1], a[i + 2], a[i + 3], a[i + 4]
        ok, res = send_email(code, to, subj, body)
        actlog({"action": "email", "store": code, "email": to, "subject": subj, "body": body, "by": "test (Fleet MGMT build 12/22)", "ok": ok, "result": res, "test": True})
        print("ok" if ok else "FAILED", res)
        return 0 if ok else 1
    if "--test-text" in a:
        i = a.index("--test-text")
        code, phone, body = a[i + 1], a[i + 2], a[i + 3]
        ok, res = send_text(code, phone, None, body)
        actlog({"action": "text", "store": code, "phone": phone, "body": body, "by": "test (Fleet MGMT build 12/22)", "ok": ok, "result": res, "test": True})
        print("ok" if ok else "FAILED", res)
        return 0 if ok else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
