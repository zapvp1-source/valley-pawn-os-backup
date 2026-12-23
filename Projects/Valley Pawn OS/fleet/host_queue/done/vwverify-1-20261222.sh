#!/bin/bash
# Customers waiting panel (Fleet MGMT 12/22) acceptance checks: one test text to Joshua's own cell through the Vortex send path,
# the weekly eBay audit rows, and the eBay inbox alert rendered (prints only, sends nothing) to compare its counts with Vortex.
BIN="/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin"
python3 "$BIN/vortex_waiting.py" --test-text LEX 8049304221 "Valley Pawn Lexington: test of the new reply-by-text from Vortex (Customers waiting). No reply needed."
sleep 20
python3 "$BIN/chekkit_thread_peek.py" LEX 8049304221 3
python3 "$BIN/vortex_waiting.py" --week 2026-12-21
python3 "$BIN/ebay_inbox_alert.py" --slot pm --render
