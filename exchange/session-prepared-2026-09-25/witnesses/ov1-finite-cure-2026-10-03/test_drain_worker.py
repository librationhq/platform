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
import json
import os
import pathlib
import sys
import time
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.intake import damper, worker  # noqa: E402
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
            for t in ("intake_meta.content_keys",
                      "spine.intake_overflow", "spine.staging_quarantine",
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
        # Moved 2026-10-01 (OV-1, the founder's ruling 160): a drained row
        # is FINISHED, not deleted, so "fewer waiting" counts ACTIVE rows.
        # The present-row count it read before measured `40 not less than
        # 40` on the build.
        self.assertLess(
            self._q("SELECT count(*) FROM spine.intake_overflow "
                    "WHERE drained_at IS NULL"), queued,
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
        # Moved 2026-10-01 (OV-1, ruling 160): "empty" is no ACTIVE row —
        # drained rows stay, finished. The present-row count measured
        # `40 != 0` on the build.
        waiting = ("SELECT count(*) FROM spine.intake_overflow "
                   "WHERE drained_at IS NULL")
        for _ in range(10):
            self._roll_the_window()
            worker.drain_tick(self.conn, tenant_id=T)
            if self._q(waiting) == 0:
                break
        self.assertEqual(
            self._q(waiting), 0,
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

    def test_poison_at_the_HEAD_of_the_queue_costs_only_itself(self):
        # `test_poison_in_the_queue_never_stops_the_tick` inserts its bad
        # row at `normal` priority, so it sorts LAST and cannot witness
        # this at all: deleting the retry branch left the whole suite
        # green. Poison at `tripwire_lexicon` sorts FIRST — and without
        # the retry the tick returns 0 drained with the window wide
        # open, because "queue empty", "window closed" and "that row was
        # poison" were one condition.
        self._flood(CAP + 5)
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, "
                "priority) VALUES (%s, %s, 'tripwire_lexicon')",
                (T, '{"source_channel": "member_web"}'))   # no content
        self._roll_the_window()
        out = worker.drain_tick(self.conn, tenant_id=T)
        self.assertGreater(
            out["drained"], 0,
            "one poison row at the HEAD of the queue cost the tick its "
            "entire drain while the window stood open")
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
        # TWELVE, not four. At four this caught a removed lock only
        # 3 times in 8 runs after the per-row rewrite — a witness that
        # fires a third of the time is a coin flip wearing an
        # assertion. At twelve it caught it 5/5.
        self._flood(CAP * 6)
        self._roll_the_window()
        barrier = threading.Barrier(12)

        def tick():
            conn = psycopg.connect(db_util.DSN, autocommit=True)
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T,))
            barrier.wait()
            worker.drain_tick(conn, tenant_id=T)
            conn.close()

        threads = [threading.Thread(target=tick) for _ in range(12)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertLessEqual(
            self._in_window(), CAP,
            "concurrent ticks landed past the cap — the worker's lock "
            "is not holding, and SKIP LOCKED stops double-LANDING, "
            "never double-RATE")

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

    def test_a_row_written_without_the_column_is_landed_never_swept(self):
        # THE TENTH DOOR'S P0, and the reason `source_channel` is
        # GENERATED rather than copied. When it was a plain column that
        # `submit_report` filled, ANY writer that set the payload and not
        # the column produced rows the sweep deleted as "naming no usable
        # source_channel" — while the payload said `member_web`. That is
        # not exotic: it is the ordinary deploy order, schema first and
        # code second, for every still-running old process in between.
        # Ten real member reports were measured destroyed, with a
        # recorded reason that was a lie about them.
        #
        # This row is written exactly as a pre-0010 process wrote one:
        # payload only, no column. It must LAND, and the sweep must not
        # see it at all.
        import json
        self._flood(CAP + 2)
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, "
                "priority) VALUES (%s, %s, 'normal')",
                (T, json.dumps({
                    "source_channel": "member_web",
                    "reporter_ref": "member-old@example.edu",
                    "verification_tier": "unverified",
                    "content_text": "OLD-CODE report: the east stairwell "
                                    "door is jammed shut",
                    "provenance": {"source": "member_web",
                                   "chain": "direct"}})))
            cur.execute(
                "SELECT source_channel FROM spine.intake_overflow "
                "WHERE payload->>'reporter_ref' = 'member-old@example.edu'")
            self.assertEqual(
                cur.fetchone()[0], "member_web",
                "the generated column must derive the channel the payload "
                "names — a copied column is what let the sweep eat this row")
        self._roll_the_window()
        out = worker.drain_tick(self.conn, tenant_id=T)
        self.assertEqual(out["swept"], 0,
                         "a lawful member report was dead-lettered")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.reports WHERE content_text "
                    "LIKE 'OLD-CODE report%%'"), 1,
            "the report a pre-0010 process queued never landed")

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
        # Moved 2026-10-01 (OV-1, ruling 160): a FINISHED row's channel is
        # NULL too (its payload is `{}`), so "no unchanneled row left"
        # counts ACTIVE rows. Without `drained_at IS NULL` it measured
        # `6 != 0` on the build — the swept row and the five drained ones.
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.intake_overflow "
                    "WHERE source_channel IS NULL AND drained_at IS NULL"), 0)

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


