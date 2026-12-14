"""Closed-positive isolation guard for `packages/spine/understand/` (#2025 PR-B).

Every AI decision travels through the typed layer (`contracts.py` / `runs.py` /
`pipeline.py`), never directly to the action plane (`api`, `notify`, `console`,
`escalation`, `retention`, `holds`, `intake`, routing mutations, or arbitrary SQL).

Enforces closed-positive allowlists across `packages/spine/understand/`:
  1. Exact file inventory (no unreviewed `.py`, symlinks, subdirs, or stray files).
  2. Exact per-file import allowlist (top-level & nested, relative-resolved,
     wildcard-banned, symbol-pinned external `packages.spine.*` & `psycopg`,
     strictly attribute-pinned & non-aliasable `os`, `socket`, and `http.client`).
  3. Ban on dynamic-escape / metaprogramming / frame-introspection primitives,
     with pinned literal-only `getattr` and `object.__setattr__` sites.
  4. Closed-positive DB-access and SQL write-table/column/literal allowlists
     (scope-accurate static AST + runtime recording-cursor proof, zero PostgreSQL).
  5. Typed-contract surface verification on `contracts.py` and `pipeline.py`.
  6. Red-first mutant self-tests proving every guard fails loudly.

Fictional data only (`@example.edu`, runtime-built non-dialable phone shapes).
"""
from __future__ import annotations

import ast
from collections import Counter
import contextlib
from datetime import datetime, timezone
import importlib
import inspect
import json
import pathlib
import re
import tempfile
import types
import unittest
import uuid

from pydantic import BaseModel, ValidationError
from psycopg import pq

from packages.spine.understand import (
    contracts, health_store, pipeline, prompts, router, runs, spend, taxonomy,
)

UNDERSTAND_DIR = pathlib.Path(__file__).resolve().parents[1] / "understand"
UNDERSTAND_PACKAGE = "packages.spine.understand"

# ── 1. Closed-positive file inventory ─────────────────────────────────────────
EXPECTED_UNDERSTAND_FILES: frozenset[str] = frozenset({
    "__init__.py", "client.py", "contracts.py", "health_store.py",
    "pipeline.py", "prompts.py", "provider.py", "replay.py",
    "router.py", "runs.py", "spend.py", "taxonomy.py",
})

# ── 2. Closed-positive per-file import allowlists ─────────────────────────────
ALLOWED_IMPORTS_BY_FILE: dict[str, frozenset[str]] = {
    "__init__.py": frozenset(),
    "client.py": frozenset({
        "__future__", "collections", "http.client", "json", "math",
        "socket", "threading", "time",
    }),
    "contracts.py": frozenset({"__future__", "pydantic", "typing"}),
    "health_store.py": frozenset({
        "__future__", "psycopg.types.json",
        "packages.spine.understand.pipeline", "packages.spine.understand.router",
    }),
    "pipeline.py": frozenset({
        "__future__", "contextlib", "copy", "dataclasses", "json",
        "threading", "time", "typing", "psycopg",
        "packages.spine.pii", "packages.spine.route.apply",
        "packages.spine.statespec.model", "packages.spine.tenancy",
        "packages.spine.understand.client", "packages.spine.understand.contracts",
        "packages.spine.understand.prompts", "packages.spine.understand.provider",
        "packages.spine.understand.runs", "packages.spine.understand.spend",
        "packages.spine.understand.taxonomy",
    }),
    "prompts.py": frozenset({
        "__future__", "json", "packages.spine.reasons", "packages.spine.tenancy",
        "packages.spine.understand.runs", "packages.spine.understand.taxonomy",
    }),
    "provider.py": frozenset({
        "__future__", "json", "typing",
        "packages.spine.understand.client", "packages.spine.understand.contracts",
        "packages.spine.understand.runs",
    }),
    "replay.py": frozenset({
        "__future__", "json", "pathlib",
        "packages.spine.understand.pipeline", "packages.spine.understand.runs",
    }),
    "router.py": frozenset({
        "__future__", "collections", "decimal", "math", "os", "typing",
        "packages.spine.understand.client", "packages.spine.understand.provider",
    }),
    "runs.py": frozenset({
        "__future__", "hashlib", "json", "pydantic", "typing", "uuid",
        "packages.spine.store.envelope", "packages.spine.tenancy",
        "packages.spine.understand.contracts",
    }),
    "spend.py": frozenset({"__future__", "datetime"}),
    "taxonomy.py": frozenset({"__future__"}),
}

ALLOWED_EXTERNAL_SYMBOLS_BY_FILE: dict[str, dict[str, frozenset[str]]] = {
    "health_store.py": {"psycopg.types.json": frozenset({"Json"})},
    "pipeline.py": {
        "psycopg": frozenset({"pq"}),
        "packages.spine.pii": frozenset({"addresses_a_person", "assert_no_person_data"}),
        "packages.spine.route.apply": frozenset({"_intake_distress_engaged"}),
        "packages.spine.statespec.model": frozenset({"Base", "Overlay", "TERMINALS"}),
        "packages.spine.tenancy": frozenset({"_canonical"}),
    },
    "prompts.py": {
        "packages.spine.reasons": frozenset({"SQL_INVISIBLE_CHARS_REGEX", "has_visible_character"}),
        "packages.spine.tenancy": frozenset({"session_tenant"}),
    },
    "runs.py": {
        "packages.spine.store.envelope": frozenset({"_lock_slice", "content_commitment", "ensure_envelope"}),
        "packages.spine.tenancy": frozenset({"assert_session_tenant"}),
    },
}

RESTRICTED_MODULE_ATTRS: dict[str, dict[str, frozenset[str]]] = {
    "router.py": {"os": frozenset({"environ"})},
    "client.py": {
        "socket": frozenset({"SHUT_RDWR"}),
        "http.client": frozenset({"HTTPConnection", "HTTPSConnection", "HTTPException", "IncompleteRead"}),
    },
    "pipeline.py": {"pq": frozenset({"TransactionStatus"})},
}
ALLOWED_MODULE_FROM_IMPORTS: frozenset[tuple[str, str, str]] = frozenset({
    ("pipeline.py", "psycopg", "pq"),
})
ALLOWED_BARE_SUBMODULE_ATTRS: frozenset[tuple[str, str, str]] = frozenset({
    ("client.py", "http", "client"),
})

FORBIDDEN_IMPORT_PREFIXES: frozenset[str] = frozenset({
    "packages.spine.api", "packages.spine.notify", "packages.spine.console",
    "packages.spine.escalation", "packages.spine.retention", "packages.spine.holds",
    "packages.spine.intake", "packages.spine.worker", "packages.spine.protect",
    "packages.spine.walk", "fastapi", "starlette", "twilio", "importlib",
    "subprocess", "ctypes", "pickle", "marshal", "runpy", "builtins", "shutil",
    "code", "codeop", "pty", "sys", "urllib", "requests", "httpx", "aiohttp",
    "multiprocessing", "inspect", "types", "gc", "pkgutil", "zipimport",
})

BANNED_REEXPORT_NAMES: frozenset[str] = frozenset({
    "os", "_os", "sys", "_sys", "io", "_io", "socket", "http", "subprocess",
    "importlib", "builtins", "bltns", "shutil", "_shutil", "ctypes",
    "psycopg", "_get_command_stdout", "operator", "inspect", "types", "pq",
    "attrgetter",
})

# ── 3. Closed-positive dynamic-escape / metaprogramming pins ──────────────────
BANNED_NAMES: frozenset[str] = frozenset({
    "eval", "exec", "compile", "__import__", "globals", "locals", "vars",
    "breakpoint", "setattr", "delattr", "import_module", "open", "builtins",
    "__builtins__", "__loader__", "__spec__", "sys",
})
BANNED_ATTRS: frozenset[str] = frozenset({
    "__builtins__", "__subclasses__", "__base__", "__bases__", "__mro__", "mro",
    "__globals__", "__code__", "__dict__", "__loader__", "__spec__",
    "__import__", "__class__", "__getattribute__", "__delattr__", "__closure__",
    "__func__", "__self__", "__module__", "__qualname__", "__traceback__",
    "tb_frame", "f_builtins", "f_globals", "f_locals", "gi_frame", "cr_frame",
    "ag_frame", "eval", "exec", "compile", "import_module", "modules", "open",
    "setattr", "delattr", "write_text", "write_bytes", "unlink", "rmdir",
    "mkdir", "rename", "attrgetter",
})
ALLOWED_GETATTR_CALLS: dict[str, dict[str, int]] = {
    "contracts.py": {"__pydantic_private__": 1, "person_implicating": 1},
    "pipeline.py": {"drafted_question": 3, "emergency_like": 1, "urgency": 1},
    "prompts.py": {"abstained": 1},
    "runs.py": {"confidence": 1},
}
ALLOWED_OBJECT_SETATTR_COUNTS: dict[str, int] = {"contracts.py": 2}

