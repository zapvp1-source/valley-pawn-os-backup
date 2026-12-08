#!/usr/bin/env python3
"""website_leads_daily.py [--days 84] [--out PATH]
Read-only GA4 pull: lead events (phone/sms/directions/chat) per DAY, plus per-day phone clicks split by
page (homepage vs rest) and per-day homepage views/sessions. Added 2026-12-07 (additive) to pin when the
phone-click decline began. Nothing is posted; nothing is written to the site.
"""
import argparse, datetime as dt, json, os, sys
A = os.path.expanduser("~/Documents/Claude/Projects/Website/analytics/bin")
sys.path.insert(0, A)
import ga4_pull as G  # noqa: E402

LEADS = ["phone_click", "sms_click", "directions_click", "Textchat Message", "Textchat Opened", "form_submit"]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=84)
    ap.add_argument("--out", default=os.path.expanduser("~/Documents/Claude/Projects/Website/AUDIT_2026-12-07/leads_daily.json"))
    a = ap.parse_args()
    end = dt.date.today() - dt.timedelta(days=1)
    start = end - dt.timedelta(days=a.days - 1)
    s, e = str(start), str(end)
    def rep(dims, mets, limit=5000, filt=None):
        body = {"dateRanges": [{"startDate": s, "endDate": e}],
                "dimensions": [{"name": d} for d in dims], "metrics": [{"name": m} for m in mets], "limit": limit}
        if filt: body["dimensionFilter"] = filt
        r = G.run_report(body)
        return [[c["value"] for c in row["dimensionValues"]] + [c["value"] for c in row["metricValues"]] for row in r.get("rows", [])]
    inlist = {"filter": {"fieldName": "eventName", "inListFilter": {"values": LEADS}}}
    out = {"period": [s, e]}
    out["daily_leads"] = rep(["date", "eventName"], ["eventCount"], filt=inlist)
    out["daily_phone_by_page"] = rep(["date", "pagePath"], ["eventCount"],
        filt={"filter": {"fieldName": "eventName", "stringFilter": {"value": "phone_click"}}})
    out["daily_sessions_device"] = rep(["date", "deviceCategory"], ["sessions", "screenPageViews"])
    out["daily_home_views"] = rep(["date"], ["screenPageViews", "sessions"],
        filt={"filter": {"fieldName": "pagePath", "stringFilter": {"value": "/"}}})
    out["weekly_phone_by_channel"] = rep(["isoYearIsoWeek", "sessionDefaultChannelGroup"], ["eventCount"],
        filt={"filter": {"fieldName": "eventName", "stringFilter": {"value": "phone_click"}}})
    out["weekly_phone_by_device"] = rep(["isoYearIsoWeek", "deviceCategory"], ["eventCount"],
        filt={"filter": {"fieldName": "eventName", "stringFilter": {"value": "phone_click"}}})
    out["weekly_landing"] = rep(["isoYearIsoWeek", "landingPage"], ["sessions", "keyEvents"], limit=3000)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    json.dump(out, open(a.out, "w"), indent=1)
    print("wrote", a.out, {k: len(v) for k, v in out.items() if isinstance(v, list)})
    return 0

if __name__ == "__main__":
    sys.exit(main())
