; ADDITIVE CLONE 2026-11-28 (Bravo Warehouse money trail). The original file is untouched.
; Why: the original's element map name is also defined by another report file, so the
; original opens the wrong report tile. This clone uses its own names.
; ============================================================================
; reports/LostStolenOrDamaged.ahk
;
; Pulls Bravo's "Lost Stolen or Damaged" report and exports it as CSV.
; Built-in Bravo report (Inventory Reports section).
; Shrink reporting. Handles both single and range dialogs.
;
; Cloned from EndOfMonth.ahk.
; ============================================================================

#Requires AutoHotkey v2.0

; ----------------------------------------------------------------------------
; ClampLostDamagedV2EndDate(yyyymmdd)
; Bravo's End of Month report calendar refuses today and future dates — Ok
; stays disabled if the bound DatePicker value is >= today. ValuePattern can
; paint the inner Edit's text, but the underlying control rejects the commit
; on Ok-click. Workaround: if the requested end date is today or later, clamp
; it to yesterday. Logged so the caller knows.
; ----------------------------------------------------------------------------
ClampLostDamagedV2EndDate(yyyymmdd) {
    parts := StrSplit(yyyymmdd, "-")
    if (parts.Length != 3)
        return yyyymmdd  ; malformed — let SetReportDate complain
    reqStamp  := parts[1] . parts[2] . parts[3]
    todayStmp := FormatTime(A_Now, "yyyyMMdd")
    if (reqStamp < todayStmp)
        return yyyymmdd  ; already in the past — leave alone
    ; Yesterday in YYYY-MM-DD
    yest := A_Now
    yest := DateAdd(yest, -1, "Days")
    return FormatTime(yest, "yyyy-MM-dd")
}


global LSOD2_ELEMENTS := Map(
    "sidebar_reports",    "Reports",
    "report_tile",        "Lost Stolen or Damaged",
    "config_ok",          "Ok",
    "preview_export",     "Export...",
    "export_ok",          "OK",
    "panel_done",         "Done"
)

