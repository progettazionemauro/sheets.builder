/* Djungo Geo — reusable Leaflet/Photon controller for generated CRUD and Viewer.
 * No network on load. The stored field value is never modified.
 */
(function (root) {
  "use strict";
  const messages = {
    it: {searching:"Ricerca dell'indirizzo…", choose:"Scegli una posizione:",
      not_found:"Indirizzo non trovato. Prova con OpenStreetMap.",
      error:"Photon non disponibile. Usa OpenStreetMap.",
      unavailable:"Mappa non disponibile. Usa OpenStreetMap.",
      coordinates:"Coordinate geografiche", invalid:"Posizione non valida", empty:"Posizione vuota"},
    en: {searching:"Looking up the address…", choose:"Choose a location:",
      not_found:"Address not found. Try OpenStreetMap.",
      error:"Photon unavailable. Use OpenStreetMap.",
      unavailable:"Map unavailable. Use OpenStreetMap.",
      coordinates:"Geographic coordinates", invalid:"Invalid position", empty:"Empty position"}
  };
  function create(options) {
    const o = options || {};
    if (!o.mapHost || !o.status || !o.choices) throw new TypeError("Geo UI elements missing");
    const geocoder = root.DjungoGeocoder.create({search:root.DjungoPhoton.create()});
    let map = null, marker = null, controller = null, revision = 0;
    function t(key) {
      const lang = typeof o.language === "function" ? o.language() : "it";
      return (messages[lang] || messages.it)[key] || key;
    }
    function cancel() {
      revision++;
      if (controller) controller.abort();
      controller = null;
      o.choices.replaceChildren();
    }
    function display(point) {
      if (!root.L) { o.status.textContent = t("unavailable"); return; }
      o.mapHost.hidden = false;
      if (!map) {
        // Clear only once: clearing an existing Leaflet container destroys its DOM.
        o.mapHost.textContent = "";
        map = root.L.map(o.mapHost);
        root.L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
          maxZoom:19, attribution:"© OpenStreetMap contributors"
        }).addTo(map);
      }
      const coordinates = [point.lat, point.lon];
      if (marker) marker.setLatLng(coordinates);
      else marker = root.L.marker(coordinates).addTo(map);
      map.setView(coordinates, 13);
      root.requestAnimationFrame(() => map.invalidateSize());
      o.status.textContent = point.label || t("coordinates");
    }
    async function open(raw) {
      cancel();
      const current = revision;
      o.mapHost.hidden = true;
      const parsed = root.DjungoGeo.parsePosition(raw);
      const url = root.DjungoGeo.openStreetMapUrl(raw);
      if (o.osm) {
        o.osm.hidden = !url;
        if (url) o.osm.href = url;
        else o.osm.removeAttribute("href");
      }
      if (parsed.kind === "empty" || parsed.kind === "invalid") {
        o.status.textContent = t(parsed.kind);
        return;
      }
      if (parsed.kind === "coordinates") {
        display({lat:parsed.lat, lon:parsed.lon, label:t("coordinates")});
        return;
      }
      o.status.textContent = t("searching");
      controller = new AbortController();
      const result = await geocoder.resolve(raw, {signal:controller.signal});
      if (current !== revision) return;
      controller = null;
      if (result.status === "resolved") { display(result.candidates[0]); return; }
      if (result.status === "ambiguous") {
        o.status.textContent = t("choose");
        result.candidates.forEach((candidate) => {
          const button = root.document.createElement("button");
          button.type = "button";
          button.className = "dj-geo-choice";
          button.textContent = candidate.label;
          button.addEventListener("click", () => {
            if (current !== revision) return;
            o.choices.replaceChildren();
            display(candidate);
          });
          o.choices.appendChild(button);
        });
        return;
      }
      o.status.textContent = t(result.status === "not_found" ? "not_found" : "error");
    }
    return {open, cancel};
  }
  const api = {create};
  if (root) root.DjungoGeoMapUI = api;
  if (typeof module !== "undefined" && module.exports) module.exports = api;
})(typeof window !== "undefined" ? window : null);
