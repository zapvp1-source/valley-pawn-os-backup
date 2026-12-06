"use strict";
/* Vortex Academy — lessons play inside Vortex; results recorded per employee (PIN sign-in). */
const LEVELS = { 1: "Welcome & Rules of the Road", 2: "Open, Close, Count", 3: "The Loan", 4: "Buying & Pricing", 5: "Gold, Jewelry, Stones", 6: "Firearms", 7: "Sell & Serve", 8: "Advanced", M: "Manager Track" };
const NEWHIRE_DUE = { 1: 3, 2: 7, 3: 14, 4: 21, 5: 28, 6: 28, 7: 45, 8: 90, M: 60 };
const isMgr = (p) => /manager/i.test((p && p.title) || "");
const lvKey = (l) => (l.id.startsWith("M") ? "M" : String(l.level));

async function academyData(store) { return api("/api/academy" + (store ? "?store=" + store : "")); }
function pathFor(A, person) {
  const keys = ["1", "2", "3", "4", "5", "6", "7", "8"].concat(isMgr(person) ? ["M"] : []);
  return keys.map((k) => ({ key: k, name: LEVELS[k], lessons: A.catalog.filter((l) => lvKey(l) === k).sort((a, b) => a.order - b.order) }));
}
function dueFor(A, person, key) {
  if (!A.start) return null;
  const start = A.start, hire = person.hire_date;
  if (hire && hire >= start) return addDays(hire, NEWHIRE_DUE[key]);
  if (key === "M") return addDays(start, 56);
  if (key === "8") return addDays(start, 90);
  return addDays(start, 7 * +key);
}
function personState(A, person) {
  const P = {}, F = {};
  A.progress.filter((r) => r.store === person.store && r.employee === person.name).forEach((r) => { P[r.lesson] = r; });
  A.floorchecks.filter((r) => r.store === person.store && r.employee === person.name).forEach((r) => { F[r.lesson] = r; });
  const levels = pathFor(A, person).map((lv) => {
    const n = lv.lessons.length, passed = lv.lessons.filter((l) => P[l.id] && P[l.id].status === "passed").length;
    const fcNeed = lv.lessons.filter((l) => l.floor_check && P[l.id] && P[l.id].status === "passed" && !F[l.id]);
    const done = passed === n && !lv.lessons.some((l) => l.floor_check && !F[l.id]);
    return { ...lv, n, passed, fcNeed, done, due: dueFor(A, person, lv.key) };
  });
  const scores = Object.values(P).filter((r) => r.best).map((r) => r.best);
  const firstTry = Object.values(P).filter((r) => r.status === "passed" && r.attempts <= 1).length, passedN = Object.values(P).filter((r) => r.status === "passed").length;
  const cur = levels.find((l) => !l.done);
  const overdue = levels.filter((l) => !l.done && l.due && l.due < ymd());
  const last = Object.values(P).map((r) => r.updated_at).sort().pop();
  return { P, F, levels, cur, overdue, avg: scores.length ? sum(scores) / scores.length : null, firstTry: passedN ? firstTry / passedN : null, passedN,
    total: levels.reduce((t, l) => t + l.n, 0), fcPending: levels.reduce((t, l) => t + l.fcNeed.length, 0), last,
    status: !A.start ? "notlaunched" : overdue.length ? "overdue" : !passedN ? "notstarted" : (cur && cur.due && cur.due <= addDays(ymd(), 2)) ? "due" : "ontrack" };
}
const STATUS_PILL = { overdue: '<span class="pill bad">Overdue</span>', due: '<span class="pill warn">Due soon</span>', ontrack: '<span class="pill ok">On track</span>', notstarted: '<span class="pill warn">Not started</span>', notlaunched: '<span class="faint">—</span>' };
function unlocked(st, lv, idx, levels) {
  const li = levels.indexOf(lv);
  if (lv.key !== "M" && li > 0 && levels[li - 1].key !== "M" && levels[li - 1].passed < levels[li - 1].n) return false;
  if (lv.key === "M" && levels.filter((l) => l.key === "1").some((l) => l.passed < l.n)) return false;
  return idx === 0 || (st.P[lv.lessons[idx - 1].id] && st.P[lv.lessons[idx - 1].id].status === "passed");
}

