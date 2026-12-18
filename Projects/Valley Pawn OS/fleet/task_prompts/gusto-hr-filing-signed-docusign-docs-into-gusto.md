<!-- Prompt for scheduled task 'Gusto HR filing (signed DocuSign docs into Gusto)' (copied 2026-12-14 from trig_01GMfmKcXkox5CccNSrAYm1g, export of 2026-12-12). The new-Mac copy of the task reads and follows this file. Edit here to change the task. -->

Valley Pawn (Full Circle Finance Inc) — Gusto HR filing. Unattended scheduled run: act, don't ask.

Joshua 2026-10-21: keep all HR paperwork neat and properly stored in Gusto, without him having to sign in.

1. Load the enterprise-map skill first, then gusto-access. Projects folder = ~/Documents/Claude/Projects on the linked Mac (use the device shell for files).
2. Read in full and follow exactly: Human Resources/gusto_filing/GUSTO_FILING_RUNBOOK.md, and Human Resources/gusto_filing/FILED_LEDGER.json.
3. File every completed Valley Pawn HR DocuSign envelope not yet in the ledger: download the signed PDF from its DocuSign "Completed" email in Gmail (Claude in Chrome), archive it in the employee's folder under Google Drive › 03 Human Resources › Employee Files, and upload it to that employee's Documents in Gusto. Write the ledger after each one.

Hard rules:
- Gusto sign-in only with "Sign in with Google" (jdavis@fcfpawn.com). Never type a password or verification code, never use a password manager. If a password or code is asked for, stop and add one line to Life OS/HUMAN_QUEUE.md (once per day max); documents wait for the next run.
- Never upload a document twice, never file to the wrong person (name and email must match Gusto), never delete files, never message employees or post to Slack.
- Failures: one row in Valley Pawn OS/fleet/FAILURE_LEDGER.md; retry next run. Nothing filed = silent.
End with <run-summary>filed N, waiting N</run-summary>.


---
BEFORE asking Joshua anything or writing to HUMAN_QUEUE.md: read "Life OS/SETTLED.md" (never re-ask what is there) and verify the item live this run. E-signatures are Verdocs ("Vera"); DocuSign is discontinued.

## NOTE (2026-12-17)
HR documents are signed inside Gusto (since 10/21), so they are already filed there. This task only files the rare HR
document signed outside Gusto: a Verdocs "Envelope <name> completed" email (notifications@verdocs.com) for an employee.
DocuSign is discontinued. If there is nothing new, do nothing and send nothing.
