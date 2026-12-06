"use strict";
/* Vortex eBay desk (2026-12-02). Data synced from the 5 store eBay accounts every 10 minutes by the Mac
   (com.valleypawn.vortex-ebay); what a store does here is queued and carried out on eBay by the same agent. */

const EB_TABS = [["todo", "To do"], ["list", "List an item"], ["listings", "My listings"], ["messages", "Messages"], ["ship", "To ship"], ["offers", "Offers"], ["numbers", "Numbers"]];
const ageH = (iso) => iso ? Math.max(0, (Date.now() - new Date(iso)) / 36e5) : null;
const ageTxt = (h) => h == null ? "" : h < 1 ? "under an hour" : h < 24 ? Math.round(h) + " h" : Math.round(h / 24) + " d";
const titleCase = (s) => String(s || "").toLowerCase().replace(/\b([a-z])/g, (m) => m.toUpperCase()).replace(/\b(Ps4|Ps5|Xbox|Usb|Hdmi|Led|Lcd|Tv|Dvd|Gb|Tb|Mm|Kt|Ctw|Dwt|Ss)\b/g, (m) => m.toUpperCase());
const monthKey = (off) => addMonths(ymd().slice(0, 7), off || 0);

async function ebayData(s) { const r = await api("/api/ebay" + (s ? "?store=" + s : "")); return r; }

