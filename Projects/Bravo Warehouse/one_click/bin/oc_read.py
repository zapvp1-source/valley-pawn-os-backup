import csv, os, re
def read_rows(path):
    """Rows of a pipeline grid file (.tsv may be tab OR comma separated - handler method varies). Returns None when the
    file is missing, empty, or does not hold the row count its .meta says Bravo showed."""
    if not os.path.exists(path) or os.path.getsize(path) < 20: return None
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        head = fh.readline(); fh.seek(0)
        delim = "\t" if head.count("\t") >= head.count(",") else ","
        rows = list(csv.DictReader(fh, delimiter=delim))
    if rows and "Number" not in rows[0]: return None
    meta = path + ".meta"
    if os.path.exists(meta):
        m = re.search(r"expected=(\d+)", open(meta, errors="replace").read())
        if m and int(m.group(1)) != len(rows): return None
    return rows
