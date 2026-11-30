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
"$PY" "$BIN/vp_dashboard_build.py" --out "$OUT" "$@" >> "$VLOG/$AGENT.log" 2>&1
vlog "build rc=$?"

# ---- the app (rebuilt only when APPVER changes) ----
APPVER=1
APP="$HOME/Applications/Valley Pawn Dashboard.app"
if [ "$(cat "$APP/Contents/Resources/.ver" 2>/dev/null)" != "$APPVER" ]; then
  mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"
  cat > "$APP/Contents/Info.plist" <<'PL'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>CFBundleName</key><string>Valley Pawn Dashboard</string>
<key>CFBundleDisplayName</key><string>Valley Pawn Dashboard</string>
<key>CFBundleIdentifier</key><string>com.valleypawn.dashboard</string>
<key>CFBundleExecutable</key><string>launch</string>
<key>CFBundleIconFile</key><string>icon</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleShortVersionString</key><string>1.0</string>
<key>LSMinimumSystemVersion</key><string>11.0</string>
</dict></plist>
PL
  cat > "$APP/Contents/MacOS/launch" <<'LA'
#!/bin/bash
URL="file://$HOME/.vp-studio/vp-dashboard/index.html"
PROFILE="$HOME/.vp-studio/vp-dashboard-chrome"; mkdir -p "$PROFILE"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
if [ -x "$CHROME" ]; then
  exec "$CHROME" --user-data-dir="$PROFILE" --app="$URL" --window-size=1500,980 --no-first-run \
       --no-default-browser-check --disable-sync --hide-crash-restore-bubble --disable-session-crashed-bubble --disable-features=TranslateUI
else
  exec /usr/bin/open "$URL"
fi
LA
  chmod +x "$APP/Contents/MacOS/launch"
  if [ -f "$SRC/icon.png" ]; then
    IS="$(mktemp -d)/icon.iconset"; mkdir -p "$IS"
    for z in 16 32 128 256 512; do
      sips -z $z $z "$SRC/icon.png" --out "$IS/icon_${z}x${z}.png" >/dev/null 2>&1
      sips -z $((z*2)) $((z*2)) "$SRC/icon.png" --out "$IS/icon_${z}x${z}@2x.png" >/dev/null 2>&1
    done
    iconutil -c icns "$IS" -o "$APP/Contents/Resources/icon.icns" >/dev/null 2>&1
  fi
  echo "$APPVER" > "$APP/Contents/Resources/.ver"
  touch "$APP"
  vlog "app installed: $APP (launcher $( [ -x "$APP/Contents/MacOS/launch" ] && echo ok || echo MISSING ), icon $( [ -f "$APP/Contents/Resources/icon.icns" ] && echo ok || echo none ))"
fi
exit 0
