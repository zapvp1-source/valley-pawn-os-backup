"use strict";
/* Vortex round 3 (Joshua's review, 2026-12-02 afternoon).
   Store: salespeople's bonus potential, sales "where we stand", one page per task with its own history,
   count reconciliation against Bravo, late layaway = no payment in 30 days, returns from the receipt photo,
   goals set by leadership, any number of Amazon links.
   Leadership: scrap-tagged inventory, TTM and YTD everywhere, sorted rankings, returns without the 60-day list,
   reports organized by what they're for. */

const R3 = {};
const rank = (i) => ["🥇", "🥈", "🥉"][i] || (i + 1) + ".";
const sgn = (v) => (v >= 0 ? "+" : "−") + "$" + Math.round(Math.abs(v)).toLocaleString("en-US");
const pctS = (x) => x == null || isNaN(x) ? "—" : (x >= 0 ? "+" : "") + pct(x, 1);

/* ── period math for any money key: month pace, vs last month, vs last year, YTD and TTM against the year before */
function periods(M, s, key) {
  const cur = curMonth(M), c = (M[cur] || {})[s];
  if (!c || c[key] == null) return null;
  const el = c.full ? 1 : +c.through.slice(8) / daysIn(cur);
  const lf = lastFull(M, s);
  const P = { cur, mtd: c[key], pace: c[key] / el, lm: ((M[addMonths(cur, -1)] || {})[s] || {})[key], ly: ((M[addMonths(cur, -12)] || {})[s] || {})[key] };
  if (lf) {
    const y = lf.slice(0, 4);
    P.lf = lf;
    P.ytd = sumMonths(M, s, key, y + "-01", lf); P.ytdP = sumMonths(M, s, key, (y - 1) + "-01", addMonths(lf, -12));
    P.ttm = sumMonths(M, s, key, addMonths(lf, -11), lf); P.ttmP = sumMonths(M, s, key, addMonths(lf, -23), addMonths(lf, -12));
  }
  return P;
}
const gr = (a, b) => a != null && b ? a / b - 1 : null;
function dcell(a, b) { // dollars and % change
  if (a == null || !b) return '<span class="faint">—</span>';
  const d = a - b, g = d / Math.abs(b);
  return `<span class="${d >= 0 ? "up" : "down"}">${sgn(d)} · ${pctS(g)}</span>`;
}

/* ══════════════════════ STORE SIDE ══════════════════════ */

/* today's to-do: every task links to its own page */
async function storeTodo3(d, s) {
  const today = ymd(), y1 = addDays(today, -1);
  const [counts, tasks, md, eb] = await Promise.all([
    entries("count", { from: addDays(today, -10) }), entries("task", { from: addDays(today, -120) }), entries("markdown", { from: addDays(today, -60) }),
    api("/api/ebay?store=" + s).catch(() => ({ stores: {} }))]);
  const has = (w) => counts.some((e) => e.store === s && e.date === today && e.data.what === w);
  const price = (d.ops?.price || {})[s], mk = (d.store?.todo?.markdown?.stores || {})[s];
  const mkDone = ((md.find((e) => e.store === s && e.date === (mk && mk.as_of)) || {}).data || {}).done || {};
  const mkLeft = mk ? mk.items.filter((r) => !mkDone[r.no]).length : 0;
  const openTasks = tasks.filter((e) => e.status !== "done" && !(e.data.done || {})[s]);
  const audit = tasks.filter((e) => e.data.type === "gun_audit").sort((a, b) => (b.date > a.date ? 1 : -1))[0];
  const auditOpen = audit && !(audit.data.done || {})[s];
  const E = (eb.stores || {})[s] || {};
  const late = (E.to_ship || []).filter((o) => o.late).length;
  const off = reconList(d, s, counts).filter((x) => x.diff && !x.e.data.recon_note);
  const lay = ((d.ops?.layaway || {})[s]) || null;
  const L = [], add = (done, n, t, go, sub) => L.push({ done, n, t, go, sub });
  off.forEach((x) => add(false, "!", `${x.what === "jewelry" ? "Jewelry" : "Gun"} count ${dayLabel(x.date)} didn't match Bravo`, `#/tasks/${x.what === "jewelry" ? "jewelry" : "guns"}/${x.date}`, x.lines.join(" · ") + " — recount and explain"));
  add(has("jewelry"), has("jewelry") ? "✓" : "!", "Daily jewelry count", "#/tasks/jewelry", has("jewelry") ? "Done today" : "Not done yet today");
  add(has("guns"), has("guns") ? "✓" : "!", "Daily gun count", "#/tasks/guns", has("guns") ? "Done today" : "Not done yet today");
  if (price) add(!price.items.length, price.items.length || "✓", "Items to price", "#/tasks/price", price.items.length ? `${$(sum(price.items.map((r) => r.cost)))} at cost · oldest from ${dayLabel(price.items[0].date || today)}` : "All priced");
  if (mk) add(!mkLeft, mkLeft || "✓", "Markdowns", "#/tasks/markdowns", mkLeft ? `${mkLeft} items over a year old to mark down` : "All marked down");
  if (audit) add(!auditOpen, auditOpen ? "!" : "✓", "Monthly gun audit", "#/tasks/audit", auditOpen ? (audit.data.due ? "Due " + dayLabel(audit.data.due) : "Open") : "Done");
  if (lay && lay.n) add(false, lay.n, "Layaways with no payment in 30 days", "#/tasks/layaways", `${$c(lay.amt)} owed · call or text them`);
  const others = openTasks.filter((e) => e.data.type !== "gun_audit");
  if (others.length) add(false, others.length, "Tasks from leadership", "#/tasks/leadership", others.slice(0, 2).map((e) => esc(e.data.title)).join(" · "));
  if ((E.messages || []).length) add(false, E.messages.length, "eBay buyer messages to answer", "#/ebay/messages", "Oldest " + dayLabel((E.messages[0].received || today).slice(0, 10)));
  if ((E.to_ship || []).length) add(false, E.to_ship.length, "eBay orders to ship", "#/ebay/ship", late ? `${late} late` : "None late");
  if ((E.offers || []).length) add(false, E.offers.length, "eBay offers to answer", "#/ebay/offers", "");
  return { L, counts, has, price, mk, mkLeft, openTasks, audit, auditOpen, E, lay };
}

/* close count vs Bravo's own count at close for the same day */
function reconOf(d, s, e) {
  const B = ((d.ops?.recon || {})[e.date] || {})[s];
  const want = B && (e.data.what === "jewelry" ? B.jewelry : B.guns);
  if (!want) return null;
  const rows = Object.keys(want).map((k) => { const got = +((e.data.counts || {})[k] || {}).pm || 0; return { k, label: k === "hg" ? "Handguns" : k === "lg" ? "Long guns" : k, got, want: want[k], diff: got - want[k] }; });
  return { rows, diff: rows.some((r) => r.diff), lines: rows.filter((r) => r.diff).map((r) => `${r.label} ${r.diff > 0 ? "+" : ""}${r.diff}`) };
}
function reconList(d, s, counts) {
  return counts.filter((e) => e.store === s && e.date < ymd()).map((e) => { const R = reconOf(d, s, e); return R ? { e, date: e.date, what: e.data.what, ...R } : null; }).filter(Boolean);
}

