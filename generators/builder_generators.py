from __future__ import annotations

import json
import html
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List

from generators.field_preferences_f61 import normalize_f61


# ============================================================
# DATA MODEL
# ============================================================

@dataclass
class FieldDef:
    name: str
    label: str
    original_header: str
    type: str
    required: bool
    computed: bool
    visible_in_form: bool
    visible_in_viewer: bool
    enum_values: List[str]
    locked: bool = False
    enum_styles: Dict[str, Dict[str, str]] | None = None
    formula_source: str | None = None
    formula_anchor_row: int | None = None
    formula_mode: str | None = None
    sort_type: str = "auto"
    display_type: str = "text"
    input_mode: str = "singleline"
    input_rows: int = 5
    help_text: str = ""
    column_width: int | None = None
    wrap_text: bool = False


# ============================================================
# HELPERS
# ============================================================

def js_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def js_pretty(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2)


def slugify_for_dom(name: str) -> str:
    s = name.strip().lower()
    s = re.sub(r"[^\w\s-]", "", s, flags=re.UNICODE)
    s = re.sub(r"[\s\-]+", "_", s)
    if not s:
        s = "field"
    if s[0].isdigit():
        s = f"f_{s}"
    return s


def escape_html(s: str) -> str:
    return html.escape(s, quote=True)


def field_map_from_schema(fields_schema: Dict[str, Any]) -> List[FieldDef]:
    out: List[FieldDef] = []
    for raw in fields_schema.get("fields", []):
        ui = normalize_f61(raw)
        out.append(
            FieldDef(
                input_mode=ui["inputMode"], input_rows=ui["inputRows"],
                help_text=ui["helpText"], column_width=ui["columnWidth"],
                wrap_text=ui["wrapText"],
                name=raw["name"],
                label=raw.get("label", raw["name"]),
                type=raw.get("type", "string"),
                original_header=raw.get("originalHeader", raw["name"]),
                required=bool(raw.get("required", False)),
                computed=bool(raw.get("computed", False)),
                visible_in_form=bool(raw.get("visibleInForm", False)),
                visible_in_viewer=bool(raw.get("visibleInViewer", False)),
                enum_values=list(raw.get("enumValues", []) or []),
                locked=bool(raw.get("locked", False)),
                enum_styles=dict(raw.get("enumStyles", {}) or {}),
                formula_source=raw.get("formulaSource"),
                formula_anchor_row=raw.get("formulaAnchorRow"),
                formula_mode=raw.get("formulaMode"),
                sort_type="number" if (raw.get("locked") and raw.get("computed")
                    and raw.get("type") == "int") else (
                    raw.get("sortType", "auto") if raw.get("sortType") in
                    ("auto", "string", "number", "date_it", "datetime_it")
                    else "auto"),
                display_type="text" if (raw.get("locked") and raw.get("computed")
                    and raw.get("type") == "int") else (
                    raw.get("displayType", "text") if raw.get("displayType") in
                    ("text", "link", "image", "geo") else "text"),
            )
        )
    return out


def non_computed_fields(fields: List[FieldDef]) -> List[FieldDef]:
    return [f for f in fields if not f.computed]


def form_fields(fields: List[FieldDef]) -> List[FieldDef]:
    return [f for f in fields if f.visible_in_form and not f.computed]


def viewer_fields(fields: List[FieldDef]) -> List[FieldDef]:
    return [f for f in fields if f.visible_in_viewer]


def required_on_insert(fields: List[FieldDef]) -> List[str]:
    return [f.name for f in fields if f.required and not f.computed]


def optional_on_insert(fields: List[FieldDef]) -> List[str]:
    return [f.name for f in fields if not f.required and not f.computed]


def computed_fields(fields: List[FieldDef]) -> List[str]:
    return [f.name for f in fields if f.computed]


def enum_map(fields: List[FieldDef]) -> Dict[str, List[str]]:
    return {f.name: f.enum_values for f in fields if f.enum_values}


def enum_styles_map(fields: List[FieldDef]) -> Dict[str, Dict[str, Dict[str, str]]]:
    out: Dict[str, Dict[str, Dict[str, str]]] = {}
    for f in fields:
        if f.enum_styles:
            out[f.name] = f.enum_styles
    return out


def constraints_from_schema(fields_schema: Dict[str, Any]) -> Dict[str, Any]:
    return dict(fields_schema.get("constraints", {}))


def _normalize_formula_for_gs_template(formula: str, target_row_var: str = "rowNumber") -> str:
    """
    Rimpiazza i riferimenti di riga non assoluti con ${rowNumber} o ${row}.
    Esempi:
      C2     -> C${rowNumber}
      $C2    -> $C${rowNumber}
      C$2    -> C$2
      $C$2   -> $C$2
      D2:D99 -> D${rowNumber}:D${rowNumber}   (comportamento base)
    """
    if not formula:
        return ""

    pattern = re.compile(r'(?<![A-Z0-9_])(\$?[A-Z]{1,3})(\$?)(\d+)')

    def repl(match: re.Match[str]) -> str:
        col = match.group(1)
        dollar_row = match.group(2)
        row_num = match.group(3)

        if dollar_row == "$":
            return f"{col}${row_num}"

        return f"{col}${{{target_row_var}}}"

    return pattern.sub(repl, formula)


def _js_template_literal_escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace("`", "\\`")


# ============================================================
# BACKEND GENERATOR (codice.gs)
# ============================================================

def _generate_backend_insert_extract(fields: List[FieldDef]) -> str:
    lines = []
    for f in non_computed_fields(fields):
        var_name = slugify_for_dom(f.name)
        if f.type == "int":
            lines.append(
                f'  const {var_name} = clampInt_(p[{js_string(f.name)}], -999999999, 999999999, 0);'
            )
        else:
            lines.append(
                f'  const {var_name} = norm_(p[{js_string(f.name)}]);'
            )
    return "\n".join(lines)


def _generate_backend_insert_missing(fields: List[FieldDef]) -> str:
    lines = ['  const missing = [];']
    for f in non_computed_fields(fields):
        if not f.required:
            continue

        var_name = slugify_for_dom(f.name)
        if f.type == "int":
            lines.append(
                f'  if (!{var_name} && {var_name} !== 0) missing.push({js_string(f.name)});'
            )
        else:
            lines.append(
                f'  if (!{var_name}) missing.push({js_string(f.name)});'
            )

    lines.append('  if (missing.length) return { ok: false, error: "Missing required fields", missing };')
    return "\n".join(lines)


def _generate_backend_insert_validations(fields: List[FieldDef], constraints: Dict[str, Any]) -> str:
    lines: List[str] = []

    for f in non_computed_fields(fields):
        c = constraints.get(f.name, {})
        var_name = slugify_for_dom(f.name)

        if f.type == "string":
            max_len = c.get("maxLen")
            if max_len:
                lines.append(
                    f'  if ({var_name} && {var_name}.length > {int(max_len)}) return {{ ok: false, error: {js_string(f"{f.name} too long (max {max_len})")} }};'
                )

        if f.type == "int":
            min_v = c.get("min")
            max_v = c.get("max")
            if min_v is not None:
                lines.append(
                    f'  if ({var_name} && {var_name} < {int(min_v)}) return {{ ok: false, error: {js_string(f"{f.name} below min {min_v}")} }};'
                )
            if max_v is not None:
                lines.append(
                    f'  if ({var_name} && {var_name} > {int(max_v)}) return {{ ok: false, error: {js_string(f"{f.name} above max {max_v}")} }};'
                )

        if f.type == "enum" and f.enum_values:
            allowed_name = f"ENUM_{slugify_for_dom(f.name).upper()}"
            lines.append(
                f'  if ({var_name} && {allowed_name}.indexOf({var_name}) === -1) return {{ ok: false, error: {js_string(f"{f.name} not allowed")}, allowed: {allowed_name} }};'
            )

    return "\n".join(lines)


def _generate_backend_enum_constants(fields: List[FieldDef]) -> str:
    lines = []
    for f in fields:
        if f.type == "enum" and f.enum_values:
            const_name = f"ENUM_{slugify_for_dom(f.name).upper()}"
            lines.append(f"const {const_name} = {js_pretty(f.enum_values)};")
    return "\n".join(lines)


def _generate_backend_row_write(fields: List[FieldDef]) -> str:
    row_values = []
    for f in fields:
        if f.computed and f.name == "id":
            row_values.append("id")
        elif f.computed:
            row_values.append('""')
        else:
            row_values.append(slugify_for_dom(f.name))
    return ",\n    ".join(row_values)


def _generate_backend_computed_formula_write(fields: List[FieldDef], mode: str) -> str:
    target_var = "rowNumber" if mode == "insert" else "row"
    lines: List[str] = []

    for idx, f in enumerate(fields, start=1):
        if not f.computed or f.name == "id":
            continue

        if f.formula_source and f.formula_mode == "incremental_copy":
            normalized = _normalize_formula_for_gs_template(
                f.formula_source,
                target_row_var=target_var,
            )
            js_formula = _js_template_literal_escape(normalized)
            lines.append(
                f'  sh.getRange({target_var}, {idx}).setFormula(`{js_formula}`);'
            )

    return "\n".join(lines)


