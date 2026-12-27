#!/usr/bin/env python3
"""catchup.py [--render] — run any critical native job whose scheduled time passed while the Mac was off.

WHY (2026-10-04): the Mac was down Sat 12:11 -> Sun 13:03 and again Sun 15:36 -> 17:05. launchd does not
run a StartCalendarInterval job that came due while the machine was powered off, so the Sunday 16:30
Monday pull, the Sunday daily reports, backups, Oura and health capture were all silently skipped.
This runs at load (boot/login) and every 15 minutes: for each job below, if its slot has passed today,
we are still inside its useful window, there is no evidence it ran since the slot, and it is not
running now, it kickstarts the job's own launchd agent. The job itself still does all its own checks
(completeness gates, de-duplication, publish guard) — this only makes sure it gets its turn.
Evidence = a receipt (fleet/receipts/<task>.jsonl) or the job's own output file, never a run record.
"""
import datetime as dt
import glob
import json
import os
import subprocess
import sys

HOME = os.path.expanduser("~")
OS_DIR = os.path.join(HOME, "Documents/Claude/Projects/Valley Pawn OS")
BRAVO = os.path.join(HOME, "Documents/Claude/Projects/Bravo Data Extraction")
REC = os.path.join(OS_DIR, "fleet/receipts")
LOG = os.path.join(HOME, "Library/Logs/valleypawn/catchup.log")
now = dt.datetime.now()
today = now.date()


def receipt_since(task, since):
    p = os.path.join(REC, task + ".jsonl")
    try:
        for line in open(p):
            r = json.loads(line)
            if r.get("ok", True) and dt.datetime.fromisoformat(r["ts"][:19]) >= since:
                return True
    except (OSError, ValueError, KeyError):
        pass
    return False


def _comms_posted(pub):
    """comms_engine logs its own posts (no vp_slack receipt): comms-engine/runs/<today>.log '<pub>: POSTED'."""
    try:
        return ("%s: POSTED" % pub) in open(os.path.join(OS_DIR, "comms-engine/runs/%s.log" % dt.date.today().isoformat())).read()
    except OSError:
        return False


def receipt_note_since(task, since, marker):
    p = os.path.join(REC, task + ".jsonl")
    try:
        for line in open(p):
            r = json.loads(line)
            if r.get("ok", True) and marker in r.get("note", "") and dt.datetime.fromisoformat(r["ts"][:19]) >= since:
                return True
    except (OSError, ValueError, KeyError):
        pass
    return False


def file_since(pattern, since):
    return any(dt.datetime.fromtimestamp(os.path.getmtime(p)) >= since for p in glob.glob(pattern))


def running(pattern):
    return subprocess.run(["pgrep", "-f", pattern], capture_output=True).returncode == 0


def LOGF(agent):
    return os.path.join(HOME, "Library/Logs/valleypawn/%s.log" % agent)


def at(h, m, day=None):
    return dt.datetime.combine(day or today, dt.time(h, m))


# (label, script-pattern-for-pgrep, slot datetime or None if not due today, window-end, evidence fn)
wd = today.weekday()  # Mon=0 .. Sun=6
sunday = today - dt.timedelta(days=(wd + 1) % 7)   # most recent Sunday (today if Sunday)
JOBS = []
# Monday pull: due Sun 16:30, still useful until Mon 07:30 (the 08:00/08:45 reports read it)
mp_slot = at(16, 30, sunday)
if (wd == 6 and now >= mp_slot) or (wd == 0 and now < at(7, 30)):
    cert_dates = [sunday.isoformat(), today.isoformat()]
    JOBS.append(("com.valleypawn.monday-pull", "monday_pull.sh", mp_slot, at(7, 30, sunday + dt.timedelta(days=1)),
                 lambda s: any(os.path.exists(os.path.join(BRAVO, "logs", "_monday_pull_status_%s.txt" % d)) for d in cert_dates)))
# daily morning reports (they decide themselves whether yesterday needs a post)
# 2026-12-26 (fleet intake): nothing is owed when yesterday was a Sunday or a full-closure holiday
# (fleet/store_closed_days.json) — the scripts exit without posting, so the post-receipt check would re-fire them all day.
def _closed_yesterday():
    y = today - dt.timedelta(days=1)
    if y.weekday() == 6:
        return True
    try:
        return y.isoformat() in json.load(open(os.path.join(OS_DIR, "fleet/store_closed_days.json"))).get("closed", [])
    except (OSError, ValueError):
        return False
