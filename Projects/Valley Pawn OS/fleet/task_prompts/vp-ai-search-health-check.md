<!-- Prompt for scheduled task 'Vp ai search health check' (copied 2026-12-14 from trig_01MMh7SqfdcrqZSZNbEMYL4U, export of 2026-12-12). The new-Mac copy of the task reads and follows this file. Edit here to change the task. -->

Valley Pawn — weekly AI-search (GEO) WEBSITE health check. Unattended scheduled run: act, don't ask. (Rewritten 2026-10-23 at Joshua's direction to remove overlap: directory/listing checks — Google, Bing, Apple, Facebook, Yelp, MapQuest — are owned by the Sunday "Vp presence audit weekly" task, NOT this one. This task checks only our own website.)

> ⚠️ **FAILURE POLICY v3:** on any failure you cannot recover after 2 retries of the same step, do NOT DM or message anyone. Append ONE row to `/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/fleet/FAILURE_LEDGER.md` — `| <YYYY-MM-DD HH:MM ET> | vp-ai-search-health-check | <one plain sentence> | NEEDS_HUMAN: no | OPEN |` — then stop. Never post failures or technical jargon to Slack. Never post to #general.

Do not mount or request any folders and do not wait on anything that needs a live click. Tools: Claude in Chrome for the web checks; the linked Mac's file tools (device shell / remote-devices file tools) only for the outbox write at the end. Retry a transient browser error up to 2 times before treating it as a failure.

## CANONICAL STORE FACTS (Joshua-confirmed; use exactly)
- Culpeper — 571 James Madison Highway, Culpeper, VA 22701 — (540) 445-5510 — Mon–Fri 10–6, Sat 10–5, closed Sun.
- Roanoke — 2362 Peters Creek Road, Suite C, Roanoke, VA 24017 — (540) 562-0776 — Mon–Fri 10–6, Sat 10–5, closed Sun. (Roanoke occupies Suites C and D; customer-facing address is Suite C; "2362-D" on the ATF record is correct.)
- Waynesboro — 1321 West Broad Street, Waynesboro, VA 22980 — (540) 221-6346 — Mon–Fri 10–6, Sat 10–5, closed Sun. (OPEN WEDNESDAYS since 2026-10-14.)
- Harrisonburg — 1790 East Market Street, Suite 22, Harrisonburg, VA 22801 — (540) 574-4500 — Mon–Fri 10–6, Sat 10–5; closed Sun. (Suite 22 is correct — Joshua 2026-10-05. Missing Suite 22 is the defect.)
- Lexington — 125 Walker Street, Lexington, VA 24450 — (540) 461-8349 — Mon, Tue, Thu, Fri, Sat 10–6; closed Wed & Sun.
- Wednesday-open stores: Culpeper, Roanoke, Waynesboro, Harrisonburg. Saturday 5 PM close: Culpeper, Roanoke, Waynesboro, Harrisonburg. Every other open day closes at 6 PM.
- Brand name is only "Valley Pawn" — "Dixie Pawn" or "Full Circle Finance" anywhere public is a defect.

## CHECK 1 — SCHEMA
Open https://thevalleypawn.com/?cb=health and with JavaScript collect every <script type="application/ld+json"> block. Confirm these 7 are present and parse as valid JSON: Organization "Valley Pawn"; PawnShop for Culpeper, Waynesboro, Harrisonburg, Lexington, Roanoke; one FAQPage (an extra Yoast block is normal). For each PawnShop block, compare address, telephone and openingHours to the canonical facts above; any mismatch (especially Waynesboro and Harrisonburg Wednesday/Saturday hours, Harrisonburg Suite 22) is a defect. Schema comes from WPCode snippet #738.

## CHECK 2 — LLMS.TXT
Open https://thevalleypawn.com/llms.txt. It must be plain text containing "Valley Pawn" and all five city names, and any hours or addresses in it must match the canonical facts. Flag 404, empty, HTML, or wrong facts. It comes from WPCode snippet #742.

## CHECK 3 — WEBSITE STORE PAGES / FOOTER
On the homepage footer and each store's location page on thevalleypawn.com, compare the shown address, phone and hours to the canonical facts. Flag mismatches only (ignore St vs Street, phone formatting).

## REPORT (outbox only — never call slack_send_message)
Message for #ai-marketing (channel id C0BCEESUANM), plain language, phone-readable:
- All clean: one line "✅ Valley Pawn website AI-search check — schema 7/7 ✅, llms.txt ✅, store facts on the site match ✅"
- Otherwise: a ⚠️ header line, then one bullet per defect with the exact fix (which snippet/page, what it says now, what it should say).
Send it through the outbox:
1. Write the final text to `/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/fleet/outbox/vp-ai-search-health-check-<YYYYMMDD-HHMMSS>.txt`
2. Then write the envelope with the same base name `.json`: `{"channel": "C0BCEESUANM", "file": "<absolute path of that .txt>"}`
3. Stop. Do not verify in Slack and do not post anything else.
If the website checks could not run at all, follow the failure policy instead of posting.

End with <run-summary>schema N/7, llms.txt ok/not, site facts ok/N defects</run-summary>.


---
BEFORE asking Joshua anything or writing to HUMAN_QUEUE.md: read "Life OS/SETTLED.md" (never re-ask what is there) and verify the item live this run. E-signatures are Verdocs ("Vera"); DocuSign is discontinued.
