#!/bin/bash
python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/inspect_path.py" "$HOME/Library/Logs/valleypawn/field-scorecard.log" "$HOME/Library/Logs/valleypawn/field-scorecard.err.log" "$HOME/Library/Logs/valleypawn/field-scorecard.out.log" --lines 40
echo "---SCRAP-YEAR-GUARD---"
python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/inspect_path.py" "$HOME/Library/Logs/valleypawn/scrap-year-guard.log" "$HOME/Library/Logs/valleypawn/scrap-year-guard.err.log" "$HOME/Library/Logs/valleypawn/scrap-year-guard.out.log" --lines 30
echo "---CHEKKIT-UNANSWERED-EOD-FOLLOWUP---"
python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/inspect_path.py" "$HOME/Library/Logs/valleypawn/chekkit-unanswered-eod-followup.log" "$HOME/Library/Logs/valleypawn/chekkit-unanswered-eod-followup.err.log" "$HOME/Library/Logs/valleypawn/chekkit-unanswered-eod-followup.out.log" --lines 30
echo "---SOCIAL-WEEKLY---"
python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/inspect_path.py" "$HOME/Library/Logs/valleypawn/social-weekly.log" "$HOME/Library/Logs/valleypawn/social-weekly.err.log" --lines 30
echo "---MONTHLY-ANALYTICS-PRESTAGE---"
python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/inspect_path.py" "$HOME/Library/Logs/valleypawn/monthly-analytics-prestage.log" "$HOME/Library/Logs/valleypawn/monthly-analytics-prestage.err.log" --lines 30
echo "---VP-CONTENT-BATCH-WEEKLY---"
python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/inspect_path.py" "$HOME/Library/Logs/valleypawn/vp-content-batch-weekly.log" "$HOME/Library/Logs/valleypawn/vp-content-batch-weekly.err.log" --lines 30
