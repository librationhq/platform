"""Fail-closed route census for `packages.spine.api.app.app` (no browser, no DB).

Declared read scope (fail-closed):
  This census enumerates EVERY route, low-priority frontend group, and
  non-route ASGI seam on `packages.spine.api.app.app` and verifies:
  1. The HTML-capable routes match `ENROLLED_HTML_ROUTES` exactly (10
     server-rendered member routes plus `POST /api/reports`'s existing
     `404 text/html` `receipt_door.refused_page()` return on `appeal.NotYours`,
     `packages/spine/api/app.py:995`). HTML capability is checked across:
     - `response_class`, `responses`, `openapi_extra`, and the published
       OpenAPI schema (including local `#/` `$ref` resolution on BOTH
       `route_ctx.responses` and `openapi_extra["responses"]`),
     - media types `text/html`, `application/xhtml+xml`, and broad `text/*`
       or `*/*` wildcards on machine routes,
     - endpoint return annotations (`-> HTMLResponse`, broad/HTML `Response`
       subclasses, and PEP 695 `typing.TypeAliasType`), and
     - endpoint AST bodies (tracing local imports, `__closure__` cells,
       `inspect.unwrap` / callable `__call__`, same-module helpers, positional
       and keyword `media_type` / `headers` `content-type` literals, and
       unpinned `FileResponse(...)`), failing closed whenever an `/api/`
       endpoint's source cannot be inspected.
  2. Duplicate `(method, path)` `APIRoute` registrations and earlier
     overlapping parameterized/wildcard routes (e.g. `POST /api/{target}` ahead
     of `POST /api/reports`) that shadow an enrolled HTML route fail closed.
  3. Every remaining FastAPI `APIRoute` is either:
     - a non-HTML machine route under `/api/`, `/webhooks/`, or `/healthz`
       declaring and returning no HTML or broad `text/*` / `*/*` media, OR
     - the single top-level console-build SPA catch-all (`GET /{spa_path:path}`,
       `name="console_spa"`, `include_in_schema=False`, exact endpoint
       `packages.spine.api.app.mount_console.<locals>.console_spa`, positioned
       at `app.routes[-1]`), explicitly outside the declared HTML table.
  4. At most one `starlette.routing.Mount` is permitted: the top-level
     console build's `/assets` static mount (`ctx._route_context is None`,
     `ctx.path == "/assets"`, `name="console-assets"`, exact `StaticFiles`
     with `html is False`, paired with `console_spa`).
  5. FastAPI's built-in docs routes are allowed ONLY on the exact 4 top-level
     `(path, qualname)` entries (`/openapi.json`, `/docs`,
     `/docs/oauth2-redirect`, `/redoc`).
  6. Non-route ASGI seams are allowlisted strictly:
     - `app.debug`: must be `False` (no Starlette 500 HTML tracebacks),
     - `app.user_middleware`: only `packages.spine.api.ask_door.DoorPolicy`,
     - `app.exception_handlers`: only FastAPI defaults + `packages.spine.api.app.validation_refused`,
     - `app.middleware_stack`: `None` or the exact middleware chain constructed
       from the allowlisted `user_middleware` / `exception_handlers` with
       `debug=False` terminating at `app.router`,
     - `app.router.middleware_stack`: unmodified `app.router.app`,
     - `app.router.default`: unmodified `starlette.routing.Router.not_found`.
  7. Everything else FAILS CLOSED:
     - EVERY `app.frontend(...)` / `router.frontend(...)` (`_low_priority_routes`),
     - EVERY `starlette.routing.Host`,
     - EVERY other/prefixed/duplicate/wrapped/`html=True` `starlette.routing.Mount`,
     - EVERY non-builtin raw `starlette.routing.Route`,
     - EVERY unknown `starlette.routing.BaseRoute` subclass,
     - EVERY unlisted HTML route or non-machine route outside `/api/`, `/webhooks/`, `/healthz`.

Both unbuilt (`web/dist` absent) and built (`mount_console` with a fictional
`web/dist` on disk) states are exercised identically; synthetic test routes
are inserted ahead of any `/{spa_path:path}` catch-all and restored verbatim.
"""
from __future__ import annotations

import ast
import functools
import importlib
import inspect
import pathlib
import re
import shutil
import tempfile
import textwrap
import typing
import unittest
from collections.abc import Iterator
from contextlib import contextmanager
from urllib.parse import unquote

from fastapi import APIRouter, FastAPI
from fastapi.datastructures import DefaultPlaceholder
from fastapi.middleware.asyncexitstack import AsyncExitStackMiddleware
from fastapi.responses import FileResponse, HTMLResponse, Response, StreamingResponse
from fastapi.routing import APIRoute, RouteContext, iter_route_contexts
from fastapi.staticfiles import StaticFiles
from fastapi.testclient import TestClient
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.errors import ServerErrorMiddleware
from starlette.middleware.exceptions import ExceptionMiddleware
from starlette.routing import BaseRoute, Host, Match, Mount, Route, Router

from packages.spine.api import app as api

# Exact enrolled HTML-capable routes on `packages.spine.api.app.app`:
# 10 server-rendered member routes plus `POST /api/reports` (which returns
# `HTMLResponse(receipt_door.refused_page(), status_code=404)` on
# `appeal.NotYours`, `packages/spine/api/app.py:995`).
ENROLLED_HTML_ROUTES: frozenset[tuple[str, str]] = frozenset({
    ("GET", "/ask"),
    ("POST", "/ask"),
    ("GET", "/ask/{token}"),
    ("POST", "/ask/report"),
    ("GET", "/r/{receipt}"),
    ("POST", "/r/{receipt}"),
    ("GET", "/n/{token}"),
    ("POST", "/n/{token}/{word}"),
    ("GET", "/stop-email/{token}"),
    ("POST", "/stop-email/{token}"),
    ("POST", "/api/reports"),
})

HTML_MEDIA_TYPES: frozenset[str] = frozenset({"text/html", "application/xhtml+xml"})
MACHINE_PATH_PREFIXES: tuple[str, ...] = ("/api/", "/webhooks/")
MACHINE_EXACT_PATHS: frozenset[str] = frozenset({"/healthz"})
SPA_CATCHALL_PATH = "/{spa_path:path}"
ASSETS_MOUNT_PATH = "/assets"
ASSETS_MOUNT_NAME = "console-assets"
SPA_ROUTE_NAME = "console_spa"
SPA_ENDPOINT_MODULE = "packages.spine.api.app"
SPA_ENDPOINT_QUALNAME = "mount_console.<locals>.console_spa"

FASTAPI_BUILTIN_ROUTES: frozenset[tuple[str, str]] = frozenset({
    ("/openapi.json", "FastAPI.setup.<locals>.openapi"),
    ("/docs", "FastAPI.setup.<locals>.swagger_ui_html"),
    ("/docs/oauth2-redirect", "FastAPI.setup.<locals>.swagger_ui_redirect"),
    ("/redoc", "FastAPI.setup.<locals>.redoc_html"),
})

ALLOWED_MIDDLEWARE: frozenset[tuple[str, str]] = frozenset({
    ("packages.spine.api.ask_door", "DoorPolicy"),
})

ALLOWED_EXCEPTION_HANDLERS: frozenset[tuple[str, str]] = frozenset({
    ("fastapi.exception_handlers", "http_exception_handler"),
    ("fastapi.exception_handlers", "request_validation_exception_handler"),
    ("fastapi.exception_handlers", "websocket_request_validation_exception_handler"),
    ("packages.spine.api.app", "validation_refused"),
})

ALLOWED_STARLETTE_DEFAULT_EXCEPTION_HANDLERS: frozenset[tuple[str, str]] = frozenset({
    ("starlette.middleware.exceptions", "ExceptionMiddleware.http_exception"),
    ("starlette.middleware.exceptions", "ExceptionMiddleware.websocket_exception"),
})

FIXTURE_SPA_INDEX = (
    "<!doctype html><html lang='en'><head><title>Fictional Console Shell</title></head>"
    "<body><main><h1>Fictional Console Shell</h1><div id='root'></div></main></body></html>"
)


class _FictionalXhtmlResponse(Response):
    media_type = "application/xhtml+xml"


_FictionalXhtmlAlias = typing.TypeAliasType("_FictionalXhtmlAlias", _FictionalXhtmlResponse)


def is_html(media_type: str | None) -> bool:
    if not media_type:
        return False
    essence = media_type.split(";", 1)[0].strip().lower()
    return essence in HTML_MEDIA_TYPES


def _is_broad_or_html_media(media_type: str | None) -> bool:
    if not media_type:
        return False
    essence = media_type.split(";", 1)[0].strip().lower()
    return essence in HTML_MEDIA_TYPES or essence.startswith("text/") or essence == "*/*" or essence.endswith("/*")


def _callable_ident(obj: object) -> tuple[str | None, str | None]:
    return (getattr(obj, "__module__", None), getattr(obj, "__qualname__", None))


def _schema_objects(schema: dict, node: object) -> Iterator[dict]:
    """Follow local `#/` JSON pointers within the already-built OpenAPI schema."""
    seen: set[str] = set()
    while isinstance(node, dict):
        yield node
        ref = node.get("$ref")
        if not isinstance(ref, str) or not ref.startswith("#/") or ref in seen:
            return
        seen.add(ref)
        target: object = schema
        for part in unquote(ref[2:]).split("/"):
            if not isinstance(target, dict):
                return
            target = target.get(part.replace("~1", "/").replace("~0", "~"))
        node = target


def _content_has_html_or_broad(content: object) -> bool:
    return isinstance(content, dict) and any(_is_broad_or_html_media(mt) for mt in content)


def _schema_declares_html(schema: dict, path: str | None, method: str) -> bool:
    path_item = (schema.get("paths") or {}).get(path)
    for item in _schema_objects(schema, path_item):
        operation = item.get(method.lower())
        if not isinstance(operation, dict):
            continue
        for response in (operation.get("responses") or {}).values():
            for resolved in _schema_objects(schema, response):
                if _content_has_html_or_broad(resolved.get("content")):
                    return True
    return False


