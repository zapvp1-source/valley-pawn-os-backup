#!/bin/bash
# pc_fleet_status.sh — launchd wrapper for bin/pc_fleet_status.py (com.valleypawn.pc-fleet-status, daily 06:40).
# READ-ONLY store PC status from Action1 + Intune keys; writes fleet/PC_FLEET_STATUS.md. No Slack, no changes. (2026-12-22)
AGENT="pc-fleet-status"
. "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/vp_lib.sh"
vp_lock "$AGENT" 15
"$PY" "$BIN/pc_fleet_status.py" >> "$VLOG/$AGENT.log" 2>&1
exit $?
