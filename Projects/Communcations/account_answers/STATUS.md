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

## 12/20
- Shadow job is now a persistent watcher (KeepAlive): polls the newest 10 conversations per store every 3 s; heartbeat
  fleet/state/account_answers_watch.json; seconds-to-catch per message in fleet/state/account_answers_latency.jsonl.
- Reviewed ALL 1,013 replay messages (incl. the 589 left alone). Added missed patterns: "when was it due", "what I owe",
  "how much longer can you hold it", "can I pay Wednesday / pay Thursday if that's ok", "have loans with you",
  "happen to have", "prices on a ps5", "what laptops do you have"; any gun on an account or stock question -> staff.
  Replay after: 41 acted on, all hand-checked correct.
- Facebook Messenger: 0 of ~12,200 Chekkit API conversations in 90 days are Messenger, yet fb-inbox-replies sees Messenger
  threads "already handled in Chekkit" -> Messenger IS in the Chekkit inbox but the Chekkit API does not return it.
  Options: Chekkit webhooks (push, instant, need a public receiver) or Meta page inbox directly.
- Unanswered texts >1 h, 14 days: ROA 19, WAY 2, CUL 1, LEX 1, HAR 0. Missed calls texted back: HAR 50 (14d) / 133 (30d) highest.

## Scope (Joshua 12/20 1:04 PM)
- PHASE 1: texts + web chat (Chekkit, built, shadow) + EMAIL + FACEBOOK MESSENGER (both still to connect; Messenger is in the
  Chekkit inbox but not its API -> Chekkit push webhooks or Meta page inbox).
