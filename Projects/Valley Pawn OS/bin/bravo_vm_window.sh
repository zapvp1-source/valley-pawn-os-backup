#!/bin/bash
# bravo_vm_window.sh — keep the Bravo VM screen at 1817x1001 (native agent com.valleypawn.bravo-vm-window, added 2026-12-03).
# WHY: Parallels "Scale view mode: auto" makes Windows' resolution follow the size of the VM window on the Mac.
# On 11/1 11:15 the window got smaller (parallels.log SetMode 3634x2002 -> 2496x1372, later 2742x1590 = 1371x795),
# so Bravo's Custom Report dialog ran off the right edge and every FFL transfers (nics-transfers) pull failed from
# 11/1 on ("Could not locate the report Start/End date fields"). Every Bravo script was built at 1817x1001.
# WHAT: reads the guest's current mode from the VM's parallels.log; if it isn't 3634x2002 (1817x1001 at 2x) and the
# Bravo pipeline is idle, resizes the Parallels VM window by the difference (System Events), then re-checks.
# Never touches Bravo itself; no Slack. Usage: bravo_vm_window.sh [--check]  (--check = report only, change nothing)
AGENT="bravo-vm-window"; . "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/vp_lib.sh"
TW=1817; TH=1001
PLOG="$HOME/Parallels/Windows 11.pvm/parallels.log"
mode() { grep -a 'SetMode(0,' "$PLOG" | tail -1 | sed -n 's/.*SetMode(0,\([0-9]*\)x\([0-9]*\)x.*/\1 \2/p'; }
read PW PH < <(mode)
[ -z "$PW" ] && { vlog "no SetMode line in parallels.log — cannot tell the screen size"; exit 0; }
GW=$((PW/2)); GH=$((PH/2))
if [ "$GW" -eq "$TW" ] && [ "$GH" -eq "$TH" ]; then echo "OK ${GW}x${GH}"; exit 0; fi
vlog "Bravo VM screen is ${GW}x${GH}, want ${TW}x${TH}"
[ "$1" = "--check" ] && { echo "WRONG ${GW}x${GH}"; exit 2; }
# 2026-12-04 PM (Joshua: "windows jumping up on my screen while I am trying to work"): never open/resize the VM
# window while the Mac is in use. Only act after 10 min with no keyboard/mouse, and after a failed attempt wait 2 h.
IDLE=$(ioreg -c IOHIDSystem 2>/dev/null | awk '/HIDIdleTime/ {print int($NF/1000000000); exit}')
if [ "${IDLE:-0}" -lt 600 ]; then echo "$(date '+%F %T') deferred: Mac in use (idle ${IDLE:-?}s)"; exit 0; fi
BACKOFF="$OS_DIR/fleet/state/bravo_vm_window_backoff"
if [ -f "$BACKOFF" ] && [ $(( $(date +%s) - $(stat -f %m "$BACKOFF") )) -lt 7200 ]; then
  echo "$(date '+%F %T') backing off after a failed resize"; exit 0; fi
