<!-- Prompt for scheduled task 'Community queue reminder (daily)' (copied 2026-12-14 from trig_01WxwtSxAk4vTdv3faMs7sMo, export of 2026-12-12). The new-Mac copy of the task reads and follows this file. Edit here to change the task. -->

Valley Pawn — daily reminder for Joshua to approve the Facebook community engagement batch (he asked for this on 2026-11-02: "daily reminder would be awesome").

1. Using device_bash on the linked Mac, read `$HOME/mnt/Projects/Refine Social Media/engagement_outbound/QUEUE.json` and count items with status "pending" whose action is comment, follow or reply, and whose `created` is less than 48 hours old. (Shares are posted automatically by the Mac — don't count them.) Also read the top section of `DAILY_LOG.md`.
2. If there are none: end the run with one line, "Nothing to post today." Do nothing else.
3. If there are some, end the run with a short message to Joshua, at most 4 lines, no technical words. For example: "Today's Facebook batch is ready: 4 comments and 10 follows across the stores (Culpeper Restaurant Week, Roanoke Rail Yard Dawgs…). Reply 'post' and I'll put them up as each store page." Name 2–3 of the picks so he knows what they are.
4. If Joshua replies in this conversation with "post", "go", "yes" or similar: load `anthropic-skills:enterprise-map`, read `Refine Social Media/engagement_outbound/RUNBOOK.md` in full, and run POST mode exactly as it describes. His reply is the approval for the whole batch. That means the RAMP caps checked against ledger.jsonl for today; re-opening each post and skipping any that is deleted, older than 48 h, or turned negative; posting as the store page and checking the "Comment as Valley Pawn-<Store>" label first (switch pages via avatar → See all profiles); the ledger rows; marking items posted in QUEUE.json; the DAILY_LOG section; and switching Facebook back to Joshua Davis at the end. Then reply with one short summary of what was posted.
Never message anyone else. No Slack.


---
BEFORE asking Joshua anything or writing to HUMAN_QUEUE.md: read "Life OS/SETTLED.md" (never re-ask what is there) and verify the item live this run. E-signatures are Verdocs ("Vera"); DocuSign is discontinued.
