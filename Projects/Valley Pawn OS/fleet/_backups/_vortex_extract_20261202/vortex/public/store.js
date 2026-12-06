"use strict";
/* Vortex round 2 (Joshua's review, 2026-12-02): store side — Home, Tasks & audits (daily counts, items to price,
   markdowns, gun audit, leadership tasks), Close out, Returns, Goals, Supplies, Scoreboard, menus for both sides. */

/* ── bonus program (Nov-2026 regime, Bonus Program/bonus_rules.json) */
const BONUS = { mgr: { miss: 0.015, hit: 0.025 }, assoc: { miss: 0.03, hit: 0.05 },
  tasks: ["17 Google reviews", "70% of customers with an email", "110 dwt of gold bought", "+5 Facebook followers", "Beat the same month last year"] };

/* ── menus: stores = numbers, work, training; leadership = reporting + task management */
function navItems() {
  if (ST()) {
    const G = [["My store", [["home", "Home"], ["scoreboard", "Scoreboard"]]],
      ["Today's work", [["closeout", "Close out"], ["tasks", "Tasks & audits"], ["returns", "Returns"], ["ebay", "eBay desk"]]],
      ["This week", [["goals", "Goals"], ["supplies", "Supplies"]]],
      ["Learn", [["academy", "Academy"], ["help", "How do I…"]]]];
    if (isLead()) G.push(["Leadership", [["team", "Team & logins"]]]);
    return G;
  }
  return [["Reporting", [["home", "KPI dashboard"], ["closeout", "End of day"], ["scoreboard", "Scoreboard"], ["returns", "Returns"], ["goals", "Store goals"], ["training", "Training"], ["reports", "Reports"]]],
    ["Task management", [["tasks", "Tasks & audits"], ["supplies", "Supply approvals"], ["ebay", "eBay"]]],
    ["Admin", [["team", "Team & logins"], ["help", "How do I…"]]]];
}

/* ── month math */
function monthsOf(d) { return d.money?.months || {}; }
function lastFull(M, s) { const ms = Object.keys(M).sort().reverse(); return ms.find((m) => M[m][s] && M[m][s].full); }
function sumMonths(M, s, key, from, to) {
  let t = 0;
  for (let m = from; m <= to; m = addMonths(m, 1)) { const o = (M[m] || {})[s]; if (!o || o[key] == null) return null; t += o[key]; }
  return t;
}
function standRows(d, s, key, label) {
  const M = monthsOf(d), m = storeMonth(d, s); if (!m) return "";
  const v = m.c[key]; if (v == null) return "";
  const pace = v / m.el, pv = m.prev && m.prev[key], lv = m.ly && m.ly[key];
  const lf = lastFull(M, s), y = lf.slice(0, 4);
  const ytd = sumMonths(M, s, key, y + "-01", lf), ytdP = sumMonths(M, s, key, (y - 1) + "-01", addMonths(lf, -12));
  const ttm = sumMonths(M, s, key, addMonths(lf, -11), lf), ttmP = sumMonths(M, s, key, addMonths(lf, -23), addMonths(lf, -12));
  const row = (k, val, x) => `<tr><td class="l">${k}</td><td><b>${val}</b></td><td>${x}</td></tr>`;
  return `<div class="panel"><div class="k">Where we stand on ${label} ${ib("stand_" + key)}</div><table class="stand">
    ${row(m.c.full ? monLabel(m.cur) : "This month, at this pace", $(pace), "")}
    ${row("vs " + monLabel(addMonths(m.cur, -1)), pv != null ? $(pv) : "—", chg(pace, pv))}
    ${row("vs " + monLabel(addMonths(m.cur, -12)), lv != null ? $(lv) : "—", chg(pace, lv))}
    ${ytd != null ? row("Year to date, through " + MON[+lf.slice(5) - 1], $(ytd), ytdP != null ? chg(ytd, ytdP) + ' <span class="faint">vs last year</span>' : "") : ""}
    ${ttm != null ? row("Last 12 months", $(ttm), ttmP != null ? chg(ttm, ttmP) + ' <span class="faint">vs prior 12</span>' : "") : ""}
  </table></div>`;
}

/* ── today's to-do for a store (Home + Tasks & audits) */
async function storeTodo(d, s) {
  const today = ymd(), mo = today.slice(0, 7);
  const [counts, tasks, md, eb] = await Promise.all([
    entries("count", { from: today, to: today }), entries("task", { from: addDays(today, -120) }), entries("markdown", { from: addDays(today, -60) }),
    api("/api/ebay?store=" + s).catch(() => ({ stores: {} }))]);
  const has = (w) => counts.some((e) => e.store === s && e.data.what === w);
  const price = (d.ops?.price || {})[s], mk = (d.store?.todo?.markdown?.stores || {})[s];
  const mkDone = ((md.find((e) => e.store === s && e.date === (mk && mk.as_of)) || {}).data || {}).done || {};
  const mkLeft = mk ? mk.items.filter((r) => !mkDone[r.no]).length : 0;
  const openTasks = tasks.filter((e) => e.status !== "done" && !(e.data.done || {})[s]);
  const audit = tasks.filter((e) => e.data.type === "gun_audit").sort((a, b) => (b.date > a.date ? 1 : -1))[0];
  const auditOpen = audit && !(audit.data.done || {})[s];
  const E = (eb.stores || {})[s] || {};
  const late = (E.to_ship || []).filter((o) => o.late).length;
  const L = [];
  const add = (done, n, t, go, sub) => L.push({ done, n, t, go, sub });
  add(has("jewelry"), has("jewelry") ? "✓" : "!", "Daily jewelry count", "#/tasks/today", has("jewelry") ? "Done today" : "Not done yet today");
  add(has("guns"), has("guns") ? "✓" : "!", "Daily gun count", "#/tasks/today", has("guns") ? "Done today" : "Not done yet today");
  if (price) add(!price.items.length, price.items.length || "✓", "Items to price", "#/tasks/price", price.items.length ? `${$(sum(price.items.map((r) => r.cost)))} at cost · oldest from ${dayLabel(price.items[0].date || today)}` : "All priced");
  if (mk) add(!mkLeft, mkLeft || "✓", "Markdowns", "#/tasks/markdowns", mkLeft ? `${mkLeft} items over a year old to mark down` : "All marked down");
  if (audit) add(!auditOpen, auditOpen ? "!" : "✓", "Monthly gun audit", "#/tasks/audit", auditOpen ? (audit.data.due ? "Due " + dayLabel(audit.data.due) : "Open") : "Done");
  const others = openTasks.filter((e) => e.data.type !== "gun_audit");
  if (others.length) add(false, others.length, "Tasks from leadership", "#/tasks/leadership", others.slice(0, 2).map((e) => esc(e.data.title)).join(" · "));
  if ((E.messages || []).length) add(false, E.messages.length, "eBay buyer messages to answer", "#/ebay/messages", "Oldest " + dayLabel((E.messages[0].received || today).slice(0, 10)));
  if ((E.to_ship || []).length) add(false, E.to_ship.length, "eBay orders to ship", "#/ebay/ship", late ? `${late} late` : "None late");
  if ((E.offers || []).length) add(false, E.offers.length, "eBay offers to answer", "#/ebay/offers", "");
  return { L, counts, has, price, mk, mkLeft, openTasks, audit, auditOpen, E };
}
function todoHtml(L) {
  return L.map((x) => `<div class="todo" data-go="${x.go}"><span class="n ${x.done ? "ok" : ""}">${x.n}</span><div><span class="t">${x.t}</span>${x.sub ? `<ul><li>${x.sub}</li></ul>` : ""}</div></div>`).join("");
}

