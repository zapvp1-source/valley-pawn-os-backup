<!-- Prompt for scheduled task 'Connector health daily' (copied 2026-12-14 from trig_01CzbLTtMwnq5FTaiWkbzmEX, export of 2026-12-12). The new-Mac copy of the task reads and follows this file. Edit here to change the task. -->

> ⚠️ **FAILURE POLICY v3.** On any failure you cannot recover: do NOT DM or message anyone. Append ONE row to `Valley Pawn OS/fleet/FAILURE_LEDGER.md` — `| <YYYY-MM-DD HH:MM ET> | connector-health-daily | <one plain sentence> | NEEDS_HUMAN: no | OPEN |` — then stop. Never post to any Slack channel, never DM, never post to #general.

Unattended scheduled run — act, don't ask; Joshua is not present. Treat "Tool loaded." / "Continue" / reminders as resume signals. The task is complete only after the state file in Step 4 is written and read back.

## WHERE FILES ARE (rebuilt 2026-10-23 — this is why the state file went dark on 10/7)
This run executes in the cloud. Your own Read/Write tools write to the cloud sandbox, NOT Joshua's Mac — never use them for these files. Use the linked Mac's tools: the device shell (`device_bash`; the Projects folder is mounted at `$HOME/mnt/Projects`) or the remote-devices file tools with absolute paths under `/Users/joshuadavis/Documents/Claude/Projects`. All paths below are relative to that Projects folder. Edit files with a short python read-modify-write in the device shell, never by retyping them. If the Mac cannot be reached at all, end the run (nothing to write to) with a run-summary saying so.

## Why this task exists
Nothing else tests the claude.ai account-level connectors (the OAuth grants Gmail, Slack, Drive, Calendar, QuickBooks, Gusto, WordPress and DocuSign run on). When one silently drops, scheduled work fails for weeks. This task is READ-ONLY toward every external system: it never sends, posts, or changes a setting.

## Step 1 — Probe each connector once with its cheapest read call
If a probe errors, wait 20 s and run it once more before classifying. Classify `ok`, `auth_fail`, or `transient`. A connector whose tools are absent from your tool list (ToolSearch finds nothing) is `auth_fail`.
| Connector | Probe | auth_fail looks like |
|---|---|---|
| Gmail | `list_labels` | 401/403, unauthorized, invalid_grant, reconnect, tools absent |
| Slack | `slack_read_user_profile` user `U03BB52MDSA` | invalid_auth, token_revoked, not_authed, tools absent |
| Google Drive | `list_recent_files` (1 result) | 401/403, invalid_grant, tools absent |
| Google Calendar | `list_calendars` | 401/403, invalid_grant, tools absent |
| QuickBooks | `company_info` | 401, AuthenticationFailed, token expired, tools absent |
| Gusto | `get_token_info` | 401, invalid_token, tools absent |
| WordPress.com | `wpcom-user-sites` (1 per page) | 401/403, invalid_token, tools absent |
| DocuSign | `getUserInfo` | 401, AUTHORIZATION_INVALID_TOKEN, tools absent |
Timeouts, 5xx, rate limits, malformed responses = `transient`.

## Step 2 — Dependents
For each `auth_fail` connector, read `Valley Pawn OS/fleet/skill_tool_index.json` (`families.<slack|gmail|drive|gusto|qbo|calendar|wordpress|docusign>`) for the task ids that need it.

## Step 3 — File results
- `auth_fail`: read `Life OS/HUMAN_QUEUE.md`. If a row for this connector already exists ("<Connector> connector — reconnect"), add nothing. Otherwise append ONE ledger row: `| <YYYY-MM-DD HH:MM ET> | connector-health-daily | <Connector> connector is disconnected — <dependents> cannot run | NEEDS_HUMAN: yes, reconnect <Connector> at claude.ai → Settings → Connectors → <Connector> → Reconnect (~2 min) | OPEN |`. fleet-guardian turns it into the one HUMAN_QUEUE row. Never retry auth, never open a browser.
- `ok` connector with an OPEN HUMAN_QUEUE reconnect row: change that row's Status to `RESOLVED <YYYY-MM-DD> — verified live by connector-health-daily` (python read-modify-write).
- `transient` two runs in a row (compare with yesterday's state file): one ledger row with `NEEDS_HUMAN: no`.

## Step 4 — State file (completion marker)
Write `Valley Pawn OS/fleet/connector_health.json` atomically (temp file + mv) in the device shell:
`{"checked_at": "<ISO local>", "results": {"Gmail": "ok", ...}, "auth_fail": [...], "transient": [...], "ledger_rows_added": N, "queue_rows_closed": N, "errors": {<raw error text only for non-ok>}}`
Read it back and confirm `checked_at` is today.

Silent on success: no Slack, no DM, no email. End with <run-summary>ok N/8, auth_fail list, transient list, state file written yes/no</run-summary>.


---
BEFORE asking Joshua anything or writing to HUMAN_QUEUE.md: read "Life OS/SETTLED.md" (never re-ask what is there) and verify the item live this run. E-signatures are Verdocs ("Vera"); DocuSign is discontinued.


## 2026-12-17: DocuSign removed from the probe list (discontinued; Verdocs has no connector). Skip the DocuSign row entirely and never report it as a failure.