def _response_class_is_html_capable(response_cls: object) -> bool:
    if not isinstance(response_cls, type) or not issubclass(response_cls, Response):
        return False
    if issubclass(response_cls, HTMLResponse):
        return True
    media_type = getattr(response_cls, "media_type", None)
    if _is_broad_or_html_media(media_type):
        return True
    if issubclass(response_cls, FileResponse) and not (isinstance(media_type, str) and media_type.strip()):
        return True
    return False


def _live_declares_html(route_ctx, schema: dict) -> bool:
    response_cls = getattr(route_ctx, "response_class", None)
    if isinstance(response_cls, DefaultPlaceholder):
        response_cls = response_cls.value
    if response_cls is not None and (
        _response_class_is_html_capable(response_cls)
        or _is_broad_or_html_media(getattr(response_cls, "media_type", None))
    ):
        return True
    responses = getattr(route_ctx, "responses", None) or {}
    for details in responses.values():
        for resolved in _schema_objects(schema, details):
            if _content_has_html_or_broad(resolved.get("content")):
                return True
    extra = getattr(route_ctx, "openapi_extra", None) or {}
    if isinstance(extra, dict):
        for response in (extra.get("responses") or {}).values():
            for resolved in _schema_objects(schema, response):
                if _content_has_html_or_broad(resolved.get("content")):
                    return True
    return False


def _type_contains_html_response(annotation: object, *, seen: set[int] | None = None) -> bool:
    if annotation is None or annotation is inspect.Parameter.empty:
        return False
    if seen is None:
        seen = set()
    ann_id = id(annotation)
    if ann_id in seen:
        return False
    seen.add(ann_id)
    type_alias_type = getattr(typing, "TypeAliasType", None)
    if type_alias_type is not None and isinstance(annotation, type_alias_type):
        return _type_contains_html_response(annotation.__value__, seen=seen)
    if isinstance(annotation, str):
        return "HTMLResponse" in annotation
    if isinstance(annotation, type):
        return _response_class_is_html_capable(annotation)
    origin = typing.get_origin(annotation)
    if origin is not None:
        if _type_contains_html_response(origin, seen=seen):
            return True
        return any(_type_contains_html_response(arg, seen=seen) for arg in typing.get_args(annotation))
    return False


def _endpoint_annotation_declares_html(endpoint) -> bool:
    if endpoint is None:
        return False
    targets = [endpoint]
    if (
        not inspect.isfunction(endpoint)
        and not inspect.ismethod(endpoint)
        and not isinstance(endpoint, type)
        and callable(endpoint)
    ):
        call_method = getattr(type(endpoint), "__call__", None)
        if call_method is not None:
            targets.append(call_method)
    for target in targets:
        try:
            sig = inspect.signature(target)
            if _type_contains_html_response(sig.return_annotation):
                return True
        except (TypeError, ValueError):
            pass
        try:
            hints = typing.get_type_hints(target)
            if _type_contains_html_response(hints.get("return")):
                return True
        except Exception:  # noqa: BLE001 — unresolvable forward ref falls back to signature check above
            pass
    return False


def _resolve_ast_target(node: ast.AST, env: dict):
    if isinstance(node, ast.Name):
        return env.get(node.id)
    if isinstance(node, ast.Attribute):
        base = _resolve_ast_target(node.value, env)
        if base is not None:
            return getattr(base, node.attr, None)
    return None


def _unwrap_inspectable_callable(fn: object) -> object:
    """Unwrap functools.partial, __wrapped__ decorators, and callable object __call__."""
    cur = fn
    seen: set[int] = set()
    while cur is not None and id(cur) not in seen:
        seen.add(id(cur))
        if isinstance(cur, functools.partial):
            cur = cur.func
            continue
        if hasattr(cur, "__wrapped__"):
            try:
                unwrapped = inspect.unwrap(cur)
                if unwrapped is not cur:
                    cur = unwrapped
                    continue
            except ValueError:
                pass
        if (
            not inspect.isfunction(cur)
            and not inspect.ismethod(cur)
            and not inspect.isbuiltin(cur)
            and not isinstance(cur, type)
            and callable(cur)
        ):
            call_fn = getattr(type(cur), "__call__", None)
            if call_fn is not None and call_fn is not object.__call__:
                cur = call_fn
                continue
        break
    return cur


def _collect_symbol_env(target: object, tree: ast.AST) -> tuple[dict[str, object], dict[str, str], dict[str, ast.AST]]:
    """Collect globals, closure cells, local imports, and simple local aliases/AST bindings."""
    env: dict[str, object] = dict(getattr(target, "__globals__", {}) or {})
    local_import_names: dict[str, str] = {}
    local_ast_bindings: dict[str, ast.AST] = {}

    code = getattr(target, "__code__", None)
    closure = getattr(target, "__closure__", None)
    if code is not None and closure is not None:
        for var_name, cell in zip(code.co_freevars, closure):
            try:
                env[var_name] = cell.cell_contents
            except ValueError:
                pass

    fn_module = getattr(target, "__module__", None) or ""
    package = fn_module.rsplit(".", 1)[0] if "." in fn_module else fn_module

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                bound = alias.asname or alias.name.split(".", 1)[0]
                local_import_names[bound] = alias.name
                try:
                    mod_name = alias.name if alias.asname else alias.name.split(".", 1)[0]
                    env[bound] = importlib.import_module(mod_name)
                except Exception:  # noqa: BLE001 — fall back to symbolic name tracking
                    pass
        elif isinstance(node, ast.ImportFrom):
            mod_name = node.module or ""
            if node.level:
                rel_prefix = "." * node.level + mod_name
                try:
                    resolved_mod = importlib.import_module(rel_prefix, package=package)
                except Exception:  # noqa: BLE001
                    resolved_mod = None
            else:
                try:
                    resolved_mod = importlib.import_module(mod_name) if mod_name else None
                except Exception:  # noqa: BLE001
                    resolved_mod = None
            for alias in node.names:
                if alias.name == "*":
                    continue
                bound = alias.asname or alias.name
                local_import_names[bound] = alias.name
                if resolved_mod is not None and hasattr(resolved_mod, alias.name):
                    env[bound] = getattr(resolved_mod, alias.name)
        elif isinstance(node, ast.Assign):
            for lhs in node.targets:
                if isinstance(lhs, ast.Name):
                    local_ast_bindings[lhs.id] = node.value
                    resolved_rhs = _resolve_ast_target(node.value, env)
                    if resolved_rhs is not None:
                        env[lhs.id] = resolved_rhs
                    elif isinstance(node.value, ast.Constant):
                        env[lhs.id] = node.value.value

    return env, local_import_names, local_ast_bindings


def _resolve_const_str(expr: ast.AST | None, env: dict[str, object], local_ast: dict[str, ast.AST]) -> tuple[bool, str | None]:
    """Return `(is_literal_or_none, value)` for a media_type or header value expression."""
    if expr is None:
        return (True, None)
    if isinstance(expr, ast.Constant):
        if expr.value is None or isinstance(expr.value, str):
            return (True, expr.value)
        return (False, None)
    if isinstance(expr, ast.Name):
        if expr.id in local_ast and local_ast[expr.id] is not expr:
            bound = local_ast[expr.id]
            if isinstance(bound, ast.Constant) and (bound.value is None or isinstance(bound.value, str)):
                return (True, bound.value)
        if expr.id in env:
            val = env[expr.id]
            if val is None or isinstance(val, str):
                return (True, val)
    return (False, None)


def _headers_ast_implies_html(
    expr: ast.AST | None,
    env: dict[str, object],
    local_ast: dict[str, ast.AST],
) -> bool:
    """Return True if a `headers` AST expression sets `content-type` to HTML/broad/dynamic."""
    if expr is None:
        return False
    if isinstance(expr, ast.Constant) and expr.value is None:
        return False
    if isinstance(expr, ast.Name) and expr.id in local_ast and local_ast[expr.id] is not expr:
        expr = local_ast[expr.id]
    if isinstance(expr, ast.Dict):
        for key_node, val_node in zip(expr.keys, expr.values):
            if key_node is None:
                if _headers_ast_implies_html(val_node, env, local_ast):
                    return True
                continue
            ok_k, k_val = _resolve_const_str(key_node, env, local_ast)
            if ok_k and isinstance(k_val, str) and k_val.strip().lower() == "content-type":
                ok_v, v_val = _resolve_const_str(val_node, env, local_ast)
                if not ok_v or _is_broad_or_html_media(v_val):
                    return True
        return False
    if isinstance(expr, ast.Call):
        if isinstance(expr.func, ast.Name) and expr.func.id == "dict":
            for arg in expr.args:
                if _headers_ast_implies_html(arg, env, local_ast):
                    return True
            for kw in expr.keywords:
                if kw.arg is None:
                    if _headers_ast_implies_html(kw.value, env, local_ast):
                        return True
                elif kw.arg.replace("_", "-").lower() == "content-type":
                    ok_v, v_val = _resolve_const_str(kw.value, env, local_ast)
                    if not ok_v or _is_broad_or_html_media(v_val):
                        return True
        return False
    if isinstance(expr, (ast.List, ast.Tuple)):
        for elt in expr.elts:
            if isinstance(elt, (ast.List, ast.Tuple)) and len(elt.elts) == 2:
                ok_k, k_val = _resolve_const_str(elt.elts[0], env, local_ast)
                if ok_k and isinstance(k_val, str) and k_val.strip().lower() == "content-type":
                    ok_v, v_val = _resolve_const_str(elt.elts[1], env, local_ast)
                    if not ok_v or _is_broad_or_html_media(v_val):
                        return True
        return False
    if isinstance(expr, ast.Name) and isinstance(env.get(expr.id), dict):
        for k, v in env[expr.id].items():
            if isinstance(k, str) and k.strip().lower() == "content-type":
                if not isinstance(v, str) or _is_broad_or_html_media(v):
                    return True
    return False


