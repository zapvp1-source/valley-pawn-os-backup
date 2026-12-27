"""
Weekly planner. Produces ONE plan JSON for the week with every slot the engine will
publish, de-conflicted against the ledger, with a creative contract per slot for the
model to fill captions into. Nothing here talks to Publer directly (ledger only).

"Fill to target": for every account the planner first counts what is already scheduled
in the ledger for that week (legacy lanes still running, hand posts, anything) and only
adds slots up to the per-account cadence target. That is what makes the parallel-run
period safe and what stops three lanes stacking the same deal on one page.

Usage
  python3 -m vp_social plan --week 2026-09-07 --deals state/deals_2026-09-07.json
  -> state/plans/plan_2026-09-07.json  (captions null, contracts filled)
"""
from __future__ import annotations
import datetime as dt
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from creative_drift import DriftEngine, season_for  # noqa: E402
from . import config, ledger

# per-account weekly cadence targets (placements/week)
# 2026-10-21 (Joshua): "why stop on a platform, it can only improve, it doesn't cost anything" -- every channel stays on.
# X and Brand IG keep their full targets; the audit change that survives is the 1-3 PM timing below.
TARGETS = {"Brand": 7, "BrandIG": 10, "BrandTwitter": 3, "BrandTikTok": 3,
           **{s: 7 for s in config.STORES}, **{f"GBP_{s}": 7 for s in config.STORES}}
# 2026-11-21 (Joshua approved YouTube Shorts plan + Pinterest Business): every vertical video that goes to Brand IG /
# TikTok also goes to Shorts (5 deal reels + compilation + comedy ~= 7/wk; 14 leaves room for the 17-video backfill
# that runs 1/day from 11/22, which lands in the same weeks). Pinterest = 5 live jewelry/watch listings a week.
TARGETS.update({"BrandYouTube": 14, "BrandPinterest": 5})
PIN_TIMES = ["11:25", "11:25", "11:25", "11:25", "11:25"]   # Tue-Sat; no other lane uses :25 at 11
PIN_DAYS = [1, 2, 3, 4, 5]   # Tue-Sat: the plan is built Monday 14:30, so a Monday slot is always in the past

STORE_DAY = {"Culpeper": 1, "Waynesboro": 2, "Harrisonburg": 3, "Lexington": 4, "Roanoke": 5}  # Tue..Sat
# 2026-10-21 (audit): measured FB reach peaks 1-3 PM (203-262 avg) and Sundays; 4 PM and Saturday are the worst.
# Minutes are staggered so no two lanes ever share one account-minute (Publer silently drops the second post);
# hiring_autopost.py uses :50.
DEAL_PHOTO_TIMES = {"Culpeper": "13:00", "Waynesboro": "13:15", "Harrisonburg": "13:45",
                    "Lexington": "14:15", "Roanoke": "14:45"}
COMMUNITY_TIMES = ["13:30", "14:30", "13:05", "15:00"]
# 2026-11-04 timing check (TIMING_CHECK_2026-11-04.md): the 15:10 deal-video slot was the weakest posting hour in the
# 10/22-11/03 window (store-FB videos at 15:xx avg ~18 reach, index 0.23 vs page average); best video hour across the
# 7/22-11/03 data measured on all 5 pages is 10 AM. Moved to 10:40 (no other lane uses :40 at 10; never :50 = hiring).
DEAL_VIDEO_TIME = "10:40"
BRAND_PILLARS = [("how_it_works", "How pawn loans / buying / layaway actually work at Valley Pawn — plain, honest, one concrete detail"),
                 ("value_warranty", "A real value angle: 30-day warranty, price vs new, or a category we buy — one concrete number"),
                 ("story_team", "A people or heritage story — a real employee (name + tenure), a store, family-owned since 2014")]

