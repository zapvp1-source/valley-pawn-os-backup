# CPU Guard — 2026-12-18 00:14 EST

Native agent com.valleypawn.cpu-guard (bin/cpu_guard.sh), every 5 min. See header of the script.

## Load
0:14  up 5 days, 10:30, 2 users, load averages: 2.92 3.34 3.40

## Process states (R=running, U=waiting on disk)
```
   4 R 1356 S    3 U 
1 ps
1 awk
1 /usr/libexec/diskimagesiod
1 /sbin/launchd
1 /bin/bash
1 /System/Library/PrivateFrameworks/SkyLight.framework/Resources/WindowServer
1 /System/Library/CoreServices/TimeMachine/backupd
```

## Top CPU right now
```
 %CPU NI   PID COMM
 38.8  0 17291 /Applications/Google Chrome.app/Contents/Frameworks/Google Chrome Framework.framework/Versions/158.0.8127.109/Helpers/Google Chrome Helper (Aperitif Renderer).app/Contents/MacOS/Google Chrome Helper (Aperitif Renderer)
 37.6  0  1331 /Applications/Parallels Desktop.app/Contents/MacOS//Parallels VM.app/Contents/MacOS/prl_vm_app
 15.0  0 87875 /Applications/Microsoft Word.app/Contents/MacOS/Microsoft Word
 14.9  0   448 /System/Library/PrivateFrameworks/SkyLight.framework/Resources/WindowServer
  6.6  0   453 /usr/libexec/runningboardd
  5.7  0   651 /usr/libexec/sysmond
  5.4  0   771 /System/Library/PrivateFrameworks/FileProvider.framework/Support/fileproviderd
  4.5  0   763 /System/Library/PrivateFrameworks/iCloudDriveCore.framework/Versions/A/Support/bird
  4.0  0  8924 /Applications/Google Chrome.app/Contents/Frameworks/Google Chrome Framework.framework/Versions/158.0.8127.109/Helpers/Google Chrome Helper (Aperitif Renderer).app/Contents/MacOS/Google Chrome Helper (Aperitif Renderer)
  3.5  0 99916 /bin/bash
  3.4  0   807 /usr/libexec/nsurlsessiond
```

## Memory
```
total = 0.00M  used = 0.00M  free = 0.00M  (encrypted)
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
drwxr-xr-x@ 5 joshuadavis  staff         160 Dec 17 05:03 .
drwxr-xr-x@ 4 joshuadavis  staff         128 Nov  7 13:23 ..
-rw-r--r--@ 1 joshuadavis  staff  8185647104 Dec 17 23:59 index.db
-rw-r--r--  1 joshuadavis  staff       32768 Dec 17 23:59 index.db-shm
```
