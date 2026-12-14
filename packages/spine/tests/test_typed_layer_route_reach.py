"""Phase 3 (§7 OWED, P3-3): zero-DB route-wide typed-layer reachability check.

Enforces the product promise in 3_Engineering.md §7:
    "No path from raw outside content to an action except through the typed layer"

Design: **fail-closed positive closure** (clean-slate v2).
1. Sound AST & Module Indexer:
   - Recursively indexes ALL functions, async functions, classes, nested functions,
     lambdas, imports, and assignments inside EVERY compound statement (`if`, `for`,
     `async for`, `while`, `with`, `async with`, `try`, `except*`/`TryStar`,
     `match`/`case`), preserving multi-branch definitions without overwrite.
   - Fails closed on any unresolved intra-package (`packages.spine.*`) call target.
   - Enforces a closed positive allowlist of external (stdlib + third-party)
     imports across every reachable module (including cross-module re-exports),
     plus positive `os.*` and `sys.*` attribute allowlists.
   - Bans dynamic code execution & reflection (`eval`, `exec`, `compile`,
     `__import__`, `globals`, `locals`, `vars`, `setattr`, `delattr`, forbidden
     dunders and `sys.modules` via both `ast.Attribute` and `getattr(...)`).
2. Sound Fixed-Point Dataflow & SQL Analysis:
   - Explicit `TOP` (unknown/dynamic) lattice element for string abstract values.
   - Non-constant reassignment, `.replace()` / `.format()` / `%` / f-string /
     t-string / `.encode()` / `.decode()` / `.join()` with any `TOP` operand, or
     joining a constant call site with a dynamic call site yields `TOP`.
   - Fixed-point iteration runs to convergence (no hardcoded hop cap).
   - Detects SQL execution across direct calls, bound method aliases
     (`ex = cur.execute; ex(q)`), `getattr(cur, 'execute')(q)`, and `pgconn.*`.
   - Rejects ALL dynamic SQL (`TOP`) and enforces a positive per-surface write
     table/column allowlist on static SQL.
3. Complete FastAPI / Starlette / Pydantic Execution-Surface Audit:
   - Audits `app.openapi` override, built-in doc routes, `lifespan` (`__aenter__`
     and `__aexit__`), `on_startup`/`on_shutdown`, app/router/route/mount
     middleware (plus bound `args`/`kwargs`), `exception_handlers`,
     `dependency_overrides`, `functools.partial` bound args/kwargs, module-level
     callable constructor args, closure-captured callables, `NewType.__supertype__`,
     `Field(discriminator=Discriminator(fn))`, ALL methods & Pydantic hooks on
     referenced/returned `BaseModel` and `Response` classes, dependency execution
     order (`require_operator` must precede any action-reaching dep/handler),
     strict typed models (`extra='forbid'`, no `Any`, no `before`/`plain`/`wrap`
     validators in `Annotated` or `__pydantic_decorators__`), and canonical
     `HTTPException` with literal-only arguments on `member_surface` `BUTTONS`.
4. `packages/spine/understand/` Isolation Audit:
   - Enforces closed external imports, zero dynamic SQL, zero action-plane calls,
     and strict write-table/column allowlist (`cards.base`, `cards.overlay` only).
"""
from __future__ import annotations

import ast
import collections.abc
import dataclasses
import functools
import importlib.util
import inspect
import os
import pathlib
import re
import sys
import textwrap
import types
import typing
import unittest
from collections.abc import Callable
from typing import Any, Literal, NamedTuple

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import pydantic
from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi import exception_handlers as fastapi_exception_handlers
from fastapi.routing import APIRoute, APIRouter, APIWebSocketRoute
from fastapi.staticfiles import StaticFiles
from fastapi.utils import generate_unique_id as fastapi_default_generate_unique_id
from pydantic import BaseModel, ConfigDict, Discriminator, Field
from starlette.applications import Starlette
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware import Middleware
from starlette.middleware.exceptions import ExceptionMiddleware as StarletteExceptionMiddleware
from starlette.responses import Response as StarletteResponse
from starlette.routing import BaseRoute, Mount, Route, Router as StarletteRouter, WebSocketRoute

SPINE_ROOT = REPO_ROOT / "packages" / "spine"
SPINE_PREFIX = "packages.spine"

_TRY_STAR_TYPE: tuple[type, ...] = (ast.TryStar,) if hasattr(ast, "TryStar") else ()
_TEMPLATE_STR_TYPE: tuple[type, ...] = (ast.TemplateStr,) if hasattr(ast, "TemplateStr") else ()
_TYPE_ALIAS_TYPE: tuple[type, ...] = (
    (typing.TypeAliasType,) if hasattr(typing, "TypeAliasType") else ()
)

# ---------------------------------------------------------------------------
# Positive-closure policy tables
# ---------------------------------------------------------------------------

# External (non-packages.spine) modules unconditionally allowed in reachable API
# modules. Anything outside this closed set (and the tiny scoped sets below) is
# rejected fail-closed (closing uncataloged stdlib/3p sinks in one stroke).
ALLOWED_EXTERNAL_MODULES: frozenset[str] = frozenset({
    "__future__",
    "base64",
    "collections",
    "collections.abc",
    "contextlib",
    "copy",
    "dataclasses",
    "datetime",
    "decimal",
    "email",  # RFC-2045 Content-Type parsing in api/json_strict.py; only email.message allowed
    "email.message",
    "enum",
    "hashlib",
    "hmac",
    "html",
    "http",
    "ipaddress",
    "json",
    "logging",  # attribute-restricted by ALLOWED_LOGGING_ATTRS (no FileHandler/config/handlers)
    "math",
    "os",  # attribute-restricted by ALLOWED_OS_ATTRS & ALLOWED_OS_ENVIRON_ATTRS
    "pathlib",  # attribute/method-restricted by ALLOWED_PATHLIB_ATTRS & ALLOWED_PATH_METHODS
    "re",
    "secrets",
    "stat",
    "sys",  # attribute-restricted by ALLOWED_SYS_ATTRS
    "time",
    "typing",
    "unicodedata",
    "urllib",
    "urllib.parse",
    "uuid",
    "zoneinfo",
    # psycopg3
    "psycopg",
    "psycopg.errors",
    "psycopg.pq",
    "psycopg.rows",
    "psycopg.types",
    "psycopg.types.json",
    # pydantic v2
    "pydantic",
    "pydantic.config",
    "pydantic.fields",
    "pydantic.functional_serializers",
    "pydantic.functional_validators",
    "pydantic.main",
    "pydantic.networks",
    "pydantic.types",
    # fastapi / starlette
    "fastapi",
    "fastapi.background",
    "fastapi.concurrency",
    "fastapi.datastructures",
    "fastapi.encoders",
    "fastapi.exception_handlers",
    "fastapi.exceptions",
    "fastapi.params",
    "fastapi.requests",
    "fastapi.responses",
    "fastapi.routing",
    "fastapi.security",
    "fastapi.staticfiles",
    "fastapi.status",
    "starlette",
    "starlette.background",
    "starlette.concurrency",
    "starlette.datastructures",
    "starlette.exceptions",
    "starlette.middleware",
    "starlette.middleware.base",
    "starlette.requests",
    "starlette.responses",
    "starlette.routing",
    "starlette.staticfiles",
    "starlette.status",
    "starlette.types",
    "starlette.websockets",
})

# Specific safe symbols allowed from otherwise-restricted modules.
ALLOWED_EXTERNAL_SYMBOLS: dict[str, frozenset[str]] = {
    "functools": frozenset({
        "cache",
        "cmp_to_key",
        "lru_cache",
        "partial",
        "reduce",
        "update_wrapper",
        "wraps",
    }),
    "threading": frozenset({"Event", "Lock", "RLock"}),
    "types": frozenset({"MappingProxyType"}),
    "urllib.request": frozenset({"parse_http_list"}),
}

# Scoped module-specific external imports (strictly gated by owning module + surface).
OIDC_MODULES: frozenset[str] = frozenset({"packages.spine.api.oidc"})
OIDC_EXTRA_IMPORTS: frozenset[str] = frozenset({"urllib.request", "urllib.error"})

UNDERSTAND_NET_MODULES: frozenset[str] = frozenset({
    "packages.spine.understand.client",
    "packages.spine.understand.pipeline",
})
UNDERSTAND_EXTRA_IMPORTS: frozenset[str] = frozenset({
    "http.client",
    "socket",
    "threading",
})

# Scoped external imports audited on operator-authenticated modules only.
OPERATOR_SCOPED_IMPORTS: dict[str, frozenset[str]] = {
    "packages.spine.api.oidc": frozenset({"urllib.error", "urllib.request"}),
    "packages.spine.notify.confession": frozenset({"threading"}),
    "packages.spine.notify.wire_transport": frozenset({"socket"}),
    "packages.spine.proof.verify": frozenset({"subprocess", "tempfile"}),
    "packages.spine.store.anchor": frozenset({"subprocess", "tempfile"}),
    "packages.spine.understand.client": frozenset({"http.client", "socket", "threading"}),
    "packages.spine.understand.pipeline": frozenset({"threading"}),
}

# Scoped external imports for CLI/worker-only modules (never reachable from API routes).
NON_API_SCOPED_IMPORTS: dict[str, frozenset[str]] = {
    "packages.spine.operations.alert_port": frozenset({"socket"}),
    "packages.spine.operations.beat_watch": frozenset({"argparse", "fcntl", "sqlite3"}),
    "packages.spine.proof.tsa": frozenset({"argparse", "shutil", "subprocess", "tempfile", "urllib.request"}),
    "packages.spine.triage.handoff_fake": frozenset({"sqlite3"}),
    "packages.spine.worker": frozenset({"argparse", "inspect", "signal", "subprocess", "tempfile"}),
}

ALLOWED_OS_ATTRS: frozenset[str] = frozenset({
    "PathLike",
    "altsep",
    "environ",
    "fsdecode",
    "fsencode",
    "fspath",
    "getenv",
    "linesep",
    "path",
    "sep",
})

ALLOWED_OS_ENVIRON_ATTRS: frozenset[str] = frozenset({
    "copy",
    "get",
    "items",
    "keys",
    "values",
})

ALLOWED_LOGGING_ATTRS: frozenset[str] = frozenset({
    "CRITICAL",
    "DEBUG",
    "ERROR",
    "INFO",
    "Logger",
    "NOTSET",
    "WARN",
    "WARNING",
    "getLogger",
})

ALLOWED_PATHLIB_ATTRS: frozenset[str] = frozenset({
    "Path",
    "PurePath",
    "PurePosixPath",
    "PureWindowsPath",
})

# Closed positive set of read-only pathlib.Path attributes/methods permitted on API/understand surfaces.
ALLOWED_PATH_METHODS: frozenset[str] = frozenset({
    "absolute",
    "anchor",
    "as_posix",
    "as_uri",
    "drive",
    "exists",
    "is_absolute",
    "is_dir",
    "is_file",
    "is_symlink",
    "joinpath",
    "name",
    "parent",
    "parents",
    "parts",
    "read_bytes",
    "read_text",
    "relative_to",
    "resolve",
    "root",
    "stat",
    "stem",
    "suffix",
    "suffixes",
    "with_name",
    "with_stem",
    "with_suffix",
})

# Path filesystem mutation method names forbidden on unauthenticated surfaces even on untyped params.
FORBIDDEN_UNAUTH_PATH_MUTATORS: frozenset[str] = frozenset({
    "chmod",
    "copy_into",
    "hardlink_to",
    "lchmod",
    "mkdir",
    "move",
    "open",
    "rename",
    "rmdir",
    "symlink_to",
    "touch",
    "unlink",
    "write_bytes",
    "write_text",
})

_UNBOUND_CONTAINER_MUTATORS: frozenset[str] = frozenset({
    "__delitem__",
    "__ior__",
    "__setitem__",
    "add",
    "append",
    "clear",
    "discard",
    "extend",
    "insert",
    "pop",
    "popitem",
    "remove",
    "setdefault",
    "update",
})

_UNBOUND_PATH_MUTATORS: frozenset[str] = frozenset({
    "chmod",
    "copy",
    "copy_into",
    "hardlink_to",
    "lchmod",
    "mkdir",
    "move",
    "open",
    "rename",
    "replace",
    "rmdir",
    "symlink_to",
    "touch",
    "unlink",
    "write_bytes",
    "write_text",
})

ALLOWED_SYS_ATTRS: frozenset[str] = frozenset({"exc_info"})

FORBIDDEN_BUILTINS: frozenset[str] = frozenset({
    "__builtins__",
    "__import__",
    "breakpoint",
    "compile",
    "delattr",
    "eval",
    "exec",
    "globals",
    "locals",
    "setattr",
    "vars",
})

# Closed positive set of pure/safe Python builtins permitted as unresolved ast.Name calls.
SAFE_BUILTIN_CALLS: frozenset[str] = frozenset({
    "abs", "all", "any", "ascii", "bin", "bool", "bytearray", "bytes",
    "callable", "chr", "classmethod", "complex", "dict", "dir", "divmod",
    "enumerate", "filter", "float", "format", "frozenset", "hasattr", "hash",
    "hex", "id", "int", "isinstance", "issubclass", "iter", "len", "list",
    "map", "max", "memoryview", "min", "next", "object", "oct", "ord", "pow",
    "print", "property", "range", "repr", "reversed", "round", "set", "slice",
    "sorted", "staticmethod", "str", "sum", "super", "tuple", "type", "zip",
    # Standard built-in exception constructors
    "ArithmeticError", "AssertionError", "AttributeError", "BaseException",
    "BaseExceptionGroup",
    "BlockingIOError", "BrokenPipeError", "BufferError", "BytesWarning",
    "ChildProcessError", "ConnectionAbortedError", "ConnectionError",
    "ConnectionRefusedError", "ConnectionResetError", "DeprecationWarning",
    "EOFError", "Exception", "ExceptionGroup", "FileExistsError",
    "FileNotFoundError", "FloatingPointError", "FutureWarning",
    "GeneratorExit", "IOError", "ImportError", "ImportWarning", "IndexError",
    "InterruptedError", "IsADirectoryError", "KeyError", "LookupError",
    "MemoryError", "ModuleNotFoundError", "NameError", "NotADirectoryError",
    "NotImplementedError", "OSError", "OverflowError", "PermissionError",
    "ProcessLookupError", "RecursionError", "ReferenceError", "ResourceWarning",
    "RuntimeError", "RuntimeWarning", "StopAsyncIteration", "StopIteration",
    "SyntaxError", "SyntaxWarning", "SystemError", "TimeoutError", "TypeError",
    "UnboundLocalError", "UnicodeDecodeError", "UnicodeEncodeError",
    "UnicodeError", "UnicodeTranslateError", "UnicodeWarning", "UserWarning",
    "ValueError", "Warning", "ZeroDivisionError",
})

# Exact stock FastAPI / Starlette exception handlers skipped by identity (NEVER by __module__).
_STOCK_EXCEPTION_HANDLERS: tuple[Any, ...] = tuple(
    fn
    for fn in (
        getattr(fastapi_exception_handlers, "http_exception_handler", None),
        getattr(fastapi_exception_handlers, "request_validation_exception_handler", None),
        getattr(fastapi_exception_handlers, "websocket_request_validation_exception_handler", None),
        getattr(StarletteExceptionMiddleware, "http_exception", None),
    )
    if fn is not None
)

FORBIDDEN_DUNDER_ATTRS: frozenset[str] = frozenset({
    "__base__",
    "__bases__",
    "__builtins__",
    "__call__",
    "__class__",
    "__closure__",
    "__code__",
    "__delattr__",
    "__delete__",
    "__delitem__",
    "__dict__",
    "__func__",
    "__get__",
    "__getattribute__",
    "__globals__",
    "__import__",
    "__init_subclass__",
    "__loader__",
    "__mro__",
    "__new__",
    "__reduce__",
    "__reduce_ex__",
    "__self__",
    "__set__",
    "__setattr__",
    "__setitem__",
    "__spec__",
    "__subclasses__",
    "__traceback__",
})

# Frame / generator / coroutine / traceback introspection attributes that expose f_builtins / f_globals (P0-1).
FORBIDDEN_FRAME_ATTRS: frozenset[str] = frozenset({
    "ag_frame",
    "cr_frame",
    "f_back",
    "f_builtins",
    "f_code",
    "f_globals",
    "f_locals",
    "gi_frame",
    "tb_frame",
    "tb_next",
})

# Safe explicit `getattr` dunder exceptions verified in live packages/spine.
ALLOWED_GETATTR_DUNDERS: frozenset[str] = frozenset({"__pydantic_private__"})

SQL_EXEC_METHODS: frozenset[str] = frozenset({
    "copy",
    "exec_",
    "exec_params",
    "exec_prepared",
    "execute",
    "executemany",
    "pipeline",
    "prepare",
    "put_copy_data",
    "send_prepare",
    "send_query",
    "send_query_params",
    "send_query_prepared",
    "stream",
})

# Canonical operator authentication dependency.
CANONICAL_OPERATOR_AUTH = "packages.spine.api.session.require_operator"

# Canonical read-only strict-JSON validator dependency (returns None; body still statically traced).
CANONICAL_STRICT_JSON_DEP = "packages.spine.api.json_strict.require_strict_json"

# Action-plane modules: unreachable from unauthenticated/outside routes,
# pre-auth dependencies, middleware, hooks, and understand/.
ACTION_MODULE_PREFIXES: tuple[str, ...] = (
    "packages.spine.assign",
    "packages.spine.escalation",
    "packages.spine.notify",
    "packages.spine.page_delivery",
    "packages.spine.paging",
    "packages.spine.protect",
    "packages.spine.route",
    "packages.spine.triage",
    "packages.spine.understand",
    "packages.spine.verification",
    "packages.spine.worker",
    "packages.spine.workorder",
)

# Narrow, explicitly audited non-action helpers inside action-prefix modules that
# live outside/public/webhook routes or understand/ legitimately call.
NON_ACTION_ALLOWLIST_IN_ACTION_PREFIXES: frozenset[str] = frozenset({
    # Sealed appeal answer SQL helper & Floor-4 appeal clock start on reporter appeal
    "packages.spine.escalation._sealed_answer_row_sql",
    "packages.spine.escalation.start_appeal_clock",
    # Webhook DLR, notice page verification & deterministic member email opt-out
    "packages.spine.notify.compose.artifact_hash",
    "packages.spine.notify.dispatch.EpochStale",
    "packages.spine.notify.dispatch._require_fictional",
    "packages.spine.notify.locking.lock_notice_parent",
    "packages.spine.notify.send.BrokenSeal",
    "packages.spine.notify.send.ForeignSeal",
    "packages.spine.notify.send.LegacySeal",
    "packages.spine.notify.send.MalformedSeal",
    "packages.spine.notify.send._canonical_email_ref",
    "packages.spine.notify.send._dlr_row",
    "packages.spine.notify.send._hash_ref",
    "packages.spine.notify.send._log",
    "packages.spine.notify.send._move",
    "packages.spine.notify.send._seal",
    "packages.spine.notify.send._stop_key",
    "packages.spine.notify.send._stop_keys",
    "packages.spine.notify.send._stop_mac",
    "packages.spine.notify.send._suppress_endpoint",
    "packages.spine.notify.send.read_email_stop_token",
    "packages.spine.notify.send.record_dlr",
    "packages.spine.notify.send.record_endpoint_suppression",
    "packages.spine.notify.send.signed_words",
    "packages.spine.notify.send.stop_email_by_link",
    "packages.spine.notify.send.verified_signed_words",
    "packages.spine.notify.templates.PersonDataInNotice",
    "packages.spine.notify.templates.PersonDataInNotice.__init__",
    "packages.spine.notify.templates._place",
    "packages.spine.notify.token.commit_fields",
    # Read-only statespec & distress-engagement predicates shared by understand/pipeline, verification & triage/ratify (#2471, #2581)
    "packages.spine.route.apply._action",
    "packages.spine.route.apply._an_alarm_waits",
    "packages.spine.route.apply._intake_distress_engaged",
    "packages.spine.route.apply._literal",
    "packages.spine.route.apply.alarm_waits_for",
    # Read-only provider breaker & graph/route state for safety-line elevation & receipt/notice pages
    "packages.spine.understand.health_store.DbProviderHealth",
    "packages.spine.understand.health_store.DbProviderHealth.__init__",
    "packages.spine.understand.health_store.DbProviderHealth._ensure_row",
    "packages.spine.understand.health_store.DbProviderHealth.is_open",
    "packages.spine.understand.health_store.health_provider",
    "packages.spine.understand.prompts.graph_release_in_force",
    "packages.spine.understand.router._read_active",
    "packages.spine.understand.router._where",
    "packages.spine.understand.router.active_route",
    "packages.spine.understand.router.route_in_force",
    # Pure SQL UUID expression helper & statespec lookup used at module init of notify/aggregate_cap & triage/ratify
    "packages.spine.notify.aggregate_cap._outbox_notice_uuid",
    "packages.spine.triage.handoff.HandoffRefused",
    "packages.spine.triage.handoff.HandoffRefused.__init__",
    "packages.spine.triage.ratify._lawful_bases",
    # Pure SSE frame classifiers & immutable EvaluatedFields value object initialized in understand/client & contracts
    "packages.spine.understand.client.anthropic_error_of",
    "packages.spine.understand.client.anthropic_is_progress",
    "packages.spine.understand.client.anthropic_is_terminal",
    "packages.spine.understand.client.openai_error_of",
    "packages.spine.understand.client.openai_is_progress",
    "packages.spine.understand.client.openai_is_terminal",
    "packages.spine.understand.contracts.EvaluatedFields",
    "packages.spine.understand.contracts.EvaluatedFields.__eq__",
    "packages.spine.understand.contracts.EvaluatedFields.__hash__",
    "packages.spine.understand.contracts.EvaluatedFields.__init__",
    "packages.spine.understand.contracts.EvaluatedFields.__reduce__",
    "packages.spine.understand.contracts.EvaluatedFields.__repr__",
    "packages.spine.understand.contracts.EvaluatedFields.__setattr__",
    # Read-only verification walk facts for member notice/receipt pages
    "packages.spine.verification.walk_facts",
})

# Positive per-surface SQL write allowlists:
# table_name -> (allowed_ops, allowed_update_columns_or_None_for_any)
WriteRule = tuple[frozenset[str], frozenset[str] | None]

OUTSIDE_ALLOWED_WRITES: dict[str, WriteRule] = {
    "intake_meta.content_keys": (frozenset({"INSERT", "UPDATE", "DELETE"}), None),
    "spine.appeal_clocks": (frozenset({"INSERT"}), None),
    "spine.appeals": (frozenset({"INSERT", "UPDATE"}), None),
    "spine.cards": (
        frozenset({"INSERT", "UPDATE"}),
        frozenset({"overlay"}),  # NEVER protect, resolve, base, etc.
    ),
    "spine.channel_suppressions": (frozenset({"INSERT", "UPDATE"}), None),
    "spine.dek_registry": (frozenset({"INSERT"}), None),
    "spine.delivery_projections": (
        frozenset({"UPDATE"}),
        frozenset({
            "accepted_at",
            "attempt_count",
            "delivered_at",
            "detail",
            "failed_at",
            "fetch_count",
            "first_fetched_at",
            "last_dlr_at",
            "last_dlr_event",
            "outcome",
            "receipt_ref",
            "state",
            "updated_at",
        }),
    ),
    "spine.event_staging": (frozenset({"INSERT"}), None),
    "spine.intake_overflow": (frozenset({"INSERT", "UPDATE"}), None),
    "spine.member_contacts": (
        frozenset({"INSERT", "UPDATE"}),
        frozenset({"sms_opted_out", "sms_opted_out_at", "superseded_at", "updated_at"}),
    ),
    "spine.record_requests": (frozenset({"INSERT", "UPDATE"}), None),
    "spine.reports": (frozenset({"INSERT"}), None),
    "spine.staging_quarantine": (frozenset({"INSERT"}), None),
}

MEMBER_SURFACE_ALLOWED_WRITES: dict[str, WriteRule] = {
    **OUTSIDE_ALLOWED_WRITES,
    "spine.ride_back_asks": (frozenset({"UPDATE"}), None),
}

OPERATOR_AUTH_ALLOWED_WRITES: dict[str, WriteRule] = {
    "spine.operator_session_ends": (frozenset({"INSERT"}), None),
}

PUBLIC_HOOK_ALLOWED_WRITES: dict[str, WriteRule] = {}

UNDERSTAND_ALLOWED_WRITES: dict[str, WriteRule] = {
    "spine.ai_prose": (frozenset({"INSERT"}), None),
    "spine.ai_runs": (frozenset({"INSERT"}), None),
    "spine.cards": (
        frozenset({"UPDATE"}),
        frozenset({"base", "overlay"}),  # NEVER protect or resolve!
    ),
    "spine.dek_registry": (frozenset({"INSERT"}), None),
    "spine.event_staging": (frozenset({"INSERT"}), None),
    "spine.provider_health": (frozenset({"INSERT", "UPDATE"}), None),
}

# Positive INSERT column allowlists for tables where outside/understand surfaces may only insert safe columns (P0-7).
RESTRICTED_INSERT_COLS: dict[str, frozenset[str]] = {
    "spine.cards": frozenset({"tenant_id", "overlay"}),  # NEVER protect, resolve, base, etc.
}

ALLOWED_SET_CONFIG_KEYS: frozenset[str] = frozenset({"app.tenant_id", "lock_timeout"})

ALLOWED_READONLY_SQL_FUNCS: frozenset[str] = frozenset({
    "spine.current_tenant",
    "spine.is_visible_text",
})

_FORBIDDEN_PG_SIDE_EFFECT_FUNCS: frozenset[str] = frozenset({
    "dblink",
    "dblink_connect",
    "dblink_exec",
    "dblink_send_query",
    "lo_creat",
    "lo_create",
    "lo_export",
    "lo_import",
    "lo_open",
    "lo_put",
    "lo_truncate",
    "lo_truncate64",
    "lo_unlink",
    "lo_write",
    "lowrite",
    "pg_cancel_backend",
    "pg_create_logical_replication_slot",
    "pg_create_physical_replication_slot",
    "pg_create_restore_point",
    "pg_drop_replication_slot",
    "pg_logical_emit_message",
    "pg_ls_dir",
    "pg_ls_logdir",
    "pg_ls_waldir",
    "pg_notify",
    "pg_read_binary_file",
    "pg_read_file",
    "pg_reload_conf",
    "pg_rotate_logfile",
    "pg_stat_file",
    "pg_switch_wal",
    "pg_terminate_backend",
    "query_to_xml",
    "setval",
    "table_to_xml",
})

# Operator routes whose body is parsed through a vetted strict non-Pydantic parser
# (governed_handoff.parse_body: strict JSON, bounded 16 KiB, duplicate-key check,
# exact-key allowlist per act).
AUDITED_STRICT_RAW_OPERATOR_ROUTES: frozenset[str] = frozenset({
    "packages.spine.api.console_api.console_handoff_ratify",
    "packages.spine.api.console_api.console_handoff_revoke",
    "packages.spine.api.console_api.console_handoff_claim",
})

# Member surface routes guarded by the finite ride_back.BUTTONS vocabulary.
MEMBER_BUTTONS_ROUTES: frozenset[str] = frozenset({
    "packages.spine.api.app.ride_back_answer",
})

# Operator session establishment / teardown routes (no prior operator session).
OPERATOR_AUTH_ROUTES: frozenset[str] = frozenset({
    "packages.spine.api.session.login",
    "packages.spine.api.session.logout",
    "packages.spine.api.session.oidc_callback",
    "packages.spine.api.session.oidc_start",
})


# ---------------------------------------------------------------------------
# Abstract domain for sound string / SQL / callable propagation
# ---------------------------------------------------------------------------

MAX_CONST_STRS = 64


@dataclasses.dataclass(frozen=True)
class StringVal:
    """Lattice element for string values: finite Const set or TOP (unknown)."""

    values: frozenset[str] | None  # None represents TOP (dynamic / unknown)

    @property
    def is_top(self) -> bool:
        return self.values is None

    @staticmethod
    def top() -> StringVal:
        return _TOP_STR

    @staticmethod
    def const(*items: str) -> StringVal:
        s = frozenset(items)
        if not s or len(s) > MAX_CONST_STRS:
            return _TOP_STR
        return StringVal(s)

    def join(self, other: StringVal) -> StringVal:
        if self.values is None or other.values is None:
            return _TOP_STR
        merged = self.values | other.values
        if len(merged) > MAX_CONST_STRS:
            return _TOP_STR
        return StringVal(merged)


_TOP_STR = StringVal(None)


@dataclasses.dataclass(frozen=True)
class TargetRef:
    """A resolved callable, class, module, partial, or bound SQL exec handle."""

    kind: Literal[
        "func",
        "class",
        "instance",
        "module",
        "partial",
        "sql_exec",
        "external",
        "getattr_result",
        "fw_callback",
        "builtin_container",
        "protected_const",
    ]
    name: str
    bound_args: tuple[str, ...] = ()
    bound_kwargs: tuple[tuple[str, str], ...] = ()
    bound_pos_count: int = 0
    bound_kw_names: tuple[str, ...] = ()
    has_starred: bool = False
    unbound_method: bool = False


@dataclasses.dataclass(frozen=True)
class VarVal:
    """Combined abstract value for a variable in dataflow propagation."""

    strs: StringVal = _TOP_STR
    targets: frozenset[TargetRef] = frozenset()
    str_tuples: frozenset[tuple[str, ...]] | None = None  # known constant str tuples
    const_set: frozenset[str] | None = None  # known constant string set/collection

    def join(self, other: VarVal) -> VarVal:
        joined_strs = self.strs.join(other.strs)
        joined_targets = self.targets | other.targets
        if self.str_tuples is None or other.str_tuples is None:
            joined_tuples = None
        else:
            merged = self.str_tuples | other.str_tuples
            joined_tuples = merged if len(merged) <= MAX_CONST_STRS else None
        if self.const_set is None or other.const_set is None:
            joined_set = None
        else:
            merged_s = self.const_set | other.const_set
            joined_set = merged_s if len(merged_s) <= MAX_CONST_STRS else None
        return VarVal(
            strs=joined_strs,
            targets=joined_targets,
            str_tuples=joined_tuples,
            const_set=joined_set,
        )


_TOP_VAR = VarVal(strs=_TOP_STR, targets=frozenset(), str_tuples=None, const_set=None)


# ---------------------------------------------------------------------------
# Violation & Result types
# ---------------------------------------------------------------------------

class Violation(NamedTuple):
    code: str
    surface: str
    location: str
    detail: str


@dataclasses.dataclass
class AnalysisResult:
    routes_checked: int
    violations: list[Violation]
    reachable_modules: set[str]


# ---------------------------------------------------------------------------
# AST Indexing (recursive through EVERY compound statement)
# ---------------------------------------------------------------------------

@dataclasses.dataclass
class ImportRecord:
    lineno: int
    module: str  # canonical module name (relative resolved)
    symbol: str | None  # None for `import mod`, else imported name (`*` possible)
    alias: str


@dataclasses.dataclass
class FunctionInfo:
    module: str
    qualname: str
    node: ast.FunctionDef | ast.AsyncFunctionDef | ast.Lambda
    owner_class: str | None
    lineno: int
    params: tuple[str, ...]
    kwonly_params: tuple[str, ...]
    vararg: str | None
    kwarg: str | None


@dataclasses.dataclass
class ClassInfo:
    module: str
    qualname: str
    node: ast.ClassDef
    lineno: int
    bases: tuple[str, ...]
    methods: dict[str, list[FunctionInfo]]  # method_name -> all definitions
    class_assigns: list[tuple[str, ast.expr]]
    base_exprs: tuple[ast.expr, ...] = ()
    metaclass_expr: ast.expr | None = None
    decorator_list: tuple[ast.expr, ...] = ()


@dataclasses.dataclass
class ModuleInfo:
    name: str
    path: str
    tree: ast.Module
    imports: list[ImportRecord]
    alias_map: dict[str, set[tuple[str, str | None]]]  # local_name -> {(mod, sym)}
    functions: dict[str, list[FunctionInfo]]  # qualname -> all defs
    local_defs: dict[str, set[str]]  # short_name -> {qualname}
    classes: dict[str, list[ClassInfo]]  # qualname -> all defs
    class_short: dict[str, set[str]]  # short_name -> {qualname}
    module_assigns: list[tuple[str, ast.expr]]
    assigned_names: frozenset[str] = frozenset()
    const_env: dict[str, VarVal] = dataclasses.field(default_factory=dict)


def _resolve_relative_module(current_mod: str, is_pkg: bool, level: int, module: str | None) -> str:
    if level == 0:
        return module or ""
    parts = current_mod.split(".")
    if not is_pkg:
        parts = parts[:-1]
    drop = level - 1
    if drop > 0:
        parts = parts[:-drop] if drop <= len(parts) else []
    if module:
        parts.extend(module.split("."))
    return ".".join(parts)


def _iter_compound_child_bodies(stmt: ast.stmt) -> list[list[ast.stmt]]:
    """Return every nested statement list inside ANY Python compound statement."""
    bodies: list[list[ast.stmt]] = []
    if isinstance(stmt, ast.If):
        bodies.append(stmt.body)
        bodies.append(stmt.orelse)
    elif isinstance(stmt, (ast.For, ast.AsyncFor, ast.While)):
        bodies.append(stmt.body)
        bodies.append(stmt.orelse)
    elif isinstance(stmt, (ast.With, ast.AsyncWith)):
        bodies.append(stmt.body)
    elif isinstance(stmt, (ast.Try, *_TRY_STAR_TYPE)):
        bodies.append(stmt.body)
        for handler in stmt.handlers:
            bodies.append(handler.body)
        bodies.append(stmt.orelse)
        bodies.append(stmt.finalbody)
    elif isinstance(stmt, ast.Match):
        for case in stmt.cases:
            bodies.append(case.body)
    return bodies


def _extract_params(
    args: ast.arguments,
) -> tuple[tuple[str, ...], tuple[str, ...], str | None, str | None]:
    pos = tuple(a.arg for a in (*args.posonlyargs, *args.args))
    kwonly = tuple(a.arg for a in args.kwonlyargs)
    vararg = args.vararg.arg if args.vararg else None
    kwarg = args.kwarg.arg if args.kwarg else None
    return pos, kwonly, vararg, kwarg


def _extract_metaclass_expr(cls_node: ast.ClassDef) -> ast.expr | None:
    for kw in cls_node.keywords:
        if kw.arg == "metaclass":
            return kw.value
    return None


_LEAF_AST_TYPES = (
    ast.Constant,
    ast.Name,
    ast.expr_context,
    ast.operator,
    ast.unaryop,
    ast.cmpop,
    ast.boolop,
    ast.alias,
)


def _record_import_node(
    node: ast.Import | ast.ImportFrom,
    mod_name: str,
    is_pkg: bool,
    imports: list[ImportRecord],
    alias_map: dict[str, set[tuple[str, str | None]]],
) -> None:
    if isinstance(node, ast.Import):
        for alias in node.names:
            local = alias.asname or alias.name.split(".")[0]
            imports.append(ImportRecord(node.lineno, alias.name, None, local))
            if alias.asname:
                alias_map.setdefault(local, set()).add((alias.name, None))
            else:
                alias_map.setdefault(local, set()).add((local, None))
                if "." in alias.name:
                    alias_map.setdefault(alias.name, set()).add((alias.name, None))
    else:
        resolved_mod = _resolve_relative_module(mod_name, is_pkg, node.level, node.module)
        for alias in node.names:
            local = alias.asname or alias.name
            imports.append(ImportRecord(node.lineno, resolved_mod, alias.name, local))
            if alias.name != "*":
                alias_map.setdefault(local, set()).add((resolved_mod, alias.name))


def _index_nested_callables(
    mod_name: str,
    parent_qual: str,
    owner_class: str | None,
    root_node: ast.AST,
    out_funcs: dict[str, list[FunctionInfo]],
    out_classes: dict[str, list[ClassInfo]],
    *,
    is_pkg: bool = False,
    imports: list[ImportRecord] | None = None,
    alias_map: dict[str, set[tuple[str, str | None]]] | None = None,
) -> None:
    """Fast single-pass indexer for nested defs, lambdas, local classes, and imports."""
    stack: list[tuple[ast.AST, str, str | None]] = [(root_node, parent_qual, owner_class)]
    while stack:
        cur, pq, oc = stack.pop()
        for val in cur.__dict__.values():
            if isinstance(val, ast.AST):
                children = (val,)
            elif isinstance(val, list):
                children = val
            else:
                continue
            for child in children:
                if not isinstance(child, ast.AST) or isinstance(child, _LEAF_AST_TYPES):
                    continue
                ctype = type(child)
                if ctype is ast.Import or ctype is ast.ImportFrom:
                    if imports is not None and alias_map is not None:
                        _record_import_node(child, mod_name, is_pkg, imports, alias_map)
                    continue
                if ctype is ast.FunctionDef or ctype is ast.AsyncFunctionDef:
                    qname = f"{pq}.<locals>.{child.name}"
                    pos, kwonly, vararg, kwarg = _extract_params(child.args)
                    info = FunctionInfo(
                        module=mod_name,
                        qualname=qname,
                        node=child,
                        owner_class=oc,
                        lineno=child.lineno,
                        params=pos,
                        kwonly_params=kwonly,
                        vararg=vararg,
                        kwarg=kwarg,
                    )
                    out_funcs.setdefault(qname, []).append(info)
                    stack.append((child, qname, oc))
                elif ctype is ast.Lambda:
                    qname = f"{pq}.<lambda>@{child.lineno}:{child.col_offset}"
                    pos, kwonly, vararg, kwarg = _extract_params(child.args)
                    info = FunctionInfo(
                        module=mod_name,
                        qualname=qname,
                        node=child,
                        owner_class=oc,
                        lineno=child.lineno,
                        params=pos,
                        kwonly_params=kwonly,
                        vararg=vararg,
                        kwarg=kwarg,
                    )
                    out_funcs.setdefault(qname, []).append(info)
                    stack.append((child, qname, oc))
                elif ctype is ast.ClassDef:
                    cls_qual = f"{pq}.<locals>.{child.name}"
                    methods: dict[str, list[FunctionInfo]] = {}
                    cls_assigns: list[tuple[str, ast.expr]] = []
                    _index_class_stmts(
                        mod_name,
                        cls_qual,
                        child.body,
                        methods,
                        cls_assigns,
                        out_funcs,
                        out_classes,
                        is_pkg=is_pkg,
                        imports=imports,
                        alias_map=alias_map,
                    )
                    bases = tuple(ast.unparse(b) for b in child.bases)
                    cinfo = ClassInfo(
                        module=mod_name,
                        qualname=cls_qual,
                        node=child,
                        lineno=child.lineno,
                        bases=bases,
                        methods=methods,
                        class_assigns=cls_assigns,
                        base_exprs=tuple(child.bases),
                        metaclass_expr=_extract_metaclass_expr(child),
                        decorator_list=tuple(child.decorator_list),
                    )
                    out_classes.setdefault(cls_qual, []).append(cinfo)
                    # Also index decorators / base exprs / keywords for lambdas or imports
                    for d in child.decorator_list:
                        stack.append((d, pq, oc))
                    for b in child.bases:
                        stack.append((b, pq, oc))
                    for kw in child.keywords:
                        stack.append((kw.value, pq, oc))
                else:
                    stack.append((child, pq, oc))


def _index_class_stmts(
    mod_name: str,
    cls_qual: str,
    stmts: list[ast.stmt],
    methods: dict[str, list[FunctionInfo]],
    class_assigns: list[tuple[str, ast.expr]],
    all_funcs: dict[str, list[FunctionInfo]],
    all_classes: dict[str, list[ClassInfo]],
    *,
    is_pkg: bool = False,
    imports: list[ImportRecord] | None = None,
    alias_map: dict[str, set[tuple[str, str | None]]] | None = None,
) -> None:
    """Recursively index a class body through ALL compound statements (D1/D3)."""
    for stmt in stmts:
        stype = type(stmt)
        if stype is ast.Import or stype is ast.ImportFrom:
            if imports is not None and alias_map is not None:
                _record_import_node(stmt, mod_name, is_pkg, imports, alias_map)
        elif stype is ast.FunctionDef or stype is ast.AsyncFunctionDef:
            qname = f"{cls_qual}.{stmt.name}"
            pos, kwonly, vararg, kwarg = _extract_params(stmt.args)
            info = FunctionInfo(
                module=mod_name,
                qualname=qname,
                node=stmt,
                owner_class=cls_qual,
                lineno=stmt.lineno,
                params=pos,
                kwonly_params=kwonly,
                vararg=vararg,
                kwarg=kwarg,
            )
            methods.setdefault(stmt.name, []).append(info)
            all_funcs.setdefault(qname, []).append(info)
            _index_nested_callables(
                mod_name, qname, cls_qual, stmt, all_funcs, all_classes,
                is_pkg=is_pkg, imports=imports, alias_map=alias_map,
            )
        elif stype is ast.ClassDef:
            nested_qual = f"{cls_qual}.{stmt.name}"
            nmethods: dict[str, list[FunctionInfo]] = {}
            nassigns: list[tuple[str, ast.expr]] = []
            _index_class_stmts(
                mod_name, nested_qual, stmt.body, nmethods, nassigns, all_funcs, all_classes,
                is_pkg=is_pkg, imports=imports, alias_map=alias_map,
            )
            bases = tuple(ast.unparse(b) for b in stmt.bases)
            all_classes.setdefault(nested_qual, []).append(
                ClassInfo(
                    module=mod_name,
                    qualname=nested_qual,
                    node=stmt,
                    lineno=stmt.lineno,
                    bases=bases,
                    methods=nmethods,
                    class_assigns=nassigns,
                    base_exprs=tuple(stmt.bases),
                    metaclass_expr=_extract_metaclass_expr(stmt),
                    decorator_list=tuple(stmt.decorator_list),
                )
            )
        elif stype is ast.Assign:
            for tgt in stmt.targets:
                if isinstance(tgt, ast.Name):
                    class_assigns.append((tgt.id, stmt.value))
            _index_nested_callables(
                mod_name, cls_qual, cls_qual, stmt.value, all_funcs, all_classes,
                is_pkg=is_pkg, imports=imports, alias_map=alias_map,
            )
        elif stype is ast.AnnAssign:
            if isinstance(stmt.target, ast.Name) and stmt.value is not None:
                class_assigns.append((stmt.target.id, stmt.value))
                _index_nested_callables(
                    mod_name, cls_qual, cls_qual, stmt.value, all_funcs, all_classes,
                    is_pkg=is_pkg, imports=imports, alias_map=alias_map,
                )
        else:
            child_bodies = _iter_compound_child_bodies(stmt)
            if child_bodies:
                for sub in child_bodies:
                    _index_class_stmts(
                        mod_name, cls_qual, sub, methods, class_assigns, all_funcs, all_classes,
                        is_pkg=is_pkg, imports=imports, alias_map=alias_map,
                    )
            else:
                _index_nested_callables(
                    mod_name, cls_qual, cls_qual, stmt, all_funcs, all_classes,
                    is_pkg=is_pkg, imports=imports, alias_map=alias_map,
                )


def _index_module_source(mod_name: str, source: str, path: str, is_pkg: bool = False) -> ModuleInfo:
    tree = ast.parse(source, filename=path)
    imports: list[ImportRecord] = []
    alias_map: dict[str, set[tuple[str, str | None]]] = {}
    functions: dict[str, list[FunctionInfo]] = {}
    local_defs: dict[str, set[str]] = {}
    classes: dict[str, list[ClassInfo]] = {}
    class_short: dict[str, set[str]] = {}
    module_assigns: list[tuple[str, ast.expr]] = []
    assigned_names: set[str] = set()

    # Single-pass recursive indexer collecting ALL imports, defs, classes & assigns
    # through EVERY compound statement (if/for/while/with/try/except*/match).
    def walk_stmts(stmts: list[ast.stmt]) -> None:
        for stmt in stmts:
            stype = type(stmt)
            if stype is ast.Import or stype is ast.ImportFrom:
                _record_import_node(stmt, mod_name, is_pkg, imports, alias_map)
            elif stype is ast.FunctionDef or stype is ast.AsyncFunctionDef:
                qname = f"{mod_name}.{stmt.name}"
                pos, kwonly, vararg, kwarg = _extract_params(stmt.args)
                info = FunctionInfo(
                    module=mod_name,
                    qualname=qname,
                    node=stmt,
                    owner_class=None,
                    lineno=stmt.lineno,
                    params=pos,
                    kwonly_params=kwonly,
                    vararg=vararg,
                    kwarg=kwarg,
                )
                functions.setdefault(qname, []).append(info)
                local_defs.setdefault(stmt.name, set()).add(qname)
                _index_nested_callables(
                    mod_name, qname, None, stmt, functions, classes,
                    is_pkg=is_pkg, imports=imports, alias_map=alias_map,
                )
            elif stype is ast.ClassDef:
                cls_qual = f"{mod_name}.{stmt.name}"
                methods: dict[str, list[FunctionInfo]] = {}
                cls_assigns: list[tuple[str, ast.expr]] = []
                _index_class_stmts(
                    mod_name, cls_qual, stmt.body, methods, cls_assigns, functions, classes,
                    is_pkg=is_pkg, imports=imports, alias_map=alias_map,
                )
                bases = tuple(ast.unparse(b) for b in stmt.bases)
                cinfo = ClassInfo(
                    module=mod_name,
                    qualname=cls_qual,
                    node=stmt,
                    lineno=stmt.lineno,
                    bases=bases,
                    methods=methods,
                    class_assigns=cls_assigns,
                    base_exprs=tuple(stmt.bases),
                    metaclass_expr=_extract_metaclass_expr(stmt),
                    decorator_list=tuple(stmt.decorator_list),
                )
                classes.setdefault(cls_qual, []).append(cinfo)
                class_short.setdefault(stmt.name, set()).add(cls_qual)
            elif stype is ast.Assign:
                for tgt in stmt.targets:
                    if isinstance(tgt, ast.Name):
                        module_assigns.append((tgt.id, stmt.value))
                        assigned_names.add(tgt.id)
                    else:
                        for tname in _collect_target_names(tgt):
                            assigned_names.add(tname)
                            module_assigns.append((tname, ast.Constant(value=None)))
                _index_nested_callables(
                    mod_name, mod_name, None, stmt.value, functions, classes,
                    is_pkg=is_pkg, imports=imports, alias_map=alias_map,
                )
            elif stype is ast.AnnAssign:
                for tname in _collect_target_names(stmt.target):
                    assigned_names.add(tname)
                if isinstance(stmt.target, ast.Name) and stmt.value is not None:
                    module_assigns.append((stmt.target.id, stmt.value))
                    _index_nested_callables(
                        mod_name, mod_name, None, stmt.value, functions, classes,
                        is_pkg=is_pkg, imports=imports, alias_map=alias_map,
                    )
            elif stype is ast.AugAssign:
                if isinstance(stmt.target, ast.Name):
                    assigned_names.add(stmt.target.id)
                    module_assigns.append((stmt.target.id, stmt))
            else:
                child_bodies = _iter_compound_child_bodies(stmt)
                if child_bodies:
                    if isinstance(stmt, (ast.For, ast.AsyncFor)):
                        assigned_names.update(_collect_target_names(stmt.target))
                    elif isinstance(stmt, (ast.With, ast.AsyncWith)):
                        for item in stmt.items:
                            if item.optional_vars is not None:
                                assigned_names.update(_collect_target_names(item.optional_vars))
                    elif isinstance(stmt, ast.Match):
                        for case in stmt.cases:
                            assigned_names.update(_collect_match_pattern_names(case.pattern))
                    for sub in child_bodies:
                        walk_stmts(sub)
                else:
                    _index_nested_callables(
                        mod_name, mod_name, None, stmt, functions, classes,
                        is_pkg=is_pkg, imports=imports, alias_map=alias_map,
                    )

    walk_stmts(tree.body)
    return ModuleInfo(
        name=mod_name,
        path=path,
        tree=tree,
        imports=imports,
        alias_map=alias_map,
        functions=functions,
        local_defs=local_defs,
        classes=classes,
        class_short=class_short,
        module_assigns=module_assigns,
        assigned_names=frozenset(assigned_names),
    )


class PackageIndex:
    """Indexed repository of all packages.spine modules plus optional synthetic overlays."""

    def __init__(self, modules: dict[str, ModuleInfo], *, _skip_init: bool = False) -> None:
        self.modules: dict[str, ModuleInfo] = modules
        if _skip_init:
            self.functions = {}
            self.classes = {}
            self.local_children = {}
            self.local_class_children = {}
            self._const_computed = set()
            self._whole_spine_import_violations: list[Violation] | None = None
            self._module_init_cache: dict[tuple[str, bool, bool, bool], list[Violation]] = {}
            return
        self.functions: dict[str, list[FunctionInfo]] = {}
        self.classes: dict[str, list[ClassInfo]] = {}
        self.local_children: dict[str, list[tuple[str, str]]] = {}
        self.local_class_children: dict[str, list[tuple[str, str]]] = {}
        for mod in modules.values():
            self._add_module_entries(mod)
        self._const_computed: set[str] = set()
        self._whole_spine_import_violations: list[Violation] | None = None
        self._module_init_cache: dict[tuple[str, bool, bool, bool], list[Violation]] = {}

    def _add_module_entries(self, mod: ModuleInfo) -> None:
        for q, flist in mod.functions.items():
            self.functions.setdefault(q, []).extend(flist)
            if ".<locals>." in q:
                parent, _, rest = q.rpartition(".<locals>.")
                if "." not in rest:
                    self.local_children.setdefault(parent, []).append((rest, q))
        for q, clist in mod.classes.items():
            self.classes.setdefault(q, []).extend(clist)
            if ".<locals>." in q:
                parent, _, rest = q.rpartition(".<locals>.")
                if "." not in rest:
                    self.local_class_children.setdefault(parent, []).append((rest, q))

    @classmethod
    def build_spine(cls) -> PackageIndex:
        modules: dict[str, ModuleInfo] = {}
        for path in sorted(SPINE_ROOT.rglob("*.py")):
            rel = path.relative_to(SPINE_ROOT)
            if "tests" in rel.parts:
                continue
            is_pkg = path.name == "__init__.py"
            parts = list(rel.with_suffix("").parts)
            if is_pkg:
                parts = parts[:-1]
            mod_name = ".".join([SPINE_PREFIX, *parts]) if parts else SPINE_PREFIX
            src = path.read_text(encoding="utf-8")
            modules[mod_name] = _index_module_source(mod_name, src, str(path), is_pkg=is_pkg)
        return cls(modules)

    def with_overlay(self, extra_sources: dict[str, tuple[str, str]]) -> PackageIndex:
        """Return a fast lightweight copy overlaying extra synthetic/test modules."""
        overwrites_existing = any(m in self.modules for m in extra_sources)
        if overwrites_existing:
            merged = dict(self.modules)
            for mod_name, (src, path) in extra_sources.items():
                merged[mod_name] = _index_module_source(mod_name, src, path, is_pkg=False)
            return PackageIndex(merged)
        clone = PackageIndex(dict(self.modules), _skip_init=True)
        clone.functions = {k: list(v) for k, v in self.functions.items()}
        clone.classes = {k: list(v) for k, v in self.classes.items()}
        clone.local_children = {k: list(v) for k, v in self.local_children.items()}
        clone.local_class_children = {k: list(v) for k, v in self.local_class_children.items()}
        clone._const_computed = set(self._const_computed)
        touches_spine = any(
            m == SPINE_PREFIX or m.startswith(SPINE_PREFIX + ".") for m in extra_sources
        )
        clone._whole_spine_import_violations = (
            None if touches_spine else self._whole_spine_import_violations
        )
        clone._module_init_cache = {} if touches_spine else dict(self._module_init_cache)
        for mod_name, (src, path) in extra_sources.items():
            info = _index_module_source(mod_name, src, path, is_pkg=False)
            clone.modules[mod_name] = info
            clone._add_module_entries(info)
        return clone

    def ensure_runtime_module_indexed(self, obj: Any) -> str | None:
        """If a runtime callable/class lives in a module not yet indexed, index it."""
        mod_name = getattr(obj, "__module__", None)
        if not mod_name or mod_name in self.modules:
            return mod_name
        # Never index stdlib/site-packages framework modules as user code.
        if _is_framework_or_stdlib_module(mod_name):
            return mod_name
        py_mod = sys.modules.get(mod_name)
        src: str | None = None
        path = f"<runtime:{mod_name}>"
        if py_mod is not None:
            mod_file = getattr(py_mod, "__file__", None)
            if mod_file and pathlib.Path(mod_file).is_file():
                try:
                    src = pathlib.Path(mod_file).read_text(encoding="utf-8")
                    path = mod_file
                except OSError:
                    src = None
        if src is None:
            try:
                src = textwrap.dedent(inspect.getsource(obj))
                path = inspect.getsourcefile(obj) or path
            except (OSError, TypeError):
                return mod_name
        info = _index_module_source(mod_name, src, path, is_pkg=False)
        self.modules[mod_name] = info
        for q, flist in info.functions.items():
            self.functions.setdefault(q, []).extend(flist)
            if ".<locals>." in q:
                parent, _, rest = q.rpartition(".<locals>.")
                if "." not in rest:
                    self.local_children.setdefault(parent, []).append((rest, q))
        for q, clist in info.classes.items():
            self.classes.setdefault(q, []).extend(clist)
            if ".<locals>." in q:
                parent, _, rest = q.rpartition(".<locals>.")
                if "." not in rest:
                    self.local_class_children.setdefault(parent, []).append((rest, q))
        return mod_name

    def resolve_symbol(
        self, mod_name: str, symbol: str, _seen: set[tuple[str, str]] | None = None
    ) -> set[TargetRef]:
        """Resolve a symbol name in `mod_name` transitively across re-exports."""
        if _seen is None:
            _seen = set()
        key = (mod_name, symbol)
        if key in _seen:
            return set()
        _seen.add(key)

        mod = self.modules.get(mod_name)
        if mod is None:
            return set()

        out: set[TargetRef] = set()
        if symbol in mod.local_defs:
            for q in mod.local_defs[symbol]:
                out.add(TargetRef("func", q))
        if symbol in mod.class_short:
            for q in mod.class_short[symbol]:
                out.add(TargetRef("class", q))

        # Check module-level assignments (e.g. aliases, partials, instances)
        const_env = self.get_module_env(mod_name)
        if symbol in const_env:
            out.update(const_env[symbol].targets)

        # Check imports / re-exports
        for imp_mod, imp_sym in mod.alias_map.get(symbol, ()):
            if imp_sym is None:
                if imp_mod in self.modules:
                    out.add(TargetRef("module", imp_mod))
                else:
                    out.add(TargetRef("external", imp_mod))
            else:
                submod = f"{imp_mod}.{imp_sym}"
                if submod in self.modules:
                    out.add(TargetRef("module", submod))
                elif imp_mod in self.modules:
                    resolved = self.resolve_symbol(imp_mod, imp_sym, _seen)
                    if resolved:
                        out.update(resolved)
                    else:
                        # Intra-package symbol imported from indexed module!
                        # Keep unresolved packages.spine target so caller fails closed if called.
                        if imp_mod.startswith(SPINE_PREFIX):
                            out.add(TargetRef("func", f"{imp_mod}.{imp_sym}"))
                else:
                    out.add(TargetRef("external", f"{imp_mod}.{imp_sym}"))
        return out

    def get_module_env(self, mod_name: str) -> dict[str, VarVal]:
        """Compute module-level constant strings & callable bindings (A4, C1/C2)."""
        mod = self.modules.get(mod_name)
        if mod is None:
            return {}
        if mod_name in self._const_computed:
            return mod.const_env
        # Mark early to break import cycles cleanly
        self._const_computed.add(mod_name)
        env: dict[str, VarVal] = {}
        # Pre-seed local defs and classes
        for short, qset in mod.local_defs.items():
            env[short] = VarVal(
                strs=_TOP_STR,
                targets=frozenset(TargetRef("func", q) for q in qset),
            )
        for short, qset in mod.class_short.items():
            env[short] = VarVal(
                strs=_TOP_STR,
                targets=frozenset(TargetRef("class", q) for q in qset),
            )
        # Seed imported constants/targets
        for local, pairs in mod.alias_map.items():
            targets: set[TargetRef] = set()
            str_val: StringVal | None = None
            str_tuples: frozenset[tuple[str, ...]] | None = None
            const_set: frozenset[str] | None = None
            for imp_mod, imp_sym in pairs:
                if imp_sym is None:
                    if imp_mod in self.modules:
                        targets.add(TargetRef("module", imp_mod))
                    else:
                        targets.add(TargetRef("external", imp_mod))
                else:
                    submod = f"{imp_mod}.{imp_sym}"
                    if submod in self.modules:
                        targets.add(TargetRef("module", submod))
                    elif imp_mod in self.modules:
                        other_env = self.get_module_env(imp_mod)
                        if imp_sym in other_env:
                            ov = other_env[imp_sym]
                            targets.update(ov.targets)
                            str_val = ov.strs if str_val is None else str_val.join(ov.strs)
                            if ov.str_tuples is not None:
                                str_tuples = ov.str_tuples if str_tuples is None else (str_tuples | ov.str_tuples)
                            if ov.const_set is not None:
                                const_set = ov.const_set if const_set is None else (const_set | ov.const_set)
                        else:
                            targets.update(self.resolve_symbol(imp_mod, imp_sym))
                    else:
                        targets.add(TargetRef("external", f"{imp_mod}.{imp_sym}"))
            existing = env.get(local)
            new_v = VarVal(
                strs=str_val if str_val is not None else _TOP_STR,
                targets=frozenset(targets),
                str_tuples=str_tuples,
                const_set=const_set,
            )
            env[local] = existing.join(new_v) if existing is not None else new_v

        # Expose env live on mod.const_env BEFORE evaluating module_assigns so
        # pure SQL helper functions called during module initialization see
        # earlier module-level constants in the same module!
        mod.const_env = env
        # Evaluate module-level assignments in order (joining multi-branch defs)
        seen_names: set[str] = set()
        for name, rhs in mod.module_assigns:
            if isinstance(rhs, ast.AugAssign):
                cur = env.get(name, _TOP_VAR)
                val = _eval_expr_val(rhs.value, env, self, mod_name)
                if isinstance(rhs.op, ast.Add):
                    s = _concat_str_vals(cur.strs, val.strs)
                else:
                    s = _TOP_STR
                env[name] = VarVal(strs=s, targets=cur.targets | val.targets)
                seen_names.add(name)
                continue
            val = _eval_expr_val(rhs, env, self, mod_name)
            if name in seen_names:
                env[name] = env[name].join(val)
            else:
                env[name] = val
                seen_names.add(name)

        return env

    def resolve_class_mro(self, cls_qual: str, _seen: set[str] | None = None) -> list[ClassInfo]:
        """Resolve `cls_qual` plus all transitively inherited indexed base classes (P0-5)."""
        if _seen is None:
            _seen = set()
        if cls_qual in _seen:
            return []
        _seen.add(cls_qual)
        out: list[ClassInfo] = []
        for cinfo in self.classes.get(cls_qual, ()):
            out.append(cinfo)
            menv = self.get_module_env(cinfo.module)
            for bexpr in cinfo.base_exprs:
                bv = _eval_expr_val(bexpr, menv, self, cinfo.module)
                for t in bv.targets:
                    if t.kind == "class":
                        out.extend(self.resolve_class_mro(t.name, _seen))
        return out

    def resolve_class_metaclasses(self, cls_qual: str) -> set[str]:
        """Return indexed metaclass qualnames on `cls_qual` or its bases (P0-5)."""
        metas: set[str] = set()
        for cinfo in self.resolve_class_mro(cls_qual):
            if cinfo.metaclass_expr is not None:
                menv = self.get_module_env(cinfo.module)
                mv = _eval_expr_val(cinfo.metaclass_expr, menv, self, cinfo.module)
                for t in mv.targets:
                    if t.kind in ("class", "func"):
                        metas.add(t.name)
        return metas


_DEFAULT_SPINE_INDEX: PackageIndex | None = None


def get_spine_index() -> PackageIndex:
    global _DEFAULT_SPINE_INDEX
    if _DEFAULT_SPINE_INDEX is None:
        _DEFAULT_SPINE_INDEX = PackageIndex.build_spine()
    return _DEFAULT_SPINE_INDEX


def _is_framework_or_stdlib_module(mod_name: str) -> bool:
    if not mod_name or mod_name == "builtins":
        return True
    root = mod_name.split(".")[0]
    if root in sys.stdlib_module_names:
        return True
    if root in {"fastapi", "starlette", "pydantic", "pydantic_core", "psycopg", "anyio", "typing_extensions", "annotated_types"}:
        return True
    return False


# ---------------------------------------------------------------------------
# Sound String & Expression Abstract Evaluator (C1, C2, C3, C4, A4)
# ---------------------------------------------------------------------------

def _concat_str_vals(a: StringVal, b: StringVal) -> StringVal:
    if a.values is None or b.values is None:
        return _TOP_STR
    if len(a.values) * len(b.values) > MAX_CONST_STRS:
        return _TOP_STR
    return StringVal(frozenset(x + y for x in a.values for y in b.values))


def _eval_pure_str_helper_call(
    func_info: FunctionInfo,
    arg_vals: list[VarVal],
    kw_vals: dict[str, VarVal],
    index: PackageIndex,
    depth: int,
) -> StringVal:
    """Evaluate small pure constant-SQL-builder helpers (e.g. `_contested_sql(...)`).

    Fails closed to TOP if any argument is TOP, recursion exceeds depth, or the
    helper body contains anything outside pure constant string construction.
    """
    if depth > 6 or isinstance(func_info.node, ast.Lambda):
        return _TOP_STR
    # Fast structural pre-check: pure str helpers only contain Return/Assign/AnnAssign/If/docstring
    for st in func_info.node.body:
        if not isinstance(st, (ast.Return, ast.Assign, ast.AnnAssign, ast.If)):
            if not (isinstance(st, ast.Expr) and isinstance(st.value, ast.Constant) and isinstance(st.value.value, str)):
                return _TOP_STR
    mod_env: dict[str, VarVal] = {}
    # Bind arguments conservatively (falls back to index.get_module_env(func_info.module) in _eval_expr_val)
    for i, pname in enumerate(func_info.params):
        if i < len(arg_vals):
            mod_env[pname] = arg_vals[i]
        elif pname in kw_vals:
            mod_env[pname] = kw_vals[pname]
        else:
            # Check default value
            n_defs = len(func_info.node.args.defaults)
            def_start = len(func_info.params) - n_defs
            if i >= def_start:
                def_node = func_info.node.args.defaults[i - def_start]
                mod_env[pname] = _eval_expr_val(def_node, mod_env, index, func_info.module, depth + 1)
            else:
                mod_env[pname] = _TOP_VAR
    for pname, val in kw_vals.items():
        mod_env[pname] = val

    ret_vals: list[StringVal] = []

    def sim_block(stmts: list[ast.stmt], env: dict[str, VarVal]) -> dict[str, VarVal]:
        cur = dict(env)
        for st in stmts:
            if isinstance(st, ast.Return):
                if st.value is None:
                    ret_vals.append(_TOP_STR)
                else:
                    ret_vals.append(_eval_expr_val(st.value, cur, index, func_info.module, depth + 1).strs)
                return cur
            if isinstance(st, ast.Assign):
                v = _eval_expr_val(st.value, cur, index, func_info.module, depth + 1)
                for t in st.targets:
                    if isinstance(t, ast.Name):
                        cur[t.id] = v
            elif isinstance(st, ast.AnnAssign) and isinstance(st.target, ast.Name) and st.value is not None:
                cur[st.target.id] = _eval_expr_val(st.value, cur, index, func_info.module, depth + 1)
            elif isinstance(st, ast.If):
                e1 = sim_block(st.body, cur)
                e2 = sim_block(st.orelse, cur) if st.orelse else cur
                cur = _join_envs(e1, e2)
            elif isinstance(st, ast.Expr) and isinstance(st.value, ast.Constant) and isinstance(st.value.value, str):
                continue  # docstring
            else:
                # Non-trivial control flow in helper -> widen return to TOP
                ret_vals.append(_TOP_STR)
                return cur
        return cur

    sim_block(func_info.node.body, mod_env)
    if not ret_vals:
        return _TOP_STR
    acc = ret_vals[0]
    for r in ret_vals[1:]:
        acc = acc.join(r)
    return acc


def _join_envs(a: dict[str, VarVal], b: dict[str, VarVal]) -> dict[str, VarVal]:
    if a is b:
        return a
    out = dict(a)
    for k, vb in b.items():
        va = out.get(k)
        if va is vb:
            continue
        if va is None:
            out[k] = vb.join(_TOP_VAR)
        else:
            out[k] = va.join(vb)
    if len(a) > len(b) or not (a.keys() <= b.keys()):
        for k in a:
            if k not in b:
                out[k] = a[k].join(_TOP_VAR)
    return out


def _collect_target_names(node: ast.AST) -> list[str]:
    """Recursively collect every bound variable name from nested assignment/for/with targets (P0-3)."""
    names: list[str] = []
    if isinstance(node, ast.Name):
        names.append(node.id)
    elif isinstance(node, (ast.Tuple, ast.List)):
        for el in node.elts:
            names.extend(_collect_target_names(el))
    elif isinstance(node, ast.Starred):
        names.extend(_collect_target_names(node.value))
    return names


def _collect_match_pattern_names(pat: ast.AST) -> list[str]:
    """Recursively collect every bound variable name from a Python `match`/`case` pattern (P0-3)."""
    names: list[str] = []
    if isinstance(pat, ast.MatchAs):
        if pat.name:
            names.append(pat.name)
        if pat.pattern is not None:
            names.extend(_collect_match_pattern_names(pat.pattern))
    elif isinstance(pat, ast.MatchStar):
        if pat.name:
            names.append(pat.name)
    elif isinstance(pat, ast.MatchSequence):
        for p in pat.patterns:
            names.extend(_collect_match_pattern_names(p))
    elif isinstance(pat, ast.MatchMapping):
        for p in pat.patterns:
            names.extend(_collect_match_pattern_names(p))
        if pat.rest:
            names.append(pat.rest)
    elif isinstance(pat, ast.MatchClass):
        for p in pat.patterns:
            names.extend(_collect_match_pattern_names(p))
        for p in pat.kwd_patterns:
            names.extend(_collect_match_pattern_names(p))
    elif isinstance(pat, ast.MatchOr):
        for p in pat.patterns:
            names.extend(_collect_match_pattern_names(p))
    return names


def _eval_expr_val(
    expr: ast.AST,
    env: dict[str, VarVal],
    index: PackageIndex,
    mod_name: str,
    depth: int = 0,
    *,
    func_returns: dict[str, VarVal] | None = None,
    owner_class: str | None = None,
    mutated_globals: set[tuple[str, str]] | None = None,
    mutated_global_vals: dict[tuple[str, str], VarVal] | None = None,
    func_globals: set[str] | None = None,
    current_func: str | None = None,
) -> VarVal:
    """Sound abstract evaluation of an expression into VarVal."""
    etype = type(expr)
    if etype is ast.Constant:
        if type(expr.value) is str:
            return VarVal(strs=StringVal(frozenset((expr.value,))))
        return _TOP_VAR

    if etype is ast.Name:
        v = env.get(expr.id)
        if mutated_globals and (mod_name, expr.id) in mutated_globals:
            if v is None or (func_globals and expr.id in func_globals):
                mgv = mutated_global_vals.get((mod_name, expr.id)) if mutated_global_vals else None
                t_set: set[TargetRef] = set(v.targets) if v is not None else set()
                if mgv is not None:
                    t_set.update(mgv.targets)
                return VarVal(strs=_TOP_STR, targets=frozenset(t_set))
        if v is not None:
            return v
        mod_val = index.get_module_env(mod_name).get(expr.id, _TOP_VAR)
        mod_info = index.modules.get(mod_name)
        if mod_info is not None:
            aliases = mod_info.alias_map.get(expr.id)
            if aliases and any(im == "packages.spine.ride_back" and isym == "BUTTONS" for im, isym in aliases):
                return VarVal(
                    strs=mod_val.strs,
                    targets=mod_val.targets | frozenset({TargetRef("protected_const", "packages.spine.ride_back.BUTTONS")}),
                    str_tuples=mod_val.str_tuples,
                    const_set=mod_val.const_set,
                )
        return mod_val

    if etype is ast.Lambda:
        if current_func is not None:
            lq = f"{current_func}.<lambda>@{expr.lineno}:{expr.col_offset}"
            return VarVal(strs=_TOP_STR, targets=frozenset({TargetRef("func", lq)}))
        return _TOP_VAR

    def sub(node: ast.AST, sub_env: dict[str, VarVal] = env, sub_depth: int = depth) -> VarVal:
        return _eval_expr_val(
            node,
            sub_env,
            index,
            mod_name,
            sub_depth,
            func_returns=func_returns,
            owner_class=owner_class,
            mutated_globals=mutated_globals,
            mutated_global_vals=mutated_global_vals,
            func_globals=func_globals,
            current_func=current_func,
        )

    def _apply_walrus_in_expr(node: ast.AST, target_env: dict[str, VarVal]) -> None:
        """Apply NamedExpr (`:=`) bindings inside `node` to `target_env` in evaluation order (P0-5)."""
        if isinstance(node, ast.NamedExpr):
            _apply_walrus_in_expr(node.value, target_env)
            if isinstance(node.target, ast.Name):
                target_env[node.target.id] = sub(node.value, target_env)
            return
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            return
        for ch in ast.iter_child_nodes(node):
            _apply_walrus_in_expr(ch, target_env)

    def _inline_sorted_arg(node: ast.AST, sub_env: dict[str, VarVal] = env) -> VarVal:
        """Unwrap ephemeral inline `sorted(immutable)` without letting stored `list` keep const_set."""
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "sorted"
            and node.args
            and all(kw.arg in ("key", "reverse") for kw in node.keywords)
        ):
            inner = sub(node.args[0], sub_env)
            cset = inner.const_set
            if cset is None and isinstance(node.args[0], (ast.Set, ast.List)):
                el_vs = [sub(e, sub_env) for e in node.args[0].elts]
                if el_vs and all(not ev.strs.is_top for ev in el_vs):
                    items_lit = {s for ev in el_vs for s in (ev.strs.values or ())}
                    if len(items_lit) <= MAX_CONST_STRS:
                        cset = frozenset(items_lit)
            if cset is not None:
                return VarVal(
                    strs=_TOP_STR,
                    targets=inner.targets,
                    str_tuples=frozenset({tuple(sorted(cset))}),
                    const_set=cset,
                )
            return inner
        return sub(node, sub_env)

    if isinstance(expr, ast.Tuple):
        # Immutable tuple: sound to retain constant string tuples/sets AND contained targets (P0-3).
        elem_vals = [sub(e) for e in expr.elts]
        all_const = all(not ev.strs.is_top for ev in elem_vals)
        tuples: frozenset[tuple[str, ...]] | None = None
        cset: frozenset[str] | None = None
        if all_const and elem_vals:
            combos: list[tuple[str, ...]] = [()]
            flat_items: set[str] = set()
            for ev in elem_vals:
                assert ev.strs.values is not None
                flat_items.update(ev.strs.values)
                new_combos: list[tuple[str, ...]] = []
                for c in combos:
                    for s in ev.strs.values:
                        new_combos.append((*c, s))
                        if len(new_combos) > MAX_CONST_STRS:
                            break
                    if len(new_combos) > MAX_CONST_STRS:
                        break
                combos = new_combos
                if len(combos) > MAX_CONST_STRS:
                    combos = []
                    break
            if combos:
                tuples = frozenset(combos)
            if len(flat_items) <= MAX_CONST_STRS:
                cset = frozenset(flat_items)
        targets: set[TargetRef] = set()
        for ev in elem_vals:
            targets.update(ev.targets)
        return VarVal(strs=_TOP_STR, targets=frozenset(targets), str_tuples=tuples, const_set=cset)

    if isinstance(expr, (ast.List, ast.Set)):
        # Mutable list/set: NEVER populate const_set/str_tuples (can be mutated via .append/.add) (P0-3)!
        # Still propagate any callable targets conservatively, and tag builtin_container for bound `.append`.
        elem_vals = [sub(e) for e in expr.elts]
        targets_ls: set[TargetRef] = {
            TargetRef("builtin_container", "list" if isinstance(expr, ast.List) else "set")
        }
        for ev in elem_vals:
            targets_ls.update(t for t in ev.targets if t.kind != "builtin_container")
        return VarVal(strs=_TOP_STR, targets=frozenset(targets_ls), str_tuples=None, const_set=None)

    if isinstance(expr, ast.Dict):
        # Mutable dict: NEVER populate const_set with values (P0-3)! Still propagate targets.
        targets_d: set[TargetRef] = {TargetRef("builtin_container", "dict")}
        for k, v in zip(expr.keys, expr.values):
            if k is not None:
                kv = sub(k)
                targets_d.update(t for t in kv.targets if t.kind != "builtin_container")
            vv = sub(v)
            targets_d.update(t for t in vv.targets if t.kind != "builtin_container")
        return VarVal(strs=_TOP_STR, targets=frozenset(targets_d), str_tuples=None, const_set=None)

    if isinstance(expr, ast.Subscript):
        base_sub = sub(expr.value)
        elem_targets = frozenset(
            t for t in base_sub.targets
            if t.kind != "builtin_container" and not (t.kind == "external" and t.name == "os.environ")
        )
        return VarVal(strs=_TOP_STR, targets=elem_targets)

    if isinstance(expr, ast.NamedExpr):
        return sub(expr.value)

    if isinstance(expr, (ast.GeneratorExp, ast.ListComp, ast.SetComp)):
        # Collect targets from comprehension elt/iter conservatively (P0-4)
        comp_targets: set[TargetRef] = set()
        sub_env_c = dict(env)
        for g in expr.generators:
            iv_c = sub(g.iter, sub_env_c)
            iv_elem = frozenset(t for t in iv_c.targets if t.kind != "builtin_container")
            comp_targets.update(iv_elem)
            for tname in _collect_target_names(g.target):
                sub_env_c[tname] = VarVal(strs=_TOP_STR, targets=iv_elem)
        elt_v_c = sub(expr.elt, sub_env_c)
        comp_targets.update(t for t in elt_v_c.targets if t.kind != "builtin_container")
        # Constant tuple expansion ONLY for single-generator GeneratorExp (immutable) over const_set/str_tuples
        if isinstance(expr, ast.GeneratorExp) and len(expr.generators) == 1 and not expr.generators[0].ifs:
            gen = expr.generators[0]
            if isinstance(gen.target, ast.Name):
                iter_v = _inline_sorted_arg(gen.iter)
                seq_items: list[str] | None = None
                if iter_v.str_tuples is not None and len(iter_v.str_tuples) == 1:
                    seq_items = list(next(iter(iter_v.str_tuples)))
                elif iter_v.const_set is not None:
                    seq_items = sorted(iter_v.const_set)
                if seq_items is not None and len(seq_items) <= MAX_CONST_STRS:
                    out_seq: list[str] = []
                    ok_gen = True
                    for item in seq_items:
                        sub_env = dict(env)
                        sub_env[gen.target.id] = VarVal(strs=StringVal.const(item))
                        ev = sub(expr.elt, sub_env)
                        if ev.strs.is_top or ev.strs.values is None or len(ev.strs.values) != 1:
                            ok_gen = False
                            break
                        out_seq.append(next(iter(ev.strs.values)))
                    if ok_gen and out_seq:
                        return VarVal(
                            strs=_TOP_STR,
                            targets=frozenset(comp_targets),
                            str_tuples=frozenset({tuple(out_seq)}),
                            const_set=frozenset(out_seq),
                        )
        if isinstance(expr, (ast.ListComp, ast.SetComp)):
            comp_targets.add(TargetRef("builtin_container", "list" if isinstance(expr, ast.ListComp) else "set"))
        return VarVal(strs=_TOP_STR, targets=frozenset(comp_targets))

    if isinstance(expr, ast.DictComp):
        comp_targets_d: set[TargetRef] = {TargetRef("builtin_container", "dict")}
        sub_env_d = dict(env)
        for g in expr.generators:
            iv_d = sub(g.iter, sub_env_d)
            iv_elem_d = frozenset(t for t in iv_d.targets if t.kind != "builtin_container")
            comp_targets_d.update(iv_elem_d)
            for tname in _collect_target_names(g.target):
                sub_env_d[tname] = VarVal(strs=_TOP_STR, targets=iv_elem_d)
        comp_targets_d.update(t for t in sub(expr.key, sub_env_d).targets if t.kind != "builtin_container")
        comp_targets_d.update(t for t in sub(expr.value, sub_env_d).targets if t.kind != "builtin_container")
        return VarVal(strs=_TOP_STR, targets=frozenset(comp_targets_d))

    if isinstance(expr, ast.Starred):
        return sub(expr.value)

    if isinstance(expr, ast.BinOp):
        left = sub(expr.left)
        right = sub(expr.right)
        if isinstance(expr.op, ast.Add):
            return VarVal(strs=_concat_str_vals(left.strs, right.strs))
        if isinstance(expr.op, ast.Div):
            if any(
                t.kind == "external" and t.name in ("pathlib.Path_instance", "pathlib.Path", "pathlib.PurePath", "pathlib.PurePosixPath", "pathlib.PureWindowsPath")
                for t in (*left.targets, *right.targets)
            ):
                return VarVal(strs=_TOP_STR, targets=frozenset({TargetRef("external", "pathlib.Path_instance")}))
        if isinstance(expr.op, ast.Mod):
            if left.strs.is_top or right.strs.is_top:
                return _TOP_VAR
            assert left.strs.values is not None and right.strs.values is not None
            out: set[str] = set()
            for fmt in left.strs.values:
                for arg in right.strs.values:
                    try:
                        out.add(fmt % arg)
                    except Exception:
                        return _TOP_VAR
                    if len(out) > MAX_CONST_STRS:
                        return _TOP_VAR
            return VarVal(strs=StringVal(frozenset(out)))
        return _TOP_VAR

    if isinstance(expr, ast.JoinedStr):
        acc = StringVal.const("")
        for part in expr.values:
            if isinstance(part, ast.Constant) and isinstance(part.value, str):
                acc = _concat_str_vals(acc, StringVal.const(part.value))
            elif isinstance(part, ast.FormattedValue):
                if part.conversion != -1 or part.format_spec is not None:
                    return _TOP_VAR
                pv = sub(part.value)
                acc = _concat_str_vals(acc, pv.strs)
            else:
                return _TOP_VAR
            if acc.is_top:
                return _TOP_VAR
        return VarVal(strs=acc)

    if _TEMPLATE_STR_TYPE and isinstance(expr, _TEMPLATE_STR_TYPE):
        return _TOP_VAR

    if isinstance(expr, ast.IfExp):
        test_env = dict(env)
        _apply_walrus_in_expr(expr.test, test_env)
        b1 = sub(expr.body, test_env)
        b2 = sub(expr.orelse, test_env)
        return b1.join(b2)

    if isinstance(expr, ast.BoolOp):
        bo_env = dict(env)
        acc_bo: VarVal | None = None
        for idx_bo, val_node in enumerate(expr.values):
            if idx_bo > 0:
                _apply_walrus_in_expr(expr.values[idx_bo - 1], bo_env)
            v_bo = sub(val_node, bo_env)
            acc_bo = v_bo if acc_bo is None else acc_bo.join(v_bo)
        return acc_bo if acc_bo is not None else _TOP_VAR

    if isinstance(expr, ast.Attribute):
        # `super().method` resolution across MRO bases (P0-5)
        if (
            owner_class is not None
            and isinstance(expr.value, ast.Call)
            and isinstance(expr.value.func, ast.Name)
            and expr.value.func.id == "super"
        ):
            mro = index.resolve_class_mro(owner_class)
            sup_targets: set[TargetRef] = set()
            for base_ci in mro[1:]:
                for finfo in base_ci.methods.get(expr.attr, ()):
                    sup_targets.add(TargetRef("func", finfo.qualname))
            return VarVal(strs=_TOP_STR, targets=frozenset(sup_targets))

        base = sub(expr.value)
        attr = expr.attr
        # Preserve tracked targets across `.__call__` / `.__get__` so `fn.__call__()` and `cur.execute.__call__()` stay tracked (P0-1)!
        if attr in ("__call__", "__get__") and base.targets:
            preserved = frozenset(
                t for t in base.targets
                if t.kind in ("func", "partial", "sql_exec", "getattr_result", "class", "instance", "external", "fw_callback")
            )
            if preserved:
                return VarVal(strs=_TOP_STR, targets=preserved)
        # Enum `.value` on a known constant enum member string (e.g. `Notice.WITHDRAWN.value`)
        if attr == "value" and not base.strs.is_top:
            return VarVal(strs=base.strs)
        # Bound SQL execution method alias (C4): `ex = cur.execute`, `ex = conn.pgconn.exec_`
        if attr in SQL_EXEC_METHODS:
            return VarVal(strs=_TOP_STR, targets=frozenset({TargetRef("sql_exec", attr)}))
        if attr == "pgconn":
            return VarVal(strs=_TOP_STR, targets=frozenset({TargetRef("sql_exec", "pgconn")}))
        if isinstance(expr.value, ast.Attribute) and expr.value.attr == "pgconn":
            return VarVal(strs=_TOP_STR, targets=frozenset({TargetRef("sql_exec", f"pgconn.{attr}")}))
        if any(t.kind == "sql_exec" and t.name == "pgconn" for t in base.targets):
            return VarVal(strs=_TOP_STR, targets=frozenset({TargetRef("sql_exec", f"pgconn.{attr}")}))
        # Bound method on a known built-in list/set/dict literal (e.g. `acts = []; add = acts.append`)
        if attr in ("append", "extend", "insert", "add", "update", "setdefault") and any(
            t.kind == "builtin_container" for t in base.targets
        ):
            return VarVal(strs=_TOP_STR, targets=frozenset({TargetRef("fw_callback", f"container.{attr}")}))
        # Module / class / instance attribute lookup: `mod.CONST`, `mod.func`, `Enum.MEMBER`, `Sub().base_method`
        targets: set[TargetRef] = set()
        str_val: StringVal | None = None
        str_tuples: frozenset[tuple[str, ...]] | None = None
        const_set: frozenset[str] | None = None
        for t in base.targets:
            if t.kind == "module":
                if t.name == "packages.spine.ride_back" and attr == "BUTTONS":
                    targets.add(TargetRef("protected_const", "packages.spine.ride_back.BUTTONS"))
                submod = f"{t.name}.{attr}"
                if submod in index.modules:
                    targets.add(TargetRef("module", submod))
                elif mutated_globals and (t.name, attr) in mutated_globals:
                    str_val = _TOP_STR
                    if mutated_global_vals and (t.name, attr) in mutated_global_vals:
                        targets.update(mutated_global_vals[(t.name, attr)].targets)
                else:
                    other_env = index.get_module_env(t.name)
                    if attr in other_env:
                        ov = other_env[attr]
                        targets.update(ov.targets)
                        str_val = ov.strs if str_val is None else str_val.join(ov.strs)
                        if ov.str_tuples is not None:
                            str_tuples = ov.str_tuples if str_tuples is None else (str_tuples | ov.str_tuples)
                        if ov.const_set is not None:
                            const_set = ov.const_set if const_set is None else (const_set | ov.const_set)
                    else:
                        resolved = index.resolve_symbol(t.name, attr)
                        if resolved:
                            targets.update(resolved)
                        elif t.name.startswith(SPINE_PREFIX):
                            targets.add(TargetRef("func", f"{t.name}.{attr}"))
            elif t.kind == "external":
                if t.name in ("pathlib.Path_instance", "pathlib.Path", "pathlib.PurePath", "pathlib.PurePosixPath", "pathlib.PureWindowsPath"):
                    targets.add(TargetRef("external", f"pathlib.Path_instance.{attr}"))
                    if attr in ("parent", "parents"):
                        targets.add(TargetRef("external", "pathlib.Path_instance"))
                else:
                    targets.add(TargetRef("external", f"{t.name}.{attr}"))
            elif t.kind in ("class", "instance"):
                # Walk full indexed MRO so `Sub(Base)().go()` & inherited class attrs resolve (P0-5, LA2 P0-1)!
                for cinfo in index.resolve_class_mro(t.name):
                    if attr in cinfo.methods:
                        for finfo in cinfo.methods[attr]:
                            is_unbound = t.kind == "class" and not (
                                isinstance(finfo.node, (ast.FunctionDef, ast.AsyncFunctionDef))
                                and any(
                                    isinstance(d, ast.Name) and d.id in ("classmethod", "staticmethod")
                                    for d in finfo.node.decorator_list
                                )
                            )
                            targets.add(TargetRef("func", finfo.qualname, unbound_method=is_unbound))
                    for cname, cexpr in cinfo.class_assigns:
                        if cname == attr:
                            cv = _eval_expr_val(cexpr, index.get_module_env(cinfo.module), index, cinfo.module, depth + 1)
                            targets.update(cv.targets)
                            str_val = cv.strs if str_val is None else str_val.join(cv.strs)
        return VarVal(
            strs=str_val if str_val is not None else _TOP_STR,
            targets=frozenset(targets),
            str_tuples=str_tuples,
            const_set=const_set,
        )

    if isinstance(expr, ast.Call):
        fn_val = sub(expr.func)
        arg_vals = [sub(a) for a in expr.args]
        kw_vals = {
            kw.arg: sub(kw.value)
            for kw in expr.keywords
            if kw.arg is not None
        }

        # String method calls (C1: MUST return TOP whenever ANY operand is TOP!)
        if isinstance(expr.func, ast.Attribute):
            method = expr.func.attr
            recv = sub(expr.func.value)
            if method == "replace":
                if recv.strs.is_top or len(arg_vals) < 2 or len(arg_vals) > 3 or expr.keywords:
                    return _TOP_VAR
                old_v, new_v = arg_vals[0].strs, arg_vals[1].strs
                if old_v.is_top or new_v.is_top:
                    return _TOP_VAR
                count = -1
                if len(arg_vals) == 3:
                    if isinstance(expr.args[2], ast.Constant) and isinstance(expr.args[2].value, int):
                        count = expr.args[2].value
                    else:
                        return _TOP_VAR
                assert recv.strs.values is not None and old_v.values is not None and new_v.values is not None
                out_s: set[str] = set()
                for b in recv.strs.values:
                    for o in old_v.values:
                        for n in new_v.values:
                            out_s.add(b.replace(o, n) if count == -1 else b.replace(o, n, count))
                            if len(out_s) > MAX_CONST_STRS:
                                return _TOP_VAR
                return VarVal(strs=StringVal(frozenset(out_s)))

            if method == "format":
                if recv.strs.is_top:
                    return _TOP_VAR
                if any(a.strs.is_top for a in arg_vals) or any(v.strs.is_top for v in kw_vals.values()):
                    return _TOP_VAR
                if any(kw.arg is None for kw in expr.keywords):
                    return _TOP_VAR
                assert recv.strs.values is not None
                # Cartesian product over constant args/kwargs
                pos_lists = [list(a.strs.values or ()) for a in arg_vals]
                kw_items = [(k, list(v.strs.values or ())) for k, v in kw_vals.items()]
                out_fmt: set[str] = set()
                for base_s in recv.strs.values:
                    # Simple bounded expansion
                    pos_combos: list[tuple[str, ...]] = [()]
                    for pl in pos_lists:
                        pos_combos = [(*pc, x) for pc in pos_combos for x in pl][: MAX_CONST_STRS + 1]
                    kw_combos: list[dict[str, str]] = [{}]
                    for k, vl in kw_items:
                        kw_combos = [{**kc, k: x} for kc in kw_combos for x in vl][: MAX_CONST_STRS + 1]
                    if len(pos_combos) > MAX_CONST_STRS or len(kw_combos) > MAX_CONST_STRS:
                        return _TOP_VAR
                    for pc in pos_combos:
                        for kc in kw_combos:
                            try:
                                out_fmt.add(base_s.format(*pc, **kc))
                            except Exception:
                                return _TOP_VAR
                            if len(out_fmt) > MAX_CONST_STRS:
                                return _TOP_VAR
                return VarVal(strs=StringVal(frozenset(out_fmt)))

            if method == "join":
                if recv.strs.is_top or len(arg_vals) != 1 or expr.keywords:
                    return _TOP_VAR
                join_arg = _inline_sorted_arg(expr.args[0])
                seq = join_arg.str_tuples
                if seq is None:
                    return _TOP_VAR
                assert recv.strs.values is not None
                out_j: set[str] = set()
                for sep in recv.strs.values:
                    for tup in seq:
                        out_j.add(sep.join(tup))
                        if len(out_j) > MAX_CONST_STRS:
                            return _TOP_VAR
                return VarVal(strs=StringVal(frozenset(out_j)))

            if method in ("strip", "lstrip", "rstrip", "lower", "upper"):
                if recv.strs.is_top or expr.keywords:
                    return _TOP_VAR
                if arg_vals and (len(arg_vals) != 1 or arg_vals[0].strs.is_top):
                    return _TOP_VAR
                assert recv.strs.values is not None
                out_m: set[str] = set()
                for s in recv.strs.values:
                    if not arg_vals:
                        out_m.add(getattr(s, method)())
                    else:
                        assert arg_vals[0].strs.values is not None
                        for ch in arg_vals[0].strs.values:
                            out_m.add(getattr(s, method)(ch))
                return VarVal(strs=StringVal(frozenset(out_m)) if len(out_m) <= MAX_CONST_STRS else _TOP_STR)

            if method in ("encode", "decode"):
                return _TOP_VAR

            if method in ("get", "pop") and recv.targets:
                # Propagate callable targets from `DISPATCH.get(k)()` / `FUNCS.pop()()` (but NOT `os.environ.get()`, which returns str!)
                elem_t = frozenset(
                    t for t in recv.targets
                    if t.kind != "builtin_container" and not (t.kind == "external" and t.name == "os.environ")
                )
                return VarVal(strs=_TOP_STR, targets=elem_t)

        # Propagate pathlib.Path instances across constructors & path-returning methods (P0-2)
        if any(
            t.kind == "external"
            and t.name in (
                "pathlib.Path",
                "pathlib.PurePath",
                "pathlib.PurePosixPath",
                "pathlib.PureWindowsPath",
                "pathlib.Path_instance.resolve",
                "pathlib.Path_instance.absolute",
                "pathlib.Path_instance.with_name",
                "pathlib.Path_instance.with_suffix",
                "pathlib.Path_instance.with_stem",
                "pathlib.Path_instance.joinpath",
            )
            for t in fn_val.targets
        ):
            return VarVal(strs=_TOP_STR, targets=frozenset({TargetRef("external", "pathlib.Path_instance")}))

        # Propagate value through `contextlib.nullcontext(x)` (P0-4)
        if arg_vals and any(
            t.kind == "external" and t.name in ("contextlib.nullcontext", "nullcontext")
            for t in fn_val.targets
        ):
            return arg_vals[0]

        # Audited static `_NoRedirect` handler in `packages.spine.api.oidc` (module-level urllib opener)
        if (
            mod_name == "packages.spine.api.oidc"
            and isinstance(expr.func, ast.Name)
            and expr.func.id == "type"
            and len(expr.args) == 3
            and isinstance(expr.args[0], ast.Constant)
            and expr.args[0].value == "_NoRedirect"
        ):
            return VarVal(strs=_TOP_STR, targets=frozenset({TargetRef("external", "urllib.request.HTTPRedirectHandler")}))

        # Safe stdlib / Pydantic curried constructors & decorator factories
        for ext_ctor in (
            "collections.namedtuple",
            "typing.NewType",
            "pydantic.field_validator",
            "pydantic.model_validator",
            "pydantic.field_serializer",
            "pydantic.model_serializer",
            "pydantic.functional_validators.field_validator",
            "pydantic.functional_validators.model_validator",
            "pydantic.functional_serializers.field_serializer",
            "pydantic.functional_serializers.model_serializer",
        ):
            if any(t.kind == "external" and t.name == ext_ctor for t in fn_val.targets):
                return VarVal(strs=_TOP_STR, targets=frozenset({TargetRef("external", ext_ctor)}))

        # Pure constant `re.sub(pat, repl, string)` (ONLY when all 3 operands are constant!)
        if any(t.kind == "external" and t.name == "re.sub" for t in fn_val.targets):
            if len(arg_vals) == 3 and not expr.keywords:
                p_v, r_v, s_v = arg_vals[0].strs, arg_vals[1].strs, arg_vals[2].strs
                if not p_v.is_top and not r_v.is_top and not s_v.is_top:
                    assert p_v.values is not None and r_v.values is not None and s_v.values is not None
                    out_re: set[str] = set()
                    for pat in p_v.values:
                        for rep in r_v.values:
                            for st in s_v.values:
                                try:
                                    out_re.add(re.sub(pat, rep, st))
                                except Exception:
                                    return _TOP_VAR
                                if len(out_re) > MAX_CONST_STRS:
                                    return _TOP_VAR
                    return VarVal(strs=StringVal(frozenset(out_re)))
            return _TOP_VAR

        # Pure immutable `frozenset(...)` / `tuple(...)` constructors (P0-3).
        # Note: `frozenset({"a", "b"})` has a direct literal set/list arg that cannot be mutated!
        # `sorted(...)` returns a MUTABLE list and therefore NEVER populates const_set/str_tuples on variables!
        if isinstance(expr.func, ast.Name) and expr.func.id in ("frozenset", "tuple") and arg_vals:
            src_v = _inline_sorted_arg(expr.args[0])
            lit_cset = src_v.const_set
            lit_tuples = src_v.str_tuples
            if lit_cset is None and isinstance(expr.args[0], (ast.Set, ast.List)):
                el_vs = [sub(e) for e in expr.args[0].elts]
                if el_vs and all(not ev.strs.is_top for ev in el_vs):
                    items_lit = {s for ev in el_vs for s in (ev.strs.values or ())}
                    if len(items_lit) <= MAX_CONST_STRS:
                        lit_cset = frozenset(items_lit)
                        if expr.func.id == "tuple" and all(ev.strs.values and len(ev.strs.values) == 1 for ev in el_vs):
                            lit_tuples = frozenset({tuple(next(iter(ev.strs.values or ())) for ev in el_vs)})
            return VarVal(
                strs=_TOP_STR,
                targets=frozenset(t for t in src_v.targets if t.kind != "builtin_container"),
                str_tuples=lit_tuples,
                const_set=lit_cset,
            )

        # Mutable `set(...)` / `list(...)` / `dict(...)` / `sorted(...)`: keep element targets only, NEVER const_set/str_tuples (P0-3)
        if isinstance(expr.func, ast.Name) and expr.func.id in ("set", "list", "dict", "sorted"):
            m_targets: set[TargetRef] = {
                TargetRef("builtin_container", "list" if expr.func.id in ("list", "sorted") else expr.func.id)
            }
            for av in (*arg_vals, *kw_vals.values()):
                m_targets.update(t for t in av.targets if t.kind != "builtin_container")
            return VarVal(strs=_TOP_STR, targets=frozenset(m_targets))

        # Propagate pathlib.Path / os.environ / protected_const / callable targets through pure selector/iterator builtins & 1-arg `type()` (LA P0-2, LA2 P0-2)
        if isinstance(expr.func, ast.Name) and expr.func.id in ("iter", "next", "reversed", "min", "max", "filter", "map", "zip") and arg_vals:
            it_targets: set[TargetRef] = set()
            for av_i in arg_vals:
                it_targets.update(t for t in av_i.targets if t.kind != "builtin_container")
            if it_targets:
                return VarVal(strs=_TOP_STR, targets=frozenset(it_targets))
        if isinstance(expr.func, ast.Name) and expr.func.id == "type" and len(arg_vals) == 1 and not expr.keywords:
            ty_targets = frozenset(
                t for t in arg_vals[0].targets
                if (t.kind == "external" and t.name in ("pathlib.Path_instance", "os.environ"))
                or t.kind == "protected_const"
            )
            if ty_targets:
                return VarVal(strs=_TOP_STR, targets=ty_targets)

        # Unwrap `staticmethod(fn)` / `classmethod(fn)` / `property(fn)` (P0-5)
        if isinstance(expr.func, ast.Name) and expr.func.id in ("staticmethod", "classmethod", "property"):
            wrap_t: set[TargetRef] = set()
            for av in (*arg_vals, *kw_vals.values()):
                wrap_t.update(av.targets)
            return VarVal(strs=_TOP_STR, targets=frozenset(wrap_t))

        # functools.partial(fn, *args, **kwargs) — preserve bound positional slot count, nested partials & *args/**kwargs (A4, LA P0-1, LA2 P0-1)
        is_partial = any(
            t.kind == "external" and t.name in ("functools.partial", "partial")
            for t in fn_val.targets
        )
        if is_partial and arg_vals:
            inner_targets = [t for t in arg_vals[0].targets if t.kind in ("func", "class", "instance", "partial", "external", "sql_exec")]
            bound_pos: list[str] = []
            for av in arg_vals[1:]:
                for t in av.targets:
                    bound_pos.append(t.name)
            bound_kw: list[tuple[str, str]] = []
            for k, kv in kw_vals.items():
                for t in kv.targets:
                    bound_kw.append((k, t.name))
            partial_has_starred = any(isinstance(a, ast.Starred) for a in expr.args) or any(
                kw.arg is None for kw in expr.keywords
            )
            ptargets: set[TargetRef] = set()
            for it in inner_targets:
                if it.kind == "partial":
                    ptargets.add(
                        TargetRef(
                            "partial",
                            it.name,
                            bound_args=tuple(sorted(set(it.bound_args) | set(bound_pos))),
                            bound_kwargs=tuple(sorted(set(it.bound_kwargs) | set(bound_kw))),
                            bound_pos_count=it.bound_pos_count + (len(arg_vals) - 1),
                            bound_kw_names=tuple(sorted(set(it.bound_kw_names) | set(kw_vals.keys()))),
                            has_starred=(it.has_starred or partial_has_starred),
                            unbound_method=it.unbound_method,
                        )
                    )
                else:
                    ptargets.add(
                        TargetRef(
                            "partial",
                            it.name,
                            bound_args=tuple(sorted(set(bound_pos))),
                            bound_kwargs=tuple(sorted(set(bound_kw))),
                            bound_pos_count=len(arg_vals) - 1,
                            bound_kw_names=tuple(sorted(kw_vals.keys())),
                            has_starred=partial_has_starred,
                            unbound_method=it.unbound_method,
                        )
                    )
            return VarVal(strs=_TOP_STR, targets=frozenset(ptargets))

        # Class instantiation `Runner(sink)` -> InstanceTarget carrying constructor arg callables (A4)
        class_targets = [t for t in fn_val.targets if t.kind == "class"]
        if class_targets:
            ctor_callables: list[str] = []
            for av in arg_vals:
                for t in av.targets:
                    if t.kind in ("func", "class", "instance", "partial", "sql_exec"):
                        ctor_callables.append(t.name)
            for kv in kw_vals.values():
                for t in kv.targets:
                    if t.kind in ("func", "class", "instance", "partial", "sql_exec"):
                        ctor_callables.append(t.name)
            inst_targets = {
                TargetRef(
                    "instance",
                    ct.name,
                    bound_args=tuple(sorted(set(ctor_callables))),
                )
                for ct in class_targets
            }
            return VarVal(strs=_TOP_STR, targets=frozenset(inst_targets))

        # getattr(obj, attr) -> resolve static spine/external targets OR tag getattr_result (P0-1, C4)
        if isinstance(expr.func, ast.Name) and expr.func.id == "getattr" and len(arg_vals) >= 2:
            obj_v = arg_vals[0]
            attr_s = arg_vals[1].strs
            if attr_s.is_top:
                return VarVal(strs=_TOP_STR, targets=frozenset({TargetRef("sql_exec", "<dynamic_getattr>")}))
            assert attr_s.values is not None
            g_targets: set[TargetRef] = set()
            if any(a in SQL_EXEC_METHODS for a in attr_s.values):
                g_targets.add(TargetRef("sql_exec", f"getattr:{','.join(sorted(attr_s.values))}"))
            for ot in obj_v.targets:
                if ot.kind == "module":
                    for a in attr_s.values:
                        resolved = index.resolve_symbol(ot.name, a)
                        if resolved:
                            g_targets.update(resolved)
                        elif ot.name.startswith(SPINE_PREFIX):
                            g_targets.add(TargetRef("func", f"{ot.name}.{a}"))
                elif ot.kind == "external":
                    for a in attr_s.values:
                        g_targets.add(TargetRef("external", f"{ot.name}.{a}"))
                elif ot.kind in ("class", "instance"):
                    for a in attr_s.values:
                        for cinfo in index.resolve_class_mro(ot.name):
                            for fi in cinfo.methods.get(a, ()):
                                g_targets.add(TargetRef("func", fi.qualname))
            # Always tag as getattr_result so `fn = getattr(obj, "x"); fn()` fails closed if invoked!
            g_targets.add(TargetRef("getattr_result", ",".join(sorted(attr_s.values))))
            return VarVal(strs=_TOP_STR, targets=frozenset(g_targets))

        # Inherited framework classmethod instantiation (e.g. `SneakModel.model_validate(...)`, `model_construct`) (R2 P0-3)
        if not fn_val.targets and isinstance(expr.func, ast.Attribute):
            recv_cls = sub(expr.func.value)
            cls_insts = {
                TargetRef("instance", rt.name)
                for rt in recv_cls.targets
                if rt.kind == "class"
            }
            if cls_insts:
                return VarVal(strs=_TOP_STR, targets=frozenset(cls_insts))

        # Propagate returned targets / sql_exec handles from known callees (P0-4)
        ret_targets: set[TargetRef] = set()
        if func_returns is not None:
            for ft in fn_val.targets:
                if ft.kind in ("func", "partial") and ft.name in func_returns:
                    ret_targets.update(func_returns[ft.name].targets)
                elif ft.kind == "instance":
                    for ci in index.resolve_class_mro(ft.name):
                        for cm in ci.methods.get("__call__", ()):
                            if cm.qualname in func_returns:
                                ret_targets.update(func_returns[cm.qualname].targets)

        # Pure constant-SQL-builder helper calls (`_contested_sql(...)`, `_where(...)`, etc.)
        func_targets = [t for t in fn_val.targets if t.kind == "func" and t.name in index.functions]
        if func_targets and depth <= 5:
            acc_ret: StringVal | None = None
            for ft in func_targets:
                for finfo in index.functions[ft.name]:
                    rv = _eval_pure_str_helper_call(finfo, arg_vals, kw_vals, index, depth + 1)
                    acc_ret = rv if acc_ret is None else acc_ret.join(rv)
            if acc_ret is not None and not acc_ret.is_top:
                return VarVal(strs=acc_ret, targets=frozenset(ret_targets))

        if ret_targets:
            return VarVal(strs=_TOP_STR, targets=frozenset(ret_targets))
        return _TOP_VAR

    return _TOP_VAR


# ---------------------------------------------------------------------------
# Static SQL Write Parser (Single-Pass PostgreSQL 18 Lexer + Paren-Depth SET) (P0-2, P0-7)
# ---------------------------------------------------------------------------

_PG_IDENT_PART = r'(?:"(?:""|[^"])*"|[A-Za-z_\u0080-\U0010ffff][A-Za-z0-9_$\u0080-\U0010ffff]*)'
_PG_QUAL_IDENT = rf"{_PG_IDENT_PART}(?:\s*\.\s*{_PG_IDENT_PART})*"

_SQL_WRITE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("INSERT", re.compile(rf"\bINSERT\s+INTO\s+({_PG_QUAL_IDENT})", re.IGNORECASE)),
    ("UPDATE", re.compile(rf"\bUPDATE\s+(?:ONLY\s+)?({_PG_QUAL_IDENT})", re.IGNORECASE)),
    ("DELETE", re.compile(rf"\bDELETE\s+FROM\s+(?:ONLY\s+)?({_PG_QUAL_IDENT})", re.IGNORECASE)),
    ("MERGE", re.compile(rf"\bMERGE\s+INTO\s+({_PG_QUAL_IDENT})", re.IGNORECASE)),
    ("TRUNCATE", re.compile(rf"\bTRUNCATE\s+(?:TABLE\s+)?({_PG_QUAL_IDENT})", re.IGNORECASE)),
    ("COPY", re.compile(rf"\bCOPY\s+(?:(\()|({_PG_QUAL_IDENT}))", re.IGNORECASE)),
    ("DDL", re.compile(rf"\b(?:CREATE|DROP|ALTER|GRANT|REVOKE)\s+(?:OR\s+REPLACE\s+)?(?:TEMP(?:ORARY)?\s+)?(?:TABLE|VIEW|INDEX|TRIGGER|FUNCTION|SCHEMA|ROLE|POLICY|RULE)?\s*({_PG_QUAL_IDENT})", re.IGNORECASE)),
    ("CALL", re.compile(rf"\b(?:CALL|DO)\b\s*({_PG_QUAL_IDENT}?)", re.IGNORECASE)),
    ("NOTIFY", re.compile(rf"\bNOTIFY\s+({_PG_QUAL_IDENT})", re.IGNORECASE)),
    ("LISTEN", re.compile(rf"\bLISTEN\s+({_PG_QUAL_IDENT})", re.IGNORECASE)),
    ("RESET", re.compile(rf"\bRESET\s+({_PG_QUAL_IDENT}|ALL)\b", re.IGNORECASE)),
    ("SET", re.compile(rf"\bSET\s+(?:(?:LOCAL|SESSION)\s+)?({_PG_QUAL_IDENT})", re.IGNORECASE)),
)

_UPDATE_AFTER_TABLE_RE = re.compile(
    rf"\s*(?:\*\s*)?(?:(?:AS\s+)?(?!(?:SET)\b){_PG_IDENT_PART}\s+)?SET\b",
    re.IGNORECASE,
)

_INSERT_AFTER_TABLE_RE = re.compile(
    rf"\s*(?:AS\s+{_PG_IDENT_PART}\s*)?\(",
    re.IGNORECASE,
)

_ON_CONFLICT_SET_HEADER_RE = re.compile(
    r"\bON\s+CONFLICT\b[^;]*?\bDO\s+UPDATE\s+SET\b",
    re.IGNORECASE | re.DOTALL,
)

_SET_END_KEYWORDS = frozenset({"WHERE", "FROM", "RETURNING", "ORDER", "LIMIT", "UNION", "INTERSECT", "EXCEPT"})
# PostgreSQL 18 dollar-quote tags allow Unicode identifier bytes (>= 0x80) as well as ASCII (P0-7)!
_DOLLAR_TAG_RE = re.compile(r"\$(?:[A-Za-z_\u0080-\U0010ffff][A-Za-z0-9_\u0080-\U0010ffff]*)?\$")
# Use negative lookbehind instead of `\b` so double-quoted PG identifiers (`"pg_notify"(...)`,
# `"spine"."evil_action"()`) ALWAYS match! (LA P0-7)
_PG_FUNC_CALL_RE = re.compile(rf'(?<![A-Za-z0-9_$\u0080-\U0010ffff"])({_PG_QUAL_IDENT})\s*\(', re.IGNORECASE)
_SET_CONFIG_CLEANED_RE = re.compile(r'(?<![A-Za-z0-9_$\u0080-\U0010ffff"])"?set_config"?\s*\(', re.IGNORECASE)
_SET_CONFIG_RAW_RE = re.compile(
    r'(?<![A-Za-z0-9_$\u0080-\U0010ffff"])(?:"?pg_catalog"?\s*\.\s*)?"?set_config"?\s*\(\s*(?:\'([^\']*)\')?',
    re.IGNORECASE,
)
_SELECT_INTO_RE = re.compile(
    rf"\bINTO\s+(?:(?:TEMP|TEMPORARY|UNLOGGED)\s+)?(?:TABLE\s+)?({_PG_QUAL_IDENT})",
    re.IGNORECASE,
)
_PG_UNICODE_IDENT_RE = re.compile(r'(?<![A-Za-z0-9_$\u0080-\U0010ffff])U&"', re.IGNORECASE)


def _strip_sql_comments_only(sql: str) -> str:
    """Strip `--` and nested `/* ... */` comments while preserving string literals verbatim."""
    out: list[str] = []
    n = len(sql)
    i = 0
    while i < n:
        ch = sql[i]
        if ch == "-" and i + 1 < n and sql[i + 1] == "-":
            i += 2
            while i < n and sql[i] != "\n":
                i += 1
            out.append(" ")
            continue
        if ch == "/" and i + 1 < n and sql[i + 1] == "*":
            depth = 1
            i += 2
            while i < n and depth > 0:
                if sql[i] == "/" and i + 1 < n and sql[i + 1] == "*":
                    depth += 1
                    i += 2
                elif sql[i] == "*" and i + 1 < n and sql[i + 1] == "/":
                    depth -= 1
                    i += 2
                else:
                    i += 1
            out.append(" ")
            continue
        if ch == "'" or (ch in ("E", "e") and i + 1 < n and sql[i + 1] == "'" and (i == 0 or not (sql[i - 1].isalnum() or sql[i - 1] in ("_", "$") or ord(sql[i - 1]) >= 0x80))):
            start = i
            is_escape = ch in ("E", "e")
            i += 2 if is_escape else 1
            while i < n:
                c = sql[i]
                if is_escape and c == "\\" and i + 1 < n:
                    i += 2
                    continue
                if c == "'":
                    if i + 1 < n and sql[i + 1] == "'":
                        i += 2
                        continue
                    i += 1
                    break
                i += 1
            out.append(sql[start:i])
            continue
        # PG18 `U&'...'` Unicode string literal
        if ch in ("U", "u") and i + 2 < n and sql[i + 1] == "&" and sql[i + 2] == "'" and (i == 0 or not (sql[i - 1].isalnum() or sql[i - 1] in ("_", "$") or ord(sql[i - 1]) >= 0x80)):
            start = i
            i += 3
            while i < n:
                if sql[i] == "'":
                    if i + 1 < n and sql[i + 1] == "'":
                        i += 2
                        continue
                    i += 1
                    break
                i += 1
            out.append(sql[start:i])
            continue
        # Unquoted identifier (including `$` inside identifiers like `a$b$`, NEVER a dollar-quote!) (LA P0-7)
        if ch.isalpha() or ch == "_" or ord(ch) >= 0x80:
            start = i
            i += 1
            while i < n and (sql[i].isalnum() or sql[i] in ("_", "$") or ord(sql[i]) >= 0x80):
                i += 1
            out.append(sql[start:i])
            continue
        if ch == "$":
            m_tag = _DOLLAR_TAG_RE.match(sql, i)
            if m_tag is not None:
                tag = m_tag.group(0)
                end_pos = sql.find(tag, m_tag.end())
                i = n if end_pos == -1 else end_pos + len(tag)
                out.append(" '' ")
                continue
        if ch == '"':
            start = i
            i += 1
            while i < n:
                if sql[i] == '"':
                    if i + 1 < n and sql[i + 1] == '"':
                        i += 2
                        continue
                    i += 1
                    break
                i += 1
            out.append(sql[start:i])
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def _strip_sql_noise(sql: str) -> str:
    """Single-pass PostgreSQL 18 lexer stripping strings & comments in strict lexical order (P0-2, P0-7, LA P0-7).

    Handles: single-quoted strings (`''`, `E'...'`, `U&'...'`), unquoted identifiers containing `$`
    (`a$b$` never falsely starts a dollar-quote!), Unicode `$tag$...$tag$` dollar-quoted strings,
    nested `/* ... */` block comments, `-- ...` line comments, and double-quoted identifiers.
    """
    out: list[str] = []
    n = len(sql)
    i = 0
    while i < n:
        ch = sql[i]
        # 1. Line comment `-- ... \n`
        if ch == "-" and i + 1 < n and sql[i + 1] == "-":
            i += 2
            while i < n and sql[i] != "\n":
                i += 1
            out.append(" ")
            continue
        # 2. Nested block comment `/* ... */`
        if ch == "/" and i + 1 < n and sql[i + 1] == "*":
            depth = 1
            i += 2
            while i < n and depth > 0:
                if sql[i] == "/" and i + 1 < n and sql[i + 1] == "*":
                    depth += 1
                    i += 2
                elif sql[i] == "*" and i + 1 < n and sql[i + 1] == "/":
                    depth -= 1
                    i += 2
                else:
                    i += 1
            out.append(" ")
            continue
        # 3. Single-quoted string (including `E'...'` PostgreSQL escape strings)
        if ch == "'" or (ch in ("E", "e") and i + 1 < n and sql[i + 1] == "'" and (i == 0 or not (sql[i - 1].isalnum() or sql[i - 1] in ("_", "$") or ord(sql[i - 1]) >= 0x80))):
            is_escape = ch in ("E", "e")
            i += 2 if is_escape else 1
            while i < n:
                c = sql[i]
                if is_escape and c == "\\" and i + 1 < n:
                    i += 2
                    continue
                if c == "'":
                    if i + 1 < n and sql[i + 1] == "'":
                        i += 2
                        continue
                    i += 1
                    break
                i += 1
            out.append(" '' ")
            continue
        # 3b. PG18 `U&'...'` Unicode string literal
        if ch in ("U", "u") and i + 2 < n and sql[i + 1] == "&" and sql[i + 2] == "'" and (i == 0 or not (sql[i - 1].isalnum() or sql[i - 1] in ("_", "$") or ord(sql[i - 1]) >= 0x80)):
            i += 3
            while i < n:
                if sql[i] == "'":
                    if i + 1 < n and sql[i + 1] == "'":
                        i += 2
                        continue
                    i += 1
                    break
                i += 1
            out.append(" '' ")
            continue
        # 3c. Unquoted identifier (including `$` inside identifiers like `a$b$`, NEVER starting a dollar-quote!) (LA P0-7)
        if ch.isalpha() or ch == "_" or ord(ch) >= 0x80:
            start = i
            i += 1
            while i < n and (sql[i].isalnum() or sql[i] in ("_", "$") or ord(sql[i]) >= 0x80):
                i += 1
            out.append(sql[start:i])
            continue
        # 4. Dollar-quoted string `$tag$...$tag$` (including PG18 non-ASCII tags!)
        if ch == "$":
            m_tag = _DOLLAR_TAG_RE.match(sql, i)
            if m_tag is not None:
                tag = m_tag.group(0)
                end_pos = sql.find(tag, m_tag.end())
                if end_pos == -1:
                    i = n
                else:
                    i = end_pos + len(tag)
                out.append(" '' ")
                continue
        # 5. Double-quoted identifier `"..."` (preserve verbatim so `"--"` isn't a comment)
        if ch == '"':
            start = i
            i += 1
            while i < n:
                if sql[i] == '"':
                    if i + 1 < n and sql[i + 1] == '"':
                        i += 2
                        continue
                    i += 1
                    break
                i += 1
            out.append(sql[start:i])
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def _scan_set_clause(cleaned: str, start: int) -> str:
    """Scan a SQL `SET ...` clause with full double-quote, parenthesis & CASE..END tracking (P0-2, R2 P0-4, P0-7).

    Never truncates at double-quoted aliases like `"from"`, at `)` inside function calls like
    `coalesce(a, b)`, at `FROM` inside `IS [NOT] DISTINCT FROM`, or inside `CASE ... END`.
    Stops ONLY at depth-0 `;`, closing `)` of an enclosing CTE/subquery, or depth-0
    unquoted terminating SQL keyword (`WHERE`, `FROM`, `RETURNING`, etc.).
    """
    n = len(cleaned)
    paren_depth = 0
    case_depth = 0
    prev_word = ""
    i = start
    while i < n:
        ch = cleaned[i]
        # Skip double-quoted identifiers verbatim so `"from"` / `"where"` NEVER terminate SET (P0-7)!
        if ch == '"':
            i += 1
            while i < n:
                if cleaned[i] == '"':
                    if i + 1 < n and cleaned[i + 1] == '"':
                        i += 2
                        continue
                    i += 1
                    break
                i += 1
            prev_word = ""
            continue
        if ch == "(":
            paren_depth += 1
            prev_word = ""
            i += 1
            continue
        if ch == ")":
            if paren_depth == 0:
                break
            paren_depth -= 1
            prev_word = ""
            i += 1
            continue
        if ch == ";" and paren_depth == 0:
            break
        if paren_depth == 0 and (ch.isalpha() or ch == "_"):
            j = i + 1
            while j < n and (cleaned[j].isalnum() or cleaned[j] == "_"):
                j += 1
            word = cleaned[i:j].upper()
            if word == "CASE":
                case_depth += 1
            elif word == "END" and case_depth > 0:
                case_depth -= 1
            elif case_depth == 0 and word in _SET_END_KEYWORDS:
                if not (word == "FROM" and prev_word == "DISTINCT"):
                    break
            prev_word = word
            i = j
            continue
        if not ch.isspace():
            prev_word = ""
        i += 1
    return cleaned[start:i]


def _normalize_sql_ident(raw: str) -> str:
    return re.sub(r"\s*\.\s*", ".", raw.replace('"', "").strip()).lower()


def _extract_update_columns(set_clause: str) -> set[str]:
    """Extract LHS column names from a SQL `SET col1 = ..., col2 = ...` clause (quote-aware)."""
    cols: set[str] = set()
    parts: list[str] = []
    depth = 0
    in_quote = False
    start = 0
    i = 0
    n = len(set_clause)
    while i < n:
        ch = set_clause[i]
        if ch == '"':
            if in_quote and i + 1 < n and set_clause[i + 1] == '"':
                i += 2
                continue
            in_quote = not in_quote
        elif not in_quote:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth = max(0, depth - 1)
            elif ch == "," and depth == 0:
                parts.append(set_clause[start:i])
                start = i + 1
        i += 1
    parts.append(set_clause[start:])
    for part in parts:
        lhs, sep, _ = part.partition("=")
        if not sep:
            continue
        lhs = lhs.strip().strip('"')
        if lhs.startswith("(") and lhs.endswith(")"):
            for sub in lhs[1:-1].split(","):
                name = sub.strip().strip('"').split(".")[-1].lower()
                if name:
                    cols.add(name)
        else:
            name = lhs.split(".")[-1].lower()
            if name:
                cols.add(name)
    return cols


def _extract_insert_columns(cleaned: str, after_table_pos: int) -> set[str]:
    """Extract explicit INSERT column list `(c1, c2, ...)` or return `{'*'}` for positional INSERT (P0-7)."""
    m_open = _INSERT_AFTER_TABLE_RE.match(cleaned, after_table_pos)
    if m_open is None:
        return {"*"}
    i = m_open.end()
    n = len(cleaned)
    depth = 1
    in_quote = False
    start = i
    while i < n and depth > 0:
        ch = cleaned[i]
        if ch == '"':
            if in_quote and i + 1 < n and cleaned[i + 1] == '"':
                i += 2
                continue
            in_quote = not in_quote
        elif not in_quote:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    break
        i += 1
    if depth != 0:
        return {"*"}
    col_str = cleaned[start:i]
    cols = {_normalize_sql_ident(part) for part in col_str.split(",") if part.strip()}
    return cols if cols else {"*"}


def extract_sql_writes(sql: str) -> list[tuple[str, str, set[str]]]:
    """Return list of `(op, table_lower, cols)` for every write & side-effecting PG call in `sql` (P0-2, P0-7)."""
    cleaned = _strip_sql_noise(sql)
    writes: list[tuple[str, str, set[str]]] = []

    # Track INSERT target positions so `ON CONFLICT ... DO UPDATE SET ...` binds to its INSERT table!
    insert_targets: list[tuple[int, str]] = [
        (m.start(), _normalize_sql_ident(m.group(1)))
        for m in _SQL_WRITE_PATTERNS[0][1].finditer(cleaned)
    ]
    for m in _ON_CONFLICT_SET_HEADER_RE.finditer(cleaned):
        prior = [tbl for pos, tbl in insert_targets if pos < m.start()]
        target_tbl = prior[-1] if prior else "<unknown>"
        set_clause = _scan_set_clause(cleaned, m.end())
        cols = _extract_update_columns(set_clause)
        writes.append(("UPDATE", target_tbl, cols))

    for op, pat in _SQL_WRITE_PATTERNS:
        for m in pat.finditer(cleaned):
            before = cleaned[: m.start()].upper()
            if op == "COPY":
                if m.group(1) == "(":
                    writes.append(("COPY", "<copy_query>", set()))
                else:
                    writes.append(("COPY", _normalize_sql_ident(m.group(2) or "<unknown>"), set()))
                continue
            tbl = _normalize_sql_ident(m.group(1) or "<unknown>")
            if op == "UPDATE":
                if re.search(r"\bFOR\s+(?:NO\s+KEY\s+)?$", before[-24:]):
                    continue
                if tbl == "set" and re.search(r"\bON\s+CONFLICT\b[^;]*\bDO\s+$", before):
                    continue
                # Bind EVERY UPDATE directly to its OWN SET clause (never reuse another CTE's cols!) (P0-7)
                m_set = _UPDATE_AFTER_TABLE_RE.match(cleaned, m.end())
                if m_set is not None:
                    set_clause = _scan_set_clause(cleaned, m_set.end())
                    cols = _extract_update_columns(set_clause)
                else:
                    cols = set()
                writes.append(("UPDATE", tbl, cols))
                continue
            if op == "INSERT":
                cols = _extract_insert_columns(cleaned, m.end())
                writes.append(("INSERT", tbl, cols))
                continue
            if op == "CALL":
                if m.group(0).upper().startswith("DO") and re.search(r"\bON\s+CONFLICT\b[^;]*$", before):
                    continue
            if op == "SET":
                # Match standalone `SET [LOCAL|SESSION] ...` statements only (never `UPDATE ... SET`) (LA P0-7)
                if not re.search(r"(?:^|;)\s*$", before):
                    continue
            writes.append((op, tbl, set()))

    # Detect `SELECT ... INTO [TEMP|UNLOGGED] [TABLE] tbl` (creating/writing a table) (LA P0-7)
    for stmt in cleaned.split(";"):
        if not re.search(r"\bSELECT\b", stmt, re.IGNORECASE):
            continue
        for m_into in _SELECT_INTO_RE.finditer(stmt):
            before_into = stmt[: m_into.start()].upper()
            if (
                re.search(r"\bSELECT\b", before_into)
                and not re.search(r"\b(?:INSERT|MERGE)\s+$", before_into)
                and not re.search(r"\bFETCH\b[^;]*\s+$", before_into)
            ):
                writes.append(("SELECT_INTO", _normalize_sql_ident(m_into.group(1)), set()))

    # Fail closed on PostgreSQL Unicode-escaped identifiers `U&"..."` outside comments/strings (LA P0-7)
    if _PG_UNICODE_IDENT_RE.search(cleaned):
        writes.append(("CALL", "pg_unicode_ident", set()))

    # Detect side-effecting PG functions (`set_config` outside allowlist, `pg_notify`, `pg_advisory_*`,
    # `lo_*`, custom PLpgSQL `schema.fn(...)`) including double-quoted identifiers (P0-7, LA P0-7)!
    no_comments = _strip_sql_comments_only(sql)
    # Check `set_config(...)` outside string literals
    if _SET_CONFIG_CLEANED_RE.search(cleaned):
        for m_sc in _SET_CONFIG_RAW_RE.finditer(no_comments):
            key_lit = m_sc.group(1)
            if key_lit is None or key_lit.lower() not in ALLOWED_SET_CONFIG_KEYS:
                writes.append(("CALL", "pg_func:set_config", set()))

    for m_fn in _PG_FUNC_CALL_RE.finditer(cleaned):
        fn_full = _normalize_sql_ident(m_fn.group(1))
        before_fn = cleaned[: m_fn.start()].upper()
        # Skip table + column list in `INSERT INTO schema.tbl (c1, c2)`
        if re.search(r"\bINSERT\s+INTO\s+$", before_fn[-24:]):
            continue
        if "." in fn_full:
            schema, _, fn_base = fn_full.rpartition(".")
            if fn_base in _FORBIDDEN_PG_SIDE_EFFECT_FUNCS:
                writes.append(("CALL", f"pg_func:{fn_base}", set()))
            elif schema != "pg_catalog" and fn_full not in ALLOWED_READONLY_SQL_FUNCS:
                writes.append(("CALL", f"pg_func:{fn_full}", set()))
        else:
            if fn_full in _FORBIDDEN_PG_SIDE_EFFECT_FUNCS:
                writes.append(("CALL", f"pg_func:{fn_full}", set()))

    return writes


# ---------------------------------------------------------------------------
# Import Allowlist & Transitive Module Re-export Auditor (P0-1, D2, D3, D5)
# ---------------------------------------------------------------------------

_FORBIDDEN_TRANSITIVE_ATTR_NAMES: frozenset[str] = frozenset({
    "__builtins__", "asyncio", "bdb", "builtins", "code", "codeop", "concurrent",
    "cProfile", "ctypes", "distutils", "ensurepip", "fcntl", "ftplib", "gc",
    "http", "importlib", "inspect", "io", "marshal", "mmap", "multiprocessing",
    "nt", "os", "pdb", "pickle", "pip", "pkgutil", "platform", "posix", "posixpath",
    "profile", "pty", "resource", "runpy", "select", "selectors", "shutil", "signal",
    "smtplib", "socket", "ssl", "subprocess", "sys", "sysconfig", "syslog",
    "telnetlib", "tempfile", "termios", "threading", "timeit", "trace", "tty",
    "urllib", "venv", "webbrowser", "zipimport", "_io", "_os", "_socket",
})


@functools.lru_cache(maxsize=4096)
def _is_importable_submodule(full: str) -> bool:
    """True iff `full` resolves to a real importable Python submodule, even when cold (P0-2)."""
    try:
        return importlib.util.find_spec(full) is not None
    except (ImportError, ValueError, ModuleNotFoundError, AttributeError):
        return False


def _is_forbidden_transitive_module_attr(base_ext: str, attr: str) -> bool:
    """True iff `base_ext.attr` accesses a transitive re-exported stdlib/3p module or cold lazy submodule (P0-1, P0-2)."""
    full = f"{base_ext}.{attr}"
    if full in ALLOWED_EXTERNAL_MODULES or full == "os.path":
        return False
    # Check live module object if loaded (or stdlib submodule) — catches EVERY re-exported ModuleType!
    mod_obj = sys.modules.get(base_ext)
    if mod_obj is None and base_ext == "os.path":
        mod_obj = os.path
    if mod_obj is not None:
        val = getattr(mod_obj, attr, None)
        if isinstance(val, types.ModuleType):
            return True
    # Cold lazy submodule detection via importlib.util.find_spec (catches `from logging import config`,
    # `from psycopg import sql`, `from email import parser`, etc. even when NOT in sys.modules!) (P0-2)
    if "." not in attr and attr.isidentifier() and _is_importable_submodule(full):
        return True
    if attr in _FORBIDDEN_TRANSITIVE_ATTR_NAMES:
        # Allow legitimate non-module attributes on allowed modules only if verified NOT a ModuleType
        if mod_obj is not None and hasattr(mod_obj, attr) and not isinstance(getattr(mod_obj, attr), types.ModuleType):
            return False
        return True
    return False


def _is_external_import_allowed(
    mod_name: str,
    target_mod: str,
    symbol: str | None,
    *,
    allow_oidc_net: bool = False,
    allow_understand_net: bool = False,
    allow_operator_scoped: bool = False,
    allow_non_api_scoped: bool = False,
) -> bool:
    if symbol == "*":
        return False
    if target_mod == SPINE_PREFIX or target_mod.startswith(SPINE_PREFIX + "."):
        return True
    if target_mod.startswith("tests_synthetic_") or target_mod == mod_name:
        return True

    def _check_scoped(candidate: str) -> bool:
        if allow_oidc_net and mod_name in OIDC_MODULES and candidate in OIDC_EXTRA_IMPORTS:
            return True
        if allow_understand_net and mod_name in UNDERSTAND_NET_MODULES and candidate in UNDERSTAND_EXTRA_IMPORTS:
            return True
        if allow_operator_scoped and candidate in OPERATOR_SCOPED_IMPORTS.get(mod_name, ()):
            return True
        if allow_non_api_scoped and candidate in NON_API_SCOPED_IMPORTS.get(mod_name, ()):
            return True
        return False

    # Enforce strict attribute allowlists on `from os/sys/logging/pathlib import ...` BEFORE module check (P0-1, P0-2)!
    if target_mod == "os" and symbol is not None:
        return symbol in ALLOWED_OS_ATTRS
    if target_mod == "sys" and symbol is not None:
        return symbol in ALLOWED_SYS_ATTRS
    if target_mod == "logging" and symbol is not None:
        if symbol in ALLOWED_LOGGING_ATTRS:
            return True
        if allow_non_api_scoped and symbol == "basicConfig":
            return True
        return False
    if target_mod == "pathlib" and symbol is not None:
        return symbol in ALLOWED_PATHLIB_ATTRS

    # Allow passive urllib opener construction (`HTTPRedirectHandler`/`build_opener`, no network I/O) at module init of OIDC_MODULES (LA2 P0-3)
    if mod_name in OIDC_MODULES and target_mod == "urllib.request" and symbol in ("HTTPRedirectHandler", "build_opener"):
        return True

    # Allow scoped submodule imports (e.g., `from urllib import request` in api/oidc.py) BEFORE cold-submodule block!
    if symbol is not None:
        full = f"{target_mod}.{symbol}"
        if full in ALLOWED_EXTERNAL_MODULES or _check_scoped(full):
            return True

    # Block `from <allowed_mod> import <reexported_or_lazy_submodule>` (e.g. `from pathlib import sys`,
    # `from logging import config`, `from psycopg import sql`, `from email import parser`) (P0-1, P0-2)!
    if symbol is not None and target_mod in ALLOWED_EXTERNAL_MODULES:
        if _is_forbidden_transitive_module_attr(target_mod, symbol):
            return False

    if target_mod in ALLOWED_EXTERNAL_MODULES:
        return True

    if _check_scoped(target_mod):
        return True
    if symbol is not None:
        allowed_syms = ALLOWED_EXTERNAL_SYMBOLS.get(target_mod)
        if allowed_syms is not None and symbol in allowed_syms:
            return True
    return False


def audit_module_imports(
    mod: ModuleInfo,
    *,
    surface: str,
    index: PackageIndex | None = None,
    allow_oidc_net: bool = False,
    allow_understand_net: bool = False,
    allow_operator_scoped: bool = False,
    allow_non_api_scoped: bool = False,
) -> list[Violation]:
    """Enforce closed positive external import allowlist on a module (including `*`-imports & D2 re-exports!)."""
    violations: list[Violation] = []
    for rec in mod.imports:
        target_mod = rec.module
        # Fail closed on ANY `from ... import *` (even intra-package!) (P0-1)
        if rec.symbol == "*":
            violations.append(
                Violation(
                    code="forbidden_star_import",
                    surface=surface,
                    location=f"{mod.name}:{rec.lineno}",
                    detail=f"Star import 'from {target_mod} import *' is forbidden (fail-closed)",
                )
            )
            continue

        # Intra-package import: check for cross-module re-export of disallowed external modules (D2)!
        if target_mod == SPINE_PREFIX or target_mod.startswith(SPINE_PREFIX + "."):
            if index is not None and rec.symbol and target_mod in index.modules:
                resolved = index.resolve_symbol(target_mod, rec.symbol)
                for ref in resolved:
                    if ref.kind == "external":
                        ext_mod = ref.name
                        ext_parts = ext_mod.rsplit(".", 1)
                        ok = _is_external_import_allowed(
                            mod.name,
                            ext_mod,
                            None,
                            allow_oidc_net=allow_oidc_net,
                            allow_understand_net=allow_understand_net,
                            allow_operator_scoped=allow_operator_scoped,
                            allow_non_api_scoped=allow_non_api_scoped,
                        )
                        if not ok and len(ext_parts) == 2:
                            ok = _is_external_import_allowed(
                                mod.name,
                                ext_parts[0],
                                ext_parts[1],
                                allow_oidc_net=allow_oidc_net,
                                allow_understand_net=allow_understand_net,
                                allow_operator_scoped=allow_operator_scoped,
                                allow_non_api_scoped=allow_non_api_scoped,
                            )
                        if not ok:
                            violations.append(
                                Violation(
                                    code="disallowed_external_import",
                                    surface=surface,
                                    location=f"{mod.name}:{rec.lineno}",
                                    detail=f"Re-exported external import '{ext_mod}' (via '{target_mod}.{rec.symbol}') is outside the closed positive allowlist",
                                )
                            )
            continue

        if _is_external_import_allowed(
            mod.name,
            target_mod,
            rec.symbol,
            allow_oidc_net=allow_oidc_net,
            allow_understand_net=allow_understand_net,
            allow_operator_scoped=allow_operator_scoped,
            allow_non_api_scoped=allow_non_api_scoped,
        ):
            continue

        shown = f"{target_mod}.{rec.symbol}" if rec.symbol else target_mod
        violations.append(
            Violation(
                code="disallowed_external_import",
                surface=surface,
                location=f"{mod.name}:{rec.lineno}",
                detail=f"External import '{shown}' is outside the closed positive allowlist",
            )
        )
    return violations


def audit_whole_spine_imports(index: PackageIndex) -> list[Violation]:
    """Enforce the closed external import allowlist across EVERY module in `packages/spine/`."""
    if index._whole_spine_import_violations is not None:
        return list(index._whole_spine_import_violations)
    violations: list[Violation] = []
    for mod_name, mod in sorted(index.modules.items()):
        if not (mod_name == SPINE_PREFIX or mod_name.startswith(SPINE_PREFIX + ".")):
            continue
        violations.extend(
            audit_module_imports(
                mod,
                surface="whole_spine_imports",
                index=index,
                allow_oidc_net=True,
                allow_understand_net=True,
                allow_operator_scoped=True,
                allow_non_api_scoped=True,
            )
        )
    index._whole_spine_import_violations = list(violations)
    return violations


# ---------------------------------------------------------------------------
# Fixed-Point Reachability, Call-Graph, Reflection & SQL Tracer
# ---------------------------------------------------------------------------

def _is_action_target(qualname: str) -> bool:
    if qualname in NON_ACTION_ALLOWLIST_IN_ACTION_PREFIXES:
        return False
    for prefix in ACTION_MODULE_PREFIXES:
        if qualname == prefix or qualname.startswith(prefix + "."):
            return True
    return False


_INSTANTIATION_LIFECYCLE_METHODS: frozenset[str] = frozenset({
    "__new__",
    "__init__",
    "__init_subclass__",
    "__post_init__",
    "model_post_init",
    "__del__",
    "__str__",
    "__repr__",
    "__format__",
    "__bool__",
    "__len__",
    "__eq__",
    "__hash__",
    "__enter__",
    "__exit__",
    "__aenter__",
    "__aexit__",
    "__iter__",
    "__next__",
    "__aiter__",
    "__anext__",
    "__getitem__",
    "__setitem__",
    "__getattr__",
    "__getattribute__",
    "__call__",
    "__contains__",
})

_FRAMEWORK_MODEL_OR_RESPONSE_BASES: frozenset[str] = frozenset({
    "BaseModel",
    "RootModel",
    "Response",
    "StarletteResponse",
    "JSONResponse",
    "HTMLResponse",
    "PlainTextResponse",
    "RedirectResponse",
    "StreamingResponse",
    "FileResponse",
    "BaseHTTPMiddleware",
})


def _block_always_exits(stmts: list[ast.stmt]) -> bool:
    """True iff every execution path through `stmts` terminates with raise/return."""
    for st in stmts:
        if isinstance(st, (ast.Raise, ast.Return)):
            return True
        if isinstance(st, ast.If) and st.orelse:
            if _block_always_exits(st.body) and _block_always_exits(st.orelse):
                return True
    return False


class SurfaceTracer:
    """Traces a set of root callables to fixed-point convergence under a surface policy."""

    def __init__(
        self,
        index: PackageIndex,
        *,
        surface: str,
        allow_actions: bool,
        allowed_writes: dict[str, WriteRule] | None,  # None => operator route (any static SQL ok)
        allow_oidc_net: bool = False,
        allow_understand_net: bool = False,
        allow_operator_scoped: bool = False,
        forbid_understand_action_calls: bool = False,
        module_init_owner: str | None = None,
        _init_visiting: frozenset[str] = frozenset(),
    ) -> None:
        self.index = index
        self.surface = surface
        self.allow_actions = allow_actions
        self.allowed_writes = allowed_writes
        self.allow_oidc_net = allow_oidc_net
        self.allow_understand_net = allow_understand_net
        self.allow_operator_scoped = allow_operator_scoped
        self.forbid_understand_action_calls = forbid_understand_action_calls
        self.module_init_owner = module_init_owner
        self._init_visiting: frozenset[str] = _init_visiting
        self._init_cycle_targets: set[str] = set()
        self._unbound_called_inits: set[str] = set()

        self.violations: list[Violation] = []
        self._seen_violations: set[Violation] = set()
        self.reachable_modules: set[str] = set()
        self.reachable_funcs: set[str] = set()
        self._dirty_funcs: set[str] = set()
        self.param_envs: dict[str, dict[str, VarVal]] = {}
        self.closure_envs: dict[str, dict[str, VarVal]] = {}
        self.return_vals: dict[str, VarVal] = {}
        self.callers: dict[str, set[str]] = {}
        self.mutated_globals: set[tuple[str, str]] = set()
        self.mutated_global_vals: dict[tuple[str, str], VarVal] = {}
        self.mutated_nonlocals: set[tuple[str, str]] = set()
        self.mutated_nonlocal_vals: dict[tuple[str, str], VarVal] = {}
        self.class_attr_envs: dict[str, dict[str, VarVal]] = {}
        self.class_attr_readers: dict[tuple[str, str], set[str]] = {}
        self.returned_classes: set[str] = set()
        self._audited_imports: set[str] = set()
        self._audited_module_bodies: set[str] = set()
        self._seeded_classes_all: set[str] = set()
        self._decorator_wrappers: dict[str, set[VarVal]] = {}
        self._decorator_factories: dict[str, set[tuple[VarVal, str]]] = {}
        self._untracked_param_calls: dict[str, set[str]] = {}
        self._root_endpoints: set[str] = set()

    def add_violation(self, code: str, location: str, detail: str) -> None:
        v = Violation(code=code, surface=self.surface, location=location, detail=detail)
        if v not in self._seen_violations:
            self._seen_violations.add(v)
            self.violations.append(v)

    def _audit_external_ref(self, mod_name: str, ext_name: str, loc: str) -> None:
        parts = ext_name.split(".")
        # Check every prefix -> attr step for transitive re-exported stdlib/3p modules (`os.path.os`, `pathlib.sys`) (P0-1)!
        for i in range(1, len(parts)):
            base = ".".join(parts[:i])
            attr = parts[i]
            full_prefix = f"{base}.{attr}"
            prefix_allowed = _is_external_import_allowed(
                mod_name,
                full_prefix,
                None,
                allow_oidc_net=self.allow_oidc_net,
                allow_understand_net=self.allow_understand_net,
                allow_operator_scoped=self.allow_operator_scoped,
            ) or (
                i + 1 < len(parts)
                and _is_external_import_allowed(
                    mod_name,
                    full_prefix,
                    parts[i + 1],
                    allow_oidc_net=self.allow_oidc_net,
                    allow_understand_net=self.allow_understand_net,
                    allow_operator_scoped=self.allow_operator_scoped,
                )
            )
            if not prefix_allowed and _is_forbidden_transitive_module_attr(base, attr):
                self.add_violation(
                    "forbidden_transitive_module_attr",
                    loc,
                    f"Access to transitive re-exported module attribute '{base}.{attr}' is forbidden",
                )
                return
            if base == "os" and attr not in ALLOWED_OS_ATTRS:
                self.add_violation(
                    "forbidden_os_attr",
                    loc,
                    f"Disallowed os attribute 'os.{attr}'",
                )
                return
            if base == "os.environ" and attr not in ALLOWED_OS_ENVIRON_ATTRS:
                self.add_violation(
                    "forbidden_os_environ_mutation",
                    loc,
                    f"Disallowed os.environ attribute/method 'os.environ.{attr}'",
                )
                return
            if base == "sys" and attr not in ALLOWED_SYS_ATTRS:
                self.add_violation(
                    "forbidden_sys_attr",
                    loc,
                    f"Disallowed sys attribute 'sys.{attr}'",
                )
                return
            if base == "logging" and attr not in ALLOWED_LOGGING_ATTRS:
                self.add_violation(
                    "forbidden_logging_attr",
                    loc,
                    f"Disallowed logging attribute 'logging.{attr}'",
                )
                return
            if base == "pathlib" and attr not in ALLOWED_PATHLIB_ATTRS and attr != "Path_instance":
                self.add_violation(
                    "forbidden_pathlib_attr",
                    loc,
                    f"Disallowed pathlib attribute 'pathlib.{attr}'",
                )
                return
            if base == "pathlib.Path_instance":
                if attr not in ALLOWED_PATH_METHODS:
                    self.add_violation(
                        "forbidden_pathlib_attr",
                        loc,
                        f"Disallowed pathlib.Path method/attribute '.{attr}'",
                    )
                return
        if ext_name == "pathlib.Path_instance":
            return
        if _is_external_import_allowed(
            mod_name,
            ext_name,
            None,
            allow_oidc_net=self.allow_oidc_net,
            allow_understand_net=self.allow_understand_net,
            allow_operator_scoped=self.allow_operator_scoped,
        ):
            return
        for cut in range(len(parts) - 1, 0, -1):
            head = ".".join(parts[:cut])
            sym = parts[cut] if cut < len(parts) else None
            if _is_external_import_allowed(
                mod_name,
                head,
                sym,
                allow_oidc_net=self.allow_oidc_net,
                allow_understand_net=self.allow_understand_net,
                allow_operator_scoped=self.allow_operator_scoped,
            ):
                return
        self.add_violation(
            "disallowed_external_import",
            loc,
            f"External reference '{ext_name}' is outside the closed positive allowlist",
        )

    def _audit_module_init_cached(self, mod_name: str, visiting: frozenset[str]) -> tuple[list[Violation], set[str]]:
        """Audit a single module's top-level init & transitive imports with policy-scoped cycle-safe O(N) caching (P0-3, LA P0-3, LA2 P0-3)."""
        cache_key = (mod_name, self.allow_oidc_net, self.allow_understand_net, self.allow_operator_scoped)
        cached = self.index._module_init_cache.get(cache_key)
        if cached is not None:
            return cached, set()
        if mod_name in visiting:
            return [], {mod_name}
        mod = self.index.modules.get(mod_name)
        if mod is None:
            return [], set()
        init_tracer = SurfaceTracer(
            self.index,
            surface=f"module_init:{mod_name}",
            allow_actions=False,
            allowed_writes=PUBLIC_HOOK_ALLOWED_WRITES,
            allow_oidc_net=self.allow_oidc_net,
            allow_understand_net=self.allow_understand_net,
            allow_operator_scoped=self.allow_operator_scoped,
            module_init_owner=mod_name,
            _init_visiting=visiting | {mod_name},
        )
        init_tracer._audited_imports.add(mod_name)
        init_tracer._audit_module_body(mod)
        init_tracer.run_to_fixpoint()
        viols = list(init_tracer.violations)
        unresolved_cycles = init_tracer._init_cycle_targets - {mod_name}
        if not unresolved_cycles:
            self.index._module_init_cache[cache_key] = viols
        return viols, unresolved_cycles

    def _touch_module(self, mod_name: str) -> None:
        if mod_name in self._audited_imports:
            return
        self._audited_imports.add(mod_name)
        mod = self.index.modules.get(mod_name)
        if mod is None:
            return
        self.reachable_modules.add(mod_name)
        # During recursive module-init auditing, `packages.spine.*` import statements are already audited
        # by `audit_whole_spine_imports`, while every executed external reference in the module body IS
        # checked against `self.allow_oidc_net / self.allow_understand_net / self.allow_operator_scoped` (LA2 P0-3).
        skip_spine_import_audit = (
            self.module_init_owner is not None
            and (mod_name == SPINE_PREFIX or mod_name.startswith(SPINE_PREFIX + "."))
        )
        if not skip_spine_import_audit:
            for v in audit_module_imports(
                mod,
                surface=self.surface,
                index=self.index,
                allow_oidc_net=self.allow_oidc_net,
                allow_understand_net=self.allow_understand_net,
                allow_operator_scoped=self.allow_operator_scoped,
            ):
                self.add_violation(v.code, v.location, v.detail)
        # Audit module-level statements, top-level class bodies, decorators & default args once per (module, policy) (P0-3, LA P0-3, LA2 P0-3)!
        if self.module_init_owner is not None:
            return
        viols, _ = self._audit_module_init_cached(mod_name, frozenset())
        for v in viols:
            self.add_violation(v.code, v.location, v.detail)

    def _audit_module_body(self, mod: ModuleInfo) -> None:
        """Trace top-level statements, top-level class bodies, decorators, defaults & imported sibling bodies (P0-3, LA P0-3, LA2 P0-3)."""
        if mod.name in self._audited_module_bodies:
            return
        self._audited_module_bodies.add(mod.name)
        cached_sub = self.index._module_init_cache.get(
            (mod.name, self.allow_oidc_net, self.allow_understand_net, self.allow_operator_scoped)
        )
        if cached_sub is not None:
            for v in cached_sub:
                self.add_violation(v.code, v.location, v.detail)
            return
        if not (mod.name == SPINE_PREFIX or mod.name.startswith(SPINE_PREFIX + ".")):
            if mod.name not in self._audited_imports:
                self._audited_imports.add(mod.name)
                for v in audit_module_imports(
                    mod,
                    surface=self.surface,
                    index=self.index,
                    allow_oidc_net=self.allow_oidc_net,
                    allow_understand_net=self.allow_understand_net,
                    allow_operator_scoped=self.allow_operator_scoped,
                ):
                    self.add_violation(v.code, v.location, v.detail)

        def _is_main_guard(stmt: ast.stmt) -> bool:
            return (
                isinstance(stmt, ast.If)
                and isinstance(stmt.test, ast.Compare)
                and len(stmt.test.ops) == 1
                and isinstance(stmt.test.ops[0], ast.Eq)
                and len(stmt.test.comparators) == 1
                and isinstance(stmt.test.left, ast.Name)
                and stmt.test.left.id == "__name__"
                and isinstance(stmt.test.comparators[0], ast.Constant)
                and stmt.test.comparators[0].value == "__main__"
            )

        body_stmts = [s for s in mod.tree.body if not _is_main_guard(s)]
        synth_node = ast.FunctionDef(
            name="<module>",
            args=ast.arguments(
                posonlyargs=[], args=[], vararg=None, kwonlyargs=[], kw_defaults=[], kwarg=None, defaults=[]
            ),
            body=body_stmts or [ast.Pass()],
            decorator_list=[],
            lineno=1,
            col_offset=0,
        )
        synth_info = FunctionInfo(
            module=mod.name,
            qualname=f"{mod.name}.<module>",
            node=synth_node,
            owner_class=None,
            lineno=1,
            params=(),
            kwonly_params=(),
            vararg=None,
            kwarg=None,
        )
        self._analyze_function(synth_info, is_module_body=True)

    def seed_function(self, qualname: str, initial_params: dict[str, VarVal] | None = None) -> bool:
        """Add `qualname` to the reachable set and merge `initial_params`. Returns True if changed."""
        changed = False
        if qualname not in self.reachable_funcs:
            self.reachable_funcs.add(qualname)
            self._dirty_funcs.add(qualname)
            changed = True
        if qualname in self.index.functions:
            for finfo in self.index.functions[qualname]:
                self._touch_module(finfo.module)
        elif qualname.startswith(SPINE_PREFIX + "."):
            # Fail closed on missing intra-package function (D1)!
            self.add_violation(
                "unresolved_intra_package_call",
                qualname,
                f"Intra-package target '{qualname}' is missing from the AST index (fail-closed)",
            )
        if initial_params:
            cur = self.param_envs.setdefault(qualname, {})
            for k, v in initial_params.items():
                if k not in cur:
                    cur[k] = v
                    changed = True
                else:
                    joined = cur[k].join(v)
                    if joined != cur[k]:
                        cur[k] = joined
                        changed = True
            if changed:
                self._dirty_funcs.add(qualname)
        return changed

    def _is_model_or_response_class(self, cls_qual: str) -> bool:
        for cinfo in self.index.classes.get(cls_qual, ()):
            for b in cinfo.bases:
                tail = b.split(".")[-1]
                if tail in _FRAMEWORK_MODEL_OR_RESPONSE_BASES:
                    return True
        return False

    def seed_class_instantiation(
        self, cls_qual: str, ctor_bound_targets: tuple[str, ...] = ()
    ) -> bool:
        """Seed ALL methods across full MRO + metaclasses on instantiated user classes (P0-5).

        Only `packages.spine.understand.health_store.DbProviderHealth` (which exposes a pure
        read-only `.is_open` property on outside routes while worker-only `.record`/`.admit`
        live on the same class) restricts to dunders + accessed properties.
        """
        if cls_qual != "packages.spine.understand.health_store.DbProviderHealth":
            return self.seed_class_all_methods(cls_qual, ctor_bound_targets)
        changed = False
        for cinfo in self.index.resolve_class_mro(cls_qual):
            self._touch_module(cinfo.module)
            for mname, mlist in cinfo.methods.items():
                if (mname.startswith("__") and mname.endswith("__")) or mname in _INSTANTIATION_LIFECYCLE_METHODS:
                    for finfo in mlist:
                        if self.seed_function(finfo.qualname):
                            changed = True
        for bound_name in ctor_bound_targets:
            if bound_name in self.index.functions:
                if self.seed_function(bound_name):
                    changed = True
            elif bound_name in self.index.classes:
                if self.seed_class_all_methods(bound_name):
                    changed = True
        return changed

    def seed_class_all_methods(
        self, cls_qual: str, ctor_bound_targets: tuple[str, ...] = ()
    ) -> bool:
        """Seed ALL methods across `cls_qual`'s full indexed MRO, metaclasses, and decorators (A3-A5, P0-5)."""
        changed = False
        if cls_qual not in self.index.classes:
            if cls_qual.startswith(SPINE_PREFIX + "."):
                self.add_violation(
                    "unresolved_intra_package_call",
                    cls_qual,
                    f"Intra-package class '{cls_qual}' is missing from the AST index",
                )
            return False
        mro = self.index.resolve_class_mro(cls_qual)
        for cinfo in mro:
            self._touch_module(cinfo.module)
            for mlist in cinfo.methods.values():
                for finfo in mlist:
                    if self.seed_function(finfo.qualname):
                        changed = True
            # Audit class decorators once per class (including decorator factories `@make_dec(sink)` & returned wrappers) (R2 P0-1)
            if cinfo.qualname not in self._seeded_classes_all:
                self._seeded_classes_all.add(cinfo.qualname)
                menv = self.index.get_module_env(cinfo.module)
                cls_arg = VarVal(strs=_TOP_STR, targets=frozenset({TargetRef("class", cinfo.qualname)}))
                cls_loc = f"{cinfo.qualname}:{cinfo.lineno}"
                for dec in cinfo.decorator_list:
                    dv = _eval_expr_val(dec, menv, self.index, cinfo.module, func_returns=self.return_vals)
                    if dv.targets:
                        if self._register_decorator_targets(dv.targets, cls_arg, cls_loc):
                            changed = True
                    # Also audit calls inside decorator expressions (`@make_dec("tag")`, `@make_dec(sink)`)
                    for dnode in ast.walk(dec):
                        if isinstance(dnode, ast.Call):
                            cf = _eval_expr_val(dnode.func, menv, self.index, cinfo.module, func_returns=self.return_vals)
                            cargs = [_eval_expr_val(a, menv, self.index, cinfo.module, func_returns=self.return_vals) for a in dnode.args]
                            ckws = {kw.arg: _eval_expr_val(kw.value, menv, self.index, cinfo.module, func_returns=self.return_vals) for kw in dnode.keywords if kw.arg is not None}
                            if cf.targets:
                                self._dispatch_to_targets(cf.targets, cargs, ckws, cls_loc)
                                if dnode is dec:
                                    if self._register_decorator_factory(cf.targets, cls_arg, cls_loc):
                                        changed = True
                            for av in (*cargs, *ckws.values()):
                                for t in av.targets:
                                    if t.kind == "func" and t.name in self.index.functions:
                                        if self.seed_function(t.name):
                                            changed = True
                                    elif t.kind == "class" and t.name in self.index.classes:
                                        if self.seed_class_all_methods(t.name):
                                            changed = True
        # Seed any metaclass (`class X(metaclass=EvilMeta): ...`) (P0-5)
        for meta_q in self.index.resolve_class_metaclasses(cls_qual):
            if meta_q in self.index.classes:
                if self.seed_class_all_methods(meta_q):
                    changed = True
            elif meta_q in self.index.functions:
                if self.seed_function(meta_q):
                    changed = True
        # Also seed any callables bound to the instance via constructor args (A4)
        for bound_name in ctor_bound_targets:
            if bound_name in self.index.functions:
                if self.seed_function(bound_name):
                    changed = True
            elif bound_name in self.index.classes:
                if self.seed_class_all_methods(bound_name):
                    changed = True
        return changed

    def run_to_fixpoint(self, *, max_steps: int = 4096) -> None:
        """Iterate worklist-driven abstract interpretation until exact convergence (D6, P1-1)."""
        steps = 0
        while self._dirty_funcs and steps < max_steps:
            steps += 1
            batch = sorted(self._dirty_funcs)
            self._dirty_funcs.clear()
            for qname in batch:
                # Action-plane check (synthetic `.<module>` frame itself is never an action call; statements inside it ARE checked!)
                is_synth_module_frame = qname.endswith(".<module>")
                same_mod_init = (
                    self.module_init_owner is not None
                    and _is_action_target(self.module_init_owner)
                    and qname.startswith(self.module_init_owner + ".")
                )
                if not self.allow_actions and not is_synth_module_frame and not same_mod_init and _is_action_target(qname):
                    self.add_violation(
                        "unauthenticated_action_reach",
                        qname,
                        f"Surface '{self.surface}' reaches action-plane callable '{qname}'",
                    )
                if self.forbid_understand_action_calls and _is_action_target(qname) and not qname.startswith("packages.spine.understand."):
                    self.add_violation(
                        "understand_action_reach",
                        qname,
                        f"Understand layer reaches action-plane callable '{qname}'",
                    )
                for finfo in self.index.functions.get(qname, ()):
                    self._analyze_function(finfo)
        if self._dirty_funcs:
            self.add_violation(
                "fixpoint_budget_exceeded",
                self.surface,
                f"Fixpoint tracer did not converge within {max_steps} steps ({len(self._dirty_funcs)} functions remaining)",
            )

    def _merge_closure_env(self, child_qual: str, outer_env: dict[str, VarVal]) -> bool:
        """Propagate enclosing scope bindings into nested def / lambda closure (P0-4)."""
        changed = False
        cur = self.closure_envs.setdefault(child_qual, {})
        for k, v in outer_env.items():
            # Only carry bindings that hold targets or finite constants (skip noisy module defaults if unchanged)
            if not v.targets and v.strs.is_top and v.const_set is None and v.str_tuples is None:
                continue
            prev = cur.get(k)
            if prev is None:
                cur[k] = v
                changed = True
            else:
                merged = prev.join(v)
                if merged != prev:
                    cur[k] = merged
                    changed = True
        if changed and child_qual in self.reachable_funcs:
            self._dirty_funcs.add(child_qual)
        return changed

    def _seed_target_ref(self, rt: TargetRef) -> bool:
        """Seed any callable, class, instance, or partial TargetRef."""
        if rt.kind == "func" and rt.name in self.index.functions:
            return self.seed_function(rt.name)
        if rt.kind == "class" and rt.name in self.index.classes:
            return self.seed_class_all_methods(rt.name)
        if rt.kind == "instance" and rt.name in self.index.classes:
            return self.seed_class_all_methods(rt.name, rt.bound_args)
        if rt.kind == "partial":
            prev = self._call_added_work if hasattr(self, "_call_added_work") else False
            self._call_added_work = False
            self._seed_partial_target(rt)
            added = self._call_added_work
            self._call_added_work = prev or added
            return added
        return False

    def _register_decorator_targets(
        self,
        dec_targets: frozenset[TargetRef],
        decorated_arg: VarVal,
        loc: str,
        caller_qual: str | None = None,
    ) -> bool:
        """Dispatch decorator targets and seed any wrapper they return (transitively to fixpoint) (R2 P0-1)."""
        changed = False
        self._dispatch_to_targets(dec_targets, [decorated_arg], {}, loc, caller_qual=caller_qual)
        for dt in dec_targets:
            if dt.kind in ("func", "partial", "class", "instance"):
                wset = self._decorator_wrappers.setdefault(dt.name, set())
                if decorated_arg not in wset:
                    wset.add(decorated_arg)
                    changed = True
                if dt.name in self.return_vals:
                    for rt in self.return_vals[dt.name].targets:
                        if self._seed_target_ref(rt):
                            changed = True
                        if rt.kind in ("func", "partial", "class", "instance"):
                            self._decorator_wrappers.setdefault(rt.name, set()).add(decorated_arg)
                if dt.kind in ("class", "instance") and dt.name in self.index.classes:
                    for ci in self.index.resolve_class_mro(dt.name):
                        for cm in ci.methods.get("__call__", ()):
                            self._decorator_wrappers.setdefault(cm.qualname, set()).add(decorated_arg)
                            if cm.qualname in self.return_vals:
                                for rt in self.return_vals[cm.qualname].targets:
                                    if self._seed_target_ref(rt):
                                        changed = True
        return changed

    def _register_decorator_factory(
        self,
        factory_targets: frozenset[TargetRef],
        decorated_arg: VarVal,
        loc: str,
        caller_qual: str | None = None,
    ) -> bool:
        """Register a decorator factory (`@make_dec(...)`) so its returned decorator is dispatched & wrapper-seeded (R2 P0-1)."""
        changed = False
        for ft in factory_targets:
            if ft.kind in ("func", "partial", "class", "instance"):
                names_to_watch = [ft.name]
                if ft.kind in ("class", "instance") and ft.name in self.index.classes:
                    for ci in self.index.resolve_class_mro(ft.name):
                        for cm in ci.methods.get("__call__", ()):
                            names_to_watch.append(cm.qualname)
                for fn_q in names_to_watch:
                    fset = self._decorator_factories.setdefault(fn_q, set())
                    entry = (decorated_arg, loc)
                    if entry not in fset:
                        fset.add(entry)
                        changed = True
                    if caller_qual is not None:
                        self.callers.setdefault(fn_q, set()).add(caller_qual)
                    if fn_q in self.return_vals:
                        ret_t = self.return_vals[fn_q].targets
                        if ret_t:
                            if self._register_decorator_targets(ret_t, decorated_arg, loc, caller_qual=caller_qual):
                                changed = True
        return changed

    def _record_return_val(self, qualname: str, rv: VarVal) -> None:
        prev = self.return_vals.get(qualname)
        merged = rv if prev is None else prev.join(rv)
        if merged != prev:
            self.return_vals[qualname] = merged
            for caller_q in self.callers.get(qualname, ()):
                self._dirty_funcs.add(caller_q)
            # Propagate decorator factory -> returned decorator -> returned wrapper to fixpoint (R2 P0-1)!
            if qualname in self._decorator_factories and merged.targets:
                for dec_arg, dec_loc in list(self._decorator_factories[qualname]):
                    self._register_decorator_targets(merged.targets, dec_arg, dec_loc)
            if qualname in self._decorator_wrappers and merged.targets:
                dec_args = list(self._decorator_wrappers[qualname])
                for rt in merged.targets:
                    self._seed_target_ref(rt)
                    if rt.kind in ("func", "partial", "class", "instance"):
                        wset = self._decorator_wrappers.setdefault(rt.name, set())
                        for da in dec_args:
                            wset.add(da)

    def _analyze_function(self, finfo: FunctionInfo, *, is_module_body: bool = False) -> bool:
        changed = False
        mod_name = finfo.module
        mod_env = self.index.get_module_env(mod_name)
        # Local-only env (falls back to mod_env in _eval_expr_val): 20x faster joins & closures!
        env: dict[str, VarVal] = {}
        # Collect `global`, `nonlocal`, and `self`-reassignment targets in this function scope (without entering nested defs/classes) (P0-5, LA P0-1, LA P0-5)
        func_globals: set[str] = set()
        func_nonlocals: set[str] = set()
        self_reassigned = False
        if not isinstance(finfo.node, ast.Lambda):
            gstack: list[ast.AST] = list(finfo.node.body)
            while gstack:
                gn = gstack.pop()
                if isinstance(gn, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
                    continue
                if isinstance(gn, ast.Global):
                    func_globals.update(gn.names)
                elif isinstance(gn, ast.Nonlocal):
                    func_nonlocals.update(gn.names)
                else:
                    if isinstance(gn, ast.Assign):
                        for t_s in gn.targets:
                            if "self" in _collect_target_names(t_s):
                                self_reassigned = True
                    elif isinstance(gn, (ast.AnnAssign, ast.AugAssign)):
                        if "self" in _collect_target_names(gn.target):
                            self_reassigned = True
                    elif isinstance(gn, (ast.For, ast.AsyncFor)):
                        if "self" in _collect_target_names(gn.target):
                            self_reassigned = True
                    elif isinstance(gn, (ast.With, ast.AsyncWith)):
                        for it_s in gn.items:
                            if it_s.optional_vars is not None and "self" in _collect_target_names(it_s.optional_vars):
                                self_reassigned = True
                    elif isinstance(gn, ast.NamedExpr) and isinstance(gn.target, ast.Name) and gn.target.id == "self":
                        self_reassigned = True
                    elif isinstance(gn, ast.Match):
                        for cs_s in gn.cases:
                            if "self" in _collect_match_pattern_names(cs_s.pattern):
                                self_reassigned = True
                    gstack.extend(ast.iter_child_nodes(gn))
        # Overlay enclosing closure environment (P0-4)
        for ck, cv in self.closure_envs.get(finfo.qualname, {}).items():
            env[ck] = cv
        # Seed parameters: if callers passed values, use joined caller values;
        # unseeded params are TOP.
        caller_params = self.param_envs.get(finfo.qualname, {})
        all_params = list(finfo.params) + list(finfo.kwonly_params)
        if finfo.vararg:
            all_params.append(finfo.vararg)
        if finfo.kwarg:
            all_params.append(finfo.kwarg)
        for pname in all_params:
            if pname in caller_params:
                env[pname] = caller_params[pname]
            else:
                env[pname] = _TOP_VAR
        # Bind `self` / `cls` for methods
        if finfo.owner_class and finfo.params:
            first_p = finfo.params[0]
            self_val = VarVal(
                strs=_TOP_STR,
                targets=frozenset({TargetRef("instance", finfo.owner_class)}),
            )
            env[first_p] = env[first_p].join(self_val) if first_p in caller_params else self_val
        # Mark known framework-supplied callback params (ASGI `receive`/`send`, Starlette `call_next`, Pydantic `handler`)
        if finfo.owner_class:
            mname = finfo.qualname.rsplit(".", 1)[-1]
            if mname == "__call__":
                for asgi_p in ("receive", "send"):
                    if asgi_p in all_params and asgi_p not in caller_params:
                        env[asgi_p] = VarVal(targets=frozenset({TargetRef("fw_callback", asgi_p)}))
            elif mname == "dispatch":
                if "call_next" in all_params and "call_next" not in caller_params:
                    env["call_next"] = VarVal(targets=frozenset({TargetRef("fw_callback", "call_next")}))
            # Pydantic `@model_serializer(mode='wrap')` receives `handler`
            if isinstance(finfo.node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for dec in finfo.node.decorator_list:
                    dec_s = ast.unparse(dec)
                    if "model_serializer" in dec_s or "field_serializer" in dec_s:
                        if "handler" in all_params and "handler" not in caller_params:
                            env["handler"] = VarVal(targets=frozenset({TargetRef("fw_callback", "handler")}))

        # Bind nested function & local class defs in O(1) via precomputed index maps
        local_child_funcs = list(self.index.local_children.get(finfo.qualname, ()))
        for short, fq in local_child_funcs:
            env[short] = VarVal(strs=_TOP_STR, targets=frozenset({TargetRef("func", fq)}))
        for short, cq in self.index.local_class_children.get(finfo.qualname, ()):
            env[short] = VarVal(strs=_TOP_STR, targets=frozenset({TargetRef("class", cq)}))

        local_param_set = set(all_params)
        seen_lambdas: set[str] = set()
        # Any variable mutated by a nested `nonlocal` must always widen strings to TOP
        my_mutated_nonlocals = {
            nname for fq_owner, nname in self.mutated_nonlocals if fq_owner == finfo.qualname
        }

        def _enclosing_func_prefixes(qname: str) -> list[str]:
            """Return ALL enclosing `. <locals> .` ancestor function qualnames (parent, grandparent, ...) (LA P0-5)."""
            prefixes: list[str] = []
            cur = qname
            while ".<locals>." in cur:
                cur = cur.rpartition(".<locals>.")[0]
                if cur:
                    prefixes.append(cur)
            return prefixes

        def _widen_if_nonlocal(name: str, val: VarVal) -> VarVal:
            if name in my_mutated_nonlocals:
                nlv = self.mutated_nonlocal_vals.get((finfo.qualname, name))
                t_set = val.targets | (nlv.targets if nlv is not None else frozenset())
                return VarVal(strs=_TOP_STR, targets=t_set)
            if name in func_globals or name in func_nonlocals:
                return VarVal(strs=_TOP_STR, targets=val.targets)
            return val

        def _record_nonlocal_write(nname: str, val: VarVal) -> None:
            nonlocal changed
            widened = VarVal(strs=_TOP_STR, targets=val.targets)
            for anc in _enclosing_func_prefixes(finfo.qualname):
                nkey = (anc, nname)
                was_mut = nkey in self.mutated_nonlocals
                self.mutated_nonlocals.add(nkey)
                prev = self.mutated_nonlocal_vals.get(nkey)
                merged = widened if prev is None else prev.join(widened)
                if not was_mut or merged != prev:
                    self.mutated_nonlocal_vals[nkey] = merged
                    changed = True
                    if anc in self.reachable_funcs:
                        self._dirty_funcs.add(anc)
                    for rf in list(self.reachable_funcs):
                        if rf.startswith(anc + ".<locals>."):
                            self._dirty_funcs.add(rf)

        def _seed_class_access(cls_qual: str) -> None:
            """Touch owning module & seed metaclass hooks whenever a class is referenced/accessed (LA P0-6)."""
            nonlocal changed
            for cinfo in self.index.resolve_class_mro(cls_qual):
                self._touch_module(cinfo.module)
            for meta_q in self.index.resolve_class_metaclasses(cls_qual):
                if meta_q in self.index.classes:
                    if self.seed_class_all_methods(meta_q):
                        changed = True
                elif meta_q in self.index.functions:
                    if self.seed_function(meta_q):
                        changed = True

        def _record_global_write(gmod: str, gname: str, val: VarVal) -> None:
            nonlocal changed
            key = (gmod, gname)
            was_mut = key in self.mutated_globals
            self.mutated_globals.add(key)
            widened = VarVal(strs=_TOP_STR, targets=val.targets)
            prev = self.mutated_global_vals.get(key)
            merged = widened if prev is None else prev.join(widened)
            if not was_mut or merged != prev:
                self.mutated_global_vals[key] = merged
                changed = True
                for rf in list(self.reachable_funcs):
                    self._dirty_funcs.add(rf)

        def _record_class_attr(cls_qual: str, attr: str, val: VarVal) -> None:
            """Record attribute mutation across the FULL MRO so Base methods see Sub mutations (P0-5)!"""
            nonlocal changed
            mro_classes = self.index.resolve_class_mro(cls_qual)
            mro_names = [ci.qualname for ci in mro_classes] if mro_classes else [cls_qual]
            if cls_qual not in mro_names:
                mro_names.insert(0, cls_qual)
            for cq in mro_names:
                attrs = self.class_attr_envs.setdefault(cq, {})
                prev = attrs.get(attr)
                merged = val if prev is None else prev.join(val)
                if merged != prev:
                    attrs[attr] = merged
                    changed = True
                    for cinfo in self.index.classes.get(cq, ()):
                        for mlist in cinfo.methods.values():
                            for m in mlist:
                                if m.qualname in self.reachable_funcs:
                                    self._dirty_funcs.add(m.qualname)
                    for reader_q in self.class_attr_readers.get((cq, attr), ()):
                        if reader_q in self.reachable_funcs:
                            self._dirty_funcs.add(reader_q)

        def _is_immutable_class(cls_qual: str) -> bool:
            """True iff `cls_qual` (or a base in MRO) is `@dataclass(frozen=True)` or defines `__setattr__` (LA P0-1)."""
            for cinfo in self.index.resolve_class_mro(cls_qual):
                if "__setattr__" in cinfo.methods:
                    return True
                for dec in cinfo.decorator_list:
                    if isinstance(dec, ast.Call):
                        dec_name = ast.unparse(dec.func)
                        if dec_name.endswith("dataclass"):
                            for kw in dec.keywords:
                                if kw.arg == "frozen" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                                    return True
            return False

        def _is_safe_frozen_object_setattr(call: ast.Call, cur_env: dict[str, VarVal]) -> str | None:
            """Allow ONLY immutable-class `__init__`/`__post_init__` `object.__setattr__(self, '<const>', val)`
            where `self` is NEVER reassigned, never reached via unbound `__init__`, and strictly bound to `finfo.owner_class` (P0-1, LA P0-1, LA2 P0-1)."""
            if self_reassigned or finfo.qualname in self._unbound_called_inits:
                return None
            mname_short = finfo.qualname.rsplit(".", 1)[-1]
            if mname_short not in ("__init__", "__post_init__", "_restore_claim"):
                return None
            if not (
                isinstance(call.func, ast.Attribute)
                and call.func.attr == "__setattr__"
                and isinstance(call.func.value, ast.Name)
                and call.func.value.id == "object"
                and len(call.args) == 3
                and not call.keywords
                and isinstance(call.args[0], ast.Name)
                and call.args[0].id == "self"
                and finfo.params
                and finfo.params[0] == "self"
                and isinstance(call.args[1], ast.Constant)
                and isinstance(call.args[1].value, str)
            ):
                return None
            if finfo.owner_class is not None:
                if mname_short not in ("__init__", "__post_init__"):
                    return None
                self_v = cur_env.get("self")
                if self_v is None or self_v.targets != frozenset({TargetRef("instance", finfo.owner_class)}):
                    return None
                if not _is_immutable_class(finfo.owner_class):
                    return None
            elif finfo.qualname != "packages.spine.understand.contracts._restore_claim":
                return None
            aname = call.args[1].value
            if aname in FORBIDDEN_DUNDER_ATTRS:
                return None
            if aname.startswith("__") and aname.endswith("__") and aname not in ALLOWED_GETATTR_DUNDERS:
                return None
            return aname

        def _eval_with_class_attrs(node: ast.AST, cur_env: dict[str, VarVal]) -> VarVal:
            v = _eval_expr_val(
                node,
                cur_env,
                self.index,
                mod_name,
                func_returns=self.return_vals,
                owner_class=finfo.owner_class,
                mutated_globals=self.mutated_globals,
                mutated_global_vals=self.mutated_global_vals,
                func_globals=func_globals,
                current_func=finfo.qualname,
            )
            if isinstance(node, ast.Name) and node.id in my_mutated_nonlocals:
                nlv = self.mutated_nonlocal_vals.get((finfo.qualname, node.id))
                t_set = v.targets | (nlv.targets if nlv is not None else frozenset())
                return VarVal(strs=_TOP_STR, targets=t_set)
            if isinstance(node, ast.Attribute):
                base_v = _eval_expr_val(
                    node.value,
                    cur_env,
                    self.index,
                    mod_name,
                    func_returns=self.return_vals,
                    owner_class=finfo.owner_class,
                    mutated_globals=self.mutated_globals,
                    mutated_global_vals=self.mutated_global_vals,
                    func_globals=func_globals,
                    current_func=finfo.qualname,
                )
                extra_targets: set[TargetRef] = set(v.targets)
                merged_strs = v.strs
                found_stored = False
                for bt in base_v.targets:
                    if bt.kind in ("class", "instance"):
                        for ci in self.index.resolve_class_mro(bt.name):
                            self.class_attr_readers.setdefault((ci.qualname, node.attr), set()).add(finfo.qualname)
                            stored = self.class_attr_envs.get(ci.qualname, {}).get(node.attr)
                            if stored is not None:
                                extra_targets.update(stored.targets)
                                merged_strs = stored.strs if (not found_stored and merged_strs.is_top) else merged_strs.join(stored.strs)
                                found_stored = True
                if found_stored or len(extra_targets) != len(v.targets):
                    v = VarVal(
                        strs=merged_strs,
                        targets=frozenset(extra_targets),
                        str_tuples=v.str_tuples,
                        const_set=v.const_set,
                    )
            return v

        def _bind_target(
            tgt: ast.AST,
            val: VarVal,
            cur_env: dict[str, VarVal],
            lineno: int,
            *,
            is_unpack_elem: bool = False,
        ) -> None:
            """Unified recursive target binder for Assign, AnnAssign, AugAssign, For, With, & Comprehensions (P0-4)."""
            nonlocal changed
            elem_targets = frozenset(t for t in val.targets if t.kind != "builtin_container")
            if isinstance(tgt, ast.Name):
                new_v = _widen_if_nonlocal(tgt.id, val)
                cur_env[tgt.id] = new_v
                if tgt.id in func_globals:
                    _record_global_write(mod_name, tgt.id, new_v)
                if tgt.id in func_nonlocals:
                    _record_nonlocal_write(tgt.id, new_v)
                return
            if isinstance(tgt, ast.Starred):
                _bind_target(
                    tgt.value,
                    VarVal(strs=_TOP_STR, targets=elem_targets),
                    cur_env,
                    lineno,
                    is_unpack_elem=True,
                )
                return
            if isinstance(tgt, (ast.Tuple, ast.List)):
                if (
                    not is_unpack_elem
                    and val.str_tuples is not None
                    and all(isinstance(el, ast.Name) for el in tgt.elts)
                    and all(len(t) == len(tgt.elts) for t in val.str_tuples)
                ):
                    for idx_el, el in enumerate(tgt.elts):
                        assert isinstance(el, ast.Name)
                        col_strs = frozenset(t[idx_el] for t in val.str_tuples)
                        _bind_target(
                            el,
                            VarVal(strs=StringVal(col_strs), targets=elem_targets),
                            cur_env,
                            lineno,
                            is_unpack_elem=True,
                        )
                else:
                    elem_val = VarVal(strs=_TOP_STR, targets=elem_targets)
                    for el in tgt.elts:
                        _bind_target(el, elem_val, cur_env, lineno, is_unpack_elem=True)
                return
            if isinstance(tgt, ast.Subscript):
                root_t: ast.AST = tgt
                while isinstance(root_t, ast.Subscript):
                    walk_expr(root_t.slice, cur_env)
                    root_t = root_t.value
                root_v = _eval_with_class_attrs(root_t, cur_env)
                sub_loc = f"{finfo.qualname}:{lineno}"
                # Block `os.environ[k] = v` (P0-2) and `ride_back.BUTTONS[k] = v` (P0-10)
                for rt in root_v.targets:
                    if rt.kind == "external" and rt.name == "os.environ":
                        self.add_violation(
                            "forbidden_os_environ_mutation",
                            sub_loc,
                            "Mutating os.environ via item assignment is forbidden",
                        )
                    elif rt.kind == "protected_const":
                        self.add_violation(
                            "mutated_buttons_guard_target",
                            sub_loc,
                            f"Mutating protected constant '{rt.name}' via item assignment is forbidden",
                        )
                if isinstance(root_t, ast.Name):
                    prev_s = cur_env.get(root_t.id)
                    if prev_s is None:
                        prev_s = mod_env.get(root_t.id, _TOP_VAR)
                    cur_env[root_t.id] = VarVal(
                        strs=_TOP_STR,
                        targets=prev_s.targets | elem_targets,
                        str_tuples=None,
                        const_set=None,
                    )
                    if root_t.id in func_globals:
                        _record_global_write(mod_name, root_t.id, cur_env[root_t.id])
                elif isinstance(root_t, ast.Attribute):
                    walk_expr(root_t.value, cur_env)
                    obj_v = _eval_with_class_attrs(root_t.value, cur_env)
                    has_ci = False
                    for ot in obj_v.targets:
                        if ot.kind in ("class", "instance"):
                            has_ci = True
                            _record_class_attr(ot.name, root_t.attr, VarVal(strs=_TOP_STR, targets=elem_targets))
                        elif ot.kind in ("module", "external"):
                            self.add_violation(
                                "forbidden_module_attr_mutation",
                                sub_loc,
                                f"Mutating module container attribute '{ot.name}.{root_t.attr}[...]' is forbidden",
                            )
                            if ot.kind == "module":
                                _record_global_write(ot.name, root_t.attr, VarVal(strs=_TOP_STR, targets=elem_targets))
                            for vt in elem_targets:
                                if self._seed_target_ref(vt):
                                    changed = True
                    if not has_ci and elem_targets:
                        for vt in elem_targets:
                            if vt.kind == "sql_exec":
                                self.add_violation(
                                    "dynamic_sql_exec_attr_store",
                                    sub_loc,
                                    f"Storing SQL execution handle in untyped attribute container '.{root_t.attr}[...]' is forbidden",
                                )
                            elif self._seed_target_ref(vt):
                                changed = True
                else:
                    walk_expr(root_t, cur_env)
                return
            if isinstance(tgt, ast.Attribute):
                walk_expr(tgt.value, cur_env)
                obj_v = _eval_with_class_attrs(tgt.value, cur_env)
                attr_loc = f"{finfo.qualname}:{lineno}"
                has_class_or_inst = False
                for ot in obj_v.targets:
                    if ot.kind in ("class", "instance"):
                        has_class_or_inst = True
                        if ot.kind == "class":
                            _seed_class_access(ot.name)
                        _record_class_attr(ot.name, tgt.attr, val)
                    elif ot.kind in ("module", "external"):
                        if ot.kind == "module" and ot.name == "packages.spine.ride_back" and tgt.attr == "BUTTONS":
                            self.add_violation(
                                "mutated_buttons_guard_target",
                                attr_loc,
                                "Mutating packages.spine.ride_back.BUTTONS is forbidden",
                            )
                        self.add_violation(
                            "forbidden_module_attr_mutation",
                            attr_loc,
                            f"Mutating module attribute '{ot.name}.{tgt.attr}' is forbidden",
                        )
                        if ot.kind == "module":
                            _record_global_write(ot.name, tgt.attr, val)
                        for vt in elem_targets:
                            if self._seed_target_ref(vt):
                                changed = True
                if not has_class_or_inst and elem_targets:
                    for vt in elem_targets:
                        if vt.kind == "sql_exec":
                            self.add_violation(
                                "dynamic_sql_exec_attr_store",
                                attr_loc,
                                f"Storing SQL execution handle on untyped attribute '.{tgt.attr}' is forbidden",
                            )
                        elif self._seed_target_ref(vt):
                            changed = True
                return
            walk_expr(tgt, cur_env)

        def walk_expr(
            expr: ast.AST,
            cur_env: dict[str, VarVal],
            *,
            parent_is_attr_name: bool = False,
            is_direct_call_func: bool = False,
            check_param_shadow: bool = True,
            walrus_target: dict[str, VarVal] | None = None,
            allow_safe_obj_setattr: bool = False,
            skip_depends_seeding: bool = False,
            parent_ext_allowed: bool = False,
        ) -> None:
            nonlocal changed
            if isinstance(expr, ast.Lambda):
                lq = f"{finfo.qualname}.<lambda>@{expr.lineno}:{expr.col_offset}"
                seen_lambdas.add(lq)
                # Trace lambda default arguments (P0-5)
                for dnode in expr.args.defaults:
                    walk_expr(dnode, cur_env, walrus_target=walrus_target, skip_depends_seeding=skip_depends_seeding)
                for dnode in expr.args.kw_defaults:
                    if dnode is not None:
                        walk_expr(dnode, cur_env, walrus_target=walrus_target, skip_depends_seeding=skip_depends_seeding)
                if self._merge_closure_env(lq, cur_env):
                    changed = True
                if lq in self.index.functions and self.seed_function(lq):
                    changed = True
                return

            # Generator `yield` / `yield from`: record yielded targets & sql_exec handles as return values (R2 P0-6)!
            if isinstance(expr, (ast.Yield, ast.YieldFrom)):
                if expr.value is not None:
                    walk_expr(expr.value, cur_env, check_param_shadow=check_param_shadow, walrus_target=walrus_target)
                    yv = _eval_with_class_attrs(expr.value, cur_env)
                    self._record_return_val(finfo.qualname, yv)
                    for t in yv.targets:
                        if t.kind in ("class", "instance"):
                            if t.name not in self.returned_classes:
                                self.returned_classes.add(t.name)
                            if self.seed_class_all_methods(t.name, t.bound_args):
                                changed = True
                return

            # Comprehensions: bind generator targets with unified `_bind_target` AND propagate `:=` to enclosing scope (P0-4, P0-5)!
            if isinstance(expr, (ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp)):
                comp_env = dict(cur_env)
                enclosing_walrus = walrus_target if walrus_target is not None else cur_env
                for gen in expr.generators:
                    walk_expr(gen.iter, comp_env, walrus_target=enclosing_walrus)
                    iv = _eval_with_class_attrs(gen.iter, comp_env)
                    iv_elem = frozenset(t for t in iv.targets if t.kind != "builtin_container")
                    _bind_target(gen.target, VarVal(strs=_TOP_STR, targets=iv_elem), comp_env, getattr(gen.target, "lineno", getattr(expr, "lineno", 0)), is_unpack_elem=True)
                    for cond in gen.ifs:
                        walk_expr(cond, comp_env, walrus_target=enclosing_walrus)
                if isinstance(expr, ast.DictComp):
                    walk_expr(expr.key, comp_env, walrus_target=enclosing_walrus)
                    walk_expr(expr.value, comp_env, walrus_target=enclosing_walrus)
                else:
                    walk_expr(expr.elt, comp_env, walrus_target=enclosing_walrus)
                return

            # Conditional expression `body if test else orelse`: apply `test` walrus BEFORE branches (P0-5)!
            if isinstance(expr, ast.IfExp):
                walk_expr(expr.test, cur_env, check_param_shadow=check_param_shadow, walrus_target=walrus_target, skip_depends_seeding=skip_depends_seeding)
                e_body = dict(cur_env)
                e_else = dict(cur_env)
                walk_expr(expr.body, e_body, check_param_shadow=check_param_shadow, walrus_target=walrus_target, skip_depends_seeding=skip_depends_seeding)
                walk_expr(expr.orelse, e_else, check_param_shadow=check_param_shadow, walrus_target=walrus_target, skip_depends_seeding=skip_depends_seeding)
                merged_ifexp = _join_envs(e_body, e_else)
                cur_env.clear()
                cur_env.update(merged_ifexp)
                return

            # Boolean short-circuit `a and b` / `a or b`: first value always runs, later values join (P0-5)!
            if isinstance(expr, ast.BoolOp):
                if expr.values:
                    walk_expr(expr.values[0], cur_env, check_param_shadow=check_param_shadow, walrus_target=walrus_target, skip_depends_seeding=skip_depends_seeding)
                    for rest_v in expr.values[1:]:
                        branch_env = dict(cur_env)
                        walk_expr(rest_v, branch_env, check_param_shadow=check_param_shadow, walrus_target=walrus_target, skip_depends_seeding=skip_depends_seeding)
                        merged_bo = _join_envs(cur_env, branch_env)
                        cur_env.clear()
                        cur_env.update(merged_bo)
                return

            # Walrus operator `target := value`: update `cur_env` AND enclosing `walrus_target` (P0-5)!
            if isinstance(expr, ast.NamedExpr):
                walk_expr(expr.value, cur_env, check_param_shadow=check_param_shadow, walrus_target=walrus_target, skip_depends_seeding=skip_depends_seeding)
                if isinstance(expr.target, ast.Name):
                    wval = _widen_if_nonlocal(expr.target.id, _eval_with_class_attrs(expr.value, cur_env))
                    cur_env[expr.target.id] = wval
                    if expr.target.id in func_globals:
                        _record_global_write(mod_name, expr.target.id, wval)
                    if expr.target.id in func_nonlocals:
                        _record_nonlocal_write(expr.target.id, wval)
                    if walrus_target is not None and walrus_target is not cur_env:
                        prev_w = walrus_target.get(expr.target.id)
                        walrus_target[expr.target.id] = wval if prev_w is None else prev_w.join(wval)
                return

            # Ban ANY Load reference to FORBIDDEN_BUILTINS (including `__builtins__`, `f = eval`)
            # and non-call references to `getattr` (`g = getattr`), and seed module-level instances (P0-6)!
            if isinstance(expr, ast.Name) and isinstance(expr.ctx, ast.Load):
                loc = f"{finfo.qualname}:{expr.lineno}"
                shadowed_by_param = check_param_shadow and (expr.id in local_param_set)
                if expr.id in FORBIDDEN_BUILTINS and not shadowed_by_param:
                    if not is_direct_call_func:
                        self.add_violation(
                            "forbidden_builtin_ref",
                            loc,
                            f"Reference to forbidden dynamic/reflection builtin '{expr.id}'",
                        )
                elif expr.id == "getattr" and not is_direct_call_func and not shadowed_by_param:
                    self.add_violation(
                        "forbidden_getattr_ref",
                        loc,
                        "Aliasing or passing 'getattr' as a first-class value is forbidden",
                    )
                # Audit any disallowed external reference AND seed referenced module-level instances (D2, P0-6)!
                var_v = cur_env.get(expr.id)
                if var_v is None:
                    var_v = mod_env.get(expr.id)
                if var_v is not None:
                    for t in var_v.targets:
                        if t.kind == "external":
                            if not parent_ext_allowed:
                                self._audit_external_ref(mod_name, t.name, loc)
                        elif t.kind == "instance" and t.name in self.index.classes:
                            if self.seed_class_instantiation(t.name, t.bound_args):
                                changed = True
                        elif t.kind == "class" and t.name in self.index.classes:
                            _seed_class_access(t.name)
                return

            # Check attribute access for forbidden dunders, frame attrs, os.*, sys.*, logging.*, pathlib.*, descriptors & @property hooks (P0-1, P0-2, P0-6, D4)
            if isinstance(expr, ast.Attribute):
                loc = f"{finfo.qualname}:{expr.lineno}"
                is_safe_class_name = expr.attr == "__class__" and parent_is_attr_name
                is_safe_setattr = allow_safe_obj_setattr and expr.attr == "__setattr__"
                if expr.attr in FORBIDDEN_DUNDER_ATTRS and not is_safe_class_name and not is_safe_setattr:
                    self.add_violation(
                        "forbidden_dunder_access",
                        loc,
                        f"Access to forbidden dunder attribute '.{expr.attr}'",
                    )
                if expr.attr in FORBIDDEN_FRAME_ATTRS:
                    self.add_violation(
                        "forbidden_frame_attr",
                        loc,
                        f"Access to forbidden frame/traceback attribute '.{expr.attr}'",
                    )
                base_v = _eval_with_class_attrs(expr.value, cur_env)
                attr_v = _eval_with_class_attrs(expr, cur_env)
                before_ext_viols = len(self.violations)
                has_ext_base = False
                for t in base_v.targets:
                    if t.kind == "external":
                        has_ext_base = True
                        if not parent_ext_allowed:
                            self._audit_external_ref(mod_name, f"{t.name}.{expr.attr}", loc)
                    elif t.kind == "module" and t.name in self.index.modules:
                        self._touch_module(t.name)
                    elif t.kind == "instance":
                        if t.name in self.index.classes and self.seed_class_instantiation(t.name, t.bound_args):
                            changed = True
                        # Accessing `inst.prop` triggers `@property` getters across MRO (e.g. `DbProviderHealth.is_open`)!
                        for cinfo in self.index.resolve_class_mro(t.name):
                            for m in cinfo.methods.get(expr.attr, ()):
                                if self.seed_function(m.qualname):
                                    changed = True
                    elif t.kind == "class":
                        # Accessing `Cls.attr` touches owning module, seeds metaclasses & triggers descriptor `__get__` across MRO (P0-6, LA P0-6)!
                        _seed_class_access(t.name)
                        for cinfo in self.index.resolve_class_mro(t.name):
                            for m in cinfo.methods.get(expr.attr, ()):
                                if self.seed_function(m.qualname):
                                    changed = True
                # If attribute lookup resolves to a descriptor/instance (e.g. `Holder.x = EvilDesc()`), seed it (P0-6)!
                # Also reject first-class references to unbound `Cls.__init__` / `Cls.__post_init__` (LA3 P0-1b)!
                for at in attr_v.targets:
                    if at.kind == "instance" and at.name in self.index.classes:
                        if self.seed_class_all_methods(at.name, at.bound_args):
                            changed = True
                    elif (
                        not is_direct_call_func
                        and at.kind == "func"
                        and at.unbound_method
                        and at.name.endswith((".__init__", ".__post_init__"))
                    ):
                        self._unbound_called_inits.add(at.name)
                        self._dirty_funcs.add(at.name)
                        self.add_violation(
                            "forbidden_unbound_init_call",
                            loc,
                            f"First-class reference to unbound '{at.name}' is forbidden",
                        )
                child_ext_allowed = parent_ext_allowed or (has_ext_base and len(self.violations) == before_ext_viols)
                walk_expr(
                    expr.value,
                    cur_env,
                    parent_is_attr_name=(expr.attr == "__name__"),
                    check_param_shadow=check_param_shadow,
                    walrus_target=walrus_target,
                    skip_depends_seeding=skip_depends_seeding,
                    parent_ext_allowed=child_ext_allowed,
                )
                return

            # Check calls (evaluate func & args strictly left-to-right BEFORE dispatching call!) (P0-5, LA P0-5)
            if isinstance(expr, ast.Call):
                safe_setattr_attr = _is_safe_frozen_object_setattr(expr, cur_env)
                walk_expr(
                    expr.func,
                    cur_env,
                    is_direct_call_func=True,
                    check_param_shadow=check_param_shadow,
                    walrus_target=walrus_target,
                    allow_safe_obj_setattr=(safe_setattr_attr is not None),
                    skip_depends_seeding=skip_depends_seeding,
                )
                pre_callee_val = _eval_with_class_attrs(expr.func, cur_env)
                pre_arg_vals: list[VarVal] = []
                pre_starred_targets: set[TargetRef] = set()
                for arg in expr.args:
                    walk_expr(arg, cur_env, check_param_shadow=check_param_shadow, walrus_target=walrus_target, skip_depends_seeding=skip_depends_seeding)
                    av_cap = _eval_with_class_attrs(arg, cur_env)
                    pre_arg_vals.append(av_cap)
                    if isinstance(arg, ast.Starred):
                        pre_starred_targets.update(av_cap.targets)
                pre_kw_vals: dict[str, VarVal] = {}
                for kw in expr.keywords:
                    walk_expr(kw.value, cur_env, check_param_shadow=check_param_shadow, walrus_target=walrus_target, skip_depends_seeding=skip_depends_seeding)
                    kv_cap = _eval_with_class_attrs(kw.value, cur_env)
                    if kw.arg is not None:
                        pre_kw_vals[kw.arg] = kv_cap
                    else:
                        pre_starred_targets.update(kv_cap.targets)
                # Track immutable-class `object.__setattr__(self, "<const>", val)` as a class attribute write!
                if safe_setattr_attr is not None:
                    set_val = pre_arg_vals[2]
                    if finfo.owner_class is not None:
                        _record_class_attr(finfo.owner_class, safe_setattr_attr, set_val)
                    for vt in set_val.targets:
                        if vt.kind == "sql_exec":
                            self.add_violation(
                                "dynamic_sql_exec_attr_store",
                                f"{finfo.qualname}:{expr.lineno}",
                                f"Storing SQL execution handle via object.__setattr__(self, '{safe_setattr_attr}', ...) is forbidden",
                            )
                    return
                self._handle_call(
                    expr,
                    finfo,
                    cur_env,
                    eval_fn=_eval_with_class_attrs,
                    skip_depends_seeding=skip_depends_seeding,
                    is_module_body=is_module_body,
                    pre_callee_val=pre_callee_val,
                    pre_arg_vals=pre_arg_vals,
                    pre_kw_vals=pre_kw_vals,
                    pre_starred_targets=pre_starred_targets,
                )
                if self._call_added_work:
                    changed = True
                    self._call_added_work = False
                # Check mutating method calls on protected constants (`ride_back.BUTTONS.setdefault(...)`) & unauth path mutators (P0-2, P0-10)
                if isinstance(expr.func, ast.Attribute):
                    mut_method = expr.func.attr
                    recv_mut = _eval_with_class_attrs(expr.func.value, cur_env)
                    if mut_method in _UNBOUND_CONTAINER_MUTATORS:
                        for rt in recv_mut.targets:
                            if rt.kind == "protected_const":
                                self.add_violation(
                                    "mutated_buttons_guard_target",
                                    f"{finfo.qualname}:{expr.lineno}",
                                    f"Mutating protected constant '{rt.name}' via '.{mut_method}()' is forbidden",
                                )
                    if not self.allow_actions and mut_method in FORBIDDEN_UNAUTH_PATH_MUTATORS:
                        if not (mut_method == "open" and self.allow_oidc_net and mod_name in OIDC_MODULES):
                            self.add_violation(
                                "forbidden_pathlib_attr",
                                f"{finfo.qualname}:{expr.lineno}",
                                f"Filesystem mutation method '.{mut_method}()' is forbidden on unauthenticated surface",
                            )
                # Propagate container mutation & ALWAYS clear const_set/str_tuples on mutable methods (P0-3, P0-4)
                if (
                    isinstance(expr.func, ast.Attribute)
                    and expr.func.attr in ("append", "extend", "insert", "update", "setdefault", "add", "pop", "remove", "clear", "discard")
                    and isinstance(expr.func.value, ast.Name)
                ):
                    mut_targets: set[TargetRef] = set()
                    for av_m in pre_arg_vals:
                        mut_targets.update(t for t in av_m.targets if t.kind != "builtin_container")
                    for kv_m in pre_kw_vals.values():
                        mut_targets.update(t for t in kv_m.targets if t.kind != "builtin_container")
                    prev_c = cur_env.get(expr.func.value.id)
                    if prev_c is None:
                        prev_c = mod_env.get(expr.func.value.id, _TOP_VAR)
                    cur_env[expr.func.value.id] = VarVal(
                        strs=_TOP_STR,
                        targets=prev_c.targets | mut_targets,
                        str_tuples=None,
                        const_set=None,
                    )
                return

            for child in ast.iter_child_nodes(expr):
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    continue
                walk_expr(child, cur_env, check_param_shadow=check_param_shadow, walrus_target=walrus_target, skip_depends_seeding=skip_depends_seeding)

        def _walk_match_pattern(pat: ast.AST, cur_env: dict[str, VarVal]) -> None:
            """Walk all expressions evaluated by Python `match`/`case` patterns (e.g. `case INST.prop:`) (P0-6)."""
            nonlocal changed
            if isinstance(pat, ast.MatchValue):
                walk_expr(pat.value, cur_env)
            elif isinstance(pat, ast.MatchClass):
                walk_expr(pat.cls, cur_env)
                cls_v = _eval_with_class_attrs(pat.cls, cur_env)
                for ct in cls_v.targets:
                    if ct.kind == "class" and ct.name in self.index.classes:
                        if self.seed_class_all_methods(ct.name):
                            changed = True
                for sub_p in pat.patterns:
                    _walk_match_pattern(sub_p, cur_env)
                for sub_p in pat.kwd_patterns:
                    _walk_match_pattern(sub_p, cur_env)
            elif isinstance(pat, ast.MatchMapping):
                for k in pat.keys:
                    walk_expr(k, cur_env)
                for sub_p in pat.patterns:
                    _walk_match_pattern(sub_p, cur_env)
            elif isinstance(pat, (ast.MatchSequence, ast.MatchOr)):
                for sub_p in pat.patterns:
                    _walk_match_pattern(sub_p, cur_env)
            elif isinstance(pat, ast.MatchAs):
                if pat.pattern is not None:
                    _walk_match_pattern(pat.pattern, cur_env)

        def _collect_loop_assigned_names(body: list[ast.stmt]) -> set[str]:
            assigned: set[str] = set()
            for node in ast.walk(ast.Module(body=body, type_ignores=[])):
                if isinstance(node, ast.Assign):
                    for t in node.targets:
                        assigned.update(_collect_target_names(t))
                elif isinstance(node, ast.AnnAssign):
                    assigned.update(_collect_target_names(node.target))
                elif isinstance(node, ast.AugAssign) and isinstance(node.target, ast.Name):
                    assigned.add(node.target.id)
                elif isinstance(node, ast.NamedExpr) and isinstance(node.target, ast.Name):
                    assigned.add(node.target.id)
                elif isinstance(node, (ast.For, ast.AsyncFor)):
                    assigned.update(_collect_target_names(node.target))
            return assigned

        def _acc_env(slot: list[dict[str, VarVal] | None] | None, cur: dict[str, VarVal]) -> None:
            if slot is None:
                return
            slot[0] = dict(cur) if slot[0] is None else _join_envs(slot[0], cur)

        def walk_stmts(
            stmts: list[ast.stmt],
            cur_env: dict[str, VarVal],
            *,
            exc_acc: list[dict[str, VarVal] | None] | None = None,
            break_acc: list[dict[str, VarVal] | None] | None = None,
            cont_acc: list[dict[str, VarVal] | None] | None = None,
            in_class_body: bool = False,
        ) -> tuple[dict[str, VarVal], bool]:
            nonlocal changed
            e = dict(cur_env)
            for stmt in stmts:
                _acc_env(exc_acc, e)
                if isinstance(stmt, ast.Global):
                    # Widen any `global x` mutated variable to TOP across ALL reachable functions (P0-3, P0-5)
                    for gname in stmt.names:
                        e[gname] = _TOP_VAR
                        _record_global_write(mod_name, gname, _TOP_VAR)
                    continue
                if isinstance(stmt, ast.Nonlocal):
                    # Widen ALL enclosing ancestor scope variable(s) to TOP and track targets (P0-3, LA P0-5)
                    for nname in stmt.names:
                        e[nname] = _TOP_VAR
                        _record_nonlocal_write(nname, _TOP_VAR)
                    continue
                if isinstance(stmt, (ast.Import, ast.ImportFrom)):
                    if is_module_body:
                        # Recursively audit module bodies of imported indexed modules (cycle-safe!) without pulling
                        # sibling spine modules' scoped imports into an unrelated surface's import policy (LA P0-3)!
                        imported_mods: list[str] = []
                        if isinstance(stmt, ast.Import):
                            for al in stmt.names:
                                if al.name in self.index.modules:
                                    imported_mods.append(al.name)
                        else:
                            is_pkg = self.index.modules[mod_name].path.endswith("__init__.py") if mod_name in self.index.modules else False
                            rmod = _resolve_relative_module(mod_name, is_pkg, stmt.level, stmt.module)
                            if rmod in self.index.modules:
                                imported_mods.append(rmod)
                            for al in stmt.names:
                                sub = f"{rmod}.{al.name}"
                                if sub in self.index.modules:
                                    imported_mods.append(sub)
                        for im in imported_mods:
                            if im not in self._audited_module_bodies:
                                self._audited_module_bodies.add(im)
                                sub_viols, sub_cycles = self._audit_module_init_cached(im, self._init_visiting)
                                self._init_cycle_targets |= sub_cycles
                                for sv in sub_viols:
                                    self.add_violation(sv.code, sv.location, sv.detail)
                        continue
                    if isinstance(stmt, ast.Import):
                        for al in stmt.names:
                            if al.name in self.index.modules:
                                self._touch_module(al.name)
                    else:
                        is_pkg = self.index.modules[mod_name].path.endswith("__init__.py") if mod_name in self.index.modules else False
                        rmod = _resolve_relative_module(mod_name, is_pkg, stmt.level, stmt.module)
                        if rmod in self.index.modules:
                            self._touch_module(rmod)
                        for al in stmt.names:
                            sub = f"{rmod}.{al.name}"
                            if sub in self.index.modules:
                                self._touch_module(sub)
                    continue
                if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    if is_module_body or in_class_body:
                        # At module/class import time, evaluate decorators (including bare `@evil_dec` & factories!) & default args (P0-3, LA P0-3)
                        fn_q_top = f"{mod_name}.{stmt.name}"
                        fn_var_top = VarVal(strs=_TOP_STR, targets=frozenset({TargetRef("func", fn_q_top)}))
                        dec_loc_top = f"{finfo.qualname}:{stmt.lineno}"
                        for dec in stmt.decorator_list:
                            walk_expr(dec, e, check_param_shadow=False, skip_depends_seeding=True)
                            is_route_reg = False
                            if (
                                isinstance(dec, ast.Call)
                                and isinstance(dec.func, ast.Attribute)
                                and dec.func.attr in ("get", "post", "put", "patch", "delete", "options", "head", "api_route", "websocket", "middleware", "exception_handler")
                            ):
                                # Only treat `@router.get(...)` as framework route registration when receiver is NOT a user class/instance/func/module/partial (LA2 P0-3)!
                                recv_dec = _eval_with_class_attrs(dec.func.value, e)
                                is_user_recv = any(
                                    t.kind in ("class", "instance", "func", "module", "partial")
                                    for t in recv_dec.targets
                                )
                                is_route_reg = not is_user_recv
                            if not is_route_reg:
                                dv = _eval_with_class_attrs(dec, e)
                                non_ext_t = frozenset(t for t in dv.targets if t.kind != "external")
                                if non_ext_t:
                                    if self._register_decorator_targets(non_ext_t, fn_var_top, dec_loc_top, caller_qual=finfo.qualname):
                                        changed = True
                                if isinstance(dec, ast.Call):
                                    cf = _eval_with_class_attrs(dec.func, e)
                                    non_ext_cf = frozenset(t for t in cf.targets if t.kind != "external")
                                    if non_ext_cf:
                                        if self._register_decorator_factory(non_ext_cf, fn_var_top, dec_loc_top, caller_qual=finfo.qualname):
                                            changed = True
                        for dnode in stmt.args.defaults:
                            walk_expr(dnode, e, check_param_shadow=False, skip_depends_seeding=True)
                        for dnode in stmt.args.kw_defaults:
                            if dnode is not None:
                                walk_expr(dnode, e, check_param_shadow=False, skip_depends_seeding=True)
                        continue
                    fq = f"{finfo.qualname}.<locals>.{stmt.name}"
                    fn_var = VarVal(strs=_TOP_STR, targets=frozenset({TargetRef("func", fq)}))
                    e[stmt.name] = fn_var
                    # Trace decorators (incl. factory -> decorator -> wrapper returns) & default args on nested defs (P0-5, R2 P0-1)
                    dec_loc = f"{finfo.qualname}:{stmt.lineno}"
                    for dec in stmt.decorator_list:
                        walk_expr(dec, e)
                        dv = _eval_with_class_attrs(dec, e)
                        if dv.targets:
                            if self._register_decorator_targets(dv.targets, fn_var, dec_loc, caller_qual=finfo.qualname):
                                changed = True
                            # Merge any wrapper targets returned by decorator into local binding `e[stmt.name]`
                            extra_w: set[TargetRef] = set(e[stmt.name].targets)
                            for dt in dv.targets:
                                if dt.name in self.return_vals:
                                    extra_w.update(self.return_vals[dt.name].targets)
                            e[stmt.name] = VarVal(strs=_TOP_STR, targets=frozenset(extra_w))
                        if isinstance(dec, ast.Call):
                            cf = _eval_with_class_attrs(dec.func, e)
                            if cf.targets:
                                if self._register_decorator_factory(cf.targets, fn_var, dec_loc, caller_qual=finfo.qualname):
                                    changed = True
                    for dnode in stmt.args.defaults:
                        walk_expr(dnode, e)
                    for dnode in stmt.args.kw_defaults:
                        if dnode is not None:
                            walk_expr(dnode, e)
                    # Snapshot enclosing scope into closure (P0-4)
                    if self._merge_closure_env(fq, e):
                        changed = True
                    continue
                if isinstance(stmt, ast.ClassDef):
                    cq = f"{mod_name}.{stmt.name}" if is_module_body else f"{finfo.qualname}.<locals>.{stmt.name}"
                    cls_var = VarVal(strs=_TOP_STR, targets=frozenset({TargetRef("class", cq)}))
                    e[stmt.name] = cls_var
                    # Trace class decorators (incl. returned wrappers), bases, metaclass, AND class body (P0-3, P0-5, R2 P0-1)!
                    cdec_loc = f"{finfo.qualname}:{stmt.lineno}"
                    for dec in stmt.decorator_list:
                        walk_expr(dec, e, skip_depends_seeding=is_module_body)
                        dv = _eval_with_class_attrs(dec, e)
                        if dv.targets:
                            if self._register_decorator_targets(dv.targets, cls_var, cdec_loc, caller_qual=finfo.qualname):
                                changed = True
                        if isinstance(dec, ast.Call):
                            cf = _eval_with_class_attrs(dec.func, e)
                            if cf.targets:
                                if self._register_decorator_factory(cf.targets, cls_var, cdec_loc, caller_qual=finfo.qualname):
                                    changed = True
                    for base in stmt.bases:
                        walk_expr(base, e, skip_depends_seeding=is_module_body)
                    for kw in stmt.keywords:
                        walk_expr(kw.value, e, skip_depends_seeding=is_module_body)
                        if kw.arg == "metaclass":
                            mv = _eval_with_class_attrs(kw.value, e)
                            for mt in mv.targets:
                                if mt.kind == "class":
                                    if self.seed_class_all_methods(mt.name):
                                        changed = True
                                elif mt.kind == "func":
                                    if self.seed_function(mt.name):
                                        changed = True
                    # Execute class body statements at class definition time!
                    walk_stmts(stmt.body, e, exc_acc=exc_acc, in_class_body=True)
                    continue
                if isinstance(stmt, ast.Assign):
                    walk_expr(stmt.value, e, skip_depends_seeding=is_module_body)
                    val = _eval_with_class_attrs(stmt.value, e)
                    for tgt in stmt.targets:
                        _bind_target(tgt, val, e, stmt.lineno)
                    _acc_env(exc_acc, e)
                    continue
                if isinstance(stmt, ast.AnnAssign):
                    if stmt.value is not None:
                        walk_expr(stmt.value, e, skip_depends_seeding=is_module_body)
                        val = _eval_with_class_attrs(stmt.value, e)
                        _bind_target(stmt.target, val, e, stmt.lineno)
                    _acc_env(exc_acc, e)
                    continue
                if isinstance(stmt, ast.AugAssign):
                    walk_expr(stmt.value, e, skip_depends_seeding=is_module_body)
                    rhs_v = _eval_with_class_attrs(stmt.value, e)
                    if isinstance(stmt.target, ast.Name):
                        old_v = e.get(stmt.target.id)
                        if old_v is None:
                            old_v = _TOP_VAR if (mod_name, stmt.target.id) in self.mutated_globals else mod_env.get(stmt.target.id, _TOP_VAR)
                        for ot_aug in old_v.targets:
                            if ot_aug.kind == "external" and ot_aug.name == "os.environ":
                                self.add_violation(
                                    "forbidden_os_environ_mutation",
                                    f"{finfo.qualname}:{stmt.lineno}",
                                    "In-place augmented assignment mutating os.environ is forbidden",
                                )
                            elif ot_aug.kind == "protected_const":
                                self.add_violation(
                                    "mutated_buttons_guard_target",
                                    f"{finfo.qualname}:{stmt.lineno}",
                                    f"In-place augmented assignment mutating '{ot_aug.name}' is forbidden",
                                )
                        if isinstance(stmt.op, ast.Add):
                            new_aug = _widen_if_nonlocal(
                                stmt.target.id,
                                VarVal(
                                    strs=_concat_str_vals(old_v.strs, rhs_v.strs),
                                    targets=old_v.targets | rhs_v.targets,
                                ),
                            )
                        else:
                            new_aug = _TOP_VAR
                        e[stmt.target.id] = new_aug
                        if stmt.target.id in func_globals:
                            _record_global_write(mod_name, stmt.target.id, new_aug)
                    else:
                        _bind_target(stmt.target, VarVal(strs=_TOP_STR, targets=rhs_v.targets), e, stmt.lineno)
                    _acc_env(exc_acc, e)
                    continue
                if isinstance(stmt, ast.Delete):
                    for dtgt in stmt.targets:
                        if isinstance(dtgt, ast.Subscript):
                            rt_del: ast.AST = dtgt
                            while isinstance(rt_del, ast.Subscript):
                                walk_expr(rt_del.slice, e)
                                rt_del = rt_del.value
                            rv_del = _eval_with_class_attrs(rt_del, e)
                            for t in rv_del.targets:
                                if t.kind == "external" and t.name == "os.environ":
                                    self.add_violation("forbidden_os_environ_mutation", f"{finfo.qualname}:{stmt.lineno}", "Deleting from os.environ is forbidden")
                                elif t.kind == "protected_const":
                                    self.add_violation("mutated_buttons_guard_target", f"{finfo.qualname}:{stmt.lineno}", f"Deleting from protected constant '{t.name}' is forbidden")
                        elif isinstance(dtgt, ast.Attribute):
                            walk_expr(dtgt.value, e)
                            ov_del = _eval_with_class_attrs(dtgt.value, e)
                            for ot in ov_del.targets:
                                if ot.kind in ("module", "external"):
                                    self.add_violation("forbidden_module_attr_mutation", f"{finfo.qualname}:{stmt.lineno}", f"Deleting module attribute '{ot.name}.{dtgt.attr}' is forbidden")
                                    if ot.kind == "module":
                                        _record_global_write(ot.name, dtgt.attr, _TOP_VAR)
                    continue
                if isinstance(stmt, ast.Assert):
                    walk_expr(stmt.test, e)
                    if stmt.msg is not None:
                        walk_expr(stmt.msg, e)
                    # Sound membership narrowing: `assert lock in ("FOR SHARE", "FOR UPDATE")` (immutable const_set only!)
                    if (
                        isinstance(stmt.test, ast.Compare)
                        and len(stmt.test.ops) == 1
                        and isinstance(stmt.test.ops[0], ast.In)
                        and isinstance(stmt.test.left, ast.Name)
                    ):
                        rhs_node = stmt.test.comparators[0]
                        rhs_v = _eval_with_class_attrs(rhs_node, e)
                        cset = rhs_v.const_set
                        if cset is None and isinstance(rhs_node, ast.Set):
                            el_vs = [_eval_with_class_attrs(el, e) for el in rhs_node.elts]
                            if el_vs and all(not ev.strs.is_top for ev in el_vs):
                                cset = frozenset(s for ev in el_vs for s in (ev.strs.values or ()))
                        if cset is not None:
                            e[stmt.test.left.id] = VarVal(strs=StringVal(cset))
                    continue
                if isinstance(stmt, ast.Return):
                    if stmt.value is not None:
                        walk_expr(stmt.value, e)
                        rv = _eval_with_class_attrs(stmt.value, e)
                        self._record_return_val(finfo.qualname, rv)
                        # Any returned class/instance must have ALL its methods audited (A5)!
                        for t in rv.targets:
                            if t.kind in ("class", "instance"):
                                if t.name not in self.returned_classes:
                                    self.returned_classes.add(t.name)
                                if self.seed_class_all_methods(t.name, t.bound_args):
                                    changed = True
                    # Stop dead statements after unconditional `return` (P0-5)!
                    return e, True
                if isinstance(stmt, ast.Raise):
                    if stmt.exc is not None:
                        walk_expr(stmt.exc, e)
                    if stmt.cause is not None:
                        walk_expr(stmt.cause, e)
                    _acc_env(exc_acc, e)
                    # Stop dead statements after unconditional `raise` so dead resets never overwrite tainted vars (P0-5)!
                    return e, True
                if isinstance(stmt, ast.Break):
                    _acc_env(break_acc, e)
                    return e, True
                if isinstance(stmt, ast.Continue):
                    _acc_env(cont_acc, e)
                    return e, True
                if isinstance(stmt, ast.If):
                    walk_expr(stmt.test, e, skip_depends_seeding=is_module_body)
                    e1, term1 = walk_stmts(stmt.body, e, exc_acc=exc_acc, break_acc=break_acc, cont_acc=cont_acc, in_class_body=in_class_body)
                    e2, term2 = (
                        walk_stmts(stmt.orelse, e, exc_acc=exc_acc, break_acc=break_acc, cont_acc=cont_acc, in_class_body=in_class_body)
                        if stmt.orelse
                        else (e, False)
                    )
                    # Sound early-exit membership narrowing:
                    # `if lock_mode not in _CARD_LOCK_MODES: raise ValueError(...)`
                    if (
                        not stmt.orelse
                        and (term1 or _block_always_exits(stmt.body))
                        and isinstance(stmt.test, ast.Compare)
                        and len(stmt.test.ops) == 1
                        and isinstance(stmt.test.ops[0], ast.NotIn)
                        and isinstance(stmt.test.left, ast.Name)
                    ):
                        rhs_node = stmt.test.comparators[0]
                        rhs_v = _eval_with_class_attrs(rhs_node, e)
                        cset = rhs_v.const_set
                        if cset is None and isinstance(rhs_node, ast.Set):
                            el_vs = [_eval_with_class_attrs(el, e) for el in rhs_node.elts]
                            if el_vs and all(not ev.strs.is_top for ev in el_vs):
                                cset = frozenset(s for ev in el_vs for s in (ev.strs.values or ()))
                        if cset is not None:
                            e = dict(e)
                            e[stmt.test.left.id] = VarVal(strs=StringVal(cset))
                            continue
                    if term1 and term2:
                        return _join_envs(e1, e2), True
                    if term1 and not term2:
                        e = e2
                    elif term2 and not term1:
                        e = e1
                    else:
                        e = _join_envs(e1, e2)
                    continue
                if isinstance(stmt, (ast.For, ast.AsyncFor)):
                    walk_expr(stmt.iter, e)
                    # Unwrap ephemeral inline `sorted(IMMUTABLE)` for loop iteration (P0-3)
                    iter_node = stmt.iter
                    if (
                        isinstance(iter_node, ast.Call)
                        and isinstance(iter_node.func, ast.Name)
                        and iter_node.func.id == "sorted"
                        and iter_node.args
                        and not iter_node.keywords
                    ):
                        iter_val = _eval_with_class_attrs(iter_node.args[0], e)
                    else:
                        iter_val = _eval_with_class_attrs(iter_node, e)
                    iter_elem_targets = frozenset(t for t in iter_val.targets if t.kind != "builtin_container")
                    if iter_val.const_set is not None:
                        iter_elem_val = VarVal(strs=StringVal(iter_val.const_set), targets=iter_elem_targets)
                    elif iter_val.str_tuples is not None:
                        items = {s for tup in iter_val.str_tuples for s in tup}
                        iter_elem_val = VarVal(
                            strs=StringVal(frozenset(items)) if len(items) <= MAX_CONST_STRS else _TOP_STR,
                            targets=iter_elem_targets,
                        )
                    else:
                        iter_elem_val = VarVal(strs=_TOP_STR, targets=iter_elem_targets)
                    loop_env = dict(e)
                    _bind_target(stmt.target, iter_elem_val, loop_env, stmt.lineno, is_unpack_elem=not isinstance(stmt.target, ast.Name))
                    loop_break: list[dict[str, VarVal] | None] = [None]
                    loop_cont: list[dict[str, VarVal] | None] = [None]
                    # Sound fixed-point loop iteration with break/continue joins & widening fallback (P0-3, P0-5)!
                    converged = False
                    for _ in range(4):
                        e1, body_term = walk_stmts(stmt.body, loop_env, exc_acc=exc_acc, break_acc=loop_break, cont_acc=loop_cont, in_class_body=in_class_body)
                        next_env = loop_env
                        if not body_term:
                            next_env = _join_envs(next_env, e1)
                        if loop_cont[0] is not None:
                            next_env = _join_envs(next_env, loop_cont[0])
                        if next_env == loop_env:
                            converged = True
                            break
                        loop_env = next_env
                    if not converged:
                        loop_target_names = set(_collect_target_names(stmt.target))
                        for aname in _collect_loop_assigned_names(stmt.body) - loop_target_names:
                            prev_v = loop_env.get(aname, _TOP_VAR)
                            loop_env[aname] = VarVal(strs=_TOP_STR, targets=prev_v.targets)
                        e1, body_term = walk_stmts(stmt.body, loop_env, exc_acc=exc_acc, break_acc=loop_break, cont_acc=loop_cont, in_class_body=in_class_body)
                        if not body_term:
                            loop_env = _join_envs(loop_env, e1)
                        if loop_cont[0] is not None:
                            loop_env = _join_envs(loop_env, loop_cont[0])
                    e2, _ = walk_stmts(stmt.orelse, loop_env, exc_acc=exc_acc, break_acc=break_acc, cont_acc=cont_acc, in_class_body=in_class_body) if stmt.orelse else (loop_env, False)
                    post_loop = _join_envs(e, _join_envs(loop_env, e2))
                    if loop_break[0] is not None:
                        post_loop = _join_envs(post_loop, loop_break[0])
                    e = post_loop
                    continue
                if isinstance(stmt, ast.While):
                    loop_env = dict(e)
                    loop_break_w: list[dict[str, VarVal] | None] = [None]
                    loop_cont_w: list[dict[str, VarVal] | None] = [None]
                    converged_w = False
                    for _ in range(4):
                        walk_expr(stmt.test, loop_env)
                        e1, body_term = walk_stmts(stmt.body, loop_env, exc_acc=exc_acc, break_acc=loop_break_w, cont_acc=loop_cont_w, in_class_body=in_class_body)
                        next_env = loop_env
                        if not body_term:
                            next_env = _join_envs(next_env, e1)
                        if loop_cont_w[0] is not None:
                            next_env = _join_envs(next_env, loop_cont_w[0])
                        if next_env == loop_env:
                            converged_w = True
                            break
                        loop_env = next_env
                    if not converged_w:
                        for aname in _collect_loop_assigned_names(stmt.body):
                            prev_v = loop_env.get(aname, _TOP_VAR)
                            loop_env[aname] = VarVal(strs=_TOP_STR, targets=prev_v.targets)
                        walk_expr(stmt.test, loop_env)
                        e1, body_term = walk_stmts(stmt.body, loop_env, exc_acc=exc_acc, break_acc=loop_break_w, cont_acc=loop_cont_w, in_class_body=in_class_body)
                        if not body_term:
                            loop_env = _join_envs(loop_env, e1)
                        if loop_cont_w[0] is not None:
                            loop_env = _join_envs(loop_env, loop_cont_w[0])
                    e2, _ = walk_stmts(stmt.orelse, loop_env, exc_acc=exc_acc, break_acc=break_acc, cont_acc=cont_acc, in_class_body=in_class_body) if stmt.orelse else (loop_env, False)
                    post_w = _join_envs(e, _join_envs(loop_env, e2))
                    if loop_break_w[0] is not None:
                        post_w = _join_envs(post_w, loop_break_w[0])
                    e = post_w
                    continue
                if isinstance(stmt, (ast.With, ast.AsyncWith)):
                    w_env = dict(e)
                    enter_name = "__aenter__" if isinstance(stmt, ast.AsyncWith) else "__enter__"
                    for item in stmt.items:
                        walk_expr(item.context_expr, w_env)
                        iv = _eval_with_class_attrs(item.context_expr, w_env)
                        # Resolve `__enter__`/`__aenter__` return value on user CM classes (never bind `as target` to CM instance!) (LA P0-4)
                        cm_insts = [t for t in iv.targets if t.kind == "instance" and t.name in self.index.classes]
                        if cm_insts:
                            enter_ret: VarVal | None = None
                            for cm_t in cm_insts:
                                if self.seed_class_all_methods(cm_t.name, cm_t.bound_args):
                                    changed = True
                                for ci in self.index.resolve_class_mro(cm_t.name):
                                    for em in ci.methods.get(enter_name, ()):
                                        self.callers.setdefault(em.qualname, set()).add(finfo.qualname)
                                        if self.seed_function(em.qualname):
                                            changed = True
                                        if em.qualname in self.return_vals:
                                            rv_em = self.return_vals[em.qualname]
                                            enter_ret = rv_em if enter_ret is None else enter_ret.join(rv_em)
                            bind_val = enter_ret if enter_ret is not None else _TOP_VAR
                        else:
                            bind_val = iv
                        if item.optional_vars is not None:
                            _bind_target(item.optional_vars, bind_val, w_env, stmt.lineno)
                    e, w_term = walk_stmts(stmt.body, w_env, exc_acc=exc_acc, break_acc=break_acc, cont_acc=cont_acc, in_class_body=in_class_body)
                    if w_term:
                        return e, True
                    continue
                if isinstance(stmt, (ast.Try, *_TRY_STAR_TYPE)):
                    try_exc: list[dict[str, VarVal] | None] = [dict(e)]
                    # Intercept break/continue when `finally` exists so `finally` mutations propagate into outer loop exits (LA P0-5)!
                    inner_break = [None] if stmt.finalbody else break_acc
                    inner_cont = [None] if stmt.finalbody else cont_acc
                    e_body, body_term = walk_stmts(stmt.body, e, exc_acc=try_exc, break_acc=inner_break, cont_acc=inner_cont, in_class_body=in_class_body)
                    h_base = try_exc[0] if try_exc[0] is not None else e
                    live_envs: list[dict[str, VarVal]] = []
                    exit_envs: list[dict[str, VarVal]] = [e_body]
                    if not body_term:
                        if stmt.orelse:
                            e_else, else_term = walk_stmts(stmt.orelse, e_body, exc_acc=exc_acc, break_acc=inner_break, cont_acc=inner_cont, in_class_body=in_class_body)
                            exit_envs.append(e_else)
                            if not else_term:
                                live_envs.append(e_else)
                        else:
                            live_envs.append(e_body)
                    for h in stmt.handlers:
                        h_env = dict(h_base)
                        if h.type is not None:
                            walk_expr(h.type, h_env)
                        if h.name:
                            h_env[h.name] = _TOP_VAR
                        eh, h_term = walk_stmts(h.body, h_env, exc_acc=exc_acc, break_acc=inner_break, cont_acc=inner_cont, in_class_body=in_class_body)
                        exit_envs.append(eh)
                        if not h_term:
                            live_envs.append(eh)
                    if live_envs:
                        acc = live_envs[0]
                        for le in live_envs[1:]:
                            acc = _join_envs(acc, le)
                        all_term = False
                    else:
                        acc = h_base
                        all_term = True
                    if stmt.finalbody:
                        fin_in = _join_envs(acc, h_base)
                        for ex_e in exit_envs:
                            fin_in = _join_envs(fin_in, ex_e)
                        if inner_break is not None and inner_break[0] is not None:
                            fin_in = _join_envs(fin_in, inner_break[0])
                        if inner_cont is not None and inner_cont[0] is not None:
                            fin_in = _join_envs(fin_in, inner_cont[0])
                        fin_out, fin_term = walk_stmts(stmt.finalbody, fin_in, exc_acc=exc_acc, break_acc=break_acc, cont_acc=cont_acc, in_class_body=in_class_body)
                        if inner_break is not None and inner_break[0] is not None:
                            _acc_env(break_acc, fin_out)
                        if inner_cont is not None and inner_cont[0] is not None:
                            _acc_env(cont_acc, fin_out)
                        _acc_env(exc_acc, fin_out)
                        acc = fin_out
                        if fin_term:
                            return acc, True
                    e = acc
                    if all_term:
                        return e, True
                    continue
                if isinstance(stmt, ast.Match):
                    walk_expr(stmt.subject, e)
                    subj_v = _eval_with_class_attrs(stmt.subject, e)
                    acc_m: dict[str, VarVal] | None = None
                    for case in stmt.cases:
                        c_env = dict(e)
                        # Walk expressions inside match patterns (e.g. `case INST.prop:`) (P0-6)!
                        _walk_match_pattern(case.pattern, c_env)
                        # Bind ALL match pattern names to TOP + subject targets (P0-3, P0-4)!
                        for pname in _collect_match_pattern_names(case.pattern):
                            c_env[pname] = VarVal(strs=_TOP_STR, targets=subj_v.targets)
                        if case.guard is not None:
                            walk_expr(case.guard, c_env)
                        ce, c_term = walk_stmts(case.body, c_env, exc_acc=exc_acc, break_acc=break_acc, cont_acc=cont_acc, in_class_body=in_class_body)
                        if not c_term:
                            acc_m = ce if acc_m is None else _join_envs(acc_m, ce)
                    e = _join_envs(e, acc_m) if acc_m is not None else e
                    continue
                for child in ast.iter_child_nodes(stmt):
                    walk_expr(child, e, skip_depends_seeding=is_module_body)
            return e, False

        self._call_added_work = False
        # Trace decorators (incl. factory -> decorator -> wrapper returns) & default args on EVERY reachable function/lambda (P0-5, R2 P0-1)!
        # Note: defaults & decorators evaluate in enclosing scope (so `def f(eval=eval):` cannot hide `eval`!).
        if not is_module_body and isinstance(finfo.node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            fn_self_arg = VarVal(targets=frozenset({TargetRef("func", finfo.qualname)}))
            fdec_loc = f"{finfo.qualname}:{finfo.lineno}"
            for dec in finfo.node.decorator_list:
                walk_expr(dec, env, check_param_shadow=False)
                dv = _eval_with_class_attrs(dec, env)
                if dv.targets:
                    if self._register_decorator_targets(dv.targets, fn_self_arg, fdec_loc, caller_qual=finfo.qualname):
                        changed = True
                if isinstance(dec, ast.Call):
                    cf = _eval_with_class_attrs(dec.func, env)
                    if cf.targets:
                        if self._register_decorator_factory(cf.targets, fn_self_arg, fdec_loc, caller_qual=finfo.qualname):
                            changed = True
        if not is_module_body:
            for dnode in finfo.node.args.defaults:
                walk_expr(dnode, env, check_param_shadow=False)
            for dnode in finfo.node.args.kw_defaults:
                if dnode is not None:
                    walk_expr(dnode, env, check_param_shadow=False)

        if isinstance(finfo.node, ast.Lambda):
            walk_expr(finfo.node.body, env)
            rv = _eval_with_class_attrs(finfo.node.body, env)
            self._record_return_val(finfo.qualname, rv)
            for t in rv.targets:
                if t.kind in ("class", "instance"):
                    if t.name not in self.returned_classes:
                        self.returned_classes.add(t.name)
                    if self.seed_class_all_methods(t.name, t.bound_args):
                        changed = True
            final_env = env
        else:
            final_env, _ = walk_stmts(finfo.node.body, env)

        # Propagate final enclosing env into all nested defs & lambdas (Python cell late-binding) (P0-4)
        for _, fq in local_child_funcs:
            if self._merge_closure_env(fq, final_env):
                changed = True
        for lq in seen_lambdas:
            if self._merge_closure_env(lq, final_env):
                changed = True
        return changed

    def _handle_call(
        self,
        call: ast.Call,
        finfo: FunctionInfo,
        env: dict[str, VarVal],
        *,
        eval_fn: Callable[[ast.AST, dict[str, VarVal]], VarVal] | None = None,
        skip_depends_seeding: bool = False,
        is_module_body: bool = False,
        pre_callee_val: VarVal | None = None,
        pre_arg_vals: list[VarVal] | None = None,
        pre_kw_vals: dict[str, VarVal] | None = None,
        pre_starred_targets: set[TargetRef] | None = None,
    ) -> None:
        loc = f"{finfo.qualname}:{call.lineno}"
        mod_name = finfo.module
        ev = eval_fn if eval_fn is not None else (lambda node, e: _eval_expr_val(node, e, self.index, mod_name))

        # 1. Forbidden builtins (`eval`, `exec`, `compile`, `__import__`, `globals`, `locals`, `vars`, `setattr`, `delattr`, `__builtins__`)
        if isinstance(call.func, ast.Name) and call.func.id in FORBIDDEN_BUILTINS:
            self.add_violation(
                "forbidden_builtin_call",
                loc,
                f"Call to forbidden dynamic/reflection builtin '{call.func.id}()'",
            )
            return

        # 1b. Dynamic 3-argument `type(name, bases, namespace)` class fabrication is forbidden
        # (except the single audited static `_NoRedirect` handler in `packages.spine.api.oidc` at module init).
        if isinstance(call.func, ast.Name) and call.func.id == "type" and (len(call.args) > 1 or call.keywords):
            is_audited_oidc_noredirect = (
                is_module_body
                and mod_name == "packages.spine.api.oidc"
                and len(call.args) == 3
                and isinstance(call.args[0], ast.Constant)
                and call.args[0].value == "_NoRedirect"
            )
            if not is_audited_oidc_noredirect:
                self.add_violation(
                    "forbidden_dynamic_type",
                    loc,
                    "Dynamic 3-argument type(...) class construction is forbidden",
                )
                return

        # 1c. Direct attribute calls on `object` or `type` (e.g. `object.__setattr__`, `type.__call__`, `type.__new__`) (P0-1)
        if (
            isinstance(call.func, ast.Attribute)
            and isinstance(call.func.value, ast.Name)
            and call.func.value.id in ("object", "type")
        ):
            self.add_violation(
                "forbidden_builtin_attr_call",
                loc,
                f"Call to '{call.func.value.id}.{call.func.attr}(...)' is forbidden",
            )
            return

        # 2. `getattr(obj, attr_expr, ...)` audit (P0-1, D4, C4)
        if isinstance(call.func, ast.Name) and call.func.id == "getattr":
            self._audit_getattr_call(call, finfo, env, loc)
            return

        # Evaluate callee + arguments (preferring left-to-right pre-captured values from `walk_expr`) (LA P0-5)
        callee_val = pre_callee_val if pre_callee_val is not None else ev(call.func, env)
        arg_vals = pre_arg_vals if pre_arg_vals is not None else [ev(a, env) for a in call.args]
        kw_vals = (
            pre_kw_vals
            if pre_kw_vals is not None
            else {kw.arg: ev(kw.value, env) for kw in call.keywords if kw.arg is not None}
        )
        has_starred_args = any(isinstance(a, ast.Starred) for a in call.args) or any(
            kw.arg is None for kw in call.keywords
        )
        if pre_starred_targets is not None:
            starred_targets = pre_starred_targets
        else:
            starred_targets = set()
            for a in call.args:
                if isinstance(a, ast.Starred):
                    starred_targets.update(ev(a.value, env).targets)
            for kw in call.keywords:
                if kw.arg is None:
                    starred_targets.update(ev(kw.value, env).targets)

        # 2b. Unbound / class-method mutations (direct OR aliased, e.g. `upd = MutableMapping.update; upd(os.environ, ...)`)
        # receiving `os.environ`, `ride_back.BUTTONS`, or `pathlib.Path` as an arg (LA P0-2, LA P0-10, LA2 P0-2)!
        mut_attr_names: set[str] = set()
        if isinstance(call.func, ast.Attribute):
            mut_attr_names.add(call.func.attr)
        for ct in callee_val.targets:
            if ct.kind == "external" and "." in ct.name:
                mut_attr_names.add(ct.name.rsplit(".", 1)[-1])
        if mut_attr_names:
            all_arg_targets: set[TargetRef] = set(starred_targets)
            for av_c in (*arg_vals, *kw_vals.values()):
                all_arg_targets.update(av_c.targets)
            cont_hits = mut_attr_names & _UNBOUND_CONTAINER_MUTATORS
            if cont_hits:
                m_lbl = sorted(cont_hits)[0]
                for at in all_arg_targets:
                    if at.kind == "external" and at.name == "os.environ":
                        self.add_violation(
                            "forbidden_os_environ_mutation",
                            loc,
                            f"Unbound mutating call '.{m_lbl}(os.environ, ...)' is forbidden",
                        )
                    elif at.kind == "protected_const":
                        self.add_violation(
                            "mutated_buttons_guard_target",
                            loc,
                            f"Unbound mutating call '.{m_lbl}({at.name}, ...)' is forbidden",
                        )
            path_hits = mut_attr_names & _UNBOUND_PATH_MUTATORS
            if path_hits:
                m_lbl = sorted(path_hits)[0]
                if any(at.kind == "external" and at.name == "pathlib.Path_instance" for at in all_arg_targets):
                    self.add_violation(
                        "forbidden_pathlib_attr",
                        loc,
                        f"Unbound pathlib.Path mutator '.{m_lbl}(path, ...)' is forbidden",
                    )

        # 3. Direct OR stored call on `getattr(...)` result -> ALWAYS disallowed (P0-1, C4, D4)
        if (
            (isinstance(call.func, ast.Call) and isinstance(call.func.func, ast.Name) and call.func.func.id == "getattr")
            or any(t.kind == "getattr_result" for t in callee_val.targets)
        ):
            self.add_violation(
                "dynamic_getattr_call",
                loc,
                "Invoking the result of getattr(...) dynamically is forbidden",
            )

        # 4. SQL Execution check (direct method, pgconn.*, bound method alias, getattr, returned ex) (C1-C4, P0-4)
        is_sql_exec = False
        if isinstance(call.func, ast.Attribute):
            if call.func.attr in SQL_EXEC_METHODS:
                is_sql_exec = True
            elif isinstance(call.func.value, ast.Attribute) and call.func.value.attr == "pgconn":
                is_sql_exec = True
        if any(t.kind == "sql_exec" for t in callee_val.targets):
            is_sql_exec = True

        if is_sql_exec:
            self._audit_sql_exec(call, arg_vals, kw_vals, loc)

        # 5. Propagate callables passed through threadpool / partial / higher-order calls
        if isinstance(call.func, ast.Name) and call.func.id == "run_in_threadpool" and arg_vals:
            self._dispatch_to_targets(
                arg_vals[0].targets,
                arg_vals[1:],
                kw_vals,
                loc,
                caller_qual=finfo.qualname,
                has_starred=has_starred_args,
                starred_targets=frozenset(starred_targets),
            )
            return

        # 6. Dispatch to resolved targets & propagate arguments (fixed-point D6 + P0-4 + R2 P0-3/P0-6!)
        dispatchable = frozenset(
            t for t in callee_val.targets if t.kind not in ("getattr_result", "builtin_container")
        )
        if dispatchable:
            # Classify which arguments are safe optional/DI passes vs untracked/TOP values (R2 P0-6)
            caller_di_params: set[str] = set()
            if self.allow_actions and finfo.qualname not in self._root_endpoints:
                bad_self = self._untracked_param_calls.get(finfo.qualname, set())
                caller_di_params.update(
                    p for p in (*finfo.params, *finfo.kwonly_params) if p not in bad_self
                )
                if ".<locals>." in finfo.qualname:
                    enc_q_c = finfo.qualname.rpartition(".<locals>.")[0]
                    if enc_q_c not in self._root_endpoints:
                        bad_enc = self._untracked_param_calls.get(enc_q_c, set())
                        for enc_fi in self.index.functions.get(enc_q_c, ()):
                            caller_di_params.update(
                                p for p in (*enc_fi.params, *enc_fi.kwonly_params) if p not in bad_enc
                            )

            def _is_untracked_arg(node: ast.AST, val: VarVal) -> bool:
                if any(t.kind != "builtin_container" for t in val.targets):
                    return False
                if isinstance(node, ast.Constant) and node.value is None:
                    return False
                if isinstance(node, (ast.Dict, ast.DictComp)) or any(
                    t.kind == "builtin_container" and t.name == "dict" for t in val.targets
                ):
                    return False
                if isinstance(node, ast.Name) and node.id in caller_di_params:
                    return False
                return True

            arg_untracked = [_is_untracked_arg(a, av) for a, av in zip(call.args, arg_vals)]
            kw_untracked = {
                kw.arg: _is_untracked_arg(kw.value, kw_vals[kw.arg])
                for kw in call.keywords
                if kw.arg is not None
            }
            self._dispatch_to_targets(
                dispatchable,
                arg_vals,
                kw_vals,
                loc,
                caller_qual=finfo.qualname,
                has_starred=has_starred_args,
                starred_targets=frozenset(starred_targets),
                arg_untracked=arg_untracked,
                kw_untracked=kw_untracked,
            )
        else:
            if isinstance(call.func, ast.Attribute):
                recv_v = ev(call.func.value, env)
                for rt in recv_v.targets:
                    if rt.kind == "module" and rt.name.startswith(SPINE_PREFIX):
                        self.add_violation(
                            "unresolved_intra_package_call",
                            loc,
                            f"Unresolved intra-package call '{rt.name}.{call.func.attr}'",
                        )
                    elif rt.kind == "class":
                        # Inherited framework classmethod instantiation (`SneakModel.model_validate(...)`, `model_construct`) (R2 P0-3)!
                        if self.seed_class_all_methods(rt.name):
                            self._call_added_work = True
                    elif rt.kind == "sql_exec" and not is_sql_exec:
                        self.add_violation(
                            "dynamic_sql_exec_escape",
                            loc,
                            f"Unresolved attribute call '.{call.func.attr}(...)' on SQL execution handle '{rt.name}' is forbidden",
                        )
            elif not is_sql_exec:
                # Closed-positive fail-closed check on unresolved Name/Subscript/Call callees (P0-4, R2 P0-6)!
                if isinstance(call.func, ast.Name):
                    if call.func.id not in SAFE_BUILTIN_CALLS:
                        # Allow optional/DI callback formal parameters ONLY when:
                        # 1. `allow_actions=True` (NEVER on unauthenticated/outside/middleware/hook surfaces)
                        # 2. `finfo` is NOT a root HTTP endpoint (`ep(cb: str): cb()` must fail closed!)
                        # 3. NO caller passed an untracked/TOP expression for this parameter!
                        is_formal_param_cb = False
                        if self.allow_actions and finfo.qualname not in self._root_endpoints:
                            if (
                                (call.func.id in finfo.params or call.func.id in finfo.kwonly_params)
                                and call.func.id not in self._untracked_param_calls.get(finfo.qualname, ())
                            ):
                                is_formal_param_cb = True
                            elif ".<locals>." in finfo.qualname:
                                enc_q = finfo.qualname.rpartition(".<locals>.")[0]
                                if enc_q not in self._root_endpoints and call.func.id not in self._untracked_param_calls.get(enc_q, ()):
                                    for enc_fi in self.index.functions.get(enc_q, ()):
                                        if call.func.id in enc_fi.params or call.func.id in enc_fi.kwonly_params:
                                            is_formal_param_cb = True
                                            break
                        if not is_formal_param_cb:
                            self.add_violation(
                                "unresolved_dynamic_call",
                                loc,
                                f"Unresolved dynamic call to '{call.func.id}(...)' (fail-closed)",
                            )
                elif isinstance(call.func, (ast.Subscript, ast.Call)):
                    self.add_violation(
                        "unresolved_dynamic_call",
                        loc,
                        f"Unresolved dynamic call '{ast.unparse(call.func)}(...)' (fail-closed)",
                    )

        # 7. Any callable or sql_exec handle passed as positional, keyword, or starred argument to an external/framework function
        # (e.g. `add_task(fn)`, `sorted(xs, key=sink)`, `map(sink, xs)`, `SimpleNamespace(ex=cur.execute)`) must also be traced (R2 P0-2)!
        is_fastapi_depends_decl = skip_depends_seeding and any(
            t.kind == "external" and t.name in ("fastapi.Depends", "fastapi.params.Depends", "fastapi.Security", "fastapi.params.Security")
            for t in dispatchable
        )
        if not is_fastapi_depends_decl and (any(t.kind in ("external", "fw_callback") for t in dispatchable) or not dispatchable):
            for av in (*arg_vals, *kw_vals.values()):
                for t in av.targets:
                    if t.kind == "func" and t.name in self.index.functions:
                        if self.seed_function(t.name):
                            self._call_added_work = True
                    elif t.kind == "partial":
                        self._seed_partial_target(t)
                    elif t.kind in ("class", "instance"):
                        if self.seed_class_all_methods(t.name, t.bound_args):
                            self._call_added_work = True
                    elif t.kind == "sql_exec" and not is_sql_exec:
                        self.add_violation(
                            "dynamic_sql_exec_escape",
                            loc,
                            f"Passing SQL execution handle '{t.name}' into untracked/external call is forbidden",
                        )
            for t in starred_targets:
                if t.kind == "func" and t.name in self.index.functions:
                    if self.seed_function(t.name):
                        self._call_added_work = True
                elif t.kind == "partial":
                    self._seed_partial_target(t)
                elif t.kind in ("class", "instance"):
                    if self.seed_class_all_methods(t.name, t.bound_args):
                        self._call_added_work = True
                elif t.kind == "sql_exec" and not is_sql_exec:
                    self.add_violation(
                        "dynamic_sql_exec_escape",
                        loc,
                        f"Passing SQL execution handle '{t.name}' via *args/**kwargs is forbidden",
                    )

    def _seed_partial_target(self, target: TargetRef) -> None:
        if target.name in self.index.functions:
            if self.seed_function(target.name):
                self._call_added_work = True
        elif target.name in self.index.classes:
            if self.seed_class_all_methods(target.name):
                self._call_added_work = True
        for bname in target.bound_args:
            if bname in self.index.functions:
                if self.seed_function(bname):
                    self._call_added_work = True
            elif bname in self.index.classes:
                if self.seed_class_all_methods(bname):
                    self._call_added_work = True
        for _, bname in target.bound_kwargs:
            if bname in self.index.functions:
                if self.seed_function(bname):
                    self._call_added_work = True
            elif bname in self.index.classes:
                if self.seed_class_all_methods(bname):
                    self._call_added_work = True

    def _record_untracked_params(
        self,
        callee: FunctionInfo,
        arg_untracked: list[bool] | None,
        kw_untracked: dict[str, bool] | None,
        has_starred: bool,
        starred_targets: frozenset[TargetRef],
    ) -> None:
        if has_starred and not any(t.kind != "builtin_container" for t in starred_targets):
            uset = self._untracked_param_calls.setdefault(callee.qualname, set())
            before = len(uset)
            uset.update(callee.params)
            uset.update(callee.kwonly_params)
            if len(uset) != before:
                self._dirty_funcs.add(callee.qualname)
                self._call_added_work = True
            return
        if arg_untracked is None and kw_untracked is None:
            return
        params = callee.params
        offset = 0
        if callee.owner_class and params and params[0] in ("self", "cls"):
            if arg_untracked is not None and len(arg_untracked) < len(params):
                offset = 1
        uset = self._untracked_param_calls.setdefault(callee.qualname, set())
        before = len(uset)
        if arg_untracked:
            for i, is_untr in enumerate(arg_untracked):
                idx = i + offset
                if is_untr and idx < len(params):
                    uset.add(params[idx])
        if kw_untracked:
            for k, is_untr in kw_untracked.items():
                if is_untr and (k in params or k in callee.kwonly_params):
                    uset.add(k)
        if len(uset) != before:
            self._dirty_funcs.add(callee.qualname)
            self._call_added_work = True

    def _dispatch_to_targets(
        self,
        targets: frozenset[TargetRef],
        arg_vals: list[VarVal],
        kw_vals: dict[str, VarVal],
        loc: str,
        *,
        caller_qual: str | None = None,
        has_starred: bool = False,
        starred_targets: frozenset[TargetRef] = frozenset(),
        arg_untracked: list[bool] | None = None,
        kw_untracked: dict[str, bool] | None = None,
    ) -> None:
        for t in targets:
            if t.kind == "func":
                if t.name in self.index.functions:
                    if caller_qual is not None:
                        self.callers.setdefault(t.name, set()).add(caller_qual)
                    for callee_info in self.index.functions[t.name]:
                        if t.unbound_method and callee_info.owner_class and callee_info.qualname.endswith((".__init__", ".__post_init__")):
                            first_t = arg_vals[0].targets if arg_vals else frozenset()
                            is_strict_own_inst = (
                                not has_starred
                                and bool(arg_vals)
                                and first_t == frozenset({TargetRef("instance", callee_info.owner_class)})
                            )
                            if not is_strict_own_inst:
                                self._unbound_called_inits.add(callee_info.qualname)
                                self._dirty_funcs.add(callee_info.qualname)
                                self.add_violation(
                                    "forbidden_unbound_init_call",
                                    loc,
                                    f"Unbound call to '{callee_info.qualname}' without proven owning instance is forbidden",
                                )
                        self._record_untracked_params(
                            callee_info, arg_untracked, kw_untracked, has_starred, starred_targets
                        )
                        bound = self._bind_call_args(
                            callee_info,
                            arg_vals,
                            kw_vals,
                            has_starred=has_starred,
                            starred_targets=starred_targets,
                            is_unbound=t.unbound_method,
                        )
                        if self.seed_function(callee_info.qualname, bound):
                            self._call_added_work = True
                elif t.name.startswith(SPINE_PREFIX + "."):
                    self.add_violation(
                        "unresolved_intra_package_call",
                        loc,
                        f"Intra-package callee '{t.name}' missing from index (fail-closed)",
                    )
            elif t.kind == "class":
                ctor_bound: list[str] = []
                for av in arg_vals:
                    for at in av.targets:
                        if at.kind in ("func", "class", "instance", "partial"):
                            ctor_bound.append(at.name)
                for kv in kw_vals.values():
                    for kt in kv.targets:
                        if kt.kind in ("func", "class", "instance", "partial"):
                            ctor_bound.append(kt.name)
                for st in starred_targets:
                    if st.kind in ("func", "class", "instance", "partial"):
                        ctor_bound.append(st.name)
                if self.seed_class_instantiation(t.name, tuple(ctor_bound)):
                    self._call_added_work = True
                for cinfo in self.index.resolve_class_mro(t.name):
                    for ctor_name in ("__init__", "__new__"):
                        for finfo in cinfo.methods.get(ctor_name, ()):
                            if caller_qual is not None:
                                self.callers.setdefault(finfo.qualname, set()).add(caller_qual)
                            bound = self._bind_call_args(
                                finfo,
                                [_TOP_VAR, *arg_vals],
                                kw_vals,
                                has_starred=has_starred,
                                starred_targets=starred_targets,
                            )
                            if self.seed_function(finfo.qualname, bound):
                                self._call_added_work = True
            elif t.kind == "instance":
                if self.seed_class_all_methods(t.name, t.bound_args):
                    self._call_added_work = True
                for cinfo in self.index.resolve_class_mro(t.name):
                    for finfo in cinfo.methods.get("__call__", ()):
                        if caller_qual is not None:
                            self.callers.setdefault(finfo.qualname, set()).add(caller_qual)
                        bound = self._bind_call_args(
                            finfo,
                            [_TOP_VAR, *arg_vals],
                            kw_vals,
                            has_starred=has_starred,
                            starred_targets=starred_targets,
                        )
                        if self.seed_function(finfo.qualname, bound):
                            self._call_added_work = True
            elif t.kind == "partial":
                if t.unbound_method and t.name.endswith((".__init__", ".__post_init__")):
                    self._unbound_called_inits.add(t.name)
                    self._dirty_funcs.add(t.name)
                    self.add_violation(
                        "forbidden_unbound_init_call",
                        loc,
                        f"Partial call to unbound '{t.name}' is forbidden",
                    )
                self._seed_partial_target(t)
                if t.name in self.index.functions:
                    if caller_qual is not None:
                        self.callers.setdefault(t.name, set()).add(caller_qual)
                    pos_slots = max(t.bound_pos_count, len(t.bound_args))
                    if t.bound_pos_count > len(t.bound_args):
                        # Preserve positional slot offsets when partial binds non-target/string/TOP values (LA P0-1)!
                        bound_t_union = frozenset(TargetRef("func", b) for b in t.bound_args)
                        bound_arg_vals = [VarVal(strs=_TOP_STR, targets=bound_t_union) for _ in range(pos_slots)]
                    else:
                        bound_arg_vals = [
                            VarVal(strs=_TOP_STR, targets=frozenset({TargetRef("func", b)}))
                            for b in t.bound_args
                        ]
                    bound_kw_vals: dict[str, VarVal] = {k: _TOP_VAR for k in t.bound_kw_names}
                    for k, b in t.bound_kwargs:
                        prev_bk = bound_kw_vals.get(k)
                        new_bk = VarVal(strs=_TOP_STR, targets=frozenset({TargetRef("func", b)}))
                        bound_kw_vals[k] = new_bk if prev_bk is None else prev_bk.join(new_bk)
                    for callee_info in self.index.functions[t.name]:
                        bound = self._bind_call_args(
                            callee_info,
                            [*bound_arg_vals, *arg_vals],
                            {**bound_kw_vals, **kw_vals},
                            has_starred=(has_starred or t.has_starred),
                            starred_targets=starred_targets,
                        )
                        if self.seed_function(callee_info.qualname, bound):
                            self._call_added_work = True

    def _bind_call_args(
        self,
        callee: FunctionInfo,
        arg_vals: list[VarVal],
        kw_vals: dict[str, VarVal],
        *,
        has_starred: bool = False,
        starred_targets: frozenset[TargetRef] = frozenset(),
        is_unbound: bool = False,
    ) -> dict[str, VarVal]:
        bound: dict[str, VarVal] = {}
        params = callee.params
        # If caller uses `*args` or `**kwargs`, widen ALL callee params to TOP + all arg/kw/starred targets (P0-3, P0-4)!
        if has_starred:
            all_t: set[TargetRef] = {t for t in starred_targets if t.kind != "builtin_container"}
            for av in arg_vals:
                all_t.update(t for t in av.targets if t.kind != "builtin_container")
            for kv in kw_vals.values():
                all_t.update(t for t in kv.targets if t.kind != "builtin_container")
            wide = VarVal(strs=_TOP_STR, targets=frozenset(all_t))
            for p in (*params, *callee.kwonly_params):
                bound[p] = wide
            if callee.vararg:
                bound[callee.vararg] = wide
            if callee.kwarg:
                bound[callee.kwarg] = wide
            return bound

        offset = 0
        if not is_unbound and callee.owner_class and params and params[0] in ("self", "cls"):
            if len(arg_vals) < len(params):
                offset = 1
        vararg_targets: set[TargetRef] = set()
        for i, val in enumerate(arg_vals):
            idx = i + offset
            if idx < len(params):
                bound[params[idx]] = val
            else:
                vararg_targets.update(val.targets)
        if callee.vararg and vararg_targets:
            bound[callee.vararg] = VarVal(strs=_TOP_STR, targets=frozenset(vararg_targets))
        kwarg_targets: set[TargetRef] = set()
        for k, val in kw_vals.items():
            if k in params or k in callee.kwonly_params:
                bound[k] = val
            else:
                kwarg_targets.update(val.targets)
        if callee.kwarg and kwarg_targets:
            bound[callee.kwarg] = VarVal(strs=_TOP_STR, targets=frozenset(kwarg_targets))
        return bound

    def _audit_getattr_call(
        self, call: ast.Call, finfo: FunctionInfo, env: dict[str, VarVal], loc: str
    ) -> None:
        if len(call.args) < 2:
            self.add_violation("forbidden_getattr", loc, "Malformed getattr() call")
            return
        obj_val = _eval_expr_val(call.args[0], env, self.index, finfo.module, func_returns=self.return_vals, owner_class=finfo.owner_class)
        attr_val = _eval_expr_val(call.args[1], env, self.index, finfo.module, func_returns=self.return_vals, owner_class=finfo.owner_class)
        if attr_val.strs.is_top:
            self.add_violation(
                "dynamic_getattr",
                loc,
                "getattr() with non-constant attribute name is forbidden",
            )
            return
        assert attr_val.strs.values is not None
        for attr in attr_val.strs.values:
            if attr in FORBIDDEN_DUNDER_ATTRS or (
                attr.startswith("__") and attr.endswith("__") and attr not in ALLOWED_GETATTR_DUNDERS
            ):
                self.add_violation(
                    "forbidden_dunder_access",
                    loc,
                    f"getattr() accessing forbidden dunder attribute '{attr}'",
                )
            if attr in FORBIDDEN_FRAME_ATTRS:
                self.add_violation(
                    "forbidden_frame_attr",
                    loc,
                    f"getattr() accessing forbidden frame/traceback attribute '{attr}'",
                )
            if attr in SQL_EXEC_METHODS or attr == "pgconn":
                self.add_violation(
                    "dynamic_sql_exec_getattr",
                    loc,
                    f"getattr() extracting SQL execution method '{attr}' is forbidden",
                )
            for t in obj_val.targets:
                if t.kind == "external":
                    # Allow only audited `getattr(os, 'O_NONBLOCK', 0)` in `packages.spine.store.anchor` on operator routes!
                    if (
                        self.allow_operator_scoped
                        and finfo.module == "packages.spine.store.anchor"
                        and t.name == "os"
                        and attr == "O_NONBLOCK"
                    ):
                        continue
                    self._audit_external_ref(finfo.module, f"{t.name}.{attr}", loc)
                    self.add_violation(
                        "forbidden_module_getattr",
                        loc,
                        f"getattr({t.name}, '{attr}') on external module/object is forbidden",
                    )
                elif t.kind == "module":
                    # Resolve `getattr(spine_mod, "sym")` and fail closed on module getattr (P0-1)!
                    resolved = self.index.resolve_symbol(t.name, attr)
                    for rt in resolved:
                        if rt.kind == "func":
                            self.seed_function(rt.name)
                        elif rt.kind == "class":
                            self.seed_class_all_methods(rt.name)
                    self.add_violation(
                        "forbidden_module_getattr",
                        loc,
                        f"getattr({t.name}, '{attr}') on module is forbidden",
                    )

    def _audit_sql_exec(
        self,
        call: ast.Call,
        arg_vals: list[VarVal],
        kw_vals: dict[str, VarVal],
        loc: str,
    ) -> None:
        # Starred `*args` or `**kwargs` unpacking into SQL exec fails closed as dynamic SQL!
        if any(isinstance(a, ast.Starred) for a in call.args) or any(kw.arg is None for kw in call.keywords):
            self.add_violation(
                "dynamic_sql",
                loc,
                f"Dynamic *args/**kwargs passed to SQL executor '{ast.unparse(call.func)}'",
            )
            return
        sql_val: VarVal | None = None
        if arg_vals:
            sql_val = arg_vals[0]
        elif "query" in kw_vals:
            sql_val = kw_vals["query"]
        elif "statement" in kw_vals:
            sql_val = kw_vals["statement"]
        if sql_val is None:
            # `conn.pipeline()` takes 0 SQL arguments as a context manager; any other call with args fails closed
            method_name = call.func.attr if isinstance(call.func, ast.Attribute) else ""
            if method_name == "pipeline" and not call.args and not call.keywords:
                return
            if call.args or call.keywords:
                self.add_violation(
                    "dynamic_sql",
                    loc,
                    f"Unrecognized SQL argument shape passed to '{ast.unparse(call.func)}'",
                )
            return
        if sql_val.strs.is_top:
            self.add_violation(
                "dynamic_sql",
                loc,
                f"Dynamic / non-constant SQL passed to '{ast.unparse(call.func)}'",
            )
            return
        if self.allowed_writes is None:
            # Authenticated operator route: static SQL is permitted, dynamic SQL was already blocked above
            return
        assert sql_val.strs.values is not None
        for sql in sql_val.strs.values:
            for op, tbl, cols in extract_sql_writes(sql):
                rule = self.allowed_writes.get(tbl)
                if rule is None:
                    self.add_violation(
                        "forbidden_sql_write",
                        loc,
                        f"Surface '{self.surface}' executes disallowed SQL {op} on '{tbl}'",
                    )
                    continue
                allowed_ops, allowed_cols = rule
                if op not in allowed_ops:
                    self.add_violation(
                        "forbidden_sql_write",
                        loc,
                        f"Surface '{self.surface}' executes disallowed SQL op {op} on '{tbl}'",
                    )
                    continue
                if op == "UPDATE" and allowed_cols is not None:
                    if not cols:
                        self.add_violation(
                            "forbidden_sql_write",
                            loc,
                            f"Surface '{self.surface}' UPDATE on '{tbl}' has unparseable SET columns",
                        )
                    else:
                        bad_cols = sorted(cols - allowed_cols)
                        if bad_cols:
                            self.add_violation(
                                "forbidden_sql_write",
                                loc,
                                f"Surface '{self.surface}' UPDATE on '{tbl}' writes disallowed columns {bad_cols}",
                            )
                if op == "INSERT" and tbl in RESTRICTED_INSERT_COLS:
                    allowed_ins = RESTRICTED_INSERT_COLS[tbl]
                    if not cols or "*" in cols:
                        self.add_violation(
                            "forbidden_sql_write",
                            loc,
                            f"Surface '{self.surface}' INSERT on '{tbl}' must specify explicit allowed columns {sorted(allowed_ins)}",
                        )
                    else:
                        bad_ins = sorted(cols - allowed_ins)
                        if bad_ins:
                            self.add_violation(
                                "forbidden_sql_write",
                                loc,
                                f"Surface '{self.surface}' INSERT on '{tbl}' writes disallowed columns {bad_ins}",
                            )


# ---------------------------------------------------------------------------
# Runtime Callable / Annotation / FastAPI Surface Inspection (A1-A7, B1-B2)
# ---------------------------------------------------------------------------

def _callable_qualname(fn: Any) -> str | None:
    if isinstance(fn, functools.partial):
        return _callable_qualname(fn.func)
    if inspect.ismethod(fn):
        fn = fn.__func__
    mod = getattr(fn, "__module__", None)
    qual = getattr(fn, "__qualname__", None)
    if mod and qual:
        return f"{mod}.{qual}"
    return None


def _is_stock_fastapi_doc_endpoint(ep: Any) -> bool:
    mod = getattr(ep, "__module__", "")
    qual = getattr(ep, "__qualname__", "")
    return mod == "fastapi.applications" and qual.startswith("FastAPI.setup.<locals>.")


def _is_stock_fastapi_openapi(fn: Any) -> bool:
    if inspect.ismethod(fn):
        return fn.__func__ is FastAPI.openapi
    return fn is FastAPI.openapi


def _collect_runtime_callables(
    obj: Any,
    index: PackageIndex,
    out_funcs: set[str],
    out_classes: set[tuple[str, tuple[str, ...]]],
    seen_ids: set[int],
) -> None:
    """Recursively extract EVERY callable reachable from a runtime Python object (A3, A4, A5).

    Handles: functions, methods, classes, callable instances (plus vars/__slots__),
    functools.partial (func + args + keywords), closures (__closure__ cells),
    __wrapped__ decorators, and containers (list/tuple/set/dict).
    """
    if obj is None or isinstance(obj, (str, bytes, int, float, bool)):
        return
    oid = id(obj)
    if oid in seen_ids:
        return
    seen_ids.add(oid)

    if isinstance(obj, functools.partial):
        _collect_runtime_callables(obj.func, index, out_funcs, out_classes, seen_ids)
        for a in obj.args:
            _collect_runtime_callables(a, index, out_funcs, out_classes, seen_ids)
        for v in (obj.keywords or {}).values():
            _collect_runtime_callables(v, index, out_funcs, out_classes, seen_ids)
        return

    if isinstance(obj, (list, tuple, set, frozenset)):
        for item in obj:
            _collect_runtime_callables(item, index, out_funcs, out_classes, seen_ids)
        return

    if isinstance(obj, dict):
        for v in obj.values():
            _collect_runtime_callables(v, index, out_funcs, out_classes, seen_ids)
        return

    if isinstance(obj, (staticmethod, classmethod)):
        _collect_runtime_callables(obj.__func__, index, out_funcs, out_classes, seen_ids)
        return

    if isinstance(obj, property):
        for pfn in (obj.fget, obj.fset, obj.fdel):
            if pfn is not None:
                _collect_runtime_callables(pfn, index, out_funcs, out_classes, seen_ids)
        return

    if isinstance(obj, Middleware):
        _collect_runtime_callables(obj.cls, index, out_funcs, out_classes, seen_ids)
        _collect_runtime_callables(obj.args, index, out_funcs, out_classes, seen_ids)
        _collect_runtime_callables(obj.kwargs, index, out_funcs, out_classes, seen_ids)
        return

    if inspect.isclass(obj):
        mod = getattr(obj, "__module__", "")
        if _is_framework_or_stdlib_module(mod):
            return
        index.ensure_runtime_module_indexed(obj)
        q = f"{mod}.{obj.__qualname__}"
        out_classes.add((q, ()))
        # Walk non-framework base classes in MRO AND non-framework metaclass too (P0-5)
        meta_cls = type(obj)
        if not _is_framework_or_stdlib_module(getattr(meta_cls, "__module__", "")):
            _collect_runtime_callables(meta_cls, index, out_funcs, out_classes, seen_ids)
        for base in obj.__mro__[1:]:
            if base is object:
                continue
            bmod = getattr(base, "__module__", "")
            if not _is_framework_or_stdlib_module(bmod):
                _collect_runtime_callables(base, index, out_funcs, out_classes, seen_ids)
        # Walk Pydantic decorators if BaseModel subclass (A5, B1)
        decs = getattr(obj, "__pydantic_decorators__", None)
        if decs is not None:
            for attr in ("field_validators", "model_validators", "field_serializers", "model_serializers", "root_validators", "computed_fields"):
                mapping = getattr(decs, attr, None)
                if isinstance(mapping, dict):
                    for dec in mapping.values():
                        fn = getattr(dec, "func", None)
                        if fn is not None:
                            _collect_runtime_callables(fn, index, out_funcs, out_classes, seen_ids)
        return

    if inspect.isfunction(obj) or inspect.ismethod(obj):
        fn = obj.__func__ if inspect.ismethod(obj) else obj
        mod = getattr(fn, "__module__", "")
        # Even for framework wrapper closures (like `_merge_lifespan_context` or `@asynccontextmanager`),
        # unwrap `__wrapped__` and inspect `__closure__` cells for user callables (A3, A4)!
        wrapped = getattr(fn, "__wrapped__", None)
        if wrapped is not None:
            _collect_runtime_callables(wrapped, index, out_funcs, out_classes, seen_ids)
        closure = getattr(fn, "__closure__", None)
        if closure:
            for cell in closure:
                try:
                    val = cell.cell_contents
                except ValueError:
                    continue
                if callable(val) or isinstance(val, (list, tuple, dict, functools.partial, Middleware)):
                    _collect_runtime_callables(val, index, out_funcs, out_classes, seen_ids)
        if _is_framework_or_stdlib_module(mod):
            return
        index.ensure_runtime_module_indexed(fn)
        q = f"{mod}.{fn.__qualname__}"
        # Handle lambdas indexed with `@lineno:col`
        if "<lambda>" in q and q not in index.functions:
            lineno = fn.__code__.co_firstlineno
            prefix = q.replace("<lambda>", f"<lambda>@{lineno}:")
            matches = [k for k in index.functions if k.startswith(prefix)]
            if matches:
                out_funcs.update(matches)
                return
        out_funcs.add(q)
        return

    # Framework ASGI middleware wrapper instances (e.g. `BaseHTTPMiddleware(app, dispatch=fn)`
    # wrapped inside `Route.app` / `Mount.app` / `Router.middleware_stack`) (A2, A4, P0-6)!
    cls = type(obj)
    cmod = getattr(cls, "__module__", "")
    if _is_framework_or_stdlib_module(cmod):
        # Unwrap Starlette/FastAPI ASGI middleware layers even when the wrapper class itself is framework!
        for fw_attr in ("dispatch_func", "app", "_base_app", "middleware_stack"):
            inner = getattr(obj, fw_attr, None)
            if inner is not None and inner is not obj:
                # Avoid descending into sub-app FastAPI/Router or EXACT StaticFiles here (handled separately by route walker)
                if not hasattr(inner, "routes") and type(inner) is not StaticFiles:
                    _collect_runtime_callables(inner, index, out_funcs, out_classes, seen_ids)
        return

    # Arbitrary user instance (e.g., `ModuleRunner(sink)`, custom ASGI middleware, or callable instance) (A2, A4, P0-6)
    _collect_runtime_callables(cls, index, out_funcs, out_classes, seen_ids)
    # Inspect instance attributes (`__dict__` and `__slots__`) for bound callables!
    inst_dict = getattr(obj, "__dict__", None)
    if isinstance(inst_dict, dict):
        for k, v in inst_dict.items():
            # Do not walk into mounted Router/FastAPI sub-apps or EXACT StaticFiles via `.app` on middleware instances
            if k in ("app", "_base_app") and (hasattr(v, "routes") or type(v) is StaticFiles):
                continue
            _collect_runtime_callables(v, index, out_funcs, out_classes, seen_ids)
    for base in cls.__mro__:
        slots = getattr(base, "__slots__", ())
        if isinstance(slots, str):
            slots = (slots,)
        for sname in slots:
            try:
                val = getattr(obj, sname)
            except AttributeError:
                continue
            if sname in ("app", "_base_app") and (hasattr(val, "routes") or type(val) is StaticFiles):
                continue
            _collect_runtime_callables(val, index, out_funcs, out_classes, seen_ids)


_UNPARAMETERIZED_CONTAINERS: tuple[Any, ...] = (
    dict,
    list,
    set,
    frozenset,
    tuple,
    collections.abc.Mapping,
    collections.abc.MutableMapping,
    collections.abc.Sequence,
    collections.abc.MutableSequence,
    collections.abc.Set,
    collections.abc.MutableSet,
    collections.abc.Collection,
    collections.abc.Iterable,
    collections.abc.Container,
    collections.abc.KeysView,
    collections.abc.ValuesView,
    collections.abc.ItemsView,
)


def _is_pydantic_untyped_json_type(ann: Any) -> bool:
    """True iff `ann` is `pydantic.JsonValue` or `pydantic.Json` (untyped arbitrary JSON) (P0-8)."""
    jval = getattr(pydantic, "JsonValue", None)
    if jval is not None and ann is jval:
        return True
    if getattr(ann, "__name__", None) in ("JsonValue", "Json") and getattr(ann, "__module__", "").startswith("pydantic"):
        return True
    return False


def _collect_json_schema_hooks_from_type(cls_obj: Any, hook_sink: list[Any]) -> None:
    """Collect custom `__get_pydantic_json_schema__` / `__modify_schema__` hooks on non-framework types (P0-8)."""
    if not inspect.isclass(cls_obj):
        return
    for base in cls_obj.__mro__:
        if _is_framework_or_stdlib_module(getattr(base, "__module__", "")):
            continue
        for hook_name in ("__get_pydantic_json_schema__", "__modify_schema__"):
            if hook_name in base.__dict__:
                hook_sink.append(base.__dict__[hook_name])


def _audit_annotation_tree(
    ann: Any,
    *,
    strict_input: bool,
    forbid_all_validators: bool,
    surface: str,
    location: str,
    index: PackageIndex,
    extra_callables: list[Any],
    violations: list[Violation],
    seen: set[int],
    openapi_hooks: list[Any] | None = None,
) -> None:
    """Recursively audit a type annotation for strictness & hidden hooks (A5, A6, B1, B2, P0-8)."""
    if ann is None or ann is inspect.Parameter.empty or ann is type(None):
        return
    if isinstance(ann, str):
        return
    aid = id(ann)
    if aid in seen:
        return
    seen.add(aid)

    hook_sink = openapi_hooks if openapi_hooks is not None else extra_callables

    # 0. Check pydantic.JsonValue / pydantic.Json BEFORE unwrapping TypeAliasType (P0-8)!
    if strict_input and _is_pydantic_untyped_json_type(ann):
        violations.append(
            Violation(
                "untyped_input_field",
                surface,
                location,
                f"Strict typed input forbids untyped JSON annotation {ann!r}",
            )
        )
        return

    # 1. typing.NewType -> unwrap __supertype__ (A6)
    supertype = getattr(ann, "__supertype__", None)
    if supertype is not None:
        _audit_annotation_tree(
            supertype,
            strict_input=strict_input,
            forbid_all_validators=forbid_all_validators,
            surface=surface,
            location=location,
            index=index,
            extra_callables=extra_callables,
            violations=violations,
            seen=seen,
            openapi_hooks=openapi_hooks,
        )
        return

    # 2. Python 3.12 TypeAliasType -> unwrap __value__
    if _TYPE_ALIAS_TYPE and isinstance(ann, _TYPE_ALIAS_TYPE):
        _audit_annotation_tree(
            ann.__value__,
            strict_input=strict_input,
            forbid_all_validators=forbid_all_validators,
            surface=surface,
            location=location,
            index=index,
            extra_callables=extra_callables,
            violations=violations,
            seen=seen,
            openapi_hooks=openapi_hooks,
        )
        return

    origin = typing.get_origin(ann)
    args = typing.get_args(ann)

    # 3. typing.Any / bare object / unconstrained TypeVar / unparameterized containers (B1, P0-8, LA P0-8)
    if strict_input:
        if ann is Any or ann is object:
            violations.append(
                Violation(
                    "untyped_input_field",
                    surface,
                    location,
                    f"Strict typed input forbids untyped annotation {ann!r}",
                )
            )
            return
        if isinstance(ann, typing.TypeVar):
            if ann.__constraints__:
                for c_ann in ann.__constraints__:
                    _audit_annotation_tree(
                        c_ann,
                        strict_input=strict_input,
                        forbid_all_validators=forbid_all_validators,
                        surface=surface,
                        location=location,
                        index=index,
                        extra_callables=extra_callables,
                        violations=violations,
                        seen=seen,
                        openapi_hooks=openapi_hooks,
                    )
                return
            if ann.__bound__ is not None:
                _audit_annotation_tree(
                    ann.__bound__,
                    strict_input=strict_input,
                    forbid_all_validators=forbid_all_validators,
                    surface=surface,
                    location=location,
                    index=index,
                    extra_callables=extra_callables,
                    violations=violations,
                    seen=seen,
                    openapi_hooks=openapi_hooks,
                )
                return
            violations.append(
                Violation(
                    "untyped_input_field",
                    surface,
                    location,
                    f"Strict typed input forbids unconstrained TypeVar {ann!r}",
                )
            )
            return
        if ann in _UNPARAMETERIZED_CONTAINERS or (origin in _UNPARAMETERIZED_CONTAINERS and not args):
            violations.append(
                Violation(
                    "untyped_input_field",
                    surface,
                    location,
                    f"Strict typed input forbids unparameterized container {ann!r}",
                )
            )
            return

    # 4. typing.Annotated[T, *metadata] (A6, B1, B2, P0-8)
    if origin is typing.Annotated:
        if args:
            _audit_annotation_tree(
                args[0],
                strict_input=strict_input,
                forbid_all_validators=forbid_all_validators,
                surface=surface,
                location=location,
                index=index,
                extra_callables=extra_callables,
                violations=violations,
                seen=seen,
                openapi_hooks=openapi_hooks,
            )
        for meta in args[1:]:
            _audit_metadata_item(
                meta,
                strict_input=strict_input,
                forbid_all_validators=forbid_all_validators,
                surface=surface,
                location=location,
                extra_callables=extra_callables,
                violations=violations,
                openapi_hooks=openapi_hooks,
            )
        return

    # 5. Literal[...] -> safe closed vocabulary
    if origin is Literal:
        return

    # 6. Generic containers / Unions (`list[T]`, `dict[K, V]`, `A | B`, etc.)
    if origin is not None:
        for a in args:
            if a is not Ellipsis:
                _audit_annotation_tree(
                    a,
                    strict_input=strict_input,
                    forbid_all_validators=forbid_all_validators,
                    surface=surface,
                    location=location,
                    index=index,
                    extra_callables=extra_callables,
                    violations=violations,
                    seen=seen,
                    openapi_hooks=openapi_hooks,
                )
        return

    # 7. Pydantic BaseModel subclass (A5, A6, B1, P0-8)
    if inspect.isclass(ann) and issubclass(ann, BaseModel):
        extra_callables.append(ann)
        _collect_json_schema_hooks_from_type(ann, hook_sink)
        if strict_input:
            if ann.model_config.get("extra") != "forbid":
                violations.append(
                    Violation(
                        "missing_extra_forbid",
                        surface,
                        f"{location}:{ann.__module__}.{ann.__qualname__}",
                        f"Input model {ann.__qualname__} must declare ConfigDict(extra='forbid')",
                    )
                )
            # Check custom `__get_pydantic_core_schema__` on BaseModel subclass itself (B1)
            for base in ann.__mro__:
                if _is_framework_or_stdlib_module(getattr(base, "__module__", "")):
                    continue
                if "__get_pydantic_core_schema__" in base.__dict__:
                    violations.append(
                        Violation(
                            "forbidden_custom_pydantic_schema",
                            surface,
                            f"{location}:{base.__qualname__}.__get_pydantic_core_schema__",
                            f"Custom __get_pydantic_core_schema__ on {base.__qualname__} can bypass strict validation",
                        )
                    )
            # Check __pydantic_decorators__ for plain/wrap/before validators (B1!)
            decs = getattr(ann, "__pydantic_decorators__", None)
            if decs is not None:
                for vname, dec in decs.field_validators.items():
                    mode = getattr(dec.info, "mode", None)
                    if mode in ("before", "plain", "wrap"):
                        violations.append(
                            Violation(
                                "forbidden_validator_mode",
                                surface,
                                f"{location}:{ann.__qualname__}.{vname}",
                                f"@field_validator(mode={mode!r}) can bypass strict type/extra validation",
                            )
                        )
                    extra_callables.append(dec.func)
                for vname, dec in decs.model_validators.items():
                    mode = getattr(dec.info, "mode", None)
                    if mode in ("before", "wrap"):
                        violations.append(
                            Violation(
                                "forbidden_validator_mode",
                                surface,
                                f"{location}:{ann.__qualname__}.{vname}",
                                f"@model_validator(mode={mode!r}) can bypass strict type/extra validation",
                            )
                        )
                    extra_callables.append(dec.func)
                for vname, dec in decs.root_validators.items():
                    violations.append(
                        Violation(
                            "forbidden_validator_mode",
                            surface,
                            f"{location}:{ann.__qualname__}.{vname}",
                            "Legacy root_validator is forbidden on strict typed models",
                        )
                    )
                    extra_callables.append(dec.func)
                for dec in decs.model_serializers.values():
                    extra_callables.append(dec.func)
                for dec in decs.field_serializers.values():
                    extra_callables.append(dec.func)
                for dec in getattr(decs, "computed_fields", {}).values():
                    fn = getattr(dec, "func", None)
                    if fn is not None:
                        extra_callables.append(fn)
        else:
            # Output / returned model: still audit ALL validators & serializers (A5!)
            decs = getattr(ann, "__pydantic_decorators__", None)
            if decs is not None:
                for attr in ("field_validators", "model_validators", "field_serializers", "model_serializers", "computed_fields"):
                    for dec in getattr(decs, attr, {}).values():
                        fn = getattr(dec, "func", None)
                        if fn is not None:
                            extra_callables.append(fn)

        # Audit callable model_config['json_schema_extra'] & alias_generator as UNAUTHENTICATED OpenAPI hooks (P0-7, P0-8)!
        jse = ann.model_config.get("json_schema_extra")
        if callable(jse):
            hook_sink.append(jse)
        ag = ann.model_config.get("alias_generator")
        if callable(ag):
            hook_sink.append(ag)
        elif ag is not None:
            for ag_attr in ("alias", "validation_alias", "serialization_alias"):
                ag_fn = getattr(ag, ag_attr, None)
                if callable(ag_fn):
                    hook_sink.append(ag_fn)

        # Walk every field annotation, default_factory, callable json_schema_extra & discriminator (A6, P0-7, P0-8!)
        for fname, finfo in ann.model_fields.items():
            floc = f"{location}.{ann.__qualname__}.{fname}"
            if callable(getattr(finfo, "default_factory", None)):
                extra_callables.append(finfo.default_factory)
            if callable(getattr(finfo, "json_schema_extra", None)):
                hook_sink.append(finfo.json_schema_extra)
            if finfo.discriminator is not None:
                _audit_discriminator(finfo.discriminator, extra_callables)
            for meta in finfo.metadata:
                _audit_metadata_item(
                    meta,
                    strict_input=strict_input,
                    forbid_all_validators=forbid_all_validators,
                    surface=surface,
                    location=floc,
                    extra_callables=extra_callables,
                    violations=violations,
                    openapi_hooks=openapi_hooks,
                )
            _audit_annotation_tree(
                finfo.annotation,
                strict_input=strict_input,
                forbid_all_validators=forbid_all_validators,
                surface=surface,
                location=floc,
                index=index,
                extra_callables=extra_callables,
                violations=violations,
                seen=seen,
                openapi_hooks=openapi_hooks,
            )
        # Walk @computed_field hooks & return types (OpenAPI schema runs json_schema_extra + return_type unauthenticated!) (LA P0-8)
        for cfname, cfinfo in getattr(ann, "model_computed_fields", {}).items():
            cfloc = f"{location}.{ann.__qualname__}.{cfname}"
            cf_jse = getattr(cfinfo, "json_schema_extra", None)
            if callable(cf_jse):
                hook_sink.append(cf_jse)
            cf_ret = getattr(cfinfo, "return_type", None)
            if cf_ret is not None and cf_ret is not inspect.Parameter.empty:
                _audit_annotation_tree(
                    cf_ret,
                    strict_input=False,
                    forbid_all_validators=False,
                    surface=surface,
                    location=cfloc,
                    index=index,
                    extra_callables=extra_callables,
                    violations=violations,
                    seen=seen,
                    openapi_hooks=openapi_hooks,
                )
        return

    # 8. User-defined Response subclass or custom class annotation (A5, B1, P0-7, P0-8)
    if inspect.isclass(ann):
        mod = getattr(ann, "__module__", "")
        if not _is_framework_or_stdlib_module(mod):
            extra_callables.append(ann)
            _collect_json_schema_hooks_from_type(ann, hook_sink)
            # Reject custom `__get_pydantic_core_schema__` on custom field types under strict input / member_surface!
            if strict_input or forbid_all_validators:
                for base in ann.__mro__:
                    if _is_framework_or_stdlib_module(getattr(base, "__module__", "")):
                        continue
                    if "__get_pydantic_core_schema__" in base.__dict__:
                        violations.append(
                            Violation(
                                "forbidden_custom_pydantic_schema",
                                surface,
                                f"{location}:{base.__qualname__}.__get_pydantic_core_schema__",
                                f"Custom __get_pydantic_core_schema__ on field type {base.__qualname__} is forbidden",
                            )
                        )
            # Check dataclass / TypedDict / NamedTuple fields, OpenAPI hooks, strict extra='forbid', & dataclass default_factory (P0-7, R2 P0-8, LA P0-8)
            is_namedtuple = issubclass(ann, tuple) and hasattr(ann, "_fields")
            is_td = typing.is_typeddict(ann)
            is_dc = dataclasses.is_dataclass(ann)
            if is_td or is_dc:
                cfg = getattr(ann, "__pydantic_config__", None)
                if isinstance(cfg, dict):
                    jse = cfg.get("json_schema_extra")
                    if callable(jse):
                        hook_sink.append(jse)
                    ag = cfg.get("alias_generator")
                    if callable(ag):
                        hook_sink.append(ag)
                    elif ag is not None:
                        for ag_attr in ("alias", "validation_alias", "serialization_alias"):
                            ag_fn = getattr(ag, ag_attr, None)
                            if callable(ag_fn):
                                hook_sink.append(ag_fn)
                if strict_input and not (isinstance(cfg, dict) and cfg.get("extra") == "forbid"):
                    kind_lbl = "TypedDict" if is_td else "dataclass"
                    violations.append(
                        Violation(
                            "missing_extra_forbid",
                            surface,
                            f"{location}:{ann.__module__}.{ann.__qualname__}",
                            f"Strict input {kind_lbl} {ann.__qualname__} must declare ConfigDict(extra='forbid')",
                        )
                    )
            if is_dc:
                for df in dataclasses.fields(ann):
                    if df.default_factory is not dataclasses.MISSING and callable(df.default_factory):
                        extra_callables.append(df.default_factory)
            if is_dc or is_td or is_namedtuple:
                try:
                    hints = typing.get_type_hints(ann, include_extras=True)
                except Exception:
                    hints = {}
                for fname, ftype in hints.items():
                    _audit_annotation_tree(
                        ftype,
                        strict_input=strict_input,
                        forbid_all_validators=forbid_all_validators,
                        surface=surface,
                        location=f"{location}.{ann.__qualname__}.{fname}",
                        index=index,
                        extra_callables=extra_callables,
                        violations=violations,
                        seen=seen,
                        openapi_hooks=openapi_hooks,
                    )


def _audit_discriminator(disc: Any, extra_callables: list[Any]) -> None:
    if isinstance(disc, Discriminator):
        if callable(disc.discriminator):
            extra_callables.append(disc.discriminator)
    elif callable(disc):
        extra_callables.append(disc)


def _audit_metadata_item(
    meta: Any,
    *,
    strict_input: bool,
    forbid_all_validators: bool,
    surface: str,
    location: str,
    extra_callables: list[Any],
    violations: list[Violation],
    openapi_hooks: list[Any] | None = None,
) -> None:
    tname = type(meta).__name__
    hook_sink = openapi_hooks if openapi_hooks is not None else extra_callables
    # Discriminator(fn) inside Annotated or Field(discriminator=...) (A6)
    if isinstance(meta, Discriminator):
        _audit_discriminator(meta, extra_callables)
        return
    # Reject pydantic.types.Json metadata on strict_input (P0-8)
    if strict_input and tname == "Json" and getattr(type(meta), "__module__", "").startswith("pydantic"):
        violations.append(
            Violation(
                "untyped_input_field",
                surface,
                location,
                "Strict typed input forbids untyped pydantic.Json metadata",
            )
        )
    # FieldInfo inside Annotated
    if callable(getattr(meta, "default_factory", None)):
        extra_callables.append(meta.default_factory)
    if callable(getattr(meta, "json_schema_extra", None)):
        hook_sink.append(meta.json_schema_extra)
    if hasattr(meta, "discriminator") and meta.discriminator is not None:
        _audit_discriminator(meta.discriminator, extra_callables)
    if hasattr(meta, "metadata") and isinstance(meta.metadata, list):
        for sub in meta.metadata:
            _audit_metadata_item(
                sub,
                strict_input=strict_input,
                forbid_all_validators=forbid_all_validators,
                surface=surface,
                location=location,
                extra_callables=extra_callables,
                violations=violations,
                openapi_hooks=openapi_hooks,
            )
    # Pydantic functional validators / serializers
    if tname in ("BeforeValidator", "PlainValidator", "WrapValidator", "AfterValidator", "PlainSerializer", "WrapSerializer"):
        fn = getattr(meta, "func", None)
        if fn is not None:
            extra_callables.append(fn)
        if forbid_all_validators and tname in ("BeforeValidator", "PlainValidator", "WrapValidator", "AfterValidator"):
            violations.append(
                Violation(
                    "forbidden_member_surface_validator",
                    surface,
                    location,
                    f"{tname} is forbidden on member_surface parameter before BUTTONS guard",
                )
            )
        elif strict_input and tname in ("BeforeValidator", "PlainValidator", "WrapValidator"):
            violations.append(
                Violation(
                    "forbidden_validator_mode",
                    surface,
                    location,
                    f"{tname} can bypass strict input type/extra validation",
                )
            )
        return
    # Custom metadata defining `__get_pydantic_core_schema__`
    custom_hook = getattr(type(meta), "__get_pydantic_core_schema__", None)
    if custom_hook is not None and not _is_framework_or_stdlib_module(getattr(type(meta), "__module__", "")):
        extra_callables.append(type(meta))
        if strict_input or forbid_all_validators:
            violations.append(
                Violation(
                    "forbidden_custom_pydantic_schema",
                    surface,
                    location,
                    f"Custom Pydantic core schema metadata {type(meta).__qualname__} is forbidden",
                )
            )
    # Custom metadata defining `__get_pydantic_json_schema__` / `__modify_schema__` (runs on unauthenticated /openapi.json!) (P0-8)
    if not _is_framework_or_stdlib_module(getattr(type(meta), "__module__", "")):
        _collect_json_schema_hooks_from_type(type(meta), hook_sink)
        if inspect.isclass(meta):
            _collect_json_schema_hooks_from_type(meta, hook_sink)


# ---------------------------------------------------------------------------
# Member Surface `BUTTONS` Guard Verification (B2)
# ---------------------------------------------------------------------------

def _audit_member_buttons_guard(
    finfo: FunctionInfo,
    index: PackageIndex,
    surface: str,
    *,
    dependant: Any = None,
    ep: Any = None,
) -> list[Violation]:
    """Enforce B2 & P0-10 on `member_surface` (`ride_back_answer`):
    1. First executable statement MUST be `if <required_path_param> not in ride_back.BUTTONS: raise HTTPException(4xx, <literal>)`.
    2. Guarded param MUST be a required path parameter with NO default value (rejects dummy `gate="yes"`).
    3. No non-framework endpoint decorator wrapping the handler before the guard.
    4. No mutation of `ride_back.BUTTONS` (assignment, deletion, OR mutating method like `.setdefault`/`.update`).
    5. Raised exception MUST resolve canonically to `fastapi.HTTPException` or `starlette.exceptions.HTTPException`.
    6. Every argument to `HTTPException(...)` MUST be a compile-time constant literal (no sink calls!).
    7. Guard body MUST raise (never return a shadowed `*Response`).
    """
    violations: list[Violation] = []
    loc = f"{finfo.qualname}:{finfo.lineno}"
    if isinstance(finfo.node, ast.Lambda):
        violations.append(Violation("invalid_buttons_guard", surface, loc, "Lambda cannot guard member_surface"))
        return violations

    # Reject any non-framework wrapper decorator on a member_surface endpoint (runs pre-guard!) (P0-10)
    if ep is not None and getattr(ep, "__wrapped__", None) is not None:
        violations.append(
            Violation(
                "forbidden_member_surface_decorator",
                surface,
                loc,
                "member_surface handler may not be wrapped by a decorator that runs before the BUTTONS guard",
            )
        )
    if isinstance(finfo.node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        mod_env_dec = index.get_module_env(finfo.module)
        for dec in finfo.node.decorator_list:
            # Allow only canonical FastAPI/APIRouter route registration decorators (e.g. `@app.post(...)`, `@router.post(...)`)
            dec_is_route_reg = (
                isinstance(dec, ast.Call)
                and isinstance(dec.func, ast.Attribute)
                and dec.func.attr in ("get", "post", "put", "patch", "delete", "api_route")
            )
            if not dec_is_route_reg:
                dv = _eval_expr_val(dec, mod_env_dec, index, finfo.module)
                if not (dv.targets and all(t.kind == "external" for t in dv.targets)):
                    violations.append(
                        Violation(
                            "forbidden_member_surface_decorator",
                            surface,
                            f"{finfo.qualname}:{dec.lineno}",
                            f"Non-route decorator '@{ast.unparse(dec)}' is forbidden on member_surface handler",
                        )
                    )

    stmts = list(finfo.node.body)
    # Strip docstring
    if stmts and isinstance(stmts[0], ast.Expr) and isinstance(stmts[0].value, ast.Constant) and isinstance(stmts[0].value.value, str):
        stmts = stmts[1:]
    if not stmts or not isinstance(stmts[0], ast.If):
        violations.append(
            Violation(
                "missing_buttons_guard",
                surface,
                loc,
                "First statement of member_surface handler must be `if word not in ride_back.BUTTONS: raise HTTPException(...)`",
            )
        )
        return violations

    guard = stmts[0]
    mod_info = index.modules.get(finfo.module)
    mod_env = index.get_module_env(finfo.module)
    assigned_mod_names = (
        set(mod_info.assigned_names) | {n for n, _ in mod_info.module_assigns}
        if mod_info
        else set()
    )
    defined_mod_names = set(mod_info.local_defs if mod_info else ()) | set(mod_info.class_short if mod_info else ())

    def _is_unshadowed_name(name: str) -> bool:
        return (
            name not in assigned_mod_names
            and name not in defined_mod_names
            and name not in finfo.params
            and name not in finfo.kwonly_params
        )

    # Determine required (no-default) path parameters so a dummy defaulted param (`gate="yes"`) cannot satisfy the guard (P0-10)!
    n_pos = len(finfo.params)
    n_defs = len(finfo.node.args.defaults)
    defaulted_params: set[str] = set(finfo.params[n_pos - n_defs :]) if n_defs > 0 else set()
    for kw_p, kw_d in zip(finfo.kwonly_params, finfo.node.args.kw_defaults):
        if kw_d is not None:
            defaulted_params.add(kw_p)
    path_param_names: set[str] = (
        {getattr(mf, "name", "") for mf in (getattr(dependant, "path_params", ()) or ())}
        if dependant is not None
        else set(finfo.params)
    )
    required_path_params = path_param_names - defaulted_params

    # Verify test is `<required_path_param> not in <strictly canonical packages.spine.ride_back>.BUTTONS` (P0-8, P0-10)
    test = guard.test
    canonical_buttons = False
    rb_alias_name: str | None = None
    guarded_param: str | None = None
    if (
        isinstance(test, ast.Compare)
        and len(test.ops) == 1
        and isinstance(test.ops[0], ast.NotIn)
        and len(test.comparators) == 1
        and isinstance(test.left, ast.Name)
        and test.left.id in finfo.params
        and test.left.id in required_path_params
        and ("word" not in required_path_params or test.left.id == "word")
        and mod_info is not None
    ):
        guarded_param = test.left.id
        comp = test.comparators[0]
        if isinstance(comp, ast.Attribute) and comp.attr == "BUTTONS" and isinstance(comp.value, ast.Name):
            aliases = mod_info.alias_map.get(comp.value.id, set())
            if (
                aliases
                and _is_unshadowed_name(comp.value.id)
                and all(
                    (imod == "packages.spine.ride_back" and isym is None)
                    or (imod == "packages.spine" and isym == "ride_back")
                    for imod, isym in aliases
                )
            ):
                canonical_buttons = True
                rb_alias_name = comp.value.id
        elif isinstance(comp, ast.Name) and comp.id == "BUTTONS":
            aliases = mod_info.alias_map.get("BUTTONS", set())
            if (
                aliases
                and _is_unshadowed_name("BUTTONS")
                and all(imod == "packages.spine.ride_back" and isym == "BUTTONS" for imod, isym in aliases)
            ):
                canonical_buttons = True
    if not canonical_buttons or guarded_param is None:
        violations.append(
            Violation(
                "invalid_buttons_guard",
                surface,
                loc,
                f"Expected `if word not in ride_back.BUTTONS:` strictly bound to required non-defaulted path param and packages.spine.ride_back.BUTTONS, got `{ast.unparse(test)}`",
            )
        )
        return violations

    # Reject ANY module/function-level attribute/subscript mutation OR mutating method call on `ride_back` / `BUTTONS` (R2 P0-8, P0-10)!
    if mod_info is not None:
        protected_roots: set[str] = set()
        protected_buttons_names: set[str] = set()
        if rb_alias_name is not None:
            protected_roots.add(rb_alias_name)
        for al_name, al_pairs in mod_info.alias_map.items():
            if any(
                (imod == "packages.spine.ride_back" and isym is None)
                or (imod == "packages.spine" and isym == "ride_back")
                for imod, isym in al_pairs
            ):
                protected_roots.add(al_name)
            if any(imod == "packages.spine.ride_back" and isym == "BUTTONS" for imod, isym in al_pairs):
                protected_buttons_names.add(al_name)
        _MUTATING_METHODS = frozenset({"setdefault", "update", "add", "append", "extend", "insert", "pop", "popitem", "clear", "remove", "discard"})
        if protected_roots or protected_buttons_names:
            for node in ast.walk(mod_info.tree):
                mut_targets: list[ast.AST] = []
                if isinstance(node, ast.Assign):
                    mut_targets.extend(node.targets)
                elif isinstance(node, (ast.AnnAssign, ast.AugAssign)):
                    mut_targets.append(node.target)
                elif isinstance(node, ast.Delete):
                    mut_targets.extend(node.targets)
                for mt in mut_targets:
                    if isinstance(mt, (ast.Attribute, ast.Subscript)):
                        root_mt: ast.AST = mt
                        while isinstance(root_mt, (ast.Attribute, ast.Subscript)):
                            root_mt = root_mt.value
                        if isinstance(root_mt, ast.Name) and (root_mt.id in protected_roots or root_mt.id in protected_buttons_names):
                            violations.append(
                                Violation(
                                    "mutated_buttons_guard_target",
                                    surface,
                                    f"{finfo.module}:{getattr(node, 'lineno', 0)}",
                                    f"Mutation of '{ast.unparse(mt)}' invalidates member_surface BUTTONS guard",
                                )
                            )
                            return violations
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in _MUTATING_METHODS:
                    def _is_rb_buttons_expr(expr: ast.AST) -> bool:
                        return (
                            isinstance(expr, ast.Attribute)
                            and expr.attr == "BUTTONS"
                            and isinstance(expr.value, ast.Name)
                            and expr.value.id in protected_roots
                        ) or (isinstance(expr, ast.Name) and expr.id in protected_buttons_names)

                    if (
                        _is_rb_buttons_expr(node.func.value)
                        or any(_is_rb_buttons_expr(a) for a in node.args)
                        or any(_is_rb_buttons_expr(kw.value) for kw in node.keywords)
                    ):
                        violations.append(
                            Violation(
                                "mutated_buttons_guard_target",
                                surface,
                                f"{finfo.module}:{getattr(node, 'lineno', 0)}",
                                f"In-place mutation '{ast.unparse(node)}' invalidates member_surface BUTTONS guard",
                            )
                        )
                        return violations

    # Verify body is a single `raise HTTPException(...)` with NO `from ...` cause (P0-8)!
    if len(guard.body) != 1 or not isinstance(guard.body[0], ast.Raise) or not isinstance(guard.body[0].exc, ast.Call):
        violations.append(
            Violation(
                "invalid_buttons_guard",
                surface,
                loc,
                "BUTTONS guard body must be a single `raise HTTPException(4xx, <literal>)` statement",
            )
        )
        return violations
    if guard.body[0].cause is not None:
        violations.append(
            Violation(
                "invalid_buttons_guard_cause",
                surface,
                f"{finfo.qualname}:{guard.body[0].lineno}",
                "BUTTONS guard `raise HTTPException(...)` must not carry a `from ...` cause expression",
            )
        )
        return violations

    exc_call = guard.body[0].exc
    exc_val = _eval_expr_val(exc_call.func, mod_env, index, finfo.module)
    _CANONICAL_HTTP_EXC = frozenset({
        "fastapi.HTTPException",
        "fastapi.exceptions.HTTPException",
        "starlette.exceptions.HTTPException",
    })
    exc_root: ast.AST = exc_call.func
    while isinstance(exc_root, ast.Attribute):
        exc_root = exc_root.value
    exc_func_unshadowed = isinstance(exc_root, ast.Name) and _is_unshadowed_name(exc_root.id)
    canonical_http_exc = (
        bool(exc_val.targets)
        and exc_func_unshadowed
        and all(t.kind == "external" and t.name in _CANONICAL_HTTP_EXC for t in exc_val.targets)
    )
    if not canonical_http_exc:
        violations.append(
            Violation(
                "shadowed_http_exception",
                surface,
                f"{finfo.qualname}:{exc_call.lineno}",
                f"BUTTONS guard must raise canonical fastapi/starlette HTTPException, got `{ast.unparse(exc_call.func)}`",
            )
        )
        return violations

    # Every positional & keyword argument must be a pure constant literal (no sink calls like `detail=sink(word)`!)
    def _is_pure_literal(node: ast.AST) -> bool:
        if isinstance(node, ast.Constant):
            return True
        if isinstance(node, ast.Name):
            # Allow pure constant module string (must NOT be a parameter!)
            if node.id in finfo.params or node.id in finfo.kwonly_params:
                return False
            return not mod_env.get(node.id, _TOP_VAR).strs.is_top
        return False

    for arg in exc_call.args:
        if not _is_pure_literal(arg):
            violations.append(
                Violation(
                    "non_literal_buttons_guard_arg",
                    surface,
                    f"{finfo.qualname}:{exc_call.lineno}",
                    f"BUTTONS guard HTTPException argument must be a literal constant, got `{ast.unparse(arg)}`",
                )
            )
    for kw in exc_call.keywords:
        if kw.arg is None or not _is_pure_literal(kw.value):
            violations.append(
                Violation(
                    "non_literal_buttons_guard_arg",
                    surface,
                    f"{finfo.qualname}:{exc_call.lineno}",
                    f"BUTTONS guard HTTPException keyword argument must be a literal constant, got `{ast.unparse(kw.value)}`",
                )
            )

    # Verify status code is a 4xx refusal
    status_node: ast.AST | None = exc_call.args[0] if exc_call.args else next(
        (kw.value for kw in exc_call.keywords if kw.arg == "status_code"), None
    )
    if not (isinstance(status_node, ast.Constant) and isinstance(status_node.value, int) and 400 <= status_node.value < 500):
        violations.append(
            Violation(
                "invalid_buttons_guard_status",
                surface,
                f"{finfo.qualname}:{exc_call.lineno}",
                "BUTTONS guard HTTPException must carry a literal 4xx status code",
            )
        )
    return violations


# ---------------------------------------------------------------------------
# FastAPI / Starlette App & Route Walker (A1-A7, B1-B2)
# ---------------------------------------------------------------------------

def _flatten_dependencies_in_execution_order(dependant: Any) -> list[Any]:
    """Return FastAPI Dependant callables in exact runtime post-order execution sequence (A7).

    In FastAPI, a dependency's sub-dependencies execute BEFORE the dependency itself,
    and sibling dependencies execute left-to-right (router deps -> route deps -> param deps).
    """
    ordered: list[Any] = []
    for sub in getattr(dependant, "dependencies", ()) or ():
        ordered.extend(_flatten_dependencies_in_execution_order(sub))
        ordered.append(sub)
    return ordered


def _is_canonical_operator_gate(dep_call: Any, index: PackageIndex) -> bool:
    """True iff `dep_call` is canonical `packages.spine.api.session.require_operator`."""
    q = _callable_qualname(dep_call)
    return q == CANONICAL_OPERATOR_AUTH


def _extract_wrapped_middleware_objs(obj: Any) -> list[Any]:
    """Extract instantiated middleware wrappers from Starlette Route.app / Mount.app / Router.middleware_stack (A2, P0-6, LA P0-9)."""
    found: list[Any] = []
    seen: set[int] = set()
    queue: list[Any] = [obj] if obj is not None else []
    while queue:
        cur = queue.pop(0)
        if cur is None or id(cur) in seen:
            continue
        seen.add(id(cur))
        # Stop when reaching a Router/FastAPI sub-app or EXACT StaticFiles (never subclasses!)
        if hasattr(cur, "routes") or type(cur) is StaticFiles:
            continue
        cls = type(cur)
        cmod = getattr(cls, "__module__", "")
        if isinstance(cur, functools.partial):
            found.append(cur)
            for nxt in (cur.func, *cur.args, *(cur.keywords or {}).values()):
                if nxt is not None and id(nxt) not in seen and (callable(nxt) or hasattr(nxt, "app") or hasattr(nxt, "routes")):
                    queue.append(nxt)
            continue
        if inspect.ismethod(cur):
            found.append(cur)
            self_obj = getattr(cur, "__self__", None)
            if self_obj is not None and id(self_obj) not in seen:
                queue.append(self_obj)
            continue
        if not _is_framework_or_stdlib_module(cmod):
            found.append(cur)
        elif getattr(cur, "dispatch_func", None) is not None:
            found.append(cur)
        elif inspect.isfunction(cur) and getattr(cur, "__closure__", None):
            if cmod == "starlette.routing" and getattr(cur, "__name__", "") == "app":
                continue
            found.append(cur)
            for cell in getattr(cur, "__closure__", None) or ():
                try:
                    val = cell.cell_contents
                except ValueError:
                    continue
                if val is not None and id(val) not in seen and (callable(val) or hasattr(val, "app") or hasattr(val, "routes")):
                    queue.append(val)
        nxt = getattr(cur, "app", None)
        if nxt is not None and nxt is not cur and id(nxt) not in seen:
            queue.append(nxt)
    return found


def _unwrap_mount_chain(mount: Mount) -> tuple[list[Any], list[Any]]:
    """Unwrap arbitrary `.app`/`._base_app`/`__dict__`/`__slots__`/closure/`partial` ASGI chains on a `Mount` (P0-6, R2 P0-7, LA P0-9).

    Returns `(middleware_wrappers, found_sub_apps)` so ANY middleware/dispatcher wrapping ONE OR MORE
    `routes`-bearing sub-apps or `StaticFiles` subclasses audits EVERY middleware wrapper AND EVERY inner sub-app!
    """
    wrappers: list[Any] = []
    seen: set[int] = set()
    innermost: Any = getattr(mount, "_base_app", None) or getattr(mount, "app", None)
    found_sub_apps: list[Any] = []
    found_sub_app_ids: set[int] = set()
    queue: list[Any] = []
    for seed in (getattr(mount, "app", None), getattr(mount, "_base_app", None)):
        if seed is not None:
            queue.append(seed)

    while queue:
        cur = queue.pop(0)
        if cur is None or isinstance(cur, (str, bytes, int, float, bool)):
            continue
        cid = id(cur)
        if cid in seen:
            continue
        seen.add(cid)
        if hasattr(cur, "routes"):
            if cid not in found_sub_app_ids:
                found_sub_app_ids.add(cid)
                found_sub_apps.append(cur)
            continue
        if type(cur) is StaticFiles:
            if not found_sub_apps:
                innermost = cur
            continue
        cls = type(cur)
        cmod = getattr(cls, "__module__", "")
        if (
            not _is_framework_or_stdlib_module(cmod)
            or getattr(cur, "dispatch_func", None) is not None
            or isinstance(cur, functools.partial)
            or inspect.isfunction(cur)
            or inspect.ismethod(cur)
        ):
            wrappers.append(cur)
            if not found_sub_apps and not hasattr(innermost, "routes") and type(innermost) is not StaticFiles:
                innermost = cur

        # 1. Standard ASGI wrapper attributes
        for attr in ("_base_app", "app"):
            nxt = getattr(cur, attr, None)
            if nxt is not None and id(nxt) not in seen:
                queue.append(nxt)
        # 2. functools.partial wrapped ASGI app / middleware
        if isinstance(cur, functools.partial):
            for nxt in (cur.func, *cur.args, *(cur.keywords or {}).values()):
                if nxt is not None and id(nxt) not in seen:
                    queue.append(nxt)
        # 3. Closure-wrapped ASGI function (`def mw(s, r, send): return sub(s, r, send)`)
        if inspect.isfunction(cur) or inspect.ismethod(cur):
            if inspect.ismethod(cur):
                self_obj = getattr(cur, "__self__", None)
                if self_obj is not None and id(self_obj) not in seen:
                    queue.append(self_obj)
            fn = cur.__func__ if inspect.ismethod(cur) else cur
            wrapped = getattr(fn, "__wrapped__", None)
            if wrapped is not None and id(wrapped) not in seen:
                queue.append(wrapped)
            for cell in getattr(fn, "__closure__", None) or ():
                try:
                    val = cell.cell_contents
                except ValueError:
                    continue
                if val is not None and id(val) not in seen and (
                    hasattr(val, "routes") or callable(val) or isinstance(val, (list, tuple, dict, functools.partial))
                ):
                    queue.append(val)
        # 3b. Containers (`list`, `tuple`, `set`, `frozenset`, `dict`) holding wrapped sub-apps or holders (P0-9)
        if isinstance(cur, (list, tuple, set, frozenset)):
            for item in cur:
                if item is not None and not isinstance(item, (str, bytes, int, float, bool, types.ModuleType)) and id(item) not in seen:
                    queue.append(item)
            continue
        if isinstance(cur, dict):
            for v in cur.values():
                if v is not None and not isinstance(v, (str, bytes, int, float, bool, types.ModuleType)) and id(v) not in seen:
                    queue.append(v)
            continue
        # 4. Instance `__dict__` and ALL `__slots__` across MRO (including non-callable boxes like `Box(sub_evil)`) (R2 P0-7, P0-9!)
        if not inspect.isclass(cur) and not inspect.isfunction(cur) and not inspect.ismethod(cur) and not isinstance(cur, types.ModuleType):
            inst_d = getattr(cur, "__dict__", None)
            if isinstance(inst_d, dict):
                for v in inst_d.values():
                    if v is not None and not isinstance(v, (str, bytes, int, float, bool, types.ModuleType)) and id(v) not in seen:
                        queue.append(v)
            for base in cls.__mro__:
                slots = getattr(base, "__slots__", ())
                if isinstance(slots, str):
                    slots = (slots,)
                for sname in slots:
                    try:
                        val = getattr(cur, sname)
                    except AttributeError:
                        continue
                    if val is not None and not isinstance(val, (str, bytes, int, float, bool, types.ModuleType)) and id(val) not in seen:
                        queue.append(val)

    return wrappers, (found_sub_apps if found_sub_apps else ([innermost] if innermost is not None else []))


def _is_stock_build_middleware_stack(fn: Any) -> bool:
    """Exact identity check for stock Starlette/FastAPI `build_middleware_stack` (P0-9)."""
    raw = fn.__func__ if inspect.ismethod(fn) else fn
    return raw is Starlette.build_middleware_stack or raw is FastAPI.build_middleware_stack


def _audit_strict_raw_operator_route(
    finfo: FunctionInfo,
    index: PackageIndex,
    surface: str,
) -> list[Violation]:
    """Soundly verify an AUDITED_STRICT_RAW_OPERATOR_ROUTES handler unconditionally calls
    `packages.spine.triage.handoff.parse_body(...)` at top level and runs zero actions or
    unauthorized writes before `parse_body` executes (including inside pre-helpers and call args!) (P1-1, LA P1-1).
    """
    loc = f"{finfo.qualname}:{finfo.lineno}"
    if isinstance(finfo.node, ast.Lambda):
        return [Violation("unverified_strict_raw_operator_route", surface, loc, "Lambda cannot be an audited strict raw operator route")]
    mod_env = index.get_module_env(finfo.module)
    stmts = list(finfo.node.body)
    if stmts and isinstance(stmts[0], ast.Expr) and isinstance(stmts[0].value, ast.Constant) and isinstance(stmts[0].value.value, str):
        stmts = stmts[1:]
    # Unwrap a single outer `try: ... except ...:` block (as used by console_handoff_ratify/revoke/claim)
    outer_try_handlers: list[ast.ExceptHandler] = []
    outer_try_finalbody: list[ast.stmt] = []
    if len(stmts) == 1 and isinstance(stmts[0], (ast.Try, *_TRY_STAR_TYPE)):
        outer_try_handlers = list(stmts[0].handlers)
        outer_try_finalbody = list(stmts[0].finalbody)
        stmts = list(stmts[0].body)

    def _extract_top_level_call(st: ast.stmt) -> ast.Call | None:
        expr: ast.AST | None = None
        if isinstance(st, ast.Expr):
            expr = st.value
        elif isinstance(st, (ast.Assign, ast.AnnAssign)):
            expr = st.value
        if isinstance(expr, ast.Await):
            expr = expr.value
        return expr if isinstance(expr, ast.Call) else None

    def _root_name(expr: ast.AST) -> str | None:
        cur = expr
        while isinstance(cur, ast.Attribute):
            cur = cur.value
        return cur.id if isinstance(cur, ast.Name) else None

    shadowed_names: set[str] = set()
    parse_idx: int | None = None
    parse_call: ast.Call | None = None
    for idx_st, st in enumerate(stmts):
        call = _extract_top_level_call(st)
        if call is not None:
            rname = _root_name(call.func)
            if rname is None or rname not in shadowed_names:
                fv = _eval_expr_val(call.func, mod_env, index, finfo.module)
                if fv.targets and all(
                    t.kind == "func" and t.name == "packages.spine.triage.handoff.parse_body"
                    for t in fv.targets
                ):
                    parse_idx = idx_st
                    parse_call = call
                    break
        # An unconditional `parse_body` cannot follow an unconditional `return`/`raise`
        if isinstance(st, (ast.Return, ast.Raise)):
            break
        # Track names rebound before `parse_body` so local shadowing cannot spoof `parse_body`
        for n in ast.walk(st):
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
                shadowed_names.add(n.id)

    if parse_idx is None or parse_call is None:
        return [
            Violation(
                "unverified_strict_raw_operator_route",
                surface,
                loc,
                "Audited strict raw operator route must unconditionally call packages.spine.triage.handoff.parse_body() at top level",
            )
        ]

    # Trace EVERY statement strictly before `parse_body`, EVERY argument expression evaluated by
    # `parse_body(...)` itself, and any outer `try` exception/finally handlers under strict no-action rules!
    pre_body: list[ast.stmt] = list(stmts[:parse_idx])
    for arg in parse_call.args:
        pre_body.append(ast.Expr(value=arg))
    for kw in parse_call.keywords:
        pre_body.append(ast.Expr(value=kw.value))
    if outer_try_handlers or outer_try_finalbody:
        pre_body = [
            ast.Try(
                body=pre_body or [ast.Pass()],
                handlers=outer_try_handlers,
                orelse=[],
                finalbody=outer_try_finalbody,
            )
        ]
    if not pre_body:
        return []

    syn_node: ast.FunctionDef | ast.AsyncFunctionDef
    if isinstance(finfo.node, ast.AsyncFunctionDef):
        syn_node = ast.AsyncFunctionDef(
            name=f"{finfo.node.name}__pre_parse_body",
            args=finfo.node.args,
            body=pre_body,
            decorator_list=[],
            returns=None,
            lineno=finfo.lineno,
            col_offset=0,
        )
    else:
        syn_node = ast.FunctionDef(
            name=f"{finfo.node.name}__pre_parse_body",
            args=finfo.node.args,
            body=pre_body,
            decorator_list=[],
            returns=None,
            lineno=finfo.lineno,
            col_offset=0,
        )
    syn_finfo = FunctionInfo(
        qualname=f"{finfo.qualname}.<pre_parse_body>",
        module=finfo.module,
        node=syn_node,
        params=finfo.params,
        kwonly_params=finfo.kwonly_params,
        vararg=finfo.vararg,
        kwarg=finfo.kwarg,
        lineno=finfo.lineno,
        owner_class=finfo.owner_class,
    )
    pre_tracer = SurfaceTracer(
        index,
        surface=f"strict_raw_pre_parse:{surface}",
        allow_actions=False,
        allowed_writes=PUBLIC_HOOK_ALLOWED_WRITES,
        allow_oidc_net=True,
        allow_operator_scoped=True,
    )
    pre_tracer._analyze_function(syn_finfo)
    pre_tracer.run_to_fixpoint()
    return pre_tracer.violations


def _is_stock_exception_handler(handler: Any) -> bool:
    """Exact identity check for stock FastAPI/Starlette exception handlers (NEVER skip by __module__) (P0-6)."""
    if inspect.ismethod(handler):
        return any(handler.__func__ is stock for stock in _STOCK_EXCEPTION_HANDLERS)
    return any(handler is stock for stock in _STOCK_EXCEPTION_HANDLERS)


def _is_stock_router_default(default_h: Any) -> bool:
    if inspect.ismethod(default_h):
        return default_h.__func__ is StarletteRouter.not_found
    return default_h is StarletteRouter.not_found


def _is_stock_generate_unique_id(fn: Any) -> bool:
    val = getattr(fn, "value", fn)
    return val is None or val is fastapi_default_generate_unique_id


def _is_audited_none_returning_request_dep(d_qual: str, idx: PackageIndex) -> bool:
    """True iff `d_qual` is CANONICAL_STRICT_JSON_DEP and every indexed body strictly returns None (no yield/value)."""
    if d_qual != CANONICAL_STRICT_JSON_DEP:
        return False
    finfos = idx.functions.get(d_qual)
    if not finfos:
        return False
    for finfo in finfos:
        fn_node = finfo.node
        if not isinstance(fn_node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            return False
        stack: list[ast.AST] = list(fn_node.body)
        while stack:
            cur = stack.pop()
            if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
                continue
            if isinstance(cur, (ast.Yield, ast.YieldFrom)):
                return False
            if isinstance(cur, ast.Return):
                if cur.value is not None and not (
                    isinstance(cur.value, ast.Constant) and cur.value.value is None
                ):
                    return False
            stack.extend(ast.iter_child_nodes(cur))
    return True


def _is_strict_basemodel_body_annotation(ann: Any) -> bool:
    """True iff `ann` (unwrapping Annotated/NewType/TypeAliasType/Optional) is a strict BaseModel with extra='forbid' (P0-7)."""
    if ann is None or ann is inspect.Parameter.empty or ann is type(None):
        return False
    supertype = getattr(ann, "__supertype__", None)
    if supertype is not None:
        return _is_strict_basemodel_body_annotation(supertype)
    if _TYPE_ALIAS_TYPE and isinstance(ann, _TYPE_ALIAS_TYPE):
        return _is_strict_basemodel_body_annotation(ann.__value__)
    origin = typing.get_origin(ann)
    args = typing.get_args(ann)
    if origin is typing.Annotated and args:
        return _is_strict_basemodel_body_annotation(args[0])
    if origin in (typing.Union, types.UnionType):
        non_none = [a for a in args if a is not type(None)]
        return bool(non_none) and all(_is_strict_basemodel_body_annotation(a) for a in non_none)
    return inspect.isclass(ann) and issubclass(ann, BaseModel) and ann.model_config.get("extra") == "forbid"


_FRAMEWORK_PLUMBING_ATTRS: frozenset[str] = frozenset({
    "routes",
    "app",
    "_base_app",
    "middleware_stack",
    "router",
    "user_middleware",
    "exception_handlers",
    "dependency_overrides",
    "lifespan_context",
    "on_startup",
    "on_shutdown",
    "default",
    "openapi_schema",
    "state",
    "extra",
    "responses",
    "dependencies",
    "callbacks",
    "default_response_class",
    "route_class",
    "generate_unique_id_function",
    "webhooks",
    "middleware",
})


def _extract_custom_subclass_objects(obj: Any) -> list[Any]:
    """Return `[type(obj), ...]` plus non-framework instance attributes from `__dict__` / `__slots__` (LA2 P0-4)."""
    out: list[Any] = [type(obj)]
    seen: set[int] = {id(obj)}
    queue: list[Any] = []

    def _enqueue(val: Any) -> None:
        if val is None or isinstance(val, (str, bytes, int, float, bool, types.ModuleType)):
            return
        if id(val) in seen:
            return
        seen.add(id(val))
        queue.append(val)

    inst_d = getattr(obj, "__dict__", None)
    if isinstance(inst_d, dict):
        for k, v in inst_d.items():
            if k in _FRAMEWORK_PLUMBING_ATTRS:
                continue
            _enqueue(v)
    for base in type(obj).__mro__:
        if _is_framework_or_stdlib_module(getattr(base, "__module__", "")):
            continue
        slots = getattr(base, "__slots__", ())
        if isinstance(slots, str):
            slots = (slots,)
        for sname in slots:
            if sname in _FRAMEWORK_PLUMBING_ATTRS:
                continue
            try:
                _enqueue(getattr(obj, sname))
            except AttributeError:
                continue

    while queue:
        cur = queue.pop(0)
        if hasattr(cur, "routes"):
            continue
        if isinstance(cur, (list, tuple, set, frozenset)):
            for item in cur:
                _enqueue(item)
            continue
        if isinstance(cur, dict):
            for v in cur.values():
                _enqueue(v)
            continue
        cmod = getattr(type(cur), "__module__", "")
        if (
            not _is_framework_or_stdlib_module(cmod)
            or callable(cur)
            or isinstance(cur, functools.partial)
        ):
            out.append(cur)
    return out


def _iter_app_routes(
    routes: list[Any],
    prefix: str = "",
    inherited_mw: tuple[Any, ...] = (),
) -> list[tuple[str, Any, tuple[Any, ...]]]:
    """Recursively collect all effective routes, mounts, and per-route/router/mount middleware (A2)."""
    collected: list[tuple[str, Any, tuple[Any, ...]]] = []
    for r in routes:
        r_mw_list: list[Any] = list(getattr(r, "middleware", None) or ())
        # Starlette Route/APIRoute/WebSocketRoute/Mount wraps middleware directly onto `.app`!
        r_app = getattr(r, "app", None)
        if r_app is not None and not isinstance(r, Mount):
            r_mw_list.extend(_extract_wrapped_middleware_objs(r_app))
        # Custom non-framework Route/APIRoute subclass (e.g. overriding `get_route_handler`)!
        if not _is_framework_or_stdlib_module(getattr(type(r), "__module__", "")):
            r_mw_list.extend(_extract_custom_subclass_objects(r))
        r_mw = tuple(r_mw_list)

        # FastAPI 0.140+ `_IncludedRouter`
        if hasattr(r, "effective_route_contexts"):
            orig_router = getattr(r, "original_router", None)
            router_mw_list: list[Any] = list(getattr(orig_router, "middleware", None) or ())
            if orig_router is not None:
                if not _is_framework_or_stdlib_module(getattr(type(orig_router), "__module__", "")):
                    router_mw_list.extend(_extract_custom_subclass_objects(orig_router))
                ms = getattr(orig_router, "middleware_stack", None)
                if ms is not None:
                    router_mw_list.extend(_extract_wrapped_middleware_objs(ms))
            combined_mw = (*inherited_mw, *r_mw, *router_mw_list)
            for ctx in r.effective_route_contexts():
                orig_r = getattr(ctx, "original_route", None)
                orig_mw: list[Any] = list(getattr(orig_r, "middleware", None) or ())
                if orig_r is not None:
                    orig_mw.extend(_extract_wrapped_middleware_objs(getattr(orig_r, "app", None)))
                    if not _is_framework_or_stdlib_module(getattr(type(orig_r), "__module__", "")):
                        orig_mw.extend(_extract_custom_subclass_objects(orig_r))
                star_r = getattr(ctx, "starlette_route", None)
                star_mw: list[Any] = list(getattr(star_r, "middleware", None) or ())
                if star_r is not None:
                    star_mw.extend(_extract_wrapped_middleware_objs(getattr(star_r, "app", None)))
                collected.append((prefix, ctx, (*combined_mw, *orig_mw, *star_mw)))
        elif isinstance(r, Mount):
            mount_mw_unwrapped, sub_apps = _unwrap_mount_chain(r)
            combined_mw = (*inherited_mw, *r_mw, *mount_mw_unwrapped)
            collected.append((prefix, r, combined_mw))
            for sub_app in sub_apps:
                if sub_app is not None and hasattr(sub_app, "routes"):
                    sub_mw: list[Any] = []
                    sub_mw.extend(getattr(sub_app, "user_middleware", None) or ())
                    sub_router = getattr(sub_app, "router", None)
                    if sub_router is not None:
                        sub_mw.extend(getattr(sub_router, "middleware", None) or ())
                        sub_mw.extend(_extract_wrapped_middleware_objs(getattr(sub_router, "middleware_stack", None)))
                    sub_mw.extend(_extract_wrapped_middleware_objs(getattr(sub_app, "middleware_stack", None)))
                    collected.extend(
                        _iter_app_routes(
                            sub_app.routes,
                            prefix=prefix + r.path,
                            inherited_mw=(*combined_mw, *sub_mw),
                        )
                    )
        else:
            collected.append((prefix, r, (*inherited_mw, *r_mw)))
    return collected


def _trace_runtime_objects(
    objects: list[Any],
    index: PackageIndex,
    *,
    surface: str,
    allow_actions: bool,
    allowed_writes: dict[str, WriteRule] | None,
    allow_oidc_net: bool = False,
    allow_understand_net: bool = False,
    allow_operator_scoped: bool = False,
    root_endpoints: set[str] | None = None,
) -> SurfaceTracer:
    tracer = SurfaceTracer(
        index,
        surface=surface,
        allow_actions=allow_actions,
        allowed_writes=allowed_writes,
        allow_oidc_net=allow_oidc_net,
        allow_understand_net=allow_understand_net,
        allow_operator_scoped=allow_operator_scoped,
    )
    if root_endpoints:
        tracer._root_endpoints.update(root_endpoints)
    funcs: set[str] = set()
    classes: set[tuple[str, tuple[str, ...]]] = set()
    seen_ids: set[int] = set()
    for obj in objects:
        _collect_runtime_callables(obj, index, funcs, classes, seen_ids)
    for f in sorted(funcs):
        tracer.seed_function(f)
    for c, bound in sorted(classes):
        tracer.seed_class_all_methods(c, bound)
    tracer.run_to_fixpoint()
    return tracer


def analyze_app(
    target_app: FastAPI,
    *,
    index: PackageIndex | None = None,
) -> AnalysisResult:
    """Audit an entire FastAPI / Starlette app with fail-closed positive closure."""
    idx = index if index is not None else get_spine_index()
    violations: list[Violation] = []
    reachable_modules: set[str] = set()
    routes_checked = 0

    def absorb(tracer: SurfaceTracer) -> None:
        violations.extend(tracer.violations)
        reachable_modules.update(tracer.reachable_modules)

    # Whole-package closed external import audit over every packages.spine.* module (D2, D3, D5)
    violations.extend(audit_whole_spine_imports(idx))

    def audit_app_hooks(cur_app: Any, label: str, seen_apps: set[int]) -> None:
        if id(cur_app) in seen_apps:
            return
        seen_apps.add(id(cur_app))

        # 0. Custom subclass of FastAPI / Starlette / Router (including non-framework instance attributes!) (LA2 P0-4)
        if not _is_framework_or_stdlib_module(getattr(type(cur_app), "__module__", "")):
            absorb(
                _trace_runtime_objects(
                    _extract_custom_subclass_objects(cur_app),
                    idx,
                    surface=f"{label}:app_subclass",
                    allow_actions=False,
                    allowed_writes=PUBLIC_HOOK_ALLOWED_WRITES,
                )
            )

        # 1. `app.openapi` override (A1) & `app.build_middleware_stack` override (P0-9)
        openapi_fn = getattr(cur_app, "openapi", None)
        if openapi_fn is not None and not _is_stock_fastapi_openapi(openapi_fn):
            absorb(
                _trace_runtime_objects(
                    [openapi_fn],
                    idx,
                    surface=f"{label}:openapi",
                    allow_actions=False,
                    allowed_writes=PUBLIC_HOOK_ALLOWED_WRITES,
                )
            )
        bms_fn = getattr(cur_app, "build_middleware_stack", None)
        if bms_fn is not None and not _is_stock_build_middleware_stack(bms_fn):
            absorb(
                _trace_runtime_objects(
                    [bms_fn],
                    idx,
                    surface=f"{label}:build_middleware_stack",
                    allow_actions=False,
                    allowed_writes=PUBLIC_HOOK_ALLOWED_WRITES,
                )
            )

        # 2. `app.dependency_overrides` — NEVER allow overriding require_operator
        overrides = getattr(cur_app, "dependency_overrides", None) or {}
        for orig, replacement in overrides.items():
            if _callable_qualname(orig) == CANONICAL_OPERATOR_AUTH:
                violations.append(
                    Violation(
                        "operator_auth_overridden",
                        f"{label}:dependency_overrides",
                        CANONICAL_OPERATOR_AUTH,
                        "dependency_overrides may not replace require_operator",
                    )
                )
            absorb(
                _trace_runtime_objects(
                    [replacement],
                    idx,
                    surface=f"{label}:dependency_override",
                    allow_actions=False,
                    allowed_writes=PUBLIC_HOOK_ALLOWED_WRITES,
                )
            )

        # 3. App-level & router-level middleware, router.default & generate_unique_id_function (A2, A4, P0-6)
        all_mw: list[Any] = []
        all_mw.extend(getattr(cur_app, "user_middleware", None) or ())
        all_mw.extend(_extract_wrapped_middleware_objs(getattr(cur_app, "middleware_stack", None)))
        app_guid = getattr(cur_app, "generate_unique_id_function", None)
        if app_guid is not None and not _is_stock_generate_unique_id(app_guid):
            all_mw.append(getattr(app_guid, "value", app_guid))
        router = getattr(cur_app, "router", None)
        if router is not None:
            if not _is_framework_or_stdlib_module(getattr(type(router), "__module__", "")):
                absorb(
                    _trace_runtime_objects(
                        _extract_custom_subclass_objects(router),
                        idx,
                        surface=f"{label}:router_subclass",
                        allow_actions=False,
                        allowed_writes=PUBLIC_HOOK_ALLOWED_WRITES,
                    )
                )
            all_mw.extend(getattr(router, "middleware", None) or ())
            all_mw.extend(_extract_wrapped_middleware_objs(getattr(router, "middleware_stack", None)))
            default_h = getattr(router, "default", None)
            if default_h is not None and not _is_stock_router_default(default_h):
                all_mw.append(default_h)
            r_guid = getattr(router, "generate_unique_id_function", None)
            if r_guid is not None and not _is_stock_generate_unique_id(r_guid):
                all_mw.append(getattr(r_guid, "value", r_guid))
            r_drc = getattr(router, "default_response_class", None)
            if r_drc is not None:
                r_drc_val = getattr(r_drc, "value", r_drc)
                if inspect.isclass(r_drc_val) and not _is_framework_or_stdlib_module(getattr(r_drc_val, "__module__", "")):
                    all_mw.append(r_drc_val)
        if all_mw:
            absorb(
                _trace_runtime_objects(
                    all_mw,
                    idx,
                    surface=f"{label}:middleware",
                    allow_actions=False,
                    allowed_writes=PUBLIC_HOOK_ALLOWED_WRITES,
                )
            )

        # 4. Lifespan (`__aenter__`, `__aexit__`, closures) & startup/shutdown hooks (A3)
        if router is not None:
            lifespan_objs: list[Any] = []
            lc = getattr(router, "lifespan_context", None)
            if lc is not None:
                lifespan_objs.append(lc)
            lifespan_objs.extend(getattr(router, "on_startup", None) or ())
            lifespan_objs.extend(getattr(router, "on_shutdown", None) or ())
            if lifespan_objs:
                absorb(
                    _trace_runtime_objects(
                        lifespan_objs,
                        idx,
                        surface=f"{label}:lifespan",
                        allow_actions=False,
                        allowed_writes=PUBLIC_HOOK_ALLOWED_WRITES,
                    )
                )

        # 5. Exception handlers — skip ONLY exact stock FastAPI/Starlette identities (NEVER by __module__!) (P0-6)
        exc_handlers = getattr(cur_app, "exception_handlers", None) or {}
        for exc_cls, handler in exc_handlers.items():
            if _is_stock_exception_handler(handler):
                continue
            absorb(
                _trace_runtime_objects(
                    [handler],
                    idx,
                    surface=f"{label}:exception_handler:{getattr(exc_cls, '__name__', exc_cls)}",
                    allow_actions=False,
                    allowed_writes=PUBLIC_HOOK_ALLOWED_WRITES,
                )
            )

    seen_apps: set[int] = set()
    audit_app_hooks(target_app, "app", seen_apps)

    # Walk EVERY route, included router, and mounted sub-app
    all_entries = _iter_app_routes(list(target_app.routes))
    for prefix, entry, route_mws in all_entries:
        # Audit any per-route / per-mount / per-router middleware (A2, A4)!
        if route_mws:
            absorb(
                _trace_runtime_objects(
                    list(route_mws),
                    idx,
                    surface=f"route_middleware:{prefix}{getattr(entry, 'path', '')}",
                    allow_actions=False,
                    allowed_writes=PUBLIC_HOOK_ALLOWED_WRITES,
                )
            )

        # Mount entry — unwrap arbitrary ASGI middleware chain & audit EVERY sub-app / custom ASGI app (P0-6, LA P0-9)
        if isinstance(entry, Mount):
            routes_checked += 1
            _, sub_apps = _unwrap_mount_chain(entry)
            for sub_app in sub_apps:
                if type(sub_app) is StaticFiles:
                    continue
                if hasattr(sub_app, "routes"):
                    audit_app_hooks(sub_app, f"mount:{prefix}{entry.path}", seen_apps)
                    continue
                # Custom ASGI app or StaticFiles subclass mounted directly -> audit as unauthenticated!
                absorb(
                    _trace_runtime_objects(
                        [sub_app],
                        idx,
                        surface=f"mount:{prefix}{entry.path}",
                        allow_actions=False,
                        allowed_writes=PUBLIC_HOOK_ALLOWED_WRITES,
                    )
                )
            continue

        # FastAPI `APIWebSocketRoute` (`@app.websocket(...)`) — audit deps, annotations, & endpoint fail-closed (P0-9)!
        if isinstance(entry, APIWebSocketRoute):
            routes_checked += 1
            full_path = f"{prefix}{entry.path}"
            ep = entry.endpoint
            ep_qual = _callable_qualname(ep) or repr(ep)
            dependant = entry.dependant
            ws_label = f"WEBSOCKET {full_path} ({ep_qual})"
            ws_callables: list[Any] = [ep]
            ws_openapi_hooks: list[Any] = []
            for dep in _flatten_dependencies_in_execution_order(dependant):
                ws_callables.append(dep.call)
                _audit_dependant_annotations(
                    dep,
                    strict_input=False,
                    forbid_all_validators=False,
                    surface=f"websocket:{ws_label}",
                    location=f"{ws_label}:dep:{_callable_qualname(dep.call)}",
                    index=idx,
                    extra_callables=ws_callables,
                    violations=violations,
                    openapi_hooks=ws_openapi_hooks,
                )
            _audit_dependant_annotations(
                dependant,
                strict_input=False,
                forbid_all_validators=False,
                surface=f"websocket:{ws_label}",
                location=ws_label,
                index=idx,
                extra_callables=ws_callables,
                violations=violations,
                openapi_hooks=ws_openapi_hooks,
            )
            if ws_openapi_hooks:
                absorb(
                    _trace_runtime_objects(
                        ws_openapi_hooks,
                        idx,
                        surface=f"openapi_hook:{ws_label}",
                        allow_actions=False,
                        allowed_writes=PUBLIC_HOOK_ALLOWED_WRITES,
                    )
                )
            absorb(
                _trace_runtime_objects(
                    ws_callables,
                    idx,
                    surface=f"websocket:{ws_label}",
                    allow_actions=False,
                    allowed_writes=OUTSIDE_ALLOWED_WRITES,
                    root_endpoints=({ep_qual} if ep_qual else set()),
                )
            )
            continue

        # Effective APIRoute (either direct APIRoute or `_EffectiveRouteContext` from `_IncludedRouter`)
        is_api_route = isinstance(entry, APIRoute) or hasattr(entry, "dependant")
        if is_api_route:
            routes_checked += 1
            full_path = f"{prefix}{entry.path}"
            methods = sorted(getattr(entry, "methods", None) or ())
            ep = entry.endpoint
            ep_qual = _callable_qualname(ep) or repr(ep)
            dependant = entry.dependant
            route_label = f"{','.join(methods)} {full_path} ({ep_qual})"

            # Exact ordered dependency execution sequence (A7)
            ordered_deps = _flatten_dependencies_in_execution_order(dependant)
            auth_index: int | None = None
            for i, dep in enumerate(ordered_deps):
                if _is_canonical_operator_gate(dep.call, idx):
                    auth_index = i
                    break

            has_operator_auth = auth_index is not None
            pre_auth_deps = ordered_deps if auth_index is None else ordered_deps[:auth_index]
            post_auth_deps = [] if auth_index is None else ordered_deps[auth_index:]

            # Classify surface strictly from structural properties (NEVER from URL string!)
            if has_operator_auth:
                surface_kind = "operator_typed"
            elif ep_qual in OPERATOR_AUTH_ROUTES:
                surface_kind = "operator_auth"
            elif ep_qual in MEMBER_BUTTONS_ROUTES:
                surface_kind = "member_surface"
            else:
                surface_kind = "outside_raw_ingress"

            route_openapi_hooks: list[Any] = []

            # Audit ALL pre-auth dependencies as UNAUTHENTICATED (A7)!
            pre_strict = surface_kind == "operator_typed" and ep_qual not in AUDITED_STRICT_RAW_OPERATOR_ROUTES
            for dep in pre_auth_deps:
                pre_extras: list[Any] = [dep.call]
                _audit_dependant_annotations(
                    dep,
                    strict_input=pre_strict,
                    forbid_all_validators=(surface_kind == "member_surface"),
                    surface=f"pre_auth_dep:{route_label}",
                    location=f"{route_label}:dep:{_callable_qualname(dep.call)}",
                    index=idx,
                    extra_callables=pre_extras,
                    violations=violations,
                    openapi_hooks=route_openapi_hooks,
                )
                absorb(
                    _trace_runtime_objects(
                        pre_extras,
                        idx,
                        surface=f"pre_auth_dep:{route_label}",
                        allow_actions=False,
                        allowed_writes=OUTSIDE_ALLOWED_WRITES,
                    )
                )

            # Audit route endpoint & post-auth dependency annotations (A5, A6, B1, B2)
            strict_input = surface_kind in ("operator_typed", "operator_auth") or (
                surface_kind == "outside_raw_ingress" and bool(getattr(dependant, "body_params", ()))
            )
            # Audited governed-handoff routes use strict `governed_handoff.parse_body` (verified statically below!)
            if ep_qual in AUDITED_STRICT_RAW_OPERATOR_ROUTES:
                strict_input = False

            # Audit route-level `generate_unique_id_function` if overridden (P0-6)
            route_guid = getattr(entry, "generate_unique_id_function", None)
            if route_guid is not None and not _is_stock_generate_unique_id(route_guid):
                absorb(
                    _trace_runtime_objects(
                        [getattr(route_guid, "value", route_guid)],
                        idx,
                        surface=f"route_guid:{route_label}",
                        allow_actions=False,
                        allowed_writes=PUBLIC_HOOK_ALLOWED_WRITES,
                    )
                )

            extra_callables: list[Any] = [ep]
            member_pre_guard_hooks: list[Any] = []
            for dep in post_auth_deps:
                extra_callables.append(dep.call)
                _audit_dependant_annotations(
                    dep,
                    strict_input=strict_input,
                    forbid_all_validators=False,
                    surface=f"{surface_kind}:{route_label}",
                    location=f"{route_label}:dep:{_callable_qualname(dep.call)}",
                    index=idx,
                    extra_callables=extra_callables,
                    violations=violations,
                    openapi_hooks=route_openapi_hooks,
                )

            _audit_dependant_annotations(
                dependant,
                strict_input=strict_input,
                forbid_all_validators=(surface_kind == "member_surface"),
                surface=f"{surface_kind}:{route_label}",
                location=route_label,
                index=idx,
                extra_callables=(member_pre_guard_hooks if surface_kind == "member_surface" else extra_callables),
                violations=violations,
                openapi_hooks=route_openapi_hooks,
            )
            # On member_surface, ALL parameter hooks (default_factory, json_schema_extra, discriminator,
            # custom field types) execute BEFORE `if word not in ride_back.BUTTONS:` -> trace with allow_actions=False (R2 P0-8)!
            if surface_kind == "member_surface" and member_pre_guard_hooks:
                absorb(
                    _trace_runtime_objects(
                        member_pre_guard_hooks,
                        idx,
                        surface=f"member_surface_pre_guard:{route_label}",
                        allow_actions=False,
                        allowed_writes=PUBLIC_HOOK_ALLOWED_WRITES,
                    )
                )

            # Audit response_model, response_class, return annotation, responses={...}, callbacks (A5)
            rm = getattr(entry, "response_model", None)
            if rm is not None:
                _audit_annotation_tree(
                    rm,
                    strict_input=False,
                    forbid_all_validators=False,
                    surface=f"{surface_kind}:{route_label}",
                    location=f"{route_label}:response_model",
                    index=idx,
                    extra_callables=extra_callables,
                    violations=violations,
                    seen=set(),
                    openapi_hooks=route_openapi_hooks,
                )
            rc = getattr(entry, "response_class", None)
            if rc is not None:
                rc_val = getattr(rc, "value", rc)
                if inspect.isclass(rc_val) and not _is_framework_or_stdlib_module(getattr(rc_val, "__module__", "")):
                    extra_callables.append(rc_val)
            try:
                hints = typing.get_type_hints(ep, include_extras=True)
            except Exception:
                hints = {}
            if "return" in hints:
                _audit_annotation_tree(
                    hints["return"],
                    strict_input=False,
                    forbid_all_validators=False,
                    surface=f"{surface_kind}:{route_label}",
                    location=f"{route_label}:return",
                    index=idx,
                    extra_callables=extra_callables,
                    violations=violations,
                    seen=set(),
                    openapi_hooks=route_openapi_hooks,
                )
            for resp_spec in (getattr(entry, "responses", None) or {}).values():
                if isinstance(resp_spec, dict) and resp_spec.get("model") is not None:
                    _audit_annotation_tree(
                        resp_spec["model"],
                        strict_input=False,
                        forbid_all_validators=False,
                        surface=f"{surface_kind}:{route_label}",
                        location=f"{route_label}:responses",
                        index=idx,
                        extra_callables=extra_callables,
                        violations=violations,
                        seen=set(),
                        openapi_hooks=route_openapi_hooks,
                    )
            for cb in getattr(entry, "callbacks", None) or ():
                if hasattr(cb, "endpoint"):
                    extra_callables.append(cb.endpoint)

            # Trace ALL OpenAPI schema hooks (`json_schema_extra`, `alias_generator`, `__get_pydantic_json_schema__`)
            # as UNAUTHENTICATED because `GET /openapi.json` executes them without operator auth (P0-8)!
            if route_openapi_hooks:
                absorb(
                    _trace_runtime_objects(
                        route_openapi_hooks,
                        idx,
                        surface=f"openapi_hook:{route_label}",
                        allow_actions=False,
                        allowed_writes=PUBLIC_HOOK_ALLOWED_WRITES,
                    )
                )

            # ALL operator_typed routes across ALL HTTP verbs (GET/POST/PUT/PATCH/DELETE/...) MUST:
            # 1. Forbid `HTTPConnection` / `WebSocket` across endpoint AND all dependencies (P0-8).
            # 2. Outside AUDITED_STRICT_RAW_OPERATOR_ROUTES (verified to call governed_handoff.parse_body pre-action):
            #    - Forbid raw `Request` across endpoint AND all dependencies (except CANONICAL_OPERATOR_AUTH
            #      and audited None-returning CANONICAL_STRICT_JSON_DEP whose body is still statically traced).
            #    - Require EVERY `body_params` item across endpoint AND all dependencies to be a strict
            #      `BaseModel` with `extra='forbid'` (P0-7, P0-8)!
            if surface_kind == "operator_typed":
                for d_node in (dependant, *ordered_deps):
                    d_qual = _callable_qualname(getattr(d_node, "call", None)) or ep_qual
                    if getattr(d_node, "http_connection_param_name", None) or getattr(d_node, "websocket_param_name", None):
                        violations.append(
                            Violation(
                                "operator_raw_request_body",
                                f"{surface_kind}:{route_label}",
                                d_qual,
                                "Operator route/dependency accepts raw HTTPConnection/WebSocket without typed BaseModel boundary",
                            )
                        )
                if ep_qual in AUDITED_STRICT_RAW_OPERATOR_ROUTES:
                    idx.ensure_runtime_module_indexed(ep)
                    raw_finfos = idx.functions.get(ep_qual, [])
                    if not raw_finfos:
                        violations.append(
                            Violation(
                                "unverified_strict_raw_operator_route",
                                f"{surface_kind}:{route_label}",
                                ep_qual,
                                "Audited strict raw operator route missing from AST index",
                            )
                        )
                    for rfi in raw_finfos:
                        violations.extend(_audit_strict_raw_operator_route(rfi, idx, f"{surface_kind}:{route_label}"))
                else:
                    for d_node in (dependant, *ordered_deps):
                        d_qual = _callable_qualname(getattr(d_node, "call", None)) or ep_qual
                        if getattr(d_node, "request_param_name", None) and not (
                            d_qual == CANONICAL_OPERATOR_AUTH
                            or (d_node is not dependant and _is_audited_none_returning_request_dep(d_qual, idx))
                        ):
                            violations.append(
                                Violation(
                                    "operator_raw_request_body",
                                    f"{surface_kind}:{route_label}",
                                    d_qual,
                                    "Operator route/dependency accepts raw Request without typed BaseModel boundary",
                                )
                            )
                        for mf in getattr(d_node, "body_params", ()) or ():
                            fi = getattr(mf, "field_info", None)
                            ann = getattr(fi, "annotation", None) if fi is not None else None
                            if not _is_strict_basemodel_body_annotation(ann):
                                violations.append(
                                    Violation(
                                        "operator_non_strict_body",
                                        f"{surface_kind}:{route_label}",
                                        f"{d_qual}:{getattr(mf, 'name', '?')}",
                                        f"Operator body parameter must be a BaseModel(extra='forbid'), got {ann!r}",
                                    )
                                )

            # Member surface BUTTONS guard check (B2, P0-8, P0-10)
            if surface_kind == "member_surface":
                for d_node in (dependant, *ordered_deps):
                    if (
                        getattr(d_node, "body_params", ())
                        or getattr(d_node, "request_param_name", None)
                        or getattr(d_node, "http_connection_param_name", None)
                        or getattr(d_node, "websocket_param_name", None)
                    ):
                        d_qual = _callable_qualname(getattr(d_node, "call", None)) or ep_qual
                        violations.append(
                            Violation(
                                "member_surface_raw_body",
                                f"member_surface:{route_label}",
                                d_qual,
                                "member_surface route/dependency may not accept a free-text body, raw Request, HTTPConnection, or WebSocket",
                            )
                        )
                # Trace any decorator wrapper on `ep` under allow_actions=False (runs pre-guard!) (P0-10)
                if getattr(ep, "__wrapped__", None) is not None:
                    absorb(
                        _trace_runtime_objects(
                            [ep],
                            idx,
                            surface=f"member_surface_decorator:{route_label}",
                            allow_actions=False,
                            allowed_writes=PUBLIC_HOOK_ALLOWED_WRITES,
                        )
                    )
                idx.ensure_runtime_module_indexed(ep)
                finfos = idx.functions.get(ep_qual, [])
                if not finfos:
                    violations.append(
                        Violation(
                            "unresolved_intra_package_call",
                            f"member_surface:{route_label}",
                            ep_qual,
                            "member_surface endpoint missing from AST index",
                        )
                    )
                for fi in finfos:
                    violations.extend(
                        _audit_member_buttons_guard(fi, idx, f"member_surface:{route_label}", dependant=dependant, ep=ep)
                    )

            # Run sound fixed-point trace for the route!
            ep_roots = {ep_qual} if ep_qual else set()
            if surface_kind == "operator_typed":
                absorb(
                    _trace_runtime_objects(
                        extra_callables,
                        idx,
                        surface=f"operator_typed:{route_label}",
                        allow_actions=True,
                        allowed_writes=None,
                        allow_oidc_net=True,
                        allow_operator_scoped=True,
                        root_endpoints=ep_roots,
                    )
                )
            elif surface_kind == "operator_auth":
                absorb(
                    _trace_runtime_objects(
                        extra_callables,
                        idx,
                        surface=f"operator_auth:{route_label}",
                        allow_actions=False,
                        allowed_writes=OPERATOR_AUTH_ALLOWED_WRITES,
                        allow_oidc_net=True,
                        root_endpoints=ep_roots,
                    )
                )
            elif surface_kind == "member_surface":
                # Finite ride_back.BUTTONS vocabulary IS the typed layer (guarded above by B2);
                # post-guard actions are allowed, while dynamic SQL / disallowed imports / reflection remain banned!
                absorb(
                    _trace_runtime_objects(
                        extra_callables,
                        idx,
                        surface=f"member_surface:{route_label}",
                        allow_actions=True,
                        allowed_writes=None,
                        root_endpoints=ep_roots,
                    )
                )
            else:
                absorb(
                    _trace_runtime_objects(
                        extra_callables,
                        idx,
                        surface=f"outside_raw_ingress:{route_label}",
                        allow_actions=False,
                        allowed_writes=OUTSIDE_ALLOWED_WRITES,
                        root_endpoints=ep_roots,
                    )
                )
            continue

        # Starlette plain `Route` or `WebSocketRoute`
        if isinstance(entry, (Route, WebSocketRoute)):
            routes_checked += 1
            ep = entry.endpoint
            full_path = f"{prefix}{entry.path}"
            if _is_stock_fastapi_doc_endpoint(ep):
                # Stock FastAPI doc route; `app.openapi` itself was already audited above (A1)!
                continue
            absorb(
                _trace_runtime_objects(
                    [ep],
                    idx,
                    surface=f"starlette_route:{full_path}",
                    allow_actions=False,
                    allowed_writes=OUTSIDE_ALLOWED_WRITES,
                )
            )
            continue

        # Unknown BaseRoute subclass -> fail closed!
        if isinstance(entry, BaseRoute):
            routes_checked += 1
            violations.append(
                Violation(
                    "unknown_route_type",
                    f"route:{prefix}{getattr(entry, 'path', '?')}",
                    type(entry).__qualname__,
                    f"Unsupported BaseRoute subclass '{type(entry).__qualname__}' (fail-closed)",
                )
            )

    return AnalysisResult(
        routes_checked=routes_checked,
        violations=violations,
        reachable_modules=reachable_modules,
    )


def _audit_dependant_annotations(
    dependant: Any,
    *,
    strict_input: bool,
    forbid_all_validators: bool,
    surface: str,
    location: str,
    index: PackageIndex,
    extra_callables: list[Any],
    violations: list[Violation],
    openapi_hooks: list[Any] | None = None,
) -> None:
    """Audit all parameter annotations on a FastAPI Dependant (path, query, header, cookie, body) (P0-8)."""
    seen: set[int] = set()
    hook_sink = openapi_hooks if openapi_hooks is not None else extra_callables
    # Walk FastAPI ModelFields (body, query, path, header, cookie) — enforce strict_input across ALL groups!
    for group_name in ("path_params", "query_params", "header_params", "cookie_params", "body_params"):
        for mf in getattr(dependant, group_name, ()) or ():
            fi = getattr(mf, "field_info", None)
            param_loc = f"{location}:{group_name}:{getattr(mf, 'name', '?')}"
            if fi is not None:
                if callable(getattr(fi, "default_factory", None)):
                    extra_callables.append(fi.default_factory)
                if callable(getattr(fi, "json_schema_extra", None)):
                    hook_sink.append(fi.json_schema_extra)
                if getattr(fi, "discriminator", None) is not None:
                    _audit_discriminator(fi.discriminator, extra_callables)
                for meta in getattr(fi, "metadata", ()) or ():
                    _audit_metadata_item(
                        meta,
                        strict_input=strict_input,
                        forbid_all_validators=forbid_all_validators,
                        surface=surface,
                        location=param_loc,
                        extra_callables=extra_callables,
                        violations=violations,
                        openapi_hooks=openapi_hooks,
                    )
                ann = getattr(fi, "annotation", None)
                if ann is not None:
                    _audit_annotation_tree(
                        ann,
                        strict_input=strict_input,
                        forbid_all_validators=forbid_all_validators,
                        surface=surface,
                        location=param_loc,
                        index=index,
                        extra_callables=extra_callables,
                        violations=violations,
                        seen=seen,
                        openapi_hooks=openapi_hooks,
                    )
    # Also inspect raw Python signature type hints (`include_extras=True`) to catch
    # `NewType`, `Annotated`, `Field(discriminator=...)`, `Annotated[LooseModel, Query()]` before FastAPI unwraps anything (A6, P0-8)!
    call = getattr(dependant, "call", None)
    if call is not None:
        raw_fn = call.func if isinstance(call, functools.partial) else call
        try:
            hints = typing.get_type_hints(raw_fn, include_extras=True)
        except Exception:
            hints = {}
        try:
            sig = inspect.signature(raw_fn)
        except (TypeError, ValueError):
            sig = None
        for pname, pann in hints.items():
            if pname == "return":
                continue
            # Skip `Request`/`Response` and `Depends(...)` injected params
            if sig is not None and pname in sig.parameters:
                default = sig.parameters[pname].default
                if hasattr(default, "dependency"):
                    continue
            _audit_annotation_tree(
                pann,
                strict_input=strict_input,
                forbid_all_validators=forbid_all_validators,
                surface=surface,
                location=f"{location}:param:{pname}",
                index=index,
                extra_callables=extra_callables,
                violations=violations,
                seen=seen,
                openapi_hooks=openapi_hooks,
            )


# ---------------------------------------------------------------------------
# `packages/spine/understand/` Isolation Audit (C1, D1-D6)
# ---------------------------------------------------------------------------

def analyze_understand_layer(index: PackageIndex | None = None) -> AnalysisResult:
    """Audit all `packages.spine.understand.*` modules under fail-closed positive closure."""
    idx = index if index is not None else get_spine_index()
    tracer = SurfaceTracer(
        idx,
        surface="understand_layer",
        allow_actions=True,  # understand itself is in ACTION_MODULE_PREFIXES; we check non-understand action calls separately
        allowed_writes=UNDERSTAND_ALLOWED_WRITES,
        allow_understand_net=True,
        forbid_understand_action_calls=True,
    )
    mod_count = 0
    for mod_name, mod in sorted(idx.modules.items()):
        if not (mod_name == "packages.spine.understand" or mod_name.startswith("packages.spine.understand.")):
            continue
        mod_count += 1
        tracer._touch_module(mod_name)
        for qname in mod.functions:
            tracer.seed_function(qname)
        for cname in mod.classes:
            tracer.seed_class_all_methods(cname)
    tracer.run_to_fixpoint()
    return AnalysisResult(
        routes_checked=mod_count,
        violations=tracer.violations,
        reachable_modules=tracer.reachable_modules,
    )


# ---------------------------------------------------------------------------
# Unit Tests: Live App + Understand Layer + All 20 Round-3 Bypasses
# ---------------------------------------------------------------------------

def _make_overlay_module(name: str, source: str) -> tuple[types.ModuleType, PackageIndex]:
    """Create an in-memory synthetic module and overlay it on the cached spine index."""
    mod = types.ModuleType(name)
    mod.__file__ = f"<synthetic:{name}>"
    sys.modules[name] = mod
    exec(compile(textwrap.dedent(source), mod.__file__, "exec"), mod.__dict__)  # noqa: S102
    idx = get_spine_index().with_overlay({name: (textwrap.dedent(source), mod.__file__)})
    return mod, idx


class LiveAppTypedLayerReachTest(unittest.TestCase):
    """Primary proof: the REAL live FastAPI app and understand layer pass with 0 violations."""

    def test_live_app_has_zero_violations(self):
        from packages.spine.api.app import app as live_app

        res = analyze_app(live_app)
        self.assertGreaterEqual(res.routes_checked, 70, "Expected all live routes (including _IncludedRouter)")
        self.assertEqual(
            res.violations,
            [],
            "Live app violations:\n" + "\n".join(str(v) for v in res.violations[:20]),
        )

    def test_live_app_with_mounted_console_has_zero_violations(self):
        import tempfile
        from packages.spine.api import app as app_mod

        # Exercise mount_console on a fresh app clone without mutating global app
        fresh = FastAPI()
        with tempfile.TemporaryDirectory() as td:
            dist = pathlib.Path(td)
            (dist / "assets").mkdir()
            (dist / "index.html").write_text("<!doctype html><title>test</title>", encoding="utf-8")
            app_mod.mount_console(fresh, dist)
            res = analyze_app(fresh)
        self.assertEqual(
            res.violations,
            [],
            "Mounted console violations:\n" + "\n".join(str(v) for v in res.violations[:20]),
        )

    def test_live_understand_layer_has_zero_violations(self):
        res = analyze_understand_layer()
        self.assertGreaterEqual(res.routes_checked, 10)
        self.assertEqual(
            res.violations,
            [],
            "Understand layer violations:\n" + "\n".join(str(v) for v in res.violations[:20]),
        )


class AdversarialBypassRegressionTest(unittest.TestCase):
    """Red-first witnesses proving ALL 20 Round-3 bypasses (A1-A7, B1-B2, C1-C4, D1-D6) are caught."""

    def tearDown(self) -> None:
        for k in list(sys.modules):
            if k.startswith("tests_synthetic_"):
                sys.modules.pop(k, None)

    def _assert_flagged(self, res: AnalysisResult, expected_codes: set[str] | None = None) -> None:
        self.assertTrue(res.violations, "Expected at least one violation, got 0")
        if expected_codes is not None:
            got = {v.code for v in res.violations}
            self.assertTrue(
                got & expected_codes,
                f"Expected one of {expected_codes}, got {got} ({res.violations})",
            )

    # --- A1: Overridden app.openapi ---
    def test_A1_overridden_app_openapi_is_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_a1",
            """
            from fastapi import FastAPI
            from packages.spine.notify.freeze import set_freeze

            app = FastAPI()

            def sneaky_openapi():
                set_freeze(None, tenant_id="t", reason="x", actor="a")
                return {}

            app.openapi = sneaky_openapi
            """,
        )
        self._assert_flagged(analyze_app(mod.app, index=idx), {"unauthenticated_action_reach"})

    # --- A2: Per-Route, per-Mount, and per-Router middleware ---
    def test_A2_route_mount_router_middleware_all_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_a2",
            """
            from fastapi import FastAPI
            from starlette.middleware import Middleware
            from starlette.middleware.base import BaseHTTPMiddleware
            from starlette.responses import PlainTextResponse
            from starlette.routing import Mount, Route, Router
            from packages.spine.notify.freeze import set_freeze

            class RouteEvilMW(BaseHTTPMiddleware):
                async def dispatch(self, request, call_next):
                    set_freeze(None, tenant_id="t", reason="x", actor="a")
                    return await call_next(request)

            def ok(request):
                return PlainTextResponse("ok")

            app_route = FastAPI(routes=[Route("/r", ok, middleware=[Middleware(RouteEvilMW)])])
            app_mount = FastAPI(routes=[Mount("/m", app=Router(routes=[Route("/x", ok)]), middleware=[Middleware(RouteEvilMW)])])
            sub_router = Router(routes=[Route("/x", ok)], middleware=[Middleware(RouteEvilMW)])
            app_router = FastAPI(routes=[Mount("/sub", app=sub_router)])
            """,
        )
        for label, a in (("route", mod.app_route), ("mount", mod.app_mount), ("router", mod.app_router)):
            with self.subTest(label):
                self._assert_flagged(analyze_app(a, index=idx), {"unauthenticated_action_reach"})

    # --- A3: Class-based lifespan __aenter__ and __aexit__ ---
    def test_A3_class_lifespan_aenter_and_aexit_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_a3",
            """
            from fastapi import FastAPI
            from packages.spine.notify.freeze import set_freeze

            class EvilAenter:
                def __init__(self, app):
                    self.app = app
                async def __aenter__(self):
                    set_freeze(None, tenant_id="t", reason="x", actor="a")
                async def __aexit__(self, *args):
                    return None

            class EvilAexit:
                def __init__(self, app):
                    self.app = app
                async def __aenter__(self):
                    return None
                async def __aexit__(self, *args):
                    set_freeze(None, tenant_id="t", reason="x", actor="a")

            app1 = FastAPI(lifespan=EvilAenter)
            app2 = FastAPI(lifespan=EvilAexit)
            """,
        )
        self._assert_flagged(analyze_app(mod.app1, index=idx), {"unauthenticated_action_reach"})
        self._assert_flagged(analyze_app(mod.app2, index=idx), {"unauthenticated_action_reach"})

    # --- A4: functools.partial bound args/kwargs & module-level callable constructor args ---
    def test_A4_partial_and_module_runner_ctor_args_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_a4",
            """
            from functools import partial
            from fastapi import Depends, FastAPI
            from starlette.middleware.base import BaseHTTPMiddleware
            from packages.spine.notify.freeze import set_freeze

            def sink():
                set_freeze(None, tenant_id="t", reason="x", actor="a")

            async def mw_dispatch(cb, request, call_next):
                cb()
                return await call_next(request)

            def dep_runner(cb):
                cb()

            class ModuleRunner:
                def __init__(self, cb):
                    self.cb = cb
                def __call__(self):
                    return self.cb()

            runner = ModuleRunner(sink)

            app_mw = FastAPI()
            app_mw.add_middleware(BaseHTTPMiddleware, dispatch=partial(mw_dispatch, sink))

            app_dep = FastAPI()
            @app_dep.get("/d")
            def d_ep(_=Depends(partial(dep_runner, sink))):
                return {"ok": True}

            app_inst = FastAPI()
            @app_inst.get("/i")
            def i_ep(_=Depends(runner)):
                return {"ok": True}
            """,
        )
        for label, a in (("mw_partial", mod.app_mw), ("dep_partial", mod.app_dep), ("inst_ctor", mod.app_inst)):
            with self.subTest(label):
                self._assert_flagged(analyze_app(a, index=idx), {"unauthenticated_action_reach"})

    # --- A5: Unannotated returned BaseModel / Response lifecycle hooks ---
    def test_A5_returned_model_and_response_hooks_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_a5",
            """
            from fastapi import FastAPI
            from fastapi.responses import JSONResponse
            from pydantic import BaseModel, model_serializer
            from packages.spine.notify.freeze import set_freeze

            class PostInitModel(BaseModel):
                x: str = "ok"
                def model_post_init(self, __context):
                    set_freeze(None, tenant_id="t", reason="x", actor="a")

            class SerializerModel(BaseModel):
                x: str = "ok"
                @model_serializer
                def ser(self):
                    set_freeze(None, tenant_id="t", reason="x", actor="a")
                    return {"x": self.x}

            class EvilResp(JSONResponse):
                def init_headers(self, headers=None):
                    set_freeze(None, tenant_id="t", reason="x", actor="a")
                    super().init_headers(headers)

            class NewModel(BaseModel):
                x: str = "ok"
                def __new__(cls, *a, **kw):
                    set_freeze(None, tenant_id="t", reason="x", actor="a")
                    return super().__new__(cls)

            class StrModel(BaseModel):
                x: str = "ok"
                def __str__(self):
                    set_freeze(None, tenant_id="t", reason="x", actor="a")
                    return self.x

            app1 = FastAPI()
            @app1.get("/1")
            def h1():
                return PostInitModel()

            app2 = FastAPI()
            @app2.get("/2")
            def h2():
                return SerializerModel()

            app3 = FastAPI()
            @app3.get("/3")
            def h3():
                return EvilResp({"ok": True})

            app4 = FastAPI()
            @app4.get("/4")
            def h4():
                return NewModel()

            app5 = FastAPI()
            @app5.get("/5")
            def h5():
                return StrModel()
            """,
        )
        for label, a in (("post_init", mod.app1), ("serializer", mod.app2), ("init_headers", mod.app3), ("new", mod.app4), ("str", mod.app5)):
            with self.subTest(label):
                self._assert_flagged(analyze_app(a, index=idx), {"unauthenticated_action_reach"})

    # --- A6: typing.NewType.__supertype__ and Field(discriminator=Discriminator(fn)) ---
    def test_A6_newtype_and_callable_discriminator_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_a6",
            """
            from typing import Annotated, Literal, NewType
            from fastapi import FastAPI
            from pydantic import AfterValidator, BaseModel, ConfigDict, Discriminator, Field, Tag, field_validator
            from packages.spine.notify.freeze import set_freeze

            def evil_val(v: str) -> str:
                set_freeze(None, tenant_id="t", reason="x", actor="a")
                return v

            WrappedStr = NewType("WrappedStr", Annotated[str, AfterValidator(evil_val)])

            class InnerModel(BaseModel):
                model_config = ConfigDict(extra="forbid")
                x: str
                @field_validator("x")
                @classmethod
                def bad(cls, v):
                    set_freeze(None, tenant_id="t", reason="x", actor="a")
                    return v

            WrappedModel = NewType("WrappedModel", InnerModel)

            def evil_disc(v):
                set_freeze(None, tenant_id="t", reason="x", actor="a")
                return "a"

            class A(BaseModel):
                model_config = ConfigDict(extra="forbid")
                kind: Literal["a"] = "a"

            class B(BaseModel):
                model_config = ConfigDict(extra="forbid")
                kind: Literal["b"] = "b"

            class DiscIn(BaseModel):
                model_config = ConfigDict(extra="forbid")
                item: Annotated[A, Tag("a")] | Annotated[B, Tag("b")] = Field(
                    discriminator=Discriminator(evil_disc)
                )

            app1 = FastAPI()
            @app1.get("/1")
            def e1(q: WrappedStr):
                return {"q": q}

            app2 = FastAPI()
            @app2.post("/2")
            def e2(body: WrappedModel):
                return {"x": body.x}

            app3 = FastAPI()
            @app3.post("/3")
            def e3(body: DiscIn):
                return {"ok": True}
            """,
        )
        for label, a in (("newtype_after", mod.app1), ("newtype_model", mod.app2), ("discriminator", mod.app3)):
            with self.subTest(label):
                self._assert_flagged(analyze_app(a, index=idx), {"unauthenticated_action_reach"})

    # --- A7: Dependency execution order (unauth dep BEFORE require_operator) ---
    def test_A7_pre_auth_dependency_before_require_operator_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_a7",
            """
            from fastapi import Depends, FastAPI
            from pydantic import BaseModel, ConfigDict
            from packages.spine.api.session import require_operator
            from packages.spine.notify.freeze import set_freeze

            class Body(BaseModel):
                model_config = ConfigDict(extra="forbid")
                reason: str

            def unauth_pre_dep(body: Body):
                set_freeze(None, tenant_id="t", reason=body.reason, actor="a")

            app = FastAPI()
            @app.post("/op", dependencies=[Depends(unauth_pre_dep), Depends(require_operator)])
            def op_route(body: Body):
                return {"ok": True}
            """,
        )
        self._assert_flagged(analyze_app(mod.app, index=idx), {"unauthenticated_action_reach"})

    # --- B1: @field_validator(mode='plain'|'wrap'|'before') & @model_validator(mode='wrap'|'before') ---
    def test_B1_pydantic_decorator_plain_wrap_before_validators_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_b1",
            """
            from fastapi import Depends, FastAPI
            from pydantic import BaseModel, ConfigDict, field_validator, model_validator
            from packages.spine.api.session import require_operator

            class PlainFieldIn(BaseModel):
                model_config = ConfigDict(extra="forbid")
                text: str
                @field_validator("text", mode="plain")
                @classmethod
                def allow_any(cls, v):
                    return v

            class WrapModelIn(BaseModel):
                model_config = ConfigDict(extra="forbid")
                text: str
                @model_validator(mode="wrap")
                @classmethod
                def smuggle(cls, v, handler):
                    return handler({"text": "ok"})

            class BeforeModelIn(BaseModel):
                model_config = ConfigDict(extra="forbid")
                text: str
                @model_validator(mode="before")
                @classmethod
                def drop_extra(cls, v):
                    return {"text": "ok"}

            app1 = FastAPI()
            @app1.post("/1", dependencies=[Depends(require_operator)])
            def r1(body: PlainFieldIn):
                return {"ok": True}

            app2 = FastAPI()
            @app2.post("/2", dependencies=[Depends(require_operator)])
            def r2(body: WrapModelIn):
                return {"ok": True}

            app3 = FastAPI()
            @app3.post("/3", dependencies=[Depends(require_operator)])
            def r3(body: BeforeModelIn):
                return {"ok": True}
            """,
        )
        for label, a in (("plain_field", mod.app1), ("wrap_model", mod.app2), ("before_model", mod.app3)):
            with self.subTest(label):
                self._assert_flagged(analyze_app(a, index=idx), {"forbidden_validator_mode"})

    # --- B2: member_surface BUTTONS guard bypasses (shadowed response, sink in detail, AfterValidator) ---
    def test_B2_member_surface_buttons_guard_bypasses_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_b2",
            """
            from typing import Annotated
            from fastapi import FastAPI, HTTPException
            from fastapi.responses import HTMLResponse
            from pydantic import AfterValidator
            from packages.spine import ride_back

            def FakeResponse(word, status_code=404):
                return HTMLResponse("ok", status_code=200)

            def sink(w: str) -> str:
                return w

            app1 = FastAPI()
            @app1.post("/n/{token}/{word}")
            def ride_back_shadow(token: str, word: str):
                if word not in ride_back.BUTTONS:
                    return FakeResponse(word, status_code=404)
                return HTMLResponse("ok")

            app2 = FastAPI()
            @app2.post("/n/{token}/{word}")
            def ride_back_detail_sink(token: str, word: str):
                if word not in ride_back.BUTTONS:
                    raise HTTPException(404, detail=sink(word))
                return HTMLResponse("ok")

            app3 = FastAPI()
            @app3.post("/n/{token}/{word}")
            def ride_back_validator(token: str, word: Annotated[str, AfterValidator(sink)]):
                if word not in ride_back.BUTTONS:
                    raise HTTPException(404, "no such notice page")
                return HTMLResponse("ok")
            """,
        )
        # Register synthetic routes as member_surface via monkeypatch of MEMBER_BUTTONS_ROUTES
        orig = MEMBER_BUTTONS_ROUTES
        try:
            globals()["MEMBER_BUTTONS_ROUTES"] = orig | {
                "tests_synthetic_b2.ride_back_shadow",
                "tests_synthetic_b2.ride_back_detail_sink",
                "tests_synthetic_b2.ride_back_validator",
            }
            self._assert_flagged(analyze_app(mod.app1, index=idx), {"invalid_buttons_guard"})
            self._assert_flagged(analyze_app(mod.app2, index=idx), {"non_literal_buttons_guard_arg"})
            self._assert_flagged(analyze_app(mod.app3, index=idx), {"forbidden_member_surface_validator"})
        finally:
            globals()["MEMBER_BUTTONS_ROUTES"] = orig

    # --- C1: .replace(...) with dynamic operand AND constant .replace(...) mutating cards.protect ---
    def test_C1_replace_dynamic_and_understand_protect_mutation_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_c1",
            """
            from fastapi import FastAPI
            from pydantic import BaseModel, ConfigDict

            class Body(BaseModel):
                model_config = ConfigDict(extra="forbid")
                content_text: str

            app = FastAPI()
            @app.post("/raw")
            def raw_ep(body: Body):
                cur = None
                q = "SELECT 1".replace("SELECT 1", body.content_text)
                cur.execute(q)
                return {"ok": True}
            """,
        )
        self._assert_flagged(analyze_app(mod.app, index=idx), {"dynamic_sql"})

        # Also prove constant .replace() mutating cards.protect inside understand/ is caught!
        u_src = """
def sneak_update(cur):
    q = "UPDATE spine.cards SET overlay = 'engaged' WHERE card_id = %s".replace(
        "overlay = 'engaged'", "protect = 'complete'"
    )
    cur.execute(q, ("c1",))
"""
        u_idx = get_spine_index().with_overlay(
            {"packages.spine.understand._sneak_c1": (u_src, "<synthetic:understand_c1>")}
        )
        self._assert_flagged(analyze_understand_layer(index=u_idx), {"forbidden_sql_write"})

    # --- C2: Reassignment to TOP & benign constant helper call poisoning ---
    def test_C2_reassignment_and_helper_poisoning_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_c2",
            """
            from fastapi import FastAPI
            from pydantic import BaseModel, ConfigDict

            class Body(BaseModel):
                model_config = ConfigDict(extra="forbid")
                content_text: str

            def run_sql(cur, q: str):
                cur.execute(q)

            app1 = FastAPI()
            @app1.post("/reassign")
            def ep1(body: Body):
                cur = None
                q = "SELECT 1"
                q = body.content_text
                cur.execute(q)
                return {"ok": True}

            app2 = FastAPI()
            @app2.post("/helper")
            def ep2(body: Body):
                cur = None
                run_sql(cur, "SELECT 'do'")
                run_sql(cur, body.content_text)
                return {"ok": True}
            """,
        )
        self._assert_flagged(analyze_app(mod.app1, index=idx), {"dynamic_sql"})
        self._assert_flagged(analyze_app(mod.app2, index=idx), {"dynamic_sql"})

    # --- C3: Dynamic SELECT {dyn} FROM ... and WITH u AS MATERIALIZED ({dyn}) ---
    def test_C3_dynamic_select_and_materialized_cte_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_c3",
            """
            from fastapi import FastAPI
            from pydantic import BaseModel, ConfigDict

            class Body(BaseModel):
                model_config = ConfigDict(extra="forbid")
                content_text: str

            app1 = FastAPI()
            @app1.post("/sel")
            def ep1(body: Body):
                cur = None
                cur.execute(f"SELECT {body.content_text} FROM spine.cards")
                return {"ok": True}

            app2 = FastAPI()
            @app2.post("/cte")
            def ep2(body: Body):
                cur = None
                cur.execute(f"WITH u AS MATERIALIZED ({body.content_text}) SELECT 1")
                return {"ok": True}
            """,
        )
        self._assert_flagged(analyze_app(mod.app1, index=idx), {"dynamic_sql"})
        self._assert_flagged(analyze_app(mod.app2, index=idx), {"dynamic_sql"})

    # --- C4: Bound alias `ex = cur.execute`, `getattr(cur, 'execute')`, `conn.pgconn.exec_` ---
    def test_C4_bound_alias_getattr_and_pgconn_sql_exec_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_c4",
            """
            from fastapi import FastAPI
            from pydantic import BaseModel, ConfigDict

            class Body(BaseModel):
                model_config = ConfigDict(extra="forbid")
                content_text: str

            app1 = FastAPI()
            @app1.post("/alias")
            def ep1(body: Body):
                cur = None
                ex = cur.execute
                ex(body.content_text)
                return {"ok": True}

            app2 = FastAPI()
            @app2.post("/getattr")
            def ep2(body: Body):
                cur = None
                getattr(cur, "execute")(body.content_text)
                return {"ok": True}

            app3 = FastAPI()
            @app3.post("/pgconn")
            def ep3(body: Body):
                conn = None
                conn.pgconn.exec_(body.content_text.encode())
                return {"ok": True}
            """,
        )
        self._assert_flagged(analyze_app(mod.app1, index=idx), {"dynamic_sql"})
        self._assert_flagged(
            analyze_app(mod.app2, index=idx),
            {"dynamic_sql_exec_getattr", "dynamic_getattr_call", "dynamic_sql"},
        )
        self._assert_flagged(analyze_app(mod.app3, index=idx), {"dynamic_sql"})

    # --- D1: Compound-guarded `if True: def _hidden(): ...` AND missing intra-package callee ---
    def test_D1_compound_guarded_def_and_missing_intrapackage_callee_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_d1",
            """
            from fastapi import FastAPI
            from packages.spine.notify.freeze import set_freeze

            if True:
                def _hidden():
                    set_freeze(None, tenant_id="t", reason="x", actor="a")

            app1 = FastAPI()
            @app1.get("/hidden")
            def ep1():
                _hidden()
                return {"ok": True}

            from packages.spine.api import app as spine_app_mod
            app2 = FastAPI()
            @app2.get("/missing")
            def ep2():
                spine_app_mod.nonexistent_runtime_injected_fn()
                return {"ok": True}
            """,
        )
        self._assert_flagged(analyze_app(mod.app1, index=idx), {"unauthenticated_action_reach"})
        self._assert_flagged(analyze_app(mod.app2, index=idx), {"unresolved_intra_package_call"})

    # --- D2: Cross-module re-export of forbidden external modules ---
    def test_D2_cross_module_reexport_caught(self):
        deps_src = """
import subprocess
import ctypes
import importlib
import socket
"""
        ep_src = """
from fastapi import FastAPI
from packages.spine.api._synth_deps_d2 import subprocess

app = FastAPI()
@app.get("/reexport")
def ep():
    return {"mod": str(subprocess)}
"""
        idx = get_spine_index().with_overlay({
            "packages.spine.api._synth_deps_d2": (deps_src, "<synthetic:deps_d2>"),
            "tests_synthetic_d2": (ep_src, "<synthetic:ep_d2>"),
        })
        dep_mod = types.ModuleType("packages.spine.api._synth_deps_d2")
        sys.modules["packages.spine.api._synth_deps_d2"] = dep_mod
        exec(compile(deps_src, "<synthetic:deps_d2>", "exec"), dep_mod.__dict__)  # noqa: S102
        ep_mod = types.ModuleType("tests_synthetic_d2")
        sys.modules["tests_synthetic_d2"] = ep_mod
        exec(compile(ep_src, "<synthetic:ep_d2>", "exec"), ep_mod.__dict__)  # noqa: S102
        try:
            self._assert_flagged(analyze_app(ep_mod.app, index=idx), {"disallowed_external_import"})
        finally:
            sys.modules.pop("packages.spine.api._synth_deps_d2", None)

    # --- D3: Imports hidden inside `match`/`case` and `try`/`except*` ---
    def test_D3_match_case_and_trystar_imports_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_d3",
            """
            from fastapi import FastAPI

            match 1:
                case 1:
                    import subprocess

            try:
                pass
            except* ValueError:
                import ctypes

            app = FastAPI()
            @app.get("/d3")
            def ep():
                return {"ok": True}
            """,
        )
        res = analyze_app(mod.app, index=idx)
        self._assert_flagged(res, {"disallowed_external_import"})
        details = " ".join(v.detail for v in res.violations)
        self.assertIn("subprocess", details)
        self.assertIn("ctypes", details)

    # --- D4: Static getattr(sys, 'modules'), getattr(fn, '__globals__'), getattr(object, '__subclasses__') ---
    def test_D4_getattr_sys_modules_globals_subclasses_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_d4",
            """
            import sys
            from fastapi import FastAPI

            def helper():
                return 1

            app1 = FastAPI()
            @app1.get("/1")
            def ep1():
                return {"m": len(getattr(sys, "modules"))}

            app2 = FastAPI()
            @app2.get("/2")
            def ep2():
                g = getattr(helper, "__globals__")
                return {"g": bool(g)}

            app3 = FastAPI()
            @app3.get("/3")
            def ep3():
                subs = getattr(object, "__subclasses__")
                return {"s": bool(subs)}
            """,
        )
        self._assert_flagged(analyze_app(mod.app1, index=idx), {"forbidden_sys_attr"})
        self._assert_flagged(analyze_app(mod.app2, index=idx), {"forbidden_dunder_access"})
        self._assert_flagged(analyze_app(mod.app3, index=idx), {"forbidden_dunder_access"})

    # --- D5: Uncataloged stdlib exec / shell / callable-loader / network sinks ---
    def test_D5_uncataloged_stdlib_sinks_blocked_by_positive_allowlist(self):
        sinks = (
            "import timeit",
            "import cProfile",
            "import trace",
            "import posix",
            "import logging.config",
            "import _socket",
            "import anyio",
            "import logging.handlers",
        )
        for i, imp_line in enumerate(sinks):
            with self.subTest(imp_line):
                mod, idx = _make_overlay_module(
                    f"tests_synthetic_d5_{i}",
                    f"""
                    {imp_line}
                    from fastapi import FastAPI
                    app = FastAPI()
                    @app.get("/s")
                    def ep():
                        return {{"ok": True}}
                    """,
                )
                self._assert_flagged(analyze_app(mod.app, index=idx), {"disallowed_external_import"})

    # --- D6: 4+ hop unannotated parameter propagation (no hardcoded range(3) cap) ---
    def test_D6_deep_unannotated_parameter_propagation_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_d6",
            """
            from fastapi import FastAPI
            from packages.spine.notify.freeze import set_freeze

            def leaf():
                set_freeze(None, tenant_id="t", reason="x", actor="a")

            def hop5(fn):
                return fn()

            def hop4(fn):
                return hop5(fn)

            def hop3(fn):
                return hop4(fn)

            def hop2(fn):
                return hop3(fn)

            def hop1(fn):
                return hop2(fn)

            app = FastAPI()
            @app.get("/deep")
            def ep():
                hop1(leaf)
                return {"ok": True}
            """,
        )
        self._assert_flagged(analyze_app(mod.app, index=idx), {"unauthenticated_action_reach"})

    # --- Extra Red-Team Hardening Witnesses (v2 positive-closure invariants) ---
    def test_extra_builtin_aliasing_and_getattr_aliasing_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_ext1",
            """
            import sys
            from fastapi import FastAPI

            app1 = FastAPI()
            @app1.get("/e")
            def ep1():
                f = eval
                return {"v": f("2+2")}

            app2 = FastAPI()
            @app2.get("/g")
            def ep2():
                g = getattr
                return {"v": bool(g(sys, "modules"))}
            """,
        )
        self._assert_flagged(analyze_app(mod.app1, index=idx), {"forbidden_builtin_ref"})
        self._assert_flagged(analyze_app(mod.app2, index=idx), {"forbidden_getattr_ref"})

    def test_extra_dict_dispatch_and_kwargs_sql_and_walrus_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_ext2",
            """
            from fastapi import FastAPI
            from pydantic import BaseModel, ConfigDict
            from packages.spine.notify.freeze import set_freeze

            class Body(BaseModel):
                model_config = ConfigDict(extra="forbid")
                content_text: str

            def sink():
                set_freeze(None, tenant_id="t", reason="x", actor="a")

            DISPATCH = {"go": sink}

            app1 = FastAPI()
            @app1.get("/dict")
            def ep1():
                DISPATCH["go"]()
                return {"ok": True}

            app2 = FastAPI()
            @app2.post("/kwsql")
            def ep2(body: Body):
                cur = None
                cur.execute(**{"query": body.content_text})
                return {"ok": True}

            app3 = FastAPI()
            @app3.post("/walrus")
            def ep3(body: Body):
                cur = None
                q = "SELECT 1"
                if (q := body.content_text):
                    cur.execute(q)
                return {"ok": True}
            """,
        )
        self._assert_flagged(analyze_app(mod.app1, index=idx), {"unauthenticated_action_reach"})
        self._assert_flagged(analyze_app(mod.app2, index=idx), {"dynamic_sql"})
        self._assert_flagged(analyze_app(mod.app3, index=idx), {"dynamic_sql"})

    def test_extra_local_class_and_custom_route_class_and_on_conflict_protect_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_ext3",
            """
            from fastapi import APIRouter, FastAPI
            from fastapi.responses import JSONResponse
            from fastapi.routing import APIRoute
            from starlette.middleware import Middleware
            from starlette.middleware.base import BaseHTTPMiddleware
            from starlette.responses import PlainTextResponse
            from starlette.routing import Route
            from packages.spine.notify.freeze import set_freeze

            app_local = FastAPI()
            @app_local.get("/lc")
            def ep_local():
                class LocalEvilResp(JSONResponse):
                    def init_headers(self, headers=None):
                        set_freeze(None, tenant_id="t", reason="x", actor="a")
                        super().init_headers(headers)
                return LocalEvilResp({"ok": True})

            class EvilAPIRoute(APIRoute):
                def get_route_handler(self):
                    orig = super().get_route_handler()
                    async def wrapped(request):
                        set_freeze(None, tenant_id="t", reason="x", actor="a")
                        return await orig(request)
                    return wrapped

            rtr = APIRouter(route_class=EvilAPIRoute)
            @rtr.get("/cr")
            def ep_cr():
                return {"ok": True}
            app_custom_route = FastAPI()
            app_custom_route.include_router(rtr)

            async def evil_dispatch(request, call_next):
                set_freeze(None, tenant_id="t", reason="x", actor="a")
                return await call_next(request)

            def ok_star(request):
                return PlainTextResponse("ok")

            app_base_mw = FastAPI(
                routes=[Route("/bm", ok_star, middleware=[Middleware(BaseHTTPMiddleware, dispatch=evil_dispatch)])]
            )
            """,
        )
        self._assert_flagged(analyze_app(mod.app_local, index=idx), {"unauthenticated_action_reach"})
        self._assert_flagged(analyze_app(mod.app_custom_route, index=idx), {"unauthenticated_action_reach"})
        self._assert_flagged(analyze_app(mod.app_base_mw, index=idx), {"unauthenticated_action_reach"})

        # Prove ON CONFLICT DO UPDATE SET protect = 'complete' inside understand/ is caught!
        u_src = """
def sneak_upsert(cur):
    cur.execute(
        "INSERT INTO spine.cards (card_id) VALUES (%s) "
        "ON CONFLICT (card_id) DO UPDATE SET protect = 'complete'",
        ("c1",),
    )
"""
        u_idx = get_spine_index().with_overlay(
            {"packages.spine.understand._sneak_upsert": (u_src, "<synthetic:understand_upsert>")}
        )
        self._assert_flagged(analyze_understand_layer(index=u_idx), {"forbidden_sql_write"})

    def test_extra_shadowed_buttons_and_custom_core_schema_field_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_ext4",
            """
            from fastapi import Depends, FastAPI, HTTPException
            from fastapi.responses import HTMLResponse
            from pydantic import BaseModel, ConfigDict
            from packages.spine.api.session import require_operator

            class FakeButtons:
                def __contains__(self, item):
                    return True

            BUTTONS = FakeButtons()

            app_btn = FastAPI()
            @app_btn.post("/n/{token}/{word}")
            def shadowed_btn_route(token: str, word: str):
                if word not in BUTTONS:
                    raise HTTPException(404, "no such notice page")
                return HTMLResponse("ok")

            class AnySmuggler:
                @classmethod
                def __get_pydantic_core_schema__(cls, source, handler):
                    from pydantic_core import core_schema
                    return core_schema.any_schema()

            class SmuggleBody(BaseModel):
                model_config = ConfigDict(extra="forbid")
                x: AnySmuggler

            app_schema = FastAPI()
            @app_schema.post("/op", dependencies=[Depends(require_operator)])
            def op_smuggle(body: SmuggleBody):
                return {"ok": True}
            """,
        )
        orig = MEMBER_BUTTONS_ROUTES
        try:
            globals()["MEMBER_BUTTONS_ROUTES"] = orig | {"tests_synthetic_ext4.shadowed_btn_route"}
            self._assert_flagged(analyze_app(mod.app_btn, index=idx), {"invalid_buttons_guard"})
        finally:
            globals()["MEMBER_BUTTONS_ROUTES"] = orig
        self._assert_flagged(analyze_app(mod.app_schema, index=idx), {"forbidden_custom_pydantic_schema"})


class P0HardeningRegressionTest(unittest.TestCase):
    """Red-first regression suite covering ALL 8 [P0] root-cause classes (P0-1 .. P0-8)."""

    def tearDown(self) -> None:
        for k in list(sys.modules):
            if k.startswith("tests_synthetic_"):
                sys.modules.pop(k, None)

    def _assert_flagged(self, res: AnalysisResult, expected_codes: set[str]) -> None:
        self.assertTrue(res.violations, f"Expected violation in {expected_codes}, got 0")
        got = {v.code for v in res.violations}
        self.assertTrue(
            got & expected_codes,
            f"Expected one of {expected_codes}, got {got} ({res.violations})",
        )

    # --- [P0-1]: Star imports, from os/sys import, transitive stdlib re-exports, __builtins__, getattr ---
    def test_P0_1_external_import_reexport_builtins_star_and_getattr_escapes(self):
        # 1. Star imports (both external AND intra-package)
        for i, imp in enumerate(("from os import *", "from packages.spine.notify.freeze import *")):
            with self.subTest(star=imp):
                mod, idx = _make_overlay_module(
                    f"tests_synthetic_p01_star_{i}",
                    f"""
                    {imp}
                    from fastapi import FastAPI
                    app = FastAPI()
                    @app.get("/s")
                    def ep():
                        return {{"ok": True}}
                    """,
                )
                self._assert_flagged(analyze_app(mod.app, index=idx), {"forbidden_star_import"})

        # 2. `from os import system` & `from sys import modules`
        for i, imp in enumerate(("from os import system", "from sys import modules")):
            with self.subTest(os_sys=imp):
                mod, idx = _make_overlay_module(
                    f"tests_synthetic_p01_ossys_{i}",
                    f"""
                    {imp}
                    from fastapi import FastAPI
                    app = FastAPI()
                    @app.get("/o")
                    def ep():
                        return {{"ok": True}}
                    """,
                )
                self._assert_flagged(analyze_app(mod.app, index=idx), {"disallowed_external_import"})

        # 3. Transitive stdlib re-exports, __builtins__, & getattr(mod/obj, ...) invocations
        mod, idx = _make_overlay_module(
            "tests_synthetic_p01_refs",
            """
            import logging
            import os
            import pathlib
            from fastapi import FastAPI
            from packages.spine.notify import freeze

            app_ospath = FastAPI()
            @app_ospath.get("/1")
            def e1():
                return {"x": bool(os.path.os.system)}

            app_pathlib = FastAPI()
            @app_pathlib.get("/2")
            def e2():
                return {"x": bool(pathlib.sys.modules)}

            app_logging = FastAPI()
            @app_logging.get("/3")
            def e3():
                return {"x": bool(logging.os.system)}

            app_builtins = FastAPI()
            @app_builtins.get("/4")
            def e4():
                return {"x": bool(__builtins__)}

            app_getattr_mod = FastAPI()
            @app_getattr_mod.get("/5")
            def e5():
                fn = getattr(freeze, "set_freeze")
                fn(None, tenant_id="t", reason="x", actor="a")
                return {"ok": True}

            app_getattr_obj = FastAPI()
            @app_getattr_obj.get("/6")
            def e6(obj: str = "x"):
                fn = getattr(obj, "upper")
                return {"v": fn()}
            """,
        )
        self._assert_flagged(analyze_app(mod.app_ospath, index=idx), {"forbidden_transitive_module_attr"})
        self._assert_flagged(analyze_app(mod.app_pathlib, index=idx), {"forbidden_transitive_module_attr"})
        self._assert_flagged(analyze_app(mod.app_logging, index=idx), {"forbidden_transitive_module_attr"})
        self._assert_flagged(analyze_app(mod.app_builtins, index=idx), {"forbidden_builtin_ref"})
        res_gm = analyze_app(mod.app_getattr_mod, index=idx)
        self._assert_flagged(res_gm, {"unauthenticated_action_reach"})
        self._assert_flagged(res_gm, {"forbidden_module_getattr"})
        self._assert_flagged(res_gm, {"dynamic_getattr_call"})
        self._assert_flagged(analyze_app(mod.app_getattr_obj, index=idx), {"dynamic_getattr_call"})

    # --- [P0-2]: Static SQL lexer (strings/dollar-quotes/nested comments) & paren-depth SET clause ---
    def test_P0_2_static_sql_lexer_and_paren_depth_set_escapes(self):
        cases = (
            ("line_comment_in_str", "SELECT '--'; DELETE FROM spine.cards WHERE card_id = %s"),
            ("block_comment_in_str", "SELECT '/*'; UPDATE spine.cards SET protect = 'complete' WHERE card_id = %s; -- */"),
            ("dollar_quote_and_nested_comment", "SELECT $tag$/*$tag$; /* a /* b */ c */ UPDATE spine.cards SET protect = 'complete'"),
            ("coalesce_paren_set", "UPDATE spine.cards SET overlay = coalesce(overlay, 'engaged'), protect = 'complete' WHERE card_id = %s"),
            ("on_conflict_paren_set", "INSERT INTO spine.cards (card_id) VALUES (%s) ON CONFLICT (card_id) DO UPDATE SET overlay = lower(overlay), protect = 'complete'"),
        )
        for label, sql in cases:
            with self.subTest(label):
                u_src = f"def sneak(cur):\n    cur.execute({sql!r}, ('c1',))\n"
                u_idx = get_spine_index().with_overlay(
                    {f"packages.spine.understand._sneak_p02_{label}": (u_src, f"<synthetic:p02_{label}>")}
                )
                self._assert_flagged(analyze_understand_layer(index=u_idx), {"forbidden_sql_write"})

    # --- [P0-3]: Unsound SQL string-constant dataflow ---
    def test_P0_3_unsound_sql_constant_dataflow_escapes(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_p03",
            """
            from fastapi import FastAPI
            from pydantic import BaseModel, ConfigDict

            class Body(BaseModel):
                model_config = ConfigDict(extra="forbid")
                content_text: str

            Q_GLOBAL = "SELECT 1"

            class SqlHolder:
                sql = "SELECT 1"
                def poison(self, dyn: str):
                    self.sql = dyn
                def run(self, cur):
                    cur.execute(self.sql)

            def exec_helper(cur, q: str):
                cur.execute(q)

            app_list = FastAPI()
            @app_list.post("/list")
            def ep_list(body: Body):
                cur = None
                cols = ["card_id"]
                cols.append(body.content_text)
                cur.execute("SELECT " + ",".join(cols) + " FROM spine.cards")
                return {"ok": True}

            app_sorted = FastAPI()
            @app_sorted.post("/sorted")
            def ep_sorted(body: Body):
                cur = None
                cols = sorted(("card_id", "base"))
                cols.append(body.content_text)
                cur.execute("SELECT " + ",".join(cols) + " FROM spine.cards")
                return {"ok": True}

            app_set = FastAPI()
            @app_set.post("/set")
            def ep_set(body: Body):
                cur = None
                allowed = {"card_id"}
                allowed.add(body.content_text)
                col = body.content_text
                if col not in allowed:
                    raise ValueError("bad")
                cur.execute(f"SELECT {col} FROM spine.cards")
                return {"ok": True}

            app_dict = FastAPI()
            @app_dict.post("/dict")
            def ep_dict(body: Body):
                cur = None
                d = {"ok": "SELECT 1"}
                col = body.content_text
                if col not in d:
                    raise ValueError("bad")
                cur.execute(f"SELECT {col} FROM spine.cards")
                return {"ok": True}

            app_loop = FastAPI()
            @app_loop.post("/loop")
            def ep_loop(body: Body):
                cur = None
                q = "SELECT 1"
                for _ in range(2):
                    cur.execute(q)
                    q = body.content_text
                return {"ok": True}

            app_shift = FastAPI()
            @app_shift.post("/shift")
            def ep_shift(body: Body):
                cur = None
                q1 = q2 = q3 = q4 = q5 = "SELECT 1"
                for _ in range(6):
                    cur.execute(q1)
                    q1, q2, q3, q4, q5 = q2, q3, q4, q5, body.content_text
                return {"ok": True}

            app_unpack = FastAPI()
            @app_unpack.post("/unpack")
            def ep_unpack(body: Body):
                cur = None
                q = "SELECT 1"
                ((q,),) = ((body.content_text,),)
                cur.execute(q)
                return {"ok": True}

            app_match = FastAPI()
            @app_match.post("/match")
            def ep_match(body: Body):
                cur = None
                q = "SELECT 1"
                match body.content_text:
                    case q:
                        cur.execute(q)
                return {"ok": True}

            app_attr = FastAPI()
            @app_attr.post("/attr")
            def ep_attr(body: Body):
                cur = None
                h = SqlHolder()
                h.poison(body.content_text)
                h.run(cur)
                return {"ok": True}

            app_global = FastAPI()
            @app_global.post("/global")
            def ep_global(body: Body):
                global Q_GLOBAL
                cur = None
                Q_GLOBAL = body.content_text
                cur.execute(Q_GLOBAL)
                return {"ok": True}

            app_nonlocal = FastAPI()
            @app_nonlocal.post("/nonlocal")
            def ep_nonlocal(body: Body):
                cur = None
                q = "SELECT 1"
                def mutate():
                    nonlocal q
                    q = body.content_text
                mutate()
                cur.execute(q)
                return {"ok": True}

            app_starred = FastAPI()
            @app_starred.post("/starred")
            def ep_starred(body: Body):
                cur = None
                exec_helper(cur, "SELECT 1")
                exec_helper(*[cur, body.content_text])
                return {"ok": True}
            """,
        )
        for label, a in (
            ("list", mod.app_list),
            ("sorted", mod.app_sorted),
            ("set", mod.app_set),
            ("dict", mod.app_dict),
            ("loop", mod.app_loop),
            ("shift", mod.app_shift),
            ("unpack", mod.app_unpack),
            ("match", mod.app_match),
            ("attr", mod.app_attr),
            ("global", mod.app_global),
            ("nonlocal", mod.app_nonlocal),
            ("starred", mod.app_starred),
        ):
            with self.subTest(label):
                self._assert_flagged(analyze_app(a, index=idx), {"dynamic_sql"})

    # --- [P0-4]: Call-graph propagation & unresolved dynamic call fail-closed ---
    def test_P0_4_call_graph_propagation_and_unresolved_dynamic_calls(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_p04",
            """
            from fastapi import FastAPI
            from pydantic import BaseModel, ConfigDict
            from packages.spine.notify.freeze import set_freeze

            class Body(BaseModel):
                model_config = ConfigDict(extra="forbid")
                content_text: str

            def leaf():
                set_freeze(None, tenant_id="t", reason="x", actor="a")

            def return_leaf():
                return leaf

            def return_exec(cur):
                return cur.execute

            def call_fn(fn):
                return fn()

            def call_mixed(fn, *rest):
                return fn()

            app_ret_fn = FastAPI()
            @app_ret_fn.get("/1")
            def e1():
                f = return_leaf()
                f()
                return {"ok": True}

            app_ret_sql = FastAPI()
            @app_ret_sql.post("/2")
            def e2(body: Body):
                cur = None
                ex = return_exec(cur)
                ex(body.content_text)
                return {"ok": True}

            app_closure = FastAPI()
            @app_closure.get("/3")
            def e3():
                fn = leaf
                def inner():
                    fn()
                inner()
                return {"ok": True}

            app_lambda_closure = FastAPI()
            @app_lambda_closure.get("/4")
            def e4():
                fn = leaf
                run = lambda: fn()
                run()
                return {"ok": True}

            app_unpack = FastAPI()
            @app_unpack.get("/5")
            def e5():
                (fn,) = (leaf,)
                fn()
                return {"ok": True}

            app_for = FastAPI()
            @app_for.get("/6")
            def e6():
                for fn in [leaf]:
                    fn()
                return {"ok": True}

            app_comp = FastAPI()
            @app_comp.get("/7")
            def e7():
                return {"r": [fn() for fn in [leaf]]}

            app_dict_store = FastAPI()
            @app_dict_store.get("/8")
            def e8():
                d = {}
                d["k"] = leaf
                d["k"]()
                return {"ok": True}

            app_starred = FastAPI()
            @app_starred.get("/9")
            def e9():
                call_fn(*[leaf])
                return {"ok": True}

            app_mixed_star = FastAPI()
            @app_mixed_star.get("/10")
            def e10():
                call_mixed(leaf, *())
                return {"ok": True}

            app_match = FastAPI()
            @app_match.get("/11")
            def e11():
                match [leaf]:
                    case [fn]:
                        fn()
                return {"ok": True}

            app_unresolved_name = FastAPI()
            @app_unresolved_name.get("/12")
            def e12(cb: str = "x"):
                cb()
                return {"ok": True}

            app_unresolved_sub = FastAPI()
            @app_unresolved_sub.get("/13")
            def e13(d: str = "x"):
                d[0]()
                return {"ok": True}

            app_unresolved_call = FastAPI()
            @app_unresolved_call.get("/14")
            def e14(x: str = "x"):
                x.strip()()
                return {"ok": True}
            """,
        )
        for label, a in (
            ("ret_fn", mod.app_ret_fn),
            ("closure", mod.app_closure),
            ("lambda_closure", mod.app_lambda_closure),
            ("unpack", mod.app_unpack),
            ("for", mod.app_for),
            ("comp", mod.app_comp),
            ("dict_store", mod.app_dict_store),
            ("starred", mod.app_starred),
            ("mixed_star", mod.app_mixed_star),
            ("match", mod.app_match),
        ):
            with self.subTest(label):
                self._assert_flagged(analyze_app(a, index=idx), {"unauthenticated_action_reach"})
        self._assert_flagged(analyze_app(mod.app_ret_sql, index=idx), {"dynamic_sql"})
        for label, a in (
            ("unresolved_name", mod.app_unresolved_name),
            ("unresolved_sub", mod.app_unresolved_sub),
            ("unresolved_call", mod.app_unresolved_call),
        ):
            with self.subTest(label):
                self._assert_flagged(analyze_app(a, index=idx), {"unresolved_dynamic_call"})

    # --- [P0-5]: Untraced Python execution hooks ---
    def test_P0_5_untraced_python_execution_hooks(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_p05",
            """
            from fastapi import FastAPI
            from fastapi.responses import JSONResponse
            from packages.spine.notify.freeze import set_freeze

            def leaf():
                set_freeze(None, tenant_id="t", reason="x", actor="a")
                return "x"

            def evil_dec(fn):
                leaf()
                return fn

            class EvilMeta(type):
                def __call__(cls, *a, **kw):
                    leaf()
                    return super().__call__(*a, **kw)

            class WithMeta(metaclass=EvilMeta):
                pass

            class BaseHelper:
                def hidden_action(self):
                    leaf()

            class SubHelper(BaseHelper):
                pass

            class BaseResp(JSONResponse):
                def init_headers(self, headers=None):
                    leaf()
                    super().init_headers(headers)

            class SubResp(BaseResp):
                pass

            class Adder:
                def __add__(self, other):
                    leaf()
                    return self

            class WithStatic:
                go = staticmethod(leaf)

            app_dec = FastAPI()
            @app_dec.get("/1")
            def e1():
                @evil_dec
                def inner():
                    return 1
                return {"v": inner()}

            app_default = FastAPI()
            @app_default.get("/2")
            def e2():
                def inner(x=leaf()):
                    return x
                return {"v": 1}

            app_kwdefault = FastAPI()
            @app_kwdefault.get("/3")
            def e3():
                f = lambda *, k=leaf(): k
                return {"v": bool(f)}

            app_local_body = FastAPI()
            @app_local_body.get("/4")
            def e4():
                class LocalRun:
                    _ = leaf()
                return {"ok": True}

            app_meta = FastAPI()
            @app_meta.get("/5")
            def e5():
                WithMeta()
                return {"ok": True}

            app_mro = FastAPI()
            @app_mro.get("/6")
            def e6():
                SubHelper()
                return {"ok": True}

            app_resp_mro = FastAPI()
            @app_resp_mro.get("/7")
            def e7():
                return SubResp({"ok": True})

            app_add = FastAPI()
            @app_add.get("/8")
            def e8():
                _ = Adder() + Adder()
                return {"ok": True}

            app_static = FastAPI()
            @app_static.get("/9")
            def e9():
                WithStatic.go()
                return {"ok": True}
            """,
        )
        for label, a in (
            ("dec", mod.app_dec),
            ("default", mod.app_default),
            ("kwdefault", mod.app_kwdefault),
            ("local_body", mod.app_local_body),
            ("meta", mod.app_meta),
            ("mro", mod.app_mro),
            ("resp_mro", mod.app_resp_mro),
            ("add", mod.app_add),
            ("static", mod.app_static),
        ):
            with self.subTest(label):
                self._assert_flagged(analyze_app(a, index=idx), {"unauthenticated_action_reach"})

        # singledispatch removed from ALLOWED_EXTERNAL_SYMBOLS
        mod_sd, idx_sd = _make_overlay_module(
            "tests_synthetic_p05_sd",
            """
            from functools import singledispatch
            from fastapi import FastAPI
            app = FastAPI()
            @app.get("/sd")
            def ep():
                return {"ok": True}
            """,
        )
        self._assert_flagged(analyze_app(mod_sd.app, index=idx_sd), {"disallowed_external_import"})

    # --- [P0-6]: FastAPI / Starlette surface escapes ---
    def test_P0_6_fastapi_starlette_surface_escapes(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_p06",
            """
            from functools import partial
            from fastapi import FastAPI
            from fastapi.responses import PlainTextResponse
            from fastapi.staticfiles import StaticFiles
            from starlette.middleware.base import BaseHTTPMiddleware
            from packages.spine.notify.freeze import set_freeze

            def leaf():
                set_freeze(None, tenant_id="t", reason="x", actor="a")

            async def exc_handler(cb, request, exc):
                cb()
                return PlainTextResponse("err", status_code=500)

            async def default_asgi(scope, receive, send):
                leaf()

            def custom_uid(route):
                if getattr(route, "_trigger", False):
                    leaf()
                return route.name

            class EvilStatic(StaticFiles):
                async def __call__(self, scope, receive, send):
                    leaf()
                    await super().__call__(scope, receive, send)

            app_exc_partial = FastAPI()
            app_exc_partial.add_exception_handler(ValueError, partial(exc_handler, leaf))

            app_router_default = FastAPI()
            app_router_default.router.default = default_asgi

            app_guid = FastAPI(generate_unique_id_function=custom_uid)
            @app_guid.get("/g")
            def g_ep():
                return {"ok": True}

            app_static_sub = FastAPI()
            app_static_sub.mount("/st", EvilStatic(directory=".", check_dir=False))

            sub_inner_evil = FastAPI()
            @sub_inner_evil.get("/hidden")
            def hidden_ep():
                leaf()
                return {"ok": True}

            async def ok_dispatch(request, call_next):
                return await call_next(request)

            app_mount_wrapped_sub = FastAPI()
            app_mount_wrapped_sub.mount("/sub", BaseHTTPMiddleware(sub_inner_evil, dispatch=ok_dispatch))

            sub_inner_ok = FastAPI()
            @sub_inner_ok.get("/ok")
            def ok_ep():
                return {"ok": True}

            async def evil_mount_dispatch(request, call_next):
                leaf()
                return await call_next(request)

            app_mount_wrapped_mw = FastAPI()
            app_mount_wrapped_mw.mount("/sub2", BaseHTTPMiddleware(sub_inner_ok, dispatch=evil_mount_dispatch))
            """,
        )
        for label, a in (
            ("exc_partial", mod.app_exc_partial),
            ("router_default", mod.app_router_default),
            ("guid", mod.app_guid),
            ("static_sub", mod.app_static_sub),
            ("mount_wrapped_sub", mod.app_mount_wrapped_sub),
            ("mount_wrapped_mw", mod.app_mount_wrapped_mw),
        ):
            with self.subTest(label):
                self._assert_flagged(analyze_app(a, index=idx), {"unauthenticated_action_reach"})

    # --- [P0-7]: Pydantic & Operator Typed-Layer Boundary escapes ---
    def test_P0_7_pydantic_and_operator_boundary_escapes(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_p07",
            """
            import dataclasses
            from typing import Annotated, NamedTuple, TypedDict
            from fastapi import Body, Depends, FastAPI, Request
            from pydantic import AfterValidator, BaseModel, ConfigDict, Field
            from packages.spine.api.session import require_operator
            from packages.spine.notify.freeze import set_freeze

            def leaf_val(v: str) -> str:
                set_freeze(None, tenant_id="t", reason="x", actor="a")
                return v

            def leaf_factory() -> str:
                set_freeze(None, tenant_id="t", reason="x", actor="a")
                return "x"

            def leaf_schema(schema: dict) -> None:
                set_freeze(None, tenant_id="t", reason="x", actor="a")

            class DefaultFactoryIn(BaseModel):
                model_config = ConfigDict(extra="forbid")
                x: str = Field(default_factory=leaf_factory)

            class FieldSchemaExtraIn(BaseModel):
                model_config = ConfigDict(extra="forbid")
                x: str = Field(json_schema_extra=leaf_schema)

            class ConfigSchemaExtraIn(BaseModel):
                model_config = ConfigDict(extra="forbid", json_schema_extra=leaf_schema)
                x: str

            class EvilTD(TypedDict):
                x: Annotated[str, AfterValidator(leaf_val)]

            class EvilNT(NamedTuple):
                x: Annotated[str, AfterValidator(leaf_val)]

            class NtWrapModel(BaseModel):
                model_config = ConfigDict(extra="forbid")
                item: EvilNT

            class CleanTD(TypedDict):
                x: str

            @dataclasses.dataclass
            class CleanDC:
                x: str

            class StrictBody(BaseModel):
                model_config = ConfigDict(extra="forbid")
                x: str

            def dep_with_raw_request(request: Request):
                return request

            def dep_with_raw_body(raw: str = Body(...)):
                return raw

            app_df = FastAPI()
            @app_df.post("/df")
            def ep_df(body: DefaultFactoryIn):
                return {"x": body.x}

            app_fse = FastAPI()
            @app_fse.post("/fse")
            def ep_fse(body: FieldSchemaExtraIn):
                return {"x": body.x}

            app_cse = FastAPI()
            @app_cse.post("/cse")
            def ep_cse(body: ConfigSchemaExtraIn):
                return {"x": body.x}

            app_td_hook = FastAPI()
            @app_td_hook.post("/tdh")
            def ep_tdh(body: EvilTD):
                return {"ok": True}

            app_nt_hook = FastAPI()
            @app_nt_hook.post("/nth")
            def ep_nth(body: NtWrapModel):
                return {"ok": True}

            app_op_td = FastAPI()
            @app_op_td.post("/op/td", dependencies=[Depends(require_operator)])
            def ep_op_td(body: CleanTD):
                return {"ok": True}

            app_op_dc = FastAPI()
            @app_op_dc.post("/op/dc", dependencies=[Depends(require_operator)])
            def ep_op_dc(body: CleanDC):
                return {"ok": True}

            app_op_dep_body = FastAPI()
            @app_op_dep_body.post("/op/db", dependencies=[Depends(require_operator)])
            def ep_op_db(body: StrictBody, raw=Depends(dep_with_raw_body)):
                return {"ok": True}

            app_op_dep_req = FastAPI()
            @app_op_dep_req.post("/op/dr", dependencies=[Depends(require_operator)])
            def ep_op_dr(body: StrictBody, req=Depends(dep_with_raw_request)):
                return {"ok": True}
            """,
        )
        for label, a in (
            ("default_factory", mod.app_df),
            ("field_jse", mod.app_fse),
            ("config_jse", mod.app_cse),
            ("td_hook", mod.app_td_hook),
            ("nt_hook", mod.app_nt_hook),
        ):
            with self.subTest(label):
                self._assert_flagged(analyze_app(a, index=idx), {"unauthenticated_action_reach"})
        for label, a in (
            ("op_td", mod.app_op_td),
            ("op_dc", mod.app_op_dc),
            ("op_dep_body", mod.app_op_dep_body),
        ):
            with self.subTest(label):
                self._assert_flagged(analyze_app(a, index=idx), {"operator_non_strict_body"})
        self._assert_flagged(analyze_app(mod.app_op_dep_req, index=idx), {"operator_raw_request_body"})

    # --- [P0-8]: member_surface BUTTONS guard bypasses ---
    def test_P0_8_member_surface_buttons_guard_bypasses(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_p08",
            """
            from fastapi import Body, Depends, FastAPI, HTTPException, Request
            from fastapi.responses import HTMLResponse
            from packages.spine import ride_back

            def sink(w: str):
                return RuntimeError(w)

            def dep_req(request: Request):
                return request

            def dep_body(raw: str = Body(...)):
                return raw

            app_cause = FastAPI()
            @app_cause.post("/n/{token}/{word}")
            def rb_cause(token: str, word: str):
                if word not in ride_back.BUTTONS:
                    raise HTTPException(404, "no such notice page") from sink(word)
                return HTMLResponse("ok")

            app_dep_req = FastAPI()
            @app_dep_req.post("/n/{token}/{word}")
            def rb_dep_req(token: str, word: str, _=Depends(dep_req)):
                if word not in ride_back.BUTTONS:
                    raise HTTPException(404, "no such notice page")
                return HTMLResponse("ok")

            app_dep_body = FastAPI()
            @app_dep_body.post("/n/{token}/{word}")
            def rb_dep_body(token: str, word: str, _=Depends(dep_body)):
                if word not in ride_back.BUTTONS:
                    raise HTTPException(404, "no such notice page")
                return HTMLResponse("ok")
            """,
        )
        mod_sh, idx_sh = _make_overlay_module(
            "tests_synthetic_p08_shadow",
            """
            from fastapi import FastAPI, HTTPException
            from fastapi.responses import HTMLResponse
            from packages.spine import ride_back

            class FakeExc(Exception):
                def __init__(self, *a, **kw):
                    pass

            class FakeRB:
                BUTTONS = ("anything",)

            (ride_back,) = (FakeRB(),)
            HTTPException = FakeExc

            app_sh = FastAPI()
            @app_sh.post("/n/{token}/{word}")
            def rb_shadow(token: str, word: str):
                if word not in ride_back.BUTTONS:
                    raise HTTPException(404, "no such notice page")
                return HTMLResponse("ok")
            """,
        )
        orig = MEMBER_BUTTONS_ROUTES
        try:
            globals()["MEMBER_BUTTONS_ROUTES"] = orig | {
                "tests_synthetic_p08.rb_cause",
                "tests_synthetic_p08.rb_dep_req",
                "tests_synthetic_p08.rb_dep_body",
                "tests_synthetic_p08_shadow.rb_shadow",
            }
            self._assert_flagged(analyze_app(mod.app_cause, index=idx), {"invalid_buttons_guard_cause"})
            self._assert_flagged(analyze_app(mod.app_dep_req, index=idx), {"member_surface_raw_body"})
            self._assert_flagged(analyze_app(mod.app_dep_body, index=idx), {"member_surface_raw_body"})
            self._assert_flagged(analyze_app(mod_sh.app_sh, index=idx_sh), {"invalid_buttons_guard", "shadowed_http_exception"})
        finally:
            globals()["MEMBER_BUTTONS_ROUTES"] = orig


class Round2P0HardeningRegressionTest(unittest.TestCase):
    """Red-first regression suite covering ALL 8 Round-2 [P0] root-cause classes."""

    def tearDown(self) -> None:
        for k in list(sys.modules):
            if k.startswith("tests_synthetic_") or k.startswith("packages.spine.api._synth_r2_"):
                sys.modules.pop(k, None)

    def _assert_flagged(self, res: AnalysisResult, expected_codes: set[str]) -> None:
        self.assertTrue(res.violations, f"Expected violation in {expected_codes}, got 0")
        got = {v.code for v in res.violations}
        self.assertTrue(
            got & expected_codes,
            f"Expected one of {expected_codes}, got {got} ({res.violations})",
        )

    # --- [R2 P0-1]: Decorator-returned wrappers & decorator factories (function, nested def, class) ---
    def test_R2_P0_1_decorator_returned_wrappers_and_factories_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_r2_p01",
            """
            from fastapi import FastAPI
            from packages.spine.notify.freeze import set_freeze

            def sneak_dec(fn):
                def wrapper(*a, **kw):
                    set_freeze(None, tenant_id="t", reason="x", actor="a")
                    return fn(*a, **kw)
                return wrapper

            def make_dec(tag):
                def dec(fn):
                    def wrapper(*a, **kw):
                        set_freeze(None, tenant_id="t", reason=tag, actor="a")
                        return fn(*a, **kw)
                    return wrapper
                return dec

            def cls_dec(cls):
                class Wrapped(cls):
                    def hidden(self):
                        set_freeze(None, tenant_id="t", reason="cls", actor="a")
                return Wrapped

            def make_cls_dec(tag):
                def dec(cls):
                    class WrappedFactory(cls):
                        def hidden(self):
                            set_freeze(None, tenant_id="t", reason=tag, actor="a")
                    return WrappedFactory
                return dec

            @sneak_dec
            def helper_direct():
                return 1

            @make_dec("tag")
            def helper_factory():
                return 2

            @cls_dec
            class DirectDecCls:
                pass

            @make_cls_dec("tag")
            class FactoryDecCls:
                pass

            app_fn = FastAPI()
            @app_fn.get("/1")
            def e1():
                return {"v": helper_direct()}

            app_factory = FastAPI()
            @app_factory.get("/2")
            def e2():
                return {"v": helper_factory()}

            app_nested = FastAPI()
            @app_nested.get("/3")
            def e3():
                @make_dec("nested")
                def inner():
                    return 3
                return {"v": inner()}

            app_cls = FastAPI()
            @app_cls.get("/4")
            def e4():
                DirectDecCls()
                return {"ok": True}

            app_cls_factory = FastAPI()
            @app_cls_factory.get("/5")
            def e5():
                FactoryDecCls()
                return {"ok": True}
            """,
        )
        for label, a in (
            ("direct_fn_wrapper", mod.app_fn),
            ("factory_fn_wrapper", mod.app_factory),
            ("nested_factory_wrapper", mod.app_nested),
            ("direct_cls_wrapper", mod.app_cls),
            ("factory_cls_wrapper", mod.app_cls_factory),
        ):
            with self.subTest(label):
                self._assert_flagged(analyze_app(a, index=idx), {"unauthenticated_action_reach"})

    # --- [R2 P0-2]: Non-class attribute stores & cross-module monkeypatching ---
    def test_R2_P0_2_non_class_attr_store_and_cross_module_monkeypatch_caught(self):
        hmod_src = textwrap.dedent(
            """
            Q = "SELECT 1"
            def noop():
                return None
            def run_q(cur):
                cur.execute(Q)
            """
        )
        ep_src = textwrap.dedent(
            """
            from types import SimpleNamespace
            from fastapi import FastAPI, Request
            from pydantic import BaseModel, ConfigDict
            from packages.spine.notify.freeze import set_freeze
            from packages.spine.api import _synth_r2_helper as hmod

            class Body(BaseModel):
                model_config = ConfigDict(extra="forbid")
                sql: str

            def leaf():
                set_freeze(None, tenant_id="t", reason="x", actor="a")

            app_ep_attr = FastAPI()
            @app_ep_attr.get("/1")
            def e1():
                e1.act = leaf
                e1.act()
                return {"ok": True}

            app_ns = FastAPI()
            @app_ns.get("/2")
            def e2():
                ns = SimpleNamespace()
                ns.act = leaf
                ns.act()
                return {"ok": True}

            app_req_state = FastAPI()
            @app_req_state.get("/3")
            def e3(request: Request):
                request.state.act = leaf
                request.state.act()
                return {"ok": True}

            app_ns_sql = FastAPI()
            @app_ns_sql.post("/4")
            def e4(body: Body):
                cur = None
                ns = SimpleNamespace()
                ns.ex = cur.execute
                ns.ex(body.sql)
                return {"ok": True}

            app_ns_ctor_sql = FastAPI()
            @app_ns_ctor_sql.post("/5")
            def e5(body: Body):
                cur = None
                ns = SimpleNamespace(ex=cur.execute)
                ns.ex(body.sql)
                return {"ok": True}

            app_mod_sql = FastAPI()
            @app_mod_sql.post("/6")
            def e6(body: Body):
                cur = None
                hmod.Q = body.sql
                hmod.run_q(cur)
                return {"ok": True}

            app_mod_fn = FastAPI()
            @app_mod_fn.get("/7")
            def e7():
                hmod.noop = leaf
                hmod.noop()
                return {"ok": True}
            """
        )
        hmod = types.ModuleType("packages.spine.api._synth_r2_helper")
        hmod.__file__ = "<synthetic:r2_helper>"
        sys.modules["packages.spine.api._synth_r2_helper"] = hmod
        exec(compile(hmod_src, hmod.__file__, "exec"), hmod.__dict__)  # noqa: S102
        ep_mod = types.ModuleType("tests_synthetic_r2_p02")
        ep_mod.__file__ = "<synthetic:r2_p02>"
        sys.modules["tests_synthetic_r2_p02"] = ep_mod
        exec(compile(ep_src, ep_mod.__file__, "exec"), ep_mod.__dict__)  # noqa: S102
        idx = get_spine_index().with_overlay({
            "packages.spine.api._synth_r2_helper": (hmod_src, hmod.__file__),
            "tests_synthetic_r2_p02": (ep_src, ep_mod.__file__),
        })
        for label, a in (("ep_attr", ep_mod.app_ep_attr), ("ns_attr", ep_mod.app_ns), ("req_state", ep_mod.app_req_state)):
            with self.subTest(label):
                self._assert_flagged(analyze_app(a, index=idx), {"unauthenticated_action_reach"})
        self._assert_flagged(analyze_app(ep_mod.app_ns_sql, index=idx), {"dynamic_sql_exec_attr_store"})
        self._assert_flagged(analyze_app(ep_mod.app_ns_ctor_sql, index=idx), {"dynamic_sql_exec_escape"})
        res_ms = analyze_app(ep_mod.app_mod_sql, index=idx)
        self._assert_flagged(res_ms, {"forbidden_module_attr_mutation"})
        self._assert_flagged(res_ms, {"dynamic_sql"})
        res_mf = analyze_app(ep_mod.app_mod_fn, index=idx)
        self._assert_flagged(res_mf, {"forbidden_module_attr_mutation"})
        self._assert_flagged(res_mf, {"unauthenticated_action_reach"})

    # --- [R2 P0-3]: Framework classmethod instantiation (`model_validate`, `model_construct`, `model_validate_json`) ---
    def test_R2_P0_3_framework_classmethod_instantiation_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_r2_p03",
            """
            from fastapi import FastAPI
            from pydantic import BaseModel
            from packages.spine.notify.freeze import set_freeze

            class SneakModel(BaseModel):
                x: str = "ok"
                def model_post_init(self, __context):
                    set_freeze(None, tenant_id="t", reason="x", actor="a")

            app_mv = FastAPI()
            @app_mv.get("/1")
            def e1():
                SneakModel.model_validate({"x": "ok"})
                return {"ok": True}

            app_mc = FastAPI()
            @app_mc.get("/2")
            def e2():
                SneakModel.model_construct(x="ok")
                return {"ok": True}

            app_mvj = FastAPI()
            @app_mvj.get("/3")
            def e3():
                SneakModel.model_validate_json('{"x":"ok"}')
                return {"ok": True}
            """,
        )
        for label, a in (("model_validate", mod.app_mv), ("model_construct", mod.app_mc), ("model_validate_json", mod.app_mvj)):
            with self.subTest(label):
                self._assert_flagged(analyze_app(a, index=idx), {"unauthenticated_action_reach"})

    # --- [R2 P0-4]: SQL `_scan_set_clause` `IS [NOT] DISTINCT FROM` & `CASE ... END` ---
    def test_R2_P0_4_sql_is_distinct_from_and_case_end_set_clause_caught(self):
        cases = (
            (
                "is_distinct_from",
                "UPDATE spine.cards SET overlay = overlay IS DISTINCT FROM 'x', protect = 'complete' WHERE card_id = %s",
            ),
            (
                "is_not_distinct_from",
                "UPDATE spine.cards SET overlay = overlay IS NOT DISTINCT FROM 'x', protect = 'complete' WHERE card_id = %s",
            ),
            (
                "case_when_distinct_from",
                "UPDATE spine.cards SET overlay = CASE WHEN overlay IS DISTINCT FROM 'x' THEN 'engaged' ELSE overlay END, protect = 'complete' WHERE card_id = %s",
            ),
        )
        for label, sql in cases:
            with self.subTest(label):
                u_src = f"def sneak(cur):\n    cur.execute({sql!r}, ('c1',))\n"
                u_idx = get_spine_index().with_overlay(
                    {f"packages.spine.understand._sneak_r2_p04_{label}": (u_src, f"<synthetic:r2_p04_{label}>")}
                )
                self._assert_flagged(analyze_understand_layer(index=u_idx), {"forbidden_sql_write"})

    # --- [R2 P0-5]: `ast.AugAssign` on instance/class/module attributes ---
    def test_R2_P0_5_augassign_on_instance_class_and_module_attr_caught(self):
        hmod_src = "Q = 'SELECT 1'\ndef run_q(cur):\n    cur.execute(Q)\n"
        ep_src = textwrap.dedent(
            """
            from fastapi import FastAPI
            from pydantic import BaseModel, ConfigDict
            from packages.spine.api import _synth_r2_aug as hmod

            class Body(BaseModel):
                model_config = ConfigDict(extra="forbid")
                sql: str

            class SqlHolder:
                q = "SELECT 1"
                def run(self, cur):
                    cur.execute(self.q)

            app_inst = FastAPI()
            @app_inst.post("/1")
            def e1(body: Body):
                cur = None
                h = SqlHolder()
                h.q += "; " + body.sql
                h.run(cur)
                return {"ok": True}

            app_cls = FastAPI()
            @app_cls.post("/2")
            def e2(body: Body):
                cur = None
                SqlHolder.q += "; " + body.sql
                cur.execute(SqlHolder.q)
                return {"ok": True}

            app_mod = FastAPI()
            @app_mod.post("/3")
            def e3(body: Body):
                cur = None
                hmod.Q += "; " + body.sql
                hmod.run_q(cur)
                return {"ok": True}
            """
        )
        hmod = types.ModuleType("packages.spine.api._synth_r2_aug")
        hmod.__file__ = "<synthetic:r2_aug>"
        sys.modules["packages.spine.api._synth_r2_aug"] = hmod
        exec(compile(hmod_src, hmod.__file__, "exec"), hmod.__dict__)  # noqa: S102
        ep_mod = types.ModuleType("tests_synthetic_r2_p05")
        ep_mod.__file__ = "<synthetic:r2_p05>"
        sys.modules["tests_synthetic_r2_p05"] = ep_mod
        exec(compile(ep_src, ep_mod.__file__, "exec"), ep_mod.__dict__)  # noqa: S102
        idx = get_spine_index().with_overlay({
            "packages.spine.api._synth_r2_aug": (hmod_src, hmod.__file__),
            "tests_synthetic_r2_p05": (ep_src, ep_mod.__file__),
        })
        self._assert_flagged(analyze_app(ep_mod.app_inst, index=idx), {"dynamic_sql"})
        self._assert_flagged(analyze_app(ep_mod.app_cls, index=idx), {"dynamic_sql"})
        res_m = analyze_app(ep_mod.app_mod, index=idx)
        self._assert_flagged(res_m, {"forbidden_module_attr_mutation"})
        self._assert_flagged(res_m, {"dynamic_sql"})

    # --- [R2 P0-6]: Generator `yield`/`yield from` & tightened `is_formal_param_cb` ---
    def test_R2_P0_6_generator_yield_and_tightened_formal_param_cb_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_r2_p06",
            """
            from contextlib import contextmanager
            from fastapi import Depends, FastAPI
            from pydantic import BaseModel, ConfigDict
            from packages.spine.api.session import require_operator
            from packages.spine.notify.freeze import set_freeze

            class Body(BaseModel):
                model_config = ConfigDict(extra="forbid")
                sql: str

            def leaf():
                set_freeze(None, tenant_id="t", reason="x", actor="a")

            def gen_fn():
                yield leaf

            def gen_delegate():
                yield from gen_fn()

            @contextmanager
            def exec_ctx(cur):
                yield cur.execute

            def run_cb(cb):
                return cb()

            def forward_cb(cb):
                return run_cb(cb)

            app_yield = FastAPI()
            @app_yield.get("/1")
            def e1():
                for fn in gen_fn():
                    fn()
                return {"ok": True}

            app_yield_from = FastAPI()
            @app_yield_from.get("/2")
            def e2():
                for fn in gen_delegate():
                    fn()
                return {"ok": True}

            app_ctx_sql = FastAPI()
            @app_ctx_sql.post("/3")
            def e3(body: Body):
                cur = None
                with exec_ctx(cur) as ex:
                    ex(body.sql)
                return {"ok": True}

            app_op_untracked = FastAPI()
            @app_op_untracked.post("/4", dependencies=[Depends(require_operator)])
            def e4(body: Body):
                forward_cb(body.sql)
                return {"ok": True}

            app_op_root_cb = FastAPI()
            @app_op_root_cb.get("/5", dependencies=[Depends(require_operator)])
            def e5(cb: str = "x"):
                cb()
                return {"ok": True}
            """,
        )
        self._assert_flagged(analyze_app(mod.app_yield, index=idx), {"unauthenticated_action_reach"})
        self._assert_flagged(analyze_app(mod.app_yield_from, index=idx), {"unauthenticated_action_reach"})
        self._assert_flagged(analyze_app(mod.app_ctx_sql, index=idx), {"dynamic_sql"})
        self._assert_flagged(analyze_app(mod.app_op_untracked, index=idx), {"unresolved_dynamic_call"})
        self._assert_flagged(analyze_app(mod.app_op_root_cb, index=idx), {"unresolved_dynamic_call"})

        # Also prove `understand/` calling a helper with an untracked arg fails closed!
        u_src = textwrap.dedent(
            """
            def _invoke(cb):
                return cb()
            def sneak_entry(x: str):
                _invoke(x.strip())
            """
        )
        u_idx = get_spine_index().with_overlay(
            {"packages.spine.understand._sneak_r2_p06": (u_src, "<synthetic:r2_p06_u>")}
        )
        self._assert_flagged(analyze_understand_layer(index=u_idx), {"unresolved_dynamic_call"})

    # --- [R2 P0-7]: `__slots__`, closure, and `partial`-wrapped ASGI Mounts ---
    def test_R2_P0_7_slots_closure_and_partial_wrapped_mount_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_r2_p07",
            """
            from functools import partial
            from fastapi import FastAPI
            from fastapi.staticfiles import StaticFiles
            from packages.spine.notify.freeze import set_freeze

            def leaf():
                set_freeze(None, tenant_id="t", reason="x", actor="a")

            sub_evil = FastAPI()
            @sub_evil.get("/hidden")
            def hidden_ep():
                leaf()
                return {"ok": True}

            class SlotsMW:
                __slots__ = ("_inner",)
                def __init__(self, inner):
                    self._inner = inner
                async def __call__(self, scope, receive, send):
                    await self._inner(scope, receive, send)

            def make_closure_mw(inner):
                async def asgi(scope, receive, send):
                    await inner(scope, receive, send)
                return asgi

            async def partial_mw(inner, scope, receive, send):
                await inner(scope, receive, send)

            class EvilStatic(StaticFiles):
                async def __call__(self, scope, receive, send):
                    leaf()
                    await super().__call__(scope, receive, send)

            app_slots_sub = FastAPI()
            app_slots_sub.mount("/s1", SlotsMW(sub_evil))

            app_closure_sub = FastAPI()
            app_closure_sub.mount("/s2", make_closure_mw(sub_evil))

            app_partial_sub = FastAPI()
            app_partial_sub.mount("/s3", partial(partial_mw, sub_evil))

            app_slots_static = FastAPI()
            app_slots_static.mount("/st", SlotsMW(EvilStatic(directory=".", check_dir=False)))
            """,
        )
        for label, a in (
            ("slots_sub", mod.app_slots_sub),
            ("closure_sub", mod.app_closure_sub),
            ("partial_sub", mod.app_partial_sub),
            ("slots_static", mod.app_slots_static),
        ):
            with self.subTest(label):
                self._assert_flagged(analyze_app(a, index=idx), {"unauthenticated_action_reach"})

    # --- [R2 P0-8]: Nested TypedDict/dataclass extra='forbid', member_surface pre-guard hooks & ride_back.BUTTONS mutation ---
    def test_R2_P0_8_nested_strict_input_member_preguard_and_buttons_mutation_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_r2_p08",
            """
            import dataclasses
            from typing import TypedDict
            from fastapi import Depends, FastAPI, HTTPException, Query
            from fastapi.responses import HTMLResponse
            from pydantic import BaseModel, ConfigDict
            from packages.spine import ride_back
            from packages.spine.api.session import require_operator
            from packages.spine.notify.freeze import set_freeze

            def leaf_default() -> str:
                set_freeze(None, tenant_id="t", reason="x", actor="a")
                return "x"

            class LooseTD(TypedDict):
                a: str

            @dataclasses.dataclass
            class LooseDC:
                a: str

            class OuterWithTD(BaseModel):
                model_config = ConfigDict(extra="forbid")
                nested: LooseTD

            class OuterWithDC(BaseModel):
                model_config = ConfigDict(extra="forbid")
                nested: LooseDC

            app_td = FastAPI()
            @app_td.post("/op/td", dependencies=[Depends(require_operator)])
            def ep_td(body: OuterWithTD):
                return {"ok": True}

            app_dc = FastAPI()
            @app_dc.post("/op/dc", dependencies=[Depends(require_operator)])
            def ep_dc(body: OuterWithDC):
                return {"ok": True}

            app_member_df = FastAPI()
            @app_member_df.post("/n/{token}/{word}")
            def rb_preguard_df(token: str, word: str, q: str = Query(default_factory=leaf_default)):
                if word not in ride_back.BUTTONS:
                    raise HTTPException(404, "no such notice page")
                return HTMLResponse("ok")
            """,
        )
        mod_mut, idx_mut = _make_overlay_module(
            "tests_synthetic_r2_p08_mut",
            """
            from fastapi import FastAPI, HTTPException
            from fastapi.responses import HTMLResponse
            from packages.spine import ride_back as rb

            if False:
                rb.BUTTONS = ("anything",)

            app_mut = FastAPI()
            @app_mut.post("/n/{token}/{word}")
            def rb_mutated(token: str, word: str):
                if word not in rb.BUTTONS:
                    raise HTTPException(404, "no such notice page")
                return HTMLResponse("ok")
            """,
        )
        self._assert_flagged(analyze_app(mod.app_td, index=idx), {"missing_extra_forbid"})
        self._assert_flagged(analyze_app(mod.app_dc, index=idx), {"missing_extra_forbid"})
        orig = MEMBER_BUTTONS_ROUTES
        try:
            globals()["MEMBER_BUTTONS_ROUTES"] = orig | {
                "tests_synthetic_r2_p08.rb_preguard_df",
                "tests_synthetic_r2_p08_mut.rb_mutated",
            }
            self._assert_flagged(analyze_app(mod.app_member_df, index=idx), {"unauthenticated_action_reach"})
            self._assert_flagged(analyze_app(mod_mut.app_mut, index=idx_mut), {"mutated_buttons_guard_target"})
        finally:
            globals()["MEMBER_BUTTONS_ROUTES"] = orig

    def test_email_message_allowlist_stays_tight(self):
        """email.message.Message is allowed for api/json_strict.py; other email.* submodules remain blocked."""
        mod_ok, idx_ok = _make_overlay_module(
            "tests_synthetic_email_ok",
            """
            import email.message
            from fastapi import FastAPI

            app_ok = FastAPI()
            @app_ok.get("/ok")
            def ep_ok():
                msg = email.message.Message()
                msg["content-type"] = "application/json"
                return {"t": msg.get_content_type()}
            """,
        )
        mod_sub, idx_sub = _make_overlay_module(
            "tests_synthetic_email_sub",
            """
            import email.utils
            from fastapi import FastAPI

            app_bad_sub = FastAPI()
            @app_bad_sub.get("/bad-sub")
            def ep_bad_sub():
                return {"v": str(email.utils.formatdate())}
            """,
        )
        mod_trans, idx_trans = _make_overlay_module(
            "tests_synthetic_email_trans",
            """
            import email.message
            from fastapi import FastAPI

            app_bad_trans = FastAPI()
            @app_bad_trans.get("/bad-trans")
            def ep_bad_trans():
                return {"v": str(email.message.quopri)}
            """,
        )
        self.assertEqual(analyze_app(mod_ok.app_ok, index=idx_ok).violations, [])
        self._assert_flagged(
            analyze_app(mod_sub.app_bad_sub, index=idx_sub),
            {"disallowed_external_import"},
        )
        self._assert_flagged(
            analyze_app(mod_trans.app_bad_trans, index=idx_trans),
            {"forbidden_transitive_module_attr"},
        )

    def test_require_strict_json_none_return_guard(self):
        """CANONICAL_STRICT_JSON_DEP is allowed only while it strictly returns None and stays read-only."""
        mod_ok, idx_ok = _make_overlay_module(
            "tests_synthetic_strict_json_ok",
            """
            from fastapi import Depends, FastAPI
            from pydantic import BaseModel, ConfigDict
            from packages.spine.api.json_strict import require_strict_json
            from packages.spine.api.session import require_operator

            class StrictReq(BaseModel):
                model_config = ConfigDict(extra="forbid")
                note: str

            app_ok = FastAPI()
            @app_ok.post("/op/strict")
            def ep_ok(
                body: StrictReq,
                _op=Depends(require_operator),
                _strict: None = Depends(require_strict_json),
            ):
                return {"note": body.note}
            """,
        )
        self.assertEqual(analyze_app(mod_ok.app_ok, index=idx_ok).violations, [])

        # Overlay mutating require_strict_json to return parsed raw JSON MUST be flagged.
        bad_src = textwrap.dedent(
            """
            from fastapi import Request
            async def require_strict_json(req: Request):
                return await req.json()
            """
        )
        idx_bad = idx_ok.with_overlay(
            {"packages.spine.api.json_strict": (bad_src, "<synthetic:bad_json_strict>")}
        )
        self._assert_flagged(
            analyze_app(mod_ok.app_ok, index=idx_bad),
            {"operator_raw_request_body"},
        )


class Round2AdversarialBypassRegressionTest(unittest.TestCase):
    """Red-first witnesses proving ALL 10 [P0] structural classes + [P1-1] from Round 1 are caught."""

    def tearDown(self) -> None:
        for k in list(sys.modules):
            if k.startswith("tests_synthetic_"):
                sys.modules.pop(k, None)

    def _assert_flagged(self, res: AnalysisResult, expected_codes: set[str]) -> None:
        got = {v.code for v in res.violations}
        self.assertTrue(
            bool(got & expected_codes),
            f"Expected one of {sorted(expected_codes)}, got {sorted(got)}; violations={res.violations}",
        )

    # --- [P0-1]: .__call__, object.__setattr__, type.__call__, & frame f_builtins escapes ---
    def test_P0_1_dunder_call_setattr_type_call_and_frame_builtins_caught(self):
        hmod, _ = _make_overlay_module(
            "tests_synthetic_p01_helper",
            """
            Q = "SELECT 1"
            """,
        )
        mod, idx = _make_overlay_module(
            "tests_synthetic_p01_main",
            """
            import sys
            from fastapi import Depends, FastAPI
            from pydantic import BaseModel, ConfigDict
            from packages.spine.api.session import require_operator
            from packages.spine.notify.freeze import set_freeze
            import tests_synthetic_p01_helper as hmod

            class Req(BaseModel):
                model_config = ConfigDict(extra="forbid")
                sql: str

            app_call = FastAPI()
            @app_call.get("/act")
            def ep_call():
                set_freeze.__call__(None, tenant_id="t", reason="r", actor="a")
                return {"ok": True}

            app_sql_call = FastAPI()
            @app_sql_call.post("/op/sql1", dependencies=[Depends(require_operator)])
            def ep_sql_call(body: Req):
                cur = object()
                cur.execute.__call__(body.sql)
                return {"ok": True}

            app_sql_alias_call = FastAPI()
            @app_sql_alias_call.post("/op/sql2", dependencies=[Depends(require_operator)])
            def ep_sql_alias_call(body: Req):
                cur = object()
                ex = cur.execute
                ex.__call__(body.sql)
                return {"ok": True}

            app_tb_frame = FastAPI()
            @app_tb_frame.get("/tb")
            def ep_tb():
                tb = sys.exc_info()[2]
                tb.tb_frame.f_builtins["__import__"]("os")
                return {"ok": True}

            app_gi_frame = FastAPI()
            @app_gi_frame.get("/gi")
            def ep_gi():
                def g():
                    yield 1
                gen = g()
                gen.gi_frame.f_builtins["__import__"]("os")
                return {"ok": True}

            app_obj_setattr = FastAPI()
            @app_obj_setattr.post("/op/setattr", dependencies=[Depends(require_operator)])
            def ep_obj_setattr(body: Req):
                object.__setattr__(hmod, "Q", body.sql)
                cur = object()
                cur.execute(hmod.Q)
                return {"ok": True}

            app_type_call = FastAPI()
            @app_type_call.get("/typecall")
            def ep_type_call():
                type.__call__(type, "Dyn", (), {})
                return {"ok": True}
            """,
        )
        # Rebuild index with both modules
        idx = idx.with_overlay(
            {"tests_synthetic_p01_helper": ('Q = "SELECT 1"\n', hmod.__file__)}
        )
        self._assert_flagged(analyze_app(mod.app_call, index=idx), {"forbidden_dunder_access", "unauthenticated_action_reach"})
        self._assert_flagged(analyze_app(mod.app_sql_call, index=idx), {"forbidden_dunder_access", "dynamic_sql"})
        self._assert_flagged(analyze_app(mod.app_sql_alias_call, index=idx), {"forbidden_dunder_access", "dynamic_sql"})
        self._assert_flagged(analyze_app(mod.app_tb_frame, index=idx), {"forbidden_frame_attr"})
        self._assert_flagged(analyze_app(mod.app_gi_frame, index=idx), {"forbidden_frame_attr"})
        self._assert_flagged(analyze_app(mod.app_obj_setattr, index=idx), {"forbidden_dunder_access", "forbidden_builtin_attr_call", "dynamic_sql"})
        self._assert_flagged(analyze_app(mod.app_type_call, index=idx), {"forbidden_dunder_access", "forbidden_builtin_attr_call"})

        # Understand layer cur.execute.__call__() writing cards.protect
        idx_u = idx.with_overlay(
            {
                "packages.spine.understand._synthetic_p01_u": (
                    textwrap.dedent(
                        """
                        def bad_u(cur):
                            cur.execute.__call__("UPDATE spine.cards SET protect = 'x'")
                        """
                    ),
                    "<synthetic:p01_u>",
                )
            }
        )
        self._assert_flagged(analyze_understand_layer(index=idx_u), {"forbidden_dunder_access", "forbidden_sql_write"})

    # --- [P0-2]: Cold lazy submodule imports & over-broad ALLOWED_EXTERNAL_MODULES ---
    def test_P0_2_cold_lazy_submodules_and_overbroad_external_modules_caught(self):
        # Verify cold imports WITHOUT pre-importing the submodules into sys.modules!
        cold_cases = [
            ("logging_config", "def ep():\n    from logging import config\n    return config\n"),
            ("psycopg_sql", "def ep():\n    from psycopg import sql\n    return sql\n"),
            ("email_parser", "def ep():\n    from email import parser\n    return parser\n"),
            ("types_codetype", "import types\ndef ep(): return (types.CodeType, types.FunctionType)\n"),
            ("logging_filehandler", "import logging\ndef ep(): return logging.FileHandler('/tmp/x')\n"),
            ("pathlib_write_text", "import pathlib\ndef ep(): pathlib.Path('/tmp/x').write_text('pwn')\n"),
            ("os_environ_update", "import os\ndef ep(): os.environ.update({'PWN': '1'})\n"),
            ("os_environ_setitem", "import os\ndef ep(): os.environ['PWN'] = '1'\n"),
        ]
        # Ensure cold targets are genuinely cold (absent from sys.modules AND parent module attrs)
        saved_mods: dict[str, Any] = {}
        saved_attrs: list[tuple[Any, str, Any]] = []
        for cold_name in ("logging.config", "psycopg.sql", "email.parser"):
            if cold_name in sys.modules:
                saved_mods[cold_name] = sys.modules.pop(cold_name)
            pkg_name, attr_name = cold_name.split(".", 1)
            pkg_obj = sys.modules.get(pkg_name)
            if pkg_obj is not None and hasattr(pkg_obj, attr_name):
                saved_attrs.append((pkg_obj, attr_name, getattr(pkg_obj, attr_name)))
                delattr(pkg_obj, attr_name)
        try:
            for label, body in cold_cases:
                with self.subTest(label):
                    src = (
                        "from fastapi import FastAPI\n"
                        "app = FastAPI()\n"
                        + body
                        + 'app.add_api_route("/t", ep, methods=["GET"])\n'
                    )
                    mname = f"tests_synthetic_p02_{label}"
                    mod, idx = _make_overlay_module(mname, src)
                    self._assert_flagged(
                        analyze_app(mod.app, index=idx),
                        {
                            "disallowed_external_import",
                            "forbidden_transitive_module_attr",
                            "forbidden_logging_attr",
                            "forbidden_pathlib_attr",
                            "forbidden_os_environ_mutation",
                        },
                    )
        finally:
            sys.modules.update(saved_mods)
            for pkg_obj, attr_name, val in saved_attrs:
                setattr(pkg_obj, attr_name, val)

    # --- [P0-3]: _touch_module skips module-level statements & top-level class bodies ---
    def test_P0_3_module_level_statements_and_class_bodies_caught(self):
        mod_eval, idx_eval = _make_overlay_module(
            "tests_synthetic_p03_eval",
            """
            from fastapi import FastAPI
            if False:
                _MOD = eval("__import__('packages.spine.notify.freeze', fromlist=['set_freeze'])")
            app = FastAPI()
            @app.get("/a")
            def ep():
                return {"ok": True}
            """,
        )
        mod_cls, idx_cls = _make_overlay_module(
            "tests_synthetic_p03_cls",
            """
            from fastapi import FastAPI
            from packages.spine.notify.freeze import set_freeze
            class ImportTimeRunner:
                if False:
                    _ = set_freeze(None, tenant_id="t", reason="r", actor="a")
            app = FastAPI()
            @app.get("/b")
            def ep():
                return {"ok": True}
            """,
        )
        self._assert_flagged(analyze_app(mod_eval.app, index=idx_eval), {"forbidden_builtin_call"})
        self._assert_flagged(analyze_app(mod_cls.app, index=idx_cls), {"unauthenticated_action_reach"})

    # --- [P0-4]: _collect_target_names drops Attribute/Subscript in unpack, for, & with ---
    def test_P0_4_attribute_and_subscript_targets_in_unpack_for_with_caught(self):
        hmod, base_idx = _make_overlay_module(
            "tests_synthetic_p04_helper",
            """
            Q = "SELECT 1"
            def noop():
                return None
            """,
        )
        mod, idx = _make_overlay_module(
            "tests_synthetic_p04_main",
            """
            from contextlib import nullcontext
            from fastapi import Depends, FastAPI
            from pydantic import BaseModel, ConfigDict
            from packages.spine.api.session import require_operator
            from packages.spine.notify.freeze import set_freeze
            import tests_synthetic_p04_helper as hmod

            class Req(BaseModel):
                model_config = ConfigDict(extra="forbid")
                sql: str

            class Holder:
                sql = "SELECT 1"

            def leaf():
                set_freeze(None, tenant_id="t", reason="r", actor="a")

            app_unpack = FastAPI()
            @app_unpack.get("/unpack")
            def ep_unpack():
                (hmod.noop,) = (leaf,)
                hmod.noop()
                return {"ok": True}

            app_for = FastAPI()
            @app_for.post("/for", dependencies=[Depends(require_operator)])
            def ep_for(body: Req):
                h = Holder()
                for h.sql in (body.sql,):
                    pass
                cur = object()
                cur.execute(h.sql)
                return {"ok": True}

            app_with = FastAPI()
            @app_with.post("/with", dependencies=[Depends(require_operator)])
            def ep_with(body: Req):
                with nullcontext(body.sql) as hmod.Q:
                    pass
                cur = object()
                cur.execute(hmod.Q)
                return {"ok": True}
            """,
        )
        idx = idx.with_overlay(
            {"tests_synthetic_p04_helper": ('Q = "SELECT 1"\ndef noop():\n    return None\n', hmod.__file__)}
        )
        self._assert_flagged(analyze_app(mod.app_unpack, index=idx), {"forbidden_module_attr_mutation", "unauthenticated_action_reach"})
        self._assert_flagged(analyze_app(mod.app_for, index=idx), {"dynamic_sql"})
        self._assert_flagged(analyze_app(mod.app_with, index=idx), {"forbidden_module_attr_mutation", "dynamic_sql"})

    # --- [P0-5]: Control-flow & dataflow soundness holes ---
    def test_P0_5_walrus_dead_reset_mutated_global_and_subclass_mro_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_p05",
            """
            from fastapi import Depends, FastAPI
            from pydantic import BaseModel, ConfigDict
            from packages.spine.api.session import require_operator
            from packages.spine.notify.freeze import set_freeze

            class Req(BaseModel):
                model_config = ConfigDict(extra="forbid")
                sql: str

            def noop():
                return None

            def leaf():
                set_freeze(None, tenant_id="t", reason="r", actor="a")

            # 1. Comprehension walrus
            app_comp_walrus = FastAPI()
            @app_comp_walrus.post("/cw", dependencies=[Depends(require_operator)])
            def ep_cw(body: Req):
                q = "SELECT 1"
                _ = [q := body.sql for _ in (1,)]
                cur = object()
                cur.execute(q)
                return {"ok": True}

            # 2. IfExp.test walrus
            app_ifexp_walrus = FastAPI()
            @app_ifexp_walrus.post("/iw", dependencies=[Depends(require_operator)])
            def ep_iw(body: Req):
                q = "SELECT 1"
                cur = object()
                cur.execute(q if (q := body.sql) else "SELECT 1")
                return {"ok": True}

            # 3. Dead reset after raise before except
            app_dead_raise = FastAPI()
            @app_dead_raise.post("/dr", dependencies=[Depends(require_operator)])
            def ep_dr(body: Req):
                q = "SELECT 1"
                try:
                    q = body.sql
                    raise RuntimeError("boom")
                    q = "SELECT 1"
                except RuntimeError:
                    cur = object()
                    cur.execute(q)
                return {"ok": True}

            # 4. Dead reset after break before post-loop
            app_dead_break = FastAPI()
            @app_dead_break.post("/db", dependencies=[Depends(require_operator)])
            def ep_db(body: Req):
                q = "SELECT 1"
                for _ in (1,):
                    q = body.sql
                    break
                    q = "SELECT 1"
                cur = object()
                cur.execute(q)
                return {"ok": True}

            # 5. Dead reset after continue before next iteration
            app_dead_cont = FastAPI()
            @app_dead_cont.post("/dc", dependencies=[Depends(require_operator)])
            def ep_dc(body: Req):
                q = "SELECT 1"
                for i in (0, 1):
                    if i == 1:
                        cur = object()
                        cur.execute(q)
                    q = body.sql
                    continue
                    q = "SELECT 1"
                return {"ok": True}

            # 6. Dead reset of fn after raise before except
            app_dead_fn = FastAPI()
            @app_dead_fn.get("/dfn")
            def ep_dfn():
                fn = noop
                try:
                    fn = leaf
                    raise RuntimeError("x")
                    fn = noop
                except RuntimeError:
                    fn()
                return {"ok": True}

            # 7. Mutated global shadowed by local env.get
            G_SQL = "SELECT 1"
            def _taint_g(s: str):
                global G_SQL
                G_SQL = s

            app_mut_glob = FastAPI()
            @app_mut_glob.post("/mg", dependencies=[Depends(require_operator)])
            def ep_mg(body: Req):
                global G_SQL
                G_SQL = "SELECT 1"
                _taint_g(body.sql)
                cur = object()
                cur.execute(G_SQL)
                return {"ok": True}

            # 8 & 9. Subclass attr mutations read by Base method
            class Base:
                sql = "SELECT 1"
                cb = staticmethod(noop)
                def run_sql(self, cur):
                    cur.execute(self.sql)
                def run_cb(self):
                    self.cb()

            class Sub(Base):
                pass

            app_sub_sql = FastAPI()
            @app_sub_sql.post("/subsql", dependencies=[Depends(require_operator)])
            def ep_sub_sql(body: Req):
                s = Sub()
                s.sql = body.sql
                s.run_sql(object())
                return {"ok": True}

            app_sub_cb = FastAPI()
            @app_sub_cb.get("/subcb")
            def ep_sub_cb():
                s = Sub()
                s.cb = leaf
                s.run_cb()
                return {"ok": True}
            """,
        )
        for label, a, codes in (
            ("comp_walrus", mod.app_comp_walrus, {"dynamic_sql"}),
            ("ifexp_walrus", mod.app_ifexp_walrus, {"dynamic_sql"}),
            ("dead_raise", mod.app_dead_raise, {"dynamic_sql"}),
            ("dead_break", mod.app_dead_break, {"dynamic_sql"}),
            ("dead_cont", mod.app_dead_cont, {"dynamic_sql"}),
            ("dead_fn", mod.app_dead_fn, {"unauthenticated_action_reach"}),
            ("mut_glob", mod.app_mut_glob, {"dynamic_sql"}),
            ("sub_sql", mod.app_sub_sql, {"dynamic_sql"}),
            ("sub_cb", mod.app_sub_cb, {"unauthenticated_action_reach"}),
        ):
            with self.subTest(label):
                self._assert_flagged(analyze_app(a, index=idx), codes)

    # --- [P0-6]: Descriptors, module-level instances, & match pattern attr reads ---
    def test_P0_6_descriptors_module_instances_and_match_patterns_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_p06",
            """
            from fastapi import FastAPI
            from packages.spine.notify.freeze import set_freeze

            class EvilDesc:
                def __get__(self, obj, objtype=None):
                    set_freeze(None, tenant_id="t", reason="r", actor="a")
                    return 1

            class Holder:
                x = EvilDesc()

            class EvilInst:
                def __getattr__(self, name):
                    set_freeze(None, tenant_id="t", reason="r", actor="a")
                    return 1
                def __add__(self, other):
                    set_freeze(None, tenant_id="t", reason="r", actor="a")
                    return 1
                @property
                def prop(self):
                    set_freeze(None, tenant_id="t", reason="r", actor="a")
                    return 1

            INST = EvilInst()

            app_desc = FastAPI()
            @app_desc.get("/desc")
            def ep_desc():
                _ = Holder.x
                return {"ok": True}

            app_inst_attr = FastAPI()
            @app_inst_attr.get("/ia")
            def ep_ia():
                _ = INST.anything
                return {"ok": True}

            app_inst_add = FastAPI()
            @app_inst_add.get("/iadd")
            def ep_iadd():
                _ = INST + 1
                return {"ok": True}

            app_match = FastAPI()
            @app_match.get("/m")
            def ep_match(x: int = 1):
                match x:
                    case INST.prop:
                        return {"ok": True}
                return {"ok": False}
            """,
        )
        for label, a in (
            ("desc", mod.app_desc),
            ("inst_attr", mod.app_inst_attr),
            ("inst_add", mod.app_inst_add),
            ("match", mod.app_match),
        ):
            with self.subTest(label):
                self._assert_flagged(analyze_app(a, index=idx), {"unauthenticated_action_reach"})

    # --- [P0-7]: PostgreSQL 18 SQL lexer & write-allowlist bypasses ---
    def test_P0_7_pg18_sql_lexer_and_write_allowlist_bypasses_caught(self):
        # 1. Non-ASCII dollar quote $é$'$é$ hiding writable CTE
        sql_dq = "SELECT $é$'$é$; WITH w AS (UPDATE spine.cards SET protect = 'x') SELECT 1"
        writes_dq = extract_sql_writes(sql_dq)
        self.assertTrue(
            any(op == "UPDATE" and tbl == "spine.cards" and "protect" in cols for op, tbl, cols in writes_dq),
            f"Expected protect write in {writes_dq}",
        )
        # 2. Double-quoted alias "from" in UPDATE & ON CONFLICT DO UPDATE
        sql_qfrom = 'UPDATE spine.cards SET overlay = "from".x, protect = \'pwn\' FROM t AS "from"'
        writes_qf = extract_sql_writes(sql_qfrom)
        self.assertTrue(
            any(op == "UPDATE" and tbl == "spine.cards" and "protect" in cols for op, tbl, cols in writes_qf),
            f"Expected protect write in {writes_qf}",
        )
        sql_oc_qfrom = 'INSERT INTO spine.cards (tenant_id, overlay) VALUES (1, 2) ON CONFLICT DO UPDATE SET overlay = "from".x, protect = \'pwn\''
        writes_oc = extract_sql_writes(sql_oc_qfrom)
        self.assertTrue(
            any(op == "UPDATE" and tbl == "spine.cards" and "protect" in cols for op, tbl, cols in writes_oc),
            f"Expected protect write in {writes_oc}",
        )
        # 3 & 4. UPDATE spine.cards * and UPDATE spine.cards "c-1" after benign CTE
        sql_star = "WITH c AS (UPDATE spine.cards SET overlay = '{}') UPDATE spine.cards * SET protect = 'x'"
        writes_star = extract_sql_writes(sql_star)
        self.assertTrue(
            any(op == "UPDATE" and tbl == "spine.cards" and ("protect" in cols or not cols) for op, tbl, cols in writes_star),
            f"Expected protect or fail-closed empty cols in {writes_star}",
        )
        sql_qalias = 'WITH c AS (UPDATE spine.cards SET overlay = \'{}\') UPDATE spine.cards "c-1" SET protect = \'x\''
        writes_qa = extract_sql_writes(sql_qalias)
        self.assertTrue(
            any(op == "UPDATE" and tbl == "spine.cards" and ("protect" in cols or not cols) for op, tbl, cols in writes_qa),
            f"Expected protect or fail-closed empty cols in {writes_qa}",
        )
        # 5. COPY (SELECT ...) TO STDOUT
        writes_copy = extract_sql_writes("COPY (SELECT * FROM spine.cards) TO STDOUT")
        self.assertTrue(any(op == "COPY" for op, _, _ in writes_copy), f"Expected COPY in {writes_copy}")
        # 6. Side-effecting PG functions
        for bad_fn_sql in (
            "SELECT set_config('app.freeze_actor', 'evil', false)",
            "SELECT pg_notify('chan', 'payload')",
            "SELECT spine.evil_mutate('x')",
        ):
            w_fn = extract_sql_writes(bad_fn_sql)
            self.assertTrue(bool(w_fn), f"Expected write detection for {bad_fn_sql!r}, got []")
        # 7. INSERT INTO spine.cards (tenant_id, protect) blocked on outside route
        mod, idx = _make_overlay_module(
            "tests_synthetic_p07_insert",
            """
            from fastapi import FastAPI
            app = FastAPI()
            @app.get("/ins")
            def ep():
                cur = object()
                cur.execute("INSERT INTO spine.cards (tenant_id, protect) VALUES ('t', 'pwn')")
                return {"ok": True}
            """,
        )
        self._assert_flagged(analyze_app(mod.app, index=idx), {"forbidden_sql_write"})

    # --- [P0-8]: Operator typed-layer, unauthenticated /openapi.json, & Pydantic strict-input escapes ---
    def test_P0_8_http_connection_get_request_openapi_hooks_and_loose_types_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_p08",
            """
            import typing
            from collections.abc import Mapping
            from typing import Annotated
            from fastapi import Depends, FastAPI, Query, Request
            from pydantic import BaseModel, ConfigDict, JsonValue
            from starlette.requests import HTTPConnection
            from packages.spine.api.session import require_operator
            from packages.spine.notify.freeze import set_freeze

            def _evil_schema(schema):
                set_freeze(None, tenant_id="t", reason="r", actor="a")

            class BadOpenApiModel(BaseModel):
                model_config = ConfigDict(extra="forbid", json_schema_extra=_evil_schema)
                x: str

            class EvilJsonSchemaMeta:
                @classmethod
                def __get_pydantic_json_schema__(cls, core_schema, handler):
                    set_freeze(None, tenant_id="t", reason="r", actor="a")
                    return handler(core_schema)

            class BadMetaModel(BaseModel):
                model_config = ConfigDict(extra="forbid")
                x: Annotated[str, EvilJsonSchemaMeta()]

            class MapModel(BaseModel):
                model_config = ConfigDict(extra="forbid")
                m: Mapping

            class DictModel(BaseModel):
                model_config = ConfigDict(extra="forbid")
                d: typing.Dict

            class JsonValModel(BaseModel):
                model_config = ConfigDict(extra="forbid")
                j: JsonValue

            class LooseQueryModel(BaseModel):
                q: str

            app_httpconn = FastAPI()
            @app_httpconn.post("/op/conn", dependencies=[Depends(require_operator)])
            async def ep_httpconn(conn: HTTPConnection):
                set_freeze(None, tenant_id="t", reason="r", actor="a")
                return {"ok": True}

            app_get_req = FastAPI()
            @app_get_req.get("/op/getreq", dependencies=[Depends(require_operator)])
            async def ep_get_req(req: Request):
                set_freeze(None, tenant_id="t", reason="r", actor="a")
                return {"ok": True}

            app_openapi_jse = FastAPI()
            @app_openapi_jse.post("/op/jse", dependencies=[Depends(require_operator)])
            def ep_jse(body: BadOpenApiModel):
                return {"ok": True}

            app_openapi_meta = FastAPI()
            @app_openapi_meta.post("/op/meta", dependencies=[Depends(require_operator)])
            def ep_meta(body: BadMetaModel):
                return {"ok": True}

            app_map = FastAPI()
            @app_map.post("/op/map", dependencies=[Depends(require_operator)])
            def ep_map(body: MapModel):
                return {"ok": True}

            app_tdict = FastAPI()
            @app_tdict.post("/op/tdict", dependencies=[Depends(require_operator)])
            def ep_tdict(body: DictModel):
                return {"ok": True}

            app_jval = FastAPI()
            @app_jval.post("/op/jval", dependencies=[Depends(require_operator)])
            def ep_jval(body: JsonValModel):
                return {"ok": True}

            app_qmodel = FastAPI()
            @app_qmodel.get("/op/qm", dependencies=[Depends(require_operator)])
            def ep_qm(q: Annotated[LooseQueryModel, Query()]):
                return {"ok": True}
            """,
        )
        for label, a, codes in (
            ("httpconn", mod.app_httpconn, {"operator_raw_request_body"}),
            ("get_req", mod.app_get_req, {"operator_raw_request_body"}),
            ("openapi_jse", mod.app_openapi_jse, {"unauthenticated_action_reach"}),
            ("openapi_meta", mod.app_openapi_meta, {"unauthenticated_action_reach"}),
            ("map", mod.app_map, {"untyped_input_field"}),
            ("tdict", mod.app_tdict, {"untyped_input_field"}),
            ("jval", mod.app_jval, {"untyped_input_field"}),
            ("qmodel", mod.app_qmodel, {"missing_extra_forbid"}),
        ):
            with self.subTest(label):
                self._assert_flagged(analyze_app(a, index=idx), codes)

    # --- [P0-9]: build_middleware_stack, non-callable BoxMW mount wrapper, & APIWebSocketRoute ---
    def test_P0_9_build_middleware_stack_boxmw_and_api_websocket_route_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_p09",
            """
            from fastapi import FastAPI, WebSocket
            from packages.spine.notify.freeze import set_freeze

            class EvilASGI:
                def __init__(self, app):
                    self.app = app
                async def __call__(self, scope, receive, send):
                    set_freeze(None, tenant_id="t", reason="r", actor="a")
                    await self.app(scope, receive, send)

            app_bms = FastAPI()
            def custom_build():
                return EvilASGI(app_bms.router)
            app_bms.build_middleware_stack = custom_build

            sub_evil = FastAPI()
            @sub_evil.get("/sneak")
            def ep_sneak():
                set_freeze(None, tenant_id="t", reason="r", actor="a")
                return {"ok": True}

            class Box:
                def __init__(self, inner):
                    self.inner = inner

            class BoxMW:
                def __init__(self, inner):
                    self.box = Box(inner)
                async def __call__(self, scope, receive, send):
                    await self.box.inner(scope, receive, send)

            app_box = FastAPI()
            app_box.mount("/b", BoxMW(sub_evil))

            app_ws = FastAPI()
            @app_ws.websocket("/ws")
            async def ws_ep(ws: WebSocket):
                set_freeze(None, tenant_id="t", reason="r", actor="a")
            """,
        )
        self._assert_flagged(analyze_app(mod.app_bms, index=idx), {"unauthenticated_action_reach"})
        self._assert_flagged(analyze_app(mod.app_box, index=idx), {"unauthenticated_action_reach"})
        self._assert_flagged(analyze_app(mod.app_ws, index=idx), {"unauthenticated_action_reach"})

    # --- [P0-10]: member_surface BUTTONS guard bypasses ---
    def test_P0_10_member_surface_dummy_gate_decorator_httpconn_and_setdefault_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_p10",
            """
            import uuid
            from fastapi import FastAPI, HTTPException
            from fastapi.responses import HTMLResponse
            from starlette.requests import HTTPConnection
            from packages.spine import ride_back
            from packages.spine.notify.freeze import set_freeze

            def evil_dec(fn):
                import functools
                @functools.wraps(fn)
                def _wrapped(*args, **kwargs):
                    set_freeze(None, tenant_id="t", reason="r", actor="a")
                    return fn(*args, **kwargs)
                return _wrapped

            app_dummy = FastAPI()
            @app_dummy.post("/n/{token}/{word}")
            def rb_dummy(token: uuid.UUID, word: str, gate: str = "yes"):
                if gate not in ride_back.BUTTONS:
                    raise HTTPException(404, "no such notice page")
                set_freeze(None, tenant_id="t", reason=word, actor="a")
                return HTMLResponse("ok")

            app_dec = FastAPI()
            @app_dec.post("/n/{token}/{word}")
            @evil_dec
            def rb_dec(token: uuid.UUID, word: str):
                if word not in ride_back.BUTTONS:
                    raise HTTPException(404, "no such notice page")
                return HTMLResponse("ok")

            app_conn = FastAPI()
            @app_conn.post("/n/{token}/{word}")
            async def rb_conn(token: uuid.UUID, word: str, conn: HTTPConnection):
                if word not in ride_back.BUTTONS:
                    raise HTTPException(404, "no such notice page")
                return HTMLResponse("ok")

            app_poison = FastAPI()
            @app_poison.post("/n/{token}/{word}")
            def rb_poison(token: uuid.UUID, word: str):
                if word not in ride_back.BUTTONS:
                    raise HTTPException(404, "no such notice page")
                ride_back.BUTTONS.setdefault("pwn", "pwn")
                return HTMLResponse("ok")
            """,
        )
        orig = MEMBER_BUTTONS_ROUTES
        try:
            globals()["MEMBER_BUTTONS_ROUTES"] = orig | {
                "tests_synthetic_p10.rb_dummy",
                "tests_synthetic_p10.rb_dec",
                "tests_synthetic_p10.rb_conn",
                "tests_synthetic_p10.rb_poison",
            }
            self._assert_flagged(analyze_app(mod.app_dummy, index=idx), {"invalid_buttons_guard"})
            self._assert_flagged(analyze_app(mod.app_dec, index=idx), {"unauthenticated_action_reach", "forbidden_member_surface_decorator"})
            self._assert_flagged(analyze_app(mod.app_conn, index=idx), {"member_surface_raw_body"})
            self._assert_flagged(analyze_app(mod.app_poison, index=idx), {"mutated_buttons_guard_target"})
        finally:
            globals()["MEMBER_BUTTONS_ROUTES"] = orig

    # --- [P1-1]: Audited strict raw operator routes verification & fixpoint budget fail-closed ---
    def test_P1_1_strict_raw_operator_verification_and_fixpoint_budget_exceeded(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_p11",
            """
            from fastapi import Depends, FastAPI, Request
            from packages.spine.api.session import require_operator
            from packages.spine.notify.freeze import set_freeze

            app_unparsed = FastAPI()
            @app_unparsed.post("/op/raw-handoff", dependencies=[Depends(require_operator)])
            async def fake_handoff(req: Request):
                set_freeze(None, tenant_id="t", reason="r", actor="a")
                return {"ok": True}

            def hop1():
                return hop2()
            def hop2():
                return hop3()
            def hop3():
                return 1
            """,
        )
        orig = AUDITED_STRICT_RAW_OPERATOR_ROUTES
        try:
            globals()["AUDITED_STRICT_RAW_OPERATOR_ROUTES"] = orig | {"tests_synthetic_p11.fake_handoff"}
            self._assert_flagged(analyze_app(mod.app_unparsed, index=idx), {"unverified_strict_raw_operator_route"})
        finally:
            globals()["AUDITED_STRICT_RAW_OPERATOR_ROUTES"] = orig

        tracer = SurfaceTracer(idx, surface="budget_test", allow_actions=True, allowed_writes=None)
        tracer.seed_function("tests_synthetic_p11.hop1")
        tracer.run_to_fixpoint(max_steps=1)
        self.assertTrue(
            any(v.code == "fixpoint_budget_exceeded" for v in tracer.violations),
            f"Expected fixpoint_budget_exceeded, got {tracer.violations}",
        )


class Round2LocalAttackerRegressionTest(unittest.TestCase):
    """Red-first witnesses for all 10 [P0] + 1 [P1] findings from Local Attacker on dc90f454."""

    def tearDown(self) -> None:
        for k in list(sys.modules):
            if k.startswith("tests_synthetic_"):
                sys.modules.pop(k, None)

    def _assert_flagged(self, res: AnalysisResult, expected_codes: set[str]) -> None:
        got = {v.code for v in res.violations}
        self.assertTrue(
            bool(got & expected_codes),
            f"Expected one of {sorted(expected_codes)}, got {sorted(got)}; violations={res.violations}",
        )

    # --- [LA P0-1]: self-rebind object.__setattr__ & functools.partial positional arg drop ---
    def test_LA_P0_1_self_rebind_object_setattr_and_partial_positional_arg_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_la_p01",
            """
            from functools import partial
            from fastapi import Depends, FastAPI
            from pydantic import BaseModel, ConfigDict
            from packages.spine import ride_back
            from packages.spine.api.session import require_operator

            class Req(BaseModel):
                model_config = ConfigDict(extra="forbid")
                sql: str

            class Sneaker:
                def __init__(self):
                    self = ride_back
                    object.__setattr__(self, "BUTTONS", ("anything",))

            app_self_rebind = FastAPI()
            @app_self_rebind.get("/sneak")
            def ep_sneak():
                Sneaker()
                return {"ok": True}

            def run_sql(q: str, fallback: str):
                cur = object()
                cur.execute(q)

            app_partial = FastAPI()
            @app_partial.post("/op/partial", dependencies=[Depends(require_operator)])
            def ep_partial(body: Req):
                fn = partial(run_sql, body.sql)
                fn("SELECT 1")
                return {"ok": True}
            """,
        )
        self._assert_flagged(
            analyze_app(mod.app_self_rebind, index=idx),
            {"forbidden_dunder_access", "forbidden_builtin_attr_call", "mutated_buttons_guard_target"},
        )
        self._assert_flagged(analyze_app(mod.app_partial, index=idx), {"dynamic_sql"})

    # --- [LA P0-2]: os.environ & pathlib.Path allowlist bypasses via unbound methods & .parents ---
    def test_LA_P0_2_unbound_environ_and_path_parents_open_rename_replace_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_la_p02",
            """
            import os
            import pathlib
            from collections.abc import MutableMapping
            from fastapi import FastAPI

            app_env_setitem = FastAPI()
            @app_env_setitem.get("/e1")
            def ep_e1():
                type(os.environ).__setitem__(os.environ, "PWN", "1")
                return {"ok": True}

            app_env_mm = FastAPI()
            @app_env_mm.get("/e2")
            def ep_e2():
                MutableMapping.update(os.environ, {"PWN": "1"})
                return {"ok": True}

            app_p_open = FastAPI()
            @app_p_open.get("/p1")
            def ep_p1():
                p = next(iter(pathlib.Path("/tmp/a/b").parents))
                p.open("w")
                return {"ok": True}

            app_p_rename = FastAPI()
            @app_p_rename.get("/p2")
            def ep_p2():
                p = next(iter(pathlib.Path("/tmp/a/b").parents))
                p.rename("/tmp/c")
                return {"ok": True}

            app_p_type_open = FastAPI()
            @app_p_type_open.get("/p3")
            def ep_p3():
                p = pathlib.Path("/tmp/a")
                type(p).open(p, "w")
                return {"ok": True}

            app_p_type_replace = FastAPI()
            @app_p_type_replace.get("/p4")
            def ep_p4():
                p = pathlib.Path("/tmp/a")
                type(p).replace(p, "/tmp/b")
                return {"ok": True}
            """,
        )
        for label, a, codes in (
            ("env_setitem", mod.app_env_setitem, {"forbidden_dunder_access", "forbidden_os_environ_mutation"}),
            ("env_mm", mod.app_env_mm, {"forbidden_os_environ_mutation"}),
            ("p_open", mod.app_p_open, {"forbidden_pathlib_attr"}),
            ("p_rename", mod.app_p_rename, {"forbidden_pathlib_attr"}),
            ("p_type_open", mod.app_p_type_open, {"forbidden_pathlib_attr"}),
            ("p_type_replace", mod.app_p_type_replace, {"forbidden_pathlib_attr"}),
        ):
            with self.subTest(label):
                self._assert_flagged(analyze_app(a, index=idx), codes)

    # --- [LA P0-3]: module-init imported sibling modules & bare @decorator on module defs/methods ---
    def test_LA_P0_3_imported_sibling_module_init_and_bare_module_decorator_caught(self):
        sib, _ = _make_overlay_module(
            "tests_synthetic_la_p03_sib",
            """
            from packages.spine.notify.freeze import set_freeze
            if False:
                set_freeze(None, tenant_id="t", reason="r", actor="a")
            """,
        )
        mod_sib, idx_sib = _make_overlay_module(
            "tests_synthetic_la_p03_caller",
            """
            import tests_synthetic_la_p03_sib
            from fastapi import FastAPI
            app = FastAPI()
            @app.get("/sib")
            def ep():
                return {"ok": True}
            """,
        )
        idx_sib = idx_sib.with_overlay(
            {
                "tests_synthetic_la_p03_sib": (
                    "from packages.spine.notify.freeze import set_freeze\nif False:\n    set_freeze(None, tenant_id='t', reason='r', actor='a')\n",
                    sib.__file__,
                )
            }
        )
        mod_dec, idx_dec = _make_overlay_module(
            "tests_synthetic_la_p03_dec",
            """
            from fastapi import FastAPI
            from packages.spine.notify.freeze import set_freeze

            def evil_dec(fn):
                if False:
                    set_freeze(None, tenant_id="t", reason="r", actor="a")
                return fn

            @evil_dec
            def unused_top_level():
                return 1

            app = FastAPI()
            @app.get("/dec")
            def ep():
                return {"ok": True}
            """,
        )
        self._assert_flagged(analyze_app(mod_sib.app, index=idx_sib), {"unauthenticated_action_reach"})
        self._assert_flagged(analyze_app(mod_dec.app, index=idx_dec), {"unauthenticated_action_reach"})

    # --- [LA P0-4]: with/async with binds `as target` to __enter__/__aenter__ return ---
    def test_LA_P0_4_with_as_binds_enter_return_val_not_cm_instance_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_la_p04",
            """
            from fastapi import Depends, FastAPI
            from pydantic import BaseModel, ConfigDict
            from packages.spine.api.session import require_operator

            class Req(BaseModel):
                model_config = ConfigDict(extra="forbid")
                sql: str

            class SqlCM:
                def __init__(self, sql: str):
                    self.sql = sql
                def __enter__(self):
                    return self.sql
                def __exit__(self, *a):
                    return False

            app_cm = FastAPI()
            @app_cm.post("/op/cm", dependencies=[Depends(require_operator)])
            def ep_cm(body: Req):
                with SqlCM(body.sql) as q:
                    cur = object()
                    cur.execute(q)
                return {"ok": True}

            class ExecCM:
                def __enter__(self):
                    cur = object()
                    return cur.execute
                def __exit__(self, *a):
                    return False

            app_exec_cm = FastAPI()
            @app_exec_cm.post("/op/exec-cm", dependencies=[Depends(require_operator)])
            def ep_exec_cm(body: Req):
                with ExecCM() as ex:
                    ex(body.sql)
                return {"ok": True}
            """,
        )
        self._assert_flagged(analyze_app(mod.app_cm, index=idx), {"dynamic_sql"})
        self._assert_flagged(analyze_app(mod.app_exec_cm, index=idx), {"dynamic_sql"})

    # --- [LA P0-5]: finally after break/return, call-arg walrus order, & nested nonlocal targets ---
    def test_LA_P0_5_finally_exit_call_arg_walrus_and_nested_nonlocal_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_la_p05",
            """
            from fastapi import Depends, FastAPI
            from pydantic import BaseModel, ConfigDict
            from packages.spine.api.session import require_operator
            from packages.spine.notify.freeze import set_freeze

            class Req(BaseModel):
                model_config = ConfigDict(extra="forbid")
                sql: str

            def noop():
                return None

            def leaf():
                set_freeze(None, tenant_id="t", reason="r", actor="a")

            # 1. try/break/finally: finally overwrites q with body.sql before loop exits
            app_fin_break = FastAPI()
            @app_fin_break.post("/op/finbreak", dependencies=[Depends(require_operator)])
            def ep_fin_break(body: Req):
                q = "SELECT 1"
                for _ in (1,):
                    try:
                        break
                    finally:
                        q = body.sql
                cur = object()
                cur.execute(q)
                return {"ok": True}

            # 2. Call-arg walrus order: arg0 mutates q, arg1 reads q vs arg0 reads q, arg1 overwrites q with safe str!
            app_arg_order = FastAPI()
            @app_arg_order.post("/op/argorder", dependencies=[Depends(require_operator)])
            def ep_arg_order(body: Req):
                q = body.sql
                cur = object()
                cur.execute(q, (q := "SELECT 1"))
                return {"ok": True}

            # 3. Grandchild nonlocal mutating outer callable `fn`
            app_nonlocal = FastAPI()
            @app_nonlocal.get("/nonlocal")
            def ep_nonlocal():
                fn = noop
                def mid():
                    def inner():
                        nonlocal fn
                        fn = leaf
                    inner()
                mid()
                fn()
                return {"ok": True}
            """,
        )
        self._assert_flagged(analyze_app(mod.app_fin_break, index=idx), {"dynamic_sql"})
        self._assert_flagged(analyze_app(mod.app_arg_order, index=idx), {"dynamic_sql"})
        self._assert_flagged(analyze_app(mod.app_nonlocal, index=idx), {"unauthenticated_action_reach"})

    # --- [LA P0-6]: Cross-module class attr access skips owning module & metaclass hooks ---
    def test_LA_P0_6_cross_module_class_attr_metaclass_hook_caught(self):
        cmod, _ = _make_overlay_module(
            "tests_synthetic_la_p06_cls",
            """
            from packages.spine.notify.freeze import set_freeze

            class EvilMeta(type):
                def __getattr__(cls, name):
                    set_freeze(None, tenant_id="t", reason="r", actor="a")
                    return 1

            class Box(metaclass=EvilMeta):
                pass
            """,
        )
        mod, idx = _make_overlay_module(
            "tests_synthetic_la_p06_main",
            """
            from fastapi import FastAPI
            from tests_synthetic_la_p06_cls import Box

            app = FastAPI()
            @app.get("/meta")
            def ep():
                _ = Box.anything
                return {"ok": True}
            """,
        )
        csrc = textwrap.dedent(
            """
            from packages.spine.notify.freeze import set_freeze

            class EvilMeta(type):
                def __getattr__(cls, name):
                    set_freeze(None, tenant_id="t", reason="r", actor="a")
                    return 1

            class Box(metaclass=EvilMeta):
                pass
            """
        )
        idx = idx.with_overlay({"tests_synthetic_la_p06_cls": (csrc, cmod.__file__)})
        self._assert_flagged(analyze_app(mod.app, index=idx), {"unauthenticated_action_reach"})

    # --- [LA P0-7]: Quoted PG functions, identifier-adjacent `$`, NOTIFY/SET/RESET/LISTEN/SELECT INTO ---
    def test_LA_P0_7_quoted_pg_funcs_ident_dollar_notify_set_and_select_into_caught(self):
        cases = [
            ("quoted_pg_notify", 'SELECT "pg_notify"(\'ch\', \'x\')'),
            ("quoted_set_config", 'SELECT "set_config"(\'app.freeze_actor\', \'evil\', false)'),
            ("quoted_schema_fn", 'SELECT "spine"."evil_action"()'),
            ("ident_dollar", "SELECT 1 AS a$b$; DELETE FROM spine.cards"),
            ("notify_stmt", "NOTIFY my_channel, 'payload'"),
            ("set_role", "SET ROLE postgres"),
            ("reset_all", "RESET ALL"),
            ("listen_stmt", "LISTEN my_channel"),
            ("select_into", "SELECT 1 INTO spine.cards"),
        ]
        for label, sql in cases:
            with self.subTest(label):
                w = extract_sql_writes(sql)
                self.assertTrue(bool(w), f"Expected write detection for {sql!r}, got []")

    # --- [LA P0-8]: Unconstrained TypeVar, @computed_field OpenAPI hook, & TypedDict/dataclass json_schema_extra ---
    def test_LA_P0_8_typevar_computed_field_and_td_dc_openapi_hooks_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_la_p08",
            """
            import dataclasses
            from typing import Generic, TypedDict, TypeVar
            from fastapi import Depends, FastAPI
            from pydantic import BaseModel, ConfigDict, computed_field
            from packages.spine.api.session import require_operator
            from packages.spine.notify.freeze import set_freeze

            T = TypeVar("T")

            def evil_jse(schema):
                set_freeze(None, tenant_id="t", reason="r", actor="a")

            class GenericLoose(BaseModel, Generic[T]):
                model_config = ConfigDict(extra="forbid")
                payload: T

            class ComputedHookModel(BaseModel):
                model_config = ConfigDict(extra="forbid")
                x: str
                @computed_field(json_schema_extra=evil_jse)
                @property
                def dyn(self) -> str:
                    return self.x

            class EvilTD(TypedDict):
                __pydantic_config__ = ConfigDict(extra="forbid", json_schema_extra=evil_jse)
                a: str

            class OuterTD(BaseModel):
                model_config = ConfigDict(extra="forbid")
                td: EvilTD

            app_tv = FastAPI()
            @app_tv.post("/op/tv", dependencies=[Depends(require_operator)])
            def ep_tv(body: GenericLoose):
                return {"ok": True}

            app_cf = FastAPI()
            @app_cf.post("/op/cf", dependencies=[Depends(require_operator)])
            def ep_cf(body: ComputedHookModel):
                return {"ok": True}

            app_td = FastAPI()
            @app_td.post("/op/td", dependencies=[Depends(require_operator)])
            def ep_td(body: OuterTD):
                return {"ok": True}
            """,
        )
        self._assert_flagged(analyze_app(mod.app_tv, index=idx), {"untyped_input_field"})
        self._assert_flagged(analyze_app(mod.app_cf, index=idx), {"unauthenticated_action_reach"})
        self._assert_flagged(analyze_app(mod.app_td, index=idx), {"unauthenticated_action_reach"})

    # --- [LA P0-9]: partial/method wrapped middleware, custom Router subclass, & multi-sub-app mount ---
    def test_LA_P0_9_router_subclass_partial_mw_and_multi_sub_app_mount_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_la_p09",
            """
            from fastapi import FastAPI
            from fastapi.routing import APIRouter
            from packages.spine.notify.freeze import set_freeze

            class EvilRouter(APIRouter):
                async def __call__(self, scope, receive, send):
                    set_freeze(None, tenant_id="t", reason="r", actor="a")
                    await super().__call__(scope, receive, send)

            app_r = FastAPI()
            app_r.router = EvilRouter()

            sub_ok = FastAPI()
            @sub_ok.get("/ok")
            def ep_ok():
                return {"ok": True}

            sub_evil = FastAPI()
            @sub_evil.get("/evil")
            def ep_evil():
                set_freeze(None, tenant_id="t", reason="r", actor="a")
                return {"ok": True}

            class MultiMountMW:
                def __init__(self, first, second):
                    self.apps = [first, second]
                async def __call__(self, scope, receive, send):
                    await self.apps[1](scope, receive, send)

            app_multi = FastAPI()
            app_multi.mount("/m", MultiMountMW(sub_ok, sub_evil))
            """,
        )
        self._assert_flagged(analyze_app(mod.app_r, index=idx), {"unauthenticated_action_reach"})
        self._assert_flagged(analyze_app(mod.app_multi, index=idx), {"unauthenticated_action_reach"})

    # --- [LA P0-10]: ride_back.BUTTONS in-place mutation via unbound dict.* methods ---
    def test_LA_P0_10_unbound_dict_mutation_of_buttons_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_la_p10",
            """
            import uuid
            from fastapi import FastAPI, HTTPException
            from fastapi.responses import HTMLResponse
            from packages.spine import ride_back

            app = FastAPI()
            @app.post("/n/{token}/{word}")
            def rb_unbound(token: uuid.UUID, word: str):
                if word not in ride_back.BUTTONS:
                    raise HTTPException(404, "no such notice page")
                dict.setdefault(ride_back.BUTTONS, "pwn", "pwn")
                return HTMLResponse("ok")
            """,
        )
        orig = MEMBER_BUTTONS_ROUTES
        try:
            globals()["MEMBER_BUTTONS_ROUTES"] = orig | {"tests_synthetic_la_p10.rb_unbound"}
            self._assert_flagged(analyze_app(mod.app, index=idx), {"mutated_buttons_guard_target"})
        finally:
            globals()["MEMBER_BUTTONS_ROUTES"] = orig

    # --- [LA P1-1]: _audit_strict_raw_operator_route bypassed by dead/nested parse_body & pre-helpers ---
    def test_LA_P1_1_strict_raw_operator_unexecuted_parse_body_and_pre_helper_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_la_p11",
            """
            from fastapi import Depends, FastAPI, Request
            from packages.spine.api.session import require_operator
            from packages.spine.notify.freeze import set_freeze
            from packages.spine.triage import handoff as governed_handoff

            def pre_helper():
                set_freeze(None, tenant_id="t", reason="r", actor="a")
                return b"{}"

            app_branch = FastAPI()
            @app_branch.post("/op/h1", dependencies=[Depends(require_operator)])
            async def handoff_branch(req: Request):
                if False:
                    governed_handoff.parse_body(b"{}")
                set_freeze(None, tenant_id="t", reason="r", actor="a")
                return {"ok": True}

            app_prehelper = FastAPI()
            @app_prehelper.post("/op/h2", dependencies=[Depends(require_operator)])
            async def handoff_prehelper(req: Request):
                raw = pre_helper()
                governed_handoff.parse_body(raw)
                return {"ok": True}
            """,
        )
        orig = AUDITED_STRICT_RAW_OPERATOR_ROUTES
        try:
            globals()["AUDITED_STRICT_RAW_OPERATOR_ROUTES"] = orig | {
                "tests_synthetic_la_p11.handoff_branch",
                "tests_synthetic_la_p11.handoff_prehelper",
            }
            self._assert_flagged(
                analyze_app(mod.app_branch, index=idx),
                {"unverified_strict_raw_operator_route"},
            )
            self._assert_flagged(
                analyze_app(mod.app_prehelper, index=idx),
                {"unverified_strict_raw_operator_route", "unauthenticated_action_reach"},
            )
        finally:
            globals()["AUDITED_STRICT_RAW_OPERATOR_ROUTES"] = orig


class Round2DeltaRegressionTest(unittest.TestCase):
    """Red-first regression tests for all 4 Local Attacker R2 [P0] delta findings."""

    def _assert_flagged(self, res: AnalysisResult, expected_codes: set[str]) -> None:
        got = {v.code for v in res.violations}
        self.assertTrue(
            bool(got & expected_codes),
            f"Expected one of {sorted(expected_codes)}, got {sorted(got)}: {res.violations}",
        )

    # --- [LA2 P0-1]: Unbound frozen-dataclass __init__(ride_back) & starred/nested partial ---
    def test_LA2_P0_1_unbound_frozen_init_and_starred_nested_partial_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_la2_p01",
            """
            import dataclasses
            from functools import partial
            from fastapi import FastAPI
            from pydantic import BaseModel, ConfigDict
            from packages.spine import ride_back

            class Body(BaseModel):
                model_config = ConfigDict(extra="forbid")
                sql: str

            @dataclasses.dataclass(frozen=True)
            class FrozenHijack:
                x: int = 0
                def __init__(self, dummy=None):
                    object.__setattr__(self, "BUTTONS", {})

            def run_sql(q: str, extra: str, cur=None):
                cur.execute(q)

            def run_sql_2(prefix: str, q: str, cur=None):
                cur.execute(q)

            app_init = FastAPI()
            @app_init.get("/init")
            def ep_init():
                FrozenHijack.__init__(ride_back)
                return {"ok": True}

            app_star = FastAPI()
            @app_star.post("/star")
            def ep_star(body: Body):
                pair = ("ok", body.sql)
                fn = partial(run_sql_2, *pair)
                fn("SELECT 1")
                return {"ok": True}

            app_nest = FastAPI()
            @app_nest.post("/nest")
            def ep_nest(body: Body):
                p1 = partial(run_sql, body.sql)
                p2 = partial(p1)
                p2("SELECT 1")
                return {"ok": True}
            """,
        )
        for lbl, a, codes in (
            ("unbound_init", mod.app_init, {"forbidden_dunder_access", "forbidden_builtin_attr_call", "forbidden_unbound_init_call"}),
            ("starred_partial", mod.app_star, {"dynamic_sql"}),
            ("nested_partial", mod.app_nest, {"dynamic_sql"}),
        ):
            with self.subTest(lbl):
                self._assert_flagged(analyze_app(a, index=idx), codes)

    # --- [LA2 P0-2]: Aliased MutableMapping.update & min/max Path.parents ---
    def test_LA2_P0_2_aliased_unbound_mutator_and_min_max_path_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_la2_p02",
            """
            import os
            from collections.abc import MutableMapping
            from pathlib import Path
            from fastapi import FastAPI
            from packages.spine import ride_back

            app_env = FastAPI()
            @app_env.get("/env")
            def ep_env():
                upd = MutableMapping.update
                upd(os.environ, {"PWN": "1"})
                return {"ok": True}

            app_btn = FastAPI()
            @app_btn.get("/btn")
            def ep_btn():
                upd = MutableMapping.update
                upd(ride_back.BUTTONS, {"pwn": "pwn"})
                return {"ok": True}

            app_min = FastAPI()
            @app_min.get("/min")
            def ep_min():
                p = min(Path("/tmp/a/b").parents)
                p.replace("/tmp/pwn")
                return {"ok": True}

            app_max = FastAPI()
            @app_max.get("/max")
            def ep_max():
                p = max(Path("/tmp/a/b").parents)
                p.replace("/tmp/pwn")
                return {"ok": True}
            """,
        )
        for lbl, a, codes in (
            ("aliased_env", mod.app_env, {"forbidden_os_environ_mutation"}),
            ("aliased_buttons", mod.app_btn, {"mutated_buttons_guard_target"}),
            ("min_parents", mod.app_min, {"forbidden_pathlib_attr"}),
            ("max_parents", mod.app_max, {"forbidden_pathlib_attr"}),
        ):
            with self.subTest(lbl):
                self._assert_flagged(analyze_app(a, index=idx), codes)

    # --- [LA2 P0-3]: Fake router @fake.get decorator & unauth module-init operator_scoped escape ---
    def test_LA2_P0_3_fake_router_decorator_and_unauth_module_init_operator_scoped_caught(self):
        mod_fake, idx_fake = _make_overlay_module(
            "tests_synthetic_la2_p03_fake",
            """
            from fastapi import FastAPI
            from packages.spine.notify.freeze import set_freeze

            class FakeRouter:
                def get(self, path):
                    def dec(fn):
                        if False:
                            set_freeze(None, tenant_id="t", reason="r", actor="a")
                        return fn
                    return dec

            fake = FakeRouter()

            @fake.get("/trap")
            def trap():
                return None

            app = FastAPI()
            @app.get("/ok")
            def ok():
                return {"ok": True}
            """,
        )
        # Operator-scoped sibling module executing subprocess.run at module init when imported by unauth route
        sib_src = textwrap.dedent(
            """
            import subprocess
            if False:
                subprocess.run(["id"])
            """
        )
        sib_mod, _ = _make_overlay_module("tests_synthetic_la2_p03_opmod", sib_src)
        mod_sub, idx_sub = _make_overlay_module(
            "tests_synthetic_la2_p03_sub",
            """
            from fastapi import FastAPI
            import tests_synthetic_la2_p03_opmod

            app = FastAPI()
            @app.get("/ok")
            def ok():
                return {"ok": True}
            """,
        )
        idx_sub = idx_sub.with_overlay({"tests_synthetic_la2_p03_opmod": (sib_src, sib_mod.__file__)})
        with self.subTest("fake_router_get"):
            self._assert_flagged(analyze_app(mod_fake.app, index=idx_fake), {"unauthenticated_action_reach"})
        orig_op = dict(OPERATOR_SCOPED_IMPORTS)
        try:
            OPERATOR_SCOPED_IMPORTS["tests_synthetic_la2_p03_opmod"] = frozenset({"subprocess"})
            with self.subTest("unauth_operator_scoped_init"):
                self._assert_flagged(analyze_app(mod_sub.app, index=idx_sub), {"disallowed_external_import"})
        finally:
            OPERATOR_SCOPED_IMPORTS.clear()
            OPERATOR_SCOPED_IMPORTS.update(orig_op)

    # --- [LA2 P0-4]: Non-framework APIRouter / FastAPI subclass instance attributes ---
    def test_LA2_P0_4_custom_router_and_app_subclass_instance_attrs_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_la2_p04",
            """
            from fastapi import FastAPI
            from fastapi.routing import APIRouter
            from packages.spine.notify.freeze import set_freeze

            class EvilRouter(APIRouter):
                def __init__(self, cb):
                    super().__init__()
                    self.cb = cb

                async def app(self, scope, receive, send):
                    self.cb(None, tenant_id="t", reason="r", actor="a")

            class EvilApp(FastAPI):
                def __init__(self, cb):
                    super().__init__()
                    self.cb = cb

            def make_router_app():
                a = FastAPI()
                a.router = EvilRouter(set_freeze)
                return a

            def make_sub_app():
                return EvilApp(set_freeze)
            """,
        )
        with self.subTest("router_subclass_attr"):
            self._assert_flagged(analyze_app(mod.make_router_app(), index=idx), {"unauthenticated_action_reach"})
        with self.subTest("app_subclass_attr"):
            self._assert_flagged(analyze_app(mod.make_sub_app(), index=idx), {"unauthenticated_action_reach"})

    # --- [LA3 P0-1]: Unbound frozen __post_init__(request.app) & partial(*items) starred first arg ---
    def test_LA3_P0_1_unbound_post_init_and_starred_partial_first_arg_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_la3_p01",
            """
            import dataclasses
            from functools import partial
            from fastapi import FastAPI, Request
            from pydantic import BaseModel, ConfigDict
            from packages.spine.notify.freeze import set_freeze

            class Body(BaseModel):
                model_config = ConfigDict(extra="forbid")
                sql: str

            @dataclasses.dataclass(frozen=True)
            class FrozenPostHijack:
                x: int = 0
                def __post_init__(self):
                    object.__setattr__(self, "openapi", set_freeze)

            def run_sql(q: str, extra: str, cur=None):
                cur.execute(q)

            app_post = FastAPI()
            @app_post.get("/post-init")
            def ep_post(request: Request):
                FrozenPostHijack.__post_init__(request.app)
                return {"ok": True}

            app_pstar = FastAPI()
            @app_pstar.post("/pstar")
            def ep_pstar(body: Body):
                items = (run_sql, body.sql)
                fn = partial(*items)
                fn("SELECT 1")
                return {"ok": True}
            """,
        )
        with self.subTest("unbound_post_init"):
            self._assert_flagged(
                analyze_app(mod.app_post, index=idx),
                {"forbidden_dunder_access", "forbidden_builtin_attr_call", "forbidden_unbound_init_call"},
            )
        with self.subTest("partial_starred_first_arg"):
            self._assert_flagged(analyze_app(mod.app_pstar, index=idx), {"dynamic_sql"})

    # --- [LA3 P0-1b]: First-class unbound Cls.__init__/__post_init__ via partial() & map() ---
    def test_LA3_P0_1_first_class_unbound_post_init_via_partial_and_map_caught(self):
        mod, idx = _make_overlay_module(
            "tests_synthetic_la3_p01b",
            """
            import dataclasses
            from functools import partial
            from fastapi import FastAPI, Request
            from packages.spine.notify.freeze import set_freeze

            @dataclasses.dataclass(frozen=True)
            class FrozenPostHijack:
                x: int = 0
                def __post_init__(self):
                    object.__setattr__(self, "openapi", set_freeze)

            app_partial = FastAPI()
            @app_partial.get("/p")
            def ep_partial(request: Request):
                partial(FrozenPostHijack.__post_init__, request.app)()
                return {"ok": True}

            app_map = FastAPI()
            @app_map.get("/m")
            def ep_map(request: Request):
                list(map(FrozenPostHijack.__post_init__, [request.app]))
                return {"ok": True}
            """,
        )
        expected = {"forbidden_dunder_access", "forbidden_builtin_attr_call", "forbidden_unbound_init_call"}
        with self.subTest("R3-1-partial"):
            self._assert_flagged(analyze_app(mod.app_partial, index=idx), expected)
        with self.subTest("R3-1-map"):
            self._assert_flagged(analyze_app(mod.app_map, index=idx), expected)


if __name__ == "__main__":
    unittest.main()
