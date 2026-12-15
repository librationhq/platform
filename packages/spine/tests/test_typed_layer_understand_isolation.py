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
import psycopg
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
    "client.py": {"collections": frozenset({"namedtuple"})},
    "contracts.py": {
        "typing": frozenset({"Literal"}),
        "pydantic": frozenset({"BaseModel", "ConfigDict", "Field", "PrivateAttr", "field_validator"}),
    },
    "health_store.py": {"psycopg.types.json": frozenset({"Json"})},
    "pipeline.py": {
        "dataclasses": frozenset({"dataclass", "field"}),
        "psycopg": frozenset({"pq"}),
        "typing": frozenset({"Any", "Callable"}),
        "packages.spine.pii": frozenset({"addresses_a_person", "assert_no_person_data"}),
        "packages.spine.route.apply": frozenset({"_intake_distress_engaged"}),
        "packages.spine.statespec.model": frozenset({"Base", "Overlay", "TERMINALS"}),
        "packages.spine.tenancy": frozenset({"_canonical"}),
    },
    "prompts.py": {
        "packages.spine.reasons": frozenset({"SQL_INVISIBLE_CHARS_REGEX", "has_visible_character"}),
        "packages.spine.tenancy": frozenset({"session_tenant"}),
    },
    "provider.py": {"typing": frozenset({"Callable"})},
    "router.py": {
        "collections": frozenset({"namedtuple"}),
        "decimal": frozenset({"Decimal"}),
        "typing": frozenset({"Callable"}),
    },
    "runs.py": {
        "pydantic": frozenset({"ValidationError"}),
        "typing": frozenset({"Any", "NamedTuple"}),
        "packages.spine.store.envelope": frozenset({"_lock_slice", "content_commitment", "ensure_envelope"}),
        "packages.spine.tenancy": frozenset({"assert_session_tenant"}),
    },
    "spend.py": {"datetime": frozenset({"datetime", "timezone"})},
}

RESTRICTED_MODULE_ATTRS: dict[str, dict[str, frozenset[str]]] = {
    "router.py": {"os": frozenset({"environ"})},
    "client.py": {
        "socket": frozenset({"SHUT_RDWR"}),
        "http.client": frozenset({"HTTPConnection", "HTTPSConnection", "HTTPException", "IncompleteRead"}),
    },
    "pipeline.py": {"pq": frozenset({"TransactionStatus"})},
    "runs.py": {"uuid": frozenset({"UUID"})},
}
ALLOWED_MODULE_FROM_IMPORTS: frozenset[tuple[str, str, str]] = frozenset({
    ("pipeline.py", "psycopg", "pq"),
})
ALLOWED_BARE_SUBMODULE_ATTRS: frozenset[tuple[str, str, str]] = frozenset({
    ("client.py", "http", "client"),
})
ALLOWED_PRIVATE_SIBLING_IMPORTS: frozenset[tuple[str, str, str]] = frozenset({
    ("prompts.py", "packages.spine.understand.runs", "_withhold_prose"),
    ("provider.py", "packages.spine.understand.client", "_StrictJSONError"),
    ("provider.py", "packages.spine.understand.client", "_loads_strict"),
    ("provider.py", "packages.spine.understand.client", "_require_bool"),
    ("provider.py", "packages.spine.understand.client", "_require_port"),
    ("provider.py", "packages.spine.understand.client", "_require_positive_int"),
    ("provider.py", "packages.spine.understand.client", "_require_positive_timeout"),
    ("router.py", "packages.spine.understand.client", "_require_positive_int"),
    ("router.py", "packages.spine.understand.client", "_require_positive_timeout"),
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
    "__builtins__", "__loader__", "__spec__", "__annotations__", "__annotate__",
    "__annotate_func__", "__class_getitem__", "__mro_entries__", "__init_subclass__",
    "__prepare__", "__dataclass_fields__", "__pydantic_fields__", "__fields__",
    "__pydantic_init_subclass__", "__pydantic_on_complete__",
    "__pydantic_core_schema__", "__pydantic_complete__",
    "model_parametrized_name", "update_forward_refs", "create_model", "sys",
})
BANNED_ATTRS: frozenset[str] = frozenset({
    "__builtins__", "__subclasses__", "__base__", "__bases__", "__mro__", "mro",
    "__globals__", "__code__", "__dict__", "__loader__", "__spec__",
    "__import__", "__class__", "__class_getitem__", "__mro_entries__",
    "__init_subclass__", "__prepare__", "__getattribute__", "__delattr__", "__closure__",
    "__func__", "__self__", "__module__", "__qualname__", "__traceback__",
    "__origin__", "__args__", "__parameters__", "__annotations__", "__annotate__",
    "__annotate_func__", "annotation", "__dataclass_fields__", "__pydantic_fields__",
    "__fields__", "__pydantic_init_subclass__", "__pydantic_on_complete__",
    "__pydantic_core_schema__", "__pydantic_complete__", "__pydantic_decorators__",
    "__pydantic_generic_metadata__", "__pydantic_parent_namespace__",
    "__pydantic_validator__", "__pydantic_serializer__",
    "model_rebuild", "update_forward_refs", "model_parametrized_name", "create_model",
    "parse_raw", "parse_file", "parse_obj", "construct", "model_construct",
    "from_orm", "model_computed_fields",
    "tb_frame", "f_builtins", "f_globals", "f_locals", "gi_frame", "cr_frame",
    "ag_frame", "eval", "exec", "compile", "import_module", "modules", "open",
    "setattr", "delattr", "write_text", "write_bytes", "unlink", "rmdir",
    "mkdir", "rename", "touch", "chmod", "lchmod", "symlink_to", "hardlink_to",
    "copy", "copy_into", "move", "move_into",
    "attrgetter",
})
BANNED_DUNDER_DEFS: frozenset[str] = frozenset({
    "__class_getitem__", "__mro_entries__", "__init_subclass__", "__prepare__",
    "__annotate__", "__annotate_func__", "__pydantic_init_subclass__",
    "__pydantic_on_complete__", "model_parametrized_name",
})
ALLOWED_PATHLIB_FILE_ATTRS: dict[str, frozenset[str]] = {
    "replay.py": frozenset({"Path", "get", "hex", "items", "loads", "read_text"}),
}
SAFE_BUILTIN_ANNOTATION_NAMES: frozenset[str] = frozenset({
    "bool", "bytes", "dict", "float", "frozenset", "int", "list", "object",
    "set", "str", "tuple", "type", "BaseException", "Exception",
})
SAFE_BUILTIN_BASE_NAMES: frozenset[str] = frozenset({
    "object", "BaseException", "Exception", "LookupError", "RuntimeError", "ValueError",
})
ALLOWED_ANNOTATION_ATTR_CHAINS: frozenset[tuple[str, ...]] = frozenset({
    ("threading", "Event"), ("threading", "Lock"), ("pathlib", "Path"), ("datetime", "datetime"),
})
ALLOWED_ANNOTATION_NODE_TYPES: tuple[type[ast.AST], ...] = (
    ast.Attribute, ast.BinOp, ast.BitOr, ast.Constant, ast.List, ast.Load,
    ast.Name, ast.Subscript, ast.Tuple,
)
ALLOWED_GENERIC_ANNOTATION_SUBSCRIPTS: frozenset[str] = frozenset({
    "list", "dict", "set", "frozenset", "tuple", "type", "Literal", "Callable",
})
ALLOWED_TOP_LEVEL_SQL_VERBS: frozenset[str] = frozenset({"SELECT", "WITH", "INSERT", "UPDATE"})
ALLOWED_WAIT_CHAINS_BY_FILE: dict[str, frozenset[tuple[str, ...]]] = {
    "client.py": frozenset({("self", "_stop", "wait")}),
    "pipeline.py": frozenset({("slot", "done", "wait"), ("wake", "wait")}),
}
ALLOWED_GETATTR_CALLS: dict[str, dict[str, int]] = {
    "contracts.py": {"__pydantic_private__": 1, "person_implicating": 1},
    "pipeline.py": {"drafted_question": 3, "emergency_like": 1, "urgency": 1},
    "prompts.py": {"abstained": 1},
    "runs.py": {"confidence": 1},
}
ALLOWED_OBJECT_SETATTR_COUNTS: dict[str, int] = {"contracts.py": 2}
ALLOWED_MODEL_FIELDS_KEYS_COUNTS: dict[str, int] = {"pipeline.py": 1}

# ── 4. Closed-positive DB-access & SQL write-table allowlists ─────────────────
DB_READ_ONLY_FILES: frozenset[str] = frozenset({"prompts.py", "router.py", "spend.py", "taxonomy.py"})
ALLOWED_SQL_WRITES_BY_FILE: dict[str, frozenset[tuple[str, str]]] = {
    "health_store.py": frozenset({("INSERT", "spine.provider_health"), ("UPDATE", "spine.provider_health")}),
    "runs.py": frozenset({
        ("INSERT", "spine.ai_runs"), ("INSERT", "spine.ai_prose"), ("INSERT", "spine.event_staging"),
    }),
    "pipeline.py": frozenset({("INSERT", "spine.event_staging"), ("UPDATE", "spine.cards")}),
}
# Runtime-only helper writes performed inside pinned store.envelope.ensure_envelope()
# when runs.record_step() creates a fresh ai_prose DEK envelope for a card. Direct
# SQL in understand/ files is STILL forbidden from touching spine.dek_registry, and
# UPDATE/DELETE/shred on spine.dek_registry are forbidden both statically and at runtime.
ALLOWED_RUNTIME_HELPER_WRITES_BY_FILE: dict[str, frozenset[tuple[str, str]]] = {
    "runs.py": frozenset({("INSERT", "spine.dek_registry")}),
}
ALLOWED_DEK_REGISTRY_DATA_CLASSES: frozenset[str] = frozenset({"ai_prose"})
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
    "spine.send_freeze_episodes", "spine.routing_decisions",
    "spine.audiences", "spine.ai_model_routing", "spine.ai_model_prices",
    "spine.releases", "spine.taxonomy_leaves", "graph.nodes", "graph.releases",
})

# ── Reusable closed-positive audit helpers ────────────────────────────────────

_RAW_OPAQUE_SQL = re.compile(r"(?<![a-zA-Z0-9_])[eE]'|(?<![a-zA-Z0-9_])[uU]&['\"]|\$[^$\s]*\$|/\*")
_SQL_LEX = re.compile(r'"(?:[^"]|"")*"|\'(?:[^\']|\'\')*\'|--[^\r\n]*', re.DOTALL)
_SQL_WS = re.compile(r"\s+")
_IDENT_PART = r'(?:"(?:[^"]|"")+"|`[^`]+`|[a-zA-Z_][a-zA-Z0-9_$]*)'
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
    r"\bUPDATE\s+(?:ONLY\s+)?" + _IDENT + _OPT_STAR + _OPT_ALIAS + r"\s+SET(?:\s+|(?=\())",
    re.IGNORECASE,
)
_UPDATE_KW_RE = re.compile(r"\bUPDATE\b", re.IGNORECASE)
_FOR_OR_DO_BEFORE_UPDATE_RE = re.compile(r"(?:\bFOR\s+(?:NO\s+KEY\s+)?|\bDO\s+)$", re.IGNORECASE)
_SET_TERMINATOR = re.compile(r"(?:WHERE|FROM|RETURNING)\b", re.IGNORECASE)
_SET_SINGLE_LHS = re.compile(rf"^({_IDENT_PART})(?:\s*(?:\[[^\]]*\]|\.\s*{_IDENT_PART}))*$")
_IDENT_PART_RE = re.compile(_IDENT_PART)
_INSERT_HEAD_RE = re.compile(r"\bINSERT\s+INTO\s+" + _IDENT, re.IGNORECASE)
_SQL_STRING_LIT = re.compile(r"^'((?:[^']|'')*)'$", re.DOTALL)
_NAMED_PARAM_RE = re.compile(r"^%\(([^)]+)\)[stb]$")
_POS_PARAM_RE = re.compile(r"%%|(%(?!\()[stb])")
_BAD_PERCENT_RE = re.compile(r"%%|%(?:\([^)]+\))?[stb]|(%)")
_CASE_KW_RE = re.compile(r"CASE\b", re.IGNORECASE)
_END_KW_RE = re.compile(r"END\b", re.IGNORECASE)
_DISTINCT_BEFORE_FROM_RE = re.compile(r"\bDISTINCT\s+$", re.IGNORECASE)
_OPAQUE_SQL = re.compile(
    r"(?:^|;)\s*(?:DO\b|EXECUTE\b|SET\s+(?:LOCAL\s+|SESSION\s+)?\w+|RESET\b|DISCARD\b|"
    r"COPY\s*\(|GRANT\b|REVOKE\b|PREPARE\b|DEALLOCATE\b|NOTIFY\b|LISTEN\b|LOCK\b|"
    r"REFRESH\b|COMMENT\b|IMPORT\b|LOAD\b|REINDEX\b|VACUUM\b|CLUSTER\b|ANALYZE\b|"
    r"SECURITY\s+LABEL\b|CHECKPOINT\b)"
    r"|\bON\s+CONFLICT\b[^;]*?\bDO\s+UPDATE\b|\bDO\s+UPDATE\s+SET\b"
    r"|\b(?:set_config|pg_notify|setval|nextval"
    r"|(?:query|cursor|table|schema|database)_to_xml(?:schema|_and_xmlschema)?"
    r"|dblink[a-z0-9_]*|crosstab[a-z0-9_]*"
    r"|pg_(?:read|ls|stat_file|execute|terminate_backend|cancel_backend|reload_conf"
    r"|rotate_logfile|switch_wal|create_restore_point|stat_reset|replication_origin_"
    r"|create_[a-z_]*replication_slot|drop_replication_slot|logical_slot_)[a-z0-9_]*"
    r"|lo(?:_[a-z0-9_]+|read|write))\s*\(",
    re.IGNORECASE,
)
_BANNED_DB_ESCAPE_ATTRS = frozenset({
    "stream", "copy", "callproc", "send_query", "prepare", "pipeline",
    "pgconn", "_pgconn", "PGconn", "connectdb", "connect_start",
    "exec_", "exec_params", "exec_prepared", "_exec_command",
    "_execute_gen", "_execute_send",
    "send_query_params", "send_prepare", "send_query_prepared",
    "_fetch_pipeline", "_deallocate", "_make_declare_statement", "_get_prepared",
    "_check_copy_result", "_described", "_last_query",
    "_enqueue_sync", "_process_results", "_convert_query", "_query", "_query_cls",
    "_set_autocommit", "_set_deferrable", "_set_isolation_level", "_set_read_only",
    "_get_tx_start_command", "_check_tpc", "_iter_rows", "_scroll",
    "tpc_begin", "tpc_prepare", "tpc_commit", "tpc_rollback", "tpc_recover",
    "enter_pipeline_mode", "exit_pipeline_mode", "pipeline_sync",
    "put_copy_data", "put_copy_end", "get_copy_data",
    "send_describe_prepared", "send_describe_portal",
})
_BANNED_DB_ESCAPE_PREFIXES: tuple[str, ...] = (
    "_execute", "_executemany", "_stream_", "_start_", "_send_",
    "_pipeline", "_declare_", "_describe_", "_maybe_prepare",
    "_tpc_", "_connect_", "_exec_", "_execmany",
)
_EXEC_ATTRS = frozenset({"execute", "executemany"})
_ALLOWED_INSERT_TAIL_RE = re.compile(
    r"^(?:"
    r"(?:ON\s+CONFLICT(?:\s*\(\s*" + _IDENT_PART + r"(?:\s*,\s*" + _IDENT_PART + r")*\s*\)|\s+ON\s+CONSTRAINT\s+" + _IDENT_PART + r")?\s+DO\s+NOTHING)?"
    r"(?:\s*RETURNING\s+(?:\*|" + _IDENT_PART + r"(?:\s*,\s*" + _IDENT_PART + r")*))?"
    r")$",
    re.IGNORECASE,
)