/* ── Home */
const _companyHome = PAGES.home;
PAGES.home = async () => {
  if (!ST()) return leadDashboard();
  const s = ST(), d = await getData();
  if (d.empty) return pageTop(NAMES[s]) + '<div class="panel empty">Numbers arrive after the next overnight refresh.</div>';
  const m = storeMonth(d, s);
  let h = pageTop(NAMES[s], m ? `${monLabel(m.cur)} · numbers through ${dayLabel(m.c.through)}` : "");
  if (!m) return h + '<div class="panel empty">No figures for this store yet.</div>';
  h += newMonthNote(m.cur);
  h += '<div class="grid2">' + bonusCard(d, s, m);
  const T = await storeTodo(d, s);
  h += `<div class="panel"><h2>Today's tasks ${ib("today_tasks")}<span class="r">${T.L.filter((x) => !x.done).length} to do</span></h2>${todoHtml(T.L)}</div></div>`;
  h += '<div class="grid3">' + standRows(d, s, "net", "net revenue") + standRows(d, s, "new_loans", "loan volume") + standRows(d, s, "buys", "buy volume") + "</div>";
  const { A, ld } = actItems(d, s);
  const flags = A.filter((a) => !/price tag|Layaways|mark down|Academy|Floor Checks/.test(a.t));
  if (flags.length) h += `<div class="panel"><h2>Flags from yesterday's reviews ${ib("act")}<span class="r">${ld ? dayLabel(ld, true) : ""}</span></h2>${flags.map((t) => `<div class="todo" ${t.go ? `data-go="${t.go}"` : ""}><span class="n">${t.n}</span><div><span class="t">${t.t}</span> ${ib(t.h)}<ul>${t.lines.map((l) => `<li>${l}</li>`).join("")}</ul></div></div>`).join("")}</div>`;
  const lay = (((d.store?.todo || {}).layaway || {}).stores || {})[s];
  if (lay && lay.n) { const seen = {}; h += `<div class="panel"><h2>Layaways behind on a payment <span class="pill warn">${lay.n}</span> ${ib("late_layaway")}</h2><ul>${lay.late.filter((r) => !seen[r.who] && (seen[r.who] = 1)).map((r) => `<li>${esc(r.who)} — due ${dayLabel(r.due)}</li>`).join("")}</ul></div>`; }
  if (isLead()) h += recentDays(d, s);
  h += `<div class="panel"><h2>Net revenue: this year against last year ${ib("trend")}</h2><div class="legend"><span>${dot(s)}This year</span><span><span class="dot" style="background:var(--faint)"></span>Last year</span></div><div id="c1"></div></div>`;
  return h;
};
function bonusCard(d, s, m) {
  if (!m.goal) return `<div class="panel goal"><div class="k">Bonus goal ${ib("bonus")}</div><div class="empty">No goal set for ${monLabel(m.cur)} yet.</div></div>`;
  const p = m.c.net / m.goal, ahead = m.c.net - m.goal * m.el, need = Math.max(0, m.goal - m.c.net), hit = need <= 0;
  const base = hit ? m.c.net : m.goal;
  return `<div class="panel goal"><div class="k">Bonus goal · net revenue ${ib("bonus")}</div>
    <div class="big">${pct(p)} <span class="of">of ${$(m.goal)}</span></div>
    <div class="gbar"><i style="width:${Math.min(100, p * 100).toFixed(1)}%;background:var(--${ahead >= 0 ? "good" : "bad"})"></i><b style="left:${(m.el * 100).toFixed(1)}%"></b></div>
    <div class="grow2"><span>${$(m.c.net)} so far</span><span>${pct(m.el)} of the month gone ${ib("pace_marker")}</span></div>
    <div class="verdict ${ahead >= 0 ? "up" : "down"}">${hit ? "Goal reached ✓" : m.left <= 0 ? "Finished short by " + $(need) : ahead >= 0 ? "Ahead of pace by " + $(ahead) : "Behind pace by " + $(-ahead)}</div>
    ${!hit && m.left > 0 ? `<div class="muted">Need ${$(need)} more — about <b style="color:var(--text)">${$(need / m.left)} a day</b> for ${m.left} day${m.left > 1 ? "s" : ""} ${ib("need_day")}</div>` : ""}
    <div class="payout"><div class="k" style="margin-bottom:6px">Bonus money ${hit ? "earned" : "up for grabs"} ${ib("payout")}</div>
      <table class="stand"><tr><td class="l">Manager, goal hit</td><td><b>${$(base * BONUS.mgr.miss)}</b></td></tr>
      <tr><td class="l">Manager, goal + all task goals</td><td><b>${$(base * BONUS.mgr.hit)}</b></td></tr>
      <tr><td class="l">Associates</td><td class="muted">3% of own retail profit · 5% with all task goals</td></tr></table>
      <div class="muted" style="font-size:12.5px;margin-top:6px">Task goals: ${BONUS.tasks.join(" · ")}${m.ly ? ` (${$(m.ly.net)})` : ""}</div></div>
    ${isLead() ? companyRankLine(d, s, m) : ""}</div>`;
}

