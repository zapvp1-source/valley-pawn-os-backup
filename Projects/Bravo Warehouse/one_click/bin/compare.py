#!/usr/bin/env python3
"""Compare live pipeline files with their shadow rebuilds. Usage:
  compare.py <cell> <key cols> <value cols> --from YYYY-MM-DD [--strict] [--live-before HH]
Every LIVE store-day on/after --from is scored: match / DIFF / no-shadow (the one-click side produced nothing usable -
counts against the workflow) . --live-before HH (ET): a live file written at or after that hour was pulled after staff
started work and is "late-live" = not comparable (ignored). Shadow files with no live file = no-live-file (ignored).
Writes one_click/compare/<cell>.json. Never touches live files."""
import csv, os, sys, json, glob, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
LIVE = os.path.join(HERE, "..", "..", "..", "Bravo Data Extraction", "output")
SHADOW = os.path.join(HERE, "..", "shadow"); CMP = os.path.join(HERE, "..", "compare")
def opt(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default
def load(p, keys, vals):
    d = {}
    with open(p, encoding="utf-8-sig", errors="replace") as fh:
        for r in csv.DictReader(fh):
            d[tuple(r[k] for k in keys)] = tuple(r.get(v, "") for v in vals)
    return d
def main():
    cell, keys, vals = sys.argv[1], sys.argv[2].split(","), sys.argv[3].split(",")
    start = opt("--from", "0000"); lb = opt("--live-before"); strict = "--strict" in sys.argv
    names = {os.path.basename(p) for p in glob.glob(os.path.join(SHADOW, f"*_{cell}.csv"))}
    names |= {os.path.basename(p) for p in glob.glob(os.path.join(LIVE, f"20??-??-??_???_{cell}.csv"))}
    res = {}
    for name in sorted(n for n in names if n[:10] >= start):
        lp, sp = os.path.join(LIVE, name), os.path.join(SHADOW, name)
        if not os.path.exists(lp): res[name] = {"verdict": "no-live-file"}; continue
        if lb:
            h = (dt.datetime.utcfromtimestamp(os.path.getmtime(lp)) - dt.timedelta(hours=5))
            if h.strftime("%Y-%m-%d") != name[:10] or h.hour >= int(lb):
                res[name] = {"verdict": "late-live", "live_written_et": h.strftime("%Y-%m-%d %H:%M")}; continue
        if not os.path.exists(sp): res[name] = {"verdict": "no-shadow"}; continue
        L, S = load(lp, keys, vals), load(sp, keys, vals)
        live_errors = [] if strict else [k for k, v in L.items() if any(x == "" for x in v)]
        diffs = {"|".join(k): {"live": L.get(k), "shadow": S.get(k)} for k in set(L) | set(S)
                 if k not in live_errors and L.get(k) != S.get(k)}
        res[name] = {"verdict": "match" if not diffs else "DIFF", "diffs": diffs,
                     "live_gaps_filled_by_shadow": ["|".join(k) for k in live_errors]}
    os.makedirs(CMP, exist_ok=True); json.dump(res, open(os.path.join(CMP, f"{cell}.json"), "w"), indent=1)
    c = {}
    for v in res.values(): c[v["verdict"]] = c.get(v["verdict"], 0) + 1
    print(cell, c)
main()
