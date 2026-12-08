#!/usr/bin/env python3
"""Compare a live pipeline file with its shadow rebuild. Usage: compare.py <cell> <key cols> <value cols> [dates...]
Writes one_click/compare/<cell>.json (per store-day verdict) and prints a summary. Never touches live files."""
import csv, os, sys, json, glob, re
HERE = os.path.dirname(__file__)
LIVE = os.path.join(HERE, "..", "..", "..", "Bravo Data Extraction", "output")
SHADOW = os.path.join(HERE, "..", "shadow"); CMP = os.path.join(HERE, "..", "compare")
def load(p, keys, vals):
    d = {}
    with open(p, encoding="utf-8-sig", errors="replace") as fh:
        for r in csv.DictReader(fh):
            d[tuple(r[k] for k in keys)] = tuple(r.get(v, "") for v in vals)
    return d
def main():
    cell, keys, vals = sys.argv[1], sys.argv[2].split(","), sys.argv[3].split(",")
    res = {}
    for sp in sorted(glob.glob(os.path.join(SHADOW, f"*_{cell}.csv"))):
        name = os.path.basename(sp); lp = os.path.join(LIVE, name)
        if not os.path.exists(lp): res[name] = {"verdict": "no-live-file"}; continue
        L, S = load(lp, keys, vals), load(sp, keys, vals)
        # default: a blank live value = the live pull failed for that cell (jewelry counts). --strict: blanks are real data.
        live_errors = [] if "--strict" in sys.argv else [k for k, v in L.items() if any(x == "" for x in v)]
        diffs = {"|".join(k): {"live": L.get(k), "shadow": S.get(k)} for k in set(L) | set(S)
                 if k not in live_errors and L.get(k) != S.get(k)}
        verdict = "match" if not diffs else "DIFF"
        res[name] = {"verdict": verdict, "diffs": diffs, "live_gaps_filled_by_shadow": ["|".join(k) for k in live_errors]}
    os.makedirs(CMP, exist_ok=True)
    json.dump(res, open(os.path.join(CMP, f"{cell}.json"), "w"), indent=1)
    tot = len(res); m = sum(1 for v in res.values() if v["verdict"] == "match")
    nl = sum(1 for v in res.values() if v["verdict"] == "no-live-file")
    print(f"{cell}: {m}/{tot-nl} store-days match ({nl} with no live file)")
    for n, v in res.items():
        if v["verdict"] == "DIFF": print("  DIFF", n, json.dumps(v["diffs"])[:300])
main()
