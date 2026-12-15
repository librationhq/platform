"""Red-first witness for #2623: lone UTF-16 surrogates in OIDC endpoints, JSON, and `sub`.

Drives BOTH public FastAPI HTTP routes (`GET /api/console/session/oidc/start` and
`GET /api/console/session/oidc/callback` via `TestClient(app)`) AND direct `oidc.*`
and `session.*` entry points (zero DB, zero sockets, fixed clocks) against:
- lone UTF-16 surrogates (`\\ud800`, `\\ud83d`, `\\udbff`, `\\udc00`, `\\udfff`,
  reversed pairs, and valid-pair-plus-lone-surrogate) in JSON strings, object keys,
  nested dicts/arrays, OIDC discovery/token/JWKS documents, and RS256-signed JWT
  headers and payloads;
- direct Python dict/string callers bypassing JSON (`oidc.discover`,
  `oidc.authorization_url`, `oidc.exchange_code`, `oidc.fetch_jwks`,
  `oidc.validate_id_token`, `session._resolve_by_subject`);
- defense-in-depth route guards in `session.oidc_start` (`RedirectResponse` inside
  `try/except` -> `503` `_IDP_UNREACHABLE`) and `session.oidc_callback`
  (`storable_text` / control-char rejection before `_resolve_by_subject` -> flat
  `401` `_OIDC_REFUSED`, never `500`, never leaking claim contents, never opening DB);
- positive controls proving valid non-ASCII UTF-8 (`caf\\u00e9`) and valid JSON
  surrogate pairs (`\\uD83D\\uDE00` -> `😀`) still succeed end to end.

Fictional data only (`idp.example.edu`, `console.example.edu`, fixed clocks).
"""
from __future__ import annotations

import io
import json
import os
import unittest
import urllib.parse
from contextlib import contextmanager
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
_CLIENT_SECRET = "fictional-oidc-surrogate-secret"
_SESSION_SECRET = "fictional-session-secret-surrogate"
_REDIRECT_URI = "https://console.example.edu/api/console/session/oidc/callback"
_SUBJECT = "meridian|fictional-surrogate-subject-01"
_KID = "fictional-surrogate-key-1"
_NONCE = "fictional-surrogate-nonce"
_STATE = "fictional-surrogate-state"
_TENANT_ID = "11111111-1111-4111-8111-111111111111"
_OPERATOR_ID = "a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d"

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

# Representative lone UTF-16 surrogates across the high and low surrogate planes,
# plus malformed pair sequences. Pairs are (label, raw_json_escape, python_char).
_LONE_SURROGATES: tuple[tuple[str, str, str], ...] = (
    ("high_min_d800", r"\ud800", "\ud800"),
    ("high_mid_d83d", r"\ud83d", "\ud83d"),
    ("high_max_dbff", r"\udbff", "\udbff"),
    ("low_min_dc00", r"\udc00", "\udc00"),
    ("low_max_dfff", r"\udfff", "\udfff"),
    ("reversed_pair", r"\ude00\ud83d", "\ude00\ud83d"),
    ("valid_pair_plus_lone", r"\ud83d\ude00\ud800", "\U0001f600\ud800"),
)

# Positive controls: valid BMP non-ASCII and valid astral surrogate pair -> U+1F600.
_VALID_UNICODE_CONTROLS: tuple[tuple[str, str, str], ...] = (
    ("bmp_cafe", r"caf\u00e9", "caf\u00e9"),
    ("astral_emoji_pair", r"\ud83d\ude00", "\U0001f600"),
    ("astral_emoji_literal", "\U0001f600", "\U0001f600"),
)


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


def _claims_json(
    *,
    sub_raw_json: str | None = None,
    extra_raw_members: str = "",
    issuer: str = _ISSUER,
    nonce: str = _NONCE,
) -> str:
    sub_field = (
        json.dumps(_SUBJECT) if sub_raw_json is None else f'"{sub_raw_json}"'
    )
    extra = f",{extra_raw_members}" if extra_raw_members else ""
    return (
        f'{{"iss":"{issuer}","aud":"{_CLIENT_ID}","sub":{sub_field},'
        f'"nonce":"{nonce}","iat":{_FIXED_NOW},"exp":{_FUTURE_EXP}{extra}}}'
    )


class _FakeHttpAnswer(io.BytesIO):
    """Minimal context-managed response matching `_OPENER.open()`'s contract."""

    def __enter__(self) -> _FakeHttpAnswer:
        return self

    def __exit__(self, *_exc) -> None:
        self.close()


