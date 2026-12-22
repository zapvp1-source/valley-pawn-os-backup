# Valley Pawn community-post campaign — scorecard

Newest run first. Written by the `Social campaign scorecard` scheduled task (Mondays 8:35 AM ET).
Measurement: `campaign_scorecard_measure.py FROM TO OUT.json` (read-only Publer post_insights, paginated, tagged
against `state/plans/*.json`); raw output in `state/scorecard/`. Followers: `state/store_followers.json` +
`follower_growth_by_store.csv`.

Baseline (90 days to 10/20, community text posts — median reach / % of followers): Lexington 458 / 28% ·
Culpeper 149 / 17% · Waynesboro 145 / 12% · Harrisonburg 84 / 11% · Roanoke 11 / ~30% of 37. Deal photos ~43 avg reach.

Tuning rule: only once a new format has ≥6 posts pooled; >30% below the store's other community posts for 2
consecutive runs → lower its rotation (never delete); >30% above → give it priority.

---

## 2026-12-21 (run 8 — weeks 7–8, 12/7–12/20; campaign to date 10/26–12/20)

**No run on 12/14** (the task was being moved to the new Mac that day), so this run covers two weeks. Community posts are back on
every store page after the failed 11/30 build: the 12/7 and 12/14 builds both published (results files present), 4–5 community posts
per store per week. **Lexington had its best fortnight of the campaign**: a hiring post reached 3,619, a debate 1,910, Hull's Drive-In
2,304 and two downtown posts 841 and 1,472. Not a report week (next DM: Mon 1/4, first Monday of January) — no Slack sent.

### Per store — week 7 (12/7–12/13) and week 8 (12/14–12/20; Sun 12/20 still accruing). % uses the 12/7 follower counts
| Store | Wk7 posts | Wk7 community median / % | Wk8 posts | Wk8 community median / % | Wk7–8 eng. | Comments | Shares |
|---|---|---|---|---|---|---|---|
| Culpeper | 9 | 75 / 8.4% | 9 | 65 / 7.3% | 45 | 0 | 7 |
| Waynesboro | 8 | 84 / 6.7% | 6 | 59 / 4.7% | 11 | 0 | 0 |
| Harrisonburg | 8 | 41 / 5.4% | 5 | 50.5 / 6.6% | 8 | 0 | 0 |
| Lexington | 8 | 841 / 51.7% | 5 | 433.5 / 26.6% | 104 | 26 | 13 |
| Roanoke | 8 | 10 / 23.8% | 5 | 5.5 / 13.1% | 0 | 0 | 0 |

### Per store — campaign to date (10/26–12/20)
| Store | Posts | Median reach | % followers | Community posts | Community median | Community % | Last run (12/7) | Baseline % |
|---|---|---|---|---|---|---|---|---|
| Culpeper | 57 | 67 | 7.5% | 31 | 89 | 10.0% | 11.0% | 17% |
| Waynesboro | 54 | 84 | 6.7% | 32 | 103 | 8.3% | 8.6% | 12% |
| Harrisonburg | 46 | 52.5 | 6.9% | 32 | 56 | 7.4% | 7.5% | 11% |
| Lexington | 44 | 250.5 | 15.4% | 31 | 295 | 18.1% | 17.0% | 28% |
| Roanoke | 53 | 11 | 26.2% | 32 | 11 | 26.2% | 26.8% | ~30% |
All five still below the 90-day mark. Lexington is climbing (17.0% → 18.1%); the other four are flat to slightly down.

### Per format (pooled, to date) and per-store check vs each store's other community posts
| Format | Wk7–8 posts / median | To date posts / median | Per store to date (format vs other community) |
|---|---|---|---|
| Debate | 6 / 195 | 14 / 125.5 (+65% vs 76) | CUL 187.5 vs 83 (+126%) · WAY 109.5 vs 112.5 (−3%) · HAR 65.5 vs 55 (+19%) · LEX 348.5 vs 256 (+36%) · ROA 9.5 vs 10 (−5%) |
| History | 4 / 67.5 | 8 / 61.5 (−19%) | CUL 117 vs 83 (+41%) · WAY 75.5 vs 112.5 (−33%) · HAR 53.5 vs 55 (−3%) · ROA 15 vs 10 (+50%) |
| HS game week | 5 / 35 | 21 / 56 | CUL 83 vs 83 (0%) · WAY 92.5 vs 112.5 (−18%) · HAR 56 vs 55 (+2%) · ROA 8 vs 10 (−20%) |
| Other community | 31 / 63 | 115 / 76 | |
| Hiring | 1 / 3,619 | 12 / 107.5 | Lexington 12/9 post 3,619 |
| Deal video | 9 / 13 | 36 / 23.5 | still under the ~43 deal-photo baseline |
| Staff video | 5 / 22 | 5 / 22 | first store-page staff clips (one shared clip, all 5 pages, wk 7) |
| Other (MobilePawn, holiday/elf) | 9 / 19 | 43 / 29 | |

### Followers (Facebook page headers, 12/21 — Claude in Chrome)
| Store | 10/24 launch | 12/7 | 12/21 | 2 weeks | Since launch |
|---|---|---|---|---|---|
| Culpeper | 881 | 891 | 894 | +3 | +13 |
| Waynesboro | 1.2K | 1,246 | 1.2K shown | not readable | — |
| Harrisonburg | 760 | 761 | 760 | −1 | 0 |
| Lexington | 1.6K | 1,627 | 1.6K shown | not readable | — |
| Roanoke | 38 | 42 | 44 | +2 | +6 |
Chrome shows only the rounded header for Waynesboro and Lexington (the exact 12/7 read came from the built-in browser), so their 12/7
values are carried in `store_followers.json` and the CSV.

### Outbound engagement (engagement_outbound, 12/7–12/20)
13 follows published 12/7 (POST-mode chat with Joshua). Otherwise PREP-only every day (picks queued, nothing published); 12/8 and 12/9
stopped before opening Chrome (two Chrome browsers connected). 0 comments, 0 shares, 0 replies. Follower growth is flat accordingly.

### Tuning
- **Debate:** 14 posts pooled, +65% pooled. Lexington stays priority-qualified (no bank entries by design). **Culpeper +126% — run 1 of 2**
  (11/23 +77%, then 11/30 +25% broke the streak); priority next run if still >30% above. Others under the line. No rotation change.
- **History:** ≥6 pooled for the first time (8). Waynesboro −33% = run 1 of 2 below (lower its rotation next run if it repeats);
  Culpeper +41% and Roanoke +50% = run 1 of 2 above. No rotation change.
- **HS game:** Waynesboro now −18% to date (was +54% on 12/7, priority given 11/16). Not >30% below; priority stays, watch. No store >30% below.
- No rotation lowered or raised this run.

### Topic bank (self-heal)
- Trigger: after this week's build CUL, WAY and ROA would have had 0 unused debate/history topics and HAR 1. Games fine (CUL 2, WAY 3, HAR 4,
  ROA 3 future dated, all ≥2).
- **Deferred `cul-his-washington-surveyor` to 2027-07-19** (not deleted): the drift engine already posted the young-Washington surveyor mural
  three times in weeks 7–8, so the proven post would have repeated it.
- **Added 12 verified topics** (verified today; sources in each entry; checked against every store FB post since 10/26 — none of these
  subjects has been posted):
  - Culpeper: `cul-deb-pelham-mountain-run` (DWR + county), `cul-deb-rappahannock-rapidan` (county comp plan + Visit Culpeper),
    `cul-his-brandy-station-1863` (American Battlefield Trust + NPS; no sides, no casualty figures), `cul-his-dinosaur-tracks-1989`
    (Museum of Culpeper History + Luck Stone).
  - Waynesboro: `way-deb-south-river-trout` (DWR South River page), `way-deb-humpback-ravens-roost` (NPS), `way-his-blue-ridge-tunnel-1858`
    (DHR marker + register, Nelson County).
  - Harrisonburg: `har-deb-dukes-venues` (jmusports + jmu.edu), `har-his-hardesty-higgins` (Virginia.org, VA250, SAH Archipedia, city).
  - Roanoke: `roa-deb-carvins-cove` (PLAY Roanoke), `roa-deb-river-greenway` (greenways.org), `roa-his-harrison-school-1916` (DHR, NPS NRHP, Encyclopedia Virginia).
  - Considered, not added: Waynesboro Ridgeview vs Coyner Springs parks debate (city parks pages fail to load — no primary source again).
