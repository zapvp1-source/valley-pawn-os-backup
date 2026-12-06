  // ───── Store screens (counter TVs). Public by token: the Fire TV stick in each store opens /screen#<token>.
  if (parts[0] === "screen" && parts[1] && M === "GET") {
    const cfg = await signageGet(db);
    const store = Object.keys(cfg.tokens || {}).find((s) => cfg.tokens[s] === parts[1]);
    if (!store) fail("This screen link is not valid.", 404);
    if (parts[2] === "img" && parts[3]) {
      const f = await db.prepare("select * from files where id=? and store='SIGN'").bind(parts[3]).first();
      if (!f) fail("Not found.", 404);
      const bin = Uint8Array.from(atob(f.data), (c) => c.charCodeAt(0));
      return new Response(bin, { headers: { "content-type": f.mime || "image/jpeg", "cache-control": "public, max-age=86400" } });
    }
    const d = today();
    const slides = (cfg.slides || []).filter((x) => x.on !== false && (!x.stores || !x.stores.length || x.stores.includes(store))
      && (!x.start || x.start <= d) && (!x.end || x.end >= d));
    return json({ store, name: NAMES[store], hours: (cfg.hours || {})[store] || null, slides, ver: cfg.ver || 0 });
  }
