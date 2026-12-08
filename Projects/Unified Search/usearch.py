#!/usr/bin/env python3
"""Unified local search: Apple Mail (.emlx) + iCloud Drive + Google Drive cache -> SQLite FTS5.
(Apple Notes and Reminders are indexed by the sibling scripts notesindex.py / remindersindex.py.)
Usage:
  usearch.py mail        # (re)index Apple Mail
  usearch.py files       # (re)index iCloud Drive
  usearch.py gdrive      # ingest gdrive_cache/latest.jsonl into the gdrive table
  usearch.py query "..." [--mail|--files|--msgs|--notes|--reminders|--gdrive]
                          [--since YYYY-MM-DD] [--until YYYY-MM-DD] [--from addr] [--path frag] [-n N] [--json]
  usearch.py stats
  usearch.py ocrlist     # list files needing OCR
"""
import os, sys, re, sqlite3, email, email.utils, html, zipfile, time, json, zlib
from email import policy
from multiprocessing import Pool, cpu_count

HOME = os.path.expanduser("~")
PROJ = os.path.join(HOME, "Documents/Claude/Projects/Unified Search")
DB   = os.path.join(PROJ, "index.db")
MAIL = os.path.join(HOME, "Library/Mail")
ICLOUD = os.path.join(HOME, "Library/Mobile Documents/com~apple~CloudDocs")
MAXTEXT = 60000

# Fraction of the last recorded corpus count a fresh scan must reach before the
# destructive rebuild is allowed to run. See shrink_guard() below.
SHRINK_FLOOR = float(os.environ.get("USEARCH_SHRINK_FLOOR", "0.5"))


def _workers():
    """Worker cap (added 2026-08-21): full-machine pools (cpu_count-1 = 9 on the
    M1 Max) plus pdftotext children repeatedly drove load past 170 and froze the
    UI. Default 4; override with USEARCH_WORKERS env var."""
    try:
        return max(2, min(int(os.environ.get("USEARCH_WORKERS", "4")), cpu_count() - 1))
    except ValueError:
        return 4

TAG = re.compile(r"<(script|style)[^>]*>.*?</\1>", re.S | re.I)
TAG2 = re.compile(r"<[^>]+>")
WS = re.compile(r"[ \t\r\f\v]+")
NL = re.compile(r"\n{3,}")


def detag(s):
    s = TAG.sub(" ", s)
    s = TAG2.sub(" ", s)
    s = html.unescape(s)
    return NL.sub("\n\n", WS.sub(" ", s)).strip()


class ShrinkGuard(Exception):
    pass


def shrink_guard(c, corpus, found):
    """Refuse to wipe a corpus when the scan came back empty or implausibly small.

    Added 2026-09-18. Every indexer here does `DELETE FROM <corpus>` and COMMITS it
    BEFORE inserting anything, so a source that is merely UNREADABLE (not empty) makes
    the rebuild silently destroy the whole corpus. That is not theoretical: on the night
    of 2026-09-18 the mail step, running for the first time under the native launchd
    agent `com.valleypawn.usearch-refresh` instead of the old osascript path, scanned
    ~/Library/Mail and reported "found 0 messages" — a Full Disk Access (TCC) denial,
    which os.walk reports as an empty tree rather than an error. All 346,748 mail rows
    survived only because the process happened to be SIGTERM'd before the DELETE
    committed (index.db was verified untouched). The next run would have wiped them.

    Rule: a rebuild may GROW a corpus freely and may shrink it moderately, but a scan
    yielding 0 rows, or fewer than SHRINK_FLOOR of the last recorded count, aborts the
    step before the DELETE. refresh.sh then marks the step FAILED (non-zero exit), the
    hardened wrapper retries, and usearch-verify ledgers it — i.e. it surfaces loudly
    instead of destroying data quietly.

    Deliberate shrink (source really did empty out): USEARCH_ALLOW_SHRINK=1.
    """
    if os.environ.get("USEARCH_ALLOW_SHRINK") == "1":
        return
    try:
        row = c.execute("SELECT v FROM meta WHERE k=?", (corpus + "_count",)).fetchone()
        prev = int(row[0]) if row and row[0] is not None else 0
    except Exception:
        prev = 0
    if prev <= 0:
        return  # nothing recorded yet — first build, nothing to protect
    floor = int(prev * SHRINK_FLOOR)
    if found <= 0:
        raise ShrinkGuard(
            "ABORT %s: scan found 0 items but %d are indexed. The source is unreadable, "
            "not empty (Full Disk Access / volume not mounted / path moved). Refusing to "
            "DELETE %d rows. Nothing was changed." % (corpus, prev, prev))
    if found < floor:
        raise ShrinkGuard(
            "ABORT %s: scan found %d items, under the %d floor (%.0f%% of the %d indexed). "
            "Refusing to rebuild — this looks like a partially readable source. Nothing was "
            "changed. Re-run with USEARCH_ALLOW_SHRINK=1 if the shrink is real."
            % (corpus, found, floor, SHRINK_FLOOR * 100, prev))


