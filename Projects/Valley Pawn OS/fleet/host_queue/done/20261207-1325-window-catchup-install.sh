#!/bin/bash
# 2026-12-07 Joshua approved the durable fix: fleet-wide outputs-owed-vs-delivered + safe re-runs. Install the daily agent and run it once now (live: writes WINDOW_SCORECARD.md, ledger rows for missed windows; the only registered re-run is review invites, already caught up today).
BIN="/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin"
bash "$BIN/install_agent.sh" com.valleypawn.window-catchup
bash "$BIN/window_catchup.sh"
