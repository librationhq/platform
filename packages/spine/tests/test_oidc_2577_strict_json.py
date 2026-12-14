"""Red-first witness for #2577: strict RFC 8259 / 7515 / 7519 JSON parsing in `api/oidc.py`.

Drives `oidc.validate_id_token`, `oidc.discover`, `oidc.exchange_code`,
`oidc.fetch_jwks`, and the public FastAPI route handlers `session.oidc_start` /
`session.oidc_callback` (with `session._conn` poisoned, zero DB, zero sockets)
against:
- duplicate JSON object keys at top level and nested depths (including
  unicode-escaped key collisions and RS256-signed parser split-brain JWTs);
- non-RFC-8259 JSON constants (`NaN`, `Infinity`, `-Infinity`) and overflowing
  non-finite floats (`1e309`, `-1e309`) across JWT headers, JWT payloads, OIDC
  discovery documents, token endpoint responses, and JWKS documents;
- positive controls proving valid JWTs and provider documents still pass.

Fictional data only (`example.edu`, fixed clocks).
"""
from __future__ import annotations

import base64
import io
import json
import os
import unittest
import urllib.parse
from unittest import mock

from fastapi import HTTPException
from starlette.requests import Request

from packages.spine.api import oidc, session
from packages.spine.tests.oidc_expiry_rsa import (
    _E,
    _N,
    _b64u,
    _int_b64u,
    _rs256_sign,
)

_FIXED_NOW = 1_700_000_000
_FUTURE_EXP = _FIXED_NOW + 300
_EXPIRED_EXP = _FIXED_NOW - 300
_ISSUER = "https://idp.example.edu"
_CLIENT_ID = "libration-console-sandbox"
_CLIENT_SECRET = "fictional-oidc-strict-json-secret"
_SESSION_SECRET = "fictional-session-secret-strict-json"
_SUBJECT = "meridian|00000000-fictional-subject-0001"
_VICTIM_SUBJECT = "meridian|00000000-fictional-victim-0002"
_KID = "fictional-strict-key-1"
_NONCE = "fictional-strict-nonce"
_STATE = "fictional-strict-state"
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


def _mint_raw_token(header_json: str, payload_json: str) -> str:
    """Sign exact UTF-8 JSON bytes for header and payload with the test RSA key."""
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


def _valid_claims_fields(*, issuer: str = _ISSUER, nonce: str = _NONCE) -> str:
    """Return inner JSON object members (without outer braces) for a valid claim set."""
    body = json.dumps(
        {
            "iss": issuer,
            "aud": _CLIENT_ID,
            "sub": _SUBJECT,
            "nonce": nonce,
            "iat": _FIXED_NOW,
            "exp": _FUTURE_EXP,
        },
        separators=(",", ":"),
        allow_nan=False,
    )
    return body[1:-1]


def _make_request(path: str, query_string: bytes = b"") -> Request:
    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "GET",
        "scheme": "https",
        "path": path,
        "raw_path": path.encode("ascii"),
        "query_string": query_string,
        "headers": [],
        "server": ("console.example.edu", 443),
    }
    return Request(scope)


def _forbid_db(*_args, **_kwargs):
    raise AssertionError("database connection must not be opened on strict JSON refusal")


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