for label, task, h, m in [] if _closed_yesterday() else [("com.valleypawn.daily-report-pawn", "daily-report-pawn", 7, 15),
                          ("com.valleypawn.daily-report-sold", "daily-report-sold", 7, 45),
                          ("com.valleypawn.daily-report-discount", "daily-report-discount", 8, 25)]:
    JOBS.append((label, "daily_report.sh " + task.split("-")[-1], at(h, m), at(20, 0),
                 (lambda t: lambda s: receipt_since(t, s) or file_since(LOGF(t), s))(task)))
for label, task, h, m in [("com.valleypawn.backup-health", "backup-health-watchdog", 7, 0),
                          ("com.valleypawn.oura-import-check", "oura-daily-import", 8, 30),
                          ("com.valleypawn.health-episode", "health-episode-capture", 9, 15)]:
    JOBS.append((label, task.replace("-watchdog", "").replace("-capture", ""), at(h, m), at(22, 0),
                 (lambda t: lambda s: receipt_since(t, s) or file_since(LOGF(t), s))(task)))
# 2026-12-26 (fleet intake): the Mac was down 08:38-13:05 and both of these missed their slot with nothing to re-fire them.
# loan-reminders-send guards itself (sends only before 09:45 and only from last night's post-close list, one text per
# phone per kind per day), so a kick inside 09:15-09:45 can never send late or twice. brevo-welcome marks each contact
# WELCOMED as it sends and looks back 4 days, so a later kick is safe. Evidence = each job's own log written since its slot.
JOBS.append(("com.valleypawn.loan-reminders-send", "loan_reminders_send.py", at(9, 15), at(9, 45),
             lambda s: file_since(LOGF("loan-reminders-send"), s)))
JOBS.append(("com.valleypawn.brevo-welcome", "brevo_welcome.py", at(10, 0), at(22, 0),
             lambda s: file_since(LOGF("brevo-welcome-new-contacts"), s)))
JOBS.append(("com.valleypawn.funds-verification", "funds_verification.py", at(18, 30), at(23, 30),
             lambda s: os.path.exists(os.path.join(HOME, "Documents/Claude/Projects/Daily Funds Verification/%s Funds Verification.md" % today))
             or file_since(LOGF("daily-funds-verification"), s)))
if wd == 6:   # Sunday — forfeited-loan win-back list build (feeds Tuesday email + Thursday texts); added 2026-10-05
    JOBS.append(("com.valleypawn.forfeiture-winback", "forfeiture_winback_weekly.sh", at(12, 30), at(23, 0),
                 lambda s: os.path.isdir(os.path.join(HOME, "Documents/Claude/Projects/Email Refinement/forfeiture_winback/runs", today.isoformat()))))
# Weekly Mac maintenance (Sun 04:45). Added 2026-10-06: the Mac was off Sun 10/4, the run was skipped
# and nothing would have run it until 10/11 (fleet-doctor flagged mac_maintenance.log quiet). Unlike the
# same-day jobs above, this one stays useful all week, so the window is the rest of the week. Evidence =
# its own log written since the slot. It only thins TM local snapshots, deletes age-gated temp files and
# DMs Joshua one health line — nothing customer-facing.
mm_slot = at(4, 45, sunday)
JOBS.append(("com.valleypawn.mac-maintenance", "mac_weekly_maintenance.py", mm_slot, at(23, 0, sunday + dt.timedelta(days=6)),
             lambda s: file_since(LOGF("mac_maintenance"), s)))
