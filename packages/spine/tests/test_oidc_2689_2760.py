"""Red-first regression witness for #2689 and #2760 in `packages/spine/api/oidc.py`.

Covers both issues end to end through public FastAPI HTTP routes (`TestClient(app)`
with `session._conn` and `oidc._OPENER.open` poisoned, zero DB, zero sockets) and
direct `oidc.*` entry points:

- `#2689` (P1 — Auth Panel B2 fail-closed `SPINE_OIDC_REQUIRED` latch):
  - `oidc.required()` returns `False` ONLY for unset, exact empty `""`, or
    explicit canonical ASCII falsy literals (`"0"`, `"false"`, `"no"`, `"off"`,
    case-insensitive, optional ASCII space padding).
  - Returns `True` (fail closed) on every truthy, unrecognized/mistyped,
    whitespace-only, control-char, or invisible-char-contaminated value.
  - Drives `POST /api/console/session/login`, `GET /api/console/session/oidc/start`,
    and `GET /api/console/session/oidc/callback` via `TestClient(app)` to prove
    HTTP `503` `_OIDC_MISCONFIGURED` with zero DB calls and zero session cookies.
- `#2760` (P2 — OIDC token & discovery hardening):
  - Mandatory finite non-bool numeric `iat` in `[0, now + CLOCK_SKEW_SECONDS]`
    (OIDC Core §2 / §3.1.3.7 cl. 10), including huge-int safety (no `OverflowError`)
    and finite non-bool numeric checks on optional `nbf`/`auth_time`.
  - Strict non-empty exact-`str` UTF-8 elements in `aud` (scalar or list, RFC 7519
    §4.1.3 / OIDC Core §2), refusing mixed-type lists, empty strings, `str`
    subclasses, and lone surrogates even when `azp` matches `client_id`.
  - `oidc.discover(issuer)` refuses `?query` and `#fragment` (including trailing
    empty `?` or `#`, OIDC Discovery 1.0 §3 / §4.3) before any HTTP request or
    `/.well-known/openid-configuration` URL construction.

Fictional data only (`idp.example.edu`, `console.example.edu`, fixed clocks).
"""
from __future__ import annotations

import base64
import io
import json
import os
import unittest
import urllib.parse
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
_CLIENT_SECRET = "fictional-oidc-2689-2760-secret"
_SESSION_SECRET = "fictional-session-secret-2689-2760"
_REDIRECT_URI = "https://console.example.edu/api/console/session/oidc/callback"
_SUBJECT = "meridian|00000000-fictional-subject-2760"
_KID = "fictional-2760-key-1"
_NONCE = "fictional-2760-nonce"
_STATE = "fictional-2760-state"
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
    """Exact-`str` discriminator subclass for defense-in-depth `aud`/`azp` checks."""


def _mint_raw_token(header_json: str, payload_json: str) -> str:
    """Sign exact UTF-8 JSON text for header and payload with the test RSA key."""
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
        self.requested_urls: list[str] = []
        self.answers: list[_FakeHttpAnswer] = []

    def open(self, req, timeout=None) -> _FakeHttpAnswer:
        self.requested_urls.append(req.full_url)
        base = self.issuer.rstrip("/")
        if req.full_url == f"{base}/.well-known/openid-configuration":
            body = json.dumps(
                {
                    "issuer": self.issuer,
                    "authorization_endpoint": f"{base}/authorize",
                    "token_endpoint": f"{base}/token",
                    "jwks_uri": f"{base}/jwks",
                    "token_endpoint_auth_methods_supported": ["client_secret_basic"],
                }
            ).encode("utf-8")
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


