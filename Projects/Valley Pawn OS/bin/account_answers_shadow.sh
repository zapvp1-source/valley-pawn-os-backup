#!/bin/bash
# launchd wrapper - com.valleypawn.account-answers-shadow (2026-12-19; 12/20: persistent 3-second watcher, KeepAlive).
# SHADOW ONLY: logs what the account/in-stock engine would reply to new Chekkit messages. No send code exists.
mkdir -p "$HOME/Library/Logs/valleypawn"
exec /usr/bin/python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/account_answers_shadow.py" --watch >> "$HOME/Library/Logs/valleypawn/account-answers-shadow.log" 2>&1
