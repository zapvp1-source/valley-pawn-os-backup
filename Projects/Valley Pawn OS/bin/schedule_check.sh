#!/bin/bash
# schedule_check.sh — native agent com.valleypawn.schedule-check (built 2026-12-14, Joshua).
# Thu 08:42 -> --remind (all 5 store managers), Thu 18:05 -> --followup (only managers not done),
# Fri 08:05 -> --report (one text to Joshua), Sun 22:30 -> --dump (this week's schedule to
# fleet/state/schedule-check/schedule-week-<Mon>.json for the Monday timekeeping summary). Logic: bin/schedule_check.py  State: fleet/state/schedule-check/
# Off switch: delete fleet/state/native_live/schedule-check
AGENT="schedule-check"; . "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/vp_lib.sh"; . "$BIN/vp_live.sh"
vp_live_gate "$AGENT"
vp_lock "$AGENT" 30
DOW=$(date +%u); HR=$(date +%H)
if [ "$DOW" = "4" ] && [ "$HR" -lt 12 ]; then MODE="--remind"
elif [ "$DOW" = "4" ] && [ "$HR" -ge 17 ]; then MODE="--followup"
elif [ "$DOW" = "5" ]; then MODE="--report"
elif [ "$DOW" = "7" ] && [ "$HR" -ge 21 ]; then MODE="--dump"
else vlog "no mode for this time"; exit 0; fi
"$PY" "$BIN/schedule_check.py" $MODE >> "$VLOG/$AGENT.out.log" 2>&1
exit 0
