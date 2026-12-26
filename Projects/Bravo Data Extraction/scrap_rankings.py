#!/usr/bin/env python3
"""
scrap_rankings.py — canonical gold-scrap history + monthly ranking report.

WHY THIS EXISTS (2026-08-04):
  The scrap-refining-gold CSVs carry a "Month" column that is the QUERY WINDOW,
  not the month the bucket belongs to. 43 of 178 buckets appear under 2-3
  different query months, so summing rows by that column double-counts badly
  (it inflated a 2025 total to 6,773 DWT when the true unique-bucket figure is
  materially different). NEVER sum the Month column.

  Canonical key = (Store, BucketName). Month is resolved in this order:
    1. CreatedOn timestamp  (authoritative; present on newer pulls)
    2. Year+month parsed out of the bucket name ("AUGUST 2025 GOLD", "GOLD 8/25")
    3. Month from the name + year from the earliest source file containing it

Usage:
  python3 scrap_rankings.py build                 # rebuild scrap_history.csv
  python3 scrap_rankings.py validate              # accuracy of name-parse vs CreatedOn
  python3 scrap_rankings.py report 2026-07        # ranking + YoY + YTD for a month
"""
import csv, glob, os, re, sys, json
from collections import defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "output")
HISTORY = os.path.join(OUT, "scrap_history.csv")
STORES = ["CUL", "HAR", "LEX", "ROA", "WAY"]
STORE_NAMES = {"CUL": "Culpeper", "HAR": "Harrisonburg", "LEX": "Lexington",
               "ROA": "Roanoke", "WAY": "Waynesboro"}

MONTHS = {"JANUARY": 1, "JAN": 1, "FEBRUARY": 2, "FEB": 2, "MARCH": 3, "MAR": 3,
          "APRIL": 4, "APR": 4, "MAY": 5, "JUNE": 6, "JUN": 6, "JULY": 7, "JUL": 7,
          "AUGUST": 8, "AUG": 8, "SEPTEMBER": 9, "SEPT": 9, "SEP": 9,
          "OCTOBER": 10, "OCT": 10, "NOVEMBER": 11, "NOV": 11,
          "DECEMBER": 12, "DEC": 12}


def parse_created(s):
    """'6/30/2026 2:15:36 PM -04:00' -> (2026, 6)"""
    m = re.match(r"\s*(\d{1,2})/(\d{1,2})/(\d{4})", s or "")
    return (int(m.group(3)), int(m.group(1))) if m else None


STD_NAME = re.compile(r"^\s*(20\d{2})\s*-\s*(\d{1,2})\b")


def parse_standard_name(name):
    """'2026-08 GOLD' / '2026-08 GOLD WITH STONES' -> (2026, 8), else None.

    THE HOUSE NAMING STANDARD (policy signed 2026-08, #policy-announcements).
    Joshua 2026-08-13: going forward buckets are CREATED in the month the
    revenue is posted and named `YYYY-MM GOLD` / `YYYY-MM GOLD WITH STONES`,
    and **the name is what drives the period -- not CreatedOn**. For a bucket
    that carries a standard name there is nothing to infer: the name states the
    period outright, so it outranks every other signal.

    This is the opposite of the legacy rule below, and deliberately so. Legacy
    names were a managerial label written under three conflicting conventions,
    so they were untrustworthy. A standard name is a declaration.

    NOTE the offset difference: a legacy name means the COLLECTION month and
    the period is name+1. A standard name means the PERIOD ITSELF -- no shift.
    Applying the legacy +1 to a standard name would push every bucket a month
    forward, so the two paths must stay separate.
    """
    m = STD_NAME.match(name or "")
    if not m:
        return None
    mo = int(m.group(2))
    return (int(m.group(1)), mo) if 1 <= mo <= 12 else None


