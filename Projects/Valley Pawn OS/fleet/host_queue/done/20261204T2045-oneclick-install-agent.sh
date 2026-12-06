#!/bin/bash
# one-click packet: install the read-only morning shadow/compare agent, then run it once
bash "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/install_agent.sh" com.valleypawn.oneclick-shadow
bash "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/install_agent.sh" com.valleypawn.oneclick-shadow --restart-only
