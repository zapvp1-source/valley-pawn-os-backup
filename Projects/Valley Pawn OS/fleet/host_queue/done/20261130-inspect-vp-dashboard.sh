#!/bin/bash
# read-only look at the dashboard app + its log
python3 "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/inspect_path.py" "/Users/joshuadavis/Applications/Valley Pawn Dashboard.app/Contents" "/Users/joshuadavis/Applications/Valley Pawn Dashboard.app/Contents/MacOS" "/Users/joshuadavis/Applications/Valley Pawn Dashboard.app/Contents/Resources" "/Users/joshuadavis/.vp-studio/vp-dashboard" "/Users/joshuadavis/.vp-studio/vp-dashboard-chrome" "/Users/joshuadavis/Library/Logs/valleypawn/vp-dashboard.log" --lines 30
