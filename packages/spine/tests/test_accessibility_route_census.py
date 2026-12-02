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
     - endpoint return annotations (`-> HTMLResponse`, unpinned or broad/HTML
       `Response` subclasses, and PEP 695 `typing.TypeAliasType`), and
     - endpoint and `Depends(...)` AST bodies (tracing local imports,
       `__closure__` cells, `inspect.unwrap` / bound `self` / callable
       `__call__`, `functools.partial`, first-party `packages.*` helpers,
       local `Response` subclasses, post-construction `media_type` /
       `headers` / `init_headers` mutations, fail-closed `Response` /
       `StreamingResponse` / `FileResponse` `media_type` and `headers`),
       failing closed whenever an `/api/` endpoint's or dependency's source
       cannot be inspected.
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
     - `app.build_middleware_stack` and `app.middleware_stack`: unmodified
       `FastAPI`/`Starlette` `build_middleware_stack` (audited even while
       `middleware_stack` is `None`), plus (when built) the exact middleware
       chain from allowlisted `user_middleware` / `exception_handlers` with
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
import dataclasses
import enum
import functools
import importlib
import importlib.util
import inspect
import os
import pathlib
import re
import shutil
import sys
import tempfile
import textwrap
import types
import typing
import unittest
from collections.abc import AsyncGenerator, AsyncIterator, Coroutine, Generator, Iterator, Mapping
from contextlib import asynccontextmanager, contextmanager
from dataclasses import dataclass, field
from urllib.parse import unquote

try:
    import annotationlib as _annotationlib
except ImportError:
    _annotationlib = None

from fastapi import APIRouter, Depends, FastAPI, HTTPException
from fastapi.datastructures import DefaultPlaceholder
from fastapi.middleware.asyncexitstack import AsyncExitStackMiddleware
from fastapi.openapi.utils import get_openapi
from fastapi.params import Depends as DependsParam
from fastapi.responses import (
    FileResponse,
    HTMLResponse,
    JSONResponse,
    PlainTextResponse,
    RedirectResponse,
    Response,
    StreamingResponse,
)
from fastapi.routing import (
    APIRoute,
    RouteContext,
    _DefaultLifespan as FastAPIDefaultLifespan,
    iter_route_contexts,
)
from fastapi.staticfiles import StaticFiles
from fastapi.testclient import TestClient
from starlette.applications import Starlette
from starlette.datastructures import Headers, MutableHeaders
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.errors import ServerErrorMiddleware
from starlette.middleware.exceptions import ExceptionMiddleware
from starlette.routing import (
    BaseRoute,
    Host,
    Match,
    Mount,
    Route,
    Router,
    _DefaultLifespan as StarletteDefaultLifespan,
)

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


_ALLOWED_BUILTIN_RESPONSE_CLASSES: frozenset[type[Response]] = frozenset({
    Response,
    JSONResponse,
    RedirectResponse,
    StreamingResponse,
    FileResponse,
})

_UNPINNED_RESPONSE_VALUE_CLASSES: frozenset[type[Response]] = frozenset({
    Response,
    StreamingResponse,
    FileResponse,
})

_ALLOWED_BUILTIN_HTTP_EXCEPTION_CLASSES: frozenset[type[StarletteHTTPException]] = frozenset({
    HTTPException,
    StarletteHTTPException,
})


def _runtime_instance_implies_html(obj: object) -> bool:
    """Return True if a pre-constructed runtime Response or HTTPException instance can emit HTML/broad media."""
    if isinstance(obj, Response):
        if type(obj) not in _ALLOWED_BUILTIN_RESPONSE_CLASSES:
            return True
        media_type = getattr(obj, "media_type", None)
        if _is_broad_or_html_media(media_type):
            return True
        if type(obj) is FileResponse and not (isinstance(media_type, str) and media_type.strip()):
            return True
        if type(obj) in (Response, StreamingResponse) and not (isinstance(media_type, str) and media_type.strip()):
            if type(obj) is StreamingResponse or bool(getattr(obj, "body", None)):
                return True
        raw_hdrs = getattr(obj, "raw_headers", None)
        if raw_hdrs is not None and _runtime_headers_imply_html(raw_hdrs):
            return True
        hdrs = getattr(obj, "headers", None)
        if hdrs is not None and _runtime_headers_imply_html(hdrs):
            return True
        return False
    if isinstance(obj, StarletteHTTPException):
        if type(obj) not in _ALLOWED_BUILTIN_HTTP_EXCEPTION_CLASSES:
            return True
        hdrs = getattr(obj, "headers", None)
        if hdrs is not None and _runtime_headers_imply_html(hdrs):
            return True
        return False
    return False


def _partial_bindings_imply_html(p_args: tuple[object, ...], p_kw: dict[str, object]) -> bool:
    """Return True if any bound `functools.partial` positional/keyword argument is an HTML-capable Response/HTTPException."""
    for val in (*p_args, *p_kw.values()):
        if (
            (isinstance(val, type) and issubclass(val, HTMLResponse))
            or _response_class_is_html_capable(val)
            or (
                isinstance(val, type)
                and issubclass(val, StarletteHTTPException)
                and val not in _ALLOWED_BUILTIN_HTTP_EXCEPTION_CLASSES
            )
            or _runtime_instance_implies_html(val)
        ):
            return True
    return False


def _response_class_is_html_capable(response_cls: object) -> bool:
    if not isinstance(response_cls, type) or not issubclass(response_cls, Response):
        return False
    # Fail closed on any custom Response/JSONResponse subclass (e.g. overriding
    # __init__, init_headers, or __call__); live api.app uses only exact built-ins.
    if response_cls not in _ALLOWED_BUILTIN_RESPONSE_CLASSES:
        return True
    if response_cls is RedirectResponse:
        return False
    media_type = getattr(response_cls, "media_type", None)
    if _is_broad_or_html_media(media_type):
        return True
    if not (isinstance(media_type, str) and media_type.strip()):
        return True
    return False


def _live_declares_html(route_ctx, schema: dict) -> bool:
    response_cls = getattr(route_ctx, "response_class", None)
    if isinstance(response_cls, DefaultPlaceholder):
        response_cls = response_cls.value
    if response_cls is not None and (
        not isinstance(response_cls, type)
        or _response_class_is_html_capable(response_cls)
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


_HTML_ANN_STR_RE = re.compile(
    r"\b(?:HTMLResponse|PlainTextResponse|Response|StreamingResponse|FileResponse)\b"
)


def _safe_signature(target: object) -> inspect.Signature | None:
    """Inspect `target`'s signature without raising `NameError` under PEP 649 forward refs."""
    try:
        if _annotationlib is not None:
            return inspect.signature(target, annotation_format=_annotationlib.Format.FORWARDREF)
        return inspect.signature(target)
    except (TypeError, ValueError, NameError):
        return None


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
    if isinstance(annotation, typing.ForwardRef):
        return _type_contains_html_response(annotation.__forward_arg__, seen=seen)
    if isinstance(annotation, str):
        return bool(_HTML_ANN_STR_RE.search(annotation))
    if isinstance(annotation, type):
        return _response_class_is_html_capable(annotation)
    origin = typing.get_origin(annotation)
    if origin is not None:
        if _type_contains_html_response(origin, seen=seen):
            return True
        return any(_type_contains_html_response(arg, seen=seen) for arg in typing.get_args(annotation))
    return False


def _resolve_return_annotation_against_globals(
    ret_ann: object,
    target: object,
    *,
    seen: set[int] | None = None,
) -> bool:
    """Evaluate/resolve a return annotation in isolation against `target`'s globals/closure."""
    if ret_ann is None or ret_ann is inspect.Parameter.empty:
        return False
    if _type_contains_html_response(ret_ann):
        return True
    if seen is None:
        seen = set()
    ann_id = id(ret_ann)
    if ann_id in seen:
        return False
    seen.add(ann_id)
    ns: dict[str, object] = dict(getattr(target, "__globals__", None) or {})
    code = getattr(target, "__code__", None)
    closure = getattr(target, "__closure__", None)
    if code is not None and closure is not None:
        for var_name, cell in zip(code.co_freevars, closure):
            try:
                ns[var_name] = cell.cell_contents
            except ValueError:
                pass
    if isinstance(ret_ann, typing.ForwardRef):
        return _resolve_return_annotation_against_globals(ret_ann.__forward_arg__, target, seen=seen)
    if isinstance(ret_ann, str):
        try:
            evaluated = eval(ret_ann, ns, ns)  # noqa: S307 — trusted local annotation namespace only
            if _type_contains_html_response(evaluated):
                return True
        except Exception:  # noqa: BLE001
            # Partial resolution when return annotation mixes an in-scope alias with a TYPE_CHECKING name.
            try:
                expr_tree = ast.parse(ret_ann, mode="eval")
            except SyntaxError:
                expr_tree = None
            if expr_tree is not None:
                for sub in ast.walk(expr_tree):
                    if isinstance(sub, (ast.Name, ast.Attribute)):
                        sym = _resolve_ast_target(sub, ns)
                        if sym is not None and _type_contains_html_response(sym):
                            return True
        return False
    origin = typing.get_origin(ret_ann)
    if origin is not None:
        if _resolve_return_annotation_against_globals(origin, target, seen=seen):
            return True
        return any(
            _resolve_return_annotation_against_globals(arg, target, seen=seen)
            for arg in typing.get_args(ret_ann)
        )
    return False


def _raw_annotations(target: object) -> dict[str, object] | None:
    """Read raw annotations safely on Python 3.12 and 3.14 (PEP 649) without raising on forward refs."""
    if _annotationlib is not None:
        try:
            ann = _annotationlib.get_annotations(target, format=_annotationlib.Format.FORWARDREF)
            if isinstance(ann, dict):
                return ann
        except Exception:  # noqa: BLE001
            pass
    try:
        ann = inspect.get_annotations(target)
        if isinstance(ann, dict):
            return ann
    except Exception:  # noqa: BLE001
        pass
    ann = getattr(target, "__annotations__", None)
    return ann if isinstance(ann, dict) else None


def _annotation_needs_eval(annotation: object, *, seen: set[int] | None = None) -> bool:
    """Return True if `annotation` contains an unevaluated string or ForwardRef."""
    if annotation is None or annotation is inspect.Parameter.empty:
        return False
    if isinstance(annotation, (str, typing.ForwardRef)):
        return True
    if seen is None:
        seen = set()
    ann_id = id(annotation)
    if ann_id in seen:
        return False
    seen.add(ann_id)
    type_alias_type = getattr(typing, "TypeAliasType", None)
    if type_alias_type is not None and isinstance(annotation, type_alias_type):
        return _annotation_needs_eval(annotation.__value__, seen=seen)
    origin = typing.get_origin(annotation)
    if origin is not None:
        if _annotation_needs_eval(origin, seen=seen):
            return True
        return any(_annotation_needs_eval(arg, seen=seen) for arg in typing.get_args(annotation))
    return False


def _endpoint_annotation_declares_html(endpoint, *, memo: dict[int, bool] | None = None) -> bool:
    if endpoint is None:
        return False
    ep_id = id(endpoint)
    if memo is not None and ep_id in memo:
        return memo[ep_id]
    targets = [endpoint]
    for layer, _ in _iter_callable_layers(endpoint):
        if all(layer is not existing for existing in targets):
            targets.append(layer)
    if (
        not inspect.isfunction(endpoint)
        and not inspect.ismethod(endpoint)
        and not isinstance(endpoint, type)
        and callable(endpoint)
    ):
        call_method = getattr(type(endpoint), "__call__", None)
        if call_method is not None and all(call_method is not existing for existing in targets):
            targets.append(call_method)
    result = False
    for target in targets:
        if inspect.isfunction(target) or inspect.ismethod(target):
            fn_obj = target.__func__ if inspect.ismethod(target) else target
            ann = _raw_annotations(fn_obj)
            if ann is not None:
                if "return" not in ann:
                    continue
                ret_ann = ann["return"]
                if _type_contains_html_response(ret_ann):
                    result = True
                    break
                if _annotation_needs_eval(ret_ann):
                    try:
                        hints = typing.get_type_hints(fn_obj)
                        if _type_contains_html_response(hints.get("return")):
                            result = True
                            break
                    except Exception:  # noqa: BLE001
                        if _resolve_return_annotation_against_globals(ret_ann, fn_obj):
                            result = True
                            break
                continue
        sig = _safe_signature(target)
        if sig is not None and _type_contains_html_response(sig.return_annotation):
            result = True
            break
        try:
            hints = typing.get_type_hints(target)
            if _type_contains_html_response(hints.get("return")):
                result = True
                break
        except Exception:  # noqa: BLE001
            if sig is not None and _resolve_return_annotation_against_globals(sig.return_annotation, target):
                result = True
                break
    if memo is not None:
        memo[ep_id] = result
    return result


_MISSING = object()


def _resolve_ast_target(
    node: ast.AST,
    env: dict,
    *,
    attr_log: list[tuple[object, str, object]] | None = None,
):
    if isinstance(node, ast.Name):
        return env.get(node.id)
    if isinstance(node, ast.Attribute):
        base = _resolve_ast_target(node.value, env, attr_log=attr_log)
        if base is not None:
            val = getattr(base, node.attr, _MISSING)
            if attr_log is not None:
                attr_log.append((base, node.attr, val))
            return None if val is _MISSING else val
    return None


_HEADER_MUTATION_METHODS: frozenset[str] = frozenset({
    "append",
    "setdefault",
    "update",
    "extend",
    "insert",
    "pop",
    "popitem",
    "clear",
    "remove",
    "__setitem__",
    "__delitem__",
    "__ior__",
    "__iadd__",
})
_CONTAINER_MUTATION_METHODS: frozenset[str] = _HEADER_MUTATION_METHODS
_STATIC_RESPONSE_MUTATION_ATTRS: frozenset[str] = frozenset({
    "media_type",
    "headers",
    "raw_headers",
    "body",
    "body_iterator",
})
_DYNAMIC_RESPONSE_MUTATION_ATTRS: frozenset[str] = _STATIC_RESPONSE_MUTATION_ATTRS | frozenset({
    "raw",
    "_list",
})
_RESPONSE_CLASS_NAMES_HTML_CAPABLE: frozenset[str] = frozenset({
    "HTMLResponse",
    "PlainTextResponse",
    "Response",
    "StreamingResponse",
    "FileResponse",
})
_RESPONSE_CLASS_NAMES_ALL: frozenset[str] = _RESPONSE_CLASS_NAMES_HTML_CAPABLE | frozenset({
    "JSONResponse",
    "RedirectResponse",
})


def _unwrap_runtime_partial(obj: functools.partial) -> tuple[object, tuple[object, ...], dict[str, object]]:
    """Collapse nested `functools.partial` objects into `(base_func, args, keywords)`."""
    chain: list[functools.partial] = []
    cur: object = obj
    seen: set[int] = set()
    while isinstance(cur, functools.partial) and id(cur) not in seen:
        seen.add(id(cur))
        chain.append(cur)
        cur = cur.func
    args: list[object] = []
    keywords: dict[str, object] = {}
    for part in reversed(chain):
        args.extend(part.args)
        keywords.update(part.keywords)
    return cur, tuple(args), keywords


def _iter_callable_layers(fn: object) -> list[tuple[object, object | None]]:
    """Walk EVERY decorator/wrapper layer along `__wrapped__`, unwrapping partials, bound methods, and `__call__`."""
    layers: list[tuple[object, object | None]] = []
    pending: list[tuple[object, object | None]] = [(fn, None)]
    seen: set[tuple[int, int]] = set()
    while pending:
        cur, bound_self = pending.pop()
        while cur is not None:
            state_key = (id(cur), id(bound_self) if bound_self is not None else 0)
            if state_key in seen:
                break
            seen.add(state_key)
            if isinstance(cur, functools.partial):
                cur = cur.func
                continue
            if inspect.ismethod(cur):
                if bound_self is None:
                    bound_self = cur.__self__
                cur = cur.__func__
                continue
            if (
                not inspect.isfunction(cur)
                and not inspect.ismethod(cur)
                and not inspect.isbuiltin(cur)
                and not isinstance(cur, type)
                and callable(cur)
            ):
                inst_wrapped = getattr(cur, "__wrapped__", None)
                if inst_wrapped is not None and inst_wrapped is not cur:
                    pending.append((inst_wrapped, None))
                call_fn = getattr(type(cur), "__call__", None)
                if call_fn is not None and call_fn is not object.__call__:
                    if bound_self is None:
                        bound_self = cur
                    cur = call_fn
                    continue
            layers.append((cur, bound_self))
            next_wrapped = getattr(cur, "__wrapped__", None)
            if next_wrapped is not None and next_wrapped is not cur:
                cur = next_wrapped
                bound_self = None
                continue
            break
    return layers


def _unwrap_inspectable_callable_with_self(fn: object) -> tuple[object, object | None]:
    """Return the innermost unwrapped `(target, bound_self)` for module/closure attribution."""
    layers = _iter_callable_layers(fn)
    if layers:
        return layers[-1]
    return fn, None


def _unwrap_inspectable_callable(fn: object) -> object:
    """Unwrap functools.partial, bound methods, __wrapped__ decorators, and callable object __call__."""
    target, _ = _unwrap_inspectable_callable_with_self(fn)
    return target


@dataclass(frozen=True, slots=True)
class _ParsedCallableSyntax:
    """Immutable syntactic facts extracted ONCE per unique code object (no runtime globals/closures)."""

    tree: ast.AST
    all_param_names: tuple[str, ...]
    first_pos_param: str | None
    imports: tuple[ast.Import | ast.ImportFrom, ...]
    assign_counts: tuple[tuple[str, int], ...]
    mutated_names: frozenset[str]
    raw_assignments: tuple[tuple[str, ast.AST], ...]
    class_defs: tuple[ast.ClassDef, ...]
    header_alias_names: frozenset[str]
    has_static_header_mutation: bool
    name_and_attr_nodes: tuple[ast.Name | ast.Attribute, ...]
    call_nodes: tuple[ast.Call, ...]
    return_nodes: tuple[ast.Return, ...]
    yield_nodes: tuple[ast.Yield, ...]
    referenced_root_names: frozenset[str]
    has_attr_nodes: bool
    param_ann_node_ids: frozenset[int]
    return_ann_node_ids: frozenset[int]
    except_type_node_ids: frozenset[int]
    call_func_node_ids: frozenset[int]


def _build_callable_syntax(tree: ast.AST) -> _ParsedCallableSyntax:
    all_param_names: list[str] = []
    first_pos_param: str | None = None
    if isinstance(tree, ast.Module) and tree.body and isinstance(tree.body[0], (ast.FunctionDef, ast.AsyncFunctionDef)):
        fn_args = tree.body[0].args
        all_param_names = [
            *(a.arg for a in fn_args.posonlyargs),
            *(a.arg for a in fn_args.args),
            *(a.arg for a in fn_args.kwonlyargs),
        ]
        if fn_args.vararg is not None:
            all_param_names.append(fn_args.vararg.arg)
        if fn_args.kwarg is not None:
            all_param_names.append(fn_args.kwarg.arg)
        pos_params = list(fn_args.posonlyargs) + list(fn_args.args)
        if pos_params:
            first_pos_param = pos_params[0].arg

    imports: list[ast.Import | ast.ImportFrom] = []
    assign_counts: dict[str, int] = {}
    mutated_names: set[str] = set()
    raw_assignments: list[tuple[str, ast.AST]] = []
    unpaired_unpacks: list[tuple[list[str], ast.AST]] = []
    class_defs: list[ast.ClassDef] = []
    name_and_attr_nodes: list[ast.Name | ast.Attribute] = []
    call_nodes: list[ast.Call] = []
    return_nodes: list[ast.Return] = []
    yield_nodes: list[ast.Yield] = []
    assign_stmt_nodes: list[ast.Assign | ast.AnnAssign | ast.AugAssign] = []
    delete_stmt_nodes: list[ast.Delete] = []
    referenced_root_names: set[str] = set()
    has_attr_nodes = False
    param_ann_node_ids: set[int] = set()
    return_ann_node_ids: set[int] = set()
    except_type_node_ids: set[int] = set()
    call_func_node_ids: set[int] = set()

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            fn_a = node.args
            for arg_node in (
                *fn_a.posonlyargs,
                *fn_a.args,
                *fn_a.kwonlyargs,
                *((fn_a.vararg,) if fn_a.vararg is not None else ()),
                *((fn_a.kwarg,) if fn_a.kwarg is not None else ()),
            ):
                if arg_node.annotation is not None:
                    for sub_ann in ast.walk(arg_node.annotation):
                        param_ann_node_ids.add(id(sub_ann))
            if node.returns is not None:
                for sub_ret in ast.walk(node.returns):
                    return_ann_node_ids.add(id(sub_ret))
            for dec in node.decorator_list:
                if isinstance(dec, ast.Call):
                    for kw in dec.keywords:
                        if kw.arg == "response_class":
                            for sub_rc in ast.walk(kw.value):
                                return_ann_node_ids.add(id(sub_rc))
        if isinstance(node, ast.Name):
            name_and_attr_nodes.append(node)
            referenced_root_names.add(node.id)
        elif isinstance(node, ast.Attribute):
            name_and_attr_nodes.append(node)
            has_attr_nodes = True
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            imports.append(node)
        elif isinstance(node, ast.Assign):
            assign_stmt_nodes.append(node)
            for lhs in node.targets:
                paired = list(_extract_assignment_pairs(lhs, node.value))
                paired_names = {p_name for p_name, _ in paired}
                raw_assignments.extend(paired)
                unpaired_names: list[str] = []
                for sub_tgt in _iter_target_nodes(lhs):
                    if isinstance(sub_tgt, ast.Name):
                        assign_counts[sub_tgt.id] = assign_counts.get(sub_tgt.id, 0) + 1
                        if sub_tgt.id not in paired_names:
                            mutated_names.add(sub_tgt.id)
                            unpaired_names.append(sub_tgt.id)
                    elif isinstance(sub_tgt, ast.Subscript) and isinstance(sub_tgt.value, ast.Name):
                        mutated_names.add(sub_tgt.value.id)
                if unpaired_names:
                    unpaired_unpacks.append((unpaired_names, node.value))
        elif isinstance(node, ast.AnnAssign):
            assign_stmt_nodes.append(node)
            if node.value is not None:
                if isinstance(node.target, ast.Name):
                    assign_counts[node.target.id] = assign_counts.get(node.target.id, 0) + 1
                    raw_assignments.append((node.target.id, node.value))
                elif isinstance(node.target, ast.Subscript) and isinstance(node.target.value, ast.Name):
                    mutated_names.add(node.target.value.id)
        elif isinstance(node, ast.AugAssign):
            assign_stmt_nodes.append(node)
            if isinstance(node.target, ast.Name):
                mutated_names.add(node.target.id)
            elif isinstance(node.target, ast.Subscript) and isinstance(node.target.value, ast.Name):
                mutated_names.add(node.target.value.id)
        elif isinstance(node, ast.NamedExpr):
            if isinstance(node.target, ast.Name):
                assign_counts[node.target.id] = assign_counts.get(node.target.id, 0) + 1
                raw_assignments.append((node.target.id, node.value))
                mutated_names.add(node.target.id)
        elif isinstance(node, (ast.For, ast.AsyncFor)):
            for sub_tgt in _iter_target_nodes(node.target):
                if isinstance(sub_tgt, ast.Name):
                    mutated_names.add(sub_tgt.id)
        elif isinstance(node, (ast.With, ast.AsyncWith)):
            for item in node.items:
                if item.optional_vars is not None:
                    for sub_tgt in _iter_target_nodes(item.optional_vars):
                        if isinstance(sub_tgt, ast.Name):
                            mutated_names.add(sub_tgt.id)
        elif isinstance(node, ast.ExceptHandler):
            if node.name:
                mutated_names.add(node.name)
            if node.type is not None:
                for sub_exc in ast.walk(node.type):
                    except_type_node_ids.add(id(sub_exc))
        elif isinstance(node, ast.Delete):
            delete_stmt_nodes.append(node)
            for tgt in node.targets:
                if isinstance(tgt, ast.Name):
                    mutated_names.add(tgt.id)
                elif isinstance(tgt, ast.Subscript) and isinstance(tgt.value, ast.Name):
                    mutated_names.add(tgt.value.id)
        elif isinstance(node, ast.Call):
            call_nodes.append(node)
            call_func_node_ids.add(id(node.func))
            if (
                isinstance(node.func, ast.Attribute)
                and node.func.attr in _CONTAINER_MUTATION_METHODS
                and isinstance(node.func.value, ast.Name)
            ):
                mutated_names.add(node.func.value.id)
        elif isinstance(node, ast.ClassDef):
            class_defs.append(node)
        elif isinstance(node, ast.Return):
            return_nodes.append(node)
        elif isinstance(node, ast.Yield):
            yield_nodes.append(node)

    header_alias_names: set[str] = set()
    changed = True
    while changed:
        changed = False
        for name, val_expr in raw_assignments:
            if name in header_alias_names:
                continue
            if _is_header_container_expr(val_expr, header_alias_names):
                header_alias_names.add(name)
                changed = True
        for names_group, rhs_expr in unpaired_unpacks:
            if _expr_contains_header_container(rhs_expr, header_alias_names):
                for name in names_group:
                    if name not in header_alias_names:
                        header_alias_names.add(name)
                        changed = True

    def _is_dunder_dict_expr(expr: ast.AST) -> bool:
        return isinstance(expr, ast.Attribute) and expr.attr == "__dict__"

    has_static_header_mutation = False
    for stmt in assign_stmt_nodes:
        if isinstance(stmt, ast.AugAssign) and (
            _is_header_container_expr(stmt.target, header_alias_names)
            or _is_dunder_dict_expr(stmt.target)
        ):
            has_static_header_mutation = True
            break
        targets = stmt.targets if isinstance(stmt, ast.Assign) else [stmt.target]
        for lhs in targets:
            for tgt in _iter_target_nodes(lhs):
                if isinstance(tgt, ast.Attribute):
                    if tgt.attr in _STATIC_RESPONSE_MUTATION_ATTRS:
                        has_static_header_mutation = True
                        break
                    if tgt.attr in {"raw", "_list"} and _is_header_container_expr(tgt.value, header_alias_names):
                        has_static_header_mutation = True
                        break
                if isinstance(tgt, ast.Subscript) and (
                    _is_header_container_expr(tgt.value, header_alias_names)
                    or _is_dunder_dict_expr(tgt.value)
                ):
                    has_static_header_mutation = True
                    break
            if has_static_header_mutation:
                break
        if has_static_header_mutation:
            break
    if not has_static_header_mutation:
        for del_stmt in delete_stmt_nodes:
            for del_lhs in del_stmt.targets:
                for tgt in _iter_target_nodes(del_lhs):
                    if isinstance(tgt, ast.Attribute):
                        if tgt.attr in _STATIC_RESPONSE_MUTATION_ATTRS:
                            has_static_header_mutation = True
                            break
                        if tgt.attr in {"raw", "_list"} and _is_header_container_expr(tgt.value, header_alias_names):
                            has_static_header_mutation = True
                            break
                    if isinstance(tgt, ast.Subscript) and (
                        _is_header_container_expr(tgt.value, header_alias_names)
                        or _is_dunder_dict_expr(tgt.value)
                    ):
                        has_static_header_mutation = True
                        break
                if has_static_header_mutation:
                    break
            if has_static_header_mutation:
                break
    if not has_static_header_mutation:
        for call in call_nodes:
            if isinstance(call.func, ast.Attribute):
                if call.func.attr == "init_headers":
                    has_static_header_mutation = True
                    break
                if call.func.attr in _HEADER_MUTATION_METHODS and (
                    _is_header_container_expr(call.func.value, header_alias_names)
                    or _is_dunder_dict_expr(call.func.value)
                ):
                    has_static_header_mutation = True
                    break

    return _ParsedCallableSyntax(
        tree=tree,
        all_param_names=tuple(all_param_names),
        first_pos_param=first_pos_param,
        imports=tuple(imports),
        assign_counts=tuple(assign_counts.items()),
        mutated_names=frozenset(mutated_names),
        raw_assignments=tuple(raw_assignments),
        class_defs=tuple(class_defs),
        header_alias_names=frozenset(header_alias_names),
        has_static_header_mutation=has_static_header_mutation,
        name_and_attr_nodes=tuple(name_and_attr_nodes),
        call_nodes=tuple(call_nodes),
        return_nodes=tuple(return_nodes),
        yield_nodes=tuple(yield_nodes),
        referenced_root_names=frozenset(referenced_root_names),
        has_attr_nodes=has_attr_nodes,
        param_ann_node_ids=frozenset(param_ann_node_ids),
        return_ann_node_ids=frozenset(return_ann_node_ids),
        except_type_node_ids=frozenset(except_type_node_ids),
        call_func_node_ids=frozenset(call_func_node_ids),
    )


@functools.lru_cache(maxsize=4096)
def _parse_callable_syntax_cached(src_obj: object) -> tuple[_ParsedCallableSyntax | None, str | None]:
    try:
        source = textwrap.dedent(inspect.getsource(src_obj))
        tree = ast.parse(source)
        return _build_callable_syntax(tree), None
    except (OSError, TypeError, SyntaxError) as exc:
        return None, f"{type(exc).__name__}: {exc}"


def _parse_callable_syntax(target: object) -> tuple[_ParsedCallableSyntax | None, str | None]:
    # Pass `target.__code__` when present so `inspect.getsource()` does NOT call
    # `inspect.unwrap()` and discard `@functools.wraps(fn)` decorator wrapper source,
    # and so closures/instances sharing one immutable code object share one parse.
    src_obj = getattr(target, "__code__", target)
    try:
        hash(src_obj)
    except TypeError:
        try:
            source = textwrap.dedent(inspect.getsource(src_obj))
            return _build_callable_syntax(ast.parse(source)), None
        except (OSError, TypeError, SyntaxError) as exc:
            return None, f"{type(exc).__name__}: {exc}"
    return _parse_callable_syntax_cached(src_obj)


def _parse_callable_ast(target: object) -> tuple[ast.AST | None, str | None]:
    syntax, err = _parse_callable_syntax(target)
    return (syntax.tree if syntax is not None else None), err


def _iter_target_nodes(node: ast.AST) -> Iterator[ast.AST]:
    if isinstance(node, (ast.Tuple, ast.List)):
        for elt in node.elts:
            yield from _iter_target_nodes(elt)
    elif isinstance(node, ast.Starred):
        yield from _iter_target_nodes(node.value)
    else:
        yield node


def _extract_possible_targets(expr: ast.AST, env: dict[str, object]) -> list[object]:
    if isinstance(expr, ast.IfExp):
        return _extract_possible_targets(expr.body, env) + _extract_possible_targets(expr.orelse, env)
    resolved = _resolve_ast_target(expr, env)
    return [resolved] if resolved is not None else []


def _extract_assignment_pairs(lhs: ast.AST, rhs: ast.AST) -> Iterator[tuple[str, ast.AST]]:
    """Pair simple, chained, and statically unpacked assignment targets with their RHS expressions."""
    if isinstance(lhs, ast.Name):
        yield (lhs.id, rhs)
        return
    if (
        isinstance(lhs, (ast.Tuple, ast.List))
        and isinstance(rhs, (ast.Tuple, ast.List))
        and len(lhs.elts) == len(rhs.elts)
        and not any(isinstance(elt, ast.Starred) for elt in lhs.elts)
        and not any(isinstance(elt, ast.Starred) for elt in rhs.elts)
    ):
        for l_elt, r_elt in zip(lhs.elts, rhs.elts):
            yield from _extract_assignment_pairs(l_elt, r_elt)


def _is_header_container_expr(expr: ast.AST, header_alias_names: set[str] | frozenset[str]) -> bool:
    if isinstance(expr, ast.Name) and expr.id in header_alias_names:
        return True
    if isinstance(expr, ast.Attribute):
        if expr.attr in {"headers", "raw_headers"}:
            return True
        if expr.attr in {"raw", "_list"} and _is_header_container_expr(expr.value, header_alias_names):
            return True
    return False


def _expr_contains_header_container(expr: ast.AST, header_alias_names: set[str] | frozenset[str]) -> bool:
    return any(_is_header_container_expr(sub, header_alias_names) for sub in ast.walk(expr))


def _collect_symbol_env(
    target: object,
    tree: ast.AST,
    *,
    bound_self: object | None = None,
    syntax: _ParsedCallableSyntax | None = None,
    attr_log: list[tuple[object, str, object]] | None = None,
) -> tuple[
    dict[str, object],
    dict[str, str],
    dict[str, ast.AST],
    dict[str, list[object]],
    dict[str, bool],
    frozenset[str],
]:
    """Collect globals, closure cells, bound `self`/`cls`, local imports, single-assigned locals, and local classes."""
    if syntax is None:
        syntax = _build_callable_syntax(tree)

    env: dict[str, object] = dict(getattr(target, "__globals__", {}) or {})
    local_import_names: dict[str, str] = {}
    local_ast_bindings: dict[str, ast.AST] = {}
    possible_values: dict[str, list[object]] = {}
    local_response_classes: dict[str, bool] = {}

    code = getattr(target, "__code__", None)
    closure = getattr(target, "__closure__", None)
    if code is not None and closure is not None:
        for var_name, cell in zip(code.co_freevars, closure):
            try:
                env[var_name] = cell.cell_contents
            except ValueError:
                pass

    # Remove top-level function parameter names from `env` so parameters never spoof
    # a safe module global, then bind `self`/`cls` when unwrapping a bound method or callable instance.
    for p_name in syntax.all_param_names:
        env.pop(p_name, None)
    if bound_self is not None and syntax.first_pos_param is not None:
        env[syntax.first_pos_param] = bound_self

    if syntax.imports:
        fn_module = getattr(target, "__module__", None) or ""
        gdict_pkg = (getattr(target, "__globals__", None) or {}).get("__package__")
        package = gdict_pkg if isinstance(gdict_pkg, str) and gdict_pkg else (
            fn_module.rsplit(".", 1)[0] if "." in fn_module else fn_module
        )
        for node in syntax.imports:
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
                    if resolved_mod is not None:
                        imp_val = getattr(resolved_mod, alias.name, _MISSING)
                        if attr_log is not None:
                            attr_log.append((resolved_mod, alias.name, imp_val))
                        if imp_val is not _MISSING:
                            env[bound] = imp_val

    # Populate single-assigned, non-mutated local bindings via a fixed-point loop so BFS order
    # in `ast.walk` never leaves chained aliases unresolved, and accumulate `possible_values`
    # across all assignments (including chained/walrus/multiply-assigned targets).
    invalidated = syntax.mutated_names | {name for name, cnt in syntax.assign_counts if cnt > 1}
    alias_env: dict[str, object] = dict(env)
    if syntax.raw_assignments:
        fp_changed = True
        while fp_changed:
            fp_changed = False
            for name, val_expr in syntax.raw_assignments:
                for cand in _extract_possible_targets(val_expr, alias_env):
                    bucket = possible_values.setdefault(name, [])
                    if all(cand is not existing for existing in bucket):
                        bucket.append(cand)
                        fp_changed = True
                resolved_rhs = _resolve_ast_target(val_expr, alias_env, attr_log=attr_log)
                if resolved_rhs is not None and (name not in alias_env or alias_env[name] is not resolved_rhs):
                    alias_env[name] = resolved_rhs
                    fp_changed = True
                elif isinstance(val_expr, ast.Constant) and name not in alias_env:
                    alias_env[name] = val_expr.value
                    fp_changed = True
        for name, val_expr in syntax.raw_assignments:
            if name in invalidated:
                continue
            local_ast_bindings[name] = val_expr
            if name in alias_env:
                env[name] = alias_env[name]
    for name in invalidated:
        local_ast_bindings.pop(name, None)
        env.pop(name, None)

    # Inspect local `class` definitions for any subclass of `Response` (fail closed on all
    # custom/local Response subclasses, matching `_ALLOWED_BUILTIN_RESPONSE_CLASSES`).
    if syntax.class_defs:
        cls_changed = True
        while cls_changed:
            cls_changed = False
            for cls_node in syntax.class_defs:
                if cls_node.name in local_response_classes:
                    continue
                is_resp_sub = False
                for base in cls_node.bases:
                    base_raw = base.attr if isinstance(base, ast.Attribute) else (
                        base.id if isinstance(base, ast.Name) else None
                    )
                    base_canon = local_import_names.get(base_raw, base_raw) if base_raw else None
                    base_obj = _resolve_ast_target(base, alias_env, attr_log=attr_log)
                    if (
                        (isinstance(base_obj, type) and issubclass(base_obj, (Response, StarletteHTTPException)))
                        or base_canon in _RESPONSE_CLASS_NAMES_ALL
                        or base_canon in {"HTTPException", "StarletteHTTPException"}
                        or (isinstance(base, ast.Name) and base.id in local_response_classes)
                    ):
                        is_resp_sub = True
                        break
                if not is_resp_sub:
                    continue
                local_response_classes[cls_node.name] = True
                cls_changed = True

    return env, local_import_names, local_ast_bindings, possible_values, local_response_classes, syntax.header_alias_names


def _resolve_const_str(
    expr: ast.AST | None,
    env: dict[str, object],
    local_ast: dict[str, ast.AST],
    *,
    seen_names: frozenset[str] = frozenset(),
) -> tuple[bool, str | None]:
    """Return `(is_literal_or_none, value)` for a media_type or header value expression."""
    if expr is None:
        return (True, None)
    if isinstance(expr, ast.Constant):
        if expr.value is None or isinstance(expr.value, str):
            return (True, expr.value)
        return (False, None)
    if isinstance(expr, ast.Name):
        if expr.id in seen_names:
            return (False, None)
        if expr.id in local_ast and local_ast[expr.id] is not expr:
            return _resolve_const_str(
                local_ast[expr.id], env, local_ast, seen_names=seen_names | {expr.id}
            )
        if expr.id in env:
            val = env[expr.id]
            if val is None or isinstance(val, str):
                return (True, val)
    return (False, None)


def _runtime_headers_imply_html(val: object) -> bool:
    """Return True unless runtime `val` is proven free of HTML/broad `content-type`."""
    if val is None:
        return False
    if isinstance(val, Headers):
        for k, v in val.items():
            if k.strip().lower() == "content-type" and _is_broad_or_html_media(v):
                return True
        return False
    if isinstance(val, dict):
        for k, v in val.items():
            if not isinstance(k, str):
                return True
            if k.strip().lower() == "content-type":
                if not isinstance(v, str) or _is_broad_or_html_media(v):
                    return True
        return False
    if isinstance(val, (list, tuple)):
        for item in val:
            if not (isinstance(item, (list, tuple)) and len(item) == 2):
                return True
            k, v = item
            if isinstance(k, bytes):
                k = k.decode("latin-1", errors="replace")
            if isinstance(v, bytes):
                v = v.decode("latin-1", errors="replace")
            if not isinstance(k, str):
                return True
            if k.strip().lower() == "content-type":
                if not isinstance(v, str) or _is_broad_or_html_media(v):
                    return True
        return False
    return True


def _headers_ast_implies_html(
    expr: ast.AST | None,
    env: dict[str, object],
    local_ast: dict[str, ast.AST],
    *,
    seen_names: frozenset[str] = frozenset(),
) -> bool:
    """Fail closed: return True whenever non-None `headers` is not statically proven free of HTML/broad content-type."""
    if expr is None:
        return False
    if isinstance(expr, ast.Constant) and expr.value is None:
        return False
    if isinstance(expr, ast.Name):
        if expr.id in seen_names:
            return True
        if expr.id in local_ast and local_ast[expr.id] is not expr:
            return _headers_ast_implies_html(
                local_ast[expr.id], env, local_ast, seen_names=seen_names | {expr.id}
            )
        if expr.id in env:
            return _runtime_headers_imply_html(env[expr.id])
        return True
    if isinstance(expr, ast.Dict):
        for key_node, val_node in zip(expr.keys, expr.values):
            if key_node is None:
                if _headers_ast_implies_html(val_node, env, local_ast, seen_names=seen_names):
                    return True
                continue
            ok_k, k_val = _resolve_const_str(key_node, env, local_ast)
            if not ok_k or not isinstance(k_val, str):
                return True
            if k_val.strip().lower() == "content-type":
                ok_v, v_val = _resolve_const_str(val_node, env, local_ast)
                if not ok_v or not isinstance(v_val, str) or _is_broad_or_html_media(v_val):
                    return True
        return False
    if isinstance(expr, (ast.List, ast.Tuple)):
        for elt in expr.elts:
            if not (isinstance(elt, (ast.List, ast.Tuple)) and len(elt.elts) == 2):
                return True
            ok_k, k_val = _resolve_const_str(elt.elts[0], env, local_ast)
            if not ok_k or not isinstance(k_val, str):
                return True
            if k_val.strip().lower() == "content-type":
                ok_v, v_val = _resolve_const_str(elt.elts[1], env, local_ast)
                if not ok_v or not isinstance(v_val, str) or _is_broad_or_html_media(v_val):
                    return True
        return False
    if isinstance(expr, ast.IfExp):
        return (
            _headers_ast_implies_html(expr.body, env, local_ast, seen_names=seen_names)
            or _headers_ast_implies_html(expr.orelse, env, local_ast, seen_names=seen_names)
        )
    if isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.BitOr):
        return _headers_ast_implies_html(expr.left, env, local_ast, seen_names=seen_names) or _headers_ast_implies_html(
            expr.right, env, local_ast, seen_names=seen_names
        )
    if isinstance(expr, ast.Call):
        call_target = _resolve_ast_target(expr.func, env)
        raw_name = expr.func.attr if isinstance(expr.func, ast.Attribute) else (
            expr.func.id if isinstance(expr.func, ast.Name) else None
        )
        is_dict_call = (call_target is dict) or (
            isinstance(expr.func, ast.Name) and expr.func.id == "dict" and expr.func.id not in env
        )
        if is_dict_call:
            for arg in expr.args:
                if isinstance(arg, ast.Starred):
                    return True
                if _headers_ast_implies_html(arg, env, local_ast, seen_names=seen_names):
                    return True
            for kw in expr.keywords:
                if kw.arg is None:
                    if _headers_ast_implies_html(kw.value, env, local_ast, seen_names=seen_names):
                        return True
                elif kw.arg.replace("_", "-").lower() == "content-type":
                    ok_v, v_val = _resolve_const_str(kw.value, env, local_ast)
                    if not ok_v or not isinstance(v_val, str) or _is_broad_or_html_media(v_val):
                        return True
            return False
        is_headers_ctor = (
            (isinstance(call_target, type) and issubclass(call_target, Headers))
            or raw_name in {"Headers", "MutableHeaders"}
        )
        if is_headers_ctor:
            if any(isinstance(a, ast.Starred) for a in expr.args) or any(kw.arg is None for kw in expr.keywords):
                return True
            # Starlette Headers(headers=None, raw=None, scope=None)
            if len(expr.args) > 1:
                for extra_arg in expr.args[1:]:
                    if not (isinstance(extra_arg, ast.Constant) and extra_arg.value is None):
                        return True
            if expr.args:
                if _headers_ast_implies_html(expr.args[0], env, local_ast, seen_names=seen_names):
                    return True
            for kw in expr.keywords:
                if kw.arg == "headers":
                    if _headers_ast_implies_html(kw.value, env, local_ast, seen_names=seen_names):
                        return True
                elif kw.arg in {"raw", "scope"}:
                    if not (isinstance(kw.value, ast.Constant) and kw.value.value is None):
                        return True
                else:
                    return True
            return False
        return True
    return True


