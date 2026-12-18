#!/usr/bin/env python3
"""Shadow adapter: rebuild <date>_<STORE>_jewelry-case-counts.csv from the nightly in-stock list (M1).
Read-only on the pipeline. Writes only to one_click/shadow/. Category rules proven 2026-12-04 (LEX/CUL/WAY 12/03 exact)."""
import csv, re, os, sys, glob, json
from oc_read import read_rows
OUT = os.path.join(os.path.dirname(__file__), "..", "shadow")
SRC = os.path.join(os.path.dirname(__file__), "..", "..", "..", "Bravo Data Extraction", "output")
def bucket(cat):
    """Mirrors the 8 'Claude Jewelry Audit - X' saved reports, solved from 10 days of live counts (2026-12-04)."""
    c = cat
    if c in ("Bracelet", "Pin/Brooch"): return None          # generic categories the audit reports leave out
    if re.search(r"\bRing\b|Wedding Band|Wedding Set", c) and "Watch" not in c: return "Rings"
    if re.match(r"(Lady's|Gent's|Unisex) .*(Solitaire|Cluster)$", c): return "Rings"
    if "Bracelet" in c: return "Bracelets"                    # charm bracelets count here, not under Charms
    if "Pendant" in c: return "Pendants"
    if c.endswith("Charm"): return "Charms"
    if "Brooch" in c: return "Brooches"
    if c.endswith("Earrings"): return "Earrings"             # singular "Earring" is not in the audit report
    if re.search(r"\bChain\b", c) and "saw" not in c.lower(): return "Chains"
    if "Necklace" in c or "Rosary" in c: return "Necklaces"
    return None
KNOWN = set(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "known_categories.json"))))
JEWELISH = re.compile(r"Gold|Silver|Platinum|Diamond|Stone|Pearl|Lady's|Gent's|Unisex|Jewel|Ring|Chain|Necklace|Bracelet|Pendant|Charm|Brooch|Earring")
NEWCATS = {}
ORDER = ["Rings","Bracelets","Pendants","Charms","Brooches","Earrings","Chains","Necklaces"]
def find_src(store, d):
    for kind in ("instock-detail.tsv", "instock-all.tsv"):
        p = os.path.join(SRC, f"{d}_{store}_{kind}")
        rows = read_rows(p)
        if rows: return rows          # a store always has stock; 0 rows = bad file, not an empty store
    return None
def build(store, d):
    rows = find_src(store, d)
    out = os.path.join(OUT, f"{d}_{store}_jewelry-case-counts.csv")
    if not rows:
        if os.path.exists(out): os.replace(out, out + ".bad")   # never leave a shadow built from a bad input
        return None
    n = {k: 0 for k in ORDER}
    for row in rows:
        if row.get("Status", "INVENTORY") != "INVENTORY": continue
        cat = row.get("Category", "")
        if cat not in KNOWN and JEWELISH.search(cat): NEWCATS.setdefault(cat, set()).add(store)
        b = bucket(cat)
        if b: n[b] += int(float(row.get("Quantity") or 1) or 1)
    os.makedirs(OUT, exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["store","category","as_of","count","status"])
        for k in ORDER: w.writerow([store, k, d, n[k], "ok"])
    return out
if __name__ == "__main__":
    for d in sys.argv[1:]:
        for s in ["CUL","HAR","LEX","ROA","WAY"]: print(d, s, build(s, d))
    p = os.path.join(OUT, "..", "compare", "_new_categories.json")
    old = json.load(open(p)) if os.path.exists(p) else {}
    for k, v in NEWCATS.items(): old[k] = sorted(set(old.get(k, [])) | v)
    os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(old, open(p, "w"), indent=1)
