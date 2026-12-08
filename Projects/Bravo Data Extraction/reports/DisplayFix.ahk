; DisplayFix.ahk — report id "display-fix" (added 2026-12-04, Joshua: "fix this so we dont have to deal with this anymore").
; WHY: every Bravo script was built with the Windows screen at 1817x1001 (3634x2002 physical at 200%). Parallels
; "scale view: auto" makes the guest resolution follow the Mac window size; on 11/1 the window shrank to 1371x795 and
; Bravo's Custom Report dialog (FFL transfers, scrap, month-end analytics, eBay sold-today) ran off-screen. The host
; agent could not resize the Mac window (macOS blocks it without Accessibility). This sets the resolution from INSIDE
; Windows; Parallels then resizes its own window to match. Never touches Bravo. Read-only apart from the display mode.
; Output: a one-line CSV (before,after,result) so the normal result.json contract applies.
PullDisplayFix(store, dateOrRange, outputDir) {
    started := A_TickCount
    result := Map("report", "display-fix", "store", store, "date", dateOrRange, "status", "error",
                  "output_path", "", "row_count", 0, "duration_ms", 0, "error", "")
    ; 2026-12-06: 3634x2002 is not a mode Windows offers (only presets + the current window size). Bravo pulls are
    ; UIA (no fixed coordinates) and fail only when the screen is too SMALL, so use the nearest preset above it:
    ; 3840x2160 physical = 1920x1080 at 200%.
    W := 3840, H := 2160
    before := DfCurrent()
    LogMessage("  [display-fix] current mode " . before)
    modes := DfModes()
    LogMessage("  [display-fix] modes offered: " . modes)
    if (before = W . "x" . H) {
        res := "already-correct"
    } else {
        dm := Buffer(220, 0)
        NumPut("UShort", 220, dm, 68)                                      ; dmSize
        if !DllCall("EnumDisplaySettingsW", "Ptr", 0, "Int", -1, "Ptr", dm) ; ENUM_CURRENT_SETTINGS
            return Fail(result, started, "EnumDisplaySettings failed")
        NumPut("UInt", 0x00180000, dm, 72)                                 ; dmFields = DM_PELSWIDTH|DM_PELSHEIGHT
        NumPut("UInt", W, dm, 172), NumPut("UInt", H, dm, 176)             ; dmPelsWidth / dmPelsHeight
        test := DllCall("ChangeDisplaySettingsExW", "Ptr", 0, "Ptr", dm, "Ptr", 0, "UInt", 0x2, "Ptr", 0, "Int")  ; CDS_TEST
        LogMessage("  [display-fix] CDS_TEST rc=" . test)
        rc := DllCall("ChangeDisplaySettingsExW", "Ptr", 0, "Ptr", dm, "Ptr", 0, "UInt", 0x1, "Ptr", 0, "Int")    ; CDS_UPDATEREGISTRY
        LogMessage("  [display-fix] ChangeDisplaySettingsEx rc=" . rc . " (0 = applied)")
        Sleep(6000)                       ; let Parallels resize its window to the new guest mode
        res := (rc = 0) ? "applied" : "rc=" . rc
    }
    after := DfCurrent()
    LogMessage("  [display-fix] mode now " . after)
    out := outputDir . "\" . FormatTime(, "yyyy-MM-dd") . "_display-fix.csv"
    try FileDelete(out)
    FileAppend("before,after,result,modes`n" . before . "," . after . "," . res . "," . StrReplace(modes, " ", ";") . "`n", out)
    result["output_path"] := out, result["row_count"] := 1
    result["duration_ms"] := A_TickCount - started
    if (after = W . "x" . H) {
        result["status"] := "success"
    } else {
        result["error"] := "screen is " . after . ", wanted " . W . "x" . H . " (" . res . ")"
    }
    return result
}

DfCurrent() {
    dm := Buffer(220, 0)
    NumPut("UShort", 220, dm, 68)
    if !DllCall("EnumDisplaySettingsW", "Ptr", 0, "Int", -1, "Ptr", dm)
        return "unknown"
    return NumGet(dm, 172, "UInt") . "x" . NumGet(dm, 176, "UInt")
}

DfModes() {
    seen := Map(), list := ""
    i := 0
    Loop 400 {
        dm := Buffer(220, 0)
        NumPut("UShort", 220, dm, 68)
        if !DllCall("EnumDisplaySettingsW", "Ptr", 0, "UInt", i, "Ptr", dm)
            break
        k := NumGet(dm, 172, "UInt") . "x" . NumGet(dm, 176, "UInt")
        if !seen.Has(k) {
            seen[k] := 1
            list .= (list = "" ? "" : " ") . k
        }
        i += 1
    }
    return list
}