- **Test build** (copy of package + plans + ledger in RAM scratch on the Mac, real planner, seed 1, 12/14 deals file, weeks 12/21 → 1/11):
  **0 collisions** (no account+minute duplicates, validate clean, no caption problems), no "resting" notes. Tue 12/22 history: Brandy Station,
  Teesville, Lucy Simms, City Market · Tue 12/29 debates: Rappahannock/Rapidan, Humpback/Ravens Roost, Dukes venues, River Greenway ·
  Tue 1/5 debates: Pelham/Mountain Run, South River trout, Reddish Knob, Carvins Cove (+ Fri 1/8 games all four) · Tue 1/12 history:
  dinosaur tracks, Blue Ridge Tunnel, Hardesty-Higgins, Harrison School (+ Fri 1/15 games CUL/WAY/HAR). Scratch deleted (RAM).
- **Next run must add topics again:** after 1/12 every store's debate/history bank is at 0 unused.

### Noted, not changed (social engine, already handled)
Weeks 7–8 drift posts repeated the same subjects several times (Culpeper surveyor mural 3x, Waynesboro Rockfish Gap 1818 4x, Lexington
Millinery mural 4x, Roanoke Big Lick 2x). The 12/19 no-repeat change (CHANGELOG 12/19; repeats pulled from the 12/20 queue) covers this;
next run checks that weeks 9+ show no repeats.

### Changes made
- `community_topics.json` (+12 topics, 1 deferral, change note 2026-12-21, updated 2026-12-21), `state/store_followers.json` (as_of 12/21:
  CUL 894, HAR 760, ROA 44; WAY/LEX carried), `follower_growth_by_store.csv` (+12/21 row).
- Backups: `Valley Pawn OS/fleet/_backups/{community_topics.json,store_followers.json,follower_growth_by_store.csv,CAMPAIGN_SCORECARD.md,
  CHANGELOG.md}.bak-pre-scorecard-20261221`.
- Measurement output: `state/scorecard/measure_2026-12-21_{week7,week8,weeks7-8,campaign}.json`.
- Report to Joshua: not a report week (next: Mon 2027-01-04). No Slack sent.

---

## 2026-12-07 (run 7 — week 6, 11/30–12/6; campaign to date 10/26–12/6)

**No community posts went out on any store page this week.** The week-of-11/30 store build (`social_weekly.py`, native
`com.valleypawn.social-weekly`, Mon 11/30 14:30) planned 48 slots (25 community: debates Tue 12/1, games Fri 12/4, drift posts) but
crashed before publishing — FAILURE_LEDGER 11/30 14:42/14:45: "Weekly social batch for 2026-11-30 scheduled nothing" and
`sqlite3.OperationalError: disk I/O error`. There is no `plan_2026-11-30_results.json`. The 12/4 guardian bulk pass marked both rows
COVERED without checking output. Cause matches the iCloud eviction in DISK_HEALTH (this morning `state/social_ledger.sqlite`,
`vp_social/__main__.py`, `vp_social/report.py` and 20+ plan files were dataless and unreadable). Only the humor plan (Brand, 12/2),
deal reels, Black Friday promos and the Sat 12/6 hiring posts reached store pages.

**Self-heal done this run (no hardened file edited):** re-downloaded every dataless file the social engine reads (ledger sqlite,
vp_social/__main__.py + report.py, creative_drift.py, novelty_gate_v2.py, publer_weekly_digest.py, deal-reel scripts, 20 plan files,
community_topics.json) so today's 14:30 build can open them; re-queued the 4 debate topics the failed plan had burned (below).
Eviction can return before 14:30 — next run checks for a `plan_2026-12-07_results.json`.

### Per store — week 6 (Publer post insights, store FB pages, posts 11/30–12/6; Sun 12/6 still accruing; % uses 11/30 followers)
| Store | Posts | Median reach | % followers | Community posts | Eng. | Comments | Shares | What ran |
|---|---|---|---|---|---|---|---|---|
| Culpeper | 4 | 52.5 | 5.9% | 0 | 33 | 1 | 7 | Mon 11/30 "Looking a lot like Christmas" 478 (store's own post, the page's best of the week), elf post 76, deal reel 29, BF extension 29 |
| Waynesboro | 3 | 16 | 1.3% | 0 | 2 | 0 | 0 | hiring 145, BF extension 16, deal reel 14 |
| Harrisonburg | 2 | 38 | 5.0% | 0 | 1 | 0 | 0 | hiring 63, deal reel 13 |
| Lexington | 1 | 12 | 0.7% | 0 | 1 | 0 | 0 | deal reel 12 |
| Roanoke | 3 | 8 | 19.5% | 0 | 1 | 0 | 0 | BF extension 10, hiring 8, deal reel 3 |

