#!/bin/bash

# 2026-12-13 Joshua: ONE browser only. Never open a second Chrome window/profile on him for sign-ins.
# Retired: this launcher refuses to run. Sign-in-dependent checks use his Work Chrome profile instead (Fleet MGMT).
# 2026-12-16 Joshua: ONE exception - Amazon Business for supply ordering (Claude's own browsers are blocked from
# amazon.com, so supply_order.py must keep its own signed-in browser). Only "--only amazon" opens; all else refuses.
if [ "$1" != "--only" ] || [ "$2" != "amazon" ]; then
echo "vp_signin_front.sh is retired (Joshua 12/13: one browser only). Nothing opened." >&2
exit 0
fi
# vp_signin_front.sh — THE one sign-in window for every native browser check (2026-10-19).
# Opens ONE Google Chrome window IN FRONT of the user on the single automation profile
#   ~/Library/Application Support/valleypawn/pw-vp     (separate from Joshua's everyday Chrome)
# with four tabs:
#   1. https://tune.cloudcovermusic.com/#/admin/zones      CloudCover
#   2. https://home.google.com/                            Google Home — sign in as fullcirclepawn@gmail.com (passkey OK)
#   3. https://app.gusto.com/                              Gusto — jdavis@fcfpawn.com, tick "Remember this device for 30 days"
#   4. https://www.northwestregisteredagent.com/login      Northwest Registered Agent (tick "Remember me"; the SKILL's
#      login URL — app.northwestregisteredagent.com "came up bad" on 10/20). Chrome offers to SAVE the password after
#      the sign-in: accept it — the native check signs in through Chrome's own autofill when the session is gone.
# Joshua signs in to each tab ONCE, then QUITS that window (Cmd-Q) — or runs bin/vp_signin_close.sh.
# Nothing here types or stores a password. The native checks (cloudcover_check.py, dress_code_check.py,
# clockin_check.py, northwest_check.py) reuse the saved sessions off-screen through bin/vp_browser.py.
#
# Before opening: quits any copy already open on the profile (the sign-in window and the scripts never share
# the profile at the same time) and applies the persistence prefs (vp_browser.py prefs) while it is closed.
# 2026-10-20: the window gets --remote-debugging-port=$PORT (localhost only) so vp_signin_close.sh can quit it the
# way Cmd-Q does (CDP Browser.close -> exit_type "Normal") instead of SIGTERM ("SessionEnded").
#
#   vp_signin_front.sh          the real thing (4 tabs, window in front)
#   vp_signin_front.sh --test   persistence proof only: the SAME `open -na` launch, but the tabs are two
#                               cookie-setting test pages and the window is parked off-screen (no human needed)
PROFILE="$HOME/Library/Application Support/valleypawn/pw-vp"
OS_BIN="$HOME/Documents/Claude/Projects/Valley Pawn OS/bin"
PORT=9333   # = vp_browser.DEBUG_PORT
mkdir -p "$PROFILE"; chmod 700 "$PROFILE"
# 2026-11-21: always-on browser host (bin/vp_browser_host.py). When it is enabled the sign-in tabs open IN that
# Chrome, in one window in front, and the checks keep running; nothing is quit first. Old path below otherwise.
HOST_MODE=0
if [ "$1" != "--test" ] && /usr/bin/python3 "$OS_BIN/vp_browser_host.py" enabled; then HOST_MODE=1; fi
MAIN=$(pgrep -f -- "Google Chrome --user-data-dir=$PROFILE" | head -1)
if [ "$HOST_MODE" = 0 ] && [ -n "$MAIN" ]; then
  /usr/bin/python3 "$OS_BIN/vp_browser.py" cdp-close || kill -TERM "$MAIN"
  for i in $(seq 1 20); do pgrep -f -- "--user-data-dir=$PROFILE" >/dev/null || break; sleep 1; done
