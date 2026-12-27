bash "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/disk_health_run.sh"
bash "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/jewelry_pull_watchdog.sh"
/usr/bin/python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/agent_log_tail.py" disk-health 5
/usr/bin/python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/agent_log_tail.py" jewelry-pull-watchdog 3
