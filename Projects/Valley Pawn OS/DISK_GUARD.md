# Disk Guard — 2026-12-13 04:20:03

Native agents com.valleypawn.disk-guard (clean, daily 4:10 AM) + disk-guard-report (Sun 4:20 AM).
Script: Valley Pawn OS/bin/disk_guard.sh. Stopgap until the 2TB Mac Studio arrives (mid-Dec 2026).

## Volume
```
Filesystem      Size    Used   Avail Capacity iused ifree %iused  Mounted on
/dev/disk1s5   1995G    455G   1500G    24%    2.0M   15G    0%   /System/Volumes/Data
```
Swap files: 0.0 GB · Time Machine local snapshots: 8

## Biggest places (GB)
| GB | Path |
|---|---|
| 64.7 | ~/Parallels |
| 50.1 | ~/Library/Application Support |
| 28.4 | ~/Library/Mail |
| 21.3 | ~/Pictures |
| 20.0 | /Applications |
| 19.7 | ~/.vp-studio |
| 13.4 | ~/Documents |
| 12.5 | ~/Library/Mobile Documents |
| 12.1 | ~/Library/Messages |
| 9.1 | ~/Library/Containers |
| 8.4 | ~/.ollama |
| 6.9 | ~/Downloads |
| 5.1 | /Library |
| 3.0 | ~/Library/Group Containers |
| 2.0 | ~/Library/Caches |
| 1.6 | ~/Desktop |
| 0.3 | ~/.cache |
| 0.2 | ~/Music |
| 0.1 | ~/Library/CloudStorage |
| 0.0 | ~/Movies |
| 0.0 | ~/Library/Logs |
| 0.0 | ~/Applications (Parallels) |
| 0.0 | ~/.npm |
| 0.0 | ~/.Trash |

### Top 10 inside ~/Library/Application Support (GB)
```
  40.3  ~/Library/Application Support/Claude
   4.1  ~/Library/Application Support/Google
   1.8  ~/Library/Application Support/Slack
   0.6  ~/Library/Application Support/CloudDocs
   0.5  ~/Library/Application Support/com.apple.wallpaper
   0.4  ~/Library/Application Support/HealthOS
   0.4  ~/Library/Application Support/valleypawn
   0.4  ~/Library/Application Support/zoom.us
   0.4  ~/Library/Application Support/Spotify
   0.4  ~/Library/Application Support/WebEx Folder
```

### Top 10 inside ~/Library/Containers (GB)
```
   1.4  ~/Library/Containers/com.tinyspeck.slackmacgap
   1.4  ~/Library/Containers/com.apple.mail
   1.3  ~/Library/Containers/com.apple.AMPArtworkAgent
   1.1  ~/Library/Containers/com.microsoft.teams2
   0.6  ~/Library/Containers/com.apple.mediaanalysisd
   0.5  ~/Library/Containers/com.apple.photolibraryd
   0.5  ~/Library/Containers/com.apple.Safari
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
   0.1  ~/Library/Group Containers/group.com.apple.reminders
   0.1  ~/Library/Group Containers/group.com.apple.news
   0.1  ~/Library/Group Containers/group.com.apple.replicatord
   0.1  ~/Library/Group Containers/group.com.apple.intelligenceflow
```

### Top 10 inside ~/Documents/Claude/Projects (GB)
```
   1.8  ~/Documents/Claude/Projects/Refine Social Media
   1.5  ~/Documents/Claude/Projects/Unified Search
   1.3  ~/Documents/Claude/Projects/Bravo Data Extraction
   1.3  ~/Documents/Claude/Projects/Valley Pawn OS
   1.0  ~/Documents/Claude/Projects/Call Analysis
   1.0  ~/Documents/Claude/Projects/Training Program
   1.0  ~/Documents/Claude/Projects/Store Conduct Watch
   0.9  ~/Documents/Claude/Projects/Valley Pawn Studios
   0.5  ~/Documents/Claude/Projects/Zoom Call Pipeline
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
  65.4 ~/Parallels/Windows 11.pvm/harddisk.hdd/harddisk.hdd.0.{5fbaabe3-6958-40ff-92a7-860e329aab41}.hds
  10.0 ~/Library/Application Support/Claude/vm_bundles/claudevm.bundle/rootfs.img
   9.9 ~/Library/Application Support/Claude/vm_bundles/claudevm.bundle/sessiondata.img
   8.4 ~/.ollama/models/blobs/sha256-2049f5674b1e92b4464e5729975c9689fcfbf0b0e4443ccf10b5339f370f9a54
   7.6 ~/.vp-studio/offsync/unified-search/index.db
   2.4 ~/Library/Metadata/CoreSpotlight/DocumentProcessing/PipelineStorage/LSSR5EventsandordersBackground/Journals/NSFileProtectionCompleteUntilFirstUserAuthentication/evt_v12_journalAttr_AE14C5AF-8F9C-4D9A-A082-076177818F72_2358913_16.journal
   2.4 ~/Library/Metadata/CoreSpotlight/DocumentProcessing/PipelineStorage/Embedding/Journals/NSFileProtectionCompleteUntilFirstUserAuthentication/evt_v12_journalAttr_AE14C5AF-8F9C-4D9A-A082-076177818F72_2358913_16.journal
```

## Recent guard actions
```
2026-12-12 13:08:46 [report] free 1493 GB -> 1493 GB
2026-12-12 13:09:25 [report] report written
2026-12-12 13:46:47 [report] free 1490 GB -> 1490 GB
2026-12-12 13:47:47 [report] report written
2026-12-13 04:10:05 [clean] free 1398 GB -> 1398 GB
2026-12-13 04:20:02 [report] free 1397 GB -> 1397 GB
```
