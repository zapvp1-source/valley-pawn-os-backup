"use strict";
/* Vortex — Valley Pawn store management. One page app; data from /api. */
const STORES = ["CUL", "HAR", "LEX", "ROA", "WAY"];
const NAMES = { CUL: "Culpeper", HAR: "Harrisonburg", LEX: "Lexington", ROA: "Roanoke", WAY: "Waynesboro" };
const MON = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const S = { me: null, view: localStorage.getItem("vx_view") || "", data: {}, lib: null, libSel: {}, q: "", dayTab: "sold" };

/* ───────── small helpers */
const esc = (s) => String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const $ = (n) => "$" + Math.round(n || 0).toLocaleString("en-US");
const $c = (n) => n == null ? "—" : "$" + Number(n).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const $k = (n) => { n = n || 0; if (Math.abs(n) >= 1e6) return "$" + (n / 1e6).toFixed(2) + "M"; return Math.abs(n) >= 10000 ? "$" + (n / 1000).toFixed(Math.abs(n) >= 100000 ? 0 : 1) + "K" : $(n); };
const pct = (x, d) => x == null || isNaN(x) ? "—" : (x * 100).toFixed(d || 0) + "%";
const num = (n) => n == null ? "—" : Math.round(n).toLocaleString("en-US");
const sum = (a) => a.reduce((t, x) => t + (x || 0), 0);
const ymd = (d) => { d = d || new Date(); return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"); };
const addDays = (s, n) => { const d = new Date(s + "T12:00:00"); d.setDate(d.getDate() + n); return ymd(d); };
const monLabel = (m) => MON[+m.slice(5) - 1] + " " + m.slice(0, 4);
const addMonths = (m, k) => { let y = +m.slice(0, 4), mo = +m.slice(5) - 1 + k; y += Math.floor(mo / 12); mo = ((mo % 12) + 12) % 12; return y + "-" + String(mo + 1).padStart(2, "0"); };
const daysIn = (m) => new Date(+m.slice(0, 4), +m.slice(5), 0).getDate();
const dayLabel = (d, long) => new Date(d + "T12:00:00").toLocaleDateString("en-US", long ? { weekday: "long", month: "long", day: "numeric" } : { weekday: "short", month: "short", day: "numeric" });
const dot = (s) => `<span class="dot" style="background:var(--s-${s})"></span>`;
const ib = (k) => window.HELP[k] ? `<button class="ib" data-help="${k}" aria-label="What is this?">i</button>` : "";
const sampleTag = (e) => e && e.sample ? '<span class="sample">sample</span>' : "";
const ordinal = (n) => n + (["th", "st", "nd", "rd"][n % 10 > 3 || Math.floor(n % 100 / 10) === 1 ? 0 : n % 10]);
function chg(a, b) {
  if (a == null || !b) return '<span class="faint">—</span>';
  const c = (a - b) / Math.abs(b);
  return `<span class="${c >= 0 ? "up" : "down"}">${c >= 0 ? "▲" : "▼"} ${Math.abs(c * 100).toFixed(1)}%</span>`;
}
const isLead = () => S.me && S.me.role === "lead";
const ST = () => S.me.role === "store" ? S.me.store : (S.view || "");
const weekStart = (d) => { const x = new Date((d || ymd()) + "T12:00:00"); x.setDate(x.getDate() - ((x.getDay() + 6) % 7)); return ymd(x); };

async function api(path, opt) {
  opt = opt || {};
  const r = await fetch(path, { method: opt.method || "GET", headers: opt.body ? { "content-type": "application/json" } : {}, body: opt.body ? JSON.stringify(opt.body) : undefined, credentials: "same-origin" });
  let j = {}; try { j = await r.json(); } catch {}
  if (!r.ok) { if (r.status === 401 && path !== "/api/login" && !path.startsWith("/api/pin") && !path.startsWith("/api/entries")) { S.me = null; } throw new Error(j.error || "Something went wrong."); }
  return j;
}
async function getData(force) {
  const key = ST() || "company";
  if (!force && S.data[key]) return S.data[key];
  const d = await api("/api/data" + (isLead() && ST() ? "?store=" + ST() : ""));
  S.data[key] = d; return d;
}
async function entries(kind, extra) {
  const p = new URLSearchParams({ kind, ...(extra || {}) });
  if (ST()) p.set("store", ST());
  return (await api("/api/entries?" + p)).entries;
}

/* ───────── routing + shell */
const ICON = {
  home: '<path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6h-6v6H4a1 1 0 0 1-1-1z"/>',
  closeout: '<path d="M9 11l3 3 8-8"/><path d="M20 12v7a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h9"/>',
  returns: '<path d="M9 14L4 9l5-5"/><path d="M4 9h11a5 5 0 0 1 0 10h-3"/>',
  tasks: '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 8h8M8 12h8M8 16h5"/>',
  markdowns: '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="8.5" r="1.3"/>',
  ebay: '<path d="M6 7h12l-1 13H7z"/><path d="M9 7a3 3 0 0 1 6 0"/>',
  goals: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5"/>',
  supplies: '<path d="M3 7l9-4 9 4-9 4z"/><path d="M3 7v10l9 4 9-4V7"/><path d="M12 11v10"/>',
  scoreboard: '<path d="M6 20V10M12 20V4M18 20v-7"/>',
  reports: '<path d="M4 4h12l4 4v12H4z"/><path d="M8 12h8M8 16h8M8 8h5"/>',
  team: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><circle cx="17" cy="9" r="2.5"/><path d="M16 14.5a5 5 0 0 1 5.5 5"/>',
  academy: '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c3 2.5 9 2.5 12 0v-5"/><path d="M22 9v6"/>',
  training: '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c3 2.5 9 2.5 12 0v-5"/><path d="M22 9v6"/>',
  help: '<circle cx="12" cy="12" r="9"/><path d="M9.5 9a2.5 2.5 0 1 1 3.5 2.3c-.7.3-1 .9-1 1.7v.5"/><circle cx="12" cy="17" r=".6"/>',
};
const ico = (k) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${ICON[k] || ""}</svg>`;

function navItems() {
  // Stores: their numbers, their work and their training. Leadership: reporting and task management.
  if (ST()) {
    const G = [["My store", [["home", "Home"], ["scoreboard", "Scoreboard"]]],
      ["Today's work", [["closeout", "Close out"], ["tasks", "Tasks & audits"], ["returns", "Returns"], ["markdowns", "Markdowns"], ["ebay", "eBay desk"]]],
      ["This week", [["goals", "Goals"], ["supplies", "Supplies"]]],
      ["Learn", [["academy", "Academy"], ["help", "How do I…"]]]];
    if (isLead()) G.push(["Leadership", [["team", "Team & logins"]]]);
    return G;
  }
  return [["Reporting", [["home", "Company"], ["closeout", "Close-out board"], ["scoreboard", "Scoreboard"], ["returns", "Returns"], ["markdowns", "Markdowns"], ["goals", "Store goals"], ["training", "Training"], ["reports", "Reports"]]],
    ["Task management", [["tasks", "Tasks & audits"], ["supplies", "Supply approvals"], ["ebay", "eBay queue"]]],
    ["Admin", [["team", "Team & logins"], ["help", "How do I…"]]]];
}
function route() { const h = (location.hash || "#/home").slice(2).split("/"); return { page: h[0] || "home", args: h.slice(1) }; }

async function render() {
  const app = document.getElementById("app");
  closePop();
  const r = route();
  if (r.page === "setup" || r.page === "start") return renderSetup(app, r);
  if (r.page === "snap") { if (typeof renderSnap !== "function") return document.addEventListener("DOMContentLoaded", render, { once: true }); return renderSnap(r.args[0]); }
  if (!S.me) { try { S.me = (await api("/api/me")).user; } catch { S.me = null; } }
  if (!S.me) return renderLogin(app);
  if (S.me.role === "store") S.view = "";
  const items = navItems();
  const st = ST();
  app.innerHTML = `
    <div class="mobilebar"><button data-act="menu">☰</button><b>VORTEX</b><span class="muted" style="color:#aeb8cb">${esc(st ? NAMES[st] : "Company")}</span></div>
    <nav class="side" id="side">
      <div class="brand"><div class="mark">V</div><div class="wm">VORTEX<small>Valley Pawn</small></div></div>
      <div class="where">${isLead() ? `<span style="display:flex;align-items:center;gap:6px">Viewing ${ib("view_as")}</span>
        <select data-act="view">${['<option value="">All stores — company</option>'].concat(STORES.map((s) => `<option value="${s}" ${S.view === s ? "selected" : ""}>${NAMES[s]}</option>`)).join("")}</select>`
        : `<b>${esc(NAMES[S.me.store] || "")}</b>Store`}</div>
      ${items.map(([g, L]) => `<div class="grp">${g}</div>` + L.map(([k, t]) => `<a class="nv ${r.page === k || (k === "home" && r.page === "day") || (k === "training" && r.page === "training") ? "on" : ""}" href="#/${k}">${ico(k === "home" && !st ? "scoreboard" : k)}<span>${t}</span></a>`).join("")).join("")}
      <div class="foot">Signed in as <b style="color:#fff">${esc(S.me.name)}</b><br><button data-act="logout">Sign out</button></div>
    </nav>
    <main id="main"><div class="empty">Loading…</div></main>`;
  const main = document.getElementById("main");
  try {
    const fn = PAGES[r.page] || PAGES.home;
    main.innerHTML = await fn(r.args);
    if (AFTER[r.page]) AFTER[r.page](r.args);
  } catch (e) {
    if (!S.me) return render();
    main.innerHTML = `<div class="msg err">${esc(e.message)}</div>`;
  }
  window.scrollTo(0, 0);
}
function pageTop(title, sub, right) {
  if (S._noTop) return "";
  return `<div class="top"><div><h1>${title}</h1>${sub ? `<div class="sub">${sub}</div>` : ""}</div><div class="grow"></div>${right || ""}</div>`;
}

/* ───────── login + setup */
function renderLogin(app, msg) {
  app.innerHTML = `<div class="login"><form class="box" data-form="login">
    <div class="brand"><div class="mark">V</div><div class="wm">VORTEX<small>Valley Pawn</small></div></div>
    ${msg ? `<div class="msg err">${esc(msg)}</div>` : ""}
    <label class="f"><span>Username</span><input class="in" name="username" autocomplete="username" autofocus required></label>
    <label class="f"><span>Password</span><input class="in" type="password" name="password" autocomplete="current-password" required></label>
    <button class="btn primary big" style="width:100%;justify-content:center">Sign in</button>
    <p class="muted" style="font-size:13px;margin:14px 0 0">Forgot your password? Ask leadership for a new setup link.</p>
  </form></div>`;
}
async function renderSetup(app, r) {
  const token = r.args[0] || "";
  let invite = null, err = "";
  if (r.page === "setup") { try { invite = (await api("/api/setup/" + token)).invite; } catch (e) { err = e.message; } }
  app.innerHTML = `<div class="login"><form class="box" data-form="setup" data-page="${r.page}" data-token="${esc(token)}">
    <div class="brand"><div class="mark">V</div><div class="wm">VORTEX<small>Valley Pawn</small></div></div>
    ${err ? `<div class="msg err">${esc(err)}</div>` : ""}
    ${invite ? `<p>Welcome, <b>${esc(invite.name)}</b>. Your username is <b>${esc(invite.username)}</b>${invite.store ? ` for ${esc(NAMES[invite.store])}` : ""}. Choose a password to finish.</p>`
      : r.page === "start" ? `<p>Set up the first leadership login.</p>
      <label class="f"><span>Your name</span><input class="in" name="name" required></label>
      <label class="f"><span>Username</span><input class="in" name="username" autocomplete="username" required></label>` : ""}
    ${err ? "" : `<label class="f"><span>Password (10 or more characters)</span><input class="in" type="password" name="password" autocomplete="new-password" minlength="10" required></label>
    <label class="f"><span>Type it again</span><input class="in" type="password" name="password2" autocomplete="new-password" minlength="10" required></label>
    <button class="btn primary big" style="width:100%;justify-content:center">Save and sign in</button>`}
  </form></div>`;
}

/* ───────── charts (one axis, hover) */
function lineChart(el, labels, series, fmt, opts) {
  opts = opts || {}; if (!el) return;
  const W = el.clientWidth || 800, H = opts.h || 240, L = 56, R = 100, T = 12, B = 26;
  const all = []; series.forEach((s) => s.v.forEach((x) => { if (x != null) all.push(x); }));
  if (!all.length) { el.innerHTML = '<div class="empty">No data yet</div>'; return; }
  let mn = Math.min(...all), mx = Math.max(...all); if (opts.zero || (mn > 0 && mn < mx * .35)) mn = Math.min(mn, 0); if (mx === mn) mx = mn + 1;
  const pad = (mx - mn) * .08; mx += pad; if (mn !== 0) mn -= pad;
  const n = labels.length, X = (i) => L + (n < 2 ? 0 : i * (W - L - R) / (n - 1)), Y = (v) => T + (mx - v) * (H - T - B) / (mx - mn);
  let s = `<svg width="${W}" height="${H}">`;
  for (let g = 0; g <= 4; g++) { const gv = mn + (mx - mn) * g / 4, gy = Y(gv); s += `<line x1="${L}" x2="${W - R}" y1="${gy}" y2="${gy}" stroke="var(--grid)"/><text x="${L - 8}" y="${gy + 4}" text-anchor="end">${fmt(gv)}</text>`; }
  const step = Math.max(1, Math.ceil(n / 12));
  for (let i = 0; i < n; i += step) s += `<text x="${X(i)}" y="${H - 7}" text-anchor="middle">${esc(labels[i])}</text>`;
  const ends = [];
  series.forEach((se) => {
    let d = "", pen = false, last = null;
    se.v.forEach((v, i) => { if (v == null) { pen = false; return; } d += (pen ? "L" : "M") + X(i).toFixed(1) + " " + Y(v).toFixed(1); pen = true; last = i; });
    s += `<path d="${d}" fill="none" stroke="${se.c}" stroke-width="${se.w || 2}" stroke-linejoin="round" stroke-linecap="round"/>`;
    if (last != null) { s += `<circle cx="${X(last)}" cy="${Y(se.v[last])}" r="3.5" fill="${se.c}" stroke="#fff" stroke-width="2"/>`; ends.push({ y: Y(se.v[last]), x: X(last), name: se.name }); }
  });
  ends.sort((a, b) => a.y - b.y); for (let k = 1; k < ends.length; k++) if (ends[k].y - ends[k - 1].y < 13) ends[k].y = ends[k - 1].y + 13;
  ends.forEach((e) => { s += `<text x="${e.x + 8}" y="${e.y + 4}" style="fill:var(--text)">${esc(e.name)}</text>`; });
  s += `<line class="xh" y1="${T}" y2="${H - B}" stroke="var(--faint)" stroke-dasharray="3 3" style="display:none"/><rect x="${L}" y="${T}" width="${W - L - R}" height="${H - T - B}" fill="transparent"/></svg>`;
  el.innerHTML = s;
  const svg = el.firstChild, xh = svg.querySelector(".xh"), tip = document.getElementById("tip");
  svg.addEventListener("mousemove", (ev) => {
    const r = svg.getBoundingClientRect(), i = Math.max(0, Math.min(n - 1, Math.round((ev.clientX - r.left - L) / ((W - L - R) / Math.max(1, n - 1)))));
    xh.setAttribute("x1", X(i)); xh.setAttribute("x2", X(i)); xh.style.display = "";
    const rows = series.map((se) => ({ n: se.name, c: se.c, v: se.v[i] })).filter((x) => x.v != null).sort((a, b) => b.v - a.v);
    tip.innerHTML = `<b>${esc((opts.full || labels)[i])}</b><br>` + rows.map((x) => `<span class="dot" style="background:${x.c}"></span>${esc(x.n)} &nbsp;<b>${fmt(x.v)}</b>`).join("<br>");
    tip.style.display = "block"; tip.style.left = Math.min(innerWidth - tip.offsetWidth - 10, ev.clientX + 14) + "px"; tip.style.top = ev.clientY + 14 + "px";
  });
  svg.addEventListener("mouseleave", () => { xh.style.display = "none"; tip.style.display = "none"; });
}

/* ───────── shared numbers */
function curMonth(M) { const ms = Object.keys(M || {}).sort(); return ms[ms.length - 1]; }
function storeMonth(d, s) {
  const M = d.money?.months || {}, cur = curMonth(M), c = cur && M[cur][s];
  if (!c) return null;
  const dim = daysIn(cur), dn = c.full ? dim : +c.through.slice(8), el = dn / dim;
  return { cur, c, dim, dn, el, pace: c.net / el, left: dim - dn, prev: (M[addMonths(cur, -1)] || {})[s], ly: (M[addMonths(cur, -12)] || {})[s], goal: ((d.store?.targets || {})[cur] || {})[s] };
}
function actItems(d, s) {
  const days = Object.keys(d.days || {}).sort(), ld = days[days.length - 1], x = ld ? d.days[ld] : {};
  const fr = (k) => ((x[k] || {}).flag_rows || []).filter((r) => r.store === s);
  const A = [];
  let a = fr("intake").sort((p, q) => (p.margin || 0) - (q.margin || 0));
  if (a.length) A.push({ n: a.length, t: "Paid too much on intake", h: "overpay", go: `#/day/${s}/${ld}/intake`, lines: a.slice(0, 3).map((r) => `${esc(r.cat)}: paid ${$(r.paid)}, worth about ${$(r.value)}${r.who ? " (" + esc(r.who) + ")" : ""}`) });
  a = fr("sold");
  if (a.length) A.push({ n: a.length, t: "Sold too cheap", h: "sold_cheap", go: `#/day/${s}/${ld}/flagsold`, lines: a.slice(0, 3).map((r) => `${esc((r.desc || "").slice(0, 44))}: sold ${$(r.sale)}${r.crit ? " — under cost" : ""}`) });
  a = fr("discount").sort((p, q) => (q.off || 0) - (p.off || 0));
  if (a.length) A.push({ n: a.length, t: "Discounted more than the age allows", h: "discount", go: `#/day/${s}/${ld}/discount`, lines: a.slice(0, 3).map((r) => `${esc((r.desc || "").slice(0, 44))}: ${$(r.ticket)} → ${$(r.sale)}`) });
  const up = (((d.store?.todo || {}).unpriced || {}).stores || {})[s];
  if (up && up.n) A.push({ n: up.n, t: "Items waiting for a price tag", h: "unpriced", lines: [`${$(up.cost)} of inventory at cost that can't sell yet`] });
  const mk = (((d.store?.todo || {}).markdown || {}).stores || {})[s];
  if (mk && mk.items && mk.items.length) A.push({ n: mk.items.length, t: "Items over a year old to mark down", h: "markdowns", go: "#/markdowns", lines: [`${$(sum(mk.items.map((r) => r.price)))} at ticket price. Open Markdowns to check them off.`] });
  const lay = (((d.store?.todo || {}).layaway || {}).stores || {})[s];
  if (lay && lay.n) { const seen = {}; A.push({ n: lay.n, t: "Layaways behind on a payment", h: "late_layaway", lines: lay.late.filter((r) => !seen[r.who] && (seen[r.who] = 1)).map((r) => `${esc(r.who)} — due ${dayLabel(r.due)}`) }); }
  return { A, ld };
}

