"""Static extraction only: never import, compile or execute the worker.

Root must read this file before invoking it. --write creates only this packet's
three generated files; --check compares bytes and writes nothing. No SQL runs.
"""
from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path
import re
import sys

BASE = Path(__file__).resolve().parent
WORKER = BASE.parent / "candidate02" / "worker.py"
WORKER_SHA = "b53d4f3d2a52a3fd9e09238850b24da7a3ecb5b896425ef131e593be6dd825e8"
FRAGMENT = "_RATIFICATION_UNPUBLISHED_SQL"
MARKER = "-- INSERT EXTRACTED QUERY PREPARATIONS HERE"
PARAMETER = re.compile(r"%\(([a-z_]+)\)s")
SPECS = (
    ("_ratified_claims", "visibility_claims", ("tenant_id", "card_id", "ratification_literals"),
     ("uuid", "uuid", "text[]"), ("deferred", "event_id", "seq", "literal", "payload")),
    ("_route_ratified", "visibility_queue", ("tenant_id", "ratification_literals", "limit"),
     ("uuid", "text[]", "integer"), ("cards", "unclaimed", "deferred")),
)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def extract() -> tuple[bytes, dict]:
    source = WORKER.read_bytes()
    if sha(source) != WORKER_SHA:
        raise ValueError("Frozen worker binding changed")
    tree = ast.parse(source, filename=str(WORKER))
    assignments = [node for node in tree.body if isinstance(node, ast.Assign)
                   and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
                   and node.targets[0].id == FRAGMENT]
    if len(assignments) != 1 or not isinstance(assignments[0].value, ast.Constant):
        raise ValueError("Expected one literal SQL fragment")
    fragment = assignments[0].value.value
    if not isinstance(fragment, str):
        raise ValueError("SQL fragment is not text")
    functions = {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
    statements = []
    records = []
    for name, prepared, parameters, types, columns in SPECS:
        calls = [node for node in ast.walk(functions[name])
                 if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                 and isinstance(node.func.value, ast.Name) and node.func.value.id == "cur"
                 and node.func.attr == "execute"]
        if len(calls) != 1 or len(calls[0].args) != 2:
            raise ValueError("Expected exactly one parameterized query in " + name)
        expression = calls[0].args[0]
        if not isinstance(expression, ast.JoinedStr):
            raise ValueError("Expected frozen f-string SQL in " + name)
        pieces = []
        substitutions = 0
        for node in expression.values:
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                pieces.append(node.value)
            elif (isinstance(node, ast.FormattedValue) and isinstance(node.value, ast.Name)
                  and node.value.id == FRAGMENT and node.conversion == -1
                  and node.format_spec is None):
                pieces.append(fragment)
                substitutions += 1
            else:
                raise ValueError("Unapproved SQL expression in " + name)
        raw = "".join(pieces)
        if substitutions != 1 or raw.count(fragment) != 1:
            raise ValueError("Shared predicate must occur once in each query")
        argument = calls[0].args[1]
        if (not isinstance(argument, ast.Dict)
                or any(not isinstance(key, ast.Constant) for key in argument.keys)
                or {key.value for key in argument.keys} != set(parameters)):
            raise ValueError("Worker parameter names changed")
        if set(PARAMETER.findall(raw)) != set(parameters):
            raise ValueError("Unexpected SQL parameter set")
        positions = {key: "$" + str(i + 1) for i, key in enumerate(parameters)}
        positional = PARAMETER.sub(lambda match: positions[match.group(1)], raw)
        if "%" in positional or ";" in positional:
            raise ValueError("Unresolved parameter or multiple-statement SQL")
        # The subquery text is unchanged except fixed placeholder substitution
        # and insignificant outer whitespace. Only column labels and JSON shape
        # are added, so psql can capture NULL-bearing rows without ambiguity.
        wrapper = ("PREPARE " + prepared + "(" + ", ".join(types) + ") AS\n"
                   "SELECT to_jsonb(result) AS result FROM (\n" + positional.strip()
                   + "\n) AS result(" + ", ".join(columns) + ");\n")
        statements.append(wrapper)
        records.append({
            "function": name, "execute_line": calls[0].lineno,
            "execute_end_line": calls[0].end_lineno,
            "parameter_order": list(parameters), "parameter_types": list(types),
            "raw_sql": raw, "raw_sha256": sha(raw.encode()),
            "positional_sql": positional, "positional_sha256": sha(positional.encode()),
            "wrapper_sha256": sha(wrapper.encode()),
        })
    prelude = ("-- GENERATED by prepare_queries.py; no worker execution.\n"
               "-- Fixed named placeholders become typed PREPARE parameters only.\n\n"
               + "\n".join(statements)).encode()
    return prelude, {"worker_sha256": WORKER_SHA,
                     "fragment_sha256": sha(fragment.encode()), "statements": records}


def main() -> None:
    if sys.argv[1:] not in (["--write"], ["--check"]):
        raise SystemExit("Use --write or --check after full source review")
    prelude, evidence = extract()
    contracts = (BASE / "contracts.sql").read_bytes()
    if contracts.count(MARKER.encode()) != 1:
        raise ValueError("Expected one static prelude insertion marker")
    tests = contracts.replace(MARKER.encode(), prelude)
    evidence.update({
        "scope": "Static AST extraction and fixed SQL placeholder substitution only",
        "worker_imported": False, "worker_executed": False, "SQL_executed": False,
        "contracts_sha256": sha(contracts), "queries_sha256": sha(prelude),
        "tests_sha256": sha(tests), "extractor_sha256": sha(Path(__file__).read_bytes()),
    })
    generated = {
        "queries.sql": prelude,
        "tests.sql": tests,
        "EXTRACTION.json": (json.dumps(evidence, indent=2) + "\n").encode(),
    }
    for name, data in generated.items():
        path = BASE / name
        if sys.argv[1] == "--write":
            if path.exists() and path.read_bytes() != data:
                raise ValueError("Refusing to replace changed generated evidence: " + name)
            path.write_bytes(data)
        elif not path.is_file() or path.read_bytes() != data:
            raise ValueError("Generated evidence differs: " + name)
    print(json.dumps({name: sha(data) for name, data in generated.items()}, sort_keys=True))


if __name__ == "__main__":
    main()