# ── 4. Closed-positive DB-access & SQL write-table allowlists ─────────────────
DB_READ_ONLY_FILES: frozenset[str] = frozenset({"prompts.py", "router.py", "spend.py", "taxonomy.py"})
ALLOWED_SQL_WRITES_BY_FILE: dict[str, frozenset[tuple[str, str]]] = {
    "health_store.py": frozenset({("INSERT", "spine.provider_health"), ("UPDATE", "spine.provider_health")}),
    "runs.py": frozenset({
        ("INSERT", "spine.ai_runs"), ("INSERT", "spine.ai_prose"), ("INSERT", "spine.event_staging"),
    }),
    "pipeline.py": frozenset({("INSERT", "spine.event_staging"), ("UPDATE", "spine.cards")}),
}
DB_ALLOWED_FILES: frozenset[str] = DB_READ_ONLY_FILES | frozenset(ALLOWED_SQL_WRITES_BY_FILE)
ALLOWED_UNDERSTAND_WRITE_TABLES: frozenset[str] = frozenset(
    table for pairs in ALLOWED_SQL_WRITES_BY_FILE.values() for _verb, table in pairs
)
ALLOWED_CARD_UPDATE_COLUMNS: frozenset[str] = frozenset({"base", "overlay"})
ALLOWED_EVENT_STAGING_LITERALS: frozenset[str] = frozenset({
    "understand.step_completed", "understand.abstained",
    "understand.card_landed", "understand.pipeline_completed", "understand.pipeline_degraded",
})
FORBIDDEN_WRITE_TABLES: frozenset[str] = frozenset({
    "spine.reports", "spine.notices", "spine.notifications", "spine.notice_approvals",
    "spine.notice_deliveries", "spine.escalation_tasks", "spine.emergency_handoffs",
    "spine.operators", "spine.holds", "spine.quarantine", "spine.send_policy",
    "spine.send_freeze_episodes", "spine.dek_registry", "spine.routing_decisions",
    "spine.audiences", "spine.ai_model_routing", "spine.ai_model_prices",
    "spine.releases", "spine.taxonomy_leaves", "graph.nodes", "graph.releases",
})

# ── Reusable closed-positive audit helpers ────────────────────────────────────

_RAW_OPAQUE_SQL = re.compile(r"(?<![a-zA-Z0-9_])[eE]'|(?<![a-zA-Z0-9_])[uU]&['\"]|\$[^$\s]*\$|/\*")
_SQL_TOKEN = re.compile(r"'(?:[^']|'')*'|--[^\n]*|/\*.*?\*/", re.DOTALL)
_SQL_COMMENT_ONLY = re.compile(r"'(?:[^']|'')*'|(--[^\n]*|/\*.*?\*/)", re.DOTALL)
_SQL_WS = re.compile(r"\s+")
_IDENT_PART = r'(?:"(?:[^"]|"")+"|`[^`]+`|[a-zA-Z_][a-zA-Z0-9_]*)'
_IDENT = rf"({_IDENT_PART}(?:\s*\.\s*{_IDENT_PART})*)"
_OPT_STAR = r"(?:\s*\*)?"
_OPT_ALIAS = rf"(?:\s+(?:AS\s+)?{_IDENT_PART})?"
_WRITE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("INSERT", re.compile(r"\bINSERT\s+INTO\s+" + _IDENT, re.IGNORECASE)),
    ("UPDATE", re.compile(r"\bUPDATE\s+(?:ONLY\s+)?" + _IDENT + _OPT_STAR + _OPT_ALIAS + r"\s+SET\b", re.IGNORECASE)),
    ("DELETE", re.compile(r"\bDELETE\s+FROM\s+(?:ONLY\s+)?" + _IDENT + _OPT_STAR, re.IGNORECASE)),
    ("TRUNCATE", re.compile(r"\bTRUNCATE\s+(?:TABLE\s+)?(?:ONLY\s+)?" + _IDENT + _OPT_STAR, re.IGNORECASE)),
    ("MERGE", re.compile(r"\bMERGE\s+INTO\s+" + _IDENT, re.IGNORECASE)),
    ("COPY", re.compile(r"\bCOPY\s+" + _IDENT, re.IGNORECASE)),
    ("ALTER", re.compile(r"\bALTER\s+\w+\s+(?:IF\s+EXISTS\s+)?" + _IDENT, re.IGNORECASE)),
    ("DROP", re.compile(r"\bDROP\s+\w+\s+(?:IF\s+EXISTS\s+)?" + _IDENT, re.IGNORECASE)),
    ("CREATE", re.compile(
        r"\bCREATE\s+(?:TEMP(?:ORARY)?\s+|UNLOGGED\s+|OR\s+REPLACE\s+)?\w+\s+(?:IF\s+NOT\s+EXISTS\s+)?" + _IDENT,
        re.IGNORECASE,
    )),
    ("SELECT_INTO", re.compile(
        r"\bSELECT\b[^;]*?\bINTO\s+(?:TEMP(?:ORARY)?\s+|UNLOGGED\s+)?(?:TABLE\s+)?" + _IDENT,
        re.IGNORECASE,
    )),
    ("CALL", re.compile(r"\bCALL\s+" + _IDENT, re.IGNORECASE)),
)
_UPDATE_SET_HEAD = re.compile(
    r"\bUPDATE\s+(?:ONLY\s+)?" + _IDENT + _OPT_STAR + _OPT_ALIAS + r"\s+SET\s+",
    re.IGNORECASE,
)
_SET_TERMINATOR = re.compile(r"(?:WHERE|FROM|RETURNING)\b", re.IGNORECASE)
_SET_SINGLE_LHS = re.compile(rf"^({_IDENT_PART})(?:\s*(?:\[[^\]]*\]|\.\s*{_IDENT_PART}))*$")
_IDENT_PART_RE = re.compile(_IDENT_PART)
_INSERT_HEAD_RE = re.compile(r"\bINSERT\s+INTO\s+" + _IDENT, re.IGNORECASE)
_SQL_STRING_LIT = re.compile(r"^'((?:[^']|'')*)'$", re.DOTALL)
_NAMED_PARAM_RE = re.compile(r"^%\(([^)]+)\)[stb]$")
_POS_PARAM_RE = re.compile(r"'(?:[^']|'')*'|%%|(%(?!\()[stb])")
_BAD_PERCENT_RE = re.compile(r"'(?:[^']|'')*'|%%|%(?:\([^)]+\))?[stb]|(%)")
_CASE_KW_RE = re.compile(r"CASE\b", re.IGNORECASE)
_END_KW_RE = re.compile(r"END\b", re.IGNORECASE)
_DISTINCT_BEFORE_FROM_RE = re.compile(r"\bDISTINCT\s+$", re.IGNORECASE)
_OPAQUE_SQL = re.compile(
    r"(?:^|;)\s*(?:DO\b|EXECUTE\b|SET\s+(?:LOCAL\s+|SESSION\s+)?\w+|RESET\b|DISCARD\b|"
    r"COPY\s*\(|GRANT\b|REVOKE\b|PREPARE\b|DEALLOCATE\b|NOTIFY\b|LISTEN\b|LOCK\b)"
    r"|\b(?:set_config|pg_notify)\s*\(",
    re.IGNORECASE,
)
_BANNED_DB_ESCAPE_ATTRS = frozenset({
    "stream", "copy", "callproc", "send_query", "prepare", "pipeline",
    "pgconn", "PGconn", "connectdb", "connect_start", "exec_", "exec_params",
    "exec_prepared", "send_query_params", "send_prepare", "send_query_prepared",
})
_EXEC_ATTRS = frozenset({"execute", "executemany"})


def _resolve_import_from(relpath: str, node: ast.ImportFrom) -> str:
    pkg_parts = UNDERSTAND_PACKAGE.split(".") + relpath.split("/")[:-1]
    if node.level == 0:
        return node.module or ""
    up = node.level - 1
    if up > len(pkg_parts):
        return f"<escapes-package:{'.' * node.level}{node.module or ''}>"
    base = pkg_parts[: len(pkg_parts) - up]
    return ".".join(base + node.module.split(".")) if node.module else ".".join(base)


def _attr_chain(node: ast.AST) -> list[str] | None:
    parts: list[str] = []
    cur: ast.AST = node
    while isinstance(cur, ast.Attribute):
        parts.append(cur.attr)
        cur = cur.value
    return [cur.id, *reversed(parts)] if isinstance(cur, ast.Name) else None


def _is_pinned_external(mod: str) -> bool:
    return (
        (mod.startswith("packages.spine.") and not mod.startswith(UNDERSTAND_PACKAGE + "."))
        or mod == "psycopg" or mod.startswith("psycopg.")
    )


def audit_file_inventory(root: pathlib.Path) -> list[str]:
    violations: list[str] = []
    py_files: set[str] = set()
    for entry in sorted(root.rglob("*")):
        rel = entry.relative_to(root).as_posix()
        if entry.is_symlink():
            violations.append(f"symlink forbidden in understand/: {rel}")
        elif "__pycache__" in entry.relative_to(root).parts:
            if entry.is_dir() and rel != "__pycache__":
                violations.append(f"unexpected subdirectory inside __pycache__: {rel}")
            elif entry.is_file():
                if not entry.name.endswith(".pyc"):
                    violations.append(f"unexpected file inside __pycache__: {rel}")
                elif entry.name.split(".")[0] + ".py" not in EXPECTED_UNDERSTAND_FILES:
                    violations.append(f"orphan .pyc inside __pycache__: {rel}")
        elif entry.is_dir():
            violations.append(f"unexpected subdirectory in understand/: {rel}")
        elif entry.suffix == ".py":
            py_files.add(rel)
        else:
            violations.append(f"unexpected non-.py file in understand/: {rel}")
    for label, diff in (("unexpected", py_files - EXPECTED_UNDERSTAND_FILES), ("missing expected", EXPECTED_UNDERSTAND_FILES - py_files)):
        if diff:
            violations.append(f"{label} .py file(s) in understand/: {sorted(diff)}")
    return violations


