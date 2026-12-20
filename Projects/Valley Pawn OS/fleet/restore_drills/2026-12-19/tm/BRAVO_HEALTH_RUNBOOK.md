# Bravo Data Extraction — Unified Health & Self-Heal Runbook

**Owner:** Joshua Davis · **Created:** 2026-06-17 · **Status:** Phase 1 live (gate + watchdog), Phase 2 backlog (handler conversions)

This is the single source of truth for **how Valley Pawn gets data out of Bravo reliably, and how it heals itself when Bravo breaks** — with no human intervention except the one genuinely-manual case (dead guest agent / login lockout), which is escalated by a single Slack DM.

Read this alongside `KNOWN_ISSUES.md` (the confirmed root-cause log). This runbook is the *operating* layer; KNOWN_ISSUES is the *diagnosis* layer.

---

## 0. RULE - never touch Bravo blind. Check for contention FIRST, every time. (set 2026-08-10)

**Why this exists:** on 2026-08-10, a manual jewelry-reconciliation pull collided with the
scheduled daily-items-to-price run during the Monday-morning task cluster. Bravo runs one
shared login (FREE1) across every automation and hard-locks it per module - the collision
surfaced on screen as: Cannot switch stores: FREE1 is busy with Inventory. The session had
already misread an earlier stall that morning as a UI/inv-select bug when it was actually this
same contention. Both the manual pull and the scheduled task ended up half-stuck. Joshua's
instruction: never operate Bravo - manually, via a dropped trigger, or via computer-use - without
checking first, and if there's a conflict, STOP and tell him rather than pushing through.

**This is a live check, not a static timetable.** A hardcoded list of "safe hours" would go
stale the same way the dead scheduled-task debris did (see task-hygiene-sweep). Check the actual
state every time instead:

1. **Is anything already running?** ls triggers/claimed/ - anything sitting there (not yet in
   processed/ or results/) means Bravo is currently in use. Do not drop a second trigger or
   open a computer-use session on top of it.
