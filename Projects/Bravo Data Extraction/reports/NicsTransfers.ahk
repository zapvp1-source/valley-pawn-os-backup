; ============================================================================
; reports/NicsTransfers.ahk
;
; Runs the "Claude NICS transfers" saved Ad Hoc transaction report for a single
; store across a configurable date range. Exports the full row detail as CSV.
;
; PURPOSE: quantify FFL firearm transfers per store + the revenue we make on
; them. At Valley Pawn an FFL transfer is rung as a firearm SALE with $0.00
; cost, priced at $0.01, sold for $0.00, with a NICS fee charged in the
; transaction (the NICS fee is the revenue). On EOD it shows under
; "Retail Sales (Tax Exempt-Other)". The saved Ad Hoc report "Claude NICS
; transfers" isolates these transactions so we can count them and sum the fee.
;
; UI path (per Preston, 2026-06-16):
;   Dashboard -> Void/View Transactions -> Custom Reports -> Choose Saved Report
;     -> "Claude NICS transfers" -> override Start/End Date -> Update -> Enter -> grid
;
; Trigger schema (string in "date" field):
;   "YYYY-MM-DD"                       — single day
;   "YYYY-MM-DD..YYYY-MM-DD"           — explicit range
;
; Cloned from LowDollarLoans.ahk (the proven saved-Ad-Hoc-report pattern).
; Shared helpers reused: SelectSavedReport, SetReportDate, ClickByName,
; EnsureStore, DismissPopups, BackToDashboard, ParseCountFromTitle,
; WriteBuysGridToCsv (generic grid walker), Fail, ResetOutputFile.
;
; NOTE (smoke-verify): no other handler navigates the "Void/View Transactions"
; module. The sidebar label, the Custom Reports button label, and the
; date-criteria/Update behavior of the transaction report generator are modeled
; on the loan generator and must be confirmed on the first single-store smoke
; run. If the date dialog differs, adjust steps 4-6 only — everything else is
; identical to the loan custom-report handlers.
; ============================================================================

#Requires AutoHotkey v2.0

global NICS_TRANSFERS_ELEMENTS := Map(
    "sidebar_view_void",       "Void/View Transactions",
    "panel_custom_reports",    "Custom Reports",
    "saved_report_combo",      "Choose Saved Report",
    "saved_report_value",      "Claude NICS Transfers",
    "dialog_ok",               "Ok",
    "panel_cancel",            "Cancel"
)

; Stable layout GUID of the "Claude NICS Transfers" saved report. Bravo exposes
; each saved report in the picker by this internal object GUID (its UIA Name),
; NOT by its display text. The report is Shared Company-Wide, so this GUID is
; identical at all 5 stores. (Confirmed via UIA recon 2026-08-11.)
global NICS_SAVED_REPORT_GUID := "ef8daf61-e864-412c-ad3b-16a101ea8330"

