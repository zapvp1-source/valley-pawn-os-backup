# Disk Guard — 2026-12-20 04:20:05

Native agents com.valleypawn.disk-guard (clean, daily 4:10 AM) + disk-guard-report (Sun 4:20 AM).
Script: Valley Pawn OS/bin/disk_guard.sh. Stopgap until the 2TB Mac Studio arrives (mid-Dec 2026).

## Volume
```
Filesystem      Size    Used   Avail Capacity iused ifree %iused  Mounted on
/dev/disk1s5   1995G    488G   1467G    25%    2.3M   14G    0%   /System/Volumes/Data
```
Swap files: 0.0 GB · Time Machine local snapshots: 22

## Biggest places (GB)
| GB | Path |
|---|---|
| 57.8 | ~/Parallels |
| 51.9 | ~/Library/Application Support |
| 28.7 | ~/Library/Mail |
| 26.6 | ~/Library/Mobile Documents |
| 21.7 | ~/Pictures |
| 21.3 | /Applications |
| 19.8 | ~/.vp-studio |
| 15.0 | ~/Documents |
| 13.1 | ~/Library/Messages |
| 10.2 | ~/Library/Containers |
| 8.9 | ~/Library/Caches |
| 8.4 | ~/.ollama |
| 7.0 | ~/Downloads |
| 5.3 | /Library |
| 3.3 | ~/Desktop |
| 3.0 | ~/Library/Group Containers |
| 0.7 | ~/.cache |
| 0.2 | ~/Music |
| 0.1 | ~/Library/Logs |
| 0.1 | ~/Library/CloudStorage |
| 0.0 | ~/Movies |
| 0.0 | ~/Applications (Parallels) |
| 0.0 | ~/.npm |
| 0.0 | ~/.Trash |

### Top 10 inside ~/Library/Application Support (GB)
```
  42.1  ~/Library/Application Support/Claude
   4.1  ~/Library/Application Support/Google
   1.8  ~/Library/Application Support/Slack
   0.5  ~/Library/Application Support/HealthOS
   0.5  ~/Library/Application Support/com.apple.wallpaper
   0.4  ~/Library/Application Support/valleypawn
   0.4  ~/Library/Application Support/zoom.us
   0.4  ~/Library/Application Support/Spotify
   0.4  ~/Library/Application Support/WebEx Folder
   0.4  ~/Library/Application Support/CloudDocs
```

### Top 10 inside ~/Library/Containers (GB)
```
   1.4  ~/Library/Containers/com.tinyspeck.slackmacgap
   1.4  ~/Library/Containers/com.apple.mail
   1.4  ~/Library/Containers/com.apple.Safari
   1.3  ~/Library/Containers/com.apple.AMPArtworkAgent
   1.1  ~/Library/Containers/com.microsoft.teams2
   0.6  ~/Library/Containers/com.apple.mediaanalysisd
   0.5  ~/Library/Containers/com.apple.photolibraryd
   0.4  ~/Library/Containers/com.apple.geod
   0.4  ~/Library/Containers/com.apple.CloudDocs.iCloudDriveFileProvider
   0.3  ~/Library/Containers/com.apple.messages.ShareExtension
```

### Top 10 inside ~/Library/Group Containers (GB)
```
   0.6  ~/Library/Group Containers/group.com.apple.FaceTime
   0.6  ~/Library/Group Containers/243LU875E5.groups.com.apple.podcasts
   0.5  ~/Library/Group Containers/UBF8T346G9.Office
   0.3  ~/Library/Group Containers/group.com.apple.VoiceMemos.shared
   0.3  ~/Library/Group Containers/group.com.apple.SiriTTS
   0.1  ~/Library/Group Containers/group.com.apple.notes
   0.1  ~/Library/Group Containers/group.com.apple.news
   0.1  ~/Library/Group Containers/group.com.apple.reminders
   0.1  ~/Library/Group Containers/group.com.apple.replicatord
   0.1  ~/Library/Group Containers/group.com.apple.intelligenceflow
```

### Top 10 inside ~/Documents/Claude/Projects (GB)
```
   1.9  ~/Documents/Claude/Projects/Refine Social Media
   1.8  ~/Documents/Claude/Projects/Bravo Data Extraction
   1.5  ~/Documents/Claude/Projects/Unified Search
   1.3  ~/Documents/Claude/Projects/Valley Pawn OS
   1.0  ~/Documents/Claude/Projects/Call Analysis
   1.0  ~/Documents/Claude/Projects/Valley Pawn Studios
   1.0  ~/Documents/Claude/Projects/Training Program
   1.0  ~/Documents/Claude/Projects/Store Conduct Watch
   0.5  ~/Documents/Claude/Projects/Zoom Call Pipeline
   0.4  ~/Documents/Claude/Projects/Bravo Warehouse
```

### Top 10 inside ~/Library/CloudStorage (GB)
```
   0.1  ~/Library/CloudStorage/GoogleDrive-jdavis@fcfpawn.com
   0.0  ~/Library/CloudStorage/Claude outputs
   0.0  ~/Library/CloudStorage/.DS_Store
```

## Files over 2 GB anywhere in home
```
  58.1 ~/Parallels/Windows 11.pvm/harddisk.hdd/harddisk.hdd.0.{5fbaabe3-6958-40ff-92a7-860e329aab41}.hds
  10.0 ~/Library/Application Support/Claude/vm_bundles/claudevm.bundle/rootfs.img
   9.9 ~/Library/Application Support/Claude/vm_bundles/claudevm.bundle/sessiondata.img
   8.4 ~/.ollama/models/blobs/sha256-2049f5674b1e92b4464e5729975c9689fcfbf0b0e4443ccf10b5339f370f9a54
   7.6 ~/.vp-studio/offsync/unified-search/index.db
   2.2 ~/Library/Daemon Containers/AD7E3D05-B793-4F51-8596-0FFD1AAED9EB/Data/Library/HybridSearch/index/C/index.db
```

## Recent guard actions
```
2026-12-14 04:10:05 [clean] free 1378 GB -> 1378 GB
2026-12-15 04:10:05 [clean] trimmed claude-cli-nodejs cache (was 0.0 GB, kept last 7 days)
2026-12-15 04:10:05 [clean] free 1397 GB -> 1397 GB
2026-12-16 04:10:05 [clean] trimmed claude-cli-nodejs cache (was 0.0 GB, kept last 7 days)
2026-12-16 04:10:05 [clean] free 1387 GB -> 1387 GB
2026-12-17 04:10:05 [clean] trimmed claude-cli-nodejs cache (was 0.0 GB, kept last 7 days)
2026-12-17 04:10:05 [clean] free 1359 GB -> 1359 GB
2026-12-18 04:10:03 [clean] trimmed claude-cli-nodejs cache (was 0.0 GB, kept last 7 days)
2026-12-18 04:10:03 [clean] free 1367 GB -> 1367 GB
2026-12-19 04:10:05 [clean] trimmed claude-cli-nodejs cache (was 0.0 GB, kept last 7 days)
2026-12-19 04:10:05 [clean] free 1366 GB -> 1366 GB
2026-12-20 04:10:05 [clean] trimmed claude-cli-nodejs cache (was 0.0 GB, kept last 7 days)
2026-12-20 04:10:05 [clean] free 1367 GB -> 1367 GB
2026-12-20 04:20:05 [report] trimmed claude-cli-nodejs cache (was 0.0 GB, kept last 7 days)
2026-12-20 04:20:05 [report] free 1366 GB -> 1366 GB
```
