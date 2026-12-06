"use strict";
/* Vortex round 2: leadership side — KPI dashboard, Tasks & audits status by store, End of day, Team & logins. */

/* ── KPI dashboard */
async function leadDashboard() {
  const d = await getData();
  if (d.empty) return pageTop("KPI dashboard") + '<div class="panel empty">Numbers arrive after the next overnight refresh.</div>';
  const M = d.money.months, cur = curMonth(M), C = M[cur], T = (d.store.targets || {})[cur] || {}, st = STORES.filter((s) => C[s]);
  const through = st.map((s) => C[s].through).sort()[0], full = st.every((s) => C[s].full), dim = daysIn(cur), dn = full ? dim : +through.slice(8), el = dn / dim;
  const tot = (m, k) => { const o = M[m]; if (!o) return null; let t = 0, any = false; STORES.forEach((s) => { if (o[s] && o[s][k] != null) { t += o[s][k]; any = true; } }); return any ? t : null; };
  const ly = addMonths(cur, -12), prev = addMonths(cur, -1);
  const gp = (o) => o && o.sales ? o.sales_profit / o.sales : null;
  // annual inventory turn = cost of goods sold / average inventory at cost, scaled from the days covered to a year
  const turn = (o) => o && o.cogs != null && o.inv_start != null && (o.inv_start + o.inv_cost) ? (o.cogs / ((o.inv_start + o.inv_cost) / 2)) * (365 / (o.full ? daysIn(cur) : +o.through.slice(8))) : null;
  const comp = {}; ["net", "sales", "sales_profit", "pawn_income", "new_loans", "new_loans_n", "buys", "buys_n", "loan_bal", "inv_cost", "inv_start", "cogs", "lay_bal", "refined_n", "refined_amt"].forEach((k) => comp[k] = tot(cur, k));
  comp.full = full; comp.through = through;
  const net = comp.net, goal = sum(st.map((s) => T[s])), gold = (d.ops?.gold || {})[cur];
  const co = await api("/api/entries?kind=closeout&from=" + addDays(ymd(), -1));
  const started = {}; (await api("/api/entries?kind=closeout&from=2026-01-01")).entries.forEach((e) => { started[e.store] = 1; });
  const closed = {}; co.entries.forEach((e) => { (closed[e.date] = closed[e.date] || {})[e.store] = e; });
  const tile = (k, v, dd, h) => `<div class="tile"><div class="k">${k} ${h ? ib(h) : ""}</div><div class="v">${v}</div>${dd ? `<div class="d">${dd}</div>` : ""}</div>`;
  let h = pageTop("KPI dashboard", `${monLabel(cur)} · numbers through ${dayLabel(through)} ${ib("company")}`) + newMonthNote(cur);
  h += `<div class="tiles">
    ${tile(full ? "Net revenue" : "Net revenue so far", $(net), `${pct(net / goal)} of ${$(goal)} goal · ${chg(net / el, tot(ly, "net"))} vs last year`, "")}
    ${tile("Loan volume", $k(comp.new_loans), `${num(comp.new_loans_n)} loans · ${chg(comp.new_loans / el, tot(ly, "new_loans"))} vs last year`)}
    ${tile("Buy volume", $k(comp.buys), `${num(comp.buys_n)} buys · ${chg(comp.buys / el, tot(ly, "buys"))} vs last year`)}
    ${tile("Pawn service charges", $k(comp.pawn_income), `${chg(comp.pawn_income / el, tot(ly, "pawn_income"))} vs last year`)}
    ${tile("Gross profit %", pct(gp(comp), 1), `on ${$k(comp.sales)} sales`, "gp_pct")}
    ${tile("Inventory turn", turn(comp) != null ? turn(comp).toFixed(1) + "×" : "—", "a year, at this month's pace", "turn")}
    ${tile("Loans out", $k(comp.loan_bal), "")}
    ${tile("Layaway balance", $k(comp.lay_bal), "")}
    ${tile("Inventory at cost", $k(comp.inv_cost), "")}
    ${tile("Scrap", `${num(comp.refined_n)} items`, `${$k(comp.refined_amt)} at cost sent to refine${gold ? ` · ${$k(gold.usd)} settled` : ""}`, "scrap")}
  </div>`;
  h += `<div class="panel"><h2>Stores against goal<span class="r">click a store to see its Vortex</span></h2><table>
    <tr><th>Store</th><th>Net revenue</th><th>Goal</th><th class="l" style="width:14%">Progress</th><th>Pace</th><th>vs last month</th><th>vs last year</th><th>Closed out yesterday</th></tr>
    ${st.sort((a, b) => C[b].net / (T[b] || 1) - C[a].net / (T[a] || 1)).map((s) => { const c = C[s], g = T[s], p = g ? c.net / g : null, ok = p != null && p >= el, y = (closed[addDays(ymd(), -1)] || {})[s], dw = new Date(addDays(ymd(), -1) + "T12:00:00").getDay();
      return `<tr class="go" data-store="${s}"><td>${dot(s)}<b>${NAMES[s]}</b></td><td>${$(c.net)}</td><td>${g ? $(g) : "—"}</td>
        <td class="l"><div class="bar"><i style="width:${Math.min(100, (p || 0) * 100).toFixed(0)}%;background:var(--${ok ? "good" : "bad"})"></i></div><span class="faint" style="font-size:12px">${pct(p)}</span></td>
        <td>${$(c.net / el)}</td><td>${chg(c.net / el, (M[prev] || {})[s]?.net)}</td><td>${chg(c.net / el, (M[ly] || {})[s]?.net)}</td>
        <td>${y ? '<span class="pill ok">Yes</span>' : dw === 0 || (dw === 3 && s !== "WAY") ? '<span class="faint">closed</span>' : !started[s] ? '<span class="faint">not started</span>' : '<span class="pill warn">No</span>'}</td></tr>`; }).join("")}
    <tr class="total"><td>Company</td><td>${$(net)}</td><td>${$(goal)}</td><td class="l"><span class="faint" style="font-size:12px">${pct(net / goal)}</span></td><td>${$(net / el)}</td><td>${chg(net / el, tot(prev, "net"))}</td><td>${chg(net / el, tot(ly, "net"))}</td><td></td></tr></table></div>`;
  const yo = (s, k) => chg(C[s][k] / el, ((M[ly] || {})[s] || {})[k]);
  h += `<div class="panel"><h2>Operations by store ${ib("ops_kpis")}</h2><table>
    <tr><th>Store</th><th>Loan volume</th><th>vs LY</th><th>Buy volume</th><th>vs LY</th><th>PSC</th><th>vs LY</th><th>GP %</th><th>Turn</th><th>Loans out</th><th>Layaways</th><th>Inventory</th><th>Scrap sent</th></tr>
    ${st.map((s) => { const c = C[s]; return `<tr class="go" data-store="${s}"><td>${dot(s)}<b>${NAMES[s]}</b></td><td>${c.new_loans != null ? $(c.new_loans) : "—"}</td><td>${yo(s, "new_loans")}</td><td>${c.buys != null ? $(c.buys) : "—"}</td><td>${yo(s, "buys")}</td><td>${c.pawn_income != null ? $(c.pawn_income) : "—"}</td><td>${yo(s, "pawn_income")}</td><td>${pct(gp(c), 1)}</td><td>${turn(c) != null ? turn(c).toFixed(1) + "×" : "—"}</td><td>${$k(c.loan_bal)}</td><td>${$k(c.lay_bal)}</td><td>${$k(c.inv_cost)}</td><td>${c.refined_n != null ? `${num(c.refined_n)} · ${$k(c.refined_amt)}` : "—"}</td></tr>`; }).join("")}
    <tr class="total"><td>Company</td><td>${$(comp.new_loans)}</td><td>${chg(comp.new_loans / el, tot(ly, "new_loans"))}</td><td>${$(comp.buys)}</td><td>${chg(comp.buys / el, tot(ly, "buys"))}</td><td>${$(comp.pawn_income)}</td><td>${chg(comp.pawn_income / el, tot(ly, "pawn_income"))}</td><td>${pct(gp(comp), 1)}</td><td>${turn(comp) != null ? turn(comp).toFixed(1) + "×" : "—"}</td><td>${$k(comp.loan_bal)}</td><td>${$k(comp.lay_bal)}</td><td>${$k(comp.inv_cost)}</td><td>${num(comp.refined_n)} · ${$k(comp.refined_amt)}</td></tr></table></div>`;
  h += `<div class="panel"><h2>Net revenue by month</h2><div class="legend">${STORES.map((s) => `<span>${dot(s)}${NAMES[s]}</span>`).join("")}</div><div id="c2"></div></div>`;
  return h;
}