def audit_imports(relpath: str, source: str) -> list[str]:
    if relpath not in ALLOWED_IMPORTS_BY_FILE:
        return [f"{relpath}: not in ALLOWED_IMPORTS_BY_FILE"]
    violations: list[str] = []
    allowed_mods = ALLOWED_IMPORTS_BY_FILE[relpath]
    allowed_ext_syms = ALLOWED_EXTERNAL_SYMBOLS_BY_FILE.get(relpath, {})
    restricted = RESTRICTED_MODULE_ATTRS.get(relpath, {})
    tree = ast.parse(source, filename=relpath)

    imported_modules: dict[str, types.ModuleType] = {}

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                mod = alias.name
                if mod not in allowed_mods:
                    violations.append(f"{relpath}:{node.lineno}: disallowed import {mod!r}")
                else:
                    importlib.import_module(mod)
                    local_name = alias.asname or mod.split(".")[0]
                    target_mod = mod if alias.asname else local_name
                    imported_modules[local_name] = importlib.import_module(target_mod)
                if mod in restricted and alias.asname is not None:
                    violations.append(f"{relpath}:{node.lineno}: aliasing restricted module {mod!r} forbidden")
                if _is_pinned_external(mod):
                    violations.append(f"{relpath}:{node.lineno}: bare import {mod!r}; use symbol-pinned `from`")
        elif isinstance(node, ast.ImportFrom):
            resolved = _resolve_import_from(relpath, node)
            if resolved in restricted:
                violations.append(f"{relpath}:{node.lineno}: `from {resolved}` forbidden for restricted module")
            if resolved not in allowed_mods:
                violations.append(f"{relpath}:{node.lineno}: disallowed `from {resolved} import ...`")
            is_ext = _is_pinned_external(resolved)
            mod_obj = importlib.import_module(resolved) if resolved in allowed_mods and resolved != "__future__" else None
            for alias in node.names:
                if alias.name == "*":
                    violations.append(f"{relpath}:{node.lineno}: wildcard import from {resolved!r} forbidden")
                    continue
                is_pinned_mod = (relpath, resolved, alias.name) in ALLOWED_MODULE_FROM_IMPORTS
                if is_pinned_mod:
                    if alias.asname is not None:
                        violations.append(
                            f"{relpath}:{node.lineno}: aliasing pinned module import {alias.name!r} forbidden"
                        )
                    continue
                if alias.name in BANNED_REEXPORT_NAMES:
                    violations.append(
                        f"{relpath}:{node.lineno}: disallowed module re-export {alias.name!r} from {resolved!r}"
                    )
                if is_ext and alias.name not in allowed_ext_syms.get(resolved, frozenset()):
                    violations.append(f"{relpath}:{node.lineno}: disallowed symbol {alias.name!r} from {resolved!r}")
                if mod_obj is not None and isinstance(getattr(mod_obj, alias.name, None), types.ModuleType):
                    violations.append(
                        f"{relpath}:{node.lineno}: disallowed transitive ModuleType import {alias.name!r} from {resolved!r}"
                    )
        elif isinstance(node, ast.Attribute) and node.attr in BANNED_REEXPORT_NAMES:
            violations.append(f"{relpath}:{node.lineno}: disallowed module re-export attribute .{node.attr}")

    if imported_modules:
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in imported_modules:
                if (relpath, node.value.id, node.attr) in ALLOWED_BARE_SUBMODULE_ATTRS:
                    continue
                if isinstance(getattr(imported_modules[node.value.id], node.attr, None), types.ModuleType):
                    violations.append(
                        f"{relpath}:{node.lineno}: disallowed transitive ModuleType attribute {node.value.id}.{node.attr}"
                    )

    if restricted:
        parents = {child: parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}
        roots = {mod.split(".")[0]: (mod.split("."), attrs) for mod, attrs in restricted.items()}
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Name) and node.id in roots):
                continue
            mod_parts, allowed_attrs = roots[node.id]
            cur: ast.AST = node
            ok = True
            for part in mod_parts[1:]:
                p = parents.get(cur)
                if isinstance(p, ast.Attribute) and p.value is cur and p.attr == part:
                    cur = p
                else:
                    ok = False
                    break
            p = parents.get(cur) if ok else None
            if not (isinstance(p, ast.Attribute) and p.value is cur and p.attr in allowed_attrs):
                got = f".{p.attr}" if isinstance(p, ast.Attribute) and p.value is cur else " (bare/aliased ref)"
                violations.append(f"{relpath}:{node.lineno}: disallowed restricted-module use {'.'.join(mod_parts)}{got}")
            elif relpath == "router.py" and mod_parts == ["os"] and p.attr == "environ":
                gp = parents.get(p)
                ggp = parents.get(gp) if gp is not None else None
                if not (
                    isinstance(gp, ast.Attribute) and gp.value is p and gp.attr == "get"
                    and isinstance(ggp, ast.Call) and ggp.func is gp
                ):
                    violations.append(f"{relpath}:{node.lineno}: os.environ must only be used via os.environ.get(...)")
    return violations


def audit_dynamic_escapes(relpath: str, source: str) -> list[str]:
    violations: list[str] = []
    tree = ast.parse(source, filename=relpath)
    getattr_counts: Counter[str] = Counter()
    obj_setattr_count = 0
    called_getattrs = {
        n.func for n in ast.walk(tree)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "getattr"
    }
    parents = {child: parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}
    valid_type_refs: set[ast.AST] = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "type":
            if len(n.args) == 1 and not isinstance(n.args[0], ast.Starred) and not n.keywords:
                gp = parents.get(n)
                if isinstance(gp, ast.Compare) or (
                    isinstance(gp, ast.Attribute) and gp.value is n and gp.attr in {"__name__", "model_fields"}
                ):
                    valid_type_refs.add(n.func)
        elif isinstance(n, ast.Subscript) and isinstance(n.value, ast.Name) and n.value.id == "type":
            valid_type_refs.add(n.value)

    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            if node.id in BANNED_NAMES:
                violations.append(f"{relpath}:{node.lineno}: banned identifier {node.id!r}")
            elif node.id == "getattr" and node not in called_getattrs:
                violations.append(f"{relpath}:{node.lineno}: bare reference to getattr forbidden")
            elif node.id == "type" and node not in valid_type_refs:
                violations.append(f"{relpath}:{node.lineno}: disallowed dynamic/multi-arg/bare type() usage")
        elif isinstance(node, ast.Attribute):
            if node.attr in BANNED_ATTRS:
                violations.append(f"{relpath}:{node.lineno}: banned attribute .{node.attr}")
            elif node.attr == "__setattr__":
                if _attr_chain(node) == ["object", "__setattr__"]:
                    obj_setattr_count += 1
                else:
                    violations.append(f"{relpath}:{node.lineno}: disallowed .__setattr__")
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "getattr":
            if (
                not any(isinstance(a, ast.Starred) for a in node.args) and not node.keywords
                and len(node.args) >= 2 and isinstance(node.args[1], ast.Constant)
                and isinstance(node.args[1].value, str)
            ):
                getattr_counts[node.args[1].value] += 1
            else:
                violations.append(f"{relpath}:{node.lineno}: dynamic getattr() with non-literal attribute")

    allowed_getattrs = ALLOWED_GETATTR_CALLS.get(relpath, {})
    for attr, count in sorted(getattr_counts.items()):
        if count > allowed_getattrs.get(attr, 0):
            violations.append(f"{relpath}: getattr(..., {attr!r}) count {count} > pinned {allowed_getattrs.get(attr, 0)}")
    if obj_setattr_count > ALLOWED_OBJECT_SETATTR_COUNTS.get(relpath, 0):
        violations.append(f"{relpath}: object.__setattr__ count {obj_setattr_count} exceeds pinned limit")
    return violations


def _trim_ws(text: str) -> str:
    return re.sub(r"^\s+|\s+$", "", text)


def _norm_ident_part(part: str) -> str:
    part = _trim_ws(part)
    if len(part) >= 2 and part[0] == '"' and part[-1] == '"':
        return part[1:-1].replace('""', '"').lower()
    if len(part) >= 2 and part[0] == "`" and part[-1] == "`":
        return part[1:-1].lower()
    return part.lower()


def _norm_ident(raw: str) -> str:
    return ".".join(_norm_ident_part(m.group(0)) for m in _IDENT_PART_RE.finditer(raw))