PullNicsTransfers(store, dateOrRange, outputDir) {
    started := A_TickCount
    result := Map(
        "report",      "nics-transfers",
        "store",       store,
        "date",        dateOrRange,
        "status",      "error",
        "output_path", "",
        "row_count",   0,
        "duration_ms", 0,
        "error",       ""
    )

    ; --- Parse date range ---------------------------------------------------
    startDate := ""
    endDate := ""
    if InStr(dateOrRange, "..") {
        parts := StrSplit(dateOrRange, "..")
        if (parts.Length != 2)
            return Fail(result, started, "Malformed date range: " . dateOrRange . " (expected YYYY-MM-DD..YYYY-MM-DD)")
        startDate := Trim(parts[1])
        endDate := Trim(parts[2])
    } else {
        startDate := dateOrRange
        endDate := dateOrRange
    }
    LogMessage("[" . store . "] NicsTransfers startDate=" . startDate . " endDate=" . endDate)

    outputFileName := startDate . "_to_" . endDate . "_" . store . "_nics-transfers.csv"
    outputPath := outputDir . "\" . outputFileName
    LogMessage("  output -> " . outputPath)

    if !WaitForBravoWindowExists(30)
        return Fail(result, started, "Bravo window not found within 30s")

    ActivateBravo()
    DismissPopups()

    global CONFIG
    password := CONFIG.Has("bravo.password") ? CONFIG["bravo.password"] : ""

    ; --- CRITICAL (Bravo rule): exit any open report/editor to a clean Dashboard
    ; BEFORE the store switch. Bravo cannot Lock Session from inside a working
    ; view — it hangs "FREE1 is busy with..." and the store selector renders
    ; wrong (seen: "none of these store row Names matched"). The Custom Reports
    ; editor must be exited via "Cancel" (NOT "Done", which loops). Cancel up to
    ; 4x, then BackToDashboard, so EnsureStore starts from a clean Dashboard.
    ActivateBravo()
    Loop 4 {
        exited := false
        try {
            if ClickByName("Cancel", 1500) {
                LogMessage("    [pre-switch] Cancel to exit report/editor")
                exited := true
                Sleep(1000)
            }
        }
        if (!exited)
            break
    }
    try BackToDashboard()
    Sleep(400)
    DismissPopups()

    if !EnsureStore(store, password)
        return Fail(result, started, "EnsureStore failed for " . store)
    LogMessage("  store confirmed: " . store)

    ResetOutputFile(outputPath)

    ; Pre-dismiss stuck dialogs (mirrors LowDollarLoans defensive cleanup;
    ; also catches the "Till must be opened" Information modal that has only
    ; an Ok button and won't yield to BackToDashboard's Cancel clicks).
    ActivateBravo()
    Loop 4 {
        dismissed := false
        try {
            root := GetBravoRoot()
            cancelEl := root.FindElement({AutomationId: "btnCancel"})
            if cancelEl {
                try {
                    cancelEl.InvokePattern.Invoke()
                    dismissed := true
                } catch as ie {
                    try {
                        cancelEl.Click("left")
                        dismissed := true
                    }
                }
                Sleep(900)
            }
        }
        try {
            root := GetBravoRoot()
            okEl := root.FindElement({AutomationId: "PART_OkDialogButton"})
            if okEl {
                try {
                    okEl.InvokePattern.Invoke()
                    dismissed := true
                    Sleep(900)
                }
            }
        }
        try {
            root := GetBravoRoot()
            cancelEl := root.FindElement({AutomationId: "PART_CancelDialogButton"})
            if cancelEl {
                try {
                    cancelEl.InvokePattern.Invoke()
                    dismissed := true
                    Sleep(900)
                }
            }
        }
        if (!dismissed)
            break
    }
    Sleep(300)

    ; Exit any open Custom Reports editor via its NAMED "Cancel" button.
    ; The editor loops on "Done", so BackToDashboard alone cannot escape it
    ; (and a stranded editor from a prior failed run also defeats
    ; recover-to-dashboard). Click Cancel up to 4x to back fully out.
    Loop 4 {
        exited := false
        try {
            if ClickByName("Cancel", 1500) {
                LogMessage("    [pre-flight] clicked Cancel to exit Custom Reports editor")
                exited := true
                Sleep(1000)
            }
        }
        if (!exited)
            break
    }
    Sleep(300)

    if !BackToDashboard()
        return Fail(result, started, "BackToDashboard could not return Bravo to Dashboard")
    Sleep(500)
    DismissPopups()
    try ScreenshotToFile("s0-dashboard")

    count := 0
    rowsWritten := 0
    try {
        DismissPopups()
        LogMessage("  step 1: open Void/View Transactions")
        ClickByName(NICS_TRANSFERS_ELEMENTS["sidebar_view_void"], 8000)
        Sleep(1500)
        DismissPopups()
        try ScreenshotToFile("s1-voidview")

        LogMessage("  step 2: click Custom Reports")
        ClickByName(NICS_TRANSFERS_ELEMENTS["panel_custom_reports"], 5000)
        Sleep(2500)
        try ScreenshotToFile("cr-dialog")
        LogMessage("  [shot] captured cr-dialog PNG")

        ; step 3: select the saved report. Bravo's "BravoComboBox" controls are
        ; Edit-type with NO AutomationId and a shifting Y, and when opened their
        ; item list lives in a popup at the WINDOW ROOT (not under the combo) —
        ; which is why the shared helper's under-combo / bottom-most approach was
        ; flaky. So: find the combo by its "Choose Saved Report" label, open it,
        ; and select the item from the root. Retry up to 3x; verify BoxReportName.
        ; step 3: select the saved report. Bravo exposes each saved report's UIA
        ; Name as its bound object string ("Object_Layout: <guid>"), NOT the
        ; display text — which is why every text-name match failed. So target the
        ; one combo whose Value starts "Object_Layout:" (the layout/report picker),
        ; open it, and select the item by the report's stable layout GUID
        ; (Shared Company-Wide => same GUID at every store). Verify via BoxReportName.
        LogMessage("  step 3: select saved report by layout GUID (verified via BoxReportName)")
        selOk := false
        Loop 3 {
            attempt := A_Index
            if NicsSelectSavedReport(NICS_SAVED_REPORT_GUID, "Claude NICS Transfers") {
                LogMessage("    [select] confirmed on attempt " . attempt)
                selOk := true
                break
            }
            LogMessage("    [select] attempt " . attempt . " not confirmed — retrying")
            Sleep(1200)
        }
        if (!selOk) {
            LogVisibleNames()
            throw Error("Could not select 'Claude NICS Transfers' after 3 attempts")
        }
        Sleep(800)

        ; step 3b: set the Retail-Items "Fee" filter to "NICS Fee". The fee
        ; BLANKS when the report loads under automation, so without this the
        ; report returns 0 rows at every store but WAY. Retry up to 3x and
        ; REQUIRE a fee to be set before running — never run with a blank fee.
        LogMessage("  step 3b: set Fee filter 'NICS Fee' (keyboard type-ahead)")
        feeOk := false
        Loop 3 {
            if NicsSetFeeFilter("NICS Fee") {
                feeOk := true
                break
            }
            Sleep(800)
        }
        if (!feeOk) {
            LogVisibleNames()
            throw Error("Could not set Fee filter to 'NICS Fee' after 3 attempts")
        }
        Sleep(600)

        ; -- steps 4-5: set the requested date range via the CALENDAR PICKER only
        ; (Bravo rejects typed/ValuePattern dates and disables Ok — never type).
        ; Reuse CompanyKpis's proven, self-correcting geometric picker
        ; (CkSetDateByCalendar); its geometry is relative to each field's rect, so
        ; it works at the NICS fields' location. The store "Business Date" field
        ; shifts CkFindDateWrapper's indexing, so resolve the report Start/End to
        ; their true positions first. Set END first, then START: our ranges move
        ; forward from the report's saved June range, so this avoids a transient
        ; start-after-end that the control could reject.
        LogMessage("  steps 4-5: set date range " . startDate . " .. " . endDate . " via calendar picker")
        dpos := NicsFindReportDatePositions()
        if !IsObject(dpos) {
            LogVisibleNames()
            throw Error("Could not locate the report Start/End date fields")
        }
        LogMessage("    [date] report Start=pos " . dpos[1] . ", End=pos " . dpos[2])
        if !NicsSetDateByCalendar(dpos[2], endDate) {
            LogVisibleNames()
            throw Error("Failed to set End date " . endDate . " via calendar picker")
        }
        if !NicsSetDateByCalendar(dpos[1], startDate) {
            LogVisibleNames()
            throw Error("Failed to set Start date " . startDate . " via calendar picker")
        }
        Sleep(500)

        ; -- step 6: run via the bottom "Ok" button (per Joshua: select report,
        ; hit Ok at the bottom). IntakeClickOkVerified (shared, from
        ; IntakeDetail.ahk) clicks/invokes Ok up to 5x and verifies the criteria
        ; dialog actually closed (no "New Report" button) before proceeding.
        LogMessage("  step 6: click Ok (bottom, verified) to run report")
        Sleep(1200)
        ActivateBravo()
        IntakeClickOkVerified()

        ; -- step 6b: wait for the list to render. The "Layouts" caret only
        ; appears once the data grid has loaded (same render signal IntakeDetail
        ; uses). No caret within 30s = genuinely empty result -> sentinel CSV.
        LogMessage("  step 6b: waiting for list to render (Layouts caret)")
        if !FindByName("Layouts", 30000) {
            LogMessage("    [empty] no Layouts caret — treating as 0 rows, writing sentinel CSV")
            FileAppend("Transaction Number,Date,Customer,Category,Full Description,NICS Fee,Total`r`n", outputPath, "UTF-8-RAW")
            rowsWritten := 0
        } else {
            ; render-wait: higher-volume stores (CUL/ROA) populate the grid
            ; slower than WAY's ~5s, so a fixed pause walks an empty grid and
            ; the walker finds no DataItems. Poll for actual data rows (DataItem
            ; controls) to appear — up to ~75s — before walking. Handler-local;
            ; the shared walker (WriteIntakeDetailGrid) is untouched.
            DismissPopups()
            rowsReady := false
            Loop 25 {
                di := 0
                try {
                    gr := GetBravoRoot()
                    if gr {
                        dis := gr.FindElements({Type: "DataItem"})
                        di := (dis ? dis.Length : 0)
                    }
                }
                if (di > 0) {
                    LogMessage("    [render-wait] grid populated: " . di . " rows visible after ~" . (A_Index * 3) . "s")
                    rowsReady := true
                    break
                }
                Sleep(3000)
            }
            Sleep(1200)
            DismissPopups()
            ; If no rows rendered after the full wait, do NOT claim 0 — that is
            ; ambiguous (genuinely-empty vs render-fail). Fail loudly so the
            ; all-or-nothing publish gate holds and we investigate instead of
            ; posting a false zero for a store that should have transfers.
            if (!rowsReady) {
                LogVisibleNames()
                throw Error("No data rows rendered after ~75s render-wait (inconclusive — not treating as empty)")
            }
            LogMessage("  step 7: walk grid rows and write CSV")
            rowsWritten := WriteIntakeDetailGrid(outputPath)
            if (rowsWritten < 0) {
                LogVisibleNames()
                throw Error("Failed to walk NICS grid (no PART_Content cells found)")
            }
            LogMessage("    wrote " . rowsWritten . " data rows to CSV")
        }

        try ClickByName(NICS_TRANSFERS_ELEMENTS["panel_cancel"], 3000)
        Sleep(800)
        try ClickByName(NICS_TRANSFERS_ELEMENTS["panel_cancel"], 3000)
        Sleep(800)
    } catch as e {
        LogVisibleNames()
        return Fail(result, started, "UIA click sequence failed: " . e.Message)
    }

    result["row_count"]   := rowsWritten
    result["output_path"] := outputPath
    result["status"]      := "success"
    result["duration_ms"] := A_TickCount - started
    LogMessage("  SUCCESS: count_from_title=" . count . " rows_written=" . rowsWritten . ", " . result["duration_ms"] . "ms")
    return result
}

