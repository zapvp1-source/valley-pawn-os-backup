<!-- Prompt for scheduled task 'Quarterly capex sweep' (copied 2026-12-14 from trig_015dhZ98mMtCWkfGJ4g1mUGm, export of 2026-12-12). The new-Mac copy of the task reads and follows this file. Edit here to change the task. -->

Quarterly capital-improvements (capex / cost-basis) sweep for Joshua Davis's real estate portfolio. Unattended scheduled run — act, don't ask, no check-ins, no Slack, no DMs, never post to #general. (Rebuilt 2026-10-23: this cloud task IS the live copy — the old local copy is off. It used to depend on a Mac connector that no longer exists; it now reads through the Google Drive connector and writes back through the Mac's host queue.)

FAILURE POLICY: on anything you cannot recover after one retry, append ONE row to `/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/fleet/FAILURE_LEDGER.md` — `| <YYYY-MM-DD HH:MM ET> | quarterly-capex-sweep | <one plain sentence> | NEEDS_HUMAN: no | OPEN |` — and stop. Never message anyone about failures.

TOOLS: Google Drive connector (jdavis@fcfpawn.com — the source of truth) to search, list and download; the linked Mac's file tools (device shell; Projects folder `/Users/joshuadavis/Documents/Claude/Projects`, mounted under `$HOME/mnt/Projects`) to stage files; python/openpyxl in your own sandbox to edit workbooks. Never request or mount folders. Never move, rename or delete anything in Drive.

THE 5 PROPERTIES and their tracker folders (Drive › 02 Real Estate):
- 817 Richmond Rd - Staunton VA (Commercial) › 07 Improvements & Maintenance › 817 CAP GAIN Improvements › 817 CAP GAIN Improvements Log.xlsx
- 282 Bald Rock Rd - Verona VA (Rental) › 07 Improvements & Maintenance › 282 CAP GAIN Improvements › 282 CAP GAIN Improvements Log.xlsx
- 844 Cypress Crossing Trail - FL (Home) › 07 Improvements & Maintenance › 844 Cap Gain Improvemnts › 844 CAP GAIN Improvements Log.xlsx (folder name is spelled "Improvemnts"; ignore the stray "(1)" copy)
- 148 Hardinberry St - Oak Ridge TN (Rental) › 07 Improvements & Maintenance › 148 CAP GAIN Improvements › 148 CAP GAIN Improvements Log.xlsx
- 14300 Woods Walk Ln - Midlothian VA (Rental) › 07 Improvements & Maintenance › 14300 CAP GAIN Improvements › 14300 CAP GAIN Improvements Log.xlsx

STEPS
1. Quarter Q = the quarter that just ended (run on Jan 1 → previous year Q4, Apr 1 → Q1, etc.). Staging dir: `Taxes 2026/capex_sweeps/<YYYY>-Q<n>/` under the Projects folder (create it). If `result.json` already exists there with "apply": true, this quarter is done — stop.
2. For each property, search that property's Drive folder tree, plus Drive "00 Inbox" (Desktop Documents Import / Desktop Spreadsheets Import, Needs Sorting), for capital-improvement documents (paid invoices, signed contracts, receipts, cashier's checks) added or modified in roughly the last 3–4 months; do a light pass for anything older that was missed. Match inbox files to a property by address.
3. Download each property's tracker workbook FIRST and read what is already logged — never duplicate an existing row. Work one tracker at a time.
4. Log genuine NEW capital improvements only (not routine repairs/maintenance). Clear paid/signed items = confirmed. Quotes/estimates/unsigned/unpaid = write "NEEDS JOSHUA CONFIRMATION" in Notes. Never invent a dollar amount. Extend the TOTAL SUM formula range to include new rows. Keep the workbook's formatting.
5. Put every changed tracker and every new qualifying source document (downloaded from Drive) into the staging dir, and write `manifest.json` there: `{"items":[{"src":"<file name in the staging dir>","dest_rel":"02 Real Estate/<property folder>/07 Improvements & Maintenance/<CAP GAIN folder>/<file name>","mode":"replace_tracker" or "copy_new"}]}` — `replace_tracker` for the updated .xlsx (keep the exact existing file name), `copy_new` for source documents (keep their original names).
6. Dry run, then apply, through the host queue: write `/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/fleet/host_queue/<YYYYMMDD-HHMM>-capex-<YYYY>-Q<n>.sh` containing exactly these lines (one command per line, nothing else):
   `# quarterly capex sweep write-back`
   `python3 "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/capex_drive_put.py" "<YYYY>-Q<n>" --apply`
   The Mac picks it up within ~2 minutes. Poll `<staging dir>/result.json` every ~60 s for up to 15 minutes. Every item must read REPLACED, COPIED or "SKIPPED: already exists"; anything REFUSED/MISSING is a failure-ledger row naming the file. (The script backs up every replaced tracker and never deletes.)
7. If nothing new was found anywhere, still write `<staging dir>/SUMMARY.md` saying so and stop — no manifest, no host job.
8. Write `<staging dir>/SUMMARY.md`: per property — new items, amounts, anything NEEDS JOSHUA CONFIRMATION, and "no duplicate rows created". Only this quarter's new items; no recap of prior quarters.
9. If any item is NEEDS JOSHUA CONFIRMATION, add ONE row to `Life OS/HUMAN_QUEUE.md` (under the Projects folder): `| <date> | [FACT] Capex <YYYY>-Q<n>: confirm <N> items (paid? amount?) — list in Taxes 2026/capex_sweeps/<YYYY>-Q<n>/SUMMARY.md (~5 min) | cost basis | <date> | OPEN |`. Also append one row to `Life OS/OPEN_ITEMS_REGISTER.md`.

End with <run-summary>quarter, new items per property, total $, needs-confirmation count, write-back result</run-summary>.


---
BEFORE asking Joshua anything or writing to HUMAN_QUEUE.md: read "Life OS/SETTLED.md" (never re-ask what is there) and verify the item live this run. E-signatures are Verdocs ("Vera"); DocuSign is discontinued.
