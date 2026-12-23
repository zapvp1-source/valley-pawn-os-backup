#!/bin/bash
# Customers waiting panel (Fleet MGMT 12/22): first real build. Pushes the list to Vortex. Offer replies are live at Lexington only.
BIN="/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin"
python3 "$BIN/vortex_waiting.py" --build --force