def generate_gas_backend(project_config: Dict[str, Any], fields_schema: Dict[str, Any]) -> str:
    fields = field_map_from_schema(fields_schema)
    api_headers = [f.name for f in fields]
    sheet_headers = [f.original_header or f.name for f in fields]
    constraints = constraints_from_schema(fields_schema)

    backend_name = project_config["backendName"]
    sheet_name = project_config["sheetName"]
    api_key = project_config["adminPassword"]
    build_marker = project_config["buildMarker"]
    entity_name = project_config["entityName"]

    required = required_on_insert(fields)
    optional = optional_on_insert(fields)
    computed = computed_fields(fields)
    enums = enum_map(fields)

    enum_consts = _generate_backend_enum_constants(fields)
    insert_extract = _generate_backend_insert_extract(fields)
    insert_missing = _generate_backend_insert_missing(fields)
    insert_validations = _generate_backend_insert_validations(fields, constraints)
    row_write = _generate_backend_row_write(fields)
    insert_formula_write = _generate_backend_computed_formula_write(fields, mode="insert")
    update_formula_write = _generate_backend_computed_formula_write(fields, mode="update")

    insert_formula_block = f"\n{insert_formula_write}\n" if insert_formula_write else "\n"
    update_formula_block = f"\n{update_formula_write}\n" if update_formula_write else "\n"

    return f'''/***************
 * AUTO-GENERATED BY SHEETS BUILDER
 * Backend: {backend_name}
 *
 * Modes:
 * - meta
 * - schema
 * - view        (public read)
 * - insert      (write, requires apiKey)
 * - getById     (write-key protected)
 * - update      (write-key protected)
 * - delete      (write-key protected)
 ***************/

// ===== CONFIG =====
const BACKEND_NAME = {js_string(backend_name)};
const SHEET_NAME = {js_string(sheet_name)};
const SPREADSHEET_ID = "";
const API_KEY = {js_string(api_key)};
const BUILD_MARKER = {js_string(build_marker)};
const BUILD_TIME = new Date().toISOString();

const SHEET_HEADERS = {js_pretty(sheet_headers)};
const HEADERS = {js_pretty(api_headers)};
const REQUIRED_ON_INSERT = {js_pretty(required)};
const OPTIONAL_ON_INSERT = {js_pretty(optional)};
const COMPUTED = {js_pretty(computed)};
const ENUMS = {js_pretty(enums)};
const CONSTRAINTS = {js_pretty(constraints)};

{enum_consts}

/***************
 * ENTRY POINT
 ***************/
function doGet(e) {{
  const p = (e && e.parameter) ? e.parameter : {{}};
  const cb = String(p.cb || "").trim();

  if (!cb) return ContentService.createTextOutput("Missing cb (JSONP)");

  try {{
    const mode = String(p.mode || "meta").trim();
    const debug = String(p.debug || "") === "1";

    if (mode === "meta")   return jsonp_(cb, meta_());
    if (mode === "schema") return jsonp_(cb, schema_());
    if (mode === "view") {{
      const limit = clampInt_(p.limit, 1, 500, 50);
      const page = clampInt_(p.page, 1, 1000000, 1);
      return jsonp_(cb, view_(limit, page));
    }}

    const apiKey = String(p.apiKey || "");
    if (apiKey !== API_KEY) {{
      const out = {{ ok: false, error: "Invalid apiKey" }};
      if (debug) out.debug = {{ receivedApiKey: apiKey ? "(provided)" : "(missing)" }};
      return jsonp_(cb, out);
    }}

    if (mode === "insert") return jsonp_(cb, insert_(p, debug));

    if (mode === "getById") {{
      const id = clampInt_(p.id, 1, 999999999, 0);
      if (!id) return jsonp_(cb, {{ ok: false, error: "Missing/invalid id" }});
      return jsonp_(cb, getById_(id));
    }}

    if (mode === "update") {{
      const id = clampInt_(p.id, 1, 999999999, 0);
      if (!id) return jsonp_(cb, {{ ok: false, error: "Missing/invalid id" }});
      return jsonp_(cb, update_(id, p, debug));
    }}

    if (mode === "delete") {{
      const id = clampInt_(p.id, 1, 999999999, 0);
      if (!id) return jsonp_(cb, {{ ok: false, error: "Missing/invalid id" }});
      return jsonp_(cb, del_(id));
    }}

    return jsonp_(cb, {{ ok: false, error: "Unknown mode", mode }});

  }} catch (err) {{
    return jsonp_(cb, {{
      ok: false,
      error: String(err && err.message ? err.message : err)
    }});
  }}
}}

/***************
 * META + SCHEMA
 ***************/
function meta_() {{
  return {{
    ok: true,
    backend: BACKEND_NAME,
    sheet: SHEET_NAME,
    marker: BUILD_MARKER,
    build: BUILD_TIME,
    publicModes: ["meta", "schema", "view"],
    protectedModes: ["insert", "getById", "update", "delete"]
  }};
}}

function schema_() {{
  return {{
    ok: true,
    entity: {js_string(entity_name)},
    headers: HEADERS,
    requiredOnInsert: REQUIRED_ON_INSERT,
    optionalOnInsert: OPTIONAL_ON_INSERT,
    computed: COMPUTED,
    enums: ENUMS,
    constraints: CONSTRAINTS
  }};
}}

/***************
 * VIEW
 ***************/
function view_(limit, page = 1) {{
  const sh = getSheet_();
  ensureHeaders_(sh);

  const lastRow = sh.getLastRow();
  const lastCol = sh.getLastColumn();

  const totalRows = Math.max(0, lastRow - 1);
  const pageSize = Math.max(1, Math.min(500, Number(limit) || 50));
  const currentPage = Math.max(1, Math.floor(Number(page) || 1));
  const totalPages = Math.max(1, Math.ceil(totalRows / pageSize));

  const numCols = Math.min(lastCol, HEADERS.length);
  const skip = (currentPage - 1) * pageSize;
  const take = Math.max(0, Math.min(pageSize, totalRows - skip));

  const rows = take > 0 && numCols > 0
    ? sh.getRange(lastRow - skip - take + 1, 1, take, numCols).getValues()
    : [];

  return {{
    ok: true,
    headers: HEADERS.slice(0, Math.max(0, numCols)),
    rows: rows,
    page: currentPage,
    pageSize: pageSize,
    totalRows: totalRows,
    totalPages: totalPages
  }};
}}

/***************
 * INSERT
 ***************/
function insert_(p, debug) {{
  const sh = getSheet_();
  ensureHeaders_(sh);

{insert_extract}

{insert_missing}

{insert_validations}

  const id = computeNextId_(sh);
  const rowNumber = sh.getLastRow() + 1;

  sh.getRange(rowNumber, 1, 1, HEADERS.length).setValues([[{row_write}]]);
{insert_formula_block}  const out = {{ ok: true, id, insertedRow: rowNumber }};
  if (debug) out.debug = {{ keys: Object.keys(p).sort() }};
  return out;
}}

/***************
 * GET BY ID
 ***************/
function getById_(id) {{
  const sh = getSheet_();
  ensureHeaders_(sh);

  const row = findRowById_(sh, id);
  if (!row) return {{ ok: false, error: "ID not found", id }};

  const values = sh.getRange(row, 1, 1, HEADERS.length).getValues()[0];
  const rec = {{}};
  HEADERS.forEach((h, i) => rec[h] = values[i]);

  return {{ ok: true, id, record: rec, row }};
}}

/***************
 * UPDATE
 ***************/
function update_(id, p, debug) {{
  const sh = getSheet_();
  ensureHeaders_(sh);

  const row = findRowById_(sh, id);
  if (!row) return {{ ok: false, error: "ID not found", id }};

{insert_extract}

{insert_missing}

{insert_validations}

  sh.getRange(row, 1, 1, HEADERS.length).setValues([[{row_write}]]);
{update_formula_block}  const out = {{ ok: true, id, updatedRow: row }};
  if (debug) out.debug = {{ keys: Object.keys(p).sort() }};
  return out;
}}

/***************
 * DELETE
 ***************/
function del_(id) {{
  const sh = getSheet_();
  ensureHeaders_(sh);

  const row = findRowById_(sh, id);
  if (!row) return {{ ok: false, error: "ID not found", id }};

  sh.deleteRow(row);
  return {{ ok: true, id, deletedRow: row }};
}}

/***************
 * INTERNALS
 ***************/
function getSheet_() {{
  const ss = SPREADSHEET_ID
    ? SpreadsheetApp.openById(SPREADSHEET_ID)
    : SpreadsheetApp.getActiveSpreadsheet();

  const sh = ss.getSheetByName(SHEET_NAME);
  if (!sh) throw new Error("Sheet not found: " + SHEET_NAME);
  return sh;
}}

function ensureHeaders_(sh) {{
  const lastCol = Math.max(sh.getLastColumn(), SHEET_HEADERS.length);
  const row1 = sh.getRange(1, 1, 1, lastCol).getValues()[0].slice(0, SHEET_HEADERS.length);
  const row1Norm = row1.map(x => String(x || "").trim());

  const ok = SHEET_HEADERS.every((h, i) => row1Norm[i] === h);

  if (!ok) {{
    const allEmpty = row1Norm.every(x => !x);
    if (allEmpty && sh.getLastRow() === 0) {{
      sh.getRange(1, 1, 1, SHEET_HEADERS.length).setValues([SHEET_HEADERS]);
      return;
    }}
    throw new Error("Header mismatch in sheet. Expected: " + SHEET_HEADERS.join(", "));
  }}
}}

function findRowById_(sh, id) {{
  const lastRow = sh.getLastRow();
  if (lastRow < 2) return 0;

  const tf = sh.getRange(2, 1, lastRow - 1, 1)
    .createTextFinder(String(id))
    .matchEntireCell(true);

  const cell = tf.findNext();
  return cell ? cell.getRow() : 0;
}}

function computeNextId_(sh) {{
  const lastRow = sh.getLastRow();
  if (lastRow < 2) return 1;

  const ids = sh.getRange(2, 1, lastRow - 1, 1).getValues().flat()
    .map(Number)
    .filter(x => !isNaN(x));

  const maxId = ids.length ? Math.max.apply(null, ids) : 0;
  return maxId + 1;
}}

function clampInt_(v, min, max, defVal) {{
  const n = parseInt(String(v || ""), 10);
  if (isNaN(n)) return defVal;
  return Math.max(min, Math.min(max, n));
}}

function norm_(v) {{
  return String(v ?? "").trim();
}}

function jsonp_(cb, obj) {{
  const out = cb + "(" + JSON.stringify(obj) + ");";
  return ContentService
    .createTextOutput(out)
    .setMimeType(ContentService.MimeType.JAVASCRIPT);
}}
'''


# ============================================================
# INDEX.HTML GENERATOR
# ============================================================

def _geo_help_translation(language: str) -> str:
    """Legge il testo Geo dal dizionario i18n al momento della generazione.

    L'HTML prodotto include i messaggi e non richiede i file JSON a runtime.
    """
    translation_path = (
        Path(__file__).resolve().parent.parent / "docs" / "i18n" / f"{language}.json"
    )
    with translation_path.open("r", encoding="utf-8") as handle:
        messages = json.load(handle)
    return messages["crud.geo_format_help"]


def _uses_multiline(field: FieldDef) -> bool:
    return (field.type in ("string", "text") and field.input_mode == "multiline"
            and field.display_type == "text" and not field.locked and not field.computed)


def _html_input_for_field(field: FieldDef, constraints: Dict[str, Any]) -> str:
    dom_id = slugify_for_dom(field.name)
    required_label = "required" if field.required else "optional"
    label = escape_html(field.label or field.name)

    help_html = ""
    if field.help_text.strip():
        help_html = (f'<details class="dj-field-help"><summary>'
                     f'<span aria-hidden="true">ⓘ</span> '
                     f'<span data-f57-i18n="app.field_help">Instructions</span></summary>'
                     f'<div>{escape_html(field.help_text)}</div></details>')

    if field.type == "enum":
        options = ['<option value="" selected>—</option>']
        options.extend(f'<option>{escape_html(v)}</option>' for v in field.enum_values)
        return f'''
    <label for="{dom_id}">{label} <span class="muted">({required_label})</span></label>
    {help_html}
    <select id="{dom_id}">
      {"".join(options)}
    </select>'''.rstrip()

    if field.type == "int":
        c = constraints.get(field.name, {})
        min_v = f' min="{c["min"]}"' if "min" in c else ""
        max_v = f' max="{c["max"]}"' if "max" in c else ""
        return f'''
    <label for="{dom_id}">{label} <span class="muted">({required_label})</span></label>
    {help_html}
    <input id="{dom_id}" type="number"{min_v}{max_v} placeholder="{label}" />'''.rstrip()

    preview = ""
    if field.type in ("string", "text"):
        preview = (
            f'<div class="dj-image-preview" data-preview-for="{dom_id}" hidden>'
            f'<a target="_blank" rel="noopener noreferrer">'
            f'<img alt="Anteprima: {label}" loading="lazy"></a>'
            f'</div>'
        )

    geo_help = ""
    geo_preview_action = ""
    if field.display_type == "geo":
        # F49.3A.4: i dizionari i18n sono la fonte unica delle istruzioni Geo.
        # Il testo viene incorporato nell'HTML generato, che resta autonomo.
        geo_it = escape_html(_geo_help_translation("it"))
        geo_en = escape_html(_geo_help_translation("en"))
        geo_help = f"""<details class="dj-geo-help">
      <summary aria-label="Geo input help" title="Geo input help">ⓘ</summary>
      <span data-geo-help-lang="it" hidden>{geo_it}</span>
      <span data-geo-help-lang="en" hidden>{geo_en}</span>
    </details>"""
        geo_preview_action = (
            f'<button type="button" class="secondary dj-geo-preview-trigger" '
            f'data-dj-geo-preview-for="{dom_id}"></button>'
        )

    placeholder = label
    if field.type == "date":
        placeholder = constraints.get(field.name, {}).get("format", "dd/mm/yyyy")

    control = f'<input id="{dom_id}" placeholder="{escape_html(placeholder)}" />'
    if _uses_multiline(field):
        control = (f'<textarea id="{dom_id}" rows="{field.input_rows}" '
                   f'placeholder="{escape_html(placeholder)}"></textarea>')
    return f'''
    <label for="{dom_id}">{label} <span class="muted">({required_label})</span></label>
    {help_html}
    {geo_help}
    {control}
    {geo_preview_action}
    {preview}'''.rstrip()


def _generate_form_html(fields: List[FieldDef], constraints: Dict[str, Any]) -> str:
    parts = []
    for f in form_fields(fields):
        parts.append(_html_input_for_field(f, constraints))
    return "\n\n".join(parts)


def _generate_payload_js(fields: List[FieldDef]) -> str:
    lines = []
    for f in form_fields(fields):
        dom_id = slugify_for_dom(f.name)
        if f.type == "enum":
            lines.append(f'        {js_string(f.name)}: document.getElementById({js_string(dom_id)}).value')
        else:
            lines.append(f'        {js_string(f.name)}: document.getElementById({js_string(dom_id)}).value.trim()')
    return "{\n" + ",\n".join(lines) + "\n      }"


def _generate_getbyid_fill_js(fields: List[FieldDef]) -> str:
    lines = []
    for f in form_fields(fields):
        dom_id = slugify_for_dom(f.name)
        lines.append(
            f'        document.getElementById({js_string(dom_id)}).value = r.record[{js_string(f.name)}] || "";'
        )
    return "\n".join(lines)



def _generate_record_fill_js(fields: List[FieldDef]) -> str:
    lines = []
    for f in form_fields(fields):
        dom_id = slugify_for_dom(f.name)
        field_key = js_string(f.name)
        element_id = js_string(dom_id)
        lines.append(
            f'    if (Object.prototype.hasOwnProperty.call(record, {field_key})) '
            f'document.getElementById({element_id}).value = '
            f'String(record[{field_key}] ?? "");'
        )
    return "\n".join(lines)



def _geo_embedded_assets() -> str:
    """Embed independent source modules; hosted HTML has no relative asset dependency."""
    geo_dir = Path(__file__).resolve().parent.parent / "docs" / "geo"
    snippets = []
    for module_name in ("position.js", "photon.js", "geocoder.js", "map_ui.js"):
        source = (geo_dir / module_name).read_text(encoding="utf-8")
        snippets.append("<script>\n" + source.replace("</script", "<\\/script") + "\n</script>")
    return "".join(snippets)


def _generate_crud_geo_js() -> str:
    """Browser-only preview; never changes the stored geographic value."""
    return r"""
  // F49.3B.2: one reusable preview for any schema-marked Geo form field.
  const djGeoLabels = __DJ_GEO_LABELS_JSON__;
  const djGeoPanel = document.getElementById("djCrudGeoPanel");
  const djGeoMapHost = document.getElementById("djCrudGeoMap");
  const djGeoStatus = document.getElementById("djCrudGeoStatus");
  const djGeoOSM = document.getElementById("djCrudGeoOSM");
  let djGeoSelectedInput = null;
  const djGeoUI = window.DjungoGeoMapUI.create({
    mapHost: djGeoMapHost, status: djGeoStatus,
    choices: document.getElementById("djCrudGeoChoices"), osm: djGeoOSM,
    language: () => djungoHomeLanguage_()
  });
  function djGeoT_(key) {
    const lang = djungoHomeLanguage_();
    return djGeoLabels[lang]["crud.geo_preview_" + key];
  }
  function djGeoUpdateActions_() {
    document.querySelectorAll("[data-dj-geo-preview-for]").forEach(button => {
      button.textContent = djGeoT_("open");
    });
    document.getElementById("djCrudGeoClose").textContent = djGeoT_("close");
    djGeoOSM.textContent = djGeoT_("osm");
    djGeoOSM.title = djGeoT_("osm");
    djGeoMapHost.setAttribute("aria-label", djGeoT_("map_label"));
    // Language changes must not trigger another network search.
  }
  function djGeoRefreshPreview_() {
    if (djGeoPanel.hidden || !djGeoSelectedInput) return;
    const fieldLabel = djGeoSelectedInput.labels?.[0]?.textContent?.trim() || "";
    document.getElementById("djCrudGeoTitle").textContent = fieldLabel;
    djGeoUI.open(djGeoSelectedInput.value);
  }
  document.querySelectorAll("[data-dj-geo-preview-for]").forEach(button => {
    const input = document.getElementById(button.dataset.djGeoPreviewFor);
    if (!input) return;
    button.addEventListener("click", () => {
      djGeoSelectedInput = input;
      djGeoPanel.hidden = false;
      djGeoRefreshPreview_();
    });
    // Editing a value cancels the previous search. A new search requires the button.
    input.addEventListener("input", () => {
      if (djGeoSelectedInput === input) {
        djGeoUI.cancel();
        djGeoPanel.hidden = true;
        djGeoSelectedInput = null;
      }
    });
  });
  document.getElementById("djCrudGeoClose").addEventListener("click", () => {
    djGeoUI.cancel();
    djGeoPanel.hidden = true;
    djGeoSelectedInput = null;
  });
  window.addEventListener("djungo-language-changed", djGeoUpdateActions_);
  window.addEventListener("storage", event => {
    if (event.key === "DJUNGO_LANGUAGE") djGeoUpdateActions_();
  });
  djGeoUpdateActions_();
"""



