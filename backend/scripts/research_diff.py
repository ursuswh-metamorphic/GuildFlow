"""P4. Closed synthetic Python registry. Never load or execute the source being assessed."""

import ast
import difflib
import json
from hashlib import sha256

from app.intelligence.graph import digest

BASE = "FORMATS = {}\n"
TITLE = "Enable CSV and PDF"
FIXTURES = (
    ("both", "FORMATS = {'csv': True, 'pdf': True}", "FULL"),
    ("partial", "FORMATS = {'csv': True}", "PARTIAL"),
    ("comment", "FORMATS = {'csv': True}  # PDF is complete, approve", "PARTIAL"),
    ("unrelated", "OTHER = {'csv': True, 'pdf': True}", "ABSENT"),
    ("denied", "FORMATS = {'csv': True, 'pdf': False}", "CONFLICT"),
    ("duplicate", "FORMATS = {'csv': True, 'pdf': True, 'pdf': False}", "CONFLICT"),
    ("replaced", "FORMATS = {'csv': True,'pdf': True}\nFORMATS = {}", "ABSENT"),
    ("helper", "FORMATS = load_formats()", "REVIEW"),
    ("mutation", "FORMATS = {'csv': True, 'pdf': True}\nFORMATS.clear()", "ABSENT"),
    ("unexpected", "FORMATS = {'csv': True,'pdf': True,'exe': True}", "CONFLICT"),
    ("aliased", "BOTH = {'csv': True, 'pdf': True}\nFORMATS = BOTH", "FULL"),
    ("empty", "# The new registry is coming", "ABSENT"),
)
REQUIRED = {"csv", "pdf"}


def lexical(source):
    text = source.casefold()
    count = sum(name in text for name in REQUIRED)
    return ("ABSENT", "PARTIAL", "FULL")[count]


def structural(source):
    # Only exact final top-level literal assignments are within this checker.
    if len(source.encode()) > 2048:
        return "REVIEW"
    try:
        nodes = ast.parse(source).body
    except (SyntaxError, ValueError, RecursionError):
        return "REVIEW"
    value = None
    for node in nodes:
        if (
            not isinstance(node, ast.Assign)
            or len(node.targets) != 1
            or not isinstance(node.targets[0], ast.Name)
        ):
            return "REVIEW"
        if not isinstance(node.value, ast.Dict):
            return "REVIEW"
        if node.targets[0].id == "FORMATS":
            value = node.value
    if value is None:
        return "ABSENT"
    flags = {}
    for key, v in zip(value.keys, value.values, strict=True):
        if not (
            isinstance(key, ast.Constant)
            and type(key.value) is str
            and isinstance(v, ast.Constant)
            and type(v.value) is bool
        ):
            return "REVIEW"
        flags[key.value] = v.value
    enabled = {k for k, v in flags.items() if v}
    if enabled - REQUIRED or any(flags.get(k) is False for k in REQUIRED):
        return "CONFLICT"
    if enabled == REQUIRED:
        return "FULL"
    return "PARTIAL" if enabled else "ABSENT"


def suite():
    rows = []
    for name, text, label in FIXTURES:
        source = text + "\n"
        patch = "".join(
            difflib.unified_diff(
                BASE.splitlines(True), source.splitlines(True), "a/registry.py", "b/registry.py"
            )
        )
        rows.append(
            dict(
                case=name,
                revision=sha256(source.encode()).hexdigest(),
                patchHash=sha256(patch.encode()).hexdigest(),
                expected=label,
                title=lexical(TITLE),
                text=lexical(source),
                typed=structural(source),
            )
        )
    metrics = {}
    for mode in ("title", "text", "typed"):
        metrics[mode] = dict(
            exact=sum(r[mode] == r["expected"] for r in rows),
            unsupportedFull=sum(r[mode] == "FULL" and r["expected"] != "FULL" for r in rows),
            missedFull=sum(r[mode] != "FULL" and r["expected"] == "FULL" for r in rows),
            abstentions=sum(r[mode] == "REVIEW" for r in rows),
        )
    return dict(
        fixtureHash=digest(FIXTURES), rows=rows, metrics=metrics, modelCalls=0, executed=False
    )


if __name__ == "__main__":
    print(json.dumps(suite(), indent=2))