/* ── Tasks & audits (store) */
const _leadTasks = PAGES.tasks;
PAGES.tasks = async (args) => {
  if (!ST()) return leadTasks(args);
  const s = ST(), d = await getData(), tab = (args && args[0]) || "today";
  const T = await storeTodo(d, s);
  const tabs = [["today", "Daily counts", !(T.has("jewelry") && T.has("guns"))], ["price", "Items to price", T.price && T.price.items.length], ["markdowns", "Markdowns", T.mkLeft], ["audit", "Gun audit", T.auditOpen], ["leadership", "Leadership tasks", T.openTasks.filter((e) => e.data.type !== "gun_audit").length]];
  let h = pageTop("Tasks & audits", `${NAMES[s]} ${ib("tasks")}`) + `<div class="seg tabs">${tabs.map(([k, t, n]) => `<a href="#/tasks/${k}" class="${tab === k ? "on" : ""}">${t}${n ? ` <span class="pill ${k === "today" || k === "audit" ? "bad" : "warn"}">${n === true ? "!" : n}</span>` : ""}</a>`).join("")}</div>`;
  if (tab === "today") h += await countsTab(d, s, T);
  if (tab === "price") h += priceTab(T.price);
  if (tab === "markdowns") h += await PAGES.markdowns_inner();
  if (tab === "audit" || tab === "leadership") { S._roster = d.roster; h += await tasksList(tab === "audit"); }
  return h;
};
async function countsTab(d, s, T) {
  const R = d.roster || [], today = ymd();
  const recent = await entries("count", { from: addDays(today, -14) });
  const form = (what) => {
    const e = T.counts.find((x) => x.data.what === what);
    if (e) return countView(e);
    const rows = what === "jewelry" ? JEWEL.map((j) => [j, j]) : GUNS.map(([k, t]) => [k, t]);
    return `<form class="panel" data-form="count2" data-what="${what}"><h2>${what === "jewelry" ? "Jewelry count" : "Gun count"} — ${dayLabel(today)} ${ib(what === "jewelry" ? "jewelry_count" : "gun_count")}</h2>
      <table class="count"><tr><th class="l">${what === "jewelry" ? "Case" : "Type"}</th><th>Morning</th><th>Close</th></tr>
      ${rows.map(([k, t]) => `<tr><td class="l">${t}</td><td><input class="in num" inputmode="numeric" name="am_${k}"></td><td><input class="in num" inputmode="numeric" name="pm_${k}"></td></tr>`).join("")}
      ${what === "jewelry" ? '<tr class="total"><td class="l">Total</td><td data-sum="am">0</td><td data-sum="pm">0</td></tr>' : ""}</table>
      <label class="f" style="margin-top:10px"><span>Note on any change during the day</span><input class="in" name="note" placeholder="Example: sold 2 rings"></label>
      ${signBlock("emp", "Counted by", "pin", R)}
      <div class="formerr"></div><button class="btn primary">Save ${what === "jewelry" ? "jewelry" : "gun"} count</button></form>`;
  };
  let h = '<div class="grid2">' + form("jewelry") + form("guns") + "</div>";
  const old = recent.filter((e) => e.date !== today);
  if (old.length) h += `<div class="panel"><h2>Last two weeks</h2><table><tr><th>Day</th><th>Count</th><th>Close total</th><th>Change</th><th>By</th></tr>${old.map((e) => { const D = e.data, keys = Object.keys(D.counts || {}); const am = sum(keys.map((k) => +D.counts[k].am || 0)), pm = sum(keys.map((k) => +D.counts[k].pm || 0));
    return `<tr><td>${dayLabel(e.date)}</td><td>${D.what === "jewelry" ? "Jewelry" : "Guns"}</td><td>${num(pm)}</td><td>${pm - am ? `<span class="pill warn">${pm - am > 0 ? "+" : ""}${pm - am}</span>` : "—"}</td><td>${esc(D.by || "")}</td></tr>`; }).join("")}</table></div>`;
  return h;
}
function countView(e) {
  const D = e.data, keys = Object.keys(D.counts || {});
  return `<div class="panel"><h2>${D.what === "jewelry" ? "Jewelry" : "Gun"} count done ✓<span class="r">by ${esc(D.by || e.created_by)}</span></h2><table><tr><th class="l"></th><th>Morning</th><th>Close</th><th>Change</th></tr>
    ${keys.map((k) => { const c = D.counts[k], df = (+c.pm || 0) - (+c.am || 0); return `<tr><td class="l">${k === "hg" ? "Handguns" : k === "lg" ? "Long guns" : k}</td><td>${num(c.am)}</td><td>${num(c.pm)}</td><td>${df ? `<span class="pill warn">${df > 0 ? "+" : ""}${df}</span>` : "—"}</td></tr>`; }).join("")}</table>${D.note ? `<p class="muted">Note: ${esc(D.note)}</p>` : ""}</div>`;
}
function priceTab(P) {
  if (!P) return '<div class="panel empty">No list from Bravo yet.</div>';
  if (!P.items.length) return '<div class="panel empty">Everything is priced. ✓</div>';
  return `<div class="panel"><h2>Items waiting for a price <span class="pill warn">${P.items.length}</span><span class="r">from Bravo ${dayLabel(P.as_of)} · each drops off once it is priced in Bravo</span></h2>
    <table><tr><th class="l">Item</th><th>Came in</th><th>Waiting</th><th>Cost</th></tr>${P.items.map((r) => `<tr><td class="l"><b>${esc(r.desc)}</b><br><span class="muted">${esc(r.cat || "")} · ${esc(r.no)} · ${esc(r.type || "")}</span></td><td>${r.date ? dayLabel(r.date) : "—"}</td><td>${r.date ? (() => { const n = Math.floor((Date.now() - new Date(r.date + "T12:00:00")) / 864e5); return n > 7 ? `<span class="pill bad">${n} days</span>` : n + " days"; })() : "—"}</td><td>${$c(r.cost)}</td></tr>`).join("")}
    <tr class="total"><td class="l">Total</td><td></td><td></td><td>${$c(sum(P.items.map((r) => r.cost)))}</td></tr></table></div>`;
}
PAGES.markdowns_inner = async () => { S._noTop = true; try { return await PAGES.markdowns(); } finally { S._noTop = false; } };
async function tasksList(audit) {
  const list = await entries("task", { from: addDays(ymd(), -120) }), s = ST();
  S._entries = list;
  const mine = list.filter((e) => audit ? e.data.type === "gun_audit" : e.data.type !== "gun_audit");
  const isDone = (e) => s ? !!(e.data.done || {})[s] || e.status === "done" : e.status === "done";
  const open = mine.filter((e) => !isDone(e)), done = mine.filter(isDone);
  const card = (e) => { const i = list.indexOf(e), late = e.data.due && e.data.due < ymd() && !isDone(e), D = (e.data.done || {})[s];
    return `<div class="card"><div class="main"><div class="ttl">${esc(e.data.title)}${sampleTag(e)}</div><div class="meta">${e.data.due ? `Due ${dayLabel(e.data.due)}` : ""}${late ? ' · <span class="down">late</span>' : ""}</div>${e.data.details ? `<div style="margin-top:6px">${esc(e.data.details)}</div>` : ""}
      ${D ? `<div class="muted" style="margin-top:6px">Done by ${esc(D.by)}${D.result ? ` — ${D.result.checked} forms checked, ${D.result.errors} errors, ${D.result.corrected} corrected` : ""}${D.note ? ": " + esc(D.note) : ""}</div>` : ""}</div>
      ${!isDone(e) ? `<button class="btn gold sm" data-act="taskdone" data-i="${i}">Mark done</button>` : ""}</div>`; };
  return `<div class="panel"><h2>${audit ? "Monthly gun audit" : "Open"} <span class="pill ${open.length ? "bad" : "ok"}">${open.length}</span></h2>${open.length ? open.map(card).join("") : '<div class="empty">Nothing open. ✓</div>'}</div>
    <div class="panel"><h2>Done</h2>${done.length ? done.slice(0, 15).map(card).join("") : '<div class="empty">Nothing yet.</div>'}</div>`;
}

