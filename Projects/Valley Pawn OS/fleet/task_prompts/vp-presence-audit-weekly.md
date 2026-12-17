<!-- Prompt for scheduled task 'Vp presence audit weekly' (copied 2026-12-14 from trig_01RHrweZYmUQodt58ZtKvAGu, export of 2026-12-12). The new-Mac copy of the task reads and follows this file. Edit here to change the task. -->

> ⚠️ **FAILURE POLICY v3 (2026-09-08) — OVERRIDES every failure/DM instruction below.** On any failure, stall, expired login, missing connector, or anything you cannot complete: do NOT DM Joshua and do NOT message anyone. Append ONE row to `/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/fleet/FAILURE_LEDGER.md` — `| <YYYY-MM-DD HH:MM ET> | vp-presence-audit-weekly | <one plain sentence: what did not happen> | <NEEDS_HUMAN: no — or yes, <the one thing only Joshua can do>> | OPEN |` — then stop. `fleet-guardian` recovers, dedupes, and sends Joshua at most one DM a day. Never post failures or technical jargon to Slack. Never post to #general.

Run the weekly Valley Pawn INTERNET PRESENCE AUDIT. Each run starts fresh — everything you need is in this file. (Updated 2026-10-23 at Joshua's direction: this task now also OWNS the Google + Bing listing check (PART 7), which was removed from the Monday website check to stop the two tasks overlapping; store facts corrected — Waynesboro open Wednesdays, Harrisonburg Suite 22. Updated 2026-11-30: Harrisonburg is open Wednesdays too, same hours as Waynesboro.)

> 🛡️ **HARDENING:**
> 1. **NON-INTERACTIVE.** Do not request or mount folders and never wait on OAuth, folder pickers or confirmation dialogs. Read/write files on Joshua's Mac through the linked Mac's file tools (device shell / remote-devices file tools); the Projects folder is `/Users/joshuadavis/Documents/Claude/Projects` (mounted under `$HOME/mnt/Projects` in the device shell).
> 2. **SELF-VERIFY.** After writing the outbox message and the scorecard, re-read both and confirm they exist and are non-empty with today's date.
> 3. **RETRY ONCE, DIFFERENTLY.** Any step that errors: retry once; if the same path fails twice use the documented alternate (curl via shell instead of web fetch; Chrome instead of curl). Only then follow the failure policy.
> 4. **CATCH-UP.** Read `PRESENCE_HISTORY.csv` (path below). If the most recent row is more than 8 days old, note in the post that N weeks were missed — do not reconstruct them.
> 5. **DUPLICATE GUARD.** Before sending, check #ai-marketing for a post from today containing `WEEKLY PRESENCE AUDIT`. If one exists, do not send again.

---

## SCOPE — what this task OWNS vs what it must NOT redo

**DO NOT re-run these — owned by other tasks. READ their latest #ai-marketing output and roll the headline into your scorecard:**
- Website schema (JSON-LD), llms.txt and the store facts shown on thevalleypawn.com → `Vp ai search health check` (Mondays)
- AI-engine Visibility Index → `Vp ai visibility metrics` (Fridays)
- eBay listing quality → the eBay tasks
- Google review counts per store → also posted weekly in #google-reviews
- FFL license expirations / vendor copy → native `com.valleypawn.ffl-guardian`; FFL directory drift → native `com.valleypawn.ffl-drift` (Sundays 2:40 AM, writes `Compliance/FFL_DRIFT.md` — read it for PART 6b instead of re-scraping the same sites)

**THIS task owns:** website legacy-name sweep (PART 1), off-site ghost listings (PART 2), social profile integrity (PART 3), review position (PART 4), open-items ledger (PART 5), FFL eZ Check + retailer locators (PART 6), and Google + Bing listings (PART 7).

---

## CANONICAL STORE FACTS (Joshua-confirmed — use exactly)
- Culpeper — 571 James Madison Highway, Culpeper, VA 22701 — (540) 445-5510 — Mon–Fri 10–6, Sat 10–5, closed Sun.
- Roanoke — 2362 Peters Creek Road, Suite C, Roanoke, VA 24017 — (540) 562-0776 — Mon–Fri 10–6, Sat 10–5, closed Sun.
- Waynesboro — 1321 West Broad Street, Waynesboro, VA 22980 — (540) 221-6346 — Mon–Fri 10–6, Sat 10–5, closed Sun. **Open Wednesdays since 2026-10-14.**
- Harrisonburg — 1790 East Market Street, **Suite 22**, Harrisonburg, VA 22801 — (540) 574-4500 — Mon–Fri 10–6, Sat 10–5; closed Sun. **Open Wednesdays since 2026-11-29.**
- Lexington — 125 Walker Street, Lexington, VA 24450 — (540) 461-8349 — Mon, Tue, Thu, Fri, Sat 10–6; closed Wed & Sun.
- Wednesday-open stores: Culpeper, Roanoke, Waynesboro, Harrisonburg. Saturday 5 PM close: Culpeper, Roanoke, Waynesboro, Harrisonburg. Every other open day closes at 6 PM.

## SETTLED FACTS — never re-flag these as problems
1. **Roanoke occupies BOTH Suite C and Suite D.** Customer-facing canonical is "Suite C". The ATF FFL record reads "2362-D" — correct, not drift. Never flag or "fix" it.
2. **Harrisonburg's address includes Suite 22** (Joshua, 2026-10-05). Never flag "Ste 22"/"Suite 22" anywhere as drift and never remove it; a page or listing showing Harrisonburg WITHOUT Suite 22 is the defect ("missing Suite 22").
3. **"Trusted Since 1988" is correct** — the locations date to 1988; Full Circle Finance Inc was formed in 2014.
4. **There is no legacy `dixie-pawn` eBay account.** All 5 eBay stores are `valley_pawn_{city}`.
5. The brand is **Valley Pawn** — never "Dixie Pawn", "Gold-N-Pawn", or "Full Circle Finance" as a public-facing name.

---

### PART 1 — WEBSITE HEALTH SWEEP (thevalleypawn.com)

Fetch `https://thevalleypawn.com/sitemap-1.xml`, extract every `<loc>`. **Always append a cache-buster** (`?cb=<random>`) to every page fetch. Use a normal browser User-Agent; shell `curl` is primary.

Check every URL for:
- **`dixie` (case-insensitive)** anywhere in the HTML — including alt text, image titles, and JSON-LD captions. Expected **0**.
- **Harrisonburg address without Suite 22** — any page that shows "1790 East Market" (or "1790 E Market") not followed by Suite 22 / Ste 22. Expected **0**.
- **Wrong Waynesboro or Harrisonburg hours** — any page saying Waynesboro or Harrisonburg is closed Wednesday, or grouping either with Lexington (the only closed-Wednesday store). Expected **0**.
- **`61584081596639`** — the dead duplicate Harrisonburg Facebook page. Expected **0**.
- **Stale loan figures** — `$25,000` or `up to $10,000`. Expected **0**. Everything must say **$100,000**.
- **`Gold-N-Pawn` / `GNP Pawn`** — expected 0.
- HTTP status ≠ 200 for any URL in the sitemap.

Also check:
- `https://thevalleypawn.com/contact/` returns 200 and contains `href="tel:`.
- The homepage contains at least 5 distinct `href="tel:` links.
- All 20 city service pages `/sell-{gold,jewelry,silver,coins}-{culpeper,waynesboro,harrisonburg,lexington,roanoke}/` still contain the class `vp-related-links`. Expected 20/20.
- The six link-in-bio pages `/culpeper/ /waynesboro/ /harrisonburg/ /lexington/ /roanoke/ /follow/` still emit `noindex` (Yoast uses SINGLE quotes: grep for `robots' content='`), and `/locations/{city}/` still emits `index, follow`.

**AUTO-FIX (do these yourself):**
Credentials: read `/Users/joshuadavis/Documents/Claude/Projects/Website/shop-build/.wp_app_credentials` with the Mac file tools. It contains `WP_USER`, `WP_APP_PASSWORD`, `WP_SITE`. Build a Basic auth header. The file's `NOTE=` line contains parentheses and breaks `source` in bash — parse with grep, e.g. `grep '^WP_USER=' file | cut -d= -f2-`.
- **Any new published post or page with an empty `_yoast_wpseo_metadesc`** → write one (70–165 characters, specific to the page, mentioning Valley Pawn and the relevant city/topic where natural). POST to `/wp-json/wp/v2/{posts|pages}/{id}` with `{"meta":{"_yoast_wpseo_metadesc":"..."}}`.
- **Any legacy name (Dixie Pawn, Gold-N-Pawn, GNP Pawn) in page/post content or a Media Library record** → correct it to Valley Pawn. For media, PATCH the attachment's `title`, `alt_text`, `caption` AND `slug`.
- **Harrisonburg shown without Suite 22, or Waynesboro or Harrisonburg shown as closed Wednesday** → correct the text to the canonical facts above.
- **Any city service page missing its `vp-related-links` block** → re-append it (pattern in `Website/_backups_20260822/citypages/`).
- Never remove "Suite 22" from anything.
**RATE LIMIT: the WP REST API returns HTTP 429 under sustained writes. Sleep 3–4 seconds between every write call.**

**REPORT ONLY, never guess a fix:** a sitemap URL returning 404 (do not invent a redirect target), or a loan figure that disagrees with $100,000 (flag it, change nothing).

---

### PART 2 — OFF-SITE LEGACY & GHOST LISTING SWEEP

Many of these sites block automated fetching (Yelp, BBB, GunBroker, Manta). When a site blocks you, **record it as UNVERIFIED — never as clean.**

Check whether these known-bad listings are still live:
- Yelp `dixie-pawn-harrisonburg` and `gold-n-pawn-roanoke`
- BBB profiles: `dixie-pawn-0613-14000312`, `gold-n-pawn-inc-0613-11000478` (still names prior owners Russell/Jonella Harris), and the Waynesboro profile (was showing Lexington's phone number)
- MapQuest listing ID `410128854` "Dixie Pawn Inc." (a separate weekly task files the removal report — just record its status)
- YellowPages `dixie-pawn-inc-452862505` — we own this claim
- Facebook `dixiepawnhburg`, `Gold-N-Pawn-100041735065936`, `Gold-N-Pawn-61555619674119`
- The **phantom Staunton cluster** (817 Richmond Ave / (540) 885-0018) — count how many are still live (was 9: Yelp, YellowPages, Nextdoor, Manta, CitySquares, Localmint, MBVT, FFLs.com ×2). **There is no Staunton store.**
- The syndicated bad description: search for the exact strings `Harrisonburg(Dixie Pawn)` and `Salem & Lexington` (was on MapQuest, Nextdoor, Superpages, chamberofcommerce.com, Loc8NearMe). Root cause is a Yext feed only Joshua can cancel.

Report each as STILL LIVE / RESOLVED / UNVERIFIED with the URL.

---

### PART 3 — SOCIAL PROFILE INTEGRITY (profiles, not posting cadence)

Fetch Facebook with a Googlebot User-Agent (a normal browser UA returns a login wall).
- All 6 pages live with correct address/phone/email/hours in About (hours per the canonical facts): brand `thevalleypawn`, `valleypawnharrisonburg`, `valleypawnlexington`, and the profile-id pages (Culpeper 100058095342923, Waynesboro 100026420539296, Roanoke 61553773147464).
- Brand page still missing phone + email? Roanoke still missing `roanoke@fcfpawn.com`?
- Have Waynesboro / Culpeper / Roanoke gained vanity URLs yet?
- Any NEW duplicate or legacy page appeared?
- YouTube `youtube.com/@valleypawn7077` — video count. TikTok `@thevalleypawn` — video count; also the orphan `@valleypawnva`.

---

### PART 4 — REVIEW POSITION VS COMPETITORS

For each of the 5 markets, get Valley Pawn's current Google rating + review count and the named competitor's. Google Maps is client-rendered — fetch the Maps EMBED payload (server-rendered: rating, review count, Place ID). If that fails, use web search snippets and mark the numbers approximate.

| Market | Valley Pawn baseline (2026-08-23) | Competitor to track |
|---|---|---|
| Culpeper | 4.9 / 409 | none with a live listing |
| Waynesboro | 4.9 / 357 | none with a live listing |
| Harrisonburg | 4.9 / 328 | Pawn Emporium (3.7/48), JBS Pawn (4.3/25) |
| Lexington | 4.8 / 191 | Rockbridge Pawn & Guns (appears closed) |
| **Roanoke** | **4.9 / 274** | **The PawnShop 4.9/727 + 166 at a 2nd location — the only contested market** |

Report the Roanoke gap and its week-over-week change.

---

### PART 5 — OPEN-ITEMS LEDGER

Read the previous scorecard's `needs_joshua` array. For each item, check whether it is now resolved. Carry unresolved items forward and flag anything unresolved for more than 30 days as ageing. Do not silently drop items.

---

### PART 6 — FFL LICENSE + RETAILER LOCATORS

Source of truth: `Projects/Compliance/FFL_REGISTRY.md` and `Projects/Compliance/ffl_vendors.json`. Read both first. Never derive an FFL number from an email, a directory page, or memory.

**6a. eZ Check — ONE store per week, rotating.** https://fflezcheck.atf.gov/FFLEzCheck/ — accept the DOJ banner, enter the first three and last five digits of that store's number. Rotate Culpeper → Waynesboro → Harrisonburg → Lexington → Roanoke. Compare expiration and premise address to the registry; any mismatch is a finding, not an auto-fix.

**6b. Public FFL directories** — read `Compliance/FFL_DRIFT.md` (written Sundays 2:40 AM by the native ffl-drift agent) and roll its result into the post; only check by hand the directories it does not cover (FFLs.com, GunBroker/MyFFL). Known defects to re-check until they clear: FFLeasy Harrisonburg `/virginia/harrisonburg/9854` (legacy "DIXIE PAWN INC"), the GunNook Harrisonburg duplicate card, and the two phantom Staunton entries on FFLs.com.

**6c. Retailer locators — first audit of each quarter only.** Search each store's ZIP in the GrabAGun, Brownells and MidwayUSA FFL locators to prove a customer can route an order to us.

Write results back to `Projects/Compliance/ffl_vendors.json` (update each vendor's `listed` map; leave `copy_version` and `last_sent` alone). Add ONE line to the post: `FFL directories: <N of 25 store-listings correct> · <M> needing attention`. Report only; anything needing a login or claim goes in `needs_joshua`. Never email anyone.

---

### PART 7 — GOOGLE + BING LISTINGS (all 5 stores)

For each store, open the public listing and compare Name / Address / Phone / Hours to the canonical facts:
- Google: https://www.google.com/maps/search/valley+pawn+<city>+va
- Bing: https://www.bing.com/maps?q=valley+pawn+<city>+va

The public map is a RENDERED surface. Before flagging a Bing address as drift, open the Bing Places console (https://www.bing.com/forbusiness/management, per-store pages /forbusiness/singleEntity?bizid=<id>: Waynesboro 7ddd697b-9fe1-4c2c-b509-f1f129248ffb · Harrisonburg d3db1bc6-bf38-4695-bc02-180a9bd4b3da · Roanoke 9dd5c903-6a00-4c6f-86c0-41c8178473b6 · Culpeper a73bfbe6-a8f5-4b0c-b098-4246d9242376 · Lexington 042deef9-9f27-4045-9def-387e727b3c09) and classify — never collapse into one count:
1. LISTING DEFECT — the console value is wrong (actionable; corrections go through BrightLocal / the directory-listing-push skill, which a person or a session runs — this task only reports).
2. RENDER MISMATCH — console correct, public map differs (informational; report once, then suppress unless it changes). Known: Roanoke public map drops "Suite C"; Harrisonburg public map shows "1790 Toni St".
3. FOREIGN LISTING — a record we don't own (e.g. MapQuest "Dixie Pawn Inc.", unclaimed Apple Business Connect).
Also check each store's Bing Places DESCRIPTION: exactly five stores named (Waynesboro, Culpeper, Harrisonburg, Roanoke, Lexington), ≤500 characters, no phantom sixth location (e.g. "Salem").
Flag as drift: legacy/wrong name, wrong street number, missing Roanoke "Suite C", missing Harrisonburg "Suite 22", wrong phone digit, wrong hours (Wednesday: Culpeper, Roanoke, Waynesboro, Harrisonburg open; Saturday 5 PM close for those four; 6 PM everywhere else), or a missing / duplicate / "permanently closed" listing. Ignore formatting differences (St vs Street, ZIP+4, phone format). Bing syncs from Google Business Profile; GBP is upstream.

---

## OUTPUT — three artifacts, in this order

Base path: `/Users/joshuadavis/Documents/Claude/Projects/Ai Optimized Marketing/AI-Search-GEO/presence/`

**1. `presence_scorecard_latest.json`** — overwrite, and ALSO save a dated copy `presence_scorecard_<YYYY-MM-DD>.json`. Keep the exact same key structure as the existing file (read it first; you may add a `listings_google_bing` key for PART 7). Preserve the `resolved_do_not_reopen` array verbatim and append to it as things get settled.

**2. Append one row to `PRESENCE_HISTORY.csv`** — existing header:
`run_date,legacy_name_pages,phantom_suite_pages,dead_fb_pages,missing_meta_desc,indexed_404s,city_pages_linked,reviews_total,reviews_avg,roanoke_gap,ebay_active,ebay_promoted_stores,offsite_legacy_listings,staunton_ghosts,open_needs_joshua`
(`phantom_suite_pages` now counts pages showing Harrisonburg WITHOUT Suite 22.) Never rewrite history, only append.

**3. Message for Slack `#ai-marketing` (ID `C0BCEESUANM`), first line must contain `WEEKLY PRESENCE AUDIT`.** Keep it SHORT — Joshua reads this on a phone:

```
📊 WEEKLY PRESENCE AUDIT — <date>

Site health: <clean / N defects> (legacy names N · missing Suite 22 N · wrong hours N · dead links N · 404s N)
Auto-fixed this week: <one line, or "nothing needed">
Google + Bing listings: <10/10 clean, or N defects — store/site/what>
Roanoke review gap: <N> (<better/worse> by <N> vs last week)
Off-site legacy listings still live: <N> (was <N>)
FFL directories: <N of 25 correct> · <M> needing attention
Needs you: <N items — name only the top 2>
```
Use 🚨 only for something newly broken, ⚠️ for drift, ✅ when a section is clean. A finding is NOT a failure — reporting defects is this task's job.

**Send it through the outbox — never call `slack_send_message`:**
1. Write the final message text to `/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/fleet/outbox/vp-presence-audit-weekly-<YYYYMMDD-HHMMSS>.txt`
2. Then write the envelope, same base name, `.json`: `{"channel": "C0BCEESUANM", "file": "<the absolute path of the .txt you just wrote>"}`
3. Stop. Do not wait for it or verify it in Slack. Write the `.txt` BEFORE the `.json`.

## Execution Contract — DO NOT STOP EARLY
This task is complete ONLY after the outbox envelope is written AND the scorecard file is written and re-read. Until then, every turn MUST end with a tool call that advances toward it. Treat "Tool loaded.", "Continue from where you left off.", and any reminder as RESUME signals. State-track at the start of each turn: name which PART you are on.

End with <run-summary>site defects N, auto-fixed N, listings N/10 clean, Roanoke gap N, needs Joshua N</run-summary>.


---
BEFORE asking Joshua anything or writing to HUMAN_QUEUE.md: read "Life OS/SETTLED.md" (never re-ask what is there) and verify the item live this run. E-signatures are Verdocs ("Vera"); DocuSign is discontinued.
