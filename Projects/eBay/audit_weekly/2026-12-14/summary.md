# eBay Channel Pulse — 2026-12-14

**Window:** trailing 90 days · **Method:** live eBay Trading API, all 5 store accounts, read-only (GetMyeBaySelling, GetSellerTransactions, GetAccount, GetStore, GetItem, GetMyMessages, GetFeedback, GetBestOffers), native Mac run (`Valley Pawn OS/bin/ebay_channel_audit.py`). Nothing on eBay was changed. Listing-quality fields come from a GetItem sample (226 listings), not the bulk pull. Week-over-week base: 2026-12-07.

## Slack post (as sent)

```
eBay Channel Pulse — 2026-12-14 (weekly, trailing 90d, all 5 stores, read-only)

Headline: 404 active listings / $70,789 listed value · 471 sold units / $89,828 revenue (90d) · fees $13,935 (15.5% of revenue) · 185 listings aged >90d ($26,496) · 219 unread messages (16 return/refund)

Holding steady: no-returns 0% (GetItem-sample verified, 226 listings).

Still open (ops-policy calls, not automated): TRS Plus eligibility still 0% channel-wide (dispatch time + free returns). Promoted Listings ~$0 at 4 of 5 stores (Waynesboro, Harrisonburg, Lexington, Roanoke).

New this week:
• vs 2026-12-07: active +35, listed value +$7,894, 90d revenue +$309, fee % -0.1pt, aged >90d +2 / -$962, unread -25
• 1 open Best Offer expiring within 48 h (Roanoke x1) — none answered yet, needs a pricing call.
• 102 listings sit at their 3rd markdown cut with no further scheduled action (Culpeper 76, Harrisonburg 6, Lexington 2, Roanoke 18).
• 5 video-game / console / game-accessory listings in the sample take offers (Culpeper 2, Waynesboro 2, Roanoke 1) — the standing rule is no offers on video games; store's call to switch off, not changed here.
• 1 unread case/dispute-subject messages.

Full writeup: Projects/eBay/audit_weekly/2026-12-14/summary.md
```

## Per-store table

| Store | Active | Listed value | Sold 90d (units/$) | Fees 90d | Fee % | Aged >90d ($) | Days-to-sell (median) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Culpeper | 197 | $34,191 | 171 / $22,916 | $3,380 | 14.7% | $18,930 (132 listings) | 25 |
| Waynesboro | 57 | $10,508 | 53 / $25,041 | $3,238 | 12.9% | $1,558 (16 listings) | 8 |
| Harrisonburg | 35 | $13,189 | 31 / $9,303 | $2,013 | 21.6% | $2,546 (7 listings) | 6 |
| Lexington | 14 | $1,634 | 61 / $11,176 | $1,889 | 16.9% | $619 (6 listings) | 2 |
| Roanoke | 101 | $11,267 | 155 / $21,392 | $3,415 | 16.0% | $2,843 (24 listings) | 6 |
| **Channel** | **404** | **$70,789** | **471 / $89,828** | **$13,935** | **15.5%** | **$26,496 (185)** | — |

## Listing quality (GetItem sample)

| Store | Sample | Best Offer on | No-returns | TRS-eligible | Avg photos | Dispatch | Return shipping paid by |
|---|---:|---:|---:|---:|---:|---|---|
| Culpeper | 60 | 43.3% | 0.0% | 0.0% | 7.0 | {'2': 59, 'unknown': 1} | {'Buyer': 60} |
| Waynesboro | 57 | 38.6% | 0.0% | 0.0% | 4.5 | {'2': 57} | {'Buyer': 57} |
| Harrisonburg | 35 | 57.1% | 0.0% | 0.0% | 5.7 | {'2': 35} | {'Buyer': 35} |
| Lexington | 14 | 92.9% | 0.0% | 0.0% | 6.1 | {'2': 14} | {'Buyer': 14} |
| Roanoke | 60 | 58.3% | 0.0% | 0.0% | 4.2 | {'3': 60} | {'Buyer': 60} |

## Reputation, offers, messages

- Culpeper: score 1414, positive 1/6/12 mo 100.0/98.5/98.5%, neg/neutral without a reply field 3, open Best Offers 0 (0 expiring 48 h), unread 64 (2 return/refund, 0 case)
- Waynesboro: score 666, positive 1/6/12 mo 92.9/99.0/99.5%, neg/neutral without a reply field 1, open Best Offers 0 (0 expiring 48 h), unread 50 (2 return/refund, 0 case)
- Harrisonburg: score 648, positive 1/6/12 mo 100.0/98.6/99.3%, neg/neutral without a reply field 2, open Best Offers 0 (0 expiring 48 h), unread 6 (0 return/refund, 0 case)
- Lexington: score 1332, positive 1/6/12 mo 100.0/100.0/99.0%, neg/neutral without a reply field 2, open Best Offers 0 (0 expiring 48 h), unread 26 (0 return/refund, 1 case)
- Roanoke: score 5844, positive 1/6/12 mo 97.0/99.0/99.0%, neg/neutral without a reply field 2, open Best Offers 1 (1 expiring 48 h), unread 73 (12 return/refund, 0 case)

## Fees by category (90d, channel)

```
{
 "final_value_fee": 13609.72,
 "insertion": 31.7,
 "promoted_listings": 197.43,
 "other": 83.25,
 "return_shipping": 12.45
}
```

## Method notes

- Feedback 'no seller response' is a known GetFeedback gap (replies sent via RespondToFeedback don't always show); the reliable record is ~/ebay_feedback_answered.json. Read the count as a ceiling, not a trend.
- Not measured (API scope gap): impressions, click-through, conversion, seller level / Top Rated (see the monthly ratings sweep).
- The claude.ai 'eBay Channel Pulse' artifact is NOT refreshed by this native run (a Mac script cannot publish it).
- Store errors: none