CHANNEL_RULES = {
    "fb": "Facebook Page: 2-5 sentences, no hashtags, warm and specific, end with a soft invitation.",
    "gbp": "Google Business Profile: informational tone, NO hashtags, NO phone numbers, NO all-caps, max 2 emojis, "
           "150-400 chars, must differ from the Facebook caption, no text overlay expected on image.",
    "ig": "Instagram: 3+ sentences, 5-8 niche hashtags plus #ValleyPawn #WhatsRightIsRight #TheValleyPawn, "
          "may use 1-2 emojis, five-store footer required for Brand posts.",
    "x": "X: under 260 characters total, one line, no hashtags beyond #ValleyPawn.",
    "tiktok": "TikTok: 1-2 short lines, 3-5 hashtags, casual.",
    "youtube": "YouTube Short. LINE 1 = the video TITLE: a search phrase someone would type plus 'at Valley Pawn <City> VA' "
               "(e.g. 'Gretsch guitar just came in at Valley Pawn Harrisonburg VA'), 70 characters or less, no price, no emoji, "
               "no hashtags. For a deal reel the title says 'just came in', never a price. For a five-store video use "
               "'| Valley Pawn' instead of a city. Then ONE blank line, then the DESCRIPTION: one plain line about the video, "
               "then the store's street address (all five for a five-store video), then 'thevalleypawn.com', then "
               "\"What's Right Is Right.\", then one line '#Shorts' plus at most 2 more hashtags. NEVER store hours or "
               "days open (a Short stays up for years), never a phone number.",
    "pinterest": "Pinterest pin for a real listed item. LINE 1 = pin TITLE: what the item is in plain search words (brand, "
                 "metal, style), 100 characters or less, no price, no emoji, no hashtags. Then ONE blank line, then the "
                 "DESCRIPTION (200-450 characters): 2-3 sentences on what makes the piece worth a look (only facts in the "
                 "contract), that it is pre-owned and listed by Valley Pawn's <store> store in Virginia, and 'Tap through "
                 "to see the full listing.' End with 2-3 hashtags such as #prelovedjewelry #vintagejewelry #watches. Never "
                 "store hours, never a phone number, never a price.",
}
HARD_RULES = ("Never mention firearms/guns/ammo. Never 'Dixie Pawn'. Never 'Full Circle Finance'. "
              "Never 'fast cash'/'instant cash'/'no credit check'. Hours: Culpeper, Roanoke, Waynesboro & Harrisonburg Mon-Fri 10-6, Sat 10-5, closed Sun (all four open Wednesdays); "
              "Lexington Mon/Tue/Thu/Fri/Sat 10-6, closed Wed & Sun; only the 6-day stores (Culpeper, Roanoke, Waynesboro, Harrisonburg) close at 5, and only on Saturday. Every caption needs one concrete real "
              "detail (price + item, real employee + tenure, named landmark, dated fact). Community posts: no Valley Pawn "
              "CTA, no product, no price. Humor never mocks customers or money troubles.")


