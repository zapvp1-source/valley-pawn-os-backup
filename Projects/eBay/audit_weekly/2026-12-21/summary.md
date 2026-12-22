# eBay Channel Pulse — 2026-12-21

**Window:** trailing 90 days · **Method:** live eBay Trading API, all 5 store accounts, read-only (GetMyeBaySelling, GetSellerTransactions, GetAccount, GetStore, GetItem, GetMyMessages, GetFeedback, GetBestOffers), native Mac run (`Valley Pawn OS/bin/ebay_channel_audit.py`). Nothing on eBay was changed. Listing-quality fields come from a GetItem sample (237 listings), not the bulk pull. Week-over-week base: 2026-12-14.

## Slack post (as sent)

```
eBay Channel Pulse — 2026-12-21 (weekly, trailing 90d, all 5 stores, read-only)

Headline: 413 active listings / $72,751 listed value · 449 sold units / $86,400 revenue (90d) · fees $13,228 (15.3% of revenue) · 179 listings aged >90d ($24,896) · 210 unread messages (18 return/refund)

Holding steady: no-returns 0% (GetItem-sample verified, 237 listings).

Still open (ops-policy calls, not automated): TRS Plus eligibility still 0% channel-wide (dispatch time + free returns). Promoted Listings ~$0 at 4 of 5 stores (Waynesboro, Harrisonburg, Lexington, Roanoke).

New this week:
• vs 2026-12-14: active +9, listed value +$1,963, 90d revenue -$3,428, fee % -0.2pt, aged >90d -6 / -$1,600, unread -9
• 1 open Best Offer expiring within 48 h (Harrisonburg x1) — none answered yet, needs a pricing call.
• 97 listings sit at their 3rd markdown cut with no further scheduled action (Culpeper 73, Harrisonburg 5, Lexington 2, Roanoke 17).
• 4 video-game / console / game-accessory listings in the sample take offers (Culpeper 1, Waynesboro 1, Harrisonburg 1, Roanoke 1) — the standing rule is no offers on video games; store's call to switch off, not changed here.
• 4 unread case/dispute-subject messages.

Full writeup: Projects/eBay/audit_weekly/2026-12-21/summary.md
```

## Per-store table

| Store | Active | Listed value | Sold 90d (units/$) | Fees 90d | Fee % | Aged >90d ($) | Days-to-sell (median) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Culpeper | 196 | $33,130 | 159 / $22,005 | $3,202 | 14.6% | $17,751 (128 listings) | 12 |
| Waynesboro | 56 | $11,151 | 50 / $23,685 | $3,035 | 12.8% | $1,432 (14 listings) | 7.0 |
| Harrisonburg | 46 | $14,474 | 30 / $9,013 | $1,937 | 21.5% | $2,476 (6 listings) | 9.5 |
| Lexington | 15 | $1,984 | 55 / $9,973 | $1,620 | 16.2% | $709 (7 listings) | 1 |
| Roanoke | 100 | $12,012 | 155 / $21,723 | $3,434 | 15.8% | $2,528 (24 listings) | 7 |
| **Channel** | **413** | **$72,751** | **449 / $86,400** | **$13,228** | **15.3%** | **$24,896 (179)** | — |

## Listing quality (GetItem sample)

| Store | Sample | Best Offer on | No-returns | TRS-eligible | Avg photos | Dispatch | Return shipping paid by |
|---|---:|---:|---:|---:|---:|---|---|
| Culpeper | 60 | 33.3% | 0.0% | 0.0% | 6.6 | {'2': 57, 'unknown': 3} | {'Buyer': 60} |
| Waynesboro | 56 | 35.7% | 0.0% | 0.0% | 4.6 | {'2': 56} | {'Buyer': 56} |
| Harrisonburg | 46 | 45.7% | 0.0% | 0.0% | 5.3 | {'2': 46} | {'Buyer': 46} |
| Lexington | 15 | 93.3% | 0.0% | 0.0% | 6.5 | {'2': 15} | {'Buyer': 15} |
| Roanoke | 60 | 51.7% | 0.0% | 0.0% | 4.3 | {'3': 60} | {'Buyer': 60} |

## Reputation, offers, messages

- Culpeper: score 1419, positive 1/6/12 mo 100.0/98.5/98.5%, neg/neutral without a reply field 3, open Best Offers 0 (0 expiring 48 h), unread 57 (2 return/refund, 2 case)
- Waynesboro: score 671, positive 1/6/12 mo 93.3/99.0/99.5%, neg/neutral without a reply field 1, open Best Offers 0 (0 expiring 48 h), unread 49 (2 return/refund, 0 case)
- Harrisonburg: score 649, positive 1/6/12 mo 100.0/98.5/99.3%, neg/neutral without a reply field 2, open Best Offers 1 (1 expiring 48 h), unread 4 (0 return/refund, 0 case)
- Lexington: score 1333, positive 1/6/12 mo 100.0/100.0/99.0%, neg/neutral without a reply field 2, open Best Offers 0 (0 expiring 48 h), unread 24 (0 return/refund, 1 case)
- Roanoke: score 5854, positive 1/6/12 mo 97.3/99.0/99.0%, neg/neutral without a reply field 2, open Best Offers 0 (0 expiring 48 h), unread 76 (14 return/refund, 1 case)

## Fees by category (90d, channel)

```
{
 "insertion": 31.7,
 "final_value_fee": 12929.79,
 "promoted_listings": 152.3,
 "other": 83.25,
 "return_shipping": 30.63
}
```

## Method notes

- Feedback 'no seller response' is a known GetFeedback gap (replies sent via RespondToFeedback don't always show); the reliable record is ~/ebay_feedback_answered.json. Read the count as a ceiling, not a trend.
- Not measured (API scope gap): impressions, click-through, conversion, seller level / Top Rated (see the monthly ratings sweep).
- The claude.ai 'eBay Channel Pulse' artifact is NOT refreshed by this native run (a Mac script cannot publish it).
- Store errors: none
