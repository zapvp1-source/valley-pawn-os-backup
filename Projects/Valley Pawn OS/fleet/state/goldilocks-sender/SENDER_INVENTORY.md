# Automated Email Sender Inventory

Date: 2026-12-14
Purpose: Joshua directive 12/14. Internal automated email must come from Goldilocks <goldilocks@fcfpawn.com>. External email Joshua asks for stays from jdavis@fcfpawn.com / zapvp1@me.com.
Scope: anything that sends email without a human clicking Send. Read-only inventory, nothing was changed.

Internal = jdavis@fcfpawn.com, zapvp1@me.com, Preston (preston@fcfpawn.com), any @fcfpawn.com staff or store address.
External = customers, vendors, candidates, landlords, government, anyone else.

Shared sender already built: `Valley Pawn OS/bin/goldilocks_mail.py` (Apple Mail, background). It sends as "Goldilocks <goldilocks@fcfpawn.com>" once Apple Mail lists that address. Until then it sends as "Goldilocks <jdavis@fcfpawn.com>" (Goldilocks display name, jdavis@ address). Repointing a sender means routing it through this helper.

## Native launchd agents (~/Library/LaunchAgents, all loaded per `launchctl list`)

| Name (launchd label) | Path | Method | Current From | Recipients | Schedule | Loaded | Class |
|---|---|---|---|---|---|---|---|
| Weekly Call Review email (com.valleypawn.weekly-call-email) | Valley Pawn OS/bin/call_week_email.sh -> call_week_email.py | Apple Mail AppleScript | jdavis@fcfpawn.com | jdavis@fcfpawn.com | Mon 7, 9, 11, 13, 15:00 (sends once per week) | yes | INTERNAL |
| Monthly scrap closeout approval (com.valleypawn.scrap-closeout-monthly) | Valley Pawn OS/bin/scrap_closeout_monthly.sh -> scrap_closeout_monthly.py | Apple Mail AppleScript | jdavis@fcfpawn.com | jdavis@fcfpawn.com, zapvp1@me.com (Joshua replies POST/HOLD; the reply is read from Apple Mail) | daily 11:05, 13:05, 15:05 (acts from the 10th of the month) | yes | INTERNAL (note: reply-reading logic must still match once From changes) |
| Weekly CEO Brief delivery | Valley Pawn OS/bin/ceo_brief_deliver.sh (no plist of its own; started by a fleet/host_queue job that the cloud "CEO Weekly Brief" task drops) | Apple Mail AppleScript | jdavis@fcfpawn.com | jdavis@fcfpawn.com, zapvp1@me.com | Mondays, after the cloud task (12:15) | runs via host queue | INTERNAL |
| Alarm health check weekly report (com.valleypawn.alarm-health-check) | Valley Pawn OS/bin/alarm-health-check.sh -> alarm-health-check.py | goldilocks_mail.py (Apple Mail) | Goldilocks (already repointed 12/14) | jdavis@fcfpawn.com | Mon and Tue 9:00, 9:30, 10:30, 16:00 | yes | INTERNAL - DONE |
| FFL Guardian vendor license auto-reply (com.valleypawn.ffl-guardian) | Valley Pawn OS/bin/ffl_guardian_run.sh -> ffl_guardian.py | Apple Mail AppleScript | Joshua Davis <jdavis@fcfpawn.com> | retailers/vendors asking for our FFL (cc jdavis@). Other jobs post to Slack, not email | daily 7:15, 16:45 | yes | EXTERNAL - stays jdavis@ |
| Brevo welcome email (com.valleypawn.brevo-welcome) | Valley Pawn OS/bin/brevo_welcome.sh -> brevo_welcome.py | Brevo transactional API (/smtp/email, template 72) | Brevo template sender (hello@thevalleypawn.com) | new customer contacts | daily 10:00 | yes | EXTERNAL - stays |
| eBay "Shop Us Online" Bravo push request (com.valleypawn.ebay-customer-campaign) | Valley Pawn OS/bin/ebay_customer_campaign.sh -> eBay Customer Campaign/bravo_request.py | Brevo transactional API | Joshua Davis - Valley Pawn <hello@thevalleypawn.com>, reply-to jdavis@ | tahoe@bravostoresystems.com (Bravo), cc jdavis@ | 24th of month 9:15 | yes (bravo_request_enabled = false in config.json, so it currently sends nothing) | EXTERNAL - stays |

Checked and NOT email senders: outbox_flush.sh (Slack only), mail_brief.sh (reads Apple Mail, posts Slack DM), chekkit_review_alert.py / chekkit_unanswered.py (Slack), mail_unread.py and icloud_mail_mirror.py (readers), gusto_session_keeper.py (reads sign-in codes from Mail), daily_report.sh pawn (no email).

## Local Cowork scheduled tasks (~/Documents/Claude/Scheduled)

