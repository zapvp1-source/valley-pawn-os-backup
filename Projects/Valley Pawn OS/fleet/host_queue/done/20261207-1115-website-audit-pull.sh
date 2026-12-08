#!/bin/bash
OS_BIN="/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin"
/usr/bin/python3 "$OS_BIN/website_audit_pull.py" --days 90 --out "/Users/joshuadavis/Documents/Claude/Projects/Website/AUDIT_2026-12-07/data_90d.json"
/usr/bin/python3 "$OS_BIN/website_audit_pull.py" --days 28 --out "/Users/joshuadavis/Documents/Claude/Projects/Website/AUDIT_2026-12-07/data_28d.json"
/usr/bin/python3 "$OS_BIN/website_leads_daily.py" --days 84 --out "/Users/joshuadavis/Documents/Claude/Projects/Website/AUDIT_2026-12-07/leads_daily.json"