# 2026-12-04: no store-hours wait — a wrong size silently breaks the FFL/month-end/eBay pulls all day; resizing
# is safe whenever the pipeline is idle (bravo_busy check below).
vp_lock "$AGENT" 20
# 2026-12-04: the pipeline is almost never idle for 6 min in the daytime, so a wrong size could persist all day.
# Instead: hold any QUEUED triggers (move to triggers/_vmhold), wait (max 25 min) for the run in progress to finish,
# resize, then put the held triggers back with their original order (mtime preserved by mv). Held at most ~1 min.
HOLD="$BRAVO/triggers/_vmhold"; mkdir -p "$HOLD"
restore() { for f in "$HOLD"/*.json; do [ -f "$f" ] && mv "$f" "$BRAVO/triggers/"; done; }
trap restore EXIT
for f in "$BRAVO"/triggers/*.json; do [ -f "$f" ] && mv "$f" "$HOLD/"; done
n=0; while ACT=$(bravo_active 2); do
  n=$((n+1)); [ $n -gt 75 ] && { vlog "a Bravo run is still active after 25 min ($ACT) — will fix on a later pass"; exit 0; }
  for f in "$BRAVO"/triggers/*.json; do [ -f "$f" ] && mv "$f" "$HOLD/"; done
  sleep 20
done
vlog "pipeline quiet — held $(ls "$HOLD" 2>/dev/null | wc -l | tr -d ' ') queued trigger(s) for the resize"
DW=$((TW-GW)); DH=$((TH-GH))
# 2026-12-04: the VM was found in Coherence mode (no "Windows 11" window; Bravo shows as its own Mac window), so
# there was nothing to resize. Log Parallels' windows + View menu, and if a "Window"/"Exit Coherence" item exists
# switch the VM back to a normal window first, then resize below.
DIAG=$(osascript <<'EOF2' 2>&1
tell application "System Events"
  tell process "Parallels Desktop"
    set wn to {}
    repeat with x in windows
      set end of wn to (name of x as text)
    end repeat
    set mv to {}
    try
      set mv to name of every menu item of menu 1 of menu bar item "View" of menu bar 1
    end try
    set acted to "none"
    repeat with nm in mv
      set t to nm as text
      if t is "Exit Coherence" or t is "Window" then
        try
          click menu item t of menu 1 of menu bar item "View" of menu bar 1
          set acted to t
        end try
        exit repeat
      end if
    end repeat
    return "windows=" & (wn as text) & " | view=" & (mv as text) & " | clicked=" & acted
  end tell
end tell
EOF2
)
vlog "parallels: ${DIAG:0:600}"
sleep 8
# 2026-12-04: Parallels had NO window open (prl_vm_app[0] prl_client_app[0]) — the VM was running with its window
# closed, so the guest kept the last size (1371x795) and there was nothing to resize. Open the VM's window first.
# 2026-12-04 diag: what does Parallels' own CLI say about the VM and its display options?
PRL=$(command -v prlctl || echo /usr/local/bin/prlctl)
D="$OS_DIR/fleet/state/bravo_vm_window_diag.txt"
{ echo "== $(date)"; "$PRL" list -a 2>&1; echo "-- info"; "$PRL" list -i "Windows 11" 2>&1 | grep -iE "video|display|resol|scale|retina|state|mode|window|coherence|headless" ;
  echo "-- set help"; "$PRL" set --help 2>&1 | grep -iE "resol|video|scale|retina|display|screen|window|headless|startup-view|coherence" ;
  echo "-- windows"; osascript -e 'tell application "System Events" to get name of every window of every process whose name contains "prl"' 2>&1; } > "$D" 2>&1
vlog "opening the Windows 11 VM window"
vlog "mac displays: $(system_profiler SPDisplaysDataType 2>/dev/null | grep -E "Resolution|UI Looks like|Main Display" | tr -s " " | tr "\n" ";")"
open "$HOME/Parallels/Windows 11.pvm" >/dev/null 2>&1
# 2026-12-04: "open .pvm" does not bring back a closed window for a running VM. Use Parallels' own Window menu,
# which lists each VM; choosing "Windows 11" re-opens its window.
WM=$(osascript <<'EOF3' 2>&1
tell application "System Events"
  set r to "no Parallels Desktop process"
  repeat with pr in (every process whose name is "Parallels Desktop" or name contains "prl_client_app")
    try
      set its_items to name of every menu item of menu 1 of menu bar item "Window" of menu bar 1 of pr
      set r to "window menu=" & (its_items as text)
      repeat with nm in its_items
        if (nm as text) contains "Windows 11" then
          click menu item (nm as text) of menu 1 of menu bar item "Window" of menu bar 1 of pr
          set r to r & " | clicked " & (nm as text)
          exit repeat
        end if
      end repeat
    on error e
      set r to "window menu error: " & e
    end try
  end repeat
  return r
end tell
EOF3
)
vlog "parallels ${WM:0:400}"
sleep 10
OUT=$(osascript <<EOF 2>&1
tell application "System Events"
  set w to missing value
  set seen to ""
  repeat with pr in (every process whose name contains "Parallels" or name contains "prl_" or name contains "Windows 11")
    set seen to seen & (name of pr) & "[" & (count of windows of pr) & "] "
    repeat with x in windows of pr
      if (name of x as text) contains "Windows 11" then set w to x
    end repeat
  end repeat
  if w is missing value then return "no VM window; processes: " & seen
  tell w
    set {px, py} to position of w
    set {sw, sh} to size of w
    if px < 0 then set px to 0
    -- 2026-12-04: the first resize stopped at 1728 wide (window hit the right edge of its display).
    -- Shift the window left by the width it needs before growing it, so it has room.
    set px to px - $DW
    if px < 0 then set px to 0
    set position of w to {px, 25}
    set size of w to {sw + $DW, sh + $DH}
    return "resized " & sw & "x" & sh & " -> " & (sw + $DW) & "x" & (sh + $DH)
  end tell
end tell
EOF
)
vlog "window: $OUT"
sleep 12
read PW PH < <(mode); GW=$((PW/2)); GH=$((PH/2))
if [ "$GW" -eq "$TW" ] && [ "$GH" -eq "$TH" ]; then
  vlog "FIXED — screen now ${GW}x${GH}"
  # keep it out of Joshua's way: minimize, then confirm the guest kept the size (un-minimize if it did not)
  osascript -e 'tell application "System Events"' -e 'repeat with pr in (every process whose name contains "prl_" or name contains "Parallels")' -e 'repeat with x in windows of pr' -e 'if (name of x as text) contains "Windows 11" then set value of attribute "AXMinimized" of x to true' -e 'end repeat' -e 'end repeat' -e 'end tell' >/dev/null 2>&1
  sleep 12; read PW PH < <(mode)
  if [ $((PW/2)) -eq "$TW" ] && [ $((PH/2)) -eq "$TH" ]; then vlog "minimized; screen held at ${TW}x${TH}"
  else
    osascript -e 'tell application "System Events"' -e 'repeat with pr in (every process whose name contains "prl_" or name contains "Parallels")' -e 'repeat with x in windows of pr' -e 'if (name of x as text) contains "Windows 11" then set value of attribute "AXMinimized" of x to false' -e 'end repeat' -e 'end repeat' -e 'end tell' >/dev/null 2>&1
    vlog "minimizing changed the screen to $((PW/2))x$((PH/2)) — window left open"
  fi
  exit 0
fi
vlog "still ${GW}x${GH} after resize"
touch "$BACKOFF"
# leave Joshua's screen as it was: minimize the VM window we opened
osascript -e 'tell application "System Events"' -e 'repeat with pr in (every process whose name contains "prl_" or name contains "Parallels")' -e 'repeat with x in windows of pr' -e 'if (name of x as text) contains "Windows 11" then set value of attribute "AXMinimized" of x to true' -e 'end repeat' -e 'end repeat' -e 'end tell' >/dev/null 2>&1
ledger "$AGENT" "The Bravo computer's screen is the wrong size (${GW}x${GH}); some Bravo reports cannot run until it is ${TW}x${TH}. Window resize result: ${OUT:0:120}" "no"
exit 1