def parse_name(name):
    """Month/year from a bucket name. Returns (year, month) | (None, month) | None."""
    n = name.upper()
    # explicit numeric date: 6/4/26, 4/28/25, 8/25, 12/25
    m = re.search(r"(\d{1,2})/(\d{1,2})/(\d{2,4})", n)
    if m:
        y = int(m.group(3))
        return (2000 + y if y < 100 else y, int(m.group(1)))
    m = re.search(r"\b(\d{1,2})/(\d{2})\b", n)
    if m and 1 <= int(m.group(1)) <= 12:
        return (2000 + int(m.group(2)), int(m.group(1)))
    # month word, optional 4-digit year anywhere in the name
    mon = None
    for word, num in sorted(MONTHS.items(), key=lambda kv: -len(kv[0])):
        if re.search(r"\b" + word + r"\b", n):
            mon = num
            break
    if mon is None:
        return None
    y = re.search(r"\b(20\d{2})\b", n)
    return (int(y.group(1)), mon) if y else (None, mon)


def load_raw():
    """(store, bucket, source_file_year) -> dict(created, posted, status, weight, file_years)

    KEYED BY SOURCE FILE YEAR, NOT JUST (store, bucket) -- some stores (confirmed:
    Harrisonburg) reuse bucket names across calendar years with no year in the
    name ("FEBRUARY GOLD W/ STONES" exists in both the 2025 and 2026 raw files).
    Keying by (store, bucket) alone silently merges those two distinct buckets
    into one record -- a blank/unverified weight in one year's file gets
    silently backfilled from the OTHER year's same-named bucket, reproducing
    the exact fabricated-duplicate bug this file was written to catch (2026-08-04
    entry #6), just at the aggregation layer instead of the pull layer. The
    source filename's year prefix ("2025_HAR...", "2026_HAR...") is a reliable,
    already-present signal for which real-world year a row belongs to, so it's
    folded into the key.
    """
    rows = {}
    for f in sorted(glob.glob(os.path.join(OUT, "*scrap-refining-gold*.csv"))):
        if "diagnostic" in f:
            continue
        fy = re.match(r"(\d{4})_", os.path.basename(f))
        fy = int(fy.group(1)) if fy else None
        try:
            data = list(csv.reader(open(f, newline="", encoding="utf-8-sig")))
        except Exception:
            continue
        for r in data:
            if len(r) < 4 or r[0] == "Store" or r[0] not in STORES:
                continue
            bucket = r[2].strip()
            if not bucket or bucket == "NO BUCKET FOUND":
                continue
            created = r[3] if len(r) >= 7 else ""
            status = r[4] if len(r) >= 7 else ""
            posted = r[5] if len(r) >= 7 else ""
            w = r[-1].strip()
            # 2026-09-05: key ALSO by CreatedOn. Harrisonburg reuses the exact
            # same name ("GOLD W STONES") for a new bucket every month, so
            # (store, bucket, fy) folded the Aug-posted bucket (72.8 dwt) into
            # the June-created one and silently dropped it from August.
            # CreatedOn is a stable per-physical-bucket timestamp.
            k = (r[0], bucket, fy, created)
            e = rows.setdefault(k, {"created": "", "posted": "", "status": "",
                                    "weight": "", "file_years": set()})
            if fy:
                e["file_years"].add(fy)
            if created and not e["created"]:
                e["created"] = created
            # 2026-09-05: a bucket read while OPEN in an earlier pull leaves a
            # stale OPEN row in the year file; a later CLOSED read of the same
            # bucket must win (status, posted date AND weight), otherwise the
            # bucket is excluded as still-collecting forever.
            closing = status.upper() == "CLOSED" and (e["status"] or "").upper() == "OPEN"
            if posted and (not e["posted"] or closing):
                e["posted"] = posted
            if status and (not e["status"] or closing):
                e["status"] = status
            if w and (not e["weight"] or closing):
                e["weight"] = w
    # 2026-12-24 (fleet intake): the Bravo grid read cannot always reach a
    # store's newest buckets (CUL showed "2026-11 GOLD" OPEN and WAY showed
    # NO BUCKET FOUND after August, though the native closeout closed all 10
    # November buckets in Bravo on 12/14 and read each one back). The closeout
    # result files are a verified Bravo read of the same buckets, so a bucket
    # the closeout CLOSED and verified is added here as CLOSED with its live
    # weight. build() merges by (store, bucket, period), so a later grid read
    # of the same bucket never double counts.
    for f in sorted(glob.glob(os.path.join(BASE, "results-scrap", "scrap-closeout-*.result.json"))):
        try:
            res = json.load(open(f, encoding="utf-8-sig"))
        except Exception:
            continue
        dm = re.match(r"(\d{4})-(\d{2})-(\d{2})", res.get("started_at") or "")
        if not dm:
            continue
        posted = f"{int(dm.group(2))}/{int(dm.group(3))}/{dm.group(1)}"
        for b in res.get("buckets") or []:
            st, name = b.get("store"), (b.get("bucketName") or "").strip()
            # 2026-12-25: "already-closed" + verified = Bravo read the bucket back as closed
            # (CUL 2026-10 GOLD WITH STONES, final2 run 11/17) -- same fact, so it counts too.
            if st not in STORES or not name or b.get("status") not in ("closed", "already-closed") or not b.get("verified"):
                continue
            sn = parse_standard_name(name)
            fy = sn[0] if sn else int(dm.group(1))
            k = (st, name, fy, "closeout")
            e = rows.setdefault(k, {"created": "", "posted": "", "status": "",
                                    "weight": "", "file_years": set()})
            e["file_years"].add(fy)
            e["status"], e["posted"] = "CLOSED", posted
            if b.get("liveWeightDwt"):
                e["weight"] = str(b["liveWeightDwt"])
    return rows


