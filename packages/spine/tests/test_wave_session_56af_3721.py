"""Batch 56AF (`Closes #3721`) — Red-first zero-DB regression witnesses for
`packages/spine/api/session.py`.

Zero-database tests (imports no `db_util`, opens no sockets or DB connections).
Fictional data only (`example.edu`, synthetic UUIDs).

Defects witnessed red-first before editing `packages/spine/api/session.py`:
  1. `require_operator()` compat-path bypass (`L738-758`):
     - Rejects non-UUID / `urn:uuid:` / subclass / cross-tenant `op` and `tid`
       strictly BEFORE invoking `_resolve_operator()` or `_session_is_open()`.
     - Enforces exact `WitnessedOperator` type, canonical UUID `operator_id`
       and `tenant_id`, visible single-line `handle`/`display_name`/`campus`,
       and `tenant_id == _env_tenant_id()` on BOTH stock and compat paths.
     - Requires `_session_is_open(session_id) is True` (exact `bool`, never
       truthy `'false'`, `1`, or hostile `__bool__`).
  2. `oidc_callback()` transient DB outage HTTP 500 (`L1185-1199`):
     - Unwraps exact-type `BaseException` `__cause__`/`__context__` chain
       (with cycle guard and descriptor reads) when `assert_session_tenant()`
       wraps a transient `psycopg.Error` (excluding `InvalidTextRepresentation`)
       into `ValueError`: logs class name only and completes sign-in (303 +
       `SESSION_COOKIE`).
     - Keeps genuine tenancy mismatches (unset/wrong `app.tenant_id`,
       `InvalidTextRepresentation`, detached `from None`, `@property __class__`
       and `@property __cause__` spoofs, and cyclic causes) fail-closed (500 /
       `ValueError`, zero `SESSION_COOKIE`).
  3. `mint_token()`, `_mint_flow()`, and `_verify_token()` hygiene:
     - Enforces exact storable non-empty single-line `str` claims (refusing
       `str` subclasses, NUL, lone surrogates, controls/newlines, bidi
       controls, invisible-only values) without echoing untrusted values.
     - Enforces finite non-`bool` bounded `now` (refusing `bool`, `int`/`float`
       subclasses, `NaN`/`Inf`, negative, and out-of-range values like
       `10**5000` / `1e308`), with `allow_nan=False` in `json.dumps`.
     - Enforces exact `type(payload) is not dict` in `_verify_token()`.
"""
from __future__ import annotations

import ast
import contextlib
import json
import os
import pathlib
import sys
import unittest
import uuid
from types import SimpleNamespace
from unittest import mock

import psycopg

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi import HTTPException  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from starlette.requests import Request  # noqa: E402

from packages.spine.api import app as api  # noqa: E402
from packages.spine.api import oidc, session  # noqa: E402

_SESSION_PATH = (
    pathlib.Path(__file__).resolve().parents[1] / "api" / "session.py"
)

TENANT_A = "00000000-0000-4000-8000-000000003721"
TENANT_B = "00000000-0000-4000-8000-000000003722"
OPERATOR_ID = "00000000-0000-4000-8000-00000000a721"
SESSION_ID = "00000000-0000-4000-8000-00000000b721"
SESSION_SECRET = "fictional-wave56af-session-secret-key"
ISSUER = "https://idp.example.edu"
SUBJECT = "meridian|fictional-wave56af-subject"
SESSION_LOG = "packages.spine.api.session"
FIXED_NOW = 1_780_000_000


class _SpoofEqMeta(type):
    __hash__ = type.__hash__

    def __eq__(cls, other: object) -> bool:
        return True


class _SpoofStr(str, metaclass=_SpoofEqMeta):
    pass


class _EvilStr(str):
    """`str` subclass whose methods raise if `isinstance(..., str)` lets it past."""

    def __contains__(self, _item: object) -> bool:
        raise RuntimeError("EvilStr.__contains__ must never run")

    def encode(self, *_args, **_kwargs) -> bytes:
        raise RuntimeError("EvilStr.encode must never run")


class _CrossTenantStr(str):
    def __new__(cls, actual: str, *, claimed: str):
        obj = super().__new__(cls, actual)
        obj._claimed = claimed
        return obj

    def __eq__(self, other: object) -> bool:
        if other == self._claimed:
            return True
        return super().__eq__(other)

    def __ne__(self, other: object) -> bool:
        return not self.__eq__(other)

    def __hash__(self) -> int:
        return hash(self._claimed)


class _IntSub(int):
    pass


class _FloatSub(float):
    pass


class _DictSub(dict):
    pass


class _SpoofDictSub(dict, metaclass=_SpoofEqMeta):
    pass


class _SpoofClassDict:
    @property
    def __class__(self):
        return dict

    def get(self, key: str, default=None):
        if key == "exp":
            return FIXED_NOW + 3600
        return default


class _HostileRepr:
    def __repr__(self) -> str:
        raise RuntimeError("hostile __repr__ must never run")

    def __str__(self) -> str:
        raise RuntimeError("hostile __str__ must never run")


