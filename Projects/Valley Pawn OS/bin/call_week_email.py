#!/usr/bin/env python3
"""call_week_email.py — Weekly Call Review email to Joshua (native, added 2026-11-29, additive).

Joshua 2026-11-29: "a weekly email showing me the results of the calls in the stores, specifically policy breaks and
customer service issues, and then also a synopsis of Preston's calls, data and content."

Runs Monday after the two existing reports and reads only their saved results (never calls Zoom, never re-grades):
  Call Analysis/week_<mon>/review_native.json, stats_native.json     (Phone & Text Review, 02:30)
  Call Analysis/week_<mon>/preston/<id>.json, preston_phone_history.json (Preston Phone Brief, 06:00)
Sends ONE email (Apple Mail, from jdavis@fcfpawn.com to jdavis@fcfpawn.com) with both PDFs attached.
Counts are computed here; Claude only writes the plain-English lines from the graded rows it is given.

  call_week_email.py                     last Mon–Sun (waits until both reports exist; exits 0 otherwise)
  call_week_email.py --since 2026-11-16 --until 2026-11-22 [--render]   build; --render prints instead of sending
Idempotent: week_<mon>/_emailed.json marks a sent week.
"""
import argparse, collections, datetime as dt, glob, json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import call_week_grade as cwg

ET, CA, FLEET, OS_DIR = cwg.ET, cwg.CA, cwg.FLEET, cwg.OS_DIR
TASK = "weekly-call-email"
TO = "jdavis@fcfpawn.com"
STORES, NAMES = cwg.STORES, cwg.NAMES
POLICY = ["unverified caller given loan/account/collateral details", "firearm details confirmed to unverified caller",
          "past-due loan handled against policy", "wrong or made-up policy/hours", "price quote given by phone without seeing the item",
          "FFL/background-check handling issues", "customer told to use the app instead of being helped"]
SERVICE = ["customer complaint or angry customer", "customer complaint", "long hold", "lost sale due to our process", "promised callback",
           "gossip or inappropriate talk on the line", "staff badmouthing company/coworkers/management", "personal call on store line"]
SHORT = {"unverified caller given loan/account/collateral details": "Account details without full ID check",
         "firearm details confirmed to unverified caller": "Firearm confirmed to unverified caller",
         "past-due loan handled against policy": "Past-due loan handled against policy",
         "wrong or made-up policy/hours": "Wrong policy or hours given",
         "price quote given by phone without seeing the item": "Price quoted without seeing item",
         "FFL/background-check handling issues": "FFL / background-check handling",
         "customer told to use the app instead of being helped": "Pushed to app instead of helped",
         "customer complaint or angry customer": "Customer complaint / angry customer", "customer complaint": "Customer complaint / angry customer",
         "long hold": "Long hold", "lost sale due to our process": "Lost sale (no name and number, etc.)",
         "promised callback": "Promised a callback", "gossip or inappropriate talk on the line": "Gossip / inappropriate talk",
         "staff badmouthing company/coworkers/management": "Staff badmouthing", "personal call on store line": "Personal call on store line"}


def log(m):
    print(dt.datetime.now(ET).strftime("%H:%M:%S"), m, flush=True)


def ledger(sentence):
    with open(os.path.join(FLEET, "FAILURE_LEDGER.md"), "a") as f:
        f.write("| %s (native) | %s | %s | NEEDS_HUMAN: no | OPEN |\n" % (dt.datetime.now(ET).strftime("%Y-%m-%d %H:%M ET"), TASK, sentence))


def flags(r):
    return [f for f in (r.get("flags") or [])]


# ---------------------------------------------------------------- stores
def store_numbers(rows):
    cust = [r for r in rows if r.get("type") == "customer" and r.get("store") in STORES]
    T = {s: collections.Counter() for s in STORES}
    for r in cust:
        s = r["store"]; fl = flags(r)
        T[s]["calls"] += 1
        if any(f in POLICY for f in fl): T[s]["policy"] += 1
        if any(f in SERVICE for f in fl) or (r.get("service_rating") or 5) <= 2: T[s]["service"] += 1
        if "excellent handling worth praising" in fl: T[s]["praise"] += 1
        if r.get("service_rating"):
            T[s]["rsum"] += r["service_rating"]; T[s]["rn"] += 1
    by_flag = collections.Counter()
    for r in cust:
        for f in set(SHORT.get(f, f) for f in flags(r) if f in POLICY + SERVICE):
            by_flag[f] += 1
    return cust, T, by_flag


