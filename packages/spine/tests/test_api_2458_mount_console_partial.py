"""Regression witnesses for issue #2458: `mount_console` must not shadow
earlier `Match.PARTIAL` routes on `GET` or mishandle `/assets` requests.

Covers all three #2458 legs on the real `api.app` and on isolated / prefixed
`FastAPI` apps, all zero-DB through `TestClient`:
  1. `GET /n/{token}/{word}` must keep `405` + `Allow: POST` + `_PAGE_HEADERS`
     (never `200 OK` SPA HTML without capability-token protection headers).
  2. Every `POST`-only `/api/*` and `/webhooks/*` route (derived from the live
     route table) must keep `405` + `Allow` on `GET` (never downgraded to `404`).
  3. Non-GET requests to nonexistent `/assets/*` (and `/assets/`) must return
     flat JSON `404` without `Allow`, while bare `GET /assets` (and case /
     slash variants) must return flat JSON `404` rather than `200 OK` SPA HTML.
"""
import importlib
import pathlib
import re
import tempfile
import unittest

from fastapi import APIRouter, FastAPI
from fastapi.routing import iter_route_contexts
from fastapi.testclient import TestClient
from starlette.exceptions import HTTPException as StarletteHTTPException

api = importlib.import_module("packages.spine.api.app")

BASE_URL = "http://example.edu"
HTML = {"Accept": "text/html,application/xhtml+xml;q=0.9"}
JSON = {"Accept": "application/json"}
SHELL = (
    "<!doctype html><html lang=en><head><title>Fictional console</title></head>"
    "<body><!--spa-2458-fixture--><div id=\"root\"></div></body></html>"
)
ASSET_JS = "// fictional asset fixture 2458\n"
FICTIONAL_UUID = "00000000-0000-4000-8000-000000000001"
_PARAM_RE = re.compile(r"\{([^}:]+)(?::[^}]+)?\}")


def _strip_console_routes(routes):
    return [
        route for route in routes
        if getattr(route, "path", None) != "/{spa_path:path}"
        and getattr(route, "name", None) != "console-assets"
    ]


def _materialize_path(template: str) -> str:
    def _sub(match: re.Match[str]) -> str:
        name = match.group(1)
        if name == "audience_idx":
            return "0"
        if name == "word":
            return "yes"
        return FICTIONAL_UUID

    return _PARAM_RE.sub(_sub, template)


