#!/bin/bash
# icloud_keep_local.sh — wrapper for the com.valleypawn.icloud-keep-local native agent (2026-12-03).
LOCK=/tmp/vp_icloud_keep_local.lock
if ! mkdir "$LOCK" 2>/dev/null; then
  [ -n "$(find "$LOCK" -maxdepth 0 -mmin +40 2>/dev/null)" ] && rm -rf "$LOCK" && mkdir "$LOCK" || exit 0
fi
trap 'rm -rf "$LOCK"' EXIT
exec_py=/usr/bin/python3
"$exec_py" "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/icloud_keep_local.py" "$@"
