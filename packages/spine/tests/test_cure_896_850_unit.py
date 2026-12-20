"""Red-first unit and contract witnesses for Wave E standing marks:
  - #896 (x2): DST quiet-hours fall-back non-lapse and spring-forward release
    in `packages/spine/notify/cascade.py`
  - #850: escalation sweep ack arm card-lock re-read in
    `packages/spine/escalation.py`

All fixtures are synthetic and fictional; runs with zero database dependency.
"""
from __future__ import annotations

import ast
import json
import pathlib
import sys
import unittest
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine import escalation  # noqa: E402
from packages.spine.notify.cascade import (  # noqa: E402
    _in_quiet_hours,
    _next_window_end,
    plan_channels,
)
from packages.spine.tests import test_tenancy_guard  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[3]
TENANT_A = "00000000-0000-4000-8000-000000008960"
CARD_A = "00000000-0000-4000-8000-000000008501"
ASSIGN_A = "00000000-0000-4000-8000-000000008502"
TASK_A = "00000000-0000-4000-8000-000000008503"
DEADLINE_A = datetime(2026, 8, 10, 12, 0, tzinfo=timezone.utc)


def _plan(
    *,
    now: datetime,
    tz: str,
    quiet: dict[str, str],
    channels: tuple[str, ...] = ("sms", "email"),
    window: int = 15,
    urgency: str = "routine",
):
    return {
        p.channel: p
        for p in plan_channels(
            urgency=urgency,
            safety_adjacent=False,
            channels=channels,
            tenant_timezone=tz,
            quiet_hours=quiet,
            cascade_window_minutes=window,
            now=now,
        )
    }