class OidcJwtStrictJsonTest(unittest.TestCase):
    """RFC 7515 / 7519 / 8259 strict JSON enforcement in `oidc.validate_id_token`."""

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

    def _assert_signed_and_validate(self, token: str) -> str | None:
        header_b64, payload_b64, sig_b64 = token.split(".")
        raw_sig = base64.urlsafe_b64decode(sig_b64 + "=" * (-len(sig_b64) % 4))
        self.assertTrue(
            oidc._rs256_ok(
                f"{header_b64}.{payload_b64}".encode("ascii"), raw_sig, self.key
            ),
            "refusal fixture must carry a genuine RS256 signature",
        )
        return oidc.validate_id_token(
            token,
            prov=self.prov,
            keys=[self.key],
            nonce=_NONCE,
            now=_FIXED_NOW,
        )

    def test_valid_jwt_with_nested_objects_and_finite_numbers_is_accepted(self) -> None:
        header_json = json.dumps(
            {"alg": "RS256", "typ": "JWT", "kid": _KID, "meta": {"v": 1}},
            separators=(",", ":"),
        )
        payload_json = json.dumps(
            {
                "iss": _ISSUER,
                "aud": _CLIENT_ID,
                "sub": _SUBJECT,
                "nonce": _NONCE,
                "iat": _FIXED_NOW,
                "nbf": _FIXED_NOW - 10,
                "exp": _FUTURE_EXP + 0.5,
                "profile": {
                    "campus": "meridian",
                    "email": "operator@example.edu",
                    "quoted_literals": ["NaN", "Infinity", "-Infinity"],
                },
                "roles": [{"name": "duty"}, {"name": "witness"}],
            },
            separators=(",", ":"),
        )
        token = _mint_raw_token(header_json, payload_json)
        self.assertEqual(self._assert_signed_and_validate(token), _SUBJECT)

    def test_duplicate_keys_in_jwt_header_are_refused(self) -> None:
        valid_payload = "{" + _valid_claims_fields() + "}"
        duplicate_headers = {
            "dup_alg_none_then_rs256": (
                f'{{"alg":"none","alg":"RS256","typ":"JWT","kid":"{_KID}"}}'
            ),
            "dup_alg_hs256_then_rs256": (
                f'{{"alg":"HS256","alg":"RS256","typ":"JWT","kid":"{_KID}"}}'
            ),
            "dup_alg_same_value": (
                f'{{"alg":"RS256","alg":"RS256","typ":"JWT","kid":"{_KID}"}}'
            ),
            "dup_kid": (
                f'{{"alg":"RS256","typ":"JWT","kid":"other-key","kid":"{_KID}"}}'
            ),
            "dup_typ": (
                f'{{"alg":"RS256","typ":"at+jwt","typ":"JWT","kid":"{_KID}"}}'
            ),
            "dup_crit": (
                f'{{"alg":"RS256","typ":"JWT","kid":"{_KID}","crit":["exp"],"crit":[]}}'
            ),
            "dup_unicode_escaped_alg": (
                f'{{"alg":"none","\\u0061lg":"RS256","typ":"JWT","kid":"{_KID}"}}'
            ),
            "dup_nested_header_object": (
                f'{{"alg":"RS256","typ":"JWT","kid":"{_KID}",'
                f'"ext":{{"k":"a","k":"b"}}}}'
            ),
            "dup_nested_header_array_object": (
                f'{{"alg":"RS256","typ":"JWT","kid":"{_KID}",'
                f'"entries":[{{"k":1,"k":2}}]}}'
            ),
        }
        for case, header_json in duplicate_headers.items():
            with self.subTest(case=case):
                token = _mint_raw_token(header_json, valid_payload)
                self.assertIsNone(self._assert_signed_and_validate(token))

    def test_duplicate_keys_in_jwt_payload_are_refused(self) -> None:
        header_json = _valid_header_json()
        base = (
            f'"iss":"{_ISSUER}","aud":"{_CLIENT_ID}","sub":"{_SUBJECT}",'
            f'"nonce":"{_NONCE}","iat":{_FIXED_NOW},"exp":{_FUTURE_EXP}'
        )
        duplicate_payloads = {
            "split_brain_sub": (
                f'{{"sub":"{_VICTIM_SUBJECT}","sub":"{_SUBJECT}",'
                f'"iss":"{_ISSUER}","aud":"{_CLIENT_ID}",'
                f'"nonce":"{_NONCE}","iat":{_FIXED_NOW},"exp":{_FUTURE_EXP}}}'
            ),
            "unicode_escaped_split_brain_sub": (
                f'{{"sub":"{_VICTIM_SUBJECT}","\\u0073ub":"{_SUBJECT}",'
                f'"iss":"{_ISSUER}","aud":"{_CLIENT_ID}",'
                f'"nonce":"{_NONCE}","iat":{_FIXED_NOW},"exp":{_FUTURE_EXP}}}'
            ),
            "dup_iss": (
                f'{{"iss":"https://evil.example.edu",{base}}}'
            ),
            "dup_aud": (
                f'{{"aud":"foreign-fictional-client",{base}}}'
            ),
            "dup_azp": (
                f'{{{base},"azp":"foreign-fictional-client","azp":"{_CLIENT_ID}"}}'
            ),
            "dup_exp_expired_then_future": (
                f'{{"exp":{_EXPIRED_EXP},{base}}}'
            ),
            "dup_nonce": (
                f'{{"nonce":"captured-other-nonce",{base}}}'
            ),
            "dup_iat": (
                f'{{"iat":{_EXPIRED_EXP},{base}}}'
            ),
            "dup_nbf": (
                f'{{{base},"nbf":{_EXPIRED_EXP},"nbf":{_FIXED_NOW}}}'
            ),
            "dup_email": (
                f'{{{base},"email":"victim@example.edu","email":"attacker@example.edu"}}'
            ),
            "dup_nested_object": (
                f'{{{base},"profile":{{"role":"viewer","role":"admin"}}}}'
            ),
            "dup_nested_array_object": (
                f'{{{base},"grants":[{{"scope":"read","scope":"write"}}]}}'
            ),
            "dup_non_ascii_escaped_key": (
                f'{{{base},"caf\\u00e9":"a","caf\u00e9":"b"}}'
            ),
        }
        for case, payload_json in duplicate_payloads.items():
            with self.subTest(case=case):
                token = _mint_raw_token(header_json, payload_json)
                self.assertIsNone(self._assert_signed_and_validate(token))

    def test_non_finite_constants_and_overflow_in_jwt_are_refused(self) -> None:
        header_json = _valid_header_json()
        valid_payload = "{" + _valid_claims_fields() + "}"
        non_finite_literals = ("NaN", "Infinity", "-Infinity", "1e309", "-1e309")

        for literal in non_finite_literals:
            with self.subTest(where="jwt_header_top", literal=literal):
                bad_hdr = (
                    f'{{"alg":"RS256","typ":"JWT","kid":"{_KID}","extra":{literal}}}'
                )
                self.assertIsNone(
                    self._assert_signed_and_validate(
                        _mint_raw_token(bad_hdr, valid_payload)
                    )
                )

            with self.subTest(where="jwt_header_nested", literal=literal):
                bad_hdr = (
                    f'{{"alg":"RS256","typ":"JWT","kid":"{_KID}",'
                    f'"meta":{{"n":{literal}}}}}'
                )
                self.assertIsNone(
                    self._assert_signed_and_validate(
                        _mint_raw_token(bad_hdr, valid_payload)
                    )
                )

            with self.subTest(where="jwt_payload_exp", literal=literal):
                bad_pay = (
                    f'{{"iss":"{_ISSUER}","aud":"{_CLIENT_ID}","sub":"{_SUBJECT}",'
                    f'"nonce":"{_NONCE}","iat":{_FIXED_NOW},"exp":{literal}}}'
                )
                self.assertIsNone(
                    self._assert_signed_and_validate(
                        _mint_raw_token(header_json, bad_pay)
                    )
                )

            for claim in ("iat", "nbf", "auth_time"):
                with self.subTest(where=f"jwt_payload_{claim}", literal=literal):
                    bad_pay = (
                        f'{{"iss":"{_ISSUER}","aud":"{_CLIENT_ID}","sub":"{_SUBJECT}",'
                        f'"nonce":"{_NONCE}","exp":{_FUTURE_EXP},"{claim}":{literal}}}'
                    )
                    self.assertIsNone(
                        self._assert_signed_and_validate(
                            _mint_raw_token(header_json, bad_pay)
                        )
                    )

            with self.subTest(where="jwt_payload_nested", literal=literal):
                bad_pay = (
                    f'{{{_valid_claims_fields()},"meta":{{"scores":[{literal}]}}}}'
                )
                self.assertIsNone(
                    self._assert_signed_and_validate(
                        _mint_raw_token(header_json, bad_pay)
                    )
                )

    def test_deeply_nested_json_in_jwt_header_and_payload_returns_none(self) -> None:
        header_json = _valid_header_json()
        valid_payload = "{" + _valid_claims_fields() + "}"
        deep_array = "[" * 10_000 + "]" * 10_000
        deep_object = '{"a":' * 10_000 + "1" + "}" * 10_000

        cases = {
            "header_deep_array": (deep_array, valid_payload),
            "header_deep_object": (deep_object, valid_payload),
            "header_wrapped_deep_array": (
                f'{{"alg":"RS256","typ":"JWT","kid":"{_KID}","x":{deep_array}}}',
                valid_payload,
            ),
            "payload_deep_array": (header_json, deep_array),
            "payload_deep_object": (header_json, deep_object),
            "payload_wrapped_deep_object": (
                header_json,
                f'{{{_valid_claims_fields()},"x":{deep_object}}}',
            ),
        }
        for case, (hdr, pay) in cases.items():
            with self.subTest(case=case):
                token = _mint_raw_token(hdr, pay)
                self.assertIsNone(self._assert_signed_and_validate(token))

    def test_json_nesting_depth_boundary_and_string_delimiters_in_jwt(self) -> None:
        max_depth = oidc._MAX_JSON_DEPTH
        header_json = _valid_header_json()
        valid_payload = "{" + _valid_claims_fields() + "}"

        # Exact boundary: outer object is depth 1, inner nesting adds (max_depth - 1).
        inner_ok_array = "[" * (max_depth - 1) + "]" * (max_depth - 1)
        inner_ok_obj = '{"a":' * (max_depth - 1) + "1" + "}" * (max_depth - 1)
        inner_over_array = "[" * max_depth + "]" * max_depth
        inner_over_obj = '{"a":' * max_depth + "1" + "}" * max_depth

        # Control: depth == _MAX_JSON_DEPTH is accepted in header and payload.
        for case, hdr, pay in (
            (
                "header_at_limit_array",
                f'{{"alg":"RS256","typ":"JWT","kid":"{_KID}","x":{inner_ok_array}}}',
                valid_payload,
            ),
            (
                "payload_at_limit_array",
                header_json,
                f'{{{_valid_claims_fields()},"x":{inner_ok_array}}}',
            ),
            (
                "payload_at_limit_object",
                header_json,
                f'{{{_valid_claims_fields()},"x":{inner_ok_obj}}}',
            ),
        ):
            with self.subTest(control=case):
                self.assertEqual(
                    self._assert_signed_and_validate(_mint_raw_token(hdr, pay)),
                    _SUBJECT,
                )

        # Control: braces/brackets and escaped quotes inside JSON strings do NOT trip depth check.
        string_delimiters_payload = json.dumps(
            {
                "iss": _ISSUER,
                "aud": _CLIENT_ID,
                "sub": _SUBJECT,
                "nonce": _NONCE,
                "iat": _FIXED_NOW,
                "exp": _FUTURE_EXP,
                "braces": "{" * 200 + "[" * 200,
                "escaped_quotes": '"{' * 200 + '"[' * 200,
                "trailing_backslash": "\\" + "{" * 200,
            },
            separators=(",", ":"),
        )
        string_delimiters_header = json.dumps(
            {
                "alg": "RS256",
                "typ": "JWT",
                "kid": _KID,
                "note": '"{[' * 200 + "\\",
            },
            separators=(",", ":"),
        )
        self.assertEqual(
            self._assert_signed_and_validate(
                _mint_raw_token(string_delimiters_header, string_delimiters_payload)
            ),
            _SUBJECT,
        )

        # Over limit: depth == _MAX_JSON_DEPTH + 1 is refused in header and payload,
        # including right after a string ending in an escaped backslash (`\\"`).
        over_cases = {
            "header_over_limit_array": (
                f'{{"alg":"RS256","typ":"JWT","kid":"{_KID}","x":{inner_over_array}}}',
                valid_payload,
            ),
            "header_over_limit_object": (
                f'{{"alg":"RS256","typ":"JWT","kid":"{_KID}","x":{inner_over_obj}}}',
                valid_payload,
            ),
            "payload_over_limit_array": (
                header_json,
                f'{{{_valid_claims_fields()},"x":{inner_over_array}}}',
            ),
            "payload_over_limit_object": (
                header_json,
                f'{{{_valid_claims_fields()},"x":{inner_over_obj}}}',
            ),
            "payload_after_escaped_backslash_over_limit": (
                header_json,
                f'{{{_valid_claims_fields()},"s":"\\\\","x":{inner_over_array}}}',
            ),
        }
        for case, (hdr, pay) in over_cases.items():
            with self.subTest(refusal=case):
                self.assertIsNone(
                    self._assert_signed_and_validate(_mint_raw_token(hdr, pay))
                )


