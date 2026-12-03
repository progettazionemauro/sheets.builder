"use strict";
const assert = require("node:assert/strict");
const photon = require("../docs/geo/photon.js");
const geocoder = require("../docs/geo/geocoder.js");
const geo = require("../docs/geo/position.js");
(async () => {
  const request = [];
  const payload = {type:"FeatureCollection",features:[
    {type:"Feature",properties:{name:"Empire State Building",street:"5th Avenue",housenumber:"350",city:"New York",state:"NY",postcode:"10118",country:"United States"},geometry:{type:"Point",coordinates:[-73.9856589,40.7484421]}},
    {type:"Feature",properties:{name:"WNEW-FM (New York)",city:"New York",country:"United States"},geometry:{type:"Point",coordinates:[-73.9856903,40.7484311]}},
    {type:"Feature",properties:{name:"Invalido"},geometry:{type:"Point",coordinates:[250,99]}}
  ]};
  const fakeFetch = async (url, opts) => { request.push({url,opts}); return {ok:true,json:async()=>payload}; };
  const search = photon.create({fetch:fakeFetch});
  assert.equal(request.length,0); console.log("OK: nessuna richiesta alla creazione");
  const candidates = await search("350 Fifth Avenue, New York, NY 10118, USA",{limit:3});
  assert.equal(candidates.length,2);
  assert.deepEqual([candidates[0].lat,candidates[0].lon],[40.7484421,-73.9856589]);
  console.log("OK: GeoJSON [lon,lat] -> Djungo {lat,lon}");
  assert.match(candidates[0].label,/Empire State Building/);
  assert.match(candidates[0].label,/350/);
  console.log("OK: label con nome, civico e localita");
  assert.match(request[0].url,/limit=3/);
  assert.equal(new URL(request[0].url).searchParams.get("q"),"350 Fifth Avenue, New York, NY 10118, USA");
  console.log("OK: query URL codificata e limite");
  const resolver=geocoder.create({parsePosition:geo.parsePosition,search});
  const result=await resolver.resolve("350 Fifth Avenue, New York, NY 10118, USA");
  assert.equal(result.status,"ambiguous"); assert.equal(result.candidates.length,2);
  console.log("OK: ambiguita preservata senza scelta automatica");
  const before=request.length;
  const coords=await resolver.resolve("41.8902, 12.4922");
  assert.equal(coords.status,"coordinates"); assert.equal(request.length,before);
  console.log("OK: coordinate dirette senza Photon");
  const failed=photon.create({fetch:async()=>({ok:false,status:429})});
  const fallback=await geocoder.create({parsePosition:geo.parsePosition,search:failed}).resolve("Via Roma 25, Roma");
  assert.equal(fallback.status,"error");
  console.log("OK: rate limit trattato come errore gestibile");
  await assert.rejects(()=>photon.create({endpoint:"http://example.org/api",fetch:fakeFetch})("x"), /Endpoint/);
  console.log("OK: endpoint HTTP non sicuro rifiutato");
  console.log("8 CONTROLLI PHOTON SUPERATI — zero richieste di rete");
})().catch(err=>{console.error(err);process.exitCode=1;});
