# CPU Guard — 2026-12-11 00:14 EST

Native agent com.valleypawn.cpu-guard (bin/cpu_guard.sh), every 5 min. See header of the script.

## Load
0:14  up 5 days,  9:48, 1 user, load averages: 15.67 19.94 24.41

## Process states (R=running, U=waiting on disk)
```
  10 R  635 S    1 U 
1 ps
1 head
1 /usr/libexec/logd
1 /usr/libexec/dasd
1 /System/Library/PrivateFrameworks/SkyLight.framework/Resources/WindowServer
1 /System/Library/PrivateFrameworks/MediaAnalysis.framework/Versions/A/mediaanalysisd
1 /System/Library/PrivateFrameworks/FileProvider.framework/Support/fileproviderd
1 /System/Library/Frameworks/CoreSpotlight.framework/spotlightknowledged
```

## Top CPU right now
```
 %CPU NI   PID COMM
159.7  0   983 /System/Library/PrivateFrameworks/FileProvider.framework/Support/fileproviderd
140.0  0  3440 /System/Library/PrivateFrameworks/MediaAnalysis.framework/Versions/A/mediaanalysisd
138.1  0  1133 /Applications/Parallels Desktop.app/Contents/MacOS//Parallels VM.app/Contents/MacOS/prl_vm_app
100.0  0 82339 /Applications/Google Drive.app/Contents/MacOS/Google Drive
 41.4  0 20964 /System/Library/Frameworks/CoreSpotlight.framework/spotlightknowledged
 24.4  0   691 /System/Library/PrivateFrameworks/SkyLight.framework/Resources/WindowServer
 18.3  0   669 /usr/libexec/dasd
 18.3  0  5326 /System/Applications/Mail.app/Contents/MacOS/Mail
 14.9  0  1052 /System/Library/ExtensionKit/Extensions/WallpaperAerialsExtension.appex/Contents/MacOS/WallpaperAerialsExtension
 12.1  0   973 /System/Library/Frameworks/CoreServices.framework/Versions/A/Frameworks/Metadata.framework/Versions/A/Support/corespotlightd
 11.8  0   844 /usr/libexec/rtcreportingd
```

## Memory
```
total = 6144.00M  used = 5527.94M  free = 616.06M  (encrypted)
System-wide memory free percentage: 54%
```

## Camera agents (nice should be 10)
```
 6573  0   0.0 /Library/Developer/CommandLineTools/Library/Frameworks/Python3.framework/Versions/3.9/Resources/Python.app/Contents/MacOS/Python /Users
```

## Hot processes (pid, consecutive 5-min samples >150%, %cpu, name)
```
983 1 173.4 fileproviderd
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
drwxr-xr-x@ 5 joshuadavis  staff         160 Dec 10 05:07 .
drwxr-xr-x@ 4 joshuadavis  staff         128 Nov  7 13:23 ..
-rw-r--r--@ 1 joshuadavis  staff  8185647104 Dec 10 23:52 index.db
-rw-r--r--@ 1 joshuadavis  staff       32768 Dec 10 23:52 index.db-shm
```
