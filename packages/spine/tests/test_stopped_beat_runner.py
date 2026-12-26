"""Drive the observer's ordinary loop with fictional in-process seams."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock, patch
from uuid import UUID, uuid5

import psycopg
from fastapi.testclient import TestClient

from packages.spine import page_delivery, paging
from packages.spine.api.app import app
from packages.spine.notify.provider import (
    SendAmbiguous, SendNotAttempted, SendRefused, opened)
from packages.spine.operations import beat_watch as observer
from packages.spine.operations.alert_port import (
    FictionalLocalPort, FictionalSmsSeam, Outcome)

DSN = "hostaddr=127.0.0.1 dbname=fictional"
FICTIONAL_TENANT = "00000000-0000-4000-8000-000000000001"


def reading(mark, now, monotonic):
    return dict(outcome="read", observed_tenant_id=FICTIONAL_TENANT, mark=f"2026-01-01T00:00:{mark:02}+00:00",
                db_time=f"2026-01-01T00:00:{now:02}+00:00",
                mono_start=monotonic, mono_end=monotonic)


class StoppedBeatRunner(unittest.TestCase):
    def config(self, folder):
        return observer.Config(
            observer_id="fictional-observer", tenant_id=FICTIONAL_TENANT,
            configured_generation="fictional-generation", enabled=True,
            expected_since="2026-01-01T00:00:00+00:00", mode="fictional_local",
            state_dir=folder, receiver_id="fictional-receiver",
            socket_path=str(Path(folder) / "receiver.sock"),
            policy=observer.Policy(
                policy_id="fictional-policy", poll_seconds=0.15, stale_seconds=2.5,
                corroboration_seconds=0.4, startup_grace_seconds=3, clock_tolerance_seconds=0.3,
                connect_timeout_seconds=1, statement_timeout_seconds=1, io_timeout_seconds=0.4,
                retry_seconds=0.2, max_attempts=4, alert_unavailable=True,
            ),
        )

    def test_console_alarm_read_requires_a_signed_in_operator(self):
        response = TestClient(app).get("/api/console/beat-alarm")
        self.assertEqual(response.status_code, 401)

    def test_independent_loop_pages_a_stopped_worker_and_runs_the_normal_delivery(self):
        with tempfile.TemporaryDirectory(prefix="alarm-", dir="/tmp") as folder:
            config = self.config(folder)
            observer.initialize(config)
            connection = MagicMock()
            connection.__enter__.return_value = connection
            connection.cursor.return_value.__enter__.return_value = connection.cursor.return_value
            connection.cursor.return_value.fetchone.return_value = (config.tenant_id,)
            samples = [reading(3, 3, 0), reading(3, 7, 4), reading(3, 8, 5)]
            with (patch.object(observer, "probe", side_effect=samples),
                  patch.object(observer.time, "sleep"),
                  patch.object(FictionalLocalPort, "submit", return_value=Outcome("refused", "temporary_refusal")),
                  patch.object(observer, "write_connection", create=True, return_value=connection),
                  patch.object(paging, "page_stopped_beat", create=True,
                               side_effect=[{"stopped_beat_pages": 1}, {"stopped_beat_pages": 0}]) as page,
                  patch.object(page_delivery, "beat", return_value={"frozen": "campus", "held": 1}) as deliver):
                observer.run(config, samples=len(samples), dsn=DSN)
            self.assertEqual(page.call_count, 2)
            self.assertEqual(
                {entry.kwargs["episode_id"] for entry in page.call_args_list},
                {page.call_args.kwargs["episode_id"]},
            )
            self.assertEqual(page.call_args.kwargs["tenant_id"], config.tenant_id)
            self.assertEqual(deliver.call_count, 2)
            self.assertIs(deliver.call_args_list[0].kwargs["wire"], deliver.call_args.kwargs["wire"])
            journal = observer.Journal(config, readonly=True)
            try:
                self.assertEqual([a["page"] for a in journal.export()["alarms"]], ["written", "exists"])
                self.assertTrue(all(a["delivery"]["frozen"] == "campus" for a in journal.export()["alarms"]))
            finally:
                journal.close()

    def test_observation_only_writes_no_mark_or_page(self):
        with tempfile.TemporaryDirectory(prefix="alarm-", dir="/tmp") as folder:
            config = replace(self.config(folder), mode="observation_only", receiver_id=None, socket_path=None)
            observer.initialize(config)
            with (patch.object(observer, "probe", return_value=reading(3, 7, 4)),
                  patch.object(FictionalLocalPort, "submit") as receive,
                  patch.object(observer, "write_connection", create=True) as write,
                  patch.object(page_delivery, "beat") as deliver):
                observer.run(config, samples=1, dsn=DSN)
            write.assert_not_called()
            deliver.assert_not_called()
            receive.assert_not_called()

    def test_B1_fictional_sms_seam_open_send_refuses_unreachable_before_intent_and_reuses_socket(self):
        with tempfile.TemporaryDirectory(prefix="alarm-", dir="/tmp") as folder:
            missing = str(Path(folder) / "no-listener.sock")
            seam = FictionalSmsSeam(FictionalLocalPort(missing, "fictional-receiver", 0.2))
            with self.assertRaises(SendNotAttempted):
                opened(seam, endpoint="+12025550101", body="fictional page", client_ref="ref-1")

            fake_sock = MagicMock()
            port = FictionalLocalPort(missing, "fictional-receiver", 0.2)
            seam = FictionalSmsSeam(port)
            with patch.object(port, "open", return_value=fake_sock) as open_sock, \
                 patch.object(port, "submit", return_value=Outcome("accepted", "accepted_at_fictional_boundary",
                                                                   {"receipt_id": "rcpt-1"})) as submit:
                # Opening connects without writing; closing unwritten closes socket and skips submit.
                with opened(seam, endpoint="+12025550101", body="fictional page", client_ref="ref-2"):
                    submit.assert_not_called()
                open_sock.assert_called_once()
                fake_sock.close.assert_called_once()

            fake_sock = MagicMock()
            with patch.object(port, "open", return_value=fake_sock), \
                 patch.object(port, "submit", return_value=Outcome("accepted", "accepted_at_fictional_boundary",
                                                                   {"receipt_id": "rcpt-2"})) as submit:
                with opened(seam, endpoint="+12025550101", body="fictional page", client_ref="ref-3") as handle:
                    self.assertEqual(handle.send(), "rcpt-2")
                self.assertIs(submit.call_args.kwargs["sock"], fake_sock)

            for outcome, exc_type in (
                (Outcome("refused", "temporary_refusal"), SendRefused),
                (Outcome("unknown", "local_boundary_unavailable_or_invalid"), SendAmbiguous),
            ):
                with patch.object(port, "open", return_value=MagicMock()), \
                     patch.object(port, "submit", return_value=outcome):
                    with opened(seam, endpoint="+12025550101", body="fictional page", client_ref="ref-4") as handle:
                        with self.assertRaises(exc_type):
                            handle.send()

    def test_B2_B5_and_break_11_observer_silent_arm_locks_no_key_update_checks_synthetic_and_pages_second_silence(self):
        run_id = "00000000-0000-4000-8000-0000a1a000b2"
        t_first_look = datetime(2026, 1, 1, 0, 0, 10, tzinfo=timezone.utc)
        t_first_sent = datetime(2026, 1, 1, 0, 0, 20, tzinfo=timezone.utc)
        t_second_look = datetime(2026, 1, 1, 0, 0, 30, tzinfo=timezone.utc)
        d_first = datetime(2026, 1, 1, 0, 0, 15, tzinfo=timezone.utc)
        d_second = datetime(2026, 1, 1, 0, 0, 45, tzinfo=timezone.utc)

        def drive(tenant_row, existing_page_row):
            sqls = []
            cur = MagicMock()
            cur.__enter__.return_value = cur

            def execute(sql, params=None):
                sqls.append((sql, params))
                if "spine.tenants" in sql:
                    cur.fetchone.return_value = tenant_row
                elif "spine.pages" in sql and "SELECT sent_at" in sql:
                    cur.fetchone.return_value = existing_page_row
                elif "spine.oncall_contacts" in sql:
                    cur.fetchone.return_value = ("fictional-oncall", "seam")
                elif "spine.send_policy" in sql:
                    cur.fetchone.return_value = ({"minutes": 15},)
                elif "current_setting" in sql:
                    cur.fetchone.return_value = (FICTIONAL_TENANT,)
                else:
                    cur.fetchall.return_value = []
                    cur.fetchone.return_value = None

            cur.execute.side_effect = execute
            conn = MagicMock()
            conn.cursor.return_value = cur
            conn.transaction.return_value.__enter__.return_value = None
            with patch.object(paging, "assert_session_tenant"), \
                 patch.object(paging, "anyone_can_read", return_value=True), \
                 patch.object(paging, "_page", return_value=1) as write_page, \
                 patch(
                     "packages.spine.harm_risk_paging.sweep_harm_risk_pages",
                     return_value={
                         "harm_risk_pages": 0,
                         "harm_risk_resolved": 0,
                         "harm_risk_unpaged": 0,
                         "harm_risk_suppressed": 0,
                         "harm_risk_roster_unconfigured": False,
                         "detector_errors": {},
                     },
                 ):
                out = paging.sweep_pages(conn, tenant_id=FICTIONAL_TENANT,
                                         window_at=lambda _m: "business_hours")
            return sqls, out, write_page

        # First silence: FOR NO KEY UPDATE + synthetic guard; pages under run_id.
        sqls, out, write_page = drive((run_id, t_first_look, d_first), None)
        tenant_sql = next(sql for sql, _ in sqls if "spine.tenants" in sql)
        self.assertIn("FOR NO KEY UPDATE", tenant_sql)
        self.assertNotIn("FOR UPDATE", tenant_sql)
        self.assertIn("AND synthetic", tenant_sql)
        self.assertEqual(out.get("observer_silent_pages"), 1)
        self.assertEqual(write_page.call_args.kwargs["subject_id"], run_id)

        # Repeated beat during first silence (sent_at > observer_looked_at): stays on run_id.
        _, _, write_page = drive((run_id, t_first_look, d_first), (t_first_sent,))
        self.assertEqual(write_page.call_args.kwargs["subject_id"], run_id)

        # Second silence after observer came back and looked (sent_at < observer_looked_at):
        # pages under uuid5(run_id, lapsed_deadline).
        _, out2, write_page = drive((run_id, t_second_look, d_second), (t_first_sent,))
        expected_second = str(uuid5(UUID(run_id), d_second.astimezone(timezone.utc).isoformat()))
        self.assertEqual(out2.get("observer_silent_pages"), 1)
        self.assertEqual(write_page.call_args.kwargs["subject_id"], expected_second)

        # Non-synthetic campus (query returns None): writes no observer_silent page.
        _, out_none, write_page = drive(None, None)
        self.assertNotIn("observer_silent_pages", out_none)
        write_page.assert_not_called()

    def test_B3_refused_mark_does_not_stop_alarm_page_or_delivery_pass(self):
        with tempfile.TemporaryDirectory(prefix="alarm-", dir="/tmp") as folder:
            config = self.config(folder)
            observer.initialize(config)
            journal = observer.Journal(config)
            try:
                run_id = "00000000-0000-4000-8000-0000a1a000b3"
                timing = dict(previous=None, unchanged_since=None, null_observed_seconds=0.0, ever_recorded=False)
                for sample in (reading(3, 3, 0), reading(3, 7, 4)):
                    timing = observer.record_observation(journal, config, run_id, sample, timing)

                conn = MagicMock()
                conn.__enter__.return_value = conn
                cur = conn.cursor.return_value.__enter__.return_value
                cur.execute.side_effect = psycopg.errors.QueryCanceled("canceling statement due to statement timeout")
                with patch.object(observer, "write_connection", return_value=conn), \
                     patch.object(observer, "assert_session_tenant"), \
                     patch.object(paging, "page_stopped_beat", return_value={"stopped_beat_pages": 1}) as page, \
                     patch.object(page_delivery, "beat", return_value={"sent": 1, "accepted": 1}) as deliver:
                    observer.alarm(journal, config, run_id, DSN, wire=object())

                page.assert_called_once()
                deliver.assert_called_once()
                [entry] = journal.export()["alarms"]
                self.assertEqual((entry["mark"], entry["failure"], entry["page"]),
                                 ("failed", "QueryCanceled", "written"))
                self.assertEqual(entry["delivery"]["accepted"], 1)

                # Non-fictional campus (UPDATE ... AND synthetic returns no row): skips page and delivery.
                conn2 = MagicMock()
                conn2.__enter__.return_value = conn2
                conn2.cursor.return_value.__enter__.return_value.fetchone.return_value = None
                with patch.object(observer, "write_connection", return_value=conn2), \
                     patch.object(observer, "assert_session_tenant"), \
                     patch.object(paging, "page_stopped_beat") as page2, \
                     patch.object(page_delivery, "beat") as deliver2:
                    observer.alarm(journal, config, run_id, DSN, wire=object())
                page2.assert_not_called()
                deliver2.assert_not_called()
                last = journal.export()["alarms"][-1]
                self.assertEqual((last["mark"], last["failure"], last["page"]),
                                 ("not_written", "fictional_campus_not_writable", "failed"))
            finally:
                journal.close()

    def test_B4_later_stop_in_open_episode_is_sealed_with_its_own_start(self):
        with tempfile.TemporaryDirectory(prefix="alarm-", dir="/tmp") as folder:
            config = self.config(folder)
            observer.initialize(config)
            journal = observer.Journal(config)
            try:
                run_id = "00000000-0000-4000-8000-0000a1a000b4"
                timing = dict(previous=None, unchanged_since=None, null_observed_seconds=0.0, ever_recorded=False)
                # Stop 1 at mark=:03 -> episode opens at :07.
                for sample in (reading(3, 3, 0), reading(3, 7, 4)):
                    timing = observer.record_observation(journal, config, run_id, sample, timing)
                ep = journal.export()["episodes"][0]
                subject_1, opened_1 = observer._stop_subject(journal.export(), ep)
                self.assertEqual((subject_1, opened_1), (ep["episode_id"], ep["opened_at"]))

                # New run after an observation gap: beat completed at :10, then stopped again by :15 and :16.
                timing2 = dict(previous=None, unchanged_since=None, null_observed_seconds=0.0, ever_recorded=True)
                for sample in (reading(10, 14, 14), reading(10, 15, 15)):
                    timing2 = observer.record_observation(journal, config, run_id, sample, timing2)
                view2 = journal.export()
                ep2 = view2["episodes"][0]
                subject_2, opened_2 = observer._stop_subject(view2, ep2)
                expected_subject_2 = str(uuid5(UUID(ep["episode_id"]), "2026-01-01T00:00:10+00:00"))
                self.assertEqual(subject_2, expected_subject_2)
                self.assertEqual(opened_2, "2026-01-01T00:00:15+00:00")
                self.assertGreater(datetime.fromisoformat(opened_2),
                                   datetime.fromisoformat("2026-01-01T00:00:10+00:00"))

                # A subsequent poll during Stop 2 keeps Stop 2's own start (:15), not :16.
                observer.record_observation(journal, config, run_id, reading(10, 16, 16), timing2)
                view3 = journal.export()
                self.assertEqual(observer._stop_subject(view3, view3["episodes"][0]),
                                 (expected_subject_2, "2026-01-01T00:00:15+00:00"))
            finally:
                journal.close()

    def test_break_12_page_stopped_beat_enforces_synthetic_campus(self):
        def drive(synthetic_row):
            sqls = []
            cur = MagicMock()
            cur.__enter__.return_value = cur

            def execute(sql, params=None):
                sqls.append(sql)
                if "spine.tenants" in sql:
                    cur.fetchone.return_value = synthetic_row
                elif "spine.send_policy" in sql:
                    cur.fetchone.return_value = ({"minutes": 15},)
                else:
                    cur.fetchone.return_value = None

            cur.execute.side_effect = execute
            conn = MagicMock()
            conn.cursor.return_value = cur
            with patch.object(paging, "assert_session_tenant"), \
                 patch.object(paging, "_page") as write_page:
                out = paging.page_stopped_beat(
                    conn, tenant_id=FICTIONAL_TENANT,
                    episode_id="00000000-0000-4000-8000-0000a1a000b5",
                    reason="no_completed_beat_recorded",
                    opened_at="2026-01-01T00:00:15+00:00")
            return sqls, out, write_page

        sqls, out, write_page = drive((False,))
        self.assertEqual(out, {"enclosure": "not_fictional"})
        write_page.assert_not_called()
        tenant_sql = next(sql for sql in sqls if "spine.tenants" in sql)
        self.assertIn("synthetic", tenant_sql)

        _, out_missing, write_page_missing = drive(None)
        self.assertEqual(out_missing, {"enclosure": "not_fictional"})
        write_page_missing.assert_not_called()

        _, out_unconf, write_page_unconf = drive((True,))
        self.assertEqual(out_unconf, {"unconfigured": "oncall_contact"})
        write_page_unconf.assert_not_called()

    def test_break_18_apply_harness_probe_inserts_appeal_unanswered(self):
        from db import apply_harness
        inserted_kinds = []
        expected_check = " ".join(
            f"'{k}'::text" for k in (
                "appeal_unanswered", "emergency_handoff", "escalation_task",
                "fold_quarantine", "harm_risk_model", "harm_risk_notify",
                "observer_silent", "record_request_flood",
                "record_request_unanswered", "restore_reach_high_need", "stopped_beat"
            )
        )
        expected_cols = ("observer_look_again_by:timestamp with time zone,"
                         "observer_looked_at:timestamp with time zone,"
                         "observer_run_id:uuid")

        def fake_psql(sql, **kwargs):
            if "INSERT INTO spine.pages" in sql and not kwargs.get("expect_fail"):
                for kind in ("stopped_beat", "observer_silent", "escalation_task",
                             "fold_quarantine", "restore_reach_high_need",
                             "appeal_unanswered", "record_request_unanswered",
                             "record_request_flood", "harm_risk_model",
                             "harm_risk_notify"):
                    if f"'{kind}'" in sql:
                        inserted_kinds.append(kind)
                return "1"
            if "pg_get_constraintdef" in sql:
                return expected_check
            if "information_schema.columns" in sql:
                return expected_cols
            return ""

        with patch.object(apply_harness, "psql", side_effect=fake_psql):
            apply_harness.probe_stopped_beat_pages()
        self.assertIn("appeal_unanswered", inserted_kinds)
        self.assertIn("harm_risk_model", inserted_kinds)
        self.assertIn("harm_risk_notify", inserted_kinds)
        self.assertEqual(len(inserted_kinds), 10)

    def test_read_beat_alarm_acknowledged_page_without_attempt_reports_no_delivery_attempt(self):
        """R3 P1 cure: an acknowledged stopped_beat page with 0 delivery attempts
        reports delivery='no_delivery_attempt' (never None) and never reads live
        roster/freeze fallback state."""
        from packages.spine.console import posture

        looked_at = datetime(2026, 11, 4, 0, 5, tzinfo=timezone.utc)
        sent_at = datetime(2026, 11, 4, 0, 1, tzinfo=timezone.utc)
        acked_at = datetime(2026, 11, 4, 0, 3, tzinfo=timezone.utc)
        page_id = "cccccccc-0000-4000-8000-000000000099"

        sqls = []
        cur = MagicMock()
        cur.__enter__.return_value = cur

        def execute(sql, params=None):
            sqls.append(sql)
            if "SELECT observer_looked_at" in sql:
                cur.fetchone.return_value = (looked_at,)
            elif "FROM spine.pages" in sql:
                cur.fetchone.return_value = (page_id, sent_at, "alex", acked_at)
            elif "FROM spine.page_delivery_attempts" in sql:
                cur.fetchone.return_value = None
            else:
                cur.fetchone.return_value = None

        cur.execute.side_effect = execute
        conn = MagicMock()
        conn.info = None
        conn.transaction.return_value.__enter__.return_value = None
        conn.cursor.return_value = cur

        with patch.object(posture, "assert_session_tenant"):
            alarm = posture.read_beat_alarm(conn, tenant_id=FICTIONAL_TENANT)

        self.assertEqual(alarm.page_id, page_id)
        self.assertEqual(alarm.delivery, "no_delivery_attempt")
        self.assertEqual(alarm.acknowledged_by, "alex")
        self.assertEqual(alarm.acknowledged_at, acked_at)
        self.assertIsNone(alarm.hold_scope)
        self.assertIsNone(alarm.seat_ref)
        self.assertEqual(len(sqls), 4, sqls)
        self.assertFalse(any("SELECT 1 FROM spine.oncall_roster" in s for s in sqls), sqls)
        self.assertFalse(any("sends_frozen" in s for s in sqls), sqls)
        validated = posture.BeatAlarm.model_validate(alarm.model_dump())
        self.assertEqual(validated.delivery, "no_delivery_attempt")

    def test_read_beat_alarm_autocommit_idle_uses_repeatable_read_snapshot(self):
        """R3 B1: autocommit=True IDLE callers (console_api._conn()) enter
        conn.transaction() + REPEATABLE READ, READ ONLY so concurrent delivery
        and freeze flips never tear BeatAlarm."""
        from types import SimpleNamespace
        from packages.spine.console import posture

        looked_at = datetime(2026, 11, 4, 0, 5, tzinfo=timezone.utc)
        sent_at = datetime(2026, 11, 4, 0, 1, tzinfo=timezone.utc)
        page_id = "cccccccc-0000-4000-8000-000000000099"
        world = {"attempt": None, "frozen_campus": False}
        snap = {}
        executed = []
        tx_entries = []

        class _Tx:
            def __enter__(self):
                tx_entries.append(1)
                return self

            def __exit__(self, *_exc):
                snap.clear()
                return False

        class _Cur:
            def __init__(self):
                self._row = None

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, sql, params=None):
                s = " ".join(str(sql).split())
                executed.append(s)
                if "REPEATABLE READ, READ ONLY" in s:
                    snap.update(world)
                    self._row = None
                    return
                view = snap if snap else world
                if "observer_looked_at" in s:
                    self._row = (looked_at,)
                elif "FROM spine.pages" in s:
                    self._row = (page_id, sent_at, None, None)
                elif "spine.page_delivery_attempts" in s:
                    self._row = view["attempt"]
                    # Mutate live world after attempts read; RR snapshot must hide it.
                    world["attempt"] = ("accepted", "r-okafor")
                    world["frozen_campus"] = True
                elif "spine.page_deliveries" in s:
                    self._row = None
                elif "spine.oncall_roster" in s and "spine.operators" in s:
                    self._row = (1,)
                elif "global_send_freeze" in s:
                    self._row = (False, view["frozen_campus"])

            def fetchone(self):
                return self._row

        conn = SimpleNamespace(
            closed=False,
            autocommit=True,
            info=SimpleNamespace(transaction_status=psycopg.pq.TransactionStatus.IDLE),
            transaction=lambda: _Tx(),
            cursor=lambda: _Cur(),
        )
        with patch.object(posture, "assert_session_tenant"):
            alarm = posture.read_beat_alarm(conn, tenant_id=FICTIONAL_TENANT)
        self.assertEqual(len(tx_entries), 1)
        self.assertIn("REPEATABLE READ, READ ONLY", executed[0])
        self.assertEqual(alarm.delivery, "not_yet_delivered")
        self.assertIsNone(alarm.hold_scope)

    def test_read_beat_alarm_intrans_uses_single_atomic_cte_and_b2_eligibility(self):
        """R3 B1+B2: INTRANS callers execute ONE atomic CTE without nesting a
        transaction; both IDLE and INTRANS report manual_required and
        #3159-ineligible roster seats honestly."""
        from types import SimpleNamespace
        from packages.spine.console import posture

        looked_at = datetime(2026, 11, 4, 0, 5, tzinfo=timezone.utc)
        sent_at = datetime(2026, 11, 4, 0, 1, tzinfo=timezone.utc)
        page_id = "cccccccc-0000-4000-8000-000000000099"

        cases = [
            # (attempt_state, seat, phase, eligible, fg, fc, expected_delivery, expected_scope)
            (None, None, "manual_required", False, False, False, "manual_required", None),
            (None, None, None, False, False, False, "no_seat_set", None),
            (None, None, None, True, False, True, "held_by_send_freeze", "campus"),
            (None, None, None, True, False, False, "not_yet_delivered", None),
            ("accepted", "r-okafor", None, True, False, False, "handed_to_wire", None),
        ]
        for st, seat, phase, elig, fg, fc, exp_deliv, exp_scope in cases:
            executed = []
            tx_called = []

            class _Cur:
                def __enter__(self):
                    return self

                def __exit__(self, *_exc):
                    return False

                def execute(self, sql, params=None):
                    executed.append(" ".join(str(sql).split()))

                def fetchone(self):
                    return (looked_at, page_id, sent_at, None, None,
                            st, seat, phase, elig, fg, fc)

            conn = SimpleNamespace(
                closed=False,
                autocommit=False,
                info=SimpleNamespace(transaction_status=psycopg.pq.TransactionStatus.INTRANS),
                transaction=lambda: tx_called.append(1),
                cursor=lambda: _Cur(),
            )
            with patch.object(posture, "assert_session_tenant"):
                alarm = posture.read_beat_alarm(conn, tenant_id=FICTIONAL_TENANT)
            self.assertEqual(tx_called, [])
            self.assertEqual(len(executed), 1)
            self.assertIn("spine.page_delivery_attempts", executed[0])
            self.assertIn("spine.page_deliveries", executed[0])
            self.assertIn("spine.operators", executed[0])
            self.assertIn("global_send_freeze", executed[0])
            self.assertEqual(alarm.delivery, exp_deliv)
            self.assertEqual(alarm.hold_scope, exp_scope)
            validated = posture.BeatAlarm.model_validate(alarm.model_dump())
            self.assertEqual(validated.delivery, exp_deliv)

        # IDLE path B2: manual_required suppresses not_yet_delivered; ineligible seat -> no_seat_set.
        for phase, has_elig, exp_deliv in (
            ("manual_required", False, "manual_required"),
            (None, False, "no_seat_set"),
        ):
            class _IdleTx:
                def __enter__(self):
                    return self

                def __exit__(self, *_exc):
                    return False

            class _IdleCur:
                def __init__(self):
                    self._row = None

                def __enter__(self):
                    return self

                def __exit__(self, *_exc):
                    return False

                def execute(self, sql, params=None):
                    s = " ".join(str(sql).split())
                    if "observer_looked_at" in s:
                        self._row = (looked_at,)
                    elif "FROM spine.pages" in s:
                        self._row = (page_id, sent_at, None, None)
                    elif "spine.page_delivery_attempts" in s:
                        self._row = None
                    elif "spine.page_deliveries" in s:
                        self._row = (phase,) if phase else None
                    elif "spine.oncall_roster" in s and "spine.operators" in s:
                        self._row = (1,) if has_elig else None
                    elif "global_send_freeze" in s:
                        self._row = (False, False)

                def fetchone(self):
                    return self._row

            conn = SimpleNamespace(
                closed=False,
                autocommit=False,
                info=SimpleNamespace(transaction_status=psycopg.pq.TransactionStatus.IDLE),
                transaction=lambda: _IdleTx(),
                cursor=lambda: _IdleCur(),
            )
            with patch.object(posture, "assert_session_tenant"):
                alarm = posture.read_beat_alarm(conn, tenant_id=FICTIONAL_TENANT)
            self.assertEqual(alarm.delivery, exp_deliv)
