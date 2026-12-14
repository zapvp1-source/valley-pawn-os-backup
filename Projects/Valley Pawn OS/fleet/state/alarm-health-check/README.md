# Store alarm monthly health check (ADT Control since 2026-12-13) — runbook

Native agent `com.valleypawn.alarm-health-check` (built 2026-11-30). Runs without Claude.

## ADT since 2026-12-13
All 5 Valley Pawn stores moved from Security Team (Alarm.com login `valleypawnculpeper`) to ADT on 2026-12-13. The
check now reads **ADT Control**, ADT's Alarm.com-based portal:
- Site + API: `https://control.adt.com` (Alarm.com's own `/web/api/...` under ADT's name). `www.adtcontrol.com` does
  NOT exist (adtcontrol.com is only ADT's mail domain, e.g. notifications@adtcontrol.com). The login page is
  `https://www.adt.com/control-login` (bot-blocked for scripts); it posts to `control.adt.com/login.asp`, which the
  script calls directly.
- Login `Jdavis@fcfpawn.com` = multi-system login, one "system" per store. Seen 2026-12-13: Culpeper, Harrisonburg,
  Roanoke, Waynesboro. **Lexington is NOT under this login** (reported in `last_run.json` `missing_stores`, never
  alerted). When ADT adds it, it is picked up automatically. Per-system logins (jdavis4200, VAVALLE48, Jdavis4221,
  praslin34220) are not used.
- Device / activity / trouble calls only answer for the selected system, so the script switches system per store
  (`systems/availableSystemItems/<id>/selectSystemOrGroup`, the website's own switcher; read-only otherwise).
- Bald Rock stays with Security Team and is not part of this check.
- Old Alarm.com session kept in `session.json` (unused); ADT session in `session-adt.json`.

## What it checks
For every store system under the ADT login:
1. Every door, motion and safe sensor (contact, motion, and safe shock / "SHK") had activity in the last 7 days.
   ADT names seen: Front Door, Back Door, Storage Door, Safe / Safe Door, Safe SHK / Safe Door Shock, Front Motion
   (L/R), Back Motion, Cash Motion, Safe Motion, Storage Motion. Panic zones, "Panel Camera" and "System" are out
   of scope, as are smoke/CO/water/temperature devices.
2. System OK: no trouble conditions, and the panel does not report a sensor in trouble / issues to clear.
3. No low battery, tamper, malfunction, communication loss or bypass on any device.
(The Security Team group-notification check was dropped: ADT has no group notifications page for this login.)

## Schedule
launchd fires 9:00, 9:30, 10:30 AM and 4:00 PM on days 1-4 of every month. The script runs only on the first Mon-Fri of the
month that is not a US federal holiday (observed), once: `done-YYYY-MM` in this folder makes the later attempts exit.
If an attempt fails technically, the later ones finish the job.

## Monthly walk test (added 2026-11-30)
On the first business day the store managers open and close each door, tap the safe and walk past each motion
sensor (Preston/Joshua tell them; the agent never messages staff). Attempts before 4:00 PM that find a sensor
without 7-day activity HOLD the result (no message, no done-marker). The 4:00 PM attempt is the final one: it
reports anything still failing and writes the done-marker. So a walk test done any time that day clears a quiet
back door or safe sensor before Joshua hears about it.

## Who hears what
- All pass: nothing (silent).
- Something fails: ONE plain-English line to Joshua (Slack DM from the VP OPS bot; iMessage to (804) 930-4221 if
  Slack fails), e.g. "Alarm check: Culpeper Back Door no activity in 7 days; ...". Never a channel, never staff.
- The check itself cannot run (after retries + browser fallback, on the 4:00 PM attempt): one row in
  `Life OS/HUMAN_QUEUE.md` and the DM "Couldn't run this month's alarm check, I'm on it."

## How it gets in
- A: ADT Control / Alarm.com web JSON API (`/web/api/...`, same calls as the website / pyalarmdotcomajax) with a saved
  session (`session-adt.json`, chmod 600; includes the 2FA trusted-device cookie). Expired session -> automatic re-login.
- B (fallback): Playwright on Google Chrome, dedicated profile `~/Library/Application Support/valleypawn/pw-alarm`,
  signs in on the real ADT login page (www.adt.com/control-login) and hands its cookies to the same reader.
- Password: macOS Keychain, service `vp-adtcontrol`, account `Jdavis@fcfpawn.com` (saved 2026-12-13 from a
  private System Events dialog popped by Claude; never on disk, never in a log). To replace it, have Claude pop the
  same box (osascript `display dialog ... with hidden answer` -> `security -i add-generic-password -U`). Do NOT rely
  on a Desktop .command file: the nightly desktop-cleanup agent moves loose Desktop files away.
- 2FA for the ADT login is SMS to (804) 930-4221. The script requests the code, reads it from Messages on this Mac
  (needs vp-runner's Full Disk Access, so a first sign-in must run through the agent: write `--login-only` into
  `run_now` here (or leave it empty for a full no-notify test) and
  `launchctl kickstart gui/$UID/com.valleypawn.alarm-health-check`), posts it to `verifyTwoFactorCode` and marks the
  Mac trusted. ADT login trusted since 2026-12-13; re-logins keep the trusted-device cookie, so normal months need no code.

## Files / logs
- Logic `bin/alarm-health-check.py`, wrapper `bin/alarm-health-check.sh`, plist `fleet/com.valleypawn.alarm-health-check.plist`
- Status of the last run: `last_run.json` (per store: every sensor + last activity, troubles, notification state)
- Logs: `~/Library/Logs/valleypawn/alarm-health-check.log` (+ `.out.log`, `.err.log`)
- Manual test: `/usr/bin/python3 bin/alarm-health-check.py --force --no-notify --show`
  (`--clear-session` proves the re-login path; `--method browser` forces the fallback)
- Off switch: delete `fleet/state/native_live/alarm-health-check`

## Adding a store
Nothing to do in this agent: once ADT adds the store's system to the Jdavis@fcfpawn.com login it is checked next
month (Lexington is expected; until then it shows in `missing_stores`).
If a new store has a sensor type that should be checked but is not named door/motion/safe/shock, extend
`SENSOR_TYPES` / `SENSOR_NAME_RX` in the .py.
