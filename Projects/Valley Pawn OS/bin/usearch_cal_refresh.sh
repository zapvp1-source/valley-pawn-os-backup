#!/bin/bash
# Calendar-only Unified Search refresh — every 30 min (2026-12-07, Joshua: "make sure the calendars are
# a part of the unified search"). Apple Calendar is his calendar of record; calindex.py reads the Calendar
# store read-only and rebuilds the `calendar` table in one transaction (shrink-guarded). Takes ~1 second.
# Shares the full chain's lock so it never overlaps the nightly rebuild or the texts refresh.
AGENT=usearch-cal; . "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/vp_lib.sh"
U="$HOME/Documents/Claude/Projects/Unified Search"
LOCK="$U/.refresh.lockdir"
cd "$U" || exit 1
mkdir "$LOCK" 2>/dev/null || { vlog "another refresh running — skip"; exit 0; }
trap 'rm -rf "$LOCK"' EXIT
/usr/bin/nice -n 10 /usr/bin/python3 calindex.py >> "$VLOG/usearch-cal.out.log" 2>&1
rc=$?
# 2026-12-07 (same day): Contacts + phone call log ride the same 30-minute cycle (peopleindex.py).
# Logged separately; a failure here never blocks or fails the calendar step.
/usr/bin/nice -n 10 /usr/bin/python3 peopleindex.py >> "$VLOG/usearch-people.out.log" 2>&1
prc=$?
PSTAMP="$VLOG/.usearch-people.ok"
if [ $prc -eq 0 ]; then touch "$PSTAMP"; vlog "peopleindex ok"
else
  vlog "peopleindex rc=$prc"
  if [ ! -f "$PSTAMP" ] || [ -n "$(find "$PSTAMP" -mmin +360)" ]; then
    ledger "usearch-people" "Contacts/call-log index has not refreshed in 6h+ (peopleindex.py rc=$prc; see usearch-people.out.log)" "no"
    touch "$PSTAMP"
  fi
fi
# 2026-12-07: mail that arrived since the nightly rebuild (mailrecent.py, insert-only). Never fails the run.
/usr/bin/nice -n 10 /usr/bin/python3 mailrecent.py >> "$VLOG/usearch-mailrecent.out.log" 2>&1
mrc=$?
MSTAMP="$VLOG/.usearch-mailrecent.ok"
if [ $mrc -eq 0 ]; then touch "$MSTAMP"; vlog "mailrecent ok"
else
  vlog "mailrecent rc=$mrc"
  if [ ! -f "$MSTAMP" ] || [ -n "$(find "$MSTAMP" -mmin +360)" ]; then
    ledger "usearch-mailrecent" "Same-day mail has not been added to the index in 6h+ (mailrecent.py rc=$mrc; see usearch-mailrecent.out.log)" "no"
    touch "$MSTAMP"
  fi
fi
# 2026-12-07: Guesty reservations + per-property vendor list (propindex.py). Never fails the run.
/usr/bin/nice -n 10 /usr/bin/python3 propindex.py >> "$U/propindex.log" 2>&1; vlog "propindex rc=$?"
STAMP="$VLOG/.usearch-cal.ok"
if [ $rc -eq 0 ]; then touch "$STAMP"; vlog "calindex ok"
else
  vlog "calindex FAILED rc=$rc"
  # one ledger row only if the calendar has been stale > 6h (no per-run noise)
  if [ ! -f "$STAMP" ] || [ -n "$(find "$STAMP" -mmin +360)" ]; then
    ledger "usearch-cal" "Calendar index has not refreshed in 6h+ (calindex.py rc=$rc; see usearch-cal.out.log)" "no"
    touch "$STAMP"
  fi
fi
exit 0