# OV-1 · THE FLOOD QUEUE IS NEVER DELETED FROM (the founder's ruling 160:
# "a drained queue row is marked done and the person's words are removed
# from it in the same transaction. The runtime still cannot delete any
# record"). RED-FIRST, written before the build (plan OV-1 §5, investigator
# 4754; door 4761). Everything below runs as the RUNTIME's own role —
# `spine_app` (0116), which holds no DELETE on the queue — and proves it in
# the run, because every test above runs as the owner and could not see this.
#
# The ways it fails, named before the witnesses:
#   F1  a flood's queued reports never reach an operator, and every later
#       report on the channel answers 500 and is not stored (W1);
#   F2  a row that cannot become a report is neither dead-lettered nor
#       finished, so its channel's drain raises forever (W2 a, b);
#   F3  a MISSING PERMISSION is filed as poison: a valid report is
#       dead-lettered for a configuration fault (W2 c);
#   F4  a finished row is un-marked, rewritten or deleted, or a row is marked
#       finished with its words kept, or linked to a report that is not one
#       (W2 d);
#   F5  a finished history is read as a backlog: it damps arrivals, is
#       re-swept, or is the queue's age (W2 e; test_damper's W3);
#   F6  the runtime ends an active row's words with no report and no dead
#       letter — terminal and invisible to every reader (W-A1, the hand's A1).
#
# ponytail: one real 61 s wait in W1 (plan D5) — the incumbent tests above
# rewrite receipts backwards instead; an end-to-end witness does not.

#: The runtime's own role, by the incumbent idiom (`test_governed_handoff`).
APP_DSN = make_conninfo(db_util.DSN, options="-c role=spine_app")
_WHO = ("SELECT current_user, r.rolsuper, r.rolbypassrls FROM pg_roles r "
        "WHERE r.rolname = current_user")
APP_ROLE = ("spine_app", False, False)
REF = "member-ov1@example.edu"
FINAL = ("a finished queue row does not change: its words are gone and what "
         "it became is its record")


def _words(channel, text):
    return {"source_channel": channel, "reporter_ref": REF,
            "verification_tier": "unverified", "content_text": text,
            "provenance": {"source": channel, "chain": "direct"},
            "occurred_at": None}


def _app_conn(test):
    conn = psycopg.connect(APP_DSN, autocommit=True)
    conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
    test.assertEqual(conn.execute(_WHO).fetchone(), APP_ROLE,
                     "this witness claims the RUNTIME's role; prove it")
    return conn


