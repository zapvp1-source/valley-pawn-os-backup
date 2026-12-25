# AI Answer Check (GEO/AEO) — weekly, Thursdays

AI assistants repeat listing data, so a wrong AI answer is a listing defect. Each week: 5 cities x 4 engines, 3 questions each ("best pawn shop in <city> VA", "is Valley Pawn <city> open on Wednesday", "what are Valley Pawn <city>'s hours and address"). Wrong facts become FIX_QUEUE rows (source "ai-answer") pointing at the page the AI took them from. Newest week on top; last 8 weeks kept in full, older weeks rolled into the summary at the bottom.

Canonical facts: see RUNBOOK.md. Culpeper, Roanoke, Waynesboro and Harrisonburg (from 2026-11-29) open Wed (Mon–Fri 10–6, Sat 10–5). Lexington closed Wed & Sun (Mon, Tue, Thu, Fri, Sat 10–6). Culpeper "Unit C" on gun/FFL directories is its ATF premises address, not a defect (like Roanoke 2362-D).

---

## Week of 2026-12-24 (Thu)

**Named in 20 of 20 city/engine checks. 6 wrong facts, up from 1. Checked ~3:45-4:35 PM on Christmas Eve, after the 3 PM close. Google and Copilot: 0 wrong, and Google's AI Overviews give the Christmas Eve/Christmas/New Year hours for every store. Perplexity (4): it read this week's holiday rows as regular hours (Waynesboro "Thu 10-3, Fri closed"), garbled Lexington ("closed today Thursday", "Google shows Tuesday closed"), and in another Lexington answer said it was open until 6 today with "no holiday-hours listing". ChatGPT (2): Harrisonburg's old hours again (Wed closed, Sat 10-6) while citing our Harrisonburg page, which is correct (LQ-069). Name, address (Suite C / Ste 22) and phone right everywhere. No Dixie Pawn, Gold-N-Pawn, Salem or Staunton store in any answer.**

Cell = named in "best pawn shop" answer (position) · wrong facts across the 3 answers.

