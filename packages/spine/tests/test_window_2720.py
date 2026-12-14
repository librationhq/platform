"""Regression witnesses for #2720: `window.py` `window_at()` boundary
`OverflowError` and non-`datetime` `AttributeError` / naive `tzinfo` handling.

Zero-DB unit tests driving `assemble_window()` and its returned `window_at()`
through their public entrypoints.
"""
from __future__ import annotations

import pathlib
import sys
import unittest
from datetime import date, datetime, timedelta, timezone, tzinfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.window import assemble_window  # noqa: E402

TENANT_ID = "00000000-0000-4000-8000-000000002720"
DEFAULT_POLICY = {
    "open_local": "08:00",
    "close_local": "18:00",
    "days": "weekdays",
}


class _FakeCursor:
    def __init__(self, rows):
        self._rows = list(rows)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, _sql, _params=None):
        return None

    def fetchone(self):
        return self._rows.pop(0) if self._rows else None


class _FakeConn:
    def __init__(self, tz_name, policy=DEFAULT_POLICY, *, has_policy=True):
        self._tz_name = tz_name
        self._policy = policy
        self._has_policy = has_policy

    def cursor(self):
        rows = [(self._tz_name,)]
        if self._has_policy:
            rows.append((self._policy,))
        return _FakeCursor(rows)


class _NullOffsetTz(tzinfo):
    """Custom tzinfo whose utcoffset() returns None (naive per Python docs)."""

    def utcoffset(self, dt):
        return None

    def dst(self, dt):
        return None

    def tzname(self, dt):
        return "NULL"


class _OverflowOffsetTz(tzinfo):
    """Custom tzinfo whose utcoffset() raises OverflowError."""

    def utcoffset(self, dt):
        raise OverflowError("offset computation overflow")

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "OVF"


class _DuckDatetime:
    """Non-datetime object with a tzinfo attribute."""

    tzinfo = timezone.utc

    def utcoffset(self):
        return timedelta(0)

    def astimezone(self, tz):
        return datetime(2026, 8, 4, 14, 0, tzinfo=tz)


def _build_clock(tz_name="America/New_York", policy=DEFAULT_POLICY):
    window_at, reason = assemble_window(
        _FakeConn(tz_name, policy), tenant_id=TENANT_ID)
    assert reason is None, f"unexpected unconfigured reason: {reason}"
    assert window_at is not None
    return window_at


class TestWindowAtInputValidation(unittest.TestCase):
    """Non-datetime and naive inputs must raise ValueError, never AttributeError
    or silent host-clock fallback."""

    def test_non_datetime_inputs_raise_value_error(self):
        window_at = _build_clock("America/New_York")
        bad_inputs = [
            None,
            date(2026, 8, 4),
            "2026-08-04T12:00:00Z",
            42,
            0,
            True,
            3.14,
            {"year": 2026},
            _DuckDatetime(),
        ]
        for bad in bad_inputs:
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(ValueError):
                    window_at(bad)

    def test_error_message_does_not_reflect_untrusted_input(self):
        window_at = _build_clock("America/New_York")
        sentinel = "UNTRUSTED-SENTINEL-TOKEN-example.edu"
        with self.assertRaises(ValueError) as ctx:
            window_at(sentinel)
        self.assertNotIn(sentinel, str(ctx.exception))

    def test_naive_datetime_raises_value_error(self):
        window_at = _build_clock("America/New_York")
        with self.assertRaises(ValueError):
            window_at(datetime(2026, 8, 4, 12, 0))

    def test_custom_tzinfo_returning_none_offset_raises_value_error(self):
        window_at = _build_clock("America/New_York")
        dt = datetime(2026, 8, 4, 12, 0, tzinfo=_NullOffsetTz())
        with self.assertRaises(ValueError):
            window_at(dt)

    def test_custom_tzinfo_raising_overflow_raises_value_error(self):
        window_at = _build_clock("America/New_York")
        dt = datetime(2026, 8, 4, 12, 0, tzinfo=_OverflowOffsetTz())
        with self.assertRaises(ValueError) as ctx:
            window_at(dt)
        self.assertIsInstance(ctx.exception.__cause__, OverflowError)


