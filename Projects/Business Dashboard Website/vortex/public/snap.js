"use strict";
/* Vortex phone camera (Joshua 12/2: "we just need EASY").
   On the store computer every photo spot gets two buttons:
     📱 Use my phone — shows a QR code; the phone opens a camera page (no login), each shot lands on the computer in seconds.
     📷 Webcam      — live camera right in the browser; on a phone this is the phone's own back camera.
   Photos already uploaded from a phone travel as "id:<file id>" so the forms' save code keeps working unchanged. */

/* photos that are already on the server skip the upload */
const _apiSnap = api;
api = async function (path, opt) {
  if (path === "/api/files" && opt && opt.body && typeof opt.body.data === "string" && opt.body.data.startsWith("id:")) return { ok: true, id: opt.body.data.slice(3) };
  return _apiSnap(path, opt);
};
const imgSrc = (u) => (u && u.startsWith("id:") ? "/api/files/" + u.slice(3) : u);
drawThumbs = function () {
  const el = document.getElementById("thumbs"); if (!el) return;
  if (S._rphotos && document.querySelector('form[data-form="ret3"]')) return drawRet();
  el.innerHTML = (S._photos || []).map((u, i) => `<span class="th"><img src="${imgSrc(u)}" alt=""><button type="button" data-act="rmphoto" data-i="${i}">✕</button></span>`).join("")
    + (S._photos && S._photos.length ? `<span class="muted" style="align-self:center;font-size:13px">${S._photos.length} photo${S._photos.length > 1 ? "s" : ""}</span>` : "");
};
function drawRet() {
  const el = document.getElementById("thumbs"); if (!el) return;
  el.innerHTML = ["receipt", "item"].map((k) => S._rphotos[k][0] ? `<div><img src="${imgSrc(S._rphotos[k][0])}" alt=""><div class="muted" style="font-size:12px;text-align:center">${k === "receipt" ? "Receipt ✓" : "Item ✓"}</div></div>` : `<div class="snapslot">${k === "receipt" ? "Receipt" : "Item"}<br><span class="faint">not yet</span></div>`).join("");
}
const isPhone = () => matchMedia("(pointer:coarse)").matches && Math.min(screen.width, screen.height) < 820;

/* ── put the buttons next to every photo input */
function snapBar(kind) {
  return `<div class="snapbar" data-kind="${kind}">${isPhone() ? "" : '<button type="button" class="btn gold" data-act="snapphone">📱 Use my phone</button>'}<button type="button" class="btn" data-act="snapcam">📷 ${isPhone() ? "Take photos" : "Webcam"}</button><span class="snapstat muted" style="font-size:13px"></span></div>`;
}
new MutationObserver(() => {
  const eb = document.querySelector('form[data-form="eblist"] input[data-act="photos"],form[data-form="deal"] input[data-act="photos"]');
  if (eb && !eb.closest("form").querySelector(".snapbar")) { eb.closest("label").insertAdjacentHTML("afterend", snapBar("ebay")); eb.closest("label").querySelector("span").insertAdjacentHTML("beforeend", ' <span class="faint" style="font-weight:400">— or pick files</span>'); }
  const rt = document.querySelector('form[data-form="ret3"]');
  if (rt && !rt.querySelector(".snapbar")) { rt.querySelector(".frow").insertAdjacentHTML("beforebegin", snapBar("return") + '<p class="muted" style="font-size:12.5px;margin:-4px 0 8px">Receipt first, then the item. Or use the two buttons below to pick files.</p>'); drawRet(); }
}).observe(document.documentElement, { childList: true, subtree: true });

/* ── add a photo (data URL or "id:") to whichever form is open */
function addPhoto(u, kind) {
  if (document.querySelector('form[data-form="ret3"]')) {
    const k = kind === "item" || kind === "receipt" ? kind : (!S._rphotos.receipt[0] ? "receipt" : "item");
    S._rphotos[k] = [u]; drawRet(); return;
  }
  S._photos = S._photos || [];
  if (S._photos.length >= 12) return;
  if (!S._photos.includes(u)) S._photos.push(u);
  drawThumbs();
}
function photoCount() { return document.querySelector('form[data-form="ret3"]') ? ["receipt", "item"].filter((k) => S._rphotos[k][0]).length : (S._photos || []).length; }

