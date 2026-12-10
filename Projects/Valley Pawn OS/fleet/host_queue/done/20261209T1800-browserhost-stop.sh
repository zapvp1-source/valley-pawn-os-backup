#!/bin/bash
# fleet intake 12/9: close the automation Chrome left running by the 12/8 02:40 session check (host is switched off)
/usr/bin/python3 "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/vp_browser_host.py" status
/usr/bin/python3 "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/vp_browser_host.py" stop
/usr/bin/python3 "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/vp_browser_host.py" status
