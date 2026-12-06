#!/usr/bin/env python3
"""email_stage_quarter.py <calendar.json name in Email Refinement/bin> [--apply]
Host-queue wrapper (2026-11-30): runs Email Refinement/bin/stage_quarter.py on a calendar, then
brevo_preflight.py on every draft it created. Drafts only — nothing is scheduled or sent."""
import os, re, subprocess, sys
ER = os.path.expanduser("~/Documents/Claude/Projects/Email Refinement")
name = os.path.basename(sys.argv[1])
if not re.fullmatch(r"quarter_\d{4}Q[1-4]\.json", name):
    sys.exit("calendar must be quarter_YYYYQn.json")
cmd = ["/usr/bin/python3", os.path.join(ER, "bin", "stage_quarter.py"), "--calendar", os.path.join(ER, "bin", name)]
if "--apply" in sys.argv:
    cmd.append("--apply")
p = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
print(p.stdout[-6000:], p.stderr[-1500:])
bad = p.returncode
for cid in re.findall(r"^\s*OK (\d+) ", p.stdout, re.M):
    q = subprocess.run(["/usr/bin/python3", os.path.join(ER, "brevo_preflight.py"), cid], capture_output=True, text=True, timeout=300)
    print("preflight", cid, "ok" if q.returncode == 0 else "FAIL " + (q.stdout + q.stderr)[-300:])
    bad += q.returncode != 0
sys.exit(1 if bad else 0)
