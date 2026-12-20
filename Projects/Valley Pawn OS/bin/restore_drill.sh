#!/bin/bash
# restore_drill.sh — Restore Drill (Time Machine leg). 2026-12-19, Tech Stack Agent.
# Copies a fixed set of test files OUT of the newest Time Machine backup on the NAS into
# fleet/restore_drills/<date>/tm/ and compares each with the live file (sha256). Never writes
# over a live file; touches nothing else. Allow-listed for the host job queue.
set +e
OS="$HOME/Documents/Claude/Projects/Valley Pawn OS"
P="$HOME/Documents/Claude/Projects"
D="$OS/fleet/restore_drills/$(date +%Y-%m-%d)/tm"; mkdir -p "$D"
FILES=("$OS/BUSINESS_OS.md.backup.20260619" "$OS/bin/vp_lib.sh" "$P/Bravo Data Extraction/BravoMapper.ahk" "$P/Bravo Data Extraction/BRAVO_HEALTH_RUNBOOK.md")
T0=$(date +%s)
LATEST=$(tmutil latestbackup 2>&1 | tail -1)
echo "start: $(date)"; echo "latest backup: $LATEST"
# Try mounting the newest snapshot directly, read-only, in a private folder (unmounted at the end).
MYMNT=""
if [ ! -d "$LATEST" ]; then
  DEV=$(mount | awk '/Backups of/ && /apfs/ && !/@/ {print $1; exit}')
  SNAP="com.apple.TimeMachine.$(basename "$LATEST" .backup).backup"
  echo "backup volume device: ${DEV:-not mounted}  snapshot: $SNAP"
  if [ -n "$DEV" ]; then
    MYMNT="$HOME/.vp-studio/restore_drill_mnt"; mkdir -p "$MYMNT"
    if mount_apfs -o ro,nobrowse -s "$SNAP" "$DEV" "$MYMNT" 2>&1; then LATEST="$MYMNT"; echo "mounted newest snapshot directly"; else MYMNT=""; fi
  fi
fi
# Backup snapshots are only reachable once mounted; listing the backups makes macOS mount them.
if [ ! -d "$LATEST" ]; then
  DEST=$(tmutil destinationinfo 2>/dev/null | awk -F': ' '/Mount Point/{print $2; exit}')
  echo "destination mount: ${DEST:-none}"
  tmutil listbackups 2>&1 | tail -2
  [ -n "$DEST" ] && tmutil listbackups -d "$DEST" 2>&1 | tail -2
  n=0; while [ ! -d "$LATEST" ] && [ $n -lt 4 ]; do sleep 15; n=$((n+1)); done
  [ -d "$LATEST" ] || LATEST=$(ls -d /Volumes/.timemachine/*/*.backup/*.backup 2>/dev/null | sort | tail -1)
  echo "using mounted backup: ${LATEST:-NONE MOUNTED}"
  mount | grep -c "TimeMachine.*backup"
fi
echo "top of backup:"; ls "$LATEST" 2>&1 | head -5
echo "inside:"; ls -la "$LATEST"/*.backup 2>&1 | head -8
ROOT=""
for c in "$LATEST/Data" "$LATEST"/*.backup/Data "$LATEST"/*.backup/* "$LATEST/Macintosh HD - Data" "$LATEST"; do [ -d "$c/Users" ] && { ROOT="$c"; break; }; done
echo "data root: ${ROOT:-NOT FOUND}"
PASS=0; FAIL=0
for f in "${FILES[@]}"; do
  s=$(date +%s); b="$ROOT$f"; out="$D/$(basename "$f")"
  if [ -n "$ROOT" ] && cp "$b" "$out" 2>/tmp/rd_err.$$; then
    h1=$(shasum -a 256 "$out" | awk '{print $1}'); h2=$(shasum -a 256 "$f" | awk '{print $1}')
    if [ "$h1" = "$h2" ]; then r="MATCH"; PASS=$((PASS+1)); else r="DIFFERS (live file changed since backup?)"; FAIL=$((FAIL+1)); fi
    echo "RESTORED $(basename "$f") $(wc -c < "$out" | tr -d ' ') bytes in $(( $(date +%s) - s ))s — $r"
  else
    echo "FAILED   $(basename "$f"): $(cat /tmp/rd_err.$$ 2>/dev/null | head -2)"; FAIL=$((FAIL+1))
  fi
  rm -f /tmp/rd_err.$$
done
[ -n "$MYMNT" ] && { umount "$MYMNT" 2>&1; echo "unmounted drill mount"; }
echo "result: $PASS restored+verified, $FAIL failed, total $(( $(date +%s) - T0 ))s"
echo "end: $(date)"
exit 0