def resolve_month(bucket, e):
    """-> (year, month, source) or None

    PERIOD = the month the bucket was POSTED (closed / sent to the refiner).

    Confirmed with Joshua 2026-08-04: buckets are posted the month AFTER the
    gold is collected. Validated in the data -- 72 of 85 year-bearing bucket
    names sit exactly one month before their posted date. So:
        posted month  = reporting period
        collection month = posted month - 1
    Reporting on the POSTED month is what makes a 1st-of-month post possible:
    last month's buckets are all closed by then (stores close between the 13th
    and the 20th), whereas last month's COLLECTION has not been posted yet.

    OPEN buckets are excluded -- still collecting, nothing sent out yet.

    Bucket NAMES are deliberately NOT used as the period. Validated 2026-08-04
    against 119 buckets that carry both: 76 had name == created month, 34 had
    created = name + 1 (named for the gold's month, closed the next month), and
    9 ran the other way -- Waynesboro in 2026 names buckets for the month AHEAD
    ('JULY 26 GOLD SCRAP' created in June). That is three different naming
    conventions across stores and years, so a name is a managerial label, not a
    date. CreatedOn is the only consistent machine-readable period key.

    A name-derived month is emitted ONLY as a flagged low-confidence fallback so
    the gap is visible rather than silently wrong.
    """
    if (e.get("status") or "").upper() == "OPEN":
        return None  # still collecting; not yet sent out

    # HOUSE STANDARD NAME (2026-08-13, corrected 2026-10-01). A `YYYY-MM ...`
    # name is recognized and given priority over the created/posted-date
    # fallbacks below -- but it is NOT taken as the period verbatim. When this
    # rule first shipped it assumed "name == period, no shift" on the theory
    # that stores would create+name+post a standard bucket all within one
    # calendar month. That theory did not hold up: by 2026-10-01 six buckets
    # across three stores (HAR x2, LEX x2, ROA x2) had gone from CREATED to
    # CLOSED under this format, and EVERY SINGLE ONE posted exactly one
    # calendar month after its own name (e.g. HAR "2026-08 GOLD" created
    # 9/1/2026, posted 9/28/2026 -- the name states the COLLECTION month, same
    # as every legacy naming convention, just in YYYY-MM dress). Zero of six
    # supported the original no-shift assumption. So a standard name gets the
    # same "name = collection month, period = name + 1" treatment as a legacy
    # name, just with full (non-LOW-CONF) confidence since the name itself is
    # unambiguous about which month it is labeling.
    # Without this fix, a standard-name bucket posted in month P (the correct
    # reporting period under the master posted-date rule) gets silently filed
    # under P-1 instead -- for a bucket still OPEN at P-1's own report time,
    # that means it never counts anywhere until caught.  Found 2026-10-01 when
    # the September run came back with "cur": {} (zero dwt company-wide) despite
    # HAR/LEX/ROA each having a real CLOSED, posted-in-September bucket on hand.
    sn = parse_standard_name(bucket)
    if sn:
        y, mo = sn
        return (y + 1, 1, "standard-name") if mo == 12 else (y, mo + 1, "standard-name")

    p = parse_created(e.get("posted", ""))
    if p:
        return p[0], p[1], "posted"
    c = parse_created(e["created"])
    if c:
        return c[0], c[1], "LOW-CONF-created"
    n = parse_name(bucket)
    if n:
        y, mo = n
        # name = collection month; posting is the month after
        if y:
            return (y + 1, 1, "LOW-CONF-name") if mo == 12 else (y, mo + 1, "LOW-CONF-name")
        if e["file_years"]:
            fy = min(e["file_years"])
            return (fy + 1, 1, "LOW-CONF-name+file") if mo == 12 else (fy, mo + 1, "LOW-CONF-name+file")
    return None


