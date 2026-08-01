# G-13 leg 2 · THE STANDING DRAIN WORKER. RED-FIRST.
#
# What this pins: the standing drain is the half of §5.0 step 4 the
# ARRIVAL PATH CANNOT BE. The opportunistic drain in `submit_report`
# only runs when a member arrives, so a flood that STOPS leaves the
# queue full with nobody to empty it — while the surface has already
# promised those reporters "received, it will be picked up". The door's
# F1 named the shape once: a queue with no drainer is a dropped intake
# wearing a receipt. This closes the other half of it.
#
# And the law the worker must not break, which is why it is not simply
# "drain everything": the §5.0 step 4 limit exists because unbounded
# `unverified` intake × per-tripwire handoff-with-human-confirmation is
# a DoS on the campus safety desk (SEC-5). A worker that empties the
# queue at full speed lands the whole flood on the desk anyway — it
# would MOVE the flood, not damp it.
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.intake import worker  # noqa: E402
from packages.spine.intake.damper import ADMISSION, submit_report  # noqa: E402

T = db_util.TENANT
CAP = ADMISSION["unverified_per_window"]


class DrainWorkerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        with self.conn.cursor() as cur:
            for t in ("spine.intake_overflow", "spine.staging_quarantine",
                      "spine.event_staging", "spine.reports",
                      "spine.dek_registry", "spine.cards"):
                cur.execute(f"DELETE FROM {t}")

    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchone()[0]

    def _submit(self, text):
        return submit_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref="member-a@example.edu",
            verification_tier="unverified", content_text=text,
            provenance={"source": "member_web", "chain": "direct"})

    def _flood(self, n):
        """A real flood through the real door — not hand-built rows."""
        for i in range(n):
            self._submit(f"Flood {i}")
        return self._q("SELECT count(*) FROM spine.intake_overflow")

    def _roll_the_window(self):
        """Age every landed report out of the window.

        The window is 60 real seconds; a test that slept through it
        would add a minute to the suite for nothing. Moving the
        RECEIPTS backwards is the same arithmetic from the damper's
        point of view — it reads `received_at > now() - window`.
        """
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.reports SET received_at = "
                        "received_at - make_interval(secs => %s)",
                        (ADMISSION["window_seconds"] * 5,))

    # ── the gap this leg exists to close ──────────────────────────────
    def test_a_standing_tick_drains_a_queue_no_arrival_would_touch(self):
        queued = self._flood(CAP * 3)
        self.assertGreater(queued, 0, "the flood must actually queue")
        self._roll_the_window()
        # NOBODY ARRIVES. Before this leg, nothing in the system would
        # ever touch these rows again.
        out = worker.drain_tick(self.conn, tenant_id=T)
        self.assertGreater(out["drained"], 0)
        self.assertLess(
            self._q("SELECT count(*) FROM spine.intake_overflow"), queued,
            "the standing tick drained without a member arriving")

    # ── the law: rate, not speed ──────────────────────────────────────
    def test_a_tick_with_a_full_window_lands_nothing(self):
        # THE load-bearing test of this leg. The window is full of the
        # flood's own landings; a tick must add nothing to the desk's
        # load, however deep the queue is.
        queued = self._flood(CAP * 3)
        before = self._q("SELECT count(*) FROM spine.reports")
        out = worker.drain_tick(self.conn, tenant_id=T)
        self.assertEqual(out["drained"], 0,
                         "the worker drained INTO a full window — it "
                         "would move the flood onto the safety desk, "
                         "not damp it")
        self.assertEqual(self._q("SELECT count(*) FROM spine.reports"),
                         before)
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.intake_overflow"), queued,
            "and nothing was lost while it refused to drain")

    def test_one_tick_never_lands_more_than_the_cap(self):
        # The budget is self-closing — a drained submission lands as an
        # `unverified` report and counts against the very window the
        # next read sees — but "self-closing" is a claim, so it is
        # measured rather than trusted.
        self._flood(CAP * 4)
        self._roll_the_window()
        worker.drain_tick(self.conn, tenant_id=T)
        in_window = self._q(
            "SELECT count(*) FROM spine.reports WHERE verification_tier = "
            "'unverified' AND received_at > now() - make_interval(secs => %s)",
            ADMISSION["window_seconds"])
        self.assertLessEqual(in_window, CAP,
                             f"{in_window} landed inside one window of "
                             f"cap {CAP} — the desk's rate law broke")

    def test_the_queue_empties_as_the_window_rolls(self):
        # The promise the surface makes to a queued reporter is that the
        # report WILL be picked up. Over enough rolled windows, it is.
        queued = self._flood(CAP * 3)
        for _ in range(10):
            self._roll_the_window()
            worker.drain_tick(self.conn, tenant_id=T)
            if self._q("SELECT count(*) FROM spine.intake_overflow") == 0:
                break
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.intake_overflow"), 0,
            f"{queued} queued reports never landed")
        self.assertIsNone(worker.damper.overflow_age_seconds(
            self.conn, tenant_id=T))

    # ── the failure modes ─────────────────────────────────────────────
    def test_poison_in_the_queue_never_stops_the_tick(self):
        self._flood(CAP + 2)
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, "
                "priority) VALUES (%s, %s, 'normal')",
                (T, '{"source_channel": "member_web"}'))  # no content
        self._roll_the_window()
        out = worker.drain_tick(self.conn, tenant_id=T)
        self.assertGreater(out["drained"], 0,
                           "one bad row stopped the whole standing drain")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.staging_quarantine"), 1)

    def test_a_tick_on_an_empty_queue_is_a_noop(self):
        out = worker.drain_tick(self.conn, tenant_id=T)
        self.assertEqual(out, {"drained": 0, "budget": 0,
                               "age_seconds": None})


if __name__ == "__main__":
    unittest.main()
