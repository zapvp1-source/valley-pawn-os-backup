#!/bin/bash
# vp_dashboard.sh — native agent com.valleypawn.vp-dashboard (built 2026-11-29; Joshua: "do it on my computer,
# do not change anything in Slack"). Every 20 minutes: rebuild the data behind the Valley Pawn Dashboard app and
# make sure the app itself exists in ~/Applications. READ ONLY: never posts, never edits a report, no Bravo contact.
# Page source: Business Dashboard Website/app/index.html  ->  served from ~/.vp-studio/vp-dashboard (outside
# Documents, so the app window never needs a Documents-folder permission). Log: ~/Library/Logs/valleypawn/vp-dashboard.log
# Off switch: delete fleet/state/native_live/vp-dashboard (the app keeps showing the last data).
AGENT="vp-dashboard"; . "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/vp_lib.sh"; . "$BIN/vp_live.sh"
vp_live_gate "$AGENT"
vp_lock "$AGENT" 40
SRC="$HOME/Documents/Claude/Projects/Business Dashboard Website/app"
OUT="$HOME/.vp-studio/vp-dashboard"; mkdir -p "$OUT"
cmp -s "$SRC/index.html" "$OUT/index.html" || cp "$SRC/index.html" "$OUT/index.html"
# 2026-12-03 self-heal: if a newer End of Month report is on disk than the warehouse (a nightly rebuild failed),
# rebuild the warehouse first so Vortex never shows an old month. Read-only on Bravo output; no Bravo contact.
WHDB="$HOME/Documents/Claude/Projects/Bravo Warehouse/bravo_warehouse.sqlite"
NEWEOM=$(ls -t "$HOME/Documents/Claude/Projects/Bravo Data Extraction/output/"*_end-of-month.xlsx 2>/dev/null | head -1)
if [ -n "$NEWEOM" ] && [ "$NEWEOM" -nt "$WHDB" ]; then
  "$PY" "$HOME/Documents/Claude/Projects/Bravo Warehouse/bin/build_warehouse.py" >> "$VLOG/$AGENT.log" 2>&1 && vlog "warehouse rebuilt (newer EOM on disk)" || vlog "warehouse rebuild failed rc=$?"
fi
"$PY" "$BIN/vp_dashboard_build.py" --out "$OUT" "$@" >> "$VLOG/$AGENT.log" 2>&1
vlog "build rc=$?"
# 2026-12-02: send the same numbers to Vortex (hosted store app). Only when changed; never blocks the app below.
"$PY" "$BIN/vortex_push.py" >> "$VLOG/$AGENT.log" 2>&1; vlog "vortex push rc=$?"

# ---- old "Valley Pawn Dashboard" app: RETIRED 2026-12-04 (Joshua: "go") — Vortex replaced it ----
# Once: move the app to the Trash (recoverable) and take its tile off the Dock. The build above still runs: it feeds Vortex.
RETIRED="$HOME/.vp-studio/.old_dashboard_retired"
if [ ! -f "$RETIRED" ]; then
  for A in "/Applications/Valley Pawn Dashboard.app" "$HOME/Applications/Valley Pawn Dashboard.app"; do
    [ -d "$A" ] && mv "$A" "$HOME/.Trash/Valley Pawn Dashboard $(date +%Y%m%d).app" 2>/dev/null && vlog "old dashboard app moved to Trash: $A"
  done
  if defaults read com.apple.dock persistent-apps 2>/dev/null | grep -q "Valley Pawn Dashboard"; then
    TMP="$(mktemp -d)/dock.plist"; defaults export com.apple.dock "$TMP" && /usr/bin/python3 - "$TMP" <<'PY' && defaults import com.apple.dock "$TMP" && killall Dock && vlog "old dashboard removed from the Dock"
import plistlib, sys
p = sys.argv[1]; d = plistlib.load(open(p, "rb"))
d["persistent-apps"] = [a for a in d.get("persistent-apps", []) if "Valley Pawn Dashboard" not in str(a.get("tile-data", {}).get("file-data", {}).get("_CFURLString", ""))]
plistlib.dump(d, open(p, "wb"))
PY
  fi
  touch "$RETIRED"
