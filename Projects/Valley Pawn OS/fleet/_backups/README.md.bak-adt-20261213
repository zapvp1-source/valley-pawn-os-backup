# Alarm.com monthly health check — runbook

Native agent `com.valleypawn.alarm-health-check` (built 2026-11-30). Runs without Claude.

## What it checks
For EVERY location in the Alarm.com group "Valley Pawn" (login `valleypawnculpeper`, group admin). New stores added
to the group are picked up automatically; nothing to change here.
1. Every door, motion and safe sensor had activity (open/close/motion/shock) in the last 7 days. Panic buttons,
   smoke/CO/water/temperature devices are out of scope.
2. System status reads "System OK" (no active trouble issues for the location).
3. No low battery, tamper, malfunction, communication loss or bypass on any device.
4. Group notifications "Alarm", "Store open/close problems", "System trouble" exist, are ON and send to
   jdavis@fcfpawn.com and preston@fcfpawn.com.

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
- A: Alarm.com web JSON API (`/web/api/...`, same calls as the website / pyalarmdotcomajax) with a saved session
  (`session.json`, chmod 600; includes the 2FA trusted-device cookie). Expired session -> automatic re-login.
- B (fallback): Playwright on Google Chrome, dedicated profile `~/Library/Application Support/valleypawn/pw-alarm`,
  signs in on the real login page and hands its cookies to the same reader.
- Password: macOS Keychain, service `vp-alarmcom-password`, account `valleypawnculpeper` (saved 2026-12-01 from a
  private System Events dialog popped by Claude; never on disk, never in a log). To replace it, have Claude pop the
  same box (osascript `display dialog ... with hidden answer` -> `security -i add-generic-password -U`). Do NOT rely
  on a Desktop .command file: the nightly desktop-cleanup agent moves loose Desktop files away.
- 2FA for this login is SMS to (804) 930-4221. The script requests the code, reads it from Messages on this Mac
  (needs vp-runner's Full Disk Access, so a first sign-in must run through the agent: write `run_now` here and
  `launchctl kickstart gui/$UID/com.valleypawn.alarm-health-check`), posts it to `verifyTwoFactorCode` and marks the
  Mac trusted. Trusted since 2026-12-01; re-logins keep the trusted-device cookie, so normal months need no code.

## Files / logs
- Logic `bin/alarm-health-check.py`, wrapper `bin/alarm-health-check.sh`, plist `fleet/com.valleypawn.alarm-health-check.plist`
- Status of the last run: `last_run.json` (per store: every sensor + last activity, troubles, notification state)
- Logs: `~/Library/Logs/valleypawn/alarm-health-check.log` (+ `.out.log`, `.err.log`)
- Manual test: `/usr/bin/python3 bin/alarm-health-check.py --force --no-notify --show`
  (`--clear-session` proves the re-login path; `--method browser` forces the fallback)
- Off switch: delete `fleet/state/native_live/alarm-health-check`

## Adding a store
Nothing to do in this agent: add the location to the "Valley Pawn" group in Alarm.com and it is checked next month.
If a new store has a sensor type that should be checked but is not named door/motion/safe/shock, extend
`SENSOR_TYPES` / `SENSOR_NAME_RX` in the .py.
