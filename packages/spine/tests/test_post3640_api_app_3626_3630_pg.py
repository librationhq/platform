"""Post-#3640 API App Hardening (Closes #3626, #3628, #3629, #3630) — Live
PostgreSQL 18 witnesses under real `spine_app` (`NOSUPERUSER`, `NOBYPASSRLS`,
`FORCE RLS`) for `packages/spine/api/app.py` and
`packages/spine/api/oncall_roster.py`.

Proves against real PostgreSQL 18 (`db_util.start_db()`, real migrations,
triggers, FKs, and FORCE RLS policies):
  1. #3626 (`_receive_ordinary_web_report` & `_notice_words`):
     - Closed (`conn.close()`) and server-terminated (`pg_terminate_backend(pid, 5000)`)
       `spine_app` connections fail closed with `RuntimeError` (never uncaught
       `AttributeError`, never silently swallowed into `_Said(withheld='cannot')`).
     - Real `autocommit=False, IDLE` `spine_app` connection is refused by
       `_receive_ordinary_web_report` with `ValueError` (leaving connection
       `IDLE` and writing 0 rows), admits cleanly inside `with conn.transaction():`,
       and leaves `_notice_words` cleanly `IDLE`.
  2. #3628 (`_verified_console_operator`, `GET /api/console/queue`,
     `GET /api/console/cards/{card_id}/evidence`):
     - Hollow `object.__new__(WitnessedOperator)`, partial `model_construct`,
       `uuid.UUID`-typed `tenant_id`, invalid `handle` (`""`, `"bad handle"`),
       and invisible `display_name`/`campus` fail closed HTTP 403 under real
       `spine_app` with ZERO `access.member_view` rows staged.
     - Valid live operator returns HTTP 200 and stages 1 `access.member_view` row.
  3. #3629 (`GET /r/{receipt}`):
     - Under `SPINE_TENANT_ID = f"urn:uuid:{T1}"` and `"not-a-uuid"`, BOTH a
       real signed receipt for a persisted report and forged/short receipts
       return uniform HTTP 500 (zero 404-vs-500 MAC-validity oracle, zero
       `access.member_view` rows staged).
     - Under canonical `SPINE_TENANT_ID = T1`, the valid signed receipt returns
       HTTP 200 and forged receipts return HTTP 404.
  4. #3630 (`PUT /api/console/oncall/roster`, `_safety_line_elevated`,
     `_safety_line_elevated_on`, `GET /api/intake/safety-posture`):
     - `PUT /api/console/oncall/roster` with escaped lone UTF-16 surrogate in
       `primary_endpoint` returns HTTP 422 without `'codec can't encode'` and
       writes 0 rows to `spine.oncall_roster`.
     - `_safety_line_elevated()` on real `autocommit=False, IDLE` `spine_app`
       connection runs `DbProviderHealth(_borrow_conn, provider=health_provider(conn)).is_open`
       inside `conn.transaction()`, leaves connection `IDLE` (zero `INTRANS`
       leak), honors patched `DbProviderHealth.is_open` (raising or returning
       non-`bool` `None` -> fails toward open `True`, HTTP 200 on
       `GET /api/intake/safety-posture`), and accurately reads real closed
       (`False`) and open (`True`) `spine.provider_health` rows.

Fictional data only (`example.edu`, `+12015550161`, synthetic campus UUIDs).
"""
from __future__ import annotations

import contextlib
import json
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
from packages.spine.api import oncall_roster, session  # noqa: E402
from packages.spine.notify.compose import (  # noqa: E402
    NEWEST_SNAPSHOT,
    artifact_hash,
    rendering_artifact,
)
from packages.spine.notify.token import snapshot_commitment  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_living_loop as loop  # noqa: E402
from packages.spine.tests import test_notice_page_content as npc  # noqa: E402
from packages.spine.understand.health_store import health_provider  # noqa: E402

T1 = db_util.TENANT
HANDLE = "post3640-ops"
PW = "fictional-post3640-pg-password"
HTML_HDR = {"Accept": "text/html,application/xhtml+xml;q=0.9"}
TX_IDLE = psycopg.pq.TransactionStatus.IDLE
TX_INTRANS = psycopg.pq.TransactionStatus.INTRANS