class TestCure896DstQuietHours(unittest.TestCase):
    """#896: quiet-hours windows across spring-forward and fall-back transitions."""

    def test_spring_forward_skipped_window_end_releases_at_transition_instant(self) -> None:
        """2027-03-14 America/Los_Angeles jumps 01:59:59 PST -> 03:00:00 PDT.
        A 22:00-02:30 window ends at 03:00 PDT (10:00Z), NEVER 03:30 PDT (10:30Z)."""
        tz = "America/Los_Angeles"
        quiet = {"start": "22:00", "end": "02:30"}
        held_at = datetime(2027, 3, 14, 9, 55, tzinfo=timezone.utc)  # 01:55 PST
        over_at = datetime(2027, 3, 14, 10, 0, tzinfo=timezone.utc)  # 03:00 PDT
        late_at = datetime(2027, 3, 14, 10, 5, tzinfo=timezone.utc)  # 03:05 PDT

        for clock in (held_at, held_at.astimezone(ZoneInfo(tz))):
            with self.subTest(clock=clock.isoformat()):
                planned = _plan(now=clock, tz=tz, quiet=quiet)
                self.assertIsNotNone(planned["sms"].deferred_until)
                self.assertEqual(
                    planned["sms"].deferred_until.astimezone(timezone.utc),
                    over_at,
                    "held notice must release at 03:00 PDT (10:00Z), not 03:30 PDT",
                )
                self.assertEqual(
                    planned["email"].deferred_until.astimezone(timezone.utc),
                    over_at + timedelta(minutes=15),
                )
                self.assertIn("released 2027-03-14T03:00:00-07:00", planned["sms"].reason or "")

        # At 03:00 PDT exact and 03:05 PDT, quiet hours are over immediately.
        for clock in (over_at, late_at):
            with self.subTest(after=clock.isoformat()):
                planned = _plan(now=clock, tz=tz, quiet=quiet)
                self.assertIsNone(planned["sms"].deferred_until)

    def test_spring_forward_same_day_gap_start_and_entire_gap_windows(self) -> None:
        tz = "America/Los_Angeles"
        la = ZoneInfo(tz)
        before_gap = datetime(2027, 3, 14, 9, 55, tzinfo=timezone.utc)  # 01:55 PST
        at_jump = datetime(2027, 3, 14, 10, 0, tzinfo=timezone.utc)     # 03:00 PDT
        morning = datetime(2027, 3, 14, 14, 0, tzinfo=timezone.utc)     # 07:00 PDT

        # Same-day window 01:00..02:30 ends at 03:00 PDT.
        p_same = _plan(now=before_gap, tz=tz, quiet={"start": "01:00", "end": "02:30"})
        self.assertEqual(p_same["sms"].deferred_until, at_jump)

        # Window ending at gap boundary 02:00 or 02:59 also ends at 03:00 PDT.
        for end_str in ("02:00", "02:01", "02:59"):
            with self.subTest(end=end_str):
                p_edge = _plan(now=before_gap, tz=tz, quiet={"start": "22:00", "end": end_str})
                self.assertEqual(p_edge["sms"].deferred_until, at_jump)

        # Window starting inside gap (02:30..07:00): 01:55 PST is outside, 03:00 PDT is inside.
        q_start_gap = {"start": "02:30", "end": "07:00"}
        self.assertIsNone(_plan(now=before_gap, tz=tz, quiet=q_start_gap)["sms"].deferred_until)
        self.assertEqual(
            _plan(now=at_jump, tz=tz, quiet=q_start_gap)["sms"].deferred_until,
            morning,
        )

        # Window wholly inside skipped hour (02:15..02:45) never activates that night.
        q_in_gap = {"start": "02:15", "end": "02:45"}
        self.assertFalse(_in_quiet_hours(before_gap.astimezone(la), q_in_gap))
        self.assertFalse(_in_quiet_hours(at_jump.astimezone(la), q_in_gap))

    def test_fall_back_repeated_hour_does_not_lapse_once_quiet_hours_began(self) -> None:
        """2026-11-01 America/Los_Angeles repeats 01:00-01:59 (PDT fold=0 then PST fold=1).
        A 01:30-07:00 window begins at 01:30 PDT (08:30Z) and stays quiet through
        01:00 PST (09:00Z), 01:15 PST (09:15Z), and 01:45 PST (09:45Z) until 07:00 PST (15:00Z)."""
        tz = "America/Los_Angeles"
        la = ZoneInfo(tz)
        quiet = {"start": "01:30", "end": "07:00"}
        end_utc = datetime(2026, 11, 1, 15, 0, tzinfo=timezone.utc)  # 07:00 PST

        # 01:15 PDT (fold=0): BEFORE quiet hours began -> send now.
        before = datetime(2026, 11, 1, 8, 15, tzinfo=timezone.utc)
        self.assertIsNone(_plan(now=before, tz=tz, quiet=quiet)["sms"].deferred_until)
        self.assertIsNone(
            _plan(now=datetime(2026, 11, 1, 1, 15, tzinfo=la, fold=0), tz=tz, quiet=quiet)[
                "sms"
            ].deferred_until
        )

        # Every instant from 01:30 PDT through repeated 01:xx PST must stay HELD.
        held_instants = [
            datetime(2026, 11, 1, 8, 30, tzinfo=timezone.utc),  # 01:30 PDT (fold=0)
            datetime(2026, 11, 1, 8, 45, tzinfo=timezone.utc),  # 01:45 PDT (fold=0)
            datetime(2026, 11, 1, 9, 0, tzinfo=timezone.utc),   # 01:00 PST (fold=1)
            datetime(2026, 11, 1, 9, 15, tzinfo=timezone.utc),  # 01:15 PST (fold=1) — FallBackLapse!
            datetime(2026, 11, 1, 9, 45, tzinfo=timezone.utc),  # 01:45 PST (fold=1)
            datetime(2026, 11, 1, 1, 15, tzinfo=la, fold=1),    # explicit fold=1 ZoneInfo clock
        ]
        for instant in held_instants:
            with self.subTest(instant=instant.isoformat()):
                planned = _plan(now=instant, tz=tz, quiet=quiet)
                self.assertIsNotNone(
                    planned["sms"].deferred_until,
                    f"quiet hours lapsed at {instant.isoformat()}",
                )
                self.assertEqual(
                    planned["sms"].deferred_until.astimezone(timezone.utc),
                    end_utc,
                )
                self.assertEqual(
                    planned["email"].deferred_until.astimezone(timezone.utc),
                    end_utc + timedelta(minutes=15),
                )

        # At 07:00 PST exact: quiet hours over.
        self.assertIsNone(_plan(now=end_utc, tz=tz, quiet=quiet)["sms"].deferred_until)

    def test_fall_back_ended_window_does_not_reopen_and_overnight_start_holds(self) -> None:
        tz = "America/Los_Angeles"
        # 21:00..01:55 ends at 01:55 PDT (08:55Z); at 01:10 PST (09:10Z) it stays ended.
        q_end_in_fold = {"start": "21:00", "end": "01:55"}
        at_0150_pdt = datetime(2026, 11, 1, 8, 50, tzinfo=timezone.utc)
        at_0110_pst = datetime(2026, 11, 1, 9, 10, tzinfo=timezone.utc)
        p_before_end = _plan(now=at_0150_pdt, tz=tz, quiet=q_end_in_fold)
        self.assertEqual(
            p_before_end["sms"].deferred_until,
            datetime(2026, 11, 1, 8, 55, tzinfo=timezone.utc),
        )
        self.assertEqual(
            p_before_end["email"].deferred_until,
            datetime(2026, 11, 1, 9, 10, tzinfo=timezone.utc),
        )
        self.assertIsNone(_plan(now=at_0110_pst, tz=tz, quiet=q_end_in_fold)["sms"].deferred_until)

        # Both start and end inside repeated hour (01:15..01:45): runs once on fold=0.
        q_both_fold = {"start": "01:15", "end": "01:45"}
        self.assertEqual(
            _plan(now=datetime(2026, 11, 1, 8, 30, tzinfo=timezone.utc), tz=tz, quiet=q_both_fold)[
                "sms"
            ].deferred_until,
            datetime(2026, 11, 1, 8, 45, tzinfo=timezone.utc),
        )
        self.assertIsNone(
            _plan(now=datetime(2026, 11, 1, 9, 30, tzinfo=timezone.utc), tz=tz, quiet=q_both_fold)[
                "sms"
            ].deferred_until
        )

        # Overnight window starting inside repeated hour (01:30..00:30): stays held at 01:15 PST.
        q_wrap_fold = {"start": "01:30", "end": "00:30"}
        p_wrap = _plan(
            now=datetime(2026, 11, 1, 9, 15, tzinfo=timezone.utc),
            tz=tz,
            quiet=q_wrap_fold,
        )
        self.assertEqual(
            p_wrap["sms"].deferred_until,
            datetime(2026, 11, 2, 8, 30, tzinfo=timezone.utc),  # 2026-11-02 00:30 PST
        )

    def test_half_hour_europe_midnight_and_non_dst_zones(self) -> None:
        # Australia/Lord_Howe: 30-minute DST shift!
        # Spring forward 2026-10-04: 01:59:59+10:30 -> 02:30:00+11:00 (2026-10-03 15:30Z).
        lh_before = datetime(2026, 10, 3, 15, 25, tzinfo=timezone.utc)  # 01:55+10:30
        lh_jump = datetime(2026, 10, 3, 15, 30, tzinfo=timezone.utc)    # 02:30+11:00
        p_lh_sp = _plan(
            now=lh_before,
            tz="Australia/Lord_Howe",
            quiet={"start": "22:00", "end": "02:15"},
        )
        self.assertEqual(p_lh_sp["sms"].deferred_until, lh_jump)
        self.assertIsNone(
            _plan(
                now=lh_jump,
                tz="Australia/Lord_Howe",
                quiet={"start": "22:00", "end": "02:15"},
            )["sms"].deferred_until
        )

        # Australia/Lord_Howe fall-back 2026-04-05: 01:59:59+11:00 -> 01:30:00+10:30.
        # Quiet 01:45..07:00 starts 01:45+11:00 (14:45Z); at 01:35+10:30 (15:05Z, fold=1) still held!
        lh_fb = datetime(2026, 4, 4, 15, 5, tzinfo=timezone.utc)
        p_lh_fb = _plan(
            now=lh_fb,
            tz="Australia/Lord_Howe",
            quiet={"start": "01:45", "end": "07:00"},
        )
        self.assertEqual(
            p_lh_fb["sms"].deferred_until,
            datetime(2026, 4, 4, 20, 30, tzinfo=timezone.utc),  # 07:00+10:30
        )

        # Europe/London spring forward 2026-03-29 (00:59:59 GMT -> 02:00:00 BST = 01:00Z)
        # and fall back 2026-10-25 (01:59:59 BST -> 01:00:00 GMT = 01:00Z).
        p_lon_sp = _plan(
            now=datetime(2026, 3, 29, 0, 55, tzinfo=timezone.utc),
            tz="Europe/London",
            quiet={"start": "22:00", "end": "01:30"},
        )
        self.assertEqual(
            p_lon_sp["sms"].deferred_until,
            datetime(2026, 3, 29, 1, 0, tzinfo=timezone.utc),  # 02:00 BST
        )
        p_lon_fb = _plan(
            now=datetime(2026, 10, 25, 1, 15, tzinfo=timezone.utc),  # 01:15 GMT (fold=1)
            tz="Europe/London",
            quiet={"start": "01:30", "end": "07:00"},
        )
        self.assertEqual(
            p_lon_fb["sms"].deferred_until,
            datetime(2026, 10, 25, 7, 0, tzinfo=timezone.utc),
        )

        # America/Havana midnight spring-forward 2026-03-08 (00:00 -> 01:00 CDT = 05:00Z).
        p_hav_sp = _plan(
            now=datetime(2026, 3, 8, 4, 59, 30, tzinfo=timezone.utc),  # 23:59:30 CST
            tz="America/Havana",
            quiet={"start": "23:59", "end": "00:30"},
        )
        self.assertEqual(
            p_hav_sp["sms"].deferred_until,
            datetime(2026, 3, 8, 5, 0, tzinfo=timezone.utc),  # 01:00 CDT
        )

        # Non-DST baseline (America/Phoenix) and empty window (start == end).
        phx_night = datetime(2026, 8, 7, 9, 14, tzinfo=timezone.utc)  # 02:14 MST
        p_phx = _plan(now=phx_night, tz="America/Phoenix", quiet={"start": "21:00", "end": "08:00"})
        self.assertEqual(
            p_phx["sms"].deferred_until,
            datetime(2026, 8, 7, 15, 0, tzinfo=timezone.utc),
        )
        self.assertIsNone(
            _plan(now=phx_night, tz="America/Phoenix", quiet={"start": "08:00", "end": "08:00"})[
                "sms"
            ].deferred_until
        )

    def test_next_window_end_outside_quiet_hours_preserves_ride_back_contract(self) -> None:
        la = ZoneInfo("America/Los_Angeles")
        daytime = datetime(2026, 8, 7, 21, 0, tzinfo=timezone.utc).astimezone(la)  # 14:00 PDT
        quiet = {"start": "21:00", "end": "08:00"}
        self.assertFalse(_in_quiet_hours(daytime, quiet))
        nxt = _next_window_end(daytime, quiet)
        self.assertEqual(
            nxt.astimezone(timezone.utc),
            datetime(2026, 8, 8, 15, 0, tzinfo=timezone.utc),
        )

    def test_abutting_quiet_windows_across_forward_jumps_never_release_inside_quiet_hours(self) -> None:
        """[P1-1] When a forward clock jump skips the loud gap [end, start),
        consecutive daily quiet intervals abut (f(end_d) == f(start_{d+1})).
        Both `plan_channels` and `_next_window_end` must coalesce abutting
        windows so the returned release instant is strictly outside quiet hours."""
        cases = [
            (
                "LA_0300_0200_spring_forward",
                "America/Los_Angeles",
                {"start": "03:00", "end": "02:00"},
                datetime(2027, 3, 14, 9, 55, tzinfo=timezone.utc),   # 01:55 PST
                datetime(2027, 3, 15, 9, 0, tzinfo=timezone.utc),    # 2027-03-15 02:00 PDT
            ),
            (
                "LA_0245_0215_spring_forward",
                "America/Los_Angeles",
                {"start": "02:45", "end": "02:15"},
                datetime(2027, 3, 14, 9, 55, tzinfo=timezone.utc),   # 01:55 PST
                datetime(2027, 3, 15, 9, 15, tzinfo=timezone.utc),   # 2027-03-15 02:15 PDT
            ),
            (
                "Havana_0100_0000_midnight_spring_forward",
                "America/Havana",
                {"start": "01:00", "end": "00:00"},
                datetime(2026, 3, 8, 4, 55, tzinfo=timezone.utc),    # 2026-03-07 23:55 CST
                datetime(2026, 3, 9, 4, 0, tzinfo=timezone.utc),     # 2026-03-09 00:00 CDT
            ),
            (
                "Apia_2100_0800_skipped_day",
                "Pacific/Apia",
                {"start": "21:00", "end": "08:00"},
                datetime(2011, 12, 30, 8, 0, tzinfo=timezone.utc),   # 2011-12-29 22:00-10:00
                datetime(2011, 12, 30, 18, 0, tzinfo=timezone.utc),  # 2011-12-31 08:00+14:00
            ),
        ]
        for label, tz_name, quiet, now_utc, expected_utc in cases:
            with self.subTest(case=label):
                tz = ZoneInfo(tz_name)
                local = now_utc.astimezone(tz)
                self.assertTrue(_in_quiet_hours(local, quiet))
                release = _next_window_end(local, quiet)
                self.assertEqual(release.astimezone(timezone.utc), expected_utc)
                self.assertFalse(
                    _in_quiet_hours(release, quiet),
                    f"{label}: release instant {release.isoformat()} is still inside quiet hours",
                )
                planned = _plan(now=now_utc, tz=tz_name, quiet=quiet)
                self.assertIsNotNone(planned["sms"].deferred_until)
                self.assertEqual(
                    planned["sms"].deferred_until.astimezone(timezone.utc),
                    expected_utc,
                )
                # At the release instant itself, a fresh routine notice goes immediately.
                self.assertIsNone(_plan(now=expected_utc, tz=tz_name, quiet=quiet)["sms"].deferred_until)

        # Also verify `_next_window_end` when called OUTSIDE quiet hours just before
        # an abutting transition (2027-03-13 02:30 PST is loud for 03:00-02:00).
        la = ZoneInfo("America/Los_Angeles")
        q_abut = {"start": "03:00", "end": "02:00"}
        loud_before = datetime(2027, 3, 13, 10, 30, tzinfo=timezone.utc).astimezone(la)
        self.assertFalse(_in_quiet_hours(loud_before, q_abut))
        nxt = _next_window_end(loud_before, q_abut)
        self.assertEqual(
            nxt.astimezone(timezone.utc),
            datetime(2027, 3, 15, 9, 0, tzinfo=timezone.utc),
        )
        self.assertFalse(_in_quiet_hours(nxt, q_abut))

    def test_naive_datetime_date_min_and_date_max_overflow_guard(self) -> None:
        quiet = {"start": "21:00", "end": "08:00"}
        # date.min early morning: inside overnight window ending 0001-01-01 08:00 without OverflowError.
        at_min = datetime(1, 1, 1, 2, 0)
        self.assertTrue(_in_quiet_hours(at_min, quiet))
        self.assertEqual(_next_window_end(at_min, quiet), datetime(1, 1, 1, 8, 0))
        # date.max late evening: cannot represent next-day end -> clean OverflowError.
        at_max = datetime(9999, 12, 31, 23, 0)
        with self.assertRaises(OverflowError):
            _next_window_end(at_max, quiet)


