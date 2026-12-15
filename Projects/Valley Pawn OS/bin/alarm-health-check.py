#!/usr/bin/env python3
"""alarm-health-check.py — WEEKLY store alarm health check for every Valley Pawn location (built 2026-11-30).

2026-12-14: WEEKLY + EMAIL (Joshua: "monthly is too long"). Runs Monday 9:00 AM ET (Tuesday when Monday is a US
federal holiday), retries 9:30 / 10:30 / 4:00 PM, done-marker per ISO week (done-YYYY-Www). Every week it emails
Joshua (jdavis@fcfpawn.com) FROM GOLDILOCKS via the shared bin/goldilocks_mail.py: one line per store, Lexington
shown as "not yet on the ADT login" until it appears. The email replaced the Slack/iMessage problem line; that line
is now only the fallback when the email cannot be sent. No walk test / no hold: a week of normal store traffic covers
doors and motion. A safe shock sensor with no activity in 7 days is a NOTE in the email (not an issue, no alert).
The SCHEDULE / WALK TEST / NOTIFY text below is the old monthly design, kept as history.

2026-12-13: REPOINTED TO ADT CONTROL (control.adt.com, multi-system login Jdavis@fcfpawn.com, Keychain vp-adtcontrol).
The Security Team / enterprise-group text below is history; see the runbook README for the ADT details.

Native agent com.valleypawn.alarm-health-check (wrapper bin/alarm-health-check.sh). No Claude at run time.

WHAT IT CHECKS (Alarm.com customer site, login "valleypawnculpeper" = admin of the multi-location group
"Valley Pawn"). Every location currently in the group is checked, so a new store is picked up automatically:
  1. every door / motion / safe sensor had real activity (open, close, motion, shock) in the last 7 days
  2. system status is "System OK" (no active trouble issues for the location)
  3. no low battery / tamper / malfunction / communication-loss / bypass on any device
  Group level: notifications "Alarm", "Store open/close problems", "System trouble" exist, are switched ON and
  send to jdavis@fcfpawn.com and preston@fcfpawn.com.

SCHEDULE  launchd fires 09:00, 09:30, 10:30 and 16:00 on days 1-4 of each month. The script exits silently unless today
          (America/New_York) is the FIRST Mon-Fri of the month that is not a US federal holiday (observed), and
          unless this month's done-marker already exists (fleet/state/alarm-health-check/done-YYYY-MM).
WALK TEST managers open each door, tap the safe and walk past each motion sensor on the first business day. Problems
          seen before 16:00 are held (not reported, no done-marker) so the walk test can clear them.
NOTIFY    only when a check still fails at 16:00: ONE plain-English line to Joshua (Slack DM from the VP OPS bot; iMessage to
          (804) 930-4221 if Slack fails). Silent when everything passes. Never posts to a channel or to staff.
FAILURE   technical failure (login / network / page change) retries with backoff, then the browser fallback. Only
          on the LAST scheduled attempt of the day (16:00 ET) does it add ONE row to Life OS/HUMAN_QUEUE.md and
          DM "Couldn't run this month's alarm check, I'm on it". Technical detail -> log + last_run.json only.

ACCESS (deterministic, no Claude):
  A. API  - requests session against Alarm.com's own web JSON API (/web/api/..., the same calls the website
            makes; same approach as the open-source pyalarmdotcomajax). Session cookies (incl. the 2FA
            "trusted device" cookie) persist in fleet/state/alarm-health-check/session.json (chmod 600).
  B. Browser fallback - Playwright on the installed Google Chrome with the DEDICATED profile
            ~/Library/Application Support/valleypawn/pw-alarm; it signs in through the real login page, then
            hands its cookies to the same API reader.
  Password: macOS Keychain, service "vp-alarmcom-password", account "valleypawnculpeper" (never on disk / in logs).
  2FA: this login uses SMS to (804) 930-4221. When Alarm.com asks, the script requests the SMS, reads the code from
       the Mac's Messages database (Text Message Forwarding), verifies it, and marks this Mac trusted.

FLAGS
  --force         ignore the business-day gate and the done-marker (manual / test runs; never writes done-marker)
  --no-notify     never DM / text / write HUMAN_QUEUE (test runs)
  --clear-session delete the saved session cookies first (proves the re-login path)
  --method api|browser   force one access method (default: api, then browser)
  --show          print the per-store report to stdout
"""
import datetime as dt
import html
import json
import os
import re
import sqlite3
import subprocess
import sys
import time
import traceback
import warnings
from zoneinfo import ZoneInfo

warnings.filterwarnings("ignore")
import requests  # noqa: E402

AGENT = "alarm-health-check"
HOME = os.path.expanduser("~")
OS_DIR = os.path.join(HOME, "Documents/Claude/Projects/Valley Pawn OS")
BIN = os.path.join(OS_DIR, "bin")
STATE = os.path.join(OS_DIR, "fleet/state/alarm-health-check")
SESSION_FILE = os.path.join(STATE, "session-adt.json")    # ADT Control (2026-12-13); session.json = old Alarm.com
LAST_RUN = os.path.join(STATE, "last_run.json")
HUMAN_QUEUE = os.path.join(HOME, "Documents/Claude/Projects/Life OS/HUMAN_QUEUE.md")
LOG = os.path.join(HOME, "Library/Logs/valleypawn", AGENT + ".log")
PROFILE = os.path.join(HOME, "Library/Application Support/valleypawn/pw-alarm")
ET = ZoneInfo("America/New_York")