def _is_banned_db_escape_attr(attr: str) -> bool:
    return (
        attr in _BANNED_DB_ESCAPE_ATTRS
        or attr.endswith("_gen")
        or attr.startswith(_BANNED_DB_ESCAPE_PREFIXES)
    )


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
        or mod in {"psycopg", "pydantic", "typing", "dataclasses", "collections", "datetime", "decimal"}
        or mod.startswith(("psycopg.", "pydantic.", "typing.", "dataclasses.", "collections.", "datetime.", "decimal."))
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

    imported_modules: dict[str, set[types.ModuleType]] = {}

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                mod = alias.name
                if mod == "packages" or mod.startswith("packages."):
                    violations.append(f"{relpath}:{node.lineno}: bare `import {mod}` forbidden; use `from ... import ...`")
                if mod not in allowed_mods:
                    violations.append(f"{relpath}:{node.lineno}: disallowed import {mod!r}")
                else:
                    importlib.import_module(mod)
                    local_name = alias.asname or mod.split(".")[0]
                    target_mod = mod if alias.asname else local_name
                    imported_modules.setdefault(local_name, set()).add(importlib.import_module(target_mod))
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
                if not resolved.startswith("packages.spine.") and alias.name.startswith("_"):
                    violations.append(
                        f"{relpath}:{node.lineno}: disallowed private stdlib/external import {alias.name!r} from {resolved!r}"
                    )
                if (
                    resolved.startswith(UNDERSTAND_PACKAGE + ".")
                    and alias.name.startswith("_")
                    and (relpath, resolved, alias.name) not in ALLOWED_PRIVATE_SIBLING_IMPORTS
                ):
                    violations.append(
                        f"{relpath}:{node.lineno}: disallowed private sibling import {alias.name!r} from {resolved!r}"
                    )
                if mod_obj is not None and isinstance(getattr(mod_obj, alias.name, None), types.ModuleType):
                    violations.append(
                        f"{relpath}:{node.lineno}: disallowed transitive ModuleType import {alias.name!r} from {resolved!r}"
                    )
        elif isinstance(node, ast.Attribute) and node.attr in BANNED_REEXPORT_NAMES:
            violations.append(f"{relpath}:{node.lineno}: disallowed module re-export attribute .{node.attr}")

    parents = {child: parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}

    if imported_modules:
        for node in ast.walk(tree):
            if isinstance(node, ast.Name) and node.id in imported_modules:
                par = parents.get(node)
                if not (isinstance(par, ast.Attribute) and par.value is node):
                    violations.append(f"{relpath}:{node.lineno}: bare/aliased module object reference {node.id!r} forbidden")
            elif isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in imported_modules:
                if (relpath, node.value.id, node.attr) in ALLOWED_BARE_SUBMODULE_ATTRS:
                    continue
                if any(isinstance(getattr(m, node.attr, None), types.ModuleType) for m in imported_modules[node.value.id]):
                    violations.append(
                        f"{relpath}:{node.lineno}: disallowed transitive ModuleType attribute {node.value.id}.{node.attr}"
                    )

    if restricted:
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
    model_fields_count = 0
    called_getattrs = {
        n.func for n in ast.walk(tree)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "getattr"
    }
    parents = {child: parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}

    # Closed-positive set of names permitted inside type annotations:
    # safe builtins, un-rebound top-level ClassDefs (undecorated or bare @dataclass)
    # / collections.namedtuple types, and un-rebound non-string imported type symbols.
    assigned_name_counts: Counter[str] = Counter()
    for n in ast.walk(tree):
        if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
            assigned_name_counts[n.id] += 1
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            assigned_name_counts[n.name] += 1
        elif isinstance(n, ast.arg):
            assigned_name_counts[n.arg] += 1
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            for alias in n.names:
                if alias.name != "*":
                    assigned_name_counts[alias.asname or alias.name.split(".")[0]] += 1
        elif isinstance(n, ast.ExceptHandler) and n.name:
            assigned_name_counts[n.name] += 1
        elif isinstance(n, (ast.MatchAs, ast.MatchStar)) and n.name:
            assigned_name_counts[n.name] += 1
        elif isinstance(n, ast.MatchMapping) and n.rest:
            assigned_name_counts[n.rest] += 1

    has_future_annotations = any(
        isinstance(stmt, ast.ImportFrom) and stmt.module == "__future__"
        and any(a.name == "annotations" for a in stmt.names)
        for stmt in tree.body
    )
    module_ann_nodes: set[ast.AST] = {
        sub
        for stmt in tree.body
        if isinstance(stmt, ast.AnnAssign) and stmt.annotation is not None
        for sub in ast.walk(stmt.annotation)
    } if has_future_annotations else set()
    safe_compare_types = {
        name for name in (SAFE_BUILTIN_ANNOTATION_NAMES - {"type"})
        if assigned_name_counts[name] == 0
    }
    valid_type_refs: set[ast.AST] = set()
    valid_model_fields_nodes: set[ast.AST] = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "type":
            if len(n.args) == 1 and not isinstance(n.args[0], ast.Starred) and not n.keywords:
                gp = parents.get(n)
                if isinstance(gp, ast.Compare) and len(gp.ops) == 1 and len(gp.comparators) == 1:
                    if isinstance(gp.ops[0], (ast.Is, ast.IsNot)):
                        other = gp.comparators[0] if gp.left is n else (gp.left if gp.comparators[0] is n else None)
                        if (
                            (isinstance(other, ast.Name) and other.id in safe_compare_types)
                            or (isinstance(other, ast.Constant) and other.value is None)
                        ):
                            valid_type_refs.add(n.func)
                elif isinstance(gp, ast.Attribute) and gp.value is n:
                    if gp.attr == "__name__":
                        valid_type_refs.add(n.func)
                    elif gp.attr == "model_fields" and relpath == "pipeline.py":
                        ggp = parents.get(gp)
                        gggp = parents.get(ggp) if ggp is not None else None
                        if (
                            isinstance(ggp, ast.Attribute) and ggp.value is gp and ggp.attr == "keys"
                            and isinstance(gggp, ast.Call) and gggp.func is ggp
                            and not gggp.args and not gggp.keywords
                        ):
                            valid_type_refs.add(n.func)
                            valid_model_fields_nodes.add(gp)
        elif isinstance(n, ast.Subscript) and n in module_ann_nodes and isinstance(n.value, ast.Name) and n.value.id == "type":
            valid_type_refs.add(n.value)

    has_pathlib = "pathlib" in ALLOWED_IMPORTS_BY_FILE.get(relpath, frozenset())
    allowed_pathlib_attrs = ALLOWED_PATHLIB_FILE_ATTRS.get(relpath)

    imported_type_names: set[str] = set()
    imported_base_types: set[str] = set()
    imported_namedtuple = False
    imported_dataclass = False
    allowed_mods = ALLOWED_IMPORTS_BY_FILE.get(relpath, frozenset())
    for n in ast.walk(tree):
        if isinstance(n, ast.ImportFrom):
            resolved = _resolve_import_from(relpath, n)
            mod_obj = importlib.import_module(resolved) if resolved in allowed_mods and resolved != "__future__" else None
            for alias in n.names:
                if alias.name == "*":
                    continue
                local_alias = alias.asname or alias.name
                if resolved == "collections" and alias.name == "namedtuple" and alias.asname is None:
                    imported_namedtuple = True
                if resolved == "dataclasses" and alias.name == "dataclass" and alias.asname is None:
                    imported_dataclass = True
                obj = getattr(mod_obj, alias.name, None) if mod_obj is not None else None
                if not isinstance(obj, (str, types.ModuleType)) and assigned_name_counts[local_alias] == 1:
                    imported_type_names.add(local_alias)
                    if isinstance(obj, type) or (resolved == "typing" and alias.name == "NamedTuple"):
                        imported_base_types.add(local_alias)

    def _is_bare_dataclass_decorator(dec: ast.expr) -> bool:
        if isinstance(dec, ast.Name) and dec.id == "dataclass":
            return True
        return isinstance(dec, ast.Call) and isinstance(dec.func, ast.Name) and dec.func.id == "dataclass"

    dataclass_trusted = imported_dataclass and assigned_name_counts["dataclass"] == 1
    trusted_class_bases = {
        n for n in SAFE_BUILTIN_BASE_NAMES if assigned_name_counts[n] == 0
    } | imported_base_types
    local_class_names: set[str] = set()
    changed = True
    while changed:
        changed = False
        for stmt in tree.body:
            if (
                isinstance(stmt, ast.ClassDef)
                and stmt.name not in local_class_names
                and assigned_name_counts[stmt.name] == 1
                and not stmt.keywords
                and (
                    not stmt.decorator_list
                    or (dataclass_trusted and all(_is_bare_dataclass_decorator(d) for d in stmt.decorator_list))
                )
                and all(
                    isinstance(base, ast.Name) and base.id in (trusted_class_bases | local_class_names)
                    for base in stmt.bases
                )
            ):
                local_class_names.add(stmt.name)
                changed = True
    local_namedtuple_names: set[str] = set()
    if imported_namedtuple and assigned_name_counts["namedtuple"] == 1:
        for stmt in tree.body:
            if (
                isinstance(stmt, ast.Assign)
                and len(stmt.targets) == 1
                and isinstance(stmt.targets[0], ast.Name)
                and assigned_name_counts[stmt.targets[0].id] == 1
                and isinstance(stmt.value, ast.Call)
                and isinstance(stmt.value.func, ast.Name)
                and stmt.value.func.id == "namedtuple"
            ):
                local_namedtuple_names.add(stmt.targets[0].id)
    safe_builtins = {n for n in SAFE_BUILTIN_ANNOTATION_NAMES if assigned_name_counts[n] == 0}
    allowed_ann_names = safe_builtins | local_class_names | local_namedtuple_names | imported_type_names

    def _is_safe_literal_const(const_node: ast.Constant) -> bool:
        par = parents.get(const_node)
        if isinstance(par, ast.Tuple):
            par = parents.get(par)
        if not (isinstance(par, ast.Subscript) and isinstance(par.value, ast.Name) and par.value.id == "Literal"):
            return False
        if isinstance(const_node.value, bool):
            return True
        return isinstance(const_node.value, str) and bool(re.fullmatch(r"[a-z0-9_]+", const_node.value))

    def _audit_annotation_tree(ann: ast.AST) -> None:
        allowed_attr_roots: set[ast.AST] = set()
        for sub in ast.walk(ann):
            if not isinstance(sub, ALLOWED_ANNOTATION_NODE_TYPES):
                violations.append(f"{relpath}:{getattr(sub, 'lineno', 0)}: disallowed AST node {type(sub).__name__} in annotation")
            elif isinstance(sub, ast.BinOp) and not isinstance(sub.op, ast.BitOr):
                violations.append(f"{relpath}:{sub.lineno}: disallowed operator {type(sub.op).__name__} in annotation")
            elif isinstance(sub, ast.Constant):
                if sub.value is None or sub.value is Ellipsis:
                    continue
                if _is_safe_literal_const(sub):
                    continue
                violations.append(f"{relpath}:{sub.lineno}: disallowed constant {sub.value!r} in annotation")
            elif isinstance(sub, ast.Subscript):
                if not (isinstance(sub.value, ast.Name) and sub.value.id in ALLOWED_GENERIC_ANNOTATION_SUBSCRIPTS):
                    violations.append(f"{relpath}:{sub.lineno}: disallowed subscript target in annotation")
            elif isinstance(sub, ast.Attribute):
                chain = _attr_chain(sub)
                if not chain or tuple(chain) not in ALLOWED_ANNOTATION_ATTR_CHAINS:
                    violations.append(f"{relpath}:{sub.lineno}: disallowed attribute {chain!r} in annotation")
                else:
                    cur_v: ast.AST = sub.value
                    while isinstance(cur_v, ast.Attribute):
                        cur_v = cur_v.value
                    allowed_attr_roots.add(cur_v)
        for sub in ast.walk(ann):
            if isinstance(sub, ast.Name) and sub not in allowed_attr_roots and sub.id not in allowed_ann_names:
                violations.append(f"{relpath}:{sub.lineno}: disallowed non-type variable {sub.id!r} in annotation")

    pep695_nodes = tuple(
        cls for name in ("TypeAlias", "TypeVar", "ParamSpec", "TypeVarTuple")
        if (cls := getattr(ast, name, None)) is not None
    )

    for node in ast.walk(tree):
        if pep695_nodes and isinstance(node, pep695_nodes):
            violations.append(f"{relpath}:{getattr(node, 'lineno', 0)}: PEP 695 {type(node).__name__} syntax forbidden")
        if isinstance(node, ast.ClassDef):
            if node.keywords:
                violations.append(f"{relpath}:{node.lineno}: class keyword arguments (e.g. metaclass=) forbidden")
            for base in node.bases:
                if not (isinstance(base, ast.Name) and base.id in (trusted_class_bases | local_class_names)):
                    violations.append(f"{relpath}:{node.lineno}: disallowed class base {ast.unparse(base)!r}")
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in BANNED_DUNDER_DEFS:
            violations.append(f"{relpath}:{node.lineno}: def {node.name} forbidden")
        ann_roots: list[ast.AST] = []
        if isinstance(node, (ast.AnnAssign, ast.arg)) and node.annotation is not None:
            ann_roots.append(node.annotation)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.returns is not None:
            ann_roots.append(node.returns)
        for ann in ann_roots:
            _audit_annotation_tree(ann)

        if isinstance(node, ast.Name):
            if node.id in BANNED_NAMES:
                violations.append(f"{relpath}:{node.lineno}: banned identifier {node.id!r}")
            elif node.id == "getattr" and node not in called_getattrs:
                violations.append(f"{relpath}:{node.lineno}: bare reference to getattr forbidden")
            elif node.id == "type" and node not in valid_type_refs:
                violations.append(f"{relpath}:{node.lineno}: disallowed dynamic/multi-arg/bare type() usage")
        elif isinstance(node, ast.Attribute):
            if node.attr in BANNED_ATTRS or (has_pathlib and node.attr == "replace"):
                violations.append(f"{relpath}:{node.lineno}: banned attribute .{node.attr}")
            elif allowed_pathlib_attrs is not None and node.attr not in allowed_pathlib_attrs:
                violations.append(f"{relpath}:{node.lineno}: unallowlisted attribute .{node.attr} in {relpath}")
            elif node.attr == "__setattr__":
                if _attr_chain(node) == ["object", "__setattr__"]:
                    obj_setattr_count += 1
                else:
                    violations.append(f"{relpath}:{node.lineno}: disallowed .__setattr__")
            elif node.attr == "model_fields":
                if node in valid_model_fields_nodes:
                    model_fields_count += 1
                else:
                    violations.append(f"{relpath}:{node.lineno}: disallowed .model_fields access")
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
    if model_fields_count > ALLOWED_MODEL_FIELDS_KEYS_COUNTS.get(relpath, 0):
        violations.append(f"{relpath}: type(...).model_fields.keys() count {model_fields_count} exceeds pinned limit")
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


