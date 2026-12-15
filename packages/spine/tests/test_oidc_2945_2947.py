"""Red-first regression witness for #2945 and #2947 in `packages/spine/api/oidc.py`.

Drives both public FastAPI HTTP routes (`GET /api/console/session/oidc/start` and
`GET /api/console/session/oidc/callback` via `TestClient(app)` with `session._conn`
and `oidc._OPENER.open` poisoned, zero DB, zero sockets) and direct `oidc.*`
entry points:

- `#2945` (P1 — OIDC SSRF, userinfo+backslash parser confusion, and path traversal):
  - Rejects `\\` and any userinfo (`user:pass@`, `user@`, `@`) unconditionally in
    `_assert_reachable()`, `discover()`, `authorization_url()`, `exchange_code()`,
    and `fetch_jwks()`, even when `SPINE_OIDC_ALLOW_HTTP_LOOPBACK=1`, and never
    echoes credentials or raw URLs in exceptions or logs.
  - Rejects `.`, `..`, percent-encoded `%2e`/`%2E`/`%2f`/`%5c`, and `//`
    (including repeated trailing `//`) in `discover(issuer)` while preserving a
    single trailing `/`.
  - Blocks SSRF / non-global targets in `_assert_reachable()`: cloud metadata
    (`169.254.169.254`), loopback (`127.0.0.1`, `::1`, `localhost`) over HTTPS
    even when `SPINE_OIDC_ALLOW_HTTP_LOOPBACK=1`, IPv4-mapped IPv6, 6to4, Teredo,
    NAT64, RFC 1918, CGNAT (`100.64.0.0/10`), RFC 5737, multicast, reserved,
    unspecified, IPv6 zone IDs, local/trailing-dot/empty-label hostnames,
    non-canonical numeric IPv4 literals (octal, hex, shorthand, decimal integer),
    and IDNA Unicode homoglyphs.
- `#2947` (P1 — `validate_id_token()` claim bounds, `azp: null`, and `nonce`/`ct_eq`):
  - Requires `exp > iat` strictly (refuses `exp <= iat`).
  - Requires finite `0 <= auth_time <= now + CLOCK_SKEW_SECONDS` when `auth_time`
    is present, and finite `0 <= nbf <= now + CLOCK_SKEW_SECONDS` with `nbf < exp`
    when `nbf` is present.
  - Refuses explicit `"azp": null` (and any non-`str` / mismatched `azp`) on
    single-`aud` tokens as well as multi-`aud` tokens.
  - Refuses empty `nonce=""` and returns `None` cleanly on `nonce=None` or
    non-`str` `nonce` without raising; hardens `ct_eq()` to return `False` on
    non-`str` inputs.

Fictional data only (`idp.example.edu`, `console.example.edu`, fixed clocks).
"""
from __future__ import annotations

import base64
import io
import ipaddress
import json
import os
import unittest
from unittest import mock

from fastapi.testclient import TestClient

from packages.spine.api import oidc, session
from packages.spine.api.app import app
from packages.spine.tests.oidc_expiry_rsa import (
    _E,
    _N,
    _b64u,
    _int_b64u,
    _rs256_sign,
)

_FIXED_NOW = 1_700_000_000
_FUTURE_EXP = _FIXED_NOW + 300
_ISSUER = "https://idp.example.edu"
_CLIENT_ID = "libration-console-sandbox"
_CLIENT_SECRET = "fictional-oidc-2945-2947-secret"
_SESSION_SECRET = "fictional-session-secret-2945-2947"
_REDIRECT_URI = "https://console.example.edu/api/console/session/oidc/callback"
_SUBJECT = "meridian|00000000-fictional-subject-2947"
_KID = "fictional-2947-key-1"
_NONCE = "fictional-2947-nonce"
_STATE = "fictional-2947-state"
_TENANT_ID = "11111111-1111-4111-8111-111111111111"

_ENV_KEYS = (
    "SPINE_SESSION_SECRET",
    "SPINE_TENANT_ID",
    "SPINE_OIDC_ISSUER",
    "SPINE_OIDC_CLIENT_ID",
    "SPINE_OIDC_CLIENT_SECRET",
    "SPINE_OIDC_REQUIRED",
    "SPINE_OIDC_ALLOW_HTTP_LOOPBACK",
    "SPINE_OIDC_REDIRECT_URI",
)


class _StrSubclass(str):
    """Exact-`str` discriminator subclass for defense-in-depth nonce/azp checks."""


def _mint_raw_token(header_json: str, payload_json: str) -> str:
    hdr_b64 = _b64u(header_json.encode("utf-8"))
    pay_b64 = _b64u(payload_json.encode("utf-8"))
    signing_input = f"{hdr_b64}.{pay_b64}".encode("ascii")
    sig_b64 = _b64u(_rs256_sign(signing_input))
    return f"{hdr_b64}.{pay_b64}.{sig_b64}"


