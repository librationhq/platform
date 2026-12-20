"""Wave Q (#3736 + #3749) zero-DB HTTP boundary safety regression witnesses.

Covers:
  * #3736 (`packages/spine/api/session.py::oidc_callback`):
    - RFC 6749 §3.1 HTTP Parameter Pollution: duplicate `state` or `code`
      query parameters (including blank, bare, identical, percent-encoded,
      mixed-case, and raw non-UTF-8 variants) MUST fail closed with flat 401
      `_oidc_refused()`, ZERO back-channel IdP calls, and ZERO session cookie.
    - RFC 6749 §4.1.2.1 error responses: presence of `error` (even blank
      `?error=` or bare `?error`), `error_description`, or `error_uri` MUST
      fail closed with flat 401 `_oidc_refused()` EVEN WHEN valid `code` and
      `state` are also present, with ZERO IdP calls and ZERO session cookie.
  * #3749 (`packages/spine/api/app.py::mount_console` / `console_spa`):
    - `_MACHINE_PREFIXES` aligns with `_wants_member_error_page` so non-exact
      or disabled machine/framework paths (`/healthz/`, `/healthz/ready`,
      `/HEALTHZ`, `//healthz`, `/openapi.json/`, `/OPENAPI.JSON`, `/docs/`,
      `/docs/extra`, `/DOCS`, `/redoc/`, `/redoc/extra`, `/REDOC`,
      `/ASSETS/...`, `//assets/...`) return flat JSON 404 (no `Allow`, no SPA
      HTML shell, no member 911 HTML), while exact earlier routes (`/healthz`,
      `HEAD /healthz` -> 405 + `Allow: GET`, `/openapi.json`, `/docs`,
      `/redoc`, `/assets/app.js`) and SPA/member routes (`/`, `/console`,
      `/emergency-help`, `/report`, `/receipt/...`, `/n/...`, `/ask/...`)
      remain intact.

All data is fictional; no live database or external network is required.
"""
from __future__ import annotations

import asyncio
import os
import pathlib
import tempfile
import unittest
from unittest import mock

from fastapi import FastAPI
from fastapi.testclient import TestClient

from packages.spine.api import app as api
from packages.spine.api import oidc, session

FICTIONAL_TENANT = "00000000-0000-4000-8000-000000003736"
FICTIONAL_OPERATOR_ID = "00000000-0000-4000-8000-000000003749"
OIDC_ISSUER = "https://idp.example.edu"
OIDC_CLIENT_ID = "fictional-console-3736"
OIDC_CLIENT_SECRET = "fictional-client-secret-3736"
OIDC_REDIRECT_URI = "https://console.example.edu/api/console/session/oidc/callback"
SESSION_SECRET = "fictional-session-secret-3736"
VALID_STATE = "fictional-state-wave-q-3736"
VALID_NONCE = "fictional-nonce-wave-q-3736"
VALID_CODE = "fictional-auth-code-3736"
VALID_SUBJECT = "meridian|00000000-fictional-3736"

BASE_URL = "http://example.edu"
HTML_ACCEPT = {"Accept": "text/html,application/xhtml+xml;q=0.9"}
JSON_ACCEPT = {"Accept": "application/json"}
SHELL = (
    "<!doctype html><html lang=en><head><title>Fictional console</title></head>"
    "<body><!--spa-wave-q-3749-fixture--><div id=\"root\"></div></body></html>"
)
ASSET_JS = "// fictional asset fixture wave-q-3749\n"


def _forbid_db(*_args, **_kwargs):
    raise AssertionError("database connection must not be opened in zero-DB test")


def _strip_console_routes(routes):
    return [
        route for route in routes
        if getattr(route, "path", None) != "/{spa_path:path}"
        and getattr(route, "name", None) != "console-assets"
    ]


async def _raw_asgi_request(
    target_app,
    method: str,
    path: str,
    *,
    scheme: str = "https",
    query_string: bytes = b"",
    headers: list[tuple[bytes, bytes]] | None = None,
    server: tuple[str, int] = ("console.example.edu", 443),
) -> tuple[int, list[tuple[bytes, bytes]], bytes]:
    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": method,
        "scheme": scheme,
        "path": path,
        "raw_path": path.encode("ascii"),
        "query_string": query_string,
        "root_path": "",
        "headers": [
            (b"host", server[0].encode("ascii")),
            *(headers or []),
        ],
        "client": ("127.0.0.1", 50000),
        "server": server,
    }
    sent: list[dict] = []

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message):
        sent.append(message)

    await target_app(scope, receive, send)
    start = next(m for m in sent if m["type"] == "http.response.start")
    body = b"".join(
        m.get("body", b"") for m in sent if m["type"] == "http.response.body"
    )
    return start["status"], list(start.get("headers", [])), body


