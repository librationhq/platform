# ARC-η · THE T1 IdP CROSSING — the OIDC authorization-code flow, WITNESSED
# AGAINST A LOCAL FAKE IdP. RED-FIRST.
#
# THE COVENANT THIS FILE HOLDS, and it is the same one `test_session.py` holds
# one layer down: "a named human always in the loop" is true only if the name
# is one the SYSTEM WITNESSED. The IdP replaces the PASSWORD CHECK and nothing
# else — so every way an identity could be forged on the far side of that
# swap is a test here, and the assertion is that it is refused, flatly, and
# that an IdP the campus never seated cannot talk its way into a seat.
#
# NEVER A REAL IdP. The founder's provider is not configured anywhere in this
# tree and no test may reach one: `packages/spine/tests/__init__.py` refuses
# every non-loopback connect at the socket, so the fake below binds an
# ephemeral 127.0.0.1 port and IS the issuer for the length of a test. The
# whole crossing — discovery, the code exchange, the JWKS fetch, the RS256
# verification — runs over a real socket against it.
import base64
import gc
import hashlib
import json
import pathlib
import secrets
import socket
import sys
import threading
import unittest
import urllib.error
import urllib.parse
import warnings
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import os  # noqa: E402
import time  # noqa: E402

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.api.session import SESSION_COOKIE  # noqa: E402

#: The seeded sandbox password (0092) — the path that RETIRES when an IdP is
#: configured. Present here to prove the retirement bites on a CORRECT
#: credential, not merely on a wrong one.
PW = "meridian-sandbox"

#: The fictional client registration. None of these is a real value: the real
#: issuer, client id and secret are the founder's and arrive in the
#: environment (§11-A41), never in a committed file.
CLIENT_ID = "libration-console-sandbox"
CLIENT_SECRET = "sandbox-client-secret-not-a-real-one"
#: The IdP's opaque handle for a person. Fictional, like every identity in
#: this tree; it is what migration 0099's `oidc_subject` holds.
SUBJECT = "meridian|00000000-fictional-subject-0001"
KID = "fake-idp-key-1"

# ── the fake IdP's signing key ──────────────────────────────────────────────
# A THROWAWAY 2048-bit RSA keypair, in the open exactly like 0092's sandbox
# password, because it secures nothing: it signs a fake issuer's tokens on a
# loopback port for the length of one test. `n` and `d` are DERIVED from the
# two primes below so the key is re-checkable arithmetic rather than an opaque
# blob. 2048 bits is not decoration — `oidc.MIN_MODULUS_BITS` refuses a
# smaller modulus, so a witness key had to clear the same floor a real
# issuer's does.
_P = int("d3daae77ba95f9fc71506c20a7d1ef14b7f67543251df9f15f00f72e2973b7f3"
         "2041aa943e50485f6848efa5d890d9c5ee1b9923991808b1ac709e8561604a3f"
         "902d63c5f4990d875fbd812d94ed36ecb0007896ec16b825ac2f7e82ed8cbb83"
         "ec7383f620e9787b8c5e2fa4d7fe3ebc0124da778b00c9c1be8845c9d9efa7a9", 16)
_Q = int("c7a33286d6d08a577fec96a46310f76c1aa224d8bc65a819dd7cc8ec5b5ff12a"
         "7e1e6e3580b13aa9aa14a49bed50fe4768f2fb875b49eb2887e538668ab860b5"
         "28997912f42c46c62190a1b32d775bb3066f0c5df6ca8534d78fd1b072bea7fc"
         "000f32c0cc8ee87455364878801fd01fb7d891755d06419da4925a7e7c8deb09", 16)
_E = 65537
_N = _P * _Q
_D = pow(_E, -1, (_P - 1) * (_Q - 1))
_SHA256_DIGEST_INFO = bytes.fromhex("3031300d060960864801650304020105000420")