def store_lines(cust, since, until):
    pick = [r for r in cust if any(f in POLICY + SERVICE for f in flags(r)) or (r.get("service_rating") or 5) <= 2
            or "excellent handling worth praising" in flags(r)]
    rows = [{"store": NAMES[r["store"]], "time": r.get("time"), "staff": r.get("staff_name", ""), "flags": flags(r),
             "rating": r.get("service_rating"), "summary": r.get("summary", ""), "quote": r.get("quote", "")} for r in pick]
    prompt = ("Valley Pawn store calls, week %s to %s. These are graded customer calls that broke policy, had a service problem, "
              "or deserve praise:\n%s\n\nReturn JSON with keys:\n"
              "policy: up to 8 strings — the most serious policy breaks first (ID/firearm/past-due before minor ones). Each one line: "
              "'Store — Staff (or \"staff\") — Day: what happened' and, if useful, a short quote in quotes.\n"
              "service: up to 6 strings — the worst customer-service moments, same format.\n"
              "praise: up to 3 strings — calls worth praising, same format.\n"
              "patterns: up to 3 strings — a pattern across calls (e.g. one store or person repeating the same break), with counts from the data.\n"
              "Plain words. Use only the data given; never invent names, counts or quotes.") % (since, until, json.dumps(rows))
    return ask(prompt)


# ---------------------------------------------------------------- preston
def preston(d, since):
    hist = []
    try:
        hist = json.load(open(os.path.join(CA, "preston_phone_history.json")))
    except Exception:
        pass
    tw = next((h for h in hist if h["week"] == since.isoformat()), None)
    prior = [h for h in hist if h["week"] < since.isoformat()][-4:]
    tags = []
    for f in glob.glob(os.path.join(d, "preston", "*.json")):
        if os.path.basename(f).startswith("_"):
            continue
        try:
            tags.append(json.load(open(f)))
        except Exception:
            pass
    talk = [t for t in tags if t.get("who") != "voicemail or no conversation"]
    staff = [t for t in talk if t.get("who") == "store staff"]
    P = {"week": tw, "last": prior[-1] if prior else None,
         "avg4": round(sum(h["minutes"] for h in prior) / len(prior)) if prior else None,
         "staff": len(staff), "could": sum(1 for t in staff if t.get("store_could_handle")),
         "hiring": sum(1 for t in talk if t.get("topic") == "hiring interview"),
         "topics": collections.Counter(t.get("topic") for t in talk).most_common(5),
         "callers": collections.Counter((t.get("name") or "unnamed") for t in staff).most_common(4)}
    calls = [{k: t.get(k) for k in ("who", "name", "store", "topic", "gist", "store_could_handle", "what_would_let_them", "service_issue")} for t in talk]
    prompt = ("Preston Peters (Market Manager) phone calls, week starting %s, already tagged:\n%s\n\n"
              "EXACT COUNTS (use these): %s\n\nReturn JSON with keys:\n"
              "synopsis: 3-4 strings — what Preston and the team actually talked about this week, with names and stores.\n"
              "offload: up to 4 strings — repeat questions the stores could have answered without him, each with the specific fix.\n"
              "service: up to 3 strings — customer-service problems at the stores that came up in these calls (empty list if none).\n"
              "Plain words, one line each. Use only the data given.") % (
        since, json.dumps(calls), json.dumps({k: P[k] for k in ("staff", "could", "hiring")}))
    return P, (ask(prompt) if talk else {"synopsis": [], "offload": [], "service": []})


def ask(prompt):
    sysmsg = "You write a short weekly email for the CEO of Valley Pawn (5 Virginia pawn stores). Return JSON only."
    for _ in range(2):
        try:
            txt, _stop, _n = cwg._ask_meta(prompt, sysmsg, 12000)
            return json.loads(re.search(r"\{.*\}", txt, re.S).group(0), strict=False)
        except Exception as e:
            log("ask failed: %s" % e)
    return None