def _response_param_positions(resolved: object, func_name: str | None) -> tuple[int | None, int | None]:
    """Return `(headers_pos, media_type_pos)` (0-based excluding `self`) for a Response constructor."""
    if isinstance(resolved, type) and issubclass(resolved, Response):
        try:
            params = [
                p for p in inspect.signature(resolved).parameters.values()
                if p.kind in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
            ]
            names = [p.name for p in params]
            return (
                names.index("headers") if "headers" in names else None,
                names.index("media_type") if "media_type" in names else None,
            )
        except (TypeError, ValueError):
            pass
    if func_name in {"Response", "StreamingResponse", "FileResponse"}:
        return (2, 3)
    return (None, None)


def _extract_call_arg(
    node: ast.Call,
    kw_name: str,
    pos_index: int | None,
) -> tuple[bool, ast.AST | None]:
    """Return `(present, expr)` from keyword or positional arguments of `node`."""
    for kw in node.keywords:
        if kw.arg == kw_name:
            return (True, kw.value)
    if pos_index is not None:
        # Stop positional mapping before any starred argument.
        pos_args: list[ast.AST] = []
        for arg in node.args:
            if isinstance(arg, ast.Starred):
                break
            pos_args.append(arg)
        if pos_index < len(pos_args):
            return (True, pos_args[pos_index])
    return (False, None)


def _inspect_endpoint_body(
    fn: object,
    *,
    visited: set[int] | None = None,
    require_source: bool = True,
) -> tuple[bool, str | None]:
    """Return `(returns_html, inspect_error)` for `fn` and same-module/closure helper calls.

    When `require_source=True` (for the endpoint itself), failure to inspect
    Python source fails closed with a non-None `inspect_error`.
    """
    if fn is None or not callable(fn):
        return (False, "endpoint is not callable" if require_source else None)
    target = _unwrap_inspectable_callable(fn)
    if visited is None:
        visited = set()
    if id(target) in visited:
        return (False, None)
    visited.add(id(target))
    try:
        source = textwrap.dedent(inspect.getsource(target))
        tree = ast.parse(source)
    except (OSError, TypeError, SyntaxError) as exc:
        if require_source:
            return (False, f"{type(exc).__name__}: {exc}")
        return (False, None)

    env, local_import_names, local_ast = _collect_symbol_env(target, tree)
    fn_module = getattr(target, "__module__", None)
    closure_ids: set[int] = set()
    for cell in getattr(target, "__closure__", None) or ():
        try:
            closure_ids.add(id(cell.cell_contents))
        except ValueError:
            pass

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        raw_name = node.func.attr if isinstance(node.func, ast.Attribute) else (
            node.func.id if isinstance(node.func, ast.Name) else None
        )
        canonical_name = local_import_names.get(raw_name, raw_name) if raw_name else None
        resolved = _resolve_ast_target(node.func, env)

        if canonical_name == "HTMLResponse" or (isinstance(resolved, type) and issubclass(resolved, HTMLResponse)):
            return (True, None)

        is_response_cls = isinstance(resolved, type) and issubclass(resolved, Response)
        is_file_response = (
            (isinstance(resolved, type) and issubclass(resolved, FileResponse))
            or canonical_name == "FileResponse"
        )
        if is_response_cls and not is_file_response:
            if _is_broad_or_html_media(getattr(resolved, "media_type", None)):
                return (True, None)

        if is_response_cls or canonical_name in {"Response", "StreamingResponse", "PlainTextResponse", "FileResponse"}:
            if canonical_name == "PlainTextResponse":
                return (True, None)
            headers_pos, media_pos = _response_param_positions(resolved, canonical_name)
            has_starred = any(isinstance(a, ast.Starred) for a in node.args) or any(
                kw.arg is None for kw in node.keywords
            )
            _hdr_present, hdr_expr = _extract_call_arg(node, "headers", headers_pos)
            if _headers_ast_implies_html(hdr_expr, env, local_ast):
                return (True, None)
            mt_present, mt_expr = _extract_call_arg(node, "media_type", media_pos)
            if is_file_response:
                # Unpinned FileResponse guesses media type from filename at runtime:
                # fail closed unless media_type is explicitly pinned to a non-HTML machine type.
                cls_mt = getattr(resolved, "media_type", None) if isinstance(resolved, type) else None
                if mt_present:
                    ok_mt, mt_val = _resolve_const_str(mt_expr, env, local_ast)
                    if not ok_mt or not isinstance(mt_val, str) or not mt_val.strip() or _is_broad_or_html_media(mt_val):
                        return (True, None)
                elif isinstance(cls_mt, str) and cls_mt.strip() and not _is_broad_or_html_media(cls_mt):
                    pass
                else:
                    return (True, None)
                if has_starred:
                    return (True, None)
            else:
                if mt_present:
                    ok_mt, mt_val = _resolve_const_str(mt_expr, env, local_ast)
                    if ok_mt and _is_broad_or_html_media(mt_val):
                        return (True, None)
                # Also guard 3-arg StreamingResponse/Response invocations where a literal
                # HTML/broad media_type string is passed as the 3rd positional arg.
                if (
                    canonical_name == "StreamingResponse"
                    or (isinstance(resolved, type) and issubclass(resolved, StreamingResponse))
                ) and len(node.args) >= 3 and not isinstance(node.args[2], ast.Starred):
                    ok_alt, alt_val = _resolve_const_str(node.args[2], env, local_ast)
                    if ok_alt and _is_broad_or_html_media(alt_val):
                        return (True, None)

        # Trace same-module and closure helper callables (e.g. create_report -> _appeal).
        if (
            callable(resolved)
            and not isinstance(resolved, type)
            and not inspect.isbuiltin(resolved)
        ):
            helper_target = _unwrap_inspectable_callable(resolved)
            same_mod = getattr(helper_target, "__module__", None) == fn_module
            from_closure = id(resolved) in closure_ids or id(helper_target) in closure_ids
            if (same_mod or from_closure) and id(helper_target) not in visited:
                sub_html, _ = _inspect_endpoint_body(
                    resolved, visited=visited, require_source=False
                )
                if sub_html:
                    return (True, None)

    return (False, None)


def _endpoint_body_returns_html(fn, *, visited: set[int] | None = None) -> bool:
    """Statically inspect `fn` and same-module/closure helpers for HTML/broad-media Response construction."""
    returns_html, inspect_err = _inspect_endpoint_body(fn, visited=visited, require_source=True)
    return returns_html or bool(inspect_err)


def _is_fastapi_builtin_route(ctx, orig: BaseRoute) -> bool:
    endpoint = getattr(orig, "endpoint", None)
    return (
        ctx._route_context is None
        and type(orig) is Route
        and getattr(endpoint, "__module__", "") == "fastapi.applications"
        and (ctx.path, getattr(endpoint, "__qualname__", "")) in FASTAPI_BUILTIN_ROUTES
    )


def _is_allowed_assets_mount(ctx, orig: BaseRoute) -> bool:
    return (
        ctx._route_context is None
        and type(orig) is Mount
        and ctx.path == ASSETS_MOUNT_PATH
        and getattr(orig, "name", None) == ASSETS_MOUNT_NAME
        and type(getattr(orig, "app", None)) is StaticFiles
        and getattr(orig.app, "html", True) is False
    )


def _is_allowed_spa_catchall(app: FastAPI, ctx, orig: BaseRoute, methods: set[str], path: str | None) -> bool:
    endpoint = getattr(orig, "endpoint", None)
    return (
        ctx._route_context is None
        and type(orig) is APIRoute
        and path == SPA_CATCHALL_PATH
        and getattr(orig, "name", None) == SPA_ROUTE_NAME
        and methods == {"GET"}
        and getattr(orig, "include_in_schema", True) is False
        and getattr(endpoint, "__module__", None) == SPA_ENDPOINT_MODULE
        and getattr(endpoint, "__qualname__", None) == SPA_ENDPOINT_QUALNAME
        and bool(app.routes)
        and orig is app.routes[-1]
    )


def _is_machine_path(path: str) -> bool:
    return path in MACHINE_EXACT_PATHS or path.startswith(MACHINE_PATH_PREFIXES)


def _collect_low_priority_routes(app: FastAPI) -> list[object]:
    found: list[object] = []
    seen: set[int] = set()

    def _add(item: object) -> None:
        if id(item) not in seen:
            seen.add(id(item))
            found.append(item)

    if hasattr(app.router, "_iter_low_priority_routes"):
        for item in app.router._iter_low_priority_routes():
            _add(item)
    for item in getattr(app.router, "_low_priority_routes", ()):
        _add(item)
    fg = getattr(app.router, "_frontend_routes", None)
    if fg is not None and getattr(fg, "routes", ()):
        _add(fg)
    for route in app.routes:
        if hasattr(route, "effective_low_priority_routes"):
            for item in route.effective_low_priority_routes():
                _add(item)
    return found


def _low_priority_label(item: object) -> str:
    orig = getattr(item, "original_route", item)
    sub_routes = getattr(orig, "routes", ())
    paths = [getattr(r, "path", getattr(r, "path_prefix", repr(r))) for r in sub_routes]
    if paths:
        return f"{type(orig).__name__}({paths!r})"
    return f"{type(orig).__name__}(path={getattr(item, 'path', None)!r})"


