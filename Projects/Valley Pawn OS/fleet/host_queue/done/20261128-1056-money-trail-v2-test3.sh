# money trail v2: reload watcher (lost/damaged date fix, layaway deposits clone), then test both on LEX October
bash "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/bravo_watcher_validate.sh" --restart
bash "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/bravo_pull.sh" lost-damaged-v2 2026-10-01..2026-10-31 LEX wh-test3-lost-damaged-v2-LEX-2026-10
bash "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/bravo_pull.sh" layaway-deposits-v2 2026-10-01..2026-10-31 LEX wh-test-layaway-deposits-v2-LEX-2026-10
