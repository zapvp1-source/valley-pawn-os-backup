#!/usr/bin/env python3
"""
harwed_brevo.py — Harrisonburg is open Wednesdays since 2026-11-29 (Joshua): Mon–Fri 10am–6pm, Sat 10am–5pm, closed Sun.
Lexington is unchanged (Mon, Tue, Thu, Fri & Sat 10am–6pm, closed Wed & Sun).

Fixes every UNSENT Brevo email (draft, scheduled/queued, suspended campaigns) and every template.
Never sends, never changes a schedule, never touches a sent campaign. Host only; stdlib. Pattern: bin/waysat5_brevo.py.

New footer: "Culpeper, Harrisonburg, Roanoke & Waynesboro: Mon–Fri 10am–6pm, Sat 10am–5pm.
             Lexington: Mon, Tue, Thu, Fri & Sat 10am–6pm (closed Wed & Sun)."
Harrisonburg store block: "Harrisonburg · Mon–Fri 10am–6pm, Sat 10am–5pm".

  --inspect   read-only: prints what it WOULD change and any leftover old-hours text it can't match.
  --patch     backs up HTML to brevo_backups_2026-12-14_harwed/ first, then PUT + re-GET verify
              (content identical, no old-hours text left, scheduledAt and status unchanged).
"""
import functools, json, os, re, sys, time, urllib.error, urllib.request
print = functools.partial(print, flush=True)
HOME = os.path.expanduser("~")
OS_DIR = os.path.join(HOME, "Documents", "Claude", "Projects", "Valley Pawn OS")
BK = os.path.join(OS_DIR, "brevo_backups_2026-12-14_harwed")
API = "https://api.brevo.com/v3"
KEY = open(os.path.join(HOME, ".config", "valley-pawn", "brevo_api_key")).read().strip()
EDITABLE = ("draft", "queued", "suspended")


def req(method, path, body=None, tries=12):
    data = json.dumps(body).encode() if body is not None else None
    last = None
    for a in range(tries):
        r = urllib.request.Request(API + path, data=data, method=method,
                                   headers={"api-key": KEY, "Content-Type": "application/json", "Accept": "application/json"})
        try:
            with urllib.request.urlopen(r, timeout=60) as resp:
                raw = resp.read()
                return resp.status, (json.loads(raw) if raw.strip() else {})
        except urllib.error.HTTPError as e:
            if e.code == 429:
                reset = e.headers.get("x-sib-ratelimit-reset") or e.headers.get("Retry-After") or ""
                try: wait = min(max(float(reset), 1.0) + 1, 600)
                except ValueError: wait = 5 * (2 ** min(a, 6))
                print(f"  429 — waiting {wait:.0f}s"); time.sleep(wait); continue
            return e.code, e.read().decode(errors="replace")
        except Exception as e:
            last = str(e); time.sleep(3)
    return 599, last or "failed"


DASH = r"(–|&ndash;|&#8211;|-)"
AMP = r"(&amp;|&)"
DOT = r"(&middot;|·|&#183;)"
# footer / hours line
RE_FOOT = re.compile(r"Culpeper,\s*Roanoke\s*" + AMP + r"\s*Waynesboro:(\s*Mon" + DASH + r"Fri\s*10am" + DASH + r"6pm,\s*Sat\s*10am"
                     + DASH + r"5pm\.\s*)Harrisonburg\s*" + AMP + r"\s*Lexington:")
# Harrisonburg store line in the personalized block / directory
RE_BLOCK = re.compile(r"(Harrisonburg(?:,\s*VA\s*\d{5})?\s*" + DOT + r"\s*)Mon,\s*Tue,\s*Thu,\s*Fri\s*" + AMP + r"\s*Sat\s*10am" + DASH + r"6pm")
RESIDUAL = [r"Harrisonburg\s*(?:&amp;|&|and)\s*Lexington",
            r"Harrisonburg[^<]{0,60}(?:&middot;|·|&#183;)\s*Mon,\s*Tue,\s*Thu",
            r"Harrisonburg[^<]{0,80}closed\s*Wed"]


