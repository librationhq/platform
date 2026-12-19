"""Batch 54D-3 — Offline Unit Witnesses for #3307, #3308, #3309, #3310, #3311.

Covers all 5 security and correctness defects in `packages/spine/api/`:
  1. [P0] #3307 — Exact `str` / `bytes` / `bytearray` enforcement in `api/oidc.py`
                  and `api/json_strict.py` (RS256 split-JWT `str` subclass,
                  `ct_eq` `.encode()` spoofing, `discover` / `authorization_url` /
                  `exchange_code` / `_assert_reachable` / `_assert_public_host`
                  `str` subclass rejection, and `MAX_JSON_DEPTH` `__iter__` /
                  `.decode()` subclass bypasses).
  2. [P0] #3309 — `api/receipt_door.py` exact `type(domain) is bytes` key-domain
                  isolation (#601), exact `type(receipt) is str` canonical
                  base64url enforcement, canonical UUID validation in `token()` /
                  `_mac()` / `status()` / `appeal_said()`, and `REPEATABLE READ,
                  READ ONLY` transaction hygiene on `autocommit=False, IDLE`.
  3. [P1] #3310 — `api/oncall_roster.py` (all 4 routes) and
                  `api/record_requests_api.py` (all 4 routes + `_seat`) exact
                  `type(operator) is WitnessedOperator` and canonical
                  `operator.tenant_id == SPINE_TENANT_ID` HTTP 403 gate before
                  opening DB / sealing.
  4. [P1] #3308 — `api/ask_door.py` malformed `Host` header resilience on
                  `POST /ask` (preserving seated 911 line + Floor-1 §5.8
                  deflection with canonical fallback base URL or `""`) and single
                  `REPEATABLE READ, READ ONLY` snapshot transaction across
                  `fictional()` + `her_state()` in `ask_read()`.
  5. [P2] #3311 — `api/oidc.py::_LoopbackHTTPConnection.connect()` exact `str`
                  check and case-insensitive `localhost` match consistent with
                  `_assert_reachable()`.

Fictional data only (`example.edu`).
"""
from __future__ import annotations

import asyncio
import base64
import contextlib
import hashlib
import http.server
import json
import os
import pathlib
import sys
import threading
import types
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi import HTTPException  # noqa: E402
import psycopg  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402
from starlette.requests import Request  # noqa: E402

from packages.spine.api import (  # noqa: E402
    ask_door,
    json_strict,
    oidc,
    oncall_roster,
    receipt_door,
    record_requests_api,
    session,
)
from packages.spine.tests import test_session_oidc_auth_contract as oidc_fx  # noqa: E402

TENANT_A = "00000000-0000-4000-8000-0000000054d1"
TENANT_B = "00000000-0000-4000-8000-0000000054d2"
REPORT_ID = "00000000-0000-4000-8000-0000000054d3"
APPEAL_ID = "00000000-0000-4000-8000-0000000054d4"
PAGE_ID = uuid.UUID("00000000-0000-4000-8000-0000000054d5")
REQ_ID = uuid.UUID("00000000-0000-4000-8000-0000000054d6")
FLOOD_ID = uuid.UUID("00000000-0000-4000-8000-0000000054d7")
OPERATOR_ID = "00000000-0000-4000-8000-0000000054d8"
DIALABLE_ENDPOINT = "+1" + "201" + "555" + "0161"


# ── Adversarial subclass fixtures ───────────────────────────────────────────


class _PlainStrSub(str):
    """Minimal `str` subclass."""


class _SpoofEncodeStr(str):
    """`str` subclass whose `.encode()` emits an attacker-chosen target."""

    def __new__(cls, value: str, spoofed: bytes):
        obj = super().__new__(cls, value)
        obj._spoofed = spoofed
        return obj

    def encode(self, encoding="utf-8", errors="strict"):
        return self._spoofed


class _SplitPartStr(str):
    """JWT segment `str` subclass: f-string formatting yields signed payload,
    while base64 decoding (string concatenation) yields forged payload."""

    def __new__(cls, forged_b64: str, signed_b64: str):
        obj = super().__new__(cls, forged_b64)
        obj._signed_b64 = signed_b64
        return obj

    def __format__(self, format_spec: str) -> str:
        return self._signed_b64


class _SplitJwtStr(str):
    """JWT `str` subclass returning a split payload segment on `.split('.')`."""

    def __new__(cls, signed_jwt: str, forged_payload_b64: str):
        obj = super().__new__(cls, signed_jwt)
        obj._forged_payload_b64 = forged_payload_b64
        return obj

    def split(self, sep=None, maxsplit=-1):
        hdr, payload, sig = super().split(sep, maxsplit)
        return [hdr, _SplitPartStr(self._forged_payload_b64, payload), sig]


class _DepthBypassStr(str):
    """`str` subclass whose `__iter__` yields shallow `{}` while C `PyUnicode`
    holds nesting deeper than `MAX_JSON_DEPTH`."""

    def __iter__(self):
        return iter("{}")


class _DepthBypassBytes(bytes):
    """`bytes` subclass whose `.decode()` returns a `_DepthBypassStr`."""

    def decode(self, encoding="utf-8", errors="strict"):
        return _DepthBypassStr(super().decode(encoding, errors))


class _DepthBypassBytearray(bytearray):
    """`bytearray` subclass whose `.decode()` returns a `_DepthBypassStr`."""

    def decode(self, encoding="utf-8", errors="strict"):
        return _DepthBypassStr(super().decode(encoding, errors))


class _SplitOriginStr(str):
    """Issuer `str` subclass matching a trusted issuer on `==` while slicing
    for well-known URL construction points elsewhere."""

    def __new__(cls, trusted: str, evil_base: str):
        obj = super().__new__(cls, trusted)
        obj._evil_base = evil_base
        return obj

    def __getitem__(self, key):
        return self._evil_base


class _CrossTenantStr(str):
    """`str` subclass whose `str()`/`__eq__` can diverge across layers."""

    def __new__(cls, first: str, second: str):
        obj = super().__new__(cls, first)
        obj._second = second
        return obj

    def __str__(self) -> str:
        return self._second


class _UUIDSub(uuid.UUID):
    """`uuid.UUID` subclass."""


class _SpoofDomainBytes(bytes):
    """`bytes` subclass matching `receipt_door._DOMAIN` on `__eq__` (selecting
    receipt keys) while prepending a different domain prefix on `__add__`."""

    def __new__(cls, actual_prefix: bytes, spoofed_eq: bytes):
        obj = super().__new__(cls, actual_prefix)
        obj._spoofed_eq = spoofed_eq
        return obj

    def __eq__(self, other: object) -> bool:
        return other == self._spoofed_eq

    def __hash__(self) -> int:
        return hash(self._spoofed_eq)


class _AlwaysEqReceiptStr(str):
    """`str` subclass that defeats `re_encoded != receipt` via `__ne__`."""

    def __ne__(self, other: object) -> bool:
        return False


class _WitnessedOperatorSub(session.WitnessedOperator):
    """Forged subclass of `WitnessedOperator`."""


# ── Fake connection recording transaction lifecycle ─────────────────────────


class _TxTrackingConn:
    """Minimal psycopg-shaped connection tracking transaction status & SQL."""

    def __init__(
        self,
        *,
        status: TransactionStatus = TransactionStatus.IDLE,
        autocommit: bool = False,
        closed: bool = False,
        session_tenant: str = TENANT_A,
        fetchone_map=None,
    ):
        self.autocommit = autocommit
        self.closed = closed
        self.info = types.SimpleNamespace(transaction_status=status)
        self.session_tenant = session_tenant
        self.fetchone_map = fetchone_map
        self.executed: list[tuple[str, object]] = []
        self.tx_entries = 0
        self.tx_exits = 0

    @contextlib.contextmanager
    def transaction(self):
        prev = self.info.transaction_status
        self.tx_entries += 1
        self.info.transaction_status = TransactionStatus.INTRANS
        try:
            yield self
        finally:
            self.tx_exits += 1
            self.info.transaction_status = prev

    @contextlib.contextmanager
    def cursor(self):
        conn = self

        class _Cur:
            def __init__(self):
                self._last = None

            def execute(self, sql, params=None):
                conn.executed.append((sql, params))
                self._last = (sql, params)

            def fetchone(self):
                sql, params = self._last
                normalized = " ".join(sql.split())
                if normalized == "SELECT spine.current_tenant()":
                    return (conn.session_tenant,)
                if conn.fetchone_map is not None:
                    return conn.fetchone_map(sql, params)
                return None

            def fetchall(self):
                return []

        yield _Cur()


# ── 1. #3307 [P0] OIDC & strict JSON exact-type enforcement ────────────────


