"""F61 presentation preferences, independent of CRUD and persistence."""
F61_KEYS = ("inputMode", "inputRows", "helpText", "columnWidth", "wrapText")


def normalize_f61(field):
    """Return safe optional UI preferences; missing values retain legacy defaults."""
    mode = field.get("inputMode")
    rows = field.get("inputRows")
    width = field.get("columnWidth")
    help_text = field.get("helpText")
    return {
        "inputMode": "multiline" if mode == "multiline" else "singleline",
        "inputRows": rows if type(rows) is int and 2 <= rows <= 30 else 5,
        "helpText": help_text[:4000] if isinstance(help_text, str) else "",
        "columnWidth": width if type(width) is int and 60 <= width <= 1200 else None,
        "wrapText": field.get("wrapText") is True,
    }


def merge_f61(target, candidate):
    """Only copy supplied preference keys, never technical field properties."""
    values = normalize_f61(candidate)
    for key in F61_KEYS:
        if key in candidate:
            target[key] = values[key]
