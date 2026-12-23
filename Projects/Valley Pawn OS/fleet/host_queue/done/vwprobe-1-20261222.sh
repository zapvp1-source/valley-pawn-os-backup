#!/bin/bash
# Customers waiting panel build (Fleet MGMT 12/22): read-only probes of the sources. No sends, no pushes.
BIN="/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin"
python3 "$BIN/vortex_waiting.py" --probe texts CUL
python3 "$BIN/vortex_waiting.py" --probe reviews CUL
python3 "$BIN/vortex_waiting.py" --probe returns ROA
python3 "$BIN/vortex_waiting.py" --probe ebay ROA
python3 "$BIN/vortex_waiting.py" --probe mail
