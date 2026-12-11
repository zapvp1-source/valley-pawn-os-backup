# Valley Pawn Business OS

<!-- LIVE-STATE:BEGIN - machine generated, do not hand-edit -->

# LIVE STATE - auto-refreshed 2026-12-10

This block is regenerated daily from the machine itself. It is the ONLY
section of this document guaranteed current. If a hand-written section
below disagrees with this block, THIS BLOCK WINS.

## Scheduled automations

| Metric | Count |
|---|---|
| Task folders on disk | 236 |
| Registered with scheduler | 232 |
| Enabled (will fire) | 2 |
| Registered but disabled | 230 |
| On disk but never registered | 4 |
| Recorded skips, last 7d (3-slot queue wait, NOT a usage cap — see SCHEDULED_TASK_RELIABILITY_PLAN.md) | 1368 |

### Enabled tasks

`northwest-registered-agent-daily-check`, `vp-hiring-pipeline`

### On disk but NOT registered (never fire)

`insurance-claims-follow-up`, `preston-sep16-outbound-calls`, `registry-restore-copy-oneshot-20260916`, `zz-cloudtest-timestamp`

## Native launchd agents (run without Claude)

| Agent | File state | Currently loaded |
|---|---|---|
| `com.valleypawn.aged-canvas.plist` | installed | YES |
| `com.valleypawn.ai-reply-audit.plist` | installed | YES |
| `com.valleypawn.alarm-health-check.plist` | installed | YES |
| `com.valleypawn.analytics-api-pull.plist` | installed | YES |
| `com.valleypawn.ask-vp-capture.plist` | installed | YES |
| `com.valleypawn.ask-vp-verify.plist` | installed | YES |
| `com.valleypawn.ask-vp.plist` | installed | YES |
| `com.valleypawn.asset-recovery.plist` | installed | YES |
| `com.valleypawn.backup-health.plist` | installed | YES |
| `com.valleypawn.birthday-list.plist` | installed | YES |
| `com.valleypawn.blog-announce.plist` | installed | YES |
| `com.valleypawn.bonus-close-pull.plist` | installed | YES |
| `com.valleypawn.bonus-month-close.plist` | installed | YES |
| `com.valleypawn.bonus-pace.plist` | installed | YES |
| `com.valleypawn.books-nightly.plist` | installed | YES |
| `com.valleypawn.bravo-daily-gl.plist` | installed | YES |
| `com.valleypawn.bravo-hang-check.plist` | installed | YES |
| `com.valleypawn.bravo-health-watchdog.plist` | installed | YES |
| `com.valleypawn.bravo-map-oneshot.plist` | installed | YES |
| `com.valleypawn.bravo-relaunch.plist` | installed | YES |
| `com.valleypawn.bravo-user-audit.plist` | installed | YES |
| `com.valleypawn.bravo-vm-window.plist` | installed | YES |
| `com.valleypawn.brevo-attr-sync.plist` | installed | YES |
| `com.valleypawn.brevo-draft-guard.plist` | installed | YES |
| `com.valleypawn.brevo-engaged-v2.plist` | installed | YES |
| `com.valleypawn.brevo-watchdog.plist` | installed | YES |
| `com.valleypawn.brevo-welcome.plist` | installed | YES |
| `com.valleypawn.browser-host.plist` | installed | YES |
| `com.valleypawn.browser-sessions.plist` | installed | YES |
| `com.valleypawn.business-os-refresh.plist` | installed | YES |
| `com.valleypawn.call-week-review.plist` | installed | YES |
| `com.valleypawn.catchup.plist` | installed | YES |
| `com.valleypawn.ceo-monthly-scorecard.plist` | installed | YES |
| `com.valleypawn.ceo-week-pull.plist` | installed | YES |
| `com.valleypawn.chekkit-ai-responder.plist` | installed | YES |
| `com.valleypawn.chekkit-assign-stale.plist` | installed | YES |
| `com.valleypawn.chekkit-customer-tags.plist` | installed | YES |
| `com.valleypawn.chekkit-review-alert.plist` | installed | YES |
| `com.valleypawn.chekkit-review-invites-retry.plist` | installed | YES |
| `com.valleypawn.chekkit-review-invites.plist` | installed | YES |
| `com.valleypawn.chekkit-reviews-owed.plist` | installed | YES |
| `com.valleypawn.chekkit-roster-check.plist` | installed | YES |
| `com.valleypawn.chekkit-unanswered-alert.plist` | installed | YES |
| `com.valleypawn.chekkit-unanswered-eod.plist` | installed | YES |
| `com.valleypawn.chrome-extension-watchdog.plist` | installed | YES |
| `com.valleypawn.chrome-tab-hygiene.plist` | installed | YES |
| `com.valleypawn.claude-keepalive.plist` | installed | YES |
| `com.valleypawn.clockin-check.plist` | installed | YES |
| `com.valleypawn.cloudcover-check.plist` | installed | YES |
| `com.valleypawn.comedy-weekly.plist` | installed | YES |
| `com.valleypawn.commandcenter.plist` | installed | YES |
| `com.valleypawn.comms-drift-monthly.plist` | installed | YES |
| `com.valleypawn.community-share-autopost.plist` | installed | YES |
| `com.valleypawn.compliance-brief.plist` | installed | YES |
| `com.valleypawn.conductwatch-culpeper.plist` | installed | YES |
| `com.valleypawn.conductwatch-harrisonburg.plist` | installed | YES |
| `com.valleypawn.conductwatch-lexington.plist` | installed | YES |
| `com.valleypawn.conductwatch-nightly.plist` | installed | YES |
| `com.valleypawn.conductwatch-report.plist` | installed | YES |
| `com.valleypawn.conductwatch-roanoke.plist` | installed | YES |
| `com.valleypawn.conductwatch-waynesboro.plist` | installed | YES |
| `com.valleypawn.continuity-selftest.plist` | installed | YES |
| `com.valleypawn.cpu-guard.plist` | installed | YES |
| `com.valleypawn.daily-audit-digest.plist` | installed | YES |
| `com.valleypawn.daily-report-discount.plist` | installed | YES |
| `com.valleypawn.daily-report-pawn.plist` | installed | YES |
| `com.valleypawn.daily-report-sold.plist` | installed | YES |
| `com.valleypawn.deal-of-week-pick.plist` | installed | YES |
| `com.valleypawn.deal-of-week-prompt.plist` | installed | YES |
| `com.valleypawn.deal-of-week-reminder.plist` | installed | YES |
| `com.valleypawn.desktop-cleanup.plist` | installed | YES |
| `com.valleypawn.disk-guard-report.plist` | installed | YES |
| `com.valleypawn.disk-guard.plist` | installed | YES |
| `com.valleypawn.disk-health.plist` | installed | YES |
| `com.valleypawn.docphotos-index.plist` | installed | YES |
| `com.valleypawn.dress-code-check.plist` | installed | YES |
| `com.valleypawn.ebay-channel-audit.plist` | installed | YES |
| `com.valleypawn.ebay-customer-campaign.plist` | installed | YES |
| `com.valleypawn.ebay-daily-listings.plist` | installed | YES |
| `com.valleypawn.ebay-efficiency-weekly.plist` | installed | YES |
| `com.valleypawn.ebay-inbox-alert.plist` | installed | YES |
| `com.valleypawn.ebay-markdown-monthly.plist` | installed | YES |
| `com.valleypawn.ebay-ratings-pull.plist` | installed | YES |
| `com.valleypawn.ebay-ratings-sweep.plist` | installed | YES |
| `com.valleypawn.ebay-ship-alert.plist` | installed | YES |
| `com.valleypawn.ebay-takedown-watch.plist` | installed | YES |
| `com.valleypawn.ebay-weekly-rankings.plist` | installed | YES |
| `com.valleypawn.email-analytics-weekly.plist` | installed | YES |
| `com.valleypawn.email-reactivation-sweep.plist` | installed | YES |
| `com.valleypawn.email-test-loop-apply.plist` | installed | YES |
| `com.valleypawn.email-test-loop-grade.plist` | installed | YES |
| `com.valleypawn.employee-canvas.plist` | installed | YES |
| `com.valleypawn.entity-compliance.plist` | installed | YES |
| `com.valleypawn.eod-photo-fetch.plist` | installed | YES |
| `com.valleypawn.eom-gl-export.plist` | installed | YES |
| `com.valleypawn.eom-gl-watchdog.plist` | installed | YES |
| `com.valleypawn.eom-recap.plist` | installed | YES |
| `com.valleypawn.ffl-drift.plist` | installed | YES |
| `com.valleypawn.ffl-guardian.plist` | installed | YES |
| `com.valleypawn.field-scorecard.plist` | installed | YES |
| `com.valleypawn.fleet-deck-window.plist` | installed | YES |
| `com.valleypawn.fleet-deck.plist` | installed | YES |
| `com.valleypawn.fleet-doctor.plist` | installed | YES |
| `com.valleypawn.fleet-health.plist` | installed | YES |
| `com.valleypawn.fleet-medic.plist` | installed | YES |
| `com.valleypawn.fleet-scorecard.plist` | installed | YES |
| `com.valleypawn.forfeiture-winback.plist` | installed | YES |
| `com.valleypawn.funds-verification.plist` | installed | YES |
| `com.valleypawn.fwb-catchup-20261005.plist` | installed | YES |
| `com.valleypawn.gift-credit.plist` | installed | YES |
| `com.valleypawn.github-backup.plist` | installed | YES |
| `com.valleypawn.gold-scorecard.plist` | installed | YES |
| `com.valleypawn.gold-silver-monthly.plist` | installed | YES |
| `com.valleypawn.guesty-pull.plist` | installed | YES |
| `com.valleypawn.gun-audit-monthly.plist` | installed | YES |
| `com.valleypawn.gusto-session-keeper.plist` | installed | YES |
| `com.valleypawn.hae-ingest.plist` | installed | YES |
| `com.valleypawn.health-episode.plist` | installed | YES |
| `com.valleypawn.health-intake.plist` | installed | YES |
| `com.valleypawn.health-weekly-digest.plist` | installed | YES |
| `com.valleypawn.hiring-autopost.plist` | installed | YES |
| `com.valleypawn.hr-policy-sync.plist` | installed | YES |
| `com.valleypawn.icloud-keep-local.plist` | installed | YES |
| `com.valleypawn.icloud-mail-mirror.plist` | installed | YES |
| `com.valleypawn.instock-nightly.plist` | installed | YES |
| `com.valleypawn.intake-backfill.plist` | installed | YES |
| `com.valleypawn.integrations-registry.plist` | installed | YES |
| `com.valleypawn.items-to-price.plist` | installed | YES |
| `com.valleypawn.ivr-app-link-text.plist` | installed | YES |
| `com.valleypawn.jewelry-catchup.plist` | installed | YES |
| `com.valleypawn.jewelry-nightly.plist` | installed | YES |
| `com.valleypawn.jewelry-pull-watchdog.plist` | installed | YES |
| `com.valleypawn.joshua-chrome-up.plist` | installed | YES |
| `com.valleypawn.joshua-text-alert.plist` | installed | YES |
| `com.valleypawn.knowledge-harvest.plist` | installed | YES |
| `com.valleypawn.layaway-canvas.plist` | installed | YES |
| `com.valleypawn.layaway-yield-weekly.plist` | installed | YES |
| `com.valleypawn.loan-canvas.plist` | installed | YES |
| `com.valleypawn.loan-layaway-dms.plist` | installed | YES |
| `com.valleypawn.loan-layaway-outcomes.plist` | installed | YES |
| `com.valleypawn.loan-reminders-send.plist` | installed | YES |
| `com.valleypawn.loan-reminders.plist` | installed | YES |
| `com.valleypawn.mac-maintenance.plist` | installed | YES |
| `com.valleypawn.mail-brief.plist` | installed | YES |
| `com.valleypawn.markdown-verification-pull.plist` | installed | YES |
| `com.valleypawn.markdown-verification-review.plist` | installed | YES |
| `com.valleypawn.mem-guard-nightly.plist` | installed | YES |
| `com.valleypawn.mem-guard.plist` | installed | YES |
| `com.valleypawn.missed-call-report.plist` | installed | YES |
| `com.valleypawn.missed-call-text.plist` | installed | YES |
| `com.valleypawn.mobilepawn-app-social.plist` | installed | YES |
| `com.valleypawn.mobilepawn-participation.plist` | installed | YES |
| `com.valleypawn.model-audit-weekly.plist` | installed | YES |
| `com.valleypawn.monday-compile.plist` | installed | YES |
| `com.valleypawn.monday-pull.plist` | installed | YES |
| `com.valleypawn.monthly-analytics-report.plist` | installed | YES |
| `com.valleypawn.monthly-analytics-watchdog.plist` | installed | YES |
| `com.valleypawn.monthly-employee-rankings.plist` | installed | YES |
| `com.valleypawn.monthly-prestage.plist` | installed | YES |
| `com.valleypawn.morning-pull.plist` | installed | YES |
| `com.valleypawn.new-customer-report.plist` | installed | YES |
| `com.valleypawn.nics-monthly.plist` | installed | YES |
| `com.valleypawn.nics-weekly-mtd.plist` | installed | YES |
| `com.valleypawn.northwest-check.plist` | installed | YES |
| `com.valleypawn.oneclick-probe.plist` | installed | YES |
| `com.valleypawn.oneclick-shadow.plist` | installed | YES |
| `com.valleypawn.oneclick-unpriced.plist` | installed | YES |
| `com.valleypawn.online-store-audit.plist` | installed | YES |
| `com.valleypawn.open-items-groom.plist` | installed | YES |
| `com.valleypawn.oura-import-check.plist` | installed | YES |
| `com.valleypawn.perf-guard.plist` | installed | YES |
| `com.valleypawn.preston-phone-week.plist` | installed | YES |
| `com.valleypawn.preston-watch.plist` | installed | YES |
| `com.valleypawn.publer-friday.plist` | installed | YES |
| `com.valleypawn.qbo-token-refresh.plist` | installed | YES |
| `com.valleypawn.registry-guard.plist` | installed | YES |
| `com.valleypawn.reminders-export.plist` | installed | YES |
| `com.valleypawn.review-reply.plist` | installed | YES |
| `com.valleypawn.reviews-weekly.plist` | installed | YES |
| `com.valleypawn.sales-tax-monthly.plist` | installed | YES |
| `com.valleypawn.scrap-closeout-monthly.plist` | installed | YES |
| `com.valleypawn.scrap-create-monthly.plist` | installed | YES |
| `com.valleypawn.scrap-rankings-monthly.plist` | installed | YES |
| `com.valleypawn.scrap-year-guard.plist` | installed | YES |
| `com.valleypawn.seasonal-campaigns.plist` | installed | YES |
| `com.valleypawn.shop-refresh.plist` | installed | YES |
| `com.valleypawn.shop-weekly-report.plist` | installed | YES |
| `com.valleypawn.skill-tool-index.plist` | installed | YES |
| `com.valleypawn.sms-code-relay.plist` | installed | YES |
| `com.valleypawn.social-recap.plist` | installed | YES |
| `com.valleypawn.social-weekly.plist` | installed | YES |
| `com.valleypawn.spot-prices.plist` | installed | YES |
| `com.valleypawn.staff-video-prompt.plist` | installed | YES |
| `com.valleypawn.store-canvas.plist` | installed | YES |
| `com.valleypawn.store-kpis-weekly.plist` | installed | YES |
| `com.valleypawn.storetraffic-culpeper.plist` | installed | YES |
| `com.valleypawn.storetraffic-culpeperb.plist` | installed | YES |
| `com.valleypawn.storetraffic-harrisonburg.plist` | installed | YES |
| `com.valleypawn.storetraffic-lexington.plist` | installed | YES |
| `com.valleypawn.storetraffic-nightly.plist` | installed | YES |
| `com.valleypawn.storetraffic-roanoke.plist` | installed | YES |
| `com.valleypawn.storetraffic-waynesboro.plist` | installed | YES |
| `com.valleypawn.stuck-alert.plist` | installed | YES |
| `com.valleypawn.supply-approvals.plist` | installed | YES |
| `com.valleypawn.supply-deliveries.plist` | installed | YES |
| `com.valleypawn.supply-firstweek.plist` | installed | YES |
| `com.valleypawn.supply-run.plist` | installed | YES |
| `com.valleypawn.supply-watch.plist` | installed | YES |
| `com.valleypawn.taskperms-oneshot.plist` | installed | no |
| `com.valleypawn.texting-scorecard.plist` | installed | YES |
| `com.valleypawn.thursday-email-watchdog.plist` | installed | YES |
| `com.valleypawn.usearch-cal.plist` | installed | YES |
| `com.valleypawn.usearch-msgs.plist` | installed | YES |
| `com.valleypawn.usearch-refresh.plist` | installed | YES |
| `com.valleypawn.usearch-verify.plist` | installed | YES |
| `com.valleypawn.vortex-daily.plist` | installed | YES |
| `com.valleypawn.vortex-ebay.plist` | installed | YES |
| `com.valleypawn.vortex-fleet.plist` | installed | YES |
| `com.valleypawn.vortex-live.plist` | installed | YES |
| `com.valleypawn.vp-dashboard.plist` | installed | YES |
| `com.valleypawn.vsp-fee-pay.plist` | installed | YES |
| `com.valleypawn.website-deals.plist` | installed | YES |
| `com.valleypawn.website-health-audit.plist` | installed | YES |
| `com.valleypawn.website-trend-refresh.plist` | installed | YES |
| `com.valleypawn.weekly-analytics-summary.plist` | installed | YES |
| `com.valleypawn.weekly-call-email.plist` | installed | YES |
| `com.valleypawn.wh-backfill.plist` | installed | YES |
| `com.valleypawn.winback-texts.plist` | installed | YES |
| `com.valleypawn.window-catchup.plist` | installed | YES |
| `com.valleypawn.zoom-missed-alert.plist` | installed | YES |
| `com.valleypawn.zoom-missed-eod.plist` | installed | YES |
| `com.valleypawn.ebay-photo-upscale.plist` | DISABLED | no |
| `com.valleypawn.vpops.job_aged_inventory.plist` | DISABLED | no |
| `com.valleypawn.vpops.job_daily_loan_inv_text.plist` | DISABLED | no |
| `com.valleypawn.vpops.job_employee_rankings.plist` | DISABLED | no |
| `com.valleypawn.vpops.job_fpd_ranking.plist` | DISABLED | no |
| `com.valleypawn.vpops.job_gold_trend.plist` | DISABLED | no |
| `com.valleypawn.vpops.job_loan_layaway_review.plist` | DISABLED | no |
| `com.valleypawn.vpops.job_monthly_analytics.plist` | DISABLED | no |
| `com.valleypawn.vpops.job_monthly_prestage.plist` | DISABLED | no |
| `com.valleypawn.vpops.job_store_rankings.plist` | DISABLED | no |
| `com.valleypawn.vpops.job_trigger_dropper.plist` | DISABLED | no |
| `com.valleypawn.vpops.job_watchdog.plist` | DISABLED | no |
| `com.valleypawn.vpops.publish_dashboard.plist` | DISABLED | no |

## Project folders by last activity

| Last touched | Project | Status file |
|---|---|---|
| 2026-12-10 | Valley Pawn OS | - |
| 2026-12-10 | Unified Search | - |
| 2026-12-10 | Quickbooks Set UP | - |
| 2026-12-10 | Loan Reminder Texts | STATUS.md |
| 2026-12-10 | Life OS | - |
| 2026-12-10 | Business Dashboard Website | - |
| 2026-12-10 | Business Continuity | - |
| 2026-12-10 | Bravo Warehouse | STATUS.md |
| 2026-12-10 | Bravo Data Extraction | STATUS.md |
| 2026-12-09 | eBay | - |
| 2026-12-09 | Zoom Call Pipeline | - |
| 2026-12-09 | Website | - |
| 2026-12-09 | Valuation Core | README.md |
| 2026-12-09 | Valley Pawn Studios | STATUS.md |
| 2026-12-09 | Store Conduct Watch | STATUS.md |
| 2026-12-09 | Sold Margin Review | STATUS.md |
| 2026-12-09 | Seasonal Campaigns | STATUS.md |
| 2026-12-09 | Refine Social Media | - |
| 2026-12-09 | Pawn Walks | STATUS.md |
| 2026-12-09 | Listing Management | STATUS.md |
| 2026-12-09 | Jewelry Count Reconciliation | STATUS.md |
| 2026-12-09 | Human Resources | - |
| 2026-12-09 | Health Optimization | STATUS.md |
| 2026-12-09 | Email Refinement | - |
| 2026-12-09 | Discount Outlier Review | STATUS.md |
| 2026-12-09 | Daily Funds Verification | - |
| 2026-12-09 | Compliance | - |
| 2026-12-09 | Ai Optimized Marketing | - |
| 2026-12-08 | eBay Customer Campaign | - |
| 2026-12-08 | Preston Knowledge Base | - |
| 2026-12-07 | _tmp_markers | - |
| 2026-12-07 | Gold and Silver Markeitng | - |
| 2026-12-07 | Communcations | - |
| 2026-12-07 | Call Analysis | - |
| 2026-12-07 | Ask Valley Pawn | STATUS.md |
| 2026-12-04 | Precious Metals Settlements | - |
| 2026-12-03 | Short Term Rental Optimization | - |
| 2026-12-03 | Sales Tax | STATUS.md |
| 2026-12-03 | MobilePawn Participation | README.md |
| 2026-12-03 | Claude outputs | - |

<!-- LIVE-STATE:END -->


> **Master operating reference for Full Circle Finance Inc DBA Valley Pawn.** Read this FIRST before any non-trivial work. This document maps every piece of infrastructure (skill, scheduled task, pipeline cell, saved report, GDrive folder, Slack channel) and tells you how they relate. It is the single source of truth for "what already exists" when starting any new project.

**Created:** 2026-05-20
**Owner:** Joshua Davis (jdavis@fcfpawn.com)
**Update cadence:** Update whenever a new piece of infrastructure ships, or a constraint changes.

---

## Tooling note — NOT using 1Password (2026-09-22)

Joshua does **not** use 1Password as his password manager — it was tried during a browser
credential-autofill flow (Claude in Chrome → LinkedIn sign-in) and turned out to be more work
than it was worth (repeated `transport_error`, nothing filled). **Do not call
`request_credentials`/`autofill_credential` expecting 1Password to answer** — it will stall the
task. For sign-ins going forward: check if the target site already has a live session in the
Chrome extension or the built-in browser first (many do); if not, ask Joshua to sign in manually
in the browser pane (one click, e.g. "Continue with Google") rather than retrying the credential
flow. This applies fleet-wide, all 3 domains, anywhere browser sign-in comes up.

---

## Hardware note — NEW MAC STUDIO arriving mid-December 2026 (logged 2026-11-07)

Joshua ordered (2026-11-07) a **Mac Studio M5 Ultra, 96GB unified memory, 2TB SSD**. **Expected
arrival: mid-December 2026.** It becomes the primary always-on automation host; the current 2022
M1 Max (32GB / 494GB) becomes the backup/failover machine. Until it arrives, swap/disk pressure on
the current Mac is known and expected — keep interim mitigations (nightly Chrome restart, disk
cleanup); do not propose new hardware purchases or RAM-driven redesigns, and do not open ledger
rows for the known memory/disk condition. On arrival, Claude drives the migration (launchd agents
incl. fleet-deck/fleet-medic, Parallels Bravo VM, Chrome profiles, Claude app + local agents,
FileVault / Time Machine to NAS / Backblaze, rebuild runbook) — plan lives in the Tech Stack Agent
project doc "Hardware Audit — 2026-10-21". Applies fleet-wide, all 3 domains.

