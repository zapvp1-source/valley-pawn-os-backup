# Integrations Registry — what Claude reaches WITHOUT a browser

<!-- machine generated daily 06:31 by bin/integrations_registry.py from fleet/integrations_catalog.json. Edit the catalog, not this file. -->
**Refreshed 2026-12-22 06:31.** Read this before saying any system needs a browser, a login, or "has no API". Key values are never written here — locations only.

## Reached by key or connector

| System | Key location | What it can do | Test today | Capability doc | Since |
|---|---|---|---|---|---|
| Action1 (store PCs) | `.vp_secrets/action1_api.json` | Read-only (Enterprise Viewer): endpoints, logged-on users, reports | OK — 12 PCs, 8 connected | Tech Stack Agent project: Workflow Hardening doc | 2026-12-04 |
| Intune / Microsoft Graph (store PCs) | `.vp_secrets/intune_graph_api.json (Entra app VP Fleet API (Claude))` | Read-only: managed devices, configuration, apps, scripts, service config | OK — 12 PCs, 12 compliant · expires 2028-12-03 (712 days) | Tech Stack Agent project: Workflow Hardening doc | 2026-12-04 |
| Chekkit (texting, reviews) | `Keychain vp-chekkit-token-CUL/WAY/HAR/LEX/ROA` | Texts, scheduled texts, conversations, customers/tags, review invites, reviews (read), leaderboard, team list (read). CANNOT: settings, add/remove staff, campaigns, opt-out rate | OK — all 5 stores | Communcations/CHEKKIT_API_CAPABILITY_MAP.md; bin/chekkit_api.py | 2026-10-05 |
| Mercury (bank) | `.vp_secrets/mercury_token` | Bank API — token returns 401 (expired 12/4 check); no automation uses it. Re-issue only if a Mercury job is built. | present (no automatic test) |  | 2026-07-27 |
| eBay (5 stores) | `.vp_secrets/ebay_*` | Listings, analytics, store tokens | present (no automatic test) | ebay-context skill | 2026-07-08 |
| Zoom Phone | `.vp_secrets/zoom_s2s.json` | Server-to-server OAuth | present (no automatic test) | vp-telecom-carriers skill | 2026-09-07 |
| BrightLocal | `.vp_secrets/brightlocal.json` | Listings API | present (no automatic test) | directory-listing-* skills | 2026-10-22 |
| Store traffic (Nest) | `.vp_secrets/store_traffic/` | Nest device access | present (no automatic test) | Tech Stack Agent project: Store Foot-Traffic Counter doc | 2026-11-10 |
| Slack webhooks | `.vp_secrets/slack_webhook_*` | Post to the two eBay channels | present (no automatic test) |  | 2026-07-08 |
| Claude connectors (cloud) | `claude.ai connector settings` | Gmail, Google Drive, Google Calendar, Slack, QuickBooks, Gusto, Brevo, DocuSign, Canva, PocketSmith, Apple Mail, WordPress, Windsor.ai, Ahrefs, HeyGen | present (no automatic test) | BUSINESS_OS.md Section 13.A |  |
| Anthropic API (Mac AI jobs) | `Keychain vp-agent-anthropic-key` | Claude API for the ~20 native AI jobs (text responder, review replies, call grading, Ask VP) | present (no automatic test) | bin/vp_ai.py | 2026-09-30 |
| Slack ops bot | `Keychain vp-ops-slack-bot-token` | Posts and reads for native agents | present (no automatic test) | bin/vp_slack.py |  |
| Alarm.com | `Keychain vp-alarmcom-password` | Old Security Team Alarm.com login (valleypawnculpeper); no longer used by the alarm health check since 2026-12-13 (stores moved to ADT) | present (no automatic test) | bin/alarm-health-check.sh |  |
| ADT Control (control.adt.com, Alarm.com-based) | `Keychain vp-adtcontrol (account Jdavis@fcfpawn.com)` | Monthly store alarm health check (multi-system login: Culpeper, Harrisonburg, Roanoke, Waynesboro); 2FA SMS to (804) 930-4221, this Mac trusted 2026-12-13 | present (no automatic test) | fleet/state/alarm-health-check/README.md | 2026-12-13 |
| Gusto (native jobs) | `Keychain vp-gusto-password` | Login used by native Gusto jobs (the Claude Gusto connector is separate) | present (no automatic test) | gusto-access skill |  |
| Vortex ingest | `Keychain vp-vortex-ingest` | Store dashboard (Vortex) data push | present (no automatic test) | bin/vortex_live.py |  |
| VSP eReceivables (NICS fees) | `Keychain vp-vsp-portal-password, vp-vsp-ach-*` | Portal login + ACH details used by the monthly fee run; Joshua makes the final Pay click | present (no automatic test) | vsp-nics-fee-payment skill |  |
| Goldilocks email sender (all automated email) | `bin/goldilocks_mail.py via Apple Mail account jdavis@fcfpawn.com (no secret of its own); ledger fleet/state/goldilocks_mail/sent.jsonl` | From 'Goldilocks <goldilocks@fcfpawn.com>' once the Workspace alias + Gmail Send-mail-as + Mail address exist; until then 'Goldilocks <jdavis@fcfpawn.com>' | present (no automatic test) | fleet/state/alarm-health-check/README.md (Goldilocks section); CHANGELOG 2026-12-14 | 2026-12-14 |
| Verdocs (e-signature, Bald Rock agreements) | `.vp_secrets/verdocs.json` | API key 'Mac Studio fleet - Bald Rock agreements (2026-12-20)', Personal, acts as Joshua Davis: list/send envelopes, templates, profile. Script bin/verdocs_api.py | present (no automatic test) | fleet/task_prompts/bald-rock-15-day-contract.md (VERDOCS BY API KEY) | 2026-12-20 |

## Browser-only (and why)

| System | Why |
|---|---|
| Bravo POS | Desktop app in Parallels, driven by the AHK pipeline (not Chrome) |
| Indeed | No employer API for our plan |
| Amazon Business | No ordering API for our account |
| VSP eReceivables (NICS fees) | State portal, no API |
| Comcast / Spectrum portals | No API |
| signs.com | No API |
| Chekkit settings / staff / campaigns | Chekkit's API does not cover them |
| Intune and Action1 changes | Deliberate: changes stay manual with Joshua's approval |

## Found on the Mac but NOT in the catalog

- `vp-adt-user-codes` — add a row to fleet/integrations_catalog.json
- `vp-vsp-ach-account` — add a row to fleet/integrations_catalog.json
- `vp-vsp-ach-name` — add a row to fleet/integrations_catalog.json
- `vp-vsp-ach-routing` — add a row to fleet/integrations_catalog.json

## Rule for every session
When you add a key, token, API or connector: (1) store it in ~/.vp_secrets (chmod 600) or the Keychain (vp-*), (2) add a row to fleet/integrations_catalog.json the same day, (3) one CHANGELOG line. This file rebuilds itself the next morning.
