PENDING MERGE INTO fleet/FAILURE_LEDGER.md (could not append directly — see note below)

| 2026-12-12 06:17 ET | roster-refresh | bin/roster_write.py and fleet/FAILURE_LEDGER.md are both iCloud dataless placeholders (0 blocks, OSError 35 Resource deadlock avoided on every read/append attempt from this session), so the Gusto+Slack candidate roster could not be validated or written; ROSTER.json was left unchanged. | NEEDS_HUMAN: no | OPEN |

Note: this is the same disk-pressure/dataless-file condition already logged in CHANGELOG.md around 2026-12-03/12-04 (DISK_HEALTH.md CRITICAL, OSError 35 on regen_portfolio.py and OPEN_ITEMS_REGISTER.md) and covered by the icloud_keep_local native agent. That agent had not rehydrated bin/roster_write.py or fleet/FAILURE_LEDGER.md as of this run. This file is a NEW file (dataless files can't be overwritten/appended from this session), left here for a human or a later successful run to fold into FAILURE_LEDGER.md and then delete.

hr/roster_candidate.json could also not be refreshed (it too is a dataless leftover from the 2026-12-11 run) — the freshly-built candidate data (18 active employees, Gusto+Slack matched, same headcount as the current ROSTER.json, no hires/terms since 2026-12-11) was not written anywhere on the Mac to avoid an unsafe overwrite of a locked file.
