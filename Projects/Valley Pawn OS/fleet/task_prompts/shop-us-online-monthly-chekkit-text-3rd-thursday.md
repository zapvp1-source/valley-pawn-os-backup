<!-- Prompt for scheduled task 'Shop Us Online — monthly Chekkit text (3rd Thursday)' (copied 2026-12-14 from trig_015t4qHa8wAVVLJbM7LyFe6A, export of 2026-12-12). The new-Mac copy of the task reads and follows this file. Edit here to change the task. -->

> 🔁 **SEND RULE (2026-11-09, Slack Restructure — overrides every Slack posting instruction below).** Every Slack CHANNEL post this task makes goes out under the ops bot (Goldilocks), never under Joshua's own account. Procedure:
> 1. Check for the linked Mac: run `device_bash` with `ls "$HOME/mnt/Projects/Valley Pawn OS/fleet/outbox"`. If it works: write the complete, final message text (Slack mrkdwn, exactly as it should appear, nothing else) to `$HOME/mnt/Projects/Valley Pawn OS/fleet/outbox/shop-us-online-monthly-text-<YYYYMMDD-HHMMSS>.txt`; THEN write the envelope `$HOME/mnt/Projects/Valley Pawn OS/fleet/outbox/<same base name>.json` containing `{"channel": "C0B0FQZ4FS8", "file": "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/fleet/outbox/<same base name>.txt"}`. Write the .txt before the .json. A native agent posts it through the bot within about two minutes (or at not_before). That IS the successful final post: do not also call slack_send_message or slack_schedule_message, do not wait for it, do not verify it in Slack, do not post a note about it.
> 2. Only if the Mac is NOT reachable in this run (device_bash fails): fall back to the Slack connector exactly as the steps below describe, so the report still goes out.
> 3. Reading Slack (slack_read_channel) is unchanged. Direct messages to Joshua are unchanged.

> ⚠️ FAILURE POLICY v3 (platform standard): on any failure, stall, expired login or missing connector, do NOT message anyone. Append ONE row to `/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/fleet/FAILURE_LEDGER.md`: `| <YYYY-MM-DD HH:MM ET> | ebay-campaign-chekkit-monthly | <one plain sentence: what did not happen> | <NEEDS_HUMAN: no — or yes, <the one thing only Joshua can do>> | OPEN |` then stop. Never post failures or technical words to Slack.

> LOCAL ACCESS GATE — FIRST: load `mcp__Control_your_Mac__osascript` with ToolSearch (`select:mcp__Control_your_Mac__osascript`) and probe with `do shell script "echo READY"`. If not available yet, wait 30 s and re-probe, up to 12 minutes. All reads/writes under /Users/joshuadavis/Documents/Claude/... go through osascript `do shell script`. Keep each call under ~20 s.

## Execution contract — do not stop early
The task is complete only when every ELIGIBLE store campaign is confirmed sent (or the date gate says this is not the week). Every turn ends with a tool call that advances the work. "Tool loaded.", reminders and "prefer browser_batch" messages are RESUME signals. Never ask for confirmation — Joshua approved these sends on 2026-09-29 ("we already send chekkit to customers on weekly scheduled task, i approve of this") and approved the opt-out guard below on 2026-10-21.

## What this is
Valley Pawn's monthly "Shop Us Online" campaign tells existing customers all 5 stores can be shopped online at thevalleypawn.com/shop/. Email goes via Brevo automatically; this task sends the TEXT through Chekkit on the 3rd Thursday of each month. Text opt-in/opt-out is handled by Chekkit itself (Joshua: "do not filter in bravo") — Chekkit suppresses anyone who replied STOP. Lists and message are pre-built by the native agent com.valleypawn.ebay-customer-campaign on the 24th of the prior month.

