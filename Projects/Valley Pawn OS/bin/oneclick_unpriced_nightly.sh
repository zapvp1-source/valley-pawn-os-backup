#!/bin/bash
# oneclick_unpriced_nightly.sh (2026-12-07, one-click close-out packet, shadow test only).
# 3:10 AM: ONE queued Bravo pull, all 5 stores, of the saved report "Claude OneClick Unpriced" (cell oneclick-unpriced)
# through bravo_pull.sh (trigger queue, health gate, no direct screen driving). Output is compared each morning with the
# 6:50 items-to-price pull by oneclick_shadow_daily.sh. Feeds no live workflow. Silent (Rule 16).
# Pause: create fleet/state/oneclick_unpriced.PAUSED
AGENT=oneclick-unpriced; . "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/vp_lib.sh"; vp_lock $AGENT 40
[ -f "$HOME/Documents/Claude/Projects/Valley Pawn OS/fleet/state/oneclick_unpriced.PAUSED" ] && { vlog "paused"; exit 0; }
D=$(date +%F)
bash "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/bravo_pull.sh" oneclick-unpriced "$D" CUL,HAR,LEX,ROA,WAY "oneclick-unpriced-$D" >/dev/null 2>&1
# 2026-12-17: one retry for stores whose file did not land (4 of 5 nights 12/13-12/17 lost 1-2 stores to Bravo screen errors)
MISS=""; for S in CUL HAR LEX ROA WAY; do [ -s "$BRAVO/output/${D}_${S}_oneclick-unpriced.tsv" ] || MISS="$MISS,$S"; done; MISS="${MISS#,}"
if [ -n "$MISS" ]; then vlog "retry for: $MISS"; bash "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/bravo_pull.sh" oneclick-unpriced "$D" "$MISS" "oneclick-unpriced-$D-retry" >/dev/null 2>&1; fi
vlog "pull rc=$? files=$(ls "$BRAVO/output/${D}_"*_oneclick-unpriced.tsv 2>/dev/null | wc -l | tr -d ' ')"
exit 0