/* ── Close out (store): Bravo numbers typed in until Vortex gets them live */
const BRAVO_FIELDS = [["sales", "Sales"], ["profit", "Gross profit"], ["psc", "Pawn service charges (PSC)"], ["revenue", "Net revenue today"], ["mtd", "Month-to-date net revenue"], ["lb", "Loan balance"], ["ib", "Inventory balance"]];
const EOD2 = [["firearm_disp", "Firearm disposition complete", 1], ["dbl_4473", "All 4473s double verified", 1], ["counts", "Jewelry & gun counts done (Tasks & audits)"], ["reset", "Reset store merchandise"], ["cashwrap", "Clear and organize cash wraps"], ["floor", "Floor swept"]];
const _leadCloseout = PAGES.closeout;
PAGES.closeout = async (args) => {
  if (!ST()) return endOfDay(args);
  const s = ST(), d = await getData(), date = args[0] || ymd();
  const list = await entries("closeout", { from: addDays(ymd(), -30) });
  const mine = list.find((e) => e.date === date);
  let h = pageTop("Close out", `${NAMES[s]} · ${dayLabel(date, true)} ${ib("closeout")}`, `<input type="date" class="in" style="width:auto" value="${date}" data-act="codate">`);
  h += mine ? closeoutView2(mine) : closeoutForm2(d, s, date);
  h += `<div class="panel"><h2>Recent close-outs</h2>${list.length ? `<table><tr><th>Day</th><th>Cash on hand</th><th>Sales</th><th>MTD net revenue</th><th>Closed by</th><th></th></tr>${list.map((e) => `<tr class="go" data-go="#/closeout/${e.date}"><td>${dayLabel(e.date)}${sampleTag(e)}</td><td>${$c(e.data.cash)}</td><td>${$c((e.data.bravo || {}).sales)}</td><td>${$c((e.data.bravo || {}).mtd)}</td><td>${esc(e.data.closed_by || "")}</td><td>${coFlags2(e)}</td></tr>`).join("")}</table>` : '<div class="empty">No close-outs yet.</div>'}</div>`;
  return h;
};
function coFlags2(e) { const missing = EOD2.filter(([k]) => !(e.data.tasks || {})[k]?.done).length; return missing ? `<span class="pill bad">${missing} task${missing > 1 ? "s" : ""} not done</span>` : '<span class="pill ok">All tasks done</span>'; }
function closeoutForm2(d, s, date) {
  const R = d.roster || [];
  return `<form class="panel" data-form="co2" data-date="${date}">
    <h2>Today's numbers from Bravo ${ib("bravo_numbers")}<span class="r">Bravo → End of Day report</span></h2>
    <div class="frow3">${BRAVO_FIELDS.map(([k, t]) => `<label class="f"><span>${t}</span><input class="in num" name="b_${k}" inputmode="decimal" placeholder="0.00" required></label>`).join("")}</div>
    <h2 style="margin-top:8px">Cash and online</h2>
    <div class="frow"><label class="f"><span>Cash on hand ${ib("cash")}</span><input class="in num" name="cash" inputmode="decimal" placeholder="0.00" required></label>
    <label class="f"><span>eBay items listed today</span><input class="in num" name="ebay_listed" inputmode="numeric" placeholder="0"></label>
    <label class="f"><span>Pulls outstanding (75+ days)</span><input class="in num" name="pulls" inputmode="numeric" placeholder="0"></label></div>
    <h2 style="margin-top:8px">Closing tasks ${ib("eod_tasks")}</h2>
    ${EOD2.map(([k, t]) => `<div class="check"><input type="checkbox" name="t_${k}"><span class="t">${t}</span>${empSelect("w_" + k, R)}</div>`).join("")}
    <h2 style="margin-top:18px">Sign off</h2>
    ${signBlock("second", "Second check on firearm lines", "second_check", R)}
    ${signBlock("closer", "Closed by", "closed_by", R)}
    <div class="formerr"></div><button class="btn primary big">Submit close-out</button></form>`;
}
function closeoutView2(e) {
  const D = e.data, B = D.bravo || {};
  return `<div class="panel"><h2>Closed out ${sampleTag(e)}<span class="r">by ${esc(D.closed_by || e.created_by)} · ${new Date(e.created_at).toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" })}</span></h2>
    <div class="tiles"><div class="tile"><div class="k">Cash on hand</div><div class="v">${$c(D.cash)}</div></div>${BRAVO_FIELDS.map(([k, t]) => `<div class="tile"><div class="k">${t}</div><div class="v" style="font-size:20px">${$c(B[k])}</div></div>`).join("")}
    <div class="tile"><div class="k">eBay listed</div><div class="v">${num(D.ebay_listed)}</div></div><div class="tile"><div class="k">Pulls outstanding</div><div class="v">${num(D.pulls)}</div></div></div>
    ${(D.tasks ? EOD2 : EOD).map(([k, t]) => `<div class="check"><span class="pill ${D.tasks?.[k]?.done ? "ok" : "bad"}">${D.tasks?.[k]?.done ? "Done" : "Not done"}</span><span class="t">${t}</span><span class="muted">${esc(D.tasks?.[k]?.who || "")}</span></div>`).join("")}
    <p class="muted" style="margin:12px 0 0">Signed: ${(D.signoffs || []).map((x) => esc(x.employee) + " (" + esc(x.role) + ")").join(", ") || "—"}</p></div>`;
}

