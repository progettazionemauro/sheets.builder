"""F61 isolated presentation tests; no GAS, network, registry or Flask startup."""
import ast
from copy import deepcopy
from html.parser import HTMLParser
import json
from pathlib import Path
import shutil
import subprocess
import unittest

from generators.builder_generators import (
    field_map_from_schema, _html_input_for_field, _generate_payload_js, _uses_multiline,
    generate_all, generate_gas_backend,
)
from generators.field_preferences_f61 import F61_KEYS, normalize_f61, merge_f61
from f60_revision_core import prepare_structural_revision
from schema_revision_f60 import compare_schema_revisions

ROOT = Path(__file__).resolve().parent
PREFS = dict(inputMode="multiline", inputRows=8,
             helpText="Prima riga\nSeconda: <script>alert(1)</script>",
             columnWidth=350, wrapText=True)
PROJECT = dict(projectName="F61 test", entityName="F61 test", sheetName="Dati",
               projectSlug="f61-test", backendName="f61-test-backend",
               adminPassword="TEST-NOT-A-SECRET", buildMarker="F61-test",
               source=dict(type="google_sheet", spreadsheetId="test-sheet", sheetId="0", sheetName="Dati"))


def field(name, kind="string", **kw):
    return dict(name=name, label=name, type=kind, computed=False, locked=False,
                required=False, visibleInForm=True, visibleInViewer=True, **kw)


def state(fields):
    return dict(project=deepcopy(PROJECT), fields=deepcopy(fields), enums={}, enumStyles={}, constraints={})


class Scripts(HTMLParser):
    def __init__(self):
        super().__init__(); self.parts=[]; self.current=None
    def handle_starttag(self, tag, attrs):
        if tag == 'script' and not dict(attrs).get('src'):
            self.current = []
    def handle_data(self, data):
        if self.current is not None: self.current.append(data)
    def handle_endtag(self, tag):
        if tag == 'script' and self.current is not None:
            self.parts.append(''.join(self.current)); self.current=None


def pure_server_functions():
    # The archive is deliberately partial. Extract the actual pure functions
    # without starting Flask or reading/writing a real application registry.
    names = {"restore_saved_sheet_preferences", "merge_persistent_preferences",
             "prepare_additive_schema_evolution_", "builder_state_to_runtime_data"}
    tree = ast.parse((ROOT / 'server.py').read_text(encoding='utf-8'))
    functions = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert len(functions) == len(names)
    from typing import Dict, Any
    ns = dict(F61_KEYS=F61_KEYS, merge_f61=merge_f61, Dict=Dict, Any=Any)
    exec(compile(ast.Module(body=functions, type_ignores=[]), 'server.py', 'exec'), ns)
    return ns


