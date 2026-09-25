"""R-3 — THE CAMPUS WINDOW's clock (ruled 2026-08-28: "Prep + on-call
page"). The vocabulary was ratified in 0032; the token for NOW lived
nowhere, and organ 6 reported `unconfigured` forever. These witnesses
hold the clock to the ruling: his numbers, the tenant's own timezone,
and unconfigured HONESTY on every missing fact."""
import pathlib
import sys
import unittest
from datetime import datetime, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.window import assemble_window  # noqa: E402

#: this module's own campus.
T = "00000000-0000-4000-8000-0000000000f3"


class CampusWindow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic, timezone) VALUES (%s, 'window-campus', "
                "'Window Campus', true, 'America/New_York') "
                "ON CONFLICT (tenant_id) DO NOTHING", (T,))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _clock(self):
        window_at, reason = assemble_window(self.conn, tenant_id=T)
        self.assertIsNone(reason)
        return window_at

    def test_HIS_numbers_on_the_TENANTS_OWN_clock(self):
        """08:00–18:00 tenant-local: both boundaries, both sides, in a
        timezone where local ≠ UTC — a UTC-read clock would misfile
        every one of these."""
        w = self._clock()
        # 2026-09-02 is a Wednesday. 12:00 UTC = 08:00 New York (EDT).
        self.assertEqual(
            w(datetime(2026, 9, 2, 12, 0, tzinfo=timezone.utc)),
            "business_hours", "08:00 local opens the window")
        self.assertEqual(
            w(datetime(2026, 9, 2, 11, 59, tzinfo=timezone.utc)),
            "after_hours", "07:59 local is before opening")
        # 22:00 UTC = 18:00 New York — the close is EXCLUSIVE.
        self.assertEqual(
            w(datetime(2026, 9, 2, 22, 0, tzinfo=timezone.utc)),
            "after_hours", "18:00 local has closed")
        self.assertEqual(
            w(datetime(2026, 9, 2, 21, 59, tzinfo=timezone.utc)),
            "business_hours", "17:59 local still answers")

    def test_the_WEEKEND_is_after_hours(self):
        """The ratified row says weekdays — 2026-09-05 is a Saturday,
        noon local."""
        w = self._clock()
        self.assertEqual(
            w(datetime(2026, 9, 5, 16, 0, tzinfo=timezone.utc)),
            "after_hours")

    def test_EVERY_DAY_answers_the_weekend_when_ratified(self):
        """The arm's second days word (#4: it was zero-covered headroom).
        A row change is its own ratification act; this drives the
        modeled branch and restores the ruled row after."""
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.send_policy SET value = "
                        "jsonb_set(value, '{days}', '\"every_day\"') "
                        "WHERE policy_key = 'campus_window'")
        try:
            w = self._clock()
            self.assertEqual(
                w(datetime(2026, 9, 5, 16, 0, tzinfo=timezone.utc)),
                "business_hours",
                "an every_day campus answers Saturday noon")
        finally:
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.send_policy SET value = "
                            "jsonb_set(value, '{days}', '\"weekdays\"') "
                            "WHERE policy_key = 'campus_window'")

    def test_a_NAIVE_datetime_is_refused_not_misread(self):
        """The host's clock must never silently replace the campus's."""
        w = self._clock()
        with self.assertRaises(ValueError):
            w(datetime(2026, 9, 2, 12, 0))

    def test_a_NEVER_OPEN_window_is_unconfigured_LOUDLY(self):
        """close <= open would be silent permanent after_hours; the
        clock refuses with the reason instead. Restores the ruled row."""
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.send_policy SET value = "
                        "jsonb_set(value, '{close_local}', '\"08:00\"') "
                        "WHERE policy_key = 'campus_window'")
        try:
            window_at, reason = assemble_window(self.conn, tenant_id=T)
            self.assertIsNone(window_at)
            self.assertIn("never opens", reason)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.send_policy SET value = "
                            "jsonb_set(value, '{close_local}', "
                            "'\"18:00\"') "
                            "WHERE policy_key = 'campus_window'")

    def test_NO_TIMEZONE_is_unconfigured_NOT_a_guessed_clock(self):
        """Q-31's refusal, applied: a campus without its timezone gets
        None-with-the-reason, and organ 6 says `unconfigured` aloud."""
        tz_less = "00000000-0000-4000-8000-0000000000f4"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, 'tzless-campus', 'Tzless Campus', "
                "true) ON CONFLICT (tenant_id) DO NOTHING", (tz_less,))
        window_at, reason = assemble_window(self.conn, tenant_id=tz_less)
        self.assertIsNone(window_at)
        # "no timezone", not "timezone": the zone-read refusal's sentence
        # also says "timezone", so the one word alone let a campus with NO
        # timezone pass as one with an UNREADABLE one (INV-4541 §3, σ 083;
        # strengthened 2026-09-25 by the deletion batch).
        self.assertIn("no timezone", reason)


if __name__ == "__main__":
    unittest.main()