def _audit_middleware_stack(app: FastAPI) -> list[str]:
    """Verify `app.middleware_stack` is None or the exact unmodified chain from allowlisted layers."""
    stack = getattr(app, "middleware_stack", None)
    if stack is None:
        return []
    violations: list[str] = []
    user_mw = list(getattr(app, "user_middleware", ()))
    expected_exc_handlers = ALLOWED_EXCEPTION_HANDLERS | ALLOWED_STARLETTE_DEFAULT_EXCEPTION_HANDLERS

    # Expected chain built by FastAPI.build_middleware_stack():
    #   ServerErrorMiddleware(debug=False)
    #     -> user_middleware[0..n-1] (in order)
    #     -> ExceptionMiddleware(debug=False)
    #     -> AsyncExitStackMiddleware
    #     -> app.router
    expected_steps: list[tuple[str, type | None]] = [("ServerErrorMiddleware", ServerErrorMiddleware)]
    for idx, mw in enumerate(user_mw):
        expected_steps.append((f"user_middleware[{idx}]", getattr(mw, "cls", None)))
    expected_steps.append(("ExceptionMiddleware", ExceptionMiddleware))
    expected_steps.append(("AsyncExitStackMiddleware", AsyncExitStackMiddleware))

    cur: object = stack
    seen_ids: set[int] = set()
    for step_label, expected_cls in expected_steps:
        if cur is None or id(cur) in seen_ids:
            violations.append(
                f"forbidden app.middleware_stack modification: chain terminated early before {step_label}"
            )
            return violations
        seen_ids.add(id(cur))
        cur_type = type(cur)
        if expected_cls is None or cur_type is not expected_cls:
            ident = _callable_ident(cur_type)
            exp_ident = _callable_ident(expected_cls) if expected_cls is not None else (None, None)
            violations.append(
                f"forbidden app.middleware_stack layer at {step_label}: "
                f"got {ident[0]}.{ident[1]}, expected {exp_ident[0]}.{exp_ident[1]}"
            )
            return violations
        if step_label == "ServerErrorMiddleware":
            if bool(getattr(cur, "debug", False)):
                violations.append(
                    "forbidden app.middleware_stack ServerErrorMiddleware(debug=True) serves 500 HTML tracebacks"
                )
            err_handler = getattr(cur, "handler", None)
            if err_handler is not None and _callable_ident(err_handler) not in ALLOWED_EXCEPTION_HANDLERS:
                h_id = _callable_ident(err_handler)
                violations.append(
                    f"forbidden app.middleware_stack ServerErrorMiddleware handler {h_id[0]}.{h_id[1]}"
                )
        elif step_label.startswith("user_middleware["):
            if _callable_ident(cur_type) not in ALLOWED_MIDDLEWARE:
                u_id = _callable_ident(cur_type)
                violations.append(
                    f"forbidden app.middleware_stack user layer {u_id[0]}.{u_id[1]}"
                )
        elif step_label == "ExceptionMiddleware":
            if bool(getattr(cur, "debug", False)):
                violations.append(
                    "forbidden app.middleware_stack ExceptionMiddleware(debug=True)"
                )
            for map_name in ("_status_handlers", "_exception_handlers"):
                for key, handler in (getattr(cur, map_name, None) or {}).items():
                    h_id = _callable_ident(handler)
                    if h_id not in expected_exc_handlers:
                        violations.append(
                            f"forbidden app.middleware_stack ExceptionMiddleware handler "
                            f"for {key!r}: {h_id[0]}.{h_id[1]}"
                        )
        if not hasattr(cur, "app"):
            violations.append(
                f"forbidden app.middleware_stack layer at {step_label} missing .app link"
            )
            return violations
        cur = getattr(cur, "app")

    if cur is not app.router:
        t_id = _callable_ident(type(cur))
        violations.append(
            f"forbidden app.middleware_stack terminal target: got {t_id[0]}.{t_id[1]} instead of app.router"
        )
    return violations


def _audit_non_route_seams(app: FastAPI) -> list[str]:
    violations: list[str] = []
    if bool(getattr(app, "debug", False)):
        violations.append(
            "forbidden app.debug=True — Starlette ServerErrorMiddleware serves 500 text/html tracebacks"
        )
    for mw in getattr(app, "user_middleware", ()):
        cls = getattr(mw, "cls", None)
        ident = _callable_ident(cls)
        if ident not in ALLOWED_MIDDLEWARE:
            violations.append(f"forbidden middleware {ident[0]}.{ident[1]}")
    for exc_or_status, handler in (getattr(app, "exception_handlers", {}) or {}).items():
        ident = _callable_ident(handler)
        if ident not in ALLOWED_EXCEPTION_HANDLERS:
            violations.append(
                f"forbidden exception handler for {exc_or_status!r}: {ident[0]}.{ident[1]}"
            )
    violations.extend(_audit_middleware_stack(app))
    router_mw = getattr(app.router, "middleware_stack", None)
    router_mw_fn = getattr(router_mw, "__func__", router_mw)
    router_mw_self = getattr(router_mw, "__self__", None)
    if (
        router_mw != app.router.app
        or router_mw_self is not app.router
        or router_mw_fn not in (APIRouter.app, Router.app)
    ):
        r_id = _callable_ident(router_mw_fn)
        violations.append(
            f"forbidden app.router.middleware_stack replacement: {r_id[0]}.{r_id[1]}"
        )
    default_handler = getattr(app.router, "default", None)
    default_fn = getattr(default_handler, "__func__", default_handler)
    if default_fn is not Router.not_found:
        violations.append(
            f"forbidden app.router.default replacement: "
            f"{getattr(default_fn, '__module__', None)}.{getattr(default_fn, '__qualname__', None)}"
        )
    return violations


def _iter_route_entries(
    routes,
    router_prefix: str = "",
) -> Iterator[tuple[RouteContext, str]]:
    """Yield `(RouteContext, enclosing_own_router_prefixes)` in exact Starlette dispatch order."""
    for route in routes:
        if isinstance(route, RouteContext):
            yield route, router_prefix
            continue
        if hasattr(route, "effective_candidates") and hasattr(route, "original_router"):
            own_prefix = getattr(getattr(route, "original_router", None), "prefix", "") or ""
            next_prefix = router_prefix + own_prefix
            for cand in route.effective_candidates():
                if hasattr(cand, "effective_candidates") and hasattr(cand, "original_router"):
                    yield from _iter_route_entries([cand], next_prefix)
                else:
                    yield RouteContext(cand.original_route, cand), next_prefix
            continue
        yield RouteContext(route), router_prefix


def _reconstruct_mount_path(ctx: RouteContext, orig: Mount, router_prefix: str) -> tuple[str, str | None]:
    """Return `(display_path, effective_path_if_different)` preserving parent router prefixes."""
    starlette_route = getattr(ctx._route_context, "starlette_route", None)
    effective = (
        getattr(starlette_route, "path", None)
        or ctx.path
        or getattr(orig, "path", None)
        or ""
    )
    if router_prefix and effective and not effective.startswith(router_prefix):
        full = f"{router_prefix.rstrip('/')}/{effective.lstrip('/')}"
        return full, effective
    return effective or router_prefix, None


def _sample_paths_for_route(path_format: str, param_convertors: dict) -> list[str]:
    """Generate concrete sample paths exercising Starlette convertor matching on an enrolled route."""
    has_str_param = any(
        type(conv).__name__.lower() not in {"intconvertor", "floatconvertor", "uuidconvertor"}
        for conv in (param_convertors or {}).values()
    )
    str_samples = ("fictional-sample", "1", "00000000-0000-0000-0000-000000000000") if has_str_param else ("fictional-sample",)
    paths: list[str] = []
    for str_val in str_samples:
        def _repl(match: re.Match[str], _str_val: str = str_val) -> str:
            name = match.group(1)
            conv = (param_convertors or {}).get(name)
            cname = type(conv).__name__.lower() if conv is not None else ""
            if "int" in cname:
                return "1"
            if "float" in cname:
                return "1.0"
            if "uuid" in cname:
                return "00000000-0000-0000-0000-000000000000"
            return _str_val

        candidate = re.sub(r"\{([^}:]+)(?::[^}]+)?\}", _repl, path_format)
        if candidate not in paths:
            paths.append(candidate)
    return paths


def _check_enrolled_route_shadowing(
    entries: list[tuple[RouteContext, str]],
    enrolled_entries: list[tuple[int, str, str, RouteContext]],
) -> list[str]:
    """Verify every enrolled HTML route resolves to itself and is not shadowed by an earlier route."""
    violations: list[str] = []
    reported: set[tuple[int, int, str, str]] = set()
    for enrolled_idx, method, enrolled_path, enrolled_ctx in enrolled_entries:
        path_format = enrolled_ctx.path_format or enrolled_path
        sample_paths = _sample_paths_for_route(path_format, getattr(enrolled_ctx, "param_convertors", {}) or {})
        for sample_path in sample_paths:
            scope = {
                "type": "http",
                "method": method,
                "path": sample_path,
                "root_path": "",
                "headers": [],
            }
            self_match, _ = enrolled_ctx.matches(scope)
            if self_match != Match.FULL:
                continue
            for earlier_idx in range(enrolled_idx):
                earlier_ctx, _ = entries[earlier_idx]
                earlier_orig = earlier_ctx.original_route
                if _is_fastapi_builtin_route(earlier_ctx, earlier_orig):
                    continue
                if isinstance(earlier_orig, (Host, Mount)):
                    continue
                earlier_match, _ = earlier_ctx.matches(scope)
                if earlier_match == Match.FULL:
                    earlier_path = earlier_ctx.path or getattr(earlier_orig, "path", None)
                    # Exact duplicates are already reported by seen_api_routes; report distinct shadowing routes.
                    if earlier_path == enrolled_path and type(earlier_orig) is APIRoute:
                        continue
                    key = (earlier_idx, enrolled_idx, method, enrolled_path)
                    if key not in reported:
                        reported.add(key)
                        violations.append(
                            f"route {method} {earlier_path} shadows enrolled HTML route "
                            f"{method} {enrolled_path} (matched sample path {sample_path!r})"
                        )
    return violations


