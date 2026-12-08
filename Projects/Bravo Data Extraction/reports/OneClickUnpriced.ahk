; reports/OneClickUnpriced.ahk (2026-12-07, one-click close-out packet, ADDITIVE).
; Cell "oneclick-unpriced": every item waiting to be priced, from the NEW saved report "Claude OneClick Unpriced"
; (Status = UNPRICED, layout "Claude Item Master"). Reuses PullInStockCore from InStockAll.ahk unchanged:
; whole-grid copy, count-checked. Read-only in Bravo. Output: <date>_<STORE>_oneclick-unpriced.tsv
PullOneClickUnpriced(store, asOfDate, outputDir) {
    return PullInStockCore(store, asOfDate, outputDir, "Claude OneClick Unpriced", "oneclick-unpriced")
}
