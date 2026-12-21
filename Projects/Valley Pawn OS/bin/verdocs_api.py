#!/usr/bin/env python3
"""verdocs_api.py — Verdocs e-signature through the API, no browser sign-in (2026-12-20, Joshua: "yes on the
Verdocs API"). Key: Verdocs > Settings > API Keys & MCP > "Mac Studio fleet - Bald Rock agreements (2026-12-20)"
(Personal, acts as Joshua Davis). client_id below is an identifier, not a secret; the secret lives ONLY in
~/.vp_secrets/verdocs.json (client_secret), put there by bin/secret_from_clipboard.sh. Never prints the secret/token.

  verdocs_api.py auth-test                       token + template list (id, name)
  verdocs_api.py envelopes [N]                   newest N envelopes: created, status, name, id
  verdocs_api.py get <envelope_id>               envelope + recipients (status, email, role)
  verdocs_api.py send --template T --name "282 Bald Rock Rd Rental Agreement - First Last" --role Guest
        --first F --last L --email E [--dry-run] [--no-contact]
  verdocs_api.py profile | profile-fix           show Joshua's Verdocs profile name / set it back to Joshua Davis
                                                 (an Airbnb send to the jdavis@ placeholder renames it to the guest)
Exit 0 ok, 2 usage, 3 API error."""
import json, os, sys, urllib.request, urllib.error
BASE = "https://api.verdocs.com/v2"
CLIENT_ID = os.environ.get("VERDOCS_CLIENT_ID", "fhxmy5yhmw94nd7b3iwel86pkhq2by7xsi6xg6ngue2zuq35")
SECRETS = os.path.expanduser("~/.vp_secrets/verdocs.json")


def call(method, path, body=None, token=None):
    req = urllib.request.Request(BASE + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None)
    req.add_header("content-type", "application/json")
    req.add_header("accept", "application/json")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            t = r.read().decode()
            return r.status, (json.loads(t) if t.strip() else {})
    except urllib.error.HTTPError as e:
        t = e.read().decode()[:600]
        return e.code, {"error": t}


def token():
    sec = json.load(open(SECRETS))["client_secret"]
    st, r = call("POST", "/oauth2/token", {"grant_type": "client_credentials", "client_id": CLIENT_ID, "client_secret": sec})
    if st != 200 or "access_token" not in r:
        print("AUTH FAILED", st, str(r.get("error", ""))[:300]); sys.exit(3)
    return r["access_token"]


def arg(a, name, default=None):
    return a[a.index(name) + 1] if name in a else default


def rows(r):
    if isinstance(r, list): return r
    for k in ("templates", "envelopes", "records", "data", "items"):
        if isinstance(r.get(k), list): return r[k]
    return []


def main(a):
    if not a: print(__doc__); return 2
    tk = token()
    if a[0] == "auth-test":
        st, r = call("GET", "/templates", token=tk)
        print("auth ok; GET /templates ->", st, "| keys:", list(r)[:8] if isinstance(r, dict) else "list")
        for t in rows(r): print(" ", t.get("id"), "|", t.get("name"), "| roles:", [x.get("name") for x in (t.get("roles") or [])])
        return 0 if st == 200 else 3
    if a[0] == "envelopes":
        st, r = call("GET", "/envelopes?rows=%s&sort_by=created_at&ascending=false" % (a[1] if len(a) > 1 else "15"), token=tk)
        print("GET /envelopes ->", st, "" if st == 200 else r)
        for e in rows(r): print(" ", (e.get("created_at") or "")[:16], "|", e.get("status"), "|", e.get("name"), "|", e.get("id"))
        return 0 if st == 200 else 3
    if a[0] == "get" and len(a) > 1:
        st, e = call("GET", "/envelopes/" + a[1], token=tk)
        print("GET ->", st, "|", e.get("name"), "|", e.get("status"), "" if st == 200 else e)
        for rc in e.get("recipients") or []:
            print("  recipient:", {k: rc.get(k) for k in ("role_name", "first_name", "last_name", "email", "status", "delivery_method") if k in rc},
                  "| other keys:", [k for k in rc if "link" in k.lower() or "url" in k.lower() or "token" in k.lower()])
        return 0 if st == 200 else 3
    if a[0] in ("profile", "profile-fix"):
        st, r = call("GET", "/profiles", token=tk)
        ps = rows(r) if not isinstance(r, list) else r
        if isinstance(r, dict) and not ps and r.get("id"): ps = [r]
        print("GET /profiles ->", st, "" if st == 200 else r)
        for pr in ps:
            print("  profile:", pr.get("id"), "|", pr.get("first_name"), pr.get("last_name"), "|", pr.get("email"), "| current:", pr.get("current"))
            if a[0] == "profile-fix" and (pr.get("email") or "").lower() == "jdavis@fcfpawn.com" and (pr.get("first_name"), pr.get("last_name")) != ("Joshua", "Davis"):
                s2, r2 = call("PATCH", "/profiles/" + pr["id"], {"first_name": "Joshua", "last_name": "Davis"}, token=tk)
                print("  renamed back to Joshua Davis ->", s2, "" if s2 == 200 else r2)
        return 0 if st == 200 else 3
    if a[0] == "send":
        need = {k: arg(a, "--" + k) for k in ("template", "name", "first", "last", "email")}
        if not all(need.values()): print("missing:", [k for k, v in need.items() if not v]); return 2
        body = {"template_id": need["template"], "name": need["name"],
                "recipients": [{"role_name": arg(a, "--role", "Guest"), "first_name": need["first"],
                                "last_name": need["last"], "email": need["email"]}]}
        if "--dry-run" in a: body["dry_run"] = True
        if "--no-contact" in a: body["no_contact"] = True
        st, r = call("POST", "/envelopes", body, token=tk)
        print("POST /envelopes%s ->" % (" (dry run)" if "--dry-run" in a else ""), st)
        if st not in (200, 201): print(" ", r); return 3
        print("  id:", r.get("id"), "| status:", r.get("status"), "| name:", r.get("name"), "| keys:", list(r)[:25])
        return 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