PAGES.ebay = async (args) => {
  const s = ST();
  if (!s) return ebayLead();
  const tab = (args && args[0]) || "todo";
  const [R, L, A] = await Promise.all([ebayData(s), entries("ebay", { from: addDays(ymd(), -45) }), entries("ebay_action", { from: addDays(ymd(), -3) })]);
  const E = (R.stores || {})[s] || {};
  S._eb = { E, L, A, s }; S._entries = L; S._photos = S._photos || [];
  const pend = (k, id) => A.some((a) => a.data[k] === id && (a.status === "queued" || a.status === "done"));
  const msgs = (E.messages || []).filter((m) => !pend("msg_id", m.id)), ship = (E.to_ship || []).filter((o) => !pend("order", o.order)), offs = (E.offers || []).filter((o) => !pend("offer_id", o.offer_id));
  const working = L.filter((e) => ["requested", "draft", "needs", "publish", "draft_again"].includes(e.status));
  const counts = { messages: msgs.length, ship: ship.length, offers: offs.length, listings: working.length };
  let h = pageTop("eBay desk", `${NAMES[s]}${R.built ? " · updated " + ageTxt(ageH(R.built)) + " ago" : ""} ${ib("ebay")}`);
  if (!R.built) h += '<div class="msg info">The eBay desk connects to your store\'s eBay account within a few minutes of going live. List an item works now.</div>';
  h += `<div class="seg tabs">${EB_TABS.map(([k, t]) => `<a href="#/ebay/${k}" class="${tab === k ? "on" : ""}">${t}${counts[k] ? ` <span class="pill ${k === "ship" && ship.some((o) => o.late) ? "bad" : "warn"}">${counts[k]}</span>` : ""}</a>`).join("")}</div>`;
  if (tab === "todo") {
    const late = ship.filter((o) => o.late).length, lvl = (E.seller || {}).level;
    h += `<div class="tiles">
      <div class="tile go" data-go="#/ebay/messages"><div class="k">Buyer messages waiting</div><div class="v ${msgs.some((m) => ageH(m.received) > 24) ? "down" : ""}">${msgs.length}</div><div class="d">${msgs[0] ? "oldest " + ageTxt(ageH(msgs[0].received)) : "all answered"}</div></div>
      <div class="tile go" data-go="#/ebay/ship"><div class="k">Orders to ship</div><div class="v ${late ? "down" : ""}">${ship.length}</div><div class="d">${late ? late + " late" : "none late"}</div></div>
      <div class="tile go" data-go="#/ebay/offers"><div class="k">Offers to answer</div><div class="v">${offs.length}</div></div>
      <div class="tile go" data-go="#/ebay/listings"><div class="k">Listings in progress</div><div class="v">${working.length}</div><div class="d">${working.filter((e) => e.status === "draft").length} ready to publish</div></div>
      <div class="tile"><div class="k">Seller level ${ib("seller_level")}</div><div class="v" style="font-size:20px">${esc(lvl || "—")}</div></div></div>`;
    if ((E.notices || []).length) h += `<div class="panel"><h2>Returns and cases from eBay <span class="pill bad">${E.notices.length}</span><span class="r">answer these in eBay Seller Hub</span></h2>${E.notices.map((n) => `<div class="card"><div class="main"><div class="ttl">${esc(n.kind)}: ${esc(n.subject)}</div><div class="meta">${esc(n.item_title || "")} · ${ageTxt(ageH(n.received))} ago</div></div><a class="btn sm" href="https://www.ebay.com/sh/ord?filter=status:RETURNS_AND_CANCELS" target="_blank" rel="noopener">Open Seller Hub</a></div>`).join("")}</div>`;
    if (!msgs.length && !ship.length && !offs.length && !(E.notices || []).length) h += '<div class="panel empty">Nothing waiting on eBay. ✓</div>';
  }
  if (tab === "list") h += ebayListForm(s);
  if (tab === "listings") h += ebayListings(L, s);
  if (tab === "messages") h += msgs.length ? `<div class="panel">${msgs.map((m) => `<form class="card" data-form="ebreply" data-id="${esc(m.id)}" style="display:block"><div class="ttl">${esc(m.sender)} <span class="muted">· ${ageTxt(ageH(m.received))} ago${m.item_title ? " · " + esc(m.item_title) : ""}</span></div>
      <div style="margin:8px 0;white-space:pre-wrap">${esc(m.text || m.subject)}</div>${m.ext_id ? `<textarea class="in" name="body" rows="3" placeholder="Type your answer to ${esc(m.sender)}…" required></textarea><div class="formerr"></div><button class="btn primary sm" style="margin-top:8px">Send answer</button>` : '<p class="muted">Answer this one in eBay messages.</p>'}</form>`).join("")}</div>` : '<div class="panel empty">No buyer is waiting on an answer. ✓</div>';
  if (tab === "ship") h += ship.length ? `<div class="panel"><table><tr><th class="l">Order</th><th>Paid</th><th>Ship by</th><th class="l">Mark shipped</th></tr>${ship.map((o) => `<tr><td class="l"><b>${esc(o.title)}</b><br><span class="muted">${esc(o.buyer)} · ${esc(o.sku || o.order)} · ${$c(o.total)}</span></td><td>${o.paid ? dayLabel(o.paid.slice(0, 10)) : "—"}</td><td>${o.ship_by ? (o.late ? `<span class="pill bad">Late · ${dayLabel(o.ship_by.slice(0, 10))}</span>` : dayLabel(o.ship_by.slice(0, 10))) : "—"}</td>
      <td class="l"><form data-form="ebship" data-order="${esc(o.order)}" style="display:flex;gap:6px;flex-wrap:wrap"><select class="in" name="carrier" style="width:auto"><option>USPS</option><option>UPS</option><option>FedEx</option></select><input class="in" name="tracking" placeholder="Tracking #" style="width:170px"><button class="btn gold sm">Shipped</button><div class="formerr" style="width:100%"></div></form></td></tr>`).join("")}</table><p class="muted" style="font-size:13px">Bought the label on eBay? Tracking is already there — just press Shipped if eBay still shows it unshipped.</p></div>` : '<div class="panel empty">Nothing to ship. ✓</div>';
  if (tab === "offers") h += offs.length ? `<div class="panel">${offs.map((o) => `<form class="card" data-form="eboffer" data-offer="${esc(o.offer_id)}" data-item="${esc(o.item_id)}" style="display:block"><div class="ttl">${esc(o.title)}</div><div class="meta">${esc(o.buyer)} offers <b>${$c(o.price)}</b> on ${$c(o.ask)}${o.expires ? " · expires " + dayLabel(o.expires.slice(0, 10)) : ""}</div>${o.message ? `<div style="margin-top:6px">${esc(o.message)}</div>` : ""}
      <div class="btns" style="margin-top:8px"><button class="btn gold sm" name="choice" value="Accept">Accept</button><button class="btn sm" name="choice" value="Decline">Decline</button><input class="in num" name="counter" placeholder="Counter $" style="width:110px"><button class="btn sm" name="choice" value="Counter">Counter</button></div><div class="formerr"></div></form>`).join("")}</div>` : '<div class="panel empty">No offers waiting. ✓</div>';
  if (tab === "numbers") h += ebayNumbers({ [s]: E }, [s]);
  return h;
};

