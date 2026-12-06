#!/bin/bash
# vortex_ebay.sh — native agent com.valleypawn.vortex-ebay (2026-12-02). Every 10 minutes: the Vortex eBay desk
# (sync messages/offers/orders/seller level/sales from the 5 store eBay accounts to Vortex, and carry out what the
# stores asked for in Vortex: replies, offers, shipped, listings). Log ~/Library/Logs/valleypawn/vortex-ebay.log
# Off switch: delete fleet/state/native_live/vortex-ebay
AGENT="vortex-ebay"; . "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/vp_lib.sh"; . "$BIN/vp_live.sh"
vp_live_gate "$AGENT"
vp_lock "$AGENT" 30
"$PY" "$BIN/vortex_ebay.py" >> "$VLOG/$AGENT.log" 2>&1
vlog "run rc=$?"