/* ── store: who's training */
PAGES.academy = async (args) => {
  const s = ST();
  if (!s) return PAGES.training(args);
  const A = await academyData(s); S._A = A;
  const team = A.staff.filter((p) => p.store === s);
  if (S.learner && S.learner.store === s && team.some((p) => p.name === S.learner.name)) return learnerPage(A, team.find((p) => p.name === S.learner.name));
  let h = pageTop("Academy", `${NAMES[s]} · training on the clock, at the store ${ib("academy")}`);
  if (!A.start) h += '<div class="msg info">The Academy launch date isn\'t set yet, so nothing is due. Lessons can still be taken.</div>';
  h += `<div class="panel"><h2>Who's training? <span class="r">tap your name, then type your PIN</span></h2><div class="people">${team.map((p) => { const st = personState(A, p);
    return `<button class="person" data-act="learn" data-n="${esc(p.name)}"><b>${esc(p.name)}</b><span class="muted">${esc(p.title)}</span><div class="bar" style="margin:8px 0 4px"><i style="width:${(st.passedN / st.total * 100).toFixed(0)}%;background:var(--good)"></i></div><span class="muted" style="font-size:12.5px">${st.passedN} of ${st.total} lessons · ${st.cur ? "Level " + st.cur.key : "Certified ✓"}</span> ${STATUS_PILL[st.status]}</button>`; }).join("")}</div></div>`;
  const pend = [];
  team.forEach((p) => { const st = personState(A, p); st.levels.forEach((lv) => lv.fcNeed.forEach((l) => pend.push({ p, l }))); });
  h += `<div class="panel"><h2>Floor Checks waiting ${ib("floor_check")} <span class="pill ${pend.length ? "warn" : "ok"}">${pend.length}</span><span class="r">the manager watches, then signs with their PIN</span></h2>${pend.length ? pend.map(({ p, l }) => `<div class="card"><div class="main"><div class="ttl">${esc(p.name)} — ${esc(l.id)} ${esc(l.title)}</div><div class="meta" style="white-space:normal">${esc(l.floor_check)}</div></div><button class="btn gold sm" data-act="fc" data-e="${esc(p.name)}" data-l="${l.id}">Sign</button></div>`).join("") : '<div class="empty">Nothing waiting.</div>'}</div>`;
  h += teamTable(A, team, false);
  return h;
};
function teamTable(A, people, showStore) {
  return `<div class="panel"><h2>Team progress</h2><table><tr>${showStore ? "<th>Store</th>" : ""}<th class="l">Name</th><th>Hired</th><th>Working on</th><th>Lessons passed</th><th>Avg score</th><th>Passed first try</th><th>Floor Checks waiting</th><th>Status</th></tr>
    ${people.map((p) => { const st = personState(A, p);
      return `<tr class="go" data-go="#/training/${p.store}/${encodeURIComponent(p.name)}">${showStore ? `<td>${dot(p.store)}${p.store}</td>` : ""}<td class="l"><b>${esc(p.name)}</b><br><span class="muted">${esc(p.title)}</span></td><td>${p.hire_date ? dayLabel(p.hire_date) : '<span class="faint">—</span>'}</td><td>${st.cur ? `Level ${st.cur.key}${st.cur.due ? `<br><span class="muted">due ${dayLabel(st.cur.due)}</span>` : ""}` : '<span class="pill ok">Certified</span>'}</td><td>${st.passedN} / ${st.total}</td><td>${st.avg != null ? st.avg.toFixed(0) + "%" : "—"}</td><td>${pct(st.firstTry)}</td><td>${st.fcPending ? `<span class="pill warn">${st.fcPending}</span>` : "0"}</td><td>${STATUS_PILL[st.status]}</td></tr>`; }).join("")}</table></div>`;
}