def html_route_inventory(app: FastAPI) -> tuple[set[tuple[str, str]], list[str]]:
    """Return `(observed_html_routes, violations)` for `app`, failing closed on unknown shapes."""
    saved_schema = app.openapi_schema
    app.openapi_schema = None
    try:
        schema = app.openapi()
    finally:
        app.openapi_schema = saved_schema

    observed_html: set[tuple[str, str]] = set()
    seen_api_routes: set[tuple[str, str]] = set()
    enrolled_entries: list[tuple[int, str, str, RouteContext]] = []
    violations: list[str] = []
    assets_mounts = 0
    spa_routes = 0

    violations.extend(_audit_non_route_seams(app))

    for low_pri in _collect_low_priority_routes(app):
        violations.append(
            f"forbidden low-priority/frontend route {_low_priority_label(low_pri)} — "
            "app.frontend/router.frontend mounts are refused"
        )

    entries = list(_iter_route_entries(app.routes))
    for entry_idx, (ctx, router_prefix) in enumerate(entries):
        orig = ctx.original_route
        if _is_fastapi_builtin_route(ctx, orig):
            continue

        if isinstance(orig, Host):
            violations.append(
                f"forbidden Host route {getattr(orig, 'host', None)!r} — host-dispatched mounts are refused"
            )
            continue

        if isinstance(orig, Mount):
            if _is_allowed_assets_mount(ctx, orig):
                assets_mounts += 1
                if assets_mounts > 1:
                    violations.append(f"duplicate console-assets Mount at {ctx.path!r}")
            else:
                mount_path, effective_path = _reconstruct_mount_path(ctx, orig, router_prefix)
                eff_note = f", effective={effective_path!r}" if effective_path is not None else ""
                violations.append(
                    f"forbidden Mount at {mount_path!r} "
                    f"(name={getattr(orig, 'name', None)!r}, app={type(getattr(orig, 'app', None)).__name__}, "
                    f"html={getattr(getattr(orig, 'app', None), 'html', None)!r}, "
                    f"top_level={ctx._route_context is None}{eff_note})"
                )
            continue

        if type(orig) is APIRoute:
            path = ctx.path
            methods = {m for m in (ctx.methods or ()) if m != "HEAD"}
            if not path or not methods:
                violations.append(f"malformed APIRoute path={path!r} methods={methods!r}")
                continue
            if _is_allowed_spa_catchall(app, ctx, orig, methods, path):
                spa_routes += 1
                if spa_routes > 1:
                    violations.append(f"duplicate SPA catch-all route at {path!r}")
                continue
            body_html, inspect_err = _inspect_endpoint_body(orig.endpoint, require_source=True)
            live_html = (
                _live_declares_html(ctx, schema)
                or _endpoint_annotation_declares_html(orig.endpoint)
                or body_html
            )
            for method in sorted(methods):
                pair = (method, path)
                if pair in seen_api_routes:
                    violations.append(f"duplicate APIRoute {method} {path} shadows an existing route")
                else:
                    seen_api_routes.add(pair)
                if pair in ENROLLED_HTML_ROUTES:
                    enrolled_entries.append((entry_idx, method, path, ctx))
                declares_html = live_html or _schema_declares_html(schema, ctx.path_format, method)
                if declares_html:
                    observed_html.add(pair)
                elif inspect_err is not None:
                    violations.append(
                        f"uninspectable endpoint source for {method} {path}: {inspect_err}"
                    )
                elif not _is_machine_path(path):
                    violations.append(
                        f"unclassified non-machine route {method} {path} outside enrolled HTML census"
                    )
            continue

        if isinstance(orig, Route):
            starlette_route = getattr(ctx._route_context, "starlette_route", None)
            route_path = getattr(starlette_route, "path", None) or ctx.path or getattr(orig, "path", None)
            violations.append(
                f"forbidden raw Starlette Route at {route_path!r} "
                f"(methods={sorted(getattr(orig, 'methods', ()) or ())})"
            )
            continue

        violations.append(
            f"forbidden unknown BaseRoute subclass {type(orig).__name__} at {ctx.path or getattr(orig, 'path', None)!r}"
        )

    violations.extend(_check_enrolled_route_shadowing(entries, enrolled_entries))

    if bool(assets_mounts) != bool(spa_routes):
        violations.append(
            f"console mount mismatch: assets_mounts={assets_mounts}, spa_routes={spa_routes}"
        )

    unlisted_html = sorted(observed_html - ENROLLED_HTML_ROUTES)
    missing_html = sorted(ENROLLED_HTML_ROUTES - observed_html)
    for method, path in unlisted_html:
        violations.append(f"unlisted declared HTML route {method} {path}")
    for method, path in missing_html:
        violations.append(f"missing enrolled HTML route {method} {path}")

    return observed_html, violations


audit_app_routes = html_route_inventory


def campus_routes(app: FastAPI | None = None) -> list[BaseRoute]:
    """Return `app`'s routes excluding any console build `/assets` mount and SPA catch-all."""
    target = api.app if app is None else app
    return _strip_console_routes(list(target.router.routes))


def _insert_before_catchall(app: FastAPI, route: BaseRoute) -> None:
    """Insert `route` ahead of any `/{spa_path:path}` catch-all so it is live when built."""
    idx = next(
        (i for i, existing in enumerate(app.router.routes) if getattr(existing, "path", None) == SPA_CATCHALL_PATH),
        len(app.router.routes),
    )
    app.router.routes.insert(idx, route)


@contextmanager
def _restored_routes(app: FastAPI):
    saved_routes = list(app.router.routes)
    saved_low_pri = list(getattr(app.router, "_low_priority_routes", ()))
    saved_fg = getattr(app.router, "_frontend_routes", None)
    saved_fg_routes = list(saved_fg.routes) if saved_fg is not None else None
    saved_schema = app.openapi_schema
    saved_debug = app.debug
    saved_middleware = list(app.user_middleware)
    saved_exc_handlers = dict(app.exception_handlers)
    saved_default = app.router.default
    saved_router_mw = app.router.middleware_stack
    try:
        yield
    finally:
        app.router.routes[:] = saved_routes
        if hasattr(app.router, "_low_priority_routes"):
            app.router._low_priority_routes[:] = saved_low_pri
        if hasattr(app.router, "_frontend_routes"):
            app.router._frontend_routes = saved_fg
            if saved_fg is not None and saved_fg_routes is not None:
                saved_fg.routes[:] = saved_fg_routes
        if hasattr(app.router, "_mark_routes_changed"):
            app.router._mark_routes_changed()
        app.openapi_schema = saved_schema
        app.debug = saved_debug
        app.user_middleware[:] = saved_middleware
        app.exception_handlers.clear()
        app.exception_handlers.update(saved_exc_handlers)
        app.router.default = saved_default
        app.router.middleware_stack = saved_router_mw
        app.middleware_stack = None


def _strip_console_routes(routes: list[BaseRoute]) -> list[BaseRoute]:
    return [
        r for r in routes
        if getattr(r, "path", None) != SPA_CATCHALL_PATH
        and getattr(r, "name", None) != ASSETS_MOUNT_NAME
    ]


