#!/usr/bin/env python3
"""eBay markdown engine: add the precious-metal skip (fleet intake 2026-12-11).

eBay hard rule (2026-09-17): never reprice gold, silver, platinum, bullion or coins at any age.
The monthly engine (~/ebay_markdown_engine.py, run on the 1st at 06:00) had no such filter and
cut a 14K gold charm and a sterling silver medal on 12/1. This installer patches the engine
in place (backup first), idempotently, and can dry-run every store afterwards.

Usage (host queue):
  python3 ebay_metal_skip_install.py --check      # show what would change, write nothing
  python3 ebay_metal_skip_install.py --apply      # backup + patch + compile check
  python3 ebay_metal_skip_install.py --dryrun     # engine dry run (no --apply) for all 5 stores
Flags can be combined: --apply --dryrun
"""
import os, sys, shutil, subprocess, py_compile, tempfile, datetime

ENGINE = os.environ.get("VP_EBAY_ENGINE_TEST") or os.path.expanduser("~/ebay_markdown_engine.py")
MARK = "# METAL-SKIP v1 (fleet 2026-12-11)"
STORES = ["Roanoke", "Culpeper", "Harrisonburg", "Lexington", "Waynesboro"]

A1_OLD = '''            out.append({"id":it.findtext(f"{{{NS}}}ItemID"),"title":(it.findtext(f"{{{NS}}}Title") or "")[:55],'''
A1_NEW = '''            out.append({"id":it.findtext(f"{{{NS}}}ItemID"),"title":(it.findtext(f"{{{NS}}}Title") or "")[:55],
                        "full":(it.findtext(f"{{{NS}}}Title") or ""),
                        "cat":(it.findtext(f".//{{{NS}}}PrimaryCategory/{{{NS}}}CategoryName") or "")+" "+(it.findtext(f".//{{{NS}}}PrimaryCategory/{{{NS}}}CategoryID") or ""),'''

A2_OLD = '''MIN_DAYS_BETWEEN_CUTS=25             # a re-run or catch-up can never double-cut inside a month
'''
A2_NEW = A2_OLD + '''
''' + MARK + '''
# eBay hard rule 2026-09-17: never reprice precious metal (gold, silver, platinum, bullion, coins)
# at any age; the counter already prices it at melt. Skipping is the safe side: an item wrongly
# skipped just keeps its price; an item wrongly cut loses money.
import re as _re
_METAL_RE = _re.compile(
    r"(?<![0-9])(?:10|14|18|22|24)\\s?k(?:t|arat)?\\b|\\bkarats?\\b|\\bgold\\b|\\bsilver\\b|\\bsterling\\b"
    r"|\\b925\\b|\\.925|\\bplatinum\\b|\\bpalladium\\b|\\bbullion\\b|\\bcoins?\\b|\\bdwt\\b|\\btroy\\b"
    r"|\\bmorgan\\b|\\bkrugerrand\\b|\\beagle\\s+1\\s?oz|\\b1\\s?oz\\b|\\bpcgs\\b|\\bngc\\b"
    r"|\\bmint\\s+sets?\\b|\\bproof\\s+sets?\\b|\\bslabbed\\b|\\buncirculated\\b|\\bicg\\b|\\banacs\\b",  # v2
    _re.I)
_METAL_CATS = ("coin", "bullion", "paper money", "fine jewelry", "11116", "39482")
def is_metal(it):
    t = (it.get("full") or it.get("title") or "")
    c = (it.get("cat") or "").lower()
    return bool(_METAL_RE.search(t)) or any(k in c for k in _METAL_CATS)
'''

A3_OLD = '''        if it["age"] < AGED_DAYS: continue
'''
A3_NEW = '''        if it["age"] < AGED_DAYS: continue
        if is_metal(it):                                       # precious-metal hard rule
            print(f"  SKIP-METAL {it['id']} | {it['age']}d | ${it['price']:.2f} | {it['title']}")
            continue
'''


