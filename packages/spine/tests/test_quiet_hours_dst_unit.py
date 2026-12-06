"""Zero-DB unit witnesses for #896: quiet-hours clock holding & release across
DST transitions, non-DST days, half-hour offsets, southern-hemisphere DST,
exact boundaries, and override/confession classes.

Every clock here is passed in; nothing reads the machine's clock or opens a
database.

Failure modes killed:
  (1) Spring-forward nonexistent window end (`22:00–02:30` on 2027-03-14 in
      America/Los_Angeles): a notice held at 01:55 PST was deferred to
      03:30 PDT (10:30Z) instead of 03:00 PDT (10:00Z), the first instant
      the campus clock reads 02:30 or later.
  (2) Spring-forward nonexistent window start (`02:30–07:00`, or fully
      skipped `02:15–02:45`): quiet start must snap to the jump instant
      (03:00 PDT), and a completely skipped window must hold nothing.
  (3) Fall-back quiet-hours lapse (`01:30–07:00` on 2026-11-01 in
      America/Los_Angeles): once quiet hours begin at 01:30 PDT (fold=0),
      the repeated hour at 01:00–01:29 PST (fold=1) must stay quiet rather
      than lapsing and sending routine notices mid-window.
  (4) Fall-back overnight window ending in the repeated hour (`21:00–01:55`):
      ends at 01:55 PDT (fold=0, 08:55Z) and must NOT re-enter quiet hours
      during 01:00–01:54 PST (fold=1).
  (5) Intra-zone PEP 495 fold comparison bug: passing local `fold=0` vs
      `fold=1` datetimes must compare on the UTC timeline, not naive wall
      time.
  (6) Boundary off-by-one (`start - 1s`, `start`, `end - 1s`, `end`,
      `end + 1s`), overnight vs same-day vs empty (`start == end`), UTC,
      half-hour offsets (`Asia/Kolkata`), southern-hemisphere DST
      (`Australia/Sydney`), and 30-minute DST (`Australia/Lord_Howe`).
  (7) Override/confession/safety-adjacent notices during DST quiet hours
      must still never be held (and confessions/safety/urgent/critical
      still fire in parallel).
"""
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.notify.cascade import (  # noqa: E402
    _in_quiet_hours,
    _next_window_end,
    plan_channels,
)

LA = "America/Los_Angeles"
SYDNEY = "Australia/Sydney"
LORD_HOWE = "Australia/Lord_Howe"
KOLKATA = "Asia/Kolkata"
WINDOW_MIN = 15


def _plan(*, now: datetime, quiet_hours: dict, tz: str | None = LA,
          urgency: str | None = "routine", safety_adjacent: bool = False,
          harm_correction: bool = False,
          channels=("sms", "email"),
          cascade_window_minutes: int = WINDOW_MIN):
    return {
        p.channel: p
        for p in plan_channels(
            urgency=urgency,
            safety_adjacent=safety_adjacent,
            channels=channels,
            tenant_timezone=tz,
            quiet_hours=quiet_hours,
            cascade_window_minutes=cascade_window_minutes,
            now=now,
            harm_correction=harm_correction,
        )
    }


