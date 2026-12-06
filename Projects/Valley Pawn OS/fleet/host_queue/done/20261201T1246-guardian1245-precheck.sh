#!/bin/bash
python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/vp_dryrun.py" status
echo "exit_dryrun=$?"
python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/task_preflight.py"
echo "exit_preflight=$?"
