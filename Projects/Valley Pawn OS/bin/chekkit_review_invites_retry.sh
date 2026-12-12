#!/bin/bash
# chekkit_review_invites_retry.sh — self-healing catch-up for the Tuesday review-invite send (additive, 2026-12-07).
# WHY: Tue 12/1 16:40 the weekly send found Bravo down ("could not reach a logged-in dashboard") and gave up;
# nothing retried, so the 11/24-11/30 customers were never invited (same thing happened 11/10 for 11/03-11/09).
# WHAT: every day (agent com.valleypawn.chekkit-review-invites-retry, Wed-Mon 16:40) look at the last 4 Tuesday
# windows (Tue..Mon). Any window missing from fleet/chekkit_review_invites_state.json sent_windows is re-run with
# the unchanged weekly script (Bravo pull + Chekkit API send + the usual #chekkit-updates / Brevo posts), oldest
# first. Chekkit's one-invite-per-customer-per-year rule makes a late send safe (already-invited = 409, counted).
# Stops at the first window that still has no Bravo data (ledger row written by the script) and tries again tomorrow.
# Same lock name as the Tuesday wrapper so the two never overlap. Nothing to do -> silent exit 0.
AGENT="chekkit-weekly-review-requests"; . "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/vp_lib.sh"
vp_lock "$AGENT" 150
STATE="$HOME/Documents/Claude/Projects/Valley Pawn OS/fleet/chekkit_review_invites_state.json"
WEEKS="${1:-4}"
# most recent Monday on or before yesterday (a window closes on Monday; Tuesday's run covers Tue..Mon)
Y=$(date -v-1d +%Y-%m-%d); DOW=$(date -j -f %Y-%m-%d "$Y" +%u)          # 1=Mon..7=Sun
MON=$(date -j -v-$((DOW-1))d -f %Y-%m-%d "$Y" +%Y-%m-%d)
RC=0; DONE=0
for ((w=WEEKS-1; w>=0; w--)); do
  TO=$(date -j -v-$((w*7))d -f %Y-%m-%d "$MON" +%Y-%m-%d)
  FROM=$(date -j -v-6d -f %Y-%m-%d "$TO" +%Y-%m-%d)
  KEY="$FROM..$TO"
  if [ -f "$STATE" ] && grep -q "\"$KEY\"" "$STATE"; then continue; fi
  vlog "retry: window $KEY not sent yet — running the weekly send for it"
  "$PY" "$BIN/chekkit_review_invites.py" --send --from "$FROM" --to "$TO" >> "$VLOG/$AGENT.log" 2>&1; RC=$?
  if [ $RC -ne 0 ]; then vlog "retry: $KEY still has no Bravo data (rc=$RC) — will try again tomorrow"; exit 0; fi
  DONE=$((DONE+1)); vlog "retry: $KEY sent"
done
if [ $DONE -gt 0 ]; then vlog "retry: caught up $DONE window(s)"; else vlog "retry: all of the last $WEEKS windows already sent - nothing owed"; fi  # heartbeat for the fleet board (2026-12-11)
exit 0
