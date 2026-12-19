#!/usr/bin/env python3
"""bravo_drive_relay.py  (fleet intake 2026-12-18)

WHY: cloud scheduled runs (preston-assistant and others not linked to the Mac) ask for Bravo reports by
writing a trigger JSON into the Google Drive folder "Bravo Data Extraction/triggers" and reading CSVs back
from "Bravo Data Extraction/output". On the old Mac those Drive folders WERE the local pipeline folders
(Google Drive backed up ~/Documents). Since the new-Mac cutover (12/11-12/12) nothing reads that Drive inbox,
so cloud-made triggers sit unclaimed (12/18 newhire-306090-todate-20261218).

WHAT: one pass (run every few minutes by launchd, or by hand):
  1. INBOX  - every *.json in any Drive inbox below is validated (must have "id" and a "reports" list) and
              copied, atomically, into the local pipeline folder  Bravo Data Extraction/triggers/ , unless that
              id was already relayed or already exists locally (processed/, results/, triggers/).
              Drive inboxes:  My Drive/Valley Pawn Data/bravo_triggers/inbox   (canonical, new)
                              Other computers/<any>/.../Bravo Data Extraction/triggers  (the old path cloud tasks use)
              The Drive copy is moved to a "processed" sibling when Drive allows it; the relayed id is always
              recorded in the state file so nothing is relayed twice.
  2. RETURN - for every relayed id whose results/<id>.result.json exists, the result JSON and every cell CSV
              are copied to  My Drive/Valley Pawn Data/bravo_reports/<id>/  (and, best effort, into the old
              Drive output folder) so cloud runs can read them with the Drive connector.
SAFETY: only reads/writes JSON + CSV; never deletes a local file; never touches Bravo itself (the existing
watcher runs the trigger with its normal contention rules). State: Valley Pawn OS/fleet/state/bravo_drive_relay.json
Usage: bravo_drive_relay.py [--probe] [--dry-run]
"""
import glob, json, os, shutil, sys, time, datetime as dt

HOME = os.path.expanduser("~")
GD = os.path.join(HOME, "Library/CloudStorage/GoogleDrive-jdavis@fcfpawn.com")
MYD = os.path.join(GD, "My Drive")
NEW_INBOX = os.path.join(MYD, "Valley Pawn Data/bravo_triggers/inbox")
NEW_DONE = os.path.join(MYD, "Valley Pawn Data/bravo_triggers/processed")
NEW_OUT = os.path.join(MYD, "Valley Pawn Data/bravo_reports")
PIPE = os.path.join(HOME, "Documents/Claude/Projects/Bravo Data Extraction")
LOCAL_TRIG = os.path.join(PIPE, "triggers")
LOCAL_RES = os.path.join(PIPE, "results")
STATE = os.path.join(HOME, "Documents/Claude/Projects/Valley Pawn OS/fleet/state/bravo_drive_relay.json")
DRY = "--dry-run" in sys.argv


def now():
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def log(msg):
    print(f"{now()} {msg}", flush=True)


def old_trees():
    """Bravo Data Extraction folders in the old Mac's Drive backup (Other computers)."""
    oc = os.path.join(GD, "Other computers")
    hits = []
    if os.path.isdir(oc):
        for root, dirs, _ in os.walk(oc):
            depth = root[len(oc):].count(os.sep)
            if os.path.basename(root) == "Bravo Data Extraction":
                hits.append(root)
                dirs[:] = []
                continue
            if depth >= 6:
                dirs[:] = []
            else:
                dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("Library",)]
    return hits


def load_state():
    try:
        return json.load(open(STATE))
    except Exception:
        return {"relayed": {}}


def save_state(st):
    if DRY:
        return
    tmp = STATE + ".tmp"
    json.dump(st, open(tmp, "w"), indent=1)
    os.replace(tmp, STATE)


def read_json(path, tries=6):
    """Drive for desktop (stream mode) can refuse the first read of a file it has not downloaded yet with
    EDEADLK 'Resource deadlock avoided' while it fetches it. Wait and retry instead of treating it as bad."""
    last = None
    for i in range(tries):
        try:
            with open(path, "rb") as fh:
                return json.loads(fh.read().decode("utf-8-sig"))
        except OSError as e:
            last = e
            if e.errno != 11:
                raise
            time.sleep(5 * (i + 1))
    raise last