if wd == 0:   # Monday
    JOBS.append(("com.valleypawn.monday-compile", "monday_compile.py", at(8, 45), at(14, 0),
                 lambda s: receipt_since("monday-bravo-combined-compile", s) or file_since(LOGF("monday-compile"), s)))
    JOBS.append(("com.valleypawn.loan-layaway-dms", "loan_layaway_dms.py", at(9, 0), at(14, 0),
                 lambda s: receipt_since("weekly-loan-layaway-manager-dms", s) or file_since(LOGF("weekly-loan-layaway-manager-dms"), s)))
    # weekly canvases + layaway yield (native 2026-10-06); each run is re-run safe (same content = no-op)
    # loan canvas RETIRED 2026-10-14 (Joshua: the 75-day loan review goes away)
    for label, kind, task, h, m in [("com.valleypawn.layaway-canvas", "layaway", "weekly-layaway-review-canvas-refresh", 9, 22),
                                    ("com.valleypawn.employee-canvas", "employee", "weekly-employee-perf-canvas-refresh", 9, 24),
                                    ("com.valleypawn.aged-canvas", "aged", "weekly-aged-inventory-canvas-refresh", 9, 26),
                                    ("com.valleypawn.store-canvas", "store", "weekly-store-perf-canvas-refresh", 9, 28)]:
        JOBS.append((label, "weekly_canvases.py " + kind, at(h, m), at(14, 0),
                     (lambda t: lambda s: receipt_since(t, s) or file_since(LOGF(t), s))(task)))
    # 2026-11-02: the two Monday #store-performance / FFL posts were never caught up or retried (both held 11/2)
    JOBS.append(("com.valleypawn.store-kpis-weekly", "store_kpis_weekly.py", at(8, 45), at(14, 0),
                 lambda s: receipt_since("weekly-store-kpis", s) or receipt_since("monday-store-rankings", s)))
    JOBS.append(("com.valleypawn.nics-weekly-mtd", "nics_weekly_mtd.py", at(9, 30), at(14, 0),
                 lambda s: receipt_since("nics-weekly-mtd-ranking", s)))
    JOBS.append(("com.valleypawn.layaway-yield-weekly", "layaway_yield_weekly.py", at(11, 15), at(16, 0),
                 lambda s: receipt_since("layaway-yield-weekly", s) or file_since(LOGF("layaway-yield-weekly"), s)))

# Mac-first wave 1 (2026-10-08): native replacements of Cowork tasks. Each agent is DORMANT until
# fleet/state/native_live/<task> exists (bin/vp_live.sh), so kickstarting a dormant one is a silent no-op.
# Evidence = a receipt under the task's own name (vp_slack writes it) or the job's own state/output.
CU = os.path.join(OS_DIR, "fleet/state/chekkit_unanswered")
if wd != 6:   # Mon-Sat
    yday = today - dt.timedelta(days=1)
    JOBS.append(("com.valleypawn.chekkit-unanswered-alert", "chekkit_unanswered.py morning", at(8, 0), at(12, 0),
                 lambda s: receipt_since("chekkit-unanswered-alert", s) or os.path.exists(os.path.join(CU, "morning-%s.json" % yday))))
    JOBS.append(("com.valleypawn.chekkit-unanswered-eod", "chekkit_unanswered.py eod", at(19, 0), at(23, 0),
                 lambda s: receipt_since("chekkit-unanswered-eod-followup", s) or os.path.exists(os.path.join(CU, "eod-%s.json" % today))))
    JOBS.append(("com.valleypawn.daily-audit-digest", "daily_audit_send.py", at(9, 40), at(18, 0),
                 lambda s: receipt_since("daily-store-audit-digest", s) or file_since(os.path.join(OS_DIR, "daily-audit", "*.sent"), s)))
SHOP_RES = os.path.join(HOME, "Documents/Claude/Projects/Website/analytics/data/shop/result.json")
for h, until in ((7, at(14, 50)), (15, at(23, 0))):
    JOBS.append(("com.valleypawn.shop-refresh", "shop_refresh.py", at(h, 0), until,
                 lambda s: file_since(SHOP_RES, s)))
if wd == 0:   # Monday deal-of-the-week prompt (useful until the 11:00 reminder) and reminder (until the noon cutoff)
    JOBS.append(("com.valleypawn.deal-of-week-prompt", "deal_of_week_monday.py prompt", at(8, 10), at(11, 0),
                 lambda s: receipt_since("vp-deal-of-week-monday-prompt", s) or file_since(LOGF("vp-deal-of-week-monday-prompt"), s)))
    JOBS.append(("com.valleypawn.deal-of-week-reminder", "deal_of_week_monday.py reminder", at(11, 0), at(11, 50),
                 lambda s: receipt_since("vp-deal-of-week-monday-reminder", s) or file_since(LOGF("vp-deal-of-week-monday-reminder"), s)))