# ---------------------------------------------------------------- email
def body_text(since, until, T, by_flag, st, S, P, PN, TX=None, lead=None):
    L = []
    if lead:
        L += [lead, ""]
    tot = collections.Counter()
    for s in STORES:
        tot.update(T[s])
    L.append("WEEKLY CALL REVIEW — %s to %s" % (since.strftime("%b %d"), until.strftime("%b %d")))
    L.append("")
    L.append("STORES — %d customer calls graded: %d with a policy break, %d with a service problem." % (tot["calls"], tot["policy"], tot["service"]))
    L.append("")
    for s in STORES:
        t = T[s]; ss = st.get(s, {}) if isinstance(st, dict) else {}
        # 2026-12-22: "missed" here is the store-side miss only (rang out). Quick hang-ups and calls that left the
        # phones within seconds are not charged to the store (call_week_grade.py "3. stats"). Older weeks' stats files
        # have no miss_rang; they fall back to the old all-in figure.
        miss = cwg.pct(ss.get("miss_rang", ss.get("miss_open", 0)) or 0, ss.get("in_open", 0)) if ss.get("in_open") else "–"
        rating = ("%.1f" % (t["rsum"] / t["rn"])) if t["rn"] else "–"
        L.append("%s — %d calls · %d policy breaks · %d service problems · rang out unanswered while open %s · rating %s/5" % (
            NAMES[s], t["calls"], t["policy"], t["service"], miss, rating))
    if isinstance(st, dict) and any("miss_rang" in (st.get(s) or {}) for s in STORES):
        g = lambda s, k: (st.get(s) or {}).get(k) or 0
        L.append("")
        L.append("MISSED CALLS AND TEXTS (%s)" % " / ".join(NAMES[s] for s in STORES))
        for label, k in (("Logged as missed", "miss_open"), ("  caller hung up quickly", "miss_quick"), ("  sent to overflow within seconds", "miss_overflow"),
                         ("  rang out (store-side miss)", "miss_rang"), ("Rang out while on another call", "rang_busy"),
                         ("Store-side missed callers", "missed_callers"), ("  reached same day", "reach_same_day"), ("  reached later", "reach_later"),
                         ("  never reached", "reach_never")):
            L.append("%s: %s" % (label, " / ".join(str(g(s, k)) for s in STORES)))
        if TX:
            L.append("Text threads truly unanswered: %s" % " / ".join(str((TX.get(s) or {}).get("unanswered_threads", "–")) for s in STORES))
            for s in STORES:
                for r in (TX.get(s) or {}).get("unanswered", []):
                    L.append("  %s %s, customer %s: %s — %s" % (NAMES[s], r.get("time"), r.get("customer"), (r.get("message") or "")[:120],
                                                          ("closed by %s with no reply" % r["closed_by"]) if r.get("closed_by") else "still open, no reply"))
    L.append("")
    L.append("Most common:")
    for f, n in by_flag.most_common(6):
        L.append("  %d  %s" % (n, f))
    for head, key in (("POLICY BREAKS", "policy"), ("CUSTOMER SERVICE", "service"), ("PATTERNS", "patterns"), ("WORTH PRAISING", "praise")):
        items = (S or {}).get(key) or []
        if items:
            L.append(""); L.append(head)
            L += ["• " + str(i) for i in items]
    L.append(""); L.append("—" * 30); L.append("")
    w = P.get("week") or {"calls": 0, "minutes": 0}
    L.append("PRESTON — %d calls, %d minutes on the phone (last week %s, 4-week average %s)." % (
        w["calls"], w["minutes"], ("%d" % P["last"]["minutes"]) if P.get("last") else "–", ("%d" % P["avg4"]) if P.get("avg4") is not None else "–"))
    L.append("%d store-staff calls, %d of them the store could have handled itself. %d hiring interviews." % (P["staff"], P["could"], P["hiring"]))
    if P["topics"]:
        L.append("Topics: " + ", ".join("%s %d" % (k, v) for k, v in P["topics"]))
    if P["callers"]:
        L.append("Called him most: " + ", ".join("%s %d" % (k, v) for k, v in P["callers"]))
    for head, key in (("What they talked about", "synopsis"), ("Could have been handled without Preston", "offload"),
                      ("Customer-service issues from his calls", "service")):
        items = (PN or {}).get(key) or []
        if items:
            L.append(""); L.append(head)
            L += ["• " + str(i) for i in items]
    L.append("")
    L.append("Full detail in the two attached PDFs (also in Drive › Call Reviews). Quotes are from machine transcripts; play the recording in Zoom before acting.")
    return "\n".join(L)