class SpringForwardQuietHours(unittest.TestCase):
    """America/Los_Angeles 2027-03-14: 01:59:59 PST (-08:00) -> 03:00:00 PDT (-07:00) at 10:00Z."""

    def test_896_skipped_window_end_releases_at_jump_instant(self):
        quiet = {"start": "22:00", "end": "02:30"}
        held_at = datetime(2027, 3, 14, 9, 55, tzinfo=timezone.utc)   # 01:55 PST
        over_at = datetime(2027, 3, 14, 10, 0, tzinfo=timezone.utc)   # 03:00 PDT
        late_at = datetime(2027, 3, 14, 10, 5, tzinfo=timezone.utc)   # 03:05 PDT

        p_held = _plan(now=held_at, quiet_hours=quiet)
        self.assertEqual(p_held["sms"].deferred_until, over_at,
                         "01:55 PST must release at 03:00 PDT (10:00Z), not 03:30 PDT")
        self.assertEqual(p_held["email"].deferred_until,
                         over_at + timedelta(minutes=WINDOW_MIN))
        self.assertIn("released 2027-03-14T03:00:00-07:00", p_held["sms"].reason)

        # At 03:00 PDT exactly and at 03:05 PDT, the window is over.
        for instant in (over_at, late_at):
            with self.subTest(instant=instant.isoformat()):
                p_after = _plan(now=instant, quiet_hours=quiet)
                self.assertIsNone(p_after["sms"].deferred_until)
                self.assertEqual(p_after["email"].deferred_until,
                                 instant + timedelta(minutes=WINDOW_MIN))

    def test_skipped_window_end_boundaries_exact_seconds(self):
        quiet = {"start": "22:00", "end": "02:30"}
        jump = datetime(2027, 3, 14, 10, 0, 0, tzinfo=timezone.utc)  # 03:00:00 PDT
        just_before = jump - timedelta(seconds=1)                    # 01:59:59 PST
        just_after = jump + timedelta(seconds=1)                     # 03:00:01 PDT

        self.assertEqual(_plan(now=just_before, quiet_hours=quiet)["sms"].deferred_until, jump)
        self.assertIsNone(_plan(now=jump, quiet_hours=quiet)["sms"].deferred_until)
        self.assertIsNone(_plan(now=just_after, quiet_hours=quiet)["sms"].deferred_until)

    def test_skipped_exact_gap_start_0200_releases_at_0300_pdt(self):
        quiet = {"start": "22:00", "end": "02:00"}
        jump = datetime(2027, 3, 14, 10, 0, 0, tzinfo=timezone.utc)
        p = _plan(now=jump - timedelta(seconds=1), quiet_hours=quiet)
        self.assertEqual(p["sms"].deferred_until, jump)
        self.assertIsNone(_plan(now=jump, quiet_hours=quiet)["sms"].deferred_until)

    def test_skipped_window_start_begins_at_jump_instant(self):
        quiet = {"start": "02:30", "end": "07:00"}
        jump = datetime(2027, 3, 14, 10, 0, 0, tzinfo=timezone.utc)   # 03:00 PDT
        end_utc = datetime(2027, 3, 14, 14, 0, 0, tzinfo=timezone.utc)  # 07:00 PDT

        self.assertIsNone(_plan(now=jump - timedelta(seconds=1), quiet_hours=quiet)["sms"].deferred_until)
        self.assertEqual(_plan(now=jump, quiet_hours=quiet)["sms"].deferred_until, end_utc)
        self.assertIsNone(_plan(now=end_utc, quiet_hours=quiet)["sms"].deferred_until)

    def test_window_entirely_inside_skipped_hour_holds_nothing(self):
        quiet = {"start": "02:15", "end": "02:45"}
        jump = datetime(2027, 3, 14, 10, 0, 0, tzinfo=timezone.utc)
        for delta in (-300, -1, 0, 1, 300, 1800, 3600):
            instant = jump + timedelta(seconds=delta)
            with self.subTest(delta=delta):
                self.assertIsNone(_plan(now=instant, quiet_hours=quiet)["sms"].deferred_until)

    def test_normal_overnight_spanning_spring_forward(self):
        quiet = {"start": "21:00", "end": "08:00"}
        end_utc = datetime(2027, 3, 14, 15, 0, 0, tzinfo=timezone.utc)  # 08:00 PDT
        for instant in (
            datetime(2027, 3, 14, 5, 0, tzinfo=timezone.utc),   # 21:00 PST (start)
            datetime(2027, 3, 14, 9, 55, tzinfo=timezone.utc),  # 01:55 PST
            datetime(2027, 3, 14, 10, 5, tzinfo=timezone.utc),  # 03:05 PDT
            end_utc - timedelta(seconds=1),                     # 07:59:59 PDT
        ):
            with self.subTest(instant=instant.isoformat()):
                self.assertEqual(_plan(now=instant, quiet_hours=quiet)["sms"].deferred_until, end_utc)
        self.assertIsNone(_plan(now=end_utc, quiet_hours=quiet)["sms"].deferred_until)