---

## How To Use This Document

| You're about to... | Read this first |
|---|---|
| Start a new project | Section 2 (Domain map) — find your domain, see what already exists, plan ADDITIVE work |
| Resume an in-progress project | The project's own STATUS.md, then this doc for cross-cutting context |
| Add a new scheduled task | Section 4 (Pipeline & orchestration), then Section 6 (Project lifecycle) |
| Trigger a Bravo extract | Section 4 → pipeline cells already in production. Reuse first |
| Add a new Bravo report | Section 6 → 4-step additive pattern. Never modify "Claude Loan Reviews", "Claude Low Dollar Loans", "75 Days Past Due", or any other existing saved report |
| Answer "what does Claude do for the business?" | Section 2 + Section 7 (data flow) |
| Decide what to build next | Section 8 (gap analysis) + Section 9 (backlog) |

---

## Section 1 — TL;DR Map

**By the numbers (2026-05-20):**

- **8 business domains** (plus orchestration)
- **28 named skills** (context + workflow)
- **58 scheduled tasks** in `/Users/joshuadavis/Documents/Claude/Scheduled/` (mix of active and disabled)
- **18 Bravo pipeline handlers** (some production, some still being built)
- **10 active project folders** in `/Users/joshuadavis/Documents/Claude/Projects/`
- **5 retail stores** (CUL, HAR, LEX, ROA, WAY) + **1 vacation rental** (Bald Rock)
- **Cross-business:** Valley Pawn (primary) + Bald Rock STR + Salt Run Landscape Co.

**Critical "don't touch" list** (production, hardened, business-critical):
- `monday-bravo-combined-run` — Monday orchestrator, every weekly review depends on it
- `daily-funds-verification` — runs every 6 PM, cash-control safety net
- `weekly-loan-layaway-review` — primary risk-monitoring report
- `weekly-aged-inventory-report` — inventory health
- `weekly-employee-sales-rankings` — staff performance + bonus calc input
- `weekly-valley-pawn-email-campaign` — Thursday 10 AM marketing send
- `monthly-we-buy-gold-silver-email` — 1st of month marketing send
- `weekly-payroll-to-qbo` — Friday payroll journal entries
- `nightly-chekkit-review-responses` — daily reputation management
- `bravo_watcher.ahk` + `bravo_export.ahk` dispatch tables — modifying breaks the whole pipeline
- All saved Ad Hoc reports in Bravo (Claude Loan Reviews, Claude Low Dollar Loans, Claude Low Dollar Buys, Claude First Payment Default, 75 Days Past Due, layaway saved reports)

---

## Section 2 — Domain Map

Every piece of infrastructure is categorized into one of 8 domains. "Cross-domain" pieces (e.g. `daily-funds-verification` is both Ops and Finance) are listed in their primary domain with a cross-reference.

Status legend:
- **A = Active & scheduled** (cron-fired, runs without prompting)
- **T = Triggered** (manual on-demand or chained from another task)
- **M = Manual-assist** (Claude helps when asked, no automation)
- **B = Built but disabled** (code exists, schedule turned off)
- **G = Gap** (identified need, not yet built)

### Domain 1 — Operations & Loss Prevention

**Mission:** keep all 5 stores running cleanly day-to-day; catch problems before they compound.

| Infrastructure | Type | Status | Frequency | Notes |
|---|---|---|---|---|
| `daily-funds-verification` | Scheduled task | A | Daily 6pm | Reconciles Joshua's funds-sent against Bravo Safe Register Journal |
| `daily-cloudcover-check` | Scheduled task | A | Mon–Sat 10am | Pandora Cloud Cover camera/security check |
| `daily-dress-code-check` | Scheduled task | A | Mon–Sat 10:30am | Google Home cameras → dress code compliance |
| `daily-clockin-check` | Scheduled task | A | Mon–Sat 10:15am | Gusto clock-in audit. **MCP-first** (API `list_time_records`, headless — no browser/login) with the old Chrome flow retained as automatic fallback. Changed 2026-06-10. |
| `controlio-offline-agent-check` | Scheduled task | B | Daily 9am | Employee monitoring agent uptime |
| `jewelry-count-policy` | Policy | A | Daily (open + close) | **NEW 2026-07-27.** Jewelry counts performed daily at open and close; Store Manager performs both on an every-other-day rotation with a designated alternate; closing count verified against that day's Bravo sales/activity data. Published to #policy-announcements, filed in "Valley Pawn — Policies & Procedures" Drive folder (full text: `Jewelry_Count_Policy.docx`), employee e-signature via Gusto in progress. Cross-ref: Domain 2 (Gusto ack). | **Revised 2026-07-27 21:23 UTC**: simplified to a friendlier one-page version with no named roster (evergreen — Manager + a rotating teammate, no names to maintain). Drive folder now has 3 versions of `Jewelry_Count_Policy.docx` (full legal draft, first one-pager w/ roster, final simplified one-pager) — no delete tool available, final version is the top/most recent upload; older two flagged for Joshua's manual cleanup alongside the master-doc duplicate already noted below.
| `monday-bravo-combined-run` | Scheduled task | T (manual) | Mondays | Orchestrator — fans out to 5 weekly reviews via pipeline |
| `monday-bravo-reminder` | Scheduled task | (folder, unverified) | — | |
| `monday-store-rankings` | Scheduled task | T (manual) | Mondays | Cross-store performance ranking from Company KPIs |
| `monthly-analytics-report` | Scheduled task | A | 1st of month 1:45am | Company KPI snapshot → #company-performance ONLY (no #store-performance monthly since 2026-09-05) + Sheets. Data staged by `monthly-analytics-prestage` → native `bin/monthly_prestage_runner.py` (2026-09-05) |
| `monday-bravo-cell-gapfill` | Scheduled task | A | Sun 8:30 PM | **NEW 2026-09-06.** Re-pulls cells that failed in the Sunday combined run (`bin/monday_gapfill_runner.py`) so Monday's ops posts have all 5 stores. Silent; sits between `monday-bravo-part1-watchdog` and the 8 AM compile. |
| **Publication calendar** | Reference | — | — | **NEW 2026-09-05.** `PUBLICATION_CALENDAR.md` — every daily/weekly/monthly publication → channel, owner task, cadence, marker; twin of `fleet/expected_outputs.json`. Pending registration: `monthly-eom-recap`, `monthly-publication-audit` (`pending-tasks/`). |
| `weekly-loan-layaway-review` | Scheduled task | T (manual) | Weekly | Past-due loans + layaways across all stores |
| `weekly-loan-layaway-manager-dms` | Scheduled task | B | Mon 9am | Per-store manager DMs of the review |
| `monthly-gun-audit-report` | Scheduled task | A | 16th of month | Compliance — gun audit summary |
| `monthly-gun-audit-summary` | Scheduled task | B | 16th of month | Companion to above |
| `loan-layaway-review` | Skill | — | — | Reference implementation |
| `bravo-store-cycle` | Skill | — | — | Multi-store login orchestration (used by computer-use legacy flows) |
| `bravo-context` | Skill | — | — | Bravo reference doc |

**Gaps in Operations:**
- (G) No cross-store comparison dashboard refreshable on demand (the monthly is good, weekly is missing)
- (G) No "anomaly alert" — e.g. a store's safe count drifts >5% from rolling average → DM Joshua
- (G) No formal incident log / RCA template

---

### Domain 2 — HR / Payroll / People Ops

**Mission:** payroll runs cleanly every Friday; staff attendance, comp, and compliance auditable.

| Infrastructure | Type | Status | Frequency | Notes |
|---|---|---|---|---|
| `weekly-timekeeping-analysis` | Scheduled task | A | Mon 2am | Gusto Time Tracking via Chrome → #timekeeping-summary 9am. _Note 2026-06-10: the Gusto MCP (`list_time_records`) now returns real-time native shift data (the old "MCP returns empty" no longer holds) — migration candidate to drop Chrome, as done for daily-clockin-check._ |
| `weekly-employee-sales-rankings` | Scheduled task | T (manual) | Weekly | Pipeline-driven (`employee-activity`), MTD rankings |
| `monthly-employee-sales-rankings` | Scheduled task | A | 1st of month | Final monthly rankings → #employee-performance |
| **Bonus program (rebuilt 2026-09-06)** | `Bonus Program/bin/bonus_engine.py` + `bonus_rules.json` | A | 1st / 10th / Mondays | ONE deterministic engine owns every bonus number and every message. Rules (regimes, thresholds, rates, eligibility) live only in `bonus_rules.json`; the policy doc and handbook §01.08 are generated from it by `bin/render_policy.py`. Tasks: `bonus-month-close-pull` (1st 11:30), `bonus-month-close` (10th 9:00), `bonus-pace-monday` (Mon 9:35), `bonus-paid-verify` (Mon 10:00). Output is **Joshua's DM only** while `field_posting: false`. Ledger: `Bonus Program/ledger/VP_Bonus_Ledger_2026.xlsx`. **Never read `output/<date>_<STORE>_end-of-month.xlsx` without checking its Reporting Dates row — trailing-12-month pulls overwrite that filename.** |
| `monthly-bonus-targets` / `-qualifiers` / `-payout` | Scheduled tasks | DISABLED 2026-09-06 | — | Superseded by the engine above; kept as rollback holds, delete after Oct + Nov 2026 clean cycles |
| `dismiss-employee` | Scheduled task | T (manual) | Ad hoc | Gusto termination flow |
| `gusto-keep-alive` | Scheduled task | (folder) | — | Session refresh |
| `daily-clockin-check` | Scheduled task | A | Daily 10:15am | (Cross-ref: Ops) — MCP-first w/ Chrome fallback (2026-06-10) |
| `weekly-payroll-to-qbo` | Scheduled task | A | Fri 10am | Pulls Gusto payroll, builds JEs by store class (cross-ref: Finance) |
| `onboard-employee` | Skill | — | — | Gusto self-onboarding invite flow |
| `daily-clockin-check` | Skill | — | — | (same name as scheduled task) |

**Gaps in HR:**
- (G) No automated 90-day review reminder
- (G) No staff training tracker

**Recruiting / Hiring stack (added 2026-07-23 — additive, expert-board decision):**
- Careers page: `thevalleypawn.com/careers` — WordPress page with JobPosting JSON-LD (5 stores) so openings index free on Google Jobs. Applications → preston@fcfpawn.com + store email.
- Hiring pipeline tracker: "Valley Pawn — Hiring Pipeline" Google Sheet in Valley Pawn Drive (candidates, source, stage, owner). Seeded with Preston's active 7/17 candidates + pending Waynesboro hire.
- FB + GBP hiring posts: PUBLISHED 2026-07-23 via vp-social-publisher/Publer (11 posts: 5 store FB + brand FB + 5 GBP; manifest + results JSON in Projects/Human Resources/). Never mention firearms in hiring posts.
- Brevo hiring email: campaign #51 "Hiring — Retail Sales Associates v2" was scheduled 2026-07-23 3:00 PM ET to lists 3+10 but **NEVER SENT** — verified 2026-08-03 via API: status `suspended`, sentDate None, 0 sent / 0 delivered. Do not describe it as delivered. It also predates the VA pay-transparency requirement and would now FAIL preflight (no wage range). NOTE: current master template is **ID 48 (VP Master Template v2 — COMPACT)**, not 11 — preflight enforces this; template 11 lacks [[SUBJECT_FALLBACK]].
- Employee referral program: LIVE 2026-07-23 — $250 bonus paid when a referred hire reaches 90 days; announced in #general. Track referrals in the Hiring Pipeline sheet.
- ⚠️ facebook-post skill tokens are DEAD (Meta app disabled 2026-07-04 + password-change token invalidation, confirmed 2026-07-23). ALL social publishing — including one-off store posts — must route through vp-social-publisher (Publer). Do not attempt Graph API or developers.facebook.com.
- Indeed employer side: Claude-in-Chrome on employers.indeed.com (see corrected Section 13.A row). Sponsored-spend decisions are Joshua-only (money).
- Rejected: Indeed MCP connector as foundation (search-only), paid ATS (Workable/Ashby — unjustified at 5-store volume).
- Close-the-loop: accepted candidates go through `onboard-employee` (Gusto invite flow).
- `hiring-inbox-watch` — cloud scheduled task `trig_012TbuwabkcJuFj5roSMvvmc`, cron `0 14,16,18,20,22 * * 1-6` (10a/12p/2p/4p/6p ET Mon–Sat). Watches jdavis@ Gmail for subject "Valley Pawn Application" (careers-page mailto CCs jdavis@ as of 2026-07-23) + future to:hiring@fcfpawn.com → DMs Preston (U03BWMEM9GR) with parsed applicant details → labels threads HiringLogged for dedup. Platform Standard v2 failure DM to Joshua only. Applications route: preston@fcfpawn.com (cc jdavis@) → watcher → Preston DM + Hiring Pipeline sheet.
- (G) v2 candidates: auto-append applicants to the Hiring Pipeline sheet via an Apps Script ingest endpoint (mirror the dashboard-data-collector pattern); create hiring@fcfpawn.com Google Group (2-min Admin console click — groups.google.com create flow not deep-linkable for automation).
- (G) No employee NPS / satisfaction pulse

---

### Domain 3 — Finance / Accounting / Cash

**Mission:** books are reconciled monthly with zero drift; daily cash safe; QBO reflects reality.