class OidcCallbackHppAndErrorParamTest(unittest.TestCase):
    """#3736: `GET /api/console/session/oidc/callback` must refuse RFC 6749
    §4.1.2.1 error parameters and RFC 6749 §3.1 duplicate `state`/`code` HPP
    before flow/state validation or any back-channel IdP call."""

    def setUp(self) -> None:
        self.client = TestClient(
            api.app,
            base_url="https://console.example.edu",
            raise_server_exceptions=False,
        )
        self.addCleanup(self.client.close)
        self.operator = session.WitnessedOperator(
            operator_id=FICTIONAL_OPERATOR_ID,
            handle="dean-rivera",
            display_name="Dean Rivera",
            tenant_id=FICTIONAL_TENANT,
            campus="Meridian Ridge",
        )
        self.doc = {
            "issuer": OIDC_ISSUER,
            "authorization_endpoint": f"{OIDC_ISSUER}/authorize",
            "token_endpoint": f"{OIDC_ISSUER}/token",
            "jwks_uri": f"{OIDC_ISSUER}/jwks",
        }

    def _oidc_env(self):
        return mock.patch.dict(
            os.environ,
            {
                "SPINE_TENANT_ID": FICTIONAL_TENANT,
                "SPINE_SESSION_SECRET": SESSION_SECRET,
                "SPINE_OIDC_ISSUER": OIDC_ISSUER,
                "SPINE_OIDC_CLIENT_ID": OIDC_CLIENT_ID,
                "SPINE_OIDC_CLIENT_SECRET": OIDC_CLIENT_SECRET,
                "SPINE_OIDC_REDIRECT_URI": OIDC_REDIRECT_URI,
            },
            clear=False,
        )

    def _request_armed_callback(self, query: str):
        """Send `GET /api/console/session/oidc/callback?<query>` with a valid
        signed flow cookie AND every downstream IdP/directory leg armed to
        succeed, so any guard bypass mints a live session cookie (303)."""
        with self._oidc_env():
            flow_cookie = session._mint_flow(VALID_STATE, VALID_NONCE)
            with (
                mock.patch.object(oidc, "discover", return_value=self.doc) as discover_mock,
                mock.patch.object(oidc, "exchange_code", return_value="fake-id-token") as exchange_mock,
                mock.patch.object(oidc, "fetch_jwks", return_value=[]) as jwks_mock,
                mock.patch.object(oidc, "validate_id_token", return_value=VALID_SUBJECT) as validate_mock,
                mock.patch.object(session, "_resolve_by_subject", return_value=self.operator) as resolve_mock,
                mock.patch.object(session, "_conn", side_effect=_forbid_db),
            ):
                self.client.cookies.clear()
                self.client.cookies.set(
                    session.OIDC_FLOW_COOKIE,
                    flow_cookie,
                    domain="console.example.edu",
                    path="/api/console/session/oidc",
                )
                resp = self.client.get(
                    f"/api/console/session/oidc/callback?{query}",
                    follow_redirects=False,
                )
        return resp, (discover_mock, exchange_mock, jwks_mock, validate_mock, resolve_mock)

    def _assert_refused_before_idp(self, resp, mocks, label: str) -> None:
        self.assertEqual(resp.status_code, 401, f"{label}: got {resp.status_code} {resp.text!r}")
        self.assertEqual(resp.json(), {"detail": session._oidc_refused().detail}, label)
        self.assertNotIn(session.SESSION_COOKIE, resp.cookies, label)
        self.assertNotIn("set-cookie", resp.headers, label)
        for mocked in mocks:
            mocked.assert_not_called()

    def test_duplicate_state_hpp_refused_with_zero_idp_calls_and_no_session(self) -> None:
        cases = (
            ("evil_then_valid", f"state=evil-state&state={VALID_STATE}&code={VALID_CODE}"),
            ("valid_then_evil", f"state={VALID_STATE}&state=evil-state&code={VALID_CODE}"),
            ("blank_then_valid", f"state=&state={VALID_STATE}&code={VALID_CODE}"),
            ("bare_then_valid", f"state&state={VALID_STATE}&code={VALID_CODE}"),
            ("identical_duplicate", f"state={VALID_STATE}&state={VALID_STATE}&code={VALID_CODE}"),
            ("percent_encoded_key", f"%73tate=evil-state&state={VALID_STATE}&code={VALID_CODE}"),
            ("uppercase_then_valid", f"STATE=evil-state&state={VALID_STATE}&code={VALID_CODE}"),
        )
        for label, query in cases:
            with self.subTest(case=label):
                with self.assertLogs(session._LOG, level="WARNING") as logged:
                    resp, mocks = self._request_armed_callback(query)
                self._assert_refused_before_idp(resp, mocks, label)
                joined = "\n".join(rec.getMessage() for rec in logged.records)
                self.assertNotIn(VALID_STATE, joined)
                self.assertNotIn(VALID_CODE, joined)
                self.assertNotIn("evil-state", joined)

        # Raw non-UTF-8 duplicate `state` must refuse flat 401 (never 500) with zero IdP calls.
        with self._oidc_env():
            flow_cookie = session._mint_flow(VALID_STATE, VALID_NONCE)
            with (
                mock.patch.object(oidc, "discover", return_value=self.doc) as discover_mock,
                mock.patch.object(oidc, "exchange_code", return_value="fake-id-token") as exchange_mock,
                mock.patch.object(session, "_resolve_by_subject", return_value=self.operator) as resolve_mock,
                mock.patch.object(session, "_conn", side_effect=_forbid_db),
                self.assertLogs(session._LOG, level="WARNING"),
            ):
                status, headers, _body = asyncio.run(
                    _raw_asgi_request(
                        api.app,
                        "GET",
                        "/api/console/session/oidc/callback",
                        query_string=(
                            b"state=\xff&state="
                            + VALID_STATE.encode("ascii")
                            + b"&code="
                            + VALID_CODE.encode("ascii")
                        ),
                        headers=[
                            (b"cookie", f"{session.OIDC_FLOW_COOKIE}={flow_cookie}".encode("ascii")),
                        ],
                    )
                )
        self.assertEqual(status, 401)
        self.assertEqual([v for k, v in headers if k.lower() == b"set-cookie"], [])
        discover_mock.assert_not_called()
        exchange_mock.assert_not_called()
        resolve_mock.assert_not_called()

    def test_duplicate_code_hpp_refused_with_zero_idp_calls_and_no_session(self) -> None:
        cases = (
            ("evil_then_valid", f"state={VALID_STATE}&code=evil-code&code={VALID_CODE}"),
            ("valid_then_evil", f"state={VALID_STATE}&code={VALID_CODE}&code=evil-code"),
            ("blank_then_valid", f"state={VALID_STATE}&code=&code={VALID_CODE}"),
            ("bare_then_valid", f"state={VALID_STATE}&code&code={VALID_CODE}"),
            ("identical_duplicate", f"state={VALID_STATE}&code={VALID_CODE}&code={VALID_CODE}"),
            ("percent_encoded_key", f"state={VALID_STATE}&%63ode=evil-code&code={VALID_CODE}"),
            ("uppercase_then_valid", f"state={VALID_STATE}&CODE=evil-code&code={VALID_CODE}"),
            ("both_state_and_code_dup", f"state=evil-state&state={VALID_STATE}&code=evil-code&code={VALID_CODE}"),
        )
        for label, query in cases:
            with self.subTest(case=label):
                with self.assertLogs(session._LOG, level="WARNING") as logged:
                    resp, mocks = self._request_armed_callback(query)
                self._assert_refused_before_idp(resp, mocks, label)
                joined = "\n".join(rec.getMessage() for rec in logged.records)
                self.assertNotIn(VALID_CODE, joined)
                self.assertNotIn("evil-code", joined)

    def test_rfc6749_error_param_refused_even_with_valid_code_and_state(self) -> None:
        cases = (
            ("access_denied_with_code", f"error=access_denied&state={VALID_STATE}&code={VALID_CODE}"),
            (
                "login_required_with_desc_and_code",
                f"error=login_required&error_description=mfa+denied&state={VALID_STATE}&code={VALID_CODE}",
            ),
            ("blank_error_with_code", f"error=&state={VALID_STATE}&code={VALID_CODE}"),
            ("bare_error_with_code", f"error&state={VALID_STATE}&code={VALID_CODE}"),
            (
                "duplicate_error_with_code",
                f"error=access_denied&error=server_error&state={VALID_STATE}&code={VALID_CODE}",
            ),
            ("percent_encoded_error_key", f"%65rror=access_denied&state={VALID_STATE}&code={VALID_CODE}"),
            ("uppercase_error_key", f"ERROR=access_denied&state={VALID_STATE}&code={VALID_CODE}"),
            (
                "error_description_only_with_code",
                f"error_description=cancelled&state={VALID_STATE}&code={VALID_CODE}",
            ),
            (
                "error_uri_only_with_code",
                f"error_uri=https%3A%2F%2Fidp.example.edu%2Ferr&state={VALID_STATE}&code={VALID_CODE}",
            ),
            ("error_without_code", f"error=access_denied&state={VALID_STATE}"),
            ("bare_error_only", "error=access_denied"),
        )
        for label, query in cases:
            with self.subTest(case=label):
                with self.assertLogs(session._LOG, level="WARNING") as logged:
                    resp, mocks = self._request_armed_callback(query)
                self._assert_refused_before_idp(resp, mocks, label)
                joined = "\n".join(rec.getMessage() for rec in logged.records)
                self.assertNotIn("access_denied", joined)
                self.assertNotIn("login_required", joined)
                self.assertNotIn("mfa denied", joined)
                self.assertNotIn(VALID_CODE, joined)

        # Raw non-UTF-8 `error` value must refuse flat 401 (never 500) with zero IdP calls.
        with self._oidc_env():
            flow_cookie = session._mint_flow(VALID_STATE, VALID_NONCE)
            with (
                mock.patch.object(oidc, "discover", return_value=self.doc) as discover_mock,
                mock.patch.object(oidc, "exchange_code", return_value="fake-id-token") as exchange_mock,
                mock.patch.object(session, "_resolve_by_subject", return_value=self.operator) as resolve_mock,
                mock.patch.object(session, "_conn", side_effect=_forbid_db),
                self.assertLogs(session._LOG, level="WARNING"),
            ):
                status, headers, _body = asyncio.run(
                    _raw_asgi_request(
                        api.app,
                        "GET",
                        "/api/console/session/oidc/callback",
                        query_string=(
                            b"error=\xff&state="
                            + VALID_STATE.encode("ascii")
                            + b"&code="
                            + VALID_CODE.encode("ascii")
                        ),
                        headers=[
                            (b"cookie", f"{session.OIDC_FLOW_COOKIE}={flow_cookie}".encode("ascii")),
                        ],
                    )
                )
        self.assertEqual(status, 401)
        self.assertEqual([v for k, v in headers if k.lower() == b"set-cookie"], [])
        discover_mock.assert_not_called()
        exchange_mock.assert_not_called()
        resolve_mock.assert_not_called()

    def test_valid_single_state_code_callback_still_succeeds_and_unconfigured_stays_503(
        self,
    ) -> None:
        # Positive controls: clean single `state` + `code` (including benign
        # RFC 9207 / OIDC Session Management / unrecognized extra parameters)
        # still complete the crossing and mint the witnessed session cookie.
        for label, query in (
            ("plain", f"state={VALID_STATE}&code={VALID_CODE}"),
            (
                "with_iss_and_session_state",
                f"state={VALID_STATE}&code={VALID_CODE}&iss=https%3A%2F%2Fidp.example.edu&session_state=fictional-ss",
            ),
            (
                "with_unrecognized_extra_params",
                f"state={VALID_STATE}&code={VALID_CODE}&extra=one&extra=two",
            ),
        ):
            with self.subTest(control=label):
                resp, (discover_mock, exchange_mock, jwks_mock, validate_mock, resolve_mock) = (
                    self._request_armed_callback(query)
                )
                self.assertEqual(resp.status_code, 303, f"{label}: {resp.text!r}")
                self.assertEqual(resp.headers.get("location"), session.OIDC_LANDING)
                self.assertIn(session.SESSION_COOKIE, resp.cookies)
                discover_mock.assert_called_once()
                exchange_mock.assert_called_once()
                jwks_mock.assert_called_once()
                validate_mock.assert_called_once()
                resolve_mock.assert_called_once_with(VALID_SUBJECT)

        # Unconfigured IdP posture MUST still answer 503 (never 401), even on
        # error or duplicate query params.
        clean_env = dict(os.environ)
        for var in (
            "SPINE_OIDC_ISSUER",
            "SPINE_OIDC_CLIENT_ID",
            "SPINE_OIDC_CLIENT_SECRET",
            "SPINE_OIDC_REQUIRED",
        ):
            clean_env.pop(var, None)
        with mock.patch.dict(os.environ, clean_env, clear=True):
            for query in (
                f"error=access_denied&state={VALID_STATE}&code={VALID_CODE}",
                f"state=a&state=b&code={VALID_CODE}",
            ):
                with self.subTest(unconfigured_query=query):
                    resp = self.client.get(
                        f"/api/console/session/oidc/callback?{query}",
                        follow_redirects=False,
                    )
                    self.assertEqual(resp.status_code, 503, resp.text)
                    self.assertEqual(resp.json(), {"detail": session._no_idp().detail})


