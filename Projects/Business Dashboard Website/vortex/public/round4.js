"use strict";
/* Vortex round 4 (Joshua 12/3: yes to customers waiting, call list, review-flag answers, Ask Goldilocks,
   Deal of the Week, People). Traffic & conversion waits for the door counters (paused until the new Mac). */

Object.assign(ICON, {
  calls: '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
  deal: '<path d="M12 3l2.6 5.6 6 .7-4.5 4.1 1.2 6L12 16.4 6.7 19.4l1.2-6L3.4 9.3l6-.7z"/>',
  people: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><circle cx="17" cy="9" r="2.5"/><path d="M15.5 14.5a5 5 0 0 1 6 5.5"/>',
});
navItems = function () {
  if (ST()) {
    const G = [["My store", [["home", "Home"], ["scoreboard", "Scoreboard"]]],
      ["Today's work", [["closeout", "Close out"], ["tasks", "Tasks & audits"], ["calls", "Call list"], ["returns", "Returns"], ["ebay", "eBay desk"]]],
      ["This week", [["goals", "Goals"], ["deal", "Deal of the week"], ["supplies", "Supplies"]]],
      ["Learn", [["academy", "Academy"], ["help", "How do I…"]]]];
    if (isLead()) G.push(["Leadership", [["team", "Team & logins"]]]);
    return G;
  }
  return [["Reporting", [["home", "KPI dashboard"], ["closeout", "End of day"], ["scoreboard", "Scoreboard"], ["people", "People"], ["returns", "Returns"], ["goals", "Store goals"], ["training", "Training"], ["reports", "Reports"]]],
    ["Task management", [["tasks", "Tasks & audits"], ["calls", "Call lists"], ["deal", "Deal of the week"], ["supplies", "Supply approvals"], ["ebay", "eBay"]]],
    ["Admin", [["team", "Team & logins"], ["help", "How do I…"]]]];
};
const tel = (p) => p ? `<a class="tel" href="tel:${String(p).replace(/[^\d+]/g, "")}">${esc(p)}</a>` : '<span class="faint">no number on file</span>';
const hm = (iso) => { try { return new Date(iso).toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" }); } catch (e) { return ""; } };
const since = (iso) => { const m = Math.round((Date.now() - new Date(iso)) / 60000); return m < 60 ? m + " min" : Math.floor(m / 60) + " hr " + (m % 60) + " min"; };

/* ══════════ 1. Customers waiting ══════════ */
async function waitingData(s) { try { return await api("/api/live" + (s ? "?store=" + s : "")); } catch (e) { return null; } }
function waitingPanel(L, s) {
  if (!L || !L.built) return "";
  const C = (L.calls || {})[s] || [], T = (L.texts || {})[s] || [], R = ((L.reviews || {}).stores || {})[s] || {};
  const n = C.length + T.length + (R.owed || 0);
  const fresh = L.at && L.at.calls ? `checked ${hm(L.at.calls)}` : "";
  if (!n) return `<div class="msg ok" style="display:flex;justify-content:space-between"><span>✓ No customers waiting — every missed call and text has been answered.</span><span class="faint" style="font-size:12px">${fresh}</span></div>`;
  let h = `<div class="panel waiting"><h2>Customers waiting <span class="pill bad">${n}</span> ${ib("waiting")}<span class="r">${fresh}</span></h2>`;
  if (C.length) h += `<div class="wgrp"><div class="k">Missed calls — call them back</div>${C.map((c) => `<div class="witem"><span class="wico">📞</span><div><b>${tel(c.phone)}</b>${c.times > 1 ? ` <span class="pill warn">called ${c.times}×</span>` : ""}${c.vm ? ' <span class="pill bad">voicemail</span>' : ""}${c.texted_back ? ' <span class="pill blue">texted us — answer the text</span>' : ""}<br><span class="muted">${hm(c.at)} · waiting ${since(c.at)}</span></div></div>`).join("")}</div>`;
  if (T.length) h += `<div class="wgrp"><div class="k">Texts with no answer — reply in Chekkit</div>${T.map((t) => `<div class="witem"><span class="wico">💬</span><div><b>${esc(t.who)}</b> <span class="muted">${hm(t.at)} · waiting ${since(t.at)}</span>${t.text ? `<br><span class="muted">“${esc(t.text)}”</span>` : ""}</div></div>`).join("")}</div>`;
  if (R.owed) h += `<div class="wgrp"><div class="k">Reviews owed a reply — answer in Chekkit</div><div class="witem"><span class="wico">⭐</span><div><b>${R.owed} review${R.owed > 1 ? "s" : ""}</b>${R.low_star ? ` <span class="pill bad">${R.low_star} low-star</span>` : ""}${R.oldest_days ? ` <span class="muted">oldest ${R.oldest_days} days</span>` : ""}</div></div></div>`;
  return h + "</div>";
}

/* ══════════ 4. Review flags the store answers ══════════ */
async function flagsPanel(d, s) {
  const days = Object.keys(d.days || {}).sort(), ld = days[days.length - 1]; if (!ld) return "";
  const x = d.days[ld], fr = (k) => ((x[k] || {}).flag_rows || []).filter((r) => r.store === s);
  const rows = [
    ...fr("intake").map((r) => ({ k: "intake", key: r.no || r.desc, t: "Paid too much", line: `${esc(r.cat || "")}${r.desc ? " — " + esc(r.desc.slice(0, 60)) : ""}: paid ${$(r.paid)}, worth about ${$(r.value)}${r.who ? " (" + esc(r.who) + ")" : ""}` })),
    ...fr("sold").map((r) => ({ k: "sold", key: r.no || r.desc, t: "Sold too cheap", line: `${esc((r.desc || "").slice(0, 60))}${r.no ? " · " + esc(r.no) : ""}: sold ${$(r.sale)}, cost ${$(r.cost)}${r.crit ? " — under cost" : ""}` })),
    ...fr("discount").map((r) => ({ k: "discount", key: r.no || r.desc, t: "Discount over the limit", line: `${esc((r.desc || "").slice(0, 60))}${r.no ? " · " + esc(r.no) : ""}: ${$(r.ticket)} → ${$(r.sale)} (${pct(r.pct)} off)` }))];
  if (!rows.length) return "";
  const notes = (await entries("flagnote", { from: ld })).filter((e) => e.store === s && e.date === ld);
  S._flagRows = rows; S._flagDay = ld;
  const open = rows.filter((r) => !notes.some((n) => n.data.fkind === r.k && n.data.key === r.key)).length;
  return `<div class="panel"><h2>Flags from ${dayLabel(ld)}'s reviews ${ib("act")}<span class="r">${open ? `<span class="pill warn">${open} to answer</span>` : '<span class="pill ok">all answered</span>'}</span></h2>
    ${rows.map((r, i) => { const n = notes.find((z) => z.data.fkind === r.k && z.data.key === r.key);
      return `<div class="flagrow"><div><b>${r.t}</b> — ${r.line}${n ? `<div class="msg info" style="margin:6px 0 0">${esc(n.data.employee)}: ${esc(n.data.text)}</div>` : ""}</div>${n ? "" : ST() && !isLead() ? `<button class="btn sm" data-act="flagexplain" data-i="${i}">Explain</button>` : '<span class="pill warn">not answered</span>'}</div><div id="fx${i}"></div>`; }).join("")}</div>`;
}

/* Home: customers waiting at the top, answerable flags in place of the read-only list */
const _home3 = PAGES.home;
PAGES.home = async () => {
  let h = await _home3();
  const s = ST(); if (!s) return h;
  const d = await getData(); if (d.empty) return h;
  const [L, F] = await Promise.all([waitingData(s), flagsPanel(d, s)]);
  const i = h.indexOf('<div class="grid2">');
  if (i > 0) h = h.slice(0, i) + waitingPanel(L, s) + h.slice(i);
  const j = h.indexOf('<div class="panel"><h2>Net revenue: this year');
  return j > 0 ? h.slice(0, j) + F + h.slice(j) : h + F;
};

/* ══════════ 2. Call list ══════════ */
const CALL_RESULTS = [["paid", "Paid / came in"], ["promised", "Promised to pay"], ["message", "Left a message"], ["noanswer", "No answer"], ["wrong", "Wrong number"], ["dont", "Asked not to be called"]];
PAGES.calls = async (args) => {
  const s = ST();
  const d = await getData();
  const log = await entries("call", { from: addDays(ymd(), -30) });
  if (!s) return callsLead(d, log);
  const L = ((d.ops || {}).calls || {})[s] || [];
  S._calls = L; S._roster = d.roster;
  const last = {}; log.filter((e) => e.store === s).sort((a, b) => (a.created_at > b.created_at ? 1 : -1)).forEach((e) => last[e.data.key] = e);
  const today = ymd(), done = L.filter((c) => last[c.key] && last[c.key].date === today).length;
  const loans = L.filter((c) => c.kind === "loan"), lays = L.filter((c) => c.kind === "layaway");
  const row = (c, i) => { const e = last[c.key], r = e && CALL_RESULTS.find((x) => x[0] === e.data.result);
    return `<div class="callrow ${e && e.date === today ? "done" : ""}"><div class="cmain"><b>${esc(c.who)}</b> ${tel(c.phone)}<br>
      <span class="muted">${c.kind === "loan" ? `${esc(c.key)} · ${$(c.amt)} · ${esc(c.what || "")}<br>Due ${dayLabel(c.due)} · <b style="color:var(--bad)">forfeits ${dayLabel(c.pull)}</b>${c.last ? " · last paid " + dayLabel(c.last) : ""}` : `${esc(c.key)} · ${$c(c.amt)} owed · last payment ${c.last ? dayLabel(c.last) : "none"} (${c.days} days)`}</span>
      ${e ? `<div class="faint" style="font-size:12.5px;margin-top:4px">Last: <b>${r ? r[1] : esc(e.data.result)}</b>${e.data.promise ? " for " + dayLabel(e.data.promise) : ""} — ${esc(e.data.employee || "")}, ${dayLabel(e.date)}${e.data.note ? " · " + esc(e.data.note) : ""}</div>` : ""}</div>
      <div class="cact"><button class="btn sm" data-act="callres" data-i="${i}">Log call</button></div></div><div id="cr${i}"></div>`; };
  let h = pageTop("Call list", `${NAMES[s]} · ${done} of ${L.length} called today ${ib("calllist")}`);
  h += `<div class="panel"><h2>Loans about to forfeit <span class="pill ${loans.length ? "bad" : "ok"}">${loans.length}</span><span class="r">past due, pull date in the next 7 days</span></h2>${loans.length ? loans.map((c) => row(c, L.indexOf(c))).join("") : '<div class="empty">None this week.</div>'}</div>`;
  h += `<div class="panel"><h2>Layaways with no payment in 30 days <span class="pill ${lays.length ? "warn" : "ok"}">${lays.length}</span></h2>${lays.length ? lays.map((c) => row(c, L.indexOf(c))).join("") : '<div class="empty">Every layaway is paying.</div>'}</div>`;
  return h;
};
function callsLead(d, log) {
  const C = (d.ops || {}).calls || {}, today = ymd();
  let h = pageTop("Call lists", `Every store's calls for loans about to forfeit and layaways not paying ${ib("calllist")}`);
  h += `<div class="panel"><table><tr><th>Store</th><th>Loans about to forfeit</th><th>$ at risk</th><th>Layaways not paying</th><th>Called today</th><th>Promised (30 days)</th><th>Came in / paid (30 days)</th></tr>
    ${STORES.map((s) => { const L = C[s] || [], lg = log.filter((e) => e.store === s), keys = new Set(L.map((c) => c.key));
      const lo = L.filter((c) => c.kind === "loan");
      return `<tr class="go" data-store="${s}" data-goto="#/calls"><td>${dot(s)}<b>${NAMES[s]}</b></td><td>${lo.length}</td><td>${$(sum(lo.map((c) => c.amt)))}</td><td>${L.length - lo.length}</td>
        <td>${lg.filter((e) => e.date === today && keys.has(e.data.key)).length} of ${L.length}</td><td>${lg.filter((e) => e.data.result === "promised").length}</td><td>${lg.filter((e) => e.data.result === "paid").length}</td></tr>`; }).join("")}</table></div>`;
  return h;
}

/* ══════════ 6. Ask Goldilocks (every screen) ══════════ */
const KARAT = { "24": 0.999, "22": 0.9167, "18": 0.75, "14": 0.5833, "10": 0.4167, "925": 0.925 };
function goldiBtn() {
  if (!S.me || document.getElementById("goldi")) return;
  const b = document.createElement("button"); b.id = "goldi"; b.dataset.act = "goldiopen"; b.innerHTML = "✨ Ask Goldilocks"; document.body.appendChild(b);
}
new MutationObserver(() => { if (S.me) goldiBtn(); else { const b = document.getElementById("goldi"); if (b) b.remove(); } }).observe(document.documentElement, { childList: true, subtree: true });
async function goldiOpen() {
  const d = await getData().catch(() => ({})), sp = (d.ops || {}).spot || {};
  S._spot = sp;
  S._roster = d.roster || S._roster;
  modal("Ask Goldilocks", `<div class="spot">${sp.gold_usd_per_ozt ? `<span>Gold <b>${$c(sp.gold_usd_per_ozt)}</b></span><span>Silver <b>${$c(sp.silver_usd_per_ozt)}</b></span>${sp.platinum_usd_per_ozt ? `<span>Platinum <b>${$c(sp.platinum_usd_per_ozt)}</b></span>` : ""}<span class="faint">per troy oz · ${esc((sp.updated_at || "").slice(0, 16).replace("T", " "))}</span>` : '<span class="faint">Spot prices load with the next refresh.</span>'}</div>
    <details class="melt"><summary>Melt calculator</summary><div class="frow3" style="margin-top:8px"><label class="f"><span>Metal</span><select class="in" id="mk">${Object.keys(KARAT).map((k) => `<option value="${k}">${k === "925" ? "Sterling .925" : k + "K gold"}</option>`).join("")}</select></label>
      <label class="f"><span>Weight</span><input class="in num" id="mw" inputmode="decimal" placeholder="5.2"></label><label class="f"><span>Unit</span><select class="in" id="mu"><option value="dwt">dwt</option><option value="g">grams</option><option value="ozt">troy oz</option></select></label></div>
      <div id="mout" class="msg info" style="margin:0">Type a weight.</div></details>
    <div id="gchat" class="gchat"><div class="faint" style="text-align:center;padding:14px">Ask anything about buying, loaning, testing or store rules. Goldilocks answers from Preston's notes.</div></div>
    <form data-form="goldi" class="gask">${ST() && !isLead() ? `<select class="in" name="asker" style="max-width:160px"><option value="">Your name</option>${(S._roster || []).map((n) => `<option>${esc(n)}</option>`).join("")}</select>` : ""}<input class="in" name="q" placeholder="What do we pay for a 14K chain?" autocomplete="off" required><button class="btn primary">Ask</button></form>`);
  document.getElementById("modal").classList.add("goldimodal");
  goldiLoad();
}
async function goldiLoad() {
  const box = document.getElementById("gchat"); if (!box) return;
  const L = (await entries("ask", { from: ymd() }).catch(() => [])).filter((e) => !ST() || e.store === ST()).sort((a, b) => (a.created_at > b.created_at ? 1 : -1)).slice(-8);
  if (L.length) box.innerHTML = L.map((e) => `<div class="gq">${esc(e.data.q)}<span class="faint"> — ${esc(e.data.asker || e.created_by)}</span></div>${e.status === "queued" ? '<div class="ga thinking">Goldilocks is thinking…</div>' : `<div class="ga">${mrk(e.data.reply || "")}${(e.data.cites || []).length ? `<div class="faint" style="font-size:12px;margin-top:6px">Source: ${(e.data.cites || []).map((c) => esc(typeof c === "string" ? c : c.cite || c.title || "")).join(" · ")}</div>` : ""}</div>`}`).join("");
  box.scrollTop = box.scrollHeight;
  if (L.some((e) => e.status === "queued")) setTimeout(goldiLoad, 3000);
}
function meltCalc() {
  const sp = S._spot || {}, k = document.getElementById("mk").value, w = +document.getElementById("mw").value, u = document.getElementById("mu").value;
  const out = document.getElementById("mout"); if (!w) { out.textContent = "Type a weight."; return; }
  const ozt = u === "dwt" ? w / 20 : u === "g" ? w / 31.1035 : w, spot = k === "925" ? sp.silver_usd_per_ozt : sp.gold_usd_per_ozt;
  if (!spot) { out.textContent = "Spot price not loaded yet."; return; }
  out.innerHTML = `Melt value <b>${$c(ozt * KARAT[k] * spot)}</b> <span class="faint">(${ozt.toFixed(4)} ozt × ${KARAT[k]} × ${$c(spot)})</span><br><span class="faint" style="font-size:12px">Melt is the floor, not an offer. Ask Goldilocks what we pay.</span>`;
}

/* ══════════ 7. Deal of the week ══════════ */
PAGES.deal = async () => {
  const s = ST(), wk = weekStart();
  const L = await entries("deal", { from: wk });
  if (!s) {
    let h = pageTop("Deal of the week", `Week of ${dayLabel(wk)} · goes in Thursday's customer email ${ib("deal")}`);
    h += `<div class="grid3">${STORES.map((x) => { const e = L.filter((z) => z.store === x).sort((a, b) => (a.created_at > b.created_at ? -1 : 1))[0];
      return `<div class="panel"><h2>${dot(x)}${NAMES[x]}${e ? '<span class="r"><span class="pill ok">in</span></span>' : '<span class="r"><span class="pill warn">not yet</span></span>'}</h2>${e ? dealCard(e) : '<div class="empty">No deal submitted yet.</div>'}</div>`; }).join("")}</div>`;
    return h;
  }
  const d = await getData(); S._roster = d.roster; S._photos = [];
  const mine = L.filter((z) => z.store === s).sort((a, b) => (a.created_at > b.created_at ? -1 : 1))[0];
  let h = pageTop("Deal of the week", `${NAMES[s]} · week of ${dayLabel(wk)} ${ib("deal")}`);
  h += `<div class="msg info">Pick one great item by <b>Monday at noon</b>. It goes in Thursday's email to about 11,000 customers. Photo, item, price and one line on why it's a deal.</div>`;
  if (mine) h += `<div class="panel"><h2>This week's deal<span class="r"><span class="pill ok">submitted</span></span></h2>${dealCard(mine)}<p class="muted" style="font-size:13px">Send a new one below to replace it.</p></div>`;
  h += `<form class="panel" data-form="deal"><h2>${mine ? "Replace this week's deal" : "Submit this week's deal"}</h2>
    <div class="frow"><label class="f"><span>Bravo item # (optional)</span><input class="in" name="item_no" placeholder="VP4012345"></label><label class="f"><span>Sale price</span><input class="in num" name="price" inputmode="decimal" required placeholder="249.99"></label></div>
    <label class="f"><span>What it is (customers read this)</span><input class="in" name="what" required placeholder="Milwaukee M18 FUEL hammer drill kit, 2 batteries"></label>
    <label class="f"><span>Why it's a deal (one line)</span><input class="in" name="pitch" placeholder="New is $399 — barely used, everything in the case"></label>
    <label class="f"><span>Photo</span><input type="file" accept="image/*" multiple data-act="photos"></label><div class="thumbs" id="thumbs"></div>
    ${signBlock("emp", "Submitted by", "pin", d.roster || [])}
    <div class="formerr"></div><button class="btn primary big">Submit deal</button></form>`;
  return h;
};
function dealCard(e) {
  const D = e.data;
  return `<div class="dealcard">${(D.photos || [])[0] ? `<img src="/api/files/${D.photos[0]}" alt="">` : ""}<div><b>${esc(D.item)}</b><div class="dprice">${$c(D.price)}</div><div class="muted">${esc(D.pitch || "")}</div><div class="faint" style="font-size:12px;margin-top:4px">${esc(D.employee || "")} · ${dayLabel(e.date)}</div></div></div>`;
}

/* ══════════ 8. People (leadership) ══════════ */
PAGES.people = async () => {
  if (ST()) return pageTop("People") + '<div class="panel empty">Leadership only.</div>';
  const d = await getData(), P = (d.ops || {}).people || {}, A = (d.ops || {}).assoc || {};
  let h = pageTop("People", `Clock-ins, dress code, phone grades and what each person sold this month ${ib("people")}`);
  const ck = P.clockin;
  if (ck) h += `<div class="panel"><h2>Clock-ins today<span class="r">Gusto, checked ${hm(ck.checked)}</span></h2><div class="grid2" style="margin:0">
    <div>${(ck.out || []).length ? `<div class="k" style="color:var(--bad)">Not clocked in at 10:15</div>${ck.out.map((p) => `<div class="witem">${p.store ? dot(p.store) : ""}<b>${esc(p.name)}</b> <span class="muted">${p.store ? NAMES[p.store] : ""}</span></div>`).join("")}` : '<div class="msg ok">Everyone scheduled was clocked in by 10:15.</div>'}</div>
    <div><div class="k">Clocked in</div>${(ck.in || []).map((p) => `<div class="witem">${p.store ? dot(p.store) : ""}${esc(p.name)} <span class="muted">${esc(p.time || "")}</span></div>`).join("")}</div></div>
    <p class="muted" style="font-size:12.5px;margin:8px 0 0">Salaried managers aren't on the time clock, so they don't show here.</p></div>`;
  const dr = P.dress || [], viol = dr.filter((x) => x.violation);
  if (dr.length) { const days = [...new Set(dr.map((x) => x.date))].sort().slice(-7);
    h += `<div class="panel"><h2>Dress code (camera check at 10:30)<span class="r">${viol.length ? `<span class="pill bad">${viol.length} misses in 2 weeks</span>` : '<span class="pill ok">no misses in 2 weeks</span>'}</span></h2>
      <table><tr><th>Store</th>${days.map((x) => `<th>${dayLabel(x)}</th>`).join("")}</tr>${STORES.map((s) => `<tr><td>${dot(s)}${NAMES[s]}</td>${days.map((x) => { const r = dr.find((z) => z.store === s && z.date === x); return `<td>${!r ? '<span class="faint">—</span>' : r.violation ? `<span class="pill bad" title="${esc(r.text)}">miss</span>` : r.feed ? '<span class="pill ok">✓</span>' : '<span class="faint">no camera</span>'}</td>`; }).join("")}</tr>`).join("")}</table>
      ${viol.slice(-5).map((v) => `<div class="msg err" style="margin:8px 0 0">${NAMES[v.store] || ""} ${dayLabel(v.date)}: ${esc(v.text)}</div>`).join("")}</div>`; }
  const ph = P.phone;
  if (ph) h += `<div class="panel"><h2>Phones — week of ${dayLabel(ph.week)}<span class="r">every call graded from the recording</span></h2>
    <table><tr><th>Store</th><th>Calls in</th><th>Answered</th><th>Missed, never called back</th></tr>${STORES.map((s) => { const x = (ph.stores || {})[s] || {}; return `<tr><td>${dot(s)}${NAMES[s]}</td><td>${num(x.in)}</td><td>${x.in ? pct(x.ans / x.in) : "—"}</td><td>${x.never ? `<span class="pill ${x.never > 9 ? "bad" : "warn"}">${x.never}</span>` : "0"}</td></tr>`; }).join("")}</table>
    <table style="margin-top:12px"><tr><th class="l">Person</th><th>Store</th><th>Calls</th><th>Service grade (1–5)</th><th>Asked qualifying questions</th><th>Coaching flags</th></tr>
    ${(ph.staff || []).slice().sort((a, b) => (b.rating || 0) - (a.rating || 0)).map((p) => `<tr><td class="l"><b>${esc(p.name)}</b></td><td>${dot(p.store)}${p.store}</td><td>${p.calls}</td><td>${p.rating != null ? `<span class="pill ${p.rating >= 4 ? "ok" : p.rating >= 3.5 ? "warn" : "bad"}">${p.rating}</span>` : "—"}</td><td>${p.qq_pct != null ? pct(p.qq_pct) : "—"}</td><td>${p.flags}</td></tr>`).join("")}</table></div>`;
  const rows = []; STORES.forEach((s) => ((A[s] || {}).people || []).forEach((p) => rows.push({ ...p, store: s })));
  if (rows.length) { const th = (A[STORES.find((s) => A[s])] || {}).through;
    h += `<div class="panel"><h2>What each person did this month<span class="r">Bravo Employee Activity through ${th ? dayLabel(th) : "—"}</span></h2><table><tr><th class="l">Person</th><th>Store</th><th>Total</th><th>Loans</th><th>Buys</th><th>PSC</th><th>Retail sales</th><th>Retail profit</th><th>Layaways</th></tr>
      ${rows.sort((a, b) => (b.total || 0) - (a.total || 0)).map((p, i) => `<tr><td class="l">${i < 3 ? ["🥇", "🥈", "🥉"][i] + " " : ""}<b>${esc(p.name)}</b> <span class="faint">${esc(p.title || "")}</span></td><td>${dot(p.store)}${p.store}</td><td><b>${$(p.total)}</b></td><td>${$(p.loans)}</td><td>${$(p.buys)}</td><td>${$(p.psc)}</td><td>${$(p.sales)}</td><td>${$(p.gp)}</td><td>${$(p.layaways)}</td></tr>`).join("")}</table></div>`; }
  h += `<div class="panel"><h2>Training</h2><p style="margin:0">Academy progress for every person is on <a href="#/training">Training</a>.</p></div>`;
  return h;
};

/* leadership Tasks & audits: customers waiting + flags answered across the company, above the grid */
const _tasks3 = PAGES.tasks;
PAGES.tasks = async (args) => {
  let h = await _tasks3(args);
  if (ST()) return h;
  const d = await getData(), L = await waitingData(null);
  const days = Object.keys(d.days || {}).sort(), ld = days[days.length - 1];
  const notes = ld ? (await entries("flagnote", { from: ld })).filter((e) => e.date === ld) : [];
  const flagsOf = (s) => ld ? ["intake", "sold", "discount"].reduce((t, k) => t + (((d.days[ld][k] || {}).flag_rows || []).filter((r) => r.store === s).length), 0) : 0;
  const box = `<div class="panel"><h2>Right now<span class="r">${L && L.at && L.at.calls ? "checked " + hm(L.at.calls) : ""}</span></h2><table><tr><th>Store</th><th>Missed calls not called back</th><th>Texts not answered</th><th>Reviews owed a reply</th><th>${ld ? dayLabel(ld) + "'s flags answered" : "Flags answered"}</th></tr>
    ${STORES.map((s) => { const c = ((L || {}).calls || {})[s] || [], t = ((L || {}).texts || {})[s] || [], r = (((L || {}).reviews || {}).stores || {})[s] || {}, f = flagsOf(s), a = notes.filter((n) => n.store === s).length;
      return `<tr class="go" data-store="${s}" data-goto="#/home"><td>${dot(s)}<b>${NAMES[s]}</b></td><td>${c.length ? `<span class="pill bad">${c.length}</span>` : '<span class="pill ok">0</span>'}</td><td>${t.length ? `<span class="pill bad">${t.length}</span>` : '<span class="pill ok">0</span>'}</td><td>${r.owed ? `<span class="pill warn">${r.owed}</span>` : '<span class="pill ok">0</span>'}</td><td>${f ? `<span class="pill ${a >= f ? "ok" : "warn"}">${Math.min(a, f)} of ${f}</span>` : '<span class="faint">none</span>'}</td></tr>`; }).join("")}</table></div>`;
  const i = h.indexOf('<div class="panel"><h2>Status by store');
  return i > 0 ? h.slice(0, i) + box + h.slice(i) : box + h;
};

/* ══════════ events ══════════ */
document.addEventListener("click", async (ev) => {
  const t = ev.target.closest("[data-act]"); if (!t) return;
  const a = t.dataset.act;
  if (a === "goldiopen") return goldiOpen();
  if (a === "flagexplain") {
    const i = +t.dataset.i, box = document.getElementById("fx" + i); t.remove();
    box.innerHTML = `<form data-form="flagnote" data-i="${i}" class="inlineform"><label class="f"><span>What happened</span><input class="in" name="text" required placeholder="Example: customer had the receipt; price matched an online listing"></label>${signBlock("emp", "Answered by", "pin", (await getData()).roster || [])}<div class="formerr"></div><button class="btn primary sm">Save</button></form>`;
  }
  if (a === "callres") {
    const i = +t.dataset.i, box = document.getElementById("cr" + i);
    if (box.innerHTML) { box.innerHTML = ""; return; }
    box.innerHTML = `<form data-form="callres" data-i="${i}" class="inlineform"><div class="seg">${CALL_RESULTS.map(([k, l], j) => `<label><input type="radio" name="result" value="${k}" ${j === 0 ? "" : ""} required> ${l}</label>`).join("")}</div>
      <div class="frow"><label class="f"><span>Promised date (if promised)</span><input class="in" type="date" name="promise"></label><label class="f"><span>Note (optional)</span><input class="in" name="note"></label></div>
      ${signBlock("emp", "Called by", "pin", S._roster || [])}<div class="formerr"></div><button class="btn primary sm">Save</button></form>`;
  }
}, true);
document.addEventListener("input", (ev) => { if (["mk", "mw", "mu"].includes(ev.target.id)) meltCalc(); });
document.addEventListener("change", (ev) => { if (["mk", "mu"].includes(ev.target.id)) meltCalc(); });
document.addEventListener("submit", async (ev) => {
  const f = ev.target.closest("form[data-form=goldi],form[data-form=flagnote],form[data-form=callres],form[data-form=deal]"); if (!f) return;
  ev.preventDefault(); ev.stopImmediatePropagation();
  const F = f.elements, s = ST(), btn = f.querySelector("button.primary"); if (f.dataset.form !== "goldi") formErr(f, ""); if (btn) btn.disabled = true;
  const sign = async (role) => { if (!F.emp_emp.value) throw new Error("Pick your name."); if (await ensurePin(s, F.emp_emp.value, F.emp_pin.value)) alert("PIN saved for " + F.emp_emp.value + "."); return [{ role, employee: F.emp_emp.value, pin: F.emp_pin.value }]; };
  try {
    if (f.dataset.form === "goldi") {
      const q = F.q.value.trim(); if (!q) return;
      const prior = (await entries("ask", { from: ymd() }).catch(() => [])).filter((e) => !s || e.store === s).slice(-3);
      const history = []; prior.forEach((e) => { history.push({ who: e.data.asker || "Staff", text: e.data.q }); if (e.data.reply) history.push({ who: "Goldilocks", text: e.data.reply }); });
      await api("/api/entries", { method: "POST", body: { kind: "ask", store: s || "CUL", data: { q, asker: (F.asker && F.asker.value) || S.me.name, history } } });
      F.q.value = ""; return goldiLoad();
    }
    if (f.dataset.form === "flagnote") {
      const r = S._flagRows[+f.dataset.i];
      await api("/api/entries", { method: "POST", body: { kind: "flagnote", store: s, date: S._flagDay, data: { fkind: r.k, key: r.key, desc: r.line.replace(/<[^>]+>/g, ""), text: F.text.value.trim(), employee: F.emp_emp.value, signoffs: await sign("answered by") } } });
      return render();
    }
    if (f.dataset.form === "callres") {
      const c = S._calls[+f.dataset.i];
      if (!F.result.value) throw new Error("Pick what happened.");
      if (F.result.value === "promised" && !F.promise.value) throw new Error("Pick the date they promised.");
      await api("/api/entries", { method: "POST", body: { kind: "call", store: s, data: { key: c.key, ckind: c.kind, who: c.who, result: F.result.value, promise: F.promise.value || null, note: F.note.value.trim(), employee: F.emp_emp.value, signoffs: await sign("called by") } } });
      return render();
    }
    if (f.dataset.form === "deal") {
      if (!(S._photos || []).length) throw new Error("Add a photo of the item.");
      const price = String(F.price.value).replace(/[$,]/g, "").trim(); if (!(+price > 0)) throw new Error("Type the sale price.");
      const signoffs = await sign("submitted by");
      const photos = []; for (const u of S._photos.slice(0, 3)) photos.push((await api("/api/files", { method: "POST", body: { data: u, store: s } })).id);
      await api("/api/entries", { method: "POST", body: { kind: "deal", store: s, date: weekStart(), data: { item: F.what.value.trim(), price, pitch: F.pitch.value.trim(), item_no: F.item_no.value.trim().toUpperCase(), photos, employee: F.emp_emp.value, signoffs } } });
      S._photos = []; return render();
    }
  } catch (e) { if (f.dataset.form === "goldi") alert(e.message); else formErr(f, e.message); } finally { if (btn && document.body.contains(btn)) btn.disabled = false; }
}, true);
