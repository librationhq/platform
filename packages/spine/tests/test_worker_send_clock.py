"""The public worker beat, with in-process fictional dispatch boundaries."""
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
import unittest
from unittest.mock import DEFAULT, MagicMock, patch
from zoneinfo import ZoneInfo

from packages.spine import page_delivery, worker
from packages.spine.notify import send

TENANT = "00000000-0000-4000-8000-000000000001"
NOTICE = "00000000-0000-4000-8000-000000000002"
OUTBOX = "00000000-0000-4000-8000-000000000003"
SEND_TIME = datetime(2026, 11, 15, 8, 0, tzinfo=timezone(timedelta(hours=5, minutes=30)))
DOMAIN_TIME = datetime(2026, 8, 15, 12, tzinfo=timezone.utc)


class WorkerNoticeClock(unittest.TestCase):
    def setUp(self):
        self.conn = MagicMock(closed=False)
        self.conn.cursor.return_value.__enter__.return_value = self.cur = MagicMock()
        self.cur.fetchone.return_value = (TENANT,)
        self.cur.fetchall.return_value = [(NOTICE,)]
        self.wire = object()
        self.clock = self.enterContext(patch.object(
            worker, "wall_clock", create=True, return_value=SEND_TIME))
        self.organs = self.enterContext(patch.multiple(
            worker, _handoff=DEFAULT, _expire=DEFAULT, _sweep=DEFAULT, _seal=DEFAULT,
            _draft_work_orders=DEFAULT, sweep_stale=DEFAULT, _mark_beat=DEFAULT,
            # issue #634: the appeal clock's organ, stubbed like its siblings
            _appeal_clock=DEFAULT,
            # issue #528: the record request's clock organ, the same
            _record_request_clock=DEFAULT,
            # issue #854: the institutional retention organ, the same
            _retention_clock=DEFAULT,
            # Phase 3 [P1]: serious-event TTL expiry organ, the same
            _expire_serious_event_modes=DEFAULT,
            # 3_Engineering.md §8 (harm-risk paging): the page lane runs any-hour harm-risk checks, the same
            _page_lane=DEFAULT,
            # issue #504 slice 1.1: the member's code lane, the same
            _member_code=DEFAULT,
            _arm_approved=DEFAULT, _pending_items=DEFAULT, run_send=DEFAULT,
            resume_send=DEFAULT, mark_ambiguous=DEFAULT, reconcile_ambiguous=DEFAULT,
            release_deferred=DEFAULT,
            # #873: the resume asks the epoch, then the words, before it
            # resumes; both are dispatch boundaries, stubbed like their siblings
            verify_hold_epoch=DEFAULT, check_sendable=DEFAULT,
            record_unsendable=DEFAULT,
            # Phase 3 [P1]: serious-event dispatch batch prioritization boundary
            prioritize_pending_dispatches=DEFAULT,
            # the return of a dead worker's claims, and the rail's own notes
            # about a try, the same
            return_expired_claims=DEFAULT, begin_try=DEFAULT, end_try=DEFAULT,
            set_aside=DEFAULT))
        for name, value in {
            "_arm_approved": 1, "_pending_items": [OUTBOX], "run_send": {"accepted": 1},
            "mark_ambiguous": 1, "reconcile_ambiguous": {"waiting": 1}, "release_deferred": [],
            "return_expired_claims": [],
            "prioritize_pending_dispatches": SimpleNamespace(
                mode_applied=False, scheduled=(), deferred_ordinary=()),
        }.items():
            self.organs[name].return_value = value
        self.enterContext(patch.object(worker.ride_back, "send_due", return_value={}))
        self.enterContext(patch.object(page_delivery, "beat", return_value={}))

    def verify_dispatch(self, report):
        self.assertEqual(report["errors"], {})
        self.assertEqual(report["dispatch"]["resumed"], {"resumed": 1, "refused": 0})
        self.assertEqual(report["dispatch"]["swept"], 1)
        self.assertEqual(report["dispatch"]["reconcile"], {"waiting": 1})
        for name in ("run_send", "resume_send", "mark_ambiguous", "release_deferred"):
            self.assertEqual(self.organs[name].call_count, 1, name)
            self.assertIs(self.organs[name].call_args.kwargs["send_clock"], SEND_TIME, name)
        self.assertIs(self.organs["reconcile_ambiguous"].call_args.kwargs["now"], SEND_TIME)
        self.assertEqual(self.cur.execute.call_args.args[1],
                         (TENANT, SEND_TIME, worker.SEND_UNKNOWN_SECONDS))
        self.organs["_sweep"].assert_called_once_with(self.conn, tenant_id=TENANT, now=DOMAIN_TIME)
        self.organs["_mark_beat"].assert_called_once_with(self.conn, tenant_id=TENANT)

    def test_one_send_clock_read_serves_the_entire_configured_beat(self):
        report = worker.beat(self.conn, tenant_id=TENANT, adapter=self.wire, now=DOMAIN_TIME)
        self.clock.assert_called_once_with()
        self.verify_dispatch(report)

    def test_injection_uses_the_supplied_instant_without_a_clock_read(self):
        report = worker.beat(self.conn, tenant_id=TENANT, adapter=self.wire, now=DOMAIN_TIME,
                             send_clock=SEND_TIME)
        self.clock.assert_not_called()
        self.verify_dispatch(report)

    def test_unconfigured_dispatch_never_reads_the_send_clock(self):
        report = worker.beat(self.conn, tenant_id=TENANT, now=DOMAIN_TIME)
        self.assertIn("unconfigured", report["dispatch"])
        self.clock.assert_not_called()
        self.organs["run_send"].assert_not_called()

    def test_naive_send_time_is_rejected_before_any_organ_can_act(self):
        with self.assertRaises(ValueError):
            worker.beat(self.conn, tenant_id=TENANT, adapter=self.wire,
                        send_clock=SEND_TIME.replace(tzinfo=None))
        self.clock.assert_not_called()
        self.assertEqual(self.conn.mock_calls, [])
        for organ in self.organs.values():
            organ.assert_not_called()


