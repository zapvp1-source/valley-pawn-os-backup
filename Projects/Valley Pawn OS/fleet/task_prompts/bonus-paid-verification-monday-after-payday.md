<!-- Prompt for scheduled task 'Bonus — paid verification (Monday after payday)' (copied 2026-12-14 from trig_01V7GZeEsh6XcweUG2s6iFPV, export of 2026-12-12). The new-Mac copy of the task reads and follows this file. Edit here to change the task. -->

> ⚠️ **FAILURE POLICY v3 (2026-09-08) — OVERRIDES every failure/DM instruction below.** On any failure, stall, expired login, missing connector, or anything you cannot complete: do NOT DM Joshua and do NOT message anyone. Append ONE row to `/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/fleet/FAILURE_LEDGER.md` — `| <YYYY-MM-DD HH:MM ET> | <task-name> | <one plain sentence: what did not happen> | <NEEDS_HUMAN: no — or yes, <the one thing only Joshua can do>> | OPEN |` — then stop. `fleet-guardian` recovers, dedupes, and sends Joshua at most one DM a day. Any sentence below that says to DM/alert Joshua about a failure, an expired session, or something "worth a look" is void; write the ledger row instead. Success-path posts (reports to their channels, confirmations, bookings) are unchanged.

Valley Pawn bonus PAID verification — the safety net that catches a month whose bonus was computed but never actually paid. Autonomous, non-interactive, read-only.

FIRST: this runs every Monday but only does work on the Monday AFTER a bonus payday (payday = the first Friday after the 15th). Look at `/Users/joshuadavis/Documents/Claude/Projects/Bonus Program/out/*/close.json` (via mcp__Control_your_Mac__osascript) and find the close whose `payday` value is the Friday just gone. If there isn't one, do nothing at all — no DM, no file writes — and end the run.

HARD RULES
- Output ONLY to Joshua's DM (D03BHQH5VGT). Never a team channel, never a manager or employee. Never change anything in Gusto.
- Plain language only — no error text, no jargon, no file paths.

STEPS
1. MONTH = the earning month of that close.
2. Expected: its `total_payout` and per-employee lines (`out/<MONTH>/gusto_lines.csv`), excluding any line marked held=Y.
3. Actual: Gusto `list_payrolls` with processing_statuses=processed covering that payday, include=totals; then `get_employee_earnings_summary` for the same window for per-employee bonus amounts.
4. Compare. If the totals match within a dollar, DM one short line: "<Month> bonuses paid — $X to N people, matches what we calculated." If they do NOT match — including the case where the expected total is above zero and Gusto shows no bonuses at all — DM Joshua plainly: what was owed, what was paid, and who is short or missing. This is the whole point of the task; never let a mismatch pass silently.
5. Record the result in the ledger workbook's Trend tab row for that month (append a "Paid" note) and append a dated line to `Bonus Program/RUN_LOG.md`.


## Final step (MANDATORY) — write the publication receipt

This task publishes to a surface with no readable history (a DM or a Slack canvas), so this receipt
is the ONLY evidence the task ran and delivered. Without it, a healthy run and a dead task are
indistinguishable in the fleet audit, and this task will read as AWAITING RECEIPTS forever.

Run this as the LAST action of the task, only after the publication actually succeeded:

```bash
python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/vp_receipt.py" write bonus-paid-verify \
  --surface slack-dm --target "D03BHQH5VGT" --note "<first line of what you published>"
```

Rules:
- Write it ONLY on a real, confirmed send. Never write a receipt for something you did not publish.
- If the task is silent by design this run (nothing to report), still write the receipt, with
  `--note "checked, nothing to report"`. Recording the look is what makes the silence trustworthy.
- If the publication FAILED, write it with `--ok false` and the reason in `--note`. Do not post the
  failure to Slack (Rule 16).


## Precondition (MANDATORY) — FLEET PUBLISH GUARD

Before publishing ANYTHING — a channel post, a DM to Joshua, a DM to a store manager, a canvas
refresh, an email, a Facebook post — check whether the fleet publish guard is armed:

```bash
python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/vp_dryrun.py" status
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


---
BEFORE asking Joshua anything or writing to HUMAN_QUEUE.md: read "Life OS/SETTLED.md" (never re-ask what is there) and verify the item live this run. E-signatures are Verdocs ("Vera"); DocuSign is discontinued.
