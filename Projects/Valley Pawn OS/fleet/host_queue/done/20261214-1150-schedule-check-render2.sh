#!/bin/bash
OS_BIN="/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin"
/usr/bin/python3 "$OS_BIN/schedule_check.py" --render --week=2026-12-14
/usr/bin/python3 "$OS_BIN/schedule_check.py" --report --no-send --week=2026-12-14
