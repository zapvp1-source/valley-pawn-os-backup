#!/bin/bash
# Customers waiting panel (Fleet MGMT 12/22): one test email from the Lexington store inbox to Joshua through the Vortex send path, then a rebuild.
BIN="/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin"
python3 "$BIN/vortex_waiting.py" --test-email LEX jdavis@fcfpawn.com "Test: reply by email from Vortex" "This is a test of the new reply-by-email in Vortex (Customers waiting). It was sent from the Lexington store inbox. No reply needed."
python3 "$BIN/vortex_waiting.py" --build --force