class OidcRequiredFailClosedTest(_EnvIsolatedTestCase):
    """#2689: Auth Panel B2 `SPINE_OIDC_REQUIRED` latch fails CLOSED on unrecognized values."""

    def setUp(self) -> None:
        super().setUp()
        self.client = TestClient(
            app,
            base_url="https://console.example.edu",
            raise_server_exceptions=False,
        )

    def test_unset_empty_and_canonical_falsy_values_return_false(self) -> None:
        self.assertFalse(oidc.required())
        for falsy in (
            "",
            "0",
            "false",
            "FALSE",
            "False",
            "no",
            "NO",
            "off",
            "OFF",
            " 0 ",
            " false ",
            "  no  ",
            " off ",
        ):
            with self.subTest(falsy=repr(falsy)):
                os.environ["SPINE_OIDC_REQUIRED"] = falsy
                self.assertFalse(oidc.required())

    def test_truthy_typos_whitespace_controls_and_invisibles_fail_closed_true(
        self,
    ) -> None:
        fail_closed_values = (
            # Canonical truthy
            "1",
            "true",
            "TRUE",
            " True ",
            "yes",
            "YES",
            "on",
            "ON",
            # Unrecognized / typos
            "enabled",
            "required",
            "t",
            "y",
            "truee",
            "maybe",
            "2",
            "falsee",
            "off1",
            # Whitespace-only
            " ",
            "   ",
            "\t",
            "\r\n",
            "\n",
            "\u00a0",
            "\u3000",
            # Invisible-only
            "\u200b",
            "\u200d",
            "\ufeff",
            " \u200b ",
            # Control / invisible-contaminated truthy & falsy values
            "true\u200b",
            "0\u200b",
            "false\u200b",
            "\ufefffalse",
            "\ufeff0",
            "false\u200d",
            "false\r\n",
            "false\n",
            "0\r\n",
            "0\t",
            "no\x1f",
            "off\x7f",
            "false\u00a0",
            "\u3000false",
            "\u202efalse",
        )
        for val in fail_closed_values:
            with self.subTest(value=repr(val)):
                os.environ["SPINE_OIDC_REQUIRED"] = val
                self.assertTrue(
                    oidc.required(),
                    f"SPINE_OIDC_REQUIRED={val!r} failed OPEN instead of CLOSED",
                )

        # Defense-in-depth for NUL (cannot be set in POSIX os.environ directly).
        with mock.patch.object(
            oidc.os, "environ", {"SPINE_OIDC_REQUIRED": "false\x00"}
        ):
            self.assertTrue(oidc.required())

    def test_login_and_oidc_routes_fail_closed_503_before_db_on_unrecognized_values(
        self,
    ) -> None:
        # Partial OIDC config (client secret lost) — the exact B2 fallback hazard.
        os.environ["SPINE_OIDC_ISSUER"] = _ISSUER
        os.environ["SPINE_OIDC_CLIENT_ID"] = _CLIENT_ID

        unrecognized_values = (
            "enabled",
            "required",
            "t",
            "y",
            "truee",
            "maybe",
            "   ",
            "\t\n",
            "\u200b",
            "true\u200b",
            "0\u200b",
            "false\u200b",
            "false\r\n",
            "\ufeff0",
            "false\u00a0",
        )
        with (
            mock.patch.object(
                session,
                "_conn",
                side_effect=AssertionError("DB must not open when latch fails closed"),
            ) as conn_mock,
            mock.patch.object(
                oidc,
                "discover",
                side_effect=AssertionError("discover must not run on partial config"),
            ) as discover_mock,
        ):
            for val in unrecognized_values:
                with self.subTest(value=repr(val)):
                    os.environ["SPINE_OIDC_REQUIRED"] = val
                    login_resp = self.client.post(
                        "/api/console/session/login",
                        json={"handle": "dean-rivera", "password": "meridian-sandbox"},
                    )
                    self.assertEqual(login_resp.status_code, 503, login_resp.text)
                    self.assertEqual(
                        login_resp.json(),
                        {"detail": session._oidc_misconfigured().detail},
                    )
                    self.assertNotIn(session.SESSION_COOKIE, login_resp.cookies)

                    start_resp = self.client.get(
                        "/api/console/session/oidc/start", follow_redirects=False
                    )
                    self.assertEqual(start_resp.status_code, 503, start_resp.text)
                    self.assertEqual(
                        start_resp.json(),
                        {"detail": session._oidc_misconfigured().detail},
                    )

                    cb_resp = self.client.get(
                        "/api/console/session/oidc/callback?code=x&state=y",
                        follow_redirects=False,
                    )
                    self.assertEqual(cb_resp.status_code, 503, cb_resp.text)
                    self.assertEqual(
                        cb_resp.json(),
                        {"detail": session._oidc_misconfigured().detail},
                    )

            # Positive control: explicit canonical falsy values keep latch OFF
            # (oidc/start answers _NO_IDP rather than _OIDC_MISCONFIGURED).
            for falsy in ("", "0", "false", "no", "off"):
                with self.subTest(falsy_control=repr(falsy)):
                    os.environ["SPINE_OIDC_REQUIRED"] = falsy
                    start_resp = self.client.get(
                        "/api/console/session/oidc/start", follow_redirects=False
                    )
                    self.assertEqual(start_resp.status_code, 503, start_resp.text)
                    self.assertEqual(
                        start_resp.json(),
                        {"detail": session._no_idp().detail},
                    )

            # Configured IdP + unrecognized latch still retires password with 410.
            os.environ["SPINE_OIDC_CLIENT_SECRET"] = _CLIENT_SECRET
            os.environ["SPINE_OIDC_REQUIRED"] = "enabled"
            retired_resp = self.client.post(
                "/api/console/session/login",
                json={"handle": "dean-rivera", "password": "meridian-sandbox"},
            )
            self.assertEqual(retired_resp.status_code, 410, retired_resp.text)
            self.assertEqual(
                retired_resp.json(),
                {"detail": session._password_retired().detail},
            )

            conn_mock.assert_not_called()
            discover_mock.assert_not_called()


