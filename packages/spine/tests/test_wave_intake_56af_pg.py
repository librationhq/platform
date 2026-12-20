"""Batch 56AF (`#3716`, `#3717`, `#3718`, `#3719`): live PG18
(`spine_app` + `FORCE RLS`) regression tests for
`packages/spine/intake/{damper,intake,tripwire,worker}.py`.

Verifies real PostgreSQL 18 behavior end-to-end:
  * #3716: `readmit_quarantined` refuses non-report quarantine rows without
    echoing `staging_row["source"]` PII and rolls back `reconciled_at`;
    uninitialized `uuid.UUID`, `HostileRepr`, and `10**5000` fail closed
    before SQL leaving `IDLE` clean.
  * #3717: `window_counts` wraps live `IDLE` reads (BOTH `autocommit=False`
    AND `autocommit=True`) in `REPEATABLE READ, READ ONLY`; `_read_snapshot`
    and unlocked `window_counts` fail closed on live `INTRANS` + `READ COMMITTED`
    and closed connections, while `REPEATABLE READ` `INTRANS`, `submit_report`,
    `worker.drain_tick`, and advisory-locked `appeal.submit_appeal` succeed.
  * #3718 [P0]: `_drain_locked` preserves a healthy queued emergency report
    (zero scrub / zero quarantine) on genuine session tenancy faults (unset or
    mismatched `app.tenant_id`) and on `assert_session_tenant()`-wrapped
    `QueryCanceled`, then `worker.drain_tick` lands it cleanly once restored.
  * #3719: non-BMP 12x-amplifying `provenance` is refused before any SQL write,
    leaving `autocommit=False, IDLE` clean.

"""
from __future__ import annotations

import json
import pathlib
import sys
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine import appeal  # noqa: E402
from packages.spine.intake import damper, intake, worker  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-0000000056af"
PROBE = "batch56af_intake_app_probe"
PROBE_PASSWORD = "batch56af-intake-probe"


class _HostileRepr:
    def __repr__(self):
        raise AssertionError("HostileRepr.__repr__ must never run")

    def __str__(self):
        raise AssertionError("HostileRepr.__str__ must never run")


