/* Vortex Station: the app launcher on Home.
   Store computers open Vortex first; every other program and site is reached from these tiles.
   Desktop programs (Bravo) open through the vortex-launch: link the store computers understand.
   Web tiles open in a new window. Each open is logged for the store. */
(function () {
  try { if (/[?&]station=1/.test(location.search)) localStorage.setItem("vx_station", "1"); } catch (e) {}
})();
const isStation = () => { try { return localStorage.getItem("vx_station") === "1"; } catch (e) { return false; } };

const APPS = [
  { id: "bravo", name: "Bravo", note: "Loans, sales, buys", icon: "🏪", proto: "vortex-launch:bravo" },
  { id: "ebay", name: "eBay", note: "Seller Hub", icon: "🛒", url: "https://www.ebay.com/sh/ovw" },
  { id: "chekkit", name: "Chekkit", note: "Texts & reviews", icon: "💬", url: "https://app.chekkit.io" },
  { id: "zoom", name: "Zoom Phone", note: "Calls & voicemail", icon: "📞", url: "https://app.zoom.us/wc/phone" },
  { id: "gusto", name: "Gusto", note: "Hours & pay", icon: "🕒", url: "https://app.gusto.com" },
  { id: "gunbroker", name: "GunBroker", note: "Firearm listings", icon: "🎯", url: "https://www.gunbroker.com" },
  { id: "amazon", name: "Amazon Business", note: "Supplies", icon: "📦", url: "https://www.amazon.com/b2b/home" },
  { id: "slack", name: "Slack", note: "Team messages", icon: "#", url: "https://app.slack.com/client" },
];

function launcherPanel() {
  const st = isStation();
  return `<div class="panel launch"><h2>Open a program <span class="r">${st ? "Everything you use starts here" : "Bravo opens from the store computers"}</span></h2>
    <div class="ltiles">${APPS.map((a) => { const off = a.proto && !st;
      return `<button class="ltile${off ? " off" : ""}" data-launch="${a.id}" ${off ? "disabled" : ""}><span class="li">${a.icon}</span><b>${esc(a.name)}</b><span class="ln">${esc(a.note)}</span></button>`; }).join("")}</div></div>`;
}

document.addEventListener("click", (ev) => {
  const t = ev.target.closest("[data-launch]"); if (!t || t.disabled) return;
  const a = APPS.find((x) => x.id === t.dataset.launch); if (!a) return;
  if (a.proto) location.href = a.proto; else window.open(a.url, "_blank", "noopener");
  if (S.me && S.me.role === "store") api("/api/entries", { method: "POST", body: { kind: "launch", data: { app: a.id, station: isStation() } } }).catch(() => {});
});

const _homeGw = PAGES.home;
PAGES.home = async () => {
  const h = await _homeGw();
  const m = /<div class="(panel|grid2|tiles|msg)/.exec(h);
  return m ? h.slice(0, m.index) + launcherPanel() + h.slice(m.index) : h + launcherPanel();
};
