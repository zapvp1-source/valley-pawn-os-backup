#!/bin/bash
# launchd wrapper — com.valleypawn.email-reactivation-sweep (native, 2026-11-30). Runs the one-time sunset sweep.
AGENT="email-reactivation"; . "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/vp_lib.sh"
vp_lock "$AGENT" 300
"$PY" "$BIN/email_reactivation.py" sweep --apply >> "$VLOG/$AGENT.log" 2>&1
