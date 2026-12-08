#!/usr/bin/env python3
"""Shadow adapter: rebuild <date>_<STORE>_items-to-price.csv from the one-click unpriced pull
(<date>_<STORE>_oneclick-unpriced.tsv, saved report "Claude OneClick Unpriced"). Read-only on the pipeline; writes only
to one_click/shadow/. Column mapping proven 2026-12-07 (WAY: every shared item identical on all 8 columns)."""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "shadow"); SRC = os.path.join(HERE, "..", "..", "..", "Bravo Data Extraction", "output")
COLS = ["Number", "Status", "Category", "Type", "Description", "Location", "Cost", "Date"]
def build(store, d):
    src = os.path.join(SRC, f"{d}_{store}_oneclick-unpriced.tsv")
    if not os.path.exists(src): return None
    with open(src, encoding="utf-8-sig", errors="replace") as fh: rows = list(csv.DictReader(fh, delimiter="\t"))
    os.makedirs(OUT, exist_ok=True); out = os.path.join(OUT, f"{d}_{store}_items-to-price.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(COLS)
        for r in rows: w.writerow([r.get(c, "") for c in COLS])
    return out
if __name__ == "__main__":
    for d in sys.argv[1:]:
        for s in ["CUL", "HAR", "LEX", "ROA", "WAY"]: print(d, s, build(s, d))
