#!/bin/bash
# Read-only check of the NEW Mac after migration. Changes nothing.
OUT="$HOME/Documents/Claude/Projects/Valley Pawn OS/fleet/newmac/SNAPSHOT_20261212/report_newmac_check.txt"
{
echo "== $(date) host=$(scutil --get ComputerName) local=$(scutil --get LocalHostName) model=$(sysctl -n hw.model) mem=$(($(sysctl -n hw.memsize)/1073741824))GB macOS=$(sw_vers -productVersion) user=$(whoami) uid=$(id -u)"
echo "== loaded valleypawn/healthos jobs (want 0)"; launchctl list | grep -i -E "valleypawn|healthos" | wc -l
echo "== LaunchAgents valleypawn plists live (want 0)"; ls ~/Library/LaunchAgents/com.valleypawn.*.plist 2>/dev/null | wc -l
echo "== held plists (want 232)"; ls ~/Library/LaunchAgents.frozen-20261212 | wc -l
echo "== other LaunchAgents"; ls ~/Library/LaunchAgents | grep -v -E "\.(bak|disabled)"
echo "== crontab (want none)"; crontab -l 2>&1
echo "== key paths"; for p in ~/bin ~/bin/vp-runner ~/.vp_secrets ~/Parallels "$HOME/Documents/Claude/Projects" "$HOME/Documents/Claude/Scheduled" "$HOME/Documents/valley-pawn" "/Applications/Claude.app" "/Applications/Google Chrome.app" "/Applications/Parallels Desktop.app"; do [ -e "$p" ] && echo "OK  $p" || echo "MISSING $p"; done
echo "== Parallels VMs"; /usr/local/bin/prlctl list -a 2>&1
echo "== python/brew"; which python3 brew ollama 2>&1; python3 --version 2>&1
echo "== iCloud dataless files under Documents/Claude (not yet downloaded)"; find "$HOME/Documents/Claude" -flags dataless 2>/dev/null | wc -l
echo "== Desktop&Documents in iCloud?"; ls -ld "$HOME/Library/Mobile Documents/com~apple~CloudDocs/Documents" 2>&1
echo "== FileVault"; fdesetup status
echo "== Time Machine dest"; tmutil destinationinfo 2>&1 | head -12
echo "== Backblaze"; ls -d /Library/Backblaze.bzpkg 2>&1
echo "== disk"; df -h / /System/Volumes/Data
echo "== power"; pmset -g | grep -E "sleep|autorestart|womp"
} > "$OUT" 2>&1
echo DONE