class FallBackQuietHours(unittest.TestCase):
    """America/Los_Angeles 2026-11-01: 01:59:59 PDT (-07:00) -> 01:00:00 PST (-08:00) at 09:00Z."""

    def test_896_quiet_hours_once_begun_do_not_lapse_on_fall_back(self):
        quiet = {"start": "01:30", "end": "07:00"}
        start_utc = datetime(2026, 11, 1, 8, 30, 0, tzinfo=timezone.utc)  # 01:30 PDT (fold=0)
        end_utc = datetime(2026, 11, 1, 15, 0, 0, tzinfo=timezone.utc)    # 07:00 PST

        # Before first 01:30 PDT -> not quiet.
        self.assertIsNone(_plan(now=start_utc - timedelta(seconds=1), quiet_hours=quiet)["sms"].deferred_until)

        # Across fold=0 AND fold=1 until 07:00 PST -> continuously held until 07:00 PST.
        for instant in (
            start_utc,                                              # 01:30 PDT (fold=0)
            datetime(2026, 11, 1, 8, 45, tzinfo=timezone.utc),      # 01:45 PDT (fold=0)
            datetime(2026, 11, 1, 8, 59, 59, tzinfo=timezone.utc),  # 01:59:59 PDT (fold=0)
            datetime(2026, 11, 1, 9, 0, 0, tzinfo=timezone.utc),    # 01:00:00 PST (fold=1)
            datetime(2026, 11, 1, 9, 15, 0, tzinfo=timezone.utc),   # 01:15:00 PST (fold=1) — #896 mark 2
            datetime(2026, 11, 1, 9, 29, 59, tzinfo=timezone.utc),  # 01:29:59 PST (fold=1)
            datetime(2026, 11, 1, 9, 30, 0, tzinfo=timezone.utc),   # 01:30:00 PST (fold=1)
            end_utc - timedelta(seconds=1),                         # 06:59:59 PST
        ):
            with self.subTest(instant=instant.isoformat()):
                p = _plan(now=instant, quiet_hours=quiet)
                self.assertEqual(p["sms"].deferred_until, end_utc)
                self.assertEqual(p["email"].deferred_until,
                                 end_utc + timedelta(minutes=WINDOW_MIN))
                self.assertIn("released 2026-11-01T07:00:00-08:00", p["sms"].reason)

        # At 07:00 PST and after -> not quiet.
        self.assertIsNone(_plan(now=end_utc, quiet_hours=quiet)["sms"].deferred_until)
        self.assertIsNone(_plan(now=end_utc + timedelta(seconds=1), quiet_hours=quiet)["sms"].deferred_until)

    def test_local_fold0_vs_fold1_passed_directly_to_plan_and_helpers(self):
        tz = ZoneInfo(LA)
        quiet = {"start": "01:30", "end": "07:00"}
        before_start = datetime(2026, 11, 1, 1, 15, tzinfo=tz, fold=0)  # 08:15Z (PDT)
        after_fallback = datetime(2026, 11, 1, 1, 15, tzinfo=tz, fold=1)  # 09:15Z (PST)
        end_utc = datetime(2026, 11, 1, 15, 0, tzinfo=timezone.utc)

        self.assertFalse(_in_quiet_hours(before_start, quiet))
        self.assertTrue(_in_quiet_hours(after_fallback, quiet))
        self.assertEqual(_next_window_end(after_fallback, quiet).astimezone(timezone.utc), end_utc)

        self.assertIsNone(_plan(now=before_start, quiet_hours=quiet)["sms"].deferred_until)
        p_fold1 = _plan(now=after_fallback, quiet_hours=quiet)
        self.assertEqual(p_fold1["sms"].deferred_until.astimezone(timezone.utc), end_utc)

    def test_overnight_ending_in_repeated_hour_does_not_reenter_in_fold1(self):
        quiet = {"start": "21:00", "end": "01:55"}
        end_utc = datetime(2026, 11, 1, 8, 55, 0, tzinfo=timezone.utc)  # 01:55 PDT (fold=0)

        p_held = _plan(now=datetime(2026, 11, 1, 8, 50, tzinfo=timezone.utc), quiet_hours=quiet)
        self.assertEqual(p_held["sms"].deferred_until, end_utc)
        self.assertEqual(p_held["email"].deferred_until,
                         datetime(2026, 11, 1, 9, 10, tzinfo=timezone.utc))
        self.assertIn("released 2026-11-01T01:55:00-07:00", p_held["sms"].reason)

        # Once 01:55 PDT passes, the window is over and must NOT re-enter at 01:10 PST or 01:50 PST.
        for instant in (
            end_utc,                                               # 01:55 PDT
            datetime(2026, 11, 1, 9, 0, tzinfo=timezone.utc),      # 01:00 PST (fold=1)
            datetime(2026, 11, 1, 9, 10, tzinfo=timezone.utc),     # 01:10 PST (fold=1)
            datetime(2026, 11, 1, 9, 50, tzinfo=timezone.utc),     # 01:50 PST (fold=1)
            datetime(2026, 11, 1, 9, 55, tzinfo=timezone.utc),     # 01:55 PST (fold=1)
        ):
            with self.subTest(instant=instant.isoformat()):
                self.assertIsNone(_plan(now=instant, quiet_hours=quiet)["sms"].deferred_until)

    def test_same_day_both_bounds_in_repeated_hour(self):
        quiet = {"start": "01:15", "end": "01:45"}
        start_utc = datetime(2026, 11, 1, 8, 15, tzinfo=timezone.utc)  # 01:15 PDT
        end_utc = datetime(2026, 11, 1, 8, 45, tzinfo=timezone.utc)    # 01:45 PDT

        self.assertIsNone(_plan(now=start_utc - timedelta(seconds=1), quiet_hours=quiet)["sms"].deferred_until)
        self.assertEqual(_plan(now=start_utc, quiet_hours=quiet)["sms"].deferred_until, end_utc)
        self.assertIsNone(_plan(now=end_utc, quiet_hours=quiet)["sms"].deferred_until)
        # Does not repeat during fold=1 (01:30 PST = 09:30Z).
        self.assertIsNone(_plan(now=datetime(2026, 11, 1, 9, 30, tzinfo=timezone.utc),
                                quiet_hours=quiet)["sms"].deferred_until)

    def test_overnight_both_bounds_in_repeated_hour(self):
        quiet = {"start": "01:45", "end": "01:15"}
        prev_end = datetime(2026, 11, 1, 8, 15, tzinfo=timezone.utc)      # Nov 1 01:15 PDT
        curr_start = datetime(2026, 11, 1, 8, 45, tzinfo=timezone.utc)    # Nov 1 01:45 PDT
        next_end = datetime(2026, 11, 2, 9, 15, tzinfo=timezone.utc)      # Nov 2 01:15 PST

        self.assertEqual(_plan(now=prev_end - timedelta(seconds=1), quiet_hours=quiet)["sms"].deferred_until, prev_end)
        self.assertIsNone(_plan(now=prev_end, quiet_hours=quiet)["sms"].deferred_until)
        self.assertIsNone(_plan(now=curr_start - timedelta(seconds=1), quiet_hours=quiet)["sms"].deferred_until)
        # Once Nov 1's window starts at 01:45 PDT, it stays active through 01:10 PST and 01:30 PST until Nov 2 01:15 PST.
        for instant in (
            curr_start,
            datetime(2026, 11, 1, 9, 10, tzinfo=timezone.utc),  # 01:10 PST (fold=1)
            datetime(2026, 11, 1, 9, 30, tzinfo=timezone.utc),  # 01:30 PST (fold=1)
        ):
            with self.subTest(instant=instant.isoformat()):
                self.assertEqual(_plan(now=instant, quiet_hours=quiet)["sms"].deferred_until, next_end)

    def test_window_spanning_fall_back_uses_campus_end_clock(self):
        quiet = {"start": "01:00", "end": "02:30"}
        end_utc = datetime(2026, 11, 1, 10, 30, tzinfo=timezone.utc)  # 02:30 PST
        for instant in (
            datetime(2026, 11, 1, 8, 30, tzinfo=timezone.utc),  # 01:30 PDT (fold=0)
            datetime(2026, 11, 1, 9, 30, tzinfo=timezone.utc),  # 01:30 PST (fold=1)
        ):
            with self.subTest(instant=instant.isoformat()):
                self.assertEqual(_plan(now=instant, quiet_hours=quiet)["sms"].deferred_until, end_utc)
        self.assertIsNone(_plan(now=end_utc, quiet_hours=quiet)["sms"].deferred_until)


