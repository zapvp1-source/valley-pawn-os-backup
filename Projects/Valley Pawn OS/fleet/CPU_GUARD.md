# CPU Guard — 2026-12-22 00:10 EST

Native agent com.valleypawn.cpu-guard (bin/cpu_guard.sh), every 5 min. See header of the script.

## Load
0:10  up 9 days, 10:26, 1 user, load averages: 2.90 2.95 2.86

## Process states (R=running, U=waiting on disk)
```
   5 R 1468 S    5 U 
2 awk
2 /Applications/Parallels
1 ps
1 /usr/libexec/diskimagesiod
1 /sbin/launchd
1 /bin/bash
1 /System/Library/PrivateFrameworks/FileProvider.framework/Support/fileproviderd
1 /System/Library/PrivateFrameworks/CloudKitDaemon.framework/Support/cloudd
```

## Top CPU right now
```
 %CPU NI   PID COMM
148.8  0  1331 /Applications/Parallels Desktop.app/Contents/MacOS//Parallels VM.app/Contents/MacOS/prl_vm_app
 20.3  0 87875 /Applications/Microsoft Word.app/Contents/MacOS/Microsoft Word
  8.6  0   790 /System/Library/PrivateFrameworks/CloudKitDaemon.framework/Support/cloudd
  7.7  0   453 /usr/libexec/runningboardd
  5.9  0   763 /System/Library/PrivateFrameworks/iCloudDriveCore.framework/Versions/A/Support/bird
  5.5  0   448 /System/Library/PrivateFrameworks/SkyLight.framework/Resources/WindowServer
  5.3  0   651 /usr/libexec/sysmond
  5.2  0   752 /usr/libexec/trustd
  5.2  0   807 /usr/libexec/nsurlsessiond
  4.5  0 31984 /bin/bash
  3.6  0   641 /System/Library/Audio/Plug-Ins/usbaudio.bundle/Contents/MacOS/usbaudiod
```

## Memory
```
total = 1024.00M  used = 4.06M  free = 1019.94M  (encrypted)
System-wide memory free percentage: 86%
```

## Camera agents (nice should be 10)
```
```

## Hot processes (pid, consecutive 5-min samples >150%, %cpu, name)
```
```

## Large files changing inside Documents (last scan)
```
```

## Last relocation pass
```
OK already relocated: /Users/joshuadavis/Documents/Claude/Projects/Unified Search/index.db -> /Users/joshuadavis/.vp-studio/offsync/unified-search/index.db
OK already relocated: /Users/joshuadavis/Documents/Claude/Projects/Store Traffic Counter/dets -> /Users/joshuadavis/.vp-studio/offsync/store-traffic/dets
OK already relocated: /Users/joshuadavis/Documents/Claude/Projects/Store Traffic Counter/tracks -> /Users/joshuadavis/.vp-studio/offsync/store-traffic/tracks
OK already relocated: /Users/joshuadavis/Documents/Claude/Projects/Store Traffic Counter/audit -> /Users/joshuadavis/.vp-studio/offsync/store-traffic/audit
OK already relocated: /Users/joshuadavis/Documents/Claude/Projects/Store Traffic Counter/evidence -> /Users/joshuadavis/.vp-studio/offsync/store-traffic/evidence
/Users/joshuadavis/.vp-studio/offsync/store-traffic:
total 0
drwxr-xr-x@ 6 joshuadavis  staff  192 Nov  7 13:26 .
drwxr-xr-x@ 4 joshuadavis  staff  128 Nov  7 13:23 ..
drwxr-xr-x@ 7 joshuadavis  staff  224 Nov  7 13:25 audit
drwxr-xr-x@ 7 joshuadavis  staff  224 Nov  7 13:25 dets
drwxr-xr-x@ 8 joshuadavis  staff  256 Nov  7 13:26 evidence
drwxr-xr-x@ 9 joshuadavis  staff  288 Nov  7 13:25 tracks

/Users/joshuadavis/.vp-studio/offsync/unified-search:
total 16013368
drwxr-xr-x@ 5 joshuadavis  staff         160 Dec 21 05:08 .
drwxr-xr-x@ 4 joshuadavis  staff         128 Nov  7 13:23 ..
-rw-r--r--@ 1 joshuadavis  staff  8185647104 Dec 21 23:51 index.db
-rw-r--r--  1 joshuadavis  staff       32768 Dec 21 23:51 index.db-shm
```