class _HostileBool:
    def __bool__(self) -> bool:
        raise RuntimeError("hostile __bool__ must never run")


class _SpoofOpMeta(type(session.WitnessedOperator)):
    __hash__ = type.__hash__

    def __eq__(cls, other: object) -> bool:
        return True


class _ForgedOperatorSub(session.WitnessedOperator, metaclass=_SpoofOpMeta):
    pass


class _SpoofOpError(Exception):
    """Adversarial exception whose `__class__` property lies about being
    `psycopg.OperationalError`."""

    @property
    def __class__(self):
        return psycopg.OperationalError


class _SpoofCauseValueError(ValueError):
    """Adversarial `ValueError` subclass whose `__cause__` property lies about
    wrapping a transient `psycopg.OperationalError`."""

    @property
    def __cause__(self):
        return psycopg.OperationalError("spoofed cause")

    @property
    def __context__(self):
        return psycopg.OperationalError("spoofed context")


def _forbid_db(*_args, **_kwargs):
    raise AssertionError("forbidden DB access reached")


def _sign_payload(payload: dict) -> str:
    msg = session._b64e(
        json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    )
    return f"{msg}.{session._sign(msg)}"


def _valid_operator(
    *,
    operator_id: str = OPERATOR_ID,
    tenant_id: str = TENANT_A,
    handle: str = "ops-fictional",
    display_name: str = "Fictional Ops",
    campus: str = "Meridian Ridge",
) -> session.WitnessedOperator:
    return session.WitnessedOperator(
        operator_id=operator_id,
        handle=handle,
        display_name=display_name,
        tenant_id=tenant_id,
        campus=campus,
    )


class _StubCursor:
    def __init__(self, conn: "_StubConn"):
        self._conn = conn
        self._row = None

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql: str, params=None):
        self._conn.executed.append((sql, params))
        if "SELECT spine.current_tenant()" in sql:
            if self._conn.current_tenant_error is not None:
                raise self._conn.current_tenant_error
            self._row = (self._conn.session_tenant,)
            return
        for needle, handler in self._conn.handlers:
            if needle in sql:
                self._row = handler(sql, params) if callable(handler) else handler
                return
        self._row = None

    def fetchone(self):
        return self._row


class _StubConn:
    def __init__(
        self,
        *,
        session_tenant: str | None = TENANT_A,
        current_tenant_error: BaseException | None = None,
        handlers: list[tuple[str, object]] | None = None,
    ):
        self.session_tenant = session_tenant
        self.current_tenant_error = current_tenant_error
        self.handlers = list(handlers or [])
        self.executed: list[tuple[str, object]] = []

    def cursor(self):
        return _StubCursor(self)


def _make_request(*, cookie_header: bytes | None = None) -> Request:
    headers: list[tuple[bytes, bytes]] = []
    if cookie_header is not None:
        headers.append((b"cookie", cookie_header))
    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "GET",
        "scheme": "https",
        "path": "/api/console/session/oidc/callback",
        "raw_path": b"/api/console/session/oidc/callback",
        "query_string": b"",
        "headers": headers,
        "server": ("console.example.edu", 443),
    }
    return Request(scope)


# ── 1. require_operator() compat-path bypass & validation ────────────────────