class _AckSweepFakeInfo:
    def __init__(self, status: TransactionStatus = TransactionStatus.IDLE) -> None:
        self.transaction_status = status


class _AckSweepFakeCursor:
    def __init__(self, conn: _AckSweepFakeConn) -> None:
        self.connection = conn
        self.closed = False
        self._one = None
        self._many: list = []

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql: str, params=None) -> None:
        self.connection.log.append((sql, params))
        self._one = None
        self._many = []
        if sql.startswith("SET TRANSACTION"):
            return
        if sql == "SELECT spine.current_tenant()":
            self._one = (TENANT_A,)
            return
        if "FROM spine.send_policy" in sql:
            self._one = ({"urgent_minutes": 30, "routine_minutes": 240, "minutes": 240},)
            return
        if "FROM spine.assignment_states a JOIN spine.cards c" in sql:
            self._many = list(self.connection.preread_unacked)
            return
        if "FROM spine.cards" in sql and "FOR NO KEY UPDATE" in sql:
            self.connection.card_lock_acquired = True
            if self.connection.on_card_lock is not None:
                self.connection.on_card_lock(self.connection)
            self._one = (
                (self.connection.card_base,) if self.connection.card_base is not None else None
            )
            return
        if "FROM spine.assignment_states" in sql and "assignment_id = %s" in sql:
            if not self.connection.card_lock_acquired:
                raise AssertionError(
                    "assignment_states re-read ran BEFORE locking spine.cards"
                )
            if self.connection.assignment_state == "assigned" and self.connection.assignment_overdue:
                self._one = (self.connection.live_assignee, self.connection.live_deadline)
            else:
                self._one = None
            return
        if "FROM spine.escalation_tasks" in sql and "resolved_at IS NULL" in sql:
            self._one = (1,) if self.connection.open_task_exists else None
            return
        if sql.startswith("INSERT INTO spine.escalation_tasks"):
            self.connection.tasks_inserted.append(params)
            self._one = (TASK_A,)
            return
        if sql.startswith("UPDATE spine.cards SET stale_pending"):
            self.connection.stale_updates.append(params)
            return
        if sql.startswith("INSERT INTO spine.event_staging"):
            self.connection.staged.append((params[2], json.loads(params[3])))
            return
        # Other sweep arms return empty sets.
        self._many = []

    def fetchone(self):
        return self._one

    def fetchall(self):
        return self._many


