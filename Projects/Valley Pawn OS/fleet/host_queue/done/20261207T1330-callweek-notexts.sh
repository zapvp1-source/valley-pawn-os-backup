#!/bin/bash
python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/call_week_grade.py" --since 2026-11-30 --until 2026-12-06 --no-pull --no-texts
bash "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/preston_phone_week.sh"
bash "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/call_week_email.sh"
