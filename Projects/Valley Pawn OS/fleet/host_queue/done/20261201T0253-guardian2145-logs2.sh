#!/bin/bash
python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/tail_log.py" "$HOME/Library/Logs/valleypawn/chekkit-unanswered-eod-followup.log" 30
echo "---LS SOCIAL---"
python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/inspect_path.py" "$HOME/Library/Logs/valleypawn" --lines 1