def _valid_header_json() -> str:
    return json.dumps(
        {"alg": "RS256", "typ": "JWT", "kid": _KID},
        separators=(",", ":"),
        allow_nan=False,
    )


def _mint_claims_token(claims: dict) -> str:
    payload_json = json.dumps(claims, separators=(",", ":"), allow_nan=False)
    return _mint_raw_token(_valid_header_json(), payload_json)


def _base_claims(**overrides) -> dict:
    claims: dict = {
        "iss": _ISSUER,
        "aud": _CLIENT_ID,
        "sub": _SUBJECT,
        "nonce": _NONCE,
        "iat": _FIXED_NOW,
        "exp": _FUTURE_EXP,
    }
    claims.update(overrides)
    return claims


class _FakeHttpAnswer(io.BytesIO):
    """Minimal context-managed response matching `_OPENER.open()`'s contract."""

    def __enter__(self) -> _FakeHttpAnswer:
        return self

    def __exit__(self, *_exc) -> None:
        self.close()


class _InProcessProviderTransport:
    """Routes `oidc._OPENER.open` calls to in-process OIDC responses without sockets."""

    def __init__(self, issuer: str) -> None:
        self.issuer = issuer
        self.default_id_token: str = ""
        self.discovery_override: dict | None = None
        self.requested_urls: list[str] = []
        self.answers: list[_FakeHttpAnswer] = []

    def open(self, req, timeout=None) -> _FakeHttpAnswer:
        self.requested_urls.append(req.full_url)
        base = self.issuer[:-1] if self.issuer.endswith("/") else self.issuer
        if req.full_url == f"{base}/.well-known/openid-configuration":
            doc = self.discovery_override or {
                "issuer": self.issuer,
                "authorization_endpoint": f"{base}/authorize",
                "token_endpoint": f"{base}/token",
                "jwks_uri": f"{base}/jwks",
                "token_endpoint_auth_methods_supported": ["client_secret_basic"],
            }
            body = json.dumps(doc).encode("utf-8")
        elif req.full_url == f"{base}/token":
            body = json.dumps(
                {
                    "access_token": "fictional-access-token",
                    "token_type": "Bearer",
                    "id_token": self.default_id_token,
                }
            ).encode("utf-8")
        elif req.full_url == f"{base}/jwks":
            body = json.dumps(
                {
                    "keys": [
                        {
                            "kty": "RSA",
                            "use": "sig",
                            "alg": "RS256",
                            "kid": _KID,
                            "n": _int_b64u(_N),
                            "e": _int_b64u(_E),
                        }
                    ]
                }
            ).encode("utf-8")
        else:
            raise AssertionError(f"unexpected provider URL requested: {req.full_url!r}")
        answer = _FakeHttpAnswer(body)
        self.answers.append(answer)
        return answer


class _EnvIsolatedTestCase(unittest.TestCase):
    """Isolates all OIDC and session environment variables per test."""

    def setUp(self) -> None:
        saved_env = {k: os.environ.get(k) for k in _ENV_KEYS}

        def _restore() -> None:
            for k, val in saved_env.items():
                if val is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = val

        self.addCleanup(_restore)
        for k in _ENV_KEYS:
            os.environ.pop(k, None)
        os.environ["SPINE_SESSION_SECRET"] = _SESSION_SECRET
        os.environ["SPINE_TENANT_ID"] = _TENANT_ID
        os.environ["SPINE_OIDC_ISSUER"] = _ISSUER
        os.environ["SPINE_OIDC_CLIENT_ID"] = _CLIENT_ID
        os.environ["SPINE_OIDC_CLIENT_SECRET"] = _CLIENT_SECRET
        os.environ["SPINE_OIDC_REDIRECT_URI"] = _REDIRECT_URI