class TheFloodDrainsAsTheAppRole(unittest.TestCase):
    """W1, end to end: the member's POST, the worker's beat, the operator's
    queue — as `spine_app` — ending in the stored reports and the finished
    queue rows read back, and the console's own read of both."""

    NEIGHBOUR = "00000000-0000-4000-8000-000000004770"

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.owner.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))

    @classmethod
    def tearDownClass(cls):
        cls.owner.close()
        db_util.stop_db()

    def _one(self, sql, *params):
        return self.owner.execute(sql, params).fetchone()

    def test_after_a_FLOOD_the_APP_ROLE_drains_the_queue_and_the_NEXT_report_is_STORED(self):  # noqa: E501
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        ordinary = "OV-1 fixture: the north ramp handrail in Loop Hall is loose."
        emergency = ("OV-1 fixture: there is a gas leak in the west "
                     "stairwell, please send help.")
        after = "OV-1 fixture: the east door closer in Loop Hall is broken."
        # A neighbour campus with one waiting report: the finish is this
        # campus's act and must never reach it.
        theirs = _words("member_web", "OV-1 fixture: the neighbour's gate "
                                      "is stuck open.")
        self.owner.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s, 'ov1-neighbour-college', "
            "'OV-1 Neighbour College (synthetic)', true)", (self.NEIGHBOUR,))
        self.owner.execute(
            "INSERT INTO spine.intake_overflow (tenant_id, payload, priority)"
            " VALUES (%s, %s, 'normal')", (self.NEIGHBOUR, json.dumps(theirs)))
        app_conn = _app_conn(self)   # the DSN the API is given below
        self.addCleanup(app_conn.close)
        with mock.patch.dict(os.environ, SPINE_DATABASE_URL=APP_DSN,
                             SPINE_TENANT_ID=T):
            client = TestClient(app, raise_server_exceptions=False)

            def post(text):
                return client.post("/api/reports", json={
                    "reporter_ref": REF, "content_text": text})

            fill = [post(f"OV-1 fixture: hall lamp {n} in Loop Hall is out.")
                    for n in range(CAP)]
            self.assertEqual([(r.status_code, r.json()["disposition"])
                              for r in fill], [(200, "admitted")] * CAP)
            for text, redirect in ((ordinary, False), (emergency, True)):
                r = post(text)
                self.assertEqual(r.status_code, 200, r.text)
                body = r.json()
                self.assertEqual(
                    [body[k] for k in ("disposition", "card_id", "report_id",
                                       "emergency_redirect")],
                    ["queued", None, None, redirect])
            self.assertEqual(self._one(
                "SELECT count(*) FROM spine.intake_overflow "
                "WHERE tenant_id = %s", T)[0], 2)
            # The window rolls in REAL time (plan D5), bounded.
            deadline = time.monotonic() + 75
            while damper.headroom(app_conn, tenant_id=T,
                                  source_channel="member_web") < CAP:
                self.assertLess(time.monotonic(), deadline,
                                "the window never reopened within 75 s")
                time.sleep(1)
            beat = worker._connect(APP_DSN, T)
            try:
                self.assertEqual(beat.execute(_WHO).fetchone(), APP_ROLE)
                out = worker.drain_tick(beat, tenant_id=T)
            finally:
                beat.close()
            self.assertEqual(
                (out["drained"], out["swept"], out["age_seconds"]),
                (2, 0, None), out)
            landed = {text: (n, rid, cid) for text, n, rid, cid in
                      self.owner.execute(
                          "SELECT content_text, count(*), min(report_id::text),"
                          " min(card_id::text) FROM spine.reports WHERE "
                          "tenant_id = %s AND content_text IN (%s, %s) "
                          "GROUP BY content_text", (T, ordinary, emergency))}
            self.assertEqual({t: v[0] for t, v in landed.items()},
                             {ordinary: 1, emergency: 1},
                             "each queued report lands exactly once")
            finished = self.owner.execute(
                "SELECT drained_at IS NOT NULL, payload, source_channel, "
                "report_id::text, row_to_json(o)::text "
                "FROM spine.intake_overflow o WHERE tenant_id = %s",
                (T,)).fetchall()
            self.assertEqual(len(finished), 2,
                             "nothing is deleted: both rows are still there")
            self.assertEqual([r[:3] for r in finished],
                             [(True, {}, None)] * 2,
                             "each row is marked and its words are gone")
            self.assertEqual(sorted(r[3] for r in finished),
                             sorted(v[1] for v in landed.values()),
                             "each finished row names the report it became")
            for whole in (r[4] for r in finished):
                for kept in (ordinary, emergency, REF):
                    self.assertNotIn(kept, whole)
            page = client.get("/api/console/queue")
            self.assertEqual(page.status_code, 200, page.text)
            self.assertLessEqual({v[2] for v in landed.values()},
                                 {row["card_id"] for row in page.json()["rows"]},
                                 "the operator sees both reports as cards")
            self.assertEqual(page.json()["backlog"], {
                "waiting": 0, "waiting_tripwire": 0,
                "oldest_enqueued_at": None, "waiting_deferred": 0})
            r = post(after)
            self.assertEqual((r.status_code, r.json().get("disposition")),
                             (200, "admitted"), r.text)
        self.assertEqual(self._one(
            "SELECT count(*) FROM spine.reports WHERE tenant_id = %s "
            "AND content_text = %s", T, after)[0], 1)
        self.assertEqual(self._one(
            "SELECT count(*) FROM spine.staging_quarantine "
            "WHERE tenant_id = %s", T)[0], 0)
        self.assertEqual(self.owner.execute(
            "SELECT drained_at, payload FROM spine.intake_overflow "
            "WHERE tenant_id = %s", (self.NEIGHBOUR,)).fetchall(),
            [(None, theirs)], "the neighbour's report still waits, whole")


