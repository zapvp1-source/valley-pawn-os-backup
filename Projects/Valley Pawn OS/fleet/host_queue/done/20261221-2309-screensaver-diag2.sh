#!/bin/bash
# read-only screen saver diag
/usr/bin/pmset -g assertions
/usr/bin/pmset -g
/usr/bin/defaults -currentHost read com.apple.screensaver
/bin/ps axo pid,etime,%cpu,command