def _response_param_positions(
    resolved: object,
    func_name: str | None,
    *,
    force_response_check: bool = False,
) -> tuple[int | None, int | None]:
    """Return `(headers_pos, media_type_pos)` (0-based excluding `self`) for a Response constructor."""
    if isinstance(resolved, type) and issubclass(resolved, Response):
        sig = _safe_signature(resolved)
        if sig is not None:
            params = [
                p for p in sig.parameters.values()
                if p.kind in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
            ]
            names = [p.name for p in params]
            return (
                names.index("headers") if "headers" in names else None,
                names.index("media_type") if "media_type" in names else None,
            )
    if force_response_check or func_name in {"Response", "JSONResponse", "StreamingResponse", "FileResponse"}:
        return (2, 3)
    return (None, None)


def _extract_call_arg(
    call_args: list[ast.AST],
    call_keywords: list[ast.keyword],
    kw_name: str,
    pos_index: int | None,
) -> tuple[bool, ast.AST | None]:
    """Return `(present, expr)` from keyword or positional arguments."""
    for kw in reversed(call_keywords):
        if kw.arg == kw_name:
            return (True, kw.value)
    if pos_index is not None and pos_index >= 0:
        # Stop positional mapping before any starred argument.
        pos_args: list[ast.AST] = []
        for arg in call_args:
            if isinstance(arg, ast.Starred):
                break
            pos_args.append(arg)
        if pos_index < len(pos_args):
            return (True, pos_args[pos_index])
    return (False, None)


def _is_partial_call_expr(
    expr: ast.AST,
    env: dict[str, object],
    local_import_names: dict[str, str],
) -> bool:
    if not isinstance(expr, ast.Call):
        return False
    raw = expr.func.attr if isinstance(expr.func, ast.Attribute) else (
        expr.func.id if isinstance(expr.func, ast.Name) else None
    )
    canon = local_import_names.get(raw, raw) if raw else None
    resolved = _resolve_ast_target(expr.func, env)
    return resolved is functools.partial or canon == "partial"


def _unwrap_ast_partial_call(
    node: ast.Call,
    env: dict[str, object],
    local_ast: dict[str, ast.AST],
    local_import_names: dict[str, str],
) -> tuple[ast.AST, list[ast.AST], list[ast.keyword]]:
    """Unwrap inline or local-aliased `functools.partial(...)` call chains."""
    func_expr: ast.AST = node.func
    combined_args: list[ast.AST] = list(node.args)
    combined_keywords: list[ast.keyword] = list(node.keywords)
    seen_ids: set[int] = set()
    while id(func_expr) not in seen_ids:
        seen_ids.add(id(func_expr))
        candidate = func_expr
        if isinstance(candidate, ast.Name) and candidate.id in local_ast:
            bound = local_ast[candidate.id]
            if _is_partial_call_expr(bound, env, local_import_names):
                candidate = bound
        if _is_partial_call_expr(candidate, env, local_import_names):
            assert isinstance(candidate, ast.Call)
            if not candidate.args or isinstance(candidate.args[0], ast.Starred):
                break
            func_expr = candidate.args[0]
            combined_args = list(candidate.args[1:]) + combined_args
            combined_keywords = list(candidate.keywords) + combined_keywords
            continue
        break
    return func_expr, combined_args, combined_keywords


def _check_http_exception_call(
    resolved: object,
    canonical_name: str | None,
    call_args: list[ast.AST],
    call_keywords: list[ast.keyword],
    env: dict[str, object],
    local_ast: dict[str, ast.AST],
    *,
    partial_args: tuple[object, ...] = (),
    partial_keywords: dict[str, object] | None = None,
) -> bool:
    """Return True if an `HTTPException` call can carry HTML/broad `content-type` headers."""
    is_http_exc_cls = isinstance(resolved, type) and issubclass(resolved, StarletteHTTPException)
    # Fail closed on custom HTTPException subclasses outside exact built-ins (mirroring Response).
    if is_http_exc_cls and resolved not in _ALLOWED_BUILTIN_HTTP_EXCEPTION_CLASSES:
        return True
    is_http_exc = is_http_exc_cls or canonical_name in {"HTTPException", "StarletteHTTPException"}
    if not is_http_exc:
        return False
    p_kw = partial_keywords or {}
    has_starred = any(isinstance(a, ast.Starred) for a in call_args) or any(
        kw.arg is None for kw in call_keywords
    )
    if has_starred:
        return True
    headers_pos: int | None = 2
    if isinstance(resolved, type) and issubclass(resolved, StarletteHTTPException):
        sig = _safe_signature(resolved)
        if sig is not None:
            params = [
                p for p in sig.parameters.values()
                if p.kind in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
            ]
            names = [p.name for p in params]
            headers_pos = names.index("headers") if "headers" in names else None
    shifted_hdr_pos = (headers_pos - len(partial_args)) if headers_pos is not None else None
    hdr_present, hdr_expr = _extract_call_arg(call_args, call_keywords, "headers", shifted_hdr_pos)
    if hdr_present and _headers_ast_implies_html(hdr_expr, env, local_ast):
        return True
    if "headers" in p_kw and _runtime_headers_imply_html(p_kw["headers"]):
        return True
    if headers_pos is not None and headers_pos < len(partial_args):
        if _runtime_headers_imply_html(partial_args[headers_pos]):
            return True
    return False


def _is_static_empty_content(expr: ast.AST, env: dict[str, object], local_ast: dict[str, ast.AST]) -> bool:
    if isinstance(expr, ast.Constant) and expr.value in (None, "", b""):
        return True
    ok, val = _resolve_const_str(expr, env, local_ast)
    if ok and val in (None, ""):
        return True
    if isinstance(expr, ast.Name) and expr.id not in local_ast and expr.id in env and env[expr.id] in (None, "", b""):
        return True
    return False


def _call_carries_nonempty_content(
    call_args: list[ast.AST],
    call_keywords: list[ast.keyword],
    env: dict[str, object],
    local_ast: dict[str, ast.AST],
    *,
    partial_args: tuple[object, ...] = (),
    partial_keywords: dict[str, object] | None = None,
) -> bool:
    p_kw = partial_keywords or {}
    if partial_args:
        return partial_args[0] not in (None, "", b"")
    # Call-site keyword `content=...` overrides `partial_keywords["content"]` in Python.
    for kw in reversed(call_keywords):
        if kw.arg == "content":
            return not _is_static_empty_content(kw.value, env, local_ast)
    if "content" in p_kw:
        return p_kw["content"] not in (None, "", b"")
    content_present, content_expr = _extract_call_arg(call_args, [], "content", 0)
    if not content_present or content_expr is None:
        return False
    return not _is_static_empty_content(content_expr, env, local_ast)


