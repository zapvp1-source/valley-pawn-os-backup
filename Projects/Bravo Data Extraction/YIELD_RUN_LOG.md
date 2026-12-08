# Yield by Asset Class — Run Log

Newest entries appended at the bottom by `yield-by-asset-class-monthly` (day 6, 2:00 PM).
Technical detail goes HERE, never to Slack (vp-operating-rules Rule 16).

---

## 2026-09-07 — initial build + hardening (manual, this is the baseline)

**Coverage:** 20 months, Jan 2025 – Aug 2026, all 5 stores + COMPANY (120 rows).

**Company results**

| Period | Loan | Inventory | Blended |
|---|---|---|---|
| FY2025 (12 mo) | 12.55% | 20.04% | 16.05% |
| 2026 YTD (Jan–Aug, 8 mo) | 12.24% | 21.92% | 17.05% |
| 2025 Jan–Aug (like-for-like) | 12.55% | 19.26% | 15.62% |

Year over year, like for like: blended **+1.43 pts**, entirely from inventory (19.26 → 21.92);
loan yield slipped 0.31 pts. Retail gross margin 51.1% → 54.3%. Layaway collection velocity
40.9% → 37.4% while the balance grew 21%.

**Resolver sources used:** pipeline=90, analytics-same=5, analytics-prior=5.
The 10 non-pipeline resolutions are August 2025 and August 2026 — see below.

**Harness:** 6/6 PASS.

**Root cause found and handled — the EOM filename collision.**
Bravo's EOM handler names output by END DATE only (`<END_DATE>_<STORE>_end-of-month.xlsx`).
`monthly-analytics-prestage` pulls SIX windows per store per month (same-month / YTD / trailing-12,
current and prior year) and every one ends on the same day. Six pulls, one filename; last writer
wins. Result: `2025-08-31_*` actually held 9/1/2024–8/31/2025 and `2026-08-31_*` held
9/1/2025–8/31/2026, all 5 stores — flows ~11x too large, balances still valid. 10 of 265 files
affected. This is a RACE, not a deterministic bug, so any month can lose.

**Both Augusts recovered with ZERO Bravo contact** from the range-stamped copies
`monthly-analytics/2026-08/same-month-current_*` (Aug 2026) and `.../same-month-prior_*` (Aug 2025).
Recovered Aug 2026 net revenue matched the Bonus Program's independently-derived August close to the
penny on all 5 stores (CUL 61,998.28 · HAR 54,413.07 · LEX 27,754.28 · ROA 48,167.81 · WAY 40,705.46)
— that cross-check is now check #2 in the harness.

**Hardening shipped (all additive, nothing existing modified):**
1. `eom_validate.py` — shared trust layer. Reads each file's own `Reporting Dates:` header; resolves
   the best trustworthy file per (store, month) through a 4-step fallback; refuses any file whose
   range is not exactly the month. Fast path reads the xlsx zip directly (~1 ms vs ~400 ms via
   openpyxl — the difference between a 3-second and a 2-minute run).
2. `eom_archive/` — range-stamped archive, `<START>_<END>_<STORE>.xlsx`. Collision-proof by
   construction, so no window can ever destroy another's data again. Backfilled 221 files from
   everything on disk; 0 unreadable.
3. `test_yield_by_asset_class.py` — 6-check regression harness gating every publish.
4. `render_yield_artifact.py` — regenerates the artifact's entire data blob from the CSV, so no
   figure on the published page is ever hand-typed or able to go stale.
5. `yield-by-asset-class-monthly` scheduled task (Type B, day 6, 2:00 PM, sonnet).

