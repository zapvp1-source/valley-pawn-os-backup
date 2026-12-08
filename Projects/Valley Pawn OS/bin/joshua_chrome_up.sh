#!/bin/bash
# joshua_chrome_up.sh [status]  —  make sure JOSHUA'S OWN Chrome (default profile) is running.  (v1, 2026-12-07)
#
# WHY: since the always-on automation Chrome (com.valleypawn.browser-host, profile pw-vp) exists, a
# "Google Chrome" process is ALWAYS running, so chrome_extension_watchdog.sh step 2
# (`pgrep -xq "Google Chrome" || open -ga "Google Chrome"`) never reopens Joshua's own Chrome after it
# quits or crashes. Clicking Chrome in the Dock then only raises the automation Chrome, which the host
# loop hides again within 20 s. Result (12/4-12/7): Joshua had no usable Chrome and Claude sessions were
# attached to the hidden automation Chrome, which has none of his sign-ins.
#
# WHAT: Joshua's own Chrome = a main "Google Chrome" process with NO --user-data-dir argument.
# If none is running, start one as a NEW instance (`open -n`), in the background (-g). Never touches the
# automation Chrome. `status` only prints. Log: ~/Library/Logs/valleypawn/joshua-chrome-up.log
set +e
LOGDIR="$HOME/Library/Logs/valleypawn"; mkdir -p "$LOGDIR"
LOG="$LOGDIR/joshua-chrome-up.log"
ts() { date "+%Y-%m-%d %H:%M:%S"; }
mains() { ps -axo pid=,lstart=,command= | grep -E '/Applications/Google Chrome\.app/Contents/MacOS/Google Chrome( |$)' | grep -v -- '--type=' | grep -v grep; }
own()   { mains | grep -v -- '--user-data-dir='; }

echo "--- Chrome main processes $(ts) ---"; mains | cut -c1-260
if [ -n "$(own)" ]; then
  echo "OWN Chrome already running"; exit 0
fi
[ "$1" = "status" ] && { echo "OWN Chrome NOT running (status only)"; exit 0; }
/usr/bin/open -n -g -a "Google Chrome"
echo "$(ts) STARTED Joshua's own Chrome (was not running)" >> "$LOG"
sleep 10
echo "--- after start $(ts) ---"; mains | cut -c1-260
if [ -n "$(own)" ]; then echo "OK own Chrome running"; exit 0; fi
echo "$(ts) FAILED to start own Chrome" >> "$LOG"; echo "FAILED"; exit 1
