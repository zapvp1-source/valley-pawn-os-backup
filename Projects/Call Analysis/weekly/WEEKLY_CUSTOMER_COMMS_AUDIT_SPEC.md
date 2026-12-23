# Weekly Customer Communication Audit — spec (approved by Joshua 2026-12-22)

**Asked by Joshua 12/22:** one weekly audit that shows whether customers get what they need when they contact us on any channel: email, Chekkit texts, web chat, incoming and outgoing calls. Numbers and quality both. The existing weekly customer call review folds into it. 12/22 09:43: "you all handle this, get it up and running."

**Who builds it:** Fleet MGMT Agent project (two rows in `Valley Pawn OS/fleet/FLEET_INTAKE.md`, 2026-12-22 09:55). The Communcations Agent project owns this spec and checks the first edition against the raw data.

## What it replaces and what stays
- Replaces: "Phone & Text Review — by Store" PDF and the Monday "Weekly Call Review" email. Their call grading becomes the phone section.
- Stays separate: the Preston Phone Brief (internal calls).
- Same schedule: Monday morning, covering the prior Monday–Sunday. One PDF in Drive › Call Reviews plus one short email to Joshua. Nothing to stores or Slack channels.
- Runs next to the current review for one week before it replaces it.

## The unit is the customer, not the message
Calls, texts and chats are joined by phone number (email by address). A missed caller who got a staff text or the missed-call text and then an answer counts as reached (Joshua 10/5: if the store is texting the customer, no call back is needed). Each missed caller is counted once per store per week.

## Report layout (in this order)
1. **Three things to act on this week.**
2. **Headline table, one column per store:** customers who contacted us · answered the same business day (count and %) · still waiting at week end · overall quality score (1–5).
3. **Numbers by channel**, each vs last week and the 4-week average (table below).
4. **Quality by channel:** store scores on the five rubric points; staff and automated replies shown separately.
5. **Cuts across every store:** patterns seen at two or more stores.
6. **Per store:** most serious misses (channel, day, who, quote) and replies worth praising.
7. **Customers still waiting:** list by store, last-4 of phone, channel, what they asked, how long.

## Numbers by channel
| Channel | Source | Measured |
|---|---|---|
| Incoming calls | Zoom call history + recordings | calls while open, answered %, missed calls, missed callers (unique), never reached, holds over 3 min, calls that ended at the phone menu (got the app link = served; hung up = lost) |
| Outgoing calls | Zoom call history, store keyed by phone number (DID), not extension | missed callers called back, median minutes to call back, called back within 60 min, promised callbacks kept, other customer calls made |
| Texts (SMS) | Chekkit API conversations + messages | customer threads, first reply time in open hours, threads left waiting, staff vs automated replies, STOPs |
| Web chat | Chekkit API (channel split) | same as texts |
| Facebook / Instagram messages | Chekkit API (channel split) | same as texts |
| Email | five store inboxes (reader already in `knowledge_harvest_monthly.py`) + website forms; machine and marketplace mail excluded | customer emails received, replied, time to reply |
| Reviews | Chekkit API `unanswered=true` | one line: reviews owed a reply |

## Targets (defaults; Joshua can change any)
- Calls answered while open: 95%
- Missed caller reached by call or text: within 1 open hour
- Text / chat / Messenger first reply in open hours: 10 minutes
- Email reply: same business day
- Promised callbacks kept: same day
- Customers still waiting at week end: 0

## Quality rubric, same on every channel (1–5 each)
1. Right answer per policy (current POLICY block in `call_week_grade.py`: no grace period, past-due rules, hours, what we take)
2. Identity checked before account or firearm details (full name, date of birth, phone on file)
3. Customer's need met, or a clear next step given
4. Tone
5. Sale or loan opportunity captured (name and number on out-of-stock, qualifying questions on sell calls)

Every recorded call and every thread or email with a customer message is graded. Automated replies (customer-answers bot, missed-call text, instant answers) are graded on the same rubric, reported separately from staff.

## Findings from planning (2026-12-22)
1. **"Called back 0" in the current review is a counting error.** Store outgoing calls are logged under the phone-menu extensions (815–819), which the review does not map to a store. Dec 14–20 recount, store keyed by phone number: 118 store outgoing calls; 40 missed callers; 8 called back first (HAR 3, WAY 2, LEX 2, ROA 1, CUL 0); 18 got through by calling again; 14 never reached by phone (CUL 8, HAR 3, WAY 1, LEX 1, ROA 1). The review had said 0 and 19.
2. **70 incoming calls ended at the phone menu** (64 hung up, 6 heard the hours message) and are in no report today.
3. **Text wording is not graded today** and no reader on the Mac saves thread wording for a week. That reader is build step 2.
4. **Customer email is a small channel:** 36 customer emails in the 30 days to Oct 21. It gets one table row unless volume grows.
5. MobilePawn app messages: no data available; out of scope.

## Baseline, Dec 14–20 (current review, callbacks corrected)
| | CUL | HAR | WAY | LEX | ROA |
|---|---|---|---|---|---|
| Calls in while open | 118 | 134 | 125 | 55 | 126 |
| Missed while open | 12 | 15 | 6 | 7 | 5 |
| Missed callers (unique) | 12 | 13 | 6 | 4 | 5 |
| Called back first | 0 | 3 | 2 | 2 | 1 |
| Got through by calling again | 4 | 7 | 3 | 1 | 3 |
| Never reached by phone | 8 | 3 | 1 | 1 | 1 |
| Store outgoing calls | 25 | 24 | 12 | 29 | 28 |
| Text threads left waiting | 9 | 13 | 10 | 6 | 5 |
| Past-due calls against policy | 8 | 2 | 8 | 8 | 5 |
| Service rating (1–5) | 3.64 | 3.66 | 3.68 | 3.78 | 3.65 |