**Deliberately NOT changed** (Rule #4 — hardened infra): `EndOfMonth.ahk`, `OutputFilename()`,
`monthly-analytics-prestage`, `layaway-yield-weekly`, `store_kpis_compile.py`, `bonus_kpis_extract.py`.
The collision is made harmless rather than prevented, because preventing it means renaming outputs
that ~20 tasks depend on.

**Still open:** `layaway-yield-weekly` divides month-to-date collections by a full balance, so its
published % tracks the calendar rather than performance. Extraction verified correct (matched
`layaway_yield_compile.py` cell-for-cell, 2026-07-14, all 5 stores). Logged in the Open Items
Register for Joshua's call — not changed here.

---

## 2026-09-08 — fleet-guardian recovery of a missed run (data regenerated; publish step blocked)

The scheduled `yield-by-asset-class-monthly` task never fired for its 2026-09-06 14:00 ET cron
(lastRunAt null, ~47h overdue at detection — inside the 48h staleness window). fleet-guardian
recovered it in-session:

- **Step 0 (channel split trigger):** contention check CLEAR. Dropped trigger `yield-channel-20260908`
  requesting company-kpis for 2025-01-01..2025-08-31 and 2026-01-01..2026-08-31. Trigger was claimed
  and processed by the watcher; the 2026-08-31 file refreshed (12:56 ET), but no 2025-08-31 file
  landed within the poll window. Per the SKILL's own fallback, continued without it —
  `channel_growth.py` ran successfully against the 3 company-kpis files available on disk
  (2025-12-31 FY, 2026-06-30, 2026-08-31) and wrote `output/channel_growth.json`.
- **Step 1 (regression harness):** `test_yield_by_asset_class.py` → **RESULT: PASS**, all 6/6
  checks green (Preston June match, bonus-engine August cross-check, sales-component identity,
  full-month resolution, loan/inventory-to-blended reconciliation, all 5 stores + COMPANY present).
  20 months, Jan 2025–Aug 2026, 120 rows.
- **Step 2 (regenerate artifact data):** `render_yield_artifact.py` ran clean — 2026 YTD (Jan–Aug):
  loan 12.24% / inventory 21.92% / blended 17.05%. August 2026 alone (COMPANY, from the CSV):
  loan 12.51%/mo (150.1%/yr), inventory 19.98%/mo (239.8%/yr), blended 16.24%/mo (194.9%/yr).
- **Step 3 (republish artifact) — DID NOT COMPLETE.** The SKILL.md's documented publish step
  targets a claude.ai/code hosted artifact (`url: https://claude.ai/code/artifact/a2c1c285-...`)
  via an "Artifact tool" with `action: "read"/"publish"` semantics. This Cowork fleet-guardian
  session only has `mcp__cowork__create_artifact`/`update_artifact` (a different, id-based,
  sidebar-artifact system — confirmed via `list_artifacts`, no `yield-by-asset-class` entry exists
  there). There is no tool in this session that can reach the actual published URL Joshua has.
  This is a tooling/environment gap, not a data problem — the regenerated HTML sits at
  `Bravo Data Extraction/artifact/yield-by-asset-class.html` on disk, fully current and
  harness-verified, waiting on a session with the claude.ai/code Artifact tool to publish it.
- **Step 5 (Joshua DM) — withheld.** The SKILL's normal success DM says "Full report updated at
  the usual link," which would be false this run. No DM sent claiming completion; logged here and
  in the guardian's own run log / digest instead (Rule 18 — don't caveat a false claim, withhold it).
- **Follow-up needed (logged in Open Items Register too):** a session with claude.ai/code Artifact
  access should publish `artifact/yield-by-asset-class.html` to the existing URL, then send the
  normal Step 5 DM with the August figures above. No harness re-run needed — data is already valid
  and will not change unless the source files change first.

---

## 2026-10-06 — Monthly refresh (scheduled) — published successfully

- **Step 0 (channel split trigger):** contention check CLEAR. Dropped trigger `yield-channel-20261006`
  requesting company-kpis for 2025-01-01..2025-09-30 and 2026-01-01..2026-09-30. Both files landed
  within ~4 minutes (`2025-09-30_ALL_company-kpis.xlsx`, `2026-09-30_ALL_company-kpis.xlsx`).
  `channel_growth.py` ran clean against all 5 periods on disk and wrote `output/channel_growth.json`.
- **Step 1 (regression harness):** `test_yield_by_asset_class.py` → **RESULT: PASS**, 6/6 checks
  green. 21 months, Jan 2025–Sep 2026, 126 rows.