/* Home */
PAGES.home = async () => {
  if (!ST()) return leadDashboard3();
  const s = ST(), d = await getData();
  if (d.empty) return pageTop(NAMES[s]) + '<div class="panel empty">Numbers arrive after the next overnight refresh.</div>';
  const m = storeMonth(d, s);
  let h = pageTop(NAMES[s], m ? `${monLabel(m.cur)} · numbers through ${dayLabel(m.c.through)}` : "");
  if (!m) return h + '<div class="panel empty">No figures for this store yet.</div>';
  h += newMonthNote(m.cur);
  const T = await storeTodo3(d, s);
  h += '<div class="grid2">' + bonusCard3(d, s, m) + `<div class="panel"><h2>Today's tasks ${ib("today_tasks")}<span class="r">${T.L.filter((x) => !x.done).length} to do</span></h2>${todoHtml(T.L)}<p class="muted" style="font-size:12.5px;margin:10px 0 0">Tasks from leadership are the ones Joshua or Preston assign in Vortex.</p></div></div>`;
  h += '<div class="grid2">' + standRows(d, s, "net", "net revenue") + standRows(d, s, "sales", "sales") + standRows(d, s, "new_loans", "loan volume") + standRows(d, s, "buys", "buy volume") + "</div>";
  if (isLead()) h += recentDays(d, s);
  h += `<div class="panel"><h2>Net revenue: this year against last year ${ib("trend")}</h2><div class="legend"><span>${dot(s)}This year</span><span><span class="dot" style="background:var(--faint)"></span>Last year</span></div><div id="c1"></div></div>`;
  return h;
};
function bonusCard3(d, s, m) {
  const A = (d.ops?.assoc || {})[s];
  let h = bonusCard(d, s, m).replace(/<\/div>\s*$/, "");
  const sellers = A ? A.people.filter((p) => !/manager/i.test(p.title)) : [];
  h += `<div class="payout"><div class="k" style="margin-bottom:6px">Salespeople — bonus building up ${ib("assoc_bonus")}${A ? `<span class="r faint" style="float:right;font-weight:400">retail profit through ${dayLabel(A.through)}</span>` : ""}</div>`;
  if (!A) h += '<div class="muted">Each salesperson\'s number shows here after tonight\'s refresh.</div>';
  else if (!sellers.length) h += '<div class="muted">No retail sales by associates yet this month.</div>';
  else {
    const el = Math.min(1, (+A.through.slice(8)) / daysIn(A.month));
    h += `<table class="stand"><tr><th class="l">Name</th><th>Retail profit</th><th>At 3%</th><th>At 5%</th><th>5% at this pace</th></tr>${sellers.map((p) => `<tr><td class="l">${esc(p.name)}</td><td>${$(p.gp)}</td><td>${$c(p.gp * BONUS.assoc.miss)}</td><td><b>${$c(p.gp * BONUS.assoc.hit)}</b></td><td>${$(p.gp / el * BONUS.assoc.hit)}</td></tr>`).join("")}</table>
      <div class="muted" style="font-size:12.5px;margin-top:6px">Paid only if the store reaches its goal: 3% of your own retail profit, 5% when every task goal is met too.</div>`;
  }
  return h + "</div></div>";
}

/* Tasks & audits: a list of tasks; each opens its own page with its own history */
const TASK_PAGES = { jewelry: "Daily jewelry count", guns: "Daily gun count", price: "Items to price", markdowns: "Markdowns", audit: "Monthly gun audit", layaways: "Layaways with no payment in 30 days", leadership: "Tasks from leadership" };
PAGES.tasks = async (args) => {
  if (!ST()) return leadTasks3(args);
  const s = ST(), d = await getData(), tab = args && args[0];
  if (tab === "today") { location.replace("#/tasks"); return ""; }
  if (!tab || !TASK_PAGES[tab]) {
    const T = await storeTodo3(d, s);
    return pageTop("Tasks & audits", `${NAMES[s]} ${ib("tasks")}`) + `<div class="panel">${todoHtml(T.L.filter((x) => /^#\/tasks/.test(x.go)))}</div>`;
  }
  const back = '<a href="#/tasks" class="btn sm">‹ All tasks</a>';
  let h = pageTop(TASK_PAGES[tab], `${NAMES[s]}`, back);
  if (tab === "jewelry" || tab === "guns") h += await countPage(d, s, tab, args[1]);
  if (tab === "price") h += priceTab((d.ops?.price || {})[s]);
  if (tab === "markdowns") h += await PAGES.markdowns_inner();
  if (tab === "audit" || tab === "leadership") { S._roster = d.roster; h += await tasksList(tab === "audit"); }
  if (tab === "layaways") h += layawayPage((d.ops?.layaway || {})[s]);
  return h;
};
async function countPage(d, s, kind, day) {
  const what = kind === "jewelry" ? "jewelry" : "guns", today = ymd();
  const list = (await entries("count", { from: addDays(today, -90) })).filter((e) => e.store === s && e.data.what === what).sort((a, b) => (b.date > a.date ? 1 : -1));
  S._counts = list;
  let h = "";
  if (day && day !== today) {
    const e = list.find((x) => x.date === day);
    h += e ? countView3(d, s, e) : `<div class="panel empty">No ${what === "jewelry" ? "jewelry" : "gun"} count on ${dayLabel(day)}.</div>`;
  } else {
    const e = list.find((x) => x.date === today);
    h += e ? countView3(d, s, e) : countForm3(d, what);
  }
  h += `<div class="panel"><h2>History<span class="r">close count against Bravo's own count that night</span></h2>${list.length ? `<table><tr><th>Day</th><th>Morning</th><th>Close</th><th>Bravo at close</th><th>Match</th><th class="l">By</th></tr>${list.map((e) => {
    const D = e.data, keys = Object.keys(D.counts || {}), am = sum(keys.map((k) => +D.counts[k].am || 0)), pm = sum(keys.map((k) => +D.counts[k].pm || 0)), R = reconOf(d, s, e);
    return `<tr class="go" data-go="#/tasks/${kind}/${e.date}"><td>${dayLabel(e.date)}${sampleTag(e)}</td><td>${num(am)}</td><td>${num(pm)}</td><td>${R ? num(sum(R.rows.map((r) => r.want))) : e.date === today ? '<span class="faint">tonight</span>' : '<span class="faint">—</span>'}</td>
      <td>${!R ? "" : !R.diff ? '<span class="pill ok">✓</span>' : `<span class="pill ${D.recon_note ? "warn" : "bad"}">${R.lines.join(", ")}</span>`}</td><td class="l">${esc(D.by || "")}</td></tr>`; }).join("")}</table>` : '<div class="empty">No counts yet.</div>'}</div>`;
  return h;
}
function countForm3(d, what) {
  const R = d.roster || [], rows = what === "jewelry" ? JEWEL.map((j) => [j, j]) : GUNS;
  return `<form class="panel" data-form="count2" data-what="${what}"><h2>${what === "jewelry" ? "Jewelry count" : "Gun count — guns for sale"} · ${dayLabel(ymd())} ${ib(what === "jewelry" ? "jewelry_count" : "gun_count")}</h2>
    <table class="count"><tr><th class="l">${what === "jewelry" ? "Case" : "Type"}</th><th>Morning</th><th>Close</th></tr>
    ${rows.map(([k, t]) => `<tr><td class="l">${t}</td><td><input class="in num" inputmode="numeric" name="am_${k}"></td><td><input class="in num" inputmode="numeric" name="pm_${k}"></td></tr>`).join("")}
    ${what === "jewelry" ? '<tr class="total"><td class="l">Total</td><td data-sum="am">0</td><td data-sum="pm">0</td></tr>' : ""}</table>
    <label class="f" style="margin-top:10px"><span>Note on any change during the day</span><input class="in" name="note" placeholder="Example: sold 2 rings"></label>
    ${signBlock("emp", "Counted by", "pin", R)}
    <div class="formerr"></div><button class="btn primary">Save ${what === "jewelry" ? "jewelry" : "gun"} count</button></form>`;
}
function countView3(d, s, e) {
  const D = e.data, keys = Object.keys(D.counts || {}), R = reconOf(d, s, e), byK = {}; (R ? R.rows : []).forEach((r) => byK[r.k] = r);
  let h = `<div class="panel"><h2>${D.what === "jewelry" ? "Jewelry" : "Gun"} count · ${dayLabel(e.date, true)}<span class="r">by ${esc(D.by || e.created_by)}</span></h2><table><tr><th class="l"></th><th>Morning</th><th>Close</th><th>Change</th><th>Bravo at close</th><th>Off by</th></tr>
    ${keys.map((k) => { const c = D.counts[k], df = (+c.pm || 0) - (+c.am || 0), r = byK[k]; return `<tr><td class="l">${k === "hg" ? "Handguns" : k === "lg" ? "Long guns" : k}</td><td>${num(c.am)}</td><td>${num(c.pm)}</td><td>${df ? `<span class="pill warn">${df > 0 ? "+" : ""}${df}</span>` : "—"}</td><td>${r ? num(r.want) : '<span class="faint">—</span>'}</td><td>${!r ? "" : r.diff ? `<span class="pill bad">${r.diff > 0 ? "+" : ""}${r.diff}</span>` : '<span class="pill ok">✓</span>'}</td></tr>`; }).join("")}</table>
    ${D.note ? `<p class="muted">Note: ${esc(D.note)}</p>` : ""}
    ${!R ? `<p class="muted" style="font-size:13px">Bravo's count for this night comes in the next morning.</p>` : ""}`;
  if (R && R.diff) {
    if (D.recon_note) h += `<div class="msg info" style="margin-top:10px">Explained by ${esc(D.recon_note.by)}: ${esc(D.recon_note.text)}</div>`;
    else if (ST() && !isLead()) h += `<form data-form="recon" data-id="${e.id}" style="margin-top:12px"><div class="msg err">The close count doesn't match Bravo. Recount the case${D.what === "jewelry" ? "" : " or rack"}, then say what you found.</div>
      <label class="f"><span>What happened</span><input class="in" name="text" required placeholder="Example: ring was in the repair envelope, now back in case"></label>${signBlock("emp", "Checked by", "pin", d.roster || [])}<div class="formerr"></div><button class="btn primary">Save</button></form>`;
    else h += '<div class="msg err" style="margin-top:10px">Not explained yet by the store.</div>';
  }
  return h + "</div>";
}
function layawayPage(L) {
  if (!L) return '<div class="panel empty">No layaway list from Bravo yet.</div>';
  if (!L.n) return `<div class="panel empty">Every layaway has a payment in the last 30 days. ✓</div>`;
  return `<div class="panel"><h2>No payment in 30 days <span class="pill warn">${L.n}</span><span class="r">of ${L.active} open layaways · Bravo ${dayLabel(L.as_of)}</span></h2>
    <table><tr><th class="l">Customer</th><th>Layaway</th><th>Last payment</th><th>Days</th><th>Amount</th></tr>${L.late.map((r) => `<tr><td class="l"><b>${esc(r.who)}</b></td><td>${esc(r.no)}</td><td>${r.last ? dayLabel(r.last) : "none"}</td><td><span class="pill ${r.days > 60 ? "bad" : "warn"}">${r.days}</span></td><td>${$c(r.amt)}</td></tr>`).join("")}
    <tr class="total"><td class="l">Total</td><td></td><td></td><td></td><td>${$c(L.amt)}</td></tr></table></div>`;
}