# ---- 2026-10-24 (Joshua-approved social growth plan, see SOCIAL_AUDIT_2026-10-20.md) -------------------------
# (1) Lexington's proven community formats for the other stores. 90-day Publer data: Lexington community posts
#     reach ~28% of followers vs 11-17% elsewhere; its winners were a friendly local debate (Goshen Pass), deep-cut
#     local history/landmarks and specific high-school football. community_topics.json holds verified topics per
#     store; this planner puts one on Monday (debate on odd ISO weeks, history on even) and this Friday's verified
#     game on Friday (else the other type). Wednesday/Sunday stay with the drift engine. 45-day per-page topic cooldown.
# (2) Single deal stills retired on store Facebook pages (avg ~43 reach, lowest of any lane). The Monday intake
#     carries ONE photo per store (checked #deal-of-the-week 10/12 + 10/19), so a 3+ photo album can't be built
#     honestly. Store FB already gets every deal as its reel (deal_video lane, same photo); the still keeps running on
#     the store's Google profile (one image per GBP post is that platform's norm). The freed Facebook placement
#     becomes a 5th community post: Thursday 13:30 (no account-minute collision with GBP deal stills or hiring :50).
TOPICS_PATH = config.RSM / "community_topics.json"
PROVEN_TOPIC_COOLDOWN_DAYS = 3650   # 2026-12-01 Joshua: "we should never repeat a post ever" (was 45)
DEAL_PHOTO_FB_RETIRED = True
COMMUNITY_DAYS = [1, 2, 4, 6, 3]   # 2026-11-16 (Joshua OK): slot 0 Monday 13:30 -> Tuesday 13:30 — the plan is built Mon 14:30, so Monday was always in the past
COMMUNITY_TIMES5 = COMMUNITY_TIMES + ["13:30"]
_SPORTS_DUPES = ("com_friday_lights", "com_school_colors")   # generic 'good luck' formats a verified game post replaces
PROVEN_RULE = ("PROVEN FORMAT (Lexington's best performers): write THIS post from contract.topic only -- its facts are "
               "verified against the cited source; do not add facts beyond it. debate = state both sides in a friendly "
               "neighborly way and end with the topic's close line; history = one true deep-cut detail told like a "
               "neighbor would, end with the close question; sports = this Friday's real game (opponent, home/away, "
               "7 PM kickoff if listed), wish them well, never mock either team. FB and GBP captions must differ.")


def _load_topics() -> dict:
    try:
        return json.loads(TOPICS_PATH.read_text())
    except Exception:
        return {}


def _recent_topic_ids(store: str, monday: dt.date) -> set:
    """Topic ids this store's page already used in the last 45 days (read from past plan files)."""
    used, lo = set(), monday - dt.timedelta(days=PROVEN_TOPIC_COOLDOWN_DAYS)
    for f in config.PLANS_DIR.glob("plan_*.json"):
        if f.name.endswith("_results.json"):
            continue
        try:
            p = json.loads(f.read_text())
            wk = dt.date.fromisoformat(p.get("week", ""))
        except Exception:
            continue
        if not (lo <= wk < monday):
            continue
        for s in p.get("slots", []):
            c = s.get("contract") or {}
            if s.get("lane") == "community" and c.get("store") == store and (c.get("topic") or {}).get("id"):
                used.add(c["topic"]["id"])
    return used


def _proven_community(store: str, monday: dt.date, formats_by_id: dict) -> dict:
    """{slot_index: (Format, topic)} -- index 0 = Monday, 2 = Friday. {} when the store has no topic bank."""
    bank = _load_topics()
    st = (bank.get("stores") or {}).get(store)
    fids = bank.get("format_ids") or {}
    if not st:
        return {}
    used, wk, mon = _recent_topic_ids(store, monday), monday.isocalendar()[1], monday.isoformat()

    def pick(kind):
        items = [t for t in st.get(kind, []) if not t.get("retired") and t.get("id") not in used
                 and (not t.get("prefer_week") or t["prefer_week"] <= mon)]
        pref = [t for t in items if t.get("prefer_week") == mon]
        return pref[0] if pref else (items[wk % len(items)] if items else None)

    def fmt(kind):
        return formats_by_id.get(fids.get(kind, ""))
    lead, other = ("debate", "history") if wk % 2 else ("history", "debate")
    out = {}
    for kind in (lead, other):            # Monday: this week's type, or the other one if its topics are all resting
        t = pick(kind)
        if t and fmt(kind):
            out[0] = (fmt(kind), dict(t, kind=kind))
            break
    friday = (monday + dt.timedelta(days=4)).isoformat()
    game = next((g for g in st.get("sports", []) if g.get("date") == friday and not g.get("retired")), None)
    if game and fmt("sports"):            # Friday: only a verified game for THAT Friday (one proven post/week otherwise,
        out[2] = (fmt("sports"), dict(game, kind="sports"))   # so 3+3 topics outlast the 45-day cooldown)
    return out


def _unused_heroes(account: str, week: str) -> list:
    try:
        from . import media_guard
        return media_guard.unused_heroes(account, week)
    except Exception:
        return []


