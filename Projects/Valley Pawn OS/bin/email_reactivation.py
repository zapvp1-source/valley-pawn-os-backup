#!/usr/bin/env python3
"""email_reactivation.py — one 2-email reactivation (Brevo send credits allow two in the 12/27–1/27 cycle) of the dormant list, then sunset (Joshua 2026-11-30:
offer = 20% off one item; anyone who does not respond stops getting email).

  plan                 read-only: Brevo send credits, list sizes, what would be scheduled
  schedule [--apply]   create + preflight + schedule the campaigns (idempotent: skips any that exist by name)
  sweep [--apply]      after the last email: contacts on the dormant waves with no open and no human click on any
                       of the emails move to the list "Sunset — no response to reactivation 2026-12" and come
                       off list 3 (monthly email) and the waves. Nobody is deleted or blacklisted.
Audience: wave lists 14–18, minus anyone on Engaged (7), new store contacts (13) or win-back (11).
No Slack. State: Email Refinement/reactivation_2026-12/state.json.
"""
import datetime as dt, json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
HOME = os.path.expanduser("~")
ER = os.path.join(HOME, "Documents/Claude/Projects/Email Refinement")
ROOT = os.path.join(ER, "reactivation_2026-12")
STATE = os.path.join(ROOT, "state.json")
PREFLIGHT = os.path.join(ER, "brevo_preflight.py")
LEDGER = os.path.join(HOME, "Documents/Claude/Projects/Valley Pawn OS/fleet/FAILURE_LEDGER.md")
WAVES, EXCLUDE, SEEDS, MASTER, TEMPLATE = [14, 15, 16, 17, 18], [7, 13, 11], 10, 3, 11
SENDER = {"name": "Valley Pawn", "email": "hello@thevalleypawn.com"}
REPLY_TO = "jdavis@fcfpawn.com"
SUNSET_NAME = "Sunset — no response to reactivation 2026-12"
END = "Saturday, January 16"
TERMS = ('<p style="margin:14px 0 0;font-size:12px;line-height:1.5;color:#6b7280;">20% off one item per customer, in store, '
         'through January 16, 2027. Show this email at checkout. Not valid on gold or silver bullion or coins, '
         'layaway payments or loans, and can\'t be combined with another offer.</p>')
BOX = ('<div style="margin:8px 0 20px;padding:16px 18px;border:2px dashed #c97b3a;border-radius:8px;text-align:center;">'
       '<p style="margin:0 0 6px;font-size:20px;"><strong>20%% off any one item</strong></p>'
       '<p style="margin:0;">Show this email at any of our five stores through <strong>%s</strong>.</p></div>' % END)
P = '<p style="margin:0 0 16px;">%s</p>'
EMAILS = [
    {"n": 1, "when": "2026-12-28T10:00", "name": "Reactivation 2026-12 — E1 — 20% off one item",
     "subject": "It's been a while. Here's 20% off one item.", "slug": "reactivation_e1_2026-12",
     "eyebrow": "WE'VE MISSED YOU", "headline": "Take 20% off any one item",
     "subline": "Show this email at any of our five stores through Saturday, January 16.",
     "body": P % "It has been a while since we've seen you, so here is a reason to stop back in." + BOX +
             P % "Tools, TVs, game consoles, jewelry, guitars: the shelves change every day, and everything we sell is covered for 30 days." +
             P % "Not sure what's in stock? Call or text your store below and ask. A real person answers." + TERMS},
    {"n": 2, "when": "2027-01-11T10:00", "name": "Reactivation 2026-12 — E2 — last days",
     "subject": "Last days: 20% off one item ends Saturday", "slug": "reactivation_e2_2026-12",
     "eyebrow": "ENDS SATURDAY", "headline": "Last days for your 20% off",
     "subline": "Good through Saturday, January 16 at any of our five stores.",
     "body": P % "This is the last reminder: your 20% off any one item ends Saturday." + BOX +
             P % "One more thing. We only want to email people who want to hear from us. If this isn't for you, you don't need to do anything, and we'll stop sending you our emails after this one." +
             P % "Want to keep hearing from us? Tap any button below, or just stop in. We'd be glad to see you." + TERMS},
]
_K = None


def b(path, payload=None, method=None):
    global _K
    if _K is None:
        _K = open(os.path.join(HOME, ".config/valley-pawn/brevo_api_key")).read().strip()
    for a in range(5):
        r = urllib.request.Request("https://api.brevo.com/v3" + path, data=json.dumps(payload).encode() if payload is not None else None,
                                   method=method or ("POST" if payload is not None else "GET"),
                                   headers={"api-key": _K, "accept": "application/json", "content-type": "application/json"})
        try:
            with urllib.request.urlopen(r, timeout=90) as x:
                d = x.read()
                return json.loads(d) if d else {}
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and a < 4:
                time.sleep(3 + 4 * a); continue
            raise


