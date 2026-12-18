#!/bin/bash
# launchd wrapper — com.valleypawn.supply-deliveries, daily 17:30 (native, 2026-10-21). See bin/supply_order.py deliveries.
AGENT="supply-order"; . "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/vp_lib.sh"
# 2026-12-17 Joshua: Amazon parked; weekly ordering replaced by the yearly per-store order. Paused while this file exists.
[ -f "$OS_DIR/fleet/state/supply_paused" ] && exit 0
vp_lock "supply-order" 120
"$PY" "$BIN/supply_order.py" deliveries "$@" >> "$VLOG/supply-order.log" 2>&1
