#!/usr/bin/env python3
"""vortex_shop.py — Shop in Store website items, from Vortex > Forms > Shop in Store (built 2026-12-19, Joshua: "build it").

Replaces the parked Slack-photo task shop-in-store-sync. A store sends an in-store item (name, price, photo) from Vortex,
leadership approves it there, and this puts a card on https://thevalleypawn.com/in-store-inventory/ (WP page 867, the
items array between the VP-INSTORE-ITEMS markers). Card only: no WooCommerce product, no online checkout ("Visit <store>").
A card comes down when the store or leadership takes it down in Vortex, when the item leaves Bravo's in-stock list, or
after 45 days. Called by vortex_live.py every 10 minutes (8 AM-9 PM).

LIVE GATE: writes to the website only when fleet/state/native_live/vortex-shop exists. Without it this is a dry run:
it reads the queue and the page and logs what it would do; nothing on the website or in Vortex changes.
Every page write is backed up first (fleet/website_backups/instore_*.json), then verified on the live page; a failed
check puts the previous content back. Never posts to Slack. One FAILURE_LEDGER row after 6 failed runs in a row.
"""
import base64, csv, datetime as dt, glob, json, os, re, subprocess, time, urllib.request

HOME = os.path.expanduser("~")
OS_DIR = os.path.join(HOME, "Documents/Claude/Projects/Valley Pawn OS")
PROJ = os.path.join(HOME, "Documents/Claude/Projects")
STATE = os.path.join(OS_DIR, "fleet/state/vortex/shop_state.json")
GATE = os.path.join(OS_DIR, "fleet/state/native_live/vortex-shop")
BACKUP = os.path.join(OS_DIR, "fleet/website_backups")
LEDGER = os.path.join(OS_DIR, "fleet/FAILURE_LEDGER.md")
CREDS = os.path.join(PROJ, "Website/shop-build/.wp_app_credentials")
OUT = os.path.join(PROJ, "Bravo Data Extraction/output")
SITE, PAGE, VORTEX = "https://thevalleypawn.com", 867, "https://vortex-wq2.pages.dev"
NAMES = {"CUL": "Culpeper", "HAR": "Harrisonburg", "LEX": "Lexington", "ROA": "Roanoke", "WAY": "Waynesboro"}
SEG = re.compile(r"(/\* VP-INSTORE-ITEMS-START \*/var items=)(\[.*?\])(;/\* VP-INSTORE-ITEMS-END \*/)", re.S)
WEAPON = re.compile(r"\b(gun|firearm|rifle|pistol|shotgun|revolver|ammo|ammunition|handgun|glock|ar-15|ak-47|suppressor|silencer)\b", re.I)
MAX_DAYS = 45


def _auth():
    kv = dict(l.strip().split("=", 1) for l in open(CREDS) if "=" in l)
    return "Basic " + base64.b64encode(("%s:%s" % (kv["WP_USER"].strip().strip('"'), kv["WP_APP_PASSWORD"].strip().strip('"'))).encode()).decode()


def wp(path, payload=None, method="GET", raw=None, headers=None):
    h = {"Authorization": _auth(), "User-Agent": "ValleyPawnOps/1.0"}
    data = raw
    if payload is not None:
        data, h["Content-Type"] = json.dumps(payload).encode(), "application/json"
    h.update(headers or {})
    req = urllib.request.Request(SITE + "/wp-json/wp/v2" + path, data=data, method=method, headers=h)
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def photo(fid, sec):
    """One photo out of Vortex (machine login). The secret goes in on stdin, never on the command line."""
    r = subprocess.run(["/usr/bin/curl", "-sS", "--fail", "-m", "90", "-K", "-", "%s/api/files/%s" % (VORTEX, fid)],
                       input='header = "Authorization: Bearer %s"\n' % sec, capture_output=True)
    if r.returncode != 0 or len(r.stdout) < 500:
        raise RuntimeError("photo %s could not be read" % fid)
    return r.stdout


def price(p):
    p = float(p)
    return "$" + ("{:,.0f}".format(p) if abs(p - round(p)) < 0.005 else "{:,.2f}".format(p))


def in_stock(store):
    """(file day, set of item numbers) from the newest in-stock pull, or (None, None)."""
    fs = glob.glob(os.path.join(OUT, "????-??-??_%s_instock-all.tsv" % store))
    if not fs:
        return None, None
    q = max(fs, key=lambda x: (os.path.basename(x)[:10], os.path.getmtime(x)))
    for k in range(4):
        try:
            with open(q, newline="", encoding="utf-8-sig", errors="replace") as f:
                return os.path.basename(q)[:10], {(r.get("Number") or "").strip().upper() for r in csv.DictReader(f, delimiter="\t")
                                                  if (r.get("Status") or "").strip().upper() == "INVENTORY"}
        except OSError:
            if k == 0 and os.path.exists("/usr/bin/brctl"):
                subprocess.run(["/usr/bin/brctl", "download", q], capture_output=True, timeout=30)
            time.sleep(3)
    return None, None


