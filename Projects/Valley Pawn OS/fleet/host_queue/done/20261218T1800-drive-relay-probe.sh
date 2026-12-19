#!/bin/bash
# fleet intake 12/18: probe Google Drive for desktop paths for the Bravo cloud trigger relay, then one dry run
python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/bravo_drive_relay.py" --probe
python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/bravo_drive_relay.py" --dry-run
