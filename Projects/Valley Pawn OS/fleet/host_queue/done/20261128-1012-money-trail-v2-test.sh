# money trail v2: validate and restart watcher, then prove three corrected pulls on LEX October
bash "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/bravo_watcher_validate.sh" --restart
bash "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/bravo_pull.sh" loan-disposition-v2 2026-10-01..2026-10-31 LEX wh-test-loan-disposition-v2-LEX-2026-10
bash "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/bravo_pull.sh" supp-loan-disposition 2026-10-01..2026-10-31 LEX wh-test-supp-loan-disposition-LEX-2026-10
bash "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/bravo_pull.sh" lost-damaged-v2 2026-10-01..2026-10-31 LEX wh-test-lost-damaged-v2-LEX-2026-10
