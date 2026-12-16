// Live updates, iPhone app only (added by scripts/prepare-web.mjs). Same idea as the 10mm game:
// the app looks for a newer copy of the game's web files and switches to it the next time the game restarts.
// The game is small, so it always downloads the whole bundle, checked against its SHA-256.
(() => {
  const C = window.Capacitor;
  if (!(C && C.isNativePlatform && C.isNativePlatform() && C.registerPlugin)) return;
  const U = C.registerPlugin("CapacitorUpdater"), Http = C.registerPlugin("CapacitorHttp");
  const MANIFEST = "https://github.com/honestechceo/10karrow/releases/latest/download/live.json";
  const note = (m) => { window.liveNote = m; };
  // once a puzzle is really on screen, say this version works. If a broken update never gets here,
  // the phone goes back to the last good version by itself.
  let tries = 0;
  const ready = setInterval(() => {
    const ok = window.arrowGame && window.arrowGame.T && window.arrowGame.T.A.length;
    if (ok) { try { U.notifyAppReady().catch(() => {}); } catch (e) {} }
    if (ok || ++tries > 40) clearInterval(ready);
  }, 300);
  let busy = false, last = 0;
  async function check() {
    if (busy || Date.now() - last < 10 * 60 * 1000) return;
    busy = true; last = Date.now();
    try {
      const local = await (await fetch("live-version.json", { cache: "no-store" })).json();
      const r = await Http.get({ url: MANIFEST, params: { t: String(Date.now()) }, responseType: "json" });
      const m = typeof r.data === "string" ? JSON.parse(r.data) : r.data;
      if (!m || !m.url || !m.version || !m.checksum) return note("no update info");
      if (m.fp !== local.fp) return note("update is for another app version");
      if (!(+m.n > +local.n)) return note("up to date");
      let b = null;
      try { const l = await U.list(); b = ((l && l.bundles) || []).find((x) => x.version === m.version && x.status !== "error" && x.status !== "downloading"); } catch (e) {}
      if (!b) b = await U.download({ url: m.url, version: m.version, checksum: m.checksum });
      if (b && b.id) { await U.next({ id: b.id }); note("ready " + m.version); }
    } catch (e) {
      last = Date.now() - 9 * 60 * 1000; // no signal or similar: try again in a minute
      note("failed: " + ((e && e.message) || e));
    } finally { busy = false; }
  }
  setTimeout(check, 4000);
  document.addEventListener("visibilitychange", () => { if (!document.hidden) setTimeout(check, 3000); });
})();
