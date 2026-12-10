#!/bin/bash
# fleet intake 12/9: read-only look at the eBay monthly markdown agent (plist + its script) and the Fleet Guardian local task
/usr/bin/python3 "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/inspect_path.py" /Users/joshuadavis/Library/LaunchAgents/com.valleypawn.ebay-markdown-monthly.plist --lines 60
/usr/bin/python3 "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/inspect_path.py" /Users/joshuadavis/Documents/Claude/Scheduled --lines 5
