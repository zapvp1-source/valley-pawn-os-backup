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
# 2026-12-21: on the new Mac parallels.log has no SetMode line, so this agent was blind while the screen grew to
# 5120x2880 (2560x1440) and the FFL weekly ranking's date picker missed (Bravo's layout scales with the screen).
# Fallback: read the size from the newest pull screenshot (logs/*_s0-dashboard.png, written by every Bravo pull in
# the last 6 hours). Too BIG is now wrong as well as too small: anything outside 1817x1001..2000x1130 gets fixed.
if [ -z "$PW" ]; then
  SHOT=$(find "$BRAVO/logs" -maxdepth 1 -name '*_s0-dashboard.png' -mmin -360 -print0 2>/dev/null | xargs -0 ls -t 2>/dev/null | head -1)
  if [ -n "$SHOT" ]; then
    SW=$(sips -g pixelWidth "$SHOT" 2>/dev/null | awk '/pixelWidth/{print $2}'); SH=$(sips -g pixelHeight "$SHOT" 2>/dev/null | awk '/pixelHeight/{print $2}')
    [ -n "$SW" ] && [ -n "$SH" ] && { PW=$((SW*2)); PH=$((SH*2)); }
  fi
fi
[ -z "$PW" ] && { vlog "no SetMode line in parallels.log and no recent pull screenshot — cannot tell the screen size"; exit 0; }
GW=$((PW/2)); GH=$((PH/2))
if [ "$GW" -ge "$TW" ] && [ "$GH" -ge "$TH" ] && [ "$GW" -le 2000 ] && [ "$GH" -le 1130 ]; then echo "OK ${GW}x${GH}"; exit 0; fi
vlog "Bravo VM screen is ${GW}x${GH}, want ${TW}x${TH}"
[ "$1" = "--check" ] && { echo "WRONG ${GW}x${GH}"; exit 2; }
# 2026-12-06 PRIMARY FIX: set the size from INSIDE Windows (reports/DisplayFix.ahk -> 3840x2160 = 1920x1080), which
# needs no Mac window, no Accessibility and never touches Joshua's screen. It runs as a normal queued Bravo job, so it
# never interrupts a pull. At most one per 30 min; the Mac-window path below is only a fallback if it keeps failing.
DFSTAMP="$OS_DIR/fleet/state/bravo_displayfix_last"
if [ ! -f "$DFSTAMP" ] || [ $(( $(date +%s) - $(stat -f %m "$DFSTAMP") )) -ge 1800 ]; then
  ID="display-fix-$(date +%Y%m%dT%H%M%S)"
  printf '{"id":"%s","requested_at":"%s","reports":[{"name":"display-fix","stores":["CUL"],"date":"%s"}]}' "$ID" "$(date +%Y-%m-%dT%H:%M:%S%z)" "$(date +%F)" > "$BRAVO/triggers/$ID.json"
  touch -t "$(date -v-6H +%Y%m%d%H%M)" "$BRAVO/triggers/$ID.json" 2>/dev/null   # oldest = next in line
  touch "$DFSTAMP"
  vlog "queued $ID (sets Windows to 1920x1080 from inside the VM)"
  exit 0
fi
if [ "$GW" -ge "$TW" ] && [ "$GH" -ge "$TH" ]; then vlog "screen too big (${GW}x${GH}); display fix already queued in the last 30 min"; exit 0; fi
# 2026-12-04 PM (Joshua: "windows jumping up on my screen while I am trying to work"): never open/resize the VM
# window while the Mac is in use. Only act after 10 min with no keyboard/mouse, and after a failed attempt wait 2 h.
IDLE=$(ioreg -c IOHIDSystem 2>/dev/null | awk '/HIDIdleTime/ {print int($NF/1000000000); exit}')
NOWF="$OS_DIR/fleet/state/bravo_vm_window_now"
# 2026-12-06: one-shot "do it now" flag (Joshua has the Parallels window open) skips the idle gate and backoff once.
if [ -f "$NOWF" ]; then rm -f "$NOWF" "$OS_DIR/fleet/state/bravo_vm_window_backoff"; IDLE=9999; fi
if [ "${IDLE:-0}" -lt 600 ]; then echo "$(date '+%F %T') deferred: Mac in use (idle ${IDLE:-?}s)"; exit 0; fi
BACKOFF="$OS_DIR/fleet/state/bravo_vm_window_backoff"
if [ -f "$BACKOFF" ] && [ $(( $(date +%s) - $(stat -f %m "$BACKOFF") )) -lt 7200 ]; then
  echo "$(date '+%F %T') backing off after a failed resize"; exit 0; fi