class MountConsoleMatchPartialRegressionTest(unittest.TestCase):
    """Drive the real `api.app` with a fictional `web/dist` mounted."""

    @classmethod
    def setUpClass(cls):
        cls._tmpdir = tempfile.TemporaryDirectory(prefix="spine-2458-dist-")
        cls.dist = pathlib.Path(cls._tmpdir.name)
        (cls.dist / "assets").mkdir()
        (cls.dist / "assets" / "app.js").write_text(ASSET_JS, encoding="utf-8")
        (cls.dist / "index.html").write_text(SHELL, encoding="utf-8")

        cls._saved_routes = list(api.app.router.routes)
        cls._saved_schema = api.app.openapi_schema

        # Snapshot unmounted OpenAPI schema and unmounted baseline responses.
        api.app.router.routes[:] = _strip_console_routes(cls._saved_routes)
        api.app.openapi_schema = None
        cls._unmounted_schema = api.app.openapi()

        # Mount fictional console build last, as in production.
        api.mount_console(api.app, cls.dist)
        api.app.openapi_schema = None
        cls._mounted_schema = api.app.openapi()

        cls.client = TestClient(
            api.app, base_url=BASE_URL, raise_server_exceptions=False,
        )

    @classmethod
    def tearDownClass(cls):
        cls.client.close()
        api.app.router.routes[:] = cls._saved_routes
        api.app.openapi_schema = cls._saved_schema
        cls._tmpdir.cleanup()

    def _assert_flat_json_404(self, reply, method: str, label: str):
        self.assertEqual(
            reply.status_code, 404,
            f"{label}: expected 404, got {reply.status_code} {reply.text!r}",
        )
        self.assertNotIn(
            "allow", reply.headers,
            f"{label}: unexpected Allow header {reply.headers.get('allow')!r}",
        )
        self.assertTrue(
            reply.headers.get("content-type", "").startswith("application/json"),
            f"{label}: expected application/json, got {reply.headers.get('content-type')!r}",
        )
        self.assertNotIn("spa-2458-fixture", reply.text, label)
        if method != "HEAD":
            self.assertEqual(reply.json(), {"detail": "Not Found"}, label)

    def test_leg1_get_ride_back_capability_url_preserves_405_allow_and_page_headers(self):
        """`GET /n/{token}/{word}` must return 405 (`Allow: POST`) with all
        `_PAGE_HEADERS` on browser requests — never 200 SPA HTML."""
        for path in (
            f"/n/{FICTIONAL_UUID}/yes",
            f"/n/{FICTIONAL_UUID}/no",
            f"/n/{FICTIONAL_UUID}/unsure",
            "/n/fictional-token/yes",
        ):
            with self.subTest(path=path, accept="html"):
                reply = self.client.get(path, headers=HTML)
                self.assertEqual(
                    reply.status_code, 405,
                    f"GET {path} (html): expected 405, got {reply.status_code}",
                )
                self.assertIn("POST", reply.headers.get("allow", ""))
                self.assertTrue(reply.headers["content-type"].startswith("text/html"))
                self.assertIn("<h1>This page does not support that action</h1>", reply.text)
                self.assertNotIn("spa-2458-fixture", reply.text)
                for header_name, expected_val in api._PAGE_HEADERS.items():
                    self.assertEqual(
                        reply.headers.get(header_name.lower()),
                        expected_val,
                        f"GET {path}: missing/wrong {header_name}",
                    )

            for label, hdrs in (("json", JSON), ("default", {})):
                with self.subTest(path=path, accept=label):
                    reply = self.client.get(path, headers=hdrs)
                    self.assertEqual(reply.status_code, 405, f"GET {path} ({label})")
                    self.assertIn("POST", reply.headers.get("allow", ""))
                    self.assertEqual(reply.json(), {"detail": "Method Not Allowed"})
                    self.assertNotIn("spa-2458-fixture", reply.text)

        # Control: `HEAD /n/{token}/{word}` also preserves 405 + Allow: POST.
        head_reply = self.client.head(f"/n/{FICTIONAL_UUID}/yes", headers=HTML)
        self.assertEqual(head_reply.status_code, 405)
        self.assertIn("POST", head_reply.headers.get("allow", ""))

        # Control: genuinely unmatched malformed `/n/` still lands on SPA shell.
        stranded = self.client.get("/n/", headers=HTML)
        self.assertEqual((stranded.status_code, stranded.text), (200, SHELL))

    def test_leg2_all_post_only_machine_routes_return_405_with_allow_on_get(self):
        """Derive EVERY non-GET `/api/*` and `/webhooks/*` route from the live
        route table and verify `GET` returns 405 + `Allow` (never 404/200)."""
        methods_by_path: dict[str, set[str]] = {}
        for ctx in iter_route_contexts(_strip_console_routes(api.app.router.routes)):
            if ctx.path and ctx.methods:
                methods_by_path.setdefault(ctx.path, set()).update(ctx.methods)

        machine_non_get = {
            path: sorted(methods)
            for path, methods in sorted(methods_by_path.items())
            if "GET" not in methods
            and (path.startswith("/api/") or path.startswith("/webhooks/"))
        }
        # Population guard: issue #2458 identified 42 POST-only machine routes.
        self.assertGreaterEqual(
            len(machine_non_get), 42,
            f"expected >= 42 non-GET machine routes, found {len(machine_non_get)}",
        )

        for template, declared_methods in machine_non_get.items():
            concrete = _materialize_path(template)
            for accept_label, hdrs in (("json", JSON), ("html", HTML)):
                with self.subTest(path=template, accept=accept_label):
                    reply = self.client.get(concrete, headers=hdrs)
                    self.assertEqual(
                        reply.status_code, 405,
                        f"GET {concrete} ({template}, {accept_label}): "
                        f"expected 405, got {reply.status_code} {reply.text!r}",
                    )
                    allow_tokens = {
                        part.strip()
                        for part in reply.headers.get("allow", "").split(",")
                        if part.strip()
                    }
                    for method in declared_methods:
                        self.assertIn(
                            method, allow_tokens,
                            f"GET {concrete}: {method} missing from Allow={reply.headers.get('allow')!r}",
                        )
                    self.assertTrue(
                        reply.headers.get("content-type", "").startswith("application/json"),
                        f"GET {concrete}: expected application/json",
                    )
                    self.assertEqual(reply.json(), {"detail": "Method Not Allowed"})
                    self.assertNotIn("spa-2458-fixture", reply.text)

        # Controls: nonexistent machine paths and normalized bypass shapes stay 404.
        for url in (
            "/api",
            "/api/nonexistent",
            "/webhooks",
            "/webhooks/nonexistent",
            f"{BASE_URL}//api/reports",
            f"{BASE_URL}/API/reports",
            f"{BASE_URL}/WEBHOOKS/sms/inbound",
        ):
            with self.subTest(control=url):
                reply = self.client.get(url, headers=HTML)
                self._assert_flat_json_404(reply, "GET", f"GET {url}")

    def test_leg3_assets_non_get_misses_and_bare_assets_return_clean_404(self):
        """Non-GET requests to nonexistent `/assets/*` (and `/assets/`) must
        return flat JSON 404 without `Allow`; bare `GET /assets` and case/slash
        variants must return flat JSON 404 rather than 200 SPA HTML."""
        for method in ("POST", "PUT", "DELETE", "PATCH", "OPTIONS"):
            for path in ("/assets/missing.js", "/assets/", "/assets", "/assets/..%2findex.html"):
                for accept_label, hdrs in (("html", HTML), ("json", JSON), ("none", {})):
                    label = f"{method} {path} ({accept_label})"
                    with self.subTest(case=label):
                        reply = self.client.request(method, path, headers=hdrs)
                        self._assert_flat_json_404(reply, method, label)

        for url in (
            "/assets",
            f"{BASE_URL}//assets",
            f"{BASE_URL}/ASSETS",
            f"{BASE_URL}/ASSETS/missing.js",
            f"{BASE_URL}//assets/app.js",
            f"{BASE_URL}/%61ssets",
        ):
            for accept_label, hdrs in (("html", HTML), ("json", JSON)):
                label = f"GET {url} ({accept_label})"
                with self.subTest(case=label):
                    reply = self.client.get(url, headers=hdrs)
                    self._assert_flat_json_404(reply, "GET", label)

        # Controls: existing asset serves 200 on GET/HEAD and 405 on POST;
        # missing asset serves 404 on GET/HEAD.
        ok_get = self.client.get("/assets/app.js")
        self.assertEqual((ok_get.status_code, ok_get.text), (200, ASSET_JS))
        ok_head = self.client.head("/assets/app.js")
        self.assertEqual(ok_head.status_code, 200)

        existing_post = self.client.post("/assets/app.js", headers=HTML)
        self.assertEqual(existing_post.status_code, 405)
        self.assertEqual(existing_post.json(), {"detail": "Method Not Allowed"})
        self.assertIn("GET", existing_post.headers.get("allow", ""))
        self.assertIn("HEAD", existing_post.headers.get("allow", ""))

        missing_head = self.client.head("/assets/missing.js", headers=HTML)
        self._assert_flat_json_404(missing_head, "HEAD", "HEAD /assets/missing.js")

    def test_openapi_schema_unchanged_by_mount_console(self):
        self.assertEqual(self._mounted_schema, self._unmounted_schema)


