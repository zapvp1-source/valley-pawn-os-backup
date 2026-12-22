#!/bin/bash
# fleet intake 12/21: LEX fpd-cohort came back in the wrong layout (no Category) so #first-payment-default held; bad copy set aside. Solo re-pull, then compile (self-dedupes).
bash "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/bravo_pull.sh" fpd-cohort 2026-12-20 LEX "fleet-fpd-lex-20261221"
bash "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/monday_compile.sh"
