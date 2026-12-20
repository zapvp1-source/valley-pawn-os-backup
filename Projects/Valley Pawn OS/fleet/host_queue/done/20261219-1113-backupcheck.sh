#!/bin/bash
OS="/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS"
/bin/bash "$OS/bin/tm_diag.sh" brief
/usr/bin/python3 "$OS/bin/inspect_path.py" /Library/Backblaze.bzpkg/bzdata/bzreports --lines 12
/usr/bin/python3 "$OS/bin/inspect_path.py" /Library/Backblaze.bzpkg/bzdata/bzreports/bzstat_endofbackup.txt /Library/Backblaze.bzpkg/bzdata/bzreports/bzstat_remainingbackup.txt /Library/Backblaze.bzpkg/bzdata/bzreports/bzstat_totalbackup.txt /Library/Backblaze.bzpkg/bzdata/bzreports/bzstat_lastbackupcompleted.txt --lines 6
/bin/bash "$OS/bin/tail_any.sh" github-backup.log 12
/bin/bash "$OS/bin/backup_health.sh" --render