def known_locally(tid, fname):
    for p in (os.path.join(LOCAL_TRIG, fname), os.path.join(LOCAL_TRIG, "processed", fname),
              os.path.join(LOCAL_TRIG, "failed", fname), os.path.join(LOCAL_RES, tid + ".result.json")):
        if os.path.exists(p):
            return True
    return False


def probe():
    print("GoogleDrive root exists:", os.path.isdir(GD))
    print("My Drive exists:", os.path.isdir(MYD))
    if os.path.isdir(GD):
        print("top:", sorted(os.listdir(GD)))
    oc = os.path.join(GD, "Other computers")
    if os.path.isdir(oc):
        print("Other computers:", sorted(os.listdir(oc)))
    for t in old_trees():
        print("old tree:", t)
        trig = os.path.join(t, "triggers")
        print("  triggers/*.json:", [os.path.basename(x) for x in glob.glob(os.path.join(trig, "*.json"))])
        test = os.path.join(t, "output", ".relay_write_test")
        try:
            open(test, "w").write("x"); os.remove(test); print("  old output writable: yes")
        except Exception as e:
            print("  old output writable: NO", e)
    try:
        os.makedirs(NEW_INBOX, exist_ok=True); os.makedirs(NEW_OUT, exist_ok=True)
        test = os.path.join(NEW_OUT, ".relay_write_test")
        open(test, "w").write("x"); os.remove(test)
        print("My Drive/Valley Pawn Data writable: yes")
    except Exception as e:
        print("My Drive/Valley Pawn Data writable: NO", e)


def relay_inbox(st):
    inboxes = [(NEW_INBOX, NEW_DONE)]
    for t in old_trees():
        inboxes.append((os.path.join(t, "triggers"), os.path.join(t, "triggers", "processed")))
    n = 0
    for inbox, done in inboxes:
        for src in sorted(glob.glob(os.path.join(inbox, "*.json"))):
            fname = os.path.basename(src)
            if ("unreadable:" + src) in st.get("warned", {}):
                continue
            try:
                data = read_json(src, tries=3)
                tid = str(data["id"]).strip()
                assert tid and isinstance(data.get("reports"), list) and data["reports"]
            except OSError as e:
                # cloud-made Drive files are unreadable to background jobs; warn once per file, use the sheet
                k = "unreadable:" + src
                if k not in st.setdefault("warned", {}):
                    st["warned"][k] = now()
                    log(f"SKIP unreadable Drive file (cloud-made; use the Bravo Report Requests sheet) {src}: {e}")
                continue
            except Exception as e:
                log(f"SKIP invalid trigger {src}: {e}")
                continue
            if tid in st["relayed"]:
                continue
            if known_locally(tid, fname):
                st["relayed"][tid] = {"src": src, "at": now(), "note": "already local"}
                continue
            dest = os.path.join(LOCAL_TRIG, tid + ".json")
            log(f"RELAY {src} -> {dest}")
            if not DRY:
                tmp = os.path.join(LOCAL_TRIG, "." + tid + ".tmp")
                json.dump(data, open(tmp, "w"))
                os.replace(tmp, dest)
                st["relayed"][tid] = {"src": src, "at": now(), "returned": False}
                try:
                    os.makedirs(done, exist_ok=True)
                    shutil.move(src, os.path.join(done, fname))
                except Exception as e:
                    log(f"  drive move skipped ({e}); state file prevents a second relay")
            n += 1
    return n


# ---------------------------------------------------------------- Sheets inbox (the path cloud runs use)
# Files a cloud run creates in Drive cannot be read by background jobs on the Mac (EDEADLK, seen 12/8 and
# 12/18) and the fleet Google token has no Drive scope. It DOES have Sheets, so cloud runs append a row to
# the "Bravo Report Requests" sheet; this pass reads it, queues the trigger locally and writes status back.
REQ_SHEET = "1aZNBTvFW4DK9mIuFaOJDUK2PpoUo9QexLwX4GLGiP84"
_TOKEN = None


def sheets_token():
    global _TOKEN
    if _TOKEN is None:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import google_regrant as gr  # stdlib OAuth helpers; refresh only, writes nothing
        tok = json.load(open(gr.TOKEN_FILE))
        _TOKEN = gr.refresh(gr.client(), tok["refresh_token"])["access_token"]
    return _TOKEN


def sheets_call(method, path, body=None):
    import urllib.request, urllib.parse
    url = f"https://sheets.googleapis.com/v4/spreadsheets/{REQ_SHEET}/values/{path}"
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"Authorization": f"Bearer {sheets_token()}",
                                          "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read() or b"{}")


