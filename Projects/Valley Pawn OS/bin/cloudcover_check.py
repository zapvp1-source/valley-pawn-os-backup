#!/usr/bin/env python3
"""cloudcover_check.py — native replacement for Cowork `daily-cloudcover-check` (Mon-Sat 10:25 ET ->
#basics C0CCH89BUNL; Wednesday = Culpeper + Roanoke only). Built 2026-10-14 (Mac-first).

WHY: the cloud copy (trig_017ef3AnQBKcnqSdKUztYWLA) has no Chrome on the Mac, so it posted 5 h late on
10/13 and nothing on 10/14. This reads the same data on the Mac.

HOW (no screen, never types a password):
  1 Opens the ONE shared automation profile ~/Library/Application Support/valleypawn/pw-vp in the installed
    Google Chrome through bin/vp_browser.py (2026-10-19: a real window parked off-screen, real keychain; the
    recipe whose sign-in persistence is proven in vp_browser.py's docstring). That profile is signed in ONCE
    by Joshua with bin/vp_signin_front.sh. Not signed in -> ONE ledger row, nothing posted, stop.
    CC_HEADLESS=1 forces headless for experiments.
  2 CloudCover status from CloudCover's own JSON API — the same two calls the zones dashboard makes
    (found 2026-10-14 from the dashboard's network calls): GET api.cloudcovermusic.com/streams/enhanced
    (zones) and GET /device-state/device/list?ids=<deviceids> (now playing).
    2026-10-20 FIX: replaying those calls from Python with the cookie values as the Authorization header
    got HTTP 403 on the first signed-in run (the SPA sends more than that header). So the script now
    (a) CAPTURES the SPA's own responses to those two endpoints while the zones page loads (Playwright
    response events — the browser sends exactly what the SPA sends), (b) if one is missing, REPLAYS it
    with fetch() INSIDE the page context using the request headers the SPA used (header values stay in
    the browser; only header NAMES are ever logged), and (c) if the API still gives nothing, falls back
    to the dashboard DOM (the SKILL's own extractor, DOM_JS), which carries streaming + now playing.
    Nothing about the session is written anywhere.
    Streaming = state "playing" AND the player reported within the last 20 min (the dashboard shows a
    zone whose last report is stale as not streaming: 10/14 Harrisonburg "playing" since 01:20 UTC =
    dashboard grey). The dashboard DOM is also read with the SKILL's own extractor as a cross-check;
    a disagreement is logged (the API value is used).
  3 Speaker volume: each store's Google Home devices page (fullcirclepawn@gmail.com, same profile),
    5 s wait, the SKILL's regex `Volume (\\d+)%`, no clicks. Missing -> "🔊 —" (the SKILL's rule). If
    Google is not signed in at all, the post still goes out with dashes and ONE ledger row asks for the
    one-time Google sign-in.
  4 Post the SKILL's exact format to #basics (dedupe: today's header already there = no repost).
    After 13:25 ET (the scorecard's grace) it does NOT post a stale "10:00 AM" snapshot: ledger row.

  cloudcover_check.py --render [--date D] [--from-capture FILE]   prints the post, writes/posts nothing
  cloudcover_check.py --send                                       (launchd wrapper; gated by vp_live.sh)
Failure policy v3: one FAILURE_LEDGER row, never a DM, never a failure note in any channel.
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

AGENT = "daily-cloudcover-check"
ET = ZoneInfo("America/New_York")
HOME = os.path.expanduser("~")
OS_DIR = os.path.join(HOME, "Documents/Claude/Projects/Valley Pawn OS")
BIN = os.path.join(OS_DIR, "bin")
LEDGER = os.path.join(OS_DIR, "fleet", "FAILURE_LEDGER.md")
STATE = os.path.join(OS_DIR, "fleet", "state", "cloudcover")
import vp_browser  # the one automation profile + launch recipe (2026-10-19)
PROFILE = vp_browser.PROFILE
CH = "C0CCH89BUNL"  # #basics (Joshua 10/23: nothing posts to #general)
API = "https://api.cloudcovermusic.com"
ZONES_URL = "https://tune.cloudcovermusic.com/#/admin/zones"
STALE_MIN = 20
POST_CUTOFF = (13, 25)
# dashboard order (by CloudCover location username) — the order of every live post
ALL5 = [("Harrisonburg", "Harrisonburg"), ("Lexington1", "Lexington"), ("Roanoke1", "Roanoke"),
        ("SandiPepper", "Culpeper"), ("Waynesboro1", "Waynesboro")]
WED = [("Harrisonburg", "Harrisonburg"), ("Roanoke1", "Roanoke"), ("SandiPepper", "Culpeper"), ("Waynesboro1", "Waynesboro")]  # Wed: all but Lexington (HAR open Wed from 11/29, Joshua; WAY from 10/14)
HOMES = {
    "Harrisonburg": "1-a4ed529501c13a26764e6df9f4d6508e4fc88e0bb25ec02a61d87597442fbba2",
    "Lexington": "1-f6f4392e095ca9169d3e5c4e8dfaec55b7587a28744cbf0af20b30009648bd3d",
    "Culpeper": "1-8567d747ce9987f177a24524772591264b3b242f5f709024934038bc65ce80e6",
    "Roanoke": "1-4dcee6f564dd8273f312795185b5653a829b69f2b13c1df0bd77e73864ab4d42",
    "Waynesboro": "1-db0b52f0fc4e4447696f44c382c5ab0664e57f19fee97ebdbb62f664236f85cc",
}
DOM_JS = """() => {
  const knownBrowsers = ['Chrome', 'MS-Edge-Chromium', 'Firefox', 'Safari'];
  return Array.from(document.querySelectorAll('app-zones-table-row')).map(row => {
    const locEl = row.querySelector('.location-username'); if (!locEl) return null;
    const k = locEl.innerText.trim();
    const lines = row.innerText.trim().split('\\n').map(l => l.trim()).filter(l => l.length > 0);
    const f = lines.filter(l => l !== k && l !== 'Zone 1' && !knownBrowsers.includes(l) && !/^check_box/.test(l));  // 12/03: skip checkbox icon text
    return {location: k, streaming: !!row.querySelector('.text-success'), song: f[0] || null,
            artist: f[1] || null, playlist: f.slice(2).join(' ') || null};
  }).filter(Boolean);
}"""

RENDER = "--render" in sys.argv
# --test-signedout (2026-12-03): runs the signed-out path in a throwaway, cookie-less browser context. Writes no
# ledger/state, never posts to #basics, and sends the DM marked as a TEST so the alert path can be proven.
TEST_SO = "--test-signedout" in sys.argv


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def log(*a):
    print(dt.datetime.now(ET).strftime("%Y-%m-%d %H:%M:%S"), *a, flush=True)


def ledger(sentence, needs="no"):
    if RENDER or TEST_SO:
        log("[render] would write ledger row:", sentence, "| NEEDS_HUMAN:", needs)
        return
    with open(LEDGER, "a") as f:
        f.write("| %s (native) | %s | %s | NEEDS_HUMAN: %s | OPEN |\n"
                % (dt.datetime.now(ET).strftime("%Y-%m-%d %H:%M ET"), AGENT, sentence, needs))
    log("LEDGER:", sentence)


def once_per_day(key):
    """True the first time `key` is seen today (so a sign-in ask is one ledger row a day, not one per run)."""
    if RENDER or TEST_SO:
        return True
    os.makedirs(STATE, exist_ok=True)
    p = os.path.join(STATE, "%s-%s" % (key, dt.datetime.now(ET).date()))
    if os.path.exists(p):
        return False
    open(p, "w").close()
    return True


def stores_for(day):
    wd = day.weekday()
    if wd == 6:
        return []
    return WED if wd == 2 else ALL5


def api_get(path, auth):
    """Legacy direct replay (kept for --from-capture era tooling; NOT used by the live read since 2026-10-20: 403)."""
    req = urllib.request.Request(API + path, headers={"Authorization": auth, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


STREAMS_PATH = "/streams/enhanced"
STATE_PATH = "/device-state/device/list"
FETCH_JS = """async ([u, h]) => {
  try {
    const r = await fetch(u, {method: 'GET', headers: h, credentials: 'include'});
    const t = await r.text();
    return {status: r.status, body: t};
  } catch (e) { return {status: 0, body: '', error: String(e)}; }
}"""


class ApiCapture:
    """Collects the SPA's own calls to the two API endpoints (responses + the request headers it sent)."""

    def __init__(self):
        self.responses = {STREAMS_PATH: [], STATE_PATH: []}
        self.headers = {STREAMS_PATH: None, STATE_PATH: None}

    def on_response(self, resp):
        try:
            url = resp.url
            if "api.cloudcovermusic.com" not in url:
                return
            for key in (STREAMS_PATH, STATE_PATH):
                if key in url:
                    self.responses[key].append(resp)
                    if self.headers[key] is None:
                        self.headers[key] = dict(resp.request.headers)
        except Exception:
            pass

    def header_names(self, key):
        h = self.headers.get(key) or {}
        # names only, plus the auth scheme word if the value has one (never the value itself)
        out = []
        for k, v in h.items():
            if k.lower() == "authorization":
                out.append("authorization(%s)" % (v.split(" ", 1)[0] if " " in v else "raw"))
            else:
                out.append(k.lower())
        return sorted(out)

    def body(self, key):
        """Latest OK response body as JSON, or None."""
        for resp in reversed(self.responses.get(key) or []):
            try:
                if resp.ok:
                    return resp.json()
            except Exception:
                continue
        return None