class TestWindowAtBoundaryOverflow(unittest.TestCase):
    """Aware boundary datetimes near datetime.min / datetime.max that
    overflow when converted to the tenant timezone must raise ValueError."""

    def test_utc_min_with_negative_offset_timezone_raises_value_error(self):
        window_at = _build_clock("America/New_York")
        dt = datetime(1, 1, 1, 0, 0, tzinfo=timezone.utc)
        with self.assertRaises(ValueError) as ctx:
            window_at(dt)
        self.assertIsInstance(ctx.exception.__cause__, OverflowError)

    def test_utc_max_with_positive_offset_timezone_raises_value_error(self):
        window_at = _build_clock("Asia/Kolkata")
        dt = datetime(9999, 12, 31, 23, 0, tzinfo=timezone.utc)
        with self.assertRaises(ValueError) as ctx:
            window_at(dt)
        self.assertIsInstance(ctx.exception.__cause__, OverflowError)

    def test_non_utc_boundary_datetimes_overflowing_utc_raise_value_error(self):
        window_at_utc = _build_clock("UTC")
        low = datetime(1, 1, 1, 0, 0, tzinfo=timezone(timedelta(hours=5)))
        high = datetime(9999, 12, 31, 23, 0,
                        tzinfo=timezone(timedelta(hours=-5)))
        for dt in (low, high):
            with self.subTest(dt=dt.isoformat()):
                with self.assertRaises(ValueError) as ctx:
                    window_at_utc(dt)
                self.assertIsInstance(ctx.exception.__cause__, OverflowError)

    def test_representable_near_boundary_datetimes_succeed(self):
        ny = _build_clock("America/New_York")
        kolkata = _build_clock("Asia/Kolkata")
        utc = _build_clock("UTC")
        # 0001-01-01 06:00 UTC -> 0001-01-01 ~01:04 LMT in NY (valid, after hours)
        self.assertEqual(
            ny(datetime(1, 1, 1, 6, 0, tzinfo=timezone.utc)),
            "after_hours",
        )
        # 9999-12-31 18:00 UTC -> 9999-12-31 23:30 IST in Kolkata (valid, after hours)
        self.assertEqual(
            kolkata(datetime(9999, 12, 31, 18, 0, tzinfo=timezone.utc)),
            "after_hours",
        )
        # Zero-offset UTC tenant accepts both exact UTC boundaries cleanly.
        self.assertEqual(
            utc(datetime(1, 1, 1, 0, 0, tzinfo=timezone.utc)),
            "after_hours",
        )
        self.assertEqual(
            utc(datetime(9999, 12, 31, 23, 59, 59, 999999, tzinfo=timezone.utc)),
            "after_hours",
        )