| Infrastructure | Type | Status | Frequency | Notes |
|---|---|---|---|---|
| `daily-funds-verification` | Scheduled task | A | Daily 6pm | (Cross-ref: Ops) |
| `eom-bravo-gl-export` | Scheduled task | B | 5th of month | Cycles Bravo, exports Consolidated GL → QBO import |
| `monthly-reconciliation-report` | Scheduled task | B | 5th of month | QBO month-end recon → Silverline CPA |
| `monthly-cpa-report` | Scheduled task | (folder) | Monthly | |
| `weekly-payroll-to-qbo` | Scheduled task | A | Fri 10am | (also HR) |
| `qbo-context` | Skill | — | — | TWO QBO accounts warning (jdavis vs zapvp1 — bookkeeper's is read-only) |
| `quickbooks-online` | Skill | — | — | Web-app driver |

**Gaps in Finance:**
- (G) No real-time P&L / dashboard
- (G) No expense-anomaly detection (Amex outliers, unusual vendors)
- (G) No accounts-receivable aging tracker (if any A/R exists)
- (G) No tax-prep prep package compiled mid-year

**WARNING:** `qbo-context` mandates a TWO-ACCOUNT check before any QBO write. The bookkeeper's account (zapvp1@me.com) is STRICTLY READ-ONLY — never edit anything there.

---

### Domain 4 — Marketing / Brand / Email / Reputation

**Mission:** every customer touchpoint reinforces the unified Valley Pawn brand; reviews stay 4.5+; email engagement holds 25%+ open.

| Infrastructure | Type | Status | Frequency | Notes |
|---|---|---|---|---|
| `weekly-valley-pawn-email-campaign` | Scheduled task | A | Thu 10am | Brevo, rotating themes |
| `monthly-we-buy-gold-silver-email` | Scheduled task | A | 1st of month 9am | Brevo dedicated send |
| `weekly-new-deal-request` | Scheduled task | A | Tue 9am | DMs managers for deals to feature |
| `daily-social-media-content` | Scheduled task | B | Daily 9am | Canva → FB/IG/YouTube |
| `weekly-social-media-content` | Scheduled task | B | Mon 8am | IG/TikTok + WordPress blog draft |
| `tuesday-facebook-posts` | Scheduled task | B | Tue 10am | Deals & spotlights, all 5 FB pages |
| `wednesday-facebook-posts` | Scheduled task | B | Wed 12pm | Tips & education |
| `saturday-facebook-posts` | Scheduled task | B | Sat 9am | Community & local events |
| `thursday-youtube-employee-clips` | Scheduled task | B | Thu 8am | Employee video clips → Shorts/TikTok |
| `weekly-youtube-shorts` | Scheduled task | B | Sun 7pm | 7 Shorts/week generation |
| `valley-pawn-blog-publisher` | Scheduled task | A | Mon & Thu 9am | WordPress blog auto-post |
| `chekkit-new-review-alert` | Scheduled task | A | Hourly 9–9 | Alerts to #google-reviews |
| `chekkit-unanswered-alert` | Scheduled task | A | Mon 6pm (cron `1-6`) | DMs employees their store's count |
| `chekkit-review-responder` | Scheduled task | (folder) | — | |
| `nightly-chekkit-review-responses` | Scheduled task | A | Daily 7:30pm | Auto-respond to 4–5★ reviews |
| `chekkit-weekly-review-requests` | Scheduled task | B | Tue 4:40pm | Sends Chekkit review-request campaigns + imports to Brevo |
| `review-obtained-last-week` | Scheduled task | A | Mon 3am | Prior-week review-count ranking → #google-reviews |
| `brightlocal-weekly-sync-alerts-check` | Scheduled task | B | Tue 9am | Listing drift audit (GBP, Bing, Apple, FB, Yelp) |
| `directory-listing-monitor` | Skill | — | — | Reference implementation of weekly drift check |
| `directory-listing-push` | Skill | — | — | On-demand multi-directory broadcast (rebrand, move, etc.) |
| `weekly-analytics-summary` | Scheduled task | A | Mon 2:30am | Google Analytics prior-week → #claude-updates 9am |
| `wordpress-token-keepalive` | Scheduled task | A | 9am & 5pm daily | OAuth refresh |
| `brevo-context` | Skill | — | — | Brevo reference doc |
| `valley-pawn-context` | Skill | — | — | Brand voice, hard email requirements (logo + Call/Text + 5-store directory), canonical Maps URLs |
| `monthly-top-sales-review` | Scheduled task | B (manual) | Monthly | Top 5 categories + top 20 items, all stores |

**Hard rules carried in `valley-pawn-context`:**
1. Every customer email MUST include: VP logo header, Call+Text buttons (both showing the number on the button face), and the full 5-store directory at bottom.
2. NEVER mention firearms, guns, or weapons in social media content (Google/Meta policy).
3. NEVER use the legacy "Dixie Pawn" name — the Harrisonburg store is Valley Pawn.
4. Use canonical `Valley+Pawn+City+VA` Maps URLs, NOT raw-address URLs (the latter pulls stale Dixie Pawn photos for Harrisonburg).

**Publishing Infrastructure — Publer as the publishing layer (2026-06-19+):**

All FB Page + brand IG publishing now routes through **Publer Business tier ($50/mo)**. The direct-Graph-API path (the `facebook-post` skill, the System User token chain, the `tokens.json` file) is **deprecated for publishing operations** as of 2026-06-19.

- **Why the switch:** the sub-portfolio ownership tangle (Valley Pawn Waynesboro sub-portfolio is admin'd by an unrecoverable IG identity) blocked direct Graph API publishing to Waynesboro and Culpeper Pages. Meta also kept invalidating Page Access Tokens every 24-72 hours despite "long-lived" classification. Publer's OAuth bypassed both problems entirely.
- **Account map:** `/Users/joshuadavis/Documents/Claude/Projects/Refine Social Media/publer_accounts.json` — all 6 FB Pages (Brand, Lexington, Roanoke, Harrisonburg-Va, Culpeper, Waynesboro) + @valley_pawn IG mapped to Publer account IDs.
- **API config:** `/Users/joshuadavis/Documents/Claude/Projects/Refine Social Media/publer_config.json` — key + base URL + workspace ID.
- **API auth header style:** `Authorization: Bearer-API {key}` (Publer's custom format — NOT standard `Bearer {key}`).
- **Workspace ID:** `6a358d48fe216c70f7e65d4e` (Valley Pawn workspace).
- **30-day content calendar:** `/Users/joshuadavis/Documents/Claude/Projects/Refine Social Media/VP_30_DAY_CONTENT_CALENDAR.md` — brand pillars, store rotation, recurring categories.
- **What stays:** Midjourney for hero image gen (`vp-hero-image` skill), Canva for brand template wrap (`vp-asset-compose` skill), `vp-content-batch` for content orchestration and Bravo intake integration. These are upstream of Publer — they produce the assets that Publer schedules.
- **What's deprecated:** `facebook-post` skill (kept for reference; do not use for new publishing). Direct Graph API publishing flows. System User token regeneration cycles.
- **What pivots:** `friday_close_engagement.py` analytics source switches from Meta Graph API direct to Publer's analytics endpoint (cleaner, no scope wall).
- **Sub-portfolio status:** Meta Support ticket draft staged at `META_SUPPORT_FINAL_SUBMISSION.md`. Now OPTIONAL — Publer routes around the ownership issue for publishing. Submit only if Joshua wants the underlying Meta admin chain cleaned up.
- **B-status social tasks** in this domain (the disabled `daily-social-media-content`, `weekly-social-media-content`, `tuesday-facebook-posts`, `wednesday-facebook-posts`, `saturday-facebook-posts`, `thursday-youtube-employee-clips`, `weekly-youtube-shorts`) — these were broken by the token wall. Their Publer-routed replacements should be built as NEW tasks (Rule #4 additive). Suggested naming: `publer-daily-social`, `publer-weekly-social-batch`, etc. Don't try to fix the existing B-status tasks; clone alongside.

**Gaps in Marketing:**
- (G) No monthly performance digest (open/click rates + best-performing subject lines)
- (G) No email-list segmentation analysis (cold/warm/active customers)
- (G) No A/B testing framework
- (G) Many social tasks are DISABLED (B status) — *RESOLVED PATH 2026-06-19:* build Publer-routed replacements alongside as new additive tasks (see Publishing Infrastructure subsection above)
- (G) No SEO performance tracker for thevalleypawn.com keyword positions

---

### Domain 5 — Inventory / Procurement

**Mission:** the right merchandise is on the shelves at the right cost; old stock doesn't tie up capital.

| Infrastructure | Type | Status | Frequency | Notes |
|---|---|---|---|---|
| `weekly-aged-inventory-report` | Scheduled task | T (manual) | Weekly | Pipeline-driven via `aged-inventory-summary` cell |
| `weekly-markdown-verification-pull` | Scheduled task | A | Sun 7:00pm | NEW 2026-08-13. Drops the `markdown-verification` trigger (5 stores) — mirrors the monday-bravo-combined-run/compile split (pull, then report separately) so a 15-20 min serial pull never risks a session context timeout. |
| `weekly-markdown-verification-review` | Scheduled task | A | Mon ~9:35am | NEW 2026-08-13. Reads Sunday's pull, computes per-store items aged 1yr+ with NO Sale Price set (= not yet marked down) vs. with one set, split Jewelry vs. General Merch (keyword classifier on the Category field, spot-checked live), posts to **#items-to-markdown (C0BQX7CF13J)** — Joshua's chosen permanent home 2026-08-13, renamed from #mark-downs-summary 2026-08-14, where store managers also post their own "Aged Markdowns Complete" confirmations — and DMs Joshua a trend line. Built per Joshua's 2026-08-10 Slack ask to Preston: "Need workflow to insure markdown are being done... look at if aged inv has sales prices." Known limitation (told to Joshua in the DM, not hidden): the report has no last-price-change date, so this shows CURRENT compliance, not whether markdowns are ongoing — would need Preston to add a date column to the saved report to close that gap. |
| `weekly-aged-inventory-review` | Scheduled task | B | Mon 5:32am | (Older duplicate?) |
| `new-inv-weekly-report` | Scheduled task | B | Mon 8am | Sell-through + margin + aging for new inventory |
| `new-inv-intake` | Skill | — | — | Log new wholesale purchase → New Inventory Tracker sheet + Bravo receiving + Slack #new-inventory |
| `daily-supply-order` | Scheduled task | A | Tue 6am | Scan #supply-request → Amazon order data |
| `tuesday-supply-summary` | Scheduled task | A | Tue 10:45am | Auto-approve <$350 or ping Joshua |
| `tuesday-supply-checkout` | Scheduled task | A | Tue 11am–7pm /15min | Amazon Business cart checkout |
| `mm-merchandisers-daily-scan` | Scheduled task | A | Daily 9am | Gmail scan for M&M order summary emails (triggers `new-inv-intake`) |
| `monthly-gun-audit-report` | Scheduled task | A | 16th of month | (Cross-ref: Ops) |
| `monthly-sold-inventory-refresh` | Scheduled task | (folder) | Monthly | |
| `distributor-setup-monitor` | Scheduled task | A | Daily 9am | Gmail scan for new distributor accounts |
| `daily-distributor-application-monitor` | Scheduled task | (folder) | Daily | |
| `bravo-context` | Skill | — | — | aged-inventory views, inventory module |

**Gaps in Inventory:**
- (G) No vendor performance scorecard (lead time, defect rate, margin by vendor)
- (G) No reorder-point automation for fast-movers
- (G) No category mix analysis (what % of capital in each category vs. sell-through rate)
- (G) No competitive price scrape (is our retail priced right?)

---

### Domain 6 — Loans / Portfolio (the loan side of pawn)

**Mission:** maximize true ROI per $ deployed; minimize forfeit/FPD exposure.

| Infrastructure | Type | Status | Frequency | Notes |
|---|---|---|---|---|
| `weekly-loan-layaway-review` | Scheduled task | T (manual) | Weekly | (Cross-ref: Ops) |
| `weekly-fpd-ranking` | Scheduled task | B | Mon 9am | FPD ranking by store + category. Pipeline-driven via "Claude First Payment Default" saved report. Standalone (NOT in monday-bravo-combined-run) |
| `fpd-history-backfill` | Scheduled task | (folder) | — | Historical FPD backfill |
| `weekly-loan-layaway-manager-dms` | Scheduled task | B | Mon 9am | (Cross-ref: Ops) |
| `Optimize Loan Portfolio` | Project folder | In progress | — | **CURRENT PROJECT.** True-ROI analysis by collateral category. STATUS.md inside. |
| `Deep KPI analysis` | Project folder | (existing) | — | Earlier KPI analysis work |

**Existing saved Bravo reports relevant here:**
- "Claude Loan Reviews" — currently has BUY/$1–$5 criteria (essentially low-dollar buys; NOT portfolio analysis). Used by `loan-reviews` pipeline cell.
- "Claude Low Dollar Loans" — low-dollar loan filter. Used by `low-dollar-loans` pipeline cell.
- "Claude Low Dollar Buys" — low-dollar buy filter. Used by `low-dollar-buys` pipeline cell.
- "Claude First Payment Default" — FPD cohort. Used by `fpd-cohort` pipeline cell. Needs per-store saved reports finished.
- "75 Days Past Due" — 75-day past-due loans. Used by `loans-75-days-past-due` pipeline cell.

**Gaps in Loans/Portfolio:**
- (P) **Portfolio cohort analysis with true ROI by category** — the current Optimize Loan Portfolio project addresses this. Requires NEW saved Ad Hoc report "Claude Loan Portfolio 2026" (additive — don't modify "Claude Loan Reviews") and NEW handler `LoanPortfolio2026.ahk`.
- (G) No LTV-vs-redemption curve dashboard
- (G) No "high-watermark loan" alert (loans above some $ threshold for visibility)
- (G) No customer-tier segmentation (Joshua explicitly excluded this from the current project; it's a future build)

---

### Domain 7 — Online Sales

**Mission:** eBay inventory is priced right, listings are healthy, returns are managed.

| Infrastructure | Type | Status | Frequency | Notes |
|---|---|---|---|---|
| `weekly-ebay-sales-ranking` | Scheduled task | B | Mon 11:33am | Verifies a LaunchAgent script posted eBay rankings to #ebay-performance |
| `ebay-context` | Skill | — | — | eBay store operating reference |

**Gaps in Online Sales:**
- (G) No automated listing-health audit (stale listings, mispriced items)
- (G) No buyer-message auto-triage
- (G) No cross-channel inventory sync verification (Bravo ↔ eBay)
- (G) No web store activity (if thevalleypawn.com has shop functionality)

---

### Domain 8 — Property / Real Estate

**Mission:** Bald Rock STR runs cleanly; future real-estate moves are tracked.

| Infrastructure | Type | Status | Frequency | Notes |
|---|---|---|---|---|
| `bald-rock-15-day-contract` | Scheduled task | A | Daily 9am | Auto-send DocuSign 15 days before check-in |
| `bald-rock-auto-contract` | Scheduled task | B | Daily 8am | Older variant (probably superseded by 15-day) |
| `bald-rock-signing-status` | Scheduled task | B | Daily 3am | DocuSign signing status check |
| `bald-rock-property` | Skill | — | — | Property operating manual (Wi-Fi, lockbox, check-in, pricing) |
| `send-guest-contract` | Skill | — | — | Manual DocuSign send |
| `weekly-jacksonville-property-search` | Scheduled task | (folder) | Weekly | Future expansion property search |
| `weekly-st-augustine-property-search` | Scheduled task | (folder) | Weekly | Future expansion property search |
| `Short Term Rental Optimization` | Project folder | — | — | |
| `Landscape design` | Project folder | — | — | |

**Gaps in Property:**
- (G) No automated guest-review monitoring (Airbnb/VRBO)
- (G) No pricing-optimization layer (compare against comp rentals weekly)
- (G) No maintenance-issue tracker

---

### Cross-Domain / Other

| Infrastructure | Type | Status | Notes |
|---|---|---|---|
| `amazon-return` | Scheduled task | T (manual) | Process Amazon returns autonomously |
| `amazon-returns` | Skill | — | Return-handling reference (Joshua's preferences) |
| `compile-monthly-minutes` | Skill | — | Monthly business minutes from Lainie's emails + Slack |
| `annual-board-review` | Scheduled task | A | Jan 1, midnight | Annual board presentation generator |
| `monthly-capability-drift-audit` | Scheduled task | A | 1st of month 7am | Diffs live skills/plugins/connectors/scheduled-tasks vs Section 13; auto-updates BUSINESS_OS.md additively, stages `SKILL_DELTA_*` for skill edits, posts deltas to `#claude-notifications`. The self-maintaining half of the capability inventory. Created 2026-06-29 |
| `weekly-returns-summary` | Scheduled task | A | Mon 1am | Customer returns tracking |
| `weekly-email-cleanup` | Scheduled task | (folder) | Weekly | Inbox hygiene |
| `daily-mail-unsubscribe` | Scheduled task | (folder) | Daily | Unsubscribe management |
| `domain-transfer-check` | Scheduled task | (folder) | — | |
| `cloud-cover-keep-alive` | Scheduled task | (folder) | — | |
| `setup-cowork` | Skill | — | — | Onboarding skill |
| `skill-creator` | Skill | — | — | Skill authoring |

**Other businesses (separate from Valley Pawn):**

- **Salt Run Landscape Co.** — `salt-run-weekly-analytics` (A), `salt-run-monthly-seo-audit` (A), `salt-run-quarterly-phase-check` (A). Separate business with its own analytics/SEO cadence.
- **Bald Rock STR** — see Domain 8.

---

## Section 3 — Skills Catalog (28 total)

Skills are loaded via the Skill tool. They split into two types: **context skills** (reference docs Claude reads) and **workflow skills** (procedural recipes Claude follows).

### Context skills (read-then-apply)
- `valley-pawn-context` — Brand, locations, team, hard rules. 580 lines. The mother doc.
- `bravo-context` — Bravo POS reference (modules, reports, gotchas, additive-only rule)
- `qbo-context` — QBO state, dual-account warning
- `quickbooks-online` — QBO web-app driver
- `brevo-context` — Brevo email marketing reference
- `ebay-context` — eBay store reference
- `bald-rock-property` — STR property reference

### Workflow skills (do-the-task)
- `loan-layaway-review` — Weekly past-due review
- `weekly-loan-layaway-review` — On-demand variant
- `monday-bravo-combined-run` — The Monday orchestrator
- `bravo-store-cycle` — Multi-store login flow
- `daily-clockin-check` — Gusto attendance check
- `daily-funds-verification` — Daily safe verification
- `directory-listing-monitor` — Weekly listings drift audit
- `directory-listing-push` — On-demand multi-directory broadcast
- `compile-monthly-minutes` — Monthly minutes from Lainie's emails + Slack
- `onboard-employee` — Gusto self-onboarding invite
- `new-inv-intake` — Log wholesale purchase → tracker + Bravo + Slack
- `new-inv-weekly-report` — Weekly sell-through report
- `amazon-returns` — Autonomous Amazon return flow
- `send-guest-contract` — DocuSign guest contract
- `pdf`, `xlsx`, `docx`, `pptx` — Document creation skills
- `schedule` — Create/update scheduled tasks
- `skill-creator` — Author/edit/eval skills
- `setup-cowork` — Onboarding

---

## Section 4 — Bravo Data Extraction Pipeline (the central nervous system)

**Pipeline root:** `/Users/joshuadavis/Documents/Claude/Projects/Bravo Data Extraction/`

The pipeline is the load-bearing infrastructure that powers all Bravo-touching scheduled tasks. It is an AHK-based service running inside a Windows VM in Parallels. Drop a trigger JSON in `triggers/`, the watcher picks it up, drives Bravo via UIA, writes a CSV to `output/`, writes a result to `results/`.

**Last watcher restart (verified 2026-05-20):** 08:19:39, build tag `claim-fix-2026-05-13`, 18 handlers registered.

### Registered pipeline handlers (the cells you can trigger)

| Cell name | Handler file | What it pulls | Production-ready? |
|---|---|---|---|
| `safe-register-journal` | SafeRegisterJournal.ahk | Per-store Safe register journal for a given day | ✅ Yes (daily-funds-verification uses) |
| `till-register-journal` | TillRegisterJournal.ahk | Till register journal | ⚠️ Built, unverified at scale |
| `loans-75-days-past-due` | Loans75DaysPastDue.ahk | 75-day past-due loans (uses saved report "75 Days Past Due") | ✅ Yes (weekly-loan-layaway-review uses) |
| `layaways` | Layaways.ahk | Layaway badge counts | ✅ Yes |
| `aged-inventory-summary` | AgedInventorySummary.ahk | Aged inventory by category × age bucket | ✅ Yes (weekly-aged-inventory-report uses) |
| `aged-jewelry-markdown` | AgedJewelryMarkdown.ahk | Aged jewelry items for markdown | ❌ STALE ENTRY — file does not exist on disk (verified 2026-08-13, `ls reports/` has no such file). This row predates the pipeline's current state; treat as never-built, not "built." |
| `aged-general-merch-markdown` | AgedGeneralMerchMarkdown.ahk | Aged general merch for markdown | ❌ STALE ENTRY — same as above, file does not exist (verified 2026-08-13). |
| `markdown-verification` | MarkdownVerification.ahk | Preston's saved Inventory report "Claude Markdown Verification" (built by Preston 2026-08-10) — one row per on-hand item: Number, Status, Category, Description, Price, Sale Price, Cost, Date. `Sale Price` populated = item has been marked down at some point; blank = has not. No date-range fields on this report (confirmed live) — it's a snapshot, not date-windowed. | ✅ Yes, live-tested all 5 stores 2026-08-13 (241-250 rows/store, ~2.5-4.5 min/store). Powers `weekly-markdown-verification-pull` + `-review`. |
| `employee-activity` | EmployeeActivity.ahk | Per-employee sales/activity | ✅ Yes (weekly-employee-sales-rankings uses) |
| `company-kpis` | CompanyKpis.ahk | Company-wide KPIs (SSRS report) | ⏳ Stub — needs SSRS URL captured |
| `sales-by-vendor` | SalesByVendor.ahk | Sales by vendor | ⏳ Needs Sold Inventory date dialog fix |
| `chekkit-inactives` | ChekkitInactives.ahk | Inactive customers for Chekkit review-requests | ⏳ Needs row-walk refactor |
| `loan-reviews` | LoanReviews.ahk | Saved report "Claude Loan Reviews" output (currently low-dollar buys, not portfolio) | ⚠️ Working but saved report has narrow criteria |
| `fpd-cohort` | FpdCohort.ahk | FPD cohort (uses saved report "Claude First Payment Default") | ⏳ Per-store saved reports incomplete |
| `low-dollar-loans` | LowDollarLoans.ahk | Loans <$5 | ✅ Working |
| `low-dollar-buys` | LowDollarBuys.ahk | Buys <$5 | ✅ Working |
| `fpd-lookback-12mo` | (handler) | 12-month FPD lookback | ⚠️ Built |
| `active-inv-details` | (handler) | Active inventory detail rows | ⚠️ Built |
| `inventory-details` | (handler) | Inventory details | ⚠️ Built |
| `sold-inv-details` | (handler) | Sold inventory details | ⚠️ Built |
| `buys-from-public` | (handler/lib) | Buys from public (used by other handlers' grid walk) | ✅ Library |
| `uia-discover` | (handler) | UIA element discovery tool (debugging) | 🛠 Dev only |

**Trigger schema:**
```json
{
  "id": "<task-id>-YYYY-MM-DDTHH-MM-SS",
  "requested_at": "<ISO8601>",
  "reports": [
    {"name": "<cell-name>", "stores": ["CUL","HAR","LEX","ROA","WAY"], "date": "YYYY-MM-DD" or "YYYY-MM-DD..YYYY-MM-DD"}
  ]
}
```

**Trigger drop:** use `mcp__Control_your_Mac__osascript` with `do shell script "echo '<json>' > <triggers-path>/<id>.json"`. See `daily-funds-verification/SKILL.md` for the canonical pattern.

**Poll for completion:** check `results/<id>.result.json`. Typical run time: 30s per cell.

---

## Section 5 — Operating Principles (consolidated)

### ⚠️ GOOGLE DRIVE SYNC — A DRIVE MOVE IS A LOCAL DELETE (added 2026-09-23 after a real break)

`~/Documents/Claude/Projects/Human Resources` is **Google Drive-synced**. Moving or trashing a
file on the Drive side REMOVES IT FROM LOCAL DISK. On 2026-09-23 a session consolidating
duplicate P&P manuals moved the HR-root copy of the current manual into a Drive `_RETIRED`
folder as a "byte-identical duplicate." It was byte-identical; it was not redundant.
`Ask_Handbook/build_sources.py` globs the HR root **non-recursively** for the highest-versioned
`Valley_Pawn_PP_Manual_v*_FINAL.docx` and `Employee_Handbook_v*_FINAL.docx` and exits FATAL if
either is missing, and the responder refuses to answer rather than serve a stale file — so
#ask-handbook went dark for ~43 minutes until the file was moved back.

**Never move, in Drive, the HR-root copy of the current P&P Manual or Employee Handbook.**
Archiving *older* versions out of the root is the established, safe pattern (`_archive/<date>/`
with a README) — removing the *newest* is what breaks the pipeline. More generally: "duplicate"
is a claim about bytes, "redundant" is a claim about consumers, and only the second licenses a
deletion. Full protocol, including the pre-move checks and the post-move verification, is in the
**`drive-sync-file-safety`** skill — read it before any Drive cleanup, de-duplication or
folder tidying.


Every rule that's been baked into skills + memory, in one place. Read this whenever starting a new build.

### Rule 1 — Claude does the work (valley-pawn-context, Rule #1)
Take action; don't ask. The only exceptions: irreversible mistakes (sending wrong recipient, deleting permanently, spending money). Don't say "would you like me to…" — just do it.

### Rule 2 — Never ask Joshua to log in (valley-pawn-context, Rule #2)
Use Chrome MCP with saved passwords. Never ask Joshua to click "sign in" or enter credentials.

### Rule 3 — Always check prior work first (valley-pawn-context, Rule #3 + memory `feedback_check_prior_work.md`)
Before asking a clarifying question, before any extract, before any new analysis — inventory what exists:
1. Project folder STATUS.md / README.md / FINDINGS.md
2. Bravo Data Extraction pipeline `output/` folder for overlapping date ranges
3. Relevant Slack channel for recent posts
4. Memory files

Lead plans with "here's what we have" and "here's the gap" — never with "here's what I'd build from scratch."

### Rule 4 — Build new alongside; never modify what works (valley-pawn-context, Rule #4 + memory `feedback_additive_only.md` + bravo-context Additive-Only section)
Off-limits without explicit ask:
- Existing saved Ad Hoc reports in Bravo
- Existing AHK handlers in `Bravo Data Extraction/reports/`
- Existing entries in `bravo_watcher.ahk` / `bravo_export.ahk` dispatch tables
- Monday combined Bravo run + every other production scheduled task

New work pattern (4 steps):
1. NEW saved Ad Hoc report in Bravo (project-specific name)
2. CLONE existing handler → NEW file with distinct function + constants
3. ADD a NEW pipeline cell name to dispatch tables (don't edit existing rows)
4. Restart watcher

### Rule 5 — Two QBO accounts; one is read-only (qbo-context)
- `jdavis@fcfpawn.com` = full access
- `zapvp1@me.com` = bookkeeper's, **READ-ONLY**, never edit anything there

### Rule 6 — Email send hard requirements (valley-pawn-context)
Every customer email MUST include:
1. VP logo header (linked, with UTMs)
2. Per-store **Call AND Text** buttons (both showing the number on the button face)
3. Full 5-store directory at the bottom with Name + Address + Directions + Call + Text per row
4. **Store-personalized "YOUR VALLEY PAWN STORE" header block** (standard since 2026-07-22): a `{% if contact.STORE == "..." %}` conditional block between the hero band and the body content slot that renders the recipient's own store — name, address, hours, Call/Text buttons with the store number, Directions, that store's Facebook page link, and the @valley_pawn Instagram link. Contacts with no STORE value get a 5-stores-across-Virginia fallback with the brand Facebook page. The block is baked into Brevo **VP Master Template (id 11)** with `[[CAMPAIGN_SLUG]]` UTM placeholders, and was injected via API on 2026-07-22 into staged campaigns W8–W12 (ids 26–30) + Monthly Gold & Silver 2026-08 (id 43). STORE attribute values are exact city names (Culpeper, Waynesboro, Harrisonburg, Lexington, Roanoke), kept current by the Tuesday `chekkit-weekly-review-requests` Brevo import (2026-07-22 backfill tagged ~7,034 contacts; segments "Store: <City>" ids 7–11). Store Facebook URLs: Culpeper facebook.com/100478091680300 · Waynesboro facebook.com/303444680270846 · Harrisonburg facebook.com/795439020329931 · Lexington facebook.com/valleypawnlexington · Roanoke facebook.com/188243497698836. Block UTM convention: `store_<city>_top_call` / `_top_text` / `_top_map` (counts toward the Calls+Texts-per-1,000 north star), `store_<city>_facebook`, `instagram_follow_top`. Future staged calendars duplicated from Master Template 11 inherit this automatically — never strip it.

### Rule 7 — Brand integrity (valley-pawn-context)
- All 5 stores are "Valley Pawn" — never use "Dixie Pawn" anywhere
- Canonical Maps URLs use `Valley+Pawn+City+VA`, never raw addresses
- No firearms/guns/weapons in social media content (Google/Meta policy)

### Rule 8 — Pipeline trigger discipline
- Drop trigger via `osascript` `do shell script` (Write tool can't reach the pipeline folder)
- Poll `results/<id>.result.json` for completion
- 0 rows is a legitimate result, not a failure — always check the row_count
- Watcher must be the foreground Windows app when its cells need to drive Bravo (Bravo must be foreground inside the VM)

### Rule 9 — Bravo gotchas (bravo-context)
- "Past Payment Due Date" filter LIES — use Custom Layaway Report instead
- "Loans To Expire" badge ≠ "75-Days-Past-Due" — measure against the saved report, not the badge
- Dismiss "Overdue Task Reminder" pop-up with "Remind Me Later" before any work
- Can't switch stores from inside a working view — Cancel out to Dashboard first
- Bravo is slow; clicks may take 1+ second to register

### Rule 10 — File and folder conventions
- Project work goes in `/Users/joshuadavis/Documents/Claude/Projects/<Project Name>/`
- Every project has a `STATUS.md` at its root (the living log)
- Outputs intended for sharing go to the user's workspace folder (the one they selected)
- Pipeline output is in `/Users/joshuadavis/Documents/Claude/Projects/Bravo Data Extraction/output/` — OUTSIDE the file-tool sandbox; reach via `osascript`
- Scheduled task SKILL.md files live in `/Users/joshuadavis/Documents/Claude/Scheduled/<task-name>/`

### Rule 11 — Social media publishing routes through Publer (2026-06-19+)
For all Facebook Page + brand IG publishing operations, use Publer's API (`https://app.publer.com/api/v1` with `Authorization: Bearer-API {key}` and `Publer-Workspace-Id: 6a358d48fe216c70f7e65d4e`). Do NOT use the direct Meta Graph API publishing path. The `facebook-post` skill and `tokens.json` System User token chain are deprecated for publishing. Content production (Midjourney + Canva + vp-content-batch) stays upstream and unchanged. Account ID map at `/Users/joshuadavis/Documents/Claude/Projects/Refine Social Media/publer_accounts.json`.

### Rule 12 — Pawn (Domain 1) and Real Estate (Domain 2) must never be publicly associated (set 2026-08-10)
Valley Pawn / Full Circle Finance Inc DBA Valley Pawn and the Real Estate holdings (Bald Rock STR,
Cypress Crossing, prospective FL acquisitions) are **separate legal entities** — FCF Inc owns no
real estate, ever; Bald Rock is Farming Infinity Mountains LLC (single-member, Joshua). The only
real link is that the Farming Infinity SMLLCs and FCF Inc's K-1 both land on Joshua's personal
1040 — that link stays fine to reference **for tax/basis purposes only** (see
`Life OS/LIFE_MAP.md` "Hard separation rule"; ownership authority `Life OS/ENTITY_STRUCTURE.md`). Outside of that narrow tax context, never let
the two brands/identities touch: no shared or cross-referencing domains, email addresses,
letterhead, social accounts, signage, or customer/guest-facing copy. Concretely: real-estate
correspondence (Bald Rock, FIMTN/FIVA/FITN or any future real-estate alias) must NOT live on
`fcfpawn.com` or reference "Valley Pawn"/"pawn" anywhere — route it through a neutral or
real-estate-specific address instead (e.g. `zapvp1@me.com` / iCloud aliases). Full detail and
rationale in `Life OS/LIFE_MAP.md` and `Life OS/REAL_ESTATE_OS.md`.

### Rule 13 — Google Drive is PRIVATE TO JOSHUA. No employee ever gets access. (set 2026-08-14)
**Joshua's exact words: "no one should ever have access to the Google Drive, there is sensitive
information there."** This is a standing, permanent rule — not a one-time cleanup.

**The rule:**
- **Valley Pawn Drive (shared drive `0AHw0UROQ5gMdUk9PVA`) has exactly ONE member: jdavis@fcfpawn.com.**
  Preston Peters (Operations Manager) was removed 2026-08-14 on Joshua's explicit instruction — if
  even the Ops Manager doesn't get access, no one does. Do not re-add anyone, ever, without Joshua
  saying so in that session. "Preston needs it for X" is not authorization.
- **Never share ANY Drive file, folder, or spreadsheet with an employee** — not `writer`, not
  `commenter`, not `reader`, not "just this once," not a copy. Applies to My Drive and the shared
  drive equally.
- **Never set link-sharing to "anyone with the link" or domain-wide (`fcfpawn.com`) on anything.**
  General access stays **Restricted** on every file.
- **Never paste a Drive link into Slack, email, or any channel where staff can see it.** See below.

**Info-sharing to staff via Slack links and spreadsheets is DEPRECATED.** Joshua has explicitly
retired the pattern of "post a Drive/Sheets link in Slack so the team can look at the numbers."
When a task needs to get information to staff, the output goes **in the message body itself** —
the actual numbers, the actual list, rendered as text in Slack/DM/email. Never a link to a
document, never "the sheet is updated, take a look." Reports, KPIs, rankings, aged inventory,
loan/layaway reviews, intake margin: **post the content, not a pointer to it.** Existing tasks that
still post Drive links must be corrected the next time they're touched.

**Why:** Drive holds tax returns, payroll, employee records, bank/loan data, customer PII (Chekkit
invite lists), leases, FFL licenses, and full P&Ls. There is no per-file safe subset — the blast
radius of one wrong share is the whole business. Access is Joshua's alone.

**Standing check:** any session doing Drive work verifies via `get_file_permissions` that the only
permission is `jdavis@fcfpawn.com` before considering the job done — verify against the API, not
the UI, per Rule 12 in `vp-operating-rules`. Two files were found leaking to Preston on 2026-08-14
(`2026-08-13_intake_margin`, `Valley Pawn - Markdown Compliance ... .csv`) that the shared-drive
audit alone would have missed, because they lived in **My Drive**, not the shared drive. Check both.

---

## Section 6 — Standard Project Lifecycle

The same 5 phases for any new business-management initiative, large or small.

### Phase 1 — Inventory (read-only, ~10 min)

1. Read this BUSINESS_OS.md (top to relevant domain section)
2. ls the relevant project folder if one exists
3. ls `/Users/joshuadavis/Documents/Claude/Projects/Bravo Data Extraction/output/` for overlapping data
4. Read project-specific STATUS.md if any
5. Search relevant Slack channel for recent posts on the topic

### Phase 2 — Propose ADDITIVE plan

Frame as: *"here's what we already have | here's the gap | here's what I'll add (no modifications to existing infrastructure)."*

Get explicit go-ahead on the additive plan before building anything.

### Phase 3 — Build (additive only)

For a Bravo-touching build:
1. New saved Ad Hoc report in Bravo (option: Claude drives via computer-use, ~3 min)
2. New AHK handler file (clone existing, rename functions/constants)
3. New pipeline cell name registered in `bravo_watcher.ahk` and `bravo_export.ahk` (ADD lines)
4. Restart watcher (run `restart_watcher.bat` inside VM)
5. Validate with a small probe trigger before the full run

For a Gusto/QBO/Brevo/eBay build:
1. New skill file or new scheduled task folder
2. Wire to MCP tools (don't reinvent — connectors exist)
3. Dry-run before scheduling

### Phase 4 — Run / verify

1. Drop the actual trigger (or run the script)
2. Poll results
3. Sanity-check output before sharing

### Phase 5 — Deliver

1. Outputs go to the user's selected workspace folder
2. Update the project STATUS.md
3. Update this BUSINESS_OS.md if the build adds new infrastructure
4. Provide `computer://` links to deliverables

---

## Section 7 — Data Flow Diagram

```mermaid
graph TD
    %% Upstream data sources
    Bravo[("Bravo POS<br/>5 stores in Windows VM")]
    Gusto[(Gusto<br/>Payroll & Time)]
    QBO[(QBO<br/>Books)]
    Brevo[(Brevo<br/>Email lists)]
    Chekkit[(Chekkit<br/>Reviews & SMS)]
    eBay[(eBay<br/>Online sales)]
    Gmail[(Gmail<br/>jdavis@fcfpawn.com)]
    GBP[(Google Business<br/>Profile)]
    Amazon[(Amazon Business<br/>Supplies)]
    DocuSign[(DocuSign<br/>Contracts)]
    GA[(Google Analytics)]
    GHome[(Google Home<br/>cameras)]
    CloudCover[(CloudCover<br/>cameras)]

    %% Pipeline as central nervous system
    Pipeline{{"Bravo Data Extraction<br/>Pipeline (AHK watcher)"}}
    Bravo --> Pipeline

    %% Outputs
    Slack[Slack Channels]
    GDrive[Valley Pawn Drive]
    Sheets[Google Sheets]

    %% Domain automations
    Pipeline -->|safe-register-journal| DailyFunds[daily-funds-verification]
    Pipeline -->|aged-inventory-summary| AgedInv[weekly-aged-inventory]
    Pipeline -->|employee-activity| EmpRank[weekly-employee-rankings]
    Pipeline -->|loans-75-days| LoanRev[weekly-loan-layaway-review]
    Pipeline -->|layaways| LoanRev
    Pipeline -->|fpd-cohort| FPDRank[weekly-fpd-ranking]
    Pipeline -->|company-kpis| StoreRank[monday-store-rankings]
    Pipeline -->|sales-by-vendor| NewInv[new-inv-weekly-report]
    Pipeline -->|chekkit-inactives| ChekkitReq[chekkit-weekly-review-requests]

    Gusto --> ClockIn[daily-clockin-check]
    Gusto --> Timekeeping[weekly-timekeeping-analysis]
    Gusto --> Payroll[weekly-payroll-to-qbo]
    Payroll --> QBO

    Brevo --> EmailCampaign[weekly-valley-pawn-email-campaign]
    Brevo --> GoldEmail[monthly-we-buy-gold-silver-email]
    ChekkitReq --> Brevo

    Chekkit --> ReviewAlerts[chekkit-new-review-alert]
    Chekkit --> ReviewResponses[nightly-chekkit-review-responses]
    Chekkit --> ReviewCounts[review-obtained-last-week]

    Gmail --> MMScan[mm-merchandisers-daily-scan]
    MMScan --> NewInvIntake[new-inv-intake]
    Gmail --> DistMonitor[distributor-setup-monitor]
    Gmail --> SupplyOrder[daily-supply-order]
    SupplyOrder --> SupplyCheckout[tuesday-supply-checkout]
    SupplyCheckout --> Amazon

    GA --> WeeklyAnalytics[weekly-analytics-summary]
    GHome --> DressCode[daily-dress-code-check]
    CloudCover --> CloudCheck[daily-cloudcover-check]
    GBP --> DirMonitor[brightlocal-weekly-sync]

    DocuSign --> BaldRock[bald-rock-15-day-contract]

    %% Outputs to humans
    DailyFunds --> Slack
    AgedInv --> Slack
    AgedInv --> GDrive
    EmpRank --> Slack
    EmpRank --> Sheets
    LoanRev --> Slack
    LoanRev --> GDrive
    FPDRank --> Slack
    StoreRank --> Slack
    StoreRank --> Sheets
    EmailCampaign --> Customers((Customers))
    GoldEmail --> Customers
    ReviewAlerts --> Slack
    ReviewResponses --> Customers
    ClockIn --> Slack
    Timekeeping --> Slack
    Payroll --> Slack
    WeeklyAnalytics --> Slack
    DressCode --> Slack
    CloudCheck --> Slack
    DirMonitor --> Slack
    BaldRock --> Guests((Guests))
    NewInvIntake --> Slack
    NewInvIntake --> Bravo
```

**Blast-radius cheat sheet:**

- **Bravo Data Extraction pipeline goes down** → 12 scheduled tasks degrade or fail. Restart `bravo_watcher.ahk` in VM.
- **Bravo store-cycle UIA breaks** → multi-store pipeline cells fail; single-store still works.
- **Gusto login token expires** → Chrome-based Gusto tasks degrade (weekly-timekeeping-analysis, weekly-payroll-to-qbo, onboard/dismiss-employee). _daily-clockin-check no longer affected — moved to MCP-first 2026-06-10; Chrome is fallback only._
- **Slack down** → most reports queue messages; Brevo/customer-facing flows unaffected.
- **Chrome MCP extension disconnected** → most web-driving tasks pause (GA, Gusto Time, eBay, BrightLocal).
- **Modifying any existing saved Bravo report** → unknown chain of downstream task breakage. ALWAYS additive.

---

## Section 8 — Gap Analysis (highest-value opportunities)

Cross-referenced from each domain. Roughly ranked by business impact × low effort.

### High-impact, ready-to-build now
1. **Loan portfolio true-ROI by category** (Domain 6) — current Optimize Loan Portfolio project. Path is clear: new saved Bravo report + new handler + new cell.
2. **Cross-store anomaly alerts** (Domain 1) — drift detection on key metrics (safe count, loan balance, sales). Pipeline data already exists; build a rolling-average comparator.
3. **Monthly email performance digest** (Domain 4) — Brevo has the data; no automation pulls it. ~1 hour to build.
4. **Vendor performance scorecard** (Domain 5) — pull new-inventory tracker + Bravo sell-through; rank vendors by margin × lead time. ~2 hours.

### Medium-impact, modest build
5. **Customer-tier segmentation** (Domain 6, deferred from current project) — A/B/C/D tiers by redemption history. Useful for marketing AND loan decisions.
6. **Real-time P&L dashboard** (Domain 3) — QBO data is there; assemble a weekly snapshot.
7. **eBay listing-health audit** (Domain 7) — find stale or mispriced listings.
8. **SEO position tracker** (Domain 4) — weekly rank check for key terms.

### Lower-priority, larger build
9. **Customer NPS / satisfaction pulse** (Domain 4) — post-loan survey
10. **Maintenance issue tracker for Bald Rock** (Domain 8)
11. **Pricing-optimization layer for Bald Rock** (Domain 8) — comp-rental scrape

### Cleanup / hygiene
12. **Resolve duplicate scheduled tasks** — several B-status tasks look like older variants of newer A-status tasks (`weekly-aged-inventory-review` vs `weekly-aged-inventory-report`; `bald-rock-auto-contract` vs `bald-rock-15-day-contract`). Quick audit + delete the old.
13. **Capture SSRS URL for `company-kpis`** — unblocks `monday-store-rankings` becoming pipeline-driven (currently requires Parallels).
14. **Finish `chekkit-inactives` row-walk** — unblocks pipeline-driven `chekkit-weekly-review-requests`.
15. **Build per-store saved Ad Hoc for `fpd-cohort`** — ~15 min × 5 stores = 75 min once.

---

## Section 9 — Active Backlog (prioritized)

Current build order, subject to Joshua's redirects.

| # | Build | Domain | Effort | Status |
|---|---|---|---|---|
| 1 | Optimize Loan Portfolio: new saved Bravo report + handler + cell + analysis | Loans | 2–4 hr | **IN PROGRESS** (paused for this OS build) |
| 2 | Monthly email performance digest | Marketing | 1 hr | Queued |
| 3 | Vendor performance scorecard | Inventory | 2 hr | Queued |
| 4 | Cross-store anomaly alerts | Operations | 3 hr | Queued |
| 5 | Cleanup pass — delete superseded scheduled tasks | Hygiene | 30 min | Queued |
| 6 | Capture SSRS URL → make `monday-store-rankings` pipeline-driven | Pipeline | 30 min | Queued |
| 7 | Finish `fpd-cohort` per-store saved reports | Loans | 75 min | Queued |
| 8 | Customer-tier segmentation | Loans + Marketing | 4 hr | Backlog |
| 9 | eBay listing-health audit | Online Sales | 3 hr | Backlog |
| 10 | Real-time P&L weekly snapshot | Finance | 4 hr | Backlog |

---

## Section 10 — Active Project Folders

`/Users/joshuadavis/Documents/Claude/Projects/`

| Folder | Purpose | Active? |
|---|---|---|
| `Bravo Data Extraction` | The pipeline itself | **CRITICAL — never modify casually** |
| `Daily Funds Verification` | Companion docs for daily-funds-verification | A |
| `Deep KPI analysis` | Earlier KPI work | Reference |
| `Landscape design` | Personal/Salt Run? | — |
| `Monday Morning Review` | Manual Monday review notes | Reference |
| `New Inventory Procurement` | New-inv project | Reference |
| `Optimize Loan Portfolio` | **CURRENT PROJECT** — STATUS.md inside | **A** |
| `Quickbooks Set UP` | QBO setup history | Reference |
| `Short Term Rental Optimization` | Bald Rock STR project | Reference |
| `Valley Pawn OS` | **THIS document** — created 2026-05-20 | **A** |
| `VP Ops Engine` | **Claude-independent automation engine + consolidated KPI dashboard.** BUILD_SPEC.md v1.0 (2026-07-26, Fable design + expert board). Native launchd/Python jobs replace Claude as the runtime for Tier-1 analytics (store rankings, aged inventory, employee rankings, loan/layaway review, daily loan/inv text) + one dashboard (Command Center + vp-dashboard.pages.dev). daily-funds-verification explicitly OUT OF SCOPE (healthy, do-not-touch per Joshua). Build model: claude-sonnet-5. | **A — CURRENT PROJECT** |

---

## Section 11 — Change Log

| Date | Change | Reason |
|---|---|---|
| 2026-12-01 | Monthly capability drift audit run (7th consecutive month). `list_skills` returned 97 skills (up from 80 on 2026-11-01) — no individually-new names identified beyond bundle-level tracking (Section 13 doesn't freeze per-skill names by design). `list_plugins` unchanged at 2 of 16 documented marketplaces (`slack-by-salesforce`, `cowork-plugin-management`) — same persistent visibility quirk, not treated as removal. 4 connector changes to Section 13.A: **Trivago** (new, connected), **PocketSmith Complete Access** (already in live use by `payment-verification`/the locality-tax monitor, just never tabled — added retroactively), **Zapier** (new, `connect_incomplete`), **HealthEx** (new, `connect_incomplete`, likely Domain 3). **BrightLocal** flipped from "confirmed live" (11-01) to `needs_reconnect`/`connected:false` — dated note added, row kept (Rule 4). Scheduled tasks: live `list_triggers` shows 365 total (125 recurring: 60 enabled/65 disabled; 240 one-shot: 11 enabled/229 disabled) vs the LIVE-STATE block's disk-scan count of 232 registered/2 enabled — the same generator blind spot flagged 2026-11-01, now visibly wider (not fixed — additive-only, Rule 4). Found 15 new recurring cloud triggers created 2026-11-02 through 2026-11-30 with no documentation anywhere (see 2026-12-01 addendum table) — registered additively. Also flagged, not fixed: a duplicate pair of "Scrap gold: create next month's buckets (15th)" triggers (one enabled, one disabled, created 90 seconds apart 2026-11-18) worth a dedup check; and a live/disk mismatch on `northwest-registered-agent-daily-check` (LIVE-STATE's disk scan shows it enabled, the cloud `list_triggers` copy named "Northwest registered agent daily check" shows `enabled:false`) — consistent with the known dual-system (cloud trigger vs native/disk) migration pattern, not treated as new drift. `#claude-notifications` reconfirmed not to exist (7th time, `slack_search_channels` zero results) — posted to Joshua's DM again. No skill delta staged. | Scheduled `monthly-capability-drift-audit`, autonomous run. |
| 2026-11-01 | Monthly capability drift audit run (6th consecutive month). Live counts diverge sharply from 2026-10-01 (120 enabled cloud tasks -> 2) because of the already-planned, already-documented wave-3 native-migration switchover (`fleet/SWITCHOVER_2026-11.md`, pre-flighted 2026-10-22) — confirmed intentional via CHANGELOG + SWITCHOVER doc, not treated as drift or a failure. Found the LIVE-STATE block's "Enabled: 2" undercounts live reality: a direct `list_triggers` query found at least 3 more enabled *recurring* cloud triggers the generator doesn't see (`Social outbound engagement (daily)`, `Social campaign scorecard`, `MapQuest Dixie Pawn removal (weekly until gone)` — all created 2026-10-22/31 directly via API, no local SKILL.md folder) plus 10+ one-shot switchover-verification reminders; registered the 3 recurring ones additively (see 2026-11-01 addendum), flagged the generator blind spot for awareness (not fixed — out of scope, additive-only). `list_skills` returned real data for the first time in 5 runs (80 skills, all already covered by the existing Section 3/addendum bundle-level tracking — no new names). `list_plugins` still unconfirmed: showed only 2 of 16 documented marketplaces (down from 3 last month) — not treated as removal (Rule 4), same visibility quirk. 5 connector changes to Section 13.A: HeyGen (new), Apple Mail native MCP (new, distinct from the texting-and-icloud-mail skill), BrightLocal (confirmed live), Turo identity resolved (needs_reconnect, purpose still unclear), PubMed (new, likely Domain 3 bleed-through). No skill delta staged. Posted to Joshua's DM (`#claude-notifications` confirmed not to exist, 6th time). | Scheduled `monthly-capability-drift-audit`, autonomous run. |
| 2026-10-01 | Monthly capability drift audit run. LIVE-STATE block (223 task folders / 220 registered / 120 enabled) is current as of today via `business-os-daily-refresh` — that automation now absorbs the task-count tracking. This audit's marginal find: 58 of the 123 currently-enabled scheduled tasks were not named anywhere in the document body outside the auto-generated block (see 2026-10-01 addendum table) — registered additively. `list_skills`/`list_plugins`/`list_connectors` returned empty a 4th consecutive month (now the established pattern for this session type); cross-checked against the session's own visible skill/plugin/connector catalog instead. 19 new individual skill names found (all covered at the `anthropic-skills` bundle level, no table edit needed) incl. a likely rename: `setup-cowork` → `setup-claude`. Plugin catalog this session showed only 3 of the 16 documented marketplaces — flagged as unconfirmed (same unresolved visibility quirk as prior months), nothing removed. One previously-undocumented connector surfaced (a vehicle-search MCP) — flagged, purpose unclear, not added to Section 13.A. No skill delta staged. Posted to Joshua's DM (`#claude-notifications` still doesn't exist, confirmed again). | Scheduled `monthly-capability-drift-audit`, autonomous run. |
| 2026-09-06 | Root-caused the Monday per-store cell failures (stranded Bravo UI / login-screen drop, no per-cell retry existed) and shipped `monday-bravo-cell-gapfill` + `bin/monday_gapfill_runner.py`. Confirmed the Rule 16/18 side was already closed by Completeness Gate v2 (2026-08-31) — no compile edit made. | Joshua: "fix what you can fix" — partial weekly ops posts found during the publications audit. |
| 2026-09-05 | Monthly publications audit: `PUBLICATION_CALENDAR.md` created; monthly-analytics-prestage moved to native runner; monthly-employee-sales-rankings rebuilt on new `employee-activity-range` cell; vp-new-customer-report Slack-first; +24 expected_outputs entries; August catch-ups scheduled; `monthly-eom-recap` + `monthly-publication-audit` staged in `pending-tasks/` awaiting Joshua's registration. Full detail: CHANGELOG 2026-09-05 (5). | Joshua: analytics + marketing channels should all have EOM summaries — some do, some don't. |
| 2026-05-20 | Initial creation | Joshua: "we are building a complete business management workflow... what's the best plan to look at all of this holistically" |
| 2026-06-19 | Added Publer Business tier ($50/mo) as the publishing layer for all FB Pages + brand IG. Deprecated direct Graph API publishing (token wall + sub-portfolio block). Added Rule 11. Marked B-status social tasks for additive Publer-routed replacement. | Token wall + sub-portfolio ownership issue made direct Graph API publishing structurally unworkable; Publer's OAuth bypassed both. |
| 2026-06-29 | Added Section 13 (Tooling, Connectors & Capability Inventory) + Rule 0 (MCP-first) + Section 12 end-of-session update ritual. Staged `SKILL_DELTA_2026-06-29.md` for the `enterprise-map` + `valley-pawn-context` skill edits Joshua applies in Settings. | Joshua: keep the enterprise map + skills current with what tools/skills/connectors each session already has, so sessions stop re-explaining and can keep building efficiently. Board recommendation: one source of truth (BUSINESS_OS.md) + live-truth queries, not per-skill duplication. |
| 2026-06-29 | Created `monthly-capability-drift-audit` scheduled task (1st of month, 7am → `#claude-notifications`) to keep Section 13 self-maintaining. | Make the capability inventory update itself instead of relying on each session to remember. |
| 2026-07-01 | Monthly capability drift audit run. Registered ~30 new scheduled tasks (see 2026-07-01 addendum) that had shipped since 2026-05-20 (58 → 77 tasks live). Flagged 8 previously-active tasks now showing `enabled:false` (incl. `weekly-payroll-to-qbo`, `weekly-valley-pawn-email-campaign`) for Joshua. Plugins (16) + Section-13 connector snapshot in sync. No skill delta required. | Scheduled `monthly-capability-drift-audit`, autonomous run. |
| 2026-07-23 | **Waynesboro to 6 days/week** (Mon–Sat 10–6, closed Sun; first open Wednesday 2026-07-29). Propagated in one session: **website** (38 pages/posts incl. homepage banner, FAQ, location/landing/spoke pages, footer template part `assembler//footer`, WPCode snippets 738 JSON-LD + 742 llms.txt); **Mac-side facts** (daily-clockin-check, chekkit-unanswered-alert, vp-ai-search-health-check, vp-website-deals-weekly SKILL.mds; vp_social_publisher STORE_FACTS; canonical_nap.json; G&S generate_store_pages + content; AI-GEO faq/city-snippets — backups `*.bak-2026-07-23`); **Brevo** (Template 11 Waynesboro block + footer line, staged campaigns 27–30 & 43 patched, announcement campaign #52 preflight-PASS scheduled Fri 7/24 10 AM to lists 3+10); **GBP** Waynesboro Wednesday 10–6 (edit pending Google review); **Facebook** page Hours field updated + FB (Waynesboro+Brand) & GBP announcement posts via Publer 7/23 4 PM; **Chekkit** one-time text campaign "Waynesboro 6 Days a Week 07/23/26" to 1,263 Waynesboro contacts (1,088 valid, sent 7/23 ~3:15 PM); also corrected 2 same-day hiring posts that said "closed Wednesdays" for Waynesboro. Staged `VALLEY_PAWN_CONTEXT_DELTA_2026-07-23.md` (Joshua applies in Settings → Capabilities). **PENDING:** Bing Places / Apple Business Connect / Nextdoor need one-time manual logins before hours can push; Yelp Waynesboro mid-claim (fold into 7/30 Yelp one-shot); Foursquare/YP/MapQuest skipped (no session/no UI). | Joshua: "we are opening waynesboro 6 days a week starting next week" — full-platform propagation. |
| 2026-07-27 | **REVERSED the Waynesboro 6-day change** — employee no-show; Waynesboro stays Mon, Tue, Thu, Fri & Sat 10–6 (closed Wed & Sun). Rolled back: website (all 20 pages/posts + footer template part + WPCode snippets 738/742), Mac-side files (13 restored from `*.bak-2026-07-23`), Brevo (Template 11 + campaigns 27–30/43 restored from `brevo_backups_2026-07-23/`; announcement campaign #52 never sent — was suspended — renamed "CANCELLED — DO NOT SEND"), GBP Wednesday → Closed (edit pending), Facebook page Hours Wednesday cleared, all 3 published announcement posts DELETED (Waynesboro FB, Brand FB, GBP), Bing re-syncs from Google automatically. Chekkit correction text "Waynesboro Hours Correction 07/27/26" sent to the same 1,087-contact audience (1,073 valid). Delta file renamed CANCELLED_. Joshua had saved the 6-day skill — an ORIGINAL-hours .skill was sent back for him to re-save. | Joshua 2026-07-27: "we need to reverse all of this, employee never showed so we will be back closed on wed." |
| 2026-10-01 | **Roanoke to 6 days/week** (Mon–Sat 10–6, closed Sun; first open Wednesday 2026-09-30). Propagated in one session across skills (valley-pawn-context, directory-listing-monitor), Mac-side scripts/configs + scheduled-task prompts (backups `*.bak-pre-roanokewed-20261001`, `fleet/skill_backups/roanokewed-20261001/`), website (`website_backups_roanokewed_2026-10-01/`), Brevo (`brevo_backups_2026-10-01_roanokewed/`, announcement #78), GBP (pending review), Facebook Hours, Zoom queue 812, Chekkit, Publer posts, Chekkit SMS. Open listing logins in OPEN_ITEMS_REGISTER. See CHANGELOG 2026-10-01. | Joshua 2026-10-01: "update the Roanoke hours to be open wednesday just like culpeper ... all listings ... let the customer base know." |
| 2026-10-14 | **Waynesboro to 6 days/week** (Mon–Sat 10–6, closed Sun; first open Wednesday 2026-10-14). Joshua: "Wednesday should be included in everything." Wednesday = Culpeper + Roanoke + Waynesboro; Harrisonburg & Lexington stay closed Wed & Sun. Native gates + config + social facts updated (CHANGELOG 2026-10-14 "Waynesboro open Wednesdays — all gates"). Website, Brevo, GBP/BrightLocal, Zoom queue hours and cloud task prompts: see the follow-up entry below. |
| 2026-10-14 | **Waynesboro closes 5 PM Saturdays** (Joshua 2026-10-14: the 6-day-store rule applies) — Waynesboro now Mon–Fri 10–6, Sat 10–5, closed Sun, same as Culpeper & Roanoke; first affected Saturday 10/17. Done: native config/code + social validators, website (92 items + WPCode 1529/742/738), Zoom queue 806 hours + closed-hours greeting, eBay campaign builder, hiring caption, AI-search local copies. Not done: BrightLocal/listings (sign-in), Brevo templates (new script not on host allow-list), cloud task prompts, account skills. See CHANGELOG 2026-10-14 "Waynesboro hours public + Sat 5 PM". | Joshua 2026-10-14: "fix all this without me." |

---

| 2026-07-26 | **VP Ops Engine project opened** (`Projects/VP Ops Engine/BUILD_SPEC.md` v1.0). Goal: run all Tier-1 recurring analytics + Slack publishing with ZERO Claude in the runtime path (root cause: 7/23–25 credit outage silently stopped every Claude-engined task; Slack audit also found store rankings dead since 3/23 and the canonical aged-inventory post never shipped). Architecture: launchd + stdlib-Python jobs reusing Business Continuity common.py, Bravo pipeline CSVs, Command Center, and the Cloudflare dashboard. Additive only; existing tasks untouched; cutover per-job after shadow verification, Joshua flips each switch. daily-funds-verification excluded (healthy — do not touch). NOTE: #claude-notifications channel does not exist — failure alerts are DM-to-Joshua only (platform standard v2). | Joshua: "we need to build something standalone… completely independent of Claude, maintained and adjusted by Claude Code." |

| 2026-07-27 | **VP Ops Engine Wave 2 spec** (`Projects/VP Ops Engine/BUILD_SPEC_WAVE2.md` v1.0): Jobs H (weekly FPD), I (monthly analytics), J (gold trend — blocked on new `scrap-refining-dwt` pipeline handler, J-0). Connector three-lane policy codified: API lane portable to native; browser lane (Chekkit, BrightLocal, Amazon, QBO-UI) stays on Claude — headless-browser scripting rejected; judgment lane stays on Claude permanently. Wave-3 API-lane candidates noted: daily-clockin-check, email-analytics-weekly, weekly-timekeeping-analysis. | Joshua: next spec = #first-payment-default, #gold-trend-, #company-performance + settle the Chrome/connector question. |

| 2026-07-27 | **Jewelry Count Policy** created and published: counts done daily at open + close, Store Manager rotates the counting duty every-other-day with a designated alternate, closing count verified against Bravo sales/activity data same day. Drafted `Jewelry_Count_Policy.docx` (docx skill), posted to `#policy-announcements`, filed in the "Valley Pawn — Policies & Procedures" Drive folder (also re-issued the master Policies & Procedures doc to fold the new policy into the index — **note: old master-doc file (pre-update) not yet deleted from Drive, no delete/trash tool available this session, flagged for Joshua's manual cleanup**), Gusto e-signature rollout to all store staff in progress, and a reusable `policy-lifecycle` skill authored (draft -> publish -> Gusto e-sign -> update master doc/BUSINESS_OS.md) and sent to Joshua for saving in Settings -> Capabilities. | Joshua: jewelry counts must be verified against Bravo sales data daily; manager rotates counting duty every other day; publish + get all employees to sign via Gusto; keep policy manual current; turn this into a repeatable skill. |
| 2026-08-01 | Monthly capability drift audit run. Live scheduled-task list now ~138 named tasks (incl. one-shot/catchup tasks) vs 77 documented as of 2026-07-01 — registered ~36 additional NEW tasks (see 2026-08-01 addendum) that shipped since. Flagged 2 new state flips (`daily-intake-margin`, `daily-intake-prestage` — both enabled as of 2026-07-01, now `enabled:false`) in addition to the previously-flagged 8. `mcp__skills__list_skills` / `mcp__plugins__list_plugins` / `mcp__mcp-registry__list_connectors` returned empty in this session (environment quirk, not real drift) — cross-checked against the session's skill/plugin catalog instead and found 2 likely new plugin marketplaces (`data`, `human-resources`) not yet in Section 13.C; flagged, not confirmed. No skill delta required. | Scheduled `monthly-capability-drift-audit`, autonomous run. |
| 2026-08-03 | **Field Communication Standard v3** created (`Projects/Valley Pawn OS/FIELD_COMMUNICATION_STANDARD.md`) — governs every scheduled task posting to a team channel or employee DM: routing test (internal audit/process info never goes to the field), plain language only, no tool/system names, no file paths, ~100-word cap, no failure notices, no signature footers. Audit of 27 team-facing tasks found #jewlery-counts, #weekly-returns-summary, #company-performance, and #layaway-review as worst offenders (build-log/audit-report content reaching store staff); #google-reviews, #items-to-price, #deal-of-the-week were already clean models. All 27 task files updated to reference v3; 4 Tier-1 contradictions fixed (a file's body was posting failures to a team channel despite its own failure-routing rule saying not to); 5 worst output formats rewritten; `vp-hr-policy-monthly-sync` now DMs its audit summary to Joshua instead of posting it to #policy-announcements. New scheduled task `vp-comms-drift-monthly-check` (3rd of month) added to catch future drift. Known gap: the "Sent using Claude" post-signature is platform-injected, not prompt-controlled — could not be removed via task-file edits. | Joshua: "team getting only the data and information simple and concise without [jargon] should apply to all slack publications." |
| 2026-08-02 | **Bravo pull dedup audit + fix (Joshua: "make sure we aren't unnecessarily pulling from Bravo if the data exists in an existing pull").** Audited all Bravo-touching scheduled tasks (Cowork + native launchd) against actual output/trigger file timestamps. Found ONE confirmed live redundancy: `weekly-store-kpis` (Cowork, Mon 10:30 AM) was unconditionally dropping a fresh 5-store `end-of-month` trigger every Monday, even though the native `daily-loan-inventory-text` launchd job (runs every day incl. Monday, ~7:30 AM) already pulls the byte-identical cell/window/store-set (`end-of-month`, FIRST..YESTERDAY MTD, all 5 stores) ~3 hours earlier -- a duplicate live Bravo EOM cycle across all 5 stores every single Monday. Built new additive shared script `bravo_reuse_check.sh` in the Bravo Data Extraction folder (check-before-trigger: given a cell/date/ext/store-list, reports FRESH/STALE/MISSING per store by checking `output/` mtime+size, exit 0 only if all fresh) and wired it into `weekly-store-kpis/SKILL.md` as a new STEP 2.5 (backup saved as `SKILL.md.bak-pre-reuse-check-20260802`) -- if daily-loan-inventory-text's morning pull is still fresh, weekly-store-kpis now skips its own trigger drop entirely and reads the existing files. No existing AHK handler, dispatch table, or hardened task (per Rule 4's named list) was touched. Everything else audited (monday-bravo-combined-run, daily-funds-verification, asset-recovery-daily-refresh, layaway-yield-weekly, sales-tax-monthly-update, monthly-analytics-report/-prestage, jewelry-count-reconciliation, dashboard-data-collector, monthly-employee-sales-rankings, etc.) was already either non-overlapping (different cell/store/date) or already reuse-first (asset-recovery-daily-refresh, layaway-yield-weekly, sales-tax-monthly-update, monthly-analytics-report all confirmed already doing check-before-pull correctly -- no changes needed there). | Joshua: audit + fix unnecessary duplicate Bravo pulls, act don't just report. |
| 2026-08-14 | **Jewelry Category Standard** created and published (`policy-lifecycle` skill, house format): jewelry write-ups in Bravo must use exactly 5 grouped categories — Pendants (Pendants+Charms+Brooches), Necklaces (Chains+Necklaces), Rings, Earrings, Bracelets — from the 8 permitted underlying Bravo categories (Pendants, Charms, Brooches, Chains, Necklaces, Rings, Earrings, Bracelets). Scrap only for non-sale items; Miscellaneous Jewelry banned outright. Drafted `Jewelry_Category_Standard_2026-08.docx`/`.pdf` (house format, 1 page, verified via rendered PNG), filed in the Policies & Handbook Drive folder, master "Valley Pawn — Policies & Procedures" Drive doc re-issued as Policy #4 with the index corrected to also show the previously-unindexed Policy #3 (Jewelry Count) — **note: 2 older superseded copies of the master doc remain in Drive (ids `1E1sJzUEMdI-Fb-nTt-59VfGRVFAuIr5KlVYXkvJSnwI`, `13jivHrPdpkYyyPYDuGTFiSz_nuFnzrMIizSagSPkOGM`), no delete tool available, flagged for Joshua's manual cleanup**. Directly addresses a confirmed live gap found by `jewelry-count-reconciliation`/`jewelry-onhand-nightly-compare` (2026-08-12/13 runs): Roanoke's Pendants report was undercounting because pendant-type pieces were being entered under Charms. Gusto e-signature send to all 17 active employees **BLOCKED — Gusto session logged out, needs Joshua's one-time login/passkey**; Slack announcement to #policy-announcements drafted, held pending Joshua's standing sign-off-before-posting rule. | Joshua: standardize jewelry category grouping for consistency across all 5 stores — "no jewelry should be written up outside of these categories in Bravo and be on the sales floor." |
| 2026-08-21 | **Both pending policy e-signatures COMPLETED via Gusto** (Joshua logged in once via Touch ID; everything else autonomous). (1) **Store Email Password Policy** sent to all 20 current team members + all future hires (onboarding packet) — first send (template 7987123) shipped with a corrupted embedded bold font (title/banner/labels unreadable; caught by comparing the Gusto render to a local render of the source PDF), archived and re-sent clean as template 7987679 with per-chunk SHA-256 verification (final upload hash-matched the source byte-for-byte). (2) **Jewelry Category Standard** — the 8/14 "BLOCKED on Gusto login" item is closed: a send (template 7987371) already existed from earlier on 8/21 with one signature in; a duplicate created this session (7987486) was archived, leaving exactly one signing request per person. Verified against real output: Team artifacts shows one "Needs signing" row per person per policy. New `gusto-access` skill saved (session/passkey reality + full proven e-sign flow incl. the step-3 PDF-preview CDP workaround) so future Gusto work costs Joshua at most one touch. | Joshua: "get the gusto thing done you know how to do this without me" / "make sure you note that in a gusto access skill, it wastes tons of my time logging you into gusto." |
| 2026-09-01 | Monthly capability drift audit run. Live-enabled scheduled-task set (148) matched the LIVE-STATE block's auto-refresh exactly — zero undocumented new enabled tasks this run (the daily `business-os-daily-refresh` job now absorbs most of this job's old work). Found: 1 new state flip (`wordpress-token-keepalive`, documented A, now disabled); 8 previously-active taskIds now fully absent from the live registry, not just disabled (`weekly-payroll-to-qbo`, `weekly-valley-pawn-email-campaign`, `weekly-new-deal-request`, `distributor-setup-monitor` — escalated from prior "disabled" flags to "gone" — plus `fb-token-health-check-daily`, `daily-ffl-transfer-check`, `ffl-web-form-to-slack`, `vsp-nics-fee-monthly-check`, the last 3 possibly superseded by live `ffl-transfer-email-responder`/`nics-monthly-ranking`/`nics-weekly-mtd-ranking` — unconfirmed, see addendum). `list_skills`/`list_plugins`/`list_connectors` returned empty a third consecutive audit (07-01, 08-01, 09-01) — now treated as this session type's normal behavior rather than a quirk; cross-checked ~19 new individual skill names against the session's own skill catalog instead (all covered at the `anthropic-skills` bundle level per Section 13.C, no table edit needed). Enhanced the Section 13.A QuickBooks Online row additively — live connector tool surface is far broader than documented (full Payroll/Sales/Lending/AP-AR-aging/P&L-generator write tools), flagged for awareness and a future expert-review-board pass, not yet built on. Confirmed (again) that `#claude-notifications`, the task's own posting target since 2026-06-29, still does not exist in Slack (first noted 2026-07-26) — posted this month's summary to Joshua's DM instead; recommend either creating the channel or repointing the task. No skill delta staged. | Scheduled `monthly-capability-drift-audit`, autonomous run. |
| 2026-09-02 | **Drug-Free Workplace & Firearms Safety Testing Policy** drafted and published (`policy-lifecycle` skill, house format) in response to Joshua: "we need to start testing for cannabis within gusto." Legal research first (Rule 12/HR-lawyer review, not just drafting): Virginia has no general restriction on employer drug testing and Code of Virginia § 40.1-27.4's medical-cannabis employment protection expressly excludes positions that are safety-sensitive or otherwise regulated by outside authorities — federal law (18 U.S.C. § 922(g)(3)) bars any unlawful controlled-substance user, marijuana included, from possessing/handling firearms, and Valley Pawn as the FFL holder carries the compliance exposure for a prohibited person handling firearms inventory. Policy: every job offer is contingent on a pre-employment THC-inclusive drug screen; anyone in a firearms/ammunition/4473-handling role (effectively all store-level staff) is tested at hire and again on reasonable suspicion or post-incident; a VA medical cannabis card does not exempt firearms-handling roles; refusal = positive. Drafted `Drug-Free_Workplace_Cannabis_Testing_Policy.docx`/`.pdf` (1 page, house format, verified via rendered PNG), saved to the Human Resources project folder. **BLOCKED:** the Drive-hosted master "Valley Pawn — Policies & Procedures" doc could not be re-issued this session — `create_file` to Drive was refused twice by the auto-mode action classifier (reason: "Blocked by classifier," no further detail) — so Policy #7 is drafted and ready but not yet folded into the Drive master index; flagged in the Open Items Register for Joshua or a future session to complete manually or retry. Gusto e-signature distribution and the actual Checkr/Gusto background-check ordering mechanism are separately gated on (a) Joshua's one-time Touch ID login and (b) his explicit go-ahead before committing to a paid Checkr drug-screening package, per the standing "no unapproved purchases" rule — not done autonomously this session. | Joshua: "we need to start testing for cannabis within gusto." |
## Section 12 — How To Update This Document

When something ships or a constraint changes:

1. **New scheduled task / skill / pipeline cell** → add to the matching Domain section's table (Section 2)
2. **New saved Bravo report** → add to Section 4 handlers table
3. **New Operating Rule** → add to Section 5 with numbered rule
4. **New project folder** → add to Section 10
5. **Gap filled** → strike through the gap line in the relevant domain; consider adding to Change Log
6. **Backlog reordered** → update Section 9

7. **New MCP connector / plugin / skill becomes available** → add to Section 13 (Tooling &
   Capability Inventory). This is the "stop re-explaining what we have access to" step.

**End-of-session update ritual (do this before you wrap any build/fix session):**
1. Did this session add or change infrastructure (task, skill, pipeline cell, report, connector,
   plugin, folder, rule)? If yes → register it the same session (Rule 14).
2. BUSINESS_OS.md is editable from any session that has the `Valley Pawn OS` folder connected —
   edit it directly and additively (never delete others' entries).
3. **Skill files are NOT editable from a session** (read-only cache). When a *skill* needs new
   facts, stage a `*_DELTA_<date>.md` patch file in the `Valley Pawn OS` folder and tell Joshua to
   apply it in **Settings → Capabilities**. (Pattern already used: `VALLEY_PAWN_CONTEXT_DELTA_2026-06-22.md`.)
4. Add a one-line Change Log row (Section 11).

**Where this doc lives:**
- Canonical: `/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/BUSINESS_OS.md`
- Future: consider also referencing from `valley-pawn-context` skill so it's auto-loaded every session

---


---

## 2026-06-19 ADDENDUM — Social Media Stack Expansion

_Applied automatically by Claude per Joshua directive 2026-06-19. Source: /Refine Social Media/BUSINESS_OS_REGISTRATION_DELTA.md_

# BUSINESS_OS.md — Registration Delta (2026-06-19)

This file is an **additive patch** to `/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/BUSINESS_OS.md`. It registers every new domain, account, platform, script, file, and skill that landed during the 2026-06-19 social media build, per the enterprise-map rule (Joshua's directive).

**How to apply:** copy each section below into the corresponding section of BUSINESS_OS.md. All additions are additive — no existing entries are removed or modified (Rule #4).

---

## 1. New external domains / URLs to register

| Domain / URL | Purpose | Status | Owner | Notes |
|---|---|---|---|---|
| `follow.thevalleypawn.com` | Branded subdomain for Publer Linkie page (in-store QR card destination) | Planned (DNS task #48) | Valley Pawn | CNAME → Publer Linkie host (look up in Publer Linkie settings once page is built) |
| `x.com/valleypawnva` | Brand X (Twitter) account — display name "Joshua Davis," handle @valleypawnva, intentional conservative-demographic strategy | Live (logo + bio + first post live 2026-06-19) | Joshua | Posts as Joshua, not as a brand handle |
| `instagram.com/valley_pawn` | Brand Instagram account | Live (logo swapped 2026-06-19 from V-mark to full landscape) | Joshua | |
| `tiktok.com/@thevalleypawn` | Brand TikTok account (Phase 2 reel pipeline target) | Live (logo set 2026-06-19) | Joshua | Live-selling planned per giveaway-strategy memory |

## 2. New software platforms registered

| Platform | Role | Tier / Cost | Auth | Replaces |
|---|---|---|---|---|
| **Publer** | Social media publishing layer (all 9 accounts) + analytics + Linkie (Link-in-Bio) | Business tier, $50/mo (all pages included) | Bearer-API token in `publer_config.json` | Direct Meta Graph API path (now LEGACY); `facebook-post` skill (now LEGACY); 8 disabled scheduled tasks (now LEGACY — see vp-social-publisher SKILL) |
| **Publer Linkie** | One-page "follow Valley Pawn everywhere" hub at follow.thevalleypawn.com | Included in Publer Business | Same as Publer | New capability — no prior tool |

## 3. New connected social accounts (Publer workspace `6a358d48fe216c70f7e65d4e`)

All 9 accounts mapped in `publer_accounts.json`:

- **Brand FB** (`6a3596d6fe216c70f7e6726c`) — Valley Pawn brand Page
- **BrandIG** (`6a35979ebbd130d6e889c0bb`) — @valley_pawn
- **BrandTikTok** (`6a359ca0bbd130d6e889cb78`) — @thevalleypawn ⬅ NEW 2026-06-19
- **BrandTwitter** (`6a359c454dd914c27c77f9c5`) — @valleypawnva ⬅ NEW 2026-06-19
- **Culpeper** (`6a3596d3fe216c70f7e67261`)
- **Harrisonburg** (`6a3596d807e1b3bf83f1c379`)
- **Lexington** (`6a3596d4fe216c70f7e67266`)
- **Roanoke** (`6a3596d2bbd130d6e889bf58`)
- **Waynesboro** (`6a3596d789dea67771497918`)

## 4. New scripts / Python modules (in `/Refine Social Media/`)

| File | Role | Depends on |
|---|---|---|
| `publer_client.py` | Single source of truth for ALL Publer API calls. Bulk/networks payload structure (per Publer API docs). Includes `schedule_post`, `job_status`, `wait_for_job`, `post_insights` | `publer_config.json`, `publer_accounts.json`, `requests` |
| `vp_social_publisher.py` | Manifest executor — reads approved-manifest JSON, routes items to correct accounts via routing tier, calls Publer API hands-off | `publer_client.py` |
| `friday_close_engagement_publer.py` | Publer-routed engagement analytics for Friday close (replaces direct Meta Graph API path) | `publer_client.py` |
| `friday_close_engagement.py` | LEGACY — direct Meta Graph API version. Preserved as fallback. Not actively called. | — |

## 5. New skills / planned skill files

| Skill | Location | Status |
|---|---|---|
| `vp-social-publisher` | `/Users/joshuadavis/Documents/Claude/Projects/Refine Social Media/vp-social-publisher_SKILL.md` | Drafted 2026-06-19. **Joshua: add this to Settings → Capabilities so it becomes a real skill.** Currently lives as a stub file. |
| `vp-brand-studio` | Existing | Needs additive update with X + TikTok voice notes (task #36) — Joshua to edit in Settings |
| `expert-review-board` | Existing | Needs PERMANENT seat: "Pawn shop executive/operator" on every Valley Pawn board (rule saved to memory, but skill file needs Joshua to add in Settings) |
| `valley-pawn-context` | Existing | Should reference the new X / IG / TikTok handles + Publer as publishing layer + $100/mo giveaway program |

## 6. New folder structure (`/Refine Social Media/`)

```
Refine Social Media/
├── brand_assets/                              # 2026-06-19 — for X/IG/TikTok profile setup
│   ├── valley_pawn_profile_1080.png           # 1080×1080 square logo (X/IG/TT profile)
│   └── valley_pawn_x_header_1500x500.png      # X header banner
├── Meta Business Verification/                # 2026-05-26 — for Meta business verification submission
├── publer_config.json                          # API auth + workspace_id
├── publer_accounts.json                        # store_key → Publer ID mapping (9 accounts)
├── publer_client.py                            # Publer API client (bulk/networks payload)
├── vp_social_publisher.py                      # Manifest executor
├── vp-social-publisher_SKILL.md                # Stub skill — install via Settings
├── friday_close_engagement.py                  # LEGACY direct-Meta
├── friday_close_engagement_publer.py           # Publer-routed engagement analytics
├── BUSINESS_OS_REGISTRATION_DELTA.md           # THIS FILE — additive patch for BUSINESS_OS.md
├── REFINE_SOCIAL_MEDIA_INDEX.md                # Folder index for future Claude sessions
└── (various playbook + report markdown files)
```

## 7. New scheduled tasks (planned, additive)

| Task | Cadence | Purpose | Status |
|---|---|---|---|
| `vp-content-batch-weekly` | Sun 8 PM | Generate weekly content + auto-publish via vp_social_publisher.py + Publer | Existing — needs verification it fires hands-off (task #45) |
| `vp-giveaway-monthly-draw` | Last day of each month | Draw random row from Brevo entries list, email winner, generate announcement post | NEW — to build (task #47) |
| `reel-comment-alert` | Trigger: 30 min after Meta post publish | DM Joshua + Lainie with comment digest + draft replies | Existing — keep using |

## 8. Strategic rules added (2026-06-19)

- **Rule 11** (existing): Social media publishing routes through Publer.
- **Rule 12** (NEW): Every expert-review-board panel for Valley Pawn must seat a pawn shop executive/operator as a permanent member.
- **Rule 13** (NEW): Social media adoption incentive is a $100/month giveaway with email-capture entry, not per-transaction discount. VA-compliant Official Rules required.
- **Rule 14** (NEW): All NEW domains, accounts, platforms, scripts, and folders must be registered additively in BUSINESS_OS.md the same session they're created.

## 9. Change log entry

```
2026-06-19 — Social media stack expansion + adoption infrastructure
  - Connected X @valleypawnva, TikTok @thevalleypawn to Publer workspace
  - Replaced direct Meta Graph API path with Publer (vp_social_publisher.py + publer_client.py)
  - Fixed Publer API payload (bulk/networks structure per Publer docs)
  - Set brand identity (logo + header + bio) on X, IG, TikTok
  - First X test post published successfully via Publer UI
  - Pawn shop operator added as permanent board seat (rule #12)
  - $100/month giveaway model adopted (rule #13)
  - Planned: follow.thevalleypawn.com subdomain → Publer Linkie page
  - Planned: in-store QR counter cards (5 stores, Amazon premade ~$50)
  - Deprecated 6 Meta-direct-API tasks (now obsolete via Publer)
```

---


---

## 2026-06-19 ADDENDUM 2 — WordPress + Plan Upgrade

**New account added:** BrandBlog (Valley Pawn WordPress.com site at thevalleypawn.com)
- Publer ID: 6a393e159231ae095ada7b6a
- Provider: wordpress_oauth → posts as `wordpress` network in Publer API

**Plan change:** Publer Business tier upgraded from 9-account ($50/mo) to 10-account ($63/mo). Joshua: $13/mo upgrade to keep all stores in hands-off auto-publish while adding the SEO compound channel. Free trial in effect at upgrade time.

**Routing update (vp_social_publisher.py):**
- `brand` tier now fans out to: Brand FB + BrandIG + BrandTwitter + BrandBlog (4 channels, was 2)
- `fan-out` tier now includes BrandTwitter alongside existing 7 channels
- `BrandBlog` NOT in fan-out (SEO quality > quantity, blog stays cornerstone-only)
- `BrandTikTok` still excluded from both tiers (video-first, awaits vp-reel-pipeline)

**New rule:** Default to upgrade tier over channel drop when SaaS automation hits its limit ([[feedback-dont-cheap-out-on-automation-slots]] memory).

---


---

## 2026-06-22 ADDENDUM 3 — Linkie + DNS Setup

**6 Linkie pages built** (linkie.bio):
- /valley_pawn (BRAND master, 7 links: FB + IG + X + TikTok + YouTube + Website + Blog)
- /valleypawn_lexington (1 link: Lexington FB)
- /valleypawn_roanoke (1 link: Roanoke FB)
- /valleypawn_harrisonburg (1 link: Harrisonburg FB)
- /valleypawn_waynesboro (1 link: Waynesboro FB)
- /valleypawn_culpeper (1 link: Culpeper FB)

**DNS CNAME added in WordPress.com:**
- follow.thevalleypawn.com → app.linkie.bio
- Verified live via dig + 8.8.8.8

**Outstanding:** custom domain registration on Linkies side (may need Linkie paid plan). Until done, QR cards work via linkie.bio/... direct URLs.

**6 counter card PDFs** generated at /Refine Social Media/counter_cards/ ready to print on 5x7 cardstock.

---


---

## 2026-06-22 ADDENDUM 4 — PERMANENT Landing-Page Architecture (Option D)

After board review (pawn-shop seat + web-infra seat), the QR-destination architecture was upgraded from Linkie-hosted to **self-hosted on thevalleypawn.com**. This is the permanent solution. Linkie pages stay as the secondary tier.

**PRIMARY landing pages (thevalleypawn.com WordPress):**
- thevalleypawn.com/follow — brand master (all-locations)
- thevalleypawn.com/lexington
- thevalleypawn.com/roanoke
- thevalleypawn.com/harrisonburg
- thevalleypawn.com/waynesboro
- thevalleypawn.com/culpeper

Built via WP REST API in one batch (POST /wp-json/wp/v2/pages, page IDs 748–753). Each page has: Valley Pawn header, family-owned tagline, $100/month giveaway callout, email-capture placeholder (Brevo embed TBD), large store-specific FB CTA, social buttons row (IG/X/TikTok/YouTube), website link, and Find Another Store footer.

**SECONDARY tier (linkie.bio — fallback + IG bio link):**
- linkie.bio/valley_pawn (brand master, 7 social links)
- linkie.bio/valleypawn_lexington (and 4 more store Linkies, 1 FB link each)

**DNS:**
- thevalleypawn.com → existing WP A record
- follow.thevalleypawn.com → CNAME app.linkie.bio (fallback / IG bio link path; Linkie custom-domain setup pending)

**Counter card QR codes** now encode thevalleypawn.com/{store} URLs (regenerated 2026-06-22).

**Why this is permanent (per board):** (1) $0 ongoing cost — uses owned infra; (2) zero third-party dependency on primary path; (3) every visit builds thevalleypawn.com SEO; (4) full marketing flexibility (A/B tests, seasonal promos, inline deals); (5) editable by Joshua/Lainie in WordPress.

**Rule 15 (NEW):** Owned-infrastructure paths beat rented SaaS paths for any customer-facing destination that needs to last >1 year. The default is build-on-WordPress, not rent-on-Linktree-clone.

---


---

## 2026-06-22 ADDENDUM 5 — Brevo Giveaway Form + WP embed

**Brevo signup form created:**
- Name: $100 Monthly Giveaway Entry
- Form ID: 6a396f870ded3d8920b69c63
- Contact list (new): Giveaway Entries (Your First Folder)
- Confirmation: No confirmation email (instant entry, lowest friction)
- Success message: Youre entered! Winners are drawn the last day of each month — check your email.
- Share URL: https://7e2d5125.sibforms.com/serve/MUIFAO...

**Embedded on all 6 WP landing pages** (IDs 748–753) via WP REST API PUT — replaced the placeholder div with Brevo iframe. Verified rendering live on /lexington.

**Monthly draw flow now end-to-end:**
1. Customer scans store QR card → lands at thevalleypawn.com/{store}
2. Drops email in Brevo form → enters Giveaway Entries list
3. Last day of month: giveaway_monthly_draw.py pulls list, picks winner, generates announcement
4. vp_social_publisher.py publishes winner post across FB / IG / X / WordPress (brand routing tier)
5. Next month resets — entries from new period only

---


---

## 2026-06-22 ADDENDUM 6 — Public-Facing Audit + Architecture Cleanup

**Scope:** First comprehensive audit of all public-facing surfaces (Big-5 directories + socials + WordPress + Brevo + eBay) against the canonical NAP in valley-pawn-context. Triggered by Joshua's "have we done a full review of all our pages to make sure information and branding is correct on all, all channels?"

### Audit checked and findings

**✅ Clean across the board:**
- Google Knowledge Panels — all 5 stores: name, address, phone, hours (6PM close), website — correct
- WordPress location pages (Lexington, Roanoke, Harrisonburg, Waynesboro, Culpeper) — all 5 phones correct, no Dixie Pawn references, full 5-store directory present
- Instagram @valley_pawn — bio + link clean
- TikTok @thevalleypawn — bio matches brand voice ("Virginia's modern pawn shop. Fair deals + 30-day warranty. Family-owned since 2014.")
- X @valleypawnva — display name "Valley Pawn" (the recent Joshua-name rename stuck)
- Roanoke "Suite C" — confirmed present on Google Knowledge Panel

**⚠️ Drift / chronic issues surfaced:**
1. **Bing Harrisonburg** still shows "Dixie Pawn, Inc - Harrisonburg Va" alongside Valley Pawn. Chronic per directory-listing-monitor skill — needs Bing Places admin push.
2. **MapQuest Lexington** shows stale "439 East Nelson St" in secondary search results (aggregator drift; Google's actual GBP is correct at 125 Walker St).
3. **brightlocal-weekly-sync-alerts-check** scheduled task is currently DISABLED (enabled: false). This is why drift went undetected weekly.

### Fixes shipped in this session

1. **follow.thevalleypawn.com SSL error → FIXED.** Deleted the broken `CNAME follow → app.linkie.bio` record in WordPress.com DNS. Subdomain now returns NXDOMAIN cleanly instead of an `ERR_SSL_VERSION_OR_CIPHER_MISMATCH` browser warning. No customer-facing path is affected:
   - Counter card QR codes point to `thevalleypawn.com/{store}` (primary)
   - IG bio link points to `thevalleypawn.com` (root)
   - Per Addendum 4 the architecture had already migrated to self-hosted primary
2. **Harrisonburg "Ste 22" truth resolved.** Joshua confirmed: 1790 East Market Street, **Ste 22**. Google + WordPress JSON-LD both already showed Ste 22; canonical NAP in valley-pawn-context skill did NOT. Delta patch staged at `/Users/joshuadavis/Documents/Claude/Projects/Valley Pawn OS/VALLEY_PAWN_CONTEXT_DELTA_2026-06-22.md` for Joshua to apply via Settings → Capabilities.

### Outstanding from this audit (carries forward)

- **Bing Harrisonburg "Dixie Pawn" push** — needs Bing Places admin OR BrightLocal session push. Tracked in Tasks.
- **BrightLocal session** — Joshua's active session is on a separate Chrome window not visible to the MCP. Pending: Joshua moves the session into the MCP-driven tab OR signs in once for me to drive multi-directory analysis.
- **Apple Maps, Yelp deep-checks** — anti-bot blocks on curl; require Chrome browser session for full inspection. Top-5 audit deferred to BrightLocal completion.
- **eBay store audit** — not yet checked.
- **Brevo email templates** — not yet audited; require login.
- **YouTube channel** — not yet checked.

### Re-enable consideration (decision held until BrightLocal session is in)

The `brightlocal-weekly-sync-alerts-check` task is currently disabled (B status per BUSINESS_OS Section 2 Domain 4). After today's BrightLocal-driven audit completes, the expert review board should weigh re-enabling — likely needs a session-refresh shim built first since BrightLocal sessions expire and the task hasn't run in weeks.

### Rule 16 (NEW)

**Subdomain deletions are safer than broken-SSL subdomains** when no customer-facing path depends on them. An NXDOMAIN ("Server not found") is a cleaner failure than `ERR_SSL_VERSION_OR_CIPHER_MISMATCH` (which trains customers to bypass security warnings). Before keeping a subdomain CNAME, verify (a) the destination resolves cleanly with valid SSL and (b) something owned and customer-facing actually depends on it.

---

## Section 13 — Tooling, Connectors & Capability Inventory (2026-06-29)

> **Why this section exists.** A fresh session does not automatically know which tools, MCP
> connectors, plugins, and skills are already wired up. Without this, every session re-discovers
> (or re-asks) the same thing. This is the durable answer to *"what do I already have access to?"*
> Treat it as a **thin, stable snapshot** — the volatile detail lives behind the live queries at
> the bottom. When this list and a live query disagree, **the live query wins.**

### Rule 0 — MCP-first (carries Joshua's global instruction)
Always reach for a **native MCP connector** before Chrome, computer-use, or osascript. Order of
preference for any task: **(1) dedicated MCP connector → (2) Claude-in-Chrome (web app, no MCP) →
(3) computer-use / osascript (native desktop, Bravo pipeline folder).** Only drop to a lower tier
when the tier above genuinely can't do it. *(This is why `daily-clockin-check` moved Gusto-MCP-first
on 2026-06-10 and why `weekly-timekeeping-analysis` is a migration candidate — see Domain 2.)*

### A. Native MCP connectors (business data — use these first)
| Connector | Use it for | Notes |
|---|---|---|
| **Slack** | All channel posts, DMs, search, canvases | Every automation reports here; primary human-facing output |
| **Gmail** | Read/search threads, drafts, labels (jdavis@fcfpawn.com) | MM-scan, distributor monitor, supply requests all read Gmail |
| **Google Calendar** | Events, scheduling | |
| **Google Drive** | Read/write/search Drive files, Sheets exports | Reports + minutes land here |
| **Gusto** | Employees, payroll, time records, comp | MCP returns real-time shift data now (the old "empty" caveat is gone) |
| **DocuSign** | Envelopes, templates, agreements | Bald Rock contracts; `send-guest-contract` |
| **Canva** | Designs, brand templates, export | Asset wrap stage (`vp-asset-compose`) |
| **QuickBooks Online** | Books, P&L, categorization | ⚠️ TWO accounts — `zapvp1@me.com` is READ-ONLY (Rule 5). **Expanded 2026-09-01:** the live QBO connector tool surface is far larger than this one-liner implies — it now includes full Payroll (employees, payslips, timeoff, deductions, contracts, work locations), Sales (invoices, estimates, payment links, recurring invoices), Lending (loan search/estimate), AP/AR aging, Balance Sheet, Cash Flow, P&L generators, industry benchmarking, and product/customer catalog management. This fills several previously-documented Domain 3 gaps (real-time P&L, AR aging tracker) but also means the connector can now WRITE invoices/payroll/customers, not just read books — any new automation built on these write tools should go through the same dual-account discipline (Rule 5) and get an expert-review-board pass before going live, since it's money/customer-facing. Not yet used by any documented task — flagged for awareness, not yet built on. |
| **Brevo** | Email lists, campaigns, signup forms | Giveaway form `6a396f870ded3d8920b69c63` |
| **WordPress.com** | thevalleypawn.com pages/blog (REST) | Landing pages 748–753, blog publisher |
| **eBay** | Online-sales listings, orders | |
| **Indeed** | ⚠️ CORRECTED 2026-07-23: registry connector is job-seeker search ONLY (`search_jobs`, `get_job_details`) and is NOT installed — it cannot post jobs, read applications, or access resumes. Employer side (posting, applicant review, candidate messaging) runs via Claude-in-Chrome on employers.indeed.com per Rule 0 fallback. Connector useful only for wage/posting benchmarking. | Hiring |
| **GoDaddy** | Domain availability/registration | |
| **Tax (Aiwyn / Column)** | Tax calc, jurisdictions, return PDFs | Quarterly/EOY prep handoff |
| **Reviews/Reputation** | Category + overall review summaries, action plans | Reputation analytics |
| **Travel** (Kiwi.com, lastminute.com) | Flights / hotel packages | Personal/ad-hoc |
| **MCP Registry** | Discover + suggest new connectors | Use when a task implies an app we may not have yet |
| **HeyGen** | AI avatar/video generation | **NEW 2026-11-01** — surfaced in live `mcp_connections` on 2 live scheduled triggers (`Social outbound engagement (daily)`, `Social campaign scorecard`); not referenced by any documented task/skill yet. Flagged for awareness, not built on. |
| **Apple Mail** (native MCP) | Read/send via Apple Mail | **NEW 2026-11-01** — distinct from the `texting-and-icloud-mail` skill's desktop-bridge approach; now also surfaces as its own native MCP connector in live `mcp_connections`. Overlap with the skill not reconciled this run — flagged. |
| **BrightLocal** | Local-SEO / listings API (locations, rankings) | **CONFIRMED LIVE 2026-11-01** — CHANGELOG previously noted a trial API key + a remote-MCP option ("the long-term route for Claude sessions"); now surfaces in live `mcp_connections`, so treated as connected. **UPDATE 2026-12-01:** live `ListConnectors` now shows `installState: needs_reconnect`, `connected:false` (session lapsed again) — flagged, not removed; re-check next month. |
| **Turo** | Car-rental search (`search_vehicles`) | Resolves the 2026-10-01 "vehicle-search MCP, purpose unclear" flag — identity confirmed via `SearchMcpRegistry` this run. `installState: needs_reconnect` (session expired), `connected:false`. Purpose for Valley Pawn / Bald Rock / personal still unclear — flagged, not reconnected or removed. |
| **PubMed** | Biomedical literature search | **NEW 2026-11-01** — surfaced in live `mcp_connections`. No tie to Valley Pawn or Real Estate found; most likely Domain 3 (Personal / Health Optimization) tooling bleeding into the shared connector list. Flagged for awareness only. |
| **Trivago** | Hotel/accommodation metasearch | **NEW 2026-12-01** — surfaced live (`installState: connected`, `enabledInChat: true`). No tie to any of the 3 domains found this run (possibly personal travel). Flagged for awareness only, not built on. |
| **PocketSmith Complete Access** | Bank-feed transaction search/categorization, budgets, cashflow | **NEW TO SECTION 13.A 2026-12-01** — already in live use by the `payment-verification` skill and the `locality-tax-reply-monitor` trigger (Wells Fargo Business Checking ...2797), just never had a row here. Documenting retroactively, no behavior change. |
| **Zapier** | Cross-app automation (9,000+ apps) | **NEW 2026-12-01** — surfaced live but `installState: connect_incomplete`, `connected:false`. Not usable yet. Flagged for awareness only. |
| **HealthEx** | Health records connector | **NEW 2026-12-01** — surfaced live but `installState: connect_incomplete`, `connected:false`. Likely Domain 3 (Personal/Health) tooling, not Valley Pawn. Flagged for awareness only, not usable yet. |

### B. Local / desktop control MCPs
**Control your Mac** (`osascript` — required for the Bravo pipeline folder, which is outside the
sandbox) · **Claude in Chrome** (web apps via saved passwords — never ask Joshua to log in, Rule 2)
· **computer-use** (native-app desktop control) · **scheduled-tasks** (`mcp__scheduled-tasks__*`) ·
**pdf-viewer** · plus local app bridges seen this session: **Apple Notes**, **iMessage**, **Word**.

### C. Installed plugin marketplaces (skill bundles available via the Skill tool)
| Plugin | What it adds | VP relevance |
|---|---|---|
| **anthropic-skills** | The custom Valley Pawn OS bundle (all `vp-*`, `bravo-*`, `qbo-*`, loan/inventory/property skills + `enterprise-map`, `expert-review-board`) | **Core — this is our business** |
| **small-business** | Cash-flow, invoice-chase, month-end, payroll plan, tax, campaigns | **High — built for SMBs like VP** |
| **finance** | Close mgmt, reconciliation, journal entries, financial statements, variance | High — pairs with QBO work |
| **marketing** | Campaign plan, content, SEO audit, brand review, email sequences | High — pairs with Brevo/Publer |
| **legal** | Contract review, NDA triage, compliance check, signature routing | Medium — vendor/lease contracts |
| **operations** | Runbooks, process docs, risk register, vendor review, status reports | Medium — SOPs for the 5 stores |
| **productivity** | Memory management, task tracking | Medium |
| **customer-support** | Ticket triage, escalation, KB articles, response drafting | Medium |
| **sales / zoominfo / vpai** | Pipeline, forecasting, prospecting, B2B contact data | Low for retail pawn; situational |
| **product-management** | PRD/spec, roadmap, sprint planning | Low |
| **twilio-developer-kit** | SMS/voice/WhatsApp build kit | Future — customer comms |
| **slack-by-salesforce** | Channel digests, search, announcements | Utility |
| **pdf-viewer** | Interactive view / annotate / sign / fill | Utility |
| **cowork-plugin-management** | Build/customize new plugins | Meta |

Document creation skills (always available): **docx, xlsx, pptx, pdf**.

### D. Live-truth queries (run these instead of trusting the snapshot above)
- **Skills:** `mcp__skills__list_skills` — what's installed right now
- **Plugins:** `mcp__plugins__list_plugins` — installed marketplaces
- **Scheduled tasks:** `mcp__scheduled-tasks__list_scheduled_tasks` — the real cadence + enabled state (the authority; ~per Section 2 but verify live)
- **New connectors:** `mcp__mcp-registry__search_mcp_registry` — when a task needs an app we may not have
- **Deferred tools:** the session's tool registry surfaces connector tools by ID; load with `ToolSearch` before calling

### E. What this section deliberately does NOT freeze
Connector tool *names/IDs*, exact scheduled-task counts, and per-plugin skill lists drift fast.
This section records the **stable facts** (which connectors are authorized, the MCP-first order,
which plugins are installed and how relevant they are). For anything volatile, run a query in D.

---

## 2026-07-01 ADDENDUM 7 — Monthly Capability Drift Audit

_Autonomous run of `monthly-capability-drift-audit`. Additive registration of infrastructure that shipped since the last full map. No existing rows modified; nothing removed._

**Live counts (2026-07-01):**
- **Scheduled tasks:** 77 total (~35 enabled / ~42 disabled). Up from 58 documented on 2026-05-20.
- **Installed plugin marketplaces:** 16 — matches Section 13.C exactly (anthropic-skills, small-business, finance, marketing, legal, operations, productivity, customer-support, sales, zoominfo, vpai, product-management, twilio-developer-kit, slack-by-salesforce, pdf-viewer, cowork-plugin-management). **No change.**
- **Connectors:** Section 13.A stable-fact snapshot still accurate (Slack, Gmail, GCal, GDrive, Gusto, DocuSign, Canva, Indeed, GoDaddy, Tax, Reviews/Reputation, Travel, MCP Registry all live this run). QBO / Brevo / WordPress / eBay were not surfaced as native MCP tools in this headless run — **retained, not removed** (likely driven via web-app/REST skills rather than a native MCP, or simply not authorized in this session). Verify next run before treating as drift.

### NEW scheduled tasks (live but not in Section 2 / prior addenda) — registered here

| Task | State | Cadence | Likely domain |
|---|---|---|---|
| `vp-weekly-spot-price-update` | enabled | Daily 4:09am | Marketing/Inventory (metals pricing) |
| `bald-rock-monday-briefing` | enabled | Mon 4:09am | Property |
| `bald-rock-guest-reviews` | enabled | Daily 11am | Property — **fills the Domain 8 guest-review-monitoring gap** |
| `fb-token-health-check-daily` | enabled | Daily 3:10am | Marketing (Meta token watchdog) |
| `email-analytics-weekly` | enabled | Fri 3:04am | Marketing — **fills the "monthly email performance digest" gap** |
| `asset-recovery-daily-refresh` | enabled | Daily 7:17pm | Ops/Loans |
| `vp-website-trend-daily-refresh` | enabled | Daily 2:40am | Marketing/Web |
| `vp-website-deals-weekly` | enabled | Mon 1:05pm | Marketing/Web |
| `weekly-website-kpi-artifact-refresh` | enabled | Mon 3:35am | Marketing/Web |
| `vp-deal-of-week-monday-prompt` | enabled | Mon 8:01am | Marketing |
| `vp-deal-of-week-monday-pick` | enabled | Mon 12:33pm | Marketing |
| `vp-dashboard-refresh` | enabled | Daily 8:15am & 7pm | Ops (dashboard) |
| `funds-verification-watchdog` | enabled | Daily 6:47pm | Finance — watchdog on `daily-funds-verification` |
| `daily-intake-margin` | enabled | Daily 7:34am | Inventory (buy-margin) |
| `daily-intake-prestage` | enabled | Daily 6:36am | Inventory (prestage) |
| `daily-items-to-price` | enabled | Daily 8:05am | Inventory (pricing queue) |
| `monthly-analytics-prestage` | enabled | Days 28–31 8pm | Ops |
| `monthly-analytics-watchdog` | enabled | 1st 7am | Ops |
| `nightly-desktop-cleanup` | enabled | Daily 3:09am | Infra hygiene |
| `daily-ffl-transfer-check` | enabled | Daily 8:03am | Compliance (FFL) |
| `ffl-web-form-to-slack` | enabled | Every 15 min | Compliance (FFL) |
| `bravo-health-watchdog` | enabled | Daily 5am & 5pm | Pipeline health |
| `blog-publisher-watchdog` | enabled | Mon/Thu 2pm | Marketing (blog watchdog) |
| `monday-bravo-postcheck` | enabled | Mon 8:22am | Pipeline (Monday run postcheck) |
| `monthly-amazon-store-allocation` | enabled | 6th 9am | Inventory/Procurement |
| `vp-ai-search-health-check` | enabled | Mon 8:09am | Marketing (AI/LLM visibility) |
| `vp-ai-visibility-metrics` | enabled | Fri 9am | Marketing (AI/LLM visibility) |
| `vsp-nics-fee-monthly-check` | enabled | 5th 9am | Compliance (NICS) |
| `sunday-checklist-summary` | enabled | Sun 8:08pm | Ops |
| `oura-daily-import` | enabled | Daily 8:08am | Personal (Oura ring) |
| `zoom-phone-activation-check` | enabled | one-time 7/1 | Infra |
| `vp-content-batch-weekly` | enabled | Mon 2am | Marketing (was "planned" in Addendum 7-prev; confirmed live) |
| `weekly-loan-portfolio-refresh` | disabled | Mon 3:10am | Loans (Optimize Loan Portfolio project) |
| `chekkit-watcher-heal` | disabled | Every 12 min | Marketing (Chekkit watcher self-heal) |
| `nics-selector-autofix` | disabled | Every 15 min | Compliance (NICS UI autofix) |
| `scheduled-task-history-logger` | disabled | Every 15 min | Infra/observability |
| one-time build/smoke tasks | disabled | — | `loan-portfolio-final-pass-2026-05-21`, `overnight-closing-reports-smoke-2026-05-29`, `monday-bravo-combined-compile`, `srj-watcher-restart-oneshot-2026-06-08`, `itp-validate-restart-2026-06-09`, `gusto-qbo-first-sync-check`, `model-check-temp`, `winback-build-and-schedule-2026-06-17`, `postmaster-reputation-check-2026-06-23` (spent one-shots; kept for history) |

### ⚠️ State flips to review (documented as ACTIVE, now `enabled:false`) — NOT changed by this audit

These previously-active tasks now show disabled. Recorded here for visibility; **not re-enabled** (state changes on money/customer-facing tasks are Joshua's call). Flagged to `#claude-notifications`.

- `weekly-payroll-to-qbo` — was A (critical "don't touch"). Now disabled. Confirm payroll JEs aren't silently dropping.
- `weekly-valley-pawn-email-campaign` — was A (Thu marketing send). Now disabled.
- `weekly-new-deal-request` — was A. Now disabled.
- `distributor-setup-monitor` — was A. Now disabled.
- `mm-merchandisers-daily-scan` — was A (feeds `new-inv-intake`). Now disabled.
- `salt-run-weekly-analytics`, `salt-run-monthly-seo-audit`, `salt-run-quarterly-phase-check` — Salt Run trio, all were A. Now disabled.

(Some may be intentional post-Publer / project-pause decisions. No action taken — reporting only.)

### Skills observed live but not yet in the Section 3 catalog (28-count is stale)

Section 13.C already covers these at the bundle level ("anthropic-skills includes all `vp-*` … + `enterprise-map`, `expert-review-board`"), so no Section 13 edit needed. New individual skills seen: `vp-brand-studio`, `vp-hero-image`, `vp-asset-compose`, `vp-content-batch`, `vp-ad-engine`, `enterprise-map`, `expert-review-board`, `store-credentials`, `amazon-business-ordering`, `daily-intake-margin`, `reel-comment-alert`, `consolidate-memory`, `monday-bravo-combined-run`. Section 3 could be refreshed for completeness, but it is not the capability inventory this audit maintains (Section 13 is).

**Skill delta staged:** No — no connector-level drift required an `enterprise-map` / `valley-pawn-context` patch this month.

---

**End of BUSINESS_OS.md**


---

## 2026-07-08 ADDENDUM — One Data Source Consolidation Audit

_Applied by Claude per the "One Data Source" project (Joshua: review all scheduled tasks/scripts for duplicate data pulls that could be consolidated). Full report: `One_Data_Source_Consolidation_Audit.docx`, delivered to Joshua 2026-07-08._

### New Gap Analysis items (append to Section 8 — Cleanup / hygiene)

16. **GL pulled two different ways** — `eom-bravo-gl-export` re-drives Bravo's UI via computer-use monthly to export the Consolidated GL; `sales-tax-monthly-update` already gets equivalent data headlessly from the `post-to-accounting-gl` pipeline cell (and checks `output/` first before re-pulling). The GL export task should be migrated onto that same cell. Additive path: build a new pipeline-driven GL handler alongside the existing computer-use flow, prove it, then propose cutover to Joshua.
17. **Store-KPI data pulled up to 3x** — `weekly-store-kpis` and `monday-store-rankings` each independently trigger their own 5-store `end-of-month` Bravo pull on Monday mornings and compute near-identical metrics (verified to the penny against each other), both posting to `#store-performance`. `monthly-analytics-report`/`-prestage` pull a third overlapping `end-of-month` window monthly. Fix: a shared EOM-prestage producer (same shape as `monthly-analytics-prestage`) feeding both consumers, each keeping its own locked Slack format. Also noted: `monday-store-rankings`' own SKILL.md references a `monday-store-rankings-run` producer task that no longer exists as its own folder in `/Scheduled/` — doc/reality drift to reconcile on next edit of that skill.
18. **Aged inventory pulled twice on Mondays** — `monday-bravo-combined-run` and `weekly-aged-inventory-report` both independently trigger `aged-inventory-summary` for all 5 stores and post to the same `#aged-inventory-review` channel. Fix: add the same "check `output/` for today's file before triggering" guard `sales-tax-monthly-update` already uses.
19. **Gusto time data on two paths** — `daily-clockin-check` is MCP-first (`list_time_records`, since 2026-06-10); `weekly-timekeeping-analysis` still drives Gusto Time Tracking via Chrome. This was already noted as a migration candidate (Domain 2 table) but not yet executed.
20. **BUSINESS_OS.md drift is itself a finding** — 77 documented tasks (2026-07-01 audit) vs 100+ live task folders in `/Scheduled/` one week later. Recommend re-firing `monthly-capability-drift-audit`'s logic ad hoc (not just on its 1st-of-month cadence) whenever a consolidation or cross-task audit is about to happen, so decisions are made against current reality.

### Change Log addition (Section 11)

| 2026-07-08 | One Data Source consolidation audit — grepped every SKILL.md for shared Bravo pipeline cells / GL / Gusto API usage; found 4 concrete duplicate-pull patterns (GL export, store-KPI triplication, aged-inventory double-pull, Gusto dual-path) plus confirmation the map itself is stale. Findings appended here as Gap Analysis items 16-20; full report delivered to Joshua. No production task modified (Rule #4) — additive builds queued, cutover pending Joshua's go-ahead. | Joshua: "One Data Source" project — find and consolidate duplicate data pulls across all scheduled tasks/scripts. |


---

## Platform Standard — Failure Alerts + Field Communication (set by Joshua 2026-07-22, v2)

Every scheduled task, in every runtime (local Mac tasks, cloud CCR triggers):

1. FAILURE ALERTS — JOSHUA ONLY. If a run fails, errors out, or cannot complete its core work, send Joshua ONE plain-language Slack DM line (DM channel D03BHQH5VGT / user U03BB52MDSA): ⚠️ Scheduled task "<task-name>" did not complete — <date>. Nothing technical in the DM. Keep diagnostics in the run output/log/STATUS file for the next session. Joshua's DM is the ONLY destination for failure notices — never any team channel, store manager, employee, Preston, or any other person/medium (Slack, iMessage, email). This supersedes all earlier stay-silent-on-failure rules (the old silence policy hid the Chekkit Inactives outage for ~2 months).

2. FIELD COMMUNICATION — NO TECH JARGON. Anything sent to the field (team channels, store managers, employees) must be plain everyday language: no technical jargon, no error codes, no pipeline/system/tool names, no file paths.

Rolled out 2026-07-22 to all 158 SKILL.md files in Scheduled/ (backups: SKILL.md.bak-pre-failure-policy-20260722) and all 9 active cloud triggers. Any NEW scheduled task must include this block.

---

## 2026-08-01 ADDENDUM — Monthly Capability Drift Audit

_Autonomous run of `monthly-capability-drift-audit`. Additive registration only — no existing rows modified or removed._

**Live counts (2026-08-01):**
- **Scheduled tasks:** ~138 named tasks read from the live `mcp__scheduled-tasks__list_scheduled_tasks` dump (incl. one-shot/catchup/watchdog tasks), up from 77 documented as of the 2026-07-01 audit. Roughly half are disabled (many are spent one-time build/smoke/catchup tasks, intentionally retired duplicates, or paused experiments — see list below).
- **Plugins / skills:** `mcp__skills__list_skills`, `mcp__plugins__list_plugins`, and `mcp__mcp-registry__list_connectors` all returned empty ("no match / did not render") in this session — this looks like an environment quirk for this run rather than real drift (all 16+ previously-documented plugin bundles are still visible in the session's own skill catalog). Cross-checked against that catalog instead of the live query.
- **Connectors:** Section 13.A stable-fact snapshot unchanged; no query available this run to confirm live state (see above). Not treated as drift.

### NEW scheduled tasks (live but not yet in Section 2 / prior addenda) — registered here

| Task | State (2026-08-01) | Cadence | Likely domain |
|---|---|---|---|
| `pawn-walk` | enabled | Daily 7:15am | Operations |
| `weekly-store-kpis` | enabled | Mon 10:30am | Operations (cross-ref Section 8 finding #17 — dupes monday-store-rankings) |
| `brevo-preflight-watchdog` | enabled | Daily 7am | Marketing |
| `vp-deals-social-wednesday` | enabled | Wed 6pm | Marketing |
| `ebay-weekly-quality-fix` | enabled | Mon 11am | Online Sales |
| `ebay-title-enrichment-backlog` | disabled | Daily 2pm | Online Sales |
| `ebay-photo-enhance-done-notify` | disabled | Daily 8am | Online Sales |
| `vp-content-batch-preflight` | enabled | Sun 9pm | Marketing |
| `vp-content-batch-postflight` | enabled | Mon 3:30am | Marketing |
| `vp-casual-video-daily` | enabled | Daily 7pm | Marketing |
| `vp-publer-analytics-friday` | enabled | Fri 4pm | Marketing |
| `vp-os-github-nightly-backup` | enabled | Daily 2am | Infra hygiene |
| `vp-hr-policy-monthly-sync` | enabled | 1st 8am | HR |
| `vp-hr-compliance-quarterly-review` | enabled | 2nd of Jan/Apr/Jul/Oct 8am | HR/Compliance |
| `sales-tax-monthly-update` | enabled | 6th 8am | Finance |
| `weekly-loan-review-canvas-refresh` | enabled | Mon 9:20am | Operations (Slack Canvas) |
| `weekly-layaway-review-canvas-refresh` | enabled | Mon 9:22am | Operations (Slack Canvas) |
| `weekly-employee-perf-canvas-refresh` | enabled | Mon 9:24am | HR (Slack Canvas) |
| `weekly-aged-inventory-canvas-refresh` | enabled | Mon 9:26am | Inventory (Slack Canvas) |
| `weekly-store-perf-canvas-refresh` | enabled | Mon 9:28am | Operations (Slack Canvas) |
| `preston-ebay-feedback-watch` | enabled | Daily 9am | Online Sales |
| `ebay-title-photo-accuracy-audit` | enabled | Sun 8am | Online Sales |
| `vp-website-shop-nightly` | enabled | Daily 7am & 3pm | Marketing/Web |
| `layaway-yield-weekly` | enabled | Mon 11:15am | Loans |
| `monthly-bonus-qualifiers` | enabled | 10th 9am | HR |
| `monthly-bonus-payout` | enabled | 10th 11:30am | HR |
| `vp-new-customer-report` | enabled | 3rd 7am | Marketing |
| `vp-deal-of-week-monday-reminder` | enabled | Mon 11am | Marketing |
| `jewelry-count-reconciliation` | enabled | Daily 7:45pm | Operations (Loss Prevention — companion to jewelry-count-policy) |

Spent one-shot/catchup tasks also seen live (kept for history, no action): `vp-new-customer-report-backfill-retry`, `vp-bonus-revenue-fix-and-gold-yoy`, `vp-content-batch-postflight-catchup-2026-07-20`, `vp-deal-of-week-monday-prompt-catchup-2026-07-20`, `vp-content-batch-preflight-catchup-2026-07-20`, `vp-content-batch-weekly-catchup-2026-07-20`, `vp-publish-pending-batch-2026-07-20`, `vp-mj-reachability-diagnostic-2026-07-21`.

### ⚠️ New state flips to review (documented enabled as of 2026-07-01, now `enabled:false`) — NOT changed by this audit

- `daily-intake-margin` — was enabled (7:34am daily, feeds intake-margin reporting). Now disabled.
- `daily-intake-prestage` — was enabled (6:36am daily). Now disabled.

(In addition to the 8 flips already flagged in the 2026-07-01 addendum, which remain disabled and unchanged this run: `weekly-payroll-to-qbo`, `weekly-valley-pawn-email-campaign`, `weekly-new-deal-request`, `distributor-setup-monitor`, `mm-merchandisers-daily-scan`, and the Salt Run trio.)

### Plugin catalog — possible additions (unconfirmed, live query unavailable)

Session's own skill catalog shows two plugin bundles not yet listed in Section 13.C: **`data`** (analyze, build-dashboard, create-viz, explore-data, sql-queries, statistical-analysis, validate-data, write-query, data-context-extractor, data-visualization) and **`human-resources`** (comp-analysis, draft-offer, interview-prep, onboarding, org-planning, people-report, performance-review, policy-lookup, recruiting-pipeline). Flagging for confirmation on next run with a working `list_plugins` query — not added to Section 13.C table yet since this couldn't be independently verified via the live MCP query this run.

**Skill delta staged:** No — nothing here required an `enterprise-map` / `valley-pawn-context` patch this month.

---


---

### 2026-08-06 — Scrap Bucket Close-out: new machine-native AHK automation (built, NOT yet enabled)

Built a second, independent AHK automation to close out monthly Elemetal precious-metals scrap
settlement buckets in Bravo (Open -> Shipping -> Assayed -> Close -> Approve), driven entirely by
Joshua's Windows VM via Windows Task Scheduler — zero dependency on any cloud session's
computer-use/screen-driving. Explicit instruction from Joshua: "build it and make it run through
the machine, not cloud, nothing should run in cloud," given after this session's remote-devices
bridge to his Mac dropped repeatedly during a manual 10-bucket close-out.

**New files (additive only — no existing pipeline files touched):**
- `Bravo Data Extraction/reports/ScrapBucketCloseout.ahk` — main handler. Reuses hardened
  navigation primitives from `ScrapRefiningGold.ahk` (bucket list open/relocate/verify). Every
  numeric field is clipboard-paste + immediate UIA read-back verified; Tender Type is selected by
  exact name match (not arrow-count — confirmed live that CUL/LEX include "Personal Check" in the
  list while HAR doesn't, so position-based selection is unsafe); Scrap Report is printed BEFORE
  the Close status is selected (printing after silently discards the selection — verified twice
  live). Post-approve, the bucket is reopened and the posted Amount Paid + Tender Type are read
  back and compared — a mismatch after Approve can't be undone (Bravo: "CANNOT BE VOIDED") but is
  logged CRITICAL for immediate human review.
- `Bravo Data Extraction/ScrapBucketCloseoutWatcher.ahk` — persistent poller (separate from
  `bravo_watcher.ahk`), watches `triggers-scrap\` for manifest JSON drops.
- `Bravo Data Extraction/_scrap_watchdog.ps1`, `restart_scrap_watcher.bat` — mirrors the existing
  `_watchdog.ps1` self-healing pattern but targets only `ScrapBucketCloseoutWatcher.ahk` by
  CommandLine match (never a blanket `taskkill /IM AutoHotkey64.exe`, since that would also kill
  the main pipeline watcher now that two AHK processes run on this machine).
- `Bravo Data Extraction/setup_scrap_watcher.bat` — registers the `ScrapCloseoutWatcherWatchdog`
  scheduled task, then immediately disables it (ships safely off by design).
- `Bravo Data Extraction/triggers-scrap/`, `results-scrap/`, `logs-scrap/` — new folders.

**Status as of 2026-08-06:**
- File transfer verified byte-for-byte (31,607 bytes, all 4 `RunScrapCloseoutManifest` references
  present).
- Syntax/load-check passed: launched `ScrapBucketCloseoutWatcher.ahk` live on the VM via
  `prlctl exec`, confirmed no AutoHotkey error dialog and the process stayed alive for 5s+ before
  being cleanly stopped. This confirms the file `#Include`s and parses correctly.
- `ScrapCloseoutWatcherWatchdog` scheduled task IS registered on the VM (`schtasks /query` confirms
  it: Run As User `joshuadavis`, Interactive logon, every 2 min) but is **DISABLED** — no
  end-to-end test against a real Bravo bucket has been run via this AHK path yet (all prior
  validation was manual computer-use).

**Before enabling for real unattended use (next settlement cycle):**
1. Drop a real `{id, buckets:[...]}` manifest into `triggers-scrap\` (schema/example in
   `triggers-scrap/sample-manifest.json.example`).
2. Manually run `AutoHotkey64.exe ScrapBucketCloseoutWatcher.ahk` with the VM screen visible,
   watch it process that one manifest end-to-end against a real bucket.
3. Confirm `results-scrap\<id>.result.json` shows `verified: true` for every bucket and the
   amounts match Bravo's own bucket status.
4. Only then: `schtasks /change /tn ScrapCloseoutWatcherWatchdog /enable`.

Full design rationale and the live-verified manual procedure this was built from:
`Projects/Precious Metals Settlements/BRAVO_BUCKET_CLOSEOUT.md`.

---

## 2026-09-01 ADDENDUM — Monthly Capability Drift Audit

_Autonomous run of `monthly-capability-drift-audit`. Additive registration only — no existing rows modified or removed._

**Live counts (2026-09-01, per today's `business-os-daily-refresh` LIVE-STATE block + live `list_scheduled_tasks` query):**
- **Scheduled tasks:** 171 on disk / 159 registered / 148 enabled / 11 registered-but-disabled / 12 on-disk-never-registered. The LIVE-STATE block (auto-refreshed daily since 2026-08-something) now generates this count itself, so this audit's marginal job on the "new enabled tasks" front is smaller than in prior months — verified the 148-name enabled list matches the live registry dump exactly, byte for byte.
- **Skills/Plugins/Connectors:** `mcp__skills__list_skills`, `mcp__plugins__list_plugins`, and `mcp__mcp-registry__list_connectors` all returned empty ("widget did not render") — same as the 2026-07-01 and 2026-08-01 runs. Three-for-three now; treating this as expected behavior for this session type (headless scheduled run) rather than a one-off quirk. Cross-checked against the session's own visible skill catalog instead, per the same workaround used in those prior audits.

### NEW individual skills observed live, not yet named in Section 3 (bundle already covers them)

Section 13.C already lists `anthropic-skills` as covering "all `vp-*`, `bravo-*`, `qbo-*`, loan/inventory/property skills + `enterprise-map`, `expert-review-board`" at the bundle level, so per the precedent set 2026-08-01 these do not need an individual Section 13.C table edit. Named here for visibility:

`books-tax-strategy`, `gusto-access`, `indeed-access`, `multi-platform-review-blast`, `number-10-envelopes`, `offboard-employee`, `onboard-employee-slack-chekkit`, `personal-life-context`, `policy-lifecycle`, `real-estate-context`, `rotate-bravo-password`, `schedule`, `scheduled-task-models`, `slack-files-to-email`, `unified-search`, `vp-operating-rules`, `explain-usage`, `import-memory`, `my-writing-style`, `morning`, `consolidate-memory`, `weekly-loan-layaway-review`.

Notable pattern: several of these (`personal-life-context`, `real-estate-context`, `vp-operating-rules`) are the skill-side artifacts of the `enterprise-map` 3-domain expansion (Valley Pawn / Real Estate / Personal) referenced in that skill's own changelog — BUSINESS_OS.md is scoped to Domain 1 (Valley Pawn) by design, so these living primarily in `Life OS/REAL_ESTATE_OS.md` and `Life OS/PERSONAL_OS.md` instead of here is expected, not a gap.

### State flip — newly found this run

- `wordpress-token-keepalive` — documented Status **A** in Section 2 / Domain 4 (line ~286, "9am & 5pm daily, OAuth refresh"). Live registry shows `enabled:false`, last ran 2026-07-30. Not previously flagged in the 2026-07-01 or 2026-08-01 "state flips" lists — new this run. Not re-enabled (Rule 17 / money-adjacent judgment stays Joshua's per the standing state-flip policy); flagged in the Slack summary.

### Previously-flagged disabled tasks now fully GONE from the live registry (escalation, not new)

These were already flagged as flipped to `enabled:false` back in the 2026-07-01 addendum. This run found their taskIds no longer appear in the live registry dump AT ALL (not disabled — absent):

- `weekly-payroll-to-qbo` (Finance/HR, was "don't touch" critical per Section 1)
- `weekly-valley-pawn-email-campaign` (Marketing, Thursday send)
- `weekly-new-deal-request` (Marketing)
- `distributor-setup-monitor` (Inventory)

Also newly absent (previously registered as enabled in the 2026-07-01 addendum, not seen live this run — possibly renamed/superseded rather than truly gone, unconfirmed):

- `fb-token-health-check-daily` (Marketing — Meta token watchdog; the Meta/Publer migration documented in Domain 4's Publishing Infrastructure section may have made this moot)
- `daily-ffl-transfer-check` (Compliance — possibly folded into live `ffl-transfer-email-responder`)
- `ffl-web-form-to-slack` (Compliance)
- `vsp-nics-fee-monthly-check` (Compliance — possibly folded into live `nics-monthly-ranking` / `nics-weekly-mtd-ranking`)

**Not acted on** — per Rule 17 / Step 7 of this audit's own instructions, these are money-adjacent or compliance-adjacent enough that re-enabling, disabling, or declaring them dead is Joshua's call, not this session's. Flagged in the Slack summary for his awareness; no scheduled task modified.

### Connector capability drift

`QuickBooks Online` (Section 13.A) — the live connector tool surface is materially larger than the documented one-liner: full Payroll, Sales/Invoicing, Lending, AP/AR aging, Balance Sheet, Cash Flow, and P&L-generator tools are now present, beyond the "categorization" scope this doc has described since 2026-06-29. Section 13.A row updated additively (see above) with a note that any automation built on the write-capable tools (invoices, payroll, customers) should get an expert-review-board pass first, given money/customer-facing risk. Nothing has been built on these yet — informational only.

### `#claude-notifications` — confirmed (again) not to exist

This task's own configured Slack destination since creation (2026-06-29, Section 11) is `#claude-notifications`. Live `slack_search_channels` returned zero results for both `claude-notifications` and `claude-updates` this run. This was already noted once before, in the unrelated 2026-07-26 VP Ops Engine changelog entry ("failure alerts are DM-to-Joshua only... #claude-notifications channel does not exist") — but the task's own posting target was never updated to reflect that. This month's summary was DMed to Joshua directly instead. Recommend Joshua choose: create the channel, or have a future session repoint this task's destination to an existing ops channel or straight to DM permanently.

**Skill delta staged:** No — nothing this run required an `enterprise-map` or `valley-pawn-context` patch.

---

## 2026-10-01 ADDENDUM — Monthly Capability Drift Audit

_Autonomous run of `monthly-capability-drift-audit`. Additive registration only — no existing rows modified or removed._

**Live counts (2026-10-01, per today's `business-os-daily-refresh` LIVE-STATE block):**
- **Scheduled tasks:** 223 task folders on disk / 220 registered / 120 enabled / 100 registered-but-disabled / 3 on-disk-never-registered. The LIVE-STATE block tracks this count itself daily (and today's own CHANGELOG entry already logs the day's enable/disable/native-agent deltas), so this audit's marginal job is the same as 2026-09-01: catching scheduled tasks that are *live and enabled* but never got named anywhere in the document body (Section 2 domain tables or a prior addendum table), not re-deriving the count.
- **Skills/Plugins/Connectors:** `mcp__skills__list_skills`, `mcp__plugins__list_plugins`, and `mcp__mcp-registry__list_connectors` all returned empty again — the 4th consecutive monthly run (07-01, 08-01, 09-01, 10-01) with this result. Now firmly the established behavior for this session type, not a quirk to keep re-flagging as uncertain. Cross-checked against the session's own visible skill catalog and this session's live MCP server/tool set instead, per the same workaround used every prior month.

### NEW scheduled tasks (live + enabled, not named anywhere in the document body) — registered here

| Task | State | Likely domain |
|---|---|---|
| `bravo-former-employee-cleanup-oneshot-20261001` | enabled (one-shot) | HR/Bravo security — see CHANGELOG 2026-09-30 |
| `ceo-mail-brief` | enabled | Ops/CEO briefing |
| `ceo-monthly-scorecard` | enabled | Ops/CEO (pairs with the `ceo-monthly-scorecard` skill) |
| `ceo-weekly-scorecard` | enabled | Ops/CEO (pairs with the `ceo-weekly-scorecard` skill) |
| `chekkit-culpeper-sms-ticket-watch` | enabled | Marketing/Reputation |
| `chekkit-smart-replies-weekly-check` | enabled | Marketing/Reputation |
| `chekkit-unanswered-eod-followup` | enabled | Marketing/Reputation |
| `connector-health-daily` | enabled | Infra |
| `daily-store-audit-digest` | enabled | Operations |
| `ebay-campaign-chekkit-monthly` | enabled | Online Sales/Marketing |
| `ebay-weekly-channel-audit` | enabled | Online Sales |
| `entity-compliance-check` | enabled | Compliance/Legal |
| `eom-bravo-gl-export-watchdog` | enabled | Finance (watchdog on `eom-bravo-gl-export`) |
| `fleet-guardian` | enabled | Infra — failure-ledger recovery/dedup, per this task's own Failure Policy v3 header |
| `forfeiture-winback-texts-weekly` | enabled | Loans/Marketing |
| `fortis-email-monitor` | enabled | Finance (payment processing) — purpose not independently confirmed this run |
| `gdrive-cache-refresh` | enabled | Infra |
| `google-reviews-post-watchdog` | enabled | Marketing/Reputation |
| `health-weekly-digest` | enabled | Personal (Domain 3) |
| `insurance-coverage-audit` | enabled | Insurance |
| `insurance-inbox-watch` | enabled | Insurance |
| `insurance-renewal-runner` | enabled | Insurance |
| `jewelry-onhand-catchup` | enabled | Inventory |
| `jewelry-onhand-nightly-pull` | enabled | Inventory |
| `jewelry-sourcing-refresh-oneshot-20261004` | enabled (one-shot) | Inventory |
| `marketing-ceo-briefing-weekly` | enabled | Marketing |
| `missed-call-text-report` | enabled | Ops/Marketing |
| `mobilepawn-app-social-monthly` | enabled | Marketing |
| `mobilepawn-bravo-reply-check` | enabled | Operations |
| `monthly-bravo-user-audit` | enabled | HR/Security — see CHANGELOG 2026-09-30 |
| `monthly-ebay-ratings-sweep` | enabled | Online Sales |
| `monthly-gift-card-store-credit` | enabled | Finance/Operations |
| `monthly-loan-layaway-outcomes` | enabled | Loans |
| `monthly-mobilepawn-participation` | enabled | Marketing |
| `monthly-scrap-rankings` | enabled | Inventory/Precious Metals — see CHANGELOG 2026-10-01 |
| `morning-brief` | enabled | Ops (daily brief) |
| `northwest-registered-agent-daily-check` | enabled | Compliance (registered agent) |
| `precious-metals-settlement-handler` | enabled | Finance/Inventory (scrap settlements) |
| `qbo-api-token-refresh` | enabled | Finance/Infra |
| `quarterly-capex-sweep` | enabled | Finance |
| `reminders-followup-check-20261001` | enabled (one-shot) | Operations |
| `roster-refresh` | enabled | HR |
| `scheduled-task-model-audit-weekly` | enabled | Infra (pairs with `scheduled-task-models` skill) |
| `scrap-monthly-bravo-approval-watch` | enabled | Finance/Inventory |
| `scrap-monthly-bravo-manifest-stage` | enabled | Finance/Inventory |
| `sunday-checklist-summary` | enabled | Operations |
| `task-hygiene-sweep` | enabled | Infra |
| `tuesday-supply-prep` | enabled | Inventory/Procurement |
| `vp-creative-refresh-quarterly` | enabled | Marketing |
| `vp-follower-growth-monthly-check` | enabled | Marketing |
| `vp-gusto-signature-chase` | enabled | HR |
| `vp-presence-audit-weekly` | enabled | Marketing |
| `vp-staff-video-chase` | enabled | Marketing/HR |
| `vp-staff-video-prompt` | enabled | Marketing/HR |
| `vp-thursday-email-watchdog` | enabled | Marketing |
| `vp-website-shop-weekly-report` | enabled | Marketing/Web |
| `weekly-online-store-audit` | enabled | Online Sales |
| `weekly-website-health-audit` | enabled | Marketing/Web |
| `yield-by-asset-class-monthly` | enabled | Loans/Finance |

58 tasks total — found by grepping every name in the live LIVE-STATE enabled list against the document body (Sections 2–12, excluding the auto-generated LIVE-STATE block itself) and listing misses. Domains above are best-guess from the task name only; not independently verified against each task's SKILL.md this run (out of scope for a documentation-sync pass). None of this is new infrastructure — all 58 were already live and enabled; this just closes the gap between the map and reality per the 2026-07-08 finding ("BUSINESS_OS.md drift is itself a finding").

### NEW individual skills observed, not yet named in Section 3 (bundle already covers them)

Per the precedent set every month since 2026-08-01, Section 13.C already lists `anthropic-skills` as covering all `vp-*`/domain-context/property skills at the bundle level, so these don't need an individual Section 13.C table edit. Named here for visibility:

`ceo-monthly-scorecard`, `ceo-weekly-scorecard`, `client-digital-footprint-setup`, `customer-loyalty-report`, `cypress-crossing-property`, `docs` (new — Claude's native Docs artifact type, distinct from the `docx` file skill), `drive-sync-file-safety`, `enterprise-folder-access`, `google-workspace`, `hardinberry-property`, `hiring-contact-check`, `insurance-context`, `richmond-ave-property`, `setup-claude`, `slack-channel-membership-audit`, `store-sign-set`, `vp-ops-knowledge`, `vp-telecom-carriers`, `woods-walk-property`.

**Likely rename, not a new skill:** `setup-cowork` (named in Section 3 and used through 2026-09-01) no longer appears in the session's skill catalog; `setup-claude` appears in its place and matches the same "onboarding" description. Not treated as a removal (Rule 4) — flagged as a rename for whenever Section 3 is next refreshed.

### Plugin catalog — unconfirmed again

Session's own visible marketplace catalog this run showed only **3** of the 16 marketplaces documented in Section 13.C: `anthropic-skills`, `cowork-plugin-management`, `slack-by-salesforce`. This has never been independently confirmed via a working `list_plugins` call since 2026-07-01 (when it last returned 16 and matched exactly) — every run since has had to infer from whatever the session's own catalog happens to surface, which may itself be session/account-scoped rather than a full account inventory. Not treated as removal of the other 13 (Rule 4 — never delete on unconfirmed evidence); flagged for Joshua only if a future run with a working live query confirms real drift.

### Connector capability note

This session's live deferred-tool registry surfaced native MCP connectors matching Section 13.A almost exactly: Slack, Gmail, Google Calendar, Google Drive, Gusto, DocuSign, Canva, QuickBooks Online (the full expanded surface already documented 2026-09-01), WordPress.com, and a Travel/booking connector (Trivago-branded this run, same family as the documented Kiwi.com/lastminute.com row). eBay and Indeed did not surface as native MCP tools this run — consistent with the already-documented caveat that both run via browser/Chrome rather than a native connector, not new drift.

One connector surfaced that is **not** in Section 13.A: a vehicle-search MCP (`search_vehicles`). Purpose and relevance to Valley Pawn/Bald Rock/personal is unclear and not independently confirmed this run — flagged for awareness only, not added to the table.

### `#claude-notifications` — confirmed (again, 5th time) not to exist

Re-checked via `slack_search_channels` this run — zero results. Posted this month's summary to Joshua's DM instead, same as every run since 2026-07-26. Recommend Joshua finally choose: create the channel, or have a future session permanently repoint this task's destination to DM.

**Skill delta staged:** No — nothing this run required an `enterprise-map` or `valley-pawn-context` patch.

## 2026-11-01 ADDENDUM — Monthly Capability Drift Audit

_Autonomous run of `monthly-capability-drift-audit` (6th consecutive month). Additive registration only — no existing rows modified or removed._

### The big number everyone will notice first: 120 → 2 enabled cloud tasks — NOT a failure

LIVE-STATE (auto-refreshed today) shows 2 enabled cloud scheduled tasks vs 120 on 2026-10-01. This is the already-planned, already-executed **wave-3 native-migration switchover** — `fleet/SWITCHOVER_2026-11.md` (written 2026-10-20, pre-flighted 2026-10-22: "all 21 switched, cloud copies verified off, no duplicates") moved 21 monthly cloud tasks to native `com.valleypawn.*` launchd agents with Nov 1–20 first-run dates, following the same pattern CHANGELOG has documented in waves since 2026-09-30 (native agents for conductwatch, store traffic, gold-scorecard, intake-backfill all "appeared"/"LOADED" in today's CHANGELOG entry, 24 lines). Verified via CHANGELOG + the SWITCHOVER doc's own status column (all rows "ready"/"ready (switch together with #N)") — not inferred from the count alone (Rule 12). No action needed; flagged here only so a future session doesn't re-diagnose this as an outage.

### Scheduled tasks — 3 new recurring cloud triggers found live, not in BUSINESS_OS

A direct `list_triggers` query (the account-level trigger registry) found 3 enabled **recurring** cloud triggers created 2026-10-22 through 2026-10-31 directly via API — none have a local `~/Documents/Claude/Scheduled/<id>/SKILL.md` folder, which is almost certainly why the LIVE-STATE generator's "Enabled: 2" count misses them (it scans disk, not the live trigger API). Registering additively:

| Task | Cadence | Trigger ID | Purpose |
|---|---|---|---|
| `Social outbound engagement (daily)` | daily 12:41 ET | trig_01BRxD5DFnxQC2kv3knSqxRp | Daily FB community engagement (comment/share as store pages) per Joshua's 2026-10-31 "go and build"; governed by `Refine Social Media/engagement_outbound/RUNBOOK.md`. Last run SUCCEEDED. |
| `Social campaign scorecard` | weekly Mon 08:35 ET | trig_01MSfQtbd8d2vVUzCJcXKKvT | Weekly measure/tune for the community-post campaign (live since 2026-10-26); reports to Joshua's DM only on 11/9, 11/23, then first-Monday-of-month. Last run SUCCEEDED. |
| `MapQuest Dixie Pawn removal (weekly until gone)` | weekly Wed 10:04 ET | trig_01XpX4P7tFeBN6ZdfkEzRHHm | Weekly re-submission of the MapQuest duplicate-listing report for the retired "Dixie Pawn Inc." name until removed; self-disables once confirmed gone. Last run SUCCEEDED. |

Also live: ~10+ one-shot persistent-session reminders (`Verify Nov 1/2/3 runs`, `Verify first outbound engagement run`, `Chekkit AI replies resumed?`, `Workers comp: check payment + Edna endorsement`, `Camera watch 15-day trial review`, `St. Augustine store — Monday follow-through`, `Store counters daily review`) — these are self-expiring verification/follow-up reminders tied to specific in-flight work (the switchover, the new social campaign, the WC insurance payment, the camera-watch trial), not standing infrastructure, so not individually tabled here; `list_triggers` had more pages (`has_more:true`) not fully paged through this run — out of scope for a documentation-sync pass, consistent with the 2026-10-01 precedent of not independently verifying every task's SKILL.md.

**LIVE-STATE generator blind spot (flagged, not fixed — additive-only, Rule 4):** the daily `business-os-daily-refresh` block is scoped to on-disk `Scheduled/` folders and may miss any trigger created directly via the API/meta_mcp without a local folder (as all 3 above were). Worth a future session's attention if the gap widens.

### Live-truth queries — `list_skills` worked for the first time in 5 runs

`ListSkills` returned **80 real results** this run (07-01 through 10-01 all returned empty — "established pattern," now broken, in a good way). Diffed against this session's own system-reminder skill catalog: **zero genuinely new names** — all 80 already tracked at the `anthropic-skills` bundle level or individually in prior addenda. `ListPlugins` returned only **2** of the 16 documented marketplaces (`slack-by-salesforce`, `cowork-plugin-management`) — down from 3 last month (`anthropic-skills` no longer shown despite its skills obviously being active, per the 80 live skill names). Not treated as removal (Rule 4 — this tool has never matched the documented 16 since 2026-07-01, a persistent visibility quirk, not evidence of drift). `SearchMcpRegistry` is working and was used to positively identify the Turo connector (see below).

### Connector changes — Section 13.A updated

5 additive rows added to Section 13.A this run:
- **HeyGen** (NEW) — AI avatar/video generation; surfaced in `mcp_connections` on 2 live triggers (the new social-engagement tasks above). Not yet used by any documented task.
- **Apple Mail** (NEW, native MCP) — distinct from the `texting-and-icloud-mail` skill's desktop-bridge approach; the two haven't been reconciled.
- **BrightLocal** (CONFIRMED LIVE) — previously only a trial API key + a "future MCP option" note in CHANGELOG; now live in `mcp_connections`.
- **Turo** — resolves last month's "vehicle-search MCP, purpose unclear" flag: positively identified via `SearchMcpRegistry` (`search_vehicles` tool), but `installState: needs_reconnect` (its session has lapsed) and purpose for Valley Pawn/Bald Rock/personal is still unclear. Not reconnected or removed this run.
- **PubMed** (NEW) — biomedical literature search; no tie found to any of the 3 domains in the enterprise-map (most likely Domain 3/Health Optimization tooling visible from a shared account-level connector list, not a VP-specific addition).

### `#claude-notifications` — confirmed (6th time) not to exist

Re-checked via `slack_search_channels` (public + private, including archived) — zero results, same as every run since 2026-07-26. Posted this month's summary to Joshua's DM, same as the last 5 runs. Still recommend Joshua pick one: create the channel, or have a future session permanently repoint this task's `prompt`/destination to DM via `update_trigger`.

**Skill delta staged:** No — nothing this run required an `enterprise-map` or `valley-pawn-context` patch.

## 2026-12-01 ADDENDUM — Monthly Capability Drift Audit

_Autonomous run of `monthly-capability-drift-audit` (7th consecutive month). Additive registration only — no existing rows modified or removed; BrightLocal got a dated note, not a deletion._

### Skills, plugins — count drift only, no table edit needed

`ListSkills` returned **97 real results** this run, up from 80 on 2026-11-01. Section 13 deliberately does not freeze individual skill names (too volatile — see Section 13.E), and all 97 names match this session's own live skill catalog, so no specific "new" name could be isolated against last month's un-itemized 80. Trend noted for awareness only. `ListPlugins` returned the same **2 of 16** documented marketplaces as last month (`slack-by-salesforce`, `cowork-plugin-management`) — unchanged, same long-standing visibility quirk (Rule 4: not evidence of removal).

### Connectors — 4 additive rows to Section 13.A, 1 dated note

- **Trivago** (NEW) — hotel/accommodation metasearch; live, connected, `enabledInChat:true`. No tie to any of the 3 domains found; flagged for awareness only.
- **PocketSmith Complete Access** (NEW TO THE TABLE, not new in reality) — already actively used by the `payment-verification` skill and by the `Locality tax reply monitor (5 stores)` cloud trigger (Wells Fargo Business Checking ...2797) — it had simply never been given a Section 13.A row. Added retroactively; no behavior change.
- **Zapier** (NEW) — `installState: connect_incomplete`, not usable yet. Flagged for awareness only.
- **HealthEx** (NEW) — `installState: connect_incomplete`, likely Domain 3 (Personal/Health) tooling bleeding into the shared account-level connector list, same pattern as PubMed last month. Not usable yet.
- **BrightLocal** (UPDATE) — flipped from "confirmed live" (2026-11-01) to `installState: needs_reconnect`, `connected:false`. Session lapsed again. Dated note added to the existing row; row itself kept per Rule 4.

### Scheduled tasks — the live/disk gap is widening, and 15 new recurring triggers found undocumented

**The LIVE-STATE generator blind spot, flagged 2026-11-01, is now visibly wider.** The disk-scan-based LIVE-STATE block (top of this document) reports 236 task folders / 232 registered / **2 enabled**. A direct `list_triggers` query against the account-level trigger API (paginated in full, `has_more:false` confirmed) shows **365 total scheduled tasks**: **125 recurring** (cron-driven: 60 enabled / 65 disabled) and **240 one-shot** (self-expiring reminders/follow-ups: 11 still enabled / 229 already fired or expired). That is **60 live-enabled recurring cloud tasks**, not 2 — the same root cause as last month (the generator only scans on-disk `Scheduled/<id>/SKILL.md` folders and never queries the account's own trigger API), just a larger gap now that more tasks are being created directly via `meta_mcp`/API without a local folder. Not fixed this run — `bin/refresh_live_state.py` is hardened infra and out of scope for a documentation-sync pass (Rule 4); flagged again for a future session's attention.

**15 new recurring cloud triggers found live, created 2026-11-02 through 2026-11-30, with no mention anywhere in this document** (beyond the 3 already registered in the 2026-11-01 addendum — `Social outbound engagement (daily)`, `Social campaign scorecard`, `MapQuest Dixie Pawn removal (weekly until gone)` — which are NOT re-listed here). Registering additively:

| Task | Cadence (ET) | Trigger ID | Created | Enabled |
|---|---|---|---|---|
| Academy training brief (Mondays) | Mon 9:47 AM | trig_01GkZ6QBudfdPwChEpnemoZj | 2026-11-30 | Yes |
| Le Cache wine cabinet deal watch | Daily 8:13 AM, Nov 22–30 only (self-limiting, personal) | trig_01MJT2zGjJY7ViBUDVANF5BZ | 2026-11-21 | Yes |
| Locality tax reply monitor (5 stores) | Weekdays 10:43/1:43/4:43 PM | trig_019WcfEtsFHLdYft7Cvkq5vU | 2026-11-19 | Yes |
| Apple Maps insights loop (weekly) | Tue 2:41 PM | trig_01R8o8iHb1ikAdufeZ9pmrh9 | 2026-11-19 | Yes |
| Bald Rock Facebook post queue | 1st & 15th, 2:43 PM | trig_01LXkazZy32SUjDV4TNNB9BV | 2026-11-19 | Yes |
| Scrap gold: create next month's buckets (15th) | Monthly, 15th 6:12 PM | trig_01U4rmL43M6WKa8PPBdkm76Y | 2026-11-18 | Yes |
| Scrap gold: create next month's buckets (15th) [duplicate name/cron, created ~90s earlier] | Monthly, 15th 6:12 PM | trig_019QXwRTTYyhoPkYDhiypK23 | 2026-11-18 | No (disabled) |
| Listings fix loop (daily) | Mon–Sat 3:37 PM | trig_01T17QgG6C4C3mQ7wng4vb9B | 2026-11-17 | Yes |
| Monthly Policy Update — Preston review & approval | 1st & 8th, 7:52 AM | trig_01WiASc2qGnnSeBM83KJXpqd | 2026-11-17 | No (disabled) |
| Daily STR deal scan | Daily 7:17 AM | trig_01777ArCrd5jGbBji8cQryda | 2026-11-17 | Yes |
| Bald Rock weekly pricing & marketing review | Mon 1:17 PM | trig_01VXKQHxNgkQdYqXqEC649ZU | 2026-11-12 | Yes |
| STR rental-numbers reply tracker | Daily 1:23 PM & 7:23 PM | trig_01U4VTjnsJHbMZyyJuXpHoqF | 2026-11-12 | Yes |
| Cloud task export (nightly) | Daily 2:37 AM | trig_01UC8wYz2cEbJ5WP2eRSpkjH | 2026-11-09 | Yes |
| Bald Rock off-season pricing guard | Mon & Thu 8:54 AM | trig_011qxtUvomxsTLQkzJBUYywX | 2026-11-07 | No (disabled) |
| Community queue reminder (daily) | Daily 1:23 PM | trig_01WxwtSxAk4vTdv3faMs7sMo | 2026-11-02 | Yes |

Flagged, not acted on (out of scope for a doc-sync pass, Rule 4/Rule 17):
- **Duplicate pair** — two identically-named "Scrap gold: create next month's buckets (15th)" triggers created ~90 seconds apart on 2026-11-18; the later one (enabled) likely superseded the first (now disabled), but both still exist. Worth a dedup check by a future session with write access to triggers.
- **`northwest-registered-agent-daily-check` live/disk mismatch** — the LIVE-STATE block's disk scan lists it as one of only 2 "enabled (will fire)" tasks, while the cloud `list_triggers` copy ("Northwest registered agent daily check", trig_01KpsKHMBUSfTZ4hzZSyNJB9) shows `enabled:false`. Consistent with the same cloud-to-native migration pattern already documented elsewhere in this file (a task absent/disabled in one layer because it moved to the other) — not treated as new drift, just noted so a future session doesn't re-diagnose it as broken.

One-shot reminders (240 total, 11 still active) are, by definition, self-expiring follow-ups tied to specific in-flight work (bookings, verification checks, one-time watches) — not individually tabled here, consistent with the 2026-11-01 precedent.

### `#claude-notifications` — confirmed (7th time) not to exist

Re-checked via `slack_search_channels` (public + private, including archived) — zero results, same as every run since 2026-07-26. Posted this month's summary to Joshua's DM, same as the last 6 runs.

**Skill delta staged:** No — nothing this run required an `enterprise-map` or `valley-pawn-context` patch.
