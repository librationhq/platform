"""Red-first zero-DB regression witnesses for Post-#3459 `packages/spine/api/session.py`
hardening (`Closes #3625, #3627`).

Verifies without PostgreSQL or sockets:
  1. #3625 (`_resolve_operator` & adjacent `_session_is_open` / `_session_id`):
     - `object.__new__(uuid.UUID)` for `operator_id`, `session_id`, or `token_tenant`
       returns `None` cleanly (zero `AttributeError`, zero DB opens).
     - Hostile `__repr__` objects return `None` cleanly (zero `RuntimeError`,
       never invoking `repr()`).
     - Forged `object.__new__(uuid.UUID)` with custom `.int.to_bytes().hex()`
       cannot bypass `require_canonical_uuid` or smuggle arbitrary strings into SQL.
     - Exact-type guards also defeat metaclass `__eq__` spoofing, `str` subclasses,
       and plain `uuid.UUID` objects, while canonicalizing valid uppercase/braced
       exact `str` UUIDs.
     - Adjacent `_session_is_open` rejects all of those hostile inputs with
       `ValueError` strictly before DB (no `AttributeError`/`RuntimeError`/smuggling).
  2. #3627 (`_revocable_prior_session` & `oidc_callback`):
     - `_revocable_prior_session` validates exact `str` + canonicalizes `tenant_id`
       and `new_session_id` at entry: defeats uppercase/braced `tenant_id` skipping
       revocation, `_CrossTenantStr` leaking another tenant's `(prior_sid, exp)`,
       uppercase/braced `new_session_id` causing self-revocation, and hostile
       `__bool__` `prior_cookie` crashing.
     - `oidc_callback` requires exact `type(operator) is WitnessedOperator`,
       validates/canonicalizes `operator.operator_id` and `operator.tenant_id` as
       exact `str` UUIDs (plus exact `str` seat fields), enforces
       `op_tenant == _env_tenant_id()`, and refuses cross-tenant, `urn:uuid:`,
       forged, subclass, or `model_construct` operators with 401 before minting
       `SESSION_COOKIE`.
     - `oidc_callback` NEVER swallows tenancy `ValueError` from
       `assert_session_tenant(cur, op_tenant)` during prior-session revocation:
       tenancy mismatch / unset / malformed `app.tenant_id` fails closed (never
       sets `SESSION_COOKIE`, never returns 303), while operational write faults
       after tenancy passes still log class name only and complete sign-in.

Fictional data only (`example.edu`, synthetic UUIDs).
"""
from __future__ import annotations

import contextlib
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

TENANT_A = "00000000-0000-4000-8000-000000003625"
TENANT_B = "00000000-0000-4000-8000-000000003627"
OPERATOR_ID = "00000000-0000-4000-8000-00000000a625"
SESSION_ID = "00000000-0000-4000-8000-00000000b625"
SESSION_SECRET = "fictional-post3459-session-secret-key"
ISSUER = "https://idp.example.edu"
SUBJECT = "meridian|fictional-post3459-subject"
SESSION_LOG = "packages.spine.api.session"


class _SpoofEqMeta(type):
    """Adversarial metaclass whose `__eq__` claims equality with built-ins / models."""

    __hash__ = type.__hash__

    def __eq__(cls, other: object) -> bool:
        return True


class _SpoofStr(str, metaclass=_SpoofEqMeta):
    pass


class _CrossTenantStr(str):
    """`str` subclass claiming `== claimed` while holding `actual` for SQL/dict use."""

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


class _TrickyUUID(uuid.UUID):
    pass


class _HostileRepr:
    def __repr__(self) -> str:
        raise RuntimeError("hostile __repr__ must never be invoked")

    def __str__(self) -> str:
        raise RuntimeError("hostile __str__ must never be invoked")


class _HostileBool:
    def __bool__(self) -> bool:
        raise RuntimeError("hostile __bool__ must never be invoked")


class _SpoofOpMeta(type(session.WitnessedOperator)):
    __hash__ = type.__hash__

    def __eq__(cls, other: object) -> bool:
        return True


class _ForgedOperatorSub(session.WitnessedOperator, metaclass=_SpoofOpMeta):
    pass


class _EvilSchemeStr(str):
    def lower(self) -> str:
        return "https"