- **Step 2 (render artifact):** `render_yield_artifact.py` ran clean.
  2026 YTD (Jan–Sep): loan 12.20%/mo · inventory 21.71%/mo · blended 16.93%/mo.
  September 2026 alone (COMPANY, from CSV): loan 11.97%/mo (143.6%/yr), inventory 20.21%/mo
  (242.5%/yr), blended 16.08%/mo (192.9%/yr).
  Same-window-last-year (Jan–Sep 2025) blended: 15.61% — up +1.32 points YoY, driven entirely by
  inventory (19.19% → 21.71%); loan yield essentially flat (12.56% → 12.20%).
  Growth-by-channel (Jan–Sep, YoY): net revenue $1,480,182 → $2,026,051 (+36.9%). Non-gold retail
  gross profit +$236,189 (57% of all growth), scrap/gold gross profit +$219,020 (41%, off a much
  smaller base — +137%), loan revenue +$90,659 (+14.1%, shrinking as a share of the total).
- **Step 3 (republish):** Read the live artifact first (confirmed it was still on the August 2026
  refresh), then republished `artifact/yield-by-asset-class.html` to the existing URL
  (https://claude.ai/code/artifact/a2c1c285-29a3-4c6c-9388-f9b460063239), label "September 2026
  refresh." Published as version 10 (version id 1791310306-23de).
- **Step 4 (this entry).**
- **Step 5 (Joshua DM):** sent — see Slack D03BHQH5VGT.
- **Sources used:** company-kpis pulled fresh this run for both YoY windows (no fallback needed);
  all other months read from existing EOM-export-derived yield data already on disk, validated by
  `eom_validate.py` range/header checks inside the regeneration step.

## 2026-11-06 — Monthly refresh (scheduled) — published, channel split skipped

- **Step 0 (channel split trigger):** contention check CLEAR. Dropped trigger `yield-channel-20261106`
  requesting company-kpis for 2025-01-01..2025-10-31 and 2026-01-01..2026-10-31. **Both cells failed**
  on Bravo UI fragility, not a data problem: cell 1 ("Select Date Range dialog did not appear") and
  cell 2 (calendar-walk could not reach 1/2026 after 5 reopen attempts) — see
  `logs/yield-channel-20261106.log`. Neither company-kpis file landed. Per this task's own fallback
  rule, continued without the channel split rather than retrying or blocking — `render_yield_artifact.py`
  simply omits the channel/growth-by-channel section since `output/channel_growth.json` is now stale
  (still dated 2026-10-06, last successful pull). This is the recurring Bravo UI-interaction fragility
  already tracked in the project's `bravo-ui-fragility-incident-2026-10-15.md` finding — worth a
  structural fix (a non-UI path to Company KPIs) but out of scope for this run; not logged to
  FAILURE_LEDGER.md since the runbook explicitly provisions for this exact degraded path.
- **Step 1 (regression harness):** `test_yield_by_asset_class.py` → **RESULT: PASS**, 6/6 checks
  green. 24 months, Aug 2024–Oct 2026, 144 rows.
- **Step 2 (render artifact):** `render_yield_artifact.py` ran clean.
  2026 YTD (Jan–Oct): loan 12.34%/mo · inventory 21.66%/mo · blended 16.99%/mo.
  October 2026 alone (COMPANY, from CSV): loan 13.48%/mo (161.8%/yr), inventory 21.29%/mo
  (255.5%/yr), blended 17.40%/mo (208.8%/yr).
  Same-window-last-year (Jan–Oct 2025) blended: 15.93% — up to 16.99% in 2026, i.e. +1.06 points YoY.
  Growth-by-channel section not shown this cycle (channel_growth.json stale — see Step 0).
- **Step 3 (republish):** Read the live artifact first (confirmed it was still on the September 2026
  refresh, version 10), then republished `artifact/yield-by-asset-class.html` to the existing URL
  (https://claude.ai/code/artifact/a2c1c285-29a3-4c6c-9388-f9b460063239), label "November 2026
  refresh." Published as version 11 (version id 1793992677-ecc5).
- **Step 4 (this entry).**
- **Step 5 (Joshua DM):** sent — see Slack D03BHQH5VGT.
- **Sources used:** all 24 months read from existing EOM-export-derived yield data already on disk
  (October 2026 EOM exports for all 5 stores landed 2026-11-02, validated by `eom_validate.py`
  range/header checks inside the regeneration step); company-kpis channel-split pull attempted
  fresh this run but failed on UI fragility — fell back to the stale 2026-10-06 channel_growth.json
  being simply omitted from the artifact (per render_yield_artifact.py's designed behavior), not
  substituted or invented.

## 2026-12-06 (yield-by-asset-class-monthly, Cowork scheduled run, LINKED via device bridge)
- **Step 0 (channel split):** foreground guard CLEAR. Dropped trigger `yield-channel-20261206`
  requesting company-kpis for 2025-01-01..2025-11-30 and 2026-01-01..2026-11-30. Polled output/
  for ~12 minutes; the trigger never left the queue (still pending, not claimed by the watcher) —
  no company-kpis files landed. Per this task's own fallback rule, continued without the channel
  split; `render_yield_artifact.py` omits the growth-by-channel section since `output/channel_growth.json`
  is unchanged from its prior (stale) state. Not logged to FAILURE_LEDGER.md — the runbook explicitly
  provisions for this degraded path.
- **Step 1 (regression harness):** `test_yield_by_asset_class.py` → **RESULT: PASS**, 6/6 checks
  green. 24 months, Aug 2024–Oct 2026, 144 rows — same span as the November refresh.
- **Finding (not a harness failure, logged per "Known context" in this task and Rule 4 — additive
  only, no pipeline file touched):** November 2026 did not advance into the dataset. Root cause
  confirmed directly: `eom_archive/` has no `2026-11-01_2026-11-30_CUL.xlsx` — only
  `2026-01-01_2026-11-30_CUL.xlsx` (a YTD pull) landed with that same end-date today. The canonical
  Culpeper month-end file for November was silently overwritten in `output/` before archiving,
  exactly the end-date-only naming trap this runbook documents. `eom_validate.resolve('CUL','2026-11')`
  returns `None`, so the shared resolver correctly excluded November rather than publishing a
  4-store number — Rule 18 working as designed, not a bug to chase here. Logged to
  `Life OS/OPEN_ITEMS_REGISTER.md` for Joshua; `monthly-analytics-prestage` / `store_kpis_compile.py`
  / the EOM pipeline were not touched (Rule 4).
- **Step 2 (render artifact):** `render_yield_artifact.py` ran clean, same figures as the November
  cycle (no new month resolved). 2026 YTD: loan 12.34%/mo · inventory 21.66%/mo · blended 16.99%/mo.
  October 2026 alone (COMPANY, from CSV): loan 13.48%/mo (161.8%/yr), inventory 21.29%/mo (255.5%/yr),
  blended 17.40%/mo (208.8%/yr). Jan–Oct 2025 blended 15.93% vs Jan–Oct 2026 16.99% (+1.06 pts YoY).
- **Step 3 (republish):** Read the live artifact first (confirmed it was on the November 2026
  refresh, version 1793992677-ecc5), then republished `artifact/yield-by-asset-class.html` to the
  existing URL (https://claude.ai/code/artifact/a2c1c285-29a3-4c6c-9388-f9b460063239), label
  "December 2026 refresh." Published as version 12 (version id 1796584896-ca5a).
- **Step 4 (this entry).**
- **Step 5 (Joshua DM):** sent — see Slack D03BHQH5VGT.
- **Sources used:** all 24 months read from existing EOM-export-derived yield data already on disk
  (validated by `eom_validate.py` range/header checks); company-kpis channel-split pull attempted
  fresh this run but never got claimed by the watcher within the poll window — fell back to the
  stale channel_growth.json being simply omitted, per render_yield_artifact.py's designed behavior.
