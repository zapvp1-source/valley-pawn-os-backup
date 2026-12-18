#!/usr/bin/env python3
"""Build the 2027 yearly per-store supply order (2026-12-17). Never orders anything.
Inputs: Amazon Items report (store-tagged lines 6/22-12/17/2026, doubled to a year), petty-cash trips 12/2025-12/2026,
today's unordered #supply-request backlog (runs/20261217-1051.json). Output: purchasing/annual_2027/<Store>.csv + SUMMARY."""
import csv, json, math, os, re, collections
P = os.path.expanduser("~/Documents/Claude/Projects/Valley Pawn OS/purchasing")
if not os.path.isdir(P):
    P = os.path.join(os.environ["HOME"], "mnt/Claude/Projects/Valley Pawn OS/purchasing")
OUT = os.path.join(P, "annual_2027")
STORES = ["Culpeper", "Waynesboro", "Harrisonburg", "Lexington", "Roanoke"]
WINDOW_FACTOR = 365 / (178)          # 6/22-12/17/2026 = 178 days of store-tagged Amazon history -> one year
# category: (asin, item, unit price, keywords, minimum per store per year)
CAT = {
 "tape":     ("B07QDYN9VR", "Packing tape, 36 rolls", 47.37, ["packing tape", "packaging tape"], 1),
 "bubble":   ("B07S1JPBL3", "Bubble wrap roll", 16.57, ["bubble wrap", "bubble roll", "cushioning", "bubble cushion"], 2),
 "paper":    ("B0CB8VDHRR", "Packing paper, 1,500 sheets", 37.83, ["packing paper", "kraft paper roll"], 1),
 "box_s":    ("B01D3BFU8Y", "Boxes 8x6x4, 25-pack", 14.42, ["8x6x4", "9x6x4", "6x6x6", "8 x 8 x 8", "8\"l x 8\"w", "small shipping boxes", "12x6x3", "8x8x8"], 2),
 "box_m":    ("B01D46A0R4", "Boxes 12x12x12, 25-pack", 36.20, ["12x12x12", "12x9x4", "12x12x4", "16\"x12\"x4", "15\"l x 12\"w"], 1),
 "mailer":   ("B0F6TY4N62", "Bubble mailers 8.5x12, 100-pack", 30.00, ["bubble mailer", "6x10", "6'' x 10", "mailing envel"], 1),
 "mailer_l": ("B0GJRL68RD", "Bubble mailers 12x15, 25-pack", 22.10, ["12x15"], 0),
 "stretch":  ("B0CJY1F9VL", "Stretch wrap 5in x 1,000ft", 29.18, ["stretch wrap", "stretch film", "shrink wrap"], 0),
 "ptowel":   ("B09BWFX1L6", "Paper towels, 12 rolls", 20.59, ["paper towels", "shop towels"], 4),
 "tp":       ("B0FN4NH4K8", "Toilet paper, 18 mega rolls", 12.15, ["toilet paper"], 4),
 "trash":    ("B0DZ35C3PH", "Trash bags 13 gal", 24.52, ["trash bags", "can liners", "garbage bags"], 2),
 "glass":    ("B01M0RJ1UG", "Glass cleaner, 6 cans", 26.68, ["glass cleaner"], 1),
 "cleaner":  ("B0FPDJ7CV9", "All-purpose cleaner", 13.63, ["all purpose cleaner", "antibacterial all purpose"], 1),
 "gloves":   ("B0C3SHP63V", "Nitrile gloves", 17.89, ["nitrile gloves"], 0),
 "receipt":  ("B09P2WVQ65", "Receipt paper, 10 rolls", 29.04, ["thermal paper", "receipt rolls", "receipt paper"], 1),
 "labels":   ("B098ZB4C6B", "Thermal labels 2.25x0.75, 12 rolls", 41.68, ["direct thermal label", "thermal labels"], 0),
 "coinenv":  ("B000LGLBMO", "Coin envelopes #5.5", 24.68, ["coin envelopes"], 1),
 "baggies":  ("B0C65VH1P7", "Jewelry baggies, 500", 7.36, ["small plastic bags", "mini baggies", "zip bags"], 1),
 "tags":     ("B001E6C3AE", "Avery 12201 tags, 1,000", 23.36, ["marking tags", "merchandise tags", "price tags"], 2),
 "rubber":   ("B0GVY1CH67", "Rubber bands, 800", 8.99, ["rubber band"], 1),
 "ringbox":  ("B09ZQG68WL", "Ring boxes, 36", 37.99, ["ring boxes"], 1),
 "aa":       ("B00MNV8E0C", "AA batteries, 48", 13.68, ["aa batteries", "aa alkaline"], 0),
 "toner58":  ("B0CP9K8N22", "HP 58A toner (compatible)", 48.41, ["58a toner"], 0),
 "toner78":  ("B0CK2FQ777", "HP 78A toner (compatible)", 37.00, ["78a toner"], 0),
}
# petty-cash category -> (catalog category, $ share)
PETTY = {"shipping": [("bubble", .35), ("paper", .35), ("tape", .30)], "shipping_boxes": [("box_s", 1)],
         "paper_towels": [("ptowel", 1)], "toilet_paper": [("tp", .7), ("rubber", .3)], "trash_bags": [("trash", 1)],
         "cleaning": [("cleaner", .5), ("glass", .5)], "ring_boxes": [("ringbox", 1)]}
