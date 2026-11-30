#!/bin/bash
# launchd wrapper — com.valleypawn.weekly-call-email, Mondays 07/09/11/13/15:00. One email to Joshua after the
# Phone & Text Review (02:30) and the Preston Phone Brief (06:00) finish; later slots exit once sent. Joshua 2026-11-29.
AGENT="weekly-call-email"; . "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/vp_lib.sh"
vp_lock "$AGENT" 60
"$PY" "$BIN/call_week_email.py" "$@" >> "$VLOG/$AGENT.log" 2>&1