class _InProcessProviderTransport:
    """Routes `oidc._OPENER.open` calls to raw UTF-8 provider responses without sockets."""

    def __init__(self, issuer: str) -> None:
        self.issuer = issuer
        self.raw_overrides: dict[str, bytes] = {}
        self.default_id_token: str = ""
        self.answers: list[_FakeHttpAnswer] = []

    def open(self, req, timeout=None) -> _FakeHttpAnswer:
        path = urllib.parse.urlsplit(req.full_url).path
        if path in self.raw_overrides:
            body = self.raw_overrides[path]
        elif path == "/.well-known/openid-configuration":
            body = json.dumps(
                {
                    "issuer": self.issuer,
                    "authorization_endpoint": f"{self.issuer}/authorize",
                    "token_endpoint": f"{self.issuer}/token",
                    "jwks_uri": f"{self.issuer}/jwks",
                    "token_endpoint_auth_methods_supported": ["client_secret_basic"],
                }
            ).encode("utf-8")
        elif path == "/token":
            body = json.dumps(
                {
                    "access_token": "fictional-access-token",
                    "token_type": "Bearer",
                    "id_token": self.default_id_token,
                }
            ).encode("utf-8")
        elif path == "/jwks":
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
            raise AssertionError(f"unexpected provider path requested: {path!r}")
        answer = _FakeHttpAnswer(body)
        self.answers.append(answer)
        return answer


class _Utf8EncodingFakeCursor:
    """Simulates psycopg3 UTF-8 parameter encoding (raises UnicodeEncodeError on lone surrogates)."""

    def __init__(self, executed: list[tuple[str, tuple]]) -> None:
        self.executed = executed

    def __enter__(self) -> _Utf8EncodingFakeCursor:
        return self

    def __exit__(self, *_exc) -> None:
        return None

    def execute(self, sql: str, params: tuple = ()) -> None:
        for p in params:
            if isinstance(p, str):
                p.encode("utf-8")
                if "\x00" in p:
                    raise ValueError("A string literal cannot contain NUL (0x00) characters.")
        self.executed.append((sql, params))

    def fetchone(self):
        return None


class _Utf8EncodingFakeConn:
    """Minimal fake DB connection whose cursor enforces UTF-8 parameter encoding."""

    def __init__(self, executed: list[tuple[str, tuple]]) -> None:
        self.executed = executed

    def cursor(self) -> _Utf8EncodingFakeCursor:
        return _Utf8EncodingFakeCursor(self.executed)