function researchLinks(q) {
  const enc = encodeURIComponent(q || "");
  const ai = encodeURIComponent(`I'm listing this used item on eBay for a pawn shop: "${q}". What do recent eBay SOLD listings say it is worth (low, typical, high)? Suggest a 80-character eBay title and the item specifics buyers filter on.`);
  return `<div class="btns"><a class="btn sm" target="_blank" rel="noopener" href="https://www.ebay.com/sch/i.html?_nkw=${enc}&LH_Sold=1&LH_Complete=1">eBay sold prices</a><a class="btn sm" target="_blank" rel="noopener" href="https://www.google.com/search?q=${enc}">Google it</a><a class="btn sm" target="_blank" rel="noopener" href="https://claude.ai/new?q=${ai}">Ask AI</a></div>`;
}
function ebayListForm(s) {
  return `<form class="panel" data-form="eblist"><h2>List an item ${ib("ebay_list")}</h2>
    <div class="frow"><label class="f"><span>Bravo item # (from the tag)</span><input class="in" name="item_no" required autofocus></label><div class="f" style="align-self:end"><button type="button" class="btn" data-act="eblookup">Fill from Bravo</button></div></div>
    <div id="ebfill"></div></form>`;
}
function ebayFillFields(I) {
  const brand = I.brand && !new RegExp(I.brand, "i").test(I.desc) ? I.brand + " " : "", model = I.model && !new RegExp(I.model.replace(/[^\w]/g, "."), "i").test(I.desc) ? " " + I.model : "";
  const title = titleCase((brand + I.desc + model).replace(/\s+/g, " ").trim()).slice(0, 80);
  const floor = (I.cost || 0) * 1.16 + 12;
  return `<div class="msg info">From Bravo: <b>${esc(I.desc)}</b> · ${esc(I.cat)} · tag price ${$c(I.price)} · cost ${$c(I.cost)}${I.date ? " · in since " + esc(I.date) : ""}</div>
    ${researchLinks(title)}
    <label class="f" style="margin-top:10px"><span>eBay title (80 characters max) ${ib("ebay_title")}</span><input class="in" name="title" maxlength="80" value="${esc(title)}" required></label>
    <div class="frow"><label class="f"><span>Price</span><input class="in num" name="price" inputmode="decimal" value="${I.price || ""}" required data-floor="${floor.toFixed(2)}"></label>
    <label class="f"><span>Condition</span><select class="in" name="condition" required><option>Used — good</option><option>Used — like new</option><option>Used — fair</option><option>Open box</option><option>New</option><option>For parts</option></select></label>
    <label class="f"><span>Brand</span><input class="in" name="brand" value="${esc(titleCase(I.brand || ""))}"></label><label class="f"><span>Model</span><input class="in" name="model" value="${esc(I.model || "")}"></label></div>
    <div id="floorwarn" class="msg err" style="display:none"></div>
    <label class="f"><span>What comes with it, and any flaws</span><textarea class="in" name="note" rows="3" placeholder="Example: tool only, no battery or charger. Light scratches on the housing. Tested and works."></textarea></label>
    <label class="f"><span>Photos (up to 12) ${ib("ebay_photos")}</span><input type="file" accept="image/*" multiple data-act="photos"></label><div class="thumbs" id="thumbs"></div>
    <input type="hidden" name="cost" value="${I.cost || 0}"><input type="hidden" name="cat" value="${esc(I.cat || "")}">
    ${signBlock("emp", "Listed by", "pin", (S.data[ST()] || {}).roster)}
    <div class="formerr"></div><button class="btn primary big">Build the listing</button>
    <p class="muted" style="font-size:13px">The desk picks the eBay category, adds your store's shipping and return policies and checks the fees. You'll see it before it goes live.</p>`;
}
const LST = { requested: ["Building", "blue"], draft_again: ["Building", "blue"], draft: ["Ready to publish", "ok"], needs: ["Needs something", "bad"], publish: ["Publishing", "blue"], live: ["Live on eBay", "ok"], cancelled: ["Cancelled", ""], done: ["Listed", "ok"], open: ["Sample", ""] };
function ebayListings(L, s) {
  const mine = L.filter((e) => e.data.type === "To list" || e.kind === "ebay");
  if (!mine.length) return '<div class="panel empty">Nothing listed from Vortex yet. Use List an item.</div>';
  return `<div class="panel">${mine.map((e) => { const D = e.data, st = LST[e.status] || [e.status, ""];
    return `<div class="card" style="display:block"><div style="display:flex;gap:12px"><div class="main"><div class="ttl">${esc(D.item)} ${sampleTag(e)}</div><div class="meta">${esc(D.item_no || "")} · ${$c(D.price)} · ${esc(D.condition || "")}${D.category_name ? " · " + esc(D.category_name) : ""}${D.fees_est != null ? ` · listing fee ${$c(D.fees_est)} (eBay takes its sale fee when it sells)` : ""}${D.employee ? " · by " + esc(D.employee) : ""}</div></div><span class="pill ${st[1]}">${st[0]}</span></div>
      ${(D.photos || []).length ? `<div class="thumbs">${D.photos.map((id) => `<img src="/api/files/${id}" data-photo="${id}" alt="">`).join("")}</div>` : ""}
      ${e.status === "needs" ? `<form data-form="ebfix" data-id="${e.id}">${(D.problems || []).map((p) => `<div class="msg err">${esc(p)}</div>`).join("")}${(D.needs || []).map((n2) => `<label class="f"><span>${esc(n2)}</span><input class="in" name="spec_${esc(n2)}" required></label>`).join("")}<label class="f"><span>Title</span><input class="in" name="title" maxlength="80" value="${esc(D.item)}"></label><label class="f"><span>Price</span><input class="in num" name="price" value="${D.price}"></label><div class="formerr"></div><div class="btns"><button class="btn primary sm">Try again</button><button type="button" class="btn sm" data-act="ebcancel" data-id="${e.id}">Cancel</button></div></form>` : ""}
      ${e.status === "draft" ? `<div class="btns" style="margin-top:8px"><button class="btn gold" data-act="ebpublish" data-id="${e.id}">Publish to eBay</button><button class="btn sm" data-act="ebcancel" data-id="${e.id}">Cancel</button></div>${(D.warnings || []).length ? `<p class="muted" style="font-size:13px">${D.warnings.map(esc).join("<br>")}</p>` : ""}` : ""}
      ${e.status === "live" && D.url ? `<p style="margin:8px 0 0"><a href="${esc(D.url)}" target="_blank" rel="noopener">See it on eBay ↗</a></p>` : ""}</div>`; }).join("")}</div>`;
}
function ebayNumbers(stores, codes) {
  const m0 = monthKey(0), m1 = monthKey(-1);
  const row = (x, label) => { const a = (x.money || {})[m0] || {}, b = (x.money || {})[m1] || {}; return `<td>${$c(a.sales)}</td><td>${num(a.orders)}</td><td>${$c(b.sales)}</td><td>${a.fees != null ? $c(a.fees) : "—"}</td><td>${a.sales && a.fees != null ? pct(a.fees / a.sales, 1) : "—"}</td><td>${$c(a.ship)}</td><td>${esc((x.seller || {}).level || "—")}</td>`; };
  const tot = { money: { [m0]: {}, [m1]: {} } };
  codes.forEach((c) => [m0, m1].forEach((m) => { const v = ((stores[c] || {}).money || {})[m] || {}; ["sales", "orders", "fees", "ship"].forEach((k) => { tot.money[m][k] = (tot.money[m][k] || 0) + (v[k] || 0); }); if (v.sales && v.fees == null) tot.money[m].nofee = true; }));
  [m0, m1].forEach((m) => { if (tot.money[m].nofee) tot.money[m].fees = null; });
  return `<div class="panel"><h2>eBay numbers ${ib("ebay_numbers")}<span class="r">paid orders · ${monLabel(m0)} so far vs ${monLabel(m1)}</span></h2><table><tr>${codes.length > 1 ? "<th>Store</th>" : ""}<th>Sales this month</th><th>Orders</th><th>Last month</th><th>eBay fees</th><th>Fees %</th><th>Shipping paid by buyers</th><th>Seller level</th></tr>
    ${codes.map((c) => `<tr class="${codes.length > 1 ? "go" : ""}" ${codes.length > 1 ? `data-store="${c}" data-goto="#/ebay"` : ""}>${codes.length > 1 ? `<td>${dot(c)}<b>${NAMES[c]}</b></td>` : ""}${row(stores[c] || {})}</tr>`).join("")}
    ${codes.length > 1 ? `<tr class="total"><td>Company</td>${row(tot)}</tr>` : ""}</table><p class="muted" style="font-size:13px;margin:8px 0 0">Label costs aren't in eBay's order feed; they come from the monthly eBay statement.</p></div>`;
}

