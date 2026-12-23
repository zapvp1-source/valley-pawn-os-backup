#!/usr/bin/env python3
"""vortex_live.py — native agent com.valleypawn.vortex-live (built 2026-12-03, Joshua approved items 1 + 6:
"customers waiting" on each store's Vortex Home, and Ask Goldilocks inside Vortex).

Every 60 s (the Python decides what is due):
  every run      Ask Goldilocks: questions typed in Vortex (entries kind=ask, status=queued) are answered with the
                 SAME engine as #ask-goldilocks (ask_vp_responder.answer, same corpus, same live melt math) and
                 written back to Vortex. Nothing goes to Slack.
  every 5 min    missed calls still not called back today (zoom_missed_alert's own rules: candidates + group_and_check,
                 i.e. no Connected callback, no later answered call, not already being handled by text)
  every 10 min   Chekkit texts flagged unanswered today that are still open (chekkit_unanswered's own matcher)
  hourly         reviews owed a reply (fleet/state/chekkit_ops/reviews_owed.json, refreshed by chekkit-reviews-owed)
  -> one "live" part pushed to Vortex (/api/ingest). Read-only everywhere else; never texts or calls anyone.
Hours: 08:00-21:00 ET. Failures: one line in the agent log; a source that fails keeps its last good list.
"""
import datetime as dt, json, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from zoneinfo import ZoneInfo
import builtins as _bi, errno as _errno, io as _io
_open0 = _bi.open
def _open_heal(file, mode="r", *a, **k):
    """iCloud placeholder files (EDEADLK): ask iCloud to download and retry instead of failing."""
    for i in range(6):
        try:
            return _open0(file, mode, *a, **k)
        except OSError as e:
            if e.errno != _errno.EDEADLK or i == 5 or any(c in str(mode) for c in "wa"):
                raise
            subprocess.run(["/usr/bin/brctl", "download", str(file)], capture_output=True, timeout=60)
            time.sleep(2 * (i + 1))
_bi.open = _open_heal
_io.open = _open_heal
ET = ZoneInfo("America/New_York")
OS_DIR = os.path.dirname(HERE)
STATE_DIR = os.path.join(OS_DIR, "fleet/state/vortex")
STATE = os.path.join(STATE_DIR, "live_state.json")
VORTEX = "https://vortex-wq2.pages.dev"
CODES = {"Culpeper": "CUL", "Harrisonburg": "HAR", "Lexington": "LEX", "Roanoke": "ROA", "Waynesboro": "WAY"}
NAMES = {v: k for k, v in CODES.items()}


def log(*a):
    print(dt.datetime.now(ET).strftime("%Y-%m-%d %H:%M:%S"), *a, flush=True)


def secret():
    return subprocess.run(["security", "find-generic-password", "-s", "vp-vortex-ingest", "-w"], capture_output=True, text=True).stdout.strip()