def build():
    raw = load_raw()
    out, unresolved = [], []
    for (st, bucket, _fy, _cr), e in sorted(raw.items()):
        r = resolve_month(bucket, e)
        if not r:
            unresolved.append((st, bucket))
            continue
        y, mo, src = r
        out.append({"store": st, "year": y, "month": mo, "period": f"{y}-{mo:02d}",
                    "bucket": bucket, "dwt": e["weight"], "date_source": src})

    # Collapse the same PHYSICAL bucket appearing in two source-file years.
    # load_raw() keys by (store, bucket, source_file_year) so that genuinely
    # distinct buckets that reuse a name across years stay separate (the
    # 2026-08-04 cross-year merge bug). But a single real bucket ALSO lands in
    # two files whenever a query window straddles the year boundary -- e.g.
    # WAY "GOLD STONE 4/26" (posted 2025-05) sits in both 2025_WAY and
    # 2026_WAY. That produced two history rows for one bucket: one carrying the
    # weight, one blank. The blank one was falsely reported as a missing-weight
    # gap, and had BOTH copies carried a weight it would have DOUBLE-COUNTED
    # that bucket into the store's total.
    # Same store + same bucket name + same RESOLVED period = the same physical
    # bucket, so merge those, keeping the non-blank weight. Rows that resolve to
    # DIFFERENT periods are left alone -- those are the real same-name-different-
    # year buckets the split key exists to protect.
    merged = {}
    for r in out:
        k = (r["store"], r["bucket"], r["period"])
        if k in merged:
            if not merged[k]["dwt"] and r["dwt"]:
                merged[k]["dwt"] = r["dwt"]
                merged[k]["date_source"] = r["date_source"]
        else:
            merged[k] = r
    collapsed = len(out) - len(merged)
    out = list(merged.values())
    with open(HISTORY, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["store", "period", "year", "month",
                                           "bucket", "dwt", "date_source"])
        w.writeheader()
        for r in sorted(out, key=lambda x: (x["store"], x["period"], x["bucket"])):
            w.writerow({k: r[k] for k in w.fieldnames})
    missing = [r for r in out if not r["dwt"]]
    print(f"wrote {HISTORY}")
    print(f"  buckets: {len(out)} | unresolved month: {len(unresolved)} | missing weight: {len(missing)} | cross-file duplicates merged: {collapsed}")
    src = defaultdict(int)
    for r in out:
        src[r["date_source"]] += 1
    print(f"  date source: {dict(src)}")
    if missing:
        print("  buckets needing a weight re-pull:")
        for r in missing[:20]:
            print(f"    {r['store']} {r['period']} {r['bucket']}")
    for st, b in unresolved:
        print(f"  UNRESOLVED: {st} {b}")


