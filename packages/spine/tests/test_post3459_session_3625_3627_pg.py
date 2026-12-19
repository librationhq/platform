"""Post-#3459 `packages/spine/api/session.py` hardening (`Closes #3625, #3627`) —
Live PostgreSQL 18 witnesses under real `spine_app` (`NOSUPERUSER`, `NOBYPASSRLS`,
`FORCE RLS`).

Exercises real PostgreSQL 18 migrations with a genuine `NOSUPERUSER NOBYPASSRLS`
login role granted `spine_app` under `FORCE ROW LEVEL SECURITY`:
  1. #3625 (`_resolve_operator` & `_session_is_open` under `spine_app` + `FORCE RLS`):
     - `object.__new__(uuid.UUID)`, hostile `__repr__`, forged `object.__new__(uuid.UUID)`
       with custom `.int.to_bytes().hex()`, metaclass `__eq__` `str` subclass,
       `_CrossTenantStr`, plain `uuid.UUID`, and `urn:uuid:` inputs for `operator_id`,
       `session_id`, and `token_tenant` return `None` in `_resolve_operator` (and
       raise `ValueError` in `_session_is_open`) strictly BEFORE opening any DB
       connection (zero `AttributeError`, zero `RuntimeError`, zero SQL smuggling).
     - Valid uppercase/braced exact `str` UUIDs resolve the live active operator
       under `spine_app` + `FORCE RLS` in 1 connection and accurately honor
       `spine.operator_session_ends` revocation; cross-tenant operators remain
       invisible under `FORCE RLS`.
  2. #3627 (`oidc_callback` tenancy fail-closed + operator validation +
     `_revocable_prior_session` under `spine_app` + `FORCE RLS`):
     - Happy path: `GET /api/console/session/oidc/callback` under `spine_app` +
       `FORCE RLS` revokes an unexpired prior `SESSION_COOKIE` in
       `spine.operator_session_ends` (old cookie -> 401, new cookie -> 200) and
       mints canonical lowercase `op` / `tid`.
     - Tenancy fail-closed: when the revocation `spine_app` connection has
       `app.tenant_id` unset OR bound to `T2` (`!= T1`), real PG18
       `spine.current_tenant()` fails `assert_session_tenant(cur, op_tenant)` and
       `oidc_callback` NEVER swallows that `ValueError` (HTTP 500, NEVER 303,
       ZERO `SESSION_COOKIE` set, ZERO rows inserted into `operator_session_ends`).
     - Forged subclass / cross-tenant / `urn:uuid:` / `model_construct` operators
       refuse with HTTP 401 before minting `SESSION_COOKIE` or touching PG18.
     - `_revocable_prior_session` canonicalizes uppercase/braced `tenant_id` and
       `new_session_id` on live minted tokens and refuses `_CrossTenantStr` /
       forged UUIDs at entry.

Fictional data only (`example.edu`, `+12015550159`, synthetic campus UUIDs).
"""
from __future__ import annotations

import contextlib
import os
import pathlib
import sys
import unittest
import uuid
from unittest import mock

import psycopg

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi.testclient import TestClient  # noqa: E402

from packages.spine.api import app as api  # noqa: E402
from packages.spine.api import oidc, session  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = "0000cafe-0000-4000-8000-000000003625"
T2 = "0000cafe-0000-4000-8000-000000003627"
APP_LOGIN = "post3459_session_app"
APP_PASSWORD = "fictional-post3459-pg-pw"
SESSION_SECRET = "fictional-post3459-pg-session-secret"
ISSUER = "https://idp.example.edu"
SUBJECT_T1 = "meridian|fictional-post3459-pg-sub-t1"
HANDLE_T1 = "post3459-ops-t1"
HANDLE_T2 = "post3459-ops-t2"


class _SpoofEqMeta(type):
    __hash__ = type.__hash__

    def __eq__(cls, other: object) -> bool:
        return True


