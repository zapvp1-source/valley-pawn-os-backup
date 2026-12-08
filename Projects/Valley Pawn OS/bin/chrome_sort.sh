#!/bin/bash
# chrome_sort.sh pause|resume|status   (v1, 2026-12-07)
#
# WHY: two Chromes share one Dock icon: Joshua's own Chrome and the always-on automation Chrome
# (com.valleypawn.browser-host, profile pw-vp, signed in as fullcirclepawn@gmail.com). Dock clicks and
# `open` calls can raise the automation one, the host loop hides it again within 20 s, and Joshua cannot
# find his own window. 12/7: he could not reach an Action1 tab for over an hour.
#
#   pause   turn the always-on automation Chrome OFF (config enabled=false + graceful stop; checks fall back
#           to their own short hidden runs), then put Joshua's own Chrome on the main screen, in front, and
#           show the tab named by $2 (URL fragment) if given.
#   resume  turn the always-on automation Chrome back on (the launchd loop starts it hidden).
#   status  print what is running. Changes nothing.
set +e
OS="$HOME/Documents/Claude/Projects/Valley Pawn OS"
CFG="$OS/fleet/state/browser_host/config.json"
LOGDIR="$HOME/Library/Logs/valleypawn"; mkdir -p "$LOGDIR"; LOG="$LOGDIR/chrome-sort.log"
ts() { date "+%Y-%m-%d %H:%M:%S"; }
mains() { ps -axo pid=,command= | grep -E '/Applications/Google Chrome\.app/Contents/MacOS/Google Chrome( |$)' | grep -v -- '--type=' | grep -v grep; }
own_pid()  { mains | grep -v -- '--user-data-dir=' | awk '{print $1}' | head -1; }
auto_cnt() { mains | grep -c -- '--user-data-dir='; }
setcfg() { /usr/bin/python3 - "$CFG" "$1" <<'PY'
import json,sys
p,v=sys.argv[1],sys.argv[2]=="true"
d=json.load(open(p)); d["enabled"]=v; json.dump(d,open(p,"w"),indent=1); print("config enabled =",v)
PY
}
show() { echo "--- Chrome main processes $(ts) ---"; mains | cut -c1-200; }

case "$1" in
status) show; cat "$CFG" | head -3; exit 0;;
resume) setcfg true; echo "$(ts) RESUME automation Chrome" >> "$LOG"; exit 0;;
onetab)
  # onetab <site-fragment> <keep-fragment>: in Joshua's own Chrome, close every tab of that site except the one
  # whose URL contains keep-fragment, then show that tab in front. Only when no automation Chrome is running.
  [ "$(auto_cnt)" != 0 ] && { echo "automation Chrome running; not touching tabs"; exit 1; }
  [ -z "$2" ] || [ -z "$3" ] && { echo "usage: onetab site keep"; exit 2; }
  osascript - "$2" "$3" <<'OSA'
on run argv
  set site to item 1 of argv
  set keep to item 2 of argv
  set closed to 0
  set hit to "not found"
  tell application "Google Chrome"
    repeat with w in windows
      set n to count of tabs of w
      repeat with i from n to 1 by -1
        set u to URL of tab i of w
        if u contains site and u does not contain keep then
          close tab i of w
          set closed to closed + 1
        end if
      end repeat
    end repeat
    repeat with w in windows
      set ti to 0
      repeat with t in tabs of w
        set ti to ti + 1
        if (URL of t) contains keep then
          set active tab index of w to ti
          set index of w to 1
          set hit to "shown"
        end if
      end repeat
    end repeat
    activate
  end tell
  return "closed " & closed & " tab(s) of " & site & "; kept tab: " & hit
end run
OSA
  exit 0;;
pause) ;;
*) echo "usage: chrome_sort.sh pause [url-fragment] | resume | status"; exit 2;;
esac

show
cp "$CFG" "$CFG.bak-chromesort" 2>/dev/null
setcfg false
/usr/bin/python3 "$OS/bin/vp_browser_host.py" stop
for i in $(seq 1 30); do [ "$(auto_cnt)" = 0 ] && break; sleep 2; done
echo "automation Chrome processes left: $(auto_cnt)"
PID=$(own_pid)
if [ -z "$PID" ]; then /usr/bin/open -n -a "Google Chrome"; sleep 8; PID=$(own_pid); echo "started own Chrome pid $PID"; fi
[ -z "$PID" ] && { echo "FAILED: own Chrome not running"; exit 1; }
osascript <<OSA
tell application "System Events"
  set p to first process whose unix id is $PID
  set visible of p to true
  set i to 0
  repeat with w in windows of p
    set i to i + 1
    try
      set value of attribute "AXMinimized" of w to false
    end try
    try
      set position of w to {60 + (i - 1) * 30, 40 + (i - 1) * 30}
      set size of w to {1500, 980}
    end try
  end repeat
  set frontmost of p to true
  return "own Chrome pid $PID: moved " & i & " window(s) to the main screen"
end tell
OSA
if [ "$(auto_cnt)" = 0 ]; then
osascript - "$2" <<'OSA'
on run argv
  set frag to item 1 of argv
  tell application "Google Chrome"
    set nW to count of windows
    set nT to 0
    set hit to "none"
    repeat with w in windows
      set ti to 0
      repeat with t in tabs of w
        set ti to ti + 1
        set nT to nT + 1
        if frag is not "" and (URL of t) contains frag and hit is "none" then
          set active tab index of w to ti
          set index of w to 1
          set hit to "shown (tab " & ti & ")"
        end if
      end repeat
    end repeat
    activate
    return "own Chrome: " & nW & " window(s), " & nT & " tab(s); requested tab: " & hit
  end tell
end run
OSA
else
  echo "automation Chrome still running; tab not selected"
fi
show
echo "$(ts) PAUSE done (own pid $PID, automation left $(auto_cnt))" >> "$LOG"
exit 0
