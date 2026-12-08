# eBay Channel Pulse — 2026-12-07

**Window:** trailing 90 days · **Method:** live eBay Trading API, all 5 store accounts, read-only (GetMyeBaySelling, GetSellerTransactions, GetAccount, GetStore, GetItem, GetMyMessages, GetFeedback, GetBestOffers), native Mac run (`Valley Pawn OS/bin/ebay_channel_audit.py`). Nothing on eBay was changed. Listing-quality fields come from a GetItem sample (218 listings), not the bulk pull. Week-over-week base: 2026-11-30.

## Slack post (as sent)

```
eBay Channel Pulse — 2026-12-07 (weekly, trailing 90d, all 5 stores, read-only)

Headline: 369 active listings / $62,894 listed value · 479 sold units / $89,519 revenue (90d) · fees $13,995 (15.6% of revenue) · 183 listings aged >90d ($27,458) · 244 unread messages (13 return/refund)

Holding steady: no-returns 0% (GetItem-sample verified, 218 listings).

Still open (ops-policy calls, not automated): TRS Plus eligibility still 0% channel-wide (dispatch time + free returns). Promoted Listings ~$0 at 4 of 5 stores (Waynesboro, Harrisonburg, Lexington, Roanoke).

New this week:
• vs 2026-11-30: active -12, listed value -$2,429, 90d revenue -$1,058, fee % -0.1pt, aged >90d -7 / -$3,393, unread +20
• 2 open Best Offers expiring within 48 h (Roanoke x2) — none answered yet, needs a pricing call.
• 105 listings sit at their 3rd markdown cut with no further scheduled action (Culpeper 78, Harrisonburg 6, Lexington 3, Roanoke 18).
• 3 video-game / console / game-accessory listings in the sample take offers (Waynesboro 2, Roanoke 1) — the standing rule is no offers on video games; store's call to switch off, not changed here.
• 14-day-return listings in the sample: Roanoke 2 (template default, not fixed at the source).
• 1 unread case/dispute-subject messages.

Full writeup: Projects/eBay/audit_weekly/2026-12-07/summary.md
```

## Per-store table

| Store | Active | Listed value | Sold 90d (units/$) | Fees 90d | Fee % | Aged >90d ($) | Days-to-sell (median) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Culpeper | 169 | $28,619 | 181 / $24,618 | $3,656 | 14.9% | $18,820 (126 listings) | 50 |
| Waynesboro | 58 | $11,120 | 50 / $23,873 | $3,170 | 13.3% | $2,530 (19 listings) | 5.0 |
| Harrisonburg | 24 | $9,720 | 32 / $9,058 | $1,961 | 21.7% | $2,546 (7 listings) | 8.5 |
| Lexington | 16 | $1,825 | 61 / $11,072 | $1,879 | 17.0% | $730 (7 listings) | 2 |
| Roanoke | 102 | $11,611 | 155 / $20,898 | $3,328 | 15.9% | $2,832 (24 listings) | 7 |
| **Channel** | **369** | **$62,894** | **479 / $89,519** | **$13,995** | **15.6%** | **$27,458 (183)** | — |

## Listing quality (GetItem sample)

| Store | Sample | Best Offer on | No-returns | TRS-eligible | Avg photos | Dispatch | Return shipping paid by |
|---|---:|---:|---:|---:|---:|---|---|
| Culpeper | 60 | 38.3% | 0.0% | 0.0% | 6.7 | {'2': 58, 'unknown': 2} | {'Buyer': 60} |
| Waynesboro | 58 | 44.8% | 0.0% | 0.0% | 4.7 | {'2': 58} | {'Buyer': 58} |
| Harrisonburg | 24 | 83.3% | 0.0% | 0.0% | 6.2 | {'2': 24} | {'Buyer': 24} |
| Lexington | 16 | 93.8% | 0.0% | 0.0% | 6.2 | {'2': 16} | {'Buyer': 16} |
| Roanoke | 60 | 58.3% | 0.0% | 0.0% | 4.0 | {'3': 60} | {'Buyer': 60} |

## Reputation, offers, messages

- Culpeper: score 1408, positive 1/6/12 mo 94.9/98.5/98.5%, neg/neutral without a reply field 3, open Best Offers 0 (0 expiring 48 h), unread 71 (2 return/refund, 0 case)
- Waynesboro: score 665, positive 1/6/12 mo 94.7/99.0/99.5%, neg/neutral without a reply field 1, open Best Offers 0 (0 expiring 48 h), unread 56 (2 return/refund, 0 case)
- Harrisonburg: score 648, positive 1/6/12 mo 100.0/98.6/99.3%, neg/neutral without a reply field 2, open Best Offers 0 (0 expiring 48 h), unread 12 (0 return/refund, 0 case)
- Lexington: score 1331, positive 1/6/12 mo 100.0/100.0/99.0%, neg/neutral without a reply field 2, open Best Offers 0 (0 expiring 48 h), unread 22 (0 return/refund, 1 case)
- Roanoke: score 5834, positive 1/6/12 mo 96.8/99.0/99.0%, neg/neutral without a reply field 2, open Best Offers 2 (2 expiring 48 h), unread 83 (9 return/refund, 0 case)

## Fees by category (90d, channel)

```
{
 "insertion": 31.7,
 "final_value_fee": 13609.24,
 "promoted_listings": 258.33,
 "other": 83.25,
 "return_shipping": 12.45
}
```

## Method notes

- Feedback 'no seller response' is a known GetFeedback gap (replies sent via RespondToFeedback don't always show); the reliable record is ~/ebay_feedback_answered.json. Read the count as a ceiling, not a trend.
- Not measured (API scope gap): impressions, click-through, conversion, seller level / Top Rated (see the monthly ratings sweep).
- The claude.ai 'eBay Channel Pulse' artifact is NOT refreshed by this native run (a Mac script cannot publish it).
- Store errors: none