def validate():
    """Accuracy of the name-parse fallback, measured only where CreatedOn exists."""
    raw = load_raw()
    ok = bad = nomatch = 0
    misses = []
    for (st, bucket, _fy, _cr), e in raw.items():
        c = parse_created(e["created"])
        if not c:
            continue
        p = parse_name(bucket)
        if not p:
            nomatch += 1
            misses.append((st, bucket, c, None))
            continue
        y, mo = p
        y = y or (min(e["file_years"]) if e["file_years"] else None)
        if (y, mo) == c:
            ok += 1
        else:
            bad += 1
            misses.append((st, bucket, c, (y, mo)))
    tot = ok + bad + nomatch
    print(f"name-parse validated against CreatedOn on {tot} buckets")
    print(f"  exact match: {ok} ({ok/tot*100:.0f}%) | wrong: {bad} | unparseable: {nomatch}")
    for m in misses[:15]:
        print(f"    {m[0]} {m[1]!r} created={m[2]} name={m[3]}")


def load_history():
    """-> (per, missing)
    per: period -> store -> summed dwt (blank-weight buckets excluded, as before).
    missing: period -> set of stores with at least one bucket assigned to that
    period whose weight was never captured (a genuine pull gap, not a zero
    month). 2026-08-12: a Culpeper bucket sat with a blank weight and a
    "final" company total (555 dwt) was posted to Slack anyway, ~35% off the
    verifiable figure. This tracking is the fix so that can't happen silently
    again -- report() surfaces it as incomplete_current_stores.
    """
    per = defaultdict(lambda: defaultdict(float))
    missing = defaultdict(set)
    if not os.path.exists(HISTORY):
        build()
    for r in csv.DictReader(open(HISTORY)):
        if r["dwt"]:
            per[r["period"]][r["store"]] += float(r["dwt"])
        else:
            missing[r["period"]].add(r["store"])
    return per, missing


def genesis_period(per):
    """Earliest period with ANY data, across all stores. Every store's tracking
    starts at the same real-world boundary (the source system has nothing
    before it) -- checking coverage back past this point would flag every
    store as 'incomplete' forever, which is a false positive, not a data gap."""
    return min(per.keys()) if per else None


def year_covered(per, store, year, upto_month):
    """True only if `store` has a posted bucket in EVERY month from the data's
    genesis period through `upto_month` of `year` (whichever is later). Every
    active store posts roughly monthly, so any gap in that run means
    missing/unpulled data, not a real zero month. Company-wide YoY/YTD
    comparisons must never quietly average in a store's data hole -- that
    silently overstates growth (the store contributes ~0 to the prior-year
    denominator instead of its real, unknown total)."""
    gp = genesis_period(per)
    gy, gm = (int(gp[:4]), int(gp[5:7])) if gp else (year, 1)
    start_month = gm if gy == year else (1 if gy < year else upto_month + 1)
    return all(store in per.get(f"{year}-{mo:02d}", {}) for mo in range(start_month, upto_month + 1))