def _lex_sql(sql_text: str) -> tuple[str, str, str, list[str]]:
    """Lex SQL with double-quoted idents BEFORE single-quoted strings and comments.

    Returns (norm, dequoted_norm, no_comments_preserving_strings, errors).
    """
    errors = [f"disallowed SQL token {m.group(0)!r}" for m in _RAW_OPAQUE_SQL.finditer(sql_text)]
    norm_parts: list[str] = []
    deq_parts: list[str] = []
    keep_str_parts: list[str] = []
    last = 0
    for m in _SQL_LEX.finditer(sql_text):
        gap = sql_text[last : m.start()]
        if '"' in gap or "'" in gap:
            errors.append("unclosed SQL quote")
        norm_parts.append(gap)
        deq_parts.append(gap)
        keep_str_parts.append(gap)
        tok = m.group(0)
        if tok.startswith("--"):
            if "%" in tok:
                errors.append("disallowed % inside SQL line comment")
            norm_parts.append(" ")
            deq_parts.append(" ")
            keep_str_parts.append(" ")
        elif tok.startswith("'"):
            if "%" in tok:
                errors.append("disallowed % inside SQL string literal")
            norm_parts.append(" '' ")
            deq_parts.append(" '' ")
            keep_str_parts.append(" " + tok + " ")
        else:
            if "%" in tok:
                errors.append("disallowed % inside SQL quoted identifier")
            norm_parts.append(" " + tok + " ")
            deq_parts.append(" " + _norm_ident_part(tok) + " ")
            keep_str_parts.append(" " + tok + " ")
        last = m.end()
    tail = sql_text[last:]
    if '"' in tail or "'" in tail:
        errors.append("unclosed SQL quote")
    norm_parts.append(tail)
    deq_parts.append(tail)
    keep_str_parts.append(tail)
    norm = _SQL_WS.sub(" ", "".join(norm_parts))
    deq_norm = _SQL_WS.sub(" ", "".join(deq_parts))
    no_comments = "".join(keep_str_parts)
    return norm, deq_norm, no_comments, errors


def _skip_quoted(text: str, i: int) -> int:
    """Advance index past a single- or double-quoted SQL token starting at i."""
    quote = text[i]
    i += 1
    n = len(text)
    while i < n:
        if text[i] == quote:
            if i + 1 < n and text[i + 1] == quote:
                i += 2
                continue
            return i
        i += 1
    return n - 1


def _scan_update_set_cols(norm: str) -> tuple[dict[str, set[str]], list[str], int]:
    update_cols: dict[str, set[str]] = {}
    errors: list[str] = []
    scanned_updates = 0
    for m in _UPDATE_SET_HEAD.finditer(norm):
        scanned_updates += 1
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
            if ch in ('"', "'"):
                i = _skip_quoted(norm, i) + 1
                continue
            if ch == "(":
                depth += 1
            elif ch == ")":
                if depth == 0:
                    break
                depth -= 1
            elif depth == 0:
                prev_non_ws = i - 1
                while prev_non_ws >= pos and norm[prev_non_ws].isspace():
                    prev_non_ws -= 1
                after_dot = prev_non_ws >= pos and norm[prev_non_ws] == "."
                at_word = (i == pos or not (norm[i - 1].isalnum() or norm[i - 1] in ("_", "$"))) and not after_dot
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
        if case_depth != 0 or depth != 0:
            errors.append(f"unbalanced CASE/parentheses in UPDATE SET on {table}")
        segments.append(norm[seg_start:i])
        cols: set[str] = set()
        for raw_seg in segments:
            seg = _trim_ws(raw_seg)
            if not seg:
                errors.append(f"empty SET assignment on {table}")
                continue
            eq_pos = -1
            d = 0
            idx = 0
            while idx < len(seg):
                c = seg[idx]
                if c in ('"', "'"):
                    idx = _skip_quoted(seg, idx) + 1
                    continue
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
                idx += 1
            if eq_pos < 0:
                errors.append(f"unparseable SET assignment on {table}: {seg!r}")
                continue
            lhs = _trim_ws(seg[:eq_pos])
            if lhs.startswith("(") and lhs.endswith(")"):
                inner = lhs[1:-1]
                if "(" in inner or ")" in inner:
                    errors.append(f"unparseable parenthesized SET target on {table}: {lhs!r}")
                    continue
                parts = [_trim_ws(p) for p, _ in _split_top_level_sql(inner, 0)]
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
        if not cols:
            errors.append(f"UPDATE on {table} yielded no parsed target columns")
        update_cols.setdefault(table, set()).update(cols)
    return update_cols, errors, scanned_updates


def _read_balanced_parens(text: str, open_idx: int) -> int:
    """Return index of matching ')' for '(' at open_idx (quote-aware), or -1."""
    if open_idx >= len(text) or text[open_idx] != "(":
        return -1
    depth = 0
    i = open_idx
    n = len(text)
    while i < n:
        ch = text[i]
        if ch in ("'", '"'):
            i = _skip_quoted(text, i)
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
        if ch in ("'", '"'):
            i = _skip_quoted(text, i)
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


def _extract_stmt_tail(text: str, start: int) -> str:
    """Return text from start to the next top-level ';' or unmatched ')' (quote-aware)."""
    depth = 0
    i = start
    n = len(text)
    while i < n:
        ch = text[i]
        if ch in ("'", '"'):
            i = _skip_quoted(text, i) + 1
            continue
        if ch == "(":
            depth += 1
        elif ch == ")":
            if depth == 0:
                break
            depth -= 1
        elif ch == ";" and depth == 0:
            break
        i += 1
    return _trim_ws(text[start:i])


def _parse_event_staging_inserts(sql_text: str) -> tuple[list[tuple[str, object]], list[str]]:
    """Parse every INSERT INTO spine.event_staging and locate each row's `literal` value."""
    _norm, _deq, no_comments, lex_errors = _lex_sql(sql_text)
    entries: list[tuple[str, object]] = []
    errors: list[str] = list(lex_errors)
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
        expect_row = True
        last_row_close = -1
        while cur < len(no_comments):
            row_close = _read_balanced_parens(no_comments, cur)
            if row_close < 0:
                errors.append("INSERT INTO spine.event_staging has unparseable VALUES tuple")
                break
            found_row = True
            expect_row = False
            last_row_close = row_close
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
                expect_row = True
                cur = nxt + 1
                while cur < len(no_comments) and no_comments[cur].isspace():
                    cur += 1
                continue
            break
        if (not found_row or expect_row) and not errors:
            errors.append("INSERT INTO spine.event_staging missing VALUES row")
        elif found_row and last_row_close >= 0:
            tail = _extract_stmt_tail(no_comments, last_row_close + 1)
            if not _ALLOWED_INSERT_TAIL_RE.fullmatch(tail):
                errors.append(f"INSERT INTO spine.event_staging has disallowed trailing clause {tail!r}")
    return entries, errors


def _check_top_level_sql_verbs(norm: str) -> list[str]:
    """Closed-positive check: every top-level SQL statement must start with an allowed verb."""
    errors: list[str] = []
    stmts: list[str] = []
    start = 0
    i = 0
    n = len(norm)
    while i < n:
        ch = norm[i]
        if ch in ('"', "'"):
            i = _skip_quoted(norm, i) + 1
            continue
        if ch == ";":
            stmts.append(norm[start:i])
            start = i + 1
        i += 1
    stmts.append(norm[start:])
    for raw_stmt in stmts:
        stmt = _trim_ws(raw_stmt)
        if not stmt:
            continue
        m = re.match(r"^(?:\(\s*)*([a-zA-Z_]+)\b", stmt)
        verb = m.group(1).upper() if m else ""
        if verb not in ALLOWED_TOP_LEVEL_SQL_VERBS:
            errors.append(f"disallowed top-level SQL statement verb {verb or stmt[:20]!r}")
    return errors


def _extract_sql_writes(sql_text: str) -> tuple[list[tuple[str, str]], dict[str, set[str]], list[str]]:
    norm, deq_norm, _no_comments, opaque_cmds = _lex_sql(sql_text)
    writes = [(verb, _norm_ident(m.group(1))) for verb, pat in _WRITE_PATTERNS for m in pat.finditer(norm)]
    update_cols, set_errors, scanned_updates = _scan_update_set_cols(norm)
    opaque_cmds.extend(m.group(0) for m in _OPAQUE_SQL.finditer(norm))
    opaque_cmds.extend(m.group(0) for m in _OPAQUE_SQL.finditer(deq_norm))
    opaque_cmds.extend(_check_top_level_sql_verbs(norm))
    opaque_cmds.extend(set_errors)
    # Fail closed if any UPDATE statement (outside quoted tokens & FOR/DO UPDATE) was not parsed or scanned.
    unquoted = _SQL_LEX.sub(" ", norm)
    update_stmt_count = sum(
        1 for um in _UPDATE_KW_RE.finditer(unquoted)
        if not _FOR_OR_DO_BEFORE_UPDATE_RE.search(unquoted[: um.start()])
    )
    parsed_updates = sum(1 for v, _t in writes if v == "UPDATE")
    if update_stmt_count > parsed_updates:
        opaque_cmds.append(f"unparsed UPDATE statement ({update_stmt_count} found, {parsed_updates} parsed)")
    if scanned_updates < parsed_updates or scanned_updates < update_stmt_count:
        opaque_cmds.append(
            f"unscanned UPDATE SET clause ({scanned_updates} scanned, {parsed_updates} parsed, {update_stmt_count} found)"
        )
    return writes, update_cols, opaque_cmds


