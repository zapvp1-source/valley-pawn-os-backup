#!/bin/bash
# READ-ONLY Time Machine status for the host queue (new Mac setup 2026-12-13). Changes nothing.
echo "== tmutil status"; tmutil status 2>&1
echo "== destinationinfo"; tmutil destinationinfo 2>&1
echo "== latestbackup"; tmutil latestbackup 2>&1 | tail -2
echo "== mounts"; mount | grep -i -E "smb|afp|TimeMachine|backup" 2>&1
echo "== ping"; ping -c 1 -t 3 valleypawn-nas.local 2>&1 | head -2
echo "== last TM log lines"; log show --last 6h --style compact --predicate 'subsystem == "com.apple.TimeMachine"' 2>/dev/null | grep -v -i "debug" | tail -25
