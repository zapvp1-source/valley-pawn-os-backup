# Disk Guard — 2026-11-29 04:20:03

Native agents com.valleypawn.disk-guard (clean, daily 4:10 AM) + disk-guard-report (Sun 4:20 AM).
Script: Valley Pawn OS/bin/disk_guard.sh. Stopgap until the 2TB Mac Studio arrives (mid-Dec 2026).

## Volume
```
Filesystem      Size    Used   Avail Capacity iused ifree %iused  Mounted on
/dev/disk3s5    494G    406G     43G    91%    2.4M  415M    1%   /System/Volumes/Data
```
Swap files: 0.0 GB · Time Machine local snapshots: 0

## Biggest places (GB)
| GB | Path |
|---|---|
| 62.4 | ~/Parallels |
| 52.1 | ~/Library/Application Support |
| 28.1 | ~/Library/Mail |
| 23.0 | ~/Library/Mobile Documents |
| 20.1 | /Applications |
| 19.8 | ~/Pictures |
| 19.3 | ~/.vp-studio |
| 18.9 | ~/Library/Containers |
| 12.3 | ~/Documents |
| 11.1 | ~/Library/Messages |
| 8.4 | ~/.ollama |
| 7.6 | ~/Library/Caches |
| 6.4 | ~/Downloads |
| 6.2 | /Library |
| 3.2 | ~/Desktop |
| 2.7 | ~/Library/Group Containers |
| 0.3 | ~/.cache |
| 0.2 | ~/Music |
| 0.2 | ~/Library/Logs |
| 0.1 | ~/Library/CloudStorage |
| 0.0 | ~/Movies |
| 0.0 | ~/Applications (Parallels) |
| 0.0 | ~/.npm |
| 0.0 | ~/.Trash |

### Top 10 inside ~/Library/Application Support (GB)
```
  40.7  ~/Library/Application Support/Claude
   5.7  ~/Library/Application Support/Google
   1.8  ~/Library/Application Support/Slack
   0.5  ~/Library/Application Support/valleypawn
   0.4  ~/Library/Application Support/HealthOS
   0.4  ~/Library/Application Support/com.apple.wallpaper
   0.4  ~/Library/Application Support/FileProvider
   0.4  ~/Library/Application Support/zoom.us
   0.4  ~/Library/Application Support/WebEx Folder
   0.4  ~/Library/Application Support/Spotify
```

### Top 10 inside ~/Library/Containers (GB)
```
   9.4  ~/Library/Containers/com.apple.podcasts
   1.6  ~/Library/Containers/com.tinyspeck.slackmacgap
   1.3  ~/Library/Containers/com.apple.AMPArtworkAgent
   1.3  ~/Library/Containers/com.apple.mail
   1.1  ~/Library/Containers/com.microsoft.teams2
   0.5  ~/Library/Containers/com.apple.photolibraryd
   0.5  ~/Library/Containers/com.apple.Safari
   0.5  ~/Library/Containers/com.apple.geod
   0.5  ~/Library/Containers/com.apple.mediaanalysisd
   0.4  ~/Library/Containers/com.apple.CloudDocs.iCloudDriveFileProvider
```

### Top 10 inside ~/Library/Group Containers (GB)
```
   0.7  ~/Library/Group Containers/243LU875E5.groups.com.apple.podcasts
   0.6  ~/Library/Group Containers/group.com.apple.FaceTime
   0.5  ~/Library/Group Containers/UBF8T346G9.Office
   0.2  ~/Library/Group Containers/group.com.apple.VoiceMemos.shared
   0.2  ~/Library/Group Containers/group.com.apple.replicatord
   0.1  ~/Library/Group Containers/group.com.apple.notes
   0.1  ~/Library/Group Containers/group.com.apple.news
   0.1  ~/Library/Group Containers/group.com.apple.reminders
   0.0  ~/Library/Group Containers/UBF8T346G9.com.microsoft.teams
   0.0  ~/Library/Group Containers/group.com.apple.contacts
```

### Top 10 inside ~/Documents/Claude/Projects (GB)
```
   1.5  ~/Documents/Claude/Projects/Refine Social Media
   1.4  ~/Documents/Claude/Projects/Unified Search
   1.2  ~/Documents/Claude/Projects/Valley Pawn OS
   1.0  ~/Documents/Claude/Projects/Call Analysis
   1.0  ~/Documents/Claude/Projects/Training Program
   1.0  ~/Documents/Claude/Projects/Store Conduct Watch
   0.9  ~/Documents/Claude/Projects/Bravo Data Extraction
   0.5  ~/Documents/Claude/Projects/Zoom Call Pipeline
   0.4  ~/Documents/Claude/Projects/Valley Pawn Studios
   0.3  ~/Documents/Claude/Projects/eBay
```

### Top 10 inside ~/Library/CloudStorage (GB)
```
   0.1  ~/Library/CloudStorage/GoogleDrive-jdavis@fcfpawn.com
   0.0  ~/Library/CloudStorage/Claude outputs
   0.0  ~/Library/CloudStorage/.DS_Store
```

## Files over 2 GB anywhere in home
```
  62.3 ~/Parallels/Windows 11.pvm/harddisk.hdd/harddisk.hdd.0.{5fbaabe3-6958-40ff-92a7-860e329aab41}.hds
  10.0 ~/Library/Application Support/Claude/vm_bundles/claudevm.bundle/rootfs.img
   9.9 ~/Library/Application Support/Claude/vm_bundles/claudevm.bundle/sessiondata.img
   8.4 ~/.ollama/models/blobs/sha256-2049f5674b1e92b4464e5729975c9689fcfbf0b0e4443ccf10b5339f370f9a54
   7.6 ~/.vp-studio/offsync/unified-search/index.db
```

## Recent guard actions
```
2026-11-24 04:10:05 [clean] trimmed claude-cli-nodejs cache (was 0.0 GB, kept last 7 days)
2026-11-24 04:10:05 [clean] free 43 GB -> 43 GB
2026-11-25 04:10:04 [clean] trimmed claude-cli-nodejs cache (was 0.0 GB, kept last 7 days)
2026-11-25 04:10:04 [clean] free 24 GB -> 24 GB
2026-11-26 04:10:07 [clean] trimmed claude-cli-nodejs cache (was 0.0 GB, kept last 7 days)
2026-11-26 04:10:08 [clean] deleted 1 log/crash files older than 30 days
2026-11-26 04:10:08 [clean] free 32 GB -> 32 GB
2026-11-27 04:10:05 [clean] trimmed claude-cli-nodejs cache (was 0.0 GB, kept last 7 days)
2026-11-27 04:10:05 [clean] free 29 GB -> 29 GB
2026-11-28 04:10:04 [clean] trimmed claude-cli-nodejs cache (was 0.0 GB, kept last 7 days)
2026-11-28 04:10:04 [clean] free 37 GB -> 37 GB
2026-11-29 04:10:04 [clean] trimmed claude-cli-nodejs cache (was 0.0 GB, kept last 7 days)
2026-11-29 04:10:04 [clean] free 39 GB -> 39 GB
2026-11-29 04:20:03 [report] trimmed claude-cli-nodejs cache (was 0.0 GB, kept last 7 days)
2026-11-29 04:20:03 [report] free 39 GB -> 39 GB
```
