# Customer account answers — status

Owner: Fleet MGMT Agent project. Intake row: Valley Pawn OS/fleet/FLEET_INTAKE.md 2026-12-18 11:20.

## Built 2026-12-19 (practice mode; nothing sends to customers)
- `build_accounts.py` builds `accounts.sqlite` from files the Bravo pipeline ALREADY pulls (no new Bravo work, no new key):
  open loans (`loan-reminders`, nightly), active layaways with real balance (`layaway-detail-panel`, nightly),
  phones (`forfeiture-winback-comparison-contacts` weekly + `chekkit-invites-range` + `reminder-phones` nightly),
  birthdays (`forfeiture-winback-comparison-birthdays`, weekly; Bravo gives MONTH + DAY only, no year).
- `answer.py` answers in milliseconds: phone -> customer; stated name must match; birthday (month/day) must match
  before any account detail; carries "as of" date; payoff/extension amounts only in store.
- `test_answer.py`: 8 safety checks, all pass on 12/18 data.
- Native agent `com.valleypawn.account-answers-build` (hourly, bin/account_answers_build.sh): rebuild -> test -> swap in only on pass.

## Coverage on 12/18 data
- Open tickets found vs Bravo month-end count: CUL 742/766, HAR 686/695, LEX 439/448, ROA 794/836, WAY 709/733 (97%).
  So the bot NEVER says "you have no loans"; anything not found goes to staff.
- Loan/layaway customers with a phone: 98.7-99.5% by store; with phone + birthday: 97.0-98.6%.
- 349 phone numbers are shared by 2+ people (households): the stated name picks the person; if still ambiguous -> staff.

## Open
1. Verification uses birthday month+day (Bravo's customer report has no birth year). Joshua's phone policy says name + DOB.
2. Hook to Chekkit inbound texts (practice log first, then live) — after Joshua OKs live.
3. In-stock answers BUILT 12/19 (`instock.py`, practice): newest `<date>_ALL_instock.csv`; sellable only (status INVENTORY,
   not MISSING/BROKEN/SCRAP/EBAY); consoles matched on description/model + price floor (Bravo has miscategorized items);
   firearms/ammo -> store; never says "we don't have it". 12/18 check: PS5 -> Waynesboro disc $549.99 (2 others are
   MISSING/BROKEN, correctly skipped). Not yet hooked to texts.
4. Lookup-only Bravo on the old Mac (second license; admin key requested from Bravo 12/19) for same-day refresh only.

## Old Mac (12/19 11:53, from the new Mac host)
- Mac-Studio-2.local = 10.0.0.62 wired (also 10.0.0.59 Wi-Fi). Screen Sharing ON. Remote Login (SSH) OFF.
- 10.0.0.236 (OpenSSH 9.8) is NOT the old Mac.
- Still to set on it: Remote Login on; Energy: prevent sleep + start after power failure. Then lookup-only Bravo VM once the key/license arrives.
- First native build ran on the Mac 11:55: table swapped in, tests passed.

## Channels + end-to-end test (12/19 ~2:50 PM)
- Channels it reads: everything in Chekkit, all 5 stores = store text numbers ("phone", 990 msgs/14 days) + website chat ("webchat", 23).
  Facebook Messenger is NOT in Chekkit (separate fb-inbox-replies job) - not covered.
- Shadow agent com.valleypawn.account-answers-shadow (every 2 min, bin/account_answers_shadow.py, NO send code) logs to
  Valley Pawn OS/fleet/ai_responder/account-shadow-YYYY-MM-DD.md. The live AI responder is unchanged.
- End-to-end replay of 14 days of real messages (1,013): 23 acted on; 8 would get a reply (5 in-stock answers: iPads, Xboxes, Wii,
  Meta Quest, gaming laptops; 3 "reply with name + birthday" asks: extend loan, past due, which item is past due); 15 left to staff
  (statements, upset customers, guns, PS5 Pro not in stock, unclear item). Reviewed by hand: no wrong replies on the 3rd pass.
  Fixed along the way: reactions, new-loan inquiries, price talk, "how much is the X", WII vs WWII, plurals, PS5 Pro.
- Not yet tested live: the second step (customer replies with name + birthday -> account answer) only on real data offline (8/8).
## To go live (Joshua)
- Live responder rule from 10/25 says account details are never given by text and require full name + full DOB + phone; it also never
  quotes prices. Going live needs that rule changed, and a decision on birthday month/day (Bravo report has no year).