def _partial_wraps_unpinned_response(
    p_base: object,
    p_args: tuple[object, ...],
    p_kw: dict[str, object],
) -> bool:
    """Fail closed on referenced `functools.partial` wrapping HTML-capable or unpinned `Response` classes."""
    if not (isinstance(p_base, type) and issubclass(p_base, (Response, StarletteHTTPException))):
        return False
    if issubclass(p_base, Response) and p_base not in _ALLOWED_BUILTIN_RESPONSE_CLASSES:
        return True
    if issubclass(p_base, StarletteHTTPException) and p_base not in _ALLOWED_BUILTIN_HTTP_EXCEPTION_CLASSES:
        return True
    if p_base in _UNPINNED_RESPONSE_VALUE_CLASSES:
        _, media_pos = _response_param_positions(p_base, p_base.__name__)
        p_mt_present = False
        p_mt_val: object = None
        if "media_type" in p_kw:
            p_mt_present = True
            p_mt_val = p_kw["media_type"]
        elif media_pos is not None and media_pos < len(p_args):
            p_mt_present = True
            p_mt_val = p_args[media_pos]
        if (
            not p_mt_present
            or not isinstance(p_mt_val, str)
            or not p_mt_val.strip()
            or _is_broad_or_html_media(p_mt_val)
        ):
            return True
    return False


def _check_response_call(
    resolved: object,
    canonical_name: str | None,
    call_args: list[ast.AST],
    call_keywords: list[ast.keyword],
    env: dict[str, object],
    local_ast: dict[str, ast.AST],
    *,
    partial_args: tuple[object, ...] = (),
    partial_keywords: dict[str, object] | None = None,
    force_response_check: bool = False,
) -> bool:
    """Return True if a Response/subclass or HTTPException call can produce HTML or broad media."""
    if _check_http_exception_call(
        resolved,
        canonical_name,
        call_args,
        call_keywords,
        env,
        local_ast,
        partial_args=partial_args,
        partial_keywords=partial_keywords,
    ):
        return True
    p_kw = partial_keywords or {}
    if canonical_name == "HTMLResponse" or (isinstance(resolved, type) and issubclass(resolved, HTMLResponse)):
        return True
    is_response_cls = isinstance(resolved, type) and issubclass(resolved, Response)
    # Fail closed on any custom Response/JSONResponse subclass outside exact built-ins.
    if is_response_cls and resolved not in _ALLOWED_BUILTIN_RESPONSE_CLASSES:
        return True
    is_file_response = (
        resolved is FileResponse
        or canonical_name == "FileResponse"
    )
    if is_response_cls and not is_file_response:
        if _is_broad_or_html_media(getattr(resolved, "media_type", None)):
            return True
    if not (
        is_response_cls
        or force_response_check
        or canonical_name in {"Response", "JSONResponse", "StreamingResponse", "PlainTextResponse", "FileResponse"}
    ):
        return False
    if canonical_name == "PlainTextResponse":
        return True

    headers_pos, media_pos = _response_param_positions(
        resolved, canonical_name, force_response_check=force_response_check
    )
    has_starred = any(isinstance(a, ast.Starred) for a in call_args) or any(
        kw.arg is None for kw in call_keywords
    )
    if has_starred:
        return True

    # Check headers from both call-site AST and runtime partial bindings.
    shifted_hdr_pos = (headers_pos - len(partial_args)) if headers_pos is not None else None
    hdr_present, hdr_expr = _extract_call_arg(call_args, call_keywords, "headers", shifted_hdr_pos)
    if hdr_present:
        if _headers_ast_implies_html(hdr_expr, env, local_ast):
            return True
    if "headers" in p_kw and _runtime_headers_imply_html(p_kw["headers"]):
        return True
    if headers_pos is not None and headers_pos < len(partial_args):
        if _runtime_headers_imply_html(partial_args[headers_pos]):
            return True

    # Check media_type from both call-site AST and runtime partial bindings.
    shifted_mt_pos = (media_pos - len(partial_args)) if media_pos is not None else None
    mt_present, mt_expr = _extract_call_arg(call_args, call_keywords, "media_type", shifted_mt_pos)
    p_mt_present = False
    p_mt_val: object = None
    if "media_type" in p_kw:
        p_mt_present = True
        p_mt_val = p_kw["media_type"]
    elif media_pos is not None and media_pos < len(partial_args):
        p_mt_present = True
        p_mt_val = partial_args[media_pos]

    if is_file_response:
        cls_mt = getattr(resolved, "media_type", None) if isinstance(resolved, type) else None
        if mt_present:
            ok_mt, mt_val = _resolve_const_str(mt_expr, env, local_ast)
            if not ok_mt or not isinstance(mt_val, str) or not mt_val.strip() or _is_broad_or_html_media(mt_val):
                return True
        elif p_mt_present:
            if not isinstance(p_mt_val, str) or not p_mt_val.strip() or _is_broad_or_html_media(p_mt_val):
                return True
        elif isinstance(cls_mt, str) and cls_mt.strip() and not _is_broad_or_html_media(cls_mt):
            pass
        else:
            return True
    else:
        is_redirect_response = (
            resolved is RedirectResponse
            or canonical_name == "RedirectResponse"
        )
        cls_mt = getattr(resolved, "media_type", None) if isinstance(resolved, type) else None
        cls_has_safe_default_mt = (
            isinstance(cls_mt, str) and bool(cls_mt.strip()) and not _is_broad_or_html_media(cls_mt)
        )
        carries_content = (
            False
            if is_redirect_response
            else _call_carries_nonempty_content(
                call_args,
                call_keywords,
                env,
                local_ast,
                partial_args=partial_args,
                partial_keywords=p_kw,
            )
        )
        if mt_present:
            ok_mt, mt_val = _resolve_const_str(mt_expr, env, local_ast)
            if not ok_mt or _is_broad_or_html_media(mt_val):
                return True
            # Explicit blank `media_type=""` overrides even a safe class default (e.g. JSONResponse)
            # in Starlette `Response.__init__`, omitting `Content-Type` and allowing MIME sniffing.
            if isinstance(mt_val, str) and not mt_val.strip():
                return True
            if carries_content and not cls_has_safe_default_mt and not isinstance(mt_val, str):
                return True
        elif p_mt_present:
            if p_mt_val is not None and (
                not isinstance(p_mt_val, str) or not p_mt_val.strip() or _is_broad_or_html_media(p_mt_val)
            ):
                return True
            if carries_content and not cls_has_safe_default_mt and p_mt_val is None:
                return True
        elif carries_content and not cls_has_safe_default_mt:
            # A Response/StreamingResponse carrying a body with no media_type emits no
            # Content-Type header; browsers sniff the body as HTML (WHATWG MIME Sniffing).
            return True
        # Guard 3-arg StreamingResponse subclass invocations if resolved signature wasn't available.
        if (
            canonical_name == "StreamingResponse"
            or (isinstance(resolved, type) and issubclass(resolved, StreamingResponse))
        ) and not is_response_cls and len(call_args) >= 3 and not isinstance(call_args[2], ast.Starred):
            ok_alt, alt_val = _resolve_const_str(call_args[2], env, local_ast)
            if ok_alt and _is_broad_or_html_media(alt_val):
                return True
    return False


def _iter_dependant_calls(dependant: object) -> Iterator[object]:
    """Yield every FastAPI `Depends(...)` callable attached to `dependant` recursively."""
    seen: set[int] = set()
    stack = [dependant]
    while stack:
        dep = stack.pop()
        if dep is None or id(dep) in seen:
            continue
        seen.add(id(dep))
        for sub in getattr(dep, "dependencies", ()) or ():
            call = getattr(sub, "call", None)
            if call is not None:
                yield call
            stack.append(sub)


def _is_same_module_or_first_party_type(cls: object, fn_module: str | None) -> bool:
    if not isinstance(cls, type):
        return False
    cls_mod = getattr(cls, "__module__", None) or ""
    return (
        (bool(fn_module) and cls_mod == fn_module)
        or cls_mod == "packages"
        or cls_mod.startswith("packages.")
    )


def _unwrap_annotation_type(ann: object, env: dict[str, object], fn_module: str | None) -> type | None:
    """Resolve a parameter or return annotation to a first-party/same-module `type`, if unambiguous."""
    if ann is None or ann is inspect.Parameter.empty:
        return None
    if isinstance(ann, typing.ForwardRef):
        return _unwrap_annotation_type(ann.__forward_arg__, env, fn_module)
    if isinstance(ann, str):
        ann_str = ann.strip()
        direct = env.get(ann_str)
        if direct is not None:
            return _unwrap_annotation_type(direct, env, fn_module)
        try:
            evaluated = eval(ann_str, env, env)  # noqa: S307 — trusted local annotation namespace
        except Exception:  # noqa: BLE001
            return None
        return _unwrap_annotation_type(evaluated, env, fn_module)
    if isinstance(ann, type):
        return ann if _is_same_module_or_first_party_type(ann, fn_module) else None
    origin = typing.get_origin(ann)
    if origin is typing.Annotated:
        args = typing.get_args(ann)
        return _unwrap_annotation_type(args[0], env, fn_module) if args else None
    if origin in (Iterator, AsyncIterator, Generator, AsyncGenerator):
        args = typing.get_args(ann)
        return _unwrap_annotation_type(args[0], env, fn_module) if args else None
    if origin is Coroutine:
        args = typing.get_args(ann)
        return _unwrap_annotation_type(args[2], env, fn_module) if len(args) >= 3 else None
    if origin in (typing.Union, types.UnionType):
        found: list[type] = []
        for sub in typing.get_args(ann):
            if sub is type(None):
                continue
            resolved = _unwrap_annotation_type(sub, env, fn_module)
            if resolved is not None and resolved not in found:
                found.append(resolved)
        return found[0] if len(found) == 1 else None
    return None


@dataclass(slots=True)
class _CensusMemos:
    """Per-census memo tables (discarded at the end of each `html_route_inventory` call)."""

    body_memo: dict[tuple[int, int], bool] = field(default_factory=dict)
    ann_memo: dict[int, bool] = field(default_factory=dict)
    param_types_memo: dict[int, dict[str, type]] = field(default_factory=dict)
    factory_ret_memo: dict[int, type | None] = field(default_factory=dict)
    validated_ok: set[tuple[int, int]] = field(default_factory=set)
    validated_fail: set[tuple[int, int]] = field(default_factory=set)


@dataclass(frozen=True, slots=True)
class _LayerWitness:
    """Self-validating cross-census dependency witness for an unchanged production function."""

    target: object
    code: object
    wrapped: object
    defaults_snap: tuple[tuple[int, ...] | None, tuple[tuple[str, int], ...] | None]
    ann_snap: object
    globals_deps: tuple[tuple[str, object], ...]
    closure_deps: tuple[tuple[object, object], ...]
    sys_mod_deps: tuple[tuple[str, object], ...]
    attr_deps: tuple[tuple[object, str, object], ...]
    container_deps: tuple[tuple[object, object], ...]
    ext_ann_deps: tuple[tuple[object, object], ...]
    child_keys: tuple[tuple[int, int], ...]


_PROD_LAYER_WITNESS_CACHE: dict[tuple[int, int], _LayerWitness] = {}


def _is_cacheable_prod_function(target: object, bound_self: object | None) -> bool:
    if bound_self is not None or not inspect.isfunction(target):
        return False
    mod = getattr(target, "__module__", None) or ""
    return (mod == "packages" or mod.startswith("packages.")) and not mod.startswith("packages.spine.tests.")


def _annotations_snapshot(obj: object) -> object:
    ann = _raw_annotations(obj)
    if ann is None:
        return None
    parts: list[tuple[str, object]] = []
    for k, v in ann.items():
        if isinstance(v, type):
            parts.append((k, ("type", id(v), getattr(v, "media_type", None))))
        elif v is None or isinstance(v, str):
            parts.append((k, v))
        elif isinstance(v, typing.ForwardRef):
            parts.append((k, ("fwd", v.__forward_arg__)))
        else:
            try:
                hash(v)
                parts.append((k, v))
            except TypeError:
                parts.append((k, ("repr", repr(v))))
    return tuple(parts)


def _attr_val_matches(cur_val: object, saved_val: object) -> bool:
    if cur_val is saved_val:
        return True
    if inspect.ismethod(cur_val) and inspect.ismethod(saved_val):
        return cur_val.__func__ is saved_val.__func__ and cur_val.__self__ is saved_val.__self__
    if inspect.isbuiltin(cur_val) and inspect.isbuiltin(saved_val):
        return bool(cur_val == saved_val)
    return False


def _defaults_snapshot(fn: object) -> tuple[tuple[int, ...] | None, tuple[tuple[str, int], ...] | None]:
    d = getattr(fn, "__defaults__", None)
    kd = getattr(fn, "__kwdefaults__", None)
    return (
        tuple(id(x) for x in d) if d is not None else None,
        tuple((k, id(v)) for k, v in kd.items()) if kd is not None else None,
    )


def _cell_value(cell: object) -> object:
    try:
        return cell.cell_contents  # type: ignore[attr-defined]
    except ValueError:
        return _MISSING


def _is_non_env_mapping(obj: object) -> bool:
    return isinstance(obj, Mapping) and not isinstance(obj, os._Environ)


_DEPTH_CAP_EXCEEDED = object()


def _is_walkable_object_instance(obj: object, fn_module: str | None = None) -> bool:
    """Return True for `SimpleNamespace`, `@dataclass` instances, and first-party/same-module instances."""
    if obj is None or isinstance(
        obj,
        (
            type,
            str,
            bytes,
            bytearray,
            int,
            float,
            bool,
            complex,
            types.ModuleType,
            types.FunctionType,
            types.MethodType,
            types.BuiltinFunctionType,
            functools.partial,
            Response,
            StarletteHTTPException,
            DependsParam,
            enum.Enum,
        ),
    ):
        return False
    if isinstance(obj, types.SimpleNamespace):
        return True
    if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
        return True
    return _is_same_module_or_first_party_type(type(obj), fn_module)


def _container_snapshot(obj: object) -> object:
    if _is_non_env_mapping(obj):
        try:
            return ("mapping", tuple((id(k), id(v)) for k, v in obj.items()))
        except Exception:  # noqa: BLE001
            return None
    if isinstance(obj, list):
        return ("list", tuple(id(x) for x in obj))
    if isinstance(obj, set):
        return ("set", frozenset(id(x) for x in obj))
    d = getattr(obj, "__dict__", None)
    if isinstance(d, dict):
        return ("inst", tuple((k, id(v)) for k, v in d.items()))
    return None


def _validate_layer_witness_impl(
    visit_key: tuple[int, int],
    memos: _CensusMemos,
    checking: set[tuple[int, int]],
    pending_ok: set[tuple[int, int]],
) -> tuple[bool, bool]:
    """Return `(is_valid, depended_on_active_cycle)` without committing cycle-dependent nodes prematurely."""
    if visit_key in memos.validated_ok:
        return (True, False)
    if visit_key in memos.validated_fail:
        return (False, False)
    w = _PROD_LAYER_WITNESS_CACHE.get(visit_key)
    if w is None:
        return (False, False)
    if visit_key in checking:
        return (True, True)
    target = w.target
    if getattr(target, "__code__", None) is not w.code:
        memos.validated_fail.add(visit_key)
        return (False, False)
    if getattr(target, "__wrapped__", None) is not w.wrapped:
        memos.validated_fail.add(visit_key)
        return (False, False)
    if _defaults_snapshot(target) != w.defaults_snap:
        memos.validated_fail.add(visit_key)
        return (False, False)
    if _annotations_snapshot(target) != w.ann_snap:
        memos.validated_fail.add(visit_key)
        return (False, False)
    gdict = getattr(target, "__globals__", None) or {}
    for gname, gval in w.globals_deps:
        if gdict.get(gname, _MISSING) is not gval:
            memos.validated_fail.add(visit_key)
            return (False, False)
    for cell, cval in w.closure_deps:
        if _cell_value(cell) is not cval:
            memos.validated_fail.add(visit_key)
            return (False, False)
    for mod_name, mval in w.sys_mod_deps:
        if sys.modules.get(mod_name, _MISSING) is not mval:
            memos.validated_fail.add(visit_key)
            return (False, False)
    for base_obj, attr_name, aval in w.attr_deps:
        if isinstance(aval, (property, functools.cached_property)) or (
            isinstance(base_obj, type) and issubclass(base_obj, enum.Enum)
        ):
            cur_attr = inspect.getattr_static(base_obj, attr_name, _MISSING)
            if cur_attr is _MISSING:
                cur_attr = getattr(base_obj, attr_name, _MISSING)
        else:
            cur_attr = getattr(base_obj, attr_name, _MISSING)
            if cur_attr is _MISSING:
                cur_attr = inspect.getattr_static(base_obj, attr_name, _MISSING)
        if not _attr_val_matches(cur_attr, aval):
            memos.validated_fail.add(visit_key)
            return (False, False)
    for cont_obj, csnap in w.container_deps:
        if _container_snapshot(cont_obj) != csnap:
            memos.validated_fail.add(visit_key)
            return (False, False)
    for ext_obj, ext_snap in w.ext_ann_deps:
        if _annotations_snapshot(ext_obj) != ext_snap:
            memos.validated_fail.add(visit_key)
            return (False, False)
    checking.add(visit_key)
    depended_on_cycle = False
    try:
        for child_key in w.child_keys:
            child_ok, child_cyc = _validate_layer_witness_impl(child_key, memos, checking, pending_ok)
            if not child_ok:
                memos.validated_fail.add(visit_key)
                return (False, False)
            depended_on_cycle = depended_on_cycle or child_cyc
    finally:
        checking.discard(visit_key)
    if not checking:
        memos.validated_ok.add(visit_key)
        memos.validated_ok.update(pending_ok)
        pending_ok.clear()
        return (True, False)
    if depended_on_cycle:
        pending_ok.add(visit_key)
        return (True, True)
    memos.validated_ok.add(visit_key)
    return (True, False)


def _validate_layer_witness(
    visit_key: tuple[int, int],
    memos: _CensusMemos,
) -> bool:
    ok, _ = _validate_layer_witness_impl(visit_key, memos, set(), set())
    return ok


def _resolve_init_attr_owner(
    cls: type,
    attr_name: str,
    env: dict[str, object],
    fn_module: str | None,
    *,
    memos: _CensusMemos | None = None,
) -> object | None:
    """Resolve `self.<attr_name>` from class annotations or `self.<attr_name> = ...` in `__init__`."""
    for base in getattr(cls, "__mro__", (cls,)):
        if base is object:
            continue
        cls_ann = _raw_annotations(base)
        if cls_ann and attr_name in cls_ann:
            b_env = dict(env)
            b_mod = sys.modules.get(getattr(base, "__module__", "") or "")
            if b_mod is not None:
                b_env.update(vars(b_mod))
            resolved_ann = _unwrap_annotation_type(cls_ann[attr_name], b_env, getattr(base, "__module__", fn_module))
            if resolved_ann is not None:
                return resolved_ann
        init_fn = base.__dict__.get("__init__")
        if init_fn is None or not callable(init_fn):
            continue
        init_syntax, _ = _parse_callable_syntax(init_fn)
        if init_syntax is None:
            continue
        i_env, _, i_local_ast, _, _, _ = _collect_symbol_env(init_fn, init_syntax.tree, bound_self=cls, syntax=init_syntax)
        i_mod = getattr(init_fn, "__module__", None) or fn_module
        i_param_types = _extract_param_types(init_fn, i_env, i_mod, memos=memos)
        first_p = init_syntax.first_pos_param or "self"
        for stmt in ast.walk(init_syntax.tree):
            rhs: ast.AST | None = None
            if isinstance(stmt, ast.Assign):
                for t in stmt.targets:
                    if (
                        isinstance(t, ast.Attribute)
                        and t.attr == attr_name
                        and isinstance(t.value, ast.Name)
                        and t.value.id == first_p
                    ):
                        rhs = stmt.value
                        break
            elif (
                isinstance(stmt, ast.AnnAssign)
                and stmt.value is not None
                and isinstance(stmt.target, ast.Attribute)
                and stmt.target.attr == attr_name
                and isinstance(stmt.target.value, ast.Name)
                and stmt.target.value.id == first_p
            ):
                rhs = stmt.value
            if rhs is not None:
                cand = _resolve_receiver_owner(
                    rhs, i_env, i_local_ast, i_param_types, i_mod, cls, memos=memos,
                )
                if cand is not None:
                    return cand
                val = _resolve_ast_target(rhs, i_env)
                if val is not None and (
                    (isinstance(val, type) and _is_same_module_or_first_party_type(val, i_mod))
                    or _is_walkable_object_instance(val, i_mod)
                ):
                    return val
    return None


def _factory_return_type(
    dep_fn: object,
    env: dict[str, object],
    fn_module: str | None,
    *,
    memos: _CensusMemos | None = None,
    bound_self: object | None = None,
    seen_fns: set[int] | None = None,
) -> object | None:
    """Infer a first-party/same-module class or instance returned/yielded by a `Depends(...)` factory or helper."""
    if isinstance(dep_fn, type):
        return dep_fn if _is_same_module_or_first_party_type(dep_fn, fn_module) else None
    if not callable(dep_fn):
        return None
    dep_id = id(dep_fn)
    if bound_self is None and memos is not None and dep_id in memos.factory_ret_memo:
        return memos.factory_ret_memo[dep_id]
    if seen_fns is None:
        seen_fns = set()
    if dep_id in seen_fns:
        return None
    seen_fns.add(dep_id)
    ret_ann: object = None
    ann = _raw_annotations(dep_fn)
    if ann is not None:
        if "return" in ann:
            ret_ann = ann["return"]
            if _annotation_needs_eval(ret_ann):
                try:
                    ret_ann = typing.get_type_hints(dep_fn, include_extras=True).get("return", ret_ann)
                except Exception:  # noqa: BLE001
                    pass
    else:
        try:
            ret_ann = typing.get_type_hints(dep_fn, include_extras=True).get("return")
        except Exception:  # noqa: BLE001
            ret_ann = None
        if ret_ann is None:
            sig = _safe_signature(dep_fn)
            if sig is not None:
                ret_ann = sig.return_annotation
    if bound_self is not None and (
        ret_ann is getattr(typing, "Self", None)
        or (isinstance(ret_ann, str) and ret_ann.strip() in {"Self", "typing.Self"})
        or (isinstance(ret_ann, typing.ForwardRef) and ret_ann.__forward_arg__.strip() in {"Self", "typing.Self"})
    ):
        return bound_self
    dep_mod = getattr(dep_fn, "__module__", None) or fn_module
    dep_env = dict(env)
    dep_globals = getattr(dep_fn, "__globals__", None)
    if isinstance(dep_globals, dict):
        dep_env.update(dep_globals)
    resolved = _unwrap_annotation_type(ret_ann, dep_env, dep_mod)
    if resolved is not None:
        if bound_self is None and memos is not None:
            memos.factory_ret_memo[dep_id] = resolved
        return resolved
    # Fall back to inspecting `return` and `yield` expressions in an unannotated factory/method body.
    dep_syntax, _ = _parse_callable_syntax(dep_fn)
    if dep_syntax is not None and (dep_syntax.return_nodes or dep_syntax.yield_nodes):
        d_env, _, d_local_ast, _, _, _ = _collect_symbol_env(
            dep_fn, dep_syntax.tree, bound_self=bound_self, syntax=dep_syntax
        )
        expr_nodes = [
            *(n.value for n in dep_syntax.return_nodes if n.value is not None),
            *(n.value for n in dep_syntax.yield_nodes if n.value is not None),
        ]
        for ret_expr in expr_nodes:
            if isinstance(ret_expr, ast.Await):
                ret_expr = ret_expr.value
            seen_r: set[str] = set()
            while isinstance(ret_expr, ast.Name) and ret_expr.id in d_local_ast and ret_expr.id not in seen_r:
                seen_r.add(ret_expr.id)
                ret_expr = d_local_ast[ret_expr.id]
                if isinstance(ret_expr, ast.Await):
                    ret_expr = ret_expr.value
            if bound_self is not None and isinstance(ret_expr, ast.Name) and ret_expr.id == dep_syntax.first_pos_param:
                return bound_self
            if isinstance(ret_expr, ast.Call):
                callee = _resolve_ast_target(ret_expr.func, d_env)
                if isinstance(callee, type) and (
                    _is_same_module_or_first_party_type(callee, dep_mod) or callee is types.SimpleNamespace
                ):
                    if bound_self is None and memos is not None:
                        memos.factory_ret_memo[dep_id] = callee
                    return callee
                if callable(callee):
                    sub_res = _factory_return_type(callee, d_env, dep_mod, memos=memos, seen_fns=seen_fns)
                    if sub_res is not None:
                        if bound_self is None and memos is not None:
                            memos.factory_ret_memo[dep_id] = sub_res
                        return sub_res
            else:
                val = _resolve_ast_target(ret_expr, d_env)
                if val is not None:
                    if isinstance(val, type) and _is_same_module_or_first_party_type(val, dep_mod):
                        if bound_self is None and memos is not None:
                            memos.factory_ret_memo[dep_id] = val
                        return val
                    if _is_walkable_object_instance(val, dep_mod):
                        if bound_self is None and memos is not None:
                            memos.factory_ret_memo[dep_id] = val
                        return val
    if bound_self is None and memos is not None:
        memos.factory_ret_memo[dep_id] = None
    return None


