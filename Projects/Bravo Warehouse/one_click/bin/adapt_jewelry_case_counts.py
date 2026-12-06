#!/usr/bin/env python3
"""Shadow adapter: rebuild <date>_<STORE>_jewelry-case-counts.csv from the nightly in-stock list (M1).
Read-only on the pipeline. Writes only to one_click/shadow/. Category rules proven 2026-12-04 (LEX/CUL/WAY 12/03 exact)."""
import csv, re, os, sys, glob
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
ORDER = ["Rings","Bracelets","Pendants","Charms","Brooches","Earrings","Chains","Necklaces"]
def find_src(store, d):
    for kind in ("instock-detail.tsv", "instock-all.tsv"):
        p = os.path.join(SRC, f"{d}_{store}_{kind}")
        if os.path.exists(p) and os.path.getsize(p) > 1000: return p
    return None
def build(store, d):
    src = find_src(store, d)
    if not src: return None
    n = {k: 0 for k in ORDER}
    with open(src, encoding="utf-8-sig", errors="replace") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            if row.get("Status", "INVENTORY") != "INVENTORY": continue
            b = bucket(row.get("Category", ""))
            if b: n[b] += int(float(row.get("Quantity") or 1) or 1)
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, f"{d}_{store}_jewelry-case-counts.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["store","category","as_of","count","status"])
        for k in ORDER: w.writerow([store, k, d, n[k], "ok"])
    return out
if __name__ == "__main__":
    for d in sys.argv[1:]:
        for s in ["CUL","HAR","LEX","ROA","WAY"]: print(d, s, build(s, d))
