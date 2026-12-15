#!/usr/bin/env python3
"""schedule_check.py — weekly store-schedule reminders + check (built 2026-12-14 for Joshua).

Native agent com.valleypawn.schedule-check (wrapper bin/schedule_check.sh). No Claude at run time.
Rule (Joshua 12/7): each store manager publishes NEXT week's schedule in Gusto by close Thursday (weeks start Monday).

MODES
  --remind     Thu 8:42 AM  Slack DM (VP OPS bot) to all 5 store managers: build + publish next week by close today.
  --followup   Thu 6:05 PM  reads Gusto; Slack DM ONLY to managers whose store is not done (says what is missing).
  --report     Fri 8:05 AM  reads Gusto; ONE text to Joshua (804) 930-4221: who is not done + scheduled overtime.
  --render     reads Gusto and prints the result; sends nothing (tests).
  --no-send    with any mode: print the messages, send nothing.

GUSTO  read-only, in the shared automation Chrome profile (pw-vp via vp_browser.py), the same profile that
       gusto-session-keeper keeps signed in with its own Keychain password + text code. If Gusto shows a sign-in page,
       this runs gusto_session_keeper.py once and retries. Never touches Joshua's Chrome; never needs his Touch ID.
NOT DONE (next week)  nothing scheduled / any DRAFT shifts left unpublished / an open day with 0 scheduled hours.
       Open days: Mon-Sat (Lexington Mon, Tue, Thu, Fri, Sat). Christmas Day and New Year's Day ignored.
FAILURE  Gusto unreadable -> followup sends nothing; report texts Joshua one plain line. One FAILURE_LEDGER row. No Slack
       posts to channels, ever. State: fleet/state/schedule-check/  Log: ~/Library/Logs/valleypawn/schedule-check.log
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys
import time

AGENT = "schedule-check"
HOME = os.path.expanduser("~")
OS_DIR = os.path.join(HOME, "Documents/Claude/Projects/Valley Pawn OS")
BIN = os.path.join(OS_DIR, "bin")
STATE = os.path.join(OS_DIR, "fleet/state", AGENT)
LEDGER = os.path.join(OS_DIR, "fleet/FAILURE_LEDGER.md")
LOG = os.path.join(HOME, "Library/Logs/valleypawn", AGENT + ".log")
sys.path.insert(0, BIN)

JOSHUA_PHONE = "+18049304221"
JOSHUA_SLACK = "U03BB52MDSA"
URL = "https://app.gusto.com/payroll_admin/scheduling/schedule/manage/%s?selectedDate=%s"
# store, schedule group id, manager, manager Slack id, open weekdays (Mon=0)
STORES = [
    ("Culpeper", "d11421e2-87e6-4c26-b437-22f958ee831b", "Sandi Cole", "U04C5DL5EKH", [0, 1, 2, 3, 4, 5]),
    ("Waynesboro", "32d86445-efca-4583-97bb-b2faac0b6aed", "Chadd McClintic", "U04U136MF6V", [0, 1, 2, 3, 4, 5]),
    ("Harrisonburg", "13e30b93-b193-4a40-ad9c-796e609d370e", "Walker Tapley", "U09UTFT4P7X", [0, 1, 2, 3, 4, 5]),
    ("Lexington", "69486297-7a22-438d-b2bc-2fcb22d26820", "Uriah Tiglao", "U09H9ES2LKA", [0, 1, 3, 4, 5]),
    ("Roanoke", "48cd0ec7-bb2b-4b64-abd7-8a6392651fc3", "Benjie Moore", "U0631AECK4K", [0, 1, 2, 3, 4, 5]),
]
DAY = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

ARGS = sys.argv[1:]
MODE = next((a[2:] for a in ARGS if a in ("--remind", "--followup", "--report", "--render", "--dump")), "render")
NO_SEND = "--no-send" in ARGS or MODE in ("render", "dump")


def log(*a):
    line = "%s [%s] %s" % (dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), MODE, " ".join(str(x) for x in a))
    print(line)
    try:
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        open(LOG, "a").write(line + "\n")
    except OSError:
        pass


def ledger(sentence):
    try:
        open(LEDGER, "a").write("| %s | %s | %s | NEEDS_HUMAN: no | OPEN |\n"
                                % (dt.datetime.now().strftime("%Y-%m-%d %H:%M ET"), AGENT, sentence))
    except OSError:
        pass


def md(d):
    return "%d/%d" % (d.month, d.day)


def next_week(today=None):
    for a in ARGS:                       # --week=YYYY-MM-DD (tests only: check that Monday's week)
        if a.startswith("--week="):
            m = dt.date.fromisoformat(a[7:])
            return m, m + dt.timedelta(days=6)
    today = today or dt.date.today()
    if MODE == "dump":                   # Sunday-night run: snapshot this week; any other day: last week
        mon = today - dt.timedelta(days=today.weekday() + (0 if today.weekday() == 6 else 7))
        return mon, mon + dt.timedelta(days=6)
    mon = today + dt.timedelta(days=(7 - today.weekday()) or 7)
    return mon, mon + dt.timedelta(days=6)


def closed_holidays(mon):
    out = set()
    for i in range(7):
        d = mon + dt.timedelta(days=i)
        if (d.month, d.day) in ((12, 25), (1, 1)):
            out.add(i)
    return out


def sent_marker(key):
    os.makedirs(STATE, exist_ok=True)
    p = os.path.join(STATE, "sent-%s-%s" % (key, dt.date.today().isoformat()))
    if os.path.exists(p):
        return True
    return False


def mark_sent(key):
    open(os.path.join(STATE, "sent-%s-%s" % (key, dt.date.today().isoformat())), "w").write(str(time.time()))


# ---------- Slack / text ----------
def slack_dm(user, text):
    if NO_SEND:
        log("[no-send] DM %s: %s" % (user, text))
        return True
    try:
        os.environ.setdefault("VP_TASK", AGENT)
        os.environ["VP_SLACK_RAW"] = "1"
        import vp_slack
        info = vp_slack.call("users.info", params={"user": user})
        if info.get("ok") and (info.get("user") or {}).get("deleted"):
            log("skip deactivated", user)
            return False
        r = vp_slack.call("conversations.open", {"users": user})
        if not r.get("ok"):
            log("conversations.open failed", user, r.get("error"))
            return False
        vp_slack.post(r["channel"]["id"], text)
        log("DM sent", user, "|", text)
        return True
    except SystemExit as e:
        log("DM failed", user, e)
    except Exception as e:
        log("DM failed", user, type(e).__name__, str(e)[:120])
    return False


def text_joshua(text):
    if NO_SEND:
        log("[no-send] TEXT Joshua: " + text)
        return True
    r = subprocess.run(["/usr/bin/python3", os.path.join(BIN, "send_text_verified.py"), "--to", JOSHUA_PHONE,
                        "--text", text, "--task", AGENT], capture_output=True, text=True, timeout=120)
    log("text rc=%s %s" % (r.returncode, (r.stdout or r.stderr).strip()[-200:]))
    if r.returncode == 0:
        return True
    return slack_dm(JOSHUA_SLACK, text)   # fallback so the report is never lost


# ---------- Gusto read ----------
def parse(body, mon):
    """Read one store's schedule page text. Returns dict or raises ValueError if it is not next week's page."""
    sun = mon + dt.timedelta(days=6)
    hdr = re.search(r"([A-Z][a-z]{2}) (\d{1,2}) - ([A-Z][a-z]{2}) (\d{1,2}), (\d{4})", body)
    if not hdr:
        raise ValueError("no week header")
    want = (MON[mon.month - 1], mon.day)
    if (hdr.group(1), int(hdr.group(2))) != want:
        raise ValueError("week shown %s, wanted %s %d" % (hdr.group(0), want[0], want[1]))
    m = re.search(r"Publish drafts\s*\(\s*(\d+)\s*\)", body)
    drafts = int(m.group(1)) if m else 0
    days = None
    m = re.search(r"\nHours\s*\n+\s*([\d.]+) hrs\s*\n\s*((?:[\d.]+ hrs\s*){7})", body)
    if m:
        total = float(m.group(1))
        days = [float(x) for x in re.findall(r"([\d.]+) hrs", m.group(2))][:7]
    else:
        raise ValueError("no hours row")
    ot = []
    for name, o in re.findall(r"\n([A-Z][^\n]{2,60})\s*\n\s*Regular: [\d.]+ hrs?\s*\n\s*OT: ([\d.]+) hrs?", body):
        if float(o) > 0:
            ot.append((name.strip(), float(o)))
    return {"total": total, "days": days, "drafts": drafts, "ot": ot}


SHIFTS_JS = r"""() => {
  const vis = el => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const days = [];
  for (const el of document.querySelectorAll('[role=columnheader], th, div, span')) {
    const t = (el.innerText || '').trim();
    const m = t.match(/^(\d{1,2})\s*\n?\s*(Mon|Tue|Wed|Thu|Fri|Sat|Sun)$/);
    if (m && vis(el) && el.children.length <= 3) { const r = el.getBoundingClientRect(); days.push({day: m[2], date: +m[1], x: r.left + r.width / 2}); }
  }
  const people = [];
  for (const el of document.querySelectorAll('[role=row], tr')) {
    const t = el.innerText || '';
    const m = t.match(/^\s*(?:[A-Z]{1,3}\n\s*)?([A-Z][^\n]{2,60})\n\s*Regular:/);
    if (m && vis(el)) { const r = el.getBoundingClientRect(); people.push({name: m[1].trim(), top: r.top, bottom: r.bottom}); }
  }
  const shifts = [];
  for (const el of document.querySelectorAll('button, [role=button]')) {
    const t = (el.innerText || '').trim();
    const m = t.match(/^(\d{1,2}(?::\d{2})?[ap])\s*-\s*(\d{1,2}(?::\d{2})?[ap])/);
    if (!m || !vis(el)) continue;
    const r = el.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height / 2;
    const who = people.find(p => cy >= p.top && cy <= p.bottom);
    let best = null; for (const d of days) if (!best || Math.abs(d.x - cx) < Math.abs(best.x - cx)) best = d;
    shifts.push({name: who ? who.name : null, day: best ? best.day : null, date: best ? best.date : null,
                 start: m[1], end: m[2], draft: /DRAFT/.test(t)});
  }
  const seen = new Set(); const out = [];
  for (const d of days) { const k = d.day + d.date; if (!seen.has(k)) { seen.add(k); } }
  return {days: [...new Map(days.map(d => [d.day, d])).values()], people: people.map(p => p.name), shifts};
}"""


def read_gusto(mon):
    from playwright.sync_api import sync_playwright
    import vp_browser
    results, attempt_signin = {}, True
    for tries in range(4):          # the profile may be busy with gusto-session-keeper for a minute
        try:
            with sync_playwright() as p:
                ctx = vp_browser.launch(p, headless=vp_browser.headless_from_env("GUSTO_HEADLESS"),
                                        viewport={"width": 1900, "height": 2400})
                try:
                    page = vp_browser.first_page(ctx)
                    for store, gid, *_ in STORES:
                        page.goto(URL % (gid, mon.isoformat()), wait_until="domcontentloaded", timeout=60000)
                        try:
                            page.wait_for_selector("text=Publish drafts, input[type=password], input[type=email]",
                                                   timeout=30000)
                        except Exception:
                            pass
                        page.wait_for_timeout(3500)
                        if "login.gusto.com" in page.url or page.query_selector("input[type=password], input[type=email]"):
                            raise PermissionError("signed out")
                        body = page.inner_text("main") if page.query_selector("main") else page.inner_text("body")
                        try:
                            results[store] = parse(body, mon)
                        except ValueError as e:
                            page.wait_for_timeout(4000)   # slow render: one more read
                            body = page.inner_text("main") if page.query_selector("main") else page.inner_text("body")
                            results[store] = parse(body, mon)
                        if MODE == "dump":
                            try:
                                results[store]["grid"] = page.evaluate(SHIFTS_JS)
                            except Exception as e:
                                results[store]["grid"] = {"error": str(e)[:200]}
                        log(store, json.dumps(results[store])[:3000])
                finally:
                    vp_browser.close(ctx)
            return results
        except PermissionError:
            if not attempt_signin:
                raise
            attempt_signin = False
            log("Gusto signed out on the automation browser; running gusto_session_keeper to sign in")
            subprocess.run(["/usr/bin/python3", os.path.join(BIN, "gusto_session_keeper.py"), "--no-queue"],
                           capture_output=True, text=True, timeout=600)
        except RuntimeError as e:      # profile already open (keeper / another script)
            log("browser busy:", str(e)[:120], "- waiting")
            time.sleep(90)
    raise RuntimeError("automation browser stayed busy")


def judge(res, open_days, holidays):
    issues = []
    if res["total"] <= 0:
        return ["nothing posted"]
    if res["drafts"]:
        issues.append("%d shift%s still in draft (not published)" % (res["drafts"], "" if res["drafts"] == 1 else "s"))
    empty = [DAY[i] for i in open_days if i not in holidays and res["days"][i] <= 0]
    if empty:
        issues.append("no one on " + ", ".join(empty))
    return issues


def main():
    mon, sun = next_week()
    span = "Mon %s–Sun %s" % (md(mon), md(sun))
    log("start; next week", mon.isoformat())

    if MODE == "remind":
        if sent_marker("remind") and not NO_SEND:
            log("already sent today"); return 0
        n = 0
        for store, gid, mgr, sid, _ in STORES:
            n += slack_dm(sid, "Good morning %s! Friendly reminder: please build and publish next week's schedule (%s) "
                               "in Gusto by close today. Remember to hit Publish so your team can see their shifts. Thanks!"
                          % (mgr.split()[0], span))
        if not NO_SEND:
            mark_sent("remind")
        log("reminders sent:", n)
        return 0

    try:
        data = read_gusto(mon)
    except Exception as e:
        log("Gusto read failed:", type(e).__name__, str(e)[:200])
        ledger("The weekly schedule check could not read Gusto (%s)." % type(e).__name__)
        if MODE == "report" and not sent_marker("report"):
            text_joshua("Schedules for week of %s: I couldn't read Gusto this morning; I'll keep trying and fix it." % md(mon))
            if not NO_SEND:
                mark_sent("report")
        return 1

    os.makedirs(STATE, exist_ok=True)
    if MODE == "dump":
        out = {"week": mon.isoformat(), "read_at": dt.datetime.now().isoformat(), "stores": {}}
        for store in data:
            g = data[store].get("grid") or {}
            out["stores"][store] = {"total": data[store]["total"], "drafts": data[store]["drafts"],
                                    "people": g.get("people", []), "shifts": g.get("shifts", []),
                                    "error": g.get("error")}
        path = os.path.join(STATE, "schedule-week-%s.json" % mon.isoformat())
        json.dump(out, open(path, "w"), indent=1)
        log("wrote", path)
        return 0
    hol = closed_holidays(mon)
    status = {}
    for store, gid, mgr, sid, open_days in STORES:
        status[store] = judge(data[store], open_days, hol)
    json.dump({"at": dt.datetime.now().isoformat(), "week": mon.isoformat(), "data": data, "issues": status},
              open(os.path.join(STATE, "last_check.json"), "w"), indent=1)

    if MODE == "render":
        for s in status:
            print(s, status[s] or "DONE", data[s]["ot"])
        return 0

    if MODE == "followup":
        if sent_marker("followup") and not NO_SEND:
            log("already sent today"); return 0
        for store, gid, mgr, sid, _ in STORES:
            iss = status[store]
            if not iss:
                continue
            first = mgr.split()[0]
            if iss == ["nothing posted"]:
                msg = ("Hi %s, just a quick reminder: next week's schedule (%s) isn't in Gusto yet. "
                       "Could you get it built and published tonight? Thanks!" % (first, span))
            else:
                msg = ("Hi %s, quick check on next week's schedule (%s) in Gusto: %s. Could you take care of it and "
                       "hit Publish tonight so your team can see their shifts? Thanks!" % (first, span, "; ".join(iss)))
            slack_dm(sid, msg)
        if not NO_SEND:
            mark_sent("followup")
        return 0

    if MODE == "report":
        if sent_marker("report") and not NO_SEND:
            log("already sent today"); return 0
        done = [s for s in status if not status[s]]
        notdone = ["%s (%s) – %s" % (s, next(x[2] for x in STORES if x[0] == s).split()[0], "; ".join(status[s]))
                   for s in status if status[s]]
        if not notdone:
            msg = "Schedules for week of %s: all 5 stores posted." % md(mon)
        else:
            msg = "Schedules for week of %s:\nNot done: %s" % (md(mon), "; ".join(notdone))
            if done:
                msg += "\nDone: " + ", ".join(done)
        ot = ["%s %s (%g hr)" % (n.split()[0] + " " + n.split()[-1], s, h) for s in data for n, h in data[s]["ot"]]
        if ot:
            msg += "\nOvertime scheduled: " + ", ".join(ot)
        text_joshua(msg)
        if not NO_SEND:
            mark_sent("report")
        return 0
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main() or 0)
    except Exception as e:
        log("crash:", type(e).__name__, str(e)[:300])
        ledger("The weekly schedule check stopped with an error (%s)." % type(e).__name__)
        sys.exit(1)
