#!/usr/bin/env python3
"""real_estate_weekly.py - weekly Real Estate summary email from Goldilocks (built 2026-12-14).

Joshua's request 12/14/26: "a email weekly from goldilocks giving us YOY metrics for the bald rock house and
any other real estate needs dealing with any other rental. A real estate summary if you will."

INPUT   fleet/state/real_estate_weekly/guesty_reservations.json  - written each week by the cloud scheduled task
        "Real Estate Weekly Summary" (it reads Guesty in Joshua's Chrome and drops the raw reservation list here).
        Format: {"pulled_at": ISO, "listing_id": "...", "reservations": [Guesty reservation objects]}
        Life OS/OPEN_ITEMS_REGISTER.md - real-estate rows still open.
OUTPUT  plain-text email via goldilocks_mail.send(); copy saved to fleet/state/real_estate_weekly/last_email.txt
USAGE   real_estate_weekly.py [--send] [--to addr] [--asof YYYY-MM-DD]
        Without --send it only prints. Refuses to send if the Guesty file is older than 36 h (never sends stale data).
"""
import argparse, datetime as dt, json, os, re, sys

HOME = os.path.expanduser("~")
PROJ = os.environ.get("RE_PROJ") or os.path.join(HOME, "Documents/Claude/Projects")
OS_DIR = os.path.join(PROJ, "Valley Pawn OS")
STATE = os.path.join(OS_DIR, "fleet/state/real_estate_weekly")
DATA = os.path.join(STATE, "guesty_reservations.json")
REGISTER = os.path.join(PROJ, "Life OS/OPEN_ITEMS_REGISTER.md")
TO_DEFAULT = "jdavis@fcfpawn.com"
GUESTY_START = dt.date(2025, 8, 1)   # Guesty history for Bald Rock begins here
D = dt.date


def day(s):
    return D.fromisoformat(s[:10])


def nights_table(res):
    """date -> (rent, payout) for every booked night of every confirmed reservation."""
    t = {}
    for r in res:
        if r.get("status") != "confirmed":
            continue
        ci, co = day(r["checkIn"]), day(r["checkOut"])
        n = max((co - ci).days, 1)
        m = r.get("money") or {}
        rent = float(m.get("fareAccommodation") or 0) / n
        pay = float(m.get("hostPayout") or 0) / n
        for i in range(n):
            t[ci + dt.timedelta(days=i)] = (rent, pay, r)
    return t


def window(t, a, b, created_before=None):
    """nights, rent, payout for nights in [a, b); optionally only bookings created before a date."""
    n = rent = pay = 0
    for d0, (r1, p1, r) in t.items():
        if a <= d0 < b:
            if created_before and day(r.get("createdAt") or r["checkIn"]) >= created_before:
                continue
            n += 1; rent += r1; pay += p1
    return n, rent, pay


def pct(a, b):
    if not b:
        return "n/a"
    return f"{(a - b) / b * 100:+.0f}%"


def money(x):
    return f"${x:,.0f}"


def line(label, cur, ly, days):
    n, rent, pay = cur; n2, rent2, pay2 = ly
    occ, occ2 = n / days * 100, n2 / days * 100
    adr = rent / n if n else 0; adr2 = rent2 / n2 if n2 else 0
    return (f"{label}\n"
            f"   Nights {n} vs {n2} LY ({pct(n, n2)})  |  Occupancy {occ:.0f}% vs {occ2:.0f}%\n"
            f"   Rent {money(rent)} vs {money(rent2)} ({pct(rent, rent2)})  |  ADR {money(adr)} vs {money(adr2)}\n"
            f"   Payout {money(pay)} vs {money(pay2)} ({pct(pay, pay2)})")


def open_items(limit=10):
    if not os.path.exists(REGISTER):
        return []
    txt = open(REGISTER, encoding="utf-8").read()
    part = txt.split("## OPEN", 1)[-1].split("## RECENTLY CLOSED", 1)[0]
    rows = []
    for ln in part.splitlines():
        if not ln.startswith("| 20"):
            continue
        cells = [c.strip() for c in ln.strip("|").split("|")]
        if len(cells) < 4 or not re.match(r"^2\b|^2 ", cells[1]) and "Real Estate" not in cells[1]:
            continue
        status = cells[3]
        if not re.search(r"OPEN|awaiting|needs Joshua|SENT|PARTIAL", status, re.I):
            continue
        what = re.sub(r"\*\*", "", cells[2]); what = re.sub(r"\s+", " ", what)
        what = what.split(" … (full text")[0]
        what = (what[:170] + "…") if len(what) > 170 else what
        prop = re.sub(r"^2\s*[—-]\s*", "", cells[1])
        rows.append((cells[0], prop, what, re.sub(r"\*\*", "", status)[:60]))
    rows.sort(key=lambda r: r[0], reverse=True)
    return rows[:limit]