/* ── leadership: what each store owes eBay today, then the numbers */
async function ebayLead() {
  const [R, L] = await Promise.all([ebayData(""), api("/api/entries?kind=ebay&from=" + addDays(ymd(), -45))]);
  const st = R.stores || {};
  let h = pageTop("eBay", `Every store${R.built ? " · updated " + ageTxt(ageH(R.built)) + " ago" : ""} ${ib("ebay")}`);
  if (!R.built) h += '<div class="msg info">Waiting for the first sync from the store eBay accounts (every 10 minutes).</div>';
  h += `<div class="panel"><h2>To do by store<span class="r">click a store to open its eBay desk</span></h2><table><tr><th>Store</th><th>Messages waiting</th><th>Oldest</th><th>To ship</th><th>Late</th><th>Offers</th><th>Returns / cases</th><th>Listings in progress</th><th>Seller level</th></tr>
    ${STORES.map((s) => { const E = st[s] || {}, m = E.messages || [], sh = E.to_ship || [], late = sh.filter((o) => o.late).length, lw = L.entries.filter((e) => e.store === s && ["requested", "draft", "needs", "publish", "draft_again"].includes(e.status)).length;
      return `<tr class="go" data-store="${s}" data-goto="#/ebay"><td>${dot(s)}<b>${NAMES[s]}</b></td><td>${m.length ? `<span class="pill ${m.some((x) => ageH(x.received) > 24) ? "bad" : "warn"}">${m.length}</span>` : '<span class="pill ok">0</span>'}</td><td>${m[0] ? ageTxt(ageH(m[0].received)) : "—"}</td><td>${sh.length}</td><td>${late ? `<span class="pill bad">${late}</span>` : "0"}</td><td>${(E.offers || []).length}</td><td>${(E.notices || []).length ? `<span class="pill bad">${E.notices.length}</span>` : "0"}</td><td>${lw}</td><td>${esc((E.seller || {}).level || "—")}</td></tr>`; }).join("")}</table></div>`;
  h += ebayNumbers(st, STORES);
  const live = L.entries.filter((e) => e.kind === "ebay" && e.data.type === "To list").slice(0, 25);
  if (live.length) h += `<div class="panel"><h2>Listings from the stores</h2><table><tr><th>Sent</th><th>Store</th><th class="l">Item</th><th>Price</th><th>Status</th></tr>${live.map((e) => `<tr><td>${dayLabel(e.date)}${sampleTag(e)}</td><td>${dot(e.store)}${e.store}</td><td class="l"><b>${esc(e.data.item)}</b><br><span class="muted">${esc(e.data.item_no || "")}</span></td><td>${$c(e.data.price)}</td><td><span class="pill ${(LST[e.status] || [])[1] || ""}">${(LST[e.status] || [e.status])[0]}</span>${e.data.url ? ` <a href="${esc(e.data.url)}" target="_blank" rel="noopener">↗</a>` : ""}</td></tr>`).join("")}</table></div>`;
  return h;
}