class Post3640ApiAppLivePg(npc._Witness, unittest.TestCase):
    """Live PG18 `spine_app` + `FORCE RLS` witnesses for #3626, #3628, #3629, #3630."""

    @classmethod
    def setUpClass(cls):
        saved_env = {
            k: os.environ.get(k)
            for k in ("SPINE_DATABASE_URL", "SPINE_TENANT_ID", "SPINE_SESSION_SECRET")
        }

        def _restore_env():
            for k, v in saved_env.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v

        cls.addClassCleanup(_restore_env)
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        loop.prepare_living_campus(cls)
        cls.addClassCleanup(cls.conn.close)
        cls.addClassCleanup(cls.client.close)

        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "fictional-post3640-pg-secret"

        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                "VALUES (%s, %s, 'Post3640 Ops (fictional)', crypt(%s, gen_salt('bf'))) "
                "ON CONFLICT (tenant_id, handle) DO UPDATE SET active = true "
                "RETURNING operator_id::text",
                (T1, HANDLE, PW),
            )
            cls.operator_id = cur.fetchone()[0]
        cls.http = TestClient(api.app, raise_server_exceptions=False)
        cls.addClassCleanup(cls.http.close)

    def setUp(self):
        self.sign, _, _ = self._authority()

    @contextlib.contextmanager
    def _spine_app_conn(self, *, autocommit: bool = True, tenant_id: str | None = T1):
        conn = psycopg.connect(db_util.DSN, autocommit=autocommit)
        try:
            conn.execute("SET ROLE spine_app")
            if tenant_id is not None:
                conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            if not autocommit:
                conn.commit()
            user, is_super, bypass = conn.execute(
                "SELECT current_user, rolsuper, rolbypassrls "
                "FROM pg_roles WHERE rolname = current_user"
            ).fetchone()
            if not autocommit:
                conn.commit()
            self.assertEqual((user, is_super, bypass), ("spine_app", False, False))
            yield conn
        finally:
            try:
                conn.close()
            except psycopg.Error:
                pass

    def _seed_signed_notice_delivery(self, tag: str) -> tuple[str, str, str]:
        card_id, notice_id = self._drafted(tag)
        with self.conn.cursor() as cur:
            cur.execute(NEWEST_SNAPSHOT, (T1, card_id, False))
            snap_id = str(cur.fetchone()[0])
        art = rendering_artifact(self.conn, tenant_id=T1, snapshot_id=snap_id, notice_id=notice_id)
        expected_words = art["rendered_body"]
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                "reason, rendering_hash, artifact, snapshot_digest) "
                "VALUES (%s, %s, 'dean-rivera@example.edu', "
                "'fictional post3640 pg approval', %s, %s, %s) "
                "RETURNING approval_id::text",
                (
                    T1,
                    card_id,
                    artifact_hash(art),
                    json.dumps(art),
                    snapshot_commitment(self.conn, tenant_id=T1, snapshot_id=snap_id),
                ),
            )
            approval_id = cur.fetchone()[0]
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', approval_id = %s, "
                "expiry = now() + interval '2 days' "
                "WHERE tenant_id = %s AND notice_id = %s AND state = 'draft'",
                (approval_id, T1, notice_id),
            )
            cur.execute(
                "INSERT INTO spine.delivery_projections "
                "(tenant_id, notice_id, recipient_ref, channel, state) "
                "VALUES (%s, %s, %s, 'sms', 'dispatched') "
                "RETURNING delivery_id::text",
                (T1, notice_id, npc.OKAFOR),
            )
            delivery_id = cur.fetchone()[0]
        self.addCleanup(
            self.conn.execute,
            "UPDATE spine.notices SET state = 'notice_resolved' "
            "WHERE tenant_id = %s AND notice_id = %s",
            (T1, notice_id),
        )
        return card_id, delivery_id, expected_words

    @staticmethod
    def _with_extra(op: session.WitnessedOperator, extra: object) -> session.WitnessedOperator:
        op.__pydantic_extra__ = extra
        return op

    def _access_view_count(self, route: str) -> int:
        return self.conn.execute(
            "SELECT count(*) FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'access.member_view' "
            "  AND payload->>'route' = %s",
            (T1, route),
        ).fetchone()[0]

    # ── #3626: closed / terminated / autocommit=False IDLE live PG18 ─────────

    def test_3626_closed_and_terminated_spine_app_conns_fail_closed_runtime_error(self):
        _, delivery_id, expected_words = self._seed_signed_notice_delivery("pg-3626")

        # 1. Closed psycopg connection -> RuntimeError in both helpers.
        with self._spine_app_conn(autocommit=True, tenant_id=T1) as conn:
            conn.close()
            self.assertTrue(conn.closed)
            with self.assertRaises(RuntimeError):
                api._receive_ordinary_web_report(
                    conn,
                    tenant_id=T1,
                    content_text="Fictional hallway door won't latch.",
                    reporter_ref=None,
                    occurred_at=None,
                )
            with self.assertRaises(RuntimeError):
                api._notice_words(conn, T1, delivery_id, "notice_active", True)

        # 2. Backend terminated via pg_terminate_backend(pid, 5000) -> broken/closed
        #    connection fails closed with RuntimeError (never swallowed into _Said).
        with self._spine_app_conn(autocommit=True, tenant_id=T1) as victim:
            victim_pid = victim.execute("SELECT pg_backend_pid()").fetchone()[0]
            terminated = self.conn.execute(
                "SELECT pg_terminate_backend(%s, 5000)",
                (victim_pid,),
            ).fetchone()[0]
            self.assertTrue(terminated)
            try:
                victim.execute("SELECT 1")
            except psycopg.OperationalError:
                pass
            self.assertTrue(victim.closed or victim.broken)
            with self.assertRaises(RuntimeError):
                api._receive_ordinary_web_report(
                    victim,
                    tenant_id=T1,
                    content_text="Fictional stairwell bulb flickers.",
                    reporter_ref=None,
                    occurred_at=None,
                )
            with self.assertRaises(RuntimeError):
                api._notice_words(victim, T1, delivery_id, "notice_active", True)

        # 3. Live autocommit=False IDLE: _receive_ordinary_web_report refuses with
        #    ValueError leaving conn IDLE; _notice_words succeeds leaving conn IDLE.
        with self._spine_app_conn(autocommit=False, tenant_id=T1) as ac_false:
            self.assertFalse(ac_false.autocommit)
            self.assertEqual(ac_false.info.transaction_status, TX_IDLE)
            before_reports = self.conn.execute(
                "SELECT count(*) FROM spine.reports WHERE tenant_id = %s",
                (T1,),
            ).fetchone()[0]
            with self.assertRaises(ValueError):
                api._receive_ordinary_web_report(
                    ac_false,
                    tenant_id=T1,
                    content_text="Fictional hallway ramp railing loose.",
                    reporter_ref=None,
                    occurred_at=None,
                )
            self.assertEqual(ac_false.info.transaction_status, TX_IDLE)
            after_reports = self.conn.execute(
                "SELECT count(*) FROM spine.reports WHERE tenant_id = %s",
                (T1,),
            ).fetchone()[0]
            self.assertEqual(after_reports, before_reports)

            said = api._notice_words(ac_false, T1, delivery_id, "notice_active", True)
            self.assertEqual(said.words, expected_words)
            self.assertEqual(ac_false.info.transaction_status, TX_IDLE)

            # Inside an explicit caller transaction (INTRANS), admission succeeds & commits.
            with ac_false.transaction():
                self.assertEqual(ac_false.info.transaction_status, TX_INTRANS)
                outcome = api._receive_ordinary_web_report(
                    ac_false,
                    tenant_id=T1,
                    content_text="Fictional north library water fountain drips.",
                    reporter_ref=None,
                    occurred_at=None,
                )
                self.assertEqual(outcome.response.disposition, "admitted")
            self.assertEqual(ac_false.info.transaction_status, TX_IDLE)

    # ── #3628: _verified_console_operator live PG18 spine_app ────────────────

    def test_3628_console_queue_and_evidence_reject_hollow_uuid_and_bad_handle_before_seal(self):
        card_id, _, _ = self._seed_signed_notice_delivery("pg-3628")
        bad_ops = (
            ("hollow", object.__new__(session.WitnessedOperator)),
            (
                "partial",
                session.WitnessedOperator.model_construct(
                    operator_id=self.operator_id,
                    tenant_id=T1,
                ),
            ),
            (
                "uuid_tenant",
                session.WitnessedOperator.model_construct(
                    operator_id=self.operator_id,
                    tenant_id=uuid.UUID(T1),
                    handle=HANDLE,
                    display_name="Post3640 Ops (fictional)",
                    campus="Meridian Ridge",
                ),
            ),
            (
                "bad_handle_space",
                session.WitnessedOperator.model_construct(
                    operator_id=self.operator_id,
                    tenant_id=T1,
                    handle="bad handle",
                    display_name="Post3640 Ops (fictional)",
                    campus="Meridian Ridge",
                ),
            ),
            (
                "empty_handle",
                session.WitnessedOperator.model_construct(
                    operator_id=self.operator_id,
                    tenant_id=T1,
                    handle="",
                    display_name="Post3640 Ops (fictional)",
                    campus="Meridian Ridge",
                ),
            ),
            (
                "invisible_display_name",
                session.WitnessedOperator.model_construct(
                    operator_id=self.operator_id,
                    tenant_id=T1,
                    handle=HANDLE,
                    display_name="\u200b",
                    campus="Meridian Ridge",
                ),
            ),
            (
                "tampered_extra_dict",
                self._with_extra(
                    session.WitnessedOperator(
                        operator_id=self.operator_id,
                        tenant_id=T1,
                        handle=HANDLE,
                        display_name="Post3640 Ops (fictional)",
                        campus="Meridian Ridge",
                    ),
                    {"injected": True},
                ),
            ),
            (
                "hollow_smuggled_extra",
                self._with_extra(
                    object.__new__(session.WitnessedOperator),
                    {
                        "operator_id": self.operator_id,
                        "tenant_id": T1,
                        "handle": HANDLE,
                        "display_name": "Post3640 Ops (fictional)",
                        "campus": "Meridian Ridge",
                    },
                ),
            ),
        )
        before_q = self._access_view_count("GET /api/console/queue")
        before_e = self._access_view_count("GET /api/console/cards/{card_id}/evidence")

        prev = api.app.dependency_overrides.copy()
        self.addCleanup(
            lambda: (api.app.dependency_overrides.clear(), api.app.dependency_overrides.update(prev))
        )
        with mock.patch.object(api, "_conn", self._spine_app_conn):
            for label, bad_op in bad_ops:
                with self.subTest(case=label):
                    api.app.dependency_overrides[session.require_operator] = (
                        lambda _op: (lambda: _op)
                    )(bad_op)
                    rq = self.http.get("/api/console/queue")
                    re_ = self.http.get(f"/api/console/cards/{card_id}/evidence")
                    self.assertEqual(rq.status_code, 403, rq.text)
                    self.assertEqual(re_.status_code, 403, re_.text)

        self.assertEqual(self._access_view_count("GET /api/console/queue"), before_q)
        self.assertEqual(self._access_view_count("GET /api/console/cards/{card_id}/evidence"), before_e)

        # Positive control: valid operator succeeds 200 and stages 1 seal per route.
        good_op = session.WitnessedOperator(
            operator_id=self.operator_id,
            handle=HANDLE,
            display_name="Post3640 Ops (fictional)",
            tenant_id=T1,
            campus="Meridian Ridge",
        )
        api.app.dependency_overrides[session.require_operator] = lambda: good_op
        with mock.patch.object(api, "_conn", self._spine_app_conn):
            rq_ok = self.http.get("/api/console/queue")
            re_ok = self.http.get(f"/api/console/cards/{card_id}/evidence")
        self.assertEqual(rq_ok.status_code, 200, rq_ok.text)
        self.assertEqual(re_ok.status_code, 200, re_ok.text)
        self.assertEqual(self._access_view_count("GET /api/console/queue"), before_q + 1)
        self.assertEqual(self._access_view_count("GET /api/console/cards/{card_id}/evidence"), before_e + 1)

    # ── #3629: GET /r/{receipt} uniform 500 before MAC under bad tenant ──────

    def test_3629_report_read_no_mac_oracle_under_urn_uuid_or_malformed_tenant_pg(self):
        with mock.patch.object(api, "_conn", self._spine_app_conn):
            submitted = self.http.post(
                "/api/reports",
                json={"content_text": "Fictional greenhouse door hinge squeaks."},
            )
        self.assertEqual(submitted.status_code, 200, submitted.text)
        valid_receipt = submitted.json()["receipt"]
        self.assertIsNotNone(valid_receipt)
        forged_43 = "A" * 43
        short_link = "fictional-short"

        before_views = self._access_view_count("GET /r/{receipt}")
        for label, bad_tenant in (
            ("urn_uuid", f"urn:uuid:{T1}"),
            ("malformed", "not-a-uuid"),
        ):
            with self.subTest(tenant=label):
                with (
                    mock.patch.dict(os.environ, {"SPINE_TENANT_ID": bad_tenant}),
                    mock.patch.object(api, "_conn", self._spine_app_conn),
                ):
                    r_valid = self.http.get(f"/r/{valid_receipt}", headers=HTML_HDR)
                    r_forged = self.http.get(f"/r/{forged_43}", headers=HTML_HDR)
                    r_short = self.http.get(f"/r/{short_link}", headers=HTML_HDR)
                self.assertEqual(
                    (r_valid.status_code, r_forged.status_code, r_short.status_code),
                    (500, 500, 500),
                )
        self.assertEqual(self._access_view_count("GET /r/{receipt}"), before_views)

        # Positive control: canonical SPINE_TENANT_ID serves valid receipt 200 and forged 404.
        with mock.patch.object(api, "_conn", self._spine_app_conn):
            r_ok = self.http.get(f"/r/{valid_receipt}", headers=HTML_HDR)
            r_404 = self.http.get(f"/r/{forged_43}", headers=HTML_HDR)
        self.assertEqual(r_ok.status_code, 200, r_ok.text)
        self.assertEqual(r_404.status_code, 404, r_404.text)

    # ── #3630: roster surrogate 422 + _safety_line_elevated PG18 tx hygiene ──

    def test_3630_roster_surrogate_and_safety_line_elevated_live_pg(self):
        # 1. PUT /api/console/oncall/roster with lone surrogate -> 422 without codec leak, 0 rows written.
        good_op = session.WitnessedOperator(
            operator_id=self.operator_id,
            handle=HANDLE,
            display_name="Post3640 Ops (fictional)",
            tenant_id=T1,
            campus="Meridian Ridge",
        )
        prev = api.app.dependency_overrides.copy()
        api.app.dependency_overrides[session.require_operator] = lambda: good_op
        self.addCleanup(
            lambda: (api.app.dependency_overrides.clear(), api.app.dependency_overrides.update(prev))
        )
        before_roster = self.conn.execute(
            "SELECT count(*) FROM spine.oncall_roster WHERE tenant_id = %s",
            (T1,),
        ).fetchone()[0]
        with mock.patch.object(oncall_roster, "_conn", self._spine_app_conn):
            resp = self.http.put(
                "/api/console/oncall/roster",
                content=b'{"primary_ref":"nr-oncall","primary_endpoint":"\\ud800"}',
                headers={"content-type": "application/json"},
            )
        self.assertEqual(resp.status_code, 422, resp.text)
        self.assertNotIn("codec can't encode", resp.text.lower())
        after_roster = self.conn.execute(
            "SELECT count(*) FROM spine.oncall_roster WHERE tenant_id = %s",
            (T1,),
        ).fetchone()[0]
        self.assertEqual(after_roster, before_roster)

        # 2. _safety_line_elevated() on real autocommit=False IDLE spine_app connection:
        #    reads closed (False) and open (True) breaker states without leaking INTRANS,
        #    and honors patched DbProviderHealth.is_open (fault or non-bool -> True / HTTP 200).
        provider = health_provider(self.conn)
        self.conn.execute(
            "INSERT INTO spine.provider_health (provider, opened_at) "
            "VALUES (%s, NULL) "
            "ON CONFLICT (provider) DO UPDATE SET opened_at = NULL",
            (provider,),
        )
        self.addCleanup(
            self.conn.execute,
            "UPDATE spine.provider_health SET opened_at = NULL WHERE provider = %s",
            (provider,),
        )

        with self._spine_app_conn(autocommit=False, tenant_id=T1) as ac_false:
            @contextlib.contextmanager
            def _reuse_ac_false():
                yield ac_false

            with mock.patch.object(api, "_conn", _reuse_ac_false):
                self.assertEqual(ac_false.info.transaction_status, TX_IDLE)
                self.assertIs(api._safety_line_elevated(), False)
                self.assertEqual(
                    ac_false.info.transaction_status,
                    TX_IDLE,
                    "_safety_line_elevated leaked INTRANS on autocommit=False IDLE",
                )

                # Patched DbProviderHealth.is_open raising -> True (not bypassed!).
                with mock.patch.object(
                    api.DbProviderHealth,
                    "is_open",
                    new_callable=mock.PropertyMock,
                    side_effect=RuntimeError("injected fault"),
                ):
                    self.assertIs(api._safety_line_elevated(), True)
                self.assertEqual(ac_false.info.transaction_status, TX_IDLE)

                # Patched DbProviderHealth.is_open returning None -> True + HTTP 200 posture!
                with mock.patch.object(
                    api.DbProviderHealth,
                    "is_open",
                    new_callable=mock.PropertyMock,
                    return_value=None,
                ):
                    self.assertIs(api._safety_line_elevated(), True)
                    posture = self.http.get("/api/intake/safety-posture")
                    self.assertEqual(posture.status_code, 200, posture.text)
                    self.assertEqual(posture.json(), {"elevate_safety_line": True})
                self.assertEqual(ac_false.info.transaction_status, TX_IDLE)

                # Real open breaker in DB -> True, still leaves conn IDLE.
                self.conn.execute(
                    "UPDATE spine.provider_health SET opened_at = now() WHERE provider = %s",
                    (provider,),
                )
                self.assertIs(api._safety_line_elevated(), True)
                self.assertEqual(ac_false.info.transaction_status, TX_IDLE)


if __name__ == "__main__":
    unittest.main()