def report(period):
    per, missing = load_history()
    y, m = int(period[:4]), int(period[5:7])
    prior = f"{y-1}-{m:02d}"
    cur, pri = per.get(period, {}), per.get(prior, {})
    ytd, ytd_prior = defaultdict(float), defaultdict(float)
    for p, d in per.items():
        py, pm = int(p[:4]), int(p[5:7])
        if pm <= m:
            if py == y:
                for s, v in d.items():
                    ytd[s] += v
            elif py == y - 1:
                for s, v in d.items():
                    ytd_prior[s] += v
    rank = sorted(STORES, key=lambda s: -cur.get(s, 0))

    # Data-completeness gate: company-wide YoY/YTD comparisons are only valid
    # if EVERY store has full prior-year coverage. A store missing months from
    # the prior year contributes an understated (not zero) total, which would
    # inflate the company-wide "% up from last year" figure. Per-store lines
    # are unaffected -- pct() already omits a line when that one store's own
    # prior value is missing.
    incomplete = [s for s in STORES if not year_covered(per, s, y - 1, m)]

    # Current-period gap: a store with a blank-weight bucket assigned to THIS
    # period, or to any earlier period this year up through THIS period --
    # its cur/ytd totals are a floor, not a final number. Must be surfaced,
    # never silently included in a "final" total (2026-08-12 incident).
    # Month-over-month. Joshua 2026-08-13: the prior months are already in
    # scrap_history.csv from earlier runs, so MoM costs nothing extra to
    # compute -- no additional pulling required.
    prev = f"{y}-{m-1:02d}" if m > 1 else f"{y-1}-12"
    mom = per.get(prev, {})
    gap_prev = sorted(missing.get(prev, set()))

    gap_month = sorted(missing.get(period, set()))
    gap_ytd = sorted({s for p, stores in missing.items()
                       for s in stores
                       if p[:4] == str(y) and p <= period})

    return {"period": period, "prior": prior, "rank": rank, "cur": dict(cur),
            "pri": dict(pri), "ytd": dict(ytd), "ytd_prior": dict(ytd_prior),
            "total": sum(cur.values()), "total_prior": sum(pri.values()),
            "ytd_total": sum(ytd.values()), "ytd_prior_total": sum(ytd_prior.values()),
            "incomplete_prior_stores": incomplete,
            "incomplete_current_stores": gap_month,
            "incomplete_ytd_stores": gap_ytd,
            "prev_period": prev, "mom": dict(mom),
            "mom_total": sum(mom.values()),
            "incomplete_prev_stores": gap_prev}


def pct(now, then):
    if not then:
        return None
    return (now - then) / then * 100


def compare(now, then):
    """-> '(vs 177 last year, +99 dwt / +56%)' or '' when there is no prior figure.

    Joshua 2026-08-12: a percentage on its own hides magnitude -- Lexington's
    +144% month was +38 dwt while Culpeper's +56% was +99 dwt, and Harrisonburg's
    -47% was the single largest swing in the company. Every comparison in the
    field-facing post therefore carries the prior-year WEIGHT, the change in dwt,
    AND the percentage. Never ship one without the others.
    """
    if not then:
        return ""
    d = now - then
    p = (d / then) * 100
    return f"  (vs {then:,.0f} last year, {'+' if d >= 0 else '−'}{abs(d):,.0f} dwt / {'+' if p >= 0 else '−'}{abs(p):.0f}%)"


