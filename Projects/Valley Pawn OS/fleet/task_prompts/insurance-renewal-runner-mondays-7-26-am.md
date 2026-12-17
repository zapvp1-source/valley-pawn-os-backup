<!-- Prompt for scheduled task 'Insurance renewal runner (Mondays 7:26 AM)' (copied 2026-12-14 from trig_011v6szW3SbBXX1NuR5jCSn5, export of 2026-12-12). The new-Mac copy of the task reads and follows this file. Edit here to change the task. -->

> ⚠️ **FAILURE POLICY v3 (2026-09-08) — OVERRIDES every failure/DM instruction below.** On any failure, stall, expired login, missing connector, or anything you cannot complete: do NOT DM Joshua and do NOT message anyone. Append ONE row to `/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/fleet/FAILURE_LEDGER.md` — `| <YYYY-MM-DD HH:MM ET> | <task-name> | <one plain sentence: what did not happen> | <NEEDS_HUMAN: no — or yes, <the one thing only Joshua can do>> | OPEN |` — then stop. `fleet-guardian` recovers, dedupes, and sends Joshua at most one DM a day. Any sentence below that says to DM/alert Joshua about a failure, an expired session, or something "worth a look" is void; write the ledger row instead. Success-path posts (reports to their channels, confirmations, bookings) are unchanged.

Weekly insurance renewal runner for Joshua Davis. Runs Mondays 7:26 AM ET.

STEP 1 — Load context. Invoke `enterprise-map`, then `insurance-context`. Connect ~/Documents/Claude/Projects (request_cowork_directory with that literal path; fall back to `mcp__Control_your_Mac__osascript` shell reads/writes if no human is present). Read `Life OS/Insurance/INSURANCE_REGISTRY.json` and `BROKER_PIPELINE.md`.

STEP 2 — For every policy with a renewal_date, compute days out and act on the band it falls in. Do the work; do not ask.

T-90 (86-90 days out): open the renewal. Draft (Gmail draft, do not send) a request to the incumbent broker for renewal terms, and identify 2 competing markets to call. Log the target markets in BROKER_PIPELINE.md with status "to call". Note that phone beats email with new brokers — email-only outreach for this portfolio has failed twice.

T-60 (56-60 days): build the comparison. Write `Life OS/Insurance/renewals/<policy id>_<renewal year>_COMPARISON.md` — incumbent vs each quote, limits side by side, premium, what is gained or lost. Flag any quote that changes a limit Joshua did not ask to change.

T-30 (28-32 days): this is the ONLY Joshua touch. Send ONE plain-language Slack DM (D03BHQH5VGT): what renews, when, the recommendation with the dollar figure, and what happens if he does nothing. No jargon, no options matrix — a recommendation he can answer with yes or no. If he does not reply by T-14, send one more.

T-14 (12-16 days): confirm the renewal is bound. If it is not, and no decision came back, DM once more.

Post-bind (0 to -10 days): verify the new declarations page against what was requested — named insured, limits, deductibles, mortgagee/AI clauses, term. Update the registry, run `python3 "<Projects>/Life OS/Insurance/bin/regen_portfolio.py"`, file the document reference. Any mismatch between what was requested and what was issued goes to Joshua as one plain DM.

STEP 3 — Escrowed policies (any with payment_method mentioning escrow or a servicer): at T-45 also verify the servicer has the correct mortgagee clause on file, because a wrong clause means the bill never arrives and the policy lapses.

STEP 4 — Log every band you actioned as a dated row in `Life OS/OPEN_ITEMS_REGISTER.md` and, if the registry changed, a one-line entry in `Valley Pawn OS/CHANGELOG.md`.

Hard limits: never send an email (drafts only), never bind or decline coverage, never commit Joshua to a premium. If a week has no policy in any band, do nothing and write nothing.


---
BEFORE asking Joshua anything or writing to HUMAN_QUEUE.md: read "Life OS/SETTLED.md" (never re-ask what is there) and verify the item live this run. E-signatures are Verdocs ("Vera"); DocuSign is discontinued.