/* Returns: photo of the Bravo return receipt + photo of the item; Vortex reads the receipt */
PAGES.returns = async () => {
  const s = ST(), today = ymd(), year = today.slice(0, 4), mo = today.slice(0, 7);
  const list = await entries("return", { from: year + "-01-01" });
  S._entries = list; S._photos = []; S._rphotos = { receipt: [], item: [] };
  const d = s ? await getData() : null; S._roster = d && d.roster;
  const $r = (L) => $c(sum(L.map((e) => +e.data.refund || 0)));
  const mtd = list.filter((e) => e.date.slice(0, 7) === mo);
  const bad = (L) => L.filter((e) => /VIOLATION|REVIEW/.test(policyOf(e))).length;
  let h = pageTop("Returns", (s ? NAMES[s] : "All stores") + " " + ib("returns"), s && !isLead() ? '<button class="btn primary" data-act="newret3">+ New return</button>' : s ? '<button class="btn primary" data-act="newret3">+ New return</button>' : "");
  h += `<div class="tiles"><div class="tile"><div class="k">Returns this month</div><div class="v">${mtd.length}</div><div class="d">${$r(mtd)} refunded</div></div>
    <div class="tile"><div class="k">Returns this year</div><div class="v">${list.length}</div><div class="d">${$r(list)} refunded</div></div>
    <div class="tile"><div class="k">Cash refunds this month</div><div class="v">${$c(sum(mtd.filter((e) => /cash/i.test(e.data.method || "")).map((e) => +e.data.refund || 0)))}</div></div>
    <div class="tile"><div class="k">Policy problems</div><div class="v ${bad(mtd) ? "down" : ""}">${bad(mtd)}</div><div class="d">this month · ${bad(list)} this year</div></div></div>`;
  if (!s) {
    h += `<div class="panel"><h2>By store</h2><table><tr><th>Store</th><th>This month</th><th>$ this month</th><th>This year</th><th>$ this year</th><th>Policy problems this year</th></tr>${STORES.map((x) => { const L = list.filter((e) => e.store === x), M2 = L.filter((e) => e.date.slice(0, 7) === mo);
      return `<tr class="go" data-store="${x}" data-goto="#/returns"><td>${dot(x)}${NAMES[x]}</td><td>${M2.length}</td><td>${$r(M2)}</td><td>${L.length}</td><td>${$r(L)}</td><td>${bad(L) ? `<span class="pill bad">${bad(L)}</span>` : "0"}</td></tr>`; }).join("")}
      <tr class="total"><td>Company</td><td>${mtd.length}</td><td>${$r(mtd)}</td><td>${list.length}</td><td>${$r(list)}</td><td>${bad(list)}</td></tr></table></div>`;
    return h;
  }
  h += '<div id="retform"></div>';
  h += `<div class="panel"><h2>This month</h2>${mtd.length ? `<table><tr><th>Day</th><th class="l">Item</th><th>Refund</th><th>How</th><th class="l">Why</th><th>Policy</th><th>By</th></tr>
    ${mtd.map((e) => `<tr class="go" data-entry="${list.indexOf(e)}"><td>${dayLabel(e.date)}${sampleTag(e)}</td><td class="l">${e.status === "reading" ? '<span class="pill blue">Reading the receipt…</span>' : `<b>${esc(e.data.description || "—")}</b><br><span class="muted">${esc(e.data.item_no || "")}</span>`}</td><td>${$c(e.data.refund)}</td><td>${esc(e.data.method || "")}</td><td class="l">${esc(e.data.reason || "")}</td><td>${policyPill(e)}</td><td>${esc(e.data.employee || e.created_by)}</td></tr>`).join("")}</table>` : '<div class="empty">No returns this month.</div>'}</div>`;
  return h;
};
function returnForm3(R) {
  return `<form class="panel" data-form="ret3"><h2>New return ${ib("returns")}</h2>
    <p class="muted" style="margin-top:-4px">Do the return in Bravo first and print the receipt. Write the reason on it if Bravo didn't.</p>
    <div class="frow"><label class="f"><span>1. Photo of the Bravo return receipt ${ib("receipt_photo")}</span><input type="file" accept="image/*" capture="environment" data-act="rphoto" data-k="receipt"></label>
    <label class="f"><span>2. Photo of the item</span><input type="file" accept="image/*" capture="environment" data-act="rphoto" data-k="item"></label></div>
    <div class="thumbs" id="thumbs"></div>
    <div class="frow"><label class="f"><span>Refunded as</span><select class="in" name="method" required><option></option><option>Cash</option><option>Store credit</option><option>Gift card</option><option>Card</option></select></label>
    <label class="f"><span>Where the item goes ${ib("condition")}</span><select class="in" name="condition" required><option></option><option>Back to stock</option><option>To vendor</option><option>Damaged — write off</option></select></label></div>
    <label class="f"><span>Notes (optional)</span><input class="in" name="notes" placeholder="Anything not on the receipt"></label>
    ${signBlock("emp", "Handled by", "pin", R)}
    <p class="muted" style="font-size:13px">Vortex reads the item, amount, dates and reason off the receipt within about 10 minutes.</p>
    <div class="formerr"></div><div class="btns"><button class="btn primary big">Save return</button><button type="button" class="btn" data-act="cancelform">Cancel</button></div></form>`;
}

