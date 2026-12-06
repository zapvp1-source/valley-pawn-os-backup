#!/usr/bin/env python3
"""vortex_push.py — sends the dashboard numbers to Vortex (https://vortex-wq2.pages.dev), built 2026-12-02.

Called by vp_dashboard.sh after each build. Reads ~/.vp-studio/vp-dashboard/data.js (already built, read-only
everywhere else), sends {core, library} to /api/ingest only when it changed. Never posts to Slack.
Secret: macOS keychain item "vp-vortex-ingest". A one-time handoff file (fleet/state/vortex/ingest.secret) is
moved into the keychain and deleted on first run. A failed push keeps the last good data online and retries
next run; after 6 failed runs in a row one FAILURE_LEDGER row is written (once).
"""
import hashlib, json, os, subprocess, sys, time, urllib.request, datetime as dt

HOME = os.path.expanduser("~")
OS_DIR = os.path.join(HOME, "Documents/Claude/Projects/Valley Pawn OS")
STATE = os.path.join(OS_DIR, "fleet/state/vortex")
DATA = os.path.join(HOME, ".vp-studio/vp-dashboard/data.js")
URL = "https://vortex-wq2.pages.dev/api/ingest"
SVC = "vp-vortex-ingest"
LEDGER = os.path.join(OS_DIR, "fleet/FAILURE_LEDGER.md")


def secret():
    hand = os.path.join(STATE, "ingest.secret")
    if os.path.exists(hand):
        val = open(hand).read().strip()
        subprocess.run(["security", "add-generic-password", "-U", "-s", SVC, "-a", os.environ.get("USER", "vp"), "-w", val],
                       check=True, capture_output=True)
        os.remove(hand)
        return val
    r = subprocess.run(["security", "find-generic-password", "-s", SVC, "-w"], capture_output=True, text=True)
    return r.stdout.strip()


def main():
    os.makedirs(STATE, exist_ok=True)
    st_p = os.path.join(STATE, "push.json")
    st = json.load(open(st_p)) if os.path.exists(st_p) else {}
    raw = open(DATA, encoding="utf-8").read()
    d = json.loads(raw[len("window.VPD="):].rstrip().rstrip(";"))
    body = json.dumps({"parts": {"core": {k: d.get(k) for k in ("built", "money", "days", "store", "roster", "staff", "academy", "ops")},
                                 "library": d.get("library") or {}, "items": d.get("items") or {}}}, separators=(",", ":")).encode()
    h = hashlib.sha256(json.dumps({k: d.get(k) for k in ("money", "days", "store", "roster", "staff", "academy", "ops", "items", "library")}, sort_keys=True).encode()).hexdigest()
    if h == st.get("hash") and time.time() - st.get("at", 0) < 6 * 3600:
        print("unchanged"); return 0
    tok = secret()
    if not tok:
        raise SystemExit("no ingest secret in keychain")
    import tempfile
    try:
        # system curl (macOS keychain certificates); the secret goes in on stdin, never on the command line
        with tempfile.NamedTemporaryFile("wb", suffix=".json", delete=False) as tf:
            tf.write(body); bp = tf.name
        cfg = 'header = "Authorization: Bearer %s"\nheader = "content-type: application/json"\n' % tok
        r = subprocess.run(["/usr/bin/curl", "-sS", "--fail-with-body", "-m", "120", "-X", "POST", "--data-binary", "@" + bp,
                            "-K", "-", URL], input=cfg, capture_output=True, text=True)
        os.remove(bp)
        if r.returncode != 0:
            raise RuntimeError("curl %s: %s %s" % (r.returncode, r.stderr.strip()[:200], r.stdout.strip()[:200]))
        res = json.loads(r.stdout)
        st.update({"hash": h, "at": time.time(), "last_ok": dt.datetime.now().isoformat(timespec="seconds"), "fails": 0, "ledgered": False})
        print("pushed", res, len(body))
    except Exception as e:
        st["fails"] = st.get("fails", 0) + 1
        st["last_error"] = str(e)[:300]
        print("push failed:", e)
        if st["fails"] >= 6 and not st.get("ledgered"):
            with open(LEDGER, "a") as f:
                f.write("| %s (native) | vortex-push | Vortex has not received new numbers for 2 hours (%s) | NEEDS_HUMAN: no | OPEN |\n"
                        % (dt.datetime.now().strftime("%Y-%m-%d %H:%M"), str(e)[:120]))
            st["ledgered"] = True
    json.dump(st, open(st_p, "w"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