# DJUNGO-F57-GENERATED-APP-I18N
def _djungo_generated_app_i18n():
    """Inline the existing IT/EN dictionaries: generated HTML stays portable."""
    root = Path(__file__).resolve().parent.parent / "docs" / "i18n"
    catalogs = {}
    for language in ("it", "en"):
        with (root / (language + ".json")).open(encoding="utf-8") as source:
            catalogs[language] = json.load(source)
    payload = json.dumps(catalogs, ensure_ascii=False).replace("</", "<\\/")
    return """<script>
(function () {
  const catalogs = __CATALOGS__;
  function language() {
    let saved = "";
    try { saved = localStorage.getItem("DJUNGO_LANGUAGE") || ""; } catch (_) {}
    const candidate = saved || navigator.language || "en";
    return String(candidate).toLowerCase().startsWith("it") ? "it" : "en";
  }
  window.djT_ = key => catalogs[language()]?.[key] ?? catalogs.en?.[key] ?? key;
  function apply() {
    document.documentElement.lang = language();
    document.querySelectorAll("[data-f57-i18n]").forEach(el => {
      el.textContent = window.djT_(el.dataset.f57I18n);
    });
    document.querySelectorAll("[data-f57-placeholder]").forEach(el => {
      el.placeholder = window.djT_(el.dataset.f57Placeholder);
    });
    document.querySelectorAll("[data-f57-prefix]").forEach(el => {
      const prefix = window.djT_(el.dataset.f57Prefix);
      const value = el.dataset.f57Suffix || "";
      el.textContent = prefix + (value ? " " + value : "");
    });
  }
  window.djF57Apply_ = apply;
  window.addEventListener("djungo-language-changed", apply);
  window.addEventListener("storage", event => {
    if (event.key === "DJUNGO_LANGUAGE") apply();
  });
  document.addEventListener("DOMContentLoaded", apply);
})();
</script>""".replace("__CATALOGS__", payload)


# F62: presentation only; no permission or data changes.
def _f62_navigation_style() -> str:
    return """<style>
html[data-f62-mode="user"] [data-f62-builder], [data-f62-nav][hidden],
[data-f62-builder][hidden] { display:none !important; }
[data-f62-nav] { display:flex; flex-wrap:wrap; gap:8px; align-items:center; }
[data-f62-nav] a { display:inline-block; padding:8px 12px; border:1px solid #c1d2d3;
  border-radius:8px; color:var(--dj-ink, #22444c); background:var(--dj-surface, #f8fafc);
  font-weight:700; text-decoration:none; }
[data-f62-nav] a:focus-visible { outline:2px solid currentColor; outline-offset:2px; }
</style>
<script>
if (new URLSearchParams(location.search).get("mode") === "user") {
  document.documentElement.dataset.f62Mode = "user";
}
</script>"""


def _f62_navigation_js() -> str:
    return """// F62: explicit URL mode travels with the application, not with other tabs.
function djF62Navigation_(page, appSlug, confirmLeave) {
  const embedded = page === "viewer" && (
    new URLSearchParams(location.search).get("embedded") === "1" || window.parent !== window
  );
  const nav = document.getElementById("f62Navigation");
  if (embedded) nav.hidden = true;
  function mode() {
    return new URLSearchParams(location.search).get("mode") === "user" ? "user" : "builder";
  }
  function target() {
    const url = new URL(page === "crud" ? "viewer.html" : "index.html", location.href);
    const current = new URLSearchParams(location.search);
    for (const key of ["app", "remote", "limit"]) {
      if (current.has(key)) url.searchParams.set(key, current.get(key));
    }
    if (!url.searchParams.has("app") && appSlug && !location.pathname.startsWith("/preview/")) {
      url.searchParams.set("app", appSlug);
    }
    if (mode() === "user") url.searchParams.set("mode", "user");
    return url.href;
  }
  const link = document.getElementById("f62SwitchPage");
  function render() {
    document.documentElement.dataset.f62Mode = mode();
    link.href = target();
  }
  link.addEventListener("click", event => {
    if (confirmLeave && !confirmLeave()) event.preventDefault();
  });
  // The standalone Viewer has direct Builder links only for persistent apps.
  const customize = document.getElementById("f62ViewerCustomize");
  const home = document.getElementById("f62ViewerHome");
  if (customize) {
    customize.hidden = !location.pathname.startsWith("/application/");
    customize.href = "/review.html?persistentApp=" + encodeURIComponent(appSlug);
  }
  if (home) home.hidden = location.pathname.startsWith("/preview/");
  function toggle() {
    const url = new URL(location.href);
    if (mode() === "user") url.searchParams.delete("mode");
    else url.searchParams.set("mode", "user");
    history.replaceState(history.state, "", url.href);
    render();
  }
  if (!embedded) window.djF62ToggleMode_ = toggle;
  document.addEventListener("keydown", event => {
    if (event.repeat || event.isComposing || event.metaKey || !event.shiftKey ||
        event.code !== "KeyD" || event.ctrlKey === event.altKey) return;
    event.preventDefault();
    if (embedded) {
      try { window.parent.djF62ToggleMode_?.(); } catch (_) {}
    } else toggle();
  });
  window.addEventListener("popstate", render);
  render();
}"""


