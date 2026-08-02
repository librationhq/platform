# G-15 piece 1 · THE OPERATOR READ PATH. RED-FIRST.
#
# The witness to protect is
# `test_a_FOREIGN_tenants_cards_are_absent_AND_a_superuser_sees_them`.
# Every other test here could pass against a system with no isolation at
# all, because a query that returns only your own rows looks identical to
# a query that would return everyone's if anyone else existed. That test
# asserts BOTH halves — the reader sees no foreign card, and a superuser
# running the SAME query on the SAME data sees them all. Without the
# second half it is not a tenancy test; it is a test that the fixture has
# one tenant in it.
#
# That trap has bitten this slice repeatedly: three times a witness
# passed because it could not reach the condition it named. Here it would
# have been the fourth, and the shape is nastier than usual because the
# false version reads like a real security test.
import pathlib
import sys
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.console.queue import (  # noqa: E402
    READER_ROLE, QueueRow, read_queue)
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT


class ConsoleReadPathTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.T2 = str(uuid.uuid4())
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, %s, %s, true)",
                        (cls.T2, "second-campus", "Second Campus"))
        cls.own = cls._seed(cls, T1, "the elevator is out in Aspen Hall",
                            priority="normal",
                            reporter="j.okonkwo@example.edu")
        cls.urgent = cls._seed(cls, T1, "smell of gas near the loading dock",
                               priority="tripwire_lexicon")
        cls.shielded = cls._seed(
            cls, T1, "I am the only night custodian on 3rd shift and my "
            "supervisor has been telling me to skip the inspections",
            priority="normal", shield="elevated")
        cls.foreign = cls._seed(cls, cls.T2, "a different campus entirely",
                                priority="normal")
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _seed(self, tenant, text, *, priority, shield="default",
              reporter=None):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant,))
            cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                        "RETURNING card_id", (tenant,))
            card = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, reporter_ref, verification_tier, "
                "shield_level, content_text, provenance, intake_priority) "
                "VALUES (%s, %s, 'member_web', %s, 'unverified', %s, %s, "
                "'{}', %s)",
                (tenant, card, reporter, shield, text, priority))
        return str(card)

    def _as_reader(self, sql, tenant=T1):
        """Run one statement under the reduced role, returning rows or the
        exception class name."""
        with self.conn.transaction():
            with self.conn.cursor() as cur:
                cur.execute(f"SET LOCAL ROLE {READER_ROLE}")
                cur.execute("SELECT set_config('app.tenant_id', %s, true)",
                            (tenant,))
                try:
                    cur.execute(sql)
                    return cur.fetchall()
                except psycopg.errors.InsufficientPrivilege:
                    return "DENIED"

    # ── the shield ────────────────────────────────────────────────────
    def test_the_reader_CANNOT_reach_reporter_ref_and_CAN_reach_content(self):
        """THE DISCRIMINATOR. "Denied" alone proves nothing — a role with
        no grant at all is denied everything and would pass a
        one-sided version of this test while making the console
        impossible. The grant has to be COLUMN-level: the field an
        operator works from is readable, the field that identifies a
        person is not."""
        self.assertEqual(
            self._as_reader("SELECT reporter_ref FROM spine.reports"),
            "DENIED",
            "reporter_ref is reachable — the shield is a habit, not a "
            "grant")
        rows = self._as_reader("SELECT content_text FROM spine.reports")
        self.assertNotEqual(rows, "DENIED",
                            "the reader cannot read the content an "
                            "operator works from — the grant is not "
                            "column-level, it is absent")
        self.assertTrue(rows)

    def test_SELECT_STAR_is_denied_because_the_star_reaches_the_shield(self):
        """The likeliest accident, and it fails closed. `SELECT *` is
        what someone writes at 2 AM debugging a queue; it expands into
        `reporter_ref` and is refused outright."""
        self.assertEqual(self._as_reader("SELECT * FROM spine.reports"),
                         "DENIED")

    def test_the_projection_type_carries_no_reporter_field(self):
        """The second line of defence, asserted as such. If this were the
        only test here, a future hand could add the field and only this
        one line would object."""
        fields = set(QueueRow.model_fields)
        for banned in ("reporter_ref", "reporter", "reporter_id",
                       "reported_by", "contact", "email", "phone"):
            self.assertNotIn(banned, fields)
        self.assertEqual(QueueRow.model_config.get("extra"), "forbid")

    def test_the_reader_reaches_NOTHING_ELSE_in_the_whole_database(self):
        """The CLASS version, not the instance. Guarding `spine.reports`
        proves nothing if reporter identity is reachable one table over —
        `report_media` refs, `intake_meta.report_meta`'s device metadata,
        an `events` payload, an appeal. This enumerates every relation in
        every non-system schema and asserts the reader can read exactly
        one of them, so a FUTURE migration that grants too much fails
        here rather than in front of a person."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT table_schema || '.' || table_name "
                        "FROM information_schema.tables WHERE table_schema "
                        "NOT IN ('pg_catalog', 'information_schema')")
            rels = [r[0] for r in cur.fetchall()]
        self.assertGreater(len(rels), 40, "the enumeration found almost "
                                          "nothing — it is not reaching "
                                          "the schema")
        readable = [r for r in rels
                    if self._as_reader(f"SELECT * FROM {r} LIMIT 0") != "DENIED"]
        self.assertEqual(readable, ["console.queue"],
                         "the console reader can read something other than "
                         "its own projection")

        # …and no granted COLUMN anywhere is reporter-identifying.
        with self.conn.cursor() as cur:
            cur.execute("SELECT column_name FROM "
                        "information_schema.column_privileges "
                        "WHERE grantee = 'spine_console_reader'")
            granted = {r[0] for r in cur.fetchall()}
        self.assertTrue(granted, "no column grants found — this witness is "
                                 "measuring nothing")
        for banned in ("reporter_ref", "device_meta", "content_ref",
                       "reporter", "provenance"):
            self.assertNotIn(banned, granted)

    # ── tenancy ───────────────────────────────────────────────────────
    def test_READ_QUEUE_ITSELF_reduces_the_role(self):
        """THE ONE THE FIRST VERSION MISSED, and it is the whole piece.

        Every shield and tenancy witness below runs its SQL through this
        file's own `_as_reader`, which issues its OWN `SET LOCAL ROLE`.
        So they proved the ROLE is shielded and proved NOTHING about the
        production function. A door deleted
        `cur.execute(f"SET LOCAL ROLE {READER_ROLE}")` from `read_queue`
        and all 269 tests stayed green while the function returned 198
        FOREIGN-tenant cards to one tenant's operator, with reporter
        identity reachable on the same connection.

        §IX.10 in one sentence: assert the property OF THE PRODUCTION
        ARTIFACT, never of a copy that happens to agree. The test helper
        was the copy. This test calls `read_queue` and nothing else.

        The connection it is handed is `postgres` — rolsuper,
        rolbypassrls — so WITHOUT the reduction it sees every tenant.
        That is what makes this discriminate rather than describe.
        """
        with self.conn.cursor() as cur:
            cur.execute("SELECT rolsuper, rolbypassrls FROM pg_roles "
                        "WHERE rolname = current_user")
            supers = cur.fetchone()
        self.assertEqual(tuple(supers), (True, True),
                         "the connection under test is NOT privileged, so "
                         "this witness cannot discriminate — it would pass "
                         "against a function that does no reduction at all")

        cards = {r.card_id for r in read_queue(self.conn, tenant_id=T1)}
        self.assertIn(self.own, cards)
        self.assertNotIn(
            self.foreign, cards,
            "read_queue returned another campus's card. The function is "
            "not running under the reduced role — whatever the tests "
            "around it prove about that role")

    def test_READ_QUEUE_does_not_leak_the_tenant_context_it_sets(self):
        """`set_config(..., is_local=true)` — the second half of the
        docstring's safety sentence, and a door's mutant flipped it to
        `false` with all 269 green. A caller working as one tenant that
        calls `read_queue` for another must not silently inherit the
        second tenant's context for everything it does next."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (self.T2,))
        read_queue(self.conn, tenant_id=T1)
        with self.conn.cursor() as cur:
            cur.execute("SELECT current_setting('app.tenant_id', true)")
            after = cur.fetchone()[0]
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        self.assertEqual(after, self.T2,
                         "read_queue replaced the caller's tenant context "
                         "and left it replaced")

    def test_a_FOREIGN_tenants_cards_are_absent_AND_a_superuser_sees_them(
            self):
        """THE ONE. The first half alone is not a tenancy test — with one
        tenant in the fixture it passes against a system with no
        isolation whatsoever. The second half is what makes it
        discriminate: the SAME query, the SAME data, run as the role the
        application actually connects as (`postgres`, rolsuper,
        rolbypassrls) returns the foreign card. So this measures the
        ROLE, which is the thing 0015 changed — not a policy that would
        bind anyone."""
        mine = [str(r[0]) for r in
                self._as_reader("SELECT card_id FROM console.queue", T1)]
        self.assertIn(self.own, mine)
        self.assertNotIn(self.foreign, mine,
                         "a foreign campus's card is in this operator's "
                         "queue")

        theirs = [str(r[0]) for r in
                  self._as_reader("SELECT card_id FROM console.queue",
                                  self.T2)]
        self.assertIn(self.foreign, theirs)
        self.assertNotIn(self.own, theirs)

        # …and the discriminator: unreduced, isolation does not hold.
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (self.T2,))
            cur.execute("SELECT count(*) FROM spine.reports WHERE card_id = %s",
                        (self.own,))
            leaked = cur.fetchone()[0]
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        self.assertEqual(
            leaked, 1,
            "the superuser path did NOT see across tenants — then this "
            "test is not measuring the reduced role, and its green means "
            "nothing")

    def test_NO_tenant_context_returns_NOTHING(self):
        """Fail-closed. An unset context must not mean 'everything'."""
        self.assertEqual(self._as_reader("SELECT card_id FROM console.queue",
                                         ""), [])

    # ── the shield's content half ─────────────────────────────────────
    def test_ELEVATED_content_is_withheld_but_the_card_still_APPEARS(self):
        """W4-P2a: content re-identifies, so elevated content renders
        only to shield-cleared roles — and none exists yet. The row stays
        visible on purpose: a card nobody can see aging is an
        operational harm the shield was never meant to cause. Argued in
        0015's header, and owed an existence-scoping pass the moment
        routing can say who is implicated."""
        rows = read_queue(self.conn, tenant_id=T1)
        by_card = {r.card_id: r for r in rows}
        self.assertIn(self.shielded, by_card, "an elevated card vanished "
                                              "from the queue entirely")
        self.assertTrue(by_card[self.shielded].content_withheld)
        self.assertIsNone(by_card[self.shielded].content_text)
        # …and the unshielded card is NOT withheld, or the flag would be
        # a constant and the assertion above vacuous.
        self.assertFalse(by_card[self.own].content_withheld)
        self.assertIsNotNone(by_card[self.own].content_text)

    # ── reach + order ─────────────────────────────────────────────────
    def test_the_queue_is_NOT_EMPTY_and_reaches_the_seeded_cards(self):
        """The anti-inertness witness. Three times in this campaign a
        test passed because it could not reach its own condition; a queue
        that silently returned nothing would make every assertion above
        vacuously true."""
        rows = read_queue(self.conn, tenant_id=T1)
        self.assertGreaterEqual(len(rows), 3)
        cards = {r.card_id for r in rows}
        for seeded in (self.own, self.urgent, self.shielded):
            self.assertIn(seeded, cards)

    def test_ONE_CARD_IS_ONE_ROW_no_matter_how_many_reports(self):
        """The card is the unit of work (§5.9: the card state machine is
        the orchestrator's single truth) and reports MERGE into cards —
        so a card with three reports is one thing to do, not three.

        The first version of this view joined reports to cards and
        emitted one row per REPORT. Three people reporting the same
        elevator produced three queue rows for one elevator, and under
        the flood the damper exists to absorb, a single card could push
        real cards off the operator's page — an availability harm on a
        safety queue. Worse, it was not cosmetic: when a LATER report on
        the same card carried a more urgent tier, the card appeared at
        TWO priorities at once, and neither was wrong on its own terms.
        A card's claim on attention is the most urgent thing said about
        it and the longest anyone has waited.
        """
        card = self._seed(T1, "the ramp is blocked again", priority="normal")
        with self.conn.cursor() as cur:
            for text, pri in (("still blocked, second report", "normal"),
                              ("now there is a gas smell too",
                               "tripwire_lexicon")):
                cur.execute(
                    "INSERT INTO spine.reports (tenant_id, card_id, "
                    "source_channel, verification_tier, content_text, "
                    "provenance, intake_priority) VALUES (%s, %s, "
                    "'member_web', 'unverified', %s, '{}', %s)",
                    (T1, card, text, pri))
        rows = [r for r in read_queue(self.conn, tenant_id=T1)
                if r.card_id == card]
        self.assertEqual(len(rows), 1,
                         f"one card, three reports, {len(rows)} queue rows")
        self.assertEqual(rows[0].report_count, 3,
                         "the row does not say how many reports it stands "
                         "for — the operator cannot tell a lone report from "
                         "a pattern")
        self.assertEqual(rows[0].intake_priority, "tripwire_lexicon",
                         "the card kept the tier of its FIRST report while "
                         "a later one said gas — the queue must carry the "
                         "most urgent thing said about a card")
        # …and the OTHER half of "most urgent thing said, longest anyone
        # has waited". The representative report here is the LAST one
        # filed (it carries the urgent tier), so a row that simply took
        # its representative's timestamp would report this card as
        # newly-arrived and sort it behind cards that have waited less.
        with self.conn.cursor() as cur:
            cur.execute("SELECT min(received_at), max(received_at) FROM "
                        "spine.reports WHERE tenant_id = %s AND card_id = %s",
                        (T1, card))
            earliest, latest = cur.fetchone()
        self.assertNotEqual(earliest, latest,
                            "the three reports landed in the same instant — "
                            "this assertion cannot discriminate")
        self.assertEqual(rows[0].received_at, earliest,
                         "the row reports when the REPRESENTATIVE arrived, "
                         "not when the card started waiting")

    def test_the_MODEL_FREE_tier_sorts_ahead_of_arrival_order(self):
        """The gas-leak card was seeded LAST and must come FIRST. §5.1a's
        whole point is that the tripwire is one of two signals that can
        order a queue when the model is gone."""
        rows = read_queue(self.conn, tenant_id=T1)
        self.assertEqual(rows[0].card_id, self.urgent)
        self.assertEqual(rows[0].intake_priority, "tripwire_lexicon")
        self.assertEqual(rows[0].intake_rank, 0)


if __name__ == "__main__":
    unittest.main()