2. **Is a scheduled Bravo task about to fire?** Check mcp__scheduled-tasks__list_scheduled_tasks
   (or grep -rl 'Bravo Data Extraction' ~/Documents/Claude/Scheduled/*/SKILL.md for the full
   Bravo-touching set) for anything enabled with a nextRunAt within the next ~20 minutes, or
   that just fired in the last ~20 minutes and may still be mid-run/mid-retry. Monday mornings
   (roughly 5:30-9:00 AM ET) are the densest cluster - treat that whole window as high-risk by
   default, not just a specific minute.
3. **If either check is unclear or positive: STOP. Do not retry through it.** A 'FREE1 is busy'
   dialog, an unexplained inv-select hang, or a trigger that won't get claimed are the SIGNAL, not
   noise to route around. Dismiss any dialog cleanly, leave Bravo on whatever screen it's on (don't
   force it back to Dashboard mid another task's run), and send Joshua one plain-language line:
   what collided, and that you're holding until it clears.
4. **Only proceed once both checks are clear**, or Joshua explicitly says to go anyway.

This applies to every manual/on-demand Bravo touch: ad-hoc triggers, computer-use sessions,
backfills, probes, and diagnostic pulls. Scheduled tasks already run through the Health Gate
(below) and single-flight trigger claiming, which handles contention BETWEEN scheduled tasks -
this rule is specifically about a human/session-initiated action stepping on that traffic.

**Retiming candidate, not yet applied:** the 8-9 AM window is genuinely overloaded (items-to-price,
monday-bravo-postcheck, vp-dashboard-refresh, plus the tail of the 5:30 AM Monday cluster all land
here). Sundays are viable for any Bravo pull that doesn't need same-day freshness - every store is
closed Sunday, so Bravo sits idle all day. Candidates for a Sunday or off-peak move: weekly/monthly
analytics and ranking tasks that summarize a period rather than 'yesterday.' This has NOT been
executed - bring a specific move-list to Joshua before touching any cron expression.

---

## 1. The two ways data leaves Bravo (and which one wins)

| Path | What it is | Used by | Reliability |
|---|---|---|---|
| **Headless pipeline** (canonical) | `bravo_watcher.ahk` watches `triggers/`, runs an AHK report handler per cell, writes a CSV to `output/` + a `results/<id>.result.json`. No screenshots, no Parallels grant. | ~20 scheduled tasks: funds verification, items-to-price, intake margin, loan/layaway, aged inventory, employee sales, monthly analytics, Monday combined run, **chekkit** | High **when Bravo is on a Dashboard**; cascades to 0 when Bravo is wedged or off-Dashboard |
| **Computer-use Monday run** (fallback) | `monday-bravo-combined-run` SKILL drives Bravo by screenshots/clicks in one granted Parallels session | Monday combined review only | Reliable but needs a Parallels grant + a present operator; heavy |

**Rule:** the headless pipeline is the canonical path. The computer-use run is the *fallback of last resort* — used only when the pipeline gate cannot recover Bravo and Joshua is DM'd.

The single thing that makes the pipeline reliable: **Bravo must be on a verified store Dashboard before any trigger is dropped.** That is the entire job of the Health Gate.

---

## 2. The Health Gate — one entrypoint, full recovery ladder

**Script:** `bravo_health_gate.sh` (project root). Additive — it only *invokes* existing hardened primitives, edits none of them.

**Run it (detached) before any pull, then poll the status file:**
```bash
nohup bash "/Users/joshuadavis/Documents/Claude/Projects/Bravo Data Extraction/bravo_health_gate.sh" CUL >/dev/null 2>&1 &
# poll: cat logs/_health_gate_status.txt  ->  "PASS <code>" | "FAIL <reason>" | "RUNNING"
# add --smoke to also run a 1-cell aged-inventory pull as a live proof
```

**The ladder (each rung self-heals before escalating):**

| Rung | Check | Auto-recovery | Covers failure mode |
|---|---|---|---|
| 1 | VM running? (`prlctl list … status`) | `prlctl start`; wait 40s | VM stopped |
| 2 | Guest agent alive? (`prlctl exec echo READY` within 20s) | bounded `prlctl restart`; wait 60s; re-check → else **FAIL guest-agent-dead** | Parallels guest agent dead (the 06-10 hang — `prlctl exec` times out forever) |
| 3 | Bravo running + responsive? (`tasklist` Status ≠ "Not Responding") | not running → `_relaunch_bravo_and_watcher.ps1`; hung → kill (only acceptable kill) + relaunch; then `_run_nudge_session1.ps1` to wake black render / un-minimize | Bravo off; Bravo "(Not Responding)"; black-window render; minimized |
| 4 | On a verified Dashboard? (`_recover_to_dashboard.ahk` → "OK <code>") | up to 2 attempts (login-attempt cap to prevent lockout) | Select-Store screen; login bounce / auto-lock; cascade-wedged nav |
| 5 (`--smoke`) | 1-cell `aged-inventory-summary` pull succeeds | n/a (proof step) | Confirms the pipeline actually produces data end-to-end |

**Output:** `logs/_health_gate_status.txt` (`PASS`/`FAIL <reason>`), full trace in `logs/_health_gate.log`. Exit 0 = healthy, 1 = needs Joshua.

**Proven live 2026-06-17:** drove Bravo from the Select-Store screen → CUL Dashboard (defeating a login bounce) → smoke success (16 rows, real CSV).

### Two implementation gotchas (already handled — don't re-introduce)
- **AHK launch is fire-and-forget.** `prlctl exec … AutoHotkey64.exe script.ahk` returns in seconds while the script keeps running. The gate **launches then polls the result file** (~120s) — it does NOT read the result immediately.
- **AHK writes result files with a UTF-8 BOM.** `OK CUL` is really `﻿OK CUL`. The gate strips the BOM (`tr -d '\357\273\277'`) before matching. Any new code that reads `_recover_result.txt` must do the same.

---

## 3. The Watchdog — proactive, scheduled, self-contained

**Task:** `bravo-health-watchdog` — runs **5 AM and 5 PM daily** (before the morning pipeline batch + Monday combined run; before the 6 PM funds run).

- **Silent on success.** Runs the gate; if `PASS`, does nothing.
- **Guards against active runs.** If `triggers/claimed` is non-empty or a result landed in the last 6 min, it waits/exits so it never steals Bravo's foreground mid-run.
- **One notification path.** On `FAIL`, sends exactly one Slack DM to Joshua (`U03BB52MDSA`) with the reason and the specific manual fix. Mirrors `funds-verification-watchdog` / `monthly-analytics-watchdog`. Never posts to public channels, never loops logins.

---

### 3b. Native Bravo self-heal (added 2026-11-11)
`_watchdog.ps1` now calls `_bravo_selfheal.ps1` every 2 minutes inside Windows Session 1. It relaunches
a dead Bravo (starting ClickOnce's `dfsvc.exe` first — required since the 11/10/2026 Patch Tuesday
update) and recycles a Bravo that has been windowless 8+ minutes. It needs nothing from the Mac, Parallels
grants, or computer-use, and it yields to the Mac health gate while that holds its lock. Log:
`logs/_selfheal.log`; outage diagnostics: `logs/_selfheal_diag.txt` + `.png`. See KNOWN_ISSUES 2026-11-11.

## 4. Failure-mode → solution matrix (the "account for all failures" table)

| # | Symptom in `result.json` / logs | Root cause | Automated solution | Manual? |
|---|---|---|---|---|
| 1 | every cell `error`, Bravo "(Not Responding)" | CS-toggle hang on a closing/journal report (see KNOWN_ISSUES) | **Phase 2:** remove CS toggle from the 8 remaining handlers (EndOfMonth already done); gate relaunches a hung Bravo | no |
| 2 | later cells `EnsureStore failed` / `BackToDashboard` | cascade after a wedge | gate recovers to Dashboard before the run; **SHIPPED 2026-08-31:** watcher now also auto-recovers between cells (calls `EnsureBravoDashboard` on any non-login EnsureStore failure) + fail-fast (trips after 2 consecutive non-login failures). See `KNOWN_ISSUES.md` 2026-08-31 entry. | no |
| 3 | `Bravo window not found/ready within 30s` | foreground stolen (console `prlctl exec` during a run) / window not foregrounded | gate nudge (maximize/activate); **operating rule:** never run console `prlctl exec` while a run is active | no |
| 4 | `ClickByName: … not found` (e.g. Custom Reports) | handler-specific nav fragility | **Phase 2/4:** harden that handler; retry from clean Dashboard | no (usually) |
| 4b | cell `status=success` but `row_count: 0` / header-only CSV | **CONFIRMED handler defect** — `chekkit-inactives` grid-walk writes the header then captures 0 rows (verified 2026-06-17 across all 5 stores AND on the historical 2026-05-30 set). Recurred on `chekkit-invites` 2026-08-30 (CUL/LEX/WAY reported success/0-rows and the CSVs never landed in `output/`). | **PARTIALLY SHIPPED 2026-08-31:** `ChekkitInvites.ahk` now reports `status:"error"` on 0 rows instead of false success (see `KNOWN_ISSUES.md`). Still open: the underlying grid-walk row-capture bug itself is unrepaired, and `ChekkitInactivesV2.ahk` (a separate handler) has NOT received the same 0-row guard yet — do that next if it recurs. | no |
| 5 | `prlctl exec` hangs; `status=running` but `IP=-` | Parallels **guest agent dead** | gate Rung 2 bounded VM restart → if still dead, **DM Joshua** | **yes** |
| 6 | Bravo at "Select a store" screen | not logged into a store | gate Rung 4 `_recover_to_dashboard.ahk` | no |
| 7 | login screen reappears after submit | login bounce / auto-lock | recover handles it; **capped at 2 attempts** to avoid account lockout | escalate if capped |
| 8 | black window, UIA finds no "Reports" | freshly-relaunched render not painted | gate nudge (WinRestore+Activate+Maximize) | no |
| 9 | ROA End-of-Month never produces CSV in 240s | heaviest store/date-range export exceeds timeout | **Phase 4:** longer local-write window + confirm export-OK click | no |

**Hard rules (never broken):** killing/restarting Bravo is triage only, never "the fix"; never hammer logins (lockout risk); recovery primitives run via `--current-user` GUI exec, Bravo+watcher relaunch via the Session-1 scheduled-task trick.

---

## 5. Roadmap

- **Phase 1 — DONE (2026-06-17):** `bravo_health_gate.sh` + `bravo-health-watchdog`. Proactive recovery now wraps the day.
- **Phase 2 — backlog (Joshua-approved 2026-06-15):** convert the 8 CS-toggle handlers (DepositsAndPaidOuts, DisbursementJournal, EndOfDay, EndOfDayConsolidated, GeneralException, InterStoreCashTransfer, LargeCashTransactions, Transfers, SafeRegisterJournal) to the EndOfMonth gold standard — one at a time, backup + single-cell smoke each.
- **Phase 3:** wire the gate as an inline preflight into each pipeline scheduled task; add watcher fail-fast (abort store after 2 EnsureStore failures) + auto-recover between cells + fail-loud DM on >25% cell errors.
- **Phase 4:** ROA End-of-Month residual timeout; per-handler nav hardening (e.g. chekkit-inactives "Custom Reports").

---

## 6. Scheduled-task hygiene sweep log (fleet-wide, not Bravo-specific — logged here per the sweep task's own instruction)

Monthly automated sweep of the full Cowork scheduled-task list (all 159 tasks fleet-wide, not
just Bravo-touching ones). See the `task-hygiene-sweep` scheduled task for the classification
rules (LIVE / AUTO-DELETE CANDIDATE / REVIEW CANDIDATE). This exists because on 2026-08-10 the
list had accumulated 37 dead/debris tasks nobody had cleaned up.

- **2026-09-01 — first run under the new monthly sweep.** 159 tasks total: 148 enabled/live
  (untouched), 1 future one-time (untouched), 0 auto-deleted this cycle (nothing met the
  conservative bar: disabled 60+ days AND stale AND an obvious throwaway-name marker), 8
  disabled-too-recently-to-judge (<30 days, left alone), 3 flagged as REVIEW CANDIDATEs pending
  Joshua's confirmation before next month's sweep:
  1. `weekly-social-media-content` — disabled ~145 days; looks superseded by the current
     vp-content-batch / Publer content stack, but not deleted without confirmation.
  2. `wordpress-token-keepalive` — disabled 33 days; unclear if any live WordPress-publishing
     task still depends on it.
  3. `jewelry-count-reconciliation` — never ran; looks superseded by the live 4-layer jewelry
     count stack (`jewelry-onhand-nightly-pull` + compare/catchup/watchdog), but flagged rather
     than removed since it never got a chance to prove itself dead.
  Joshua notified via one plain-language Slack DM (D03BHQH5VGT); no jargon, no task IDs in that
  message per Rule 16 — this file is the technical record.

- **2026-10-01 — second monthly sweep.** 220 tasks total: 120 enabled/live (untouched). 0
  auto-deleted this cycle — nothing met the conservative bar (disabled 60+ days, stale, AND an
  obvious throwaway-name marker). ~82 disabled-too-recently-to-judge or future one-time
  (<30 days / fireAt pending, left alone). 18 flagged as REVIEW CANDIDATEs pending Joshua's
  confirmation before next month's sweep:
  1. `amazon-return` — disabled ~170 days; possibly superseded by the `amazon-returns` skill.
  2. `dismiss-employee` — disabled ~170 days; its own description says superseded by
     `offboard-employee`, kept only for rollback — likely safe to delete.
  3. `weekly-social-media-content` — disabled ~175 days (carried over from last sweep, still
     unconfirmed); looks superseded by the vp-content-batch pipeline.
  4. `wordpress-token-keepalive` — disabled ~63 days (carried over); unclear if any live
     WordPress task still depends on it.
  5. `weekly-website-kpi-artifact-refresh` — disabled ~59 days; its own note says not to
     re-enable and to delete after 2026-12-01 if unneeded — not due yet.
  6. `preston-ebay-feedback-watch` — disabled ~36 days; its own description says superseded,
     kept disabled not deleted — likely safe, needs confirmation.
  7. `monthly-bonus-qualifiers` — disabled ~52 days; explicit rollback hold, due after two
     clean cycles (Oct + Nov 2026) — not due yet.
  8. `monthly-bonus-payout` — disabled ~50 days; same rollback-hold note — not due yet.
  9. `jewelry-onhand-nightly-compare` — disabled ~48 days; real jewelry-variance workflow,
     possibly superseded by `jewelry-count-reconciliation` — confirm which is current.
  10. `jewelry-count-reconciliation` — no run history on record (carried over, still never
      proven dead or alive); flagged again.
  11. `bald-rock-payout-verification-sep1` — one-time task, fired ~30 days ago; completed —
      likely safe to delete now.
  12. `interview-schedule-monday-dm` — one-time task, fired ~38 days ago; completed — likely
      safe to delete.
  13. `store-mail-archive-sweep` — disabled ~38 days; exists as a workaround for broken Mail
      Rules, may still be needed — confirm.
  14. `ffl-mtd-ranking-verify-20260824` — disabled ~38 days; date-stamped one-off pattern but
      short of the 60-day safe-delete bar — likely safe next month if still stale.
  15. `monthly-cloudcover-music-refresh` — disabled ~30 days (right at the boundary); confirm
      before any action.
  16. `icloud-forward-verify-check` — one-time task, fired ~35 days ago; completed — likely
      safe to delete.
  17. `brevo-stage-next-quarter` — no run history on record; flagged due to missing data, not
      confirmed dead.
  18. `monthly-we-buy-gold-silver-email` — disabled exactly at the 30-day boundary; looks like
      a real recurring monthly campaign with no retired/superseded language — don't assume
      dead, confirm it's intentionally paused.
  Joshua notified via one plain-language Slack DM (D03BHQH5VGT); no jargon, no task IDs in that
  message per Rule 16 — this file is the technical record.

- **2026-11-01 — third monthly sweep.** 236 tasks total: 63 enabled/live (untouched). Note on
  population shift: most of the ~18 REVIEW CANDIDATEs flagged on 2026-10-01 (amazon-return,
  dismiss-employee, the bonus rollback holds, etc.) are no longer present in this list at all —
  consistent with them having been resolved/cleaned up over the past month per last sweep's
  "pending confirmation before next sweep" instruction, and with the broader migration of
  long-lived recurring automations off this cloud trigger list onto native launchd agents
  (see enterprise-map / BUSINESS_OS.md LIVE-STATE notes). The remaining ~171 disabled-but-recent
  tasks are now dominated by short-lived one-shot "reminder" check-ins that sessions
  self-schedule as follow-ups (fire once, then sit disabled with ended_reason run_once_fired) —
  this is expected churn, not debris, and none of it is 30+ days stale yet.
  - 2 AUTO-DELETE CANDIDATEs found (disabled 60+ days, stale, name contains the literal
    throwaway marker "autofix"): `vp-ai-visibility-autofix` (trig_01RnL93Y6URsJE1aJYxQKsZt,
    last ran 2026-08-21, 72 days stale) and `vp-ai-search-autofix`
    (trig_01QMmNVXRHix4svQ1ZsA9BUD, last ran 2026-08-17, 76 days stale). Both were companions
    to the vp-ai-search/visibility health-check pair and their own prompt text documented them
    as a dead end (GA4/Facebook/Sheets-write access permanently unreachable from the cloud
    sandbox) with a standing recommendation to move the mechanism to a native/local task instead.
  - `vp-ai-visibility-autofix` was deleted successfully this run.
  - `vp-ai-search-autofix` could **not** be deleted — the delete action was blocked twice by
    this unattended run's own permission check (not a tool error, a policy gate on deleting
    scheduled tasks without someone present to approve it). Logged to FAILURE_LEDGER.md
    (2026-11-01 13:41 ET) as NEEDS_HUMAN — Joshua (or an attended session) needs to delete
    trig_01QMmNVXRHix4svQ1ZsA9BUD himself, or next month's sweep should be run attended.
  - 0 REVIEW CANDIDATEs this cycle — no other disabled task cleared the 30-day staleness floor.
  Joshua notified via one plain-language Slack DM (D03BHQH5VGT); no jargon, no task IDs in that
  message per Rule 16 — this file is the technical record. The one blocked delete was left out
  of that DM per the FAILURE POLICY v3 override (routed to FAILURE_LEDGER.md instead, for
  fleet-guardian to pick up).

- **2026-12-01 — monthly sweep.** 364 scheduled tasks total: 70 enabled/live (untouched, no
  matter what else was true about them), 294 disabled (235 of those disabled <30 days — not
  candidates, not listed).
  - 0 AUTO-DELETE CANDIDATES. The auto-delete tier requires both 60+ days stale AND a clear
    throwaway marker in the name. The single most-stale disabled task on the whole account is
    only 54 days old, so the 60-day floor was never crossed this cycle regardless of markers.
    No `delete_trigger` calls were made.
  - 59 REVIEW CANDIDATES (disabled 30-59 days, none carrying an obvious throwaway marker) —
    not deleted, listed below for confirmation before any future sweep acts on them. A
    sub-cluster of ~24 shares disable timestamps clustered on 2026-10-07/08/09, 10-13/14/15,
    and 10-21 — consistent with the known Cowork-to-native-launchd migration (disabling the
    cloud copy once a Mac Studio launchd agent took over), most likely intentional rather than
    abandoned, but each still needs its native replacement confirmed before deletion. Marked
    "(migration-cluster)" below.
  - Two standouts called out to Joshua as likely safe to remove now even though under the
    60-day bar: `⭐ RUN NOW ONCE — Monday Bravo cell gap-fill` (trig_01MoiwXW76pFej73eT1G2zPV,
    42 days stale — name itself signals a completed one-off) and `Nov 4 meeting – Hotel
    Madison contract watch` (trig_0136egPwYTN937NwRiXBP18T, 39 days stale — the watched event
    has already passed).
  - One ambiguous item, left alone, not auto-classified either way: `Follow up: July TPA +
    Guideline docs` (trig_01HMFwYTwRssvcP7yqtFyR3H) — past-due one-shot (run_once_at
    2026-10-08), disabled, but with no last_run record and an empty ended_reason, so it's
    unclear whether it ever fired, was cancelled, or is simply broken. Needs a human check on
    whether the TPA/Guideline documents it was chasing were ever actually resolved.

  Full review-candidate list (id | days stale | name | guess):
  1. trig_019hXx7ZqvgVMEBnnnuUV3Uy | 54 | Chekkit instant answers — daily success/friction check | might still be wanted dormant
  2. trig_01TkmNGjoAY1bk9uoS7vtFNq | 54 | Chekkit unanswered eod followup | might still be wanted dormant
  3. trig_01A1RaJ978tg6rAawAVq5xDS | 53 | Vp deal of week monday reminder | (migration-cluster)
  4. trig_01DnPExs2fxYo5nrXh2WfKMq | 53 | Vp deal of week monday prompt | (migration-cluster)
  5. trig_0153NrUPEY4Ks41yNjzgEFjT | 53 | NRF RISE Up approval watch | might still be wanted dormant (note: Academy task says Brilliance/RISE Up no longer used — likely safe, confirm)
  6. trig_013pZSiLfkYW3MjrJbWhBtha | 53 | Daily Store Audit digest (cash, intake, sales) | core ops report; might still be wanted dormant
  7. trig_011jrCeDwbE8RcbFP8p45Gas | 53 | Vp thursday email watchdog | might still be wanted dormant
  8. trig_01KAJ8yYRM2see7NB3UJQhRy | 53 | Hiring inbox watch | might still be wanted dormant — active hiring pipeline dependency
  9. trig_01KpsKHMBUSfTZ4hzZSyNJB9 | 53 | Northwest registered agent daily check | compliance-adjacent; might still be wanted dormant
  10. trig_01Dmc694iuSNDUdb5UKpw98s | 53 | Vp website shop nightly | might still be wanted dormant
  11. trig_01JmQFpapytm2YBzm4L4odXv | 53 | Monday bravo postcheck | (migration-cluster)
  12. trig_01LaNukN5az4k7ZdQ3xWcE2f | 53 | Monday bravo combined run | (migration-cluster)
  13. trig_01B9QqCVv6Dc9G8xnVfDhzaE | 53 | Daily dress code check | might still be wanted dormant — HR/ops check
  14. trig_014exmyAWq1GgZNRHU1HonXD | 53 | Chekkit new review alert | customer-facing monitor; might still be wanted dormant
  15. trig_019VgDDaBme57uZmh3jrKz6z | 52 | Marketing ceo briefing weekly | might still be wanted dormant
  16. trig_01WuT7dJKNpnr6n6ThSFdwiT | 52 | Vp publer analytics friday | might still be wanted dormant
  17. trig_01T87bLf7WsfTEAWo9ipkbke | 51 | Bonus — qualifiers + payout close (10th) | payroll-adjacent; confirm bonus workflow isn't silently broken
  18. trig_01EDyLrJ31mUQuyouHrrAUnW | 50 | Health — weekly digest | might still be wanted dormant
  19. trig_01FUHLjsYan5MHnE2ti3Daiw | 49 | Scheduled task model audit weekly | might still be wanted dormant
  20. trig_01F5614Aq5yHzFQ1tePJxwQA | 49 | Vp gusto signature chase | payroll signature compliance; might still be wanted dormant
  21. trig_01VgL8fskbK6owr7XbFUF74V | 49 | Weekly analytics summary | might still be wanted dormant
  22. trig_01XiuHftN4rqVWz3RWQPpk1b | 49 | Weekly website health audit | might still be wanted dormant
  23. trig_01SK1GpYNeXBW4K1VDhgtRM4 | 49 | Ebay weekly channel audit | might still be wanted dormant
  24. trig_01DLBZetJVk3SbdWkjvAdeB2 | 49 | Vp website shop weekly report | might still be wanted dormant
  25. trig_01AyoSGD1m7jNp5a7kNZQems | 48 | Gusto session keeper (every 2h) | infra heartbeat; confirm native-migrated or a real gap
  26. trig_01Rqc9ubJWhXhmQDboLJ4NUu | 48 | Vp staff video prompt | might still be wanted dormant
  27. trig_011ctgLsqBgbMtS9fKsC3f3p | 47 | Gusto signature check (daily) | payroll-adjacent; might still be wanted dormant
  28. trig_01EYXSLfRchsXNh3oWDTNzsP | 47 | Vp website trend daily refresh | might still be wanted dormant
  29. trig_017ef3AnQBKcnqSdKUztYWLA | 47 | Daily cloudcover check | might still be wanted dormant
  30. trig_016fRstAx3ySdNen1QUGaNr3 | 47 | Chekkit unanswered alert | customer-facing monitor; might still be wanted dormant
  31. trig_013aQGcjJYLdEHMMuarXD8HC | 46 | Jewelry onhand catchup | might still be wanted dormant
  32. trig_01VvvttPGf7VTqK6thQhf36m | 46 | Daily Jewelry Counts | compliance-adjacent (inventory); might still be wanted dormant
  33. trig_0185QmePGw5CdydjPMpjjqSr | 45 | Monthly gun audit report | compliance (firearms); verify before touching
  34. trig_01MoiwXW76pFej73eT1G2zPV | 42 | RUN NOW ONCE — Monday Bravo cell gap-fill | looks done/safe — flagged to Joshua as a standout
  35. trig_018He1SGinYgMjvop7i5wc4j | 42 | Monday bravo combined compile | (migration-cluster)
  36. trig_0175s4aamgZUBvpajaR947AE | 41 | MobilePawn app post — schedule next month | might still be wanted dormant
  37. trig_01VhiNbw1SKDAvNYL1ZK5eJT | 41 | Tuesday supply summary | might still be wanted dormant
  38. trig_0144mJb4gXUFpvSpsy8Sc66y | 41 | Daily supply order | check nothing is silently failing to reorder
  39. trig_01HnBYSP9KX7UUGezN5jEK96 | 40 | Monthly Bravo logins vs Gusto roster check (3rd) | (migration-cluster)
  40. trig_019Vz39EpCXyGdydss6cwDiX | 40 | Monthly Loan & Layaway Outcomes | (migration-cluster)
  41. trig_01VX8BfF4x6er3yh2X4Lk5PC | 40 | Entity compliance check (monthly) | compliance; confirm launchd before deletion
  42. trig_016V513wSgD6rxsRZGCF55a1 | 40 | CEO Monthly Scorecard (3rd of the month) | (migration-cluster)
  43. trig_01TPBvdRwk2XPWo7QmtWJvmh | 40 | Bonus — month-close pull + targets draft (1st) | (migration-cluster)
  44. trig_0135CnkAXzKmou87gBG3aKZC | 40 | Month in Review — analytics + marketing channels | (migration-cluster)
  45. trig_019RbHiMJ3njWu5x2qXN4uQr | 40 | Monthly scrap rankings | (migration-cluster)
  46. trig_01EpZ3kMuUcQn9ffYKAeUPcy | 40 | Monthly ebay ratings sweep | (migration-cluster)
  47. trig_01JwaM7zURPB4Le4n2uWaFmb | 40 | Eom bravo gl export watchdog | (migration-cluster)
  48. trig_01XLUh1S4jUpeFv52MWTx572 | 40 | Vp comms drift monthly check | (migration-cluster)
  49. trig_018rDcAJT31gjVbfvtxD1Hm1 | 40 | Monthly new customer report | (migration-cluster)
  50. trig_01ToCwimcusFyjgedcuzvdR2 | 40 | Sales tax monthly update | compliance; confirm launchd before deletion
  51. trig_019k6oTX3YRLYA9LaD2zajH6 | 40 | Vp hr policy monthly sync | (migration-cluster)
  52. trig_01316sgr61gDXPihZyMnWGyk | 40 | Monthly analytics watchdog | (migration-cluster)
  53. trig_01ELsfGJH6ECmhomucX99hKf | 40 | Monthly analytics report | (migration-cluster)
  54. trig_013eUiM3p32rqLmJsjN3Xsgo | 40 | Monthly employee sales rankings (FINAL) | (migration-cluster)
  55. trig_01EpKGukgYQGjQtr9RbWi2Tm | 40 | Monthly MobilePawn participation by store | (migration-cluster)
  56. trig_014PS7pZqihrdybSZZ8q6ZPP | 40 | Asset recovery daily refresh | might still be wanted dormant
  57. trig_0136egPwYTN937NwRiXBP18T | 39 | Nov 4 meeting – Hotel Madison contract watch (hourly cron) | event already passed — flagged to Joshua as a standout
  58. trig_01Xg3KxKu9Bxx9RxaYbL5Pbc | 38 | VSP gun-check fees — stage monthly payments | compliance/payments; might still be wanted dormant
  59. trig_01HMFwYTwRssvcP7yqtFyR3H | 54 | Follow up: July TPA + Guideline docs | ambiguous — no last_run record, empty ended_reason; needs a human check, not auto-classified

  `trig_01BLsDDu31e2Fu8aivFcXh42` "Task hygiene sweep" (this task, LIVE/monthly) was correctly
  left untouched — its own last_run session matches this run.
  Joshua notified via one plain-language Slack DM (D03BHQH5VGT); no jargon, no task IDs in that
  message per Rule 16/Rule 17 — this file is the technical record of exact ids for next month.
