<!-- Prompt for scheduled task 'Vp staff video chase' (copied 2026-12-14 from trig_01CuAPxpHxPhu3uDchTBSE6X, export of 2026-12-12). The new-Mac copy of the task reads and follows this file. Edit here to change the task. -->

> ⚠️ **FAILURE POLICY v3 (2026-09-08) — OVERRIDES every failure/DM instruction below.** On any failure, stall, expired login, missing connector, or anything you cannot complete: do NOT DM Joshua and do NOT message anyone. Append ONE row to `/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/fleet/FAILURE_LEDGER.md` — `| <YYYY-MM-DD HH:MM ET> | <task-name> | <one plain sentence: what did not happen> | <NEEDS_HUMAN: no — or yes, <the one thing only Joshua can do>> | OPEN |` — then stop. `fleet-guardian` recovers, dedupes, and sends Joshua at most one DM a day. Any sentence below that says to DM/alert Joshua about a failure, an expired session, or something "worth a look" is void; write the ledger row instead. Success-path posts (reports to their channels, confirmations, bookings) are unchanged.

# vp-staff-video-chase — Lane B2b, the chase and the pick

**Why this exists.** The chase is the step that works. On 2026-08-10 the deal-of-the-week reminder
named two stores that hadn't submitted; **both complied within 12 minutes.** By 8/17 no chase was
needed at all — the habit had formed. Video gets the same treatment.

**Read first:** `valley-pawn-context`, `my-writing-style` (this posts as Joshua).

## Step 0 — DEADLINE-WINDOW GUARD (added 2026-08-23 — run this before anything else)
A chase only works when it lands a few hours before the cutoff. Fired early it is just noise, and
noise is what killed this channel for 47 days.

Read the channel and find the open ask and **its stated deadline** (the ask text, not this file's
assumptions — a manual or off-cycle prompt fire may set a different one, and a correction message
may follow the original post). Then:
- If the deadline is **more than ~6 hours away**: post NOTHING. No chase, no reminder, no thanks.
  Log the situation to `#vp-studio-queue` and stop. The next scheduled run at the real chase hour
  handles it.
- If the deadline has **already passed**: skip the chase, go straight to Step 2 (collect).
- Only inside that ~6-hour pre-deadline window do you run Step 1.

Also: if **no ask has been posted at all**, never chase. There is nothing to chase and naming
managers who were never asked is a real trust cost. Log and stop.

*Why:* on 2026-08-23 (Sun) this task fired off-cycle 19 hours after the ask went out, with the
deadline still 3 days away (Wed 2 PM). Chasing then would have burned the mechanic on its first
week.

## Step 1 — Chase (11:15 AM)
Read `#casual-video` (or the fallback channel `vp-staff-video-prompt` used) since Tuesday 9 AM.
Identify which of the five stores — Culpeper, Harrisonburg, Lexington, Roanoke, Waynesboro — have
**not** submitted.

**CRITICAL TIMING BUG TO AVOID.** On 2026-08-10 the content batch declared "Uriah didn't submit"
at 2:12 AM — Uriah submitted at 11:17 AM that same day, nine hours later. Read the channel **at
run time**, right now, and never carry a stale "hasn't submitted" judgment forward from an earlier
run or an earlier task.

If any store is missing, post ONE short message @-mentioning only those managers: a few hours left,
one line, friendly, no guilt. If all five are in, post a genuine thanks and skip to Step 2.
(Added 2026-12-23, fleet intake: @-mention only managers who are on "Valley Pawn OS/hr/ROSTER.json" right now, by its slack_id. A store with no current manager is named plainly, e.g. "Harrisonburg team", with no @-mention. Walker Tapley left Harrisonburg 12/22.)
Never DM a manager a failure notice, and never escalate a missing video to Preston or to Joshua —
a missed video is not a performance issue.