class OidcReachabilityAndSsrfTest(_EnvIsolatedTestCase):
    """#2945: SSRF blocking, userinfo/backslash rejection, and secret-free errors."""

    def setUp(self) -> None:
        super().setUp()
        self.prov = oidc.Provider(
            issuer=_ISSUER, client_id=_CLIENT_ID, client_secret=_CLIENT_SECRET
        )
        self.client = TestClient(
            app,
            base_url="https://console.example.edu",
            raise_server_exceptions=False,
        )

    def test_userinfo_and_backslash_rejected_unconditionally_without_leaking_secrets(
        self,
    ) -> None:
        secret_marker = "s3cr3tpass"
        user_marker = "opsuser"
        bad_urls = (
            "http://evil.example\\@127.0.0.1/authorize",
            "https://evil.example\\@127.0.0.1/authorize",
            "https://evil.example\\@idp.example.edu/authorize",
            "https://idp.example.edu\\authorize",
            "http://127.0.0.1:8080\\authorize",
            f"https://{user_marker}:{secret_marker}@idp.example.edu",
            f"https://{user_marker}:{secret_marker}@idp.example.edu/authorize",
            f"http://{user_marker}:{secret_marker}@127.0.0.1:8080/authorize",
            f"http://{user_marker}:{secret_marker}@idp.example.edu/authorize",
            f"https://{user_marker}@idp.example.edu/authorize",
            "https://@idp.example.edu/authorize",
            f"https://{user_marker}:{secret_marker}",
        )
        with mock.patch.object(
            oidc._OPENER,
            "open",
            side_effect=AssertionError("transport must not be called on bad URL"),
        ) as open_mock:
            for allow_loopback in (None, "1"):
                if allow_loopback is None:
                    os.environ.pop("SPINE_OIDC_ALLOW_HTTP_LOOPBACK", None)
                else:
                    os.environ["SPINE_OIDC_ALLOW_HTTP_LOOPBACK"] = allow_loopback
                for bad_url in bad_urls:
                    with self.subTest(allow_loopback=allow_loopback, url=bad_url):
                        with self.assertRaises(ValueError) as ctx:
                            oidc._assert_reachable(bad_url)
                        self.assertNotIn(secret_marker, str(ctx.exception))
                        self.assertNotIn(user_marker, str(ctx.exception))

                        with self.assertRaises(ValueError) as d_ctx:
                            oidc.discover(bad_url)
                        self.assertNotIsInstance(d_ctx.exception, oidc.IssuerMismatch)
                        self.assertNotIn(secret_marker, str(d_ctx.exception))
                        self.assertNotIn(user_marker, str(d_ctx.exception))

                        with self.assertRaises(ValueError) as a_ctx:
                            oidc.authorization_url(
                                {"authorization_endpoint": bad_url},
                                self.prov,
                                redirect_uri=_REDIRECT_URI,
                                state=_STATE,
                                nonce=_NONCE,
                            )
                        self.assertNotIn(secret_marker, str(a_ctx.exception))
                        self.assertNotIn(user_marker, str(a_ctx.exception))

                        with self.assertRaises(ValueError) as e_ctx:
                            oidc.exchange_code(
                                {"token_endpoint": bad_url},
                                self.prov,
                                code="fictional-code",
                                redirect_uri=_REDIRECT_URI,
                            )
                        self.assertNotIn(secret_marker, str(e_ctx.exception))
                        self.assertNotIn(user_marker, str(e_ctx.exception))

                        with self.assertRaises(ValueError) as j_ctx:
                            oidc.fetch_jwks({"jwks_uri": bad_url})
                        self.assertNotIn(secret_marker, str(j_ctx.exception))
                        self.assertNotIn(user_marker, str(j_ctx.exception))
            open_mock.assert_not_called()

    def test_non_global_ssrf_and_non_canonical_numeric_hosts_are_blocked(self) -> None:
        ssrf_urls = (
            # Cloud metadata & link-local
            "https://169.254.169.254/latest/meta-data/",
            "https://169.254.169.254/authorize",
            "https://169.254.0.1/authorize",
            # HTTPS loopback (blocked unconditionally even if HTTP loopback flag is set)
            "https://127.0.0.1/authorize",
            "https://127.0.0.1:8443/authorize",
            "https://127.0.0.2/authorize",
            "https://[::1]/authorize",
            "https://[::1]:8443/authorize",
            "https://localhost/authorize",
            "https://localhost:8443/authorize",
            # Local/internal/metadata/single-label hostnames, trailing dots, and empty labels
            "https://localhost./authorize",
            "https://sub.localhost/authorize",
            "https://sub.localhost./authorize",
            "https://ip6-localhost/authorize",
            "https://ip6-loopback/authorize",
            "https://localhost.localdomain/authorize",
            "https://metadata/authorize",
            "https://instance-data/authorize",
            "https://redis/authorize",
            "https://metadata.goog/authorize",
            "https://sub.metadata.goog/authorize",
            "https://metadata.google.internal/authorize",
            "https://db.internal/authorize",
            "https://printer.local/authorize",
            "https://router.home.arpa/authorize",
            "https://sub.router.home.arpa/authorize",
            "https://idp.example.edu./authorize",
            "https://idp..example.edu/authorize",
            "https://.idp.example.edu/authorize",
            "https://127.0.0.1./authorize",
            "https://169.254.169.254./authorize",
            # IPv4-mapped IPv6, 6to4, Teredo, NAT64, IPv6 site-local/private/link-local/reserved/multicast/zone
            "https://[fec0::1]/authorize",
            "https://[fec0:0:0:ffff::1]/authorize",
            "https://[feff::1]/authorize",
            "https://[::ffff:169.254.169.254]/authorize",
            "https://[::ffff:127.0.0.1]/authorize",
            "https://[::ffff:7f00:1]/authorize",
            "https://[::ffff:a9fe:a9fe]/authorize",
            "https://[::ffff:10.0.0.1]/authorize",
            "https://[::ffff:100.64.0.1]/authorize",
            "https://[2002:7f00:0001::1]/authorize",
            "https://[2002:a9fe:a9fe::1]/authorize",
            "https://[2001:0000:4136:e378:8000:63bf:3fff:fdd2]/authorize",
            "https://[64:ff9b::169.254.169.254]/authorize",
            "https://[64:ff9b::127.0.0.1]/authorize",
            "https://[::]/authorize",
            "https://[fe80::1]/authorize",
            "https://[fe80::1%25eth0]/authorize",
            "https://[::1%25lo0]/authorize",
            "https://[fc00::1]/authorize",
            "https://[fd12:3456:789a::1]/authorize",
            "https://[ff02::1]/authorize",
            "https://[::127.0.0.1]/authorize",
            "https://[::ffff:0:127.0.0.1]/authorize",
            # RFC 1918, CGNAT, unspecified, multicast, reserved, documentation
            "https://10.0.0.1/authorize",
            "https://172.16.0.1/authorize",
            "https://192.168.1.1/authorize",
            "https://100.64.0.1/authorize",
            "https://100.127.255.254/authorize",
            "https://0.0.0.0/authorize",
            "https://224.0.0.1/authorize",
            "https://240.0.0.1/authorize",
            "https://255.255.255.255/authorize",
            "https://192.0.2.1/authorize",
            "https://198.51.100.1/authorize",
            "https://203.0.113.1/authorize",
            # Non-canonical numeric IPv4 literals (octal, hex, shorthand, decimal integer)
            "https://0177.0.0.1/authorize",
            f"https://0{int(ipaddress.IPv4Address('127.0.0.1')):o}/authorize",
            "https://127.000.000.001/authorize",
            "https://0x7f.0.0.1/authorize",
            "https://0x7f.0x00.0x00.0x01/authorize",
            "https://0x7f000001/authorize",
            "https://127.1/authorize",
            "https://169.254.43518/authorize",
            f"https://{int(ipaddress.IPv4Address('127.0.0.1'))}/authorize",
            f"https://{int(ipaddress.IPv4Address('169.254.169.254'))}/authorize",
            "https://0/authorize",
            "https://0o177.0.0.1/authorize",
            # IDNA Unicode homoglyph & fullwidth-punctuation bypasses
            "https://127\u30020\u30020\u30021/authorize",
            "https://169\uff0e254\uff0e169\uff0e254/authorize",
            "https://\u24db\u24de\u24d2\u24d0\u24db\u24d7\u24de\u24e2\u24e3/authorize",
            "https://localhost\u3002/authorize",
            "https://localhost\u200b/authorize",
            "https://evil\uff20127.0.0.1/authorize",
            "https://127.0.0.1\uff0f/authorize",
            "https://evil\uff3c127.0.0.1/authorize",
            # Whitespace & invalid/non-canonical port tricks
            " https://idp.example.edu/authorize",
            "https://idp.example.edu/authorize ",
            "https://idp.example.edu /authorize",
            "https://idp.example.edu:/authorize",
            "https://idp.example.edu:0/authorize",
            "https://idp.example.edu:0443/authorize",
            "https://idp.example.edu:00443/authorize",
            "https://idp.example.edu:65536/authorize",
            "https://[2606:2800:220:1:248:1893:25c8:1946]:/authorize",
            "https://[2606:2800:220:1:248:1893:25c8:1946]:0443/authorize",
        )
        for allow_loopback in (None, "1"):
            if allow_loopback is None:
                os.environ.pop("SPINE_OIDC_ALLOW_HTTP_LOOPBACK", None)
            else:
                os.environ["SPINE_OIDC_ALLOW_HTTP_LOOPBACK"] = allow_loopback
            for url in ssrf_urls:
                with self.subTest(allow_loopback=allow_loopback, url=url):
                    with self.assertRaises(ValueError):
                        oidc._assert_reachable(url)

    def test_valid_public_https_and_gated_http_loopback_controls_are_accepted(
        self,
    ) -> None:
        os.environ.pop("SPINE_OIDC_ALLOW_HTTP_LOOPBACK", None)
        for url in (
            "https://idp.example.edu/authorize",
            "https://idp.example.edu:443/authorize",
            "https://idp.example.edu:8443/authorize",
            "https://123.example.edu/authorize",
            "https://93.184.216.34/authorize",
            "https://[2606:2800:220:1:248:1893:25c8:1946]/authorize",
            "https://[2606:2800:220:1:248:1893:25c8:1946]:443/authorize",
        ):
            with self.subTest(public_https=url):
                oidc._assert_reachable(url)

        os.environ["SPINE_OIDC_ALLOW_HTTP_LOOPBACK"] = "1"
        for url in (
            "http://127.0.0.1/authorize",
            "http://127.0.0.1:8080/authorize",
            "http://[::1]/authorize",
            "http://[::1]:8080/authorize",
            "http://localhost/authorize",
            "http://localhost:8080/authorize",
        ):
            with self.subTest(http_loopback=url):
                oidc._assert_reachable(url)

        # Non-canonical loopback spellings stay refused even with HTTP loopback enabled.
        for bad_loopback in (
            "http://127.0.0.1.:8080/authorize",
            "http://localhost.:8080/authorize",
            "http://0177.0.0.1:8080/authorize",
            "http://0x7f000001:8080/authorize",
            "http://127.1:8080/authorize",
            f"http://{int(ipaddress.IPv4Address('127.0.0.1'))}:8080/authorize",
            "http://[::ffff:127.0.0.1]:8080/authorize",
            "http://127.0.0.1:/authorize",
            "http://127.0.0.1:0/authorize",
            "http://127.0.0.1:08080/authorize",
            "http://[::1]:/authorize",
            "http://[::1]:08080/authorize",
        ):
            with self.subTest(bad_http_loopback=bad_loopback):
                with self.assertRaises(ValueError):
                    oidc._assert_reachable(bad_loopback)

    def test_discover_rejects_dot_segments_percent_encoded_dots_and_double_slashes(
        self,
    ) -> None:
        bad_issuers = (
            "https://idp.example.edu/..",
            "https://idp.example.edu/.",
            "https://idp.example.edu/tenant/..",
            "https://idp.example.edu/tenant/../other",
            "https://idp.example.edu/tenant/./other",
            "https://idp.example.edu/tenant/.",
            "https://idp.example.edu/%2e",
            "https://idp.example.edu/%2E",
            "https://idp.example.edu/%2e%2e",
            "https://idp.example.edu/%2E%2E",
            "https://idp.example.edu/.%2e",
            "https://idp.example.edu/%2e.",
            "https://idp.example.edu/tenant/%2e%2e/other",
            "https://idp.example.edu/tenant/%2E%2E",
            "https://idp.example.edu/tenant/%2e%2e%2fother",
            "https://idp.example.edu/tenant%2fother",
            "https://idp.example.edu/tenant%5cother",
            "https://idp.example.edu/realms/%252e%252e/admin",
            "https://idp.example.edu/realms/%252E%252E/admin",
            "https://idp.example.edu/realms/%252e/admin",
            "https://idp.example.edu/realms/%252f/admin",
            "https://idp.example.edu/realms/%252F/admin",
            "https://idp.example.edu/realms/%255c/admin",
            "https://idp.example.edu/realms/%255C/admin",
            "https://idp.example.edu/realms/%25252e%25252e/admin",
            "https://idp.example.edu/realms/%" + "25" * 10 + "2e",
            "https://idp.example.edu//",
            "https://idp.example.edu///",
            "https://idp.example.edu/tenant//meridian",
            "https://idp.example.edu/tenant/meridian//",
        )
        with mock.patch.object(
            oidc._OPENER,
            "open",
            side_effect=AssertionError("transport must not be called on traversal issuer"),
        ) as open_mock:
            for bad_issuer in bad_issuers:
                with self.subTest(issuer=bad_issuer):
                    with self.assertRaises(ValueError) as ctx:
                        oidc.discover(bad_issuer)
                    self.assertNotIsInstance(ctx.exception, oidc.IssuerMismatch)
            open_mock.assert_not_called()

        # Positive controls: clean paths with at most one trailing slash still succeed.
        for valid_issuer in (
            "https://idp.example.edu",
            "https://idp.example.edu/",
            "https://idp.example.edu/tenant/meridian",
            "https://idp.example.edu/tenant/meridian/",
            "https://idp.example.edu/v1.0/tenant.a..b",
            "https://idp.example.edu/tenant/meridian%20campus",
        ):
            with self.subTest(valid_issuer=valid_issuer):
                transport = _InProcessProviderTransport(valid_issuer)
                with mock.patch.object(oidc._OPENER, "open", side_effect=transport.open):
                    doc = oidc.discover(valid_issuer)
                self.assertEqual(doc["issuer"], valid_issuer)
                expected_base = (
                    valid_issuer[:-1] if valid_issuer.endswith("/") else valid_issuer
                )
                self.assertEqual(
                    transport.requested_urls,
                    [f"{expected_base}/.well-known/openid-configuration"],
                )

    def test_oidc_start_blocks_ssrf_userinfo_and_traversal_in_issuer_and_discovery_endpoints(
        self,
    ) -> None:
        # 1. Hostile configured issuer -> 503 before any HTTP or DB call, no secret leak.
        with (
            mock.patch.object(
                oidc._OPENER,
                "open",
                side_effect=AssertionError("transport must not be called"),
            ) as open_mock,
            mock.patch.object(
                session,
                "_conn",
                side_effect=AssertionError("DB must not open on oidc_start"),
            ) as conn_mock,
        ):
            for bad_issuer in (
                "https://169.254.169.254/latest/meta-data",
                "https://opsuser:s3cr3tpass@idp.example.edu",
                "http://evil.example\\@127.0.0.1",
                "https://idp.example.edu/tenant/../admin",
                "https://idp.example.edu//",
            ):
                with self.subTest(bad_issuer=bad_issuer):
                    os.environ["SPINE_OIDC_ISSUER"] = bad_issuer
                    with self.assertLogs(session._LOG, level="ERROR") as logs:
                        resp = self.client.get(
                            "/api/console/session/oidc/start", follow_redirects=False
                        )
                    self.assertEqual(resp.status_code, 503, resp.text)
                    self.assertEqual(
                        resp.json(), {"detail": session._idp_unreachable().detail}
                    )
                    self.assertNotIn(session.OIDC_FLOW_COOKIE, resp.cookies)
                    self.assertNotIn("s3cr3tpass", resp.text)
                    for rec in logs.records:
                        self.assertNotIn("s3cr3tpass", rec.getMessage())
                        if rec.exc_info and rec.exc_info[1]:
                            self.assertNotIn("s3cr3tpass", str(rec.exc_info[1]))
            open_mock.assert_not_called()
            conn_mock.assert_not_called()

        # 2. Clean issuer returning a discovery doc pointing an endpoint at an SSRF target -> 503.
        os.environ["SPINE_OIDC_ISSUER"] = _ISSUER
        transport = _InProcessProviderTransport(_ISSUER)
        hostile_targets = (
            ("authorization_endpoint", "https://169.254.169.254/authorize"),
            ("authorization_endpoint", "http://evil.example\\@127.0.0.1/authorize"),
            ("token_endpoint", "https://[::ffff:169.254.169.254]/token"),
            ("jwks_uri", "https://0177.0.0.1/jwks"),
            ("jwks_uri", "https://opsuser:s3cr3tpass@idp.example.edu/jwks"),
        )
        with (
            mock.patch.object(oidc._OPENER, "open", side_effect=transport.open),
            mock.patch.object(
                session,
                "_conn",
                side_effect=AssertionError("DB must not open on oidc_start"),
            ) as conn_mock,
        ):
            for field, target in hostile_targets:
                with self.subTest(field=field, target=target):
                    doc = {
                        "issuer": _ISSUER,
                        "authorization_endpoint": f"{_ISSUER}/authorize",
                        "token_endpoint": f"{_ISSUER}/token",
                        "jwks_uri": f"{_ISSUER}/jwks",
                    }
                    doc[field] = target
                    transport.discovery_override = doc
                    with self.assertLogs(session._LOG, level="ERROR") as logs:
                        resp = self.client.get(
                            "/api/console/session/oidc/start", follow_redirects=False
                        )
                    self.assertEqual(resp.status_code, 503, resp.text)
                    self.assertEqual(
                        resp.json(), {"detail": session._idp_unreachable().detail}
                    )
                    self.assertNotIn(session.OIDC_FLOW_COOKIE, resp.cookies)
                    for rec in logs.records:
                        self.assertNotIn("s3cr3tpass", rec.getMessage())
                        if rec.exc_info and rec.exc_info[1]:
                            self.assertNotIn("s3cr3tpass", str(rec.exc_info[1]))
            conn_mock.assert_not_called()
            self.assertTrue(all(ans.closed for ans in transport.answers))