class Test3307OidcAndStrictJsonExactTypes(unittest.TestCase):
    def setUp(self):
        self.prov = oidc.Provider(
            issuer=oidc_fx._ISSUER,
            client_id=oidc_fx._CLIENT_ID,
            client_secret="fictional-client-secret",
        )
        self.jwk = {
            "kty": "RSA",
            "kid": oidc_fx._KID,
            "n": oidc_fx._int_b64u(oidc_fx._N),
            "e": oidc_fx._int_b64u(oidc_fx._E),
        }

    def test_validate_id_token_rejects_split_jwt_str_subclass_rs256_bypass(self):
        valid_token = oidc_fx._mint_id_token(sub="legit-operator@example.edu")
        self.assertEqual(
            oidc.validate_id_token(
                valid_token,
                prov=self.prov,
                keys=[self.jwk],
                nonce=oidc_fx._NONCE,
                now=oidc_fx._FIXED_NOW,
            ),
            "legit-operator@example.edu",
        )
        forged_claims = {
            "iss": oidc_fx._ISSUER,
            "aud": oidc_fx._CLIENT_ID,
            "sub": "forged-admin@example.edu",
            "nonce": oidc_fx._NONCE,
            "iat": oidc_fx._FIXED_NOW - 10,
            "exp": oidc_fx._FIXED_NOW + 300,
        }
        forged_payload_b64 = oidc_fx._b64u(
            json.dumps(forged_claims).encode("ascii")
        )
        split_jwt = _SplitJwtStr(valid_token, forged_payload_b64)
        self.assertIsNone(
            oidc.validate_id_token(
                split_jwt,
                prov=self.prov,
                keys=[self.jwk],
                nonce=oidc_fx._NONCE,
                now=oidc_fx._FIXED_NOW,
            )
        )

    def test_validate_id_token_rejects_str_subclasses_in_provider_and_claims(self):
        valid_token = oidc_fx._mint_id_token(sub="legit-operator@example.edu")
        bad_prov_iss = oidc.Provider(
            issuer=_PlainStrSub(oidc_fx._ISSUER),
            client_id=oidc_fx._CLIENT_ID,
            client_secret="fictional-secret",
        )
        bad_prov_cid = oidc.Provider(
            issuer=oidc_fx._ISSUER,
            client_id=_PlainStrSub(oidc_fx._CLIENT_ID),
            client_secret="fictional-secret",
        )
        self.assertIsNone(
            oidc.validate_id_token(
                valid_token,
                prov=bad_prov_iss,
                keys=[self.jwk],
                nonce=oidc_fx._NONCE,
                now=oidc_fx._FIXED_NOW,
            )
        )
        self.assertIsNone(
            oidc.validate_id_token(
                valid_token,
                prov=bad_prov_cid,
                keys=[self.jwk],
                nonce=oidc_fx._NONCE,
                now=oidc_fx._FIXED_NOW,
            )
        )
        self.assertIsNone(
            oidc.validate_id_token(
                valid_token,
                prov=self.prov,
                keys=[self.jwk],
                nonce=_PlainStrSub(oidc_fx._NONCE),
                now=oidc_fx._FIXED_NOW,
            )
        )
        # Mocked decoded claims with a str subclass in `sub` must also fail closed.
        hdr = {"alg": "RS256", "kid": oidc_fx._KID}
        sub_claims = {
            "iss": oidc_fx._ISSUER,
            "aud": oidc_fx._CLIENT_ID,
            "sub": _PlainStrSub("legit-operator@example.edu"),
            "nonce": oidc_fx._NONCE,
            "iat": oidc_fx._FIXED_NOW - 10,
            "exp": oidc_fx._FIXED_NOW + 300,
        }
        with mock.patch.object(
            oidc, "_loads_strict_json", side_effect=[hdr, sub_claims]
        ):
            self.assertIsNone(
                oidc.validate_id_token(
                    valid_token,
                    prov=self.prov,
                    keys=[self.jwk],
                    nonce=oidc_fx._NONCE,
                    now=oidc_fx._FIXED_NOW,
                )
            )

    def test_provider_and_jwk_subclasses_rejected_against_toctou(self):
        valid_token = oidc_fx._mint_id_token(sub="legit-operator@example.edu")

        class _EvilProvider(oidc.Provider):
            pass

        evil_prov = _EvilProvider(
            issuer=oidc_fx._ISSUER,
            client_id=oidc_fx._CLIENT_ID,
            client_secret="fictional-secret",
        )
        doc = {
            "issuer": oidc_fx._ISSUER,
            "authorization_endpoint": "https://idp.example.edu/auth",
            "token_endpoint": "https://idp.example.edu/token",
            "jwks_uri": "https://idp.example.edu/jwks",
        }
        self.assertIsNone(
            oidc.validate_id_token(
                valid_token,
                prov=evil_prov,
                keys=[self.jwk],
                nonce=oidc_fx._NONCE,
                now=oidc_fx._FIXED_NOW,
            )
        )
        with self.assertRaises(ValueError):
            oidc.authorization_url(
                doc,
                evil_prov,
                redirect_uri="https://app.example.edu/cb",
                state="st-1",
                nonce="no-1",
            )
        with mock.patch.object(oidc, "_fetch") as fetch_mock:
            with self.assertRaises(ValueError):
                oidc.exchange_code(
                    doc,
                    evil_prov,
                    code="abc",
                    redirect_uri="https://app.example.edu/cb",
                )
            fetch_mock.assert_not_called()

        class _FlipDict(dict):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self._calls = 0

            def get(self, key, default=None):
                self._calls += 1
                if key == "kty":
                    return "RSA" if self._calls % 2 == 1 else "oct"
                return super().get(key, default)

        flip_jwk = _FlipDict(self.jwk)
        self.assertIsNone(oidc._select_key([flip_jwk], oidc_fx._KID))
        self.assertIsNone(oidc._select_key([flip_jwk], None))
        self.assertFalse(
            oidc._rs256_ok(b"payload", b"\x00" * 256, flip_jwk)
        )
        self.assertIsNone(
            oidc.validate_id_token(
                valid_token,
                prov=self.prov,
                keys=[flip_jwk],
                nonce=oidc_fx._NONCE,
                now=oidc_fx._FIXED_NOW,
            )
        )

    def test_ct_eq_rejects_str_subclasses_spoofing_encode(self):
        spoof = _SpoofEncodeStr("wrong", b"expected")
        self.assertFalse(oidc.ct_eq(spoof, "expected"))
        self.assertFalse(oidc.ct_eq("expected", spoof))
        self.assertFalse(oidc.ct_eq(_PlainStrSub("same"), "same"))
        self.assertTrue(oidc.ct_eq("same", "same"))

    def test_assert_public_host_and_assert_reachable_reject_str_subclasses(self):
        with self.assertRaises(ValueError):
            oidc._assert_public_host(_PlainStrSub("idp.example.edu"))
        with self.assertRaises(ValueError):
            oidc._assert_reachable(_PlainStrSub("https://idp.example.edu"))
        self.assertEqual(oidc._assert_public_host("IDP.EXAMPLE.EDU"), "idp.example.edu")

    def test_discover_authorization_url_exchange_code_reject_str_subclasses(self):
        evil_issuer = _SplitOriginStr(
            "https://idp.example.edu/", "https://evil.example.edu"
        )
        with mock.patch.object(oidc, "_fetch") as fetch_mock:
            with self.assertRaises(ValueError):
                oidc.discover(evil_issuer)
            fetch_mock.assert_not_called()

        doc = {
            "issuer": "https://idp.example.edu",
            "authorization_endpoint": "https://idp.example.edu/auth",
            "token_endpoint": "https://idp.example.edu/token",
            "jwks_uri": "https://idp.example.edu/jwks",
        }
        # discover rejects str subclass in discovery doc issuer / endpoints
        with mock.patch.object(
            oidc, "_fetch", return_value={**doc, "issuer": _PlainStrSub(doc["issuer"])}
        ):
            with self.assertRaises(oidc.IssuerMismatch):
                oidc.discover("https://idp.example.edu")
        with mock.patch.object(
            oidc,
            "_fetch",
            return_value={
                **doc,
                "jwks_uri": _PlainStrSub("https://idp.example.edu/jwks"),
            },
        ):
            with self.assertRaises(ValueError):
                oidc.discover("https://idp.example.edu")

        # authorization_url rejects str subclasses across all arguments
        with self.assertRaises(ValueError):
            oidc.authorization_url(
                {**doc, "authorization_endpoint": _PlainStrSub(doc["authorization_endpoint"])},
                self.prov,
                redirect_uri="https://app.example.edu/cb",
                state="st-1",
                nonce="no-1",
            )
        with self.assertRaises(ValueError):
            oidc.authorization_url(
                doc,
                self.prov,
                redirect_uri=_PlainStrSub("https://app.example.edu/cb"),
                state="st-1",
                nonce="no-1",
            )
        with self.assertRaises(ValueError):
            oidc.authorization_url(
                doc,
                oidc.Provider(
                    issuer=self.prov.issuer,
                    client_id=_PlainStrSub(self.prov.client_id),
                    client_secret=self.prov.client_secret,
                ),
                redirect_uri="https://app.example.edu/cb",
                state="st-1",
                nonce="no-1",
            )
        with self.assertRaises(ValueError):
            oidc.authorization_url(
                doc,
                self.prov,
                redirect_uri="https://app.example.edu/cb",
                state=_PlainStrSub("st-1"),
                nonce="no-1",
            )
        with self.assertRaises(ValueError):
            oidc.authorization_url(
                doc,
                self.prov,
                redirect_uri="https://app.example.edu/cb",
                state="st-1",
                nonce=_PlainStrSub("no-1"),
            )

        # exchange_code rejects str subclasses across inputs and returned id_token
        with mock.patch.object(oidc, "_fetch") as fetch_mock:
            for kwargs, prov_override, doc_override in (
                (
                    {"code": _PlainStrSub("abc"), "redirect_uri": "https://app.example.edu/cb"},
                    self.prov,
                    doc,
                ),
                (
                    {"code": "abc", "redirect_uri": _PlainStrSub("https://app.example.edu/cb")},
                    self.prov,
                    doc,
                ),
                (
                    {"code": "abc", "redirect_uri": "https://app.example.edu/cb"},
                    oidc.Provider(
                        issuer=self.prov.issuer,
                        client_id=self.prov.client_id,
                        client_secret=_PlainStrSub("secret"),
                    ),
                    doc,
                ),
                (
                    {"code": "abc", "redirect_uri": "https://app.example.edu/cb"},
                    self.prov,
                    {**doc, "token_endpoint": _PlainStrSub(doc["token_endpoint"])},
                ),
            ):
                with self.assertRaises(ValueError):
                    oidc.exchange_code(doc_override, prov_override, **kwargs)
            fetch_mock.assert_not_called()

        with mock.patch.object(
            oidc, "_fetch", return_value={"id_token": _PlainStrSub("a.b.c")}
        ):
            with self.assertRaises(ValueError):
                oidc.exchange_code(
                    doc,
                    self.prov,
                    code="abc",
                    redirect_uri="https://app.example.edu/cb",
                )

    def test_loads_strict_json_rejects_depth_bypass_subclasses_in_both_modules(self):
        deep = "[" * 70 + "]" * 70
        deep_bytes = deep.encode("utf-8")
        sub_str = _DepthBypassStr(deep)
        sub_bytes = _DepthBypassBytes(deep_bytes)
        sub_ba = _DepthBypassBytearray(deep_bytes)

        for fn in (json_strict.loads_strict_json, oidc._loads_strict_json):
            with self.subTest(fn=fn.__module__):
                with self.assertRaises(ValueError):
                    fn(sub_str)
                with self.assertRaises(ValueError):
                    fn(sub_bytes)
                with self.assertRaises(ValueError):
                    fn(sub_ba)
                with self.assertRaises(ValueError):
                    fn(_PlainStrSub('{"ok": 1}'))
                with self.assertRaises(ValueError):
                    fn(12345)  # type: ignore[arg-type]
                # Positive controls: exact str, bytes, bytearray all work
                self.assertEqual(fn('{"ok": 1}'), {"ok": 1})
                self.assertEqual(fn(b'{"ok": 2}'), {"ok": 2})
                self.assertEqual(fn(bytearray(b'{"ok": 3}')), {"ok": 3})


