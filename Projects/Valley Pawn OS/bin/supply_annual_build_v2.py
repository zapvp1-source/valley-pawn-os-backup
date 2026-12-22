#!/usr/bin/env python3
"""Yearly per-store supply order, v2 (2026-12-17): quantities driven by each store's transaction volume.
Company-wide usage rates come from a year of real purchases (Amazon Items report 12/1/25-12/17/26 + petty cash);
each store gets its share by the driver that consumes the item. Never orders anything."""
import csv, json, math, os, re
OS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(OS_DIR, "purchasing"); OUT = os.path.join(P, "annual_2027")
V = json.load(open(os.path.join(OUT, "store_volume.json")))
STORES = ["Culpeper", "Waynesboro", "Harrisonburg", "Lexington", "Roanoke"]
STAFF = {"Culpeper": 3, "Waynesboro": 3, "Harrisonburg": 3, "Lexington": 1, "Roanoke": 3}   # hr/ROSTER.json 12/17
def up(x): return int(math.ceil(x - 1e-9))
def rnd(x, mn=1): return max(mn, int(math.floor(x + 0.5)))
# (asin, item, price, quantity function of the store's volume v, basis text)
RULES = [
 ("B01D3BFU8Y", "Boxes 8x6x4, 25-pack", 14.42, lambda v, s: rnd(v["ebay"] * 0.68 * 0.65 * 0.6 / 25), "eBay packages: {ebay}"),
 ("B01D46A0R4", "Boxes 12x12x12, 25-pack", 36.20, lambda v, s: rnd(v["ebay"] * 0.68 * 0.65 * 0.4 / 25), "eBay packages: {ebay}"),
 ("B0F6TY4N62", "Bubble mailers 8.5x12, 100-pack", 30.00, lambda v, s: rnd(v["ebay"] * 0.68 * 0.35 / 100), "eBay packages: {ebay}"),
 ("B07QDYN9VR", "Packing tape, 36 rolls", 47.37, lambda v, s: rnd(v["ebay"] * 0.107 / 36), "eBay packages: {ebay}"),
 ("B07S1JPBL3", "Bubble wrap roll", 16.57, lambda v, s: rnd(v["ebay"] / 52), "eBay packages: {ebay}"),
 ("B0CB8VDHRR", "Packing paper, 1,500 sheets", 37.83, lambda v, s: rnd(v["ebay"] / 115), "eBay packages: {ebay}"),
 ("B000LGLBMO", "Coin envelopes #5.5, 500", 24.68, lambda v, s: rnd(v["jewelry_in"] / 1240), "jewelry pieces taken in: {jewelry_in}"),
 ("B0C65VH1P7", "Jewelry baggies, 500", 7.36, lambda v, s: rnd(v["jewelry_in"] / 2800), "jewelry pieces taken in: {jewelry_in}"),
 ("B001E6C3AE", "Avery 12201 tags, 1,000", 23.36, lambda v, s: rnd(v["jewelry_sold"] / 500), "jewelry pieces sold: {jewelry_sold}"),
 ("(pick at order)", "Ring boxes, bulk 200", 37.00, lambda v, s: rnd(v["rings_sold"] / 190), "rings sold: {rings_sold}"),
 ("B09P2WVQ65", "Receipt paper, 10 rolls", 29.04, lambda v, s: rnd(v["transactions"] / 400 / 10), "transactions: {transactions}"),
 ("B09BWFX1L6", "Paper towels, 12 rolls", 20.59, lambda v, s: max(2, up(STAFF[s] * 1.4)), "staff"),
 ("B0FN4NH4K8", "Toilet paper, 18 mega rolls", 12.15, lambda v, s: max(2, STAFF[s]), "staff"),
 ("B0DZ35C3PH", "Trash bags 13 gal", 24.52, lambda v, s: 1, "staff"),
 ("B01M0RJ1UG", "Glass cleaner, 6 cans", 26.68, lambda v, s: 1, "staff"),
 ("B0FPDJ7CV9", "All-purpose cleaner", 13.63, lambda v, s: 1, "staff"),
 ("B0GVY1CH67", "Rubber bands, 800", 8.99, lambda v, s: 1, "one per store"),
 ("(pick at order)", "Watch batteries SR626SW/377, 10-pack", 6.00, lambda v, s: 1, "one per store"),
]
# lines that follow a store's own purchase record (no volume driver fits): (asin, item, price, qty, basis)
OWN = {
 "Culpeper": [("B0CJY1F9VL", "Stretch wrap 5in x 1,000ft", 29.18, 2, "bought 1 in 6 mo + 1 petty-cash trip"),
              ("B0DZ35C3PH", "Trash bags 13 gal", 24.52, 1, "petty-cash trip")],
 "Waynesboro": [("B098ZB4C6B", "Thermal labels 2.25x0.75, 12 rolls", 41.68, 1, "its label size; 20,400 labels vs {items_in} items in"),
                ("B0C3SHP63V", "Nitrile gloves", 17.89, 4, "bought 2 in 6 mo"), ("B00MNV8E0C", "AA batteries, 48", 13.68, 2, "bought 1 in 6 mo"),
                ("B0CK2FQ777", "HP 78A toner (compatible)", 37.00, 2, "bought 1 in 6 mo")],
 "Harrisonburg": [("B00V5H9AGW", "Thermal labels 2.25x0.75 (Rollo)", 42.37, 1, "its label size; covers {items_in} items in"),
                  ("B00AQKT3GQ", "Zebra jewelry barbell labels, 3,510", 27.92, 1, "jewelry pieces taken in: {jewelry_in}"),
                  ("B0FFGD9LC6", "Stretch wrap 18in, 4 rolls", 61.92, 1, "bought 1 in 6 mo (4 rolls lasts the year)"),
                  ("B09BWFX1L6", "Paper towels, 12 rolls", 20.59, 3, "5 petty-cash trips + shop towels"),
                  ("B01M0RJ1UG", "Glass cleaner, 6 cans", 26.68, 1, "4 cleaning petty-cash trips"),
                  ("B0FPDJ7CV9", "All-purpose cleaner", 13.63, 1, "4 cleaning petty-cash trips"),
                  ("B0DZ35C3PH", "Trash bags 13 gal", 24.52, 1, "petty-cash trip"),
                  ("(pick at order)", "HP 950XL/951XL ink set (OfficeJet Pro 8630)", 205.00, 2, "3 ink trips, $410 this year"),
                  ("(pick at order)", "Glade PlugIns refills, 5-count", 12.00, 4, "2 air-freshener trips")],
 "Lexington": [("B07QY535PL", "Thermal labels 2x1, 10 rolls", 36.47, 1, "its label size; 13,000 labels vs {items_in} items in"),
               ("B0C3SHP63V", "Nitrile gloves", 17.89, 2, "bought 1 in 6 mo"), ("B01I31F0PW", "AA batteries, 48", 15.78, 2, "bought 1 in 6 mo")],
 "Roanoke": [("B0CP9K8N22", "HP 58A toner (compatible)", 48.41, 2, "bought 1 in 6 mo"),
             ("B01M0RJ1UG", "Glass cleaner, 6 cans", 26.68, 1, "bought 1 six-pack in 6 mo"),
             ("B0G62P327D", "Stretch wrap 5in, 4-pack", 24.99, 1, "open store request")],
}
BLOCKED = {"B07QJ76F1S", "B0F14SJ55W", "B0BQ6W6LXX"}
SKIP = re.compile(r"christmas|xmas|ornament|garland|snow|stocking|window cling|nutcracker|\bbow", re.I)
ONEOFF = re.compile(r"organizer|shop light|ceiling hook|slatwall|webcam|power strip|flash drive", re.I)   # 12/21 Joshua: supplies only, no one-off purchases
COVERED = re.compile(r"box|bubble|tape|tag|ring box|paper towel|toilet paper|trash|glass cleaner|rubber band|stretch wrap", re.I)
backlog = json.load(open(os.path.join(P, "runs/20261217-1051.json")))["planned"]
tot_all, summ = 0.0, []
for s in STORES:
    v = V[s]; rows = {}
    for asin, item, price, fn, basis in RULES:
        rows[item] = [asin, item, price, fn(v, s), basis.format(**v)]
    for asin, item, price, q, basis in OWN.get(s, []):
        if item in rows: rows[item][3] += q; rows[item][4] += "; " + basis.format(**v)
        else: rows[item] = [asin, item, price, q, basis.format(**v)]
    for it in backlog.get(s, []):
        if it["asin"] in BLOCKED or SKIP.search(it["title"]) or COVERED.search(it["title"]) or ONEOFF.search(it["title"]): continue
        rows[it["title"][:60]] = [it["asin"], it["title"][:60], it["price"], it["qty"], "open store request"]
    tot = 0.0
    with open(os.path.join(OUT, s + ".csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["ASIN", "Item", "Unit price", "Qty", "Line total", "Based on"])
        for r in rows.values():
            lt = round(r[2] * r[3], 2); tot += lt
            w.writerow([r[0], r[1], "%.2f" % r[2], r[3], "%.2f" % lt, r[4]])
    summ.append((s, len(rows), round(tot, 2))); tot_all += tot
with open(os.path.join(OUT, "SUMMARY.md"), "w") as f:
    f.write("# 2027 yearly supply order, v2 volume-based (2026-12-17)\n\n| Store | Lines | Total |\n|---|---|---|\n")
    for s, n, t in summ: f.write("| %s | %d | $%s |\n" % (s, n, format(t, ",.2f")))
    f.write("| **All stores** | | **$%s** |\n" % format(tot_all, ",.2f"))
for x in summ: print(*x)
print("GRAND", round(tot_all, 2))
