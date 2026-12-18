#!/usr/bin/env python3
"""Build one_click/SCORECARD.md from compare/*.json: per workflow, streak of consecutive matching days (all stores
with a live file must match that day), Mondays and month-end covered, and pass/fail vs the PLAN bar."""
import json, glob, os, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); CMP = os.path.join(HERE, "..", "compare")
BAR = 14
# start = first day that counts (days used to work out the rules are excluded); month_end = needs Dec 31/Jan 1 in streak
CONFIG = {"jewelry-case-counts": {"start": "2026-12-04", "month_end": False},
          "items-to-price": {"start": "2026-12-08", "month_end": False}}
lines = ["# One-click packet — shadow scorecard", "", f"Updated {dt.datetime.now():%Y-%m-%d %H:%M}. Pass bar: {BAR} consecutive matching days incl. 2 Mondays, plus a month-end (Dec 31/Jan 1) where month-end affects the workflow.", "",
         "| Workflow | Days compared | Current streak | Mondays in streak | Month-end in streak | Last failed day | Store-days with no one-click data | Status |", "|---|---|---|---|---|---|---|---|"]
for f in sorted(glob.glob(os.path.join(CMP, "*.json"))):
    cell = os.path.basename(f)[:-5]
    if cell.startswith("_"): continue
    d = json.load(open(f)); cfg = CONFIG.get(cell, {}); start = cfg.get("start", "0000"); need_me = cfg.get("month_end", True)
    days = {}; miss = {}
    for name, v in d.items():
        day = name[:10]
        if v["verdict"] in ("no-live-file", "late-live") or day < start: continue
        days.setdefault(day, []).append(v["verdict"] == "match")
        if v["verdict"] == "no-shadow": miss[day] = miss.get(day, 0) + 1
    order = sorted(days); streak = []; lastdiff = "-"
    for day in order:
        if all(days[day]): streak.append(day)
        else: streak = []; lastdiff = day
    mondays = sum(1 for x in streak if dt.date.fromisoformat(x).weekday() == 0)
    me = any(x[5:] in ("12-31", "01-01") for x in streak)
    ok = len(streak) >= BAR and mondays >= 2 and (me or not need_me)
    lines.append(f"| {cell} | {len(order)} | {len(streak)} | {mondays} | {('yes' if me else 'no') if need_me else 'not needed'} | {lastdiff} | {sum(miss.values())} | {'PASS - ready for cutover' if ok else 'testing'} |")
nc = os.path.join(CMP, "_new_categories.json")
new = json.load(open(nc)) if os.path.exists(nc) else {}
lines += ["", "Counting starts on the first day after each workflow's rules were fixed. A day passes only if every store with a live file also has a matching one-click file; a store with no usable one-click data that day fails the day.", "",
          "New jewelry-like categories not seen before 2026-12-07 (each needs a rule decision before it can be trusted): "
          + (", ".join(f"{k} ({', '.join(v)})" for k, v in sorted(new.items())) if new else "none")]
open(os.path.join(HERE, "..", "SCORECARD.md"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