def sheet_set(row, status, folder="", note=""):
    if DRY:
        return
    sheets_call("PUT", f"E{row}:H{row}?valueInputOption=RAW",
                {"values": [[status, now(), folder, note[:300]]]})


def relay_sheet(st):
    try:
        rows = sheets_call("GET", "A2:H1000").get("values", [])
    except Exception as e:
        log(f"sheet read failed: {e}")
        return 0
    n = 0
    for i, r in enumerate(rows, start=2):
        r = r + [""] * (8 - len(r))
        rid, tj, status = r[0].strip(), r[1].strip(), r[4].strip().lower()
        if not (rid or tj) or status not in ("", "new"):
            continue
        try:
            data = json.loads(tj)
            data["id"] = str(data.get("id") or rid).strip()
            tid = data["id"]
            assert tid and isinstance(data.get("reports"), list) and data["reports"]
            assert all(c.isalnum() or c in "-_." for c in tid)
        except Exception as e:
            log(f"sheet row {i} invalid: {e}")
            sheet_set(i, "rejected", note=f"not a valid trigger: {e}")
            continue
        if tid in st["relayed"] or known_locally(tid, tid + ".json"):
            st["relayed"].setdefault(tid, {"src": f"sheet row {i}", "at": now(), "returned": False})
            st["relayed"][tid]["sheet_row"] = i
            sheet_set(i, "queued", note="already requested; results will follow")
            continue
        dest = os.path.join(LOCAL_TRIG, tid + ".json")
        log(f"RELAY sheet row {i} -> {dest}")
        if not DRY:
            tmp = os.path.join(LOCAL_TRIG, "." + tid + ".tmp")
            json.dump(data, open(tmp, "w"))
            os.replace(tmp, dest)
            st["relayed"][tid] = {"src": f"sheet row {i}", "sheet_row": i, "at": now(), "returned": False}
            sheet_set(i, "queued")
        n += 1
    return n


def mac_path(p):
    # watcher writes Windows paths like Y:\Documents\Claude\Projects\...\output\x.csv
    p = p.replace("\\", "/")
    i = p.find("Documents/Claude/Projects/")
    return os.path.join(HOME, p[i:]) if i >= 0 else None


def return_results(st):
    n = 0
    old_outs = [os.path.join(t, "output") for t in old_trees()]
    for tid, rec in st["relayed"].items():
        if rec.get("returned", True):
            continue
        res = os.path.join(LOCAL_RES, tid + ".result.json")
        if not os.path.exists(res):
            continue
        dest = os.path.join(NEW_OUT, tid)
        files = [res]
        try:
            r = json.load(open(res, encoding="utf-8-sig"))
            for c in r.get("cells", []):
                mp = mac_path(c.get("output_path") or "")
                if mp and os.path.exists(mp):
                    files.append(mp)
        except Exception as e:
            log(f"result {tid} unreadable: {e}")
        log(f"RETURN {tid}: {len(files)} files -> {dest}")
        if DRY:
            continue
        try:
            os.makedirs(dest, exist_ok=True)
            for f in files:
                shutil.copy2(f, os.path.join(dest, os.path.basename(f)))
            rec["returned"] = True
            rec["returned_at"] = now()
            rec["drive_folder"] = dest
            n += 1
            if rec.get("sheet_row"):
                try:
                    stat = json.load(open(res, encoding="utf-8-sig")).get("status", "?")
                except Exception:
                    stat = "?"
                try:
                    sheet_set(rec["sheet_row"], f"done: {stat}",
                              f"My Drive/Valley Pawn Data/bravo_reports/{tid}", f"{len(files) - 1} report file(s)")
                except Exception as e:
                    log(f"  sheet status write failed: {e}")
        except Exception as e:
            log(f"  return to My Drive failed: {e}")
        for oo in old_outs:
            try:
                for f in files[1:]:
                    shutil.copy2(f, os.path.join(oo, os.path.basename(f)))
            except Exception as e:
                log(f"  old output copy skipped: {e}")
    return n


def main():
    if "--probe" in sys.argv:
        return probe()
    if not os.path.isdir(MYD):
        log("Google Drive for desktop not mounted; nothing to do")
        return
    st = load_state()
    a = relay_inbox(st) + relay_sheet(st)
    b = return_results(st)
    st["last_pass"] = now()
    save_state(st)
    if a or b:
        log(f"pass done: relayed {a}, returned {b}")


if __name__ == "__main__":
    main()
