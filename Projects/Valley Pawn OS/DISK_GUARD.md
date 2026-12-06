# Disk Guard — 2026-12-05 15:26:04

Native agents com.valleypawn.disk-guard (clean, daily 4:10 AM) + disk-guard-report (Sun 4:20 AM).
Script: Valley Pawn OS/bin/disk_guard.sh. Stopgap until the 2TB Mac Studio arrives (mid-Dec 2026).

## Volume
```
Filesystem      Size    Used   Avail Capacity iused ifree %iused  Mounted on
/dev/disk3s5    494G    392G     64G    86%    2.4M  626M    0%   /System/Volumes/Data
```
Swap files: 0.0 GB · Time Machine local snapshots: 0

## Biggest places (GB)
| GB | Path |
|---|---|
| 74.1 | ~/Parallels |
| 52.5 | ~/Library/Application Support |
| 28.3 | ~/Library/Mail |
| 20.8 | /Applications |
| 19.9 | ~/.vp-studio |
| 19.3 | ~/Pictures |
| 11.1 | ~/Library/Messages |
| 10.6 | ~/Library/Mobile Documents |
| 10.1 | ~/Library/Containers |
| 8.4 | ~/.ollama |
| 7.1 | ~/Documents |
| 6.9 | ~/Downloads |
| 6.2 | /Library |
| 6.0 | ~/Library/Caches |
| 2.6 | ~/Library/Group Containers |
| 1.3 | ~/Desktop |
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
  42.4  ~/Library/Application Support/Claude
   4.3  ~/Library/Application Support/Google
   1.8  ~/Library/Application Support/Slack
   0.5  ~/Library/Application Support/valleypawn
   0.4  ~/Library/Application Support/HealthOS
   0.4  ~/Library/Application Support/com.apple.wallpaper
   0.4  ~/Library/Application Support/zoom.us
   0.4  ~/Library/Application Support/WebEx Folder
   0.4  ~/Library/Application Support/Spotify
   0.4  ~/Library/Application Support/FileProvider
```

### Top 10 inside ~/Library/Containers (GB)
```
   1.6  ~/Library/Containers/com.tinyspeck.slackmacgap
   1.3  ~/Library/Containers/com.apple.mail
   1.3  ~/Library/Containers/com.apple.AMPArtworkAgent
   1.1  ~/Library/Containers/com.microsoft.teams2
   1.0  ~/Library/Containers/com.apple.podcasts
   0.5  ~/Library/Containers/com.apple.photolibraryd
   0.5  ~/Library/Containers/com.apple.geod
   0.4  ~/Library/Containers/com.apple.mediaanalysisd
   0.4  ~/Library/Containers/com.apple.CloudDocs.iCloudDriveFileProvider
   0.3  ~/Library/Containers/com.apple.messages.ShareExtension
```

### Top 10 inside ~/Library/Group Containers (GB)
```
   0.6  ~/Library/Group Containers/group.com.apple.FaceTime
   0.5  ~/Library/Group Containers/UBF8T346G9.Office
   0.5  ~/Library/Group Containers/243LU875E5.groups.com.apple.podcasts
   0.3  ~/Library/Group Containers/group.com.apple.VoiceMemos.shared
   0.2  ~/Library/Group Containers/group.com.apple.replicatord
   0.1  ~/Library/Group Containers/group.com.apple.notes
   0.1  ~/Library/Group Containers/group.com.apple.news
   0.1  ~/Library/Group Containers/group.com.apple.reminders
   0.0  ~/Library/Group Containers/UBF8T346G9.com.microsoft.teams
   0.0  ~/Library/Group Containers/group.com.apple.contacts
```

### Top 10 inside ~/Documents/Claude/Projects (GB)
```
   0.8  ~/Documents/Claude/Projects/Bravo Data Extraction
   0.8  ~/Documents/Claude/Projects/Refine Social Media
   0.7  ~/Documents/Claude/Projects/Unified Search
   0.7  ~/Documents/Claude/Projects/Valley Pawn OS
   0.6  ~/Documents/Claude/Projects/Training Program
   0.5  ~/Documents/Claude/Projects/Call Analysis
   0.4  ~/Documents/Claude/Projects/Store Conduct Watch
   0.4  ~/Documents/Claude/Projects/Valley Pawn Studios
   0.2  ~/Documents/Claude/Projects/Taxes 2026
   0.2  ~/Documents/Claude/Projects/Business Dashboard Website
```

### Top 10 inside ~/Library/CloudStorage (GB)
```
   0.1  ~/Library/CloudStorage/GoogleDrive-jdavis@fcfpawn.com
   0.0  ~/Library/CloudStorage/Claude outputs
   0.0  ~/Library/CloudStorage/.DS_Store
```

## Files over 2 GB anywhere in home
```
  67.9 ~/Parallels/Windows 11.pvm/harddisk.hdd/harddisk.hdd.0.{5fbaabe3-6958-40ff-92a7-860e329aab41}.hds
  10.0 ~/Library/Application Support/Claude/vm_bundles/claudevm.bundle/rootfs.img
   9.9 ~/Library/Application Support/Claude/vm_bundles/claudevm.bundle/sessiondata.img
   8.4 ~/.ollama/models/blobs/sha256-2049f5674b1e92b4464e5729975c9689fcfbf0b0e4443ccf10b5339f370f9a54
   7.6 ~/.vp-studio/offsync/unified-search/index.db
```

## Recent guard actions
```
2026-11-30 04:10:06 [clean] free 20 GB -> 20 GB
2026-12-01 04:10:08 [clean] trimmed claude-cli-nodejs cache (was 0.0 GB, kept last 7 days)
2026-12-01 04:10:09 [clean] free 27 GB -> 27 GB
2026-12-02 04:10:09 [clean] trimmed claude-cli-nodejs cache (was 0.0 GB, kept last 7 days)
2026-12-02 04:10:10 [clean] deleted 1 log/crash files older than 30 days
2026-12-02 04:10:10 [clean] free 37 GB -> 37 GB
2026-12-03 04:10:08 [clean] trimmed claude-cli-nodejs cache (was 0.0 GB, kept last 7 days)
2026-12-03 04:10:10 [clean] free 14 GB -> 14 GB
2026-12-04 04:10:06 [clean] trimmed claude-cli-nodejs cache (was 0.0 GB, kept last 7 days)
2026-12-04 04:10:06 [clean] deleted 1 log/crash files older than 30 days
2026-12-04 04:10:06 [clean] free 7 GB -> 7 GB
2026-12-05 04:10:05 [clean] trimmed claude-cli-nodejs cache (was 0.0 GB, kept last 7 days)
2026-12-05 04:10:05 [clean] free 26 GB -> 26 GB
2026-12-05 15:25:59 [report] trimmed claude-cli-nodejs cache (was 0.0 GB, kept last 7 days)
2026-12-05 15:26:04 [report] free 59 GB -> 59 GB
```
