#!/usr/bin/env python3
"""pc_fleet_status.py (2026-12-22, READ-ONLY): store PC fleet status from the Action1 (Enterprise
Viewer) and Intune/Graph read-only keys in ~/.vp_secrets. No browser, no sign-in, changes nothing
on any PC. Writes fleet/state/pc_fleet_status.json (raw answers, no secrets).
  --discover : print the shape (keys + first item, truncated) of each API answer and write nothing."""
import json, os, sys, time, urllib.parse, urllib.request, urllib.error
OS_DIR = os.path.expanduser("~/Documents/Claude/Projects/Valley Pawn OS")
SECRETS = os.path.expanduser("~/.vp_secrets")
STATE = os.path.join(OS_DIR, "fleet", "state")
DISCOVER = "--discover" in sys.argv


def http(url, body=None, headers=None):
    req = urllib.request.Request(url, data=body, headers=headers or {})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def get_all(url, H, cap=20):
    items, n = [], 0
    while url and n < cap:
        r = http(url, headers=H)
        n += 1
        if isinstance(r, list):
            items += r
            break
        items += r.get("items", r.get("value", []))
        url = r.get("next_page") or r.get("@odata.nextLink")
    return items


def shape(label, fn):
    try:
        r = fn()
        if isinstance(r, dict):
            its = r.get("items", r.get("value"))
            n = len(its) if isinstance(its, list) else "-"
            print("== %s: dict keys=%s n=%s" % (label, sorted(r.keys())[:20], n))
            if isinstance(its, list) and its:
                print(json.dumps(its[0], default=str)[:1800])
            elif not isinstance(its, list):
                print(json.dumps(r, default=str)[:1200])
        else:
            print("== %s: list n=%d" % (label, len(r)))
            if r:
                print(json.dumps(r[0], default=str)[:1800])
    except urllib.error.HTTPError as e:
        print("== %s: HTTP %s %s" % (label, e.code, e.read()[:200]))
    except Exception as e:
        print("== %s: ERR %s" % (label, str(e)[:200]))


out = {"generated": time.strftime("%Y-%m-%d %H:%M:%S"), "errors": []}

# ---------- Action1 (read-only Enterprise Viewer key) ----------
try:
    d = json.load(open(os.path.join(SECRETS, "action1_api.json")))
    body = urllib.parse.urlencode({"client_id": d["client_id"], "client_secret": d["client_secret"]}).encode()
    tok = http(d["api_base"] + "/oauth2/token", body,
               {"Content-Type": "application/x-www-form-urlencoded"})["access_token"]
    H = {"Authorization": "Bearer " + tok}
    B, O = d["api_base"], d["org_id"]
    if DISCOVER:
        for label, path in [("a1 endpoints", "/endpoints/managed/%s?limit=50" % O),
                            ("a1 automation instances", "/automations/instances/%s?limit=10" % O),
                            ("a1 automation schedules", "/automations/schedules/%s?limit=20" % O),
                            ("a1 updates", "/updates/%s?limit=5" % O),
                            ("a1 vulnerabilities", "/vulnerabilities/%s?limit=5" % O)]:
            shape(label, lambda p=path: http(B + p, headers=H))
    else:
        out["a1_endpoints"] = get_all("%s/endpoints/managed/%s?limit=50" % (B, O), H)
        out["a1_missing"] = {}
        for ep in out["a1_endpoints"]:
            try:
                out["a1_missing"][ep.get("name")] = get_all("%s/endpoints/managed/%s/%s/missing-updates?limit=200" % (B, O, ep["id"]), H, cap=2)
            except Exception as e:
                out["a1_missing"][ep.get("name")] = "ERR %s" % str(e)[:100]
        out["a1_vulns_by_pc"] = {}
        for ep in out["a1_endpoints"]:
            got = None
            for path in ("/vulnerabilities/%s?endpoint_id=%s&limit=200" % (O, ep["id"]),
                         "/endpoints/managed/%s/%s/vulnerabilities?limit=200" % (O, ep["id"])):
                try:
                    got = get_all(B + path, H, cap=2); break
                except Exception as e:
                    got = "ERR %s" % str(e)[:80]
            out["a1_vulns_by_pc"][ep.get("name")] = got
        for key, path in [("a1_instances", "/automations/instances/%s?limit=30" % O),
                          ("a1_schedules", "/automations/schedules/%s?limit=50" % O),
                          ("a1_updates", "/updates/%s?limit=200" % O),
                          ("a1_vulns", "/vulnerabilities/%s?limit=200" % O)]:
            try:
                out[key] = get_all(B + path, H, cap=1)
            except Exception as e:
                out["errors"].append("%s: %s" % (key, str(e)[:120]))