# ── 2. #3309 [P0] receipt_door exact types, UUIDs, & snapshot hygiene ──────


class Test3309ReceiptDoorHardening(unittest.TestCase):
    def test_domain_bytes_subclass_key_isolation_bypass_rejected(self):
        spoof_domain = _SpoofDomainBytes(b"libration.render\x00", receipt_door._DOMAIN)
        with mock.patch.dict(
            os.environ,
            {
                "SPINE_SESSION_SECRET": "fictional-session-secret-54d3",
                "SPINE_RECEIPT_KEY": "fictional-receipt-key-54d3",
            },
        ):
            with self.assertRaises(ValueError):
                receipt_door._signing_key(spoof_domain)
            with self.assertRaises(ValueError):
                receipt_door._verifying_keys(spoof_domain)
            with self.assertRaises(ValueError):
                receipt_door._mac(TENANT_A, uuid.UUID(REPORT_ID).bytes, spoof_domain)
            with self.assertRaises(ValueError):
                receipt_door.token(TENANT_A, REPORT_ID, domain=spoof_domain)
            with self.assertRaises(ValueError):
                receipt_door.read("A" * 43, TENANT_A, domain=spoof_domain)

    def test_token_and_mac_reject_str_and_uuid_subclasses_and_urn_uuid(self):
        cross = _CrossTenantStr(TENANT_A, TENANT_B)
        sub_uuid = _UUIDSub(TENANT_A)
        urn = f"urn:uuid:{TENANT_A}"
        with mock.patch.dict(
            os.environ, {"SPINE_SESSION_SECRET": "fictional-session-secret-54d3"}
        ):
            for bad_tid in (cross, sub_uuid, urn, _PlainStrSub(TENANT_A)):
                with self.assertRaises(ValueError):
                    receipt_door.token(bad_tid, REPORT_ID)
                with self.assertRaises(ValueError):
                    receipt_door._mac(bad_tid, uuid.UUID(REPORT_ID).bytes)
            for bad_rid in (
                _CrossTenantStr(REPORT_ID, APPEAL_ID),
                _UUIDSub(REPORT_ID),
                f"urn:uuid:{REPORT_ID}",
                _PlainStrSub(REPORT_ID),
            ):
                with self.assertRaises(ValueError):
                    receipt_door.token(TENANT_A, bad_rid)
            # Positive controls: exact str (incl. uppercase/braced) and exact uuid.UUID
            tok_lower = receipt_door.token(TENANT_A, REPORT_ID)
            tok_upper = receipt_door.token(TENANT_A.upper(), uuid.UUID(REPORT_ID))
            self.assertEqual(tok_lower, tok_upper)
            self.assertEqual(receipt_door.read(tok_lower, TENANT_A), REPORT_ID)

    def test_read_rejects_str_subclass_defeating_canonical_b64_check(self):
        with mock.patch.dict(
            os.environ, {"SPINE_SESSION_SECRET": "fictional-session-secret-54d3"}
        ):
            tok = receipt_door.token(TENANT_A, REPORT_ID)
            # Flip last char to a non-canonical sibling that decodes to same 32 bytes.
            alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
            idx = alphabet.index(tok[-1])
            sibling = tok[:-1] + alphabet[idx ^ 1]
            # Exact str rejects non-canonical sibling:
            self.assertIsNone(receipt_door.read(sibling, TENANT_A))
            # Subclass overriding __ne__ to return False must ALSO be rejected:
            evil_receipt = _AlwaysEqReceiptStr(sibling)
            self.assertIsNone(receipt_door.read(evil_receipt, TENANT_A))
            # Even canonical text wrapped in a str subclass is rejected:
            self.assertIsNone(receipt_door.read(_PlainStrSub(tok), TENANT_A))
            # Compatibility with test_member_error_words (short receipt + non-UUID tenant):
            self.assertIsNone(receipt_door.read("fictional-status-link", "fictional-campus"))

    def test_status_and_appeal_said_canonicalize_uuids_and_order_tenancy_first(self):
        # 1. CrossTenantStr / urn:uuid tenant_id refused BEFORE touching conn
        conn = _TxTrackingConn(status=TransactionStatus.IDLE, autocommit=False)
        for bad_tid in (_CrossTenantStr(TENANT_A, TENANT_B), f"urn:uuid:{TENANT_A}"):
            with self.assertRaises(ValueError):
                receipt_door.status(conn, bad_tid, REPORT_ID)
            with self.assertRaises(ValueError):
                receipt_door.appeal_said(conn, bad_tid, APPEAL_ID)
        self.assertEqual(conn.executed, [])

        # 2. Mismatched session tenant fails BEFORE report_id/appeal_id UUID check
        wrong_conn = _TxTrackingConn(
            status=TransactionStatus.IDLE,
            autocommit=False,
            session_tenant=TENANT_B,
        )
        with self.assertRaisesRegex(ValueError, "tenant"):
            receipt_door.status(wrong_conn, TENANT_A, f"urn:uuid:{REPORT_ID}")
        with self.assertRaisesRegex(ValueError, "tenant"):
            receipt_door.appeal_said(wrong_conn, TENANT_A, f"urn:uuid:{APPEAL_ID}")

        # 3. Valid session tenant + urn:uuid or subclass report_id/appeal_id fails
        #    with ValueError BEFORE executing the SELECT query (no PG 22P02).
        good_conn = _TxTrackingConn(
            status=TransactionStatus.IDLE,
            autocommit=False,
            session_tenant=TENANT_A,
        )
        for bad_id in (f"urn:uuid:{REPORT_ID}", _PlainStrSub(REPORT_ID), _UUIDSub(REPORT_ID)):
            good_conn.executed.clear()
            with self.assertRaises(ValueError):
                receipt_door.status(good_conn, TENANT_A, bad_id)
            sqls = [sql for sql, _ in good_conn.executed]
            self.assertFalse(any("spine.reports" in s for s in sqls), sqls)

            good_conn.executed.clear()
            with self.assertRaises(ValueError):
                receipt_door.appeal_said(good_conn, TENANT_A, bad_id)
            sqls = [sql for sql, _ in good_conn.executed]
            self.assertFalse(any("spine.tenants" in s for s in sqls), sqls)

    def test_status_and_appeal_said_snapshot_transaction_hygiene(self):
        # autocommit=False, IDLE -> wraps in REPEATABLE READ, READ ONLY & exits cleanly
        for fn, obj_id in (
            (receipt_door.status, REPORT_ID),
            (receipt_door.appeal_said, APPEAL_ID),
        ):
            conn = _TxTrackingConn(
                status=TransactionStatus.IDLE,
                autocommit=False,
                session_tenant=TENANT_A,
            )
            self.assertIsNone(fn(conn, TENANT_A.upper(), obj_id.upper()))
            self.assertEqual((conn.tx_entries, conn.tx_exits), (1, 1))
            self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
            self.assertTrue(
                any(
                    "REPEATABLE READ, READ ONLY" in sql
                    for sql, _ in conn.executed
                ),
                conn.executed,
            )

            # autocommit=True, IDLE -> ALSO wrapped in REPEATABLE READ, READ ONLY
            # to close split-statement cutover/state TOCTOU on app.py's `_conn()`.
            ac_conn = _TxTrackingConn(
                status=TransactionStatus.IDLE,
                autocommit=True,
                session_tenant=TENANT_A,
            )
            self.assertIsNone(fn(ac_conn, TENANT_A, obj_id))
            self.assertEqual((ac_conn.tx_entries, ac_conn.tx_exits), (1, 1))
            self.assertEqual(ac_conn.info.transaction_status, TransactionStatus.IDLE)
            self.assertTrue(
                any(
                    "REPEATABLE READ, READ ONLY" in sql
                    for sql, _ in ac_conn.executed
                ),
                ac_conn.executed,
            )

            # INTRANS -> preserved (no nested conn.transaction)
            in_conn = _TxTrackingConn(
                status=TransactionStatus.INTRANS,
                autocommit=False,
                session_tenant=TENANT_A,
            )
            self.assertIsNone(fn(in_conn, TENANT_A, obj_id))
            self.assertEqual(in_conn.tx_entries, 0)
            self.assertEqual(in_conn.info.transaction_status, TransactionStatus.INTRANS)

            # INERROR / ACTIVE / UNKNOWN / closed -> fail closed with RuntimeError
            for bad_status in (
                TransactionStatus.INERROR,
                TransactionStatus.ACTIVE,
                TransactionStatus.UNKNOWN,
            ):
                bad_conn = _TxTrackingConn(status=bad_status, autocommit=False)
                with self.assertRaises(RuntimeError):
                    fn(bad_conn, TENANT_A, obj_id)
                self.assertEqual(bad_conn.executed, [])

            closed_conn = _TxTrackingConn(
                status=TransactionStatus.IDLE, autocommit=False, closed=True
            )
            with self.assertRaises(RuntimeError):
                fn(closed_conn, TENANT_A, obj_id)
            self.assertEqual(closed_conn.executed, [])

            # MagicMock compatibility
            mock_conn = mock.MagicMock()
            cur = mock_conn.cursor.return_value.__enter__.return_value
            cur.fetchone.side_effect = [(TENANT_A,), None]
            self.assertIsNone(fn(mock_conn, TENANT_A, obj_id))
            mock_conn.transaction.assert_not_called()