# 2026-12-04: no store-hours wait — a wrong size silently breaks the FFL/month-end/eBay pulls all day; resizing
# is safe whenever the pipeline is idle (bravo_busy check below).
# 2026-12-06: the resize kept failing to find the VM window, yet each attempt held the Bravo queue (up to 25 min) and
# once hung with triggers parked in _vmhold. Find the window FIRST; hold the queue only when there is something to resize.
open -a "Parallels Desktop" >/dev/null 2>&1; sleep 10
osascript -e 'tell application "System Events"' -e 'repeat with pr in (every process whose name is "Parallels Desktop" or name contains "prl_client_app")' -e 'try' -e 'click menu item "Windows 11" of menu 1 of menu bar item "Window" of menu bar 1 of pr' -e 'end try' -e 'end repeat' -e 'end tell' >/dev/null 2>&1
sleep 5
PROBE=$(osascript <<'EOFP' 2>&1
tell application "System Events"
  with timeout of 25 seconds
    set r to "none"
    set procs to ""
    repeat with pr in (every process whose visible is true)
      try
        set c to count of windows of pr
        if c > 0 then set procs to procs & (name of pr) & "[" & c & "] "
        repeat with x in windows of pr
          if (name of x as text) contains "Windows 11" then set r to "found in " & (name of pr)
        end repeat
      end try
    end repeat
    return r & " | " & procs
  end timeout
end tell
EOFP
)
if [ "${PROBE#found}" = "$PROBE" ]; then
  vlog "probe: VM window not visible (${PROBE:0:500}) — queue not held"
  G="$OS_DIR/fleet/state/bravo_vm_geometry_diag.txt"
  { echo "== $(date)"; echo "-- config.pvs window/geometry lines"; grep -n -i -E "geometr|frame|windowrect|window_|<Window|Scale|Resolution|Coherence|ViewMode|StartupView" "$HOME/Parallels/Windows 11.pvm/config.pvs" 2>&1 | head -80
    echo "-- prefs"; defaults read "com.parallels.Parallels Desktop" 2>/dev/null | grep -i -E "frame|window|geometr|rect" | head -60
    echo "-- CG windows (owner, bounds, layer)"; /usr/bin/osascript -l JavaScript -e 'ObjC.import("CoreGraphics"); var a=ObjC.castRefToObject($.CGWindowListCopyWindowInfo(0,0)); var o=[]; for (var i=0;i<a.count;i++){var w=a.objectAtIndex(i); var own=ObjC.unwrap(w.objectForKey("kCGWindowOwnerName")); if(/arallels|prl|Windows/.test(own)){var b=w.objectForKey("kCGWindowBounds"); o.push(own+" layer="+ObjC.unwrap(w.objectForKey("kCGWindowLayer"))+" onscreen="+ObjC.unwrap(w.objectForKey("kCGWindowIsOnscreen"))+" "+ObjC.unwrap(b.objectForKey("Width"))+"x"+ObjC.unwrap(b.objectForKey("Height"))+"@"+ObjC.unwrap(b.objectForKey("X"))+","+ObjC.unwrap(b.objectForKey("Y"))+" name="+ObjC.unwrap(w.objectForKey("kCGWindowName")));}} o.join("\n")' 2>&1
    echo "-- screen locked?"; ioreg -n Root -d1 -a 2>/dev/null | grep -A1 -i CGSSessionScreenIsLocked | head -2
  } > "$G" 2>&1
  MODE=prefs
else
  MODE=ax