PullLostDamagedV2(store, dateOrRange, outputDir) {
    started := A_TickCount
    result := Map(
        "report",      "lost-damaged-v2",
        "store",       store,
        "date",        dateOrRange,
        "status",      "error",
        "output_path", "",
        "row_count",   0,
        "duration_ms", 0,
        "error",       ""
    )

    ; --- Parse date range ---------------------------------------------------
    startDateIso := ""
    endDateIso := ""
    if InStr(dateOrRange, "..") {
        parts := StrSplit(dateOrRange, "..")
        if (parts.Length != 2)
            return Fail(result, started, "Malformed date range: " . dateOrRange . " (expected YYYY-MM-DD..YYYY-MM-DD)")
        startDateIso := Trim(parts[1])
        endDateIso := Trim(parts[2])
    } else {
        ; Single date — treat as both start and end (one-day report)
        startDateIso := dateOrRange
        endDateIso := dateOrRange
    }
    ; Clamp end date — Bravo refuses today/future dates in the EOM dialog.
    origEndDateIso := endDateIso
    endDateIso := ClampLostDamagedV2EndDate(endDateIso)
    if (endDateIso != origEndDateIso)
        LogMessage("[" . store . "] LostStolenOrDamaged end date clamped: " . origEndDateIso . " -> " . endDateIso . " (Bravo rejects today/future)")
    LogMessage("[" . store . "] LostStolenOrDamaged range=" . startDateIso . ".." . endDateIso)

    outputPath := outputDir . "\" . OutputFilename(endDateIso, store, "lost-damaged-v2")
    LogMessage("  output -> " . outputPath)

    if !WaitForBravoReady(30)
        return Fail(result, started, "Bravo window not found/ready within 30s")
    ActivateBravo()
    DismissPopups()

    global CONFIG
    password := CONFIG.Has("bravo.password") ? CONFIG["bravo.password"] : ""
    if !EnsureStore(store, password)
        return Fail(result, started, "EnsureStore failed for " . store)
    LogMessage("  store confirmed: " . store)

    ResetOutputFile(outputPath)

    if !BackToDashboard()
        return Fail(result, started, "BackToDashboard could not return Bravo to Dashboard")
    Sleep(500)
    DismissPopups()

    try {
        DismissPopups()

        LogMessage("  step 1: open Reports")
        ClickByName(LSOD2_ELEMENTS["sidebar_reports"], 8000)
        Sleep(1500)
        DismissPopups()

        LogMessage("  step 2: double-click End of Month tile (= Preview)")
        DoubleClickByName(LSOD2_ELEMENTS["report_tile"], 8000)
        Sleep(2500)
        DismissPopups()

        ; --- Date dialog -------------------------------------------------
        ; The End of Month config dialog has a Start Date and End Date.
        ; Try ValuePattern via the SetReportDate helper first (positions 1 and
        ; 2). If the dialog doesn't support ValuePattern on these fields, we
        ; fall through with default dates — the report still runs, just for
        ; the wrong period; the orchestrator can detect that and complain.
        ; V2: this dialog has TWO date ranges (Event Opened, Event Closed), four date boxes.
        ; Fill the Opened range (top row, left then right) and blank the Closed range.
        LogMessage("  step 3: set Event Opened range " . startDateIso . " to " . endDateIso . ", Closed range blank")
        Lsod2SetDates(startDateIso, endDateIso)

        ; After both ValuePattern sets, push focus off the date controls so
        ; Bravo commits/validates the range and re-enables the dialog Ok
        ; button. Mirrors the LoanPortfolio2026 pattern which sleeps long
        ; after the last SetReportDate before clicking Ok.
        Send("{Tab}")
        Sleep(800)
        ActivateBravo()
        Sleep(500)

        LogMessage("  step 4: submit dialog (Enter primary, ClickByName Ok fallback)")
        ; Primary: Enter submits the modal default Ok button. This avoids
        ; the ambiguous "Ok" name lookup that can hit a wrong control when
        ; the report-tile menu is still in the UIA tree behind the dialog.
        Send("{Enter}")
        LogMessage("    [key] {Enter} sent as primary submit")
        Sleep(1500)

        ; Fallback: explicit Ok click if Enter did not submit (focus stolen).
        if !FindByName(LSOD2_ELEMENTS["preview_export"], 0) {
            LogMessage("    [fallback] Preview not yet visible, trying ClickByName(Ok)")
            try {
                ClickByName(LSOD2_ELEMENTS["config_ok"], 5000)
                LogMessage("    [UIA] clicked Ok (fallback)")
            } catch as e {
                LogMessage("    WARN: Ok click fallback failed: " . e.Message)
            }
            Sleep(1500)
        }

        ; Closing reports often take longer to render than inventory ones —
        ; give the Preview up to 60s before we declare a hang.
        if !FindByName(LSOD2_ELEMENTS["preview_export"], 60000)
            throw Error("Preview did not render within 60s (Export Document button never appeared)")
        Sleep(800)

        LogMessage("  step 5: click Export Document")
        ClickByName(LSOD2_ELEMENTS["preview_export"], 5000)
        if !FindByName(LSOD2_ELEMENTS["export_ok"], 8000)
            throw Error("Export Document dialog did not appear within 8s")

        Sleep(800)
        LogMessage("  step 6: set Export format = Csv")
        SetExportFormatCsv()

        LogMessage("  step 7: set File path = " . outputPath)
        SetExportFilePath(outputPath)

        LogMessage("  step 8: uncheck open-after-export")
        UncheckOpenAfterExport()

        LogMessage("  step 9: click export OK")
        ClickByName(LSOD2_ELEMENTS["export_ok"], 5000)

        ; Longer wait — Bravo's End of Month export over the Parallels share
        ; can be slow on cold/fresh runs (up to ~2 min observed).
        if !WaitForFile(outputPath, 180)
            throw Error("CSV file did not appear at " . outputPath . " within 180s")
        Sleep(2000)  ; let Bravo finish writing before size check

        ; Reject empty/partial exports — they happen when the export starts
        ; but Bravo locks up before flushing. Require > 500 bytes (a real EoM
        ; CSV is ~11 KB).
        sz := 0
        try sz := FileGetSize(outputPath)
        if (sz < 200)
            throw Error("Exported CSV is too small (" . sz . " bytes). Path: " . outputPath)
        chk := Lsod2CheckHeader(outputPath, startDateIso, endDateIso)
        if (chk != "")
            throw Error("Exported report is for the wrong dates: " . chk)
        LogMessage("  step 9b: CSV size check passed (" . sz . " bytes)")

        ; --- Robust exit sequence -----------------------------------------
        ; The Done button via UIA can leave Bravo on the Preview when state
        ; is sticky. Multi-pronged approach: Esc + Done + BackToDashboard.
        ; If any one of these returns us to Dashboard, we win.
        LogMessage("  step 10: robust exit (Esc, Done x N, BackToDashboard)")
        try ActivateBravo()
        Sleep(400)
        Send("{Escape}")
        Sleep(800)
        Loop 3 {
            if ExistsByName("Reports")
                break
            try ClickByName(LSOD2_ELEMENTS["panel_done"], 3000)
            Sleep(1200)
            DismissPopups()
        }
        ; Final fallback — call BackToDashboard with extra hops
        if !ExistsByName("Reports") {
            LogMessage("  step 10b: BackToDashboard fallback")
            BackToDashboard(8)
        }
        Sleep(500)
        DismissPopups()

    } catch as e {
        LogVisibleNames()
        return Fail(result, started, "UIA click sequence failed: " . e.Message)
    }

    rowCount := CountCsvRows(outputPath)
    result["row_count"]   := rowCount
    result["output_path"] := outputPath
    result["status"]      := "success"
    result["duration_ms"] := A_TickCount - started
    LogMessage("  SUCCESS: " . rowCount . " rows, " . result["duration_ms"] . "ms")
    return result
}


