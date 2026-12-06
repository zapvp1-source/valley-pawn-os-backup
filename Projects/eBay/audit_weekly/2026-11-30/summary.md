# eBay Channel Pulse — 2026-11-30

**Window:** trailing 90 days · **Method:** live eBay Trading API, all 5 store accounts, read-only (GetMyeBaySelling, GetSellerTransactions, GetAccount, GetStore, GetItem, GetMyMessages, GetFeedback, GetBestOffers), native Mac run (`Valley Pawn OS/bin/ebay_channel_audit.py`). Nothing on eBay was changed. Listing-quality fields come from a GetItem sample (219 listings), not the bulk pull. Week-over-week base: 2026-11-23.

## Slack post (as sent)

```
eBay Channel Pulse — 2026-11-30 (weekly, trailing 90d, all 5 stores, read-only)

Headline: 381 active listings / $65,323 listed value · 497 sold units / $90,576 revenue (90d) · fees $14,242 (15.7% of revenue) · 190 listings aged >90d ($30,851) · 224 unread messages (16 return/refund)

Holding steady: no-returns 0% (GetItem-sample verified, 219 listings).

Still open (ops-policy calls, not automated): TRS Plus eligibility still 0% channel-wide (dispatch time + free returns). Promoted Listings ~$0 at 4 of 5 stores (Waynesboro, Harrisonburg, Lexington, Roanoke).

New this week:
• vs 2026-11-23: active +6, listed value +$626, 90d revenue -$3,051, fee % +0.0pt, aged >90d -7 / -$1,354, unread +14
• 90 listings sit at their 3rd markdown cut with no further scheduled action (Culpeper 70, Harrisonburg 4, Lexington 1, Roanoke 15).
• 5 video-game / console / game-accessory listings in the sample take offers (Culpeper 2, Waynesboro 2, Harrisonburg 1) — the standing rule is no offers on video games; store's call to switch off, not changed here.
• 14-day-return listings in the sample: Roanoke 2 (template default, not fixed at the source).
• 2 new negative/neutral feedback since 2026-11-23 (Roanoke, Waynesboro).
• 2 unread case/dispute-subject messages.

Full writeup: Projects/eBay/audit_weekly/2026-11-30/summary.md
```

## Per-store table

| Store | Active | Listed value | Sold 90d (units/$) | Fees 90d | Fee % | Aged >90d ($) | Days-to-sell (median) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Culpeper | 176 | $27,690 | 200 / $27,056 | $4,085 | 15.1% | $20,606 (131 listings) | 60.0 |
| Waynesboro | 61 | $12,005 | 50 / $24,438 | $3,259 | 13.3% | $3,365 (21 listings) | 5.0 |
| Harrisonburg | 22 | $9,483 | 31 / $8,677 | $1,870 | 21.5% | $2,989 (8 listings) | 6 |
| Lexington | 17 | $2,023 | 64 / $11,679 | $2,013 | 17.2% | $889 (7 listings) | 1.5 |
| Roanoke | 105 | $14,123 | 152 / $18,726 | $3,015 | 16.1% | $3,002 (23 listings) | 6.0 |
| **Channel** | **381** | **$65,323** | **497 / $90,576** | **$14,242** | **15.7%** | **$30,851 (190)** | — |

## Listing quality (GetItem sample)

| Store | Sample | Best Offer on | No-returns | TRS-eligible | Avg photos | Dispatch | Return shipping paid by |
|---|---:|---:|---:|---:|---:|---|---|
| Culpeper | 60 | 43.3% | 0.0% | 0.0% | 6.3 | {'2': 57, 'unknown': 2, '1': 1} | {'Buyer': 60} |
| Waynesboro | 60 | 45.0% | 0.0% | 0.0% | 4.7 | {'2': 60} | {'Buyer': 60} |
| Harrisonburg | 22 | 90.9% | 0.0% | 0.0% | 6.5 | {'2': 22} | {'Buyer': 22} |
| Lexington | 17 | 94.1% | 0.0% | 0.0% | 6.2 | {'2': 17} | {'Buyer': 17} |
| Roanoke | 60 | 61.7% | 0.0% | 0.0% | 4.3 | {'3': 59, 'unknown': 1} | {'Buyer': 60} |

## Reputation, offers, messages

- Culpeper: score 1396, positive 1/6/12 mo 94.7/98.5/98.5%, neg/neutral without a reply field 3, open Best Offers 0 (0 expiring 48 h), unread 69 (4 return/refund, 0 case)
- Waynesboro: score 662, positive 1/6/12 mo 95.2/99.0/99.5%, neg/neutral without a reply field 1, open Best Offers 0 (0 expiring 48 h), unread 53 (2 return/refund, 1 case)
- Harrisonburg: score 646, positive 1/6/12 mo 100.0/98.6/99.3%, neg/neutral without a reply field 2, open Best Offers 0 (0 expiring 48 h), unread 7 (0 return/refund, 0 case)
- Lexington: score 1330, positive 1/6/12 mo 100.0/100.0/99.0%, neg/neutral without a reply field 2, open Best Offers 0 (0 expiring 48 h), unread 18 (0 return/refund, 1 case)
- Roanoke: score 5827, positive 1/6/12 mo 97.1/99.0/99.0%, neg/neutral without a reply field 2, open Best Offers 0 (0 expiring 48 h), unread 77 (10 return/refund, 0 case)

## Fees by category (90d, channel)

```
{
 "insertion": 32.0,
 "final_value_fee": 13773.53,
 "other": 83.25,
 "promoted_listings": 338.98,
 "return_shipping": 13.81
}
```

## Method notes

- Feedback 'no seller response' is a known GetFeedback gap (replies sent via RespondToFeedback don't always show); the reliable record is ~/ebay_feedback_answered.json. Read the count as a ceiling, not a trend.
- Not measured (API scope gap): impressions, click-through, conversion, seller level / Top Rated (see the monthly ratings sweep).
- The claude.ai 'eBay Channel Pulse' artifact is NOT refreshed by this native run (a Mac script cannot publish it).
- Store errors: none
