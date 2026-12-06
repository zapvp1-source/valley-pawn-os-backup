// vp-dashboard retired 2026-12-04 (Joshua: "go"): Vortex replaced it. Every address forwards to Vortex.
// The old worker is saved as _worker.js.retired-20261204; restore it and redeploy to bring the old site back.
export default { async fetch() { return Response.redirect("https://vortex-wq2.pages.dev/", 302); } };