def _scan_update_set_cols(norm: str) -> tuple[dict[str, set[str]], list[str]]:
    update_cols: dict[str, set[str]] = {}
    errors: list[str] = []
    for m in _UPDATE_SET_HEAD.finditer(norm):
        table = _norm_ident(m.group(1))
        pos = m.end()
        depth = 0
        case_depth = 0
        seg_start = pos
        segments: list[str] = []
        i = pos
        n = len(norm)
        while i < n:
            ch = norm[i]
            if ch == "(":
                depth += 1
            elif ch == ")":
                if depth == 0:
                    break
                depth -= 1
            elif depth == 0:
                at_word = i == pos or not (norm[i - 1].isalnum() or norm[i - 1] == "_")
                if at_word and _CASE_KW_RE.match(norm, i):
                    case_depth += 1
                    i += 4
                    continue
                if at_word and case_depth > 0 and _END_KW_RE.match(norm, i):
                    case_depth -= 1
                    i += 3
                    continue
                if ch == ";":
                    break
                if case_depth == 0:
                    if ch == ",":
                        segments.append(norm[seg_start:i])
                        seg_start = i + 1
                    elif at_word:
                        term = _SET_TERMINATOR.match(norm, i)
                        if term:
                            if term.group(0).upper() == "FROM" and _DISTINCT_BEFORE_FROM_RE.search(norm[pos:i]):
                                i += 4
                                continue
                            break
            i += 1
        segments.append(norm[seg_start:i])
        cols: set[str] = set()
        for raw_seg in segments:
            seg = _trim_ws(raw_seg)
            if not seg:
                errors.append(f"empty SET assignment on {table}")
                continue
            eq_pos = -1
            d = 0
            for idx, c in enumerate(seg):
                if c == "(":
                    d += 1
                elif c == ")":
                    d = max(0, d - 1)
                elif c == "=" and d == 0:
                    prev_c = seg[idx - 1] if idx > 0 else ""
                    next_c = seg[idx + 1] if idx + 1 < len(seg) else ""
                    if prev_c not in ("!", "<", ">") and next_c not in ("=", ">"):
                        eq_pos = idx
                        break
            if eq_pos < 0:
                errors.append(f"unparseable SET assignment on {table}: {seg!r}")
                continue
            lhs = _trim_ws(seg[:eq_pos])
            if lhs.startswith("(") and lhs.endswith(")"):
                inner = lhs[1:-1]
                if "(" in inner or ")" in inner:
                    errors.append(f"unparseable parenthesized SET target on {table}: {lhs!r}")
                    continue
                parts = [_trim_ws(p) for p in inner.split(",")]
                if not parts or any(not re.fullmatch(_IDENT_PART, p) for p in parts):
                    errors.append(f"unparseable parenthesized SET target on {table}: {lhs!r}")
                    continue
                cols.update(_norm_ident_part(p) for p in parts)
            else:
                m_lhs = _SET_SINGLE_LHS.fullmatch(lhs)
                if not m_lhs:
                    errors.append(f"unparseable SET target on {table}: {lhs!r}")
                    continue
                cols.add(_norm_ident_part(m_lhs.group(1)))
        update_cols.setdefault(table, set()).update(cols)
    return update_cols, errors


def _read_balanced_parens(text: str, open_idx: int) -> int:
    """Return index of matching ')' for '(' at open_idx (quote-aware), or -1."""
    if open_idx >= len(text) or text[open_idx] != "(":
        return -1
    depth = 0
    i = open_idx
    n = len(text)
    while i < n:
        ch = text[i]
        if ch == "'":
            i += 1
            while i < n:
                if text[i] == "'":
                    if i + 1 < n and text[i + 1] == "'":
                        i += 2
                        continue
                    break
                i += 1
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return -1


def _split_top_level_sql(text: str, base_offset: int) -> list[tuple[str, int]]:
    """Split comma-separated SQL expressions at depth 0 (quote-aware), with start offsets."""
    items: list[tuple[str, int]] = []
    depth = 0
    seg_start = 0
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch == "'":
            i += 1
            while i < n:
                if text[i] == "'":
                    if i + 1 < n and text[i + 1] == "'":
                        i += 2
                        continue
                    break
                i += 1
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        elif ch == "," and depth == 0:
            items.append((text[seg_start:i], base_offset + seg_start))
            seg_start = i + 1
        i += 1
    items.append((text[seg_start:], base_offset + seg_start))
    return items


def _parse_event_staging_inserts(sql_text: str) -> tuple[list[tuple[str, object]], list[str]]:
    """Parse every INSERT INTO spine.event_staging and locate each row's `literal` value."""
    no_comments = _SQL_COMMENT_ONLY.sub(lambda m: m.group(0) if m.group(1) is None else " ", sql_text)
    entries: list[tuple[str, object]] = []
    errors: list[str] = []
    for m in _INSERT_HEAD_RE.finditer(no_comments):
        if _norm_ident(m.group(1)) != "spine.event_staging":
            continue
        pos = m.end()
        while pos < len(no_comments) and no_comments[pos].isspace():
            pos += 1
        col_close = _read_balanced_parens(no_comments, pos)
        if col_close < 0:
            errors.append("INSERT INTO spine.event_staging must declare an explicit column list")
            continue
        col_items = [_trim_ws(c) for c, _ in _split_top_level_sql(no_comments[pos + 1 : col_close], pos + 1)]
        if not col_items or any(not re.fullmatch(_IDENT_PART, c) for c in col_items):
            errors.append("INSERT INTO spine.event_staging has unparseable column list")
            continue
        cols = [_norm_ident_part(c) for c in col_items]
        if "literal" not in cols:
            errors.append("INSERT INTO spine.event_staging missing `literal` column")
            continue
        lit_col_idx = cols.index("literal")

        vals_match = re.match(r"\s*VALUES\s*", no_comments[col_close + 1 :], re.IGNORECASE)
        if not vals_match:
            errors.append("INSERT INTO spine.event_staging must use VALUES (...)")
            continue
        cur = col_close + 1 + vals_match.end()
        found_row = False
        while cur < len(no_comments):
            row_close = _read_balanced_parens(no_comments, cur)
            if row_close < 0:
                errors.append("INSERT INTO spine.event_staging has unparseable VALUES tuple")
                break
            found_row = True
            val_items = _split_top_level_sql(no_comments[cur + 1 : row_close], cur + 1)
            if len(val_items) != len(cols):
                errors.append("INSERT INTO spine.event_staging VALUES length does not match column list")
                break
            if any(bm.group(1) for bm in _BAD_PERCENT_RE.finditer(no_comments[cur + 1 : row_close])):
                errors.append("INSERT INTO spine.event_staging contains unsupported % placeholder specifier")
                break
            raw_lit, lit_offset = val_items[lit_col_idx]
            lit_expr = _trim_ws(raw_lit)
            m_str = _SQL_STRING_LIT.fullmatch(lit_expr)
            m_named = _NAMED_PARAM_RE.fullmatch(lit_expr)
            if m_str:
                entries.append(("inline", m_str.group(1).replace("''", "'")))
            elif lit_expr in {"%s", "%t", "%b"}:
                if any(bm.group(1) for bm in _BAD_PERCENT_RE.finditer(no_comments[:lit_offset])):
                    errors.append("INSERT INTO spine.event_staging has unsupported % placeholder before literal")
                    break
                param_idx = sum(1 for pm in _POS_PARAM_RE.finditer(no_comments[:lit_offset]) if pm.group(1))
                entries.append(("pos_param", param_idx))
            elif m_named:
                entries.append(("named_param", m_named.group(1)))
            else:
                errors.append(f"INSERT INTO spine.event_staging uses disallowed literal expression {lit_expr!r}")
            nxt = row_close + 1
            while nxt < len(no_comments) and no_comments[nxt].isspace():
                nxt += 1
            if nxt < len(no_comments) and no_comments[nxt] == ",":
                cur = nxt + 1
                while cur < len(no_comments) and no_comments[cur].isspace():
                    cur += 1
                continue
            break
        if not found_row and not errors:
            errors.append("INSERT INTO spine.event_staging missing VALUES row")
    return entries, errors


def _extract_sql_writes(sql_text: str) -> tuple[list[tuple[str, str]], dict[str, set[str]], list[str]]:
    opaque_cmds = [m.group(0) for m in _RAW_OPAQUE_SQL.finditer(sql_text)]
    cleaned = _SQL_TOKEN.sub(lambda m: " '' " if m.group(0).startswith("'") else " ", sql_text)
    norm = _SQL_WS.sub(" ", cleaned)
    writes = [(verb, _norm_ident(m.group(1))) for verb, pat in _WRITE_PATTERNS for m in pat.finditer(norm)]
    update_cols, set_errors = _scan_update_set_cols(norm)
    opaque_cmds.extend(m.group(0) for m in _OPAQUE_SQL.finditer(norm))
    opaque_cmds.extend(set_errors)
    return writes, update_cols, opaque_cmds


def _scope_bindings(scope_node: ast.AST, excluded: set[str]) -> tuple[set[str], dict[str, str]]:
    bound: set[str] = set()
    str_assigns: dict[str, list[str | None]] = {}

    def _mark(name: str, val: str | None) -> None:
        bound.add(name)
        str_assigns.setdefault(name, []).append(val)

    def _walk(node: ast.AST) -> None:
        if node is not scope_node and isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            if hasattr(node, "name"):
                _mark(node.name, None)
            return
        if isinstance(node, ast.Assign):
            val = node.value.value if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str) else None
            for tgt in node.targets:
                if isinstance(tgt, ast.Name):
                    _mark(tgt.id, val)
                else:
                    _walk(tgt)
            _walk(node.value)
            return
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            val = node.value.value if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str) else None
            _mark(node.target.id, val)
            if node.value is not None:
                _walk(node.value)
            return
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                _mark(alias.asname or alias.name.split(".")[0], None)
            return
        if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
            _mark(node.id, None)
        elif isinstance(node, ast.ExceptHandler) and node.name:
            _mark(node.name, None)
        elif isinstance(node, (ast.MatchAs, ast.MatchStar)) and node.name:
            _mark(node.name, None)
        elif isinstance(node, ast.MatchMapping) and node.rest:
            _mark(node.rest, None)
        for child in ast.iter_child_nodes(node):
            _walk(child)

    _walk(scope_node)
    consts = {k: v[0] for k, v in str_assigns.items() if k not in excluded and len(v) == 1 and v[0] is not None}
    return bound, consts


def _resolve_static_sql(expr: ast.AST, consts: dict[str, str]) -> str | None:
    if isinstance(expr, ast.Constant) and isinstance(expr.value, str):
        return expr.value
    if isinstance(expr, ast.Name) and expr.id in consts:
        return consts[expr.id]
    if isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.Add):
        left, right = _resolve_static_sql(expr.left, consts), _resolve_static_sql(expr.right, consts)
        return (left + right) if left is not None and right is not None else None
    return None