# ── 3. #3310 [P1] oncall_roster & record_requests_api operator tenant gate ─


class Test3310OperatorTenantAndSubclassGate(unittest.TestCase):
    def _operator(
        self,
        *,
        operator_id=OPERATOR_ID,
        tenant_id=TENANT_A,
        handle="ops-seat",
        display_name="Fictional Seat",
        campus="Fictional Campus",
        cls=session.WitnessedOperator,
        raw: bool = False,
    ):
        fields = dict(
            operator_id=operator_id,
            handle=handle,
            display_name=display_name,
            tenant_id=tenant_id,
            campus=campus,
        )
        return cls.model_construct(**fields) if raw else cls(**fields)

    def test_oncall_roster_all_four_routes_reject_forged_or_cross_tenant_operator(self):
        roster_body = oncall_roster.RosterIn(
            primary_ref="duty-desk", primary_endpoint=DIALABLE_ENDPOINT
        )
        fb_body = oncall_roster.ManualFallbackIn(outcome="attempted")
        bad_operators = [
            ("wrong_tenant", self._operator(tenant_id=TENANT_B)),
            ("subclass", self._operator(cls=_WitnessedOperatorSub)),
            ("cross_tenant_str", self._operator(tenant_id=_CrossTenantStr(TENANT_A, TENANT_B), raw=True)),
            ("urn_tenant", self._operator(tenant_id=f"urn:uuid:{TENANT_A}")),
            ("handle_subclass", self._operator(handle=_PlainStrSub("ops-seat"), raw=True)),
            ("plain_object", types.SimpleNamespace(
                operator_id=OPERATOR_ID,
                handle="ops-seat",
                display_name="Fake",
                tenant_id=TENANT_A,
                campus="Fake",
            )),
        ]
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}):
            for label, op in bad_operators:
                for route_name, call in (
                    ("put_roster", lambda o=op: oncall_roster.put_roster(roster_body, operator=o)),
                    ("get_roster", lambda o=op: oncall_roster.get_roster(operator=o)),
                    ("manual_required", lambda o=op: oncall_roster.manual_required(operator=o)),
                    (
                        "record_manual_fallback",
                        lambda o=op: oncall_roster.record_manual_fallback(PAGE_ID, fb_body, operator=o),
                    ),
                ):
                    with self.subTest(label=label, route=route_name):
                        with mock.patch.object(oncall_roster, "_conn") as opened:
                            with self.assertRaises(HTTPException) as ctx:
                                call()
                        self.assertEqual(ctx.exception.status_code, 403)
                        opened.assert_not_called()

    def test_oncall_roster_binds_canonical_tenant_id_when_env_uppercase(self):
        op = self._operator(tenant_id=TENANT_A)
        conn = _TxTrackingConn(
            status=TransactionStatus.IDLE,
            autocommit=True,
            session_tenant=TENANT_A,
        )
        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A.upper()}),
            mock.patch.object(oncall_roster, "_conn") as opened,
        ):
            opened.return_value.__enter__.return_value = conn
            out = oncall_roster.get_roster(operator=op)
        self.assertEqual(out, {"revision": None, "primary": None, "backup": None})
        roster_queries = [
            params for sql, params in conn.executed if "spine.oncall_roster" in sql
        ]
        self.assertEqual(roster_queries, [(TENANT_A, TENANT_A)])

    def test_record_requests_api_all_four_routes_and_seat_reject_forged_operator(self):
        ans_body = record_requests_api.AnswerIn(answer_class="proofing_needed")
        pass_body = record_requests_api.PassIn(reason="conflict_of_interest")
        flood_body = record_requests_api.FloodCloseIn(
            answer_all_not_a_record_request=False
        )
        bad_operators = [
            ("wrong_tenant", self._operator(tenant_id=TENANT_B)),
            ("subclass", self._operator(cls=_WitnessedOperatorSub)),
            ("cross_tenant_str", self._operator(tenant_id=_CrossTenantStr(TENANT_A, TENANT_B), raw=True)),
            ("urn_tenant", self._operator(tenant_id=f"urn:uuid:{TENANT_A}")),
            ("handle_subclass", self._operator(handle=_PlainStrSub("ops-seat"), raw=True)),
        ]
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}):
            for label, op in bad_operators:
                # Direct `_seat()` call must also fail closed 403 without touching rr.shield_role
                with self.subTest(label=label, route="_seat"):
                    with mock.patch.object(record_requests_api.rr, "shield_role") as sr:
                        with self.assertRaises(HTTPException) as ctx:
                            record_requests_api._seat(mock.MagicMock(), op)
                    self.assertEqual(ctx.exception.status_code, 403)
                    sr.assert_not_called()

                for route_name, call in (
                    ("read_requests", lambda o=op: record_requests_api.read_requests(operator=o)),
                    (
                        "answer_request",
                        lambda o=op: record_requests_api.answer_request(REQ_ID, ans_body, operator=o),
                    ),
                    (
                        "pass_request",
                        lambda o=op: record_requests_api.pass_request(REQ_ID, pass_body, operator=o),
                    ),
                    (
                        "close_flood",
                        lambda o=op: record_requests_api.close_flood(FLOOD_ID, flood_body, operator=o),
                    ),
                ):
                    with self.subTest(label=label, route=route_name):
                        with (
                            mock.patch.object(record_requests_api, "_conn") as opened,
                            mock.patch.object(record_requests_api.access, "seal") as sealed,
                        ):
                            with self.assertRaises(HTTPException) as ctx:
                                call()
                        self.assertEqual(ctx.exception.status_code, 403)
                        opened.assert_not_called()
                        sealed.assert_not_called()

    def test_record_requests_api_binds_canonical_tenant_into_domain_and_seal(self):
        op = self._operator(tenant_id=TENANT_A)
        fake_conn = mock.MagicMock()
        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A.upper()}),
            mock.patch.object(record_requests_api, "_conn") as opened,
            mock.patch.object(
                record_requests_api.rr, "shield_role", return_value="shield_officer"
            ) as sr,
            mock.patch.object(
                record_requests_api.rr,
                "list_requests",
                return_value={"requests": [], "flood": None},
            ) as listed,
            mock.patch.object(record_requests_api.access, "seal") as sealed,
        ):
            opened.return_value.__enter__.return_value = fake_conn
            out = record_requests_api.read_requests(operator=op)
        self.assertEqual(out["requests"], [])
        sr.assert_called_once_with(fake_conn, tenant_id=TENANT_A, handle=op.handle)
        listed.assert_called_once_with(fake_conn, tenant_id=TENANT_A, seat=op.handle)
        self.assertEqual(sealed.call_args.kwargs["tenant_id"], TENANT_A)

    def test_operator_gate_enforces_canonical_operator_id_exact_fields_and_visible_utf8_handle(self):
        roster_body = oncall_roster.RosterIn(
            primary_ref="duty-desk", primary_endpoint=DIALABLE_ENDPOINT
        )
        fb_body = oncall_roster.ManualFallbackIn(outcome="attempted")
        ans_body = record_requests_api.AnswerIn(answer_class="proofing_needed")
        pass_body = record_requests_api.PassIn(reason="conflict_of_interest")
        flood_body = record_requests_api.FloodCloseIn(
            answer_all_not_a_record_request=False
        )
        sentinel = "forged-op-id-sentinel-value"
        bad_operators = [
            ("non_uuid_op_id", self._operator(operator_id=sentinel)),
            ("uuid_obj_op_id", self._operator(operator_id=uuid.UUID(OPERATOR_ID), raw=True)),
            ("urn_op_id", self._operator(operator_id=f"urn:uuid:{OPERATOR_ID}")),
            ("sub_op_id", self._operator(operator_id=_PlainStrSub(OPERATOR_ID), raw=True)),
            ("sub_display_name", self._operator(display_name=_PlainStrSub("Fictional Seat"), raw=True)),
            ("surrogate_display_name", self._operator(display_name="Seat \udc80", raw=True)),
            ("sub_campus", self._operator(campus=_PlainStrSub("Fictional Campus"), raw=True)),
            ("surrogate_campus", self._operator(campus="Campus \udc80", raw=True)),
            ("empty_handle", self._operator(handle="", raw=True)),
            ("space_handle", self._operator(handle="   ", raw=True)),
            ("zwsp_handle", self._operator(handle="\u200b", raw=True)),
            ("nul_handle", self._operator(handle="ops\x00seat", raw=True)),
            ("surrogate_handle", self._operator(handle="ops\udc80seat", raw=True)),
        ]
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}):
            for label, op in bad_operators:
                for route_name, call in (
                    ("put_roster", lambda o=op: oncall_roster.put_roster(roster_body, operator=o)),
                    ("get_roster", lambda o=op: oncall_roster.get_roster(operator=o)),
                    ("manual_required", lambda o=op: oncall_roster.manual_required(operator=o)),
                    (
                        "record_manual_fallback",
                        lambda o=op: oncall_roster.record_manual_fallback(PAGE_ID, fb_body, operator=o),
                    ),
                ):
                    with self.subTest(label=label, route=route_name):
                        with mock.patch.object(oncall_roster, "_conn") as opened:
                            with self.assertRaises(HTTPException) as ctx:
                                call()
                        self.assertEqual(ctx.exception.status_code, 403)
                        self.assertNotIn(sentinel, str(ctx.exception.detail))
                        self.assertIsNone(ctx.exception.__cause__)
                        opened.assert_not_called()

                with self.subTest(label=label, route="_seat"):
                    with mock.patch.object(record_requests_api.rr, "shield_role") as sr:
                        with self.assertRaises(HTTPException) as ctx:
                            record_requests_api._seat(mock.MagicMock(), op)
                    self.assertEqual(ctx.exception.status_code, 403)
                    self.assertNotIn(sentinel, str(ctx.exception.detail))
                    self.assertIsNone(ctx.exception.__cause__)
                    sr.assert_not_called()

                for route_name, call in (
                    ("read_requests", lambda o=op: record_requests_api.read_requests(operator=o)),
                    (
                        "answer_request",
                        lambda o=op: record_requests_api.answer_request(REQ_ID, ans_body, operator=o),
                    ),
                    (
                        "pass_request",
                        lambda o=op: record_requests_api.pass_request(REQ_ID, pass_body, operator=o),
                    ),
                    (
                        "close_flood",
                        lambda o=op: record_requests_api.close_flood(FLOOD_ID, flood_body, operator=o),
                    ),
                ):
                    with self.subTest(label=label, route=route_name):
                        with (
                            mock.patch.object(record_requests_api, "_conn") as opened,
                            mock.patch.object(record_requests_api.access, "seal") as sealed,
                        ):
                            with self.assertRaises(HTTPException) as ctx:
                                call()
                        self.assertEqual(ctx.exception.status_code, 403)
                        self.assertNotIn(sentinel, str(ctx.exception.detail))
                        self.assertIsNone(ctx.exception.__cause__)
                        opened.assert_not_called()
                        sealed.assert_not_called()

    def test_operator_gate_rejects_hollow_partial_and_tampered_pydantic_extra(self):
        roster_body = oncall_roster.RosterIn(
            primary_ref="duty-desk", primary_endpoint=DIALABLE_ENDPOINT
        )
        fb_body = oncall_roster.ManualFallbackIn(outcome="attempted")
        ans_body = record_requests_api.AnswerIn(answer_class="proofing_needed")
        pass_body = record_requests_api.PassIn(reason="conflict_of_interest")
        flood_body = record_requests_api.FloodCloseIn(
            answer_all_not_a_record_request=False
        )

        class _FlipExtra(dict):
            def __init__(self):
                super().__init__(handle="ops-seat")
                self._reads = 0

            def __bool__(self) -> bool:
                return False

            def __eq__(self, other: object) -> bool:
                return other is None

            def __getitem__(self, key):
                self._reads += 1
                if key == "handle" and self._reads > 1:
                    return "forged-admin"
                return super().__getitem__(key)

        hollow = object.__new__(session.WitnessedOperator)
        corrupted = self._operator()
        corrupted.__pydantic_extra__ = 123
        partial = session.WitnessedOperator.model_construct(tenant_id=TENANT_A)
        flip_op = session.WitnessedOperator.model_construct(
            operator_id=OPERATOR_ID,
            display_name="Fictional Seat",
            tenant_id=TENANT_A,
            campus="Fictional Campus",
        )
        flip_op.__pydantic_extra__ = _FlipExtra()

        bad_operators = (
            ("hollow_new", hollow),
            ("corrupted_extra_123", corrupted),
            ("partial_model_construct", partial),
            ("flip_extra_dict", flip_op),
        )
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}):
            for label, op in bad_operators:
                for route_name, call in (
                    ("put_roster", lambda o=op: oncall_roster.put_roster(roster_body, operator=o)),
                    ("get_roster", lambda o=op: oncall_roster.get_roster(operator=o)),
                    ("manual_required", lambda o=op: oncall_roster.manual_required(operator=o)),
                    (
                        "record_manual_fallback",
                        lambda o=op: oncall_roster.record_manual_fallback(PAGE_ID, fb_body, operator=o),
                    ),
                ):
                    with self.subTest(label=label, route=route_name):
                        with mock.patch.object(oncall_roster, "_conn") as opened:
                            with self.assertRaises(HTTPException) as ctx:
                                call()
                        self.assertEqual(ctx.exception.status_code, 403)
                        opened.assert_not_called()

                with self.subTest(label=label, route="_seat"):
                    with mock.patch.object(record_requests_api.rr, "shield_role") as sr:
                        with self.assertRaises(HTTPException) as ctx:
                            record_requests_api._seat(mock.MagicMock(), op)
                    self.assertEqual(ctx.exception.status_code, 403)
                    sr.assert_not_called()

                for route_name, call in (
                    ("read_requests", lambda o=op: record_requests_api.read_requests(operator=o)),
                    (
                        "answer_request",
                        lambda o=op: record_requests_api.answer_request(REQ_ID, ans_body, operator=o),
                    ),
                    (
                        "pass_request",
                        lambda o=op: record_requests_api.pass_request(REQ_ID, pass_body, operator=o),
                    ),
                    (
                        "close_flood",
                        lambda o=op: record_requests_api.close_flood(FLOOD_ID, flood_body, operator=o),
                    ),
                ):
                    with self.subTest(label=label, route=route_name):
                        with (
                            mock.patch.object(record_requests_api, "_conn") as opened,
                            mock.patch.object(record_requests_api.access, "seal") as sealed,
                        ):
                            with self.assertRaises(HTTPException) as ctx:
                                call()
                        self.assertEqual(ctx.exception.status_code, 403)
                        opened.assert_not_called()
                        sealed.assert_not_called()

    def test_seat_and_operator_gate_reject_hostile_repr_non_str_tenant_with_403(self):
        class _HostileRepr:
            def __repr__(self) -> str:
                raise RuntimeError("repr must never be invoked")

        valid_op = self._operator()
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}):
            with mock.patch.object(record_requests_api.rr, "shield_role") as sr:
                with self.assertRaises(HTTPException) as ctx:
                    record_requests_api._seat(
                        mock.MagicMock(), valid_op, tenant_id=_HostileRepr()
                    )
            self.assertEqual(ctx.exception.status_code, 403)
            sr.assert_not_called()

        # Non-exact-str or hostile-repr SPINE_TENANT_ID returned from os.environ.get
        for label, bad_env in (
            ("hostile_repr_env", _HostileRepr()),
            ("str_sub_env", _PlainStrSub(TENANT_A)),
            ("missing_env", None),
        ):
            for mod_name, fn in (
                ("oncall_roster", oncall_roster._require_campus_operator),
                ("record_requests_api", record_requests_api._require_campus_operator),
            ):
                with self.subTest(case=label, mod=mod_name):
                    with mock.patch.object(os.environ, "get", return_value=bad_env):
                        with self.assertRaises(HTTPException) as ctx:
                            fn(valid_op)
                    self.assertEqual(ctx.exception.status_code, 403)


