#!/bin/bash
# alarm-health-check.sh — native agent com.valleypawn.alarm-health-check (built 2026-11-30).
# Monthly Alarm.com health check for every Valley Pawn location: sensor activity in the last 7 days, "System OK",
# device troubles, and the three group notifications. launchd fires 09:00 / 09:30 / 10:30 / 16:00 on days 1-4; the
# .py exits unless today is the first business day of the month and this month is not already done.
# RUN-NOW: if fleet/state/alarm-health-check/run_now exists (written by the Desktop "Save Alarm.com Password.command"
# before it kickstarts this agent), it runs one test (--force --no-notify --clear-session) and exits. Runs under
# vp-runner so it can read the 2FA text from Messages (Terminal itself has no Full Disk Access).
# Logic: bin/alarm-health-check.py   State: fleet/state/alarm-health-check/   Log: ~/Library/Logs/valleypawn/alarm-health-check.log
# Off switch: delete fleet/state/native_live/alarm-health-check
AGENT="alarm-health-check"; . "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/vp_lib.sh"; . "$BIN/vp_live.sh"
vp_live_gate "$AGENT"
vp_lock "$AGENT" 60
ST="$OS_DIR/fleet/state/alarm-health-check"
if [ -f "$ST/run_now" ]; then
  RN_ARGS=$(head -c 200 "$ST/run_now" | tr -cd 'a-z -')   # optional extra flags, e.g. "--login-only" (2026-12-13)
  rm -f "$ST/run_now"
  vlog "run-now test requested ${RN_ARGS}"
  "$PY" "$BIN/alarm-health-check.py" --force --no-notify --clear-session $RN_ARGS >> "$VLOG/$AGENT.out.log" 2>&1
  echo "$? $(date +%s)" > "$ST/run_now.done"
  exit 0
fi
"$PY" "$BIN/alarm-health-check.py" "$@" >> "$VLOG/$AGENT.out.log" 2>&1
rc=$?
[ $rc -ne 0 ] && vlog "alarm-health-check.py rc=$rc (detail in $AGENT.log / last_run.json)"
exit 0
