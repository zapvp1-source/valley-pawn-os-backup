#!/usr/bin/env python3
"""window_catchup.py [--dry] [--days 28] — fleet-wide "outputs owed vs delivered" + self-healing re-run (additive, 2026-12-07).

WHY (Joshua 12/7: "we keep having to fix things that keep breaking — what's the long-term solution?"):
Tue 12/1 the review-invite send found Bravo down and gave up; nothing in the fleet owned "try again tomorrow", so a whole
week of customers was never invited (same thing 11/10). Every weekly/monthly job had the same hole: a missed window was a
ledger row, not a retry. The per-task fix (chekkit_review_invites_retry.sh) is the first instance; this is the general one.

WHAT IT DOES, daily, natively (no Claude, no browser, no Bravo unless a re-run needs it):
 1. Reads fleet/expected_outputs.json — the manifest of what each task owes and when (weekly-<weekday>-HHMM,
    monthly-dayN-HHMM). For every weekly/monthly entry it lists the due dates in the last --days days.
 2. A window is DELIVERED when fleet/receipts/<task>.jsonl holds an ok:true receipt dated inside that window
    (due .. next due). Receipts are written by every vp_slack post / vp_receipt call, so this is the output itself,
    not a run record (Rule 12).
 3. A missed window whose task has a registered re-run in fleet/window_jobs.json is RE-RUN here, oldest first
    (placeholders {from} {to} {due} {month} {year}), only if the task is rerun-safe (fleet/rerun_manifest.json) or the
    registry says rerun_ok. One attempt per window per day; a re-run that still leaves no receipt is tried again tomorrow.
 4. Everything else missed is listed as OWED. A window still owed after grace gets ONE FAILURE_LEDGER row (dedup by
    task+due in state), which the existing fleet-guardian digest already carries to Joshua — no new alert channel.
 5. Writes fleet/WINDOW_SCORECARD.md (business language: owed vs delivered, last 4 weeks) and fleet/state/window_catchup.json.
Entries with no receipt file at all are listed once as "not verifiable yet" and never counted as owed or re-run.
"""
import datetime as dt, json, os, re, subprocess, sys, time
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
OS_DIR = os.environ.get("VP_OS_DIR") or os.path.expanduser("~/Documents/Claude/Projects/Valley Pawn OS")
FLEET = os.path.join(OS_DIR, "fleet")
EXPECTED, RERUN_SAFE, JOBS = (os.path.join(FLEET, n) for n in ("expected_outputs.json", "rerun_manifest.json", "window_jobs.json"))
STATE = os.path.join(FLEET, "state", "window_catchup.json")
SCORECARD = os.path.join(FLEET, "WINDOW_SCORECARD.md")
LEDGER = os.path.join(FLEET, "FAILURE_LEDGER.md")
WD = {"monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3, "friday": 4, "saturday": 5, "sunday": 6}
DRY = "--dry" in sys.argv
DAYS = int(sys.argv[sys.argv.index("--days") + 1]) if "--days" in sys.argv else 28
NOW = dt.datetime.now(ET)


def jload(p, default):
    try:
        return json.load(open(p))
    except Exception:
        return default


def receipts(task):
    p = os.path.join(FLEET, "receipts", task + ".jsonl")
    if not os.path.exists(p):
        return None
    out = []
    for line in open(p, errors="replace"):
        try:
            r = json.loads(line)
        except Exception:
            continue
        if not r.get("ok"):
            continue
        try:
            ts = dt.datetime.fromisoformat(r["ts"])
            out.append(ts if ts.tzinfo else ts.replace(tzinfo=ET))
        except Exception:
            pass
    return out


def due_dates(cadence):
    """-> list of (due_datetime, window_end_datetime) in the last DAYS days, oldest first; [] for cadences not handled."""
    m = re.match(r"^(weekly|monthly)-(\w+?)-(\d{2})(\d{2})et$", cadence or "")
    if not m:
        return []
    kind, when, hh, mm = m.group(1), m.group(2), int(m.group(3)), int(m.group(4))
    out = []
    if kind == "weekly":
        if when not in WD:
            return []
        d = NOW.date() - dt.timedelta(days=DAYS + 7)
        while d <= NOW.date():
            if d.weekday() == WD[when]:
                due = dt.datetime(d.year, d.month, d.day, hh, mm, tzinfo=ET)
                out.append((due, due + dt.timedelta(days=7)))
            d += dt.timedelta(days=1)
    else:
        dm = re.match(r"^day(\d+)$", when)
        if not dm:
            return []
        day = int(dm.group(1))
        y, mo = NOW.year, NOW.month
        firsts = []
        for back in range(3, -1, -1):
            mm2 = mo - back
            yy = y + (mm2 - 1) // 12
            mm2 = (mm2 - 1) % 12 + 1
            try:
                firsts.append(dt.datetime(yy, mm2, day, hh, mm, tzinfo=ET))
            except ValueError:
                pass
        for i, due in enumerate(firsts):
            end = firsts[i + 1] if i + 1 < len(firsts) else due + dt.timedelta(days=31)
            out.append((due, end))
    cutoff = NOW - dt.timedelta(days=DAYS)
    return [(a, b) for a, b in out if a >= cutoff and a <= NOW]


def fill(template, due, kind):
    """Window arguments for a re-run. Weekly: the 7 days ending the day before the due date (Tue..Mon for a Tuesday job).
    Monthly: the calendar month before the due date."""
    d = due.date()
    if kind == "weekly":
        to, frm = d - dt.timedelta(days=1), d - dt.timedelta(days=7)
        month = frm.strftime("%Y-%m")
    else:
        last = d.replace(day=1) - dt.timedelta(days=1)
        frm, to, month = last.replace(day=1), last, last.strftime("%Y-%m")
    return [a.format(**{"from": frm.isoformat(), "to": to.isoformat(), "due": d.isoformat(), "month": month, "year": str(frm.year)}) for a in template]


def ledger(line):
    with open(LEDGER, "a") as fh:
        fh.write("| %s (native) | window-catchup | %s | NEEDS_HUMAN: no | OPEN |\n" % (NOW.strftime("%Y-%m-%d %H:%M ET"), line))


def main():
    exp = jload(EXPECTED, {}).get("entries", [])
    safe = set(jload(RERUN_SAFE, {}).get("rerun_safe", []))
    raw = jload(JOBS, {})
    holds = raw.get("_holds", {})
    jobs = {k: v for k, v in raw.items() if not k.startswith("_")}
    st = jload(STATE, {"ledgered": [], "attempts": {}})
    rows, unverifiable, reran, newly_ledgered = [], [], [], []
    seen = set()
    for e in exp:
        task = e.get("task", "").replace("com.valleypawn.", "")
        cad = e.get("cadence", "")
        if (task, cad) in seen or not task:
            continue
        seen.add((task, cad))
        dues = due_dates(cad)
        if not dues:
            continue
        rc = receipts(task)
        if rc is None:
            unverifiable.append((task, cad)); continue
        grace = dt.timedelta(hours=float(e.get("grace_hours", 3) or 3))
        kind = cad.split("-")[0]
        job = jobs.get(task)
        hold = holds.get(task)
        held = bool(hold and os.path.exists(os.path.join(FLEET, "state", hold))) or os.path.exists(os.path.join(FLEET, "state", "native_paused_until_newmac", task))
        for due, end in dues:
            delivered = any(due - dt.timedelta(hours=6) <= ts < end for ts in rc)
            if not delivered and job and job.get("done_if_file_contains"):
                f, needle = job["done_if_file_contains"]
                needle = fill([needle], due, kind)[0]
                try:
                    delivered = needle in open(os.path.join(OS_DIR, f)).read()
                except Exception:
                    pass
            status = "delivered" if delivered else ("held" if held else ("pending" if NOW < due + grace else "owed"))
            # 2026-12-07: single-page outputs (canvases, weekly snapshot DMs) are only worth re-running for the newest window;
            # an older missed window is superseded once a newer one is due, never re-run over newer data.
            if status == "owed" and job and job.get("latest_window_only") and any(due < d2 <= NOW for d2, _ in dues):
                status = "superseded (newer window)"
            # 2026-12-08: max_age_days = a missed window older than this is not worth sending late (its data has gone stale).
            if status == "owed" and job and job.get("max_age_days") is not None and NOW - due > dt.timedelta(days=float(job["max_age_days"])):
                status = "owed (too old to re-send)"
            key = "%s|%s" % (task, due.date().isoformat())
            if status == "owed" and job and (task in safe or job.get("rerun_ok")) and st["attempts"].get(key, "") != NOW.date().isoformat():
                cmd = fill(job["cmd"], due, kind)
                cmd = [os.path.join(OS_DIR, "bin", cmd[0]) if not cmd[0].startswith("/") else cmd[0]] + cmd[1:]
                if cmd[0].endswith(".py"):
                    cmd = ["/usr/bin/python3"] + cmd
                elif cmd[0].endswith(".sh"):
                    cmd = ["/bin/bash"] + cmd
                st["attempts"][key] = NOW.date().isoformat()
                if DRY:
                    reran.append((task, due.date().isoformat(), "DRY " + " ".join(cmd), None))
                else:
                    env = dict(os.environ, VP_TASK=task)
                    try:
                        r = subprocess.run(cmd, capture_output=True, text=True, timeout=int(job.get("timeout", 7200)), env=env)
                        rc2 = r.returncode
                    except Exception as ex:
                        rc2 = "exc:%s" % ex
                    rc = receipts(task) or []
                    delivered = any(due - dt.timedelta(hours=6) <= ts < end for ts in rc)
                    status = "delivered (re-run today)" if delivered else "owed"
                    reran.append((task, due.date().isoformat(), " ".join(cmd[-3:]), rc2))
            if status == "owed" and key not in st["ledgered"] and dt.timedelta(hours=20) < NOW - due <= dt.timedelta(days=14):
                st["ledgered"].append(key); newly_ledgered.append((task, due))
                if not DRY:
                    ledger("%s: the %s report for the window ending %s was never published%s." % (
                        task, kind, due.date().isoformat(), " (no safe re-run registered)" if not job else " (re-run attempted)"))
            rows.append((task, cad, due, status))
    # ---- scorecard ----
    owed = [r for r in rows if r[3].startswith("owed")]
    deliv = [r for r in rows if r[3].startswith("delivered")]
    pend = [r for r in rows if r[3] == "pending"]
    held_rows = [r for r in rows if r[3] == "held"]
    L = ["# Outputs owed vs delivered — last %d days" % DAYS, "",
         "_Written by bin/window_catchup.py (native agent com.valleypawn.window-catchup, daily). Source: fleet/expected_outputs.json + fleet/receipts. "
         "A missed window with a registered safe re-run (fleet/window_jobs.json) is re-run automatically; the rest are listed here and carried once into the fleet-guardian digest._", "",
         "Updated %s ET — **%d delivered, %d owed, %d pending (inside grace)**, %d tasks not verifiable yet (no receipt file)." % (
             NOW.strftime("%Y-%m-%d %H:%M"), len(deliv), len(owed), len(pend), len(unverifiable)), ""]
    if reran:
        L += ["## Re-runs attempted today", "", "| Task | Window due | Command | Exit |", "|---|---|---|---|"]
        L += ["| %s | %s | `%s` | %s |" % (t, d, c, x) for t, d, c, x in reran] + [""]
    L += ["## Owed (missed, not yet delivered)", ""]
    if owed:
        L += ["| Task | Cadence | Due | Safe re-run registered |", "|---|---|---|---|"]
        L += ["| %s | %s | %s | %s |" % (t, c, d.strftime("%a %m/%d %H:%M"), "yes" if t in jobs else "no") for t, c, d, s in sorted(owed, key=lambda r: r[2])]
    else:
        L += ["None — every weekly/monthly output in the manifest has a receipt."]
    L += ["", "## Delivered", "", "| Task | Cadence | Due | Status |", "|---|---|---|---|"]
    L += ["| %s | %s | %s | %s |" % (t, c, d.strftime("%a %m/%d"), s) for t, c, d, s in sorted(deliv, key=lambda r: (r[0], r[2]))]
    if held_rows:
        L += ["", "## Held on purpose (hold file present)", ""] + ["- %s — due %s" % (t, d.strftime("%a %m/%d")) for t, c, d, s in held_rows]
    if unverifiable:
        L += ["", "## Not verifiable yet (task writes no receipt — add vp_receipt to make it count)", ""] + ["- %s (%s)" % u for u in sorted(unverifiable)]
    if not DRY:
        os.makedirs(os.path.dirname(STATE), exist_ok=True)
        open(SCORECARD, "w").write("\n".join(L) + "\n")
        st["last_run"] = NOW.isoformat(timespec="seconds"); st["summary"] = {"delivered": len(deliv), "owed": len(owed), "pending": len(pend), "unverifiable": len(unverifiable)}
        st["owed"] = [{"task": t, "cadence": c, "due": d.isoformat()} for t, c, d, s in owed]
        json.dump(st, open(STATE, "w"), indent=1)
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    sys.exit(main())
