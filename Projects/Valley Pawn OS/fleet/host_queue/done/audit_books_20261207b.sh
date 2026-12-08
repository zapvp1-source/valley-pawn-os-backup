#!/bin/bash
BIN="$HOME/Documents/Claude/Projects/Valley Pawn OS/bin"
python3 "$BIN/qbo_read.py" gl "WF Checking 2797" 2026-11-01 2026-12-07 audit1207_gl_2797
python3 "$BIN/qbo_read.py" gl "WF Checking 3563" 2026-11-01 2026-12-07 audit1207_gl_3563
python3 "$BIN/qbo_read.py" gl "WF Checking 6507" 2026-11-01 2026-12-07 audit1207_gl_6507
python3 "$BIN/qbo_read.py" gl "WF LOC 4116" 2026-11-01 2026-12-07 audit1207_gl_loc
python3 "$BIN/qbo_read.py" gl "Sales Tax Reserve Account (3861)" 2026-11-01 2026-12-07 audit1207_gl_str
python3 "$BIN/qbo_read.py" gl "Bravo POS Clearing" 2026-11-01 2026-12-07 audit1207_gl_clearing
python3 "$BIN/qbo_read.py" query "select Id, TxnDate, DocNumber, PrivateNote from JournalEntry where TxnDate >= '2026-01-01' MAXRESULTS 1000" audit1207_jes
python3 "$BIN/qbo_read.py" query "select Id, TxnDate, DocNumber, PrivateNote from JournalEntry where TxnDate >= '2026-01-01' STARTPOSITION 1001 MAXRESULTS 1000" audit1207_jes2