def vx(method, path, body=None, sec=None):
    args = ["/usr/bin/curl", "-sS", "--fail-with-body", "-m", "120", "-X", method, "-K", "-", VORTEX + path]
    tmp = None
    if body is not None:
        tmp = os.path.join(STATE_DIR, ".live_body.json")
        json.dump(body, open(tmp, "w"), separators=(",", ":"))
        args[7:7] = ["--data-binary", "@" + tmp]
    r = subprocess.run(args, input='header = "Authorization: Bearer %s"\nheader = "content-type: application/json"\n' % sec,
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("vortex %s %s: %s %s" % (method, path, r.stderr.strip()[:160], r.stdout.strip()[:160]))
    return json.loads(r.stdout or "{}")


def answer_questions(sec):
    q = [e for e in vx("GET", "/api/machine/queue", sec=sec).get("entries", []) if e["kind"] == "ask"]
    if not q:
        return 0
    import ask_vp_responder as av
    cfg = av.load_config()
    bm = av.BM25(av.load_corpus())
    for e in q:
        D = e.get("data") or {}
        try:
            hist = [(h.get("who"), h.get("text")) for h in (D.get("history") or [])][-6:]
            res = av.answer(D.get("q", ""), D.get("asker", ""), NAMES.get(e["store"], ""), cfg, bm, history=hist)
            reply = (res.get("reply") or "").strip() or "I don't have that in what Preston has written down yet. Ask your manager or Preston."
            vx("POST", "/api/machine/update", {"id": e["id"], "status": "answered", "data": {
                "reply": reply, "cites": res.get("cites") or [], "topic": res.get("topic"), "answered_at": dt.datetime.now(ET).isoformat()}}, sec=sec)
            try:
                av.qlog(D.get("asker", ""), NAMES.get(e["store"], ""), D.get("q", ""), "vortex:" + str(res.get("status")))
            except Exception:
                pass
            log("answered", e["store"], (D.get("q") or "")[:60])
        except Exception as ex:
            log("answer failed", e["id"], ex)
            vx("POST", "/api/machine/update", {"id": e["id"], "status": "answered", "data": {
                "reply": "Goldilocks couldn't answer just now. Try again in a minute, or ask your manager.", "error": str(ex)[:150]}}, sec=sec)
    return len(q)


def missed_calls():
    import zoom_missed_alert as z
    mct = z.mct
    cfg = mct.load_json(mct.CONFIG, None)
    now = dt.datetime.now(dt.timezone.utc)
    today = now.astimezone(ET).date().isoformat()
    tok = mct.zoom_token(now)
    yday = (now.astimezone(ET).date() - dt.timedelta(days=1)).isoformat()
    calls = [c for c in mct.zoom_calls(tok, yday, today)
             if (mct.parse_ts(c.get("start_time")) or now).astimezone(ET).date().isoformat() == today]
    out = {}
    for r in z.group_and_check(z.candidates(calls, cfg, now), now):
        out.setdefault(r["code"], []).append({
            "phone": z.fmt_num(r["caller"]), "at": r["start"].astimezone(ET).isoformat(), "times": len(r.get("times") or [1]),
            "vm": bool(r["vm"]), "texted_back": r.get("text") == "customer_waiting"})
    return out


def open_texts():
    import chekkit_unanswered as cu
    now = dt.datetime.now(ET)
    start = dt.datetime.combine(now.date(), dt.time(0), ET)
    rows = cu.counted_alerts(cu.alerts(start, start + dt.timedelta(days=1)))
    out = {c: [] for c in CODES.values()}
    if rows:
        threads = cu.read_all(start.astimezone(cu.UTC) - dt.timedelta(hours=1), only=sorted({r["store"] for r in rows}))
        for r in rows:
            r["cutoff"] = now
            r["match"] = cu.match_thread(r, threads.get(r["store"], []))
            if cu.eod_status(r) != "open":
                continue
            out.setdefault(r["store"], []).append({"who": cu.who(r, False), "at": r["t"].isoformat(), "text": (r.get("text") or "")[:140]})
    cu.save_cache()
    return out


def reviews_owed():
    p = os.path.join(OS_DIR, "fleet/state/chekkit_ops/reviews_owed.json")
    d = json.load(open(p))
    return {"checked_at": d.get("checked_at"), "stores": {s: {k: v.get(k) for k in ("owed", "low_star", "oldest_days")} for s, v in (d.get("stores") or {}).items()}}


def main():
    os.makedirs(STATE_DIR, exist_ok=True)
    now = dt.datetime.now(ET)
    try:                                  # store-TV requests from Vortex > Store screens, any hour
        import vortex_signage
        vortex_signage.handle(vx, secret(), log)
    except Exception as e:
        log("signage queue:", e)
    if not (8 <= now.hour < 21) and "--force" not in sys.argv:
        return 0
    st = json.load(open(STATE)) if os.path.exists(STATE) else {}
    sec = secret()
    try:
        answer_questions(sec)
    except Exception as e:
        log("ask queue:", e)
    due = lambda k, mins: "--force" in sys.argv or time.time() - st.get("t_" + k, 0) >= mins * 60 - 5
    changed = False
    for key, mins, fn in (("calls", 5, missed_calls), ("texts", 10, open_texts), ("reviews", 60, reviews_owed)):
        if not due(key, mins) or now.weekday() == 6 and key != "reviews":
            continue
        try:
            st[key] = fn()
            st["t_" + key] = time.time()
            st["at_" + key] = now.isoformat()
            changed = True
        except Exception as e:
            st["t_" + key] = time.time() - mins * 60 + 120     # retry in 2 minutes
            log(key, "failed:", type(e).__name__, str(e)[:200])
    if due("shop", 10):                     # Shop in Store website items approved in Vortex > Forms (dry run until its live gate exists)
        try:
            import vortex_shop
            vortex_shop.run(vx, sec, log)
        except Exception as e:
            log("shop in store failed:", type(e).__name__, str(e)[:200])
        st["t_shop"] = time.time()
    try:                                    # Customers waiting, every channel (12/22): sends replies typed in Vortex; rebuilds the list every 5 min in its own process
        import vortex_waiting
        vortex_waiting.run(vx, sec, log, st)
    except Exception as e:
        log("customers waiting failed:", type(e).__name__, str(e)[:200])
    if due("wish", 30):                     # customer wish list: match open wishes against Bravo's shelf lists
        try:
            import vortex_wish
            vortex_wish.push_if_changed(vx, sec, log)
        except Exception as e:
            log("wish list failed:", type(e).__name__, str(e)[:200])
        st["t_wish"] = time.time()
    if due("docs", 30):                     # saved report pages from the retired vp-dashboard site
        try:
            import vortex_docs
            vortex_docs.push_if_changed(vx, sec, log)
        except Exception as e:
            log("saved dashboards failed:", type(e).__name__, str(e)[:200])
        st["t_docs"] = time.time()
    if due("owner", 60):                    # owner P&L from QuickBooks (read-only), owner logins only
        try:
            import vortex_owner
            vx("POST", "/api/ingest", {"parts": {"owner": vortex_owner.build(log)}}, sec=sec)
            st["t_owner"] = time.time()
        except Exception as e:
            st["t_owner"] = time.time() - 50 * 60       # retry in 10 minutes
            log("owner P&L failed:", type(e).__name__, str(e)[:200])
    if changed:
        live = {"built": now.isoformat(), "calls": st.get("calls") or {}, "texts": st.get("texts") or {}, "reviews": st.get("reviews") or {},
                "at": {k: st.get("at_" + k) for k in ("calls", "texts", "reviews")}}
        try:
            vx("POST", "/api/ingest", {"parts": {"live": live}}, sec=sec)
        except Exception as e:
            log("push failed:", e)
    json.dump(st, open(STATE, "w"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
