import re, sys

path = "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/fleet/FAILURE_LEDGER.md"
# running inside device_bash where $HOME/mnt/<folder> maps to the real path;
# but this script runs via python3 invoked from device_bash directly on the mounted path,
# so use the mounted path instead.
import os
mounted = os.path.expanduser("~/mnt/Projects/Valley Pawn OS/fleet/FAILURE_LEDGER.md")

DISP = {
    "hiring-autopost": "COVERED 2026-12-03 -- host-level disk/iCloud-eviction incident (DISK_HEALTH.md CRITICAL, escalating independently), no new action",
    "insurance-inbox-watch": "COVERED 2026-12-03 -- same disk/iCloud-eviction incident, already self-diagnosed + escalated via DISK_HEALTH.md",
    "new-customer-report": "COVERED 2026-12-03 -- disk/iCloud-eviction incident; native medic already exhausted retries (REPEAT FAILURE -> code-fix class, not rerun-safe)",
    "daily-audit-digest": "COVERED 2026-12-03 -- disk/iCloud-eviction incident; native medic already exhausted retries (REPEAT FAILURE -> code-fix class, not rerun-safe)",
    "valley-pawn-blog-publisher": "COVERED 2026-12-03 -- FALSE ALARM, same recurring timezone/window-check bug verified repeatedly on 11/9, 11/12, 11/19, 11/23",
    "unified-search-verify": "COVERED 2026-12-03 -- long-standing tracked issue (CHANGELOG 9/18-9/20, Open Items Register), nothing new this run",
    "supply-deliveries": "COVERED 2026-12-03 -- same benign recurring Interrupted-system-call class as existing 11/28 DEV-FIX HUMAN_QUEUE row, no new action",
    "supply-approvals": "COVERED 2026-12-03 -- same benign recurring Interrupted-system-call class as existing 11/28 DEV-FIX HUMAN_QUEUE row, no new action",
    "shop-refresh": "COVERED 2026-12-03 -- disk/iCloud-eviction incident (Website analytics parts file)",
    "morning-brief": "COVERED 2026-12-03 -- task self-recovered via its own fallback (Brief Truth Ledger in Drive), no human action needed",
    "loan-reminders-send": "COVERED 2026-12-03 -- disk/iCloud-eviction incident",
    "jewelry-onhand-catchup": "COVERED 2026-12-03 -- folded into existing standing bravo-daily-gl/nics-weekly-mtd-ranking HUMAN_QUEUE row, Harrisonburg-only occurrence",
    "jewelry-catchup": "COVERED 2026-12-03 -- downstream of jewelry-onhand-catchup, same standing Bravo-gap row",
    "instock-nightly": "COVERED 2026-12-03 -- stale list only, last good list still available in Drive, same disk/Bravo incident class",
    "fleet-doctor": "COVERED 2026-12-03 -- self-referential meta health-check surfacing the already-tracked disk-eviction epidemic, nothing new",
    "ffl-guardian": "COVERED 2026-12-03 -- roster file unreadable, consistent with the same disk/iCloud-eviction incident (Compliance folder also affected)",
    "fb-inbox-replies": "COVERED 2026-12-03 -- Chekkit cross-check unavailable, consistent with the same disk/iCloud Resource-deadlock epidemic",
    "comms-drift-monthly": "COVERED 2026-12-03 -- disk/iCloud-eviction incident",
    "ceo-monthly-scorecard": "COVERED 2026-12-03 -- disk/iCloud-eviction incident",
    "bald-rock-15-day-contract": "COVERED 2026-12-03 -- informational only, no guest in today's 15-day window needs this template; next is ~Dec 16, watched not queued",
    "daily-cloudcover-check": "QUEUED 2026-12-03 -- existing [SIGN-IN] Cloud Cover HUMAN_QUEUE row (11/24) bumped; held per Login Day rule (next 12/7), not re-surfaced",
    "chekkit-unanswered-alert": None,  # handled per-line below (mixed causes)
    "supply-watch": "QUEUED 2026-12-03 -- new [SIGN-IN] HUMAN_QUEUE row added for AMAZON_SIGNIN runtime error",
    "icloud-mail-mirror": "QUEUED 2026-12-03 -- new [DEV-FIX] HUMAN_QUEUE row added (medic gave up after 3 restarts); likely root cause of today's chekkit-unanswered-alert mail-read failures",
}

changed = 0
out_lines = []
with open(mounted, "r", encoding="utf-8") as f:
    for line in f:
        stripped = line.rstrip("\n")
        if "2026-12-03" in stripped and stripped.endswith("| OPEN |"):
            parts = stripped.split("|")
            if len(parts) >= 4:
                task = parts[2].strip()
                disp = None
                if task == "chekkit-unanswered-alert":
                    if "is_archived" in stripped:
                        disp = "COVERED 2026-12-03 -- same family as existing 11/30 chekkit-unanswered-eod-followup DEV-FIX row, no new action"
                    elif "could not read the alert emails" in stripped:
                        disp = "QUEUED 2026-12-03 -- folded into new icloud-mail-mirror DEV-FIX HUMAN_QUEUE row (same mail-sync root cause)"
                else:
                    disp = DISP.get(task)
                if disp:
                    new_line = stripped[: -len("| OPEN |")] + f"| {disp} |"
                    out_lines.append(new_line + "\n")
                    changed += 1
                    continue
        out_lines.append(line)

with open(mounted, "w", encoding="utf-8") as f:
    f.writelines(out_lines)

print(f"changed {changed} lines")