/* ── learner's own path */
function learnerPage(A, p) {
  const st = personState(A, p);
  let h = pageTop(`${esc(p.name)}'s Academy`, `${esc(p.title)} · ${st.passedN} of ${st.total} lessons passed ${ib("academy")}`, `<button class="btn" data-act="learnout">Done training — sign out</button>`);
  h += st.levels.map((lv) => {
    return `<div class="panel"><h2>${lv.key === "M" ? "Manager Track" : "Level " + lv.key} — ${esc(lv.name)} <span class="pill ${lv.done ? "ok" : lv.passed ? "blue" : ""}">${lv.passed} / ${lv.n}</span>${lv.due && !lv.done ? `<span class="r ${lv.due < ymd() ? "down" : ""}">due ${dayLabel(lv.due)}</span>` : ""}</h2>
      ${lv.lessons.map((l, i) => { const r = st.P[l.id], open = unlocked(st, lv, i, st.levels), fc = l.floor_check ? (st.F[l.id] ? `<span class="pill ok">Floor Check ✓ ${esc(st.F[l.id].manager)}</span>` : r && r.status === "passed" ? '<span class="pill warn">Floor Check waiting</span>' : '<span class="pill">+ Floor Check</span>') : "";
        return `<div class="lesson ${open ? "" : "locked"}"><div class="main"><b>${esc(l.title)}</b><span class="muted"> · ${l.minutes || "?"} min</span><div class="meta">${r ? (r.status === "passed" ? `<span class="up">Passed ${r.best}%</span>` : `Best ${r.best || 0}% · try again`) : open ? "Ready" : "Locked — finish the one before it"} ${fc}</div></div>
          ${open ? `<button class="btn ${r && r.status === "passed" ? "" : "primary"} sm" data-act="play" data-l="${l.id}">${r && r.status === "passed" ? "Review" : r ? "Try again" : "Start"}</button>` : '<span class="faint">🔒</span>'}</div>`; }).join("")}</div>`;
  }).join("");
  return h;
}

/* ── leadership: company tracker + person detail */
PAGES.training = async (args) => {
  const A = await academyData(args && args[0] && isLead() ? "" : ST()); S._A = A;
  if (args && args[0] && args[1]) return personPage(A, args[0], decodeURIComponent(args[1]));
  const people = A.staff.filter((p) => !ST() || p.store === ST());
  const sts = people.map((p) => personState(A, p));
  let h = pageTop("Training", `Valley Pawn Academy · every store ${ib("training")}`);
  h += `<div class="panel" style="display:flex;gap:16px;align-items:center;flex-wrap:wrap"><div><b>Academy launch date</b> ${ib("academy_start")}<div class="muted" style="font-size:13px">Due dates count from here for current staff, and from the hire date for anyone hired after it.</div></div><div class="grow"></div><input type="date" class="in" style="width:auto" value="${A.start || ""}" data-act="astart"><button class="btn sm" data-act="astartsave">Save</button></div>`;
  h += `<div class="tiles">
    <div class="tile"><div class="k">People in the Academy</div><div class="v">${people.length}</div><div class="d">${sts.filter((x) => !x.cur).length} certified</div></div>
    <div class="tile"><div class="k">Overdue</div><div class="v ${sts.some((x) => x.status === "overdue") ? "down" : ""}">${sts.filter((x) => x.status === "overdue").length}</div></div>
    <div class="tile"><div class="k">Floor Checks waiting</div><div class="v">${sum(sts.map((x) => x.fcPending))}</div><div class="d">on the managers</div></div>
    <div class="tile"><div class="k">Lessons passed</div><div class="v">${sum(sts.map((x) => x.passedN))}</div><div class="d">of ${sum(sts.map((x) => x.total))}</div></div>
    <div class="tile"><div class="k">Average score</div><div class="v">${(() => { const v = sts.filter((x) => x.avg != null); return v.length ? (sum(v.map((x) => x.avg)) / v.length).toFixed(0) + "%" : "—"; })()}</div></div></div>`;
  h += teamTable(A, people, true);
  h += `<div class="panel"><h2>Lesson library <span class="r">preview any lesson — previews are not recorded</span></h2>${Object.keys(LEVELS).map((k) => { const L = A.catalog.filter((l) => lvKey(l) === k).sort((a, b) => a.order - b.order);
    return `<details><summary><b>${k === "M" ? "Manager Track" : "Level " + k}</b> — ${LEVELS[k]} <span class="muted">(${L.length} lessons, ${sum(L.map((l) => l.minutes || 0))} min)</span></summary>${L.map((l) => `<div class="lesson"><div class="main"><b>${esc(l.id)} ${esc(l.title)}</b><span class="muted"> · ${l.minutes || "?"} min${l.floor_check ? " · Floor Check" : ""}</span></div><button class="btn sm" data-act="preview" data-l="${l.id}">Preview</button></div>`).join("")}</details>`; }).join("")}</div>`;
  return h;
};
function personPage(A, store, name) {
  const p = A.staff.find((x) => x.store === store && x.name === name);
  if (!p) return pageTop("Training") + '<div class="panel empty">Not found.</div>';
  const st = personState(A, p);
  let h = pageTop(esc(name), `${NAMES[store]} · ${esc(p.title)} · ${p.hire_date ? "hired " + dayLabel(p.hire_date) : "no hire date"} ${STATUS_PILL[st.status]}`, `<a class="btn sm" href="#/${isLead() && !ST() ? "training" : "academy"}">← Back</a>`);
  if (isLead()) h += `<div class="panel" style="display:flex;gap:12px;align-items:center"><span><b>Hire date</b> <span class="muted">(if Gusto doesn't have it yet)</span></span><div class="grow"></div><input type="date" class="in" style="width:auto" value="${p.hire_date || ""}" data-act="hire" data-s="${store}" data-n="${esc(name)}"></div>`;
  h += st.levels.map((lv) => `<div class="panel"><h2>${lv.key === "M" ? "Manager Track" : "Level " + lv.key} — ${esc(lv.name)} <span class="pill ${lv.done ? "ok" : lv.passed ? "blue" : ""}">${lv.passed} / ${lv.n}</span>${lv.due ? `<span class="r ${!lv.done && lv.due < ymd() ? "down" : ""}">due ${dayLabel(lv.due)}</span>` : ""}</h2>
    <table><tr><th class="l">Lesson</th><th>Result</th><th>Best</th><th>Tries</th><th>Passed on</th><th class="l">Floor Check</th></tr>${lv.lessons.map((l) => { const r = st.P[l.id], f = st.F[l.id];
      return `<tr><td class="l">${esc(l.id)} ${esc(l.title)}</td><td>${r ? (r.status === "passed" ? '<span class="pill ok">Passed</span>' : '<span class="pill warn">Not yet</span>') : '<span class="faint">—</span>'}</td><td>${r && r.best ? r.best + "%" : "—"}</td><td>${r ? r.attempts || 0 : "—"}</td><td>${r && r.first_pass ? dayLabel(r.first_pass.slice(0, 10)) : "—"}</td><td class="l">${l.floor_check ? (f ? `✓ ${esc(f.manager)} · ${dayLabel(f.at.slice(0, 10))}` : r && r.status === "passed" ? `<span class="pill warn">Waiting</span>${isLead() ? ` <button class="btn sm" data-act="fc" data-e="${esc(name)}" data-l="${l.id}" data-s="${store}">Sign</button>` : ""}` : '<span class="faint">after the test</span>') : ""}</td></tr>`; }).join("")}</table></div>`).join("");
  return h;
}

