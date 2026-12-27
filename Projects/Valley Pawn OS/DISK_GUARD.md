# Disk Guard — 2026-12-26 13:05:36

Native agents com.valleypawn.disk-guard (clean, daily 4:10 AM) + disk-guard-report (Sun 4:20 AM).
Script: Valley Pawn OS/bin/disk_guard.sh. Stopgap until the 2TB Mac Studio arrives (mid-Dec 2026).

## Volume
```
Filesystem      Size    Used   Avail Capacity iused ifree %iused  Mounted on
/dev/disk3s5   1995G    488G   1479G    25%    2.4M   14G    0%   /System/Volumes/Data
```
Swap files: 0.0 GB · Time Machine local snapshots: 3

## Biggest places (GB)
| GB | Path |
|---|---|
| 55.1 | ~/Parallels |
| 53.7 | ~/Library/Application Support |
| 28.8 | ~/Library/Mail |
| 26.6 | ~/Library/Mobile Documents |
| 21.6 | ~/Pictures |
| 21.3 | /Applications |
| 20.0 | ~/.vp-studio |
| 15.8 | ~/Documents |
| 13.7 | ~/Library/Messages |
| 10.3 | ~/Library/Containers |
| 8.4 | ~/.ollama |
| 7.1 | ~/Downloads |
| 5.4 | /Library |
| 3.7 | ~/Library/Caches |
| 3.4 | ~/Desktop |
| 3.0 | ~/Library/Group Containers |
| 0.7 | ~/.cache |
| 0.2 | ~/Music |
| 0.2 | ~/Library/CloudStorage |
| 0.1 | ~/Library/Logs |
| 0.0 | ~/Movies |
| 0.0 | ~/Applications (Parallels) |
| 0.0 | ~/.npm |
| 0.0 | ~/.Trash |

### Top 10 inside ~/Library/Application Support (GB)
```
  43.5  ~/Library/Application Support/Claude
   4.3  ~/Library/Application Support/Google
   1.8  ~/Library/Application Support/Slack
   0.5  ~/Library/Application Support/HealthOS
   0.5  ~/Library/Application Support/com.apple.wallpaper
   0.4  ~/Library/Application Support/valleypawn
   0.4  ~/Library/Application Support/CloudDocs
   0.4  ~/Library/Application Support/zoom.us
   0.4  ~/Library/Application Support/Spotify
   0.4  ~/Library/Application Support/WebEx Folder
```

### Top 10 inside ~/Library/Containers (GB)
```
   1.5  ~/Library/Containers/com.tinyspeck.slackmacgap
   1.4  ~/Library/Containers/com.apple.mail
   1.3  ~/Library/Containers/com.apple.AMPArtworkAgent
   1.3  ~/Library/Containers/com.apple.Safari
   1.1  ~/Library/Containers/com.microsoft.teams2
   0.6  ~/Library/Containers/com.apple.mediaanalysisd
   0.5  ~/Library/Containers/com.apple.photolibraryd
   0.4  ~/Library/Containers/com.apple.geod
   0.4  ~/Library/Containers/com.apple.CloudDocs.iCloudDriveFileProvider
   0.3  ~/Library/Containers/com.apple.messages.ShareExtension
```

### Top 10 inside ~/Library/Group Containers (GB)
```
   0.7  ~/Library/Group Containers/group.com.apple.FaceTime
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
   2.1  ~/Documents/Claude/Projects/Bravo Data Extraction
   2.1  ~/Documents/Claude/Projects/Refine Social Media
   1.5  ~/Documents/Claude/Projects/Unified Search
   1.4  ~/Documents/Claude/Projects/Valley Pawn OS
   1.0  ~/Documents/Claude/Projects/Call Analysis
   1.0  ~/Documents/Claude/Projects/Valley Pawn Studios
   1.0  ~/Documents/Claude/Projects/Training Program
   1.0  ~/Documents/Claude/Projects/Store Conduct Watch
   0.5  ~/Documents/Claude/Projects/Zoom Call Pipeline
   0.4  ~/Documents/Claude/Projects/Bravo Warehouse
```

### Top 10 inside ~/Library/CloudStorage (GB)
```
   0.2  ~/Library/CloudStorage/GoogleDrive-jdavis@fcfpawn.com
   0.0  ~/Library/CloudStorage/Claude outputs
   0.0  ~/Library/CloudStorage/.DS_Store
```

## Files over 2 GB anywhere in home
```
  55.3 ~/Parallels/Windows 11.pvm/harddisk.hdd/harddisk.hdd.0.{5fbaabe3-6958-40ff-92a7-860e329aab41}.hds
  10.0 ~/Library/Application Support/Claude/vm_bundles/claudevm.bundle/rootfs.img
   9.9 ~/Library/Application Support/Claude/vm_bundles/claudevm.bundle/sessiondata.img
   8.4 ~/.ollama/models/blobs/sha256-2049f5674b1e92b4464e5729975c9689fcfbf0b0e4443ccf10b5339f370f9a54
   7.6 ~/.vp-studio/offsync/unified-search/index.db
   2.2 ~/Library/Daemon Containers/AD7E3D05-B793-4F51-8596-0FFD1AAED9EB/Data/Library/HybridSearch/index/C/index.db
```

## Recent guard actions
```
2026-12-20 04:20:52 [report] report written
2026-12-21 04:10:05 [clean] trimmed claude-cli-nodejs cache (was 0.0 GB, kept last 7 days)
2026-12-21 04:10:05 [clean] free 1375 GB -> 1375 GB
2026-12-22 04:10:04 [clean] trimmed claude-cli-nodejs cache (was 0.0 GB, kept last 7 days)
2026-12-22 04:10:04 [clean] free 1348 GB -> 1348 GB
2026-12-23 04:10:04 [clean] trimmed claude-cli-nodejs cache (was 0.0 GB, kept last 7 days)
2026-12-23 04:10:04 [clean] free 1352 GB -> 1352 GB
2026-12-24 04:10:03 [clean] trimmed claude-cli-nodejs cache (was 0.0 GB, kept last 7 days)
2026-12-24 04:10:03 [clean] free 1369 GB -> 1369 GB
2026-12-25 04:10:05 [clean] trimmed claude-cli-nodejs cache (was 0.0 GB, kept last 7 days)
2026-12-25 04:10:05 [clean] free 1345 GB -> 1345 GB
2026-12-26 04:10:05 [clean] trimmed claude-cli-nodejs cache (was 0.0 GB, kept last 7 days)
2026-12-26 04:10:05 [clean] free 1357 GB -> 1357 GB
2026-12-26 13:05:36 [report] trimmed claude-cli-nodejs cache (was 0.0 GB, kept last 7 days)
2026-12-26 13:05:36 [report] free 1377 GB -> 1377 GB
```
