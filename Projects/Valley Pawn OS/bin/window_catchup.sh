#!/bin/bash
# launchd wrapper — com.valleypawn.window-catchup (native, 2026-12-07). Daily 17:20: outputs owed vs delivered + safe re-runs.
AGENT="window-catchup"; . "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/vp_lib.sh"
vp_lock "$AGENT" 170
"$PY" "$BIN/window_catchup.py" "$@" >> "$VLOG/$AGENT.log" 2>&1