def patch_html(h):
    n = {}
    h, n["footer"] = RE_FOOT.subn(lambda m: f"Culpeper, Harrisonburg, Roanoke {m.group(1)} Waynesboro:{m.group(2)}Lexington:", h)

    def blk(m):
        d = m.groups()[-1]   # the dash style this email already uses
        return f"{m.group(1)}Mon{d}Fri 10am{d}6pm, Sat 10am{d}5pm"
    h, n["har_block"] = RE_BLOCK.subn(blk, h)
    return h, {k: v for k, v in n.items() if v}


def residuals(h):
    no_c = re.sub(r"<!--.*?-->", "", h, flags=re.S)
    return [re.sub(r"\s+", " ", no_c[max(0, m.start() - 70):m.end() + 50]) for p in RESIDUAL for m in re.finditer(p, no_c, re.I)]


def paged(path, key):
    out, off = [], 0
    while True:
        sep = "&" if "?" in path else "?"
        st, r = req("GET", f"{path}{sep}limit=100&offset={off}")
        if st != 200: print("list error", path, st, str(r)[:200]); break
        xs = r.get(key, []) or []; out += xs
        if len(xs) < 100: break
        off += 100
    return out


def run(write):
    os.makedirs(BK, exist_ok=True)
    log, problems = [], []
    targets = [("T", t["id"], t.get("name"), None) for t in paged("/smtp/templates", "templates")]
    for s in EDITABLE:
        for c in paged(f"/emailCampaigns?status={s}&excludeHtmlContent=true", "campaigns"):
            targets.append(("C", c["id"], c.get("name"), s))
    print(f"{len(targets)} templates + unsent campaigns to check")
    for kind, oid, name, status in targets:
        path = f"/smtp/templates/{oid}" if kind == "T" else f"/emailCampaigns/{oid}"
        st, full = req("GET", path)
        if st != 200: print(f"{kind}{oid} GET FAILED {st}"); problems.append(f"{kind}{oid} get"); continue
        h = full.get("htmlContent", "") or ""
        h2, n = patch_html(h)
        if not n:
            res = residuals(h)
            if res:
                print(f"{kind}{oid} '{name}' NO PATTERN MATCH but old text: {res[:2]}"); problems.append(f"{kind}{oid} residual")
            continue
        print(f"{kind}{oid} '{name}' [{status or 'template'}] change {n}")
        if not write:
            left = residuals(h2)
            if left: print(f"   would still leave: {left[:2]}")
            continue
        bp = os.path.join(BK, f"{kind}{oid}.orig.html")
        if not os.path.exists(bp): open(bp, "w").write(h)
        before = (full.get("scheduledAt"), full.get("status"))
        pst, r = req("PUT", path, {"htmlContent": h2})
        gst, chk = req("GET", path)
        h3 = chk.get("htmlContent", "") if gst == 200 else ""
        after = (chk.get("scheduledAt"), chk.get("status"))
        res = residuals(h3)
        ok = pst in (200, 204) and h3 == h2 and not res and (kind == "T" or after == before)
        open(os.path.join(BK, f"{kind}{oid}.new.html"), "w").write(h3)
        print(f"   PUT {pst} -> {'OK' if ok else 'FAIL ' + str(r)[:150]} sched {before} -> {after} residuals={res[:2]}")
        if not ok: problems.append(f"{kind}{oid} verify")
        log.append({"kind": kind, "id": oid, "name": name, "status": status, "put": pst, "changes": n,
                    "verified": ok, "sched_before": before, "sched_after": after, "residuals": res})
    if write:
        json.dump(log, open(os.path.join(BK, "patch_log.json"), "w"), indent=1)
    print("PROBLEMS:", problems or "none")
    print("DONE", "patch" if write else "inspect")


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--inspect" in a: run(False)
    elif "--patch" in a: run(True)
    else: sys.exit(__doc__)
