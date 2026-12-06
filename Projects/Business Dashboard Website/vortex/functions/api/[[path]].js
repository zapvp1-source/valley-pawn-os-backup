// Vortex API — Valley Pawn store management app (Cloudflare Pages Functions + D1).
// Every /api/* request lands here. Data: D1 binding DB. Secrets: SETUP_TOKEN (first leadership login),
// INGEST_SECRET (the Mac Studio pushes the nightly numbers and reads entries back with it).

const STORES = ["CUL", "HAR", "LEX", "ROA", "WAY"];
const NAMES = { CUL: "Culpeper", HAR: "Harrisonburg", LEX: "Lexington", ROA: "Roanoke", WAY: "Waynesboro" };
const KINDS = ["closeout", "return", "task", "goal", "supply", "ebay", "markdown", "count", "ebay_action", "ask", "call", "flagnote", "deal"];
const SESSION_DAYS = 30;

export async function onRequest(ctx) {
  try {
    await ensureSchema(ctx.env.DB);
    return await route(ctx.request, ctx.env);
  } catch (e) {
    return json({ error: String((e && e.message) || e) }, e && e.status ? e.status : 500);
  }
}

/* ───────────────────────── helpers */
function json(obj, status = 200, headers = {}) {
  return new Response(JSON.stringify(obj), { status, headers: { "content-type": "application/json", "cache-control": "no-store", ...headers } });
}
function fail(msg, status = 400) { const e = new Error(msg); e.status = status; throw e; }
function hex(buf) { return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, "0")).join(""); }
function rand(n = 24) { const a = new Uint8Array(n); crypto.getRandomValues(a); return hex(a); }
async function pbkdf2(secret, salt) {
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(secret), "PBKDF2", false, ["deriveBits"]);
  const bits = await crypto.subtle.deriveBits({ name: "PBKDF2", hash: "SHA-256", salt: new TextEncoder().encode(salt), iterations: 100000 }, key, 256);
  return hex(bits);
}
function eq(a, b) { if (!a || !b || a.length !== b.length) return false; let r = 0; for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i); return r === 0; }
async function body(req) { try { return await req.json(); } catch { return {}; } }
function cookie(req, name) {
  const m = (req.headers.get("cookie") || "").match(new RegExp("(?:^|; )" + name + "=([^;]+)"));
  return m ? decodeURIComponent(m[1]) : null;
}
const today = () => new Date(Date.now() - 5 * 3600e3).toISOString().slice(0, 10); // Eastern (close enough for a default)

let schemaReady = false;
async function ensureSchema(db) {
  if (schemaReady) return;
  await db.batch([
    db.prepare("create table if not exists users(id text primary key, username text unique, name text, role text, store text, pw_hash text, pw_salt text, setup_token text, created_at text, last_login text)"),
    db.prepare("create table if not exists sessions(token text primary key, user_id text, expires integer)"),
    db.prepare("create table if not exists pins(store text, employee text, pin_hash text, salt text, primary key(store, employee))"),
    db.prepare("create table if not exists entries(id text primary key, kind text, store text, date text, status text, data text, sample integer default 0, created_by text, created_at text, updated_at text)"),
    db.prepare("create index if not exists entries_k on entries(kind, store, date)"),
    db.prepare("create table if not exists snapshot(part text primary key, json text, updated_at text)"),
    db.prepare("create table if not exists academy(store text, employee text, lesson text, status text, score integer, best integer, attempts integer default 0, suspend text, first_pass text, updated_at text, primary key(store, employee, lesson))"),
    db.prepare("create table if not exists floorchecks(store text, employee text, lesson text, manager text, note text, at text, primary key(store, employee, lesson))"),
    db.prepare("create table if not exists learn_sessions(token text primary key, store text, employee text, expires integer)"),
    db.prepare("create table if not exists settings(k text primary key, v text)"),
    db.prepare("create table if not exists staff_extra(store text, employee text, hire_date text, title text, primary key(store, employee))"),
    db.prepare("create table if not exists files(id text primary key, store text, mime text, data text, created_by text, created_at text)"),
    db.prepare("create table if not exists snaps(token text primary key, store text, purpose text, label text, files text, created_by text, expires integer)"),
  ]);
  schemaReady = true;
}

async function currentUser(req, env) {
  const t = cookie(req, "vx");
  if (!t) return null;
  const s = await env.DB.prepare("select u.* from sessions s join users u on u.id=s.user_id where s.token=? and s.expires>?").bind(t, Date.now()).first();
  return s || null;
}
function needUser(u) { if (!u) fail("Please sign in.", 401); return u; }
function needLead(u) { needUser(u); if (u.role !== "lead") fail("Leadership only.", 403); return u; }
function storeFor(u, wanted) {
  if (u.role === "lead") return wanted && STORES.includes(wanted) ? wanted : null;
  return u.store;
}
function publicUser(u) { return u && { id: u.id, name: u.name, username: u.username, role: u.role, store: u.store }; }

async function snapshotGet(env, part) {
  const rows = await env.DB.prepare("select part, json, updated_at from snapshot where part=? or part like ? order by part").bind(part, part + "#%").all();
  const list = (rows.results || []).filter((r) => r.part === part || r.part.startsWith(part + "#"));
  if (!list.length) return null;
  list.sort((a, b) => (a.part === part ? -1 : b.part === part ? 1 : (+a.part.split("#")[1]) - (+b.part.split("#")[1])));
  return JSON.parse(list.map((r) => r.json).join(""));
}