fi
# ---- Vortex app in the Dock (2026-12-03, Joshua: "put in my app bar on my mac so i can always access") ----
VXVER=3
VX="/Applications/Vortex.app"; mkdir -p "$VX/Contents" 2>/dev/null || VX="$HOME/Applications/Vortex.app"
if [ "$(cat "$VX/Contents/Resources/.ver" 2>/dev/null)" != "$VXVER" ]; then
  mkdir -p "$VX/Contents/MacOS" "$VX/Contents/Resources"
  cat > "$VX/Contents/Info.plist" <<'PL'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>CFBundleName</key><string>Vortex</string>
<key>CFBundleDisplayName</key><string>Vortex</string>
<key>CFBundleIdentifier</key><string>com.valleypawn.vortex</string>
<key>CFBundleExecutable</key><string>launch</string>
<key>CFBundleIconFile</key><string>icon</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleShortVersionString</key><string>1.0</string>
<key>LSMinimumSystemVersion</key><string>11.0</string>
</dict></plist>
PL
  cat > "$VX/Contents/MacOS/launch" <<'LA'
#!/bin/bash
URL="https://vortex-wq2.pages.dev/?open=$(date +%s)"
PROFILE="$HOME/.vp-studio/vortex-chrome"; mkdir -p "$PROFILE"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
if [ -x "$CHROME" ]; then
  exec "$CHROME" --user-data-dir="$PROFILE" --new-window --window-size=1500,980 --window-position=60,40 --no-first-run \
       --no-default-browser-check --disable-sync --hide-crash-restore-bubble --disable-session-crashed-bubble --disable-features=TranslateUI "$URL"
else
  exec /usr/bin/open "$URL"
fi
LA
  chmod +x "$VX/Contents/MacOS/launch"
  SRCI="$HOME/Documents/Claude/Projects/Business Dashboard Website/vortex/public/icon.png"
  if [ -f "$SRCI" ]; then
    IS="$(mktemp -d)/icon.iconset"; mkdir -p "$IS"
    for z in 16 32 128 256 512; do
      sips -z $z $z "$SRCI" --out "$IS/icon_${z}x${z}.png" >/dev/null 2>&1
      sips -z $((z*2)) $((z*2)) "$SRCI" --out "$IS/icon_${z}x${z}@2x.png" >/dev/null 2>&1
    done
    iconutil -c icns "$IS" -o "$VX/Contents/Resources/icon.icns" >/dev/null 2>&1
  fi
  echo "$VXVER" > "$VX/Contents/Resources/.ver"
  touch "$VX"
  if ! defaults read com.apple.dock persistent-apps 2>/dev/null | grep -q "Vortex.app"; then
    defaults write com.apple.dock persistent-apps -array-add "<dict><key>tile-data</key><dict><key>file-data</key><dict><key>_CFURLString</key><string>$VX</string><key>_CFURLStringType</key><integer>0</integer></dict></dict></dict>"
    killall Dock
    vlog "Vortex pinned to the Dock"
  fi
  vlog "Vortex app installed: $VX (icon $( [ -f "$VX/Contents/Resources/icon.icns" ] && echo ok || echo none ))"
fi
# 2026-12-14 (Joshua: opening a program hid Vortex with no way back): Vortex now opens as a normal tabbed window (was --app),
# so programs open as tabs beside it. VXFRESH=2 swaps the open app-style window once.
# 2026-12-04 (Joshua: "profit and loss went away and i still dont see fleet"): a Vortex window opened before the Owner/Fleet
# versions keeps its old menu. Once per VXFRESH: close only the Vortex windows (their own Chrome profile) and reopen fresh.
# From v20 on, open windows update themselves (owner.js checks every 5 minutes).
VXFRESH=2
if [ "$(cat "$HOME/.vp-studio/.vortex_fresh" 2>/dev/null)" != "$VXFRESH" ]; then
  if pgrep -f "vp-studio/vortex-chrome" >/dev/null; then
    pkill -f "user-data-dir=$HOME/.vp-studio/vortex-chrome"; sleep 3
    open "$VX"; vlog "Vortex window reopened on the newest version"
  fi
  echo "$VXFRESH" > "$HOME/.vp-studio/.vortex_fresh"
fi
exit 0
