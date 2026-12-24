# CPU Guard — 2026-12-24 00:14 EST

Native agent com.valleypawn.cpu-guard (bin/cpu_guard.sh), every 5 min. See header of the script.

## Load
0:14  up 11 days, 10:30, 1 user, load averages: 2.40 3.26 3.40

## Process states (R=running, U=waiting on disk)
```
   3 R 1513 S    5 U 
1 ps
1 awk
1 /usr/libexec/diskimagesiod
1 /sbin/launchd
1 /bin/bash
1 /System/Library/CoreServices/TimeMachine/backupd
1 /Applications/Google
```

## Top CPU right now
```
 %CPU NI   PID COMM
 43.2  0  1331 /Applications/Parallels Desktop.app/Contents/MacOS//Parallels VM.app/Contents/MacOS/prl_vm_app
 22.1  0   448 /System/Library/PrivateFrameworks/SkyLight.framework/Resources/WindowServer
 16.3  0 87875 /Applications/Microsoft Word.app/Contents/MacOS/Microsoft Word
  9.0  0   651 /usr/libexec/sysmond
  8.6  0   453 /usr/libexec/runningboardd
  3.7  0 92744 /bin/bash
  3.4  0 85804 /System/Library/ExtensionKit/Extensions/Flurry.appex/Contents/MacOS/Flurry
  3.1  0   641 /System/Library/Audio/Plug-Ins/usbaudio.bundle/Contents/MacOS/usbaudiod
  2.7  0 26770 /Applications/Claude.app/Contents/MacOS/Claude
  2.2  0 97839 /Applications/Google Chrome.app/Contents/MacOS/Google Chrome
  1.9  0   441 /usr/sbin/bluetoothd
```

## Memory
```
total = 1024.00M  used = 5.56M  free = 1018.44M  (encrypted)
System-wide memory free percentage: 81%
```

## Camera agents (nice should be 10)
```
92558  0   0.0 /Library/Developer/CommandLineTools/Library/Frameworks/Python3.framework/Versions/3.9/Resources/Python.app/Contents/MacOS/Python /Users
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
drwxr-xr-x@ 5 joshuadavis  staff         160 Dec 23 05:13 .
drwxr-xr-x@ 4 joshuadavis  staff         128 Nov  7 13:23 ..
-rw-r--r--@ 1 joshuadavis  staff  8185647104 Dec 23 23:58 index.db
-rw-r--r--  1 joshuadavis  staff       32768 Dec 23 23:58 index.db-shm
```