def db_connect():
    os.makedirs(PROJ, exist_ok=True)
    c = sqlite3.connect(DB, timeout=180)
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("PRAGMA synchronous=NORMAL")
    c.execute("""CREATE VIRTUAL TABLE IF NOT EXISTS mail USING fts5(
        subject, sender, recipients, body,
        path UNINDEXED, mailbox UNINDEXED, account UNINDEXED, ts UNINDEXED, msgid UNINDEXED,
        tokenize="porter unicode61")""")
    c.execute("""CREATE VIRTUAL TABLE IF NOT EXISTS files USING fts5(
        name, folder, body,
        path UNINDEXED, ext UNINDEXED, mtime UNINDEXED, size UNINDEXED, needs_ocr UNINDEXED,
        tokenize="porter unicode61")""")
    c.execute("""CREATE VIRTUAL TABLE IF NOT EXISTS msgs USING fts5(
        body, person, chatname,
        handle UNINDEXED, service UNINDEXED, ts UNINDEXED, from_me UNINDEXED, rowid_src UNINDEXED,
        tokenize="porter unicode61")""")
    c.execute("""CREATE VIRTUAL TABLE IF NOT EXISTS notes USING fts5(
        title, body, folder,
        path_or_id UNINDEXED, mtime UNINDEXED, created UNINDEXED,
        tokenize="porter unicode61")""")
    c.execute("""CREATE VIRTUAL TABLE IF NOT EXISTS reminders USING fts5(
        title, body, list_name,
        due UNINDEXED, completed UNINDEXED, mtime UNINDEXED, path_or_id UNINDEXED,
        tokenize="porter unicode61")""")
    c.execute("""CREATE VIRTUAL TABLE IF NOT EXISTS gdrive USING fts5(
        name, folder, body,
        path_or_url UNINDEXED, mtime UNINDEXED, size UNINDEXED, mime_type UNINDEXED,
        tokenize="porter unicode61")""")
    c.execute("""CREATE VIRTUAL TABLE IF NOT EXISTS photos USING fts5(
        name, ocr_text,
        uuid UNINDEXED, date UNINDEXED, album UNINDEXED, kind UNINDEXED,
        tokenize="porter unicode61")""")
    c.execute("CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT)")
    return c


# ---------------- MAIL ----------------
# Attachment indexing (added 2026-08-05).
# Before this, parse_emlx did `if p.get_filename(): continue` — every attachment
# was skipped, so ~10,600 PDF invoices/statements living in the mail store were
# invisible to search. Attachment text is appended to `body` behind an
# [ATTACHMENT: name] marker rather than added as a new column, so the FTS5 schema
# and every existing query keep working unchanged.
ATTACH_MAX = 40000          # per-message cap on extracted attachment text
ATTACH_MAX_BYTES = 40 * 1024 * 1024
ATTACH_EXT = {"pdf", "docx", "xlsx", "pptx", "txt", "csv", "tsv",
              "rtf", "htm", "html", "eml", "json", "xml", "md"}


def _ext_of(fn):
    return fn.rsplit(".", 1)[-1].lower() if "." in fn else ""


def _text_from_bytes(data, ext):
    """docx/xlsx/pptx and plain-text formats, from an in-memory buffer."""
    if ext in ("docx", "xlsx", "pptx"):
        import io
        chunks = []
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            for nm in z.namelist():
                if nm.endswith(".xml") and any(
                        k in nm for k in ("document", "sharedStrings", "sheet",
                                          "slide", "comments", "notes")):
                    try:
                        chunks.append(z.read(nm).decode("utf-8", "ignore"))
                    except Exception:
                        pass
        return detag(" ".join(chunks))
    t = data.decode("utf-8", "ignore")
    if ext in ("htm", "html", "xml", "rtf"):
        t = detag(t)
    return WS.sub(" ", t)


def attach_text(part, fn):
    """Text from a MIME attachment carried inline in the .emlx. '' on any failure."""
    ext = _ext_of(fn)
    if ext not in ATTACH_EXT:
        return ""
    try:
        data = part.get_payload(decode=True)
    except Exception:
        return ""
    if not data or len(data) > ATTACH_MAX_BYTES:
        return ""
    try:
        if ext == "pdf":
            import tempfile
            tp = None
            try:
                with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tf:
                    tf.write(data)
                    tp = tf.name
                return pdf_text_file(tp)
            finally:
                if tp:
                    try:
                        os.unlink(tp)
                    except Exception:
                        pass
        return _text_from_bytes(data, ext)
    except Exception:
        return ""


