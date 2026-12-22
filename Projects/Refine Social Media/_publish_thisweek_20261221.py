import json, time, sys
from pathlib import Path
sys.path.insert(0, ".")
from vp_deal_reel_publish import *   # noqa  (client with schedule_video + fixed wait_for_job)
import vp_deal_reel_publish as m
from vp_social import publish as qa, subjects
import datetime as dt
Client = [v for k, v in vars(m).items() if isinstance(v, type) and hasattr(v, "schedule_video")][0]
p = Client()
AT = "2026-12-21T11:30:00-05:00"
D = Path("reels/thisweek_20261221")
items = {
 "Lexington": ("20261221_LEX_story_thisweek_styleF_reel_v1.mp4",
  "Three ways to spend this week around Lexington. The Festival of Trees is up at the Natural Bridge State Park visitor center through Dec. 31 during visitor center hours. Saturday, Dec. 26 is the last Luminary Night at the park, 5 to 9 p.m. And the drive-thru holiday lights at Glen Maury Park in Buena Vista run nightly until 11 p.m. through New Year's Day. Merry Christmas from all of us at Valley Pawn Lexington, 125 Walker Street."),
 "Waynesboro": ("20261221_WAY_story_thisweek_styleF_reel_v1.mp4",
  "Here's what's on around Waynesboro this week. Tonight, Monday, Dec. 21, there's sing-along caroling at the Wayne Theatre from 6:30 to 7:30 p.m. Tuesday, Dec. 22, the Waynesboro Public Library hosts a gift wrapping party from 4 to 7 p.m. And Saturday, Dec. 26, the Shenandoah Valley Art Center has a bluegrass jam from 3 to 5 p.m. Merry Christmas from Valley Pawn Waynesboro, 1321 West Broad Street."),
 "Culpeper": ("20261221_CUL_story_thisweek_styleF_reel_v1.mp4",
  "Two things to do around Culpeper this week. Tuesday, Dec. 22, the Culpeper Artisan Collective runs a decoupage workshop from 2 to 4 p.m. And on Saturday and Sunday, Dec. 26 and 27, the downtown history walking tour leaves 111 Commerce Street at 11 a.m. Merry Christmas from Valley Pawn Culpeper, 571 James Madison Highway."),
 "Roanoke": ("20261221_ROA_story_thisweek_styleF_reel_v1.mp4",
  "Two holiday traditions still going around Roanoke this week. Illuminights, the Winter Walk of Lights at Explore Park, runs Dec. 21 to 23 and again Dec. 26 and 27. And the decorated trees of Fashions for Evergreens are on display at the Hotel Roanoke through Jan. 1. Merry Christmas from Valley Pawn Roanoke, 2362 Peters Creek Road."),
}
today = dt.date(2026, 12, 21)
for acct, (f, cap) in items.items():
    probs = qa.qa_caption(cap, acct, "video", 20) + subjects.conflicts(cap, acct, today)
    if probs:
        print("QA FAIL", acct, probs); sys.exit(1)
# live dup guard
live = p.live_scheduled(3)
res = {}
for acct, (f, cap) in items.items():
    if any((x.get("text") or "").startswith(cap[:50]) for x in live):
        print("SKIP already queued", acct); continue
    media = p.upload_media(str(D / f))
    mid = media.get("id")
    job = p.schedule_video(text=cap, account_key=acct, media_id=mid, scheduled_at=AT)
    st = p.wait_for_job(job.get("job_id"), max_seconds=120)
    res[acct] = {"media_id": mid, "job": job.get("job_id"), "status": st.get("status")}
    print(acct, res[acct]); time.sleep(4)
time.sleep(8)
live = p.live_scheduled(2)
for acct, (f, cap) in items.items():
    hit = [x for x in live if (x.get("text") or "").startswith(cap[:50])]
    print("VERIFY", acct, "IN QUEUE" if hit else "MISSING", [(h.get("id"), h.get("scheduled_at"), h.get("state")) for h in hit])
Path("state/_thisweek_20261221_results.json").write_text(json.dumps(res, indent=1))