class MountConsolePrefixedAndIsolatedPartialTest(unittest.TestCase):
    """Exercise prefixed `root_path`, sub-app mounts, multi-method partials,
    and empty `dist` directories."""

    def setUp(self):
        self._tmpdir = tempfile.TemporaryDirectory(prefix="spine-2458-iso-")
        self.addCleanup(self._tmpdir.cleanup)
        self.dist = pathlib.Path(self._tmpdir.name)
        (self.dist / "assets").mkdir()
        (self.dist / "assets" / "app.js").write_text(ASSET_JS, encoding="utf-8")
        (self.dist / "index.html").write_text(SHELL, encoding="utf-8")

    def _build_app(self, *, with_browser_handlers: bool) -> FastAPI:
        kwargs = {}
        if with_browser_handlers:
            kwargs["exception_handlers"] = {
                StarletteHTTPException: api.browser_http_error,
                Exception: api.browser_server_error,
            }
        target = FastAPI(**kwargs)
        sub = APIRouter(prefix="/api/sub")

        @sub.post("/do")
        def sub_do():
            return {"ok": True}

        target.include_router(sub)

        @target.post("/api/action")
        def action():
            return {"ok": True}

        @target.post("/api/multi")
        def multi_post():
            return {"ok": "post"}

        @target.put("/api/multi")
        def multi_put():
            return {"ok": "put"}

        @target.post("/n/{token}/{word}")
        def answer(token: str, word: str):
            return {"token": token, "word": word}

        return target

    def test_root_path_prefixed_mount_preserves_all_three_legs(self):
        for with_browser_handlers in (True, False):
            with self.subTest(with_browser_handlers=with_browser_handlers):
                target = self._build_app(with_browser_handlers=with_browser_handlers)
                api.mount_console(target, self.dist)
                with TestClient(
                    target, base_url=BASE_URL, root_path="/campus",
                    raise_server_exceptions=False,
                ) as client:
                    # Leg 1
                    cap = client.get(f"/campus/n/{FICTIONAL_UUID}/yes", headers=HTML)
                    self.assertEqual(cap.status_code, 405)
                    self.assertIn("POST", cap.headers.get("allow", ""))
                    for header_name, expected_val in api._PAGE_HEADERS.items():
                        self.assertEqual(cap.headers.get(header_name.lower()), expected_val)
                    self.assertNotIn("spa-2458-fixture", cap.text)

                    # Leg 2 (direct, included router, multi-method)
                    for path, expected_methods in (
                        ("/campus/api/action", {"POST"}),
                        ("/campus/api/sub/do", {"POST"}),
                        ("/campus/api/multi", {"POST", "PUT"}),
                    ):
                        reply = client.get(path, headers=JSON)
                        self.assertEqual(reply.status_code, 405, path)
                        allow = {
                            p.strip() for p in reply.headers.get("allow", "").split(",") if p.strip()
                        }
                        self.assertTrue(expected_methods <= allow, (path, allow))

                    # Leg 3
                    for method, path in (
                        ("POST", "/campus/assets/missing.js"),
                        ("DELETE", "/campus/assets/missing.js"),
                        ("OPTIONS", "/campus/assets/missing.js"),
                        ("POST", "/campus/assets/"),
                        ("GET", "/campus/assets"),
                        ("POST", "/campus/assets"),
                    ):
                        reply = client.request(method, path, headers=HTML)
                        self.assertEqual(reply.status_code, 404, f"{method} {path}")
                        self.assertNotIn("allow", reply.headers, f"{method} {path}")
                        self.assertEqual(reply.json(), {"detail": "Not Found"}, f"{method} {path}")
                        self.assertNotIn("spa-2458-fixture", reply.text, f"{method} {path}")

                    # Existing asset under root_path
                    asset_405 = client.post("/campus/assets/app.js", headers=HTML)
                    self.assertEqual(asset_405.status_code, 405)
                    self.assertIn("GET", asset_405.headers.get("allow", ""))

                    # SPA deep link under root_path still serves 200
                    spa = client.get("/campus/queue", headers=HTML)
                    self.assertEqual((spa.status_code, spa.text), (200, SHELL))

    def test_mounted_subapp_preserves_partial_405_and_assets_404(self):
        parent = FastAPI()
        child = self._build_app(with_browser_handlers=True)
        api.mount_console(child, self.dist)
        parent.mount("/campus", child)

        with TestClient(parent, base_url=BASE_URL, raise_server_exceptions=False) as client:
            r_api = client.get("/campus/api/action", headers=JSON)
            self.assertEqual(r_api.status_code, 405)
            self.assertIn("POST", r_api.headers.get("allow", ""))

            r_sub = client.get("/campus/api/sub/do", headers=JSON)
            self.assertEqual(r_sub.status_code, 405)
            self.assertIn("POST", r_sub.headers.get("allow", ""))

            r_cap = client.get(f"/campus/n/{FICTIONAL_UUID}/yes", headers=HTML)
            self.assertEqual(r_cap.status_code, 405)
            self.assertIn("POST", r_cap.headers.get("allow", ""))
            for header_name, expected_val in api._PAGE_HEADERS.items():
                self.assertEqual(r_cap.headers.get(header_name.lower()), expected_val)

            for hdrs in (JSON, HTML):
                r_missing = client.post("/campus/assets/missing.js", headers=hdrs)
                self.assertEqual(r_missing.status_code, 404)
                self.assertNotIn("allow", r_missing.headers)
                self.assertEqual(r_missing.json(), {"detail": "Not Found"})

                r_bare = client.get("/campus/assets", headers=hdrs)
                self.assertEqual(r_bare.status_code, 404)
                self.assertNotIn("allow", r_bare.headers)
                self.assertEqual(r_bare.json(), {"detail": "Not Found"})
                self.assertNotIn("spa-2458-fixture", r_bare.text)

            r_spa = client.get("/campus/queue", headers=HTML)
            self.assertEqual((r_spa.status_code, r_spa.text), (200, SHELL))

    def test_inverting_route_order_still_breaks_api_routes(self):
        """Moving `console_spa` ahead of real routes leaves zero routes before
        it, preserving the route-ordering sabotage invariant (`test_health_seam`)."""
        target = self._build_app(with_browser_handlers=True)
        api.mount_console(target, self.dist)
        spa = [r for r in target.router.routes if getattr(r, "path", None) == "/{spa_path:path}"]
        self.assertEqual(len(spa), 1)
        target.router.routes.remove(spa[0])
        target.router.routes.insert(0, spa[0])
        with TestClient(target, base_url=BASE_URL, raise_server_exceptions=False) as client:
            self.assertEqual(client.get("/api/action", headers=JSON).status_code, 404)
            cap = client.get(f"/n/{FICTIONAL_UUID}/yes", headers=HTML)
            self.assertEqual((cap.status_code, cap.text), (200, SHELL))

    def test_missing_dist_index_still_preserves_partial_405_and_assets_404(self):
        empty = pathlib.Path(self._tmpdir.name) / "empty"
        (empty / "assets").mkdir(parents=True)
        target = self._build_app(with_browser_handlers=True)
        api.mount_console(target, empty)
        with TestClient(target, base_url=BASE_URL, raise_server_exceptions=False) as client:
            r_api = client.get("/api/action", headers=JSON)
            self.assertEqual(r_api.status_code, 405)
            self.assertIn("POST", r_api.headers.get("allow", ""))

            r_cap = client.get(f"/n/{FICTIONAL_UUID}/yes", headers=HTML)
            self.assertEqual(r_cap.status_code, 405)
            self.assertIn("POST", r_cap.headers.get("allow", ""))
            for header_name, expected_val in api._PAGE_HEADERS.items():
                self.assertEqual(r_cap.headers.get(header_name.lower()), expected_val)

            r_asset = client.post("/assets/missing.js", headers=HTML)
            self.assertEqual(r_asset.status_code, 404)
            self.assertNotIn("allow", r_asset.headers)

            r_bare = client.get("/assets", headers=HTML)
            self.assertEqual(r_bare.status_code, 404)
            self.assertNotIn("allow", r_bare.headers)


if __name__ == "__main__":
    unittest.main()