/* Goals: leadership sets them; stores see progress and fill in the few that can't be counted automatically */
const GOAL3 = [["sales", "Sales", "$", "auto"], ["ebay", "eBay units sold", "#", "auto"], ["fb", "Facebook Marketplace units sold", "#", "type"], ["price", "Price list down to", "≤", "auto"], ["pull", "Pull list (loans 75+ days) down to", "≤", "auto"], ["reviews", "Google reviews", "#", "type"], ["other", "Other", "", "tick"]];
function goal3Progress(d, s, g, wk, E) {
  if (g.type === "pull") { const L = (d.ops?.loans75 || {})[s]; const n = L ? L.n : null; return { p: n != null ? (n <= (+g.target || 0) ? 1 : 0) : null, show: n != null ? `${n} on the list` : "—" }; }
  if (g.type === "fb") return { p: g.target ? (+g.actual || 0) / g.target : null, show: num(+g.actual || 0) };
  return goalProgress(d, s, g, wk, E);
}
PAGES.goals = async (args) => {
  const s = ST(), wk = weekStart();
  const list = await entries("goal", { from: addDays(wk, -56) });
  S._entries = list;
  if (!s) return storeGoalsLead3(list, wk, args);
  const d = await getData(), E = ((await api("/api/ebay?store=" + s).catch(() => ({ stores: {} }))).stores || {})[s];
  const cur = list.find((g) => g.data.week === wk && g.data.v >= 2);
  let h = pageTop("Goals", `${NAMES[s]} · week of ${dayLabel(wk)} ${ib("goals")}`);
  if (isLead()) h += `<div class="msg info">Set this store's goals from Store goals (company view).</div>`;
  if (!cur) h += '<div class="panel empty">Leadership hasn\'t set this week\'s goals yet.</div>';
  else h += `<form class="panel" data-form="goal2" data-id="${cur.id}"><h2>This week ${sampleTag(cur)}<span class="r">set by leadership</span></h2><table><tr><th class="l">Goal</th><th>Target</th><th>So far</th><th class="l" style="width:25%">Progress</th></tr>
      ${cur.data.goals.map((g, i) => { const P = goal3Progress(d, s, g, wk, E), G = GOAL3.find((t) => t[0] === g.type) || [];
        return `<tr><td class="l">${esc(g.text || G[1])}</td><td>${g.type === "sales" ? $(g.target) : g.type === "other" ? "" : num(g.target)}</td>
        <td>${g.type === "reviews" || g.type === "fb" ? `<input class="in num" style="width:80px" name="actual${i}" value="${+g.actual || 0}" inputmode="numeric">` : g.type === "other" ? `<input type="checkbox" name="done${i}" ${g.done ? "checked" : ""}>` : P.show}</td>
        <td class="l">${P.p != null ? `<div class="bar"><i style="width:${Math.min(100, P.p * 100).toFixed(0)}%;background:var(--${P.p >= 1 ? "good" : "gold"})"></i></div>` : ""}</td></tr>`; }).join("")}</table>
      <p class="muted" style="font-size:13px">Sales, eBay units, the price list and the pull list count themselves. Type Facebook units and reviews, and tick the others when done.</p>
      <div class="formerr"></div><button class="btn sm" style="margin-top:10px">Save</button></form>`;
  const past = list.filter((g) => g !== cur && g.data.v >= 2).sort((a, b) => (b.data.week > a.data.week ? 1 : -1));
  if (past.length) h += `<div class="panel"><h2>Past weeks</h2><table><tr><th>Week of</th><th class="l">Goals</th></tr>${past.map((e) => `<tr><td>${dayLabel(e.data.week)}</td><td class="l">${e.data.goals.map((g) => { const P = goal3Progress(d, s, g, e.data.week, null); return `${esc(g.text)}: ${P.show}${g.target ? " of " + (g.type === "sales" ? $(g.target) : num(g.target)) : ""}`; }).join("<br>")}</td></tr>`).join("")}</table></div>`;
  return h;
};
async function storeGoalsLead3(list, wk, args) {
  const d = await getData(), M = monthsOf(d), cur = curMonth(M), T = (d.store?.targets || {})[cur] || {};
  const pick = args && args[0] && STORES.includes(args[0]) ? args[0] : null;
  let h = pageTop("Store goals", `Bonus goals for ${monLabel(cur)} and each store's goals for the week of ${dayLabel(wk)} ${ib("goals")}`);
  h += `<div class="panel"><table><tr><th>Store</th><th>Net revenue</th><th>Bonus goal</th><th class="l" style="width:14%">Progress</th><th class="l">This week's goals</th><th></th></tr>
    ${STORES.map((s) => { const c = (M[cur] || {})[s], g = T[s], p = c && g ? c.net / g : null, e = list.find((x) => x.store === s && x.data.week === wk);
      return `<tr><td>${dot(s)}<b>${NAMES[s]}</b></td><td>${c ? $(c.net) : "—"}</td><td>${g ? $(g) : "—"}</td><td class="l"><div class="bar"><i style="width:${Math.min(100, (p || 0) * 100).toFixed(0)}%;background:var(--${p >= 1 ? "good" : "gold"})"></i></div><span class="faint" style="font-size:12px">${pct(p)}</span></td>
        <td class="l">${e ? e.data.goals.map((x) => esc(x.text || x.type) + (x.target ? ` <span class="muted">(${x.type === "sales" ? $(x.target) : num(x.target)})</span>` : "")).join("<br>") + sampleTag(e) : '<span class="pill warn">Not set</span>'}</td>
        <td><a class="btn sm ${e ? "" : "gold"}" href="#/goals/${s}">${e ? "Change" : "Set goals"}</a></td></tr>`; }).join("")}</table></div>`;
  if (pick) {
    const e = list.find((x) => x.store === pick && x.data.week === wk), last = list.filter((x) => x.store === pick && x.data.week < wk).sort((a, b) => (b.data.week > a.data.week ? 1 : -1))[0];
    const base = (e || last || { data: { goals: [] } }).data.goals;
    const val = (t) => base.find((g) => g.type === t);
    const others = base.filter((g) => g.type === "other");
    h += `<form class="panel" data-form="goal3" data-st="${pick}" ${e ? `data-id="${e.id}"` : ""}><h2>${NAMES[pick]} — goals for the week of ${dayLabel(wk)}<span class="r">${e ? "already set; saving replaces them" : last ? "filled in from last week" : ""}</span></h2>
      <table><tr><th class="l">Goal</th><th class="l">Target</th></tr>${GOAL3.filter((g) => g[0] !== "other").map(([k, t, u]) => `<tr><td class="l">${t}</td><td class="l"><input class="in num" style="width:130px" name="g_${k}" inputmode="numeric" value="${val(k) ? val(k).target : ""}" placeholder="${u === "$" ? "15000" : u === "≤" ? "0" : "5"}"> <span class="muted" style="font-size:12px">${u === "≤" ? "blank = skip" : ""}</span></td></tr>`).join("")}
      ${[0, 1, 2].map((i) => `<tr><td class="l">Other</td><td class="l"><input class="in" name="o${i}" value="${esc((others[i] || {}).text || "")}" placeholder="Example: train Stephanie"></td></tr>`).join("")}</table>
      <div class="formerr"></div><div class="btns" style="margin-top:10px"><button class="btn primary">Save goals</button><a class="btn" href="#/goals">Cancel</a></div></form>`;
  }
  return h;
}

/* Supplies: as many Amazon links as needed */
const _suppliesR2 = PAGES.supplies;
PAGES.supplies = async () => {
  let h = await _suppliesR2();
  if (!ST()) return h;
  S._olines = S._olines || 3;
  const row = (i) => `<div class="frow3"><label class="f"><span>Amazon link</span><input class="in" name="ou${i}" placeholder="https://www.amazon.com/dp/…"></label><label class="f"><span>What it is</span><input class="in" name="on${i}"></label><label class="f"><span>Price each</span><input class="in num" name="op${i}" inputmode="decimal"></label><label class="f"><span>Qty</span><input class="in num" name="oq${i}" inputmode="numeric"></label></div>`;
  const start = h.indexOf('<div class="frow3"><label class="f"><span>Amazon link'), end = h.indexOf('<div class="msg info" id="suptotal">');
  if (start > 0 && end > start) h = h.slice(0, start) + `<div id="olines">${Array.from({ length: S._olines }, (_, i) => row(i)).join("")}</div><button type="button" class="btn sm" data-act="addline" style="margin:4px 0 12px">+ Add another Amazon link</button>` + h.slice(end);
  return h;
};