/* ── player with SCORM 1.2 bridge */
function openPlayer(lesson, preview) {
  const l = S._A.catalog.find((x) => x.id === lesson);
  const cmi = { "cmi.core.lesson_status": "not attempted", "cmi.suspend_data": "", "cmi.core.score.raw": "", "cmi.core.entry": "ab-initio", "cmi.core.student_name": preview ? "Preview" : S.learner.name, "cmi.core.student_id": preview ? "preview" : S.learner.name, "cmi.core.lesson_mode": preview ? "browse" : "normal", "cmi.core.credit": preview ? "no-credit" : "credit" };
  let sent = "";
  const send = (final) => {
    if (preview) return;
    const st = cmi["cmi.core.lesson_status"], key = st + "|" + cmi["cmi.core.score.raw"] + "|" + cmi["cmi.suspend_data"];
    if (key === sent && !final) return;
    const attempt = (st === "passed" || st === "failed") && sent.split("|")[1] !== cmi["cmi.core.score.raw"];
    sent = key;
    fetch("/api/academy/result", { method: "POST", keepalive: true, credentials: "same-origin", headers: { "content-type": "application/json" }, body: JSON.stringify({ token: S.learner.token, lesson, status: st, score: cmi["cmi.core.score.raw"], suspend: cmi["cmi.suspend_data"], attempt }) }).catch(() => {});
  };
  window.API = { LMSInitialize: () => "true", LMSFinish: () => { send(true); return "true"; }, LMSGetValue: (k) => cmi[k] != null ? String(cmi[k]) : "", LMSSetValue: (k, v) => { cmi[k] = v; return "true"; },
    LMSCommit: () => { send(false); return "true"; }, LMSGetLastError: () => "0", LMSGetErrorString: () => "", LMSGetDiagnostic: () => "" };
  const go = () => {
    const el = document.createElement("div"); el.id = "player";
    el.innerHTML = `<div class="ph"><b>${esc(l.id)} ${esc(l.title)}</b><span class="muted" style="color:#aeb8cb">${preview ? "Preview — not recorded" : esc(S.learner.name)}</span><div class="grow"></div><button class="btn sm" data-act="closeplayer">Close lesson</button></div><iframe src="/academy/${l.id}/index.html" allow="autoplay"></iframe>`;
    document.body.appendChild(el); document.body.style.overflow = "hidden";
  };
  if (preview) return go();
  api(`/api/academy/suspend?token=${S.learner.token}&lesson=${lesson}`).then((r) => { cmi["cmi.suspend_data"] = r.suspend || ""; cmi["cmi.core.lesson_status"] = r.status || "not attempted"; if (r.suspend) cmi["cmi.core.entry"] = "resume"; sent = cmi["cmi.core.lesson_status"] + "||" + cmi["cmi.suspend_data"]; go(); })
    .catch((e) => { if (/PIN/.test(e.message)) { S.learner = null; alert("Your training sign-in timed out. Tap your name and type your PIN again."); render(); } else alert(e.message); });
}
function closePlayer() { const el = document.getElementById("player"); if (!el) return; try { const w = el.querySelector("iframe").contentWindow; w.dispatchEvent(new Event("pagehide")); } catch {} el.remove(); document.body.style.overflow = ""; setTimeout(render, 600); }

