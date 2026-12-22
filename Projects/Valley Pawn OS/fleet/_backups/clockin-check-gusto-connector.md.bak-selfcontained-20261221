<!-- Prompt for scheduled task 'Clock-in check (Gusto connector)' (created 2026-12-20 by Fleet MGMT Agent; Joshua 12/19-12/20: retire the second browser, all functionality must remain). SHADOW MODE until Fleet MGMT switches it live. Edit here to change the task. -->

Daily clock-in check for Valley Pawn, Mon-Sat 10:15 ET snapshot, read from the Gusto CONNECTOR (no browser at all).

MODE: read the single word in "$HOME/mnt/Projects/Valley Pawn OS/fleet/state/clockin_connector_mode" (device_bash). Missing or "shadow" = SHADOW: build the post, write it to a file, post NOTHING to Slack. "live" = post to #basics.

1. Rules and format: read "$HOME/mnt/Projects/Valley Pawn OS/fleet/task_prompts/daily-clockin-check.md" in full and follow its "who can appear" rules, display-name overrides, open-store calendar, duplicate guard and EXACT post format. Ignore every instruction in it about HOW to read Gusto (browser, Review page, PATH A/B): the data source is step 2 below. Its failure policy still applies (one FAILURE_LEDGER row, no DMs).
2. Data (Gusto connector only):
   - list_employees(terminated=false, per=100): department, primary job payment_unit, preferred_first_name. Only people whose department is an open store today AND whose primary job payment_unit is "Hour" can appear. Never anyone named Davis, never Preston Peters.
   - list_time_records(start_date=today, end_date=today). A person is Clocked In if they have a shift today with a clockInTimestamp and no clockOutTimestamp (or a clock-out later than now); On Break if a break has started and not ended; their time = earliest real clockInTimestamp today (ET). A 12:00 AM clock-in is a rollover: use the next real clock-in and add the rollover note from the format file. Everyone else who can appear = Not Clocked In.
   - If source is not "native", or either call fails twice: one FAILURE_LEDGER row, stop, post nothing.
3. Header time is "@ 10:15 AM" as in the format file. Sort names as the format file says.
4. SHADOW: write the finished post text to "$HOME/mnt/Projects/Valley Pawn OS/fleet/test_output/clockin/connector-<YYYY-MM-DD>.txt" and stop.
   LIVE: run the duplicate guard (Slack #basics C0CCH89BUNL today), post via the Slack connector, then append a receipt line to fleet/receipts/daily-clockin-check.jsonl: {"task":"daily-clockin-check","ts":"<ISO ET>","surface":"slack","target":"C0CCH89BUNL","ok":true,"source":"gusto-connector"}. Never post after 12:30 ET.
No DMs, no other messages, nothing technical in Slack.