def disk_attach_text(path):
    """Text from an attachment already saved to disk by Mail."""
    ext = _ext_of(os.path.basename(path))
    if ext not in ATTACH_EXT:
        return ""
    try:
        if os.path.getsize(path) > ATTACH_MAX_BYTES:
            return ""
        if ext == "pdf":
            return pdf_text_file(path)
        with open(path, "rb") as f:
            return _text_from_bytes(f.read(ATTACH_MAX_BYTES), ext)
    except Exception:
        return ""


def disk_attachments(path):
    """Apple Mail saves downloaded attachments to a sibling tree:
         .../Data/a/b/c/d/Messages/<n>.emlx
         .../Data/a/b/c/d/Attachments/<n>/<part>/<filename>
    Returns [(filename, fullpath), ...] for message <n>."""
    out = []
    try:
        msgdir = os.path.dirname(path)                       # .../Messages
        msgnum = os.path.basename(path).split(".")[0]
        adir = os.path.join(os.path.dirname(msgdir), "Attachments", msgnum)
        if not os.path.isdir(adir):
            return out
        for r, _, fs in os.walk(adir):
            for f in fs:
                if f.startswith("."):
                    continue
                out.append((f, os.path.join(r, f)))
    except Exception:
        pass
    return out


def parse_emlx(path):
    try:
        with open(path, "rb") as f:
            head = f.readline()
            try:
                n = int(head.strip())
            except Exception:
                return None
            raw = f.read(n)
        m = email.message_from_bytes(raw, policy=policy.default)
        body = ""
        atts = []          # [ATTACHMENT: name] + extracted text
        att_budget = ATTACH_MAX
        if m.is_multipart():
            plains, htmls = [], []
            for p in m.walk():
                fn = p.get_filename()
                if fn:
                    fn = str(fn)
                    # always record the filename so name searches work even when
                    # the body can't be extracted (images, encrypted PDFs, stubs)
                    atts.append("\n\n[ATTACHMENT: %s]\n" % fn[:300])
                    if att_budget > 0:
                        t = attach_text(p, fn)
                        if t:
                            t = t[:att_budget]
                            att_budget -= len(t)
                            atts.append(t)
                    continue
                ct = p.get_content_type()
                if ct == "text/plain":
                    try:
                        plains.append(p.get_content())
                    except Exception:
                        pass
                elif ct == "text/html":
                    try:
                        htmls.append(p.get_content())
                    except Exception:
                        pass
            body = "\n".join(plains) if plains else detag("\n".join(htmls))
        else:
            try:
                body = m.get_content()
            except Exception:
                body = ""
            if m.get_content_type() == "text/html":
                body = detag(body)
        if not isinstance(body, str):
            body = str(body)
        body = body[:MAXTEXT]
        # attachments Mail already downloaded to the sibling Attachments/ tree
        seen = set(re.findall(r"\[ATTACHMENT: ([^\]]+)\]", "".join(atts)))
        for fn, fp in disk_attachments(path):
            if fn in seen:
                atts = [a for a in atts if a != "\n\n[ATTACHMENT: %s]\n" % fn[:300]]
            atts.append("\n\n[ATTACHMENT: %s]\n" % fn[:300])
            if att_budget > 0:
                t = disk_attach_text(fp)
                if t:
                    t = t[:att_budget]
                    att_budget -= len(t)
                    atts.append(t)
        if atts:
            body = body + "".join(atts)
        subj = str(m.get("Subject", ""))[:1000]
        snd = str(m.get("From", ""))[:500]
        rcpt = " ".join(str(m.get(h, "")) for h in ("To", "Cc"))[:2000]
        d = m.get("Date")
        ts = 0
        if d:
            try:
                ts = int(email.utils.parsedate_to_datetime(d).timestamp())
            except Exception:
                ts = 0
        rel = path[len(MAIL) + 1:]
        parts = rel.split("/")
        account = parts[1] if len(parts) > 1 else ""
        mbox = "/".join(p[:-5] for p in parts if p.endswith(".mbox")) or "?"
        return (subj, snd, rcpt, body, path, mbox, account, ts,
                str(m.get("Message-Id", ""))[:300])
    except Exception:
        return None