/* ── phone: QR code + live pickup */
async function startPhone(kind) {
  const form = document.querySelector('form[data-form="eblist"],form[data-form="ret3"],form[data-form="deal"]');
  const label = kind === "return" ? "Return" : form && form.dataset.form === "deal" ? "Deal of the week" : "eBay listing" + (form && form.elements.item_no && form.elements.item_no.value ? " · " + form.elements.item_no.value.toUpperCase() : "");
  const r = await api("/api/snap", { method: "POST", body: { purpose: kind, label, store: ST() } });
  const q = qrcode(0, "M"); q.addData(r.url); q.make();
  modal("Use your phone", `<div style="text-align:center"><div class="qrbox">${q.createSvgTag({ cellSize: 6, margin: 2 })}</div>
    <p style="font-size:16px;margin:10px 0 4px"><b>Point your phone's camera at this code</b> and tap the link.</p>
    <p class="muted" style="margin:0 0 10px">${kind === "return" ? "Take the receipt first, then the item." : "Take 8–12 photos: front, back, sides, model/serial label, and every scratch."} Each photo shows up here by itself.</p>
    <div id="snaplive" class="msg info">Waiting for the phone…</div>
    <div class="btns" style="justify-content:center;margin-top:12px"><button class="btn primary" data-act="closemodal">Done</button></div></div>`);
  pollSnap(r.token, form);
}
function pollSnap(token, form) {
  const seen = {}; let n = 0;
  const tick = async () => {
    if (!form || !document.body.contains(form)) return;
    try {
      const s = await _apiSnap("/api/snap/" + token);
      for (const f of s.files) if (!seen[f.id]) { seen[f.id] = 1; n++; addPhoto("id:" + f.id, f.kind); }
      const live = document.getElementById("snaplive"); if (live && n) { live.className = "msg ok"; live.textContent = `${n} photo${n > 1 ? "s" : ""} from the phone — keep going, or press Done.`; }
      const st = form.querySelector(".snapstat"); if (st && n) st.textContent = `📱 phone connected · ${photoCount()} photo${photoCount() === 1 ? "" : "s"}`;
    } catch (e) { if (/expired/.test(e.message)) return; }
    setTimeout(tick, 2000);
  };
  tick();
}

/* ── live camera (webcam on the computer, back camera on a phone) */
let camStream = null;
function stopCam() { if (camStream) camStream.getTracks().forEach((t) => t.stop()); camStream = null; }
async function openCamera(onShot, opts) {
  opts = opts || {};
  try {
    camStream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: { ideal: "environment" }, width: { ideal: 1920 }, height: { ideal: 1440 } }, audio: false });
  } catch (e) { return false; }
  const v = document.getElementById(opts.videoId || "camv"); v.srcObject = camStream; await v.play().catch(() => {});
  return true;
}
function grab(v) {
  const w = v.videoWidth, h = v.videoHeight; if (!w) return null;
  const k = Math.min(1, 1600 / Math.max(w, h)), c = document.createElement("canvas");
  c.width = Math.round(w * k); c.height = Math.round(h * k); c.getContext("2d").drawImage(v, 0, 0, c.width, c.height);
  let u = c.toDataURL("image/jpeg", 0.82); if (u.length > 1350000) u = c.toDataURL("image/jpeg", 0.65);
  return u;
}
async function startCam(kind) {
  modal(isPhone() ? "Take photos" : "Webcam", `<div class="cam"><video id="camv" playsinline muted></video><div id="camflash"></div></div>
    <div class="msg info" id="camhint" style="margin-top:10px">${kind === "return" ? (S._rphotos.receipt[0] ? "Now the item." : "First the receipt.") : "Front, back, sides, the model/serial label, and every scratch."}</div>
    <div class="btns" style="justify-content:center;margin-top:12px"><button class="btn primary big shutter" data-act="camshot" data-kind="${kind}">● Take photo</button><button class="btn" data-act="camdone">Done</button></div>
    <div class="muted" id="camcount" style="text-align:center;margin-top:8px"></div>`);
  if (!(await openCamera())) {
    document.querySelector(".cam").innerHTML = `<div class="msg err">The camera didn't open. Allow camera access for this site, or use ${isPhone() ? "the photo buttons on the form" : "📱 Use my phone"}.</div>`;
  }
}

