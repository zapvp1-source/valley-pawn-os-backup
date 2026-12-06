# One-click close-out packet — plan and test rules (started 2026-12-04)

Joshua, 2026-12-04: move to a one-click export, but prove it first. Run it alongside the current process across
every live workflow, compare the results, and switch over only after they match. Nothing that works today changes
until then.

## Why
Bravo has no API and the data lives on Bravo's servers (vendor confirmed in writing; see ../PLAN.md). If Bravo ever
blocked the screen automation, ~30 live workflows would stop. A small packet of saved reports that a manager can run
at close (or the robot runs nightly) gives one input set for everything, whoever produces it.

## Shape (Bravo limit: one saved report = one module, so "one click" = one click per module report)
| Master | Bravo module | Replaces (live cells) |
|---|---|---|
| M1 Inventory Master | Inventory > Custom Reports, layout "Claude Item Master" (exists, 31 cols) | instock-detail/all, items-to-price, sold-discount-detail, sold-today-all, markdown-verification, jewelry-case-counts-v3, aged-inventory-summary (derived) |
| M2 Ticket Master | Loans/Buys > Custom Reports, FDP + Associate + Ticket Kind + Create Date | intake-detail, loan-reminders, loans-75-days-past-due, loans75-detail/gridread, fpd-cohort, forfeiture-winback(+comparison) |
| M3 Customer Master | Customers > Custom Reports | reminder-phones, chekkit-invites(-range), chekkit-inactives, birthday list |
| M4 Layaway Master | Layaways > Custom Reports | layaways (badge counts), layaway-detail |
| M5 Transaction Master | Void/View Transactions > Custom Reports | nics-transfers, (discount per line if M1 lacks it) |
| Closing reports, unchanged | built-in | end-of-month, end-of-day, safe-register-journal, post-to-accounting-gl/post, credit-balance/journal, employee-activity(-range), transfers, scrap-refining-gold |
Closing reports are already one report each; they stay as they are and are listed in the staff packet as-is.
Admin cells (employee-status, store-hours, scrap closeout) write to Bravo; out of scope.

## Rules
1. Additive only. New saved reports / handlers / cells with new names. No existing saved report, layout, handler,
   cell, agent or consumer is edited during the test.
2. Shadow only. Adapters (one_click/bin/adapt_<cell>.py) rebuild each live cell's exact file from the masters into
   one_click/shadow/. No consumer reads shadow files.
3. Compare nightly (one_click/bin/compare.py): per workflow, per store — row count, key set, and every column the
   consumer reads; money totals to the cent. Results: one_click/compare/<date>.json + SCORECARD.md.
4. Pass bar per workflow: 14 consecutive store-days all matching, including 2 Mondays and the Dec 31/Jan 1 month end.
   A known, explained difference (e.g. pulled at a different minute) must be fixed in the adapter, not waived.
5. Cutover per workflow, only after it passes: the consumer's input path switches by a flag file; the old pull keeps
   running for 14 more days as rollback, then is retired. CHANGELOG line for each.
6. Scheduling: masters run on the trigger queue at night outside 22:40-00:30, 01:45-03:40, 04:40-07:30 and never in
   the Monday 05:30 window. Probes/builds: after close or Sunday. Contention check before any direct Bravo drive.
7. Staff fallback: once all pass, one page (STORE_CLOSEOUT.md): run M1-M5 + the closing reports, Save to the shared
   folder. Same files, same adapters.

## Status log (newest first)
- 2026-12-04 20:50 JEWELRY COUNTS SHADOW PROVEN on history: adapter rules solved from 10 days of live data (Charms = Gold/Silver
  Charm only; charm bracelets count as Bracelets; generic "Bracelet", "Pin/Brooch", singular "Earring" excluded; "<Lady's|Gent's|
  Unisex> ... Solitaire/Cluster" = Rings; "Gold Rosary" = Necklaces). 38/38 store-days match exactly. The 22 live "error" cells
  (HAR/LEX/WAY Charms/Brooches) are categories with 0 items: the live pull cannot read an empty grid; the shadow reports 0.
  NATIVE AGENT com.valleypawn.oneclick-shadow installed (Valley Pawn OS/bin/oneclick_shadow_daily.sh, daily 10:43, read-only, no
  Bravo): adapters -> compare -> SCORECARD.md. First run 20:33 OK.
- 2026-12-04 19:35-20:30 Bravo probe (WAY, read-only, InvReportBuild.ahk new modes critdump/critdump2/closechrome; backup
  InvReportBuild.ahk.bak-pre-critdump-20261204). FOUND: Inventory criteria operator menu = Equals / NotEquals / In / IsEmpty /
  IsNotEmpty -> "Status In (INVENTORY, UNPRICED, ...)" works, so M1 = M1a "Status In (INVENTORY, UNPRICED)" + M1b "Status Date =
  yesterday, any status", both on the existing 31-col "Claude Item Master" layout. Saved-report selection did NOT commit for any
  report this run (a Bravo ClickOnce update 2026.10.2.1 -> 2026.10.3.3 was in flight). A coordinate click fallback hit Bravo's
  in-app "Refer a Friend" promo and opened Chrome/Store in the VM; cleaned up (closechrome) and Bravo restored by the health gate
  (PASS 20:28, CUL dashboard, watcher restarted). Coordinate-click path REMOVED from critdump. Lesson: no coordinate clicks in probes;
  Bravo now shows in-app promos that can sit over controls (watch the jewelry lean-select, which also clicks by coordinates).
- NEXT (Sat 12/5 after close): confirm Bravo 2026.10.3.3 stable via tonight's 22:40/04:40 loan pulls; rerun critdump2 (no
  coordinate clicks) for the Inventory saved-report criteria; then M1a/M1b dry build (InvReportBuild invdry pattern) and, if every
  gate passes, save. Then shadow adapters for items-to-price, sold-discount-detail, markdown-verification from M1.
- 2026-12-04 10:55 First shadow test: jewelry-case-counts rebuilt from the nightly in-stock list (bin/adapt_jewelry_case_counts.py,
  bin/compare.py). 11/24-12/03, 38 store-days with a live file: 15 match exactly (all of LEX/HAR; Rings/Pendants/Earrings/
  Chains everywhere). Remaining DIFFs are category boundaries only (Charm Bracelet in Bracelets vs Charms, Pin/Brooch,
  1-item Necklace/Bracelet/Ring edges at WAY/ROA/CUL). Do NOT tune by guessing: tonight dump the 8 jewelry saved reports'
  category lists and copy them into bucket(). Bonus: live pull returned errors for LEX Charms/Brooches on 12/03; the
  shadow has those numbers.
- 2026-12-04 10:30 Inventory of live cells done (30 cells, consumers mapped). Found: nightly in-stock report is
  Status=INVENTORY only, so M1 needs unpriced + status-changed items too. Next: read-only probe tonight after close
  of the Inventory/Loans/Customers/Layaways/Transactions criteria editors (multi-value Status? OR? row cap), and dump
  criteria of every live saved report (Claude Sold Inv Details, Claude Markdown Verification, jewelry, Chekkit
  Invites 2, Chekkit Inactives, Claude Loan Reminders, 75 Days Past Due, Claude First Payment Default, Claude
  Forfeiture Winback, Claude Pawn Walks) so the masters are built to cover them exactly.
