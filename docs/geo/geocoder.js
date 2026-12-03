/* Djungo Geo — contratto geocodifica indipendente dal provider.
 * Nessuna chiamata di rete: il chiamante fornisce esplicitamente search(address, {signal}).
 * Richiede docs/geo/position.js (DjungoGeo.parsePosition).
 */
(function (root) {
  "use strict";

  function create(options) {
    const opts = options || {};
    const parse = opts.parsePosition || (root.DjungoGeo && root.DjungoGeo.parsePosition);
    if (typeof parse !== "function") {
      throw new TypeError("DjungoGeo.parsePosition non disponibile");
    }
    const search = opts.search;
    const maxResults = Number.isInteger(opts.maxResults) && opts.maxResults > 0
      ? Math.min(opts.maxResults, 50) : 5;

    function normalize(candidate) {
      if (!candidate || typeof candidate !== "object") return null;
      const lat = Number(candidate.lat);
      const lon = Number(candidate.lon);
      if (candidate.lat == null || candidate.lon == null ||
          String(candidate.lat).trim() === "" || String(candidate.lon).trim() === "" ||
          !Number.isFinite(lat) || !Number.isFinite(lon) ||
          Math.abs(lat) > 90 || Math.abs(lon) > 180) return null;
      const label = String(candidate.label ?? "").trim();
      if (!label) return null;
      return { label, lat, lon };
    }

    async function resolve(raw, context) {
      const position = parse(raw);
      if (position.kind === "empty") return { status: "empty", candidates: [] };
      if (position.kind === "invalid") return { status: "invalid", candidates: [] };
      if (position.kind === "coordinates") {
        return {
          status: "coordinates",
          candidates: [{ label: position.value, lat: position.lat, lon: position.lon }]
        };
      }
      if (position.kind !== "address") return { status: "invalid", candidates: [] };
      if (typeof search !== "function") return { status: "unconfigured", candidates: [] };
      const signal = context && context.signal;
      if (signal && signal.aborted) return { status: "cancelled", candidates: [] };

      try {
        // Il provider deve restituire {label, lat, lon}[]; non assume API o geografie nazionali.
        const rawResults = await search(position.value, { signal, limit: maxResults });
        if (signal && signal.aborted) return { status: "cancelled", candidates: [] };
        if (!Array.isArray(rawResults)) return { status: "error", candidates: [] };
        const candidates = rawResults.map(normalize).filter(Boolean).slice(0, maxResults);
        if (!candidates.length) return { status: "not_found", candidates: [] };
        return { status: candidates.length === 1 ? "resolved" : "ambiguous", candidates };
      } catch (error) {
        if ((signal && signal.aborted) || (error && error.name === "AbortError")) {
          return { status: "cancelled", candidates: [] };
        }
        // Non mostrare messaggi del provider all'utente: potrebbero contenere dati sensibili.
        return { status: "error", candidates: [] };
      }
    }

    return { resolve };
  }

  const api = { create };
  if (root) root.DjungoGeocoder = api;
  if (typeof module !== "undefined" && module.exports) module.exports = api;
})(typeof window !== "undefined" ? window : null);