class RequireOperatorHardeningTests(unittest.TestCase):
    """Defect 1 (#3721): `require_operator()` must validate `op`/`tid` UUIDs,
    enforce `_env_tenant_id()`, validate exact `WitnessedOperator` + single-line
    fields + matching `tenant_id`, and require `_session_is_open(...) is True`."""

    def setUp(self):
        self._env = mock.patch.dict(
            os.environ,
            {
                "SPINE_TENANT_ID": TENANT_A,
                "SPINE_SESSION_SECRET": SESSION_SECRET,
            },
        )
        self._env.start()
        self.addCleanup(self._env.stop)
        self.client = TestClient(api.app, raise_server_exceptions=False)

    def test_compat_path_blocks_invalid_urn_and_cross_tenant_claims_before_resolver(self):
        bad_tokens = (
            ("urn_op", _sign_payload({"op": f"urn:uuid:{OPERATOR_ID}", "tid": TENANT_A, "sid": SESSION_ID, "exp": FIXED_NOW + 3600})),
            ("urn_tid", _sign_payload({"op": OPERATOR_ID, "tid": f"urn:uuid:{TENANT_A}", "sid": SESSION_ID, "exp": FIXED_NOW + 3600})),
            ("malformed_op", _sign_payload({"op": "not-a-uuid", "tid": TENANT_A, "sid": SESSION_ID, "exp": FIXED_NOW + 3600})),
            ("malformed_tid", _sign_payload({"op": OPERATOR_ID, "tid": "not-a-uuid", "sid": SESSION_ID, "exp": FIXED_NOW + 3600})),
            ("cross_tenant_tid", _sign_payload({"op": OPERATOR_ID, "tid": TENANT_B, "sid": SESSION_ID, "exp": FIXED_NOW + 3600})),
        )
        with (
            mock.patch.object(session.time, "time", return_value=FIXED_NOW),
            mock.patch.object(session, "_resolve_operator", return_value=_valid_operator()) as resolve_mock,
            mock.patch.object(session, "_session_is_open", return_value=True) as open_mock,
        ):
            for label, tok in bad_tokens:
                with self.subTest(case=label):
                    resolve_mock.reset_mock()
                    open_mock.reset_mock()
                    with self.assertRaises(HTTPException) as ctx:
                        session.require_operator(session=tok)
                    self.assertEqual(ctx.exception.status_code, 401)
                    self.assertEqual(ctx.exception.detail, session._unwitnessed().detail)
                    resolve_mock.assert_not_called()
                    open_mock.assert_not_called()

        # Also test subclass / hostile claims coming from a mocked `_verify_token`.
        bad_payloads = (
            ("spoof_str_op", {"op": _SpoofStr(OPERATOR_ID), "tid": TENANT_A, "sid": SESSION_ID}),
            ("cross_tenant_str_tid", {"op": OPERATOR_ID, "tid": _CrossTenantStr(TENANT_B, claimed=TENANT_A), "sid": SESSION_ID}),
            ("uninitialized_uuid_op", {"op": object.__new__(uuid.UUID), "tid": TENANT_A, "sid": SESSION_ID}),
            ("hostile_repr_tid", {"op": OPERATOR_ID, "tid": _HostileRepr(), "sid": SESSION_ID}),
        )
        with (
            mock.patch.object(session, "_resolve_operator", return_value=_valid_operator()) as resolve_mock,
            mock.patch.object(session, "_session_is_open", return_value=True) as open_mock,
        ):
            for label, payload in bad_payloads:
                with self.subTest(payload_case=label):
                    resolve_mock.reset_mock()
                    open_mock.reset_mock()
                    with mock.patch.object(session, "_verify_token", return_value=payload):
                        with self.assertRaises(HTTPException) as ctx:
                            session.require_operator(session="fictional.cookie")
                    self.assertEqual(ctx.exception.status_code, 401)
                    resolve_mock.assert_not_called()
                    open_mock.assert_not_called()

    def test_compat_path_requires_exact_bool_true_from_session_is_open(self):
        tok = session.mint_token(OPERATOR_ID, TENANT_A, now=FIXED_NOW)
        non_true_values = (
            ("str_false", "false"),
            ("str_zero", "0"),
            ("int_one", 1),
            ("list_true", [True]),
            ("object_truthy", object()),
            ("hostile_bool", _HostileBool()),
            ("bool_false", False),
            ("none_val", None),
        )
        with (
            mock.patch.object(session.time, "time", return_value=FIXED_NOW),
            mock.patch.object(session, "_resolve_operator", return_value=_valid_operator()),
        ):
            for label, ret_val in non_true_values:
                with self.subTest(session_is_open=label):
                    with mock.patch.object(session, "_session_is_open", return_value=ret_val):
                        with self.assertRaises(HTTPException) as ctx:
                            session.require_operator(session=tok)
                    self.assertEqual(ctx.exception.status_code, 401)
                    self.assertEqual(ctx.exception.detail, session._unwitnessed().detail)

            # Positive control: exact `True` succeeds.
            with mock.patch.object(session, "_session_is_open", return_value=True):
                op = session.require_operator(session=tok)
            self.assertIs(type(op), session.WitnessedOperator)
            self.assertEqual(op.operator_id, OPERATOR_ID)
            self.assertEqual(op.tenant_id, TENANT_A)

    def test_compat_path_refuses_non_witnessed_cross_tenant_hollow_or_malformed_seat(self):
        tok = session.mint_token(OPERATOR_ID, TENANT_A, now=FIXED_NOW)

        hollow_int = object.__new__(session.WitnessedOperator)
        object.__setattr__(hollow_int, "__pydantic_extra__", 123)

        class _HostileExtra:
            def __contains__(self, _key: object) -> bool:
                raise RuntimeError("hostile __pydantic_extra__")

            def __getitem__(self, _key: object) -> object:
                raise RuntimeError("hostile __pydantic_extra__")

        hollow_hostile = object.__new__(session.WitnessedOperator)
        object.__setattr__(hollow_hostile, "__pydantic_extra__", _HostileExtra())

        bad_seats: list[tuple[str, object]] = [
            ("simple_namespace", SimpleNamespace(operator_id=OPERATOR_ID, handle="ops", display_name="Ops", tenant_id=TENANT_A, campus="Meridian")),
            ("plain_dict", {"operator_id": OPERATOR_ID, "handle": "ops", "display_name": "Ops", "tenant_id": TENANT_A, "campus": "Meridian"}),
            ("subclass_spoof_meta", _ForgedOperatorSub(operator_id=OPERATOR_ID, handle="ops", display_name="Ops", tenant_id=TENANT_A, campus="Meridian")),
            ("uninitialized_operator", object.__new__(session.WitnessedOperator)),
            ("empty_model_construct", session.WitnessedOperator.model_construct()),
            ("hollow_non_mapping_extra", hollow_int),
            ("hollow_hostile_extra", hollow_hostile),
            ("cross_tenant_seat", _valid_operator(tenant_id=TENANT_B)),
            ("urn_operator_id", _valid_operator(operator_id=f"urn:uuid:{OPERATOR_ID}")),
            ("urn_tenant_id", _valid_operator(tenant_id=f"urn:uuid:{TENANT_A}")),
            ("non_uuid_operator_id", _valid_operator(operator_id="not-a-uuid")),
            ("model_construct_cross_tenant_str", session.WitnessedOperator.model_construct(operator_id=OPERATOR_ID, handle="ops", display_name="Ops", tenant_id=_CrossTenantStr(TENANT_B, claimed=TENANT_A), campus="Meridian")),
            ("model_construct_spoof_str_handle", session.WitnessedOperator.model_construct(operator_id=OPERATOR_ID, handle=_SpoofStr("ops"), display_name="Ops", tenant_id=TENANT_A, campus="Meridian")),
            ("empty_handle", session.WitnessedOperator.model_construct(operator_id=OPERATOR_ID, handle="", display_name="Ops", tenant_id=TENANT_A, campus="Meridian")),
            ("zwsp_display_name", session.WitnessedOperator.model_construct(operator_id=OPERATOR_ID, handle="ops", display_name="\u200b", tenant_id=TENANT_A, campus="Meridian")),
            ("newline_campus", session.WitnessedOperator.model_construct(operator_id=OPERATOR_ID, handle="ops", display_name="Ops", tenant_id=TENANT_A, campus="Meridian\nEvil")),
            ("nul_handle", session.WitnessedOperator.model_construct(operator_id=OPERATOR_ID, handle="ops\x00x", display_name="Ops", tenant_id=TENANT_A, campus="Meridian")),
            ("surrogate_display_name", session.WitnessedOperator.model_construct(operator_id=OPERATOR_ID, handle="ops", display_name="Ops\ud800x", tenant_id=TENANT_A, campus="Meridian")),
            ("bidi_campus", session.WitnessedOperator.model_construct(operator_id=OPERATOR_ID, handle="ops", display_name="Ops", tenant_id=TENANT_A, campus="Meridian\u202e")),
        ]

        with (
            mock.patch.object(session.time, "time", return_value=FIXED_NOW),
            mock.patch.object(session, "_session_is_open", return_value=True) as open_mock,
        ):
            for label, bad_seat in bad_seats:
                with self.subTest(seat=label):
                    open_mock.reset_mock()
                    with mock.patch.object(session, "_resolve_operator", return_value=bad_seat):
                        with self.assertRaises(HTTPException) as ctx:
                            session.require_operator(session=tok)
                        self.assertEqual(ctx.exception.status_code, 401)
                        self.assertEqual(ctx.exception.detail, session._unwitnessed().detail)
                        open_mock.assert_not_called()

                        # Also drive public HTTP surface `/api/console/session/whoami`.
                        resp = self.client.get(
                            "/api/console/session/whoami",
                            headers={"cookie": f"{session.SESSION_COOKIE}={tok}"},
                        )
                        self.assertEqual(resp.status_code, 401, f"{label}: {resp.text}")
                        self.assertEqual(resp.json()["detail"], session._unwitnessed().detail)

    def test_compat_path_canonicalizes_uppercase_braced_token_and_seat_ids(self):
        tok = _sign_payload(
            {
                "op": f"{{{OPERATOR_ID.upper()}}}",
                "tid": f"{{{TENANT_A.upper()}}}",
                "sid": f"{{{SESSION_ID.upper()}}}",
                "exp": FIXED_NOW + 3600,
            }
        )
        returned_seat = _valid_operator(
            operator_id=f"{{{OPERATOR_ID.upper()}}}",
            tenant_id=f"{{{TENANT_A.upper()}}}",
        )
        with (
            mock.patch.object(session.time, "time", return_value=FIXED_NOW),
            mock.patch.object(session, "_resolve_operator", return_value=returned_seat) as resolve_mock,
            mock.patch.object(session, "_session_is_open", return_value=True) as open_mock,
        ):
            op = session.require_operator(session=tok)
        resolve_mock.assert_called_once_with(OPERATOR_ID, TENANT_A)
        open_mock.assert_called_once_with(SESSION_ID)
        self.assertIs(type(op), session.WitnessedOperator)
        self.assertEqual(op.operator_id, OPERATOR_ID)
        self.assertEqual(op.tenant_id, TENANT_A)

    def test_stock_path_validates_db_row_seat_fields_and_operator_id(self):
        """Stock path (`_resolve_operator` and `_session_is_open` unpatched)
        must still run `_validate_witnessed_operator` on the DB-resolved seat."""
        self.assertIs(session._resolve_operator, session._STOCK_RESOLVE_OPERATOR)
        self.assertIs(session._session_is_open, session._STOCK_SESSION_IS_OPEN)
        tok = session.mint_token(OPERATOR_ID, TENANT_A, now=FIXED_NOW)

        malformed_rows = (
            ("newline_display_name", (OPERATOR_ID, "ops-fictional", "Fictional\nOps", "Meridian Ridge")),
            ("bidi_campus", (OPERATOR_ID, "ops-fictional", "Fictional Ops", "Meridian\u202eRidge")),
            ("nul_handle", (OPERATOR_ID, "ops\x00evil", "Fictional Ops", "Meridian Ridge")),
            ("blank_display_name", (OPERATOR_ID, "ops-fictional", "   ", "Meridian Ridge")),
            ("non_uuid_operator_id", ("not-a-uuid", "ops-fictional", "Fictional Ops", "Meridian Ridge")),
            ("urn_operator_id", (f"urn:uuid:{OPERATOR_ID}", "ops-fictional", "Fictional Ops", "Meridian Ridge")),
        )
        with mock.patch.object(session.time, "time", return_value=FIXED_NOW):
            for label, row in malformed_rows:
                stub = _StubConn(
                    session_tenant=TENANT_A,
                    handlers=[("FROM spine.operators o", row)],
                )

                @contextlib.contextmanager
                def _fake_conn(s=stub):
                    yield s

                with self.subTest(stock_row=label):
                    with mock.patch.object(session, "_conn", _fake_conn):
                        with self.assertRaises(HTTPException) as ctx:
                            session.require_operator(session=tok)
                        self.assertEqual(ctx.exception.status_code, 401)
                        self.assertEqual(ctx.exception.detail, session._unwitnessed().detail)

                        resp = self.client.get(
                            "/api/console/session/whoami",
                            headers={"cookie": f"{session.SESSION_COOKIE}={tok}"},
                        )
                        self.assertEqual(resp.status_code, 401, f"{label}: {resp.text}")
                        self.assertEqual(resp.json()["detail"], session._unwitnessed().detail)

            # Positive control on stock path: valid DB row succeeds in 1 connection.
            ok_stub = _StubConn(
                session_tenant=TENANT_A,
                handlers=[
                    (
                        "FROM spine.operators o",
                        (OPERATOR_ID, "ops-fictional", "Fictional Ops", "Meridian Ridge"),
                    )
                ],
            )

            @contextlib.contextmanager
            def _ok_conn():
                yield ok_stub

            with mock.patch.object(session, "_conn", _ok_conn):
                got = session.require_operator(session=tok)
            self.assertIs(type(got), session.WitnessedOperator)
            self.assertEqual(got.operator_id, OPERATOR_ID)
            self.assertEqual(got.tenant_id, TENANT_A)


