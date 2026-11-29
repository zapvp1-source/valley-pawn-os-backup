#!/usr/bin/env python3
"""instock_merge.py <YYYY-MM-DD> -- built 2026-11-24 (Joshua: know every piece of inventory, one update a night).
Combines the five per-store on-shelf lists (Bravo cell instock-all) into ONE company list and publishes it to
Google Drive. All-or-nothing: every store must be present, each file must match Bravo's own row total, and no
store may swing more than 20% from the last published night. Otherwise nothing is published and the last good
list stays in place. Read-only on Bravo data; never posts to Slack."""
import csv, io, json, os, sys, shutil, datetime, re, time
HOME = os.path.expanduser("~")
BR = os.path.join(HOME, "Documents/Claude/Projects/Bravo Data Extraction")
OUT = os.path.join(BR, "output")
STATE = os.path.join(HOME, "Documents/Claude/Projects/Valley Pawn OS/fleet/state/instock")
DRIVE = os.path.join(HOME, "Library/CloudStorage/GoogleDrive-jdavis@fcfpawn.com/My Drive/01 Business/"
                           "Full Circle Finance (Valley Pawn)/08 Reports & Analysis/Inventory - Item Level")
STORES = [("CUL", "Culpeper"), ("HAR", "Harrisonburg"), ("LEX", "Lexington"), ("ROA", "Roanoke"), ("WAY", "Waynesboro")]

def money(s):
    s = (s or "").replace("$", "").replace(",", "").strip()
    neg = s.startswith("(") and s.endswith(")")
    s = s.strip("()")
    try:
        v = float(s)
    except ValueError:
        return ""
    return -v if neg else v

