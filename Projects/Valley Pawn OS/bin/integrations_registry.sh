#!/bin/bash
# launchd wrapper for integrations_registry.py (daily 06:31). Via ~/bin/vp-runner (TCC).
AGENT=integrations-registry; . "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/vp_lib.sh"; vp_lock $AGENT 30
"$PY" "$BIN/integrations_registry.py" "$@"
rc=$?; vlog "integrations registry rc=$rc"; exit 0