; ----------------------------------------------------------------------------
; Helpers for Bravo's Void/View Transactions Custom Reports criteria dialog.
; Its dropdowns are Edit-type controls named "BravoComboBox" (no AutomationId,
; shifting Y). When opened, their item list is a popup at the WINDOW ROOT.
; ----------------------------------------------------------------------------

; ----------------------------------------------------------------------------
; PRIMARY saved-report selector (proven via 2026-08-11 UIA recon).
; The saved-report picker is the ONE BravoComboBox whose bound Value begins
; "Object_Layout:". Each report list item's UIA Name is ALSO its object string
; ("Object_Layout: <guid>"), never the display text — so we select by the
; report's stable layout GUID and confirm with BoxReportName.
; ----------------------------------------------------------------------------
NicsSelectSavedReport(reportGuid, verifyName) {
    root := 0
    try root := GetBravoRoot()
    if !root
        return false
    ; locate the layout/report combo (unique "Object_Layout:" value); keep a
    ; positional fallback = bottom-most combo inside the dialog (x>700).
    repCombo := 0, bestT := -1, fallback := 0
    eds := 0
    try eds := root.FindElements({Type: "Edit"})
    if eds {
        for e in eds {
            nm := ""
            try nm := e.Name
            if (nm != "BravoComboBox")
                continue
            val := ""
            try val := e.Value
            if (SubStr(val, 1, 14) = "Object_Layout:") {
                repCombo := e
                break
            }
            et := -1, ex := -1
            try et := e.BoundingRectangle.t
            try ex := e.BoundingRectangle.l
            if (ex > 700 && et > bestT) {
                bestT := et
                fallback := e
            }
        }
    }
    if !repCombo
        repCombo := fallback
    if !repCombo {
        LogMessage("    [rep] saved-report (Object_Layout) combo not found")
        return false
    }
    ; already loaded? (a prior attempt may have committed it) — done.
    pre := ""
    try pre := IntakeGetLoadedReportName()
    if (pre != "" && InStr(pre, verifyName)) {
        LogMessage("    [rep] already loaded '" . pre . "'")
        return true
    }
    ; open the picker
    try {
        repCombo.ExpandCollapsePattern.Expand()
    } catch {
        try repCombo.Click("left")
    }
    Sleep(900)
    ; poll up to ~8s for the target report item to render. The list can lag, and
    ; its popup sometimes hosts at the DESKTOP root rather than the Bravo window
    ; root, so search both. Nudge the combo open again halfway through in case
    ; the initial Expand was dropped (the intermittent CUL "not selected" cause).
    item := 0
    Loop 16 {
        r2 := 0
        try r2 := GetBravoRoot()
        dk := 0
        try dk := UIA.GetRootElement()
        for scope in [r2, dk] {
            if (item || !scope)
                continue
            lis := 0
            try lis := scope.FindElements({Type: "ListItem"})
            if lis {
                for li in lis {
                    ln := ""
                    try ln := li.Name
                    if (InStr(ln, reportGuid)) {
                        item := li
                        break
                    }
                }
            }
        }
        if (item)
            break
        if (A_Index = 8) {
            try {
                repCombo.ExpandCollapsePattern.Expand()
            } catch {
                try repCombo.Click("left")
            }
        }
        Sleep(500)
    }
    if !item {
        LogMessage("    [rep] report item (guid " . SubStr(reportGuid, 1, 8) . "...) not in open list after ~8s")
        try repCombo.ExpandCollapsePattern.Collapse()
        return false
    }
    ; COMMIT the selection. A click loads the report AND closes the dropdown;
    ; SelectionItem.Select() alone only highlights (BoxReportName stayed blank).
    ; Try click first, then Select+Enter as a fallback.
    committed := false
    try {
        item.Click("left")
        committed := true
    } catch {
        try {
            item.SelectionItemPattern.Select()
            Sleep(300)
            Send("{Enter}")
            committed := true
        }
    }
    Sleep(1500)
    ; ensure the dropdown is closed so BoxReportName is readable
    try repCombo.ExpandCollapsePattern.Collapse()
    Sleep(500)
    ; verify BoxReportName populated (report load can lag a beat) — poll ~3s
    Loop 6 {
        ln := ""
        try ln := IntakeGetLoadedReportName()
        if (ln != "" && InStr(ln, verifyName)) {
            LogMessage("    [rep] loaded '" . ln . "' via layout GUID " . SubStr(reportGuid, 1, 8))
            return true
        }
        Sleep(500)
    }
    LogMessage("    [rep] committed=" . committed . " but BoxReportName not confirmed (want '" . verifyName . "')")
    return false
}