class OidcIdTokenClaimAndNonceHardeningTest(_EnvIsolatedTestCase):
    """#2947: `exp > iat`, `auth_time`/`nbf` bounds, single-`aud` `azp: null`, and `nonce`/`ct_eq`."""

    def setUp(self) -> None:
        super().setUp()
        self.prov = oidc.Provider(
            issuer=_ISSUER, client_id=_CLIENT_ID, client_secret=_CLIENT_SECRET
        )
        self.key = {
            "kty": "RSA",
            "kid": _KID,
            "n": _int_b64u(_N),
            "e": _int_b64u(_E),
        }
        self.client = TestClient(
            app,
            base_url="https://console.example.edu",
            raise_server_exceptions=False,
        )

    def _assert_signed_and_validate(self, token: str, *, nonce: object = _NONCE) -> str | None:
        hdr_b64, pay_b64, sig_b64 = token.split(".")
        raw_sig = base64.urlsafe_b64decode(sig_b64 + "=" * (-len(sig_b64) % 4))
        self.assertTrue(
            oidc._rs256_ok(f"{hdr_b64}.{pay_b64}".encode("ascii"), raw_sig, self.key),
            "refusal fixture must carry a genuine RS256 signature",
        )
        return oidc.validate_id_token(
            token, prov=self.prov, keys=[self.key], nonce=nonce, now=_FIXED_NOW
        )

    def test_exp_must_be_strictly_greater_than_iat(self) -> None:
        # exp == iat and exp < iat (even within clock skew) must be refused.
        for label, iat, exp in (
            ("equal_now", _FIXED_NOW, _FIXED_NOW),
            ("equal_past_within_skew", _FIXED_NOW - 30, _FIXED_NOW - 30),
            ("exp_before_iat_within_skew", _FIXED_NOW, _FIXED_NOW - 10),
            ("exp_before_iat_in_skew_future", _FIXED_NOW + 30, _FIXED_NOW + 20),
            ("exp_before_iat_float", _FIXED_NOW + 0.5, _FIXED_NOW + 0.25),
        ):
            with self.subTest(case=label):
                tok = _mint_claims_token(_base_claims(iat=iat, exp=exp))
                self.assertIsNone(self._assert_signed_and_validate(tok))

        # Positive controls: exp > iat (including within 60s expiry skew window).
        for label, iat, exp in (
            ("just_after_iat", _FIXED_NOW, _FIXED_NOW + 0.25),
            ("expired_within_skew_issued_earlier", _FIXED_NOW - 300, _FIXED_NOW - 60),
        ):
            with self.subTest(control=label):
                tok = _mint_claims_token(_base_claims(iat=iat, exp=exp))
                self.assertEqual(self._assert_signed_and_validate(tok), _SUBJECT)

    def test_auth_time_and_nbf_enforce_epoch_and_skew_bounds(self) -> None:
        bad_auth_times = {
            "negative_int": -1,
            "negative_float": -0.001,
            "huge_negative_int": -(10**400),
            "past_skew_float": _FIXED_NOW + oidc.CLOCK_SKEW_SECONDS + 0.25,
            "past_skew_int": _FIXED_NOW + oidc.CLOCK_SKEW_SECONDS + 1,
            "far_future": _FIXED_NOW + 365 * 86400,
            "huge_future_int": 10**400,
        }
        for label, bad_val in bad_auth_times.items():
            with self.subTest(claim="auth_time", case=label):
                tok = _mint_claims_token(_base_claims(auth_time=bad_val))
                self.assertIsNone(self._assert_signed_and_validate(tok))

        bad_nbfs = {
            "negative_int": -1,
            "negative_float": -0.001,
            "huge_negative_int": -(10**400),
            "past_skew_float": _FIXED_NOW + oidc.CLOCK_SKEW_SECONDS + 0.25,
            "past_skew_int": _FIXED_NOW + oidc.CLOCK_SKEW_SECONDS + 1,
            "far_future": _FIXED_NOW + 365 * 86400,
            "huge_future_int": 10**400,
            "nbf_equals_exp": _FIXED_NOW + 30,
        }
        for label, bad_val in bad_nbfs.items():
            with self.subTest(claim="nbf", case=label):
                extra = {"nbf": bad_val}
                if label == "nbf_equals_exp":
                    extra["exp"] = bad_val
                tok = _mint_claims_token(_base_claims(**extra))
                self.assertIsNone(self._assert_signed_and_validate(tok))

        # Positive controls: valid auth_time and nbf across [0, now + CLOCK_SKEW_SECONDS].
        for label, extra in (
            ("epoch_zero", {"auth_time": 0, "nbf": 0}),
            ("past", {"auth_time": _FIXED_NOW - 300, "nbf": _FIXED_NOW - 10}),
            (
                "exact_skew_ceiling",
                {
                    "auth_time": _FIXED_NOW + oidc.CLOCK_SKEW_SECONDS,
                    "nbf": _FIXED_NOW + oidc.CLOCK_SKEW_SECONDS,
                },
            ),
        ):
            with self.subTest(control=label):
                tok = _mint_claims_token(_base_claims(**extra))
                self.assertEqual(self._assert_signed_and_validate(tok), _SUBJECT)

    def test_single_aud_explicit_null_or_non_string_azp_is_refused(self) -> None:
        for aud_shape in (_CLIENT_ID, [_CLIENT_ID]):
            for bad_azp in (None, "", 123, True, False, [], {}, "foreign-client"):
                with self.subTest(aud=aud_shape, azp=repr(bad_azp)):
                    tok = _mint_claims_token(_base_claims(aud=aud_shape, azp=bad_azp))
                    self.assertIsNone(self._assert_signed_and_validate(tok))

        # Positive controls: single-aud with azp omitted or matching client_id.
        self.assertEqual(
            self._assert_signed_and_validate(_mint_claims_token(_base_claims(aud=_CLIENT_ID))),
            _SUBJECT,
        )
        self.assertEqual(
            self._assert_signed_and_validate(
                _mint_claims_token(_base_claims(aud=_CLIENT_ID, azp=_CLIENT_ID))
            ),
            _SUBJECT,
        )

    def test_empty_or_non_string_nonce_and_ct_eq_never_accept_or_raise(self) -> None:
        # Empty, whitespace-only, and invisible nonces refused even when token matches.
        for blank_nonce in ("", "   ", "\t\n", "\u200b", "\ufeff"):
            with self.subTest(blank_nonce=repr(blank_nonce)):
                blank_tok = _mint_claims_token(_base_claims(nonce=blank_nonce))
                self.assertIsNone(
                    self._assert_signed_and_validate(blank_tok, nonce=blank_nonce)
                )
                self.assertIsNone(
                    self._assert_signed_and_validate(blank_tok, nonce=_NONCE)
                )

        valid_tok = _mint_claims_token(_base_claims())
        for bad_expected_nonce in (
            "",
            None,
            123,
            True,
            False,
            b"fictional-2947-nonce",
            [_NONCE],
            {"nonce": _NONCE},
            _StrSubclass(_NONCE),
        ):
            with self.subTest(expected_nonce=repr(bad_expected_nonce)):
                self.assertIsNone(
                    self._assert_signed_and_validate(valid_tok, nonce=bad_expected_nonce)
                )

        # Defense-in-depth: str subclass in token's nonce claim is refused.
        header = {"alg": "RS256", "typ": "JWT", "kid": _KID}
        with mock.patch.object(
            oidc,
            "_loads_strict_json",
            side_effect=[header, _base_claims(nonce=_StrSubclass(_NONCE))],
        ):
            self.assertIsNone(
                oidc.validate_id_token(
                    valid_tok,
                    prov=self.prov,
                    keys=[self.key],
                    nonce=_NONCE,
                    now=_FIXED_NOW,
                )
            )

        # ct_eq handles non-str arguments safely without raising AttributeError/TypeError.
        for bad_val in (None, 0, 123, True, b"abc", ["abc"], {"a": "b"}):
            with self.subTest(ct_eq_bad=repr(bad_val)):
                self.assertFalse(oidc.ct_eq(bad_val, "abc"))
                self.assertFalse(oidc.ct_eq("abc", bad_val))
                self.assertFalse(oidc.ct_eq(bad_val, bad_val))
        self.assertTrue(oidc.ct_eq("abc", "abc"))
        self.assertTrue(oidc.ct_eq("", ""))
        self.assertFalse(oidc.ct_eq("abc", "abd"))

    def test_oidc_callback_refuses_bad_exp_iat_auth_time_nbf_and_null_azp_before_db(
        self,
    ) -> None:
        transport = _InProcessProviderTransport(_ISSUER)
        flow_cookie = session._mint_flow(_STATE, _NONCE, now=_FIXED_NOW)
        bad_tokens = {
            "exp_equals_iat": _mint_claims_token(_base_claims(iat=_FIXED_NOW, exp=_FIXED_NOW)),
            "exp_before_iat": _mint_claims_token(
                _base_claims(iat=_FIXED_NOW, exp=_FIXED_NOW - 10)
            ),
            "negative_auth_time": _mint_claims_token(_base_claims(auth_time=-1)),
            "future_auth_time": _mint_claims_token(
                _base_claims(auth_time=_FIXED_NOW + 3600)
            ),
            "future_nbf": _mint_claims_token(_base_claims(nbf=_FIXED_NOW + 3600)),
            "single_aud_null_azp": _mint_claims_token(
                _base_claims(aud=_CLIENT_ID, azp=None)
            ),
        }
        with (
            mock.patch.object(oidc._OPENER, "open", side_effect=transport.open),
            mock.patch.object(session.time, "time", return_value=_FIXED_NOW),
            mock.patch.object(oidc.time, "time", return_value=_FIXED_NOW),
            mock.patch.object(
                session,
                "_conn",
                side_effect=AssertionError("DB must not open on invalid ID token"),
            ) as conn_mock,
        ):
            for case, tok in bad_tokens.items():
                with self.subTest(case=case):
                    transport.default_id_token = tok
                    with self.assertLogs(session._LOG, level="WARNING"):
                        resp = self.client.get(
                            f"/api/console/session/oidc/callback?code=fictional-code&state={_STATE}",
                            headers={
                                "cookie": f"{session.OIDC_FLOW_COOKIE}={flow_cookie}"
                            },
                            follow_redirects=False,
                        )
                    self.assertEqual(resp.status_code, 401, resp.text)
                    self.assertEqual(
                        resp.json(), {"detail": session._oidc_refused().detail}
                    )
                    self.assertNotIn(session.SESSION_COOKIE, resp.cookies)
            conn_mock.assert_not_called()
            self.assertTrue(all(ans.closed for ans in transport.answers))


if __name__ == "__main__":
    unittest.main()