def fetch_in_page(page, url, headers):
    """GET `url` from inside the page (the browser adds Origin/Referer/UA/cookies itself). -> (status, json|None)."""
    h = {k: v for k, v in (headers or {}).items() if k.lower() in ("authorization", "accept", "x-requested-with")}
    h.setdefault("Accept", "application/json, text/plain, */*")
    r = page.evaluate(FETCH_JS, [url, h])
    try:
        return r.get("status"), json.loads(r.get("body") or "")
    except Exception:
        return r.get("status"), None


def zones_from_dom(dom):
    """Fallback: the dashboard DOM alone (streaming + now playing; the DOM_JS 'playlist' is already
    '<playlist> Rotation <On|Off>'). Used only when the API gave nothing."""
    out = {}
    for d in dom or []:
        if not d.get("location"):
            continue
        out[d["location"]] = {"streaming": bool(d.get("streaming")), "song": d.get("song") if d.get("streaming") else None,
                              "artist": d.get("artist") if d.get("streaming") else None,
                              "playlist": d.get("playlist") if d.get("streaming") else None,
                              "last_update": None, "state": "dom"}
    return out


def parse_ts(s):
    try:
        return dt.datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc)
    except Exception:
        return None


def zones_from_api(streams, states, now_utc):
    """-> {location_username: {streaming, song, artist, playlist}} built from the two API payloads."""
    by_stream = {d.get("streamid"): d for d in states}
    out = {}
    for s in streams:
        d = by_stream.get(s.get("streamid")) or {}
        m = d.get("media") or {}
        last = parse_ts(d.get("lastUpdate") or "")
        fresh = last is not None and (now_utc - last) <= dt.timedelta(minutes=STALE_MIN)
        rotation = "Off" if not s.get("crossfade_enabled") else "On"
        pl = ("%s Rotation %s" % (m.get("playlist"), rotation)) if m.get("playlist") else None
        out[s.get("username")] = {"streaming": d.get("state") == "playing" and fresh,
                                  "song": m.get("title"), "artist": m.get("artist"), "playlist": pl,
                                  "last_update": d.get("lastUpdate"), "state": d.get("state")}
    return out