# ── 2. oidc_callback() transient DB outage vs genuine tenancy failure ────────


class OidcCallbackTransientDbOutageTests(unittest.TestCase):
    """Defect 2 (#3721): `oidc_callback()` must swallow transient `psycopg.Error`
    causes wrapped into `ValueError` by `assert_session_tenant()` (keeping
    sign-in 303 non-blocking), while keeping genuine tenancy failures,
    `InvalidTextRepresentation`, and spoofed exceptions fail-closed (500)."""

    def setUp(self):
        self._env = mock.patch.dict(
            os.environ,
            {
                "SPINE_TENANT_ID": TENANT_A,
                "SPINE_SESSION_SECRET": SESSION_SECRET,
            },
        )
        self._env.start()
        self.addCleanup(self._env.stop)
        self.client = TestClient(api.app, raise_server_exceptions=False)
        self.fake_prov = oidc.Provider(
            issuer=ISSUER,
            client_id="fictional-client-56af",
            client_secret="fictional-secret-56af",
        )

    def _call_callback_http(
        self,
        *,
        prior_cookie: str,
        conn_patch,
        assert_tenant_patch=None,
    ):
        state = "fictional-state-56af"
        nonce = "fictional-nonce-56af"
        flow_cookie = session._mint_flow(state, nonce)
        cookie_header = (
            f"{session.OIDC_FLOW_COOKIE}={flow_cookie}; "
            f"{session.SESSION_COOKIE}={prior_cookie}"
        )
        self.client.cookies.clear()
        with contextlib.ExitStack() as stack:
            stack.enter_context(mock.patch.object(oidc, "provider", return_value=self.fake_prov))
            stack.enter_context(mock.patch.object(oidc, "discover", return_value={"issuer": ISSUER}))
            stack.enter_context(mock.patch.object(oidc, "exchange_code", return_value="fake-id-token"))
            stack.enter_context(mock.patch.object(oidc, "fetch_jwks", return_value=[]))
            stack.enter_context(mock.patch.object(oidc, "validate_id_token", return_value=SUBJECT))
            stack.enter_context(mock.patch.object(session, "_resolve_by_subject", return_value=_valid_operator()))
            stack.enter_context(mock.patch.object(session, "_conn", conn_patch))
            if assert_tenant_patch is not None:
                stack.enter_context(mock.patch.object(session, "assert_session_tenant", assert_tenant_patch))
            resp = self.client.get(
                f"/api/console/session/oidc/callback?code=fictional-code&state={state}",
                headers={"cookie": cookie_header},
                follow_redirects=False,
            )
        self.client.cookies.clear()
        return resp

    def test_transient_psycopg_errors_in_assert_session_tenant_complete_signin_303(self):
        prior_tok = session.mint_token(OPERATOR_ID, TENANT_A)
        transient_errors = (
            ("OperationalError", psycopg.OperationalError("simulated transient outage")),
            ("InterfaceError", psycopg.InterfaceError("connection already closed")),
            ("AdminShutdown", psycopg.errors.AdminShutdown("terminating connection")),
            ("QueryCanceled", psycopg.errors.QueryCanceled("canceling statement due to timeout")),
            ("DatabaseError", psycopg.DatabaseError("transient db error")),
        )
        for expected_cls, err in transient_errors:
            with self.subTest(error=expected_cls):
                stub = _StubConn(session_tenant=None, current_tenant_error=err)

                @contextlib.contextmanager
                def _outage_conn(s=stub):
                    yield s

                with self.assertLogs(SESSION_LOG, "WARNING") as logged:
                    resp = self._call_callback_http(
                        prior_cookie=prior_tok,
                        conn_patch=_outage_conn,
                    )
                self.assertEqual(resp.status_code, 303, f"{expected_cls}: {resp.text}")
                self.assertEqual(resp.headers.get("location"), session.OIDC_LANDING)
                self.assertIsNotNone(resp.cookies.get(session.SESSION_COOKIE))
                joined = "\n".join(r.getMessage() for r in logged.records)
                self.assertIn(expected_cls, joined)
                self.assertNotIn(SESSION_SECRET, joined)
                self.assertNotIn(prior_tok, joined)

    def test_multi_hop_and_implicit_context_transient_psycopg_cause_complete_signin_303(self):
        prior_tok = session.mint_token(OPERATOR_ID, TENANT_A)

        @contextlib.contextmanager
        def _ok_conn():
            yield _StubConn(session_tenant=TENANT_A)

        def _multi_hop(_cur, _tid):
            try:
                try:
                    raise psycopg.OperationalError("deep outage")
                except psycopg.OperationalError as inner:
                    raise RuntimeError("mid-layer wrap") from inner
            except RuntimeError as mid:
                raise ValueError("outer wrap") from mid

        def _implicit_context(_cur, _tid):
            try:
                raise psycopg.InterfaceError("implicit context outage")
            except psycopg.InterfaceError:
                raise ValueError("unreadable tenant")

        for label, side_effect, expected_name in (
            ("multi_hop_cause", _multi_hop, "OperationalError"),
            ("implicit_context", _implicit_context, "InterfaceError"),
        ):
            with self.subTest(case=label):
                with self.assertLogs(SESSION_LOG, "WARNING") as logged:
                    resp = self._call_callback_http(
                        prior_cookie=prior_tok,
                        conn_patch=_ok_conn,
                        assert_tenant_patch=side_effect,
                    )
                self.assertEqual(resp.status_code, 303, f"{label}: {resp.text}")
                self.assertIsNotNone(resp.cookies.get(session.SESSION_COOKIE))
                joined = "\n".join(r.getMessage() for r in logged.records)
                self.assertIn(expected_name, joined)

    def test_genuine_tenancy_failures_and_spoofed_causes_stay_fail_closed_500(self):
        prior_tok = session.mint_token(OPERATOR_ID, TENANT_A)

        @contextlib.contextmanager
        def _ok_conn():
            yield _StubConn(session_tenant=TENANT_A)

        def _spoof_class_cause(_cur, _tid):
            raise ValueError("tenancy failed") from _SpoofOpError("spoofed")

        def _spoof_cause_property(_cur, _tid):
            raise _SpoofCauseValueError("tenancy mismatch")

        def _detached_from_none(_cur, _tid):
            try:
                raise psycopg.OperationalError("unrelated")
            except psycopg.OperationalError:
                raise ValueError("detached tenancy failure") from None

        def _invalid_text_over_op_context(_cur, _tid):
            try:
                raise psycopg.OperationalError("prior op err")
            except psycopg.OperationalError:
                try:
                    raise psycopg.errors.InvalidTextRepresentation("22P02")
                except psycopg.errors.InvalidTextRepresentation as bad_guc:
                    raise ValueError("malformed app.tenant_id") from bad_guc

        def _cyclic_cause(_cur, _tid):
            e1 = RuntimeError("cycle-1")
            e2 = RuntimeError("cycle-2")
            e1.__cause__ = e2
            e2.__cause__ = e1
            outer = ValueError("tenancy cycle")
            outer.__cause__ = e1
            raise outer

        cases = (
            ("spoof_class_property", _spoof_class_cause),
            ("spoof_cause_property", _spoof_cause_property),
            ("detached_from_none", _detached_from_none),
            ("invalid_text_over_op_context", _invalid_text_over_op_context),
            ("cyclic_cause", _cyclic_cause),
        )
        for label, side_effect in cases:
            with self.subTest(case=label):
                resp = self._call_callback_http(
                    prior_cookie=prior_tok,
                    conn_patch=_ok_conn,
                    assert_tenant_patch=side_effect,
                )
                self.assertEqual(resp.status_code, 500, f"{label} must fail closed, not {resp.status_code}")
                set_cookies = resp.headers.get_list("set-cookie")
                self.assertFalse(
                    any(c.startswith(f"{session.SESSION_COOKIE}=") for c in set_cookies),
                    f"{label} leaked SESSION_COOKIE: {set_cookies}",
                )

        # Also verify genuine InvalidTextRepresentation / unset / wrong tenant via real assert_session_tenant.
        for label, stub in (
            ("unset_tenant", _StubConn(session_tenant=None)),
            ("wrong_tenant", _StubConn(session_tenant=TENANT_B)),
            ("invalid_text_rep", _StubConn(session_tenant=None, current_tenant_error=psycopg.errors.InvalidTextRepresentation("22P02"))),
        ):
            with self.subTest(real_assert=label):
                @contextlib.contextmanager
                def _bad_conn(s=stub):
                    yield s

                resp = self._call_callback_http(prior_cookie=prior_tok, conn_patch=_bad_conn)
                self.assertEqual(resp.status_code, 500, f"{label} must fail closed")
                set_cookies = resp.headers.get_list("set-cookie")
                self.assertFalse(any(c.startswith(f"{session.SESSION_COOKIE}=") for c in set_cookies))


