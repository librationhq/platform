"""Live PG18 concurrency & FORCE RLS witness for issue #2357.

Uses ``db_util.start_db()`` and the non-superuser ``spine_app`` role under
``FORCE ROW LEVEL SECURITY`` to prove:
1. A real concurrent promotion to ``shield_level = 'elevated'`` holding a card
   lock (``FOR NO KEY UPDATE``) serializes against ``draft_work_order``'s
   ``spine.cards FOR SHARE`` lock inside ``worker._draft_work_orders()``:
   - The worker withholds cleanly (``drafted=0``, ``elevated_withheld=1``,
     ``failures=[]``), inserts zero ``spine.work_orders`` rows, stages zero
     ``workorder.*`` seals, and makes zero port calls.
2. Under the same concurrent promotion race with ``refuse_elevated=False``
   (explicit human draft), ``draft_work_order`` blocks until promotion commits,
   composes the packet under ``FOR SHARE``, pushes ONLY minimal W6-2/W7-2
   metadata (``elevated=True``, ``received_at/report_count/graph_release=None``,
   ``unresolved_count<=1``), and seals ``elevated_minimal: true``.
3. Non-elevated cards still draft normally under ``spine_app`` + ``FORCE RLS``
   (``drafted=1``, ``elevated_withheld=0``, ``state='linked'``,
   ``elevated_minimal: false``).
4. Unset or mismatched ``app.tenant_id`` under ``spine_app`` raises
   ``ValueError`` loudly from ``draft_work_order`` without drafting.

All fixtures use fictional data only (``@example.edu``, ``555-01xx``, fixed UTC
timestamps).
"""
from __future__ import annotations

import pathlib
import sys
import threading
import unittest
from datetime import datetime, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine.route.apply import route_card  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.worker import _draft_work_orders  # noqa: E402
from packages.spine.workorder.contract import Created, Refused  # noqa: E402
from packages.spine.workorder.store import OwnStore, draft_work_order  # noqa: E402


T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000000002"
NOW = datetime(2026, 8, 4, 4, 0, tzinfo=timezone.utc)


def _app_conn(tenant_id: str | None = T1):
    """Open an autocommit connection running as non-superuser ``spine_app``."""
    dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
    conn = psycopg.connect(dsn, autocommit=True)
    if tenant_id is not None:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
    return conn


class WorkOrderElevatedToctouPgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.su_conn.close()
        db_util.stop_db()

    def _seed_routed_plain_card(self, *, unknown_entities: list[str] | None = None) -> str:
        """Create an active, routed, non-elevated card via ``route_card``."""
        conn = _app_conn(T1)
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.cards (tenant_id, base) "
                    "VALUES (%s, 'triaged') RETURNING card_id",
                    (T1,),
                )
                card_id = str(cur.fetchone()[0])
                cur.execute(
                    "INSERT INTO spine.reports (tenant_id, card_id, "
                    "source_channel, reporter_ref, verification_tier, "
                    "shield_level, content_text, provenance, intake_priority, "
                    "received_at) "
                    "VALUES (%s, %s, 'member_web', 'alex.taylor@example.edu', "
                    "'unverified', 'default', 'west door latch stuck 555-0141', "
                    "'{}', 'normal', %s)",
                    (T1, card_id, NOW),
                )
            entities = ["asset-opener-aspen-w"] + list(unknown_entities or [])
            route_card(
                conn,
                tenant_id=T1,
                card_id=card_id,
                issue_class="access.entrance",
                entities=entities,
                urgency="urgent",
                calendar_window="business_hours",
                now=NOW,
            )
            return card_id
        finally:
            conn.close()

    def _wait_until_session_waits_on_lock(self, worker_pid: int, timeout_s: float = 5.0) -> bool:
        """Poll ``pg_stat_activity`` until ``worker_pid`` is waiting on a row lock."""
        deadline = threading.Event()
        waited = 0.0
        step = 0.02
        while waited < timeout_s:
            with self.su_conn.cursor() as cur:
                cur.execute(
                    "SELECT wait_event_type, wait_event, state "
                    "FROM pg_stat_activity WHERE pid = %s",
                    (worker_pid,),
                )
                row = cur.fetchone()
            if row and row[0] == "Lock" and row[2] == "active":
                return True
            deadline.wait(step)
            waited += step
        return False

    def test_concurrent_elevated_promotion_under_worker_is_withheld_cleanly(self):
        """Real PG18 concurrent race under ``spine_app`` + ``FORCE RLS``:
        Connection B locks ``spine.cards FOR NO KEY UPDATE`` and promotes the
        report to ``shield_level = 'elevated'``; Connection A runs
        ``_draft_work_orders()`` concurrently, blocks on ``spine.cards FOR SHARE``
        until B commits, sees ``elevated = True``, and withholds cleanly.
        """
        card_id = self._seed_routed_plain_card()
        promoter_locked = threading.Event()
        worker_done = threading.Event()
        worker_pid_box: list[int] = []
        worker_result: dict = {}
        worker_error: list[BaseException] = []

        promoter_conn = _app_conn(T1)
        worker_conn = _app_conn(T1)
        try:
            with worker_conn.cursor() as cur:
                cur.execute("SELECT pg_backend_pid()")
                worker_pid_box.append(int(cur.fetchone()[0]))

            def run_worker():
                try:
                    promoter_locked.wait(timeout=5.0)
                    worker_result.update(_draft_work_orders(worker_conn, tenant_id=T1))
                except BaseException as exc:  # pragma: no cover - surfaced on main thread
                    worker_error.append(exc)
                finally:
                    worker_done.set()

            t = threading.Thread(target=run_worker, daemon=True)
            t.start()

            # Connection B holds FOR NO KEY UPDATE on spine.cards and inserts an
            # elevated sibling report (uncommitted while worker starts).
            with promoter_conn.transaction():
                with promoter_conn.cursor() as cur:
                    cur.execute(
                        "SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s FOR NO KEY UPDATE",
                        (T1, card_id),
                    )
                    self.assertIsNotNone(cur.fetchone())
                    cur.execute(
                        "INSERT INTO spine.reports (tenant_id, card_id, "
                        "source_channel, reporter_ref, verification_tier, "
                        "shield_level, content_text, provenance, intake_priority, "
                        "received_at) "
                        "VALUES (%s, %s, 'member_web', 'sam.morgan@example.edu', "
                        "'unverified', 'elevated', 'supervisor 555-0188 involved', "
                        "'{}', 'tripwire_lexicon', %s)",
                        (T1, card_id, NOW),
                    )
                promoter_locked.set()
                # Wait until the worker thread is genuinely blocked on FOR SHARE
                # (proves lock serialization, not timing luck).
                blocked = self._wait_until_session_waits_on_lock(worker_pid_box[0])
                self.assertTrue(
                    blocked,
                    "worker did not block on spine.cards FOR SHARE while "
                    "concurrent elevated promotion held the card lock",
                )
                # Leaving the transaction commits the elevated promotion and
                # releases FOR NO KEY UPDATE so the worker's FOR SHARE unblocks.

            t.join(timeout=10.0)
            self.assertTrue(worker_done.is_set(), "worker thread did not finish")
            if worker_error:
                raise worker_error[0]

            self.assertEqual(worker_result["drafted"], 0, worker_result)
            self.assertGreaterEqual(worker_result["elevated_withheld"], 1, worker_result)
            self.assertEqual(worker_result["in_flight"], 0, worker_result)
            self.assertEqual(worker_result["failures"], [], worker_result)

            # Zero rows in spine.work_orders and zero workorder.* seals for this card.
            with promoter_conn.cursor() as cur:
                cur.execute(
                    "SELECT count(*) FROM spine.work_orders "
                    "WHERE tenant_id = %s AND card_id = %s",
                    (T1, card_id),
                )
                self.assertEqual(cur.fetchone()[0], 0)
                cur.execute(
                    "SELECT count(*) FROM spine.event_staging "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "AND literal LIKE 'workorder.%%'",
                    (T1, card_id),
                )
                self.assertEqual(cur.fetchone()[0], 0)

            # Direct draft_work_order(..., refuse_elevated=True) also returns typed refusal.
            direct = draft_work_order(
                promoter_conn,
                tenant_id=T1,
                card_id=card_id,
                port=OwnStore(promoter_conn, T1),
                refuse_elevated=True,
            )
            self.assertEqual(direct, Refused(cause="elevated_withheld"))
        finally:
            promoter_conn.close()
            worker_conn.close()

    def test_concurrent_elevated_promotion_under_human_draft_emits_minimal_metadata(self):
        """With refuse_elevated=False (explicit human draft), concurrent
        promotion still serializes via FOR SHARE so compose_packet sees the
        committed elevated state and emits minimal W6-2/W7-2 metadata.
        """
        card_id = self._seed_routed_plain_card(
            unknown_entities=["unknown-token-a", "unknown-token-b", "unknown-token-c"]
        )
        promoter_locked = threading.Event()
        draft_done = threading.Event()
        drafter_pid_box: list[int] = []
        captured_requests: list = []
        draft_out: list = []
        draft_error: list[BaseException] = []

        class _SpyPort:
            def __init__(self, inner):
                self._inner = inner

            def create(self, request):
                captured_requests.append(request)
                return self._inner.create(request)

        promoter_conn = _app_conn(T1)
        drafter_conn = _app_conn(T1)
        try:
            with drafter_conn.cursor() as cur:
                cur.execute("SELECT pg_backend_pid()")
                drafter_pid_box.append(int(cur.fetchone()[0]))

            def run_draft():
                try:
                    promoter_locked.wait(timeout=5.0)
                    out = draft_work_order(
                        drafter_conn,
                        tenant_id=T1,
                        card_id=card_id,
                        port=_SpyPort(OwnStore(drafter_conn, T1)),
                        refuse_elevated=False,
                    )
                    draft_out.append(out)
                except BaseException as exc:  # pragma: no cover - surfaced on main thread
                    draft_error.append(exc)
                finally:
                    draft_done.set()

            t = threading.Thread(target=run_draft, daemon=True)
            t.start()

            with promoter_conn.transaction():
                with promoter_conn.cursor() as cur:
                    cur.execute(
                        "SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s FOR NO KEY UPDATE",
                        (T1, card_id),
                    )
                    cur.execute(
                        "INSERT INTO spine.reports (tenant_id, card_id, "
                        "source_channel, reporter_ref, verification_tier, "
                        "shield_level, content_text, provenance, intake_priority, "
                        "received_at) "
                        "VALUES (%s, %s, 'member_web', 'casey.reed@example.edu', "
                        "'unverified', 'elevated', 'escalated report 555-0192', "
                        "'{}', 'tripwire_lexicon', %s)",
                        (T1, card_id, NOW),
                    )
                promoter_locked.set()
                blocked = self._wait_until_session_waits_on_lock(drafter_pid_box[0])
                self.assertTrue(
                    blocked,
                    "human draft did not block on spine.cards FOR SHARE while "
                    "concurrent elevated promotion held the card lock",
                )

            t.join(timeout=10.0)
            self.assertTrue(draft_done.is_set(), "draft thread did not finish")
            if draft_error:
                raise draft_error[0]

            self.assertEqual(len(draft_out), 1)
            wo_id, outcome = draft_out[0]
            self.assertIsInstance(outcome, Created)
            self.assertEqual(len(captured_requests), 1)

            pkt = captured_requests[0].packet
            self.assertTrue(pkt.elevated)
            self.assertIsNone(pkt.received_at)
            self.assertIsNone(pkt.report_count)
            self.assertIsNone(pkt.graph_release)
            self.assertEqual(pkt.unresolved_count, 1)

            with promoter_conn.cursor() as cur:
                cur.execute(
                    "SELECT payload FROM spine.event_staging "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "AND literal = 'workorder.drafted'",
                    (T1, card_id),
                )
                payload = cur.fetchone()[0]
            self.assertIs(payload["elevated_minimal"], True)
            self.assertEqual(payload["wo_id"], wo_id)
        finally:
            promoter_conn.close()
            drafter_conn.close()

    def test_non_elevated_card_drafts_normally_under_spine_app_force_rls(self):
        """Non-elevated cards still draft normally through _draft_work_orders
        and draft_work_order(..., refuse_elevated=True) under spine_app.
        """
        card_id = self._seed_routed_plain_card()
        conn = _app_conn(T1)
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT current_user")
                self.assertEqual(cur.fetchone()[0], "spine_app")

            report = _draft_work_orders(conn, tenant_id=T1)
            self.assertGreaterEqual(report["drafted"], 1, report)
            self.assertEqual(report["failures"], [], report)

            with conn.cursor() as cur:
                cur.execute(
                    "SELECT state FROM spine.work_orders "
                    "WHERE tenant_id = %s AND card_id = %s",
                    (T1, card_id),
                )
                self.assertEqual(cur.fetchall(), [("linked",)])
                cur.execute(
                    "SELECT payload->>'elevated_minimal' FROM spine.event_staging "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "AND literal = 'workorder.drafted'",
                    (T1, card_id),
                )
                self.assertEqual(cur.fetchone()[0], "false")
        finally:
            conn.close()

    def test_draft_work_order_enforces_assert_session_tenant_under_spine_app(self):
        """Under spine_app + FORCE RLS, unset or mismatched app.tenant_id raises
        ValueError loudly instead of silently reading bool_or=None as non-elevated.
        """
        card_id = self._seed_routed_plain_card()
        # Draft legitimately first so this test never leaves an undrafted plain
        # card in T1 for any sibling test regardless of test execution order.
        seed_conn = _app_conn(T1)
        try:
            draft_work_order(
                seed_conn,
                tenant_id=T1,
                card_id=card_id,
                port=OwnStore(seed_conn, T1),
                refuse_elevated=True,
            )
        finally:
            seed_conn.close()

        for session_tenant in (None, T2):
            with self.subTest(session_tenant=session_tenant):
                conn = _app_conn(session_tenant)
                try:
                    with self.assertRaises(ValueError):
                        draft_work_order(
                            conn,
                            tenant_id=T1,
                            card_id=card_id,
                            port=OwnStore(conn, T1),
                            refuse_elevated=True,
                        )
                finally:
                    conn.close()


if __name__ == "__main__":
    unittest.main()
