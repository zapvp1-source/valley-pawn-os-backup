// Academy lesson files are served only to signed-in Vortex users (store or leadership).
export async function onRequest({ request, env }) {
  const m = (request.headers.get("cookie") || "").match(/(?:^|; )vx=([^;]+)/);
  if (m) {
    const s = await env.DB.prepare("select 1 ok from sessions where token=? and expires>?").bind(decodeURIComponent(m[1]), Date.now()).first();
    if (s) {
      const r = await env.ASSETS.fetch(request);
      const h = new Headers(r.headers); h.set("cache-control", "private, max-age=3600"); h.set("x-frame-options", "SAMEORIGIN");
      return new Response(r.body, { status: r.status, headers: h });
    }
  }
  return new Response("Please sign in to Vortex.", { status: 401, headers: { "content-type": "text/plain" } });
}