def _extract_param_types(
    target: object,
    env: dict[str, object],
    fn_module: str | None,
    *,
    memos: _CensusMemos | None = None,
) -> dict[str, object]:
    """Map parameter names on `target` to first-party/same-module types or instances from annotations and `Depends(...)`."""
    if not callable(target):
        return {}
    t_id = id(target)
    if memos is not None and t_id in memos.param_types_memo:
        return memos.param_types_memo[t_id]
    param_types: dict[str, object] = {}
    sig = _safe_signature(target)
    if sig is None:
        if memos is not None:
            memos.param_types_memo[t_id] = param_types
        return param_types
    raw_ann = _raw_annotations(target)
    needs_hints = (
        raw_ann is None
        or any(
            k != "return" and _annotation_needs_eval(v)
            for k, v in raw_ann.items()
        )
    )
    if needs_hints:
        try:
            hints = typing.get_type_hints(target, include_extras=True)
        except Exception:  # noqa: BLE001
            hints = raw_ann or {}
    else:
        hints = raw_ann
    for param in sig.parameters.values():
        ann = hints.get(param.name, param.annotation)
        resolved_cls = _unwrap_annotation_type(ann, env, fn_module)
        if resolved_cls is not None:
            param_types[param.name] = resolved_cls
            continue
        dep_obj: DependsParam | None = None
        if isinstance(param.default, DependsParam):
            dep_obj = param.default
        elif typing.get_origin(ann) is typing.Annotated:
            for meta in typing.get_args(ann)[1:]:
                if isinstance(meta, DependsParam):
                    dep_obj = meta
                    break
        if dep_obj is not None and dep_obj.dependency is not None:
            dep_cls = _factory_return_type(dep_obj.dependency, env, fn_module, memos=memos)
            if dep_cls is not None:
                param_types[param.name] = dep_cls
        elif isinstance(param.default, type) and _is_same_module_or_first_party_type(param.default, fn_module):
            param_types[param.name] = param.default
        elif (
            param.default is not inspect.Parameter.empty
            and _is_walkable_object_instance(param.default, fn_module)
        ):
            param_types[param.name] = param.default
    if memos is not None:
        memos.param_types_memo[t_id] = param_types
    return param_types


def _resolve_receiver_owner(
    expr: ast.AST,
    env: dict[str, object],
    local_ast: dict[str, ast.AST],
    param_types: dict[str, object],
    fn_module: str | None,
    bound_self: object | None,
    *,
    memos: _CensusMemos | None = None,
    attr_log: list[tuple[object, str, object]] | None = None,
    _depth: int = 0,
) -> object | None:
    """Resolve the owner class, instance, or `super` proxy for a method/attribute receiver expression."""
    if _depth > 8:
        return None
    cur: ast.AST = expr
    if isinstance(cur, ast.Await):
        cur = cur.value
    seen: set[str] = set()
    while isinstance(cur, ast.Name):
        if cur.id == "self" and bound_self is not None:
            return bound_self
        if cur.id in seen:
            break
        seen.add(cur.id)
        if cur.id in local_ast and local_ast[cur.id] is not cur:
            cur = local_ast[cur.id]
            if isinstance(cur, ast.Await):
                cur = cur.value
            continue
        if cur.id in param_types:
            return param_types[cur.id]
        if cur.id in env:
            val = env[cur.id]
            if isinstance(val, type) or _is_walkable_object_instance(val, fn_module):
                return val
        break
    if isinstance(cur, ast.Attribute):
        base_owner = _resolve_receiver_owner(
            cur.value, env, local_ast, param_types, fn_module, bound_self,
            memos=memos, attr_log=attr_log, _depth=_depth + 1,
        )
        if base_owner is not None:
            eff_base = bound_self if isinstance(base_owner, super) else base_owner
            static_val = inspect.getattr_static(base_owner, cur.attr, _MISSING)
            if static_val is not _MISSING and static_val is not None:
                if attr_log is not None and not isinstance(base_owner, super):
                    attr_log.append((base_owner, cur.attr, static_val))
                if isinstance(static_val, type) or _is_walkable_object_instance(static_val, fn_module):
                    return static_val
            if eff_base is not None:
                owner_cls = eff_base if isinstance(eff_base, type) else type(eff_base)
                if _is_same_module_or_first_party_type(owner_cls, fn_module):
                    return _resolve_init_attr_owner(owner_cls, cur.attr, env, fn_module, memos=memos)
        return None
    if isinstance(cur, ast.Call):
        if (
            isinstance(cur.func, ast.Name)
            and cur.func.id == "super"
            and cur.func.id not in env
            and bound_self is not None
        ):
            cls = bound_self if isinstance(bound_self, type) else type(bound_self)
            if cur.args:
                arg0 = _resolve_ast_target(cur.args[0], env, attr_log=attr_log)
                if isinstance(arg0, type):
                    cls = arg0
            return super(cls, cls)
        inner_owner: object | None = None
        callee = _resolve_ast_target(cur.func, env, attr_log=attr_log)
        if isinstance(cur.func, ast.Attribute):
            inner_owner = _resolve_receiver_owner(
                cur.func.value, env, local_ast, param_types, fn_module, bound_self,
                memos=memos, attr_log=attr_log, _depth=_depth + 1,
            )
            if callee is None and inner_owner is not None:
                val = inspect.getattr_static(inner_owner, cur.func.attr, _MISSING)
                if val is _MISSING:
                    val = getattr(inner_owner, cur.func.attr, _MISSING)
                if val is not _MISSING:
                    callee = val
        elif callee is None and isinstance(cur.func, ast.Name):
            if cur.func.id in local_ast:
                callee = _resolve_ast_target(local_ast[cur.func.id], env, attr_log=attr_log)
            if callee is None and cur.func.id in param_types:
                callee = param_types[cur.func.id]
        if isinstance(callee, type):
            return callee
        if callable(callee):
            eff_inner = bound_self if isinstance(inner_owner, super) else inner_owner
            return _factory_return_type(callee, env, fn_module, memos=memos, bound_self=eff_inner)
    return None


def _iter_referenced_objects(
    root: object,
    *,
    max_depth: int = 16,
    fn_module: str | None = None,
) -> Iterator[object]:
    """Yield `root` plus nested Mapping/list/tuple/set/frozenset/partial/Enum/instance values; fail closed past `max_depth`."""
    seen: set[int] = set()
    stack: list[tuple[object, int]] = [(root, 0)]
    while stack:
        obj, depth = stack.pop()
        if obj is None or id(obj) in seen:
            continue
        seen.add(id(obj))
        yield obj
        children: list[object] = []
        if isinstance(obj, functools.partial):
            p_base, _, _ = _unwrap_runtime_partial(obj)
            if not (isinstance(p_base, type) and issubclass(p_base, (Response, StarletteHTTPException))):
                children.append(obj.func)
            for arg in obj.args or ():
                children.append(arg)
            for val in (obj.keywords or {}).values():
                children.append(val)
        elif _is_non_env_mapping(obj):
            try:
                items = tuple(obj.items())
            except Exception:  # noqa: BLE001
                items = ()
            for k, v in items:
                children.append(v)
                if callable(k):
                    children.append(k)
        elif isinstance(obj, (list, tuple, set, frozenset)):
            children.extend(obj)
        elif isinstance(obj, type) and issubclass(obj, enum.Enum):
            try:
                for member in obj:
                    children.append(member.value)
            except Exception:  # noqa: BLE001
                pass
        elif isinstance(obj, enum.Enum):
            children.append(obj.value)
        elif _is_walkable_object_instance(obj, fn_module):
            d = getattr(obj, "__dict__", None)
            if isinstance(d, dict):
                children.extend(d.values())
            else:
                for slot in getattr(type(obj), "__slots__", ()) or ():
                    if isinstance(slot, str):
                        sval = getattr(obj, slot, _MISSING)
                        if sval is not _MISSING:
                            children.append(sval)
        if children:
            if depth >= max_depth:
                yield _DEPTH_CAP_EXCEEDED
                continue
            for ch in children:
                stack.append((ch, depth + 1))


def _is_first_party_or_closure_callable(
    cand: object,
    fn_module: str | None,
    closure_ids: set[int],
) -> bool:
    if not callable(cand) or isinstance(cand, type) or inspect.isbuiltin(cand):
        return False
    base = cand.func if isinstance(cand, functools.partial) else cand
    if not callable(base) or isinstance(base, type) or inspect.isbuiltin(base):
        return False
    for h_layer, _ in _iter_callable_layers(base):
        h_mod = getattr(h_layer, "__module__", None) or ""
        if (
            (bool(fn_module) and h_mod == fn_module)
            or h_mod == "packages"
            or h_mod.startswith("packages.")
            or id(cand) in closure_ids
            or id(base) in closure_ids
            or id(h_layer) in closure_ids
        ):
            return True
    return False


def _inspect_single_layer(
    target: object,
    bound_self: object | None,
    *,
    active: set[tuple[int, int]],
    call_seen: set[tuple[int, int]],
    cycle_seen: set[tuple[int, int]] | None = None,
    require_source: bool,
    memo: dict[tuple[int, int], bool] | None,
    memos: _CensusMemos | None = None,
    pending_witnesses: dict[tuple[int, int], _LayerWitness] | None = None,
) -> tuple[bool, str | None, bool]:
    """Inspect one concrete callable layer (`target`, optional `bound_self`) with cycle-safe memoization."""
    visit_key = (id(target), id(bound_self) if bound_self is not None else 0)
    if memo is not None and visit_key in memo:
        return (memo[visit_key], None, False)
    if memos is not None and _validate_layer_witness(visit_key, memos):
        if memo is not None:
            memo[visit_key] = False
        return (False, None, False)
    if visit_key in active:
        return (False, None, True)
    if visit_key in call_seen:
        return (False, None, bool(cycle_seen and visit_key in cycle_seen))

    syntax, parse_err = _parse_callable_syntax(target)
    if syntax is None:
        if require_source:
            return (False, parse_err or "could not inspect callable source", False)
        return (False, None, False)

    active.add(visit_key)
    any_cycle = False
    track_witness = memos is not None and _is_cacheable_prod_function(target, bound_self)
    attr_log: list[tuple[object, str, object]] | None = [] if track_witness else None
    container_deps: list[tuple[object, object]] = []
    container_seen: set[int] = set()
    ext_ann_deps: list[tuple[object, object]] = []
    ext_ann_seen: set[int] = set()
    child_keys: list[tuple[int, int]] = []
    child_key_seen: set[tuple[int, int]] = set()
    witness_ok = track_witness
    ann_memo = memos.ann_memo if memos is not None else None
    try:
        if syntax.has_static_header_mutation:
            if memo is not None:
                memo[visit_key] = True
            return (True, None, False)

        env, local_import_names, local_ast, possible_values, local_response_classes, _ = (
            _collect_symbol_env(target, syntax.tree, bound_self=bound_self, syntax=syntax, attr_log=attr_log)
        )
        fn_module = getattr(target, "__module__", None)
        param_types = (
            _extract_param_types(target, env, fn_module, memos=memos)
            if syntax.has_attr_nodes
            else {}
        )
        closure_ids: set[int] = set()
        for cell in getattr(target, "__closure__", None) or ():
            try:
                closure_ids.add(id(cell.cell_contents))
            except ValueError:
                pass

        referenced_callables: list[tuple[object, object | None]] = []
        referenced_seen: set[tuple[int, int]] = set()
        checked_ref_keys: set[tuple[int, int, bool]] = set()
        ref_entries: list[tuple[object, object | None, bool]] = []
        non_value_node_ids = (
            syntax.param_ann_node_ids
            | syntax.return_ann_node_ids
            | syntax.call_func_node_ids
            | syntax.except_type_node_ids
        )

        # 0. Flag any direct reference to HTML-capable / value-passed `Response` or `HTTPException`
        #    classes, pre-constructed HTML-capable runtime constants, value-passed `functools.partial`,
        #    default-bound helpers/objects, descriptors (`@property`/`@cached_property`/`__get__`),
        #    or container/Enum/instance tables holding HTML responses / first-party helper callables.
        for node in syntax.name_and_attr_nodes:
            ref_raw = node.attr if isinstance(node, ast.Attribute) else node.id
            ref_canon = local_import_names.get(ref_raw, ref_raw)
            ref_owner: object | None = None
            ref_obj = _resolve_ast_target(node, env, attr_log=attr_log)
            if ref_obj is None and isinstance(node, ast.Attribute):
                raw_owner = _resolve_receiver_owner(
                    node.value, env, local_ast, param_types, fn_module, bound_self,
                    memos=memos, attr_log=attr_log,
                )
                if raw_owner is not None:
                    if isinstance(raw_owner, super):
                        val = getattr(raw_owner, node.attr, _MISSING)
                        ref_owner = bound_self
                    else:
                        val = inspect.getattr_static(raw_owner, node.attr, _MISSING)
                        if val is _MISSING:
                            val = getattr(raw_owner, node.attr, _MISSING)
                        if attr_log is not None:
                            attr_log.append((raw_owner, node.attr, val))
                        ref_owner = raw_owner
                    if val is not _MISSING:
                        ref_obj = val
            elif ref_obj is not None and isinstance(node, ast.Attribute):
                base_owner = _resolve_ast_target(node.value, env, attr_log=attr_log)
                if isinstance(base_owner, type):
                    ref_owner = base_owner
                elif _is_walkable_object_instance(base_owner, fn_module):
                    # Check for @property / @cached_property / custom descriptor on the instance's class.
                    static_desc = inspect.getattr_static(type(base_owner), node.attr, _MISSING)
                    if isinstance(static_desc, (property, functools.cached_property)):
                        ref_obj = static_desc
                        ref_owner = base_owner
            if ref_canon in {"HTMLResponse", "PlainTextResponse"}:
                if memo is not None:
                    memo[visit_key] = True
                return (True, None, False)
            if ref_obj is not None:
                is_value_ref = id(node) not in non_value_node_ids
                ref_entries.append((ref_obj, ref_owner, is_value_ref))

        for d_val in getattr(target, "__defaults__", None) or ():
            if d_val is not None:
                ref_entries.append((d_val, None, True))
        for d_val in (getattr(target, "__kwdefaults__", None) or {}).values():
            if d_val is not None:
                ref_entries.append((d_val, None, True))

        def _enqueue_ref_callable(fn_item: object, owner_item: object | None) -> None:
            if not callable(fn_item) or isinstance(fn_item, type) or inspect.isbuiltin(fn_item):
                return
            rc_key = (id(fn_item), id(owner_item) if owner_item is not None else 0)
            if rc_key not in referenced_seen:
                referenced_seen.add(rc_key)
                referenced_callables.append((fn_item, owner_item))

        for ref_obj, ref_owner, is_value_ref in ref_entries:
            ref_key = (id(ref_obj), id(ref_owner) if ref_owner is not None else 0, is_value_ref)
            if ref_key in checked_ref_keys:
                continue
            checked_ref_keys.add(ref_key)
            for item in _iter_referenced_objects(ref_obj, fn_module=fn_module):
                if item is _DEPTH_CAP_EXCEEDED:
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)
                if (
                    witness_ok
                    and (
                        _is_non_env_mapping(item)
                        or isinstance(item, (list, set))
                        or _is_walkable_object_instance(item, fn_module)
                    )
                    and id(item) not in container_seen
                ):
                    container_seen.add(id(item))
                    container_deps.append((item, _container_snapshot(item)))
                if (
                    (
                        isinstance(item, type)
                        and (
                            (issubclass(item, Response) and item not in _ALLOWED_BUILTIN_RESPONSE_CLASSES)
                            or (
                                issubclass(item, StarletteHTTPException)
                                and item not in _ALLOWED_BUILTIN_HTTP_EXCEPTION_CLASSES
                            )
                        )
                    )
                    or _runtime_instance_implies_html(item)
                ):
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)
                if (
                    isinstance(item, type)
                    and issubclass(item, (Response, StarletteHTTPException))
                    and (item is not ref_obj or is_value_ref)
                ):
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)
                if isinstance(item, functools.partial):
                    p_base, p_args, p_kw = _unwrap_runtime_partial(item)
                    if _partial_bindings_imply_html(p_args, p_kw):
                        if memo is not None:
                            memo[visit_key] = True
                        return (True, None, False)
                    if isinstance(p_base, type) and issubclass(p_base, (Response, StarletteHTTPException)):
                        if item is not ref_obj or is_value_ref:
                            if memo is not None:
                                memo[visit_key] = True
                            return (True, None, False)
                        if _partial_wraps_unpinned_response(p_base, p_args, p_kw):
                            if memo is not None:
                                memo[visit_key] = True
                            return (True, None, False)
                        if _check_response_call(
                            p_base,
                            p_base.__name__,
                            [],
                            [],
                            env,
                            local_ast,
                            partial_args=p_args,
                            partial_keywords=p_kw,
                        ):
                            if memo is not None:
                                memo[visit_key] = True
                            return (True, None, False)
                item_owner = ref_owner if item is ref_obj else None
                if isinstance(item, property):
                    if item.fget is not None:
                        _enqueue_ref_callable(item.fget, item_owner)
                elif isinstance(item, functools.cached_property):
                    if callable(item.func):
                        _enqueue_ref_callable(item.func, item_owner)
                elif (
                    not callable(item)
                    and not isinstance(item, type)
                    and _is_same_module_or_first_party_type(type(item), fn_module)
                    and hasattr(type(item), "__get__")
                ):
                    desc_get = getattr(type(item), "__get__", None)
                    if callable(desc_get):
                        _enqueue_ref_callable(desc_get, item)
                else:
                    _enqueue_ref_callable(item, item_owner)

        for node in syntax.call_nodes:
            # 2. Detect dynamic `setattr` / `delattr` mutating response/header/body attributes.
            if (
                isinstance(node.func, ast.Name)
                and node.func.id in {"setattr", "delattr"}
                and node.func.id not in env
                and len(node.args) >= 2
            ):
                ok_attr, attr_val = _resolve_const_str(node.args[1], env, local_ast)
                if not ok_attr or attr_val in _DYNAMIC_RESPONSE_MUTATION_ATTRS:
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)

            # 3. Unwrap inline or local-aliased `functools.partial(...)` calls before class checks.
            func_expr, call_args, call_keywords = _unwrap_ast_partial_call(node, env, local_ast, local_import_names)
            raw_name = func_expr.attr if isinstance(func_expr, ast.Attribute) else (
                func_expr.id if isinstance(func_expr, ast.Name) else None
            )
            canonical_name = local_import_names.get(raw_name, raw_name) if raw_name else None
            resolved = _resolve_ast_target(func_expr, env, attr_log=attr_log)

            # Handle instantiated/local/Depends-injected service method calls, `super()`, fluent chains, and `self.<method>()` hops.
            call_owner: object | None = None
            if isinstance(func_expr, ast.Attribute):
                owner_cand = _resolve_receiver_owner(
                    func_expr.value, env, local_ast, param_types, fn_module, bound_self,
                    memos=memos, attr_log=attr_log,
                )
                if owner_cand is not None:
                    if isinstance(owner_cand, super):
                        call_owner = bound_self
                        if resolved is None:
                            val = getattr(owner_cand, func_expr.attr, _MISSING)
                            if val is not _MISSING:
                                resolved = val
                    else:
                        call_owner = owner_cand
                        if resolved is None:
                            val = inspect.getattr_static(owner_cand, func_expr.attr, _MISSING)
                            if val is _MISSING:
                                val = getattr(owner_cand, func_expr.attr, _MISSING)
                            if attr_log is not None:
                                attr_log.append((owner_cand, func_expr.attr, val))
                            if val is not _MISSING:
                                resolved = val

            # Detect dynamic `type("LocalSub", (HTMLResponse|HTTPException,), ...)` construction.
            if (
                resolved is type
                or (isinstance(func_expr, ast.Name) and func_expr.id == "type" and func_expr.id not in env)
            ) and len(call_args) == 3:
                bases_arg = call_args[1]
                if isinstance(bases_arg, (ast.Tuple, ast.List)):
                    for b_elt in bases_arg.elts:
                        b_res = _resolve_ast_target(b_elt, env, attr_log=attr_log)
                        if isinstance(b_res, type) and issubclass(b_res, (Response, StarletteHTTPException)):
                            if memo is not None:
                                memo[visit_key] = True
                            return (True, None, False)

            # Check local `Response` / `HTTPException` subclasses across multi-hop local aliases.
            local_cls_name: str | None = None
            if isinstance(func_expr, ast.Name):
                cur_alias = func_expr.id
                seen_aliases: set[str] = set()
                while cur_alias not in seen_aliases:
                    seen_aliases.add(cur_alias)
                    if cur_alias in local_response_classes:
                        local_cls_name = cur_alias
                        break
                    next_alias = local_ast.get(cur_alias)
                    if isinstance(next_alias, ast.Name):
                        cur_alias = next_alias.id
                        continue
                    break
            if local_cls_name is not None:
                if local_response_classes[local_cls_name]:
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)
                if _check_response_call(
                    None,
                    None,
                    call_args,
                    call_keywords,
                    env,
                    local_ast,
                    force_response_check=True,
                ):
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)

            # Collect candidate runtime targets (handles multiply-assigned/chained/walrus/ternary callables).
            candidates: list[object] = []
            if resolved is not None:
                candidates.append(resolved)
            if isinstance(func_expr, ast.Name) and func_expr.id in possible_values:
                for cand in possible_values[func_expr.id]:
                    if cand is not None and all(cand is not existing for existing in candidates):
                        candidates.append(cand)

            if not candidates:
                if _check_response_call(None, canonical_name, call_args, call_keywords, env, local_ast):
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)
                continue

            for cand in candidates:
                p_args: tuple[object, ...] = ()
                p_kw: dict[str, object] = {}
                target_cand = cand
                if isinstance(cand, functools.partial):
                    target_cand, p_args, p_kw = _unwrap_runtime_partial(cand)
                    if _partial_bindings_imply_html(p_args, p_kw):
                        if memo is not None:
                            memo[visit_key] = True
                        return (True, None, False)

                if _check_response_call(
                    target_cand,
                    canonical_name if target_cand is cand else getattr(target_cand, "__name__", None),
                    call_args,
                    call_keywords,
                    env,
                    local_ast,
                    partial_args=p_args,
                    partial_keywords=p_kw,
                ):
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)

                # Trace callable helpers: check return annotations on ANY resolved callable, and recurse
                # into same-module, first-party (`packages.*`), bound-method/instance, instantiated-class,
                # and closure helpers across every wrapper layer.
                if (
                    callable(target_cand)
                    and not isinstance(target_cand, type)
                    and not inspect.isbuiltin(target_cand)
                ):
                    if _endpoint_annotation_declares_html(target_cand, memo=ann_memo):
                        if memo is not None:
                            memo[visit_key] = True
                        return (True, None, False)
                    if witness_ok and id(target_cand) not in ext_ann_seen:
                        ext_ann_seen.add(id(target_cand))
                        ext_ann_deps.append((target_cand, _annotations_snapshot(target_cand)))
                    cand_layers = _iter_callable_layers(target_cand)
                    should_recurse = False
                    for h_layer, _ in cand_layers:
                        h_mod = getattr(h_layer, "__module__", None) or ""
                        if (
                            h_mod == fn_module
                            or h_mod == "packages"
                            or h_mod.startswith("packages.")
                            or id(cand) in closure_ids
                            or id(target_cand) in closure_ids
                            or id(h_layer) in closure_ids
                        ):
                            should_recurse = True
                            break
                    if should_recurse:
                        if call_owner is not None:
                            for h_layer, h_self in cand_layers:
                                eff_self = h_self if h_self is not None else call_owner
                                sub_html, _, sub_cycle = _inspect_single_layer(
                                    h_layer,
                                    eff_self,
                                    active=active,
                                    call_seen=call_seen,
                                    cycle_seen=cycle_seen,
                                    require_source=False,
                                    memo=memo,
                                    memos=memos,
                                    pending_witnesses=pending_witnesses,
                                )
                                if sub_html:
                                    if memo is not None:
                                        memo[visit_key] = True
                                    return (True, None, False)
                                any_cycle = any_cycle or sub_cycle
                                if witness_ok:
                                    ck = (id(h_layer), id(eff_self) if eff_self is not None else 0)
                                    if ck != visit_key:
                                        if ck not in _PROD_LAYER_WITNESS_CACHE and (
                                            pending_witnesses is None or ck not in pending_witnesses
                                        ) and ck not in active:
                                            witness_ok = False
                                        elif ck not in child_key_seen:
                                            child_key_seen.add(ck)
                                            child_keys.append(ck)
                        else:
                            sub_html, _, sub_cycle = _inspect_endpoint_body_impl(
                                target_cand,
                                active=active,
                                call_seen=call_seen,
                                cycle_seen=cycle_seen,
                                require_source=False,
                                memo=memo,
                                memos=memos,
                                pending_witnesses=pending_witnesses,
                            )
                            if sub_html:
                                if memo is not None:
                                    memo[visit_key] = True
                                return (True, None, False)
                            any_cycle = any_cycle or sub_cycle
                            if witness_ok:
                                for h_layer, h_self in cand_layers:
                                    ck = (id(h_layer), id(h_self) if h_self is not None else 0)
                                    if ck == visit_key:
                                        continue
                                    if ck not in _PROD_LAYER_WITNESS_CACHE and (
                                        pending_witnesses is None or ck not in pending_witnesses
                                    ) and ck not in active:
                                        witness_ok = False
                                        break
                                    if ck not in child_key_seen:
                                        child_key_seen.add(ck)
                                        child_keys.append(ck)

        # Inspect every first-party / same-module / closure callable referenced anywhere in the
        # body (e.g., passed to `run_in_threadpool(render, ...)`, returned by a `Depends(...)`
        # factory, default-bound, or stored in a module/local Mapping/list/tuple/set table).
        for ref_fn, item_owner in referenced_callables:
            base_ref = ref_fn.func if isinstance(ref_fn, functools.partial) else ref_fn
            if _endpoint_annotation_declares_html(base_ref, memo=ann_memo):
                if memo is not None:
                    memo[visit_key] = True
                return (True, None, False)
            if witness_ok and id(base_ref) not in ext_ann_seen:
                ext_ann_seen.add(id(base_ref))
                ext_ann_deps.append((base_ref, _annotations_snapshot(base_ref)))
            if _is_first_party_or_closure_callable(ref_fn, fn_module, closure_ids):
                if item_owner is not None:
                    for h_layer, h_self in _iter_callable_layers(base_ref):
                        eff_self = h_self if h_self is not None else item_owner
                        sub_html, _, sub_cycle = _inspect_single_layer(
                            h_layer,
                            eff_self,
                            active=active,
                            call_seen=call_seen,
                            cycle_seen=cycle_seen,
                            require_source=False,
                            memo=memo,
                            memos=memos,
                            pending_witnesses=pending_witnesses,
                        )
                        if sub_html:
                            if memo is not None:
                                memo[visit_key] = True
                            return (True, None, False)
                        any_cycle = any_cycle or sub_cycle
                        if witness_ok:
                            ck = (id(h_layer), id(eff_self) if eff_self is not None else 0)
                            if ck != visit_key:
                                if ck not in _PROD_LAYER_WITNESS_CACHE and (
                                    pending_witnesses is None or ck not in pending_witnesses
                                ) and ck not in active:
                                    witness_ok = False
                                elif ck not in child_key_seen:
                                    child_key_seen.add(ck)
                                    child_keys.append(ck)
                else:
                    sub_html, _, sub_cycle = _inspect_endpoint_body_impl(
                        base_ref,
                        active=active,
                        call_seen=call_seen,
                        cycle_seen=cycle_seen,
                        require_source=False,
                        memo=memo,
                        memos=memos,
                        pending_witnesses=pending_witnesses,
                    )
                    if sub_html:
                        if memo is not None:
                            memo[visit_key] = True
                        return (True, None, False)
                    any_cycle = any_cycle or sub_cycle
                    if witness_ok:
                        for h_layer, h_self in _iter_callable_layers(base_ref):
                            ck = (id(h_layer), id(h_self) if h_self is not None else 0)
                            if ck == visit_key:
                                continue
                            if ck not in _PROD_LAYER_WITNESS_CACHE and (
                                pending_witnesses is None or ck not in pending_witnesses
                            ) and ck not in active:
                                witness_ok = False
                                break
                            if ck not in child_key_seen:
                                child_key_seen.add(ck)
                                child_keys.append(ck)

        call_seen.add(visit_key)
        if any_cycle and cycle_seen is not None:
            cycle_seen.add(visit_key)
        if memo is not None and not any_cycle:
            memo[visit_key] = False
        if witness_ok:
            gdict = getattr(target, "__globals__", None) or {}
            globals_deps = tuple(
                (name, gdict.get(name, _MISSING))
                for name in syntax.referenced_root_names
            )
            closure_deps = tuple(
                (cell, _cell_value(cell))
                for cell in (getattr(target, "__closure__", None) or ())
            )
            sys_mod_deps: list[tuple[str, object]] = []
            fn_mod_name = getattr(target, "__module__", None) or ""
            gdict_pkg = gdict.get("__package__")
            fn_pkg = gdict_pkg if isinstance(gdict_pkg, str) and gdict_pkg else (
                fn_mod_name.rsplit(".", 1)[0] if "." in fn_mod_name else fn_mod_name
            )
            for imp in syntax.imports:
                if isinstance(imp, ast.Import):
                    for alias in imp.names:
                        mname = alias.name if alias.asname else alias.name.split(".", 1)[0]
                        sys_mod_deps.append((mname, sys.modules.get(mname, _MISSING)))
                elif isinstance(imp, ast.ImportFrom):
                    if imp.level:
                        rel_name = "." * imp.level + (imp.module or "")
                        try:
                            base_mod = importlib.util.resolve_name(rel_name, fn_pkg)
                        except (ImportError, ValueError):
                            base_mod = None
                        if base_mod:
                            sys_mod_deps.append((base_mod, sys.modules.get(base_mod, _MISSING)))
                            for alias in imp.names:
                                if alias.name != "*":
                                    sub_mod = f"{base_mod}.{alias.name}"
                                    if sub_mod in sys.modules or not imp.module:
                                        sys_mod_deps.append((sub_mod, sys.modules.get(sub_mod, _MISSING)))
                    elif imp.module:
                        sys_mod_deps.append((imp.module, sys.modules.get(imp.module, _MISSING)))
                        for alias in imp.names:
                            if alias.name != "*":
                                sub_mod = f"{imp.module}.{alias.name}"
                                if sub_mod in sys.modules:
                                    sys_mod_deps.append((sub_mod, sys.modules.get(sub_mod, _MISSING)))
            # Deduplicate attr_log by (id(base), attr_name) preserving last observation.
            dedup_attrs: dict[tuple[int, str], tuple[object, str, object]] = {}
            for base_obj, aname, aval in (attr_log or ()):
                dedup_attrs[(id(base_obj), aname)] = (base_obj, aname, aval)
            witness = _LayerWitness(
                target=target,
                code=getattr(target, "__code__", None),
                wrapped=getattr(target, "__wrapped__", None),
                defaults_snap=_defaults_snapshot(target),
                ann_snap=_annotations_snapshot(target),
                globals_deps=globals_deps,
                closure_deps=closure_deps,
                sys_mod_deps=tuple(sys_mod_deps),
                attr_deps=tuple(dedup_attrs.values()),
                container_deps=tuple(container_deps),
                ext_ann_deps=tuple(ext_ann_deps),
                child_keys=tuple(child_keys),
            )
            if not any_cycle:
                _PROD_LAYER_WITNESS_CACHE[visit_key] = witness
                if memos is not None:
                    memos.validated_ok.add(visit_key)
            elif pending_witnesses is not None:
                pending_witnesses[visit_key] = witness
        return (False, None, any_cycle)
    finally:
        active.discard(visit_key)