class FieldUsability(unittest.TestCase):
    def test_legacy_defaults(self):
        f = field_map_from_schema({'fields':[field('nota')]})[0]
        self.assertIn('<input id="nota"', _html_input_for_field(f, {}))
        self.assertNotIn('<textarea', _html_input_for_field(f, {}))
        self.assertNotIn('dj-field-help', _html_input_for_field(f, {}))
        self.assertIsNone(f.column_width)
        self.assertFalse(f.wrap_text)

    def test_multiline_and_escaped_help(self):
        f = field_map_from_schema({'fields':[field('nota', **PREFS)]})[0]
        h = _html_input_for_field(f,{})
        self.assertIn('<textarea id="nota" rows="8"', h)
        self.assertIn('Prima riga\nSeconda: &lt;script&gt;', h)
        self.assertNotIn('<script>', h)
        self.assertIn('<details class="dj-field-help">', h)
        self.assertIn('.value.trim()', _generate_payload_js([f]))

    def test_special_controls_preserved(self):
        for kind, display in [('int','text'),('enum','text'),('date','text'),('string','geo'),('string','image'),('string','link')]:
            with self.subTest(kind=kind, display=display):
                f = field_map_from_schema({'fields':[field('test', kind, displayType=display, enumValues=['A','B'], **PREFS)]})[0]
                h = _html_input_for_field(f,{})
                self.assertNotIn('<textarea', h)
                self.assertIn('dj-field-help',h)
                if kind=='enum': self.assertIn('<select id="test">',h)
                if kind=='int': self.assertIn('type="number"',h)
                if display=='geo': self.assertIn('dj-geo-preview-trigger',h)

    def test_normalization(self):
        v = normalize_f61(dict(inputMode='bad', inputRows=True, columnWidth='500', helpText=42, wrapText='true'))
        self.assertEqual(v, dict(inputMode='singleline',inputRows=5,columnWidth=None,helpText='',wrapText=False))
        self.assertEqual(len(normalize_f61({'helpText':'a'*5000})['helpText']),4000)
        self.assertEqual(normalize_f61({'inputRows':30,'columnWidth':1200})['columnWidth'],1200)

    def test_merge_and_clear(self):
        target=field('nota', **PREFS)
        merge_f61(target, {'helpText':'','columnWidth':None,'wrapText':False,'type':'int'})
        self.assertEqual(target['type'],'string')
        self.assertEqual(target['helpText'],'')
        self.assertIsNone(target['columnWidth'])
        self.assertFalse(target['wrapText'])
        self.assertEqual(target['inputRows'],8)

    def test_f58_additive_retains_preferences(self):
        ns=pure_server_functions()
        original=state([field('nota', **PREFS)])
        fresh=state([field('nota'),field('extra')])
        evolved, proposed=ns['prepare_additive_schema_evolution_'](original,fresh)
        merged=ns['merge_persistent_preferences'](evolved,proposed)
        for key,value in PREFS.items(): self.assertEqual(merged['fields'][0][key],value)
        self.assertEqual(len(merged['fields']),2)
        self.assertEqual(original['fields'][0]['helpText'],PREFS['helpText'])

    def test_saved_preference_restore_and_configuration(self):
        ns=pure_server_functions()
        original=state([field('nota', **PREFS)])
        fresh=state([field('nota')])
        registry={'apps':{'f61-test':dict(spreadsheetId='test-sheet',sheetId='0',schema=original)}}
        restored=ns['restore_saved_sheet_preferences'](fresh,registry)
        for key,value in PREFS.items(): self.assertEqual(restored['fields'][0][key],value)
        restored['fields'][0]['helpText']=''
        restored['fields'][0]['columnWidth']=220
        merged=ns['merge_persistent_preferences'](original,restored)
        self.assertEqual(merged['fields'][0]['helpText'],'')
        self.assertEqual(merged['fields'][0]['columnWidth'],220)
        _,schema=ns['builder_state_to_runtime_data'](merged)
        self.assertEqual(schema['fields'][0]['inputRows'],8)

    def test_f60_reorder_and_technical_change(self):
        old=state([field('nota', **PREFS),field('extra'),field('quantity', 'string', **PREFS)])
        new=state([field('extra'),field('nota'),field('quantity','int')])
        result,diff=prepare_structural_revision(old,new)
        self.assertTrue(diff['requires_explicit_approval'])
        for key,value in PREFS.items(): self.assertEqual(result['fields'][1][key],value)
        self.assertNotIn('helpText',result['fields'][2])
        new['fields'][1]['helpText']='New note'
        new['fields'][1]['columnWidth']=None
        result,_=prepare_structural_revision(old,new)
        self.assertEqual(result['fields'][1]['helpText'],'New note')
        self.assertIsNone(result['fields'][1]['columnWidth'])

    def test_preferences_do_not_trigger_structural_revision(self):
        old=state([field('nota')]); new=state([field('nota', **PREFS)])
        self.assertTrue(compare_schema_revisions(old,new)['compatible_additive'])

    def test_generated_viewer_and_crud(self):
        fields=[field('nota',**PREFS),field('anno','int'),field('stato','enum',enumValues=['A','B'],helpText='Choose')]
        generated=generate_all(PROJECT, {'fields':fields},include_gas=False)
        viewer=generated['docs/viewer.html']; crud=generated['docs/index.html']
        self.assertIn('"width": 350',viewer)
        self.assertIn('"wrap": true',viewer)
        self.assertEqual(viewer.count('attachWidthEvents_();'),2)
        self.assertIn('columnResized',viewer)
        self.assertIn('f61ResetWidths',viewer)
        self.assertIn('variableHeight',viewer)
        self.assertIn('<textarea id="nota" rows="8"',crud)
        self.assertIn('input, select, textarea, button',crud)

    def test_multiline_forces_viewer_wrap(self):
        for explicit in ({}, {'wrapText': False}, {'wrapText': True}):
            schema = {'fields': [field('nota', inputMode='multiline', **explicit)]}
            generated = generate_all(PROJECT, schema, include_gas=False)
            self.assertIn('<textarea id="nota"', generated['docs/index.html'])
            self.assertIn('"wrap": true', generated['docs/viewer.html'])
            self.assertIn('row.normalizeHeight()', generated['docs/viewer.html'])
            self.assertIn('span.textContent = value', generated['docs/viewer.html'])

    def test_singleline_and_special_fields_keep_independent_wrap(self):
        for kind, display, mode in [('string','text','singleline'),
                                    ('string','geo','multiline'),
                                    ('enum','text','multiline')]:
            schema = {'fields': [field('nota', kind, displayType=display,
                                      inputMode=mode, wrapText=False)]}
            f = field_map_from_schema(schema)[0]
            self.assertFalse(_uses_multiline(f))
            self.assertNotIn('<textarea id="nota"', _html_input_for_field(f, {}))
            # The partial source archive does not include docs/geo assets.
            if display != "geo":
                generated = generate_all(PROJECT, schema, include_gas=False)
                self.assertIn('"wrap": false', generated['docs/viewer.html'])
        schema = {'fields': [field('nota', inputMode='singleline', wrapText=True)]}
        self.assertIn('"wrap": true', generate_all(PROJECT, schema, include_gas=False)['docs/viewer.html'])

    def test_review_wrap_automatic(self):
        review = (ROOT / 'docs' / 'review.html').read_text()
        self.assertIn('wrap.disabled = multilineViewerRequired(field)', review)
        self.assertIn('syncMultilineViewer(field, idx)', review)
        self.assertIn('field.wrapText || multilineViewerRequired(field)', review)

    @unittest.skipUnless(shutil.which('node'), 'Node not installed')
    def test_width_persistence_across_preview_and_persistent_paths(self):
        viewer = generate_all(PROJECT, {'fields':[field('nota', **PREFS)]},
                              include_gas=False)['docs/viewer.html']
        block = viewer[viewer.index('  const WIDTH_KEY ='):viewer.index('    async function apiCall_')]
        harness = r"""
const assert = require('node:assert/strict');
const store = new Map();
const localStorage = {getItem: k => store.get(k) ?? null,
  setItem: (k,v) => store.set(k,v), removeItem: k => store.delete(k)};
function session(APP_SLUG, PREVIEW_SESSION_ID, pathname, base=350) {
  const location = {pathname};
  const COLUMN_UI = {nota:{width:base,wrap:false}};
  const resolveFieldKey = x => x;
  let resize, reset;
  const DATA_TABLE = {on: (name,fn) => {assert.equal(name,'columnResized');resize=fn;},
    setColumns: () => {}};
  const LAST_HEADERS = ['nota'];
  const buildColumns = () => [];
  const document = {getElementById: () => ({addEventListener: (name,fn) => {reset=fn;}})};
""" + block + r"""
  attachWidthEvents_();
  return {width: () => columnWidth_('nota'), resize: w => resize({getField:()=> 'nota',getWidth:()=>w}), reset};
}
const a = session('one','preview1','/preview/preview1/viewer.html');
assert.equal(a.width(),350); a.resize(220);
assert.equal(session('one','preview2','/preview/preview2/viewer.html').width(),220);
assert.equal(session('one','','/application/one/viewer.html').width(),220);
assert.equal(session('two','','/application/two/viewer.html').width(),350);
assert.equal(session('one','','/application/one/viewer.html',400).width(),400);
const b = session('one','','/application/one/viewer.html'); b.resize(480);
assert.equal(session('one','','/application/one/viewer.html').width(),480);
b.reset(); assert.equal(session('one','preview3','/preview/preview3/viewer.html').width(),350);
"""
        result = subprocess.run(['node'], input=harness, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_gas_unaffected_by_ui_preferences(self):
        a={'fields':[field('nota')]}; b={'fields':[field('nota',**PREFS)]}
        self.assertEqual(generate_gas_backend(PROJECT,a),generate_gas_backend(PROJECT,b))

    def test_catalogs(self):
        for lang in ('it','en'):
            d=json.loads((ROOT/'docs'/'i18n'/f'{lang}.json').read_text())
            for k in ('review.f61_options','review.f61_input_mode','review.f61_singleline','review.f61_multiline','review.f61_rows','review.f61_help','review.f61_width','review.f61_auto','review.f61_wrap','app.field_help','app.reset_widths'):
                self.assertTrue(d[k])

    @unittest.skipUnless(shutil.which('node'),'Node not installed')
    def test_inline_javascript_syntax(self):
        generated=generate_all(PROJECT,{'fields':[field('nota',**PREFS)]},include_gas=False)
        for name,html in list(generated.items())+[('review', (ROOT/'docs'/'review.html').read_text())]:
            parser=Scripts();parser.feed(html)
            self.assertTrue(parser.parts)
            for i,source in enumerate(parser.parts):
                p=subprocess.run(['node','--check'],input=source,text=True,capture_output=True)
                self.assertEqual(p.returncode,0,f'{name} script {i}: {p.stderr}')

if __name__=='__main__': unittest.main()
