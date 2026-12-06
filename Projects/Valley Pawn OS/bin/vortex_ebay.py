#!/usr/bin/env python3
"""vortex_ebay.py — the Vortex eBay desk engine (native, every 10 minutes). Built 2026-12-02 on Joshua's
Vortex review: "messaging should be functional, to list an item we should just have to put in the bravo item and
it prepopulates ... the eBay desk saves us a bunch of money."

  1. SYNC (read): for each of the 5 store eBay accounts — buyer messages waiting for a reply (with the
     text), unanswered offers, paid orders to ship (late / today / next), seller level, and sales,
     orders, eBay fees and buyer-paid shipping for this month and last. Sent to Vortex as part "ebay".
  2. ACT (write), only what a store or leadership asked for in Vortex, one action per queued entry:
       reply      -> AddMemberMessageRTQ (answer the buyer's message)
       offer      -> RespondToBestOffer (accept / decline / counter)
       shipped    -> CompleteSale (mark shipped + tracking number)
       listing    -> build a draft (category, item specifics, store's own shipping/return policies copied
                     from its live listings, photos, VerifyAddFixedPriceItem = fees + anything missing),
                     then AddFixedPriceItem when the store taps Publish. SKU = Bravo item number.
                     Best Offer is always OFF (ebay-context hard rule).
     Every write is logged to fleet/state/vortex/ebay_actions.jsonl with the eBay response.
Tokens: ~/.vp_secrets/ebay_store_tokens.py (same as every eBay script). Vortex secret: keychain vp-vortex-ingest.
Failures: one FAILURE_LEDGER row after 6 failed runs in a row. Never Slack.
"""
import datetime as dt, hashlib, html, json, os, re, subprocess, sys, time
import xml.etree.ElementTree as ET
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
from xml.sax.saxutils import escape as X

HOME = os.path.expanduser("~")
OS_DIR = os.path.join(HOME, "Documents/Claude/Projects/Valley Pawn OS")
STATE = os.path.join(OS_DIR, "fleet/state/vortex")
LEDGER = os.path.join(OS_DIR, "fleet/FAILURE_LEDGER.md")
VORTEX = "https://vortex-wq2.pages.dev"
NS = "urn:ebay:apis:eBLBaseComponents"
URL = "https://api.ebay.com/ws/api.dll"
STORES = [("CUL", "Culpeper"), ("HAR", "Harrisonburg"), ("LEX", "Lexington"), ("ROA", "Roanoke"), ("WAY", "Waynesboro")]
EBAY_SENDERS = {"ebay", "ebay@ebay.com", "ebay customer service"}
NOISE_RE = re.compile(r"has been refunded|processing your refund|refund (has been |was )?(issued|sent)", re.I)
CASE_RE = re.compile(r"\bcase\b|dispute|claim|item not received|not as described|money back guarantee|escalat", re.I)
RETURN_RE = re.compile(r"return request|requested a return|wants to return|return (was )?(opened|started)", re.I)
PICKUP_RE = re.compile(r"pickup|pick up|localdelivery|local delivery|instore", re.I)
CONDITIONS = {"New": 1000, "Open box": 1500, "Used — like new": 3000, "Used — good": 3000, "Used — fair": 3000, "For parts": 7000}
os.makedirs(STATE, exist_ok=True)


def now_utc():
    return dt.datetime.now(dt.timezone.utc)


def secret():
    r = subprocess.run(["security", "find-generic-password", "-s", "vp-vortex-ingest", "-w"], capture_output=True, text=True)
    return r.stdout.strip()


