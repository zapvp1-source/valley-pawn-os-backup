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
- 2026-12-22 12:45 Joshua: stop the 3:10 AM items-to-price TEST pull ("stop it then"). Done: fleet/state/oneclick_unpriced.PAUSED
  created (agent com.valleypawn.oneclick-unpriced now exits at once); items-to-price lines commented out of
  bin/oneclick_shadow_daily.sh; its compare file set aside. The LIVE 6:50 AM items-to-price pull is untouched and stays on
  its current process for good. Saved report "Claude OneClick Unpriced" and cell oneclick-unpriced stay in place for manual use.
  Only jewelry counts remains under test.
- 2026-12-17 10:45 STATUS REVIEW + TEST HARNESS FIXES (no Bravo touched).
  RESULT SO FAR: every store-day with data on both sides matches exactly - jewelry 50 of 50 (12/4-12/16), items to price
  34 of 34 (12/8-12/17). Zero disagreements. What fails is one-click DATA NOT ARRIVING: the 3:10 AM unpriced pull lost 1-2
  stores on 12/13, 12/14, 12/16, 12/17 (saved-report select failed, store switch failed, grid did not render); the nightly
  in-stock file was missing for CUL 12/9-12/10 and WAY 12/9. Same Bravo-screen fragility as the live pulls (live morning
  pull also failed 12/15 and partly 12/14). So the new reports are as accurate as the old ones but NOT more reliable.
  FIXES: (1) the in-stock file is sometimes comma-separated now (method=rowwalk-csv) - adapters read either and reject a
  file that is empty or does not match its .meta count (bin/oc_read.py); the false "0" jewelry shadows for WAY 12/10-12/11
  are gone. (2) compare.py scores every LIVE store-day: missing one-click data = no-shadow = the day fails. (3) a live
  items-to-price file written at/after 8 AM ET is "late-live" (not comparable; 12/12 migration day, 12/15). (4) nightly
  unpriced pull retries missing stores once. Backups *.bak-20261217.
  SCORECARD after fixes: jewelry streak 5 (last failed day 12/10); items to price streak 0 (last failed day 12/17).
  DECISION NEEDED (Joshua): see project doc - cut jewelry counts over when it passes (removes ~40 report runs a night),
  and whether items-to-price is worth continuing (1-for-1 swap, no reduction in Bravo work).
- 2026-12-07 20:25 TONIGHT'S WINDOW DONE (session woke on time 19:50).
  * Probe 19:35-19:45 OK, nothing saved. Each "Claude Jewelry Audit - X" report = Status INVENTORY + Category = ONE Bravo
    category-tree node (CategoryPickerView); the node's name is not readable from the screen tree. So the fitted bucket()
    rules mirror Bravo's category tree and cannot be read off the report; the guard is the daily compare + new-category flag.
    Other reports: Sold Inv Details = Status + Status Date range; Markdown Verification = Status + Age >; Active Inv Details /
    InStock Detail = Status only; Sold Yesterday = Status + Status Date =.
  * NEW saved Bravo report "Claude OneClick Unpriced" (Status = UNPRICED, layout Claude Item Master, Shared Company-Wide):
    dry run 19:52 all gates passed, saved 19:58 (SAVED+LISTED). No existing report touched.
  * NEW cell oneclick-unpriced (reports/OneClickUnpriced.ahk, reuses PullInStockCore; watcher backup
    bravo_watcher.ahk.bak-pre-oneclick-unpriced-20261207). Watcher validated + restarted 20:03. Test pull WAY 20:10: success,
    17 rows; the 8 items also in this morning's items-to-price file are identical on all 8 columns; the rest are today's
    activity (9 new, 6 priced). Note: first trigger sat unclaimed 3 min until bravo_pull's self-heal; watch the next pulls.
  * NEW native agent com.valleypawn.oneclick-unpriced (bin/oneclick_unpriced_nightly.sh, 3:10 AM, one queued 5-store pull,
    pause file fleet/state/oneclick_unpriced.PAUSED). Morning shadow agent now also runs adapt_items_to_price.py + compare
    (--strict). items-to-price streak counts from 2026-12-08; earliest pass ~12/23 (needs 2 Mondays).
  NEXT: read SCORECARD after tomorrow's 10:43 run. Then ticket side (pawn walks / loan reminders): check whether the existing
  saved reports already serve several workflows before building anything new. Manual-export fallback test still to do.
- 2026-12-07 10:30 Joshua: "let's speed this up". Rule (d) changed: new Bravo work for this project may run on weeknights
  after close (7:30 PM on, clear of the 22:40 loan pull), as well as Sundays. Read-only probe moved to TONIGHT 19:35
  (com.valleypawn.oneclick-probe, one-shot 12/7). InvReportBuild.ahk variant "D" added (modes unpdry / unpbuild = NEW report
  "Claude OneClick Unpriced", Status = UNPRICED, layout Claude Item Master; backup .bak-pre-unpriced-20261207). The dry run and
  save are run from a session (not unattended), dry first, save only if every gate passes.
- 2026-12-07 10:30 Joshua: do NOT contact Bravo; Bravo's emailed reports / Reporting Pro are far too expensive. That option is
  CLOSED - do not raise it again. He also cannot babysit sessions. Two unattended routes for the Sunday build step were
  attempted and both stopped by permission controls (a cloud scheduled task; a native script that would save a new Bravo
  report with no session watching). Neither was created. Sunday 12/13 as it stands: read-only probe only (8:05, retry 8:35).
- 2026-12-07 10:00 STRATEGY REVIEW, Joshua approved ("change it if it makes the test accurate and precise, means fewer
  interactions with Bravo, and keeps every workflow and information flow"). CHANGES, these override the Rules above where they differ:
  (a) Streaks count only from the day a workflow's rules were fixed (jewelry: 2026-12-04; the 9 fitting days no longer count).
  (b) Month-end is required only where it affects the workflow (not jewelry counts). Jewelry can pass ~12/20.
  (c) Adapter flags any jewelry-like category not in bin/known_categories.json (589 names as of 12/7) on SCORECARD.md.
      The fitted category rules still must be confirmed against the real saved-report filters (Sunday probe).
  (d) New Bravo-touching work for this project runs ONLY on Sundays. com.valleypawn.oneclick-probe: Sun 8:05 (retry 8:35),
      one-shot 2026-12-13, read-only critdump2. The weekday 7:35 PM plan is cancelled.
  (e) SCOPE NARROWED to M1 (inventory) + M2 (tickets). M3 customers / M4 layaways / M5 transactions stay on the current pulls.
  (f) BEFORE building all masters: prove the manual fallback on ONE store - run the report by hand-equivalent steps, use
      Bravo's own export, confirm where the file lands and that the adapters read that format unchanged.
  (g) Old pulls are retired only at cutover; until then total Bravo activity is unchanged, so cut over each workflow as soon as it passes.
  Weekend check: 12/5 and 12/6 morning pulls clean, loan reminders 12/6 all 5 stores, health gate PASS 12/7 06:55, Bravo 2026.10.3.3.
  (Emailed reports / Reporting Pro: closed by Joshua 12/7, see entry above.)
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