Note: the scheduled-tasks app on this Mac reports no registered local tasks as of 12/14, so none of these run locally now. They are listed for completeness in case one is re-registered.

| Task id | Method | Current From | Recipients | Schedule | Status | Class |
|---|---|---|---|---|---|---|
| pawn-walk | Gmail connector send_message | jdavis@fcfpawn.com | jdavis@fcfpawn.com ("Intake Margin" email) | daily | RETIRED 2026-09-17 (replaced by native daily-report-pawn, which does not email) | INTERNAL (inactive) |
| mail-brief-reply-executor | Gmail connector reply | jdavis@fcfpawn.com | whoever the approved mail-brief item answers (mostly vendors/outside parties) | per frontmatter | not registered | EXTERNAL / MIXED - stays jdavis@ |
| brevo-welcome-new-contacts | Brevo /smtp/email | Brevo template sender | new customers | daily 10:00 | superseded by native com.valleypawn.brevo-welcome | EXTERNAL |
| insurance-renewal-runner, insurance-inbox-watch | Gmail drafts only (create_draft), never send | n/a | brokers | weekly / daily | not registered (cloud copies exist) | drafts, not sends |

## Cloud tasks (Business Continuity/cloud_tasks_export/latest.json, exported 2026-12-12)

| Trigger id | Name | Method | Current From | Recipients | Cron (ET) | Enabled | Class |
|---|---|---|---|---|---|---|---|
| trig_01J21WFoeW4GUr3joWt5kbjB | Morning brief | Gmail connector send | jdavis@fcfpawn.com | jdavis@fcfpawn.com | 0 8 * * 1-5 | yes | INTERNAL |
| trig_01856nWC7RsCas5P5LXqt7Rk | CEO Weekly Brief (Mondays) | drops host-queue job for ceo_brief_deliver.sh; fallback Gmail send_message | jdavis@fcfpawn.com | jdavis@fcfpawn.com, zapvp1@me.com | 15 12 * * 1 | yes | INTERNAL |
| trig_01GkZ6QBudfdPwChEpnemoZj | Academy training brief (Mondays) | Gmail connector send | jdavis@fcfpawn.com | jdavis@fcfpawn.com (Preston gets a Slack DM, not email) | 47 9 * * 1 | yes | INTERNAL |
| trig_01777ArCrd5jGbBji8cQryda | Daily STR deal scan | Gmail connector send_message | jdavis@fcfpawn.com | zapvp1@me.com | 17 7 * * * | yes | INTERNAL |
| trig_01Fgi1Qv4rrosDWJNPGo7TWx | Policy Day runner (monthly policy update) | Gmail connector send | jdavis@fcfpawn.com | jdavis@fcfpawn.com | 41 8 * * * | yes | INTERNAL |
| trig_011ZkC74ykeSgaE4eeY86mrq | New-hire training Monday brief | Gmail connector send | jdavis@fcfpawn.com | jdavis@fcfpawn.com | 32 9 * * 1 | no | INTERNAL (disabled) |
| trig_01WiASc2qGnnSeBM83KJXpqd | Monthly Policy Update - Preston review & approval | Gmail connector send + one thread reply | jdavis@fcfpawn.com (written in Joshua's voice) | preston@fcfpawn.com | 52 7 1,8 * * | no | INTERNAL (disabled; written as Joshua, decide whether it should be Goldilocks) |
| trig_0136egPwYTN937NwRiXBP18T | Nov 4 meeting - Hotel Madison contract watch | Gmail send to Joshua; one follow-up to the hotel | jdavis@fcfpawn.com | jdavis@fcfpawn.com + Hotel Madison contact | 23 * * * * | no (expired) | MIXED (disabled) |
| trig_01U4VTjnsJHbMZyyJuXpHoqF | STR rental-numbers reply tracker | Gmail reply in existing agent threads only (follow-ups go by iMessage) | jdavis@fcfpawn.com | listing agents | 23 13,19 * * * | yes | EXTERNAL - stays jdavis@ |

Cloud tasks checked that do NOT send email (drafts only or explicitly "never send"): Insurance renewal runner, Insurance inbox watch, Insurance coverage audit, Locality tax reply monitor, Follow up with Lotts (draft), Guideline profit sharing (draft), Bald Rock Facebook post queue, Watch: Steadily reply, Amazon Business API reply check, Hiring inbox watch and NRF watch (read Gmail, report to Slack). Most other "send_message" hits in the export are Slack, not email. "Goldilocks" mentions in Preston assistant / sentinel tasks are the Slack assistant, not email.

## Other

| Name | Path | Method | Current From | Recipients | Schedule | Class |
|---|---|---|---|---|---|---|
| Valley Building Supply invoice request (one-off) | Taxes 2026/_send_vbs.applescript | Apple Mail AppleScript (opens visible message) | zapvp1@me.com | vendor (valleybuildingsupply.com) | none, run by hand | EXTERNAL - not automated |
| Brevo campaign test proofs (one-off scripts) | Valley Pawn OS/bin/sat5_brevo.py, roanoke_open_today_brevo.py, roanoke_wed_brevo.py | Brevo sendTest | campaign sender (hello@thevalleypawn.com) | jdavis@fcfpawn.com | no launchd agent | INTERNAL proof of a customer campaign - leave as is |
| Brevo marketing campaigns (customer email) | seasonal_campaigns.py, deal_of_week_pick.py, email_test_loop.py, email_reactivation.py, forfeiture_winback_brevo.py, gold_silver_monthly.py, ebay_customer_campaign.sh and similar | Brevo campaign API | hello@thevalleypawn.com | customer lists | various | EXTERNAL - out of scope |

## Summary

Counts (real automated senders, excluding drafts-only and non-senders):
- Native launchd: 7 (4 internal incl. 1 already on Goldilocks, 3 external)
- Local Cowork: 3 (1 internal retired, 1 external/mixed, 1 external superseded); none registered now
- Cloud: 9 (7 internal of which 5 enabled, 1 mixed disabled, 1 external)
- Other: 3 groups (1 internal proof, 2 external)

By class: INTERNAL 12 (8 active and not yet on Goldilocks, 1 already done, 3 disabled/retired); EXTERNAL 7; MIXED 2.

## Internal senders to repoint to Goldilocks (active)

1. Weekly Call Review email - Apple Mail AppleScript - Valley Pawn OS/bin/call_week_email.py
2. Monthly scrap closeout approval - Apple Mail AppleScript - Valley Pawn OS/bin/scrap_closeout_monthly.py (keep the POST/HOLD reply reader working)
3. Weekly CEO Brief delivery - Apple Mail AppleScript - Valley Pawn OS/bin/ceo_brief_deliver.sh (and the Gmail fallback in cloud trig_01856nWC7RsCas5P5LXqt7Rk)
4. Morning brief - Gmail connector - cloud trig_01J21WFoeW4GUr3joWt5kbjB
5. Academy training brief - Gmail connector - cloud trig_01GkZ6QBudfdPwChEpnemoZj
6. Daily STR deal scan - Gmail connector - cloud trig_01777ArCrd5jGbBji8cQryda
7. Policy Day runner - Gmail connector - cloud trig_01Fgi1Qv4rrosDWJNPGo7TWx

Already done: Alarm health check (alarm-health-check.py, via goldilocks_mail.py).
Disabled/retired internal (repoint if re-enabled): New-hire training Monday brief (trig_011ZkC74ykeSgaE4eeY86mrq), Monthly Policy Update to Preston (trig_01WiASc2qGnnSeBM83KJXpqd), pawn-walk.

Note for cloud tasks: the Gmail connector sends as jdavis@fcfpawn.com. Moving them to Goldilocks means either a Gmail "Send mail as" goldilocks@ alias the connector can use, or having them drop a job for the Mac to send through goldilocks_mail.py.

Stay from jdavis@ (external): FFL Guardian vendor replies, STR rental-numbers tracker replies, mail-brief-reply-executor. Brevo sends stay on hello@thevalleypawn.com.

## Update 2026-12-15 (Security Agent): Gmail check of jdavis@ Sent, last 14 days, internal recipients

- Display name "Goldilocks" but address still jdavis@fcfpawn.com (helper works; Gmail Send-mail-as for goldilocks@ not set yet, so Google keeps the jdavis@ address): Weekly alarm check (12/14), Real Estate Weekly (12/14 x2, bin/real_estate_weekly.py, already on goldilocks_mail.py - not in the 12/14 inventory, add as INTERNAL - DONE).
- Still "Joshua Davis" jdavis@: Gold closeout [GC-2026-11-W] / [GC-2026-11-done] (scrap_closeout_monthly.py), Weekly Call Review (call_week_email.py), Training brief (cloud trig_01GkZ6QBudfdPwChEpnemoZj), Daily STR deals to zapvp1@ (cloud trig_01777ArCrd5jGbBji8cQryda), Morning Brief (cloud trig_01J21WFoeW4GUr3joWt5kbjB).
- Not in the inventory, one-off Claude sessions (no schedule found): "St. Augustine/Vilano listings that mention STR" to zapvp1@ (12/8); "Your Vortex login" and "Vortex comment sheet" to Preston (12/2, written as Joshua). Brevo test proofs show as "Valley Pawn" <jdavis@> (12/1) - campaign proofs, leave as is.
- Mac Mail 12/15: all accounts enabled, Outbox 0 (the 12/14 Outbox problem in FLEET_INTAKE row 69 has cleared - 12/14 emails were delivered).
