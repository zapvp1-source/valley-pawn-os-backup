#!/usr/bin/env python3
"""Store transaction volume for the yearly supply order (2026-12-17, read-only on Bravo exports).
Dec 2025 - Nov 2026 from Bravo Data Extraction/output monthly sold-inventory / loans-written / buys-written."""
import csv, glob, re, collections, json, os
B = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "Bravo Data Extraction", "output")
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "purchasing", "annual_2027", "store_volume.json")
S = {"CUL": "Culpeper", "WAY": "Waynesboro", "HAR": "Harrisonburg", "LEX": "Lexington", "ROA": "Roanoke"}
months = ["2025-12"] + ["2026-%02d" % m for m in range(1, 12)]
JEW = ("gold", "ring", "chain", "pendant", "bracelet", "earring", "necklace", "diamond", "silver", "jewel", "watch")
res = {}
for code, name in S.items():
    d = collections.Counter()
    for i, m in enumerate(months):
        late = i >= 6
        f = sorted(glob.glob(os.path.join(B, "%s-*_%s_sold-inventory.csv" % (m, code))))[-1]; sec = None
        for r in csv.reader(open(f, encoding="utf-8-sig", errors="replace")):
            if not r: continue
            if len([c for c in r if c]) == 1 and not re.match(r"\d+/", r[0]): sec = r[0]; continue
            if re.match(r"\d+/\d+/\d{4}$", r[0]) and len(r) >= 10:
                d["items_sold"] += 1
                if r[9].strip().lower() == "ebay":
                    d["ebay"] += 1; d["ebay_last6"] += late
                if sec and "jewel" in sec.lower():
                    d["jewelry_sold"] += 1
                    if re.search(r"\bRING\b|WEDDING|BAND|SOLITAIRE", r[2].upper()): d["rings_sold"] += 1
        for kind in ("loans-written", "buys-written"):
            f = sorted(glob.glob(os.path.join(B, "%s-*_%s_%s.csv" % (m, code, kind))))[-1]; t = set()
            for r in csv.reader(open(f, encoding="utf-8-sig", errors="replace")):
                if r and re.match(r"[A-Z]{2}-", r[0]):
                    t.add(r[0]); d["items_in"] += 1
                    c = r[1].lower()
                    if any(k in c for k in JEW) and "coin" not in c: d["jewelry_in"] += 1
            d[kind.split("-")[0] + "_tickets"] += len(t)
    d["transactions"] = d["items_sold"] + d["loans_tickets"] + d["buys_tickets"]
    res[name] = dict(d)
json.dump(res, open(OUT, "w"), indent=1)
for k, v in res.items(): print(k, v)
