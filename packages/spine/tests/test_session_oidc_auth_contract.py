"""Zero-database auth contract witness for `api/session.py`, `api/oidc.py`, and `reasons.py`.

Covers seven failure modes (F1-F7) without PostgreSQL, `db_util`, `psycopg`, `app.py`, or
`TestClient`:

- F1: Session HMAC verification, tamper/dot-count/key-rotation/expiry, non-ASCII and
  surrogate totality across BOTH `msg` and `sig` halves (including real Starlette
  `Request` `latin-1` `Cookie` headers), blank/invisible `SPINE_SESSION_SECRET` fallback
  to a 32-byte ephemeral secret + warning without echoing the secret, and unique `sid`
  per `mint_token`.
- F2: Session <-> OIDC flow cookie cross-type isolation (`_read_flow`, `_session_id`,
  `require_operator`) and expired/malformed flow refusal.
- F3: OIDC `validate_id_token` Core s3.1.3.7 `azp` rules, `sub` visibility floor, exact
  trailing-slash `iss`, malformed segments / non-dict JSON, and non-string / non-ASCII /
  surrogate `nonce` handling (expiry arithmetic is covered by `test_oidc_expiry.py` and
  not duplicated here).
- F4: OIDC `_select_key` (`kid` matching / omission ambiguity) and `_rs256_ok` (`kty`,
  `<2048`-bit modulus, `e < 3` / even `e`, length checks, non-canonical `s >= n`, and
  genuine `_rs256_sign` positive control).
- F5: OIDC `provider()`, `required()`, `_assert_reachable()`, and `authorization_url()`
  configuration posture, loopback HTTP gating, and `?` vs `&` query composition.
- F6: Pre-DB fail-closed gates (`require_operator`, `login`, `oidc_start`, `oidc_callback`,
  `logout` with `session._conn` and `oidc.discover` poisoned) and `_set_session_cookie`
  token-based `Set-Cookie` attribute verification.
- F7: `oidc.ct_eq` totality on non-ASCII + surrogates, `session.storable_text` / `LoginIn`
  refusal of NUL and lone surrogates + `extra="forbid"`, and `reasons.has_visible_character`
  D-078 visibility floor.

Explicit out-of-scope limits (require a live database or HTTP server and are witnessed by
the DB-backed suites `test_session.py`, `test_session_oidc.py`, and `test_session_ends.py`
rather than here):
- PostgreSQL lookups in `_resolve_operator`, `_session_is_open`, `_resolve_by_subject`,
  and SQL `crypt()` password verification in `login` (`test_session.py`,
  `test_session_oidc.py`).
- Persistence of ended sessions in `spine.operator_session_ends` during `logout`
  (`test_session_ends.py`).
- Full end-to-end `oidc_callback` directory seating and live socket I/O in `oidc._fetch`,
  `oidc.discover`, `oidc.exchange_code`, and `oidc.fetch_jwks` (`test_session_oidc.py`).

Fictional data only (`example.edu`, `idp.example.edu`, `console.example.edu`).
"""
from __future__ import annotations

import hashlib
import json
import os
import unittest
import urllib.parse
import uuid
from unittest import mock

from fastapi import HTTPException, Response
from pydantic import ValidationError
from starlette.requests import Request

from packages.spine import reasons
from packages.spine.api import oidc, session
from packages.spine.tests.oidc_expiry_rsa import (
    _E,
    _N,
    _b64u,
    _int_b64u,
    _rs256_sign,
)

_FIXED_NOW = 1_700_000_000
_ISSUER = "https://idp.example.edu"
_CLIENT_ID = "libration-console-sandbox"
_CLIENT_SECRET = "fictional-oidc-client-secret"
_SESSION_SECRET = "fictional-session-secret"
_SUBJECT = "meridian|00000000-fictional-subject-0001"
_KID = "fictional-idp-key-1"
_NONCE = "fictional-auth-nonce"
_TENANT_ID = "11111111-1111-4111-8111-111111111111"
_OTHER_TENANT_ID = "33333333-3333-4333-8333-333333333333"
_OPERATOR_ID = "a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d"
_SHA256_DIGEST_INFO = bytes.fromhex("3031300d060960864801650304020105000420")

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

_NON_ASCII_AND_SURROGATES = (
    "caf\xe9",
    "\u2620",
    "\ud800",
    "\udc00",
    "\udc80",
    "\udfff",
)


def _make_request(
    *,
    scheme: str = "https",
    path: str = "/api/console/session/whoami",
    cookie_bytes: bytes | None = None,
    query_string: bytes = b"",
) -> Request:
    """Build a real Starlette Request with an explicit ASGI scope."""
    headers: list[tuple[bytes, bytes]] = []
    if cookie_bytes is not None:
        headers.append((b"cookie", cookie_bytes))
    port = 443 if scheme == "https" else 80
    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "GET",
        "scheme": scheme,
        "path": path,
        "raw_path": path.encode("ascii"),
        "query_string": query_string,
        "headers": headers,
        "server": ("console.example.edu", port),
    }
    return Request(scope)


def _parse_set_cookie(header: str) -> tuple[str, str, dict[str, str | bool]]:
    """Token-based Set-Cookie parser returning (name, value, attributes)."""
    parts = [segment.strip() for segment in header.split(";") if segment.strip()]
    name, sep, value = parts[0].partition("=")
    if not sep:
        raise AssertionError(f"Malformed Set-Cookie pair: {parts[0]!r}")
    value = value.strip()
    if len(value) >= 2 and value[0] == '"' and value[-1] == '"':
        value = value[1:-1]
    attrs: dict[str, str | bool] = {}
    for token in parts[1:]:
        if "=" in token:
            k, _, v = token.partition("=")
            attrs[k.strip().lower()] = v.strip()
        else:
            attrs[token.lower()] = True
    return name.strip(), value, attrs


def _sign_raw_payload(payload_bytes: bytes) -> str:
    msg = session._b64e(payload_bytes)
    return f"{msg}.{session._sign(msg)}"


def _build_em(signing_input: bytes, k: int) -> bytes:
    digest_info = _SHA256_DIGEST_INFO + hashlib.sha256(signing_input).digest()
    return b"\x00\x01" + b"\xff" * (k - len(digest_info) - 3) + b"\x00" + digest_info