/* ───────── pages */
const PAGES = {}, AFTER = {};

PAGES.home = async () => {
  if (!ST()) return companyPage();
  const s = ST(), d = await getData();
  if (d.empty) return pageTop(NAMES[s]) + '<div class="panel empty">Numbers arrive after the next overnight refresh.</div>';
  const m = storeMonth(d, s);
  let h = pageTop(NAMES[s], m ? `${monLabel(m.cur)} · numbers through ${dayLabel(m.c.through)}` : "");
  h += newMonthNote(m && m.cur);
  if (!m) return h + '<div class="panel empty">No figures for this store yet.</div>';
  h += '<div class="grid2">';
  if (m.goal) {
    const p = m.c.net / m.goal, ahead = m.c.net - m.goal * m.el, need = Math.max(0, m.goal - m.c.net);
    h += `<div class="panel goal"><div class="k">Bonus goal ${ib("bonus")}</div>
      <div class="big">${pct(p)} <span class="of">of ${$(m.goal)}</span></div>
      <div class="gbar"><i style="width:${Math.min(100, p * 100).toFixed(1)}%;background:var(--${ahead >= 0 ? "good" : "bad"})"></i><b style="left:${(m.el * 100).toFixed(1)}%"></b></div>
      <div class="grow2"><span>${$(m.c.net)} so far</span><span>${pct(m.el)} of the month gone ${ib("pace_marker")}</span></div>
      <div class="verdict ${ahead >= 0 ? "up" : "down"}">${need <= 0 ? "Goal reached ✓" : m.left <= 0 ? "Finished short by " + $(need) : ahead >= 0 ? "Ahead of pace by " + $(ahead) : "Behind pace by " + $(-ahead)}</div>
      ${need > 0 && m.left > 0 ? `<div class="muted" style="display:flex;gap:6px;align-items:center">${m.left > 0 ? `Need ${$(need)} more — about <b style="color:var(--text)">${$(need / m.left)} a day</b> for ${m.left} day${m.left > 1 ? "s" : ""}` : "Short by " + $(need)} ${ib("need_day")}</div>` : ""}
      ${isLead() ? companyRankLine(d, s, m) : ""}</div>`;
  } else h += `<div class="panel goal"><div class="k">Bonus goal ${ib("bonus")}</div><div class="empty">No goal set for ${monLabel(m.cur)} yet.</div></div>`;
  const T = d.store?.trail?.stores?.[s], tm = d.store?.trail?.month;
  const row = (k, v, x, hk) => `<tr><td class="l">${k} ${hk ? ib(hk) : ""}</td><td><b>${v}</b></td><td>${x}</td></tr>`;
  h += `<div class="panel"><div class="k">Where we stand ${ib("stand")}</div><table class="stand">
    ${row("This month, at this pace", $(m.pace), "", "pace")}
    ${row("vs last month (" + MON[+addMonths(m.cur, -1).slice(5) - 1] + ")", m.prev ? $(m.prev.net) : "—", chg(m.pace, m.prev && m.prev.net))}
    ${row("vs " + monLabel(addMonths(m.cur, -12)), m.ly ? $(m.ly.net) : "—", chg(m.pace, m.ly && m.ly.net))}
    ${T ? row("Year to date, through " + MON[+tm.slice(5) - 1], $(T["ytd-current"]), chg(T["ytd-current"], T["ytd-prior"]) + ' <span class="faint">vs last year</span>', "ytd")
        + row("Last 12 months", $(T["t12m-current"]), chg(T["t12m-current"], T["t12m-prior"]) + ' <span class="faint">vs prior 12</span>', "ttm") : ""}
  </table></div></div>`;
  const { A, ld } = actItems(d, s);
  const tasks = (await entries("task")).filter((e) => e.status !== "done" && !(e.data.done || {})[s]);
  try { // training due and Floor Checks waiting
    const AC = await academyData(s), team = AC.staff.filter((p) => p.store === s), od = [], fc = [];
    team.forEach((p) => { const x = personState(AC, p); if (x.status === "overdue" || x.status === "due") od.push(`${esc(p.name)} — Level ${x.cur.key} due ${dayLabel(x.cur.due)}`); x.levels.forEach((lv) => lv.fcNeed.forEach((l) => fc.push(`${esc(p.name)}: ${esc(l.title)}`))); });
    if (od.length) A.push({ n: od.length, t: "Academy training due", h: "academy", go: "#/academy", lines: od.slice(0, 4) });
    if (fc.length) A.push({ n: fc.length, t: "Floor Checks waiting for the manager", h: "floor_check", go: "#/academy", lines: fc.slice(0, 4) });
  } catch {}
  h += `<div class="panel"><h2>Act on today ${ib("act")}${ld ? `<span class="r">from ${dayLabel(ld, true)}</span>` : ""}</h2>`;
  if (tasks.length) h += `<div class="todo" data-go="#/tasks"><span class="n">${tasks.length}</span><div><span class="t">Open tasks from leadership</span><ul>${tasks.slice(0, 3).map((t) => `<li>${esc(t.data.title)}${t.data.due ? " — due " + dayLabel(t.data.due) : ""}${sampleTag(t)}</li>`).join("")}</ul></div></div>`;
  h += A.map((t) => `<div class="todo" ${t.go ? `data-go="${t.go}"` : ""}><span class="n">${t.n}</span><div><span class="t">${t.t}</span> ${ib(t.h)}<ul>${t.lines.map((l) => `<li>${l}</li>`).join("")}${t.n > t.lines.length && t.lines.length > 1 ? `<li class="muted">and ${t.n - t.lines.length} more</li>` : ""}</ul></div></div>`).join("");
  if (!A.length && !tasks.length) h += '<div class="todo"><span class="n ok">✓</span><div><span class="t">Nothing needs attention</span></div></div>';
  h += "</div>";
  if (isLead()) h += recentDays(d, s);
  h += `<div class="panel"><h2>This year against last year ${ib("trend")}</h2><div class="legend"><span>${dot(s)}This year</span><span><span class="dot" style="background:var(--faint)"></span>Last year</span></div><div id="c1"></div></div>`;
  return h;
};
AFTER.home = () => {
  const s = ST(); if (!s) return companyChart();
  const d = S.data[s], M = d && d.money?.months; if (!M) return;
  const y = curMonth(M).slice(0, 4), ty = [], lyv = [];
  for (let i = 1; i <= 12; i++) { const mm = String(i).padStart(2, "0"), a = (M[y + "-" + mm] || {})[s], b = (M[(y - 1) + "-" + mm] || {})[s]; ty.push(a && a.full ? a.net : null); lyv.push(b && b.full ? b.net : null); }
  lineChart(document.getElementById("c1"), MON, [{ name: String(y - 1), c: "var(--faint)", v: lyv }, { name: y, c: `var(--s-${s})`, w: 2.5, v: ty }], $k, { h: 230 });
};
function newMonthNote(cur) {
  const now = ymd().slice(0, 7);
  return cur && cur < now ? `<div class="msg info">${MON[+now.slice(5) - 1]} numbers start after the first Bravo pull of the month. Below is how ${MON[+cur.slice(5) - 1]} finished.</div>` : "";
}
function companyRankLine(d, s) {
  const core = S.data.company; if (!core) return "";
  const M = core.money.months, cur = curMonth(M), T = core.store.targets[cur] || {};
  const rk = STORES.filter((k) => M[cur][k] && T[k]).sort((a, b) => M[cur][b].net / T[b] - M[cur][a].net / T[a]);
  return rk.includes(s) ? `<div class="muted" style="margin-top:6px">${ordinal(rk.indexOf(s) + 1)} of ${rk.length} stores on percent of goal <span class="pill blue">leadership only</span></div>` : "";
}
function recentDays(d, s) {
  const days = Object.keys(d.days || {}).sort().reverse().slice(0, 14);
  if (!days.length) return "";
  return `<div class="panel"><h2>Day by day ${ib("drill_days")}<span class="r">click a day for every item</span></h2><table><tr><th>Day</th><th>Sold</th><th>Sales</th><th>Margin</th><th>Avg discount</th><th>Taken in</th><th>Intake margin</th><th>Flags</th></tr>
    ${days.map((dd) => { const b = d.days[dd], so = b.sold?.stores?.[s] || {}, di = b.discount?.stores?.[s] || {}, it = b.intake?.stores?.[s] || {};
      const fl = (so.flags || 0) + (di.flags || 0) + (it.flags || 0);
      return `<tr class="go" data-go="#/day/${s}/${dd}"><td>${dayLabel(dd)}</td><td>${num(so.items)}</td><td>${so.rev != null ? $(so.rev) : "—"}</td><td>${pct(so.margin)}</td><td>${pct(di.pct)}</td><td>${num(it.items)}</td><td>${pct(it.margin)}</td><td>${fl ? `<span class="pill bad">${fl}</span>` : '<span class="pill ok">0</span>'}</td></tr>`; }).join("")}
  </table></div>`;
}

