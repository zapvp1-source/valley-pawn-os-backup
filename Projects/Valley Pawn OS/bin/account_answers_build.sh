#!/bin/bash
# launchd wrapper - com.valleypawn.account-answers-build (FLEET_INTAKE 2026-12-18 11:20, built 2026-12-19).
# Every 5 min (12/21; was hourly): rebuild Communcations/account_answers/accounts.sqlite from the newest complete nightly Bravo files,
# run the safety tests on the NEW copy, swap it in only if they pass. Read-only on Bravo output; sends nothing.
D="$HOME/Documents/Claude/Projects/Communcations/account_answers"
LOG="$HOME/Library/Logs/valleypawn/account-answers-build.log"; mkdir -p "$(dirname "$LOG")"
NEW="$D/accounts.sqlite.new"; rm -f "$NEW" "$NEW-journal"
# 12/21: runs every 5 min; rebuild only when the inputs changed (new nightly files, contact/birthday lists, config)
/usr/bin/python3 -c "
import sys, sqlite3; sys.path.insert(0, '$D'); import build_accounts as b
try: cur = sqlite3.connect('file:$D/accounts.sqlite?mode=ro', uri=True).execute(\"select v from meta where k='signature'\").fetchone()[0]
except Exception: cur = ''
sys.exit(0 if cur != b.signature(b.OUT_DIR) else 3)" || exit 0
{
  echo "=== $(date '+%F %T')"
  /usr/bin/python3 -c "import sys; sys.path.insert(0, '$D'); import build_accounts as b; print(b.build(db='$NEW'))" || { echo "BUILD FAILED - kept previous table"; exit 0; }
  if ACCOUNTS_DB="$NEW" /usr/bin/python3 "$D/test_answer.py"; then mv -f "$NEW" "$D/accounts.sqlite"; echo "SWAPPED IN"
  else echo "TESTS FAILED - kept previous table"; rm -f "$NEW"; fi
} >> "$LOG" 2>&1
exit 0