/* ───────────────────────── store-scoped data */
function scoped(core, store) {
  // A store sees its own numbers and its own goal only. Other stores appear on the scoreboard as ranks and
  // percentages, never dollars or goals.
  const out = { built: core.built, stores: STORES, names: NAMES, store, roster: (core.roster || {})[store] || [] };
  const months = {};
  for (const [m, o] of Object.entries(core.money?.months || {})) if (o[store]) months[m] = { [store]: o[store] };
  out.money = { months, inventory: { as_of: core.money?.inventory?.as_of, stores: { [store]: core.money?.inventory?.stores?.[store] } } };
  const targets = {};
  for (const [m, t] of Object.entries(core.store?.targets || {})) if (t[store] != null) targets[m] = { [store]: t[store] };
  out.store = {
    targets,
    trail: core.store?.trail ? { month: core.store.trail.month, stores: { [store]: core.store.trail.stores?.[store] } } : null,
    todo: {
      unpriced: { as_of: core.store?.todo?.unpriced?.as_of, stores: { [store]: core.store?.todo?.unpriced?.stores?.[store] } },
      layaway: { as_of: core.store?.todo?.layaway?.as_of, stores: { [store]: core.store?.todo?.layaway?.stores?.[store] } },
      markdown: { as_of: core.store?.todo?.markdown?.as_of, stores: { [store]: core.store?.todo?.markdown?.stores?.[store] } },
    },
  };
  const ops = core.ops || {};
  const one = (k) => ({ [store]: (ops[k] || {})[store] });
  out.ops = { price: one("price"), loans75: one("loans75"), scrap: one("scrap"), layaway: one("layaway"), assoc: one("assoc"), calls: one("calls"), spot: ops.spot, recon: {} };
  for (const [d, v] of Object.entries(ops.recon || {})) if (v[store]) out.ops.recon[d] = { [store]: v[store] };
  const days = {};
  for (const [d, blk] of Object.entries(core.days || {})) {
    const nb = {};
    for (const [k, v] of Object.entries(blk)) {
      nb[k] = { stores: v.stores?.[store] ? { [store]: v.stores[store] } : {} };
      if (v.flag_rows) nb[k].flag_rows = v.flag_rows.filter((r) => r.store === store);
      if (v.items) nb[k].items = v.items.filter((r) => r.store === store);
      if (v.ytd) nb[k].ytd = { [store]: v.ytd[store] };
    }
    days[d] = nb;
  }
  out.days = days;
  out.scoreboard = scoreboard(core);
  return out;
}

function scoreboard(core) {
  // Ranks on rates only. Pace vs same month last year, then the last 7 report days.
  const M = core.money?.months || {}, ms = Object.keys(M).sort(), cur = ms[ms.length - 1];
  const res = { month: cur, rows: {} };
  for (const s of STORES) res.rows[s] = {};
  if (cur) {
    const [y, m] = cur.split("-").map(Number), ly = `${y - 1}-${String(m).padStart(2, "0")}`;
    const dim = new Date(y, m, 0).getDate();
    for (const s of STORES) {
      const c = M[cur]?.[s], l = M[ly]?.[s];
      if (c && l && l.net) {
        const el = c.full ? 1 : (+c.through.slice(8)) / dim;
        res.rows[s].growth = c.net / el / l.net - 1;
        res.rows[s].net = c.net / el; res.rows[s].net_d = c.net / el - l.net;
        if (c.sales != null && l.sales) { res.rows[s].sales = c.sales / el; res.rows[s].sales_d = c.sales / el - l.sales; res.rows[s].sales_g = c.sales / el / l.sales - 1; }
        if (c.pawn_income != null && l.pawn_income) { res.rows[s].psc = c.pawn_income / el; res.rows[s].psc_d = c.pawn_income / el - l.pawn_income; res.rows[s].psc_g = c.pawn_income / el / l.pawn_income - 1; }
      }
    }
  }
  const days = Object.keys(core.days || {}).sort().slice(-7);
  const acc = {};
  for (const s of STORES) acc[s] = { sm: [0, 0], dp: [0, 0], im: [0, 0] };
  for (const d of days) {
    const b = core.days[d];
    for (const s of STORES) {
      const so = b.sold?.stores?.[s]; if (so && so.rev) { acc[s].sm[0] += so.profit || 0; acc[s].sm[1] += so.rev; }
      const di = b.discount?.stores?.[s]; if (di && di.items) { acc[s].dp[0] += (di.pct || 0) * di.items; acc[s].dp[1] += di.items; }
      const it = b.intake?.stores?.[s]; if (it && it.items && it.margin != null) { acc[s].im[0] += it.margin * it.items; acc[s].im[1] += it.items; }
    }
  }
  for (const s of STORES) {
    const a = acc[s];
    if (a.sm[1]) res.rows[s].sold_margin = a.sm[0] / a.sm[1];
    if (a.dp[1]) res.rows[s].discount = a.dp[0] / a.dp[1];
    if (a.im[1]) res.rows[s].intake_margin = a.im[0] / a.im[1];
  }
  // discounts for the year: dollars from the latest daily review's year-to-date line, % weighted over every day held this year
  const all = Object.keys(core.days || {}).sort(), last = all[all.length - 1], yr = (last || "").slice(0, 4);
  const ytd = last ? core.days[last].discount?.ytd || {} : {};
  const yp = {}; for (const s of STORES) yp[s] = [0, 0];
  for (const d of all) { if (!d.startsWith(yr)) continue; for (const s of STORES) { const di = core.days[d].discount?.stores?.[s]; if (di && di.items) { yp[s][0] += (di.pct || 0) * di.items; yp[s][1] += di.items; } } }
  for (const s of STORES) { if (ytd[s] != null) res.rows[s].disc_ytd = ytd[s]; if (yp[s][1]) res.rows[s].disc_pct_year = yp[s][0] / yp[s][1]; }
  res.disc_from = all.find((d) => d.startsWith(yr)) || null;
  res.days = days;
  return res;
}