def _check_sql_writes(
    relpath: str, where: str, sql_text: str, static_params_node: ast.AST | None = None,
) -> list[str]:
    violations: list[str] = []
    allowed = ALLOWED_SQL_WRITES_BY_FILE.get(relpath, frozenset())
    writes, update_cols, opaque_cmds = _extract_sql_writes(sql_text)
    violations.extend(f"{where}: disallowed SQL command {cmd!r}" for cmd in opaque_cmds)
    for verb, table in writes:
        if (verb, table) not in allowed:
            violations.append(f"{where}: disallowed SQL write ({verb}, {table!r})")
        if verb == "UPDATE" and table == "spine.cards":
            cols = update_cols.get("spine.cards", set())
            bad_cols = sorted(cols - ALLOWED_CARD_UPDATE_COLUMNS)
            if not cols or bad_cols:
                violations.append(f"{where}: UPDATE spine.cards sets unpermitted column(s) {bad_cols or '<none>'}")
    if ("INSERT", "spine.event_staging") in writes:
        entries, errs = _parse_event_staging_inserts(sql_text)
        violations.extend(f"{where}: {err}" for err in errs)
        for kind, ref in entries:
            if kind == "inline" and ref not in ALLOWED_EVENT_STAGING_LITERALS:
                violations.append(f"{where}: disallowed inline event_staging literal {ref!r}")
            elif (
                kind == "pos_param" and isinstance(ref, int)
                and isinstance(static_params_node, (ast.Tuple, ast.List))
                and ref < len(static_params_node.elts)
            ):
                elt = static_params_node.elts[ref]
                if isinstance(elt, ast.Constant) and isinstance(elt.value, str) and elt.value not in ALLOWED_EVENT_STAGING_LITERALS:
                    violations.append(f"{where}: disallowed static event_staging literal param {elt.value!r}")
    return violations


def audit_db_and_sql(relpath: str, source: str) -> list[str]:
    violations: list[str] = []
    tree = ast.parse(source, filename=relpath)
    is_db_file = relpath in DB_ALLOWED_FILES
    called_exec = {
        n.func for n in ast.walk(tree)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in _EXEC_ATTRS
    }
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute):
            if node.attr in _BANNED_DB_ESCAPE_ATTRS:
                violations.append(f"{relpath}:{node.lineno}: disallowed DB method .{node.attr}")
            if node.attr in _EXEC_ATTRS and node not in called_exec:
                violations.append(f"{relpath}:{node.lineno}: bare/aliased .{node.attr} forbidden")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if node.func.attr == "connect" and relpath != "client.py":
                violations.append(f"{relpath}:{node.lineno}: opening connections (.connect) forbidden")
            if not is_db_file and node.func.attr in (_EXEC_ATTRS | {"cursor", "transaction"}):
                violations.append(f"{relpath}:{node.lineno}: non-DB file calls .{node.func.attr}()")
        if not is_db_file and isinstance(node, ast.Name) and node.id == "psycopg":
            violations.append(f"{relpath}:{node.lineno}: non-DB file references psycopg")
    if not is_db_file:
        return violations

    mutated_cross = {name for n in ast.walk(tree) if isinstance(n, (ast.Global, ast.Nonlocal)) for name in n.names}
    _, module_consts = _scope_bindings(tree, mutated_cross)

    def _pop_args(consts: dict[str, str], args: ast.arguments) -> None:
        for arg in (*args.posonlyargs, *args.args, *args.kwonlyargs):
            consts.pop(arg.arg, None)
        for extra_arg in (args.vararg, args.kwarg):
            if extra_arg:
                consts.pop(extra_arg.arg, None)

    def _visit(node: ast.AST, scope_consts: dict[str, str], enclosing_consts: dict[str, str]) -> None:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for d in (*node.decorator_list, *node.args.defaults, *(x for x in node.args.kw_defaults if x is not None)):
                _visit(d, scope_consts, enclosing_consts)
            for a in (*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs, node.args.vararg, node.args.kwarg):
                if a is not None and a.annotation is not None:
                    _visit(a.annotation, scope_consts, enclosing_consts)
            if node.returns is not None:
                _visit(node.returns, scope_consts, enclosing_consts)
            bound, inner_consts = _scope_bindings(node, mutated_cross)
            local_consts = {k: v for k, v in enclosing_consts.items() if k not in bound}
            _pop_args(local_consts, node.args)
            local_consts.update(inner_consts)
            for stmt in node.body:
                _visit(stmt, local_consts, local_consts)
            return
        if isinstance(node, ast.Lambda):
            for d in (*node.args.defaults, *(x for x in node.args.kw_defaults if x is not None)):
                _visit(d, scope_consts, enclosing_consts)
            local_consts = dict(enclosing_consts)
            _pop_args(local_consts, node.args)
            _visit(node.body, local_consts, local_consts)
            return
        if isinstance(node, ast.ClassDef):
            for child in (*node.decorator_list, *node.bases, *node.keywords):
                _visit(child, scope_consts, enclosing_consts)
            bound, inner_consts = _scope_bindings(node, mutated_cross)
            class_consts = {k: v for k, v in scope_consts.items() if k not in bound}
            class_consts.update(inner_consts)
            for stmt in node.body:
                _visit(stmt, class_consts, enclosing_consts)
            return
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in _EXEC_ATTRS:
            sql_text = _resolve_static_sql(node.args[0], scope_consts) if node.args else None
            params_node = node.args[1] if len(node.args) >= 2 else None
            if sql_text is None:
                violations.append(f"{relpath}:{node.lineno}: unanalyzable dynamic SQL in .{node.func.attr}()")
            else:
                violations.extend(_check_sql_writes(relpath, f"{relpath}:{node.lineno}", sql_text, params_node))
        for child in ast.iter_child_nodes(node):
            _visit(child, scope_consts, enclosing_consts)

    _visit(tree, module_consts, module_consts)
    return violations


def _check_recorded_event_staging_literals(where: str, sql_text: str, params) -> list[str]:
    violations: list[str] = []
    entries, errs = _parse_event_staging_inserts(sql_text)
    violations.extend(f"{where}: {err}" for err in errs)
    for kind, ref in entries:
        if kind == "inline":
            if ref not in ALLOWED_EVENT_STAGING_LITERALS:
                violations.append(f"{where}: disallowed event_staging literal {ref!r}")
        elif kind == "pos_param" and isinstance(ref, int):
            lit = params[ref] if isinstance(params, (tuple, list)) and ref < len(params) else None
            if lit not in ALLOWED_EVENT_STAGING_LITERALS:
                violations.append(f"{where}: disallowed event_staging literal {lit!r} at param[{ref}]")
        elif kind == "named_param" and isinstance(ref, str):
            lit = params.get(ref) if isinstance(params, dict) else None
            if lit not in ALLOWED_EVENT_STAGING_LITERALS:
                violations.append(f"{where}: disallowed event_staging literal {lit!r} at param[{ref!r}]")
    return violations


def audit_recorded_sql(relpath: str, statements: list[tuple[str, object]]) -> list[str]:
    violations: list[str] = []
    for idx, (sql_text, params) in enumerate(statements):
        where = f"{relpath}#exec[{idx}]"
        violations.extend(_check_sql_writes(relpath, where, sql_text))
        writes, _cols, _cmds = _extract_sql_writes(sql_text)
        if ("INSERT", "spine.event_staging") in writes:
            violations.extend(_check_recorded_event_staging_literals(where, sql_text, params))
    return violations


# ── Lightweight zero-DB recording cursor/connection ───────────────────────────


class _RecordingCursor:
    def __init__(self, log: list[tuple[str, tuple]], responder):
        self._log, self._responder = log, responder
        self._one, self._all, self.rowcount = None, [], 1

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def fetchone(self):
        return self._one

    def fetchall(self):
        return list(self._all)

    def execute(self, sql_text: str, params=()):
        recorded = dict(params) if isinstance(params, dict) else (tuple(params) if params is not None else ())
        self._log.append((sql_text, recorded))
        res = self._responder(sql_text, recorded)
        self._one, self._all, self.rowcount = res.get("one"), res.get("all", []), res.get("rowcount", 1)


class _RecordingConn:
    autocommit = True
    info = type("_ConnInfo", (), {"transaction_status": pq.TransactionStatus.IDLE})()

    def __init__(self, responder):
        self.log: list[tuple[str, tuple]] = []
        self._responder = responder

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def cursor(self):
        return _RecordingCursor(self.log, self._responder)

    @contextlib.contextmanager
    def transaction(self):
        yield


_PIPELINE_RULES: tuple[tuple[str, dict], ...] = (
    ("pg_try_advisory_lock", {"one": (True,)}),
    ("SELECT overlay FROM spine.cards", {"one": ("none",)}),
    ("SELECT base,overlay FROM spine.cards", {"one": ("understanding", "none")}),
    ("SELECT base FROM spine.cards", {"one": ("triage_review",)}),
    ("spine.releases", {"one": (1,)}),
    ("spine.taxonomy_leaves", {"all": [("elevator.stuck", True), ("unknown", False)]}),
    ("graph.releases", {"one": ("meridian-ridge-graph/v0",)}),
    ("graph.nodes", {"all": [("asset-elev-aspen-3", "Aspen elevator 3")]}),
    ("spine.send_policy", {"one": None}),
    ("spine.reports", {"one": None, "all": []}),
)


def _pipeline_responder(sql_text: str, _params: tuple):
    if "INSERT INTO spine.ai_runs" in sql_text:
        return {"one": (uuid.uuid4(),)}
    for needle, reply in _PIPELINE_RULES:
        if needle in sql_text:
            return reply
    return {"one": (False,), "rowcount": 1}