class OidcStrictJsonSurrogatesTest(unittest.TestCase):
    """Direct `_loads_strict_json` and `oidc.*` tests for lone surrogates & valid controls."""

    def setUp(self) -> None:
        self.prov = oidc.Provider(
            issuer=_ISSUER, client_id=_CLIENT_ID, client_secret=_CLIENT_SECRET
        )
        self.key = {
            "kty": "RSA",
            "kid": _KID,
            "n": _int_b64u(_N),
            "e": _int_b64u(_E),
        }

    def test_loads_strict_json_rejects_lone_surrogates_everywhere(self) -> None:
        for label, raw_esc, py_sur in _LONE_SURROGATES:
            cases = {
                "top_level_string": f'"{raw_esc}"'.encode("utf-8"),
                "top_level_value": f'{{"k":"prefix-{raw_esc}-suffix"}}'.encode("utf-8"),
                "top_level_key": f'{{"k-{raw_esc}":"ok"}}'.encode("utf-8"),
                "nested_dict_value": f'{{"outer":{{"inner":"x{raw_esc}"}}}}'.encode("utf-8"),
                "nested_dict_key": f'{{"outer":{{"k{raw_esc}":1}}}}'.encode("utf-8"),
                "nested_list_item": f'{{"items":["ok",["deep-{raw_esc}"]]}}'.encode("utf-8"),
                "nested_list_dict_key": f'{{"items":[{{"k{raw_esc}":"v"}}]}}'.encode("utf-8"),
            }
            for where, payload in cases.items():
                with self.subTest(surrogate=label, where=where):
                    with self.assertRaises(ValueError):
                        oidc._loads_strict_json(payload)

            with self.subTest(surrogate=label, where="raw_python_str"):
                with self.assertRaises(ValueError):
                    oidc._loads_strict_json(f'{{"k":"{py_sur}"}}')

    def test_loads_strict_json_accepts_valid_non_ascii_and_surrogate_pairs(self) -> None:
        for label, raw_esc, expected in _VALID_UNICODE_CONTROLS:
            with self.subTest(control=label):
                doc = oidc._loads_strict_json(
                    f'{{"k-{raw_esc}":"{raw_esc}","arr":["{raw_esc}"]}}'.encode("utf-8")
                )
                self.assertEqual(doc, {f"k-{expected}": expected, "arr": [expected]})

    def test_authorization_url_rejects_lone_surrogates_and_controls_bypassing_json(
        self,
    ) -> None:
        base_doc = {"authorization_endpoint": f"{_ISSUER}/authorize"}
        for label, _raw_esc, py_sur in _LONE_SURROGATES:
            with self.subTest(field="authorization_endpoint", surrogate=label):
                with self.assertRaises(ValueError):
                    oidc.authorization_url(
                        {"authorization_endpoint": f"{_ISSUER}/auth{py_sur}"},
                        self.prov,
                        redirect_uri=_REDIRECT_URI,
                        state=_STATE,
                        nonce=_NONCE,
                    )
            with self.subTest(field="redirect_uri", surrogate=label):
                with self.assertRaises(ValueError):
                    oidc.authorization_url(
                        base_doc,
                        self.prov,
                        redirect_uri=f"{_REDIRECT_URI}?x={py_sur}",
                        state=_STATE,
                        nonce=_NONCE,
                    )
            with self.subTest(field="state", surrogate=label):
                with self.assertRaises(ValueError):
                    oidc.authorization_url(
                        base_doc,
                        self.prov,
                        redirect_uri=_REDIRECT_URI,
                        state=f"st-{py_sur}",
                        nonce=_NONCE,
                    )
            with self.subTest(field="nonce", surrogate=label):
                with self.assertRaises(ValueError):
                    oidc.authorization_url(
                        base_doc,
                        self.prov,
                        redirect_uri=_REDIRECT_URI,
                        state=_STATE,
                        nonce=f"no-{py_sur}",
                    )
            with self.subTest(field="client_id", surrogate=label):
                bad_prov = oidc.Provider(
                    issuer=_ISSUER,
                    client_id=f"{_CLIENT_ID}-{py_sur}",
                    client_secret=_CLIENT_SECRET,
                )
                with self.assertRaises(ValueError):
                    oidc.authorization_url(
                        base_doc,
                        bad_prov,
                        redirect_uri=_REDIRECT_URI,
                        state=_STATE,
                        nonce=_NONCE,
                    )

        for ctrl_label, bad_ep in (
            ("nul", f"{_ISSUER}/auth\x00x"),
            ("crlf", f"{_ISSUER}/auth\r\nX-Injected: 1"),
            ("lf", f"{_ISSUER}/auth\nx"),
            ("del", f"{_ISSUER}/auth\x7fx"),
        ):
            with self.subTest(control_char=ctrl_label):
                with self.assertRaises(ValueError):
                    oidc.authorization_url(
                        {"authorization_endpoint": bad_ep},
                        self.prov,
                        redirect_uri=_REDIRECT_URI,
                        state=_STATE,
                        nonce=_NONCE,
                    )

        # Positive controls: valid non-ASCII UTF-8 and astral emoji in endpoint & params.
        for label, _raw_esc, valid_text in _VALID_UNICODE_CONTROLS:
            with self.subTest(control=label):
                url = oidc.authorization_url(
                    {"authorization_endpoint": f"{_ISSUER}/auth/{valid_text}"},
                    self.prov,
                    redirect_uri=_REDIRECT_URI,
                    state=_STATE,
                    nonce=_NONCE,
                )
                self.assertTrue(url.startswith(f"{_ISSUER}/auth/{valid_text}?"))

    def test_exchange_code_and_fetch_jwks_reject_surrogates_bypassing_json(self) -> None:
        valid_doc = {
            "issuer": _ISSUER,
            "authorization_endpoint": f"{_ISSUER}/authorize",
            "token_endpoint": f"{_ISSUER}/token",
            "jwks_uri": f"{_ISSUER}/jwks",
        }
        with mock.patch.object(
            oidc._OPENER, "open", side_effect=AssertionError("transport must not be called")
        ):
            for label, _raw_esc, py_sur in _LONE_SURROGATES:
                with self.subTest(fn="discover_issuer", surrogate=label):
                    with self.assertRaises(ValueError) as ctx:
                        oidc.discover(f"{_ISSUER}/{py_sur}")
                    self.assertNotIsInstance(ctx.exception, oidc.IssuerMismatch)

                with self.subTest(fn="exchange_token_endpoint", surrogate=label):
                    with self.assertRaises(ValueError):
                        oidc.exchange_code(
                            {**valid_doc, "token_endpoint": f"{_ISSUER}/token{py_sur}"},
                            self.prov,
                            code="fictional-code",
                            redirect_uri=_REDIRECT_URI,
                        )

                with self.subTest(fn="exchange_code_arg", surrogate=label):
                    with self.assertRaises(ValueError):
                        oidc.exchange_code(
                            valid_doc,
                            self.prov,
                            code=f"code-{py_sur}",
                            redirect_uri=_REDIRECT_URI,
                        )

                with self.subTest(fn="exchange_redirect_uri", surrogate=label):
                    with self.assertRaises(ValueError):
                        oidc.exchange_code(
                            valid_doc,
                            self.prov,
                            code="fictional-code",
                            redirect_uri=f"{_REDIRECT_URI}?x={py_sur}",
                        )

                with self.subTest(fn="exchange_client_secret", surrogate=label):
                    bad_prov = oidc.Provider(
                        issuer=_ISSUER,
                        client_id=_CLIENT_ID,
                        client_secret=f"sec-{py_sur}",
                    )
                    with self.assertRaises(ValueError):
                        oidc.exchange_code(
                            valid_doc,
                            bad_prov,
                            code="fictional-code",
                            redirect_uri=_REDIRECT_URI,
                        )

                with self.subTest(fn="fetch_jwks_uri", surrogate=label):
                    with self.assertRaises(ValueError):
                        oidc.fetch_jwks(
                            {**valid_doc, "jwks_uri": f"{_ISSUER}/jwks{py_sur}"}
                        )

    def test_validate_id_token_rejects_lone_surrogates_and_controls_and_accepts_valid_utf8(
        self,
    ) -> None:
        header_json = _valid_header_json()
        for label, raw_esc, py_sur in _LONE_SURROGATES:
            with self.subTest(where="sub_claim", surrogate=label):
                tok = _mint_raw_token(
                    header_json, _claims_json(sub_raw_json=f"alice{raw_esc}")
                )
                self.assertIsNone(
                    oidc.validate_id_token(
                        tok, prov=self.prov, keys=[self.key], nonce=_NONCE, now=_FIXED_NOW
                    )
                )

            with self.subTest(where="payload_nested_value", surrogate=label):
                tok = _mint_raw_token(
                    header_json,
                    _claims_json(extra_raw_members=f'"meta":{{"note":"x{raw_esc}"}}'),
                )
                self.assertIsNone(
                    oidc.validate_id_token(
                        tok, prov=self.prov, keys=[self.key], nonce=_NONCE, now=_FIXED_NOW
                    )
                )

            with self.subTest(where="payload_nested_key", surrogate=label):
                tok = _mint_raw_token(
                    header_json,
                    _claims_json(extra_raw_members=f'"k{raw_esc}":"ok"'),
                )
                self.assertIsNone(
                    oidc.validate_id_token(
                        tok, prov=self.prov, keys=[self.key], nonce=_NONCE, now=_FIXED_NOW
                    )
                )

            with self.subTest(where="header_value", surrogate=label):
                bad_hdr = (
                    f'{{"alg":"RS256","typ":"JWT","kid":"{_KID}","note":"x{raw_esc}"}}'
                )
                tok = _mint_raw_token(bad_hdr, _claims_json())
                self.assertIsNone(
                    oidc.validate_id_token(
                        tok, prov=self.prov, keys=[self.key], nonce=_NONCE, now=_FIXED_NOW
                    )
                )

            with self.subTest(where="header_key", surrogate=label):
                bad_hdr = (
                    f'{{"alg":"RS256","typ":"JWT","kid":"{_KID}","k{raw_esc}":1}}'
                )
                tok = _mint_raw_token(bad_hdr, _claims_json())
                self.assertIsNone(
                    oidc.validate_id_token(
                        tok, prov=self.prov, keys=[self.key], nonce=_NONCE, now=_FIXED_NOW
                    )
                )

            # Defense-in-depth: even if JSON parsing were bypassed and returned a dict
            # with a lone surrogate in `sub`, `validate_id_token` still refuses it.
            with self.subTest(where="sub_defense_in_depth", surrogate=label):
                valid_tok = _mint_raw_token(header_json, _claims_json())
                bypass_claims = {
                    "iss": _ISSUER,
                    "aud": _CLIENT_ID,
                    "sub": f"alice{py_sur}",
                    "nonce": _NONCE,
                    "iat": _FIXED_NOW,
                    "exp": _FUTURE_EXP,
                }
                with mock.patch.object(
                    oidc,
                    "_loads_strict_json",
                    side_effect=[{"alg": "RS256", "typ": "JWT", "kid": _KID}, bypass_claims],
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

        # Control characters (NUL, CR/LF, C0/C1, bidi override) in `sub` are refused.
        for ctrl_label, raw_sub in (
            ("nul", r"alice\u0000"),
            ("crlf", r"alice\r\n"),
            ("c0_us", r"alice\u001f"),
            ("del", r"alice\u007f"),
            ("bidi_rlo", r"alice\u202e"),
        ):
            with self.subTest(where="sub_control", control=ctrl_label):
                tok = _mint_raw_token(header_json, _claims_json(sub_raw_json=raw_sub))
                self.assertIsNone(
                    oidc.validate_id_token(
                        tok, prov=self.prov, keys=[self.key], nonce=_NONCE, now=_FIXED_NOW
                    )
                )

        # Positive controls: valid UTF-8 non-ASCII and valid JSON surrogate pair in `sub`.
        for label, raw_esc, expected in _VALID_UNICODE_CONTROLS:
            with self.subTest(control=label):
                tok = _mint_raw_token(
                    header_json, _claims_json(sub_raw_json=f"operator-{raw_esc}")
                )
                self.assertEqual(
                    oidc.validate_id_token(
                        tok, prov=self.prov, keys=[self.key], nonce=_NONCE, now=_FIXED_NOW
                    ),
                    f"operator-{expected}",
                )


class OidcRoutesSurrogatesHttpTest(unittest.TestCase):
    """End-to-end FastAPI `TestClient` tests for `/oidc/start` and `/oidc/callback`."""

    def setUp(self) -> None:
        saved_env = {k: os.environ.get(k) for k in _ENV_KEYS}

        def _restore_env() -> None:
            for k, val in saved_env.items():
                if val is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = val

        self.addCleanup(_restore_env)
        for k in _ENV_KEYS:
            os.environ.pop(k, None)
        os.environ["SPINE_OIDC_ISSUER"] = _ISSUER
        os.environ["SPINE_OIDC_CLIENT_ID"] = _CLIENT_ID
        os.environ["SPINE_OIDC_CLIENT_SECRET"] = _CLIENT_SECRET
        os.environ["SPINE_OIDC_REDIRECT_URI"] = _REDIRECT_URI
        os.environ["SPINE_SESSION_SECRET"] = _SESSION_SECRET
        os.environ["SPINE_TENANT_ID"] = _TENANT_ID

        self.transport = _InProcessProviderTransport(_ISSUER)
        self.transport.default_id_token = _mint_raw_token(
            _valid_header_json(), _claims_json()
        )
        opener_patch = mock.patch.object(
            oidc._OPENER, "open", side_effect=self.transport.open
        )
        opener_patch.start()
        self.addCleanup(opener_patch.stop)

        self.client = TestClient(
            app,
            base_url="https://console.example.edu",
            raise_server_exceptions=False,
        )

    def _assert_all_answers_closed(self) -> None:
        self.assertTrue(
            all(ans.closed for ans in self.transport.answers),
            "every HTTP answer opened by _fetch must be closed",
        )

    def test_oidc_start_rejects_surrogate_authorization_endpoint_with_503_not_500(
        self,
    ) -> None:
        for label, raw_esc, _py_sur in _LONE_SURROGATES:
            with self.subTest(where="authorization_endpoint", surrogate=label):
                self.transport.raw_overrides["/.well-known/openid-configuration"] = (
                    f'{{"issuer":"{_ISSUER}",'
                    f'"authorization_endpoint":"{_ISSUER}/auth{raw_esc}",'
                    f'"token_endpoint":"{_ISSUER}/token",'
                    f'"jwks_uri":"{_ISSUER}/jwks"}}'
                ).encode("utf-8")
                with (
                    mock.patch.object(
                        session,
                        "_conn",
                        side_effect=AssertionError("DB must not open on oidc_start"),
                    ),
                    self.assertLogs(session._LOG, level="ERROR"),
                ):
                    resp = self.client.get(
                        "/api/console/session/oidc/start", follow_redirects=False
                    )
                    self.assertEqual(resp.status_code, 503)
                self.assertEqual(resp.json(), {"detail": session._idp_unreachable().detail})
                self.assertNotIn(session.OIDC_FLOW_COOKIE, resp.cookies)

            with self.subTest(where="discovery_nested_key", surrogate=label):
                self.transport.raw_overrides["/.well-known/openid-configuration"] = (
                    f'{{"issuer":"{_ISSUER}",'
                    f'"authorization_endpoint":"{_ISSUER}/authorize",'
                    f'"token_endpoint":"{_ISSUER}/token",'
                    f'"jwks_uri":"{_ISSUER}/jwks",'
                    f'"meta":{{"k{raw_esc}":"v"}}}}'
                ).encode("utf-8")
                with self.assertLogs(session._LOG, level="ERROR"):
                    resp = self.client.get(
                        "/api/console/session/oidc/start", follow_redirects=False
                    )
                    self.assertEqual(resp.status_code, 503)
                self.assertEqual(resp.json(), {"detail": session._idp_unreachable().detail})
                self.assertNotIn(session.OIDC_FLOW_COOKIE, resp.cookies)

        self._assert_all_answers_closed()

    def test_oidc_start_guards_redirect_response_against_unencodable_target(self) -> None:
        """Defense-in-depth: even if `authorization_url` returns an unencodable target,
        `oidc_start` must return 503 `_IDP_UNREACHABLE`, never HTTP 500."""
        for label, bad_target in (
            ("lone_high_surrogate", f"{_ISSUER}/auth\ud800?state=s"),
            ("lone_low_surrogate", f"{_ISSUER}/auth\udfff?state=s"),
            ("nul_char", f"{_ISSUER}/auth\x00?state=s"),
            ("crlf", f"{_ISSUER}/auth\r\nX-Test: 1"),
        ):
            with self.subTest(case=label):
                with (
                    mock.patch.object(
                        oidc,
                        "authorization_url",
                        return_value=bad_target,
                    ),
                    self.assertLogs(session._LOG, level="ERROR"),
                ):
                    resp = self.client.get(
                        "/api/console/session/oidc/start", follow_redirects=False
                    )
                    self.assertEqual(resp.status_code, 503)
                self.assertEqual(resp.json(), {"detail": session._idp_unreachable().detail})
                self.assertNotIn(session.OIDC_FLOW_COOKIE, resp.cookies)

    def test_oidc_start_accepts_valid_utf8_and_surrogate_pair_endpoint_control(
        self,
    ) -> None:
        self.transport.raw_overrides["/.well-known/openid-configuration"] = (
            f'{{"issuer":"{_ISSUER}",'
            r'"authorization_endpoint":"https://idp.example.edu/auth/caf\u00e9/\ud83d\ude00",'
            f'"token_endpoint":"{_ISSUER}/token",'
            f'"jwks_uri":"{_ISSUER}/jwks"}}'
        ).encode("utf-8")
        with mock.patch.object(session.time, "time", return_value=_FIXED_NOW):
            resp = self.client.get(
                "/api/console/session/oidc/start", follow_redirects=False
            )
        self.assertEqual(resp.status_code, 307)
        location = resp.headers.get("location", "")
        self.assertTrue(
            location.startswith(
                "https://idp.example.edu/auth/caf%C3%A9/%F0%9F%98%80?"
            ),
            f"unexpected Location header: {location!r}",
        )
        self.assertIn(session.OIDC_FLOW_COOKIE, resp.cookies)
        self._assert_all_answers_closed()

    def test_oidc_callback_rejects_surrogate_sub_with_flat_401_not_500_before_db(
        self,
    ) -> None:
        flow_cookie = session._mint_flow(_STATE, _NONCE, now=_FIXED_NOW)
        executed: list[tuple[str, tuple]] = []

        @contextmanager
        def _fake_utf8_conn():
            yield _Utf8EncodingFakeConn(executed)

        for label, raw_esc, _py_sur in _LONE_SURROGATES:
            with self.subTest(surrogate=label):
                marker = "fictional-secret-claim-marker"
                tok = _mint_raw_token(
                    _valid_header_json(),
                    _claims_json(sub_raw_json=f"{marker}-{raw_esc}"),
                )
                self.transport.default_id_token = tok
                with (
                    mock.patch.object(session.time, "time", return_value=_FIXED_NOW),
                    mock.patch.object(oidc.time, "time", return_value=_FIXED_NOW),
                    mock.patch.object(
                        session, "_conn", side_effect=_fake_utf8_conn
                    ) as conn_mock,
                    self.assertLogs(session._LOG, level="WARNING") as logs,
                ):
                    resp = self.client.get(
                        f"/api/console/session/oidc/callback?code=fictional-code&state={_STATE}",
                        headers={"cookie": f"{session.OIDC_FLOW_COOKIE}={flow_cookie}"},
                        follow_redirects=False,
                    )
                    self.assertEqual(resp.status_code, 401)
                self.assertEqual(resp.json(), {"detail": session._oidc_refused().detail})
                self.assertNotIn(marker, resp.text)
                self.assertNotIn(session.SESSION_COOKIE, resp.cookies)
                for rec in logs.records:
                    self.assertNotIn(marker, rec.getMessage())
                conn_mock.assert_not_called()
                self.assertEqual(executed, [])

        self._assert_all_answers_closed()

    def test_oidc_start_and_callback_reject_surrogates_in_token_jwks_redirect_and_cesu8(
        self,
    ) -> None:
        flow_cookie = session._mint_flow(_STATE, _NONCE, now=_FIXED_NOW)

        # Surrogate in resolved redirect_uri -> 503 _IDP_UNREACHABLE on /start.
        with mock.patch.object(
            session,
            "_redirect_uri",
            return_value=f"{_REDIRECT_URI}\ud800",
        ):
            with self.assertLogs(session._LOG, level="ERROR"):
                resp = self.client.get(
                    "/api/console/session/oidc/start", follow_redirects=False
                )
                self.assertEqual(resp.status_code, 503)
            self.assertEqual(resp.json(), {"detail": session._idp_unreachable().detail})

        # Raw CESU-8 surrogate bytes (0xED 0xA0 0x80) in discovery JSON -> 503.
        self.transport.raw_overrides["/.well-known/openid-configuration"] = (
            f'{{"issuer":"{_ISSUER}",'
            f'"authorization_endpoint":"{_ISSUER}/auth'.encode("ascii")
            + b"\xed\xa0\x80"
            + f'","token_endpoint":"{_ISSUER}/token",'
            f'"jwks_uri":"{_ISSUER}/jwks"}}'.encode("ascii")
        )
        with self.assertLogs(session._LOG, level="ERROR"):
            resp = self.client.get(
                "/api/console/session/oidc/start", follow_redirects=False
            )
            self.assertEqual(resp.status_code, 503)
        self.assertEqual(resp.json(), {"detail": session._idp_unreachable().detail})
        self.transport.raw_overrides.pop("/.well-known/openid-configuration", None)

        # Lone surrogate in /token response JSON -> 401 _OIDC_REFUSED before DB.
        self.transport.raw_overrides["/token"] = (
            f'{{"id_token":"{self.transport.default_id_token}",'
            r'"token_type":"Bearer","note":"x\ud83d"}'
        ).encode("utf-8")
        with (
            mock.patch.object(session.time, "time", return_value=_FIXED_NOW),
            mock.patch.object(
                session, "_conn", side_effect=AssertionError("DB must not open")
            ),
            self.assertLogs(session._LOG, level="ERROR"),
        ):
            resp = self.client.get(
                f"/api/console/session/oidc/callback?code=fictional-code&state={_STATE}",
                headers={"cookie": f"{session.OIDC_FLOW_COOKIE}={flow_cookie}"},
                follow_redirects=False,
            )
            self.assertEqual(resp.status_code, 401)
        self.assertEqual(resp.json(), {"detail": session._oidc_refused().detail})
        self.transport.raw_overrides.pop("/token", None)

        # Lone surrogate in /jwks response JSON -> 401 _OIDC_REFUSED before DB.
        self.transport.raw_overrides["/jwks"] = (
            f'{{"keys":[{{"kty":"RSA","kid":"{_KID}",'
            f'"n":"{_int_b64u(_N)}","e":"{_int_b64u(_E)}",'
            r'"note":"x\udc00"}]}'
        ).encode("utf-8")
        with (
            mock.patch.object(session.time, "time", return_value=_FIXED_NOW),
            mock.patch.object(
                session, "_conn", side_effect=AssertionError("DB must not open")
            ),
            self.assertLogs(session._LOG, level="ERROR"),
        ):
            resp = self.client.get(
                f"/api/console/session/oidc/callback?code=fictional-code&state={_STATE}",
                headers={"cookie": f"{session.OIDC_FLOW_COOKIE}={flow_cookie}"},
                follow_redirects=False,
            )
            self.assertEqual(resp.status_code, 401)
        self.assertEqual(resp.json(), {"detail": session._oidc_refused().detail})
        self.transport.raw_overrides.pop("/jwks", None)

        self._assert_all_answers_closed()

    def test_oidc_callback_guards_resolve_by_subject_against_unstorable_subject(
        self,
    ) -> None:
        """Defense-in-depth: even if `oidc.validate_id_token` is bypassed and returns a
        lone-surrogate or NUL subject, `oidc_callback` and `_resolve_by_subject` must
        refuse before psycopg with flat 401 `_OIDC_REFUSED`, never HTTP 500."""
        flow_cookie = session._mint_flow(_STATE, _NONCE, now=_FIXED_NOW)
        executed: list[tuple[str, tuple]] = []

        @contextmanager
        def _fake_utf8_conn():
            yield _Utf8EncodingFakeConn(executed)

        bad_subjects = (
            ("high_d800", "fictional-leak-marker\ud800"),
            ("high_d83d", "fictional-leak-marker\ud83d"),
            ("high_dbff", "fictional-leak-marker\udbff"),
            ("low_dc00", "fictional-leak-marker\udc00"),
            ("low_dfff", "fictional-leak-marker\udfff"),
            ("nul_byte", "fictional-leak-marker\x00"),
            ("crlf", "fictional-leak-marker\r\n"),
        )
        for label, bad_sub in bad_subjects:
            with self.subTest(case=label):
                with (
                    mock.patch.object(session.time, "time", return_value=_FIXED_NOW),
                    mock.patch.object(oidc, "validate_id_token", return_value=bad_sub),
                    mock.patch.object(
                        session, "_conn", side_effect=_fake_utf8_conn
                    ) as conn_mock,
                    self.assertLogs(session._LOG, level="WARNING") as logs,
                ):
                    resp = self.client.get(
                        f"/api/console/session/oidc/callback?code=fictional-code&state={_STATE}",
                        headers={"cookie": f"{session.OIDC_FLOW_COOKIE}={flow_cookie}"},
                        follow_redirects=False,
                    )
                    self.assertEqual(resp.status_code, 401)
                self.assertEqual(resp.json(), {"detail": session._oidc_refused().detail})
                self.assertNotIn("fictional-leak-marker", resp.text)
                self.assertNotIn(session.SESSION_COOKIE, resp.cookies)
                for rec in logs.records:
                    self.assertNotIn("fictional-leak-marker", rec.getMessage())
                conn_mock.assert_not_called()
                self.assertEqual(executed, [])

                # Direct `_resolve_by_subject` call also refuses before DB.
                with mock.patch.object(
                    session,
                    "_conn",
                    side_effect=AssertionError("DB must not open on unstorable subject"),
                ):
                    self.assertIsNone(session._resolve_by_subject(bad_sub))

    def test_oidc_callback_accepts_valid_non_ascii_and_surrogate_pair_subject_control(
        self,
    ) -> None:
        flow_cookie = session._mint_flow(_STATE, _NONCE, now=_FIXED_NOW)
        seated = session.WitnessedOperator(
            operator_id=_OPERATOR_ID,
            handle="operator-sandbox",
            display_name="Sandbox Operator",
            tenant_id=_TENANT_ID,
            campus="Meridian Campus",
        )
        for label, raw_esc, expected_sub in (
            ("bmp_cafe", r"operator-caf\u00e9", "operator-caf\u00e9"),
            ("astral_emoji_pair", r"operator-\ud83d\ude00", "operator-\U0001f600"),
        ):
            with self.subTest(control=label):
                self.transport.default_id_token = _mint_raw_token(
                    _valid_header_json(),
                    _claims_json(sub_raw_json=raw_esc),
                )
                with (
                    mock.patch.object(session.time, "time", return_value=_FIXED_NOW),
                    mock.patch.object(oidc.time, "time", return_value=_FIXED_NOW),
                    mock.patch.object(
                        session, "_resolve_by_subject", return_value=seated
                    ) as resolve_mock,
                ):
                    resp = self.client.get(
                        f"/api/console/session/oidc/callback?code=fictional-code&state={_STATE}",
                        headers={"cookie": f"{session.OIDC_FLOW_COOKIE}={flow_cookie}"},
                        follow_redirects=False,
                    )
                self.assertEqual(resp.status_code, 303)
                self.assertEqual(resp.headers.get("location"), session.OIDC_LANDING)
                self.assertIn(session.SESSION_COOKIE, resp.cookies)
                resolve_mock.assert_called_once_with(expected_sub)


if __name__ == "__main__":
    unittest.main()
