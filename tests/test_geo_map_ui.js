/* F49.3C.3 — deterministic UI contract tests, no network. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');

class Element {
  constructor() { this.hidden = false; this.children = []; this.textContent = ''; this.listeners = {}; this.href = ''; }
  replaceChildren() { this.children = []; }
  appendChild(element) { this.children.push(element); }
  addEventListener(event, handler) { this.listeners[event] = handler; }
  click() { if (this.listeners.click) this.listeners.click(); }
  removeAttribute(name) { if (name === 'href') this.href = ''; }
}
const host = new Element();
const status = new Element();
const choices = new Element();
const osm = new Element();
let fetchCount = 0;
let createMapCount = 0;
let clearCount = 0;
let markerCoords = null;
let lastView = null;
let map = null;
const L = {
  map(element) { createMapCount++; map = {
    setView(point) { lastView = [...point]; },
    invalidateSize() {}
  }; return map; },
  tileLayer() { return {addTo(){}}; },
  marker(point) { markerCoords = [...point]; return {addTo() {return this;}, setLatLng(next) {markerCoords = [...next];}}; }
};
let pendingResolve;
const window = {
  L,
  document:{ createElement() {return new Element();} },
  requestAnimationFrame(callback) {callback();},
  DjungoGeo: {
    parsePosition(raw) {
      if (!raw) return {kind:'empty', value:raw};
      if (raw.startsWith('40,')) return {kind:'coordinates', value:raw, lat:40, lon:-73};
      if (raw === '???') return {kind:'invalid', value:raw};
      return {kind:'address', value:raw};
    },
    openStreetMapUrl(raw) {return raw ? 'https://www.openstreetmap.org/search?query='+encodeURIComponent(raw) : null;}
  },
  DjungoPhoton:{ create() {return async () => {fetchCount++; return [];};} },
  DjungoGeocoder:{ create() {return {resolve(raw) {
    if (raw === 'ambiguous') return Promise.resolve({status:'ambiguous', candidates:[
      {label:'One',lat:40,lon:-73},{label:'Two',lat:41,lon:-74}]});
    if (raw === 'missing') return Promise.resolve({status:'not_found', candidates:[]});
    if (raw === 'pending') return new Promise(resolve => {pendingResolve = resolve;});
    return Promise.resolve({status:'resolved',candidates:[{label:'Place',lat:40,lon:-73}]});
  } };} }
};
const context = {window, AbortController, setTimeout, clearTimeout, module:{exports:{}}};
vm.runInNewContext(fs.readFileSync(path.join(__dirname,'..','docs','geo','map_ui.js'),'utf8'),context);
const ui = window.DjungoGeoMapUI.create({mapHost:host,status,choices,osm,language:()=> 'it'});
async function main() {
  assert.equal(fetchCount,0,'no network on initialization');
  await ui.open('40,-73');
  assert.deepEqual(markerCoords,[40,-73]);
  assert.equal(createMapCount,1);
  assert.equal(host.hidden,false);
  await ui.open('40,-73');
  assert.equal(createMapCount,1,'Leaflet map reused after reopening');
  await ui.open('ambiguous');
  assert.equal(choices.children.length,2);
  assert.equal(host.hidden,true,'do not automatically select ambiguous locations');
  choices.children[1].click();
  assert.deepEqual(markerCoords,[41,-74]);
  assert.equal(choices.children.length,0);
  assert.equal(osm.hidden,false,'fallback link preserved');
  await ui.open('missing');
  assert.equal(host.hidden,true);
  assert.match(status.textContent,/non trovato/);
  const task = ui.open('pending');
  ui.cancel();
  pendingResolve({status:'resolved',candidates:[{label:'Late',lat:3,lon:4}]});
  await task;
  assert.equal(host.hidden,true,'cancelled response cannot show map');
  assert.equal(fetchCount,0,'mock search: no real HTTP requests');
  console.log('F49.3C.3: 7 CONTROLLI UI SUPERATI — zero richieste di rete');
}
main().catch(error=>{console.error(error);process.exitCode=1;});
