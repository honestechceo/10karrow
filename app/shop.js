// Socket packs, iPhone app only (added by scripts/prepare-web.mjs). The native half is plugins/ads, ArrowsShop.
// Gives the game window.ArrowShop. What each pack holds is PACKS in web/index.html. The game's take(id, key) saves it
// and answers true, and only then is Apple told the purchase is finished, so nothing paid for can get lost.
(() => {
  const C = window.Capacitor;
  if (!(C && C.isNativePlatform && C.isNativePlatform() && C.registerPlugin)) return;
  if (!C.isPluginAvailable("ArrowsShop")) return; // an older app build
  const S = C.registerPlugin("ArrowsShop"), APP = "com.honestech.tenthousandarrows.";
  const note = (m) => console.log("[shop] " + m), short = (id) => String(id).replace(APP, "");
  let prices = {}, take = null, asking = null;
  async function hand(t) {
    if (!take || !take(short(t.id), t.key)) return false;
    try { await S.done({ tx: t.tx }); } catch (e) { note("could not finish: " + e.message); } // it comes back, and the game knows it by its key
    return true;
  }
  window.ArrowShop = {
    price: (k) => prices[k] || "",
    // asks Apple for the prices. No signal, or packs that are not for sale yet, means no prices and nothing is shown
    look(keys) {
      return asking = asking || S.products({ ids: keys.map((k) => APP + k) }).then((r) => {
        prices = {}; for (const p of r.products) prices[short(p.id)] = p.price;
        note(r.products.length + " packs for sale" + (r.off ? " (purchases are turned off on this phone)" : ""));
      }).catch((e) => note("no prices: " + e.message)).finally(() => { asking = null; });
    },
    // 'bought', 'pending' (a parent has to approve), 'cancelled' or 'failed'
    async buy(k) {
      try {
        const r = await S.buy({ id: APP + k });
        if (r.result == "bought") return (await hand(r)) ? "bought" : "failed";
        return r.result == "unverified" ? "failed" : r.result;
      } catch (e) { note("could not buy: " + e.message); return "failed"; }
    },
    async restore() { const { list } = await S.restore(); let n = 0; for (const t of list) if (await hand(t)) n++; return n; },
    // the game is ready: from now on give it everything that was paid for and not handed over yet
    async start(fn) {
      take = fn;
      S.addListener("bought", hand);
      try { const { list } = await S.waiting(); for (const t of list) await hand(t); } catch (e) { note("could not look for purchases: " + e.message); }
    },
  };
  if (window.arrowPacks) window.arrowPacks();
})();