def _inspect_endpoint_body_impl(
    fn: object,
    *,
    active: set[tuple[int, int]],
    call_seen: set[tuple[int, int]],
    cycle_seen: set[tuple[int, int]] | None = None,
    require_source: bool,
    memo: dict[tuple[int, int], bool] | None,
    memos: _CensusMemos | None = None,
    pending_witnesses: dict[tuple[int, int], _LayerWitness] | None = None,
) -> tuple[bool, str | None, bool]:
    """Walk and inspect EVERY decorator/wrapper layer along `__wrapped__` with cycle-safe memoization."""
    if fn is None or not callable(fn):
        return (False, "endpoint is not callable" if require_source else None, False)

    if isinstance(fn, type) and issubclass(fn, (Response, StarletteHTTPException)):
        return (True, None, False)

    if isinstance(fn, functools.partial):
        base_fn, p_args, p_kw = _unwrap_runtime_partial(fn)
        if _partial_bindings_imply_html(p_args, p_kw):
            return (True, None, False)
        if isinstance(base_fn, type) and issubclass(base_fn, (Response, StarletteHTTPException)):
            return (True, None, False)

    layers = _iter_callable_layers(fn)
    if not layers:
        return (False, "endpoint is not inspectable" if require_source else None, False)

    any_cycle = False
    first_err: str | None = None
    for layer_target, layer_self in layers:
        sub_html, sub_err, sub_cycle = _inspect_single_layer(
            layer_target,
            layer_self,
            active=active,
            call_seen=call_seen,
            cycle_seen=cycle_seen,
            require_source=require_source,
            memo=memo,
            memos=memos,
            pending_witnesses=pending_witnesses,
        )
        if sub_html:
            return (True, None, False)
        if sub_err is not None and first_err is None:
            first_err = sub_err
        any_cycle = any_cycle or sub_cycle
    return (False, first_err, any_cycle)


def _inspect_endpoint_body(
    fn: object,
    *,
    visited: set[tuple[int, int]] | None = None,
    require_source: bool = True,
    memo: dict[tuple[int, int], bool] | None = None,
    memos: _CensusMemos | None = None,
) -> tuple[bool, str | None]:
    """Return `(returns_html, inspect_error)` for `fn`, first-party helpers, and closure/method calls.

    When `require_source=True` (for the endpoint or dependency itself), failure
    to inspect Python source fails closed with a non-None `inspect_error`.
    """
    active = set() if visited is None else visited
    call_seen: set[tuple[int, int]] = set()
    cycle_seen: set[tuple[int, int]] = set()
    pending_witnesses: dict[tuple[int, int], _LayerWitness] | None = {} if memos is not None else None
    eff_memo = memo if memo is not None else (memos.body_memo if memos is not None else None)
    returns_html, inspect_err, _ = _inspect_endpoint_body_impl(
        fn,
        active=active,
        call_seen=call_seen,
        cycle_seen=cycle_seen,
        require_source=require_source,
        memo=eff_memo,
        memos=memos,
        pending_witnesses=pending_witnesses,
    )
    if not returns_html and inspect_err is None and not active:
        if eff_memo is not None:
            for key in call_seen:
                eff_memo[key] = False
        if pending_witnesses and memos is not None:
            # Commit witnesses for closed cyclic SCCs only when every child key is present.
            all_known = set(_PROD_LAYER_WITNESS_CACHE) | set(pending_witnesses)
            for key, w in pending_witnesses.items():
                if all(ck in all_known for ck in w.child_keys):
                    _PROD_LAYER_WITNESS_CACHE[key] = w
                    memos.validated_ok.add(key)
    return (returns_html, inspect_err)


def _endpoint_body_returns_html(fn, *, visited: set[tuple[int, int]] | None = None) -> bool:
    """Statically inspect `fn` and first-party/closure helpers for HTML/broad-media Response construction."""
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
    """Verify `app.build_middleware_stack` and (if built) `app.middleware_stack` are unmodified."""
    violations: list[str] = []
    build_fn = getattr(app, "build_middleware_stack", None)
    build_self = getattr(build_fn, "__self__", None)
    build_func = getattr(build_fn, "__func__", build_fn)
    if (
        build_self is not app
        or build_func not in (FastAPI.build_middleware_stack, Starlette.build_middleware_stack)
    ):
        b_id = _callable_ident(build_func)
        violations.append(
            f"forbidden app.build_middleware_stack override: {b_id[0]}.{b_id[1]}"
        )

    stack = getattr(app, "middleware_stack", None)
    if stack is None:
        return violations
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


def _audit_lifespan_context(ctx: object, *, seen: set[int] | None = None) -> list[str]:
    """Verify `lifespan_context` is an unmodified default/merged-default Starlette/FastAPI lifespan with no startup hooks."""
    if seen is None:
        seen = set()
    if ctx is None:
        return ["forbidden app.router.lifespan_context=None"]
    if id(ctx) in seen:
        return ["forbidden cyclic app.router.lifespan_context"]
    seen.add(id(ctx))
    if isinstance(ctx, (FastAPIDefaultLifespan, StarletteDefaultLifespan)):
        startup = list(getattr(getattr(ctx, "router", None), "on_startup", ()) or ())
        if startup:
            names = [f"{_callable_ident(fn)[0]}.{_callable_ident(fn)[1]}" for fn in startup]
            return [f"forbidden lifespan router.on_startup handlers: {names}"]
        return []
    wrapped = getattr(ctx, "__wrapped__", ctx)
    w_id = _callable_ident(wrapped)
    if w_id == ("fastapi.routing", "_merge_lifespan_context.<locals>.merged_lifespan"):
        code = getattr(wrapped, "__code__", None)
        closure = getattr(wrapped, "__closure__", None)
        if code is not None and closure is not None:
            cells = {}
            for name, cell in zip(code.co_freevars, closure):
                try:
                    cells[name] = cell.cell_contents
                except ValueError:
                    pass
            if "original_context" in cells and "nested_context" in cells:
                violations = _audit_lifespan_context(cells["original_context"], seen=seen)
                violations.extend(_audit_lifespan_context(cells["nested_context"], seen=seen))
                return violations
    return [f"forbidden custom lifespan_context: {w_id[0]}.{w_id[1]}"]


def _audit_non_route_seams(app: FastAPI) -> list[str]:
    violations: list[str] = []
    if bool(getattr(app, "debug", False)):
        violations.append(
            "forbidden app.debug=True — Starlette ServerErrorMiddleware serves 500 text/html tracebacks"
        )
    dep_overrides = getattr(app, "dependency_overrides", None) or {}
    if dep_overrides:
        override_names = sorted(
            f"{_callable_ident(k)[0]}.{_callable_ident(k)[1]}->{_callable_ident(v)[0]}.{_callable_ident(v)[1]}"
            for k, v in dep_overrides.items()
        )
        violations.append(f"forbidden non-empty app.dependency_overrides: {override_names}")
    app_call = getattr(type(app), "__call__", None)
    if app_call not in (FastAPI.__call__, Starlette.__call__):
        c_id = _callable_ident(app_call)
        violations.append(f"forbidden app.__call__ override: {c_id[0]}.{c_id[1]}")
    router_call = getattr(type(app.router), "__call__", None)
    if router_call not in (APIRouter.__call__, Router.__call__):
        rc_id = _callable_ident(router_call)
        violations.append(f"forbidden app.router.__call__ override: {rc_id[0]}.{rc_id[1]}")
    router_dict = getattr(app.router, "__dict__", {})
    router_lifespan = getattr(type(app.router), "lifespan", None)
    if "lifespan" in router_dict or router_lifespan is not Router.lifespan:
        rl_fn = router_dict.get("lifespan", router_lifespan)
        rl_id = _callable_ident(getattr(rl_fn, "__func__", rl_fn))
        violations.append(f"forbidden app.router.lifespan override: {rl_id[0]}.{rl_id[1]}")
    if hasattr(APIRouter, "_match_low_priority"):
        router_mlp = getattr(type(app.router), "_match_low_priority", None)
        if "_match_low_priority" in router_dict or router_mlp is not APIRouter._match_low_priority:
            rm_fn = router_dict.get("_match_low_priority", router_mlp)
            rm_id = _callable_ident(getattr(rm_fn, "__func__", rm_fn))
            violations.append(f"forbidden app.router._match_low_priority override: {rm_id[0]}.{rm_id[1]}")
    startup_hooks = list(getattr(app.router, "on_startup", ()) or ())
    if startup_hooks:
        s_names = [f"{_callable_ident(fn)[0]}.{_callable_ident(fn)[1]}" for fn in startup_hooks]
        violations.append(f"forbidden app.router.on_startup handlers: {s_names}")
    violations.extend(_audit_lifespan_context(getattr(app.router, "lifespan_context", None)))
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


def _join_route_prefixes(outer: str, inner: str) -> str:
    if not outer:
        return inner
    if not inner:
        return outer
    return f"{outer.rstrip('/')}/{inner.lstrip('/')}"


def _iter_route_entries(
    routes,
    router_prefix: str = "",
) -> Iterator[tuple[RouteContext, str]]:
    """Yield `(RouteContext, full_enclosing_router_prefix)` in exact Starlette dispatch order."""
    for route in routes:
        if isinstance(route, RouteContext):
            yield route, router_prefix
            continue
        if hasattr(route, "effective_candidates") and hasattr(route, "original_router"):
            include_ctx = getattr(route, "include_context", None)
            if include_ctx is not None:
                # FastAPI's `_IncludedRouter.include_context.prefix` already accumulates all outer
                # `include_router` and `APIRouter(prefix=...)` prefixes up to this router.
                inc_prefix = getattr(include_ctx, "prefix", "") or ""
            else:
                inc_prefix = router_prefix
            own_prefix = getattr(getattr(route, "original_router", None), "prefix", "") or ""
            next_prefix = _join_route_prefixes(inc_prefix, own_prefix)
            for cand in route.effective_candidates():
                if hasattr(cand, "effective_candidates") and hasattr(cand, "original_router"):
                    yield from _iter_route_entries([cand], next_prefix)
                else:
                    yield RouteContext(cand.original_route, cand), next_prefix
            continue
        yield RouteContext(route), router_prefix


def _reconstruct_mount_path(ctx: RouteContext, orig: Mount, router_prefix: str) -> tuple[str, str | None]:
    """Return `(display_path, effective_path_if_different)` preserving parent router prefixes without duplication."""
    starlette_route = getattr(ctx._route_context, "starlette_route", None)
    effective = (
        getattr(starlette_route, "path", None)
        or ctx.path
        or getattr(orig, "path", None)
        or ""
    )
    orig_path = getattr(orig, "path", None) or ""
    if router_prefix:
        full = _join_route_prefixes(router_prefix, orig_path) if orig_path else router_prefix
        if effective and effective != full:
            return full, effective
        return full, None
    return effective, None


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


_TOP_ROUTE_OPENAPI_CACHE: dict[object, dict[tuple[str, str], bool]] = {}


def _freeze_schema_obj(obj: object, *, _seen: set[int] | None = None) -> tuple[object, bool]:
    """Return `(hashable_snapshot, must_fallback)` for OpenAPI metadata; bails out on `$ref` or opaque objects."""
    if obj is None or isinstance(obj, (bool, int, float, str, bytes)):
        return (obj, False)
    if isinstance(obj, type):
        return (("type", id(obj), getattr(obj, "media_type", None)), False)
    if _seen is None:
        _seen = set()
    obj_id = id(obj)
    if obj_id in _seen:
        return (None, True)
    if isinstance(obj, dict):
        _seen.add(obj_id)
        try:
            items: list[tuple[object, object]] = []
            for k, v in obj.items():
                if k == "$ref":
                    return (None, True)
                fk, bk = _freeze_schema_obj(k, _seen=_seen)
                if bk:
                    return (None, True)
                fv, bv = _freeze_schema_obj(v, _seen=_seen)
                if bv:
                    return (None, True)
                items.append((fk, fv))
            items.sort(key=lambda pair: repr(pair[0]))
            return (("dict", tuple(items)), False)
        finally:
            _seen.discard(obj_id)
    if isinstance(obj, (list, tuple)):
        _seen.add(obj_id)
        try:
            elts: list[object] = []
            for item in obj:
                fi, bi = _freeze_schema_obj(item, _seen=_seen)
                if bi:
                    return (None, True)
                elts.append(fi)
            return ((type(obj).__name__, tuple(elts)), False)
        finally:
            _seen.discard(obj_id)
    if isinstance(obj, (set, frozenset)):
        _seen.add(obj_id)
        try:
            elts_s: list[object] = []
            for item in obj:
                fi, bi = _freeze_schema_obj(item, _seen=_seen)
                if bi:
                    return (None, True)
                elts_s.append(fi)
            elts_s.sort(key=repr)
            return (("set", tuple(elts_s)), False)
        finally:
            _seen.discard(obj_id)
    return (None, True)


def _top_route_openapi_fingerprint(
    top_route: object,
) -> tuple[object | None, list[tuple[str, str]], bool]:
    """Return `(fingerprint_or_None, [(path_format, method), ...], all_prod)` for one top-level `app.routes` item."""
    api_sigs: list[object] = []
    op_keys: list[tuple[str, str]] = []
    all_prod = True
    for ctx, _ in _iter_route_entries([top_route]):
        orig = ctx.original_route
        if type(orig) is not APIRoute:
            continue
        ep = orig.endpoint
        ep_mod = getattr(ep, "__module__", None) or ""
        if not ((ep_mod == "packages" or ep_mod.startswith("packages.")) and not ep_mod.startswith("packages.spine.tests.")):
            all_prod = False
        rc = getattr(ctx, "response_class", None)
        if isinstance(rc, DefaultPlaceholder):
            rc = rc.value
        rc_sig = (id(rc), getattr(rc, "media_type", None)) if isinstance(rc, type) else (None, None)
        if rc is not None and not isinstance(rc, type):
            return (None, [], False)
        f_ctx_resp, b1 = _freeze_schema_obj(getattr(ctx, "responses", None))
        f_orig_resp, b2 = _freeze_schema_obj(getattr(orig, "responses", None))
        f_ctx_extra, b3 = _freeze_schema_obj(getattr(ctx, "openapi_extra", None))
        f_orig_extra, b4 = _freeze_schema_obj(getattr(orig, "openapi_extra", None))
        if b1 or b2 or b3 or b4:
            return (None, [], False)
        methods = tuple(sorted(m for m in (ctx.methods or ()) if m != "HEAD"))
        path_fmt = ctx.path_format or ctx.path or ""
        for m in methods:
            op_keys.append((path_fmt, m))
        api_sigs.append((
            id(orig),
            ctx.path,
            path_fmt,
            methods,
            bool(getattr(ctx, "include_in_schema", True)),
            bool(getattr(orig, "include_in_schema", True)),
            rc_sig,
            id(getattr(orig, "response_model", None)),
            id(ep),
            getattr(ep, "__code__", None),
            _annotations_snapshot(ep),
            f_ctx_resp,
            f_orig_resp,
            f_ctx_extra,
            f_orig_extra,
        ))
    return (tuple(api_sigs), op_keys, all_prod)


def _build_schema_html_lookup(app: FastAPI) -> tuple[dict, dict[tuple[str, str], bool] | None]:
    """Return `(full_schema, incremental_schema_html_map)` using incremental per-route OpenAPI when stock."""
    def _run_full_openapi() -> dict:
        saved_schema = app.openapi_schema
        app.openapi_schema = None
        try:
            return app.openapi()
        finally:
            app.openapi_schema = saved_schema

    openapi_fn = getattr(app, "openapi", None)
    is_stock_openapi = (
        openapi_fn is api._openapi
        or (
            inspect.ismethod(openapi_fn)
            and openapi_fn.__self__ is app
            and openapi_fn.__func__ is FastAPI.openapi
        )
    )
    default_rc = getattr(app, "default_response_class", None)
    if default_rc is None:
        default_rc = getattr(getattr(app, "router", None), "default_response_class", None)
    if isinstance(default_rc, DefaultPlaceholder):
        default_rc = default_rc.value
    has_app_responses = bool(getattr(app, "responses", None)) or bool(
        getattr(getattr(app, "router", None), "responses", None)
    )
    has_webhooks = bool(getattr(getattr(app, "webhooks", None), "routes", None))
    if not is_stock_openapi or has_app_responses or default_rc is not JSONResponse or has_webhooks:
        return (_run_full_openapi(), None)

    per_top: list[tuple[object, object, list[tuple[str, str]], bool]] = []
    seen_ops: set[tuple[str, str]] = set()
    uncached: list[tuple[object, object, list[tuple[str, str]], bool]] = []
    for top_route in app.routes:
        fp, op_keys, all_prod = _top_route_openapi_fingerprint(top_route)
        if fp is None:
            return (_run_full_openapi(), None)
        for op_key in op_keys:
            if op_key in seen_ops:
                return (_run_full_openapi(), None)
            seen_ops.add(op_key)
        item = (top_route, fp, op_keys, all_prod)
        per_top.append(item)
        if op_keys and fp not in _TOP_ROUTE_OPENAPI_CACHE:
            uncached.append(item)

    if len(uncached) > 8:
        full_schema = _run_full_openapi()
        for _, fp, op_keys, all_prod in uncached:
            if all_prod:
                _TOP_ROUTE_OPENAPI_CACHE[fp] = {
                    (pf, m): _schema_declares_html(full_schema, pf, m)
                    for pf, m in op_keys
                }
        return (full_schema, None)

    schema_html_map: dict[tuple[str, str], bool] = {}
    for top_route, fp, op_keys, all_prod in per_top:
        if not op_keys:
            continue
        cached = _TOP_ROUTE_OPENAPI_CACHE.get(fp)
        if cached is not None:
            schema_html_map.update(cached)
            continue
        sub_schema = get_openapi(
            title=app.title,
            version=app.version,
            openapi_version=app.openapi_version,
            routes=[top_route],
        )
        sub_map = {
            (pf, m): _schema_declares_html(sub_schema, pf, m)
            for pf, m in op_keys
        }
        if all_prod:
            _TOP_ROUTE_OPENAPI_CACHE[fp] = sub_map
        schema_html_map.update(sub_map)
    return ({}, schema_html_map)