def vx(method, path, body=None, raw=False):
    cfg = 'header = "Authorization: Bearer %s"\nheader = "content-type: application/json"\n' % SECRET
    args = ["/usr/bin/curl", "-sS", "--fail-with-body", "-m", "120", "-X", method, "-K", "-", VORTEX + path]
    tmp = None
    if body is not None:
        tmp = os.path.join(STATE, ".vx_body.json")
        with open(tmp, "w") as f:
            json.dump(body, f, separators=(",", ":"))
        args[7:7] = ["--data-binary", "@" + tmp]
    r = subprocess.run(args, input=cfg, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("vortex %s %s: %s %s" % (method, path, r.stderr.strip()[:200], r.stdout.strip()[:200]))
    return r.stdout if raw else json.loads(r.stdout or "{}")


def load_tokens():
    sys.path.insert(0, os.path.join(HOME, ".vp_secrets"))
    from ebay_store_tokens import STORES as TOK, APP_ID, DEV_ID, CERT_ID
    return {s["name"].lower(): s["token"] for s in TOK}, (APP_ID, DEV_ID, CERT_ID)


def call(tok, name, inner, retries=3):
    body = ('<?xml version="1.0" encoding="utf-8"?><%sRequest xmlns="%s">'
            '<RequesterCredentials><eBayAuthToken>%s</eBayAuthToken></RequesterCredentials>%s</%sRequest>'
            % (name, NS, tok, inner, name)).encode()
    h = {"X-EBAY-API-SITEID": "0", "X-EBAY-API-COMPATIBILITY-LEVEL": "1193", "X-EBAY-API-CALL-NAME": name,
         "X-EBAY-API-APP-NAME": KEYS[0], "X-EBAY-API-DEV-NAME": KEYS[1], "X-EBAY-API-CERT-NAME": KEYS[2],
         "X-EBAY-API-IAF-TOKEN": tok, "Content-Type": "text/xml"}
    last = None
    for i in range(retries):
        try:
            return ET.fromstring(urlopen(Request(URL, data=body, headers=h), timeout=90).read().decode("utf-8"))
        except (URLError, HTTPError, ET.ParseError, OSError) as e:
            last = e
            time.sleep(3 * (i + 1))
    raise RuntimeError("%s failed after %d tries: %s" % (name, retries, last))


def q(tag):
    return "{%s}%s" % (NS, tag)


def T(el, path, d=None):
    if el is None:
        return d
    x = el.find(".//" + "/".join(q(p) for p in path.split("/")))
    return x.text.strip() if x is not None and x.text else d


def TT(el, tag):
    return [x.text.strip() for x in el.iter(q(tag)) if x.text and x.text.strip()]


def ack(r):
    return r.findtext(q("Ack"), "")


def errs(r):
    return [{"sev": e.findtext(q("SeverityCode"), ""), "code": e.findtext(q("ErrorCode"), ""), "msg": e.findtext(q("LongMessage"), "") or e.findtext(q("ShortMessage"), "")}
            for e in r.iter(q("Errors"))]


def ts(s):
    try:
        return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except Exception:
        return None


def iso(d):
    return d.strftime("%Y-%m-%dT%H:%M:%S.000Z")


def logw(entry):
    entry["at"] = now_utc().isoformat()
    with open(os.path.join(STATE, "ebay_actions.jsonl"), "a") as f:
        f.write(json.dumps(entry) + "\n")


# ─────────────────────────────────────────── sync
def messages(tok):
    n = now_utc()
    heads, page, pages = [], 1, 1
    while page <= min(pages, 5):
        r = call(tok, "GetMyMessages", "<StartTime>%s</StartTime><EndTime>%s</EndTime><DetailLevel>ReturnHeaders</DetailLevel>"
                 "<Pagination><EntriesPerPage>200</EntriesPerPage><PageNumber>%d</PageNumber></Pagination>"
                 % (iso(n - dt.timedelta(days=14)), iso(n), page))
        for m in r.iter(q("Message")):
            heads.append({"id": T(m, "MessageID"), "sender": T(m, "Sender", ""), "subject": T(m, "Subject", ""),
                          "received": T(m, "ReceiveDate"), "replied": (T(m, "Replied", "") or "").lower() == "true",
                          "item_id": T(m, "ItemID"), "item_title": T(m, "ItemTitle"), "folder": T(m, "Folder/FolderID")})
        pages = int(T(r, "PaginationResult/TotalNumberOfPages", "1") or 1)
        page += 1
    waiting, notices = [], []
    for m in heads:
        s = (m["sender"] or "").strip().lower()
        if s in EBAY_SENDERS or s.startswith("ebay"):
            if NOISE_RE.search(m["subject"]):
                continue
            kind = "Case" if CASE_RE.search(m["subject"]) else "Return" if RETURN_RE.search(m["subject"]) else None
            if kind and (n - (ts(m["received"]) or n)).days <= 7:
                notices.append({"kind": kind, "subject": m["subject"][:140], "received": m["received"], "item_title": m["item_title"]})
        elif m["folder"] in (None, "0") and not m["replied"]:
            waiting.append(m)
    waiting.sort(key=lambda m: m["received"] or "")
    waiting = waiting[:40]
    ids = [m["id"] for m in waiting]
    for i in range(0, len(ids), 10):
        r = call(tok, "GetMyMessages", "<DetailLevel>ReturnMessages</DetailLevel><MessageIDs>%s</MessageIDs>"
                 % "".join("<MessageID>%s</MessageID>" % x for x in ids[i:i + 10]), retries=2)
        for mm in r.iter(q("Message")):
            mid = T(mm, "MessageID")
            txt = T(mm, "Text", "") or ""
            txt = re.sub(r"(?is)<(script|style).*?</\1>", " ", txt)
            txt = html.unescape(re.sub(r"<[^>]+>", " ", txt))
            txt = re.sub(r"\s+", " ", txt).strip()
            g = re.search(r"New message from:\s*\S+\s*\(\s*[\d,]+\s*\)\s*(.+?)(?:\s*-->|\s+Reply\s|$)", txt, re.I)
            for w in waiting:
                if w["id"] == mid:
                    w["text"] = (g.group(1) if g else txt)[:1200]
                    w["ext_id"] = T(mm, "ExternalMessageID")
    return waiting, notices


def orders(tok, days):
    n = now_utc()
    out, page = [], 1
    while page <= 30:
        r = call(tok, "GetOrders", "<CreateTimeFrom>%s</CreateTimeFrom><CreateTimeTo>%s</CreateTimeTo><OrderRole>Seller</OrderRole>"
                 "<OrderStatus>Completed</OrderStatus><DetailLevel>ReturnAll</DetailLevel><Pagination><EntriesPerPage>100</EntriesPerPage>"
                 "<PageNumber>%d</PageNumber></Pagination>" % (iso(n - dt.timedelta(days=days)), iso(n), page))
        if ack(r) not in ("Success", "Warning"):
            raise RuntimeError("GetOrders: %s" % errs(r)[:2])
        out += list(r.iter(q("Order")))
        if (r.findtext(q("HasMoreOrders"), "false") or "").lower() != "true":
            break
        page += 1
    return out


def to_ship(olist):
    n = now_utc()
    res = []
    for o in olist:
        if (T(o, "CancelStatus", "") or "").lower().startswith("cancelcomplete") or not T(o, "PaidTime"):
            continue
        svc = TT(o, "ShippingService")
        if svc and all(PICKUP_RE.search(s) for s in svc):
            continue
        if T(o, "ShippedTime"):
            continue
        hb = [ts(x) for x in TT(o, "HandleByTime")]
        hb = [x for x in hb if x]
        titles = TT(o, "Title")
        res.append({"order": T(o, "OrderID"), "title": (titles[0] if titles else "(item)")[:90] + (" + %d more" % (len(titles) - 1) if len(titles) > 1 else ""),
                    "sku": (TT(o, "SKU") or [""])[0], "buyer": T(o, "BuyerUserID", ""), "paid": T(o, "PaidTime"),
                    "ship_by": min(hb).isoformat() if hb else None, "late": bool(hb and min(hb) <= n),
                    "item_id": (TT(o, "ItemID") or [""])[0], "txn_id": (TT(o, "TransactionID") or [""])[0], "total": float(T(o, "Total", "0") or 0)})
    res.sort(key=lambda x: x["ship_by"] or "9")
    return res


def money(olist):
    """Sales, orders, final value fees and buyer-paid shipping by paid month."""
    by = {}
    for o in olist:
        p = ts(T(o, "PaidTime") or "")
        if not p or (T(o, "CancelStatus", "") or "").lower().startswith("cancelcomplete"):
            continue
        m = p.astimezone(dt.timezone(dt.timedelta(hours=-5))).strftime("%Y-%m")
        b = by.setdefault(m, {"sales": 0.0, "orders": 0, "ship": 0.0})
        b["sales"] += float(T(o, "Total", "0") or 0)
        b["orders"] += 1
        b["ship"] += float(T(o, "ShippingServiceSelected/ShippingServiceCost", "0") or 0)
    out = {m: {k: round(v, 2) if isinstance(v, float) else v for k, v in b.items()} for m, b in by.items()}
    return out


def week(olist):
    """Orders and sales paid since Monday (Eastern) — the eBay units line on the store's weekly goals."""
    et = dt.timezone(dt.timedelta(hours=-5))
    today = now_utc().astimezone(et).date()
    mon = today - dt.timedelta(days=today.weekday())
    n, s = 0, 0.0
    for o in olist:
        p = ts(T(o, "PaidTime") or "")
        if p and p.astimezone(et).date() >= mon and not (T(o, "CancelStatus", "") or "").lower().startswith("cancelcomplete"):
            n += 1; s += float(T(o, "Total", "0") or 0)
    return {"start": mon.isoformat(), "orders": n, "sales": round(s, 2)}


def offers(tok):
    r = call(tok, "GetBestOffers", "<BestOfferStatus>Active</BestOfferStatus><DetailLevel>ReturnAll</DetailLevel>", retries=2)
    out = []
    for it in r.iter(q("ItemBestOffers")):
        iid, title = T(it, "Item/ItemID"), T(it, "Item/Title", "")
        ask = T(it, "Item/BuyItNowPrice") or T(it, "Item/StartPrice")
        for bo in it.iter(q("BestOffer")):
            out.append({"item_id": iid, "title": title[:90], "ask": float(ask or 0), "offer_id": T(bo, "BestOfferID"),
                        "price": float(T(bo, "Price", "0") or 0), "buyer": T(bo, "Buyer/UserID", ""), "expires": T(bo, "ExpirationTime"),
                        "message": (T(bo, "BuyerMessage", "") or "")[:300]})
    return out


LEVELS = {"TOP_RATED": "Top Rated", "ABOVE_STANDARD": "Above Standard", "BELOW_STANDARD": "Below Standard"}


def seller_level(name):
    """eBay seller standards (Sell Analytics API, the store OAuth tokens the monthly ratings sweep uses)."""
    try:
        for d in (os.path.join(HOME, ".vp_secrets"), os.path.join(HOME, "Documents/Claude/Projects/eBay")):
            if d not in sys.path:
                sys.path.insert(0, d)
        from ebay_analytics_auth import access_token
        req = Request("https://api.ebay.com/sell/analytics/v1/seller_standards_profile/PROGRAM_US/CURRENT",
                      headers={"Authorization": "Bearer " + access_token(name.lower()), "Accept": "application/json"})
        d = json.loads(urlopen(req, timeout=30).read().decode())
        below = []
        for m in d.get("metrics", []):
            if m.get("level") == "BELOW_STANDARD":
                below.append(m.get("name") or m.get("metricKey"))
        return {"level": LEVELS.get(d.get("standardsLevel"), d.get("standardsLevel")), "evaluated": (d.get("cycle", {}).get("evaluationDate") or "")[:10], "below": below}
    except Exception as e:
        return {"level": None, "error": str(e)[:120]}


def fees(tok):
    """eBay fees by month from the seller account (GetAccount). None when eBay does not return them."""
    n = now_utc()
    start = (n.replace(day=1) - dt.timedelta(days=1)).replace(day=1, hour=0, minute=0, second=0)
    try:
        out, page = {}, 1
        while page <= 20:
            r = call(tok, "GetAccount", "<AccountHistorySelection>BetweenSpecifiedDates</AccountHistorySelection><BeginDate>%s</BeginDate><EndDate>%s</EndDate>"
                     "<Pagination><EntriesPerPage>2000</EntriesPerPage><PageNumber>%d</PageNumber></Pagination>" % (iso(start), iso(n), page), retries=2)
            if ack(r) not in ("Success", "Warning"):
                return None
            for e in r.iter(q("AccountEntry")):
                typ = T(e, "AccountDetailsEntryType", "") or ""
                d = ts(T(e, "Date") or "")
                if not d or not typ.startswith("Fee"):
                    continue
                m = d.astimezone(dt.timezone(dt.timedelta(hours=-5))).strftime("%Y-%m")
                out[m] = round(out.get(m, 0.0) + float(T(e, "GrossDetailAmount", "0") or 0), 2)
            if (T(r, "HasMoreEntries", "false") or "").lower() != "true":
                break
            page += 1
        return out
    except Exception:
        return None


def txn_fees(tok):
    """Final value fees per sale (GetSellerTransactions with IncludeFinalValueFee), by month ET. None on failure."""
    n = now_utc()
    start = (n.replace(day=1) - dt.timedelta(days=1)).replace(day=1, hour=0, minute=0, second=0)
    et = dt.timezone(dt.timedelta(hours=-5))
    out, seen = {}, set()
    try:
        a = start
        while a < n:
            b = min(a + dt.timedelta(days=29), n)
            page = 1
            while page <= 20:
                r = call(tok, "GetSellerTransactions", "<ModTimeFrom>%s</ModTimeFrom><ModTimeTo>%s</ModTimeTo><IncludeFinalValueFee>true</IncludeFinalValueFee>"
                         "<DetailLevel>ReturnAll</DetailLevel><Pagination><EntriesPerPage>200</EntriesPerPage><PageNumber>%d</PageNumber></Pagination>" % (iso(a), iso(b), page), retries=2)
                if ack(r) not in ("Success", "Warning"):
                    return None
                for t in r.iter(q("Transaction")):
                    tid = (T(t, "TransactionID", "") or "") + "|" + (T(t, "Item/ItemID", "") or "")
                    if tid in seen:
                        continue
                    seen.add(tid)
                    d = ts(T(t, "CreatedDate") or "")
                    if not d:
                        continue
                    f = float(T(t, "FinalValueFee", "0") or 0)
                    m = d.astimezone(et).strftime("%Y-%m")
                    out[m] = round(out.get(m, 0.0) + f, 2)
                if (T(r, "HasMoreTransactions", "false") or "").lower() != "true":
                    break
                page += 1
            a = b
        return out
    except Exception:
        return None


def sync(prev):
    n = now_utc()
    out = {"built": n.isoformat(), "stores": {}}
    hourly = n.minute < 10 or not prev.get("stores")
    for code, name in STORES:
        tok = TOKS.get(name.lower())
        if not tok:
            continue
        st, old = {}, (prev.get("stores") or {}).get(code) or {}
        try:
            st["messages"], st["notices"] = messages(tok)
        except Exception as e:
            st["messages"], st["notices"], st["msg_error"] = old.get("messages", []), old.get("notices", []), str(e)[:150]
        try:
            ol = orders(tok, 62 if hourly else 30)
            st["to_ship"] = to_ship(ol)
            st["week"] = week(ol)
            st["money"] = money(ol) if hourly else old.get("money", {})
        except Exception as e:
            st["to_ship"], st["money"], st["order_error"] = old.get("to_ship", []), old.get("money", {}), str(e)[:150]
        try:
            st["offers"] = offers(tok)
        except Exception as e:
            st["offers"] = old.get("offers", [])
        st["seller"] = seller_level(name) if hourly else old.get("seller", {})
        if hourly:
            fa, ft = fees(tok), txn_fees(tok)
            first = (n.replace(day=1) - dt.timedelta(days=1)).strftime("%Y-%m")
            for m, b in (st.get("money") or {}).items():
                if m < first:
                    b["fees"] = None
                    continue
                vals = [x.get(m) for x in (fa, ft) if x is not None and x.get(m) is not None]
                b["fees"] = round(max(vals), 2) if vals and max(vals) > 0 else (None if b.get("sales") else 0.0)
            st["fee_src"] = {"account": fa, "sales": ft}
        out["stores"][code] = st
    return out


# ─────────────────────────────────────────── actions
def template_item(code, tok):
    """Shipping / return / payment policies and location copied from one of the store's own live listings."""
    cache_p = os.path.join(STATE, "ebay_templates.json")
    cache = json.load(open(cache_p)) if os.path.exists(cache_p) else {}
    if cache.get(code) and cache[code].get("v") == 2 and time.time() - cache[code]["at"] < 7 * 86400:
        return cache[code]
    r = call(tok, "GetMyeBaySelling", "<ActiveList><Include>true</Include><Pagination><EntriesPerPage>5</EntriesPerPage><PageNumber>1</PageNumber></Pagination></ActiveList>")
    iid = T(r, "ActiveList/ItemArray/Item/ItemID")
    if not iid:
        raise RuntimeError("no live listing to copy policies from")
    it = call(tok, "GetItem", "<ItemID>%s</ItemID><DetailLevel>ReturnAll</DetailLevel>" % iid)
    ship, ret = "", ""
    sd = it.find(".//" + q("ShippingDetails"))
    if sd is not None:
        opts = ""
        for o in sd.findall(q("ShippingServiceOptions"))[:3]:
            svc, cost = T(o, "ShippingService"), T(o, "ShippingServiceCost", "0")
            if svc:
                opts += ("<ShippingServiceOptions><ShippingServicePriority>%s</ShippingServicePriority><ShippingService>%s</ShippingService>"
                         "<ShippingServiceCost>%s</ShippingServiceCost><FreeShipping>%s</FreeShipping></ShippingServiceOptions>"
                         % (T(o, "ShippingServicePriority", "1"), svc, cost, T(o, "FreeShipping", "false")))
        if opts:
            ship = "<ShippingDetails><ShippingType>%s</ShippingType>%s</ShippingDetails>" % (T(sd, "ShippingType", "Flat"), opts)
    rp = it.find(".//" + q("ReturnPolicy"))
    if rp is not None and T(rp, "ReturnsAcceptedOption"):
        ret = "<ReturnPolicy><ReturnsAcceptedOption>%s</ReturnsAcceptedOption>" % T(rp, "ReturnsAcceptedOption")
        if T(rp, "ReturnsAcceptedOption") != "ReturnsNotAccepted":
            ret += "".join("<%s>%s</%s>" % (k, T(rp, k), k) for k in ("ReturnsWithinOption", "ShippingCostPaidByOption", "RefundOption") if T(rp, k))
        ret += "</ReturnPolicy>"
    t = {"v": 2, "at": time.time(), "from_item": iid, "ship_xml": ship, "return_xml": ret,
         "shipping_profile": T(it, "SellerProfiles/SellerShippingProfile/ShippingProfileID"),
         "return_profile": T(it, "SellerProfiles/SellerReturnProfile/ReturnProfileID"),
         "payment_profile": T(it, "SellerProfiles/SellerPaymentProfile/PaymentProfileID"),
         "postal": T(it, "Item/PostalCode"), "location": T(it, "Item/Location"), "dispatch": T(it, "Item/DispatchTimeMax", "1")}
    cache[code] = t
    json.dump(cache, open(cache_p, "w"))
    return t


APP_TOKEN = {}


def app_token():
    """Application token (client credentials) for eBay's REST Taxonomy API."""
    import base64
    from urllib.parse import quote
    if APP_TOKEN.get("exp", 0) > time.time() + 60:
        return APP_TOKEN["tok"]
    auth = base64.b64encode(("%s:%s" % (KEYS[0], KEYS[2])).encode()).decode()
    body = ("grant_type=client_credentials&scope=" + quote("https://api.ebay.com/oauth/api_scope")).encode()
    r = json.loads(urlopen(Request("https://api.ebay.com/identity/v1/oauth2/token", data=body, headers={
        "Authorization": "Basic " + auth, "Content-Type": "application/x-www-form-urlencoded"}), timeout=30).read().decode())
    APP_TOKEN.update({"tok": r["access_token"], "exp": time.time() + int(r.get("expires_in", 7200))})
    return APP_TOKEN["tok"]


def suggest_category(tok, title):
    from urllib.parse import quote
    u = "https://api.ebay.com/commerce/taxonomy/v1/category_tree/0/get_category_suggestions?q=" + quote(title[:300])
    d = json.loads(urlopen(Request(u, headers={"Authorization": "Bearer " + app_token(), "Accept": "application/json"}), timeout=30).read().decode())
    for c in d.get("categorySuggestions") or []:
        cat = c.get("category") or {}
        path = [a.get("categoryName") for a in reversed(c.get("categoryTreeNodeAncestors") or [])]
        return cat.get("categoryId"), " > ".join([p for p in path if p] + [cat.get("categoryName", "")])
    return None, None


def item_xml(e, code, tok):
    D = e["data"]
    t = template_item(code, tok)
    cat = D.get("category_id")
    if not cat:
        cat, cname = suggest_category(tok, D["item"])
        D["category_id"], D["category_name"] = cat, cname
        vx("POST", "/api/machine/update", {"id": e["id"], "data": {"category_id": cat, "category_name": cname}})
    pics = ""
    for fid in D.get("photos") or []:
        # eBay copies an https photo link into its own picture hosting when the listing is created
        exp = int(time.time()) + 86400
        sig = hashlib.sha256(("%s.%d.%s" % (fid, exp, SECRET)).encode()).hexdigest()
        pics += "<PictureURL>%s</PictureURL>" % X(VORTEX + "/api/files/%s.jpg?exp=%d&sig=%s" % (fid, exp, sig))
    spec = ""
    for k, v in (D.get("specifics") or {}).items():
        if v:
            spec += "<NameValueList><Name>%s</Name><Value>%s</Value></NameValueList>" % (X(k), X(str(v)))
    desc = "<p>%s</p>" % X(D.get("note") or D["item"]).replace("\n", "<br>")
    if D.get("item_no"):
        desc += "<p style='color:#888'>Item %s</p>" % X(D["item_no"])
    cond = CONDITIONS.get(D.get("condition") or "", 3000)
    prof = (t.get("ship_xml") or "") + (t.get("return_xml") or "")   # store's own shipping/returns when it has no business policies
    if t.get("shipping_profile"):
        prof = ("<SellerProfiles><SellerShippingProfile><ShippingProfileID>%s</ShippingProfileID></SellerShippingProfile>"
                "<SellerReturnProfile><ReturnProfileID>%s</ReturnProfileID></SellerReturnProfile>"
                "<SellerPaymentProfile><PaymentProfileID>%s</PaymentProfileID></SellerPaymentProfile></SellerProfiles>"
                % (t["shipping_profile"], t["return_profile"], t["payment_profile"]))
    return ("<Item><Title>%s</Title><Description><![CDATA[%s]]></Description><PrimaryCategory><CategoryID>%s</CategoryID></PrimaryCategory>"
            "<StartPrice>%.2f</StartPrice><CategoryMappingAllowed>true</CategoryMappingAllowed><ConditionID>%d</ConditionID>%s"
            "<Country>US</Country><Currency>USD</Currency><PostalCode>%s</PostalCode><Location>%s</Location><DispatchTimeMax>%s</DispatchTimeMax>"
            "<ListingDuration>GTC</ListingDuration><ListingType>FixedPriceItem</ListingType><Quantity>1</Quantity><SKU>%s</SKU>"
            "<BestOfferDetails><BestOfferEnabled>false</BestOfferEnabled></BestOfferDetails>"
            "<PictureDetails>%s</PictureDetails><ItemSpecifics>%s</ItemSpecifics>%s</Item>"
            % (X(D["item"][:80]), desc, cat, float(D.get("price") or 0), cond,
               ("<ConditionDescription>%s</ConditionDescription>" % X(D["condition"])) if cond == 3000 else "",
               X(t.get("postal") or ""), X(t.get("location") or ""), X(t.get("dispatch") or "1"), X(D.get("item_no") or ""), pics, spec, prof))


EPS = {}


def eps(url, tok, fid):
    """Photo -> eBay picture hosting (UploadSiteHostedPictures from a short-lived signed Vortex link)."""
    cache_p = os.path.join(STATE, "ebay_eps.json")
    if not EPS and os.path.exists(cache_p):
        EPS.update(json.load(open(cache_p)))
    if fid in EPS:
        return EPS[fid]
    r = call(tok, "UploadSiteHostedPictures", "<ExternalPictureURL>%s</ExternalPictureURL><PictureSet>Supersize</PictureSet>" % X(url))
    u = T(r, "SiteHostedPictureDetails/FullURL")
    if not u:
        raise RuntimeError("photo upload: %s" % errs(r)[:2])
    EPS[fid] = u
    json.dump(EPS, open(cache_p, "w"))
    return u


def missing_specifics(errors_):
    out = []
    for e in errors_:
        m = re.search(r"item specific\s+(.+?)\s+is missing", e["msg"].replace("\u00a0", " "), re.I)
        if m:
            out.append(m.group(1).strip())
    return out


def do_listing(e):
    code = e["store"]
    tok = TOKS[dict(STORES)[code].lower()]
    D = e["data"]
    if e["status"] in ("requested", "draft_again"):
        try:
            x = item_xml(e, code, tok)
            r = call(tok, "VerifyAddFixedPriceItem", x)
            ee = errs(r)
            fees = sum(float(f.findtext(q("Fee"), "0") or 0) for f in r.iter(q("Fee")) if (f.findtext(q("Name"), "") or "") != "ListingFee")
            need = missing_specifics(ee)
            hard = [z for z in ee if z["sev"] == "Error"]
            patch = {"category_id": D.get("category_id"), "category_name": D.get("category_name"), "fees_est": round(fees, 2),
                     "needs": need, "problems": [z["msg"][:200] for z in hard if not missing_specifics([z])], "warnings": [z["msg"][:200] for z in ee if z["sev"] == "Warning"][:3]}
            vx("POST", "/api/machine/update", {"id": e["id"], "status": "draft" if not hard else "needs", "data": patch})
            logw({"action": "verify", "store": code, "entry": e["id"], "ack": ack(r), "errors": ee[:5]})
        except Exception as ex:
            vx("POST", "/api/machine/update", {"id": e["id"], "status": "needs", "data": {"problems": [str(ex)[:200]]}})
    elif e["status"] == "publish":
        r = call(tok, "AddFixedPriceItem", item_xml(e, code, tok))
        iid = T(r, "ItemID")
        logw({"action": "publish", "store": code, "entry": e["id"], "ack": ack(r), "item_id": iid, "errors": errs(r)[:5]})
        if iid:
            vx("POST", "/api/machine/update", {"id": e["id"], "status": "live", "data": {"ebay_item": iid, "url": "https://www.ebay.com/itm/%s" % iid, "live_at": now_utc().isoformat()}})
        else:
            vx("POST", "/api/machine/update", {"id": e["id"], "status": "needs", "data": {"problems": [z["msg"][:200] for z in errs(r) if z["sev"] == "Error"][:4]}})


def do_action(e):
    D, code = e["data"], e["store"]
    tok = TOKS[dict(STORES)[code].lower()]
    a = D.get("action")
    if a == "reply":
        inner = ("%s<MemberMessage><Body>%s</Body><DisplayToPublic>false</DisplayToPublic><EmailCopyToSender>true</EmailCopyToSender>"
                 "<ParentMessageID>%s</ParentMessageID><RecipientID>%s</RecipientID></MemberMessage>"
                 % (("<ItemID>%s</ItemID>" % X(D["item_id"])) if D.get("item_id") else "", X(D["body"][:2000]), X(D["ext_id"]), X(D["buyer"])))
        r = call(tok, "AddMemberMessageRTQ", inner)
    elif a == "offer":
        inner = ("<ItemID>%s</ItemID><BestOfferID>%s</BestOfferID><Action>%s</Action>%s%s"
                 % (X(D["item_id"]), X(D["offer_id"]), D["choice"],
                    ("<CounterOfferPrice currencyID=\"USD\">%.2f</CounterOfferPrice><CounterOfferQuantity>1</CounterOfferQuantity>" % float(D["counter"])) if D["choice"] == "Counter" else "",
                    ("<SellerResponse>%s</SellerResponse>" % X(D.get("note") or "")) if D.get("note") else ""))
        r = call(tok, "RespondToBestOffer", inner)
    elif a == "shipped":
        trk = ("<Shipment><ShipmentTrackingDetails><ShipmentTrackingNumber>%s</ShipmentTrackingNumber><ShippingCarrierUsed>%s</ShippingCarrierUsed>"
               "</ShipmentTrackingDetails></Shipment>" % (X(D["tracking"]), X(D.get("carrier") or "USPS"))) if D.get("tracking") else ""
        r = call(tok, "CompleteSale", "<OrderID>%s</OrderID><Shipped>true</Shipped>%s" % (X(D["order"]), trk))
    else:
        vx("POST", "/api/machine/update", {"id": e["id"], "status": "failed", "data": {"result": "unknown action"}})
        return
    ok = ack(r) in ("Success", "Warning")
    logw({"action": a, "store": code, "entry": e["id"], "ack": ack(r), "errors": errs(r)[:3]})
    vx("POST", "/api/machine/update", {"id": e["id"], "status": "done" if ok else "failed",
                                        "data": {"result": "Sent to eBay" if ok else "; ".join(z["msg"][:160] for z in errs(r) if z["sev"] == "Error")[:300]}})


RECEIPT_Q = """This is a photo of a Valley Pawn (Bravo POS) RETURN receipt, possibly with a handwritten return form.
Read it and answer with JSON only:
{"item_no": "inventory number like VP4012345 (or null)", "description": "item description", "refund": number (the amount refunded to the customer, positive),
 "purchase_date": "YYYY-MM-DD the item was originally sold, or null", "return_date": "YYYY-MM-DD of this return, or null",
 "reason": "the return reason written on it, or null", "customer": "customer name or null", "tender": "how the refund was paid (Cash, Store credit, Card...) or null",
 "readable": true/false}
Use null for anything you cannot read. Never guess numbers."""


def do_return(e):
    """Read the Bravo return receipt photo a store took in Vortex and fill in the return (Joshua 12/2: print the
    receipt, take a picture, confirm — less to type)."""
    import base64
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import vp_ai
    D = e.get("data") or {}
    pics = (D.get("receipt") or [])[:2] or (D.get("photos") or [])[:1]
    content = []
    for fid in pics:
        r = subprocess.run(["/usr/bin/curl", "-sS", "--fail", "-m", "60", "-K", "-", VORTEX + "/api/files/" + fid],
                           input='header = "Authorization: Bearer %s"\n' % SECRET, capture_output=True)
        if r.returncode != 0 or not r.stdout:
            raise RuntimeError("could not fetch receipt photo")
        content.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.b64encode(r.stdout).decode()}})
    if not content:
        vx("POST", "/api/machine/update", {"id": e["id"], "status": "logged", "data": {"read": {"ok": False, "why": "no receipt photo"}}})
        return
    content.append({"type": "text", "text": RECEIPT_Q})
    ans = vp_ai.ask_json(RECEIPT_Q, content=content, max_tokens=600)
    upd = {"read": {"ok": bool(ans.get("readable")), "at": now_utc().isoformat()}}
    for k in ("item_no", "description", "purchase_date", "reason", "customer"):
        if ans.get(k) and not D.get(k):
            upd[k] = str(ans[k])[:200]
    if ans.get("refund") not in (None, "") and not D.get("refund"):
        try:
            upd["refund"] = round(abs(float(str(ans["refund"]).replace("$", "").replace(",", ""))), 2)
        except ValueError:
            pass
    if ans.get("tender") and not D.get("method"):
        upd["method"] = str(ans["tender"])[:40]
    vx("POST", "/api/machine/update", {"id": e["id"], "status": "logged", "data": upd})
    logw({"action": "return_read", "store": e.get("store"), "entry": e["id"], "ok": upd["read"]["ok"]})