# 2026-12-13: all 5 stores moved from Security Team (Alarm.com login valleypawnculpeper) to ADT. ADT Control is
# ADT's Alarm.com-based portal: web login page www.adt.com/control-login posts to control.adt.com/login.asp, and
# the site + JSON API are Alarm.com's own under control.adt.com (www.adtcontrol.com does not exist; adtcontrol.com
# is only ADT's mail domain). Jdavis@fcfpawn.com is a multi-system login (one "system" per store).
USERNAME = "Jdavis@fcfpawn.com"
KEYCHAIN_SVC = "vp-adtcontrol"
JOSHUA_SLACK = "U03BB52MDSA"          # the VP OPS bot opens its own DM with Joshua (D03BHQH5VGT is another app's DM)
JOSHUA_PHONE = "+18049304221"
REQUIRED_EMAILS = ("jdavis@fcfpawn.com", "preston@fcfpawn.com")
REQUIRED_NOTIFICATIONS = ("Alarm", "Store open/close problems", "System trouble")
ACTIVITY_DAYS = 7
LAST_ATTEMPT_AFTER = (15, 55)          # the 4:00 PM ET attempt is the day's last (walk-test window; 2026-11-30)
FAIL_DM = "Couldn't run this week's alarm check, I'm on it."
EMAIL_TO = "jdavis@fcfpawn.com"          # weekly report, sent From Goldilocks (2026-12-14)
SOFT_TYPES = ("shock",)                  # quiet safe shock sensor = note in the email, not an issue (2026-12-14)

BASE = "https://control.adt.com"
LOGIN_PAGE = "https://www.adt.com/control-login"
COOKIE_DOMAIN = "control.adt.com"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36")
SENSOR_TYPES = {1: "contact", 2: "motion", 54: "shock"}       # deviceType ids seen on ADT (54 = safe shock "Safe SHK")
SENSOR_NAME_RX = re.compile(r"door|motion|safe|vault|shock|shk|vibrat", re.I)
EXCLUDE_NAME_RX = re.compile(r"panic|smoke|co detector|carbon|heat|flood|water|freeze|temp|panel camera|^system$", re.I)
EXPECTED_STORES = ("Culpeper", "Harrisonburg", "Lexington", "Roanoke", "Waynesboro")   # missing one = reported, not alerted
ACTIVITY_EVENT_RX = re.compile(r"open|close|motion|activ|idle|shock|vibrat|glass", re.I)

ARGS = sys.argv[1:]
FORCE = "--force" in ARGS
NO_NOTIFY = "--no-notify" in ARGS
SHOW = "--show" in ARGS
LOGIN_ONLY = "--login-only" in ARGS
METHOD = ARGS[ARGS.index("--method") + 1] if "--method" in ARGS else "auto"


# ----------------------------------------------------------------------------------------------- utils
def log(msg):
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    line = "%s %s" % (dt.datetime.now(ET).strftime("%Y-%m-%d %H:%M:%S"), msg)
    with open(LOG, "a") as f:
        f.write(line + "\n")
    if SHOW or sys.stdout.isatty():
        print(line)


def now_et():
    return dt.datetime.now(ET)


def write_json(path, data, mode=0o644):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, indent=2, default=str)
    os.chmod(tmp, mode)
    os.replace(tmp, path)


class TechError(Exception):
    """Anything that stops the check from completing (login, network, page/API change)."""


class SessionExpired(TechError):
    pass


class NeedsHuman(TechError):
    """Retrying cannot fix it (no password stored, wrong password, no 2FA code arrived)."""


# ------------------------------------------------------------------------------- business-day gate
def nth_weekday(y, m, weekday, n):
    d = dt.date(y, m, 1)
    d += dt.timedelta(days=(weekday - d.weekday()) % 7)
    return d + dt.timedelta(weeks=n - 1)


def last_weekday(y, m, weekday):
    d = dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(days=1)
    return d - dt.timedelta(days=(d.weekday() - weekday) % 7)


def observed(d):
    if d.weekday() == 5:
        return d - dt.timedelta(days=1)
    if d.weekday() == 6:
        return d + dt.timedelta(days=1)
    return d


def federal_holidays(y):
    h = {observed(dt.date(y, 1, 1)), observed(dt.date(y + 1, 1, 1)),   # next New Year can be observed Dec 31
         nth_weekday(y, 1, 0, 3), nth_weekday(y, 2, 0, 3), last_weekday(y, 5, 0),
         observed(dt.date(y, 6, 19)), observed(dt.date(y, 7, 4)), nth_weekday(y, 9, 0, 1),
         nth_weekday(y, 10, 0, 2), observed(dt.date(y, 11, 11)), nth_weekday(y, 11, 3, 4),
         observed(dt.date(y, 12, 25))}
    return {d for d in h if d.year == y}