async function companyPage() {
  const d = await getData();
  if (d.empty) return pageTop("Company") + '<div class="panel empty">Numbers arrive after the next overnight refresh.</div>';
  const M = d.money.months, cur = curMonth(M), C = M[cur], T = (d.store.targets || {})[cur] || {};
  const st = STORES.filter((s) => C[s]);
  const through = st.map((s) => C[s].through).sort()[0], full = st.every((s) => C[s].full), dim = daysIn(cur), dn = full ? dim : +through.slice(8), el = dn / dim;
  const tot = (m, k) => { const o = M[m]; if (!o) return null; let t = 0, any = false; STORES.forEach((s) => { if (o[s] && o[s][k] != null) { t += o[s][k]; any = true; } }); return any ? t : null; };
  const net = tot(cur, "net"), goal = sum(st.map((s) => T[s])), prev = addMonths(cur, -1), ly = addMonths(cur, -12);
  const co = await api("/api/entries?kind=closeout&from=" + addDays(ymd(), -1));
  const started = {}; (await api("/api/entries?kind=closeout&from=2026-01-01")).entries.forEach((e) => { started[e.store] = 1; });
  const closed = {}; co.entries.forEach((e) => { (closed[e.date] = closed[e.date] || {})[e.store] = e; });
  let h = pageTop("Company", `${monLabel(cur)} · numbers through ${dayLabel(through)} ${ib("company")}`) + newMonthNote(cur);
  h += `<div class="tiles">
    <div class="tile"><div class="k">${full ? "Net revenue" : "Net revenue so far"}</div><div class="v">${$(net)}</div><div class="d">${pct(net / goal)} of ${$(goal)} goal</div></div>
    <div class="tile"><div class="k">${full ? "Finished at" : "On pace for " + ib("pace")}</div><div class="v">${$(net / el)}</div><div class="d">${chg(net / el, tot(prev, "net"))} vs ${MON[+prev.slice(5) - 1]} · ${chg(net / el, tot(ly, "net"))} vs last year</div></div>
    <div class="tile"><div class="k">New loans</div><div class="v">${tot(cur, "new_loans") == null ? "—" : $k(tot(cur, "new_loans"))}</div><div class="d">${num(tot(cur, "new_loans_n"))} loans</div></div>
    <div class="tile"><div class="k">Loans out</div><div class="v">${tot(cur, "loan_bal") == null ? "—" : $k(tot(cur, "loan_bal"))}</div></div>
    <div class="tile"><div class="k">Inventory at cost</div><div class="v">${$k(sum(STORES.map((s) => (d.money.inventory.stores[s] || {}).cost)))}</div></div>
  </div>`;
  h += `<div class="panel"><h2>Stores<span class="r">click a store to see its screen and drill down</span></h2><table>
    <tr><th>Store</th><th>Net revenue</th><th>Goal</th><th class="l" style="width:15%">Progress</th><th>Pace</th><th>vs last month</th><th>vs last year</th><th>Closed out yesterday</th></tr>
    ${st.sort((a, b) => C[b].net / (T[b] || 1) - C[a].net / (T[a] || 1)).map((s) => { const c = C[s], g = T[s], p = g ? c.net / g : null, ok = p != null && p >= el;
      const y = (closed[addDays(ymd(), -1)] || {})[s];
      return `<tr class="go" data-store="${s}"><td>${dot(s)}<b>${NAMES[s]}</b></td><td>${$(c.net)}</td><td>${g ? $(g) : "—"}</td>
        <td class="l"><div class="bar"><i style="width:${Math.min(100, (p || 0) * 100).toFixed(0)}%;background:var(--${ok ? "good" : "bad"})"></i></div><span class="faint" style="font-size:12px">${pct(p)}</span></td>
        <td>${$(c.net / el)}</td><td>${chg(c.net / el, (M[prev] || {})[s]?.net)}</td><td>${chg(c.net / el, (M[ly] || {})[s]?.net)}</td>
        <td>${y ? `<span class="pill ok">Yes${y.sample ? " · sample" : ""}</span>` : (() => { const dw = new Date(addDays(ymd(), -1) + "T12:00:00").getDay(); return dw === 0 || (dw === 3 && s !== "WAY") ? '<span class="faint">closed</span>' : !started[s] ? '<span class="faint">not started</span>' : '<span class="pill warn">No</span>'; })()}</td></tr>`; }).join("")}
    <tr class="total"><td>Company</td><td>${$(net)}</td><td>${$(goal)}</td><td class="l"><span class="faint" style="font-size:12px">${pct(net / goal)}</span></td><td>${$(net / el)}</td><td>${chg(net / el, tot(prev, "net"))}</td><td>${chg(net / el, tot(ly, "net"))}</td><td></td></tr>
  </table></div>`;
  h += `<div class="panel"><h2>Net revenue by month</h2><div class="legend">${STORES.map((s) => `<span>${dot(s)}${NAMES[s]}</span>`).join("")}</div><div id="c2"></div></div>`;
  return h;
}
function companyChart() {
  const d = S.data.company; if (!d || !d.money) return;
  const M = d.money.months, ms = Object.keys(M).sort(), last = ms[ms.length - 1], axis = [];
  for (let m = addMonths(last, -17); m <= last; m = addMonths(m, 1)) axis.push(m);
  while (axis.length > 1 && !STORES.some((s) => (M[axis[axis.length - 1]] || {})[s]?.full)) axis.pop();
  lineChart(document.getElementById("c2"), axis.map((m) => MON[+m.slice(5) - 1]), STORES.map((s) => ({ name: NAMES[s], c: `var(--s-${s})`, v: axis.map((m) => { const o = (M[m] || {})[s]; return o && o.full ? o.net : null; }) })), $k, { full: axis.map(monLabel), h: 270 });
}

/* day drill-down: store → day → item */
PAGES.day = async ([s, dd, tab]) => {
  if (s && isLead() && S.view !== s) { S.view = s; localStorage.setItem("vx_view", s); }
  const d = await getData(), b = (d.days || {})[dd];
  if (tab) S.dayTab = tab;
  let h = pageTop(`${NAMES[s]} · ${dayLabel(dd, true)}`, `<a href="#/home">← back to ${NAMES[s]}</a>`);
  if (!b) return h + '<div class="panel empty">No report for this day.</div>';
  const so = b.sold?.stores?.[s] || {}, di = b.discount?.stores?.[s] || {}, it = b.intake?.stores?.[s] || {};
  h += `<div class="tiles">
    <div class="tile"><div class="k">Sold</div><div class="v">${num(so.items)} items</div><div class="d">${$(so.rev)} sales · ${pct(so.margin)} margin</div></div>
    <div class="tile"><div class="k">Discounts</div><div class="v">${$(di.off)}</div><div class="d">${pct(di.pct, 1)} average off</div></div>
    <div class="tile"><div class="k">Taken in</div><div class="v">${num(it.items)} items</div><div class="d">${pct(it.margin)} margin</div></div></div>`;
  const tabs = [["sold", "Everything sold", (b.sold?.items || []).length], ["intake", "Everything taken in", (b.intake?.items || []).length], ["flagsold", "Sold too cheap", (b.sold?.flag_rows || []).length], ["discount", "Heavy discounts", (b.discount?.flag_rows || []).length]];
  h += `<div class="panel"><div class="seg" style="margin-bottom:12px">${tabs.map(([k, t, n]) => `<button data-act="daytab" data-v="${k}" class="${S.dayTab === k ? "on" : ""}">${t} (${n})</button>`).join("")}</div>`;
  const rows = S.dayTab === "sold" ? b.sold?.items : S.dayTab === "intake" ? b.intake?.items : S.dayTab === "flagsold" ? b.sold?.flag_rows : b.discount?.flag_rows;
  if (rows == null) h += '<div class="empty">Item detail is kept for the last two weeks.</div>';
  else if (!rows.length) h += '<div class="empty">Nothing here.</div>';
  else {
    S._rows = rows;
    const cols = S.dayTab === "sold" ? [["Item", (r) => `<b>${esc(r.desc)}</b><br><span class="muted">${esc(r.cat || "")} · ${esc(r.no || "")}</span>`, 1], ["Cost", (r) => $c(r.cost)], ["Sold for", (r) => $c(r.sale)], ["Margin", (r) => pct(r.margin)], ["Days on shelf", (r) => r.days ?? "—"]]
      : S.dayTab === "intake" ? [["Item", (r) => `<b>${esc(r.cat || "")}</b><br><span class="muted">${esc((r.desc || "").slice(0, 90))}</span>`, 1], ["Type", (r) => esc(r.kind || "")], ["By", (r) => esc(r.who || "")], ["Paid", (r) => $c(r.paid)], ["Worth", (r) => $c(r.value)], ["Margin", (r) => r.margin != null && r.margin < .3 ? `<span class="pill bad">${pct(r.margin)}</span>` : pct(r.margin)]]
      : S.dayTab === "flagsold" ? [["Item", (r) => `<b>${esc(r.desc)}</b><br><span class="muted">${esc(r.cat || "")} · ${esc(r.no || "")}</span>`, 1], ["Cost", (r) => $c(r.cost)], ["Sold for", (r) => $c(r.sale)], ["Margin", (r) => `<span class="pill bad">${pct(r.margin)}${r.crit ? " · under cost" : ""}</span>`]]
      : [["Item", (r) => `<b>${esc(r.desc)}</b><br><span class="muted">${esc(r.cat || "")} · ${esc(r.no || "")}</span>`, 1], ["Ticket", (r) => $c(r.ticket)], ["Sold for", (r) => $c(r.sale)], ["Off", (r) => `<span class="pill bad">${pct(r.pct)}${r.loss ? " · at a loss" : ""}</span>`], ["$ off", (r) => $c(r.off)]];
    h += `<table><tr>${cols.map((c) => `<th class="${c[2] ? "l" : ""}">${c[0]}</th>`).join("")}</tr>${rows.map((r, i) => `<tr class="go" data-item="${i}">${cols.map((c) => `<td class="${c[2] ? "l" : ""}">${c[1](r)}</td>`).join("")}</tr>`).join("")}</table>`;
  }
  return h + "</div>";
};

