#!/bin/bash
BIN="$HOME/Documents/Claude/Projects/Valley Pawn OS/bin"
python3 "$BIN/qbo_read.py" gl "Misc Expense" 2026-01-01 2026-12-07 audit1207_misc_gl
python3 "$BIN/qbo_read.py" query "select Id, Name, FullyQualifiedName, AccountType, CurrentBalance from Account where Active = true MAXRESULTS 1000" audit1207_accounts
python3 "$BIN/qbo_read.py" report ProfitAndLoss 2026-01-01 2026-12-06 audit1207_pl_class summarize_column_by=Classes
python3 "$BIN/qbo_read.py" report BalanceSheet 2026-01-01 2026-12-06 audit1207_bs
python3 "$BIN/qbo_read.py" query "select Id, TxnDate, DocNumber, TotalAmt, PrivateNote from JournalEntry where TxnDate >= '2026-01-01' MAXRESULTS 1000" audit1207_jes
python3 "$BIN/qbo_read.py" query "select Id, TxnDate, DocNumber, TotalAmt, PrivateNote from JournalEntry where TxnDate >= '2026-01-01' STARTPOSITION 1001 MAXRESULTS 1000" audit1207_jes2
