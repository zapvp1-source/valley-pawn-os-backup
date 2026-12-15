# Store alarm WEEKLY health check (ADT Control since 2026-12-13, weekly since 2026-12-14) — runbook

RULE (Joshua 12/14/26): every email Claude or an automation generates comes FROM Goldilocks <goldilocks@fcfpawn.com>.
Send through the shared helper `bin/goldilocks_mail.py`; never write a new Mail.app / SMTP sender.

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

## Schedule (weekly since 2026-12-14)
launchd fires Monday and Tuesday at 9:00, 9:30, 10:30 AM and 4:00 PM ET. The script runs on Monday, or on Tuesday when
Monday is a US federal holiday (observed); a Tuesday attempt also catches up a Monday that failed technically. Once per
ISO week: `done-YYYY-Www` in this folder makes later attempts exit. The first successful attempt reports (no hold).
The old monthly walk test is gone: a week of normal store traffic covers the doors and motion sensors.
A safe shock sensor ("Safe SHK" / "Safe Door Shock") with no activity in 7 days is a NOTE in the email, not an issue
and not an alert (shock sensors only trip when the safe is bumped).

## Who hears what
- EVERY week: one email to Joshua (jdavis@fcfpawn.com) FROM GOLDILOCKS, sent by `bin/goldilocks_mail.py`.
  Subject "Weekly alarm check - all stores OK" or "Weekly alarm check - N issue(s)". Body: one line per store (OK or
  ISSUE + what), Lexington as "not yet on the ADT login" until ADT adds it. Never a channel, never staff.
- The email REPLACED the one-line Slack DM. That line (Slack DM from the VP OPS bot; iMessage to (804) 930-4221 if
  Slack fails) now only goes out when there are issues AND the email could not be sent.
- The check itself cannot run (after retries + browser fallback, on the 4:00 PM attempt): one row in
  `Life OS/HUMAN_QUEUE.md`, the DM "Couldn't run this week's alarm check, I'm on it." and a Goldilocks email
  "Weekly alarm check - could not run".

## Goldilocks sender (2026-12-14)
- `bin/goldilocks_mail.py` sends through Apple Mail's existing jdavis@fcfpawn.com account (no password of its own).
  Python: `goldilocks_mail.send(to, subject, body, attachments=None, cc=None, task="agent")`; shell: `--to --subject
  --body-file [--attach]`; `--check` shows the From it would use. Ledger: `fleet/state/goldilocks_mail/sent.jsonl`.
- From: `Goldilocks <goldilocks@fcfpawn.com>` as soon as Apple Mail lists goldilocks@fcfpawn.com as a sending address.
  On 12/14 that address did not exist in Google Workspace yet, so it sends as `Goldilocks <jdavis@fcfpawn.com>`
  (inbox shows "Goldilocks"). Switch-over needs no code change: (1) Workspace Admin > Users > Joshua Davis > add
  alternate email (alias) `goldilocks`; (2) Gmail (jdavis@) Settings > Accounts > Send mail as > Add
  goldilocks@fcfpawn.com, name Goldilocks; (3) Mail > Settings > Accounts > jdavis@fcfpawn.com > Email Address: add
  goldilocks@fcfpawn.com. Then `--check` prints from_mode "goldilocks".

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
week (Lexington is expected; until then it shows in `missing_stores` and in the email as "not yet on the ADT login").
If a new store has a sensor type that should be checked but is not named door/motion/safe/shock, extend
`SENSOR_TYPES` / `SENSOR_NAME_RX` in the .py.