def slack_post(r):
    """Field-facing text — Field Communication Standard v3."""
    mname = ["", "January", "February", "March", "April", "May", "June", "July",
             "August", "September", "October", "November", "December"][int(r["period"][5:7])]
    incomplete = r.get("incomplete_prior_stores") or []
    gap = r.get("incomplete_current_stores") or []
    gap_ytd = r.get("incomplete_ytd_stores") or []
    gap_prev = r.get("incomplete_prev_stores") or []
    mom = r.get("mom") or {}
    pmname = ""
    if r.get("prev_period"):
        pmname = ["", "January", "February", "March", "April", "May", "June", "July",
                  "August", "September", "October", "November", "December"][int(r["prev_period"][5:7])]
    mom_ok = bool(mom) and not gap_prev and not gap
    L = []
    if gap:
        gnames = ", ".join(STORE_NAMES[s] for s in gap)
        lead = f"*{mname} gold scrap — at least {r['total']:,.0f} dwt company-wide.*"
    else:
        lead = f"*{mname} gold scrap — {r['total']:,.0f} dwt company-wide.*"
    if not incomplete and not gap:
        tp = r["total_prior"]
        if tp:
            d = r["total"] - tp
            c = (d / tp) * 100
            lead += (f" Last {mname} was {tp:,.0f} dwt — "
                     f"{'up' if d >= 0 else 'down'} {abs(d):,.0f} dwt ({'+' if c >= 0 else '−'}{abs(c):.0f}%).")
    L.append(lead)
    if gap:
        L.append(f"_Still missing a captured weight for at least one {gnames} bucket this period — the number above and that store's line are a floor, not final._")
    L.append("")
    for i, s in enumerate(r["rank"], 1):
        v = r["cur"].get(s, 0)
        if not v:
            continue
        medal = {1: ":first_place_medal:", 2: ":second_place_medal:", 3: ":third_place_medal:"}.get(i, "  ")
        if s in gap:
            medal = "  "
        yos = "" if (s in incomplete or s in gap) else compare(v, r["pri"].get(s, 0))
        tag = "  _(partial, pending)_" if s in gap else ""
        ms = ""
        if mom_ok and s not in gap_prev:
            pv = mom.get(s, 0)
            if pv:
                md = v - pv
                ms = f"  ·  vs last month {'+' if md >= 0 else '−'}{abs(md):,.0f} dwt"
        line = f"{medal} *{STORE_NAMES[s]}* — {v:,.0f}+ dwt{yos}{tag}" if s in gap else f"{medal} *{STORE_NAMES[s]}* — {v:,.0f} dwt{yos}{ms}"
        L.append(line)
    if gap:
        L.append("")
        L.append("Ranking above may still change once the pending bucket is in.")
    if mom_ok and r.get("mom_total"):
        mt = r["mom_total"]
        md = r["total"] - mt
        mp = (md / mt) * 100
        L.append("")
        L.append(f"_Month over month: {r['total']:,.0f} dwt against {mt:,.0f} dwt in {pmname} — "
                 f"{'up' if md >= 0 else 'down'} {abs(md):,.0f} dwt ({'+' if mp >= 0 else '−'}{abs(mp):.0f}%)._")
    L.append("")

    # Year-to-date board. Joshua asked 2026-08-04 for BOTH boards in the
    # monthly post -- the month ranking alone hides who is actually winning
    # the year, which is the number that drives the bonus conversation.
    ytd_prefix = "at least " if gap_ytd else ""
    ytdline = f"*Year to date — {ytd_prefix}{r['ytd_total']:,.0f} dwt"
    if not incomplete and not gap_ytd:
        yp = r["ytd_prior_total"]
        if yp:
            yd = r["ytd_total"] - yp
            yc = (yd / yp) * 100
            ytdline += (f" vs {yp:,.0f} dwt over the same stretch last year — "
                        f"{'up' if yd >= 0 else 'down'} {abs(yd):,.0f} dwt ({'+' if yc >= 0 else '−'}{abs(yc):.0f}%)")
    ytdline += ".*"
    L.append(ytdline)
    L.append("")
    ytd_rank = sorted(STORES, key=lambda s: -r["ytd"].get(s, 0))
    for i, s in enumerate(ytd_rank, 1):
        v = r["ytd"].get(s, 0)
        if not v:
            continue
        medal = {1: ":first_place_medal:", 2: ":second_place_medal:", 3: ":third_place_medal:"}.get(i, "")
        if s in gap_ytd:
            medal = ""
        yos = "" if (s in incomplete or s in gap_ytd) else compare(v, r["ytd_prior"].get(s, 0))
        tag = " (partial, pending)" if s in gap_ytd else ""
        vstr = f"{v:,.0f}+" if s in gap_ytd else f"{v:,.0f}"
        L.append(f"{medal} *{STORE_NAMES[s]}* — {vstr} dwt{yos}{tag}".strip())
    if incomplete:
        names = ", ".join(STORE_NAMES[s] for s in incomplete)
        L.append("")
        L.append(f"(Year-over-year comparison is on hold company-wide until {names}'s history is fully backfilled — showing this year's numbers only for now.)")
    L.append("")
    top, ytd_top = r["rank"][0], ytd_rank[0]
    if top == ytd_top:
        L.append(f"Nice work {STORE_NAMES[top]} — top of both boards.")
    else:
        L.append(f"Nice work {STORE_NAMES[top]} — top of the board this month. {STORE_NAMES[ytd_top]} still leads the year.")
    return "\n".join(L)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    if cmd == "build":
        build()
    elif cmd == "validate":
        validate()
    elif cmd == "report":
        r = report(sys.argv[2])
        print(json.dumps(r, indent=1, default=str))
        print("\n----- SLACK POST -----")
        print(slack_post(r))
    else:
        print(__doc__)
