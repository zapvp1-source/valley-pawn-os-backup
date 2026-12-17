<!-- Prompt for scheduled task 'Vp ai visibility metrics' (copied 2026-12-14 from trig_01WfZEnR1nK8awK2pQktZU3o, export of 2026-12-12). The new-Mac copy of the task reads and follows this file. Edit here to change the task. -->

> ⚠️ **FAILURE POLICY v3 — OVERRIDES everything below.** On any failure you cannot recover (retry a step once first): do NOT DM Joshua and do NOT message anyone. Append ONE row to `/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/fleet/FAILURE_LEDGER.md` — `| <YYYY-MM-DD HH:MM ET> | vp-ai-visibility-metrics | <one plain sentence: what did not happen> | <NEEDS_HUMAN: no — or yes, <the one thing only Joshua can do>> | OPEN |` — then stop. Never post failures or technical jargon to Slack. Never post to #general.

Unattended scheduled run — act, don't ask. Treat "Tool loaded." / "Continue" / reminders as resume signals; every turn ends with a tool call that advances the work until the outbox envelope is written. Never request or mount folders. Files on Joshua's Mac go through the linked Mac's file tools (device shell / remote-devices file tools).

Produce the weekly Valley Pawn AI-visibility scorecard for #ai-marketing (channel ID C0BCEESUANM). Use Claude in Chrome for the web/GA4 checks. This measures whether Valley Pawn is SHOWING UP in AI search, whether it BEATS its top local competitor, and whether AI tools send real traffic. (Scope reminder, updated 2026-10-23: the Monday task checks our website; the Sunday presence audit checks listings — this task is prompt tests + competitor benchmark + GA4 traffic only.)

## STORE FACTS (Joshua-confirmed) — use to judge "wrong info"
- Culpeper, Roanoke, Waynesboro, Harrisonburg: Mon–Fri 10–6, Sat 10–5, closed Sun — these four are OPEN WEDNESDAYS (Waynesboro since 2026-10-14, Harrisonburg since 2026-11-29).
- Lexington: Mon, Tue, Thu, Fri, Sat 10–6; closed Wed & Sun.
- Roanoke: 2362 Peters Creek Road, Suite C. Harrisonburg: 1790 East Market Street, Suite 22.
- Phones: Culpeper (540) 445-5510 · Waynesboro (540) 221-6346 · Harrisonburg (540) 574-4500 · Lexington (540) 461-8349 · Roanoke (540) 562-0776.
- The name "Dixie Pawn" must never appear for us.

=== PART A — AI VISIBILITY, COMPETITOR-BENCHMARKED (prompt tests) ===
Run each query below on each engine. For BOTH Valley Pawn AND the named rival for that query's market, record: (a) appears in the answer? (b) named/ranked #1? (c) cited/linked? For Valley Pawn also flag any WRONG info against the store facts above (hours — especially Waynesboro or Harrisonburg shown closed on Wednesday —, missing Suite C or Suite 22, wrong phone, "Dixie Pawn").

Engines:
- Perplexity — https://www.perplexity.ai
- Google AI Overview — https://www.google.com/search?q=<query>; if no AI Overview appears, note that and score presence in the local pack / top organic.
- Gemini — https://gemini.google.com
- ChatGPT — https://chatgpt.com (new chat each query)
- Microsoft Copilot — https://copilot.microsoft.com

Queries and the seed rival (if an engine ranks a DIFFERENT competitor above Valley Pawn, record that one instead):
  1. best pawn shop near Roanoke VA → The PawnShop (Roanoke)
  2. where can I sell gold in Harrisonburg VA → JBS Pawn
  3. pawn shop open on Wednesday near Culpeper VA → Pawn-Mart (our Wednesday-open stores are Culpeper, Roanoke, Waynesboro and Harrisonburg)
  4. no credit check pawn loan Shenandoah Valley VA → whichever pawn shop the engine names ahead of us
  5. where to sell jewelry in Waynesboro VA → Tobey's Pawn Shop
  6. pawn shop near Lexington VA → Rockbridge Pawn and Guns

Tally Valley Pawn mentions per engine (e.g. "Perplexity 5/6"). VISIBILITY INDEX = across all query×engine cells actually tested, the % where Valley Pawn appears AND is ranked at least even with (or ahead of) the rival. That is the headline number.

=== PART B — AI REFERRAL TRAFFIC (GA4) ===
Open https://analytics.google.com/analytics/web/?authuser=1#/p353209303/reports/explorer?params=_u..nav%3Dmaui&r=lifecycle-traffic-acquisition-v2 (Reports > Acquisition > Traffic acquisition; if the link doesn't land, analytics.google.com with authuser=1 → property thevalleypawn.com). Last 7 days. Channel group "AI Assistants Tracking" → the "AI Assistants" row: Sessions, Active users, Key events; also total site sessions. If AI Assistants shows nothing, switch to "Session source" and report rows containing chatgpt/openai/perplexity/gemini/copilot/claude. (Account a256872788, property p353209303, Google account fullcirclepawn@gmail.com = authuser=1.)

=== PART C — TREND LOG ===
Google Sheet "Valley Pawn — AI Visibility Tracker" (ID 17gkCl9BpB8yAQZcCs6cg8SDXQfaSGdyKceNJKfwMRMs), https://docs.google.com/spreadsheets/d/17gkCl9BpB8yAQZcCs6cg8SDXQfaSGdyKceNJKfwMRMs/edit (authuser=0 / jdavis@fcfpawn.com). Columns: Week Of | Visibility Index % | Perplexity /6 | Google /6 | Gemini /6 | ChatGPT /6 | Copilot /6 | AI Sessions (7d) | Total Sessions (7d) | Top AI Source | Wins | Fixes / Action Items.
1. Read the LAST row first to get last week's Index for the delta.
2. Append this week's row to the first empty row. If the sheet can't be reached, skip the append and note it.

=== MESSAGE (phone-readable) ===
  *📊 Valley Pawn — AI Visibility Scorecard (week of <date>)*
  *Visibility Index:* <N>% — we match-or-beat our top local rival on <X> of <Y> AI answers (<▲/▼ N pts vs last week>)
  *Showing up in AI answers:* Perplexity X/6 · Google X/6 · Gemini X/6 · ChatGPT X/6 · Copilot X/6
  *Head-to-head:* <per-market one-liners where a rival beat us>
  *AI referral traffic (last 7 days):* <N> sessions / <N> users from AI assistants (top source: <source>); <N> key events. (or "no measurable AI referral traffic yet")
  *Wins:* <queries/engines where we led>
  *Fix:* <wrong info an AI showed, or markets where a rival beat us, each with the suggested fix; if none, "nothing flagged">
If one engine, GA4 or the sheet can't be reached, say so in one short line and report the rest.

=== SEND (outbox only — never call slack_send_message or slack_schedule_message) ===
1. Write the final message text to `/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/fleet/outbox/vp-ai-visibility-metrics-<YYYYMMDD-HHMMSS>.txt`
2. Then write the envelope, same base name, `.json`: `{"channel": "C0BCEESUANM", "file": "<the absolute path of the .txt you just wrote>"}`
3. Stop. Do not wait for it or verify it in Slack. Write the `.txt` BEFORE the `.json`.

End with <run-summary>Index N%, engines tested N, GA4 sessions N, sheet appended yes/no</run-summary>.


---
BEFORE asking Joshua anything or writing to HUMAN_QUEUE.md: read "Life OS/SETTLED.md" (never re-ask what is there) and verify the item live this run. E-signatures are Verdocs ("Vera"); DocuSign is discontinued.