# Mac-first wave 2 (2026-10-14): weekly native replacements, DORMANT until fleet/state/native_live/<task> exists.
# Evidence = a receipt under the task name or the agent's own log written since the slot (the dormant gate
# exits before writing either, so a dormant agent is simply re-kicked as a silent no-op).
W2 = [(1, "com.valleypawn.staff-video-prompt", "staff_video_prompt.py", "vp-staff-video-prompt", (9, 10), (13, 0)),
      (3, "com.valleypawn.thursday-email-watchdog", "thursday_email_watchdog.py", "vp-thursday-email-watchdog", (10, 30), (14, 0)),
      (4, "com.valleypawn.publer-friday", "publer_friday.py", "vp-publer-analytics-friday", (16, 0), (23, 0)),
      (6, "com.valleypawn.health-weekly-digest", "health_weekly_digest.py", "health-weekly-digest", (9, 0), (21, 0)),
      (0, "com.valleypawn.website-health-audit", "website_health_audit.py", "weekly-website-health-audit", (5, 15), (14, 0)),
      (0, "com.valleypawn.model-audit-weekly", "model_audit_weekly.py", "scheduled-task-model-audit-weekly", (5, 0), (23, 0))]
for _wd, _label, _pat, _task, (_h, _m), (_eh, _em) in W2:
    if wd == _wd:
        JOBS.append((_label, _pat, at(_h, _m), at(_eh, _em),
                     (lambda t: lambda s: receipt_since(t, s) or file_since(LOGF(t), s))(_task)))

# 2026-10-14 (native cloudcover + eBay audit): DORMANT until fleet/state/native_live/<task> exists, same evidence rule.
# cloudcover's own cutoff is 13:25 (it never posts a stale "10:00 AM" snapshot later), so the window ends there.
if wd != 6:   # Mon-Sat
    JOBS.append(("com.valleypawn.cloudcover-check", "cloudcover_check.py", at(10, 25), at(13, 20),
                 lambda s: receipt_since("daily-cloudcover-check", s) or file_since(LOGF("daily-cloudcover-check"), s)))
if wd == 0:   # Monday
    JOBS.append(("com.valleypawn.ebay-channel-audit", "ebay_channel_audit.py", at(11, 45), at(18, 0),
                 lambda s: receipt_since("ebay-weekly-channel-audit", s) or file_since(LOGF("ebay-weekly-channel-audit"), s)))

# 2026-10-18 (native registered agent check): DORMANT until fleet/state/native_live/northwest-registered-agent-daily-check
# exists. Daily 08:49; useful until 12:00 (the SMS relay only watches Messages 08:35-09:40, so a late kick that needs
# a code just writes one ledger row). Evidence = receipt under the task name or the agent's own log.
JOBS.append(("com.valleypawn.northwest-check", "northwest_check.py", at(8, 49), at(12, 0),
             lambda s: receipt_since("northwest-registered-agent-daily-check", s) or file_since(LOGF("northwest-registered-agent-daily-check"), s)))

# 2026-10-18 (native clock-in check): DORMANT until fleet/state/native_live/daily-clockin-check exists. Mon-Sat 10:15;
# useful until 12:30 (the script itself refuses to post a "10:15 AM" snapshot after 12:30 ET and writes one ledger row
# instead, so a later kick is a silent no-op). Evidence = receipt under the task name or the agent's own log.
if wd != 6:   # Mon-Sat
    JOBS.append(("com.valleypawn.clockin-check", "clockin_check.py", at(10, 15), at(12, 30),
                 lambda s: receipt_since("daily-clockin-check", s) or file_since(LOGF("daily-clockin-check"), s)))

# 2026-10-18 (native dress code check): DORMANT until fleet/state/native_live/daily-dress-code-check exists.
# Mon-Sat 10:30; useful until 14:25 (the script's own cutoff is 14:30 - it never posts a stale check later).
# Evidence = receipt under the task name or the agent's own log.
if wd != 6:   # Mon-Sat
    JOBS.append(("com.valleypawn.dress-code-check", "dress_code_check.py", at(10, 30), at(14, 25),
                 lambda s: receipt_since("daily-dress-code-check", s) or file_since(LOGF("daily-dress-code-check"), s)))

# 2026-10-14 (jewelry nightly native): DORMANT until fleet/state/native_live/jewelry-onhand-nightly-pull (resp. -catchup)
# exists. Nightly Mon-Sat 20:30, useful until 23:30 (the morning catch-up covers the rest of the freeze window);
# catch-up Tue-Sun 07:45, never starts a pull after 09:30. Evidence = receipt under the task name or its own log.
if wd != 6:   # Mon-Sat
    JOBS.append(("com.valleypawn.jewelry-nightly", "jewelry_nightly.py nightly", at(20, 30), at(23, 30),
                 lambda s: receipt_since("jewelry-onhand-nightly-pull", s) or file_since(LOGF("jewelry-onhand-nightly-pull"), s)))
