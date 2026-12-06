"use strict";
/* Vortex — Fleet (Joshua 12/3: "i only want to see [the fleet deck] in the vortex"). Leadership/owner only.
   Data: snapshot part "fleet", pushed every 2 min by the Mac agent com.valleypawn.vortex-fleet (bin/vortex_fleet_push.py). */
Object.assign(ICON, { fleet: '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/><path d="M7 11l2-2 2 2 3-4 3 3"/>' });
(function () {
  const base = navItems;
  navItems = function () {
    const G = base();
    if (ST()) return G;
    const admin = G.find((g) => g[0] === "Admin") || G[G.length - 1];
    if (!admin[1].some((i) => i[0] === "fleet")) admin[1].unshift(["fleet", "Fleet"]);
    return G;
  };
})();
const fAgo = (iso) => { if (!iso) return "never"; const m = Math.round((Date.now() - new Date(iso)) / 60000);
  return m < 1 ? "just now" : m < 60 ? m + " min ago" : m < 1440 ? Math.floor(m / 60) + " hr ago" : Math.floor(m / 1440) + " days ago"; };
const fName = (n) => String(n || "").replace(/-/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
PAGES.fleet = async () => {
  let F;
  try { F = await api("/api/fleet"); } catch (e) { F = null; }
  if (!F || !F.counts) return pageTop("Fleet", "Mac Studio automations") + '<div class="panel empty">Waiting for the Mac Studio to send its first update (every 2 minutes).</div>';
  const c = F.counts, failing = (c.error || 0) + (c.notloaded || 0), v = F.vitals || {}, stale = (Date.now() - new Date(F.pushed || F.built)) > 10 * 60000;
  const tile = (k, val, d, cls) => `<div class="tile"><div class="k">${k}</div><div class="v" ${cls ? `style="color:var(--${cls})"` : ""}>${val}</div>${d ? `<div class="d">${d}</div>` : ""}</div>`;
  let h = pageTop("Fleet", `Mac Studio automations · updated ${fAgo(F.pushed || F.built)}${stale ? ' · <b style="color:var(--bad)">the Mac has not checked in for over 10 minutes</b>' : ""}`);
  h += `<div class="tiles">
    ${tile("Agents", num(F.total), `${num(c.ok || 0)} healthy`)}
    ${tile("Running now", num(c.running || 0), (F.running || []).slice(0, 4).map(fName).join(", "))}
    ${tile("Failing", num(failing), failing ? "last run did not finish" : "none", failing ? "bad" : "good")}
    ${tile("Late", num(c.stale || 0), "did not run when expected", c.stale ? "warn" : "")}
    ${tile("Mac memory", v.mem_used_pct != null ? Math.round(v.mem_used_pct) + "%" : "—", v.swap_used_gb != null ? `${v.swap_used_gb} of ${v.swap_total_gb} GB overflow in use` : "", v.mem_free_pct_sys != null && v.mem_free_pct_sys < 20 ? "warn" : "")}
    ${tile("Mac disk free", v.disk_free_gb != null ? v.disk_free_gb + " GB" : "—", v.disk_total_gb ? `of ${v.disk_total_gb} GB` : "", v.disk_free_gb != null && v.disk_free_gb < 60 ? "bad" : "")}
  </div>`;
  const att = F.attention || [];
  h += `<div class="panel"><h2>Needs attention<span class="r">${att.length}</span></h2>${att.length ? `<table><tr><th class="l">What</th><th class="l">Why</th></tr>${att.map((a) => `<tr><td class="l"><span style="color:var(--${a.sev === "bad" ? "bad" : "warn"})">●</span> ${esc(fName(a.what))}</td><td class="l">${esc(a.why)}</td></tr>`).join("")}</table>` : '<div class="empty">Nothing needs attention.</div>'}</div>`;
  const row = (a) => `<tr><td class="l"><b>${esc(fName(a.name))}</b></td><td class="l">${esc(a.what)}</td><td class="l">${esc(a.schedule || "")}</td><td>${fAgo(a.last)}</td></tr>`;
  h += `<div class="panel"><h2>Failing<span class="r">${(F.failing || []).length}</span></h2>${(F.failing || []).length ? `<table><tr><th class="l">Agent</th><th class="l">What happened</th><th class="l">Runs</th><th>Last ran</th></tr>${F.failing.map(row).join("")}</table>` : '<div class="empty">No failing agents.</div>'}</div>`;
  if ((F.late || []).length) h += `<div class="panel"><h2>Late<span class="r">${F.late.length}</span></h2><table><tr><th class="l">Agent</th><th class="l">What happened</th><th class="l">Runs</th><th>Last ran</th></tr>${F.late.map(row).join("")}</table></div>`;
  const R = F.reports || [];
  if (R.length) h += `<div class="panel"><h2>Today's reports<span class="r">${R.filter((r) => /POSTED|OK/.test(r.status)).length} posted</span></h2><table><tr><th class="l">Report</th><th class="l">Status</th><th>Due</th><th class="l">Note</th></tr>${R.map((r) => `<tr><td class="l">${esc(fName(r.task))}</td><td class="l" style="color:var(--${/MISSED/.test(r.status) ? "bad" : /POSTED|OK/.test(r.status) ? "good" : "ink2"})">${esc(r.status)}</td><td>${esc(r.sched || "")}</td><td class="l faint">${esc(r.note || "")}</td></tr>`).join("")}</table></div>`;
  const M = (F.medic || {}).actions || [];
  if (M.length) h += `<div class="panel"><h2>Automatic repairs<span class="r">${esc((F.medic || {}).today ?? "")} today</span></h2><table>${M.map((x) => `<tr><td>${fAgo(x.ts)}</td><td class="l">${esc(fName(x.agent))}</td><td class="l">${esc(x.what)}</td></tr>`).join("")}</table></div>`;
  return h;
};