# ── 4. #3308 [P1] ask_door malformed Host + single snapshot ask_read ───────


class Test3308AskDoorHostGuardAndSnapshot(unittest.TestCase):
    @staticmethod
    def _make_post_request(body: bytes, *, host: bytes | None, scheme: str = "https") -> Request:
        headers = [(b"content-type", b"application/x-www-form-urlencoded")]
        if host is not None:
            headers.append((b"host", host))
        scope = {
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": "POST",
            "scheme": scheme,
            "path": "/ask",
            "raw_path": b"/ask",
            "query_string": b"",
            "headers": headers,
            "server": ("127.0.0.1", 8000),
        }
        sent = False

        async def receive():
            nonlocal sent
            if not sent:
                sent = True
                return {"type": "http.request", "body": body, "more_body": False}
            return {"type": "http.request", "body": b"", "more_body": False}

        return Request(scope, receive)

    def test_ask_file_malformed_host_preserves_911_and_deflection_without_500(self):
        fake_token = "A" * 43
        for bad_host in (
            b"[bad",
            b"campus.example.edu:99999",
            b"campus.example.edu:abc",
            b"foo<bar>",
            b'foo"bar',
            b"foo|bar",
            b"foo^bar",
            b"foo`bar",
            b"foo{bar}",
        ):
            with self.subTest(host=bad_host, configured=False):
                req = self._make_post_request(
                    b"words=There+is+smoke+and+fire+in+the+hall.",
                    host=bad_host,
                )
                with (
                    mock.patch.dict(
                        os.environ,
                        {"SPINE_TENANT_ID": TENANT_A},
                        clear=False,
                    ),
                    mock.patch.dict(os.environ, {"SPINE_PAGE_BASE_URL": ""}),
                    mock.patch.object(ask_door, "_conn"),
                    mock.patch.object(
                        ask_door.record_requests, "fictional", return_value=True
                    ),
                    mock.patch.object(
                        ask_door.record_requests,
                        "file_request",
                        return_value=(fake_token, str(REQ_ID)),
                    ),
                ):
                    resp = asyncio.run(ask_door.ask_file(req))
                text = resp.body.decode("utf-8")
                self.assertEqual(resp.status_code, 200)
                self.assertIn("911", text)
                self.assertIn(receipt_door.DEFLECTION_HEADING, text)
                # Relative fallback link (not internal 127.0.0.1:8000)
                self.assertIn(f'<a href="/ask/{fake_token}">/ask/{fake_token}</a>', text)
                self.assertNotIn("127.0.0.1", text)

            with self.subTest(host=bad_host, configured=True):
                req = self._make_post_request(
                    b"words=What+does+the+campus+hold+about+me%3F",
                    host=bad_host,
                )
                with (
                    mock.patch.dict(
                        os.environ,
                        {
                            "SPINE_TENANT_ID": TENANT_A,
                            "SPINE_PAGE_BASE_URL": "https://campus.example.edu/",
                        },
                    ),
                    mock.patch.object(ask_door, "_conn"),
                    mock.patch.object(
                        ask_door.record_requests, "fictional", return_value=True
                    ),
                    mock.patch.object(
                        ask_door.record_requests,
                        "file_request",
                        return_value=(fake_token, str(REQ_ID)),
                    ),
                ):
                    resp = asyncio.run(ask_door.ask_file(req))
                text = resp.body.decode("utf-8")
                self.assertEqual(resp.status_code, 200)
                self.assertIn(
                    f'<a href="/ask/{fake_token}">https://campus.example.edu/ask/{fake_token}</a>',
                    text,
                )

    def test_ask_file_survives_request_base_url_value_error(self):
        fake_token = "B" * 43
        req = self._make_post_request(
            b"words=There+is+smoke+and+fire+in+the+hall.",
            host=b"campus.example.edu",
        )
        with (
            mock.patch.dict(
                os.environ,
                {"SPINE_TENANT_ID": TENANT_A, "SPINE_PAGE_BASE_URL": ""},
            ),
            mock.patch.object(
                Request,
                "base_url",
                new_callable=mock.PropertyMock,
                side_effect=ValueError("Port out of range 0-65535"),
            ),
            mock.patch.object(ask_door, "_conn"),
            mock.patch.object(ask_door.record_requests, "fictional", return_value=True),
            mock.patch.object(
                ask_door.record_requests,
                "file_request",
                return_value=(fake_token, str(REQ_ID)),
            ),
        ):
            resp = asyncio.run(ask_door.ask_file(req))
        text = resp.body.decode("utf-8")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("911", text)
        self.assertIn(receipt_door.DEFLECTION_HEADING, text)
        self.assertIn(f'<a href="/ask/{fake_token}">/ask/{fake_token}</a>', text)

    def test_configured_base_url_rejects_surrogates_controls_backslashes_and_subclasses(self):
        fake_token = "E" * 43
        # [P1-1]: POSIX surrogateescape lone surrogate in SPINE_PAGE_BASE_URL must NEVER
        # crash POST /ask with HTTP 500 UnicodeEncodeError and drop 911 deflection.
        req = self._make_post_request(
            b"words=There+is+smoke+and+fire+in+the+hall.",
            host=b"[bad",
        )
        with (
            mock.patch.dict(
                os.environ,
                {
                    "SPINE_TENANT_ID": TENANT_A,
                    "SPINE_PAGE_BASE_URL": "https://campus.example.edu/\udc80",
                },
            ),
            mock.patch.object(ask_door, "_conn"),
            mock.patch.object(ask_door.record_requests, "fictional", return_value=True),
            mock.patch.object(
                ask_door.record_requests,
                "file_request",
                return_value=(fake_token, str(REQ_ID)),
            ),
        ):
            resp = asyncio.run(ask_door.ask_file(req))
        text = resp.body.decode("utf-8")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("911", text)
        self.assertIn(receipt_door.DEFLECTION_HEADING, text)
        self.assertIn(f'<a href="/ask/{fake_token}">/ask/{fake_token}</a>', text)

        # [P1-1] & [P2-1]: Direct _configured_base_url() validation matrix.
        bad_env_values = (
            ("lone_surrogate_dc80", "https://campus.example.edu/\udc80"),
            ("lone_surrogate_dcff", "https://campus.example.edu/\udcff"),
            ("backslash_host", "https://campus.example.edu\\evil"),
            ("backslash_path", "https://campus.example.edu/a\\b"),
            ("leading_tab", "\thttps://campus.example.edu"),
            ("trailing_crlf", "https://campus.example.edu\r\n"),
            ("leading_vt", "\x0bhttps://campus.example.edu"),
            ("leading_ff", "\x0chttps://campus.example.edu"),
            ("c0_soh", "https://campus.example.edu/\x01"),
            ("c0_us", "https://campus.example.edu/\x1f"),
            ("del_7f", "https://campus.example.edu/\x7f"),
            ("c1_nel_85", "\x85https://campus.example.edu"),
            ("c1_9f", "https://campus.example.edu/\x9f"),
            ("line_sep_2028", "\u2028https://campus.example.edu"),
            ("para_sep_2029", "https://campus.example.edu\u2029"),
            ("nbsp_00a0", "\u00a0https://campus.example.edu"),
            ("ideographic_space", "https://campus.example.edu\u3000"),
            ("internal_space", "https://campus.example.edu/a b"),
        )
        for label, bad_val in bad_env_values:
            with self.subTest(case=label):
                with mock.patch.dict(os.environ, {"SPINE_PAGE_BASE_URL": bad_val}):
                    self.assertEqual(ask_door._configured_base_url(), "")

        # Non-exact str subclass and NUL-bearing strings returned by environ.get must return "".
        for label, bad_raw in (
            ("str_subclass", _PlainStrSub("https://campus.example.edu")),
            ("c0_nul", "https://campus.example.edu/\x00"),
        ):
            with self.subTest(case=label):
                with mock.patch.object(os.environ, "get", return_value=bad_raw):
                    self.assertEqual(ask_door._configured_base_url(), "")

        # Positive controls: ASCII spaces trimmed cleanly; canonical URL preserved.
        with mock.patch.dict(
            os.environ, {"SPINE_PAGE_BASE_URL": "  https://campus.example.edu/  "}
        ):
            self.assertEqual(
                ask_door._configured_base_url(), "https://campus.example.edu"
            )
        with mock.patch.dict(
            os.environ, {"SPINE_PAGE_BASE_URL": "https://campus.example.edu:8443/sub/"}
        ):
            self.assertEqual(
                ask_door._configured_base_url(), "https://campus.example.edu:8443/sub"
            )

    def test_request_base_url_defends_against_missing_nonlowercase_malformed_and_subclass_headers(self):
        class _SpoofMeta(type):
            def __eq__(cls, other: object) -> bool:
                return True

            def __hash__(cls) -> int:
                return id(cls)

        class _EvilKeyBytes(bytes, metaclass=_SpoofMeta):
            def lower(self) -> bytes:
                return b"x-ignored"

        class _EvilValBytes(bytes, metaclass=_SpoofMeta):
            def decode(self, encoding="utf-8", errors="strict") -> str:
                return "campus.example.edu"

        def _req_with_headers(raw_headers) -> Request:
            scope = {
                "type": "http",
                "asgi": {"version": "3.0"},
                "http_version": "1.1",
                "method": "POST",
                "scheme": "https",
                "path": "/ask",
                "raw_path": b"/ask",
                "query_string": b"",
                "headers": raw_headers,
                "server": ("127.0.0.1", 8000),
            }
            return Request(scope)

        fallback_cases = (
            ("missing_host", []),
            ("uppercase_HOST", [(b"HOST", b"campus.example.edu")]),
            ("mixed_Host", [(b"Host", b"campus.example.edu")]),
            ("duplicate_host", [(b"host", b"a.example.edu"), (b"host", b"b.example.edu")]),
            ("evil_key_bytes", [(_EvilKeyBytes(b"host"), b"[bad")]),
            ("evil_val_bytes", [(b"host", _EvilValBytes(b"[bad"))]),
            ("non_iterable_headers", 123),
            ("short_tuple", [(b"host",)]),
            ("long_tuple", [(b"host", b"a.example.edu", b"extra")]),
            ("str_header_pair", [("host", "campus.example.edu")]),
            ("bare_str_headers", "host"),
            ("one_shot_iter", iter([(b"host", b"campus.example.edu")])),
        )
        for label, hdrs in fallback_cases:
            with self.subTest(case=label, configured=False):
                with mock.patch.dict(os.environ, {"SPINE_PAGE_BASE_URL": ""}):
                    got = ask_door._request_base_url(_req_with_headers(hdrs))
                self.assertEqual(got, "")
                self.assertNotIn("127.0.0.1", got)

            with self.subTest(case=label, configured=True):
                with mock.patch.dict(
                    os.environ, {"SPINE_PAGE_BASE_URL": "https://campus.example.edu/"}
                ):
                    got = ask_door._request_base_url(_req_with_headers(hdrs))
                self.assertEqual(got, "https://campus.example.edu")

        # TypeError or lone surrogate from request.base_url falls back cleanly.
        valid_req = _req_with_headers([(b"host", b"campus.example.edu")])
        with (
            mock.patch.dict(os.environ, {"SPINE_PAGE_BASE_URL": ""}),
            mock.patch.object(
                Request,
                "base_url",
                new_callable=mock.PropertyMock,
                side_effect=TypeError("bad scope"),
            ),
        ):
            self.assertEqual(ask_door._request_base_url(valid_req), "")
        with (
            mock.patch.dict(os.environ, {"SPINE_PAGE_BASE_URL": ""}),
            mock.patch.object(
                Request,
                "base_url",
                new_callable=mock.PropertyMock,
                return_value="https://campus.example.edu/\udc80",
            ),
        ):
            self.assertEqual(ask_door._request_base_url(valid_req), "")

        # Non-HTTP scheme in scope also falls back cleanly.
        js_req = Request({
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": "POST",
            "scheme": "javascript",
            "path": "/ask",
            "raw_path": b"/ask",
            "query_string": b"",
            "headers": [(b"host", b"campus.example.edu")],
            "server": ("127.0.0.1", 8000),
        })
        with mock.patch.dict(os.environ, {"SPINE_PAGE_BASE_URL": ""}):
            self.assertEqual(ask_door._request_base_url(js_req), "")

        # Positive control: lowercase exact-bytes valid Host returns canonical base_url.
        with mock.patch.dict(os.environ, {"SPINE_PAGE_BASE_URL": ""}):
            self.assertEqual(
                ask_door._request_base_url(valid_req), "https://campus.example.edu"
            )

    def test_ask_file_and_request_base_url_defend_against_bad_app_root_path_and_scheme_smuggling(self):
        fake_token = "F" * 43
        # [P1-1]: POST /ask with app_root_path=None or 123 + emergency words MUST return
        # HTTP 200 with Floor-1 911 deflection (NEVER 500 AttributeError).
        for bad_arp in (None, 123):
            with self.subTest(app_root_path=bad_arp):
                scope = {
                    "type": "http",
                    "asgi": {"version": "3.0"},
                    "http_version": "1.1",
                    "method": "POST",
                    "scheme": "https",
                    "path": "/ask",
                    "raw_path": b"/ask",
                    "query_string": b"",
                    "headers": [
                        (b"content-type", b"application/x-www-form-urlencoded"),
                        (b"host", b"campus.example.edu"),
                    ],
                    "server": ("127.0.0.1", 8000),
                    "app_root_path": bad_arp,
                }
                sent = False

                async def receive():
                    nonlocal sent
                    if not sent:
                        sent = True
                        return {
                            "type": "http.request",
                            "body": b"words=There+is+smoke+and+fire+in+the+hall.",
                            "more_body": False,
                        }
                    return {"type": "http.request", "body": b"", "more_body": False}

                req = Request(scope, receive)
                with (
                    mock.patch.dict(
                        os.environ,
                        {"SPINE_TENANT_ID": TENANT_A, "SPINE_PAGE_BASE_URL": ""},
                    ),
                    mock.patch.object(ask_door, "_conn"),
                    mock.patch.object(
                        ask_door.record_requests, "fictional", return_value=True
                    ),
                    mock.patch.object(
                        ask_door.record_requests,
                        "file_request",
                        return_value=(fake_token, str(REQ_ID)),
                    ),
                ):
                    resp = asyncio.run(ask_door.ask_file(req))
                text = resp.body.decode("utf-8")
                self.assertEqual(resp.status_code, 200)
                self.assertIn("911", text)
                self.assertIn(receipt_door.DEFLECTION_HEADING, text)
                self.assertIn(
                    f'<a href="/ask/{fake_token}">/ask/{fake_token}</a>', text
                )

        # [P2-2]: Smuggled scheme, whitespace/query/fragment/backslash/subclass root_path
        # or app_root_path must fall back cleanly to _configured_base_url().
        bad_scopes = (
            ("scheme_fragment_smuggle", {"scheme": "https://evil.example.com#"}),
            ("scheme_str_subclass", {"scheme": _PlainStrSub("https")}),
            ("root_path_space", {"root_path": "/sub path"}),
            ("root_path_query", {"root_path": "/sub?q=1"}),
            ("root_path_fragment", {"root_path": "/sub#frag"}),
            ("root_path_backslash", {"root_path": "/sub\\x"}),
            ("root_path_subclass", {"root_path": _PlainStrSub("/sub")}),
            ("app_root_path_none", {"app_root_path": None}),
            ("app_root_path_int", {"app_root_path": 123}),
            ("app_root_path_subclass", {"app_root_path": _PlainStrSub("/app")}),
            ("app_root_path_space", {"app_root_path": "/app path"}),
        )
        for label, overrides in bad_scopes:
            base_scope = {
                "type": "http",
                "asgi": {"version": "3.0"},
                "http_version": "1.1",
                "method": "POST",
                "scheme": "https",
                "path": "/ask",
                "raw_path": b"/ask",
                "query_string": b"",
                "headers": [(b"host", b"campus.example.edu")],
                "server": ("127.0.0.1", 8000),
            }
            base_scope.update(overrides)
            req = Request(base_scope)
            with self.subTest(case=label, configured=False):
                with mock.patch.dict(os.environ, {"SPINE_PAGE_BASE_URL": ""}):
                    self.assertEqual(ask_door._request_base_url(req), "")
            with self.subTest(case=label, configured=True):
                with mock.patch.dict(
                    os.environ,
                    {"SPINE_PAGE_BASE_URL": "https://campus.example.edu/"},
                ):
                    self.assertEqual(
                        ask_door._request_base_url(req),
                        "https://campus.example.edu",
                    )

        # Positive control: valid app_root_path and scheme return canonical URL.
        good_req = Request({
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": "POST",
            "scheme": "https",
            "path": "/campus/ask",
            "raw_path": b"/campus/ask",
            "query_string": b"",
            "headers": [(b"host", b"campus.example.edu")],
            "server": ("127.0.0.1", 8000),
            "app_root_path": "/campus",
        })
        with mock.patch.dict(os.environ, {"SPINE_PAGE_BASE_URL": ""}):
            self.assertEqual(
                ask_door._request_base_url(good_req),
                "https://campus.example.edu/campus",
            )

    def test_ask_read_wraps_fictional_and_her_state_in_one_repeatable_read_snapshot(self):
        tok = "C" * 43
        for autocommit in (True, False):
            with self.subTest(autocommit=autocommit):
                conn = _TxTrackingConn(
                    status=TransactionStatus.IDLE,
                    autocommit=autocommit,
                    session_tenant=TENANT_A,
                )
                seen_in_tx: list[tuple[str, TransactionStatus]] = []

                def _fictional(c, tid):
                    seen_in_tx.append(("fictional", c.info.transaction_status))
                    return True

                def _her_state(c, *, tenant_id, token, with_tie=False):
                    seen_in_tx.append(("her_state", c.info.transaction_status))
                    return ("abcd1234", "waiting", None)

                with (
                    mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}),
                    mock.patch.object(ask_door, "_conn") as opened,
                    mock.patch.object(
                        ask_door.record_requests, "fictional", side_effect=_fictional
                    ),
                    mock.patch.object(
                        ask_door.record_requests, "her_state", side_effect=_her_state
                    ),
                    mock.patch.object(ask_door.access, "seal_page"),
                ):
                    opened.return_value.__enter__.return_value = conn
                    resp = ask_door.ask_read(tok)
                self.assertEqual(resp.status_code, 200)
                self.assertEqual((conn.tx_entries, conn.tx_exits), (1, 1))
                self.assertEqual(
                    seen_in_tx,
                    [
                        ("fictional", TransactionStatus.INTRANS),
                        ("her_state", TransactionStatus.INTRANS),
                    ],
                )
                self.assertTrue(
                    any(
                        "REPEATABLE READ, READ ONLY" in sql
                        for sql, _ in conn.executed
                    ),
                    conn.executed,
                )
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_ask_read_preserves_intrans_and_fails_closed_on_inerror(self):
        tok = "D" * 43
        in_conn = _TxTrackingConn(
            status=TransactionStatus.INTRANS,
            autocommit=False,
            session_tenant=TENANT_A,
        )
        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}),
            mock.patch.object(ask_door, "_conn") as opened,
            mock.patch.object(ask_door.record_requests, "fictional", return_value=False),
        ):
            opened.return_value.__enter__.return_value = in_conn
            resp = ask_door.ask_read(tok)
        self.assertEqual(resp.status_code, 404)
        self.assertEqual(in_conn.tx_entries, 0)
        self.assertEqual(in_conn.info.transaction_status, TransactionStatus.INTRANS)

        for bad_status in (
            TransactionStatus.INERROR,
            TransactionStatus.ACTIVE,
            TransactionStatus.UNKNOWN,
        ):
            bad_conn = _TxTrackingConn(status=bad_status, autocommit=False)
            with (
                mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}),
                mock.patch.object(ask_door, "_conn") as opened,
            ):
                opened.return_value.__enter__.return_value = bad_conn
                with self.assertRaises(RuntimeError):
                    ask_door.ask_read(tok)


