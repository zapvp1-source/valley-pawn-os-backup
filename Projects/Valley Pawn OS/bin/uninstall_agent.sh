#!/bin/bash
# uninstall_agent.sh <label> — unload a launchd agent that was REPLACED or RETIRED on purpose (2026-12-20, Joshua:
# "yes as long as all functionality remains"). retire_agent.sh refuses when the program still exists and
# unload_oneshot.sh only takes *-oneshot; this is the deliberate path for an agent whose job moved elsewhere.
# SAFETY: only labels listed in fleet/retired_agents.txt (one per line, with the reason) can be unloaded.
# Reversible: plists are MOVED to fleet/_retired-oneshots/, never deleted; scripts stay in bin/.
# Restore: move the fleetcopy plist back to fleet/<label>.plist and run bin/install_agent.sh <label>.
set +e
LABEL="$1"; U=$(id -u)
OS="$HOME/Documents/Claude/Projects/Valley Pawn OS"
case "$LABEL" in com.valleypawn.*) ;; *) echo "REFUSED: not a com.valleypawn.* label"; exit 2;; esac
grep -q "^$LABEL[[:space:]]" "$OS/fleet/retired_agents.txt" 2>/dev/null || { echo "REFUSED: $LABEL is not listed in fleet/retired_agents.txt"; exit 2; }
P="$HOME/Library/LaunchAgents/$LABEL.plist"
launchctl bootout "gui/$U/$LABEL" 2>/dev/null && echo "booted out $LABEL" || echo "$LABEL was not loaded"
STAMP=$(date +%Y%m%d-%H%M%S); mkdir -p "$OS/fleet/_retired-oneshots"
[ -f "$P" ] && mv "$P" "$OS/fleet/_retired-oneshots/$LABEL.plist.retired-$STAMP" && echo "moved LaunchAgents plist"
[ -f "$OS/fleet/$LABEL.plist" ] && mv "$OS/fleet/$LABEL.plist" "$OS/fleet/_retired-oneshots/$LABEL.plist.fleetcopy-retired-$STAMP" && echo "moved fleet copy"
launchctl print "gui/$U/$LABEL" >/dev/null 2>&1 && { echo "STILL LOADED: $LABEL"; exit 1; } || echo "confirmed unloaded: $LABEL"
