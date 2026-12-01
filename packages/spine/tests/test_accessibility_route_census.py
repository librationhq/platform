"""Fail-closed route census for `packages.spine.api.app.app` (no browser, no DB).

Declared read scope (fail-closed):
  This census enumerates EVERY route registered on `packages.spine.api.app.app`
  (including routes added via `APIRouter` / `include_router`) and verifies:
  1. The declared HTML member-page routes match `ENROLLED_HTML_ROUTES` exactly
     (checking `response_class`, `responses`, `openapi_extra`, and the
     published OpenAPI document including local `#/` `$ref` targets).
  2. Every remaining FastAPI `APIRoute` is either:
     - a non-HTML machine route under `/api/`, `/webhooks/`, or `/healthz`
       that declares no `text/html` media type anywhere, OR
     - the single console-build SPA catch-all (`GET /{spa_path:path}`,
       `name="console_spa"`, `include_in_schema=False`), which serves the
       client-routed SPA shell when `web/dist` is built and is explicitly
       outside the declared server-rendered HTML route table.
  3. At most one `starlette.routing.Mount` is permitted: the console build's
     `/assets` static mount (`name="console-assets"`, exact `StaticFiles` app,
     paired with `console_spa` when `web/dist` is mounted).
  4. FastAPI's built-in docs routes (`/openapi.json`, `/docs`,
     `/docs/oauth2-redirect`, `/redoc`) are ignored only when verified as
     `fastapi.applications.FastAPI.setup` endpoints.
  5. Everything else FAILS CLOSED:
     - EVERY `starlette.routing.Host` (including host collisions with an
       enrolled path),
     - EVERY other `starlette.routing.Mount` (repeated mounts of the same
       sub-app, wrapped/ASGI-middleware mounts, arbitrary sub-app mounts, or
       duplicate `/assets` mounts),
     - EVERY non-builtin raw `starlette.routing.Route`,
     - EVERY unknown `starlette.routing.BaseRoute` subclass,
     - EVERY unlisted route declaring `text/html` or sitting outside the
       explicit machine prefixes (`/api/`, `/webhooks/`, `/healthz`).

Both unbuilt (`web/dist` absent) and built (`mount_console` with a fictional
`web/dist` on disk) states are exercised identically; synthetic test routes
are inserted ahead of any `/{spa_path:path}` catch-all and restored verbatim.
"""
from __future__ import annotations

import pathlib
import shutil
import tempfile
import unittest
from collections.abc import Iterator
from contextlib import contextmanager
from urllib.parse import unquote

from fastapi import APIRouter, FastAPI
from fastapi.datastructures import DefaultPlaceholder
from fastapi.responses import HTMLResponse
from fastapi.routing import APIRoute, iter_route_contexts
from fastapi.staticfiles import StaticFiles
from fastapi.testclient import TestClient
from starlette.routing import BaseRoute, Host, Mount, Route

from packages.spine.api import app as api

# Exact enrolled server-rendered HTML routes on `packages.spine.api.app.app`.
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
})

MACHINE_PATH_PREFIXES: tuple[str, ...] = ("/api/", "/webhooks/")
MACHINE_EXACT_PATHS: frozenset[str] = frozenset({"/healthz"})
SPA_CATCHALL_PATH = "/{spa_path:path}"
ASSETS_MOUNT_PATH = "/assets"
ASSETS_MOUNT_NAME = "console-assets"
SPA_ROUTE_NAME = "console_spa"

FIXTURE_SPA_INDEX = (
    "<!doctype html><html lang='en'><head><title>Fictional Console Shell</title></head>"
    "<body><main><h1>Fictional Console Shell</h1><div id='root'></div></main></body></html>"
)


def is_html(media_type: str | None) -> bool:
    return bool(media_type and media_type.split(";", 1)[0].strip().lower() == "text/html")


_is_html_media = is_html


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


def _schema_declares_html(schema: dict, path: str | None, method: str) -> bool:
    path_item = (schema.get("paths") or {}).get(path)
    for item in _schema_objects(schema, path_item):
        operation = item.get(method.lower())
        if not isinstance(operation, dict):
            continue
        for response in (operation.get("responses") or {}).values():
            for resolved in _schema_objects(schema, response):
                content = resolved.get("content") or {}
                if isinstance(content, dict) and any(_is_html_media(mt) for mt in content):
                    return True
    return False


def _live_declares_html(route_ctx, schema: dict) -> bool:
    response_cls = getattr(route_ctx, "response_class", None)
    if isinstance(response_cls, DefaultPlaceholder):
        response_cls = response_cls.value
    if response_cls is not None and _is_html_media(getattr(response_cls, "media_type", None)):
        return True
    responses = getattr(route_ctx, "responses", None) or {}
    for details in responses.values():
        if not isinstance(details, dict):
            continue
        content = details.get("content") or {}
        if isinstance(content, dict) and any(_is_html_media(mt) for mt in content):
            return True
    extra = getattr(route_ctx, "openapi_extra", None) or {}
    if isinstance(extra, dict):
        for response in (extra.get("responses") or {}).values():
            for resolved in _schema_objects(schema, response):
                content = resolved.get("content") or {}
                if isinstance(content, dict) and any(_is_html_media(mt) for mt in content):
                    return True
    return False


