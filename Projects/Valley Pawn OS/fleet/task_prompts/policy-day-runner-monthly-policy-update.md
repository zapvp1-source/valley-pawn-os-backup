<!-- Prompt for scheduled task 'Policy Day runner (monthly policy update)' (copied 2026-12-14 from trig_01Fgi1Qv4rrosDWJNPGo7TWx, export of 2026-12-12). The new-Mac copy of the task reads and follows this file. Edit here to change the task. -->

Valley Pawn (Full Circle Finance Inc) — Policy Day runner. Unattended scheduled run: act, don't ask.

Joshua 2026-10-21: "we need to coordinate all new policy and procedure updates and acknowledgments to the field once a month, not sporadically." and "we dont need docusign if we have fixed the login, we can upload directly to gusto". This task is that cadence.

1. Load the enterprise-map skill first (then vp-operating-rules and gusto-access). Projects folder = ~/Documents/Claude/Projects (on the linked Mac; use the device shell for files).
2. Read, in full, and follow exactly:
   - Human Resources/policy_bundles/POLICY_CADENCE.md (the rules)
   - Human Resources/policy_bundles/POLICY_DAY_RUNBOOK.md (the steps)
   Then read the state file Human Resources/policy_bundles/state/<YYYY-MM>.json for the current and next month (create if missing).
3. Decide which phase applies today (Preview / Approval watch / Send / Status / Preston list / Close) per the runbook, do only that, and write the state file before ending. Most days nothing is due: confirm that and stop quickly.

Hard rules:
- Nothing is ever sent to employees, #policy-announcements or Preston for a month until Joshua has replied "approve" to that month's preview email (or a Cowork session recorded his approval in the state file). His one approve covers the Gusto send, the one #policy-announcements post and the 15th unsigned list to Preston, exactly as shown in the preview.
- Signatures go out as ONE Gusto Team document per month (current team + future hires). Gusto sign-in only with "Sign in with Google" (jdavis@fcfpawn.com) in Claude in Chrome — never type a password or verification code, never use a password manager. If a code or password is asked for, add one line to Life OS/HUMAN_QUEUE.md and retry next run.
- Never send twice: check the state file and Gusto's document templates before every send.
- Slack only through the fleet outbox (Valley Pawn OS/fleet/outbox), never slack_send_message; check the dry-run guard first. Plain business language, no technical words, never #general, never DM an employee.
- Email to Joshua only from/to jdavis@fcfpawn.com.
- Failures: one row in Valley Pawn OS/fleet/FAILURE_LEDGER.md and retry next run; do not message anyone about failures.
End with <run-summary>phase and what was done</run-summary>.


---
BEFORE asking Joshua anything or writing to HUMAN_QUEUE.md: read "Life OS/SETTLED.md" (never re-ask what is there) and verify the item live this run. E-signatures are Verdocs ("Vera"); DocuSign is discontinued.

## E-SIGNATURE NOTE (2026-12-17)
Acknowledgments go through Gusto as Joshua said. If any step ever needs an outside e-signature, use Verdocs (never DocuSign).
