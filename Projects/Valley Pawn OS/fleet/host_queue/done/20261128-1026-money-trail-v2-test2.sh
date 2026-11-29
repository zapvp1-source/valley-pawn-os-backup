# money trail v2: reload watcher with lost/damaged date fix, retest LEX October, then test layaway deposits
bash "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/bravo_watcher_validate.sh" --restart
bash "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/bravo_pull.sh" lost-damaged-v2 2026-10-01..2026-10-31 LEX wh-test2-lost-damaged-v2-LEX-2026-10
bash "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/bravo_pull.sh" layaway-deposits 2026-10-01..2026-10-31 LEX wh-test-layaway-deposits-LEX-2026-10