def first_business_day(y, m):
    hol = federal_holidays(y)
    d = dt.date(y, m, 1)
    while d.weekday() >= 5 or d in hol:
        d += dt.timedelta(days=1)
    return d


def weekly_run_day(d):
    """Monday of d's ISO week, or Tuesday when that Monday is a US federal holiday (observed). 2026-12-14."""
    mon = d - dt.timedelta(days=d.weekday())
    return mon + dt.timedelta(days=1) if mon in federal_holidays(mon.year) else mon


# ------------------------------------------------------------------------------------- credentials
def keychain_password():
    try:
        r = subprocess.run(["security", "find-generic-password", "-s", KEYCHAIN_SVC, "-a", USERNAME, "-w"],
                           capture_output=True, text=True, timeout=15)
    except Exception as e:
        raise NeedsHuman("keychain read failed: %s" % type(e).__name__)
    pw = r.stdout.rstrip("\n")
    if r.returncode != 0 or not pw:
        raise NeedsHuman("no Alarm.com password in Keychain (service %s, account %s)" % (KEYCHAIN_SVC, USERNAME))
    return pw


# --------------------------------------------------------------------------------- SMS 2FA reading
def sms_code_since(since_utc, timeout_s=300):
    """Newest Alarm.com code texted to Joshua's phone (forwarded to this Mac) after since_utc."""
    chat = os.path.join(HOME, "Library/Messages/chat.db")
    apple_epoch = dt.datetime(2001, 1, 1, tzinfo=dt.timezone.utc)
    rx_code = re.compile(r"\b(\d{4,8})\b")
    t0 = time.time()
    while time.time() - t0 < timeout_s:
        try:
            c = sqlite3.connect("file:%s?mode=ro" % chat, uri=True)
            rows = c.execute("select m.date, m.text, m.attributedBody from message m where m.is_from_me = 0 "
                             "order by m.date desc limit 40").fetchall()
            c.close()
        except Exception as e:
            raise TechError("cannot read Messages database for the 2FA code: %s" % e)
        for d, text, blob in rows:
            d = int(d or 0)
            when = apple_epoch + dt.timedelta(seconds=d / 1e9 if d > 10 ** 12 else d)
            if when < since_utc:
                break
            body = text or (blob.decode("utf-8", "ignore") if blob else "")
            if re.search(r"alarm\.com|alarm com|adt|verification|security team|code", body, re.I):
                m = rx_code.search(body)
                if m:
                    return m.group(1)
        time.sleep(8)
    raise NeedsHuman("Alarm.com 2FA code never arrived in Messages within %ds" % timeout_s)


