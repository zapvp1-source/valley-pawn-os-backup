# Bald Rock Guest Review Automation — Run 2026-12-03

**Task:** Scheduled guest-review task for Mountain Luxury (282 Bald Rock Road). For every guest
checked out in the last 3 days with a Confirmed reservation, leave a 5-star host review
(Airbnb) / 5-star guest rating (VRBO) with a warm public comment, unless the Guesty conversation
thread showed issues (damage, rule violations, complaints, payment disputes) — in which case skip
and flag.

## Result: 0 checkouts in the last 3 days. The one open question (Lina Nino) is now definitively CLOSED.

**Guesty (Reservations report → Past Bookings, filter `Check-out Is in the last 3 days` +
`Status In Confirmed`, Mountain Luxury listing):** 0 rows. Widened to 7 days as a sanity check —
still only 1 row, Lina Nino (HMC5WQ2P5R, Airbnb), check-out Nov 28 2026, 5 days before this run.
Outside the 3-day window but inside Airbnb's 14-day review deadline (~Dec 12), so worth resolving
rather than ignoring.

**Background — this was already an open conflict in the register.** The 2026-11-30 run (this
folder's prior STATUS file) found via `airbnb.com/users/reviews?show_reviews_by_you=true&context=host`
that Lina's 5-star review was already posted ("Nobody to review right now"). A 2026-12-01 9:52 PM
fleet note then claimed the review still needed doing and the button wasn't showing in the web
dashboard, which created an unresolved evidence conflict (logged in Life OS/OPEN_ITEMS_REGISTER.md,
held out of the 12/2 brief pending re-check "by day 3").

**This run independently re-verified via the same authoritative page:** navigated directly to
`airbnb.com/users/reviews?show_reviews_by_you=true&context=host` (skipped the Today tab /
Reservations / Messages / Calendar hunt this time, per the 11/30 run's own note — confirmed
again today that none of those surfaces a "leave a review" composer for a stay this many days
past checkout). Result, unchanged from 11/30:
- "Reviews to write" → **"Nobody to review right now."**
- "Past reviews you've written" → Lina's review at the top: *"Lina and her group were wonderful
  guests at Mountain Luxury. Communication was easy and friendly throughout the stay, and they
  left the home in great condition. They took great care of the property an... Read more"* —
  posted November 2026, **8 days left to edit** (consistent with ~11 days left on 11/30, i.e.
  the same single review, not a re-post).

**Conclusion: the 12/1 9:52 PM claim was mistaken** (almost certainly the web dashboard's
Today-tab/Reservations surfaces genuinely don't show a pending-review card this far past
checkout, which reads as "the button is missing" if you're looking there instead of at
`/users/reviews`). The review was done on or before 11/30 and nothing further is needed. Logged
the resolution to Life OS/OPEN_ITEMS_REGISTER.md (2026-12-03 ~11:25 AM ET row) so the conflict
stops recurring in future briefs.

**Guesty thread (Lina Nino) re-read for completeness:** clean — two ordinary guest questions
(speakers for Thanksgiving dinner, nearest grocery store), no damage/rule violations/complaints/
payment disputes. Would have been a clear 5-star candidate if not already done.

**VRBO** (`vrbo.com/supply/reviews/post-stay-reviews?propertyId=119604391`): most recent entry
(Kathleen Remley, Sep 27 2026) already shows a submitted rating and "You would rent to ... again"
response filled in — nothing newer, nothing pending.

## Next run
Keep checking `airbnb.com/users/reviews?show_reviews_by_you=true&context=host` ("Reviews to
write") first — it is the fast, authoritative source, confirmed working two runs in a row now.
Do not treat a missing card on the Today tab / Reservations / Messages / Calendar as evidence a
review is outstanding; it is not where the composer lives this far past checkout.

Claude in Chrome reachable throughout — no retries needed, no failures to log. Nothing written to
the fleet failure ledger (not a failure). Per the scheduled-routine notification policy, no push
notification sent — the only open item (Lina Nino) resolved to "already done," so nothing
actionable surfaced.