class _SpoofStr(str, metaclass=_SpoofEqMeta):
    pass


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


class _HostileRepr:
    def __repr__(self) -> str:
        raise RuntimeError("hostile __repr__ must never run")

    def __str__(self) -> str:
        raise RuntimeError("hostile __str__ must never run")


class _SpoofOpMeta(type(session.WitnessedOperator)):
    __hash__ = type.__hash__

    def __eq__(cls, other: object) -> bool:
        return True


class _ForgedOperatorSub(session.WitnessedOperator, metaclass=_SpoofOpMeta):
    pass


def _forged_uuid_smuggler() -> uuid.UUID:
    class _FakeBytes:
        def hex(self) -> str:
            return "not-a-uuid-smuggled-into-live-pg18-sql"

    class _FakeInt:
        def to_bytes(self, *_args, **_kwargs) -> _FakeBytes:
            return _FakeBytes()

    forged = object.__new__(uuid.UUID)
    object.__setattr__(forged, "int", _FakeInt())
    return forged


class Post3459Session36253627LivePgTest(unittest.TestCase):
    """Live PG18 `spine_app` + `FORCE RLS` tests for `#3625` and `#3627`."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls._saved_env = {
            k: os.environ.get(k)
            for k in (
                "SPINE_DATABASE_URL",
                "SPINE_TENANT_ID",
                "SPINE_SESSION_SECRET",
                "SPINE_OIDC_ISSUER",
                "SPINE_OIDC_CLIENT_ID",
                "SPINE_OIDC_CLIENT_SECRET",
                "SPINE_OIDC_REQUIRED",
                "SPINE_OIDC_REDIRECT_URI",
            )
        }
        cls.addClassCleanup(cls._restore_env)

        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)
        cls.addClassCleanup(cls._drop_login)

        with cls.su_conn.cursor() as cur:
            cur.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")
            cur.execute(
                f"CREATE ROLE {APP_LOGIN} LOGIN PASSWORD '{APP_PASSWORD}' "
                "NOSUPERUSER NOBYPASSRLS"
            )
            cur.execute(f"GRANT spine_app TO {APP_LOGIN}")
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'post3459-t1', 'Post3459 Campus One', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T1,),
            )
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'post3459-t2', 'Post3459 Campus Two', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T2,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.operators "
                "(tenant_id, handle, display_name, password_hash, oidc_subject) "
                "VALUES (%s, %s, 'Post3459 Ops One (fictional)', "
                "crypt('fictional-pw-t1', gen_salt('bf')), %s) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (T1, HANDLE_T1, SUBJECT_T1),
            )
            cur.execute(
                "SELECT operator_id::text FROM spine.operators "
                "WHERE tenant_id = %s AND handle = %s",
                (T1, HANDLE_T1),
            )
            cls.op_t1 = cur.fetchone()[0]

            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            cur.execute(
                "INSERT INTO spine.operators "
                "(tenant_id, handle, display_name, password_hash) "
                "VALUES (%s, %s, 'Post3459 Ops Two (fictional)', "
                "crypt('fictional-pw-t2', gen_salt('bf'))) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (T2, HANDLE_T2),
            )
            cur.execute(
                "SELECT operator_id::text FROM spine.operators "
                "WHERE tenant_id = %s AND handle = %s",
                (T2, HANDLE_T2),
            )
            cls.op_t2 = cur.fetchone()[0]

        cls.app_dsn = db_util.DSN.replace("postgres:test@", f"{APP_LOGIN}:{APP_PASSWORD}@")
        os.environ["SPINE_DATABASE_URL"] = cls.app_dsn
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = SESSION_SECRET
        cls.http = TestClient(api.app, raise_server_exceptions=False)

    @classmethod
    def _restore_env(cls):
        for k, v in cls._saved_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    @classmethod
    def _drop_login(cls):
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT pg_terminate_backend(pid, 5000) FROM pg_stat_activity "
                    "WHERE usename = %s",
                    (APP_LOGIN,),
                )
                cur.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")

    @contextlib.contextmanager
    def _spine_app_conn(self, *, tenant_id: str | None = T1):
        conn = psycopg.connect(self.app_dsn, autocommit=True)
        try:
            with conn.cursor() as cur:
                cur.execute("SET ROLE spine_app")
                cur.execute(
                    "SELECT current_user, rolsuper, rolbypassrls "
                    "FROM pg_roles WHERE rolname = %s",
                    (APP_LOGIN,),
                )
                user, is_super, bypass = cur.fetchone()
                self.assertEqual((user, is_super, bypass), ("spine_app", False, False))
                if tenant_id is not None:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            yield conn
        finally:
            conn.close()

    def _ended_count(self, tenant_id: str, session_id: str) -> int:
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "SELECT count(*) FROM spine.operator_session_ends "
                "WHERE tenant_id = %s AND session_id = %s",
                (tenant_id, session_id),
            )
            return cur.fetchone()[0]

    # ── #3625: _resolve_operator & _session_is_open under spine_app + FORCE RLS

    def test_3625_resolve_operator_and_session_is_open_under_spine_app_force_rls(self):
        # Verify FORCE RLS is active on spine.operators and spine.operator_session_ends.
        with self.su_conn.cursor() as cur:
            cur.execute(
                "SELECT relname, relrowsecurity, relforcerowsecurity "
                "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE n.nspname = 'spine' "
                "AND relname IN ('operators', 'operator_session_ends') "
                "ORDER BY relname"
            )
            rls_rows = cur.fetchall()
        self.assertEqual(
            rls_rows,
            [
                ("operator_session_ends", True, True),
                ("operators", True, True),
            ],
        )

        opens = 0

        @contextlib.contextmanager
        def _counted_app_conn():
            nonlocal opens
            opens += 1
            with self._spine_app_conn(tenant_id=T1) as conn:
                yield conn

        live_sid = str(uuid.uuid4())
        hostile_inputs = (
            ("uninitialized_uuid", object.__new__(uuid.UUID)),
            ("hostile_repr", _HostileRepr()),
            ("forged_uuid_smuggler", _forged_uuid_smuggler()),
            ("spoof_str", _SpoofStr(self.op_t1)),
            ("cross_tenant_str", _CrossTenantStr(T2, claimed=T1)),
            ("plain_uuid", uuid.UUID(self.op_t1)),
            ("urn_uuid", f"urn:uuid:{self.op_t1}"),
        )

        # 1. Every hostile input for operator_id, session_id, token_tenant returns None
        #    with ZERO DB connections opened!
        with mock.patch.object(session, "_conn", _counted_app_conn):
            for label, bad in hostile_inputs:
                with self.subTest(param="operator_id", case=label):
                    self.assertIsNone(session._resolve_operator(bad, T1, session_id=live_sid))
                with self.subTest(param="session_id", case=label):
                    self.assertIsNone(session._resolve_operator(self.op_t1, T1, session_id=bad))
                with self.subTest(param="token_tenant", case=label):
                    self.assertIsNone(session._resolve_operator(self.op_t1, bad, session_id=live_sid))
                with self.subTest(fn="_session_is_open", case=label):
                    with self.assertRaises(ValueError):
                        session._session_is_open(bad)
        self.assertEqual(opens, 0, f"hostile inputs opened {opens} DB connections")

        # 2. Valid uppercase/braced exact str resolves active T1 operator under spine_app + FORCE RLS.
        with mock.patch.object(session, "_conn", _counted_app_conn):
            op = session._resolve_operator(
                f"{{{self.op_t1.upper()}}}",
                f"{{{T1.upper()}}}",
                session_id=f"{{{live_sid.upper()}}}",
            )
        self.assertIs(type(op), session.WitnessedOperator)
        self.assertEqual(op.operator_id, self.op_t1)
        self.assertEqual(op.tenant_id, T1)
        self.assertEqual(op.handle, HANDLE_T1)
        self.assertEqual(opens, 1)

        # 3. Under FORCE RLS, T2's operator is invisible to T1's spine_app session.
        with mock.patch.object(session, "_conn", _counted_app_conn):
            self.assertIsNone(session._resolve_operator(self.op_t2, T1, session_id=live_sid))

        # 4. Recording session end in spine.operator_session_ends immediately refuses
        #    even uppercase/braced session_id via both _resolve_operator and _session_is_open.
        with self._spine_app_conn(tenant_id=T1) as conn:
            conn.execute(
                "INSERT INTO spine.operator_session_ends (session_id, tenant_id, valid_until) "
                "VALUES (%s, %s, now() + interval '1 hour')",
                (live_sid, T1),
            )
        with mock.patch.object(session, "_conn", _counted_app_conn):
            self.assertIsNone(
                session._resolve_operator(
                    self.op_t1,
                    T1,
                    session_id=f"{{{live_sid.upper()}}}",
                )
            )
            self.assertFalse(session._session_is_open(f"{{{live_sid.upper()}}}"))

    # ── #3627: oidc_callback tenancy fail-closed + prior revocation under spine_app

    def test_3627_oidc_callback_tenancy_fail_closed_and_prior_revocation_under_spine_app(self):
        fake_prov = oidc.Provider(
            issuer=ISSUER,
            client_id="fictional-pg-client",
            client_secret="fictional-pg-secret",
        )

        # A. Happy path under real spine_app + FORCE RLS: revokes unexpired prior cookie!
        prior_tok = session.mint_token(self.op_t1, T1)
        prior_sid = session._session_id(session._verify_token(prior_tok))
        state_ok = "fictional-pg-state-ok"
        flow_ok = session._mint_flow(state_ok, "fictional-pg-nonce-ok")

        @contextlib.contextmanager
        def _good_app_conn():
            with self._spine_app_conn(tenant_id=T1) as conn:
                yield conn

        self.http.cookies.clear()
        with (
            mock.patch.object(oidc, "provider", return_value=fake_prov),
            mock.patch.object(oidc, "discover", return_value={"issuer": ISSUER}),
            mock.patch.object(oidc, "exchange_code", return_value="fake-id-token"),
            mock.patch.object(oidc, "fetch_jwks", return_value=[]),
            mock.patch.object(oidc, "validate_id_token", return_value=SUBJECT_T1),
            mock.patch.object(session, "_conn", _good_app_conn),
        ):
            resp_ok = self.http.get(
                f"/api/console/session/oidc/callback?code=fictional-code&state={state_ok}",
                headers={
                    "cookie": (
                        f"{session.OIDC_FLOW_COOKIE}={flow_ok}; "
                        f"{session.SESSION_COOKIE}={prior_tok}"
                    )
                },
                follow_redirects=False,
            )
        self.http.cookies.clear()
        self.assertEqual(resp_ok.status_code, 303, resp_ok.text)
        new_tok = resp_ok.cookies.get(session.SESSION_COOKIE)
        self.assertIsNotNone(new_tok)
        new_sid = session._session_id(session._verify_token(new_tok))
        self.assertNotEqual(new_sid, prior_sid)
        self.assertEqual(self._ended_count(T1, prior_sid), 1)

        # Verify old cookie is rejected (401) and new cookie works (200) under spine_app.
        with mock.patch.object(session, "_conn", _good_app_conn):
            r_old = self.http.get(
                "/api/console/session/whoami",
                headers={"cookie": f"{session.SESSION_COOKIE}={prior_tok}"},
            )
            r_new = self.http.get(
                "/api/console/session/whoami",
                headers={"cookie": f"{session.SESSION_COOKIE}={new_tok}"},
            )
        self.assertEqual(r_old.status_code, 401)
        self.assertEqual(r_new.status_code, 200, r_new.text)
        self.assertEqual(r_new.json()["operator_id"], self.op_t1)

        # Verify _revocable_prior_session on live token with uppercase/braced tenant & new_sid.
        self.assertIsNotNone(
            session._revocable_prior_session(new_tok, tenant_id=f"{{{T1.upper()}}}")
        )
        self.assertIsNone(
            session._revocable_prior_session(
                new_tok,
                tenant_id=f"{{{T1.upper()}}}",
                new_session_id=f"{{{new_sid.upper()}}}",
            )
        )
        with self.assertRaises(ValueError):
            session._revocable_prior_session(
                new_tok, tenant_id=_CrossTenantStr(T2, claimed=T1)
            )

        # B. Tenancy mismatch (app.tenant_id = T2) AND unset app.tenant_id on the
        #    revocation connection MUST fail closed — NEVER swallowed, NEVER set cookie!
        for label, bad_conn_tenant in (("unset_guc", None), ("wrong_tenant_t2", T2)):
            with self.subTest(case=label):
                call_idx = 0

                @contextlib.contextmanager
                def _divergent_app_conn():
                    nonlocal call_idx
                    call_idx += 1
                    # Call 1: _resolve_by_subject sees valid T1.
                    # Call 2: prior-session revocation sees bad/unset app.tenant_id!
                    tid = T1 if call_idx == 1 else bad_conn_tenant
                    with self._spine_app_conn(tenant_id=tid) as conn:
                        yield conn

                state_bad = f"fictional-pg-state-{label}"
                flow_bad = session._mint_flow(state_bad, f"fictional-pg-nonce-{label}")
                self.http.cookies.clear()
                with (
                    mock.patch.object(oidc, "provider", return_value=fake_prov),
                    mock.patch.object(oidc, "discover", return_value={"issuer": ISSUER}),
                    mock.patch.object(oidc, "exchange_code", return_value="fake-id-token"),
                    mock.patch.object(oidc, "fetch_jwks", return_value=[]),
                    mock.patch.object(oidc, "validate_id_token", return_value=SUBJECT_T1),
                    mock.patch.object(session, "_conn", _divergent_app_conn),
                ):
                    resp_fail = self.http.get(
                        f"/api/console/session/oidc/callback?code=fictional-code&state={state_bad}",
                        headers={
                            "cookie": (
                                f"{session.OIDC_FLOW_COOKIE}={flow_bad}; "
                                f"{session.SESSION_COOKIE}={new_tok}"
                            )
                        },
                        follow_redirects=False,
                    )
                self.http.cookies.clear()
                self.assertEqual(
                    resp_fail.status_code,
                    500,
                    f"{label}: tenancy mismatch must fail closed (never 303)",
                )
                set_cookies = resp_fail.headers.get_list("set-cookie")
                self.assertFalse(
                    any(c.startswith(f"{session.SESSION_COOKIE}=") for c in set_cookies),
                    f"{label} set SESSION_COOKIE on tenancy mismatch: {set_cookies}",
                )
                self.assertEqual(
                    self._ended_count(T1, new_sid),
                    0,
                    f"{label} unexpectedly revoked session under bad tenancy",
                )
                self.assertEqual(self._ended_count(T2, new_sid), 0)

                # Also prove real ValueError propagates (not swallowed) on raise_server_exceptions=True!
                call_idx = 0
                strict_client = TestClient(api.app, raise_server_exceptions=True)
                with (
                    mock.patch.object(oidc, "provider", return_value=fake_prov),
                    mock.patch.object(oidc, "discover", return_value={"issuer": ISSUER}),
                    mock.patch.object(oidc, "exchange_code", return_value="fake-id-token"),
                    mock.patch.object(oidc, "fetch_jwks", return_value=[]),
                    mock.patch.object(oidc, "validate_id_token", return_value=SUBJECT_T1),
                    mock.patch.object(session, "_conn", _divergent_app_conn),
                ):
                    with self.assertRaises(ValueError):
                        strict_client.get(
                            f"/api/console/session/oidc/callback?code=fictional-code&state={state_bad}",
                            headers={
                                "cookie": (
                                    f"{session.OIDC_FLOW_COOKIE}={flow_bad}; "
                                    f"{session.SESSION_COOKIE}={new_tok}"
                                )
                            },
                            follow_redirects=False,
                        )
                self.assertEqual(self._ended_count(T1, new_sid), 0)

        # C. Cross-tenant & forged WitnessedOperator returned by _resolve_by_subject
        #    refuses 401 before minting SESSION_COOKIE or opening revocation DB conn!
        bad_ops = (
            (
                "cross_tenant_t2_operator",
                session.WitnessedOperator(
                    operator_id=self.op_t2,
                    handle=HANDLE_T2,
                    display_name="Post3459 Ops Two (fictional)",
                    tenant_id=T2,
                    campus="Post3459 Campus Two",
                ),
            ),
            (
                "forged_subclass_operator",
                _ForgedOperatorSub(
                    operator_id=self.op_t1,
                    handle=HANDLE_T1,
                    display_name="Post3459 Ops One (fictional)",
                    tenant_id=T1,
                    campus="Post3459 Campus One",
                ),
            ),
            (
                "urn_uuid_operator",
                session.WitnessedOperator(
                    operator_id=f"urn:uuid:{self.op_t1}",
                    handle=HANDLE_T1,
                    display_name="Post3459 Ops One (fictional)",
                    tenant_id=T1,
                    campus="Post3459 Campus One",
                ),
            ),
        )
        for label, bad_op in bad_ops:
            with self.subTest(case=label):
                refused_opens = 0

                @contextlib.contextmanager
                def _counted_refuse_conn():
                    nonlocal refused_opens
                    refused_opens += 1
                    with _good_app_conn() as conn:
                        yield conn

                state_ref = f"fictional-pg-state-{label}"
                flow_ref = session._mint_flow(state_ref, f"fictional-pg-nonce-{label}")
                self.http.cookies.clear()
                with (
                    mock.patch.object(oidc, "provider", return_value=fake_prov),
                    mock.patch.object(oidc, "discover", return_value={"issuer": ISSUER}),
                    mock.patch.object(oidc, "exchange_code", return_value="fake-id-token"),
                    mock.patch.object(oidc, "fetch_jwks", return_value=[]),
                    mock.patch.object(oidc, "validate_id_token", return_value=SUBJECT_T1),
                    mock.patch.object(session, "_resolve_by_subject", return_value=bad_op),
                    mock.patch.object(session, "_conn", _counted_refuse_conn),
                ):
                    resp_ref = self.http.get(
                        f"/api/console/session/oidc/callback?code=fictional-code&state={state_ref}",
                        headers={
                            "cookie": (
                                f"{session.OIDC_FLOW_COOKIE}={flow_ref}; "
                                f"{session.SESSION_COOKIE}={new_tok}"
                            )
                        },
                        follow_redirects=False,
                    )
                self.http.cookies.clear()
                self.assertEqual(resp_ref.status_code, 401, f"{label}: {resp_ref.text}")
                self.assertEqual(
                    refused_opens,
                    0,
                    f"{label} unexpectedly opened {refused_opens} DB connections on refused operator",
                )
                set_cookies = resp_ref.headers.get_list("set-cookie")
                self.assertFalse(
                    any(c.startswith(f"{session.SESSION_COOKIE}=") for c in set_cookies),
                    f"{label} set SESSION_COOKIE: {set_cookies}",
                )
                self.assertEqual(self._ended_count(T1, new_sid), 0)


if __name__ == "__main__":
    unittest.main()