def _scope_bindings(
    scope_node: ast.AST, excluded: set[str], non_readonly_dicts: set[str] | None = None,
) -> tuple[set[str], dict[str, str], dict[str, set[str]], dict[str, set[str]]]:
    """Return (bound_names, const_strs, const_str_sets, const_str_dicts) for one scope."""
    bound: set[str] = set()
    str_assigns: dict[str, list[str | None]] = {}
    set_assigns: dict[str, list[set[str] | None]] = {}
    dict_assigns: dict[str, list[set[str] | None]] = {}

    def _extract_str_set(expr: ast.AST) -> set[str] | None:
        if isinstance(expr, ast.Constant) and isinstance(expr.value, str):
            return {expr.value}
        if isinstance(expr, ast.IfExp):
            b, o = _extract_str_set(expr.body), _extract_str_set(expr.orelse)
            return (b | o) if b is not None and o is not None else None
        return None

    def _extract_const_dict_vals(expr: ast.AST) -> set[str] | None:
        if not (isinstance(expr, ast.Dict) and expr.values):
            return None
        seen_keys: set[object] = set()
        for k, v in zip(expr.keys, expr.values):
            if not (isinstance(k, ast.Constant) and isinstance(v, ast.Constant) and isinstance(v.value, str)):
                return None
            if k.value in seen_keys:
                return None
            seen_keys.add(k.value)
        return {v.value for v in expr.values}

    def _mark(
        name: str,
        str_val: str | None = None,
        str_set: set[str] | None = None,
        dict_vals: set[str] | None = None,
    ) -> None:
        bound.add(name)
        str_assigns.setdefault(name, []).append(str_val)
        set_assigns.setdefault(name, []).append(str_set)
        dict_assigns.setdefault(name, []).append(dict_vals)

    def _walk_enclosing_exprs_only(expr: ast.AST) -> None:
        """Walk expressions inside comprehensions/nested headers for NamedExpr walrus bindings."""
        if isinstance(expr, ast.NamedExpr) and isinstance(expr.target, ast.Name):
            _mark(expr.target.id)
        if isinstance(expr, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for d in (*expr.decorator_list, *expr.args.defaults, *(x for x in expr.args.kw_defaults if x is not None)):
                _walk_enclosing_exprs_only(d)
            for a in (*expr.args.posonlyargs, *expr.args.args, *expr.args.kwonlyargs, expr.args.vararg, expr.args.kwarg):
                if a is not None and a.annotation is not None:
                    _walk_enclosing_exprs_only(a.annotation)
            if expr.returns is not None:
                _walk_enclosing_exprs_only(expr.returns)
            return
        if isinstance(expr, ast.Lambda):
            for d in (*expr.args.defaults, *(x for x in expr.args.kw_defaults if x is not None)):
                _walk_enclosing_exprs_only(d)
            return
        if isinstance(expr, ast.ClassDef):
            for c in (*expr.decorator_list, *expr.bases, *expr.keywords):
                _walk_enclosing_exprs_only(c)
            return
        for child in ast.iter_child_nodes(expr):
            _walk_enclosing_exprs_only(child)

    def _walk(node: ast.AST) -> None:
        if node is not scope_node and isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            _mark(node.name)
            for d in (*node.decorator_list, *node.args.defaults, *(x for x in node.args.kw_defaults if x is not None)):
                _walk_enclosing_exprs_only(d)
            for a in (*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs, node.args.vararg, node.args.kwarg):
                if a is not None and a.annotation is not None:
                    _walk_enclosing_exprs_only(a.annotation)
            if node.returns is not None:
                _walk_enclosing_exprs_only(node.returns)
            return
        if node is not scope_node and isinstance(node, ast.Lambda):
            for d in (*node.args.defaults, *(x for x in node.args.kw_defaults if x is not None)):
                _walk_enclosing_exprs_only(d)
            return
        if node is not scope_node and isinstance(node, ast.ClassDef):
            _mark(node.name)
            for c in (*node.decorator_list, *node.bases, *node.keywords):
                _walk_enclosing_exprs_only(c)
            return
        if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            # Comprehension `for` targets are local to the comprehension, NOT the enclosing
            # scope, whereas walrus `:=` inside a comprehension DOES bind in the enclosing scope.
            _walk_enclosing_exprs_only(node)
            return
        if isinstance(node, ast.Assign):
            s_val = node.value.value if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str) else None
            s_set = _extract_str_set(node.value)
            d_vals = _extract_const_dict_vals(node.value)
            for tgt in node.targets:
                if isinstance(tgt, ast.Name):
                    _mark(tgt.id, s_val, s_set, d_vals)
                else:
                    _walk(tgt)
            _walk(node.value)
            return
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            s_val = node.value.value if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str) else None
            s_set = _extract_str_set(node.value) if node.value is not None else None
            d_vals = _extract_const_dict_vals(node.value) if node.value is not None else None
            _mark(node.target.id, s_val, s_set, d_vals)
            _walk(node.annotation)
            if node.value is not None:
                _walk(node.value)
            return
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                _mark(alias.asname or alias.name.split(".")[0])
            return
        if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
            _mark(node.id)
        elif isinstance(node, ast.ExceptHandler) and node.name:
            _mark(node.name)
        elif isinstance(node, (ast.MatchAs, ast.MatchStar)) and node.name:
            _mark(node.name)
        elif isinstance(node, ast.MatchMapping) and node.rest:
            _mark(node.rest)
        for child in ast.iter_child_nodes(node):
            _walk(child)

    param_names: set[str] = set()
    if isinstance(scope_node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
        for a in (
            *scope_node.args.posonlyargs, *scope_node.args.args, *scope_node.args.kwonlyargs,
            scope_node.args.vararg, scope_node.args.kwarg,
        ):
            if a is not None:
                param_names.add(a.arg)
                _mark(a.arg)
    if isinstance(scope_node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        for stmt in scope_node.body:
            _walk(stmt)
    elif isinstance(scope_node, ast.Lambda):
        _walk(scope_node.body)
    else:
        _walk(scope_node)
    # Exclude pure (un-reassigned) parameters from `bound` so caller-proven helper
    # parameter sets stay intact while any body-assigned parameter is flagged in `bound`.
    body_bound = {k for k in bound if k not in param_names or len(str_assigns.get(k, ())) > 1}
    excluded_dicts = excluded | (non_readonly_dicts or set())
    consts = {k: v[0] for k, v in str_assigns.items() if k not in excluded and len(v) == 1 and v[0] is not None}
    str_sets = {k: v[0] for k, v in set_assigns.items() if k not in excluded and len(v) == 1 and v[0] is not None}
    str_dicts = {k: v[0] for k, v in dict_assigns.items() if k not in excluded_dicts and len(v) == 1 and v[0] is not None}
    return body_bound, consts, str_sets, str_dicts


def _resolve_static_sql(expr: ast.AST, consts: dict[str, str]) -> str | None:
    if isinstance(expr, ast.Constant) and isinstance(expr.value, str):
        return expr.value
    if isinstance(expr, ast.Name) and expr.id in consts:
        return consts[expr.id]
    if isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.Add):
        left, right = _resolve_static_sql(expr.left, consts), _resolve_static_sql(expr.right, consts)
        return (left + right) if left is not None and right is not None else None
    return None


def _resolve_static_str_set(
    expr: ast.AST,
    scope_str_sets: dict[str, set[str]],
    scope_str_dicts: dict[str, set[str]],
    fn_param_sets: dict[str, set[str]] | None = None,
) -> set[str] | None:
    if isinstance(expr, ast.Constant) and isinstance(expr.value, str):
        return {expr.value}
    if isinstance(expr, ast.IfExp):
        b = _resolve_static_str_set(expr.body, scope_str_sets, scope_str_dicts, fn_param_sets)
        o = _resolve_static_str_set(expr.orelse, scope_str_sets, scope_str_dicts, fn_param_sets)
        return (b | o) if b is not None and o is not None else None
    if isinstance(expr, ast.Subscript) and isinstance(expr.value, ast.Name) and expr.value.id in scope_str_dicts:
        return set(scope_str_dicts[expr.value.id])
    if isinstance(expr, ast.Name):
        if expr.id in scope_str_sets:
            return set(scope_str_sets[expr.id])
        if fn_param_sets and expr.id in fn_param_sets:
            return set(fn_param_sets[expr.id])
    return None


def _check_sql_writes(
    relpath: str, where: str, sql_text: str, *, allow_runtime_helpers: bool = False,
) -> list[str]:
    violations: list[str] = []
    allowed = ALLOWED_SQL_WRITES_BY_FILE.get(relpath, frozenset())
    if allow_runtime_helpers:
        allowed = allowed | ALLOWED_RUNTIME_HELPER_WRITES_BY_FILE.get(relpath, frozenset())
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
    return violations


def _prove_static_event_staging_call(
    where: str,
    call_node: ast.Call,
    sql_text: str,
    scope_str_sets: dict[str, set[str]],
    scope_str_dicts: dict[str, set[str]],
    fn_param_sets: dict[str, set[str]],
) -> list[str]:
    """Fail-closed static proof that every parameterised event_staging INSERT uses an allowed literal."""
    entries, errs = _parse_event_staging_inserts(sql_text)
    if errs:
        return []  # already reported by _check_sql_writes
    param_entries = [(k, r) for k, r in entries if k in ("pos_param", "named_param")]
    if not param_entries:
        return []
    is_many = isinstance(call_node.func, ast.Attribute) and call_node.func.attr == "executemany"
    if any(isinstance(a, ast.Starred) for a in call_node.args):
        return [f"{where}: starred args in event_staging .{call_node.func.attr}() cannot be statically proven"]
    params_node: ast.AST | None = call_node.args[1] if len(call_node.args) >= 2 else None
    for kw in call_node.keywords:
        if kw.arg == "params":
            if params_node is not None:
                return [f"{where}: duplicate params in event_staging .{call_node.func.attr}()"]
            params_node = kw.value
        elif kw.arg is None:
            return [f"{where}: **kwargs in event_staging .{call_node.func.attr}() cannot be statically proven"]
    if params_node is None:
        return [f"{where}: missing params for parameterized event_staging INSERT"]

    def _prove_row(row_node: ast.AST) -> list[str]:
        row_errs: list[str] = []
        for kind, ref in param_entries:
            val_node: ast.AST | None = None
            if kind == "pos_param" and isinstance(ref, int):
                if isinstance(row_node, (ast.Tuple, ast.List)) and not any(isinstance(e, ast.Starred) for e in row_node.elts) and ref < len(row_node.elts):
                    val_node = row_node.elts[ref]
                else:
                    row_errs.append(f"{where}: cannot statically prove event_staging literal at param[{ref}]")
                    continue
            elif kind == "named_param" and isinstance(ref, str):
                if isinstance(row_node, ast.Dict):
                    seen_keys: set[str] = set()
                    valid_dict = True
                    for k, v in zip(row_node.keys, row_node.values):
                        if not (isinstance(k, ast.Constant) and isinstance(k.value, str)):
                            valid_dict = False
                            break
                        if k.value in seen_keys:
                            valid_dict = False
                            break
                        seen_keys.add(k.value)
                        if k.value == ref:
                            val_node = v
                    if not valid_dict:
                        val_node = None
                if val_node is None:
                    row_errs.append(f"{where}: cannot statically prove event_staging literal at param[{ref!r}]")
                    continue
            resolved = _resolve_static_str_set(val_node, scope_str_sets, scope_str_dicts, fn_param_sets) if val_node is not None else None
            if not resolved:
                row_errs.append(f"{where}: unprovable dynamic event_staging literal binding")
            elif not resolved.issubset(ALLOWED_EVENT_STAGING_LITERALS):
                bad = sorted(resolved - ALLOWED_EVENT_STAGING_LITERALS)
                row_errs.append(f"{where}: disallowed static event_staging literal value(s) {bad}")
        return row_errs

    if is_many:
        if not isinstance(params_node, (ast.List, ast.Tuple)) or not params_node.elts or any(isinstance(e, ast.Starred) for e in params_node.elts):
            return [f"{where}: cannot statically prove executemany() rows for event_staging INSERT"]
        out: list[str] = []
        for row in params_node.elts:
            out.extend(_prove_row(row))
        return out
    return _prove_row(params_node)


def audit_db_and_sql(relpath: str, source: str) -> list[str]:
    violations: list[str] = []
    tree = ast.parse(source, filename=relpath)
    is_db_file = relpath in DB_ALLOWED_FILES
    allowed_wait_chains = ALLOWED_WAIT_CHAINS_BY_FILE.get(relpath, frozenset())
    called_exec = {
        n.func for n in ast.walk(tree)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in _EXEC_ATTRS
    }
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute):
            if _is_banned_db_escape_attr(node.attr):
                violations.append(f"{relpath}:{node.lineno}: disallowed DB method .{node.attr}")
            if node.attr == "wait":
                chain = _attr_chain(node)
                if not chain or tuple(chain) not in allowed_wait_chains:
                    violations.append(f"{relpath}:{node.lineno}: disallowed .wait() attribute")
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
    ast_parents = {child: parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}
    # A dict name is only trusted as a constant lookup table if EVERY Load reference
    # in the module is strictly a read subscript `D[k]` (never Store/Del/method/alias).
    non_readonly_dicts: set[str] = {
        n.id for n in ast.walk(tree)
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)
        and not (
            isinstance(ast_parents.get(n), ast.Subscript)
            and ast_parents[n].value is n
            and isinstance(ast_parents[n].ctx, ast.Load)
        )
    }
    _, module_consts, module_str_sets, module_str_dicts = _scope_bindings(tree, mutated_cross, non_readonly_dicts)

    # Pre-analyze internal private helpers (`def _helper(...)`) so call sites can statically
    # prove string-set parameters (e.g. `_seal_pipeline(..., literal, ...)` in pipeline.py).
    # Exclude any helper name that is shadowed/rebound anywhere in the AST (nested def,
    # class method, assignment, import, parameter, except/match target, etc.).
    helper_defs: dict[str, ast.FunctionDef | ast.AsyncFunctionDef] = {
        stmt.name: stmt for stmt in tree.body
        if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef))
        and stmt.name.startswith("_")
        and not stmt.decorator_list
    }
    binding_counts: Counter[str] = Counter()
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            binding_counts[n.name] += 1
        elif isinstance(n, ast.arg):
            binding_counts[n.arg] += 1
        elif isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
            binding_counts[n.id] += 1
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            for alias in n.names:
                binding_counts[alias.asname or alias.name.split(".")[0]] += 1
        elif isinstance(n, ast.ExceptHandler) and n.name:
            binding_counts[n.name] += 1
        elif isinstance(n, (ast.MatchAs, ast.MatchStar)) and n.name:
            binding_counts[n.name] += 1
        elif isinstance(n, ast.MatchMapping) and n.rest:
            binding_counts[n.rest] += 1
    called_names = {
        n.func for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
    }
    unaliased_helpers = {
        name for name in helper_defs
        if binding_counts[name] == 1
        and all(
            (n in called_names)
            for n in ast.walk(tree)
            if isinstance(n, ast.Name) and n.id == name
        )
    }
    helper_call_arg_sets: dict[str, dict[str, set[str] | None]] = {name: {} for name in unaliased_helpers}
    helper_call_counts: Counter[str] = Counter()

    def _pop_args(d: dict, args: ast.arguments) -> None:
        for arg in (*args.posonlyargs, *args.args, *args.kwonlyargs):
            d.pop(arg.arg, None)
        for extra_arg in (args.vararg, args.kwarg):
            if extra_arg:
                d.pop(extra_arg.arg, None)

    def _pop_target_names(d: dict, target: ast.AST) -> None:
        for sub in ast.walk(target):
            if isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Store):
                d.pop(sub.id, None)

    def _record_helper_calls(
        node: ast.AST,
        s_sets: dict[str, set[str]],
        s_dicts: dict[str, set[str]],
        enc_sets: dict[str, set[str]],
        enc_dicts: dict[str, set[str]],
    ) -> None:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for d in (*node.decorator_list, *node.args.defaults, *(x for x in node.args.kw_defaults if x is not None)):
                _record_helper_calls(d, s_sets, s_dicts, enc_sets, enc_dicts)
            for a in (*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs, node.args.vararg, node.args.kwarg):
                if a is not None and a.annotation is not None:
                    _record_helper_calls(a.annotation, s_sets, s_dicts, enc_sets, enc_dicts)
            if node.returns is not None:
                _record_helper_calls(node.returns, s_sets, s_dicts, enc_sets, enc_dicts)
            b, _c, i_sets, i_dicts = _scope_bindings(node, mutated_cross, non_readonly_dicts)
            loc_sets = {k: v for k, v in enc_sets.items() if k not in b}
            loc_dicts = {k: v for k, v in enc_dicts.items() if k not in b}
            loc_sets.update(i_sets)
            loc_dicts.update(i_dicts)
            for mapping in (loc_sets, loc_dicts):
                _pop_args(mapping, node.args)
            for stmt in node.body:
                _record_helper_calls(stmt, loc_sets, loc_dicts, loc_sets, loc_dicts)
            return
        if isinstance(node, ast.Lambda):
            for d in (*node.args.defaults, *(x for x in node.args.kw_defaults if x is not None)):
                _record_helper_calls(d, s_sets, s_dicts, enc_sets, enc_dicts)
            loc_sets = dict(enc_sets)
            loc_dicts = dict(enc_dicts)
            for mapping in (loc_sets, loc_dicts):
                _pop_args(mapping, node.args)
            _record_helper_calls(node.body, loc_sets, loc_dicts, loc_sets, loc_dicts)
            return
        if isinstance(node, ast.ClassDef):
            for child in (*node.decorator_list, *node.bases, *node.keywords):
                _record_helper_calls(child, s_sets, s_dicts, enc_sets, enc_dicts)
            b, _c, _i_sets, _i_dicts = _scope_bindings(node, mutated_cross, non_readonly_dicts)
            # Class bodies execute sequentially with LOAD_NAME fallback to enclosing/global scope
            # before assignment or in untaken branches: drop class-bound names (fail closed).
            cls_sets = {k: v for k, v in enc_sets.items() if k not in b}
            cls_dicts = {k: v for k, v in enc_dicts.items() if k not in b}
            for stmt in node.body:
                _record_helper_calls(stmt, cls_sets, cls_dicts, enc_sets, enc_dicts)
            return
        if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            # Only generators[0].iter sees the immediate (e.g. ClassDef) scope;
            # targets, ifs, generators[1:], and elt/key/value resolve in enclosing scope.
            comp_sets = dict(enc_sets)
            comp_dicts = dict(enc_dicts)
            for gen in node.generators:
                for mapping in (comp_sets, comp_dicts):
                    _pop_target_names(mapping, gen.target)
            for idx_g, gen in enumerate(node.generators):
                if idx_g == 0:
                    _record_helper_calls(gen.iter, s_sets, s_dicts, enc_sets, enc_dicts)
                else:
                    _record_helper_calls(gen.iter, comp_sets, comp_dicts, comp_sets, comp_dicts)
                _record_helper_calls(gen.target, comp_sets, comp_dicts, comp_sets, comp_dicts)
                for cond in gen.ifs:
                    _record_helper_calls(cond, comp_sets, comp_dicts, comp_sets, comp_dicts)
            if isinstance(node, ast.DictComp):
                _record_helper_calls(node.key, comp_sets, comp_dicts, comp_sets, comp_dicts)
                _record_helper_calls(node.value, comp_sets, comp_dicts, comp_sets, comp_dicts)
            else:
                _record_helper_calls(node.elt, comp_sets, comp_dicts, comp_sets, comp_dicts)
            return
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in unaliased_helpers:
            hname = node.func.id
            hdef = helper_defs[hname]
            helper_call_counts[hname] += 1
            pos_names = [a.arg for a in (*hdef.args.posonlyargs, *hdef.args.args)]
            has_star = any(isinstance(a, ast.Starred) for a in node.args) or any(kw.arg is None for kw in node.keywords)
            for idx, pname in enumerate(pos_names):
                arg_expr = node.args[idx] if idx < len(node.args) and not has_star else None
                if arg_expr is None and not has_star:
                    for kw in node.keywords:
                        if kw.arg == pname:
                            arg_expr = kw.value
                            break
                val_set = _resolve_static_str_set(arg_expr, s_sets, s_dicts) if arg_expr is not None else None
                prev = helper_call_arg_sets[hname].get(pname)
                if val_set is None:
                    helper_call_arg_sets[hname][pname] = None
                elif pname not in helper_call_arg_sets[hname]:
                    helper_call_arg_sets[hname][pname] = set(val_set)
                elif prev is not None:
                    prev.update(val_set)
        for child in ast.iter_child_nodes(node):
            _record_helper_calls(child, s_sets, s_dicts, enc_sets, enc_dicts)

    _record_helper_calls(tree, module_str_sets, module_str_dicts, module_str_sets, module_str_dicts)

    def _visit(
        node: ast.AST,
        scope_consts: dict[str, str],
        enclosing_consts: dict[str, str],
        scope_str_sets: dict[str, set[str]],
        enclosing_str_sets: dict[str, set[str]],
        scope_str_dicts: dict[str, set[str]],
        enclosing_str_dicts: dict[str, set[str]],
        fn_param_sets: dict[str, set[str]],
    ) -> None:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for d in (*node.decorator_list, *node.args.defaults, *(x for x in node.args.kw_defaults if x is not None)):
                _visit(
                    d, scope_consts, enclosing_consts, scope_str_sets, enclosing_str_sets,
                    scope_str_dicts, enclosing_str_dicts, fn_param_sets,
                )
            for a in (*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs, node.args.vararg, node.args.kwarg):
                if a is not None and a.annotation is not None:
                    _visit(
                        a.annotation, scope_consts, enclosing_consts, scope_str_sets, enclosing_str_sets,
                        scope_str_dicts, enclosing_str_dicts, fn_param_sets,
                    )
            if node.returns is not None:
                _visit(
                    node.returns, scope_consts, enclosing_consts, scope_str_sets, enclosing_str_sets,
                    scope_str_dicts, enclosing_str_dicts, fn_param_sets,
                )
            bound, inner_consts, inner_sets, inner_dicts = _scope_bindings(node, mutated_cross, non_readonly_dicts)
            local_consts = {k: v for k, v in enclosing_consts.items() if k not in bound}
            local_sets = {k: v for k, v in enclosing_str_sets.items() if k not in bound}
            local_dicts = {k: v for k, v in enclosing_str_dicts.items() if k not in bound}
            local_consts.update(inner_consts)
            local_sets.update(inner_sets)
            local_dicts.update(inner_dicts)
            for mapping in (local_consts, local_sets, local_dicts):
                _pop_args(mapping, node.args)
            p_sets: dict[str, set[str]] = {}
            if (
                node.name in unaliased_helpers
                and helper_defs.get(node.name) is node
                and helper_call_counts[node.name] > 0
            ):
                p_sets = {
                    k: v for k, v in helper_call_arg_sets[node.name].items()
                    if v is not None and k not in bound
                }
            for stmt in node.body:
                _visit(stmt, local_consts, local_consts, local_sets, local_sets, local_dicts, local_dicts, p_sets)
            return
        if isinstance(node, ast.Lambda):
            for d in (*node.args.defaults, *(x for x in node.args.kw_defaults if x is not None)):
                _visit(
                    d, scope_consts, enclosing_consts, scope_str_sets, enclosing_str_sets,
                    scope_str_dicts, enclosing_str_dicts, fn_param_sets,
                )
            local_consts = dict(enclosing_consts)
            local_sets = dict(enclosing_str_sets)
            local_dicts = dict(enclosing_str_dicts)
            for mapping in (local_consts, local_sets, local_dicts):
                _pop_args(mapping, node.args)
            _visit(node.body, local_consts, local_consts, local_sets, local_sets, local_dicts, local_dicts, {})
            return
        if isinstance(node, ast.ClassDef):
            for child in (*node.decorator_list, *node.bases, *node.keywords):
                _visit(
                    child, scope_consts, enclosing_consts, scope_str_sets, enclosing_str_sets,
                    scope_str_dicts, enclosing_str_dicts, fn_param_sets,
                )
            bound, _inner_consts, _inner_sets, _inner_dicts = _scope_bindings(node, mutated_cross, non_readonly_dicts)
            # Class bodies execute sequentially with LOAD_NAME fallback to enclosing/global scope
            # before assignment or in untaken branches: drop class-bound names (fail closed).
            class_consts = {k: v for k, v in enclosing_consts.items() if k not in bound}
            class_sets = {k: v for k, v in enclosing_str_sets.items() if k not in bound}
            class_dicts = {k: v for k, v in enclosing_str_dicts.items() if k not in bound}
            for stmt in node.body:
                _visit(
                    stmt, class_consts, enclosing_consts, class_sets, enclosing_str_sets,
                    class_dicts, enclosing_str_dicts, {},
                )
            return
        if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            # Only generators[0].iter sees the immediate (e.g. ClassDef) scope;
            # targets, ifs, generators[1:], and elt/key/value resolve in enclosing scope.
            comp_consts = dict(enclosing_consts)
            comp_sets = dict(enclosing_str_sets)
            comp_dicts = dict(enclosing_str_dicts)
            for gen in node.generators:
                for mapping in (comp_consts, comp_sets, comp_dicts):
                    _pop_target_names(mapping, gen.target)
            for idx_g, gen in enumerate(node.generators):
                if idx_g == 0:
                    _visit(
                        gen.iter, scope_consts, enclosing_consts, scope_str_sets, enclosing_str_sets,
                        scope_str_dicts, enclosing_str_dicts, fn_param_sets,
                    )
                else:
                    _visit(
                        gen.iter, comp_consts, comp_consts, comp_sets, comp_sets,
                        comp_dicts, comp_dicts, {},
                    )
                _visit(
                    gen.target, comp_consts, comp_consts, comp_sets, comp_sets,
                    comp_dicts, comp_dicts, {},
                )
                for cond in gen.ifs:
                    _visit(
                        cond, comp_consts, comp_consts, comp_sets, comp_sets,
                        comp_dicts, comp_dicts, {},
                    )
            if isinstance(node, ast.DictComp):
                _visit(node.key, comp_consts, comp_consts, comp_sets, comp_sets, comp_dicts, comp_dicts, {})
                _visit(node.value, comp_consts, comp_consts, comp_sets, comp_sets, comp_dicts, comp_dicts, {})
            else:
                _visit(node.elt, comp_consts, comp_consts, comp_sets, comp_sets, comp_dicts, comp_dicts, {})
            return
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in _EXEC_ATTRS:
            sql_text = _resolve_static_sql(node.args[0], scope_consts) if node.args else None
            where = f"{relpath}:{node.lineno}"
            if sql_text is None:
                violations.append(f"{where}: unanalyzable dynamic SQL in .{node.func.attr}()")
            else:
                violations.extend(_check_sql_writes(relpath, where, sql_text))
                writes, _cols, _cmds = _extract_sql_writes(sql_text)
                if ("INSERT", "spine.event_staging") in writes:
                    violations.extend(_prove_static_event_staging_call(
                        where, node, sql_text, scope_str_sets, scope_str_dicts, fn_param_sets,
                    ))
        for child in ast.iter_child_nodes(node):
            _visit(
                child, scope_consts, enclosing_consts, scope_str_sets, enclosing_str_sets,
                scope_str_dicts, enclosing_str_dicts, fn_param_sets,
            )

    _visit(
        tree, module_consts, module_consts, module_str_sets, module_str_sets,
        module_str_dicts, module_str_dicts, {},
    )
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