; ----------------------------------------------------------------------------
; Set the Retail-Items "Fee" filter to a named fee (e.g. "NICS Fee") via KEYBOARD
; type-ahead. The fee BLANKS when the saved report loads under automation
; (Preston's known "fee won't persist" issue) — without this the report returns
; 0 rows at every store except (by luck) WAY. The fee's internal GUID differs
; per store, so we match by display NAME; and the dropdown items are NOT exposed
; as UIA ListItems, so keyboard type-ahead (not a list click) is the reliable
; path. Returns true once the fee combo holds a Config_Fee value.
NicsSetFeeFilter(feeName) {
    root := 0
    try root := GetBravoRoot()
    if !root
        return false
    feeCombo := 0
    eds := 0
    try eds := root.FindElements({Type: "Edit"})
    if eds {
        ; primary: the fee combo carries AutomationId "editor"
        for e in eds {
            nm := "", aid := ""
            try nm := e.Name
            try aid := e.AutomationId
            if (nm = "BravoComboBox" && aid = "editor") {
                feeCombo := e
                break
            }
        }
        ; fallback: a BravoComboBox already holding a Config_Fee value
        if !feeCombo {
            for e in eds {
                nm := "", val := ""
                try nm := e.Name
                try val := e.Value
                if (nm = "BravoComboBox" && InStr(val, "Config_Fee:") = 1) {
                    feeCombo := e
                    break
                }
            }
        }
    }
    if !feeCombo {
        LogMessage("    [fee] fee combo not found (aid=editor / Config_Fee)")
        return false
    }
    ; DROPDOWN selection: OPEN it, then CLICK the item whose display text matches
    ; feeName. Each item's UIA Name is a per-store Config_Fee GUID; the readable
    ; name ("NICS Fee") is a child Text of the list item, in a popup that lives at
    ; the DESKTOP root. Keyboard Enter highlighted the item but did NOT commit —
    ; clicking the text element commits reliably (confirmed by Joshua).
    try {
        feeCombo.ExpandCollapsePattern.Expand()
    } catch {
        try feeCombo.Click("left")
    }
    Sleep(1100)
    ; find the fee item's display-text element (search the popup at desktop root
    ; first, then the Bravo window as a fallback)
    txt := 0
    try txt := UIA.GetRootElement().FindElement({Name: feeName, Type: "Text"})
    if !txt {
        try txt := GetBravoRoot().FindElement({Name: feeName, Type: "Text"})
    }
    if !txt {
        LogMessage("    [fee] '" . feeName . "' item text not found in open dropdown")
        try feeCombo.ExpandCollapsePattern.Collapse()
        return false
    }
    ; click the text (or its parent list item) to commit the selection
    clicked := false
    try {
        txt.Click("left")
        clicked := true
    } catch {
        try {
            txt.Parent.Click("left")
            clicked := true
        }
    }
    Sleep(1100)
    ; verify a fee is now set (value is a Config_Fee GUID string when populated)
    v := ""
    try v := feeCombo.Value
    ok := (InStr(v, "Config_Fee:") = 1)
    LogMessage("    [fee] click '" . feeName . "' -> value='" . v . "' (" . (ok ? "SET" : "not set") . ")")
    return ok
}

