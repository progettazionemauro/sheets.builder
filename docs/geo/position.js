(function (root) {
  "use strict";

  function parsePosition(raw) {
    const value = String(raw ?? "").trim();

    if (!value) {
      return { kind: "empty", value };
    }

    // Due coordinate decimali separate da virgola
    const pattern =
      /^([+-]?(?:\d+(?:\.\d+)?|\.\d+))\s*,\s*([+-]?(?:\d+(?:\.\d+)?|\.\d+))$/;

    const match = value.match(pattern);

    if (match) {
      const lat = Number(match[1]);
      const lon = Number(match[2]);

      if (Math.abs(lat) > 90 || Math.abs(lon) > 180) {
        return { kind: "invalid", value };
      }

      return {
        kind: "coordinates",
        value,
        lat,
        lon
      };
    }

    // Un testo composto solo da simboli numerici
    // non può essere interpretato come indirizzo.
    if (/^[+\d.,\s-]+$/.test(value)) {
      return { kind: "invalid", value };
    }

    return { kind: "address", value };
  }

  function openStreetMapUrl(raw) {
    const position = parsePosition(raw);

    if (position.kind === "coordinates") {
      const { lat, lon } = position;

      return (
        `https://www.openstreetmap.org/` +
        `?mlat=${lat}&mlon=${lon}` +
        `#map=13/${lat}/${lon}`
      );
    }

    if (position.kind === "address") {
      return (
        "https://www.openstreetmap.org/search?query=" +
        encodeURIComponent(position.value)
      );
    }

    return null;
  }

  const api = { parsePosition, openStreetMapUrl };

  if (root) root.DjungoGeo = api;

  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }

})(typeof window !== "undefined" ? window : null);