class ContiguityInvariantAcrossDST(unittest.TestCase):
    """Across every 5-minute tick of both DST transition nights, any held notice
    must stay continuously held until its exact release instant and be released
    the moment the campus clock reaches that instant."""

    def _assert_contiguous(self, tz_name: str, quiet: dict, start_utc: datetime, hours: int):
        step = timedelta(minutes=5)
        for i in range(hours * 12):
            t = start_utc + step * i
            p = _plan(now=t, quiet_hours=quiet, tz=tz_name)
            due = p["sms"].deferred_until
            if due is None:
                continue
            self.assertGreater(due, t)
            # Every intermediate step in (t, due) must stay held to the exact same release instant.
            probe = t + step
            while probe < due:
                p_mid = _plan(now=probe, quiet_hours=quiet, tz=tz_name)
                self.assertEqual(
                    p_mid["sms"].deferred_until, due,
                    f"lapsed or shifted at {probe.isoformat()} inside hold "
                    f"[{t.isoformat()}, {due.isoformat()})")
                probe += step
            # One second before release is still held to the exact same release instant.
            p_before = _plan(now=due - timedelta(seconds=1), quiet_hours=quiet, tz=tz_name)
            self.assertEqual(p_before["sms"].deferred_until, due,
                             f"lapsed before release {due.isoformat()} (from {t.isoformat()})")
            # At the release instant itself, a fresh routine notice goes out immediately.
            p_at = _plan(now=due, quiet_hours=quiet, tz=tz_name)
            self.assertIsNone(p_at["sms"].deferred_until,
                              f"still held at declared release {due.isoformat()} (from {t.isoformat()})")

    def test_spring_forward_contiguity_sweep(self):
        base = datetime(2027, 3, 14, 5, 0, tzinfo=timezone.utc)
        for quiet in (
            {"start": "22:00", "end": "02:30"},
            {"start": "22:00", "end": "02:00"},
            {"start": "02:30", "end": "07:00"},
            {"start": "02:15", "end": "02:45"},
            {"start": "21:00", "end": "08:00"},
        ):
            with self.subTest(quiet=quiet):
                self._assert_contiguous(LA, quiet, base, hours=12)

    def test_fall_back_contiguity_sweep(self):
        base = datetime(2026, 11, 1, 3, 0, tzinfo=timezone.utc)
        for quiet in (
            {"start": "01:30", "end": "07:00"},
            {"start": "21:00", "end": "01:55"},
            {"start": "01:15", "end": "01:45"},
            {"start": "01:00", "end": "02:30"},
            {"start": "21:00", "end": "08:00"},
        ):
            with self.subTest(quiet=quiet):
                self._assert_contiguous(LA, quiet, base, hours=14)