; ----------------------------------------------------------------------------
; Set a report date field (by CkFindDateWrapper position) to yyyy-mm-dd purely
; by the CALENDAR PICKER (never types). Reuses CompanyKpis's field finder + day-
; cell geometry (which are correct here), but navigates months by clicking the
; REAL ◄/► arrow BUTTONS via UIA — the CompanyKpis geometric arrow offset
; (field.left+749) misses this dialog's ► (measured at field.left+788), whereas
; the UIA buttons are position-independent. Returns true once the field's Value
; equals the target date.
NicsSetDateByCalendar(position, yyyymmdd) {
    parts := StrSplit(yyyymmdd, "-")
    if (parts.Length != 3)
        return false
    ty := Integer(parts[1]), tm := Integer(parts[2]), td := Integer(parts[3])
    targetIdx := ty * 12 + (tm - 1)
    wrap := CkFindDateWrapper(position)
    if !wrap {
        LogMessage("    [ncal] ERROR: date wrapper pos " . position . " not found")
        return false
    }
    rect := wrap["rect"]
    Loop 3 {
        NicsOpenCalendar(wrap, rect)
        if !NicsNavToMonth(targetIdx) {
            LogMessage("    [ncal] pos=" . position . " round " . A_Index . ": could not reach " . tm . "/" . ty)
            continue
        }
        Sleep(500)
        CkClickDayCellGeom(rect, ty, tm, td)
        Sleep(600)
        val := CkReadFieldValue(wrap["elem"])
        pm := 0, pd := 0, py := 0
        if CkParseMdy(val, &pm, &pd, &py) {
            if (pm = tm && pd = td && py = ty) {
                LogMessage("    [ncal] pos=" . position . " CONFIRMED " . tm . "/" . td . "/" . ty . " (val='" . val . "')")
                return true
            }
        }
        LogMessage("    [ncal] pos=" . position . " round " . A_Index . " miss (field='" . val . "') — retrying")
    }
    return false
}