def load():
    try:
        return json.load(open(STATE))
    except (OSError, ValueError):
        return {"campaigns": {}, "swept": None}


def save(s):
    os.makedirs(ROOT, exist_ok=True)
    json.dump(s, open(STATE + ".tmp", "w"), indent=1, default=str); os.replace(STATE + ".tmp", STATE)


def ledger(sentence):
    try:
        open(LEDGER, "a").write("| %s (native) | email-reactivation | %s | NEEDS_HUMAN: no | OPEN |\n" % (dt.datetime.now(ET).strftime("%Y-%m-%d %H:%M ET"), sentence))
    except OSError:
        pass


def list_emails(lid):
    out, off = [], 0
    while True:
        cs = b("/contacts/lists/%d/contacts?limit=500&offset=%d" % (lid, off)).get("contacts") or []
        out += [c["email"].lower() for c in cs if c.get("email") and not c.get("emailBlacklisted")]
        if len(cs) < 500:
            return out
        off += 500


def audience():
    ex = set(e for l in EXCLUDE + [SEEDS] for e in list_emails(l))
    return sorted(set(e for l in WAVES for e in list_emails(l)) - ex)


def build(e):
    html = b("/smtp/templates/%d" % TEMPLATE)["htmlContent"]
    fill = {"CAMPAIGN_SLUG": e["slug"], "HERO_EYEBROW": e["eyebrow"], "HERO_HEADLINE": e["headline"], "HERO_SUBLINE": e["subline"],
            "BODY_HTML": e["body"], "PRIMARY_CTA_LABEL": "Find your store", "PRIMARY_CTA_URL": "https://thevalleypawn.com/locations",
            "PRIMARY_CTA_SUB": "Walk in any time. No appointment.", "SUBJECT_FALLBACK": e["subject"]}
    for k, v in fill.items():
        html = html.replace("[[%s]]" % k, v)
    left = set(re.findall(r"\[\[([A-Z_]+)\]\]", html)) - {"PRIMARY_CTA_SEP"}
    if left:
        raise SystemExit("unfilled markers: %s" % sorted(left))
    return html


def plan():
    acct = b("/account")
    print("plan:", json.dumps(acct.get("plan"))[:400])
    sizes = {l["id"]: l.get("uniqueSubscribers") for l in b("/contacts/lists?limit=50").get("lists", [])}
    print("lists:", {k: sizes.get(k) for k in WAVES + EXCLUDE + [MASTER]})
    aud = audience()
    print("audience after exclusions:", len(aud))
    q = b("/emailCampaigns?status=queued&limit=50&excludeHtmlContent=true").get("campaigns", [])
    for c in q:
        print("queued:", c["id"], c.get("name"), c.get("scheduledAt"), [l for l in (c.get("recipients") or {}).get("lists", [])])
    return 0


def schedule(apply):
    s = load()
    existing = {}
    for st in ("queued", "draft", "sent", "inProcess"):
        for c in b("/emailCampaigns?status=%s&limit=100&sort=desc&excludeHtmlContent=true" % st).get("campaigns", []):
            existing[c.get("name")] = (c["id"], st)
    for e in EMAILS:
        if e["name"] in existing and existing[e["name"]][1] != "draft":
            print("exists:", e["name"], existing[e["name"]]); s["campaigns"][str(e["n"])] = existing[e["name"]][0]; continue
        html = build(e)
        when = dt.datetime.fromisoformat(e["when"]).replace(tzinfo=ET)
        if not apply:
            os.makedirs(ROOT, exist_ok=True)
            open(os.path.join(ROOT, "preview_e%d.html" % e["n"]), "w").write(html)
            print("[dry] would schedule %s for %s | %s" % (e["name"], when.isoformat(), e["subject"])); continue
        if e["name"] in existing:
            cid = existing[e["name"]][0]
            b("/emailCampaigns/%d" % cid, {"subject": e["subject"], "htmlContent": html}, "PUT")
        else:
            cid = b("/emailCampaigns", {"name": e["name"], "subject": e["subject"], "previewText": e["subline"], "sender": SENDER,
                                        "replyTo": REPLY_TO, "htmlContent": html,
                                        "recipients": {"listIds": WAVES + [SEEDS], "exclusionListIds": EXCLUDE},
                                        "inlineImageActivation": False, "mirrorActive": True})["id"]
        pf = subprocess.run(["/usr/bin/python3", PREFLIGHT, str(cid)], capture_output=True, text=True, timeout=300)
        if pf.returncode != 0:
            print("preflight FAILED #%d — left as a draft\n%s" % (cid, (pf.stdout + pf.stderr)[-800:]))
            ledger("Reactivation email %d did not pass the pre-send check and was left unscheduled." % e["n"]); return 1
        b("/emailCampaigns/%d" % cid, {"scheduledAt": when.isoformat()}, "PUT")
        c = b("/emailCampaigns/%d" % cid)
        r = c.get("recipients") or {}
        ok = c.get("status") == "queued" and sorted(r.get("lists") or []) == sorted(WAVES + [SEEDS]) and sorted(r.get("exclusionLists") or []) == sorted(EXCLUDE)
        print("%s #%d %s status=%s at=%s lists=%s excl=%s" % ("OK" if ok else "FAIL", cid, e["name"], c.get("status"), c.get("scheduledAt"), r.get("lists"), r.get("exclusionLists")))
        if not ok:
            b("/emailCampaigns/%d/status" % cid, {"status": "suspended"}, "PUT")
            ledger("Reactivation email %d did not schedule correctly and was suspended." % e["n"]); return 1
        s["campaigns"][str(e["n"])] = cid
        save(s)
    return 0


