#!/bin/bash
# fleet intake 12/18: where does Google Drive for desktop expose the old Mac's Bravo trigger inbox?
"$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/drive_path_probe.sh"
ls -la "$HOME/Library/CloudStorage/GoogleDrive-jdavis@fcfpawn.com/" 2>&1
ls "$HOME/Library/CloudStorage/GoogleDrive-jdavis@fcfpawn.com/Other computers" 2>&1 | head
find "$HOME/Library/CloudStorage/GoogleDrive-jdavis@fcfpawn.com/Other computers" -maxdepth 5 -type d -name "Bravo Data Extraction" 2>/dev/null | head -3