/* Scoreboard: every ranking sorted best to worst by the number it shows */
PAGES.scoreboard = async () => {
  const d = await getData(), sb = d.scoreboard || { rows: {} }, s = ST();
  if (!s) return leadScoreboard(d);
  const metrics = [
    ["Net revenue vs same month last year", "growth", 1, (r) => `${pctS(r.growth)} <span class="muted">${sgn(r.net_d)}</span>`, "growth"],
    ["Sales vs last year", "sales_g", 1, (r) => `${pctS(r.sales_g)} <span class="muted">${sgn(r.sales_d)}</span>`, "sb_sales"],
    ["Pawn service charges vs last year", "psc_g", 1, (r) => `${pctS(r.psc_g)} <span class="muted">${sgn(r.psc_d)}</span>`, "sb_psc"],
    ["Average discount this year (lowest is best)", "disc_pct_year", -1, (r) => `${pct(r.disc_pct_year, 1)} <span class="muted">${$(r.disc_ytd)} total</span>`, "sb_disc"],
    ["Intake margin (7 days)", "intake_margin", 1, (r) => pct(r.intake_margin, 1), "intake_margin"],
    ["Sold margin (7 days)", "sold_margin", 1, (r) => pct(r.sold_margin, 1), "sold_margin"]];
  let h = pageTop("Scoreboard", `${sb.month ? monLabel(sb.month) + ", at this month's pace" : ""} ${ib("scoreboard")}`);
  h += '<div class="grid2">' + metrics.map(([t, k, dir, f, hk]) => {
    const rk = STORES.filter((x) => sb.rows[x] && sb.rows[x][k] != null).sort((a, b) => dir * (sb.rows[b][k] - sb.rows[a][k]));
    return `<div class="panel"><h2>${t} ${ib(hk)}</h2>${rk.length ? `<table>${rk.map((x, i) => `<tr class="${x === s ? "me" : ""}"><td>${rank(i)} ${dot(x)}${NAMES[x]}${x === s ? " <b>(you)</b>" : ""}</td><td><b>${f(sb.rows[x])}</b></td></tr>`).join("")}</table>` : '<div class="empty">Not enough data yet.</div>'}</div>`; }).join("") + "</div>";
  return h;
};

/* ══════════════════════ LEADERSHIP ══════════════════════ */

function leadScoreboard(d) {
  const M = d.money.months, sb = d.scoreboard || { rows: {} }, cur = curMonth(M);
  const P = {}; ["net", "sales", "pawn_income"].forEach((k) => { P[k] = {}; STORES.forEach((s) => P[k][s] = periods(M, s, k)); });
  const panel = (title, hk, rows, fmt, dir) => { const rk = STORES.filter((s) => rows[s] != null).sort((a, b) => (dir || 1) * (rows[b] - rows[a]));
    return `<div class="panel"><h2>${title} ${hk ? ib(hk) : ""}</h2>${rk.length ? `<table>${rk.map((s, i) => `<tr class="go" data-store="${s}"><td>${rank(i)} ${dot(s)}${NAMES[s]}</td><td><b>${fmt(s)}</b></td></tr>`).join("")}</table>` : '<div class="empty">Not enough data yet.</div>'}</div>`; };
  const v = (k, f) => { const o = {}; STORES.forEach((s) => { const p = P[k][s]; o[s] = p ? f(p) : null; }); return o; };
  const lf = (P.net[STORES[0]] || {}).lf;
  let h = pageTop("Scoreboard", `${monLabel(cur)} month to date · year to date and last 12 months through ${lf ? monLabel(lf) : "—"} ${ib("scoreboard")}`);
  const fam = [["Net revenue", "net"], ["Sales", "sales"], ["Pawn service charges", "pawn_income"]];
  fam.forEach(([t, k]) => {
    h += `<h3 style="margin:18px 0 8px">${t}</h3><div class="grid3">`;
    h += panel(`${t} month to date`, "", v(k, (p) => p.mtd), (s) => `${$(P[k][s].mtd)} <span class="muted">${pctS(gr(P[k][s].pace, P[k][s].ly))} vs LY</span>`);
    h += panel(`Year to date vs last year`, "", v(k, (p) => gr(p.ytd, p.ytdP)), (s) => `${pctS(gr(P[k][s].ytd, P[k][s].ytdP))} <span class="muted">${$k(P[k][s].ytd)}</span>`);
    h += panel(`Last 12 months vs prior 12`, "", v(k, (p) => gr(p.ttm, p.ttmP)), (s) => `${pctS(gr(P[k][s].ttm, P[k][s].ttmP))} <span class="muted">${$k(P[k][s].ttm)}</span>`);
    h += "</div>";
  });
  const R = (k) => { const o = {}; STORES.forEach((s) => o[s] = (sb.rows[s] || {})[k]); return o; };
  h += `<h3 style="margin:18px 0 8px">Discounts and margins</h3><div class="grid3">`;
  h += panel("Average discount this year (lowest is best)", "sb_disc", R("disc_pct_year"), (s) => `${pct(sb.rows[s].disc_pct_year, 1)} <span class="muted">${$(sb.rows[s].disc_ytd)}</span>`, -1);
  h += panel("Intake margin (7 days)", "intake_margin", R("intake_margin"), (s) => pct(sb.rows[s].intake_margin, 1));
  h += panel("Sold margin (7 days)", "sold_margin", R("sold_margin"), (s) => pct(sb.rows[s].sold_margin, 1));
  return h + "</div>";
}