class NoticeDispatchClock(unittest.TestCase):
    def test_sweep_cannot_relabel_a_later_attempt_with_the_same_send_stamp(self):
        conn = MagicMock()
        cur = conn.cursor.return_value.__enter__.return_value
        cur.fetchone.return_value = (TENANT,)
        since = SEND_TIME - timedelta(minutes=1)
        delivery = "00000000-0000-4000-8000-000000000004"
        observed_attempts, current_attempts = 1, 2

        def execute(sql, params=None):
            if sql.startswith("SELECT d.delivery_id"):
                selected = (delivery, NOTICE, since)
                if "d.attempt_count" in sql:
                    selected += (observed_attempts,)
                cur.fetchall.return_value = [selected]
            if sql.startswith("UPDATE spine.delivery_projections"):
                self.assertEqual(params["since"], since)
                cur.rowcount = int("AND attempt_count = %(read_attempts)s" not in sql
                                   or params["read_attempts"] == current_attempts)

        cur.execute.side_effect = execute
        with patch.object(send, "_seal") as seal:
            self.assertEqual(send.mark_ambiguous(
                conn, tenant_id=TENANT, older_than_seconds=10, send_clock=SEND_TIME), 0)
            seal.assert_not_called()

    def test_direct_release_samples_the_clock_once(self):
        conn = MagicMock()
        cur = conn.cursor.return_value.__enter__.return_value
        cur.fetchone.return_value = (TENANT,)
        cur.fetchall.return_value = []
        wire = MagicMock(wire="fake")
        with patch.object(send, "wall_clock", return_value=SEND_TIME) as clock:
            self.assertEqual(send.release_deferred(conn, tenant_id=TENANT, adapter=wire), [])
        clock.assert_called_once_with()
        self.assertEqual(cur.execute.call_args.args[1], (TENANT, SEND_TIME))


    def test_reconcile_measures_elapsed_time_across_the_repeated_hour(self):
        campus = ZoneInfo("America/Los_Angeles")
        since = datetime(2026, 11, 1, 1, 55, tzinfo=campus)
        due = datetime(2026, 11, 1, 1, 10, tzinfo=campus, fold=1)
        conn = MagicMock()
        cur = conn.cursor.return_value.__enter__.return_value
        cur.fetchone.return_value = (TENANT,)
        cur.fetchall.return_value = [(OUTBOX, NOTICE, NOTICE, "sms", since, 1)]
        wire = SimpleNamespace(wire="fake")
        with patch.object(send, "_resend_on_ambiguity", return_value="resent") as resend:
            result = send.reconcile_ambiguous(conn, tenant_id=TENANT, adapter=wire, now=due)
        self.assertEqual(result["resent"], 1)
        self.assertIs(resend.call_args.kwargs["send_clock"], due)