# ------------------------------------------------------------------------------------- API client
class Adc:
    def __init__(self):
        self.s = requests.Session()
        self.s.headers["User-Agent"] = UA
        self.uid = None
        self.load()

    # -- cookie persistence
    def load(self):
        try:
            with open(SESSION_FILE) as f:
                for c in json.load(f).get("cookies", []):
                    self.s.cookies.set(c["name"], c["value"], domain=c.get("domain") or COOKIE_DOMAIN,
                                       path=c.get("path") or "/")
        except FileNotFoundError:
            pass
        except Exception as e:
            log("session file unreadable (%s) - starting clean" % e)

    def save(self):
        cookies = [{"name": c.name, "value": c.value, "domain": c.domain, "path": c.path} for c in self.s.cookies]
        write_json(SESSION_FILE, {"saved": now_et().isoformat(), "cookies": cookies}, mode=0o600)

    def afg(self):
        for c in self.s.cookies:
            if c.name == "afg":
                return c.value
        return ""

    # -- raw calls
    def _headers(self):
        return {"ajaxrequestuniquekey": self.afg(), "Accept": "application/vnd.api+json",
                "Referer": BASE + "/web/system/home"}

    def get(self, path, allow_403=False):
        try:
            r = self.s.get(BASE + path, headers=self._headers(), timeout=40, allow_redirects=False)
        except requests.RequestException as e:
            raise TechError("network: %s on %s" % (type(e).__name__, path.split("?")[0]))
        if r.status_code in (301, 302) or "login" in (r.headers.get("Location") or "").lower():
            raise SessionExpired("redirected to login on %s" % path.split("?")[0])
        if r.status_code in (401, 403):
            if allow_403:
                return None
            if path != "/web/api/identities" and self.alive():
                raise TechError("HTTP %s (not allowed) on %s" % (r.status_code, path.split("?")[0]))
            raise SessionExpired("HTTP %s on %s" % (r.status_code, path.split("?")[0]))
        if r.status_code != 200:
            raise TechError("HTTP %s on %s" % (r.status_code, path.split("?")[0]))
        try:
            return r.json()
        except ValueError:
            raise SessionExpired("non-JSON answer on %s (login page?)" % path.split("?")[0])

    def post(self, path, payload):
        r = self.s.post(BASE + path, json=payload, timeout=40,
                        headers=dict(self._headers(), **{"Content-Type": "application/json; charset=UTF-8"}))
        if r.status_code not in (200, 204):
            raise TechError("HTTP %s on POST %s" % (r.status_code, path))
        return r

    def alive(self):
        if not self.afg():
            return False
        try:
            r = self.s.get(BASE + "/web/api/identities", headers=self._headers(), timeout=30, allow_redirects=False)
            if r.status_code != 200:
                return False
            d = r.json()["data"]
            self.uid = (d[0] if isinstance(d, list) else d)["id"]
            return True
        except Exception:
            return False

    # -- login
    def login_form(self, password):
        """ADT Control: the adt.com login page posts to control.adt.com/login.asp, which redirects through
        /web/Default.aspx to the landing page. Followed by hand so we never touch www.adt.com (bot-blocked)."""
        try:
            r = self.s.post(BASE + "/login.asp", timeout=40, allow_redirects=False,
                            data={"login": USERNAME, "password": password, "JavaScriptTest": "1", "cookieTest": "1",
                                  "loginFolder": LOGIN_PAGE, "remember_me": "on"})
            for _ in range(8):
                loc = r.headers.get("Location") or ""
                if re.search(r"m=login_fail|m=LockedOut", loc, re.I):
                    raise NeedsHuman("ADT Control rejected the stored password (%s)" % loc.split("?")[-1][:60])
                if r.status_code not in (301, 302, 303) or not loc:
                    break
                if loc.startswith("/"):
                    loc = BASE + loc
                if not loc.startswith(BASE):
                    break
                r = self.s.get(loc, timeout=40, allow_redirects=False)
        except requests.RequestException as e:
            raise TechError("network: %s on login" % type(e).__name__)
        if not self.afg():
            raise TechError("login did not give a session (no afg cookie)")
        self.alive()

    def two_factor(self):
        """If Alarm.com wants 2FA for this device: SMS code -> verify -> trust this Mac."""
        p = "/web/api/engines/twoFactorAuthentication/twoFactorAuthentications/%s" % self.uid
        try:
            a = self.get(p)["data"]["attributes"]
        except SessionExpired:
            a = None
        except TechError:
            return
        if a is None:
            raise TechError("2FA status unreadable")
        if a.get("isCurrentDeviceTrusted") or not a.get("enabledTwoFactorTypes"):
            return
        log("2FA required for this device - requesting SMS code")
        since = dt.datetime.now(dt.timezone.utc) - dt.timedelta(seconds=5)
        self.post(p + "/sendTwoFactorAuthenticationCodeViaSms", {})
        code = sms_code_since(since)
        # endpoint name per pyalarmdotcomajax is verifyTwoFactorCode; 404 on one name -> try the next (same code)
        last = None
        for ep in ("/verifyTwoFactorCode", "/verify2FACode", "/verifyTwoFactorAuthenticationCode"):
            r = self.s.post(BASE + p + ep, json={"code": code, "typeOf2FA": 2}, timeout=40,
                            headers=dict(self._headers(), **{"Content-Type": "application/json; charset=UTF-8"}))
            last = "HTTP %s on POST %s" % (r.status_code, ep)
            if r.status_code in (200, 204):
                log("2FA code accepted via %s" % ep)
                break
            if r.status_code != 404:
                raise TechError(last + " (code rejected?)")
        else:
            raise TechError("2FA verify endpoint not found: " + last)
        self.post(p + "/trustTwoFactorDevice", {"deviceName": "Valley Pawn Mac Studio (alarm-health-check)"})
        log("2FA verified, this Mac marked trusted")

    def ensure(self, relogin=False):
        if not relogin and self.alive():
            self.two_factor()                   # ADT answers 409 TwoFactorAuthenticationRequired until trusted
            return "reused"
        for c in list(self.s.cookies):          # keep only the trusted-device cookie across a re-login
            if c.name != "twoFactorAuthenticationId":
                self.s.cookies.clear(c.domain, c.path, c.name)
        self.login_form(keychain_password())
        self.two_factor()
        if not self.alive():
            raise TechError("session not usable after login")
        self.save()
        return "logged-in"

    def from_browser_cookies(self, cookies):
        self.s.cookies.clear()
        for c in cookies:
            self.s.cookies.set(c["name"], c["value"], domain=c["domain"], path=c.get("path") or "/")


