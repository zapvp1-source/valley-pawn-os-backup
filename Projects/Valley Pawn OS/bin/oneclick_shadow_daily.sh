#!/bin/bash
# oneclick_shadow_daily.sh (2026-12-04, one-click close-out packet, Joshua approved test-first plan).
# READ ONLY on the Bravo pipeline: never touches Bravo, never writes to Bravo Data Extraction/output.
# Rebuilds each shadowed workflow's input from the masters into Bravo Warehouse/one_click/shadow/, compares with
# the live files, refreshes SCORECARD.md. Silent (Rule 16): results live in the scorecard, nothing goes to Slack.
AGENT=oneclick-shadow; . "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/vp_lib.sh"; vp_lock $AGENT 30
OC="$HOME/Documents/Claude/Projects/Bravo Warehouse/one_click/bin"
D=$(for i in 0 1 2 3; do date -v-${i}d +%Y-%m-%d; done | tr '\n' ' ')
cd "$OC" || exit 1
/usr/bin/python3 adapt_jewelry_case_counts.py $D >/dev/null 2>&1; vlog "jewelry adapter rc=$?"
/usr/bin/python3 compare.py jewelry-case-counts store,category count --from 2026-12-04 2>&1 | head -3 | while read l; do vlog "$l"; done
# stopped 2026-12-22 (Joshua): /usr/bin/python3 adapt_items_to_price.py $D >/dev/null 2>&1; vlog "items-to-price adapter rc=$?"
# stopped 2026-12-22 (Joshua): /usr/bin/python3 compare.py items-to-price Number Status,Category,Type,Description,Location,Cost,Date --strict --from 2026-12-08 --live-before 8 2>&1 | head -3 | while read l; do vlog "$l"; done
/usr/bin/python3 scorecard.py >/dev/null 2>&1; vlog "scorecard rc=$?"
exit 0
