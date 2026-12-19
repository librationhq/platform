"""Live PG18 ``spine_app`` + ``FORCE RLS`` witnesses for Batch 56G (#3594, #3595).

Exercises every hardened cure in ``packages/spine/route/resolve.py`` end-to-end
against real PostgreSQL 18 under restricted ``spine_app`` (``NOSUPERUSER
NOBYPASSRLS``) + ``FORCE RLS``:

  1. #3594 (P1) — Connection contract, transport error propagation, & single
     ``backup_to`` walk:
       * Closed ``psycopg.Cursor`` and closed ``psycopg.Connection`` fail
         closed with ``RuntimeError`` across ``resolve()``,
         ``_release_in_force()``, and ``routing_edge_types()``.
       * Terminated backend (live ``pg_terminate_backend`` on an open
         ``spine_app`` session) propagates ``psycopg.OperationalError``
         unmasked rather than masking it into ``ValueError``.
       * ``routing_edge_types()`` checks ``INERROR``/closed connection state
         BEFORE ``ontology_release`` validation.
       * Real concurrent ``READ COMMITTED`` ``INSERT INTO spine.graph_edges``
         adding a ``backup_to`` edge right after ``_answering_in_window()``
         walks ``backup_to`` cannot cause ``resolve()`` to re-query
         ``backup_to`` and contradict ``_answering_in_window()`` (two-sided
         proof: a subsequent ``resolve()`` observes the newly committed edge).
  2. #3595 (P1) — Safe tenancy validation, forged UUIDs, NUL/surrogates,
     ``tzinfo`` exceptions, & Year-0001 positive-offset deadline arithmetic:
       * ``_HostileRepr`` / ``_HostileStr`` / ``_HostileReprStr``, forged
         ``object.__new__(UUID)``, and raw secret ``tenant_id`` strings fail
         with value-free ``ValueError`` (never ``RuntimeError`` or raw-value
         echo) on set, wrong-tenant, and unset-GUC ``spine_app`` sessions and
         return strictly ``IDLE``.
       * NUL (``\\x00``) and lone surrogates (``\\ud800``) on ``entities``,
         ``issue_class``, ``urgency``, ``calendar_window``, and
         ``ontology_release`` fail with ``ValueError`` before SQL (never PG
         ``DataError`` / ``UnicodeEncodeError`` / ``INERROR``), returning
         strictly ``IDLE``.
       * Custom ``tzinfo.utcoffset()`` raising ``RuntimeError`` /
         ``AttributeError`` converts cleanly to value-free ``ValueError``.
       * ``0001-01-01T01:00:00+05:00`` + ``1440m`` resolves to exact
         ``0001-01-02T01:00:00+05:00`` (``0001-01-01T20:00:00Z``).

Fictional campus data only (``example.edu``, synthetic UUIDs, injected clocks).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone, tzinfo
import pathlib
import sys
import unittest
from unittest import mock
from uuid import UUID

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402
from psycopg.types.json import Jsonb  # noqa: E402

from packages.spine.route import resolve as resolve_mod  # noqa: E402
from packages.spine.route.resolve import (  # noqa: E402
    Assignment,
    _release_in_force,
    resolve,
    routing_edge_types,
)
from packages.spine.tests import db_util  # noqa: E402


T1 = db_util.TENANT
T2 = str(UUID("00000000-0000-4000-8000-000000005609"))
NOW = datetime(2026, 12, 16, 12, 0, 0, tzinfo=timezone.utc)
CLASS = "access.vertical_transport"
_PROV = Jsonb(
    {
        "source_document": "batch56g-witness",
        "page": 0,
        "ingestion_run": "batch56g",
    }
)


class _HostileRepr:
    def __repr__(self):
        raise RuntimeError("hostile-repr-pg-3595")


class _HostileStr:
    def __str__(self):
        raise RuntimeError("hostile-str-pg-3595")


class _HostileReprStr:
    def __repr__(self):
        raise RuntimeError("hostile-repr-pg-3595")

    def __str__(self):
        raise RuntimeError("hostile-str-pg-3595")


class _ExplodingTz(tzinfo):
    def __init__(self, exc: Exception):
        self._exc = exc
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        raise self._exc

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "BOOM"


def _forged_uuid(raw_int: object, *, set_int: bool = True) -> UUID:
    obj = object.__new__(UUID)
    if set_int:
        object.__setattr__(obj, "int", raw_int)
    return obj


class Batch56GRouteResolveLivePG18Test(unittest.TestCase):
    """Live PG18 witnesses under restricted `spine_app` (`NOSUPERUSER NOBYPASSRLS`)."""

    LOGIN = "fix56g_app_login"
    PASSWORD = "fix56g-fictional-pass"

    ASSET_MAIN = "asset-56g-main"
    ASSET_RC_BACKUP = "asset-56g-rc-backup"
    SEAT_MAIN = "seat-56g-main"
    SEAT_RC_PRI = "seat-56g-rc-pri"
    SEAT_RC_NEW_BACKUP = "seat-56g-rc-new-backup"
    POLICY_1440 = "policy-56g-1440"

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.su = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su.close)

        with cls.su.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT release_id, ontology_release FROM graph.releases "
                "WHERE tenant_id = %s "
                "ORDER BY ratified_at DESC, release_id DESC LIMIT 1",
                (T1,),
            )
            cls.release, cls.ontology = cur.fetchone()
            cur.execute(f"DROP ROLE IF EXISTS {cls.LOGIN}")
            cur.execute(
                f"CREATE ROLE {cls.LOGIN} LOGIN PASSWORD '{cls.PASSWORD}' "
                "NOSUPERUSER NOBYPASSRLS"
            )
            cur.execute(f"GRANT spine_app TO {cls.LOGIN}")
        cls.addClassCleanup(cls._drop_login)

        cls.app_dsn = db_util.DSN.replace(
            "postgres:test@", f"{cls.LOGIN}:{cls.PASSWORD}@"
        )
        cls._seed_fixtures()

        with psycopg.connect(cls.app_dsn, autocommit=True) as check_conn:
            with check_conn.cursor() as cur:
                cur.execute(
                    "SELECT rolsuper, rolbypassrls FROM pg_roles "
                    "WHERE rolname = CURRENT_USER"
                )
                assert cur.fetchone() == (False, False)

    @classmethod
    def _drop_login(cls):
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            c.execute(
                "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                "WHERE usename = %s",
                (cls.LOGIN,),
            )
            c.execute(f"DROP ROLE IF EXISTS {cls.LOGIN}")

    @classmethod
    def _node(cls, cur, node_id: str, node_type: str, attrs: dict | None = None):
        cur.execute(
            "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
            "ontology_release, node_id, node_type, label, "
            "epistemic_class, provenance, attrs) VALUES "
            "(%s,%s,%s,%s,%s,%s,'asserted_fact',%s,%s) ON CONFLICT DO NOTHING",
            (
                T1,
                cls.release,
                cls.ontology,
                node_id,
                node_type,
                node_id,
                _PROV,
                Jsonb(attrs or {}),
            ),
        )

    @classmethod
    def _edge(cls, cur, edge_type: str, src: str, dst: str, attrs: dict | None = None):
        cur.execute(
            "INSERT INTO spine.graph_edges (tenant_id, release_id, "
            "ontology_release, edge_type, src_node, dst_node, "
            "epistemic_class, provenance, attrs) VALUES "
            "(%s,%s,%s,%s,%s,%s,'asserted_fact',%s,%s) ON CONFLICT DO NOTHING",
            (
                T1,
                cls.release,
                cls.ontology,
                edge_type,
                src,
                dst,
                _PROV,
                Jsonb(attrs or {}),
            ),
        )

    @classmethod
    def _seed_fixtures(cls):
        with cls.su.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cls._node(cur, cls.ASSET_MAIN, "asset")
            cls._node(cur, cls.ASSET_RC_BACKUP, "asset")
            for seat in (cls.SEAT_MAIN, cls.SEAT_RC_PRI, cls.SEAT_RC_NEW_BACKUP):
                cls._node(cur, seat, "duty_seat")
            cls._node(
                cur,
                cls.POLICY_1440,
                "escalation_policy",
                {
                    "ack_minutes": {"critical": 5, "routine": 1440},
                    "sla_minutes": {"critical": 30, "routine": 2880},
                },
            )
            cls._edge(
                cur, "route_to", cls.ASSET_MAIN, cls.SEAT_MAIN, {"issue_class": CLASS}
            )
            cls._edge(
                cur,
                "route_to",
                cls.ASSET_RC_BACKUP,
                cls.SEAT_RC_PRI,
                {"issue_class": CLASS},
            )
            cls._edge(cur, "governed_by", cls.SEAT_MAIN, cls.POLICY_1440)
            cls._edge(cur, "governed_by", cls.SEAT_RC_PRI, cls.POLICY_1440)
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, 'zz-batch56g', "
                "'Fictional Campus 56G', true) ON CONFLICT DO NOTHING",
                (T2,),
            )

    def _app_conn(self, *, tenant_id: str | None = T1, autocommit: bool = False):
        conn = psycopg.connect(self.app_dsn, autocommit=autocommit)
        self.addCleanup(conn.close)
        if tenant_id is not None:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
                )
            if not autocommit:
                conn.commit()
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
        return conn

    def test_pg18_3594_closed_cursor_closed_conn_inerror_and_terminated_backend(self):
        # 1. Closed cursor on open connection -> RuntimeError
        conn = self._app_conn(tenant_id=T1, autocommit=False)
        cur = conn.cursor()
        cur.close()
        self.assertTrue(cur.closed)
        with self.assertRaises(RuntimeError):
            resolve(
                cur,
                tenant_id=T1,
                issue_class=CLASS,
                entities=[self.ASSET_MAIN],
                urgency="critical",
                calendar_window="business_hours",
                now=NOW,
            )
        with self.assertRaises(RuntimeError):
            _release_in_force(cur, T1)
        with self.assertRaises(RuntimeError):
            routing_edge_types(cur, None)

        # 2. Closed connection -> RuntimeError
        conn_closed = psycopg.connect(self.app_dsn, autocommit=False)
        cur_of_closed = conn_closed.cursor()
        conn_closed.close()
        self.assertTrue(conn_closed.closed)
        with self.assertRaises(RuntimeError):
            resolve(
                cur_of_closed,
                tenant_id=T1,
                issue_class=CLASS,
                entities=[self.ASSET_MAIN],
                urgency="critical",
                calendar_window="business_hours",
                now=NOW,
            )
        with self.assertRaises(RuntimeError):
            _release_in_force(cur_of_closed, T1)
        with self.assertRaises(RuntimeError):
            routing_edge_types(cur_of_closed, None)

        # 3. INERROR + bad ontology_release -> RuntimeError (not ValueError)
        c_err = self._app_conn(tenant_id=T1, autocommit=False)
        with c_err.cursor() as cur_err:
            with self.assertRaises(psycopg.Error):
                cur_err.execute("SELECT 1 / 0")
            self.assertEqual(c_err.info.transaction_status, TransactionStatus.INERROR)
            for bad_ont in (None, "ont\x00bad", "ont\ud800bad"):
                with self.assertRaises(RuntimeError):
                    routing_edge_types(cur_err, bad_ont)
        c_err.rollback()

        # 4. Terminated backend propagates OperationalError unmasked (not ValueError):
        #    (a) autocommit=True (IDLE -> conn.transaction() path)
        c_kill = self._app_conn(tenant_id=T1, autocommit=True)
        with c_kill.cursor() as cur_kill:
            cur_kill.execute("SELECT pg_backend_pid()")
            victim_pid = cur_kill.fetchone()[0]
            with self.su.cursor() as scur:
                scur.execute("SELECT pg_terminate_backend(%s)", (victim_pid,))
            with self.assertRaises(psycopg.OperationalError):
                resolve(
                    cur_kill,
                    tenant_id=T1,
                    issue_class=CLASS,
                    entities=[self.ASSET_MAIN],
                    urgency="critical",
                    calendar_window="business_hours",
                    now=NOW,
                )

        #    (b) caller-owned INTRANS (autocommit=False, SELECT 1 -> INTRANS):
        #        bypasses conn.transaction() BEGIN and executes
        #        SELECT spine.current_tenant() directly inside
        #        _assert_live_session_tenant(), proving unmasked
        #        psycopg.OperationalError propagation on live PG18 for both
        #        resolve() and _release_in_force().
        for entry in ("resolve", "_release_in_force"):
            with self.subTest(intrans_terminated=entry):
                c_kill_tx = self._app_conn(tenant_id=T1, autocommit=False)
                with c_kill_tx.cursor() as cur_kill_tx:
                    cur_kill_tx.execute("SELECT 1, pg_backend_pid()")
                    _, victim_tx_pid = cur_kill_tx.fetchone()
                    self.assertEqual(
                        c_kill_tx.info.transaction_status,
                        TransactionStatus.INTRANS,
                    )
                    with self.su.cursor() as scur:
                        scur.execute(
                            "SELECT pg_terminate_backend(%s)", (victim_tx_pid,)
                        )
                    with self.assertRaises(psycopg.OperationalError):
                        if entry == "resolve":
                            resolve(
                                cur_kill_tx,
                                tenant_id=T1,
                                issue_class=CLASS,
                                entities=[self.ASSET_MAIN],
                                urgency="critical",
                                calendar_window="business_hours",
                                now=NOW,
                            )
                        else:
                            _release_in_force(cur_kill_tx, T1)

    def test_pg18_3594_intrans_rc_concurrent_backup_insert_not_observed_mid_resolve(
        self,
    ):
        real_rota = resolve_mod._rota
        inserted = {"done": False}

        def _insert_backup_after_walk(cur, release_id, seat):
            res = real_rota(cur, release_id, seat)
            if seat == self.SEAT_RC_PRI and not inserted["done"]:
                with self.su.cursor() as scur:
                    scur.execute(
                        "SELECT set_config('app.tenant_id', %s, false)", (T1,)
                    )
                    self._edge(
                        scur,
                        "backup_to",
                        self.SEAT_RC_PRI,
                        self.SEAT_RC_NEW_BACKUP,
                    )
                inserted["done"] = True
            return res

        c_rc = self._app_conn(tenant_id=T1, autocommit=False)
        with c_rc.cursor() as cur:
            cur.execute("SELECT 1")
            with mock.patch.object(resolve_mod, "_rota", _insert_backup_after_walk):
                got = resolve(
                    cur,
                    tenant_id=T1,
                    issue_class=CLASS,
                    entities=[self.ASSET_RC_BACKUP],
                    urgency="critical",
                    calendar_window="business_hours",
                    now=NOW,
                )
        c_rc.commit()
        self.assertTrue(inserted["done"])
        self.assertIsInstance(got, Assignment)
        self.assertEqual(got.owner_ref, self.SEAT_RC_PRI)
        # Must match _answering_in_window()'s walked snapshot (no backup edge yet!)
        self.assertEqual(got.backups, ())

        # Two-sided proof: a fresh resolve() now sees the committed backup_to edge
        c_after = self._app_conn(tenant_id=T1, autocommit=False)
        with c_after.cursor() as cur:
            after = resolve(
                cur,
                tenant_id=T1,
                issue_class=CLASS,
                entities=[self.ASSET_RC_BACKUP],
                urgency="critical",
                calendar_window="business_hours",
                now=NOW,
            )
        self.assertIsInstance(after, Assignment)
        self.assertEqual(after.backups, (self.SEAT_RC_NEW_BACKUP,))
        self.assertEqual(c_after.info.transaction_status, TransactionStatus.IDLE)

    def test_pg18_3595_hostile_tenant_forged_uuid_nul_surrogate_tz_and_year_0001(self):
        # 1. HostileRepr / HostileStr / HostileReprStr / forged UUID / raw secret
        bad_tenants = (
            ("hostile_repr", _HostileRepr(), "hostile-repr-pg-3595"),
            ("hostile_str", _HostileStr(), "hostile-str-pg-3595"),
            ("hostile_repr_str", _HostileReprStr(), "hostile-"),
            ("raw_secret", "secret-pg-tenant-3595", "secret-pg-tenant-3595"),
            ("forged_uninit", _forged_uuid(None, set_int=False), None),
            ("forged_neg", _forged_uuid(-1), None),
            ("forged_ovf", _forged_uuid(1 << 128), None),
            ("forged_bool", _forged_uuid(True), None),
        )
        for sess_tid in (T1, T2, None):
            c = self._app_conn(tenant_id=sess_tid, autocommit=False)
            for label, bad_tid, secret in bad_tenants:
                with self.subTest(sess=sess_tid, tid=label):
                    with c.cursor() as cur:
                        with self.assertRaises(ValueError) as caught:
                            resolve(
                                cur,
                                tenant_id=bad_tid,
                                issue_class=CLASS,
                                entities=[self.ASSET_MAIN],
                                urgency="critical",
                                calendar_window="business_hours",
                                now=NOW,
                            )
                    if secret is not None:
                        self.assertNotIn(secret, str(caught.exception))
                    self.assertEqual(
                        c.info.transaction_status, TransactionStatus.IDLE
                    )

        # 2. NUL and lone surrogates refused before SQL across all 5 str inputs
        c_ok = self._app_conn(tenant_id=T1, autocommit=False)
        for bad in ("a\x00b", "a\ud800b"):
            with self.subTest(poison=repr(bad)):
                with c_ok.cursor() as cur:
                    for kw in (
                        dict(entities=[self.ASSET_MAIN, bad]),
                        dict(issue_class=bad),
                        dict(urgency=bad),
                        dict(calendar_window=bad),
                    ):
                        call_kw = dict(
                            tenant_id=T1,
                            issue_class=CLASS,
                            entities=[self.ASSET_MAIN],
                            urgency="critical",
                            calendar_window="business_hours",
                            now=NOW,
                        )
                        call_kw.update(kw)
                        with self.assertRaises(ValueError):
                            resolve(cur, **call_kw)
                        self.assertEqual(
                            c_ok.info.transaction_status, TransactionStatus.IDLE
                        )
                    with self.assertRaises(ValueError):
                        routing_edge_types(cur, bad)
                    self.assertEqual(
                        c_ok.info.transaction_status, TransactionStatus.IDLE
                    )

        # 3. RuntimeError / AttributeError from custom tzinfo.utcoffset -> ValueError
        for exc in (RuntimeError("secret-pg-rt"), AttributeError("secret-pg-attr")):
            tz = _ExplodingTz(exc)
            with c_ok.cursor() as cur:
                with self.assertRaises(ValueError) as caught_tz:
                    resolve(
                        cur,
                        tenant_id=T1,
                        issue_class=CLASS,
                        entities=[self.ASSET_MAIN],
                        urgency="critical",
                        calendar_window="business_hours",
                        now=datetime(2026, 12, 16, 12, 0, 0, tzinfo=tz),
                    )
            self.assertEqual(tz.calls, 1)
            self.assertNotIn("secret-pg-", str(caught_tz.exception))
            self.assertEqual(c_ok.info.transaction_status, TransactionStatus.IDLE)

        # 4. Year-0001 +05:00 + 1440m -> 0001-01-02T01:00:00+05:00 (20:00Z)
        plus5 = timezone(timedelta(hours=5))
        with c_ok.cursor() as cur:
            got_y1 = resolve(
                cur,
                tenant_id=T1,
                issue_class=CLASS,
                entities=[self.ASSET_MAIN],
                urgency="routine",
                calendar_window="business_hours",
                now=datetime(1, 1, 1, 1, 0, 0, tzinfo=plus5),
            )
        self.assertIsInstance(got_y1, Assignment)
        self.assertEqual(
            got_y1.ack_deadline, datetime(1, 1, 2, 1, 0, 0, tzinfo=plus5)
        )
        self.assertEqual(
            got_y1.ack_deadline.astimezone(timezone.utc),
            datetime(1, 1, 1, 20, 0, 0, tzinfo=timezone.utc),
        )
        self.assertEqual(c_ok.info.transaction_status, TransactionStatus.IDLE)


if __name__ == "__main__":
    unittest.main()
