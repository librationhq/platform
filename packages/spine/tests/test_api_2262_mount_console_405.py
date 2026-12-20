"""Regression witnesses for issue #2262: mount_console / console_spa must not
turn non-GET misses into 405 Method Not Allowed (Allow: GET).

All tests in this module are zero-DB and exercise the real FastAPI/Starlette
routing stack through `TestClient`.
"""
import importlib
import pathlib
import tempfile
import unittest

from fastapi import FastAPI
from fastapi.testclient import TestClient
from starlette.exceptions import HTTPException as StarletteHTTPException

from packages.spine.api import ask_door

api = importlib.import_module("packages.spine.api.app")

BASE_URL = "http://example.edu"
HTML = {"Accept": "text/html,application/xhtml+xml;q=0.9"}
JSON = {"Accept": "application/json"}
SHELL = (
    "<!doctype html><html lang=en><head><title>Fictional console</title></head>"
    "<body><!--spa-2262-fixture--><div id=\"root\"></div></body></html>"
)
ASSET_JS = "// fictional asset fixture 2262\n"


def _strip_console_routes(routes):
    return [
        route for route in routes
        if getattr(route, "path", None) != "/{spa_path:path}"
        and getattr(route, "name", None) != "console-assets"
    ]


class MountConsole405RegressionTest(unittest.TestCase):
    """Drive the real `api.app` with a fictional `web/dist` mounted."""

    @classmethod
    def setUpClass(cls):
        cls._tmpdir = tempfile.TemporaryDirectory(prefix="spine-2262-dist-")
        cls.dist = pathlib.Path(cls._tmpdir.name)
        (cls.dist / "assets").mkdir()
        (cls.dist / "assets" / "app.js").write_text(ASSET_JS, encoding="utf-8")
        (cls.dist / "index.html").write_text(SHELL, encoding="utf-8")

        cls._saved_routes = list(api.app.router.routes)
        cls._saved_schema = api.app.openapi_schema
        api.app.router.routes[:] = _strip_console_routes(cls._saved_routes)
        api.mount_console(api.app, cls.dist)
        api.app.openapi_schema = None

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
        self.assertEqual(reply.status_code, 404, f"{label}: got {reply.status_code} {reply.text!r}")
        self.assertNotIn("allow", reply.headers, f"{label}: unexpected Allow header {reply.headers.get('allow')!r}")
        self.assertTrue(
            reply.headers.get("content-type", "").startswith("application/json"),
            f"{label}: expected application/json, got {reply.headers.get('content-type')!r}",
        )
        self.assertNotIn("spa-2262-fixture", reply.text, label)
        if method != "HEAD":
            self.assertEqual(reply.json(), {"detail": "Not Found"}, label)

    def test_non_get_machine_misses_return_flat_json_404_without_allow_header(self):
        cases = (
            ("POST", "/api/nonexistent"),
            ("PUT", "/api/nonexistent"),
            ("PATCH", "/api/nonexistent"),
            ("DELETE", "/api/nonexistent"),
            ("HEAD", "/api/nonexistent"),
            ("OPTIONS", "/api/nonexistent"),
            ("POST", "/api"),
            ("PUT", "/api"),
            ("POST", "/webhooks"),
            ("POST", "/webhooks/nonexistent"),
            ("PUT", "/webhooks/nonexistent"),
            ("DELETE", "/webhooks/nonexistent"),
            ("HEAD", "/webhooks/nonexistent"),
        )
        ask_miss_cases = (
            ("POST", "/ask/nonexistent/sub"),
            ("PUT", "/ask/nonexistent/sub"),
            ("DELETE", "/ask/nonexistent/sub"),
            ("OPTIONS", "/ask/nonexistent/sub"),
        )
        # #3456: `/ask/` is not in `_MACHINE_PREFIXES` so `HEAD /ask/nonexistent/sub`
        # matches `console_spa` (200, empty body, no Allow, DoorPolicy headers),
        # matching `GET /ask/nonexistent/sub`.
        head_ask = self.client.head("/ask/nonexistent/sub", headers=HTML)
        self.assertEqual(head_ask.status_code, 200)
        self.assertNotIn("allow", head_ask.headers)
        self.assertEqual(head_ask.content, b"")
        self.assertEqual(
            {k: head_ask.headers.get(k) for k in ask_door.HEADERS},
            dict(ask_door.HEADERS),
        )
        for headers_name, headers in (("json", JSON), ("html", HTML), ("none", {})):
            for method, path in cases:
                label = f"{method} {path} ({headers_name})"
                with self.subTest(case=label):
                    reply = self.client.request(method, path, headers=headers)
                    self._assert_flat_json_404(reply, method, label)
            for method, path in ask_miss_cases:
                label = f"{method} {path} ({headers_name})"
                with self.subTest(case=label):
                    reply = self.client.request(method, path, headers=headers)
                    if headers_name == "html":
                        self.assertEqual(reply.status_code, 404, label)
                        self.assertNotIn("allow", reply.headers, label)
                        self.assertTrue(
                            reply.headers.get("content-type", "").startswith("text/html"),
                            label,
                        )
                        self.assertIn("<h1>That page does not exist</h1>", reply.text, label)
                        self.assertIn('call <a href="tel:911">911</a>', reply.text, label)
                    else:
                        self._assert_flat_json_404(reply, method, label)
                    self.assertEqual(
                        {k: reply.headers.get(k) for k in ask_door.HEADERS},
                        dict(ask_door.HEADERS),
                        f"{label}: /ask DoorPolicy headers missing",
                    )

    def test_browser_non_get_misses_return_404_not_405(self):
        for method in ("POST", "PUT", "PATCH", "DELETE", "OPTIONS"):
            for path in ("/no-such-page", "/", "/n/"):
                with self.subTest(method=method, path=path, accept="html"):
                    reply = self.client.request(method, path, headers=HTML)
                    self.assertEqual(reply.status_code, 404, f"{method} {path}")
                    self.assertNotIn("allow", reply.headers)
                    self.assertTrue(reply.headers["content-type"].startswith("text/html"))
                    self.assertIn("<h1>That page does not exist</h1>", reply.text)
                    self.assertNotIn("This page does not support that action", reply.text)
                    self.assertEqual(reply.headers["referrer-policy"], "no-referrer")
                    self.assertEqual(reply.headers["cache-control"], "no-store")
                    self.assertIn('call <a href="tel:911">911</a>', reply.text)

                with self.subTest(method=method, path=path, accept="json"):
                    reply = self.client.request(method, path, headers=JSON)
                    self._assert_flat_json_404(reply, method, f"{method} {path} (json)")

        # #3456: `console_spa` accepts GET and HEAD so live SPA paths return
        # 200 with empty body on HEAD (matching GET) without a spurious 405/Allow.
        for accept_name, headers in (("html", HTML), ("json", JSON)):
            with self.subTest(method="HEAD", accept=accept_name):
                reply = self.client.head("/no-such-page", headers=headers)
                self.assertEqual(reply.status_code, 200)
                self.assertNotIn("allow", reply.headers)
                self.assertTrue(reply.headers["content-type"].startswith("text/html"))
                self.assertEqual(reply.content, b"")

    def test_valid_spa_get_routes_and_static_assets_still_serve_200(self):
        for path in ("/", "/console", "/queue", "/cards/fictional-123", "/n/"):
            with self.subTest(path=path):
                reply = self.client.get(path, headers=HTML)
                self.assertEqual(reply.status_code, 200, path)
                self.assertTrue(reply.headers["content-type"].startswith("text/html"))
                self.assertEqual(reply.text, SHELL)

        asset = self.client.get("/assets/app.js")
        self.assertEqual((asset.status_code, asset.text), (200, ASSET_JS))

        missing_asset = self.client.get("/assets/missing.js", headers=HTML)
        self._assert_flat_json_404(missing_asset, "GET", "GET /assets/missing.js")

    def test_existing_routes_with_wrong_method_still_return_405_with_allow(self):
        for method, path, expected_allow in (
            ("DELETE", "/healthz", "GET"),
            ("POST", "/healthz", "GET"),
            ("PUT", "/api/reports", "POST"),
            ("DELETE", "/api/reports", "POST"),
        ):
            with self.subTest(method=method, path=path):
                reply = self.client.request(method, path, headers=HTML)
                self.assertEqual(reply.status_code, 405, f"{method} {path}")
                self.assertEqual(reply.json(), {"detail": "Method Not Allowed"})
                self.assertIn(expected_allow, reply.headers.get("allow", ""))

        for method, path, expected_allow in (
            ("PUT", "/ask", "GET"),
            ("DELETE", "/ask", "GET"),
            ("PUT", "/ask/report", "GET"),
            ("POST", "/ask/fictional-token", "GET"),
        ):
            with self.subTest(method=method, path=path):
                reply = self.client.request(method, path, headers=HTML)
                self.assertEqual(reply.status_code, 405, f"{method} {path}")
                self.assertTrue(
                    reply.headers.get("content-type", "").startswith("text/html"),
                    f"{method} {path}: {reply.headers}",
                )
                self.assertIn("<h1>This page does not support that action</h1>", reply.text)
                self.assertIn('call <a href="tel:911">911</a>', reply.text)
                self.assertIn(expected_allow, reply.headers.get("allow", ""))

        member_405 = self.client.put("/r/fictional-status-link", headers=HTML)
        self.assertEqual(member_405.status_code, 405)
        self.assertIn("GET", member_405.headers.get("allow", ""))
        self.assertIn("<h1>This page does not support that action</h1>", member_405.text)

        # #3456: HEAD on existing routes must NOT be shadowed by console_spa's
        # GET/HEAD catch-all; each returns 405 + expected Allow + empty body.
        for path, expected_allow in (
            ("/healthz", "GET"),
            ("/api/reports", "POST"),
            ("/api/console/queue", "GET"),
            ("/webhooks/email/events", "POST"),
            ("/ask", "GET, POST"),
            ("/ask/report", "GET, POST"),
            ("/ask/fictional-token", "GET"),
            ("/r/fictional-status-link", "GET, POST"),
            ("/n/00000000-0000-4000-8000-000000002262", "GET"),
            ("/stop-email/fictional-token", "GET, POST"),
        ):
            with self.subTest(method="HEAD", path=path):
                reply = self.client.head(path, headers=HTML)
                self.assertEqual(reply.status_code, 405, f"HEAD {path}")
                self.assertEqual(reply.headers.get("allow"), expected_allow, path)
                self.assertEqual(reply.content, b"", path)

    def test_machine_get_misses_still_return_flat_json_404(self):
        for headers in (JSON, HTML):
            for path in ("/api", "/api/nonexistent", "/webhooks", "/webhooks/nonexistent"):
                with self.subTest(path=path, headers=headers):
                    reply = self.client.get(path, headers=headers)
                    self._assert_flat_json_404(reply, "GET", f"GET {path}")

    def test_normalized_and_encoded_machine_prefix_edge_cases(self):
        for method in ("GET", "POST", "PUT", "DELETE", "HEAD"):
            for url in (
                f"{BASE_URL}//api/nonexistent",
                f"{BASE_URL}/API/nonexistent",
                f"{BASE_URL}/api%2fnonexistent",
                f"{BASE_URL}/%61pi/nonexistent",
                f"{BASE_URL}/WEBHOOKS/nonexistent",
            ):
                with self.subTest(method=method, url=url):
                    reply = self.client.request(method, url, headers=HTML)
                    self._assert_flat_json_404(reply, method, f"{method} {url}")

        traversal_post = self.client.post(f"{BASE_URL}/..%2f..%2fetc/passwd", headers=JSON)
        self._assert_flat_json_404(traversal_post, "POST", "POST traversal")
        traversal_get = self.client.get(f"{BASE_URL}/..%2f..%2fetc/passwd", headers=HTML)
        self.assertNotIn("root:", traversal_get.text)
        self.assertIn(traversal_get.status_code, (200, 404))


