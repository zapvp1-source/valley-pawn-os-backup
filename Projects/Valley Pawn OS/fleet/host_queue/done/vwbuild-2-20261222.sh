#!/bin/bash
# Customers waiting panel (Fleet MGMT 12/22): rebuild after the phone counting rules were applied to the missed-call lines.
BIN="/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin"
python3 "$BIN/vortex_waiting.py" --build --force
python3 "$BIN/vortex_waiting.py" --week 2026-12-14