def main():
    global SECRET, TOKS, KEYS
    st_p = os.path.join(STATE, "ebay_state.json")
    st = json.load(open(st_p)) if os.path.exists(st_p) else {}
    SECRET = secret()
    TOKS, KEYS = load_tokens()
    errors_ = []
    try:
        for e in vx("GET", "/api/machine/queue").get("entries", []):
            if e.get("kind") not in ("ebay", "ebay_action", "return"):
                continue                  # Ask Goldilocks questions belong to vortex-live
            try:
                (do_listing if e["kind"] == "ebay" else do_return if e["kind"] == "return" else do_action)(e)
            except Exception as ex:
                errors_.append(str(ex)[:150])
                try:
                    vx("POST", "/api/machine/update", {"id": e["id"], "status": "needs" if e["kind"] == "ebay" else "logged" if e["kind"] == "return" else "failed", "data": {"problems": [str(ex)[:200]], "result": str(ex)[:200]}})
                except Exception:
                    pass
    except Exception as ex:
        errors_.append("queue: " + str(ex)[:150])
    prev_p = os.path.join(STATE, "ebay_last.json")
    prev = json.load(open(prev_p)) if os.path.exists(prev_p) else {}
    try:
        data = sync(prev)
        json.dump(data, open(prev_p, "w"))
        vx("POST", "/api/ingest", {"parts": {"ebay": data}})
    except Exception as ex:
        errors_.append("sync: " + str(ex)[:150])
    st["fails"] = st.get("fails", 0) + 1 if errors_ else 0
    st["last_errors"] = errors_
    st["last_run"] = now_utc().isoformat()
    if st["fails"] >= 6 and not st.get("ledgered"):
        with open(LEDGER, "a") as f:
            f.write("| %s (native) | vortex-ebay | The Vortex eBay desk could not reach eBay or Vortex for an hour (%s) | NEEDS_HUMAN: no | OPEN |\n"
                    % (dt.datetime.now().strftime("%Y-%m-%d %H:%M"), "; ".join(errors_)[:150]))
        st["ledgered"] = True
    if not errors_:
        st["ledgered"] = False
    json.dump(st, open(st_p, "w"))
    print("ok" if not errors_ else "errors: %s" % errors_)


if __name__ == "__main__":
    main()
