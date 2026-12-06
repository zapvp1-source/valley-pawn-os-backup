#!/usr/bin/env python3
"""gusto_session_keeper.py — keep Gusto signed in on the Mac's automation browser (built 2026-12-01).

Native agent com.valleypawn.gusto-session-keeper (wrapper bin/gusto_session_keeper.sh). No Claude at run time.

WHAT  Opens https://app.gusto.com/payroll_admin/documents in the shared automation Chrome profile
      (~/Library/Application Support/valleypawn/pw-vp, via bin/vp_browser.py — the same profile clockin_check.py
      and every other native browser script uses). If Gusto shows the documents page, it is signed in: done.
      If it shows the sign-in page, the Mac signs itself in:
        1. email jdavis@fcfpawn.com -> Continue
        2. Gusto offers Joshua's passkey first. The Mac has none, so it submits Gusto's own other choice
           ("Try another way" -> email + password). navigator.credentials is stubbed on this page so no passkey
           sheet can ever pop on Joshua's screen. The saved-email picker tile is clicked when shown.
        3. password from the macOS Keychain (service vp-gusto-password, account jdavis@fcfpawn.com; Joshua typed
           it into a private pop-up 2026-12-01 — bin/gusto_password_popup.py). Never on disk / in logs.
        4. two-step: Gusto again offers the passkey; the Mac picks "send a code" -> Text message to (XXX) XXX-4221
           and reads the code from this Mac's Messages database (Text Message Forwarding; same reader as
           alarm-health-check.py). "Remember device for 30 days" is ticked, so re-sign-ins inside 30 days need
           no code at all (kc_trusted_device_uid cookie). If a Keychain item vp-gusto-totp ever exists, an
           authenticator code is used instead (not set up). "Set up a passkey" nags -> "Ask me later", never set up.
        5. verifies it lands on app.gusto.com/payroll_admin/documents.
      Joshua keeps using "Sign in with Google" / his passkey in his own Chrome; nothing here touches that Chrome.

SCHEDULE  launchd 07:40, 11:40, 15:40, 19:40 daily (well clear of clockin-check 10:15 and the Bravo morning window).
FAILURE   a failed sign-in retries once; persistent failure (3 runs in a row) -> ONE row in Life OS/HUMAN_QUEUE.md.
          No Slack, ever. State: fleet/state/gusto-session-keeper/  Log: ~/Library/Logs/valleypawn/gusto-session-keeper.log

FLAGS
  --check         report signed-in or not; never signs in
  --dry           walk the sign-in up to the password box and print the page's form fields; types nothing secret
  --clear-session delete this profile's Gusto session cookies first (proves the re-sign-in path; keeps the
                  remember-this-device cookie unless --clear-all)
  --clear-all     with --clear-session: delete every gusto.com cookie (forces a fresh two-step code)
  --no-queue      never write HUMAN_QUEUE (tests)
"""
import datetime as dt
import json
import os
import re
import sqlite3
import subprocess
import sys
import time
import traceback

AGENT = "gusto-session-keeper"
HOME = os.path.expanduser("~")
OS_DIR = os.path.join(HOME, "Documents/Claude/Projects/Valley Pawn OS")
BIN = os.path.join(OS_DIR, "bin")
STATE = os.path.join(OS_DIR, "fleet/state", AGENT)
LAST_RUN = os.path.join(STATE, "last_run.json")
HUMAN_QUEUE = os.path.join(HOME, "Documents/Claude/Projects/Life OS/HUMAN_QUEUE.md")
LOG = os.path.join(HOME, "Library/Logs/valleypawn", AGENT + ".log")

EMAIL = "jdavis@fcfpawn.com"
PW_SVC = "vp-gusto-password"
TOTP_SVC = "vp-gusto-totp"
TARGET = "https://app.gusto.com/payroll_admin/documents"
FAILS_BEFORE_QUEUE = 3

ARGS = sys.argv[1:]
CHECK_ONLY = "--check" in ARGS
DRY = "--dry" in ARGS
CLEAR = "--clear-session" in ARGS
CLEAR_ALL = "--clear-all" in ARGS
NO_QUEUE = "--no-queue" in ARGS