/* ───────────────────────── routes */
async function route(req, env) {
  const url = new URL(req.url);
  const path = url.pathname.replace(/^\/api\/?/, "").replace(/\/$/, "");
  const parts = path.split("/");
  const M = req.method;
  const db = env.DB;

  // machine access (Mac Studio)
  if (parts[0] === "files" && parts[1] && M === "GET") {
    parts[1] = parts[1].replace(/\.(jpe?g|png|webp)$/i, "");
    // a photo: the store that took it, leadership, or the Mac (agents) with the ingest secret
    const auth = req.headers.get("authorization") || "";
    let machine = env.INGEST_SECRET && eq(auth, "Bearer " + env.INGEST_SECRET);
    const exp = +(url.searchParams.get("exp") || 0), sig = url.searchParams.get("sig") || "";
    if (!machine && exp && exp > Date.now() / 1000 && env.INGEST_SECRET) { // short-lived link eBay uses to fetch a listing photo
      const h = hex(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(`${parts[1]}.${exp}.${env.INGEST_SECRET}`)));
      machine = eq(h, sig);
    }
    const u = machine ? null : needUser(await currentUser(req, env));
    const f = await db.prepare("select * from files where id=?").bind(parts[1]).first();
    if (!f) fail("Not found.", 404);
    if (u && u.role !== "lead" && u.store !== f.store) fail("Not your store.", 403);
    const bin = Uint8Array.from(atob(f.data), (c) => c.charCodeAt(0));
    return new Response(bin, { headers: { "content-type": f.mime || "image/jpeg", "cache-control": "private, max-age=86400" } });
  }
  if (parts[0] === "machine") {
    const auth = req.headers.get("authorization") || "";
    if (!env.INGEST_SECRET || !eq(auth, "Bearer " + env.INGEST_SECRET)) fail("no", 401);
    if (path === "machine/queue" && M === "GET") {
      const r = await db.prepare("select * from entries where sample=0 and ((kind='ebay_action' and status='queued') or (kind='ebay' and status in ('requested','draft_again','publish')) or (kind='return' and status='reading') or (kind='ask' and status='queued')) order by created_at limit 40").all();
      return json({ entries: (r.results || []).map((e) => ({ ...e, data: JSON.parse(e.data || "{}") })) });
    }
    if (path === "machine/update" && M === "POST") {
      const b = await body(req);
      const e = await db.prepare("select * from entries where id=?").bind(String(b.id || "")).first();
      if (!e) fail("Not found.", 404);
      const data = { ...JSON.parse(e.data || "{}"), ...(b.data || {}) };
      const hist = data.history || []; hist.push({ at: new Date().toISOString(), by: "eBay desk", status: b.status || null }); data.history = hist.slice(-30);
      await db.prepare("update entries set status=coalesce(?,status), data=?, updated_at=? where id=?").bind(b.status || null, JSON.stringify(data), new Date().toISOString(), e.id).run();
      return json({ ok: true });
    }
    fail("not found", 404);
  }
  // phone camera: the store computer opens a photo session; the phone that scans its QR code adds photos with no login
  if (parts[0] === "snap" && parts[1]) {
    const sn = await db.prepare("select * from snaps where token=?").bind(parts[1]).first();
    if (!sn || sn.expires < Date.now()) fail("This photo link has expired. Open a new one on the store computer.", 410);
    const files = JSON.parse(sn.files || "[]");
    if (M === "GET" && !parts[2]) return json({ store: sn.store, name: NAMES[sn.store], purpose: sn.purpose, label: sn.label, files });
    if (M === "POST" && parts[2] === "photo") {
      if (files.length >= 24) fail("That's 24 photos — the most one listing can take.");
      const b = await body(req);
      const m = /^data:(image\/(?:jpeg|png|webp));base64,([A-Za-z0-9+/=]+)$/.exec(String(b.data || ""));
      if (!m) fail("That photo could not be read. Try again.");
      if (m[2].length > 1400000) fail("That photo is too large.");
      const id = rand(10);
      files.push({ id, kind: String(b.kind || "").slice(0, 20) });
      await db.batch([
        db.prepare("insert into files(id,store,mime,data,created_by,created_at) values(?,?,?,?,?,?)").bind(id, sn.store, m[1], m[2], "phone", new Date().toISOString()),
        db.prepare("update snaps set files=? where token=?").bind(JSON.stringify(files), sn.token)]);
      return json({ ok: true, id, n: files.length });
    }
    if (M === "POST" && parts[2] === "remove") {
      const b = await body(req);
      const left = files.filter((f) => f.id !== b.id);
      await db.prepare("update snaps set files=? where token=?").bind(JSON.stringify(left), sn.token).run();
      return json({ ok: true, files: left });
    }
    fail("not found", 404);
  }
  if (path === "ingest" || path === "export") {
    const auth = req.headers.get("authorization") || "";
    if (!env.INGEST_SECRET || !eq(auth, "Bearer " + env.INGEST_SECRET)) fail("no", 401);
    if (path === "ingest" && M === "POST") {
      const b = await body(req);
      const stmts = [];
      for (const [name, val] of Object.entries(b.parts || {})) {
        const s = JSON.stringify(val), size = 700000;
        stmts.push(db.prepare("delete from snapshot where part=? or part like ?").bind(name, name + "#%"));
        if (s.length <= size) stmts.push(db.prepare("insert into snapshot(part,json,updated_at) values(?,?,?)").bind(name, s, new Date().toISOString()));
        else for (let i = 0, k = 0; i < s.length; i += size, k++)
          stmts.push(db.prepare("insert into snapshot(part,json,updated_at) values(?,?,?)").bind(k ? `${name}#${k}` : name, s.slice(i, i + size), new Date().toISOString()));
      }
      for (let i = 0; i < stmts.length; i += 50) await db.batch(stmts.slice(i, i + 50));
      return json({ ok: true, parts: Object.keys(b.parts || {}).length });
    }
    if (path === "export" && M === "GET") {
      const since = url.searchParams.get("since") || "1970-01-01";
      const r = await db.prepare("select * from entries where updated_at>? and sample=0 order by updated_at").bind(since).all();
      return json({ entries: (r.results || []).map((e) => ({ ...e, data: JSON.parse(e.data || "{}") })) });
    }
    fail("not found", 404);
  }

  if (path === "state" && M === "GET") {
    const n = await db.prepare("select count(*) n from users where pw_hash is not null").first();
    return json({ setupNeeded: !n || !n.n });
  }

  // first leadership login, or an invite link
  if (parts[0] === "setup") {
    if (M === "GET" && parts[1]) {
      const u = await db.prepare("select name, role, store, username from users where setup_token=?").bind(parts[1]).first();
      if (!u) fail("This setup link has already been used or is not valid.", 404);
      return json({ invite: u });
    }
    if (M === "POST") {
      const b = await body(req);
      const pw = String(b.password || "");
      if (pw.length < 10) fail("Use at least 10 characters for the password.");
      const salt = rand(16), hash = await pbkdf2(pw, salt);
      if (b.invite) {
        const u = await db.prepare("select * from users where setup_token=?").bind(b.invite).first();
        if (!u) fail("This setup link has already been used or is not valid.", 404);
        await db.prepare("update users set pw_hash=?, pw_salt=?, setup_token=null where id=?").bind(hash, salt, u.id).run();
        return json({ ok: true, username: u.username });
      }
      const n = await db.prepare("select count(*) n from users where pw_hash is not null").first();
      if (n && n.n) fail("Setup is already done. Sign in instead.", 403);
      if (!env.SETUP_TOKEN || !eq(String(b.token || ""), env.SETUP_TOKEN)) fail("This setup link is not valid.", 403);
      const username = String(b.username || "").trim().toLowerCase();
      if (!/^[a-z0-9._-]{3,30}$/.test(username)) fail("Pick a username of 3 to 30 letters or numbers.");
      await db.prepare("insert into users(id,username,name,role,store,pw_hash,pw_salt,created_at) values(?,?,?,?,?,?,?,?)")
        .bind(rand(8), username, String(b.name || username).slice(0, 60), "lead", null, hash, salt, new Date().toISOString()).run();
      return json({ ok: true, username });
    }
  }

  if (path === "login" && M === "POST") {
    const b = await body(req);
    const u = await db.prepare("select * from users where username=? and pw_hash is not null").bind(String(b.username || "").trim().toLowerCase()).first();
    if (!u || !eq(await pbkdf2(String(b.password || ""), u.pw_salt), u.pw_hash)) fail("That username and password don't match.", 401);
    const t = rand(32), exp = Date.now() + SESSION_DAYS * 864e5;
    await db.batch([
      db.prepare("insert into sessions(token,user_id,expires) values(?,?,?)").bind(t, u.id, exp),
      db.prepare("update users set last_login=? where id=?").bind(new Date().toISOString(), u.id),
      db.prepare("delete from sessions where expires<?").bind(Date.now()),
    ]);
    return json({ user: publicUser(u) }, 200, { "set-cookie": `vx=${t}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=${SESSION_DAYS * 86400}` });
  }
  if (path === "logout" && M === "POST") {
    const t = cookie(req, "vx");
    if (t) await db.prepare("delete from sessions where token=?").bind(t).run();
    return json({ ok: true }, 200, { "set-cookie": "vx=; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=0" });
  }

  const me = await currentUser(req, env);
  if (path === "me") return json({ user: publicUser(me) });
  needUser(me);

  if (path === "data" && M === "GET") {
    const core = await snapshotGet(env, "core");
    if (!core) return json({ empty: true });
    if (me.role === "lead") {
      const ask = url.searchParams.get("store");
      if (ask && STORES.includes(ask)) return json({ ...scoped(core, ask), lead: true });
      return json({ ...core, scoreboard: scoreboard(core), lead: true });
    }
    return json(scoped(core, me.store));
  }
  if (path === "library" && M === "GET") {
    needLead(me);
    return json((await snapshotGet(env, "library")) || {});
  }

  if (path === "snap" && M === "POST") {
    const b = await body(req);
    const store = me.role === "lead" ? (STORES.includes(b.store) ? b.store : fail("Pick a store.")) : me.store;
    const token = rand(16);
    await db.prepare("insert into snaps(token,store,purpose,label,files,created_by,expires) values(?,?,?,?,?,?,?)")
      .bind(token, store, String(b.purpose || "photos").slice(0, 20), String(b.label || "").slice(0, 120), "[]", me.name, Date.now() + 3 * 3600e3).run();
    await db.prepare("delete from snaps where expires<?").bind(Date.now() - 86400e3).run();
    return json({ ok: true, token, url: `${url.origin}/#/snap/${token}` });
  }
  if (path === "files" && M === "POST") {
    const b = await body(req);
    const m = /^data:(image\/(?:jpeg|png|webp));base64,([A-Za-z0-9+/=]+)$/.exec(String(b.data || ""));
    if (!m) fail("That photo could not be read. Try again.");
    if (m[2].length > 1400000) fail("That photo is too large.");
    const store = me.role === "lead" ? (STORES.includes(b.store) ? b.store : fail("Pick a store.")) : me.store;
    const id = rand(10);
    await db.prepare("insert into files(id,store,mime,data,created_by,created_at) values(?,?,?,?,?,?)").bind(id, store, m[1], m[2], me.name, new Date().toISOString()).run();
    return json({ ok: true, id });
  }
  if (path === "entries" && M === "GET") {
    const kind = url.searchParams.get("kind");
    const store = storeFor(me, url.searchParams.get("store"));
    const from = url.searchParams.get("from") || "0000", to = url.searchParams.get("to") || "9999";
    let q = "select * from entries where date>=? and date<=?", a = [from, to];
    if (kind) { q += " and kind=?"; a.push(kind); }
    if (store) { q += " and (store=? or store='ALL')"; a.push(store); }
    q += " order by date desc, created_at desc limit 3000";
    const r = await db.prepare(q).bind(...a).all();
    return json({ entries: (r.results || []).map((e) => ({ ...e, data: JSON.parse(e.data || "{}") })) });
  }
  if (path === "entries" && M === "POST") {
    const b = await body(req);
    if (!KINDS.includes(b.kind)) fail("Unknown form.");
    if (b.kind === "task" && me.role !== "lead") fail("Only leadership assigns tasks.", 403);
    const store = me.role === "lead" ? ((b.kind === "task" && b.store === "ALL") || STORES.includes(b.store) ? b.store : fail("Pick a store.")) : me.store;
    const data = await checkSignoffs(db, store, b.data || {});
    if (b.kind === "markdown") { // one check-off sheet per store per weekly list; later saves add to it
      const ex = await db.prepare("select * from entries where kind='markdown' and store=? and date=? and sample=0").bind(store, b.date || today()).first();
      if (ex) {
        const old = JSON.parse(ex.data || "{}");
        const merged = { ...old, done: { ...(old.done || {}), ...(data.done || {}) }, signoffs: [...(old.signoffs || []), ...(data.signoffs || [])].slice(-40) };
        await db.prepare("update entries set data=?, updated_at=? where id=?").bind(JSON.stringify(merged), new Date().toISOString(), ex.id).run();
        return json({ ok: true, id: ex.id });
      }
    }
    if (b.kind === "closeout") {
      const dup = await db.prepare("select id from entries where kind='closeout' and store=? and date=? and sample=0").bind(store, b.date || today()).first();
      if (dup) fail("This store already closed out for that day. Open it from the list to see it.");
    }
    let status = b.status || defaultStatus(b.kind);
    if (b.kind === "supply") { // orders under $300 per store are approved automatically (Joshua 2026-12-02)
      const total = (data.lines || []).reduce((t, l) => t + (+l.price || 0) * (+l.qty || 0), 0);
      const priced = (data.lines || []).every((l) => +l.price > 0);
      data.total = Math.round(total * 100) / 100;
      status = priced && total < 300 ? "approved" : "requested";
      data.auto = status === "approved";
    }
    if (b.kind === "ebay_action") { status = "queued"; }
    if (b.kind === "return" && data.v === 3) { status = "reading"; }   // the Mac reads the Bravo receipt photo
    if (b.kind === "goal" && me.role !== "lead") fail("Leadership sets the weekly goals.", 403);
    if (b.kind === "ebay") { status = "requested"; data.type = "To list"; }
    if (b.kind === "count") {
      const dup = await db.prepare("select id from entries where kind='count' and store=? and date=? and sample=0 and json_extract(data,'$.what')=?").bind(store, b.date || today(), data.what || "").first();
      if (dup) fail("Today's count is already in. Open it from the list to see it.");
    }
    const id = rand(8), now = new Date().toISOString();
    await db.prepare("insert into entries(id,kind,store,date,status,data,sample,created_by,created_at,updated_at) values(?,?,?,?,?,?,0,?,?,?)")
      .bind(id, b.kind, store, b.date || today(), status, JSON.stringify(data), me.name, now, now).run();
    return json({ ok: true, id });
  }
  if (parts[0] === "entries" && parts[1] && M === "PATCH") {
    const e = await db.prepare("select * from entries where id=?").bind(parts[1]).first();
    if (!e) fail("Not found.", 404);
    if (me.role !== "lead" && e.store !== me.store && e.store !== "ALL") fail("Not your store.", 403);
    const b = await body(req);
    if (b.status && ["approved", "rejected"].includes(b.status) && me.role !== "lead") fail("Leadership only.", 403);
    if (b.status === "ordered" && me.role !== "lead" && e.status !== "approved") fail("Waiting for leadership approval.", 403);
    if (e.kind === "ebay" && b.status && !["publish", "draft_again", "cancelled"].includes(b.status) && me.role !== "lead") fail("Not allowed.", 403);
    let data = JSON.parse(e.data || "{}");
    if (b.data) {
      const add = await checkSignoffs(db, me.role === "lead" ? e.store : me.store, b.data);
      const keep = data.signoffs || [];
      data = { ...data, ...add };
      if (add.signoffs) data.signoffs = [...keep, ...add.signoffs].slice(-40);   // a later signature adds to the earlier ones
    }
    if (b.done_store) { // a task sent to all stores is completed store by store
      const ds = me.role === "lead" ? b.done_store : me.store;
      data.done = { ...(data.done || {}), [ds]: { by: b.by || me.name, at: new Date().toISOString(), note: b.note || "", ...(b.result && typeof b.result === "object" ? { result: b.result } : {}) } };
    }
    const hist = data.history || [];
    hist.push({ at: new Date().toISOString(), by: me.name, status: b.status || null, note: b.note || null });
    data.history = hist.slice(-30);
    await db.prepare("update entries set status=coalesce(?,status), data=?, updated_at=? where id=?")
      .bind(b.status || null, JSON.stringify(data), new Date().toISOString(), e.id).run();
    return json({ ok: true });
  }
  if (parts[0] === "entries" && parts[1] && M === "DELETE") {
    needLead(me);
    await db.prepare("delete from entries where id=?").bind(parts[1]).run();
    return json({ ok: true });
  }

  if (path === "users" && M === "GET") {
    needLead(me);
    const r = await db.prepare("select id,username,name,role,store,created_at,last_login,(pw_hash is not null) active, setup_token from users order by role, store, name").all();
    return json({ users: r.results || [] });
  }
  if (path === "users" && M === "POST") {
    needLead(me);
    const b = await body(req);
    const role = b.role === "lead" ? "lead" : "store";
    const store = role === "store" ? (STORES.includes(b.store) ? b.store : fail("Pick a store.")) : null;
    const username = String(b.username || "").trim().toLowerCase();
    if (!/^[a-z0-9._-]{3,30}$/.test(username)) fail("Pick a username of 3 to 30 letters or numbers.");
    const tok = rand(20);
    try {
      await db.prepare("insert into users(id,username,name,role,store,setup_token,created_at) values(?,?,?,?,?,?,?)")
        .bind(rand(8), username, String(b.name || username).slice(0, 60), role, store, tok, new Date().toISOString()).run();
    } catch { fail("That username is taken."); }
    return json({ ok: true, link: `${url.origin}/#/setup/${tok}` });
  }
  if (parts[0] === "users" && parts[1] && M === "DELETE") {
    needLead(me);
    if (parts[1] === me.id) fail("You can't remove yourself.");
    await db.batch([db.prepare("delete from sessions where user_id=?").bind(parts[1]), db.prepare("delete from users where id=?").bind(parts[1])]);
    return json({ ok: true });
  }

  if (path === "pin" && M === "POST") {
    // An employee sets their PIN the first time they sign something; after that the PIN proves it was them.
    const b = await body(req);
    const store = me.role === "lead" ? b.store : me.store;
    const emp = String(b.employee || ""), pin = String(b.pin || "");
    if (!/^\d{4,6}$/.test(pin)) fail("PIN is 4 to 6 numbers.");
    const row = await db.prepare("select * from pins where store=? and employee=?").bind(store, emp).first();
    if (!row) {
      const salt = rand(8);
      await db.prepare("insert into pins(store,employee,pin_hash,salt) values(?,?,?,?)").bind(store, emp, await pbkdf2(pin, salt), salt).run();
      return json({ ok: true, created: true });
    }
    if (!eq(await pbkdf2(pin, row.salt), row.pin_hash)) fail("Wrong PIN for " + emp + ".", 401);
    return json({ ok: true });
  }
  if (path === "pins" && M === "GET") {
    const store = storeFor(me, url.searchParams.get("store")) || fail("Pick a store.");
    const r = await db.prepare("select employee from pins where store=?").bind(store).all();
    return json({ has: (r.results || []).map((x) => x.employee) });
  }
  if (path === "pins" && M === "DELETE") {
    needLead(me);
    await db.prepare("delete from pins where store=? and employee=?").bind(url.searchParams.get("store"), url.searchParams.get("employee")).run();
    return json({ ok: true });
  }

  /* ───── eBay desk data (synced by the Mac every 10 minutes) and Bravo item lookup */
  if (path === "live" && M === "GET") {
    const L = (await snapshotGet(env, "live")) || {};
    const store = storeFor(me, url.searchParams.get("store"));
    const pick = (o) => (store ? { [store]: (o || {})[store] || [] } : o || {});
    return json({ built: L.built, at: L.at || {}, calls: pick(L.calls), texts: pick(L.texts),
      reviews: { checked_at: (L.reviews || {}).checked_at, stores: store ? { [store]: ((L.reviews || {}).stores || {})[store] } : (L.reviews || {}).stores } });
  }
  if (path === "ebay" && M === "GET") {
    const E = (await snapshotGet(env, "ebay")) || { stores: {} };
    const store = storeFor(me, url.searchParams.get("store"));
    if (me.role !== "lead" || store) return json({ built: E.built, stores: { [store]: (E.stores || {})[store] || {} } });
    return json(E);
  }
  if (path === "item" && M === "GET") {
    const store = storeFor(me, url.searchParams.get("store")) || fail("Pick a store.");
    const no = String(url.searchParams.get("no") || "").trim().toUpperCase();
    if (no.length < 3) fail("Type the Bravo item number.");
    const I = (await snapshotGet(env, "items")) || { cols: [], rows: [] };
    const row = I.rows.find((r) => r[0] === store && String(r[1]).toUpperCase() === no);
    if (!row) fail("That item number isn't in " + NAMES[store] + "'s in-stock list from Bravo. Check the tag, or it may have sold.");
    const o = {}; I.cols.forEach((c, i) => { o[c] = row[i]; });
    return json({ item: o });
  }
  if (path === "password" && M === "POST") {
    const b = await body(req);
    const u = await db.prepare("select * from users where id=?").bind(me.id).first();
    if (!eq(await pbkdf2(String(b.old || ""), u.pw_salt), u.pw_hash)) fail("Your current password is not right.", 401);
    if (String(b.password || "").length < 10) fail("Use at least 10 characters for the new password.");
    const salt = rand(16);
    await db.prepare("update users set pw_hash=?, pw_salt=? where id=?").bind(await pbkdf2(String(b.password), salt), salt, me.id).run();
    return json({ ok: true });
  }
  if (parts[0] === "users" && parts[1] && M === "PATCH") {
    needLead(me);
    const b = await body(req);
    const u = await db.prepare("select * from users where id=?").bind(parts[1]).first() || fail("Not found.", 404);
    if (b.reset) { // new one-time setup link; the old password stops working and they are signed out
      const tok = rand(20);
      await db.batch([db.prepare("update users set pw_hash=null, pw_salt=null, setup_token=? where id=?").bind(tok, u.id), db.prepare("delete from sessions where user_id=?").bind(u.id)]);
      return json({ ok: true, link: `${url.origin}/#/setup/${tok}` });
    }
    const role = b.role === "lead" || b.role === "store" ? b.role : u.role;
    const store = role === "store" ? (STORES.includes(b.store) ? b.store : u.store) : null;
    const username = b.username ? String(b.username).trim().toLowerCase() : u.username;
    if (!/^[a-z0-9._-]{3,30}$/.test(username)) fail("Pick a username of 3 to 30 letters or numbers.");
    if (u.id === me.id && role !== "lead") fail("You can't take away your own leadership access.");
    try { await db.prepare("update users set name=?, username=?, role=?, store=? where id=?").bind(String(b.name || u.name).slice(0, 60), username, role, store, u.id).run(); }
    catch { fail("That username is taken."); }
    return json({ ok: true });
  }
  if (path === "settings" && M === "GET") {
    const r = (await db.prepare("select k,v from settings where k in ('supply_catalog')").all()).results || [];
    const o = {}; r.forEach((x) => { try { o[x.k] = JSON.parse(x.v); } catch { o[x.k] = x.v; } });
    return json(o);
  }
  if (path === "settings" && M === "POST") {
    needLead(me);
    const b = await body(req);
    if (Array.isArray(b.supply_catalog)) await db.prepare("insert or replace into settings(k,v) values('supply_catalog',?)").bind(JSON.stringify(b.supply_catalog.slice(0, 80))).run();
    return json({ ok: true });
  }

  /* ───── Academy */
  if (path === "academy" && M === "GET") {
    const store = storeFor(me, url.searchParams.get("store"));
    const { staff, academy } = await staffList(env);
    const q = store ? " where store=?" : "";
    const prog = (await (store ? db.prepare("select store,employee,lesson,status,score,best,attempts,first_pass,updated_at from academy" + q).bind(store) : db.prepare("select store,employee,lesson,status,score,best,attempts,first_pass,updated_at from academy")).all()).results || [];
    const fc = (await (store ? db.prepare("select * from floorchecks" + q).bind(store) : db.prepare("select * from floorchecks")).all()).results || [];
    const st = await db.prepare("select v from settings where k='academy_start'").first();
    return json({ catalog: academy, staff: staff.filter((x) => !store || x.store === store), progress: prog, floorchecks: fc, start: st ? st.v : null });
  }
  if (path === "academy/start" && M === "POST") {
    // a learner signs in with their PIN; the token rides with each lesson result
    const b = await body(req);
    const store = me.role === "lead" ? (STORES.includes(b.store) ? b.store : fail("Pick a store.")) : me.store;
    const created = await pinOk(db, store, String(b.employee || ""), b.pin, true);
    const t = rand(16);
    await db.batch([db.prepare("insert into learn_sessions(token,store,employee,expires) values(?,?,?,?)").bind(t, store, b.employee, Date.now() + 4 * 3600e3),
      db.prepare("delete from learn_sessions where expires<?").bind(Date.now())]);
    return json({ ok: true, token: t, created: created === "created" });
  }
  if (path === "academy/suspend" && M === "GET") {
    const ls = await db.prepare("select * from learn_sessions where token=? and expires>?").bind(url.searchParams.get("token") || "", Date.now()).first();
    if (!ls) fail("Sign in again with your PIN.", 401);
    const r = await db.prepare("select suspend, status, best from academy where store=? and employee=? and lesson=?").bind(ls.store, ls.employee, url.searchParams.get("lesson") || "").first();
    return json({ suspend: (r && r.suspend) || "", status: (r && r.status) || "not attempted" });
  }
  if (path === "academy/result" && M === "POST") {
    const b = await body(req);
    const ls = await db.prepare("select * from learn_sessions where token=? and expires>?").bind(String(b.token || ""), Date.now()).first();
    if (!ls) fail("Sign in again with your PIN.", 401);
    const lesson = String(b.lesson || "");
    if (!/^(L[1-8]|M)-\d\d$/.test(lesson)) fail("Unknown lesson.");
    const old = await db.prepare("select * from academy where store=? and employee=? and lesson=?").bind(ls.store, ls.employee, lesson).first();
    const score = Number.isFinite(+b.score) ? Math.max(0, Math.min(100, Math.round(+b.score))) : null;
    let status = ["passed", "failed", "completed", "incomplete", "browsed"].includes(b.status) ? b.status : "incomplete";
    if (old && old.status === "passed") status = "passed"; // never downgrade a pass
    const best = Math.max(old ? old.best || 0 : 0, score || 0);
    const attempts = (old ? old.attempts || 0 : 0) + (b.attempt ? 1 : 0);
    const now = new Date().toISOString();
    const firstPass = old && old.first_pass ? old.first_pass : status === "passed" ? now : null;
    await db.prepare("insert into academy(store,employee,lesson,status,score,best,attempts,suspend,first_pass,updated_at) values(?,?,?,?,?,?,?,?,?,?) on conflict(store,employee,lesson) do update set status=excluded.status, score=coalesce(excluded.score, academy.score), best=excluded.best, attempts=excluded.attempts, suspend=coalesce(excluded.suspend, academy.suspend), first_pass=excluded.first_pass, updated_at=excluded.updated_at")
      .bind(ls.store, ls.employee, lesson, status, score, best, attempts, b.suspend != null ? String(b.suspend).slice(0, 4000) : null, firstPass, now).run();
    return json({ ok: true, status });
  }
  if (path === "academy/floorcheck" && M === "POST") {
    const b = await body(req);
    const store = me.role === "lead" ? (STORES.includes(b.store) ? b.store : fail("Pick a store.")) : me.store;
    const { staff } = await staffList(env);
    const mgr = String(b.manager || "");
    if (me.role !== "lead") {
      const m = staff.find((x) => x.store === store && x.name === mgr);
      if (!m || !/manager/i.test(m.title || "")) fail("Only the store manager can sign a Floor Check.", 403);
      if (mgr === b.employee) fail("A manager can't sign their own Floor Check. Ask the Market Manager.", 403);
      await pinOk(db, store, mgr, b.pin, false);
    }
    const passed = await db.prepare("select status from academy where store=? and employee=? and lesson=?").bind(store, b.employee, b.lesson).first();
    if (!passed || passed.status !== "passed") fail("The screen test for this lesson has to be passed first.");
    await db.prepare("insert or replace into floorchecks(store,employee,lesson,manager,note,at) values(?,?,?,?,?,?)").bind(store, b.employee, b.lesson, me.role === "lead" ? me.name : mgr, String(b.note || "").slice(0, 300), new Date().toISOString()).run();
    return json({ ok: true });
  }
  if (path === "academy/settings" && M === "POST") {
    needLead(me);
    const b = await body(req);
    if (b.start !== undefined) {
      if (b.start && !/^\d{4}-\d{2}-\d{2}$/.test(b.start)) fail("Pick a date.");
      await db.prepare("insert or replace into settings(k,v) values('academy_start',?)").bind(b.start || null).run();
    }
    if (b.employee && b.store) {
      await db.prepare("insert into staff_extra(store,employee,hire_date,title) values(?,?,?,?) on conflict(store,employee) do update set hire_date=coalesce(excluded.hire_date,staff_extra.hire_date), title=coalesce(excluded.title,staff_extra.title)")
        .bind(b.store, b.employee, b.hire_date || null, b.title || null).run();
    }
    return json({ ok: true });
  }

  if (path === "sample" && M === "POST") {
    needLead(me);
    const b = await body(req);
    if (b.clear) { await db.prepare("delete from entries where sample=1").run(); return json({ ok: true }); }
    const rows = sampleEntries();
    const now = new Date().toISOString();
    await db.prepare("delete from entries where sample=1").run();
    const st = rows.map((r) => db.prepare("insert into entries(id,kind,store,date,status,data,sample,created_by,created_at,updated_at) values(?,?,?,?,?,?,1,?,?,?)")
      .bind(rand(8), r.kind, r.store, r.date, r.status, JSON.stringify(r.data), r.by || "Sample", now, now));
    for (let i = 0; i < st.length; i += 50) await db.batch(st.slice(i, i + 50));
    return json({ ok: true, added: rows.length });
  }

  fail("not found", 404);
}

