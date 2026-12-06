# Monthly Analytics Watchdog — 2026-11 (native)

Run: 2026-12-01 07:00 ET | report month November 2026

Result: POST MISSING

## Pre-stage

# Monthly Analytics Prestage — 2026-11

**Status:** PARTIAL 20/30
**Runner:** bin/monthly_prestage_runner.py (native, launchd `com.valleypawn.monthly-prestage`) — no Claude session in the loop

## Windows
| Window | Range | CSVs |
|---|---|---|
| same-month-current | 2026-11-01..2026-11-30 | 5/5 |
| same-month-prior | 2025-11-01..2025-11-30 | 5/5 |
| ytd-current | 2026-01-01..2026-11-30 | 5/5 |
| ytd-prior | 2025-01-01..2025-11-30 | 5/5 |
| t12m-current | 2025-12-01..2026-11-30 | 0/5 |
| t12m-prior | 2024-12-01..2025-11-30 | 0/5 |

## Sidecar
`/Users/joshuadavis/Documents/Claude/Projects/Bravo Data Extraction/output/monthly-analytics/2026-11/`

- same-month-current_CUL.xlsx (79053 bytes)
- same-month-current_HAR.xlsx (62524 bytes)
- same-month-current_LEX.xlsx (78342 bytes)
- same-month-current_ROA.xlsx (65180 bytes)
- same-month-current_WAY.xlsx (79043 bytes)
- same-month-prior_CUL.xlsx (79347 bytes)
- same-month-prior_HAR.xlsx (62474 bytes)
- same-month-prior_LEX.xlsx (78614 bytes)
- same-month-prior_ROA.xlsx (64870 bytes)
- same-month-prior_WAY.xlsx (78768 bytes)
- ytd-current_CUL.xlsx (161419 bytes)
- ytd-current_HAR.xlsx (141531 bytes)
- ytd-current_LEX.xlsx (155854 bytes)
- ytd-current_ROA.xlsx (142698 bytes)
- ytd-current_WAY.xlsx (159310 bytes)
- ytd-prior_CUL.xlsx (161159 bytes)
- ytd-prior_HAR.xlsx (142243 bytes)
- ytd-prior_LEX.xlsx (156086 bytes)
- ytd-prior_ROA.xlsx (143769 bytes)
- ytd-prior_WAY.xlsx (156783 bytes)

## Notes
Copy source = each cell's `output_pat

## Sidecars: 20/30 present, 20 >= 2 KB (/Users/joshuadavis/Documents/Claude/Projects/Bravo Data Extraction/output/monthly-analytics/2026-11)

## Report working file

SC | Net Revenue | Reporting Dates |
|---|---|---|---|---|---|---|---|
| CUL | 207602.21 | 135690.96 | 664111.07 | 80019.67 | 172897.72 | 523285.19 | 1/1/2025 - 11/30/2025 |
| HAR | 116855.75 | 193325.83 | 427483.16 | 38429.21 | 224269.87 | 439558.88 | 1/1/2025 - 11/30/2025 |
| LEX | 74997.35 | 76147.25 | 262992.13 | 27969.93 | 115871.62 | 246060.28 | 1/1/2025 - 11/30/2025 |
| ROA | 130322.03 | 118324.03 | 368112.04 | 42470.26 | 161210.69 | 349145.55 | 1/1/2025 - 11/30/2025 |
| WAY | 74350.55 | 89647.48 | 414848.59 | 40527.60 | 125033.98 | 331407.25 | 1/1/2025 - 11/30/2025 |
| **GT** | **604127.89** | **613135.55** | **2137546.99** | **229416.67** | **799283.88** | **1889457.15** | |

### t12m-current

| Store | Inventory | Loan Bal | Total Sales | Scrap Cost | PSC | Net Revenue | Reporting Dates |
|---|---|---|---|---|---|---|---|
| CUL | missing |
| HAR | missing |
| LEX | missing |
| ROA | missing |
| WAY | missing |

### t12m-prior

| Store | Inventory | Loan Bal | Total Sales | Scrap Cost | PSC | Net Revenue | Reporting Dates |
|---|---|---|---|---|---|---|---|
| CUL | missing |
| HAR | missing |
| LEX | missing |
| ROA | missing |
| WAY | missing |

### YoY — Same Month vs Year Ago (Grand Total)

| Metric | Current | Prior | Var $ | Var % | |
|---|---|---|---|---|---|
| Inventory | $798,714.94 | $604,127.89 | $194,587.05 | +32.2% | :fire: |
| Loans Out | $750,836.32 | $613,135.55 | $137,700.77 | +22.5% | :white_check_mark: |
| Total Sales | $248,079.73 | $234,567.84 | $13,511.89 | +5.8% | :white_check_mark: |
| Scrap Cost | $30,778.07 | $32,870.70 | $-2,092.63 | -6.4% | :warning: |
| Service Charges | $76,506.20 | $72,737.58 | $3,768.62 | +5.2% | :white_check_mark: |
| Net Revenue | $204,647.80 | $189,908.80 | $14,739.00 | +7.8% | :white_check_mark: |

### YoY — Year to Date (Grand Total)

| Metric | Current | Prior | Var $ | Var % | |
|---|---|---|---|---|---|
| Inventory | $798,714.94 | $604,127.89 | $194,587.05 | +32.2% | :fire: |
| Loans Out | $750,836.32 | $613,135.55 | $137,700.77 | +22.5% | :white_check_mark: |
| Total Sales | $2,915,980.47 | $2,137,546.99 | $778,433.48 | +36.4% | :fire: |
| Scrap Cost | $356,796.67 | $229,416.67 | $127,380.00 | +55.5% | :fire: |
| Service Charges | $910,726.78 | $799,283.88 | $111,442.90 | +13.9% | :white_check_mark: |
| Net Revenue | $2,491,593.08 | $1,889,457.15 | $602,135.93 | +31.9% | :fire: |

## Result: HELD — completeness gate failed (Rule 18). Nothing posted; the 07:00 watchdog owns the notification.


## Claimed triggers: none

DM sent