def index_mail():
    t0 = time.time()
    print("scanning .emlx ...", flush=True)
    paths = []
    for root, dirs, fs in os.walk(MAIL):
        for f in fs:
            if f.endswith(".emlx"):
                paths.append(os.path.join(root, f))
    print("found %d messages" % len(paths), flush=True)
    c = db_connect()
    shrink_guard(c, "mail", len(paths))
    c.execute("DELETE FROM mail")
    c.commit()
    n = 0
    batch = []
    with Pool(_workers()) as pool:
        for r in pool.imap_unordered(parse_emlx, paths, chunksize=200):
            if r:
                batch.append(r)
            if len(batch) >= 3000:
                c.executemany("INSERT INTO mail VALUES(?,?,?,?,?,?,?,?,?)", batch)
                c.commit()
                n += len(batch)
                batch = []
                print("  %d/%d  %ds" % (n, len(paths), time.time() - t0), flush=True)
    if batch:
        c.executemany("INSERT INTO mail VALUES(?,?,?,?,?,?,?,?,?)", batch)
        n += len(batch)
    c.commit()
    c.execute("INSERT OR REPLACE INTO meta VALUES('mail_indexed_at',?)", (str(int(time.time())),))
    c.execute("INSERT OR REPLACE INTO meta VALUES('mail_count',?)", (str(n),))
    c.commit()
    print("MAIL DONE: %d messages in %ds" % (n, time.time() - t0), flush=True)


# ---------------- FILES ----------------
TEXT_EXT = {"txt", "md", "csv", "tsv", "json", "log", "html", "htm", "xml", "py",
            "sh", "js", "css", "rtf", "vcf", "ics", "eml", "yaml", "yml"}

BT = re.compile(rb"BT(.*?)ET", re.S)
TJ = re.compile(rb"\((?:\\.|[^\\()])*\)")


def pdf_text(raw):
    out = []
    for m in re.finditer(rb"stream\r?\n(.*?)endstream", raw, re.S):
        s = m.group(1)
        try:
            s = zlib.decompress(s)
        except Exception:
            pass
        if b"BT" not in s:
            continue
        for b in BT.findall(s):
            for t in TJ.findall(b):
                t = t[1:-1]
                t = re.sub(rb"\\([()\\])", rb"\1", t)
                try:
                    out.append(t.decode("latin-1"))
                except Exception:
                    pass
        if sum(len(x) for x in out) > MAXTEXT:
            break
    return WS.sub(" ", " ".join(out)).strip()



PDFTOTEXT = "/opt/homebrew/bin/pdftotext"

def pdf_text_file(path):
    """Real extraction via poppler; fall back to the naive stream parser."""
    if os.path.exists(PDFTOTEXT):
        try:
            import subprocess
            r = subprocess.run([PDFTOTEXT, "-q", "-enc", "UTF-8", "-l", "40", path, "-"],
                               capture_output=True, timeout=90)
            t = r.stdout.decode("utf-8", "ignore")
            if len(t.strip()) >= 20:
                return WS.sub(" ", t)[:MAXTEXT]
        except Exception:
            pass
    try:
        with open(path, "rb") as f:
            return pdf_text(f.read())
    except Exception:
        return ""


def extract_file(path):
    base = os.path.basename(path)
    ext = base.rsplit(".", 1)[-1].lower() if "." in base else ""
    needs_ocr = 0
    body = ""
    try:
        st = os.stat(path)
        if st.st_size > 80 * 1024 * 1024:
            return None
        if ext in TEXT_EXT:
            with open(path, "rb") as f:
                raw = f.read(MAXTEXT * 3)
            body = raw.decode("utf-8", "ignore")
            if ext in ("html", "htm", "xml", "rtf"):
                body = detag(body)
        elif ext in ("docx", "xlsx", "pptx"):
            chunks = []
            with zipfile.ZipFile(path) as z:
                for nm in z.namelist():
                    if nm.endswith(".xml") and any(k in nm for k in
                                                   ("document", "sharedStrings", "sheet", "slide", "comments", "notes")):
                        try:
                            chunks.append(z.read(nm).decode("utf-8", "ignore"))
                        except Exception:
                            pass
                        if sum(len(x) for x in chunks) > MAXTEXT * 3:
                            break
            body = detag(" ".join(chunks))
        elif ext == "pdf":
            body = pdf_text_file(path)
            if len(body.strip()) < 40:
                needs_ocr = 1
        elif ext in ("jpg", "jpeg", "png", "heic", "tiff", "tif", "gif"):
            needs_ocr = 1
        body = body[:MAXTEXT]
        folder = os.path.dirname(path)
        if folder.startswith(ICLOUD):
            folder = folder[len(ICLOUD) + 1:]
        elif folder.startswith(MAIL):
            rel = folder[len(MAIL) + 1:]
            mbox = "/".join(p[:-5] for p in rel.split("/") if p.endswith(".mbox"))
            folder = "MAIL ATTACHMENT " + (mbox or "")
        return (base, folder.replace("/", " "), body, path, ext,
                int(st.st_mtime), st.st_size, needs_ocr)
    except Exception:
        return None


