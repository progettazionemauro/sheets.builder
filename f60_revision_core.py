"""F60 schema revision preparation. No I/O and no hidden registry modifications."""
from copy import deepcopy
from schema_revision_f60 import compare_schema_revisions
from generators.field_preferences_f61 import F61_KEYS, merge_f61

PREFERENCE_KEYS = ('label', 'sortType', 'displayType', 'visibleInViewer', 'visibleInForm', 'required')
TECH_KEYS = ('type', 'computed', 'locked')

def prepare_structural_revision(current, imported):
    """Return (new_state, diff), preserving compatible field preferences only.

    Previous fields absent from source are NOT carried into the new schema.
    Old constraints are NOT carried forward; the fresh source owns constraints.
    """
    diff = compare_schema_revisions(current, imported)
    if diff['compatible_additive']:
        raise ValueError('This change belongs to F58 additive evolution')
    old_project = current['project']
    fresh_project = imported['project']
    for key in ('spreadsheetId', 'sheetId'):
        if str(old_project['source'][key]) != str(fresh_project['source'].get(key)):
            raise ValueError('Spreadsheet identity cannot be changed')
    new = deepcopy(imported)
    # The existing URL/slug is stable even if the sheet title changes.
    new['project']['projectSlug'] = old_project['projectSlug']
    old_by_name = {f['name']: f for f in current['fields']}
    for field in new['fields']:
        prev = old_by_name.get(field['name'])
        if prev is None:
            continue
        # Never apply old display preferences across technical type changes.
        if any(prev.get(k) != field.get(k) for k in TECH_KEYS):
            continue
        for key in PREFERENCE_KEYS:
            if key in prev:
                field[key] = deepcopy(prev[key])
        # F61: retain prior preferences unless the reviewed proposal supplies them.
        proposal_ui = {key: field[key] for key in F61_KEYS if key in field}
        merge_f61(field, prev)
        merge_f61(field, proposal_ui)
    old_styles = current.get('enumStyles', {}) or {}
    new_styles = new.get('enumStyles', {}) or {}
    for name, options in new.get('enums', {}).items():
        old = old_styles.get(name, {}) or {}
        current_style = new_styles.get(name, {}) or {}
        matched = {option: deepcopy(old.get(option, current_style.get(option)))
                   for option in options if option in old or option in current_style}
        if matched:
            new_styles[name] = matched
    new['enumStyles'] = new_styles
    for field in new['fields']:
        if field.get('type') == 'enum' and field['name'] in new_styles:
            field['enumStyles'] = deepcopy(new_styles[field['name']])
    return new, diff