def build_post(day, stores, zones, vols):
    wed = day.weekday() == 2
    head = "🎵 *Cloud Cover Music Check — %s, %s %d, %d @ 10:00 AM*" % (
        day.strftime("%A"), day.strftime("%B"), day.day, day.year)
    lines, down = [], 0
    for key, name in stores:
        z = zones.get(key) or {}
        v = vols.get(name)
        spk = ("🔊 Speaker %s%%" % v) if v else "🔊 —"
        if z.get("streaming") and z.get("song"):
            pl = " _(%s)_" % z["playlist"] if z.get("playlist") else ""
            lines.append('🟢 *%s* — "%s" · %s%s | %s' % (name, z["song"], z.get("artist") or "", pl, spk))
        else:
            down += 1
            lines.append("🔴 *%s* — NOT STREAMING ⚠️ | %s" % (name, spk))
    if down == 0:
        status = "✅ All open stores streaming" if wed else "✅ All locations streaming"
    else:
        status = ("🚨 %d store(s) NOT streaming" if wed else "🚨 %d location(s) NOT streaming") % down
    return "%s\n\n%s\n\n%s" % (head, status, "\n".join(lines)), head


# ---------- self-heal sign-in (added 2026-12-03 after an 11/24-12/03 silent outage) ----------
# The CloudCover session in the automation profile expired on 11/24 and the check only wrote a ledger row a day
# for 9 days. Chrome's password manager in that profile already holds the CloudCover login, so the check now signs
# itself back in the same way northwest_check.py does: wait for Chrome to autofill, one neutral click (the user
# gesture Chrome needs before it exposes the filled values), then press "Log in". The script never reads, logs or
# types a credential: it only checks booleans (filled yes/no).
FORM_JS = """() => {
  const q = s => Array.from(document.querySelectorAll(s));
  const user = q('input[type=email], input[type=text]')[0] || null;
  const pass = q('input[type=password]')[0] || null;
  const af = el => !!el && (el.matches(':-webkit-autofill') || el.matches(':autofill'));
  const btn = q('button, input[type=submit]').find(b => /^log ?in$|^sign ?in$/i.test((b.innerText || b.value || '').trim())) || null;
  return {user_filled: !!(user && user.value.length), pass_filled: !!(pass && pass.value.length),
          pass_autofill: af(pass), button: !!btn, button_enabled: !!(btn && !btn.disabled)};
}"""


