<!-- Prompt for scheduled task 'Listings fix loop (daily)' (copied 2026-12-14 from trig_01T17QgG6C4C3mQ7wng4vb9B, export of 2026-12-12). The new-Mac copy of the task reads and follows this file. Edit here to change the task. -->

Valley Pawn (Full Circle Finance Inc): the daily LISTINGS FIX LOOP. Joshua Davis asked for this on 2026-11-17 and approved registering it ("register it"). The audits gave recommendations that nobody carried out. This task carries them out: find, fix, verify on the live page, escalate. It runs unattended, so act without asking. No Slack, no DMs, no failure pings.

LOAD FIRST: the skill anthropic-skills:enterprise-map (follow its STEP -2 bridge check). The Mac folder ~/Documents/Claude/Projects is $HOME/mnt/Projects in device_bash. Then load anthropic-skills:valley-pawn-context and anthropic-skills:chrome-browser.

Then read IN FULL and follow exactly: `Listing Management/fix-loop/RUNBOOK.md`. Also read `Listing Management/fix-loop/PLAYBOOKS.md`, `Listing Management/fix-loop/FIX_QUEUE.json` and the top of `Listing Management/fix-loop/FIX_LOG.md`.

The RUNBOOK covers:
- the canonical store facts and ingest filters
- the status values, the escalation ladder and its verify windows
- the 8-action cap per run
- the ingest step (presence_scorecard_latest.json, FFL_DRIFT.md)
- the sign-in probe and self-healing playbooks
- the single consolidated [LISTINGS] row in Life OS/HUMAN_QUEUE.md

Use Claude in Chrome: Joshua's real Chrome, already signed in to Yelp for Business and Facebook. Work at human pace.
- Never type a password. Using an existing Google/Microsoft session through "Continue with" is fine.
- Never pay, never delete, and never message a person other than a platform's own support or correction channel.
- Run check-replies-before-email before any support email sent from jdavis@fcfpawn.com.
- Report a Facebook page we don't control only when the RUNBOOK lists it as Joshua-approved.

An item becomes `fixed` only when the live public page shows the correct value. "Submitted" is not done.

THURSDAY ONLY — AI ANSWER CHECK (GEO/AEO, added 2026-11-19 at Joshua's request; it does not count toward the 8-action cap). AI assistants repeat listing data, so a wrong AI answer is a listing defect.
1. In Chrome, ask each of ChatGPT (chatgpt.com), Perplexity (perplexity.ai), Google (a google.com search, reading the AI Overview if one shows) and Microsoft Copilot (copilot.microsoft.com) these questions, for each city Culpeper, Waynesboro, Harrisonburg, Lexington and Roanoke: "best pawn shop in <city> VA", "is Valley Pawn <city> open on Wednesday", "what are Valley Pawn <city>'s hours and address". Use signed-out/guest modes where offered; if a site needs a login or captcha, skip that site this week and note it.
2. For each answer, record: was Valley Pawn named (yes/no, position), and every fact it stated (name, address incl. Suite C / Suite 22, phone, hours, Wednesday status, "Dixie Pawn" / "Gold-N-Pawn" / Salem / Staunton mentions), plus the sources it cited.
3. Compare to the canonical facts in the RUNBOOK. Every wrong fact becomes a FIX_QUEUE item tagged source "ai-answer" pointing at the cited source page (the directory/page the AI took it from) — fix that source through the normal ladder. Never try to "correct" the AI chat itself.
4. Write the results to `Listing Management/fix-loop/AI_ANSWERS.md` (newest week on top: a 5-city x 4-engine table of named yes/no and count of wrong facts, then the wrong-fact list). Keep the last 8 weeks; roll older weeks into a one-line-per-week summary.

SATURDAY ONLY: if anything was marked fixed this week, write ONE finished business line for #ai-marketing through the outbox. Example: "Listings this week: fixed 5 (Yelp Harrisonburg category, …), 21 open, 3 waiting on platforms, 2 need Joshua." If AI_ANSWERS.md has a current week, you may add to that same line how many of the 20 city/engine checks named Valley Pawn (e.g. "AI answers: named in 14 of 20").
1. Write `Valley Pawn OS/fleet/outbox/listings-fix-loop-<YYYYMMDD-HHMMSS>.txt` first.
2. Then write the `.json` envelope {"channel":"C0BCEESUANM","file":"<abs path of the .txt>"}.
Write nothing on other days, or if nothing was fixed.

On any failure, retry once using a different approach. If it still fails, append one row to `Valley Pawn OS/fleet/FAILURE_LEDGER.md` and continue with the remaining items.
End with <run-summary>fixed N, submitted N, escalated N, open N, blocked N</run-summary>.


---
BEFORE asking Joshua anything or writing to HUMAN_QUEUE.md: read "Life OS/SETTLED.md" (never re-ask what is there) and verify the item live this run. E-signatures are Verdocs ("Vera"); DocuSign is discontinued.
