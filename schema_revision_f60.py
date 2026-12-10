"""F60: pure, read-only schema comparison; no registry or data writes.

This module deliberately does not decide whether a change is safe to activate.
"""

from collections import Counter
from copy import deepcopy


class InvalidSchemaRevision(ValueError):
    """The supplied states cannot be compared safely."""


def _fields(state):
    if not isinstance(state, dict) or not isinstance(state.get("fields"), list):
        raise InvalidSchemaRevision("Invalid fields list")
    fields = state["fields"]
    if any(not isinstance(f, dict) or not isinstance(f.get("name"), str)
           or not f["name"] for f in fields):
        raise InvalidSchemaRevision("Invalid field name")
    names = [f["name"] for f in fields]
    if len(set(names)) != len(names):
        raise InvalidSchemaRevision("Duplicate field names")
    return fields


def _enums(state):
    result = state.get("enums", {})
    if not isinstance(result, dict):
        raise InvalidSchemaRevision("Invalid enum mapping")
    for key, values in result.items():
        if not isinstance(key, str) or not isinstance(values, list):
            raise InvalidSchemaRevision("Invalid enum definition")
        if any(not isinstance(value, (str, int, float, bool)) for value in values):
            raise InvalidSchemaRevision("Unsupported enum choice type")
        if len(set(map(str, values))) != len(values):
            raise InvalidSchemaRevision("Duplicate enum choices")
    return result


def compare_schema_revisions(old_state, new_state):
    """Describe a potential revision; never mutate either input or persist it.

    Compatible_additive is intentionally stricter than 'can build a preview'.
    A structural change always requires explicit user approval in a later phase.
    """
    old_fields = _fields(old_state)
    new_fields = _fields(new_state)
    old_enums = _enums(old_state)
    new_enums = _enums(new_state)
    old_map = {f["name"]: f for f in old_fields}
    new_map = {f["name"]: f for f in new_fields}
    old_names = list(old_map)
    new_names = list(new_map)
    retained = [name for name in new_names if name in old_map]
    removed = [name for name in old_names if name not in new_map]
    added = [name for name in new_names if name not in old_map]
    changed = {}
    for name in retained:
        keys = set(old_map[name]) | set(new_map[name])
        # Only technical field metadata, not visual preference differences.
        technical = ("type", "computed", "locked")
        diffs = {
            key: {"before": deepcopy(old_map[name].get(key)),
                  "after": deepcopy(new_map[name].get(key))}
            for key in technical if old_map[name].get(key) != new_map[name].get(key)
        }
        if diffs:
            changed[name] = diffs
    changed_enums = {}
    for name in sorted(set(old_enums) | set(new_enums)):
        before = old_enums.get(name, [])
        after = new_enums.get(name, [])
        if before != after:
            changed_enums[name] = {"before": deepcopy(before), "after": deepcopy(after)}
    reordered = ([name for name in old_names if name in new_map]
                 != [name for name in new_names if name in old_map])
    appended_only = new_names[:len(old_names)] == old_names
    enum_append_only = all(
        name in new_enums and new_enums[name][:len(values)] == values
        for name, values in old_enums.items()
    )
    compatible_additive = (
        appended_only and not changed and enum_append_only
    )
    return {
        "old_field_count": len(old_names),
        "new_field_count": len(new_names),
        "added_fields": added,
        "removed_fields": removed,
        "retained_fields": retained,
        "reordered_fields": reordered,
        "changed_technical_fields": changed,
        "changed_enums": changed_enums,
        "compatible_additive": compatible_additive,
        "requires_explicit_approval": not compatible_additive,
    }
