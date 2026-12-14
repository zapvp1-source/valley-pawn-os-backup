#!/usr/bin/env python3
"""icloud_keep_local.py — native self-heal for iCloud "dataless" files (added 2026-12-03).

Why: ~/Documents is iCloud-synced. When the Mac's disk runs tight, macOS turns files under
~/Documents/Claude into dataless placeholders (contents only in iCloud) even though
"Optimize Mac Storage" is OFF (Joshua confirmed 12/3). Any reader that is not allowed to
download (the Windows VM over \\Mac\Home, the Cowork VM) then gets EDEADLK / "Resource deadlock
avoided" and automations stop (12/1 Bravo watcher outage, 6:30 AM-5:56 PM).

What: every run, walk ~/Documents/Claude (Scheduled + Projects + tools + root files), find files
with the SF_DATALESS flag (stat only, no download), and materialize them by reading them from
this host process (a normal host read triggers the iCloud download). Priority order puts the
Bravo/automation folders first. Time-capped, disk-guarded, log only — never deletes, never
moves, never posts to Slack.

Output: fleet/ICLOUD_KEEP_LOCAL.md (one line per run), receipt via vp_receipt.py if present.
Modes: (default) heal | --report (count only).
"""
import os, sys, time, stat, shutil, subprocess

HOME = os.path.expanduser('~')
ROOT = os.path.join(HOME, 'Documents', 'Claude')
OS_DIR = os.path.join(ROOT, 'Projects', 'Valley Pawn OS')
LOG = os.path.join(OS_DIR, 'fleet', 'ICLOUD_KEEP_LOCAL.md')
SF_DATALESS = getattr(stat, 'SF_DATALESS', 0x40000000)
TIME_CAP = int(os.environ.get('KEEP_LOCAL_TIME_CAP', '780'))   # stay under a 15-min cycle
MIN_FREE_GB = 8
SKIP_DIRS = {'.git', 'node_modules', '__pycache__', '.venv', 'venv', '_backups', '_cancelled', '_archive', 'archive', 'processed'}
KEEP_EXT = {'.ahk', '.ps1', '.py', '.sh', '.cmd', '.bat', '.json', '.jsonl', '.md', '.txt', '.csv', '.tsv',
            '.plist', '.js', '.mjs', '.ts', '.yaml', '.yml', '.toml', '.ini', '.cfg', '.conf', '.env', '.sql',
            '.html', '.css', '.xlsx', '.ahk2', ''}


def wanted(p):
    name = os.path.basename(p)
    if '.bak' in name or name.endswith('~'):
        return False
    return os.path.splitext(name)[1].lower() in KEEP_EXT
PRIORITY = [
    # 2026-12-03 evening: a mass eviction left the agents' own scripts dataless (bin/ wrappers, vp_lib.sh) and the
    # whole fleet stopped while this walk spent its time cap on old Bravo output files. Code and config go first.
    os.path.join(OS_DIR, 'bin'),
    # 2026-12-12: 59k-file eviction at ~04:00 left 7 Bravo handler files dataless; the watcher could not load and
    # Bravo pulls were down 04:08-08:33 while this walk worked through fleet/. Bravo code goes right after bin/.
    os.path.join(ROOT, 'Projects', 'Bravo Data Extraction', 'lib'),
    os.path.join(ROOT, 'Projects', 'Bravo Data Extraction', 'reports'),
    os.path.join(OS_DIR, 'fleet'),
    os.path.join(ROOT, 'Projects', 'Bravo Warehouse'),
    os.path.join(ROOT, 'Projects', 'Business Dashboard Website', 'vortex'),
    os.path.join(ROOT, 'Projects', 'Quickbooks Set UP'),
    os.path.join(ROOT, 'Projects', 'Bravo Data Extraction'),
    os.path.join(ROOT, 'Projects', 'Bravo Pipeline'),
    os.path.join(ROOT, 'Scheduled'),
    OS_DIR,
    os.path.join(ROOT, 'Projects', 'Life OS'),
    # 2026-12-03 (automation audit): small folders that live agents read every day; each one broke today
    # (ffl-guardian roster, loan reminder opt-outs, seasonal check) while it waited behind the big archives.
    os.path.join(ROOT, 'Projects', 'Compliance'),
    os.path.join(ROOT, 'Projects', 'Loan Reminder Texts'),
    os.path.join(ROOT, 'Projects', 'Seasonal Campaigns'),
    os.path.join(ROOT, 'Projects', 'Daily Funds Verification'),
    os.path.join(ROOT, 'Projects', 'Bonus Program'),
    os.path.join(ROOT, 'Projects', 'Gift Card & Store Credit'),
    os.path.join(ROOT, 'tools'),
    os.path.join(ROOT, 'app-support-skills'),
    ROOT,   # everything else
]


def free_gb():
    try:
        return shutil.disk_usage(HOME).free / 1e9
    except Exception:
        return 999.0