class _AckSweepFakeConn:
    def __init__(
        self,
        *,
        card_base: str | None = "active",
        assignment_state: str = "assigned",
        assignment_overdue: bool = True,
        open_task_exists: bool = False,
        live_assignee: str = "facilities-day-a",
        live_deadline: datetime = DEADLINE_A,
        on_card_lock=None,
    ) -> None:
        self.autocommit = True
        self.closed = False
        self.broken = False
        self.info = _AckSweepFakeInfo(TransactionStatus.IDLE)
        self.preread_unacked = [(CARD_A, ASSIGN_A, "facilities-day-a", DEADLINE_A)]
        self.card_base = card_base
        self.assignment_state = assignment_state
        self.assignment_overdue = assignment_overdue
        self.open_task_exists = open_task_exists
        self.live_assignee = live_assignee
        self.live_deadline = live_deadline
        self.on_card_lock = on_card_lock
        self.card_lock_acquired = False
        self.log: list[tuple[str, object]] = []
        self.tasks_inserted: list[object] = []
        self.stale_updates: list[object] = []
        self.staged: list[tuple[str, dict]] = []

    @contextmanager
    def transaction(self):
        prev = self.info.transaction_status
        self.info.transaction_status = TransactionStatus.INTRANS
        self.card_lock_acquired = False
        try:
            yield
        finally:
            self.info.transaction_status = prev
            self.card_lock_acquired = False

    def cursor(self):
        return _AckSweepFakeCursor(self)


