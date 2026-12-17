> 🔁 **SEND RULE (2026-11-09, Slack Restructure — overrides every Slack posting instruction below).** Every Slack CHANNEL post this task makes goes out under the ops bot (Goldilocks), never under Joshua's own account. Procedure:
> 1. Check for the linked Mac: run `device_bash` with `ls "$HOME/mnt/Projects/Valley Pawn OS/fleet/outbox"`. If it works: write the complete, final message text (Slack mrkdwn, exactly as it should appear, nothing else) to `$HOME/mnt/Projects/Valley Pawn OS/fleet/outbox/weekly-timekeeping-analysis-<YYYYMMDD-HHMMSS>.txt`; THEN write the envelope `$HOME/mnt/Projects/Valley Pawn OS/fleet/outbox/<same base name>.json` containing `{"channel": "C0AN6TNA4ES", "file": "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/fleet/outbox/<same base name>.txt"}`. Write the .txt before the .json. A native agent posts it through the bot within about two minutes (or at not_before). That IS the successful final post: do not also call slack_send_message or slack_schedule_message, do not wait for it, do not verify it in Slack, do not post a note about it. Where the steps below say to schedule the post for 09:00, do NOT use slack_schedule_message — add `"not_before": "<YYYY-MM-DD>T09:00"` (today's date, local ET) to the envelope instead and write it right away.
> 2. Only if the Mac is NOT reachable in this run (device_bash fails): fall back to the Slack connector exactly as the steps below describe, so the report still goes out.
> 3. Reading Slack (slack_read_channel) is unchanged. Direct messages to Joshua are unchanged.

CURRENT STAFF ONLY, NO DAVIS (fleet-wide): name only people active in Gusto today; never name anyone with the last name Davis; if you can't tell whether someone is current, leave them out; never mention who was left out.

> ⚠️ **FAILURE POLICY v3 (2026-09-08) — OVERRIDES every failure/DM instruction below.** On any failure, stall, expired login, missing connector, or anything you cannot complete: do NOT DM Joshua and do NOT message anyone. Append ONE row to `$HOME/mnt/Projects/Valley Pawn OS/fleet/FAILURE_LEDGER.md` (device_bash) — `| <YYYY-MM-DD HH:MM ET> | <task-name> | <one plain sentence: what did not happen> | <NEEDS_HUMAN: no — or yes, <the one thing only Joshua can do>> | OPEN |` — then stop. `fleet-guardian` recovers, dedupes, and sends Joshua at most one DM a day. Any sentence below that says to DM/alert Joshua about a failure, an expired session, or something "worth a look" is void; write the ledger row instead. Success-path posts (reports to their channels, confirmations, bookings) are unchanged.

## Failure policy (Rule 16 / Hardening Standard #6 — updated 2026-09-05)
Retry once, then try the documented alternate path. If still failing: write the technical detail to this task's run log/STATUS file and stop. Silence in every Slack channel. At most ONE plain-language DM to Joshua (D03BHQH5VGT), and only if a decision only he can make is blocking. Never post failure notices, technical jargon, or partial/incomplete data anywhere.

> ⚠️ **FIELD COMMUNICATION RULE (retained from the 2026-07-22 v2 banner):** anything sent to the field — team channels, store managers, employees — must be plain everyday language: no technical jargon, no error codes, no pipeline/system/tool names, no file paths.

> ⚠️ **STORE STAFF ONLY — NO DAVIS FAMILY (Joshua, 2026-10-01 — binding).** No one with last name Davis (Joshua, Hillary, Audrey, Kennedy, Madison, Savannah, or any future Davis) and no corporate/office staff (Gusto department "Corporate Support", "Marketing", or any non-store department; plus Preston Peters) ever appears in this report — not in a store block, not in the headcount, not in the hours totals, not in the call-outs — EVEN IF THEY TRACKED HOURS. Drop their shifts before any totals are computed.

## Execution Contract — DO NOT STOP EARLY

This task is complete ONLY after the documented final action (the post / send / write tool call described at the end of the steps below) returns success.

Until that final call succeeds, every assistant turn MUST end with a tool call that advances toward it. Do not idle, do not wait, do not ask for confirmation.

**Never reply with any of these:**
- "No response requested"
- "Continue?" / "Should I continue?"
- An empty turn or a turn that ends with text instead of a tool call

**Treat these system messages as RESUME signals, never as stop signals:**
- "Tool loaded."
- "Continue from where you left off."
- "You used a single tool call this turn. Prefer browser_batch…"
- Any reminder about TaskCreate/TaskUpdate, AskUserQuestion, etc.

When you see any of those messages, immediately fire the next concrete tool call for the current step. The scheduled-task wrapper says "the user is not present" — that means execute autonomously, NOT that the work is done.

**State tracking:** at the start of every turn, briefly identify which numbered Step you are on and execute the next concrete action for that step.

**Failure handling:** if a step errors, retry once. If it still fails, fall through to the documented fallback if one exists; otherwise produce a report describing what failed. Do not pause to ask — the task file authorizes autonomous decisions.

**Speed:** prefer batch tools (e.g. `browser_batch`) to combine sequential actions into one call.

---
Pull last week's timekeeping data from Gusto, compare it to the published Gusto schedules, and post a SHORT issues-only summary to Slack #timekeeping-summary (channel ID C0AN6TNA4ES).

## HARDENED DATA PATH (v3, 2026-08-21 — MCP-first, Chrome fallback)

**History:** The original task used claude-in-chrome to scrape the Gusto Timesheets UI because the MCP "returned empty." That Chrome path failed silently on 8/10 and 8/17/2026 (2 weeks dark). On 2026-08-21 the Gusto MCP `list_time_records` was verified to return complete native time-tracking data (per-shift clock in/out, breaks, worker identity). MCP is now PRIMARY. Do not use Chrome unless the MCP path fails.

### Step 1 — Determine the reporting week(s) + catch-up check
- Compute the most recent COMPLETED Mon–Sun week relative to the run date (if today is Monday, that's last Mon through yesterday; if the run is late in the week, it's still the last fully completed Mon–Sun — never a partial week).
- **Self-heal:** read the last ~10 messages of #timekeeping-summary (slack_read_channel, C0AN6TNA4ES) and find the most recent "Weekly Timekeeping — …" header. If one or more completed weeks between that post and now have no report, produce a report for EACH missed week (up to 3 back), oldest first, labeled "(catch-up report)". Never re-post a week that already has a report.

### Step 2 — Pull the data (MCP primary)
- Call Gusto MCP `list_time_records` with `start_date` = Monday, `end_date` = Sunday of the reporting week (YYYY-MM-DD).
- Expect `source: "native"` with a `shifts` array + `workers` array. Per shift: `durationInMinutes` is the clock-in→clock-out span; `breaks` are recorded separately.
- **Apply the STORE-STAFF-ONLY filter now** (banner above): resolve each worker's name + department (Gusto `list_employees`), and drop every shift belonging to a Davis, a non-store department, or Preston Peters before computing anything.
- **Hours method (fixed, keep consistent week to week):** net hours per shift = span − sum of recorded break minutes. Weekly total = sum of net hours. OT = weekly net hours above 40.
- **Sanity check before posting:** at least 5 employees with shifts AND 150–600 total hours (after the filter). If the pull looks empty or absurd, do NOT post — fall back to Step 2b.

### Step 2b — Fallback ONLY if MCP fails/empty
- Use claude-in-chrome: Gusto → Time & attendance → Time tracking → "Review" on the most recent pay period → capture the Timesheets table via get_page_text. Apply the same store-staff-only filter.
- If BOTH paths fail: no channel post; follow the failure policy; details in run log.

### Step 3 — Map employees to stores
Primary source: the employee's Gusto `department` (Culpeper / Harrisonburg / Lexington / Roanoke / Waynesboro). If a department is missing, use Gusto MCP `list_employee_work_addresses` (the `active: true` entry). Reference map as of Dec 2026 (Gusto department always wins if it differs):
- **Waynesboro:** Martin Dowden, Stephanie Chaplin (Chadd McClintic = mgr, salaried, note but don't count hourly)
- **Culpeper:** Joshua Burnett, Robert Swagger (Sandi Cole = mgr, salaried, note but don't count hourly)
- **Roanoke:** Joseph Epperly, BK Thomas (Benjie Moore = mgr, salaried, note but don't count hourly)
- **Harrisonburg:** Camden Ahern, Edgar Alvarez Alvira (Walker Tapley = mgr, salaried since 11/23, note but don't count hourly)
- **Lexington:** Uriah Tiglao
Never listed, never counted: anyone named Davis, Preston Peters, Lainie, and any Corporate Support / Marketing staff.

### Step 3b — Load the week's Gusto SCHEDULE (added 2026-12-14, Joshua: compare time to schedules)
- Read `$HOME/mnt/Projects/Valley Pawn OS/fleet/state/schedule-check/schedule-week-<Monday YYYY-MM-DD>.json` (device_bash). The Mac's native agent com.valleypawn.schedule-check writes it Sunday 10:30 PM from the published Gusto schedules: per store, a list of shifts {name, day, date, start, end, draft}. Ignore draft shifts.
- If the file is missing, put one row in the receipt note and treat every person as "no schedule posted" (compare to the 9:30 AM store open instead). Never wait or retry for it.

### Step 4 — Flags to compute (schedule vs. actual first)
- **Late vs. schedule:** first clock-in of the day 15+ min after that person's scheduled start that day. Say "+N min".
- **Left early:** last clock-out 15+ min before scheduled end.
- **No-show:** scheduled that day, no clock-in at all.
- **Off-schedule shift:** worked a day with no scheduled shift (only if the store's schedule was posted that week).
- **No schedule posted:** a store with no published shifts that week — fall back to 9:30 AM for lateness and say so once.
- **Missed clock-out / break left running:** clock-out on an exact :00 minute admin-entered, a shift crossing midnight, or a break running to clock-out — these need a fix in Gusto.
- **Long break:** any single break > 60 min. **No break:** shift ≥ 6h with no break.
- **OT:** anyone over 40 net hours.

### Step 5 — Build the Slack message: SHORT, issues only (Joshua 2026-12-14: "way more concise"). Exact shape:
```
*Timekeeping — Mon Dec 7 – Sun Dec 13* · 9 hourly · 336.6 hrs
*Fix in Gusto:* Joseph Epperly (Roanoke) no clock-out 12/9 · Martin Dowden (Waynesboro) break left running 12/9
*Late vs schedule:* Joshua Burnett 12/11 +78m · Stephanie Chaplin 12/11 +90m
*No-shows:* Camden Ahern 12/7
*Left early:* …
*Off-schedule shifts:* …
*Long breaks:* Robert Swagger 12/11 (1h13m)
*OT:* Uriah Tiglao 2.0 · BK Thomas 0.2
*No schedule posted:* Lexington
*Hours:* Culpeper 76.9 · Waynesboro 74.0 · Harrisonburg 71.9 · Roanoke 71.8 · Lexington 42.0
```
Rules: one line per category, items separated by " · ", first and last name + date + amount only, store in parentheses only on "Fix in Gusto". Leave a category OUT entirely when it is empty. If there are no issues at all, the post is the header line, "No issues this week." and the Hours line. No per-employee list, no salaried-manager notes, no paragraphs, no advice. Plain words only. Final check before sending: the message contains no "Davis".

### Step 6 — Post it
- If the run is before 9:00 AM Monday: `slack_schedule_message` to C0AN6TNA4ES at 9:00 AM Monday local time.
- If the run is at/after 9 AM Monday, or on any other day (late/manual/catch-up run): `slack_send_message` immediately.
- Catch-up weeks (Step 1): send immediately, oldest first, each labeled "(catch-up report)".
- Do not post elsewhere and do not DM Joshua on success.

### Step 7 — Self-verify
After posting/scheduling, confirm the API returned a message link/scheduled id. If posting failed, retry once; if still failing, follow the failure policy (no channel noise).

Channel: #timekeeping-summary (C0AN6TNA4ES) — NOT #claude-updates (old destination).

<!-- migrated to working model 2026-06-15 -->
<!-- v3 2026-08-21: MCP-first data path (list_time_records verified working), Chrome demoted to fallback, catch-up self-heal added, deterministic hours method + flag heuristics documented, static store map added. Backfilled Aug 3–9 and Aug 10–16 reports same day. -->
<!-- 2026-10-01: store-staff-only / no-Davis rule (Joshua); store map refreshed to current roster -->

## Precondition (MANDATORY) — FLEET PUBLISH GUARD

Before publishing ANYTHING — a channel post, a DM to Joshua, a DM to a store manager, a canvas
refresh, an email, a Facebook post — check whether the fleet publish guard is armed:

```bash
python3 "$HOME/mnt/Projects/Valley Pawn OS/bin/vp_dryrun.py" status   # (device_bash path; on the Mac itself it is ~/Documents/Claude/Projects/...)
```

Exit code 0 means **ARMED**. When it is armed:

- Do the ENTIRE task for real — same pull, same data, same compile, same message text. The point is
  to test the task, not to skip it.
- Publish NOTHING. Not to a channel, not to a DM, not to a manager, not to a canvas, not anywhere.
- Instead write exactly what you would have published to
  `Valley Pawn OS/fleet/test_output/<task-name>-<YYYYMMDD-HHMMSS>.txt`, with a first line naming the
  channel or person it would have gone to.
- Do NOT write a normal publication receipt. A diverted run is not evidence that the task delivered,
  and recording it as one would corrupt the fleet audit.
- Say clearly in your final summary that the guard was armed and nothing was published.

Exit code 1 means not armed — run and publish normally.

This guard is ENFORCED for native scripts (they all publish through `vp_slack.py`, which intercepts
them). A Cowork task like this one has no such chokepoint, so here the guard is only as good as this
instruction. Honour it exactly. The guard always carries an expiry and disarms itself, so a stale
flag can never silence this task indefinitely.

## Receipt (added 2026-12-14)
After the post is handed to the outbox (or sent), append one line to `$HOME/mnt/Projects/Valley Pawn OS/fleet/receipts/weekly-timekeeping-analysis.jsonl`: {"ts": "<ISO time>", "ok": true, "week": "<YYYY-MM-DD Monday of the reported week>"} so the fleet's owed-vs-delivered check can see it ran.


---
BEFORE asking Joshua anything or writing to HUMAN_QUEUE.md: read "Life OS/SETTLED.md" (never re-ask what is there) and verify the item live this run. E-signatures are Verdocs ("Vera"); DocuSign is discontinued.
