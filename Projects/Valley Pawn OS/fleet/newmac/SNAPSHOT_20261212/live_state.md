<!-- LIVE-STATE:BEGIN - machine generated, do not hand-edit -->

# LIVE STATE - auto-refreshed 2026-12-12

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
| Recorded skips, last 7d (3-slot queue wait, NOT a usage cap — see SCHEDULED_TASK_RELIABILITY_PLAN.md) | 1121 |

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
| 2026-12-12 | Valley Pawn OS | - |
| 2026-12-12 | Unified Search | - |
| 2026-12-12 | Quickbooks Set UP | - |
| 2026-12-12 | Loan Reminder Texts | STATUS.md |
| 2026-12-12 | Life OS | - |
| 2026-12-12 | Business Dashboard Website | - |
| 2026-12-12 | Business Continuity | - |
| 2026-12-12 | Bravo Warehouse | STATUS.md |
| 2026-12-12 | Bravo Data Extraction | STATUS.md |
| 2026-12-11 | eBay | - |
| 2026-12-11 | Zoom Call Pipeline | - |
| 2026-12-11 | Website | - |
| 2026-12-11 | Valuation Core | README.md |
| 2026-12-11 | Store Conduct Watch | STATUS.md |
| 2026-12-11 | Sold Margin Review | STATUS.md |
| 2026-12-11 | Seasonal Campaigns | STATUS.md |
| 2026-12-11 | Refine Social Media | - |
| 2026-12-11 | Preston Knowledge Base | - |
| 2026-12-11 | Pawn Walks | STATUS.md |
| 2026-12-11 | Listing Management | STATUS.md |
| 2026-12-11 | Jewelry Count Reconciliation | STATUS.md |
| 2026-12-11 | Human Resources | - |
| 2026-12-11 | Health Optimization | STATUS.md |
| 2026-12-11 | Email Refinement | - |
| 2026-12-11 | Discount Outlier Review | STATUS.md |
| 2026-12-11 | Daily Funds Verification | - |
| 2026-12-11 | Compliance | - |
| 2026-12-10 | Precious Metals Settlements | - |
| 2026-12-10 | Bonus Program | - |
| 2026-12-09 | Valley Pawn Studios | STATUS.md |
| 2026-12-09 | Ai Optimized Marketing | - |
| 2026-12-08 | eBay Customer Campaign | - |
| 2026-12-07 | _tmp_markers | - |
| 2026-12-07 | Gold and Silver Markeitng | - |
| 2026-12-07 | Communcations | - |
| 2026-12-07 | Call Analysis | - |
| 2026-12-07 | Ask Valley Pawn | STATUS.md |
| 2026-12-03 | Short Term Rental Optimization | - |
| 2026-12-03 | Sales Tax | STATUS.md |
| 2026-12-03 | MobilePawn Participation | README.md |

<!-- LIVE-STATE:END -->