/* ── Returns: KPIs + scan the receipt + the fields from the new return form */
const REASONS = ["Defect", "Doesn't fit / compatibility", "Buyer's remorse", "Item not as described", "Customer repurchased", "Warranty claim", "Cosmetic issue", "Other"];
const _returnsOld = PAGES.returns;
PAGES.returns = async () => {
  const s = ST(), today = ymd(), year = today.slice(0, 4);
  const list = await entries("return", { from: year + "-01-01" });
  S._entries = list; S._photos = [];
  const d = s ? await getData() : null; S._roster = d && d.roster;
  const k = (L) => `<div class="v">${L.length}</div><div class="d">${$c(sum(L.map((e) => +e.data.refund || 0)))}</div>`;
  const tday = list.filter((e) => e.date === today), mtd = list.filter((e) => e.date.slice(0, 7) === today.slice(0, 7));
  let h = pageTop("Returns", (s ? NAMES[s] : "All stores") + " " + ib("returns"), s ? '<button class="btn primary" data-act="newret2">+ New return</button>' : "");
  h += `<div class="tiles"><div class="tile"><div class="k">Today</div>${k(tday)}</div><div class="tile"><div class="k">This month</div>${k(mtd)}</div><div class="tile"><div class="k">This year</div>${k(list)}</div>
    <div class="tile"><div class="k">Cash refunds this month</div><div class="v">${$c(sum(mtd.filter((e) => /cash/i.test(e.data.method || "")).map((e) => +e.data.refund || 0)))}</div></div>
    <div class="tile"><div class="k">Policy problems this month</div><div class="v ${mtd.some((e) => /VIOLATION|REVIEW/.test(policyOf(e))) ? "down" : ""}">${mtd.filter((e) => /VIOLATION|REVIEW/.test(policyOf(e))).length}</div></div></div>`;
  if (!s) h += `<div class="panel"><h2>By store</h2><table><tr><th>Store</th><th>Today</th><th>This month</th><th>$ this month</th><th>This year</th><th>$ this year</th></tr>${STORES.map((x) => { const L = list.filter((e) => e.store === x), M2 = L.filter((e) => e.date.slice(0, 7) === today.slice(0, 7));
    return `<tr class="go" data-store="${x}" data-goto="#/returns"><td>${dot(x)}${NAMES[x]}</td><td>${L.filter((e) => e.date === today).length}</td><td>${M2.length}</td><td>${$c(sum(M2.map((e) => +e.data.refund || 0)))}</td><td>${L.length}</td><td>${$c(sum(L.map((e) => +e.data.refund || 0)))}</td></tr>`; }).join("")}
    <tr class="total"><td>Company</td><td>${tday.length}</td><td>${mtd.length}</td><td>${$c(sum(mtd.map((e) => +e.data.refund || 0)))}</td><td>${list.length}</td><td>${$c(sum(list.map((e) => +e.data.refund || 0)))}</td></tr></table></div>`;
  h += '<div id="retform"></div>';
  const shown = list.filter((e) => e.date >= addDays(today, -60));
  h += `<div class="panel"><h2>Last 60 days</h2>${shown.length ? `<table><tr><th>Day</th>${s ? "" : "<th>Store</th>"}<th class="l">Item</th><th>Refund</th><th>How</th><th class="l">Why</th><th>Policy</th><th>By</th></tr>
    ${shown.map((e) => `<tr class="go" data-entry="${list.indexOf(e)}"><td>${dayLabel(e.date)}${sampleTag(e)}</td>${s ? "" : `<td>${dot(e.store)}${e.store}</td>`}<td class="l"><b>${esc(e.data.description)}</b><br><span class="muted">${esc(e.data.item_no || "")}</span></td><td>${$c(e.data.refund)}</td><td>${esc(e.data.method)}</td><td class="l">${esc(e.data.reason)}</td><td>${policyPill(e)}</td><td>${esc(e.data.employee || e.created_by)}</td></tr>`).join("")}</table>` : '<div class="empty">No returns.</div>'}</div>`;
  return h;
};
function policyOf(e) {
  const D = e.data; if (!D.purchase_date) return "";
  const days = Math.round((new Date(e.date + "T12:00:00") - new Date(D.purchase_date + "T12:00:00")) / 864e5);
  return days <= 7 ? "OK" : days <= 30 ? (/cash/i.test(D.method || "") ? "VIOLATION: cash after 7 days" : "OK (store credit window)") : "REVIEW: over 30 days";
}
function policyPill(e) { const p = policyOf(e); return !p ? "—" : p.startsWith("OK") ? '<span class="pill ok">OK</span>' : `<span class="pill bad" title="${esc(p)}">${p.split(":")[0] === "VIOLATION" ? "Cash after 7 days" : "Over 30 days"}</span>`; }
function returnForm2(R) {
  return `<form class="panel" data-form="ret2"><h2>New return ${ib("returns")}</h2>
    <label class="f"><span>Photo of the receipt ${ib("receipt_photo")}</span><input type="file" accept="image/*" capture="environment" data-act="photos"></label>
    <div class="thumbs" id="thumbs"></div>
    <div class="frow"><label class="f"><span>Item # (VP#)</span><input class="in" name="item_no" required></label>
    <label class="f"><span>Purchase date</span><input class="in" type="date" name="purchase_date" required></label>
    <label class="f"><span>Return amount</span><input class="in num" name="refund" inputmode="decimal" required></label></div>
    <label class="f"><span>Item description</span><input class="in" name="description" required></label>
    <div class="frow"><label class="f"><span>Return tender ${ib("refund_method")}</span><select class="in" name="method" required><option></option><option>Cash</option><option>Store credit</option><option>Gift card</option><option>Card</option></select></label>
    <label class="f"><span>Reason</span><select class="in" name="reason" required><option></option>${REASONS.map((r) => `<option>${r}</option>`).join("")}</select></label>
    <label class="f"><span>Where it goes ${ib("condition")}</span><select class="in" name="condition" required><option></option><option>Back to stock</option><option>To vendor</option><option>Damaged — write off</option></select></label></div>
    <div class="frow"><label class="f"><span>Testing results</span><input class="in" name="testing" placeholder="Example: tested, does not power on"></label>
    <label class="f"><span>Guest name</span><input class="in" name="customer"></label><label class="f"><span>Guest phone</span><input class="in" name="phone" inputmode="tel"></label></div>
    <div id="policy" class="msg info" style="display:none"></div>
    ${signBlock("emp", "Handled by", "pin", R)}
    <div class="formerr"></div><div class="btns"><button class="btn primary big">Save return</button><button type="button" class="btn" data-act="cancelform">Cancel</button></div></form>`;
}

