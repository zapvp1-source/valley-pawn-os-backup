#!/bin/bash
# New Mac Studio migration (2026-12-12): bring held launchd agents back, one wave at a time.
# Usage: newmac_bringup.sh wave1|wave2|wave3|parked|status
# - Moves each agent in fleet/newmac/<wave>.txt from ~/Library/LaunchAgents.frozen-20261212 back to ~/Library/LaunchAgents
# - Loads it ONLY if it was loaded on the old Mac at freeze time (fleet/newmac/loaded_at_freeze.txt)
# - Idempotent: already-restored agents are skipped. Writes a report to fleet/newmac/bringup_<wave>.log
OS="$HOME/Documents/Claude/Projects/Valley Pawn OS"
NM="$OS/fleet/newmac"
LA="$HOME/Library/LaunchAgents"
HOLD="$HOME/Library/LaunchAgents.frozen-20261212"
U=$(id -u)
W="${1:-status}"
LOG="$NM/bringup_$W.log"
if [ "$W" = status ]; then
  {
  echo "== $(date) status host=$(scutil --get ComputerName)"
  echo "held: $(ls "$HOLD" 2>/dev/null | grep -c valleypawn)  live plists: $(ls "$LA"/com.valleypawn.*.plist 2>/dev/null | wc -l)  loaded: $(launchctl list | grep -c valleypawn)"
  echo "== loaded with non-zero last exit:"; launchctl list | grep valleypawn | awk '$2!=0'
  } > "$LOG" 2>&1
  echo DONE; exit 0
fi
LIST="$NM/$W.txt"; [ -f "$LIST" ] || { echo "no list $LIST"; exit 1; }
{
echo "== $(date) wave=$W host=$(scutil --get ComputerName)"
while read -r L; do
  [ -z "$L" ] && continue
  P="$L.plist"
  if [ -f "$HOLD/$P" ]; then mv "$HOLD/$P" "$LA/$P" && echo "restored $L"; fi
  [ -f "$LA/$P" ] || { echo "MISSING $L"; continue; }
  if grep -qxF "$L" "$NM/loaded_at_freeze.txt"; then
    if launchctl list "$L" >/dev/null 2>&1; then echo "already-loaded $L"
    else launchctl bootstrap "gui/$U" "$LA/$P" 2>&1 && echo "loaded $L" || echo "LOAD-FAILED $L"; fi
  else echo "file-only (was not loaded on old Mac) $L"; fi
done < "$LIST"
sleep 20
echo "== after: loaded valleypawn=$(launchctl list | grep -c valleypawn) held=$(ls "$HOLD" | grep -c valleypawn)"
echo "== this wave, non-zero last exit:"
while read -r L; do launchctl list | awk -v l="$L" '$3==l && $2!=0'; done < "$LIST"
} > "$LOG" 2>&1
echo DONE
