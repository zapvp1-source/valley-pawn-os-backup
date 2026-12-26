# CPU Guard — 2026-12-26 00:12 EST

Native agent com.valleypawn.cpu-guard (bin/cpu_guard.sh), every 5 min. See header of the script.

## Load
0:12  up 13 days, 10:28, 1 user, load averages: 2.74 2.91 3.18

## Process states (R=running, U=waiting on disk)
```
   6 R 1544 S 
2 awk
1 ps
1 /usr/sbin/filecoordinationd
1 /usr/libexec/runningboardd
1 /bin/bash
1 /System/Library/PrivateFrameworks/SkyLight.framework/Resources/WindowServer
1 /System/Library/PrivateFrameworks/FileProvider.framework/Support/fileproviderd
```

## Top CPU right now
```
 %CPU NI   PID COMM
120.0  0  1331 /Applications/Parallels Desktop.app/Contents/MacOS//Parallels VM.app/Contents/MacOS/prl_vm_app
 30.8  0   448 /System/Library/PrivateFrameworks/SkyLight.framework/Resources/WindowServer
 18.4  0   771 /System/Library/PrivateFrameworks/FileProvider.framework/Support/fileproviderd
 16.1  0 87875 /Applications/Microsoft Word.app/Contents/MacOS/Microsoft Word
 10.9  0   453 /usr/libexec/runningboardd
 10.7  0   763 /System/Library/PrivateFrameworks/iCloudDriveCore.framework/Versions/A/Support/bird
  6.1  0   790 /System/Library/PrivateFrameworks/CloudKitDaemon.framework/Support/cloudd
  6.0  0   651 /usr/libexec/sysmond
  5.9  0 90886 /System/Library/ExtensionKit/Extensions/Flurry.appex/Contents/MacOS/Flurry
  3.6  0   807 /usr/libexec/nsurlsessiond
  3.5  0 44287 /System/Applications/Utilities/Activity Monitor.app/Contents/MacOS/Activity Monitor
```

## Memory
```
total = 1024.00M  used = 5.56M  free = 1018.44M  (encrypted)
System-wide memory free percentage: 80%
```

## Camera agents (nice should be 10)
```
72983  0   0.0 /Library/Developer/CommandLineTools/Library/Frameworks/Python3.framework/Versions/3.9/Resources/Python.app/Contents/MacOS/Python /Users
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
drwxr-xr-x@ 5 joshuadavis  staff         160 Dec 25 05:03 .
drwxr-xr-x@ 4 joshuadavis  staff         128 Nov  7 13:23 ..
-rw-r--r--@ 1 joshuadavis  staff  8185647104 Dec 25 23:50 index.db
-rw-r--r--  1 joshuadavis  staff       32768 Dec 25 23:50 index.db-shm
```
