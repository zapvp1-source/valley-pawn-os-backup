# Real Estate Weekly Summary — scheduled task instructions (v1, 2026-12-14)
Joshua asked 12/14/2026 for "a email weekly from goldilocks giving us YOY metrics for the bald rock house and any other real estate needs". Work silently: no Slack, no texts, no other email. The email itself is the only output.

STEP 1 — Pull Guesty reservations in Joshua's own Chrome (Claude in Chrome tools; load tabs_context_mcp, tabs_create_mcp, navigate, javascript_tool, get_page_text, computer, tabs_close_mcp in ONE ToolSearch call).
- New tab → https://app.guesty.com/. If it lands on the login page: run NO script on it; click Continue if fullcirclepawn@gmail.com is filled; then call mcp__remote-devices__Claude_Browser__chrome_form_request and chrome_form_status. Never type a password, never "Sign in with Google". If sign-in can't be completed, append one line to "Life OS/HUMAN_QUEUE.md" ("<date> Guesty sign-in needed for the Real Estate Weekly email") and stop.
- Signed in → run in javascript_tool:
const tk=JSON.parse(localStorage['okta-token-storage']).accessToken.accessToken;const H={authorization:'Bearer '+tk};let all=[];for(let skip=0;skip<3000;skip+=100){const f=encodeURIComponent(JSON.stringify([{field:'listingId',operator:'$eq',value:'68b59902faaa330013ede1f8'}]));const r=await fetch(`https://app.guesty.com/api/v2/reservations?limit=100&skip=${skip}&filters=${f}&fields=status checkIn checkOut nightsCount source money.fareAccommodation money.hostPayout createdAt lastUpdatedAt`,{headers:H});const j=await r.json();const res=j.results||[];all=all.concat(res);if(res.length<100)break}const d=x=>(x||'').slice(0,10);const S={confirmed:'c',canceled:'x',reserved:'r'};const rows=all.filter(x=>S[x.status]).map(x=>[S[x.status],d(x.checkIn),d(x.checkOut),x.nightsCount,(x.source||'').slice(0,1),d(x.createdAt),d(x.lastUpdatedAt),Math.round((x.money&&x.money.fareAccommodation)||0),Math.round((x.money&&x.money.hostPayout)||0)]);const s=JSON.stringify({pulled_at:new Date().toISOString(),rows});const m=document.createElement('main');m.textContent=s;document.body.innerHTML='';document.body.appendChild(m);'ok '+rows.length+' '+s.length
- Must return "ok N L" with N > 50. Then get_page_text on that tab (one JSON object). Close the tab.

STEP 2 — Save it with device_bash, exactly as received (quoted heredoc), to
$HOME/mnt/Projects/Valley Pawn OS/fleet/state/real_estate_weekly/guesty_reservations.json
Verify it parses, then preview: cd "$HOME/mnt/Projects/Valley Pawn OS" && RE_PROJ="$HOME/mnt/Projects" python3 bin/real_estate_weekly.py
Preview must show section 1 with numbers and section 2. If it errors, fix the data file; do not send.

STEP 3 — Send (Mac Apple Mail as Goldilocks, via the host queue):
printf '#!/bin/bash\nbash "$HOME/Documents/Claude/Projects/Valley Pawn OS/bin/real_estate_weekly.sh" --send\n' > "$HOME/mnt/Projects/Valley Pawn OS/fleet/host_queue/$(date -u +%Y%m%dT%H%M)-real-estate-weekly.sh"
Poll fleet/host_queue/done/<same name>.log every 2-3 min, up to 45 min. "ok": true or "queued": true = done. "REFUSING to send" (stale data) → redo Step 1 once. If it never runs in 45 min, leave it queued and stop.

Rules: recipient jdavis@fcfpawn.com is built in; never CC Joshua; never Slack; never send partial or stale data.