def signed_out(page):
    try:
        return "/login" in page.url or bool(page.query_selector("input[type=password]"))
    except Exception:
        return True


def autofill_signin(page):
    """Sign back in with Chrome's saved CloudCover login. Returns True when the zones dashboard loads."""
    try:
        page.wait_for_selector("input[type=password]", timeout=20000)
        st = page.evaluate(FORM_JS)
        for _ in range(15):
            if st.get("pass_filled") or st.get("pass_autofill"):
                break
            page.wait_for_timeout(1000)
            st = page.evaluate(FORM_JS)
        try:
            page.mouse.click(5, 5)          # the user gesture that lets the page see Chrome's filled values
        except Exception:
            pass
        for _ in range(8):
            page.wait_for_timeout(1000)
            st = page.evaluate(FORM_JS)
            if st.get("pass_filled") and st.get("user_filled"):
                break
        log("autofill:", json.dumps(st))
        if not (st.get("pass_filled") and st.get("user_filled")):
            return False
        page.evaluate("""() => { for (const el of document.querySelectorAll('input')) {
            el.dispatchEvent(new Event('input', {bubbles: true})); el.dispatchEvent(new Event('change', {bubbles: true})); } }""")
        page.wait_for_timeout(800)
        btn = page.query_selector("button:has-text('Log in')") or page.query_selector("button[type=submit]")
        if not btn:
            return False
        btn.click(timeout=10000)
        page.wait_for_timeout(6000)
        if signed_out(page):
            try:
                page.goto(ZONES_URL, wait_until="domcontentloaded", timeout=60000)
            except Exception:
                pass
        page.wait_for_selector("app-zones-table-row", timeout=45000)
        log("self-heal: signed back in to CloudCover with Chrome's saved login")
        return True
    except Exception as e:
        log("self-heal sign-in failed:", str(e)[:200])
        return False