class OidcIatValidationTest(_EnvIsolatedTestCase):
    """#2760: Mandatory finite non-bool numeric `iat` in `[0, now + CLOCK_SKEW_SECONDS]`."""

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

    def _assert_signed_and_validate(self, token: str) -> str | None:
        hdr_b64, pay_b64, sig_b64 = token.split(".")
        raw_sig = base64.urlsafe_b64decode(sig_b64 + "=" * (-len(sig_b64) % 4))
        self.assertTrue(
            oidc._rs256_ok(f"{hdr_b64}.{pay_b64}".encode("ascii"), raw_sig, self.key),
            "refusal fixture must carry a genuine RS256 signature",
        )
        return oidc.validate_id_token(
            token, prov=self.prov, keys=[self.key], nonce=_NONCE, now=_FIXED_NOW
        )

    def test_valid_iat_values_and_skew_boundaries_are_accepted(self) -> None:
        valid_iats = (
            ("epoch_zero", 0),
            ("past", _FIXED_NOW - 300),
            ("now", _FIXED_NOW),
            ("now_float", _FIXED_NOW + 0.5),
            ("exact_skew_ceiling", _FIXED_NOW + oidc.CLOCK_SKEW_SECONDS),
            ("float_within_skew", _FIXED_NOW + oidc.CLOCK_SKEW_SECONDS - 0.25),
        )
        for label, iat in valid_iats:
            with self.subTest(case=label, iat=iat):
                tok = _mint_claims_token(_base_claims(iat=iat))
                self.assertEqual(self._assert_signed_and_validate(tok), _SUBJECT)

    def test_missing_malformed_negative_and_future_iat_are_refused(self) -> None:
        # Missing iat
        no_iat = _base_claims()
        del no_iat["iat"]
        self.assertIsNone(self._assert_signed_and_validate(_mint_claims_token(no_iat)))

        # Malformed types and out-of-range numeric values
        bad_iats = {
            "null": None,
            "string": str(_FIXED_NOW),
            "bool_true": True,
            "bool_false": False,
            "list": [_FIXED_NOW],
            "dict": {"t": _FIXED_NOW},
            "negative_int": -1,
            "negative_float": -0.001,
            "huge_negative_int": -(10**400),
            "just_past_skew_float": _FIXED_NOW + oidc.CLOCK_SKEW_SECONDS + 0.25,
            "just_past_skew_int": _FIXED_NOW + oidc.CLOCK_SKEW_SECONDS + 1,
            "far_future_one_year": _FIXED_NOW + 365 * 86400,
            "huge_future_int": 10**400,
        }
        for label, bad_iat in bad_iats.items():
            with self.subTest(case=label):
                tok = _mint_claims_token(_base_claims(iat=bad_iat))
                self.assertIsNone(self._assert_signed_and_validate(tok))

        # Non-finite JSON literals in `iat`
        for literal in ("NaN", "Infinity", "-Infinity", "1e309", "-1e309"):
            with self.subTest(raw_literal=literal):
                raw_payload = (
                    f'{{"iss":"{_ISSUER}","aud":"{_CLIENT_ID}","sub":"{_SUBJECT}",'
                    f'"nonce":"{_NONCE}","exp":{_FUTURE_EXP},"iat":{literal}}}'
                )
                tok = _mint_raw_token(_valid_header_json(), raw_payload)
                self.assertIsNone(self._assert_signed_and_validate(tok))

    def test_defense_in_depth_non_finite_and_bool_time_claims_bypassing_json(
        self,
    ) -> None:
        valid_tok = _mint_claims_token(_base_claims())
        header = {"alg": "RS256", "typ": "JWT", "kid": _KID}

        for claim in ("iat", "exp", "nbf", "auth_time"):
            for bad_val in (float("nan"), float("inf"), float("-inf"), True, False, "1700000000", None):
                with self.subTest(claim=claim, value=repr(bad_val)):
                    claims = _base_claims()
                    claims[claim] = bad_val
                    with mock.patch.object(
                        oidc, "_loads_strict_json", side_effect=[header, claims]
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

        # Positive control: valid finite numeric nbf and auth_time are accepted.
        valid_with_optional = _mint_claims_token(
            _base_claims(nbf=_FIXED_NOW - 10, auth_time=_FIXED_NOW - 5)
        )
        self.assertEqual(self._assert_signed_and_validate(valid_with_optional), _SUBJECT)


class OidcAudStrictElementTest(_EnvIsolatedTestCase):
    """#2760: Strict non-empty exact-`str` UTF-8 elements in `aud` (scalar or list)."""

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

    def _assert_signed_and_validate(self, token: str) -> str | None:
        hdr_b64, pay_b64, sig_b64 = token.split(".")
        raw_sig = base64.urlsafe_b64decode(sig_b64 + "=" * (-len(sig_b64) % 4))
        self.assertTrue(
            oidc._rs256_ok(f"{hdr_b64}.{pay_b64}".encode("ascii"), raw_sig, self.key),
            "refusal fixture must carry a genuine RS256 signature",
        )
        return oidc.validate_id_token(
            token, prov=self.prov, keys=[self.key], nonce=_NONCE, now=_FIXED_NOW
        )

    def test_valid_scalar_and_string_list_audiences_are_accepted(self) -> None:
        cases = (
            ("scalar", _base_claims(aud=_CLIENT_ID)),
            ("single_list", _base_claims(aud=[_CLIENT_ID])),
            (
                "multi_list_with_azp",
                _base_claims(aud=[_CLIENT_ID, "peer-fictional-client"], azp=_CLIENT_ID),
            ),
        )
        for label, claims in cases:
            with self.subTest(case=label):
                tok = _mint_claims_token(claims)
                self.assertEqual(self._assert_signed_and_validate(tok), _SUBJECT)

    def test_mixed_type_or_empty_aud_elements_are_refused_even_with_valid_azp(
        self,
    ) -> None:
        bad_auds = {
            "empty_scalar": "",
            "empty_list": [],
            "trailing_int": [_CLIENT_ID, 123],
            "leading_int": [123, _CLIENT_ID],
            "trailing_null": [_CLIENT_ID, None],
            "trailing_bool": [_CLIENT_ID, True],
            "trailing_dict": [_CLIENT_ID, {"nested": True}],
            "trailing_list": [_CLIENT_ID, ["nested"]],
            "trailing_empty_str": [_CLIENT_ID, ""],
            "leading_empty_str": ["", _CLIENT_ID],
        }
        for label, bad_aud in bad_auds.items():
            with self.subTest(case=label):
                tok = _mint_claims_token(_base_claims(aud=bad_aud, azp=_CLIENT_ID))
                self.assertIsNone(self._assert_signed_and_validate(tok))

        # Lone surrogate inside `aud` list element via raw JSON escape.
        raw_payload = (
            f'{{"iss":"{_ISSUER}","aud":["{_CLIENT_ID}","other\\ud800"],'
            f'"azp":"{_CLIENT_ID}","sub":"{_SUBJECT}",'
            f'"nonce":"{_NONCE}","iat":{_FIXED_NOW},"exp":{_FUTURE_EXP}}}'
        )
        self.assertIsNone(
            self._assert_signed_and_validate(
                _mint_raw_token(_valid_header_json(), raw_payload)
            )
        )

    def test_defense_in_depth_str_subclasses_and_lone_surrogates_in_aud_and_azp(
        self,
    ) -> None:
        valid_tok = _mint_claims_token(_base_claims())
        header = {"alg": "RS256", "typ": "JWT", "kid": _KID}

        bypass_cases = {
            "scalar_str_subclass": _base_claims(aud=_StrSubclass(_CLIENT_ID)),
            "list_str_subclass_client": _base_claims(
                aud=[_StrSubclass(_CLIENT_ID), "peer-fictional-client"], azp=_CLIENT_ID
            ),
            "list_str_subclass_peer": _base_claims(
                aud=[_CLIENT_ID, _StrSubclass("peer-fictional-client")], azp=_CLIENT_ID
            ),
            "list_lone_surrogate_peer": _base_claims(
                aud=[_CLIENT_ID, "peer\ud800"], azp=_CLIENT_ID
            ),
            "scalar_lone_surrogate": _base_claims(aud=f"{_CLIENT_ID}\udfff"),
            "azp_str_subclass": _base_claims(
                aud=[_CLIENT_ID, "peer-fictional-client"], azp=_StrSubclass(_CLIENT_ID)
            ),
            "tuple_aud": _base_claims(aud=(_CLIENT_ID,)),
        }
        for label, claims in bypass_cases.items():
            with self.subTest(case=label):
                with mock.patch.object(
                    oidc, "_loads_strict_json", side_effect=[header, claims]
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


class OidcDiscoverQueryFragmentAndRouteTest(_EnvIsolatedTestCase):
    """#2760: `discover(issuer)` rejects `?query`/`#fragment` + callback route witnesses."""

    def setUp(self) -> None:
        super().setUp()
        os.environ["SPINE_OIDC_ISSUER"] = _ISSUER
        os.environ["SPINE_OIDC_CLIENT_ID"] = _CLIENT_ID
        os.environ["SPINE_OIDC_CLIENT_SECRET"] = _CLIENT_SECRET
        os.environ["SPINE_OIDC_REDIRECT_URI"] = _REDIRECT_URI
        self.client = TestClient(
            app,
            base_url="https://console.example.edu",
            raise_server_exceptions=False,
        )

    def test_discover_accepts_clean_issuers_with_or_without_path_and_trailing_slash(
        self,
    ) -> None:
        for issuer in (
            "https://idp.example.edu",
            "https://idp.example.edu/",
            "https://idp.example.edu/tenant/meridian",
            "https://idp.example.edu/tenant/meridian/",
        ):
            with self.subTest(issuer=issuer):
                transport = _InProcessProviderTransport(issuer)
                with mock.patch.object(
                    oidc._OPENER, "open", side_effect=transport.open
                ):
                    doc = oidc.discover(issuer)
                self.assertEqual(doc["issuer"], issuer)
                self.assertEqual(
                    transport.requested_urls,
                    [issuer.rstrip("/") + "/.well-known/openid-configuration"],
                )
                self.assertTrue(all(ans.closed for ans in transport.answers))

    def test_discover_rejects_query_or_fragment_before_any_http_request(self) -> None:
        bad_issuers = (
            "https://idp.example.edu?foo=bar",
            "https://idp.example.edu/t?foo=bar",
            "https://idp.example.edu/t/?foo=bar",
            "https://idp.example.edu/t?",
            "https://idp.example.edu?",
            "https://idp.example.edu#frag",
            "https://idp.example.edu/t#frag",
            "https://idp.example.edu/t#",
            "https://idp.example.edu#",
            "https://idp.example.edu/t?foo=bar#frag",
            "https://idp.example.edu/t?#",
        )
        with mock.patch.object(
            oidc._OPENER,
            "open",
            side_effect=AssertionError("transport must not be called on bad issuer"),
        ) as open_mock:
            for bad_issuer in bad_issuers:
                with self.subTest(issuer=bad_issuer):
                    with self.assertRaises(ValueError) as ctx:
                        oidc.discover(bad_issuer)
                    self.assertNotIsInstance(ctx.exception, oidc.IssuerMismatch)
            open_mock.assert_not_called()

    def test_oidc_start_returns_503_before_http_when_issuer_has_query_or_fragment(
        self,
    ) -> None:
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
                "https://idp.example.edu/t?foo=bar",
                "https://idp.example.edu/t?",
                "https://idp.example.edu/t#frag",
                "https://idp.example.edu/t#",
            ):
                with self.subTest(issuer=bad_issuer):
                    os.environ["SPINE_OIDC_ISSUER"] = bad_issuer
                    with self.assertLogs(session._LOG, level="ERROR"):
                        resp = self.client.get(
                            "/api/console/session/oidc/start", follow_redirects=False
                        )
                    self.assertEqual(resp.status_code, 503, resp.text)
                    self.assertEqual(
                        resp.json(), {"detail": session._idp_unreachable().detail}
                    )
                    self.assertNotIn(session.OIDC_FLOW_COOKIE, resp.cookies)
            open_mock.assert_not_called()
            conn_mock.assert_not_called()

    def test_oidc_callback_refuses_missing_iat_future_iat_and_mixed_aud_before_db(
        self,
    ) -> None:
        transport = _InProcessProviderTransport(_ISSUER)
        flow_cookie = session._mint_flow(_STATE, _NONCE, now=_FIXED_NOW)

        missing_iat = _base_claims()
        del missing_iat["iat"]
        bad_tokens = {
            "missing_iat": _mint_claims_token(missing_iat),
            "future_iat": _mint_claims_token(
                _base_claims(iat=_FIXED_NOW + 365 * 86400)
            ),
            "mixed_aud_with_azp": _mint_claims_token(
                _base_claims(aud=[_CLIENT_ID, 123], azp=_CLIENT_ID)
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
