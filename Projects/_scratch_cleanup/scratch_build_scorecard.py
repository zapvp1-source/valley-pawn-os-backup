import json, datetime

data = {
 "schema_version": 1,
 "run_date": "2026-11-29",
 "run_type": "weekly",
 "grades": {
  "google_reviews_local_rank": "A- (verified live via rendered Google Maps 2026-11-29 for all 5 stores; all 5 gained reviews this week; Roanoke gap widened again to -1,432)",
  "ebay": "B (owned by ebay-weekly-quality-fix, not re-derived -- carried from 2026-10-25; no eBay posts found in #ai-marketing this week)",
  "website_content_structure": "A- (1 new post missing meta description found and auto-fixed this run via WP REST API -- credential read worked this time, unlike last week's blocked attempt; otherwise clean across 118 fetches)",
  "website_technical_seo": "A- (sitemap/robots/noindex structure all clean and unchanged)",
  "facebook_instagram": "C+ (brand page still missing phone; Roanoke page still missing roanoke@fcfpawn.com email; the 2 ambiguous legacy pages -- dixiepawnhburg, Gold-N-Pawn 61555619674119 -- returned 'content isn't available' for a 3rd consecutive week, increasingly suggestive of deletion but still not confirmed by a logged-in check)",
  "directories_citations": "C (2 confirmed resolutions this run -- Yelp Gold-N-Pawn Roanoke now redirects to Valley Pawn; FFLs.com Harrisonburg reverted back to Valley Pawn after last week's regression; BBB Gold-N-Pawn Roanoke now returns 404, likely resolved -- offset by a near-total verification blackout on gunnook/gunmade/masterffl/yellowpages, all bot-blocked (403/511) even via a real rendered browser, and the native Sunday FFL-drift checker's worst week on record: 0 confirmed, 15 unverified)",
  "video_youtube_tiktok": "C+ (UPGRADED -- found Valley Pawn VA's real YouTube channel, @TheValleyPawn: 14 videos of real store inventory, correct branding and description, modest genuine engagement (19-130 views). The previously tracked @valleypawn7077 is confirmed a different, unrelated Albuquerque NM business -- recommend dropping it from tracking. TikTok stable at 13 followers / 39 likes.)",
  "gunbroker_firearms_online": "F (unchanged, strategic decision pending)",
  "onsite_commerce": "F (unchanged, strategic decision pending)"
 },
 "website": {
  "sitemap_urls": 118,
  "sitemap_note": "sitemap_index.xml -> post-sitemap.xml + page-sitemap.xml + category-sitemap.xml (author-sitemap.xml has 0 useful URLs). 112 unique sitemap URLs crawled, all cache-busted, plus the 6 noindexed link-in-bio pages fetched directly (118 total fetches).",
  "pages_with_legacy_name": 0,
  "pages_with_phantom_suite": 0,
  "pages_missing_harrisonburg_suite22": 0,
  "pages_with_dead_fb_page": 0,
  "pages_with_stale_loan_figure": 0,
  "pages_with_gnp_name": 0,
  "pages_missing_meta_description": 1,
  "meta_description_note": "New post id 2097 'Sinking Funds: The Easy Fix for Big Yearly Bills' (published 2026-11-26) had NO meta description. AUTO-FIXED this run: read Website/shop-build/.wp_app_credentials successfully (no access-control block this time) and POSTed a 144-char _yoast_wpseo_metadesc to /wp-json/wp/v2/posts/2097 via the WP REST API -- confirmed written (API returned the updated post, modified timestamp 2026-11-29). Separately: post id 2012, flagged last week as unfixable (blocked), now shows a correct meta description on recheck -- resolved on its own, likely by the blog-publishing pipeline.",
  "indexed_urls_returning_404": 0,
  "checkout_page_note": "/checkout/ returns 302 (redirect, expected WooCommerce behavior for an empty cart) -- not a 404.",
  "waynesboro_hours_note": "No defects found in this run's regex sweep for stale Waynesboro-hours phrasing (0 occurrences of 'closed wed' near 'waynesboro'); also independently confirmed open Wednesdays via both the live Google Maps and Bing Maps listings this run.",
  "city_service_pages_with_internal_links": 20,
  "city_service_pages_total": 20,
  "homepage_tel_links": 10,
  "contact_page_ok": True,
  "contact_tel_links": 10,
  "loan_figure_unconfirmed": False,
  "loan_figure_note": "$25,000 confirmed correct again this run (0 occurrences of $100,000 or $10,000 anywhere in the 118-page crawl). This task's own stored instructions still say 'Everything must say $100,000' -- that remains STALE (Joshua changed the max loan to $25,000 on 2026-10-05, CHANGELOG + register DEC-MAX-LOAN). Flagging again in needs_joshua -- now unresolved for 14 days.",
  "locations_noindex_status": "Verified live: all 6 link-in-bio pages (/culpeper/ /waynesboro/ /harrisonburg/ /lexington/ /roanoke/ /follow/) emit 'noindex, follow'. All 5 /locations/{city}/ pages emit 'index, follow'. No regressions."
 },
 "reviews": {
  "chain_total": 1753,
  "chain_avg_rating": 4.89,
  "ratings_note": "VERIFIED LIVE 2026-11-29 -- direct rendered Google Maps fetch via the Claude Browser pane for all 5 stores. All 5 stores gained reviews this week.",
  "by_store": {
   "culpeper": {"rating": 4.9, "count": 450, "verified": "live 2026-11-29", "note": "+1 vs 2026-11-22 (449->450)."},
   "waynesboro": {"rating": 4.9, "count": 406, "verified": "live 2026-11-29", "note": "+4 vs 2026-11-22 (402->406)."},
   "harrisonburg": {"rating": 4.9, "count": 355, "verified": "live 2026-11-29", "note": "+1 vs 2026-11-22 (354->355). Suite 22 present and correct on the live listing."},
   "lexington": {"rating": 4.8, "count": 206, "verified": "live 2026-11-29", "note": "+1 vs 2026-11-22 (205->206)."},
   "roanoke": {
    "rating": 4.9, "count": 336, "rank": 4,
    "top_competitor": "The PawnShop's 3 live Google locations: '9th' 4.9/828 (602 9th St SE, +11 vs 817), 'Melrose Ave' 4.9/756 (4142 Melrose Ave NW Ste 36, +5 vs 751), 'Orange Ave NE' 4.9/184 (3239 Orange Ave NE, unchanged). Combined competitor total 1,768 (+16 vs 1,752).",
    "note": "+3 vs 2026-11-22 (333->336)."
   }
  },
  "roanoke_gap_note": "Roanoke review gap vs. The PawnShop's 3 combined locations: -1,432 (336 - 1,768), vs -1,419 last week -- widened by 13 (Valley Pawn Roanoke gained 3 reviews this week but the competitor's combined count gained 16). Still the only genuinely contested market, a business/marketing decision not a listing fix."
 },
 "ebay": "Not re-derived this run -- owned by ebay-weekly-quality-fix, no posts found in #ai-marketing this week. Carried: B (from 2026-10-25).",
 "cross_task_headlines": {
  "ai_search_health_check": "Last post 2026-11-23 (Monday task, not re-run here): 1 defect -- the homepage FAQPage JSON-LD schema block is STILL missing site-wide (5+ weeks unresolved now). llms.txt confirmed correct (all 5 cities match). All 5 store pages and footer match current address/phone/hours exactly, including Waynesboro Wednesday hours and Harrisonburg Suite 22.",
  "ai_visibility_index_latest": "Last post 2026-11-27 (Friday task, not re-tested here): Visibility Index RECOVERED to 68% (13 of 19 tested), up +5 pts from last week's 63%. Roanoke beat The PawnShop on Perplexity and held presence on Google/ChatGPT. No 'Dixie Pawn' sightings in AI answers for a 2nd straight week. AI referral traffic (7d): 6 sessions / 4 users / 3 conversions, 100% from chatgpt.com. Still below the 75% baseline from 3 weeks ago, but trending back up -- no longer needs urgent flagging, just a watch item.",
  "ffl_drift_native": "Per Compliance/FFL_DRIFT.md (native bin/ffl_drift_check.py, ran 2026-11-29 02:40): 0 drift, 0 ok, 15 unverified -- a complete verification blackout, the worst week on record (every prior week since 2026-11-01 found 8 drift / 9 ok / 0 unverified). This session's own direct browser spot-checks hit the same wall on gunmade:HAR (Cloudflare 403 challenge) and gunnook:HAR (HTTP 511 'Verifying...' challenge). Cannot confirm whether the known 8 drift items (gunnook WAY/HAR/LEX fee+hours, gunmade:HAR and ffleasy:HAR legacy Dixie name) are unchanged -- carrying forward last confirmed state (2026-11-22) since no fresher data exists anywhere. ffleasy:HAR was the one exception this session could independently reconfirm (see ffl_directories below) -- still 'DIXIE PAWN INC'.",
  "directory_listing_fix_digest": "Most recent Goldilocks digest posted 2026-11-28 to #ai-marketing (separate automated listing-fix flow, not owned by this task): fixed 6 this week (YellowPages Harrisonburg now shows Valley Pawn, Bing Lexington now shows closed Wednesdays, Yelp categories corrected for Culpeper/Waynesboro/Lexington, old Gold-N-Pawn profile removed from BBB); 1 open; 16 waiting on platforms; 17 need Joshua. AI answers named Valley Pawn in 20 of 20 tested that day. Note: this session's own direct fetch of YellowPages Harrisonburg was blocked by a Cloudflare challenge today, so Goldilocks's 'fixed' claim could not be independently re-verified this run -- consistent with, not contradicted by, what this session found."
 },
 "offsite_open_defects": {
  "yelp_dixie_pawn_harrisonburg": "RESOLVED (renamed to valley-pawn-harrisonburg 2026-08-30) -- not re-checked, no reason to expect regression.",
  "yelp_gnp_roanoke": "RESOLVED -- confirmed via direct browser fetch 2026-11-29: yelp.com/biz/gold-n-pawn-roanoke now 301-redirects to yelp.com/biz/valley-pawn-roanoke-2, title 'VALLEY PAWN - Updated November 2026'. Matches what the 2026-11-21 Goldilocks digest reported. Moved to resolved_do_not_reopen.",
  "bbb_harrisonburg_dixie_pawn": "STILL LIVE -- confirmed via direct browser fetch 2026-11-29. Title/H1 still 'Dixie Pawn'. However, Business Management now correctly shows 'Mr. Joshua Davis, President' (no longer Russell/Jonella Harris) -- the prior-owner-as-management issue on THIS profile appears resolved, only the legacy name itself remains. 1 complaint still shown (failure to respond) -- see needs_joshua.",
  "bbb_gnp_roanoke": "LIKELY RESOLVED -- the old URL (bbb.org/us/va/roanoke/profile/pawnbroker/gold-n-pawn-inc-0613-11000478) now returns a genuine HTTP 404, and a fresh web search turns up no alternate BBB listing for Gold-N-Pawn Roanoke either. Recommend one more week before archiving, consistent with how the YellowPages 404 was handled previously.",
  "bbb_waynesboro_wrong_phone": "NOT RE-CHECKED this run (time-boxed to higher-priority items) -- carried forward at last known state (main phone shown is Lexington's).",
  "mapquest_dixie_pawn_410128854": "STILL LIVE -- confirmed via direct browser fetch 2026-11-29, title 'Dixie Pawn Inc., 1790 E Market St, Harrisonburg, VA 22801'. Removal owned by a separate weekly task; MapQuest support ticket #3229823 status not re-checked this run.",
  "yellowpages_dixie_pawn_452862505": "UNVERIFIED this run -- yellowpages.com returned a Cloudflare challenge (403) on 2 attempts (retried once per hardening rule). Last known (2026-11-22): genuine 404. The 2026-11-28 Goldilocks digest separately reports 'YellowPages Harrisonburg now shows Valley Pawn' -- consistent with resolution, though this session could not independently confirm due to the block.",
  "ffls_com_harrisonburg_REGRESSION": "RESOLVED again this run -- direct browser fetch 2026-11-29 shows 'Valley Pawn, 1790 E MARKET STREET UNIT 22, HARRISONBURG, VA' (ffls.com/ffl/154165027m26284/full-circle-finance-inc), License Name 'FULL CIRCLE FINANCE INC', expiration correctly updated to December 1, 2027. This same listing flipped back to the legacy 'Dixie Pawn Inc' name between 2026-11-15 and 2026-11-22, so recommend one more week of confirmation before fully archiving -- moved to resolved_do_not_reopen with that caveat.",
  "facebook_dixiepawnhburg": "Still ambiguous -- 'This content isn't available right now' for the 3rd consecutive run (2026-11-15, -22, -29). Three straight weeks of this specific message (rather than a rendered legacy page) is increasingly suggestive the page is actually gone, but still needs a logged-in manual check before concluding either way.",
  "facebook_gnp_100041735065936": "STILL LIVE -- confirmed via direct fetch 2026-11-29, title 'Gold N Pawn | Roanoke VA'.",
  "facebook_gnp_61555619674119": "Still ambiguous -- same 'This content isn't available right now' result, 3rd consecutive run.",
  "staunton_ghost_cluster": "NOT RE-VERIFIED this run (time-boxed to higher-priority items) -- carried forward at last known count of 9 live listings.",
  "syndicated_bad_description": "NOT independently re-searched this run -- carried forward as open. Root cause is the Yext PowerListings feed (needs Joshua to confirm cancel vs. correct).",
  "yellowpages_gnp_roanoke_suitec": "NOT RE-CHECKED this run (time-boxed) -- carried forward STILL LIVE at last known state (yellowpages.com/roanoke-va/mip/gold-n-pawn-1879584).",
  "mallsinamerica_dixie_pawn": "NOT RE-VERIFIED this run -- carried forward STILL LIVE, low priority. (A fresh web search this run still surfaces mallsinamerica.com/virginia/spotswood-valley-square/dixie-pawn as an indexed page.)"
 },
 "social_profiles": {
  "brand_and_6_pages": "Brand page (thevalleypawn) still has email fullcirclepawn@gmail.com on file but STILL no phone number field. Roanoke page (61553773147464): address and phone both correct ((540) 562-0776, 2362 Peters Creek Rd NW Suite C), but roanoke@fcfpawn.com is STILL not found on the page -- unchanged from last week. The second Culpeper-titled page and the Waynesboro page-ID mismatch (both resolved last week) not re-checked this run -- no reason to expect regression.",
  "youtube": "MAJOR POSITIVE FINDING this run: discovered Valley Pawn VA's REAL YouTube channel at youtube.com/@TheValleyPawn -- 14 videos, correct bio ('family-owned pawn shop with five stores in Virginia, serving the Valley since 2014... 30-day warranty. What's Right Is Right.'), videos named after all 5 real stores (Waynesboro, Harrisonburg, Roanoke, Lexington, Culpeper) with genuine engagement (19-130 views each). The channel tracked in prior scorecards, @valleypawn7077, is CONFIRMED to be an unrelated pawn shop in Albuquerque, NM (per last week's finding) -- recommend Joshua confirm @TheValleyPawn as the channel of record and future runs track that handle instead.",
  "tiktok": "@thevalleypawn confirmed again this run -- 13 followers (+1 vs last week), 39 likes (unchanged). Video count still not retrievable as a number from the profile view (thumbnail grid, not a total); last known figure 42 videos (2026-11-15), carried forward as approximate. Orphan @valleypawnva not re-checked this run."
 },
 "ffl_directories": {
  "ez_check_rotation": "CULPEPER checked 2026-11-29 via the ATF FFLeZCheck.gov form (first 3 + last 5 digits: 154 / 25407). RESULT: EXACT MATCH -- License 1-54-XXX-XX-XX-25407, expiration 09/01/2029 (matches FFL_REGISTRY.md), licensee FULL CIRCLE FINANCE INC, trade name VALLEY PAWN, premise 571 JAMES MADISON HIGHWAY UNIT C, CULPEPER VA 22701, mailing 844 CYPRESS CROSSING TRAIL, SAINT AUGUSTINE FL 32095, no LOA. No mismatch found. Next rotation: Waynesboro.",
  "ffl_drift_weekly_native_check": "Per Compliance/FFL_DRIFT.md (native bin/ffl_drift_check.py, ran 2026-11-29 02:40): 0 drift, 0 ok, 15 unverified -- total verification blackout this week, worst on record. See cross_task_headlines.ffl_drift_native for detail.",
  "ffls_com_and_gunbroker_myffl": "FFLs.com Harrisonburg: RESOLVED again this run (see offsite_open_defects). GunBroker/MyFFL: not re-checked this run (time-boxed; historically 403 Cloudflare challenge).",
  "masterffl_culpeper_stale_ffl": "NOT RE-CHECKED this run (time-boxed; historically masterffl.com returns a 403 Cloudflare challenge).",
  "retailer_locators_quarterly": "NOT DUE -- last run first week of Q4 2026-10-04, next due first week of Q1 2027.",
  "directory_scorecard_estimate": "18 of 26 store-listings correct this run (up from 17) -- FFLs.com Harrisonburg moves back from defect to correct. The remaining 8 flagged items (6 gunnook fee+hours across Waynesboro/Harrisonburg/Lexington, 1 gunmade:HAR legacy name, 1 ffleasy:HAR legacy name -- RECONFIRMED STILL LIVE this run via direct browser fetch) are carried forward unchanged since the native checker and this session's own spot-checks could not get past the bot-blocks on gunnook/gunmade this week."
 },
 "listings_google_bing": {
  "method": "Checked directly via the Claude Browser pane (real rendered Chromium against live Google Maps and Bing Maps) 2026-11-29. Bing Places console login not attempted (non-interactive hardening rule) -- classification is from the public render only.",
  "google": {
   "culpeper": "MATCH -- 571 James Madison Hwy, Culpeper, VA 22701, (540) 445-5510, 4.9/450.",
   "waynesboro": "MATCH -- 1321 W Broad St, Waynesboro, VA 22980, (540) 221-6346, 4.9/406.",
   "harrisonburg": "MATCH -- 1790 E Market St Ste 22, Harrisonburg, VA 22801, (540) 574-4500, 4.9/355. Suite 22 present and correct.",
   "lexington": "MATCH -- 125 Walker St, Lexington, VA 24450, (540) 461-8349, 4.8/206.",
   "roanoke": "MATCH -- 2362 Peters Creek Rd Ste C, Roanoke, VA 24017, (540) 562-0776, 4.9/336. Suite C present and correct."
  },
  "bing": {
   "culpeper": "MATCH -- 571 James Madison Hwy, Culpeper, VA 22701, (540) 445-5510. Description names exactly the 5 real stores, under 500 chars.",
   "waynesboro": "MATCH -- 1321 W Broad St, Waynesboro, VA 22980, (540) 221-6346. Description clean, 5 real stores.",
   "harrisonburg": "MATCH -- 1790 E Market St Ste 22, Harrisonburg, VA 22801, (540) 574-4500. Suite 22 present (no 'Toni St' render mismatch observed).",
   "lexington": "MATCH -- 125 Walker St, Lexington, VA 24450, (540) 461-8349. Store-specific description, no phantom location.",
   "roanoke": "MATCH -- 2362 Peters Creek Rd NW Suite C, Roanoke, VA 24017, (540) 562-0776. Suite C present (no prior render-mismatch observed)."
  },
  "summary": "10/10 clean this run -- 5/5 Google match, 5/5 Bing match. No LISTING DEFECTs, no RENDER MISMATCHes, no FOREIGN LISTINGs observed on any of the 10 public map checks. Consistent with last week, no regressions."
 },
 "needs_joshua": [
  "NEW -- Confirm YouTube channel of record: the REAL Valley Pawn VA channel appears to be youtube.com/@TheValleyPawn (14 videos, correct branding, real store-floor content) -- NOT @valleypawn7077, which is confirmed a different Albuquerque, NM business. Recommend dropping @valleypawn7077 from tracking and using @TheValleyPawn going forward. Opened 2026-11-29, 0 days.",
  "NEW -- BBB Gold-N-Pawn Roanoke profile now returns a 404 and no longer appears in a fresh web search either -- likely resolved/removed. Recommend confirming next week before fully archiving. Opened 2026-11-29, 0 days.",
  "NEW -- Total FFL-directory verification blackout this week: the native Sunday checker and this session's own direct browser checks were both blocked (403/511) on gunnook, gunmade, and masterffl. Worth noting in case these sites are tightening anti-bot defenses generally (could also affect other automated checks). Opened 2026-11-29, 0 days.",
  "Roanoke FFL renewal appears approved: ATF eZ Check showed expiration 01/01/2030 (previously 2027-01-01 per FFL_REGISTRY.md) as of last week's Roanoke rotation. The registry file still needs a one-line update to the new date -- not changed by this task per the report-only rule for eZ Check mismatches. Opened 2026-11-22, now 7 days.",
  "MAINTENANCE (repeated) -- this scheduled task's own stored instructions still say 'Everything must say $100,000' for the loan-figure check. That figure was deliberately changed to $25,000 by Joshua on 2026-10-05 (CHANGELOG, register DEC-MAX-LOAN resolved) and has now been independently reconfirmed clean for the 3rd straight week. The task prompt should be updated to expect $25,000. Opened 2026-11-15, now 14 days.",
  "Yext PowerListings feed (Salem/Dixie/GNP source): chamberofcommerce.com's Harrisonburg listing still not re-verified. Recommend confirming with whoever manages the Yext account whether it was cancelled outright or just corrected on the Bing side. Opened 2026-08-22, now 99 days.",
  "One-time login: Apple Business Connect -- Harrisonburg/Roanoke/Waynesboro address fixes still needed. Opened 2026-08-22, 99 days.",
  "FFLeasy Harrisonburg (/virginia/harrisonburg/9854) -- RECONFIRMED STILL LIVE 2026-11-29 via direct browser fetch (bypassed the general blackout), still 'DIXIE PAWN INC'. Opened 2026-09-06, 84 days.",
  "Facebook: 4 previously-flagged unclear Facebook results (valleypawnlex, @valleypawnIV, profile 100057490088122, Valley-Pawn-367260950022473) still not re-checked this run -- still need a logged-in manual check. Opened 2026-10-25, 35 days.",
  "Answer the BBB complaint holding Harrisonburg (Dixie Pawn profile) -- still shows 1 complaint, failure to respond. Management info on this profile now correctly shows Joshua Davis (resolved separately). Opened 2026-08-22, 99 days.",
  "Decision: stand up GunBroker marketplace selling for the 5 FFLs. Opened 2026-08-22, 99 days.",
  "Decision: convert /shop (eBay outbound links) into real product pages. Opened 2026-08-22, 99 days.",
  "BBB Waynesboro wrong phone number -- not re-checked this run, carried forward. Opened 2026-08-30, 91 days.",
  "YellowPages dixie-pawn-inc-452862505 -- blocked (Cloudflare) this run, last known genuine 404; Goldilocks digest separately reports it fixed. Recommend confirming once more before closing out. Opened 2026-08-30, 91 days.",
  "MasterFFL/GunBroker Culpeper profile -- not re-checked this run (time-boxed). Opened ~2026-08-22, 99 days.",
  "BBB Harrisonburg Verona 2nd-location merge -- not reconfirmed this run either way. Opened 2026-10-11, now 49 days.",
  "mallsinamerica.com 'Dixie Pawn' ghost listing (Spotswood Valley Square, Harrisonburg) -- not re-verified this run, carried forward STILL LIVE, low priority. Opened 2026-10-18, 42 days.",
  "STRATEGIC: Roanoke review gap vs. The PawnShop's 3 combined locations widened again to -1,432 (from -1,419) -- Valley Pawn gained 3 reviews this period but the competitor's combined count gained 16. A business/marketing decision, not a listing fix. Opened 2026-08-22 (as a tracked item), 99 days.",
  "Facebook: the 2 remaining ambiguous legacy pages (dixiepawnhburg, Gold-N-Pawn-61555619674119) returned 'This content isn't available right now' for the 3rd consecutive week -- increasingly likely both are gone, but still needs a logged-in manual check to confirm. Opened 2026-11-15, 14 days.",
  "Facebook brand page (thevalleypawn) email is a personal Gmail address (fullcirclepawn@gmail.com), not an @fcfpawn.com address -- worth deciding if that's acceptable or should be swapped. Still no phone field. Opened 2026-11-22, 7 days.",
  "Harrisonburg competitor 'The Coin & Gift Shop' continues to beat Valley Pawn in organic Google and AI-answer visibility for gold-selling queries -- recommend formally tracking it going forward alongside Pawn Emporium and JBS Pawn. Opened 2026-11-01, 28 days."
 ],
 "needs_joshua_opened": {
  "Confirm the real YouTube channel (@TheValleyPawn vs. the wrong @valleypawn7077)": "2026-11-29",
  "BBB Gold-N-Pawn Roanoke now 404 -- confirm resolved": "2026-11-29",
  "Total FFL-directory verification blackout this week (bot-blocks everywhere)": "2026-11-29",
  "Roanoke FFL renewal date mismatch (registry needs updating to 2030-01-01)": "2026-11-22",
  "BBB Harrisonburg management info discrepancy -- now resolved on this profile, complaint itself still open": "2026-11-01",
  "FFLs.com Harrisonburg legacy Dixie Pawn name -- resolved again, watching for a 2nd flip": "2026-11-08"
 },
 "ageing_over_30_days": [
  "Yext PowerListings feed -- Bing symptom cleared, chamberofcommerce.com still bad (opened 2026-08-22, 99 days)",
  "Apple Business Connect login (opened 2026-08-22, 99 days)",
  "BBB complaint Harrisonburg (opened 2026-08-22, 99 days)",
  "GunBroker marketplace decision (opened 2026-08-22, 99 days)",
  "/shop conversion decision (opened 2026-08-22, 99 days)",
  "BBB Waynesboro wrong phone (opened 2026-08-30, 91 days)",
  "YellowPages dixie-pawn rename -- likely resolved, confirming (opened 2026-08-30, 91 days)",
  "FFLeasy Harrisonburg claim (opened 2026-09-06, 84 days)",
  "MasterFFL/GunBroker Culpeper stale FFL# (opened ~2026-08-22, 99 days)",
  "Facebook dixiepawnhburg unverified (opened 2026-08-22, 99 days)",
  "Facebook legacy Gold-N-Pawn page 100041735065936 still live (opened 2026-08-22, 99 days)",
  "Roanoke strategic review gap (opened 2026-08-22, 99 days)",
  "BBB Harrisonburg Verona 2nd-location merge (opened 2026-10-11, now 49 days)",
  "mallsinamerica.com Dixie Pawn ghost (opened 2026-10-18, 42 days)",
  "Facebook 4 unclear legacy results (opened 2026-10-25, 35 days)",
  "Harrisonburg competitor The Coin & Gift Shop outranking us (opened 2026-11-01, 28 days)"
 ],
 "resolved_do_not_reopen": [
  "Roanoke suite: the store occupies BOTH Suite C and Suite D. The ATF FFL record's '2362-D' is CORRECT, not drift. Customer-facing canonical remains 'Suite C'. Never flag or 'fix' 2362-D.",
  "'Trusted Since 1988' is CORRECT (locations date to 1988; Full Circle Finance formed 2014). Not a defect.",
  "There is NO legacy 'dixie-pawn' eBay account. All 5 eBay stores are correctly branded valley_pawn_{city}.",
  "Yelp 'dixie-pawn-harrisonburg' -- RENAMED by Yelp to valley-pawn-harrisonburg as of 2026-08-30. Do not re-flag.",
  "GunBroker/MasterFFL claim for all 5 stores was COMPLETED 2026-09-29. Do not reopen the claim task itself.",
  "Harrisonburg's official address IS '1790 East Market Street, Suite 22, Harrisonburg, VA 22801.' A Harrisonburg address shown WITHOUT Suite 22 is the actual defect.",
  "Bing Places: all 5 Valley Pawn listings confirmed Published with correct addresses. Do not re-request a Bing Places login for this.",
  "Harrisonburg's Google Business Profile showing 'Ste 22' is CORRECT -- do not reopen.",
  "Harrisonburg Google Maps and Bing Maps public listings BOTH confirmed showing 'Suite 22' correctly again 2026-11-29 (5th straight week).",
  "Roanoke Suite C on both Google Maps and the public Bing Maps render: confirmed correct again 2026-11-29. Known display-only RENDER MISMATCH (Bing) cleared since 2026-11-01 -- do not re-flag unless it drops again.",
  "Waynesboro IS open Wednesdays (changed 2026-10-14). Verified live again 2026-11-29 via Google Maps and Bing Maps.",
  "Bing Places Lexington phantom 6th 'Salem' location -- RESOLVED 2026-11-08, reconfirmed clean again 2026-11-29.",
  "Max loan amount: CONFIRMED $25,000 is correct (Joshua decided 2026-10-05). Reconfirmed clean for the 3rd straight week. This task's own stored prompt still says '$100,000' and needs a manual prompt update -- see needs_joshua (repeated).",
  "gunmade.com Salem phantom-active listing: RESOLVED -- absent from the native FFL_DRIFT.md check for 3+ consecutive weeks. Do not re-flag unless it reappears.",
  "Second Culpeper Facebook page (100478091680300): 301-redirects to the canonical Culpeper page -- merged/removed by Meta. Not re-checked this run, no reason to expect regression.",
  "Facebook Waynesboro 'page-ID mismatch' flagged 2026-11-08: NOT a real duplicate -- the logged ID 301-redirects to the canonical 100026420539296. Use that ID going forward.",
  "Yelp Gold-N-Pawn Roanoke: RESOLVED 2026-11-29 -- gold-n-pawn-roanoke now 301-redirects to valley-pawn-roanoke-2, correctly branded, 4.9/450ish reviews shown under the new URL.",
  "FFLs.com Harrisonburg: RESOLVED again 2026-11-29 (back to 'Valley Pawn' / FULL CIRCLE FINANCE INC, correct Suite 22, correct Dec 2027 expiration) after regressing to legacy name between 11-15 and 11-22 -- watch one more week before fully archiving given that one prior flip."
 ]
}

with open("Ai Optimized Marketing/AI-Search-GEO/presence/presence_scorecard_latest.json", "w") as f:
    json.dump(data, f, indent=1)

with open(f"Ai Optimized Marketing/AI-Search-GEO/presence/presence_scorecard_2026-11-29.json", "w") as f:
    json.dump(data, f, indent=1)

print("scorecard written OK, bytes:", len(json.dumps(data)))
