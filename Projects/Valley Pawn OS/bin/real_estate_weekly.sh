#!/bin/bash
# real_estate_weekly.sh [--send] [--to addr] - Real Estate Weekly Summary email from Goldilocks (v1, 2026-12-14).
# Called through fleet/host_queue by the cloud scheduled task "Real Estate Weekly Summary" right after it drops
# fresh Guesty data at fleet/state/real_estate_weekly/guesty_reservations.json. The .py refuses data older than 36 h.
AGENT="real-estate-weekly"
OS_DIR="$HOME/Documents/Claude/Projects/Valley Pawn OS"
LOGDIR="$HOME/Library/Logs/valleypawn"; mkdir -p "$LOGDIR"
/usr/bin/python3 "$OS_DIR/bin/real_estate_weekly.py" "$@" 2>&1 | tee -a "$LOGDIR/$AGENT.log"
exit ${PIPESTATUS[0]}