def walk(top, seen):
    for d, dirs, files in os.walk(top):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS and os.path.join(d, x) not in seen]
        for f in files:
            p = os.path.join(d, f)
            if p in seen:
                continue
            seen.add(p)
            try:
                st = os.lstat(p)
            except OSError:
                continue
            if stat.S_ISREG(st.st_mode) and (getattr(st, 'st_flags', 0) & SF_DATALESS) and wanted(p):
                yield p, st.st_size


def _cat(p):
    r = subprocess.run(['/bin/cat', p], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=90)
    if r.returncode != 0:
        raise OSError(r.stderr.decode(errors='replace').strip()[-120:])


def materialize(p):
    """Host read first (triggers the iCloud download); if refused or stalled, ask iCloud via brctl, read again."""
    try:
        _cat(p)
        return
    except (OSError, subprocess.TimeoutExpired):
        pass
    subprocess.run(['/usr/bin/brctl', 'download', p], stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL, timeout=60)
    time.sleep(3)
    _cat(p)


def disk_guard():
    """2026-12-07: macOS turns these files into iCloud placeholders when free disk falls to ~20 GB (seen 12/7 00:00
    and 06:00: free fell ~2-13 GB/hour, then 30-49k files were evicted). The space is held by hourly local Time
    Machine snapshots pinning the Parallels disk's churn while the network backup is failing. Release it BEFORE the
    eviction point: below 40 GB free, ask macOS to thin local snapshots (Apple's own safe command; never while a
    backup is running). Log only."""
    f0 = free_gb()
    if f0 >= 40:
        return ''
    try:
        st = subprocess.run(['/usr/bin/tmutil', 'status'], capture_output=True, text=True, timeout=30).stdout
        if 'Running = 1' in st:
            return f' — disk guard: {f0:.0f} GB free, backup running, not thinned'
        subprocess.run(['/usr/bin/tmutil', 'thinlocalsnapshots', '/', '60000000000', '4'],
                       capture_output=True, text=True, timeout=180)
        return f' — disk guard: thinned local snapshots, free {f0:.0f} -> {free_gb():.0f} GB'
    except Exception as e:
        return f' — disk guard error: {str(e)[:80]}'


def main():
    report = '--report' in sys.argv
    t0 = time.time()
    guard = '' if report else disk_guard()
    seen, found, healed, failed, skipped_space = set(), 0, 0, 0, False
    bytes_healed = 0
    fails = []
    todo = []
    for top in PRIORITY:
        if os.path.isdir(top):
            todo.extend(walk(top, seen))
    found = len(todo)
    if not report:
        from concurrent.futures import ThreadPoolExecutor, as_completed
        with ThreadPoolExecutor(max_workers=8) as ex:
            futs = {}
            for p, size in todo:
                if free_gb() - size / 1e9 < MIN_FREE_GB:
                    skipped_space = True
                    break
                futs[ex.submit(lambda q=p: (time.time() - t0 < TIME_CAP) and free_gb() > MIN_FREE_GB and materialize(q) is None)] = (p, size)
            for fu in as_completed(futs):
                p, size = futs[fu]
                try:
                    if fu.result():
                        healed += 1
                        bytes_healed += size
                except Exception as e:
                    failed += 1
                    if len(fails) < 5:
                        fails.append(f'{os.path.relpath(p, ROOT)}: {str(e)[:80]}')
    remaining = found - healed
    line = (f"- {time.strftime('%Y-%m-%d %H:%M')} — {'REPORT' if report else 'HEAL'}: "
            f"dataless found {found}, downloaded {healed} ({bytes_healed/1e6:.0f} MB), failed {failed}, "
            f"left {remaining}, free {free_gb():.0f} GB, {time.time()-t0:.0f}s"
            + (" — PAUSED: low disk" if skipped_space else "")
            + guard
            + (f" — e.g. {'; '.join(fails)}" if fails else ""))
    try:   # 2026-12-07: the log itself can be an iCloud placeholder mid-eviction (EDEADLK); never die on it
        new = not os.path.exists(LOG)
        with open(LOG, 'a') as fh:
            if new:
                fh.write('# iCloud keep-local log\n\nNative agent com.valleypawn.icloud-keep-local (bin/icloud_keep_local.py). '
                         'Re-downloads any file under ~/Documents/Claude that macOS left as an iCloud placeholder.\n\n')
            fh.write(line + '\n')
    except OSError as e:
        print('log write failed:', e)
    print(line)
    rc = os.path.join(OS_DIR, 'bin', 'vp_receipt.py')
    if os.path.exists(rc) and not report:
        subprocess.run(['python3', rc, 'write', 'icloud-keep-local', '--surface', 'file', '--target', LOG, '--note', line[:200]],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
    return 0


if __name__ == '__main__':
    sys.exit(main())