def index_files():
    t0 = time.time()
    paths = []
    for root, dirs, fs in os.walk(ICLOUD):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for f in fs:
            if f.startswith("."):
                continue
            paths.append(os.path.join(root, f))
    n_icloud = len(paths)
    for root, dirs, fs in os.walk(MAIL):
        if "/Attachments/" not in root + "/":
            continue
        for f in fs:
            if f.startswith("."):
                continue
            paths.append(os.path.join(root, f))
    print("found %d files (%d iCloud + %d mail attachments)"
          % (len(paths), n_icloud, len(paths) - n_icloud), flush=True)
    c = db_connect()
    shrink_guard(c, "files", len(paths))
    c.execute("DELETE FROM files")
    c.commit()
    n = 0
    ocr = 0
    batch = []
    with Pool(_workers()) as pool:
        for r in pool.imap_unordered(extract_file, paths, chunksize=25):
            if r:
                batch.append(r)
                ocr += r[7]
            if len(batch) >= 800:
                c.executemany("INSERT INTO files VALUES(?,?,?,?,?,?,?,?)", batch)
                c.commit()
                n += len(batch)
                batch = []
                print("  %d/%d %ds" % (n, len(paths), time.time() - t0), flush=True)
    if batch:
        c.executemany("INSERT INTO files VALUES(?,?,?,?,?,?,?,?)", batch)
        n += len(batch)
    c.commit()
    c.execute("INSERT OR REPLACE INTO meta VALUES('files_indexed_at',?)", (str(int(time.time())),))
    c.execute("INSERT OR REPLACE INTO meta VALUES('files_count',?)", (str(n),))
    c.commit()
    print("FILES DONE: %d files (%d need OCR) in %ds" % (n, ocr, time.time() - t0), flush=True)


# ---------------- GDRIVE ----------------
# Google Drive can't be crawled from a headless launchd script -- the Google
# Drive MCP connector only exists inside a live Cowork session. Coverage is
# populated by a separate Cowork scheduled task (daily, before this nightly
# rebuild) that writes one JSON object per file to gdrive_cache/latest.jsonl:
#   {"name":..., "folder":..., "body":..., "path_or_url":..., "mtime":...,
#    "size":..., "mime_type":...}
# This function just ingests whatever is currently in that cache file into
# the `gdrive` FTS5 table -- that part IS safe to run locally every night.
GDRIVE_CACHE_DIR = os.path.join(PROJ, "gdrive_cache")
GDRIVE_CACHE = os.path.join(GDRIVE_CACHE_DIR, "latest.jsonl")


def _gdrive_mtime(raw):
    if not raw:
        return 0
    try:
        if isinstance(raw, (int, float)):
            return int(raw)
        import datetime
        s = str(raw).replace("Z", "+00:00")
        return int(datetime.datetime.fromisoformat(s).timestamp())
    except Exception:
        return 0


