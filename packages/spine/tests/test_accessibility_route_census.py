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
     - endpoint return annotations (`-> HTMLResponse`), and
     - endpoint AST bodies (tracing same-module helpers for `HTMLResponse(...)`
       or `Response(..., media_type=...)` returning HTML/broad media).
     NOTE (static ceiling): AST inspection covers Python-source endpoints and
     same-module helpers; dynamically compiled or cross-module untyped helpers
     that return `HTMLResponse` without a declaration or annotation lie outside
     this static check.
  2. Duplicate `(method, path)` `APIRoute` registrations (which would shadow
     an enrolled HTML route in Starlette's first-match dispatch) fail closed.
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
     - `app.user_middleware`: only `packages.spine.api.ask_door.DoorPolicy`,
     - `app.exception_handlers`: only FastAPI defaults + `packages.spine.api.app.validation_refused`,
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
import inspect
import pathlib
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
from fastapi.responses import HTMLResponse, Response
from fastapi.routing import APIRoute, iter_route_contexts
from fastapi.staticfiles import StaticFiles
from fastapi.testclient import TestClient
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.routing import BaseRoute, Host, Mount, Route, Router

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

FIXTURE_SPA_INDEX = (
    "<!doctype html><html lang='en'><head><title>Fictional Console Shell</title></head>"
    "<body><main><h1>Fictional Console Shell</h1><div id='root'></div></main></body></html>"
)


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


def _live_declares_html(route_ctx, schema: dict) -> bool:
    response_cls = getattr(route_ctx, "response_class", None)
    if isinstance(response_cls, DefaultPlaceholder):
        response_cls = response_cls.value
    if response_cls is not None and _is_broad_or_html_media(getattr(response_cls, "media_type", None)):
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


def _type_contains_html_response(annotation: object) -> bool:
    if annotation is None or annotation is inspect.Parameter.empty:
        return False
    if isinstance(annotation, str):
        return "HTMLResponse" in annotation
    if isinstance(annotation, type):
        return issubclass(annotation, HTMLResponse)
    origin = typing.get_origin(annotation)
    if origin is not None:
        return any(_type_contains_html_response(arg) for arg in typing.get_args(annotation))
    return False


def _endpoint_annotation_declares_html(endpoint) -> bool:
    if endpoint is None:
        return False
    try:
        sig = inspect.signature(endpoint)
        if _type_contains_html_response(sig.return_annotation):
            return True
    except (TypeError, ValueError):
        pass
    try:
        hints = typing.get_type_hints(endpoint)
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


def _endpoint_body_returns_html(fn, *, visited: set[int] | None = None) -> bool:
    """Statically inspect `fn` and same-module helper calls for HTML/broad-media Response construction."""
    if fn is None or not callable(fn):
        return False
    if visited is None:
        visited = set()
    if id(fn) in visited:
        return False
    visited.add(id(fn))
    try:
        source = textwrap.dedent(inspect.getsource(fn))
        tree = ast.parse(source)
    except (OSError, TypeError, SyntaxError):
        return False

    env = getattr(fn, "__globals__", {}) or {}
    fn_module = getattr(fn, "__module__", None)
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func_name = node.func.attr if isinstance(node.func, ast.Attribute) else (
            node.func.id if isinstance(node.func, ast.Name) else None
        )
        resolved = _resolve_ast_target(node.func, env)
        if func_name == "HTMLResponse" or (isinstance(resolved, type) and issubclass(resolved, HTMLResponse)):
            return True
        if isinstance(resolved, type) and issubclass(resolved, Response):
            if _is_broad_or_html_media(getattr(resolved, "media_type", None)):
                return True
            for kw in node.keywords:
                if kw.arg == "media_type" and isinstance(kw.value, ast.Constant) and isinstance(kw.value.value, str):
                    if _is_broad_or_html_media(kw.value.value):
                        return True
        elif func_name in {"Response", "StreamingResponse", "PlainTextResponse", "FileResponse"}:
            for kw in node.keywords:
                if kw.arg == "media_type" and isinstance(kw.value, ast.Constant) and isinstance(kw.value.value, str):
                    if _is_broad_or_html_media(kw.value.value):
                        return True
        # Trace same-module helper functions (e.g. create_report -> _appeal).
        if (
            callable(resolved)
            and not isinstance(resolved, type)
            and getattr(resolved, "__module__", None) == fn_module
            and id(resolved) not in visited
        ):
            if _endpoint_body_returns_html(resolved, visited=visited):
                return True
    return False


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


def _audit_non_route_seams(app: FastAPI) -> list[str]:
    violations: list[str] = []
    for mw in getattr(app, "user_middleware", ()):
        cls = getattr(mw, "cls", None)
        ident = (getattr(cls, "__module__", None), getattr(cls, "__qualname__", None))
        if ident not in ALLOWED_MIDDLEWARE:
            violations.append(f"forbidden middleware {ident[0]}.{ident[1]}")
    for exc_or_status, handler in (getattr(app, "exception_handlers", {}) or {}).items():
        ident = (getattr(handler, "__module__", None), getattr(handler, "__qualname__", None))
        if ident not in ALLOWED_EXCEPTION_HANDLERS:
            violations.append(
                f"forbidden exception handler for {exc_or_status!r}: {ident[0]}.{ident[1]}"
            )
    default_handler = getattr(app.router, "default", None)
    default_fn = getattr(default_handler, "__func__", default_handler)
    if default_fn is not Router.not_found:
        violations.append(
            f"forbidden app.router.default replacement: "
            f"{getattr(default_fn, '__module__', None)}.{getattr(default_fn, '__qualname__', None)}"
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
    violations: list[str] = []
    assets_mounts = 0
    spa_routes = 0

    violations.extend(_audit_non_route_seams(app))

    for low_pri in _collect_low_priority_routes(app):
        violations.append(
            f"forbidden low-priority/frontend route {_low_priority_label(low_pri)} — "
            "app.frontend/router.frontend mounts are refused"
        )

    for ctx in iter_route_contexts(app.routes):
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
                mount_path = ctx.path or getattr(orig, "path", None)
                violations.append(
                    f"forbidden Mount at {mount_path!r} "
                    f"(name={getattr(orig, 'name', None)!r}, app={type(getattr(orig, 'app', None)).__name__}, "
                    f"html={getattr(getattr(orig, 'app', None), 'html', None)!r}, "
                    f"top_level={ctx._route_context is None})"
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
            live_html = (
                _live_declares_html(ctx, schema)
                or _endpoint_annotation_declares_html(orig.endpoint)
                or _endpoint_body_returns_html(orig.endpoint)
            )
            for method in sorted(methods):
                pair = (method, path)
                if pair in seen_api_routes:
                    violations.append(f"duplicate APIRoute {method} {path} shadows an existing route")
                else:
                    seen_api_routes.add(pair)
                declares_html = live_html or _schema_declares_html(schema, ctx.path_format, method)
                if declares_html:
                    observed_html.add(pair)
                elif not _is_machine_path(path):
                    violations.append(
                        f"unclassified non-machine route {method} {path} outside enrolled HTML census"
                    )
            continue

        if isinstance(orig, Route):
            violations.append(
                f"forbidden raw Starlette Route at {ctx.path or getattr(orig, 'path', None)!r} "
                f"(methods={sorted(getattr(orig, 'methods', ()) or ())})"
            )
            continue

        violations.append(
            f"forbidden unknown BaseRoute subclass {type(orig).__name__} at {ctx.path or getattr(orig, 'path', None)!r}"
        )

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
    saved_middleware = list(app.user_middleware)
    saved_exc_handlers = dict(app.exception_handlers)
    saved_default = app.router.default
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
        app.user_middleware[:] = saved_middleware
        app.exception_handlers.clear()
        app.exception_handlers.update(saved_exc_handlers)
        app.router.default = saved_default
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
