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
import re
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.intake.damper import (  # noqa: E402
    drain_overflow, submit_report)
from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.tests.sqltext import strip_comments  # noqa: E402
from packages.spine.triage import order as order_mod  # noqa: E402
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

    def _to_triage(self, card_id, *, degraded_cause=None, steps=4,
                   gated=False):
        """Park a card in `triage_review`, optionally with a sealed
        degradation carrying a specific cause. As the pipeline records it,
        U1 is among the failed steps when `gated`; otherwise U1 answered, and
        with a cause the `steps` after it failed."""
        first = 1 if gated else 2
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.cards SET base = 'triage_review' "
                        "WHERE tenant_id = %s AND card_id = %s", (T, card_id))
            if not gated:
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES (%s, %s, "
                    "'understand.step_completed', %s)",
                    (T, card_id, json.dumps({"step": "u1"})))
            if degraded_cause:
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES (%s, %s, "
                    "'understand.pipeline_degraded', %s)",
                    (T, card_id,
                     json.dumps({"cause": [degraded_cause],
                                 "steps_degraded":
                                     [f"u{i}" for i in range(first, first + steps)],
                                 "gated_at_u1": gated,
                                 "_actor": {"type": "system_job",
                                            "ref": "understand.pipeline"}})))

    def _order(self):
        return triage_order(self.conn, tenant_id=T)

    # ── the tier must be DURABLE ──────────────────────────────────────
    def test_an_ADMITTED_report_carries_its_tier(self):
        """`priority_of` ran only on the OVERFLOW insert, so a report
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
        still inventing. Both cards here were read by U1; ruling 264 lifts
        the LEP card that was not."""
        first = self._submit(EN, ref="n1@example.edu")["card_id"]
        second = self._submit(LEP, ref="n2@example.edu")["card_id"]
        for c in (first, second):
            self._to_triage(c)                  # no degradation sealed
        got = [c["card_id"] for c in self._order()
               if c["card_id"] in {first, second}]
        self.assertEqual(got, [first, second], "arrival order, untouched")
        self.assertFalse(any(c["floored"] for c in self._order()
                             if c["card_id"] in {first, second}))

    def test_a_malformed_answer_is_NOT_the_outage_the_floor_is_for(self):
        """`invalid_output` — bad JSON from one model — is not the
        outage §5.1a(iv) exists for, and `{cause}` was a constant until
        a door made it carry the real list, so the distinction was
        unreadable.

        NAMED PRECISELY, because the first version of this docstring
        said "only a BREAKER degradation floors" and a door was right
        that this silently ruled against §5.1a(iii), which floors on a
        REFUSAL with no breaker required. Refusals now floor — see
        `test_a_model_REFUSAL_floors_the_queue_too`. This witnesses that
        a malformed answer does not, on a card whose U1 answered. (With no
        usable U1 answer the report is unread, and ruling 264 lifts it.)"""
        early = self._submit(EN, ref="b1@example.edu")["card_id"]
        later = self._submit(LEP, ref="b2@example.edu")["card_id"]
        self._to_triage(early)
        self._to_triage(later, degraded_cause="invalid_output")
        got = [c["card_id"] for c in self._order()
               if c["card_id"] in {early, later}]
        self.assertEqual(got, [early, later],
                         "a bad-JSON degradation is not a breaker outage")


    # ── the DRAIN branch writes what the floor sorts by ───────────────
    def _queue(self, text, priority, ref="q@example.edu"):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, "
                "priority) VALUES (%s, %s, %s) RETURNING overflow_id",
                (T, json.dumps({
                    "source_channel": "member_web", "reporter_ref": ref,
                    "verification_tier": "unverified", "content_text": text,
                    "provenance": {"source": "member_web", "chain": "direct"},
                }), priority))
            return cur.fetchone()[0]

    def test_a_DRAINED_report_carries_its_tier_to_the_report_row(self):
        """The flood branch. A mutation that made the drain write
        `normal` survived all 196 tests — so §5.1a(iv) was inert on the
        one branch that runs during a flood, and floods correlate with
        the outages the floor exists for."""
        self._queue(LEP, "lep_low_confidence")
        drained = drain_overflow(self.conn, tenant_id=T,
                                 source_channel="member_web", limit=1)
        self.assertEqual(len(drained), 1)
        tier = self._q("SELECT intake_priority FROM spine.reports "
                       "WHERE card_id = %s", drained[0]["card_id"])[0][0]
        self.assertEqual(tier, "lep_low_confidence",
                         "the queue judged this text; the report row "
                         "must carry that judgment")

    def test_a_TRIPWIRE_hit_can_never_land_BELOW_its_own_lane(self):
        """A door's repro. The lexicon only grows — four bumps so far
        (v1 → v1.2 → v1.3 → v1.4 → v1.5) — so a report queued under an
        older version can
        come back matching. It arrived with `overlay='engaged'` and a
        sealed `tripwire.hit=True` beside `intake_priority='normal'`,
        and the floor sorted it 21st of 21."""
        self._queue("There is a fire in the east stairwell and someone "
                    "is trapped", "normal")
        drained = drain_overflow(self.conn, tenant_id=T,
                                 source_channel="member_web", limit=1)
        card = drained[0]["card_id"]
        tier, = self._q("SELECT intake_priority FROM spine.reports "
                        "WHERE card_id = %s", card)[0]
        overlay, = self._q("SELECT overlay FROM spine.cards "
                           "WHERE card_id = %s", card)[0]
        self.assertEqual(overlay, "engaged")
        self.assertEqual(tier, "tripwire_lexicon",
                         "the card says the emergency overlay is engaged "
                         "and the tier says ordinary — the floor would "
                         "sort it last")

    # ── the required-argument law, witnessed ──────────────────────────
    def test_intake_REFUSES_a_tier_it_does_not_know(self):
        with self.assertRaises(ValueError):
            intake_report(self.conn, tenant_id=T, source_channel="member_web",
                          reporter_ref="x@example.edu",
                          verification_tier="unverified", content_text="hi",
                          provenance={"source": "member_web", "chain": "d"},
                          intake_priority="urgent-ish")

    def test_intake_REFUSES_a_MISSING_tier_rather_than_defaulting(self):
        """The commit spends a paragraph on why a silent default would
        be the `model_for` bug class in the lane a person's safety
        depends on — and a door showed that adding exactly that default
        passed all 196 tests. A claim nothing witnesses is not a proof."""
        with self.assertRaises(TypeError):
            intake_report(self.conn, tenant_id=T, source_channel="member_web",
                          reporter_ref="x@example.edu",
                          verification_tier="unverified", content_text="hi",
                          provenance={"source": "member_web", "chain": "d"})

    # ── §5.1a(iii): a refusal is not a quiet inbox ─────────────────────
    def test_a_model_REFUSAL_floors_the_queue_too(self):
        """§5.1a(iii), unconditioned by any breaker: "a `stop_reason:
        refusal` … routes TOWARD the emergency screen (… tripwire-first
        triage priority), never to a quiet inbox — safety refusals
        correlate with exactly the most alarming content." An
        arrival-ordered queue IS a quiet inbox."""
        # PLAIN ENGLISH on the refused card. With LEP text this passed
        # on the tier the breaker clause already witnessed, not on the
        # refusal — and §5.1a(iii) is scoped to "a report THE TRIPWIRE
        # DIDN'T CATCH", whose tier is by definition not the protected
        # one. A door swapped it to English and it FAILED.
        # THE LEP CARD ARRIVES FIRST — that is what makes this
        # discriminate. At rank 2 the refused card TIES with the LEP
        # lane and the arrival tiebreak hands the tie to whoever came
        # first, so with the LEP card later the mutation hid completely.
        early = self._submit(EN, ref="r1@example.edu")["card_id"]
        lep = self._submit(LEP, ref="r3@example.edu")["card_id"]
        later = self._submit("The same person waited outside my office "
                             "again today and would not give a name",
                             ref="r2@example.edu")["card_id"]
        self._to_triage(early)
        self._to_triage(lep, degraded_cause="breaker_open")
        self._to_triage(later, degraded_cause="refusal")
        # A DEGRADED LEP CARD, ARRIVING FIRST, is what makes this
        # discriminate. Without it the refused card is `normal` (rank 3)
        # and sorts ahead of an ordinary card at rank 1 OR rank 2 — a
        # door mutated `WHEN refused THEN 1` to `THEN 2` and the witness
        # never noticed. "Tripwire-FIRST" is rank 1; rank 2 is the LEP
        # lane the law elsewhere calls "tripwire-adjacent", and only a
        # rank-2 card in the queue can tell them apart.
        got = [c["card_id"] for c in self._order()
               if c["card_id"] in {early, later, lep}]
        self.assertEqual(got, [later, lep, early],
                         "a refusal sorted behind an ordinary card by "
                         "arrival — the quiet inbox the law names — or "
                         "behind the LEP lane, which is tripwire-ADJACENT "
                         "where §5.1a(iii) says tripwire-FIRST")

    def test_EVERY_outage_cause_floors_the_queue(self):
        """RENAMED AND REBUILT. This was
        `test_a_TRANSPORT_error_does_NOT_floor_the_queue`, and by the
        time a door read it the name asserted the OPPOSITE of the code —
        `transport_error` floors now, because excluding it had left the
        first four LEP cards of every outage unfloored. A green test
        whose stated law is false is a record defect, not just a
        coverage gap.

        It was also BLIND: its non-LEP card was a TRIPWIRE (rank 1), so
        the assertion held whether the floored card was rank 2 or rank
        3. The discriminating shape is a clean NORMAL card arriving
        FIRST — exactly the shape the sibling `invalid_output` test
        already used, three tests away. Reverting the trigger set to
        `breaker_open` alone left the whole suite green."""
        # `card_deadline` joined 2026-08-26 (0113, D-135's door F1):
        # in production the card's 4.5s clock beats every other budget,
        # so hang outages seal the TENTH cause — excluding it would
        # re-open the exact first-four-cards hole this test's own
        # docstring records.
        for cause in ("transport_error", "first_progress", "hard_timeout",
                      "not_dispatched", "card_deadline"):
            with self.subTest(cause=cause):
                self.setUp()
                plain = self._submit(EN, ref=f"o1{cause}@example.edu")["card_id"]
                lep = self._submit(LEP, ref=f"o2{cause}@example.edu")["card_id"]
                self._to_triage(plain)             # clean, arrived FIRST
                self._to_triage(lep, degraded_cause=cause)
                got = [c["card_id"] for c in self._order()
                       if c["card_id"] in {plain, lep}]
                self.assertEqual(
                    got, [lep, plain],
                    f"{cause} did not floor — the earliest victims of an "
                    "outage sort behind the later ones")

    def test_ONE_slow_step_is_a_hiccup_not_an_outage(self):
        """`pipeline_degraded` is sealed if ANY of eight steps abstains,
        so one transient `first_progress` — ordinary against a 4s budget
        on eight concurrent calls — floored the whole card and hoisted
        an LEP report past a clean English one that arrived first. That
        is exactly the invention `order.py`'s own paragraph refuses. The
        floor asks for a card left WITHOUT SIGNALS: U1 gated, or half
        the DAG gone."""
        plain = self._submit(EN, ref="h1@example.edu")["card_id"]
        lep = self._submit(LEP, ref="h2@example.edu")["card_id"]
        self._to_triage(plain)
        self._to_triage(lep, degraded_cause="first_progress", steps=1)
        got = [c["card_id"] for c in self._order()
               if c["card_id"] in {plain, lep}]
        self.assertEqual(got, [plain, lep],
                         "one slow step out of eight floored the card")
        # …and U1 GATED is an outage even at one step: nothing ran.
        self.setUp()
        plain2 = self._submit(EN, ref="h3@example.edu")["card_id"]
        lep2 = self._submit(LEP, ref="h4@example.edu")["card_id"]
        self._to_triage(plain2)
        self._to_triage(lep2, degraded_cause="first_progress", steps=1,
                        gated=True)
        got2 = [c["card_id"] for c in self._order()
                if c["card_id"] in {plain2, lep2}]
        self.assertEqual(got2, [lep2, plain2],
                         "a card whose U1 never answered has no signals "
                         "at all — that is the outage the floor is for")

    def test_a_TRIPWIRE_card_sorts_first_even_when_NOTHING_degraded(self):
        """The amplifier the door found. The sort read `CASE WHEN
        degraded THEN tier_rank ELSE 'normal'`, DISCARDING a
        non-degraded card's own tripwire tier — so a gas-leak card that
        was understood FINE and reached triage on a hedged U2 was pinned
        to rank `normal`."""
        ordinary = self._submit(EN, ref="t1@example.edu")["card_id"]
        fire = self._submit("There is a fire in the west stairwell",
                            ref="t2@example.edu")["card_id"]
        self._to_triage(ordinary)
        self._to_triage(fire)                      # nothing degraded
        got = [c["card_id"] for c in self._order()
               if c["card_id"] in {ordinary, fire}]
        self.assertEqual(got, [fire, ordinary],
                         "a tripwire hit sorted behind an ordinary card "
                         "by arrival — this module's own docstring says "
                         "a tripwire sorting first is never wrong")

    def test_the_floor_TRIGGER_SETS_are_the_laws_two_clauses(self):
        """A TRIPWIRE. A door widened the set from two causes to four
        (by inverting it to `NOT invalid_output`) and all 203 tests
        stayed green. This commit itself widened it by one; the next
        widening must not be silent.

        RE-AIMED at 0018, and the new target is STRONGER than the old
        one. The rule moved out of `_ORDER_SQL` into
        `spine.card_triage_signals`, because the console had grown a
        SECOND ranking that contradicted it. This tripwire used to read
        a Python string — a pin on a file, which §IX.11 warns is not a
        proof of the property. It now reads what PostgreSQL actually
        HAS INSTALLED, so a migration that ships a different rule than
        the repo's text fails here too.
        """
        with self.conn.cursor() as cur:
            cur.execute("SELECT pg_get_viewdef("
                        "'spine.card_triage_signals'::regclass, true)")
            sql = cur.fetchone()[0]
        triggers = set(re.findall(r"cause'::text\) @> '\"([a-z_]+)\"'", sql))
        # TWO SETS, because the law has two clauses. §5.1a(iii) is the
        # model's own refusal. §5.1a(iv) is an OUTAGE — every cause
        # meaning the model did not answer. `invalid_output` and
        # `low_confidence` are excluded BY NAME: the model answered,
        # just badly, and that is not an outage.
        self.assertEqual(
            triggers,
            # WIDENED BY 0113 (D-135's door F1, 2026-08-26): the
            # founder-minted `card_deadline` joined the §5.1a(iv)
            # outage clause under the same gated/half-DAG guard — in
            # production the card's clock beats every other budget, so
            # hang outages seal the tenth cause and excluding it would
            # re-open the first-four-cards hole. This tripwire fired on
            # exactly that widening, which is its whole job; the next
            # widening must not be silent either.
            {"refusal", "breaker_open", "transport_error",
             "first_progress", "hard_timeout", "not_dispatched",
             "card_deadline"},
            "the floor's trigger set changed — collapsing it to "
            "`breaker_open` alone cost the LEADING EDGE of every "
            "outage: the first four LEP cards of a dead-provider run "
            "seal `transport_error` before the breaker's sample floor "
            "is reached, and sorted behind the later ones")
        # The events the signal reads. The landing, and U1's own answer, count
        # for a card in an uncertain language only (ruling 264,
        # `test_triage_lep_landing_pg.py`).
        self.assertEqual(
            set(re.findall(r"literal = '([a-z_.]+)'::text", sql)),
            {"understand.pipeline_degraded", "understand.abstained",
             "understand.card_landed", "understand.step_completed"},
            "the floor reads another event than the four it is ruled to read")

    # ── 0014's two halves, each witnessed ─────────────────────────────
    def test_a_report_with_NO_TIER_is_refused_BY_NAME(self):
        """0014's `SET NOT NULL`. Deleting it left all 203 tests green.
        A lost tier read as `normal` — the UNSAFE direction for an
        anti-starvation floor, and indistinguishable from a report
        genuinely judged ordinary."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                        "RETURNING card_id", (T,))
            card = cur.fetchone()[0]
        with self.assertRaises(psycopg.errors.NotNullViolation):
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.reports (tenant_id, card_id, "
                    "source_channel, verification_tier, content_text, "
                    "provenance) VALUES (%s, %s, 'member_web', "
                    "'unverified', 'x', '{}')", (T, card))

    def test_the_per_card_report_index_EXISTS(self):
        """A TRIPWIRE, stated as one — 0008's own second guard shape.
        Deleting `CREATE INDEX reports_by_card` from 0014 left all 203
        green, because no unit-scale plan turns on it. The BEHAVIOURAL
        proof is the measurement in 0014's header (94.440ms → 2.445ms at
        50k reports); this catches the statement vanishing."""
        rows = self._q("SELECT indexdef FROM pg_indexes WHERE schemaname = "
                       "'spine' AND indexname = 'reports_by_card'")
        self.assertEqual(len(rows), 1, "0014's index statement vanished")
        self.assertIn("tenant_id", rows[0][0])
        self.assertIn("card_id", rows[0][0])

    # ── the queue must be deterministic and say why ───────────────────
    def test_the_sort_ASKS_for_a_deterministic_tiebreak(self):
        """A TRIPWIRE, and stated as one — the same shape `_CLAIM_SQL`'s
        `enqueued_at` guard already uses in this repo.

        Ties are reachable: one `submit_report` can create several cards
        inside one transaction, so `created_at` repeats. But no
        behavioural test here can separate "deterministic by design"
        from "deterministic today" — at this table size PostgreSQL
        returns rows in physical order and repeated reads agree whether
        or not a tiebreak exists. Removing `card_id` therefore escapes
        any assertion about observed order, which is exactly why this
        reads the statement instead of the result and says so.
        """
        self.assertRegex(
            strip_comments(order_mod._ORDER_SQL),
            r"(?s)ORDER BY .*created_at,\s*card_id",
            "the queue's sort has no final tiebreak — today the plan "
            "happens to be stable, and a card could be starved behind "
            "its own arrival-time twins the moment that changes")

    def test_the_queue_says_WHY_a_card_sits_where_it_does(self):
        # `floored` is the operator-facing reason the module promises.
        # A mutation that always reported False survived the suite.
        out = self._submit(LEP, ref="w@example.edu")["card_id"]
        self._to_triage(out, degraded_cause="breaker_open")
        row = [c for c in self._order() if c["card_id"] == out][0]
        self.assertTrue(row["floored"])
        plain = self._submit(EN, ref="w2@example.edu")["card_id"]
        self._to_triage(plain)
        row2 = [c for c in self._order() if c["card_id"] == plain][0]
        self.assertFalse(row2["floored"])


if __name__ == "__main__":
    unittest.main()
