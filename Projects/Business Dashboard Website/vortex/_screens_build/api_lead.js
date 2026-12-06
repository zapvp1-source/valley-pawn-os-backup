  /* ───── Store screens: leadership manages slides, store hours and each store's screen link */
  if (path === "signage" && M === "GET") {
    needLead(me);
    return json(await signageGet(db, true));
  }
  if (path === "signage" && M === "POST") {
    needLead(me);
    const b = await body(req), cfg = await signageGet(db, true);
    if (Array.isArray(b.slides)) cfg.slides = b.slides.slice(0, 60).map((x) => ({
      id: String(x.id || rand(6)).slice(0, 20), title: String(x.title || "").slice(0, 80), sub: String(x.sub || "").slice(0, 160),
      cta: String(x.cta || "").slice(0, 80), theme: ["navy", "gold", "red", "green", "photo"].includes(x.theme) ? x.theme : "navy",
      img: x.img ? String(x.img).slice(0, 30) : "", stores: Array.isArray(x.stores) ? x.stores.filter((s) => STORES.includes(s)) : [],
      start: /^\d{4}-\d\d-\d\d$/.test(x.start || "") ? x.start : "", end: /^\d{4}-\d\d-\d\d$/.test(x.end || "") ? x.end : "",
      secs: Math.min(60, Math.max(5, +x.secs || 10)), on: x.on !== false }));
    if (b.hours && typeof b.hours === "object") for (const s of STORES) if (b.hours[s]) {
      const h = b.hours[s];
      cfg.hours[s] = { open: /^\d\d:\d\d$/.test(h.open) ? h.open : "09:00", close: /^\d\d:\d\d$/.test(h.close) ? h.close : "18:00",
        days: Array.isArray(h.days) ? h.days.map(Number).filter((n) => n >= 0 && n <= 6) : [1, 2, 3, 4, 5, 6] };
    }
    if (b.newToken && STORES.includes(b.newToken)) cfg.tokens[b.newToken] = rand(12);
    cfg.ver = (cfg.ver || 0) + 1;
    await db.prepare("insert or replace into settings(k,v) values('signage',?)").bind(JSON.stringify(cfg)).run();
    return json(cfg);
  }
  if (path === "signage/img" && M === "POST") {
    needLead(me);
    const b = await body(req);
    const m = /^data:(image\/(?:jpeg|png|webp));base64,([A-Za-z0-9+/=]+)$/.exec(String(b.data || ""));
    if (!m) fail("That picture could not be read. Try a JPG or PNG.");
    if (m[2].length > 1400000) fail("That picture is too large.");
    const id = rand(10);
    await db.prepare("insert into files(id,store,mime,data,created_by,created_at) values(?,?,?,?,?,?)").bind(id, "SIGN", m[1], m[2], me.username, new Date().toISOString()).run();
    return json({ id });
  }
