"""PostgreSQL 18 growth witness: keeping a person's words reads her own card's key.

`ensure_envelope` looks for the key of (person, class, card) before it makes one.
Every nameless report is filed under the one person 'anonymous', and no row ever
leaves `spine.dek_registry`. So a card compared in a form the unique index cannot
use makes each nameless report read the key of every one before it, inside the
lock of its channel, where the next reporter waits.

The failures, named first:

  * the look-up visits keys of other cards, so its cost follows the campus's age;
  * the same on a connection that lives long, as the worker's does: the server
    then keeps one plan for all values, which `read_cost.planned` cannot see;
  * a key that has no card is not found again.

Fictional data only.
"""
from __future__ import annotations

import pathlib
import sys
import unittest

import psycopg

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.intake.damper import submit_report  # noqa: E402
from packages.spine.store.envelope import ensure_envelope  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.read_cost import planned  # noqa: E402
from packages.spine.understand import contracts as C  # noqa: E402
from packages.spine.understand.runs import record_step, report_ref  # noqa: E402

T = db_util.TENANT
KEYS = "spine.dek_registry"
PLACES = ("Loop Hall lounge", "north bike rack", "Aspen west door", "quad crossing")


class EnvelopeKeyReadGrowthPgTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        cls.admin.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
        cls._history(500)

    @classmethod
    def _history(cls, cards: int) -> None:
        """`cards` more reports, every other one nameless and the rest each from
        a person of their own; each has the key of its words and the key of a
        model's retelling of them."""
        cls.admin.execute(
            "WITH c AS (INSERT INTO spine.cards (tenant_id) "
            "  SELECT %s FROM generate_series(1, %s) RETURNING card_id), "
            "p AS MATERIALIZED (SELECT card_id, "
            "  CASE WHEN row_number() OVER () %% 2 = 0 THEN 'anonymous' "
            "  ELSE 'member-' || card_id || '@example.edu' END AS who FROM c) "
            "INSERT INTO spine.dek_registry (tenant_id, person_ref, data_class, "
            "  card_id, wrapped_dek, salt_commitment) "
            "SELECT %s, who, k, card_id, '\\x01', '\\x02' "
            "FROM p, unnest(ARRAY['report_content', 'ai_prose']) k", (T, cards, T))
        cls.admin.execute("ANALYZE spine.cards")
        cls.admin.execute("ANALYZE spine.dek_registry")

    def _app(self, *settings: str):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        for statement in ("SET ROLE spine_app", *settings):
            conn.execute(statement)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
        return conn

    def _file_and_retell(self, conn, place: str) -> str:
        """One nameless report through the door's own function, and one model
        step that keeps a retelling of it. Returns the card."""
        filed = submit_report(
            conn, tenant_id=T, source_channel="member_web", reporter_ref=None,
            verification_tier="unverified",
            content_text=f"The fictional {place} lights are out.",
            provenance={"source": "member_web", "chain": "direct"})
        self.assertEqual(filed["disposition"], "admitted")
        source = [report_ref(filed["report_id"])]
        said = f"The lights at the fictional {place} do not work."
        record_step(
            conn, tenant_id=T, card_id=filed["card_id"], step="u1",
            model_id="claude-haiku-4-5", model_version="20251001",
            prompt="fictional growth witness", input_refs=source,
            source_refs=source, response=C.U1Relevance(
                rationale=said, confidence=0.9, campus_relevant=True,
                emergency_like=False, category_hint=said,
                person_implicating=False))
        return filed["card_id"]

    def _keys_of(self, card: str) -> list:
        return self.admin.execute(
            "SELECT person_ref, data_class FROM spine.dek_registry "
            "WHERE tenant_id = %s AND card_id = %s ORDER BY data_class",
            (T, card)).fetchall()

    def test_the_cost_of_a_key_does_not_follow_the_history(self):
        conn = self._app()
        # A connection that keeps one plan for all values; the server's own
        # counters see what it really read.
        kept = self._app("SET plan_cache_mode = force_generic_plan")
        kept.prepare_threshold = 0
        for warm in (conn, kept):
            self._file_and_retell(warm, PLACES[0])

        def counted(place):
            sql = ("SELECT pg_stat_get_xact_tuples_returned(t) + "
                   "       pg_stat_get_xact_tuples_fetched(t), "
                   "       pg_stat_get_xact_blocks_fetched(t) + "
                   "       pg_stat_get_xact_blocks_fetched(i) "
                   "FROM (SELECT 'spine.dek_registry'::regclass::oid AS t, "
                   "             'spine.dek_envelope_unique'::regclass::oid AS i) x")
            with kept.transaction():
                before = kept.execute(sql).fetchone()
                self._file_and_retell(kept, place)
                after = kept.execute(sql).fetchone()
            return tuple(b - a for a, b in zip(before, after))

        cost = []
        for more, place in ((0, PLACES[1]), (1500, PLACES[2])):
            if more:
                self._history(more)
            card, reads = planned(
                lambda: self._file_and_retell(conn, place), KEYS)
            self.assertEqual(self._keys_of(card), [
                ("anonymous", "ai_prose"), ("anonymous", "report_content")])
            # the key of the words, "is it erased?", the key of the retelling
            self.assertEqual([r.role for r in reads], ["spine_app"] * 3)
            cost.append({
                "made for these values": (sum(r.visited for r in reads),
                                          sum(r.pages for r in reads)),
                "kept for all values": counted(place)})
        young, old = cost
        for plan, (rows, pages) in old.items():
            with self.subTest(plan=plan):
                self.assertLessEqual(rows, 15, f"keys of other cards: {cost}")
                self.assertLessEqual(rows, young[plan][0] + 10, cost)
                self.assertLessEqual(pages, young[plan][1] + 10, cost)

    def test_a_key_is_found_again_with_a_card_and_without_one(self):
        conn = self._app()
        card = str(conn.execute(
            "INSERT INTO spine.cards (tenant_id) VALUES (%s) RETURNING card_id",
            (T,)).fetchone()[0])
        for where in (card, None):
            for person in ("anonymous", "member-found-again@example.edu"):
                with self.subTest(card=where is not None, person=person):
                    made, again, other = (ensure_envelope(
                        conn, tenant_id=T, person_ref=person, data_class=kind,
                        card_id=where) for kind in
                        ("report_content", "report_content", "ai_prose"))
                    self.assertEqual(again, made)
                    self.assertNotEqual(other, made)


if __name__ == "__main__":
    unittest.main()