## Acceptance check (Communcations Agent project, first edition)
Recompute the headline and channel tables from `call_history.json`, `review_native.json` and the thread dump for the same week; every figure must match. Read 10 graded threads per store against their scores.

## Measurement rules — verified 2026-12-22 (Joshua: people are managed on this data; it has to be right)
Checked Dec 14–20 three ways: a fresh pull of all 692 incoming calls from Zoom (matched the stored file call for call, 0 differences), a fresh read of every Chekkit conversation, and 10 flagged threads opened in the Chekkit dashboard. These rules replace the earlier counting.

**Missed calls.** A logged "missed" call is not always a store miss. Split every open-hours miss into three:
- *Caller hung up quickly*: result abandoned, total length 31 s or less (the menu takes about 13 s, so under about 20 s of ringing). Not charged to the store. Reported as its own line.
- *Sent to overflow within seconds*: result overflowed, total length 35 s or less. Phones never rang out; cause must be read from the call path (all lines busy, nobody logged in). Reported separately until the cause is known.
- *Rang out*: everything else (overflow after a full ring, voicemail, no answer, hang-up after 45 s or more). This is the store-side miss.
For every rang-out miss also show whether the store was already on another call at that moment. Exact ring seconds need Zoom's per-leg call path saved for the whole week (today only the last 2 days can be read).

**Not called back.** Count each missed caller once. "Reached" = store called back (store keyed by phone number, not extension), or caller got through on a later call, or a staff text went out after the miss. Report same day / later / never. Quick hang-ups are left out.

**Unanswered texts.** The old rule (no staff text after the customer's last message) is wrong for people decisions. Of 43 flagged threads, 3 were truly unanswered. A thread is unanswered only if the customer's last message asks for something and none of these followed: a staff text, a staff phone call to or from that number, a correct automated answer that needed no follow-up, or a recorded visit/purchase. Not unanswered: STOP, thanks/ok/tapbacks, "I'll be in today", a customer declining an offer, vendor solicitations, job seekers already answered. An automated reply that promises "a team member will follow up" does not close the thread. Every thread counted as unanswered is listed with the message, the time, and who closed it, so it can be checked before anyone is spoken to.

**Not in the data.** Walk-in traffic at the time of a miss, calls from personal cell phones, and who was on shift. Call numbers are store-level; they do not identify a person.

### Dec 14–20, verified
| | CUL | HAR | WAY | LEX | ROA |
|---|---|---|---|---|---|
| Calls in while open | 118 | 134 | 125 | 55 | 126 |
| Logged as missed | 12 | 15 | 6 | 7 | 5 |
| – caller hung up quickly | 6 | 4 | 2 | 0 | 5 |
| – sent to overflow within seconds | 2 | 0 | 3 | 0 | 0 |
| – rang out | 4 | 11 | 1 | 7 | 0 |
| Rang-out misses while store was on another call | 0 | 7 | 0 | 0 | – |
| Store-side missed callers (unique) | 6 | 9 | 4 | 4 | 0 |
| – reached same day | 2 | 8 | 4 | 2 | – |
| – reached later | 1 | 1 | 0 | 1 | – |
| – never reached | 3 | 0 | 0 | 1 | – |
| Text threads truly unanswered (old count) | 0 (9) | 1 (13) | 2 (10) | 0 (6) | 0 (5) |

## eBay rows and live "waiting" data — source for the audit (added 2026-12-22, Fleet MGMT Agent)
The Vortex "Customers waiting" panel and this audit read the same data. Do not recount eBay or re-read Chekkit for "still waiting"; use these files.
- eBay rows per store: run `python3 "Valley Pawn OS/bin/vortex_waiting.py" --week <Monday YYYY-MM-DD>` -> `Valley Pawn OS/fleet/state/vortex/waiting/ebay_week_<Monday>.json`. Fields: messages_received (conversations = buyer + item), answered_within_24h, median_hours_to_reply, still_waiting_at_week_end, auto_offer_replies, offers_answered, offers_expired, returns_opened, cases_opened, cases_escalated_to_ebay, cases_closed_by_ebay_support, orders_paid_in_week, shipped_late, late_shipment_rate, seller_level, below_standard_on; plus `unanswered` = every conversation still waiting, with who, item and when. Reply times are exact for conversations seen from 12/22 on.
- "Customers still waiting" list (report section 7), all channels: `fleet/state/vortex/waiting/last.json` (stores.<CODE>.items: channel, who, what, since, deadline, over) and `excluded.json` (every conversation not counted, with the reason). A line per rebuild (every 5 minutes): `history_<YYYY-MM>.jsonl`.
- Texts a store sends from Vortex appear in Chekkit under the account owner, so they look automated to rule 5. They are staff replies: read `fleet/state/vortex/waiting/actions.jsonl` (action "text", ok true, with store, phone, time, who sent it) and count them as staff texts.
- Missed calls on the panel follow PHONE_TEXT_COUNTING_RULES.md: quick hang-ups and instant overflow are shown to the store as "not a store miss" and are never late.