class TestWindowAtPositiveControls(unittest.TestCase):
    """Lawful positive controls: DST transitions, UTC-midnight rollover,
    weekends vs every_day, and non-UTC aware inputs."""

    def test_dst_spring_forward_and_fall_back_in_new_york(self):
        ny = _build_clock("America/New_York")
        # Spring forward 2026-03-08: Monday 2026-03-09 is EDT (UTC-4).
        # 08:00 EDT == 12:00 UTC; 18:00 EDT == 22:00 UTC.
        self.assertEqual(
            ny(datetime(2026, 3, 9, 11, 59, tzinfo=timezone.utc)),
            "after_hours",
        )
        self.assertEqual(
            ny(datetime(2026, 3, 9, 12, 0, tzinfo=timezone.utc)),
            "business_hours",
        )
        self.assertEqual(
            ny(datetime(2026, 3, 9, 21, 59, tzinfo=timezone.utc)),
            "business_hours",
        )
        self.assertEqual(
            ny(datetime(2026, 3, 9, 22, 0, tzinfo=timezone.utc)),
            "after_hours",
        )
        # Fall back 2026-11-01: Monday 2026-11-02 is EST (UTC-5).
        # 08:00 EST == 13:00 UTC; 18:00 EST == 23:00 UTC.
        self.assertEqual(
            ny(datetime(2026, 11, 2, 12, 59, tzinfo=timezone.utc)),
            "after_hours",
        )
        self.assertEqual(
            ny(datetime(2026, 11, 2, 13, 0, tzinfo=timezone.utc)),
            "business_hours",
        )
        self.assertEqual(
            ny(datetime(2026, 11, 2, 22, 59, tzinfo=timezone.utc)),
            "business_hours",
        )
        self.assertEqual(
            ny(datetime(2026, 11, 2, 23, 0, tzinfo=timezone.utc)),
            "after_hours",
        )

    def test_utc_midnight_rollover_uses_tenant_local_day_and_hour(self):
        # Asia/Tokyo is UTC+9. Sunday 2026-09-06 23:00 UTC is Monday 08:00 JST.
        tokyo = _build_clock("Asia/Tokyo")
        self.assertEqual(
            tokyo(datetime(2026, 9, 6, 22, 59, tzinfo=timezone.utc)),
            "after_hours",
        )
        self.assertEqual(
            tokyo(datetime(2026, 9, 6, 23, 0, tzinfo=timezone.utc)),
            "business_hours",
        )
        # America/New_York Saturday 2026-09-05 01:00 UTC is Friday 21:00 EDT.
        ny = _build_clock("America/New_York")
        self.assertEqual(
            ny(datetime(2026, 9, 5, 1, 0, tzinfo=timezone.utc)),
            "after_hours",
        )

    def test_weekend_windows_weekdays_vs_every_day(self):
        # Saturday 2026-09-05 16:00 UTC == Saturday 12:00 EDT.
        sat_noon = datetime(2026, 9, 5, 16, 0, tzinfo=timezone.utc)
        sat_late = datetime(2026, 9, 5, 22, 0, tzinfo=timezone.utc)
        weekdays_clock = _build_clock("America/New_York", DEFAULT_POLICY)
        every_day_clock = _build_clock(
            "America/New_York",
            {"open_local": "08:00", "close_local": "18:00", "days": "every_day"},
        )
        self.assertEqual(weekdays_clock(sat_noon), "after_hours")
        self.assertEqual(every_day_clock(sat_noon), "business_hours")
        self.assertEqual(every_day_clock(sat_late), "after_hours")

    def test_non_utc_aware_input_converts_to_tenant_clock(self):
        ny = _build_clock("America/New_York")
        # Wednesday 2026-09-02 14:00+02:00 == 12:00 UTC == 08:00 EDT.
        plus2 = timezone(timedelta(hours=2))
        self.assertEqual(
            ny(datetime(2026, 9, 2, 14, 0, tzinfo=plus2)),
            "business_hours",
        )
        self.assertEqual(
            ny(datetime(2026, 9, 2, 13, 59, tzinfo=plus2)),
            "after_hours",
        )


class TestAssembleWindowValidation(unittest.TestCase):
    """Malformed timezone or policy inputs to assemble_window stay
    unconfigured-honest `(None, reason)` rather than crashing."""

    def test_missing_vs_non_str_tz_name_returns_unconfigured(self):
        for missing_tz in (None, ""):
            with self.subTest(missing_tz=missing_tz):
                window_at, reason = assemble_window(
                    _FakeConn(missing_tz), tenant_id=TENANT_ID)
                self.assertIsNone(window_at)
                self.assertIn("no timezone", reason)
        for bad_tz in (123, False, ["America/New_York"]):
            with self.subTest(bad_tz=bad_tz):
                window_at, reason = assemble_window(
                    _FakeConn(bad_tz), tenant_id=TENANT_ID)
                self.assertIsNone(window_at)
                self.assertIn("not an IANA zone", reason)

    def test_json_string_policy_row_assembles_cleanly(self):
        raw = '{"open_local": "08:00", "close_local": "18:00", "days": "weekdays"}'
        window_at, reason = assemble_window(
            _FakeConn("America/New_York", raw), tenant_id=TENANT_ID)
        self.assertIsNone(reason)
        self.assertEqual(
            window_at(datetime(2026, 9, 2, 12, 0, tzinfo=timezone.utc)),
            "business_hours",
        )

    def test_malformed_policy_rows_return_unconfigured(self):
        bad_policies = [
            None,
            "{not valid json",
            '["08:00", "18:00"]',
            {"open_local": 800, "close_local": "18:00", "days": "weekdays"},
            {"open_local": "25:00", "close_local": "18:00", "days": "weekdays"},
            {"open_local": "08:00+00:00", "close_local": "18:00+00:00",
             "days": "weekdays"},
            {"open_local": "08:00", "close_local": "18:00", "days": "daily"},
            {"open_local": "18:00", "close_local": "08:00", "days": "weekdays"},
        ]
        for bad_policy in bad_policies:
            with self.subTest(bad_policy=bad_policy):
                window_at, reason = assemble_window(
                    _FakeConn("America/New_York", bad_policy),
                    tenant_id=TENANT_ID,
                )
                self.assertIsNone(window_at)
                self.assertIsInstance(reason, str)
                self.assertTrue(reason)


if __name__ == "__main__":
    unittest.main()
