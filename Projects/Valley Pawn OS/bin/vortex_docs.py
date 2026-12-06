#!/usr/bin/env python3
"""vortex_docs.py — the saved report pages from the retired vp-dashboard site, served inside Vortex (2026-12-04).
Called by vortex_live.py every 30 min. Reads each page from Business Dashboard Website/site/artifacts/<id>/index.html
(website_trend_refresh.py keeps vp-website-trend current there) and pushes snapshot part "docs" only when something
changed. Vortex shows them under Reports > Saved dashboards, leadership only (owner-only where marked)."""
import datetime as dt, hashlib, json, os
SRC = os.path.expanduser("~/Documents/Claude/Projects/Business Dashboard Website/site/artifacts")
STATE = os.path.expanduser("~/Documents/Claude/Projects/Valley Pawn OS/fleet/state/vortex_docs.json")
DOCS = [  # id, name, group, owner-only
    ("asset-recovery-2025-vs-2026", "Asset recovery: 2025 vs 2026", "Money and performance", True),
    ("jewelry-scrap-12v18-final", "Jewelry scrap: 12 vs 18 months", "Loans, layaways and inventory", True),
    ("marketing-ceo-briefing", "Marketing CEO briefing", "Marketing", False),
    ("email-analytics-dashboard", "Email analytics", "Marketing", False),
    ("vp-fb-content-audit-90d", "Facebook content review (90 days)", "Marketing", False),
    ("vp-website-kpis", "Website KPIs", "Marketing", False),
    ("vp-website-trend", "Website visitor trend", "Marketing", False),
    ("vp-new-customer-report", "New customer report", "Customers and reputation", False),
]


def build():
    out = {}
    for did, name, group, owner in DOCS:
        p = os.path.join(SRC, did, "index.html")
        try:
            html = open(p, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        out[did] = {"name": name, "group": group, "owner": owner, "html": html,
                    "updated": dt.datetime.fromtimestamp(os.path.getmtime(p)).strftime("%Y-%m-%d")}
    return out


def push_if_changed(vx, sec, log):
    docs = build()
    h = hashlib.sha256(json.dumps(docs, sort_keys=True).encode()).hexdigest()
    old = json.load(open(STATE)).get("hash") if os.path.exists(STATE) else None
    if h == old or not docs:
        return 0
    vx("POST", "/api/ingest", {"parts": {"docs": {"built": dt.datetime.now().astimezone().isoformat(), "docs": docs}}}, sec=sec)
    json.dump({"hash": h, "at": dt.datetime.now().isoformat(), "n": len(docs)}, open(STATE, "w"))
    log("saved dashboards pushed:", len(docs))
    return len(docs)
