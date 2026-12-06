#!/bin/bash
# refresh the dashboard now, then a read-only look at where the app is
bash "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/install_agent.sh" com.valleypawn.vp-dashboard --restart-only
sleep 45
python3 "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/inspect_path.py" "/Applications/Valley Pawn Dashboard.app/Contents/Resources" "/Users/joshuadavis/Applications" "/Users/joshuadavis/.vp-studio/vp-dashboard" "/Users/joshuadavis/Library/Logs/valleypawn/vp-dashboard.log" --lines 60
