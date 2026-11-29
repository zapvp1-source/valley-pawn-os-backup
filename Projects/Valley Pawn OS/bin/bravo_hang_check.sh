#!/bin/bash
# bravo_hang_check.sh -- native agent com.valleypawn.bravo-hang-check (built 2026-11-28, Bravo Warehouse thread).
# Why: on 2026-11-28 a report export froze Bravo at 11:07 AM and nothing noticed until Joshua did at 11:33,
# because the health gate only runs at 5 AM, 5 PM and before a pull. This closes that gap.
# Every 15 min: ask Windows whether Bravo.exe is responding (no screen contact, Type B). If it reports
# not responding twice, 4 minutes apart (a long report render can freeze it briefly), run the existing
# bravo_health_watchdog.sh, which is idle-aware, takes the foreground guard and relaunches a hung Bravo.
# Silent (Rule 16). The watchdog writes the one ledger row if its gate does not pass.
AGENT="bravo-hang-check"; . "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/vp_lib.sh"; . "$BIN/vp_live.sh"
vp_live_gate "$AGENT"
vp_lock "$AGENT" 20
resp() { vm_ps_cmd "Get-Process Bravo -ErrorAction SilentlyContinue | ForEach-Object { \$_.Responding }" 2>/dev/null | tr -d '\r' | tr '\n' ' '; }
R1=$(resp)
case "$R1" in *False*) ;; *) exit 0;; esac
vlog "Bravo not responding (first check: $R1), rechecking in 4 min"
sleep 240
R2=$(resp)
case "$R2" in *False*) ;; *) vlog "recovered on its own ($R2)"; exit 0;; esac
vlog "still not responding ($R2) -> running health watchdog"
bash "$BIN/bravo_health_watchdog.sh" >> "$VLOG/$AGENT.log" 2>&1
vlog "watchdog rc=$?"
exit 0
