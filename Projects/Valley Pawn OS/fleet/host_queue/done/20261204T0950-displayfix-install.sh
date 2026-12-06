#!/bin/bash
echo "== restart watcher to load display-fix"
bash "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/bravo_watcher_restart.sh"
echo "== run display-fix"
bash "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/bravo_pull.sh" display-fix 2026-12-04 CUL display-fix-20261204-a
bash "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/bravo_vm_window.sh" --check