# items not bought on Amazon before: listing picked at order time, budget from what the store actually spent
NEW = {"Harrisonburg": [("HP 950XL/951XL ink combo (OfficeJet Pro 8630)", "ink", 2, 205.00),
                        ("Glade PlugIns refills, 5-count", "air_freshener", 4, 12.00)],
       "*": [("Watch batteries SR626SW/377, 10-pack", "watch_batteries", 1, 6.00)]}
BLOCKED = {"B07QJ76F1S", "B0F14SJ55W", "B0BQ6W6LXX"}
NOT_SUPPLY = re.compile(r"christmas|xmas|ornament|garland|snow|stocking|window cling|nutcracker|bow", re.I)

def cat_of(title):
    t = title.lower()
    for k, v in CAT.items():
        if any(w in t for w in v[3]):
            return k
    return None

amz = collections.defaultdict(collections.Counter)   # $ spent per category
amz_n = collections.defaultdict(collections.Counter)
for x in csv.DictReader(open(os.path.join(P, "items_reports/items_20251201_20261217.csv"), encoding="utf-8-sig")):
    if x["Location"] in STORES and x["Order Status"] != "Cancelled":
        c = cat_of(x["Title"])
        if c:
            amz[x["Location"]][c] += float(x["Item Net Total"] or 0)
            amz_n[x["Location"]][c] += int(x["Item Quantity"] or 0)
petty = collections.defaultdict(collections.Counter)
for x in csv.DictReader(open(os.path.join(OUT, "petty_cash_2026.csv"))):
    for c, share in PETTY.get(x["category"], []):
        petty[x["store"]][c] += float(x["amount"]) * share
backlog = json.load(open(os.path.join(P, "runs/20261217-1051.json")))["planned"]

summary, grand = [], 0.0
for s in STORES:
    rows = []
    for c, (asin, item, price, _, mn) in CAT.items():
        dollars = amz[s][c] * WINDOW_FACTOR + petty[s][c]          # a year of spend on this need
        q = max(mn, int(math.floor(dollars / (price * 1.07) + 0.5)))   # packs of the standard item (net incl. ~7% tax), rounded
        if q:
            src = []
            if amz[s][c]: src.append("Amazon $%.0f in 6 mo" % amz[s][c])
            if petty[s][c]: src.append("petty cash $%.0f" % petty[s][c])
            if not src: src.append("standard minimum")
            rows.append([asin, item, price, q, "; ".join(src)])
    have = {r[0] for r in rows}
    for it in backlog.get(s, []):
        if it["asin"] in BLOCKED or it["asin"] in have or NOT_SUPPLY.search(it["title"]):
            continue
        c = cat_of(it["title"])
        if c and CAT[c][0] in have:      # same need is already covered by the standard item
            continue
        rows.append([it["asin"], it["title"][:70], it["price"], it["qty"], "open store request (%s)" % it.get("requester", "")])
    for k in (s, "*"):
        for item, _, q, price in NEW.get(k, []):
            rows.append(["(pick at order)", item, price, q, "petty-cash trips; new to Amazon"])
    os.makedirs(OUT, exist_ok=True)
    tot = 0.0
    with open(os.path.join(OUT, s + ".csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["ASIN", "Item", "Unit price", "Qty", "Line total", "Why"])
        for r in rows:
            lt = round(r[2] * r[3], 2); tot += lt
            w.writerow([r[0], r[1], "%.2f" % r[2], r[3], "%.2f" % lt, r[4]])
    summary.append((s, len(rows), round(tot, 2))); grand += tot
with open(os.path.join(OUT, "SUMMARY.md"), "w") as f:
    f.write("# 2027 yearly supply order (built 2026-12-17)\n\n| Store | Lines | Total |\n|---|---|---|\n")
    for s, n, t in summary:
        f.write("| %s | %d | $%s |\n" % (s, n, format(t, ",.2f")))
    f.write("| **All stores** | | **$%s** |\n" % format(grand, ",.2f"))
for s, n, t in summary: print(s, n, t)
print("GRAND", round(grand, 2))
