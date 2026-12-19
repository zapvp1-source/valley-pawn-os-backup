#!/bin/bash
# launchd wrapper — com.valleypawn.bravo-drive-relay (fleet intake 2026-12-18). See bin/bravo_drive_relay.py.
# Relays Bravo report triggers that cloud runs drop in Google Drive (My Drive/Valley Pawn Data/bravo_triggers/inbox)
# into the local pipeline, and copies finished results back to My Drive/Valley Pawn Data/bravo_reports/<id>/.
/usr/bin/python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/bravo_drive_relay.py" >> "$HOME/Library/Logs/valleypawn/bravo-drive-relay.log" 2>&1