async function pinOk(db, store, emp, pin, allowCreate) {
  if (!emp) fail("Pick a name.");
  if (!/^\d{4,6}$/.test(String(pin || ""))) fail("PIN is 4 to 6 numbers.");
  const row = await db.prepare("select * from pins where store=? and employee=?").bind(store, emp).first();
  if (!row) {
    if (!allowCreate) fail(`${emp} needs to set a PIN first.`);
    const salt = rand(8);
    await db.prepare("insert into pins(store,employee,pin_hash,salt) values(?,?,?,?)").bind(store, emp, await pbkdf2(String(pin), salt), salt).run();
    return "created";
  }
  if (!eq(await pbkdf2(String(pin), row.salt), row.pin_hash)) fail("Wrong PIN for " + emp + ".", 401);
  return "ok";
}

async function staffList(env) {
  const core = await snapshotGet(env, "core");
  const base = (core && core.staff) || [];
  const extra = (await env.DB.prepare("select * from staff_extra").all()).results || [];
  const out = base.map((x) => ({ ...x }));
  for (const e of extra) {
    const f = out.find((x) => x.store === e.store && x.name === e.employee);
    if (f) { if (e.hire_date) f.hire_date = e.hire_date; if (e.title) f.title = e.title; }
  }
  return { staff: out, academy: (core && core.academy) || [] };
}

