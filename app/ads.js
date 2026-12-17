// Rewarded videos, iPhone app only (added by scripts/prepare-web.mjs). The native half is plugins/ads.
// Gives the game window.ArrowAds: ready() says if a video is waiting, rewarded() plays it and answers
// 'earned', 'closed' or 'none'. Without a video the game gives the reward anyway, so nobody gets stuck.
(() => {
  const C = window.Capacitor;
  if (!(C && C.isNativePlatform && C.isNativePlatform() && C.registerPlugin)) return;
  if (!C.isPluginAvailable("ArrowsAds")) return; // an older app build
  const A = C.registerPlugin("ArrowsAds");
  const KEY = "2aaa01225", UNIT = "1a6d7tmjftnv38kn", SUITE = "arrows:adtest";
  let ready = false, on = false, waits = 0, timer = 0, status = "starting", beta = false;
  const note = (s) => { status = s; console.log("[ads] " + s); };
  const again = (ms) => { clearTimeout(timer); timer = setTimeout(() => on ? A.load().catch(() => {}) : start(), ms); };
  // nothing to show yet: wait 20 seconds, then longer each time, up to 5 minutes
  const later = () => again(Math.min(300, 20 * 2 ** waits++) * 1000);
  A.addListener("ad", (e) => {
    ready = !!e.ready;
    note(ready ? "a video is ready" : e.error ? "no video: " + e.error : "loading the next video");
    if (ready) waits = 0; else if (e.error) later(); else again(500);
  });
  async function start() {
    let suite = false;
    try { suite = localStorage.getItem(SUITE) == "1"; localStorage.removeItem(SUITE); } catch (e) {}
    try {
      const r = await A.start({ appKey: KEY, unit: UNIT, suite });
      beta = !!r.testFlight;
      if (!r.ok) { note("could not start: " + r.error); return later(); }
      on = true; waits = 0; note(suite ? "test screen" : "started, loading a video");
      if (!suite) again(0);
    } catch (e) { note("could not start: " + ((e && e.message) || e)); later(); }
  }
  window.ArrowAds = {
    ready: () => ready,
    status: () => status,
    async rewarded() {
      if (!ready) return "none";
      ready = false;
      try { return (await A.show()).result; } catch (e) { again(1000); return "none"; }
    },
  };
  // TestFlight only: tap the word "Levels" at the top of the Levels screen 7 times to see how the ads are doing
  let taps = 0, at = 0;
  document.addEventListener("click", (e) => {
    if (!beta || !(e.target.closest && e.target.closest("#levels .top h2"))) return;
    taps = Date.now() - at < 900 ? taps + 1 : 1; at = Date.now();
    if (taps < 7) return;
    taps = 0;
    if (confirm("Ads: " + status + ".\n\nOpen Unity's test screen the next time the app starts?")) {
      try { localStorage.setItem(SUITE, "1"); } catch (x) {}
      alert("Now close the app all the way and open it again.");
    }
  });
  setTimeout(start, 1500);
})();