/* close out */
const JEWEL = ["Rings", "Bracelets", "Necklaces", "Earrings", "Pendants"];
const GUNS = [["hg", "Handguns"], ["lg", "Long guns"]];
const EOD = [["firearm_disp", "Firearm disposition complete", 1], ["dbl_4473", "All 4473s double verified", 1], ["counts", "Jewelry & firearm counts completed"], ["reset", "Reset store merchandise"], ["cashwrap", "Clear and organize cash wraps"], ["floor", "Floor swept"]];
PAGES.closeout = async (args) => {
  if (!ST()) return closeoutBoard();
  const s = ST(), d = await getData(), date = args[0] || ymd();
  const list = await entries("closeout", { from: addDays(ymd(), -30) });
  const mine = list.find((e) => e.date === date);
  let h = pageTop("Close out", `${NAMES[s]} · ${dayLabel(date, true)} ${ib("closeout")}`, `<input type="date" class="in" style="width:auto" value="${date}" data-act="codate">`);
  if (mine) h += closeoutView(mine);
  else h += closeoutForm(d, s, date);
  h += `<div class="panel"><h2>Recent close-outs</h2>${list.length ? `<table><tr><th>Day</th><th>Cash on hand</th><th>Jewelry PM</th><th>Guns PM</th><th>Closed by</th><th></th></tr>${list.map((e) => `<tr class="go" data-go="#/closeout/${e.date}"><td>${dayLabel(e.date)}${sampleTag(e)}</td><td>${$c(e.data.cash)}</td><td>${num(sum(JEWEL.map((j) => +(e.data.jewelry?.[j]?.pm || 0))))}</td><td>${num(+(e.data.guns?.hg?.pm || 0) + +(e.data.guns?.lg?.pm || 0))}</td><td>${esc(e.data.closed_by || "")}</td><td>${coFlags(e)}</td></tr>`).join("")}</table>` : '<div class="empty">No close-outs yet.</div>'}</div>`;
  return h;
};
function coFlags(e) {
  const diffs = JEWEL.filter((j) => (e.data.jewelry?.[j]?.am ?? "") !== "" && +e.data.jewelry[j].am !== +e.data.jewelry[j].pm).length + GUNS.filter(([k]) => (e.data.guns?.[k]?.am ?? "") !== "" && +e.data.guns[k].am !== +e.data.guns[k].pm).length;
  const missing = EOD.filter(([k]) => !e.data.tasks?.[k]?.done).length;
  return (diffs ? `<span class="pill warn">${diffs} count change${diffs > 1 ? "s" : ""}</span> ` : "") + (missing ? `<span class="pill bad">${missing} task${missing > 1 ? "s" : ""} not done</span>` : '<span class="pill ok">All tasks done</span>');
}
function bravoBox(d, s, date) {
  const days = Object.keys(d.days || {}).filter((x) => x <= date).sort(), ld = days[days.length - 1];
  const so = ld ? d.days[ld].sold?.stores?.[s] || {} : {};
  const m = storeMonth(d, s);
  return `<div class="panel" style="background:#faf8f3"><h2>From Bravo ${ib("bravo_numbers")}<span class="r">nothing to type here</span></h2>
    <div class="tiles" style="margin:0">
      <div class="tile"><div class="k">Sales ${ld ? "· " + dayLabel(ld) : ""}</div><div class="v">${so.rev != null ? $c(so.rev) : "—"}</div></div>
      <div class="tile"><div class="k">Gross profit</div><div class="v">${so.profit != null ? $c(so.profit) : "—"}</div></div>
      <div class="tile"><div class="k">${m ? MON[+m.cur.slice(5) - 1] + " revenue" : "Month-to-date revenue"}</div><div class="v">${m ? $c(m.c.net) : "—"}</div><div class="d">${m ? "through " + dayLabel(m.c.through) : ""}</div></div>
      <div class="tile"><div class="k">Loan balance</div><div class="v">${m ? $c(m.c.loan_bal) : "—"}</div></div>
      <div class="tile"><div class="k">Inventory balance</div><div class="v">${m ? $c(m.c.inv_cost) : "—"}</div></div>
    </div></div>`;
}
function empSelect(name, roster, val) {
  return `<select class="in" name="${name}"><option value="">Pick a name…</option>${(roster || []).map((n) => `<option ${n === val ? "selected" : ""}>${esc(n)}</option>`).join("")}</select>`;
}
function signBlock(prefix, label, help, roster) {
  return `<div class="frow"><label class="f"><span>${label} ${ib(help)}</span>${empSelect(prefix + "_emp", roster)}</label>
    <label class="f"><span>PIN ${ib("pin")}</span><input class="in" type="password" inputmode="numeric" pattern="[0-9]*" maxlength="6" name="${prefix}_pin" autocomplete="off"></label></div>`;
}
function closeoutForm(d, s, date) {
  const R = d.roster || [];
  return bravoBox(d, s, date) + `<form class="panel" data-form="closeout" data-date="${date}">
    <h2>Your count</h2>
    <div class="frow"><label class="f"><span>Cash on hand ${ib("cash")}</span><input class="in num" name="cash" inputmode="decimal" placeholder="0.00" required></label>
    <label class="f"><span>eBay items listed today</span><input class="in num" name="ebay_listed" inputmode="numeric" placeholder="0"></label>
    <label class="f"><span>Pulls outstanding (75+ days)</span><input class="in num" name="pulls" inputmode="numeric" placeholder="0"></label></div>
    <div class="grid2" style="margin:6px 0 0">
      <div><div class="k" style="margin-bottom:6px">Jewelry count ${ib("jewelry_count")}</div>
        <table class="count"><tr><th class="l">Case</th><th>Morning</th><th>Close</th></tr>
        ${JEWEL.map((j) => `<tr><td class="l">${j}</td><td><input class="in num" inputmode="numeric" name="j_${j}_am"></td><td><input class="in num" inputmode="numeric" name="j_${j}_pm"></td></tr>`).join("")}
        <tr class="total"><td class="l">Total</td><td data-sum="am">0</td><td data-sum="pm">0</td></tr></table></div>
      <div><div class="k" style="margin-bottom:6px">Gun count ${ib("gun_count")}</div>
        <table class="count"><tr><th class="l">Type</th><th>Morning</th><th>Close</th></tr>
        ${GUNS.map(([k, t]) => `<tr><td class="l">${t}</td><td><input class="in num" inputmode="numeric" name="g_${k}_am"></td><td><input class="in num" inputmode="numeric" name="g_${k}_pm"></td></tr>`).join("")}</table>
        <label class="f" style="margin-top:12px"><span>Note on any count change</span><textarea class="in" name="count_note" rows="2" placeholder="Example: sold 2 rings, 1 handgun redeemed"></textarea></label></div>
    </div>
    <h2 style="margin-top:8px">Closing tasks ${ib("eod_tasks")}</h2>
    ${EOD.map(([k, t]) => `<div class="check"><input type="checkbox" name="t_${k}"><span class="t">${t}</span>${empSelect("w_" + k, R)}</div>`).join("")}
    <h2 style="margin-top:18px">Sign off</h2>
    ${signBlock("second", "Second check on firearm lines", "second_check", R)}
    ${signBlock("closer", "Closed by", "closed_by", R)}
    <div id="coerr"></div>
    <button class="btn primary big">Submit close-out</button>
  </form>`;
}
function closeoutView(e) {
  const D = e.data;
  return `<div class="panel"><h2>Closed out ${sampleTag(e)}<span class="r">by ${esc(D.closed_by || e.created_by)} · ${new Date(e.created_at).toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" })}</span></h2>
    <div class="tiles"><div class="tile"><div class="k">Cash on hand</div><div class="v">${$c(D.cash)}</div></div>
    <div class="tile"><div class="k">eBay listed</div><div class="v">${num(D.ebay_listed)}</div></div><div class="tile"><div class="k">Pulls outstanding</div><div class="v">${num(D.pulls)}</div></div></div>
    <div class="grid2"><div><table><tr><th class="l">Jewelry</th><th>Morning</th><th>Close</th><th>Change</th></tr>
      ${JEWEL.map((j) => { const a = D.jewelry?.[j]?.am, p = D.jewelry?.[j]?.pm, df = (+p || 0) - (+a || 0); return `<tr><td class="l">${j}</td><td>${num(a)}</td><td>${num(p)}</td><td>${df ? `<span class="pill warn">${df > 0 ? "+" : ""}${df}</span>` : "—"}</td></tr>`; }).join("")}</table></div>
      <div><table><tr><th class="l">Guns</th><th>Morning</th><th>Close</th><th>Change</th></tr>
      ${GUNS.map(([k, t]) => { const a = D.guns?.[k]?.am, p = D.guns?.[k]?.pm, df = (+p || 0) - (+a || 0); return `<tr><td class="l">${t}</td><td>${num(a)}</td><td>${num(p)}</td><td>${df ? `<span class="pill warn">${df > 0 ? "+" : ""}${df}</span>` : "—"}</td></tr>`; }).join("")}</table>
      ${D.count_note ? `<p class="muted">Note: ${esc(D.count_note)}</p>` : ""}</div></div>
    ${EOD.map(([k, t]) => `<div class="check"><span class="pill ${D.tasks?.[k]?.done ? "ok" : "bad"}">${D.tasks?.[k]?.done ? "Done" : "Not done"}</span><span class="t">${t}</span><span class="muted">${esc(D.tasks?.[k]?.who || "")}</span></div>`).join("")}
    <p class="muted" style="margin:12px 0 0">Signed: ${(D.signoffs || []).map((x) => esc(x.employee) + " (" + esc(x.role) + ")").join(", ") || "—"}</p></div>`;
}
async function closeoutBoard() {
  const from = addDays(ymd(), -6), list = (await api("/api/entries?kind=closeout&from=" + from)).entries;
  const by = {}; list.forEach((e) => { (by[e.date] = by[e.date] || {})[e.store] = e; });
  const days = []; for (let i = 0; i < 7; i++) days.push(addDays(ymd(), -i));
  const started = {}; (await api("/api/entries?kind=closeout&from=2026-01-01")).entries.forEach((e) => { if (!started[e.store] || e.date < started[e.store]) started[e.store] = e.date; });
  return pageTop("Close-out board", `Last 7 days, every store ${ib("closeout_board")}`) + `<div class="panel"><table><tr><th>Day</th>${STORES.map((s) => `<th>${NAMES[s]}</th>`).join("")}</tr>
    ${days.map((dd) => `<tr><td>${dayLabel(dd)}</td>${STORES.map((s) => { const e = (by[dd] || {})[s]; const dow = new Date(dd + "T12:00:00").getDay();
      const closedDay = dow === 0 || (dow === 3 && s !== "WAY");
      if (!e) return `<td>${closedDay ? '<span class="faint">closed</span>' : !started[s] ? '<span class="faint">not started</span>' : '<span class="pill warn">Missing</span>'}</td>`;
      const fl = coFlags(e); return `<td class="go" data-store="${s}" data-goto="#/closeout/${dd}" style="cursor:pointer">${fl.includes("bad") || fl.includes("warn") ? '<span class="pill warn">Check</span>' : '<span class="pill ok">Clean</span>'}${sampleTag(e)}<br><span class="faint" style="font-size:12px">${$c(e.data.cash)}</span></td>`; }).join("")}</tr>`).join("")}
  </table><p class="muted" style="margin:10px 0 0;font-size:13px">"Check" means a count changed during the day or a closing task wasn't done. Click to open it. "Not started" means the store hasn't begun closing out in Vortex yet.</p></div>`;
}