NO_PASSKEY_JS = """
(() => { try {
  const deny = () => Promise.reject(new DOMException('not allowed', 'NotAllowedError'));
  if (navigator.credentials) { navigator.credentials.get = deny; navigator.credentials.create = deny; }
  if (window.PublicKeyCredential) {
    PublicKeyCredential.isUserVerifyingPlatformAuthenticatorAvailable = () => Promise.resolve(false);
    PublicKeyCredential.isConditionalMediationAvailable = () => Promise.resolve(false);
  }
} catch (e) {} })();
"""


class NeedsHuman(Exception):
    pass


def log(msg):
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    line = "%s %s" % (dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), msg)
    with open(LOG, "a") as f:
        f.write(line + "\n")
    print(line)


def keychain(svc):
    r = subprocess.run(["security", "find-generic-password", "-s", svc, "-a", EMAIL, "-w"],
                       capture_output=True, text=True, timeout=15)
    v = r.stdout.rstrip("\n")
    return v if r.returncode == 0 and v else None


def totp_code():
    secret = keychain(TOTP_SVC)
    if not secret:
        return None
    try:                                   # RFC 6238, 30 s, 6 digits, SHA-1 (stdlib; no pyotp on this Mac)
        import base64, hashlib, hmac, struct
        key = re.sub(r"[\s-]+", "", secret).upper()
        key = base64.b32decode(key + "=" * (-len(key) % 8))
        h = hmac.new(key, struct.pack(">Q", int(time.time()) // 30), hashlib.sha1).digest()
        o = h[-1] & 15
        return "%06d" % ((struct.unpack(">I", h[o:o + 4])[0] & 0x7fffffff) % 1000000)
    except Exception as e:
        log("authenticator code failed (%s) — falling back to text message" % type(e).__name__)
        return None


def sms_code_since(since_utc, timeout_s=240):
    """Newest Gusto code texted to Joshua's phone (forwarded to this Mac) after since_utc."""
    chat = os.path.join(HOME, "Library/Messages/chat.db")
    apple_epoch = dt.datetime(2001, 1, 1, tzinfo=dt.timezone.utc)
    t0 = time.time()
    while time.time() - t0 < timeout_s:
        try:
            c = sqlite3.connect("file:%s?mode=ro" % chat, uri=True)
            rows = c.execute("select m.date, m.text, m.attributedBody from message m where m.is_from_me = 0 "
                             "order by m.date desc limit 40").fetchall()
            c.close()
        except Exception as e:
            raise NeedsHuman("cannot read Messages database for the code: %s" % e)
        for d, text, blob in rows:
            d = int(d or 0)
            when = apple_epoch + dt.timedelta(seconds=d / 1e9 if d > 10 ** 12 else d)
            if when < since_utc:
                break
            body = text or (blob.decode("utf-8", "ignore") if blob else "")
            if re.search(r"gusto", body, re.I):
                m = re.search(r"\b(\d{6})\b", body) or re.search(r"\b(\d{4,8})\b", body)
                if m:
                    return m.group(1)
        time.sleep(6)
    raise NeedsHuman("Gusto code never arrived in Messages within %ds" % timeout_s)


MAIL_DIR = os.path.join(HOME, "Library/Mail/V10")


def _emlx_text(rowid):
    import glob
    import email
    from email import policy
    sub = "/".join(reversed(str(int(rowid) // 1000)))
    pats = [os.path.join(MAIL_DIR, "*", "*.mbox", "*", "Data", sub, "Messages", "%d*.emlx" % rowid),
            os.path.join(MAIL_DIR, "*", "*.mbox", "*.mbox", "*", "Data", sub, "Messages", "%d*.emlx" % rowid)]
    for pat in pats:
        for fp in glob.glob(pat):
            try:
                raw = open(fp, "rb").read()
                n, _, rest = raw.partition(b"\n")
                msg = email.message_from_bytes(rest[:int(n.strip())] if n.strip().isdigit() else rest, policy=policy.default)
                parts = []
                for part in msg.walk():
                    if part.get_content_type() in ("text/plain", "text/html"):
                        try:
                            parts.append(part.get_content())
                        except Exception:
                            pass
                return re.sub(r"<[^>]+>", " ", " ".join(parts))
            except Exception:
                continue
    return None


def mail_code_since(since_utc, timeout_s=240):
    """Newest Gusto sign-in code emailed to jdavis@fcfpawn.com after since_utc, read from this Mac's Apple Mail
    (the fcfpawn.com Gmail account syncs into Mail.app). Nudges Mail to check for new mail while waiting."""
    idx = os.path.join(MAIL_DIR, "MailData", "Envelope Index")
    t0, nudged = time.time(), 0
    while time.time() - t0 < timeout_s:
        if time.time() - nudged > 30:
            subprocess.run(["osascript", "-e", 'tell application "Mail" to check for new mail'],
                           capture_output=True, timeout=30)
            nudged = time.time()
        try:
            c = sqlite3.connect("file:%s?mode=ro" % idx, uri=True)
            rows = c.execute("select m.ROWID, m.date_received, s.subject from messages m "
                             "join subjects s on s.ROWID = m.subject join addresses a on a.ROWID = m.sender "
                             "where a.address like '%gusto.com' and m.date_received >= ? "
                             "order by m.date_received desc limit 10", (int(since_utc.timestamp()),)).fetchall()
            c.close()
        except Exception as e:
            raise NeedsHuman("cannot read Apple Mail for the code: %s" % e)
        for rowid, _, subj in rows:
            if not re.search(r"code|verif|sign.?in|secur", subj or "", re.I):
                continue
            m = re.search(r"\b(\d{6})\b", subj or "")
            text = None if m else _emlx_text(rowid)
            if text:
                m = re.search(r"(?:code|verification)[^0-9]{0,80}\b(\d{6})\b", text, re.I) or re.search(r"\b(\d{6})\b", text)
            if m:
                return m.group(1)
        time.sleep(6)
    raise NeedsHuman("Gusto code never arrived in Mail within %ds" % timeout_s)


def body(page, n=4000):
    try:
        return page.inner_text("body")[:n]
    except Exception:
        return ""


def signed_in(page):
    u = (page.url or "").lower()
    return u.startswith("https://app.gusto.com/") and "login" not in u and "/sign" not in u


def visible_fields(page):
    return page.evaluate("""[...document.querySelectorAll('input:not([type=hidden]),button,select')]
        .filter(e=>e.offsetParent).slice(0,30).map(e=>({tag:e.tagName,type:e.type||'',name:e.name||'',id:e.id||'',
        ac:e.getAttribute('autocomplete')||'',text:(e.innerText||e.getAttribute('aria-label')||'').trim().slice(0,50)}))""")


def settle(page, secs=4):
    try:
        page.wait_for_load_state("domcontentloaded", timeout=30000)
    except Exception:
        pass
    time.sleep(secs)


def selections(page):
    """Keycloak's 'Try another way' list on the current step: [(displayName, authExecId), ...]."""
    html = page.content()
    return [(m.group(1), m.group(2)) for m in
            re.finditer(r'\{[^{}]*"displayName":\s*"([^"]+)"[^{}]*"authExecId":\s*"([0-9a-f-]{36})"', html)]


def pick_method(page, prefer):
    """Leave Keycloak's passkey step by submitting another authenticator from its own selection list.
    prefer: ordered regexes matched against the selection display names (passkey/webauthn never chosen)."""
    sel = selections(page)
    log("sign-in options offered here: %s" % ", ".join(n for n, _ in sel))
    pick = None
    for rx in prefer:
        for name, eid in sel:
            if re.search(rx, name, re.I) and not re.search(r"webauthn|passkey|passwordless", name, re.I):
                pick = (name, eid)
                break
        if pick:
            break
    if not pick:
        raise RuntimeError("no non-passkey option offered (%s)" % ", ".join(n for n, _ in sel))
    ok = page.evaluate("""(id) => {
        const src = document.querySelector('form#webauth') || document.querySelector('form[action*="login-actions"]');
        if (!src) return false;
        const f = document.createElement('form'); f.method = 'post'; f.action = src.action;
        const i = document.createElement('input'); i.type = 'hidden'; i.name = 'authenticationExecution'; i.value = id;
        f.appendChild(i); document.body.appendChild(f); f.submit(); return true; }""", pick[1])
    if not ok:
        raise RuntimeError("passkey page has no form to switch from")
    log("chose '%s'" % pick[0])
    settle(page, 5)


def code_box(page):
    for sel in ["input[autocomplete=one-time-code]", "input[name*=otp i]", "input[name*=code i]", "input[id*=code i]",
                "input[inputmode=numeric]"]:
        el = page.query_selector(sel)
        if el and el.is_visible():
            return el
    return None


def tick_remember(page):
    for cb in page.query_selector_all("input[type=checkbox]"):
        try:
            lab = page.evaluate("""(e)=>{const l=e.id&&document.querySelector('label[for="'+e.id+'"]');
                return ((l&&l.innerText)||(e.closest('label')&&e.closest('label').innerText)||e.name||'')}""", cb)
            if re.search(r"remember|trust|don.?t ask", lab or "", re.I) and not cb.is_checked():
                try:
                    cb.check(timeout=4000)
                except Exception:
                    cb.evaluate("e=>{e.checked=true;e.dispatchEvent(new Event('change',{bubbles:true}))}")
                log("ticked '%s'" % (lab or "").strip()[:40])
        except Exception:
            pass


def submit(page, field):
    btn = None
    for sel in ["button[type=submit]:visible", "input[type=submit]:visible", "button[name*=continue i]:visible"]:
        try:
            b = page.locator(sel).first
            if b.count():
                btn = b
                break
        except Exception:
            pass
    if btn:
        btn.click(timeout=15000)
    else:
        field.press("Enter")
    settle(page, 6)


def two_step(page, since=None):
    """Handle a two-step screen if present. Returns True if one was handled."""
    low = body(page).lower()
    box = code_box(page)
    if not box and not re.search(r"verification code|two-step|two-factor|security code|one-time", low):
        return False
    # prefer authenticator if offered and we hold a key; else text message
    since = since or dt.datetime.now(dt.timezone.utc) - dt.timedelta(seconds=20)
    code = None
    if keychain(TOTP_SVC):
        for label in ["authenticator", "Authenticator app", "Use authenticator"]:
            try:
                el = page.get_by_text(re.compile(label, re.I)).first
                if el.count() and el.is_visible() and not code_box(page):
                    el.click(timeout=4000)
                    settle(page, 3)
                    break
            except Exception:
                pass
        code = totp_code() if code_box(page) and re.search(r"authenticator|app", body(page).lower()) else None
    if not code:
        if not code_box(page):     # a "send code" choice screen
            for label in [r"text", r"sms", r"send code", r"send"]:
                try:
                    el = page.get_by_role("button", name=re.compile(label, re.I)).first
                    if el.count() and el.is_visible():
                        since = dt.datetime.now(dt.timezone.utc) - dt.timedelta(seconds=5)
                        el.click(timeout=5000)
                        settle(page, 4)
                        break
                except Exception:
                    pass
        low2 = body(page).lower()
        log("code page: %s" % body(page, 300).replace("\n", " | "))
        if re.search(r"e-?mail|sent (a code|it) to j|@fcfpawn|j\*+", low2) and not re.search(r"text message|sms|phone ending", low2):
            code = mail_code_since(since)
            log("two-step code read from Mail (emailed to jdavis@fcfpawn.com)")
        else:
            code = sms_code_since(since)
            log("two-step code read from Messages")
    else:
        log("two-step code from authenticator key")
    box = code_box(page)
    if not box:
        raise RuntimeError("two-step page has no code box")
    tick_remember(page)
    box.fill(code)
    code = None
    tick_remember(page)
    submit(page, box)
    return True


def sign_in(page):
    """State machine over Gusto's Keycloak pages until app.gusto.com is reached."""
    pw = keychain(PW_SVC)
    if not pw and not DRY:
        raise NeedsHuman("no Gusto password in Keychain")
    pw_done = False
    second = [r"delivery", r"sms|text|phone", r"email", r"otp|authenticator|totp|app"]
    if keychain(TOTP_SVC):
        second = [r"otp|authenticator|totp|app", r"delivery", r"sms|text|phone", r"email"]
    for step in range(12):
        settle(page, 2)
        if os.environ.get("GUSTO_DUMP"):
            try:
                open(os.path.join(os.environ["GUSTO_DUMP"], "step%02d.html" % step), "w").write(page.url + "\n" + page.content())
            except Exception:
                pass
        if signed_in(page):
            break
        low = body(page).lower()
        em = page.query_selector("input#email") or page.query_selector("input[type=email]")
        pbox = page.query_selector("input[type=password]")
        if pbox and pbox.is_visible():
            if DRY:
                log("DRY at %s\n%s\n%s" % (page.url[:90], body(page, 600), json.dumps(visible_fields(page), indent=0)))
                return
            if pw_done and re.search(r"incorrect|invalid|wrong", low):
                raise NeedsHuman("Gusto says the saved password is wrong")
            pbox.fill(pw)
            pw_done = True
            tick_remember(page)
            submit(page, pbox)
            continue
        if em and em.is_visible():
            em.fill(EMAIL)
            page.click("button[name=btn-continue], button[type=submit]")
            settle(page, 5)
            continue
        tile = page.query_selector("button[data-testid^=select-saved-email]")
        if tile and tile.is_visible() and EMAIL in (tile.inner_text() or "").lower():
            tile.click(timeout=10000)          # Gusto's saved-email picker
            settle(page, 5)
            continue
        if os.environ.get("GUSTO_STOP_AT_CODE") and ("delivery" in page.url or re.search(r"how .*(get|receive|send)|choose .*(method|how)|text message|email me", low)):
            log("STOP (inspection): %s | %s" % (page.url[:90], body(page, 500).replace("\n", " | ")))
            log(json.dumps(visible_fields(page)))
            return
        radios = page.query_selector_all("input[type=radio][name=deliveryMethod]")
        if radios:                              # "Select method to send code to (XXX) XXX-4221": Text message
            chosen = False
            for r in radios:
                lab = page.evaluate("""(e)=>{const l=e.id&&document.querySelector('label[for="'+CSS.escape(e.id)+'"]');
                    return ((l&&l.innerText)||(e.closest('label')&&e.closest('label').innerText)||e.value||'')}""", r)
                if re.search(r"text|sms", lab or "", re.I):
                    try:
                        r.check(timeout=4000)
                    except Exception:
                        r.evaluate("e=>e.click()")
                    chosen = True
                    break
            if not chosen:
                raise RuntimeError("no Text message option on the code-delivery page")
            sent_at = dt.datetime.now(dt.timezone.utc) - dt.timedelta(seconds=5)
            page.locator("button[type=submit]:visible").first.click(timeout=10000)
            log("asked Gusto to text the code to (XXX) XXX-4221")
            settle(page, 5)
            two_step(page, sent_at)
            continue
        if code_box(page):
            two_step(page)
            continue
        if "passkey" in low and selections(page):
            tick_remember(page)
            pick_method(page, second if pw_done else [r"password"] + second)
            continue
        if two_step(page):
            continue
        # interstitials — click the obvious continue
        tick_remember(page)
        clicked = False
        for label in [r"^ask me later", r"^not now", r"^skip", r"^continue$", r"^remember", r"^trust", r"^done$"]:   # never "Let's do it" (passkey setup)
            try:
                el = page.get_by_role("button", name=re.compile(label, re.I)).first
                if not el.count():
                    el = page.get_by_role("link", name=re.compile(label, re.I)).first
                if el.count() and el.is_visible():
                    el.click(timeout=5000)
                    settle(page, 5)
                    clicked = True
                    break
            except Exception:
                pass
        if not clicked:
            raise RuntimeError("stuck on sign-in page (at %s: %s)" % (page.url[:80], body(page, 300).replace("\n", " | ")))
    pw = None
    if not signed_in(page):
        raise RuntimeError("did not reach Gusto after sign-in (at %s: %s)" % (page.url[:80], body(page, 300).replace("\n", " | ")))
    if "/payroll_admin/documents" not in page.url:
        page.goto(TARGET, timeout=60000)
        settle(page, 4)


def clear_cookies(ctx):
    cookies = ctx.cookies(["https://app.gusto.com", "https://login.gusto.com", "https://gusto.com"])
    keep = [] if CLEAR_ALL else [c for c in cookies if re.search(r"^(kc_trusted_device_uid|device_uuid|saved_emails_cookie|prepopulate_remember_device)$", c["name"])]
    # clear_cookies(domain=...) exists in newer Playwright; fall back to clearing all and re-adding non-gusto ones
    try:
        ctx.clear_cookies(domain=re.compile(r"gusto\.com$"))
    except Exception:
        others = [c for c in ctx.cookies() if not c["domain"].lstrip(".").endswith("gusto.com")]
        ctx.clear_cookies()
        if others:
            ctx.add_cookies(others)
    if keep:
        ctx.add_cookies(keep)
    log("cleared %d gusto.com cookies (kept %d device cookies: %s)" % (len(cookies) - len(keep), len(keep),
        ",".join(c["name"] for c in keep) or "none"))


def run_once():
    sys.path.insert(0, BIN)
    import vp_browser
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        ctx = vp_browser.launch(p)
        try:
            page = ctx.new_page()
            page.add_init_script(NO_PASSKEY_JS)
            if CLEAR:
                clear_cookies(ctx)
            page.goto(TARGET, timeout=60000)
            settle(page, 6)
            if signed_in(page):
                log("already signed in (%s)" % page.url.split("?")[0])
                return "signed_in"
            if CHECK_ONLY:
                return "signed_out"
            log("Gusto signed out — signing in")
            sign_in(page)
            if DRY:
                return "dry"
            page.goto(TARGET, timeout=60000)
            settle(page, 5)
            if not signed_in(page):
                raise RuntimeError("signed in but documents page bounced to %s" % page.url[:80])
            log("landed on %s" % page.url.split("?")[0])
            return "signed_in_now"
        finally:
            try:
                page.close()
            except Exception:
                pass
            ctx.close()


def human_queue_row(reason):
    if NO_QUEUE:
        log("[no-queue] would add HUMAN_QUEUE row: " + reason)
        return
    tag = "<!-- gusto-session-keeper -->"
    try:
        with open(HUMAN_QUEUE) as f:
            txt = f.read()
        if tag in txt and "OPEN %s" % tag in txt:
            return
        if "password" in reason.lower():
            what = ("**Gusto — the Mac's saved Gusto password stopped working (~1 min).** Tell Claude \"save the Gusto "
                    "password\" and type it into the private box that pops up.")
        else:
            what = "**Gusto — the Mac couldn't keep itself signed in to Gusto.** Claude is on it; nothing to do unless asked."
        with open(HUMAN_QUEUE, "a") as f:
            f.write("| %s | [SIGN-IN] %s | Gusto automations (clock-in check, uploads) | %s | OPEN %s |\n"
                    % (dt.date.today().isoformat(), what, dt.date.today().isoformat(), tag))
    except Exception as e:
        log("HUMAN_QUEUE write failed: %s" % e)


def main():
    os.makedirs(STATE, exist_ok=True)
    try:
        prev = json.load(open(LAST_RUN))
    except Exception:
        prev = {}
    result, err = None, None
    for attempt in (1, 2):
        try:
            result = run_once()
            err = None
            break
        except NeedsHuman as e:
            err = "needs-human: %s" % e
            break
        except Exception as e:
            err = "%s: %s" % (type(e).__name__, str(e)[:300])
            log("attempt %d failed: %s" % (attempt, err))
            if os.environ.get("VP_DEBUG"):
                log(traceback.format_exc())
            if CHECK_ONLY or DRY:
                break
            time.sleep(30)
    fails = 0 if not err else int(prev.get("consecutive_failures", 0)) + 1
    rec = {"at": dt.datetime.now().isoformat(timespec="seconds"), "result": result, "error": err,
           "consecutive_failures": fails, "flags": ARGS}
    if result == "signed_in_now":
        rec["last_sign_in"] = rec["at"]
    elif prev.get("last_sign_in"):
        rec["last_sign_in"] = prev["last_sign_in"]
    if not (CHECK_ONLY or DRY):
        with open(LAST_RUN, "w") as f:
            json.dump(rec, f, indent=1)
    log("result=%s%s" % (result, (" error=" + err) if err else ""))
    if err and not (CHECK_ONLY or DRY) and (fails >= FAILS_BEFORE_QUEUE or err.startswith("needs-human")):
        human_queue_row(err)
    return 0 if not err else 1


if __name__ == "__main__":
    sys.exit(main())
