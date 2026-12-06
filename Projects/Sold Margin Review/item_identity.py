"""
Item identity for the sold review (added 2026-11-30).

Walker Tapley asked (11/28 #sold-review): put the item number AND the model number on every
questionable-sale line so staff can look the item up. The sold export ("Claude Sold Inv Details")
carries the item Number but no Manufacturer/Model/Serial and a description cut at 32 characters.
Bravo's in-stock detail pull DOES carry Manufacturer, Model and Serial Number, and it is taken
every morning per store, so an item sold on day D is in the in-stock snapshot dated D-1 (or older).

Lookup order (first hit wins, read-only everywhere):
  1. <date>_<STORE>_instock-detail.tsv, newest first, from D back LOOKBACK_DAYS days
  2. Bravo Warehouse item_master table (same Bravo layout, includes sold items)
Missing data is normal (same-day buy-and-sell, items keyed without a model) and is returned as
blanks, never guessed.
"""
import datetime
import os
import sqlite3

PROJECTS = os.environ.get("VP_PROJECTS", "/Users/joshuadavis/Documents/Claude/Projects")
BRAVO_OUTPUT = os.path.join(PROJECTS, "Bravo Data Extraction", "output")
WAREHOUSE_DB = os.path.join(PROJECTS, "Bravo Warehouse", "bravo_warehouse.sqlite")
LOOKBACK_DAYS = 45

_BLANK = {"manufacturer": "", "model": "", "serial": "", "id_source": ""}


def _clean(v):
    v = (v or "").strip()
    return "" if v.upper() in ("N/A", "NA", "NONE", "-", "0") else v


def _scan_tsv(path, wanted):
    """Return {item_no: identity} for item numbers in `wanted` found in one in-stock TSV."""
    out = {}
    try:
        with open(path, encoding="utf-8-sig", errors="replace") as fh:
            hdr = fh.readline().rstrip("\r\n").split("\t")
            ix = {h.strip().lower(): i for i, h in enumerate(hdr)}
            i_no, i_mf = ix.get("number"), ix.get("manufacturer")
            i_md, i_sn = ix.get("model"), ix.get("serial number")
            if i_no is None:
                return out
            for line in fh:
                parts = line.rstrip("\r\n").split("\t")
                if len(parts) <= i_no:
                    continue
                no = parts[i_no].strip()
                if no in wanted and no not in out:
                    g = lambda i: _clean(parts[i]) if (i is not None and i < len(parts)) else ""
                    out[no] = {"manufacturer": g(i_mf), "model": g(i_md), "serial": g(i_sn),
                               "id_source": os.path.basename(path)}
    except Exception:
        pass
    return out


def _from_warehouse(pairs):
    out = {}
    if not pairs or not os.path.exists(WAREHOUSE_DB):
        return out
    try:
        con = sqlite3.connect(f"file:{WAREHOUSE_DB}?mode=ro", uri=True, timeout=5)
        for store, no in pairs:
            row = con.execute(
                "SELECT manufacturer, model, serial_no FROM item_master WHERE item_no=? "
                "ORDER BY (store=?) DESC, status_date DESC LIMIT 1", (no, store)).fetchone()
            if row:
                out[(store, no)] = {"manufacturer": _clean(row[0]), "model": _clean(row[1]),
                                    "serial": _clean(row[2]), "id_source": "warehouse item_master"}
        con.close()
    except Exception:
        pass
    return out


def lookup(items, sale_date):
    """items: iterable of (store, item_no). sale_date: datetime.date.
    Returns {(store, item_no): {manufacturer, model, serial, id_source}} for every input pair."""
    need = {}
    for store, no in items:
        if store and no:
            need.setdefault(store, set()).add(no)
    found = {}
    for store, nos in need.items():
        left = set(nos)
        for back in range(0, LOOKBACK_DAYS + 1):
            if not left:
                break
            d = (sale_date - datetime.timedelta(days=back)).isoformat()
            p = os.path.join(BRAVO_OUTPUT, f"{d}_{store}_instock-detail.tsv")
            if not os.path.exists(p):
                continue
            hits = _scan_tsv(p, left)
            for no, ident in hits.items():
                found[(store, no)] = ident
            left -= set(hits)
    missing = [(s, n) for s, nos in need.items() for n in nos if (s, n) not in found]
    found.update(_from_warehouse(missing))
    return {(s, n): found.get((s, n), dict(_BLANK)) for s, nos in need.items() for n in nos}


if __name__ == "__main__":
    import sys
    d = datetime.date.fromisoformat(sys.argv[1])
    pairs = [tuple(a.split(":", 1)) for a in sys.argv[2:]]
    for k, v in lookup(pairs, d).items():
        print(k, v)
