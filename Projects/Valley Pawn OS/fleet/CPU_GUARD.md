# CPU Guard — 2026-12-23 00:12 EST

Native agent com.valleypawn.cpu-guard (bin/cpu_guard.sh), every 5 min. See header of the script.

## Load
0:12  up 10 days, 10:28, 1 user, load averages: 3.70 3.36 3.30

## Process states (R=running, U=waiting on disk)
```
   6 R 1511 S    2 U 
1 ps
1 awk
1 /usr/libexec/searchpartyd
1 /usr/libexec/diskimagesiod
1 /bin/bash
1 /System/Library/CoreServices/TimeMachine/backupd
1 /Applications/Parallels
```

## Top CPU right now
```
 %CPU NI   PID COMM
144.7  0  1331 /Applications/Parallels Desktop.app/Contents/MacOS//Parallels VM.app/Contents/MacOS/prl_vm_app
 99.7  0   580 /usr/libexec/searchpartyd
 19.2  0   448 /System/Library/PrivateFrameworks/SkyLight.framework/Resources/WindowServer
 10.5  0 87875 /Applications/Microsoft Word.app/Contents/MacOS/Microsoft Word
  8.3  0 65745 /System/Library/CoreServices/TimeMachine/backupd
  7.1  0   757 /System/Library/CoreServices/Finder.app/Contents/MacOS/Finder
  5.3  0   790 /System/Library/PrivateFrameworks/CloudKitDaemon.framework/Support/cloudd
  5.2  0 71212 /System/Library/ExtensionKit/Extensions/Flurry.appex/Contents/MacOS/Flurry
  4.6  0   453 /usr/libexec/runningboardd
  4.4  0   651 /usr/libexec/sysmond
  2.9  0 44287 /System/Applications/Utilities/Activity Monitor.app/Contents/MacOS/Activity Monitor
```

## Memory
```
total = 1024.00M  used = 5.56M  free = 1018.44M  (encrypted)
System-wide memory free percentage: 81%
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
drwxr-xr-x@ 5 joshuadavis  staff         160 Dec 22 05:11 .
drwxr-xr-x@ 4 joshuadavis  staff         128 Nov  7 13:23 ..
-rw-r--r--@ 1 joshuadavis  staff  8185647104 Dec 22 23:55 index.db
-rw-r--r--  1 joshuadavis  staff       32768 Dec 22 23:54 index.db-shm
```