def _is_fastapi_builtin_route(route: BaseRoute) -> bool:
    endpoint = getattr(route, "endpoint", None)
    return (
        type(route) is Route
        and getattr(endpoint, "__module__", "") == "fastapi.applications"
        and getattr(endpoint, "__qualname__", "").startswith("FastAPI.setup.<locals>.")
    )


def _is_allowed_assets_mount(route: BaseRoute) -> bool:
    return (
        type(route) is Mount
        and getattr(route, "path", None) == ASSETS_MOUNT_PATH
        and getattr(route, "name", None) == ASSETS_MOUNT_NAME
        and type(getattr(route, "app", None)) is StaticFiles
    )


def _is_allowed_spa_catchall(orig: BaseRoute, methods: set[str], path: str | None) -> bool:
    return (
        type(orig) is APIRoute
        and path == SPA_CATCHALL_PATH
        and getattr(orig, "name", None) == SPA_ROUTE_NAME
        and methods == {"GET"}
        and getattr(orig, "include_in_schema", True) is False
    )


def _is_machine_path(path: str) -> bool:
    return path in MACHINE_EXACT_PATHS or path.startswith(MACHINE_PATH_PREFIXES)


def html_route_inventory(app: FastAPI) -> tuple[set[tuple[str, str]], list[str]]:
    """Return `(observed_html_routes, violations)` for `app`, failing closed on unknown shapes."""
    # Recompute live schema so temporary test mutations are always reflected.
    saved_schema = app.openapi_schema
    app.openapi_schema = None
    try:
        schema = app.openapi()
    finally:
        app.openapi_schema = saved_schema

    observed_html: set[tuple[str, str]] = set()
    violations: list[str] = []
    assets_mounts = 0
    spa_routes = 0

    for ctx in iter_route_contexts(app.routes):
        orig = ctx.original_route
        if _is_fastapi_builtin_route(orig):
            continue

        if isinstance(orig, Host):
            violations.append(
                f"forbidden Host route {getattr(orig, 'host', None)!r} — host-dispatched mounts are refused"
            )
            continue

        if isinstance(orig, Mount):
            if _is_allowed_assets_mount(orig):
                assets_mounts += 1
                if assets_mounts > 1:
                    violations.append(f"duplicate console-assets Mount at {orig.path!r}")
            else:
                violations.append(
                    f"forbidden Mount at {getattr(orig, 'path', None)!r} "
                    f"(name={getattr(orig, 'name', None)!r}, app={type(getattr(orig, 'app', None)).__name__})"
                )
            continue

        if type(orig) is APIRoute:
            path = ctx.path
            methods = {m for m in (ctx.methods or ()) if m != "HEAD"}
            if not path or not methods:
                violations.append(f"malformed APIRoute path={path!r} methods={methods!r}")
                continue
            if _is_allowed_spa_catchall(orig, methods, path):
                spa_routes += 1
                if spa_routes > 1:
                    violations.append(f"duplicate SPA catch-all route at {path!r}")
                continue
            live_html = _live_declares_html(ctx, schema)
            for method in sorted(methods):
                declares_html = live_html or _schema_declares_html(schema, ctx.path_format, method)
                if declares_html:
                    observed_html.add((method, path))
                elif not _is_machine_path(path):
                    violations.append(
                        f"unclassified non-machine route {method} {path} outside enrolled HTML census"
                    )
            continue

        if isinstance(orig, Route):
            violations.append(
                f"forbidden raw Starlette Route at {getattr(orig, 'path', None)!r} "
                f"(methods={sorted(getattr(orig, 'methods', ()) or ())})"
            )
            continue

        violations.append(
            f"forbidden unknown BaseRoute subclass {type(orig).__name__} at {getattr(orig, 'path', None)!r}"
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
    saved_schema = app.openapi_schema
    try:
        yield
    finally:
        app.router.routes[:] = saved_routes
        app.openapi_schema = saved_schema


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
        observed, violations = audit_app_routes(api.app)
        self.assertEqual(violations, [], f"unexpected census violations: {violations}")
        self.assertEqual(observed, ENROLLED_HTML_ROUTES)
        has_assets = any(_is_allowed_assets_mount(r) for r in api.app.router.routes)
        has_spa = any(getattr(r, "path", None) == SPA_CATCHALL_PATH for r in api.app.router.routes)
        self.assertEqual((has_assets, has_spa), (self.expected_console_built, self.expected_console_built))

    def test_baseline_app_passes_exact_enrolled_html_census(self):
        self._assert_clean_baseline()
        if self.expected_console_built:
            with TestClient(api.app, base_url="http://example.edu") as client:
                spa = client.get("/console")
                self.assertEqual(spa.status_code, 200)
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
                self.assertEqual(resp.headers["content-type"].split(";")[0], "text/html")
                self.assertIn("Fictional directions", resp.text)
            _, violations = audit_app_routes(api.app)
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
            _, violations = audit_app_routes(api.app)
        self.assertTrue(any(f"unlisted declared HTML route GET {path}" in v for v in violations), violations)

    def test_declared_mixed_html_via_responses_openapi_extra_and_local_ref_is_refused(self):
        alternative = {"description": "Fictional HTML help", "content": {"text/html": {}}}
        ref_path = "#/components/responses/FictionalHtmlHelp"
        declarations = (
            ("responses", {"responses": {406: alternative}}, None),
            ("openapi_extra", {"openapi_extra": {"responses": {"406": alternative}}}, None),
            ("local_ref", {"openapi_extra": {"responses": {"406": {"$ref": ref_path}}}}, alternative),
        )
        for label, kwargs, component in declarations:
            with self.subTest(declaration=label):
                path = f"/api/fictional-mixed-{label}"
                scratch = FastAPI()

                @scratch.get(path, **kwargs)
                def mixed(need_help: bool = False):
                    if need_help:
                        return HTMLResponse("<main><h1>Mixed help</h1></main>", status_code=406)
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
                        with TestClient(api.app, base_url="http://example.edu") as client:
                            self.assertEqual(client.get(path).json(), {"ready": True})
                            html_resp = client.get(path, params={"need_help": "true"})
                            self.assertEqual(html_resp.status_code, 406)
                            self.assertEqual(html_resp.headers["content-type"].split(";")[0], "text/html")
                        _, violations = audit_app_routes(api.app)
                    finally:
                        api.app.openapi = orig_openapi
                self.assertTrue(any(f"unlisted declared HTML route GET {path}" in v for v in violations), violations)

    def test_undeclared_non_machine_route_outside_api_prefix_is_refused(self):
        path = "/fictional-member/untyped-page"
        scratch = FastAPI()

        @scratch.get(path)
        def untyped():
            return HTMLResponse("<main><h1>Untyped page</h1></main>")

        with _restored_routes(api.app):
            _insert_before_catchall(api.app, scratch.router.routes[-1])
            with TestClient(api.app, base_url="http://example.edu") as client:
                resp = client.get(path)
                self.assertEqual(resp.status_code, 200)
                self.assertIn("Untyped page", resp.text)
            _, violations = audit_app_routes(api.app)
        self.assertTrue(any(f"unclassified non-machine route GET {path}" in v for v in violations), violations)

    def test_host_route_is_refused_even_when_colliding_with_enrolled_path(self):
        # Cures #1176 Finding 2: Host colliding with enrolled `/ask` must fail closed.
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
            _, violations = audit_app_routes(api.app)
        self.assertTrue(any("forbidden Host route" in v for v in violations), violations)

    def test_repeated_mount_of_same_sub_app_is_refused(self):
        # Cures #1176 Finding 3: mounting the same sub-app twice (even first at an enrolled path) fails closed.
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
            _, violations = audit_app_routes(api.app)
        self.assertGreaterEqual(sum("forbidden Mount" in v for v in violations), 2, violations)

    def test_wrapped_asgi_middleware_mount_is_refused(self):
        # Cures #1176 Finding 4: ASGI-wrapped mounts without `.routes` fail closed even at `/ask` or `/assets`.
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
                _, violations = audit_app_routes(api.app)
                self.assertTrue(any("forbidden Mount" in v for v in violations), violations)

    def test_duplicate_assets_mount_and_unpaired_mount_are_refused(self):
        extra_dir = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        with _restored_routes(api.app):
            _insert_before_catchall(
                api.app,
                Mount(ASSETS_MOUNT_PATH, app=StaticFiles(directory=extra_dir), name=ASSETS_MOUNT_NAME),
            )
            _, violations = audit_app_routes(api.app)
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
            _, violations = audit_app_routes(api.app)
        self.assertTrue(any("forbidden raw Starlette Route" in v for v in violations), violations)

        with _restored_routes(api.app):
            _insert_before_catchall(api.app, CustomUnknownRoute())
            _, violations = audit_app_routes(api.app)
        self.assertTrue(any("forbidden unknown BaseRoute subclass CustomUnknownRoute" in v for v in violations), violations)

    def test_removed_enrolled_html_route_is_reported(self):
        with _restored_routes(api.app):
            # Remove one enrolled HTML route (`GET /n/{token}`) directly from app.router.routes.
            api.app.router.routes[:] = [
                r for r in api.app.router.routes
                if not (getattr(r, "path", None) == "/n/{token}" and "GET" in (getattr(r, "methods", None) or ()))
            ]
            _, violations = audit_app_routes(api.app)
        self.assertTrue(any("missing enrolled HTML route GET /n/{token}" in v for v in violations), violations)


class LiveCheckoutRouteCensus(unittest.TestCase):
    def test_live_app_route_census_passes_in_current_checkout_state(self):
        observed, violations = audit_app_routes(api.app)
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


if __name__ == "__main__":
    unittest.main()