class TestCure850EscalationAckLockReread(unittest.TestCase):
    """#850: sweep_stale ack arm locks card first and re-reads assignment state."""

    def test_concurrent_ack_commits_before_card_lock_skips_escalation_completely(self) -> None:
        """Simulates direct or proxy ack committing while the sweep waits on the card lock."""
        for new_state in ("assignee_acknowledged", "reassigned"):
            with self.subTest(committed_state=new_state):
                def _commit_concurrent_ack(c: _AckSweepFakeConn, st: str = new_state) -> None:
                    c.assignment_state = st

                conn = _AckSweepFakeConn(on_card_lock=_commit_concurrent_ack)
                out = escalation.sweep_stale(conn, tenant_id=TENANT_A)
                self.assertEqual(out["ack_tasks"], 0)
                self.assertEqual(conn.tasks_inserted, [], "must not open an escalation task")
                self.assertEqual(conn.stale_updates, [], "must not set stale_pending")
                self.assertEqual(conn.staged, [], "must not stage assign.stale_escalated")

                sqls = [s for s, _ in conn.log]
                card_lock_idx = next(
                    (i for i, s in enumerate(sqls) if "FROM spine.cards" in s and "FOR NO KEY UPDATE" in s),
                    None,
                )
                assign_reread_idx = next(
                    (i for i, s in enumerate(sqls) if "FROM spine.assignment_states" in s and "assignment_id = %s" in s),
                    None,
                )
                self.assertIsNotNone(card_lock_idx, "ack arm must lock spine.cards FOR NO KEY UPDATE")
                self.assertIsNotNone(assign_reread_idx, "ack arm must re-read spine.assignment_states")
                self.assertLess(
                    card_lock_idx,
                    assign_reread_idx,
                    "canonical lock order requires locking spine.cards BEFORE re-reading assignment_states",
                )

    def test_concurrent_card_close_skips_before_opening_task(self) -> None:
        for terminal in ("resolved", "closed_unverified", "closed_not_campus", "merged"):
            with self.subTest(terminal=terminal):
                conn = _AckSweepFakeConn(card_base=terminal)
                out = escalation.sweep_stale(conn, tenant_id=TENANT_A)
                self.assertEqual(out["ack_tasks"], 0)
                self.assertEqual(conn.tasks_inserted, [])
                self.assertEqual(conn.stale_updates, [])
                self.assertEqual(conn.staged, [])

    def test_existing_open_assignment_ack_task_skips_insert_before_index_wait(self) -> None:
        """Avoids colliding on the partial unique index with a concurrent resolve_stale_task."""
        conn = _AckSweepFakeConn(open_task_exists=True)
        out = escalation.sweep_stale(conn, tenant_id=TENANT_A)
        self.assertEqual(out["ack_tasks"], 0)
        self.assertEqual(conn.tasks_inserted, [])
        self.assertEqual(conn.stale_updates, [])
        self.assertEqual(conn.staged, [])

    def test_still_unacked_assignment_escalates_after_lock_and_reread(self) -> None:
        fresh_deadline = DEADLINE_A - timedelta(minutes=5)
        conn = _AckSweepFakeConn(
            card_base="active",
            assignment_state="assigned",
            assignment_overdue=True,
            open_task_exists=False,
            live_assignee="facilities-day-a",
            live_deadline=fresh_deadline,
        )
        out = escalation.sweep_stale(conn, tenant_id=TENANT_A)
        self.assertEqual(out["ack_tasks"], 1)
        self.assertEqual(len(conn.tasks_inserted), 1)
        self.assertEqual(len(conn.stale_updates), 1)
        self.assertEqual(len(conn.staged), 1)
        literal, payload = conn.staged[0]
        self.assertEqual(literal, "assign.stale_escalated")
        self.assertEqual(payload["assignment_id"], ASSIGN_A)
        self.assertEqual(payload["assignee"], "facilities-day-a")
        self.assertEqual(payload["ack_deadline"], fresh_deadline.isoformat())
        self.assertEqual(payload["kind"], "assignment_ack")
        self.assertEqual(payload["task_id"], TASK_A)

    def test_tenancy_guard_and_open_task_caller_invariants_hold(self) -> None:
        esc_path = ROOT / "packages/spine/escalation.py"
        src = esc_path.read_text(encoding="utf-8")
        self.assertEqual(
            test_tenancy_guard._unscoped_statements(src, "escalation.py"),
            [],
            "every SQL statement in escalation.py must remain single-literal tenant-scoped",
        )
        self.assertTrue(test_tenancy_guard._reads_tenant_scoped_set(src))
        self.assertIn("assert_session_tenant(cur, tenant_id)", src)

        # Keep `_openers()` exact: every call to `open_task(...)` in escalation.py
        # must remain inside `_open`.
        tree = ast.parse(src, filename="packages/spine/escalation.py")
        stack = ["<module>"]
        callers: set[str] = set()

        class _Visit(ast.NodeVisitor):
            def visit_FunctionDef(self, node):
                stack.append(node.name)
                self.generic_visit(node)
                stack.pop()

            visit_AsyncFunctionDef = visit_FunctionDef

            def visit_Call(self, node):
                fn = node.func
                name = (
                    fn.id
                    if isinstance(fn, ast.Name)
                    else fn.attr
                    if isinstance(fn, ast.Attribute)
                    else None
                )
                if name == "open_task":
                    callers.add(stack[-1])
                self.generic_visit(node)

        _Visit().visit(tree)
        self.assertEqual(callers, {"_open"})


if __name__ == "__main__":
    unittest.main()
