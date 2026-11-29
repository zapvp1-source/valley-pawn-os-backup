# CPU Guard — 2026-11-29 00:10 EST

Native agent com.valleypawn.cpu-guard (bin/cpu_guard.sh), every 5 min. See header of the script.

## Load
0:10  up 6 days,  9:28, 1 user, load averages: 5.28 6.29 7.30

## Process states (R=running, U=waiting on disk)
```
  11 R  654 S    1 U 
1 sort
1 ps
1 head
1 /usr/libexec/rtcreportingd
1 /usr/libexec/diskimagesiod
1 /usr/libexec/dasd
1 /System/Library/PrivateFrameworks/iCloudDriveCore.framework/Versions/A/Support/bird
1 /System/Library/PrivateFrameworks/FileProvider.framework/Support/fileproviderd
```

## Top CPU right now
```
 %CPU NI   PID COMM
112.6  0 79050 /Applications/Google Drive.app/Contents/MacOS/Google Drive
 38.1  0  1239 /Applications/Parallels Desktop.app/Contents/MacOS//Parallels VM.app/Contents/MacOS/prl_vm_app
 21.2  0   425 /System/Library/PrivateFrameworks/SkyLight.framework/Resources/WindowServer
 14.8  0   403 /usr/libexec/dasd
 10.1  0   729 /System/Library/PrivateFrameworks/iCloudDriveCore.framework/Versions/A/Support/bird
  7.8  0   726 /System/Library/PrivateFrameworks/FileProvider.framework/Support/fileproviderd
  7.2  0   679 /System/Library/PrivateFrameworks/CloudKitDaemon.framework/Support/cloudd
  6.0  0  4099 /usr/libexec/trustd
  5.1  0   694 /System/Library/CoreServices/ControlCenter.app/Contents/MacOS/ControlCenter
  5.0  0   746 /usr/libexec/rtcreportingd
  4.2  0   721 /usr/libexec/nsurlsessiond
```

## Memory
```
total = 6144.00M  used = 4553.00M  free = 1591.00M  (encrypted)
System-wide memory free percentage: 53%
```

## Camera agents (nice should be 10)
```
61350  0   0.0 /Library/Developer/CommandLineTools/Library/Frameworks/Python3.framework/Versions/3.9/Resources/Python.app/Contents/MacOS/Python /Users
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
drwxr-xr-x@ 5 joshuadavis  staff         160 Nov 28 05:28 .
drwxr-xr-x@ 4 joshuadavis  staff         128 Nov  7 13:23 ..
-rw-r--r--@ 1 joshuadavis  staff  8185647104 Nov 28 23:34 index.db
-rw-r--r--@ 1 joshuadavis  staff       32768 Nov 28 23:34 index.db-shm
```