COMMUNITY_RULE = ("text only; real named place/event from CITY_COMMUNITY_KB with its [C26]/[PATTERN] tag; "
                                                 "no CTA, no product, no price; FB and GBP captions must differ. "
                                                 "TIME-SENSITIVE + SPECIFIC (Joshua 2026-10-21: 'authenticity sells, we truly want to inform the "
                                                 "community'): when the post names a game, festival, market or event, give the real specifics for "
                                                 "THIS week (opponent, home/away, time, date, place) and only facts you verified from the "
                                                 "school/organizer's own current page; if you cannot verify it, write about something you can. "
                                                 "Never wish luck for a game you have not confirmed is on. The daily social-fact-check re-verifies "
                                                 "every dated claim the morning before it posts. "
                                                 "NEVER REPEAT A SUBJECT (Joshua 2026-12-18: people are tired of the same things): contract.used_subjects "
                                                 "lists every place, landmark, person and piece of local history this page has already posted about -- "
                                                 "do not write about any of them again, in any wording. Write about something happening THIS week with "
                                                 "its real date (game, market, event, opening, closing, school or city calendar). Tell the whole story "
                                                 "in the first two sentences; never a teaser. If nothing new and verified exists, write a store post "
                                                 "instead (this store's real item with its price, gold buying, loans, layaway or hiring) -- for that "
                                                 "fallback only, the no-product/no-price rule is lifted. The publisher refuses any caption that reuses a subject.")


def _week_monday(week: str) -> dt.date:
    d = dt.date.fromisoformat(week)
    return d - dt.timedelta(days=d.weekday())


def _at(monday: dt.date, day_offset: int, hhmm: str) -> str:
    h, m = map(int, hhmm.split(":"))
    return dt.datetime.combine(monday + dt.timedelta(days=day_offset), dt.time(h, m), tzinfo=config.TZ).isoformat()


def _rules_for(acct: str) -> str:
    if acct.startswith("GBP_"):
        return CHANNEL_RULES["gbp"]
    if acct == "BrandIG":
        return CHANNEL_RULES["ig"]
    if acct == "BrandTwitter":
        return CHANNEL_RULES["x"]
    if acct == "BrandTikTok":
        return CHANNEL_RULES["tiktok"]
    if acct == "BrandYouTube":
        return CHANNEL_RULES["youtube"]
    if acct == "BrandPinterest":
        return CHANNEL_RULES["pinterest"]
    return CHANNEL_RULES["fb"]


def _slot(slot_id, lane, item_key, accounts, kind, at, week, media_path=None, contract=None, **extra) -> dict:
    s = {"slot_id": slot_id, "lane": lane, "item_key": item_key, "accounts": accounts, "kind": kind,
         "scheduled_at": at, "week": week, "media_path": media_path,
         "captions": {a: None for a in accounts},
         "contract": dict(contract or {}, channel_rules={a: _rules_for(a) for a in accounts}, hard_rules=HARD_RULES)}
    s.update(extra)
    return s


def existing_counts(monday: dt.date) -> Counter:
    rows = ledger.posts_between(monday.isoformat(), (monday + dt.timedelta(days=6)).isoformat())
    return Counter(r["account_key"] for r in rows)


