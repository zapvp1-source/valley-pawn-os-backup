#!/usr/bin/env python3
"""vortex_fleet_push.py — Fleet Deck -> Vortex (built 2026-12-03; Joshua: "i only want to see [the fleet deck] in the vortex").

Reads fleet/state/fleet_deck.json (written by the local collector com.valleypawn.fleet-deck) and pushes a compact,
plain-language "fleet" snapshot part to Vortex (/api/ingest, keychain secret vp-vortex-ingest). The leadership
Fleet page (Business Dashboard Website/vortex/_fleet_build/) reads it through /api/fleet. Read-only on the Mac;
skips the push when nothing changed. Never messages anyone.
"""
import datetime as dt, hashlib, json, os, subprocess, sys

OS_DIR = os.path.expanduser("~/Documents/Claude/Projects/Valley Pawn OS")
DECK = os.path.join(OS_DIR, "fleet/state/fleet_deck.json")
STATE = os.path.join(OS_DIR, "fleet/state/vortex_fleet_push.json")
VORTEX = "https://vortex-wq2.pages.dev"
EXIT_WORDS = {"1": "finished with an error", "2": "held — data incomplete", "3": "held — waiting on another report",
              "126": "could not open its script", "127": "could not find its script"}


def plain(a):
    st = a.get("status")
    if st == "error":
        return EXIT_WORDS.get(str(a.get("last_exit")), "last run failed")
    if st == "notloaded":
        return "installed but switched off"
    if st == "stale":
        return "has not run when expected"
    return a.get("why") or ""


def build(d):
    agents = d.get("agents") or []
    failing = [{"name": a["name"], "what": plain(a), "last": a.get("last_activity"), "schedule": a.get("schedule")}
               for a in agents if a.get("status") in ("error", "notloaded")]
    late = [{"name": a["name"], "what": plain(a), "last": a.get("last_activity"), "schedule": a.get("schedule")}
            for a in agents if a.get("status") == "stale"]
    running = [a["name"] for a in agents if a.get("status") == "running"]
    v = d.get("vitals") or {}
    fsc = d.get("field_scorecard") or {}
    return {
        "built": d.get("generated") or dt.datetime.now().isoformat(timespec="seconds"),
        "pushed": dt.datetime.now().isoformat(timespec="seconds"),
        "overall": d.get("overall"),
        "counts": d.get("counts") or {},
        "total": len(agents),
        "attention": [{"sev": x.get("sev"), "what": x.get("what"), "why": x.get("why")} for x in (d.get("attention") or [])][:40],
        "failing": failing, "late": late, "running": running,
        "vitals": {k: v.get(k) for k in ("mem_used_pct", "mem_free_pct_sys", "swap_used_gb", "swap_total_gb", "load_1", "ncpu",
                                          "disk_free_gb", "disk_total_gb", "uptime_h")},
        "procs": d.get("procs") or {},
        "bravo": {k: (d.get("bravo") or {}).get(k) for k in ("watcher_active", "vm_up", "last_result", "busy_with")},
        "reports": fsc.get("today") or fsc.get("rows") or [],
        "streak": d.get("scorecard_streak"),
        "medic": {"last_run": (d.get("medic") or {}).get("last_run"), "today": (d.get("medic") or {}).get("today"),
                  "actions": [{"ts": x.get("ts"), "agent": x.get("agent"), "what": x.get("what")} for x in ((d.get("medic") or {}).get("actions") or [])][:8]},
        "human_queue": d.get("human_queue"),
    }


def secret():
    return subprocess.run(["security", "find-generic-password", "-s", "vp-vortex-ingest", "-w"],
                          capture_output=True, text=True).stdout.strip()


def push(part, sec):
    tmp = STATE + ".body"
    json.dump({"parts": {"fleet": part}}, open(tmp, "w"), separators=(",", ":"))
    r = subprocess.run(["/usr/bin/curl", "-sS", "--fail-with-body", "-m", "60", "-X", "POST", "-K", "-",
                        "--data-binary", "@" + tmp, VORTEX + "/api/ingest"],
                       input='header = "Authorization: Bearer %s"\nheader = "content-type: application/json"\n' % sec,
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("push failed: %s %s" % (r.stderr.strip()[:160], r.stdout.strip()[:160]))


def main():
    d = json.load(open(DECK))
    part = build(d)
    if "--render" in sys.argv:
        print(json.dumps(part, indent=1)[:4000]); return 0
    key = hashlib.sha1(json.dumps({k: v for k, v in part.items() if k != "pushed"}, sort_keys=True, default=str).encode()).hexdigest()
    try:
        st = json.load(open(STATE))
    except (OSError, ValueError):
        st = {}
    if st.get("key") == key and "--force" not in sys.argv:
        print("unchanged"); return 0
    sec = secret()
    if not sec:
        print("no vortex secret in keychain"); return 1
    push(part, sec)
    json.dump({"key": key, "at": part["pushed"]}, open(STATE, "w"))
    print("pushed", part["counts"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