Lsod2Bravo(iso) {
    p := StrSplit(iso, "-")
    return Integer(p[2]) . "/" . Integer(p[3]) . "/" . p[1]
}

; date boxes sorted top-to-bottom then left-to-right
Lsod2DateEdits() {
    w := []
    for e in GetBravoRoot().FindElements({Type: "Edit"}) {
        n := "", c := ""
        try n := e.Name
        try c := e.ClassName
        if (n != "BravoDateEdit" || c != "BravoDateEdit")
            continue
        r := 0
        try r := e.BoundingRectangle
        if !r
            continue
        w.Push(Map("el", e, "k", r.t * 10000 + r.l))
    }
    n := w.Length, i := 2
    while (i <= n) {
        j := i
        while (j > 1 && w[j]["k"] < w[j - 1]["k"]) {
            tmp := w[j], w[j] := w[j - 1], w[j - 1] := tmp
            j -= 1
        }
        i += 1
    }
    out := []
    for m in w
        out.Push(m["el"])
    return out
}

Lsod2SetOne(el, txt) {
    inner := 0
    try inner := el.FindElement({ClassName: "TextBox"})
    if !inner
        inner := el
    if (txt != "") {
        ; ValuePattern first (typing into the masked date box garbles the date)
        try {
            inner.Value := txt
            Sleep(200)
            Send("{Tab}")
            Sleep(400)
            return
        } catch as e {
            LogMessage("    WARN date ValuePattern failed, typing instead: " . e.Message)
        }
    }
    try inner.Click("left")
    Sleep(250)
    Send("^a")
    Sleep(120)
    if (txt = "")
        Send("{Delete}")
    else
        SendText(txt)
    Sleep(250)
    Send("{Tab}")
    Sleep(500)
}

Lsod2SetDates(startIso, endIso) {
    eds := Lsod2DateEdits()
    if (eds.Length != 4)
        throw Error("expected 4 date boxes on Lost Stolen or Damaged, found " . eds.Length)
    Lsod2SetOne(eds[1], Lsod2Bravo(startIso))
    eds := Lsod2DateEdits()
    Lsod2SetOne(eds[2], Lsod2Bravo(endIso))
    eds := Lsod2DateEdits()
    Lsod2SetOne(eds[4], "")
    eds := Lsod2DateEdits()
    Lsod2SetOne(eds[3], "")
    eds := Lsod2DateEdits()
    vals := ""
    for e in eds {
        v := ""
        try v := e.Value
        vals .= "[" . v . "] "
    }
    LogMessage("    date boxes now: " . vals)
    v1 := "", v2 := ""
    try v1 := eds[1].Value
    try v2 := eds[2].Value
    if (InStr(v1, Lsod2Bravo(startIso)) != 1 || InStr(v2, Lsod2Bravo(endIso)) != 1)
        throw Error("date boxes did not take the requested range: " . vals)
}

; returns "" when the exported header shows the requested Opened range and no Closed range
Lsod2CheckHeader(path, startIso, endIso) {
    txt := ""
    try txt := FileRead(path, "UTF-8")
    want := Lsod2Bravo(startIso) . " - " . Lsod2Bravo(endIso)
    opened := "", closed := ""
    for line in StrSplit(txt, "`n", "`r") {
        if InStr(line, "Event Opened Date between")
            opened := line
        if InStr(line, "Event Closed Date between")
            closed := line
    }
    if !InStr(opened, want)
        return "opened line = " . opened . " (wanted " . want . ")"
    if RegExMatch(closed, "\d+/\d+/\d{4}")
        return "closed line not blank = " . closed
    return ""
}