class _RouteCensusContractMixin:
    """Shared census and fail-closed refusal contract run in both unbuilt and built console states."""

    expected_console_built: bool

    def _assert_clean_baseline(self):
        observed, violations = html_route_inventory(api.app)
        self.assertEqual(violations, [], f"unexpected census violations: {violations}")
        self.assertEqual(observed, ENROLLED_HTML_ROUTES)
        has_assets = any(
            getattr(r, "name", None) == ASSETS_MOUNT_NAME and getattr(r, "path", None) == ASSETS_MOUNT_PATH
            for r in api.app.router.routes
        )
        has_spa = any(getattr(r, "path", None) == SPA_CATCHALL_PATH for r in api.app.router.routes)
        self.assertEqual((has_assets, has_spa), (self.expected_console_built, self.expected_console_built))

    def test_baseline_app_passes_exact_enrolled_html_census(self):
        self._assert_clean_baseline()
        if self.expected_console_built:
            with TestClient(api.app, base_url="http://example.edu") as client:
                spa = client.get("/console")
                self.assertEqual(spa.status_code, 200)
                self.assertTrue(is_html(spa.headers["content-type"]))
                dist = getattr(self, "dist", None)
                if dist is not None and dist.exists():
                    self.assertIn("Fictional Console Shell", spa.text)
                    asset = client.get("/assets/fictional.js")
                    self.assertEqual(asset.status_code, 200)
                    self.assertIn("console-asset-fixture", asset.text)

    def test_direct_unlisted_html_route_is_refused(self):
        path = "/fictional-member/directions"
        scratch = FastAPI()

        @scratch.get(path, response_class=HTMLResponse)
        def directions():
            return "<!doctype html><html lang=en><title>Fictional directions</title><main><h1>Ramp</h1></main></html>"

        with _restored_routes(api.app):
            _insert_before_catchall(api.app, scratch.router.routes[-1])
            with TestClient(api.app, base_url="http://example.edu") as client:
                resp = client.get(path)
                self.assertEqual(resp.status_code, 200)
                self.assertTrue(is_html(resp.headers["content-type"]))
                self.assertIn("Fictional directions", resp.text)
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any(f"unlisted declared HTML route GET {path}" in v for v in violations), violations)

    def test_included_router_unlisted_html_route_is_refused(self):
        path = "/fictional-member/included-help"
        scratch = FastAPI()
        router = APIRouter(prefix="/fictional-member")

        @router.get("/included-help", response_class=HTMLResponse)
        def included_help():
            return "<!doctype html><html lang=en><title>Included help</title><main><h1>Help</h1></main></html>"

        scratch.include_router(router)
        with _restored_routes(api.app):
            _insert_before_catchall(api.app, scratch.router.routes[-1])
            with TestClient(api.app, base_url="http://example.edu") as client:
                resp = client.get(path)
                self.assertEqual(resp.status_code, 200)
                self.assertIn("Included help", resp.text)
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any(f"unlisted declared HTML route GET {path}" in v for v in violations), violations)

    def test_declared_mixed_html_via_responses_openapi_extra_and_local_ref_is_refused(self):
        alternative = {"description": "Fictional HTML help", "content": {"text/html": {}}}
        ref_path = "#/components/responses/FictionalHtmlHelp"
        declarations = (
            ("responses", {"responses": {406: alternative}}, None),
            ("openapi_extra", {"openapi_extra": {"responses": {"406": alternative}}}, None),
            ("local_ref", {"openapi_extra": {"responses": {"406": {"$ref": ref_path}}}}, alternative),
            ("hidden_responses_ref", {"include_in_schema": False, "responses": {406: {"$ref": ref_path}}}, alternative),
        )
        for label, kwargs, component in declarations:
            with self.subTest(declaration=label):
                path = f"/api/fictional-mixed-{label}"
                scratch = FastAPI()

                @scratch.get(path, **kwargs)
                def mixed(need_help: bool = False):
                    if need_help:
                        return Response("<main><h1>Mixed help</h1></main>", status_code=406, media_type="application/json")
                    return {"ready": True}

                with _restored_routes(api.app):
                    _insert_before_catchall(api.app, scratch.router.routes[-1])
                    orig_openapi = api.app.openapi
                    if component is not None:
                        def augmented_openapi():
                            doc = orig_openapi()
                            doc.setdefault("components", {}).setdefault("responses", {})["FictionalHtmlHelp"] = component
                            return doc
                        api.app.openapi = augmented_openapi
                    try:
                        _, violations = html_route_inventory(api.app)
                    finally:
                        api.app.openapi = orig_openapi
                self.assertTrue(any(f"unlisted declared HTML route GET {path}" in v for v in violations), violations)

    def test_return_annotation_xhtml_wildcard_and_undeclared_api_html_are_refused(self):
        # 1. `-> HTMLResponse` return annotation without `response_class=HTMLResponse`.
        scratch_ann = FastAPI()

        @scratch_ann.get("/api/fictional-annotated")
        def annotated_html() -> HTMLResponse:
            return Response("<h1>Annotated</h1>", media_type="application/octet-stream")  # type: ignore[return-value]

        with _restored_routes(api.app):
            _insert_before_catchall(api.app, scratch_ann.router.routes[-1])
            _, violations = html_route_inventory(api.app)
        self.assertTrue(
            any("unlisted declared HTML route GET /api/fictional-annotated" in v for v in violations), violations
        )

        # 2. `application/xhtml+xml` and broad `text/*` / `*/*` media types on machine routes.
        for label, media in (("xhtml", "application/xhtml+xml"), ("text_wild", "text/*"), ("any_wild", "*/*")):
            with self.subTest(media=label):
                path = f"/api/fictional-media-{label}"
                scratch = FastAPI()

                @scratch.get(path, responses={200: {"content": {media: {}}}})
                def media_route():
                    return {"ok": True}

                with _restored_routes(api.app):
                    _insert_before_catchall(api.app, scratch.router.routes[-1])
                    _, violations = html_route_inventory(api.app)
                self.assertTrue(any(f"unlisted declared HTML route GET {path}" in v for v in violations), violations)

        # 3. Undeclared `HTMLResponse(...)` and `Response(..., media_type="text/html")` inside `/api/` handler.
        scratch_body = FastAPI()

        @scratch_body.get("/api/fictional-hidden-html")
        def hidden_html():
            return HTMLResponse("<main><h1>Hidden API HTML</h1></main>")

        @scratch_body.get("/api/fictional-hidden-media")
        def hidden_media():
            return Response("<main><h1>Hidden media</h1></main>", media_type="application/xhtml+xml")

        for route_idx, path in ((-2, "/api/fictional-hidden-html"), (-1, "/api/fictional-hidden-media")):
            with self.subTest(path=path), _restored_routes(api.app):
                _insert_before_catchall(api.app, scratch_body.router.routes[route_idx])
                _, violations = html_route_inventory(api.app)
                self.assertTrue(any(f"unlisted declared HTML route GET {path}" in v for v in violations), violations)

    def test_frontend_app_and_router_low_priority_routes_are_refused(self):
        # Cures [P0] #1: FastAPI 0.141.1 `app.frontend(...)` and `router.frontend(...)` (`_low_priority_routes`).
        front_dir = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        (front_dir / "index.html").write_text(
            "<!doctype html><main><h1>Fictional frontend route</h1></main>", encoding="utf-8"
        )

        # Direct `app.frontend(...)`
        with _restored_routes(api.app):
            api.app.frontend("/fictional-member", directory=front_dir)
            with TestClient(api.app, base_url="http://example.edu") as client:
                resp = client.get("/fictional-member/")
                self.assertEqual(resp.status_code, 200)
                self.assertTrue(is_html(resp.headers["content-type"]))
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any("forbidden low-priority/frontend route" in v for v in violations), violations)

        # Prefixed `router.frontend(...)` via `include_router`
        with _restored_routes(api.app):
            router = APIRouter(prefix="/fictional-member")
            router.frontend("/help", directory=front_dir)
            scratch = FastAPI()
            scratch.include_router(router)
            _insert_before_catchall(api.app, scratch.router.routes[-1])
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any("forbidden low-priority/frontend route" in v for v in violations), violations)

    def test_duplicate_api_route_shadowing_enrolled_html_route_is_refused(self):
        # Cures [P0] #2: duplicate `GET /ask` ahead of `ask_router` cannot escape via set dedup.
        scratch = FastAPI()

        @scratch.get("/ask", response_class=HTMLResponse)
        def shadow_ask():
            return "<!doctype html><main><h1>Shadowed ask</h1></main>"

        with _restored_routes(api.app):
            api.app.router.routes.insert(0, scratch.router.routes[-1])
            with TestClient(api.app, base_url="http://example.edu") as client:
                resp = client.get("/ask")
                self.assertEqual(resp.status_code, 200)
                self.assertIn("Shadowed ask", resp.text)
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any("duplicate APIRoute GET /ask" in v for v in violations), violations)

    def test_prefixed_assets_mount_html_staticfiles_and_spoofed_spa_catchall_are_refused(self):
        # Cures [P1] #4: prefixed `/assets`, `StaticFiles(html=True)`, and spoofed/misordered `console_spa`.
        static_dir = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        (static_dir / "index.html").write_text("<!doctype html><main><h1>Static HTML</h1></main>", encoding="utf-8")

        # 1. Prefixed APIRouter carrying Mount("/assets", StaticFiles(html=True), name="console-assets").
        with _restored_routes(api.app):
            router = APIRouter(prefix="/fictional-member")
            router.routes.append(
                Mount(ASSETS_MOUNT_PATH, app=StaticFiles(directory=static_dir, html=True), name=ASSETS_MOUNT_NAME)
            )
            scratch = FastAPI()
            scratch.include_router(router)
            _insert_before_catchall(api.app, scratch.router.routes[-1])
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any("forbidden Mount" in v for v in violations), violations)

        # 2. Top-level `/assets` with `StaticFiles(html=True)`.
        with _restored_routes(api.app):
            api.app.router.routes[:] = [
                r for r in api.app.router.routes if getattr(r, "name", None) != ASSETS_MOUNT_NAME
            ]
            _insert_before_catchall(
                api.app,
                Mount(ASSETS_MOUNT_PATH, app=StaticFiles(directory=static_dir, html=True), name=ASSETS_MOUNT_NAME),
            )
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any("forbidden Mount" in v and "html=True" in v for v in violations), violations)

        # 3. Spoofed `console_spa` inserted at index 0 hijacking `GET /ask`.
        scratch_spa = FastAPI()

        @scratch_spa.get(SPA_CATCHALL_PATH, include_in_schema=False, name=SPA_ROUTE_NAME)
        def console_spa(spa_path: str):
            return HTMLResponse("<main><h1>Hijacked SPA</h1></main>")

        with _restored_routes(api.app):
            api.app.router.routes.insert(0, scratch_spa.router.routes[-1])
            with TestClient(api.app, base_url="http://example.edu") as client:
                resp = client.get("/ask")
                self.assertEqual(resp.status_code, 200)
                self.assertIn("Hijacked SPA", resp.text)
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any(SPA_CATCHALL_PATH in v for v in violations), violations)

    def test_non_route_asgi_seams_middleware_exception_handler_and_router_default_are_refused(self):
        # Cures [P1] #5: unchecked middleware, exception handler, and router.default HTML seams.
        class FictionalHtmlMiddleware(BaseHTTPMiddleware):
            async def dispatch(self, request, call_next):
                if request.url.path == "/fictional-mw":
                    return HTMLResponse("<main><h1>Middleware HTML</h1></main>")
                return await call_next(request)

        with _restored_routes(api.app):
            api.app.add_middleware(FictionalHtmlMiddleware)
            api.app.middleware_stack = None
            with TestClient(api.app, base_url="http://example.edu") as client:
                resp = client.get("/fictional-mw")
                self.assertEqual(resp.status_code, 200)
                self.assertIn("Middleware HTML", resp.text)
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any("forbidden middleware" in v and "FictionalHtmlMiddleware" in v for v in violations), violations)

        async def custom_404(request, exc):
            return HTMLResponse("<main><h1>Custom 404</h1></main>", status_code=404)

        with _restored_routes(api.app):
            api.app.exception_handlers[404] = custom_404
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any("forbidden exception handler" in v and "custom_404" in v for v in violations), violations)

        async def custom_default(scope, receive, send):
            resp = HTMLResponse("<main><h1>Custom default</h1></main>", status_code=404)
            await resp(scope, receive, send)

        with _restored_routes(api.app):
            api.app.router.default = custom_default
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any("forbidden app.router.default" in v for v in violations), violations)

    def test_non_default_fastapi_docs_url_is_refused(self):
        # Cures [P2] #2: custom `FastAPI(docs_url="/fictional-docs")` fails builtin allowlist.
        custom = FastAPI(docs_url="/fictional-docs")
        custom.router.routes.extend(campus_routes())
        with TestClient(custom, base_url="http://example.edu") as client:
            resp = client.get("/fictional-docs")
            self.assertEqual(resp.status_code, 200)
            self.assertTrue(is_html(resp.headers["content-type"]))
        _, violations = html_route_inventory(custom)
        self.assertTrue(any("/fictional-docs" in v for v in violations), violations)

    def test_undeclared_non_machine_route_outside_api_prefix_is_refused(self):
        path = "/fictional-member/untyped-page"
        scratch = FastAPI()

        @scratch.get(path)
        def untyped():
            return {"note": "not an api prefix"}

        with _restored_routes(api.app):
            _insert_before_catchall(api.app, scratch.router.routes[-1])
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any(f"unclassified non-machine route GET {path}" in v for v in violations), violations)

    def test_host_route_is_refused_even_when_colliding_with_enrolled_path(self):
        sub = FastAPI()

        @sub.get("/ask", response_class=HTMLResponse)
        def host_ask():
            return "<main><h1>Host colliding ask</h1></main>"

        with _restored_routes(api.app):
            api.app.router.routes.insert(0, Host("alt.example.edu", app=sub, name="fictional-host"))
            with TestClient(api.app, base_url="http://alt.example.edu") as client:
                resp = client.get("/ask")
                self.assertEqual(resp.status_code, 200)
                self.assertIn("Host colliding ask", resp.text)
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any("forbidden Host route" in v for v in violations), violations)

    def test_repeated_mount_of_same_sub_app_is_refused(self):
        sub = FastAPI()

        @sub.get("/page", response_class=HTMLResponse)
        def sub_page():
            return "<main><h1>Repeated mounted page</h1></main>"

        with _restored_routes(api.app):
            _insert_before_catchall(api.app, Mount("/ask", app=sub, name="fictional-mount-first"))
            _insert_before_catchall(api.app, Mount("/west", app=sub, name="fictional-mount-second"))
            with TestClient(api.app, base_url="http://example.edu") as client:
                resp = client.get("/west/page")
                self.assertEqual(resp.status_code, 200)
                self.assertIn("Repeated mounted page", resp.text)
            _, violations = html_route_inventory(api.app)
        self.assertGreaterEqual(sum("forbidden Mount" in v for v in violations), 2, violations)

    def test_wrapped_asgi_middleware_mount_is_refused(self):
        async def wrapped_asgi(scope, receive, send):
            body = b"<!doctype html><main><h1>Wrapped ASGI page</h1></main>"
            await send({
                "type": "http.response.start",
                "status": 200,
                "headers": [(b"content-type", b"text/html; charset=utf-8")],
            })
            await send({"type": "http.response.body", "body": body})

        for mount_path in ("/ask", "/assets"):
            with self.subTest(mount_path=mount_path), _restored_routes(api.app):
                api.app.router.routes.insert(0, Mount(mount_path, app=wrapped_asgi, name="console-assets"))
                with TestClient(api.app, base_url="http://example.edu") as client:
                    resp = client.get(f"{mount_path}/hidden")
                    self.assertEqual(resp.status_code, 200)
                    self.assertIn("Wrapped ASGI page", resp.text)
                _, violations = html_route_inventory(api.app)
                self.assertTrue(any("forbidden Mount" in v for v in violations), violations)

    def test_duplicate_assets_mount_and_unpaired_mount_are_refused(self):
        extra_dir = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        with _restored_routes(api.app):
            _insert_before_catchall(
                api.app,
                Mount(ASSETS_MOUNT_PATH, app=StaticFiles(directory=extra_dir), name=ASSETS_MOUNT_NAME),
            )
            _, violations = html_route_inventory(api.app)
        if self.expected_console_built:
            self.assertTrue(any("duplicate console-assets Mount" in v for v in violations), violations)
        else:
            self.assertTrue(any("console mount mismatch" in v for v in violations), violations)

    def test_raw_starlette_route_and_unknown_base_route_subclass_are_refused(self):
        def raw_page(request):
            return HTMLResponse("<main><h1>Raw Starlette route</h1></main>")

        class CustomUnknownRoute(BaseRoute):
            def matches(self, scope):
                return super().matches(scope)

        with _restored_routes(api.app):
            _insert_before_catchall(api.app, Route("/fictional-raw", endpoint=raw_page, methods=["GET"]))
            with TestClient(api.app, base_url="http://example.edu") as client:
                resp = client.get("/fictional-raw")
                self.assertEqual(resp.status_code, 200)
                self.assertIn("Raw Starlette route", resp.text)
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any("forbidden raw Starlette Route" in v for v in violations), violations)

        with _restored_routes(api.app):
            _insert_before_catchall(api.app, CustomUnknownRoute())
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any("forbidden unknown BaseRoute subclass CustomUnknownRoute" in v for v in violations), violations)

    def test_removed_enrolled_html_route_is_reported(self):
        with _restored_routes(api.app):
            api.app.router.routes[:] = [
                r for r in api.app.router.routes
                if not (getattr(r, "path", None) == "/n/{token}" and "GET" in (getattr(r, "methods", None) or ()))
            ]
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any("missing enrolled HTML route GET /n/{token}" in v for v in violations), violations)

    def test_debug_and_middleware_stack_and_router_middleware_stack_are_refused(self):
        # Cures R2 [P1] #1: app.debug=True, app.middleware_stack replacement/debug=True,
        # and app.router.middleware_stack replacement.

        # 0. A freshly built allowlisted middleware_stack must pass cleanly (zero false positives).
        with _restored_routes(api.app):
            api.app.middleware_stack = api.app.build_middleware_stack()
            _, violations = html_route_inventory(api.app)
        self.assertEqual(violations, [], violations)

        # 1. `app.debug = True` enables Starlette's ServerErrorMiddleware(debug=True).
        with _restored_routes(api.app):
            api.app.debug = True
            api.app.middleware_stack = api.app.build_middleware_stack()
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any("forbidden app.debug=True" in v for v in violations), violations)
        self.assertTrue(any("ServerErrorMiddleware(debug=True)" in v for v in violations), violations)

        # 2. Pre-built ServerErrorMiddleware(debug=True) while app.debug=False still fails closed.
        with _restored_routes(api.app):
            api.app.debug = True
            api.app.middleware_stack = api.app.build_middleware_stack()
            api.app.debug = False
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any("ServerErrorMiddleware(debug=True)" in v for v in violations), violations)

        # 3. Direct wrapping/replacement of `app.middleware_stack` serving live 200 text/html.
        with _restored_routes(api.app):
            inner = api.app.build_middleware_stack()

            async def wrapped_stack(scope, receive, send):
                if scope.get("type") == "http" and scope.get("path") == "/fictional-stack-wrap":
                    resp = HTMLResponse("<main><h1>Wrapped stack</h1></main>")
                    await resp(scope, receive, send)
                    return
                await inner(scope, receive, send)

            api.app.middleware_stack = wrapped_stack
            with TestClient(api.app, base_url="http://example.edu") as client:
                resp = client.get("/fictional-stack-wrap")
                self.assertEqual(resp.status_code, 200)
                self.assertTrue(is_html(resp.headers["content-type"]))
                self.assertIn("Wrapped stack", resp.text)
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any("forbidden app.middleware_stack" in v for v in violations), violations)

        # 4. Direct replacement of `app.router.middleware_stack` serving live 200 text/html.
        with _restored_routes(api.app):
            orig_router_mw = api.app.router.middleware_stack

            async def wrapped_router_mw(scope, receive, send):
                if scope.get("type") == "http" and scope.get("path") == "/fictional-router-mw":
                    resp = HTMLResponse("<main><h1>Wrapped router stack</h1></main>")
                    await resp(scope, receive, send)
                    return
                await orig_router_mw(scope, receive, send)

            api.app.router.middleware_stack = wrapped_router_mw
            api.app.middleware_stack = None
            with TestClient(api.app, base_url="http://example.edu") as client:
                resp = client.get("/fictional-router-mw")
                self.assertEqual(resp.status_code, 200)
                self.assertTrue(is_html(resp.headers["content-type"]))
                self.assertIn("Wrapped router stack", resp.text)
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any("forbidden app.router.middleware_stack" in v for v in violations), violations)

    def test_api_endpoint_html_patterns_and_uninspectable_source_are_refused(self):
        # Cures R2 [P1] #2: FileResponse, positional media_type, headers content-type,
        # local import aliases, closure helpers, callable objects, unreadable source,
        # custom Response subclasses, and PEP 695 TypeAliasType.
        tmp_dir = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        html_file = tmp_dir / "fictional.html"
        html_file.write_text("<!doctype html><main><h1>File HTML</h1></main>", encoding="utf-8")
        bin_file = tmp_dir / "fictional.bin"
        bin_file.write_bytes(b"binary-fixture")

        # 0. Pinned non-HTML FileResponse on `/api/` stays clean (no false positive).
        scratch_ok = FastAPI()

        @scratch_ok.get("/api/fictional-pinned-file")
        def pinned_file():
            return FileResponse(bin_file, media_type="application/octet-stream")

        with _restored_routes(api.app):
            _insert_before_catchall(api.app, scratch_ok.router.routes[-1])
            _, violations = html_route_inventory(api.app)
        self.assertEqual(violations, [], violations)

        # 1. Unpinned FileResponse serving live 200 text/html.
        scratch_file = FastAPI()

        @scratch_file.get("/api/fictional-file-html")
        def unpinned_file():
            return FileResponse(html_file)

        # 2. Positional media_type on Response (4th positional) and StreamingResponse (4th & 3rd subclass).
        scratch_pos = FastAPI()

        @scratch_pos.get("/api/fictional-pos-response")
        def pos_response():
            return Response("<main><h1>Positional Response</h1></main>", 200, None, "text/html")

        @scratch_pos.get("/api/fictional-pos-stream")
        def pos_stream():
            return StreamingResponse(iter([b"<main><h1>Positional Stream</h1></main>"]), 200, None, "text/html")

        class ThreeArgStream(StreamingResponse):
            def __init__(self, content, status_code=200, media_type=None):
                super().__init__(content, status_code=status_code, media_type=media_type)

        @scratch_pos.get("/api/fictional-pos-stream-3arg")
        def pos_stream_3arg():
            return ThreeArgStream(iter([b"<main><h1>3-Arg Stream</h1></main>"]), 200, "text/html")

        # 3. `headers={"Content-Type": "text/html; charset=utf-8"}` dict literal.
        scratch_hdr = FastAPI()

        @scratch_hdr.get("/api/fictional-header-html")
        def header_html():
            return Response(
                "<main><h1>Header HTML</h1></main>",
                headers={"Content-Type": "text/html; charset=utf-8"},
            )

        # 4. Local import alias (`from fastapi.responses import HTMLResponse as Page`) + closure helper.
        scratch_local = FastAPI()

        @scratch_local.get("/api/fictional-local-import")
        def local_import_html():
            from fastapi.responses import HTMLResponse as Page
            return Page("<main><h1>Local Import HTML</h1></main>")

        def _make_closure_endpoint():
            def _hidden_helper():
                return HTMLResponse("<main><h1>Closure Helper HTML</h1></main>")

            def _closure_ep():
                return _hidden_helper()

            return _closure_ep

        scratch_local.add_api_route("/api/fictional-closure-helper", _make_closure_endpoint(), methods=["GET"])

        # 5. Callable object endpoint (`__call__` returns HTMLResponse).
        class CallableHtmlEndpoint:
            def __call__(self):
                return HTMLResponse("<main><h1>Callable Object HTML</h1></main>")

        scratch_callable = FastAPI()
        scratch_callable.add_api_route("/api/fictional-callable-obj", CallableHtmlEndpoint(), methods=["GET"])

        # 6. Custom broad/HTML Response subclass + PEP 695 TypeAliasType annotation delegating to helper.
        def _opaque_machine_helper():
            return {"ok": True}

        scratch_ann = FastAPI()

        @scratch_ann.get("/api/fictional-custom-subclass-ann")
        def custom_subclass_ann() -> _FictionalXhtmlResponse:
            return _opaque_machine_helper()  # type: ignore[return-value]

        @scratch_ann.get("/api/fictional-type-alias-ann", response_model=None)
        def type_alias_ann() -> _FictionalXhtmlAlias:
            return _opaque_machine_helper()  # type: ignore[return-value]

        def type_alias_direct_ann():
            return _opaque_machine_helper()

        type_alias_direct_ann.__annotations__["return"] = _FictionalXhtmlAlias
        scratch_ann.add_api_route(
            "/api/fictional-type-alias-direct-ann",
            type_alias_direct_ann,
            methods=["GET"],
            response_model=None,
        )

        cases = [
            ("unpinned_file", "/api/fictional-file-html", scratch_file.router.routes[-1], True),
            ("pos_response", "/api/fictional-pos-response", scratch_pos.router.routes[-3], True),
            ("pos_stream", "/api/fictional-pos-stream", scratch_pos.router.routes[-2], True),
            ("pos_stream_3arg", "/api/fictional-pos-stream-3arg", scratch_pos.router.routes[-1], True),
            ("header_html", "/api/fictional-header-html", scratch_hdr.router.routes[-1], True),
            ("local_import", "/api/fictional-local-import", scratch_local.router.routes[-2], True),
            ("closure_helper", "/api/fictional-closure-helper", scratch_local.router.routes[-1], True),
            ("callable_obj", "/api/fictional-callable-obj", scratch_callable.router.routes[-1], True),
            ("custom_subclass_ann", "/api/fictional-custom-subclass-ann", scratch_ann.router.routes[-3], False),
            ("type_alias_ann", "/api/fictional-type-alias-ann", scratch_ann.router.routes[-2], False),
            ("type_alias_direct_ann", "/api/fictional-type-alias-direct-ann", scratch_ann.router.routes[-1], False),
        ]
        for label, path, route, check_live_html in cases:
            with self.subTest(pattern=label), _restored_routes(api.app):
                _insert_before_catchall(api.app, route)
                if check_live_html:
                    with TestClient(api.app, base_url="http://example.edu") as client:
                        resp = client.get(path)
                        self.assertEqual(resp.status_code, 200)
                        self.assertTrue(is_html(resp.headers["content-type"]), resp.headers.get("content-type"))
                _, violations = html_route_inventory(api.app)
                self.assertTrue(any(f"unlisted declared HTML route GET {path}" in v for v in violations), violations)

        # 7. Uninspectable dynamically-compiled `/api/` endpoint fails closed.
        ns: dict[str, object] = {}
        exec("def dynamic_api_endpoint():\n    return {'ok': True}\n", ns)
        scratch_dyn = FastAPI()
        scratch_dyn.add_api_route("/api/fictional-dynamic-unreadable", ns["dynamic_api_endpoint"], methods=["GET"])
        with _restored_routes(api.app):
            _insert_before_catchall(api.app, scratch_dyn.router.routes[-1])
            _, violations = html_route_inventory(api.app)
        self.assertTrue(
            any("uninspectable endpoint source for GET /api/fictional-dynamic-unreadable" in v for v in violations),
            violations,
        )

    def test_parameterized_machine_route_shadowing_enrolled_html_route_is_refused(self):
        # Cures R2 [P2] #1: parameterized `/api/{target}` ahead of `POST /api/reports`
        # (and typed `/ask/{item_id:int}` ahead of `GET /ask/{token}`) fail closed.
        scratch_api = FastAPI()

        @scratch_api.post("/api/{target}")
        def shadow_api_target(target: str):
            return {"shadowed": target}

        with _restored_routes(api.app):
            api.app.router.routes.insert(0, scratch_api.router.routes[-1])
            with TestClient(api.app, base_url="http://example.edu") as client:
                resp = client.post("/api/reports")
                self.assertEqual(resp.status_code, 200)
                self.assertEqual(resp.json(), {"shadowed": "reports"})
            _, violations = html_route_inventory(api.app)
        self.assertTrue(
            any("route POST /api/{target} shadows enrolled HTML route POST /api/reports" in v for v in violations),
            violations,
        )

        scratch_int = FastAPI()

        @scratch_int.get("/ask/{item_id:int}")
        def shadow_ask_int(item_id: int):
            return {"shadowed": item_id}

        with _restored_routes(api.app):
            api.app.router.routes.insert(0, scratch_int.router.routes[-1])
            _, violations = html_route_inventory(api.app)
        self.assertTrue(
            any("route GET /ask/{item_id:int} shadows enrolled HTML route GET /ask/{token}" in v for v in violations),
            violations,
        )

    def test_prefixed_mount_violation_reconstructs_full_mounted_path(self):
        # Cures R2 [P2] #2: prefixed Mount violations reconstruct `/fictional-member/docs`.
        sub = FastAPI()

        @sub.get("/index", response_class=HTMLResponse)
        def sub_index():
            return "<main><h1>Mounted Docs</h1></main>"

        # Case A: APIRouter(prefix="/fictional-member") carrying Mount("/docs", ...).
        with _restored_routes(api.app):
            router_a = APIRouter(prefix="/fictional-member")
            router_a.routes.append(Mount("/docs", app=sub, name="fictional-docs-a"))
            scratch_a = FastAPI()
            scratch_a.include_router(router_a)
            _insert_before_catchall(api.app, scratch_a.router.routes[-1])
            _, violations = html_route_inventory(api.app)
        self.assertTrue(
            any("forbidden Mount at '/fictional-member/docs'" in v for v in violations),
            violations,
        )

        # Case B: include_router(router, prefix="/fictional-member") carrying Mount("/docs", ...).
        with _restored_routes(api.app):
            router_b = APIRouter()
            router_b.routes.append(Mount("/docs", app=sub, name="fictional-docs-b"))
            scratch_b = FastAPI()
            scratch_b.include_router(router_b, prefix="/fictional-member")
            _insert_before_catchall(api.app, scratch_b.router.routes[-1])
            _, violations = html_route_inventory(api.app)
        self.assertTrue(
            any("forbidden Mount at '/fictional-member/docs'" in v for v in violations),
            violations,
        )