/* ── interactions */
document.addEventListener("click", async (ev) => {
  const t = ev.target.closest("[data-act]"); if (!t) return;
  const a = t.dataset.act;
  if (a === "eblookup") {
    const f = t.closest("form"), out = f.querySelector("#ebfill"); formErr(f, "");
    try { const r = await api(`/api/item?store=${ST()}&no=${encodeURIComponent(f.elements.item_no.value)}`); S._photos = []; if (!S.data[ST()]) await getData(); out.innerHTML = ebayFillFields(r.item); }
    catch (e) { out.innerHTML = `<div class="msg err">${esc(e.message)}</div>`; }
  }
  if (a === "ebpublish") { if (!confirm("Publish this listing to eBay now?")) return; await api("/api/entries/" + t.dataset.id, { method: "PATCH", body: { status: "publish" } }); render(); }
  if (a === "ebcancel") { await api("/api/entries/" + t.dataset.id, { method: "PATCH", body: { status: "cancelled" } }); render(); }
});
document.addEventListener("input", (ev) => {
  if (ev.target.name === "price" && ev.target.dataset.floor) { const w = document.getElementById("floorwarn"), p = +ev.target.value || 0, fl = +ev.target.dataset.floor; w.style.display = p && p < fl ? "" : "none"; w.textContent = `Below ${$c(fl)} this sells at a loss after eBay fees and shipping supplies.`; }
});
document.addEventListener("keydown", (ev) => { if (ev.key === "Enter" && ev.target.name === "item_no" && ev.target.closest('form[data-form="eblist"]')) { ev.preventDefault(); ev.target.closest("form").querySelector('[data-act="eblookup"]').click(); } });
document.addEventListener("submit", async (ev) => {
  const f = ev.target.closest("form[data-form=eblist],form[data-form=ebreply],form[data-form=ebship],form[data-form=eboffer],form[data-form=ebfix]"); if (!f) return;
  ev.preventDefault(); ev.stopImmediatePropagation();
  const F = f.elements, s = ST(), btn = ev.submitter || f.querySelector("button:not([type=button])"); formErr(f, ""); if (btn) btn.disabled = true;
  try {
    if (f.dataset.form === "eblist") {
      if (!F.title) throw new Error("Press Fill from Bravo first.");
      if (!S._photos.length) throw new Error("Add at least one photo.");
      if (await ensurePin(s, F.emp_emp.value, F.emp_pin.value)) alert("PIN saved for " + F.emp_emp.value + ".");
      const photos = []; for (const u of S._photos) photos.push((await api("/api/files", { method: "POST", body: { data: u, store: s } })).id);
      const specifics = {}; if (F.brand.value.trim()) specifics.Brand = F.brand.value.trim(); if (F.model.value.trim()) { specifics.Model = F.model.value.trim(); specifics.MPN = F.model.value.trim(); }
      await api("/api/entries", { method: "POST", body: { kind: "ebay", store: s, data: { type: "To list", item: F.title.value.trim(), item_no: F.item_no.value.trim().toUpperCase(), price: +F.price.value.replace(/[$,]/g, ""), condition: F.condition.value, note: F.note.value.trim(), specifics, cost: +F.cost.value || 0, bravo_cat: F.cat.value, photos, employee: F.emp_emp.value, signoffs: [{ role: "listed by", employee: F.emp_emp.value, pin: F.emp_pin.value }] } } });
      S._photos = []; location.hash = "#/ebay/listings"; return render();
    }
    if (f.dataset.form === "ebfix") {
      const e = S._eb.L.find((x) => x.id === f.dataset.id), specifics = { ...(e.data.specifics || {}) };
      [...f.querySelectorAll("[name^=spec_]")].forEach((i) => { specifics[i.name.slice(5)] = i.value.trim(); });
      await api("/api/entries/" + e.id, { method: "PATCH", body: { status: "draft_again", data: { specifics, item: F.title.value.trim(), price: +F.price.value || e.data.price, needs: [], problems: [] } } });
      return render();
    }
    if (f.dataset.form === "ebreply") {
      const m = S._eb.E.messages.find((x) => x.id === f.dataset.id);
      await api("/api/entries", { method: "POST", body: { kind: "ebay_action", store: s, data: { action: "reply", msg_id: m.id, ext_id: m.ext_id, item_id: m.item_id, buyer: m.sender, body: F.body.value.trim() } } });
      return render();
    }
    if (f.dataset.form === "ebship") {
      await api("/api/entries", { method: "POST", body: { kind: "ebay_action", store: s, data: { action: "shipped", order: f.dataset.order, tracking: F.tracking.value.trim(), carrier: F.carrier.value } } });
      return render();
    }
    if (f.dataset.form === "eboffer") {
      const choice = (ev.submitter || {}).value;
      if (choice === "Counter" && !(+F.counter.value > 0)) throw new Error("Type your counter price.");
      await api("/api/entries", { method: "POST", body: { kind: "ebay_action", store: s, data: { action: "offer", offer_id: f.dataset.offer, item_id: f.dataset.item, choice, counter: +F.counter.value || null } } });
      return render();
    }
  } catch (e) { formErr(f, e.message); } finally { if (btn && document.body.contains(btn)) btn.disabled = false; }
}, true);
