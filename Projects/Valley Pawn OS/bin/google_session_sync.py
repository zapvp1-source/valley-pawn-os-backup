#!/usr/bin/env python3
"""google_session_sync.py — reuse Joshua's Work Chrome profile Google sign-in in the automation profile (2026-12-13).

WHY: Joshua 12/13 — ONE browser only. He is signed in to Google (jdavis@fcfpawn.com + fullcirclepawn@gmail.com) in
his Work Chrome profile and must never be shown a second sign-in window (vp_signin_front.sh is retired for this).
The fleet's automation profile (pw-vp) needs the same Google session for Google Home cameras (dress code), speakers
(Cloud Cover) and Google sign-in to Gusto. Both profiles run the SAME installed Google Chrome, so their cookie
stores are encrypted with the same macOS keychain key ("Chrome Safe Storage"): the encrypted cookie rows can be
copied byte-for-byte, nothing is decrypted, no password is read or typed, no window is opened.

  google_session_sync.py profiles            list Chrome profiles (dir, name, signed-in email) — no cookies read
  google_session_sync.py sync [--from DIR]   copy *.google.com cookie rows Work -> pw-vp (backup first; pw-vp closed
                                             via the browser-host lease; Joshua's own Chrome is never touched)
  google_session_sync.py verify              open home.google.com in pw-vp (off-screen) and print where it lands
Never prints cookie values. Exit 0 ok, 2 nothing to do / not found, 3 error.
"""
import datetime as dt
import glob
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time

HOME = os.path.expanduser("~")
BIN = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BIN)
CHROME = os.path.join(HOME, "Library/Application Support/Google/Chrome")
WORK_EMAIL = "jdavis@fcfpawn.com"
DOMAIN_LIKE = "%google.com"


def log(*a):
    print(dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), *a, flush=True)


def profiles():
    with open(os.path.join(CHROME, "Local State")) as f:
        ls = json.load(f)
    out = []
    for d, info in (ls.get("profile", {}).get("info_cache", {}) or {}).items():
        out.append({"dir": d, "name": info.get("name"), "email": info.get("user_name"),
                    "last_active": info.get("active_time")})
    return out


def cookie_path(profile_dir):
    for rel in ("Network/Cookies", "Cookies"):
        p = os.path.join(profile_dir, rel)
        if os.path.exists(p):
            return p
    return None


def db_version(path):
    c = sqlite3.connect("file:%s?mode=ro" % path, uri=True)
    try:
        return c.execute("select value from meta where key='version'").fetchone()[0]
    finally:
        c.close()


def cmd_sync(src_dir=None):
    import vp_browser as vb
    if not src_dir:
        work = [p for p in profiles() if (p["email"] or "").lower() == WORK_EMAIL]
        if not work:
            log("NOT FOUND: no Chrome profile signed in as", WORK_EMAIL)
            return 2
        src_dir = work[0]["dir"]
    src = cookie_path(os.path.join(CHROME, src_dir))
    dst = cookie_path(os.path.join(vb.PROFILE, "Default"))
    if not src or not dst:
        log("NOT FOUND: cookie store src=%s dst=%s" % (src, dst))
        return 2
    # read a snapshot of the Work store (Chrome keeps it open; copy + journal, read the copy)
    tmp = tempfile.mkdtemp(prefix="gsync-")
    try:
        s = os.path.join(tmp, "Cookies")
        shutil.copy2(src, s)
        for ext in ("-journal", "-wal"):
            if os.path.exists(src + ext):
                shutil.copy2(src + ext, s + ext)
        vs, vd = db_version(s), db_version(dst) if not vb.is_running() else None
        sc = sqlite3.connect(s)
        cols_s = [r[1] for r in sc.execute("pragma table_info(cookies)")]
        rows = sc.execute("select * from cookies where host_key like ?", (DOMAIN_LIKE,)).fetchall()
        sc.close()
        if not rows:
            log("NOTHING: Work profile has no google.com cookies (signed out?)")
            return 2
        # pw-vp must be closed: take the exclusive lease (host steps aside gracefully), never kill Joshua's Chrome
        vb._make_room_for_exclusive()
        if vb.is_running():
            vb.wait_closed(timeout=40)
        if vb.is_running():
            log("ERROR: automation Chrome still open on pw-vp; nothing changed")
            return 3
        vd = db_version(dst)
        if str(vs) != str(vd):
            log("ERROR: cookie DB versions differ (work %s, pw-vp %s); nothing changed" % (vs, vd))
            return 3
        bak = dst + ".bak-gsync-" + dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        shutil.copy2(dst, bak)
        dc = sqlite3.connect(dst)
        cols_d = [r[1] for r in dc.execute("pragma table_info(cookies)")]
        common = [c for c in cols_s if c in cols_d]
        idx = [cols_s.index(c) for c in common]
        n_old = dc.execute("select count(*) from cookies where host_key like ?", (DOMAIN_LIKE,)).fetchone()[0]
        dc.execute("delete from cookies where host_key like ?", (DOMAIN_LIKE,))
        dc.executemany("insert or replace into cookies (%s) values (%s)" % (",".join(common), ",".join("?" * len(common))),
                       [tuple(r[i] for i in idx) for r in rows])
        dc.commit()
        dc.close()
        vb.prefs()
        hosts = sorted({r[cols_s.index("host_key")] for r in rows})
        log("SYNCED %d google.com cookie rows from profile '%s' into pw-vp (replaced %d); hosts: %s; backup %s"
            % (len(rows), src_dir, n_old, ", ".join(hosts)[:300], os.path.basename(bak)))
        # keep the last 5 backups only
        for old in sorted(glob.glob(dst + ".bak-gsync-*"))[:-5]:
            try:
                os.remove(old)
            except OSError:
                pass
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        try:
            vb.lease_release()
        except Exception:
            pass