async function leadDashboard3() {
  const d = await getData();
  if (d.empty) return pageTop("KPI dashboard") + '<div class="panel empty">Numbers arrive after the next overnight refresh.</div>';
  const M = d.money.months, cur = curMonth(M), C = M[cur], T = (d.store.targets || {})[cur] || {}, st = STORES.filter((s) => C[s]);
  const through = st.map((s) => C[s].through).sort()[0], full = st.every((s) => C[s].full), dim = daysIn(cur), el = (full ? dim : +through.slice(8)) / dim;
  const tot = (m, k) => { const o = M[m]; if (!o) return null; let t = 0, any = false; STORES.forEach((s) => { if (o[s] && o[s][k] != null) { t += o[s][k]; any = true; } }); return any ? t : null; };
  const ly = addMonths(cur, -12), prev = addMonths(cur, -1);
  const gp = (o) => o && o.sales ? o.sales_profit / o.sales : null;
  const turn = (o) => o && o.cogs != null && o.inv_start != null && (o.inv_start + o.inv_cost) ? (o.cogs / ((o.inv_start + o.inv_cost) / 2)) * (365 / (o.full ? daysIn(cur) : +o.through.slice(8))) : null;
  const comp = {}; ["net", "sales", "sales_profit", "pawn_income", "new_loans", "new_loans_n", "buys", "buys_n", "loan_bal", "inv_cost", "inv_start", "cogs", "lay_bal"].forEach((k) => comp[k] = tot(cur, k));
  comp.full = full; comp.through = through;
  const SC = d.ops?.scrap || {}, scrapN = sum(STORES.map((s) => (SC[s] || {}).n)), scrapC = sum(STORES.map((s) => (SC[s] || {}).cost)), gold = (d.ops?.gold || {})[cur];
  const LAY = d.ops?.layaway || {}, layN = sum(STORES.map((s) => (LAY[s] || {}).n));
  // company YTD / TTM
  const cp = (k) => { const o = { ytd: 0, ytdP: 0, ttm: 0, ttmP: 0, ok: true }; STORES.forEach((s) => { const p = periods(M, s, k); if (!p || p.ytd == null) { o.ok = false; return; } o.ytd += p.ytd; o.ytdP += p.ytdP || 0; o.ttm += p.ttm; o.ttmP += p.ttmP || 0; o.lf = p.lf; }); return o; };
  const NR = cp("net");
  const net = comp.net, goal = sum(st.map((s) => T[s]));
  const tile = (k, v, dd, h) => `<div class="tile"><div class="k">${k} ${h ? ib(h) : ""}</div><div class="v">${v}</div>${dd ? `<div class="d">${dd}</div>` : ""}</div>`;
  let h = pageTop("KPI dashboard", `${monLabel(cur)} · numbers through ${dayLabel(through)} ${ib("company")}`) + newMonthNote(cur);
  h += `<div class="tiles">
    ${tile(full ? "Net revenue" : "Net revenue so far", $(net), `${pct(net / goal)} of ${$(goal)} goal · ${chg(net / el, tot(ly, "net"))} vs LY`)}
    ${NR.ok ? tile("Net revenue year to date", $k(NR.ytd), `${chg(NR.ytd, NR.ytdP)} vs last year · through ${monLabel(NR.lf)}`) : ""}
    ${NR.ok ? tile("Net revenue last 12 months", $k(NR.ttm), `${chg(NR.ttm, NR.ttmP)} vs prior 12`) : ""}
    ${tile("Loan volume", $k(comp.new_loans), `${num(comp.new_loans_n)} loans · ${chg(comp.new_loans / el, tot(ly, "new_loans"))} vs LY`)}
    ${tile("Buy volume", $k(comp.buys), `${num(comp.buys_n)} buys · ${chg(comp.buys / el, tot(ly, "buys"))} vs LY`)}
    ${tile("Pawn service charges", $k(comp.pawn_income), `${chg(comp.pawn_income / el, tot(ly, "pawn_income"))} vs LY`)}
    ${tile("Gross profit %", pct(gp(comp), 1), `on ${$k(comp.sales)} sales`, "gp_pct")}
    ${tile("Inventory turn", turn(comp) != null ? turn(comp).toFixed(1) + "×" : "—", "a year, at this month's pace", "turn")}
    ${tile("Loans out", $k(comp.loan_bal), "")}
    ${tile("Layaway balance", $k(comp.lay_bal), layN ? `${layN} with no payment in 30 days` : "")}
    ${tile("Inventory at cost", $k(comp.inv_cost), "")}
    ${tile("Scrap on hand", $k(scrapC), `${num(scrapN)} items tagged scrap${gold ? ` · ${$k(gold.usd)} settled this month` : ""}`, "scrap")}
  </div>`;
  const cell = (s, k, which) => { const p = periods(M, s, k); if (!p) return '<td>—</td>'; return which === "lm" ? `<td>${dcell(p.pace, p.lm)}</td>` : which === "ly" ? `<td>${dcell(p.pace, p.ly)}</td>` : which === "ytd" ? `<td>${p.ytd != null ? $k(p.ytd) : "—"}<br>${dcell(p.ytd, p.ytdP)}</td>` : `<td>${p.ttm != null ? $k(p.ttm) : "—"}<br>${dcell(p.ttm, p.ttmP)}</td>`; };
  h += `<div class="panel"><h2>Stores against goal<span class="r">pace = month-end at this rate · click a store to open its Vortex</span></h2><table>
    <tr><th>Store</th><th>Net revenue</th><th>Goal</th><th class="l" style="width:12%">Progress</th><th>Pace</th><th>vs last month</th><th>vs last year</th><th>Year to date</th><th>Last 12 months</th></tr>
    ${st.sort((a, b) => C[b].net / (T[b] || 1) - C[a].net / (T[a] || 1)).map((s) => { const c = C[s], g = T[s], p = g ? c.net / g : null, ok = p != null && p >= el;
      return `<tr class="go" data-store="${s}"><td>${dot(s)}<b>${NAMES[s]}</b></td><td>${$(c.net)}</td><td>${g ? $(g) : "—"}</td>
        <td class="l"><div class="bar"><i style="width:${Math.min(100, (p || 0) * 100).toFixed(0)}%;background:var(--${ok ? "good" : "bad"})"></i></div><span class="faint" style="font-size:12px">${pct(p)}</span></td>
        <td>${$(c.net / el)}</td>${cell(s, "net", "lm")}${cell(s, "net", "ly")}${cell(s, "net", "ytd")}${cell(s, "net", "ttm")}</tr>`; }).join("")}
    <tr class="total"><td>Company</td><td>${$(net)}</td><td>${$(goal)}</td><td class="l"><span class="faint" style="font-size:12px">${pct(net / goal)}</span></td><td>${$(net / el)}</td><td>${dcell(net / el, tot(prev, "net"))}</td><td>${dcell(net / el, tot(ly, "net"))}</td><td>${NR.ok ? `${$k(NR.ytd)}<br>${dcell(NR.ytd, NR.ytdP)}` : "—"}</td><td>${NR.ok ? `${$k(NR.ttm)}<br>${dcell(NR.ttm, NR.ttmP)}` : "—"}</td></tr></table></div>`;
  // operations: year to date and last 12 months first, then this month
  const ops = [["new_loans", "Loan volume"], ["buys", "Buy volume"], ["pawn_income", "Pawn service charges"], ["sales", "Sales"]];
  h += `<div class="panel"><h2>Operations by store — year to date and last 12 months ${ib("ops_kpis")}<span class="r">through ${NR.lf ? monLabel(NR.lf) : "—"} · change vs the year before</span></h2><table>
    <tr><th>Store</th>${ops.map(([, t]) => `<th>${t}<br><span class="faint" style="font-weight:400">YTD</span></th><th><br><span class="faint" style="font-weight:400">Last 12 mo</span></th>`).join("")}</tr>
    ${st.map((s) => `<tr class="go" data-store="${s}"><td>${dot(s)}<b>${NAMES[s]}</b></td>${ops.map(([k]) => cell(s, k, "ytd") + cell(s, k, "ttm")).join("")}</tr>`).join("")}
    <tr class="total"><td>Company</td>${ops.map(([k]) => { const o = cp(k); return o.ok ? `<td>${$k(o.ytd)}<br>${dcell(o.ytd, o.ytdP)}</td><td>${$k(o.ttm)}<br>${dcell(o.ttm, o.ttmP)}</td>` : "<td>—</td><td>—</td>"; }).join("")}</tr></table></div>`;
  const yo = (s, k) => chg(C[s][k] / el, ((M[ly] || {})[s] || {})[k]);
  h += `<div class="panel"><h2>Operations by store — ${monLabel(cur)}</h2><table>
    <tr><th>Store</th><th>Loan volume</th><th>vs LY</th><th>Buy volume</th><th>vs LY</th><th>PSC</th><th>vs LY</th><th>GP %</th><th>Turn</th><th>Loans out</th><th>Layaways</th><th>Inventory</th><th>Scrap on hand</th></tr>
    ${st.map((s) => { const c = C[s], sc = SC[s]; return `<tr class="go" data-store="${s}"><td>${dot(s)}<b>${NAMES[s]}</b></td><td>${c.new_loans != null ? $(c.new_loans) : "—"}</td><td>${yo(s, "new_loans")}</td><td>${c.buys != null ? $(c.buys) : "—"}</td><td>${yo(s, "buys")}</td><td>${c.pawn_income != null ? $(c.pawn_income) : "—"}</td><td>${yo(s, "pawn_income")}</td><td>${pct(gp(c), 1)}</td><td>${turn(c) != null ? turn(c).toFixed(1) + "×" : "—"}</td><td>${$k(c.loan_bal)}</td><td>${$k(c.lay_bal)}</td><td>${$k(c.inv_cost)}</td><td>${sc ? `${$k(sc.cost)} <span class="faint">· ${num(sc.n)}</span>` : "—"}</td></tr>`; }).join("")}
    <tr class="total"><td>Company</td><td>${$(comp.new_loans)}</td><td>${chg(comp.new_loans / el, tot(ly, "new_loans"))}</td><td>${$(comp.buys)}</td><td>${chg(comp.buys / el, tot(ly, "buys"))}</td><td>${$(comp.pawn_income)}</td><td>${chg(comp.pawn_income / el, tot(ly, "pawn_income"))}</td><td>${pct(gp(comp), 1)}</td><td>${turn(comp) != null ? turn(comp).toFixed(1) + "×" : "—"}</td><td>${$k(comp.loan_bal)}</td><td>${$k(comp.lay_bal)}</td><td>${$k(comp.inv_cost)}</td><td>${$k(scrapC)} <span class="faint">· ${num(scrapN)}</span></td></tr></table>
    <p class="muted" style="font-size:13px;margin:10px 0 0">Scrap on hand = items tagged with a scrap category in Bravo tonight (cost), building through the month until the bucket goes to the refiner.</p></div>`;
  h += `<div class="panel"><h2>Net revenue by month</h2><div class="legend">${STORES.map((s) => `<span>${dot(s)}${NAMES[s]}</span>`).join("")}</div><div id="c2"></div></div>`;
  return h;
}