/* ── Tasks & audits: every store's status, then assign and track tasks */
async function leadTasks(args) {
  const d = await getData(), today = ymd();
  const [counts, mdSheets, tasks] = await Promise.all([api("/api/entries?kind=count&from=" + today + "&to=" + today), api("/api/entries?kind=markdown&from=" + addDays(today, -60)), api("/api/entries?kind=task&from=" + addDays(today, -120))]);
  const mk = d.store?.todo?.markdown || {}, price = d.ops?.price || {}, l75 = d.ops?.loans75 || {}, lay = d.store?.todo?.layaway?.stores || {};
  const audit = tasks.entries.filter((e) => e.data.type === "gun_audit").sort((a, b) => (b.date > a.date ? 1 : -1))[0];
  const dow = new Date(today + "T12:00:00").getDay();
  const yes = (b, closedDay) => b ? '<span class="pill ok">✓</span>' : closedDay ? '<span class="faint">closed</span>' : '<span class="pill warn">Not yet</span>';
  let h = pageTop("Tasks & audits", `Every store, ${dayLabel(today, true)} ${ib("lead_tasks")}`, '<button class="btn primary" data-act="newtask">+ New task</button>');
  h += `<div class="panel"><h2>Status by store<span class="r">click a store to open its Tasks & audits</span></h2><table>
    <tr><th>Store</th><th>Jewelry count</th><th>Gun count</th><th>Items to price</th><th>Markdowns left</th><th>Loans 75+ days</th><th>Late layaways</th><th>Gun audit</th><th>Open tasks</th></tr>
    ${STORES.map((s) => { const closedDay = dow === 0 || (dow === 3 && s !== "WAY");
      const c = (w) => counts.entries.some((e) => e.store === s && e.data.what === w);
      const m = (mk.stores || {})[s], sh = mdSheets.entries.find((e) => e.store === s && e.date === (m && m.as_of)), left = m ? m.items.filter((r) => !((sh && sh.data.done) || {})[r.no]).length : null;
      const p = price[s], L = l75[s], ly = lay[s], open = tasks.entries.filter((e) => e.status !== "done" && (e.store === s || e.store === "ALL") && !(e.data.done || {})[s]).length;
      const ad = audit ? (audit.data.done || {})[s] : null;
      return `<tr class="go" data-store="${s}" data-goto="#/tasks/today"><td>${dot(s)}<b>${NAMES[s]}</b></td><td>${yes(c("jewelry"), closedDay)}</td><td>${yes(c("guns"), closedDay)}</td>
        <td>${p ? (p.items.length ? `<span class="pill ${p.items.length > 20 ? "bad" : "warn"}">${p.items.length}</span>` : '<span class="pill ok">0</span>') : "—"}</td>
        <td>${left == null ? "—" : left ? `<span class="pill warn">${left}</span>` : '<span class="pill ok">0</span>'}</td>
        <td>${L ? (L.n ? `<span class="pill bad">${L.n} · ${$(L.amt)}</span>` : '<span class="pill ok">0</span>') : "—"}</td>
        <td>${ly ? (ly.n ? `<span class="pill warn">${ly.n}</span>` : '<span class="pill ok">0</span>') : "—"}</td>
        <td>${audit ? (ad ? `<span class="pill ok">✓${ad.result ? ` ${ad.result.errors}/${ad.result.checked} errors` : ""}</span>` : `<span class="pill ${audit.data.due && audit.data.due < today ? "bad" : "warn"}">Open</span>`) : "—"}</td>
        <td>${open ? `<span class="pill warn">${open}</span>` : "0"}</td></tr>`; }).join("")}</table>
    <p class="muted" style="font-size:13px;margin:10px 0 0">Items to price and late layaways come from Bravo each morning; loans 75+ days from the Monday pull${Object.values(l75)[0] ? ` (${dayLabel(Object.values(l75)[0].as_of)})` : ""}.</p></div>`;
  S._noTop = true;
  try { h += await _leadTasks(args); } finally { S._noTop = false; }
  return h;
}