def _forged_uuid_smuggler(payload: str = "forged-sql-smuggle-payload-not-a-uuid") -> uuid.UUID:
    """Construct an exact `uuid.UUID` instance whose `.int.to_bytes().hex()`
    returns an arbitrary non-UUID string so `str(obj)` bypasses `require_canonical_uuid`."""

    class _FakeBytes:
        def hex(self) -> str:
            return payload

    class _FakeInt:
        def to_bytes(self, *_args, **_kwargs) -> _FakeBytes:
            return _FakeBytes()

    forged = object.__new__(uuid.UUID)
    object.__setattr__(forged, "int", _FakeInt())
    return forged


def _forbid_db(*_args, **_kwargs):
    raise AssertionError("forbidden DB access reached")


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
        current_tenant_error: Exception | None = None,
        handlers: list[tuple[str, object]] | None = None,
    ):
        self.session_tenant = session_tenant
        self.current_tenant_error = current_tenant_error
        self.handlers = list(handlers or [])
        self.executed: list[tuple[str, object]] = []

    def cursor(self):
        return _StubCursor(self)


def _make_request(*, scheme: object = "https", cookie_header: bytes | None = None) -> Request:
    headers: list[tuple[bytes, bytes]] = []
    if cookie_header is not None:
        headers.append((b"cookie", cookie_header))
    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "GET",
        "scheme": scheme,
        "path": "/api/console/session/oidc/callback",
        "raw_path": b"/api/console/session/oidc/callback",
        "query_string": b"",
        "headers": headers,
        "server": ("console.example.edu", 443),
    }
    return Request(scope)


# ── #3625: _resolve_operator + adjacent _session_is_open / _session_id ───────


class Issue3625ResolveOperatorAndSessionOpenTests(unittest.TestCase):
    """#3625 [P1]: exact-`str` guards before `require_canonical_uuid` in
    `_resolve_operator` (and adjacent `_session_is_open` / `_session_id`)."""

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

    def _hostile_values(self, valid_uuid: str) -> list[tuple[str, object]]:
        return [
            ("uninitialized_uuid", object.__new__(uuid.UUID)),
            ("hostile_repr", _HostileRepr()),
            ("forged_uuid_smuggler", _forged_uuid_smuggler()),
            ("plain_uuid_obj", uuid.UUID(valid_uuid)),
            ("uuid_subclass", _TrickyUUID(valid_uuid)),
            ("spoof_str_metaclass", _SpoofStr(valid_uuid)),
            ("cross_tenant_str", _CrossTenantStr(TENANT_B, claimed=valid_uuid)),
            ("urn_uuid", f"urn:uuid:{valid_uuid}"),
            ("trailing_newline", f"{valid_uuid}\n"),
            ("malformed_str", "not-a-uuid"),
            ("bytes_val", valid_uuid.encode("ascii")),
            ("int_val", 42),
            ("list_val", [valid_uuid]),
        ]

    def test_resolve_operator_rejects_uninitialized_hostile_repr_and_forged_uuid_without_db(self):
        with mock.patch.object(session, "_conn", side_effect=_forbid_db):
            # 1. Hostile `operator_id`
            for label, bad_op in self._hostile_values(OPERATOR_ID):
                with self.subTest(param="operator_id", case=label):
                    self.assertIsNone(
                        session._resolve_operator(bad_op, TENANT_A, session_id=SESSION_ID)
                    )
                    self.assertIsNone(session._resolve_operator(bad_op, TENANT_A))

            # 2. Hostile `session_id`
            for label, bad_sid in self._hostile_values(SESSION_ID):
                with self.subTest(param="session_id", case=label):
                    self.assertIsNone(
                        session._resolve_operator(OPERATOR_ID, TENANT_A, session_id=bad_sid)
                    )

            # 3. Hostile `token_tenant`
            for label, bad_tid in self._hostile_values(TENANT_A):
                with self.subTest(param="token_tenant", case=label):
                    self.assertIsNone(
                        session._resolve_operator(OPERATOR_ID, bad_tid, session_id=SESSION_ID)
                    )

    def test_resolve_operator_canonicalizes_uppercase_braced_exact_str_with_session_id(self):
        stub = _StubConn(
            session_tenant=TENANT_A,
            handlers=[
                (
                    "FROM spine.operators o",
                    (OPERATOR_ID, "ops-fictional", "Fictional Ops", "Meridian Ridge"),
                )
            ],
        )

        @contextlib.contextmanager
        def _fake_conn():
            yield stub

        with mock.patch.object(session, "_conn", _fake_conn):
            op = session._resolve_operator(
                f"{{{OPERATOR_ID.upper()}}}",
                f"{{{TENANT_A.upper()}}}",
                session_id=f"{{{SESSION_ID.upper()}}}",
            )

        self.assertIs(type(op), session.WitnessedOperator)
        self.assertEqual(op.operator_id, OPERATOR_ID)
        self.assertEqual(op.tenant_id, TENANT_A)
        seat_queries = [
            (sql, params) for sql, params in stub.executed if "FROM spine.operators o" in sql
        ]
        self.assertEqual(len(seat_queries), 1)
        sql_text, sql_params = seat_queries[0]
        self.assertIn("operator_session_ends", sql_text)
        self.assertEqual(sql_params, (TENANT_A, OPERATOR_ID, SESSION_ID))
        for item in sql_params:
            self.assertIs(type(item), str)

    def test_session_is_open_rejects_uninitialized_forged_uuid_hostile_repr_and_subclasses(self):
        with mock.patch.object(session, "_conn", side_effect=_forbid_db):
            for label, bad_sid in self._hostile_values(SESSION_ID):
                with self.subTest(case=label):
                    with self.assertRaises(ValueError):
                        session._session_is_open(bad_sid)

        # Positive control: uppercase braced exact str canonicalizes cleanly.
        stub = _StubConn(
            session_tenant=TENANT_A,
            handlers=[("FROM spine.operator_session_ends", None)],
        )

        @contextlib.contextmanager
        def _fake_conn():
            yield stub

        with mock.patch.object(session, "_conn", _fake_conn):
            self.assertTrue(session._session_is_open(f"{{{SESSION_ID.upper()}}}"))
        end_queries = [
            params
            for sql, params in stub.executed
            if "FROM spine.operator_session_ends" in sql
        ]
        self.assertEqual(end_queries, [(TENANT_A, SESSION_ID)])
        for item in end_queries[0]:
            self.assertIs(type(item), str)

    def test_session_id_rejects_non_dict_and_dict_subclass(self):
        class _EvilDict(dict):
            def get(self, key, default=None):
                return SESSION_ID

        for bad_payload in (None, [], "sid", 123, _EvilDict()):
            with self.subTest(payload_type=type(bad_payload).__name__):
                self.assertIsNone(session._session_id(bad_payload))
        self.assertEqual(session._session_id({"sid": f"{{{SESSION_ID.upper()}}}"}), SESSION_ID)


