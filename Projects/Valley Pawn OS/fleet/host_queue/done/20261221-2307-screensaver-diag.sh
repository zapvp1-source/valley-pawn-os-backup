#!/bin/bash
# read-only: screen saver not starting / stuck (Joshua 12/19-12/21)
echo "--- assertions ---"; /usr/bin/pmset -g assertions
echo "--- pmset ---"; /usr/bin/pmset -g
echo "--- screensaver prefs ---"; defaults -currentHost read com.apple.screensaver 2>&1
echo "--- idle secs ---"; ioreg -c IOHIDSystem | awk '/HIDIdleTime/ {print int($NF/1000000000); exit}'
echo "--- saver procs ---"; ps axo pid,etime,%cpu,command | grep -iE "caffeinat|ScreenSaver|legacyScreenSaver|WallpaperAgent|Aerial" | grep -v grep
