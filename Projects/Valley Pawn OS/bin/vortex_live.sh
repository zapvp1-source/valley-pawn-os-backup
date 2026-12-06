#!/bin/bash
# vortex_live.sh — native agent com.valleypawn.vortex-live (2026-12-03). Every 60 s, 8 AM-9 PM ET: Ask Goldilocks
# answers for Vortex, plus "customers waiting" (missed calls not called back, unanswered texts, reviews owed) pushed
# to each store's Vortex Home. Read only; never texts or calls anyone; no Slack. Log ~/Library/Logs/valleypawn/vortex-live.log
# Off switch: delete fleet/state/native_live/vortex-live
AGENT="vortex-live"; . "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/vp_lib.sh"; . "$BIN/vp_live.sh"
vp_live_gate "$AGENT"
vp_lock "$AGENT" 10
"$PY" "$BIN/vortex_live.py" "$@" >> "$VLOG/$AGENT.log" 2>&1