class NonDSTAndGlobalTimezones(unittest.TestCase):
    def test_non_dst_overnight_and_same_day_exact_boundaries(self):
        # 2026-08-07 in America/Los_Angeles (PDT, UTC-7)
        overnight = {"start": "21:00", "end": "08:00"}
        start_utc = datetime(2026, 8, 7, 4, 0, 0, tzinfo=timezone.utc)  # Aug 6 21:00 PDT
        end_utc = datetime(2026, 8, 7, 15, 0, 0, tzinfo=timezone.utc)   # Aug 7 08:00 PDT
        self.assertIsNone(_plan(now=start_utc - timedelta(seconds=1), quiet_hours=overnight)["sms"].deferred_until)
        self.assertEqual(_plan(now=start_utc, quiet_hours=overnight)["sms"].deferred_until, end_utc)
        self.assertEqual(_plan(now=start_utc + timedelta(seconds=1), quiet_hours=overnight)["sms"].deferred_until, end_utc)
        self.assertEqual(_plan(now=end_utc - timedelta(seconds=1), quiet_hours=overnight)["sms"].deferred_until, end_utc)
        self.assertIsNone(_plan(now=end_utc, quiet_hours=overnight)["sms"].deferred_until)
        self.assertIsNone(_plan(now=end_utc + timedelta(seconds=1), quiet_hours=overnight)["sms"].deferred_until)

        same_day = {"start": "13:00", "end": "15:00"}
        sd_start = datetime(2026, 8, 7, 20, 0, 0, tzinfo=timezone.utc)  # 13:00 PDT
        sd_end = datetime(2026, 8, 7, 22, 0, 0, tzinfo=timezone.utc)    # 15:00 PDT
        self.assertIsNone(_plan(now=sd_start - timedelta(seconds=1), quiet_hours=same_day)["sms"].deferred_until)
        self.assertEqual(_plan(now=sd_start, quiet_hours=same_day)["sms"].deferred_until, sd_end)
        self.assertEqual(_plan(now=sd_end - timedelta(seconds=1), quiet_hours=same_day)["sms"].deferred_until, sd_end)
        self.assertIsNone(_plan(now=sd_end, quiet_hours=same_day)["sms"].deferred_until)
        self.assertIsNone(_plan(now=sd_end + timedelta(seconds=1), quiet_hours=same_day)["sms"].deferred_until)

    def test_empty_equal_start_and_end_never_holds(self):
        quiet = {"start": "08:00", "end": "08:00"}
        at = datetime(2026, 8, 7, 15, 0, 0, tzinfo=timezone.utc)  # 08:00 PDT
        for delta in (-1, 0, 1):
            self.assertIsNone(_plan(now=at + timedelta(seconds=delta), quiet_hours=quiet)["sms"].deferred_until)

    def test_utc_timezone_boundaries(self):
        quiet = {"start": "22:00", "end": "06:00"}
        start_utc = datetime(2026, 8, 7, 22, 0, 0, tzinfo=timezone.utc)
        end_utc = datetime(2026, 8, 8, 6, 0, 0, tzinfo=timezone.utc)
        self.assertIsNone(_plan(now=start_utc - timedelta(seconds=1), quiet_hours=quiet, tz="UTC")["sms"].deferred_until)
        self.assertEqual(_plan(now=start_utc, quiet_hours=quiet, tz="UTC")["sms"].deferred_until, end_utc)
        self.assertEqual(_plan(now=end_utc - timedelta(seconds=1), quiet_hours=quiet, tz="UTC")["sms"].deferred_until, end_utc)
        self.assertIsNone(_plan(now=end_utc, quiet_hours=quiet, tz="UTC")["sms"].deferred_until)

    def test_half_hour_offset_asia_kolkata(self):
        # Asia/Kolkata is UTC+05:30 year-round.
        quiet = {"start": "22:00", "end": "07:00"}
        start_utc = datetime(2026, 8, 7, 16, 30, 0, tzinfo=timezone.utc)  # 22:00 IST
        end_utc = datetime(2026, 8, 8, 1, 30, 0, tzinfo=timezone.utc)     # 07:00 IST
        self.assertIsNone(_plan(now=start_utc - timedelta(seconds=1), quiet_hours=quiet, tz=KOLKATA)["sms"].deferred_until)
        p = _plan(now=start_utc, quiet_hours=quiet, tz=KOLKATA)
        self.assertEqual(p["sms"].deferred_until, end_utc)
        self.assertIn("released 2026-08-08T07:00:00+05:30", p["sms"].reason)
        self.assertEqual(_plan(now=end_utc - timedelta(seconds=1), quiet_hours=quiet, tz=KOLKATA)["sms"].deferred_until, end_utc)
        self.assertIsNone(_plan(now=end_utc, quiet_hours=quiet, tz=KOLKATA)["sms"].deferred_until)

    def test_southern_hemisphere_sydney_spring_forward_and_fall_back(self):
        # Spring forward: 2026-10-04 01:59:59+10:00 -> 03:00:00+11:00 at 2026-10-03T16:00:00Z.
        sf_quiet = {"start": "22:00", "end": "02:30"}
        sf_held = datetime(2026, 10, 3, 15, 55, tzinfo=timezone.utc)   # 01:55 AEST
        sf_jump = datetime(2026, 10, 3, 16, 0, tzinfo=timezone.utc)    # 03:00 AEDT
        p_sf = _plan(now=sf_held, quiet_hours=sf_quiet, tz=SYDNEY)
        self.assertEqual(p_sf["sms"].deferred_until, sf_jump)
        self.assertIn("released 2026-10-04T03:00:00+11:00", p_sf["sms"].reason)
        self.assertIsNone(_plan(now=sf_jump, quiet_hours=sf_quiet, tz=SYDNEY)["sms"].deferred_until)

        # Fall back: 2027-04-04 02:59:59+11:00 -> 02:00:00+10:00 at 2027-04-03T16:00:00Z.
        fb_quiet = {"start": "02:30", "end": "07:00"}
        fb_first = datetime(2027, 4, 3, 15, 45, tzinfo=timezone.utc)   # 02:45 AEDT (fold=0)
        fb_repeat = datetime(2027, 4, 3, 16, 15, tzinfo=timezone.utc)  # 02:15 AEST (fold=1)
        fb_end = datetime(2027, 4, 3, 21, 0, tzinfo=timezone.utc)      # 07:00 AEST
        self.assertEqual(_plan(now=fb_first, quiet_hours=fb_quiet, tz=SYDNEY)["sms"].deferred_until, fb_end)
        self.assertEqual(_plan(now=fb_repeat, quiet_hours=fb_quiet, tz=SYDNEY)["sms"].deferred_until, fb_end)
        self.assertIsNone(_plan(now=fb_end, quiet_hours=fb_quiet, tz=SYDNEY)["sms"].deferred_until)

    def test_thirty_minute_dst_lord_howe_spring_forward(self):
        # Australia/Lord_Howe jumps +30m: 2026-10-04 01:59:59+10:30 -> 02:30:00+11:00 at 2026-10-03T15:30:00Z.
        quiet = {"start": "22:00", "end": "02:15"}
        held_at = datetime(2026, 10, 3, 15, 25, tzinfo=timezone.utc)  # 01:55 +10:30
        jump_at = datetime(2026, 10, 3, 15, 30, tzinfo=timezone.utc)  # 02:30 +11:00
        p = _plan(now=held_at, quiet_hours=quiet, tz=LORD_HOWE)
        self.assertEqual(p["sms"].deferred_until, jump_at)
        self.assertIn("released 2026-10-04T02:30:00+11:00", p["sms"].reason)
        self.assertIsNone(_plan(now=jump_at, quiet_hours=quiet, tz=LORD_HOWE)["sms"].deferred_until)