def generate_index_html(project_config: Dict[str, Any], fields_schema: Dict[str, Any]) -> str:
    fields = field_map_from_schema(fields_schema)
    constraints = constraints_from_schema(fields_schema)

    project_name = project_config["projectName"]
    entity_name = project_config["entityName"]
    sheet_name = project_config["sheetName"]
    project_slug = project_config.get("projectSlug", "horror-movie")

    form_html = _generate_form_html(fields, constraints)
    payload_js = _generate_payload_js(fields)
    fill_js = _generate_getbyid_fill_js(fields)
    record_fill_js = _generate_record_fill_js(fields)

    # F49.3B.2: activate geographic resources only for editable Geo fields.
    has_geo_form_fields = any(f.display_type == "geo" for f in form_fields(fields))
    geo_head_assets = ""
    geo_body_assets = ""
    geo_preview_panel = ""
    geo_crud_js = ""
    geo_refresh_js = ""
    if has_geo_form_fields:
        geo_head_assets = (
            '<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" '
            'integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=" crossorigin="">'
        )
        geo_body_assets = (
            '<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" '
            'integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin=""></script>'
            + _geo_embedded_assets()
        )
        geo_preview_panel = """<section id="djCrudGeoPanel" class="dj-crud-geo-panel" hidden>
      <div class="dj-crud-geo-header">
        <strong id="djCrudGeoTitle"></strong>
        <button id="djCrudGeoClose" type="button" class="secondary"></button>
      </div>
      <p id="djCrudGeoStatus" role="status" aria-live="polite"></p>
      <div id="djCrudGeoChoices" class="dj-geo-choices" role="group"></div>
      <div id="djCrudGeoMap" role="region" aria-label="Map preview" hidden></div>
      <a id="djCrudGeoOSM" target="_blank" rel="noopener noreferrer" hidden></a>
    </section>"""
        translation_keys = (
            "crud.geo_preview_open", "crud.geo_preview_close",
            "crud.geo_preview_coords", "crud.geo_preview_address",
            "crud.geo_preview_empty", "crud.geo_preview_invalid",
            "crud.geo_preview_unavailable", "crud.geo_preview_osm",
            "crud.geo_preview_help_label", "crud.geo_preview_map_label",
        )
        labels = {}
        for language in ("it", "en"):
            path = Path(__file__).resolve().parent.parent / "docs" / "i18n" / f"{language}.json"
            with path.open("r", encoding="utf-8") as handle:
                translations = json.load(handle)
            labels[language] = {key: translations[key] for key in translation_keys}
        geo_crud_js = _generate_crud_geo_js().replace(
            "__DJ_GEO_LABELS_JSON__", js_pretty(labels)
        )
        geo_refresh_js = "djGeoRefreshPreview_();"

    locale_assets = _djungo_generated_app_i18n()
    return f'''<!doctype html>
<html lang="it">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{escape_html(project_name)}</title>
  {geo_head_assets}
  <style>
    body {{ font-family: Arial, sans-serif; max-width: 1100px; margin: 28px auto; padding: 0 16px; }}
    h1 {{ margin: 0 0 6px; }}
    .muted {{ color:#666; }}
    /* UAT-F48E.A — barra Home delle applicazioni generate */
    .djungo-topnav {{ display:flex; justify-content:space-between; align-items:center; gap:12px; margin-bottom:18px; }}
    .djungo-topnav a {{ display:inline-block; padding:9px 12px; border:1px solid #d1d5db; border-radius:8px; color:#111; background:#f8fafc; text-decoration:none; font-weight:700; }}
    .djungo-topnav a:hover {{ background:#e5e7eb; }}
    .card {{ border:1px solid #e5e5e5; border-radius:10px; padding:14px; background:#fafafa; margin:12px 0; }}
    label {{ display:block; margin:10px 0 6px; font-weight:700; }}
    input, select, textarea {{ width:100%; padding:9px; border:1px solid #ccc; border-radius:8px; box-sizing:border-box; background:#fff; }}
    button {{ padding:9px 12px; border:0; border-radius:8px; background:#111; color:#fff; cursor:pointer; font-weight:800; }}
    button.secondary {{ background:#666; }}
    button:disabled {{ opacity:.6; cursor:not-allowed; }}
    #crudPanel textarea {{ resize:vertical; font:inherit; }}
    .dj-field-help {{ margin:0 0 7px; color:var(--dj-ink, #20353d); }}
    .dj-field-help summary {{ cursor:pointer; color:#1455a0; font-size:.9em; }}
    .dj-field-help div {{ white-space:pre-wrap; overflow-wrap:anywhere; padding:9px;
      margin-top:5px; background:#f8fafc; border:1px solid #d1d5db; border-radius:7px; }}
    .dj-geo-help {{ display:inline-block; margin:0 0 7px 4px; vertical-align:middle; }}
    .dj-geo-help summary {{ display:inline-block; cursor:pointer; color:#1455a0;
      font-weight:700; border:1px solid #9ab6cf; border-radius:50%;
      padding:1px 6px; user-select:none; }}
    .dj-geo-help[open] {{ display:block; margin:4px 0 10px; }}
    .dj-geo-help[open] summary {{ display:inline-block; }}
    .dj-geo-help span {{ display:block; max-width:650px; margin-top:7px; padding:9px;
      border:1px solid #d1d5db; background:#f8fafc; border-radius:7px;
      font-size:0.91em; font-weight:400; }}
    .dj-geo-help [hidden] {{ display:none; }}
    .dj-geo-preview-trigger {{ width:auto; margin:9px 0 0; }}
    .dj-crud-geo-panel {{ border:1px solid #cbd5e1; border-radius:9px;
      background:#fff; padding:12px; margin:12px 0; }}
    .dj-crud-geo-panel[hidden], #djCrudGeoMap[hidden], #djCrudGeoOSM[hidden] {{ display:none; }}
    .dj-crud-geo-header {{ display:flex; justify-content:space-between;
      align-items:center; gap:12px; }}
    #djCrudGeoMap {{ width:100%; height:310px; border-radius:7px; background:#eef2f5; }}
    .dj-geo-choices {{ display:flex; flex-direction:column; gap:6px; margin:9px 0; }}
    .dj-geo-choice {{ display:block; width:100%; text-align:left; padding:8px; cursor:pointer; }}
    #djCrudGeoOSM {{ display:inline-block; margin-top:10px; }}
    @media(max-width:600px) {{ #djCrudGeoMap {{ height:240px; }} }}
    .dj-image-preview {{
      width: 100%;
      max-width: 600px;
      height: 300px;
      box-sizing: border-box;
      margin: 12px 0;
      padding: 12px;
      border: 1px solid #d1d5db;
      border-radius: 10px;
      background: #f1f5f9;
    }}
    .dj-image-preview[hidden] {{ display: none; }}
    .dj-image-preview a {{
      display: flex;
      width: 100%;
      height: 100%;
      align-items: center;
      justify-content: center;
    }}
    .dj-image-preview img {{
      max-width: 100%;
      max-height: 100%;
      object-fit: contain;
    }}
    .row {{ display:grid; grid-template-columns: 1fr 1fr; gap:12px; }}
    .actions {{ display:flex; gap:10px; align-items:center; flex-wrap:wrap; margin-top:12px; }}
    .ok {{ color:#0a6; font-weight:800; }}
    .err {{ color:#b00; font-weight:800; }}
    iframe {{ width:100%; height:720px; border:1px solid #ddd; border-radius:10px; background:#fff; }}
    small {{ display:block; margin-top:8px; color:#666; }}
    pre {{ background:#0b0b0b; color:#d6ffd6; border-radius:10px; padding:12px; overflow:auto; }}
  /* DJUNGO-F51-THEME-V1 */
:root {{
  color-scheme: light;
  --dj-ink: #20353d;
  --dj-muted: #52666c;
  --dj-petrol: #28545d;
  --dj-petrol-hover: #1b424c;
  --dj-rose: #755464;
  --dj-paper: #f1f3f0;
  --dj-surface: #ffffff;
  --dj-border: #becdd0;
  --dj-focus: #72969c;
}}
body {{
  background: var(--dj-paper);
  color: var(--dj-ink);
  font-family: system-ui, -apple-system, "Segoe UI", Arial, sans-serif;
  line-height: 1.5;
}}
h1, h2, h3 {{ color: #23454e; letter-spacing: -.015em; }}
h1 {{ border-left: 4px solid var(--dj-rose); padding-left: 13px; }}
.muted, small {{ color: var(--dj-muted); }}
.card, .dj-recent-item, .dj-geo-panel {{
  border-color: var(--dj-border);
}}
.card {{
  background: var(--dj-surface);
  border-radius: 14px;
  box-shadow: 0 3px 16px rgba(37, 61, 68, .035);
}}
input:not([type="checkbox"]):not([type="radio"]), textarea, select {{
  border-color: #aebfc2;
  background-color: #fff;
  color: var(--dj-ink);
}}
input:focus-visible, textarea:focus-visible, select:focus-visible,
button:focus-visible, a:focus-visible {{
  outline: 3px solid var(--dj-focus);
  outline-offset: 2px;
}}
button:not(:disabled), a.button, .djungo-topnav a {{
  transition: background-color .16s ease, box-shadow .16s ease, border-color .16s ease;
}}
button, a.button {{
  background: var(--dj-petrol);
  color: #fff;
}}
button:not(:disabled):hover, a.button:hover {{
  background: var(--dj-petrol-hover);
}}
button.secondary, a.button.secondary {{ background: #58767d; color: #fff; }}
button.secondary:not(:disabled):hover, a.button.secondary:hover {{ background: #3c6068; }}
a:not(.button):not(.djungo-topnav a) {{ color: #285866; }}
a:not(.button):not(.djungo-topnav a):hover {{ color: #704259; }}
.djungo-topnav a {{ background: #e5ecea; border-color: var(--dj-border); color: var(--dj-ink); }}
.djungo-topnav a:hover {{ background: #d4e2df; }}
.dj-recent-item {{ border-color: #cbd7d6; }}
th {{ background: #dce8e5; color: #24434b; }}
.readonly-cell {{ background: #eaf0ed; }}
.toolbar {{ background: var(--dj-paper); }}
.tabulator {{ border-color: var(--dj-border); }}
.tabulator .tabulator-header, .tabulator .tabulator-header .tabulator-col {{
  background: #dae8e5;
  color: #22444c;
  border-color: #c1d2d3;
}}
.tabulator .tabulator-row.tabulator-row-even {{ background: #f3f7f5; }}
.tabulator .tabulator-row.tabulator-row-odd {{ background: #fff; }}
.dj-geo-panel {{ background: #fff; }}
/* DJUNGO-F51B-CONTRAST */
/* Preserve explicit notice colors and Leaflet controls, markers and tile rendering. */
@media (prefers-reduced-motion: reduce) {{
  button, a.button, .djungo-topnav a {{ transition: none; }}
}}

  </style>
  {_f62_navigation_style()}
</head>
<body>

  <!-- UAT-F48E.A: Home Djungo, anche in modalità Preview -->
  <nav class="djungo-topnav" aria-label="Navigazione Djungo">
    <a data-f62-builder id="djungoHomeLink" data-f57-i18n="app.home" href="/generate.html">&#8962; Home Djungo</a>
    <span id="djungoTopnavRight"></span>
    <span id="f62Navigation" data-f62-nav>
      <a id="f62SwitchPage" href="viewer.html" data-f57-i18n="app.f62_open_viewer">View data</a>
    </span>
  </nav>

  <h1>{escape_html(project_name)} database</h1>

<p id="appDescription" class="muted" data-f57-i18n="app.description">Manage records, update data and browse the current spreadsheet table.</p>

<div id="previewModeNotice" class="card" hidden
     style="background:#fff8e1; border-color:#e5c76b;">
  <strong data-f57-i18n="preview_readonly">Preview mode — Read-only</strong>
  <p>
    <span data-f57-i18n="app.preview_details">This is a preview of your application using imported spreadsheet data. No changes are made to your original spreadsheet.</span>
  </p>
  <small>
    <span data-f57-i18n="app.preview_backend">Editing and data persistence require an operational backend.</span>
  </small>
  <div data-f62-builder id="previewActions" class="actions">
    <button id="previewBackBtn" class="secondary" type="button">
      <span data-f57-i18n="import_another">Import another spreadsheet</span>
    </button>
    <button id="previewCustomizeBtn" class="secondary" type="button">
      <span data-f57-i18n="customize">Customize application</span>
    </button>
    <button id="previewPublishBtn" type="button">
      <span data-f57-i18n="activate">Activate application</span>
    </button>
    <span id="previewActionStatus" class="muted"></span>
  </div>
</div>

    <div data-f62-builder id="debugPanel" class="card" style="display:none;">
    <h3 data-f57-i18n="app.developer_tools" style="margin:0 0 10px;">Developer tools</h3>

    <p class="muted">
      Technical checks for backend connection and schema validation.
    </p>

    <div class="actions">
      <button id="pingBtn" type="button">meta</button>
      <button id="schemaBtn" type="button" class="secondary">schema</button>
      <span id="cfgStatus" class="muted"></span>
    </div>

    <small>Slug app: <code>{escape_html(project_slug)}</code></small>
  </div>

  <div id="crudPanel" class="card">
    <h3 style="margin:0 0 10px;"><span data-f57-i18n="app.insert_heading">Insert</span> ({escape_html(entity_name)})</h3>

{form_html}

    {geo_preview_panel}

    <div style="margin:12px 0;">
      <label for="crud_id" data-f57-i18n="app.record_id">Record ID</label>
      <input id="crud_id" type="text" readonly
             placeholder="Assigned automatically" data-f57-placeholder="app.record_id_placeholder"
             style="max-width:180px; background:#f1f5f9; cursor:default;" />
      <small class="muted" data-f57-i18n="app.record_id_help">Identificativo del record, non modificabile.</small>
    </div>

    <div class="actions">
      <button id="insertBtn" data-f57-i18n="insert" type="button">Insert</button>
      <button id="saveChangesBtn" data-f57-i18n="save_changes" type="button" hidden>Save changes</button>
      <button id="deleteBtn" data-f57-i18n="delete" type="button" class="secondary" hidden>Delete</button>
      <button id="cancelEditBtn" data-f57-i18n="cancel_edit" type="button" class="secondary" hidden>Annulla modifica</button>
      <span id="insertStatus" class="muted"></span>
      <span id="crudStatus" class="muted"></span>
    </div>
  </div>

  <div class="card">
 <h3 style="margin:0 0 10px;" data-f57-i18n="data_viewer">Data view</h3>
<p id="viewerDescription" class="muted">
  <span data-f57-i18n="app.viewer_description">Click a record in the table to load it into the form above. You can then edit, save or delete the selected record.</span>
</p>



<iframe id="viewer" loading="lazy"></iframe>
    <div class="actions">
      <span id="viewerCrudHint" class="muted" data-f57-i18n="app.viewer_refresh">The viewer refreshes automatically after insert, update or delete.</span>
    </div>
  </div>
  
<div data-f62-builder id="configurationPanel" class="card">
  <h3 style="margin:0 0 10px;" data-f57-i18n="configuration">Configuration</h3>

  <p class="muted">
    <span data-f57-i18n="app.config_description">Need to change labels, visible columns or colors?</span>
  </p>

  <div class="actions">
    <button id="customizeConfigBtn" type="button" class="secondary">
      <span data-f57-i18n="customize">Customize application</span>
    </button>
  </div>
</div>

<div data-f62-builder id="responsePanel" class="card" style="display:none;">
  <div class="muted">Developer response</div>
  <pre id="out"></pre>
</div>

{geo_body_assets}
{locale_assets}
<script>
  
  // UAT-F48E.A: Home Djungo e controllo modifiche CRUD.
  // Lo snapshot esclude gli elementi di sola lettura, in particolare l'ID record.
  function djungoFormSnapshot_() {{
    const elements = document.querySelectorAll(
      "#crudPanel input, #crudPanel select, #crudPanel textarea"
    );
    return JSON.stringify(Array.from(elements)
      .filter(el => !el.disabled && !el.readOnly &&
        !["hidden", "button", "submit", "reset"].includes(el.type))
      .map((el, index) => [
        index, el.type,
        el.type === "checkbox" || el.type === "radio" ? el.checked : el.value
      ]));
  }}

  let djungoHomeBaseline_ = djungoFormSnapshot_();
  function djungoMarkFormClean_() {{
    djungoHomeBaseline_ = djungoFormSnapshot_();
  }}
  function djungoFormIsDirty_() {{
    return djungoFormSnapshot_() !== djungoHomeBaseline_;
  }}
  function djungoHomeLanguage_() {{
    const saved = window.DjungoI18n?.getLanguage?.() ||
      localStorage.getItem("DJUNGO_LANGUAGE") || navigator.language || "en";
    return String(saved).toLowerCase().startsWith("it") ? "it" : "en";
  }}
  // F49.3A.2: localize help for every schema-driven geographic CRUD field.
  function djungoUpdateGeoHelp_() {{
    const lang = djungoHomeLanguage_();
    document.querySelectorAll("[data-geo-help-lang]").forEach(el => {{
      el.hidden = el.dataset.geoHelpLang !== lang;
    }});
    document.querySelectorAll(".dj-geo-help summary").forEach(el => {{
      const message = djGeoLabels[lang]["crud.geo_preview_help_label"];
      el.title = message;
      el.setAttribute("aria-label", message);
    }});
  }}
  {geo_crud_js}
  djungoUpdateGeoHelp_();
  window.addEventListener("djungo-language-changed", djungoUpdateGeoHelp_);
  window.addEventListener("storage", event => {{
    if (event.key === "DJUNGO_LANGUAGE") djungoUpdateGeoHelp_();
  }});
  function djungoConfirmLeave_() {{
    const italian = djungoHomeLanguage_() === "it";
    if (typeof IS_BUSY !== "undefined" && IS_BUSY) {{
      alert(italian ? "Operazione in corso: attendi prima di uscire." :
        "An operation is in progress. Please wait before leaving.");
      return false;
    }}
    if (!djungoFormIsDirty_()) return true;
    return confirm(italian ?
      "Ci sono modifiche non salvate. Vuoi uscire senza salvarle?" :
      "You have unsaved changes. Leave without saving them?");
  }}
  document.getElementById("djungoHomeLink").addEventListener("click", event => {{
    if (!djungoConfirmLeave_()) event.preventDefault();
  }});

  const qs = new URLSearchParams(window.location.search);
  const previewParts = window.location.pathname.split("/");
  const PREVIEW_SESSION_ID =
    previewParts.length === 4 &&
    previewParts[1] === "preview" &&
    previewParts[3] === "index.html"
      ? previewParts[2] : "";

  const DEBUG_MODE =
    !PREVIEW_SESSION_ID && qs.get("debug") === "1";
  const PERSISTENT_APP =
    location.pathname.startsWith("/application/");

  const APP_SLUG = PERSISTENT_APP
    ? {js_string(project_slug)}
    : (qs.get("app") || {js_string(project_slug)});

  function setMsg(el, msg, cls) {{
    el.className = cls || "muted";
    el.textContent = msg;
  }}


    async function apiCall_(mode, params = {{}}) {{
    if (PREVIEW_SESSION_ID) {{
      throw new Error("Preview is read-only");
    }}
    let url = `/api/apps/${{APP_SLUG}}/${{mode}}`;

    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {{
      qs.set(k, String(v ?? ""));
    }});

    const query = qs.toString();
    if (query) url += "?" + query;

    const resp = await fetch(url);
    const data = await resp.json();

    if (!resp.ok) {{
      throw new Error(data.error || `HTTP ${{resp.status}}`);
    }}

    return data;
  }}

    function apiUrl_(mode) {{
    if (PREVIEW_SESSION_ID) {{
      throw new Error("Preview is read-only");
    }}
    return `/api/apps/${{APP_SLUG}}/${{mode}}`;
  }}

  async function apiCall_(mode, params = {{}}, method = "GET") {{
    if (PREVIEW_SESSION_ID) {{
      throw new Error("Preview is read-only");
    }}
    let url = apiUrl_(mode);

    const options = {{
      method,
      headers: {{}}
    }};

    if (method === "GET") {{
      const qs = new URLSearchParams();
      Object.entries(params).forEach(([k, v]) => {{
        qs.set(k, String(v ?? ""));
      }});

      const query = qs.toString();
      if (query) url += "?" + query;
    }} else {{
      options.headers["Content-Type"] = "application/json";
      options.body = JSON.stringify(params);
    }}

    const resp = await fetch(url, options);
    const data = await resp.json();

    out.textContent = JSON.stringify(data, null, 2);

    if (!resp.ok) {{
      throw new Error(data.error || `HTTP ${{resp.status}}`);
    }}

    return data;
  }}

  function viewerUrl_(cacheBust) {{
  const basePath = window.location.pathname.replace(/[^\\/]*$/, "");
  const u = new URL(basePath + "viewer.html", window.location.origin);
  if (new URLSearchParams(location.search).get("mode") === "user") u.searchParams.set("mode", "user");
  if (PREVIEW_SESSION_ID) {{
    u.searchParams.set("limit", "50");
    u.searchParams.set("embedded", "1");

    if (cacheBust) {{
      u.searchParams.set("_", Date.now().toString());
    }}

    return u.toString();
  }}

  u.searchParams.set("app", APP_SLUG);
  u.searchParams.set("limit", "50");
  u.searchParams.set("embedded", "1");
  // Override opzionale: senza parametro, rilevamento automatico.
  const remoteOverride =
    new URLSearchParams(window.location.search).get("remote");
  if (remoteOverride === "1" || remoteOverride === "0") {{
    u.searchParams.set("remote", remoteOverride);
  }}
  if (cacheBust) u.searchParams.set("_", Date.now().toString());
  return u.toString();
}}

  const out = document.getElementById("out");
const viewer = document.getElementById("viewer");

const actionButtons = [
  "insertBtn",
  "saveChangesBtn",
  "deleteBtn",
  "cancelEditBtn",
  "pingBtn",
  "schemaBtn"
]
  .map(id => document.getElementById(id))
  .filter(Boolean);

const formControls = Array.from(document.querySelectorAll("input, select, textarea, button"));

let IS_BUSY = false;

function setBusy(isBusy, message = "") {{
  if (PREVIEW_SESSION_ID) return;
  IS_BUSY = Boolean(isBusy);

  formControls.forEach(el => {{
    el.disabled = IS_BUSY;
  }});

  if (message) {{
    const insertStatus = document.getElementById("insertStatus");
    const crudStatus = document.getElementById("crudStatus");

    if (insertStatus) setMsg(insertStatus, message, "muted");
    if (crudStatus) setMsg(crudStatus, message, "muted");
  }}
}}

async function call_(mode, params = {{}}, needsKey = false) {{
  const method = needsKey ? "POST" : "GET";
  return await apiCall_(mode, params, method);
}}

    function loadViewer(cacheBust) {{
    viewer.src = viewerUrl_(cacheBust);
  }}

  function refreshViewerSoon(delayMs = 700) {{
    setTimeout(() => loadViewer(true), delayMs);
  }}

  document.getElementById("pingBtn").addEventListener("click", async () => {{
    try {{
      setMsg(document.getElementById("cfgStatus"), "Calling meta…");
      const r = await call_("meta", {{}}, false);
      setMsg(
        document.getElementById("cfgStatus"),
        r.ok ? "OK meta" : ("ERR: " + (r.error || "")),
        r.ok ? "ok" : "err"
      );
      loadViewer(false);
    }} catch (e) {{
      setMsg(document.getElementById("cfgStatus"), "ERR: " + e.message, "err");
    }}
  }});

  document.getElementById("schemaBtn").addEventListener("click", async () => {{
    try {{
      setMsg(document.getElementById("cfgStatus"), "Calling schema…");
      const r = await call_("schema", {{}}, false);
      setMsg(
        document.getElementById("cfgStatus"),
        r.ok ? "OK schema" : ("ERR: " + (r.error || "")),
        r.ok ? "ok" : "err"
      );
    }} catch (e) {{
      setMsg(document.getElementById("cfgStatus"), "ERR: " + e.message, "err");
    }}
  }});

  document.getElementById("insertBtn").addEventListener("click", async () => {{
  const st = document.getElementById("insertStatus");
  try {{
    setBusy(true, djT_("app.operation_progress"));
    setMsg(st, djT_("app.insert_progress"));

    const payload = {payload_js};

    const r = await call_("insert", payload, true);

    if (r.ok) {{
      setMsg(st, `${{djT_("app.insert_ok")}}${{r.id}}`, "ok");
      djungoMarkFormClean_();
      refreshViewerSoon();
    }} else {{
      setMsg(st, "ERR: " + (r.error || djT_("app.unknown_error")), "err");
    }}

  }} catch (e) {{
    setMsg(st, "ERR: " + e.message, "err");
  }} finally {{
    setTimeout(() => setBusy(false), 900);
  }}
}});

  document.getElementById("saveChangesBtn").addEventListener("click", async () => {{
    const st = document.getElementById("crudStatus");
    try {{
      if (FORM_MODE !== "edit") return;

      const id = document.getElementById("crud_id").value.trim();
      if (!/^[1-9][0-9]*$/.test(id)) throw new Error(djT_("app.invalid_id"));

      setBusy(true, djT_("app.operation_progress"));
      setMsg(st, djT_("app.update_progress"));

      const payload = {payload_js};
      payload.id = id;

      const r = await call_("update", payload, true);

      if (!r.ok) throw new Error(r.error || djT_("app.unknown_error"));

      clearEditForm();
      djungoMarkFormClean_();

      setMsg(st, `${{djT_("app.update_ok")}}${{id}}`, "ok");
      refreshViewerSoon();

    }} catch (e) {{
      setMsg(st, "ERR: " + e.message, "err");
    }} finally {{
      setTimeout(() => setBusy(false), 900);
    }}
  }});

  document.getElementById("cancelEditBtn").addEventListener("click", () => {{
    clearEditForm();
    djungoMarkFormClean_();

    setMsg(document.getElementById("crudStatus"), "");
    setMsg(document.getElementById("insertStatus"), "");
  }});

  document.getElementById("customizeConfigBtn").addEventListener("click", () => {{
  if (!djungoConfirmLeave_()) return;

  if (PERSISTENT_APP) {{
    window.location.href =
      "/review.html?persistentApp=" +
      encodeURIComponent(APP_SLUG);
    return;
  }}

  window.location.href =
    `review.html?autoload=1&returnApp=${{encodeURIComponent(APP_SLUG)}}`;
}});

  document.getElementById("deleteBtn").addEventListener("click", async () => {{
    const st = document.getElementById("crudStatus");

    try {{
      if (FORM_MODE !== "edit") return;

      const id = document.getElementById("crud_id").value.trim();
      if (!/^[1-9][0-9]*$/.test(id)) {{
        throw new Error(djT_("app.invalid_id"));
      }}

      if (!confirm(`${{djT_("app.delete_confirm")}}${{id}}?`)) return;

      setBusy(true, djT_("app.operation_progress"));
      setMsg(st, djT_("app.delete_progress"));

      const r = await call_("delete", {{ id }}, true);
      if (!r.ok) throw new Error(r.error || djT_("app.unknown_error"));

      clearEditForm();
      djungoMarkFormClean_();

      setMsg(st, `${{djT_("app.delete_ok")}}${{id}}`, "ok");
      refreshViewerSoon();

    }} catch (e) {{
      setMsg(st, "ERR: " + e.message, "err");
    }} finally {{
      setTimeout(() => setBusy(false), 900);
    }}
  }});

  if (DEBUG_MODE) {{
  const debugPanel = document.getElementById("debugPanel");
  const responsePanel = document.getElementById("responsePanel");

  if (debugPanel) debugPanel.style.display = "block";
  if (responsePanel) responsePanel.style.display = "block";
}}

let FORM_MODE = "insert";

function syncViewerSelection_() {{
  if (PREVIEW_SESSION_ID) return;

  const id = FORM_MODE === "edit"
    ? String(document.getElementById("crud_id").value).trim()
    : "";

  viewer.contentWindow?.postMessage(
    {{type: "DJUNGO_EDIT_SELECTION", id}},
    window.location.origin
  );
}}

viewer.addEventListener("load", syncViewerSelection_);


function setFormMode(mode) {{
  FORM_MODE = mode === "edit" ? "edit" : "insert";
  const editing = FORM_MODE === "edit";

  document.getElementById("insertBtn").hidden = editing;
  document.getElementById("saveChangesBtn").hidden = !editing;
  document.getElementById("deleteBtn").hidden = !editing;
  document.getElementById("cancelEditBtn").hidden = !editing;

  syncViewerSelection_();
}}

function imageUrlFromValue(value) {{
  try {{
    const url = new URL(String(value ?? "").trim());
    if (!["http:", "https:"].includes(url.protocol)) return null;
    return /\\.(png|jpe?g|gif|webp|avif|svg)$/i.test(url.pathname)
      ? url.href : null;
  }} catch {{
    return null;
  }}
}}

function refreshImagePreviews() {{
  document.querySelectorAll(".dj-image-preview").forEach(preview => {{
    const field = document.getElementById(preview.dataset.previewFor);
    const url = imageUrlFromValue(field?.value);
    const img = preview.querySelector("img");
    const link = preview.querySelector("a");

    if (!img || !link) return;

    preview.hidden = !url;

    if (url) {{
      if (img.getAttribute("src") !== url) img.src = url;
      link.href = url;
    }} else {{
      img.removeAttribute("src");
      link.removeAttribute("href");
    }}
  }});
}}

document.querySelectorAll(".dj-image-preview").forEach(preview => {{
  const field = document.getElementById(preview.dataset.previewFor);
  field?.addEventListener("input", refreshImagePreviews);
}});

function clearEditForm() {{
  document.getElementById("crud_id").value = "";

  document.getElementById("insertBtn")
    .closest(".card")
    .querySelectorAll("input, select, textarea")
    .forEach(field => {{
      field.value = "";
    }});

  setFormMode("insert");
  refreshImagePreviews();
  {geo_refresh_js}
}}

function populateForm(record) {{
  if (!record || typeof record !== "object" || Array.isArray(record)) return false;

  clearEditForm();
  djungoMarkFormClean_();

{record_fill_js}
  refreshImagePreviews();
  {geo_refresh_js}
  return true;
}}

window.addEventListener("message", event => {{
  if (PREVIEW_SESSION_ID) return;
  if (event.origin !== window.location.origin) return;
  if (event.source !== viewer.contentWindow) return;
  if (IS_BUSY) return;

  if (event.data?.type !== "DJUNGO_EDIT_RECORD") return;

  const id = String(event.data.id ?? "").trim();
  if (!/^[1-9][0-9]*$/.test(id)) return;

  if (!populateForm(event.data.record)) return;

  document.getElementById("crud_id").value = id;
  setFormMode("edit");
  djungoMarkFormClean_();

  setMsg(document.getElementById("crudStatus"), "");
  setMsg(document.getElementById("insertStatus"), "");

  const formCard = document.getElementById("insertBtn").closest(".card");
  formCard?.scrollIntoView({{ behavior: "smooth", block: "start" }});
}});

if (PREVIEW_SESSION_ID) {{

  const previewKey = "DJUNGO_PREVIEW_" + PREVIEW_SESSION_ID;
  const previewStatus =
    document.getElementById("previewActionStatus");

  document.getElementById("previewBackBtn")
    .addEventListener("click", () => {{
      window.location.href = "/generate.html";
    }});

  document.getElementById("previewCustomizeBtn")
    .addEventListener("click", () => {{
      if (!sessionStorage.getItem(previewKey)) {{
        setMsg(previewStatus,
          djT_("app.preview_unavailable"),
          "err");
        return;
      }}

      window.location.href =
        "/review.html?autoload=1&previewSession=" +
        encodeURIComponent(PREVIEW_SESSION_ID);
    }});

  // UAT-F41: server-controlled activation.

  const publishBtn =
    document.getElementById("previewPublishBtn");

  const activationUrl =
    "/api/preview/" +
    encodeURIComponent(PREVIEW_SESSION_ID) +
    "/activation";

  let previewRegistered = false;
  let activationReady = false;

  publishBtn.disabled = true;

  async function loadActivationStatus_() {{
    try {{
      const response = await fetch(
        activationUrl,
        {{cache: "no-store"}}
      );

      const data = await response.json();

      if (!response.ok || !data.ok) {{
        throw new Error(
          data.error || djT_("app.status_failed")
        );
      }}

      previewRegistered = data.registered === true;

      publishBtn.textContent = previewRegistered
        ? djT_("open_application")
        : djT_("activate");

      activationReady = true;
      publishBtn.disabled = false;

    }} catch (err) {{
      setMsg(previewStatus, err.message, "err");
    }}
  }}

  publishBtn.addEventListener("click", async () => {{
    if (!activationReady) return;

    if (
      !previewRegistered &&
      !confirm(djT_("app.activation_confirm"))
    ) return;

    const buttons = document.querySelectorAll(
      "#previewActions button"
    );

    buttons.forEach(b => b.disabled = true);

    try {{
      setMsg(
        previewStatus,
        previewRegistered
          ? djT_("app.opening")
          : djT_("app.activating")
      );

      const response = await fetch(
        activationUrl,
        {{method: "POST"}}
      );

      const data = await response.json();

      if (!response.ok || !data.ok || !data.app_slug) {{
        throw new Error(
          data.error || djT_("app.activation_failed")
        );
      }}

      sessionStorage.setItem(
        "DJUNGO_APP_SLUG", data.app_slug
      );

      localStorage.setItem(
        "DJUNGO_LAST_APP", data.app_slug
      );

      window.location.href =
        "/application/" +
        encodeURIComponent(data.app_slug) +
        "/index.html";

    }} catch (err) {{
      setMsg(previewStatus, err.message, "err");

    }} finally {{
      buttons.forEach(b => b.disabled = false);
    }}
  }});

  loadActivationStatus_();

  const crudPanel = document.getElementById("crudPanel");

  crudPanel.hidden = true;

  crudPanel.querySelectorAll(
    "input, select, textarea, button"
  ).forEach(el => {{
    el.disabled = true;
  }});

  document.getElementById("configurationPanel").hidden = true;
  document.getElementById("viewerCrudHint").hidden = true;
  document.getElementById("previewModeNotice").hidden = false;

  document.getElementById("appDescription").textContent =
    djT_("app.preview_intro");

  document.getElementById("viewerDescription").textContent =
    djT_("app.preview_viewer");
}}

loadViewer(false);
</script>
<script>
{_f62_navigation_js()}
djF62Navigation_("crud", APP_SLUG, djungoConfirmLeave_);
</script>

</body>
</html>
'''
# ============================================================
# VIEWER.HTML GENERATOR
# ============================================================