- PHASE 2: interactive voice AI answering the store phones (Zoom Phone), unless an off-the-shelf product is ultra capable.
- 12/20: gun + ammo stock questions ARE answered (guns add photo ID + background check line; ammo doesn't); budget filter
  ("pistol under $300"). Guns on a customer's own pawn -> staff. Replay: "Looking for a 9mm" -> 9mm pistols with prices.

## LIVE at Roanoke — 2026-12-20 1:30 PM (Joshua 1:14 PM: "yes lets go live", Roanoke test store)
- fleet/account_answers_config.json live_stores ["ROA"] (remove to stop; read every message). Other 4 stores: shadow.
- Sends via Chekkit API POST /v1/messages from the store number into the customer's thread (staff see it). Respects the fleet
  publish guard, staff numbers, 80 sends/day cap, one "send name + birthday" ask per customer per 12 h.
- Flow: account question -> ask for name + birthday (MM/DD) -> customer replies "Name 3/20" -> verified: loans/layaways as of
  last night; not verified: "please call the store at (540) 562-0776". Stock question -> item/price/store list.
- chekkit_ai_responder.py skips exactly those messages (_acct_answers_owns); host selfcheck PASS 1:35 PM. Everything else
  at Roanoke and all other stores still answered by the existing responder.
- Receipts: fleet/receipts/account-answers.jsonl. Per-message log with outcome: fleet/ai_responder/account-shadow-YYYY-MM-DD.md.
  Seconds-to-catch: fleet/state/account_answers_latency.jsonl. Heartbeat: fleet/state/account_answers_watch.json.
- Known gap: a reply of just a birthday with no name ("3/20") is not matched; the existing responder answers it.
- Rollback: backups fleet/_backups/*.bak-pre-live-20261220 / *.bak-pre-acctanswers-20261220.

## Live end-to-end test — 2026-12-20 1:31 PM (from Joshua's phone to Roanoke (540) 562-0776)
- Test account (NOT in Bravo): TEST CUSTOMER, ROA, phone 804-930-4221, birthday 01/15; loans LT-TEST000001 (PS5, due +20 days),
  LT-TEST000002 (drill, 5 days past due), layaway VP-TEST-01 (chain, $325 balance). Defined in fleet/account_answers_config.json
  test_accounts; added on every hourly build. Joshua's number is in test_numbers so it gets replies despite being staff.
- "Do you have a PS5?" -> in-stock answer in 1 s. "When is my loan due?" -> ask for name + birthday in 2 s.
  "Test Customer 1/15" -> verified account answer in 3 s (past-due loan flagged). No second reply from the old responder.
  Read back from the live Chekkit thread (bin/chekkit_thread_peek.py ROA 8049304221).

## Live refresh on the old Mac (when Bravo's second admin key arrives) — Joshua 12/20 3:55 PM
- Before starting a live Bravo lookup, send the holding text right away:
  "Got it - checking your account live now. This takes about a minute. (Automated reply)"
  then the fresh answer. Config: fleet/account_answers_config.json live_refresh (enabled=false until the old Mac is ready).

## 12/21 rebuild timing fix
- Nightly files land ~3:45-5:00 AM (in-stock ~7:07). 12/21 the build waited on a late ROA reminder-phones (9:44) and ran
  hourly, so account answers used 12/19 data until 10:29. Now: build checks every 5 min, rebuilds only when inputs change,
  each store refreshes on its own loan + layaway files (phones come from all lists on disk). Expected refresh ~4:00-5:00 AM.
  meta as_of_by_store records each store's data date. Backup fleet/_backups/build_accounts.py.bak-pre-perstore-20261221.
- Replies sent since go-live (12/20 1:30 PM -> 12/21 11:30 AM): 3, all from Joshua's live test. Roanoke had 1 customer message, not an account/stock question.

## 12/21 first real Roanoke customer (...9675, 1:26 PM) + fix
- Asked about an extension; we sent the ask; she replied in TWO texts ("Katina Whorley" / "3/20/1986"); engine only matched
  one-text replies, and the old responder treated the joined text as ours and skipped -> no answer; Joshua assigned to staff 1:37.
- Fix 3:30 PM: customer texts after our ask (30 min) are combined before verifying; item descriptions cut before serial numbers.
  Live test 3:31 PM from Joshua's phone (name and birthday in separate texts): verified answer 1 s after the birthday.

## 12/21 3:50 PM — "never silent" rules (Joshua: must be super accurate and functional for the customer)
- After our ask, every customer text in the next 30 min is read together (any order/format: "Name 1/15", "1/15" + "Name",
  "born Jan 15th", "01-15-1980"): verified -> account; no match -> "please call the store at <phone>"; birthday only ->
  ask for full name; name only -> wait 2 min, then ask for birthday. Ask cooldown 10 min (was 12 h).
- Old responder steps aside only when this engine actually SENT to that customer (or is about to, < 90 s); otherwise it
  answers as before. (12/21 1:26 PM it stepped aside on a guess and the customer got nothing.)
- Live test 3:49-3:52 PM (Joshua's phone): layaway question -> ask (2 s); name only -> birthday prompt at 2 min;
  "Jan 15th" -> verified answer (1 s). No double reply. Backups *.bak-pre-nosilence-20261221.

## 12/22 9:40 AM — LIVE AT ALL 5 STORES (Joshua: 'turn on all the stores so we can get some better data')

## 12/23 status
- All 5 stores live since 12/22 9:40 AM: 83 customer messages, 1 reply sent (WAY web chat, apple laptops, 2 s), 3 correctly left to staff, 0 wrong. 1 Chekkit rate-limit blip, recovered.
- Fix 11:40 AM: in-stock replies list the customer's own store first.

## 12/26 status + in-stock matcher fix (1:15 PM)
- 12/22 9:40 AM -> 12/25: 163 customer messages read (median 1.5 s). In-stock answers sent: 2 (both WAY, apple laptops). Account answers sent: 0 (no customer asked an account question). Left to staff: 6.
- Miss found: 12/23 WAY "Hey what is the price on chainsaws if y'all have any" got no answer while 69 chainsaws were in stock; greeting/filler words were treated as part of the item name.
- Fix in instock.py (backup instock.py.bak-pre-filler-20261226): filler words ignored (FILLER set), plural consoles ("PlayStation 5s", "switches") recognised, "tvs" = television. Replay of every logged stock question + 15 test phrases: 8 more answered, 0 changed for the worse; sell/loan/layaway phrasing still goes to staff.
- NOT LIVE YET: the watcher loads instock.py at start; the restart job was not run. Takes effect at the watcher's next restart.
- PS5 questions (12/24 HAR) correctly left to staff: the only two PS5 consoles on file are marked missing/broken.