class OverridesAndConfessionsDuringDST(unittest.TestCase):
    """Overriding classes, safety-adjacent notices, and harm_correction confessions
    must NEVER be held during spring-forward or fall-back quiet hours."""

    DST_QUIET_INSTANTS = (
        ("spring-forward 01:55 PST", datetime(2027, 3, 14, 9, 55, tzinfo=timezone.utc), {"start": "22:00", "end": "02:30"}),
        ("fall-back fold=0 01:45 PDT", datetime(2026, 11, 1, 8, 45, tzinfo=timezone.utc), {"start": "01:30", "end": "07:00"}),
        ("fall-back fold=1 01:15 PST", datetime(2026, 11, 1, 9, 15, tzinfo=timezone.utc), {"start": "01:30", "end": "07:00"}),
    )

    def test_confession_and_safety_and_urgent_go_parallel_immediately_during_dst(self):
        for label, now, quiet in self.DST_QUIET_INSTANTS:
            # Control: ordinary routine notice IS held at every instant.
            self.assertIsNotNone(_plan(now=now, quiet_hours=quiet)["sms"].deferred_until, label)
            for case, kw in (
                ("harm_correction", dict(urgency="routine", harm_correction=True)),
                ("safety_adjacent", dict(urgency="routine", safety_adjacent=True)),
                ("urgent", dict(urgency="urgent")),
                ("critical", dict(urgency="critical")),
            ):
                with self.subTest(label=label, case=case):
                    p = _plan(now=now, quiet_hours=quiet, **kw)
                    for ch in ("sms", "email"):
                        self.assertFalse(p[ch].refused)
                        self.assertIsNone(p[ch].deferred_until)

    def test_elevated_and_unclassified_override_dst_window_and_cascade(self):
        for label, now, quiet in self.DST_QUIET_INSTANTS:
            with self.subTest(label=label, urgency="elevated"):
                p = _plan(now=now, quiet_hours=quiet, urgency="elevated")
                self.assertIsNone(p["sms"].deferred_until)
                self.assertEqual(p["email"].deferred_until, now + timedelta(minutes=WINDOW_MIN))
            with self.subTest(label=label, urgency=None):
                p = _plan(now=now, quiet_hours=quiet, urgency=None)
                self.assertIsNone(p["sms"].deferred_until)
                self.assertIn("unclassified", (p["sms"].reason or "").lower())
                self.assertEqual(p["email"].deferred_until, now + timedelta(minutes=WINDOW_MIN))

    def test_missing_timezone_still_refuses_routine_and_allows_confession_during_dst(self):
        _, now, quiet = self.DST_QUIET_INSTANTS[2]
        refused = _plan(now=now, quiet_hours=quiet, tz=None, urgency="routine")
        self.assertTrue(refused["sms"].refused)
        confession = _plan(now=now, quiet_hours=quiet, tz=None, urgency="routine", harm_correction=True)
        self.assertFalse(confession["sms"].refused)
        self.assertIsNone(confession["sms"].deferred_until)


if __name__ == "__main__":
    unittest.main()