def _valid_step_answers() -> dict[str, dict]:
    return {
        "u1": {
            "rationale": "Aspen Hall elevator is stopped with a waiting rider.",
            "confidence": 0.95, "campus_relevant": True, "emergency_like": False,
            "category_hint": "elevator stopped", "person_implicating": False,
        },
        "u2": {"rationale": "Matches elevator stuck leaf.", "confidence": 0.92, "leaf": "elevator.stuck"},
        "u3": {
            "rationale": "Matches Aspen elevator 3 on campus list.", "confidence": 0.90,
            "graph_release_ref": "meridian-ridge-graph/v0",
            "candidates": [{"entity_ref": "asset-elev-aspen-3", "rank": 1, "score": 0.95}],
            "no_match": False,
        },
        "u4": {
            "rationale": "Rider waiting safely; elevated urgency.", "confidence": 0.88,
            "urgency": "elevated", "safety_adjacent": True, "person_implicating": False,
        },
        "u5": {"rationale": "No open duplicate candidates shown.", "confidence": 0.90, "candidates": []},
        "u6": {
            "rationale": "Useful to confirm duration.", "confidence": 0.85,
            "missing": ["duration"], "drafted_question": "How long has the elevator been stopped?",
        },
        "u7": {
            "rationale": "Draft work-order packet for stopped lift.", "confidence": 0.90,
            "issue_description": "East elevator in Aspen Hall is stopped.",
            "location_or_asset": "Aspen Hall east elevator", "submitted_proof": [],
            "source_and_timestamp": "member_web 2026-08-20T12:00:00Z",
            "responsible_team": None, "priority": None, "duplicate_links": [],
            "missing_information": ["duration"], "affected": ["people using the third floor"],
            "recommended_first_action": "Inspect east elevator car and controller.",
            "policy_flags": [], "proof_trail_from_intake": ["report:1"],
        },
        "u8": {
            "rationale": "Impacts Aspen elevator 3 riders.", "confidence": 0.85,
            "affected_entities": ["asset-elev-aspen-3"],
            "suggested_recipient_groups": ["people using Aspen Hall upper floors"],
        },
    }


# ── Test Suite ────────────────────────────────────────────────────────────────


class TestUnderstandFileAndImportIsolation(unittest.TestCase):
    """Closed-positive file inventory, imports, and dynamic-escape bans."""

    def test_file_inventory_is_closed_positive(self):
        self.assertEqual(audit_file_inventory(UNDERSTAND_DIR), [])

    def test_allowlist_meta_invariants(self):
        self.assertEqual(set(ALLOWED_IMPORTS_BY_FILE), EXPECTED_UNDERSTAND_FILES)
        for relpath, mods in ALLOWED_IMPORTS_BY_FILE.items():
            for mod in mods:
                for forbidden in FORBIDDEN_IMPORT_PREFIXES:
                    self.assertFalse(mod == forbidden or mod.startswith(forbidden + "."), f"{relpath}: {mod!r}")
                if mod == "packages.spine.route" or mod.startswith("packages.spine.route."):
                    self.assertEqual((relpath, mod), ("pipeline.py", "packages.spine.route.apply"))
                    self.assertEqual(
                        ALLOWED_EXTERNAL_SYMBOLS_BY_FILE["pipeline.py"][mod],
                        frozenset({"_intake_distress_engaged"}),
                    )
        self.assertEqual({f for f, m in ALLOWED_IMPORTS_BY_FILE.items() if "os" in m}, {"router.py"})
        self.assertEqual({f for f, m in ALLOWED_IMPORTS_BY_FILE.items() if "socket" in m}, {"client.py"})
        self.assertEqual({f for f, m in ALLOWED_IMPORTS_BY_FILE.items() if "http.client" in m}, {"client.py"})

    def test_every_understand_file_obeys_import_allowlist(self):
        self.assertEqual([
            v for rel in sorted(EXPECTED_UNDERSTAND_FILES)
            for v in audit_imports(rel, (UNDERSTAND_DIR / rel).read_text(encoding="utf-8"))
        ], [])

    def test_every_understand_file_has_zero_dynamic_escapes(self):
        self.assertEqual([
            v for rel in sorted(EXPECTED_UNDERSTAND_FILES)
            for v in audit_dynamic_escapes(rel, (UNDERSTAND_DIR / rel).read_text(encoding="utf-8"))
        ], [])


class TestUnderstandDbAndSqlIsolation(unittest.TestCase):
    """Static + runtime recording-cursor proof of DB write-table isolation."""

    def test_sql_write_allowlist_meta_invariants(self):
        self.assertTrue(DB_ALLOWED_FILES.issubset(EXPECTED_UNDERSTAND_FILES))
        self.assertEqual(DB_READ_ONLY_FILES & set(ALLOWED_SQL_WRITES_BY_FILE), set())
        self.assertEqual(ALLOWED_UNDERSTAND_WRITE_TABLES & FORBIDDEN_WRITE_TABLES, set())
        for relpath, pairs in ALLOWED_SQL_WRITES_BY_FILE.items():
            for verb, table in pairs:
                self.assertNotIn(table, FORBIDDEN_WRITE_TABLES, f"{relpath} writes {table}")
                self.assertIn(verb, {"INSERT", "UPDATE"})

    def test_every_understand_file_obeys_static_db_and_sql_allowlist(self):
        self.assertEqual([
            v for rel in sorted(EXPECTED_UNDERSTAND_FILES)
            for v in audit_db_and_sql(rel, (UNDERSTAND_DIR / rel).read_text(encoding="utf-8"))
        ], [])

    def test_runtime_recording_cursor_health_store(self):
        state = {"outcomes": []}

        def responder(sql_text: str, params: tuple):
            if "SELECT outcomes FROM spine.provider_health" in sql_text:
                return {"one": (list(state["outcomes"]),)}
            if "UPDATE spine.provider_health SET outcomes =" in sql_text:
                state["outcomes"] = list(params[0].obj)
            elif "SELECT opened_at IS NOT NULL" in sql_text:
                return {"one": (True,)}
            elif "SELECT opened_at IS NULL" in sql_text:
                return {"one": (False, True, False)}
            return {}

        conn = _RecordingConn(responder)
        health = health_store.DbProviderHealth(lambda: conn, provider="anthropic")
        for _ in range(4):
            health.record(False, 25000)
        self.assertTrue(health.is_open)
        self.assertEqual(health.admit(), (True, True))
        health.release_probe()
        self.assertEqual(audit_recorded_sql("health_store.py", conn.log), [])
        observed = {w for s, _ in conn.log for w in _extract_sql_writes(s)[0]}
        self.assertEqual(observed, ALLOWED_SQL_WRITES_BY_FILE["health_store.py"])

    def test_runtime_recording_cursor_runs_record_step(self):
        tenant_id, card_id, report_id = str(uuid.uuid4()), str(uuid.uuid4()), str(uuid.uuid4())
        run_id, dek_id = uuid.uuid4(), uuid.uuid4()

        def responder(sql_text: str, _params: tuple):
            if "spine.current_tenant()" in sql_text:
                return {"one": (tenant_id,)}
            if "FROM spine.reports" in sql_text:
                return {"all": [(card_id, "member-01")]}
            if "FROM spine.dek_registry" in sql_text and "FOR SHARE" in sql_text:
                return {"all": [(None,)]}
            if "FROM spine.dek_registry" in sql_text:
                return {"one": (dek_id, b"\x01" * 32, None)}
            if "INSERT INTO spine.ai_runs" in sql_text:
                return {"one": (run_id,)}
            return {}

        conn = _RecordingConn(responder)
        got_id, out = runs.record_step(
            conn, tenant_id=tenant_id, card_id=card_id, step="u1",
            model_id="fictional-model", model_version="v1",
            prompt=runs.Prompt(system="stand", user="aspen elevator stopped"),
            input_refs=[runs.report_ref(report_id)], response=_valid_step_answers()["u1"],
        )
        self.assertEqual(got_id, str(run_id))
        self.assertIsInstance(out, contracts.U1Relevance)
        self.assertEqual(audit_recorded_sql("runs.py", conn.log), [])
        ai_runs_execs = [p for s, p in conn.log if "INSERT INTO spine.ai_runs" in s]
        self.assertEqual(len(ai_runs_execs), 1)
        sealed_body = json.loads(ai_runs_execs[0][7])
        self.assertNotIn("rationale", sealed_body)
        self.assertIn("rationale", sealed_body["_prose_withheld"])

    def test_runtime_recording_cursor_readonly_modules_never_write(self):
        tenant_id, card_id = str(uuid.uuid4()), str(uuid.uuid4())
        now = datetime(2026, 8, 20, 12, 0, tzinfo=timezone.utc)
        ro_rules = (
            ("spine.current_tenant()", {"one": (tenant_id,)}),
            ("spine.send_policy", {"one": ("200.0", "3.0", "15.0")}),
            ("spine.ai_runs", {"one": (12.5,)}),
            ("spine.ai_model_routing", {"one": ("anthropic", "fictional-model", "v1")}),
            ("spine.ai_model_prices", {"one": (3.0, 0.3, 15.0)}),
            ("spine.reports", {"all": [(now, "member_web", "authenticated_member", "Aspen lift stopped")]}),
        )

        def responder(sql_text: str, params: tuple):
            for needle, reply in ro_rules:
                if needle in sql_text:
                    return reply
            return _pipeline_responder(sql_text, params)

        for relpath, fn in (
            ("spend.py", lambda c: spend.spend_ceiling_reached(c, tenant_id=tenant_id, now=now)),
            ("router.py", lambda c: (router.route_in_force(c, "u1"), router.price_in_force(c, "anthropic", "fictional-model"))),
            ("taxonomy.py", lambda c: taxonomy.load_release(c, "issue-taxonomy/v0")),
            ("prompts.py", lambda c: prompts.prompts_for(
                c, card_id, "u3", {}, taxonomy_release="issue-taxonomy/v0", graph_release="meridian-ridge-graph/v0",
            )),
        ):
            with self.subTest(module=relpath):
                conn = _RecordingConn(responder)
                fn(conn)
                self.assertTrue(conn.log)
                self.assertEqual(audit_recorded_sql(relpath, conn.log), [])

    def test_runtime_recording_cursor_full_pipeline_and_lifecycle_writes(self):
        tenant_id, card_id = str(uuid.uuid4()), str(uuid.uuid4())
        answers = _valid_step_answers()

        conn = _RecordingConn(_pipeline_responder)
        result = pipeline.run_pipeline(
            conn, tenant_id=tenant_id, card_id=card_id,
            call=lambda s, _p, on_prog: (on_prog(), answers[s])[1],
            prompts={s: runs.Prompt("sys", f"step {s} report") for s in contracts.STEPS},
            input_refs=["report:1"], model_for=lambda _s: ("fictional-model", "v1"),
            taxonomy_release="issue-taxonomy/v0",
        )
        self.assertEqual(result["route"], "continue")
        self.assertEqual(set(result["claims"]), set(contracts.STEPS))
        for step, claim in result["claims"].items():
            self.assertIsInstance(claim, (contracts.Abstained, contracts.CLAIM_TYPES[step]))

        lifecycle_conn = _RecordingConn(_pipeline_responder)
        pipeline._land_the_card(lifecycle_conn, tenant_id, card_id, 4.5)
        self.assertTrue(pipeline._engage_native_refusal(lifecycle_conn, tenant_id, card_id))
        self.assertEqual(audit_recorded_sql("pipeline.py", lifecycle_conn.log), [])
        self.assertTrue(any(_extract_sql_writes(s)[0] for s, _ in lifecycle_conn.log))

        combined_allowed = ALLOWED_SQL_WRITES_BY_FILE["pipeline.py"] | ALLOWED_SQL_WRITES_BY_FILE["runs.py"]
        observed_writes: set[tuple[str, str]] = set()
        for idx, (sql_text, params) in enumerate(conn.log):
            writes, update_cols, opaque_cmds = _extract_sql_writes(sql_text)
            self.assertEqual(opaque_cmds, [], f"exec[{idx}]: {opaque_cmds}")
            for verb, table in writes:
                observed_writes.add((verb, table))
                self.assertIn((verb, table), combined_allowed, f"exec[{idx}]: {(verb, table)}")
                if verb == "UPDATE" and table == "spine.cards":
                    self.assertTrue(update_cols["spine.cards"].issubset(ALLOWED_CARD_UPDATE_COLUMNS))
                if (verb, table) == ("INSERT", "spine.event_staging"):
                    self.assertEqual(_check_recorded_event_staging_literals(f"exec[{idx}]", sql_text, params), [])
        self.assertIn(("INSERT", "spine.ai_runs"), observed_writes)
        self.assertIn(("INSERT", "spine.event_staging"), observed_writes)


