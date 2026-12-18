#!/usr/bin/env python3
"""printer_lookup.py (2026-12-17, read-only): find store printer models from Intune detected apps + Action1 software."""
import json, os, re, sys, urllib.parse, urllib.request
SECRETS = os.path.expanduser("~/.vp_secrets")
PAT = re.compile(r"(laserjet|officejet|deskjet|envy|hp smart|brother|canon|epson|lexmark|xerox|zebra|star tsp|rollo|dymo|printer|mfc-|hl-l)", re.I)
def http(url, body=None, headers=None):
    req = urllib.request.Request(url, data=body, headers=headers or {})
    return json.load(urllib.request.urlopen(req, timeout=60))
out = {}
try:
    d = json.load(open(os.path.join(SECRETS, "intune_graph_api.json")))
    body = urllib.parse.urlencode({"client_id": d["client_id"], "client_secret": d["client_secret"], "scope": d["scope"], "grant_type": "client_credentials"}).encode()
    tok = http("https://login.microsoftonline.com/%s/oauth2/v2.0/token" % d["tenant_id"], body)["access_token"]
    H = {"Authorization": "Bearer " + tok}
    devs = http("https://graph.microsoft.com/v1.0/deviceManagement/managedDevices?$select=id,deviceName", headers=H)["value"]
    for dv in devs:
        try:
            apps = http("https://graph.microsoft.com/beta/deviceManagement/managedDevices/%s/detectedApps?$select=displayName,version" % dv["id"], headers=H).get("value", [])
        except Exception as e:
            apps = [{"displayName": "ERR " + str(e)[:80]}]
        hits = sorted({a["displayName"] for a in apps if PAT.search(a.get("displayName") or "") or a["displayName"].startswith("ERR")})
        out["intune:" + dv["deviceName"]] = hits
except Exception as e:
    out["intune_error"] = str(e)[:200]
try:
    d = json.load(open(os.path.join(SECRETS, "action1_api.json")))
    body = urllib.parse.urlencode({"client_id": d["client_id"], "client_secret": d["client_secret"]}).encode()
    tok = http(d["api_base"] + "/oauth2/token", body, {"Content-Type": "application/x-www-form-urlencoded"})["access_token"]
    H = {"Authorization": "Bearer " + tok}
    eps = http("%s/endpoints/managed/%s?limit=50" % (d["api_base"], d["org_id"]), headers=H).get("items", [])
    for ep in eps:
        name = ep.get("name") or ep.get("device_name") or ep.get("id")
        hits = []
        for path in ("/installed-software/%s/data?endpoint_id=%s&limit=500", "/endpoints/managed/%s/%s/apps?limit=500"):
            try:
                r = http(d["api_base"] + path % (d["org_id"], ep["id"]), headers=H)
                items = r.get("items", r if isinstance(r, list) else [])
                for it in items:
                    s = json.dumps(it)
                    for m in PAT.finditer(s):
                        nm = it.get("name") or it.get("Name") or it.get("fields", {}).get("Name") or s[:120]
                        hits.append(str(nm)); break
                break
            except Exception as e:
                hits.append("ERR %s %s" % (path.split("/")[1], str(e)[:60]))
        out["action1:" + str(name)] = sorted(set(hits))
except Exception as e:
    out["action1_error"] = str(e)[:200]
print(json.dumps(out, indent=1))
