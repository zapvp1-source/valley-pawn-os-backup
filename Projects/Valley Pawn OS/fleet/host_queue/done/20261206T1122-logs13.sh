#!/bin/bash
T="/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/tail_any.sh"
for l in monthly-analytics-report.log nics-weekly-mtd.log monthly-prestage.log; do bash "$T" $l 12; done
