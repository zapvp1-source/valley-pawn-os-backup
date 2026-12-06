# Pawn Walk Valuation Standard

**Adopted:** 2026-11-30 · **Applies to:** the daily pawn walk (`run_daily_intake.py`, native agent `daily-report-pawn`, 07:15) and its #pawn-walks post.
**Why it exists:** on 11/28 the walk flagged 8 items. Preston cleared 7 of them, because the values came from mixed outside sources (eBay asking prices, gun-value websites, melt-only on diamond rings) that did not match what our stores actually sell those items for. This standard fixes one meaning of "est. value", one order of sources, and one set of rules, so the walk is consistent from day to day.

---

## 1. What "est. value" means

**Est. value = what Valley Pawn itself realistically sells this item for.** It is the recency-weighted median of our own sold prices for the same model, across all 5 stores, using only sales made before the walk date.

- Half-life is 182 days for electronics and tools, and 365 days for everything else. A sale from a year ago counts half as much as one from today (a quarter as much for electronics).
- Sales under $3, or under 25% of the tag price (giveaways, damaged items, errors), are dropped.
- Source data: Bravo Warehouse `item_master` (SOLD rows, 2026) and `item_sales` (back to 5/2025), read-only.

Margin = (est. value − amount paid) ÷ est. value. A flag means the trusted margin is under the threshold (section 4).

## 2. Source order (first trusted source wins)

| # | Source | Tag in the spreadsheet | Trusted when |
|---|---|---|---|
| 0 | **Manager comp**: a value Preston or a manager stated on a walk | `MGR-COMP` | Always, for 180 days |
| 1 | **Our sales, same model** | `OUR-SALES:model` | 2+ sales = high; 1 sale = medium (a single sale below half of the brand's typical price is not trusted) |
| 1 | **Our sales, same model line** (for example "Quest 3" sizes) | `OUR-SALES:family` | 3+ sales that agree (spread ≤ 45%) |
| 2 | **Our diamond sales**: gold piece with ≥ 0.25 ct total diamond weight, valued from our sales of the same jewelry type at 0.75 to 1.35× the carat weight. Melt is the floor. | `OUR-DIAMOND` | 3+ sales = medium |
| 3 | Metals: melt at the day's spot (coins and bullion by count) | `MELT`, `COIN-*`, `BULLION-*` | Always (for plain gold and silver) |
| 4 | Older internal comps (`COMP`, `GUN-INT`) | as is | Unchanged from before |
| 5 | Outside: eBay active listings × 0.88, gun-value websites | `T3-EBAY`, `T3-GUN` | Only when the high/low spread is 3× or less |
| — | Our brand median | `OUR-SALES:brand` | Shown for context only; never flags |

**Disagreement rule.** When our sales and an outside source are both trusted and differ by more than 50%, the item goes to *review* (shown in the spreadsheet, never flagged). When only an outside source exists and it is below 40% of our brand's typical sale, it also goes to review. The old "take the lower of the two" rule is retired. It was the main cause of false flags.

## 3. What the stores see

Each flag line in #pawn-walks now says where the value came from, for example `est. value $190 (we sold 4 of this model line)` or `(eBay used listings)`. The spreadsheet's Items tab adds four columns: **Why this value**, **We sold (n)**, **Our tag price** and **Our recent sales**.

## 4. Flag rules

| Rule | Setting | Source |
|---|---|---|
| Standard threshold | Flag below 30% margin | Pawn walk standard since 6/2026 |
| Bullion | Flag below 25% | Existing rule |
| Black powder and muzzleloaders | Flag below **60%** margin (we lend about 40% of value) | Preston KB: muzzleloaders at 40% |
| Materiality | Flag only if the overpay is at least **$5** (cost − (1 − threshold) × value ≥ $5) | Stops $1 to $3 silver noise |
| Large stones | A single stone of **1.0 ct or more** is listed under **VERIFY** ("Preston's call") instead of being flagged | Preston KB: large stones go to Preston |
| Diamonds | Gold with ≥ 0.25 ctw gets diamond value (section 2), not melt only | Preston's 11/18 to 11/28 notes ("okay with diamonds factored in") |

All settings are in `Pawn Walks/valuation_rules.json`, with the reason for each written next to it. Change them there, not in code.

## 5. How Preston's notes teach the system

Preston replies under the walk, the way he does now: he pastes the walk and adds a note after the detail line (`…Disc Grinder_ *- pre-owned selling for $120*`) or after the flag line. The 07:15 run reads those notes first.

| He writes | Read as | Effect |
|---|---|---|
| a selling or used value ("pre-owned selling $120", "used $300+, amount is okay") | manager comp | That model is valued at his number for 180 days |
| "okay", "all good", "acceptable", "okay with the diamonds" | cleared | That item is not flagged again |
| "a little high, acceptable", "little high but they sell for 700+ and are a quick sell" | cleared (soft) | Same as cleared |
| "overpay", "seems high", "looks high on this" | confirmed overpay | Counted as a correct flag |
| a question ("was this in line with the estimator?", "did this have battery and charger?") | unclear | Logged; changes nothing until he answers |

**Fixed 11/30.** The reader had stopped understanding his notes on 11/16, when the walk format changed. His notes from 11/17, 11/18, 11/21, 11/24 and 11/25 were re-read: 29 lines, all classified as he meant them. The system now holds 11 manager comps and 28 cleared items. His 11/30 notes (8 lines) are read by tomorrow's run.

## 6. Results on last week's walks

| Walk date | Flags posted then | New engine | New engine plus Preston's notes |
|---|---|---|---|
| 11/28 | 8 | 1 | 1 |
| 11/27 | 7 | 4 | 4 |
| 11/25 | 6 | 2 | 1 |
| 11/24 | 4 | 3 (+1 VERIFY) | 2 (+1 VERIFY) |
| 11/23 | 7 | 5 | 5 |
| **Total** | **32** | **15** | **13** |

Every item Preston cleared on 11/28 is now clear. The one remaining 11/28 flag is the Meta Quest 3 512GB (paid $150; we sell that line for about $190). The remaining flags are real-looking: the Mossberg 500A (Preston agreed it was "a little high"), the CVA Wolf black powder rifle (60% rule), real gold melt overpays on 11/23, and Remington 30-30 ammo at $30 when we sell it for $19 a box.

## 7. Known limits and next upgrades

- **Ammo and lots.** The walk sees one line, not the box count. An ammo lot can look like an overpay until quantity is added.
- **Sales depth.** Our sold history in the warehouse starts 5/2025 (item detail) and 1/2026 (item master). Thin models fall to outside sources. The Sunday warehouse backfill keeps deepening this automatically.
- **Condition.** Bravo descriptions rarely carry condition or accessories ("tool only" vs "kit"). Preston's notes cover this case by case.
- **Possible next step.** eBay sold-listing data (Marketplace Insights) would replace asking-price listings for items we have never sold.

## 8. Files

- `Valuation Core/our_sales.py`: our-sales and diamond valuation (new)
- `Pawn Walks/valuation_rules.json` and `.py`: thresholds and rules (new)
- `Pawn Walks/run_daily_intake.py`: source order, flags, Slack wording (backup `.bak-pre-oursales-20261130`)
- `Pawn Walks/feedback/feedback_ingest.py` and `feedback_rules.py`: note reader and rules (backups `.bak-pre-oursales-20261130`; ledger backups `.bak-pre-reingest-20261130`)
