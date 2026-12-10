# Store time corrections through Slack — HR rules (set 2026-12-08)

Owner: Human Resources project. The Slack listener that carries these out is a fleet build (FLEET_INTAKE row 2026-12-08).
Joshua's ask (12/8): stores ask Claude in Slack to fix missed clock-ins and clock-outs in Gusto.

## How Claude edits time
- Gusto connector (API), native time tracking. Token has timesheet write access (verified 12/8). No browser, no Gusto sign-in needed.
- Tools: list_time_records (read the day first) -> record_time (on_existing=add for a missing punch/shift, update + shift_id to fix a wrong time).
- Breaks cannot be edited through the connector. Break fixes go to Preston in Gusto (reply tells the store that).

## Who can ask
- A store manager, for hourly staff at their own store.
- Any hourly employee, for their own time.
- Preston, Joshua, Hillary, for anyone hourly.
- Never: Davis family records, salaried staff (Sandi Cole, Chadd McClintic, Benjie Moore, Walker Tapley), or anyone at another store.

## What the request must have
Employee name, date, and the correct clock-in and/or clock-out time. If any is missing, ask once in the thread.

## Employee confirmation (wage-and-hour protection)
- Adding a missing punch or missing shift on a manager's request: make the edit, then tag the employee in the thread to confirm the times.
- Any edit that LOWERS recorded hours or moves an existing punch: the employee must confirm in the thread first. No confirmation, no edit.
  Reason: federal law requires accurate records of all hours worked, and cutting an employee's recorded time without their agreement is the classic off-the-clock claim.

## Limits
- Current, unpaid pay period only. Anything already paid goes to Joshua (it is a payroll correction, not a time edit).
- No future times. No overlapping shifts: if the fix overlaps an existing shift, update that shift instead of adding one.
- Edits that create overtime are made anyway. Hours worked are paid.
- Never show pay rates, wages or totals in Slack.

## Every edit
- Gusto note on the shift: "Slack request by <name> <date>; confirmed by <employee or pending>".
- Re-read the shift with list_time_records and reply in the thread with the corrected times. Preston still approves the timesheet as usual.
- One line in log.csv here: date, store, employee, shift date, old in/out, new in/out, requested by, confirmed by, Slack link.

## Pattern watch
3 or more corrections for the same employee in 30 days -> one plain note to Preston for a coaching conversation (ROC process). No discipline is issued automatically.