# ---------------------------------------------------------------------------- browser fallback
def browser_login(adc):
    """Sign in through the real login page in a dedicated Chrome profile, then hand cookies to the API reader."""
    sys.path.insert(0, BIN)
    from playwright.sync_api import sync_playwright
    os.makedirs(PROFILE, exist_ok=True)
    os.chmod(PROFILE, 0o700)
    pw = keychain_password()
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            PROFILE, channel="chrome", headless=False,
            ignore_default_args=["--use-mock-keychain", "--enable-automation"],
            args=["--no-first-run", "--no-default-browser-check", "--disable-blink-features=AutomationControlled",
                  "--window-position=-2400,-2400", "--window-size=1280,900"])
        try:
            trusted = [{"name": c.name, "value": c.value, "domain": c.domain or COOKIE_DOMAIN, "path": c.path or "/"}
                       for c in adc.s.cookies if c.name == "twoFactorAuthenticationId"]
            if trusted:
                ctx.add_cookies(trusted)            # same trusted-device cookie as the API path -> no new 2FA
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            page.goto(BASE + "/web/Default.aspx", timeout=60000)      # -> www.adt.com/control-login if signed out
            page.wait_for_load_state("domcontentloaded", timeout=60000)
            user = page.locator("#loginForm #username")
            if user.count():
                user.fill(USERNAME, timeout=30000)
                page.fill("#loginForm #password", pw, timeout=30000)
                page.press("#loginForm #password", "Enter")
                try:
                    page.wait_for_url(lambda u: u.startswith(BASE + "/web"), timeout=60000)
                except Exception:
                    pass
                time.sleep(3)
            adc.from_browser_cookies(ctx.cookies(BASE))
        finally:
            ctx.close()
    if not adc.alive():
        raise TechError("browser cookies did not give an API session")
    adc.two_factor()
    adc.save()


# --------------------------------------------------------------------------------- the checks
def list_locations(adc):
    """ADT multi-system login: one "system" per store, {systemId: name}."""
    j = adc.get("/web/api/systems/availableSystemItems")
    locs = {str(d["id"]): (d.get("attributes") or {}).get("name") or str(d["id"])
            for d in (j.get("data") or []) if not str(d.get("id", "")).startswith("group-")}
    if not locs:
        raise TechError("system list came back empty (API change?)")
    return locs


def select_system(adc, sid):
    """Device / activity / trouble calls only answer for the selected system (website's own context switch)."""
    adc.post("/web/api/systems/availableSystemItems/%s/selectSystemOrGroup" % sid, {})


def activity_last_seen(adc, since, until):
    """{globalDeviceId: (iso, eventTypeName)} for physical-activity events, across every location in the group.
    The history API caps one query at 1000 events (10 pages x 100), so it is read in windows that halve until each
    window fits."""
    last, total = {}, 0

    def window(s, e, depth=0):
        nonlocal total
        base = ("/web/api/activity/activityDays?startTime=%s&endTime=%s&pageSize=100&searchString="
                "&hideOtherVideoClips=true&showOnlyOpenEyeEvents=false&debounceTimeMs=1000"
                % (s.strftime("%Y-%m-%dT%H:%M:%S.000Z"), e.strftime("%Y-%m-%dT%H:%M:%S.000Z")))
        first = adc.get(base + "&page=1")
        count = int((first.get("meta") or {}).get("count") or 0)
        if count > 950 and depth < 8:
            mid = s + (e - s) / 2
            window(s, mid, depth + 1)
            window(mid, e, depth + 1)
            return
        page, j = 1, first
        while True:
            inc = j.get("included") or []
            for x in inc:
                a = x.get("attributes") or {}
                k, when, name = a.get("globalDeviceId"), a.get("eventDate") or a.get("date"), a.get("eventTypeName") or ""
                total += 1
                if k and when and ACTIVITY_EVENT_RX.search(name) and (k not in last or when > last[k][0]):
                    last[k] = (when, name)
            if len(inc) < 100 or page >= 10:
                break
            page += 1
            j = adc.get(base + "&page=%d" % page)

    step = dt.timedelta(days=1)
    s = since
    while s < until:
        window(s, min(s + step, until))
        s += step
    return last, total


def parse_notifications(text):
    out = {}
    for chunk in re.split(r'(?=<div class="notification highlight-row)', text)[1:]:
        name = re.search(r'class="\s*name[^"]*"\s*>([^<]*)<', chunk)
        if not name:
            continue
        nm = html.unescape(name.group(1)).strip()
        head = chunk[:chunk.find(">")]
        notify = re.search(r'class="\s*notify[^"]*"\s*>([^<]*)<', chunk)
        toggle = re.search(r'btn-notification-status[^>]*aria-checked="(true|false)"', chunk)
        out[nm] = {"active": bool(toggle and toggle.group(1) == "true") and "inactive" not in head,
                   "notify": html.unescape(notify.group(1)).strip() if notify else ""}
    return out


def check_notifications(adc):
    try:
        r = adc.s.get(BASE + "/web/Enterprise/Notifications.aspx", timeout=40, allow_redirects=True)
    except requests.RequestException as e:
        raise TechError("network: %s on notifications page" % type(e).__name__)
    if "login" in r.url.lower():
        raise SessionExpired("notifications page redirected to login")
    found = parse_notifications(r.text)
    if not found:
        raise TechError("notifications page had no notification rows (page change?)")
    problems, detail = [], {}
    for want in REQUIRED_NOTIFICATIONS:
        n = found.get(want)
        if not n:
            problems.append('the "%s" notification is missing' % want)
            detail[want] = "MISSING"
            continue
        missing = [e for e in REQUIRED_EMAILS if e.lower() not in n["notify"].lower()]
        bad = []
        if not n["active"]:
            bad.append("switched off")
        if missing:
            bad.append("not sending to " + " and ".join(e.split("@")[0] for e in missing))
        if bad:
            problems.append('the "%s" notification is %s' % (want, ", ".join(bad)))
        detail[want] = ("ON" if n["active"] else "OFF") + " -> " + n["notify"].replace("Notify ", "")
    return detail, problems


