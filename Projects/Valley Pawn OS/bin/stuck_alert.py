#!/usr/bin/env python3
"""stuck_alert.py — "nothing fails quietly" DM for the whole native fleet (added 2026-12-03).

Why: the Cloud Cover music check was dark 11/24-12/3. The morning fleet scorecard listed it as
"didn't post" every day, buried in a list of 10-15 lines, and no single message ever said
"this has been broken for days". Joshua (12/3): find everything that fails quietly and add the same
DM alerting the Cloud Cover fix got.

What it does (stdlib only, no Claude, no Bravo):
  1. Reads the scorecard history (fleet/state/fleet_scorecard.json, written by fleet_scorecard.py).
     A report is STUCK when it was MISSED on 2 or more of the last 3 scored days, or is a weekly or
     monthly report that MISSED its one slot.
  2. Reads fleet/FAILURE_LEDGER.md for OPEN rows marked NEEDS_HUMAN: yes from the last 3 days.
  3. Sends ONE plain-language Slack DM to Joshua (vp_slack.py dm) listing only what is NEW since
     the last alert: each stuck report once per outage, each human-needed item once. If an item
     is still stuck 7 days after its alert, it is mentioned once more. Nothing new -> no DM.
  4. Writes one ledger row per newly stuck report so fleet-guardian works it.
  State: fleet/state/stuck_alert.json. Log: ~/Library/Logs/valleypawn/stuck-alert.log.

Modes: (default) send · --render (print the DM, change nothing) · --seed (mark everything current
as already alerted, send nothing; used once at install so the first DM is not a backlog dump).
Rule 16 note: Joshua's 12/3 request overrides Rule 16 for this agent (DM to Joshua only, never a channel).
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys

OS_DIR = os.path.expanduser("~/Documents/Claude/Projects/Valley Pawn OS")
BIN = os.path.join(OS_DIR, "bin")
SCORE = os.path.join(OS_DIR, "fleet", "state", "fleet_scorecard.json")
LEDGER = os.path.join(OS_DIR, "fleet", "FAILURE_LEDGER.md")
STATE = os.path.join(OS_DIR, "fleet", "state", "stuck_alert.json")
REMIND_DAYS = 7
WEEKLY_HINTS = ("weekly", "monthly", "month", "week", "rankings", "scorecard", "update")


def load(p, default):
    for _ in range(3):
        try:
            with open(p) as fh:
                return json.load(fh)
        except FileNotFoundError:
            return default
        except (OSError, ValueError):
            import time
            time.sleep(2)
    return default


def stuck_reports(hist):
    days = sorted(hist)[-3:]
    seen, out = {}, {}
    for d in days:
        for it in hist[d].get("items", []):
            seen.setdefault(it["label"], []).append((d, it.get("grade")))
    for label, rows in seen.items():
        missed = [d for d, g in rows if g == "MISSED"]
        last_grade = rows[-1][1]
        if last_grade in ("ON TIME", "LATE", "TWICE"):
            continue                      # it recovered
        rare = len(rows) == 1 and any(h in label.lower() for h in WEEKLY_HINTS)
        if len(missed) >= 2 or (rare and missed):
            out[label] = missed[0]
    # first day it went missing, looking back further than 3 days
    for label in out:
        for d in sorted(hist, reverse=True):
            g = next((i.get("grade") for i in hist[d].get("items", []) if i["label"] == label), None)
            if g in ("ON TIME", "LATE", "TWICE"):
                break
            if g == "MISSED":
                out[label] = d
    return out


def human_rows():
    try:
        raw = open(LEDGER, "rb").read().decode("utf-8", "replace")
    except OSError:
        return {}
    cutoff = (dt.date.today() - dt.timedelta(days=3)).isoformat()
    out = {}
    for line in raw.splitlines():
        if "| OPEN" not in line or "NEEDS_HUMAN: yes" not in line:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 4 or cells[0][:10] < cutoff:
            continue
        task = cells[1]
        need = cells[3].split("NEEDS_HUMAN: yes", 1)[1].lstrip(" ,—-:")
        blob = (cells[2] + " " + need).lower()
        # only true human walls (Joshua 11/30): his sign-in, password, passkey, phone app, payment, signature
        if not re.search(r"sign[ -]?in|signed out|password|passkey|2fa|verification code|oura app|signature|pay ", blob):
            continue
        what = re.sub(r"\[[A-Z-]+\]\s*", "", cells[2])
        what = re.sub(r"\(?(run )?`?bin/\S+`?\)?", "the sign-in window on the Mac", what)
        what = re.split(r"(?<=[.!?])\s", what)[0][:160]
        key = re.sub(r"[^a-z]", "", what.lower())[:25]
        if any(re.sub(r"[^a-z]", "", w.lower())[:25] == key for w, _ in out.values()):
            continue
        out.setdefault(task, (what, ""))
    return out


def nice_day(iso):
    d = dt.date.fromisoformat(iso)
    return d.strftime("%a %-m/%-d")


def main():
    render, seed = "--render" in sys.argv, "--seed" in sys.argv
    today = dt.date.today()
    state = load(STATE, {"reports": {}, "human": {}})
    hist = load(SCORE, {}).get("history", {})
    stuck = stuck_reports(hist) if hist else {}
    human = human_rows()

    lines_r, lines_h, new_stuck = [], [], []
    for label, since in sorted(stuck.items()):
        prev = state["reports"].get(label)
        if prev and (today - dt.date.fromisoformat(prev)).days < REMIND_DAYS:
            continue
        lines_r.append("• %s has not gone out since %s%s." % (label, nice_day(since), " (still)" if prev else ""))
        new_stuck.append(label)
        state["reports"][label] = today.isoformat()
    for label in list(state["reports"]):
        if label not in stuck:
            del state["reports"][label]          # recovered: a later outage alerts again
    for task, (what, need) in sorted(human.items()):
        key = task + "|" + what[:60]
        if key in state["human"]:
            continue
        lines_h.append("• " + what.rstrip(".") + ".")
        state["human"][key] = today.isoformat()

    msg = ""
    if lines_r or lines_h:
        parts = []
        if lines_h:
            parts.append("Needs you:\n" + "\n".join(lines_h))
        if lines_r:
            parts.append("Stuck (Claude's repair pass has these, no action needed unless it says so above):\n" + "\n".join(lines_r))
        msg = "Heads-up from the Mac:\n\n" + "\n\n".join(parts)

    if render:
        print(msg or "(nothing new — no DM)")
        return 0
    if not seed and msg:
        r = subprocess.run(["/usr/bin/python3", os.path.join(BIN, "vp_slack.py"), "dm", msg],
                           capture_output=True, text=True, timeout=60)
        if r.returncode != 0:
            print("%s DM FAILED: %s" % (dt.datetime.now().isoformat(timespec="seconds"), (r.stderr or r.stdout)[-300:]))
            return 1                     # state not saved -> retried next run
        with open(LEDGER, "a") as fh:
            for label in new_stuck:
                fh.write("| %s ET (native) | stuck-alert | %s has been missing since %s; Joshua was told by DM. Fix forward. | NEEDS_HUMAN: no | OPEN |\n"
                         % (dt.datetime.now().strftime("%Y-%m-%d %H:%M"), label, stuck[label]))
    tmp = STATE + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(state, fh, indent=1)
    os.replace(tmp, STATE)
    print("%s %s: %d stuck new, %d human new%s" % (dt.datetime.now().isoformat(timespec="seconds"),
          "seeded" if seed else "run", len(lines_r), len(lines_h), "" if msg or seed else " (no DM)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