V1_LINE = '''    r"|\\bmorgan\\b|\\bkrugerrand\\b|\\beagle\\s+1\\s?oz|\\b1\\s?oz\\b|\\bpcgs\\b|\\bngc\\b",
'''
V2_ADD = '''    r"|\\bmint\\s+sets?\\b|\\bproof\\s+sets?\\b|\\bslabbed\\b|\\buncirculated\\b|\\bicg\\b|\\banacs\\b",  # v2
'''


def patched_text(src):
    if MARK in src:
        if "# v2" in src:
            return None, "already patched (v2)"
        if src.count(V1_LINE) != 1:
            return None, "v1 present but regex line not found - not upgrading"
        return src.replace(V1_LINE, V1_LINE[:-2] + "\n" + V2_ADD), "upgrade v1->v2"
    for name, old in (("A1", A1_OLD), ("A2", A2_OLD), ("A3", A3_OLD)):
        n = src.count(old)
        if n != 1:
            return None, f"anchor {name} found {n} times (need exactly 1) - engine changed, not patching"
    out = src.replace(A1_OLD, A1_NEW).replace(A2_OLD, A2_NEW).replace(A3_OLD, A3_NEW)
    return out, "ok"


def selftest():
    ns = {}
    exec(compile(A2_NEW.replace(A2_OLD, ""), "metal", "exec"), ns)
    f = ns["is_metal"]
    must = ["Mariners Anchor Charm14K 2 Tone Gold 2.1dwt",
            "1989 VMI VIRGINIA MILITARY INSTITUTE STERLING SILVER MEDAL",
            "1 oz American Silver Eagle", "10k yellow ring size 7", ".925 bracelet",
            "1921 Morgan Dollar", "Platinum band 950", "ICG Gem Unc Uncirculated Mint Set Denver Token Slabbed"]
    mustnot = ["Gigastone 512GB A1 Gaming Plus 4k Video Recording Micro",
               "DEWALT DWD115 3/8 in Corded Drill Keyless Chuck 8A Yellow",
               "Matco Tools 30pc 1/2\" Dr Metric 6pt ADV Standard/Deep",
               "Nintendo Switch OLED Handheld HAC-016 w/ Dock"]
    bad = [t for t in must if not f({"full": t})] + [t for t in mustnot if f({"full": t})]
    print("selftest:", "PASS" if not bad else f"FAIL {bad}")
    return not bad


def main():
    args = sys.argv[1:]
    if not selftest():
        sys.exit(3)
    if not os.path.exists(ENGINE):
        print("engine missing:", ENGINE); sys.exit(2)
    src = open(ENGINE, encoding="utf-8").read()
    new, why = patched_text(src)
    print("patch:", why)
    if new is not None:
        tmp = tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8")
        tmp.write(new); tmp.close()
        py_compile.compile(tmp.name, doraise=True)
        print("compile: ok")
        if "--apply" in args:
            bak = ENGINE + ".bak-metalskip-" + datetime.date.today().strftime("%Y%m%d")
            if not os.path.exists(bak):
                shutil.copy2(ENGINE, bak)
            print("backup:", bak)
            shutil.copymode(ENGINE, tmp.name)
            shutil.move(tmp.name, ENGINE)
            print("applied:", ENGINE)
        else:
            os.unlink(tmp.name)
            print("check only: nothing written")
    if "--dryrun" in args:
        if MARK not in open(ENGINE, encoding="utf-8").read():
            print("dryrun skipped: engine not patched"); sys.exit(4)
        tot_skip = 0
        for s in STORES:
            print(f"--- {s} (dry run, no changes) ---", flush=True)
            r = subprocess.run(["/usr/bin/python3", ENGINE, s], capture_output=True, text=True, timeout=600)
            out = r.stdout + r.stderr
            tot_skip += out.count("SKIP-METAL")
            print(out.strip()[-4000:], flush=True)
        print(f"TOTAL SKIP-METAL lines: {tot_skip}")


if __name__ == "__main__":
    main()
