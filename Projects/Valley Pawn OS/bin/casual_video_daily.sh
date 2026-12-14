#!/bin/bash
# launchd wrapper — com.valleypawn.casual-video-daily (native, 2026-12-13). Replaces the disabled local Cowork task
# vp-casual-video-daily: renders + schedules staff phone clips from Valley Pawn Studios/casual-video-inbox/ to Publer.
# Daily 19:20 ET. Pass --dry-run to render only. Log: ~/Library/Logs/valleypawn/casual-video-daily.log
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
AGENT="casual-video-daily"; . "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/vp_lib.sh"
vp_lock "$AGENT" 120
for t in ffmpeg ffprobe whisper; do echo "$(date "+%F %T") $t: $(command -v $t || echo MISSING)" >> "$VLOG/$AGENT.log"; done
"$PY" "$HOME/Documents/Claude/Projects/Refine Social Media/casual_video_processor.py" "$@" >> "$VLOG/$AGENT.log" 2>&1
