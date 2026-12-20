#!/bin/bash
# launchd wrapper - com.valleypawn.account-answers-shadow (2026-12-19). SHADOW ONLY: logs what the account/in-stock
# engine would reply to new Chekkit texts + web chats. bin/account_answers_shadow.py has no send code.
mkdir -p "$HOME/Library/Logs/valleypawn"
/usr/bin/python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/account_answers_shadow.py" >> "$HOME/Library/Logs/valleypawn/account-answers-shadow.log" 2>&1
exit 0