# ── #3627: _revocable_prior_session ──────────────────────────────────────────


class Issue3627RevocablePriorSessionTests(unittest.TestCase):
    """#3627 [P1]: exact-`str` + canonical UUID entry guards on
    `_revocable_prior_session`."""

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

    def test_uppercase_and_braced_tenant_id_still_matches_prior_cookie(self):
        prior_tok = session.mint_token(OPERATOR_ID, TENANT_A)
        prior_payload = session._verify_token(prior_tok)
        prior_sid = session._session_id(prior_payload)

        for tenant_form in (
            TENANT_A.upper(),
            f"{{{TENANT_A.upper()}}}",
            TENANT_A.replace("-", "").upper(),
        ):
            with self.subTest(tenant_form=tenant_form):
                got = session._revocable_prior_session(prior_tok, tenant_id=tenant_form)
                self.assertEqual(got, (prior_sid, prior_payload["exp"]))

    def test_uppercase_and_braced_new_session_id_prevents_self_revocation(self):
        same_tok = session.mint_token(OPERATOR_ID, TENANT_A)
        same_sid = session._session_id(session._verify_token(same_tok))

        for new_sid_form in (
            same_sid.upper(),
            f"{{{same_sid.upper()}}}",
            same_sid.replace("-", "").upper(),
        ):
            with self.subTest(new_sid_form=new_sid_form):
                self.assertIsNone(
                    session._revocable_prior_session(
                        same_tok,
                        tenant_id=TENANT_A,
                        new_session_id=new_sid_form,
                    )
                )

    def test_cross_tenant_str_and_hostile_tenant_or_new_sid_rejected_at_entry(self):
        prior_tok_a = session.mint_token(OPERATOR_ID, TENANT_A)
        bad_tenants = (
            ("cross_tenant_str", _CrossTenantStr(TENANT_B, claimed=TENANT_A)),
            ("spoof_str_meta", _SpoofStr(TENANT_A)),
            ("urn_uuid", f"urn:uuid:{TENANT_A}"),
            ("plain_uuid_obj", uuid.UUID(TENANT_A)),
            ("uninitialized_uuid", object.__new__(uuid.UUID)),
            ("forged_uuid_smuggler", _forged_uuid_smuggler()),
            ("hostile_repr", _HostileRepr()),
            ("none_val", None),
            ("malformed_str", "not-a-uuid"),
        )
        # Rejected at entry BOTH with a valid prior cookie AND with `prior_cookie=None`!
        for cookie_label, cookie_val in (("valid_cookie", prior_tok_a), ("none_cookie", None)):
            for label, bad_tid in bad_tenants:
                with self.subTest(cookie=cookie_label, param="tenant_id", case=label):
                    with self.assertRaises(ValueError):
                        session._revocable_prior_session(cookie_val, tenant_id=bad_tid)

        bad_new_sids = (
            ("cross_tenant_str", _CrossTenantStr(SESSION_ID, claimed=SESSION_ID)),
            ("spoof_str_meta", _SpoofStr(SESSION_ID)),
            ("urn_uuid", f"urn:uuid:{SESSION_ID}"),
            ("plain_uuid_obj", uuid.UUID(SESSION_ID)),
            ("uninitialized_uuid", object.__new__(uuid.UUID)),
            ("forged_uuid_smuggler", _forged_uuid_smuggler()),
            ("hostile_repr", _HostileRepr()),
            ("malformed_str", "not-a-uuid"),
        )
        for cookie_label, cookie_val in (("valid_cookie", prior_tok_a), ("none_cookie", None)):
            for label, bad_nsid in bad_new_sids:
                with self.subTest(cookie=cookie_label, param="new_session_id", case=label):
                    with self.assertRaises(ValueError):
                        session._revocable_prior_session(
                            cookie_val,
                            tenant_id=TENANT_A,
                            new_session_id=bad_nsid,
                        )

    def test_hostile_bool_or_subclass_prior_cookie_returns_none(self):
        prior_tok = session.mint_token(OPERATOR_ID, TENANT_A)
        for bad_cookie in (_HostileBool(), _SpoofStr(prior_tok), b"abc.def", 99):
            with self.subTest(cookie_type=type(bad_cookie).__name__):
                self.assertIsNone(
                    session._revocable_prior_session(bad_cookie, tenant_id=TENANT_A)
                )