def index_gdrive():
    t0 = time.time()
    c = db_connect()
    n = 0
    bad = 0
    # 2026-09-18: count the cache BEFORE the destructive DELETE. Previously a missing or
    # empty cache file wiped the gdrive corpus and recorded count 0 (see shrink_guard).
    if not os.path.exists(GDRIVE_CACHE):
        print("no gdrive cache at %s (nothing to ingest)" % GDRIVE_CACHE, flush=True)
        shrink_guard(c, "gdrive", 0)
        c.execute("DELETE FROM gdrive")
        c.execute("INSERT OR REPLACE INTO meta VALUES('gdrive_indexed_at',?)", (str(int(time.time())),))
        c.execute("INSERT OR REPLACE INTO meta VALUES('gdrive_count',?)", ("0",))
        c.commit()
        return
    with open(GDRIVE_CACHE, "r", encoding="utf-8") as f:
        cache_lines = sum(1 for line in f if line.strip())
    shrink_guard(c, "gdrive", cache_lines)
    c.execute("DELETE FROM gdrive")
    c.commit()
    batch = []
    with open(GDRIVE_CACHE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                o = json.loads(line)
            except Exception:
                bad += 1
                continue
            name = str(o.get("name", ""))[:500]
            folder = str(o.get("folder", o.get("path", "")))[:500]
            body = str(o.get("body", ""))[:MAXTEXT]
            path = str(o.get("path_or_url", o.get("webViewLink", o.get("id", ""))))[:1000]
            mtime = _gdrive_mtime(o.get("mtime") or o.get("modifiedTime"))
            try:
                size = int(o.get("size") or 0)
            except Exception:
                size = 0
            mime_type = str(o.get("mime_type", o.get("mimeType", "")))[:200]
            batch.append((name, folder, body, path, mtime, size, mime_type))
            if len(batch) >= 500:
                c.executemany("INSERT INTO gdrive VALUES(?,?,?,?,?,?,?)", batch)
                c.commit()
                n += len(batch)
                batch = []
    if batch:
        c.executemany("INSERT INTO gdrive VALUES(?,?,?,?,?,?,?)", batch)
        n += len(batch)
    c.commit()
    c.execute("INSERT OR REPLACE INTO meta VALUES('gdrive_indexed_at',?)", (str(int(time.time())),))
    c.execute("INSERT OR REPLACE INTO meta VALUES('gdrive_count',?)", (str(n),))
    c.commit()
    print("GDRIVE DONE: %d files ingested from cache (%d bad lines skipped) in %ds"
          % (n, bad, time.time() - t0), flush=True)


# ---------------- QUERY ----------------
def q(args):
    import argparse
    p = argparse.ArgumentParser(prog="usearch query")
    p.add_argument("terms", nargs="+")
    p.add_argument("--mail", action="store_true")
    p.add_argument("--files", action="store_true")
    p.add_argument("--msgs", action="store_true")
    p.add_argument("--texts", action="store_true", dest="msgs")
    p.add_argument("--notes", action="store_true")
    p.add_argument("--reminders", action="store_true")
    p.add_argument("--gdrive", action="store_true")
    p.add_argument("--drive", action="store_true", dest="gdrive")
    p.add_argument("--photos", action="store_true")
    p.add_argument("--calendar", action="store_true")
    p.add_argument("--cal", action="store_true", dest="calendar")
    p.add_argument("--calls", action="store_true")
    p.add_argument("--contacts", action="store_true")
    p.add_argument("--pics", action="store_true", dest="photos")
    p.add_argument("--since")
    p.add_argument("--until")
    p.add_argument("--from", dest="frm")
    p.add_argument("--path")
    p.add_argument("-n", type=int, default=25)
    p.add_argument("--json", action="store_true")
    a = p.parse_args(args)
    term = " ".join(a.terms)
    c = db_connect()
    res = []
    any_flag = a.mail or a.files or a.msgs or a.notes or a.reminders or a.gdrive or a.photos or a.calendar or a.calls or a.contacts
    want_calendar = a.calendar or not any_flag
    want_calls = a.calls or not any_flag
    want_contacts = a.contacts or not any_flag
    want_mail = a.mail or not any_flag
    want_files = a.files or not any_flag
    want_msgs = a.msgs or not any_flag
    want_notes = a.notes or not any_flag
    want_reminders = a.reminders or not any_flag
    want_gdrive = a.gdrive or not any_flag
    want_photos = a.photos or not any_flag

    def epoch(s):
        return int(time.mktime(time.strptime(s, "%Y-%m-%d"))) if s else None

    if want_mail:
        sql = ("SELECT 'mail',subject,sender,path,ts,mailbox,"
               "snippet(mail,3,'>>','<<',' ... ',18),bm25(mail) FROM mail WHERE mail MATCH ?")
        prm = [term]
        if a.since:
            sql += " AND ts>=?"; prm.append(epoch(a.since))
        if a.until:
            sql += " AND ts<=?"; prm.append(epoch(a.until))
        if a.frm:
            sql += " AND sender LIKE ?"; prm.append("%" + a.frm + "%")
        sql += " ORDER BY bm25(mail) LIMIT ?"
        prm.append(a.n)
        try:
            res += list(c.execute(sql, prm))
        except sqlite3.OperationalError as e:
            print("mail:", e)
    if want_files:
        sql = ("SELECT 'file',name,folder,path,mtime,ext,"
               "snippet(files,2,'>>','<<',' ... ',18),bm25(files) FROM files WHERE files MATCH ?")
        prm = [term]
        if a.path:
            sql += " AND path LIKE ?"; prm.append("%" + a.path + "%")
        if a.since:
            sql += " AND mtime>=?"; prm.append(epoch(a.since))
        sql += " ORDER BY bm25(files) LIMIT ?"
        prm.append(a.n)
        try:
            res += list(c.execute(sql, prm))
        except sqlite3.OperationalError as e:
            print("files:", e)
    if want_msgs:
        sql = ("SELECT 'text',person,chatname,handle,ts,service,"
               "snippet(msgs,0,'>>','<<',' ... ',18),bm25(msgs) FROM msgs WHERE msgs MATCH ?")
        prm = [term]
        if a.since:
            sql += " AND ts>=?"; prm.append(epoch(a.since))
        if a.until:
            sql += " AND ts<=?"; prm.append(epoch(a.until))
        if a.frm:
            sql += " AND person LIKE ?"; prm.append("%" + a.frm + "%")
        sql += " ORDER BY bm25(msgs) LIMIT ?"
        prm.append(a.n)
        try:
            res += list(c.execute(sql, prm))
        except sqlite3.OperationalError as e:
            print("msgs:", e)
    if want_notes:
        sql = ("SELECT 'note',title,folder,path_or_id,mtime,folder,"
               "snippet(notes,1,'>>','<<',' ... ',18),bm25(notes) FROM notes WHERE notes MATCH ?")
        prm = [term]
        if a.since:
            sql += " AND mtime>=?"; prm.append(epoch(a.since))
        if a.until:
            sql += " AND mtime<=?"; prm.append(epoch(a.until))
        sql += " ORDER BY bm25(notes) LIMIT ?"
        prm.append(a.n)
        try:
            res += list(c.execute(sql, prm))
        except sqlite3.OperationalError as e:
            print("notes:", e)
    if want_reminders:
        sql = ("SELECT 'remind',title,list_name,path_or_id,mtime,list_name,"
               "snippet(reminders,1,'>>','<<',' ... ',18),bm25(reminders) FROM reminders WHERE reminders MATCH ?")
        prm = [term]
        if a.since:
            sql += " AND mtime>=?"; prm.append(epoch(a.since))
        if a.until:
            sql += " AND mtime<=?"; prm.append(epoch(a.until))
        sql += " ORDER BY bm25(reminders) LIMIT ?"
        prm.append(a.n)
        try:
            res += list(c.execute(sql, prm))
        except sqlite3.OperationalError as e:
            print("reminders:", e)
    if want_calendar:
        # Apple Calendar (calindex.py, 2026-12-07). ts = event start; --since/--until filter on it.
        sql = ("SELECT 'cal',title,when_text || '  [' || calendar_name || ']',location,start,calendar_name,"
               "snippet(calendar,-1,'>>','<<',' ... ',18),bm25(calendar) FROM calendar WHERE calendar MATCH ?")
        prm = [term]
        if a.since:
            sql += " AND start>=?"; prm.append(epoch(a.since))
        if a.until:
            sql += " AND start<=?"; prm.append(epoch(a.until))
        sql += " ORDER BY bm25(calendar) LIMIT ?"
        prm.append(a.n)
        try:
            res += list(c.execute(sql, prm))
        except sqlite3.OperationalError as e:
            print("calendar:", e)
    if want_calls:
        # phone call log (peopleindex.py, 2026-12-07). ts = call time.
        sql = ("SELECT 'call',person || ' ' || number,direction || '  ' || when_text,kind,ts,direction,"
               "snippet(calls,-1,'>>','<<',' ... ',18),bm25(calls) FROM calls WHERE calls MATCH ?")
        prm = [term]
        if a.since:
            sql += " AND ts>=?"; prm.append(epoch(a.since))
        if a.until:
            sql += " AND ts<=?"; prm.append(epoch(a.until))
        sql += " ORDER BY bm25(calls) LIMIT ?"
        prm.append(a.n)
        try:
            res += list(c.execute(sql, prm))
        except sqlite3.OperationalError as e:
            print("calls:", e)
    if want_contacts:
        sql = ("SELECT 'contact',name,org || '  ' || phones,emails,0,org,"
               "snippet(contacts,-1,'>>','<<',' ... ',18),bm25(contacts) FROM contacts WHERE contacts MATCH ?"
               " ORDER BY bm25(contacts) LIMIT ?")
        try:
            res += list(c.execute(sql, [term, a.n]))
        except sqlite3.OperationalError as e:
            print("contacts:", e)
    if want_gdrive:
        sql = ("SELECT 'gdrive',name,folder,path_or_url,mtime,folder,"
               "snippet(gdrive,2,'>>','<<',' ... ',18),bm25(gdrive) FROM gdrive WHERE gdrive MATCH ?")
        prm = [term]
        if a.path:
            sql += " AND path_or_url LIKE ?"; prm.append("%" + a.path + "%")
        if a.since:
            sql += " AND mtime>=?"; prm.append(epoch(a.since))
        sql += " ORDER BY bm25(gdrive) LIMIT ?"
        prm.append(a.n)
        try:
            res += list(c.execute(sql, prm))
        except sqlite3.OperationalError as e:
            print("gdrive:", e)

    if want_photos:
        sql = ("SELECT 'photo',name,album,uuid,date,kind,"
               "snippet(photos,1,'>>','<<',' ... ',18),bm25(photos) FROM photos WHERE photos MATCH ?")
        prm = [term]
        if a.since:
            sql += " AND date>=?"; prm.append(epoch(a.since))
        if a.until:
            sql += " AND date<=?"; prm.append(epoch(a.until))
        sql += " ORDER BY bm25(photos) LIMIT ?"
        prm.append(a.n)
        try:
            res += list(c.execute(sql, prm))
        except sqlite3.OperationalError as e:
            print("photos:", e)
    res.sort(key=lambda r: r[7])
    if a.json:
        print(json.dumps([dict(kind=r[0], title=r[1], who=str(r[2]), path=r[3],
                               ts=r[4], ctx=r[5], snippet=r[6]) for r in res[:a.n]], indent=1))
        return
    if not res:
        print("no matches")
        return
    for r in res[:a.n]:
        d = time.strftime("%Y-%m-%d", time.localtime(r[4])) if r[4] else "----------"
        print("\n[%-4s] %s  %s" % (r[0], d, str(r[1])[:90]))
        print("       %s" % str(r[2])[:100])
        print("       %s" % r[6])
        print("       %s" % r[3])
    print("\n%d result(s)" % len(res))


def stats():
    c = db_connect()
    for k, v in c.execute("SELECT k,v FROM meta"):
        print("%-20s %s" % (k, v))
    print("mail rows     :", c.execute("SELECT count(*) FROM mail").fetchone()[0])
    print("file rows     :", c.execute("SELECT count(*) FROM files").fetchone()[0])
    print("msg rows      :", c.execute("SELECT count(*) FROM msgs").fetchone()[0])
    print("notes rows    :", c.execute("SELECT count(*) FROM notes").fetchone()[0])
    print("reminders rows:", c.execute("SELECT count(*) FROM reminders").fetchone()[0])
    print("gdrive rows   :", c.execute("SELECT count(*) FROM gdrive").fetchone()[0])
    print("photos rows   :", c.execute("SELECT count(*) FROM photos").fetchone()[0])
    try:
        print("calendar rows :", c.execute("SELECT count(*) FROM calendar").fetchone()[0])
    except sqlite3.OperationalError:
        print("calendar rows : (not built yet)")
    for _t in ("calls", "contacts"):
        try:
            print("%-14s:" % (_t + " rows"), c.execute("SELECT count(*) FROM %s" % _t).fetchone()[0])
        except sqlite3.OperationalError:
            print("%-14s: (not built yet)" % (_t + " rows"))
    print("need OCR      :", c.execute("SELECT count(*) FROM files WHERE needs_ocr=1").fetchone()[0])
    print("db size       : %.0f MB" % (os.path.getsize(DB) / 1e6))


def ocrlist():
    c = db_connect()
    for (p,) in c.execute("SELECT path FROM files WHERE needs_ocr=1 ORDER BY path"):
        print(p)


def _acquire_index_lock(cmd):
    """One index run at a time, machine-wide (added 2026-08-21 after 5 stacked
    runs drove load avg to 171+). Non-blocking: a second invocation exits 0
    immediately — the running index will pick up the same data anyway."""
    import fcntl
    lockpath = os.path.join(PROJ, ".usearch_index.lock")
    fh = open(lockpath, "w")
    try:
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("index already running (lock held) — skipping %s run" % cmd, flush=True)
        sys.exit(0)
    fh.write("pid=%d cmd=%s started=%s\n" % (os.getpid(), cmd, time.ctime()))
    fh.flush()
    return fh  # keep reference so the lock lives for the process lifetime


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "stats"
    if cmd in ("mail", "files", "gdrive"):
        _lock = _acquire_index_lock(cmd)
        try:
            os.nice(10)  # never compete with interactive apps
        except OSError:
            pass
    if cmd in ("mail", "files", "gdrive"):
        # 2026-09-18: a tripped shrink_guard is a clean, loud, NON-destructive abort —
        # exit 3 so refresh.sh marks the step FAILED and usearch-verify ledgers it,
        # instead of a bare traceback that reads like a crash.
        try:
            {"mail": index_mail, "files": index_files, "gdrive": index_gdrive}[cmd]()
        except ShrinkGuard as e:
            print("SHRINK GUARD TRIPPED — %s" % e, flush=True)
            sys.exit(3)
    elif cmd == "query":
        q(sys.argv[2:])
    elif cmd == "ocrlist":
        ocrlist()
    else:
        stats()
