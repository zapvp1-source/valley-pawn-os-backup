#!/bin/bash
# vortex_daily.sh — native agent com.valleypawn.vortex-daily (built 2026-12-02; Joshua: Vortex numbers must be
# timely — "bonus goal ... should update daily with the new net rev totals").
# Nightly 00:05 (+ 09:20 retry if the night run did not land): Bravo End-of-Month report, month-to-date through
# yesterday, all 5 stores (same allow-listed bravo_pull.sh primitive the Monday pull uses), then rebuild the
# Bravo warehouse, then rebuild + push the Vortex / dashboard data. READ ONLY in Bravo (a report pull).
# Failure: one FAILURE_LEDGER row; Vortex keeps showing the last good numbers. No Slack.
AGENT="vortex-daily"; . "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/vp_lib.sh"; . "$BIN/vp_live.sh"
vp_live_gate "$AGENT"
vp_lock "$AGENT" 120
Y=$(date -v-1d +%Y-%m-%d); FIRST="${Y:0:8}01"
BRAVO="$HOME/Documents/Claude/Projects/Bravo Data Extraction"
have=1; for s in CUL HAR LEX ROA WAY; do [ -s "$BRAVO/output/${Y}_${s}_end-of-month.xlsx" ] || have=0; done
if [ $have = 1 ]; then vlog "EOM through $Y already on disk"
else
  bash "$BIN/bravo_pull.sh" end-of-month "$FIRST..$Y" CUL,HAR,LEX,ROA,WAY "vortex-eom-$(date +%Y%m%d-%H%M)" >>"$VLOG/$AGENT.log" 2>&1 \
    && { PULLED=1; vlog "EOM month-to-date pulled through $Y"; } \
    || { [ "$(date +%H)" -ge 9 ] && ledger "$AGENT" "Vortex could not refresh month-to-date store numbers through $Y; it is showing the previous day." "no"; vlog "EOM pull failed"; }
fi
# 2026-12-03: a Bravo export can come back scrambled (12/3 05:15: ending inventory/loan base unreadable). Check each
# month-to-date report parses; re-pull just the bad stores once.
BAD=$("$PY" - "$BRAVO/output" "$Y" <<'PYEOF'
import sys, importlib.util
spec = importlib.util.spec_from_file_location("bw", sys.argv[1].replace("Bravo Data Extraction/output", "Bravo Warehouse/bin/build_warehouse.py"))
m = importlib.util.module_from_spec(spec)
try:
    spec.loader.exec_module(m)
except SystemExit:
    pass
bad = []
for s in ("CUL", "HAR", "LEX", "ROA", "WAY"):
    try:
        d = m.eom_parse("%s/%s_%s_end-of-month.xlsx" % (sys.argv[1], sys.argv[2], s))
        ok = d and d.get("cos_amt") is not None and d.get("inv_end") and d.get("loan_end")
    except Exception:
        ok = False
    if not ok:
        bad.append(s)
print(",".join(bad))
PYEOF
)
if [ -n "$BAD" ]; then
  vlog "EOM unreadable for $BAD — pulling again"
  bash "$BIN/bravo_pull.sh" end-of-month "$FIRST..$Y" "$BAD" "vortex-eom-redo-$(date +%Y%m%d-%H%M)" >>"$VLOG/$AGENT.log" 2>&1 && PULLED=1
fi
# Salespeople's retail profit month to date (Home bonus potential per associate; Joshua 12/2 round 3)
have=1; for s in CUL HAR LEX ROA WAY; do [ -s "$BRAVO/output/${Y}_${s}_employee-activity-range.csv" ] && grep -q "${FIRST:5:2}/1/\|$((10#${FIRST:5:2}))/1/" "$BRAVO/output/${Y}_${s}_employee-activity-range.csv" || have=0; done
if [ $have = 0 ]; then
  bash "$BIN/bravo_pull.sh" employee-activity-range "$FIRST..$Y" CUL,HAR,LEX,ROA,WAY "vortex-emp-$(date +%Y%m%d-%H%M)" >>"$VLOG/$AGENT.log" 2>&1 \
    && vlog "employee activity month-to-date pulled through $Y" || vlog "employee activity pull failed"
fi
# 2026-12-03: keep our own copy of the month-to-date report. Other jobs (12-month analytics) write the SAME file name
# on the last day of a month and overwrote November's month-to-date, so Vortex keeps a -mtd copy the warehouse also reads.
for s in CUL HAR LEX ROA WAY; do
  f="$BRAVO/output/${Y}_${s}_end-of-month.xlsx"
  [ "${PULLED:-0}" = 1 ] && [ -s "$f" ] && cp -p "$f" "$BRAVO/output/${Y}_${s}_end-of-month-mtd.xlsx"
done
"$PY" "$HOME/Documents/Claude/Projects/Bravo Warehouse/bin/build_warehouse.py" >>"$VLOG/$AGENT.log" 2>&1 && vlog "warehouse rebuilt" || vlog "warehouse rebuild failed rc=$?"
bash "$BIN/vp_dashboard.sh" && vlog "dashboard + Vortex refreshed"
exit 0