/* Tasks & audits (leadership): status grid with count reconciliation */
async function leadTasks3(args) {
  const d = await getData(), today = ymd();
  const [counts, mdSheets, tasks] = await Promise.all([api("/api/entries?kind=count&from=" + addDays(today, -10)), api("/api/entries?kind=markdown&from=" + addDays(today, -60)), api("/api/entries?kind=task&from=" + addDays(today, -120))]);
  const mk = d.store?.todo?.markdown || {}, price = d.ops?.price || {}, l75 = d.ops?.loans75 || {}, lay = d.ops?.layaway || {};
  const audit = tasks.entries.filter((e) => e.data.type === "gun_audit").sort((a, b) => (b.date > a.date ? 1 : -1))[0];
  const dow = new Date(today + "T12:00:00").getDay();
  const yes = (b, closedDay) => b ? '<span class="pill ok">✓</span>' : closedDay ? '<span class="faint">closed</span>' : '<span class="pill warn">Not yet</span>';
  const recon = (s, w) => { const L = counts.entries.filter((e) => e.store === s && e.data.what === w && e.date < today).sort((a, b) => (b.date > a.date ? 1 : -1)); for (const e of L) { const R = reconOf(d, s, e); if (R) return R.diff ? `<span class="pill ${e.data.recon_note ? "warn" : "bad"}" title="${dayLabel(e.date)}">${R.lines.join(", ")}</span>` : '<span class="pill ok">✓</span>'; } return '<span class="faint">—</span>'; };
  let h = pageTop("Tasks & audits", `Every store, ${dayLabel(today, true)} ${ib("lead_tasks")}`, '<button class="btn primary" data-act="newtask">+ New task</button>');
  h += `<div class="panel"><h2>Status by store<span class="r">click a store to open its Tasks & audits</span></h2><table>
    <tr><th>Store</th><th>Jewelry count today</th><th>Last jewelry vs Bravo</th><th>Gun count today</th><th>Last guns vs Bravo</th><th>Items to price</th><th>Markdowns left</th><th>Loans 75+ days</th><th>Layaways, no pay 30 days</th><th>Gun audit</th><th>Open tasks</th></tr>
    ${STORES.map((s) => { const closedDay = dow === 0 || (dow === 3 && s !== "WAY");
      const c = (w) => counts.entries.some((e) => e.store === s && e.date === today && e.data.what === w);
      const m = (mk.stores || {})[s], sh = mdSheets.entries.find((e) => e.store === s && e.date === (m && m.as_of)), left = m ? m.items.filter((r) => !((sh && sh.data.done) || {})[r.no]).length : null;
      const p = price[s], L = l75[s], ly = lay[s], open = tasks.entries.filter((e) => e.status !== "done" && (e.store === s || e.store === "ALL") && !(e.data.done || {})[s]).length;
      const ad = audit ? (audit.data.done || {})[s] : null;
      return `<tr class="go" data-store="${s}" data-goto="#/tasks"><td>${dot(s)}<b>${NAMES[s]}</b></td><td>${yes(c("jewelry"), closedDay)}</td><td>${recon(s, "jewelry")}</td><td>${yes(c("guns"), closedDay)}</td><td>${recon(s, "guns")}</td>
        <td>${p ? (p.items.length ? `<span class="pill ${p.items.length > 20 ? "bad" : "warn"}">${p.items.length}</span>` : '<span class="pill ok">0</span>') : "—"}</td>
        <td>${left == null ? "—" : left ? `<span class="pill warn">${left}</span>` : '<span class="pill ok">0</span>'}</td>
        <td>${L ? (L.n ? `<span class="pill bad">${L.n} · ${$(L.amt)}</span>` : '<span class="pill ok">0</span>') : "—"}</td>
        <td>${ly ? (ly.n ? `<span class="pill warn">${ly.n} · ${$(ly.amt)}</span>` : '<span class="pill ok">0</span>') : "—"}</td>
        <td>${audit ? (ad ? `<span class="pill ok">✓${ad.result ? ` ${ad.result.errors}/${ad.result.checked} errors` : ""}</span>` : `<span class="pill ${audit.data.due && audit.data.due < today ? "bad" : "warn"}">Open</span>`) : "—"}</td>
        <td>${open ? `<span class="pill warn">${open}</span>` : "0"}</td></tr>`; }).join("")}</table>
    <p class="muted" style="font-size:13px;margin:10px 0 0">"vs Bravo" compares the store's close count with Bravo's own count that night (jewelry cases; guns in inventory). Red = off and not explained yet; yellow = the store explained it.</p></div>`;
  S._noTop = true;
  try { h += await _leadTasks(args); } finally { S._noTop = false; }
  return h;
}

/* Reports: organized by what they're for; reports now shown live in Vortex are marked */
const REPORT_GROUPS = [
  ["Money and performance", { "ceo-briefs": 0, "company-performance": 0, "store-performance": "#/home", "employee-performance": 0, "bonus-goals": "#/goals", "timekeeping-summary": 0, "daily-funds-reconcilation": 0 }],
  ["Loans, layaways and inventory", { "loan-review": 0, "first-payment-default": 0, "layaway-review": 0, "aged-inventory-review": 0, "scrap-rankings": 0, "pawn-walks": 0, "sold-review": "#/home", "discount-review": "#/home", "ffl-transfer-performance": 0 }],
  ["Customers and reputation", { "google-reviews": 0, "chekkit-messages-missed": 0, "voicemails-calls-missed": 0, "new-customers": 0, "mobilepawn-participation": 0 }],
  ["Marketing", { "website": 0, "email-campiagns": 0, "social-media": 0, "blog-posts": 0, "ai-marketing": 0, "chekkit-updates": 0, "vp-studio-queue": 0, "deal-of-the-week": 0 }],
  ["Now live in Vortex (kept for history)", { "items-to-price": "#/tasks/price", "items-to-markdown": "#/tasks/markdowns", "jewlery-counts": "#/tasks", "monthly-gun-audit": "#/tasks", "weekly-returns-summary": "#/returns", "ebay-performance": "#/ebay" }],
  ["Other", {}]];