class MountConsoleMachinePrefixAlignmentTest(unittest.TestCase):
    """#3749: `mount_console` / `console_spa` must refuse every non-SPA machine
    prefix (`healthz`, `openapi.json`, `docs`, `redoc`, `assets`, alongside
    `api` and `webhooks`) with flat JSON 404, never serving false 200 SPA HTML."""

    @classmethod
    def setUpClass(cls) -> None:
        cls._tmpdir = tempfile.TemporaryDirectory(prefix="spine-wave-q-3749-")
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
            api.app, base_url=BASE_URL, raise_server_exceptions=False
        )

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client.close()
        api.app.router.routes[:] = cls._saved_routes
        api.app.openapi_schema = cls._saved_schema
        cls._tmpdir.cleanup()

    def _assert_flat_json_404(self, reply, method: str, label: str) -> None:
        self.assertEqual(
            reply.status_code,
            404,
            f"{label}: expected 404, got {reply.status_code} ({reply.headers.get('content-type')!r}) {reply.text[:200]!r}",
        )
        self.assertNotIn("allow", reply.headers, f"{label}: unexpected Allow header")
        self.assertTrue(
            reply.headers.get("content-type", "").startswith("application/json"),
            f"{label}: expected application/json, got {reply.headers.get('content-type')!r}",
        )
        self.assertNotIn("spa-wave-q-3749-fixture", reply.text, label)
        self.assertNotIn("tel:911", reply.text, label)
        if method == "HEAD":
            self.assertEqual(reply.content, b"", label)
        else:
            self.assertEqual(reply.json(), {"detail": "Not Found"}, label)

    def test_healthz_openapi_docs_redoc_assets_variants_return_flat_json_404_never_spa_html(
        self,
    ) -> None:
        urls = (
            "/healthz/",
            "/healthz/ready",
            "/HEALTHZ",
            "/Healthz/",
            f"{BASE_URL}//healthz",
            f"{BASE_URL}//healthz/ready",
            f"{BASE_URL}/healthz%2fready",
            "/openapi.json/",
            "/openapi.json/v1",
            "/OPENAPI.JSON",
            f"{BASE_URL}//openapi.json",
            "/docs/",
            "/docs/extra",
            "/DOCS",
            f"{BASE_URL}//docs",
            "/redoc/",
            "/redoc/extra",
            "/REDOC",
            f"{BASE_URL}//redoc",
            "/ASSETS/app.js",
            "/ASSETS/missing.js",
            f"{BASE_URL}//assets/missing.js",
        )
        for method in ("GET", "HEAD", "POST"):
            for accept_name, headers in (("html", HTML_ACCEPT), ("json", JSON_ACCEPT)):
                for url in urls:
                    label = f"{method} {url} ({accept_name})"
                    with self.subTest(case=label):
                        reply = self.client.request(method, url, headers=headers)
                        self._assert_flat_json_404(reply, method, label)

    def test_exact_early_routes_and_head_405_remain_intact_with_console_mounted(
        self,
    ) -> None:
        for accept_name, headers in (("html", HTML_ACCEPT), ("json", JSON_ACCEPT)):
            with self.subTest(route="/healthz", accept=accept_name):
                ok = self.client.get("/healthz", headers=headers)
                self.assertEqual(ok.status_code, 200, ok.text)
                self.assertEqual(ok.json(), {"status": "up"})

                head = self.client.head("/healthz", headers=headers)
                self.assertEqual(head.status_code, 405)
                self.assertEqual(head.headers.get("allow"), "GET")
                self.assertEqual(head.content, b"")

                for method in ("POST", "DELETE"):
                    wrong = self.client.request(method, "/healthz", headers=headers)
                    self.assertEqual(wrong.status_code, 405, f"{method} /healthz")
                    self.assertEqual(wrong.headers.get("allow"), "GET")
                    self.assertEqual(wrong.json(), {"detail": "Method Not Allowed"})

        # Verify empty ASGI body on HEAD /healthz/ (404 JSON) and HEAD /healthz (405 + Allow: GET).
        status_slash, hdrs_slash, body_slash = asyncio.run(
            _raw_asgi_request(
                api.app,
                "HEAD",
                "/healthz/",
                scheme="http",
                headers=[(b"accept", b"text/html")],
                server=("example.edu", 80),
            )
        )
        hdr_map_slash = {k.decode("latin-1").lower(): v.decode("latin-1") for k, v in hdrs_slash}
        self.assertEqual(status_slash, 404)
        self.assertNotIn("allow", hdr_map_slash)
        self.assertTrue(hdr_map_slash.get("content-type", "").startswith("application/json"))
        self.assertEqual(body_slash, b"")

        status_exact, hdrs_exact, body_exact = asyncio.run(
            _raw_asgi_request(
                api.app,
                "HEAD",
                "/healthz",
                scheme="http",
                headers=[(b"accept", b"text/html")],
                server=("example.edu", 80),
            )
        )
        hdr_map_exact = {k.decode("latin-1").lower(): v.decode("latin-1") for k, v in hdrs_exact}
        self.assertEqual(status_exact, 405)
        self.assertEqual(hdr_map_exact.get("allow"), "GET")
        self.assertEqual(body_exact, b"")

        # Built-in FastAPI docs/redoc/openapi and static assets stay reachable.
        openapi = self.client.get("/openapi.json", headers=HTML_ACCEPT)
        self.assertEqual(openapi.status_code, 200)
        self.assertIn("openapi", openapi.json())

        docs = self.client.get("/docs", headers=HTML_ACCEPT)
        self.assertEqual(docs.status_code, 200)
        self.assertNotIn("spa-wave-q-3749-fixture", docs.text)

        redoc = self.client.get("/redoc", headers=HTML_ACCEPT)
        self.assertEqual(redoc.status_code, 200)
        self.assertNotIn("spa-wave-q-3749-fixture", redoc.text)

        asset = self.client.get("/assets/app.js")
        self.assertEqual((asset.status_code, asset.text), (200, ASSET_JS))

        missing_asset = self.client.get("/assets/missing.js", headers=HTML_ACCEPT)
        self._assert_flat_json_404(missing_asset, "GET", "GET /assets/missing.js")

    def test_spa_and_member_routes_remain_intact_with_console_mounted(self) -> None:
        for path in (
            "/",
            "/console",
            f"/console/cards/{FICTIONAL_OPERATOR_ID}",
            "/emergency-help",
            "/report",
            "/receipt/fictional-receipt-3749",
            "/n/",
            "/n/a/b",
            "/ask/nonexistent/sub",
        ):
            with self.subTest(spa_get=path):
                reply = self.client.get(path, headers=HTML_ACCEPT)
                self.assertEqual(reply.status_code, 200, path)
                self.assertTrue(reply.headers.get("content-type", "").startswith("text/html"))
                self.assertEqual(reply.text, SHELL)

        for path in ("/console", "/emergency-help", "/ask/nonexistent/sub"):
            with self.subTest(spa_head=path):
                reply = self.client.head(path, headers=HTML_ACCEPT)
                self.assertEqual(reply.status_code, 200, path)
                self.assertNotIn("allow", reply.headers)
                self.assertEqual(reply.content, b"")

        # POST /console stays flat JSON 404 (operator surface, not a member 911 error page).
        post_console = self.client.post("/console", headers=HTML_ACCEPT)
        self._assert_flat_json_404(post_console, "POST", "POST /console")

        # POST /no-such-page stays a member 911 HTML 404 page.
        member_404 = self.client.post("/no-such-page", headers=HTML_ACCEPT)
        self.assertEqual(member_404.status_code, 404)
        self.assertTrue(member_404.headers.get("content-type", "").startswith("text/html"))
        self.assertIn('call <a href="tel:911">911</a>', member_404.text)

    def test_disabled_docs_redoc_openapi_and_prefixed_mounts_return_json_404(
        self,
    ) -> None:
        # 1. Isolated app where docs/redoc/openapi/healthz are NOT registered:
        #    exact GET/HEAD to those machine paths must still 404 JSON, never SPA HTML.
        bare = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
        api.mount_console(bare, self.dist)
        with TestClient(bare, base_url=BASE_URL, raise_server_exceptions=False) as client:
            for method in ("GET", "HEAD"):
                for path in ("/healthz", "/docs", "/redoc", "/openapi.json", "/healthz/ready"):
                    with self.subTest(bare=f"{method} {path}"):
                        reply = client.request(method, path, headers=HTML_ACCEPT)
                        self._assert_flat_json_404(reply, method, f"bare {method} {path}")
            for spa_path in ("/console", "/emergency-help"):
                reply = client.get(spa_path, headers=HTML_ACCEPT)
                self.assertEqual((reply.status_code, reply.text), (200, SHELL))

        # 2. Prefixed mounts (`root_path="/campus"` and `outer.mount("/campus", sub)`).
        sub = FastAPI()

        @sub.get("/healthz")
        def sub_healthz():
            return {"status": "up"}

        api.mount_console(sub, self.dist)
        outer = FastAPI()
        outer.mount("/campus", sub)

        with (
            TestClient(sub, base_url=BASE_URL, root_path="/campus", raise_server_exceptions=False)
            as root_client,
            TestClient(outer, base_url=BASE_URL, raise_server_exceptions=False) as mount_client,
        ):
            for mode, client in (("root_path", root_client), ("starlette_mount", mount_client)):
                with self.subTest(mode=mode, exact="/campus/healthz"):
                    ok = client.get("/campus/healthz", headers=HTML_ACCEPT)
                    self.assertEqual((ok.status_code, ok.json()), (200, {"status": "up"}))
                    head_exact = client.head("/campus/healthz", headers=HTML_ACCEPT)
                    self.assertEqual(head_exact.status_code, 405)
                    self.assertEqual(head_exact.headers.get("allow"), "GET")
                for method in ("GET", "HEAD"):
                    for suffix in (
                        "/healthz/",
                        "/healthz/ready",
                        "/HEALTHZ",
                        "/openapi.json/",
                        "/docs/extra",
                        "/redoc/extra",
                        "/ASSETS/missing.js",
                    ):
                        label = f"{mode} {method} /campus{suffix}"
                        with self.subTest(case=label):
                            reply = client.request(method, f"/campus{suffix}", headers=HTML_ACCEPT)
                            self._assert_flat_json_404(reply, method, label)
                spa_ok = client.get("/campus/console", headers=HTML_ACCEPT)
                self.assertEqual((spa_ok.status_code, spa_ok.text), (200, SHELL))

    def test_machine_prefixes_align_with_member_error_page_exclusions(self) -> None:
        for prefix in ("api", "webhooks", "assets", "docs", "redoc", "openapi.json", "healthz"):
            with self.subTest(prefix=prefix, method="GET"):
                get_resp = self.client.get(f"/{prefix}/wave-q-miss", headers=HTML_ACCEPT)
                self._assert_flat_json_404(get_resp, "GET", f"GET /{prefix}/wave-q-miss")
            with self.subTest(prefix=prefix, method="POST"):
                post_resp = self.client.post(f"/{prefix}/wave-q-miss", headers=HTML_ACCEPT)
                expected_status = 405 if prefix == "assets" else 404
                self.assertEqual(post_resp.status_code, expected_status, post_resp.text)
                self.assertTrue(
                    post_resp.headers.get("content-type", "").startswith("application/json"),
                    post_resp.headers,
                )
                self.assertNotIn("spa-wave-q-3749-fixture", post_resp.text)
                self.assertNotIn("tel:911", post_resp.text)


if __name__ == "__main__":
    unittest.main()