function defaultStatus(kind) {
  return { closeout: "submitted", return: "logged", task: "open", goal: "active", supply: "requested", ebay: "requested", markdown: "logged", count: "logged", ebay_action: "queued", ask: "queued", call: "logged", flagnote: "logged", deal: "submitted" }[kind] || "open";
}

async function checkSignoffs(db, store, data) {
  // data.signoffs = [{role, employee, pin}] -> each PIN is checked; the PIN itself is never stored.
  if (!Array.isArray(data.signoffs)) return data;
  const clean = [];
  for (const s of data.signoffs) {
    if (!s.employee) continue;
    const row = await db.prepare("select * from pins where store=? and employee=?").bind(store, s.employee).first();
    if (!row) fail(`${s.employee} needs to set a PIN first.`);
    if (!eq(await pbkdf2(String(s.pin || ""), row.salt), row.pin_hash)) fail(`Wrong PIN for ${s.employee}.`, 401);
    clean.push({ role: s.role, employee: s.employee, at: new Date().toISOString() });
  }
  return { ...data, signoffs: clean };
}

/* ───────────────────────── sample entries (marked "sample" everywhere; one button clears them) */
function sampleEntries() {
  const d = (n) => new Date(Date.now() - 5 * 3600e3 - n * 864e5).toISOString().slice(0, 10);
  const R = [];
  const reasons = ["Did not work", "Changed mind", "Wrong size", "Missing parts"];
  const items = [["VP4031122", "DEWALT 20V DRILL DCD771", 89.99, "Card"], ["VA5021877", "PS5 CONTROLLER", 45, "Cash"], ["VP4030051", "14K CHAIN 2.1DWT", 249, "Store credit"], ["VAP023912", "RYOBI LEAF BLOWER", 60, "Card"], ["ROA4-1180", "XBOX SERIES S", 220, "Cash"]];
  STORES.forEach((s, i) => {
    const it = items[i];
    R.push({ kind: "return", store: s, date: d(i % 3), status: "logged", data: { receipt: "T-" + (40210 + i * 37), item_no: it[0], description: it[1], sale_price: it[2], refund: it[2], method: it[3], reason: reasons[i % 4], condition: i % 2 ? "Back to stock" : "Damaged — to vendor", customer: ["J. Smith", "A. Brown", "K. Lee", "M. Davis Jr.", "T. Wells"][i], employee: "Sample" } });
    R.push({ kind: "goal", store: s, date: d(1), status: "active", data: { week: d(1), goals: [{ text: "Write 25 new loans", target: 25, actual: 9 + i * 3 }, { text: "Price every item within 24 hours", target: 0, actual: 0 }, { text: "Get 4 new Google reviews", target: 4, actual: i % 4 }] } });
    R.push({ kind: "supply", store: s, date: d(i), status: ["requested", "approved", "ordered", "delivered", "requested"][i], data: { lines: [{ item: "Receipt paper (case of 50)", qty: 1 }, { item: "Price tags with string (1,000)", qty: 2 }], note: i === 0 ? "Running low on tags before the weekend" : "" } });
  });
  R.push({ kind: "task", store: "ALL", date: d(2), status: "open", data: { title: "Monthly gun audit", type: "gun_audit", due: d(-13), details: "Check last month's 4473 forms. Enter how many you checked, how many had errors and how many you corrected.", done: { CUL: { by: "Sample", at: new Date().toISOString(), note: "", result: { checked: 38, errors: 2, corrected: 2 } } } } });
  R.push({ kind: "task", store: "HAR", date: d(1), status: "open", data: { title: "Price the 47 unpriced items", type: "custom", due: d(-2), details: "Everything in the unpriced list needs a tag before Saturday." } });
  R.push({ kind: "task", store: "ALL", date: d(0), status: "open", data: { title: "Holiday window display", type: "custom", due: d(-5), details: "Set up the holiday display in the front window. Send a photo when done." } });
  const eb = [["To list", "MILWAUKEE M18 IMPACT 2853", "Photos taken, needs listing"], ["To ship", "APPLE WATCH SE 40MM", "Sold 12/1 — ship by 12/3"], ["Offer", "GIBSON LES PAUL STUDIO", "Offer $1,150 on $1,399"], ["Message", "NINTENDO SWITCH OLED", "Buyer asks if the dock is included"]];
  STORES.forEach((s, i) => eb.forEach((e, k) => { if ((i + k) % 2 === 0) R.push({ kind: "ebay", store: s, date: d(k), status: "open", data: { type: e[0], item: e[1], note: e[2], ...(e[0] === "To list" ? { item_no: "VP40" + (31000 + i * 7), price: 129.99, condition: "Used — good", photos: [] } : {}) } }); }));
  return R;
}