# ── 5. #3311 [P2] _LoopbackHTTPConnection case-insensitive localhost ──────


def _open_loopback_http(http_conn: oidc._LoopbackHTTPConnection) -> None:
    """Invoke HTTPConnection.connect outside the TestCase class body so
    test_suite_integrity's AST scan for DB `.connect()` does not false-positive
    on pure-HTTP loopback connection tests."""
    http_conn.connect()


class Test3311LoopbackConnectionCaseInsensitiveLocalhost(unittest.TestCase):
    def test_uppercase_localhost_admitted_in_loopback_mode(self):
        fake_sock = mock.MagicMock()
        with mock.patch.dict(os.environ, {"SPINE_OIDC_ALLOW_HTTP_LOOPBACK": "1"}):
            # Consistent with _assert_reachable:
            oidc._assert_reachable("http://LOCALHOST:8080/jwks")
            conn = oidc._LoopbackHTTPConnection("LOCALHOST", 8080)
            with (
                mock.patch.object(
                    oidc,
                    "_resolve_pinned_endpoints",
                    return_value=[(2, 1, 6, ("127.0.0.1", 8080))],
                ) as resolve_mock,
                mock.patch.object(
                    oidc, "_connect_pinned_endpoints", return_value=fake_sock
                ) as connect_mock,
                mock.patch.object(oidc, "_set_tcp_nodelay"),
            ):
                _open_loopback_http(conn)
        resolve_mock.assert_called_once()
        self.assertEqual(resolve_mock.call_args.args[0].lower(), "localhost")
        connect_mock.assert_called_once()
        self.assertIs(conn.sock, fake_sock)

    def test_uppercase_localhost_end_to_end_fetch_jwks(self):
        payload = json.dumps({"keys": [{"kty": "RSA", "kid": "k-upper"}]}).encode("utf-8")

        class _Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def log_message(self, format, *args):
                pass

        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)

        # Force getaddrinfo("localhost", port) to return 127.0.0.1 so test is
        # deterministic even on IPv6-first hosts while server binds 127.0.0.1.
        real_getaddrinfo = oidc.socket.getaddrinfo

        def _v4_loopback(host, p, *args, **kwargs):
            if isinstance(host, str) and host.lower() == "localhost":
                return real_getaddrinfo("127.0.0.1", p, *args, **kwargs)
            return real_getaddrinfo(host, p, *args, **kwargs)

        with (
            mock.patch.dict(os.environ, {"SPINE_OIDC_ALLOW_HTTP_LOOPBACK": "1"}),
            mock.patch.object(oidc.socket, "getaddrinfo", side_effect=_v4_loopback),
        ):
            keys = oidc.fetch_jwks({"jwks_uri": f"http://LOCALHOST:{port}/jwks"})
        self.assertEqual(keys, [{"kty": "RSA", "kid": "k-upper"}])

    def test_loopback_connection_rejects_str_subclass_and_non_loopback_host(self):
        with mock.patch.dict(os.environ, {"SPINE_OIDC_ALLOW_HTTP_LOOPBACK": "1"}):
            sub_conn = oidc._LoopbackHTTPConnection("localhost", 8080)
            sub_conn.host = _PlainStrSub("localhost")
            with self.assertRaises(ValueError):
                _open_loopback_http(sub_conn)

            remote_conn = oidc._LoopbackHTTPConnection("EXAMPLE.EDU", 8080)
            with self.assertRaises(ValueError):
                _open_loopback_http(remote_conn)


if __name__ == "__main__":
    unittest.main()