def _generate_viewer_visible_columns_js(fields: List[FieldDef]) -> str:
    return js_pretty([f.name for f in viewer_fields(fields)])


def _generate_viewer_enum_map_js(fields: List[FieldDef]) -> str:
    return js_pretty(enum_map(fields))


def _generate_viewer_label_map_js(fields: List[FieldDef]) -> str:
    return js_pretty({f.name: (f.label or f.name) for f in viewer_fields(fields)})


def _generate_viewer_enum_styles_js(fields: List[FieldDef]) -> str:
    return js_pretty(enum_styles_map(fields))


def generate_viewer_html(project_config: Dict[str, Any], fields_schema: Dict[str, Any]) -> str:
    fields = field_map_from_schema(fields_schema)
    visible_cols_js = _generate_viewer_visible_columns_js(fields)
    sort_config_js = js_pretty({
        f.name: {
            "sortType": f.sort_type,
            "fieldType": f.type
        }
        for f in viewer_fields(fields)
    })
    display_config_js = js_pretty({
        f.name: f.display_type
        for f in viewer_fields(fields)
    })
    column_ui_js = js_pretty({
        f.name: {"width": f.column_width, "wrap": f.wrap_text or _uses_multiline(f)}
        for f in viewer_fields(fields)
    }).replace("</", "<\\/")
    enum_map_js = _generate_viewer_enum_map_js(fields)
    label_map_js = _generate_viewer_label_map_js(fields)
    header_aliases_js = js_pretty({
        f.original_header or f.name: f.name
        for f in fields
    })
    enum_styles_js = _generate_viewer_enum_styles_js(fields)

    # F49.3B.1: keep the generated Viewer self-contained across preview,
    # persistent and hosted application paths. The tested parser is embedded,
    # rather than referenced through a fragile relative URL.
    has_geo_fields = any(f.display_type == "geo" for f in viewer_fields(fields))
    geo_head_assets = ""
    geo_body_assets = ""
    geo_dialog_html = ""
    if has_geo_fields:
        geo_head_assets = (
            '<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" '
            'integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=" crossorigin="">'
        )
        geo_body_assets = (
            '<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" '
            'integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin=""></script>'
            + _geo_embedded_assets()
        )
        geo_dialog_html = """<section id="djGeoDialog" class="dj-geo-dialog" role="dialog"
      aria-modal="true" aria-label="Posizione geografica" hidden>
      <div class="dj-geo-panel">
        <div class="dj-geo-heading">
          <strong id="djGeoTitle">Posizione geografica</strong>
          <button type="button" id="djGeoClose" aria-label="Chiudi mappa">×</button>
        </div>
        <p id="djGeoValue"></p>
        <p id="djGeoStatus" role="status" aria-live="polite"></p>
        <div id="djGeoChoices" class="dj-geo-choices" role="group"></div>
        <div id="djGeoMap" aria-label="Mappa geografica interattiva" hidden></div>
        <p><a id="djGeoOSM" target="_blank" rel="noopener noreferrer">Apri su OpenStreetMap</a></p>
        <p class="muted">Mappa: © contributori OpenStreetMap</p>
      </div>
    </section>"""

    has_record_id = any(f.name == "id" and f.type == "int" for f in fields)
    has_record_id_js = js_pretty(has_record_id)

    entity_name = project_config["entityName"]
    sheet_name = project_config["sheetName"]
    project_slug = project_config.get("projectSlug", "horror-movie")

    locale_assets = _djungo_generated_app_i18n()
    return f'''<!doctype html>
<html lang="it">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{escape_html(entity_name)} — Data view</title>
  <link href="https://cdn.jsdelivr.net/npm/tabulator-tables@6.4.0/dist/css/tabulator.min.css" rel="stylesheet">
  {geo_head_assets}
<script src="https://cdn.jsdelivr.net/npm/tabulator-tables@6.4.0/dist/js/tabulator.min.js"></script>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 12px; }}
    .muted {{ color:#666; }}
    .toolbar {{ display:flex; gap:10px; align-items:end; flex-wrap:wrap; margin:8px 0 12px; position:sticky; top:0; z-index:20; padding:8px 0; background:#fff; }}
    .toolbar label {{ display:block; font-size:12px; font-weight:700; color:#444; margin-bottom:4px; }}
    .toolbar input, .toolbar select {{
      padding:8px;
      border:1px solid #ccc;
      border-radius:8px;
      background:#fff;
      min-width:180px;
    }}

    table {{ border-collapse: collapse; width: 100%; }}
    th, td {{
      border:1px solid #e5e5e5;
      padding:8px;
      font-size: 13px;
      vertical-align: top;
      overflow-wrap:anywhere;
      white-space: pre-wrap;
    }}

    thead th {{
      position: sticky;
      top: 0;
      z-index: 2;
      background: #2f3b52;
      color: #fff;
      font-weight: 800;
    }}

    tbody tr:nth-child(even){{ background:#f6f8fb; }}
    tbody tr:nth-child(odd){{ background:#ffffff; }}

    tbody tr.first-row {{
      background: #fff3cd !important;
      outline: 2px solid #ffe69c;
      outline-offset: -2px;
    }}
    /* B34-03: pannello laterale di dettaglio */
    .detail-panel {{
      position: fixed;
      top: 0;
      right: 0;
      width: min(420px, 100%);
      height: 100%;
      box-sizing: border-box;
      background: #fff;
      box-shadow: -6px 0 24px rgba(0,0,0,.18);
      z-index: 1000;
      display: flex;
      flex-direction: column;
    }}
    .detail-panel[hidden] {{ display: none; }}
    .detail-header, .detail-actions {{
      padding: 14px;
      border-bottom: 1px solid #ddd;
    }}
    .detail-header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
    }}
    .detail-content {{
      padding: 14px;
      overflow-y: auto;
      flex: 1;
    }}
    .detail-actions {{
      display: flex;
      gap: 8px;
      border-top: 1px solid #ddd;
      border-bottom: 0;
    }}
    .detail-actions button {{ padding: 9px 12px; cursor: pointer; }}
    .detail-actions button[hidden] {{ display: none; }}
    .detail-field {{ margin-bottom: 14px; }}
    .detail-field-label {{ font-size: 12px; font-weight: bold; color: #555; }}
    .detail-field-value {{ margin-top: 4px; overflow-wrap: anywhere; white-space: pre-wrap; }}


    /* F49.3B.1: one on-demand map; no Leaflet instance per table row. */
    .dj-geo-cell {{ display:inline-flex; align-items:center; gap:7px; }}
    .dj-geo-cell button {{ font:inherit; border:1px solid #cbd5e1; border-radius:5px;
      padding:3px 7px; background:#fff; cursor:pointer; color:#155e75; }}
    .dj-geo-dialog {{ position:fixed; inset:0; z-index:2000; background:rgba(0,0,0,.55);
      display:flex; align-items:center; justify-content:center; padding:16px; box-sizing:border-box; }}
    .dj-geo-dialog[hidden] {{ display:none; }}
    .dj-geo-panel {{ background:white; border-radius:10px; padding:15px; width:min(780px,100%);
      max-height:90vh; overflow:auto; box-sizing:border-box; }}
    .dj-geo-heading {{ display:flex; justify-content:space-between; align-items:center; }}
    .dj-geo-heading button {{ cursor:pointer; font-size:24px; border:0; background:transparent; }}
    #djGeoValue {{ overflow-wrap:anywhere; }}
    #djGeoMap {{ width:100%; height:380px; border-radius:7px; background:#eef2f5; }}
    #djGeoMap[hidden] {{ display:none; }}
    .dj-geo-choices {{ display:flex; flex-direction:column; gap:6px; margin:9px 0; }}
    .dj-geo-choice {{ display:block; width:100%; text-align:left; padding:8px; cursor:pointer; }}
    @media(max-width:600px) {{ #djGeoMap {{ height:260px; }} }}

    /* UAT-F34: record currently being edited */
    .tabulator .tabulator-row.djungo-editing-row,
    .tabulator .tabulator-row.djungo-editing-row:hover {{
      background-color: #f8d7da !important;
      box-shadow: inset 4px 0 0 #bb3545;
      outline: 1px solid #d48a93;
      outline-offset: -1px;
    }}
  /* DJUNGO-F51-THEME-V1 */
:root {{
  color-scheme: light;
  --dj-ink: #20353d;
  --dj-muted: #52666c;
  --dj-petrol: #28545d;
  --dj-petrol-hover: #1b424c;
  --dj-rose: #755464;
  --dj-paper: #f1f3f0;
  --dj-surface: #ffffff;
  --dj-border: #becdd0;
  --dj-focus: #72969c;
}}
body {{
  background: var(--dj-paper);
  color: var(--dj-ink);
  font-family: system-ui, -apple-system, "Segoe UI", Arial, sans-serif;
  line-height: 1.5;
}}
h1, h2, h3 {{ color: #23454e; letter-spacing: -.015em; }}
h1 {{ border-left: 4px solid var(--dj-rose); padding-left: 13px; }}
.muted, small {{ color: var(--dj-muted); }}
.card, .dj-recent-item, .dj-geo-panel {{
  border-color: var(--dj-border);
}}
.card {{
  background: var(--dj-surface);
  border-radius: 14px;
  box-shadow: 0 3px 16px rgba(37, 61, 68, .035);
}}
input:not([type="checkbox"]):not([type="radio"]), textarea, select {{
  border-color: #aebfc2;
  background-color: #fff;
  color: var(--dj-ink);
}}
input:focus-visible, textarea:focus-visible, select:focus-visible,
button:focus-visible, a:focus-visible {{
  outline: 3px solid var(--dj-focus);
  outline-offset: 2px;
}}
button:not(:disabled), a.button, .djungo-topnav a {{
  transition: background-color .16s ease, box-shadow .16s ease, border-color .16s ease;
}}
button, a.button {{
  background: var(--dj-petrol);
  color: #fff;
}}
button:not(:disabled):hover, a.button:hover {{
  background: var(--dj-petrol-hover);
}}
button.secondary, a.button.secondary {{ background: #58767d; color: #fff; }}
button.secondary:not(:disabled):hover, a.button.secondary:hover {{ background: #3c6068; }}
a:not(.button):not(.djungo-topnav a) {{ color: #285866; }}
a:not(.button):not(.djungo-topnav a):hover {{ color: #704259; }}
.djungo-topnav a {{ background: #e5ecea; border-color: var(--dj-border); color: var(--dj-ink); }}
.djungo-topnav a:hover {{ background: #d4e2df; }}
.dj-recent-item {{ border-color: #cbd7d6; }}
th {{ background: #dce8e5; color: #24434b; }}
.readonly-cell {{ background: #eaf0ed; }}
.toolbar {{ background: var(--dj-paper); }}
.tabulator {{ border-color: var(--dj-border); }}
.tabulator .tabulator-header, .tabulator .tabulator-header .tabulator-col {{
  background: #dae8e5;
  color: #22444c;
  border-color: #c1d2d3;
}}
.tabulator .tabulator-row.tabulator-row-even {{ background: #f3f7f5; }}
.tabulator .tabulator-row.tabulator-row-odd {{ background: #fff; }}
.dj-geo-panel {{ background: #fff; }}
/* DJUNGO-F51B-CONTRAST */
/* Preserve explicit notice colors and Leaflet controls, markers and tile rendering. */
@media (prefers-reduced-motion: reduce) {{
  button, a.button, .djungo-topnav a {{ transition: none; }}
}}

  </style>
  {_f62_navigation_style()}
</head>
<body>

  <nav id="f62Navigation" data-f62-nav aria-label="Djungo">
    <a id="f62SwitchPage" href="index.html" data-f57-i18n="app.f62_open_crud">Manage data</a>
    <a id="f62ViewerHome" data-f62-builder href="/generate.html" data-f57-i18n="app.home">Home Djungo</a>
    <a id="f62ViewerCustomize" data-f62-builder hidden href="/review.html" data-f57-i18n="customize">Customize application</a>
  </nav>
  <div class="muted"><span data-f57-i18n="app.viewer_readonly">Read-only data view — tab</span> <b>{escape_html(sheet_name)}</b></div>

  <div class="toolbar">
    <div>
      <label for="searchBox" data-f57-i18n="app.viewer_filter">Filtro testo</label>
      <input id="searchBox" type="text" placeholder="Cerca..." data-f57-placeholder="search" />
    </div>
    <div>
      <label for="limitBox" data-f57-i18n="app.viewer_limit">Limite righe</label>
      <select id="limitBox">
        <option>20</option>
        <option selected>50</option>
        <option>100</option>
        <option>200</option>
      </select>
    </div>
  </div>

  <button type="button" id="f61ResetWidths" data-f57-i18n="app.reset_widths">Reset column widths</button>
  <div id="previewNotice" hidden
       style="padding:10px; margin:8px 0;
              background:#fff8e1; border:1px solid #e5c76b;
              border-radius:8px; font-size:13px;">
  </div>
  <div id="status" class="muted" style="margin:6px 0;">Caricamento…</div>
  <div id="dataTable"></div>
  {geo_dialog_html}
  {geo_body_assets}
{locale_assets}
<script>
  const qs = new URLSearchParams(location.search);
  const PERSISTENT_APP =
    location.pathname.startsWith("/application/");

  const APP_SLUG = PERSISTENT_APP
    ? {js_string(project_slug)}
    : (qs.get("app") || {js_string(project_slug)});
  const URL_LIMIT = qs.get("limit") || "50";
  const EMBEDDED_MODE = qs.get("embedded") === "1";
  const REMOTE_OVERRIDE = qs.get("remote");
  const previewParts = location.pathname.split("/");
  const PREVIEW_SESSION_ID =
    previewParts.length === 4 &&
    previewParts[1] === "preview" &&
    previewParts[3] === "viewer.html"
      ? previewParts[2] : "";

  let REMOTE_PAGINATION =
    !PREVIEW_SESSION_ID && REMOTE_OVERRIDE === "1";

  const HAS_RECORD_ID = {has_record_id_js};
  const VISIBLE_HEADERS = {visible_cols_js};
  const ENUMS = {enum_map_js};
  const LABELS = {label_map_js};
  const HEADER_ALIASES = {header_aliases_js};
  const ENUM_STYLES = {enum_styles_js};
  const DISPLAY_CONFIG = {display_config_js};
  const COLUMN_UI = {column_ui_js};
  // Stable per-app browser preferences, including preview sessions.
  const WIDTH_KEY = "DJUNGO_F61_WIDTHS:v2:" + encodeURIComponent(APP_SLUG);
  let viewerWidths = Object.create(null);
  try {{
    const saved = JSON.parse(localStorage.getItem(WIDTH_KEY) || "{{}}");
    if (saved && typeof saved === "object" && !Array.isArray(saved)) {{
      Object.assign(viewerWidths, saved);
    }}
  }} catch (error) {{ console.warn("Djungo: cannot read column widths", error); }}
  function columnWidth_(header) {{
    const key = resolveFieldKey(header);
    const config = Object.hasOwn(COLUMN_UI, key) ? COLUMN_UI[key] : {{}};
    const base = config.width ?? null;
    const saved = viewerWidths[key];
    return saved && saved.base === base && Number.isInteger(saved.width)
      && saved.width >= 60 && saved.width <= 1200 ? saved.width : base;
  }}
  function refreshWrappedHeights_() {{
    const table = DATA_TABLE;
    if (!table || !Object.values(COLUMN_UI).some(c => c.wrap)) return;
    requestAnimationFrame(() => {{
      if (DATA_TABLE !== table) return;
      table.getRows("visible").forEach(row => row.normalizeHeight());
    }});
  }}
  function attachWidthEvents_() {{
    DATA_TABLE.on("columnResized", column => {{
      const key = resolveFieldKey(column.getField());
      if (!Object.hasOwn(COLUMN_UI, key)) return;
      const width = Math.min(1200, Math.max(60, Math.round(column.getWidth())));
      if (!Number.isFinite(width)) return;
      viewerWidths[key] = {{base: COLUMN_UI[key].width ?? null, width}};
      refreshWrappedHeights_();
      try {{ localStorage.setItem(WIDTH_KEY, JSON.stringify(viewerWidths)); }}
      catch (error) {{ console.warn("Djungo: cannot save column widths", error); }}
    }});
  }}
  document.getElementById("f61ResetWidths").addEventListener("click", () => {{
    viewerWidths = Object.create(null);
    try {{ localStorage.removeItem(WIDTH_KEY); }}
    catch (error) {{ console.warn("Djungo: cannot reset column widths", error); }}
    if (DATA_TABLE) {{
      DATA_TABLE.setColumns(buildColumns(LAST_HEADERS));
      refreshWrappedHeights_();
    }}
  }});

    async function apiCall_(mode, params = {{}}) {{
    if (PREVIEW_SESSION_ID) {{
      if (mode !== "view") {{
        throw new Error("Preview is read-only");
      }}

      const response = await fetch(
        `/api/preview/${{encodeURIComponent(PREVIEW_SESSION_ID)}}/data`,
        {{cache: "no-store"}}
      );

      const data = await response.json();

      if (!response.ok || !data.ok) {{
        throw new Error(data.error || "Preview unavailable");
      }}

      return data;
    }}

    let url = `/api/apps/${{APP_SLUG}}/${{mode}}`;

    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {{
      qs.set(k, String(v ?? ""));
    }});

    const query = qs.toString();
    if (query) url += "?" + query;

    const resp = await fetch(url);
    const data = await resp.json();

    if (!resp.ok) {{
      throw new Error(data.error || `HTTP ${{resp.status}}`);
    }}

    return data;
  }}

  function esc(s) {{
    return String(s ?? "").replace(/[&<>"']/g, c => (
      {{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]
    ));
  }}

  function safeHttpUrl(value) {{
    const raw = String(value ?? "").trim();
    if (!raw) return null;
    try {{
      const url = new URL(raw);
      return ["http:", "https:"].includes(url.protocol) ? url.href : null;
    }} catch {{
      return null;
    }}
  }}


  // F49.3B.1: geographic data is derived only from schema displayType.
  let djGeoFocusReturn = null;
  const djGeoUI = document.getElementById("djGeoDialog")
    ? window.DjungoGeoMapUI.create({{
    mapHost: document.getElementById("djGeoMap"),
    status: document.getElementById("djGeoStatus"),
    choices: document.getElementById("djGeoChoices"),
    osm: document.getElementById("djGeoOSM"),
    language: () => localStorage.getItem("DJUNGO_LANGUAGE") === "en" ? "en" : "it"
  }}) : null;

  function djCloseGeoMap() {{
    const dialog = document.getElementById("djGeoDialog");
    if (!dialog) return;
    djGeoUI.cancel();
    dialog.hidden = true;
    if (djGeoFocusReturn?.isConnected) djGeoFocusReturn.focus();
  }}

  function djOpenGeoMap(position, label) {{
    const dialog = document.getElementById("djGeoDialog");
    if (!dialog || (position.kind !== "coordinates" && position.kind !== "address")) return;
    djGeoFocusReturn = document.activeElement;
    document.getElementById("djGeoTitle").textContent = label;
    document.getElementById("djGeoValue").textContent = position.value;
    dialog.hidden = false;
    document.getElementById("djGeoClose").focus();
    djGeoUI.open(position.value);
  }}

  function renderGeoValue(header, value) {{
    const span = document.createElement("span");
    span.className = "dj-geo-cell";
    const position = window.DjungoGeo?.parsePosition(value);
    if (!position || position.kind === "empty" || position.kind === "invalid") {{
      span.textContent = value;
      return span;
    }}
    const label = document.createElement("span");
    label.textContent = value;
    span.appendChild(label);
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = "Mappa";
    button.addEventListener("click", () => djOpenGeoMap(position,
      LABELS[resolveFieldKey(header)] || header));
    span.appendChild(button);
    return span;
  }}

  document.getElementById("djGeoClose")?.addEventListener("click", djCloseGeoMap);
  document.getElementById("djGeoDialog")?.addEventListener("click", event => {{
    if (event.target.id === "djGeoDialog") djCloseGeoMap();
  }});
  document.addEventListener("keydown", event => {{
    if (event.key === "Escape" &&
        !document.getElementById("djGeoDialog")?.hidden) djCloseGeoMap();
  }});

  function renderDisplayValue(header, rawValue) {{
    const value = String(rawValue ?? "");
    const url = safeHttpUrl(value);
    const preference = DISPLAY_CONFIG[resolveFieldKey(header)] || "text";
    if (preference === "geo") return renderGeoValue(header, value);

    const asText = () => {{
      const span = document.createElement("span");
      span.textContent = value;
      if (COLUMN_UI[resolveFieldKey(header)]?.wrap) {{
        span.style.whiteSpace = "pre-wrap";
        span.style.overflowWrap = "anywhere";
        span.style.display = "block";
        span.style.maxWidth = "100%";
      }}
      return span;
    }};

    // Invalid/unsafe URLs are never turned into clickable links.
    if (!url) return asText();

    const parsed = new URL(url);
    const looksLikeImage = /\\.(png|jpe?g|gif|webp|avif|svg)$/i.test(parsed.pathname);
    // Backward compatible: unconfigured fields retain the historic auto-detection.
    const showImage = preference === "image" ||
      (preference === "text" && looksLikeImage);
    const showLink = preference === "link" ||
      (preference === "text" && !looksLikeImage);

    if (showImage) {{
      const a = document.createElement("a");
      a.href = url;
      a.target = "_blank";
      a.rel = "noopener noreferrer";
      a.title = "Apri immagine";

      const img = document.createElement("img");
      img.src = url;
      img.alt = "Immagine: " + header;
      img.loading = "lazy";
      img.style.maxWidth = "120px";
      img.style.maxHeight = "80px";
      img.style.objectFit = "contain";
      a.appendChild(img);
      return a;
    }}

    if (showLink) {{
      const a = document.createElement("a");
      a.href = url;
      a.textContent = "LINK";
      a.target = "_blank";
      a.rel = "noopener noreferrer";
      a.title = url;
      return a;
    }}

    return asText();
  }}

  function styleAttrForEnum(headerName, value) {{
    const fieldStyles = ENUM_STYLES[resolveFieldKey(headerName)];
    if (!fieldStyles) return "";
    const styleDef = fieldStyles[String(value ?? "").trim()];
    if (!styleDef) return "";

    const parts = [];
    if (styleDef.bg) parts.push(`background:${{styleDef.bg}}`);
    if (styleDef.fg) parts.push(`color:${{styleDef.fg}}`);
    if (!parts.length) return "";

    parts.push("font-weight:700");
    parts.push("text-align:center");
    return parts.join("; ");
  }}

  let LAST_HEADERS = [];
  let LAST_ROWS = [];

    let DATA_TABLE = null;

  function rowsToObjects(headers, rows) {{
    return rows.map(row => {{
      const obj = {{}};

      headers.forEach((h, i) => {{
        obj[h] = row[i];
      }});

      return obj;
    }});
  }}

  function normalizeHeader(h) {{
    return String(h ?? "").trim().toLowerCase();
  }}

  function resolveFieldKey(header) {{
    const normalized = normalizeHeader(header);
    const alias = Object.keys(HEADER_ALIASES).find(
      key => normalizeHeader(key) === normalized
    );
    if (alias) return HEADER_ALIASES[alias];

    return Object.keys(LABELS).find(
      key => normalizeHeader(key) === normalized
    ) || header;
  }}

  function normalizeRecord(record) {{
    const normalized = {{}};
    Object.entries(record).forEach(([header, value]) => {{
      const key = resolveFieldKey(header);
      normalized[key] = value;
    }});
    return normalized;
  }}

  function isVisibleHeader(h) {{
    return VISIBLE_HEADERS.includes(resolveFieldKey(h));
  }}

  const COLUMN_SORT_CONFIG = {sort_config_js};

  function numericSortValue(value) {{
    if (value === null || value === undefined || String(value).trim() === "") return null;
    let s = String(value).trim().replace(/\\s/g, "");
    if (s.includes(",") && s.includes(".")) {{
      s = s.lastIndexOf(",") > s.lastIndexOf(".")
        ? s.replace(/\\./g, "").replace(",", ".")
        : s.replace(/,/g, "");
    }} else if (s.includes(",")) {{
      s = s.replace(",", ".");
    }}
    const n = Number(s);
    return Number.isFinite(n) ? n : null;
  }}

  function italianDateValue(value) {{
    const s = String(value ?? "").trim();
    const match = s.match(/^(\\d{{1,2}})\\/(\\d{{1,2}})\\/(\\d{{4}})(?:[ T](\\d{{1,2}}):(\\d{{2}})(?::(\\d{{2}}))?)?$/);
    if (!match) return null;
    const [, day, month, year, hour = "0", minute = "0", second = "0"] = match;
    const d = new Date(Number(year), Number(month) - 1, Number(day), Number(hour), Number(minute), Number(second));
    if (d.getFullYear() !== Number(year) || d.getMonth() !== Number(month) - 1 ||
        d.getDate() !== Number(day) || d.getHours() !== Number(hour) ||
        d.getMinutes() !== Number(minute) || d.getSeconds() !== Number(second)) return null;
    return d.getTime();
  }}

  function compareNullable(a, b, parser) {{
    const x = parser(a);
    const y = parser(b);
    if (x === null && y === null) return 0;
    if (x === null) return -1;
    if (y === null) return 1;
    return x - y;
  }}

  function getColumnSorter(header) {{
    const config = COLUMN_SORT_CONFIG[resolveFieldKey(header)] || {{}};
    let type = config.sortType || "auto";
    if (type === "auto") {{
      const fieldType = String(config.fieldType || "").toLowerCase();
      type = ["int", "integer", "float", "number", "decimal"].includes(fieldType)
        ? "number"
        : ["date", "datetime", "timestamp"].includes(fieldType)
          ? "date_it"
          : "string";
    }}
    if (type === "number") {{
      return (a, b) => compareNullable(a, b, numericSortValue);
    }}
    if (type === "date_it" || type === "datetime_it") {{
      return (a, b) => compareNullable(a, b, italianDateValue);
    }}
    return "string";
  }}

  function buildColumns(headers) {{
    return headers
      .filter(h => isVisibleHeader(h))
      .map(h => {{
        return {{
          title: LABELS[resolveFieldKey(h)] || h,
          field: h,
          headerFilter: "input",
          sorter: getColumnSorter(h),
          resizable: true,
          minWidth: 60,
          maxWidth: 1200,
          ...(columnWidth_(h) == null ? {{}} : {{width: columnWidth_(h)}}),
          variableHeight: COLUMN_UI[resolveFieldKey(h)]?.wrap === true,
          formatter: function(cell) {{
            const value = cell.getValue();
            if (COLUMN_UI[resolveFieldKey(h)]?.wrap) {{
              cell.getElement().style.whiteSpace = "pre-wrap";
              cell.getElement().style.overflowWrap = "anywhere";
              cell.getElement().style.textOverflow = "clip";
            }}
            const style = styleAttrForEnum(h, value);

            if (style) {{
              const el = cell.getElement();

              style.split(";").forEach(rule => {{
                const parts = rule.split(":");

                if (parts.length === 2) {{
                  el.style[parts[0].trim()] = parts[1].trim();
                }}
              }});
            }}

            return renderDisplayValue(h, value);
          }}
        }};
      }});
  }}

  let REMOTE_REFRESH_TIMER = null;


  // UAT-F25: sorting helpers begin

  function defaultIdHeader_(headers) {{
    if (!HAS_RECORD_ID) return "";

    return headers.find(
      h => String(h).trim().toLowerCase() === "id"
    ) || "";
  }}

  function requestedSort_(sorter, headers) {{
    const field = sorter?.field || "";

    if (field) {{
      const header =
        headers.find(h => h === field) ||
        headers.find(h => resolveFieldKey(h) === field) ||
        field;

      return {{
        sortField: header,
        sortDir: sorter.dir === "desc" ? "desc" : "asc"
      }};
    }}

    return {{
      sortField: defaultIdHeader_(headers),
      sortDir: "asc"
    }};
  }}

  function rowsInDefaultIdOrder_(headers, rows) {{
    const result = rows.slice();
    const header = defaultIdHeader_(headers);

    if (!header) return result;

    const index = headers.indexOf(header);

    function numericId(row) {{
      const id = Number(row[index]);

      return Number.isSafeInteger(id) && id > 0
        ? id : Infinity;
    }}

    result.sort((a, b) => {{
      const x = numericId(a);
      const y = numericId(b);

      return x === y ? 0 : (x < y ? -1 : 1);
    }});

    return result;
  }}

  // UAT-F25: sorting helpers end


  // UAT-F34: selection helpers begin

  let ACTIVE_EDIT_ID = "";

  function formatEditingRow_(row) {{
    const record = normalizeRecord(row.getData());
    const id = String(record.id ?? "").trim();

    row.getElement().classList.toggle(
      "djungo-editing-row",
      Boolean(ACTIVE_EDIT_ID) && id === ACTIVE_EDIT_ID
    );
  }}

  function refreshEditingRows_() {{
    if (!DATA_TABLE) return;
    DATA_TABLE.getRows().forEach(formatEditingRow_);
  }}

  window.addEventListener("message", event => {{
    if (PREVIEW_SESSION_ID) return;
    if (window.parent === window) return;
    if (event.origin !== window.location.origin) return;
    if (event.source !== window.parent) return;

    if (event.data?.type !== "DJUNGO_EDIT_SELECTION") return;

    const id = String(event.data.id ?? "").trim();

    if (id !== "" && !/^[1-9][0-9]*$/.test(id)) return;

    ACTIVE_EDIT_ID = id;
    refreshEditingRows_();
  }});

  // UAT-F34: selection helpers end

  function renderTable() {{
    const status = document.getElementById("status");

    // GS-47: optional server pagination; the existing local Viewer stays intact.
    if (REMOTE_PAGINATION) {{
      if (!LAST_HEADERS.length) {{
        status.textContent = djT_("app.viewer_no_headers");
        return;
      }}

      if (DATA_TABLE) {{
        clearTimeout(REMOTE_REFRESH_TIMER);
        REMOTE_REFRESH_TIMER = setTimeout(function () {{
          // Su pagina 1 forziamo una nuova richiesta al backend.
          // Sulle altre pagine ripartiamo dalla prima.
          const refresh = DATA_TABLE.getPage() === 1
            ? DATA_TABLE.setData()
            : DATA_TABLE.setPage(1);

          Promise.resolve(refresh).catch(function (error) {{
            status.textContent = djT_("app.viewer_error") + ": " + error.message;
          }});
        }}, 300);
        return;
      }}

      const remoteColumns = buildColumns(LAST_HEADERS);

      const idHeader = defaultIdHeader_(LAST_HEADERS);

      const idColumn = idHeader
        ? remoteColumns.find(
            c => c.field === idHeader ||
                 resolveFieldKey(c.field) === "id"
          )
        : null;

      DATA_TABLE = new Tabulator("#dataTable", {{
        columns: remoteColumns,
        initialSort: idColumn
          ? [{{column: idColumn.field, dir: "asc"}}]
          : [],
        layout: "fitData",
        height: "520px",
        movableColumns: true,
        pagination: true,
        paginationMode: "remote",
        sortMode: "remote",
        filterMode: "remote",
        paginationSize: Number(URL_LIMIT) || 50,
        paginationSizeSelector: [10, 25, 50, 100],
        paginationCounter: "rows",
        ajaxURL: `/api/apps/${{APP_SLUG}}/view`,
        ajaxRequestFunc: async function (_url, _config, params) {{
          const page = Math.max(1, Number(params.page) || 1);
          const limit = Math.max(1, Number(params.size) || 50);
          // Compatibilità con i parametri di ordinamento
          // delle diverse modalità Ajax di Tabulator.
          const sorters =
            (Array.isArray(params.sort) && params.sort.length
              ? params.sort : null) ||
            (Array.isArray(params.sorters) && params.sorters.length
              ? params.sorters : null) ||
            (DATA_TABLE ? DATA_TABLE.getSorters() : []);
          const sorter = sorters.length ? sorters[0] : null;

          const {{sortField, sortDir}} =
            requestedSort_(sorter, LAST_HEADERS);
          const search = document.getElementById("searchBox").value.trim();

          // Tabulator 6.x: filtri remoti delle intestazioni.
          // Compatibilità con i nomi dei parametri Ajax.
          const filters = Array.isArray(params.filter)
            ? params.filter
            : Array.isArray(params.filters)
              ? params.filters
              : (DATA_TABLE ? DATA_TABLE.getFilters(true) : []);

          const response = await apiCall_("view", {{
            page, limit, search, sortField, sortDir,
            filters: JSON.stringify(filters)
          }});
          if (!response || response.ok !== true) {{
            throw new Error(response?.error || "GAS view request failed");
          }}
          if (!Number.isInteger(Number(response.totalPages)) ||
              !Number.isInteger(Number(response.totalRows))) {{
            throw new Error(djT_("app.viewer_missing_totals"));
          }}
          LAST_HEADERS = response.headers || LAST_HEADERS;
          // UAT-F31: GAS v16 returns each sorted page reversed.
          // Restore the requested order without changing pagination.
          LAST_ROWS = (response.rows || []).slice().reverse();
          const total = Number(response.totalRows);
          status.textContent = `${{total}} ${{djT_("app.viewer_total")}} ${{page}} ${{djT_("app.viewer_page_of")}} ${{Math.max(1, Number(response.totalPages))}}`;
          return {{
            last_page: Math.max(1, Number(response.totalPages)),
            last_row: total,
            data: rowsToObjects(LAST_HEADERS, LAST_ROWS)
          }};
        }},
        rowFormatter: formatEditingRow_,
        placeholder: "No records found"
      }});

      attachWidthEvents_();
      DATA_TABLE.on("rowClick", function (event, row) {{
        if (event.target.closest("a")) return;
        const record = normalizeRecord(row.getData());
        const id = String(record.id ?? "").trim();
        if (!/^[1-9][0-9]*$/.test(id)) return;
        window.parent.postMessage(
          {{ type: "DJUNGO_EDIT_RECORD", id, record }},
          window.location.origin
        );
      }});
      return;
    }}

    const search = document.getElementById("searchBox").value.trim().toLowerCase();

    if (!LAST_HEADERS.length) {{
      status.textContent = djT_("app.viewer_no_data");
      return;
    }}

    const visibleHeaders = LAST_HEADERS.filter(h => isVisibleHeader(h));

    const visibleIndexes = LAST_HEADERS
      .map((h, i) => (visibleHeaders.includes(h) ? i : -1))
      .filter(i => i >= 0);

    let rows = LAST_ROWS.slice();

    if (search) {{
      rows = rows.filter(r =>
        visibleIndexes.some(i =>
          String(r[i] ?? "").toLowerCase().includes(search)
        )
      );
    }}

    const tableData = rowsToObjects(LAST_HEADERS, rows);
    const columns = buildColumns(LAST_HEADERS);

    if (DATA_TABLE) {{
      DATA_TABLE.setColumns(columns);
      DATA_TABLE.setData(tableData);
    }} else {{
      DATA_TABLE = new Tabulator("#dataTable", {{
        data: tableData,
        columns: columns,
        layout: "fitData",
        height: "520px",
        movableColumns: true,
        pagination: "local",
        paginationSize: 25,
        paginationSizeSelector: [10, 25, 50, 100],
        rowFormatter: formatEditingRow_,
        placeholder: "No records found"
      }});
      attachWidthEvents_();
      DATA_TABLE.on("rowClick", function(event, row) {{
        if (event.target.closest("a")) return;

        const record = normalizeRecord(row.getData());
        const id = String(record.id ?? "").trim();

        if (!/^[1-9][0-9]*$/.test(id)) return;

        window.parent.postMessage(
          {{ type: "DJUNGO_EDIT_RECORD", id, record }},
          window.location.origin
        );
      }});

    }}

    status.textContent = `${{rows.length}} ${{djT_("app.viewer_loaded")}}`;
  }}


    async function load() {{
    const status = document.getElementById("status");

    try {{
      if (PREVIEW_SESSION_ID) {{
        REMOTE_PAGINATION = false;

        const resp = await apiCall_("view");

        LAST_HEADERS = resp.headers || [];
        LAST_ROWS = rowsInDefaultIdOrder_(
          LAST_HEADERS, resp.rows || []
        );

        const notice = document.getElementById("previewNotice");
        notice.hidden = false;
        notice.textContent =
          `${{djT_("app.viewer_preview_start")}} ${{LAST_ROWS.length}} ` +
          `${{djT_("app.viewer_preview_middle")}} ${{resp.totalRows}} ` +
          djT_("app.viewer_preview_end");

        renderTable();
        return;
      }}

      const limit = document.getElementById("limitBox").value || URL_LIMIT;
      const probe = REMOTE_OVERRIDE === "0"
        ? null
        : await apiCall_("view", {{ limit: 1, page: 1 }});

      const supportsRemote = Boolean(
        probe && probe.ok === true &&
        probe.totalRows != null &&
        probe.totalPages != null &&
        Number.isInteger(Number(probe.totalRows)) &&
        Number.isInteger(Number(probe.totalPages))
      );

      if (REMOTE_OVERRIDE === "1" && !supportsRemote) {{
        throw new Error(djT_("app.viewer_missing_totals"));
      }}

      REMOTE_PAGINATION =
        REMOTE_OVERRIDE !== "0" && supportsRemote;

      const resp = REMOTE_PAGINATION
        ? probe
        : await apiCall_("view", {{ limit }});

      if (REMOTE_PAGINATION) {{
        const searchLabel = document.querySelector(
          'label[for="searchBox"]'
        );
        if (searchLabel)
          searchLabel.textContent = djT_("app.viewer_search_all");

        const limitLabel = document.querySelector(
          'label[for="limitBox"]'
        );
        if (limitLabel)
          limitLabel.textContent = djT_("app.viewer_rows");
      }}

      if (!resp || resp.ok !== true) {{
        status.textContent = djT_("app.viewer_error") + ": " + (resp?.error || djT_("app.viewer_invalid_response"));
        return;
      }}

      LAST_HEADERS = resp.headers || [];
      LAST_ROWS = rowsInDefaultIdOrder_(
        LAST_HEADERS, resp.rows || []
      );

      renderTable();

    }} catch (e) {{
      status.textContent = djT_("app.viewer_error") + ": " + e.message;
    }}
  }}
  
  if (EMBEDDED_MODE) {{
  // Keep search and page-size controls visible in embedded mode.
  const topLabel = document.querySelector(".muted");
  if (topLabel) topLabel.style.display = "none";
}}

  if (REMOTE_PAGINATION) {{
    const searchLabel = document.querySelector('label[for="searchBox"]');
    if (searchLabel) searchLabel.textContent = djT_("app.viewer_search_all");
    const limitLabel = document.querySelector('label[for="limitBox"]');
    if (limitLabel) limitLabel.textContent = djT_("app.viewer_rows");
  }}
  document.getElementById("searchBox").addEventListener("input", renderTable);
  document.getElementById("limitBox").value = URL_LIMIT;
  document.getElementById("limitBox").addEventListener("change", function () {{
    if (REMOTE_PAGINATION && DATA_TABLE) {{
      DATA_TABLE.setPageSize(Number(this.value) || 50);
    }} else {{
      load();
    }}
  }});

  load();
</script>
<script>
{_f62_navigation_js()}
djF62Navigation_("viewer", APP_SLUG, null);
</script>

</body>
</html>
'''

# ============================================================
# PUBLIC API
# ============================================================

def generate_all(
    project_config: Dict[str, Any],
    fields_schema: Dict[str, Any],
    include_gas: bool = True,
) -> Dict[str, str]:
    generated = {
        "docs/index.html": generate_index_html(project_config, fields_schema),
        "docs/viewer.html": generate_viewer_html(project_config, fields_schema),
    }

    if include_gas:
        generated["codice.gs"] = generate_gas_backend(
            project_config, fields_schema
        )

    return generated