"use strict";
/* Vortex: Store screens — the 65" counter TVs. Leadership edits the slides, which stores see each one, run dates,
   and each store's on/off hours. Each store's TV (Fire TV stick + Fully Kiosk) opens /screen#<token>. */

ICON.screens = '<rect x="2" y="4" width="20" height="13" rx="2"/><path d="M8 21h8M12 17v4"/>';
const _navItemsBase = navItems;
navItems = function () {
  const G = _navItemsBase();
  if (!ST() && isLead()) { const tm = G.find((g) => g[0] === "Task management"); if (tm) tm[1].push(["screens", "Store screens"]); }
  return G;
};

const SX = { cfg: null, dirty: false };
const SX_THEMES = [["navy", "Navy"], ["gold", "Gold"], ["red", "Red"], ["green", "Green"], ["photo", "Photo background"]];
const DOW = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
const sxUrl = (s) => `${location.origin}/screen#${SX.cfg.tokens[s]}`;

PAGES.screens = async () => {
  if (!isLead()) return pageTop("Store screens") + '<div class="panel empty">Leadership only.</div>';
  SX.cfg = await api("/api/signage"); SX.dirty = false;
  return sxPage();
};
function sxPage() {
  const c = SX.cfg, d = ymd();
  let h = pageTop("Store screens", "The TVs behind each counter. Changes show on the TVs within 5 minutes.",
    `<button class="btn primary" data-sx="save">Save changes</button>`);
  h += `<div class="panel"><h2>Slides<span class="r"><button class="btn" data-sx="add">+ New slide</button></span></h2>
    <div class="sxlist">${c.slides.map((x, i) => sxCard(x, i, d)).join("") || '<div class="empty">No slides yet.</div>'}</div></div>`;
  h += `<div class="panel"><h2>Store hours<span class="r faint">screens go dark outside these hours</span></h2><table>
    <tr><th class="l">Store</th><th>Opens</th><th>Closes</th><th class="l">Open days</th><th class="l">Screen link (put this in the TV stick)</th></tr>
    ${STORES.map((s) => { const hr = c.hours[s] || { open: "09:00", close: "18:00", days: [] }; return `<tr><td class="l">${dot(s)}<b>${NAMES[s]}</b></td>
      <td><input class="in" type="time" value="${hr.open}" data-sxh="${s}" data-k="open" style="width:auto"></td>
      <td><input class="in" type="time" value="${hr.close}" data-sxh="${s}" data-k="close" style="width:auto"></td>
      <td class="l">${DOW.map((n, k) => `<label style="margin-right:6px;white-space:nowrap"><input type="checkbox" data-sxd="${s}" value="${k}" ${hr.days.includes(k) ? "checked" : ""}> ${n}</label>`).join("")}</td>
      <td class="l"><a href="${sxUrl(s)}" target="_blank">Preview</a> · <button class="btn" data-act="copy" data-v="${sxUrl(s)}">Copy link</button></td></tr>`; }).join("")}
  </table></div>`;
  return h + `<style>
    .sxlist{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:14px}
    .sxc{border:1px solid var(--line,#ddd);border-radius:10px;overflow:hidden;background:var(--card,#fff)}
    .sxc.off{opacity:.55}
    .sxp{aspect-ratio:16/9;padding:6% 7%;display:flex;flex-direction:column;justify-content:center;box-sizing:border-box;background-size:cover;background-position:center;position:relative}
    .sxp h3{margin:0 0 4px;font-size:26px;line-height:1;font-weight:800}.sxp p{margin:0 0 8px;font-size:12px}.sxp span{font-size:11px;font-weight:700;padding:3px 9px;border-radius:99px;align-self:flex-start}
    .sxp.t-navy{background:radial-gradient(ellipse at 80% 20%,#1d3157,#0F1A2E 65%);color:#fff}.sxp.t-navy span{background:#D4A017;color:#0F1A2E}
    .sxp.t-gold{background:radial-gradient(ellipse at 80% 20%,#f2cf5b,#C99A12 70%);color:#0F1A2E}.sxp.t-gold span{background:#0F1A2E;color:#F2CF5B}
    .sxp.t-red{background:radial-gradient(ellipse at 80% 20%,#c7323a,#7d1016 70%);color:#fff}.sxp.t-red span{background:#fff;color:#7d1016}
    .sxp.t-green{background:radial-gradient(ellipse at 80% 20%,#2f8f5b,#0f4d2c 70%);color:#fff}.sxp.t-green span{background:#fff;color:#0f4d2c}
    .sxp.t-photo{color:#fff;background-color:#333}.sxp.t-photo::before{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(0,0,0,.7),rgba(0,0,0,.1))}.sxp.t-photo>*{position:relative}.sxp.t-photo span{background:#D4A017;color:#0F1A2E}
    .sxf{padding:10px 12px;display:grid;gap:6px}.sxf .in{width:100%;box-sizing:border-box}.sxf .row{display:flex;gap:6px;align-items:center;flex-wrap:wrap}
    .sxf .row .in{width:auto;flex:1}.sxtag{font-size:11px;padding:2px 7px;border-radius:99px;background:#eef;margin-left:6px}
  </style>`;
}
function sxCard(x, i, d) {
  const live = x.on !== false && (!x.start || x.start <= d) && (!x.end || x.end >= d);
  const img = x.theme === "photo" && x.img ? `style="background-image:url('/api/screen/${SX.cfg.tokens.CUL}/img/${x.img}')"` : "";
  return `<div class="sxc ${live ? "" : "off"}">
    <div class="sxp t-${x.theme}" ${img}><h3>${esc(x.title) || "Title"}</h3>${x.sub ? `<p>${esc(x.sub)}</p>` : ""}${x.cta ? `<span>${esc(x.cta)}</span>` : ""}</div>
    <div class="sxf">
      <div><b>Slide ${i + 1}</b><span class="sxtag">${live ? "showing" : x.on === false ? "turned off" : x.start > d ? "starts " + dayLabel(x.start) : "ended"}</span></div>
      <input class="in" placeholder="Headline" value="${esc(x.title)}" data-sxi="${i}" data-k="title">
      <input class="in" placeholder="Line under it" value="${esc(x.sub)}" data-sxi="${i}" data-k="sub">
      <input class="in" placeholder="Button text (optional)" value="${esc(x.cta)}" data-sxi="${i}" data-k="cta">
      <div class="row"><select class="in" data-sxi="${i}" data-k="theme">${SX_THEMES.map(([v, n]) => `<option value="${v}" ${x.theme === v ? "selected" : ""}>${n}</option>`).join("")}</select>
        ${x.theme === "photo" ? `<label class="btn">Picture…<input type="file" accept="image/*" data-sximg="${i}" hidden></label>` : ""}
        <input class="in num" type="number" min="5" max="60" value="${x.secs || 10}" data-sxi="${i}" data-k="secs" title="Seconds on screen" style="max-width:70px"> sec</div>
      <div class="row"><span class="faint">Show</span><input class="in" type="date" value="${x.start || ""}" data-sxi="${i}" data-k="start"><span class="faint">to</span><input class="in" type="date" value="${x.end || ""}" data-sxi="${i}" data-k="end"></div>
      <div class="row">${STORES.map((s) => `<label style="white-space:nowrap"><input type="checkbox" data-sxs="${i}" value="${s}" ${!x.stores.length || x.stores.includes(s) ? "checked" : ""}> ${NAMES[s]}</label>`).join("")}</div>
      <div class="row"><label><input type="checkbox" data-sxon="${i}" ${x.on !== false ? "checked" : ""}> On</label><span class="grow"></span>
        <button class="btn" data-sx="up" data-i="${i}" ${i ? "" : "disabled"}>↑</button><button class="btn" data-sx="down" data-i="${i}">↓</button><button class="btn" data-sx="del" data-i="${i}">Remove</button></div>
    </div></div>`;
}
function sxRedraw() { const m = document.getElementById("main"); if (m) m.innerHTML = sxPage(); }