def send(subject, body, attachments):
    script = '''on run argv
  set theSubject to item 1 of argv
  set theBodyPath to item 2 of argv
  set theBody to read (POSIX file theBodyPath) as «class utf8»
  tell application "Mail"
    set msg to make new outgoing message with properties {subject:theSubject, content:theBody & return & return, sender:"jdavis@fcfpawn.com", visible:false}
    tell msg
      make new to recipient at end of to recipients with properties {address:"%s"}
      repeat with i from 3 to count of argv
        make new attachment with properties {file name:(POSIX file (item i of argv) as alias)} at after the last paragraph
      end repeat
    end tell
    delay 3
    send msg
  end tell
end run''' % TO
    bp = tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8")
    bp.write(body); bp.close()
    r = subprocess.run(["/usr/bin/osascript", "-", subject, bp.name] + attachments, input=script, text=True, capture_output=True, timeout=180)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip()[:300])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since"); ap.add_argument("--until"); ap.add_argument("--render", action="store_true"); ap.add_argument("--force", action="store_true")
    ap.add_argument("--corrected", metavar="NOTE", help="send the week again as a CORRECTED edition (subject says so, NOTE leads the email); sent once per day at most")
    a = ap.parse_args()
    since, until = (dt.date.fromisoformat(a.since), dt.date.fromisoformat(a.until)) if a.since and a.until else cwg.last_week()
    d = os.path.join(CA, "week_%s" % since.isoformat())
    mark = os.path.join(d, "_emailed.json")
    if a.corrected:
        mark = os.path.join(d, "_emailed_corrected_%s.json" % dt.datetime.now(ET).strftime("%Y%m%d"))
    if os.path.exists(mark) and not (a.render or a.force):
        log("already emailed %s" % since); return 0
    tag = "%s_%s" % (since.strftime("%b%d"), until.strftime("%b%d"))
    store_pdf = os.path.join(d, "Phone_Text_Review_By_Store_%s.pdf" % tag)
    pres_pdf = os.path.join(d, "Preston_Phone_Brief_%s.pdf" % tag)
    ready = os.path.exists(os.path.join(d, "review_native.json")) and os.path.exists(store_pdf) and os.path.exists(pres_pdf)
    if not ready:
        log("reports for %s not ready yet" % since)
        if dt.datetime.now(ET).hour >= 15 and not a.render:
            ledger("The weekly call review email for the week of %s was not sent: the phone reports were not finished by 3 PM." % since)
        return 0
    rows = json.load(open(os.path.join(d, "review_native.json")))
    try:
        st = json.load(open(os.path.join(d, "stats_native.json")))
    except Exception:
        st = {}
    cust, T, by_flag = store_numbers(rows)
    S = store_lines(cust, since, until)
    P, PN = preston(d, since)
    if S is None or PN is None:
        if not a.render:
            ledger("The weekly call review email for the week of %s was held: the summary could not be written." % since)
        log("held: summary failed"); return 0
    try:
        TX = json.load(open(os.path.join(d, "texts_native.json")))
    except Exception:
        TX = None
    body = body_text(since, until, T, by_flag, st, S, P, PN, TX, ("CORRECTED EDITION. " + a.corrected) if a.corrected else None)
    subject = ("CORRECTED: " if a.corrected else "") + "Weekly Call Review — %s to %s" % (since.strftime("%b %d"), until.strftime("%b %d"))
    open(os.path.join(d, "Weekly_Call_Review_Email_%s%s.txt" % (tag, "_CORRECTED" if a.corrected else "")), "w").write(subject + "\n\n" + body)
    if a.render:
        print(subject); print(body); return 0
    send(subject, body, [store_pdf, pres_pdf])
    json.dump({"since": since.isoformat(), "to": TO, "at": dt.datetime.now(ET).isoformat(timespec="seconds")}, open(mark, "w"), indent=1)
    with open(os.path.join(OS_DIR, "CHANGELOG.md"), "r+") as f:
        b = f.read(); f.seek(0)
        f.write("## %s (weekly call review email, native)\n\n- weekly-call-email: %s–%s emailed to %s with both PDFs%s\n\n%s" % (
            dt.datetime.now(ET).strftime("%Y-%m-%d"), since, until, TO, " (CORRECTED edition)" if a.corrected else "", b))
    log("sent %s" % subject)
    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