; Open a date field's calendar dropdown (drop button, else edge click).
NicsOpenCalendar(wrap, rect) {
    db := CkFindDropButton(wrap["elem"])
    if db {
        try db.Click("left")
    } else {
        gx := rect.r - 12, gy := rect.t + (rect.b - rect.t) // 2
        CkPhysClick(gx, gy)
    }
    Sleep(900)
}

; Click ◄/► until the open calendar shows the target month index. Reads the
; month from the "Month YYYY" header each step; clicks the real UIA arrow button.
NicsNavToMonth(targetIdx) {
    unread := 0
    Loop 45 {
        ci := NicsReadCalMonthIdx()
        if (ci = 0) {
            unread += 1
            if (unread > 6)
                return false
            Sleep(400)
            continue
        }
        if (ci = targetIdx)
            return true
        if !NicsClickCalArrow((targetIdx > ci) ? "next" : "prev")
            return false
        Sleep(700)
    }
    return false
}

; Read the open calendar's month as an index (year*12 + month-1) from the
; "Month YYYY" header button/text. Returns 0 if not found.
NicsReadCalMonthIdx() {
    desk := 0
    try desk := UIA.GetRootElement()
    if !desk
        return 0
    mnames := Map("january",1,"february",2,"march",3,"april",4,"may",5,"june",6,"july",7,"august",8,"september",9,"october",10,"november",11,"december",12)
    for t in ["Button", "Text"] {
        els := 0
        try els := desk.FindElements({Type: t})
        if !els
            continue
        for e in els {
            nm := ""
            try nm := e.Name
            if RegExMatch(nm, "i)^(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{4})$", &mm) {
                mon := mnames[StrLower(mm[1])]
                yr := Integer(mm[2])
                return yr * 12 + (mon - 1)
            }
        }
    }
    return 0
}

; Click the calendar's ◄ (prev) or ► (next) arrow via UIA: the empty-name Button
; on the header row immediately left/right of the "Month YYYY" header button.
NicsClickCalArrow(dir) {
    desk := 0
    try desk := UIA.GetRootElement()
    if !desk
        return false
    btns := 0
    try btns := desk.FindElements({Type: "Button"})
    if !btns
        return false
    ; locate the month header button
    hdr := 0
    for e in btns {
        nm := ""
        try nm := e.Name
        if RegExMatch(nm, "i)^(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}$") {
            hdr := e
            break
        }
    }
    if !hdr
        return false
    hr := 0
    try hr := hdr.BoundingRectangle
    if !hr
        return false
    hcy := hr.t + (hr.b - hr.t) // 2
    best := 0, bestDist := 99999
    for e in btns {
        nm := ""
        try nm := e.Name
        if (Trim(nm) != "")
            continue
        r := 0
        try r := e.BoundingRectangle
        if !r
            continue
        cy := r.t + (r.b - r.t) // 2
        cx := r.l + (r.r - r.l) // 2
        if (Abs(cy - hcy) > 30)
            continue
        if (dir = "next" && cx <= hr.r)
            continue
        if (dir = "prev" && cx >= hr.l)
            continue
        d := (dir = "next") ? (cx - hr.r) : (hr.l - cx)
        if (d < bestDist) {
            bestDist := d
            best := e
        }
    }
    if !best
        return false
    try {
        best.Click("left")
        return true
    }
    return false
}