document.addEventListener("click", async (ev) => {
  const t = ev.target.closest("[data-sx]"); if (!t || !SX.cfg) return;
  const a = t.dataset.sx, i = +t.dataset.i, L = SX.cfg.slides;
  if (a === "add") { L.push({ id: Math.random().toString(36).slice(2, 10), title: "New slide", sub: "", cta: "", theme: "navy", stores: [], start: "", end: "", img: "", secs: 10, on: true }); SX.dirty = true; return sxRedraw(); }
  if (a === "del") { if (confirm("Remove this slide?")) { L.splice(i, 1); SX.dirty = true; sxRedraw(); } return; }
  if (a === "up" && i > 0) { [L[i - 1], L[i]] = [L[i], L[i - 1]]; SX.dirty = true; return sxRedraw(); }
  if (a === "down" && i < L.length - 1) { [L[i + 1], L[i]] = [L[i], L[i + 1]]; SX.dirty = true; return sxRedraw(); }
  if (a === "save") {
    t.disabled = true; t.textContent = "Saving…";
    try { SX.cfg = await api("/api/signage", { method: "POST", body: { slides: SX.cfg.slides, hours: SX.cfg.hours } }); SX.dirty = false; sxRedraw();
      const b = document.querySelector('[data-sx="save"]'); if (b) { b.textContent = "Saved ✓"; setTimeout(() => { b.textContent = "Save changes"; }, 2500); } }
    catch (e) { alert(e.message); t.disabled = false; t.textContent = "Save changes"; }
  }
});
document.addEventListener("change", async (ev) => {
  const el = ev.target; if (!SX.cfg) return;
  const L = SX.cfg.slides;
  if (el.dataset.sxi != null) { const x = L[+el.dataset.sxi]; x[el.dataset.k] = el.dataset.k === "secs" ? +el.value : el.value; SX.dirty = true; if (el.dataset.k === "theme") sxRedraw(); }
  if (el.dataset.sxs != null) { const x = L[+el.dataset.sxs]; const all = [...document.querySelectorAll(`[data-sxs="${el.dataset.sxs}"]`)].filter((c) => c.checked).map((c) => c.value); x.stores = all.length === STORES.length ? [] : all; SX.dirty = true; }
  if (el.dataset.sxon != null) { L[+el.dataset.sxon].on = el.checked; SX.dirty = true; }
  if (el.dataset.sxh) { SX.cfg.hours[el.dataset.sxh][el.dataset.k] = el.value; SX.dirty = true; }
  if (el.dataset.sxd) { const s = el.dataset.sxd; SX.cfg.hours[s].days = [...document.querySelectorAll(`[data-sxd="${s}"]`)].filter((c) => c.checked).map((c) => +c.value); SX.dirty = true; }
  if (el.dataset.sximg != null && el.files[0]) {
    try { const data = await shrink(el.files[0]); const r = await api("/api/signage/img", { method: "POST", body: { data } }); L[+el.dataset.sximg].img = r.id; SX.dirty = true; sxRedraw(); }
    catch (e) { alert(e.message); }
  }
});
document.addEventListener("input", (ev) => {
  const el = ev.target; if (!SX.cfg || el.dataset.sxi == null || !["title", "sub", "cta"].includes(el.dataset.k)) return;
  SX.cfg.slides[+el.dataset.sxi][el.dataset.k] = el.value; SX.dirty = true;
  const card = el.closest(".sxc"), p = card && card.querySelector(".sxp"), x = SX.cfg.slides[+el.dataset.sxi];
  if (p) p.innerHTML = `<h3>${esc(x.title) || "Title"}</h3>${x.sub ? `<p>${esc(x.sub)}</p>` : ""}${x.cta ? `<span>${esc(x.cta)}</span>` : ""}`;
});
window.addEventListener("beforeunload", (e) => { if (SX.dirty && location.hash.startsWith("#/screens")) { e.preventDefault(); e.returnValue = ""; } });