class TestUnderstandTypedContractSurface(unittest.TestCase):
    """Verify contracts.py and pipeline.py enforce strict typed boundaries."""

    def test_all_contract_models_forbid_extras_and_are_frozen(self):
        self.assertEqual(contracts.STEPS, ("u1", "u2", "u3", "u4", "u5", "u6", "u7", "u8"))
        self.assertEqual(set(contracts.CLAIM_TYPES), set(contracts.STEPS))
        for model in (contracts.Abstained, contracts.EntityCandidate, contracts.DuplicateCandidate, *contracts.CLAIM_TYPES.values()):
            with self.subTest(model=model.__name__):
                self.assertTrue(issubclass(model, BaseModel))
                self.assertEqual(model.model_config.get("extra"), "forbid")
                self.assertIs(model.model_config.get("frozen"), True)

    def test_parse_response_rejects_extra_keys_and_unpermitted_abstentions(self):
        leaves = {"elevator.stuck": True, "unknown": False}
        for step, payload in _valid_step_answers().items():
            smuggled = {**payload, "recipients": ["j.okonkwo@example.edu"]}
            with self.subTest(step=step):
                with self.assertRaises(ValidationError):
                    contracts.CLAIM_TYPES[step].model_validate(smuggled)
                parsed = runs.parse_response(step, smuggled, leaves=leaves)
                self.assertIsInstance(parsed, contracts.Abstained)
                self.assertEqual(parsed.cause, "invalid_output")
        for bad_decline in (
            {"abstained": True, "cause": "refusal"},
            {"abstained": True, "cause": "breaker_open"},
            {"abstained": True, "cause": "low_confidence", "failure_kind": "spoofed"},
        ):
            parsed = runs.parse_response("u1", bad_decline)
            self.assertIsInstance(parsed, contracts.Abstained)
            self.assertEqual(parsed.cause, "invalid_output")

    def test_u7_struck_fields_and_u8_person_addressing_are_refused(self):
        u7_base = _valid_step_answers()["u7"]
        for field_name in ("responsible_team", "priority"):
            with self.assertRaises(ValidationError):
                contracts.U7PacketDraft.model_validate({**u7_base, field_name: "facilities"})
        u8_base = _valid_step_answers()["u8"]
        for person_like in ("j.okonkwo@example.edu", "+1-" + "555-" + "0142"):
            parsed = runs.parse_response("u8", {**u8_base, "suggested_recipient_groups": [person_like]})
            self.assertIsInstance(parsed, contracts.Abstained)
            self.assertEqual((parsed.cause, parsed.failure_kind), ("invalid_output", "recipient_list_in_a_claim"))

    def test_pipeline_signature_and_smuggled_u8_degrades_to_triage_review(self):
        sig = inspect.signature(pipeline.run_pipeline)
        for param in ("conn", "tenant_id", "card_id", "call", "prompts", "input_refs", "model_for", "taxonomy_release"):
            self.assertIn(param, sig.parameters)
        answers = _valid_step_answers()
        answers["u8"] = {**answers["u8"], "recipients": ["j.okonkwo@example.edu"]}
        conn = _RecordingConn(_pipeline_responder)
        result = pipeline.run_pipeline(
            conn, tenant_id=str(uuid.uuid4()), card_id=str(uuid.uuid4()),
            call=lambda s, _p, on_prog: (on_prog(), answers[s])[1],
            prompts={s: runs.Prompt("sys", f"step {s}") for s in contracts.STEPS},
            input_refs=["report:1"], model_for=lambda _s: ("fictional-model", "v1"),
            taxonomy_release="issue-taxonomy/v0",
        )
        self.assertEqual(result["route"], "triage_review")
        self.assertIsInstance(result["claims"]["u8"], contracts.Abstained)
        self.assertEqual(result["claims"]["u8"].cause, "invalid_output")


