#!/bin/bash
B="/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin"
/bin/bash "$B/standdown_agent.sh" com.valleypawn.mem-guard-nightly
/bin/bash "$B/standdown_agent.sh" com.valleypawn.mem-guard-nightly --apply