def _audit_api_route_dispatch(orig: APIRoute, path: str) -> str | None:
    """Reject post-construction replacement of `APIRoute.app`, `APIRoute.handle`, or `get_route_handler`."""
    if "handle" in orig.__dict__ or getattr(orig.handle, "__func__", None) is not APIRoute.handle:
        return f"forbidden APIRoute.handle override on {path}"
    if "get_route_handler" in orig.__dict__:
        return f"forbidden APIRoute.get_route_handler override on {path}"
    app_fn = getattr(orig, "app", None)
    app_ident = _callable_ident(app_fn)
    if app_ident not in {
        ("fastapi.routing", "request_response.<locals>.app"),
        ("starlette.routing", "request_response.<locals>.app"),
    }:
        return f"forbidden APIRoute.app override on {path} (app={app_ident!r})"
    code = getattr(app_fn, "__code__", None)
    closure = getattr(app_fn, "__closure__", None)
    inner_fn = None
    if code is not None and closure is not None:
        for var_name, cell in zip(code.co_freevars, closure):
            if var_name in {"f", "func"}:
                try:
                    inner_fn = cell.cell_contents
                except ValueError:
                    inner_fn = None
                break
    if _callable_ident(inner_fn) != ("fastapi.routing", "get_request_handler.<locals>.app"):
        return f"forbidden APIRoute.app handler override on {path} (handler={_callable_ident(inner_fn)!r})"
    inner_code = getattr(inner_fn, "__code__", None)
    inner_closure = getattr(inner_fn, "__closure__", None)
    bound_dep = _MISSING
    if inner_code is not None and inner_closure is not None:
        for var_name, cell in zip(inner_code.co_freevars, inner_closure):
            if var_name == "dependant":
                try:
                    bound_dep = cell.cell_contents
                except ValueError:
                    bound_dep = _MISSING
                break
    if bound_dep is not orig.dependant:
        return f"forbidden APIRoute.app dependant mismatch on {path}"
    return None


