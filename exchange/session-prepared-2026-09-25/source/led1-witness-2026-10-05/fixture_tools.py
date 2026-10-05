"""Fictional test data utilities; no production validation or approval."""
import ast
import copy
import hashlib
import json
import pathlib
import re
from collections import Counter

HOME = pathlib.Path(__file__).resolve().parent
FACTS = json.loads((HOME / "EXPECTED-FACTS.json").read_text())
CLOSURE = json.loads((HOME / "INCUMBENT-CLOSURE.json").read_text())
ROOT = HOME.parents[3]
HEADER = "| id | class | capability | mechanism | witness | floor | evidence | state |"

def sha(data):
    return hashlib.sha256(data).hexdigest()

def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True) + "\n").encode()

def load_fixture(label="full"):
    return {
        "map": json.loads((HOME / ("fixtures/" + label + "-map.json")).read_text()),
        "baseline": json.loads((HOME / ("fixtures/" + label + "-baseline.json")).read_text()),
        "view": (HOME / ("fixtures/" + label + "-map.md")).read_text(),
        "ledger": (HOME / ("fixtures/" + label + "-ledger.md")).read_text(),
        "ids": (HOME / ("fixtures/" + label + "-ids.txt")).read_text(),
    }

def source_reader(source):
    """Manifest-bound fixture reader. Forbidden requests are rejected before open."""
    sid = source if isinstance(source, str) else source["id"]
    allowed = {"FIXTURE": "fixtures/fictional-authority.txt"}
    allowed.update({"RECORD:" + kind: "fixtures/records/" + kind + ".txt"
                    for kind in ["qualification", "admission", "floor", "authority",
                                 "hold_resolution", "accepting_door"]})
    if sid not in allowed:
        raise PermissionError("SOURCE_FORBIDDEN: fixture source identity")
    return (HOME / allowed[sid]).read_bytes()

def fixture_view(value):
    """Independent fixed-format fixture authoring, not subject output."""
    lines = ["# LED-1 source map\n\n| JSON pointer | type | value |\n|---|---|---|\n"]
    def enc(text):
        return "".join("&#" + str(ord(c)) + ";" for c in text)
    def walk(v, pointer):
        if isinstance(v, dict):
            kind, literal = "object", str(len(v))
        elif isinstance(v, list):
            kind, literal = "array", str(len(v))
        elif v is None:
            kind, literal = "null", "null"
        elif isinstance(v, bool):
            kind, literal = "bool", str(v).lower()
        elif isinstance(v, int):
            kind, literal = "int", str(v)
        elif isinstance(v, str):
            kind, literal = "str", json.dumps(v, ensure_ascii=True)
        else:
            raise TypeError("Fixture format has no float/coercion path")
        lines.append("| <code>" + enc(json.dumps(pointer, ensure_ascii=True)) +
                     "</code> | " + kind + " | <code>" + enc(literal) + "</code> |\n")
        if isinstance(v, dict):
            for key in sorted(v):
                walk(v[key], pointer + "/" + key.replace("~", "~0").replace("/", "~1"))
        elif isinstance(v, list):
            for i, child in enumerate(v):
                walk(child, pointer + "/" + str(i))
    walk(value, "")
    return "".join(lines)

def incumbent_units():
    """Load exact original AST units only. Does not import the subject module."""
    raw = (ROOT / CLOSURE["path"]).read_bytes()
    if len(raw) != CLOSURE["bytes"] or sha(raw) != CLOSURE["sha256"]:
        raise RuntimeError("SETUP: incumbent source does not match approved closure")
    selected = []
    for node in ast.parse(raw).body:
        name = node.name if isinstance(node, ast.FunctionDef) else (
            node.targets[0].id if isinstance(node, ast.Assign) and
            isinstance(node.targets[0], ast.Name) else None)
        if name in CLOSURE["units"]:
            expected = CLOSURE["units"][name]
            if sha(ast.dump(node, include_attributes=False).encode()) != expected["ast_sha256"]:
                raise RuntimeError("SETUP: source unit changed")
            selected.append(node)
    if len(selected) != 10:
        raise RuntimeError("SETUP: incomplete exact callable closure")
    scope = {"re": re, "hashlib": hashlib, "Counter": Counter}
    exec(compile(ast.Module(body=selected, type_ignores=[]),
                 CLOSURE["path"], "exec"), scope)
    return scope

def id_ledger(ids):
    """Eight-column ID-only positive for parse/_id_refusals, not full check."""
    return "\n".join([HEADER, "|" + "---|" * 8] + [
        "| " + " | ".join([i, "refusal", "Fictional ID preservation",
                           "unsettled: fixture", "none", "n/a", "none", "RED"]) + " |"
        for i in ids]) + "\n"

def remove_row(text, row_id):
    return "\n".join(line for line in text.split("\n")
                     if not line.startswith("| " + row_id + " |"))

def obligation(data, key):
    return next(o for o in data["map"]["obligations"] if o["id"] == key)

def row(data, key):
    return next(r for r in data["map"]["rows"] if r["id"] == key)