if wd != 0:   # Tue-Sun
    JOBS.append(("com.valleypawn.jewelry-catchup", "jewelry_nightly.py catchup", at(7, 45), at(9, 30),
                 lambda s: receipt_since("jewelry-onhand-catchup", s) or file_since(LOGF("jewelry-onhand-catchup"), s)))


# Mac-first wave 3 (2026-10-19): native replacements of the MONTHLY Cowork tasks, DORMANT until
# fleet/state/native_live/<task> exists. (day-of-month, label, pgrep pattern, task, slot, window end). Evidence = a
# receipt under the task name or the agent's own log written since the slot. Each job re-checks its own
# "already posted / already sent" markers, so a re-kick is always safe.
W3 = [(1, "com.valleypawn.monthly-analytics-report", "monthly_analytics_report.py", "monthly-analytics-report", (1, 45), (6, 45)),
      (1, "com.valleypawn.monthly-employee-rankings", "monthly_employee_rankings.py", "monthly-employee-sales-rankings", (2, 0), (12, 0)),
      (1, "com.valleypawn.scrap-rankings-monthly", "scrap_rankings_monthly.py", "monthly-scrap-rankings", (4, 30), (7, 0)),
      (1, "com.valleypawn.eom-gl-export", "eom_gl_export.py", "eom-bravo-gl-export", (6, 0), (16, 0)),
      (1, "com.valleypawn.monthly-analytics-watchdog", "monthly_analytics_watchdog.py", "monthly-analytics-watchdog", (7, 0), (12, 0)),
      (1, "com.valleypawn.sales-tax-monthly", "sales_tax_monthly.py", "sales-tax-monthly-update", (8, 0), (17, 0)),
      (1, "com.valleypawn.ebay-ratings-sweep", "ebay_ratings_post.py", "monthly-ebay-ratings-sweep", (10, 0), (17, 0)),
      (1, "com.valleypawn.bonus-close-pull", "bonus_close_pull.py", "bonus-month-close-pull", (11, 30), (17, 30)),
      (2, "com.valleypawn.eom-gl-watchdog", "eom_gl_watchdog.py", "eom-bravo-gl-export-watchdog", (8, 0), (12, 0)),
      (2, "com.valleypawn.loan-layaway-outcomes", "loan_layaway_outcomes.py", "monthly-loan-layaway-outcomes", (10, 30), (17, 0)),
      (3, "com.valleypawn.bravo-user-audit", "bravo_user_audit.py", "monthly-bravo-user-audit", (10, 0), (17, 0)),
      (20, "com.valleypawn.mobilepawn-app-social", "monthly_post.py", "mobilepawn-app-social-monthly", (9, 10), (17, 0))]
for _dom, _label, _pat, _task, (_h, _m), (_eh, _em) in W3:
    if today.day == _dom:
        JOBS.append((_label, _pat, at(_h, _m), at(_eh, _em),
                     (lambda t: lambda s: receipt_since(t, s) or file_since(LOGF(t), s))(_task)))
# Wave 3 second pass (2026-10-20): same rule — the agent's day, evidence = receipt or the agent's own log since the slot.
W3B = [(1, "com.valleypawn.hr-policy-sync", "hr_policy_sync_monthly.py", "vp-hr-policy-monthly-sync", (8, 35), (14, 0)),
       (1, "com.valleypawn.entity-compliance", "entity_compliance_monthly.py", "entity-compliance-check", (9, 0), (17, 0)),
       (1, "com.valleypawn.eom-recap", "monthly_eom_recap.py", "monthly-eom-recap", (10, 30), (17, 30)),
       (3, "com.valleypawn.new-customer-report", "vp_new_customer_report.py", "vp-new-customer-report", (7, 0), (17, 0)),
       (3, "com.valleypawn.comms-drift-monthly", "comms_drift_monthly.py", "vp-comms-drift-monthly-check", (8, 0), (14, 0)),
       (3, "com.valleypawn.ceo-monthly-scorecard", "ceo_monthly_scorecard.py", "ceo-monthly-scorecard", (12, 0), (18, 0)),
       (10, "com.valleypawn.bonus-month-close", "bonus_month_close.py", "bonus-month-close", (9, 0), (17, 0)),
       (16, "com.valleypawn.gun-audit-monthly", "gun_audit_monthly.py", "monthly-gun-audit-report", (2, 30), (14, 0))]