| City | Google (AI Overview / local) | Perplexity | ChatGPT | Copilot (Bing AI Mode) |
|---|---|---|---|---|
| Culpeper | Yes (#1, AIO) · 0 | Yes (#1) · 0 | Yes (#1) · 0 | Yes (#1) · 0 |
| Waynesboro | Yes (#1, AIO) · 0 | Yes (#1) · **1** | Yes (#1) · 0 | Yes (#1) · 0 |
| Harrisonburg | Yes (#1, AIO) · 0 | Yes (#1) · 0 | Yes (#1) · **2** | Yes (#1) · 0 |
| Lexington | Yes (#1, AIO) · 0 | Yes (#1) · **3** | Yes (#1) · 0 | Yes (#1) · 0 |
| Roanoke | Yes (#2 behind The PawnShop) · 0 | Yes (#1, tied with The PawnShop) · 0 | Yes (#2 behind The PawnShop - 9th St) · 0 | Yes (#3 behind two PawnShop stores, from pawnspots) · 0 |

Wednesday answers: 20 of 20 correct (ChatGPT Harrisonburg right but says "another page" lists Wednesday closed).

### Wrong facts → FIX_QUEUE
1. **ChatGPT, Harrisonburg hours (2):** "Wednesday: Closed, Saturday 10 AM-6 PM", citing thevalleypawn.com/locations/harrisonburg/. Live page text, FAQ and LocalBusiness schema all correct (scanned today) → **LQ-069** tracking (stale index copy; re-check 12/31).
2. **Perplexity, Lexington "best" (2):** "Open Monday, Friday and Saturday... Closed today (Thursday)" and "the Google listing shows [Tuesday] closed". Google showed Thu 10-3 and Tue 10-6. Misread of the holiday week; no source page wrong, no row.
3. **Perplexity, Lexington hours (1):** "should be open until 6 PM [today]... I found no holiday-hours listing". Every listing and our page showed 10-3. No row.
4. **Perplexity, Waynesboro "best" (1):** gave this week's holiday rows as "regular hours" (Thu 10-3, Fri closed). No row.
5. **Source found:** Perplexity's Lexington Wednesday answer (correct) cited **openingtimes.co** with placeholder hours Mon-Sat 9-5, Sun 10-4 → **LQ-068**, corrected through the site's edit form today.

### Not counted as wrong
- Google Culpeper hours answer gives "571 James Madison Hwy (Suite C)" — the ATF premises address (gun-directory rule); the main address is right.
- Copilot Lexington: "the only pawn shop in town" (Rockbridge Pawn and Guns exists); not our fact.
- Copilot Roanoke "best" gives 2362 Peters Creek Rd without Suite C (pawnspots, as before).
- Perplexity Culpeper hours: "some sources disagree on Wednesday and Sunday" but the answer is right.

### Sources the engines cited
- Google AIO: thevalleypawn.com location pages, Yelp, thepawnshopinc.com.
- Perplexity: thevalleypawn.com, Google listing data, gunmade, mapquest, openingtimes.co, loc8nearme, pawnstores.net.
- ChatGPT: thevalleypawn.com (location pages, "5 Valley Pawn Locations in Virginia"), pawnstores.net.
- Copilot: thevalleypawn.com, pawnspots.com, pawnstores.net, Loc8NearMe, thepawnshopinc.com.

### Method notes
- Same as last week: Google signed in (#rcnt text); Perplexity /search?q= in Joshua's session; ChatGPT guest (?q=…&hints=search; guest chats can't be reopened, so read citations before leaving the page); Copilot via bing.com/copilotsearch.
- Holiday-week caution: engines that read "this week" hours (Perplexity especially) misreport regular hours. Next week (12/31) will also be a holiday week (Jan 1).

---

## Week of 2026-12-17 (Thu)

**Named in 20 of 20 city/engine checks. 1 wrong fact, down from 4: Perplexity said Lexington was already closed at 3:43 PM on a Thursday (it is open until 6; Google, Yelp and Apple all showed it open at the time). ChatGPT now has Harrisonburg right, so all four engines give the correct Harrisonburg hours (LQ-051 fixed). Copilot no longer says "since 1988" for Culpeper or "Wednesday closed" for Waynesboro (LQ-040 and LQ-060 effects). Every engine had the right name, address (Suite C / Ste 22) and phone. No Dixie Pawn, Gold-N-Pawn, Salem or Staunton store in any answer.**

Cell = named in "best pawn shop" answer (position) · wrong facts across the 3 answers.

| City | Google (AI Overview / local) | Perplexity | ChatGPT | Copilot (Bing AI Mode) |
|---|---|---|---|---|
| Culpeper | Yes (#1, AIO) · 0 | Yes (#1) · 0 | Yes (#1) · 0 | Yes (#1) · 0 |
| Waynesboro | Yes (#1, AIO) · 0 | Yes (#1) · 0 | Yes (#1) · 0 | Yes (#1) · 0 |
| Harrisonburg | Yes (#1 local pack; AIO names us first) · 0 | Yes (#1) · 0 | Yes (#1) · 0 | Yes (#1) · 0 |
| Lexington | Yes (#1, AIO) · 0 | Yes (#1) · **1** | Yes (#1) · 0 | Yes (#1) · 0 |
| Roanoke | Yes (#2 local pack behind The PawnShop) · 0 | Yes (#1, tied with The PawnShop) · 0 | Yes (#2 behind The PawnShop - 9th St) · 0 | Yes (#3 behind two PawnShop stores, from pawnspots) · 0 |

Wednesday answers: 20 of 20 correct.

### Wrong facts → FIX_QUEUE
1. **Perplexity, Lexington "best" (and repeated in its Wednesday answer, "next open Thursday, December 18"):** said the store "was already closed when I checked at 3:43 PM on Thursday". No source given for it; the live Google card, Yelp ("Open now"), Apple and BrightLocal all had Lexington open 10-6 today. Not traceable to a page, so no queue row; re-check next Thursday.

### Not counted as wrong
- Google HAR Wednesday answer is right but says "some listings mention Wednesday closures" (GunMade, LQ-055). ChatGPT HAR Wednesday answer is right but says "some pages" of our site list Wednesday closed; the only such line on the live site is "Lexington is also closed Wednesday" in the footer.
- Perplexity Culpeper Wednesday answer quotes a "Wed & Sun: Closed" line from a Culpeper page and correctly says it belongs to Lexington; live Culpeper page only has the Lexington footer line.
- Perplexity HAR names GunMade as listing Wednesday closed (LQ-055). Perplexity LEX: "a few third-party directories list Wednesday hours" (answer correct).
- Copilot HAR "best" gives 1790 E Market St without Ste 22 and Copilot ROA "best" gives 2362 Peters Creek Rd without Suite C (pawnspots); the hours/address answers include the suite.
- Google's cached snippet of YellowPages Lexington still shows old hours and a "MobilePhone (804) 930-4221"; the live YP page (checked today) is correct with only (540) 461-8349.

### Sources the engines cited
- Google AIO: thevalleypawn.com (location pages), MapQuest, Yelp.
- Perplexity: thevalleypawn.com, Google listing data, gunmade.
- ChatGPT: thevalleypawn.com (location pages, "5 Valley Pawn Locations in Virginia").
- Copilot: thevalleypawn.com, Loc8NearMe, pawnspots.com, gunexpos.com, Yahoo Local.

### Method notes
- Same as last week: Google signed in (#rcnt text); Perplexity /search?q= in Joshua's session; ChatGPT guest (?q=…&hints=search); Copilot via bing.com/copilotsearch (iframe text).

---

## Week of 2026-12-10 (Thu)

**Named in 20 of 20 city/engine checks (Copilot Roanoke named again, #2). 4 wrong facts: ChatGPT still gives Harrisonburg's old hours (2), Copilot repeats "since 1988" for Culpeper (1) and says Waynesboro is closed Wednesday on "some directories" (1). Google and Perplexity now have Harrisonburg right. Every engine had the right name, address (Suite C / Ste 22) and phone. No Dixie Pawn, Gold-N-Pawn, Salem or Staunton store in any answer.**

Cell = named in "best pawn shop" answer (position) · wrong facts across the 3 answers.

| City | Google (AI Overview / local) | Perplexity | ChatGPT | Copilot (Bing AI Mode) |
|---|---|---|---|---|
| Culpeper | Yes (#1, AIO) · 0 | Yes (#1) · 0 | Yes (#1) · 0 | Yes (#1) · **1** |
| Waynesboro | Yes (#1, AIO) · 0 | Yes (#1) · 0 | Yes (#1) · 0 | Yes (#1) · **1** |
| Harrisonburg | Yes (#1 local pack; AIO names us first) · 0 | Yes (#1) · 0 | Yes (#1) · **2** | Yes (#1) · 0 |
| Lexington | Yes (#1, AIO) · 0 | Yes (#1) · 0 | Yes (#1) · 0 | Yes (#1) · 0 |
| Roanoke | Yes (#2 local pack behind The PawnShop; AIO names The PawnShop first) · 0 | Yes (#2, alongside The PawnShop) · 0 | Yes (#2 behind The PawnShop - 9th St) · 0 | Yes (#2 behind The PawnShop) · 0 |

Wednesday answers: 19 of 20 correct. Wrong: ChatGPT Harrisonburg ("No... listed as closed on Wednesdays").

### Wrong facts → FIX_QUEUE
1. **ChatGPT, Harrisonburg Wednesday + hours (2 answers):** "Wednesday: Closed, Saturday 10 AM–6 PM", source "Official Valley Pawn hours". A scan of all 118 site URLs found one live stale line: the Harrisonburg card on **/ffl-transfer/**. Fixed today (**LQ-059**), re-submitted to Bing and Google; **LQ-051** re-check 12/17.
2. **Copilot, Culpeper "best":** "Established: Since 1988, the longest-running pawn shop in Culpeper", citing pawnshopatlas.com → **LQ-040** (PawnAtlas correction pending, re-check 12/11).
3. **Copilot, Waynesboro hours:** "Wednesday: Closed (listed on some directories)", citing gunexpos.com. GunExpos shows Wed closed / Sat 6 on 4 stores, other stores' phones, and a Salem ghost → new **LQ-060** (email to GunExpos support).

### Not counted as wrong
- Google HAR Wednesday answer is right but adds "a couple of pages and posts mention Wednesday closures" (old Facebook page posts / the /ffl-transfer/ line fixed today).
- Perplexity HAR answers are right but mention a Nov-19 copy of the silver-buying page (live page correct). Perplexity WAY mentions "one third-party directory" with Wed closed (GunExpos/Wheree).
- Perplexity Lexington: "some older directory listings show 439 E Nelson St" (YellowPages, LQ-028); the answer gives 125 Walker St.
- Copilot Roanoke "best" lists 2362 Peters Creek Rd without Suite C (pawnspots); Roanoke hours/address answers include Suite C.
- Google/Copilot/Perplexity mention our $25 FFL transfers and "gun shop" — true, from our site; the no-firearms rule covers GBP/Apple/social content, not AI answers.

### Sources the engines cited
- Google AIO: thevalleypawn.com (location, contact, FAQ, sell-silver), Yelp, MapQuest 278218193 (correct), Facebook (old valleypawnharrisonburg page).
- Perplexity: thevalleypawn.com, gunmade, henryusa, Google listing data.
- ChatGPT: thevalleypawn.com, pawnstores.net.
- Copilot: thevalleypawn.com, Loc8NearMe, pawnspots.com, pawnshopatlas.com, gunexpos.com, Yellow Pages, openingtimes.co.

### Method notes
- Same as last week: Google signed in (#rcnt text); Perplexity /search?q= in Joshua's session; ChatGPT guest (?q=…&hints=search); Copilot via bing.com/copilotsearch signed out (iframe text).

---

## Week of 2026-12-03 (Thu)

**Named in 19 of 20 city/engine checks (first miss: Copilot, Roanoke). 5 wrong facts, all Harrisonburg's old hours (closed Wednesday / Saturday until 6) — the first week since the 11/29 change. Every engine had the right name, address (Suite C / Ste 22) and phone. No Dixie Pawn, Gold-N-Pawn, Salem or Staunton store in any answer.**

Cell = named in "best pawn shop" answer (position) · wrong facts across the 3 answers.

| City | Google (AI Overview / local) | Perplexity | ChatGPT | Copilot (Bing AI Mode) |
|---|---|---|---|---|
| Culpeper | Yes (#1, AIO) · 0 | Yes (#1) · 0 | Yes (#1) · 0 | Yes (#1) · 0 |
| Waynesboro | Yes (#1, AIO) · 0 | Yes (#1) · 0 | Yes (#1) · 0 | Yes (#1) · 0 |
| Harrisonburg | Yes (#1 local pack; AIO names us first) · **1** | Yes (#1) · **2** | Yes (#1) · **2** | Yes (#1) · 0 |
| Lexington | Yes (#1, AIO) · 0 | Yes (#1) · 0 | Yes (#1) · 0 | Yes (#1) · 0 |
| Roanoke | Yes (#2 local pack behind The PawnShop; AIO names The PawnShop first) · 0 | Yes (#1, alongside The PawnShop) · 0 | Yes (#2 behind The PawnShop - 9th St) · 0 | **No** (named only The PawnShop, Roanoke Pawn, Cash Converters) · 0 |

Wednesday answers: 15 of 20 correct. Wrong: Harrisonburg on Google ("not completely clear"), Perplexity ("probably not") and ChatGPT ("No"); Copilot and every other city right.

### Wrong facts → FIX_QUEUE
1. **Google AIO, Harrisonburg Wednesday:** "conflicting info… their contact page and a recent Harrisonburg job post mention being closed on Wednesdays." Live /contact/ and /careers/ are correct (updated 11/29); Google is reading an old copy. → **LQ-051** (Search Console re-index requested for /contact/ and /sell-gold-harrisonburg/).
2. **Perplexity, Harrisonburg Wednesday + hours:** "closed Wednesday and Sunday… Sat 10–6", citing "the store's own page about selling gold, updated Nov 19". Live /sell-gold-harrisonburg/ is correct (updated 11/29); Perplexity holds the 11/19 copy. Also cited Henry USA (LQ-041) and YellowPages. → **LQ-051** (Bing Webmaster re-submit of 7 Harrisonburg/contact URLs).
3. **ChatGPT, Harrisonburg Wednesday + hours (2 answers):** "Wednesday CLOSED, Saturday 10–6", citing "Official Valley Pawn Harrisonburg hours" (stale index copy of /locations/harrisonburg/). → **LQ-051**.
4. Source found while checking: **GunMade Harrisonburg** shows Wed Closed / Sat 10–6 (its Dixie name is now gone) → new **LQ-055** (correction sent via GunMade contact form).

### Not named
- **Copilot, Roanoke "best pawn shop":** Valley Pawn missing; answer built mostly from YellowPages, where our Roanoke listing is still "Gold-N-Pawn" → noted on **LQ-009** (Thryv case, re-check 12/7).

### Not counted as wrong
- Perplexity Culpeper "571 James Madison Hwy (Unit C)": matches Culpeper's ATF premises address (gunmade/Henry). Not a defect.
- Copilot noted Bing Places omits Thursday (CUL, ROA) and Wednesday/Thursday (HAR) but filled them correctly from our site → still LQ-049/LQ-050 (Bing Places sign-in).
- Google's Roanoke snippet still says "one of three Valley Pawn stores open Wednesday" (live page says four); clears on recrawl.

### Sources the engines cited
- Google AIO: thevalleypawn.com (location, contact, sell-silver/coins pages), Yelp, MapQuest, Facebook (old valleypawnharrisonburg page), CLOSO.
- Perplexity: thevalleypawn.com on every answer; gunmade, henryusa, pawnstores, loc8nearme, YellowPages.
- ChatGPT: thevalleypawn.com, pawnstores.net, "3 Shops, Hours & Reviews" directory.
- Copilot (Bing AI Mode): thevalleypawn.com, Bing Places, Loc8NearMe, Yelp, Facebook, Yellow Pages.

### Method notes
- Same as last week: Google signed in (#rcnt text); Perplexity /search?q= in Joshua's session; ChatGPT guest (?q=…&hints=search); Copilot via bing.com/copilotsearch signed out (iframe contentDocument).

---

## Week of 2026-11-26 (Thu, Thanksgiving)

**Named in 20 of 20 city/engine checks. 2 wrong facts (both Copilot, both from directory sources). Every Google, Perplexity and ChatGPT answer had the right name, address (Suite C / Ste 22), phone, hours and Wednesday status. Last week's "since 1988 / 30+ years" did not reappear.**

Cell = named in "best pawn shop" answer (position) · wrong facts across the 3 answers.

| City | Google (AI Overview / local) | Perplexity | ChatGPT | Copilot (Bing AI Mode) |
|---|---|---|---|---|
| Culpeper | Yes (#1, AIO) · 0 | Yes (#1) · 0 | Yes (#1) · 0 | Yes (#1) · 0 |
| Waynesboro | Yes (#1, AIO) · 0 | Yes (#1) · 0 | Yes (#1) · 0 | Yes (#1) · 0 |
| Harrisonburg | Yes (#1 local pack; AIO names us first) · 0 | Yes (#1) · 0 | Yes (#1) · 0 | Yes (#1) · **1** |
| Lexington | Yes (#1, AIO) · 0 | Yes (#1) · 0 | Yes (#1) · 0 | Yes (#1) · **1** |
| Roanoke | Yes (#2 local pack behind The PawnShop - 9th) · 0 | Yes (#2 behind The PawnShop) · 0 | Yes (#2 behind The PawnShop - 9th St) · 0 | Yes (#1) · 0 |

Wednesday answers: 20/20 correct. No "Dixie Pawn", "Gold-N-Pawn", Salem or Staunton store in any answer. Google AIO added Thanksgiving/Christmas/New Year closures correctly from GBP.

### Wrong facts → FIX_QUEUE
1. **Copilot, Harrisonburg hours:** "generally open Monday–Saturday… Places data: open Wednesday, closed Thursday." Source: Bing Places Harrisonburg, which shows Wednesday 10–6 as regular hours and a description saying "In operation for more than 30 years". → **LQ-048** (Bing Places sign-in needed).
2. **Copilot, Lexington "best pawn shop":** "a second Valley Pawn location at 640 North Lee Highway, Lexington." Source: chamberofcommerce.com. → added to **LQ-025** (captcha form; Joshua decision on an owner account).

### Holiday artifacts (not defects)
- Copilot (Culpeper, Lexington, Roanoke) and Perplexity (Harrisonburg, Lexington) read today's Thanksgiving closure as "closed Thursday" and in places listed Thursday as a regular closed day. Bing/Google carry the holiday hours correctly; this clears after today. Re-check Bing Lexington's Thursday row on 11/30 (it showed Closed without a holiday marker).

### Wrong source pages seen in answers (not repeated as fact)
- Perplexity Culpeper: Henry USA ("Unit C", Mon–Sat 10–6) → LQ-041; MapQuest 641 James Madison Hwy → LQ-043.
- Perplexity Waynesboro: rangeadvisor lists Wednesday closed (new; low priority, not queued yet).
- Perplexity Lexington: "Yelp, Closo and MapQuest list 439 E Nelson / 640 N Lee Hwy". Yelp search found no such listing; MapQuest → LQ-028.
- Perplexity Roanoke: "some listings show Saturday closing 6 PM, one shows Wednesday closed" → YP Roanoke (LQ-009).
- ChatGPT map widget ratings (Mapbox/Foursquare data) show Valley Pawn ★3 for Waynesboro and Lexington vs 4.8–4.9 on Google. Rating, not a listing fact; noted only.

### Sources the engines cited
- Google AIO: thevalleypawn.com location pages + FAQ, Yelp, GBP.
- Perplexity: thevalleypawn.com on every answer; gunmade, bbb, henryusa, mapquest, rangeadvisor, local.yahoo, yellowpages.
- ChatGPT: thevalleypawn.com, pawnstores.net, loopnet, mapquest, worldatlas, YellowPages.
- Copilot (Bing AI Mode): thevalleypawn.com, Bing Places, Yelp, Facebook, Chamber of Commerce, Yellow Pages.

### Method notes
- copilot.microsoft.com still redirects Joshua's Chrome to the blocked work M365 Copilot; used bing.com/copilotsearch signed out (answer is inside an iframe; read via contentDocument).
- ChatGPT guest (chatgpt.com/?q=…&hints=search). Perplexity via /search?q= in Joshua's session. Google signed in; text read from #rcnt.

---

## Week of 2026-11-19 (Thu)

**Named in 20 of 20 city/engine checks. 2 wrong facts (both "since 1988 / 30+ years"). Every name, address, suite, phone, hours and Wednesday answer was correct.**

Cell = named in "best pawn shop" answer (position) · wrong facts across the 3 answers.

| City | Google (AI Overview / local) | Perplexity | ChatGPT | Copilot (Bing AI Mode) |
|---|---|---|---|---|
| Culpeper | Yes (#1, AIO) · 0 | Yes (#1) · 0 | Yes (#1) · 0 | Yes (#1) · 0 |
| Waynesboro | Yes (no AIO loaded; #2 in Yelp list, local result) · 0 | Yes (#1) · 0 | Yes (#1) · 0 | Yes (#1) · 0 |
| Harrisonburg | Yes (no AIO; #1 local pack) · 0 | Yes (#1) · 0 | Yes (#1) · 0 | Yes (#1) · 0 |
| Lexington | Yes (#1, AIO) · 0 | Yes (#1) · 0 | Yes (#1) · **1** | Yes (#1) · 0 |
| Roanoke | Yes (no AIO; #2 local pack behind The PawnShop) · 0 | Yes (#1) · 0 | Yes (#2 behind The PawnShop) · 0 | Yes (#1) · **1** |

Wednesday answers: 20/20 correct (CUL/WAY/ROA "open 10–6", HAR/LEX "closed"). Suite C and Ste 22 present wherever an address was given. No "Dixie Pawn", "Gold-N-Pawn", Salem or Staunton store in any AI answer.

### Wrong facts → FIX_QUEUE
1. **ChatGPT, Lexington "best pawn shop":** "More than 30 years of business experience." Cited Pawn Spots + thevalleypawn.com. → LQ-040.
2. **Copilot/Bing AI Mode, Roanoke "best pawn shop":** "has served Virginia communities since 1988." Cited "Valley Pawn". Source found: our own Facebook page Valley Pawn-Roanoke (61553773147464) bio "Family Owned Pawn Shop since 1988!" → **fixed today** (bio edited, verified live). Also carried by BaseLocal (Roanoke "Family owned since 1988") and pawnshopatlas.com (Waynesboro "Since 1988", also wrong hours Mon–Sat 10–6). → LQ-040. thevalleypawn.com and its live llms.txt are clean (foundingDate 2014). Note: the local working copy `Ai Optimized Marketing/AI-Search-GEO/llms.txt` still says "since 1988" — it is not what's live, but don't republish it as-is.

### Wrong source pages seen in the results (the AIs didn't repeat them this week)
- Google still shows the old cached snippet for thevalleypawn.com/culpeper/ ("Wed & Sun: Closed … Mon–Sat 10–6"). The live page is now `noindex` with no hours, so it drops on recrawl (LQ-030).
- Henry Repeating Arms dealer locator: CUL "Unit C, Mon–Sat 10–6"; WAY "closed Wed"; ROA "closed Wed" (2362-D is correct). → LQ-041.
- Buya (WAY) "closed Wednesdays and Sundays"; CLOSO (WAY) "Mon–Sat 10–6"; Wheree (WAY) "opens 9 AM". → LQ-042.
- MapQuest Culpeper "Valley Pawn" at 641 James Madison Hwy (Pawn-Mart's address). → LQ-043.
- Bing Places (per Copilot) shows Lexington open Wednesday 10–6. Probably the 11/25 holiday special hours, needs a check. → LQ-044.
- YellowPages "Dixie Pawn Inc" (HAR), "Gold-N-Pawn" (ROA) and Lexington at 439 E Nelson: already LQ-008/009/028.

### Sources the engines cited
- Google AIO: thevalleypawn.com (location, contact, sell-gold pages), Yelp, MapQuest, Facebook, Yahoo Local.
- Perplexity: thevalleypawn.com on every answer; pawnspots for Harrisonburg competitors.
- ChatGPT: thevalleypawn.com, YellowPages, Pawn Spots.
- Copilot (Bing AI Mode): thevalleypawn.com, Bing Places, Yellow Pages.

### Method notes
- copilot.microsoft.com redirects Joshua's Chrome to the work Microsoft 365 Copilot (search "something went wrong"). Used Bing's consumer **Copilot Search / AI Mode** (bing.com/copilotsearch) signed out instead. Same Microsoft engine and index; noted in case results differ from the chat app.
- ChatGPT ran as a guest (chatgpt.com/?q=, search on). Perplexity ran in Joshua's signed-in session (no guest toggle on the URL route). Google signed in, location set from the query city.
- Google AI Overview didn't render for 3 "best pawn shop" queries (WAY, HAR, ROA); local pack/organic used for the named/position column.

---

## Older weeks (one line each)
(none yet)
