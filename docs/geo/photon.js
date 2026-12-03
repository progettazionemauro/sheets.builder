/* Djungo Geo — Photon adapter opzionale, nessuna API key.
 * Restituisce candidati nel contratto di DjungoGeocoder.create({search}).
 * La chiamata di rete avviene solo quando search(address) viene invocata.
 */
(function (root) {
  "use strict";
  function create(options) {
    const opts = options || {};
    const endpoint = opts.endpoint || "https://photon.komoot.io/api/";
    const fetchImpl = opts.fetch || (typeof fetch === "function" ? fetch.bind(root) : null);
    if (typeof fetchImpl !== "function") throw new TypeError("fetch non disponibile");
    const timeoutMs = Number.isFinite(opts.timeoutMs) && opts.timeoutMs > 0 ? opts.timeoutMs : 10000;

    return async function search(address, context) {
      const ctx = context || {};
      const limit = Number.isInteger(ctx.limit) && ctx.limit > 0 ? Math.min(ctx.limit, 10) : 5;
      const url = new URL(endpoint);
      if (url.protocol !== "https:" && !(url.hostname === "localhost" || url.hostname === "127.0.0.1")) {
        throw new Error("Endpoint Photon deve usare HTTPS (salvo localhost)");
      }
      url.searchParams.set("q", String(address));
      url.searchParams.set("limit", String(limit));
      const controller = new AbortController();
      const signal = ctx.signal;
      let abortExternal;
      if (signal) {
        if (signal.aborted) { controller.abort(); }
        else { abortExternal = () => controller.abort(); signal.addEventListener("abort", abortExternal, { once: true }); }
      }
      const timer = setTimeout(() => controller.abort(), timeoutMs);
      try {
        const response = await fetchImpl(url.toString(), { signal: controller.signal, headers: { Accept: "application/geo+json, application/json" } });
        if (!response.ok) throw new Error("Photon HTTP " + response.status);
        const data = await response.json();
        if (!data || !Array.isArray(data.features)) throw new TypeError("Risposta Photon non valida");
        return data.features.slice(0, limit).map((feature) => {
          const coords = feature && feature.geometry && feature.geometry.coordinates;
          const p = feature && feature.properties || {};
          if (!Array.isArray(coords) || coords.length < 2) return null;
          const lon = Number(coords[0]);
          const lat = Number(coords[1]);
          if (!Number.isFinite(lat) || !Number.isFinite(lon) || Math.abs(lat) > 90 || Math.abs(lon) > 180) return null;
          const street = [p.street, p.housenumber].filter(Boolean).join(" ");
          const label = [p.name, street, p.city || p.locality, p.state, p.postcode, p.country]
            .filter(Boolean).map(String).filter((value, i, all) => all.indexOf(value) === i).join(", ").trim();
          return label ? { label, lat, lon } : null;
        }).filter(Boolean);
      } finally {
        clearTimeout(timer);
        if (signal && abortExternal) signal.removeEventListener("abort", abortExternal);
      }
    };
  }
  const api = { create };
  if (root) root.DjungoPhoton = api;
  if (typeof module !== "undefined" && module.exports) module.exports = api;
})(typeof window !== "undefined" ? window : null);