/* ── Goals: entered Monday, tracked by the system */
const GOAL_TYPES = [["sales", "Sales $", "auto from Bravo daily sales"], ["ebay", "eBay / Marketplace units", "auto from eBay orders"], ["price", "Price list down to", "items left to price, from Bravo"], ["reviews", "Google reviews", "type the number so far"], ["other", "Something else", "tick when done"]];
function goalProgress(d, s, g, wk, E) {
  if (g.type === "sales") { const v = sum(Object.keys(d.days || {}).filter((x) => x >= wk && x <= addDays(wk, 6)).map((x) => d.days[x].sold?.stores?.[s]?.rev || 0)); return { v, p: g.target ? v / g.target : null, show: $(v) }; }
  if (g.type === "ebay") { const w = ((E || {}).week || {}); const v = w.start === wk ? w.orders : null; return { v, p: v != null && g.target ? v / g.target : null, show: v != null ? num(v) : "—" }; }
  if (g.type === "price") { const n = ((d.ops?.price || {})[s] || { items: [] }).items.length; return { v: n, p: n <= (+g.target || 0) ? 1 : 0, show: n + " left" }; }
  if (g.type === "other") return { v: g.done ? 1 : 0, p: g.done ? 1 : 0, show: g.done ? "Done ✓" : "Not yet" };
  return { v: +g.actual || 0, p: g.target ? (+g.actual || 0) / g.target : null, show: num(+g.actual || 0) };
}
const _goalsOld = PAGES.goals;
PAGES.goals = async () => {
  const s = ST(), wk = weekStart();
  const list = await entries("goal", { from: addDays(wk, -56) });
  S._entries = list;
  if (!s) return storeGoalsLead(list, wk);
  const d = await getData(), E = ((await api("/api/ebay?store=" + s).catch(() => ({ stores: {} }))).stores || {})[s];
  const cur = list.find((g) => g.data.week === wk && g.data.v === 2);
  let h = pageTop("Goals", `${NAMES[s]} · week of ${dayLabel(wk)} ${ib("goals")}`);
  if (!cur) {
    h += `<form class="panel" data-form="goal2"><h2>Set this week's goals<span class="r">every Monday morning</span></h2>
      <table><tr><th class="l">Kind</th><th class="l">Goal</th><th>Target</th></tr>${[0, 1, 2, 3, 4].map((i) => `<tr><td class="l"><select class="in" name="type${i}">${GOAL_TYPES.map(([k, t]) => `<option value="${k}" ${["sales", "ebay", "price", "reviews", "other"][i] === k ? "selected" : ""}>${t}</option>`).join("")}</select></td><td class="l"><input class="in" name="text${i}" placeholder="${["Sales", "eBay / Marketplace units", "Price list to 0", "Google reviews", "Example: holiday window done"][i]}"></td><td><input class="in num" style="width:110px" name="target${i}" inputmode="numeric" placeholder="${["15000", "15", "0", "5", ""][i]}"></td></tr>`).join("")}</table>
      <p class="muted" style="font-size:13px">Leave a row blank to skip it. Sales, eBay units and the price list track themselves.</p>
      <div class="formerr"></div><button class="btn primary">Save goals</button></form>`;
  } else {
    h += `<form class="panel" data-form="goal2" data-id="${cur.id}"><h2>This week ${sampleTag(cur)}</h2><table><tr><th class="l">Goal</th><th>Target</th><th>So far</th><th class="l" style="width:25%">Progress</th></tr>
      ${cur.data.goals.map((g, i) => { const P = goalProgress(d, s, g, wk, E);
        return `<tr><td class="l">${esc(g.text || (GOAL_TYPES.find((t) => t[0] === g.type) || [])[1])}</td><td>${g.type === "sales" ? $(g.target) : g.type === "other" ? "" : num(g.target)}</td>
        <td>${g.type === "reviews" ? `<input class="in num" style="width:80px" name="actual${i}" value="${+g.actual || 0}" inputmode="numeric">` : g.type === "other" ? `<input type="checkbox" name="done${i}" ${g.done ? "checked" : ""}>` : P.show}</td>
        <td class="l">${P.p != null ? `<div class="bar"><i style="width:${Math.min(100, P.p * 100).toFixed(0)}%;background:var(--${P.p >= 1 ? "good" : "gold"})"></i></div>` : ""}</td></tr>`; }).join("")}</table>
      <div class="formerr"></div><button class="btn sm" style="margin-top:10px">Save</button></form>`;
  }
  const past = list.filter((g) => g !== cur && g.data.v === 2);
  if (past.length) h += `<div class="panel"><h2>Past weeks</h2><table><tr><th>Week of</th><th class="l">Goals</th></tr>${past.map((e) => `<tr><td>${dayLabel(e.data.week)}</td><td class="l">${e.data.goals.map((g) => { const P = goalProgress(d, s, g, e.data.week, null); return `${esc(g.text)}: ${P.show}${g.target ? " of " + (g.type === "sales" ? $(g.target) : num(g.target)) : ""}`; }).join("<br>")}</td></tr>`).join("")}</table></div>`;
  return h;
};
async function storeGoalsLead(list, wk) {
  const d = await getData(), M = monthsOf(d), cur = curMonth(M), T = (d.store?.targets || {})[cur] || {};
  let h = pageTop("Store goals", `Bonus goals for ${monLabel(cur)} and this week's store goals ${ib("goals")}`);
  h += `<div class="panel"><table><tr><th>Store</th><th>Net revenue</th><th>Bonus goal</th><th class="l" style="width:16%">Progress</th><th class="l">This week's goals (week of ${dayLabel(wk)})</th></tr>
    ${STORES.map((s) => { const c = (M[cur] || {})[s], g = T[s], p = c && g ? c.net / g : null, e = list.find((x) => x.store === s && x.data.week === wk);
      return `<tr class="go" data-store="${s}" data-goto="#/goals"><td>${dot(s)}<b>${NAMES[s]}</b></td><td>${c ? $(c.net) : "—"}</td><td>${g ? $(g) : "—"}</td><td class="l"><div class="bar"><i style="width:${Math.min(100, (p || 0) * 100).toFixed(0)}%;background:var(--${p >= 1 ? "good" : "gold"})"></i></div><span class="faint" style="font-size:12px">${pct(p)}</span></td>
        <td class="l">${e ? e.data.goals.map((x) => esc(x.text || x.type) + (x.target ? ` <span class="muted">(${x.type === "sales" ? $(x.target) : num(x.target)})</span>` : "")).join("<br>") + sampleTag(e) : '<span class="pill warn">Not set yet</span>'}</td></tr>`; }).join("")}</table></div>`;
  return h;
}

/* ── Supplies: everyday items with Amazon links; anything else needs an Amazon link; under $300 approved automatically */
const DEFAULT_CATALOG = [
  { item: "Avery 12201 white marking tags with string (1,000)", url: "https://www.amazon.com/dp/B001E6C3AE", price: null },
  { item: "Coin envelopes #5½, kraft (500)", url: "https://www.amazon.com/dp/B000LGLBMO", price: 23.96 },
  { item: "Jewelry baggies, clear, assorted (500)", url: "https://www.amazon.com/dp/B0C65VH1P7", price: 6.99 },
  { item: "Jewelry tray organizer, 24 grids", url: "https://www.amazon.com/dp/B0B6QTFKBK", price: 19.46 },
  { item: "Clear packing tape, heavy duty (18 rolls)", url: "https://www.amazon.com/dp/B07ZNHDG9Q", price: 30.29 },
  { item: "Bubble wrap 12 in × 175 ft", url: "https://www.amazon.com/dp/B07S1JPBL3", price: 15.98 },
  { item: "Boxes 8×6×4 (25)", url: "https://www.amazon.com/dp/B01D3BFU8Y", price: 13.69 },
  { item: "Packing paper sheets (1,500)", url: "https://www.amazon.com/dp/B0CB8VDHRR", price: 35.93 },
  { item: "Bubble mailers 12×15 (25)", url: "https://www.amazon.com/dp/B0GJRL68RD", price: 20.99 },
  { item: "Poly bubble mailers 8.5×12 (100)", url: "https://www.amazon.com/dp/B0F6TY4N62", price: 28.49 },
  { item: "Paper towels (12 rolls)", url: "https://www.amazon.com/dp/B09BWFX1L6", price: 15.26 },
  { item: "Toilet paper (18 mega rolls)", url: "https://www.amazon.com/dp/B0FN4NH4K8", price: 11.88 },
];
async function catalog() { try { const s2 = await api("/api/settings"); return s2.supply_catalog && s2.supply_catalog.length ? s2.supply_catalog : DEFAULT_CATALOG; } catch { return DEFAULT_CATALOG; } }
const _suppliesOld = PAGES.supplies;
PAGES.supplies = async () => {
  const s = ST(), list = await entries("supply", { from: addDays(ymd(), -90) }), C = await catalog();
  S._entries = list; S._cat = C; S._qty = S._qty || {};
  let h = pageTop(s ? "Supplies" : "Supply approvals", (s ? NAMES[s] : "All stores") + " " + ib("supplies"));
  if (s) h += `<form class="panel" data-form="supply2"><h2>Everyday supplies<span class="r">under $300 is approved right away — then order it on Amazon with the store login</span></h2><div class="cat">${C.map((c, i) => `<div class="it"><span class="nm">${esc(c.item)}</span><span class="muted" style="font-size:13px">${c.price ? $c(c.price) : "price not set"} · <a href="${esc(c.url)}" target="_blank" rel="noopener">see on Amazon</a></span><div class="qty"><button type="button" data-act="qty" data-i="${i}" data-d="-1">−</button><input class="in" name="q${i}" value="${S._qty[i] || 0}" inputmode="numeric"><button type="button" data-act="qty" data-i="${i}" data-d="1">+</button></div></div>`).join("")}</div>
    <h2 style="margin-top:16px">Something else ${ib("supply_other")}</h2>
    ${[0, 1, 2].map((i) => `<div class="frow3"><label class="f"><span>Amazon link</span><input class="in" name="ou${i}" placeholder="https://www.amazon.com/dp/…"></label><label class="f"><span>What it is</span><input class="in" name="on${i}"></label><label class="f"><span>Price each</span><input class="in num" name="op${i}" inputmode="decimal"></label><label class="f"><span>Qty</span><input class="in num" name="oq${i}" inputmode="numeric"></label></div>`).join("")}
    <div class="msg info" id="suptotal">Total: $0.00</div><div class="formerr"></div><button class="btn primary big">Send request</button></form>`;
  const flow = ["requested", "approved", "ordered", "delivered"];
  h += `<div class="panel"><h2>${s ? "Requests" : "All requests"}</h2>${list.length ? list.map((e) => `<div class="card"><div class="main"><div class="ttl">${s ? "" : NAMES[e.store] + " · "}${dayLabel(e.date)} · ${e.data.total != null ? $c(e.data.total) : ""}${e.data.auto ? ' <span class="pill blue">auto-approved</span>' : ""}${sampleTag(e)}</div>
      <div class="meta">${(e.data.lines || []).map((l) => `${l.qty} × ${l.url ? `<a href="${esc(l.url)}" target="_blank" rel="noopener">${esc(l.item)}</a>` : esc(l.item)}`).join(" · ")}${e.data.note ? " · " + esc(e.data.note) : ""}</div>
      <div class="btns" style="margin-top:8px">${flow.map((f) => `<span class="pill ${f === e.status ? "blue" : flow.indexOf(f) < flow.indexOf(e.status) ? "ok" : ""}">${f === "requested" ? "Needs approval" : f[0].toUpperCase() + f.slice(1)}</span>`).join("→")}${e.status === "rejected" ? '<span class="pill bad">Not approved</span>' : ""}</div></div>
      <div class="btns">${isLead() && e.status === "requested" ? `<button class="btn gold sm" data-act="supply" data-id="${e.id}" data-st="approved">Approve</button><button class="btn sm" data-act="supply" data-id="${e.id}" data-st="rejected">Decline</button>` : ""}
      ${s && e.status === "approved" ? `<button class="btn gold sm" data-act="supply" data-id="${e.id}" data-st="ordered">I ordered it</button>` : ""}${s && e.status === "ordered" ? `<button class="btn gold sm" data-act="supply" data-id="${e.id}" data-st="delivered">It arrived</button>` : ""}</div></div>`).join("") : '<div class="empty">No requests yet.</div>'}</div>`;
  if (isLead() && !s) h += `<form class="panel" data-form="catalog"><h2>Everyday supply list<span class="r">what stores see; one line each: name | Amazon link | price</span></h2><textarea class="in" name="cat" rows="${C.length + 2}">${esc(C.map((c) => `${c.item} | ${c.url} | ${c.price || ""}`).join("\n"))}</textarea><div class="formerr"></div><button class="btn" style="margin-top:8px">Save list</button></form>`;
  return h;
};

