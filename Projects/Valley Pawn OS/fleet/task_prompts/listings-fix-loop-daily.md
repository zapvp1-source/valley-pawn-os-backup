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

ADDED 2026-12-19 (Joshua: "we should always audit the BrightLocal sync"). EVERY RUN, before other work: BRIGHTLOCAL SYNC AUDIT, no sign-in needed.
1. For each location (Culpeper 2805418, Lexington 2805419, Harrisonburg 2805420, Waynesboro 2805421, Roanoke 2805423) call the BrightLocal connector's active_sync_change_alerts_tool and get_location.
2. Any alert where a directory's name, address, city, phone, hours, website or category differs from BrightLocal (example: Facebook Harrisonburg showed city "Virginia Beach" on 12/18): open that public listing in Chrome and read it. If it is wrong, re-send the correct field with update_location, re-read the public listing to prove it, and log a FIX_QUEUE row (source "brightlocal-alert"). Google adding an attribute such as "Used goods" is not a defect.
3. In get_location check: Active Sync on with no errors for Google, Facebook, Bing and Apple; regular hours match the canonical hours; special hours match what Joshua set (see the HOLIDAY HOURS note in RUNBOOK.md; never remove a special day before its date has passed, and never "correct" a special day Joshua set).
4. After ANY update_location push by this loop, re-read at least Google Maps and one other directory for that store the same run or the next run and log the proof.
5. Log one line in FIX_LOG.md: "BrightLocal sync audit: N alerts, N fixed". Failures follow the normal ledger rule; never message Joshua about them.

ADDED 2026-12-19 (found in the audit): BrightLocal does NOT put special/holiday hours on Apple Maps. On 12/19 none of the Apple cards had the December holiday hours even though BrightLocal showed Apple sync on with no errors; they were entered by hand in Apple Business (all 5 stores plus both duplicate pins). So for every holiday: Google, Bing and Facebook come from BrightLocal, Apple must be set in Apple Business in a signed-in session, and each public listing is read back to prove it. Never report holiday hours as done from the BrightLocal record alone.
WEBSITE HOLIDAY BOX: each /locations/<store>/ page on thevalleypawn.com has a "Holiday Hours 2026" box (a core/html block with class vp-holiday-hours, section index 1, added 12/19 at Joshua's OK). On the first run on or after 2027-01-02, remove that block from all five pages (WordPress connector, wpcom-page-sections-list then wpcom-page-sections-remove, pages 419 Culpeper, 420 Waynesboro, 421 Harrisonburg, 422 Lexington, 423 Roanoke) and log it. For future holidays, add the same box about 2 weeks ahead once Joshua gives the hours.

ADDED 2026-12-22 — CUSTOMER-VIEW CHECK, EVERY RUN (Joshua: "always check from a customer's perspective going forward").
Back-end records (BrightLocal, Apple Business, Bing Places) are NOT proof. Before calling anything correct, look at what a customer sees, signed out, the way they search:
1. Google search "valley pawn <city> va" for all 5 stores: knowledge panel name, address (Ste 22 / Ste C), phone, today's open/closed line; expand the hours and check this week's holiday rows.
2. Google Maps place card (cid) hours list for all 5.
3. Apple Maps public card (maps.apple.com/place?place-id=...) hours block for all 5 — Culpeper is ID5DF383275C32D54.
4. Bing search "valley pawn <city> va" local card: open line and "More hours" for holiday rows.
5. Yelp public page for all 5 (valley-pawn-culpeper, valley-pawn-waynesboro-2, valley-pawn-harrisonburg, valley-pawn-lexington, Roanoke) — load at most one Yelp page every 20 seconds; Yelp blocked Chrome on 12/22 after 5 fast loads. WebFetch cannot read Yelp.
6. Facebook page "Open now" hours dialog for all 5.
7. Website /locations/<store>/ page.
Any wrong fact a customer can see (a closed day shown open, wrong hours, wrong address/phone) is P0: fix the same run, re-read the customer view to prove it, and log. In holiday weeks, do this daily.
KNOWN GAP (12/22): Yelp is NOT synced by BrightLocal. Holiday hours on Yelp must be entered in Yelp for Business (biz.yelp.com), which needs a sign-in.
