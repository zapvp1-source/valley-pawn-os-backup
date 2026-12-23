#!/bin/bash
# Customers waiting panel build (Fleet MGMT 12/22): full DRY build. Reads only; pushes nothing, sends nothing.
BIN="/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin"
python3 "$BIN/vortex_waiting.py" --build --force --dry
