"""The attacker's round one on "Close a provider's error answer in the sign-in helper on every path".

The change says that every answer the sign-in helper obtains (`packages/spine/api/oidc.py`, `_fetch`) is closed
by the code, on every path, "a redirect we will not follow" named among them. The helper closes an answer only
when the opener raises `urllib.error.HTTPError`. Its redirect handler (`_NoRedirect`, which overrides only
`redirect_request`) inherits the standard library's `http_error_302`, and that method PARSES the `Location`
header before it asks whether to follow it. A `Location` it cannot parse raises `ValueError` there, while the
provider's answer is still open; `_fetch` does not catch it, so nothing closes the answer. The routes chain the
error onto their one module-level refusal, so the connection stays open, by construction, until the next refusal
replaces it.

Every test drives a public route (`/api/console/session/oidc/start` or `/callback`) against a fictional loopback
provider and reads the far side: the provider keeps its end of each connection until the crossing hangs up, and
lists the ones it still holds. The control case (a well-formed redirect, which the change does close) shows the
same witness sees a hang-up when the code makes one.

Fictional data only: the provider is a loopback fake, the client registration is invented, and the redirect
targets are under `example.edu`.
"""
import json
import os
import pathlib
import sys
import threading
import unittest
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import db_util  # noqa: E402

CLIENT_ID = "libration-console-attack-r1"
CLIENT_SECRET = "attack-r1-client-secret-not-a-real-one"
DISCOVERY = "/.well-known/openid-configuration"

#: A `Location` the standard library refuses to parse: a host name in IPv6 brackets.
UNPARSEABLE = "https://[idp.example.edu]/sign-in"
#: A `Location` it parses, which the helper also refuses to follow.
WELL_FORMED = "https://idp.example.edu/sign-in"

#: How long the provider may take to SEE a hang-up the crossing already made. A closed connection is seen at
#: once; only an answer left open waits this out.
HANGUP_WAIT_SECONDS = 15


class _Provider:
    """Discovery, a token endpoint and a keys document on a loopback port; `redirect` maps (method, path) to the
    redirect status and `Location` the provider answers instead. It holds its end of every connection until the
    client hangs up (urllib asks for `Connection: close`, so a server that closed first would never learn whether
    the client did)."""

    def __init__(self):
        self.redirect: dict[tuple[str, str], tuple[int, str]] = {}
        self.open_connections: dict[int, list[str]] = {}
        self.hangups = threading.Condition()
        outer = self

        class _Handler(BaseHTTPRequestHandler):
            def log_message(self, *_a):
                pass

            def handle(self):
                with outer.hangups:
                    self.answered = outer.open_connections[id(self)] = []
                try:
                    super().handle()
                    self.connection.recv(1)  # an empty read: the client hung up
                except OSError:
                    pass
                finally:
                    with outer.hangups:
                        del outer.open_connections[id(self)]
                        outer.hangups.notify_all()

            def _send(self, status, doc, location=None):
                body = json.dumps(doc).encode()
                self.answered.append(f"{self.command} {urllib.parse.urlsplit(self.path).path} -> {status}")
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                if location is not None:
                    self.send_header("Location", location)
                self.end_headers()
                self.wfile.write(body)

            def _answer(self):
                path = urllib.parse.urlsplit(self.path).path
                if self.command == "POST":
                    self.rfile.read(int(self.headers.get("Content-Length", "0")))
                moved = outer.redirect.get((self.command, path))
                if moved is not None:
                    return self._send(moved[0], {"error": "moved"}, moved[1])
                if path == DISCOVERY:
                    return self._send(200, {
                        "issuer": outer.issuer,
                        "authorization_endpoint": f"{outer.issuer}/authorize",
                        "token_endpoint": f"{outer.issuer}/token",
                        "jwks_uri": f"{outer.issuer}/jwks",
                        "token_endpoint_auth_methods_supported": ["client_secret_basic"]})
                if path == "/token":
                    return self._send(200, {"token_type": "Bearer", "id_token": "fictional.id.token"})
                if path == "/jwks":
                    return self._send(200, {"keys": []})
                return self._send(404, {"error": "not_found"})

            do_GET = do_POST = _answer

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        self.issuer = f"http://127.0.0.1:{self.server.server_address[1]}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def stop(self):
        self.server.shutdown()
        self.server.server_close()


class OidcRedirectAnswerClosedAttackTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = db_util.TENANT
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        os.environ["SPINE_OIDC_ALLOW_HTTP_LOOPBACK"] = "1"
        cls.idp = _Provider()
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        cls.idp.stop()
        cls._unconfigure()
        os.environ.pop("SPINE_OIDC_ALLOW_HTTP_LOOPBACK", None)
        db_util.stop_db()

    @staticmethod
    def _unconfigure():
        for var in ("SPINE_OIDC_ISSUER", "SPINE_OIDC_CLIENT_ID", "SPINE_OIDC_CLIENT_SECRET",
                    "SPINE_OIDC_REDIRECT_URI", "SPINE_OIDC_REQUIRED"):
            os.environ.pop(var, None)

    def setUp(self):
        self.idp.redirect.clear()
        self.client.cookies.clear()
        os.environ["SPINE_OIDC_ISSUER"] = self.idp.issuer
        os.environ["SPINE_OIDC_CLIENT_ID"] = CLIENT_ID
        os.environ["SPINE_OIDC_CLIENT_SECRET"] = CLIENT_SECRET
        self.addCleanup(self._unconfigure)
        self.addCleanup(self.client.cookies.clear)
        self.addCleanup(self.idp.redirect.clear)

    # ── the doors ───────────────────────────────────────────────────────────
    def _settled(self):
        """The connections open before the attempt: not this attempt's to judge."""
        with self.idp.hangups:
            self.idp.hangups.wait_for(lambda: not self.idp.open_connections, timeout=1)
            return set(self.idp.open_connections)

    def _assert_hung_up(self, earlier):
        def ours():
            return sorted(str(answered) for conn, answered in self.idp.open_connections.items()
                          if conn not in earlier)
        with self.idp.hangups:
            self.idp.hangups.wait_for(lambda: not ours(), timeout=HANGUP_WAIT_SECONDS)
            still_open = ours()
        self.assertEqual(still_open, [], "the provider still holds a connection the crossing never hung up: "
                                         "its answer was left open by the sign-in helper")

    def _start_refused_by(self, location):
        self.idp.redirect[("GET", DISCOVERY)] = (302, location)
        earlier = self._settled()
        r = self.client.get("/api/console/session/oidc/start", follow_redirects=False)
        self.assertEqual(r.status_code, 503, r.text)
        self.assertIn("could not be reached", r.json()["detail"])
        return earlier

    def _callback_refused_by(self, key, status, location):
        r = self.client.get("/api/console/session/oidc/start", follow_redirects=False)
        self.assertEqual(r.status_code, 307, r.text)
        state = urllib.parse.parse_qs(urllib.parse.urlsplit(r.headers["location"]).query)["state"][0]
        self.idp.redirect[key] = (status, location)
        earlier = self._settled()
        r = self.client.get(f"/api/console/session/oidc/callback?code=fictional-code&state={state}",
                            follow_redirects=False)
        self.assertEqual(r.status_code, 401, r.text)
        self.assertIn("sign-in refused", r.json()["detail"])
        return earlier

    # ── the control: the witness sees a hang-up the code makes ─────────────
    def test_control_a_WELL_FORMED_discovery_redirect_at_the_start_is_hung_up(self):
        self._assert_hung_up(self._start_refused_by(WELL_FORMED))

    # ── the finding: an answer the helper never closes ─────────────────────
    def test_a_discovery_redirect_with_an_UNPARSEABLE_LOCATION_at_the_start_is_hung_up(self):
        self._assert_hung_up(self._start_refused_by(UNPARSEABLE))

    def test_a_token_endpoint_redirect_with_an_UNPARSEABLE_LOCATION_at_the_callback_is_hung_up(self):
        self._assert_hung_up(self._callback_refused_by(("POST", "/token"), 302, UNPARSEABLE))

    def test_a_keys_document_redirect_with_an_UNPARSEABLE_LOCATION_at_the_callback_is_hung_up(self):
        self._assert_hung_up(self._callback_refused_by(("GET", "/jwks"), 301, UNPARSEABLE))


if __name__ == "__main__":
    unittest.main()