def alert_joshua(text):
    """ONE plain-language Slack DM to Joshua per outage (Joshua 2026-12-03: the check must never die silently again).
    Cleared by clear_alert() on the next good post, so a new outage alerts again."""
    if RENDER:
        log("[render] would DM Joshua:", text)
        return
    if TEST_SO:
        r = subprocess.run(["/usr/bin/python3", os.path.join(BIN, "vp_slack.py"), "dm",
                            "TEST, please ignore (Claude is checking the alert works). This is what you'd get:\n\n" + text],
                           capture_output=True, text=True, env=dict(os.environ, VP_TASK=AGENT))
        log("TEST alert DM:", "sent " + r.stdout.strip() if r.returncode == 0 else "FAILED " + (r.stderr or r.stdout).strip()[:200])
        return
    os.makedirs(STATE, exist_ok=True)
    flag = os.path.join(STATE, "alert-open")
    if os.path.exists(flag):
        return
    r = subprocess.run(["/usr/bin/python3", os.path.join(BIN, "vp_slack.py"), "dm", text],
                       capture_output=True, text=True, env=dict(os.environ, VP_TASK=AGENT))
    if r.returncode == 0:
        open(flag, "w").write(dt.datetime.now(ET).isoformat())
        log("alerted Joshua by DM")
    else:
        log("alert DM failed:", (r.stderr or r.stdout).strip()[:200])


def clear_alert():
    try:
        os.remove(os.path.join(STATE, "alert-open"))
    except FileNotFoundError:
        pass


SIGNIN_ALERT = ("The Cloud Cover music check is signed out of Cloud Cover and could not sign itself back in, so today's "
                "#basics post did not go out. It needs you to sign in to Cloud Cover once on the Mac Studio (about a minute). "
                "Tell Claude \"sign in to Cloud Cover\" and it will open the window for you.")


