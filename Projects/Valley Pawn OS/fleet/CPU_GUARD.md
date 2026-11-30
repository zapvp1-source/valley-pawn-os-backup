# CPU Guard — 2026-11-30 00:12 EST

Native agent com.valleypawn.cpu-guard (bin/cpu_guard.sh), every 5 min. See header of the script.

## Load
0:12  up 7 days,  9:30, 1 user, load averages: 9.10 9.41 9.83

## Process states (R=running, U=waiting on disk)
```
   8 R  654 S    4 U 
1 sort
1 ps
1 head
1 /usr/libexec/rtcreportingd
1 /usr/libexec/diskimagesiod
1 /usr/libexec/dasd
1 /sbin/launchd
1 /System/Library/CoreServices/TimeMachine/backupd
```

## Top CPU right now
```
 %CPU NI   PID COMM
140.0  0  1239 /Applications/Parallels Desktop.app/Contents/MacOS//Parallels VM.app/Contents/MacOS/prl_vm_app
111.4  0 40869 /Applications/Google Drive.app/Contents/MacOS/Google Drive
 60.3  0   403 /usr/libexec/dasd
 24.7  0   425 /System/Library/PrivateFrameworks/SkyLight.framework/Resources/WindowServer
  8.7  0   428 /System/Library/CoreServices/loginwindow.app/Contents/MacOS/loginwindow
  6.2  0   694 /System/Library/CoreServices/ControlCenter.app/Contents/MacOS/ControlCenter
  5.6  0   433 /usr/libexec/runningboardd
  3.8  0   746 /usr/libexec/rtcreportingd
  3.6  0 17249 /System/Library/PrivateFrameworks/CoreSuggestions.framework/Versions/A/Support/suggestd
  3.5  0  1120 /usr/libexec/sysmond
  3.3  0 31816 /bin/bash
```

## Memory
```
total = 5120.00M  used = 4462.19M  free = 657.81M  (encrypted)
System-wide memory free percentage: 51%
```

## Camera agents (nice should be 10)
```
31762  0   0.0 /Library/Developer/CommandLineTools/Library/Frameworks/Python3.framework/Versions/3.9/Resources/Python.app/Contents/MacOS/Python /Users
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
total 15987656
drwxr-xr-x@ 5 joshuadavis  staff         160 Nov 29 05:06 .
drwxr-xr-x@ 4 joshuadavis  staff         128 Nov  7 13:23 ..
-rw-r--r--@ 1 joshuadavis  staff  8185647104 Nov 29 23:42 index.db
-rw-r--r--@ 1 joshuadavis  staff       32768 Nov 29 23:41 index.db-shm
```
