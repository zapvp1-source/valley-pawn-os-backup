<!-- Prompt for scheduled task 'Clock-in check (Gusto connector)' (created 2026-12-20 by Fleet MGMT Agent; Joshua 12/19-12/20: retire the second browser, all functionality must remain). Rewritten 2026-12-21 to be self-contained after the first shadow run finished without writing its result. SHADOW MODE until Fleet MGMT switches it live. Edit here to change the task. -->

Daily clock-in check for Valley Pawn, Mon-Sat, read from the Gusto CONNECTOR only (no browser, no website). This file is the COMPLETE instruction set. Do not read or follow any other clock-in instruction file.

STEP 1 (first tool call, before anything else) - mark the start. Run with device_bash exactly:
  cd "$HOME/mnt/Projects/Valley Pawn OS" && mkdir -p fleet/test_output/clockin && printf '{"ts":"%s","step":"start"}\n' "$(TZ=America/New_York date +%FT%T%z)" >> fleet/receipts/clockin-connector-runs.jsonl && cat fleet/state/clockin_connector_mode 2>/dev/null; TZ=America/New_York date '+%A %F %H:%M'
The word printed is the MODE ("live" = post to Slack; "shadow", empty or anything else = SHADOW: write a file, post nothing). The date line is today in Eastern time.

STEP 2 - data (Gusto connector; load the tools with ToolSearch if needed):
  a. list_employees(terminated=false, per=100).
  b. list_time_records(start_date=today, end_date=today).
  If source is not "native", or a call fails twice: go to FAILURE.

STEP 3 - who can appear. ALL must hold: department is Culpeper, Harrisonburg, Lexington, Roanoke or Waynesboro; the primary job's payment_unit is "Hour"; last name is not Davis; not Preston Peters. On WEDNESDAY Lexington is closed: drop Lexington staff. Never mention who was left out.

STEP 4 - status for each person who can appear (join shifts by employeeUuid):
  - Clocked In: a shift today with a clockInTimestamp and no clockOutTimestamp, and no open break.
  - On Break: a break started and not ended.
  - Not Clocked In: everyone else.
  Time = earliest clockInTimestamp today, Eastern, as h:mm AM/PM with the minutes cut, not rounded (09:29:47 -> 9:29 AM). A 12:00 AM clock-in is a rollover: use the next real clock-in and add " _(shift rolled over from previous night)_".
  Name = preferredName from the time records (for someone with no shift: preferred_first_name, else first_name, plus last_name). Show "George Moore" / "George B Moore" as "Benjie Moore" and "Bridgett Grayson" as "Bree Grayson". Sort each section by last name A-Z.

STEP 5 - build the post, exactly this shape (skip empty sections; N = count):
  🕙 *Valley Pawn — Daily Clock-In Check* | [Weekday, Month D, YYYY] @ 10:15 AM
  (blank line)
  🟢 *Clocked In (N)*
  • [Name] — clocked in at [time]
  (blank line)
  🟡 *On Break (N)*
  • [Name] — clocked in at [time]
  (blank line)
  🔴 *Not Clocked In (N)*
  • [Name]
  Wednesday: the header is "🕙 *Valley Pawn — Daily Clock-In Check (Culpeper, Harrisonburg, Roanoke & Waynesboro)* | [date] @ 10:15 AM" and the next line is "_Lexington is closed on Wednesdays._".
  If everyone is clocked in: the line after the header is "✅ All [N] employees are clocked in. Great start to the day!", then a blank line and the Clocked In section only.
  Plain everyday words only. No tool or system names, no notes about the automation.

STEP 6 - deliver.
  SHADOW: do NOT read or post to Slack. Write the post with device_bash, exactly this pattern (the text between the EOF lines is the post):
    cd "$HOME/mnt/Projects/Valley Pawn OS" && cat > "fleet/test_output/clockin/connector-$(TZ=America/New_York date +%F).txt" <<'EOF'
    ...post text...
    EOF
  Then confirm with: ls -la fleet/test_output/clockin/connector-*.txt | tail -1
  LIVE: read today's messages in #basics (C0CCH89BUNL) with the Slack connector. If a message from today already contains "Daily Clock-In Check", post nothing. If it is after 12:30 PM Eastern, post nothing. Otherwise post to #basics with the Slack connector, then append to fleet/receipts/daily-clockin-check.jsonl: {"task":"daily-clockin-check","ts":"<ISO ET>","surface":"slack","target":"C0CCH89BUNL","ok":true,"source":"gusto-connector"}

STEP 7 (last tool call, always) - mark the end with device_bash:
  cd "$HOME/mnt/Projects/Valley Pawn OS" && printf '{"ts":"%s","step":"done","mode":"<mode>","result":"<file written | posted | already posted | failed: short reason>"}\n' "$(TZ=America/New_York date +%FT%T%z)" >> fleet/receipts/clockin-connector-runs.jsonl
The run is NOT finished until STEP 6 and STEP 7 have both run. Do not end with a text summary before them.

FAILURE: post nothing, message no one. Append ONE row to fleet/FAILURE_LEDGER.md: | <YYYY-MM-DD HH:MM ET> | clockin-check-gusto-connector | <one plain sentence: what did not happen> | NEEDS_HUMAN: no | OPEN | - then run STEP 7 with result "failed: ...".
No DMs, no other messages, nothing technical in Slack.