class OidcProviderDocumentStrictJsonTest(unittest.TestCase):
    """Strict JSON enforcement in `_fetch`, `discover`, `exchange_code`, `fetch_jwks`, and routes."""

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
        os.environ["SPINE_OIDC_REDIRECT_URI"] = (
            "https://console.example.edu/api/console/session/oidc/callback"
        )
        os.environ["SPINE_SESSION_SECRET"] = _SESSION_SECRET
        os.environ["SPINE_TENANT_ID"] = _TENANT_ID

        self.prov = oidc.Provider(
            issuer=_ISSUER,
            client_id=_CLIENT_ID,
            client_secret=_CLIENT_SECRET,
        )
        self.transport = _InProcessProviderTransport(_ISSUER)
        self.valid_token = _mint_raw_token(
            _valid_header_json(),
            "{" + _valid_claims_fields(issuer=_ISSUER, nonce=_NONCE) + "}",
        )
        self.transport.default_id_token = self.valid_token

        opener_patch = mock.patch.object(
            oidc._OPENER, "open", side_effect=self.transport.open
        )
        opener_patch.start()
        self.addCleanup(opener_patch.stop)

    def _valid_discovery_doc(self) -> dict:
        return {
            "issuer": _ISSUER,
            "authorization_endpoint": f"{_ISSUER}/authorize",
            "token_endpoint": f"{_ISSUER}/token",
            "jwks_uri": f"{_ISSUER}/jwks",
            "token_endpoint_auth_methods_supported": ["client_secret_basic"],
        }

    def _mint_flow_cookie(self) -> str:
        return session._mint_flow(_STATE, _NONCE, now=_FIXED_NOW)

    def _call_oidc_callback(self) -> None:
        req = _make_request(
            "/api/console/session/oidc/callback",
            f"code=fictional-code&state={_STATE}".encode("ascii"),
        )
        flow = self._mint_flow_cookie()
        with (
            mock.patch.object(session.time, "time", return_value=_FIXED_NOW),
            mock.patch.object(session, "_conn", side_effect=_forbid_db) as conn_mock,
            self.assertLogs(session._LOG, level="WARNING"),
            self.assertRaises(HTTPException) as ctx,
        ):
            session.oidc_callback(
                req, code="fictional-code", state=_STATE, flow=flow
            )
        self.assertEqual(ctx.exception.status_code, 401)
        self.assertEqual(ctx.exception.detail, session._oidc_refused().detail)
        conn_mock.assert_not_called()

    def _assert_all_answers_closed(self) -> None:
        self.assertTrue(
            all(ans.closed for ans in self.transport.answers),
            "every HTTP answer opened by _fetch must be closed on strict JSON refusal",
        )

    def test_valid_discovery_token_and_jwks_documents_are_accepted(self) -> None:
        doc = oidc.discover(_ISSUER)
        self.assertEqual(doc["issuer"], _ISSUER)
        raw_token = oidc.exchange_code(
            doc,
            self.prov,
            code="fictional-code",
            redirect_uri="https://console.example.edu/api/console/session/oidc/callback",
        )
        self.assertEqual(raw_token, self.valid_token)
        keys = oidc.fetch_jwks(doc)
        self.assertEqual(len(keys), 1)
        self.assertEqual(
            oidc.validate_id_token(
                raw_token,
                prov=self.prov,
                keys=keys,
                nonce=_NONCE,
                now=_FIXED_NOW,
            ),
            _SUBJECT,
        )
        self._assert_all_answers_closed()

    def test_duplicate_keys_in_discovery_document_are_refused(self) -> None:
        iss = _ISSUER
        base = (
            f'"issuer":"{iss}",'
            f'"authorization_endpoint":"{iss}/authorize",'
            f'"token_endpoint":"{iss}/token",'
            f'"jwks_uri":"{iss}/jwks"'
        )
        bad_docs = {
            "dup_issuer": f'{{"issuer":"https://evil.example.edu",{base}}}',
            "dup_unicode_escaped_issuer": (
                f'{{"\\u0069ssuer":"https://evil.example.edu",{base}}}'
            ),
            "dup_jwks_uri": f'{{"jwks_uri":"https://evil.example.edu/jwks",{base}}}',
            "dup_authorization_endpoint": (
                f'{{"authorization_endpoint":"https://evil.example.edu/auth",{base}}}'
            ),
            "dup_token_endpoint": (
                f'{{"token_endpoint":"https://evil.example.edu/token",{base}}}'
            ),
            "dup_nested_object": (
                f'{{{base},"mtls_endpoint_aliases":'
                f'{{"token_endpoint":"https://evil.example.edu/t",'
                f'"token_endpoint":"{iss}/token"}}}}'
            ),
        }
        for case, raw in bad_docs.items():
            with self.subTest(case=case):
                self.transport.raw_overrides["/.well-known/openid-configuration"] = (
                    raw.encode("utf-8")
                )
                with self.assertRaises(ValueError) as ctx:
                    oidc.discover(iss)
                self.assertNotIsInstance(ctx.exception, oidc.IssuerMismatch)

                req = _make_request("/api/console/session/oidc/start")
                with (
                    mock.patch.object(session, "_conn", side_effect=_forbid_db),
                    self.assertLogs(session._LOG, level="ERROR"),
                    self.assertRaises(HTTPException) as route_ctx,
                ):
                    session.oidc_start(req)
                self.assertEqual(route_ctx.exception.status_code, 503)
                self.assertEqual(
                    route_ctx.exception.detail, session._idp_unreachable().detail
                )
        self._assert_all_answers_closed()

    def test_duplicate_keys_in_token_endpoint_response_are_refused(self) -> None:
        doc = self._valid_discovery_doc()
        bad_responses = {
            "dup_id_token": (
                f'{{"id_token":"evil.fake.token","id_token":"{self.valid_token}",'
                f'"token_type":"Bearer"}}'
            ),
            "dup_nested_metadata": (
                f'{{"id_token":"{self.valid_token}","token_type":"Bearer",'
                f'"meta":{{"a":1,"a":2}}}}'
            ),
        }
        for case, raw in bad_responses.items():
            with self.subTest(case=case):
                self.transport.raw_overrides["/token"] = raw.encode("utf-8")
                with self.assertRaises(ValueError):
                    oidc.exchange_code(
                        doc,
                        self.prov,
                        code="fictional-code",
                        redirect_uri="https://console.example.edu/api/console/session/oidc/callback",
                    )
                self._call_oidc_callback()
        self._assert_all_answers_closed()

    def test_duplicate_keys_in_jwks_document_are_refused(self) -> None:
        doc = self._valid_discovery_doc()
        n_b64 = _int_b64u(_N)
        e_b64 = _int_b64u(_E)
        valid_jwk = (
            f'{{"kty":"RSA","use":"sig","alg":"RS256",'
            f'"kid":"{_KID}","n":"{n_b64}","e":"{e_b64}"}}'
        )
        bad_jwks = {
            "dup_top_level_keys": f'{{"keys":[],"keys":[{valid_jwk}]}}',
            "dup_jwk_kid": (
                f'{{"keys":[{{"kty":"RSA","kid":"other-key","kid":"{_KID}",'
                f'"n":"{n_b64}","e":"{e_b64}"}}]}}'
            ),
            "dup_jwk_n": (
                f'{{"keys":[{{"kty":"RSA","kid":"{_KID}",'
                f'"n":"AAAA","n":"{n_b64}","e":"{e_b64}"}}]}}'
            ),
            "dup_jwk_e": (
                f'{{"keys":[{{"kty":"RSA","kid":"{_KID}",'
                f'"n":"{n_b64}","e":"AQAB","e":"{e_b64}"}}]}}'
            ),
            "dup_jwk_nested_object": (
                f'{{"keys":[{{"kty":"RSA","kid":"{_KID}","n":"{n_b64}","e":"{e_b64}",'
                f'"ext":{{"x":1,"x":2}}}}]}}'
            ),
        }
        for case, raw in bad_jwks.items():
            with self.subTest(case=case):
                self.transport.raw_overrides["/jwks"] = raw.encode("utf-8")
                with self.assertRaises(ValueError):
                    oidc.fetch_jwks(doc)
                self._call_oidc_callback()
        self._assert_all_answers_closed()

    def test_non_finite_constants_and_overflow_in_provider_documents_are_refused(
        self,
    ) -> None:
        iss = _ISSUER
        doc = self._valid_discovery_doc()
        n_b64 = _int_b64u(_N)
        e_b64 = _int_b64u(_E)
        non_finite_literals = ("NaN", "Infinity", "-Infinity", "1e309", "-1e309")

        for literal in non_finite_literals:
            with self.subTest(doc="discovery", literal=literal):
                self.transport.raw_overrides["/.well-known/openid-configuration"] = (
                    f'{{"issuer":"{iss}",'
                    f'"authorization_endpoint":"{iss}/authorize",'
                    f'"token_endpoint":"{iss}/token",'
                    f'"jwks_uri":"{iss}/jwks",'
                    f'"timeout_hint":{literal}}}'
                ).encode("utf-8")
                with self.assertRaises(ValueError):
                    oidc.discover(iss)
                self.transport.raw_overrides.pop(
                    "/.well-known/openid-configuration", None
                )

            with self.subTest(doc="token_response", literal=literal):
                self.transport.raw_overrides["/token"] = (
                    f'{{"id_token":"{self.valid_token}","token_type":"Bearer",'
                    f'"expires_in":{literal}}}'
                ).encode("utf-8")
                with self.assertRaises(ValueError):
                    oidc.exchange_code(
                        doc,
                        self.prov,
                        code="fictional-code",
                        redirect_uri="https://console.example.edu/api/console/session/oidc/callback",
                    )
                self.transport.raw_overrides.pop("/token", None)

            with self.subTest(doc="jwks", literal=literal):
                self.transport.raw_overrides["/jwks"] = (
                    f'{{"keys":[{{"kty":"RSA","kid":"{_KID}",'
                    f'"n":"{n_b64}","e":"{e_b64}","exp":{literal}}}]}}'
                ).encode("utf-8")
                with self.assertRaises(ValueError):
                    oidc.fetch_jwks(doc)
                self.transport.raw_overrides.pop("/jwks", None)
        self._assert_all_answers_closed()

    def test_oidc_callback_refuses_split_brain_signed_id_token_before_db(self) -> None:
        split_brain_payload = (
            f'{{"sub":"{_VICTIM_SUBJECT}","sub":"{_SUBJECT}",'
            f'"iss":"{_ISSUER}","aud":"{_CLIENT_ID}",'
            f'"nonce":"{_NONCE}","iat":{_FIXED_NOW},"exp":{_FUTURE_EXP}}}'
        )
        split_token = _mint_raw_token(_valid_header_json(), split_brain_payload)
        self.transport.default_id_token = split_token
        self._call_oidc_callback()
        self._assert_all_answers_closed()

    def test_deeply_nested_provider_documents_raise_value_error_and_close(self) -> None:
        iss = _ISSUER
        doc = self._valid_discovery_doc()
        deep_payloads = {
            "deep_array": ("[" * 10_000 + "]" * 10_000).encode("utf-8"),
            "deep_object": ('{"a":' * 10_000 + "1" + "}" * 10_000).encode("utf-8"),
        }
        for name, raw in deep_payloads.items():
            self.assertLess(len(raw), oidc.MAX_DOCUMENT_BYTES)

            with self.subTest(doc="discovery", shape=name):
                self.transport.raw_overrides["/.well-known/openid-configuration"] = raw
                with self.assertRaises(ValueError) as ctx:
                    oidc.discover(iss)
                self.assertNotIsInstance(ctx.exception, oidc.IssuerMismatch)
                self.transport.raw_overrides.pop(
                    "/.well-known/openid-configuration", None
                )

            with self.subTest(doc="token_response", shape=name):
                self.transport.raw_overrides["/token"] = raw
                with self.assertRaises(ValueError):
                    oidc.exchange_code(
                        doc,
                        self.prov,
                        code="fictional-code",
                        redirect_uri="https://console.example.edu/api/console/session/oidc/callback",
                    )
                self.transport.raw_overrides.pop("/token", None)

            with self.subTest(doc="jwks", shape=name):
                self.transport.raw_overrides["/jwks"] = raw
                with self.assertRaises(ValueError):
                    oidc.fetch_jwks(doc)
                self.transport.raw_overrides.pop("/jwks", None)
        self._assert_all_answers_closed()

    def test_oidc_callback_refuses_deeply_nested_id_token_before_db(self) -> None:
        deep_array = "[" * 10_000 + "]" * 10_000
        deep_object = '{"a":' * 10_000 + "1" + "}" * 10_000
        valid_payload = "{" + _valid_claims_fields(issuer=_ISSUER, nonce=_NONCE) + "}"
        tokens = {
            "deep_array_header": _mint_raw_token(deep_array, valid_payload),
            "deep_array_payload": _mint_raw_token(_valid_header_json(), deep_array),
            "deep_object_payload": _mint_raw_token(_valid_header_json(), deep_object),
        }
        for case, token in tokens.items():
            with self.subTest(case=case):
                token_body = json.dumps(
                    {
                        "access_token": "fictional-access-token",
                        "token_type": "Bearer",
                        "id_token": token,
                    }
                ).encode("utf-8")
                self.assertLess(len(token_body), oidc.MAX_DOCUMENT_BYTES)
                self.transport.raw_overrides["/token"] = token_body
                self._call_oidc_callback()
                self.transport.raw_overrides.pop("/token", None)
        self._assert_all_answers_closed()

    def test_provider_document_nesting_depth_boundary_and_string_delimiters(
        self,
    ) -> None:
        max_depth = oidc._MAX_JSON_DEPTH
        iss = _ISSUER
        doc = self._valid_discovery_doc()
        inner_ok = "[" * (max_depth - 1) + "]" * (max_depth - 1)
        inner_over = "[" * max_depth + "]" * max_depth

        # Control: depth == _MAX_JSON_DEPTH and string values packed with delimiters pass.
        ok_disc = (
            f'{{"issuer":"{iss}",'
            f'"authorization_endpoint":"{iss}/authorize",'
            f'"token_endpoint":"{iss}/token",'
            f'"jwks_uri":"{iss}/jwks",'
            f'"note":"' + '{\\"[' * 100 + '\\\\",'
            f'"nested":{inner_ok}}}'
        ).encode("utf-8")
        self.transport.raw_overrides["/.well-known/openid-configuration"] = ok_disc
        parsed = oidc.discover(iss)
        self.assertEqual(parsed["issuer"], iss)
        self.transport.raw_overrides.pop("/.well-known/openid-configuration", None)

        # Over limit (depth == _MAX_JSON_DEPTH + 1) across discovery, token, and JWKS.
        over_disc = (
            f'{{"issuer":"{iss}",'
            f'"authorization_endpoint":"{iss}/authorize",'
            f'"token_endpoint":"{iss}/token",'
            f'"jwks_uri":"{iss}/jwks",'
            f'"s":"\\\\","nested":{inner_over}}}'
        ).encode("utf-8")
        self.transport.raw_overrides["/.well-known/openid-configuration"] = over_disc
        with self.assertRaises(ValueError) as ctx:
            oidc.discover(iss)
        self.assertNotIsInstance(ctx.exception, oidc.IssuerMismatch)
        self.transport.raw_overrides.pop("/.well-known/openid-configuration", None)

        over_tok = (
            f'{{"id_token":"{self.valid_token}","token_type":"Bearer",'
            f'"s":"\\\\","nested":{inner_over}}}'
        ).encode("utf-8")
        self.transport.raw_overrides["/token"] = over_tok
        with self.assertRaises(ValueError):
            oidc.exchange_code(
                doc,
                self.prov,
                code="fictional-code",
                redirect_uri="https://console.example.edu/api/console/session/oidc/callback",
            )
        self._call_oidc_callback()
        self.transport.raw_overrides.pop("/token", None)

        over_jwks = (
            f'{{"keys":[],"s":"\\\\","nested":{inner_over}}}'
        ).encode("utf-8")
        self.transport.raw_overrides["/jwks"] = over_jwks
        with self.assertRaises(ValueError):
            oidc.fetch_jwks(doc)
        self._call_oidc_callback()
        self.transport.raw_overrides.pop("/jwks", None)
        self._assert_all_answers_closed()


if __name__ == "__main__":
    unittest.main()
