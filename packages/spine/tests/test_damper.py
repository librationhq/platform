# G-13 · §5.0 step 4 — the flood damper. RED-FIRST.
#
# The law this pins, verbatim from §5.0(4): "content-keyed throttles
# apply… a STRUCTURAL, NON-PERSON rate limit on `unverified` intake and
# on safety-desk handoff issuance damps the flood (cures SEC-5:
# unbounded unverified intake × per-tripwire handoff-with-human-
# confirmation is a DoS on the campus safety desk…), overflow visibly
# queued and never dropped… and the overflow queue orders
# tripwire-lexicon and LEP/low-confidence-language candidates first
# (cures W5's P2: the §5.1 LEP triage floor is post-intake; without
# this, an unverified LEP report could starve at the intake layer
# beneath the floor built for it)."
#
# Two laws bound the DESIGN and are asserted here, not just honoured:
#   · "no person-attached limit exists in v1 by structure, because any
#     such limit is a judgment and its machinery is not yet built" —
#     so the limiter keys on tenant × channel × tier × window, NEVER on
#     identity. test_the_limit_is_not_person_attached proves it.
#   · "overflow visibly queued and never dropped" — the limiter is
#     ADMISSION CONTROL INTO THE QUEUE, never a rejection. Nothing in
#     this module may raise or refuse on volume.
import pathlib
import sys
import unicodedata
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.sqltext import (  # noqa: E402
    strip_comments, vocabulary_words)
from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake.damper import (  # noqa: E402
    ADMISSION, drain_overflow, submit_report,
)

T = db_util.TENANT


