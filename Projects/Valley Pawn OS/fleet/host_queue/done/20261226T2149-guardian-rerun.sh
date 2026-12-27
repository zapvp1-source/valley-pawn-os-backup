bash "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/website_trend_refresh.sh"
/usr/bin/python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/agent_log_tail.py" vp-website-trend-daily-refresh 3
/usr/bin/python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/agent_log_tail.py" loan-reminders-send 60
bash "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/tail_any.sh" catchup.log 40