; ----------------------------------------------------------------------------
; Resolve the visual positions (as CkFindDateWrapper indexes them: empty
; AutomationId, on-screen, sorted by X) of the report's Start and End date
; fields in the Void/View Custom Reports dialog. The report's two date fields
; sit INSIDE the dialog (x > 700); the store "Business Date" field sits to the
; LEFT (x ~ 300) and, having an empty AutomationId too, would otherwise shift
; CkFindDateWrapper's indexing. Returns [startPos, endPos] (start = smaller X),
; or "" if the two report date fields can't be found.
NicsFindReportDatePositions() {
    root := 0
    try root := GetBravoRoot()
    if !root
        return ""
    xs := []
    try {
        for e in root.FindElements({Type: "Edit"}) {
            nm := ""
            try nm := e.Name
            if (nm != "BravoDateEdit")
                continue
            aid := ""
            try aid := e.AutomationId
            if (aid != "")            ; skip inner PART_Editor and tagged clones
                continue
            off := false
            try off := e.IsOffscreen
            if off
                continue
            x := -1
            try x := e.BoundingRectangle.l
            if (x < 0)
                continue
            xs.Push(x)
        }
    }
    if (xs.Length < 2)
        return ""
    ; insertion sort ascending by X (mirror CkFindDateWrapper's ordering)
    i := 2
    while (i <= xs.Length) {
        j := i
        while (j > 1 && xs[j] < xs[j-1]) {
            t := xs[j], xs[j] := xs[j-1], xs[j-1] := t
            j--
        }
        i++
    }
    ; 1-based positions of the two dialog-area date fields (x > 700)
    poss := []
    for idx, xv in xs {
        if (xv > 700)
            poss.Push(idx)
    }
    ; 2026-12-03: since early Nov every pull failed here ("Could not locate the report Start/End date
    ; fields") although all 3 BravoDateEdit fields were present: the VM window got narrower, so the
    ; dialog fields now sit left of x=700. Fallback: the store Business Date is the left-most date field,
    ; the report Start/End are the two right-most. Used only when the x>700 rule finds fewer than 2.
    if (poss.Length < 2 && xs.Length >= 3) {
        LogMessage("    date fields: x>700 rule found " . poss.Length . "; using the two right-most of " . xs.Length)
        return [xs.Length - 1, xs.Length]
    }
    if (poss.Length < 2)
        return ""
    return [poss[1], poss[2]]
}

; Select a saved report by KEYBOARD type-ahead: focus each BravoComboBox, type
; the report name (the combo matches/highlights it), press Enter, then verify via
; BoxReportName. Works even when the dropdown items are NOT exposed in the
; accessibility tree — the failure mode that beat the tree-scan approach.
NicsSelectReportKeyboard(reportName) {
    root := 0
    try root := GetBravoRoot()
    if !root
        return false
    eds := 0
    try eds := root.FindElements({Type: "Edit"})
    if !eds
        return false
    ci := 0
    for e in eds {
        nm := ""
        try nm := e.Name
        if (nm != "BravoComboBox")
            continue
        ci += 1
        try e.Click("left")
        Sleep(500)
        ActivateBravo()
        Sleep(200)
        SendText(reportName)
        Sleep(700)
        Send("{Enter}")
        Sleep(900)
        ln := ""
        try ln := IntakeGetLoadedReportName()
        if (ln != "" && InStr(ln, reportName)) {
            LogMessage("    [kbd] report loaded via type-ahead on combo#" . ci . " (BoxReportName='" . ln . "')")
            return true
        }
        Send("{Escape}")
        Sleep(300)
    }
    LogMessage("    [kbd] type-ahead did not load report (scanned " . ci . " combos)")
    return false
}

; Set the fee type by KEYBOARD type-ahead on the TransactionTypeSelector combo.
NicsSetFeeTypeKeyboard(feeName) {
    fc := NicsFindComboByAid("TransactionTypeSelector")
    if !fc {
        LogMessage("    [kbd-fee] TransactionTypeSelector not found")
        return false
    }
    try fc.Click("left")
    Sleep(500)
    ActivateBravo()
    Sleep(200)
    SendText(feeName)
    Sleep(700)
    Send("{Enter}")
    Sleep(700)
    LogMessage("    [kbd-fee] typed fee type '" . feeName . "'")
    return true
}

; Find the BravoComboBox whose row aligns with a given text label (e.g.
; "Choose Saved Report"). Returns the combo element, or 0.
NicsFindComboByLabel(labelName) {
    root := 0
    try root := GetBravoRoot()
    if !root
        return 0
    lblY := -1
    try {
        lbl := root.FindElement({Type: "Text", Name: labelName})
        if lbl
            lblY := lbl.BoundingRectangle.t
    }
    if (lblY < 0) {
        LogMessage("    [combo] label '" . labelName . "' not found")
        return 0
    }
    best := 99999, found := 0
    eds := 0
    try eds := root.FindElements({Type: "Edit"})
    if eds {
        for e in eds {
            nm := ""
            try nm := e.Name
            if (nm != "BravoComboBox")
                continue
            ey := -1
            try ey := e.BoundingRectangle.t
            if (ey < 0)
                continue
            d := Abs(ey - lblY)
            if (d < best) {
                best := d
                found := e
            }
        }
    }
    return found
}

; Scan every BravoComboBox: open it, look for `itemName` in the popup at the
; window root, and select it from whichever combo contains it. Robust to combos
; that have no AutomationId, no label, and shifting position. Returns true if
; the item was found+selected.
NicsSelectByItemScan(itemName) {
    root := 0
    try root := GetBravoRoot()
    if !root
        return false
    eds := 0
    try eds := root.FindElements({Type: "Edit"})
    if !eds
        return false
    ci := 0
    for e in eds {
        nm := ""
        try nm := e.Name
        if (nm != "BravoComboBox")
            continue
        ci += 1
        opened := false
        try {
            e.ExpandCollapsePattern.Expand()
            opened := true
        } catch {
            try {
                e.Click("left")
                opened := true
            }
        }
        Sleep(800)
        r2 := 0
        try r2 := GetBravoRoot()
        item := 0
        if r2 {
            lis := 0
            try lis := r2.FindElements({Type: "ListItem"})
            cnt := (lis ? lis.Length : 0)
            LogMessage("    [scan] combo#" . ci . " opened -> root ListItems=" . cnt)
            if lis {
                for li in lis {
                    ln := ""
                    try ln := li.Name
                    if (ln != "")
                        LogMessage("        item: '" . ln . "'")
                    if (item = 0 && InStr(ln, itemName))
                        item := li
                }
            }
        }
        if item {
            sel := false
            try {
                item.SelectionItemPattern.Select()
                sel := true
            } catch {
                try {
                    item.Click("left")
                    sel := true
                }
            }
            Sleep(800)
            LogMessage("    [scan] selected '" . itemName . "' from combo#" . ci)
            return sel
        }
        try e.ExpandCollapsePattern.Collapse()
        Sleep(250)
    }
    LogMessage("    [scan] '" . itemName . "' not found in any combo (scanned " . ci . ")")
    return false
}

; Find a BravoComboBox by its AutomationId (e.g. "TransactionTypeSelector").
NicsFindComboByAid(aid) {
    root := 0
    try root := GetBravoRoot()
    if !root
        return 0
    eds := 0
    try eds := root.FindElements({Type: "Edit"})
    if eds {
        for e in eds {
            ea := ""
            try ea := e.AutomationId
            if (ea = aid)
                return e
        }
    }
    return 0
}

; Open a combo and select an item by name from the popup at the window root.
; Returns true if the item was found+selected.
NicsSelectFromCombo(combo, itemName) {
    if !combo
        return false
    opened := false
    try {
        combo.ExpandCollapsePattern.Expand()
        opened := true
    } catch {
        try {
            combo.Click("left")
            opened := true
        }
    }
    Sleep(900)
    root := 0
    try root := GetBravoRoot()
    if !root
        return false
    item := 0
    try item := root.FindElement({Type: "ListItem", Name: itemName})
    if !item {
        names := ""
        try {
            lis := root.FindElements({Type: "ListItem"})
            if lis {
                for li in lis {
                    ln := ""
                    try ln := li.Name
                    names .= "[" . ln . "]"
                }
            }
        }
        LogMessage("    [combo] item '" . itemName . "' not found at root; ListItems=" . SubStr(names, 1, 400))
        return false
    }
    sel := false
    try {
        item.SelectionItemPattern.Select()
        sel := true
    } catch {
        try {
            item.Click("left")
            sel := true
        }
    }
    Sleep(800)
    return sel
}
