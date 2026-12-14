#!/bin/bash
# Brings the "Work" Chrome profile to the front on the fullcirclepawn add-account sign-in page, for Joshua to sign in himself (new Mac setup 2026-12-12).
LS="$HOME/Library/Application Support/Google/Chrome/Local State"
DIR=$(/usr/bin/python3 - "$LS" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))["profile"]["info_cache"]
for k,v in d.items(): print("PROFILE",k,"|",v.get("name"),"|",v.get("user_name"),file=sys.stderr)
w=[k for k,v in d.items() if v.get("user_name")=="jdavis@fcfpawn.com"]
print(w[0] if w else "")
PY
)
echo "work dir=[$DIR]"
[ -n "$DIR" ] || { echo "no Work profile found"; exit 1; }
open -na "Google Chrome" --args --profile-directory="$DIR" --new-window "https://accounts.google.com/AddSession?Email=fullcirclepawn@gmail.com"
echo opened
