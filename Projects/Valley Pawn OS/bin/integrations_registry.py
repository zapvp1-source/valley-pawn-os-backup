#!/usr/bin/env python3
"""integrations_registry.py — daily (06:31) build of INTEGRATIONS_REGISTRY.md: every system Claude reaches
WITHOUT a browser, where its key lives (location only, never the value), and whether the key works TODAY.
Also lists anything found in ~/.vp_secrets or the Keychain (vp-*) that is not yet in the catalog, and the
systems that are browser-only and why. Additive: new file, reads fleet/integrations_catalog.json.
Failures -> one FAILURE_LEDGER row (Rule 16, no Slack). Changes vs yesterday -> one CHANGELOG line.
READ-ONLY against every vendor: token requests and GETs only."""
import datetime as dt, json, os, re, subprocess, urllib.parse, urllib.request

HOME = os.path.expanduser("~")
OS_DIR = os.path.join(HOME, "Documents/Claude/Projects/Valley Pawn OS")
SECRETS = os.path.join(HOME, ".vp_secrets")
CAT = os.path.join(OS_DIR, "fleet/integrations_catalog.json")
OUT = os.path.join(OS_DIR, "INTEGRATIONS_REGISTRY.md")
SNAP = os.path.join(OS_DIR, "fleet/state/integrations_registry.json")
LEDGER = os.path.join(OS_DIR, "fleet/FAILURE_LEDGER.md")
CHANGELOG = os.path.join(OS_DIR, "CHANGELOG.md")
NOW = dt.datetime.now()
UA = {"User-Agent": "ValleyPawnOps/1.0"}