/* returns */
PAGES.returns = async () => {
  const list = await entries("return", { from: addDays(ymd(), -90) }), s = ST();
  const d = s ? await getData() : null;
  let h = pageTop("Returns", (s ? NAMES[s] : "All stores") + " · last 90 days " + ib("returns"), s ? '<button class="btn primary" data-act="newreturn">+ New return</button>' : "");
  h += `<div id="retform"></div><div class="panel">${list.length ? `<table><tr><th>Day</th>${s ? "" : "<th>Store</th>"}<th class="l">Item</th><th>Refund</th><th>How</th><th class="l">Why</th><th class="l">Goes to</th><th>By</th></tr>
    ${list.map((e, i) => `<tr class="go" data-entry="${i}"><td>${dayLabel(e.date)}${sampleTag(e)}</td>${s ? "" : `<td>${dot(e.store)}${e.store}</td>`}<td class="l"><b>${esc(e.data.description)}</b><br><span class="muted">${esc(e.data.item_no || "")}</span></td><td>${$c(e.data.refund)}</td><td>${esc(e.data.method)}</td><td class="l">${esc(e.data.reason)}</td><td class="l">${esc(e.data.condition)}</td><td>${esc(e.data.employee || e.created_by)}</td></tr>`).join("")}
    <tr class="total"><td>Total</td>${s ? "" : "<td></td>"}<td class="l">${list.length} returns</td><td>${$c(sum(list.map((e) => +e.data.refund || 0)))}</td><td colspan="4"></td></tr></table>` : '<div class="empty">No returns logged.</div>'}</div>`;
  S._entries = list; S._roster = d && d.roster;
  return h;
};
function returnForm(R) {
  return `<form class="panel" data-form="return"><h2>New return</h2>
    <div class="frow"><label class="f"><span>Receipt or ticket #</span><input class="in" name="receipt" required></label>
    <label class="f"><span>Item # (from the tag)</span><input class="in" name="item_no" required></label></div>
    <label class="f"><span>Item description</span><input class="in" name="description" required></label>
    <div class="frow"><label class="f"><span>Sale price</span><input class="in num" name="sale_price" inputmode="decimal" required></label>
    <label class="f"><span>Refund amount</span><input class="in num" name="refund" inputmode="decimal" required></label>
    <label class="f"><span>Refunded as ${ib("refund_method")}</span><select class="in" name="method" required><option></option><option>Cash</option><option>Card</option><option>Store credit</option><option>Exchange</option></select></label></div>
    <div class="frow"><label class="f"><span>Why it came back</span><select class="in" name="reason" required><option></option><option>Did not work</option><option>Changed mind</option><option>Wrong size or fit</option><option>Missing parts</option><option>Damaged</option><option>Other</option></select></label>
    <label class="f"><span>Where it goes now ${ib("condition")}</span><select class="in" name="condition" required><option></option><option>Back to stock</option><option>To vendor</option><option>Damaged — write off</option></select></label>
    <label class="f"><span>Customer name</span><input class="in" name="customer"></label></div>
    <label class="f"><span>Notes</span><textarea class="in" name="note" rows="2"></textarea></label>
    ${signBlock("emp", "Handled by", "pin", R)}
    <div class="formerr"></div>
    <div class="btns"><button class="btn primary big">Save return</button><button type="button" class="btn" data-act="cancelform">Cancel</button></div></form>`;
}

/* tasks */
PAGES.tasks = async () => {
  const list = await entries("task", { from: addDays(ymd(), -120) }), s = ST();
  S._roster = s ? (await getData()).roster : null;
  const isDone = (e) => s ? !!(e.data.done || {})[s] || e.status === "done" : e.status === "done";
  const open = list.filter((e) => !isDone(e)), done = list.filter(isDone);
  S._entries = list;
  let h = pageTop("Tasks & audits", (s ? NAMES[s] : "All stores") + " " + ib("tasks"), isLead() ? '<button class="btn primary" data-act="newtask">+ New task</button>' : "");
  h += '<div id="taskform"></div>';
  const card = (e) => { const i = list.indexOf(e), late = e.data.due && e.data.due < ymd() && !isDone(e);
    const prog = e.store === "ALL" ? STORES.filter((x) => (e.data.done || {})[x]).length : null;
    return `<div class="card"><div class="main"><div class="ttl">${esc(e.data.title)}${sampleTag(e)} ${e.data.type === "gun_audit" ? ib("gun_audit") : ""}</div>
      <div class="meta">${e.store === "ALL" ? "All stores" : NAMES[e.store]}${e.data.due ? ` · due ${dayLabel(e.data.due)}` : ""}${late ? ' · <span class="down">late</span>' : ""}</div>
      ${e.data.details ? `<div style="margin-top:6px">${esc(e.data.details)}</div>` : ""}
      ${!s && prog != null ? `<div style="margin-top:8px" class="btns">${STORES.map((x) => `<span class="pill ${(e.data.done || {})[x] ? "ok" : "warn"}" title="${esc(((e.data.done || {})[x] || {}).note || "")}">${NAMES[x]} ${(e.data.done || {})[x] ? "✓" + (e.data.done[x].result ? ` ${e.data.done[x].result.checked} checked · ${e.data.done[x].result.errors} errors · ${e.data.done[x].result.corrected} fixed` : "") : "…"}</span>`).join("")}</div>` : ""}
      ${s && (e.data.done || {})[s] ? `<div class="muted" style="margin-top:6px">Done by ${esc(e.data.done[s].by)}${e.data.done[s].result ? ` — ${e.data.done[s].result.checked} forms checked, ${e.data.done[s].result.errors} errors, ${e.data.done[s].result.corrected} corrected` : ""}${e.data.done[s].note ? ": " + esc(e.data.done[s].note) : ""}</div>` : ""}</div>
      <div class="btns">${s && !isDone(e) ? `<button class="btn gold sm" data-act="taskdone" data-i="${i}">Mark done</button>` : ""}${isLead() ? `<button class="btn sm" data-act="delentry" data-id="${e.id}">Remove</button>` : ""}</div></div>`; };
  h += `<div class="panel"><h2>Open <span class="pill ${open.length ? "bad" : "ok"}">${open.length}</span></h2>${open.length ? open.map(card).join("") : '<div class="empty">Nothing open. ✓</div>'}</div>`;
  h += `<div class="panel"><h2>Done</h2>${done.length ? done.slice(0, 20).map(card).join("") : '<div class="empty">Nothing yet.</div>'}</div>`;
  return h;
};
function taskForm() {
  return `<form class="panel" data-form="task"><h2>New task</h2>
    <div class="frow"><label class="f"><span>What kind</span><select class="in" name="type"><option value="custom">Something else</option><option value="gun_audit">Monthly gun audit</option><option value="price">Price items</option><option value="markdown">Markdown check</option></select></label>
    <label class="f"><span>Which store</span><select class="in" name="store"><option value="ALL">All stores</option>${STORES.map((s) => `<option value="${s}" ${S.view === s ? "selected" : ""}>${NAMES[s]}</option>`).join("")}</select></label>
    <label class="f"><span>Due</span><input class="in" type="date" name="due" value="${addDays(ymd(), 3)}"></label></div>
    <label class="f"><span>Title</span><input class="in" name="title" required placeholder="Example: Holiday window display"></label>
    <label class="f"><span>Details</span><textarea class="in" name="details" rows="3"></textarea></label>
    <div class="formerr"></div><div class="btns"><button class="btn primary">Assign task</button><button type="button" class="btn" data-act="cancelform">Cancel</button></div></form>`;
}

/* eBay desk */
PAGES.ebay = async () => {
  const list = await entries("ebay", { from: addDays(ymd(), -60) }), s = ST();
  S._entries = list; S._photos = [];
  const d = s ? await getData() : null; S._roster = d && d.roster;
  const open = list.filter((e) => e.status !== "done");
  const groups = [["To list", "Sent in by the store, waiting to go live"], ["To ship", "Sold — pack and ship"], ["Offer", "Offers waiting for an answer"], ["Message", "Buyer questions"]];
  let h = pageTop("eBay desk", (s ? NAMES[s] : "All stores") + " " + ib("ebay"), s ? '<button class="btn primary" data-act="newebay">+ List an item</button>' : "");
  h += '<div class="msg info">List an item works now: the item, price and photos are saved and wait in "To list". Orders to ship, offers and buyer messages show sample items until the store eBay accounts are connected.</div><div id="ebayform"></div>';
  h += '<div class="grid2">' + groups.map(([g, sub]) => { const L = open.filter((e) => e.data.type === g);
    return `<div class="panel"><h2>${g} <span class="pill ${L.length ? "warn" : "ok"}">${L.length}</span><span class="r">${sub}</span></h2>${L.length ? L.map((e) => { const D = e.data, i = list.indexOf(e);
      return `<div class="card"><div class="main"><div class="ttl">${esc(D.item)}${sampleTag(e)}</div><div class="meta">${s ? "" : NAMES[e.store] + " · "}${g === "To list" ? `${esc(D.item_no || "")}${D.price ? " · " + $c(D.price) : ""}${D.condition ? " · " + esc(D.condition) : ""}${D.employee ? " · sent by " + esc(D.employee) : ""}` : esc(D.note || "")}</div>
        ${g === "To list" && D.note ? `<div style="margin-top:4px">${esc(D.note)}</div>` : ""}
        ${(D.photos || []).length ? `<div class="thumbs">${D.photos.map((id) => `<img src="/api/files/${id}" data-photo="${id}" alt="">`).join("")}</div>` : ""}</div>
        ${g === "To list" ? (isLead() ? `<div class="btns"><button class="btn gold sm" data-act="ebaydone" data-id="${e.id}">Listed</button><button class="btn sm" data-act="delentry" data-id="${e.id}">Remove</button></div>` : '<span class="pill blue">Waiting</span>') : `<button class="btn gold sm" data-act="ebaydone" data-id="${e.id}">Done</button>`}</div>`; }).join("") : '<div class="empty">All clear.</div>'}</div>`; }).join("") + "</div>";
  const done = list.filter((e) => e.status === "done" && e.data.type === "To list").slice(0, 15);
  if (done.length) h += `<div class="panel"><h2>Listed</h2><table><tr><th>Sent</th>${s ? "" : "<th>Store</th>"}<th class="l">Item</th><th>Price</th></tr>${done.map((e) => `<tr><td>${dayLabel(e.date)}${sampleTag(e)}</td>${s ? "" : `<td>${dot(e.store)}${e.store}</td>`}<td class="l"><b>${esc(e.data.item)}</b><br><span class="muted">${esc(e.data.item_no || "")}</span></td><td>${$c(e.data.price)}</td></tr>`).join("")}</table></div>`;
  return h;
};
function ebayForm(R) {
  return `<form class="panel" data-form="ebay"><h2>List an item on eBay ${ib("ebay_list")}</h2>
    <div class="frow"><label class="f"><span>Bravo item # (from the tag)</span><input class="in" name="item_no" required></label>
    <label class="f"><span>Price</span><input class="in num" name="price" inputmode="decimal" required></label>
    <label class="f"><span>Condition</span><select class="in" name="condition" required><option></option><option>New</option><option>Used — like new</option><option>Used — good</option><option>Used — fair</option><option>For parts</option></select></label></div>
    <label class="f"><span>What it is (brand, model, size)</span><input class="in" name="title" required placeholder="Example: Milwaukee M18 impact driver 2853-20"></label>
    <label class="f"><span>What comes with it, and any flaws</span><textarea class="in" name="note" rows="2" placeholder="Example: tool only, no battery. Light scratches."></textarea></label>
    <label class="f"><span>Photos (up to 8) ${ib("ebay_photos")}</span><input type="file" accept="image/*" multiple data-act="photos"></label>
    <div class="thumbs" id="thumbs"></div>
    ${signBlock("emp", "Sent by", "pin", R)}
    <div class="formerr"></div>
    <div class="btns"><button class="btn primary big">Send to be listed</button><button type="button" class="btn" data-act="cancelform">Cancel</button></div></form>`;
}
function shrink(file) {
  return new Promise((res, rej) => { const img = new Image(), u = URL.createObjectURL(file);
    img.onload = () => { const k = Math.min(1, 1400 / Math.max(img.width, img.height)), c = document.createElement("canvas");
      c.width = Math.round(img.width * k); c.height = Math.round(img.height * k); c.getContext("2d").drawImage(img, 0, 0, c.width, c.height);
      URL.revokeObjectURL(u); res(c.toDataURL("image/jpeg", 0.78)); };
    img.onerror = () => rej(new Error("That file is not a photo.")); img.src = u; });
}