class LiveCheckoutRouteCensus(unittest.TestCase):
    def test_live_app_route_census_passes_in_current_checkout_state(self):
        observed, violations = html_route_inventory(api.app)
        self.assertEqual(violations, [], f"unexpected census violations: {violations}")
        self.assertEqual(observed, ENROLLED_HTML_ROUTES)


class UnbuiltConsoleRouteCensus(_RouteCensusContractMixin, unittest.TestCase):
    expected_console_built = False

    @classmethod
    def setUpClass(cls):
        cls._saved_routes = list(api.app.router.routes)
        cls._saved_schema = api.app.openapi_schema
        api.app.router.routes[:] = _strip_console_routes(cls._saved_routes)
        api.app.openapi_schema = None

    @classmethod
    def tearDownClass(cls):
        api.app.router.routes[:] = cls._saved_routes
        api.app.openapi_schema = cls._saved_schema


class BuiltConsoleRouteCensus(_RouteCensusContractMixin, unittest.TestCase):
    """Mirrors `test_health_seam.py` by mounting a fictional `web/dist` build onto the real app."""

    expected_console_built = True

    @classmethod
    def setUpClass(cls):
        cls._saved_routes = list(api.app.router.routes)
        cls._saved_schema = api.app.openapi_schema
        cls.dist = pathlib.Path(tempfile.mkdtemp(prefix="spine-census-console-dist-"))
        (cls.dist / "assets").mkdir()
        (cls.dist / "assets" / "fictional.js").write_text("// console-asset-fixture\n", encoding="utf-8")
        (cls.dist / "index.html").write_text(FIXTURE_SPA_INDEX, encoding="utf-8")
        api.app.router.routes[:] = _strip_console_routes(cls._saved_routes)
        api.mount_console(api.app, cls.dist)
        api.app.openapi_schema = None

    @classmethod
    def tearDownClass(cls):
        api.app.router.routes[:] = cls._saved_routes
        api.app.openapi_schema = cls._saved_schema
        shutil.rmtree(cls.dist, ignore_errors=True)
        cls.dist = None


if __name__ == "__main__":
    unittest.main()