class TestUnderstandIsolationGuardSelfTests(unittest.TestCase):
    """Red-first mutant self-tests proving every single guard fails loudly."""

    def test_mutant_unexpected_files_and_subdirs_fail_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            for name in EXPECTED_UNDERSTAND_FILES:
                (root / name).write_text("", encoding="utf-8")
            self.assertEqual(audit_file_inventory(root), [])
            (root / "rogue.py").write_text("x = 1\n", encoding="utf-8")
            self.assertTrue(audit_file_inventory(root))
            (root / "rogue.py").unlink()
            (root / "sneaky").mkdir()
            (root / "sneaky" / "backdoor.py").write_text("x = 1\n", encoding="utf-8")
            self.assertTrue(audit_file_inventory(root))
            (root / "sneaky" / "backdoor.py").unlink()
            (root / "sneaky").rmdir()
            (root / "__pycache__").mkdir()
            (root / "__pycache__" / "rogue.cpython-312.pyc").write_bytes(b"\x00")
            self.assertTrue(audit_file_inventory(root))

    def test_mutant_disallowed_and_nested_imports_fail(self):
        for relpath, src in (
            ("contracts.py", "import packages.spine.notify\n"),
            ("contracts.py", "from packages.spine.api import app\n"),
            ("contracts.py", "def f():\n    import importlib\n"),
            ("contracts.py", "def f():\n    from ..notify import compose\n"),
            ("pipeline.py", "from packages.spine.route.apply import route_card\n"),
            ("pipeline.py", "from psycopg import connect\n"),
            ("contracts.py", "from packages.spine.understand.contracts import *\n"),
            ("router.py", "import os\nos.system('true')\n"),
            ("router.py", "import os as o\no.environ.get('X')\n"),
            ("router.py", "import os\no = os\no.system('true')\n"),
            ("router.py", "import os\nos.environ['X'] = 'Y'\n"),
            ("router.py", "import os\nos.environ.setdefault('X', 'Y')\n"),
            ("router.py", "import os\ng = os.environ.get\n"),
            ("client.py", "import socket\nsocket.socket()\n"),
            ("client.py", "import socket\ns = socket\ns.socket()\n"),
            ("client.py", "import http.client\nh = http.client\n"),
            ("health_store.py", "from packages.spine.understand.router import os\n"),
            ("health_store.py", "from packages.spine.understand import router\nrouter.os.system('true')\n"),
            ("replay.py", "from pathlib import os\n"),
            ("replay.py", "import pathlib\npathlib.os.system('true')\n"),
            ("pipeline.py", "import threading\nthreading._os.system('true')\n"),
            ("pipeline.py", "from dataclasses import sys\n"),
            ("pipeline.py", "import copy\ncopy.types\n"),
            ("pipeline.py", "from contextlib import sys\n"),
            ("pipeline.py", "from psycopg import pq\npq.PGconn.connect(b'')\n"),
            ("pipeline.py", "from psycopg import pq as p\np.PGconn.connect(b'')\n"),
            ("pipeline.py", "import json\njson.codecs\n"),
        ):
            with self.subTest(relpath=relpath, src=src):
                self.assertTrue(audit_imports(relpath, src), f"mutant escaped: {src!r}")

    def test_mutant_dynamic_escapes_fail(self):
        for relpath, src in (
            ("contracts.py", "__import__('os')\n"),
            ("contracts.py", "eval('1 + 1')\n"),
            ("contracts.py", "exec('x = 1')\n"),
            ("contracts.py", "compile('1', '<m>', 'eval')\n"),
            ("contracts.py", "sys.modules['os']\n"),
            ("contracts.py", "def f(o, k):\n    return getattr(o, k)\n"),
            ("contracts.py", "def f(a):\n    return getattr(*a, 'abstained')\n"),
            ("contracts.py", "def f(o):\n    return getattr(o, '__globals__')\n"),
            ("contracts.py", "object.__subclasses__()\n"),
            ("contracts.py", "object.mro()\n"),
            ("contracts.py", "type('Evil', (object,), {})\n"),
            ("contracts.py", "type(object)('Evil', (object,), {})\n"),
            ("contracts.py", "def f():\n    T = type(object)\n    return T\n"),
            ("contracts.py", "def f():\n    t = type\n    return t\n"),
            ("contracts.py", "def f(e):\n    return e.__traceback__.tb_frame.f_builtins\n"),
            ("contracts.py", "def f(x):\n    return x.__dict__\n"),
            ("contracts.py", "setattr(object, 'x', 1)\n"),
            ("contracts.py", "open('/tmp/x', 'w')\n"),
        ):
            with self.subTest(src=src):
                self.assertTrue(audit_dynamic_escapes(relpath, src), f"mutant escaped: {src!r}")

    def test_mutant_db_and_sql_violations_fail(self):
        for relpath, src in (
            ("contracts.py", "def f(cur):\n    cur.execute('SELECT 1')\n"),
            ("provider.py", "def f(conn):\n    return conn.cursor()\n"),
            ("runs.py", "def f(pg):\n    return pg.connect('dsn')\n"),
            ("runs.py", "def f(cur):\n    ex = cur.execute\n    ex('INSERT INTO spine.cards VALUES (1)')\n"),
            ("runs.py", "def f(cur):\n    cur.stream('DELETE FROM spine.reports')\n"),
            ("runs.py", "def f(conn):\n    conn.pgconn.exec_(b'DELETE FROM spine.reports')\n"),
            ("runs.py", "def f(pq_mod):\n    pq_mod.PGconn.connectdb(b'')\n"),
            ("runs.py", "def f(pg):\n    pg.exec_params(b'DELETE FROM spine.reports', [])\n"),
            ("runs.py", "def f(pg):\n    pg.send_query_params(b'DELETE FROM spine.reports', [])\n"),
            ("runs.py", "SQL = 'SELECT 1'\ndef f(cur, q):\n    SQL = q\n    cur.execute(SQL)\n"),
            ("runs.py", "SQL = 'SELECT 1'\ndef g(q):\n    global SQL\n    SQL = q\ndef f(cur):\n    cur.execute(SQL)\n"),
            ("runs.py", "SQL = 'SELECT 1'\nf = lambda cur, SQL: cur.execute(SQL)\n"),
            ("runs.py", "def f(cur, q):\n    return lambda x=cur.execute(q): x\n"),
            ("runs.py", "def outer(cur, SQL):\n    def inner(x=cur.execute(SQL)):\n        SQL = 'SELECT 1'\n        return x\n    return inner\n"),
            ("runs.py", "def outer(cur, SQL):\n    @cur.execute(SQL)\n    def inner():\n        SQL = 'SELECT 1'\n"),
            ("runs.py", "SQL = 'SELECT 1'\ndef f(cur, q):\n    class C:\n        SQL = q\n        cur.execute(SQL)\n"),
            ("runs.py", "SQL = 'SELECT 1'\ndef f(cur, q):\n    match q:\n        case SQL:\n            cur.execute(SQL)\n"),
            ("runs.py", "def f(cur, obj):\n    cur.execute(obj.SQL('SELECT 1'))\n"),
            ("spend.py", "def f(cur):\n    cur.execute('INSERT INTO spine.ai_runs VALUES (1)')\n"),
            ("prompts.py", "def f(cur):\n    cur.execute(\"UPDATE spine.cards SET base = 'triage_review'\")\n"),
            ("runs.py", "def f(cur):\n    cur.execute('INSERT INTO spine.cards (card_id) VALUES (%s)', (1,))\n"),
            ("runs.py", "def f(cur):\n    cur.execute('UPDATE spine.event_staging SET literal = %s', ('x',))\n"),
            ("runs.py", "def f(cur):\n    cur.execute(\"INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, 'notify.send_approved', %s)\")\n"),
            ("runs.py", "def f(cur, t, c, p):\n    cur.execute('INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)', (t, c, 'notify.send_approved', p))\n"),
            ("runs.py", "def f(cur, t, c, p):\n    cur.execute('INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%t, %b, %s, %s)', ('understand.card_landed', c, 'notify.send_approved', p))\n"),
            ("runs.py", "def f(cur):\n    cur.execute('INSERT INTO spine.event_staging (tenant_id, card_id, payload) VALUES (%s, %s, %s)')\n"),
            ("health_store.py", "def f(cur):\n    cur.execute('INSERT INTO spine.notifications (id) VALUES (1)')\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('UPDATE spine.cards SET owner_ref = %s', ('team',))\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('UPDATE \"spine\".\"cards\" AS c SET owner_ref = %s', ('team',))\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('UPDATE spine.cards * SET owner_ref = %s', ('team',))\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('UPDATE U&\"spine\".\"cards\" SET owner_ref = %s', ('team',))\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('UPDATE spine.cards SET base = (SELECT base FROM spine.cards LIMIT 1), owner_ref = %s', ('team',))\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"UPDATE spine.cards SET base = CASE WHEN base IS DISTINCT FROM 'x' THEN 'a' ELSE 'b' END, owner_ref = %s\", ('team',))\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"UPDATE spine.cards SET base = base IS DISTINCT FROM 'x', owner_ref = %s\", ('team',))\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('UPDATE spine.cards SET owner_ref[1] = %s', ('team',))\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('UPDATE spine.cards SET (base, owner_ref) = (%s, %s)', ('a', 'b'))\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"SELECT /* /* */ ' */ ; UPDATE spine.cards SET owner_ref = 'team' --'\")\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"SELECT E'\\'; UPDATE spine.cards SET owner_ref = ''team'' --'\")\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('SELECT $\\u03b1$; UPDATE spine.cards SET owner_ref = 1; $\\u03b1$')\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"SELECT '--'; UPDATE spine.cards SET owner_ref = 'team'\")\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"SELECT '/*'; UPDATE spine.cards SET owner_ref = 'team'; SELECT '*/'\")\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"SELECT set_config('app.tenant_id', 'x', true)\")\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"SELECT pg_notify('ch', 'payload')\")\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('RESET ALL')\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('DISCARD ALL')\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('DELETE FROM spine.reports WHERE card_id = %s', (1,))\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('WITH x AS (DELETE FROM spine.reports RETURNING 1) SELECT * FROM x')\n"),
            ("runs.py", "def f(cur, tbl):\n    cur.execute(f'UPDATE {tbl} SET x = 1')\n"),
            ("runs.py", "def f(cur, query):\n    cur.execute(query)\n"),
        ):
            with self.subTest(relpath=relpath, src=src):
                self.assertTrue(audit_db_and_sql(relpath, src), f"mutant escaped: {src!r}")

    def test_mutant_runtime_recording_cursor_catches_rogue_writes(self):
        for relpath, stmts in (
            ("health_store.py", [("INSERT INTO spine.cards (card_id) VALUES (%s)", ("c1",))]),
            ("runs.py", [("UPDATE spine.cards SET base = 'closed' WHERE card_id = %s", ("c1",))]),
            ("pipeline.py", [("UPDATE spine.cards SET owner_ref = %s WHERE card_id = %s", ("ops", "c1"))]),
            ("runs.py", [("INSERT INTO spine.notifications (id) VALUES (%s)", ("n1",))]),
            ("runs.py", [(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)",
                ("t1", "c1", "notify.send_approved", "{}"),
            )]),
            ("runs.py", [(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%t, %b, %s, %s)",
                ("understand.card_landed", "c1", "notify.send_approved", "{}"),
            )]),
            ("runs.py", [(
                "INSERT INTO spine.event_staging (literal, tenant_id, card_id, payload) VALUES (%s, %s, %s, %s)",
                ("notify.send_approved", "t1", "understand.card_landed", "{}"),
            )]),
            ("runs.py", [(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, 'notify.send_approved', %s)",
                ("t1", "c1", "{}"),
            )]),
        ):
            with self.subTest(relpath=relpath, sql=stmts[0][0]):
                self.assertTrue(audit_recorded_sql(relpath, stmts), f"rogue SQL escaped: {stmts}")


if __name__ == "__main__":
    unittest.main()
