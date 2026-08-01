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

    def _in_window(self) -> int:
        """Unverified reports inside the live window, all channels."""
        return self._q(
            "SELECT count(*) FROM spine.reports WHERE verification_tier = "
            "'unverified' AND received_at > now() - make_interval(secs => %s)",
            ADMISSION["window_seconds"])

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
                "source_channel, priority) "
                "VALUES (%s, %s, 'member_web', 'normal')",
                (T, '{"source_channel": "member_web"}'))  # no content
        self._roll_the_window()
        out = worker.drain_tick(self.conn, tenant_id=T)
        self.assertGreater(out["drained"], 0,
                           "one bad row stopped the whole standing drain")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.staging_quarantine"), 1)

    def test_a_tick_on_an_empty_queue_is_a_noop(self):
        # Asserts the FIELDS, not an exact dict: this is the only
        # witness of the return shape, and an exact-dict assertion made
        # it fail for the wrong reason the moment a key was renamed —
        # noise that teaches a reader to edit the test rather than read
        # it.
        out = worker.drain_tick(self.conn, tenant_id=T)
        self.assertEqual(out["drained"], 0)
        self.assertIsNone(out["age_seconds"])
        self.assertIn("swept", out)

    # ── the three the FIRST version passed while breaking the cap ─────
    #
    # Everything above was green while a tick landed 120 reports against
    # a cap of 20 (six queued channels), and 80 against 20 (four
    # concurrent ticks). Both bugs were invisible because every test
    # here ran ONE channel, ONE thread, and a window that was either
    # completely full or completely empty. These are the witnesses that
    # would have caught them.

    def test_no_channel_exceeds_its_cap_when_several_are_queued(self):
        # The claim is channel-AGNOSTIC, so a per-channel budget summed
        # across channels is spent on whichever rows come first: the cap
        # multiplied by the number of queued channels.
        #
        # THE SEEDING IS THE TEST. The first version queued only CAP+3
        # per channel, so after the window rolled there were fewer rows
        # waiting than a single channel's budget — nothing could exceed
        # anything and the sum-vs-min sabotage passed. Each channel needs
        # MORE THAN A FULL CAP still queued, or this witnesses nothing.
        # …and the seeding must be INTERLEAVED, which the precondition
        # below discovered by refusing to run: filling one channel and
        # then the other let the SECOND channel's arrivals drain the
        # FIRST channel's queue to nothing, because the arrival path's
        # opportunistic drain is channel-agnostic too. That is the
        # conflation `fix_plan` records as latent — and it is live the
        # moment a second channel exists. Interleaving fills both
        # windows before either queue starts, so no arrival has headroom
        # left to spend on its neighbour.
        channels = ["member_web", "campus_email"]

        def submit(ch, text):
            submit_report(
                self.conn, tenant_id=T, source_channel=ch,
                reporter_ref="member-a@example.edu",
                verification_tier="unverified", content_text=text,
                provenance={"source": ch, "chain": "direct"})

        for i in range(CAP):                     # both windows fill
            for ch in channels:
                submit(ch, f"{ch} filling {i}")
        # DELIBERATELY LOPSIDED. With balanced queues a summed budget
        # over-drains by at most a row or two and can land on the
        # harmless side of the cap — the sabotage escaped exactly that
        # way. Give ONE channel a queue deeper than the SUM of both
        # budgets and the difference is unmistakable: min stops at that
        # channel's own cap, sum walks straight past it.
        for i in range(CAP * 2):
            submit("member_web", f"member_web flood {i}")
        for i in range(2):
            submit("campus_email", f"campus_email flood {i}")
        self.assertGreater(
            self._q("SELECT count(*) FROM spine.intake_overflow WHERE "
                    "payload->>'source_channel' = 'member_web'"), CAP,
            "member_web must have MORE than a full cap queued, or this "
            "test cannot detect an over-drain at all")
        self._roll_the_window()
        worker.drain_tick(self.conn, tenant_id=T)
        for ch in channels:
            landed = self._q(
                "SELECT count(*) FROM spine.reports WHERE source_channel = %s"
                " AND verification_tier = 'unverified' AND received_at >"
                " now() - make_interval(secs => %s)",
                ch, ADMISSION["window_seconds"])
            self.assertLessEqual(
                landed, CAP,
                f"{landed} landed on {ch} inside one window of cap {CAP} — "
                "one channel's budget was spent on another's rows")

    def test_concurrent_ticks_cannot_exceed_the_cap(self):
        # Door F6's race, one caller over. `FOR UPDATE SKIP LOCKED`
        # stops two drainers taking the SAME row; it says nothing about
        # RATE, and four unlocked ticks each read a headroom of 20 and
        # each drained 20.
        import threading
        self._flood(CAP * 6)
        self._roll_the_window()
        barrier = threading.Barrier(4)

        def tick():
            conn = psycopg.connect(db_util.DSN, autocommit=True)
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T,))
            barrier.wait()
            worker.drain_tick(conn, tenant_id=T)
            conn.close()

        threads = [threading.Thread(target=tick) for _ in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertLessEqual(
            self._in_window(), CAP,
            "four concurrent ticks each landed a full window's worth — "
            "the worker takes no lock and the cap is not a cap")

    def test_a_tick_racing_arriving_members_cannot_exceed_the_cap(self):
        # The realistic shape: one standing worker, members still
        # arriving. Both paths must draw on ONE budget.
        import threading
        self._flood(CAP * 3)
        self._roll_the_window()
        barrier = threading.Barrier(9)

        def arrive(i):
            conn = psycopg.connect(db_util.DSN, autocommit=True)
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T,))
            barrier.wait()
            submit_report(
                conn, tenant_id=T, source_channel="member_web",
                reporter_ref=f"member-{i}@example.edu",
                verification_tier="unverified",
                content_text=f"Arriving during a drain {i}",
                provenance={"source": "member_web", "chain": "direct"})
            conn.close()

        def tick():
            conn = psycopg.connect(db_util.DSN, autocommit=True)
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T,))
            barrier.wait()
            worker.drain_tick(conn, tenant_id=T)
            conn.close()

        threads = ([threading.Thread(target=arrive, args=(i,))
                    for i in range(8)] + [threading.Thread(target=tick)])
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertLessEqual(
            self._in_window(), CAP,
            "the worker and the arrival path spent the same budget twice")

    def test_a_channel_at_cap_does_not_block_a_channel_with_room(self):
        # THE OTHER HORN, and the reason the claim had to be aimed. The
        # first cure for the multiplying cap took the MINIMUM headroom
        # across queued channels, which turned the cap from a CEILING
        # into a GATE: one channel at its cap froze every other
        # channel's queue. Measured at the door — twenty member reports,
        # twenty free slots, nothing draining for twenty consecutive
        # ticks, with a `tripwire_lexicon` report ("a fire in the east
        # stairwell, someone trapped") sitting in that frozen queue.
        # A rate limit that stops an emergency reaching the desk while
        # capacity stands idle is not a rate limit; it is an outage.
        def submit(ch, text):
            submit_report(
                self.conn, tenant_id=T, source_channel=ch,
                reporter_ref="member-a@example.edu",
                verification_tier="unverified", content_text=text,
                provenance={"source": ch, "chain": "direct"})

        for i in range(CAP * 2):                 # member_web: CAP + CAP queued
            submit("member_web", f"member_web {i}")
        for i in range(CAP + 1):                 # campus_email: CAP + 1 queued
            submit("campus_email", f"campus_email {i}")
        # Only member_web's window rolls. campus_email stays at its cap,
        # which is precisely the state that used to freeze everything.
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.reports SET received_at = received_at - "
                "make_interval(secs => %s) WHERE source_channel = "
                "'member_web'", (ADMISSION["window_seconds"] * 5,))
        before = self._q("SELECT count(*) FROM spine.intake_overflow "
                         "WHERE source_channel = 'member_web'")
        self.assertGreater(before, 0, "member_web must have a queue")
        out = worker.drain_tick(self.conn, tenant_id=T)
        self.assertGreater(
            out["drained"], 0,
            "a channel sitting at its cap froze a channel with twenty "
            "free slots — the cap became a gate")
        self.assertLess(
            self._q("SELECT count(*) FROM spine.intake_overflow "
                    "WHERE source_channel = 'member_web'"), before)

    def test_a_row_with_no_source_channel_does_not_freeze_the_queue(self):
        # Such a row can never land — `intake_report` refuses an unknown
        # channel — so it must never be charged against any channel's
        # headroom. The first attempt at this cure widened the worker's
        # lock and headroom set to ALL SIX channels for one such row,
        # which let a single full channel stop the whole tenant. It
        # belongs in the dead-letter, not in the rate path.
        self._flood(CAP + 5)
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload) "
                "VALUES (%s, '{}')", (T,))       # no source_channel at all
        self._roll_the_window()
        out = worker.drain_tick(self.conn, tenant_id=T)
        self.assertEqual(out["swept"], 1,
                         "the unchanneled row was not dead-lettered")
        self.assertGreater(out["drained"], 0,
                           "one row that can never land stopped the queue")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.intake_overflow "
                    "WHERE source_channel IS NULL"), 0)

    def test_a_partly_full_window_admits_exactly_its_remainder(self):
        # The production steady state, and the one every other test
        # skips: headroom strictly between 0 and cap. A tick that
        # ignored the current load entirely still passed all of them.
        self._flood(CAP * 3)
        self._roll_the_window()
        for i in range(5):                      # 5 land, 15 of room left
            self._submit(f"A fresh arrival {i}")
        before = self._in_window()
        worker.drain_tick(self.conn, tenant_id=T)
        self.assertEqual(
            self._in_window(), CAP,
            f"a window holding {before} of {CAP} must fill to exactly the "
            "cap — no more, and no less than the room it had")


if __name__ == "__main__":
    unittest.main()
