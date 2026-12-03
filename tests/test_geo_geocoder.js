"use strict";
const assert = require("node:assert/strict");
const geo = require("../docs/geo/position.js");
const geocoder = require("../docs/geo/geocoder.js");
const create = (search) => geocoder.create({ parsePosition: geo.parsePosition, search });

(async () => {
  let calls = 0;
  const single = create(async (address, ctx) => {
    calls++;
    assert.equal(address, "350 Fifth Avenue, New York, NY 10118, USA");
    assert.equal(ctx.limit, 5);
    return [{ label: address, lat: 40.7484, lon: -73.9857 }];
  });
  let r = await single.resolve("350 Fifth Avenue, New York, NY 10118, USA");
  assert.equal(r.status, "resolved");
  assert.deepEqual(r.candidates[0], { label: "350 Fifth Avenue, New York, NY 10118, USA", lat: 40.7484, lon: -73.9857 });
  console.log("OK: un indirizzo -> candidato unico");

  r = await single.resolve("41.8902, 12.4922");
  assert.equal(r.status, "coordinates");
  assert.equal(calls, 1);
  console.log("OK: coordinate senza consultare il provider");

  r = await single.resolve("95, 12.4922");
  assert.equal(r.status, "invalid");
  assert.equal(calls, 1);
  console.log("OK: coordinate non valide senza chiamate");

  r = await single.resolve("  ");
  assert.equal(r.status, "empty");
  console.log("OK: campo vuoto");

  r = await create().resolve("Via Roma 25, Roma, Italia");
  assert.equal(r.status, "unconfigured");
  console.log("OK: provider non configurato, nessuna chiamata esterna");

  r = await create(async () => [{ label: "Centro A", lat: 41.9, lon: 12.5 }, { label: "Centro B", lat: 42, lon: 13 }]).resolve("Centro");
  assert.equal(r.status, "ambiguous");
  assert.equal(r.candidates.length, 2);
  console.log("OK: risultati ambigui senza selezione arbitraria");

  r = await create(async () => []).resolve("Indirizzo introvabile");
  assert.equal(r.status, "not_found");
  console.log("OK: nessun risultato");

  r = await create(async () => [{ label: "Bad", lat: 999, lon: 12 }, { label: "Good", lat: "43.1", lon: "10.1" }]).resolve("Luogo");
  assert.equal(r.status, "resolved");
  assert.equal(r.candidates[0].lat, 43.1);
  console.log("OK: validazione coordinate del provider");

  r = await create(async () => { throw new Error("provider error"); }).resolve("Via Roma 25");
  assert.equal(r.status, "error");
  console.log("OK: errore del provider isolato");

  const controller = new AbortController();
  controller.abort();
  r = await single.resolve("Via Roma 25", { signal: controller.signal });
  assert.equal(r.status, "cancelled");
  console.log("OK: richiesta annullata");
  console.log("TUTTI I TEST SUPERATI — nessuna richiesta di rete");
})().catch(err => { console.error(err); process.exitCode = 1; });
