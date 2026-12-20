#!/usr/bin/env python3
"""In-stock answers (Joshua 12/19 11:25): "do you have a PS5?" -> yes/no-handoff, price, which store.
Source: newest <date>_ALL_instock.csv (nightly Bravo in-stock pull, all 5 stores). Read-only.
Rules:
  * only sellable stock: status INVENTORY and location not MISSING/BROKEN/SCRAP/EBAY/blank
  * firearms and ammunition -> handoff to store (FFL rules), never priced by text
  * never answer "we don't have it" -> handoff (stock moves all day; the file is last night's)
  * reply names the item and store, price, and "as of" date; holds are arranged by store staff
"""
import csv, glob, os, re, sys, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "..", "..", "Bravo Data Extraction", "output")
BAD_LOC = {"MISSING", "BROKEN", "SCRAP", "EBAY", ""}
GUN_WORDS = ("PISTOL", "RIFLE", "SHOTGUN", "REVOLVER", "FIREARM", "AMMUNITION", "AMMO", "RECEIVER", "LONG GUN", "HANDGUN")
# intent -> (category must contain, words that must appear in category/description/model)
# intent -> (category must contain, description/model must contain one of, minimum believable price)
INTENTS = [
    (r"\b(ps5|playstation ?5)\b(?!.*\bgames?\b)", "PLAYSTATION 5", ("SYSTEM", "CONSOLE", "CFI-"), 150),
    (r"\b(ps4|playstation ?4)\b(?!.*\bgames?\b)", "PLAYSTATION 4", ("SYSTEM", "CONSOLE", "CUH-"), 60),
    (r"\bxbox series ?x\b(?!.*\bgames?\b)", "SERIES X", ("SYSTEM", "CONSOLE", "1882", "SERIES X -"), 150),
    (r"\b(nintendo )?switch\b(?!.*\bgames?\b)", "SWITCH", ("SYSTEM", "CONSOLE", "HANDHELD", "HAC-", "HEG-", "OLED"), 60),
    (r"\bxbox(es)?\b(?!.*\b(games?|series ?x)\b)", "XBOX", ("SYSTEM", "CONSOLE", "1882", "SERIES S", "SERIES X", "ONE X", "ONE S", "XBOX ONE -"), 80),
]
SYN = {"PS5": "PLAYSTATION 5", "PS4": "PLAYSTATION 4", "TV": "TELEVISION"}

def newest_file(out_dir=OUT_DIR):
    fs = sorted(glob.glob(os.path.join(out_dir, "20??-??-??_ALL_instock.csv")))
    return fs[-1] if fs else None

def load(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [r for r in csv.DictReader(f)
                if (r.get("Status") or "").upper() == "INVENTORY" and (r.get("Location") or "").upper().replace("SLM:", "") not in BAD_LOC]

def _hay(r):
    return " ".join((r.get(k) or "") for k in ("Category", "Description", "Manufacturer", "Model")).upper()

def search(query, path=None, limit=3):
    path = path or newest_file()
    as_of = os.path.basename(path)[:10]
    q = (query or "").lower().strip()
    if any(w.lower() in q for w in GUN_WORDS) or re.search(r"\bguns?\b|\b\d{1,3}\s?mm\b|\b(22|38|357|380|40|44|45|223|308|12|20) ?(cal|caliber|ga|gauge|lr|acp|spl|mag)\b|\b(ar-?15|ak-?47|glock|ruger|sig|smith|taurus|remington|mossberg|winchester|hi-?point)\b", q):
        return {"action": "handoff", "reason": "firearms/ammo: store staff answer"}
    rows = load(path)
    hits = None
    for pat, cat, must, floor in INTENTS:
        if re.search(pat, q):
            extra = [w.upper() for w in re.findall(r"[a-z0-9]+", re.sub(pat, " ", q)) if w not in {
                "do", "you", "have", "any", "a", "an", "the", "in", "stock", "console", "system", "consoles", "systems", "is", "there",
                "still", "available", "for", "sale", "got", "nintendo", "sony", "microsoft", "s", "es", "xbox", "xboxes"}]
            if extra:   # "ps5 pro", "switch oled": the qualifier must be on the item, or hand to staff
                rows = [r for r in rows if all(e in _hay(r) for e in extra)]
            hits = [r for r in rows if cat in r["Category"].upper() and "GAME" not in r["Category"].upper()
                    and any(m in ((r.get("Description") or "") + " " + (r.get("Model") or "")).upper() for m in must)
                    and float(r["Price"] or 0) >= floor]
            break
    if hits is None:
        toks = [SYN.get(t.upper(), t.upper()) for t in re.findall(r"[a-z0-9]+", q) if len(t) > 1
                and t not in {"do", "you", "have", "any", "a", "an", "the", "for", "sale", "got", "in", "stock", "is", "there", "your", "store", "still", "available", "any", "anymore", "sell", "please"}]
        if not toks:
            return {"action": "handoff", "reason": "could not tell what item they want"}
        toks = [t[:-2] if re.search(r"(X|SH|CH)ES$", t) else (t[:-1] if len(t) > 4 and t.endswith("S") and not t.endswith("SS") else t) for t in toks]  # drills, xboxes
        toks = ["XBOX" if t == "XBOXE" else t for t in toks]
        pats = [re.compile(r"(?<![A-Z0-9])" + re.escape(t)) for t in toks]   # word start: WII must not match WWII
        hits = [r for r in rows if all(p.search(_hay(r)) for p in pats)]
        if "GAME" not in toks and "GAMES" not in toks:   # "do you have a wii" means the console, not every Wii game
            nogame = [r for r in hits if "GAME" not in r["Category"].upper()]
            hits = nogame or hits
    hits = [r for r in hits if not any(g in r["Category"].upper() for g in GUN_WORDS)]
    if len(hits) > 150:
        return {"action": "handoff", "reason": "too broad (%d items) - staff" % len(hits)}
    if not hits:
        return {"action": "handoff", "reason": "nothing matched (never tell a customer we don't have it)"}
    hits.sort(key=lambda r: -float(r["Price"] or 0))   # main items before add-ons (bits, chargers)
    by_store = {}
    for r in hits: by_store.setdefault(r["Store"], []).append(r)
    when = dt.date.fromisoformat(as_of).strftime("%b %-d")
    lines = [f"Yes! Here's what we had as of {when}:"]
    for store, rs in sorted(by_store.items()):
        for r in rs[:limit]:
            lines.append(f"- {store}: {r['Description'].title().strip()} - ${float(r['Price']):,.2f}")
        if len(rs) > limit: lines.append(f"  ({len(rs) - limit} more at {store})")
    lines.append("Stock changes daily, so call the store to confirm or ask them to hold it.")
    return {"action": "answer", "text": "\n".join(lines), "as_of": as_of, "matches": len(hits)}

if __name__ == "__main__":
    import json; print(json.dumps(search(" ".join(sys.argv[1:])), indent=1))
