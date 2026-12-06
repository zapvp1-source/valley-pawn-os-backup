#!/bin/bash
python3 - << 'PYEOF'
import json, datetime
p = None
import glob
for cand in glob.glob("/Users/joshuadavis/Library/Application Support/Claude/local-agent-mode-sessions/scheduled-tasks.json"):
    p = cand
if not p:
    # fallback search
    import subprocess
    out = subprocess.run(["find", "/Users/joshuadavis/Library/Application Support/Claude/local-agent-mode-sessions", "-maxdepth", "3", "-name", "scheduled-tasks.json"], capture_output=True, text=True).stdout
    p = out.strip().splitlines()[0] if out.strip() else None
print("registry path:", p)
d = json.load(open(p))
for t in d["scheduledTasks"]:
    if t.get("enabled"):
        name = t.get("filePath","").rstrip("/").split("/")[-2] if t.get("filePath") else t.get("id")
        print(json.dumps({"id": t.get("id"), "name": name, "enabled": t.get("enabled"), "lastRunAt": t.get("lastRunAt"), "cron": t.get("cronExpression"), "fireAt": t.get("fireAt")}, default=str))
print("NOW_UTC", datetime.datetime.utcnow().isoformat())
PYEOF
