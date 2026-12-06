#!/usr/bin/env python3
"""vortex_signage.py — called by vortex_live.py every minute (built 2026-12-03).
Joshua types what he wants on the store TVs in Vortex > Store screens ("Tell Claude what you want").
Each request (entries kind=signreq, status=queued) is turned into slide changes by Claude (vp_ai, Anthropic only),
checked, applied to the screens config, and answered in Vortex with a short reply. The config before the change is
saved on the request so Joshua can Undo it in one click. Nothing goes to Slack; nothing reaches the stores but the TVs.
"""
import datetime as dt, json, re
from zoneinfo import ZoneInfo
import vp_ai

ET = ZoneInfo("America/New_York")
STORES = {"CUL": "Culpeper", "HAR": "Harrisonburg", "LEX": "Lexington", "ROA": "Roanoke", "WAY": "Waynesboro"}
THEMES = ["navy", "gold", "red", "green", "photo"]

SYSTEM = """You run the counter TV slides for Valley Pawn, a five-store pawn shop chain in Virginia (Culpeper, Harrisonburg,
Lexington, Roanoke, Waynesboro). The owner, Joshua, tells you in plain words what he wants. You design the slides,
write the words, set dates and stores, and keep the set tidy.

Writing rules (customers read these from across the room in a few seconds):
- title: 2-6 words, punchy, Title Case, max 40 characters. sub: one plain sentence, max 90 characters. cta: 2-5 words or "".
- Friendly, confident, local. No exclamation-mark spam, no ALL CAPS, no emojis, no prices or promises the owner didn't give.
- Never advertise interest rates or loan terms. Firearms: no imagery of pointing, no "no background check" language.
- Themes: gold (gold/jewelry buying), navy (loans, general), red (gifts, holidays, sales), green (seasonal, outdoors, money back).
  "photo" only when the slide already has an img.
- Dates are YYYY-MM-DD. "next week" means the coming Monday through Sunday. Leave start/end "" for ongoing slides.
- stores: [] means all stores; otherwise a list of codes CUL HAR LEX ROA WAY.
- To take a slide down for good, remove it from the list. To pause it, set on:false. Keep ids of slides you don't touch.
- New slide ids: short lowercase words with dashes. secs 8-15 (12 is normal). Keep the list in the order it should play;
  the most important slide first. Don't add more than the request calls for.
- Automatic slides (the yearly calendar, ids starting auto-) are switched off by adding the id to auto_off, on by removing it.
- If the request isn't about the screens, or you can't tell what's wanted, change nothing and say what you need in reply.

Answer with JSON only:
{"slides":[full new list of manual slides, every field: id,title,sub,cta,theme,img,stores,start,end,secs,on],
 "auto_off":[ids], "hours": null or {CODE:{"open":"HH:MM","close":"HH:MM","days":[0-6, 0=Sunday]}} only if asked,
 "reply":"one or two plain sentences to Joshua saying exactly what is now on which TVs and when", "changed": true/false}"""


def _clean(s, cfg):
    out = []
    for x in (s or [])[:40]:
        if not isinstance(x, dict) or not str(x.get("title", "")).strip():
            continue
        th = x.get("theme") if x.get("theme") in THEMES else "navy"
        if th == "photo" and not x.get("img"):
            th = "navy"
        out.append({"id": re.sub(r"[^a-z0-9-]", "", str(x.get("id") or "")[:20].lower()) or None,
                    "title": str(x["title"])[:60], "sub": str(x.get("sub") or "")[:140], "cta": str(x.get("cta") or "")[:40],
                    "theme": th, "img": str(x.get("img") or "")[:30],
                    "stores": [c for c in (x.get("stores") or []) if c in STORES],
                    "start": x.get("start") if re.fullmatch(r"\d{4}-\d\d-\d\d", str(x.get("start") or "")) else "",
                    "end": x.get("end") if re.fullmatch(r"\d{4}-\d\d-\d\d", str(x.get("end") or "")) else "",
                    "secs": max(5, min(30, int(x.get("secs") or 12))), "on": x.get("on") is not False})
    return out


def handle(vx, sec, log):
    q = [e for e in vx("GET", "/api/machine/queue", sec=sec).get("entries", []) if e["kind"] == "signreq"]
    for e in q:
        text = (e.get("data") or {}).get("text", "")
        try:
            cfg = vx("GET", "/api/machine/signage", sec=sec)
            today = dt.datetime.now(ET).date()
            auto = [{"id": a["id"], "title": a["title"], "start": a["start"], "end": a["end"]} for a in cfg.get("auto", [])]
            prompt = ("Today is %s (%s).\n\nCurrent manual slides:\n%s\n\nAutomatic yearly slides (switched off: %s):\n%s\n\n"
                      "Store hours: %s\n\nEach store's Deal of the Week also shows first on its own TV automatically.\n\n"
                      "Joshua's request:\n%s") % (
                today.isoformat(), today.strftime("%A"), json.dumps(cfg.get("slides", []), indent=1),
                cfg.get("auto_off", []), json.dumps(auto), json.dumps(cfg.get("hours", {})), text)
            r = vp_ai.ask_json(prompt, SYSTEM, max_tokens=4000, local_ok=False)
            before = {"slides": cfg.get("slides", []), "auto_off": cfg.get("auto_off", []), "hours": cfg.get("hours", {})}
            if r.get("changed") is False:
                vx("POST", "/api/machine/update", {"id": e["id"], "status": "failed", "data": {"reply": r.get("reply") or "I couldn't tell what to change. Say it another way?"}}, sec=sec)
                continue
            slides = _clean(r.get("slides"), cfg)
            if not slides:
                raise ValueError("no slides came back")
            body = {"slides": slides, "auto_off": [a for a in (r.get("auto_off") or []) if str(a).startswith("auto-")]}
            if isinstance(r.get("hours"), dict):
                body["hours"] = {k: v for k, v in r["hours"].items() if k in STORES}
            vx("POST", "/api/machine/signage", body, sec=sec)
            vx("POST", "/api/machine/update", {"id": e["id"], "status": "done", "data": {
                "reply": (r.get("reply") or "Done.")[:600], "before": before, "done_at": dt.datetime.now(ET).isoformat()}}, sec=sec)
            log("signage request done:", text[:60])
        except Exception as ex:
            log("signage request failed", e["id"], ex)
            tries = int((e.get("data") or {}).get("tries", 0)) + 1
            vx("POST", "/api/machine/update", {"id": e["id"], "status": "queued" if tries < 3 else "failed", "data": {
                "tries": tries, "reply": "" if tries < 3 else "This one didn't go through. Send it again and I'll redo it."}}, sec=sec)
    return len(q)