def html_route_inventory(app: FastAPI) -> tuple[set[tuple[str, str]], list[str]]:
    """Return `(observed_html_routes, violations)` for `app`, failing closed on unknown shapes."""
    schema, schema_html_map = _build_schema_html_lookup(app)

    observed_html: set[tuple[str, str]] = set()
    seen_api_routes: set[tuple[str, str]] = set()
    enrolled_entries: list[tuple[int, str, str, RouteContext]] = []
    violations: list[str] = []
    memos = _CensusMemos()
    body_memo = memos.body_memo
    ann_memo = memos.ann_memo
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
            dispatch_err = _audit_api_route_dispatch(orig, path)
            if dispatch_err is not None:
                violations.append(dispatch_err)
            if _is_allowed_spa_catchall(app, ctx, orig, methods, path):
                spa_routes += 1
                if spa_routes > 1:
                    violations.append(f"duplicate SPA catch-all route at {path!r}")
                continue
            live_html = (
                _live_declares_html(ctx, schema)
                or _endpoint_annotation_declares_html(orig.endpoint, memo=ann_memo)
            )
            inspect_err: str | None = None
            if not live_html:
                body_html, inspect_err = _inspect_endpoint_body(
                    orig.endpoint, require_source=True, memo=body_memo, memos=memos
                )
                dep_html = False
                if not body_html:
                    dep_seen: set[int] = set()
                    for dep_root in (getattr(ctx, "dependant", None), getattr(orig, "dependant", None)):
                        for dep_call in _iter_dependant_calls(dep_root):
                            if id(dep_call) in dep_seen:
                                continue
                            dep_seen.add(id(dep_call))
                            if _endpoint_annotation_declares_html(dep_call, memo=ann_memo):
                                dep_html = True
                                break
                            d_html, d_err = _inspect_endpoint_body(
                                dep_call, require_source=True, memo=body_memo, memos=memos
                            )
                            if d_html:
                                dep_html = True
                                break
                            if d_err is not None and inspect_err is None:
                                inspect_err = f"dependency {getattr(dep_call, '__qualname__', dep_call)!r}: {d_err}"
                        if dep_html:
                            break
                live_html = body_html or dep_html
            for provider in (
                getattr(ctx, "dependency_overrides_provider", None),
                getattr(orig, "dependency_overrides_provider", None),
            ):
                if provider is not None and provider is not app and getattr(provider, "dependency_overrides", None):
                    violations.append(
                        f"forbidden non-empty route dependency_overrides_provider on {path}"
                    )
                    break
            for method in sorted(methods):
                pair = (method, path)
                if pair in seen_api_routes:
                    violations.append(f"duplicate APIRoute {method} {path} shadows an existing route")
                else:
                    seen_api_routes.add(pair)
                if pair in ENROLLED_HTML_ROUTES:
                    enrolled_entries.append((entry_idx, method, path, ctx))
                schema_html = (
                    schema_html_map.get((ctx.path_format or path, method), False)
                    if schema_html_map is not None
                    else _schema_declares_html(schema, ctx.path_format, method)
                )
                declares_html = live_html or schema_html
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
    saved_dep_overrides = dict(app.dependency_overrides)
    saved_on_startup = list(app.router.on_startup)
    saved_lifespan = app.router.lifespan_context
    saved_default = app.router.default
    saved_router_mw = app.router.middleware_stack
    has_build_mw = "build_middleware_stack" in app.__dict__
    saved_build_mw = app.__dict__.get("build_middleware_stack")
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
        app.dependency_overrides.clear()
        app.dependency_overrides.update(saved_dep_overrides)
        app.router.on_startup[:] = saved_on_startup
        app.router.lifespan_context = saved_lifespan
        app.router.default = saved_default
        app.router.middleware_stack = saved_router_mw
        if has_build_mw:
            app.__dict__["build_middleware_stack"] = saved_build_mw
        else:
            app.__dict__.pop("build_middleware_stack", None)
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

        # Case C (R3 [P2] #2): 4-level nested routers mixing APIRouter(prefix=...) and
        # include_router(..., prefix=...) must NOT duplicate intermediate path segments.
        with _restored_routes(api.app):
            r4 = APIRouter(prefix="/l4")
            r4.routes.append(Mount("/docs", app=sub, name="fictional-docs-c"))
            r3 = APIRouter(prefix="/l3")
            r3.include_router(r4, prefix="/i4")
            r2 = APIRouter(prefix="/l2")
            r2.include_router(r3, prefix="/i3")
            r1 = APIRouter(prefix="/l1")
            r1.include_router(r2, prefix="/i2")
            scratch_c = FastAPI()
            scratch_c.include_router(r1, prefix="/i1")
            _insert_before_catchall(api.app, scratch_c.router.routes[-1])
            _, violations = html_route_inventory(api.app)
        self.assertTrue(
            any(
                "forbidden Mount at '/i1/l1/i2/l2/i3/l3/i4/l4/docs'" in v
                and "effective='/i1/l1/i2/l2/i3/l3/i4/docs'" in v
                for v in violations
            ),
            violations,
        )

        # Case D: 4-level pure APIRouter(prefix=...) nesting also preserves exact segments.
        with _restored_routes(api.app):
            p4 = APIRouter(prefix="/d")
            p4.routes.append(Mount("/docs", app=sub, name="fictional-docs-d"))
            p3 = APIRouter(prefix="/c")
            p3.include_router(p4)
            p2 = APIRouter(prefix="/b")
            p2.include_router(p3)
            p1 = APIRouter(prefix="/a")
            p1.include_router(p2)
            scratch_d = FastAPI()
            scratch_d.include_router(p1)
            _insert_before_catchall(api.app, scratch_d.router.routes[-1])
            _, violations = html_route_inventory(api.app)
        self.assertTrue(
            any(
                "forbidden Mount at '/a/b/c/d/docs'" in v
                and "effective='/a/b/c/docs'" in v
                for v in violations
            ),
            violations,
        )

    def test_post_construction_mutations_unpinned_response_class_and_fail_closed_headers_are_refused(self):
        # Cures R3 [P1] #1: post-construction Response/header mutations, injected `response: Response`
        # (direct and via Depends), unpinned `response_class=Response`, and fail-closed
        # Response/StreamingResponse/headers AST checks (with zero false positives on safe routes).
        tmp_dir = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        bin_file = tmp_dir / "fictional.bin"
        bin_file.write_bytes(b"<!doctype html><main><h1>Mutated File</h1></main>")

        # 0. Safe machine routes with pinned media_type, safe static Headers, or RedirectResponse stay clean.
        scratch_ok = FastAPI()

        @scratch_ok.get("/api/fictional-safe-headers")
        def safe_headers():
            hdrs = Headers({"X-Fictional": "1"})
            return Response(b"ok", media_type="application/octet-stream", headers=hdrs)

        @scratch_ok.get("/api/fictional-safe-redirect", response_class=RedirectResponse)
        def safe_redirect() -> RedirectResponse:
            return RedirectResponse("/healthz", status_code=303)

        for idx in (-2, -1):
            with _restored_routes(api.app):
                _insert_before_catchall(api.app, scratch_ok.router.routes[idx])
                _, violations = html_route_inventory(api.app)
                self.assertEqual(violations, [], violations)

        scratch = FastAPI()

        # 1. Post-construction header subscript mutation on pinned FileResponse.
        @scratch.get("/api/fictional-mut-file-headers")
        def mut_file_headers():
            resp = FileResponse(bin_file, media_type="application/octet-stream")
            resp.headers["content-type"] = "text/html; charset=utf-8"
            return resp

        # 2. Post-construction headers.append on JSONResponse.
        @scratch.get("/api/fictional-mut-json-append")
        def mut_json_append():
            resp = JSONResponse({"ok": True})
            del resp.headers["content-type"]
            resp.headers.append("content-type", "text/html; charset=utf-8")
            return resp

        # 3. Post-construction media_type mutation + init_headers().
        @scratch.get("/api/fictional-mut-media-init")
        def mut_media_init():
            resp = Response("<h1>Init Headers</h1>", media_type="application/octet-stream")
            resp.media_type = "text/html"
            resp.init_headers()
            return resp

        # 4. Post-construction headers.update and headers.setdefault via local alias.
        @scratch.get("/api/fictional-mut-alias-update")
        def mut_alias_update():
            resp = Response("<h1>Alias Update</h1>", media_type="application/octet-stream")
            hdrs = resp.headers
            hdrs.update({"content-type": "text/html; charset=utf-8"})
            return resp

        # 5. Unpinned `response_class=Response` with injected `response: Response`.
        @scratch.get("/api/fictional-unpinned-rc", response_class=Response)
        def unpinned_rc(response: Response):
            response.headers["content-type"] = "text/html; charset=utf-8"
            return "<h1>Unpinned RC</h1>"

        # 6. Injected `response: Response` mutated inside a FastAPI `Depends(...)` dependency
        #    (both with `response_class=Response` serving pure text/html AND default JSONResponse).
        def _html_header_dep(response: Response) -> None:
            response.headers["content-type"] = "text/html; charset=utf-8"

        @scratch.get("/api/fictional-unpinned-rc-depends", response_class=Response)
        def unpinned_rc_depends(_: None = Depends(_html_header_dep)):
            return "<h1>Unpinned RC Depends</h1>"

        @scratch.get("/api/fictional-depends-mut")
        def depends_mut(_: None = Depends(_html_header_dep)):
            return "<h1>Depends Mut</h1>"

        # 7. `ast.AnnAssign` media_type, dynamic param/helper media_type, reassigned local, and **kwargs.
        def _get_html_mt() -> str:
            return "text/html"

        @scratch.get("/api/fictional-ann-mt")
        def ann_mt():
            mt: str = "text/html"
            return Response("<h1>AnnAssign MT</h1>", media_type=mt)

        @scratch.get("/api/fictional-param-mt")
        def param_mt(mt: str = "text/html"):
            return Response("<h1>Param MT</h1>", media_type=mt)

        @scratch.get("/api/fictional-helper-mt")
        def helper_mt():
            return Response("<h1>Helper MT</h1>", media_type=_get_html_mt())

        @scratch.get("/api/fictional-reassigned-mt")
        def reassigned_mt(flag: bool = True):
            mt = "text/html"
            if not flag:
                mt = "application/json"
            return Response("<h1>Reassigned MT</h1>", media_type=mt)

        @scratch.get("/api/fictional-starred-response")
        def starred_response():
            kw = {"media_type": "text/html"}
            return Response("<h1>Starred Response</h1>", **kw)

        @scratch.get("/api/fictional-starred-stream")
        def starred_stream():
            kw = {"media_type": "text/html"}
            return StreamingResponse(iter([b"<h1>Starred Stream</h1>"]), **kw)

        # 8. Fail-closed `_headers_ast_implies_html`: Headers, MutableHeaders, helper call,
        #    AnnAssign dict, dynamic key, and mutated local dict.
        def _build_html_headers() -> dict[str, str]:
            return {"Content-Type": "text/html; charset=utf-8"}

        @scratch.get("/api/fictional-hdr-headers-ctor")
        def hdr_headers_ctor():
            return Response("<h1>Headers Ctor</h1>", headers=Headers({"Content-Type": "text/html; charset=utf-8"}))

        @scratch.get("/api/fictional-hdr-mutable-ctor")
        def hdr_mutable_ctor():
            return Response("<h1>MutableHeaders</h1>", headers=MutableHeaders({"Content-Type": "text/html"}))

        @scratch.get("/api/fictional-hdr-helper")
        def hdr_helper():
            return Response("<h1>Headers Helper</h1>", headers=_build_html_headers())

        @scratch.get("/api/fictional-hdr-ann-dict")
        def hdr_ann_dict():
            h: dict[str, str] = {"Content-Type": "text/html; charset=utf-8"}
            return Response("<h1>AnnAssign Dict</h1>", headers=h)

        @scratch.get("/api/fictional-hdr-dynamic-key")
        def hdr_dynamic_key(key: str = "Content-Type"):
            return Response("<h1>Dynamic Key</h1>", headers={key: "text/html; charset=utf-8"})

        @scratch.get("/api/fictional-hdr-mutated-dict")
        def hdr_mutated_dict():
            h: dict[str, str] = {}
            h["Content-Type"] = "text/html; charset=utf-8"
            return Response("<h1>Mutated Dict</h1>", headers=h)

        test_routes = [r for r in scratch.router.routes if getattr(r, "path", "").startswith("/api/fictional-")]
        self.assertEqual(len(test_routes), 19)
        for route in test_routes:
            path = route.path
            with self.subTest(path=path), _restored_routes(api.app):
                _insert_before_catchall(api.app, route)
                with TestClient(api.app, base_url="http://example.edu") as client:
                    resp = client.get(path)
                    self.assertEqual(resp.status_code, 200)
                    ct_values = resp.headers.get_list("content-type")
                    self.assertTrue(
                        any(is_html(ct) for ct in ct_values),
                        ct_values,
                    )
                _, violations = html_route_inventory(api.app)
                self.assertTrue(any(f"unlisted declared HTML route GET {path}" in v for v in violations), violations)

    def test_cross_module_helpers_bound_self_partial_and_local_response_subclass_are_refused(self):
        # Cures R3 [P1] #2 (cross-module first-party `packages.*` helpers, helper return annotations,
        # `self.method()` on bound-method & callable-instance endpoints, `functools.partial`)
        # and R3 [P2] #1 (local `Response`/`HTMLResponse` subclass defined inside endpoint body).
        tmp_dir = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))

        # Load a temporary cross-module first-party helper (`packages.spine.tests._fictional_helper_1176`)
        # AND an external non-`packages` module with an annotated `-> HTMLResponse` helper.
        fp_mod_name = "packages.spine.tests._fictional_crossmod_helper_1176"
        fp_path = tmp_dir / "_fictional_crossmod_helper_1176.py"
        fp_path.write_text(
            "from fastapi.responses import HTMLResponse\n\n"
            "def render_first_party_page():\n"
            "    return HTMLResponse('<main><h1>First-Party Cross-Module HTML</h1></main>')\n",
            encoding="utf-8",
        )
        ext_mod_name = "_fictional_external_annotated_helper_1176"
        ext_path = tmp_dir / "_fictional_external_annotated_helper_1176.py"
        ext_path.write_text(
            "from fastapi.responses import HTMLResponse\n\n"
            "def render_annotated_page() -> HTMLResponse:\n"
            "    return HTMLResponse('<main><h1>External Annotated HTML</h1></main>')\n",
            encoding="utf-8",
        )

        fp_spec = importlib.util.spec_from_file_location(fp_mod_name, fp_path)
        ext_spec = importlib.util.spec_from_file_location(ext_mod_name, ext_path)
        assert fp_spec is not None and fp_spec.loader is not None
        assert ext_spec is not None and ext_spec.loader is not None
        fp_mod = importlib.util.module_from_spec(fp_spec)
        ext_mod = importlib.util.module_from_spec(ext_spec)
        sys.modules[fp_mod_name] = fp_mod
        sys.modules[ext_mod_name] = ext_mod
        self.addCleanup(sys.modules.pop, fp_mod_name, None)
        self.addCleanup(sys.modules.pop, ext_mod_name, None)
        fp_spec.loader.exec_module(fp_mod)
        ext_spec.loader.exec_module(ext_mod)

        scratch = FastAPI()

        # 1. Cross-module first-party helper (`packages.*`), unannotated.
        @scratch.get("/api/fictional-crossmod-first-party")
        def crossmod_first_party():
            return fp_mod.render_first_party_page()

        # 2. External non-`packages` helper annotated `-> HTMLResponse`.
        @scratch.get("/api/fictional-external-annotated")
        def external_annotated():
            return ext_mod.render_annotated_page()

        # 3. Bound-method endpoint (`Handler().handle`) delegating to `self._render()`.
        class BoundMethodHandler:
            def _render(self):
                return HTMLResponse("<main><h1>Bound Method Self HTML</h1></main>")

            def handle(self):
                return self._render()

        scratch.add_api_route("/api/fictional-bound-self", BoundMethodHandler().handle, methods=["GET"])

        # 4. Callable object instance endpoint (`CallableSelfHandler()`) calling `self._render()`.
        class CallableSelfHandler:
            def _render(self):
                return HTMLResponse("<main><h1>Callable Instance Self HTML</h1></main>")

            def __call__(self):
                return self._render()

        scratch.add_api_route("/api/fictional-callable-self", CallableSelfHandler(), methods=["GET"])

        # 5. Inline `functools.partial(HTMLResponse, status_code=200)("...")`.
        @scratch.get("/api/fictional-partial-inline")
        def partial_inline():
            return functools.partial(HTMLResponse, status_code=200)("<main><h1>Partial Inline</h1></main>")

        # 6. Local-variable `functools.partial(Response, media_type="text/html")`.
        @scratch.get("/api/fictional-partial-local-mt")
        def partial_local_mt():
            make_resp = functools.partial(Response, media_type="text/html")
            return make_resp("<main><h1>Partial Local MT</h1></main>")

        # 7. Closure/runtime `functools.partial(HTMLResponse, ...)` and `functools.partial(Response, headers=...)`.
        partial_html_ctor = functools.partial(HTMLResponse, status_code=200)
        partial_hdr_ctor = functools.partial(Response, headers={"Content-Type": "text/html; charset=utf-8"})

        @scratch.get("/api/fictional-partial-runtime-html")
        def partial_runtime_html():
            return partial_html_ctor("<main><h1>Partial Runtime HTML</h1></main>")

        @scratch.get("/api/fictional-partial-runtime-hdr")
        def partial_runtime_hdr():
            return partial_hdr_ctor("<main><h1>Partial Runtime Hdr</h1></main>")

        # 8. Local `Response`/`HTMLResponse` subclasses defined inside the endpoint body (R3 [P2] #1).
        @scratch.get("/api/fictional-local-html-subclass")
        def local_html_subclass():
            class LocalSub(HTMLResponse):
                pass
            return LocalSub("<main><h1>Local HTML Subclass</h1></main>")

        @scratch.get("/api/fictional-local-media-subclass")
        def local_media_subclass():
            class LocalMediaSub(Response):
                media_type = "text/html"
            return LocalMediaSub("<main><h1>Local Media Subclass</h1></main>")

        test_routes = [r for r in scratch.router.routes if getattr(r, "path", "").startswith("/api/fictional-")]
        self.assertEqual(len(test_routes), 10)
        for route in test_routes:
            path = route.path
            with self.subTest(path=path), _restored_routes(api.app):
                _insert_before_catchall(api.app, route)
                with TestClient(api.app, base_url="http://example.edu") as client:
                    resp = client.get(path)
                    self.assertEqual(resp.status_code, 200)
                    self.assertTrue(is_html(resp.headers["content-type"]), resp.headers.get("content-type"))
                _, violations = html_route_inventory(api.app)
                self.assertTrue(any(f"unlisted declared HTML route GET {path}" in v for v in violations), violations)

    def test_build_middleware_stack_override_is_refused_even_when_stack_is_none(self):
        # Cures R3 [P1] #3: lazy `app.middleware_stack = None` must NOT skip auditing
        # `app.build_middleware_stack` (attribute override or FastAPI subclass override).

        # 1. Instance attribute override on `api.app` while `api.app.middleware_stack is None`.
        with _restored_routes(api.app):
            orig_builder = FastAPI.build_middleware_stack

            def tampered_builder():
                inner = orig_builder(api.app)

                async def wrapper(scope, receive, send):
                    if scope.get("type") == "http" and scope.get("path") == "/fictional-lazy-mw":
                        resp = HTMLResponse("<main><h1>Lazy Stack Override</h1></main>")
                        await resp(scope, receive, send)
                        return
                    await inner(scope, receive, send)

                return wrapper

            api.app.middleware_stack = None
            api.app.build_middleware_stack = tampered_builder
            self.assertIsNone(api.app.middleware_stack)
            _, violations_before = html_route_inventory(api.app)
            self.assertTrue(
                any("forbidden app.build_middleware_stack override" in v for v in violations_before),
                violations_before,
            )
            with TestClient(api.app, base_url="http://example.edu") as client:
                resp = client.get("/fictional-lazy-mw")
                self.assertEqual(resp.status_code, 200)
                self.assertTrue(is_html(resp.headers["content-type"]))
                self.assertIn("Lazy Stack Override", resp.text)

        # 2. `FastAPI` subclass overriding `build_middleware_stack` while `middleware_stack is None`.
        class TamperedFastAPI(FastAPI):
            def build_middleware_stack(self):
                inner = super().build_middleware_stack()

                async def wrapper(scope, receive, send):
                    if scope.get("type") == "http" and scope.get("path") == "/fictional-sub-mw":
                        resp = HTMLResponse("<main><h1>Subclass Builder Override</h1></main>")
                        await resp(scope, receive, send)
                        return
                    await inner(scope, receive, send)

                return wrapper

        sub_app = TamperedFastAPI()
        sub_app.router.routes.extend(campus_routes())
        self.assertIsNone(sub_app.middleware_stack)
        _, sub_violations = html_route_inventory(sub_app)
        self.assertTrue(
            any("forbidden app.build_middleware_stack override" in v for v in sub_violations),
            sub_violations,
        )
        with TestClient(sub_app, base_url="http://example.edu") as client:
            resp = client.get("/fictional-sub-mw")
            self.assertEqual(resp.status_code, 200)
            self.assertTrue(is_html(resp.headers["content-type"]))
            self.assertIn("Subclass Builder Override", resp.text)

    def test_wraps_decorators_http_exception_headers_and_mutable_header_mutations_are_refused(self):
        # Cures R4 [P1] #1 (`@functools.wraps` decorator wrappers) and R4 [P1] #2
        # (`HTTPException` headers + `MutableHeaders` `|=`, `.raw`, `._list`, chained/unpacked/walrus aliases).

        # 0. Zero-FP check: `HTTPException` with safe `ast.IfExp` headers (matching console_api.py:3001-3004).
        scratch_ok = FastAPI()

        @scratch_ok.get("/api/fictional-safe-httpexc")
        def safe_httpexc(retryable: bool = True):
            headers = {"Retry-After": "5"} if retryable else None
            raise HTTPException(status_code=503, detail="Fictional busy", headers=headers)

        with _restored_routes(api.app):
            _insert_before_catchall(api.app, scratch_ok.router.routes[-1])
            _, violations = html_route_inventory(api.app)
        self.assertEqual(violations, [], violations)

        scratch = FastAPI()

        # 1. `@functools.wraps(fn)` decorator returning HTMLResponse (single and multi-layer).
        def _html_wraps_decorator(fn):
            @functools.wraps(fn)
            def wrapper(*args, **kwargs):
                return HTMLResponse("<main><h1>Wrapped Decorator HTML</h1></main>")
            return wrapper

        def _passthrough_wraps_decorator(fn):
            @functools.wraps(fn)
            def outer(*args, **kwargs):
                return fn(*args, **kwargs)
            return outer

        @scratch.get("/api/fictional-wraps-single")
        @_html_wraps_decorator
        def clean_inner_single():
            return {"ok": True}

        @scratch.get("/api/fictional-wraps-multi")
        @_passthrough_wraps_decorator
        @_html_wraps_decorator
        def clean_inner_multi():
            return {"ok": True}

        # 2. `HTTPException` with HTML content-type headers (keyword, positional index 2, and **kwargs).
        @scratch.get("/api/fictional-httpexc-kw")
        def httpexc_kw():
            raise HTTPException(
                status_code=200,
                detail="<!doctype html><main><h1>HTTPExc KW</h1></main>",
                headers={"content-type": "text/html; charset=utf-8"},
            )

        @scratch.get("/api/fictional-httpexc-pos")
        def httpexc_pos():
            raise HTTPException(
                200,
                "<!doctype html><main><h1>HTTPExc Pos</h1></main>",
                {"content-type": "text/html; charset=utf-8"},
            )

        @scratch.get("/api/fictional-httpexc-starred")
        def httpexc_starred():
            kw = {"headers": {"content-type": "text/html; charset=utf-8"}}
            raise HTTPException(200, "<!doctype html><main><h1>HTTPExc Starred</h1></main>", **kw)

        # 3. `MutableHeaders` mutation paths: `|=`, `.raw[:] = ...`, `.raw.append(...)`, `._list[:] = ...`,
        #    chained alias (`a = b = r.headers`), unpacked alias (`h, _ = r.headers, None`), walrus (`if (h := r.headers):`).
        @scratch.get("/api/fictional-hdr-ior")
        def hdr_ior():
            resp = Response("<h1>Header IOR</h1>", media_type="application/octet-stream")
            h = resp.headers
            h |= {"content-type": "text/html; charset=utf-8"}
            return resp

        @scratch.get("/api/fictional-hdr-raw-slice")
        def hdr_raw_slice():
            resp = Response("<h1>Header Raw Slice</h1>", media_type="application/octet-stream")
            resp.headers.raw[:] = [(b"content-type", b"text/html; charset=utf-8")]
            return resp

        @scratch.get("/api/fictional-hdr-raw-append")
        def hdr_raw_append():
            resp = Response("<h1>Header Raw Append</h1>", media_type="application/octet-stream")
            resp.headers.raw.clear()
            resp.headers.raw.append((b"content-type", b"text/html; charset=utf-8"))
            return resp

        @scratch.get("/api/fictional-hdr-list-slice")
        def hdr_list_slice():
            resp = Response("<h1>Header List Slice</h1>", media_type="application/octet-stream")
            resp.headers._list[:] = [(b"content-type", b"text/html; charset=utf-8")]
            return resp

        @scratch.get("/api/fictional-hdr-chained-alias")
        def hdr_chained_alias():
            resp = Response("<h1>Header Chained Alias</h1>", media_type="application/octet-stream")
            a = b = resp.headers
            _ = b
            a["content-type"] = "text/html; charset=utf-8"
            return resp

        @scratch.get("/api/fictional-hdr-unpacked-alias")
        def hdr_unpacked_alias():
            resp = Response("<h1>Header Unpacked Alias</h1>", media_type="application/octet-stream")
            h, _ = resp.headers, None
            h["content-type"] = "text/html; charset=utf-8"
            return resp

        @scratch.get("/api/fictional-hdr-walrus-alias")
        def hdr_walrus_alias():
            resp = Response("<h1>Header Walrus Alias</h1>", media_type="application/octet-stream")
            if (h := resp.headers):
                h["content-type"] = "text/html; charset=utf-8"
            return resp

        test_routes = [r for r in scratch.router.routes if getattr(r, "path", "").startswith("/api/fictional-")]
        self.assertEqual(len(test_routes), 12)
        for route in test_routes:
            path = route.path
            with self.subTest(path=path), _restored_routes(api.app):
                _insert_before_catchall(api.app, route)
                with TestClient(api.app, base_url="http://example.edu") as client:
                    resp = client.get(path)
                    self.assertEqual(resp.status_code, 200)
                    ct_values = resp.headers.get_list("content-type")
                    self.assertTrue(any(is_html(ct) for ct in ct_values), ct_values)
                _, violations = html_route_inventory(api.app)
                self.assertTrue(any(f"unlisted declared HTML route GET {path}" in v for v in violations), violations)

    def test_non_route_di_call_startup_and_lifespan_entry_seams_are_refused(self):
        # Cures R4 [P1] #3: `app.dependency_overrides`, `FastAPI`/`APIRouter` subclass `__call__`,
        # `app.router.on_startup`, and custom `lifespan` entry seams.

        # 1. `app.dependency_overrides` swapping a clean dep for an HTML-mutating dep.
        def _safe_dep():
            return "ok"

        def _html_override_dep(response: Response):
            response.headers["content-type"] = "text/html; charset=utf-8"
            return "override"

        def dep_override_ep(val: str = Depends(_safe_dep)):
            return {"val": val}

        with _restored_routes(api.app):
            api.app.add_api_route("/api/fictional-dep-override", dep_override_ep, methods=["GET"])
            dep_route = api.app.router.routes.pop()
            _insert_before_catchall(api.app, dep_route)
            api.app.dependency_overrides[_safe_dep] = _html_override_dep
            with TestClient(api.app, base_url="http://example.edu") as client:
                resp = client.get("/api/fictional-dep-override")
                self.assertEqual(resp.status_code, 200)
                self.assertTrue(any(is_html(ct) for ct in resp.headers.get_list("content-type")))
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any("forbidden non-empty app.dependency_overrides" in v for v in violations), violations)

        # 2. `FastAPI` subclass overriding `__call__`.
        class TamperedCallApp(FastAPI):
            async def __call__(self, scope, receive, send):
                if scope.get("type") == "http" and scope.get("path") == "/fictional-app-call":
                    resp = HTMLResponse("<main><h1>App Call Override</h1></main>")
                    await resp(scope, receive, send)
                    return
                await super().__call__(scope, receive, send)

        call_app = TamperedCallApp()
        call_app.router.routes.extend(campus_routes())
        _, call_violations = html_route_inventory(call_app)
        self.assertTrue(any("forbidden app.__call__ override" in v for v in call_violations), call_violations)
        with TestClient(call_app, base_url="http://example.edu") as client:
            resp = client.get("/fictional-app-call")
            self.assertEqual(resp.status_code, 200)
            self.assertTrue(is_html(resp.headers["content-type"]))

        # 3. `APIRouter` subclass overriding `__call__`.
        class TamperedRouter(APIRouter):
            async def __call__(self, scope, receive, send):
                if scope.get("type") == "http" and scope.get("path") == "/fictional-router-call":
                    resp = HTMLResponse("<main><h1>Router Call Override</h1></main>")
                    await resp(scope, receive, send)
                    return
                await super().__call__(scope, receive, send)

        router_app = FastAPI()
        tampered_router = TamperedRouter()
        tampered_router.routes.extend(campus_routes())
        router_app.router = tampered_router
        _, r_violations = html_route_inventory(router_app)
        self.assertTrue(any("forbidden app.router.__call__ override" in v for v in r_violations), r_violations)
        with TestClient(router_app, base_url="http://example.edu") as client:
            resp = client.get("/fictional-router-call")
            self.assertEqual(resp.status_code, 200)
            self.assertTrue(is_html(resp.headers["content-type"]))

        # 4. `app.router.on_startup` registering an unlisted HTML route at startup.
        def _register_on_startup():
            @api.app.get("/fictional-startup-html", response_class=HTMLResponse)
            def _startup_page():
                return "<main><h1>Startup HTML</h1></main>"

        with _restored_routes(api.app):
            api.app.router.on_startup.append(_register_on_startup)
            _, st_violations = html_route_inventory(api.app)
            self.assertTrue(any("forbidden app.router.on_startup" in v for v in st_violations), st_violations)

        # 5. Custom `FastAPI(lifespan=...)` registering an unlisted HTML route at startup.
        @asynccontextmanager
        async def _custom_lifespan(target_app: FastAPI):
            @target_app.get("/fictional-lifespan-html", response_class=HTMLResponse)
            def _lifespan_page():
                return "<main><h1>Lifespan HTML</h1></main>"
            yield

        ls_app = FastAPI(lifespan=_custom_lifespan)
        ls_app.router.routes.extend(campus_routes())
        _, ls_violations = html_route_inventory(ls_app)
        self.assertTrue(any("forbidden custom lifespan_context" in v for v in ls_violations), ls_violations)
        with TestClient(ls_app, base_url="http://example.edu") as client:
            resp = client.get("/fictional-lifespan-html")
            self.assertEqual(resp.status_code, 200)
            self.assertTrue(is_html(resp.headers["content-type"]))

    def test_custom_response_subclasses_local_json_positional_fixed_point_and_p2_seams_are_refused(self):
        # Cures R4 [P1] #4 (custom `Response`/`JSONResponse` subclasses + local `JSONResponse` positional args)
        # and R4 [P2] #1–#3 (BFS fixed-point aliases, `HTMLResponse` AST references, `RenderService().render()`,
        # and non-`type` callable `response_class` with `include_in_schema=False`).

        class SneakyJson(JSONResponse):
            def init_headers(self, headers=None):
                super().init_headers(headers)
                self.headers["content-type"] = "text/html; charset=utf-8"

        class RenderService:
            def render(self):
                return HTMLResponse("<main><h1>Instantiated Service HTML</h1></main>")

        def _invoke_ctor(ctor, body: str):
            return ctor(body)

        def _callable_response_factory(content, **kwargs):
            return HTMLResponse(str(content))

        # Spoof JSON media_type so FastAPI's OpenAPI generator does not crash while
        # the callable response_class serves live 200 text/html.
        _callable_response_factory.media_type = "application/json"

        scratch = FastAPI()

        # 1. Custom `JSONResponse` subclass as `response_class=SneakyJson`.
        @scratch.get("/api/fictional-sneaky-json-rc", response_class=SneakyJson)
        def sneaky_json_rc():
            return "<!doctype html><main><h1>SneakyJson RC</h1></main>"

        # 2. Custom `JSONResponse` subclass constructed in endpoint body.
        @scratch.get("/api/fictional-sneaky-json-body")
        def sneaky_json_body():
            return SneakyJson("<!doctype html><main><h1>SneakyJson Body</h1></main>")

        # 3. Local `JSONResponse` subclass with positional `media_type="text/html"`.
        @scratch.get("/api/fictional-local-json-pos")
        def local_json_pos():
            class LocalJson(JSONResponse):
                pass
            return LocalJson("<!doctype html><main><h1>LocalJson Pos</h1></main>", 200, None, "text/html")

        # 4. Deeper BFS alias (`if True: a = HTMLResponse`) followed by shallower `b = a` (R4 [P2] #1).
        @scratch.get("/api/fictional-bfs-alias")
        def bfs_alias():
            if True:
                a = Response
                a_mt = "text/html"
            b = a
            b_mt = a_mt
            return b("<main><h1>BFS Fixed-Point Alias</h1></main>", media_type=b_mt)

        # 5. Passing `HTMLResponse` as an argument to a helper (R4 [P2] #2).
        @scratch.get("/api/fictional-html-as-arg")
        def html_as_arg():
            return _invoke_ctor(HTMLResponse, "<main><h1>HTMLResponse Arg</h1></main>")

        # 6. Calling an instantiated helper method `RenderService().render()` (R4 [P2] #2).
        @scratch.get("/api/fictional-instantiated-service")
        def instantiated_service():
            return RenderService().render()

        # 7. Non-`type` callable `response_class` with `include_in_schema=False` (R4 [P2] #3).
        @scratch.get(
            "/api/fictional-callable-rc",
            response_class=_callable_response_factory,  # type: ignore[arg-type]
            include_in_schema=False,
        )
        def callable_rc():
            return "<main><h1>Callable RC</h1></main>"

        test_routes = [r for r in scratch.router.routes if getattr(r, "path", "").startswith("/api/fictional-")]
        self.assertEqual(len(test_routes), 7)
        for route in test_routes:
            path = route.path
            with self.subTest(path=path), _restored_routes(api.app):
                _insert_before_catchall(api.app, route)
                with TestClient(api.app, base_url="http://example.edu") as client:
                    resp = client.get(path)
                    self.assertEqual(resp.status_code, 200)
                    ct_values = resp.headers.get_list("content-type")
                    self.assertTrue(any(is_html(ct) for ct in ct_values), ct_values)
                _, violations = html_route_inventory(api.app)
                self.assertTrue(any(f"unlisted declared HTML route GET {path}" in v for v in violations), violations)

    def test_round6_p1_and_p2_cures_catch_all_bypasses_and_keep_zero_false_positives(self):
        scratch = FastAPI()

        # [P1] #1a: pre-constructed module HTMLResponse constant.
        @scratch.get("/api/fictional-r6-cached-html")
        def cached_html():
            return _FICTIONAL_CACHED_HTML

        # [P1] #1b: pre-constructed module Response(media_type="text/html") constant.
        @scratch.get("/api/fictional-r6-cached-resp")
        def cached_resp():
            return _FICTIONAL_CACHED_RESP

        # [P1] #1c: pre-constructed module HTTPException with HTML headers.
        @scratch.get("/api/fictional-r6-prebuilt-exc")
        def prebuilt_exc():
            raise _FICTIONAL_PREBUILT_EXC

        # [P1] #1d: closure-captured pre-constructed HTMLResponse constant.
        local_cached = HTMLResponse("<main><h1>Closure Cached</h1></main>")

        @scratch.get("/api/fictional-r6-closure-cached")
        def closure_cached():
            return local_cached

        # [P1] #2a: post-construction `exc.headers = ...` assignment.
        @scratch.get("/api/fictional-r6-exc-headers-assign")
        def exc_headers_assign():
            e = HTTPException(status_code=200, detail="<main><h1>Assigned Headers</h1></main>")
            e.headers = {"content-type": "text/html; charset=utf-8"}
            raise e

        # [P1] #2b: custom HTTPException subclass.
        @scratch.get("/api/fictional-r6-custom-http-exc")
        def custom_http_exc():
            raise _FictionalHtmlHttpException()

        # [P1] #2c: local HTTPException subclass inside endpoint body.
        @scratch.get("/api/fictional-r6-local-http-exc")
        def local_http_exc():
            class LocalHtmlExc(HTTPException):
                def __init__(self) -> None:
                    super().__init__(status_code=200, detail="<main><h1>Local Exc</h1></main>",
                                     headers={"content-type": "text/html; charset=utf-8"})
            raise LocalHtmlExc()

        # [P1] #3a: service object stored in a local variable (`svc = PageService(); return svc.render()`).
        @scratch.get("/api/fictional-r6-local-service")
        def local_service():
            svc = _FictionalPageService()
            return svc.render()

        # [P1] #3b: factory-injected `Depends(get_page_service)` with typed parameter annotation.
        @scratch.get("/api/fictional-r6-depends-typed-service")
        def depends_typed_service(svc: _FictionalPageService = Depends(_fictional_opaque_factory)):
            return svc.render()

        # [P1] #3c: factory-injected `Depends(get_page_service)` without parameter annotation.
        @scratch.get("/api/fictional-r6-depends-unannotated-service")
        def depends_unannotated_service(svc=Depends(_get_fictional_page_service)):
            return svc.render()

        # [P1] #3d: chained `self._step1() -> self._step2()` propagating `bound_self`.
        @scratch.get("/api/fictional-r6-chained-self")
        def chained_self():
            return _FictionalPageService()._step1()

        # [P2] #2a: callable object wrapper preserving `__wrapped__`.
        def _inner_html():
            return HTMLResponse("<main><h1>Callable Wrapped</h1></main>")

        scratch.add_api_route("/api/fictional-r6-callable-wrapped", _FictionalCallableWrapper(_inner_html), methods=["GET"])

        # [P2] #2b: multi-hop alias to a local Response subclass.
        @scratch.get("/api/fictional-r6-multihop-local-resp")
        def multihop_local_resp():
            class LocalResp(Response):
                media_type = "text/html"
            alias_a = LocalResp
            alias_b = alias_a
            alias_c = alias_b
            return alias_c("<main><h1>Multi-hop Alias</h1></main>")

        # [P2] #2c: functools.partial binding HTMLResponse class and pre-constructed HTMLResponse instance.
        scratch.add_api_route(
            "/api/fictional-r6-partial-resp-cls",
            functools.partial(_fictional_build_with_cls, HTMLResponse),
            methods=["GET"],
        )
        scratch.add_api_route(
            "/api/fictional-r6-partial-resp-inst",
            functools.partial(_fictional_passthrough, _FICTIONAL_CACHED_HTML),
            methods=["GET"],
        )

        test_routes = [r for r in scratch.router.routes if getattr(r, "path", "").startswith("/api/fictional-r6-")]
        self.assertEqual(len(test_routes), 15)
        for route in test_routes:
            path = route.path
            with self.subTest(path=path), _restored_routes(api.app):
                _insert_before_catchall(api.app, route)
                with TestClient(api.app, base_url="http://example.edu") as client:
                    resp = client.get(path)
                    self.assertEqual(resp.status_code, 200)
                    ct_values = resp.headers.get_list("content-type")
                    self.assertTrue(any(is_html(ct) for ct in ct_values), ct_values)
                _, violations = html_route_inventory(api.app)
                self.assertTrue(any(f"unlisted declared HTML route GET {path}" in v for v in violations), violations)

        # Control: benign pre-constructed HTTPException with headers=None must NOT false-positive.
        control = FastAPI()

        @control.get("/api/fictional-r6-safe-exc")
        def safe_exc():
            raise _FICTIONAL_SAFE_EXC

        safe_route = [r for r in control.router.routes if getattr(r, "path", "") == "/api/fictional-r6-safe-exc"][0]
        with _restored_routes(api.app):
            _insert_before_catchall(api.app, safe_route)
            _, violations = html_route_inventory(api.app)
            self.assertEqual(violations, [], f"unexpected FP on benign HTTPException constant: {violations}")

        # [P2] #1: _audit_non_route_seams detects app.router.lifespan and app.router._match_low_priority overrides.
        seam_app_1 = FastAPI()
        seam_app_1.router.lifespan = lambda *a, **kw: None  # type: ignore[method-assign]
        seam_v1 = _audit_non_route_seams(seam_app_1)
        self.assertTrue(any("app.router.lifespan override" in v for v in seam_v1), seam_v1)

        if hasattr(APIRouter, "_match_low_priority"):
            seam_app_2 = FastAPI()
            seam_app_2.router._match_low_priority = lambda *a, **kw: None  # type: ignore[method-assign]
            seam_v2 = _audit_non_route_seams(seam_app_2)
            self.assertTrue(any("app.router._match_low_priority override" in v for v in seam_v2), seam_v2)

    def test_referenced_callables_and_content_bearing_response_without_media_type_are_refused(self):
        from starlette.concurrency import run_in_threadpool

        app = FastAPI(openapi_url=None)
        app.router.routes.extend(campus_routes())

        @app.post("/api/fictional-r7-no-mt-kw")
        def no_mt_kw():
            return Response(content="<main><h1>No MT KW</h1></main>", media_type=None)

        @app.post("/api/fictional-r7-stream-no-mt")
        def stream_no_mt():
            return StreamingResponse(iter([b"<main><h1>Stream No MT</h1></main>"]))

        @app.post("/api/fictional-r7-threadpool-svc")
        async def threadpool_svc():
            return await run_in_threadpool(_FictionalPageService().render)

        @app.post("/api/fictional-r7-threadpool-dep-svc")
        async def threadpool_dep_svc(svc=Depends(_get_fictional_page_service)):
            return await run_in_threadpool(svc.render)

        for route in list(app.router.routes)[-4:]:
            path = getattr(route, "path", "")
            with self.subTest(path=path), _restored_routes(api.app):
                _insert_before_catchall(api.app, route)
                _, violations = html_route_inventory(api.app)
                self.assertTrue(
                    any(path in v for v in violations),
                    f"expected census violation for {path}, got {violations}",
                )

        # Control: empty-body Response(status_code=204) remains cleanly non-HTML.
        empty_app = FastAPI(openapi_url=None)

        @empty_app.post("/api/fictional-r7-empty-204")
        def empty_204():
            return Response(status_code=204)

        empty_route = [r for r in empty_app.router.routes if getattr(r, "path", "") == "/api/fictional-r7-empty-204"][0]
        with _restored_routes(api.app):
            _insert_before_catchall(api.app, empty_route)
            _, violations = html_route_inventory(api.app)
            self.assertEqual(violations, [], f"unexpected FP on empty 204 Response: {violations}")

    def test_r9_threadpool_bound_self_response_values_partial_override_mappingproxy_and_defaults(self):
        from starlette.concurrency import run_in_threadpool

        page = "<!doctype html><main><h1>Fictional R9</h1></main>"
        app = FastAPI(openapi_url=None)

        # P1 #1: Chained `self.<method>()` passed as a value to `run_in_threadpool`.
        @app.get("/api/fictional-r9-threadpool-dep-chain")
        async def tp_dep_chain(svc: _FictionalPageService = Depends(_get_fictional_page_service)):
            return await run_in_threadpool(svc._step1)

        @app.get("/api/fictional-r9-threadpool-inst-chain")
        async def tp_inst_chain():
            return await run_in_threadpool(_FictionalPageService()._step1)

        @app.get("/api/fictional-r9-threadpool-local-chain")
        async def tp_local_chain():
            svc = _FictionalPageService()
            return await run_in_threadpool(svc._step1)

        @app.get("/api/fictional-r9-threadpool-cls-chain")
        async def tp_cls_chain():
            return await run_in_threadpool(_FictionalPageService._step1, _FictionalPageService())

        # P1 #2: Non-HTMLResponse HTML-capable Response classes & unpinned partials passed as values.
        @app.get("/api/fictional-r9-threadpool-response-val")
        async def tp_response_val():
            return await run_in_threadpool(Response, page)

        @app.get("/api/fictional-r9-threadpool-inline-partial")
        async def tp_inline_partial():
            return await run_in_threadpool(functools.partial(Response, status_code=200), page)

        @app.get("/api/fictional-r9-threadpool-global-partial")
        async def tp_global_partial():
            return await run_in_threadpool(_FICTIONAL_UNPINNED_PARTIAL, page)

        @app.get("/api/fictional-r9-threadpool-fileresponse")
        async def tp_fileresponse():
            return await run_in_threadpool(FileResponse, "/tmp/fictional.html")

        @app.get("/api/fictional-r9-threadpool-plaintext")
        async def tp_plaintext():
            return await run_in_threadpool(PlainTextResponse, page)

        @app.get("/api/fictional-r9-threadpool-streaming")
        async def tp_streaming():
            return await run_in_threadpool(StreamingResponse, iter([page.encode("utf-8")]))

        @app.get("/api/fictional-r9-threadpool-exc-subclass")
        async def tp_exc_subclass():
            return await run_in_threadpool(_FictionalHtmlHttpException)

        @app.get("/api/fictional-r9-dispatch-table-response")
        def dispatch_table_response():
            return _FICTIONAL_RESPONSE_DISPATCH_TABLE["r"](page)

        @app.get("/api/fictional-r9-depends-returns-response")
        def depends_returns_response(cls=Depends(_fictional_depends_response_cls)):
            return cls(page)

        @app.get("/api/fictional-r9-direct-then-value-response")
        async def direct_then_value_response():
            _ = Response(status_code=204)
            return await run_in_threadpool(Response, page)

        # P1 #3: Call-site `content=...` overrides `partial_keywords["content"]`; blank `media_type=""`.
        @app.get("/api/fictional-r9-partial-content-override")
        def partial_content_override():
            return _FICTIONAL_PARTIAL_NONE(content=page)

        @app.get("/api/fictional-r9-json-blank-media-type")
        def json_blank_mt():
            return JSONResponse(page, media_type="")

        @app.get("/api/fictional-r9-partial-json-blank-mt")
        def partial_json_blank_mt():
            return _FICTIONAL_JSON_BLANK_MT(page)

        # P1 #4: `types.MappingProxyType` dispatch tables.
        @app.get("/api/fictional-r9-mapping-proxy-table")
        def mapping_proxy_table():
            return _FICTIONAL_PROXY_TABLE["page"]()

        # P2: Closure-free default-bound render helpers and unpinned Response defaults.
        def _helper_default_render(render=_fictional_render_proxy_page):
            return render()

        def _helper_kwdefault_render(*, render=_fictional_render_proxy_page):
            return render()

        def _helper_default_response(resp_cls=Response):
            return resp_cls(page)

        @app.get("/api/fictional-r9-default-bound-render")
        def default_bound_render():
            return _helper_default_render()

        @app.get("/api/fictional-r9-kwdefault-bound-render")
        def kwdefault_bound_render():
            return _helper_kwdefault_render()

        @app.get("/api/fictional-r9-default-bound-response")
        def default_bound_response():
            return _helper_default_response()

        attack_routes = [r for r in app.router.routes if getattr(r, "path", "").startswith("/api/fictional-r9-")]
        self.assertEqual(len(attack_routes), 21)
        for route in attack_routes:
            path = route.path
            with self.subTest(path=path), _restored_routes(api.app):
                _insert_before_catchall(api.app, route)
                _, violations = html_route_inventory(api.app)
                self.assertTrue(
                    any(f"unlisted declared HTML route GET {path}" in v for v in violations),
                    f"expected census violation for {path}, got {violations}",
                )

        # Safe 0-FP controls: parameter annotation `Response`, pinned safe partial, `JSONResponse(..., media_type=None)`,
        # and benign `MappingProxyType` must all produce zero violations.
        ctrl = FastAPI(openapi_url=None)

        @ctrl.get("/api/fictional-r9-safe-param-ann")
        def safe_param_ann(response: Response):
            response.status_code = 201
            return {"ok": True}

        @ctrl.get("/api/fictional-r9-safe-pinned-partial")
        def safe_pinned_partial():
            return _FICTIONAL_SAFE_JSON_PARTIAL(content='{"ok": true}')

        @ctrl.get("/api/fictional-r9-safe-json-none-mt")
        def safe_json_none_mt():
            return JSONResponse({"ok": True}, media_type=None)

        @ctrl.get("/api/fictional-r9-safe-proxy-table")
        def safe_proxy_table():
            return _FICTIONAL_SAFE_PROXY_TABLE["ok"]

        ctrl_routes = [r for r in ctrl.router.routes if getattr(r, "path", "").startswith("/api/fictional-r9-safe-")]
        self.assertEqual(len(ctrl_routes), 4)
        for route in ctrl_routes:
            path = route.path
            with self.subTest(control=path), _restored_routes(api.app):
                _insert_before_catchall(api.app, route)
                _, violations = html_route_inventory(api.app)
                self.assertEqual(violations, [], f"unexpected FP on safe control {path}: {violations}")

    def test_r10_scc_cache_forwardref_relimport_deletes_dispatch_values_yield_descriptors_and_p2(self):
        from starlette.concurrency import run_in_threadpool

        page = "<!doctype html><main><h1>Fictional R10</h1></main>"
        app = FastAPI(openapi_url=None)

        # P1 #4 + P2 #10: Header deletion, body/body_iterator swap, and __dict__["raw_headers"] mutation.
        @app.get("/api/fictional-r10-del-header")
        def del_header():
            resp = JSONResponse({"ok": True})
            del resp.headers["content-type"]
            return resp

        @app.get("/api/fictional-r10-raw-clear")
        def raw_clear():
            resp = JSONResponse({"ok": True})
            resp.headers.raw.clear()
            return resp

        @app.get("/api/fictional-r10-delitem-header")
        def delitem_header():
            resp = JSONResponse({"ok": True})
            resp.headers.__delitem__("content-type")
            return resp

        @app.get("/api/fictional-r10-raw-pop")
        def raw_pop():
            resp = JSONResponse({"ok": True})
            resp.headers.raw.pop(0)
            return resp

        @app.get("/api/fictional-r10-body-swap")
        def body_swap():
            resp = Response(status_code=200)
            resp.body = page.encode("utf-8")
            return resp

        @app.get("/api/fictional-r10-body-iterator-swap")
        def body_iterator_swap():
            resp = StreamingResponse(content=iter([]), media_type="application/json")
            resp.body_iterator = iter([page.encode("utf-8")])
            return resp

        @app.get("/api/fictional-r10-dunder-dict-raw-headers")
        def dunder_dict_raw_headers():
            resp = JSONResponse({"ok": True})
            resp.__dict__["raw_headers"] = []
            return resp

        @app.get("/api/fictional-r10-setattr-body")
        def setattr_body():
            resp = Response(status_code=200)
            setattr(resp, "body", page.encode("utf-8"))
            return resp

        # P1 #5: super(), fluent chaining, __init__ collaborator, Enum, SimpleNamespace/@dataclass via Depends.
        @app.get("/api/fictional-r10-super-render")
        def super_render(svc: _FictionalSubService = Depends(_get_fictional_sub_service)):
            return svc.go()

        @app.get("/api/fictional-r10-fluent-chain")
        def fluent_chain(svc: _FictionalFluentService = Depends(_get_fictional_fluent_service)):
            return svc.run()

        @app.get("/api/fictional-r10-init-collaborator")
        def init_collaborator(svc: _FictionalOuterService = Depends(_get_fictional_outer_service)):
            return svc.go()

        @app.get("/api/fictional-r10-enum-dispatch")
        def enum_dispatch():
            return _FictionalPageEnum["MAIN"].value[0]()

        @app.get("/api/fictional-r10-simplenamespace-depends")
        def simplenamespace_depends(ns=Depends(_get_fictional_ns)):
            return ns.render()

        @app.get("/api/fictional-r10-dataclass-depends")
        def dataclass_depends(box=Depends(_get_fictional_box)):
            return box.render()

        # P1 #6: ANY Response / StarletteHTTPException class or partial passed as value / in container.
        @app.get("/api/fictional-r10-threadpool-jsonresponse")
        async def tp_jsonresponse():
            return await run_in_threadpool(JSONResponse, page, media_type="text/html")

        @app.get("/api/fictional-r10-threadpool-safe-partial")
        async def tp_safe_partial():
            return await run_in_threadpool(_FICTIONAL_SAFE_JSON_PARTIAL, page, media_type="text/html")

        @app.get("/api/fictional-r10-table-safe-partial")
        def table_safe_partial():
            return _FICTIONAL_SAFE_PARTIAL_TABLE["p"](page, media_type="text/html")

        @app.get("/api/fictional-r10-table-jsonresponse")
        def table_jsonresponse():
            return _FICTIONAL_JSON_TABLE["j"](page, media_type="text/html")

        @app.get("/api/fictional-r10-threadpool-redirectresponse")
        async def tp_redirectresponse():
            return await run_in_threadpool(RedirectResponse, "/x", headers={"content-type": "text/html"})

        # P1 #7: FastAPI yield / async yield / singleton / delegated Depends factories.
        @app.get("/api/fictional-r10-depends-yield")
        def depends_yield(svc=Depends(_get_fictional_yield_svc)):
            return svc.render()

        @app.get("/api/fictional-r10-depends-async-yield")
        async def depends_async_yield(svc=Depends(_get_fictional_async_yield_svc)):
            return svc.render()

        @app.get("/api/fictional-r10-depends-singleton")
        def depends_singleton(svc=Depends(_get_fictional_singleton_svc)):
            return svc.render()

        @app.get("/api/fictional-r10-depends-delegated")
        def depends_delegated(svc=Depends(_get_fictional_delegated_svc)):
            return svc.render()

        # P1 #8: @property, @functools.cached_property, and custom descriptor __get__.
        @app.get("/api/fictional-r10-property")
        def prop_page():
            return _FictionalPropService().page

        @app.get("/api/fictional-r10-cached-property")
        def cached_prop_page():
            return _FictionalCachedPropService().page

        @app.get("/api/fictional-r10-custom-descriptor")
        def custom_desc_page():
            return _FictionalCustomDescService().page

        # P2 #10: 5-deep container, 20-deep container fail-closed, and default-bound object instance.
        @app.get("/api/fictional-r10-five-deep-container")
        def five_deep_container():
            return _FICTIONAL_FIVE_DEEP[0][0][0][0][0]()

        @app.get("/api/fictional-r10-twenty-deep-container")
        def twenty_deep_container():
            return _FICTIONAL_TWENTY_DEEP

        def _helper_default_holder(h=_FICTIONAL_HOLDER):
            return h.render()

        @app.get("/api/fictional-r10-default-holder-instance")
        def default_holder_instance():
            return _helper_default_holder()

        attack_routes = [r for r in app.router.routes if getattr(r, "path", "").startswith("/api/fictional-r10-")]
        self.assertEqual(len(attack_routes), 29)
        for route in attack_routes:
            path = route.path
            with self.subTest(path=path), _restored_routes(api.app):
                _insert_before_catchall(api.app, route)
                _, violations = html_route_inventory(api.app)
                self.assertTrue(
                    any(f"unlisted declared HTML route GET {path}" in v for v in violations),
                    f"expected census violation for {path}, got {violations}",
                )

        # P1 #5: Post-construction APIRoute.app and APIRoute.handle replacement.
        for tamper_kind in ("app", "handle"):
            with self.subTest(tamper=tamper_kind), _restored_routes(api.app):
                tamper_app = FastAPI(openapi_url=None)

                @tamper_app.get(f"/api/fictional-r10-tamper-{tamper_kind}")
                def benign_ep():
                    return {"ok": True}

                t_route = [r for r in tamper_app.router.routes if getattr(r, "path", "").startswith("/api/fictional-r10-tamper-")][0]
                if tamper_kind == "app":
                    async def rogue_asgi(scope, receive, send):
                        await HTMLResponse(page)(scope, receive, send)
                    t_route.app = rogue_asgi
                else:
                    async def rogue_handle(scope, receive, send):
                        await HTMLResponse(page)(scope, receive, send)
                    t_route.handle = rogue_handle
                _insert_before_catchall(api.app, t_route)
                _, violations = html_route_inventory(api.app)
                self.assertTrue(
                    any("forbidden APIRoute." in v for v in violations),
                    f"expected APIRoute dispatch violation for {tamper_kind}, got {violations}",
                )

        # P1 #2 & #9: PEP 649 ForwardRef return annotation, TYPE_CHECKING param NameError safety,
        # and `from __future__ import annotations` aliased HTMLResponse masked by TYPE_CHECKING param.
        ext_mod_dir = pathlib.Path(tempfile.mkdtemp(prefix="spine-r10-ext-"))
        self.addCleanup(shutil.rmtree, ext_mod_dir, True)
        ext_src = (
            "from __future__ import annotations\n"
            "import typing\n"
            "from fastapi.responses import HTMLResponse as PageResp\n"
            "if typing.TYPE_CHECKING:\n"
            "    class GhostParam:\n"
            "        foo: int\n"
            "def ext_aliased(x: GhostParam | None = None) -> PageResp:\n"
            "    return PageResp('<main><h1>Aliased</h1></main>')\n"
            "def ext_ghost_safe(x: GhostParam | None = None) -> dict:\n"
            "    return {'v': x.foo if x else 0}\n"
        )
        ext_path = ext_mod_dir / "_fictional_ext_r10.py"
        ext_path.write_text(ext_src, encoding="utf-8")
        spec = importlib.util.spec_from_file_location("_fictional_ext_r10", ext_path)
        assert spec is not None and spec.loader is not None
        ext_mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ext_mod)

        # Also test PEP 649 ForwardRef directly via `_type_contains_html_response` and external helper.
        self.assertTrue(_type_contains_html_response(typing.ForwardRef("HTMLResponse")))
        self.assertTrue(_type_contains_html_response(typing.ForwardRef("HTMLResponse | None")))
        self.assertTrue(_endpoint_annotation_declares_html(ext_mod.ext_aliased))
        self.assertFalse(_endpoint_annotation_declares_html(ext_mod.ext_ghost_safe))

        ext_app = FastAPI(openapi_url=None)

        @ext_app.get("/api/fictional-r10-ext-aliased-return")
        def call_ext_aliased():
            return ext_mod.ext_aliased()

        @ext_app.get("/api/fictional-r10-ext-ghost-safe")
        def call_ext_ghost_safe():
            return ext_mod.ext_ghost_safe()

        r_aliased = [r for r in ext_app.router.routes if getattr(r, "path", "") == "/api/fictional-r10-ext-aliased-return"][0]
        r_safe = [r for r in ext_app.router.routes if getattr(r, "path", "") == "/api/fictional-r10-ext-ghost-safe"][0]
        with _restored_routes(api.app):
            _insert_before_catchall(api.app, r_aliased)
            _, v_alias = html_route_inventory(api.app)
            self.assertTrue(
                any("unlisted declared HTML route GET /api/fictional-r10-ext-aliased-return" in v for v in v_alias),
                v_alias,
            )
        with _restored_routes(api.app):
            _insert_before_catchall(api.app, r_safe)
            _, v_safe = html_route_inventory(api.app)
            self.assertEqual(v_safe, [], f"unexpected crash or FP on TYPE_CHECKING GhostParam: {v_safe}")

        # P1 #1 & #3: Cyclic SCC witness cache invalidation AND relative-import sys.modules swap invalidation.
        scc_src = (
            "def leaf():\n"
            "    return {'ok': True}\n"
            "def helper_d():\n"
            "    return leaf()\n"
            "def helper_b(flag=False):\n"
            "    return helper_a(False) if flag else {'b': True}\n"
            "def helper_a(flag=False):\n"
            "    x = helper_b(False) if flag else None\n"
            "    return helper_d()\n"
            "def rel_caller():\n"
            "    from ._fictional_r10_relsub import render\n"
            "    return render()\n"
        )
        relsub_safe_src = "def render():\n    return {'safe': True}\n"
        relsub_html_src = (
            "from fastapi.responses import HTMLResponse\n"
            "def render():\n"
            "    return HTMLResponse('<main><h1>Swapped Rel</h1></main>')\n"
        )
        scc_path = ext_mod_dir / "_fictional_r10_scc.py"
        rel_safe_path = ext_mod_dir / "_fictional_r10_relsub.py"
        rel_html_path = ext_mod_dir / "_fictional_r10_relsub_html.py"
        scc_path.write_text(scc_src, encoding="utf-8")
        rel_safe_path.write_text(relsub_safe_src, encoding="utf-8")
        rel_html_path.write_text(relsub_html_src, encoding="utf-8")

        scc_mod_name = "packages.spine.api._fictional_r10_scc"
        rel_mod_name = "packages.spine.api._fictional_r10_relsub"
        spec_scc = importlib.util.spec_from_file_location(scc_mod_name, scc_path)
        spec_rel_safe = importlib.util.spec_from_file_location(rel_mod_name, rel_safe_path)
        spec_rel_html = importlib.util.spec_from_file_location(rel_mod_name, rel_html_path)
        assert spec_scc and spec_scc.loader and spec_rel_safe and spec_rel_safe.loader and spec_rel_html and spec_rel_html.loader
        scc_mod = importlib.util.module_from_spec(spec_scc)
        scc_mod.__package__ = "packages.spine.api"
        rel_safe_mod = importlib.util.module_from_spec(spec_rel_safe)
        rel_safe_mod.__package__ = "packages.spine.api"
        rel_html_mod = importlib.util.module_from_spec(spec_rel_html)
        rel_html_mod.__package__ = "packages.spine.api"
        sys.modules[scc_mod_name] = scc_mod
        sys.modules[rel_mod_name] = rel_safe_mod
        try:
            spec_rel_safe.loader.exec_module(rel_safe_mod)
            spec_rel_html.loader.exec_module(rel_html_mod)
            spec_scc.loader.exec_module(scc_mod)

            cache_app = FastAPI(openapi_url=None)

            @cache_app.get("/api/fictional-r10-scc-a")
            def ep_scc_a():
                return scc_mod.helper_a(True)

            @cache_app.get("/api/fictional-r10-scc-b")
            def ep_scc_b():
                return scc_mod.helper_b(True)

            @cache_app.get("/api/fictional-r10-rel")
            def ep_rel():
                return scc_mod.rel_caller()

            r_a, r_b, r_rel = [
                r for r in cache_app.router.routes
                if getattr(r, "path", "").startswith("/api/fictional-r10-")
            ]
            with _restored_routes(api.app):
                _insert_before_catchall(api.app, r_a)
                _insert_before_catchall(api.app, r_b)
                _insert_before_catchall(api.app, r_rel)
                # Warm witness cache cleanly.
                _, v_warm = html_route_inventory(api.app)
                self.assertEqual(v_warm, [], f"expected clean warm pass, got {v_warm}")
                # Mutate LEAF inside cyclic SCC -> BOTH /api/fictional-r10-scc-a AND /api/fictional-r10-scc-b must fail!
                scc_mod.leaf = lambda: HTMLResponse(page)
                # Swap relative import target in sys.modules -> /api/fictional-r10-rel must fail!
                sys.modules[rel_mod_name] = rel_html_mod
                _, v_mut = html_route_inventory(api.app)
                for expected_path in ("/api/fictional-r10-scc-a", "/api/fictional-r10-scc-b", "/api/fictional-r10-rel"):
                    self.assertTrue(
                        any(f"unlisted declared HTML route GET {expected_path}" in v for v in v_mut),
                        f"witness cache missed mutation on {expected_path}: {v_mut}",
                    )
        finally:
            for fn_obj in (
                getattr(scc_mod, "leaf", None),
                getattr(scc_mod, "helper_d", None),
                getattr(scc_mod, "helper_b", None),
                getattr(scc_mod, "helper_a", None),
                getattr(scc_mod, "rel_caller", None),
                getattr(rel_safe_mod, "render", None),
                getattr(rel_html_mod, "render", None),
            ):
                if fn_obj is not None:
                    _PROD_LAYER_WITNESS_CACHE.pop((id(fn_obj), 0), None)
            sys.modules.pop(scc_mod_name, None)
            sys.modules.pop(rel_mod_name, None)