fi
[ "$HOST_MODE" = 0 ] && /usr/bin/python3 "$OS_BIN/vp_browser.py" prefs
[ "$HOST_MODE" = 0 ] && /usr/bin/python3 "$OS_BIN/vp_browser.py" set-startup
if [ "$1" = "--test" ]; then
  open -na "Google Chrome" --args --user-data-dir="$PROFILE" --no-first-run --no-default-browser-check --new-window \
    --remote-debugging-port=$PORT --window-position=-2400,-2400 --window-size=1280,900 \
    "https://httpbin.org/cookies/set?vp_quit_test=1" \
    "https://postman-echo.com/cookies/set?vp_quit_test=1" \
    "https://example.com/"
  sleep 3
  NEW=$(pgrep -f -- "Google Chrome --user-data-dir=$PROFILE" | head -1)
  echo "TEST: automation Chrome opened off-screen via open -na (pid ${NEW:-unknown})"
  exit 0
fi
# --only <name>: open just that site's tab (cloudcover|google|gusto|northwest) — e.g. a single re-sign-in
TABS=("https://tune.cloudcovermusic.com/#/admin/zones" "https://home.google.com/" "https://app.gusto.com/" "https://www.northwestregisteredagent.com/login" "https://dashboard.chekkit.io/reviews" "https://ebilling.vsp.virginia.gov/" "https://www.amazon.com/gp/css/order-history" "https://epolos.com/my-account/")
# 2026-11-19: 8th tab = ePolos (staff shirts; account is under hillary91692@gmail.com, email-link login, tick "Remember me") for bin/epolos_order.py
# 2026-10-21: 7th tab = Amazon Business (Fullcirclepawn@gmail.com, tick "Keep me signed in") for bin/supply_order.py
# 2026-10-20: 6th tab = VSP eReceivables (X009686) for the native gun-check fee payer (bin/vsp_fee_pay.py)
# 2026-10-20 (comms review): 5th tab = Chekkit (jdavis@fcfpawn.com) for the native review-reply agent (bin/review_reply.py)
if [ "$1" = "--only" ] && [[ "$2" == *,* ]]; then   # 2026-11-16: --only a,b,c opens just those tabs
  ALL=("${TABS[@]}"); TABS=(); NAMES=(cloudcover google gusto northwest chekkit vsp amazon epolos)
  for n in ${2//,/ }; do for i in "${!NAMES[@]}"; do [ "${NAMES[$i]}" = "$n" ] && TABS+=("${ALL[$i]}"); done; done
elif [ "$1" = "--only" ]; then
  case "$2" in cloudcover) TABS=("${TABS[0]}");; google) TABS=("${TABS[1]}");; gusto) TABS=("${TABS[2]}");; northwest) TABS=("${TABS[3]}");; chekkit) TABS=("${TABS[4]}");; vsp) TABS=("${TABS[5]}");; amazon) TABS=("${TABS[6]}");; epolos) TABS=("${TABS[7]}");; esac
fi
# 2026-11-16: --all = the 7 tabs above + the 8 AI-search listing sign-ins (HUMAN_QUEUE 10/20 row), one window
if [ "$1" = "--all" ]; then
  TABS+=("https://www.yext.com/login" "https://www.yellowpages.com/" "https://businessconnect.apple.com/" "https://www.bingplaces.com/" "https://www.bbb.org/login" "https://biz.yelp.com/login" "https://www.wikidata.org/w/index.php?title=Special:CreateAccount" "https://copilot.microsoft.com/")
fi
if [ "$HOST_MODE" = 1 ]; then
  exec /usr/bin/python3 "$OS_BIN/vp_browser_host.py" signin "${TABS[@]}"
fi
open -na "Google Chrome" --args --user-data-dir="$PROFILE" --no-first-run --no-default-browser-check --remote-debugging-port=$PORT --new-window "${TABS[@]}"
sleep 3
NEW=$(pgrep -f -- "Google Chrome --user-data-dir=$PROFILE" | head -1)
[ -n "$NEW" ] && osascript -e "tell application \"System Events\" to set frontmost of (first process whose unix id is $NEW) to true" 2>/dev/null
echo "automation Chrome opened in front (pid ${NEW:-unknown}) — sign in to the tabs once, then quit that window (Cmd-Q)"