class DamperTest(unittest.TestCase):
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
        # each test owns a clean window
        with self.conn.cursor() as cur:
            # The content-key store MUST be cleared too: it is a
            # 60-second burst memory, and a suite runs many tests
            # inside one second. Without this, one test's "Report 3"
            # makes the next test's identical text a third-in-burst and
            # the throttle queues it — the same cross-test contamination
            # that once let a prior test's dead-letter be counted as
            # this one's.
            cur.execute("DELETE FROM intake_meta.content_keys")
            cur.execute("DELETE FROM spine.intake_overflow")
            cur.execute("DELETE FROM spine.staging_quarantine")
            # NOT `spine.event_staging` (2026-10-12, STAGING-1, maker 5100):
            # 0131 keeps every staged event, the owner's DELETE included.
            # The window counts reports, never staged events; the one test
            # that reads staging reads only what its own drain staged (its
            # `staging_seq` mark).
            cur.execute("DELETE FROM spine.reports")
            cur.execute("DELETE FROM spine.dek_registry")
            # Autocommit fires each tenant's deferred checks before switching
            # context. The owner can see all rows, but still owes their context.
            tenants = cur.execute("SELECT DISTINCT tenant_id FROM spine.cards").fetchall()
            try:
                for (tenant,) in tenants:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (str(tenant),))
                    cur.execute("DELETE FROM spine.cards WHERE tenant_id=%s", (tenant,))
            finally:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))

    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _submit(self, text, ref="member-a@example.edu", tier="unverified"):
        return submit_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref=ref, verification_tier=tier, content_text=text,
            provenance={"source": "member_web", "chain": "direct"})

    def test_past_the_limit_overflows_and_is_never_dropped(self):
        cap = ADMISSION["unverified_per_window"]
        for i in range(cap):
            self.assertEqual(self._submit(f"Report {i}")["disposition"],
                             "admitted")
        out = self._submit("The one past the cap.")
        self.assertEqual(out["disposition"], "overflowed",
                         "past the cap the report is QUEUED, never refused")
        self.assertIsNone(out.get("report_id"))
        rows = self._q("SELECT payload, priority, drained_at "
                       "FROM spine.intake_overflow")
        self.assertEqual(len(rows), 1, "visibly queued — not dropped")
        self.assertIn("The one past the cap.", str(rows[0][0]))
        self.assertIsNone(rows[0][2])

    def test_the_limit_is_not_person_attached(self):
        # §5.0/§18: "no person-attached limit exists in v1 by structure,
        # because any such limit is a judgment". Different reporters draw
        # on the SAME structural budget — the limiter never keys on who.
        cap = ADMISSION["unverified_per_window"]
        for i in range(cap):
            self._submit(f"Report {i}", ref=f"member-{i}@example.edu")
        out = self._submit("A brand-new reporter, never seen before.",
                           ref="member-stranger@example.edu")
        self.assertEqual(out["disposition"], "overflowed",
                         "the budget is structural (tenant × channel × "
                         "tier × window) — a fresh identity buys nothing, "
                         "and no per-person counter exists to buy it with")

    def test_verified_intake_is_not_damped_by_unverified_flood(self):
        # The limit named by the law is on UNVERIFIED intake. A flood of
        # unverified submissions must not deny an operator's own report.
        for i in range(ADMISSION["unverified_per_window"] * 2):
            self._submit(f"Flood {i}")
        out = self._submit("An operator-entered report.",
                           ref="ops@example.edu", tier="operator")
        self.assertEqual(out["disposition"], "admitted")

    def test_overflow_orders_tripwire_and_lep_first(self):
        # W5-P2: without this an unverified LEP report starves at the
        # intake layer beneath the very floor built for it.
        cap = ADMISSION["unverified_per_window"]
        for i in range(cap):
            self._submit(f"Report {i}")
        self._submit("An ordinary later report about a door.")
        self._submit("El grifo del baño del segundo piso gotea mucho.")
        self._submit("There is a fire in the west stairwell.")
        rows = self._q(
            "SELECT priority FROM spine.intake_overflow "
            "WHERE drained_at IS NULL")
        self.assertEqual(sorted(r[0] for r in rows),
                         sorted(["normal", "lep_low_confidence",
                                 "tripwire_lexicon"]))
        drained = drain_overflow(self.conn, tenant_id=T, source_channel="member_web",
                                limit=3)
        self.assertEqual([d["priority"] for d in drained],
                         ["tripwire_lexicon", "lep_low_confidence",
                          "normal"],
                         "the emergency and the LEP report are drained "
                         "BEFORE the ordinary one, whatever the order "
                         "they arrived in")

    def test_same_priority_drains_oldest_first(self):
        # 0008's header states the claim order as "tenant → the LAW's
        # order → OLDEST FIRST", and the fourth door found the second
        # half witnessed by NOTHING: deleting `enqueued_at` from
        # `_CLAIM_SQL`'s ORDER BY left the entire suite green. Without
        # it a same-priority emergency can starve behind newer arrivals
        # indefinitely — the exact starvation W5-P2 exists to prevent,
        # one level down.
        # AND IT TOOK THREE TRIES TO MAKE THIS WITNESS REAL, which is the
        # part worth reading. Version 1 asserted the shipped behaviour —
        # and passed with `enqueued_at` DELETED from `_CLAIM_SQL`'s ORDER
        # BY, because `intake_overflow_claim` is (tenant_id, <law order>,
        # enqueued_at) and an index scan hands rows back in that order
        # whether the query asks or not. Version 2 forced the planner off
        # every index so the ORDER BY had to supply the order itself, and
        # ALSO passed: this class's earlier tests leave the queue full of
        # DEAD TUPLES, so a sequential scan's tie order follows a
        # physical layout the test never controlled. I concluded the
        # property was not behaviourally witnessable and wrote that
        # boundary down. **That conclusion was wrong**, and a door proved
        # it: TRUNCATE first and the dead tuples — the whole reason
        # version 2 was flaky — are gone, after which the discrimination
        # is clean and repeatable.
        #
        # The lesson is not about queues. An "impossible" test is
        # sometimes just a test with an uncontrolled variable in it, and
        # the honest boundary I wrote was honest about my attempt rather
        # than about the world.
        cap = ADMISSION["unverified_per_window"]
        for i in range(cap):
            self._submit(f"Report {i}")
        with self.conn.cursor() as cur:
            cur.execute("TRUNCATE spine.intake_overflow")
        # LATER first, so it is also PHYSICALLY first: a seq scan that
        # ignores `enqueued_at` then returns the WRONG row, which is
        # exactly what makes this a witness rather than a formality.
        self._submit("The LATER queued report.")
        self._submit("The EARLIER queued report.")
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.intake_overflow SET enqueued_at = "
                "enqueued_at - interval '1 hour' "
                "WHERE payload->>'content_text' LIKE %s", ("%EARLIER%",))
            cur.execute("SET enable_indexscan = off; "
                        "SET enable_bitmapscan = off; "
                        "SET enable_indexonlyscan = off")
        try:
            drained = drain_overflow(self.conn, tenant_id=T, source_channel="member_web",
                                limit=1)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SET enable_indexscan = on; "
                            "SET enable_bitmapscan = on; "
                            "SET enable_indexonlyscan = on")
        first = self._q("SELECT content_text FROM spine.reports "
                        "WHERE report_id = %s", drained[0]["report_id"])[0][0]
        self.assertIn(
            "EARLIER", first,
            "the older queued report must be claimed first — otherwise "
            "the queue is a stack, and the person who has waited longest "
            "is served last")

    # ── §5.0 step 4's FIRST clause: the content-keyed throttle ────────
    #
    # "content-keyed throttles apply (burst of near-duplicates →
    # collapsed)". COLLAPSED cannot mean DISCARDED — the same step says
    # "never dropped… a dropped intake is a P1 incident by definition" —
    # so a near-duplicate past the tolerance is moved OFF THE FAST PATH
    # into the queue, where it is visible and drains in the law's order.

    def test_a_burst_of_identical_reports_collapses_to_the_queue(self):
        # The window is EMPTY throughout: whatever damps the third
        # report, it is not the cap.
        first = self._submit("The gate on Ash Walk is stuck open again.")
        second = self._submit("The gate on Ash Walk is stuck open again.")
        third = self._submit("The gate on Ash Walk is stuck open again.")
        self.assertEqual(first["disposition"], "admitted")
        self.assertEqual(second["disposition"], "admitted",
                         "the SECOND identical report is corroboration, "
                         "not noise — it must not be collapsed")
        self.assertEqual(third["disposition"], "overflowed",
                         "a burst of near-duplicates must collapse off "
                         "the fast path")
        self.assertLess(
            self._q("SELECT count(*) FROM spine.reports")[0][0],
            ADMISSION["unverified_per_window"],
            "the cap was never reached — the throttle did this, not the "
            "rate limit")

    def test_the_burst_throttle_never_drops_anything(self):
        for _ in range(8):
            out = self._submit("A door alarm sounding on the north side.")
            self.assertIn(out["disposition"], ("admitted", "overflowed"))
        total = (self._q("SELECT count(*) FROM spine.reports")[0][0]
                 + self._q("SELECT count(*) FROM spine.intake_overflow")[0][0])
        self.assertEqual(total, 8, "a collapsed report is QUEUED, never lost")

    def test_an_emergency_is_never_content_throttled(self):
        # THE SAFETY CARVE-OUT. Two people reporting "there is a fire in
        # the west stairwell" inside one minute is CORROBORATION OF AN
        # EMERGENCY; queueing the second because it resembles the first
        # would be exactly backwards on the gravest path this system has.
        # Safe because the structural cap still binds every one of them —
        # only the burst term is skipped.
        for i in range(6):
            out = self._submit("There is a fire in the west stairwell.")
            self.assertEqual(
                out["disposition"], "admitted",
                f"identical emergency report {i} was content-throttled — "
                "the second witness to a fire is not noise")

    def test_the_content_key_is_not_a_person_key(self):
        # §5.0/§18: "no person-attached limit exists in v1 by structure."
        # The throttle keys on CONTENT — so three DIFFERENT reporters
        # saying the same words collapse, and one reporter saying three
        # different things does not.
        self._submit("Ice on the ramp by Kessler.", ref="a@example.edu")
        self._submit("Ice on the ramp by Kessler.", ref="b@example.edu")
        out = self._submit("Ice on the ramp by Kessler.", ref="c@example.edu")
        self.assertEqual(out["disposition"], "overflowed",
                         "a fresh identity must not buy a fresh burst")
        self.assertEqual(
            self._q("SELECT count(*) FROM intake_meta.content_keys")[0][0], 1,
            "one CONTENT, one key — the store never keys on who")
        for i in range(3):
            self.assertEqual(
                self._submit(f"A distinct report number {i}.",
                             ref="a@example.edu")["disposition"], "admitted",
                "the same reporter saying different things is not a burst")

    def test_the_key_expires_with_the_burst(self):
        # §18's own words. Every hit pushes the expiry out, so the key
        # lives exactly as long as the burst continues — and when it
        # ends, the next identical report starts a NEW burst rather than
        # inheriting an old total.
        self._submit("A puddle under the west awning.")
        self._submit("A puddle under the west awning.")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE intake_meta.content_keys SET expires_at = "
                        "now() - interval '1 hour'")
        self.assertEqual(
            self._submit("A puddle under the west awning.")["disposition"],
            "admitted",
            "an expired burst must not still be counting")

    def test_the_short_clock_clears_the_key_the_write_path_touches(self):
        # HONEST SCOPE, corrected at the door. 0011 claimed the short
        # clock was "a REAL DELETION and not a column nobody enforces".
        # It was not: the only DELETE lived inside `record_content_key`,
        # which runs solely for `unverified` NON-tripwire arrivals — so
        # the sweep stopped for a quiet tenant, a verified-tier tenant,
        # and a tenant whose traffic was all emergency-worded, which is
        # a campus IN AN EMERGENCY. 300 expired digests of members'
        # words, still stored. The carve-out had silently disabled the
        # clock. What the WRITE PATH can honestly promise is this and
        # only this: the key it touches does not carry a stale count.
        self._submit("An old burst, long finished.")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE intake_meta.content_keys SET expires_at = "
                        "now() - interval '1 hour'")
        self._submit("An old burst, long finished.")
        self.assertEqual(
            self._q("SELECT seen_count FROM intake_meta.content_keys")[0][0],
            1, "an expired burst was still counting")

    def test_the_worker_is_what_makes_the_clock_real(self):
        # …and the STORE-wide promise belongs to something that runs
        # whether or not anyone reports. A digest that outlives a
        # crypto-shred is a residue of shredded content, and the
        # no-salt decision rests on that not happening.
        from packages.spine.intake import worker
        for i in range(3):
            self._submit(f"A burst that ended, number {i}.")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE intake_meta.content_keys SET expires_at = "
                        "now() - interval '1 hour'")
        stale = self._q("SELECT count(*) FROM intake_meta.content_keys")[0][0]
        self.assertGreater(stale, 0, "the fixture must actually stage keys")
        out = worker.drain_tick(self.conn, tenant_id=T)
        self.assertEqual(out["expired_keys"], stale)
        self.assertEqual(
            self._q("SELECT count(*) FROM intake_meta.content_keys")[0][0], 0,
            "expired digests survived a standing tick — nothing else in "
            "the system will ever remove them")

    def test_the_throttle_actually_sheds_load(self):
        # THE TEST THIS LEG NEEDED FIRST. Its predecessor asserted only
        # that the THIRD identical report was queued — which was true
        # while the mechanism shed, in total, ONE report ever. The
        # arrival path opportunistically drains up to `_DRAIN_BATCH` (3)
        # rows per arrival, so a throttle that queues at most 1 per
        # arrival cannot reduce load; the collapsed row was re-landed
        # synchronously by the very next submission. Assert the PROPERTY
        # the leg exists for, not the symptom.
        n = 12
        for _ in range(n):
            self._submit("The same identical report, verbatim.")
        landed = self._q("SELECT count(*) FROM spine.reports")[0][0]
        queued = self._q("SELECT count(*) FROM spine.intake_overflow")[0][0]
        self.assertEqual(landed + queued, n, "nothing may be lost")
        self.assertLessEqual(
            landed, damper.BURST["identical_tolerance"],
            f"{landed} of {n} identical reports reached the desk — the "
            "throttle sheds nothing")

    def test_a_collapsed_row_is_deferred_not_dropped(self):
        # "Collapsed" must never mean discarded: the row is VISIBLY
        # queued with its own deadline, and becomes claimable the moment
        # its burst expires.
        for _ in range(5):
            self._submit("A burst that must wait its turn.")
        rows = self._q("SELECT not_before FROM spine.intake_overflow")
        self.assertTrue(rows, "the burst must actually queue")
        self.assertTrue(all(r[0] is not None for r in rows),
                        "a burst-collapsed row carries its deadline")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.intake_overflow SET not_before = "
                        "now() - interval '1 hour'")
        drained = drain_overflow(self.conn, tenant_id=T,
                                 source_channel="member_web", limit=10)
        self.assertGreater(len(drained), 0,
                           "once the burst expires the report must land")

    def test_the_key_expiry_is_EXTENDED_by_each_hit(self):
        # §18's own words — "content-keyed, EXPIRES WITH THE BURST".
        # The predecessor only witnessed that an ALREADY-expired key
        # stops counting; dropping the `expires_at = now() + …` from the
        # upsert left the suite green, so the extension — the property
        # 0011's header calls the one that shapes the whole table — had
        # no witness at all.
        self._submit("A burst that keeps being fed.")
        first = self._q("SELECT expires_at FROM intake_meta.content_keys")[0][0]
        with self.conn.cursor() as cur:
            cur.execute("UPDATE intake_meta.content_keys SET expires_at = "
                        "expires_at - interval '30 seconds'")
        self._submit("A burst that keeps being fed.")
        second = self._q("SELECT expires_at FROM intake_meta.content_keys")[0][0]
        self.assertGreater(second, first,
                           "each hit must push the deadline out, or the "
                           "key does not expire WITH the burst")

    def test_near_duplicates_collapse_and_different_reports_do_not(self):
        # "NEAR-duplicate", which had no witness: only byte-identical
        # texts were tested, so deleting the whole normalisation left
        # the suite green.
        self._submit("The Gate On Ash Walk Is Stuck.")
        self._submit("  the gate on ash walk is stuck!!  ")
        out = self._submit("the\u200bgate on ASH  walk is stuck…")
        self.assertEqual(out["disposition"], "overflowed",
                         "case, spacing, edge punctuation and INVISIBLE "
                         "codepoints must not buy a fresh burst — 200 "
                         "zero-width-padded copies once made 200 keys")
        self.assertEqual(
            self._submit("A genuinely different report.")["disposition"],
            "admitted", "different words are not a burst")

    def test_marks_are_the_word_in_scripts_that_use_them(self):
        # THE DOOR'S P1. Stripping every nonspacing mark left English
        # and Spanish untouched — NFKC composes their accents — so the
        # damage fell ENTIRELY on scripts where marks are LEXICAL. Thai
        # "there is a TIGER in the building" and "there is a SHIRT in
        # the building" became one key, as did a Thai sentence and its
        # own NEGATION. And three mechanisms aimed at the same people:
        # the tripwire lexicon is EN+ES only, so a non-English emergency
        # is not carved out; the strip made false collapse likely for
        # exactly those bodies; and a collapsed row lands in the LEP
        # lane W5-P2 built against starvation.
        cases = [("มีเสือในอาคาร", "มีเสื้อในอาคาร", "Thai tiger/shirt"),
                 ("ประตูไม่ล็อค", "ประตูไมล็อค", "Thai negation"),
                 ("कर्म", "करम", "Devanagari virama"),
                 ("שֶׁמֶן", "שָׁמָן", "Hebrew niqqud")]
        for a, b, label in cases:
            with self.subTest(label):
                self.assertNotEqual(
                    damper.content_key(a), damper.content_key(b),
                    f"{label}: two different reports share one key — a "
                    "real second report would be throttled as a repeat")
        # …while the meaningless characters still fold.
        self.assertEqual(
            damper.content_key("the\u200bgate is stuck"),
            damper.content_key("the gate is stuck"),
            "format characters must still be ignored")

    def test_a_collapsed_LEP_report_keeps_its_lane(self):
        # W5-P2 built the LEP lane because "an unverified LEP report
        # could starve at the intake layer beneath the floor built for
        # it". Deferral pushes a row behind every claimable one, so
        # deferring an LEP row reinstates that starvation — measured, an
        # LEP row queued FIRST lost to five later `normal` rows.
        for _ in range(4):
            self._submit("El grifo del baño del segundo piso gotea mucho.")
        rows = self._q(
            "SELECT priority, not_before FROM spine.intake_overflow")
        self.assertTrue(rows, "the LEP burst must queue")
        for priority, not_before in rows:
            self.assertEqual(priority, "lep_low_confidence")
            self.assertIsNone(
                not_before,
                "a protected lane must never be deferred behind the "
                "ordinary queue")

    def test_symbol_only_bodies_are_not_all_one_key(self):
        # The edge-strip ate an all-symbol body whole and every one of
        # them hashed the EMPTY string, so '!!!', '???' and '🔥🔥🔥'
        # shared one key — and a fire-emoji report collapsed into a
        # burst of two punctuation reports, with 🔥 outside the lexicon
        # so the emergency carve-out did not save it.
        self._submit("!!!")
        self._submit("???")
        self.assertEqual(self._submit("🔥🔥🔥")["disposition"], "admitted",
                         "distinct symbol-only reports share one key")

    def test_the_burst_window_is_short(self):
        # The clock's SHORTNESS is the entire no-salt argument, and it
        # had no witness: setting it to a century left the suite green.
        self.assertLessEqual(
            damper.BURST["window_seconds"], 300,
            "a long burst window turns a de-dup cache into a durable "
            "store of digests of members' words, which is precisely "
            "what the no-salt reasoning assumes it is not")

    def test_the_key_is_scoped_to_tenant_and_channel(self):
        # Two unwitnessed scopes: one tenant's burst must not throttle
        # another's, and one channel's must not throttle another's.
        self._submit("Shared words across two channels.")
        self._submit("Shared words across two channels.")
        other = submit_report(
            self.conn, tenant_id=T, source_channel="campus_email",
            reporter_ref="member-a@example.edu",
            verification_tier="unverified",
            content_text="Shared words across two channels.",
            provenance={"source": "campus_email", "chain": "direct"})
        self.assertEqual(other["disposition"], "admitted",
                         "one channel's burst throttled another's")
        self.assertEqual(
            self._q("SELECT count(DISTINCT source_channel) "
                    "FROM intake_meta.content_keys")[0][0], 2)
        # …and the TENANT leg, which was a comment claiming a witness
        # that the body never wrote.
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name,"
                " synthetic) VALUES (%s, 'burst-neighbour',"
                " 'Burst Neighbour College (synthetic)', true)"
                " ON CONFLICT DO NOTHING",
                ("00000000-0000-4000-8000-0000000000c3",))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        ("00000000-0000-4000-8000-0000000000c3",))
        try:
            other_tenant = submit_report(
                self.conn, tenant_id="00000000-0000-4000-8000-0000000000c3",
                source_channel="member_web",
                reporter_ref="member-a@example.edu",
                verification_tier="unverified",
                content_text="Shared words across two channels.",
                provenance={"source": "member_web", "chain": "direct"})
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T,))
        self.assertEqual(other_tenant["disposition"], "admitted",
                         "one tenant's burst throttled another's intake")

    def test_drained_overflow_becomes_a_real_report(self):
        cap = ADMISSION["unverified_per_window"]
        for i in range(cap):
            self._submit(f"Report {i}")
        self._submit("The queued one about a broken railing.")
        before = self._q("SELECT count(*) FROM spine.reports")[0][0]
        drained = drain_overflow(self.conn, tenant_id=T, source_channel="member_web",
                                limit=10)
        self.assertEqual(len(drained), 1)
        after = self._q("SELECT count(*) FROM spine.reports")[0][0]
        self.assertEqual(after, before + 1,
                         "a drained submission lands as a real typed "
                         "Report on the sealed path — the queue defers "
                         "intake, it never replaces it")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.intake_overflow "
                    "WHERE drained_at IS NULL")[0][0], 0)

    def test_two_drainers_never_double_land_door_f3(self):
        # DOOR F3 (P1, live-proven twice — crash schedule AND plain
        # concurrency): the drainer SELECTed without a lock and stamped
        # `drained_at` OUTSIDE intake_report's transaction, so one
        # submission landed TWICE in the INSERT-only sealed chain, where
        # a duplicate can never be removed. The repo cured this exact
        # class one file over with FOR UPDATE; the damper had not.
        import threading
        cap = ADMISSION["unverified_per_window"]
        for i in range(cap):
            self._submit(f"Report {i}")
        for i in range(6):
            self._submit(f"Queued submission {i}")
        barrier = threading.Barrier(2)
        counts = []

        def drain():
            conn = psycopg.connect(db_util.DSN, autocommit=True)
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T,))
            barrier.wait()
            counts.append(len(drain_overflow(conn, tenant_id=T, source_channel="member_web",
                                limit=10)))
            conn.close()

        threads = [threading.Thread(target=drain) for _ in range(2)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(sum(counts), 6,
                         "six queued rows must drain exactly six times "
                         "in total, however many drainers race")
        dupes = self._q(
            "SELECT content_text, count(*) FROM spine.reports "
            "GROUP BY content_text HAVING count(*) > 1")
        self.assertEqual(dupes, [],
                         "a duplicate in the INSERT-only chain can never "
                         "be removed — it must never be written")

    def test_drain_preserves_occurred_at_door_f5(self):
        # DOOR F5 (P2): occurred_at was carried into the queue correctly
        # and then dropped on the floor by the drain — in the very step
        # whose law is "never dropped".
        from datetime import datetime, timezone
        when = datetime(2026, 7, 31, 2, 14, tzinfo=timezone.utc)
        cap = ADMISSION["unverified_per_window"]
        for i in range(cap):
            self._submit(f"Report {i}")
        submit_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref="member-b@example.edu",
            verification_tier="unverified",
            content_text="It started during the night shift.",
            provenance={"source": "member_web", "chain": "direct"},
            occurred_at=when)
        drain_overflow(self.conn, tenant_id=T, source_channel="member_web",
                                limit=5)
        got = self._q(
            "SELECT occurred_at FROM spine.reports "
            "WHERE content_text = %s",
            "It started during the night shift.")
        self.assertEqual(got[0][0], when,
                         "the reporter's own 'when' must survive the queue")

    def test_drained_row_leaves_no_plaintext_behind_door_f4(self):
        # DOOR F4 (P1): the queue held raw content AND the reporter's
        # contact in `intake_overflow.payload` with no envelope, and the
        # row was only STAMPED on drain — so a crypto-shred reported
        # success while the plaintext and the contact sat in the queue
        # table. The same over-claim class the envelope cure already
        # caught once, recreated one table over, on person-implicating
        # content the shield law exists for.
        cap = ADMISSION["unverified_per_window"]
        for i in range(cap):
            self._submit(f"Report {i}")
        secret = "A sensitive account naming a supervisor."
        self._submit(secret, ref="night-custodian@example.edu")
        drain_overflow(self.conn, tenant_id=T, source_channel="member_web",
                                limit=5)
        left = self._q("SELECT count(*) FROM spine.intake_overflow "
                       "WHERE payload::text LIKE %s", f"%{secret}%")
        self.assertEqual(left[0][0], 0,
                         "the queue row must be GONE once its report "
                         "exists — the landed Report and its sealed "
                         "event are the record")
        refs = self._q("SELECT count(*) FROM spine.intake_overflow "
                       "WHERE payload::text LIKE %s",
                       "%night-custodian@example.edu%")
        self.assertEqual(refs[0][0], 0, "and the contact with it")

    def test_backlog_keeps_the_door_damped_door_f1(self):
        # DOOR F1 (P1): the window counted only overflow enqueued in the
        # last 60s, so an unbounded backlog stopped registering as load
        # and the door reopened to full rate while the queue grew
        # forever. Backlog is pressure, whatever its age.
        cap = ADMISSION["unverified_per_window"]
        for i in range(cap * 2):
            self._submit(f"Report {i}")
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.intake_overflow "
                "SET enqueued_at = now() - interval '2 hours'")
            cur.execute(
                "UPDATE spine.reports "
                "SET received_at = now() - interval '2 hours'")
        out = self._submit("Arriving while a stale backlog waits.")
        self.assertEqual(out["disposition"], "overflowed",
                         "an old backlog still damps the door — "
                         "otherwise the queue grows without bound")

    def test_cap_holds_under_concurrency_door_f6(self):
        # DOOR F6 (P2): check-then-act. 40 simultaneous submissions all
        # read a load below the cap and all admitted — the cap was
        # really cap + in-flight-workers. Every test submitted
        # sequentially, so the suite could not see it. Same TOCTOU class
        # the repo already cured for the deflection seal.
        import threading
        cap = ADMISSION["unverified_per_window"]
        n = cap + 20
        barrier = threading.Barrier(n)
        results = []
        lock = threading.Lock()

        def one(i):
            conn = psycopg.connect(db_util.DSN, autocommit=True)
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T,))
            barrier.wait()
            out = submit_report(
                conn, tenant_id=T, source_channel="member_web",
                reporter_ref=f"member-c{i}@example.edu",
                verification_tier="unverified",
                content_text=f"Simultaneous submission {i}.",
                provenance={"source": "member_web", "chain": "direct"})
            with lock:
                results.append(out["disposition"])
            conn.close()

        threads = [threading.Thread(target=one, args=(i,)) for i in range(n)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        admitted = results.count("admitted")
        self.assertEqual(len(results), n, "nothing is lost under load")
        self.assertLessEqual(admitted, cap,
                             f"the cap must be a CAP: {admitted} admitted "
                             f"against a cap of {cap}")

    def test_full_queue_still_drains_door_r2_1(self):
        # DOOR R2-1 (P1): my own F1 cure made it STRICTLY WORSE. Backlog
        # counted as load, and the drain was gated on headroom = cap -
        # load — so backlog >= cap meant headroom <= 0 and the drain
        # could never run. One flood permanently bricked unverified
        # intake, which is EVERY member report. The drain must not be
        # blocked by the very thing it exists to remove.
        cap = ADMISSION["unverified_per_window"]
        for i in range(cap * 3):
            self._submit(f"Flood {i}")
        with self.conn.cursor() as cur:  # the flood is over
            cur.execute("UPDATE spine.reports "
                        "SET received_at = now() - interval '2 hours'")
        # ~~`SELECT count(*) FROM spine.intake_overflow`, before and after,
        # with `after < before + 1`~~ — 2026-11-22, founder ruling 160
        # (#510): the runtime cannot delete, so a drained row STAYS, marked
        # `drained_at`, and only a DELETE could make the raw count fall.
        # "The queue" is the rows still WAITING (`damper.ACTIVE`). The
        # arrival may itself be queued, so the rows that were waiting
        # before it are counted without it: fewer of THEM wait now. Where
        # the arrival is queued this is the old arithmetic exactly; where
        # it is admitted it is stricter.
        arrival = "A calm-day arrival, long after the surge."
        before = self._q(
            "SELECT count(*) FROM spine.intake_overflow WHERE "
            + damper.ACTIVE)[0][0]
        self.assertGreaterEqual(before, cap)
        self._submit(arrival)
        after = self._q(
            "SELECT count(*) FROM spine.intake_overflow WHERE "
            + damper.ACTIVE + " AND payload->>'content_text' "
            "IS DISTINCT FROM %s", arrival)[0][0]
        self.assertLess(after, before,
                        "a full queue must still drain — otherwise one "
                        "flood bricks member intake forever and the "
                        "surface's promise is a lie")

    def test_unknown_channel_is_refused_at_entry_not_enqueued(self):
        # The same defect's root: the overflow path enqueued WITHOUT
        # validating, so the queue could hold a row the drain would
        # always choke on. Validate where the submission enters.
        #
        # **WHAT THIS ACTUALLY MEASURES, AFTER THE 2026-08-14 MUTATION
        # SWEEP (kept, annotated, never weakened):** that SOMETHING
        # refuses an unknown channel and nothing is enqueued — which is
        # true of `intake_report`'s own check on the ADMITTED branch this
        # test drives. `_validate`'s channel leg can be deleted and this
        # stays GREEN. The isolating twin that drives the OVERFLOW branch
        # — the one branch `intake_report` is not on — is
        # `test_an_UNROUTABLE_channel_PAST_THE_THROTTLE_is_refused_not_
        # QUEUED` at the foot of this class.
        #
        # **AND `_validate`'s TIER LEG IS SUBSUMED WITH NO WITNESS
        # POSSIBLE, WHICH IS A RESULT AND NOT A GAP.** Deleting
        # `verification_tier not in _ALLOWED_TIERS` leaves the module and
        # its wide neighbours GREEN, and no input can distinguish the two
        # copies: `damped` requires `verification_tier == "unverified"`,
        # so a tier the door would refuse is by construction never damped
        # and therefore always reaches `intake_report`, whose refusal is
        # the same sentence character for character. The leg is defense in
        # depth over an unreachable difference; writing an assertion for
        # it would be writing a comment, so this is the comment.
        with self.assertRaises(ValueError):
            submit_report(
                self.conn, tenant_id=T, source_channel="bogus_channel",
                reporter_ref="member-a@example.edu",
                verification_tier="unverified", content_text="x",
                provenance={"source": "member_web", "chain": "direct"})
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.intake_overflow")[0][0], 0)

    def test_any_undrainable_row_quarantines_door_r3a(self):
        # DOOR R3-A (P1): my quarantine wrapped only `_validate` — which
        # `intake_report` already does — leaving intake_report itself
        # OUTSIDE the try. So every other failure (bad provenance, null
        # content) propagated into the arriving member's submission AND
        # wedged the queue permanently: every later drain raised on the
        # same row, reintroducing R2-1's livelock through the poison
        # door. The catch must be as wide as the failure, and the
        # quarantine must ride a FRESH transaction, because the failed
        # row's own transaction is already aborted. This is fold.py's
        # standard, which I had modelled and then narrowed.
        import json
        cases = [
            ("provenance shape", {"source_channel": "member_web",
                                  "verification_tier": "unverified",
                                  "content_text": "x", "provenance": {}}),
            ("missing content", {"source_channel": "member_web",
                                 "verification_tier": "unverified",
                                 "provenance": {"source": "member_web",
                                                "chain": "direct"}}),
            ("null content", {"source_channel": "member_web",
                              "verification_tier": "unverified",
                              "content_text": None,
                              "provenance": {"source": "member_web",
                                             "chain": "direct"}}),
        ]
        for label, payload in cases:
            with self.subTest(label):
                with self.conn.cursor() as cur:
                    cur.execute("DELETE FROM intake_meta.content_keys")
                    cur.execute("DELETE FROM spine.intake_overflow")
                    cur.execute("DELETE FROM spine.staging_quarantine")
                    cur.execute(
                        "INSERT INTO spine.intake_overflow (tenant_id, "
                        "payload, priority) VALUES (%s, %s, 'normal')",
                        (T, json.dumps(payload)))
                text = f"A member arriving beside {label} poison."
                out = self._submit(text)
                self.assertIn(out["disposition"],
                              ("admitted", "overflowed"),
                              "the member's own report must survive")
                self.assertEqual(
                    self._q("SELECT count(*) FROM spine.reports "
                            "WHERE content_text = %s", text)[0][0], 1)
                self.assertEqual(
                    self._q("SELECT count(*) FROM spine.staging_quarantine"
                            )[0][0], 1, "the poison is dead-lettered")
                # ~~`SELECT count(*) FROM spine.intake_overflow` == 0~~ —
                # 2026-11-22, founder ruling 160 (#510): the runtime
                # cannot delete, so the row that left the queue stays,
                # marked and holding none of the person's words. Not
                # wedged means no row is left WAITING (`damper.ACTIVE`).
                self.assertEqual(
                    self._q("SELECT count(*) FROM spine.intake_overflow "
                            "WHERE " + damper.ACTIVE)[0][0], 0,
                    "and never wedges the queue")
                self.assertEqual(
                    self._q("SELECT drained_at IS NOT NULL, payload FROM "
                            "spine.intake_overflow"),
                    [(True, {"source_channel": "member_web"})],
                    "the row that left the queue is kept, marked, and "
                    "holds none of the person's words")
                self.assertEqual(
                    self._q("SELECT staging_row->'payload' FROM "
                            "spine.staging_quarantine"), [(payload,)],
                    "the dead letter holds what it held before")

    def test_TWO_RACING_DRAINERS_FILE_ONE_DEAD_LETTER_NOT_TWO(self):
        """**THE RE-DOOR'S WAVE-2 F-1, CURED BY 0110 AND WITNESSED HERE.**

        `_drain_locked` claims a queued row `FOR UPDATE SKIP LOCKED`, and when
        the row is poison its transaction ROLLS BACK — which RELEASES the
        claim — and only then writes the dead letter in a later transaction.
        Two drainers therefore both claimed row X, both rolled back, and both
        filed a dead letter for it:

            A  claim X · poison · ROLLBACK        (X claimable again)
            B  claim X · poison · ROLLBACK
            A  INSERT quarantine(X) ; DELETE X    COMMIT
            B  INSERT quarantine(X) ; DELETE X    COMMIT

        TWO open quarantine rows for ONE person's ONE report — both on the
        operator's surface, both past `readmit_quarantined`'s per-ROW CAS,
        both re-admitting 200/admitted, and one reporter's one report becoming
        TWO desk cards with no 409 anywhere.

        **THE REPLAY IS DETERMINISTIC AND USES THE PRODUCTION ARM'S OWN
        BYTES.** The first dead letter is written by the REAL drain, and the
        second write is the first row's `staging_row` and `reason` READ BACK
        and re-INSERTed — never a payload retyped here. So if a later hand
        stops stamping `overflow_id` into the evidence, the index's key goes
        NULL, NULLs never collide, and this witness fails on the assertion
        that says so rather than passing over a dedupe that stopped
        deduplicating.

        RED-first (2026-08-21, measured): with `0110` moved out of
        `db/migrations` and the database rebuilt from zero, the second INSERT
        LANDS — this fails on `UniqueViolation not raised`, and the count
        assertion one line below it reads 2, which is the harm itself.
        """
        import json
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM intake_meta.content_keys")
            cur.execute("DELETE FROM spine.intake_overflow")
            cur.execute("DELETE FROM spine.staging_quarantine")
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, "
                "priority) VALUES (%s, %s, 'normal')",
                (T, json.dumps({"source_channel": "member_web",
                                "verification_tier": "unverified",
                                "content_text": "x", "provenance": {}})))
        # DRAINER A — the real one, all the way through the real arm.
        drain_overflow(self.conn, tenant_id=T, source_channel="member_web",
                       limit=5)
        rows = self._q("SELECT quarantine_id, staging_row, reason FROM "
                       "spine.staging_quarantine")
        self.assertEqual(len(rows), 1, "the poison row was not dead-lettered, "
                                       "so there is nothing to race over")
        qid, staging_row, reason = rows[0]
        # THE INDEX'S KEY IS THE WRITER'S, SAID OUT LOUD. A partial unique on
        # an expression that is NULL deduplicates NOTHING, silently.
        self.assertIsNotNone(
            staging_row.get("overflow_id"),
            "the poison arm no longer stamps the queued row's own identity "
            "into the evidence it preserves, so 0110's key is NULL and its "
            "index refuses nothing: " + repr(staging_row))

        # DRAINER B — the loser, replayed with A's own bytes.
        with self.assertRaises(psycopg.errors.UniqueViolation) as caught:
            with psycopg.connect(db_util.DSN, autocommit=True) as other:
                with other.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                                (T,))
                    cur.execute(
                        "INSERT INTO spine.staging_quarantine (tenant_id, "
                        "staging_row, reason) VALUES (%s,%s,%s)",
                        (T, json.dumps(staging_row), reason))
        self.assertEqual(
            caught.exception.diag.constraint_name,
            "staging_quarantine_one_open_dead_letter_per_overflow_row",
            "the second dead letter was refused by something OTHER than "
            "0110's index, so this witness is measuring a different law")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.staging_quarantine")[0][0], 1,
            "two dead letters for one destroyed report — one person's one "
            "report becomes two desk cards, both re-admittable, no 409")

        # THE DISCRIMINATOR: the index refuses a DUPLICATE, not a dead letter.
        # A different queued row still files, or "one row" would be equally
        # true of an index that refused everything.
        other_row = dict(staging_row, overflow_id=str(uuid.uuid4()))
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.staging_quarantine (tenant_id, "
                "staging_row, reason) VALUES (%s,%s,%s)",
                (T, json.dumps(other_row), reason))
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.staging_quarantine")[0][0], 2,
            "a dead letter for a DIFFERENT queued row was refused — the index "
            "is not partial by overflow row at all")

        # …AND IT IS PARTIAL, WHICH IS WHY THE RECORD STAYS APPENDABLE. Once a
        # named human has re-admitted the row it leaves the index, so history
        # accumulates and only the OPEN set is constrained.
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.staging_quarantine SET reconciled_at = now(), "
                "reconciled_by = 'ops-lead', reconciled_reason = 'the defect "
                "behind it is cured' WHERE quarantine_id = %s", (qid,))
            cur.execute(
                "INSERT INTO spine.staging_quarantine (tenant_id, "
                "staging_row, reason) VALUES (%s,%s,%s)",
                (T, json.dumps(staging_row), reason))
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.staging_quarantine")[0][0], 3,
            "a re-admitted row still occupies the index, so the dead-letter "
            "record has become un-appendable — the one thing it may never be")

    def test_empty_content_refused_at_entry(self):
        # R3-A's sibling P3: content_text=None was refused only by
        # accident, via an AttributeError deep inside the priority
        # computation — after the lock and after the drain.
        for bad in (None, ""):
            with self.subTest(repr(bad)):
                with self.assertRaises(ValueError):
                    submit_report(
                        self.conn, tenant_id=T,
                        source_channel="member_web",
                        reporter_ref="member-a@example.edu",
                        verification_tier="unverified", content_text=bad,
                        provenance={"source": "member_web",
                                    "chain": "direct"})

    def test_infrastructure_failure_never_files_a_good_row_as_poison(self):
        # DOOR R4-A (P1): `except Exception` distinguished poison from
        # infrastructure only by WHETHER THE CONNECTION STILL WORKED —
        # so the worse the breakage, the safer the outcome, which is an
        # accident rather than a decision. A plain lock wait (what
        # ALTER TABLE / CREATE INDEX / VACUUM FULL take) deleted a
        # perfectly good member report, filed it as "undrainable", and
        # returned SUCCESS. The sealed reason asserted something about
        # the DATA that the code had no basis for.
        #
        # The axis matters: R3-A widened the catch over data SHAPES —
        # correct. This narrows it over failure CLASS — also correct,
        # and the opposite direction. Poison is about the row; a lock
        # timeout is about the world.
        cap = ADMISSION["unverified_per_window"]
        for i in range(cap):
            self._submit(f"Report {i}")
        good = "A perfectly good report, waiting in line."
        self._submit(good)
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.intake_overflow")[0][0], 1)

        blocker = psycopg.connect(db_util.DSN, autocommit=False)
        drainer = psycopg.connect(db_util.DSN, autocommit=True)
        try:
            with blocker.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T,))
                cur.execute("LOCK TABLE spine.reports "
                            "IN ACCESS EXCLUSIVE MODE")
            with drainer.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T,))
                cur.execute("SET statement_timeout = 500")
            with self.assertRaises(Exception):
                drain_overflow(drainer, tenant_id=T, source_channel="member_web",
                                limit=5)
        finally:
            blocker.rollback()
            blocker.close()
            drainer.close()

        self.assertEqual(
            self._q("SELECT count(*) FROM spine.intake_overflow "
                    "WHERE payload::text LIKE %s", f"%{good}%")[0][0], 1,
            "a good row must survive a lock timeout, still claimable")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.staging_quarantine")[0][0],
            0, "and must NEVER be filed as poison — the code has no "
               "basis for that claim about the data")

    def test_bad_provenance_refused_at_entry_door_r4b(self):
        # DOOR R4-B (P3): entry validated 3 of the 5 fields it persists,
        # so a bad provenance was accepted, the reporter was told
        # "queued — it will be picked up", and it silently never would
        # be. Refuse it where the reporter can still be told.
        for bad in ([], {}, None, {"source": "x"}):
            with self.subTest(repr(bad)):
                with self.assertRaises(ValueError):
                    submit_report(
                        self.conn, tenant_id=T,
                        source_channel="member_web",
                        reporter_ref="member-a@example.edu",
                        verification_tier="unverified",
                        content_text="A report with bad provenance.",
                        provenance=bad)
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.intake_overflow")[0][0], 0)

    def test_world_shaped_failures_never_delete_a_good_row_door_r5a(self):
        # DOOR R5-A (P2): the world/poison tuple was missing three
        # members. psycopg's OWN definition of InterfaceError is "an
        # error related to the database INTERFACE rather than the
        # database itself" — that is the world, by the library's words,
        # and it was being filed as poison with a sealed reason blaming
        # the data. MemoryError and OSError/TimeoutError likewise, and
        # those two do NOT self-mitigate: on a healthy connection they
        # destroy a good member's report.
        from unittest import mock
        import psycopg as pg
        world = [pg.InterfaceError("connection closed"),
                 MemoryError("out of memory"),
                 TimeoutError("socket timed out"),
                 OSError("network unreachable")]
        for exc in world:
            with self.subTest(type(exc).__name__):
                with self.conn.cursor() as cur:
                    cur.execute("DELETE FROM intake_meta.content_keys")
                    cur.execute("DELETE FROM spine.intake_overflow")
                    cur.execute("DELETE FROM spine.staging_quarantine")
                    cur.execute("DELETE FROM spine.reports")
                cap = ADMISSION["unverified_per_window"]
                for i in range(cap):
                    self._submit(f"Report {i}")
                self._submit("A good report the world must not eat.")
                with mock.patch(
                        "packages.spine.intake.damper.intake_report",
                        side_effect=exc):
                    with self.assertRaises(type(exc)):
                        drain_overflow(self.conn, tenant_id=T, source_channel="member_web",
                                limit=5)
                self.assertEqual(
                    self._q("SELECT count(*) FROM spine.intake_overflow"
                            )[0][0], 1,
                    "a world-shaped failure leaves the row CLAIMABLE")
                self.assertEqual(
                    self._q("SELECT count(*) FROM spine.staging_quarantine"
                            )[0][0], 0,
                    "and never seals a reason blaming data that was fine")

    def test_data_failures_are_still_poison_door_r5a(self):
        # The other side of the same cut: widening the world set must
        # not reopen R3-A. A row-shaped failure stays dead-lettered.
        import json
        payload = {"source_channel": "member_web",
                   "verification_tier": "unverified",
                   "content_text": "x", "provenance": {}}
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, "
                "priority) VALUES (%s, %s, 'normal')",
                (T, json.dumps(payload)))
        drain_overflow(self.conn, tenant_id=T, source_channel="member_web",
                                limit=5)
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.staging_quarantine")[0][0],
            1, "poison is still poison")
        # ~~`SELECT count(*) FROM spine.intake_overflow` == 0~~ —
        # 2026-11-22, founder ruling 160 (#510): the row that left the
        # queue stays, marked and holding none of the person's words; no
        # row is left WAITING (`damper.ACTIVE`).
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.intake_overflow WHERE "
                    + damper.ACTIVE)[0][0], 0)
        self.assertEqual(
            self._q("SELECT drained_at IS NOT NULL, payload FROM "
                    "spine.intake_overflow"),
            [(True, {"source_channel": "member_web"})])
        self.assertEqual(
            self._q("SELECT staging_row->'payload' FROM "
                    "spine.staging_quarantine"), [(payload,)])

    def test_bad_occurred_at_refused_at_entry_door_r5b(self):
        # DOOR R5-B (P3): R4-B named TWO fields; I moved provenance to
        # entry and left occurred_at behind, so the reporter was still
        # told "queued — it will be picked up" and silently received a
        # human-reconciliation item instead.
        for bad in ("not-a-timestamp", {"y": 1}, [], 42):
            with self.subTest(repr(bad)):
                with self.assertRaises(ValueError):
                    submit_report(
                        self.conn, tenant_id=T,
                        source_channel="member_web",
                        reporter_ref="member-a@example.edu",
                        verification_tier="unverified",
                        content_text="A report with a bad occurred_at.",
                        provenance={"source": "member_web",
                                    "chain": "direct"},
                        occurred_at=bad)
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.intake_overflow")[0][0], 0)

    def test_odd_but_valid_timestamp_dialects_land_door_r6(self):
        # DOOR R6 (P3): `fromisoformat` accepts ISO week dates;
        # `timestamptz` does not. So exactly one shape was accepted at
        # entry with "queued — it will be picked up" and then silently
        # dead-lettered. The close is a SIMPLIFICATION: parse once, and
        # let validation and persistence speak one dialect by
        # construction — which shuts the whole class, not the instance.
        cap = ADMISSION["unverified_per_window"]
        for i in range(cap):
            self._submit(f"Report {i}")
        submit_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref="member-a@example.edu",
            verification_tier="unverified",
            content_text="An ISO week date from some adapter.",
            provenance={"source": "member_web", "chain": "direct"},
            occurred_at="2026-W31-5")
        drain_overflow(self.conn, tenant_id=T, source_channel="member_web",
                                limit=5)
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.staging_quarantine")[0][0],
            0, "a shape entry ACCEPTED must not dead-letter at drain")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.reports "
                    "WHERE content_text = %s",
                    "An ISO week date from some adapter.")[0][0], 1)

    def test_queue_age_is_observable(self):
        # W14-2: the quiet-veto clock regime starts at card birth, so the
        # PRE-CARD queue needs its own age floor. Sustained age past the
        # seed is a paged incident — the age must at minimum be QUERYABLE
        # and reported, or the alarm can never be built on it.
        cap = ADMISSION["unverified_per_window"]
        for i in range(cap + 1):
            self._submit(f"Report {i}")
        from packages.spine.intake.damper import overflow_age_seconds
        age = overflow_age_seconds(self.conn, tenant_id=T)
        self.assertIsNotNone(age)
        self.assertGreaterEqual(age, 0)

    # ── the damper's OWN read paths, at flood scale (door F12 → 0008) ──
    #
    # A denial-of-service defence whose own cost grows with the attack is
    # not a defence. Before migration 0008 the admission check read EVERY
    # report the tenant had ever written — on the arrival path, twice per
    # submission — and the claim sorted the tenant's whole queue to take
    # one row.
    #
    # Every plan test below EXPLAINs the module's OWN statement constant,
    # never a copy, and asserts the SERVING INDEX BY NAME. The name is
    # not decoration: the first version asserted only "no Seq Scan" plus
    # "some Index", and the 0008 door mutation-tested it — with
    # `reports_admission_window` DROPPED and a realistic multi-tenant
    # table, the planner fell back to the pre-existing
    # `reports_tenant_report_unique`, produced a Bitmap Heap Scan that
    # read every report the tenant ever wrote, and the assertions PASSED.
    # A green that survives deleting the thing under test is decoration
    # with a passing grade. Name the index, exactly as this repo's own
    # harness names the constraint it expects a refusal from.
    FLOOD = 2000

    def _seed_flood(self):
        """A tenant with a long history and a deep queue."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                        "RETURNING card_id", (T,))
            card = cur.fetchone()[0]
            # Old on purpose, and this is the production shape rather
            # than a convenience: the cap bounds in-window reports to
            # ~20, so at any real scale nearly every report is OUTSIDE
            # the 60s window. That is what gives the predicate its
            # SELECTIVITY — which is why the planner chooses the index
            # at all. (Table size alone is what makes the seq scan
            # expensive; selectivity is what makes the index win.)
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, verification_tier, content_text, "
                "provenance, received_at, intake_priority) SELECT %s, %s, "
                "'member_web', 'unverified', 'seed', '{}', "
                "now() - interval '1 day', 'normal' "
                "FROM generate_series(1, %s)", (T, card, self.FLOOD))
            # The priority is left to its DEFAULT: no plan under test
            # turns on the distribution. That the law's ORDER holds is a
            # different property, proven by
            # test_overflow_orders_tripwire_and_lep_first.
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload) "
                "SELECT %s, '{\"source_channel\": \"member_web\"}' "
                "FROM generate_series(1, %s)", (T, self.FLOOD))
            cur.execute("ANALYZE spine.reports")
            cur.execute("ANALYZE spine.intake_overflow")

    def _plan(self, sql, params):
        with self.conn.cursor() as cur:
            cur.execute("EXPLAIN " + sql, params)
            return "\n".join(row[0] for row in cur.fetchall())

    def test_admission_count_is_indexed_at_flood_scale(self):
        self._seed_flood()
        plan = self._plan(
            damper._ADMISSION_COUNT_SQL,
            (T, "member_web", ADMISSION["window_seconds"]))
        self.assertNotIn(
            "Seq Scan on reports", plan,
            "the admission check reads every report ever written — the "
            f"DoS defence's own cost grows with the flood:\n{plan}")
        # \b, not a bare substring: `using reports_admission_window_v2`
        # would satisfy a prefix match and quietly mean a different index.
        self.assertRegex(
            plan, r"using reports_admission_window\b",
            "served by SOME index is not the claim — it must be the one "
            f"0008 built for this predicate:\n{plan}")

    def test_drain_claim_is_indexed_at_flood_scale(self):
        self._seed_flood()
        plan = self._plan(damper._CLAIM_SQL, (T, "member_web"))
        self.assertNotIn(
            "Seq Scan on intake_overflow", plan,
            f"claiming ONE row reads the whole queue:\n{plan}")
        self.assertNotIn(
            "Sort", plan,
            "the queue is re-sorted to claim one row, per row, on the "
            f"arrival path — the order belongs in the index:\n{plan}")
        # ENUMERATION, 2026-11-22 (#510, migration 0141): ~~`using
        # intake_overflow_claim_by_channel\b`~~. 0141 adds the same
        # expression partial on `drained_at IS NULL` (the claim's own
        # predicate, ruling 160), and the planner now prefers it. Either
        # carries the law's order: 0010's is pinned by
        # test_claim_order_matches_the_law below, 0141's by
        # test_overflow_mark_and_scrub's plan witness, which also seeds
        # the done rows that make the partial one matter.
        self.assertRegex(
            plan, r"using intake_overflow_(waiting_)?claim_by_channel\b",
            "the claim must ride the expression index whose expression "
            f"MATCHES _CLAIM_SQL's — bind the list and it silently "
            f"stops being used:\n{plan}")

    def test_appeal_count_is_indexed_at_flood_scale(self):
        # Door 5064's A9 (2026-10-11, ruling 252; maker 4976): the THIRD hot
        # statement — every `member_web` arrival counts the window's appeals
        # (`window_counts`), twice, under the per-channel lock, and
        # `spine.appeals` is permanent (0112), so a seq scan grows forever.
        # Old appeals at flood scale, as the reports above: the window's
        # selectivity is what makes the index win.
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.appeals (tenant_id, opened_by, concerns, "
                "created_at) SELECT %s, 'flood@example.edu', '{}', "
                "now() - interval '1 day' FROM generate_series(1, %s)",
                (T, self.FLOOD))
            cur.execute("ANALYZE spine.appeals")
        plan = self._plan(damper._APPEAL_COUNT_SQL,
                          (T, ADMISSION["window_seconds"]))
        self.assertNotIn(
            "Seq Scan on appeals", plan,
            "every arrival counts every appeal ever written — the cap's own "
            f"cost grows with a table nothing may delete from:\n{plan}")
        self.assertRegex(
            plan, r"using appeals_by_clock\b",
            "served by SOME index is not the claim — it must be the one "
            f"0132 built for this predicate:\n{plan}")

    def test_queue_age_read_is_indexed_at_flood_scale(self):
        # The alarm must not slow down as the queue it watches grows.
        # `enqueued_at` sits THIRD in the claim index, behind an
        # unconstrained `priority`, so no MIN optimisation is possible
        # there — leg 4's own reading needs its own index (door P2-2).
        self._seed_flood()
        plan = self._plan(
            "SELECT EXTRACT(EPOCH FROM now() - min(enqueued_at)) "
            "FROM spine.intake_overflow WHERE tenant_id = %s", (T,))
        self.assertRegex(
            plan, r"using intake_overflow_age\b",
            "leg 4's queue-age alarm scans the whole queue — an alarm "
            f"that degrades with its subject fails when needed:\n{plan}")

    #: a second campus sharing the table — fictional, like every other
    NEIGHBOUR = "00000000-0000-4000-8000-0000000000b2"

    def test_a_neighbours_flood_does_not_slow_this_tenants_intake(self):
        # Door F2, sharpened by its own first run. The `LIMIT cap` bounds
        # the rows RETURNED, never the rows SCANNED: a LIMIT over a Seq
        # Scan stops after `cap` MATCHING rows. For the FLOODING tenant
        # its own rows are everywhere, so the LIMIT alone is enough and
        # the planner rightly picks a seq scan — which is why a
        # single-tenant seed proves nothing here and my first version of
        # this test asserted a plan PostgreSQL was correct to refuse.
        #
        # The shape that bites is the QUIET tenant sharing a table with a
        # flooded neighbour: sparse in the heap, so an unindexed read
        # skips past every one of the neighbour's rows to find its own
        # (the door measured 207 buffers against 3). That is a
        # CROSS-TENANT amplification — one campus's flood taxing another
        # campus's arrivals — and it is exactly what a structural,
        # per-tenant limiter must never permit.
        with self.conn.cursor() as cur:
            cur.execute(
                # No ON CONFLICT: the container is rebuilt per class, so
                # a conflict here would mean a real slug/uuid mistake and
                # should be loud rather than swallowed.
                "INSERT INTO spine.tenants (tenant_id, slug, display_name,"
                " synthetic) VALUES (%s, 'neighbour-college',"
                " 'Neighbour College (synthetic)', true)", (self.NEIGHBOUR,))
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload) "
                "SELECT %s, '{\"source_channel\": \"member_web\"}' "
                "FROM generate_series(1, %s)", (self.NEIGHBOUR, self.FLOOD))
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload) "
                "SELECT %s, '{\"source_channel\": \"member_web\"}' "
                "FROM generate_series(1, 3)", (T,))
            cur.execute("ANALYZE spine.intake_overflow")
        plan = self._plan(
            damper._BACKLOG_COUNT_SQL,
            (T, ADMISSION["unverified_per_window"]))
        self.assertNotIn(
            "Seq Scan on intake_overflow", plan,
            "a quiet tenant's admission path reads past its neighbour's "
            f"whole flood — one campus taxing another:\n{plan}")
        # BOTH acceptable servers named, not one. The backlog read needs
        # only a tenant-leading index, and since 0010 there are two of
        # them — pinning whichever the planner happens to prefer would
        # pin an accident, and a green test that breaks when the planner
        # changes its mind teaches people to edit tests. If BOTH vanish
        # the plan falls to a sequential scan and the assertion above
        # fires, which is the property that actually matters.
        # ENUMERATION, 2026-11-22 (#510, migration 0141): ~~`using
        # intake_overflow_(age|claim_by_channel)\b`~~. 0141 adds two more
        # tenant-leading servers, partial on the backlog's own
        # `drained_at IS NULL`, and the planner now prefers one of them.
        self.assertRegex(
            plan, r"using intake_overflow_(waiting_)?(age|claim_by_channel)"
                  r"\b", plan)

    def test_backlog_read_saturates_at_the_cap(self):
        # Door P2-1. The damper never needs the COUNT, only the
        # predicate `landed + queued >= cap`, so counting past the cap
        # buys nothing and costs Θ(queue) — twice per submission, which
        # made the defence's own work quadratic in the flood.
        self._seed_flood()
        cap = ADMISSION["unverified_per_window"]
        landed, queued = damper.window_counts(
            self.conn, tenant_id=T, source_channel="member_web")
        self.assertEqual(
            queued, cap,
            f"the backlog read counted past the cap ({queued} of "
            f"{self.FLOOD} queued) — it is a pressure signal, not a "
            "census")
        # And the saturation is DECISION-IDENTICAL: still damped.
        self.assertGreaterEqual(landed + queued, cap)
        self.assertEqual(self._submit("Arriving into a deep queue.")
                         ["disposition"], "overflowed")

    def test_claim_order_matches_the_law(self):
        # The repo already learned this one migration over: 0003's CHECK
        # lists are pinned to the statespec enums because "hand-verified
        # once is free to drift silently; this is not." The claim order
        # now lives in THREE places that must agree — the declaration
        # here, the inline list in _CLAIM_SQL, and 0008's index
        # expression. Drift between the last two is SILENT (the index
        # simply stops being used), so it is pinned at the source too.
        import pathlib
        import re

        def literal_list(sql, what):
            """The ARRAY literal as an ORDERED list — never a substring.

            This witness has now been empty FOUR times, each time
            because it read a PROXY for the law rather than the law:
              1. it searched the whole migration FILE, so the order
                 appearing in prose passed while the index put the
                 EMERGENCY LAST;
              2. anchored to the CREATE INDEX statement, a `--` comment
                 INSIDE the statement satisfied it just as well;
              3. stripping `--` with a regex, a `/* … */` decoy did the
                 same — and that regex could not tell a comment from a
                 `--` inside a string (see sqltext.strip_comments);
              4. even with exactly ONE literal in the law's order, the
                 ORDER BY can be built by something else entirely
                 (`string_to_array('normal,…', ',')`) and this passes.

            **SO SAY WHAT THIS DOES AND DOES NOT PROVE.** It proves the
            ARRAY literal present is the law's list, in the law's order.
            It does NOT prove that literal is what the ORDER BY reads —
            no text scan can, because the ordering is a property of the
            RUNNING QUERY. That property is witnessed where it lives:
            `test_overflow_orders_tripwire_and_lep_first` drains real
            rows and checks the order they come back in, and it is the
            only test that catches a consistent both-halves sabotage.
            This one is the cheap tripwire in front of it, not the guard.
            """
            clean = strip_comments(sql)
            lits = re.findall(r"ARRAY\[([^\]]+)\]", clean)
            self.assertEqual(
                len(lits), 1,
                f"{what}: expected exactly ONE ARRAY literal, found "
                f"{len(lits)} — an ambiguous statement cannot be checked")
            return [v.strip().strip("'") for v in lits[0].split(",")]

        law = list(damper.PRIORITY_ORDER)
        self.assertEqual(literal_list(damper._CLAIM_SQL, "_CLAIM_SQL"), law,
                         "_CLAIM_SQL's inline list is not the law's order")
        # The claim order's SECOND half, which the fourth door found
        # witnessed by nothing: "tenant → the LAW's order → OLDEST
        # FIRST". Deleting `enqueued_at` from the ORDER BY leaves the
        # whole suite green because the index supplies the order anyway
        # (see test_same_priority_drains_oldest_first for why no
        # behavioural test here can separate the two). A TRIPWIRE, then
        # — stated as one.
        self.assertRegex(
            strip_comments(damper._CLAIM_SQL),
            r"ORDER BY .*,\s*enqueued_at\s+LIMIT",
            "the claim no longer asks for OLDEST FIRST — today the "
            "index still supplies it, so nothing else in this suite "
            "would notice, and a same-priority emergency could starve "
            "behind newer arrivals the moment a plan changed")
        migrations = pathlib.Path(
            damper.__file__).resolve().parents[3] / "db/migrations"
        idx = (migrations / "0010_overflow_channel.sql").read_text()
        stmt = re.search(
            r"CREATE INDEX intake_overflow_claim_by_channel.*?;", idx, re.S)
        self.assertIsNotNone(stmt, "0010's claim index statement vanished")
        self.assertEqual(
            literal_list(stmt.group(0), "0010's claim index"), law,
            "0010's index expression is not the law's order — the claim "
            "would silently fall back to a full scan and a sort")
        # …and the vocabulary itself is still the schema's closed set.
        check = (migrations / "0004_intake_and_cures.sql").read_text()
        m = re.search(r"CHECK \(priority IN \(([^)]+)\)\)", check)
        self.assertIsNotNone(m, "0004's priority CHECK vanished")
        self.assertEqual(set(re.findall(r"'([a-z_]+)'", m.group(1))),
                         set(damper.PRIORITY_ORDER))
        # TWO MORE COPIES, added by §5.1a(iv)'s triage floor and caught
        # by a door before they could drift. `order.py`'s `_LAW` is the
        # ordering the operator's queue is sorted by, and 0013's CHECK
        # is the vocabulary the column admits. A divergence between them
        # makes `array_position` return NULL and the card falls back to
        # `normal` — SILENTLY, which is the whole reason this test
        # exists.
        # RE-AIMED at 0018. The law array used to be `order.py`'s `_LAW`;
        # the floor moved into `spine.card_triage_signals` when the
        # console turned out to carry a SECOND, contradicting ranking.
        # Read from the migration, exactly as this test already reads
        # 0010's and 0013's copies — the guard is "every copy of this
        # order agrees", so it must follow the copy, not the file it
        # used to live in.
        signals = (migrations / "0018_one_triage_order.sql").read_text()
        m3 = re.search(r"ARRAY\['tripwire_lexicon'[^\]]*\]", signals)
        self.assertIsNotNone(m3, "0018's law array vanished")
        self.assertEqual(literal_list(m3.group(0), "0018 law array"), law,
                         "the triage floor sorts by a different order than "
                         "the claim does")
        floor = (migrations / "0013_triage_floor.sql").read_text()
        m2 = re.search(r"CHECK \(intake_priority IN\s*\(([^)]+)\)\)", floor)
        self.assertIsNotNone(m2, "0013's intake_priority CHECK vanished")
        self.assertEqual(set(re.findall(r"'([a-z_]+)'", m2.group(1))),
                         set(damper.PRIORITY_ORDER))

    # ═══ THE SECOND VACUOUS-WITNESS SWEEP (2026-08-14) ════════════════════
    # `_validate` exists to refuse a submission WHERE IT ENTERS, because
    # `intake_report` — which checks the same fields — is NOT ON THE
    # OVERFLOW PATH: past the throttle `submit_report` writes the payload
    # straight into `spine.intake_overflow` and tells the reporter it was
    # received. Every witness for those legs submitted into an EMPTY
    # window, i.e. the ADMITTED branch, where `intake_report` refuses
    # three lines later and the two are indistinguishable. Deleting the
    # channel leg, the provenance-legs loop, or the ISO-8601 leg left this
    # module GREEN. The witnesses below drive the OTHER branch.

    def _past_the_throttle(self):
        """Fill the window AND the queue, then say so. `damped` is
        `landed + queued >= cap` and the BACKLOG term is TENANT-wide and
        saturates at `cap`, so once the queue is full every unverified
        arrival — on ANY channel, including one that does not exist — takes
        the OVERFLOW branch, which is the branch `intake_report` is not on.

        The burst route does NOT reach it, and that is measured rather
        than assumed: `record_content_key` writes inside the same
        `conn.transaction()` that `intake_report` then raises out of, so a
        submission that fails rolls its own burst count back and the third
        identical attempt is still the first."""
        cap = ADMISSION["unverified_per_window"]
        for i in range(cap * 2):
            self.assertIn(self._submit(f"Flood {i}.")["disposition"],
                          ("admitted", "overflowed"))
        landed, queued = damper.window_counts(
            self.conn, tenant_id=T, source_channel="member_web")
        self.assertGreaterEqual(
            landed + queued, cap,
            "the window is not past the cap, so the next arrival takes the "
            "ADMITTED branch and this witness measures `intake_report`")
        _l, q_bogus = damper.window_counts(
            self.conn, tenant_id=T, source_channel="bogus_channel")
        self.assertGreaterEqual(
            q_bogus, cap,
            "the backlog term does not reach a channel with no traffic of "
            "its own, so an unroutable arrival would still be ADMITTED")
        return self._q("SELECT count(*) FROM spine.intake_overflow")[0][0]

    def _submit_raw(self, text, **kw):
        return submit_report(
            self.conn, tenant_id=T, content_text=text,
            **{**dict(source_channel="member_web",
                      reporter_ref="member-a@example.edu",
                      verification_tier="unverified",
                      provenance={"source": "member_web",
                                  "chain": "direct"}),
               **kw})

    def test_an_UNROUTABLE_channel_PAST_THE_THROTTLE_is_refused_not_QUEUED(
            self):
        """**`_validate`'s channel leg had no witness.**
        `test_unknown_channel_is_refused_at_entry_not_enqueued` submits
        into an empty window, so the arrival is ADMITTED and
        `intake_report` raises the very same `ValueError` from its own
        `source_channel not in _ALLOWED_CHANNELS`. Deleting `_validate`'s
        leg left that test green.

        WHAT IT COSTS: past the throttle `submit_report` returns
        `overflowed` WITHOUT EVER CALLING `intake_report` — the surface
        renders that as *"received, not yet processed"*. The queued row
        can never land, and the door corrected the mechanism by which:
        it is NOT dead-lettered by a later drain, because no drain ever
        SEES it. `0010`'s GENERATED expression yields NULL for a channel
        it does not recognise, so the row is invisible to `_CLAIM_SQL`
        and is destroyed instead by `sweep_unchanneled` — under *"queue
        row names no usable source_channel"*, which is true of this row
        and (as F2's witnesses below show) has been false of others. A
        member was told their report would be picked up, and the record
        ends with it filed as poison. That is verbatim the defect this
        module's own comment says entry validation exists to close —
        *"the overflow path used to accept unvalidated input"* — and the
        branch it never drove.

        RED-first (2026-08-14): with `if source_channel not in
        ALLOWED_CHANNELS:` replaced by `if False:` the submission below
        returns `overflowed` and the queue grows by one.
        """
        queued = self._past_the_throttle()
        # THE POSITIVE CONTROL, and it is the same branch: one more
        # LAWFUL arrival is QUEUED, so "no row was added" below is the
        # refusal and not a throttle that has stopped queueing anything.
        self.assertEqual(
            self._submit_raw("A lawful arrival, past the cap.")[
                "disposition"], "overflowed",
            "a lawful arrival was not queued — this witness cannot reach "
            "the overflow branch it is about")
        queued += 1
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.intake_overflow")[0][0],
            queued)
        with self.assertRaises(ValueError) as caught:
            self._submit_raw("An unroutable arrival, past the cap.",
                             source_channel="bogus_channel")
        self.assertIn("source_channel", str(caught.exception))
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.intake_overflow")[0][0],
            queued,
            "a submission naming a channel nothing can route was QUEUED "
            "rather than refused: the reporter is told it will be picked "
            "up, and every drain dead-letters it instead")

    def test_a_BAD_PROVENANCE_PAST_THE_THROTTLE_is_refused_not_QUEUED(self):
        """**`_validate`'s `for leg in ("source", "chain")` loop had no
        witness.** Door R4-B's own sentence is *"refuse it while the
        reporter is still there to be told"*, and
        `test_bad_provenance_refused_at_entry_door_r4b` submits into an
        empty window — the ADMITTED branch, where `intake_report` runs the
        identical loop. Deleting `_validate`'s loop left the module green.

        The consequence is the channel leg's exactly: past the throttle
        the row is QUEUED with a provenance the seal boundary will always
        refuse, so the member is told "received" and the record ends in
        `staging_quarantine`.

        RED-first (2026-08-14): with `for leg in ("source", "chain")`
        changed to `for leg in ():` each submission below returns
        `overflowed` and the queue grows.
        """
        queued = self._past_the_throttle()
        self.assertEqual(
            self._submit_raw("A lawful arrival, past the cap.")[
                "disposition"], "overflowed",
            "a lawful arrival was not queued — this witness cannot reach "
            "the overflow branch it is about")
        queued += 1
        for missing, prov in (("source", {"chain": "direct"}),
                              ("chain", {"source": "member_web"})):
            with self.subTest(missing=missing):
                with self.assertRaises(ValueError) as caught:
                    self._submit_raw(f"No {missing}, past the cap.",
                                     provenance=prov)
                self.assertIn(missing, str(caught.exception),
                              "the refusal does not name the missing leg")
                self.assertEqual(
                    self._q("SELECT count(*) FROM spine.intake_overflow"
                            )[0][0], queued,
                    "a submission whose provenance the seal boundary will "
                    "always refuse was QUEUED as if it would be picked up")

    def test_the_bad_TIMESTAMP_refusal_is_THE_DOORS_OWN_sentence(self):
        """**`_validate`'s ISO-8601 leg had no witness.** Deleting the
        `datetime.fromisoformat` probe left
        `test_bad_occurred_at_refused_at_entry_door_r5b` GREEN, because
        `submit_report`'s own parse-once line (door R6) calls
        `fromisoformat` on the very next statement and raises `ValueError`
        too. The submission is refused either way — what changes is what
        the person on the other end is told.

        Door R5-B's leg exists to say the LAW's sentence
        (*"occurred_at must be an ISO-8601 timestamp"*) rather than
        CPython's (`Invalid isoformat string: '...'`), which echoes the
        member's own input back into whatever reads the error. The
        distinction is the module's own ratio, one door over: a caller
        error is loud and NAMED, never a traceback from three frames in.

        This does not re-assert that a bad timestamp is refused — the
        sibling above owns that, and it holds. It asserts WHICH guard
        refused.

        RED-first (2026-08-14): with the `try: datetime.fromisoformat(...)`
        probe replaced by `pass`, the raise is the parse-once line's and
        the `assertIn` below fails.
        """
        with self.assertRaises(ValueError) as caught:
            self._submit_at("A report with a clock nobody can read.",
                            occurred_at="not-a-timestamp")
        self.assertIn("occurred_at must be an ISO-8601 timestamp",
                      str(caught.exception),
                      "the refusal is the parser's, not the door's — the "
                      "reporter is handed a CPython message that quotes "
                      "their own input back")
        # POSITIVE CONTROL: an ISO-8601 string the same door ADMITS, so
        # the assertion above is about the shape and not about the field
        # being rejected outright.
        out = self._submit_at("A report with a clock that reads.",
                              occurred_at="2026-08-06T14:00:00+00:00")
        self.assertEqual(out["disposition"], "admitted",
                         "the control could not enter — this witness "
                         "measures a door that refuses everything")

    def _submit_at(self, text, *, occurred_at):
        return submit_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref="member-a@example.edu",
            verification_tier="unverified", content_text=text,
            provenance={"source": "member_web", "chain": "direct"},
            occurred_at=occurred_at)

    def test_NO_DIGEST_of_a_members_words_is_written_once_the_CAP_decides(
            self):
        """**`and landed + queued < cap` — the P3-10 leg — had no
        witness.** Its own comment states the measurement that produced
        it: under the varied-content flood the law says evades this
        throttle, *"the only measurable output was hundreds of digests of
        members' words written into the sequestered store for content that
        will never repeat. Write nothing the decision cannot use."*
        Deleting the leg left the module GREEN, because every burst
        witness here runs with the window EMPTY, where `landed + queued <
        cap` is true anyway.

        WHAT IT COSTS: `intake_meta.content_keys` is a sequestered store
        of digests OF MEMBERS' OWN WORDS. Past the cap the burst term
        cannot change the outcome — `damped` is already true — so every
        key written there is data kept for a decision that was already
        made. This is §10 minimisation, and it is the one law in this file
        whose breach leaves no operational symptom at all: nothing fails,
        nothing is slow, and the store just fills.

        RED-first (2026-08-14): with `and landed + queued < cap` removed
        the count below is 1 rather than 0.
        """
        cap = ADMISSION["unverified_per_window"]
        # POSITIVE CONTROL FIRST: below the cap the digest IS written, so
        # the zero asserted afterwards is the leg and not a store nothing
        # ever writes to.
        self._submit("A first report, with the window wide open.")
        self.assertEqual(
            self._q("SELECT count(*) FROM intake_meta.content_keys")[0][0], 1,
            "no digest was written below the cap — this witness would read "
            "zero for a reason that has nothing to do with the leg")
        for i in range(cap):
            self._submit(f"Filler report {i}.")
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM intake_meta.content_keys")
        landed, queued = damper.window_counts(
            self.conn, tenant_id=T, source_channel="member_web")
        self.assertGreaterEqual(landed + queued, cap,
                                "the window is not past the cap, so the leg "
                                "under test is not the one deciding")
        out = self._submit("A report nobody will ever send twice.")
        self.assertEqual(out["disposition"], "overflowed",
                         "the cap did not decide — the burst term may "
                         "still have mattered")
        self.assertEqual(
            self._q("SELECT count(*) FROM intake_meta.content_keys")[0][0], 0,
            "a digest of a member's words was written into the sequestered "
            "store for a decision the cap had already made")

    def test_the_CAP_COUNTS_the_UNVERIFIED_TIER_ALONE(self):
        """**`AND verification_tier = 'unverified'` in
        `_ADMISSION_COUNT_SQL` had no witness.**
        `test_verified_intake_is_not_damped_by_unverified_flood` is the
        near neighbour and it points the other way: it floods with
        UNVERIFIED and asks that an OPERATOR report still lands, which
        the `damped` predicate's own tier leg holds. Nothing floods with
        VERIFIED traffic and asks whether a member can still get in.
        Deleting the tier predicate from the count left the module GREEN.

        WHAT IT COSTS: §5.0's limit is named on `unverified` intake, and
        the count is what makes it that limit. Without the predicate every
        operator-entered, coordinator-relayed and email-verified report in
        the window eats the members' structural budget — so a busy desk
        silently closes the door on the unverified public, which is the
        population the queue-order law (W5-P2) exists to protect.

        RED-first (2026-08-14): with the predicate replaced by `AND true`
        the member's arrival below returns `overflowed`.
        """
        cap = ADMISSION["unverified_per_window"]
        for i in range(cap * 2):
            self.assertEqual(
                self._submit(f"An operator-entered report {i}.",
                             ref="ops@example.edu",
                             tier="operator")["disposition"],
                "admitted",
                "the operator flood did not land — the window this "
                "witness needs was never built")
        # THE PRECONDITION, MEASURED: the window holds 40 reports and the
        # count must still read ZERO, because none of them are unverified.
        landed, _q = damper.window_counts(self.conn, tenant_id=T,
                                          source_channel="member_web")
        self.assertEqual(
            landed, 0,
            f"the admission count reads {landed} with only verified "
            "traffic in the window — the members' budget has already "
            "been spent by reports the law does not limit")
        out = self._submit("A member's first report of the day.")
        self.assertEqual(out["disposition"], "admitted",
                         "a member was damped by a flood of VERIFIED "
                         "intake — the structural limit §5.0 names on "
                         "`unverified` traffic was charged against them")

    def test_a_FAILURE_BEFORE_THE_CLAIM_re_raises_ITSELF(self):
        """**`"id" not in claimed` — the first leg of the drain's two-axis
        catch — had no witness.** Every poison witness here fails
        `intake_report` AFTER a row is claimed, so `claimed["id"]` exists
        and the leg is never the one deciding. Dropping it left the module
        GREEN.

        WHAT IT COSTS: the leg answers "was there a row at all?". Without
        it, a failure in the CLAIM statement itself — a schema skew, a
        cancelled statement, anything that is not a `WORLD` class — falls
        into the quarantine block, which immediately reads `claimed["id"]`
        and dies with a `KeyError`. The arriving member's own submission
        then fails with a message that names nothing about the cause, out
        of the handler whose entire purpose is that a poisoned queue never
        touches the person at the door.

        RED-first (2026-08-14): with the leg dropped this raises
        `KeyError` and `assertRaises(psycopg.ProgrammingError)` fails.
        """
        import json
        from unittest import mock
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, "
                "priority) VALUES (%s, %s, 'normal')",
                (T, json.dumps({"source_channel": "member_web",
                                 "reporter_ref": "member-q@example.edu",
                                 "verification_tier": "unverified",
                                 "content_text": "A queued report.",
                                 "provenance": {"source": "member_web",
                                                "chain": "direct"}})))
        # A failure in the CLAIM itself: not a WORLD class, and no row is
        # claimed when it happens.
        with mock.patch.object(damper, "_CLAIM_SQL",
                               "SELECT no_such_column FROM "
                               "spine.intake_overflow WHERE tenant_id = %s "
                               "AND source_channel = %s"):
            with self.assertRaises(psycopg.ProgrammingError):
                drain_overflow(self.conn, tenant_id=T,
                               source_channel="member_web")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.staging_quarantine")[0][0], 0,
            "a failure that claimed NOTHING dead-lettered something — the "
            "handler filed a row it never read as poison")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.intake_overflow")[0][0], 1,
            "the queued row did not survive a failure that was not about "
            "it")
        # POSITIVE CONTROL: with the real statement the same queue drains,
        # so the refusal above is the leg and not a broken fixture.
        drained = drain_overflow(self.conn, tenant_id=T,
                                 source_channel="member_web")
        self.assertEqual(len(drained), 1, "the control could not drain — "
                                          "this witness measures nothing")

    def test_the_MOMENT_WE_RECEIVED_IT_survives_the_drain(self):
        """**`arrived_at=queued_at` had no witness.** Its own comment says
        *"the row is deleted moments later (door F4), so this is the last
        chance to keep it anywhere at all"* — and `test_drain_preserves_
        occurred_at_door_f5` guards the OTHER clock (the reporter's own
        `occurred_at`), which is a different column entirely. Deleting the
        argument left the module GREEN.

        WHAT IT COSTS: §5.0 says *"when the channel gives none, the
        RECEIVED MOMENT IS THE TIME"*, and for a queued submission the
        received moment is the ENQUEUE. Without it the sealed provenance
        records the moment a DRAINER got to the row — so a report that sat
        in the queue through a flood is recorded as having arrived after
        the flood, and the queue's own latency becomes invisible in the
        one store that cannot be repaired.

        RED-first (2026-08-14): with `arrived_at=queued_at` deleted the
        sealed `provenance.time` is the drain moment and the assertion
        below fails by the age of the row.
        """
        import json
        from datetime import datetime
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, "
                "priority, enqueued_at) VALUES (%s, %s, 'normal', "
                "now() - interval '90 minutes') RETURNING enqueued_at",
                (T, json.dumps({"source_channel": "member_web",
                                 "reporter_ref": "member-q@example.edu",
                                 "verification_tier": "unverified",
                                 "content_text": "A report that waited.",
                                 "provenance": {"source": "member_web",
                                                "chain": "direct"}})))
            enqueued_at = cur.fetchone()[0]
        # every staged row from here on is this drain's: the clean slate
        # `setUp` gave this read before 0131, as a mark (see `setUp`)
        mark = self._q("SELECT coalesce(max(staging_seq), 0) FROM "
                       "spine.event_staging WHERE tenant_id=%s", T)[0][0]
        drained = drain_overflow(self.conn, tenant_id=T,
                                 source_channel="member_web")
        self.assertEqual(len(drained), 1, "the row did not drain")
        rows = self._q(
            "SELECT payload->'provenance'->>'time' FROM spine.event_staging "
            "WHERE tenant_id=%s AND literal='report.received' "
            "AND staging_seq > %s", T, mark)
        self.assertEqual(len(rows), 1, "the drain sealed no report.received")
        sealed = datetime.fromisoformat(rows[0][0])
        self.assertEqual(
            sealed, enqueued_at,
            "the sealed provenance records when a DRAINER reached the row, "
            "not when the member submitted it — the queue row is deleted "
            "moments later, so that moment now exists nowhere")

    def test_a_SHORT_report_is_NOT_judged_by_its_STOPWORD_RATIO(self):
        """**`if len(words) < 6: return False` had no witness.** Every LEP
        witness in this module drives either script evidence (accents,
        non-Latin) or long text; nothing drives a SHORT unaccented English
        report, which is the only input the floor decides. Deleting it
        left the module GREEN.

        WHAT IT COSTS is named in the production comment beside it:
        *"terse English ('Broken window third floor east wing') trips the
        ratio and is drained EARLY — harmless to that reporter, but it
        DILUTES THE LANE"*. The lane is W5-P2's, built so an unverified
        LEP report cannot starve at the intake layer beneath the §5.1
        floor made for it. Every terse English report in it is one more
        row ahead of the person that lane exists for.

        RED-first (2026-08-14): with `if len(words) < 6:` replaced by
        `if False:` the five-word report below is queued as
        `lep_low_confidence`.
        """
        terse = "Broken window third floor east"
        self.assertEqual(len(terse.split()), 5,
                         "the probe is not under the six-word floor, so it "
                         "measures the ratio and not the floor")
        self.assertEqual(damper.priority_of(terse), "normal",
                         "a five-word English report was filed in the LEP "
                         "lane on a stopword ratio the floor exists to "
                         "refuse to read")
        # POSITIVE CONTROL, and it is the same sentence one word longer:
        # above the floor the ratio IS read, and this text has no common
        # English function words at all.
        at_floor = terse + " wing"
        self.assertEqual(len(at_floor.split()), 6)
        self.assertEqual(
            damper.priority_of(at_floor), "lep_low_confidence",
            "above the floor the ratio is not being read at all — the "
            "control proves nothing about what the floor suppresses")

    def test_the_LANE_A_REPORT_LANDS_IN_MOVES_WITH_THE_UNICODE_TABLE(self):
        """**PINS AN OPEN HOLE. IT IS GREEN BECAUSE THE HOLE IS OPEN, AND
        IT GOES RED THE DAY ANYONE CLOSES IT** (⟢ 2026-08-30, the
        unicode-pin door's closing finding).

        `_script_evidence` strips characters whose general category starts
        with `S` and treats everything else above U+024F as script
        evidence. **Category membership is the Unicode Consortium's, and
        it ships with the interpreter.** So a code point the Consortium
        assigns as a symbol answers one way on a newer table and the
        opposite way on an older one — and that answer runs through
        `_looks_lep_or_low_confidence` into `priority_of`, which decides
        whether a member's report is queued `lep_low_confidence` or
        `normal`. **Measured on Python 3.12 (Unicode 15.0.0) and 3.14
        (Unicode 16.0.0): 744 code points flip, every one of them in the same
        direction, and `priority_of` returns a DIFFERENT LANE for all
        744.** Nothing in this tree reds on that, which is why this
        witness exists. The required product checks run on 3.14.

        **WHY IT USES `ucd_3_2_0` AND NOT A HARDCODED LIST OF THE 744.**
        A list of 744 code points is memory: it is correct on the day it
        is written and its staleness is silent, which is the species this
        campaign struck out of `corpus_harness.py` the same night. Every
        CPython ships a SECOND, frozen table for IDNA — `ucd_3_2_0` — so
        the comparison is derived from the interpreter and runs
        IDENTICALLY on 3.12 and on 3.14. **All three assertions below
        hold on both interpreters**, which is the twin question
        answered: a witness that is green here and never runs there is
        the hole this one is about.

        **AND THIS WITNESS DOES NOT SEE THE `\\b` LEG** (⟢ same night,
        the unicode-table door's B1). `tripwire._PATTERN` builds its word
        boundaries from `\\w`, the same table, and there PRODUCTION is
        the interpreter that misses. This test pins `_script_evidence`
        and never places a letter beside a lexicon term, so a green run
        of it says nothing about that leg. Its disclosure is above
        `_PATTERN` in `tripwire.py`.
        2026-09-28 scope correction: v1.6 now removes only EXACT's leading
        boundary under September 2 ruling 14. Historical boundary counts
        remain prior-matcher measurements; this script-evidence witness
        is unchanged. See the dated correction above `_PATTERN`.

        **WHAT IT DOES NOT DO.** It does not cure the divergence. Every
        shape that closes it moves verdicts on 16.0.0 — stripping `Cn`
        alongside `S` moves 819,533 of them and makes the cross-table
        divergence WORSE (744 -> 5,068), because the 4,924 code points
        that became LETTERS between the two tables were `Cn` on the older
        one too.

        **THIS PARAGRAPH ONCE ADDED "AND ARE INDISTINGUISHABLE FROM THE
        744 THERE BY ANY PROPERTY `unicodedata` OR `str` EXPOSES". RUN,
        THAT IS FALSE FOR 622 OF THEM** (⟢ 2026-08-30, the unicode-table
        door's M1 against the twin of this sentence in `damper.py`;
        driven here rather than assumed, because the same claim stood in
        three files). Over a 42-slot property vector at 15.0.0 the
        825,345 `Cn` split into TWO classes on `east_asian_width`:

            the 744          eaw 'N' 744 · 'W' 0
            the 4,924        eaw 'N' 4,302 · 'W' **622**

        So `east_asian_width` — a predicate the disclosure's own list
        names — separates 622 of the 4,924 from every one of the 744.
        **The refusal survives and the reason is the 4,302 that remain**:
        no memoryless rule separates THOSE from the 744, they are 5.8x
        the 744 on their own, and a `Cn` strip silences them with it. An
        exhaustive negative is only worth what its enumeration is worth,
        and this one had not been enumerated.

        Choosing what an unassigned code point MEANS to the LEP floor is
        a policy ruling and it is the founder's. This witness makes the
        hole a fact a reader meets instead of an accident CI discovers.
        """
        old = unicodedata.ucd_3_2_0
        # DERIVED, never listed: the first code point that is a symbol at
        # whatever table this interpreter ships and was UNASSIGNED at the
        # frozen one — the exact shape of the 744. No `None` default any
        # more: it existed only to feed the dead guard below, and an
        # empty sweep should raise here rather than carry a None into an
        # assertion.
        newly_symbol = next(
            chr(cp) for cp in range(0x110000)
            if unicodedata.category(chr(cp)).startswith("S")
            and not old.category(chr(cp)).startswith("S"))
        # **THE GUARD THAT USED TO STAND HERE COULD NOT FIRE, AND THIS
        # CAMPAIGN'S WHOLE SUBJECT IS GUARDS THAT CANNOT FIRE** (⟢
        # 2026-08-30, the unicode-table door's m4, fixed rather than
        # excused). It was `assertIsNotNone(newly_symbol, "…its silence
        # and its success would be the same thing")`. `ucd_3_2_0` is
        # FROZEN, so "a symbol at the live table that was not one at UCD
        # 3.2.0" exists on every interpreter that ships both tables,
        # forever: the assertion was unfalsifiable. It was also
        # unnecessary — the two LANE `assertEqual`s below demand
        # OPPOSITE answers for one body, so tables that agreed would red,
        # not go silent. The vacuity it feared was impossible twice
        # over.
        #
        # **WHAT CAN GO STALE IS THE SHAPE OF THE PICK, AND THAT IS WHAT
        # THIS ASSERTS INSTEAD.** The docstring claims `newly_symbol` has
        # "the exact shape of the 744": a symbol NOW that the older table
        # did not know AT ALL. `next()` only requires "not a symbol
        # then", which a character assigned as a letter in 3.2.0 and
        # RECLASSIFIED to `S` since would also satisfy — a different
        # mechanism wearing this witness's name. This guard reads the
        # LIVE table, so a future release that reclassifies an assigned
        # character into `S` below this pick reds it. (Assigned→assigned
        # category churn is real: the 15.0.0→16.0.0 bump moved U+1171E
        # `Mn`→`Mc`.) Driven red by making `old.category` answer `Lo`.
        self.assertEqual(
            "Cn", old.category(newly_symbol),
            "the first symbol at this table that was not one at UCD 3.2.0 "
            "is a RECLASSIFIED assigned character, not a newly-assigned "
            "one — so this witness is no longer the shape of the 744 it "
            "claims to stand for, and its docstring is describing a "
            "different mechanism than the one it drives")
        # Eight ordinary English words, so the stopword ratio and the
        # six-word floor both decide `normal` on their own. The ONLY thing
        # that can move this body's lane is the script-evidence leg.
        body = "the lights are out on the third floor " + newly_symbol
        self.assertEqual(
            "normal", damper.priority_of(body),
            "a symbol is not language evidence (door F7) — if this reds, "
            "the strip stopped removing symbols and every emoji-carrying "
            "English report is now diluting W5-P2's LEP lane")
        # THE SAME FUNCTION, THE SAME BODY, AN OLDER TABLE. Not a copy of
        # the logic — `damper`'s own `unicodedata` name is re-aimed, so
        # this drives the production function and cannot drift from it.
        with mock.patch.object(damper, "unicodedata", old):
            self.assertEqual(
                "lep_low_confidence", damper.priority_of(body),
                "the lane no longer moves with the table. If this reds "
                "because `_script_evidence` was made table-independent, "
                "THAT IS THE CURE — strike this witness and the disclosure "
                "above `_script_evidence` with it")

    # ═══ F2 — THE CHANNEL VOCABULARY'S FOUR HOMES (2026-08-14) ════════════
    # A live P1 found at tip with no mutation needed: `0078` ratified
    # `member_sms` on `spine.reports` and left `0010`'s GENERATED
    # expression at its original six words, so a lawful `member_sms`
    # submission past the cap was queued with `source_channel = NULL`,
    # was invisible to every channel-scoped claim, and was DESTROYED by
    # `sweep_unchanneled` on the next `drain_tick` under a reason that
    # was false about it. `0100` widens the expression; the two witnesses
    # below are the instance and the class.

    def _channel_words(self, definition, column, what, *, generated=False):
        """The vocabulary literals a rendered CHECK / GENERATED expression
        admits. EXTRACTED from the catalog's own rendering, never restated
        here — a test that retypes the law cannot referee it (the workorder
        family's own lesson: 'one law stated twice is two laws that agree
        by luck').

        **RE-GRADED 2026-08-21 (the re-door's WAVE-2 F2), and the old
        expectation is named so the change is legible.** This used to be
        a bare `re.search` for the first `ARRAY[…]` fragment and nothing
        else: it read a FRAGMENT and asserted nothing about the rest of the
        expression, so a widening spelled `OR col = 'zz_sweep_probe'`
        OUTSIDE the array left all four homes "saying the same words"
        while the column admitted a word no home had ever heard of — a
        row was sealed at `verification_tier='zz_sweep_probe'` under a
        fully GREEN oracle to prove it. `sqltext.vocabulary_words` now
        matches the expression WHOLE against the one closed shape, so a
        word outside the array cannot hide and cannot be counted.
        """
        return vocabulary_words(definition, column, what,
                                generated=generated)

    def test_EVERY_HOME_OF_THE_CHANNEL_VOCABULARY_SAYS_THE_SAME_WORDS(self):
        """**THE CLASS CURE.** The source-channel vocabulary is stated
        FOUR times — `reports_source_channel_check`,
        `spine.intake_overflow.source_channel`'s GENERATED expression,
        `damper.ALLOWED_CHANNELS` and `intake._ALLOWED_CHANNELS`. Widening
        one and not the others has now happened TWICE on this column:
        0010's header records the first (a copied column vs its payload,
        ten real member reports quarantined and deleted), and 0078 made
        the second by ratifying `member_sms` in one SQL home only.

        Nothing checked. The two SQL copies are read from the CATALOG and
        the two Python copies from the MODULES, so a fifth channel
        ratified anywhere lands here the day it diverges rather than in a
        quarantine row.

        RED-first (2026-08-14): against tip — before `0100` — the
        overflow expression holds six words and the other three hold
        seven, and this fails naming `member_sms`.
        """
        with self.conn.cursor() as cur:
            cur.execute("SELECT pg_get_constraintdef(oid) FROM pg_constraint "
                        "WHERE conname = 'reports_source_channel_check'")
            check = cur.fetchone()
            cur.execute(
                "SELECT pg_get_expr(adbin, adrelid) FROM pg_attrdef d "
                "JOIN pg_attribute a "
                "  ON a.attrelid = d.adrelid AND a.attnum = d.adnum "
                "WHERE d.adrelid = 'spine.intake_overflow'::regclass "
                "  AND a.attname = 'source_channel'")
            generated = cur.fetchone()
        # BOTH SQL HOMES MUST BE FOUND, said rather than assumed: a
        # renamed constraint would otherwise make this witness compare
        # two Python sets to each other and pass.
        self.assertIsNotNone(check, "reports_source_channel_check is gone — "
                                    "one home of the law is unrefereed")
        self.assertIsNotNone(generated, "intake_overflow.source_channel is "
                                        "no longer a generated column")
        from packages.spine.intake.intake import _ALLOWED_CHANNELS
        homes = {
            "spine.reports CHECK": self._channel_words(
                check[0], "source_channel", "reports_source_channel_check"),
            "intake_overflow.source_channel GENERATED":
                self._channel_words(
                    generated[0], "(payload ->> 'source_channel'::text)",
                    "intake_overflow.source_channel", generated=True),
            "damper.ALLOWED_CHANNELS": set(damper.ALLOWED_CHANNELS),
            "intake._ALLOWED_CHANNELS": set(_ALLOWED_CHANNELS),
        }
        # the control: each home says SOMETHING, so "they agree" is not
        # four empty sets agreeing.
        for name, words in homes.items():
            self.assertGreaterEqual(
                len(words), 6, f"{name} holds {words!r} — too few words to "
                               "be this vocabulary, so agreement here would "
                               "be an artefact of the extraction")
        # **NO HOME IS THE REFERENCE, AND THAT IS THE DOOR'S F4.** The
        # first version compared every home against the FIRST one, so
        # when the reference itself was the narrowed one the message
        # named an innocent home as the disagreer — true in the likely
        # drift direction and misdirecting in the other three. Every set
        # is printed instead, so the reader sees which one is the
        # outlier rather than being told.
        distinct = {frozenset(w) for w in homes.values()}
        self.assertEqual(
            len(distinct), 1,
            "the four homes of the source-channel law do not say the same "
            "words:\n" + "\n".join(
                f"  {name:44s} {sorted(words)}"
                for name, words in homes.items()) +
            "\nA channel ratified in one home and not the others makes a "
            "lawful queued report invisible to every channel-scoped claim, "
            "and the standing worker's unchanneled sweep then destroys it "
            "under a reason that is false about it — measured at tip for "
            "`member_sms`, on a report in the `tripwire_lexicon` lane.")
        one = next(iter(homes.values()))
        self.assertIn("member_sms", one,
                      "the founder's own SMS pivot (Card 2, 0078) is not in "
                      "the vocabulary at all")

    def test_a_QUEUED_member_sms_report_LANDS_and_is_never_SWEPT(self):
        """**THE INSTANCE, DRIVEN END TO END.** Before `0100` this is what
        happened to a person texting a campus about smoke, measured at
        tip: `submit_report` answers `overflowed` (so the surface tells
        them it was received), the queue row's GENERATED column is NULL
        while its payload says `member_sms`,
        `drain_overflow(source_channel='member_sms')` returns nothing, and
        `sweep_unchanneled` — which `intake/worker.py`'s `drain_tick` runs
        BEFORE it drains — dead-letters the row under *"queue row names no
        usable source_channel"*. Zero reports landed.

        RED-first (2026-08-14): against tip — before `0100` — the column
        assertion below reads `None`, the sweep destroys the row, and the
        drain lands nothing.
        """
        # Her own channel's window is full: web reports that wait no longer
        # queue a text about danger (#2060).
        for i in range(ADMISSION["unverified_per_window"]):
            submit_report(
                self.conn, tenant_id=T, source_channel="member_sms",
                reporter_ref="+12015550189", verification_tier="unverified",
                content_text=f"Flood {i}.",
                provenance={"source": "member_sms", "chain": "twilio"})
        out = submit_report(
            self.conn, tenant_id=T, source_channel="member_sms",
            reporter_ref="+12015550188", verification_tier="unverified",
            content_text="There is smoke in the east stairwell.",
            provenance={"source": "member_sms", "chain": "twilio"})
        self.assertEqual(out["disposition"], "overflowed",
                         "the SMS report was not queued, so this witness "
                         "never reaches the column it is about")
        rows = self._q("SELECT source_channel, payload->>'source_channel' "
                       "FROM spine.intake_overflow WHERE "
                       "payload->>'source_channel' = 'member_sms'")
        self.assertEqual(len(rows), 1, "the queued SMS report is not there")
        self.assertEqual(
            rows[0], ("member_sms", "member_sms"),
            "the queue row's DERIVED channel does not match its own "
            "payload: no channel-scoped claim can ever see it")
        # …and the sweep that would have destroyed it takes NOTHING.
        self.assertEqual(
            damper.sweep_unchanneled(self.conn, tenant_id=T), 0,
            "a lawful member_sms report was dead-lettered as 'names no "
            "usable source_channel' — the reason is false about it, and "
            "0010's header already memorialises this harm once")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.staging_quarantine")[0][0], 0,
            "the quarantine holds a report nothing was wrong with")
        # …and it LANDS, which is the whole point of not destroying it.
        # (The window is emptied first, as `setUp` does it.)
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM spine.reports")
        drained = drain_overflow(self.conn, tenant_id=T,
                                 source_channel="member_sms")
        self.assertEqual(len(drained), 1,
                         "the SMS report is still invisible to its own "
                         "channel's claim")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.reports WHERE "
                    "source_channel='member_sms'")[0][0], 1,
            "the report never became a report")

    def test_EVERY_HOME_OF_THE_TIER_VOCABULARY_SAYS_THE_SAME_WORDS(self):
        """**THE SIBLING THE CHANNEL CURE LEFT BEHIND, FOUND BY THE .SQL
        SWEEP (C4-4, 2026-08-14).** `verification_tier` is stated THREE
        times — `reports_verification_tier_check`,
        `intake._ALLOWED_TIERS` and `damper._ALLOWED_TIERS` — in the same
        two modules and on the same table as `source_channel`, which
        carries the four-home guard directly above after the P1. The tier
        carried nothing.

        MEASURED, not argued: widening the schema CHECK by one invented
        word (`zz_sweep_probe`) and rebuilding the database from zero,
        the FULL ORACLE returned GREEN — `check_pins` + 1266 tests across
        six shards + the live apply harness. Nothing in the repo compares
        the schema's tier list to either Python copy in either direction.

        WHY IT IS THE P1'S OWN SHAPE. `member_sms` was ratified in three
        homes and missed in the fourth, and a person's emergency report
        was destroyed under a reason that was false about it. The tier is
        how sure we are WHO SPOKE: it decides the cap
        (`test_the_CAP_COUNTS_the_UNVERIFIED_TIER_ALONE`), it is what
        `damper._validate` refuses an unknown value on, and it rides the
        quarantine payload that `readmit_quarantined` re-admits. A tier
        ratified in the schema and not in the two modules is refused at
        the door by a `ValueError` the reporter never sees the reason
        for; ratified in the modules and not the schema, the INSERT dies
        at the CHECK after the surface has already said "received".

        Both SQL and Python halves are EXTRACTED — the catalog's own
        rendering and the modules' own sets — so this file restates none
        of the law and cannot agree with a copy of itself.
        """
        with self.conn.cursor() as cur:
            cur.execute("SELECT pg_get_constraintdef(oid) FROM pg_constraint "
                        "WHERE conname = 'reports_verification_tier_check'")
            check = cur.fetchone()
        self.assertIsNotNone(
            check, "reports_verification_tier_check is gone — the SQL home "
                   "of the tier law is unrefereed, and the two Python "
                   "copies would then be agreeing with each other")
        from packages.spine.intake.intake import _ALLOWED_TIERS as INTAKE_TIERS
        from packages.spine.intake.damper import _ALLOWED_TIERS as DAMPER_TIERS
        homes = {
            "spine.reports CHECK": self._channel_words(
                check[0], "verification_tier",
                "reports_verification_tier_check"),
            "intake._ALLOWED_TIERS": set(INTAKE_TIERS),
            "damper._ALLOWED_TIERS": set(DAMPER_TIERS),
        }
        for name, words in homes.items():
            self.assertGreaterEqual(
                len(words), 5, f"{name} holds {words!r} — too few words to "
                               "be this vocabulary, so agreement here would "
                               "be an artefact of the extraction")
        distinct = {frozenset(w) for w in homes.values()}
        self.assertEqual(
            len(distinct), 1,
            "the three homes of the verification-tier law do not say the "
            "same words:\n" + "\n".join(
                f"  {name:44s} {sorted(words)}"
                for name, words in homes.items()) +
            "\nA tier ratified in one home and not the others is the P1's "
            "own mechanism one column over: the door refuses a lawful "
            "report with a reason the reporter never sees, or the INSERT "
            "dies at the CHECK after the surface has already said "
            "'received'.")
        self.assertIn(
            "unverified", next(iter(homes.values())),
            "`unverified` — the tier a person in trouble arrives on, and "
            "the one the cap counts alone — is not in the vocabulary at all")

    # ── OWED, NOT CHASED (F5, 2026-08-14) ─────────────────────────────
    # `_ADMISSION_COUNT_SQL`'s `AND source_channel = %s` has NO witness in
    # this module: widening it tenant-wide leaves all of these green, and
    # the sweep did not chase it into other families, so that is SILENCE
    # and not a pass. Its neighbour on the same axis IS witnessed
    # (`test_the_CAP_COUNTS_the_UNVERIFIED_TIER_ALONE`).
    # Measured while curing F2, because the two meet in the same SQL:
    # they do NOT interact. `_ADMISSION_COUNT_SQL` reads `spine.reports`,
    # whose `source_channel` is NOT NULL and CHECK-constrained, so the
    # NULL F2 produced could never reach it. What DID meet the NULL is
    # `_BACKLOG_COUNT_SQL`, which counts `spine.intake_overflow`
    # TENANT-WIDE with no channel predicate — so before 0100 a stranded
    # SMS row pressed on EVERY channel's admission decision while being
    # claimable by none, until the sweep destroyed it.


if __name__ == "__main__":
    unittest.main()
