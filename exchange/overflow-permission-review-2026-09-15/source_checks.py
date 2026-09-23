"""Finite source/evidence assessment. No database or service is contacted."""
import ast
import hashlib
import json
from pathlib import Path

import psycopg

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
PACKET = "exchange/quarantine-tenant-unit-2026-09-15"
EXPECTED = {
    f"{PACKET}/README.md": "c2311f6fd99190ff43c9ffb5d882f7870f6e493e7e59bc5ae97ef5c7cf0adea1",
    f"{PACKET}/GRANT-PREREQUISITE.md": "43e254bebdf70f3d75b03c1643736626735b34e55183916151d984fd62e0826e",
    f"{PACKET}/source-manifest.json": "27262c40eecb90542fd14d60d8f95adbc4a1992a7d0c98f9b0f105db301a593b",
    f"{PACKET}/evidence-manifest.json": "190a08bb6de9bbd8e7da6b942c5842c3d82b3a01b02b2bca475298d0688dc9de",
}
SOURCES = [
    "ARCHITECTURE.md",
    "db/migrations/0001_tenants_and_rls.sql",
    "db/migrations/0002_sealed_store.sql",
    "db/migrations/0004_intake_and_cures.sql",
    "db/migrations/0008_intake_read_paths.sql",
    "db/migrations/0010_overflow_channel.sql",
    "db/migrations/0012_burst_deferral.sql",
    "db/migrations/0020_overflow_is_visible.sql",
    "db/migrations/0100_the_overflow_column_learns_the_founders_sms.sql",
    "db/migrations/0101_the_quarantine_learns_who_put_a_report_back.sql",
    "db/migrations/0116_the_role_that_rls_binds.sql",
    "packages/spine/intake/intake.py",
    "packages/spine/intake/damper.py",
    "packages/spine/intake/worker.py",
]
CAPTURES = [
    f"{PACKET}/{name}/results.json" for name in (
        "baseline01", "candidate01", "diagnostic01", "inherited-grant01",
        "hypothetical-grant01")
]


def digest(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def tree(path):
    return ast.parse((ROOT / path).read_text())


def functions(path):
    return {node.name: ast.dump(node, include_attributes=False)
            for node in tree(path).body if isinstance(node, ast.FunctionDef)}


for path, expected in EXPECTED.items():
    assert digest(path) == expected, path
manifest = json.loads((ROOT / f"{PACKET}/source-manifest.json").read_text())
selected = manifest["files"]["packages/spine/intake/damper.py"]
selected_path = selected["candidate_path"]
assert digest(selected_path) == selected["candidate_sha256"]
baseline_inputs = json.loads((ROOT / f"{PACKET}/inherited-grant01/inputs.json").read_text())
for path in SOURCES:
    if path in baseline_inputs:
        assert digest(path) == baseline_inputs[path], path
named = ("drain_overflow", "_drain_locked", "sweep_unchanneled", "window_counts")
selected_functions = functions(selected_path)
live_functions = functions("packages/spine/intake/damper.py")
equivalent = {name: selected_functions[name] == live_functions[name] for name in named}
assert all(equivalent.values())

# Resolve only the literal tuple, without importing the application or its settings.
world_node = next(node.value for node in tree(selected_path).body
                  if isinstance(node, ast.Assign)
                  and any(isinstance(t, ast.Name) and t.id == "WORLD" for t in node.targets))
known = {"psycopg": psycopg, "OSError": OSError, "MemoryError": MemoryError}
world = tuple(getattr(known[n.value.id], n.attr) if isinstance(n, ast.Attribute)
              else known[n.id] for n in world_node.elts)
classes = [psycopg.errors.InsufficientPrivilege, psycopg.errors.UndefinedColumn,
           psycopg.errors.NotNullViolation, psycopg.errors.InvalidTextRepresentation,
           psycopg.errors.SerializationFailure, psycopg.errors.DeadlockDetected]
classification = [{"exception": cls.__name__, "sqlstate": cls.sqlstate,
                   "world": issubclass(cls, world),
                   "mro": [c.__name__ for c in cls.__mro__[1:4]]} for cls in classes]
assert not classification[0]["world"] and not classification[1]["world"]

paths = list(EXPECTED) + SOURCES + CAPTURES + [selected_path,
         f"{PACKET}/inherited-grant01/inputs.json"]
result = {
    "scope": "Read-only finite source and preserved-output assessment; no new PostgreSQL execution",
    "bindings": {path: digest(path) for path in paths},
    "selected_damper_functions_equal_live": equivalent,
    "exception_hierarchy_observed_without_database": classification,
    "preserved_run_summaries": {
        path: {k: data.get(k) for k in ("run", "success", "seconds", "input_count", "owned_worker_absent")}
        for path in CAPTURES
        for data in [json.loads((ROOT / path).read_text())]
    },
    "no_source_mutation": True,
    "no_database_or_network_connection": True,
}
(OUT / "source-checks.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({"status": "PASS", "bindings": len(result["bindings"]),
                  "functions": equivalent, "exception_hierarchy": classification}, indent=2))
