#!/bin/bash
# vortex_fleet_push.sh — native agent com.valleypawn.vortex-fleet (2026-12-03). Every 2 minutes: push the Fleet Deck
# summary to Vortex (leadership Fleet page). Read-only. Log ~/Library/Logs/valleypawn/vortex-fleet.log
# Off switch: delete fleet/state/native_live/vortex-fleet
AGENT="vortex-fleet"; . "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/vp_lib.sh"; . "$BIN/vp_live.sh"
vp_live_gate "$AGENT"
vp_lock "$AGENT" 5
"$PY" "$BIN/vortex_fleet_push.py" >> "$VLOG/$AGENT.log" 2>&1
vlog "run rc=$?"