def build(asof):
    blob = json.load(open(DATA, encoding="utf-8"))
    pulled = dt.datetime.fromisoformat(blob["pulled_at"].replace("Z", "+00:00"))
    res = blob.get("reservations")
    if res is None:   # compact form: [status, checkIn, checkOut, nights, source, created, updated, rent, payout]
        st = {"c": "confirmed", "x": "canceled", "i": "inquiry", "r": "reserved"}
        sr = {"a": "airbnb2", "v": "vrboLite"}
        res = [{"status": st.get(r[0], r[0]), "checkIn": r[1], "checkOut": r[2], "nightsCount": r[3],
                "source": sr.get(r[4], r[4] or "direct"), "createdAt": r[5], "lastUpdatedAt": r[6],
                "money": {"fareAccommodation": r[7], "hostPayout": r[8]}} for r in blob["rows"]]
    t = nights_table(res)
    ly = lambda d0: d0 - dt.timedelta(days=364)   # same weekday last year
    out = []
    out.append(f"REAL ESTATE WEEKLY SUMMARY  -  week ending {asof:%a %b %-d, %Y}")
    out.append("")
    out.append("1) 282 BALD ROCK (STR) - this year vs last year, same dates (LY = 52 weeks ago, same weekday)")
    out.append("")
    a = asof - dt.timedelta(days=7)
    out.append(line(f"Last 7 days ({a:%b %-d}-{asof - dt.timedelta(days=1):%b %-d})",
                    window(t, a, asof), window(t, ly(a), ly(asof)), 7))
    m0 = asof.replace(day=1); m1 = (m0 + dt.timedelta(days=32)).replace(day=1)
    m0ly = m0.replace(year=m0.year - 1); m1ly = m1.replace(year=m1.year - 1)
    out.append(line(f"{m0:%B} - full month on the books vs {m0ly:%B %Y} actual",
                    window(t, m0, m1), window(t, m0ly, m1ly), (m1 - m0).days))
    ys = D(asof.year, 1, 1)
    label = "Year to date"
    if ly(ys) < GUESTY_START:          # LY history incomplete: compare from the first date both years have
        ys = GUESTY_START + dt.timedelta(days=364)
        label = f"Since {ys:%b %-d} (Guesty history starts Aug 2025)"
    if ys < asof:
        out.append(line(label, window(t, ys, asof), window(t, ly(ys), ly(asof)), (asof - ys).days))
    out.append("")
    out.append("   PACE - nights on the books for the coming days, vs what was on the books at this point last year")
    for h in (30, 60, 90):
        b = asof + dt.timedelta(days=h)
        cur = window(t, asof, b)
        prev = window(t, ly(asof), ly(b), created_before=ly(asof))
        out.append(f"   Next {h} days: {cur[0]} nights / {money(cur[1])} rent  vs  {prev[0]} nights / {money(prev[1])} LY"
                   f"  ({pct(cur[0], prev[0])} nights)")
    wk = [r for r in res if r.get("status") == "confirmed" and a <= day(r.get("createdAt") or "1900-01-01") < asof]
    wkly = [r for r in res if r.get("status") == "confirmed" and ly(a) <= day(r.get("createdAt") or "1900-01-01") < ly(asof)]
    cx = [r for r in res if r.get("status") == "canceled" and a <= day(r.get("lastUpdatedAt") or r.get("createdAt") or "1900-01-01") < asof]
    out.append("")
    out.append(f"   New bookings this week: {len(wk)} ({sum(int(r.get('nightsCount') or 0) for r in wk)} nights) vs {len(wkly)} same week LY"
               f"  |  Cancellations {len(cx)}")
    for r in sorted(wk, key=lambda r: r["checkIn"]):
        src = {"airbnb2": "Airbnb", "vrboLite": "VRBO"}.get(r.get("source"), r.get("source") or "Direct")
        out.append(f"     - {day(r['checkIn']):%b %-d}-{day(r['checkOut']):%b %-d}  {r.get('nightsCount')} nts  {src}  "
                   f"{money(float((r.get('money') or {}).get('hostPayout') or 0))} payout")
    nxt = sorted([r for r in res if r.get("status") == "confirmed" and day(r["checkIn"]) >= asof], key=lambda r: r["checkIn"])[:4]
    if nxt:
        out.append("   Next arrivals: " + "; ".join(f"{day(r['checkIn']):%b %-d} ({r.get('nightsCount')} nts)" for r in nxt))
    # open gaps: weekends in the next 60 days with nothing booked
    gaps = []
    d0 = asof
    while d0 < asof + dt.timedelta(days=60):
        if d0.weekday() == 4 and d0 not in t and (d0 + dt.timedelta(days=1)) not in t:
            gaps.append(f"{d0:%b %-d}")
        d0 += dt.timedelta(days=1)
    if gaps:
        out.append("   Open Fri-Sat weekends, next 60 days: " + ", ".join(gaps))
    out.append("")
    out.append("2) OTHER PROPERTIES - open items (from the Open Items Register)")
    items = open_items()
    if items:
        for d1, prop, what, st in items:
            out.append(f" - [{prop}] {what}  ({st}; logged {d1})")
    else:
        out.append(" - Nothing open.")
    out.append("")
    out.append(f"Source: Guesty, pulled {pulled.astimezone():%a %b %-d %-I:%M %p}. Rent = nightly rent before cleaning fee and taxes; "
               "Payout = what Airbnb/VRBO pay us. Guesty history begins Aug 2025, so earlier comparisons are not available.")
    return "\n".join(out), pulled


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--send", action="store_true")
    ap.add_argument("--to", default=TO_DEFAULT)
    ap.add_argument("--asof")
    a = ap.parse_args()
    asof = D.fromisoformat(a.asof) if a.asof else D.today()
    body, pulled = build(asof)
    os.makedirs(STATE, exist_ok=True)
    open(os.path.join(STATE, "last_email.txt"), "w", encoding="utf-8").write(body)
    print(body)
    if not a.send:
        return 0
    age_h = (dt.datetime.now(dt.timezone.utc) - pulled).total_seconds() / 3600
    if age_h > 36:
        print(f"REFUSING to send: Guesty data is {age_h:.0f} h old", file=sys.stderr)
        return 2
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import goldilocks_mail
    r = goldilocks_mail.send(a.to, f"Real Estate Weekly - Bald Rock YOY + open items ({asof:%b %-d})", body,
                             task="real-estate-weekly")
    print(json.dumps(r))
    return 0 if r.get("ok") or r.get("queued") else 1


if __name__ == "__main__":
    sys.exit(main())
