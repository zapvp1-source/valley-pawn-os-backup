# CPU Guard — 2026-12-08 00:13 EST

Native agent com.valleypawn.cpu-guard (bin/cpu_guard.sh), every 5 min. See header of the script.

## Load
0:13  up 2 days,  9:47, 1 user, load averages: 15.20 16.64 17.63

## Process states (R=running, U=waiting on disk)
```
   9 R  614 S    2 U    2 Z 
1 sort
1 ps
1 head
1 awk
1 /usr/libexec/dasd
1 /Users/joshuadavis/.local/bin/claude
1 /System/Library/PrivateFrameworks/FileProvider.framework/Support/fileproviderd
1 /System/Library/PrivateFrameworks/CoreSuggestions.framework/Versions/A/Support/suggestd
```

## Top CPU right now
```
 %CPU NI   PID COMM
135.6  0  1133 /Applications/Parallels Desktop.app/Contents/MacOS//Parallels VM.app/Contents/MacOS/prl_vm_app
105.2  0   983 /System/Library/PrivateFrameworks/FileProvider.framework/Support/fileproviderd
 35.7  0   691 /System/Library/PrivateFrameworks/SkyLight.framework/Resources/WindowServer
 28.3  0 36551 /Applications/Google Drive.app/Contents/MacOS/Google Drive
 20.7  0  6170 /Users/joshuadavis/.local/bin/claude
 18.9  0  1028 /System/Library/PrivateFrameworks/CoreSuggestions.framework/Versions/A/Support/suggestd
 16.7  0  1052 /System/Library/ExtensionKit/Extensions/WallpaperAerialsExtension.appex/Contents/MacOS/WallpaperAerialsExtension
 11.0  0   844 /usr/libexec/rtcreportingd
  7.8  0   616 /usr/libexec/logd
  7.2  0   973 /System/Library/Frameworks/CoreServices.framework/Versions/A/Frameworks/Metadata.framework/Versions/A/Support/corespotlightd
  6.5  0  5326 /System/Applications/Mail.app/Contents/MacOS/Mail
```

## Memory
```
total = 3072.00M  used = 2524.25M  free = 547.75M  (encrypted)
System-wide memory free percentage: 50%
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
total 15987656
drwxr-xr-x@ 5 joshuadavis  staff         160 Dec  7 05:10 .
drwxr-xr-x@ 4 joshuadavis  staff         128 Nov  7 13:23 ..
-rw-r--r--@ 1 joshuadavis  staff  8185647104 Dec  7 23:55 index.db
-rw-r--r--@ 1 joshuadavis  staff       32768 Dec  7 23:55 index.db-shm
```
