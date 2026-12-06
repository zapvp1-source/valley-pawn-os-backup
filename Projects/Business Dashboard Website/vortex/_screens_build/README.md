# Vortex — Store screens (counter TVs) — built 2026-12-03, NOT YET DEPLOYED

What it adds (additive only):
- public/screen.html — the TV page. Fire TV Stick 4K Max + Fully Kiosk opens https://vortex-wq2.pages.dev/screen#<store token>.
  Rotates that store's slides, refreshes every 5 min, keeps last good slides offline, black outside store hours, reloads 4 AM.
- public/screens.js — leadership page "Store screens" (Task management menu): edit slides (headline, line, button, theme or
  photo background, seconds, run dates, which stores, on/off, order), store hours/days, copy each store's screen link.
- API (functions/api/[[path]].js): helper signageGet + default slides; public GET /api/screen/<token>[/img/<id>];
  lead GET/POST /api/signage, POST /api/signage/img. Data in settings k='signage'; slide pictures in files (store='SIGN').
- index.html: <script src="/screens.js">.

Source pieces: api_helper.js, api_public.js, api_lead.js (insert points: after publicUser(); before `if (path === "ingest"`;
before `if (path === "settings" && M === "GET")`). node --check passes.

WHY NOT LIVE: the live site (v=12, round4.js, 12/03) is newer than this local folder (v=11, no round4.js). The local
public/ and functions/ here were patched, but deploying this folder would roll back round 4. Merge these pieces into the
CURRENT Vortex source (wherever round 4 was built) and deploy from there. Backups of the pre-patch local files:
Valley Pawn OS/fleet/_backups/vortex_api.js.bak-pre-screens-20261203, vortex_index.html.bak-pre-screens-20261203.

Default store hours seeded: 9:00–18:00 Mon,Tue,Thu,Fri,Sat (WAY also Wed). Joshua confirmed these hours 12/3.
Hardware: 5x Samsung UN65M70HAFXZA (Amazon, Jan 6–22), 5x USX tilting mount, 5x Fire TV Stick 4K Max (Fire OS — Android,
needed for Fully Kiosk; the newer Fire TV Stick 4K / 4K Select run Vega OS and can't sideload).

## MERGED + DEPLOYED 2026-12-03 3:40 PM ET by the Vortex session
Merged into the current source (round 4) and deployed: public/screen.html, public/screens.js (loaded after round4.js), API helper/public/lead pieces. Live: https://vortex-wq2.pages.dev/screen#<token>; leadership menu Task management -> Store screens.
