#!/bin/bash
python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/inspect_path.py" "$HOME/Library/Logs/valleypawn/weekly-phone-text-review.log" --lines 60
python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/inspect_path.py" "$HOME/Library/Logs/valleypawn/preston-phone-week.log" --lines 15
python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/inspect_path.py" "$HOME/Library/Logs/valleypawn/weekly-call-email.log" --lines 15
bash "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/host_diag.sh" agents
