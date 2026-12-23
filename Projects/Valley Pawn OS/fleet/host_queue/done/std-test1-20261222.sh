python3 "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/call_week_grade.py" --since 2026-12-14 --until 2026-12-20 --check
echo ===== morning 12-14
python3 "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/chekkit_unanswered.py" morning --render --day 2026-12-14
echo ===== morning 12-15
python3 "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/chekkit_unanswered.py" morning --render --day 2026-12-15
echo ===== eod 12-17
python3 "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/chekkit_unanswered.py" eod --render --day 2026-12-17
echo ===== zoom alert
python3 "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/zoom_missed_alert.py" alert --render
echo ===== missed call report
python3 "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/missed_call_report.py" --render
