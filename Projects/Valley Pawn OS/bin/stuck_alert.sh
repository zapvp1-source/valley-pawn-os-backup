#!/bin/bash
# launchd wrapper — com.valleypawn.stuck-alert (daily 07:35 + 13:35 ET, native, 2026-12-03). See bin/stuck_alert.py.
AGENT="stuck-alert"; . "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/vp_lib.sh"; . "$BIN/vp_live.sh"
vp_live_gate "$AGENT"
vp_lock "$AGENT" 30
"$PY" "$BIN/stuck_alert.py" "$@" >> "$VLOG/$AGENT.log" 2>&1