for _dom, _label, _pat, _task, (_h, _m), (_eh, _em) in W3B:
    if today.day == _dom:
        JOBS.append((_label, _pat, at(_h, _m), at(_eh, _em),
                     (lambda t: lambda s: receipt_since(t, s) or file_since(LOGF(t), s))(_task)))
# 2026-11-04: the 19:20 texting scorecard DM simply never ran on 11/3 (no log line) and nothing caught it up
JOBS.append(("com.valleypawn.texting-scorecard", "texting_scorecard.py", at(19, 20), at(23, 30),
             lambda s: receipt_since("texting-scorecard", s)))
if today.day in (1, 2, 3):   # MobilePawn participation fires 1st-3rd 09:15 and posts once (POSTED.txt)
    JOBS.append(("com.valleypawn.mobilepawn-participation", "mobilepawn_participation.py", at(9, 15), at(17, 0),
                 lambda s: receipt_since("monthly-mobilepawn-participation", s) or file_since(LOGF("monthly-mobilepawn-participation"), s)))


# 2026-12-03 MONTH-END CARRY-OVER. On 12/1 iCloud left the Bravo files as placeholders and the Bravo watcher was down
# 06:30-17:56, so every month-end pull failed on the 1st; the retry loop below only covers the job's own day, so the
# November FFL final ranking, gold scrap rankings, Monthly Business Update (and the CEO scorecard that needs it) sat
# unposted for days. Days 2-7: any month-end publication with no receipt since the 1st is re-kicked (45-min gap, via
# RETRY below), 09:00-16:30 only (clear of the 06:30-08:15 and evening Bravo corridors). Each job keeps its own
# completeness gate + duplicate guard, so a kick either posts complete data once or holds again.
MONTH_START = dt.datetime.combine(today.replace(day=1), dt.time(0, 0))
CARRY = [(1, "com.valleypawn.nics-monthly", "nics_monthly.py", "nics-monthly-ranking"),
         (1, "com.valleypawn.scrap-rankings-monthly", "scrap_rankings_monthly.py", "monthly-scrap-rankings"),
         (1, "com.valleypawn.monthly-analytics-report", "monthly_analytics_report.py", "monthly-analytics-report"),
         (1, "com.valleypawn.monthly-employee-rankings", "monthly_employee_rankings.py", "monthly-employee-sales-rankings"),
         (1, "com.valleypawn.sales-tax-monthly", "sales_tax_monthly.py", "sales-tax-monthly-update"),
         (3, "com.valleypawn.ceo-monthly-scorecard", "ceo_monthly_scorecard.py", "ceo-monthly-scorecard")]
_carry_labels = {j[0] for j in JOBS}
_CARRY_TASK = {l: t for _d, l, _p, t in CARRY}
for _dom, _label, _pat, _task in CARRY:
    if _dom < today.day <= 7 and _label not in _carry_labels:
        JOBS.append((_label, _pat, at(9, 0), at(16, 30),
                     (lambda t: lambda s: receipt_since(t, MONTH_START))(_task)))
# The Monthly Business Update needs the prestage sidecar (30 window files). Its launcher only runs on the last day of
# the month, so a short sidecar was never finished afterwards. Days 2-7, while the update is still unposted, resume the
# runner for the prior month (resumable: complete windows are skipped; own 3-h lock), at most once per 45 min.
PRESTAGE_KICK = 2 <= today.day <= 7 and at(9, 0) <= now <= at(22, 0) and not receipt_since("monthly-analytics-report", MONTH_START)


