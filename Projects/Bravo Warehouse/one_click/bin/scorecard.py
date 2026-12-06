#!/usr/bin/env python3
"""Build one_click/SCORECARD.md from compare/*.json: per workflow, streak of consecutive matching days (all stores
with a live file must match that day), Mondays and month-end covered, and pass/fail vs the PLAN bar."""
import json, glob, os, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); CMP = os.path.join(HERE, "..", "compare")
BAR = 14
lines = ["# One-click packet — shadow scorecard", "", f"Updated {dt.datetime.now():%Y-%m-%d %H:%M}. Pass bar: {BAR} consecutive matching days incl. 2 Mondays and a month-end (Dec 31/Jan 1).", "",
         "| Workflow | Days compared | Current streak | Mondays in streak | Month-end in streak | Last DIFF | Status |", "|---|---|---|---|---|---|---|"]
for f in sorted(glob.glob(os.path.join(CMP, "*.json"))):
    cell = os.path.basename(f)[:-5]; d = json.load(open(f))
    days = {}
    for name, v in d.items():
        day = name[:10]
        if v["verdict"] == "no-live-file": continue
        days.setdefault(day, []).append(v["verdict"] == "match")
    order = sorted(days); streak = []; lastdiff = "-"
    for day in order:
        if all(days[day]): streak.append(day)
        else: streak = []; lastdiff = day
    mondays = sum(1 for x in streak if dt.date.fromisoformat(x).weekday() == 0)
    me = any(x[5:] in ("12-31", "01-01") for x in streak)
    ok = len(streak) >= BAR and mondays >= 2 and me
    lines.append(f"| {cell} | {len(order)} | {len(streak)} | {mondays} | {'yes' if me else 'no'} | {lastdiff} | {'PASS - ready for cutover' if ok else 'testing'} |")
open(os.path.join(HERE, "..", "SCORECARD.md"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
