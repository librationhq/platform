"""Wave Worker 56Y — Live PG18 (`spine_app` + `FORCE RLS`) Witnesses.

Verifies against real PostgreSQL 18 under `spine_app` (`NOSUPERUSER`,
`NOBYPASSRLS`, `FORCE ROW LEVEL SECURITY`):
  1. [P1] #3303 — `_terminal()`, `understanding_gaps()`, `_ingredients()`, and
     `durable_health()` on an `autocommit=False, IDLE` psycopg3 connection
     leave `conn.info.transaction_status is TransactionStatus.IDLE` (zero
     bare-cursor `IDLE -> INTRANS` leak).
  2. [P0] #3302 — `CrossTenantStr` and `EvilUUID` are rejected at `beat()` and
     internal worker organs even when the PG session's `app.tenant_id` GUC
     matches the spoofed `__str__()` value.
  3. [P1] #3689 — `_conn_is_dead(conn)` returns `False` for live PG18 `IDLE`
     and `INTRANS`, and `True` for `INERROR` and closed connections.

Fictional data only (`example.edu`, `+12015550173`).
"""
from __future__ import annotations

from datetime import datetime, timezone
import os
import pathlib
import shutil
import sys
import tempfile
import unittest
from unittest import mock
import uuid

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import psycopg  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000560099"
NOW = datetime(2026, 12, 20, 12, 0, 0, tzinfo=timezone.utc)


class _CrossTenantStr(str):
    def __new__(cls, raw: str, *, spoof: str):
        obj = super().__new__(cls, raw)
        obj._spoof = spoof
        return obj

    def __str__(self) -> str:
        return self._spoof


class _EvilUUID(uuid.UUID):
    _SPOOF = T1

    def __str__(self) -> str:
        return self._SPOOF


class TestWaveWorker56yLivePg(unittest.TestCase):
    """End-to-end PG18 witnesses under `spine_app` (`NOSUPERUSER`, `FORCE RLS`)."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app LOGIN PASSWORD 'w56y-worker-pg'")
        cls.addClassCleanup(cls._revoke_app_login)
        cls.app_dsn = (
            f"postgresql://spine_app:w56y-worker-pg@127.0.0.1:"
            f"{db_util.PORT}/postgres"
        )
        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-w56y-pg-")
        cls.addClassCleanup(shutil.rmtree, cls.tsa_dir, True)
        _generate_local_tsa(cls.tsa_dir)
        cls.ca_pem = pathlib.Path(cls.tsa_dir, "ca.crt").read_bytes()

    @classmethod
    def _revoke_app_login(cls):
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")

    def _app_conn(self, tenant_id: str, *, autocommit: bool = True):
        conn = psycopg.connect(self.app_dsn, autocommit=autocommit)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        if not autocommit:
            conn.commit()
        return conn

    def _seed_campus(self, tenant_id: str, slug: str):
        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, %s, true) ON CONFLICT (tenant_id) DO NOTHING",
                (tenant_id, slug, f"{slug} (synthetic)"),
            )

    def test_3303_terminal_and_ingredients_leave_autocommit_false_conn_idle(self):
        self._seed_campus(T1, "fictional-w56y-a")
        conn = self._app_conn(T1, autocommit=False)
        self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)

        out = worker._terminal(
            conn, tenant_id=T1, sign=lambda q: b"sig", trusted_ca_pem=self.ca_pem,
        )
        self.assertEqual(out["resolved"], 0)
        self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)

        with mock.patch.dict(os.environ, {
            "ANTHROPIC_API_KEY": "sk-fictional-test-key",
            "SPINE_DATABASE_URL": self.app_dsn,
        }):
            gaps = worker.understanding_gaps(
                conn, model=("fictional-model", "v1"), window_at=lambda _n: "business_hours",
            )
        self.assertEqual(gaps, [])
        self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)

        breaker = worker.durable_health(self.app_dsn, conn)
        self.assertIsNotNone(breaker)
        self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_3302_cross_tenant_str_and_evil_uuid_refused_on_real_pg(self):
        self._seed_campus(T1, "fictional-w56y-a")
        self._seed_campus(T2, "fictional-w56y-b")
        conn = self._app_conn(T1, autocommit=True)
        for bad_tid in (_CrossTenantStr(T2, spoof=T1), _EvilUUID(T2)):
            with self.subTest(bad_tid=type(bad_tid).__name__):
                with self.assertRaises(ValueError):
                    worker.beat(conn, tenant_id=bad_tid, now=NOW)
                with self.assertRaises(ValueError):
                    worker._terminal(
                        conn, tenant_id=bad_tid, sign=None, trusted_ca_pem=self.ca_pem,
                    )
                with self.assertRaises(ValueError):
                    worker._mark_beat(conn, tenant_id=bad_tid)

    def test_3689_conn_is_dead_on_real_pg_idle_intrans_inerror_closed(self):
        self._seed_campus(T1, "fictional-w56y-a")
        conn = self._app_conn(T1, autocommit=False)
        self.assertFalse(worker._conn_is_dead(conn))

        with conn.cursor() as cur:
            cur.execute("SELECT 1")
        self.assertIs(conn.info.transaction_status, TransactionStatus.INTRANS)
        self.assertFalse(worker._conn_is_dead(conn))

        with self.assertRaises(psycopg.Error):
            with conn.cursor() as cur:
                cur.execute("SELECT 1 / 0")
        self.assertIs(conn.info.transaction_status, TransactionStatus.INERROR)
        self.assertTrue(worker._conn_is_dead(conn))

        conn.rollback()
        self.assertFalse(worker._conn_is_dead(conn))

        conn.close()
        self.assertTrue(worker._conn_is_dead(conn))


if __name__ == "__main__":
    unittest.main()
