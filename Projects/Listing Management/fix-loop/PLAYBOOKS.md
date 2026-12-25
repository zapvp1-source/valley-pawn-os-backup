# Listing platform playbooks (self-maintained — edit with a dated note when a path changes)

## Sign-in state (probe each run)
- **Signed in, in Joshua's Chrome (2026-11-17):** Yelp for Business (biz.yelp.com) and Facebook (Joshua manages all store pages). YellowPages owner claims worked 10/20.
- *2026-11-18:* Facebook page text reads fine, but screenshots/clicks on facebook.com return "permission denied" in Claude in Chrome; BrightLocal (tools.brightlocal.com) is not allowed for Claude in Chrome at all. BBB "Continue with Google" (jdavis@fcfpawn.com) asks for the Google password.
- **Signed out — one-time Joshua sign-in needed:** Apple Business (business.apple.com — Apple Account + 2FA); BrightLocal (tools.brightlocal.com — Google SSO did not complete 11/17; alternative: authorize the BrightLocal connector once); BBB (bbb.org/account/login — try "Continue with Google" first).

## Yelp (biz.yelp.com)
- Owner edits: biz.yelp.com → location switcher (top left) → Business Information → edit the field → Save. Hours, address and categories go to Yelp review; check the public page after about 7 days.
- Duplicate or closed listing: on the public page, Suggest an edit (right column) → tick "Business Closed or Moved" → Permanently Closed, or "This is a duplicate…" → context box (**300-character limit**, use form_input) → Submit Changes → green banner "moderators will take a look".
- *Added 2026-11-25:* Categories: biz.yelp.com/biz_info/<id> → "Categories and services" → Edit on a row → Edit → type the category → pick from the dropdown → Save (toast "Success!"). Location ids: CUL aXJM5sHLgFNyDs2xQU4N0g, HAR ZRDiyqHxc7hWQ4ZudjUtjQ, LEX vjj6EOupA8SuBPihtBKZgg, WAY EFQXMVX3Ji1BRs36nGlOwg, ROA tSgwF17MRxkmfsQV8OHUlg. Public check: yelp.com/biz/<id> redirects to the slug; categories are the line under "Claimed". A Thanksgiving popup appears on every page — close it (X).
- *2026-12-22:* biz.yelp.com now redirects to business.yelp.com when signed out. Log In -> "Continue with Google" -> jdavis@fcfpawn.com stops at a first-time Google consent screen ("Google will allow Yelp to access...") — not granted unattended; needs Joshua once. www.yelp.com public pages block Claude in Chrome ("You have been blocked") after a burst of loads; the block was still active hours later.
- The Staunton ghost (yelp.com/biz/valley-pawn-staunton) is claimed under Preston's Yelp login (owner block "Preston P."), not Joshua's.
- *Changed 2026-11-18:* Yelp has **no web support/contact form** any more. biz.yelp.com "Need Help?" = sales chat + Support Center; yelp.com/contact = FAQ article; only human channel is phone (877) 767-9357. Rung 3 for Yelp is therefore not available unattended — go to rung 4 (BrightLocal Location Manager push) instead.

## Facebook
- Navigating to a page id that redirects to another id means it is the same page (profile id vs page id). Mark the item resolved and record both ids.
- A page we admin shows "Manage Page" in the left rail. Legacy page we admin: Settings → General → Merge Pages (or Unpublish). Page we don't admin: ⋯ → Report profile → "Duplicate"/"Pretending to be a business".
- *2026-11-25:* Rung 3 for a page we don't admin is NOT available unattended. facebook.com/help/contact/295309487309948 (impostor) covers people only; Meta Business Support Home (business.facebook.com/business-support-home) stops on a "Redirect Confirmation" interstitial in the Claude tab. After a report sits 7 days undecided, route to Joshua (Meta Business Support chat from Business Suite).