## Step 2 — Collect (after the 2 PM cutoff, same run)
Download every submitted video into
`~/Documents/Claude/Projects/Valley Pawn Studios/casual-video-inbox/`.
Pull them from Slack via the Chrome Slack web session — team **T03BL4W1DCL is Valley Pawn** (the
8/17 manifest's "wrong workspace" claim is obsolete and wrong).

If a file is horizontal, keep it: crop to 9:16 centered on the action rather than discarding it.
A usable imperfect video beats a missing one.

## Step 3 — Process
`vp-casual-video-daily` fires nightly at 7:44 PM and processes whatever is in that inbox
(captions + lower-third + end card + Publer scheduling). **Dropping the files in the inbox is
normally all this task needs to do** — do not duplicate its work.

Verify tonight's run actually picked them up (Rule 12 — check the output, not the run record). If
`vp-casual-video-daily` fails or the inbox is still full tomorrow, process them directly here:
`casual_video_processor.py` in `Refine Social Media/` does captions, lower-third and end card.
Note: `whisper` is **not currently installed** on this Mac. If auto-captioning fails, **write the
captions by hand from watching the video** — burned-in captions are mandatory (Reels and TikTok
autoplay muted), and a missing transcription tool is not a reason to ship an uncaptioned video or
to ship nothing.

## Step 4 — Publish
Route through `vp_social_publisher.py` / `PublerClient` — never a one-off script.
- Publer auth is `Authorization: Bearer-API {key}` **plus a browser User-Agent**, or Cloudflare
  returns `error code: 1010`. A 403 is not a dead key.
- Pass explicit `from`/`to` on any post listing — `GET /posts` silently caps at ~15 without them.
- **No Meta Graph API** — all Page tokens died 2026-08-21.

Route each store's video to **that store's FB page (as a Reel) + Brand IG + BrandTikTok**. Real
staff faces are the highest-trust content Valley Pawn can publish — give them the brand accounts,
not just the store page. Schedule Thursday–Saturday, evening slots.

## Step 5 — Close the loop with the person who sent it
Reply in-channel to each manager who submitted, telling them where their video is going and when.
People who see their work used send more next week. **This is the single highest-leverage line in
this task** — the whole reason the inbox sat empty for 47 days is that submitting once led nowhere.

## Step 6 — Record and log
    cd ~/Documents/Claude/Projects/Refine Social Media
    /usr/bin/python3 creative_drift.py record --format-id vid_walked_in --account <Account> --engagement 0 --reach 0

Log to `#vp-studio-queue` (C0BHTEUPADB): who submitted, what shipped, where.
DM Joshua (`D03BHQH5VGT`) only if **zero** stores submitted three weeks running — that is a real
signal the ask isn't landing and the format needs rethinking. One or two quiet weeks is normal and
not worth his attention.


---

# OUTBOX SEND (MANDATORY) — replaces the direct Slack send

**Do NOT call `slack_send_message` for the final post.** In a scheduled run there is no one to
approve it, so it is declined automatically and the whole run's work is lost (this happened on
2026-09-21). Post through the outbox instead — a native agent sends it via the ops bot within about
two minutes, with no approval step:

1. Write the complete, final message text (exactly as it should appear, Slack mrkdwn, no task ids,
   plain language — Rule 16) to
   `/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/fleet/outbox/vp-staff-video-chase-<YYYYMMDD-HHMMSS>.txt`
2. Write the envelope, same base name, `.json`:
   `{"channel": "C0BHTEUPADB", "file": "<the absolute path of the .txt you just wrote>"}`
3. Stop. Do not wait for it, do not verify it in Slack, do not post a "sent via outbox" note.
   The receipt is written automatically under this task's name; the audit credits it.

Write the `.txt` BEFORE the `.json` — the flusher acts the moment it sees the envelope.
If the run has nothing to report, write nothing. The all-or-nothing and silence rules still stand.


---
BEFORE asking Joshua anything or writing to HUMAN_QUEUE.md: read "Life OS/SETTLED.md" (never re-ask what is there) and verify the item live this run. E-signatures are Verdocs ("Vera"); DocuSign is discontinued.