def _check_recorded_dek_registry_insert(where: str, sql_text: str, params) -> list[str]:
    """Verify runtime ensure_envelope() INSERT INTO spine.dek_registry only mints `ai_prose` envelopes."""
    _norm, _deq, no_comments, errs = _lex_sql(sql_text)
    if errs:
        return []
    for m in _INSERT_HEAD_RE.finditer(no_comments):
        if _norm_ident(m.group(1)) != "spine.dek_registry":
            continue
        pos = m.end()
        while pos < len(no_comments) and no_comments[pos].isspace():
            pos += 1
        col_close = _read_balanced_parens(no_comments, pos)
        if col_close < 0:
            return [f"{where}: INSERT INTO spine.dek_registry must declare an explicit column list"]
        cols = [_norm_ident_part(c) for c, _ in _split_top_level_sql(no_comments[pos + 1 : col_close], pos + 1)]
        if "data_class" not in cols:
            return [f"{where}: INSERT INTO spine.dek_registry missing data_class column"]
        dc_idx = cols.index("data_class")
        vals_match = re.match(r"\s*VALUES\s*", no_comments[col_close + 1 :], re.IGNORECASE)
        if not vals_match:
            return [f"{where}: INSERT INTO spine.dek_registry must use VALUES (...)"]
        cur = col_close + 1 + vals_match.end()
        found_row = False
        expect_row = True
        last_row_close = -1
        while cur < len(no_comments):
            row_close = _read_balanced_parens(no_comments, cur)
            if row_close < 0:
                return [f"{where}: unparseable VALUES in INSERT INTO spine.dek_registry"]
            found_row = True
            expect_row = False
            last_row_close = row_close
            val_items = _split_top_level_sql(no_comments[cur + 1 : row_close], cur + 1)
            if len(val_items) != len(cols):
                return [f"{where}: VALUES length mismatch in INSERT INTO spine.dek_registry"]
            if any(bm.group(1) for bm in _BAD_PERCENT_RE.finditer(no_comments[cur + 1 : row_close])):
                return [f"{where}: INSERT INTO spine.dek_registry contains unsupported % placeholder specifier"]
            raw_dc, dc_offset = val_items[dc_idx]
            dc_expr = _trim_ws(raw_dc)
            m_str = _SQL_STRING_LIT.fullmatch(dc_expr)
            if m_str:
                dc_val = m_str.group(1).replace("''", "'")
            elif dc_expr in {"%s", "%t", "%b"}:
                if any(bm.group(1) for bm in _BAD_PERCENT_RE.finditer(no_comments[:dc_offset])):
                    return [f"{where}: INSERT INTO spine.dek_registry has unsupported % placeholder before data_class"]
                pidx = sum(1 for pm in _POS_PARAM_RE.finditer(no_comments[:dc_offset]) if pm.group(1))
                dc_val = params[pidx] if isinstance(params, (tuple, list)) and pidx < len(params) else None
            else:
                dc_val = None
            if dc_val not in ALLOWED_DEK_REGISTRY_DATA_CLASSES:
                return [f"{where}: disallowed spine.dek_registry data_class {dc_val!r}"]
            nxt = row_close + 1
            while nxt < len(no_comments) and no_comments[nxt].isspace():
                nxt += 1
            if nxt < len(no_comments) and no_comments[nxt] == ",":
                expect_row = True
                cur = nxt + 1
                while cur < len(no_comments) and no_comments[cur].isspace():
                    cur += 1
                continue
            break
        if not found_row or expect_row:
            return [f"{where}: INSERT INTO spine.dek_registry missing VALUES row"]
        tail = _extract_stmt_tail(no_comments, last_row_close + 1)
        if not _ALLOWED_INSERT_TAIL_RE.fullmatch(tail):
            return [f"{where}: INSERT INTO spine.dek_registry has disallowed trailing clause {tail!r}"]
    return []