class MountConsoleIsolatedAppsTest(unittest.TestCase):
    """Drive `mount_console` on fresh FastAPI apps (bare, with `browser_http_error`,
    under `root_path`, and with a missing `index.html`)."""

    def setUp(self):
        self._tmpdir = tempfile.TemporaryDirectory(prefix="spine-2262-iso-")
        self.addCleanup(self._tmpdir.cleanup)
        self.dist = pathlib.Path(self._tmpdir.name)
        (self.dist / "assets").mkdir()
        (self.dist / "assets" / "app.js").write_text(ASSET_JS, encoding="utf-8")
        (self.dist / "index.html").write_text(SHELL, encoding="utf-8")

    def _make_app(self, *, with_browser_handlers: bool) -> FastAPI:
        kwargs = {}
        if with_browser_handlers:
            kwargs["exception_handlers"] = {
                StarletteHTTPException: api.browser_http_error,
                Exception: api.browser_server_error,
            }
        target = FastAPI(**kwargs)

        @target.get("/api/ping")
        def ping():
            return {"ok": True}

        return target

    def test_root_path_mounted_app_preserves_flat_404_on_non_get_misses(self):
        for with_browser_handlers in (True, False):
            with self.subTest(with_browser_handlers=with_browser_handlers):
                target = self._make_app(with_browser_handlers=with_browser_handlers)
                api.mount_console(target, self.dist)
                with TestClient(
                    target, base_url=BASE_URL, root_path="/campus",
                    raise_server_exceptions=False,
                ) as client:
                    for method, path in (
                        ("POST", "/campus/api/nonexistent"),
                        ("PUT", "/campus/webhooks/nonexistent"),
                        ("HEAD", "/campus/api/nonexistent"),
                    ):
                        reply = client.request(method, path, headers=HTML)
                        self.assertEqual(reply.status_code, 404, f"{method} {path}")
                        self.assertNotIn("allow", reply.headers)
                        self.assertTrue(reply.headers["content-type"].startswith("application/json"))
                        if method != "HEAD":
                            self.assertEqual(reply.json(), {"detail": "Not Found"})

                    ask_miss = client.delete("/campus/ask/nonexistent", headers=HTML)
                    self.assertEqual(ask_miss.status_code, 404)
                    self.assertNotIn("allow", ask_miss.headers)
                    self.assertTrue(ask_miss.headers["content-type"].startswith("text/html"))
                    self.assertIn("<h1>That page does not exist</h1>", ask_miss.text)
                    self.assertIn('call <a href="tel:911">911</a>', ask_miss.text)

                    html_miss = client.post("/campus/no-such-page", headers=HTML)
                    self.assertEqual(html_miss.status_code, 404)
                    self.assertNotIn("allow", html_miss.headers)
                    self.assertIn("<h1>That page does not exist</h1>", html_miss.text)

                    json_miss = client.post("/campus/no-such-page", headers=JSON)
                    self.assertEqual(json_miss.status_code, 404)
                    self.assertNotIn("allow", json_miss.headers)
                    self.assertEqual(json_miss.json(), {"detail": "Not Found"})

                    spa_ok = client.get("/campus/queue", headers=HTML)
                    self.assertEqual((spa_ok.status_code, spa_ok.text), (200, SHELL))

                    wrong_method = client.delete("/campus/api/ping", headers=JSON)
                    self.assertEqual(wrong_method.status_code, 405)
                    self.assertIn("GET", wrong_method.headers.get("allow", ""))

    def test_bare_fastapi_app_pre_built_middleware_stack_rebuilds_cleanly(self):
        target = self._make_app(with_browser_handlers=False)
        # Force FastAPI to build its middleware_stack before mount_console runs.
        with TestClient(target, base_url=BASE_URL, raise_server_exceptions=False) as pre_client:
            self.assertEqual(pre_client.get("/api/ping").status_code, 200)
        self.assertIsNotNone(target.middleware_stack)

        api.mount_console(target, self.dist)
        with TestClient(target, base_url=BASE_URL, raise_server_exceptions=False) as post_client:
            miss = post_client.post("/api/nonexistent", headers=JSON)
            self.assertEqual(miss.status_code, 404)
            self.assertNotIn("allow", miss.headers)
            self.assertEqual(miss.json(), {"detail": "Not Found"})

            real_405 = post_client.delete("/api/ping", headers=JSON)
            self.assertEqual(real_405.status_code, 405)
            self.assertIn("GET", real_405.headers.get("allow", ""))

    def test_missing_dist_index_still_returns_404_without_allow(self):
        empty = pathlib.Path(self._tmpdir.name) / "empty"
        empty.mkdir()
        target = self._make_app(with_browser_handlers=True)
        api.mount_console(target, empty)
        with TestClient(target, base_url=BASE_URL, raise_server_exceptions=False) as client:
            for method, path, headers in (
                ("GET", "/console", HTML),
                ("POST", "/api/nonexistent", JSON),
                ("POST", "/no-such-page", HTML),
                ("POST", "/no-such-page", JSON),
            ):
                with self.subTest(method=method, path=path):
                    reply = client.request(method, path, headers=headers)
                    self.assertEqual(reply.status_code, 404)
                    self.assertNotIn("allow", reply.headers)


if __name__ == "__main__":
    unittest.main()