/* ── Scoreboard: dollars and % against last year */
const _scoreOld = PAGES.scoreboard;
PAGES.scoreboard = async () => {
  const d = await getData(), sb = d.scoreboard || { rows: {} }, s = ST();
  const pm = (v) => (v >= 0 ? "+" : "−") + "$" + Math.round(Math.abs(v)).toLocaleString("en-US");
  const metrics = [
    ["Net revenue vs last year", "growth", 1, (r) => `${pm(r.net_d)} <span class="muted">${(r.growth >= 0 ? "+" : "") + pct(r.growth, 1)}</span>`, "growth"],
    ["Sales vs last year", "sales_g", 1, (r) => `${pm(r.sales_d)} <span class="muted">${(r.sales_g >= 0 ? "+" : "") + pct(r.sales_g, 1)}</span>`, "sb_sales"],
    ["Pawn service charges vs last year", "psc_g", 1, (r) => `${pm(r.psc_d)} <span class="muted">${(r.psc_g >= 0 ? "+" : "") + pct(r.psc_g, 1)}</span>`, "sb_psc"],
    ["Discounts this year", "disc_pct_year", -1, (r) => `${$(r.disc_ytd)} <span class="muted">${pct(r.disc_pct_year, 1)} avg</span>`, "sb_disc"],
    ["Intake margin (7 days)", "intake_margin", 1, (r) => pct(r.intake_margin, 1), "intake_margin"],
    ["Sold margin (7 days)", "sold_margin", 1, (r) => pct(r.sold_margin, 1), "sold_margin"]];
  let h = pageTop("Scoreboard", `${sb.month ? monLabel(sb.month) + " at this pace vs the same month last year" : ""} ${ib("scoreboard")}`);
  h += '<div class="grid2">' + metrics.map(([t, k, dir, f, hk]) => {
    const rk = STORES.filter((x) => sb.rows[x] && sb.rows[x][k] != null).sort((a, b) => dir * (sb.rows[b][k] - sb.rows[a][k]));
    return `<div class="panel"><h2>${t} ${ib(hk)}</h2>${rk.length ? `<table>${rk.map((x, i) => `<tr class="${x === s ? "me" : ""}"><td>${["🥇", "🥈", "🥉"][i] || (i + 1) + "."} ${dot(x)}${NAMES[x]}${x === s ? " <b>(you)</b>" : ""}</td><td><b>${f(sb.rows[x])}</b></td></tr>`).join("")}</table>` : '<div class="empty">Not enough data yet.</div>'}</div>`; }).join("") + "</div>";
  if (sb.disc_from) h += `<p class="muted" style="font-size:13px">Discount % is weighted over every day reviewed since ${dayLabel(sb.disc_from)}; dollars are the year to date.</p>`;
  return h;
};

