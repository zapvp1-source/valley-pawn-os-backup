#!/usr/bin/env python3
"""One-off (2026-12-13): re-schedule the staff clips whose Facebook/Instagram/TikTok posts failed with Publer's
"one minute gap" rule. Uses the already-rendered outbox MP4 and the processor's own functions. X already scheduled."""
import json, sys
from pathlib import Path
RSM = Path.home() / "Documents/Claude/Projects/Refine Social Media"
sys.path.insert(0, str(RSM))
import casual_video_processor as c
p = c.PublerClient()
for stem in sys.argv[1:]:
    meta = json.loads((c.OUTBOX / (stem + "_meta.json")).read_text())
    side = c.PROCESSED / (stem + ".txt")
    lines = side.read_text().splitlines() if side.exists() else []
    sidecar_caption = "\n".join(lines[1:]).strip() if len(lines) > 1 else ""
    main_caption, _x = c.build_captions(meta["title"], meta["transcript"], sidecar_caption)
    media_id = c.publer_upload_media(p, c.OUTBOX / (stem + "_final.mp4"))
    when = c.next_evening_slot()
    res = {a: c._schedule_one_account(p, a, main_caption, media_id, when.isoformat()) for a in ("Brand", "BrandIG", "BrandTikTok")}
    c.claim_slot(when)
    print(json.dumps({"file": stem, "when": when.isoformat(), "media": bool(media_id),
                      "status": {a: r.get("status") for a, r in res.items()}}))