def _b64u(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _int_b64u(value: int) -> str:
    return _b64u(value.to_bytes((value.bit_length() + 7) // 8, "big"))


def _rs256_sign(signing_input: bytes) -> bytes:
    """EMSA-PKCS1-v1_5 + the private exponent — the inverse of the verifier in
    `api/oidc.py`, written independently here so a shared mistake cannot make
    both halves agree with each other and with nothing else."""
    k = (_N.bit_length() + 7) // 8
    t = _SHA256_DIGEST_INFO + hashlib.sha256(signing_input).digest()
    em = b"\x00\x01" + b"\xff" * (k - len(t) - 3) + b"\x00" + t
    return pow(int.from_bytes(em, "big"), _D, _N).to_bytes(k, "big")


def mint_id_token(*, nonce: str, sub: str = SUBJECT, iss: str, aud=None,
                  exp: int | None = None, alg: str = "RS256",
                  kid: str | None = KID, tamper: bool = False,
                  extra: dict | None = None,
                  header_override: dict | None = None) -> str:
    """A REAL ID token, signed with the fake issuer's real key. Every knob is
    a way it could be wrong, and each one has a test below.

    `header_override` merges into the header AFTER it is built and BEFORE it is
    signed, so `header_override={"alg": "HS512"}` with the default RS256
    signing yields a lying header over a VALID RS256 signature — the token that
    isolates the alg-pin from the signature-length leg (B4)."""
    header = {"alg": alg, "typ": "JWT"}
    if kid is not None:
        header["kid"] = kid
    if header_override:
        header.update(header_override)
    claims = {"iss": iss, "sub": sub, "nonce": nonce,
              "aud": CLIENT_ID if aud is None else aud,
              "iat": int(time.time()),
              "exp": int(time.time()) + 300 if exp is None else exp}
    claims.update(extra or {})
    signing_input = (_b64u(json.dumps(header).encode())
                     + "." + _b64u(json.dumps(claims).encode())).encode("ascii")
    if alg == "none":
        return signing_input.decode("ascii") + "."
    if alg == "HS256":
        # THE ALGORITHM-CONFUSION FORGE: sign with HMAC, keyed by the PUBLIC
        # modulus a verifier that trusts the header would fetch itself.
        import hmac as _hmac
        sig = _hmac.new(_int_b64u(_N).encode(), signing_input,
                        hashlib.sha256).digest()
        return signing_input.decode("ascii") + "." + _b64u(sig)
    sig = bytearray(_rs256_sign(signing_input))
    if tamper:
        sig[-1] ^= 0x01
    return signing_input.decode("ascii") + "." + _b64u(bytes(sig))


def _closed_loopback_port() -> int:
    """A port on THIS machine that nothing is listening on — bind it, read the
    number the kernel picked, close it. A connect there is refused instantly
    and locally, which is the only honest way to witness "the provider did not
    answer" without leaving the machine (`tests/__init__.py`)."""
    probe = socket.socket()
    probe.bind(("127.0.0.1", 0))
    port = probe.getsockname()[1]
    probe.close()
    return port


class _FakeIdP:
    """A local server speaking OIDC discovery, JWKS and the token endpoint.

    **THE TOKEN IT RETURNS IS KEYED TO THE REQUEST'S OWN `code` (auth panel
    B1).** The first draft held ONE shared "last id_token set" slot, and under
    six-shard load that let the covenant's REFUSAL leg flake — a callback's
    token-exchange could read a token minted for a DIFFERENT request, so an
    unknown-key token that must be refused occasionally came back ADMITTED. A
    real authorization code redeems exactly one token; this fake now models
    that, so it is STRUCTURALLY unable to hand back another request's token.
    `responses` maps code → id_token; an unregistered code is a 400, exactly
    like a real IdP refusing a replayed or forged code.

    It is deliberately CREDULOUS about WHETHER a registered code is legitimate —
    that is the IdP's business, and faking its checks would witness the fake,
    not us. What it records is what WE sent it (`token_requests`), which is how
    the client-authentication and redirect_uri legs are witnessed.
    """

    def __init__(self):
        self.responses: dict[str, str] = {}   # code → id_token
        self.token_requests: list[dict] = []
        self.auth_methods = ["client_secret_basic"]
        self.serve_jwks = True
        #: What the discovery document CLAIMS to be. `None` = the truth. A
        #: string here is the hijack an unchecked discovery document allows.
        self.claimed_issuer: str | None = None
        #: path → an HTTP error status the fake answers that GET with instead
        #: of its document: a provider having a bad minute (discovery or the
        #: keys). The token endpoint's refusal needs no knob: an unregistered
        #: code is already a 400.
        self.fail_with: dict[str, int] = {}
        #: Bytes the token endpoint answers 200 with in place of a token: a
        #: body that is not JSON, or one over `oidc.MAX_DOCUMENT_BYTES`.
        self.token_raw: bytes | None = None
        #: path → (redirect status, `Location`) the fake answers that path
        #: with, GET or POST, instead of its document: a provider (or a proxy
        #: in front of it) that sends the crossing somewhere else.
        self.moved: dict[str, tuple[int, str]] = {}
        #: THE PROVIDER'S OWN VIEW OF A HANG-UP. Every connection the crossing
        #: opened and has not yet closed, with what was answered on it. The
        #: fake holds its end of every connection until the CLIENT closes
        #: theirs (`handle` below): an entry that stays here is an answer the
        #: crossing left open, seen from the far side of the socket.
        self.open_connections: dict[int, list[str]] = {}
        self.hangups = threading.Condition()
        outer = self

        class _Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *_a):  # keep the suite's output clean
                pass

            def handle(self):
                with outer.hangups:
                    self.answered = outer.open_connections[id(self)] = []
                try:
                    super().handle()
                    # urllib asks for `Connection: close`, so a server would
                    # end the connection itself and never learn whether the
                    # client did. The fake waits instead for the CLIENT's
                    # hang-up (an empty read): that is what makes it visible.
                    self.connection.recv(1)
                except OSError:
                    pass
                finally:
                    with outer.hangups:
                        del outer.open_connections[id(self)]
                        outer.hangups.notify_all()

            def _answered(self, status):
                path = urllib.parse.urlsplit(self.path).path
                self.answered.append(f"{self.command} {path} -> {status}")

            def _json(self, obj, status=200, location=None):
                body = json.dumps(obj).encode()
                self._answered(status)
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                if location is not None:
                    self.send_header("Location", location)
                self.end_headers()
                self.wfile.write(body)

            def _moved(self, path):
                status, location = outer.moved[path]
                return self._json({"error": "moved"}, status, location)

            def do_GET(self):
                path = urllib.parse.urlsplit(self.path).path
                if path in outer.moved:
                    return self._moved(path)
                if path in outer.fail_with:
                    return self._json({"error": "temporarily_unavailable"},
                                      outer.fail_with[path])
                if path == "/.well-known/openid-configuration":
                    # The identifier is served VERBATIM (it is an exact string
                    # and a real provider's may end in `/`); the endpoint URLs
                    # are well-formed regardless, as a real provider's are.
                    base = outer.issuer.rstrip("/")
                    return self._json({
                        "issuer": outer.claimed_issuer or outer.issuer,
                        "authorization_endpoint": f"{base}/authorize",
                        "token_endpoint": f"{base}/token",
                        "jwks_uri": f"{base}/jwks",
                        "token_endpoint_auth_methods_supported":
                            outer.auth_methods,
                    })
                if path == "/jwks":
                    keys = [{"kty": "RSA", "use": "sig", "alg": "RS256",
                             "kid": KID, "n": _int_b64u(_N),
                             "e": _int_b64u(_E)}] if outer.serve_jwks else []
                    return self._json({"keys": keys})
                return self._json({"error": "not_found"}, 404)

            def do_POST(self):
                length = int(self.headers.get("Content-Length", "0"))
                form = dict(urllib.parse.parse_qsl(
                    self.rfile.read(length).decode()))
                outer.token_requests.append({
                    "form": form,
                    "authorization": self.headers.get("Authorization"),
                })
                path = urllib.parse.urlsplit(self.path).path
                if path in outer.moved:
                    return self._moved(path)
                if outer.token_raw is not None:
                    self._answered(200)
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length",
                                     str(len(outer.token_raw)))
                    self.end_headers()
                    self.wfile.write(outer.token_raw)
                    return None
                # THE JOIN THAT KILLS THE RACE: the token is looked up by THIS
                # request's code, never a shared slot. An unregistered code is
                # a refused exchange, like a replayed or forged code really is.
                token = outer.responses.get(form.get("code"))
                if token is None:
                    return self._json({"error": "invalid_grant"}, 400)
                return self._json({"access_token": "fake-access-token",
                                   "token_type": "Bearer",
                                   "id_token": token})

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        self.port = self.server.server_address[1]
        self.issuer = f"http://127.0.0.1:{self.port}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def stop(self):
        self.server.shutdown()
        self.server.server_close()


class OidcCrossingTest(unittest.TestCase):
    """The crossing, end to end, against the fake issuer."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = db_util.TENANT
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        # F4: the plain-http exception in `oidc._assert_reachable` is gated to
        # this flag — a production process (flag unset) refuses http even to
        # loopback. The witness stands up its fake on http loopback, so the
        # whole class runs with the flag set; tearDownClass removes it.
        os.environ["SPINE_OIDC_ALLOW_HTTP_LOOPBACK"] = "1"
        cls.idp = _FakeIdP()
        # THE SEAT IS AN INSTITUTIONAL ACT, so the witness performs it by hand:
        # 0099 seeds NO subject, and nothing in `packages/` may write one.
        with psycopg.connect(db_util.DSN, autocommit=True) as conn, \
                conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (db_util.TENANT,))
            cur.execute("UPDATE spine.operators SET oidc_subject = %s "
                        "WHERE tenant_id = %s AND handle = 'dean-rivera'",
                        (SUBJECT, db_util.TENANT))
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        cls.idp.stop()
        # **THE SHARD RUNS MODULES IN ONE PROCESS.** A leaked SPINE_OIDC_* here
        # retires the password for every module after this one in the shard —
        # `test_session.py`'s login witnesses would go RED for a reason that
        # has nothing to do with them.
        cls._unconfigure()
        os.environ.pop("SPINE_OIDC_ALLOW_HTTP_LOOPBACK", None)
        db_util.stop_db()

    @staticmethod
    def _configure(idp):
        os.environ["SPINE_OIDC_ISSUER"] = idp.issuer
        os.environ["SPINE_OIDC_CLIENT_ID"] = CLIENT_ID
        os.environ["SPINE_OIDC_CLIENT_SECRET"] = CLIENT_SECRET

    @staticmethod
    def _unconfigure():
        # NOT the loopback flag — that is class-scoped (setUpClass→tearDownClass)
        # and must survive between tests. SPINE_OIDC_REQUIRED IS popped so a
        # latch test cannot leak the fail-closed posture into a sibling.
        for var in ("SPINE_OIDC_ISSUER", "SPINE_OIDC_CLIENT_ID",
                    "SPINE_OIDC_CLIENT_SECRET", "SPINE_OIDC_REDIRECT_URI",
                    "SPINE_OIDC_REQUIRED"):
            os.environ.pop(var, None)

    def setUp(self):
        self.client.cookies.clear()
        self.idp.responses.clear()
        self.idp.token_requests.clear()
        self.idp.auth_methods = ["client_secret_basic"]
        self.idp.serve_jwks = True
        self.idp.claimed_issuer = None
        self.idp.fail_with.clear()
        self.idp.token_raw = None
        self.idp.moved.clear()
        self._configure(self.idp)
        self.addCleanup(self._unconfigure)
        self.addCleanup(self.client.cookies.clear)

    # ── the flow's two halves ───────────────────────────────────────────────
    def _start(self):
        r = self.client.get("/api/console/session/oidc/start",
                            follow_redirects=False)
        self.assertEqual(r.status_code, 307, r.text)
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(r.headers["location"]).query)
        return r, q["state"][0], q["nonce"][0]

    def _arm(self, nonce, *, iss=None, **token_kw) -> str:
        """Mint a token for this nonce and register it under a FRESH code (the
        one the callback will redeem). Returns the code — different flows get
        different codes, so the fake cannot cross their tokens."""
        code = "code-" + secrets.token_hex(8)
        self.idp.responses[code] = mint_id_token(
            nonce=nonce, iss=iss or self.idp.issuer, **token_kw)
        return code

    def _callback(self, state, code):
        return self.client.get(
            f"/api/console/session/oidc/callback?code={code}&state={state}",
            follow_redirects=False)

    def _cross(self, **token_kw):
        _r, state, nonce = self._start()
        return self._callback(state, self._arm(nonce, **token_kw))

    # ── THE CROSSING ITSELF ─────────────────────────────────────────────────
    def test_the_authorization_request_is_the_real_one(self):
        r, state, nonce = self._start()
        loc = urllib.parse.urlsplit(r.headers["location"])
        self.assertEqual(f"{loc.scheme}://{loc.netloc}{loc.path}",
                         f"{self.idp.issuer.rstrip('/')}/authorize",
                         "the redirect must go to the endpoint DISCOVERY "
                         "named, never one this module invented")
        q = urllib.parse.parse_qs(loc.query)
        self.assertEqual(q["response_type"], ["code"])
        self.assertEqual(q["client_id"], [CLIENT_ID])
        self.assertEqual(q["scope"], ["openid"])
        self.assertTrue(q["redirect_uri"][0].endswith(
            "/api/console/session/oidc/callback"))
        # state and nonce are UNGUESSABLE and NOT each other.
        self.assertGreaterEqual(len(state), 22)
        self.assertGreaterEqual(len(nonce), 22)
        self.assertNotEqual(state, nonce)
        # the flow rides a SIGNED cookie, never server memory.
        self.assertIn("spine_oidc_flow", r.cookies)

    def test_a_seated_subject_crosses_and_gets_THE_SAME_witnessed_session(self):
        r = self._cross()
        self.assertEqual(r.status_code, 303, r.text)
        self.assertEqual(r.headers["location"], "/console")
        self.assertIn(SESSION_COOKIE, r.cookies)
        # THE WHOLE POINT: the acting plane's own guard, unchanged, resolves
        # the session the IdP produced to the directory's witnessed seat.
        who = self.client.get("/api/console/session/whoami")
        self.assertEqual(who.status_code, 200, who.text)
        self.assertEqual(who.json()["handle"], "dean-rivera")
        self.assertEqual(who.json()["display_name"], "Dean Rivera")

    def test_the_code_exchange_carries_the_client_credential_and_the_uri(self):
        _r, state, nonce = self._start()
        code = self._arm(nonce)
        self._callback(state, code)
        self.assertEqual(len(self.idp.token_requests), 1)
        req = self.idp.token_requests[0]
        self.assertEqual(req["form"]["grant_type"], "authorization_code")
        # the EXACT code the callback redeemed round-trips to the token endpoint.
        self.assertEqual(req["form"]["code"], code)
        self.assertTrue(req["form"]["redirect_uri"].endswith(
            "/api/console/session/oidc/callback"))
        # client_secret_basic (what discovery advertised) — the secret rides
        # the Authorization header and NEVER the form.
        self.assertNotIn("client_secret", req["form"])
        scheme, blob = req["authorization"].split(" ", 1)
        self.assertEqual(scheme, "Basic")
        self.assertEqual(base64.b64decode(blob).decode(),
                         f"{CLIENT_ID}:{CLIENT_SECRET}")

    def test_the_exchange_follows_the_issuers_advertised_auth_method(self):
        # An issuer registered for client_secret_post gets the credential in
        # the form — the choice is DISCOVERY's, not a guess that breaks the
        # crossing on landing day.
        self.idp.auth_methods = ["client_secret_post"]
        self._cross()
        req = self.idp.token_requests[0]
        self.assertIsNone(req["authorization"])
        self.assertEqual(req["form"]["client_id"], CLIENT_ID)
        self.assertEqual(req["form"]["client_secret"], CLIENT_SECRET)

    # ── every way the token could be a lie ──────────────────────────────────
    def _assert_flat_401(self, r):
        self.assertEqual(r.status_code, 401, r.text)
        # ONE sentence, and it names nobody — not the subject, not a seat.
        self.assertEqual(r.json()["detail"], self._refusal())
        self.assertNotIn(SUBJECT, r.text)
        self.assertNotIn("dean-rivera", r.text)
        self.assertNotIn(SESSION_COOKIE, r.cookies)

    @staticmethod
    def _refusal():
        from packages.spine.api.session import _oidc_refused
        return _oidc_refused().detail

    def test_a_TAMPERED_signature_is_refused(self):
        self._assert_flat_401(self._cross(tamper=True))

    def test_an_EXPIRED_token_is_refused(self):
        self._assert_flat_401(self._cross(exp=int(time.time()) - 3600))

    def test_a_WRONG_NONCE_token_is_refused(self):
        # The replay leg: a token minted for a DIFFERENT sign-in attempt, on a
        # live flow cookie. Without the nonce check this is a working forgery.
        _r, state, _nonce = self._start()
        code = self._arm("a-nonce-from-another-attempt")
        self._assert_flat_401(self._callback(state, code))

    def test_a_WRONG_AUDIENCE_token_is_refused(self):
        # A perfectly valid token this issuer minted FOR ANOTHER CLIENT.
        self._assert_flat_401(self._cross(aud="some-other-relying-party"))

    def test_a_FOREIGN_azp_on_a_SINGLE_audience_token_is_refused(self):
        # F5b — OIDC Core §3.1.3.7 cl.5: `azp` MUST be verified whenever it is
        # present, not only for a multi-audience token. A token AUD'd to us but
        # AZP'd to another client is addressed to someone else. RED-first:
        # delete the `azp is not None` leg → this ADMITS (the len>1 leg alone
        # never fires for a single audience).
        self._assert_flat_401(self._cross(extra={"azp": "some-other-client"}))

    def test_a_MULTI_AUDIENCE_token_with_NO_azp_is_REFUSED(self):
        """**OIDC Core §3.1.3.7 cl.4, WHICH `validate_id_token`'s DOCSTRING
        CLAIMS AND NOTHING WITNESSED.** *"a multi-audience token must carry
        such an `azp` (cl.4)"* — measured 2026-08-14: deleting
        `if len(audience) > 1 and azp != prov.client_id` left this whole
        module GREEN. Its sibling `test_a_FOREIGN_azp_on_a_SINGLE_audience…`
        drives cl.5 (an azp that is PRESENT and wrong); nothing drove the
        token that carries NO azp at all, which is the only shape cl.4
        exists for.

        WHAT IT COSTS: a token an IdP minted for another relying party,
        listing us in `aud` alongside them and naming nobody as the
        authorized party, is a token addressed to someone else. Admitting
        it seats a session on a credential this campus was never the
        subject of — the named-human-in-the-loop principle failing at the
        door, before any approval can even be asked for.

        THE ISOLATION IS THE PAIR: the same multi-audience token WITH a
        correct `azp` must still CROSS. So the refusal below is about the
        missing `azp` and not about multi-audience tokens being refused
        wholesale — a one-sided witness here would pass against a verifier
        that simply rejected every plural `aud`, which is a different
        (and wrong) law.

        RED-first (2026-08-14): with the cl.4 leg deleted, the first half
        answers 303 and `_assert_flat_401` fails.
        """
        self._assert_flat_401(
            self._cross(aud=[CLIENT_ID, "some-other-relying-party"]))
        r = self._cross(aud=[CLIENT_ID, "some-other-relying-party"],
                        extra={"azp": CLIENT_ID})
        self.assertEqual(r.status_code, 303, r.text)
        self.assertIn(SESSION_COOKIE, r.cookies,
                      "a multi-audience token that DOES name this client as "
                      "the authorized party is lawful (cl.4) and must cross")

    def test_an_issuer_configured_WITH_A_TRAILING_SLASH_still_crosses(self):
        # The issuer identifier is an EXACT string in OIDC, and a provider
        # whose identifier really ends in `/` is a correct deployment this
        # module must not refuse. The fake serves its identifier verbatim, so
        # configuring the slash and having the discovery document agree is the
        # whole witness — the well-known PATH is the only place a slash is
        # dropped.
        self.idp.issuer = f"http://127.0.0.1:{self.idp.port}/"
        self.addCleanup(setattr, self.idp, "issuer",
                        f"http://127.0.0.1:{self.idp.port}")
        os.environ["SPINE_OIDC_ISSUER"] = self.idp.issuer
        _r, state, nonce = self._start()
        r = self._callback(state, self._arm(nonce))  # iss defaults to the slash
        self.assertEqual(r.status_code, 303, r.text)
        self.assertIn(SESSION_COOKIE, r.cookies)

    def test_a_WRONG_ISSUER_token_is_refused(self):
        self._assert_flat_401(
            self._cross(iss="https://not-the-campus-idp.example"))

    def test_an_UNSIGNED_or_HMAC_token_is_refused(self):
        # `alg: none` and the algorithm-confusion forge (HMAC keyed by the
        # public modulus) — the two attacks a header-trusting verifier loses to.
        self._assert_flat_401(self._cross(alg="none"))
        self._assert_flat_401(self._cross(alg="HS256"))

    def test_the_ALG_PIN_bites_an_HS_header_over_a_VALID_RS256_signature(self):
        # B4/F2 — the alg-pin's OWN witness. `alg=none`/`HS256` above ALSO trip
        # the signature-length leg, so deleting the `alg != "RS256"` pin left
        # them green (the vacuous-witness species, one function over from the
        # modulus floor's confessed one). This token's header says HS512 but
        # its signature is a VALID RS256 signature over that very header — so
        # with the pin gone `_select_key` finds the RSA key and `_rs256_ok`
        # VERIFIES, and only the pin stands between it and an ADMIT. RED-first:
        # delete `if header.get("alg") != "RS256"` → 303.
        self._assert_flat_401(self._cross(header_override={"alg": "HS512"}))

    def test_a_code_THE_PROVIDER_WILL_NOT_EXCHANGE_is_refused(self):
        # The likeliest real failure of all: a replayed, expired or forged
        # code. Registered under NO token, the fake answers the back channel
        # with 400 and we answer the browser with the one flat refusal — never
        # a 500, never a sentence repeating what the provider said.
        _r, state, _nonce = self._start()
        self._assert_flat_401(
            self._callback(state, "a-code-the-idp-never-issued"))
        self.assertEqual(len(self.idp.token_requests), 1,
                         "the exchange must have been attempted — a refusal "
                         "that never asked proves nothing about the exchange")

    # ── a provider's refusal is CLOSED by the code, never by the collector ──
    #: How long the provider may take to SEE a hang-up the crossing already
    #: made. A closed connection is seen at once; only a broken build waits
    #: this out, so it is generous for a loaded machine.
    HANGUP_WAIT_SECONDS = 30

    def _refused_twice_and_nothing_left_open(self, attempt):
        """Run `attempt` (one sign-in the crossing must refuse) TWICE, run the
        collector, and fail on any `ResourceWarning` raised meanwhile, or on
        any connection the provider still holds open afterwards.

        **WHAT IS WITNESSED, FROM BOTH ENDS.** When the provider answers an
        error status, the opener RAISES `urllib.error.HTTPError`, and that
        error carries the provider's still-open answer. Left unclosed, Python
        3.14 closes it only when the error is collected and says so with a
        `ResourceWarning` ("Implicitly cleaning up <HTTPError 400: ...>"): in a
        server, one open connection per failed sign-in, waiting on the
        collector. A 2xx answer left open raises no warning at all (Python
        closes it silently when collected), so the second end is the
        provider's: every connection the crossing opened must have been hung
        up, and one that was not is named with what was answered on it.

        **WHY TWICE.** The refusal the routes raise is ONE module-level
        exception, and Python chains the error it was raised from onto it as
        `__context__`, so the LAST failure's error stays reachable until a
        later refusal raised inside an `except` replaces it (one raised
        outside an `except` chains nothing and replaces nothing; every attempt
        below is refused inside one). That is why the hosted run's warning came
        after the worker's result, at shutdown, and why the collector run after
        ONE refusal finds nothing. So the first attempt runs OUTSIDE the
        record: it moves that hold off whatever an earlier test left, and the
        collector clears that before recording starts. The second attempt, in
        the record, makes the first one's error garbage, and the collector
        reaches it: every warning recorded is this test's own. For the same
        reason the provider's side judges only the connections the recorded
        attempt opened.
        """
        attempt()
        gc.collect()  # what earlier tests left is not this test's to judge
        with self.idp.hangups:
            earlier = set(self.idp.open_connections)
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", ResourceWarning)
            attempt()
            gc.collect()
        left_open = [f"{w.filename}:{w.lineno}: {w.message}" for w in caught
                     if issubclass(w.category, ResourceWarning)]
        self.assertEqual(left_open, [],
                         "the provider's answer was left open for the "
                         "collector to close, not closed by the code")

        def ours():
            return [answered for conn, answered
                    in self.idp.open_connections.items() if conn not in earlier]
        with self.idp.hangups:
            self.idp.hangups.wait_for(lambda: not ours(),
                                      timeout=self.HANGUP_WAIT_SECONDS)
            still_open = sorted(ours())
        self.assertEqual(still_open, [],
                         "the provider still holds a connection the crossing "
                         "never hung up")

    def test_a_code_the_provider_will_not_exchange_leaves_NOTHING_OPEN(self):
        def attempt():
            _r, state, _nonce = self._start()
            self._assert_flat_401(
                self._callback(state, "a-code-the-idp-never-issued"))
        self._refused_twice_and_nothing_left_open(attempt)
        self.assertEqual(len(self.idp.token_requests), 2,
                         "both exchanges must have been attempted")

    def test_a_DISCOVERY_ERROR_at_the_callback_leaves_NOTHING_OPEN(self):
        def attempt():
            self.idp.fail_with.clear()
            _r, state, nonce = self._start()
            code = self._arm(nonce)
            self.idp.fail_with["/.well-known/openid-configuration"] = 503
            self._assert_flat_401(self._callback(state, code))
        self._refused_twice_and_nothing_left_open(attempt)
        self.assertEqual(self.idp.token_requests, [],
                         "the refusal must come from discovery, before any "
                         "code is exchanged")

    def test_a_KEYS_DOCUMENT_ERROR_leaves_NOTHING_OPEN(self):
        self.idp.fail_with["/jwks"] = 500

        def attempt():
            _r, state, nonce = self._start()
            self._assert_flat_401(self._callback(state, self._arm(nonce)))
        self._refused_twice_and_nothing_left_open(attempt)
        self.assertEqual(len(self.idp.token_requests), 2,
                         "the refusal must come from the keys document, after "
                         "the code was exchanged")

    def test_a_DISCOVERY_ERROR_at_the_start_says_UNREACHABLE_and_leaves_NOTHING_OPEN(self):
        # The provider answered, but with an error status and no document: it
        # is unreachable for this purpose, and the start says so in the same
        # words as a closed port, never "identifies itself differently" (a
        # mismatch is a document that names another issuer).
        self.idp.fail_with["/.well-known/openid-configuration"] = 503

        def attempt():
            r = self.client.get("/api/console/session/oidc/start",
                                follow_redirects=False)
            self.assertEqual(r.status_code, 503, r.text)
            self.assertIn("could not be reached", r.json()["detail"])
            self.assertNotIn("identifies itself differently",
                             r.json()["detail"])
            self.assertNotIn("spine_oidc_flow", r.cookies)
        self._refused_twice_and_nothing_left_open(attempt)

    def test_a_token_answer_OVER_THE_SIZE_BOUND_is_refused_and_leaves_NOTHING_OPEN(self):
        # A 2xx the crossing will not read to its end: refused, and closed by
        # the code, because nothing else closes it. (A body within the bound
        # is read to its end, and `http.client` closes an answer it has read
        # whole, so a short body that is not JSON could not show a leak.)
        from packages.spine.api import oidc
        self.idp.token_raw = b"{" + b" " * (oidc.MAX_DOCUMENT_BYTES + 1024)

        def attempt():
            _r, state, nonce = self._start()
            self._assert_flat_401(self._callback(state, self._arm(nonce)))
        self._refused_twice_and_nothing_left_open(attempt)

    def test_a_refused_exchange_is_LOGGED_as_the_providers_own_answer(self):
        # Closing the answer changes nothing an operator reads: the same one
        # line, carrying the provider's own error, its type and its status.
        _r, state, _nonce = self._start()
        with self.assertLogs("packages.spine.api.session", "ERROR") as logged:
            self._assert_flat_401(
                self._callback(state, "a-code-the-idp-never-issued"))
        [record] = logged.records
        self.assertEqual(record.getMessage(), "the OIDC code exchange failed")
        self.assertIs(record.exc_info[0], urllib.error.HTTPError)
        self.assertEqual(record.exc_info[1].code, 400)
        self.assertEqual(str(record.exc_info[1]), "HTTP Error 400: Bad Request")

    # ── a redirect is an error status, whatever its `Location` says ─────────
    #: A `Location` the standard library cannot parse (a host name in IPv6
    #: brackets), and one it can. The helper follows neither.
    UNPARSEABLE_LOCATION = "https://[idp.example.edu]/sign-in"
    WELL_FORMED_LOCATION = "https://idp.example.edu/sign-in"

    def _a_redirect_from_the_token_endpoint(self, status):
        """The token endpoint answers `status`, once with each `Location`. Each
        time the callback refuses flatly, nothing is left open (from both ends,
        as above), and the log carries the provider's own answer: an
        `HTTPError` with that status and its standard text, the same line for
        both `Location`s."""
        text = f"HTTP Error {status}: {HTTPStatus(status).phrase}"
        for location in (self.WELL_FORMED_LOCATION, self.UNPARSEABLE_LOCATION):
            with self.subTest(status=status, location=location):
                self.idp.moved["/token"] = (status, location)

                def attempt():
                    _r, state, nonce = self._start()
                    self._assert_flat_401(
                        self._callback(state, self._arm(nonce)))
                self._refused_twice_and_nothing_left_open(attempt)
                _r, state, nonce = self._start()
                with self.assertLogs("packages.spine.api.session",
                                     "ERROR") as logged:
                    self._assert_flat_401(
                        self._callback(state, self._arm(nonce)))
                [record] = logged.records
                self.assertEqual(record.getMessage(),
                                 "the OIDC code exchange failed")
                self.assertIs(record.exc_info[0], urllib.error.HTTPError)
                self.assertEqual(record.exc_info[1].code, status)
                self.assertEqual(str(record.exc_info[1]), text)

    def test_a_301_from_the_token_endpoint_is_refused_and_leaves_NOTHING_OPEN(self):
        self._a_redirect_from_the_token_endpoint(301)

    def test_a_302_from_the_token_endpoint_is_refused_and_leaves_NOTHING_OPEN(self):
        self._a_redirect_from_the_token_endpoint(302)

    def test_a_303_from_the_token_endpoint_is_refused_and_leaves_NOTHING_OPEN(self):
        self._a_redirect_from_the_token_endpoint(303)

    def test_a_307_from_the_token_endpoint_is_refused_and_leaves_NOTHING_OPEN(self):
        self._a_redirect_from_the_token_endpoint(307)

    def test_a_308_from_the_token_endpoint_is_refused_and_leaves_NOTHING_OPEN(self):
        self._a_redirect_from_the_token_endpoint(308)

    def test_an_UNREACHABLE_provider_is_LOGGED_as_the_connection_failure_it_is(self):
        # Only an answer can be closed. A provider that never answered raises
        # something other than `HTTPError`, and the helper lets it through as
        # it is: the log names a refused connection, not an error of ours.
        closed = _closed_loopback_port()
        os.environ["SPINE_OIDC_ISSUER"] = f"http://127.0.0.1:{closed}"
        with self.assertLogs("packages.spine.api.session", "ERROR") as logged:
            r = self.client.get("/api/console/session/oidc/start",
                                follow_redirects=False)
        self.assertEqual(r.status_code, 503, r.text)
        [record] = logged.records
        self.assertEqual(record.getMessage(),
                         "the identity provider's discovery could not be read")
        self.assertIs(record.exc_info[0], urllib.error.URLError)
        self.assertIsInstance(record.exc_info[1].reason, ConnectionRefusedError)

    def test_a_DISCOVERY_DOCUMENT_CLAIMING_ANOTHER_ISSUER_is_refused(self):
        # The hijack an unchecked discovery document allows: a well-formed
        # document that hands the flow somebody else's endpoints. OIDC
        # Discovery §4.3 makes the identifier a match. **And the fault is told
        # apart from an outage (R4):** the provider ANSWERED, so the refusal
        # names a configuration mismatch, not "could not be reached".
        self.idp.claimed_issuer = "https://an-issuer-we-never-configured.example"
        r = self.client.get("/api/console/session/oidc/start",
                            follow_redirects=False)
        self.assertEqual(r.status_code, 503, r.text)
        self.assertIn("identifies itself differently", r.json()["detail"])
        self.assertNotIn("could not be reached", r.json()["detail"])
        self.assertNotIn("spine_oidc_flow", r.cookies)

    def test_a_token_signed_by_an_UNKNOWN_KEY_is_refused(self):
        # The issuer publishes no key for this `kid` — a signature nobody can
        # check is not a signature. (This is the leg that FLAKED under load
        # before B1: a shared-slot fake could return a DIFFERENT request's
        # validly-kid'd token here. The per-code fake makes that impossible.)
        self._assert_flat_401(self._cross(kid="a-kid-the-issuer-never-published"))
        self.idp.serve_jwks = False
        self._assert_flat_401(self._cross())

    # ── the directory is the authority, and it does not grow by itself ──────
    def test_an_IdP_SUBJECT_WITH_NO_SEAT_IS_REFUSED_AND_NOTHING_IS_CREATED(self):
        before = self._operator_count()
        self._assert_flat_401(self._cross(sub="meridian|a-person-with-no-seat"))
        self.assertEqual(self._operator_count(), before,
                         "AUTO-PROVISIONING: an IdP identity minted itself a "
                         "seat. A seat is a founder/institutional act; the IdP "
                         "asserts WHO, the directory decides WHETHER.")

    def test_a_DISABLED_seat_cannot_cross(self):
        self._set_active(False)
        self.addCleanup(self._set_active, True)
        self._assert_flat_401(self._cross())

    # ── the SCHEMA's own half of the law (0099) ─────────────────────────────
    def test_the_DATABASE_refuses_a_second_seat_claiming_ONE_subject(self):
        """0097's precedent: the guard above is not the law — the law is the
        constraint, and it is witnessed by driving the write straight at it.

        Two seats sharing one IdP identity would make `_resolve_by_subject`'s
        single-row lookup resolve a person to whichever seat the planner
        reached first. The many seats with NO subject must NOT collide with
        each other, which is what `NULLS DISTINCT` buys and what the second
        half of this test proves is really true rather than assumed.
        """
        with psycopg.connect(db_util.DSN, autocommit=True) as conn, \
                conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (db_util.TENANT,))
            with self.assertRaises(psycopg.errors.UniqueViolation) as caught:
                cur.execute("UPDATE spine.operators SET oidc_subject = %s "
                            "WHERE tenant_id = %s AND handle = 'ops-lead'",
                            (SUBJECT, db_util.TENANT))
            self.assertIn("operators_one_idp_subject_per_tenant",
                          str(caught.exception))
        with psycopg.connect(db_util.DSN, autocommit=True) as conn, \
                conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (db_util.TENANT,))
            # the unseated seats coexist — two NULLs are not a collision.
            cur.execute("SELECT count(*) FROM spine.operators "
                        "WHERE tenant_id=%s AND oidc_subject IS NULL",
                        (db_util.TENANT,))
            self.assertGreaterEqual(cur.fetchone()[0], 2)
            # and a blank subject cannot be seated at all: an ID token with an
            # empty `sub` is refused in code, and the column refuses it too.
            with self.assertRaises(psycopg.errors.CheckViolation) as caught:
                cur.execute("UPDATE spine.operators SET oidc_subject = '   ' "
                            "WHERE tenant_id = %s AND handle = 'ops-lead'",
                            (db_util.TENANT,))
            self.assertIn("operators_idp_subject_is_a_subject",
                          str(caught.exception))

    def test_the_DATABASE_refuses_a_PLAINTEXT_PASSWORD_and_a_BLANK_NAME(self):
        """**FOUND UNWITNESSED BY THE .SQL SWEEP (C4-4, 2026-08-14), beside
        the subject law one line up.** `operators_hash_is_bcrypt` is the
        only thing in the system that says the seat's stored secret is a
        HASH: nothing in `packages/` re-checks the column's shape.

        **~~"`session.py` hands whatever is stored to `bcrypt.checkpw`"~~ —
        RETIRED 2026-08-21 (the re-door's WAVE-2 F4), because it was wrong
        about the mechanism AND wrong about the consequence, and the
        assertions below never depended on either.** MEASURED on this tree:

          · THE MECHANISM. There is no `bcrypt.checkpw` and no Python
            `bcrypt` anywhere in `packages/` — not an import, not a
            dependency. The comparison happens IN SQL, in pgcrypto:
            `session.py`'s login reads
            `AND o.password_hash = crypt(%s, o.password_hash)`, so the
            stored string is handed to `crypt()` as the SALT.

          · THE CONSEQUENCE. A plaintext password at rest therefore FAILS
            CLOSED, it does not become loginable. `crypt()` parses the
            stored plaintext as a salt and returns a 13-character DES hash
            of it — measured: `crypt('cor','cor')` → `'coqX.398ygSuo'` —
            which never equals the stored plaintext, so the seat simply
            cannot sign in. (The bcrypt path itself verifies correctly:
            `h = crypt('x', h)` is TRUE for a real `gen_salt('bf')` hash.)

        **THE CHECK IS KEPT AND THIS WITNESS IS UNCHANGED.** Fail-closed is
        not the same as harmless: a column that will accept a clear password
        is a column an operator will one day be seeded into by hand, and
        `operators_hash_is_bcrypt` is what makes that impossible rather than
        merely inconvenient. What the retired sentence got wrong was WHY it
        matters, and a guard defended by a false mechanism is a guard the
        next reader deletes when they discover the mechanism.

        MEASURED, not argued: with the CHECK weakened to
        `password_hash ~ ''` — which matches every string, including a
        password typed in clear — and the database rebuilt from zero, the
        FULL ORACLE returned GREEN. `operators_display_name_is_present`
        weakened from `> 0` to `>= 0` was green in the same run: a seat
        could be seated with a blank name, and every "a named human
        approved this" it signs downstream would name nobody.

        The sibling above (`operators_idp_subject_is_a_subject`, 0099)
        had this witness from the day it landed. 0092's two did not.
        """
        with psycopg.connect(db_util.DSN, autocommit=True) as conn, \
                conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (db_util.TENANT,))
            with self.assertRaises(psycopg.errors.CheckViolation) as caught:
                cur.execute("UPDATE spine.operators SET password_hash = %s "
                            "WHERE tenant_id = %s AND handle = 'ops-lead'",
                            ("correct horse battery staple", db_util.TENANT))
            self.assertIn("operators_hash_is_bcrypt", str(caught.exception),
                          "a plaintext password can be stored in the column "
                          "the login flow compares against")
            with self.assertRaises(psycopg.errors.CheckViolation) as caught:
                cur.execute("UPDATE spine.operators SET display_name = '   ' "
                            "WHERE tenant_id = %s AND handle = 'ops-lead'",
                            (db_util.TENANT,))
            self.assertIn("operators_display_name_is_present",
                          str(caught.exception),
                          "a seat can carry a blank name, and the console "
                          "renders whoever approved as nothing at all")
            # the discriminator: a REAL bcrypt hash and a real name land,
            # so "the column refuses everything" is not what was proved.
            cur.execute("UPDATE spine.operators SET password_hash = %s, "
                        "display_name = 'Dean Rivera' "
                        "WHERE tenant_id = %s AND handle = 'ops-lead'",
                        ("$2b$12$" + "a" * 53, db_util.TENANT))

    # ── the CSRF leg: the state parameter must round-trip ───────────────────
    def test_a_MISMATCHED_state_is_refused(self):
        _r, state, nonce = self._start()
        code = self._arm(nonce)
        self._assert_flat_401(self._callback(state + "x", code))

    def test_a_NON_ASCII_state_refuses_FLAT_not_500(self):
        # B3/F1 — `hmac.compare_digest` raises TypeError on a non-ASCII `str`,
        # and a stranger controls `state`. On a LIVE flow cookie (so the compare
        # is actually reached) a non-ASCII state must land on the one flat
        # refusal, never a 500. RED-first: revert the callback's `oidc.ct_eq`
        # to `hmac.compare_digest` → this becomes a 500.
        _r, _state, nonce = self._start()
        code = self._arm(nonce)
        r = self.client.get(
            "/api/console/session/oidc/callback?code=" + code
            + "&state=café☠",
            follow_redirects=False)
        self._assert_flat_401(r)

    def test_a_callback_with_NO_FLOW_COOKIE_is_refused(self):
        _r, state, nonce = self._start()
        code = self._arm(nonce)
        self.client.cookies.clear()   # the browser that never started a flow
        self._assert_flat_401(self._callback(state, code))

    def test_TWO_INTERLEAVED_flows_each_get_their_OWN_token(self):
        # B1 — the deterministic proof the fake cannot cross tokens. Two
        # browsers (two cookie jars), both flows started before either
        # finishes, the callbacks interleaved. Flow A carries a SEATED subject,
        # flow B a subject with NO seat. Each callback redeems ITS OWN code:
        # A crosses (303, its own seat), B refuses (401). A shared "last set"
        # slot would hand B's token to A and A would fail its nonce — so a green
        # here is the per-code join doing its job.
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        a, b = TestClient(app), TestClient(app)

        def _begin(client):
            r = client.get("/api/console/session/oidc/start",
                           follow_redirects=False)
            q = urllib.parse.parse_qs(
                urllib.parse.urlsplit(r.headers["location"]).query)
            return q["state"][0], q["nonce"][0]

        stateA, nonceA = _begin(a)
        stateB, nonceB = _begin(b)
        codeA = self._arm(nonceA, sub=SUBJECT)                  # seated
        codeB = self._arm(nonceB, sub="meridian|no-seat-here")  # unseated
        # interleave: B lands first, then A.
        respB = b.get(f"/api/console/session/oidc/callback?code={codeB}"
                      f"&state={stateB}", follow_redirects=False)
        respA = a.get(f"/api/console/session/oidc/callback?code={codeA}"
                      f"&state={stateA}", follow_redirects=False)
        self.assertEqual(respB.status_code, 401, "the no-seat flow must refuse")
        self.assertEqual(respA.status_code, 303, respA.text)
        # A got ITS OWN token — it is the seated seat, not B's identity.
        self.assertEqual(a.get("/api/console/session/whoami").json()["handle"],
                         "dean-rivera")

    def test_a_callback_with_NO_CODE_is_refused(self):
        # The IdP refusing (`?error=access_denied`) lands here with no code.
        _r, state, _nonce = self._start()
        r = self.client.get(
            f"/api/console/session/oidc/callback?error=access_denied&state={state}",
            follow_redirects=False)
        self._assert_flat_401(r)

    def test_the_TWO_COOKIES_cannot_be_replayed_as_each_other(self):
        # Both cookies are signed with the same key, so the ONLY thing keeping
        # one out of the other's reader is the payload's own stamp. The class
        # is closed from BOTH ends, and both ends are witnessed here.
        from packages.spine.api.session import _mint_flow, mint_token
        _r, state, nonce = self._start()
        code = self._arm(nonce)
        self.client.cookies.clear()
        self.client.cookies.set("spine_oidc_flow",
                                mint_token("00000000-0000-4000-8000-000000000009",
                                           db_util.TENANT))
        self._assert_flat_401(self._callback(state, code))
        # …and the reverse: a flow cookie presented as a SESSION is not a seat.
        self.client.cookies.clear()
        self.client.cookies.set(SESSION_COOKIE, _mint_flow("st", "no"))
        who = self.client.get("/api/console/session/whoami")
        self.assertEqual(who.status_code, 401, who.text)

    def test_an_UNREACHABLE_provider_says_SO_and_not_unconfigured(self):
        # A configured provider that will not answer is a DIFFERENT fact from a
        # deployment that has none, and saying "not wired here" would be this
        # module lying about its own state. Pointed at a closed loopback port,
        # the crossing must name the provider as the thing that failed.
        closed = _closed_loopback_port()
        os.environ["SPINE_OIDC_ISSUER"] = f"http://127.0.0.1:{closed}"
        r = self.client.get("/api/console/session/oidc/start",
                            follow_redirects=False)
        self.assertEqual(r.status_code, 503, r.text)
        self.assertIn("could not be reached", r.json()["detail"])
        self.assertNotIn("no identity provider is configured",
                         r.json()["detail"])

    # ── THE RETIREMENT: configured ⇒ the sandbox password is a closed door ──
    def test_the_sandbox_password_RETIRES_when_the_IdP_is_configured(self):
        r = self.client.post("/api/console/session/login",
                             json={"handle": "dean-rivera", "password": PW})
        self.assertEqual(r.status_code, 410, r.text)
        detail = r.json()["detail"]
        self.assertIn("retired", detail)
        self.assertIn("/api/console/session/oidc/start", detail)
        self.assertNotIn(SESSION_COOKIE, r.cookies)
        # A CORRECT credential is refused, so this is a retirement and not a
        # rejection; and the refusal is byte-identical for a wrong one, so the
        # closed door is not a directory either.
        wrong = self.client.post("/api/console/session/login",
                                 json={"handle": "dean-rivera",
                                       "password": "not-the-password"})
        self.assertEqual(wrong.json()["detail"], detail)
        unknown = self.client.post("/api/console/session/login",
                                   json={"handle": "nobody-here",
                                         "password": PW})
        self.assertEqual(unknown.json()["detail"], detail)

    def test_LOSING_a_secret_fails_OPEN_by_default_and_CLOSED_under_the_latch(self):
        # B2 — the fail-open the auth panel caught, and the latch that closes
        # it. setUp leaves all three secrets set, so the password is retired.
        retired = self.client.post("/api/console/session/login",
                                   json={"handle": "dean-rivera", "password": PW})
        self.assertEqual(retired.status_code, 410, retired.text)
        # A secret is LOST. By default (SSO not declared required) the crossed
        # campus silently FALLS BACK — the published sandbox seat signs in.
        # This is the danger, witnessed live rather than argued.
        os.environ.pop("SPINE_OIDC_CLIENT_SECRET")
        fell_back = self.client.post("/api/console/session/login",
                                     json={"handle": "dean-rivera",
                                           "password": PW})
        self.assertEqual(fell_back.status_code, 200, fell_back.text)
        self.assertIn(SESSION_COOKIE, fell_back.cookies)
        # THE LATCH: the founder declares SSO required. The SAME lost secret now
        # FAILS CLOSED — nobody signs in, the sandbox password does NOT return.
        self.client.cookies.clear()
        os.environ["SPINE_OIDC_REQUIRED"] = "1"   # _unconfigure pops it
        closed = self.client.post("/api/console/session/login",
                                  json={"handle": "dean-rivera", "password": PW})
        self.assertEqual(closed.status_code, 503, closed.text)
        self.assertNotIn(SESSION_COOKIE, closed.cookies)
        self.assertIn("requires campus single sign-on", closed.json()["detail"])
        # and the crossing routes fail closed the same way, not the T0 "no IdP".
        start = self.client.get("/api/console/session/oidc/start",
                                follow_redirects=False)
        self.assertEqual(start.status_code, 503, start.text)
        self.assertIn("requires campus single sign-on", start.json()["detail"])

    # ── helpers ─────────────────────────────────────────────────────────────
    def _operator_count(self) -> int:
        with psycopg.connect(db_util.DSN, autocommit=True) as conn, \
                conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (db_util.TENANT,))
            cur.execute("SELECT count(*) FROM spine.operators WHERE tenant_id=%s",
                        (db_util.TENANT,))
            return cur.fetchone()[0]

    def _set_active(self, active: bool) -> None:
        with psycopg.connect(db_util.DSN, autocommit=True) as conn, \
                conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (db_util.TENANT,))
            cur.execute("UPDATE spine.operators SET active=%s "
                        "WHERE tenant_id=%s AND handle='dean-rivera'",
                        (active, db_util.TENANT))


class UnconfiguredPostureTest(unittest.TestCase):
    """**THE POSTURE EVERY OTHER WITNESS IN THIS REPO RUNS UNDER.** No IdP is
    configured anywhere in this tree, and until the founder's credentials land
    in an environment none is. The sandbox password must therefore still work,
    and the crossing must say plainly that it is not wired — never pretend."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = db_util.TENANT
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        OidcCrossingTest._unconfigure()
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        db_util.stop_db()

    def setUp(self):
        self.client.cookies.clear()
        OidcCrossingTest._unconfigure()

    def test_the_sandbox_password_still_signs_a_seat_in(self):
        r = self.client.post("/api/console/session/login",
                             json={"handle": "dean-rivera", "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertIn(SESSION_COOKIE, r.cookies)

    def test_the_crossing_says_it_is_NOT_CONFIGURED_rather_than_pretending(self):
        for path in ("/api/console/session/oidc/start",
                     "/api/console/session/oidc/callback?code=x&state=y"):
            r = self.client.get(path, follow_redirects=False)
            self.assertEqual(r.status_code, 503, f"{path}: {r.text}")
            self.assertIn("no identity provider is configured",
                          r.json()["detail"])

    def test_a_PARTIAL_configuration_is_NOT_configured_but_the_LATCH_closes_it(self):
        # Two of three is not a crossing. **By default** a half-configured
        # deployment must not retire the only working sign-in it has — the T0
        # password still works.
        os.environ["SPINE_OIDC_ISSUER"] = "https://idp.example.edu"
        os.environ["SPINE_OIDC_CLIENT_ID"] = CLIENT_ID
        self.addCleanup(OidcCrossingTest._unconfigure)
        r = self.client.post("/api/console/session/login",
                             json={"handle": "dean-rivera", "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        # **But once SSO is DECLARED required (B2), the same partial config
        # FAILS CLOSED** — the published sandbox seats do NOT sign back in.
        os.environ["SPINE_OIDC_REQUIRED"] = "1"
        r2 = self.client.post("/api/console/session/login",
                              json={"handle": "dean-rivera", "password": PW})
        self.assertEqual(r2.status_code, 503, r2.text)
        self.assertNotIn(SESSION_COOKIE, r2.cookies)
        self.assertIn("requires campus single sign-on", r2.json()["detail"])


class TheConsoleSaysTheDoorsOwnRefusalTest(unittest.TestCase):
    """**ISSUE 1111 — THE CONSOLE'S WITNESSES CARRY THE SERVER'S OWN BYTES.**

    The console's sign-in now shows the login door's own sentence when the
    latch closes it (503) and when the crossing retires it (410). Its table
    (`web/src/console/ConsoleShell.test.tsx`) feeds those rows from ONE whole
    literal each, `LATCH_REFUSAL` and `RETIREMENT`; this class holds the
    server's constants EQUAL to them, so a server that drops a clause, or a
    console witness that drifts from it, fails here. Beside the tie, the real
    door is driven under the latch (every two of the three settings, and none)
    and under the crossing: the status, no session cookie, and the detail
    equal to the constant. Both refusals are raised before any connection
    opens, so the database is not what these rows prove."""

    SHELL_TEST = (pathlib.Path(__file__).resolve().parents[3]
                  / "web" / "src" / "console" / "ConsoleShell.test.tsx")
    SETTINGS = {"SPINE_OIDC_ISSUER": "https://idp.example.edu",
                "SPINE_OIDC_CLIENT_ID": CLIENT_ID,
                "SPINE_OIDC_CLIENT_SECRET": CLIENT_SECRET}

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = db_util.TENANT
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        OidcCrossingTest._unconfigure()
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        db_util.stop_db()

    def setUp(self):
        self.client.cookies.clear()
        OidcCrossingTest._unconfigure()
        self.addCleanup(OidcCrossingTest._unconfigure)

    def _literal(self, name: str) -> str:
        """The ONE whole single-quoted literal `const <name> = '…'` in the
        console's table: never a substring of the file."""
        prefix = f"const {name} = '"
        found = [line[len(prefix):-1]
                 for line in self.SHELL_TEST.read_text(encoding="utf-8")
                 .splitlines()
                 if line.startswith(prefix) and line.endswith("'")
                 and "'" not in line[len(prefix):-1]]
        self.assertEqual(len(found), 1, f"{self.SHELL_TEST.name} must carry "
                         f"exactly one `{prefix}…'` line; found {len(found)}")
        return found[0]

    def test_the_console_table_carries_the_doors_own_sentences(self):
        from packages.spine.api import session
        self.assertEqual(session._oidc_misconfigured().status_code, 503)
        self.assertEqual(session._oidc_misconfigured().detail,
                         self._literal("LATCH_REFUSAL"))
        self.assertEqual(session._password_retired().status_code, 410)
        self.assertEqual(session._password_retired().detail,
                         self._literal("RETIREMENT"))

    def _refused(self, status: int, detail: str) -> None:
        r = self.client.post("/api/console/session/login",
                             json={"handle": "dean-rivera", "password": PW})
        self.assertEqual(r.status_code, status, r.text)
        self.assertEqual(r.json(), {"detail": detail})
        self.assertNotIn(SESSION_COOKIE, r.cookies)
        self.assertNotIn("set-cookie", r.headers)

    def test_under_the_latch_the_door_answers_503_with_its_own_sentence(self):
        from packages.spine.api import session
        names = sorted(self.SETTINGS)
        kept_sets = [tuple(n for n in names if n != lost) for lost in names]
        kept_sets.append(())
        for kept in kept_sets:
            with self.subTest(kept=kept):
                OidcCrossingTest._unconfigure()
                self.client.cookies.clear()
                os.environ["SPINE_OIDC_REQUIRED"] = "1"
                for name in kept:
                    os.environ[name] = self.SETTINGS[name]
                self._refused(503, session._oidc_misconfigured().detail)

    def test_under_the_crossing_the_door_answers_410_with_its_own_sentence(self):
        from packages.spine.api import session
        for required in ("", "1"):
            with self.subTest(required=required):
                OidcCrossingTest._unconfigure()
                self.client.cookies.clear()
                os.environ.update(self.SETTINGS)
                if required:
                    os.environ["SPINE_OIDC_REQUIRED"] = required
                self._refused(410, session._password_retired().detail)


class IdTokenVerifierTest(unittest.TestCase):
    """The verifier's own arithmetic — no DB, no server, no app."""

    def test_a_signature_over_OTHER_BYTES_does_not_verify(self):
        from packages.spine.api import oidc
        jwk = {"kty": "RSA", "n": _int_b64u(_N), "e": _int_b64u(_E)}
        sig = _rs256_sign(b"the-real-message")
        self.assertTrue(oidc._rs256_ok(b"the-real-message", sig, jwk))
        self.assertFalse(oidc._rs256_ok(b"the-real-messagf", sig, jwk))

    def test_a_SIGNATURE_OF_THE_WRONG_LENGTH_is_refused(self):
        """**THE IMMEDIATE NEIGHBOUR OF THE LEG I DID CATCH, and it was
        vacuous too (the door's F4, 2026-08-14).** `_rs256_ok` opens with
        `k = (n.bit_length() + 7) // 8` and `if len(signature) != k: return
        False`. Delete that line and `test_session_oidc` stays 38/38 — the
        length leg had no witness, in the very function this sweep
        audited.

        WHY IT IS NOT COSMETIC: RSASSA-PKCS1-v1_5 fixes the signature at
        exactly k octets. Without the check, `int.from_bytes` happily
        reads a LONGER string, and any number of leading zero bytes
        yields the SAME integer — so one message gains an unbounded
        family of byte-distinct signatures that all verify. It is the
        same malleability the `s >= n` leg refuses, entering by the other
        door, and it is why the two legs sit one line apart.

        THE ISOLATION: one honest signature, asserted to verify; then the
        SAME signature with a single leading zero byte. The integers are
        asserted EQUAL, so the only difference the verifier can possibly
        be reacting to is the length — that assertion is not decoration,
        it is what makes the refusal attributable.

        RED-first (2026-08-14): with `if len(signature) != k` deleted the
        padded spelling verifies and `assertFalse` fails.
        """
        from packages.spine.api import oidc
        jwk = {"kty": "RSA", "n": _int_b64u(_N), "e": _int_b64u(_E)}
        message = b"a signature is exactly k octets"
        honest = _rs256_sign(message)
        self.assertTrue(oidc._rs256_ok(message, honest, jwk),
                        "the honest signature does not verify — the refusal "
                        "below would prove nothing")
        padded = b"\x00" + honest
        self.assertEqual(
            int.from_bytes(padded, "big"), int.from_bytes(honest, "big"),
            "the padded spelling is a different NUMBER, so a refusal below "
            "could be the arithmetic rather than the length")
        self.assertFalse(
            oidc._rs256_ok(message, padded, jwk),
            "a signature of the WRONG LENGTH verified: leading zero bytes "
            "leave the integer unchanged, so this message now has an "
            "unbounded family of byte-distinct signatures that all pass")

    def test_an_OUT_OF_RANGE_SIGNATURE_SPELLING_is_refused(self):
        """**ONE SIGNATURE PER MESSAGE — the `s >= n` leg, which the code
        claims in a comment and nothing witnessed.** `_rs256_ok` says it:
        *"s and s+n recover identically; refusing the out-of-range spelling
        keeps one signature per message."* Measured 2026-08-14: deleting
        `if s >= n: return False` left the whole module GREEN.

        WHY IT IS NOT COSMETIC: `pow(s, e, n)` reduces mod n, so `s` and
        `s + n` recover the SAME block. Without this leg a token has TWO
        byte-distinct signatures that both verify — RSASSA-PKCS1-v1_5 is
        specified as a DETERMINISTIC scheme precisely so it does not, and
        anything downstream that ever keys, caches, de-duplicates or
        blacklists a credential by its signature bytes would treat one
        forged spelling as a different credential.

        THE ISOLATION IS THE PAIR AND THE LENGTH: the malleable spelling is
        the SAME length as the honest one (so the `len(signature) != k` leg
        cannot be what refuses it), over the SAME message, under the SAME
        key — and the honest spelling is asserted to VERIFY. The only
        difference between the two calls is `s` vs `s + n`.

        `s + n` must still fit in k bytes or the length leg would take it,
        so the witness searches a few messages for one that does and says
        so if it cannot find one — a witness that silently degraded into
        "no candidate, nothing asserted" would be the shape this whole
        sweep exists to refuse.

        RED-first (2026-08-14): with `if s >= n` deleted, the malleable
        spelling verifies and `assertFalse` fails.
        """
        from packages.spine.api import oidc
        jwk = {"kty": "RSA", "n": _int_b64u(_N), "e": _int_b64u(_E)}
        k = (_N.bit_length() + 7) // 8
        message = malleable = None
        for i in range(64):
            candidate = b"one-spelling-per-message-%d" % i
            s = int.from_bytes(_rs256_sign(candidate), "big")
            if s + _N < 256 ** k:
                message, malleable = candidate, (s + _N).to_bytes(k, "big")
                break
        self.assertIsNotNone(
            message,
            "no signature in 64 tries had room for the s+n spelling inside "
            "k bytes — this witness asserted NOTHING, which is worse than "
            "no witness at all")
        honest = _rs256_sign(message)
        # **TWO ASSERTIONS THAT USED TO SIT HERE COULD NOT FAIL, and the
        # door struck them (F5, 2026-08-14): `len(malleable) ==
        # len(honest)` is forced — both are `.to_bytes(k, "big")` — and
        # `malleable != honest` is forced because N > 0. A guard that
        # cannot fail is the exact thing this arc exists to refuse, so
        # they are comments now rather than assertions wearing a guard's
        # clothes.** What they were reaching for is real and IS enforced:
        # the search above only accepts a candidate when `s + _N` fits in
        # k bytes, so the length leg cannot be what refuses below.
        self.assertTrue(oidc._rs256_ok(message, honest, jwk),
                        "the honest signature does not verify — the refusal "
                        "below would prove nothing")
        self.assertFalse(
            oidc._rs256_ok(message, malleable, jwk),
            "an OUT-OF-RANGE signature spelling verified: s and s+n recover "
            "identically, so this message now has two valid signatures and "
            "the scheme is no longer deterministic")

    def test_a_SHORT_MODULUS_is_refused_however_valid_its_signature(self):
        """A 511-bit issuer key is a broken issuer, and the floor refuses it
        even though its signature is arithmetically perfect.

        **THE POSITIVE CONTROL IS THE POINT OF THIS TEST.** Its first draft
        built the short key out of two truncated NON-PRIME factors: nothing it
        signed could ever verify, so `assertFalse` passed without the floor
        existing at all — a witness that measured nothing and read exactly like
        one that measured everything (`test_suite_integrity.py`'s whole
        subject). The factors below are real primes and the same signature
        VERIFIES the moment the floor is lowered, which is what makes the
        refusal attributable to the floor.
        """
        from packages.spine.api import oidc
        p = 0x80000000000000000000000000000000000000000000000000000000012345b9
        q = 0x800000000000000000000000000000000000000000000000000000000765448b
        n, e = p * q, 65537
        d = pow(e, -1, (p - 1) * (q - 1))
        k = (n.bit_length() + 7) // 8
        t = _SHA256_DIGEST_INFO + hashlib.sha256(b"m").digest()
        em = b"\x00\x01" + b"\xff" * (k - len(t) - 3) + b"\x00" + t
        sig = pow(int.from_bytes(em, "big"), d, n).to_bytes(k, "big")
        jwk = {"kty": "RSA", "n": _int_b64u(n), "e": _int_b64u(e)}
        self.assertLess(n.bit_length(), oidc.MIN_MODULUS_BITS)
        self.assertFalse(oidc._rs256_ok(b"m", sig, jwk))
        with mock.patch.object(oidc, "MIN_MODULUS_BITS", 256):
            self.assertTrue(
                oidc._rs256_ok(b"m", sig, jwk),
                "the short key's signature does not verify even with the floor "
                "lowered — so the refusal above proves nothing about the floor")

    def test_an_EMPTY_SUBJECT_is_refused_by_the_verifier(self):
        # S7 — the sub-non-empty check's OWN witness, isolated at the verifier
        # because at the HTTP layer an empty sub and a no-seat sub are the same
        # flat 401. A token that passes EVERY other leg but carries `sub=""`
        # must return None; RED-first: delete the `not subject.strip()` check →
        # it returns the empty string, which would then be looked up against a
        # column that could hold one.
        from packages.spine.api import oidc
        prov = oidc.Provider(issuer="https://idp.example",
                             client_id=CLIENT_ID, client_secret="x")
        keys = [{"kty": "RSA", "kid": KID,
                 "n": _int_b64u(_N), "e": _int_b64u(_E)}]
        tok = mint_id_token(nonce="n", iss="https://idp.example", sub="")
        self.assertIsNone(
            oidc.validate_id_token(tok, prov=prov, keys=keys, nonce="n"))

    def test_a_NON_HTTPS_issuer_that_is_not_this_machine_is_refused(self):
        from packages.spine.api import oidc
        with self.assertRaises(ValueError):
            oidc.discover("http://idp.example.edu")

    def test_http_loopback_is_refused_UNLESS_the_test_flag_is_set(self):
        # F4 — the plain-http exception is gated. Without the flag (a
        # production process) even loopback http is refused; with it, allowed.
        from packages.spine.api import oidc
        self.addCleanup(os.environ.pop, "SPINE_OIDC_ALLOW_HTTP_LOOPBACK", None)
        os.environ.pop("SPINE_OIDC_ALLOW_HTTP_LOOPBACK", None)
        with self.assertRaises(ValueError):
            oidc._assert_reachable("http://127.0.0.1:9/jwks")
        os.environ["SPINE_OIDC_ALLOW_HTTP_LOOPBACK"] = "1"
        oidc._assert_reachable("http://127.0.0.1:9/jwks")  # no raise
        # https is always fine; http to a non-loopback host never is.
        oidc._assert_reachable("https://idp.example.edu/jwks")
        with self.assertRaises(ValueError):
            oidc._assert_reachable("http://idp.example.edu/jwks")


if __name__ == "__main__":
    unittest.main()