/* ── interactions for the forms above */
document.addEventListener("click", async (ev) => {
  const t = ev.target.closest("[data-act]"); if (!t) return;
  if (t.dataset.act === "newret2") { S._photos = []; document.getElementById("retform").innerHTML = returnForm2(S._roster); }
});
document.addEventListener("input", (ev) => {
  const f = ev.target.closest('form[data-form="count2"]');
  if (f && f.dataset.what === "jewelry") ["am", "pm"].forEach((w) => { f.querySelector(`[data-sum="${w}"]`).textContent = sum(JEWEL.map((j) => +(f.elements[`${w}_${j}`].value || 0))); });
  const g = ev.target.closest('form[data-form="supply2"]');
  if (g) { let t = 0; S._cat.forEach((c, i) => { t += (+g.elements["q" + i].value || 0) * (+c.price || 0); }); [0, 1, 2].forEach((i) => { t += (+g.elements["op" + i].value || 0) * (+g.elements["oq" + i].value || 0); }); g.querySelector("#suptotal").textContent = `Total: ${$c(t)} — ${t < 300 ? "approved right away" : "goes to leadership for approval"}`; }
  const r = ev.target.closest('form[data-form="ret2"]');
  if (r) { const pdte = r.elements.purchase_date.value, el = r.querySelector("#policy"); if (pdte) { const n = Math.round((new Date(ymd() + "T12:00:00") - new Date(pdte + "T12:00:00")) / 864e5); el.style.display = ""; el.className = "msg " + (n > 30 || (n > 7 && r.elements.method.value === "Cash") ? "err" : "info"); el.textContent = n <= 7 ? `${n} days since purchase — cash refund is OK.` : n <= 30 ? `${n} days since purchase — store credit or gift card only, no cash.` : `${n} days since purchase — over 30 days, needs a manager's OK.`; } }
});
document.addEventListener("change", (ev) => { if (ev.target.closest('form[data-form="ret2"]')) ev.target.dispatchEvent(new Event("input", { bubbles: true })); });
document.addEventListener("submit", async (ev) => {
  const f = ev.target.closest("form[data-form=count2],form[data-form=co2],form[data-form=ret2],form[data-form=goal2],form[data-form=supply2],form[data-form=catalog]"); if (!f) return;
  ev.preventDefault(); ev.stopImmediatePropagation();
  const F = f.elements, s = ST(), btn = f.querySelector("button:not([type=button])"); formErr(f, ""); if (btn) btn.disabled = true;
  const n = (x) => String(x).trim() === "" ? "" : +String(x).replace(/[$,]/g, "");
  try {
    if (f.dataset.form === "count2") {
      const what = f.dataset.what, keys = what === "jewelry" ? JEWEL : GUNS.map((g) => g[0]), counts = {}; let changed = false;
      keys.forEach((k) => { counts[k] = { am: n(F["am_" + k].value), pm: n(F["pm_" + k].value) }; if (counts[k].pm === "" || counts[k].am === "") throw new Error("Fill in every morning and close count."); if (counts[k].am !== counts[k].pm) changed = true; });
      if (changed && !F.note.value.trim()) throw new Error("A count changed during the day. Add a short note saying why.");
      if (await ensurePin(s, F.emp_emp.value, F.emp_pin.value)) alert("PIN saved for " + F.emp_emp.value + ".");
      await api("/api/entries", { method: "POST", body: { kind: "count", store: s, data: { what, counts, note: F.note.value.trim(), by: F.emp_emp.value, signoffs: [{ role: "counted by", employee: F.emp_emp.value, pin: F.emp_pin.value }] } } });
      return render();
    }
    if (f.dataset.form === "co2") {
      const bravo = {}; BRAVO_FIELDS.forEach(([k]) => { const v = n(F["b_" + k].value); if (v === "") throw new Error("Type every number from Bravo's End of Day report."); bravo[k] = v; });
      if (F.cash.value.trim() === "") throw new Error("Type the cash on hand.");
      const tasks = {}; EOD2.forEach(([k]) => { tasks[k] = { done: F["t_" + k].checked, who: F["w_" + k].value }; if (tasks[k].done && !tasks[k].who) throw new Error("Pick who did each checked task."); });
      const signoffs = [{ role: "closed by", employee: F.closer_emp.value, pin: F.closer_pin.value }];
      if (EOD2.some(([k, , fire]) => fire && tasks[k].done)) {
        if (!F.second_emp.value) throw new Error("Firearm lines need a second person to confirm with their PIN.");
        if (F.second_emp.value === F.closer_emp.value) throw new Error("The second check has to be a different person.");
        signoffs.push({ role: "second check", employee: F.second_emp.value, pin: F.second_pin.value });
      }
      for (const x of signoffs) if (await ensurePin(s, x.employee, x.pin)) alert("PIN saved for " + x.employee + ".");
      await api("/api/entries", { method: "POST", body: { kind: "closeout", store: s, date: f.dataset.date, data: { v: 2, bravo, cash: n(F.cash.value), ebay_listed: n(F.ebay_listed.value), pulls: n(F.pulls.value), tasks, closed_by: F.closer_emp.value, signoffs } } });
      return render();
    }
    if (f.dataset.form === "ret2") {
      if (!S._photos.length) throw new Error("Take a photo of the receipt.");
      if (await ensurePin(s, F.emp_emp.value, F.emp_pin.value)) alert("PIN saved for " + F.emp_emp.value + ".");
      const photos = []; for (const u of S._photos) photos.push((await api("/api/files", { method: "POST", body: { data: u, store: s } })).id);
      const data = { v: 2, photos, employee: F.emp_emp.value, signoffs: [{ role: "handled by", employee: F.emp_emp.value, pin: F.emp_pin.value }] };
      ["item_no", "description", "purchase_date", "method", "reason", "condition", "testing", "customer", "phone"].forEach((k) => data[k] = F[k].value.trim());
      data.refund = n(F.refund.value); data.sale_price = data.refund;
      await api("/api/entries", { method: "POST", body: { kind: "return", store: s, data } });
      S._photos = []; return render();
    }
    if (f.dataset.form === "goal2") {
      if (f.dataset.id) {
        const e = S._entries.find((x) => x.id === f.dataset.id), goals = e.data.goals.map((g, i) => ({ ...g, ...(F["actual" + i] ? { actual: +F["actual" + i].value || 0 } : {}), ...(F["done" + i] ? { done: F["done" + i].checked } : {}) }));
        await api("/api/entries/" + f.dataset.id, { method: "PATCH", body: { data: { goals } } });
      } else {
        const goals = [0, 1, 2, 3, 4].map((i) => ({ type: F["type" + i].value, text: F["text" + i].value.trim(), target: +String(F["target" + i].value).replace(/[$,]/g, "") || 0 })).filter((g) => g.text || g.target);
        if (!goals.length) throw new Error("Write at least one goal.");
        goals.forEach((g) => { if (!g.text) g.text = GOAL_TYPES.find((t) => t[0] === g.type)[1]; });
        await api("/api/entries", { method: "POST", body: { kind: "goal", store: s, date: weekStart(), data: { v: 2, week: weekStart(), goals } } });
      }
      return render();
    }
    if (f.dataset.form === "supply2") {
      const lines = S._cat.map((c, i) => ({ item: c.item, url: c.url, price: c.price, qty: +F["q" + i].value || 0 })).filter((l) => l.qty > 0);
      for (const i of [0, 1, 2]) { const u = F["ou" + i].value.trim(), nm = F["on" + i].value.trim(), p = +F["op" + i].value || 0, q2 = +F["oq" + i].value || 0;
        if (!u && !nm && !q2) continue;
        if (!/^https:\/\/(www\.)?(amazon\.com|a\.co)\//.test(u)) throw new Error("Anything not on the everyday list needs its Amazon link.");
        if (!nm || !p || !q2) throw new Error("Fill in what it is, the price and how many for each Amazon link.");
        lines.push({ item: nm, url: u, price: p, qty: q2 }); }
      if (!lines.length) throw new Error("Pick at least one item.");
      await api("/api/entries", { method: "POST", body: { kind: "supply", store: s, data: { lines } } });
      S._qty = {}; return render();
    }
    if (f.dataset.form === "catalog") {
      const list = F.cat.value.split("\n").map((l) => l.split("|").map((x) => x.trim())).filter((x) => x[0]).map(([item, url, price]) => ({ item, url: url || "", price: +price || null }));
      await api("/api/settings", { method: "POST", body: { supply_catalog: list } });
      return render();
    }
  } catch (e) { formErr(f, e.message); } finally { if (btn && document.body.contains(btn)) btn.disabled = false; }
}, true);