def is_scanner(links):
    def ts(v):
        try:
            return dt.datetime.fromisoformat(str(v).replace("Z", "+00:00")).timestamp()
        except ValueError:
            return 0.0
    t = sorted(ts(l.get("eventTime")) for l in links)
    return any((i + 2 < len(t) and t[i + 2] - t[i] <= 30) or (i + 1 < len(t) and t[i + 1] - t[i] <= 3) for i in range(len(t)))


def sweep(apply):
    s = load()
    if s.get("swept"):
        print("already swept", s["swept"]); return 0
    cids = set(int(v) for v in s["campaigns"].values())
    if len(cids) < len(EMAILS):
        print("the campaigns are not all on record — nothing to sweep"); return 0
    last = b("/emailCampaigns/%d" % s["campaigns"][str(len(EMAILS))])
    if last.get("status") != "sent" or (dt.datetime.now(ET) - dt.datetime.fromisoformat(last["sentDate"].replace("Z", "+00:00"))).days < 5:
        print("email 3 has not been out 5 days yet — not sweeping"); return 0
    keep, drop = [], []
    for e in audience():
        try:
            st = (b("/contacts/" + urllib.parse.quote(e)).get("statistics") or {})
        except urllib.error.HTTPError:
            keep.append(e); continue           # cannot read -> never sunset on a guess
        opened = any(int(x.get("campaignId", 0)) in cids for x in (st.get("opened") or []))
        clicked = any(int(x.get("campaignId", 0)) in cids and not is_scanner(x.get("links") or []) for x in (st.get("clicked") or []))
        (keep if (opened or clicked) else drop).append(e)
        time.sleep(0.05)
    os.makedirs(ROOT, exist_ok=True)
    json.dump({"keep": keep, "drop": drop}, open(os.path.join(ROOT, "sweep_result.json"), "w"))
    print("sweep: keep %d (opened or clicked), sunset %d" % (len(keep), len(drop)))
    if not apply:
        return 0
    have = {l.get("name"): l["id"] for l in b("/contacts/lists?limit=50").get("lists", [])}
    sid = have.get(SUNSET_NAME) or b("/contacts/lists", {"name": SUNSET_NAME, "folderId": b("/contacts/folders?limit=10")["folders"][0]["id"]})["id"]
    for i in range(0, len(drop), 150):
        chunk = drop[i:i + 150]
        b("/contacts/lists/%d/contacts/add" % sid, {"emails": chunk})
        for lid in [MASTER] + WAVES:
            try:
                b("/contacts/lists/%d/contacts/remove" % lid, {"emails": chunk})
            except urllib.error.HTTPError as ex:
                if ex.code != 400:      # 400 = none of this chunk is on that list
                    raise
    s["swept"] = {"at": dt.datetime.now(ET).isoformat(), "kept": len(keep), "sunset": len(drop), "list": sid}
    save(s)
    print("sunset done -> list", sid)
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        if cmd == "plan":
            sys.exit(plan())
        if cmd == "schedule":
            sys.exit(schedule("--apply" in sys.argv))
        if cmd == "sweep":
            sys.exit(sweep("--apply" in sys.argv))
        print(__doc__); sys.exit(2)
    except Exception as e:
        print("ERROR", type(e).__name__, e)
        if "--apply" in sys.argv:
            ledger("The dormant-list reactivation (%s) did not complete (%s); it retries on its next run." % (cmd, type(e).__name__))
        sys.exit(1)
