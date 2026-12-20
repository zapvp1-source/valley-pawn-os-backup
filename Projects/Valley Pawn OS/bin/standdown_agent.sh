#!/bin/bash
# standdown_agent.sh <label> [--apply]   (added 2026-12-19, fleet intake run)
# Stand down a WORKING launchd agent that is no longer wanted, the reversible way:
# bootout + rename its plist to <label>.plist.disabled (the fleet's "deliberately stood down"
# convention) + archive a copy in fleet/_retired-oneshots/. Undo: rename back and bootstrap.
# retire_agent.sh refuses working agents on purpose; this tool only accepts labels on its own
# PERMITTED list, each added with a dated reason, so it can never unload anything else.
# Dry by default; --apply required.
set -u
PERMITTED="
com.valleypawn.mem-guard-nightly
"
# com.valleypawn.mem-guard-nightly — old-Mac (32GB) stopgap; on the new Mac (swap 0, 1.36TB free) it
#   still quit Safari and restarted Google Drive + the Claude app every night at 03:50 for no benefit.
#   FLEET_INTAKE row 2026-12-14 10:20, retired after the 7-day proof (12/12-12/19 passed).
OS="$HOME/Documents/Claude/Projects/Valley Pawn OS"; U=$(id -u)
LABEL="${1:-}"; APPLY=0; for a in "$@"; do [ "$a" = "--apply" ] && APPLY=1; done
echo "$PERMITTED" | grep -qx "$LABEL" || { echo "REFUSED: $LABEL is not on the permitted list"; exit 2; }
P="$HOME/Library/LaunchAgents/$LABEL.plist"
[ -f "$P" ] || { echo "REFUSED: no plist at $P (already stood down?)"; ls -l "$P.disabled" 2>/dev/null; exit 1; }
if [ $APPLY -eq 0 ]; then echo "DRY: would bootout $LABEL and rename $P -> $P.disabled"; launchctl print "gui/$U/$LABEL" >/dev/null 2>&1 && echo "currently loaded"; exit 0; fi
STAMP=$(date +%Y%m%d-%H%M%S); mkdir -p "$OS/fleet/_retired-oneshots"
cp -p "$P" "$OS/fleet/_retired-oneshots/$LABEL.plist.stooddown-$STAMP"
launchctl bootout "gui/$U/$LABEL" 2>/dev/null && echo "booted out $LABEL" || echo "$LABEL was not loaded"
mv "$P" "$P.disabled" && echo "renamed to $P.disabled"
launchctl print "gui/$U/$LABEL" >/dev/null 2>&1 && { echo "STILL LOADED"; exit 1; } || echo "confirmed unloaded: $LABEL"