def main():
    d = sys.argv[1]
    day = datetime.date.fromisoformat(d)
    os.makedirs(STATE, exist_ok=True)
    status = {"date": d, "published": False, "stores": {}, "problems": []}
    rows = []
    EXTRA = ["Metal Type/Color", "Metal Purity", "Metal Weight", "Total Jewelry Weight", "Manufacturer", "Model",
             "Serial Number", "Location", "Quality", "Source", "Type", "Last Ticket Number", "Quantity"]
    need = ["Number", "Status", "Category", "Description", "Cost", "Price", "Date"]
    status["detail"] = {}
    for code, name in STORES:
        # 2026-11-28: prefer the detailed pull (cell instock-detail); fall back to the basic one for that store.
        got = None
        for kind in ("instock-detail", "instock-all"):
            p = os.path.join(OUT, f"{d}_{code}_{kind}.tsv")
            if not os.path.isfile(p):
                continue
            meta = {}
            try:
                for ln in open(p + ".meta", encoding="utf-8-sig"):
                    if "=" in ln:
                        k, v = ln.strip().split("=", 1); meta[k] = v
            except OSError:
                pass
            txt = open(p, encoding="utf-8-sig", newline="").read()
            rd = [r for r in csv.reader(io.StringIO(txt), delimiter="\t") if any(c.strip() for c in r)]
            if not rd:
                continue
            hdr = [h.strip() for h in rd[0]]
            if any(h not in hdr for h in need):
                continue
            body = rd[1:]
            exp = int(meta.get("expected", "-1") or -1)
            if exp != len(body) or len(body) in (250, 5000, 20000):
                continue
            got = (kind, hdr, body, txt); break
        if not got:
            status["problems"].append(f"{code}: no complete list"); continue
        kind, hdr, body, txt = got
        status["detail"][code] = (kind == "instock-detail")
        col = {h: i for i, h in enumerate(hdr)}
        def g(r, h):
            i = col.get(h)
            return r[i].strip() if i is not None and i < len(r) else ""
        for r in body:
            dt = g(r, "Date to Inventory") or g(r, "Date"); age = ""; iso = dt
            m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", dt)
            if m:
                dd = datetime.date(int(m[3]), int(m[1]), int(m[2])); iso = dd.isoformat(); age = (day - dd).days
            rows.append([name, code, g(r, "Number"), g(r, "Category"), g(r, "Description")]
                        + [g(r, h) for h in EXTRA]
                        + [money(g(r, "Cost")), money(g(r, "Price")), iso, age, g(r, "Status")])
        status["stores"][code] = len(body)
        # the Bravo Warehouse loader reads <date>_<ST>_instock-all.tsv; keep that file present when only detail was pulled
        basic = os.path.join(OUT, f"{d}_{code}_instock-all.tsv")
        if kind == "instock-detail" and not os.path.isfile(basic):
            with open(basic, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f, delimiter="\t", lineterminator="\r\n"); w.writerow(need)
                for r in body: w.writerow([g(r, h) for h in need])
            open(basic + ".meta", "w").write(f"expected={len(body)}\r\ncaptured={len(body)}\r\nmethod=from-instock-detail\r\n")
    prev = {}
    try:
        prev = json.load(open(os.path.join(STATE, "last_published.json"))).get("stores", {})
    except (OSError, ValueError):
        pass
    for code, n in status["stores"].items():
        if prev.get(code) and abs(n - prev[code]) > 0.20 * prev[code]:
            status["problems"].append(f"{code}: {n} items vs {prev[code]} last published (over 20% change)")
    if len(status["stores"]) == len(STORES) and not status["problems"]:
        head = ["Store", "Store Code", "Item Number", "Category", "Description"] + EXTRA + ["Cost", "Price", "In Inventory Since", "Days On Shelf", "Status"]
        local = os.path.join(OUT, f"{d}_ALL_instock.csv")
        with open(local, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f); w.writerow(head); w.writerows(rows)
        # 2026-11-27: Google Drive's sync can hold a file for a moment ("Resource deadlock avoided"), which killed
        # the publish three nights running. Every Drive write now goes to a fresh temp name, is renamed into place,
        # and is retried; the dated copy and the note are extras that can never block the main list.
        def put(src_bytes, dest, tries=6):
            import time
            last = None
            for i in range(tries):
                tmp = dest + f".tmp{os.getpid()}_{i}"
                try:
                    with open(tmp, "wb") as f:
                        f.write(src_bytes)
                    os.replace(tmp, dest)
                    return True
                except OSError as e:
                    last = e
                    try: os.remove(tmp)
                    except OSError: pass
                    time.sleep(20)
            status.setdefault("notes", []).append(f"could not write {os.path.basename(dest)}: {last}")
            return False
        data = open(local, "rb").read()
        try: os.makedirs(os.path.join(DRIVE, "History"), exist_ok=True)
        except OSError: pass
        if not put(data, os.path.join(DRIVE, "Valley Pawn In-Stock Inventory (latest).csv")):
            status["problems"].append("Drive would not accept the list")
            json.dump(status, open(os.path.join(STATE, f"status_{d}.json"), "w"), indent=1)
            json.dump(status, open(os.path.join(STATE, "status_latest.json"), "w"), indent=1)
            print(json.dumps(status)); return 1
        put(data, os.path.join(DRIVE, "History", f"Valley Pawn In-Stock Inventory {d}.csv"), tries=2)
        note = (f"In-stock list as of close of business {d}. {len(rows)} items. "
                + ", ".join(f"{c} {n}" for c, n in status["stores"].items()) + "\n").encode()
        put(note, os.path.join(DRIVE, "As Of.txt"), tries=2)
        status["published"] = True; status["total"] = len(rows)
        json.dump(status, open(os.path.join(STATE, "last_published.json"), "w"), indent=1)
    json.dump(status, open(os.path.join(STATE, f"status_{d}.json"), "w"), indent=1)
    json.dump(status, open(os.path.join(STATE, "status_latest.json"), "w"), indent=1)
    print(json.dumps(status))
    return 0 if status["published"] else 1

if __name__ == "__main__":
    sys.exit(main())
