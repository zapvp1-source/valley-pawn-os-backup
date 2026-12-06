# Vortex — Fleet page (leadership) — built 2026-12-03, NOT YET DEPLOYED (Vortex session deploys)

Joshua 12/3 6:56 PM: move the Fleet Deck into Vortex's leadership view; "i only want to see [it] in the vortex".
The standalone Fleet Deck window on the Mac is permanently off (bin/fleet_deck_window.sh now only closes leftovers).

What it adds (additive only):
- public/fleet.js — page "Fleet" under Admin in the leadership/owner menu (stores never see it). Wraps the existing
  navItems() so it survives the other overrides; load it LAST in index.html (after owner.js): <script src="/fleet.js?v=N"></script>
- api_lead.js — GET /api/fleet (needLead) returning snapshot part "fleet". Insert beside the other lead GET routes.
- Data is ALREADY flowing: Mac agent com.valleypawn.vortex-fleet (bin/vortex_fleet_push.py, every 2 min, only when changed)
  posts part "fleet" through the existing /api/ingest. No schema change.

Shows: agents total/healthy/running/failing/late, Mac memory/overflow/disk, Needs attention, Failing agents in plain words,
Late agents, Today's Tier-1 reports, automatic repairs (fleet medic). Banner if the Mac hasn't checked in for 10+ min.

Merge: copy public/fleet.js, add the script tag, paste api_lead.js, bump ?v=, `node --check`, deploy, open Admin > Fleet as
leadership and confirm real numbers. Then add "MERGED + DEPLOYED <date> by the Vortex session" below.

## 2026-12-04 9:40 AM — not deployed from the Fleet session (on purpose)
Joshua asked the Fleet session to merge and deploy. Live Vortex is v17 (owner.js, owner role, /api/owner — the Owner P&L).
The newest source on the Mac is _src-r7-signage-20261203.tgz = v15 with NO owner code in functions/api/[[path]].js.
Deploying from the Mac would remove the Owner layer. The session that built v17 holds the only copy of that source:
it must merge this folder AND save its full source here as _src-r8-owner-<date>.tgz so any session can deploy next time.

## MERGED + DEPLOYED 2026-12-04 9:50 AM ET by the Vortex session
fleet.js loaded last (after owner.js, ?v=19); GET /api/fleet (needLead) added before /api/docs. Verified with real fleet data: leadership/owner see Admin > Fleet; a store login gets 403 and no menu item. Full current source (v19, incl. Owner layer, saved dashboards, fleet; academy media excluded, unchanged) saved as vortex/_src-r8-owner-20261204.tgz — deploy from that, not from older tgz files.
