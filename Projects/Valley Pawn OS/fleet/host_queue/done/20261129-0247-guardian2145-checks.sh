python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/task_preflight.py"
bash "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/host_diag.sh" agents
python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/agent_log_tail.py" bravo-hang-check
python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/agent_log_tail.py" supply-approvals
python3 "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/agent_log_tail.py" supply-deliveries