## YellowPages / Thryv
- "Suggest an Edit" on the public listing (name field) goes to Thryv's data team. Owner dashboard: the name field is locked.
- Rung 3: yellowpages.com/about/contact-us → "click here" feedback modal (name, email, comments). *2026-11-18:* the modal has a **reCAPTCHA** on submit — do not attempt. thryv.com/contact-us form needs phone + a privacy-statement checkbox (don't tick unattended). Next try: a Thryv/YP support email address from jdavis@fcfpawn.com.

## BBB
- Business Portal: bbb.org/account/login (Continue with Google). Rung 3: BBB Serving Western Virginia, (540) 342-3455. Email the bureau through the profile's "Contact BBB" with the correction.

## MapQuest
- Owned by the weekly "MapQuest Dixie Pawn removal" task. Free path = listing page → "Let us know" → duplicate. Direct confirm-listing URLs give "Session Expired".
- *2026-12-04:* "Let us know" now opens a business.mapquest.com chooser; "Sign in to report an issue" goes to login.mapquest.com (signed out, and Claude in Chrome is not permitted there). Use the Zendesk ticket thread (#3229823, support@mapquest.zendesk.com) instead — it fixed Culpeper 438523385 and Lexington 370030847.
- *2026-11-26:* "Let us know" (left rail, "See a problem?") opens a NEW TAB at business.mapquest.com/confirm-listing?mqid=<id>, already signed in as jdavis@fcfpawn.com → "Yes, this is correct" → skip the $12.50/mo claim box → "Report an issue" (free, bottom) → pick "This business should be removed" / "duplicate" / "information is incorrect" → Continue → "Thank You!". No text box. Close the extra tab after.

## Loc8NearMe
- Listing URLs keep the old slug: Roanoke /virginia/roanoke/gold-n-pawn/5652844/, Harrisonburg /virginia/harrisonburg/dixie-pawn-inc/5726932/. Site search ignores location; use a web search with site:loc8nearme.com.
- Fix: listing → "Suggest an Edit" (opens a popup) → tick "I'm the owner", store email (city@fcfpawn.com), message → Send Suggestion. The popup closes itself on send. Roanoke's 10/20 edit was live by 11/18.

## FFLeasy
- Claim needs a new FFLeasy account (don't create). Use ffleasy.com/contact → Department "Other" → name/phone/email/message → "Email is sent. Thank You!".

## Small directories (FFLeasy, GunNook, GunMade, MasterFFL, BlueBook, mallsinamerica, Manta, Nextdoor, ChamberofCommerce.com, Loc8NearMe)
- Look for "Claim / Is this your business? / Suggest an edit / Report" on the listing first. Otherwise use the site's contact form. Fallback: email the address in the site footer from jdavis@fcfpawn.com.
- Many sit behind Cloudflare. If a challenge blocks the page, go to the support email (rung 3) instead of retrying.

## Bing Places (added 2026-11-20)
- Public check: bing.com/maps?q=Valley+Pawn+<address> → read the hours table (javascript `document.querySelectorAll('table')`). Listings are claimed (verified badge).
- Owner edit: bingplaces.com → Sign in. Both "Continue as Joshua" (Google) and "Microsoft account" open a popup outside the Claude in Chrome tab group and do not finish → needs Joshua's one-time sign-in, or a BrightLocal push.

## pawnshopatlas.com / BaseLocal (added 2026-11-20)
- pawnshopatlas: city pages /virginia/<city>/; "Spotted an error? Let us know" = mailto contact@pawnshopatlas.com. No form.
- BaseLocal: "best of" list pages only (no business page); correction = hello@baselocal.com.

## Nextdoor (added 2026-11-21)
- All 5 store pages are claimed under one business login (Google jdavis@fcfpawn.com); edit via /page-admin/home/?profile_id=<id> (ids in CHANGELOG 11/21).
- Unclaimed duplicate/ghost: public page → "Suggest an Edit" (right column) → Operating status = Permanently closed → Submit → toast "Thanks! Your suggestion has been submitted." The ⋯ menu has no report option.

- *2026-12-22:* help.nextdoor.com/s/contactsupport shows an "Error" page in Claude in Chrome. For an unclaimed duplicate, the next step is "Claim page" on it from our Nextdoor business login, then set it Permanently closed.

## ChamberofCommerce.com (added 2026-11-21)
- Listing → "Listing Incorrect?" opens /request-contact?help=Dispute&id=<id> — the form **requires a captcha** on submit (don't attempt). No support email is published. Claim = new account. It is a Yext publisher, so the Yext correction (LQ-003) may also clear it.

## Henry Repeating Arms dealer locator (added 2026-11-21)
- Only path: henryusa.com/contact-henry-repeating/ → Reason "Become a Henry Dealer / Current Dealer Inquiries" → Store Name + Message. Submitting **auto-subscribes the sender to the Henry newsletter**, so it needs Joshua's OK.

## CLOSO / Wheree / Buya (added 2026-11-21)
- CLOSO registry pages have no edit link; email support@closo.co.
- Wheree (*.wheree.com) sits behind Cloudflare in Claude in Chrome; use a support email.
- *2026-12-10:* wheree.com/contact "Send form" redirects to a Wheree login page with reCAPTCHA — not usable unattended. Wheree = rung 4 (aggregators) only.
- *2026-12-09:* Wheree pages load in the built-in browser. "Suggest an edit" (wheree.com/suggest/<brandId>, WAY = 1482195) needs a Wheree login (don't create one). Rung 3 = wheree.com/contact.
- Buya store profile (buya.com/StoreProfile/About/VALLEY-PAWN-WAYNESBORO/1557) is correct as of 11/21.

## FFLs.com (added 2026-11-23)
- FFLs.com keeps a page for every ATF license ever issued, including expired ones (marked "This FFL is Expired"). Harrisonburg's old "DIXIE PAWN INC" pages (/ffl/154660029m39381, /ffl/154660022m39381, expired 2019) are historical — never treat them as a defect. Check the active record on /directory/va/<city> (HAR = VALLEY PAWN, 1-54-165-02-7M-26284). "Claim this FFL" needs a new account.

## GunExpos.com (added 2026-12-10)
- Dealer pages: gunexpos.com/dealers/va/va-<city>-full-circle-finance-inc-<last5 of FFL> (CUL 25407, WAY 24709, HAR 26284, LEX 26584, ROA 27330; ghost Salem 27258). Site search box on the homepage finds them ("Valley Pawn").
- No edit form; "Claim Your Listing" needs a new account (don't create). Rung 3 = email support@gunexpos.com (incorrect dealer info) cc dealers@gunexpos.com, per gunexpos.com/contact.
- Roanoke shows 2362 Peters Creek Rd without the suite — ATF-derived, leave it (2362-D rule).

## openingtimes.co (added 2026-12-24)
- Listing pages: openingtimes.co/valley-pawn-<city>-va (Lexington found via a Perplexity citation). Unconfirmed listings show placeholder "Typical hours" (Mon-Sat 9-5, Sun 10-4).
- Fix: "Edit these hours" opens a form in a popup. Set each day's Opens/Closes selects (values like 1000 / 1800; blank = "Not open"), owner = Yes, Your name + Your email (jdavis@fcfpawn.com) -> "Submit details" -> "Changes Logged Successfully". A validation email arrives from premium@openingtimes.co within a minute; open its confirm_update.php link -> "Submission Verified! ... usually updated within 24 hours." No captcha, no account.
- In-page fetch of other openingtimes URLs returns 403; open each page directly.