def short_store(name):
    s = re.sub(r"^\s*valley pawn\s*", "", name, flags=re.I).strip()
    return s or name


def run_checks(adc):
    t_until = dt.datetime.now(dt.timezone.utc)
    t_since = t_until - dt.timedelta(days=ACTIVITY_DAYS)
    locs = list_locations(adc)
    log("systems: %s" % ", ".join("%s (%s)" % (v, k) for k, v in locs.items()))
    seen_names = " | ".join(locs.values()).lower()
    missing = [st for st in EXPECTED_STORES if st.lower() not in seen_names]
    if missing:
        log("stores NOT visible under %s: %s (reported in last_run.json, not alerted)" % (USERNAME, ", ".join(missing)))
    stores, problems, nevents = [], [], 0
    for lid, lname in locs.items():
        store = short_store(lname)
        select_system(adc, lid)
        last, n = activity_last_seen(adc, t_since, t_until)
        nevents += n
        rep = {"system_id": lid, "name": lname, "sensors": [], "troubles": [], "status": "System OK", "events_read": n}
        sysd = adc.get("/web/api/systems/systems/%s" % lid).get("data") or {}
        rel = sysd.get("relationships") or {}
        sids = [x["id"] for x in ((rel.get("sensors") or {}).get("data") or [])]
        pids = [x["id"] for x in ((rel.get("partitions") or {}).get("data") or [])]
        if not sids:
            problems.append("%s: no sensors visible in ADT Control" % store)
        sensors = []
        for i in range(0, len(sids), 40):
            q = "&".join("ids%5B%5D=" + x for x in sids[i:i + 40])
            sensors += adc.get("/web/api/devices/sensors?" + q).get("data") or []
        # 2 + 3: trouble conditions (system) + device conditions
        tc = adc.get("/web/api/troubleConditions/troubleConditions?forceRefresh=false")
        for it in tc.get("data") or []:
            a = it.get("attributes") or {}
            desc = (a.get("description") or a.get("troubleConditionTypeDescription") or a.get("name")
                    or json.dumps(a)[:120])
            dname = a.get("deviceDescription") or a.get("deviceName") or ""
            rep["troubles"].append(("%s: %s" % (dname, desc)) if dname else str(desc))
        for pid in pids:
            pa = (adc.get("/web/api/devices/partitions/%s" % pid).get("data") or {}).get("attributes") or {}
            if pa.get("needsClearIssuesPrompt") or pa.get("hasSensorInTroubleCondition"):
                rep["troubles"].append("%s: panel shows a sensor trouble / issues to clear" % (pa.get("description") or "Panel"))
        for x in sensors:
            a = x.get("attributes") or {}
            nm = a.get("description") or x.get("id")
            if a.get("isMalfunctioning"):
                rep["troubles"].append("%s: malfunction" % nm)
            if a.get("isBypassed"):
                rep["troubles"].append("%s: bypassed" % nm)
            bl = a.get("batteryLevelClassification")
            if isinstance(bl, str) and re.search(r"low|critical", bl, re.I):
                rep["troubles"].append("%s: low battery" % nm)
            st = a.get("displayStateText") or ""
            if re.search(r"trouble|tamper|low batt|malfunction|not respond|offline|communication", st, re.I):
                rep["troubles"].append("%s: %s" % (nm, st))
            # 1: activity in 7 days for door / motion / safe sensors
            dtp = a.get("deviceType")
            in_scope = (dtp in SENSOR_TYPES or SENSOR_NAME_RX.search(nm or "")) and not EXCLUDE_NAME_RX.search(nm or "")
            seen = last.get(x.get("id"))
            rep["sensors"].append({"id": x.get("id"), "name": nm, "type": SENSOR_TYPES.get(dtp, str(dtp)), "state": st,
                                   "checked": bool(in_scope), "last_activity": seen[0] if seen else None,
                                   "last_event": seen[1] if seen else None, "battery": bl,
                                   "malfunction": a.get("isMalfunctioning")})
        if rep["troubles"]:
            rep["status"] = "Trouble"
            for t in rep["troubles"]:
                problems.append("%s %s" % (store, t))
        stale = [r["name"] for r in rep["sensors"] if r["checked"] and not r["last_activity"]]
        rep["no_activity_7d"] = stale
        soft = [r["name"] for r in rep["sensors"] if r["checked"] and not r["last_activity"] and r["type"] in SOFT_TYPES]
        rep["notes"] = ["%s no activity in %d days (safe shock sensors are often quiet; check if it stays quiet)"
                        % (nm, ACTIVITY_DAYS) for nm in soft]
        for nm in stale:
            if nm not in soft:
                problems.append("%s %s no activity in %d days" % (store, nm, ACTIVITY_DAYS))
        stores.append(rep)
    # Group notification check (Security Team era) dropped 2026-12-13: ADT Control has no enterprise
    # notifications page for this login; alarm signals go to ADT's central station.
    return {"stores": stores, "notifications": "not checked on ADT", "problems": problems, "events_read": nevents,
            "missing_stores": missing, "portal": BASE, "login": USERNAME}