def http(url, data=None, headers=None, timeout=30):
    req = urllib.request.Request(url, data=data, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def t_action1():
    d = json.load(open(os.path.join(SECRETS, "action1_api.json")))
    body = urllib.parse.urlencode({"client_id": d["client_id"], "client_secret": d["client_secret"]}).encode()
    tok = http(d["api_base"] + "/oauth2/token", body, {"Content-Type": "application/x-www-form-urlencoded"})["access_token"]
    e = http("%s/endpoints/managed/%s?limit=50" % (d["api_base"], d["org_id"]), headers={"Authorization": "Bearer " + tok})
    items = e.get("items", [])
    return "OK — %d PCs, %d connected" % (len(items), sum(1 for x in items if x.get("status") == "Connected"))


def t_intune():
    d = json.load(open(os.path.join(SECRETS, "intune_graph_api.json")))
    body = urllib.parse.urlencode({"client_id": d["client_id"], "client_secret": d["client_secret"],
                                   "scope": d["scope"], "grant_type": "client_credentials"}).encode()
    tok = http("https://login.microsoftonline.com/%s/oauth2/v2.0/token" % d["tenant_id"], body)["access_token"]
    v = http("https://graph.microsoft.com/v1.0/deviceManagement/managedDevices?$select=deviceName,complianceState",
             headers={"Authorization": "Bearer " + tok})["value"]
    return "OK — %d PCs, %d compliant" % (len(v), sum(1 for x in v if x.get("complianceState") == "compliant"))


def keychain(service):
    return subprocess.run(["security", "find-generic-password", "-s", service, "-w"],
                          capture_output=True, text=True).stdout.strip()


def t_chekkit():
    today = dt.date.today(); frm = today - dt.timedelta(days=7)
    ok, bad = [], []
    for code in ("CUL", "WAY", "HAR", "LEX", "ROA"):
        tok = keychain("vp-chekkit-token-" + code)
        if not tok:
            bad.append(code + " missing"); continue
        try:
            http("https://api.chekkit.io/v1/leaderboard?from=%s&to=%s" % (frm, today), headers={"Authorization": "Bearer " + tok})
            ok.append(code)
        except Exception as e:
            bad.append("%s %s" % (code, str(e)[:40]))
    if bad:
        raise RuntimeError("; ".join(bad) + (" (OK: %s)" % ",".join(ok) if ok else ""))
    return "OK — all 5 stores"


def t_mercury():
    tok = open(os.path.join(SECRETS, "mercury_token")).read().strip()
    a = http("https://api.mercury.com/api/v1/accounts", headers={"Authorization": "Bearer " + tok})
    return "OK — %d accounts" % len(a.get("accounts", []))


TESTS = {"action1": t_action1, "intune": t_intune, "chekkit": t_chekkit, "mercury": t_mercury}


def found_keys():
    files = sorted(n for n in os.listdir(SECRETS) if not n.startswith(".") and n != "__pycache__"
                   and not n.endswith(".save")) if os.path.isdir(SECRETS) else []
    dump = subprocess.run(["security", "dump-keychain"], capture_output=True, text=True).stdout
    kc = sorted(set(re.findall(r'"svce"<blob>="(vp-[^"]+)"', dump)))
    return files, kc


def main():
    cat = json.load(open(CAT))
    rows, fails = [], []
    for s in cat["systems"]:
        res = "present (no automatic test)"
        if s.get("test") in TESTS:
            try:
                res = TESTS[s["test"]]()
            except Exception as e:
                res = "FAIL — %s" % str(e)[:120]
                fails.append(s["system"])
        exp = s.get("expires")
        if exp:
            days = (dt.date.fromisoformat(exp) - dt.date.today()).days
            res += " · expires %s (%d days)" % (exp, days)
            if days < 30:
                fails.append(s["system"] + " key expires in %d days" % days)
        rows.append((s, res))
    files, kc = found_keys()
    cat_text = json.dumps(cat)
    unlisted = [f for f in files if f not in cat_text and not any(f.startswith(p.rstrip("*")) for p in re.findall(r"\.vp_secrets/([^ ,\"()]+)", cat_text))]
    unlisted += [k for k in kc if k not in cat_text and not k.startswith("vp-chekkit-token-")]

    L = ["# Integrations Registry — what Claude reaches WITHOUT a browser",
         "",
         "<!-- machine generated daily 06:31 by bin/integrations_registry.py from fleet/integrations_catalog.json. Edit the catalog, not this file. -->",
         "**Refreshed %s.** Read this before saying any system needs a browser, a login, or \"has no API\". Key values are never written here — locations only." % NOW.strftime("%Y-%m-%d %H:%M"),
         "",
         "## Reached by key or connector",
         "", "| System | Key location | What it can do | Test today | Capability doc | Since |", "|---|---|---|---|---|---|"]
    for s, res in rows:
        L.append("| %s | `%s` | %s | %s | %s | %s |" % (s["system"], s["where"], s["access"], res, s.get("doc", ""), s.get("since", "")))
    L += ["", "## Browser-only (and why)", "", "| System | Why |", "|---|---|"]
    L += ["| %s | %s |" % (b["system"], b["why"]) for b in cat["browser_only"]]
    L += ["", "## Found on the Mac but NOT in the catalog", ""]
    L += ["- `%s` — add a row to fleet/integrations_catalog.json" % u for u in unlisted] or ["- none"]
    L += ["", "## Rule for every session",
          "When you add a key, token, API or connector: (1) store it in ~/.vp_secrets (chmod 600) or the Keychain (vp-*), (2) add a row to fleet/integrations_catalog.json the same day, (3) one CHANGELOG line. This file rebuilds itself the next morning."]
    open(OUT, "w").write("\n".join(L) + "\n")

    state = {"date": dt.date.today().isoformat(), "fails": fails, "unlisted": unlisted,
             "systems": [s["system"] for s, _ in rows]}
    old = {}
    try:
        old = json.load(open(SNAP))
    except Exception:
        pass
    os.makedirs(os.path.dirname(SNAP), exist_ok=True)
    json.dump(state, open(SNAP, "w"), indent=1)
    newfail = sorted(set(fails) - set(old.get("fails", [])))
    if newfail:
        with open(LEDGER, "a") as f:
            f.write("| %s (native) | integrations-registry | Key check failed: %s | NEEDS_HUMAN: no | OPEN |\n"
                    % (NOW.strftime("%Y-%m-%d %H:%M ET"), "; ".join(newfail)))
    added = sorted(set(state["systems"]) - set(old.get("systems", [])))
    newun = sorted(set(unlisted) - set(old.get("unlisted", [])))
    if old and (added or newfail or newun):
        with open(CHANGELOG, "a") as f:
            f.write("\n- %s integrations-registry: added %s; failing %s; uncatalogued %s\n"
                    % (NOW.strftime("%Y-%m-%d %H:%M"), added or "none", newfail or "none", newun or "none"))
    print("rows=%d fails=%s unlisted=%s" % (len(rows), fails, unlisted))


if __name__ == "__main__":
    main()