fi
vlog "probe: ${PROBE:0:200}"
vp_lock "$AGENT" 20
# 2026-12-04: the pipeline is almost never idle for 6 min in the daytime, so a wrong size could persist all day.
# Instead: hold any QUEUED triggers (move to triggers/_vmhold), wait (max 25 min) for the run in progress to finish,
# resize, then put the held triggers back with their original order (mtime preserved by mv). Held at most ~1 min.
HOLD="$BRAVO/triggers/_vmhold"; mkdir -p "$HOLD"
restore() { for f in "$HOLD"/*.json; do [ -f "$f" ] && mv "$f" "$BRAVO/triggers/"; done; }
trap restore EXIT
for f in "$BRAVO"/triggers/*.json; do [ -f "$f" ] && mv "$f" "$HOLD/"; done
n=0; while ACT=$(bravo_active 2); do
  n=$((n+1)); [ $n -gt 24 ] && { vlog "a Bravo run is still active after 8 min ($ACT) — will fix on a later pass"; exit 0; }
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
# 2026-12-06: the Parallels Desktop app itself was not running (only the VM process), so there was no window or
# menu to use. Launch the app first; it brings up the running VM's window.
open -a "Parallels Desktop" >/dev/null 2>&1; sleep 15
open "$HOME/Parallels/Windows 11.pvm" >/dev/null 2>&1
sleep 5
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
  -- 2026-12-06: the VM window was not found under the Parallels processes. Look at EVERY process that has a window
  -- titled "Windows 11" (the 13:09 UI-element walk hung, so this stays to plain window lists, 25 s cap).
  if w is missing value then
    with timeout of 25 seconds
      repeat with pr in (every process whose visible is true)
        try
          repeat with x in windows of pr
            if (name of x as text) contains "Windows 11" then
              set w to x
              set seen to seen & " found in " & (name of pr)
            end if
          end repeat
        end try
        if w is not missing value then exit repeat
      end repeat
    end timeout
    if w is missing value then
      try
        set seen to seen & " | procs with windows: "
        repeat with pr in (every process whose visible is true)
          set c to count of windows of pr
          if c > 0 then set seen to seen & (name of pr) & "[" & c & "] "
        end repeat
      end try
    end if
  end if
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
    return seen & " | resized " & sw & "x" & sh & " -> " & (sw + $DW) & "x" & (sh + $DH)
  end tell
end tell
EOF
)
if [ "$MODE" = "prefs" ]; then
  # 2026-12-06 DURABLE FIX: the VM window lives on another Space, invisible to Accessibility, so it cannot be resized
  # directly. Parallels keeps each VM window's size in its preferences (Console.{uuid}.0.N.Window Normal Geometry =
  # @Rect(x y w h), w/h = the Windows screen in points). Close the VM window through Parallels' own menus (the VM keeps
  # running: On window close = keep-running), write 1817x1001 into those keys, reopen it from the Window menu.
  UUID="{7dc84f03-4e68-4f43-9596-bf8a7dfb8e0a}"; DOM="com.parallels.Parallels Desktop"
  menu() { osascript -e 'tell application "System Events"' -e 'repeat with pr in (every process whose name is "Parallels Desktop" or name contains "prl_client_app")' -e 'try' -e "click menu item \"$2\" of menu 1 of menu bar item \"$1\" of menu bar 1 of pr" -e 'return "clicked"' -e 'end try' -e 'end repeat' -e 'return "not clicked"' -e 'end tell' 2>&1; }
  R1=$(menu Window "Windows 11"); sleep 3
  FILES=$(osascript -e 'tell application "System Events"' -e 'repeat with pr in (every process whose name is "Parallels Desktop" or name contains "prl_client_app")' -e 'try' -e 'return (name of every menu item of menu 1 of menu bar item "File" of menu bar 1 of pr) as text' -e 'end try' -e 'end repeat' -e 'end tell' 2>&1)
  R2=$(menu File "Close Window"); [ "$R2" = "clicked" ] || R2=$(menu File "Close")
  sleep 6
  NG=""
  for n in 0 1 2; do
    cur=$(defaults read "$DOM" "Console.$UUID.0.$n.Window Normal Geometry" 2>/dev/null)
    case "$cur" in "@Rect(0 0 0 0)"|"") continue;; esac
    set -- $(echo "$cur" | tr -d '@Rect()' ); X=$1; Y=$2
    X=$((X-DW)); [ $X -lt 0 ] && X=0; [ $Y -lt 63 ] && Y=63
    defaults write "$DOM" "Console.$UUID.0.$n.Window Normal Geometry" "@Rect($X $Y $TW $TH)"
    defaults write "$DOM" "Console.$UUID.0.$n.Window Frame Geometry" "@Rect($X $((Y-38)) $TW $((TH+38)))"
    NG="$NG 0.$n:$cur->@Rect($X $Y $TW $TH)"
  done
  sleep 2
  R3=$(menu Window "Windows 11")
  OUT="prefs path: bring=$R1 close=$R2 (File menu: ${FILES:0:160}) geometry:$NG reopen=$R3"
fi
vlog "window: $OUT"
sleep 12
read PW PH < <(mode); GW=$((PW/2)); GH=$((PH/2))
if [ "$GW" -ge "$TW" ] && [ "$GH" -ge "$TH" ]; then
  vlog "FIXED — screen now ${GW}x${GH}"
  # keep it out of Joshua's way: minimize, then confirm the guest kept the size (un-minimize if it did not)
  osascript -e 'tell application "System Events"' -e 'repeat with pr in (every process whose name contains "prl_" or name contains "Parallels")' -e 'repeat with x in windows of pr' -e 'if (name of x as text) contains "Windows 11" then set value of attribute "AXMinimized" of x to true' -e 'end repeat' -e 'end repeat' -e 'end tell' >/dev/null 2>&1
  sleep 12; read PW PH < <(mode)
  if [ $((PW/2)) -ge "$TW" ] && [ $((PH/2)) -ge "$TH" ]; then vlog "minimized; screen held at ${TW}x${TH}"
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
