#!/bin/bash
# fleet intake: read-only render of first-payment-default to see why it did not post 12/21
/usr/bin/python3 "/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/bin/comms_engine.py" render --pub first-payment-default --pipeline-date 2026-12-20 --post-date 2026-12-21