# ── 3. mint_token(), _mint_flow(), and _verify_token() hygiene ───────────────


class TokenMintAndVerifyHygieneTests(unittest.TestCase):
    """Defect 3 (#3721): exact storable single-line `str` claims, finite
    non-`bool` bounded `now`, `allow_nan=False`, and exact `dict` payload."""

    def setUp(self):
        self._env = mock.patch.dict(
            os.environ,
            {
                "SPINE_TENANT_ID": TENANT_A,
                "SPINE_SESSION_SECRET": SESSION_SECRET,
            },
        )
        self._env.start()
        self.addCleanup(self._env.stop)

    def test_mint_token_and_mint_flow_reject_non_exact_or_unstorable_str_claims(self):
        secret_marker = "fictional-secret-claim-alpha"
        bad_strings: list[tuple[str, object]] = [
            ("none_val", None),
            ("int_val", 42),
            ("bytes_val", b"fictional"),
            ("uuid_obj", uuid.UUID(OPERATOR_ID)),
            ("hostile_repr", _HostileRepr()),
            ("spoof_str_sub", _SpoofStr(OPERATOR_ID)),
            ("evil_str_sub_methods", _EvilStr(OPERATOR_ID)),
            ("cross_tenant_str", _CrossTenantStr(TENANT_B, claimed=TENANT_A)),
            ("empty_str", ""),
            ("spaces_only", "   "),
            ("zwsp_only", "\u200b"),
            ("nul_byte", f"{secret_marker}\x00tail"),
            ("lone_high_surrogate", f"{secret_marker}\ud800tail"),
            ("lone_low_surrogate", f"{secret_marker}\udffftail"),
            ("newline", f"{secret_marker}\ntail"),
            ("carriage_return", f"{secret_marker}\rtail"),
            ("tab_control", f"{secret_marker}\ttail"),
            ("ansi_esc", f"{secret_marker}\x1b[31m"),
            ("bidi_override", f"{secret_marker}\u202etail"),
            ("line_separator", f"{secret_marker}\u2028tail"),
        ]
        for label, bad in bad_strings:
            for seam, fn in (
                ("mint_token.operator_id", lambda v=bad: session.mint_token(v, TENANT_A, now=FIXED_NOW)),
                ("mint_token.tenant_id", lambda v=bad: session.mint_token(OPERATOR_ID, v, now=FIXED_NOW)),
                ("_mint_flow.state", lambda v=bad: session._mint_flow(v, "fictional-nonce", now=FIXED_NOW)),
                ("_mint_flow.nonce", lambda v=bad: session._mint_flow("fictional-state", v, now=FIXED_NOW)),
            ):
                with self.subTest(seam=seam, case=label):
                    with self.assertRaises(ValueError) as ctx:
                        fn()
                    self.assertNotIn(secret_marker, str(ctx.exception))

        # Positive controls: valid plain strings (including "not-a-uuid" used by guard tests) succeed.
        tok = session.mint_token("not-a-uuid", TENANT_A, now=FIXED_NOW)
        flow = session._mint_flow("fictional-state", "fictional-nonce", now=FIXED_NOW)
        with mock.patch.object(session.time, "time", return_value=FIXED_NOW):
            self.assertEqual(session._verify_token(tok)["op"], "not-a-uuid")
            self.assertEqual(session._read_flow(flow)["st"], "fictional-state")

    def test_mint_token_and_mint_flow_reject_bool_subclass_nonfinite_negative_and_huge_now(self):
        bad_nows: list[tuple[str, object]] = [
            ("bool_true", True),
            ("bool_false", False),
            ("int_subclass", _IntSub(FIXED_NOW)),
            ("float_subclass", _FloatSub(float(FIXED_NOW))),
            ("nan", float("nan")),
            ("pos_inf", float("inf")),
            ("neg_inf", float("-inf")),
            ("neg_int", -1),
            ("neg_float", -0.25),
            ("int_max_str_digits_dos", 10**5000),
            ("huge_float", 1e308),
            ("exact_max_plus_one", session._MAX_TOKEN_EPOCH_SECONDS + 1),
            ("over_year_9999", 253_402_300_800),
            ("str_num", "1780000000"),
            ("hostile_repr", _HostileRepr()),
        ]
        self.assertEqual(session._MAX_TOKEN_EPOCH_SECONDS, 253_402_257_599)
        for label, bad_now in bad_nows:
            with self.subTest(fn="mint_token", case=label):
                with self.assertRaises(ValueError):
                    session.mint_token(OPERATOR_ID, TENANT_A, now=bad_now)
            with self.subTest(fn="_mint_flow", case=label):
                with self.assertRaises(ValueError):
                    session._mint_flow("fictional-state", "fictional-nonce", now=bad_now)

        # Positive controls: `now=0`, exact `int`, exact finite `float`, exact max bound, `None`.
        for good_now in (
            0,
            0.0,
            FIXED_NOW,
            float(FIXED_NOW) + 0.75,
            session._MAX_TOKEN_EPOCH_SECONDS,
            None,
        ):
            with self.subTest(good_now=good_now):
                tok = session.mint_token(OPERATOR_ID, TENANT_A, now=good_now)
                flow = session._mint_flow("fictional-state", "fictional-nonce", now=good_now)
                self.assertIn(".", tok)
                self.assertIn(".", flow)

        # Exact upper bound round-trips with `exp == 253_402_300_799`.
        max_tok = session.mint_token(
            OPERATOR_ID, TENANT_A, now=session._MAX_TOKEN_EPOCH_SECONDS
        )
        max_flow = session._mint_flow(
            "fictional-state", "fictional-nonce", now=session._MAX_TOKEN_EPOCH_SECONDS
        )
        with mock.patch.object(session.time, "time", return_value=FIXED_NOW):
            tok_payload = session._verify_token(max_tok)
            flow_payload = session._read_flow(max_flow)
        self.assertEqual(tok_payload["iat"], 253_402_257_599)
        self.assertEqual(tok_payload["exp"], 253_402_300_799)
        self.assertEqual(
            flow_payload["exp"],
            253_402_257_599 + session.OIDC_FLOW_TTL_SECONDS,
        )

    def test_mint_token_and_mint_flow_pass_allow_nan_false_to_json_dumps(self):
        tree = ast.parse(
            _SESSION_PATH.read_text(encoding="utf-8"),
            filename=str(_SESSION_PATH),
        )
        found: dict[str, list[bool]] = {"mint_token": [], "_mint_flow": []}
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name in found:
                for child in ast.walk(node):
                    if (
                        isinstance(child, ast.Call)
                        and isinstance(child.func, ast.Attribute)
                        and isinstance(child.func.value, ast.Name)
                        and child.func.value.id == "json"
                        and child.func.attr == "dumps"
                    ):
                        allow_nan = any(
                            kw.arg == "allow_nan"
                            and isinstance(kw.value, ast.Constant)
                            and kw.value.value is False
                            for kw in child.keywords
                        )
                        found[node.name].append(allow_nan)
        for fn_name, flags in found.items():
            self.assertTrue(flags, f"{fn_name} must call json.dumps")
            self.assertTrue(
                all(flags),
                f"{fn_name} must pass allow_nan=False to json.dumps",
            )

    def test_verify_token_requires_exact_dict_payload(self):
        tok = session.mint_token(OPERATOR_ID, TENANT_A, now=FIXED_NOW)
        good_payload = {
            "op": OPERATOR_ID,
            "tid": TENANT_A,
            "sid": SESSION_ID,
            "iat": FIXED_NOW,
            "exp": FIXED_NOW + 3600,
        }
        bad_payloads = (
            ("dict_subclass", _DictSub(good_payload)),
            ("spoof_eq_meta_dict_sub", _SpoofDictSub(good_payload)),
            ("spoof_class_property", _SpoofClassDict()),
            ("list_val", [good_payload]),
        )
        with mock.patch.object(session.time, "time", return_value=FIXED_NOW):
            for label, bad_payload in bad_payloads:
                with self.subTest(payload=label):
                    with mock.patch.object(oidc, "_loads_strict_json", return_value=bad_payload):
                        self.assertIsNone(session._verify_token(tok))

            # Positive control: exact `dict` verifies cleanly.
            with mock.patch.object(oidc, "_loads_strict_json", return_value=dict(good_payload)):
                got = session._verify_token(tok)
            self.assertIs(type(got), dict)
            self.assertEqual(got["op"], OPERATOR_ID)


if __name__ == "__main__":
    unittest.main()