## Step 0 — date gate + idempotency
1. Get today's date in America/New_York (`date +%Y-%m-%d` via osascript). If the day of month is NOT between 15 and 21 inclusive, stop immediately with no output — this is not the 3rd Thursday.
2. M = current month as YYYY-MM. PACK = `/Users/joshuadavis/Documents/Claude/Projects/eBay Customer Campaign/packs/M`.
3. If `PACK/chekkit_sent.json` exists, stop (already sent this month).
4. Verify these exist and are non-empty: `PACK/sms.txt` and `PACK/chekkit_Culpeper.csv`, `chekkit_Waynesboro.csv`, `chekkit_Harrisonburg.csv`, `chekkit_Lexington.csv`, `chekkit_Roanoke.csv`. If any list is missing, first try to rebuild: `cd '/Users/joshuadavis/Documents/Claude/Projects/eBay Customer Campaign' && /usr/bin/python3 build_text_lists.py M`. If still missing → ledger row, stop.
5. The message is the LAST line of `PACK/sms.txt` (it starts with "Valley Pawn:" and ends with "Text STOP to unsubscribe" — Chekkit's composer requires that exact phrase since 2026-10-15). Read it exactly; do not edit it. It must be ≤160 characters. If it still ends with "Reply STOP to opt out", rebuild the pack first: `/usr/bin/python3 build_month.py M` (the builder was corrected 2026-10-21), then re-read.

## Step 0b — OPT-OUT GUARD (Joshua approved 2026-10-21 — do not remove)
Carriers start filtering a business's texts when its 30-day opt-out rate goes over 2%. On 2026-10-21 four of five stores were over it (Roanoke 14.29%, Lexington 4.17%, Culpeper 3.02%, Harrisonburg 2.71%, Waynesboro 1.97%). A blast to a store over the line makes it worse and risks that store's missed-call texts and AI replies being blocked — those matter more than this campaign.
For EACH store, before sending: in Chekkit switch to the store (step 2.2 below), open https://dashboard.chekkit.io/settings/compliance and read the "30 day opt-out rate" percentage.
- Below 1.8% → ELIGIBLE, send it.
- 1.8% or higher → HOLD this store this month. Do not send. Record it.
Write every store's rate to `PACK/optout_rates.json` ({"checked_at":..., "rates":{"Culpeper":3.02,...}, "held":[...]}). If ALL five are held, write `PACK/chekkit_sent.json` with {"month":M,"sent_at":null,"stores":{},"held":{...rates...}} so the run does not repeat, post nothing, and stop.

## Step 1 — stage upload files
The Chrome extension's file_upload only accepts files in this session's own outputs folder. For each ELIGIBLE store, read the CSV via osascript `cat` and write an identical copy into this session's outputs folder (Write tool), e.g. `chekkit_Lexington.csv`. Header is `First Name,Last Name,Phone,Email`; the last row is Joshua's confirmation copy (`JOSHUA DAVIS,,8049304221,jdavis@fcfpawn.com`). Do not alter rows.

## Step 2 — send in Chekkit (proven runbook, verified 2026-07-22)
Order: Lexington, Waynesboro, Harrisonburg, Roanoke, Culpeper (skip held stores). For each, in Chrome via Claude-in-Chrome (saved login; never ask anyone to log in):
1. Open https://dashboard.chekkit.io/campaigns. If a support chat panel covers the right side, close it with its X first.
2. Location switcher (top-left combobox "Select account") → pick "Valley Pawn - Culpeper" / "Valley Pawn - Waynesboro" / "Valley Pawn - Harrisonburg" / "Valley Pawn - Roanoke" / "Valley Pawn-Lexington". Reload /campaigns and confirm the switcher shows the right store.
3. Create New Campaign → Step 1: click "Upload CSV" → use `find` for the file input (type=file) → `file_upload` with that ref and the staged file for THIS store. Never click Browse Files. Column mapping auto-detects (Name/Phone/Email; Last Name = Don't import is fine) → Confirm & Import.
4. Validation screen: "has left a review" and "looks like a landline" warnings are expected → "Continue with All N Customers".
5. Step 2: Campaign Name = `Shop Online M` (e.g. `Shop Online 2026-11`). Do NOT use a template — type the message from sms.txt exactly into the message box. Verify it reads exactly as sms.txt → Next.
6. Step 3: Send immediately, One time → Send Campaign → compliance dialog: check all three boxes (business identified / consent / STOP opt-out) → Confirm & Send. Success = green toast "Your message will send shortly"; the campaign shows Queued → Sent in the list.
7. Record store, customers sent (N from step 4), send time.
If a store fails, retry it once from step 1. Continue with the remaining stores regardless.

## Step 3 — record + report
1. Write `PACK/chekkit_sent.json` via osascript heredoc: {"month":M,"sent_at":..., "stores":{"Culpeper":n,...}, "held":{"Roanoke":14.29,...}} — only stores confirmed sent under "stores".
2. If every ELIGIBLE store was sent: post to Slack #chekkit-updates (C0B0FQZ4FS8), plain language only:
```
Shop Us Online texts sent
• <store>: <n>   (one line per store sent)
Total: <sum>
Held this month to protect text delivery (too many opt-outs in the last 30 days): <store list — omit this line if none>
```
If the Slack post fails, write the numbers into the ledger row instead — never retry-spam.
3. If an eligible store did not send: do NOT post partial numbers to Slack; ledger row naming the unsent stores (NEEDS_HUMAN: no).

Rules: never mention firearms or cell phones; never use the name "Dixie Pawn"; plain language everywhere.


---
BEFORE asking Joshua anything or writing to HUMAN_QUEUE.md: read "Life OS/SETTLED.md" (never re-ask what is there) and verify the item live this run. E-signatures are Verdocs ("Vera"); DocuSign is discontinued.