def _mint_id_token(
    *,
    header: dict | None = None,
    claims: dict | None = None,
    issuer: str = _ISSUER,
    aud: object = _CLIENT_ID,
    azp: object = ...,
    sub: object = _SUBJECT,
    nonce: object = _NONCE,
    kid: object = _KID,
    alg: str = "RS256",
    exp: int = _FIXED_NOW + 300,
) -> str:
    hdr = {"alg": alg, "typ": "JWT"}
    if kid is not None:
        hdr["kid"] = kid
    if header is not None:
        hdr = header
    body: dict = {
        "iss": issuer,
        "aud": aud,
        "sub": sub,
        "nonce": nonce,
        "iat": _FIXED_NOW,
        "exp": exp,
    }
    if azp is not ...:
        body["azp"] = azp
    if claims is not None:
        body = claims
    hdr_b64 = _b64u(json.dumps(hdr, separators=(",", ":")).encode("utf-8"))
    body_b64 = _b64u(json.dumps(body, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{hdr_b64}.{body_b64}".encode("ascii")
    return f"{hdr_b64}.{body_b64}.{_b64u(_rs256_sign(signing_input))}"


def _forbid_call(label: str):
    def _boom(*_args, **_kwargs):
        raise AssertionError(f"forbidden call reached: {label}")
    return _boom


class _BaseAuthContractTest(unittest.TestCase):
    """Isolate auth environment variables and ephemeral-secret process globals."""

    def setUp(self) -> None:
        saved_env = {k: os.environ.get(k) for k in _ENV_KEYS}
        saved_ephemeral = session._EPHEMERAL_SECRET
        saved_warned = session._BLANK_SECRET_WARNED

        def _restore() -> None:
            for k, val in saved_env.items():
                if val is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = val
            session._EPHEMERAL_SECRET = saved_ephemeral
            session._BLANK_SECRET_WARNED = saved_warned

        self.addCleanup(_restore)
        for k in _ENV_KEYS:
            os.environ.pop(k, None)
        os.environ["SPINE_SESSION_SECRET"] = _SESSION_SECRET
        os.environ["SPINE_TENANT_ID"] = _TENANT_ID
        session._EPHEMERAL_SECRET = None
        session._BLANK_SECRET_WARNED = False

    def _configure_oidc(self, *, issuer: str = _ISSUER, required: str | None = None) -> None:
        os.environ["SPINE_OIDC_ISSUER"] = issuer
        os.environ["SPINE_OIDC_CLIENT_ID"] = _CLIENT_ID
        os.environ["SPINE_OIDC_CLIENT_SECRET"] = _CLIENT_SECRET
        if required is not None:
            os.environ["SPINE_OIDC_REQUIRED"] = required

    def _assert_session_cookie_cleared(self, resp: Response) -> None:
        raw_header = resp.headers.get("set-cookie")
        self.assertIsNotNone(raw_header)
        name, value, attrs = _parse_set_cookie(raw_header)
        self.assertEqual(name, session.SESSION_COOKIE)
        self.assertEqual(value, "")
        self.assertEqual(attrs.get("max-age"), "0")
        self.assertEqual(attrs.get("path"), "/")


class SessionTokenContractTest(_BaseAuthContractTest):
    """F1: Session HMAC verification, non-ASCII/surrogate totality, secrets, and `sid`."""

    def test_verify_token_accepts_valid_and_refuses_expired_at_clock_boundary(self) -> None:
        token = session.mint_token(_OPERATOR_ID, _TENANT_ID, now=_FIXED_NOW)
        with mock.patch.object(session.time, "time", return_value=_FIXED_NOW):
            payload = session._verify_token(token)
        self.assertIsNotNone(payload)
        self.assertEqual(payload["op"], _OPERATOR_ID)
        self.assertEqual(payload["tid"], _TENANT_ID)
        self.assertEqual(payload["iat"], _FIXED_NOW)
        self.assertEqual(payload["exp"], _FIXED_NOW + session.SESSION_TTL_SECONDS)

        with mock.patch.object(
            session.time, "time", return_value=_FIXED_NOW + session.SESSION_TTL_SECONDS
        ):
            self.assertIsNotNone(session._verify_token(token))

        with mock.patch.object(
            session.time, "time", return_value=_FIXED_NOW + session.SESSION_TTL_SECONDS + 1
        ):
            self.assertIsNone(session._verify_token(token))

    def test_verify_token_refuses_tamper_wrong_dots_key_rotation_and_malformed_payload(
        self,
    ) -> None:
        token = session.mint_token(_OPERATOR_ID, _TENANT_ID, now=_FIXED_NOW)
        msg, sig = token.split(".")
        flipped_msg = ("A" if msg[0] != "A" else "B") + msg[1:]
        flipped_sig = ("A" if sig[0] != "A" else "B") + sig[1:]

        with mock.patch.object(session.time, "time", return_value=_FIXED_NOW):
            self.assertIsNone(session._verify_token(f"{flipped_msg}.{sig}"))
            self.assertIsNone(session._verify_token(f"{msg}.{flipped_sig}"))
            for bad_dots in ("", "nodot", f"{msg}.{sig}.extra", ".", ".."):
                with self.subTest(token=bad_dots):
                    self.assertIsNone(session._verify_token(bad_dots))

            # Key rotation invalidates tokens minted under the old secret.
            os.environ["SPINE_SESSION_SECRET"] = "fictional-rotated-session-secret"
            self.assertIsNone(session._verify_token(token))
            os.environ["SPINE_SESSION_SECRET"] = _SESSION_SECRET
            self.assertIsNotNone(session._verify_token(token))

            # Even a genuinely signed invalid base64, invalid UTF-8, non-dict, non-JSON,
            # missing-exp, or non-numeric-exp payload is refused without raising.
            self.assertIsNone(session._verify_token(f"A.{session._sign('A')}"))
            self.assertIsNone(session._verify_token(_sign_raw_payload(b"\xff\xfe")))
            self.assertIsNone(session._verify_token(_sign_raw_payload(b"[1,2,3]")))
            self.assertIsNone(session._verify_token(_sign_raw_payload(b"not-json")))
            self.assertIsNone(session._verify_token(_sign_raw_payload(b'{"op":"x"}')))
            self.assertIsNone(
                session._verify_token(_sign_raw_payload(b'{"op":"x","exp":"bad"}'))
            )

    def test_verify_token_is_total_on_non_ascii_and_surrogates_in_both_halves(self) -> None:
        token = session.mint_token(_OPERATOR_ID, _TENANT_ID, now=_FIXED_NOW)
        valid_msg, valid_sig = token.split(".")
        with mock.patch.object(session.time, "time", return_value=_FIXED_NOW):
            for bad in _NON_ASCII_AND_SURROGATES:
                with self.subTest(position="msg", bad=repr(bad)):
                    self.assertIsNone(session._verify_token(f"{bad}.{valid_sig}"))
                with self.subTest(position="sig", bad=repr(bad)):
                    self.assertIsNone(session._verify_token(f"{valid_msg}.{bad}"))
                with self.subTest(position="both", bad=repr(bad)):
                    self.assertIsNone(session._verify_token(f"{bad}.{bad}"))

    def test_starlette_latin1_cookie_header_never_raises_500_on_guards_or_logout(
        self,
    ) -> None:
        """Regression for live HTTP 500: latin-1 Cookie header with non-ASCII `msg` or `sig`."""
        self._configure_oidc()
        raw_tokens = (
            b"caf\xe9.deadbeef",
            b"deadbeef.caf\xe9",
            b"\xff\xfe.deadbeef",
            b"deadbeef.\xff\xfe",
        )
        with (
            mock.patch.object(
                session, "_conn", side_effect=_forbid_call("session._conn")
            ) as conn_mock,
            mock.patch.object(
                oidc, "discover", side_effect=_forbid_call("oidc.discover")
            ) as discover_mock,
        ):
            for raw in raw_tokens:
                expected_str = raw.decode("latin-1")
                with self.subTest(raw=raw):
                    req = _make_request(
                        cookie_bytes=b"spine_operator_session=" + raw
                    )
                    cookie_val = req.cookies.get(session.SESSION_COOKIE)
                    self.assertEqual(cookie_val, expected_str)
                    with self.assertRaises(HTTPException) as ctx:
                        session.require_operator(session=cookie_val)
                    self.assertEqual(ctx.exception.status_code, 401)
                    self.assertEqual(ctx.exception.detail, session._unwitnessed().detail)

                    flow_req = _make_request(
                        path="/api/console/session/oidc/callback",
                        cookie_bytes=b"spine_oidc_flow=" + raw,
                    )
                    flow_val = flow_req.cookies.get(session.OIDC_FLOW_COOKIE)
                    self.assertEqual(flow_val, expected_str)
                    self.assertIsNone(session._read_flow(flow_val))
                    with self.assertLogs(session._LOG, level="WARNING"):
                        with self.assertRaises(HTTPException) as flow_ctx:
                            session.oidc_callback(
                                flow_req,
                                code="fictional-code",
                                state="fictional-state",
                                flow=flow_val,
                            )
                    self.assertEqual(flow_ctx.exception.status_code, 401)
                    self.assertEqual(flow_ctx.exception.detail, session._oidc_refused().detail)

                    # logout clears cookie safely before reading tenant or opening DB.
                    os.environ.pop("SPINE_TENANT_ID", None)
                    resp = Response()
                    body = session.logout(resp, session=cookie_val)
                    self.assertEqual(body, {"signed_out": True})
                    self._assert_session_cookie_cleared(resp)
                    os.environ["SPINE_TENANT_ID"] = _TENANT_ID

            # Surrogates injected directly into guard / callback / logout entry points.
            for sur in ("\ud800", "\udc00", "\udc80", "\udfff"):
                for crafted in (f"{sur}.deadbeef", f"deadbeef.{sur}"):
                    with self.subTest(surrogate=repr(crafted)):
                        with self.assertRaises(HTTPException) as ctx:
                            session.require_operator(session=crafted)
                        self.assertEqual(ctx.exception.status_code, 401)
                        self.assertEqual(ctx.exception.detail, session._unwitnessed().detail)

                        self.assertIsNone(session._read_flow(crafted))
                        with self.assertLogs(session._LOG, level="WARNING"):
                            with self.assertRaises(HTTPException) as flow_ctx:
                                session.oidc_callback(
                                    _make_request(path="/api/console/session/oidc/callback"),
                                    code="fictional-code",
                                    state="fictional-state",
                                    flow=crafted,
                                )
                        self.assertEqual(flow_ctx.exception.status_code, 401)
                        self.assertEqual(
                            flow_ctx.exception.detail, session._oidc_refused().detail
                        )

                        resp = Response()
                        self.assertEqual(
                            session.logout(resp, session=crafted), {"signed_out": True}
                        )
                        self._assert_session_cookie_cleared(resp)
            conn_mock.assert_not_called()
            discover_mock.assert_not_called()

    def test_blank_or_invisible_session_secret_uses_ephemeral_key_and_warns_once(
        self,
    ) -> None:
        for blank in ("   ", "\t\n", "\u200b", "\ufeff", "\u200d"):
            with self.subTest(secret=repr(blank)):
                session._EPHEMERAL_SECRET = None
                session._BLANK_SECRET_WARNED = False
                os.environ["SPINE_SESSION_SECRET"] = blank

                with self.assertLogs(session._LOG, level="WARNING") as logs:
                    key1 = session._secret()
                self.assertEqual(len(key1), 32)
                self.assertEqual(key1, session._EPHEMERAL_SECRET)
                self.assertNotEqual(key1, blank.encode("utf-8"))
                self.assertTrue(session._BLANK_SECRET_WARNED)
                self.assertEqual(len(logs.records), 1)
                self.assertEqual(logs.records[0].getMessage(), session._BLANK_SECRET_WARNING)
                self.assertNotIn(blank, logs.records[0].getMessage())

                # Second call reuses the same ephemeral key and does not re-warn.
                with self.assertNoLogs(session._LOG, level="WARNING"):
                    key2 = session._secret()
                self.assertEqual(key1, key2)

        # Unset secret emits the unset warning (not the blank-secret warning).
        session._EPHEMERAL_SECRET = None
        session._BLANK_SECRET_WARNED = False
        os.environ.pop("SPINE_SESSION_SECRET", None)
        with self.assertLogs(session._LOG, level="WARNING") as unset_logs:
            unset_key = session._secret()
        self.assertEqual(len(unset_key), 32)
        self.assertIn("SPINE_SESSION_SECRET is unset", unset_logs.records[0].getMessage())
        self.assertFalse(session._BLANK_SECRET_WARNED)

        # A secret with a visible character is used byte-for-byte without ephemeral fallback.
        os.environ["SPINE_SESSION_SECRET"] = "fictional-visible-secret "
        self.assertEqual(session._secret(), b"fictional-visible-secret ")

    def test_mint_token_generates_unique_valid_uuid_sid_each_call(self) -> None:
        tokens = [
            session.mint_token(_OPERATOR_ID, _TENANT_ID, now=_FIXED_NOW) for _ in range(5)
        ]
        sids = []
        with mock.patch.object(session.time, "time", return_value=_FIXED_NOW):
            for tok in tokens:
                payload = session._verify_token(tok)
                self.assertIsNotNone(payload)
                sid = session._session_id(payload)
                self.assertIsNotNone(sid)
                self.assertEqual(str(uuid.UUID(sid)), sid)
                sids.append(sid)
        self.assertEqual(len(set(sids)), 5)


class SessionFlowIsolationContractTest(_BaseAuthContractTest):
    """F2: Session <-> OIDC flow cross-type cookie isolation and malformed flow rejection."""

    def test_session_cookie_and_flow_cookie_are_strictly_isolated(self) -> None:
        session_token = session.mint_token(_OPERATOR_ID, _TENANT_ID, now=_FIXED_NOW)
        flow_token = session._mint_flow("fictional-state", _NONCE, now=_FIXED_NOW)

        with (
            mock.patch.object(session.time, "time", return_value=_FIXED_NOW),
            mock.patch.object(session, "_conn", side_effect=_forbid_call("session._conn")),
        ):
            # Session cookie is rejected as an OIDC flow cookie.
            self.assertIsNone(session._read_flow(session_token))

            # Flow cookie is accepted by _read_flow, but rejected by _session_id and require_operator.
            flow_payload = session._read_flow(flow_token)
            self.assertEqual(
                flow_payload,
                {
                    "t": "flow",
                    "st": "fictional-state",
                    "no": _NONCE,
                    "exp": _FIXED_NOW + session.OIDC_FLOW_TTL_SECONDS,
                },
            )
            self.assertIsNone(session._session_id(flow_payload))
            with self.assertRaises(HTTPException) as ctx:
                session.require_operator(session=flow_token)
            self.assertEqual(ctx.exception.status_code, 401)
            self.assertEqual(ctx.exception.detail, session._unwitnessed().detail)

    def test_read_flow_refuses_absent_expired_tampered_and_malformed_claims(self) -> None:
        flow_token = session._mint_flow("fictional-state", _NONCE, now=_FIXED_NOW)

        with mock.patch.object(
            session.time, "time", return_value=_FIXED_NOW + session.OIDC_FLOW_TTL_SECONDS
        ):
            self.assertIsNotNone(session._read_flow(flow_token))

        with mock.patch.object(
            session.time,
            "time",
            return_value=_FIXED_NOW + session.OIDC_FLOW_TTL_SECONDS + 1,
        ):
            self.assertIsNone(session._read_flow(flow_token))

        with mock.patch.object(session.time, "time", return_value=_FIXED_NOW):
            self.assertIsNone(session._read_flow(None))
            self.assertIsNone(session._read_flow(""))

            bad_payloads = (
                {"st": "s", "no": "n", "exp": _FIXED_NOW + 60},  # missing t
                {"t": "session", "st": "s", "no": "n", "exp": _FIXED_NOW + 60},  # wrong t
                {"t": "flow", "st": 123, "no": "n", "exp": _FIXED_NOW + 60},  # non-str st
                {"t": "flow", "st": "s", "no": None, "exp": _FIXED_NOW + 60},  # non-str no
            )
            for payload in bad_payloads:
                with self.subTest(payload=payload):
                    signed = _sign_raw_payload(json.dumps(payload).encode("utf-8"))
                    self.assertIsNone(session._read_flow(signed))

    def test_session_id_validates_and_canonicalizes_uuid(self) -> None:
        upper = _OPERATOR_ID.upper()
        unhyphenated = _OPERATOR_ID.replace("-", "")
        self.assertNotEqual(upper, _OPERATOR_ID)
        self.assertNotEqual(unhyphenated, _OPERATOR_ID)
        self.assertEqual(session._session_id({"sid": upper}), _OPERATOR_ID)
        self.assertEqual(session._session_id({"sid": unhyphenated}), _OPERATOR_ID)
        self.assertEqual(session._session_id({"sid": unhyphenated.upper()}), _OPERATOR_ID)
        for bad in ({}, {"sid": None}, {"sid": 42}, {"sid": "not-a-uuid"}, {"sid": "caf\xe9"}):
            with self.subTest(payload=bad):
                self.assertIsNone(session._session_id(bad))


class OidcIdTokenClaimsContractTest(_BaseAuthContractTest):
    """F3: OIDC Core s3.1.3.7 `azp`, `sub` visibility, exact `iss`, malformed JWTs, `nonce`."""

    def setUp(self) -> None:
        super().setUp()
        self.prov = oidc.Provider(
            issuer=_ISSUER, client_id=_CLIENT_ID, client_secret=_CLIENT_SECRET
        )
        self.key = {"kty": "RSA", "kid": _KID, "n": _int_b64u(_N), "e": _int_b64u(_E)}

    def _validate(
        self, token: str, *, prov: oidc.Provider | None = None, nonce: str = _NONCE
    ) -> str | None:
        return oidc.validate_id_token(
            token,
            prov=prov or self.prov,
            keys=[self.key],
            nonce=nonce,
            now=_FIXED_NOW,
        )

    def test_azp_rules_for_single_and_multi_audience_tokens(self) -> None:
        # Single aud, no azp -> accepted.
        self.assertEqual(self._validate(_mint_id_token(aud=_CLIENT_ID)), _SUBJECT)
        # Single aud, matching azp -> accepted.
        self.assertEqual(
            self._validate(_mint_id_token(aud=_CLIENT_ID, azp=_CLIENT_ID)), _SUBJECT
        )
        # Single aud (str or list) with foreign azp -> refused (Core s3.1.3.7 cl.5).
        self.assertIsNone(
            self._validate(_mint_id_token(aud=_CLIENT_ID, azp="foreign-fictional-client"))
        )
        self.assertIsNone(
            self._validate(
                _mint_id_token(aud=[_CLIENT_ID], azp="foreign-fictional-client")
            )
        )
        # Multi aud: missing, null, or foreign azp -> refused (Core s3.1.3.7 cl.4).
        multi = [_CLIENT_ID, "peer-fictional-client"]
        self.assertIsNone(self._validate(_mint_id_token(aud=multi)))
        self.assertIsNone(self._validate(_mint_id_token(aud=multi, azp=None)))
        self.assertIsNone(
            self._validate(_mint_id_token(aud=multi, azp="peer-fictional-client"))
        )
        # Multi aud with matching azp -> accepted.
        self.assertEqual(
            self._validate(_mint_id_token(aud=multi, azp=_CLIENT_ID)), _SUBJECT
        )
        # Non-string, non-list aud -> refused.
        for bad_aud in (None, 123, {"aud": _CLIENT_ID}):
            with self.subTest(aud=bad_aud):
                self.assertIsNone(self._validate(_mint_id_token(aud=bad_aud)))

    def test_subject_visibility_floor(self) -> None:
        for bad_sub in (None, 123, "", "   ", "\t\n", "\u200b", "\u200d", "\ufeff", "\u3000"):
            with self.subTest(sub=repr(bad_sub)):
                self.assertIsNone(self._validate(_mint_id_token(sub=bad_sub)))
        # Visible character plus invisible character is accepted verbatim.
        visible_plus = "operator-seat\u200b"
        self.assertEqual(self._validate(_mint_id_token(sub=visible_plus)), visible_plus)

    def test_issuer_requires_exact_trailing_slash_match(self) -> None:
        slash_prov = oidc.Provider(
            issuer=_ISSUER + "/", client_id=_CLIENT_ID, client_secret=_CLIENT_SECRET
        )
        self.assertIsNone(self._validate(_mint_id_token(issuer=_ISSUER + "/")))
        self.assertIsNone(
            self._validate(_mint_id_token(issuer=_ISSUER), prov=slash_prov)
        )
        self.assertEqual(
            self._validate(_mint_id_token(issuer=_ISSUER + "/"), prov=slash_prov),
            _SUBJECT,
        )

    def test_malformed_segments_non_dict_json_and_nonce_totality(self) -> None:
        # Wrong segment counts and non-ASCII/surrogate segments never raise.
        for bad_raw in (
            "",
            "only-one",
            "a.b",
            "a.b.c.d",
            "caf\xe9.b.c",
            "a.caf\xe9.c",
            "a.b.caf\xe9",
            "\ud800.b.c",
            "a.\udc00.c",
            "a.b.\udfff",
            "!!!.!!!.!!!",
        ):
            with self.subTest(raw=repr(bad_raw)):
                self.assertIsNone(self._validate(bad_raw))

        # Non-dict JSON in header or claims -> refused.
        list_hdr = _b64u(b'["RS256"]')
        valid_body = _b64u(b'{"iss":"https://idp.example.edu"}')
        sig = _b64u(_rs256_sign(f"{list_hdr}.{valid_body}".encode("ascii")))
        self.assertIsNone(self._validate(f"{list_hdr}.{valid_body}.{sig}"))

        valid_hdr = _b64u(json.dumps({"alg": "RS256", "kid": _KID}).encode("ascii"))
        list_body = _b64u(b'["not-a-dict"]')
        sig2 = _b64u(_rs256_sign(f"{valid_hdr}.{list_body}".encode("ascii")))
        self.assertIsNone(self._validate(f"{valid_hdr}.{list_body}.{sig2}"))

        # Non-UTF-8 bytes inside base64url segment -> refused.
        bad_utf8 = _b64u(b"\xff\xfe")
        self.assertIsNone(self._validate(f"{bad_utf8}.{valid_body}.{sig}"))

        # Non-string nonce -> refused.
        for bad_nonce in (None, 99, [_NONCE], {"n": _NONCE}):
            with self.subTest(nonce=bad_nonce):
                self.assertIsNone(self._validate(_mint_id_token(nonce=bad_nonce)))

        # Non-ASCII nonce mismatch -> refused; matching non-ASCII nonce -> accepted.
        self.assertIsNone(self._validate(_mint_id_token(nonce="caf\xe9")))
        self.assertEqual(
            self._validate(_mint_id_token(nonce="caf\xe9"), nonce="caf\xe9"), _SUBJECT
        )
        # Surrogate expected nonce against ASCII token nonce -> refused without raising.
        for sur in ("\ud800", "\udc00", "\udc80", "\udfff"):
            with self.subTest(expected_nonce=repr(sur)):
                self.assertIsNone(self._validate(_mint_id_token(), nonce=sur))


class OidcKeySelectionAndRs256ContractTest(_BaseAuthContractTest):
    """F4: OIDC `_select_key` and `_rs256_ok` mathematical and structural boundaries."""

    def setUp(self) -> None:
        super().setUp()
        self.prov = oidc.Provider(
            issuer=_ISSUER, client_id=_CLIENT_ID, client_secret=_CLIENT_SECRET
        )
        self.key1 = {"kty": "RSA", "kid": _KID, "n": _int_b64u(_N), "e": _int_b64u(_E)}
        self.key2 = {
            "kty": "RSA",
            "kid": "fictional-idp-key-2",
            "n": _int_b64u(_N),
            "e": _int_b64u(_E),
        }
        self.ec_key = {"kty": "EC", "kid": "fictional-ec-1", "crv": "P-256"}

    def test_select_key_kid_matching_and_omission_rules(self) -> None:
        self.assertEqual(oidc._select_key([self.key1, self.key2], _KID), self.key1)
        self.assertIsNone(oidc._select_key([self.key1], "unknown-kid"))
        self.assertIsNone(oidc._select_key([], None))
        self.assertIsNone(oidc._select_key([self.ec_key], None))
        self.assertEqual(oidc._select_key([self.ec_key, self.key1], None), self.key1)
        self.assertIsNone(oidc._select_key([self.key1, self.key2], None))

        # Driven through validate_id_token: omitted kid succeeds iff 1 RSA key is published.
        no_kid_token = _mint_id_token(kid=None)
        self.assertEqual(
            oidc.validate_id_token(
                no_kid_token,
                prov=self.prov,
                keys=[self.ec_key, self.key1],
                nonce=_NONCE,
                now=_FIXED_NOW,
            ),
            _SUBJECT,
        )
        self.assertIsNone(
            oidc.validate_id_token(
                no_kid_token,
                prov=self.prov,
                keys=[self.key1, self.key2],
                nonce=_NONCE,
                now=_FIXED_NOW,
            )
        )
        # Unknown kid is refused even when the signing key is the sole published key.
        unknown_kid_token = _mint_id_token(kid="unlisted-kid")
        self.assertIsNone(
            oidc.validate_id_token(
                unknown_kid_token,
                prov=self.prov,
                keys=[self.key1],
                nonce=_NONCE,
                now=_FIXED_NOW,
            )
        )

    def test_rs256_ok_positive_control_and_rejection_boundaries(self) -> None:
        msg = b"probe-0"
        sig = _rs256_sign(msg)
        self.assertTrue(oidc._rs256_ok(msg, sig, self.key1))
        self.assertFalse(oidc._rs256_ok(b"probe-1", sig, self.key1))

        # Non-RSA kty and missing/malformed JWK fields.
        for bad_jwk in (
            {"kty": "EC", "n": _int_b64u(_N), "e": _int_b64u(_E)},
            {"n": _int_b64u(_N), "e": _int_b64u(_E)},
            {"kty": "RSA", "e": _int_b64u(_E)},
            {"kty": "RSA", "n": 123, "e": _int_b64u(_E)},
            {"kty": "RSA", "n": "caf\xe9", "e": _int_b64u(_E)},
        ):
            with self.subTest(jwk=bad_jwk):
                self.assertFalse(oidc._rs256_ok(msg, sig, bad_jwk))

        # Truncated and overlong signatures, including single-fault length violations
        # that preserve the exact valid integer s < n so ONLY `len(signature) != k` refuses them.
        self.assertFalse(oidc._rs256_ok(msg, sig[:-1], self.key1))
        self.assertFalse(oidc._rs256_ok(msg, sig + b"\x00", self.key1))
        padded_257 = b"\x00" + sig
        self.assertEqual(len(padded_257), 257)
        self.assertFalse(oidc._rs256_ok(msg, padded_257, self.key1))

        trunc_msg = b"trunc-263"
        cand_sig = _rs256_sign(trunc_msg)
        self.assertEqual(len(cand_sig), 256)
        self.assertEqual(cand_sig[0], 0)
        self.assertTrue(oidc._rs256_ok(trunc_msg, cand_sig, self.key1))
        self.assertFalse(oidc._rs256_ok(trunc_msg, cand_sig[1:], self.key1))

        # Non-canonical s >= n: exact s == n AND mathematically equivalent s_valid + n.
        self.assertFalse(oidc._rs256_ok(msg, _N.to_bytes(256, "big"), self.key1))
        s_valid = int.from_bytes(sig, "big")
        self.assertLess(s_valid + _N, 1 << 2048)
        non_canonical = (s_valid + _N).to_bytes(256, "big")
        self.assertFalse(oidc._rs256_ok(msg, non_canonical, self.key1))

        # Genuine cryptographic witness for <2048-bit modulus (1279-bit Mersenne prime):
        # pow(s, e, n) recovers the exact PKCS#1 block, so ONLY MIN_MODULUS_BITS refuses it.
        small_n = (1 << 1279) - 1
        k_small = (small_n.bit_length() + 7) // 8
        em_small = int.from_bytes(_build_em(msg, k_small), "big")
        d_small = pow(_E, -1, small_n - 1)
        s_small = pow(em_small, d_small, small_n).to_bytes(k_small, "big")
        small_jwk = {"kty": "RSA", "n": _int_b64u(small_n), "e": _int_b64u(_E)}
        self.assertFalse(oidc._rs256_ok(msg, s_small, small_jwk))

        # Genuine witness for e < 3 (e = 1: s = em recovers em verbatim).
        em_2048 = _build_em(msg, 256)
        e1_jwk = {"kty": "RSA", "n": _int_b64u(_N), "e": _int_b64u(1)}
        self.assertFalse(oidc._rs256_ok(msg, em_2048, e1_jwk))
        e0_jwk = {"kty": "RSA", "n": _int_b64u(_N), "e": _b64u(b"\x00")}
        self.assertFalse(oidc._rs256_ok(msg, em_2048, e0_jwk))

        # Genuine cryptographic witness for even e (e = 2 and e = 4 on 2203-bit prime):
        # pow(s, e, p) recovers the exact PKCS#1 block, so ONLY the parity / e < 3 gate refuses it.
        even_msg = b"even-e-0"
        p_2203 = (1 << 2203) - 1
        k_2203 = (p_2203.bit_length() + 7) // 8
        em_2203 = int.from_bytes(_build_em(even_msg, k_2203), "big")
        r2 = pow(em_2203, (p_2203 + 1) // 4, p_2203)
        r4 = pow(r2, (p_2203 + 1) // 4, p_2203)
        self.assertEqual(pow(r2, 2, p_2203), em_2203)
        self.assertEqual(pow(r4, 4, p_2203), em_2203)
        for even_e, root in ((2, r2), (4, r4)):
            with self.subTest(even_e=even_e):
                even_jwk = {"kty": "RSA", "n": _int_b64u(p_2203), "e": _int_b64u(even_e)}
                self.assertFalse(
                    oidc._rs256_ok(even_msg, root.to_bytes(k_2203, "big"), even_jwk)
                )


class OidcConfigAndTransportContractTest(_BaseAuthContractTest):
    """F5: `provider()`, `required()`, `_assert_reachable()`, and `authorization_url()`."""

    def test_provider_requires_all_three_non_blank_vars_and_preserves_trailing_slash(
        self,
    ) -> None:
        self.assertIsNone(oidc.provider())

        os.environ["SPINE_OIDC_ISSUER"] = _ISSUER
        os.environ["SPINE_OIDC_CLIENT_ID"] = _CLIENT_ID
        self.assertIsNone(oidc.provider())

        os.environ["SPINE_OIDC_CLIENT_SECRET"] = "   "
        self.assertIsNone(oidc.provider())

        os.environ["SPINE_OIDC_ISSUER"] = f"  {_ISSUER}/  "
        os.environ["SPINE_OIDC_CLIENT_ID"] = f" {_CLIENT_ID} "
        os.environ["SPINE_OIDC_CLIENT_SECRET"] = f" {_CLIENT_SECRET} "
        prov = oidc.provider()
        self.assertEqual(
            prov,
            oidc.Provider(
                issuer=f"{_ISSUER}/",
                client_id=_CLIENT_ID,
                client_secret=_CLIENT_SECRET,
            ),
        )

    def test_required_parses_truthy_and_falsy_posture_flags(self) -> None:
        self.assertFalse(oidc.required())
        for falsy in ("", "0", "false", "no", "off"):
            with self.subTest(falsy=falsy):
                os.environ["SPINE_OIDC_REQUIRED"] = falsy
                self.assertFalse(oidc.required())
        for truthy in (
            "1",
            "true",
            "TRUE",
            " True ",
            "yes",
            "YES",
            "on",
            "ON",
            # Fail-closed (#2689): whitespace-only and unrecognized values must not fall open.
            "   ",
            "maybe",
        ):
            with self.subTest(truthy=truthy):
                os.environ["SPINE_OIDC_REQUIRED"] = truthy
                self.assertTrue(oidc.required())

    def test_assert_reachable_enforces_https_and_gated_loopback_exception(self) -> None:
        oidc._assert_reachable("https://idp.example.edu/authorize")

        with self.assertRaisesRegex(
            ValueError,
            r"^an identity provider must be reached over https: http://idp\.example\.edu$",
        ):
            oidc._assert_reachable("http://idp.example.edu/authorize")

        with self.assertRaisesRegex(
            ValueError,
            r"^an identity provider must be reached over https: ftp://idp\.example\.edu$",
        ):
            oidc._assert_reachable("ftp://idp.example.edu/authorize")

        # Loopback HTTP is refused until SPINE_OIDC_ALLOW_HTTP_LOOPBACK is set.
        loopback_urls = (
            "http://127.0.0.1:8080/authorize",
            "http://localhost:8080/authorize",
            "http://[::1]:8080/authorize",
        )
        for url in loopback_urls:
            with self.subTest(loopback_denied=url):
                with self.assertRaisesRegex(
                    ValueError, r"^an identity provider must be reached over https: http://"
                ):
                    oidc._assert_reachable(url)

        os.environ["SPINE_OIDC_ALLOW_HTTP_LOOPBACK"] = "1"
        for url in loopback_urls:
            with self.subTest(loopback_allowed=url):
                oidc._assert_reachable(url)

        # Even with loopback enabled, non-loopback HTTP stays refused.
        for non_loopback in (
            "http://idp.example.edu/authorize",
            "http://127.0.0.2:8080/authorize",
        ):
            with self.subTest(remote_still_denied=non_loopback):
                with self.assertRaisesRegex(
                    ValueError, r"^an identity provider must be reached over https: http://"
                ):
                    oidc._assert_reachable(non_loopback)

    def test_authorization_url_handles_query_separator_and_reachability(self) -> None:
        prov = oidc.Provider(
            issuer=_ISSUER, client_id=_CLIENT_ID, client_secret=_CLIENT_SECRET
        )
        redirect = "https://console.example.edu/api/console/session/oidc/callback"

        plain_url = oidc.authorization_url(
            {"authorization_endpoint": "https://idp.example.edu/authorize"},
            prov,
            redirect_uri=redirect,
            state="fictional-state",
            nonce=_NONCE,
        )
        parsed = urllib.parse.urlsplit(plain_url)
        self.assertEqual(parsed.scheme, "https")
        self.assertEqual(parsed.path, "/authorize")
        self.assertEqual(
            urllib.parse.parse_qs(parsed.query),
            {
                "response_type": ["code"],
                "client_id": [_CLIENT_ID],
                "redirect_uri": [redirect],
                "scope": ["openid"],
                "state": ["fictional-state"],
                "nonce": [_NONCE],
            },
        )

        # Endpoint already containing '?' must append with '&' rather than a second '?'.
        existing_query_url = oidc.authorization_url(
            {"authorization_endpoint": "https://idp.example.edu/authorize?prompt=login"},
            prov,
            redirect_uri=redirect,
            state="fictional-state",
            nonce=_NONCE,
        )
        self.assertEqual(existing_query_url.count("?"), 1)
        params = urllib.parse.parse_qs(urllib.parse.urlsplit(existing_query_url).query)
        self.assertEqual(params["prompt"], ["login"])
        self.assertEqual(params["state"], ["fictional-state"])
        self.assertEqual(params["nonce"], [_NONCE])

        with self.assertRaisesRegex(
            ValueError,
            r"^an identity provider must be reached over https: http://idp\.example\.edu$",
        ):
            oidc.authorization_url(
                {"authorization_endpoint": "http://idp.example.edu/authorize"},
                prov,
                redirect_uri=redirect,
                state="fictional-state",
                nonce=_NONCE,
            )


class PreDbFailClosedGatesAndCookieContractTest(_BaseAuthContractTest):
    """F6: Pre-DB fail-closed gates (`_conn` and `oidc.discover` poisoned) & `Set-Cookie`."""

    def test_require_operator_fails_closed_before_db_on_invalid_claims(self) -> None:
        with mock.patch.object(
            session, "_conn", side_effect=_forbid_call("session._conn")
        ):
            # Missing or empty cookie.
            for raw in (None, ""):
                with self.subTest(cookie=raw):
                    with self.assertRaises(HTTPException) as ctx:
                        session.require_operator(session=raw)
                    self.assertEqual(ctx.exception.status_code, 401)
                    self.assertEqual(ctx.exception.detail, session._unwitnessed().detail)

            with mock.patch.object(session.time, "time", return_value=_FIXED_NOW):
                # Signed token missing sid -> refused before DB.
                no_sid = _sign_raw_payload(
                    json.dumps(
                        {
                            "op": _OPERATOR_ID,
                            "tid": _TENANT_ID,
                            "exp": _FIXED_NOW + 60,
                        }
                    ).encode("utf-8")
                )
                # Signed token for another tenant -> refused in _resolve_operator before DB.
                wrong_tenant = session.mint_token(
                    _OPERATOR_ID, _OTHER_TENANT_ID, now=_FIXED_NOW
                )
                # Signed token with non-UUID op -> refused in _resolve_operator before DB.
                bad_op = session.mint_token("not-a-uuid", _TENANT_ID, now=_FIXED_NOW)

                for label, tok in (
                    ("no_sid", no_sid),
                    ("wrong_tenant", wrong_tenant),
                    ("bad_op", bad_op),
                ):
                    with self.subTest(case=label):
                        with self.assertRaises(HTTPException) as ctx:
                            session.require_operator(session=tok)
                        self.assertEqual(ctx.exception.status_code, 401)
                        self.assertEqual(
                            ctx.exception.detail, session._unwitnessed().detail
                        )

    def test_login_posture_gates_fail_closed_before_db(self) -> None:
        body = session.LoginIn(handle="operator-sandbox", password="fictional-password")
        req = _make_request(path="/api/console/session/login")

        with mock.patch.object(
            session, "_conn", side_effect=_forbid_call("session._conn")
        ) as conn_mock:
            # Configured IdP -> 410 _PASSWORD_RETIRED.
            self._configure_oidc()
            with self.assertRaises(HTTPException) as retired_ctx:
                session.login(body, req, Response())
            self.assertEqual(retired_ctx.exception.status_code, 410)
            self.assertEqual(
                retired_ctx.exception.detail, session._password_retired().detail
            )

            # Configured IdP + SPINE_OIDC_REQUIRED=1 -> still 410 _PASSWORD_RETIRED
            # (provider retirement gate runs before required-misconfigured latch).
            self._configure_oidc(required="1")
            with self.assertRaises(HTTPException) as retired_req_ctx:
                session.login(body, req, Response())
            self.assertEqual(retired_req_ctx.exception.status_code, 410)
            self.assertEqual(
                retired_req_ctx.exception.detail, session._password_retired().detail
            )

            # Required + partial/missing IdP -> 503 _OIDC_MISCONFIGURED (never falls back).
            os.environ.pop("SPINE_OIDC_CLIENT_SECRET", None)
            os.environ["SPINE_OIDC_REQUIRED"] = "1"
            with self.assertRaises(HTTPException) as mis_ctx:
                session.login(body, req, Response())
            self.assertEqual(mis_ctx.exception.status_code, 503)
            self.assertEqual(
                mis_ctx.exception.detail, session._oidc_misconfigured().detail
            )
            conn_mock.assert_not_called()

    def test_logout_clears_session_cookie_before_db_on_non_session_or_wrong_tenant(
        self,
    ) -> None:
        flow_token = session._mint_flow("fictional-state", _NONCE, now=_FIXED_NOW)
        wrong_tenant_token = session.mint_token(
            _OPERATOR_ID, _OTHER_TENANT_ID, now=_FIXED_NOW
        )
        with (
            mock.patch.object(session.time, "time", return_value=_FIXED_NOW),
            mock.patch.object(
                session, "_conn", side_effect=_forbid_call("session._conn")
            ) as conn_mock,
        ):
            for label, cookie in (
                ("cookieless_none", None),
                ("cookieless_empty", ""),
                ("oidc_flow_cookie", flow_token),
                ("wrong_tenant_session", wrong_tenant_token),
            ):
                with self.subTest(case=label):
                    resp = Response()
                    body = session.logout(resp, session=cookie)
                    self.assertEqual(body, {"signed_out": True})
                    self._assert_session_cookie_cleared(resp)
            conn_mock.assert_not_called()

    def test_oidc_start_and_callback_fail_closed_before_discover_and_db(self) -> None:
        start_req = _make_request(path="/api/console/session/oidc/start")
        cb_req = _make_request(path="/api/console/session/oidc/callback")

        with (
            mock.patch.object(
                session, "_conn", side_effect=_forbid_call("session._conn")
            ) as conn_mock,
            mock.patch.object(
                oidc, "discover", side_effect=_forbid_call("oidc.discover")
            ) as discover_mock,
        ):
            # Unconfigured and not required -> 503 _NO_IDP.
            with self.assertRaises(HTTPException) as start_no_idp:
                session.oidc_start(start_req)
            self.assertEqual(start_no_idp.exception.status_code, 503)
            self.assertEqual(start_no_idp.exception.detail, session._no_idp().detail)

            with self.assertRaises(HTTPException) as cb_no_idp:
                session.oidc_callback(cb_req, code="c", state="s", flow=None)
            self.assertEqual(cb_no_idp.exception.status_code, 503)
            self.assertEqual(cb_no_idp.exception.detail, session._no_idp().detail)

            # Unconfigured/partial + required -> 503 _OIDC_MISCONFIGURED.
            os.environ["SPINE_OIDC_ISSUER"] = _ISSUER
            os.environ["SPINE_OIDC_REQUIRED"] = "true"
            with self.assertRaises(HTTPException) as start_mis:
                session.oidc_start(start_req)
            self.assertEqual(start_mis.exception.status_code, 503)
            self.assertEqual(
                start_mis.exception.detail, session._oidc_misconfigured().detail
            )

            with self.assertRaises(HTTPException) as cb_mis:
                session.oidc_callback(cb_req, code="c", state="s", flow=None)
            self.assertEqual(cb_mis.exception.status_code, 503)
            self.assertEqual(cb_mis.exception.detail, session._oidc_misconfigured().detail)

            # Configured IdP: callback refuses missing/bad flow, mismatched state, or missing code
            # BEFORE contacting oidc.discover.
            self._configure_oidc()
            with mock.patch.object(session.time, "time", return_value=_FIXED_NOW):
                valid_flow = session._mint_flow("expected-state", _NONCE, now=_FIXED_NOW)
                bad_callback_cases = (
                    ("missing_flow", "fictional-code", "expected-state", None),
                    ("wrong_state", "fictional-code", "wrong-state", valid_flow),
                    ("missing_state", "fictional-code", None, valid_flow),
                    ("non_ascii_state", "fictional-code", "caf\xe9", valid_flow),
                    ("surrogate_state", "fictional-code", "\ud800", valid_flow),
                    ("missing_code", None, "expected-state", valid_flow),
                    ("empty_code", "", "expected-state", valid_flow),
                )
                for label, code, state, flow in bad_callback_cases:
                    with self.subTest(case=label):
                        with self.assertLogs(session._LOG, level="WARNING"):
                            with self.assertRaises(HTTPException) as ref_ctx:
                                session.oidc_callback(
                                    cb_req, code=code, state=state, flow=flow
                                )
                        self.assertEqual(ref_ctx.exception.status_code, 401)
                        self.assertEqual(
                            ref_ctx.exception.detail, session._oidc_refused().detail
                        )
            conn_mock.assert_not_called()
            discover_mock.assert_not_called()

        # oidc_start distinguishes IssuerMismatch from generic discovery outage.
        self._configure_oidc()
        with mock.patch.object(
            oidc, "discover", side_effect=oidc.IssuerMismatch("wrong issuer")
        ):
            with self.assertLogs(session._LOG, level="WARNING"):
                with self.assertRaises(HTTPException) as mism_ctx:
                    session.oidc_start(start_req)
            self.assertEqual(mism_ctx.exception.status_code, 503)
            self.assertEqual(
                mism_ctx.exception.detail, session._idp_issuer_mismatch().detail
            )

        with mock.patch.object(oidc, "discover", side_effect=OSError("provider down")):
            with self.assertLogs(session._LOG, level="ERROR"):
                with self.assertRaises(HTTPException) as down_ctx:
                    session.oidc_start(start_req)
            self.assertEqual(down_ctx.exception.status_code, 503)
            self.assertEqual(
                down_ctx.exception.detail, session._idp_unreachable().detail
            )

    def test_set_session_cookie_attributes_follow_scheme(self) -> None:
        operator = session.WitnessedOperator(
            operator_id=_OPERATOR_ID,
            handle="operator-sandbox",
            display_name="Sandbox Operator",
            tenant_id=_TENANT_ID,
            campus="Meridian Campus",
        )
        with mock.patch.object(session.time, "time", return_value=_FIXED_NOW):
            for scheme, expect_secure in (("https", True), ("http", False)):
                with self.subTest(scheme=scheme):
                    req = _make_request(scheme=scheme, path="/api/console/session/login")
                    resp = Response()
                    session._set_session_cookie(req, resp, operator, _TENANT_ID)
                    raw_header = resp.headers.get("set-cookie")
                    self.assertIsNotNone(raw_header)
                    name, value, attrs = _parse_set_cookie(raw_header)
                    self.assertEqual(name, session.SESSION_COOKIE)
                    self.assertIs(attrs.get("httponly"), True)
                    self.assertEqual(str(attrs.get("samesite", "")).lower(), "strict")
                    self.assertEqual(attrs.get("path"), "/")
                    self.assertEqual(
                        attrs.get("max-age"), str(session.SESSION_TTL_SECONDS)
                    )
                    if expect_secure:
                        self.assertIs(attrs.get("secure"), True)
                    else:
                        self.assertNotIn("secure", attrs)

                    payload = session._verify_token(value)
                    self.assertIsNotNone(payload)
                    self.assertEqual(payload["op"], _OPERATOR_ID)
                    self.assertEqual(payload["tid"], _TENANT_ID)


class TotalityAndVisibilityContractTest(_BaseAuthContractTest):
    """F7: `oidc.ct_eq`, `session.storable_text`/`LoginIn`, and `reasons.has_visible_character`."""

    def test_ct_eq_is_total_across_ascii_non_ascii_and_all_surrogates(self) -> None:
        samples = (
            "",
            "ascii-value",
            "caf\xe9",
            "\u2620",
            "\ud800",
            "\udbff",
            "\udc00",
            "\udc80",
            "\udfff",
            "prefix-\ud800-suffix",
        )
        for sample in samples:
            with self.subTest(sample=repr(sample)):
                self.assertTrue(oidc.ct_eq(sample, sample))
                self.assertFalse(oidc.ct_eq(sample, sample + "x"))
        self.assertFalse(oidc.ct_eq("\ud800", "\udc00"))
        self.assertFalse(oidc.ct_eq("caf\xe9", "cafe"))

    def test_storable_text_and_login_in_refuse_nul_surrogates_and_extra_fields(self) -> None:
        self.assertIsNone(session.storable_text(None))
        self.assertEqual(session.storable_text("caf\xe9"), "caf\xe9")

        marker = "fictional-do-not-echo-marker"
        with self.assertRaises(ValueError) as nul_ctx:
            session.storable_text(f"{marker}\x00tail")
        self.assertEqual(
            str(nul_ctx.exception), "Text contains an unsupported null character."
        )
        self.assertNotIn(marker, str(nul_ctx.exception))

        for sur in ("\ud800", "\udc00", "\udc80", "\udfff"):
            with self.subTest(surrogate=repr(sur)):
                with self.assertRaises(ValueError) as sur_ctx:
                    session.storable_text(f"{marker}{sur}")
                self.assertEqual(
                    str(sur_ctx.exception), "Text is not encodable as UTF-8."
                )
                self.assertNotIn(marker, str(sur_ctx.exception))

        valid = session.LoginIn(handle="operator-sandbox", password="fictional-password")
        self.assertEqual(valid.handle, "operator-sandbox")

        with self.assertRaises(ValidationError) as nul_model:
            session.LoginIn(handle=f"{marker}\x00", password="fictional-password")
        self.assertIn(
            "Text contains an unsupported null character.",
            nul_model.exception.errors()[0]["msg"],
        )
        self.assertNotIn(marker, nul_model.exception.errors()[0]["msg"])

        with self.assertRaises(ValidationError) as sur_model:
            session.LoginIn(handle="operator-sandbox", password=f"{marker}\ud800")
        self.assertEqual(sur_model.exception.errors()[0]["type"], "string_unicode")
        self.assertNotIn(marker, sur_model.exception.errors()[0]["msg"])

        with self.assertRaises(ValidationError) as extra_model:
            session.LoginIn(
                handle="operator-sandbox",
                password="fictional-password",
                operator_id=_OPERATOR_ID,
            )
        self.assertEqual(extra_model.exception.errors()[0]["type"], "extra_forbidden")

    def test_has_visible_character_d078_visibility_floor(self) -> None:
        for invisible in (
            None,
            "",
            "   ",
            "\t\r\n",
            "\u00a0",
            "\u3000",
            "\u200b",
            "\u200d",
            "\ufeff",
            "\u2060",
            "\x00",
            "\x1f",
            "\ud800",
            " \u200b\ufeff\t",
        ):
            with self.subTest(invisible=repr(invisible)):
                self.assertFalse(reasons.has_visible_character(invisible))

        for visible in (
            "a",
            "0",
            ".",
            "caf\xe9",
            "\u2620",
            " \u200b ok \ufeff ",
            "\u0301",
        ):
            with self.subTest(visible=repr(visible)):
                self.assertTrue(reasons.has_visible_character(visible))


if __name__ == "__main__":
    unittest.main()
