#!/usr/bin/env python3
"""staff_video_collect.py [--days N] [--dry]

Native collector (2026-12-01) for staff phone videos posted in #deal-of-the-week (C0AVCANK7E3).
Restores the step that stopped on 2026-09-10: the stores kept sending a video every week, nothing fetched them.
For every video file in the channel in the last N days (default 10) not already in
casual-video-inbox/.collected_file_ids.txt:
  - download it with the vp_ops_engine bot token (vp_slack) to Valley Pawn Studios/staff-video-inbox/
    as <Store>__<YYYYMMDD>__<fileid>.<ext>
  - write <same>.json: store, staff first name, slack ts, the staff member's own message text, the week's ask
  - append the file id to the collected list
  - hand the clip to casual-video-inbox/ (hard link + .txt title) for the nightly publisher (2026-12-09)
Never posts anything. Prints one JSON summary line. --dry lists what it would fetch.
"""
import datetime as dt, json, os, re, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import vp_slack  # noqa: E402

CH = "C0AVCANK7E3"
OS_DIR = os.path.dirname(HERE)
STUDIO = os.path.join(os.path.dirname(OS_DIR), "Valley Pawn Studios")
INBOX = os.path.join(STUDIO, "staff-video-inbox")
SEEN = os.path.join(STUDIO, "casual-video-inbox", ".collected_file_ids.txt")
ROSTER = os.path.join(OS_DIR, "hr", "ROSTER.json")
STORES = ("Culpeper", "Waynesboro", "Harrisonburg", "Lexington", "Roanoke")
VIDEO = (".mp4", ".mov", ".m4v")


def people():
    out = {}
    try:
        for p in json.load(open(ROSTER))["employees"]:
            if p.get("slack_id") and p.get("department") in STORES:
                out[p["slack_id"]] = (p["department"], p.get("preferred") or (p.get("name") or "").split(" ")[0])
    except Exception:
        pass
    return out


def handoff(fname, first, store):
    """2026-12-09 fleet intake: the nightly publisher (Refine Social Media/casual_video_processor.py, vp-casual-video-daily)
    reads only casual-video-inbox/, so collected clips never reached it. Put a hard link (no extra disk) of each NEW clip
    there with the .txt title sidecar the publisher reads ("<Staff> (<Store>)"). The staff-video-inbox copy stays as the
    archive. Never raises; a failed hand-off is printed and the clip stays collectable by hand."""
    try:
        dst_dir = os.path.dirname(SEEN)
        src, dst = os.path.join(INBOX, fname), os.path.join(dst_dir, fname)
        if os.path.exists(dst) or os.path.exists(os.path.join(dst_dir, "processed", fname)):
            return
        try:
            os.link(src, dst)
        except OSError:
            import shutil; shutil.copy2(src, dst)
        with open(os.path.splitext(dst)[0] + ".txt", "w") as h:
            h.write("%s (%s)\n" % (first or "Our team", store))
    except Exception as e:
        print(json.dumps({"handoff_failed": fname, "why": str(e)[:160]}))


def main():
    days = 10; dry = "--dry" in sys.argv
    if "--days" in sys.argv: days = int(sys.argv[sys.argv.index("--days") + 1])
    os.makedirs(INBOX, exist_ok=True)
    seen = set(open(SEEN).read().split()) if os.path.exists(SEEN) else set()
    who = people()
    oldest = time.time() - days * 86400
    msgs, cursor = [], None
    while True:
        prm = {"channel": CH, "oldest": "%.0f" % oldest, "limit": 200}
        if cursor: prm["cursor"] = cursor
        r = vp_slack.call("conversations.history", params=prm)
        if not r.get("ok"): print(json.dumps({"ok": False, "error": r.get("error")})); sys.exit(1)
        msgs += r.get("messages", [])
        cursor = (r.get("response_metadata") or {}).get("next_cursor")
        if not cursor: break
    msgs.sort(key=lambda m: float(m["ts"]))
    ask, got, skipped, failed = "", [], 0, []
    for m in msgs:
        txt = m.get("text") or ""
        if "Hold the phone upright" in txt: ask = txt.split("\n")[0].strip("> ").strip()
        for f in m.get("files") or []:
            name = f.get("name") or f.get("title") or ""
            ext = os.path.splitext(name)[1].lower() or "." + (f.get("filetype") or "")
            if ext not in VIDEO: continue
            if f["id"] in seen: skipped += 1; continue
            store, first = who.get(m.get("user"), (None, None))
            if not store: failed.append({"file": f["id"], "why": "sender not a current store employee"}); continue
            day = dt.datetime.fromtimestamp(float(m["ts"])).strftime("%Y%m%d")
            base = "%s__%s__%s" % (store, day, f["id"])
            row = {"file_id": f["id"], "store": store, "staff": first, "ts": m["ts"], "day": day,
                   "staff_text": txt, "ask": ask, "orig_name": name, "file": base + ext}
            if dry: got.append(row); continue
            url = f.get("url_private_download") or f.get("url_private")
            try:
                req = urllib.request.Request(url, headers={"Authorization": "Bearer " + vp_slack.token()})
                data = urllib.request.urlopen(req, timeout=180).read()
                if len(data) < 50000 or data[:15].lstrip().lower().startswith(b"<!doctype"):
                    raise RuntimeError("not a video (%d bytes) - bot likely lacks files:read" % len(data))
                with open(os.path.join(INBOX, base + ext), "wb") as h: h.write(data)
                json.dump(row, open(os.path.join(INBOX, base + ".json"), "w"), indent=1)
                with open(SEEN, "a") as h: h.write(f["id"] + "\n")
                handoff(base + ext, first, store)
                row["bytes"] = len(data); got.append(row)
            except Exception as e:
                failed.append({"file": f["id"], "why": str(e)[:160]})
    print(json.dumps({"ok": not failed, "collected": len(got), "already": skipped, "failed": failed,
                      "files": [(g["store"], g["day"], g["staff"], g.get("bytes")) for g in got]}))
    sys.exit(1 if failed and not got else 0)


if __name__ == "__main__":
    main()