def run(vx, sec, log, force_dry=False):
    live = os.path.exists(GATE) and not force_dry
    st = json.load(open(STATE)) if os.path.exists(STATE) else {"cards": {}, "fails": 0}
    cards = st.setdefault("cards", {})          # Vortex entry id -> {"k", "store", "added", "t"}
    try:
        q = [e for e in vx("GET", "/api/machine/queue", sec=sec).get("entries", []) if e.get("kind") == "webitem"]
        add = [e for e in q if e["status"] == "approved"]
        drop = {e["id"]: "taken down in Vortex" for e in q if e["status"] == "remove"}
        today = dt.date.today()
        stock = {}
        for eid, c in cards.items():             # sold in Bravo, or 45 days old
            if eid in drop:
                continue
            if (today - dt.date.fromisoformat(c["added"])).days > MAX_DAYS:
                drop[eid] = "45 days on the website"
                continue
            if c["store"] not in stock:
                stock[c["store"]] = in_stock(c["store"])
            day, nums = stock[c["store"]]
            if nums and c.get("k") and day > c["added"] and c["k"].upper() not in nums:
                drop[eid] = "sold or out of stock in Bravo"
        if not add and not drop:
            st["fails"] = 0
            json.dump(st, open(STATE, "w"))
            return 0
        page = wp("/pages/%d?context=edit&_fields=content" % PAGE)
        raw = page["content"]["raw"]
        m = SEG.findall(raw)
        if len(m) != 1:
            raise RuntimeError("the Shop in Store page has %d item lists, expected 1" % len(m))
        items = json.loads(m[0][1])
        declined, new_titles, done_add = [], [], []
        for e in add:
            D = e["data"]
            title = re.sub(r"\s+", " ", str(D.get("title") or "")).strip()[:90]
            if WEAPON.search(title + " " + str(D.get("desc") or "")):
                declined.append((e["id"], "Firearms and ammunition are not listed on the website."))
                continue
            if any(it.get("vx") == e["id"] for it in items):
                done_add.append(e)
                continue
            img = ""
            if live:
                fid = (D.get("photos") or [None])[0]
                if fid:
                    name = "instore-%s-%s.jpg" % (e["store"].lower(), re.sub(r"[^A-Za-z0-9]+", "-", str(D.get("item_no") or e["id"]))[:30])
                    med = wp("/media", raw=photo(fid, sec), method="POST",
                             headers={"Content-Type": "image/jpeg", "Content-Disposition": 'attachment; filename="%s"' % name})
                    img = med.get("source_url") or ""
                    wp("/media/%d" % med["id"], {"alt_text": title}, "POST")
            items.append({"t": title, "p": price(D.get("price")), "img": img, "s": NAMES[e["store"]], "k": str(D.get("item_no") or ""),
                          "deal": 1 if D.get("deal") else 0, "d": today.isoformat(), "pid": 0, "u": "", "vx": e["id"]})
            new_titles.append(title)
            done_add.append(e)
        before = len(items)
        items = [it for it in items if it.get("vx") not in drop]
        log("shop in store:", "LIVE" if live else "DRY RUN", "| add", len(new_titles), new_titles, "| take down", len(drop), "| declined", len(declined))
        if not live:
            return 0
        if new_titles or len(items) != before:
            os.makedirs(BACKUP, exist_ok=True)
            json.dump({"raw": raw}, open(os.path.join(BACKUP, "instore_%s.json" % dt.datetime.now().strftime("%Y%m%d-%H%M%S")), "w"))
            js = json.dumps(items, separators=(",", ":")).replace("</", "<\\/")
            new_raw = SEG.sub(lambda mm: mm.group(1) + js + mm.group(3), raw)
            wp("/pages/%d" % PAGE, {"content": new_raw}, "POST")
            html = urllib.request.urlopen(urllib.request.Request(SITE + "/in-store-inventory/?v=%d" % time.time(), headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read().decode("utf-8", "replace")
            mm = SEG.findall(html)
            ok = len(mm) == 1 and len(json.loads(mm[0][1])) == len(items)
            if not ok:
                wp("/pages/%d" % PAGE, {"content": raw}, "POST")
                raise RuntimeError("the live page did not show the change; the previous page was put back")
        url = SITE + "/in-store-inventory/"
        for e in done_add:
            vx("POST", "/api/machine/update", {"id": e["id"], "status": "live", "data": {"url": url, "live_at": dt.datetime.now().isoformat(timespec="seconds")}}, sec=sec)
            cards[e["id"]] = {"k": str(e["data"].get("item_no") or ""), "store": e["store"], "added": today.isoformat(), "t": e["data"].get("title")}
        for eid, why in drop.items():
            vx("POST", "/api/machine/update", {"id": eid, "status": "removed", "data": {"removed_why": why}}, sec=sec)
            cards.pop(eid, None)
        for eid, why in declined:
            vx("POST", "/api/machine/update", {"id": eid, "status": "declined", "data": {"removed_why": why}}, sec=sec)
        st["fails"], st["ledgered"], st["last_ok"] = 0, False, dt.datetime.now().isoformat(timespec="seconds")
    except Exception as ex:
        st["fails"] = st.get("fails", 0) + 1
        st["last_error"] = str(ex)[:300]
        log("shop in store failed:", type(ex).__name__, str(ex)[:200])
        if st["fails"] >= 6 and not st.get("ledgered"):
            with open(LEDGER, "a") as f:
                f.write("| %s (native) | vortex-shop | Shop in Store items from Vortex are not reaching the website (%s) | NEEDS_HUMAN: no | OPEN |\n"
                        % (dt.datetime.now().strftime("%Y-%m-%d %H:%M"), str(ex)[:120]))
            st["ledgered"] = True
    json.dump(st, open(STATE, "w"))
    return 0