# ---------------------------------------------------------------------------------------------------------------
# 2026-11-01 SAME-DAY RETRY LOOP (Joshua: "we need ALL reports to be completed ... a failed or errored report gets
# fixed as soon as it can, not put off till next day"). The JOBS above treat "the agent wrote its log" as done, so a
# run that HELD (incomplete data, a failed pull, an API refusal) was never retried until its next schedule. For the
# publishing jobs below, done = the PUBLICATION evidence only (receipt / sent marker); a held run is re-kicked every
# RETRY_GAP_MIN minutes until RETRY_UNTIL. Every job keeps its own completeness gate and duplicate guard, so a
# re-kick either posts complete data once or holds again — it can never double-post or post partial numbers.
RETRY_GAP_MIN = 45
RETRY_STATE = os.path.join(OS_DIR, "fleet/state/catchup_retry.json")
BONUS_OUT = os.path.join(HOME, "Documents/Claude/Projects/Bonus Program/out")
_prev = (today.replace(day=1) - dt.timedelta(days=1)).strftime("%Y-%m")
RETRY = {
    "com.valleypawn.daily-report-pawn": (lambda s: receipt_since("daily-report-pawn", s), at(21, 0)),
    "com.valleypawn.daily-report-sold": (lambda s: receipt_since("daily-report-sold", s), at(21, 0)),
    "com.valleypawn.daily-report-discount": (lambda s: receipt_since("daily-report-discount", s), at(21, 0)),
    "com.valleypawn.funds-verification": (lambda s: receipt_since("daily-funds-verification", s), at(23, 30)),
    "com.valleypawn.monthly-analytics-report": (lambda s: receipt_since("monthly-analytics-report", s), at(22, 0)),
    "com.valleypawn.nics-monthly": (lambda s: receipt_since("nics-monthly-ranking", s), at(22, 0)),
    "com.valleypawn.monthly-employee-rankings": (lambda s: receipt_since("monthly-employee-sales-rankings", s), at(22, 0)),
    "com.valleypawn.scrap-rankings-monthly": (lambda s: receipt_since("monthly-scrap-rankings", s), at(22, 0)),
    "com.valleypawn.sales-tax-monthly": (lambda s: receipt_since("sales-tax-monthly-update", s), at(22, 0)),
    "com.valleypawn.ebay-ratings-sweep": (lambda s: receipt_since("monthly-ebay-ratings-sweep", s), at(22, 0)),
    "com.valleypawn.bonus-close-pull": (lambda s: os.path.exists(os.path.join(BONUS_OUT, _prev, "slack_targets.txt")), at(22, 0)),
    "com.valleypawn.loan-layaway-outcomes": (lambda s: os.path.exists(os.path.join(OS_DIR, "loan-layaway-outcomes", _prev + ".sent")), at(22, 0)),
    "com.valleypawn.mobilepawn-participation": (lambda s: os.path.exists(os.path.join(HOME, "Documents/Claude/Projects/MobilePawn Participation/out", _prev, "POSTED.txt")), at(22, 0)),
    "com.valleypawn.new-customer-report": (lambda s: receipt_since("vp-new-customer-report", s), at(22, 0)),
    "com.valleypawn.ceo-monthly-scorecard": (lambda s: receipt_since("ceo-monthly-scorecard", s), at(22, 0)),
    "com.valleypawn.bonus-month-close": (lambda s: os.path.exists(os.path.join(BONUS_OUT, _prev, "close.json")), at(22, 0)),
    "com.valleypawn.gun-audit-monthly": (lambda s: receipt_since("monthly-gun-audit-report", s), at(22, 0)),
    # 2026-11-04: browser checks whose 10:2x launch timed out two days running — done = the post itself
    "com.valleypawn.cloudcover-check": (lambda s: receipt_since("daily-cloudcover-check", s), at(13, 20)),
    "com.valleypawn.dress-code-check": (lambda s: receipt_since("daily-dress-code-check", s), at(14, 25)),
    # Monday weekly reports (2026-11-02): done = the post itself, retried until 18:00
    "com.valleypawn.monday-compile": (lambda s: _comms_posted("employee-performance")
                                      and (receipt_since("monday-store-rankings", s) or receipt_since("weekly-store-kpis", s)), at(18, 0)),
    "com.valleypawn.store-kpis-weekly": (lambda s: receipt_since("weekly-store-kpis", s) or receipt_since("monday-store-rankings", s), at(18, 0)),
    "com.valleypawn.nics-weekly-mtd": (lambda s: receipt_since("nics-weekly-mtd-ranking", s), at(18, 0)),
    "com.valleypawn.employee-canvas": (lambda s: receipt_since("weekly-employee-perf-canvas-refresh", s), at(18, 0)),
    "com.valleypawn.store-canvas": (lambda s: receipt_since("weekly-store-perf-canvas-refresh", s), at(18, 0)),
}


