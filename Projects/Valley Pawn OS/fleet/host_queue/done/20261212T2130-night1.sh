#!/bin/bash
bash "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/backup_health.sh" --render
bash "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/newmac_bringup.sh" status
bash "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/tail_any.sh" dress-code-check.log 15
bash "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/tail_any.sh" cloudcover-check.log 15