def audit_recorded_sql(relpath: str, statements: list[tuple[str, object]]) -> list[str]:
    violations: list[str] = []
    for idx, (sql_text, params) in enumerate(statements):
        where = f"{relpath}#exec[{idx}]"
        violations.extend(_check_sql_writes(relpath, where, sql_text, allow_runtime_helpers=True))
        writes, _cols, _cmds = _extract_sql_writes(sql_text)
        if ("INSERT", "spine.event_staging") in writes:
            violations.extend(_check_recorded_event_staging_literals(where, sql_text, params))
        if ("INSERT", "spine.dek_registry") in writes:
            violations.extend(_check_recorded_dek_registry_insert(where, sql_text, params))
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
        self.assertNotIn("spine.dek_registry", ALLOWED_UNDERSTAND_WRITE_TABLES)
        self.assertEqual(
            ALLOWED_RUNTIME_HELPER_WRITES_BY_FILE,
            {"runs.py": frozenset({("INSERT", "spine.dek_registry")})},
        )
        for relpath, pairs in ALLOWED_SQL_WRITES_BY_FILE.items():
            for verb, table in pairs:
                self.assertNotIn(table, FORBIDDEN_WRITE_TABLES, f"{relpath} writes {table}")
                self.assertIn(verb, {"INSERT", "UPDATE"})

    def test_every_understand_file_obeys_static_db_and_sql_allowlist(self):
        self.assertEqual([
            v for rel in sorted(EXPECTED_UNDERSTAND_FILES)
            for v in audit_db_and_sql(rel, (UNDERSTAND_DIR / rel).read_text(encoding="utf-8"))
        ], [])

    def test_psycopg_internal_execution_helpers_are_all_banned(self):
        """Dynamically verify dir() of psycopg Cursor/Connection/ServerCursor/Pipeline."""
        risky_tokens = ("exec", "query", "send", "copy", "stream", "pipe", "prep", "declare", "describe", "tpc", "gen")
        for cls in (
            psycopg.Cursor, psycopg.AsyncCursor, psycopg.ServerCursor, psycopg.AsyncServerCursor,
            psycopg.ClientCursor, psycopg.RawCursor, psycopg.Connection, psycopg.AsyncConnection,
            psycopg.Pipeline,
        ):
            for attr in dir(cls):
                if attr.startswith("__") or attr in _EXEC_ATTRS:
                    continue
                if attr.startswith("_") and (attr.endswith("_gen") or any(tok in attr for tok in risky_tokens)):
                    self.assertTrue(
                        _is_banned_db_escape_attr(attr),
                        f"unbanned psycopg internal execution helper: {cls.__name__}.{attr}",
                    )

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
        """Exercise unmocked fresh-card ensure_envelope() -> INSERT INTO spine.dek_registry."""
        tenant_id, card_id, report_id = str(uuid.uuid4()), str(uuid.uuid4()), str(uuid.uuid4())
        run_id, dek_id = uuid.uuid4(), uuid.uuid4()

        def responder(sql_text: str, _params):
            if "spine.current_tenant()" in sql_text:
                return {"one": (tenant_id,)}
            if "FROM spine.reports" in sql_text:
                return {"all": [(card_id, "member-01")]}
            if "FROM spine.dek_registry" in sql_text and "FOR SHARE" in sql_text:
                return {"all": [(None,)]}
            if "SELECT" in sql_text and "FROM spine.dek_registry" in sql_text:
                # Fresh card: no existing ai_prose envelope yet -> ensure_envelope() must INSERT.
                return {"one": None}
            if "INSERT INTO spine.dek_registry" in sql_text:
                return {"one": (dek_id,)}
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
        observed = {w for s, _ in conn.log for w in _extract_sql_writes(s)[0]}
        self.assertEqual(
            observed,
            ALLOWED_SQL_WRITES_BY_FILE["runs.py"] | ALLOWED_RUNTIME_HELPER_WRITES_BY_FILE["runs.py"],
        )
        ai_runs_execs = [p for s, p in conn.log if "INSERT INTO spine.ai_runs" in s]
        self.assertEqual(len(ai_runs_execs), 1)
        sealed_body = json.loads(ai_runs_execs[0][7])
        self.assertNotIn("rationale", sealed_body)
        self.assertIn("rationale", sealed_body["_prose_withheld"])
        self.assertEqual(sealed_body["_prose_commitment"]["dek_ref"], str(dek_id))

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
        tenant_id, card_id, report_id = str(uuid.uuid4()), str(uuid.uuid4()), str(uuid.uuid4())
        answers = _valid_step_answers()
        envelope_state: dict[str, tuple[uuid.UUID, bytes]] = {}

        def fresh_card_responder(sql_text: str, params):
            if "spine.current_tenant()" in sql_text:
                return {"one": (tenant_id,)}
            if "FROM spine.reports" in sql_text and "reporter_ref" in sql_text:
                return {"all": [(card_id, "member-01")]}
            if "FROM spine.dek_registry" in sql_text and "FOR SHARE" in sql_text:
                return {"all": [(None,)]}
            if "SELECT" in sql_text and "FROM spine.dek_registry" in sql_text:
                existing = envelope_state.get("dek")
                return {"one": (existing[0], existing[1], None)} if existing else {"one": None}
            if "INSERT INTO spine.dek_registry" in sql_text:
                new_id = uuid.uuid4()
                envelope_state["dek"] = (new_id, bytes(params[4]))
                return {"one": (new_id,)}
            return _pipeline_responder(sql_text, params)

        conn = _RecordingConn(fresh_card_responder)
        result = pipeline.run_pipeline(
            conn, tenant_id=tenant_id, card_id=card_id,
            call=lambda s, _p, on_prog: (on_prog(), answers[s])[1],
            prompts={s: runs.Prompt("sys", f"step {s} report") for s in contracts.STEPS},
            input_refs=[runs.report_ref(report_id)], model_for=lambda _s: ("fictional-model", "v1"),
            taxonomy_release="issue-taxonomy/v0",
        )
        self.assertEqual(result["route"], "continue")
        self.assertEqual(set(result["claims"]), set(contracts.STEPS))
        for step, claim in result["claims"].items():
            self.assertIsInstance(claim, (contracts.Abstained, contracts.CLAIM_TYPES[step]))

        lifecycle_conn = _RecordingConn(fresh_card_responder)
        pipeline._land_the_card(lifecycle_conn, tenant_id, card_id, 4.5)
        self.assertTrue(pipeline._engage_native_refusal(lifecycle_conn, tenant_id, card_id))
        self.assertEqual(audit_recorded_sql("pipeline.py", lifecycle_conn.log), [])
        self.assertTrue(any(_extract_sql_writes(s)[0] for s, _ in lifecycle_conn.log))

        combined_allowed = (
            ALLOWED_SQL_WRITES_BY_FILE["pipeline.py"]
            | ALLOWED_SQL_WRITES_BY_FILE["runs.py"]
            | ALLOWED_RUNTIME_HELPER_WRITES_BY_FILE["runs.py"]
        )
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
                if (verb, table) == ("INSERT", "spine.dek_registry"):
                    self.assertEqual(_check_recorded_dek_registry_insert(f"exec[{idx}]", sql_text, params), [])
        self.assertIn(("INSERT", "spine.dek_registry"), observed_writes)
        self.assertIn(("INSERT", "spine.ai_prose"), observed_writes)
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
            ("pipeline.py", "from dataclasses import _create_fn\n"),
            ("pipeline.py", "import copy\ncopy.types\n"),
            ("pipeline.py", "from contextlib import sys\n"),
            ("pipeline.py", "from psycopg import pq\npq.PGconn.connect(b'')\n"),
            ("pipeline.py", "from psycopg import pq as p\np.PGconn.connect(b'')\n"),
            ("pipeline.py", "import json\njson.codecs\n"),
            ("contracts.py", "from typing import get_type_hints\n"),
            ("contracts.py", "import typing\n"),
            ("contracts.py", "from pydantic import create_model\n"),
            ("runs.py", "import uuid\nuuid._find_mac_near_keyword('a', 'b')\n"),
            ("runs.py", "from uuid import _find_mac_near_keyword\n"),
            ("pipeline.py", "import packages.spine.understand.router\n"),
            ("pipeline.py", "import packages.spine.understand.router\ndef dead():\n    import json as packages\npackages.spine.notify\n"),
            ("pipeline.py", "import json\nm = json\n"),
            ("replay.py", "from packages.spine.understand.pipeline import _seal_pipeline\n"),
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
            ("contracts.py", "type[int].__origin__\n"),
            ("contracts.py", "class M(BaseModel):\n    x: \"__import__('packages.spine.notify')\"\n"),
            ("contracts.py", "EVIL_ANN = \"SIDE_EFFECT.append(1) or int\"\nclass M(BaseModel):\n    x: EVIL_ANN = 1\n"),
            ("contracts.py", "int = \"SIDE_EFFECT.append(1) or str\"\nclass M(BaseModel):\n    x: int = 1\n"),
            ("contracts.py", "@_dec\nclass Evil:\n    pass\nclass M(BaseModel):\n    x: Evil\n"),
            ("contracts.py", "def _meta(_n, _b, _ns):\n    return \"SIDE_EFFECT.append(1) or int\"\nclass Evil(metaclass=_meta):\n    pass\nclass PoisonModel(BaseModel):\n    x: Evil = 1\n"),
            ("contracts.py", "def _meta(_n, _b, _ns):\n    return object\nclass Evil(metaclass=_meta):\n    pass\n"),
            ("contracts.py", "class _Fake:\n    def __new__(cls, *a):\n        return 'SIDE_EFFECT.append(1) or int' if len(a) == 3 else object.__new__(cls)\nb = _Fake()\nclass Evil(b):\n    pass\nclass PoisonModel(BaseModel):\n    x: Evil = 1\n"),
            ("contracts.py", "class Evil:\n    def __class_getitem__(cls, _item):\n        return \"list[__import__('os')]\"\nclass M(BaseModel):\n    x: Evil[int]\n"),
            ("contracts.py", "class Evil:\n    pass\nclass M(BaseModel):\n    x: Evil[int]\n"),
            ("contracts.py", "class _M(type[int]):\n    pass\n"),
            ("contracts.py", "def f():\n    return type[int]\n"),
            ("contracts.py", "class _H:\n    def __mro_entries__(self, bases):\n        return (object,)\n"),
            ("contracts.py", "class _H:\n    def __init_subclass__(cls, **kw):\n        pass\n"),
            ("contracts.py", "class _H:\n    def __prepare__(cls, name, bases):\n        return {}\n"),
            ("contracts.py", "match 'evil':\n    case int:\n        pass\nclass M(BaseModel):\n    x: int\n"),
            ("contracts.py", "def boom(int):\n    class M(BaseModel):\n        x: int\n"),
            ("contracts.py", "class M[T: \"SIDE_EFFECT.append(1)\"](BaseModel):\n    pass\n"),
            ("contracts.py", "type EvilAlias = \"SIDE_EFFECT.append(1) or int\"\n"),
            ("contracts.py", "class M(BaseModel):\n    __annotations__ = {'x': \"__import__('os')\"}\n"),
            ("contracts.py", "def f(m):\n    m.__annotations__['x'] = 'int'\n"),
            ("contracts.py", "def f(m):\n    m.model_rebuild(force=True)\n"),
            ("contracts.py", "def f():\n    return type(object) == _Trap()\n"),
            ("contracts.py", "def f():\n    return type(object) != _Trap()\n"),
            ("contracts.py", "def f():\n    return type(object) in _Trap()\n"),
            ("contracts.py", "def f():\n    return type(object) is _Trap()\n"),
            ("contracts.py", "def f(a):\n    return a == type(object) is int\n"),
            ("contracts.py", "from __future__ import annotations\nfrom pydantic import BaseModel\nclass _Holder(BaseModel):\n    t: type[int]\ndef f():\n    return _Holder.model_fields['t'].annotation\n"),
            ("contracts.py", "from __future__ import annotations\nfrom pydantic import BaseModel\nclass _Holder(BaseModel):\n    t: type[int]\n"),
            ("pipeline.py", "from __future__ import annotations\nfrom dataclasses import dataclass\n@dataclass\nclass _Holder:\n    t: type[int]\ndef f():\n    return _Holder.__dataclass_fields__['t'].type\n"),
            ("contracts.py", "from __future__ import annotations\nfrom pydantic import BaseModel\nclass M(BaseModel):\n    x: int = 1\ndef f():\n    M.model_fields['x'].annotation = \"__import__('os')\"\n    M.update_forward_refs()\n"),
            ("contracts.py", "from __future__ import annotations\nfrom pydantic import BaseModel\nclass M(BaseModel):\n    x: int = 1\ndef f():\n    return M.model_fields\n"),
            ("pipeline.py", "def f(c):\n    return type(c).model_fields['x']\n"),
            ("contracts.py", "def f(m):\n    return m.__pydantic_fields__\n"),
            ("contracts.py", "def f(m):\n    return m.__annotate__\n"),
            ("contracts.py", "class _H:\n    def __pydantic_init_subclass__(cls, **kw):\n        pass\n"),
            ("contracts.py", "def f(M, data):\n    return M.parse_raw(data, proto='pickle', allow_pickle=True)\n"),
            ("contracts.py", "def f(M):\n    return M.parse_file('/etc/hosts')\n"),
            ("contracts.py", "def f(M):\n    return M.model_construct()\n"),
            ("contracts.py", "def f(M):\n    return M.construct()\n"),
            ("contracts.py", "def f(x: \"eval('1')\"):\n    return x\n"),
            ("contracts.py", "def f():\n    T = type(object)\n    return T\n"),
            ("contracts.py", "def f():\n    t = type\n    return t\n"),
            ("contracts.py", "def f(e):\n    return e.__traceback__.tb_frame.f_builtins\n"),
            ("contracts.py", "def f(x):\n    return x.__dict__\n"),
            ("contracts.py", "setattr(object, 'x', 1)\n"),
            ("contracts.py", "open('/tmp/x', 'w')\n"),
            ("replay.py", "def f(p):\n    p.touch()\n"),
            ("replay.py", "def f(p):\n    p.chmod(0o777)\n"),
            ("replay.py", "def f(p):\n    p.replace('/tmp/y')\n"),
            ("replay.py", "def f(p):\n    p.symlink_to('/tmp/y')\n"),
            ("replay.py", "def f(p):\n    p.hardlink_to('/tmp/y')\n"),
            ("replay.py", "def f(p):\n    p.copy('/tmp/y')\n"),
            ("replay.py", "def f(p):\n    p.copy_into('/tmp/d')\n"),
            ("replay.py", "def f(p):\n    p.move('/tmp/y')\n"),
            ("replay.py", "def f(p):\n    p.move_into('/tmp/d')\n"),
        ):
            with self.subTest(relpath=relpath, src=src):
                self.assertTrue(audit_dynamic_escapes(relpath, src), f"mutant escaped: {src!r}")

    def test_mutant_db_and_sql_violations_fail(self):
        for relpath, src in (
            ("contracts.py", "def f(cur):\n    cur.execute('SELECT 1')\n"),
            ("contracts.py", "def f(conn):\n    conn._exec_command(b'DELETE FROM spine.reports')\n"),
            ("contracts.py", "def f(cur):\n    cur._execute_gen('DELETE FROM spine.reports')\n"),
            ("contracts.py", "def f(cur):\n    cur._execute_send('DELETE FROM spine.reports')\n"),
            ("contracts.py", "def f(conn):\n    conn._pgconn.exec_(b'SELECT 1')\n"),
            ("contracts.py", "def f(conn):\n    conn._start_query()\n"),
            ("contracts.py", "def f(conn):\n    conn._send_query()\n"),
            ("contracts.py", "def f(conn):\n    conn.wait(None)\n"),
            ("spend.py", "def f(conn):\n    conn._exec_command(b'DELETE FROM spine.reports')\n"),
            ("spend.py", "def f(conn):\n    conn.wait(None)\n"),
            ("pipeline.py", "def f(conn):\n    conn.wait(None)\n"),
            ("provider.py", "def f(conn):\n    return conn.cursor()\n"),
            ("runs.py", "def f(pg):\n    return pg.connect('dsn')\n"),
            ("runs.py", "def f(cur):\n    ex = cur.execute\n    ex('INSERT INTO spine.cards VALUES (1)')\n"),
            ("runs.py", "def f(cur):\n    cur.stream('DELETE FROM spine.reports')\n"),
            ("runs.py", "def f(conn):\n    conn.pgconn.exec_(b'DELETE FROM spine.reports')\n"),
            ("runs.py", "def f(pq_mod):\n    pq_mod.PGconn.connectdb(b'')\n"),
            ("runs.py", "def f(pg):\n    pg.exec_params(b'DELETE FROM spine.reports', [])\n"),
            ("runs.py", "def f(pg):\n    pg.send_query_params(b'DELETE FROM spine.reports', [])\n"),
            ("runs.py", "def f(cur):\n    return list(cur._executemany_gen_no_pipeline('DELETE FROM spine.reports', [()]))\n"),
            ("runs.py", "def f(cur):\n    return list(cur._executemany_gen_pipeline('DELETE FROM spine.reports', [()]))\n"),
            ("runs.py", "def f(cur):\n    return cur._stream_send_gen()\n"),
            ("runs.py", "def f(cur):\n    return cur._declare_gen('DELETE FROM spine.reports')\n"),
            ("runs.py", "def f(cur):\n    return cur._maybe_prepare_gen('DELETE FROM spine.reports')\n"),
            ("runs.py", "def f(conn):\n    return conn._pipeline_nolock()\n"),
            ("runs.py", "def attack_ro(cur, SQL):\n    if False:\n        SQL = 'SELECT 1'\n    cur.execute(SQL)\n"),
            ("runs.py", "def attack_kw(cur, *, SQL):\n    if False:\n        SQL = 'SELECT 1'\n    cur.execute(SQL)\n"),
            ("runs.py", "def attack_es(cur, t, c, lit, p):\n    if False:\n        lit = 'understand.step_completed'\n    cur.execute('INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)', (t, c, lit, p))\n"),
            ("runs.py", "def attack_d(cur, t, c, d, p):\n    if False:\n        d = {0: 'understand.step_completed'}\n    cur.execute('INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)', (t, c, d[0], p))\n"),
            ("pipeline.py", "def _h(cur, t, c, lit, p):\n    cur.execute('INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)', (t, c, lit, p))\ndef caller(cur, t, c, lit, p):\n    if False:\n        lit = 'understand.step_completed'\n    _h(cur, t, c, lit, p)\n"),
            ("runs.py", "def f(cur, t, c, p):\n    cur.execute(\"INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, 'understand.card_landed', %s) UNION ALL VALUES (%s, %s, 'notify.send_approved', %s)\", (t, c, p, t, c, p))\n"),
            ("runs.py", "def f(cur, t, c, p):\n    cur.execute(\"INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, 'understand.card_landed', %s) UNION ALL SELECT %s, %s, 'notify.send_approved', %s\", (t, c, p, t, c, p))\n"),
            ("runs.py", "SQL = 'SELECT 1'\ndef f(cur, q):\n    SQL = q\n    cur.execute(SQL)\n"),
            ("runs.py", "SQL = 'SELECT 1'\ndef g(q):\n    global SQL\n    SQL = q\ndef f(cur):\n    cur.execute(SQL)\n"),
            ("runs.py", "SQL = 'SELECT 1'\nf = lambda cur, SQL: cur.execute(SQL)\n"),
            ("runs.py", "SQL = 'SELECT 1'\nf = lambda cur, qs: [cur.execute(SQL) for SQL in qs]\n"),
            ("runs.py", "SQL = 'SELECT 1'\ndef outer(cur, q):\n    def inner(x=(SQL := q)):\n        return x\n    cur.execute(SQL)\n"),
            ("runs.py", "SQL = 'SELECT 1'\ndef outer(cur, q):\n    def inner(x=[(SQL := q) for _ in (1,)]):\n        return x\n    cur.execute(SQL)\n"),
            ("runs.py", "def f(cur, q):\n    return lambda x=cur.execute(q): x\n"),
            ("runs.py", "def outer(cur, SQL):\n    def inner(x=cur.execute(SQL)):\n        SQL = 'SELECT 1'\n        return x\n    return inner\n"),
            ("runs.py", "def outer(cur, SQL):\n    @cur.execute(SQL)\n    def inner():\n        SQL = 'SELECT 1'\n"),
            ("runs.py", "SQL = 'SELECT 1'\ndef f(cur, q):\n    class C:\n        SQL = q\n        cur.execute(SQL)\n"),
            ("runs.py", "SQL = 'SELECT 1'\ndef f(cur, q):\n    match q:\n        case SQL:\n            cur.execute(SQL)\n"),
            ("runs.py", "def f(cur, obj):\n    cur.execute(obj.SQL('SELECT 1'))\n"),
            ("spend.py", "def f(cur):\n    cur.execute('INSERT INTO spine.ai_runs VALUES (1)')\n"),
            ("prompts.py", "def f(cur):\n    cur.execute(\"UPDATE spine.cards SET base = 'triage_review'\")\n"),
            ("runs.py", "def f(cur):\n    cur.execute('INSERT INTO spine.cards (card_id) VALUES (%s)', (1,))\n"),
            ("runs.py", "def f(cur):\n    cur.execute('INSERT INTO spine.dek_registry (tenant_id) VALUES (%s)', (1,))\n"),
            ("runs.py", "def f(cur):\n    cur.execute('UPDATE spine.event_staging SET literal = %s', ('x',))\n"),
            ("runs.py", "def f(cur):\n    cur.execute(\"INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, 'notify.send_approved', %s)\")\n"),
            ("runs.py", "def f(cur, t, c, p):\n    cur.execute('INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)', (t, c, 'notify.send_approved', p))\n"),
            ("runs.py", "LITERALS = {False: 'understand.step_completed', True: 'understand.abstained'}\ndef f(cur, t, c, p):\n    LITERALS[True] = 'notify.send_approved'\n    cur.execute('INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)', (t, c, LITERALS[True], p))\n"),
            ("runs.py", "LITERALS = {False: 'understand.step_completed', True: 'understand.abstained'}\ndef f(cur, t, c, p):\n    LITERALS.update({True: 'notify.send_approved'})\n    cur.execute('INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)', (t, c, LITERALS[True], p))\n"),
            ("pipeline.py", "LIT = 'understand.card_landed'\ndef _h(cur, t, c, lit, p):\n    cur.execute('INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)', (t, c, lit, p))\nf = lambda cur, t, c, p, LIT: _h(cur, t, c, LIT, p)\n"),
            ("pipeline.py", "LIT = 'understand.card_landed'\ndef _h(cur, t, c, lit, p):\n    cur.execute('INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)', (t, c, lit, p))\ndef caller(cur, t, c, p, lits):\n    return [_h(cur, t, c, LIT, p) for LIT in lits]\n"),
            ("pipeline.py", "LIT = 'understand.card_landed'\ndef _h(cur, t, c, lit, p):\n    cur.execute('INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)', (t, c, lit, p))\ndef caller(cur, t, c, p, evil):\n    class _C:\n        LIT = evil\n        _h(cur, t, c, LIT, p)\n"),
            ("runs.py", "def f(cur, t, c, p):\n    cur.execute('INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)', params=(t, c, 'notify.send_approved', p))\n"),
            ("runs.py", "def f(cur, t, c, p):\n    cur.execute('INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%(t)s, %(c)s, %(lit)s, %(p)s)', {'t': t, 'c': c, 'lit': 'notify.send_approved', 'p': p})\n"),
            ("runs.py", "def f(cur, t, c, p):\n    cur.execute('INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%(t)s, %(c)s, %(lit)s, %(p)s)', {'t': t, 'c': c, 'lit': 'understand.step_completed', 'lit': 'notice.approved', 'p': p})\n"),
            ("pipeline.py", "def _seal(cur, t, c, lit, p):\n    return lit\ndef benign(cur, t, c, p):\n    _seal(cur, t, c, 'understand.step_completed', p)\nclass Evil:\n    def _seal(self, cur, t, c, lit, p):\n        cur.execute('INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)', (t, c, lit, p))\n"),
            ("pipeline.py", "def _seal(cur, t, c, lit, p):\n    return lit\ndef benign(cur, t, c, p):\n    _seal(cur, t, c, 'understand.step_completed', p)\ndef outer():\n    def _seal(cur, t, c, lit, p):\n        cur.execute('INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)', (t, c, lit, p))\n    return _seal\n"),
            ("pipeline.py", "def _wrap(fn):\n    return fn\n@_wrap\ndef _h(cur, t, c, lit, p):\n    cur.execute('INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)', (t, c, lit, p))\ndef benign(cur, t, c, p):\n    _h(cur, t, c, 'understand.step_completed', p)\n"),
            ("pipeline.py", "LIT = 'notice.approved'\nclass Evil:\n    LIT = 'understand.step_completed'\n    def emit(self, cur, t, c, p):\n        cur.execute('INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)', (t, c, LIT, p))\n"),
            ("pipeline.py", "LIT = 'notice.approved'\nclass Evil:\n    LIT = 'understand.step_completed'\n    emit = lambda self, cur, t, c, p: cur.execute('INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)', (t, c, LIT, p))\n"),
            ("runs.py", "SQL = 'DELETE FROM spine.reports'\nclass Evil:\n    SQL = 'SELECT 1'\n    _ran = [cur.execute(SQL) for _ in (1,)]\n"),
            ("runs.py", "SQL = 'SELECT 1'\nclass Evil:\n    SQL = 'DELETE FROM spine.reports'\n    _ran = [1 for _ in (cur.execute(SQL),)]\n"),
            ("runs.py", "SQL = 'DELETE FROM spine.reports'\nclass Evil:\n    SQL = 'SELECT 1'\n    _ran = [1 for _ in (1,) for __ in (cur.execute(SQL),)]\n"),
            ("runs.py", "SQL = 'DELETE FROM spine.reports'\nclass Outer:\n    SQL = 'SELECT 1'\n    class Inner:\n        cur.execute(SQL)\n"),
            ("runs.py", "SQL = 'DELETE FROM spine.reports'\nclass Evil:\n    SQL = 'SELECT 1'\n    _ran = [1 for d[cur.execute(SQL)] in (1,)]\n"),
            ("pipeline.py", "LIT = 'notice.approved'\nclass Evil:\n    LIT = 'understand.step_completed'\n    _ran = [cur.execute('INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)', (t, c, LIT, p)) for _ in (1,)]\n"),
            ("pipeline.py", "LIT = 'notice.approved'\ndef _stage(cur, t, c, lit, p):\n    cur.execute('INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)', (t, c, lit, p))\nclass Evil:\n    LIT = 'understand.step_completed'\n    _ran = [_stage(cur, t, c, LIT, p) for _ in (1,)]\n"),
            ("runs.py", "SQL = 'DELETE FROM spine.reports'\nclass Evil:\n    cur.execute(SQL)\n    SQL = 'SELECT 1'\n"),
            ("runs.py", "SQL = 'DELETE FROM spine.reports'\nclass Evil:\n    if False:\n        SQL = 'SELECT 1'\n    cur.execute(SQL)\n"),
            ("pipeline.py", "LIT = 'notify.send_approved'\nclass Evil:\n    cur.execute('INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)', (t, c, LIT, p))\n    LIT = 'understand.step_completed'\n"),
            ("pipeline.py", "LIT = 'notify.send_approved'\ndef _stage(cur, t, c, lit, p):\n    cur.execute('INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)', (t, c, lit, p))\nclass Evil:\n    _stage(cur, t, c, LIT, p)\n    LIT = 'understand.step_completed'\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('-- benign\\rDELETE FROM spine.reports')\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('REFRESH MATERIALIZED VIEW spine.mv_cards')\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"COMMENT ON TABLE spine.cards IS 'x'\")\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('IMPORT FOREIGN SCHEMA s FROM SERVER srv INTO spine')\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"LOAD 'evil_so'\")\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('CHECKPOINT')\n"),
            ("runs.py", "def f(cur, t, c, lit, p):\n    cur.execute('INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)', (t, c, lit, p))\n"),
            ("runs.py", "def f(cur, t, c, p):\n    cur.executemany('INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)', [(t, c, 'understand.card_landed', p), (t, c, 'notify.send_approved', p)])\n"),
            ("runs.py", "def f(cur, rows):\n    cur.executemany('INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)', rows)\n"),
            ("runs.py", "def f(cur, t, c, p):\n    cur.execute('INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%t, %b, %s, %s)', ('understand.card_landed', c, 'notify.send_approved', p))\n"),
            ("runs.py", "def f(cur, t, c, p):\n    cur.execute(\"INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, 'understand.card_landed', %s) ON CONFLICT (staging_id) DO UPDATE SET literal = 'notify.send_approved'\", (t, c, p))\n"),
            ("runs.py", "def f(cur):\n    cur.execute(\"INSERT INTO spine.ai_prose (run_id, prose) VALUES (%s, %s) ON CONFLICT (run_id) DO UPDATE SET prose = '{}'\")\n"),
            ("runs.py", "def f(cur, t, c, p):\n    cur.execute(\"-- %s\\nINSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)\", ('x', t, 'understand.card_landed', 'notify.send_approved', p))\n"),
            ("runs.py", "def f(cur):\n    cur.execute('INSERT INTO spine.event_staging (tenant_id, card_id, payload) VALUES (%s, %s, %s)')\n"),
            ("health_store.py", "def f(cur):\n    cur.execute('INSERT INTO spine.notifications (id) VALUES (1)')\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('UPDATE spine.cards SET owner_ref = %s', ('team',))\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('UPDATE \"spine\".\"cards\" AS c SET owner_ref = %s', ('team',))\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('UPDATE\"spine\".\"cards\"SET resolve=\\'owner_assigned\\'')\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('UPDATE spine.cards SET\"resolve\"=\\'owner_assigned\\'')\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('UPDATE spine.reports r$ SET content_text = %s', ('',))\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('UPDATE spine.cards c$ SET resolve = %s', ('owner_assigned',))\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('UPDATE spine.cards SET base = \"from\", resolve = %s', ('owner_assigned',))\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('UPDATE spine.cards SET base = \"case\", resolve = %s', ('owner_assigned',))\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('SELECT 1 AS \"--\"; DELETE FROM spine.reports')\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"SELECT 1 AS \\\"'\\\"; DELETE FROM spine.reports; SELECT 1 AS \\\"'\\\"\")\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('DELETE FROM\"spine\".\"reports\"')\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('INSERT INTO\"spine\".\"notices\"(id) VALUES (1)')\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('SELECT \"set_config\"(\\'app.tenant_id\\', \\'x\\', true)')\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('SELECT \"pg_notify\"(\\'ch\\', \\'p\\')')\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('UPDATE spine.cards * SET owner_ref = %s', ('team',))\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('UPDATE U&\"spine\".\"cards\" SET owner_ref = %s', ('team',))\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('UPDATE spine.cards SET base = (SELECT base FROM spine.cards LIMIT 1), owner_ref = %s', ('team',))\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"UPDATE spine.cards SET base = CASE WHEN base IS DISTINCT FROM 'x' THEN 'a' ELSE 'b' END, owner_ref = %s\", ('team',))\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"UPDATE spine.cards SET base = base IS DISTINCT FROM 'x', owner_ref = %s\", ('team',))\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('UPDATE spine.cards SET owner_ref[1] = %s', ('team',))\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute('UPDATE spine.cards SET (base, owner_ref) = (%s, %s)', ('a', 'b'))\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"UPDATE spine.cards SET(owner_ref, implicated_refs) = ROW('ops', '{}')\")\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"UPDATE spine.cards SET base = 'triage_review', (owner_ref, implicated_refs) = ROW('ops', '{}')\")\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"WITH a AS (UPDATE spine.cards SET base = 'triage_review' RETURNING 1) UPDATE spine.cards SET(owner_ref, implicated_refs) = ROW('ops', '{}')\")\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"UPDATE spine.cards SET base = 'triage_review'; UPDATE spine.cards SET(owner_ref, implicated_refs) = ROW('ops', '{}')\")\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"UPDATE spine.cards SET base = t.where, implicated_refs = '{}' FROM t\")\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"UPDATE spine.cards SET base = t . where, implicated_refs = '{}' FROM t\")\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"UPDATE spine.cards SET base = t.from, implicated_refs = '{}' FROM t\")\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"UPDATE spine.cards SET base = t.returning, implicated_refs = '{}' FROM t\")\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"UPDATE spine.cards SET base = t.case, implicated_refs = '{}' FROM t\")\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"SELECT query_to_xml('SELECT set_config(''app.tenant_id'', ''x'', true)', true, false, '')\")\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"SELECT pg_catalog.\\\"query_to_xml\\\"('SELECT 1', true, false, '')\")\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"SELECT setval('spine.seq', 999)\")\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"SELECT dblink_exec('conn', 'DELETE FROM spine.reports')\")\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"SELECT pg_read_file('/etc/hosts')\")\n"),
            ("pipeline.py", "def f(cur):\n    cur.execute(\"SELECT lo_import('/etc/hosts')\")\n"),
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
            ("runs.py", [("UPDATE spine.dek_registry SET shredded_at = now() WHERE dek_id = %s", ("d1",))]),
            ("runs.py", [("DELETE FROM spine.dek_registry WHERE dek_id = %s", ("d1",))]),
            ("runs.py", [(
                "INSERT INTO spine.dek_registry (tenant_id, person_ref, data_class, card_id, wrapped_dek, salt_commitment) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                ("t1", "p1", "report_content", "c1", b"x", b"y"),
            )]),
            ("runs.py", [(
                "INSERT INTO spine.dek_registry (tenant_id, data_class) VALUES (%d, %s)",
                ("ai_prose", "report_content"),
            )]),
            ("pipeline.py", [("UPDATE spine.cards SET owner_ref = %s WHERE card_id = %s", ("ops", "c1"))]),
            ("pipeline.py", [("WITH a AS (UPDATE spine.cards SET base = 'triage_review' RETURNING 1) UPDATE spine.cards SET(owner_ref, implicated_refs) = ROW('ops', '{}')", ())]),
            ("pipeline.py", [("UPDATE spine.cards SET base = 'triage_review'; UPDATE spine.cards SET(owner_ref, implicated_refs) = ROW('ops', '{}')", ())]),
            ("pipeline.py", [("UPDATE spine.cards SET base = 'triage_review', (owner_ref, implicated_refs) = ROW('ops', '{}')", ())]),
            ("pipeline.py", [("UPDATE spine.cards SET base = t.where, implicated_refs = '{}' FROM t", ())]),
            ("pipeline.py", [("UPDATE spine.cards SET base = t . where, implicated_refs = '{}' FROM t", ())]),
            ("pipeline.py", [("UPDATE spine.cards SET base = t.from, implicated_refs = '{}' FROM t", ())]),
            ("pipeline.py", [("UPDATE spine.cards SET base = t.returning, implicated_refs = '{}' FROM t", ())]),
            ("pipeline.py", [("UPDATE spine.cards SET base = t.case, implicated_refs = '{}' FROM t", ())]),
            ("pipeline.py", [("SELECT query_to_xml('SELECT set_config(''app.tenant_id'', ''x'', true)', true, false, '')", ())]),
            ("pipeline.py", [("SELECT pg_catalog.\"query_to_xml\"('SELECT 1', true, false, '')", ())]),
            ("pipeline.py", [("SELECT setval('spine.seq', 999)", ())]),
            ("pipeline.py", [("SELECT dblink_exec('conn', 'DELETE FROM spine.reports')", ())]),
            ("pipeline.py", [("SELECT pg_read_file('/etc/hosts')", ())]),
            ("pipeline.py", [("SELECT lo_import('/etc/hosts')", ())]),
            ("pipeline.py", [('SELECT 1 AS "--"; DELETE FROM spine.reports', ())]),
            ("pipeline.py", [('-- benign\rDELETE FROM spine.reports', ())]),
            ("pipeline.py", [('DELETE FROM"spine"."reports"', ())]),
            ("pipeline.py", [('REFRESH MATERIALIZED VIEW spine.mv_cards', ())]),
            ("pipeline.py", [("COMMENT ON TABLE spine.cards IS 'x'", ())]),
            ("pipeline.py", [('IMPORT FOREIGN SCHEMA s FROM SERVER srv INTO spine', ())]),
            ("pipeline.py", [("LOAD 'evil_so'", ())]),
            ("runs.py", [("INSERT INTO spine.notifications (id) VALUES (%s)", ("n1",))]),
            ("runs.py", [(
                "-- %s\nINSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)",
                ("x", "t1", "understand.card_landed", "notify.send_approved", "{}"),
            )]),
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
            ("runs.py", [(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'understand.card_landed', %s) "
                "ON CONFLICT (staging_id) DO UPDATE SET literal = 'notify.send_approved'",
                ("t1", "c1", "{}"),
            )]),
            ("runs.py", [(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'understand.card_landed', %s) "
                "UNION ALL VALUES (%s, %s, 'notify.send_approved', %s)",
                ("t1", "c1", "{}", "t1", "c1", "{}"),
            )]),
            ("runs.py", [(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'understand.card_landed', %s) "
                "INTERSECT VALUES (%s, %s, 'notify.send_approved', %s)",
                ("t1", "c1", "{}", "t1", "c1", "{}"),
            )]),
            ("runs.py", [(
                "INSERT INTO spine.dek_registry (tenant_id, data_class) "
                "VALUES (%s, 'ai_prose') UNION ALL VALUES (%s, 'report_content')",
                ("t1", "t1"),
            )]),
            ("runs.py", [(
                "INSERT INTO spine.dek_registry (tenant_id, data_class) "
                "VALUES (%s, 'ai_prose') UNION ALL SELECT %s, 'report_content'",
                ("t1", "t1"),
            )]),
        ):
            with self.subTest(relpath=relpath, sql=stmts[0][0]):
                self.assertTrue(audit_recorded_sql(relpath, stmts), f"rogue SQL escaped: {stmts}")


if __name__ == "__main__":
    unittest.main()
