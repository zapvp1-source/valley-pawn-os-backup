
/* ───────────────────────── store screens config (settings k='signage') */
const SIGN_DEFAULT_SLIDES = [
  { id: "gold", theme: "gold", title: "We Buy Gold", sub: "Gold, silver and diamonds. Paid on the spot.", cta: "Ask for today's price", secs: 12 },
  { id: "loans", theme: "navy", title: "Need Cash Today?", sub: "Fast pawn loans on gold, guns, tools and electronics.", cta: "Ask us at the counter", secs: 12 },
  { id: "holiday", theme: "red", title: "Holiday Gifts for Less", sub: "Jewelry, electronics, tools and more. Great gifts, great prices.", cta: "Shop the store", secs: 12, end: "2026-12-24" },
  { id: "layaway", theme: "green", title: "Layaway Available", sub: "Hold it today. Pay over time.", cta: "Ask us how", secs: 10 },
  { id: "ebay", theme: "navy", title: "Shop Us Online", sub: "Thousands of items on eBay. Search Valley Pawn.", cta: "ebay.com", secs: 10 },
  { id: "warranty", theme: "gold", title: "30-Day Warranty", sub: "What's right is right. We stand behind everything we sell.", cta: "", secs: 10 },
];
async function signageGet(db, create) {
  const r = await db.prepare("select v from settings where k='signage'").first();
  let cfg = null; try { cfg = r ? JSON.parse(r.v) : null; } catch { cfg = null; }
  if (!cfg) {
    cfg = { ver: 1, slides: SIGN_DEFAULT_SLIDES.map((x) => ({ stores: [], start: "", end: "", img: "", on: true, ...x })), hours: {}, tokens: {} };
    for (const s of STORES) cfg.hours[s] = { open: "09:00", close: "18:00", days: s === "WAY" ? [1, 2, 3, 4, 5, 6] : [1, 2, 4, 5, 6] };
  }
  cfg.tokens = cfg.tokens || {}; cfg.hours = cfg.hours || {};
  let changed = !r;
  for (const s of STORES) if (!cfg.tokens[s]) { cfg.tokens[s] = rand(12); changed = true; }
  if (changed && create !== false) await db.prepare("insert or replace into settings(k,v) values('signage',?)").bind(JSON.stringify(cfg)).run();
  return cfg;
}