# ----------------------------------------------------------------------------------- notify
def dm_joshua(text):
    if NO_NOTIFY:
        log("[no-notify] would DM: " + text)
        return True
    try:
        sys.path.insert(0, BIN)
        os.environ.setdefault("VP_TASK", AGENT)
        import vp_slack
        os.environ["VP_SLACK_RAW"] = "1"
        r = vp_slack.call("conversations.open", {"users": JOSHUA_SLACK})
        if r.get("ok"):
            vp_slack.post(r["channel"]["id"], text)
            log("DM sent (Slack): " + text)
            return True
        log("Slack DM open failed: %s" % r.get("error"))
    except SystemExit as e:
        log("Slack DM failed: %s" % e)
    except Exception as e:
        log("Slack DM failed: %s" % type(e).__name__)
    r = subprocess.run(["/usr/bin/python3", os.path.join(BIN, "send_text_verified.py"), "--to", JOSHUA_PHONE,
                        "--text", text, "--task", AGENT], capture_output=True, text=True, timeout=90)
    log("text fallback rc=%s" % r.returncode)
    return r.returncode == 0


def human_queue_row(month, needs_password=False):
    if NO_NOTIFY:
        log("[no-notify] would add HUMAN_QUEUE row")
        return
    tag = "<!-- alarm-health-check %s -->" % month
    try:
        with open(HUMAN_QUEUE) as f:
            if tag in f.read():
                return
        with open(HUMAN_QUEUE, "a") as f:
            if needs_password:
                what = ("needs the ADT Control password saved again on the Mac (~1 min): tell Claude \"save the "
                        "ADT Control password\" and type it into the private box that pops up (Keychain item "
                        "vp-adtcontrol). Claude then reruns the check.")
            else:
                what = "could not run. Claude is on it; nothing to do unless asked."
            f.write("\n- %s — This week's ADT store alarm check (sensors, system status) %s %s\n"
                    % (now_et().strftime("%Y-%m-%d"), what, tag))
    except Exception as e:
        log("HUMAN_QUEUE write failed: %s" % e)


def build_email(res, week, t):
    """Plain-language weekly email: one line per store (2026-12-14)."""
    n = len(res["problems"])
    subject = "Weekly alarm check - all stores OK" if not n else "Weekly alarm check - %d issue%s" % (n, "" if n == 1 else "s")
    lines = ["Weekly store alarm check for the week of %s (ADT Control, last 7 days)." % t.strftime("%B %-d, %Y"), ""]
    seen = {}
    for s in res["stores"]:
        store = short_store(s["name"])
        seen[store.lower()] = True
        mine = [p[len(store) + 1:] for p in res["problems"] if p.startswith(store + " ") or p.startswith(store + ":")]
        notes = s.get("notes") or []
        checked = sum(1 for r in s["sensors"] if r["checked"])
        if mine:
            line = "%s: ISSUE - %s" % (store, "; ".join(x.lstrip(": ") for x in mine))
        else:
            line = "%s: OK - system OK, all %d door/motion/safe sensors active this week" % (store, checked)
        if notes:
            line += ". Note: " + "; ".join(notes)
        lines.append(line)
    for st in EXPECTED_STORES:
        if st.lower() not in seen and not any(st.lower() in k for k in seen):
            lines.append("%s: not yet on the ADT login (nothing to check until ADT adds it)" % st)
    lines += ["", "What is checked: every door, motion and safe sensor had activity in the last 7 days; the panel says "
              "System OK; no low battery, tamper, malfunction, lost communication or bypass.",
              "", "- Goldilocks (Valley Pawn automations)"]
    return subject, "\n".join(lines)


def email_joshua(subject, body):
    if NO_NOTIFY:
        log("[no-notify] would email: " + subject)
        return {"ok": False, "skipped": "no-notify"}
    try:
        sys.path.insert(0, BIN)
        import goldilocks_mail
        r = goldilocks_mail.send(EMAIL_TO, subject, body, task=AGENT)
        log("email sent (%s, from %s): %s" % (r["from_mode"], r["from"], subject))
        return r
    except Exception as e:
        log("email failed: %s: %s" % (type(e).__name__, e))
        return {"ok": False, "error": str(e)[:200]}


def summary_line(problems):
    txt = "Alarm check: " + "; ".join(problems) + "."
    return txt if len(txt) <= 600 else txt[:590] + "… (more in the log)"