/* markdowns */
PAGES.markdowns = async () => {
  const s = ST(), d = await getData(), md = d.store?.todo?.markdown || {};
  const sheets = await entries("markdown", { from: addDays(ymd(), -60) });
  if (!s) {
    let h = pageTop("Markdowns", `Items over a year old with no sale price${md.as_of ? " · list from " + dayLabel(md.as_of) : ""} ${ib("markdowns")}`);
    h += `<div class="panel"><table><tr><th>Store</th><th>On the list</th><th>Ticket value</th><th>Checked off</th><th class="l" style="width:22%">Progress</th></tr>${STORES.map((x) => { const it = (md.stores?.[x] || {}).items || [], sh = sheets.find((e) => e.store === x && e.date === ((md.stores?.[x] || {}).as_of || md.as_of)), dn = it.filter((r) => sh && sh.data.done && sh.data.done[r.no]).length;
      return `<tr class="go" data-store="${x}" data-goto="#/markdowns"><td>${dot(x)}<b>${NAMES[x]}</b></td><td>${it.length}</td><td>${$(sum(it.map((r) => r.price)))}</td><td>${dn}</td><td class="l"><div class="bar"><i style="width:${it.length ? (dn / it.length * 100).toFixed(0) : 0}%;background:var(--good)"></i></div></td></tr>`; }).join("")}</table>
      <p class="muted" style="margin:10px 0 0;font-size:13px">A check-off is the store saying the tag was changed. The next Bravo pull confirms it: an item with a sale price drops off the list.</p></div>`;
    return h;
  }
  const mine = (md.stores || {})[s] || {}, asOf = mine.as_of || md.as_of;
  const items = mine.items || [], sh = sheets.find((e) => e.date === asOf), done = (sh && sh.data.done) || {};
  S._roster = d.roster; S._md = { as_of: asOf, items };
  const left = items.filter((r) => !done[r.no]);
  let h = pageTop("Markdowns", `${NAMES[s]}${asOf ? " · list from " + dayLabel(asOf) : ""} ${ib("markdowns")}`);
  if (!items.length) return h + '<div class="panel empty">Nothing to mark down. ✓</div>';
  h += `<div class="tiles"><div class="tile"><div class="k">Still to mark down</div><div class="v">${left.length}</div><div class="d">${$(sum(left.map((r) => r.price)))} at ticket price</div></div><div class="tile"><div class="k">Checked off</div><div class="v">${items.length - left.length}</div><div class="d">of ${items.length}</div></div></div>`;
  const row = (r) => `<tr><td class="l" style="width:36px">${done[r.no] ? "✓" : `<input type="checkbox" name="mk" value="${esc(r.no)}" style="width:20px;height:20px">`}</td><td class="l"><b>${esc(r.desc)}</b><br><span class="muted">${esc(r.cat || "")} · ${esc(r.no)}</span></td><td>${$c(r.price)}</td><td>${r.date ? Math.floor((Date.now() - new Date(r.date + "T12:00:00")) / 864e5) + " days" : "—"}</td><td>${done[r.no] ? `<span class="pill ok">${esc(done[r.no].by)}${done[r.no].price ? " · now " + $c(done[r.no].price) : ""}</span>` : `<input class="in num" style="width:100px" inputmode="decimal" placeholder="new price" data-np="${esc(r.no)}">`}</td></tr>`;
  h += `<form class="panel" data-form="markdown"><h2>Check off what you marked down<span class="r">tick the item, type the new price, sign at the bottom</span></h2>
    <table><tr><th class="l"></th><th class="l">Item</th><th>Ticket</th><th>In stock</th><th>Marked down</th></tr>${left.concat(items.filter((r) => done[r.no])).map(row).join("")}</table>
    ${left.length ? `<div style="margin-top:14px">${signBlock("emp", "Marked down by", "pin", d.roster)}</div><div class="formerr"></div><button class="btn primary big">Save check-offs</button>` : '<div class="msg info" style="margin-top:12px">Every item on this list is checked off. ✓</div>'}</form>`;
  return h;
};

/* goals */
PAGES.goals = async () => {
  const s = ST(), wk = weekStart();
  const list = await entries("goal", { from: addDays(wk, -56) });
  S._entries = list;
  let h = pageTop("Goals", (s ? NAMES[s] : "All stores") + " · week of " + dayLabel(wk) + " " + ib("goals"));
  if (!s) {
    h += `<div class="panel"><table><tr><th>Store</th><th class="l">This week's goals</th><th>Progress</th></tr>${STORES.map((x) => { const e = list.find((g) => g.store === x && g.data.week >= addDays(wk, -6));
      return `<tr class="go" data-store="${x}" data-goto="#/goals"><td>${dot(x)}${NAMES[x]}</td><td class="l">${e ? e.data.goals.map((g) => `${esc(g.text)}${g.target ? ` <span class="muted">(${num(g.actual)} of ${num(g.target)})</span>` : ""}`).join("<br>") + sampleTag(e) : '<span class="pill warn">No goals set</span>'}</td><td>${e ? goalPct(e) : "—"}</td></tr>`; }).join("")}</table></div>`;
    return h;
  }
  const cur = list.find((g) => g.data.week >= addDays(wk, -6));
  h += `<form class="panel" data-form="goal" data-id="${cur ? cur.id : ""}"><h2>${cur ? "This week" : "Set this week's goals"}${cur ? sampleTag(cur) : ""}</h2>
    <table><tr><th class="l">Goal</th><th>Target</th><th>So far</th></tr>
    ${[0, 1, 2].map((i) => { const g = (cur && cur.data.goals[i]) || {}; return `<tr><td class="l"><input class="in" name="text${i}" value="${esc(g.text || "")}" placeholder="${["Example: Write 25 new loans", "Example: Price everything within 24 hours", "Example: Get 4 new Google reviews"][i]}"></td><td><input class="in num" style="width:90px" name="target${i}" inputmode="numeric" value="${g.target || ""}"></td><td><input class="in num" style="width:90px" name="actual${i}" inputmode="numeric" value="${g.actual ?? ""}"></td></tr>`; }).join("")}</table>
    <div class="formerr"></div><button class="btn primary" style="margin-top:12px">Save goals</button></form>`;
  const past = list.filter((g) => g !== cur);
  h += `<div class="panel"><h2>Past weeks</h2>${past.length ? `<table><tr><th>Week of</th><th class="l">Goals</th><th>Hit</th></tr>${past.map((e) => `<tr><td>${dayLabel(e.data.week)}</td><td class="l">${e.data.goals.map((g) => esc(g.text)).join("<br>")}</td><td>${goalPct(e)}</td></tr>`).join("")}</table>` : '<div class="empty">Nothing yet.</div>'}</div>`;
  return h;
};
function goalPct(e) { const G = (e.data.goals || []).filter((g) => +g.target > 0); if (!G.length) return "—"; const p = sum(G.map((g) => Math.min(1, (+g.actual || 0) / +g.target))) / G.length; return `<span class="pill ${p >= 1 ? "ok" : p >= .5 ? "warn" : "bad"}">${pct(p)}</span>`; }

/* supplies */
const CATALOG = ["Receipt paper (case of 50)", "Price tags with string (1,000)", "Jewelry tags (1,000)", "Ring boxes (24)", "Necklace boxes (24)", "Shopping bags — small (250)", "Shopping bags — large (250)", "Jewelry cleaner", "Printer toner", "Copy paper (case)", "Gun locks (10)", "Packing tape (6 rolls)", "Shipping boxes — assorted", "Bubble wrap roll", "Batteries — AA/AAA", "Cleaning supplies"];
PAGES.supplies = async () => {
  const s = ST(), list = await entries("supply", { from: addDays(ymd(), -90) });
  S._entries = list; S._qty = S._qty || {};
  const flow = ["requested", "approved", "ordered", "delivered"];
  let h = pageTop("Supplies", (s ? NAMES[s] : "All stores") + " " + ib("supplies"));
  if (s) h += `<form class="panel" data-form="supply"><h2>Order supplies<span class="r">starter list — tell us what to add</span></h2><div class="cat">${CATALOG.map((c, i) => `<div class="it"><span class="nm">${esc(c)}</span><div class="qty"><button type="button" data-act="qty" data-i="${i}" data-d="-1">−</button><input class="in" name="q${i}" value="${S._qty[i] || 0}" inputmode="numeric"><button type="button" data-act="qty" data-i="${i}" data-d="1">+</button></div></div>`).join("")}</div>
    <label class="f" style="margin-top:14px"><span>Anything else or a note</span><input class="in" name="note" placeholder="Example: 2 boxes of 9mm display cases"></label>
    <div class="formerr"></div><button class="btn primary big">Send request</button></form>`;
  h += `<div class="panel"><h2>Requests</h2>${list.length ? list.map((e) => `<div class="card"><div class="main"><div class="ttl">${s ? "" : NAMES[e.store] + " · "}${dayLabel(e.date)}${sampleTag(e)}</div>
    <div class="meta">${(e.data.lines || []).map((l) => `${l.qty} × ${esc(l.item)}`).join(" · ")}${e.data.note ? " · " + esc(e.data.note) : ""}</div>
    <div class="btns" style="margin-top:8px">${flow.map((f) => `<span class="pill ${f === e.status ? "blue" : flow.indexOf(f) < flow.indexOf(e.status) ? "ok" : ""}">${f[0].toUpperCase() + f.slice(1)}</span>`).join("→")}${e.status === "rejected" ? '<span class="pill bad">Not approved</span>' : ""}</div></div>
    ${isLead() && e.status !== "delivered" && e.status !== "rejected" ? `<div class="btns">${e.status === "requested" ? `<button class="btn gold sm" data-act="supply" data-id="${e.id}" data-st="approved">Approve</button><button class="btn sm" data-act="supply" data-id="${e.id}" data-st="rejected">Decline</button>` : e.status === "approved" ? `<button class="btn gold sm" data-act="supply" data-id="${e.id}" data-st="ordered">Mark ordered</button>` : ""}</div>` : ""}
    ${s && e.status === "ordered" ? `<button class="btn gold sm" data-act="supply" data-id="${e.id}" data-st="delivered">It arrived</button>` : ""}</div>`).join("") : '<div class="empty">No requests yet.</div>'}</div>`;
  return h;
};

/* scoreboard */
PAGES.scoreboard = async () => {
  const d = await getData(), sb = d.scoreboard || { rows: {} }, s = ST();
  const metrics = [["growth", "vs same month last year", "growth", 1, (v) => (v >= 0 ? "+" : "") + pct(v, 1)], ["sold_margin", "Sold margin", "sold_margin", 1, (v) => pct(v, 1)], ["discount", "Avg discount", "disc_rate", -1, (v) => pct(v, 1)], ["intake_margin", "Intake margin", "intake_margin", 1, (v) => pct(v, 1)]];
  let h = pageTop("Scoreboard", `${sb.month ? monLabel(sb.month) : ""} ${ib("scoreboard")}`);
  h += '<div class="grid2">' + metrics.map(([k, t, hk, dir, f]) => {
    const rk = STORES.filter((x) => sb.rows[x] && sb.rows[x][k] != null).sort((a, b) => dir * (sb.rows[b][k] - sb.rows[a][k]));
    return `<div class="panel"><h2>${t} ${ib(hk)}</h2>${rk.length ? `<table>${rk.map((x, i) => `<tr class="${x === s ? "me" : ""}"><td>${["🥇", "🥈", "🥉"][i] || (i + 1) + "."} ${dot(x)}${NAMES[x]}${x === s ? " <b>(you)</b>" : ""}</td><td><b>${f(sb.rows[x][k])}</b></td></tr>`).join("")}</table>` : '<div class="empty">Not enough data yet.</div>'}</div>`; }).join("") + "</div>";
  if (sb.days && sb.days.length) h += `<p class="muted" style="font-size:13px">Margins and discounts cover ${dayLabel(sb.days[0])} to ${dayLabel(sb.days[sb.days.length - 1])}.</p>`;
  return h;
};