/* ── the phone page (opened from the QR code; no login) */
async function renderSnap(token) {
  const app = document.getElementById("app");
  let s;
  try { s = await _apiSnap("/api/snap/" + token); } catch (e) { app.innerHTML = `<div class="snapph"><div class="msg err">${esc(e.message)}</div></div>`; return; }
  S._snap = { token, s, n: s.files.length, kinds: s.files.map((f) => f.kind) };
  const ret = s.purpose === "return";
  app.innerHTML = `<div class="snapph"><div class="snaphead"><div class="mark">V</div><div><b>${esc(s.name)}</b><br><span>${esc(s.label || "Photos")}</span></div></div>
    <div class="cam"><video id="camv" playsinline muted></video><div id="camflash"></div></div>
    <div id="snaphint" class="snaphint"></div>
    <div class="snapbtns"><button class="shutterbig" data-act="phshot" aria-label="Take photo"></button></div>
    <label class="btn" style="width:100%;justify-content:center;margin-top:10px">Or pick from photos<input type="file" accept="image/*" ${ret ? "" : "multiple"} data-act="phfile" style="display:none"></label>
    <div class="thumbs" id="phthumbs" style="margin-top:12px"></div>
    <p class="muted" style="font-size:13px;text-align:center">Photos go straight to the store computer. You can close this page when you're done.</p></div>`;
  snapHint();
  if (!(await openCamera())) {
    const cam = document.querySelector(".cam"); cam.style.background = "none"; cam.style.aspectRatio = "auto";
    cam.innerHTML = `<label class="btn primary big" style="width:100%;justify-content:center;padding:28px 0">📷 Take a photo<input type="file" accept="image/*" capture="environment" data-act="phfile" style="display:none"></label>`;
    document.querySelector(".snapbtns").style.display = "none";
  }
}
function snapHint() {
  const sn = S._snap, ret = sn.s.purpose === "return", el = document.getElementById("snaphint"); if (!el) return;
  if (ret) el.innerHTML = !sn.kinds.includes("receipt") ? "<b>Step 1 of 2:</b> the Bravo return receipt" : !sn.kinds.includes("item") ? "<b>Step 2 of 2:</b> the item" : "<b>All done ✓</b> — go back to the computer.";
  else el.innerHTML = sn.n ? `<b>${sn.n} photo${sn.n > 1 ? "s" : ""}</b> sent · aim for 8–12 (front, back, sides, label, flaws)` : "Front, back, sides, the model/serial label, and every scratch.";
}
async function phoneSend(u) {
  const sn = S._snap, ret = sn.s.purpose === "return";
  const kind = ret ? (!sn.kinds.includes("receipt") ? "receipt" : "item") : "";
  const th = document.getElementById("phthumbs"), slot = document.createElement("span");
  slot.className = "th up"; slot.innerHTML = `<img src="${u}" alt="">`; th.prepend(slot);
  try {
    await _apiSnap("/api/snap/" + sn.token + "/photo", { method: "POST", body: { data: u, kind } });
    sn.n++; sn.kinds.push(kind); slot.classList.remove("up");
  } catch (e) { slot.classList.add("bad"); slot.title = e.message; alert(e.message); }
  snapHint();
}
function flash() { const f = document.getElementById("camflash"); if (f) { f.classList.remove("go"); void f.offsetWidth; f.classList.add("go"); } }

document.addEventListener("click", async (ev) => {
  const t = ev.target.closest("[data-act]"); if (!t) return;
  const a = t.dataset.act;
  if (a === "snapphone") { try { await startPhone(t.closest(".snapbar").dataset.kind); } catch (e) { alert(e.message); } }
  if (a === "snapcam") startCam(t.closest(".snapbar").dataset.kind);
  if (a === "camshot") { const u = grab(document.getElementById("camv")); if (!u) return; flash(); addPhoto(u); const c = document.getElementById("camcount"); if (c) c.textContent = `${photoCount()} photo${photoCount() === 1 ? "" : "s"}`;
    if (t.dataset.kind === "return") { const hnt = document.getElementById("camhint"); if (S._rphotos.receipt[0] && S._rphotos.item[0]) { stopCam(); closeModal(); } else if (hnt) hnt.textContent = "Now the item."; } }
  if (a === "camdone" || a === "closemodal") stopCam();
  if (a === "phshot") { const u = grab(document.getElementById("camv")); if (!u) return; flash(); if (navigator.vibrate) navigator.vibrate(30); phoneSend(u); }
}, true);
document.addEventListener("change", async (ev) => {
  const t = ev.target; if (t.dataset.act !== "phfile" || !t.files) return;
  for (const f of [...t.files].slice(0, 24)) { try { await phoneSend(await shrink(f)); } catch (e) { alert(e.message); } }
  t.value = "";
});
/* closing the modal any other way also releases the camera */
new MutationObserver(() => { if (camStream && !document.getElementById("camv")) stopCam(); }).observe(document.documentElement, { childList: true, subtree: true });