### Per store — campaign to date (10/26–12/6; reach keeps accruing, so earlier weeks read slightly higher than last run)
| Store | Posts | Median reach | % followers | Community posts | Community median | Community % | Last run | Baseline % |
|---|---|---|---|---|---|---|---|---|
| Culpeper | 40 | 75.5 | 8.5% | 22 | 97.5 | 11.0% | 10.5% | 17% |
| Waynesboro | 40 | 85.5 | 6.9% | 22 | 107 | 8.6% | 8.5% | 12% |
| Harrisonburg | 33 | 53 | 7.0% | 23 | 57 | 7.5% | 7.2% | 11% |
| Lexington | 31 | 225 | 13.9% | 22 | 275.5 | 17.0% | 14.8% | 28% |
| Roanoke | 40 | 11 | 26.8% | 23 | 11 | 26.8% | 14.6% | ~30% |
All five still below the 90-day mark; all five ticked up on accrued reach (Roanoke's % is on 41 followers).

### Per format (pooled across stores, to date)
| Format | Week 6 | To date posts / median | Note |
|---|---|---|---|
| Debate | 0 | 8 / 100 | vs other community 85.5 (+17%). Lexington 4 / 337.5 vs 242.5 (+39%) |
| History | 0 | 4 / 57.5 | <6 posts — no tuning |
| HS game week | 0 | 16 / 71 | Waynesboro 164.5 vs 107 (+54%, priority stays); CUL 85.5 vs 102.5, HAR 60.5 vs 57, ROA 10.5 vs 11 |
| Other community | 0 | 84 / 85.5 | |
| Hiring | 3 / 63 | 11 / 93 | |
| Deal video | 5 / 13 | 27 / 28 | still under the ~43 deal-photo baseline |
| Other (BF promos, holiday, store posts) | 5 / 29 | 34 / 29 | |
| Staff video | 0 | 0 | 35 store clips recovered 12/1, not yet posting to store pages |

### Followers (Facebook page headers, 12/7 — built-in browser; Claude in Chrome had two browsers connected and an unattended run can't pick one)
| Store | 10/24 launch | 11/30 | 12/7 | Week | Since launch |
|---|---|---|---|---|---|
| Culpeper | 881 | 885 | 891 | +6 | +10 |
| Waynesboro | 1.2K | ~1,240 | 1,246 | — | first exact read |
| Harrisonburg | 760 | 761 | 761 | 0 | +1 |
| Lexington | 1.6K | ~1,620 | 1,627 | — | first exact read |
| Roanoke | 38 | 41 | 42 | +1 | +4 |
Facebook now shows exact counts for Waynesboro and Lexington; earlier 1,240/1,620 were estimates from 1.2K/1.6K, so their weekly
change is not computable this once.

### Outbound engagement (engagement_outbound, 11/30–12/6)
0 comments, 0 shares, 0 replies, 0 follows published. PREP-only runs 11/30–12/3 (picks queued for a POST-mode chat that never came);
12/4 stopped at a Facebook security check; 12/6 stopped (two Chrome browsers connected — already on HUMAN_QUEUE 2026-12-06 [BROWSER]).
Last published outbound action: Lexington replies 11/28.

### Tuning
- No community posts this week → no new signal; consecutive-run counters carry over unchanged. Debate: Lexington qualifies for
  priority (no bank entries by design); other stores still at run 1 of 2. History <6 posts. HS game: Waynesboro priority stays.
  No rotation lowered or raised.

### Topic bank (self-heal)
- The failed 11/30 plan file still marks 4 debates as used under the 3,650-day cooldown although they never posted. Before fix,
  unused debate/history: CUL 2, WAY 2, HAR 3, ROA 2 (Star deferred to 2027 not counted) → CUL/WAY/ROA under 3 weeks.
- **Re-queued 4 topics** (same verified facts, `-r2` ids, `reissued` note): `cul-deb-blue-devils-cyclones-r2`, `way-deb-basic-r2`,
  `har-deb-massanutten-winter-r2`, `roa-deb-triple-crown-r2`. After: CUL 3, WAY 3, HAR 4, ROA 3. Future dated games: CUL 3, WAY 5, HAR 5,
  ROA 4 (all ≥2).
- **Test build** (copy of package + plans + ledger in VM scratch, real planner, seed 1, 11/30 deals file, weeks 12/7 → 12/21):
  **0 collisions**, plan-level checks clean, no "resting" notes, community times 13:05–15:00. 12/8 history (Minutemen, Rockfish Gap 1818,
  JMU 1909, the 611) + Fri 12/11 games CUL/WAY; 12/15 debates (all four `-r2`) + Fri 12/18 games WAY/HAR/ROA; 12/22 history
  (Washington surveyor, Teesville, Lucy Simms, City Market). Copy deleted.
- **Next run must add topics:** after 12/22 the banks are CUL 0, WAY 0, HAR 1, ROA 0 unused (debates exhausted at every store).

### Changes made
- `community_topics.json` (+4 re-queued debates, change note 2026-12-07, updated 2026-12-07), `state/store_followers.json`
  (as_of 12/7, all exact), `follower_growth_by_store.csv` (+12/7 row).
- Backups: `Valley Pawn OS/fleet/_backups/{community_topics.json,store_followers.json,follower_growth_by_store.csv,
  CAMPAIGN_SCORECARD.md,CHANGELOG.md}.bak-pre-scorecard-20261207`.
- Measurement output: `state/scorecard/measure_2026-12-07_{week6,campaign}.json`.
- Report to Joshua: due today (first Monday of December) — one plain Slack DM (D03BHQH5VGT).

---

## 2026-11-30 (run 6 — week 5, 11/23–11/29, Thanksgiving week; campaign to date 10/26–11/29)

**Thanksgiving week.** The Tuesday proven slot carried a history post on all 4 rolled-out stores (Tue 11/24 13:31); Friday 11/27
was left empty on purpose, so no game posts. Lexington ran its own debate Wed 11/25 — **1,552 reach, 9 comments**, the top
community post of the week — and its hiring post (Tue 11/24) reached 1,205.

**Measurement correction:** the 15-minute matcher tagged Lexington's 11/25 14:41 deal photo (59 reach) as "debate" because it
posted 10 minutes after the real debate. Removed by hand below; the raw file still shows it.

### Per store — week 5 (Publer post insights, store FB pages, posts 11/23–11/29; Sun 11/29 still accruing; % uses 11/23 followers)
| Store | Posts | Median reach | % followers | Community posts | Community median | Community % | Baseline % | Eng. | Comments | Shares |
|---|---|---|---|---|---|---|---|---|---|---|
| Culpeper | 11 | 40 | 4.5% | 5 | 89 | 10.1% | 17% | 24 | 0 | 5 |
| Waynesboro | 10 | 38 | 3.1% | 5 | 84 | 6.8% | 12% | 19 | 0 | 2 |
| Harrisonburg | 6 | 45 | 5.9% | 5 | 48 | 6.3% | 11% | 2 | 0 | 0 |
| Lexington | 8 | 210.5 | 13.0% | 6* | 210.5 | 13.0% | 28% | 29 | 10 | 3 |
| Roanoke | 9 | 4 | 9.8% | 5 | 5 | 12.2% | ~30% | 2 | 0 | 0 |
*includes the mis-tagged deal photo; without it Lexington community median is 218 (13.5%).
Whole-page medians are pulled down by 13 Black Friday / Thanksgiving / event posts (median reach 14).

### Per store — campaign to date (10/26–11/29)
| Store | Posts | Median reach | % followers | Community posts | Community median | Community % | Last run | Baseline % |
|---|---|---|---|---|---|---|---|---|
| Culpeper | 36 | 67.5 | 7.6% | 22 | 92.5 | 10.5% | 10.2% | 17% |
| Waynesboro | 37 | 84 | 6.8% | 22 | 105.5 | 8.5% | 8.9% | 12% |
| Harrisonburg | 31 | 53 | 7.0% | 23 | 55 | 7.2% | 6.8% | 11% |
| Lexington | 30 | 219 | 13.5% | 22 | 240 | 14.8% | 16.7% | 28% |
| Roanoke | 37 | 7 | 17.1% | 23 | 6 | 14.6% | 12.5% | ~30% |
All five still below the 90-day mark. Culpeper, Harrisonburg and Roanoke ticked up; Waynesboro and Lexington slipped.

### Per format (pooled across stores)
| Format | Week 5 posts / median | To date posts / median | Note |
|---|---|---|---|
| Debate | 1 / 1,552 (LEX) | 7 / 116 | pooled +41% vs other community (82.5). To date vs each store's other community: LEX 342 vs 222 (+54%), CUL 116 vs 92.5 (+25%), HAR 68 vs 53 (+28%), WAY 80 vs 111 (−28%), ROA 5 vs 6 (−17%) |
| History (Tue 11/24) | 4 / 53.5 | 4 / 53.5 | first ones. vs that week's other community: CUL 126 vs 69 (+83%), HAR 49 vs 45 (+9%), ROA 5 vs 5, WAY 58 vs 97 (−40%). Under 6 posts — no tuning |
| HS game week | 0 (Thanksgiving Friday empty) | 16 / 69.5 | unchanged |
| Other community | 20 / 52 | 84 / 82.5 | |
| Hiring | 1 / 1,205 (LEX) | 8 / 103 | |
| Deal video | 4 / 13.5 | 22 / 27.5 | still under the ~43 deal-photo baseline |
| Other (Black Friday promos, Thanksgiving greeting, events) | 13 / 14 | 29 / 20 | Black Friday promos 0–40 reach |
| Staff video | 0 | 0 | |

**Repetition in the drift engine (not the topic bank) got worse, and it costs reach:** Culpeper's 1904 Depot posted 3 more times
(11/26 89 → 11/27 49 → 11/29 46; 5 times in two weeks); Waynesboro's Wayne Theatre centennial 3 times (bank history 11/24 58,
drift 11/27 110, 11/29 29); Roanoke's Mill Mountain Star twice more (11/25, 11/27) after the bank deferred its own; Harrisonburg's
Chesapeake Western and Winter Wonderfest twice each; Lexington's Pumpkinseeds wall twice (11/27, 11/29). The drift/community
writer is hardened infra outside this task — second week flagged for its owner. Bank topics chosen today avoid all of these.