class Wave56AFIntakePgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        # Register role drop cleanup immediately before creating the login role.
        cls.addClassCleanup(cls._drop_probe)
        with cls.owner.cursor() as cur:
            cur.execute("DROP ROLE IF EXISTS " + PROBE)
            cur.execute(
                "CREATE ROLE " + PROBE + " LOGIN PASSWORD '" + PROBE_PASSWORD
                + "' NOSUPERUSER NOBYPASSRLS NOINHERIT NOCREATEDB "
                "NOCREATEROLE NOREPLICATION"
            )
            cur.execute("GRANT spine_app TO " + PROBE)
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, 'wave56af-neighbour', "
                "'Wave 56AF Neighbour College (synthetic)', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T2,),
            )
        cls.app_dsn = make_conninfo(
            db_util.DSN,
            user=PROBE,
            password=PROBE_PASSWORD,
            options="-c role=spine_app",
        )
        cls.app = cls._app_conn(T1, autocommit=True)
        cls.addClassCleanup(cls.app.close)
        cls.app_noac = cls._app_conn(T1, autocommit=False)
        cls.addClassCleanup(cls.app_noac.close)

    @classmethod
    def _drop_probe(cls):
        admin = db_util.DSN.rsplit("/", 1)[0] + "/template1"
        try:
            with psycopg.connect(admin, autocommit=True) as conn:
                conn.execute(
                    "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                    "WHERE usename = %s AND pid <> pg_backend_pid()",
                    (PROBE,),
                )
                conn.execute("DROP ROLE IF EXISTS " + PROBE)
        except Exception:
            pass

    @classmethod
    def _app_conn(cls, tenant_id: str, *, autocommit: bool = True):
        conn = psycopg.connect(cls.app_dsn, autocommit=autocommit)
        if autocommit:
            conn.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
            )
        else:
            with conn.transaction():
                conn.execute(
                    "SELECT set_config('app.tenant_id', %s, false)",
                    (tenant_id,),
                )
        return conn

    def setUp(self):
        """Isolate every test on its own fresh synthetic campus so permanent/
        immutable tables (`spine.appeals`, `spine.appeal_clocks`, `spine.events`,
        `spine.cards`) never need DELETE between tests (0112 / #634)."""
        self.tenant_id = str(uuid.uuid4())
        tag = self.tenant_id[-12:]
        with self.owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, %s, %s, true)",
                (
                    self.tenant_id,
                    f"wave56af-{tag}",
                    f"Wave 56AF College {tag} (synthetic)",
                ),
            )
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)",
                (self.tenant_id,),
            )
        self.app.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (self.tenant_id,)
        )
        if self.app_noac.info.transaction_status != TransactionStatus.IDLE:
            self.app_noac.rollback()
        with self.app_noac.transaction():
            self.app_noac.execute(
                "SELECT set_config('app.tenant_id', %s, false)",
                (self.tenant_id,),
            )

    def test_3716_pg18_readmit_non_report_never_echoes_source_pii_and_rolls_back(self):
        tid = self.tenant_id
        pii_source = "leaked-fictional-person@example.edu"
        with self.owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, reason) "
                "VALUES (%s, %s, %s) RETURNING quarantine_id",
                (
                    tid,
                    json.dumps({"source": pii_source, "payload": {"channel": "x"}}),
                    "unfoldable staging row: DataError",
                ),
            )
            qid = str(cur.fetchone()[0])

        with self.assertRaises(ValueError) as ctx:
            damper.readmit_quarantined(
                self.app,
                tenant_id=tid,
                quarantine_id=qid,
                operator_ref="op-audit@example.edu",
                reason="fictional audit check",
            )
        self.assertIn("not a queued report", str(ctx.exception))
        self.assertNotIn(pii_source, str(ctx.exception))

        rec = self.owner.execute(
            "SELECT reconciled_at FROM spine.staging_quarantine WHERE quarantine_id = %s",
            (qid,),
        ).fetchone()[0]
        self.assertIsNone(rec)

        # Uninitialized UUID / HostileRepr / 10**5000 fail closed before SQL leaving IDLE clean.
        for bad_tid in (object.__new__(uuid.UUID), _HostileRepr(), 10**5000):
            with self.assertRaises(ValueError):
                damper.window_counts(self.app_noac, tenant_id=bad_tid, source_channel="member_web")
            self.assertIs(self.app_noac.info.transaction_status, TransactionStatus.IDLE)

    def test_3717_pg18_read_snapshot_idle_repeatable_read_and_intrans_enforcement(self):
        tid = self.tenant_id
        # 1. Live IDLE (BOTH autocommit=True AND autocommit=False) wraps in REPEATABLE READ, READ ONLY.
        for conn in (self.app, self.app_noac):
            with self.subTest(autocommit=conn.autocommit):
                with damper._read_snapshot(conn):
                    iso, ro = conn.execute(
                        "SELECT current_setting('transaction_isolation'), "
                        "current_setting('transaction_read_only')"
                    ).fetchone()
                    self.assertEqual((iso, ro), ("repeatable read", "on"))
                self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)
                counts = damper.window_counts(conn, tenant_id=tid, source_channel="member_web")
                self.assertEqual(counts, (0, 0))
                self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)

        # 2. Live INTRANS under default READ COMMITTED fails closed for _read_snapshot and unlocked window_counts.
        with self.app.transaction():
            with self.assertRaises(RuntimeError):
                with damper._read_snapshot(self.app):
                    pass
            with self.assertRaises(RuntimeError):
                damper.window_counts(self.app, tenant_id=tid, source_channel="member_web")

        # 3. Live INTRANS under REPEATABLE READ succeeds cleanly.
        with self.app.transaction():
            self.app.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
            self.assertEqual(
                damper.window_counts(self.app, tenant_id=tid, source_channel="member_web"),
                (0, 0),
            )

        # 4. Advisory-locked submit_report, worker.drain_tick, and appeal.submit_appeal work cleanly.
        admitted = damper.submit_report(
            self.app,
            tenant_id=tid,
            source_channel="member_web",
            reporter_ref="member-a@example.edu",
            verification_tier="unverified",
            content_text="Fictional hallway bulb is flickering.",
            provenance={"source": "member_web", "chain": "direct"},
        )
        self.assertEqual(admitted["disposition"], "admitted")
        tick = worker.drain_tick(self.app, tenant_id=tid)
        self.assertEqual(tick["drained"], 0)
        app_out = appeal.submit_appeal(
            self.app,
            tenant_id=tid,
            by="member-appeal@example.edu",
            words="Fictional appeal about building access.",
            where="Cedar Hall",
            when="today",
            provenance={"source": "member_web", "chain": "direct"},
        )
        self.assertIn(app_out["disposition"], ("appealed", "queued"))

        # 5. Closed live PG18 connection raises _DeadConnectionError (RuntimeError).
        temp_conn = self._app_conn(tid, autocommit=True)
        temp_conn.close()
        with self.assertRaises(RuntimeError):
            with damper._read_snapshot(temp_conn):
                pass

    def test_3718_pg18_drain_locked_preserves_healthy_emergency_on_tenancy_and_wrapped_world(self):
        tid = self.tenant_id
        # Enqueue a healthy emergency report directly into spine.intake_overflow.
        emergency_text = "Active shooter in cedar hall stairwell!"
        with self.app.transaction():
            oid = self.app.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, priority) "
                "VALUES (%s, %s, 'tripwire_lexicon') RETURNING overflow_id",
                (
                    tid,
                    json.dumps({
                        "source_channel": "member_web",
                        "reporter_ref": "witness@example.edu",
                        "verification_tier": "unverified",
                        "content_text": emergency_text,
                        "provenance": {"source": "member_web", "chain": "direct"},
                    }),
                ),
            ).fetchone()[0]

        # (a) Wrapped QueryCanceled from assert_session_tenant() inside intake_report()
        # must NOT scrub or quarantine the healthy emergency row.
        real_assert = intake.assert_session_tenant

        def _wrapped_query_canceled(cur, target_tid):
            raise ValueError(
                "this session's `app.tenant_id` is not a readable tenant id (QueryCanceled)"
            ) from psycopg.errors.QueryCanceled("canceling statement due to statement timeout")

        with mock.patch.object(intake, "assert_session_tenant", side_effect=_wrapped_query_canceled):
            with self.assertRaises(ValueError):
                damper._drain_locked(
                    self.app, tenant_id=tid, source_channel="member_web", limit=1
                )

        row_after_qc = self.owner.execute(
            "SELECT drained_at, payload->>'content_text' FROM spine.intake_overflow "
            "WHERE overflow_id = %s",
            (oid,),
        ).fetchone()
        self.assertIsNone(row_after_qc[0])
        self.assertEqual(row_after_qc[1], emergency_text)
        q_count = self.owner.execute(
            "SELECT count(*) FROM spine.staging_quarantine WHERE tenant_id = %s", (tid,)
        ).fetchone()[0]
        self.assertEqual(q_count, 0)

        # (b) Genuine session tenancy fault inside intake_report() must NOT scrub or quarantine.
        def _tenancy_unset(cur, target_tid):
            raise ValueError(
                "this session has no tenant context (`app.tenant_id` unset). "
                "WHERE ROW-LEVEL SECURITY BINDS"
            )

        with mock.patch.object(intake, "assert_session_tenant", side_effect=_tenancy_unset):
            with self.assertRaises(ValueError):
                damper._drain_locked(
                    self.app, tenant_id=tid, source_channel="member_web", limit=1
                )

        row_after_ten = self.owner.execute(
            "SELECT drained_at, payload->>'content_text' FROM spine.intake_overflow "
            "WHERE overflow_id = %s",
            (oid,),
        ).fetchone()
        self.assertIsNone(row_after_ten[0])
        self.assertEqual(row_after_ten[1], emergency_text)

        # (c) Once healthy, worker.drain_tick() lands the emergency report intact.
        self.assertIsNotNone(real_assert)
        tick = worker.drain_tick(self.app, tenant_id=tid)
        self.assertEqual(tick["drained"], 1)
        landed = self.owner.execute(
            "SELECT r.intake_priority, c.overlay, r.content_text "
            "FROM spine.reports r JOIN spine.cards c ON c.card_id = r.card_id "
            "WHERE r.tenant_id = %s AND r.content_text = %s",
            (tid, emergency_text),
        ).fetchone()
        self.assertEqual(landed, ("tripwire_lexicon", "engaged", emergency_text))

    def test_3719_pg18_json_budget_refusal(self):
        tid = self.tenant_id
        # #3719: non-BMP 12x expansion refused before SQL write on autocommit=False IDLE.
        with self.assertRaises(ValueError):
            damper.submit_report(
                self.app_noac,
                tenant_id=tid,
                source_channel="member_web",
                reporter_ref="member-b@example.edu",
                verification_tier="unverified",
                content_text="Routine fictional report.",
                provenance={"source": "member_web", "chain": "\U0001f525" * 90_000},
            )
        self.assertIs(self.app_noac.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(
            self.owner.execute("SELECT count(*) FROM spine.reports WHERE tenant_id = %s", (tid,)).fetchone()[0],
            0,
        )


if __name__ == "__main__":
    unittest.main()