# 2026-12-07 (Joshua: "we need this fixed"): the three Monday call-review jobs were never in this list, so when the
# 02:30 review died after grading (Drive-sync lock day), nothing re-kicked it and the Preston brief + the Weekly Call
# Review email silently never went out. done = the PUBLICATION artifact only, never the log: review_status.json is
# written as the review's last step, the Preston PDF by the brief, _emailed.json by the email. All three are
# rerun-safe (cached grades, own locks, "already delivered" guards). Retried every RETRY_GAP_MIN until the evening.
if wd == 0:   # Monday
    _CW = os.path.join(HOME, "Documents/Claude/Projects/Call Analysis", "week_%s" % (today - dt.timedelta(days=7)).isoformat())
    _cw_review = lambda s: os.path.exists(os.path.join(_CW, "review_status.json"))
    _cw_preston = lambda s: bool(glob.glob(os.path.join(_CW, "Preston_Phone_Brief_*.pdf")))
    _cw_email = lambda s: os.path.exists(os.path.join(_CW, "_emailed.json"))
    JOBS.append(("com.valleypawn.call-week-review", "call_week_grade.py", at(2, 30), at(20, 0), _cw_review))
    JOBS.append(("com.valleypawn.preston-phone-week", "preston_phone_week.py", at(6, 0), at(20, 30), _cw_preston))
    JOBS.append(("com.valleypawn.weekly-call-email", "call_week_email.py", at(7, 0), at(21, 0), _cw_email))
    RETRY["com.valleypawn.call-week-review"] = (_cw_review, at(20, 0))
    RETRY["com.valleypawn.preston-phone-week"] = (_cw_preston, at(20, 30))
    RETRY["com.valleypawn.weekly-call-email"] = (_cw_email, at(21, 0))


def _retry_state():
    try:
        return json.load(open(RETRY_STATE))
    except (OSError, ValueError):
        return {}


def main():
    render = "--render" in sys.argv
    uid = os.getuid()
    fired = []
    rs = _retry_state()
    for label, pat, slot, until, done in JOBS:
        retry = RETRY.get(label)
        if retry:   # same-day retry: publication evidence only, longer window, at most one kick per RETRY_GAP_MIN
            done, until = retry[0], max(until, retry[1])
        # 2026-12-06: on carry-over days (2-7) a month-end job is done once it has posted ANY time since the 1st.
        # The same-day retry check above only looks at today, so it re-ran nics-monthly on 12/5 and 12/6 and the
        # November FFL ranking posted twice more. Carry-over jobs always use the since-the-1st check.
        if label in _CARRY_TASK and today.day > 1:
            done = (lambda t: lambda s: receipt_since(t, MONTH_START))(_CARRY_TASK[label])
            last = rs.get(label)
            if last and (now - dt.datetime.fromisoformat(last)).total_seconds() < RETRY_GAP_MIN * 60:
                continue
        if not (slot <= now <= until):
            continue
        if done(slot) or running(pat):
            continue
        if not os.path.exists(os.path.join(HOME, "Library/LaunchAgents", label + ".plist")):
            continue
        fired.append(label)
        if retry:
            rs[label] = now.isoformat(timespec="seconds")
        if not render:
            subprocess.run(["launchctl", "kickstart", "gui/%d/%s" % (uid, label)], capture_output=True)
    if not render and rs != _retry_state():
        try:
            os.makedirs(os.path.dirname(RETRY_STATE), exist_ok=True)
            json.dump(rs, open(RETRY_STATE + ".tmp", "w"), indent=1)
            os.replace(RETRY_STATE + ".tmp", RETRY_STATE)
        except OSError:
            pass
    if PRESTAGE_KICK and not running("monthly_prestage_runner.py"):
        last = rs.get("prestage-carry")
        if not last or (now - dt.datetime.fromisoformat(last)).total_seconds() >= RETRY_GAP_MIN * 60:
            fired.append("monthly-prestage-resume(%s)" % _prev)
            if not render:
                rs["prestage-carry"] = now.isoformat(timespec="seconds")
                try:
                    json.dump(rs, open(RETRY_STATE + ".tmp", "w"), indent=1); os.replace(RETRY_STATE + ".tmp", RETRY_STATE)
                except OSError:
                    pass
                subprocess.Popen(["/usr/bin/python3", os.path.join(OS_DIR, "bin/monthly_prestage_runner.py"), "--report-month", _prev],
                                 cwd=os.path.join(OS_DIR, "bin"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                 start_new_session=True)
    line = "%s %s %s" % (now.strftime("%Y-%m-%d %H:%M"), "WOULD FIRE" if render else "fired", ", ".join(fired) or "nothing due")
    print(line)
    if not render and fired:
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        open(LOG, "a").write(line + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