### Followers (Facebook page headers, 11/30)
| Store | 10/24 launch | 11/23 | 11/30 | Week | Since launch |
|---|---|---|---|---|---|
| Culpeper | 881 | 884 | 885 | +1 | +4 |
| Waynesboro | 1.2K | 1.2K | 1.2K | — | — (rounded on page) |
| Harrisonburg | 760 | 761 | 761 | 0 | +1 |
| Lexington | 1.6K | 1.6K | 1.6K | — | — (rounded on page) |
| Roanoke | 38 | 41 | 41 | 0 | +3 |
Page URLs that work in Chrome: Culpeper profile.php?id=100478091680300, Waynesboro ?id=303444680270846, Harrisonburg
/474248069342834, Lexington /379605279045904, Roanoke ?id=61553773147464 (the Publer page IDs for CUL/WAY/ROA show "content
isn't available").

### Outbound engagement (engagement_outbound/ledger.jsonl, 11/23–11/29)
Posted 11/28–11/29 only: Lexington 3 replies (11/28), Harrisonburg 1 share, Culpeper 1 comment + 1 share, Waynesboro 1 comment +
1 share, Roanoke 1 comment + 1 follow. Follower change still ±1 per page.

### Tuning
- **Debate — Lexington:** beat its other community posts by >30% two runs running (+52% wk 4, +637% wk 5; +54% to date) →
  qualifies for priority. Lexington has no entries in `community_topics.json` by design (its page earns these organically), so
  there is no rotation to change here; logged as a finding only.
- **Debate — other stores:** no debate posted this week (history week), so still at run 1 of 2. Culpeper/Harrisonburg to date
  +25%/+28% (under the line); Waynesboro −28%, Roanoke −17% (not >30% below). No change.
- **History:** 4 posts pooled (<6) — no tuning. **HS game:** no new posts; Waynesboro priority stays. No rotation lowered.

### Topic bank (self-heal)
- Trigger: every rolled-out store had only 2 weeks of unused debate/history topics (CUL, WAY, HAR, ROA). Games: all ≥2 future
  dated (CUL 4, WAY 6, HAR 5, ROA 5) — no game adds needed.
- **Added 5 verified topics** (verified today, sources in each entry):
  - `cul-his-minutemen-1775` — Culpeper Minutemen organized 1775 in Clayton's old field (Culpeper/Orange/Fauquier), "Virginia's
    first", first fight at Great Bridge Dec 1775, "Liberty or Death". prefer_week 12/7 (Great Bridge anniversary 12/9). Sources:
    HMDB marker 12710 + Wikipedia. Excludes the disputed organizing day and "Don't Tread on Me".
  - `way-his-teesville-wayne` — Teesville renamed for Gen. Anthony Wayne after Fallen Timbers (1794); state recognition
    1/8/1801; Basic City merger 1923; city 1948. Britannica + Wikipedia (no single founding year — they disagree).
  - `har-his-lucy-simms` — Lucy F. Simms School built 1938–39 with a PWA grant; Lucy Simms born enslaved 1855 on that land;
    closed 1966; NRHP 2004; Continuing Education Center since 2005. Virginia DHR + Living New Deal + Wikipedia.
  - `har-deb-massanutten-winter` — skis, snowboard or tube (23 runs, 7 lifts, 2,922 ft; 14-lane 900-ft tubing hill). massresort.com.
  - `roa-his-city-market-1882` — City Market began 1882 with 25 licensed hucksters; oldest continuously operating open-air market
    in Virginia (Downtown Roanoke Inc.); building 1922 (first 1886, lost to fire); NRHP 1983.
  - Considered and not added (not confirmable on a primary page): Texas Tavern debate (official site unreachable), Lake
    Culpeper vs Mountain Run Lake (county page down), Waynesboro parks debate (city site pages not found).
- **Test build** (copy of package + plans + ledger in VM scratch, real planner, seed 1, 11/23 deals file, weeks 11/30 → 12/14):
  **0 collisions** (validate plan_level clean, no account+minute duplicates), no "resting" notes. Tuesday proven slot filled every
  week at all 4 stores: 12/1 debates (Blue Devils/Cyclones, Basic, **Massanutten**, Triple Crown) + Fri 12/4 games CUL/WAY/ROA;
  12/8 history (**Minutemen**, Rockfish Gap 1818, JMU 1909, the 611) + Fri 12/11 games CUL/WAY; 12/15 (Washington surveyor,
  **Teesville**, Reddish Knob, **City Market**) + Fri 12/18 games WAY/HAR/ROA. Harrisonburg still has no game 12/4 or 12/11
  (not required). Copy deleted. Today's real 14:30 build reads the updated bank.

### Changes made
- `community_topics.json` (+5 topics, change note 2026-11-30, updated 2026-11-30), `state/store_followers.json` (as_of 11/30:
  CUL 885, HAR 761, ROA 41), `follower_growth_by_store.csv` (+11/30 row).
- Backups: `Valley Pawn OS/fleet/_backups/{community_topics.json,store_followers.json,follower_growth_by_store.csv,
  CAMPAIGN_SCORECARD.md,CHANGELOG.md}.bak-pre-scorecard-20261130`.
- Measurement output: `state/scorecard/measure_2026-11-30_{week5,campaign}.json`.
- Report to Joshua: not a report week (next: Mon 12/7, first Monday of December). No Slack sent.

---

## 2026-11-23 (run 5 — week 4, 11/16–11/22; campaign to date 10/26–11/22)

**The Tuesday proven slot works.** First week with the fix: the debate post went out on all 4 rolled-out stores Tue 11/17
13:30 (Lexington ran its own debate Fri 11/20). Debate now has 6 posts pooled — first real signal, and it is strong.

**Biggest single post of the campaign:** Lexington, Tue 11/17 13:32, the shop at Main & Washington — **3,322 reach,
10 comments** (2x the page's followers). The 10 comments show no page reply yet; the outbound PREP log lists them as reply
candidates waiting for a POST-mode chat.

### Per store — week 4 (Publer post insights, store FB pages, posts 11/16–11/22; Sun 11/22 still accruing; % uses 11/16 followers)
| Store | Posts | Median reach | % followers | Community posts | Community median | Community % | Baseline % | Eng. | Comments | Shares |
|---|---|---|---|---|---|---|---|---|---|---|
| Culpeper | 8 | 50.5 | 5.7% | 5 | 69 | 7.8% | 17% | 19 | 1 | 1 |
| Waynesboro | 8 | 70 | 5.6% | 5 | 73 | 5.9% | 12% | 5 | 0 | 0 |
| Harrisonburg | 7 | 53 | 7.0% | 6 | 44.5 | 5.9% | 11% | 7 | 0 | 0 |
| Lexington | 6 | 196.5 | 12.1% | 5 | 212 | 13.1% | 28% | 26 | 11 | 0 |
| Roanoke | 8 | 5 | 12.5% | 5 | 5 | 12.5% | ~30% | 0 | 0 | 0 |

### Per store — campaign to date (10/26–11/22)
| Store | Posts | Median reach | % followers | Community posts | Community median | Community % | Baseline % |
|---|---|---|---|---|---|---|---|
| Culpeper | 25 | 69 | 7.8% | 17 | 90 | 10.2% | 17% |
| Waynesboro | 27 | 95 | 7.7% | 17 | 110 | 8.9% | 12% |
| Harrisonburg | 25 | 50 | 6.6% | 18 | 52 | 6.8% | 11% |
| Lexington | 22 | 213 | 13.1% | 16 | 270 | 16.7% | 28% |
| Roanoke | 28 | 7 | 17.5% | 18 | 5 | 12.5% | ~30% |
All five still below the 90-day mark. Note: the baseline is a 90-day median that includes Lexington's and others' best stretch;
the to-date medians have been flat-to-slightly-down each week (Waynesboro 10.4% → 8.9% this run).

### Per format (pooled across stores)
| Format | Week 4 posts / median | To date posts / median | Note |
|---|---|---|---|
| Debate (Tue 13:30) | 5 / 75 | 6 / 92 | vs store's other community this week: CUL 109 vs 61.5 (+77%), HAR 62 vs 36 (+72%), LEX 298 vs 196.5 (+52%), WAY 75 vs 70 (+7%), ROA 4 vs 5 (−20%) |
| History | 0 | 0 | first one Tue 11/24 |
| HS game week (Fri 13:05) | 4 / 60 | 16 / 63 | to date vs other community: CUL 77 vs 103 (−25%), WAY 161 vs 110 (+46%, priority already), HAR 51.5 vs 53 (−3%), ROA 6 vs 5 |
| Other community | 17 / 57 | 64 / 79 | |
| Hiring | 3 / 68 | 7 / 89 | WAY 188, HAR 68, ROA 10 |
| Deal video | 4 / 16 | 18 / 25.5 | still under the ~43 deal-photo baseline |
| Other (holiday promo, library events, misc) | 4 / 26.5 | 16 / 27 | |
| Staff video | 0 | 0 | |

**Repetition seen in the drift engine (not the topic bank):** Roanoke posted the Mill Mountain Star's 77th birthday three times
(11/18, 11/19, 11/22); Waynesboro the Wayne Theatre's 1926 opening twice (11/18, 11/19); Culpeper the 1904 Depot twice
(11/19, 11/22). The drift/community writer is hardened infra outside this task's scope — noted for its owner. Handled the
part in scope: the bank's Star history topic (set for Tue 11/24) would have been a 4th, so it was deferred (below).

### Followers (Facebook page headers, 11/23)
| Store | 10/24 launch | 11/16 | 11/23 | Week | Since launch |
|---|---|---|---|---|---|
| Culpeper | 881 | 885 | 884 | −1 | +3 |
| Waynesboro | 1.2K | 1.2K | 1.2K | — | — (rounded on page) |
| Harrisonburg | 760 | 760 | 761 | +1 | +1 |
| Lexington | 1.6K | 1.6K | 1.6K | — | — (rounded on page) |
| Roanoke | 38 | 40 | 41 | +1 | +3 |

### Outbound engagement (engagement_outbound/ledger.jsonl + DAILY_LOG.md, 11/16–11/22)
One POST-mode chat (11/19 morning): Culpeper 1 share + 3 follows; Waynesboro 1 share + 2 replies (both open comments on the
11/13 playoff post answered) + 3 follows; Harrisonburg 1 comment + 5 follows; Lexington 1 comment + 5 follows; Roanoke 1 share
+ 5 follows. Nothing posted 11/20–11/22 (PREP picks lapsed). Ramp holds level 1. Follower change stays ±1 per page — no link
visible yet.

### Tuning
- **Debate:** ≥6 posts pooled for the first time; beat other community posts by >30% at Culpeper, Harrisonburg, Lexington.
  Run 1 of 2 — no rotation change until it repeats next run (same 2-run standard used for the 11/16 Waynesboro game priority).
- **HS game week:** no store >30% below for 2 runs (Culpeper −19% → −25% to date, under the line). Waynesboro priority stays.
- No rotation lowered.

### Topic bank (self-heal)
- **Roanoke Star deferred**, not deleted: `roa-his-star-1949` prefer_week → 2027-11-22 (78th anniversary next year; fact-check
  must restate the number). `roa-his-hotel-roanoke` takes Roanoke's Tue 11/24 history slot.
- That left Roanoke's 12/8 proven slot resting → **added `roa-his-611-east-end-shops`** (N&W Class J 611 built at Roanoke's East
  End Shops, May 1950; retired 1959; on display 1962; early-1980s restoration; off excursions 1994; back in service 2015; only
  surviving Class J; state steam locomotive; home VMT, 303 Norfolk Ave SW). Verified today on vmt.org/attractions/611 +
  Virginia DHR PIF 128-6479 + ASME landmark #94. Sources differ on 1981 vs 1982 → topic says "early 1980s"; no top speed stated.
- Future dated games: CUL 4, WAY 6, HAR 5, ROA 5 (all ≥2). Harrisonburg has no game 12/4 or 12/11 (not required; its game
  format is neutral at −3%). 11/27 Thanksgiving Friday left empty on purpose.
- **Test build** (copy of package + plans + ledger in VM scratch, real planner, seed 1, 11/16 deals file, weeks 11/23 → 12/21):
  **0 collisions** every week, community times 13:05–15:00, no store resting any week after the 611 add (before it: Roanoke
  rested 12/7). Roanoke: 11/24 Hotel Roanoke, 12/1 Triple Crown debate + 12/4 game, 12/8 the 611, 12/15 Big Lick + 12/18 game,
  12/22 city-names debate. Copy deleted. Today's real 14:30 build reads the updated bank.

### Changes made
- `community_topics.json` (Star deferred, Hotel Roanoke prefer_week 11/23, +1 Roanoke history topic, change note; updated
  2026-11-23), `state/store_followers.json` (as_of 11/23: CUL 884, HAR 761, ROA 41), `follower_growth_by_store.csv` (+11/23 row).
- Backups: `Valley Pawn OS/fleet/_backups/{community_topics.json,store_followers.json,follower_growth_by_store.csv,
  CAMPAIGN_SCORECARD.md,CHANGELOG.md}.bak-pre-scorecard-20261123`.
- Measurement output: `state/scorecard/measure_2026-11-23_{week4,campaign}.json`.
- Report to Joshua: due today — one plain Slack DM (D03BHQH5VGT).

---

## 2026-11-16 (run 4 — week 3, 11/9–11/15; campaign to date 10/26–11/15)

**Monday proven-slot fix is in.** Joshua OK'd it; another session moved the slot to **Tuesday 13:30** this morning
(`vp_social/plan.py` COMMUNITY_DAYS, 11/16; HUMAN_QUEUE 11/2 row DONE). Week 3 still had 0 debate/history posts outside
Lexington (the 11/9 Monday slot was skipped like before). Test build below: Tue 11/17 debates land on all 4 stores. The
Roanoke Star history post now lands **Tue 11/24** (day after the 11/23 anniversary) — topic note added: say "Monday night
marked 77 years", never "tonight".

**Correction to run 3.** Run 3 said Culpeper's Caroline game was Thu 11/5. MaxPreps (Culpeper schedule, updated 11/16) today
lists it as **11/6 7:00 PM @ Caroline, W 26-12**, so the 11/4 and 11/6 posts look right. The two readings disagree; no action.

### Per store — week 3 (Publer post insights, store FB pages, posts 11/9–11/15; Sun 11/15 still accruing)
| Store | Posts | Median reach | % followers | Community posts | Community median | Community % | Baseline % | Eng. | Comments | Shares |
|---|---|---|---|---|---|---|---|---|---|---|
| Culpeper | 5 | 58 | 6.6% | 4 | 59 | 6.7% | 17% | 5 | 0 | 0 |
| Waynesboro | 5 | 118 | 9.5% | 3 | 138 | 11.1% | 12% | 12 | 2 | 1 |
| Harrisonburg | 6 | 33 | 4.3% | 4 | 41 | 5.4% | 11% | 6 | 0 | 0 |
| Lexington | 6 | 122.5 | 7.6% | 3 | 146 | 9.0% | 28% | 18 | 1 | 4 |
| Roanoke | 6 | 5.5 | 13.8% | 4 | 5.5 | 13.8% | ~30% | 0 | 0 | 0 |

### Per store — campaign to date (10/26–11/15)
| Store | Posts | Median reach | % followers | Community posts | Community median | Community % | Baseline % |
|---|---|---|---|---|---|---|---|
| Culpeper | 17 | 71 | 8.0% | 12 | 94.5 | 10.7% | 17% |
| Waynesboro | 18 | 108 | 8.7% | 11 | 129 | 10.4% | 12% |
| Harrisonburg | 18 | 44 | 5.8% | 12 | 45.5 | 6.0% | 11% |
| Lexington | 16 | 221.5 | 13.7% | 11 | 271 | 16.7% | 28% |
| Roanoke | 20 | 6.5 | 16.2% | 13 | 6 | 15.0% | ~30% |
All five still below the 90-day mark; Waynesboro is closest (10.4% vs 12%). Best posts this week: **Lexington hiring post
1,202 reach** (4 shares, 1 comment — the page's biggest post of the campaign), **Waynesboro playoff-neighbors game post 687**
(2 comments, 1 share — the 2 comments have no page reply yet; outbound POST mode should answer them), Lexington Main Street
cold-morning post 287.

### Per format (pooled across stores)
| Format | Week 3 posts / median | To date posts / median | Note |
|---|---|---|---|
| HS game week (Fri 13:05) | 4 / 53 | 12 / 53 | vs store's other community, to date: CUL 83 vs 102 (−19%), WAY 222 vs 123.5 (+80%), HAR 46 vs 45 (+2%), ROA 6 vs 5.5 (+9%) |
| Debate | 0 | 1 / 328 | Lexington only (Monday slot; moves to Tuesday this week) |
| History | 0 | 0 | same |
| Other community | 14 / 51 | 46 / 83 | |
| Hiring | 1 / 1,202 | 4 / 96.5 | LEX 1,202, WAY 107, HAR 86, ROA 7 |
| Deal video | 4 / 14.5 | 14 / 24 | still under the ~43 deal-photo baseline (now 10:40) |
| Other (MobilePawn app post, misc) | 5 / 15 | 12 / 19.5 | |
| Staff video | 0 | 0 | |

### Followers (Facebook page headers, 11/16)
| Store | 10/24 launch | 11/9 | 11/16 | Week | Since launch |
|---|---|---|---|---|---|
| Culpeper | 881 | 885 | 885 | 0 | +4 |
| Waynesboro | 1.2K | 1.2K | 1.2K | — | — (rounded on page) |
| Harrisonburg | 760 | 761 | 760 | −1 | 0 |
| Lexington | 1.6K | 1.6K | 1.6K | — | — (rounded on page) |
| Roanoke | 38 | 40 | 40 | 0 | +2 |

### Outbound engagement (engagement_outbound/ledger.jsonl + DAILY_LOG.md, 11/9–11/15)
0 comments, 0 shares, 0 replies, 0 follows on every page — ledger still 60 rows (last action 11/2 evening). Daily runs are in
PREP mode and queue picks (QUEUE.json 30 items, 22 follows pending) that lapse before a "post the community queue" chat
happens. Ramp holds level 1. No link to followers possible yet (nothing went out). Not a scorecard-side fix (RUNBOOK/mode
decision already made 11/1); noted for the next report.

### Tuning
- **HS game week → PRIORITY for Waynesboro.** 12 posts pooled (≥6). Waynesboro beat its other community posts by >30% two runs
  running (+182% week 2, +437% week 3; to date +80%). Applied as: every non-holiday Friday gets a verified local game —
  added 12/4, 12/11, 12/18 (Waynesboro had nothing until 1/8). Recorded in `community_topics.json` `_priority_note_2026-11-16`.
- No store is >30% below on 2 consecutive runs (CUL −20%/−19% to date, under the line). No rotation lowered.
- Debate/history: still no signal outside Lexington.

### Topic bank (self-heal)
- **Region-semifinal games, Fri 11/20 (all 7:00 PM, verified today on MaxPreps team schedules + SI bracket):** Culpeper —
  Blue Devils HOST Skyline (beat Brentsville District 22-20); Waynesboro — Stuarts Draft HOSTS Buckingham County, Fort
  Defiance AT Strasburg (Riverheads–Altavista and Buffalo Gap–Sussex Central also on, day/time not posted → named without
  time); Harrisonburg — Broadway HOSTS Liberty Christian, Turner Ashby AT Fluvanna County; Roanoke — Patrick Henry AT
  Midlothian (beat Douglas Freeman 16-14), Cave Spring AT William Byrd.
- **Waynesboro basketball Fridays:** 12/4 Stuarts Draft HOSTS Luray 7:30; 12/11 Wilson Memorial HOSTS Rockbridge County and
  Stuarts Draft AT Riverheads 7:30; 12/18 Little Giants boys HOST Stuarts Draft, girls AT Stuarts Draft, 7:30 (MaxPreps 2026-27).
- Future dated games now: CUL 5, WAY 7, HAR 6, ROA 6 (all ≥2). Debate/history: test build shows a topic every week
  11/16 → 12/7 (≥3 weeks), no resting week. 11/27 (Thanksgiving Friday) left empty on purpose.
- **Test build** (copy of package + plans + ledger on the VM, real planner, seed 1, weeks 11/16, 11/23, 11/30, 12/7; plus 11/16
  with the 11/9 deals file): **0 collisions** every week, community times 13:05–15:00, all 4 new 11/20 games land Fri 13:05,
  Waynesboro 12/4 and 12/11 land, proven slot on Tuesday 13:30. Copy deleted. Today's real 14:30 build reads the updated bank.

### Changes made
- `community_topics.json` (+4 playoff games 11/20, +3 Waynesboro basketball Fridays, Roanoke Star wording note, priority note;
  updated 2026-11-16), `state/store_followers.json` (as_of 11/16, HAR 760), `follower_growth_by_store.csv` (+11/16 row).
- Backups: `Valley Pawn OS/fleet/_backups/{community_topics.json,store_followers.json,follower_growth_by_store.csv,
  CAMPAIGN_SCORECARD.md,CHANGELOG.md}.bak-pre-scorecard-20261116`.
- Measurement output: `state/scorecard/measure_2026-11-16_{week3,campaign}.json`.
- Report to Joshua: not due (next 11/23). No Slack messages sent.

---

## 2026-11-09 (run 3 — week 2, 11/2–11/8; campaign to date 10/26–11/8)

**Still open — the Monday proven-format post has not gone out (3rd week).** 11/2's Monday 13:30 debate slot was skipped again on all
4 rolled-out stores (Culpeper "Town or County?" marked used, 0 posts tagged debate/history outside Lexington). Today's 13:30 history
slot (test build: Mount Pony / Fishburne / Turkey Capital / Grandin 2002) will be skipped the same way — the plan builds at 14:30.
Fix still waits on Joshua's OK (HUMAN_QUEUE 2026-11-02 row: move it to Tuesday 13:30). Not changed here (plan.py is outside scope).

**Accuracy miss found.** Culpeper's 11/4 and 11/6 Facebook posts said the Blue Devils played at Caroline "Friday night, Nov. 6";
MaxPreps (updated 11/7) shows the game was Thursday 11/5, 7:30 PM (W 26-12). The fact-check log had it as "not re-confirmed
(source unreachable)". The new playoff entries carry the same-morning re-confirm instruction; noted here for the fact-check owner.

### Per store — week 2 (Publer post insights, store FB pages, posts 11/2–11/8; Sun 11/8 still accruing)
| Store | Posts | Median reach | % followers | Community posts | Community median | Community % | Baseline % | Eng. | Comments | Shares |
|---|---|---|---|---|---|---|---|---|---|---|
| Culpeper | 6 | 73.5 | 8.3% | 4 | 89.5 | 10.1% | 17% | 13 | 1 | 0 |
| Waynesboro | 7 | 96 | 7.7% | 4 | 88 | 7.1% | 12% | 8 | 1 | 0 |
| Harrisonburg | 6 | 36 | 4.7% | 4 | 36 | 4.7% | 11% | 7 | 0 | 0 |
| Lexington | 5 | 163 | 10.1% | 4 | 173 | 10.7% | 28% | 13 | 3 | 0 |
| Roanoke | 7 | 4 | 10.3% | 4 | 3 | 7.7% | ~30% | 0 | 0 | 0 |

### Per store — campaign to date (10/26–11/8)
| Store | Posts | Median reach | % followers | Community posts | Community median | Community % | Baseline % |
|---|---|---|---|---|---|---|---|
| Culpeper | 12 | 82 | 9.3% | 8 | 98 | 11.1% | 17% |
| Waynesboro | 13 | 96 | 7.7% | 8 | 114.5 | 9.2% | 12% |
| Harrisonburg | 12 | 37.5 | 4.9% | 8 | 39 | 5.1% | 11% |
| Lexington | 10 | 210.5 | 13.0% | 8 | 249.5 | 15.4% | 28% |
| Roanoke | 14 | 6.5 | 16.7% | 9 | 5 | 12.8% | ~30% |
All five remain below the 90-day mark. Best single posts this week: Lexington hat shop at Main & Washington (508 reach, 3 comments),
Waynesboro Friday game post (203), Wayne Theatre share (156).

### Per format (pooled across stores)
| Format | Week 2 posts / median | To date posts / median | Note |
|---|---|---|---|
| HS game week (Fri 13:05) | 4 / 57 | 8 / 61 | vs store's other community, to date: CUL 82 vs 102 (−20%), WAY 149 vs 114.5 (+30%), HAR 36 vs 46 (−22%), ROA 5 vs 5 |
| Debate | 0 | 1 / 321 | Lexington only (Monday slot skipped elsewhere) |
| History | 0 | 0 | Monday slot skipped |
| Other community | 16 / 68.5 | 32 / 84.5 | |
| Hiring | 3 / 79 | 3 / 79 | WAY 96, HAR 79, ROA 6 |
| Deal video | 5 / 16 | 10 / 18.5 | still well under the ~43 deal-photo baseline |
| Other (shares, misc) | 3 / 35 | 7 / 27 | |
| Staff video | 0 | 0 | |

### Followers (Facebook page headers, 11/9)
| Store | 10/24 launch | 11/2 | 11/9 | Week | Since launch |
|---|---|---|---|---|---|
| Culpeper | 881 | 883 | 885 | +2 | +4 |
| Waynesboro | 1.2K | 1.2K | 1.2K | — | — (rounded on page) |
| Harrisonburg | 760 | 759 | 761 | +2 | +1 |
| Lexington | 1.6K | 1.6K | 1.6K | — | — (rounded on page) |
| Roanoke | 38 | 39 | 40 | +1 | +2 |

### Outbound engagement (engagement_outbound/ledger.jsonl, 11/2–11/8)
All activity was the 11/2 POST-mode batch: comments 1 per page (CUL, WAY, HAR, LEX, ROA, Brand), shares CUL/WAY/ROA 1 each, follows
CUL 5 · WAY 3 · HAR 2 · LEX 1 · ROA 4. Nothing posted 11/3–11/8. QUEUE.json holds 25 pending (7 comments, 18 follows) waiting for a
"post the community queue" chat.

### Tuning
None. HS game week now has 8 posts pooled (≥6). Rule check: last run CUL −32% / WAY −30% / HAR −24% / ROA ≈; this week CUL −15%,
WAY +182%, HAR −14%, ROA 0% vs each store's other community posts — no store >30% below on 2 consecutive runs, none consistently
>30% above. Rotation unchanged. Debate/history: no signal (Monday slot).

### Topic bank (self-heal)
- Debate/history: test build 11/9 → 12/28 shows every store has a topic every week (no resting week) — runway ≥7 weeks. No adds.
- Dated games: no store was below 2 future games, but none had a game 11/13–11/27. **Brackets posted 11/7 → 4 playoff entries added
  for Fri 11/13 (all 7:00 PM, verified today):** Culpeper — No. 1 Blue Devils HOST No. 8 Brentsville, Region 3B quarterfinal
  (MaxPreps + Fredericksburg Free Press); Waynesboro — Little Giants' season over, so Augusta County neighbors: Wilson Memorial AT
  Broadway, Riverheads HOST Luray, Buffalo Gap HOST Cumberland, Stuarts Draft bye then home 11/20 (Cardinal News + MaxPreps);
  Harrisonburg — Blue Streaks' season over, so Rockingham County: Broadway HOST Wilson Memorial, Turner Ashby HOST Monticello,
  East Rockingham AT Fluvanna (time not stated); Roanoke — No. 3 Patrick Henry HOST No. 6 Douglas Freeman, Region 5C (MaxPreps +
  Cardinal News); William Fleming AT Midlothian (time not stated). Northside, Eastern View, Waynesboro, Harrisonburg: not mentioned.
  Next run: second-round games (11/20) once results are in.
- **Test build** (copy of package + plans + ledger in a scratch folder on the VM, real planner, weeks 11/9 → 12/28, seed 1):
  **0 collisions** every week, all times 13:05–15:00, the 11/13 playoff topics land in the Fri 13:05 slot for all 4 stores. Copy deleted.
  Today's real 14:30 build reads the updated bank, so this Friday's game posts will use the playoff entries.

### Changes made
- `community_topics.json` (+4 playoff games, updated 2026-11-09), `state/store_followers.json` (as_of 11/9),
  `follower_growth_by_store.csv` (+11/9 row).
- Backups: `Valley Pawn OS/fleet/_backups/{community_topics.json,store_followers.json,follower_growth_by_store.csv,
  CITY_COMMUNITY_KB.md,CAMPAIGN_SCORECARD.md,CHANGELOG.md}.bak-pre-scorecard-20261109`.
- Measurement output: `state/scorecard/measure_2026-11-09_{week2,campaign}.json`.
- Report to Joshua: due today — one plain Slack DM (D03BHQH5VGT).

---

## 2026-11-02 (run 2 — week 1, 10/26–11/1)

**Biggest finding — the Monday proven-format post has never gone out.** The weekly plan builds Mon 14:30 (`social-weekly`),
an hour AFTER the Monday 13:30 debate/history slot it schedules, so that slot is always skipped ("empty caption" in
`plan_<week>_results.json`) — every week since at least 10/5 (old 08:30 slot) and again 10/26 (all 5 stores). Result: 0
debate/history posts this week on the 4 rolled-out stores, and the 4 history topics assigned 10/26 (State Theatre, Basic
City vote, Crooked/Weedy, Big Lick rename) are marked used by the 45-day cooldown without ever posting. Today's (11/2)
debate topics and the Roanoke Star (held for Mon 11/23 13:30) will hit the same wall. Fix is in `vp_social/plan.py` /
the build time (hardened infra — outside this task's edit scope): either build the week before Monday 13:30 or move the
proven topic to a later weekday 13:30 slot. Flagged to Joshua (HUMAN_QUEUE + phone notification). Not changed here.

### Per store (Publer post insights, store FB pages, posts 10/26–11/1; Sat/Sun posts still accruing reach)
| Store | Posts | Median reach | % followers | Community posts | Community median | Community % | Baseline % | Eng. | Comments | Shares |
|---|---|---|---|---|---|---|---|---|---|---|
| Culpeper | 6 | 63.5 | 7.2% | 4 | 85 | 9.6% | 17% | 12 | 0 | 0 |
| Waynesboro | 6 | 93 | 7.5% | 4 | 111 | 9.0% | 12% | 9 | 0 | 0 |
| Harrisonburg | 6 | 32 | 4.2% | 4 | 37 | 4.9% | 11% | 5 | 0 | 0 |
| Lexington | 5 | 231 | 14.3% | 4 | 254.5 | 15.7% | 28% | 10 | 0 | 0 |
| Roanoke | 7 | 7 | 18.4% | 5 | 7 | 18.4% | ~30% | 1 | 0 | 0 |
vs week 0 (10/18–10/25) community %: Culpeper 10.3 → 9.6, Waynesboro 7.6 → 9.0, Harrisonburg 8.6 → 4.9, Lexington 39.9 → 15.7,
Roanoke 14.5 → 18.4. All five below the 90-day mark; Lexington's drop is its first week without a big-reach post.

### Per format (pooled across stores)
| Format | Posts | Median reach | Note |
|---|---|---|---|
| HS game week (Fri 13:05) | 4 | 50 | CUL 69 / WAY 84 / HAR 31 / ROA 7 — each below that store's other community posts (−32% / −30% / −24% / ≈) |
| Debate (Lexington, Thu) | 1 | 312 | Lexington's best post of the week |
| History | 0 | — | Monday slot skipped (above) |
| Other community | 16 | 79.5 | |
| Deal video | 5 | 13 | below the ~43 deal-photo baseline |
| Other (Sat Halloween photos) | 4 | 17.5 | |
| Hiring / staff video | 0 | — | |

### Followers (Facebook page headers, 11/2)
| Store | 10/26 | 11/2 | Change |
|---|---|---|---|
| Culpeper | 882 | 883 | +1 |
| Waynesboro | 1.2K | 1.2K | — (rounded on page) |
| Harrisonburg | 760 | 759 | −1 |
| Lexington | 1.6K | 1.6K | — (rounded on page) |
| Roanoke | 38 | 39 | +1 |

### Outbound engagement (engagement_outbound/ledger.jsonl, 10/31–11/2)
| Page | Comments | Shares | Follows | Watchlist active / unresolved |
|---|---|---|---|---|
| Culpeper | 1 | 2 | 6 | 14 / 1 |
| Waynesboro | 2 | 1 | 6 | 5 / 9 |
| Harrisonburg | 2 | 1 | 6 | 6 / 8 |
| Lexington | 2 | 0 | 2 | 5 / 7 |
| Roanoke | 2 | 1 | 8 | 8 / 10 |
| Brand | 2 | 0 | 4 | 4 / 0 |
11/1 unattended run could not post (permission check); Joshua chose prep mode + post-on-request (HUMAN_QUEUE row closed
11/1); shares now autopost via the new `community-share-autopost` agent (CHANGELOG 11/2). Too early to tie to followers.

### Tuning
None. HS game week has 4 posts (<6). Watch: it ran below the store's other community posts this week on 3 of 4 stores —
if it is still >30% below at ≥6 posts next run, lower its rotation. Debate/history: no signal (0–1 posts).

### Measurement fix
`campaign_scorecard_measure.py` read the format from a top-level key that plan files don't have (it lives in
`contract.format`), so run 1's tagger would have filed every campaign post as "other community". Fixed (also reads
`contract.topic.id`); backup `fleet/_backups/campaign_scorecard_measure.py.bak-pre-scorecard-20261102`. Output
`state/scorecard/measure_2026-11-02_campaign.json`.

### Topic bank (self-heal)
- Dated games were at 1 future per store (11/6 only) → **17 winter basketball Fridays added**: Culpeper 12/4, 12/11 (at
  Eastern View, girls 5:30/boys 7:00), 1/8, 1/15 (school's 2026-27 team pages); Waynesboro 1/8, 1/15, 1/29; Harrisonburg
  12/18, 1/8, 1/15, 1/22, 1/29; Roanoke 12/4 (Northside girls), 12/18, 1/8, 1/22, 1/29 (Patrick Henry girls) — MaxPreps
  2026-27 pages, read in Chrome; each says re-verify the morning before posting. Gap: no verified Friday game 11/13–11/27
  anywhere and Waynesboro none until 1/8 — football playoff pairings post ~11/8; next run adds any playoff games.
  Not published yet: Waynesboro/Northside/Patrick Henry boys on school sites, Eastern View site down.
- Debate/history: test build showed all 4 stores "resting" the week of 12/7 → **4 history topics added** (verified today):
  Culpeper — Washington commissioned Culpeper County surveyor at 17, 1749 (mountvernon.org); Waynesboro — 1818 Rockfish
  Gap meeting that chose UVA's site (UVA Today); Harrisonburg — JMU began 1909 with 110 women (jmu.edu timeline);
  Roanoke — Hotel Roanoke 1882 / 1899 / 1938 / reopened 1995 (Virginia DHR). Also appended to `CITY_COMMUNITY_KB.md`.
- **Test build** (copy of ledger + plans in a scratch folder, real planner, weeks 11/2 → 12/21): **0 collisions**, no
  resting week, new topics land (12/4, 12/7, 12/11, 12/18 games and histories). Copy deleted.

### Changes made
- `community_topics.json` (+17 games, +4 history), `CITY_COMMUNITY_KB.md` (+dated section), `state/store_followers.json`
  (as_of 11/2), `follower_growth_by_store.csv` (+11/2 row), `campaign_scorecard_measure.py` (tag fix).
- Backups: `Valley Pawn OS/fleet/_backups/{store_followers.json,follower_growth_by_store.csv,community_topics.json,
  CITY_COMMUNITY_KB.md,CAMPAIGN_SCORECARD.md,CHANGELOG.md,campaign_scorecard_measure.py}.bak-pre-scorecard-20261102`.
- Report to Joshua: not due (first report 11/9). No Slack messages sent.

---

## 2026-10-26 (run 1 — launch morning, week 0)

**Campaign posts measured: 0.** The run fires at 8:35 AM; the new plan builds at 14:30 today and the first
campaign posts land this week (Mon 13:30 debate/history, Thu 13:30 5th community post, Fri 13:05 verified game).
Publer check 10/26 → 10/27 returned 0 posts on all 5 store pages (expected). First real read: Mon 11/2.

### Week-0 reference (10/18–10/25, the last week before launch — old formats)
| Store | Posts | Median reach | % followers | Community posts | Community median | Community % | Eng. | Comments | Shares |
|---|---|---|---|---|---|---|---|---|---|
| Culpeper | 7 | 67 | 7.6% | 4 | 90.5 | 10.3% | 21 | 0 | 3 |
| Waynesboro | 5 | 96 | 7.7% | 4 | 94.5 | 7.6% | 6 | 0 | 1 |
| Harrisonburg | 7 | 34 | 4.5% | 4 | 65.5 | 8.6% | 6 | 1 | 1 |
| Lexington | 5 | 625 | 38.6% | 4 | 647 | 39.9% | 14 | 6 | 1 |
| Roanoke | 7 | 5 | 13.2% | 4 | 5.5 | 14.5% | 2 | 0 | 0 |

Per format (pooled, week 0): other community 20 posts / median 92 · hiring 3 / 82 · deal photo 3 / 23 ·
deal video 3 / 10 · other 2 / 40. New formats (debate / history / HS game): 0 posts yet.

Note: the 10/19 08:30 community slots (incl. Waynesboro and Roanoke "Settle it for us") do not appear in Publer
insights for 10/18–10/25 — outside this campaign's window; not acted on.

### Followers (Facebook page headers, 10/26)
| Store | 10/24 | 10/26 | Change |
|---|---|---|---|
| Culpeper | 881 | 882 | +1 |
| Waynesboro | ~1,240 (1.2K) | 1.2K | — |
| Harrisonburg | 760 | 760 | 0 |
| Lexington | ~1,620 (1.6K) | 1.6K | — |
| Roanoke | 38 | 38 | 0 |
Waynesboro/Lexington show only rounded counts on the page header; estimates kept until the rounding moves.

### Tuning
None — no format has 6 posts of signal yet.

### Topic bank check
- Debate/history: 6 unused per store (3+3), one used per week → ~6 weeks of runway (bank rests week of 12/7,
  as the 10/24 test build showed). Roanoke Star held for 11/23. Threshold (<3 weeks) not hit — nothing added.
- Dated games: 2 future per store (10/30, 11/6) — at threshold, not below. **Next run (11/2) will see 1 per store
  and must add games:** VHSL playoff brackets post after the 11/6 regular-season finale (first round ~11/13), then
  winter sports (basketball) schedules from each school's own athletics page.
- No changes to `community_topics.json`; plan.py test build not needed (no additions).

### Changes made
- `state/store_followers.json` refreshed (as_of 2026-10-26); NEW `follower_growth_by_store.csv` (10/24 baseline + 10/26).
- NEW read-only `campaign_scorecard_measure.py`; outputs `state/scorecard/measure_2026-10-26_{campaign,week0}.json`.
- Backups: `Valley Pawn OS/fleet/_backups/{store_followers.json,community_topics.json,CHANGELOG.md}.bak-pre-scorecard-20261026`.
- Report to Joshua: not due (first report 11/9). No messages sent.
