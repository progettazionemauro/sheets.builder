"""F62 navigation tests: generated HTML and isolated JavaScript (no GAS)."""
import json
from pathlib import Path
import shutil
import subprocess
import unittest
from generators.builder_generators import _f62_navigation_js, generate_all
from test_f61_field_usability import PROJECT, field, Scripts


class Navigation(unittest.TestCase):
    def test_generated_pages(self):
        pages = generate_all(PROJECT, {'fields': [field('nota')]}, include_gas=False)
        crud, viewer = pages['docs/index.html'], pages['docs/viewer.html']
        for page in (crud, viewer):
            self.assertIn('html[data-f62-mode="user"] [data-f62-builder]', page)
            self.assertIn('id="f62SwitchPage"', page)
            self.assertIn('event.preventDefault()', page)
        for id_ in ('djungoHomeLink', 'configurationPanel', 'previewActions', 'debugPanel', 'responsePanel'):
            self.assertIn(f'data-f62-builder id="{id_}"', crud)
        self.assertIn('djF62Navigation_("crud", APP_SLUG, djungoConfirmLeave_)', crud)
        self.assertIn('djF62Navigation_("viewer", APP_SLUG, null)', viewer)
        self.assertIn('id="f62ViewerCustomize" data-f62-builder', viewer)
        self.assertIn('u.searchParams.set("mode", "user")', crud)

    def test_translation_keys(self):
        for lang in ('it', 'en'):
            d = json.loads((Path(__file__).parent / 'docs/i18n' / f'{lang}.json').read_text())
            for k in ('app.f62_open_viewer', 'app.f62_open_crud'):
                self.assertTrue(d[k])

    def test_user_friendly_labels(self):
        expected = {'it': ('Consultazione', 'Gestione dati'),
                    'en': ('View data', 'Manage data')}
        for lang, labels in expected.items():
            d = json.loads((Path(__file__).parent / 'docs/i18n' / f'{lang}.json').read_text())
            self.assertEqual((d['app.f62_open_viewer'], d['app.f62_open_crud']), labels)
            self.assertNotIn('CRUD', d['app.activation_confirm'])
        pages = generate_all(PROJECT, {'fields': [field('nota')]}, include_gas=False)
        self.assertIn('>View data</a>', pages['docs/index.html'])
        self.assertIn('>Manage data</a>', pages['docs/viewer.html'])

    @unittest.skipUnless(shutil.which('node'), 'Node unavailable')
    def test_navigation_behavior(self):
        harness = r'''
const assert = require('node:assert/strict');
function setup(path, page, embeddedFrame=false, allowLeave=true) {
  global.location = new URL(path, 'https://builder.example');
  const nodes = Object.fromEntries(['f62Navigation','f62SwitchPage','f62ViewerCustomize','f62ViewerHome'].map(id => [id, {
    hidden: false, href: '', handlers: {}, addEventListener(type, cb) {this.handlers[type]=cb;}
  }]));
  const handlers = {};
  global.document = {documentElement:{dataset:{}}, getElementById:id=>nodes[id], addEventListener:(type, cb)=>handlers[type]=cb};
  let relayed=0;
  global.window = {addEventListener:()=>{}};
  window.parent = embeddedFrame ? {djF62ToggleMode_:()=>relayed++} : window;
  global.history = {state:null, replaceState:(_s,_t,url)=>{global.location=new URL(url);}};
  djF62Navigation_(page, 'swot', page==='crud'?()=>allowLeave:null);
  function key(ctrl,alt) {let prevented=false;handlers.keydown({code:'KeyD',shiftKey:true,ctrlKey:ctrl,altKey:alt,preventDefault:()=>{prevented=true;}});return prevented;}
  return {nodes, key, get relayed(){return relayed;}, get mode(){return document.documentElement.dataset.f62Mode;}, get dest(){return new URL(nodes.f62SwitchPage.href);}};
}
let a=setup('/application/swot/index.html?mode=user&remote=1&debug=1','crud',false,false);
assert.equal(a.mode,'user');assert.equal(a.dest.pathname,'/application/swot/viewer.html');
assert.equal(a.dest.searchParams.get('mode'),'user');assert.equal(a.dest.searchParams.get('remote'),'1');assert.equal(a.dest.searchParams.has('debug'),false);
let prevented=false;a.nodes.f62SwitchPage.handlers.click({preventDefault:()=>prevented=true});assert(prevented);
assert(a.key(true,false));assert.equal(a.mode,'builder');assert.equal(a.dest.searchParams.has('mode'),false);
assert(a.key(false,true));assert.equal(a.mode,'user');assert.equal(location.searchParams.get('mode'),'user');
a=setup('/application/swot/viewer.html?mode=user&limit=100','viewer');assert.equal(a.dest.pathname,'/application/swot/index.html');assert.equal(a.dest.searchParams.get('mode'),'user');assert.equal(a.dest.searchParams.get('limit'),'100');assert.equal(a.nodes.f62ViewerCustomize.href,'/review.html?persistentApp=swot');
a=setup('/preview/session123/viewer.html?mode=user','viewer');assert.equal(a.dest.pathname,'/preview/session123/index.html');assert(a.nodes.f62ViewerCustomize.hidden);assert(a.nodes.f62ViewerHome.hidden);
a=setup('/application/swot/viewer.html?embedded=1','viewer',true);assert(a.nodes.f62Navigation.hidden);assert(a.key(true,false));assert.equal(a.relayed,1);assert.equal(location.searchParams.has('mode'),false);
a=setup('/application/swot/index.html','crud');assert.equal(a.mode,'builder');assert.equal(a.dest.searchParams.has('mode'),false);
'''
        result = subprocess.run(['node'], input=_f62_navigation_js()+'\n'+harness,
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)

if __name__ == '__main__':
    unittest.main()
