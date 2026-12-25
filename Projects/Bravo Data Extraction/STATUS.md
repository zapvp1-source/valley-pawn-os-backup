# Jewelry On-Hand Nightly Pull — Run Records

## 2026-09-27 (Sunday, catch-up run for missed Sat 9/26 nightly) — jewelry-onhand-catchup

**Run window:** ~8:12 AM – 10:42 AM ET

**Why this ran:** Sat 9/26 8:30 PM nightly run apparently only partially completed (CUL, HAR, WAY CSVs present; LEX, ROA missing). Catch-up fired the next morning before 9:30 AM per its self-heal design (Bravo on-hand doesn't change 6PM-10AM close).

**Contention check:** an unrelated task (`morning-pull-retry`) was actively driving Bravo (sold-discount-detail + items-to-price, all 5 stores) from 7:41-8:08 AM. Waited for it to reach `triggers/processed/` (confirmed success 08:08:40) before dropping any jewelry trigger.

**Bravo pull (system on-hand, 8 categories x 5 stores, date=2026-09-26):**
- CUL: already on disk from the 9/26 run, 8/8 categories ok.
- HAR: already on disk, 7/8 ok — Charms empty/error, matches 2026-09-24 baseline (also error that day) → treated as 0.
- WAY: already on disk, 7/8 ok — Charms empty/error, matches 2026-09-24 baseline (also error that day) → treated as 0.
- LEX: fresh pull dropped 08:12 ET (jewelry-onhand-2026-09-26-catchup-LEX). Rings=290, Bracelets=36, Pendants=52 all read clean. Charms FAILED after 2 full retry cycles (~08:21-08:42) — consistent with 2026-09-25 baseline (also error) → would treat as 0. Brooches then hung mid-read ("no STABLE row total after 120s") at 08:45:56 and the trigger never advanced again — sat claimed with zero log activity through 10:40+ ET. Ran bravo_unwedge.sh (closed stray terminals) and bravo_health_watchdog.sh (health gate PASS on CUL both times) via the host queue — neither resumed the stuck trigger. No CSV was ever written for LEX. **Incomplete — Chains/Necklaces/Earrings never attempted.**
- ROA: fresh trigger queued 08:12 ET behind LEX (per one-trigger-per-store watcher ordering) — never got a turn since LEX never released. No pull attempted, no CSV.

**PM count sheets (#end-of-day):** NOT READ. Both claude-in-chrome and the built-in browser pane refused app.slack.com access in this unattended session (no person present to approve the site). No fallback exists for reading image-based count sheets without a browser.

**Outcome:** Per the Bravo-side-failure / all-or-nothing rule, held the ENTIRE post — nothing published to #jewlery-counts, no manager DMs sent. Logged to FAILURE_LEDGER.md (2026-09-27 10:42 ET row) — this is the same LEX/ROA Bravo-wedge pattern seen on the 9/25 and 9/26 night runs (three nights running now), needs a real VM/Bravo restart, not just the host-queue self-heal scripts.

---

## 2026-08-17 (Monday) — jewelry-onhand-nightly-pull

**Run window:** ~6:12 PM – 11:09 PM ET (extended by CUL combo-select flakiness; no manual intervention per task rules — retry logic ran on its own)

**Bravo pull (system on-hand, 8 categories x 5 stores):**
- CUL: success, 8/8 categories
- HAR: partial — Charms returned no rows (empty-category error, not a false zero). Cross-checked against 2026-08-15 CSV, Charms was also empty that day. Treated as 0 in tonight's table per the empty-category rule.
- LEX: partial — Brooches returned no rows (empty-category error). Cross-checked against 2026-08-15 CSV, Brooches was also empty. Treated as 0 in tonight's table per the empty-category rule.
- ROA: success, 8/8 categories
- WAY: success, 8/8 categories

**PM count sheets (#end-of-day):**
- CUL (Sandi, 6:12 PM): read and sum-verified against written total (1461). Match.
- HAR (Walker Tapley, 6:19 PM): read and sum-verified against written total (796). Match.
- ROA (Benjie Moore, 6:35 PM): read and sum-verified against written total (1089). Match.
- WAY (Chadd, 6:24 PM): individual category digits re-zoomed and confirmed unambiguous (378/42/66/51/66), but they do NOT sum to the sheet's own written total (563 written vs 603 actual sum). Treated as a manager arithmetic error, not a misread — used the individual digits, not the written total.
- LEX: **no PM count sheet posted to #end-of-day at any point tonight** (channel searched in full through 11:09 PM). Excluded from tonight's variance table — no data guessed or assumed. Bravo's expected-side numbers for LEX were pulled successfully and are on disk (2026-08-17_LEX_jewelry-case-counts.csv) for whenever/if a sheet shows up.

**Variance table:** posted to #jewlery-counts at 2026-08-17 ~11:10 PM ET. https://valleypawnworkspace.slack.com/archives/C0BM9NHGTT4/p1787022631315899

Store totals (Expected/Counted/Variance):
- CUL: 1462 / 1461 / -1
- HAR: 797 / 796 / -1
- ROA: 1088 / 1089 / +1
- WAY: 565 / 603 / +38 (driven almost entirely by Rings: 339 expected vs 378 counted)
- LEX: not compared — sheet missing

**Anomalies flagged / DM sent to Joshua (D03BHQH5VGT):**
1. WAY Rings +39 over expected (339 vs 378) — WAY's own count sheet doesn't even sum to its written total, points to a manager count/math issue at WAY rather than a Bravo pull error. Needs a look.
2. LEX PM sheet never posted tonight — flagged so it doesn't silently fall through the cracks.
3. HAR Charms / LEX Brooches empty-category-treated-as-zero noted per standing rule.

**Guardrails followed:** no manual Bravo UI interaction (let CUL's retry/fallback logic run on its own even though one category took ~35-50 min), no folder-access request needed (bash/file tools sufficed), no false zeros reported (empty categories cross-checked against prior day before being treated as 0), no partial/guessed post for LEX.

## 2026-08-21 (Friday) — 8/20 CATCH-UP eval + hardening

- Nightly task did NOT run 8/18, 8/19, 8/20: app was closed at 8:30 PM those nights (scheduler only fires while app is open). Task config itself verified healthy (enabled, cron, model pin).
- 8/20 catch-up executed manually Fri AM inside freeze window: all 5 stores pulled (CUL clean 10 min/store — no combo flakiness this time). HAR Charms + LEX Brooches empty (0, consistent w/ 8/15+8/17). WAY Charms errored (was 1 on 8/17) — WAY Pendants expected carried as 66-67 (±1).
- All 5 PM sheets read + sum-verified. Table posted to #jewlery-counts (CATCH-UP labeled).
- RESOLVED: WAY Monday +39 Rings anomaly = manager digit error (wrote 378, Bravo+Thursday sheet both say ~338/339).
- 8/18 + 8/19 nights unrecoverable (on-hand is live-state).
- LESSON: Chrome freezes while Parallels VM is pulling — never run Chrome + VM pulls concurrently. Sequencing rule codified in new catch-up task.
- HARDENING SHIPPED: (1) jewelry-pull-watchdog 9:15 AM Tue-Sun (haiku) — DMs Joshua if last night missing; (2) jewelry-onhand-catchup 7:45 AM Tue-Sun (sonnet) — auto-reruns a missed night inside the freeze window and posts the table. Count is now self-healing: miss at 8:30 PM -> auto-rerun 7:45 AM -> alert 9:15 AM only if both failed.

## 2026-08-22 07:30 — jewelry-onhand-catchup (Friday 8/21 CATCH-UP)
Nightly run partially completed (CUL, ROA only, both with a store-switch/read failure). Catch-up self-healed: pulled HAR, LEX, WAY fresh this morning inside freeze window (before 10 AM), then discovered CUL and ROA's overnight 2026-08-21 CSVs had corrupted category reads despite passing BoxReportName verification (CUL: Pendants 1336 vs 10-day trend ~250, Earrings 60 vs ~165, Necklaces 2 vs ~98; ROA: Bracelets 2 vs ~125-130) — re-pulled both fresh this morning, all 8/8 categories succeeded and matched historical trend + PM sheets closely.

Per-store final (Expected from Bravo / Counted from PM sheet, remapped PENDANTS=Pendants+Charms+Brooches, NECKLACES=Chains+Necklaces):
- CUL: Rings 631/631, Bracelets 123/122, Earrings 166/166, Pendants 296/296, Necklaces 211/211 — Total 1427/1426 (-1)
- HAR: Rings 453/455, Bracelets 49/49, Earrings 48/48, Pendants 121/118, Necklaces 121/134 — Total 792/804 (+12). Necklaces +13 over-variance flagged to Joshua via DM.
- LEX: Rings 277/278, Bracelets 37/38, Earrings 51/49, Pendants 54/52, Necklaces 46/46 — Total 465/463 (-2)
- ROA: Rings 559/559, Bracelets 129/129, Earrings 90/90, Pendants 156/155, Necklaces 163/165 — Total 1097/1098 (+1)
- WAY: Rings 339/338, Bracelets 42/42, Earrings 52/51, Pendants 66/66, Necklaces 66/67 — Total 565/564 (-1)

Empty-category treated as 0 (confirmed against prior-day CSV per rule): HAR Charms, LEX Brooches, WAY Charms.
Both sides confirmed inside the 6 PM-10 AM freeze window. No repeating variance pattern flagged beyond the HAR Necklaces note above; all other variances are small and in the expected scope-noise direction.
Posted to #jewlery-counts. DM sent to Joshua re: HAR Necklaces over-variance and the CUL/ROA bad-read self-heal.

## 2026-08-26 07:47 — jewelry-onhand-catchup (Tuesday 8/25 check)
Nightly 8:30 PM pull for 2026-08-25 confirmed successful — all 5 store jewelry-case-counts CSVs present (CUL, HAR, LEX, ROA, WAY) at pull time 07:47. Per catch-up Step 0.3, ended silently: no re-pull needed, no Slack post, no PM sheet cross-check performed.

## 2026-08-27 07:47 CATCH-UP CHECK
Yesterday: Wednesday 2026-08-26 (CUL-only per open-stores gate). CUL CSV present, all 8 rows status=ok. Nightly run complete — no catch-up action needed, nothing posted.
[2026-08-29 09:xx] jewelry-onhand-catchup: SKIPPED — 2026-08-28 nightly pull CSVs present for all 5 stores (CUL/HAR/LEX/ROA/WAY). No action needed.

## 2026-09-02 07:46-09:35 — Jewelry Onhand CATCH-UP for 2026-09-01 (Tuesday)
Trigger: nightly jewelry-onhand-nightly-pull did not run for 2026-09-01 (no CSVs found this morning) — catch-up self-heal executed before 9:30 AM freeze-window cutoff.
Open stores (Tue): CUL, HAR, LEX, ROA, WAY — all 5 completed.
Bravo pull (freeze-window Expected, this morning): CUL success 8/8. HAR partial 7/8 (Charms error — confirmed empty, matches prior-day 8/31, 8/28, 8/27, 8/25 CSVs, treated as 0). LEX partial 7/8 (Brooches error — confirmed empty, matches prior-day CSVs, treated as 0). ROA success 8/8. WAY partial 7/8 (Charms error — confirmed empty vs prior 4 days of CSVs incl 8/31, treated as 0; note: WAY Charms had a real positive count on 8/15 per prior list but has been error/0 consistently since 8/25-8/31, superseding that entry).
PM count sheets read from #end-of-day (Chrome vision pass), all 5 sum-verified against each sheet own written Totals line.
Per-store totals: CUL Expected 1425 / Counted 1424 (-1). HAR Expected 785 / Counted 793 (+8). LEX Expected 465 / Counted 467 (+2). ROA Expected 1092 / Counted 1093 (+1). WAY Expected 572 / Counted 571 (-1).
No anomalous OVER variance at category level beyond normal case-count-vs-system-scope noise (largest single-category delta: HAR Rings +4, HAR Necklaces +4). No DM sent to Joshua - clean night.
Posted Expected/Counted/Variance table to #jewlery-counts (C0BM9NHGTT4).
No repeating variance pattern flagged; HAR small positive Rings/Necklaces delta this run is a one-night reading, not an established pattern - watch next few nights if it recurs.

## 2026-09-03 07:47 CATCH-UP CHECK
Yesterday: Wednesday 2026-09-02 (CUL-only per open-stores gate). CUL CSV present, all 8 rows status=ok (Rings 631, Bracelets 123, Pendants 247, Charms 27, Brooches 21, Earrings 169, Chains 108, Necklaces 98). Nightly run complete — no catch-up action needed, nothing posted.

## 2026-09-11 09:48 ET — jewelry-onhand-catchup run (for 2026-09-10, Thursday)
Nightly jewelry-onhand-nightly-pull did not produce 2026-09-10 CSVs (no run found for that date) — catch-up pull fired this morning inside the 6PM-10AM freeze window (started 07:49 ET, well before the 09:30 cutoff).

Bravo pull (Expected, on-hand this morning, reflects 9/10 close): all 5 open stores (CUL, HAR, LEX, ROA, WAY — Thursday is a full-open day) completed via jewelry-case-counts-v2. Combo-select flakiness caused retries at CUL Rings, LEX Chains, ROA Chains (all recovered via the handler's own retry/GUID-probe/outer-retry ladder — no manual intervention). Confirmed-empty-category reads: HAR Charms, LEX Brooches, WAY Charms — each cross-checked against the most recent prior-day CSV (2026-09-08), which also showed error/empty for the same store+category, so treated as 0 per the no-false-zeros rule.

PM count sheets read via Chrome from #end-of-day (C03C7HV8L48), 2026-09-10 date block on each store's sheet, sum-verified against each sheet's own written TOTALS line.

Per-store Total (Expected/Counted/Variance): CUL 1458/1457/-1, HAR 785/791/+6, LEX 471/473/+2, ROA 1126/1126/0, WAY 573/572/-1. All variances small and within normal scope-noise range (Bravo counts case+safe+back-stock+bins vs sheet's display case only) — no anomalous OVER variance, no DM sent to Joshua.

Posted Expected/Counted/Variance table to #jewlery-counts (C0BM9NHGTT4): https://valleypawnworkspace.slack.com/archives/C0BM9NHGTT4/p1789134489387119

No variance repeats a prior night's pattern in a way that suggests a process/data problem (single-night figures, not compared multi-night here — see nightly runs for trend).

## 2026-09-21 23:50 ET — jewelry-onhand-nightly-pull

Monday — all 5 stores open (Culpeper + HAR/LEX/ROA/WAY). Freeze window (6PM close → 10AM reopen) confirmed on both sides: Bravo pulled between 21:06-23:47 ET tonight (within window), PM count sheets photographed by managers 18:08-18:37 ET tonight (also within window, before close-adjacent freeze).

Host-access note: `mcp__Control_your_Mac__osascript` is confirmed permanently gone from this session class (per CHANGELOG 2026-09-20). Ran entirely via the host job queue (`bravo_pull.sh`, one trigger per store) per this task's own 2026-09-17 HOST ACCESS override. HAR and LEX both wedged on their first pass (host-queue TIMEOUT after self-heal) — ran `bravo_unwedge.sh` once, then re-queued both; both completed clean on retry (HAR finished 23:14, LEX finished 23:47 after a long combo-select stall on Chains that resolved via the handler's own outer-retry ladder, no manual intervention).

**Bravo (expected, on-hand tonight) — all 5 stores 7/8 or 8/8, all errors are the already-confirmed-empty categories (matched against 2026-09-19 CSVs, same category also errored that night):**
- CUL: 8/8 ok
- HAR: 7/8 ok, Charms error (confirmed empty, treated as 0)
- LEX: 7/8 ok, Brooches error (confirmed empty, treated as 0)
- ROA: 8/8 ok
- WAY: 7/8 ok, Charms error (confirmed empty, treated as 0)

**PM count sheets (#end-of-day, Chrome vision, sum-verified against each sheet's own TOTALS line):**
- CUL (Sandi): Rings 672, Bracelets 117, Necklaces 149, Earrings 142, Pendants 260 — sheet total 1340 ✓
- HAR (Walker Tapley): Rings 461, Bracelets 47, Necklaces 114, Earrings 47, Pendants 116 — sheet total 785 ✓
- LEX (Uriah): Rings 297, Bracelets 38, Necklaces 47, Earrings 47, Pendants 55 — sheet total 484 ✓
- ROA (Benjie Moore): Rings 566, Bracelets 139, Necklaces 168, Earrings 74, Pendants 177 — sheet total 1124 ✓
- WAY (Chadd): **NOT USABLE.** The photo posted tonight is the same physical sheet flagged 9/19 — 9/19 and 9/20 blocks are filled, but the 9/21 block was left blank. No correction posted afterward. Excluded from tonight's table, no data guessed. This is the 2nd time in 3 nights this has happened at Waynesboro — worth a direct nudge to Chadd/Martin D. to consolidate onto one current sheet.

**Variance table (Counted − Expected; category mapping: PENDANTS = Pendants+Charms+Brooches, NECKLACES = Chains+Necklaces per the 2026-08-14 standard):**

| Store | Category | Expected | Counted | Variance |
|---|---|---|---|---|
| CUL | Rings | 672 | 672 | 0 |
| CUL | Bracelets | 118 | 117 | -1 |
| CUL | Necklaces | 149 | 149 | 0 |
| CUL | Earrings | 142 | 142 | 0 |
| CUL | Pendants | 260 | 260 | 0 |
| **CUL** | **Total** | **1341** | **1340** | **-1** |
| HAR | Rings | 461 | 461 | 0 |
| HAR | Bracelets | 47 | 47 | 0 |
| HAR | Necklaces | 112 | 114 | +2 |
| HAR | Earrings | 46 | 47 | +1 |
| HAR | Pendants | 117 | 116 | -1 |
| **HAR** | **Total** | **783** | **785** | **+2** |
| LEX | Rings | 294 | 297 | +3 |
| LEX | Bracelets | 37 | 38 | +1 |
| LEX | Necklaces | 47 | 47 | 0 |
| LEX | Earrings | 47 | 47 | 0 |
| LEX | Pendants | 56 | 55 | -1 |
| **LEX** | **Total** | **481** | **484** | **+3** |
| ROA | Rings | 566 | 566 | 0 |
| ROA | Bracelets | 139 | 139 | 0 |
| ROA | Necklaces | 166 | 168 | +2 |
| ROA | Earrings | 79 | 74 | -5 |
| ROA | Pendants | 179 | 177 | -2 |
| **ROA** | **Total** | **1129** | **1124** | **-5** |
| WAY | — | — | — | excluded, no usable PM sheet tonight |

No variance is anomalous in the OVER direction beyond routine noise (largest single-category over is HAR/LEX +2/+3, nowhere near the ROA-pendants-as-charms magnitude that would warrant urgent attention). All within normal scope-noise range documented for this task (Bravo counts case+safe+back-stock+bins vs. sheet counts display case only).

**NOT POSTED to #jewlery-counts** — `slack_send_message` was auto-declined ("no one was available to approve it during this scheduled run"), the same unattended-approval gap already on record fleet-wide for browser/Slack-writing tasks in this session class. Table above is ready to post verbatim once approved. Logged to FAILURE_LEDGER.md per Failure Policy v3 — no DM sent.

Repeat-check: no store/category combo above repeats a prior night's anomaly pattern (HAR/LEX small overs and ROA -5 look like independent one-night noise, not a recurring drift — nothing here matches the standing ROA-pendants-as-charms swing).
2026-10-02 08:17 ET jewelry-onhand-catchup for Thu 10/1: nightly run was incomplete, LEX never pulled, CUL HAR ROA WAY completed. Pulled LEX this morning inside freeze window, all stores closed since last night before 10 AM reopen. Charms and Brooches errors treated as 0 per empty-category rule, confirmed empty across multiple prior days for HAR Charms, WAY Charms, LEX Charms and Brooches. ROA PM Pendants misread corrected from 176 to 181 via total minus others. Posted Expected Counted Variance table to jewlery-counts for all 5 stores: CUL 1334 over 1334 variance 0, HAR 743 over 755 variance plus12, LEX 471 over 474 variance plus3, ROA 1134 over 1134 variance 0, WAY 581 over 581 variance 0. DMed Joshua about Harrisonburg being over expected in every category, plus12 total, worth a manager check.
2026-10-08 10:05 ET jewelry-onhand-catchup for Wed 10/7: nightly run was incomplete, CUL and ROA completed on schedule, HAR LEX WAY never pulled. Pulled HAR LEX WAY this morning inside freeze window via host queue retries, needed watcher self-heal plus one manual retry each for LEX and WAY after first-attempt timeouts. HAR Charms, LEX Charms and Brooches, WAY Charms returned pipeline errors again, confirmed erroring across multiple prior days back to Oct 1, left blank in the CSV rather than forced to 0, since no PM sheet exists for those 3 stores today to compare against anyway. Only Sandi Cole (CUL) and Benjie Moore (ROA) posted PM count photos in end-of-day, so HAR LEX WAY were excluded from the Expected Counted Variance table per the missing-sheet rule, never guessed. Posted table to jewlery-counts for CUL and ROA only: CUL 1350 over 1350 variance 0, ROA 1128 over 1128 variance 0 with a plus1 minus1 Necklaces Pendants crossover. Persistent HAR Charms, LEX Charms and Brooches, WAY Charms pipeline errors and the host_queue backlog logged as new FAILURE_LEDGER.md rows, standing issues needing a human look.
2026-10-08 10:05 ET jewelry-onhand-catchup for Wed 10/7: nightly run was incomplete, CUL and ROA completed on schedule, HAR LEX WAY never pulled. Pulled HAR LEX WAY this morning inside freeze window via host queue retries, needed watcher self-heal plus one manual retry each for LEX and WAY after first-attempt timeouts. HAR Charms, LEX Charms and Brooches, WAY Charms returned pipeline errors again, confirmed erroring across multiple prior days back to Oct 1, left blank in the CSV rather than forced to 0, since no PM sheet exists for those 3 stores today to compare against anyway. Only Sandi Cole (CUL) and Benjie Moore (ROA) posted PM count photos in end-of-day, so HAR LEX WAY were excluded from the Expected Counted Variance table per the missing-sheet rule, never guessed. Posted table to jewlery-counts for CUL and ROA only: CUL 1350 over 1350 variance 0, ROA 1128 over 1128 variance 0 with a plus1 minus1 Necklaces Pendants crossover. Persistent HAR Charms, LEX Charms and Brooches, WAY Charms pipeline errors logged as a new FAILURE_LEDGER.md row, standing data gap, needs a human look at the Bravo Charms extraction handler.

2026-10-09 08:03 ET jewelry-onhand-catchup for Thu 10/8: nightly run was incomplete, only ROA CSV present this morning, CUL HAR LEX WAY all missing. On starting I found 5 retry rounds already in flight since ~05:29 ET via the host queue (retry through retry4 across all 4 missing stores) -- did not add a duplicate 6th round. Watched for ~35 minutes instead: claimed-trigger queue depth grew from 15 to 18 despite 2 self-heal watcher restarts (07:48 and 07:58 ET), HAR and LEX were claimed and briefly progressing through categories (HAR got Rings=430, Bracelets=48; LEX got Pendants=55, hit the known Charms failure, moved to Brooches) but both then went silent 5-15+ minutes with no further log lines, and CUL/WAY triggers never got claimed at all. No new CSV landed for any of the 4 stores, so no Expected/Counted/Variance table was posted to #jewlery-counts -- there was nothing new to post. Root cause looks like a backlogged serial Bravo watcher, broader than the standing per-category Charms/Brooches handler bug. Logged to FAILURE_LEDGER.md per Failure Policy v3, NEEDS_HUMAN -- someone needs hands on the Mac Studio to look at bravo_watcher.ahk directly. No DM sent.

2026-10-14 07:47 ET jewelry-onhand-catchup check for Tue 10/13: all 5 stores (CUL HAR LEX ROA WAY) already have 2026-10-13_*_jewelry-case-counts.csv in output/ -- nightly run completed on schedule, no catch-up pull needed. Ended silently per Step 0.3, nothing posted.
2026-10-15 10:36 ET jewelry-onhand-catchup for Wed 10/14: nightly run was incomplete -- CUL, ROA and WAY completed and posted last night (CUL/ROA 21:18-21:52 ET cloud post, WAY 22:14 ET + native follow-up post 22:24 ET), HAR and LEX never pulled. Dropped two host-queue catch-up triggers (jewelry-onhand-2026-10-14-catchup-HAR, -LEX) at 07:48-07:49 ET, well inside the before-9:30 rule. HAR completed 08:27 ET: Rings 433, Bracelets 49, Pendants 107, Charms error (empty since 10/12-10/14 confirmed, so 0 by the empty-category rule), Brooches 2, Earrings 52, Chains 73, Necklaces 42 -- remapped PENDANTS=109, NECKLACES=115, total 758. No PM sheet was posted by HAR's manager in #end-of-day last night (fleet/eod_photos/2026-10-14 only had Sandi Cole/CUL, Benjie Moore/ROA and Chadd/WAY), so HAR was excluded from any Expected/Counted table per the missing-sheet rule -- nothing to post for HAR regardless of the Bravo result. LEX did not complete: today's run hit unusually broad category-selector friction (every category needed 3+ retries, not just the normal Charms/Brooches/Pendants spots), the pull was still running past the 10:00 AM store-reopen freeze boundary, and the watcher then went silent for 15+ minutes mid-Earrings with no result.json or CSV ever written -- confirmed genuine failures on Pendants, Charms and Brooches before the wedge (not empty-category-eligible). LEX also had no PM sheet last night, so no comparison was due either way. No table posted to #jewlery-counts today (all stores with usable Bravo data already had their comparisons posted last night -- HAR and LEX both lack PM sheets). Logged to FAILURE_LEDGER.md, NEEDS_HUMAN: yes (Mac Studio hands-on for the wedged LEX watcher). No DM sent per Failure Policy v3.

## RUN RECORD — 2026-10-28 (Wednesday) — native jewelry-onhand-catchup

Nothing posted. Bravo incomplete: CUL (no CSV); ROA (no CSV); WAY (no CSV)

## RUN RECORD — 2026-10-29 (Thursday) — native jewelry-onhand-catchup

Nothing posted. Bravo incomplete: CUL (no CSV); HAR (Rings error (no prior-day empty baseline)); LEX (no CSV); ROA (no CSV); WAY (no CSV)

## RUN RECORD — 2026-10-30 (Friday) — native jewelry-onhand-catchup

Open: CUL HAR LEX ROA WAY. Bravo freeze-window CSVs: all open stores. Sheets: CUL NOT USED — count sheet not readable; HAR NOT USED — count sheet not readable; LEX NOT USED — count sheet not readable; ROA NOT USED — count sheet not readable; WAY NOT USED — count sheet not readable.

Jewelry Count — Friday 10/30 CATCH-UP (expected = Bravo pulled this morning inside freeze window; counted = last night's PM sheet)


Culpeper — count sheet not readable.
Harrisonburg — count sheet not readable.
Lexington — count sheet not readable.
Roanoke — count sheet not readable.
Waynesboro — count sheet not readable.


## RUN RECORD — 2026-11-10 (Tuesday) — native jewelry-onhand-catchup

Nothing posted. Bravo incomplete: CUL (no CSV); HAR (no CSV); LEX (no CSV); ROA (outside the freeze window, not pulled (no CSV)); WAY (outside the freeze window, not pulled (no CSV))

## RUN RECORD — 2026-12-01 (Tuesday) — native jewelry-onhand-catchup

Open: CUL HAR LEX ROA WAY. Bravo freeze-window CSVs: all open stores. Sheets: CUL ok (Sandi-Cole, 18:55); HAR ok (Camden-Ahern, 18:16); LEX ok (Uriah, 18:10); ROA ok (Benjie-Moore, 18:29); WAY ok (Martin-D, 18:28).

Jewelry Count — Tuesday 12/1 CATCH-UP (expected = Bravo pulled this morning inside freeze window; counted = last night's PM sheet)

| Store | Category | Expected | Counted | Variance |
|---|---|---|---|---|
| CUL | Rings | 700 | 700 | 0 |
| CUL | Bracelets | 130 | 130 | 0 |
| CUL | Earrings | 176 | 176 | 0 |
| CUL | Pendants | 235 | 236 | +1 |
| CUL | Necklaces | 158 | 157 | -1 |
| **CUL Total** | | **1399** | **1399** | **0** |
| HAR | Rings | 419 | 419 | 0 |
| HAR | Bracelets | 50 | 50 | 0 |
| HAR | Earrings | 55 | 54 | -1 |
| HAR | Pendants | 98 | 96 | -2 |
| HAR | Necklaces | 121 | 121 | 0 |
| **HAR Total** | | **743** | **740** | **-3** |
| LEX | Rings | 307 | 307 | 0 |
| LEX | Bracelets | 36 | 36 | 0 |
| LEX | Earrings | 43 | 43 | 0 |
| LEX | Pendants | 47 | 47 | 0 |
| LEX | Necklaces | 42 | 42 | 0 |
| **LEX Total** | | **475** | **475** | **0** |
| ROA | Rings | 607 | 607 | 0 |
| ROA | Bracelets | 144 | 144 | 0 |
| ROA | Earrings | 76 | 75 | -1 |
| ROA | Pendants | 178 | 178 | 0 |
| ROA | Necklaces | 158 | 158 | 0 |
| **ROA Total** | | **1163** | **1162** | **-1** |
| WAY | Rings | 376 | 376 | 0 |
| WAY | Bracelets | 50 | 50 | 0 |
| WAY | Earrings | 60 | 60 | 0 |
| WAY | Pendants | 70 | 70 | 0 |
| WAY | Necklaces | 77 | 77 | 0 |
| **WAY Total** | | **633** | **633** | **0** |


## RUN RECORD — 2026-12-03 (Thursday) — native jewelry-onhand-catchup

Open: CUL HAR LEX ROA WAY. Bravo freeze-window CSVs: all open stores. Sheets: CUL ok (Rob, 18:18); LEX ok (Uriah, 18:12); ROA ok (Benjie-Moore, 18:33); WAY ok (Martin-D, 18:26).

Jewelry Count — Thursday 12/3 CATCH-UP (expected = Bravo pulled this morning inside freeze window; counted = last night's PM sheet)

| Store | Category | Expected | Counted | Variance |
|---|---|---|---|---|
| CUL | Rings | 706 | 706 | 0 |
| CUL | Bracelets | 132 | 132 | 0 |
| CUL | Earrings | 177 | 177 | 0 |
| CUL | Pendants | 238 | 240 | +2 |
| CUL | Necklaces | 160 | 159 | -1 |
| **CUL Total** | | **1413** | **1414** | **+1** |
| LEX | Rings | 312 | 312 | 0 |
| LEX | Bracelets | 36 | 36 | 0 |
| LEX | Earrings | 44 | 44 | 0 |
| LEX | Pendants | 49 | 49 | 0 |
| LEX | Necklaces | 42 | 42 | 0 |
| **LEX Total** | | **483** | **483** | **0** |
| ROA | Rings | 607 | 607 | 0 |
| ROA | Bracelets | 144 | 144 | 0 |
| ROA | Earrings | 76 | 75 | -1 |
| ROA | Pendants | 178 | 178 | 0 |
| ROA | Necklaces | 158 | 158 | 0 |
| **ROA Total** | | **1163** | **1162** | **-1** |
| WAY | Rings | 376 | 376 | 0 |
| WAY | Bracelets | 50 | 50 | 0 |
| WAY | Earrings | 60 | 60 | 0 |
| WAY | Pendants | 70 | 70 | 0 |
| WAY | Necklaces | 77 | 77 | 0 |
| **WAY Total** | | **633** | **633** | **0** |

Harrisonburg — count sheet not posted tonight.


## RUN RECORD — 2026-12-05 (Saturday) — native jewelry-onhand-catchup

Open: CUL HAR LEX ROA WAY. Bravo freeze-window CSVs: all open stores. Sheets: CUL NOT USED — count sheet not readable; HAR ok (Camden-Ahern, 17:35); LEX NOT USED — count sheet not posted tonight; ROA ok (Benjie-Moore, 17:38); WAY ok (Chadd, 17:30).

Jewelry Count — Saturday 12/5 CATCH-UP (expected = Bravo pulled this morning inside freeze window; counted = last night's PM sheet)

| Store | Category | Expected | Counted | Variance |
|---|---|---|---|---|
| HAR | Rings | 415 | 415 | 0 |
| HAR | Bracelets | 45 | 45 | 0 |
| HAR | Earrings | 55 | 55 | 0 |
| HAR | Pendants | 96 | 92 | -4 |
| HAR | Necklaces | 118 | 118 | 0 |
| **HAR Total** | | **729** | **725** | **-4** |
| ROA | Rings | 611 | 611 | 0 |
| ROA | Bracelets | 144 | 144 | 0 |
| ROA | Earrings | 79 | 78 | -1 |
| ROA | Pendants | 178 | 178 | 0 |
| ROA | Necklaces | 159 | 159 | 0 |
| **ROA Total** | | **1171** | **1170** | **-1** |
| WAY | Rings | 379 | 379 | 0 |
| WAY | Bracelets | 50 | 50 | 0 |
| WAY | Earrings | 60 | 60 | 0 |
| WAY | Pendants | 70 | 70 | 0 |
| WAY | Necklaces | 79 | 79 | 0 |
| **WAY Total** | | **638** | **638** | **0** |

Culpeper — count sheet not readable.
Lexington — count sheet not posted tonight.


## RUN RECORD — 2026-12-17 (Thursday) — native jewelry-onhand-catchup

Open: CUL HAR LEX ROA WAY. Bravo freeze-window CSVs: all open stores. Sheets: CUL ok (Rob, 18:21); HAR ok (Walker-Tapley, 18:28); LEX ok (Uriah, 18:16); ROA NOT USED — count sheet not filled in; WAY ok (Chadd, 18:07).

Jewelry Count — Thursday 12/17 CATCH-UP (expected = Bravo pulled this morning inside freeze window; counted = last night's PM sheet)

| Store | Category | Expected | Counted | Variance |
|---|---|---|---|---|
| CUL | Rings | 664 | 664 | 0 |
| CUL | Bracelets | 113 | 113 | 0 |
| CUL | Earrings | 163 | 163 | 0 |
| CUL | Pendants | 220 | 221 | +1 |
| CUL | Necklaces | 142 | 141 | -1 |
| **CUL Total** | | **1302** | **1302** | **0** |
| HAR | Rings | 395 | 395 | 0 |
| HAR | Bracelets | 38 | 38 | 0 |
| HAR | Earrings | 51 | 51 | 0 |
| HAR | Pendants | 83 | 83 | 0 |
| HAR | Necklaces | 108 | 109 | +1 |
| **HAR Total** | | **675** | **676** | **+1** |
| LEX | Rings | 310 | 310 | 0 |
| LEX | Bracelets | 35 | 35 | 0 |
| LEX | Earrings | 43 | 43 | 0 |
| LEX | Pendants | 47 | 47 | 0 |
| LEX | Necklaces | 38 | 38 | 0 |
| **LEX Total** | | **473** | **473** | **0** |
| WAY | Rings | 367 | 367 | 0 |
| WAY | Bracelets | 49 | 49 | 0 |
| WAY | Earrings | 61 | 61 | 0 |
| WAY | Pendants | 70 | 70 | 0 |
| WAY | Necklaces | 77 | 77 | 0 |
| **WAY Total** | | **624** | **624** | **0** |

Roanoke — count sheet not filled in.


## RUN RECORD — 2026-12-23 (Wednesday) — native jewelry-onhand-catchup

Open: CUL HAR ROA WAY. Bravo freeze-window CSVs: all open stores. Sheets: CUL ok (Sandi-Cole, 18:30); HAR NOT USED — count sheet totals don't match; ROA NOT USED — count sheet not filled in; WAY ok (Chadd, 18:24).

Jewelry Count — Wednesday 12/23 CATCH-UP (expected = Bravo pulled this morning inside freeze window; counted = last night's PM sheet)

| Store | Category | Expected | Counted | Variance |
|---|---|---|---|---|
| CUL | Rings | 669 | 670 | +1 |
| CUL | Bracelets | 113 | 113 | 0 |
| CUL | Earrings | 158 | 158 | 0 |
| CUL | Pendants | 216 | 217 | +1 |
| CUL | Necklaces | 144 | 143 | -1 |
| **CUL Total** | | **1300** | **1301** | **+1** |
| WAY | Rings | 365 | 364 | -1 |
| WAY | Bracelets | 48 | 48 | 0 |
| WAY | Earrings | 59 | 59 | 0 |
| WAY | Pendants | 70 | 70 | 0 |
| WAY | Necklaces | 76 | 77 | +1 |
| **WAY Total** | | **618** | **618** | **0** |

Harrisonburg — count sheet totals don't match.
Roanoke — count sheet not filled in.