PAGES.reports = async () => {
  if (!isLead()) return pageTop("Reports") + '<div class="panel empty">Leadership only.</div>';
  if (!S.lib) S.lib = await api("/api/library");
  const L = S.lib, q = S.q.trim().toLowerCase(), groups = [], placed = {};
  REPORT_GROUPS.forEach(([, m]) => Object.keys(m).forEach((c) => placed[c] = 1));
  REPORT_GROUPS.forEach(([gt, map]) => {
    const chans = gt === "Other" ? Object.keys(L).filter((c) => !placed[c]) : Object.keys(map).filter((c) => L[c]);
    const items = [];
    chans.forEach((ch) => { const by = {};
      L[ch].posts.forEach((p) => { if (q && (p.title + " " + p.text).toLowerCase().indexOf(q) < 0) return; (by[p.series] = by[p.series] || []).push(p); });
      Object.keys(by).forEach((k) => items.push({ id: ch + "|" + k, name: k, posts: by[k], live: map[ch] || null, ch })); });
    items.sort((x, y) => y.posts[0].ts - x.posts[0].ts);
    if (items.length) groups.push([gt, items]);
  });
  let h = pageTop("Reports", "The reports you and Preston still get, grouped by what they're for. Anything that now lives in Vortex is marked with a link.") + `<div class="btns" style="margin-bottom:14px"><input class="in" style="max-width:340px" type="search" placeholder="Search reports…" value="${esc(S.q)}" data-act="q"></div>`;
  const flat = [].concat(...groups.map((g) => g[1]));
  if (!flat.length) return h + '<div class="panel empty">Nothing found.</div>';
  const cur = flat.find((i) => i.id === S.libSel.id) || flat[0];
  let pi = cur.posts.findIndex((p) => p.ts === S.libSel.ts); if (pi < 0) pi = 0;
  S.libSel = { id: cur.id, ts: cur.posts[pi].ts, cur };
  const age = (ts) => { const n = Math.floor((Date.now() / 1000 - ts) / 86400); return n <= 0 ? "today" : n === 1 ? "yesterday" : n + " days ago"; };
  h += `<div class="lib"><div class="list">${groups.map(([t, items]) => `<h4>${t}</h4>` + items.map((i) => `<button data-act="lib" data-v="${esc(i.id)}" class="${i === cur ? "on" : ""}"><span class="t">${esc(i.name)}${i.live ? ' <span class="pill blue" style="font-size:10.5px">in Vortex</span>' : ""}</span><span class="m">${age(i.posts[0].ts)} · ${i.posts.length} report${i.posts.length > 1 ? "s" : ""}</span></button>`).join("")).join("")}</div>
    <div class="post">${cur.live ? `<div class="msg info" style="margin-bottom:12px">This now lives in Vortex: <a href="${cur.live}">open it</a>. The history below is the old Slack report.</div>` : ""}<div class="btns" style="margin-bottom:12px"><button class="btn sm" data-act="libp" data-v="${pi + 1}" ${pi < cur.posts.length - 1 ? "" : "disabled"}>‹ Earlier</button><select class="in" style="width:auto" data-act="libsel">${cur.posts.map((p, k) => `<option value="${k}" ${k === pi ? "selected" : ""}>${dayLabel(ymd(new Date(p.ts * 1000)))}</option>`).join("")}</select><button class="btn sm" data-act="libp" data-v="${pi - 1}" ${pi > 0 ? "" : "disabled"}>Later ›</button></div>
    <div class="body">${mrk(cur.posts[pi].text)}</div></div></div>`;
  return h;
};

/* ══════════════════════ events ══════════════════════ */
document.addEventListener("click", async (ev) => {
  const t = ev.target.closest("[data-act]"); if (!t) return;
  if (t.dataset.act === "newret3") { S._rphotos = { receipt: [], item: [] }; document.getElementById("retform").innerHTML = returnForm3(S._roster); }
  if (t.dataset.act === "addline") { const box = document.getElementById("olines"), i = S._olines++; box.insertAdjacentHTML("beforeend", `<div class="frow3"><label class="f"><span>Amazon link</span><input class="in" name="ou${i}" placeholder="https://www.amazon.com/dp/…"></label><label class="f"><span>What it is</span><input class="in" name="on${i}"></label><label class="f"><span>Price each</span><input class="in num" name="op${i}" inputmode="decimal"></label><label class="f"><span>Qty</span><input class="in num" name="oq${i}" inputmode="numeric"></label></div>`); }
});
document.addEventListener("change", async (ev) => {
  const t = ev.target; if (t.dataset.act !== "rphoto" || !t.files || !t.files[0]) return;
  const url = await shrink(t.files[0]); S._rphotos[t.dataset.k] = [url];
  if (typeof drawRet === "function") return drawRet();
  document.getElementById("thumbs").innerHTML = ["receipt", "item"].filter((k) => S._rphotos[k][0]).map((k) => `<div><img src="${S._rphotos[k][0]}" alt=""><div class="muted" style="font-size:12px;text-align:center">${k === "receipt" ? "Receipt" : "Item"}</div></div>`).join("");
}, true);
document.addEventListener("input", (ev) => {
  const g = ev.target.closest('form[data-form="supply2"]');
  if (!g) return;
  ev.stopImmediatePropagation();
  let t = 0; S._cat.forEach((c, i) => { t += (+g.elements["q" + i].value || 0) * (+c.price || 0); });
  for (let i = 0; i < (S._olines || 3); i++) if (g.elements["op" + i]) t += (+g.elements["op" + i].value || 0) * (+g.elements["oq" + i].value || 0);
  g.querySelector("#suptotal").textContent = `Total: ${$c(t)} — ${t < 300 ? "approved right away" : "goes to leadership for approval"}`;
}, true);
document.addEventListener("submit", async (ev) => {
  const f = ev.target.closest("form[data-form=ret3],form[data-form=recon],form[data-form=goal3],form[data-form=supply2]"); if (!f) return;
  ev.preventDefault(); ev.stopImmediatePropagation();
  const F = f.elements, s = ST(), btn = f.querySelector("button:not([type=button])"); formErr(f, ""); if (btn) btn.disabled = true;
  try {
    if (f.dataset.form === "ret3") {
      if (!S._rphotos.receipt.length) throw new Error("Take a photo of the Bravo return receipt.");
      if (!S._rphotos.item.length) throw new Error("Take a photo of the item.");
      if (await ensurePin(s, F.emp_emp.value, F.emp_pin.value)) alert("PIN saved for " + F.emp_emp.value + ".");
      const up = async (u) => (await api("/api/files", { method: "POST", body: { data: u, store: s } })).id;
      const receipt = [await up(S._rphotos.receipt[0])], item = [await up(S._rphotos.item[0])];
      const data = { v: 3, receipt, photos: [...receipt, ...item], method: F.method.value, condition: F.condition.value, note: F.notes.value.trim(), employee: F.emp_emp.value, signoffs: [{ role: "handled by", employee: F.emp_emp.value, pin: F.emp_pin.value }] };
      await api("/api/entries", { method: "POST", body: { kind: "return", store: s, data } });
      S._rphotos = { receipt: [], item: [] }; return render();
    }
    if (f.dataset.form === "recon") {
      if (!F.emp_emp.value) throw new Error("Pick who checked it.");
      if (await ensurePin(s, F.emp_emp.value, F.emp_pin.value)) alert("PIN saved for " + F.emp_emp.value + ".");
      await api("/api/entries/" + f.dataset.id, { method: "PATCH", body: { data: { recon_note: { text: F.text.value.trim(), by: F.emp_emp.value, at: new Date().toISOString() }, signoffs: [{ role: "recount", employee: F.emp_emp.value, pin: F.emp_pin.value }] } } });
      return render();
    }
    if (f.dataset.form === "goal3") {
      const goals = [];
      GOAL3.filter((g) => g[0] !== "other").forEach(([k, t, u]) => { const v = String(F["g_" + k].value).replace(/[$,]/g, "").trim(); if (v === "") return; goals.push({ type: k, text: u === "≤" ? `${t} ${v}` : t, target: +v || 0 }); });
      [0, 1, 2].forEach((i) => { const v = F["o" + i].value.trim(); if (v) goals.push({ type: "other", text: v, target: 0 }); });
      if (!goals.length) throw new Error("Set at least one goal.");
      if (f.dataset.id) await api("/api/entries/" + f.dataset.id, { method: "PATCH", body: { data: { goals } } });
      else await api("/api/entries", { method: "POST", body: { kind: "goal", store: f.dataset.st, date: weekStart(), data: { v: 3, week: weekStart(), goals } } });
      location.hash = "#/goals"; return render();
    }
    if (f.dataset.form === "supply2") {
      const lines = S._cat.map((c, i) => ({ item: c.item, url: c.url, price: c.price, qty: +F["q" + i].value || 0 })).filter((l) => l.qty > 0);
      for (let i = 0; i < (S._olines || 3); i++) { if (!F["ou" + i]) continue; const u = F["ou" + i].value.trim(), nm = F["on" + i].value.trim(), p = +F["op" + i].value || 0, q2 = +F["oq" + i].value || 0;
        if (!u && !nm && !q2) continue;
        if (!/^https:\/\/(www\.)?(amazon\.com|a\.co)\//.test(u)) throw new Error("Anything not on the everyday list needs its Amazon link.");
        if (!nm || !p || !q2) throw new Error("Fill in what it is, the price and how many for each Amazon link.");
        lines.push({ item: nm, url: u, price: p, qty: q2 }); }
      if (!lines.length) throw new Error("Pick at least one item.");
      await api("/api/entries", { method: "POST", body: { kind: "supply", store: s, data: { lines } } });
      S._qty = {}; S._olines = 3; return render();
    }
  } catch (e) { formErr(f, e.message); } finally { if (btn && document.body.contains(btn)) btn.disabled = false; }
}, true);