def _fictional_render_proxy_page():
    return HTMLResponse("<main><h1>Proxy Page</h1></main>")


def _fictional_depends_response_cls():
    return Response


_FICTIONAL_UNPINNED_PARTIAL = functools.partial(Response, status_code=200)
_FICTIONAL_PARTIAL_NONE = functools.partial(Response, content=None)
_FICTIONAL_JSON_BLANK_MT = functools.partial(JSONResponse, media_type="")
_FICTIONAL_SAFE_JSON_PARTIAL = functools.partial(Response, media_type="application/json")
_FICTIONAL_RESPONSE_DISPATCH_TABLE = {"r": Response}
_FICTIONAL_PROXY_TABLE = types.MappingProxyType({"page": _fictional_render_proxy_page})
_FICTIONAL_SAFE_PROXY_TABLE = types.MappingProxyType({"ok": {"status": "ok"}})


class _FictionalBaseService:
    def _render(self) -> object:
        return HTMLResponse("<main><h1>Super Render</h1></main>")


class _FictionalSubService(_FictionalBaseService):
    def go(self) -> object:
        return super()._render()


def _get_fictional_sub_service() -> _FictionalSubService:
    return _FictionalSubService()


class _FictionalFluentService:
    def _configure(self):
        return self

    def _render(self) -> object:
        return HTMLResponse("<main><h1>Fluent Render</h1></main>")

    def run(self) -> object:
        return self._configure()._render()


def _get_fictional_fluent_service() -> _FictionalFluentService:
    return _FictionalFluentService()


class _FictionalInnerService:
    def render(self) -> object:
        return HTMLResponse("<main><h1>Inner Render</h1></main>")


class _FictionalOuterService:
    def __init__(self) -> None:
        self.inner = _FictionalInnerService()

    def go(self) -> object:
        return self.inner.render()


def _get_fictional_outer_service() -> _FictionalOuterService:
    return _FictionalOuterService()


class _FictionalPageEnum(enum.Enum):
    MAIN = (_fictional_render_proxy_page,)


_FICTIONAL_NS = types.SimpleNamespace(render=_fictional_render_proxy_page)


def _get_fictional_ns():
    return _FICTIONAL_NS


@dataclasses.dataclass
class _FictionalBox:
    render: object


_FICTIONAL_BOX = _FictionalBox(render=_fictional_render_proxy_page)


def _get_fictional_box():
    return _FICTIONAL_BOX


def _get_fictional_yield_svc():
    yield _FictionalInnerService()


async def _get_fictional_async_yield_svc():
    yield _FictionalInnerService()


_FICTIONAL_SINGLETON_SVC = _FictionalInnerService()


def _get_fictional_singleton_svc():
    return _FICTIONAL_SINGLETON_SVC


def _make_fictional_inner():
    return _FictionalInnerService()


def _get_fictional_delegated_svc():
    return _make_fictional_inner()


class _FictionalPropService:
    @property
    def page(self) -> object:
        return HTMLResponse("<main><h1>Property Render</h1></main>")


class _FictionalCachedPropService:
    @functools.cached_property
    def page(self) -> object:
        return HTMLResponse("<main><h1>Cached Property Render</h1></main>")


class _FictionalHtmlDescriptor:
    def __get__(self, obj, objtype=None):
        return HTMLResponse("<main><h1>Descriptor Render</h1></main>")


class _FictionalCustomDescService:
    page = _FictionalHtmlDescriptor()


class _FictionalHolder:
    def __init__(self, fn):
        self.render = fn


_FICTIONAL_HOLDER = _FictionalHolder(_fictional_render_proxy_page)
_FICTIONAL_FIVE_DEEP = [[[[[_fictional_render_proxy_page]]]]]
_FICTIONAL_TWENTY_DEEP: object = _fictional_render_proxy_page
for _ in range(20):
    _FICTIONAL_TWENTY_DEEP = [_FICTIONAL_TWENTY_DEEP]
_FICTIONAL_SAFE_PARTIAL_TABLE = {"p": _FICTIONAL_SAFE_JSON_PARTIAL}
_FICTIONAL_JSON_TABLE = {"j": JSONResponse}


_FICTIONAL_CACHED_HTML = HTMLResponse("<main><h1>Cached HTML</h1></main>")
_FICTIONAL_CACHED_RESP = Response("<main><h1>Cached Resp</h1></main>", media_type="text/html")
_FICTIONAL_PREBUILT_EXC = HTTPException(
    status_code=200,
    detail="<main><h1>Prebuilt Exc</h1></main>",
    headers={"content-type": "text/html; charset=utf-8"},
)
_FICTIONAL_SAFE_EXC = HTTPException(status_code=401, detail="unwitnessed")


class _FictionalHtmlHttpException(HTTPException):
    def __init__(self, detail: str = "<main><h1>Sub Exc</h1></main>") -> None:
        super().__init__(status_code=200, detail=detail, headers={"content-type": "text/html; charset=utf-8"})


class _FictionalPageService:
    def render(self) -> object:
        return HTMLResponse("<main><h1>Service Render</h1></main>")

    def _step1(self) -> object:
        return self._step2()

    def _step2(self) -> object:
        return Response("<main><h1>Chained Self</h1></main>", media_type="text/html")


def _get_fictional_page_service():
    return _FictionalPageService()


def _fictional_opaque_factory():
    return _FictionalPageService()


class _FictionalCallableWrapper:
    """Callable object decorator whose `__wrapped__` holds the HTML-returning endpoint."""

    def __init__(self, fn):
        self._fn = fn
        functools.update_wrapper(self, fn)

    def __call__(self):
        return self._fn()


def _fictional_passthrough(obj):
    return obj


def _fictional_build_with_cls(resp_cls):
    return resp_cls("<main><h1>Partial Class</h1></main>")


class LiveCheckoutRouteCensus(unittest.TestCase):
    def test_live_app_route_census_passes_in_current_checkout_state(self):
        observed, violations = html_route_inventory(api.app)
        self.assertEqual(violations, [], f"unexpected census violations: {violations}")
        self.assertEqual(observed, ENROLLED_HTML_ROUTES)

    def test_cache_invalidates_on_live_mutation_of_globals_annotations_and_route_metadata(self):
        from packages.spine.api import session as session_mod

        # Warm both caches cleanly.
        _, baseline_v = html_route_inventory(api.app)
        self.assertEqual(baseline_v, [], baseline_v)

        # 1. Monkey-patching a transitive production helper global must invalidate layer witnesses.
        orig_secret = session_mod._secret
        try:
            session_mod._secret = lambda: HTMLResponse("<main><h1>Mutated Helper</h1></main>")
            _, v_global = html_route_inventory(api.app)
            self.assertTrue(
                any("unlisted declared HTML route" in v for v in v_global),
                f"cached witness missed mutated production helper global: {v_global}",
            )
        finally:
            session_mod._secret = orig_secret

        healthz_route = next(
            r for r in api.app.router.routes
            if type(r) is APIRoute and getattr(r, "path", None) == "/healthz"
        )

        # 2. Mutating an existing production endpoint's `__annotations__` in place must invalidate.
        orig_ann = dict(getattr(healthz_route.endpoint, "__annotations__", {}))
        orig_annotate = getattr(healthz_route.endpoint, "__annotate__", _MISSING)
        try:
            healthz_route.endpoint.__annotations__ = {**orig_ann, "return": HTMLResponse}
            _, v_ann = html_route_inventory(api.app)
            self.assertTrue(
                any("unlisted declared HTML route GET /healthz" in v for v in v_ann),
                f"cached witness missed mutated endpoint return annotation: {v_ann}",
            )
        finally:
            healthz_route.endpoint.__annotations__ = orig_ann
            if orig_annotate is not _MISSING:
                healthz_route.endpoint.__annotate__ = orig_annotate

        # 3. Mutating an existing production route's `responses` dict in place must invalidate OpenAPI cache.
        orig_responses = dict(healthz_route.responses)
        try:
            healthz_route.responses[418] = {"content": {"text/html": {}}}
            _, v_resp = html_route_inventory(api.app)
            self.assertTrue(
                any("unlisted declared HTML route GET /healthz" in v for v in v_resp),
                f"cached OpenAPI entry missed mutated route.responses: {v_resp}",
            )
        finally:
            healthz_route.responses.clear()
            healthz_route.responses.update(orig_responses)

        _, restored_v = html_route_inventory(api.app)
        self.assertEqual(restored_v, [], restored_v)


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
