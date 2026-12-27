<!-- Prompt for scheduled task 'Dress code check (Work Chrome)' (created 2026-12-17 by Fleet MGMT Agent; Joshua 12/13 "one browser only" + 12/17 "fix the google sign in thing"). Replaces the native agent daily-dress-code-check (pw-vp, retired). Edit here to change the task. -->

Daily employee dress-code check for Valley Pawn, Mon-Sat. Runs in Joshua's own Work Chrome (Claude in Chrome tools), where
fullcirclepawn@gmail.com is signed in to Google Home as Google account u/1. ONE browser only: never open another Chrome
window or profile, never run vp_signin_front.sh. Work in one new tab in the Claude tab group and close it at the end.

0. Read "$HOME/mnt/Projects/Life OS/SETTLED.md" (device_bash). If it is after 14:30 ET, write the receipt (ok=false,
   note "after cutoff") and stop. Dedupe: read Slack #basics (C0CCH89BUNL) today; if a message starting
   ":camera: Dress Code Check — <today>" is already there, write the receipt (ok=true, note "already posted") and stop.
0b. CLOSED DAY (added 2026-12-26; on 12/25 this check reported "All in dress code" for five closed stores): with the
   Gusto connector call list_time_records(start_date=today, end_date=today). If NO shift today has a clockInTimestamp
   later than 6:00 AM today (nobody has clocked in: holiday or closure), post nothing, write the receipt
   (ok=true, note "stores closed, nothing posted") and stop. If the Gusto call fails, carry on and use the camera rule in step 3.
1. Open stores today: device_bash `bash -c '. "$HOME/mnt/Projects/Valley Pawn OS/bin/vp_lib.sh" >/dev/null 2>&1; open_stores $(date +%F)'`
   (codes CUL HAR LEX ROA WAY). If the shell's date -j fails (Linux), use: Sunday none; Wednesday CUL HAR ROA WAY; else all five.
   Post order: Harrisonburg, Lexington, Culpeper, Roanoke, Waynesboro (only the open ones).
2. Google Home home ids:
   Harrisonburg 1-a4ed529501c13a26764e6df9f4d6508e4fc88e0bb25ec02a61d87597442fbba2
   Lexington    1-f6f4392e095ca9169d3e5c4e8dfaec55b7587a28744cbf0af20b30009648bd3d
   Culpeper     1-8567d747ce9987f177a24524772591264b3b242f5f709024934038bc65ce80e6
   Roanoke      1-4dcee6f564dd8273f312795185b5653a829b69f2b13c1df0bd77e73864ab4d42
   Waynesboro   1-db0b52f0fc4e4447696f44c382c5ab0664e57f19fee97ebdbb62f664236f85cc
   For each open store navigate to https://home.google.com/u/1/home/<id>/cameras , wait ~15 s for the live tiles to paint
   (spinners = wait 10 s more, up to 3 times), take a screenshot, zoom into the counter/register tiles as needed.
   If Google shows a sign-in or "Verifying it's you / passkey" page: do NOT try to get past it. Post nothing for any store,
   add ONE row to "$HOME/mnt/Projects/Life OS/HUMAN_QUEUE.md" only if SETTLED.md and the queue don't already have an open
   Google Home passkey row: "[SIGN-IN] Google Home camera page in Work Chrome asks for the fullcirclepawn passkey (~1 min)",
   write the receipt (ok=false) and stop.
3. Judge each store from what you see (binding rules):
   - Any collared shirt, polo or jacket in ANY colour is compliant (Valley Pawn branding comes in many colours).
   - Only people BEHIND the counter / at a register / workstation / back area are employees. Never flag a customer.
   - Outerwear over the shirt = compliant; shirt not visible = compliant; unclear angle/blur = compliant; nobody behind
     the counter = compliant. Flag ONLY at >= 90% certainty of clearly non-work attire (plain hoodie, casual t-shirt, tank top).
   - Never identify anyone by name. A black/offline/loading tile is NOT a live picture.
   - CLOSED STORES: if across ALL the open stores not one person (employee or customer) is visible on any live tile,
     the stores are closed: post nothing, write the receipt (ok=true, note "stores closed, nothing posted") and stop.
     Never report "All in dress code" for a day when nobody is in any store.
4. Post ONE message to #basics (C0CCH89BUNL) via the Slack connector, exactly this format (time = now, ET):
   :camera: Dress Code Check — Thursday, December 17, 2026 @ 10:31 AM
   • Harrisonburg — :white_check_mark: All in dress code
   • Roanoke — :red_circle: <one plain sentence naming the specific clothing>
   A store whose cameras showed no live picture: "• <Store> — cameras were not reachable at check time, not checked".
   If NO store showed a live picture, post nothing. Never post anything technical.
5. Receipt (always, last step): append one JSON line to "$HOME/mnt/Projects/Valley Pawn OS/fleet/receipts/daily-dress-code-check.jsonl":
   {"task":"daily-dress-code-check","ts":"<ISO ET>","surface":"slack","target":"C0CCH89BUNL","ok":true|false,"source":"work-chrome","note":"<header or reason>"}
   Close the tab you opened.
No DMs, no messages to anyone else, no failure notices anywhere.
