# G-14 piece 4 · §5.1a(iv)'s LEP TRIAGE FLOOR. RED-FIRST.
#
# The harm the law names: "a subtly-worded report in an under-resourced
# language, model down, must not sort to the back of the queue at
# exactly the hour the model that would catch it is gone." With the
# model down there are no U-step signals to sort by, so the queue falls
# back to arrival time. The tripwire and the LEP heuristic are the only
# MODEL-FREE signals — which is why they are the ones that can order a
# queue when the model is gone.
#
# `test_a_SHREDDED_report_keeps_the_tier_it_was_admitted_with` is the
# witness to protect: it is the only one that fails when the cheap
# read-time design is chosen, and it is about a member who exercised a
# right.
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.intake.damper import submit_report  # noqa: E402
from packages.spine.triage.order import triage_order  # noqa: E402

T = db_util.TENANT

# Plain English, >= 6 words, function-word dense — `normal`.
EN = "There is a broken door on the north side of the hall"
# Non-Latin script — `lep_low_confidence` by script evidence alone.
LEP = "Hay una puerta rota en el ala norte del edificio, ¿pueden venir?"


class TriageFloorTest(unittest.TestCase):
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

    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _submit(self, text, ref="member-a@example.edu"):
        # `authenticated_member`, and a distinct reporter per call: the
        # damper damps only `unverified`, and this suite is about
        # §5.1a(iv)'s FLOOR, not about §5.0 step 4's throttles. Sharing
        # a class-level database otherwise lets one test's content key
        # collapse the next test's submission into the overflow queue.
        return submit_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref=ref, verification_tier="authenticated_member",
            content_text=text,
            provenance={"source": "member_web", "chain": "direct"})

    def _to_triage(self, card_id, *, degraded_cause=None):
        """Park a card in `triage_review`, optionally with a sealed
        degradation carrying a specific cause."""
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.cards SET base = 'triage_review' "
                        "WHERE tenant_id = %s AND card_id = %s", (T, card_id))
            if degraded_cause:
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES (%s, %s, "
                    "'understand.pipeline_degraded', %s)",
                    (T, card_id,
                     json.dumps({"cause": [degraded_cause],
                                 "steps_degraded": ["u2"],
                                 "gated_at_u1": False,
                                 "_actor": {"type": "system_job",
                                            "ref": "understand.pipeline"}})))

    def _order(self):
        return triage_order(self.conn, tenant_id=T)

    # ── the tier must be DURABLE ──────────────────────────────────────
    def test_an_ADMITTED_report_carries_its_tier(self):
        """`_priority_of` ran only on the OVERFLOW insert, so a report
        on the fast path — the common case, and every case when there is
        no flood — had no tier at all and the floor was inert."""
        out = self._submit(LEP)
        self.assertEqual(out["disposition"], "admitted")
        tier = self._q("SELECT intake_priority FROM spine.reports "
                       "WHERE card_id = %s", out["card_id"])[0][0]
        self.assertEqual(tier, "lep_low_confidence")

    def test_a_SHREDDED_report_keeps_the_tier_it_was_admitted_with(self):
        """THE ONE. `shred_envelope` sets `content_text = ''`, and the
        LEP heuristic reads empty text as LEP — so a read-time
        recomputation would move every erased report into the protected
        lane and bury the report it exists to protect."""
        out = self._submit(EN)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.reports SET content_text = '' "
                        "WHERE card_id = %s", (out["card_id"],))
        self._to_triage(out["card_id"], degraded_cause="breaker_open")
        row = [c for c in self._order() if c["card_id"] == out["card_id"]][0]
        self.assertEqual(row["tier"], "normal",
                         "an erased report was reclassified into the "
                         "protected lane by recomputation")

    def test_the_card_takes_the_STRONGEST_tier_among_its_reports(self):
        """Not de-duplication — the rule. A merged card carrying one LEP
        report keeps the floor."""
        out = self._submit(EN, ref="member-b@example.edu")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, reporter_ref, verification_tier, "
                "content_text, provenance, intake_priority) VALUES "
                "(%s, %s, 'member_web', 'member-c@example.edu', "
                "'unverified', %s, '{}', 'lep_low_confidence')",
                (T, out["card_id"], LEP))
        self._to_triage(out["card_id"], degraded_cause="breaker_open")
        row = [c for c in self._order() if c["card_id"] == out["card_id"]][0]
        self.assertEqual(row["tier"], "lep_low_confidence")

    # ── the ORDER ─────────────────────────────────────────────────────
    def test_a_degraded_queue_puts_tripwire_first_then_LEP(self):
        # Seeded in the WORST arrival order, so arrival-time sorting
        # cannot accidentally produce the right answer.
        normal = self._submit(EN, ref="m1@example.edu")["card_id"]
        lep = self._submit(LEP, ref="m2@example.edu")["card_id"]
        trip = self._submit("There is a fire in the east stairwell",
                            ref="m3@example.edu")["card_id"]
        for c in (normal, lep, trip):
            self._to_triage(c, degraded_cause="breaker_open")
        got = [c["card_id"] for c in self._order()
               if c["card_id"] in {normal, lep, trip}]
        self.assertEqual(got, [trip, lep, normal])

    def test_a_NON_degraded_queue_is_NOT_reordered(self):
        """The law puts the floor UNDER the open-breaker clause. Sorting
        by tier unconditionally would put a genuinely urgent English
        report behind an ordinary LEP one — inventing extra safety is
        still inventing."""
        first = self._submit(EN, ref="n1@example.edu")["card_id"]
        second = self._submit(LEP, ref="n2@example.edu")["card_id"]
        for c in (first, second):
            self._to_triage(c)                  # no degradation sealed
        got = [c["card_id"] for c in self._order()
               if c["card_id"] in {first, second}]
        self.assertEqual(got, [first, second], "arrival order, untouched")
        self.assertFalse(any(c["floored"] for c in self._order()
                             if c["card_id"] in {first, second}))

    def test_only_a_BREAKER_degradation_floors_the_queue(self):
        """§5.1a(iv) conditions the floor on an OPEN BREAKER. A pipeline
        that degraded because one model emitted bad JSON is not the
        outage this floor exists for — and `{cause}` was a constant
        until a door made it carry the real list, so this distinction
        was unreadable."""
        early = self._submit(EN, ref="b1@example.edu")["card_id"]
        later = self._submit(LEP, ref="b2@example.edu")["card_id"]
        self._to_triage(early)
        self._to_triage(later, degraded_cause="invalid_output")
        got = [c["card_id"] for c in self._order()
               if c["card_id"] in {early, later}]
        self.assertEqual(got, [early, later],
                         "a bad-JSON degradation is not a breaker outage")


if __name__ == "__main__":
    unittest.main()