document.addEventListener("click", async (ev) => {
  const t = ev.target.closest("[data-act]"); if (!t) return;
  const a = t.dataset.act;
  if (a === "learn") {
    const n = t.dataset.n;
    modal("Training sign-in: " + esc(n), `<form data-form="learn" data-n="${esc(n)}"><label class="f"><span>Your PIN ${ib("pin")}</span><input class="in" type="password" inputmode="numeric" maxlength="6" name="pin" autofocus required></label><p class="muted" style="font-size:13px">First time? The PIN you type now becomes your PIN for everything in Vortex.</p><div class="formerr"></div><button class="btn primary">Start training</button></form>`);
    setTimeout(() => { const i = document.querySelector("#modal [name=pin]"); if (i) i.focus(); }, 50);
  }
  if (a === "learnout") { S.learner = null; render(); }
  if (a === "play") openPlayer(t.dataset.l, false);
  if (a === "preview") openPlayer(t.dataset.l, true);
  if (a === "closeplayer") closePlayer();
  if (a === "fc") {
    const l = S._A.catalog.find((x) => x.id === t.dataset.l), s = t.dataset.s || ST();
    const mgrs = S._A.staff.filter((p) => p.store === s && isMgr(p) && p.name !== t.dataset.e).map((p) => p.name);
    modal("Floor Check: " + esc(t.dataset.e), `<form data-form="fc" data-e="${esc(t.dataset.e)}" data-l="${l.id}" data-s="${s}"><p><b>${esc(l.id)} ${esc(l.title)}</b></p><p class="muted">${esc(l.floor_check)}</p>
      ${isLead() ? "" : `<div class="frow"><label class="f"><span>Manager</span>${empSelect("manager", mgrs)}</label><label class="f"><span>PIN</span><input class="in" type="password" inputmode="numeric" maxlength="6" name="pin"></label></div>`}
      <label class="f"><span>Note (optional)</span><input class="in" name="note"></label><div class="formerr"></div><button class="btn primary">I watched it done right — sign</button></form>`);
  }
  if (a === "astartsave") { const v = document.querySelector("[data-act=astart]").value; await api("/api/academy/settings", { method: "POST", body: { start: v || null } }); render(); }
});
document.addEventListener("change", async (ev) => {
  if (ev.target.dataset.act === "hire") { await api("/api/academy/settings", { method: "POST", body: { store: ev.target.dataset.s, employee: ev.target.dataset.n, hire_date: ev.target.value } }); render(); }
});
document.addEventListener("submit", async (ev) => {
  const f = ev.target.closest("form[data-form=learn],form[data-form=fc]"); if (!f) return;
  ev.preventDefault(); ev.stopImmediatePropagation();
  const F = f.elements; formErr(f, "");
  try {
    if (f.dataset.form === "learn") {
      const r = await api("/api/academy/start", { method: "POST", body: { store: ST(), employee: f.dataset.n, pin: F.pin.value } });
      S.learner = { store: ST(), name: f.dataset.n, token: r.token };
      closeModal(); if (r.created) alert("PIN saved. Use the same PIN for training and for signing in Vortex.");
      return render();
    }
    await api("/api/academy/floorcheck", { method: "POST", body: { store: f.dataset.s, employee: f.dataset.e, lesson: f.dataset.l, manager: F.manager ? F.manager.value : "", pin: F.pin ? F.pin.value : "", note: F.note.value } });
    closeModal(); render();
  } catch (e) { formErr(f, e.message); }
}, true);
