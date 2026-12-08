#!/bin/bash
# 2026-12-07 Joshua approved ("go"): zero review invites this week. Tue 12/1 send found Bravo down (11/24-11/30 never sent); 11/03-11/09 missed the same way 11/10.
# 1) install the daily retry agent  2) run it once now: it re-runs the unchanged weekly send for every missing Tuesday window (oldest first), Bravo pull + Chekkit API, Chekkit skips anyone invited within a year.
BIN="/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin"
bash "$BIN/install_agent.sh" com.valleypawn.chekkit-review-invites-retry
bash "$BIN/chekkit_review_invites_retry.sh" 5
