# Bald Rock Guest Review Automation — Run 2026-11-30

**Task:** Scheduled guest-review task for Mountain Luxury (282 Bald Rock Road). For every guest
checked out in the last 3 days with a Confirmed reservation, leave a 5-star host review
(Airbnb) / 5-star guest rating (VRBO) with a warm public comment, unless the Guesty conversation
thread showed issues (damage, rule violations, complaints, payment disputes) — in which case skip
and flag.

## Result: 0 new reviews needed this run — the only checkout since the prior logged run was already reviewed.

**Coverage gap note:** the prior logged STATUS file in this folder is 2026-11-21 (9 days back).
Widened the Guesty check-out filter to the last 10 days (instead of the standard 3) specifically
to bridge that gap and make sure nothing fell through.

**Checked (Guesty → Reservations report → Past Bookings view, filter changed to `Check-out Is in
the last 10 days` + `Status In Confirmed`, listing Mountain Luxury / Mountain Valley Luxury with
Pool and Hot Tub, sorted by Check-out descending):** Already signed in (no login step needed).
Exactly 1 row — **Lina Nino** (HMC5WQ2P5R, Airbnb — HM prefix no dash confirms the channel, also
shown directly on the reservation as "Channel: Airbnb"), 6 adults, check-in Nov 25 2026 4:00 PM,
check-out Nov 28 2026 10:00 AM. Filter change was not saved to the shared view.

**Conversation thread review (Lina Nino):** Read the full Guesty inbox thread end to end, booking
confirmation (Oct 17) through the post-stay thank-you/review-request template (Nov 29). Age-30
policy confirmed early (she agreed to send verification). Two friendly in-stay questions — "does
the house have speakers for Thanksgiving dinner" (answered: use the living-room TV) and "closest
full grocery store" (answered: Food Lion nearby) — both the kind of ordinary guest question the
task brief says doesn't count as an issue. No damage, no rule violations, no complaints, no
payment dispute. Guest told the host on arrival day they'd be driving down from DC for Thanksgiving
and nothing in the thread suggests any problem during the stay. Clear candidate for the 5-star
review.

**Airbnb — review already completed, not by this run.** Could not find a "Leave a review" card
anywhere in the current Airbnb hosting UI for Lina (checked: Today tab/Today+Upcoming sub-tabs,
Reservations → Completed → Details modal and its Guests sub-panel, Lina's guest profile, the
Messages thread + its "Conversation actions" panel, Calendar). Instead found the review via
**Profile → "Show reviews I've written" → `airbnb.com/users/reviews?show_reviews_by_you=true` →
"Reviews by you"**: "Reviews to write" section reads **"Nobody to review right now"** (i.e.
nothing outstanding for any guest), and "Past reviews you've written" shows, at the top (most
recent):

> **Lina — November 2026** — "Lina and her group were wonderful guests at Mountain Luxury.
> Communication was easy and friendly throughout the stay, and they left the home in great
> condition. They took great care of the property an... (Read more)" — *Edit (11 days left to
> edit)*. Private feedback: "Thanks so much for staying with us, Lina! It was a pleasure hosting
> you and your group for Thanksgiving. Hope to see you again at Mountain Luxury sometime. Best,
> Joshua"

5-star tone, matches the standard template (names the guest, praises communication/care of the
home, warm sign-off). This is the host review already submitted — not duplicated or resubmitted
(Airbnb doesn't support a second host review per stay, and "Nobody to review right now" confirms
there's nothing left pending). The reservation list still shows Lina's status as "Awaiting guest
review" — that refers to the *guest's* review of the property, not our review of her, and is
outside this task's scope (confirmed separately via Guesty's "Guest's public review date is in
the last 14 days" safety-net view: 0 rows, i.e. she hasn't posted her public review of the stay
yet — nothing for the host side to do about that).

**Note for future runs — where the write-review flow actually lives:** this run spent real effort
hunting for a working "leave a review" button before finding it. The UI path Airbnb's own help
center documents (`airbnb.com/help/article/3531`) is **Profile → Show reviews I've written →
"Reviews to write"** (equivalently `airbnb.com/users/reviews?show_reviews_by_you=true&context=host`),
NOT the Today-tab follow-up card this skill's runbook describes — that card did not appear this
time even two days after checkout, on a listing with 41 total reviews. Check this URL directly
first next time, before hunting through Today/Reservations/Messages.

**VRBO (vrbo.com/supply/reviews/post-stay-reviews, propertyId 119604391):** Applied the "Need
rating" filter directly — result: "No reviews found for property." Zero pending VRBO guest
ratings.

## Conclusion
0 guests reviewed by this run (Lina Nino's 5-star Airbnb review already completed by a prior,
unlogged run or automation; VRBO had nothing pending). 0 guests skipped for cause. No review-window
(14-day Airbnb expiry) at risk — Lina's review is already posted.

## Next run
Nothing outstanding for Bald Rock guest reviews as of this run. Next run should go straight to
`airbnb.com/users/reviews?show_reviews_by_you=true&context=host` to check "Reviews to write"
first, then do the standard Guesty 3-day checkout scan and VRBO "Need rating" check. If the
logged-run cadence keeps leaving multi-day gaps, flag that pattern to Joshua as a scheduling
question (this run did not treat it as a failure — nothing was missed — but repeated gaps are
worth his attention).

Claude in Chrome reachable throughout — no retries needed, no failures to log. Nothing written to
the fleet failure ledger (this was not a failure). Per the scheduled-routine notification policy,
no push notification was sent — nothing changed, nothing actionable, so staying silent is correct.