except Exception as e:
    out["errors"].append("action1: %s" % str(e)[:200])
    print("action1 ERR", str(e)[:200])

# ---------- Intune / Microsoft Graph (read-only app) ----------
try:
    d = json.load(open(os.path.join(SECRETS, "intune_graph_api.json")))
    body = urllib.parse.urlencode({"client_id": d["client_id"], "client_secret": d["client_secret"],
                                   "scope": d["scope"], "grant_type": "client_credentials"}).encode()
    tok = http("https://login.microsoftonline.com/%s/oauth2/v2.0/token" % d["tenant_id"], body)["access_token"]
    H = {"Authorization": "Bearer " + tok}
    G = "https://graph.microsoft.com/v1.0/deviceManagement/managedDevices"
    if DISCOVER:
        shape("intune devices", lambda: http(G + "?$top=2", headers=H))
    else:
        out["intune_devices"] = get_all(G, H)
except Exception as e:
    out["errors"].append("intune: %s" % str(e)[:200])
    print("intune ERR", str(e)[:200])

if DISCOVER:
    sys.exit(0)
os.makedirs(STATE, exist_ok=True)
json.dump(out, open(os.path.join(STATE, "pc_fleet_status.json"), "w"), indent=1, default=str)

# ---------- plain report ----------
def sev(u):
    return ((u.get("versions") or [{}])[0].get("security_severity") or "")
intune = {x["deviceName"].lower(): x for x in out.get("intune_devices", [])}
L = ["# Store PC fleet status", "", "Generated %s (Mac Studio, read-only keys; nothing on the PCs is changed)." % out["generated"], ""]
if out["errors"]:
    L += ["**Errors this run:** " + "; ".join(out["errors"]), ""]
L += ["| PC | Action1 | Last restart (UTC) | Restart needed | Critical updates missing | Other updates missing | Security holes (critical 9+) | Intune | Encrypted | Free disk |",
      "|---|---|---|---|---|---|---|---|---|---|"]
for e in sorted(out.get("a1_endpoints", []), key=lambda e: e.get("name", "").lower()):
    n = e.get("name", "?")
    mu = out.get("a1_missing", {}).get(n)
    crit = [u.get("name") for u in mu if sev(u) == "Critical"] if isinstance(mu, list) else None
    other = (len(mu) - len(crit)) if isinstance(mu, list) else "?"
    v = out.get("a1_vulns_by_pc", {}).get(n)
    if isinstance(v, list):
        hi = sum(1 for x in v if float(x.get("cvss_score") or 0) >= 9)
        vs = "%d (%d)" % (len(v), hi)
    else:
        vs = "?"
    i = intune.get(n.lower(), {})
    free = i.get("freeStorageSpaceInBytes")
    L.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
        n, e.get("status"), e.get("last_boot_time"), e.get("reboot_required"),
        (", ".join(crit) if crit else "none") if crit is not None else "?", other, vs,
        i.get("complianceState", "not in Intune"), i.get("isEncrypted", "?"),
        ("%.0f GB" % (free / 1e9)) if free else "?"))
L += ["", "## Last Action1 runs", ""]
for x in out.get("a1_instances", [])[:8]:
    L.append("- %s | %s | %s%% | %s" % (x.get("start_time"), x.get("status"), x.get("percent_completed"), x.get("name")))
open(os.path.join(OS_DIR, "fleet", "PC_FLEET_STATUS.md"), "w").write("\n".join(L) + "\n")
with open(os.path.join(STATE, "pc_fleet_history.jsonl"), "a") as f:
    f.write(json.dumps({"t": out["generated"], "pcs": {e.get("name"): {"status": e.get("status"), "boot": e.get("last_boot_time"),
            "missing": len(out.get("a1_missing", {}).get(e.get("name")) or []) if isinstance(out.get("a1_missing", {}).get(e.get("name")), list) else None}
            for e in out.get("a1_endpoints", [])}}) + "\n")
print("wrote pc_fleet_status.json + PC_FLEET_STATUS.md: a1=%d intune=%d errors=%s" % (
    len(out.get("a1_endpoints", [])), len(out.get("intune_devices", [])), out["errors"]))
