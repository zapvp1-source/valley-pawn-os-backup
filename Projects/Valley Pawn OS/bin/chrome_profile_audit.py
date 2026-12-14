#!/usr/bin/env python3
"""READ-ONLY (2026-12-13): which Chrome profiles are in use — name, email, last active, size, extensions present,
last History write. Changes nothing, reads no cookies or passwords."""
import json, os, subprocess, datetime as dt
C = os.path.expanduser("~/Library/Application Support/Google/Chrome")
ls = json.load(open(os.path.join(C, "Local State")))
info = ls.get("profile", {}).get("info_cache", {})
last_used = ls.get("profile", {}).get("last_used")
CLAUDE_EXT = "fcoeoabgfenejglbffodgkkbkcdhcgfn"
for d, i in info.items():
    p = os.path.join(C, d)
    def m(f):
        try: return dt.datetime.fromtimestamp(os.path.getmtime(os.path.join(p, f))).strftime("%Y-%m-%d %H:%M")
        except OSError: return None
    exts = os.listdir(os.path.join(p, "Extensions")) if os.path.isdir(os.path.join(p, "Extensions")) else []
    size = subprocess.run(["du", "-sh", p], capture_output=True, text=True).stdout.split("\t")[0]
    print(json.dumps({"dir": d, "name": i.get("name"), "email": i.get("user_name"),
        "active_time": dt.datetime.fromtimestamp(i.get("active_time", 0)).strftime("%Y-%m-%d %H:%M") if i.get("active_time") else None,
        "history_mtime": m("History"), "prefs_mtime": m("Preferences"), "size": size,
        "claude_ext": CLAUDE_EXT in exts, "n_ext": len(exts), "last_used_profile": d == last_used}))
print("open windows profiles:", ls.get("profile", {}).get("last_active_profiles"))