# ── #3627: oidc_callback operator validation + tenancy fail-closed ───────────


class Issue3627OidcCallbackHardeningTests(unittest.TestCase):
    """#3627 [P1]: `oidc_callback` exact `WitnessedOperator` + canonical UUID +
    env-tenant check, and non-swallowed `assert_session_tenant` `ValueError`."""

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
            client_id="fictional-client",
            client_secret="fictional-secret",
        )

    def _call_callback_http(
        self,
        *,
        resolved_operator: object,
        prior_cookie: str | None = None,
        conn_patch=None,
    ):
        state = "fictional-state-3627"
        nonce = "fictional-nonce-3627"
        flow_cookie = session._mint_flow(state, nonce)
        cookie_parts = [f"{session.OIDC_FLOW_COOKIE}={flow_cookie}"]
        if prior_cookie is not None:
            cookie_parts.append(f"{session.SESSION_COOKIE}={prior_cookie}")
        self.client.cookies.clear()
        stack = contextlib.ExitStack()
        with stack:
            stack.enter_context(mock.patch.object(oidc, "provider", return_value=self.fake_prov))
            stack.enter_context(mock.patch.object(oidc, "discover", return_value={"issuer": ISSUER}))
            stack.enter_context(mock.patch.object(oidc, "exchange_code", return_value="fake-id-token"))
            stack.enter_context(mock.patch.object(oidc, "fetch_jwks", return_value=[]))
            stack.enter_context(mock.patch.object(oidc, "validate_id_token", return_value=SUBJECT))
            stack.enter_context(
                mock.patch.object(session, "_resolve_by_subject", return_value=resolved_operator)
            )
            if conn_patch is not None:
                stack.enter_context(mock.patch.object(session, "_conn", conn_patch))
            resp = self.client.get(
                f"/api/console/session/oidc/callback?code=fictional-code&state={state}",
                headers={"cookie": "; ".join(cookie_parts)},
                follow_redirects=False,
            )
        self.client.cookies.clear()
        return resp

    def test_forged_subclass_malformed_and_cross_tenant_operator_refused_before_cookie(self):
        prior_tok = session.mint_token(OPERATOR_ID, TENANT_A)
        bad_operators: list[tuple[str, object]] = [
            (
                "subclass_with_spoof_eq_meta",
                _ForgedOperatorSub(
                    operator_id=OPERATOR_ID,
                    handle="ops-fictional",
                    display_name="Fictional Ops",
                    tenant_id=TENANT_A,
                    campus="Meridian Ridge",
                ),
            ),
            (
                "simple_namespace",
                SimpleNamespace(
                    operator_id=OPERATOR_ID,
                    handle="ops-fictional",
                    display_name="Fictional Ops",
                    tenant_id=TENANT_A,
                    campus="Meridian Ridge",
                ),
            ),
            ("uninitialized_witnessed_operator", object.__new__(session.WitnessedOperator)),
            ("empty_model_construct", session.WitnessedOperator.model_construct()),
            (
                "cross_tenant_operator",
                session.WitnessedOperator(
                    operator_id=OPERATOR_ID,
                    handle="ops-fictional",
                    display_name="Fictional Ops",
                    tenant_id=TENANT_B,
                    campus="Other Campus",
                ),
            ),
            (
                "urn_operator_id",
                session.WitnessedOperator(
                    operator_id=f"urn:uuid:{OPERATOR_ID}",
                    handle="ops-fictional",
                    display_name="Fictional Ops",
                    tenant_id=TENANT_A,
                    campus="Meridian Ridge",
                ),
            ),
            (
                "urn_tenant_id",
                session.WitnessedOperator(
                    operator_id=OPERATOR_ID,
                    handle="ops-fictional",
                    display_name="Fictional Ops",
                    tenant_id=f"urn:uuid:{TENANT_A}",
                    campus="Meridian Ridge",
                ),
            ),
            (
                "non_uuid_operator_id",
                session.WitnessedOperator(
                    operator_id="not-a-uuid",
                    handle="ops-fictional",
                    display_name="Fictional Ops",
                    tenant_id=TENANT_A,
                    campus="Meridian Ridge",
                ),
            ),
            (
                "model_construct_cross_tenant_str",
                session.WitnessedOperator.model_construct(
                    operator_id=OPERATOR_ID,
                    handle="ops-fictional",
                    display_name="Fictional Ops",
                    tenant_id=_CrossTenantStr(TENANT_B, claimed=TENANT_A),
                    campus="Meridian Ridge",
                ),
            ),
            (
                "model_construct_spoof_str_op_id",
                session.WitnessedOperator.model_construct(
                    operator_id=_SpoofStr(OPERATOR_ID),
                    handle="ops-fictional",
                    display_name="Fictional Ops",
                    tenant_id=TENANT_A,
                    campus="Meridian Ridge",
                ),
            ),
            (
                "model_construct_uninitialized_uuid_op_id",
                session.WitnessedOperator.model_construct(
                    operator_id=object.__new__(uuid.UUID),
                    handle="ops-fictional",
                    display_name="Fictional Ops",
                    tenant_id=TENANT_A,
                    campus="Meridian Ridge",
                ),
            ),
            (
                "model_construct_forged_uuid_op_id",
                session.WitnessedOperator.model_construct(
                    operator_id=_forged_uuid_smuggler(),
                    handle="ops-fictional",
                    display_name="Fictional Ops",
                    tenant_id=TENANT_A,
                    campus="Meridian Ridge",
                ),
            ),
            (
                "model_construct_hostile_repr_tenant_id",
                session.WitnessedOperator.model_construct(
                    operator_id=OPERATOR_ID,
                    handle="ops-fictional",
                    display_name="Fictional Ops",
                    tenant_id=_HostileRepr(),
                    campus="Meridian Ridge",
                ),
            ),
            (
                "model_construct_subclass_handle",
                session.WitnessedOperator.model_construct(
                    operator_id=OPERATOR_ID,
                    handle=_SpoofStr("ops-fictional"),
                    display_name="Fictional Ops",
                    tenant_id=TENANT_A,
                    campus="Meridian Ridge",
                ),
            ),
        ]

        for label, bad_op in bad_operators:
            with self.subTest(case=label):
                with self.assertLogs(SESSION_LOG, "WARNING"):
                    resp = self._call_callback_http(
                        resolved_operator=bad_op,
                        prior_cookie=prior_tok,
                        conn_patch=_forbid_db,
                    )
                self.assertEqual(resp.status_code, 401, f"{label}: {resp.text}")
                self.assertEqual(resp.json()["detail"], session._oidc_refused().detail)
                set_cookies = resp.headers.get_list("set-cookie")
                self.assertFalse(
                    any(c.startswith(f"{session.SESSION_COOKIE}=") for c in set_cookies),
                    f"{label} leaked SESSION_COOKIE: {set_cookies}",
                )

    def test_valid_operator_uppercase_braced_ids_canonicalized_in_minted_cookie(self):
        prior_tok = session.mint_token(OPERATOR_ID, TENANT_A)
        prior_sid = session._session_id(session._verify_token(prior_tok))
        revoked: list[tuple] = []
        stub = _StubConn(
            session_tenant=TENANT_A,
            handlers=[
                (
                    "INSERT INTO spine.operator_session_ends",
                    lambda _sql, params: revoked.append(params),
                )
            ],
        )

        @contextlib.contextmanager
        def _fake_conn():
            yield stub

        op = session.WitnessedOperator(
            operator_id=f"{{{OPERATOR_ID.upper()}}}",
            handle="ops-fictional",
            display_name="Fictional Ops",
            tenant_id=f"{{{TENANT_A.upper()}}}",
            campus="Meridian Ridge",
        )
        resp = self._call_callback_http(
            resolved_operator=op,
            prior_cookie=prior_tok,
            conn_patch=_fake_conn,
        )
        self.assertEqual(resp.status_code, 303, resp.text)
        new_tok = resp.cookies.get(session.SESSION_COOKIE)
        self.assertIsNotNone(new_tok)
        verified = session._verify_token(new_tok)
        self.assertIsNotNone(verified)
        self.assertEqual(verified["op"], OPERATOR_ID)
        self.assertEqual(verified["tid"], TENANT_A)
        self.assertEqual(len(revoked), 1)
        self.assertEqual(revoked[0][0], prior_sid)
        self.assertEqual(revoked[0][1], TENANT_A)

    def test_oidc_callback_never_swallows_tenancy_value_error_on_prior_revocation(self):
        prior_tok = session.mint_token(OPERATOR_ID, TENANT_A)
        op = session.WitnessedOperator(
            operator_id=OPERATOR_ID,
            handle="ops-fictional",
            display_name="Fictional Ops",
            tenant_id=TENANT_A,
            campus="Meridian Ridge",
        )

        cases = (
            ("unset_app_tenant_id", _StubConn(session_tenant=None)),
            ("wrong_app_tenant_id", _StubConn(session_tenant=TENANT_B)),
            (
                "unreadable_app_tenant_id",
                _StubConn(
                    session_tenant=None,
                    current_tenant_error=psycopg.errors.InvalidTextRepresentation("22P02"),
                ),
            ),
        )
        for label, stub in cases:
            with self.subTest(case=label):
                inserts: list[tuple] = []
                stub.handlers.append(
                    (
                        "INSERT INTO spine.operator_session_ends",
                        lambda _sql, params: inserts.append(params),
                    )
                )

                @contextlib.contextmanager
                def _bad_tenant_conn():
                    yield stub

                # 1. HTTP path fails closed (500, NEVER 303, NEVER sets SESSION_COOKIE).
                resp = self._call_callback_http(
                    resolved_operator=op,
                    prior_cookie=prior_tok,
                    conn_patch=_bad_tenant_conn,
                )
                self.assertEqual(resp.status_code, 500, f"{label}: must fail closed, not 303")
                set_cookies = resp.headers.get_list("set-cookie")
                self.assertFalse(
                    any(c.startswith(f"{session.SESSION_COOKIE}=") for c in set_cookies),
                    f"{label} set SESSION_COOKIE despite tenancy failure: {set_cookies}",
                )
                self.assertEqual(inserts, [], f"{label} executed INSERT after tenancy failure")

                # 2. Direct Python call propagates ValueError (never swallowed).
                state = "fictional-state-direct-3627"
                flow_cookie = session._mint_flow(state, "fictional-nonce-direct-3627")
                req = _make_request(
                    cookie_header=(
                        f"{session.OIDC_FLOW_COOKIE}={flow_cookie}; "
                        f"{session.SESSION_COOKIE}={prior_tok}"
                    ).encode("ascii")
                )
                with (
                    mock.patch.dict(
                        os.environ,
                        {
                            "SPINE_OIDC_REDIRECT_URI": (
                                "https://console.example.edu/api/console/session/oidc/callback"
                            )
                        },
                    ),
                    mock.patch.object(oidc, "provider", return_value=self.fake_prov),
                    mock.patch.object(oidc, "discover", return_value={"issuer": ISSUER}),
                    mock.patch.object(oidc, "exchange_code", return_value="fake-id-token"),
                    mock.patch.object(oidc, "fetch_jwks", return_value=[]),
                    mock.patch.object(oidc, "validate_id_token", return_value=SUBJECT),
                    mock.patch.object(session, "_resolve_by_subject", return_value=op),
                    mock.patch.object(session, "_conn", _bad_tenant_conn),
                ):
                    with self.assertRaises(ValueError):
                        session.oidc_callback(
                            req,
                            code="fictional-code",
                            state=state,
                            flow=flow_cookie,
                        )

        # Control: operational DB error on INSERT (after tenancy passes!) STILL completes 303
        # and logs only exception class name (never secrets or sid).
        def _boom_insert(_sql, _params):
            raise psycopg.OperationalError("simulated transient write failure")

        ok_tenancy_stub = _StubConn(
            session_tenant=TENANT_A,
            handlers=[("INSERT INTO spine.operator_session_ends", _boom_insert)],
        )

        @contextlib.contextmanager
        def _op_err_conn():
            yield ok_tenancy_stub

        with self.assertLogs(SESSION_LOG, "WARNING") as logged:
            resp_ok = self._call_callback_http(
                resolved_operator=op,
                prior_cookie=prior_tok,
                conn_patch=_op_err_conn,
            )
        self.assertEqual(resp_ok.status_code, 303, resp_ok.text)
        self.assertIsNotNone(resp_ok.cookies.get(session.SESSION_COOKIE))
        joined = "\n".join(rec.getMessage() for rec in logged.records)
        self.assertIn("OperationalError", joined)
        self.assertNotIn(SESSION_SECRET, joined)
        self.assertNotIn(prior_tok, joined)

    def test_oidc_callback_hostile_bool_state_code_and_is_https_exact_str(self):
        state = "fictional-state-hostile-bool"
        flow_cookie = session._mint_flow(state, "fictional-nonce-hostile-bool")
        req = _make_request()
        with mock.patch.object(oidc, "provider", return_value=self.fake_prov):
            for bad_state in (_HostileBool(), _SpoofStr(state), 123):
                with self.subTest(param="state", kind=type(bad_state).__name__):
                    with self.assertLogs(SESSION_LOG, "WARNING"):
                        with self.assertRaises(HTTPException) as ctx:
                            session.oidc_callback(
                                req,
                                code="fictional-code",
                                state=bad_state,
                                flow=flow_cookie,
                            )
                    self.assertEqual(ctx.exception.status_code, 401)
            for bad_code in (_HostileBool(), _SpoofStr("fictional-code"), 123):
                with self.subTest(param="code", kind=type(bad_code).__name__):
                    with self.assertLogs(SESSION_LOG, "WARNING"):
                        with self.assertRaises(HTTPException) as ctx:
                            session.oidc_callback(
                                req,
                                code=bad_code,
                                state=state,
                                flow=flow_cookie,
                            )
                    self.assertEqual(ctx.exception.status_code, 401)

        # Adjacent `_is_https`: str subclass spoofing `.lower()` must return False.
        self.assertFalse(session._is_https(_make_request(scheme=_EvilSchemeStr("http"))))
        self.assertTrue(session._is_https(_make_request(scheme="HTTPS")))
        self.assertFalse(session._is_https(_make_request(scheme="http")))

    def test_p1_1_malformed_uuid_errors_never_reflect_raw_untrusted_string_values(self):
        """[P1-1]: Malformed exact-`str` inputs must NEVER be echoed via `got {value!r}`."""
        secret_leak = "fictional-bearer-secret-alpha\r\nX-Injected: 1"
        raw_cookie = session.mint_token(OPERATOR_ID, TENANT_A)

        for label, bad_val in (("secret_crlf", secret_leak), ("raw_session_cookie", raw_cookie)):
            with mock.patch.object(session, "_conn", side_effect=_forbid_db):
                calls = (
                    (
                        "_require_exact_uuid_str",
                        lambda v=bad_val: session._require_exact_uuid_str(v, field="session_id"),
                    ),
                    (
                        "_session_is_open",
                        lambda v=bad_val: session._session_is_open(v),
                    ),
                    (
                        "_revocable_prior_session.tenant_id",
                        lambda v=bad_val: session._revocable_prior_session(None, tenant_id=v),
                    ),
                    (
                        "_revocable_prior_session.new_session_id",
                        lambda v=bad_val: session._revocable_prior_session(
                            None, tenant_id=TENANT_A, new_session_id=v
                        ),
                    ),
                )
                for seam, fn in calls:
                    with self.subTest(payload=label, seam=seam):
                        with self.assertRaises(ValueError) as ctx:
                            fn()
                        self.assertNotIn(bad_val, str(ctx.exception))
                        self.assertNotIn("fictional-bearer-secret-alpha", str(ctx.exception))
                        self.assertIsNone(ctx.exception.__cause__)
                        self.assertTrue(ctx.exception.__suppress_context__)

                with self.subTest(payload=label, seam="_env_tenant_id"):
                    with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": bad_val}):
                        with self.assertRaises(ValueError) as ctx:
                            session._env_tenant_id()
                    self.assertNotIn(bad_val, str(ctx.exception))
                    self.assertNotIn("fictional-bearer-secret-alpha", str(ctx.exception))
                    self.assertIsNone(ctx.exception.__cause__)
                    self.assertTrue(ctx.exception.__suppress_context__)

    def test_p2_1_corrupted_hollow_operator_and_invalid_seat_text_fields_refused_401(self):
        """[P2-1]: Corrupted hollow `WitnessedOperator` (non-mapping/hostile
        `__pydantic_extra__`) and empty/invisible/control/surrogate seat text
        fields refuse flat HTTP 401 with zero `SESSION_COOKIE`."""
        prior_tok = session.mint_token(OPERATOR_ID, TENANT_A)

        hollow_int = object.__new__(session.WitnessedOperator)
        object.__setattr__(hollow_int, "__pydantic_extra__", 123)

        class _HostileExtra:
            def __contains__(self, _key: object) -> bool:
                raise RuntimeError("hostile __pydantic_extra__ leaked")

            def __getitem__(self, _key: object) -> object:
                raise RuntimeError("hostile __pydantic_extra__ leaked")

        hollow_hostile = object.__new__(session.WitnessedOperator)
        object.__setattr__(hollow_hostile, "__pydantic_extra__", _HostileExtra())

        for label, bad_op in (
            ("hollow_non_mapping_pydantic_extra", hollow_int),
            ("hollow_hostile_pydantic_extra", hollow_hostile),
        ):
            with self.subTest(case=label):
                with self.assertLogs(SESSION_LOG, "WARNING") as logged:
                    resp = self._call_callback_http(
                        resolved_operator=bad_op,
                        prior_cookie=prior_tok,
                        conn_patch=_forbid_db,
                    )
                self.assertEqual(resp.status_code, 401, f"{label}: {resp.text}")
                self.assertEqual(resp.json()["detail"], session._oidc_refused().detail)
                set_cookies = resp.headers.get_list("set-cookie")
                self.assertFalse(
                    any(c.startswith(f"{session.SESSION_COOKIE}=") for c in set_cookies),
                    f"{label} emitted SESSION_COOKIE: {set_cookies}",
                )
                joined = "\n".join(rec.getMessage() for rec in logged.records)
                self.assertNotIn("hostile __pydantic_extra__ leaked", joined)

        bad_texts = (
            ("empty", ""),
            ("spaces_only", "   "),
            ("zwsp", "\u200b"),
            ("nul_byte", "ops\x00evil"),
            ("newline", "ops\nevil"),
            ("lone_surrogate", "ops\ud800evil"),
            ("bidi_override", "ops\u202eevil"),
        )
        for field_name in ("handle", "display_name", "campus"):
            for txt_label, bad_text in bad_texts:
                kwargs = {
                    "operator_id": OPERATOR_ID,
                    "tenant_id": TENANT_A,
                    "handle": "ops-fictional",
                    "display_name": "Fictional Ops",
                    "campus": "Meridian Ridge",
                }
                kwargs[field_name] = bad_text
                bad_op = session.WitnessedOperator.model_construct(**kwargs)
                with self.subTest(field=field_name, case=txt_label):
                    with self.assertLogs(SESSION_LOG, "WARNING"):
                        resp = self._call_callback_http(
                            resolved_operator=bad_op,
                            prior_cookie=prior_tok,
                            conn_patch=_forbid_db,
                        )
                    self.assertEqual(resp.status_code, 401, f"{field_name}/{txt_label}: {resp.text}")
                    self.assertEqual(resp.json()["detail"], session._oidc_refused().detail)
                    set_cookies = resp.headers.get_list("set-cookie")
                    self.assertFalse(
                        any(c.startswith(f"{session.SESSION_COOKIE}=") for c in set_cookies),
                        f"{field_name}/{txt_label} emitted SESSION_COOKIE: {set_cookies}",
                    )


if __name__ == "__main__":
    unittest.main()