/* ── End of day: one day, every store */
async function endOfDay(args) {
  const hr = new Date().getHours(), date = (args && args[0]) || (hr >= 17 ? ymd() : addDays(ymd(), -1));
  const list = (await api("/api/entries?kind=closeout&from=" + date + "&to=" + date)).entries;
  const started = {}; (await api("/api/entries?kind=closeout&from=2026-01-01")).entries.forEach((e) => { started[e.store] = 1; });
  S._eod = list; const dow = new Date(date + "T12:00:00").getDay();
  let h = pageTop("End of day", `${dayLabel(date, true)} ${ib("closeout_board")}`, `<input type="date" class="in" style="width:auto" value="${date}" data-act="eoddate">`);
  h += `<div class="panel"><table><tr><th>Store</th><th>Closed out</th><th>Cash on hand</th><th>Sales</th><th>Net revenue</th><th>Month to date</th><th>Closed by</th><th>Tasks</th><th></th></tr>
    ${STORES.map((s) => { const e = list.find((x) => x.store === s), B = (e && e.data.bravo) || {};
      if (!e) return `<tr><td>${dot(s)}<b>${NAMES[s]}</b></td><td>${dow === 0 || (dow === 3 && s !== "WAY") ? '<span class="faint">closed today</span>' : !started[s] ? '<span class="faint">not started in Vortex</span>' : '<span class="pill bad">Not closed out</span>'}</td><td colspan="7"></td></tr>`;
      return `<tr><td>${dot(s)}<b>${NAMES[s]}</b></td><td><span class="pill ok">Yes</span> <span class="faint">${new Date(e.created_at).toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" })}</span></td><td><b>${$c(e.data.cash)}</b></td><td>${$c(B.sales)}</td><td>${$c(B.revenue)}</td><td>${$c(B.mtd)}</td><td>${esc(e.data.closed_by || "")}</td><td>${e.data.v === 2 ? coFlags2(e) : coFlags(e)}</td><td><button class="btn sm" data-act="eodopen" data-id="${e.id}">Open sheet</button></td></tr>`; }).join("")}
    <tr class="total"><td>Company</td><td>${list.length} of 5</td><td>${$c(sum(list.map((e) => +e.data.cash || 0)))}</td><td>${$c(sum(list.map((e) => +(e.data.bravo || {}).sales || 0)))}</td><td>${$c(sum(list.map((e) => +(e.data.bravo || {}).revenue || 0)))}</td><td>${$c(sum(list.map((e) => +(e.data.bravo || {}).mtd || 0)))}</td><td colspan="3"></td></tr></table></div>`;
  return h;
}

/* ── Team & logins: add, edit, reset passwords, change your own */
PAGES.team = async () => {
  if (!isLead()) return pageTop("Team") + '<div class="panel empty">Leadership only.</div>';
  const users = (await api("/api/users")).users; S._users = users;
  let h = pageTop("Team & logins", ib("team"));
  h += `<div class="panel"><h2>Logins</h2><table><tr><th class="l">Name</th><th class="l">Username</th><th class="l">Access</th><th class="l">Status</th><th>Last sign-in</th><th></th></tr>
    ${users.map((u, i) => `<tr><td class="l"><b>${esc(u.name)}</b></td><td class="l">${esc(u.username)}</td><td class="l">${u.role === "lead" ? "Leadership — all stores" : NAMES[u.store] + " store"}</td>
      <td class="l">${u.active ? '<span class="pill ok">Active</span>' : `<span class="pill warn">Waiting for setup</span> <button class="btn sm" data-act="copy" data-v="${location.origin}/#/setup/${u.setup_token}">Copy setup link</button>`}</td>
      <td>${u.last_login ? new Date(u.last_login).toLocaleDateString("en-US", { month: "short", day: "numeric" }) : "—"}</td>
      <td><div class="btns" style="justify-content:flex-end"><button class="btn sm" data-act="edituser" data-i="${i}">Edit</button><button class="btn sm" data-act="resetuser" data-id="${u.id}" data-n="${esc(u.name)}">New password link</button>${u.id === S.me.id ? "" : `<button class="btn sm" data-act="deluser" data-id="${u.id}">Remove</button>`}</div></td></tr>`).join("")}</table></div>`;
  h += `<form class="panel" data-form="invite"><h2>Add a login</h2><p class="muted" style="margin-top:-4px">They get a one-time link to choose their own password. A store login is shared by the store's computer; each employee still signs with their own PIN.</p>
    <div class="frow"><label class="f"><span>Name</span><input class="in" name="name" required placeholder="Example: Culpeper store"></label>
    <label class="f"><span>Username</span><input class="in" name="username" required placeholder="Example: culpeper"></label>
    <label class="f"><span>Access</span><select class="in" name="role"><option value="store">One store</option><option value="lead">Leadership — all stores</option></select></label>
    <label class="f"><span>Store</span><select class="in" name="store">${STORES.map((s) => `<option value="${s}">${NAMES[s]}</option>`).join("")}</select></label></div>
    <div class="formerr"></div><button class="btn primary">Create setup link</button></form>`;
  h += `<form class="panel" data-form="mypw"><h2>Change your password</h2><div class="frow"><label class="f"><span>Current password</span><input class="in" type="password" name="old" autocomplete="current-password" required></label><label class="f"><span>New password (10+ characters)</span><input class="in" type="password" name="pw" autocomplete="new-password" minlength="10" required></label><label class="f"><span>Type it again</span><input class="in" type="password" name="pw2" autocomplete="new-password" minlength="10" required></label></div><div class="formerr"></div><button class="btn">Change password</button></form>`;
  const pins = {}; for (const s of STORES) pins[s] = (await api("/api/pins?store=" + s)).has;
  h += `<div class="panel"><h2>Employee PINs ${ib("pin")}</h2><table><tr><th class="l">Store</th><th class="l">PIN set</th></tr>${STORES.map((s) => `<tr><td class="l">${NAMES[s]}</td><td class="l">${pins[s].length ? pins[s].map((n) => `<span class="pill ok">${esc(n)} <a href="#" data-act="resetpin" data-s="${s}" data-n="${esc(n)}" title="Reset">×</a></span>`).join(" ") : '<span class="faint">none yet</span>'}</td></tr>`).join("")}</table></div>`;
  h += `<div class="panel"><h2>Sample entries ${ib("sample")}</h2><div class="btns"><button class="btn" data-act="sample">Load sample entries</button><button class="btn" data-act="clearsample">Remove sample entries</button></div></div>`;
  return h;
};

document.addEventListener("click", async (ev) => {
  const t = ev.target.closest("[data-act]"); if (!t) return;
  const a = t.dataset.act;
  if (a === "eodopen") { const e = S._eod.find((x) => x.id === t.dataset.id); modal(NAMES[e.store] + " · " + dayLabel(e.date, true), e.data.v === 2 ? closeoutView2(e) : closeoutView(e)); }
  if (a === "edituser") { const u = S._users[+t.dataset.i];
    modal("Edit login", `<form data-form="edituser" data-id="${u.id}"><label class="f"><span>Name</span><input class="in" name="name" value="${esc(u.name)}"></label><label class="f"><span>Username</span><input class="in" name="username" value="${esc(u.username)}"></label>
      <div class="frow"><label class="f"><span>Access</span><select class="in" name="role"><option value="store" ${u.role === "store" ? "selected" : ""}>One store</option><option value="lead" ${u.role === "lead" ? "selected" : ""}>Leadership — all stores</option></select></label>
      <label class="f"><span>Store</span><select class="in" name="store">${STORES.map((s) => `<option value="${s}" ${u.store === s ? "selected" : ""}>${NAMES[s]}</option>`).join("")}</select></label></div><div class="formerr"></div><button class="btn primary">Save</button></form>`); }
  if (a === "resetuser") {
    if (!confirm(`Make a new password link for ${t.dataset.n}? Their current password stops working right away.`)) return;
    const r = await api("/api/users/" + t.dataset.id, { method: "PATCH", body: { reset: true } });
    await render();
    modal("New password link", `<p>Send this to <b>${esc(t.dataset.n)}</b>. It works once; they choose a new password.</p><input class="in" readonly value="${esc(r.link)}" onclick="this.select()"><div class="btns" style="margin-top:12px"><button class="btn primary" data-act="copy" data-v="${esc(r.link)}">Copy link</button></div>`);
  }
});
document.addEventListener("change", (ev) => { if (ev.target.dataset.act === "eoddate") location.hash = "#/closeout/" + ev.target.value; });
document.addEventListener("submit", async (ev) => {
  const f = ev.target.closest("form[data-form=edituser],form[data-form=mypw]"); if (!f) return;
  ev.preventDefault(); ev.stopImmediatePropagation(); formErr(f, "");
  const F = f.elements;
  try {
    if (f.dataset.form === "edituser") { await api("/api/users/" + f.dataset.id, { method: "PATCH", body: { name: F.name.value, username: F.username.value, role: F.role.value, store: F.store.value } }); closeModal(); return render(); }
    if (F.pw.value !== F.pw2.value) throw new Error("The two new passwords don't match.");
    await api("/api/password", { method: "POST", body: { old: F.old.value, password: F.pw.value } });
    f.reset(); formErr(f, ""); f.querySelector(".formerr").innerHTML = '<div class="msg info">Password changed.</div>';
  } catch (e) { formErr(f, e.message); }
}, true);