# ------------------------------------------------------------------------------------- main
def attempt(method):
    adc = Adc()
    if "--clear-session" in ARGS:
        for c in list(adc.s.cookies):          # simulate an expired session; keep the 2FA trusted-device cookie
            if c.name != "twoFactorAuthenticationId":
                adc.s.cookies.clear(c.domain, c.path, c.name)
        log("session cookies cleared on request (re-login test; trusted-device cookie kept)")
    if method == "browser":
        browser_login(adc)
        how = "browser-login"
    else:
        how = adc.ensure()
    try:
        res = run_checks(adc)
    except SessionExpired as e:
        log("session expired mid-run (%s) - re-login and retry" % e)
        how = adc.ensure(relogin=True) + "+relogin"
        res = run_checks(adc)
    adc.save()
    res["access"] = "%s/%s" % (method, how)
    return res


def main():
    t = now_et()
    iso = t.isocalendar()
    month = "%d-W%02d" % (iso[0], iso[1])         # ISO week key (weekly since 2026-12-14; name kept for the row tag)
    done = os.path.join(STATE, "done-" + month)
    if not FORCE:
        rd = weekly_run_day(t.date())
        if t.date() < rd or t.weekday() > 1:     # Mon (or Tue after a Monday holiday); Tue also catches up a failed Mon
            return 0
        if os.path.exists(done):
            log("already done for %s - exit" % month)
            return 0
    if LOGIN_ONLY:                              # first sign-in / 2FA trust (run through the agent for Messages access)
        try:
            adc = Adc()
            how = adc.ensure(relogin="--clear-session" in ARGS)
            log("login-only: %s, session saved" % how)
            return 0
        except Exception as e:
            log("login-only failed: %s: %s" % (type(e).__name__, e))
            return 1
    last_attempt = (t.hour, t.minute) >= LAST_ATTEMPT_AFTER
    log("start (force=%s notify=%s method=%s last_attempt=%s)" % (FORCE, not NO_NOTIFY, METHOD, last_attempt))
    methods = ["api", "browser"] if METHOD == "auto" else [METHOD]
    errors, res = [], None
    for m in methods:
        for n, wait in enumerate((0, 30, 120)):
            if wait:
                time.sleep(wait)
            try:
                res = attempt(m)
                break
            except NeedsHuman as e:
                errors.append("%s#%d: %s" % (m, n + 1, e))
                log("needs human: %s" % e)
                break
            except Exception as e:
                errors.append("%s#%d: %s: %s" % (m, n + 1, type(e).__name__, e))
                log("attempt %s#%d failed: %s: %s" % (m, n + 1, type(e).__name__, e))
                log(traceback.format_exc().strip().splitlines()[-1])
        if res:
            break
    status = {"run_at": t.isoformat(), "week": month, "forced": FORCE, "notify": not NO_NOTIFY,
              "errors": errors}
    if not res:
        status["result"] = "TECH_FAILURE"
        if last_attempt and not FORCE:
            human_queue_row(month, needs_password=any("Keychain" in e for e in errors))
            dm_joshua(FAIL_DM)
            email_joshua("Weekly alarm check - could not run", "I couldn't run this week's store alarm check "
                         "(ADT Control did not answer after several tries). It is logged and being looked at; "
                         "nothing for you to do unless asked.\n\n- Goldilocks (Valley Pawn automations)")
            status["failure_reported"] = True
        write_json(LAST_RUN, status)
        log("TECH FAILURE: " + " | ".join(errors))
        return 1
    status.update(res)
    status["result"] = "PROBLEMS" if res["problems"] else "PASS"
    # weekly since 2026-12-14: no walk test, no hold - the first successful attempt reports.
    hold = False
    for s in res["stores"]:
        log("%s: status=%s troubles=%s no_activity_7d=%s" % (s["name"], s["status"], s["troubles"] or "none",
                                                            s["no_activity_7d"] or "none"))
        for r in s["sensors"]:
            log("   %-26s %-8s %-10s last=%s %s%s" % (r["name"], r["type"], r["state"], (r["last_activity"] or "NONE")[:16],
                                                    r["last_event"] or "", "" if r["checked"] else " (not in scope)"))
    log("notifications: %s" % json.dumps(res["notifications"]))
    if res.get("missing_stores"):
        log("missing stores (not alerted): %s" % ", ".join(res["missing_stores"]))
    if hold:
        log("problems found, held until the 4:00 PM attempt (walk test may clear them): %s" % "; ".join(res["problems"]))
        write_json(LAST_RUN, status)
        return 0
    subject, body = build_email(res, month, t)
    status["email_subject"] = subject
    em = email_joshua(subject, body)
    status["email"] = {k: em.get(k) for k in ("ok", "from", "from_mode", "sent_at", "error", "skipped")}
    if res["problems"] and not em.get("ok"):
        line = summary_line(res["problems"])      # fallback only: the email did not go out
        status["dm"] = line
        status["dm_sent"] = dm_joshua(line)
    elif not res["problems"]:
        log("all checks passed")
    if SHOW:
        print("SUBJECT: " + subject + "\n" + body)
    write_json(LAST_RUN, status)
    if not FORCE:
        with open(done, "w") as f:
            f.write(t.isoformat() + " " + status["result"] + "\n")
    if SHOW:
        print(json.dumps({k: status.get(k) for k in ("result", "access", "problems", "missing_stores")}, indent=2))
    log("done: %s via %s, %d problem(s)" % (status["result"], res["access"], len(res["problems"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