def read_live(day, stores):
    """Playwright pass over the dedicated profile. Returns (zones, vols, dom, notes) or raises SystemExit."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        ledger("The Cloud Cover music check could not run because the automation browser is not installed on the Mac.",
               "no")
        sys.exit(3)
    notes, vols, dom = [], {}, []
    with sync_playwright() as p:
        try:
            ctx = vp_browser.launch(p, headless=vp_browser.headless_from_env("CC_HEADLESS"))
        except Exception as e:
            log("launch failed:", str(e)[:300])
            ledger("The Cloud Cover music check could not open its automation browser (it may be open for sign-in), so nothing was posted.")
            sys.exit(3)
        try:
            page = vp_browser.first_page(ctx)
            test_ctx = None
            if TEST_SO:
                test_ctx = ctx.browser.new_context()
                page = test_ctx.new_page()
                log("TEST: using a throwaway signed-out browser context")
            cap = ApiCapture()
            page.on("response", cap.on_response)
            try:
                page.goto(ZONES_URL, wait_until="domcontentloaded", timeout=60000)
            except Exception as e:   # a signed-out session redirects to #/login and aborts this navigation
                log("zones goto:", str(e).splitlines()[0][:160])
            try:
                page.wait_for_selector("app-zones-table-row, input[type=password]", timeout=30000)
            except Exception:
                pass
            page.wait_for_timeout(3000)
            # give the dashboard's device-state poll a moment to happen (it follows the streams call)
            for _ in range(10):
                if cap.body(STREAMS_PATH) is not None and cap.body(STATE_PATH) is not None:
                    break
                page.wait_for_timeout(1000)
            if "--diag" in sys.argv:
                log("diag pre-check url:", page.url.split("?")[0], "| pw field:", bool(page.query_selector("input[type=password]")),
                    "| cookie domains:", sorted({c["domain"] for c in ctx.cookies()})[:20])
            if signed_out(page) and autofill_signin(page):
                for _ in range(15):
                    if cap.body(STREAMS_PATH) is not None and cap.body(STATE_PATH) is not None:
                        break
                    page.wait_for_timeout(1000)
            if signed_out(page):
                alert_joshua(SIGNIN_ALERT)
                if once_per_day("signin-cloudcover"):
                    ledger("CloudCover needs a one-time sign-in in the automation browser",
                           "yes, run bin/vp_signin_front.sh and sign in to CloudCover once in that window, then quit it")
                sys.exit(4)
            ck = {c["name"]: c["value"] for c in ctx.cookies("https://tune.cloudcovermusic.com")}
            if "--diag" in sys.argv:   # names only, never values
                log("diag url:", page.url.split("?")[0], "| pw field:", bool(page.query_selector("input[type=password]")),
                    "| tune cookies:", sorted(ck), "| all cookie domains:",
                    sorted({c["domain"] for c in ctx.cookies()})[:15])
            auth, tok = ck.get("Authorization"), ck.get("Token")
            if auth:
                auth = urllib.parse.unquote(auth)
            if not auth or not tok:
                if once_per_day("signin-cloudcover"):
                    ledger("CloudCover needs a one-time sign-in in the automation browser",
                           "yes, run bin/vp_signin_front.sh and sign in to CloudCover once in that window, then quit it")
                sys.exit(4)
            try:
                dom = page.evaluate(DOM_JS)
            except Exception as e:
                notes.append("dom read failed: %s" % str(e)[:120])
            if "--diag" in sys.argv:
                log("diag api capture: streams responses=%d state responses=%d | streams req headers=%s | state req headers=%s | dom rows=%d"
                    % (len(cap.responses[STREAMS_PATH]), len(cap.responses[STATE_PATH]),
                       cap.header_names(STREAMS_PATH), cap.header_names(STATE_PATH), len(dom or [])))
            # (a) the SPA's own responses
            streams_doc = cap.body(STREAMS_PATH)
            states_doc = cap.body(STATE_PATH)
            source = "api-captured"
            # (b) replay inside the page with the SPA's own request headers
            if streams_doc is None:
                hdr = cap.headers.get(STREAMS_PATH) or {"Authorization": auth}
                st, streams_doc = fetch_in_page(page, API + STREAMS_PATH + "?page=1", hdr)
                notes.append("streams replayed in page: HTTP %s %s" % (st, "ok" if streams_doc else "no body"))
                source = "api-replayed"
            streams = (streams_doc or {}).get("streams") or []
            if streams and states_doc is None:
                ids = [str(s["deviceid"]) for s in streams if s.get("deviceid")]
                hdr = cap.headers.get(STATE_PATH)
                tries = [hdr] if hdr else [{"Authorization": urllib.parse.unquote(tok)}, {"Authorization": "Bearer " + urllib.parse.unquote(tok)}]
                for h in tries:
                    st, states_doc = fetch_in_page(page, API + STATE_PATH + "?ids=" + ",".join(ids), h)
                    notes.append("device-state replayed in page: HTTP %s %s" % (st, "ok" if states_doc else "no body"))
                    if states_doc:
                        break
                source = "api-replayed"
            states = (states_doc or {}).get("DeviceState") or []
            if streams and states:
                zones = zones_from_api(streams, states, dt.datetime.now(dt.timezone.utc))
            elif dom:
                # (c) the dashboard itself — the SKILL's own read; cross-check becomes moot
                zones = zones_from_dom(dom)
                source = "dom"
                notes.append("API unavailable (streams=%d, states=%d) — zones read from the dashboard DOM" % (len(streams), len(states)))
            else:
                zones = {}
            log("zones source:", source, "| zones:", len(zones))
            # Google Home speaker volumes (no clicks — the SKILL's rule)
            google_out = 0
            for _key, name in stores:
                v = None
                for u in ("1", "0"):
                    try:
                        page.goto("https://home.google.com/u/%s/home/%s/devices" % (u, HOMES[name]),
                                  wait_until="domcontentloaded", timeout=45000)
                        page.wait_for_timeout(5000)
                        if "accounts.google.com" in page.url:
                            google_out += 1
                            continue
                        m = re.search(r"Volume (\d+)%", page.inner_text("body"))
                        if m:
                            v = m.group(1)
                            break
                    except Exception as e:
                        notes.append("home %s u/%s: %s" % (name, u, str(e)[:80]))
                vols[name] = v
                if "--diag" in sys.argv:
                    log("diag home %s: volume=%s url=%s" % (name, v, page.url.split("?")[0][:110]))
                    if v is None:
                        try:
                            os.makedirs(os.path.join(OS_DIR, "fleet", "test_output", "cloudcover_render"), exist_ok=True)
                            with open(os.path.join(OS_DIR, "fleet", "test_output", "cloudcover_render", "home-%s.txt" % name), "w") as f:
                                f.write(page.url + "\n\n" + page.inner_text("body")[:8000])
                        except Exception:
                            pass
            log("speaker volumes:", vols)
            if google_out >= 2 * len(stores) and once_per_day("signin-google"):
                ledger("The Cloud Cover music check posted without speaker volumes because Google Home needs a one-time sign-in in the automation browser",
                       "yes, run bin/vp_signin_front.sh and sign in to Google as fullcirclepawn@gmail.com once in that window, then quit it")
        finally:
            if TEST_SO and test_ctx is not None:
                try:
                    test_ctx.close()
                except Exception:
                    pass
            vp_browser.close(ctx)
    return zones, vols, dom, notes


def cross_check(dom, zones, stores):
    diffs = []
    dmap = {d.get("location"): d for d in dom or []}
    for key, name in stores:
        d, z = dmap.get(key), zones.get(key) or {}
        if d is None:
            continue
        if bool(d.get("streaming")) != bool(z.get("streaming")):
            diffs.append("%s streaming dom=%s api=%s (last report %s)" % (name, d.get("streaming"), z.get("streaming"), z.get("last_update")))
        elif d.get("streaming") and (d.get("song") != z.get("song") or d.get("playlist") != z.get("playlist")):
            diffs.append("%s now-playing dom=%r/%r api=%r/%r (song changed between reads?)"
                         % (name, d.get("song"), d.get("playlist"), z.get("song"), z.get("playlist")))
    return diffs


def main():
    now = dt.datetime.now(ET)
    day = dt.date.fromisoformat(arg("--date")) if arg("--date") else now.date()
    stores = stores_for(day)
    if not stores:
        log("Sunday — no stores open, nothing to check")
        return 0
    cap = arg("--from-capture")
    if cap:
        c = json.load(open(cap))
        at = parse_ts(c["captured_utc"])
        zones = zones_from_api(c["streams"], c["device_state"], at)
        vols, dom, notes = c.get("google_home_volume", {}), c.get("dashboard_dom", []), ["from capture %s" % c["captured_utc"]]
    else:
        if not RENDER and (now.hour, now.minute) > POST_CUTOFF and day == now.date():
            ledger("The Cloud Cover music check did not run until after %d:%02d, so the 10 AM post was skipped rather than sent late." % POST_CUTOFF)
            alert_joshua("The Cloud Cover music check could not post to #basics this morning. Claude is looking into it; "
                         "nothing is needed from you unless it asks.")
            return 0
        zones, vols, dom, notes = read_live(day, stores)
    for d in cross_check(dom, zones, stores):
        log("CROSS-CHECK:", d)
    # 2026-12-03 guard: right after a sign-in the device-state call can be missing, so the API zone has no report at
    # all (last_update None) and reads as NOT streaming while the dashboard shows it playing. That posted a false
    # "5 NOT streaming" alarm on 12/03. A zone with no API report takes the dashboard's own reading instead.
    dz = zones_from_dom(dom)
    for key, _name in stores:
        z = zones.get(key)
        if z is not None and z.get("last_update") is None and z.get("state") != "dom" and key in dz:
            log("no API report for %s — using the dashboard's reading (streaming=%s)" % (key, dz[key]["streaming"]))
            zones[key] = dz[key]
    for n in notes:
        log("note:", n)
    post, head = build_post(day, stores, zones, vols)
    missing = [name for key, name in stores if key not in zones]
    if missing:
        ledger("The Cloud Cover music check could not find %s on the dashboard, so nothing was posted." % ", ".join(missing))
        print(post)
        return 2
    if RENDER:
        print(post)
        log("[render] nothing posted")
        return 0
    marker = head.replace("🎵 ", "").strip("*").split(" @ ")[0]   # "Cloud Cover Music Check — Wednesday, October 14, 2026"
    env = dict(os.environ, VP_TASK=AGENT)
    h = subprocess.run(["/usr/bin/python3", os.path.join(BIN, "vp_slack.py"), "has", CH, marker, "20"],
                       capture_output=True, text=True, env=env)
    if h.returncode == 0:
        log("already posted today — not posting again")
        return 0
    p = subprocess.run(["/usr/bin/python3", os.path.join(BIN, "vp_slack.py"), "post", CH, post],
                       capture_output=True, text=True, env=env)
    if p.returncode != 0:
        ledger("The Cloud Cover music check ran but its #basics post did not go through.")
        log("FAIL post:", (p.stderr or p.stdout).strip()[:200])
        return 1
    log("posted", p.stdout.strip())
    clear_alert()
    return 0


if __name__ == "__main__":
    sys.exit(main())