def build(week: str, deals_path: Path | None, seed: int | None = None) -> dict:
    monday = _week_monday(week)
    week = monday.isoformat()
    plan_id = f"plan_{week}"
    have = existing_counts(monday)
    remaining = {k: max(0, TARGETS[k] - have.get(k, 0)) for k in TARGETS}
    season = season_for(monday)
    slots: list[dict] = []
    notes: list[str] = []

    def take(acct: str) -> bool:
        if remaining.get(acct, 0) > 0:
            remaining[acct] -= 1
            return True
        return False

    def accounts_ok(accts: list[str]) -> list[str]:
        return [a for a in accts if take(a)]

    # ---- Deal of the Week: 1 photo (Thu, FB+GBP) + 1 video (store day, FB + BrandIG) per store ----
    deals = json.loads(Path(deals_path).read_text()) if deals_path and Path(deals_path).exists() else []
    if not deals:
        notes.append("no deals file — deal lanes skipped")
    for d in deals:
        store = d["store"]
        if store not in config.STORES:
            notes.append(f"unknown store in deals: {store}")
            continue
        slug = "".join(ch for ch in d["product"].lower() if ch.isalnum())[:24]
        item_key = f"deal:{week}:{store}:{slug}"
        base = {"store": store, "store_facts": config.STORE_FACTS[store], "product": d["product"],
                "price": d.get("price"), "retail": d.get("retail"), "hook": d.get("hook"), "pillar": "deal",
                "min_words": {"fb": 25, "gbp": 20}}
        accts = accounts_ok([f"GBP_{store}"] if DEAL_PHOTO_FB_RETIRED else [store, f"GBP_{store}"])
        if accts:
            slots.append(_slot(f"deal-photo-{store}", "deal_photo", item_key, accts, "photo",
                               _at(monday, 3, DEAL_PHOTO_TIMES[store]), week, media_path=d.get("photo"), contract=base))
        video = d.get("video") or str(config.REELS_DIR / f"deal_{store.lower()}_{week}.mp4")
        accts = accounts_ok([store, "BrandIG", "BrandYouTube"])
        if accts:
            slots.append(_slot(f"deal-video-{store}", "deal_video", item_key, accts, "video",
                               _at(monday, STORE_DAY[store], DEAL_VIDEO_TIME), week, media_path=video,
                               contract=dict(base, note="15-30s vertical reel of the actual item; caption must name item + price")))
    if len(deals) >= 3:
        accts = accounts_ok(["Brand", "BrandIG", "BrandTikTok", "BrandYouTube"])
        if accts:
            slots.append(_slot("deal-compilation", "deal_video", f"deal:{week}:compilation", accts, "video",
                               _at(monday, 5, "13:20"), week, media_path=str(config.REELS_DIR / f"deal_compilation_{week}.mp4"),
                               contract={"pillar": "deal", "deals": [{"store": x["store"], "product": x["product"], "price": x.get("price")} for x in deals],
                                         "note": "compilation of this week's five deals; Brand caption lists all five with prices",
                                         "min_words": {"fb": 40, "ig": 40, "tiktok": 8}}))

    # ---- Brand pillars: Mon/Wed/Fri 6 PM -> Brand + IG + X ----
    for i, (pid, brief) in enumerate(BRAND_PILLARS):
        accts = accounts_ok(["Brand", "BrandIG", "BrandTwitter"])
        if accts:
            slots.append(_slot(f"brand-{pid}", "brand", f"brand:{week}:{pid}", accts, "photo",
                               _at(monday, [0, 2, 4][i], "14:00"), week, media_path=None,
                               contract={"pillar": pid, "brief": brief, "season": season,
                                         "media_contract": "NEVER REUSE A PICTURE (Joshua 2026-12-26): every Brand post gets a picture that has never run on "
                                                           "these accounts. In order: (1) a real photo taken this week (deal_of_week_uploads, staff-video-inbox still); "
                                                           "(2) a NEW graphic made for this post in the brand palette (vp-brand-studio; save it under "
                                                           "Valley Pawn Studios/output/<date>/); (3) a library hero ONLY if it is listed in contract.unused_heroes. "
                                                           "Set media_path; never a firearm; never a named make/model without a real photo. "
                                                           "The publisher refuses any picture that already ran on the page.",
                                         "unused_heroes": _unused_heroes("Brand", week),
                                         "footer": config.FIVE_STORE_FOOTER, "min_words": {"fb": 40, "ig": 40, "x": 12}}))

    # ---- Community (Lane C): fill each store FB + GBP to target with drift picks ----
    engine = DriftEngine()
    fmap = {f.id: f for f in engine.state["formats"]}
    for store in config.STORES:
        need = min(5 if DEAL_PHOTO_FB_RETIRED else 4, max(remaining.get(store, 0), remaining.get(f"GBP_{store}", 0)))
        if need <= 0:
            continue
        proven = {i: v for i, v in _proven_community(store, monday, fmap).items() if i < need}
        bank = _load_topics()
        skip = {v[0].id for v in proven.values()} | {(bank.get("format_ids") or {}).get("sports", "com_hs_game_week")}
        if store in (bank.get("stores") or {}):   # topic-bank store: proven formats run ONLY with a verified topic
            skip |= set((bank.get("format_ids") or {}).values())
            if not proven:
                notes.append(f"community: {store} topic bank is resting (all topics used in the last 45 days) — add verified topics to community_topics.json")
        if any(v[1].get("kind") == "sports" for v in proven.values()):
            skip |= set(_SPORTS_DUPES)
        drift = [f for f in engine.select("community", need + len(skip), account=store, today=monday, seed=seed)
                 if f.id not in skip]
        picks = []                                   # (slot index, Format, topic or None) -- index fixes the day
        for j in range(need):
            if j in proven:
                picks.append((j, proven[j][0], proven[j][1]))
            elif drift:
                picks.append((j, drift.pop(0), None))
        if len(picks) < need:
            notes.append(f"community: only {len(picks)}/{need} eligible formats for {store} (cooldowns) — top up creative_state")
        for j, f, topic in picks:
            accts = accounts_ok([store, f"GBP_{store}"])
            if not accts:
                break
            day, tm = COMMUNITY_DAYS[j % len(COMMUNITY_DAYS)], COMMUNITY_TIMES5[j % len(COMMUNITY_TIMES5)]
            contract = {"store": store, "store_facts": config.STORE_FACTS[store], "pillar": "community",
                        "format": {"id": f.id, "title": f.title, "template": f.template, "hook_key": f.hook_key},
                        "kb": str(config.COMMUNITY_KB), "season": season,
                        "rule": COMMUNITY_RULE, "min_words": {"fb": 30, "gbp": 25}}
            try:                                     # 2026-12-19 one use per subject, per page
                from . import subjects as _subjects
                contract["used_subjects"] = _subjects.used_subjects(store)
            except Exception:
                contract["used_subjects"] = []
            if topic:
                contract.update(topic=topic, topic_rule=PROVEN_RULE)
            slots.append(_slot(f"community-{store}-{j+1}", "community", f"{f.id}:{store}:{week}", accts, "status",
                               _at(monday, day, tm), week, media_path=None, format_id=f.id, contract=contract))

    # ---- Engagement (Lane D): 2 brand + 1 rotating store; reveal for any guess format ----
    picks = engine.select("engagement", 3, account="Brand", today=monday, seed=seed)
    rot_store = config.STORES[(monday.isocalendar()[1]) % len(config.STORES)]
    for j, f in enumerate(picks):
        if j < 2:
            accts = accounts_ok(["Brand", "BrandIG", "BrandTwitter"])
            day, tm = [1, 3][j], "14:20"
        else:
            accts = accounts_ok([rot_store])
            day, tm = 2, "14:40"
        if not accts:
            continue
        sid = f"engagement-{j+1}"
        slots.append(_slot(sid, "engagement", f"{f.id}:{week}:{j}", accts, "photo",
                           _at(monday, day, tm), week, media_path=None, format_id=f.id,
                           contract={"pillar": "engagement", "format": {"id": f.id, "title": f.title, "template": f.template},
                                     "media_contract": "PICTURE RULE (Joshua 2026-12-26): use a real photo of the item the question is about, from THIS week's "
                                                       "deal photos (the media_path of this plan's deal_photo slots), and only one that has not run on this page. "
                                                       "If there is no such photo, leave media_path empty and post the question as text only. "
                                                       "The navy text card (engagement_lane) is retired -- the publisher refuses it.",
                                     "min_words": {"fb": 20, "ig": 20, "x": 8}}))
        if "guess" in f.id or "answer" in f.id:
            slots.append(_slot(f"{sid}-reveal", "reveal", f"{f.id}:{week}:{j}:reveal", list(accts), "status",
                               _at(monday, day + 1, "14:25"), week, media_path=None, format_id=f.id,
                               contract={"pillar": "engagement", "note": "the promised answer/reveal for the previous day's post — must include the real number",
                                         "min_words": {"fb": 12, "ig": 12, "x": 6}}))

    # ---- Humor (Lane B3): exactly one comedy reel, produced midweek ----
    hp = engine.select("humor", 1, account="Brand", today=monday, seed=seed)
    if hp:
        f = hp[0]
        accts = accounts_ok(["Brand", "BrandIG", "BrandTikTok", "BrandYouTube"])
        if accts:
            slots.append(_slot("humor-1", "humor", f"{f.id}:{week}", accts, "video",
                               _at(monday, 3, "14:35"), week, media_path=str(config.REELS_DIR / f"comedy_{week}_1.mp4"),
                               format_id=f.id, deferred=True,
                               contract={"pillar": "humor", "format": {"id": f.id, "title": f.title, "template": f.template},
                                         "note": "rendered by vp_comedy_reel.py in the midweek run; caption 1-2 lines", "min_words": {"fb": 8, "ig": 8, "tiktok": 4}}))

    # ---- Pinterest (2026-11-21): live jewelry/watch eBay listings, one pin per weekday, linked to the listing ----
    try:
        from . import pinterest as _pin
        need = remaining.get("BrandPinterest", 0)
        for j, it in enumerate(_pin.pick(monday, need) if need else []):
            if j >= len(PIN_DAYS):
                break
            at = _at(monday, PIN_DAYS[j], PIN_TIMES[j])
            if dt.datetime.fromisoformat(at) < dt.datetime.now(config.TZ) + dt.timedelta(minutes=45):
                continue                                   # late run: never schedule a pin in the past
            img = _pin.fetch_image(it["img"], _pin.LANE_DIR / week / (it["item_key"].replace(":", "_") + ".jpg"))
            if not img or not take("BrandPinterest"):
                continue
            slots.append(_slot(f"pin-{j+1}", "pinterest", it["item_key"], ["BrandPinterest"], "photo", at, week,
                               media_path=img, pin_board=it["board"], pin_board_id=it["board_id"], pin_url=it["url"],
                               contract={"pillar": "pinterest", "product": it["title"], "store": it["store"],
                                         "board": it["board"], "listing": it["listing"],
                                         "note": "real pre-owned item listed on eBay right now; the pin links to that listing",
                                         "min_words": {"pinterest": 25}}))
    except Exception as e:                                 # Pinterest must never block the rest of the week
        notes.append(f"pinterest lane skipped: {type(e).__name__}: {str(e)[:120]}")

    plan = {"plan_id": plan_id, "week": week, "created_at": dt.datetime.now(config.TZ).isoformat(timespec="seconds"),
            "season": season, "existing_counts": dict(have), "remaining_after_plan": remaining, "notes": notes,
            "slots": slots}
    out = config.PLANS_DIR / f"{plan_id}.json"
    out.write_text(json.dumps(plan, indent=1))
    for s in slots:
        for a in s["accounts"]:
            ledger.upsert_planned(plan_id, s, a, "planned")
    return plan


def summary(plan: dict) -> str:
    c = Counter(s["lane"] for s in plan["slots"])
    placements = sum(len(s["accounts"]) for s in plan["slots"])
    lines = [f"{plan['plan_id']}: {len(plan['slots'])} slots / {placements} placements",
             "  " + " · ".join(f"{k} {v}" for k, v in c.items())]
    if plan["notes"]:
        lines += ["  notes: " + "; ".join(plan["notes"])]
    return "\n".join(lines)
