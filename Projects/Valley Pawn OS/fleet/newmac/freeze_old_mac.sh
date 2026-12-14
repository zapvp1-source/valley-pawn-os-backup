#!/bin/bash
# New Mac migration - freeze the OLD Mac so no automation can run on two machines.
# Usage: freeze_old_mac.sh inspect   (read-only report)
#        freeze_old_mac.sh freeze    (stop + hold every com.valleypawn agent, save+clear crontab, stop VMs, quit Chrome)
#        freeze_old_mac.sh unfreeze  (ROLLBACK: put everything back exactly)
set -u
MODE="${1:-inspect}"
TS=20261212
HERE="$HOME/Documents/Claude/Projects/Valley Pawn OS/fleet/newmac"
OUT="$HERE/SNAPSHOT_$TS"
LA="$HOME/Library/LaunchAgents"
HOLD="$HOME/Library/LaunchAgents.frozen-$TS"
mkdir -p "$OUT"
U=$(id -u)

report() {
  {
  echo "== $(date) mode=$MODE host=$(scutil --get ComputerName) macOS=$(sw_vers -productVersion) user=$(whoami)"
  echo "== loaded valleypawn jobs"; launchctl list | grep -i valleypawn
  echo "== ALL user LaunchAgents files"; ls -1 "$LA"
  echo "== hold folder"; ls -1 "$HOLD" 2>/dev/null | wc -l
  echo "== crontab"; crontab -l 2>&1
  echo "== Parallels VMs"; /usr/local/bin/prlctl list -a 2>&1
  echo "== login items"; osascript -e 'tell application "System Events" to get the name of every login item' 2>&1
  echo "== disk"; df -h / /System/Volumes/Data
  echo "== Documents iCloud?"; ls -ld "$HOME/Library/Mobile Documents/com~apple~CloudDocs" 2>&1; brctl status 2>/dev/null | head -5
  } > "$OUT/report_$MODE.txt" 2>&1
}

case "$MODE" in
inspect) report ;;
freeze)
  report
  mkdir -p "$HOLD"
  crontab -l > "$OUT/crontab_saved.txt" 2>/dev/null && crontab -r 2>/dev/null
  for p in "$LA"/com.valleypawn.*.plist; do
    [ -e "$p" ] || continue
    launchctl bootout "gui/$U" "$p" 2>/dev/null
    mv "$p" "$HOLD/"
  done
  for vm in $(/usr/local/bin/prlctl list -o uuid --no-header 2>/dev/null); do /usr/local/bin/prlctl stop "$vm" 2>&1; done
  osascript -e 'quit app "Google Chrome"' 2>/dev/null
  sleep 5
  MODE=after_freeze; report
  echo "FROZEN. Remaining valleypawn jobs loaded: $(launchctl list | grep -ci valleypawn)  Held plists: $(ls "$HOLD" | wc -l)"
  ;;
unfreeze)
  for p in "$HOLD"/com.valleypawn.*.plist; do
    [ -e "$p" ] || continue
    mv "$p" "$LA/"; launchctl bootstrap "gui/$U" "$LA/$(basename "$p")" 2>/dev/null
  done
  [ -s "$OUT/crontab_saved.txt" ] && crontab "$OUT/crontab_saved.txt"
  MODE=after_unfreeze; report
  echo "UNFROZEN. Loaded valleypawn jobs: $(launchctl list | grep -ci valleypawn)"
  ;;
esac
echo DONE