def cmd_verify():
    import vp_browser as vb
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        ctx = vb.launch(p)
        try:
            page = vb.first_page(ctx)
            page.goto("https://accounts.google.com/ListAccounts?gpsia=1&source=ChromiumBrowser", wait_until="domcontentloaded", timeout=60000)
            body = page.inner_text("body")[:400]
            log("ListAccounts:", " ".join(body.split())[:300])
            page.goto("https://myaccount.google.com/", wait_until="domcontentloaded", timeout=60000)
            time.sleep(4)
            log("myaccount ->", page.url.split("?")[0])
            for u in ("1", "0"):
                page.goto("https://home.google.com/u/%s/home" % u, wait_until="domcontentloaded", timeout=60000)
                time.sleep(6)
                log("u/%s ->" % u, page.url.split("?")[0])
        finally:
            vb.close(ctx)
    return 0


def main(a):
    if not a or a[0] == "profiles":
        for p in profiles():
            print(json.dumps(p))
        return 0
    if a[0] == "sync":
        return cmd_sync(a[a.index("--from") + 1] if "--from" in a else None)
    if a[0] == "restore":
        import vp_browser as vb
        dst = cookie_path(os.path.join(vb.PROFILE, "Default"))
        baks = sorted(glob.glob(dst + ".bak-gsync-*"))
        if not baks:
            log("NOTHING to restore"); return 2
        src = baks[0] if "--first" in a else baks[-1]
        vb._make_room_for_exclusive()
        vb.wait_closed(timeout=40)
        if vb.is_running():
            log("ERROR: automation Chrome still open"); vb.lease_release(); return 3
        shutil.copy2(dst, dst + ".pre-restore-" + dt.datetime.now().strftime("%Y%m%d-%H%M%S"))
        shutil.copy2(src, dst)
        for ext in ("-journal", "-wal"):
            if os.path.exists(dst + ext):
                os.remove(dst + ext)
        vb.prefs(); vb.lease_release()
        log("RESTORED pw-vp cookies from", os.path.basename(src)); return 0
    if a[0] == "count":
        import vp_browser as vb, sqlite3 as q3
        for lab, d in (("work", os.path.join(CHROME, "Profile 1")), ("pw-vp", os.path.join(vb.PROFILE, "Default"))):
            pth = cookie_path(d); t = tempfile.mkdtemp(); c2 = os.path.join(t, "C"); shutil.copy2(pth, c2)
            c = q3.connect(c2)
            r = c.execute("select count(*), sum(length(encrypted_value)>0), min(substr(hex(encrypted_value),1,6)) from cookies where host_key like ?", (DOMAIN_LIKE,)).fetchone()
            names = [x[0] for x in c.execute("select name from cookies where host_key='.google.com' order by name")]
            log(lab, "google rows", r, "| .google.com names:", ",".join(names)[:400], "| version", db_version(c2))
            c.close(); shutil.rmtree(t, ignore_errors=True)
        return 0
    if a[0] == "verify":
        return cmd_verify()
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
