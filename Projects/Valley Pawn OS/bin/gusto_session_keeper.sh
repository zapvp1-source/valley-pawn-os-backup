#!/bin/bash
# gusto_session_keeper.sh — native agent com.valleypawn.gusto-session-keeper (built 2026-12-01).
# Keeps Gusto signed in on the shared automation Chrome profile (pw-vp) so clockin_check.py and Gusto uploads never
# stop at a sign-in page. Signs in with email + Keychain password (vp-gusto-password) + two-step code (authenticator
# key vp-gusto-totp if present, else the SMS read from Messages), ticking Remember this device.
# launchd 07:40 / 11:40 / 15:40 / 19:40. Runs under vp-runner so it can read the code from Messages.
# RUN-NOW: if fleet/state/gusto-session-keeper/run_now exists it runs once with the flags in that file, then deletes it.
# Logic: bin/gusto_session_keeper.py  State: fleet/state/gusto-session-keeper/  Log: ~/Library/Logs/valleypawn/gusto-session-keeper.log
# Off switch: delete fleet/state/native_live/gusto-session-keeper
AGENT="gusto-session-keeper"; . "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/vp_lib.sh"; . "$BIN/vp_live.sh"
vp_live_gate "$AGENT"
vp_lock "$AGENT" 30
ST="$OS_DIR/fleet/state/gusto-session-keeper"
FLAGS=""
if [ -f "$ST/run_now" ]; then FLAGS=$(tr -cd 'a-z -' < "$ST/run_now"); rm -f "$ST/run_now"; vlog "run-now: $FLAGS"; fi
"$PY" "$BIN/gusto_session_keeper.py" $FLAGS >> "$VLOG/$AGENT.out.log" 2>&1
rc=$?
[ -n "$FLAGS" ] && echo "$rc $(date +%s)" > "$ST/run_now.done"
exit 0
