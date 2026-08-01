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
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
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
            cur.execute("DELETE FROM spine.intake_overflow")
            cur.execute("DELETE FROM spine.event_staging")
            cur.execute("DELETE FROM spine.reports")
            cur.execute("DELETE FROM spine.dek_registry")
            cur.execute("DELETE FROM spine.cards")

    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _submit(self, text, ref="member-a@example.edu", tier="unverified"):
        return submit_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref=ref, verification_tier=tier, content_text=text,
            provenance={"source": "member_web", "chain": "direct"})

    def test_under_the_limit_admits_straight_through(self):
        out = self._submit("A quiet report about a flickering light.")
        self.assertEqual(out["disposition"], "admitted")
        self.assertIsNotNone(out.get("report_id"))
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.intake_overflow")[0][0], 0)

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

    def test_volume_never_raises_and_never_refuses(self):
        # "no report is ever silently lost — a dropped intake is a P1
        # incident by definition" (§5.0). Volume must not produce an
        # exception or a refusal disposition, ever.
        for i in range(ADMISSION["unverified_per_window"] * 3):
            out = self._submit(f"Flood {i}")
            self.assertIn(out["disposition"], ("admitted", "overflowed"))
        total = (self._q("SELECT count(*) FROM spine.reports")[0][0]
                 + self._q("SELECT count(*) FROM spine.intake_overflow")[0][0])
        self.assertEqual(total, ADMISSION["unverified_per_window"] * 3,
                         "every single submission is accounted for")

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
        drained = drain_overflow(self.conn, tenant_id=T, limit=3)
        self.assertEqual([d["priority"] for d in drained],
                         ["tripwire_lexicon", "lep_low_confidence",
                          "normal"],
                         "the emergency and the LEP report are drained "
                         "BEFORE the ordinary one, whatever the order "
                         "they arrived in")

    def test_drained_overflow_becomes_a_real_report(self):
        cap = ADMISSION["unverified_per_window"]
        for i in range(cap):
            self._submit(f"Report {i}")
        self._submit("The queued one about a broken railing.")
        before = self._q("SELECT count(*) FROM spine.reports")[0][0]
        drained = drain_overflow(self.conn, tenant_id=T, limit=10)
        self.assertEqual(len(drained), 1)
        after = self._q("SELECT count(*) FROM spine.reports")[0][0]
        self.assertEqual(after, before + 1,
                         "a drained submission lands as a real typed "
                         "Report on the sealed path — the queue defers "
                         "intake, it never replaces it")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.intake_overflow "
                    "WHERE drained_at IS NULL")[0][0], 0)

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


if __name__ == "__main__":
    unittest.main()
