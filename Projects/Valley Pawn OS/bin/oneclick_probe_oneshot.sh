#!/bin/bash
# oneclick_probe_oneshot.sh (2026-12-07): one-click packet, READ-ONLY Bravo probe, once on RUN_DATE after stores close.
# InvReportBuild critdump2 = select each live Inventory saved report, record its filters, leave by Cancel. No clicks by
# coordinate, nothing saved. inv_report_build.sh does the contention check and skips if Bravo is busy. Silent (Rule 16).
RUN_DATE="2026-12-07"
[ "$(date +%F)" = "$RUN_DATE" ] || exit 0
M="$HOME/Library/Logs/valleypawn/.oneclick_probe_done_$RUN_DATE"; [ -f "$M" ] && exit 0
out=$(bash "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/inv_report_build.sh" WAY critdump2 2>&1)
echo "$out" | tail -3
case "$out" in *BUSY*) exit 0 ;; esac
touch "$M"