/* reports library (leadership) */
PAGES.reports = async () => {
  if (!isLead()) return pageTop("Reports") + '<div class="panel empty">Leadership only.</div>';
  if (!S.lib) S.lib = await api("/api/library");
  const L = S.lib, q = S.q.trim().toLowerCase(), groups = [];
  const areas = [["daily", "Daily"], ["weekly", "Scoreboard"], ["marketing", "Marketing"], ["leadership", "Leadership"], ["more", "More"]];
  areas.forEach(([ak, at]) => { const items = [];
    Object.keys(L).sort().forEach((ch) => { if (L[ch].area !== ak) return; const by = {};
      L[ch].posts.forEach((p) => { if (q && (p.title + " " + p.text).toLowerCase().indexOf(q) < 0) return; (by[p.series] = by[p.series] || []).push(p); });
      Object.keys(by).forEach((k) => items.push({ id: ch + "|" + k, name: k, posts: by[k] })); });
    items.sort((x, y) => y.posts[0].ts - x.posts[0].ts); if (items.length) groups.push([at, items]); });
  let h = pageTop("Reports", "Every report, newest first, with its history") + `<div class="btns" style="margin-bottom:14px"><input class="in" style="max-width:340px" type="search" placeholder="Search reports…" value="${esc(S.q)}" data-act="q"></div>`;
  const flat = [].concat(...groups.map((g) => g[1]));
  if (!flat.length) return h + '<div class="panel empty">Nothing found.</div>';
  const cur = flat.find((i) => i.id === S.libSel.id) || flat[0];
  let pi = cur.posts.findIndex((p) => p.ts === S.libSel.ts); if (pi < 0) pi = 0;
  S.libSel = { id: cur.id, ts: cur.posts[pi].ts, cur };
  h += `<div class="lib"><div class="list">${groups.map(([t, items]) => `<h4>${t}</h4>` + items.map((i) => `<button data-act="lib" data-v="${esc(i.id)}" class="${i === cur ? "on" : ""}"><span class="t">${esc(i.name)}</span><span class="m">${dayLabel(ymd(new Date(i.posts[0].ts * 1000)))} · ${i.posts.length} report${i.posts.length > 1 ? "s" : ""}</span></button>`).join("")).join("")}</div>
    <div class="post"><div class="btns" style="margin-bottom:12px"><button class="btn sm" data-act="libp" data-v="${pi + 1}" ${pi < cur.posts.length - 1 ? "" : "disabled"}>‹ Earlier</button><select class="in" style="width:auto" data-act="libsel">${cur.posts.map((p, k) => `<option value="${k}" ${k === pi ? "selected" : ""}>${dayLabel(ymd(new Date(p.ts * 1000)))}</option>`).join("")}</select><button class="btn sm" data-act="libp" data-v="${pi - 1}" ${pi > 0 ? "" : "disabled"}>Later ›</button></div>
    <div class="body">${mrk(cur.posts[pi].text)}</div></div></div>`;
  return h;
};
const EMO = { first_place_medal: "🥇", second_place_medal: "🥈", third_place_medal: "🥉", white_check_mark: "✅", rotating_light: "🚨", warning: "⚠️", no_entry: "⛔", label: "🏷️", shopping_trolley: "🛒", clipboard: "📋", moneybag: "💰", dollar: "💵", coin: "🪙", chart_with_downwards_trend: "📉", chart_with_upwards_trend: "📈", bar_chart: "📊", date: "📅", paperclip: "📎", heavy_check_mark: "✔", x: "❌", star: "⭐", fire: "🔥", tada: "🎉", red_circle: "🔴", large_green_circle: "🟢", large_yellow_circle: "🟡", point_down: "👇", gun: "🔫", package: "📦", wrench: "🔧" };
function mrk(text) {
  const out = []; let inList = false;
  const inl = (s) => esc(s).replace(/&lt;(https?:[^|&]+)\|([^&]+?)&gt;/g, '<a href="$1" target="_blank" rel="noopener">$2</a>').replace(/&lt;(https?:[^&]+?)&gt;/g, '<a href="$1" target="_blank" rel="noopener">$1</a>')
    .replace(/&lt;[@#!][^&]*?\|([^&]+?)&gt;/g, "$1").replace(/&lt;[@#!][^&]*?&gt;/g, "").replace(/&amp;(amp|lt|gt);/g, "&$1;")
    .replace(/`([^`]+)`/g, "<code>$1</code>").replace(/(^|[\s(>])\*([^*\n]+)\*(?=$|[\s.,;:!?)<])/g, "$1<b>$2</b>").replace(/(^|[\s(>])_([^_\n]+)_(?=$|[\s.,;:!?)<])/g, "$1<i>$2</i>")
    .replace(/:([a-z0-9_+\-]+):/g, (m, k) => EMO[k] !== undefined ? EMO[k] : "");
  String(text).split("\n").forEach((l) => {
    const b = l.match(/^\s*(?:[•◦▪·]|- |\* )\s*(.*)$/);
    if (b) { if (!inList) { out.push("<ul>"); inList = true; } out.push("<li>" + inl(b[1]) + "</li>"); return; }
    if (inList) { out.push("</ul>"); inList = false; }
    if (/^[\s━─—=_-]{6,}$/.test(l) && l.trim()) { out.push("<hr>"); return; }
    if (/^\s*(&gt;|>)/.test(l)) { out.push("<blockquote>" + inl(l.replace(/^\s*(&gt;|>)\s?/, "")) + "</blockquote>"); return; }
    out.push("<p>" + inl(l) + "</p>");
  });
  if (inList) out.push("</ul>");
  return out.join("");
}

/* team & logins (leadership) */
PAGES.team = async () => {
  if (!isLead()) return pageTop("Team") + '<div class="panel empty">Leadership only.</div>';
  const users = (await api("/api/users")).users;
  let h = pageTop("Team & logins", ib("team"));
  h += `<div class="panel"><h2>Logins</h2><table><tr><th class="l">Name</th><th class="l">Username</th><th class="l">Access</th><th class="l">Status</th><th>Last sign-in</th><th></th></tr>
    ${users.map((u) => `<tr><td class="l"><b>${esc(u.name)}</b></td><td class="l">${esc(u.username)}</td><td class="l">${u.role === "lead" ? "Leadership — all stores" : NAMES[u.store] + " store"}</td>
      <td class="l">${u.active ? '<span class="pill ok">Active</span>' : `<span class="pill warn">Waiting for setup</span> <button class="btn sm" data-act="copy" data-v="${location.origin}/#/setup/${u.setup_token}">Copy setup link</button>`}</td>
      <td>${u.last_login ? new Date(u.last_login).toLocaleDateString("en-US", { month: "short", day: "numeric" }) : "—"}</td>
      <td>${u.id === S.me.id ? "" : `<button class="btn sm" data-act="deluser" data-id="${u.id}">Remove</button>`}</td></tr>`).join("")}</table></div>`;
  h += `<form class="panel" data-form="invite"><h2>Add a login</h2><p class="muted" style="margin-top:-4px">They get a one-time link to choose their own password. A store login is shared by the store's computer; each employee still signs with their own PIN.</p>
    <div class="frow"><label class="f"><span>Name</span><input class="in" name="name" required placeholder="Example: Culpeper store"></label>
    <label class="f"><span>Username</span><input class="in" name="username" required placeholder="Example: culpeper"></label>
    <label class="f"><span>Access</span><select class="in" name="role"><option value="store">One store</option><option value="lead">Leadership — all stores</option></select></label>
    <label class="f"><span>Store</span><select class="in" name="store">${STORES.map((s) => `<option value="${s}">${NAMES[s]}</option>`).join("")}</select></label></div>
    <div class="formerr"></div><button class="btn primary">Create setup link</button></form>`;
  const pins = {}; for (const s of STORES) pins[s] = (await api("/api/pins?store=" + s)).has;
  h += `<div class="panel"><h2>Employee PINs ${ib("pin")}</h2><table><tr><th class="l">Store</th><th class="l">PIN set</th></tr>${STORES.map((s) => `<tr><td class="l">${NAMES[s]}</td><td class="l">${pins[s].length ? pins[s].map((n) => `<span class="pill ok">${esc(n)} <a href="#" data-act="resetpin" data-s="${s}" data-n="${esc(n)}" title="Reset">×</a></span>`).join(" ") : '<span class="faint">none yet</span>'}</td></tr>`).join("")}</table></div>`;
  h += `<div class="panel"><h2>Sample entries ${ib("sample")}</h2><p class="muted" style="margin-top:-4px">Fills each screen with made-up returns, tasks, goals, supply requests and eBay items so you can see how they look. Real entries are never touched.</p><div class="btns"><button class="btn" data-act="sample">Load sample entries</button><button class="btn" data-act="clearsample">Remove sample entries</button></div></div>`;
  return h;
};

/* help */
PAGES.help = async () => {
  return pageTop("How do I…", "Short steps for everything in Vortex. Tap any ⓘ in the app for a quick explanation.") +
    `<div class="grid2">${window.GUIDES.map((g) => `<div class="panel"><h2>${esc(g.title)}</h2><div class="steps">${g.steps.map((t) => `<div class="step"><div>${esc(t)}</div></div>`).join("")}</div></div>`).join("")}</div>`;
};

/* ───────── interactions */
let popFor = null;
function closePop() { const p = document.getElementById("pop"); if (p) p.remove(); if (popFor) popFor.classList.remove("on"); popFor = null; }
function showPop(btn) {
  if (popFor === btn) return closePop();
  closePop(); popFor = btn; btn.classList.add("on");
  const p = document.createElement("div"); p.id = "pop";
  p.innerHTML = `<span class="x">✕</span>${esc(window.HELP[btn.dataset.help])}`;
  document.body.appendChild(p);
  const r = btn.getBoundingClientRect();
  p.style.left = Math.max(8, Math.min(innerWidth - p.offsetWidth - 8, r.left - 10)) + "px";
  p.style.top = (r.bottom + 8 + p.offsetHeight > innerHeight ? r.top - p.offsetHeight - 8 : r.bottom + 8) + "px";
}
function modal(title, html) {
  closeModal();
  const m = document.createElement("div"); m.id = "modal";
  m.innerHTML = `<div class="box"><h3>${title}<span class="x" data-act="closemodal">✕</span></h3>${html}</div>`;
  document.body.appendChild(m);
}
function closeModal() { const m = document.getElementById("modal"); if (m) m.remove(); }
function kv(obj) { return `<dl class="kv">${Object.entries(obj).filter(([, v]) => v != null && v !== "").map(([k, v]) => `<dt>${esc(k)}</dt><dd>${v}</dd>`).join("")}</dl>`; }
function formErr(form, msg) { const el = form.querySelector(".formerr") || form.querySelector("#coerr"); if (el) el.innerHTML = msg ? `<div class="msg err">${esc(msg)}</div>` : ""; }
async function ensurePin(store, emp, pin) {
  if (!emp) throw new Error("Pick a name for each sign-off.");
  if (!/^\d{4,6}$/.test(pin || "")) throw new Error("Type a 4 to 6 number PIN for " + emp + ".");
  const r = await api("/api/pin", { method: "POST", body: { store, employee: emp, pin } });
  return r.created;
}
const refresh = () => render();
function drawThumbs() { const el = document.getElementById("thumbs"); if (el) el.innerHTML = S._photos.map((u, i) => `<span class="th"><img src="${u}" alt=""><button type="button" data-act="rmphoto" data-i="${i}">✕</button></span>`).join(""); }

document.addEventListener("click", async (ev) => {
  const helpBtn = ev.target.closest(".ib"); if (helpBtn) { ev.preventDefault(); ev.stopPropagation(); return showPop(helpBtn); }
  if (ev.target.closest("#pop .x") || (!ev.target.closest("#pop") && popFor)) closePop();
  if (ev.target.id === "modal") return closeModal();
  const t = ev.target.closest("[data-act],[data-go],[data-store],[data-item],[data-entry],[data-photo]");
  if (!t) return;
  const a = t.dataset.act;
  if (a === "closemodal") return closeModal();
  if (a === "menu") return document.getElementById("side").classList.toggle("open");
  if (a === "logout") { await api("/api/logout", { method: "POST" }); S.me = null; S.data = {}; S.lib = null; location.hash = "#/home"; return render(); }
  if (a === "daytab") { S.dayTab = t.dataset.v; return refresh(); }
  if (a === "lib") { S.libSel = { id: t.dataset.v }; return refresh(); }
  if (a === "libp") { S.libSel.ts = S.libSel.cur.posts[+t.dataset.v].ts; return refresh(); }
  if (a === "newreturn") { document.getElementById("retform").innerHTML = returnForm(S._roster); return; }
  if (a === "newebay") { S._photos = []; document.getElementById("ebayform").innerHTML = ebayForm(S._roster); return; }
  if (t.dataset.photo) return modal("Photo", `<img src="/api/files/${t.dataset.photo}" style="max-width:100%;border-radius:8px">`);
  if (a === "rmphoto") { S._photos.splice(+t.dataset.i, 1); return drawThumbs(); }
  if (a === "newtask") { document.getElementById("taskform").innerHTML = taskForm(); return; }
  if (a === "cancelform") { t.closest("form").remove(); return; }
  if (a === "qty") { const i = +t.dataset.i, inp = t.parentNode.querySelector("input"); inp.value = Math.max(0, (+inp.value || 0) + +t.dataset.d); S._qty[i] = +inp.value; return; }
  if (a === "copy") { try { await navigator.clipboard.writeText(t.dataset.v); t.textContent = "Copied ✓"; } catch { prompt("Copy this link:", t.dataset.v); } return; }
  if (a === "taskdone") {
    const e = S._entries[+t.dataset.i];
    const ga = e.data.type === "gun_audit";
    modal("Mark done: " + esc(e.data.title), `<form data-form="taskdone" data-id="${e.id}" data-ga="${ga ? 1 : ""}">${ga ? `<div class="frow"><label class="f"><span>4473 forms checked</span><input class="in num" name="checked" inputmode="numeric" required></label><label class="f"><span>Forms with errors</span><input class="in num" name="errors" inputmode="numeric" required></label><label class="f"><span>Errors corrected</span><input class="in num" name="corrected" inputmode="numeric" required></label></div>` : ""}<label class="f"><span>Note${ga ? " on anything not yet corrected" : " (optional)"}</span><textarea class="in" name="note" rows="3"></textarea></label><label class="f"><span>Done by</span>${empSelect("by", S._roster)}</label><div class="formerr"></div><button class="btn primary">Save</button></form>`);
    return;
  }
  if (a === "ebaydone") { await api("/api/entries/" + t.dataset.id, { method: "PATCH", body: { status: "done" } }); return refresh(); }
  if (a === "supply") { await api("/api/entries/" + t.dataset.id, { method: "PATCH", body: { status: t.dataset.st } }); return refresh(); }
  if (a === "delentry") { if (confirm("Remove this task?")) { await api("/api/entries/" + t.dataset.id, { method: "DELETE" }); refresh(); } return; }
  if (a === "deluser") { if (confirm("Remove this login? They will be signed out.")) { await api("/api/users/" + t.dataset.id, { method: "DELETE" }); refresh(); } return; }
  if (a === "resetpin") { ev.preventDefault(); if (confirm(`Reset ${t.dataset.n}'s PIN? They set a new one the next time they sign.`)) { await api(`/api/pins?store=${t.dataset.s}&employee=${encodeURIComponent(t.dataset.n)}`, { method: "DELETE" }); refresh(); } return; }
  if (a === "sample" || a === "clearsample") { t.disabled = true; await api("/api/sample", { method: "POST", body: a === "clearsample" ? { clear: true } : {} }); t.textContent = "Done ✓"; return; }
  if (t.dataset.item != null && S._rows) {
    const r = S._rows[+t.dataset.item];
    return modal(esc(r.desc || r.cat || "Item"), kv({ "Item #": esc(r.no), Category: esc(r.cat), Description: esc(r.desc), Type: esc(r.kind), "Taken in by": esc(r.who), Cost: r.cost != null ? $c(r.cost) : null, Paid: r.paid != null ? $c(r.paid) : null, "Estimated value": r.value != null ? $c(r.value) : null, Ticket: r.ticket != null ? $c(r.ticket) : null, "Sold for": r.sale != null ? $c(r.sale) : null, Margin: r.margin != null ? pct(r.margin, 1) : null, "Discount": r.pct != null ? pct(r.pct, 1) : null, "Days on shelf": r.days }));
  }
  if (t.dataset.entry != null && S._entries) {
    const e = S._entries[+t.dataset.entry], D = e.data;
    return modal("Return · " + esc(D.description), kv({ Store: NAMES[e.store], Day: dayLabel(e.date), "Receipt #": esc(D.receipt), "Item #": esc(D.item_no), "Purchased": D.purchase_date ? dayLabel(D.purchase_date) : null, Refund: $c(D.refund), "Refunded as": esc(D.method), Reason: esc(D.reason), "Testing": esc(D.testing), "Goes to": esc(D.condition), Guest: esc(D.customer), Phone: esc(D.phone), Policy: typeof policyOf === "function" ? esc(policyOf(e)) : null, Notes: esc(D.note), "Handled by": esc(D.employee || e.created_by) }) + ((D.photos || []).length ? `<div class="thumbs">${D.photos.map((id) => `<img src="/api/files/${id}" data-photo="${id}" alt="">`).join("")}</div>` : ""));
  }
  if (t.dataset.store && isLead()) { S.view = t.dataset.store; localStorage.setItem("vx_view", S.view); location.hash = t.dataset.goto || "#/home"; return render(); }
  if (t.dataset.go) { location.hash = t.dataset.go; }
});
document.addEventListener("change", async (ev) => {
  const a = ev.target.dataset.act;
  if (a === "view") { S.learner = null; S.view = ev.target.value; localStorage.setItem("vx_view", S.view); if (location.hash.startsWith("#/day")) location.hash = "#/home"; return render(); }
  if (a === "codate") { location.hash = "#/closeout/" + ev.target.value; }
  if (a === "photos") {
    try { for (const f of [...ev.target.files]) { if (S._photos.length >= 12) break; S._photos.push(await shrink(f)); } } catch (e) { formErr(ev.target.closest("form"), e.message); }
    ev.target.value = ""; return drawThumbs();
  }
  if (a === "libsel") { S.libSel.ts = S.libSel.cur.posts[+ev.target.value].ts; render(); }
});
document.addEventListener("input", (ev) => {
  if (ev.target.dataset.act === "q") { S.q = ev.target.value; clearTimeout(S._qt); S._qt = setTimeout(() => { render().then(() => { const q = document.querySelector('[data-act="q"]'); if (q) { q.focus(); q.setSelectionRange(q.value.length, q.value.length); } }); }, 250); }
  const f = ev.target.closest('form[data-form="closeout"]');
  if (f) ["am", "pm"].forEach((w) => { f.querySelector(`[data-sum="${w}"]`).textContent = sum(JEWEL.map((j) => +(f.elements[`j_${j}_${w}`].value || 0))); });
});
document.addEventListener("submit", async (ev) => {
  const f = ev.target.closest("form[data-form]"); if (!f) return;
  ev.preventDefault();
  const F = f.elements, kind = f.dataset.form, btn = f.querySelector("button:not([type=button])");
  formErr(f, ""); if (btn) btn.disabled = true;
  try {
    if (kind === "login") { S.me = (await api("/api/login", { method: "POST", body: { username: F.username.value, password: F.password.value } })).user; location.hash = "#/home"; return render(); }
    if (kind === "setup") {
      if (F.password.value !== F.password2.value) throw new Error("The two passwords don't match.");
      const b = { password: F.password.value };
      if (f.dataset.page === "setup") b.invite = f.dataset.token; else { b.token = f.dataset.token; b.name = F.name.value; b.username = F.username.value; }
      const r = await api("/api/setup", { method: "POST", body: b });
      S.me = (await api("/api/login", { method: "POST", body: { username: r.username, password: F.password.value } })).user;
      if (f.dataset.page === "start") { try { await api("/api/sample", { method: "POST", body: {} }); } catch {} }
      location.hash = "#/home"; return render();
    }
    const s = ST();
    if (kind === "closeout") {
      const n = (x) => x.trim() === "" ? "" : +x;
      if (F.cash.value.trim() === "") throw new Error("Type the cash on hand.");
      const jewelry = {}, guns = {}, tasks = {};
      let changed = false, blank = false;
      JEWEL.forEach((j) => { jewelry[j] = { am: n(F[`j_${j}_am`].value), pm: n(F[`j_${j}_pm`].value) }; if (jewelry[j].pm === "") blank = true; if (jewelry[j].am !== "" && jewelry[j].am !== jewelry[j].pm) changed = true; });
      GUNS.forEach(([k]) => { guns[k] = { am: n(F[`g_${k}_am`].value), pm: n(F[`g_${k}_pm`].value) }; if (guns[k].pm === "") blank = true; if (guns[k].am !== "" && guns[k].am !== guns[k].pm) changed = true; });
      if (blank) throw new Error("Fill in every closing count.");
      if (changed && !F.count_note.value.trim()) throw new Error("A count changed during the day. Add a short note saying why.");
      EOD.forEach(([k]) => { tasks[k] = { done: F["t_" + k].checked, who: F["w_" + k].value }; if (tasks[k].done && !tasks[k].who) throw new Error("Pick who did each checked task."); });
      const fireDone = EOD.some(([k, , fire]) => fire && tasks[k].done);
      const signoffs = [{ role: "closed by", employee: F.closer_emp.value, pin: F.closer_pin.value }];
      if (fireDone) {
        if (!F.second_emp.value) throw new Error("Firearm lines need a second person to confirm with their PIN.");
        if (F.second_emp.value === F.closer_emp.value) throw new Error("The second check has to be a different person.");
        signoffs.push({ role: "second check", employee: F.second_emp.value, pin: F.second_pin.value });
      }
      const created = [];
      for (const x of signoffs) if (await ensurePin(s, x.employee, x.pin)) created.push(x.employee);
      await api("/api/entries", { method: "POST", body: { kind: "closeout", store: s, date: f.dataset.date, data: { cash: +F.cash.value.replace(/[$,]/g, ""), ebay_listed: n(F.ebay_listed.value), pulls: n(F.pulls.value), jewelry, guns, count_note: F.count_note.value.trim(), tasks, closed_by: F.closer_emp.value, signoffs } } });
      if (created.length) alert("PIN saved for " + created.join(" and ") + ". Use the same PIN next time.");
      return render();
    }
    if (kind === "return") {
      if (await ensurePin(s, F.emp_emp.value, F.emp_pin.value)) alert("PIN saved for " + F.emp_emp.value + ".");
      const data = {}; ["receipt", "item_no", "description", "method", "reason", "condition", "customer", "note"].forEach((k) => data[k] = F[k].value.trim());
      data.sale_price = +F.sale_price.value.replace(/[$,]/g, ""); data.refund = +F.refund.value.replace(/[$,]/g, ""); data.employee = F.emp_emp.value;
      data.signoffs = [{ role: "handled by", employee: F.emp_emp.value, pin: F.emp_pin.value }];
      await api("/api/entries", { method: "POST", body: { kind: "return", store: s, data } });
      return render();
    }
    if (kind === "ebay") {
      if (!S._photos.length) throw new Error("Add at least one photo.");
      if (await ensurePin(s, F.emp_emp.value, F.emp_pin.value)) alert("PIN saved for " + F.emp_emp.value + ".");
      const photos = [];
      for (const u of S._photos) photos.push((await api("/api/files", { method: "POST", body: { data: u, store: s } })).id);
      await api("/api/entries", { method: "POST", body: { kind: "ebay", store: s, data: { type: "To list", item: F.title.value.trim(), item_no: F.item_no.value.trim(), price: +F.price.value.replace(/[$,]/g, ""), condition: F.condition.value, note: F.note.value.trim(), photos, employee: F.emp_emp.value, signoffs: [{ role: "sent by", employee: F.emp_emp.value, pin: F.emp_pin.value }] } } });
      S._photos = []; return render();
    }
    if (kind === "markdown") {
      const picked = [...f.querySelectorAll("[name=mk]:checked")].map((c) => c.value);
      if (!picked.length) throw new Error("Tick the items you marked down.");
      if (await ensurePin(s, F.emp_emp.value, F.emp_pin.value)) alert("PIN saved for " + F.emp_emp.value + ".");
      const done = {};
      picked.forEach((no) => { const np = f.querySelector(`[data-np="${CSS.escape(no)}"]`); done[no] = { by: F.emp_emp.value, at: new Date().toISOString(), price: np && np.value ? +np.value.replace(/[$,]/g, "") : null }; });
      await api("/api/entries", { method: "POST", body: { kind: "markdown", store: s, date: S._md.as_of, data: { done, signoffs: [{ role: "marked down", employee: F.emp_emp.value, pin: F.emp_pin.value }] } } });
      return render();
    }
    if (kind === "task") {
      await api("/api/entries", { method: "POST", body: { kind: "task", store: F.store.value, data: { title: F.title.value.trim(), type: F.type.value, due: F.due.value, details: F.details.value.trim() } } });
      return render();
    }
    if (kind === "taskdone") {
      const b = { done_store: s, note: F.note.value.trim(), by: F.by.value || undefined };
      if (f.dataset.ga) { b.result = { checked: +F.checked.value, errors: +F.errors.value, corrected: +F.corrected.value };
        if (b.result.corrected > b.result.errors || b.result.errors > b.result.checked) throw new Error("Check the numbers: errors can't be more than forms checked, and corrected can't be more than errors.");
        if (b.result.corrected < b.result.errors && !b.note) throw new Error("Add a note on the errors not yet corrected."); }
      await api("/api/entries/" + f.dataset.id, { method: "PATCH", body: b });
      closeModal(); return render();
    }
    if (kind === "goal") {
      const goals = [0, 1, 2].map((i) => ({ text: F["text" + i].value.trim(), target: +F["target" + i].value || 0, actual: +F["actual" + i].value || 0 })).filter((g) => g.text);
      if (!goals.length) throw new Error("Write at least one goal.");
      if (f.dataset.id) await api("/api/entries/" + f.dataset.id, { method: "PATCH", body: { data: { goals } } });
      else await api("/api/entries", { method: "POST", body: { kind: "goal", store: s, date: weekStart(), data: { week: weekStart(), goals } } });
      return render();
    }
    if (kind === "supply") {
      const lines = CATALOG.map((c, i) => ({ item: c, qty: +F["q" + i].value || 0 })).filter((l) => l.qty > 0);
      if (!lines.length && !F.note.value.trim()) throw new Error("Pick at least one item.");
      await api("/api/entries", { method: "POST", body: { kind: "supply", store: s, data: { lines, note: F.note.value.trim() } } });
      S._qty = {}; return render();
    }
    if (kind === "invite") {
      const r = await api("/api/users", { method: "POST", body: { name: F.name.value, username: F.username.value, role: F.role.value, store: F.store.value } });
      await render();
      modal("Setup link ready", `<p>Send this link to <b>${esc(F.name.value)}</b>. It works once; they choose their own password.</p><input class="in" readonly value="${esc(r.link)}" onclick="this.select()"><div class="btns" style="margin-top:12px"><button class="btn primary" data-act="copy" data-v="${esc(r.link)}">Copy link</button></div>`);
      return;
    }
  } catch (e) {
    if (kind === "login") return renderLogin(document.getElementById("app"), e.message);
    formErr(f, e.message);
  } finally { if (btn && document.body.contains(btn)) btn.disabled = false; }
});
window.addEventListener("hashchange", render);
let rz; window.addEventListener("resize", () => { clearTimeout(rz); rz = setTimeout(() => { const r = route(); if (AFTER[r.page] && S.me) AFTER[r.page](r.args); }, 200); });
// Leadership home loads company numbers too (for the rank line on a store screen).
render().then(() => { if (isLead() && !S.data.company) api("/api/data").then((d) => { S.data.company = d; }).catch(() => {}); });