class TheQueueAsTheAppRole(unittest.TestCase):
    """W2 (a)–(e) and W-A1: one queue row at a time, as `spine_app`."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.owner.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))

    @classmethod
    def tearDownClass(cls):
        cls.owner.close()
        db_util.stop_db()

    def setUp(self):
        for t in ("intake_meta.content_keys", "spine.intake_overflow",
                  "spine.staging_quarantine", "spine.event_staging",
                  "spine.reports", "spine.dek_registry", "spine.cards"):
            self.owner.execute(f"DELETE FROM {t}")
        self.app = _app_conn(self)
        self.addCleanup(self.app.close)

    def _queue(self, payload):
        return str(self.owner.execute(
            "INSERT INTO spine.intake_overflow (tenant_id, payload, priority) "
            "VALUES (%s, %s, 'normal') RETURNING overflow_id",
            (T, json.dumps(payload))).fetchone()[0])

    def _state(self, oid):
        return self.owner.execute(
            "SELECT drained_at IS NOT NULL, payload FROM spine.intake_overflow"
            " WHERE tenant_id = %s AND overflow_id = %s", (T, oid)).fetchone()

    def _finished(self, oid):
        return self.owner.execute(
            "SELECT drained_at IS NOT NULL, payload, report_id::text FROM "
            "spine.intake_overflow WHERE tenant_id = %s AND overflow_id = %s",
            (T, oid)).fetchone()

    def _dead_letters(self, oid):
        return self.owner.execute(
            "SELECT staging_row, reason FROM spine.staging_quarantine "
            "WHERE tenant_id = %s AND staging_row->>'overflow_id' = %s",
            (T, oid)).fetchall()

    def _quarantined(self):
        return self.owner.execute(
            "SELECT count(*) FROM spine.staging_quarantine WHERE tenant_id = %s",
            (T,)).fetchone()[0]

    def test_a_POISON_row_is_dead_lettered_and_FINISHED(self):
        poison = {"source_channel": "campus_email",
                  "verification_tier": "unverified", "provenance": {},
                  "content_text": "OV-1 fixture: a report whose provenance "
                                  "names no source."}
        oid = self._queue(poison)
        self.assertEqual(damper.drain_overflow(
            self.app, tenant_id=T, source_channel="campus_email", limit=5), [])
        self.assertEqual(self._dead_letters(oid), [(
            {"source": damper.INTAKE_SOURCE, "overflow_id": oid,
             "payload": poison}, "undrainable intake_overflow row: ValueError")],
            "the words move to the ONE dead letter, under its own law")
        self.assertEqual(self._finished(oid), (True, {}, None))

    def test_an_UNCHANNELED_row_is_dead_lettered_and_FINISHED(self):
        words = {k: v for k, v in _words(
            "member_web", "OV-1 fixture: a report that names no channel."
        ).items() if k != "source_channel"}
        oid = self._queue(words)
        self.assertEqual(damper.sweep_unchanneled(self.app, tenant_id=T), 1)
        self.assertEqual(
            damper.sweep_unchanneled(self.app, tenant_id=T), 0,
            "a FINISHED row's channel is NULL too: it must not be swept again")
        self.assertEqual(self._dead_letters(oid), [(
            {"source": damper.INTAKE_SOURCE, "overflow_id": oid,
             "payload": words}, "queue row names no usable source_channel")])
        self.assertEqual(self._finished(oid), (True, {}, None))

    def test_a_MISSING_PERMISSION_is_LOUD_keeps_the_row_and_QUARANTINES_NOTHING(self):  # noqa: E501
        words = _words("outage_page",
                       "OV-1 fixture: the lift in Loop Hall stopped between "
                       "floors.")
        oid = self._queue(words)
        # The only honest way to produce the fault (plan D7): take the
        # permission away, on this class's own database, and give it back.
        self.owner.execute("REVOKE INSERT ON spine.reports FROM spine_app")
        try:
            with self.assertRaises(psycopg.errors.InsufficientPrivilege) as e:
                damper.drain_overflow(self.app, tenant_id=T,
                                      source_channel="outage_page", limit=1)
        finally:
            self.owner.execute("GRANT INSERT ON spine.reports TO spine_app")
        self.assertIn("permission denied for table reports", str(e.exception),
                      "the fault is the one that happened, not a second one "
                      "raised while filing it as poison")
        self.assertNotIsInstance(e.exception, damper.WORLD)
        self.assertEqual(self._state(oid), (False, words),
                         "the row stays ACTIVE, with its words")
        self.assertEqual(self._quarantined(), 0,
                         "a configuration fault is never filed as poison")

    def test_a_FINISHED_row_REFUSES_every_write(self):
        oid = self._queue(_words("member_web",
                                 "OV-1 fixture: the side gate latch is bent."))
        [landed] = damper.drain_overflow(self.app, tenant_id=T,
                                         source_channel="member_web", limit=1)
        self.assertEqual(self._finished(oid), (True, {}, landed["report_id"]))
        where = " WHERE tenant_id = %s AND overflow_id = %s"
        for label, sql, params in (
                ("un-mark", "SET drained_at = NULL", ()),
                ("rewrite", "SET payload = %s", (json.dumps({"x": 1}),))):
            with self.subTest(label):
                with self.assertRaises(psycopg.errors.RaiseException) as e:
                    self.app.execute("UPDATE spine.intake_overflow " + sql
                                     + where, (*params, T, oid))
                self.assertIn(FINAL, str(e.exception))
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            self.app.execute("DELETE FROM spine.intake_overflow" + where,
                             (T, oid))
        self.assertEqual(self._finished(oid), (True, {}, landed["report_id"]))
        words = _words("member_web", "OV-1 fixture: the bike rack is loose.")
        active = self._queue(words)
        with self.assertRaises(psycopg.errors.CheckViolation) as kept:
            self.app.execute("UPDATE spine.intake_overflow SET drained_at = "
                             "now()" + where, (T, active))
        self.assertEqual(kept.exception.diag.constraint_name,
                         "intake_overflow_a_finished_row_holds_no_words")
        with self.assertRaises(psycopg.errors.ForeignKeyViolation) as nowhere:
            self.app.execute(
                "UPDATE spine.intake_overflow SET drained_at = now(), "
                "payload = '{}', report_id = %s" + where,
                (str(uuid.uuid4()), T, active))
        self.assertEqual(nowhere.exception.diag.constraint_name,
                         "intake_overflow_finished_names_its_report")
        self.assertEqual(self._finished(active), (False, words, None))

    def test_a_REPORTLESS_FINISHED_row_REFUSES_every_write(self):
        # A2: the FINAL guard also protects a real poison finish with no report.
        poison = {"source_channel": "campus_email",
                  "verification_tier": "unverified", "provenance": {},
                  "content_text": "OV-1 fixture: a report whose provenance "
                                  "names no source."}
        oid = self._queue(poison)
        self.assertEqual(damper.drain_overflow(
            self.app, tenant_id=T, source_channel="campus_email", limit=5), [])
        expected = [(
            {"source": damper.INTAKE_SOURCE, "overflow_id": oid,
             "payload": poison}, "undrainable intake_overflow row: ValueError")]
        self.assertEqual(self._dead_letters(oid), expected,
                         "the real poison drain creates ONE complete dead letter")
        self.assertEqual(self._quarantined(), 1)
        self.assertEqual(self._finished(oid), (True, {}, None))
        where = " WHERE tenant_id = %s AND overflow_id = %s"
        dead_where = (" WHERE tenant_id = %s AND "
                      "staging_row->>'overflow_id' = %s")

        def evidence():
            row = self.owner.execute(
                "SELECT row_to_json(o) FROM spine.intake_overflow o" + where,
                (T, oid)).fetchall()
            dead = self.owner.execute(
                "SELECT row_to_json(q) FROM spine.staging_quarantine q" + dead_where,
                (T, oid)).fetchall()
            self.assertEqual(len(row), 1, "the finished queue row remains present")
            self.assertEqual(len(dead), 1, "the complete dead letter remains present")
            return row, dead

        complete_before = evidence()
        for label, sql, params in (
                ("un-mark", "SET drained_at = NULL", ()),
                ("rewrite", "SET payload = %s", (json.dumps({"x": 1}),))):
            with self.subTest(reportless_write=label):
                with self.assertRaises(psycopg.errors.RaiseException) as e:
                    self.app.execute("UPDATE spine.intake_overflow " + sql
                                     + where, (*params, T, oid))
                self.assertIn(FINAL, str(e.exception))
                self.assertEqual(self._finished(oid), (True, {}, None))
                self.assertEqual(evidence(), complete_before,
                                 "refused runtime write changed finished evidence")
        with self.subTest(reportless_write="delete"):
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                self.app.execute("DELETE FROM spine.intake_overflow" + where,
                                 (T, oid))
            self.assertEqual(self._finished(oid), (True, {}, None))
            self.assertEqual(evidence(), complete_before,
                             "refused runtime DELETE changed finished evidence")
        self.assertEqual(self._dead_letters(oid), expected)
        self.assertEqual(self._quarantined(), 1)

    def test_a_FINISHED_HISTORY_is_not_a_BACKLOG(self):
        # A cap's worth of rows a past drain finished as dead letters: no
        # words, each with the open dead letter it became (the hand's A1).
        self.owner.execute(
            "WITH f AS (INSERT INTO spine.intake_overflow (tenant_id, "
            "payload, priority, drained_at) SELECT %s, '{}', 'normal', now() "
            "FROM generate_series(1, %s) RETURNING tenant_id, overflow_id) "
            "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, "
            "reason) SELECT tenant_id, jsonb_build_object('source', %s::text, "
            "'overflow_id', overflow_id::text, 'payload', '{}'::jsonb), "
            "'OV-1 fixture: the dead letter this row became' FROM f",
            (T, CAP, damper.INTAKE_SOURCE))
        out = damper.submit_report(
            self.app, tenant_id=T, source_channel="campus_email",
            reporter_ref=REF, verification_tier="unverified",
            content_text="OV-1 fixture: the library side door sticks.",
            provenance={"source": "campus_email", "chain": "direct"})
        self.assertEqual(out["disposition"], "admitted",
                         "a finished history damped a live arrival")
        tick = worker.drain_tick(self.app, tenant_id=T)
        self.assertEqual(
            (tick["drained"], tick["swept"], tick["age_seconds"]),
            (0, 0, None), tick)
        self.assertEqual(self._quarantined(), CAP,
                         "a finished row is never dead-lettered twice")

    def test_a_REPORTLESS_FINISH_with_no_DEAD_LETTER_is_REFUSED_at_COMMIT(self):  # noqa: E501
        words = _words("member_web", "OV-1 fixture: the stair light flickers.")
        oid = self._queue(words)
        went_through = []
        with self.assertRaises((psycopg.errors.RaiseException,
                                psycopg.IntegrityError)):
            with self.app.transaction():
                went_through.append(self.app.execute(
                    "UPDATE spine.intake_overflow SET drained_at = now(), "
                    "payload = '{}' WHERE tenant_id = %s AND overflow_id = %s",
                    (T, oid)).rowcount)
        self.assertEqual(went_through, [1],
                         "refused at COMMIT: the statement itself is lawful")
        self.assertEqual(self._state(oid), (False, words),
                         "the row stays ACTIVE, with its words")


if __name__ == "__main__":
    unittest.main()
