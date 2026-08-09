"""Q-18 (ratified card 9, 2026-08-09) — THE ASSIGNMENT HAS ITS WORDS.

RED-first by construction: both assertions fail on a database without
0084. The pair is permanent vocabulary; stale_escalated keeps its
meaning (witnessed unchanged).
"""
import pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import psycopg  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402


class AssignmentWords(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _q(self, sql, *p):
        with self.conn.cursor() as cur:
            cur.execute(sql, p); return cur.fetchall()

    def test_the_ratified_pair_exists_with_its_ruling(self):
        rows = dict(self._q(
            "SELECT literal, note FROM spine.event_literals WHERE "
            "literal IN ('assign.assigned','assign.acknowledged')"))
        self.assertEqual(len(rows), 2, "the Q-18 pair must both exist")
        for lit, note in rows.items():
            self.assertIn("Q-18 ratified 2026-08-09", note,
                          f"{lit} must carry the founder's ruling")

    def test_the_namespace_is_assign_and_the_sibling_is_untouched(self):
        rows = self._q(
            "SELECT literal, namespace FROM spine.event_literals "
            "WHERE namespace = 'assign' ORDER BY literal")
        self.assertEqual(
            [r[0] for r in rows],
            ["assign.acknowledged", "assign.assigned",
             "assign.stale_escalated"],
            "exactly three assign words: the ratified pair + the "
            "untouched escalation sibling")


    def test_the_statespec_mirror_matches_the_sealed_table(self):
        """The vocabulary door's P2-6: the statespec CLOSED_LITERALS
        mirror had silently fallen 5 words behind the sealed table. This
        closes the class: every DB literal must be in the mirror and
        vice versa — a new word moves BOTH or this goes red."""
        from packages.spine.statespec import model
        with self.conn.cursor() as cur:
            cur.execute("SELECT literal FROM spine.event_literals")
            db = {r[0] for r in cur.fetchall()}
        mirror = set(model.CLOSED_LITERALS)
        self.assertEqual(
            db, mirror,
            f"mirror drift — only in DB: {sorted(db - mirror)}; "
            f"only in mirror: {sorted(mirror - db)}")


    def test_canons_authoritative_table_carries_every_sealed_literal(self):
        """The re-door's P1-2: ARCHITECTURE §5.7's table is AUTHORITATIVE
        ("a literal not in this table does not exist") and had silently
        fallen 3 words behind the sealed acts. This is the canon leg of
        the sync guard: every DB literal's suffix must appear in the
        table's block. A presence check, honestly — not a full parse —
        but absence (the drift that happened) turns it red."""
        import pathlib as _pl
        arch = _pl.Path(__file__).resolve().parents[3] / "ARCHITECTURE.md"
        text = arch.read_text()
        # Bound on the table's own unique delimiters (each occurs exactly
        # once) — the third door proved a char-window swallowed the prose
        # wildcard list the table's law outranks (21/79 vacuous).
        i = text.find("THE CLOSED LITERAL TABLE")
        j = text.find("A literal not in this table does not exist")
        self.assertGreater(i, 0); self.assertGreater(j, i)
        block = text[i:j]
        with self.conn.cursor() as cur:
            cur.execute("SELECT literal FROM spine.event_literals")
            missing = sorted(
                lit for (lit,) in cur.fetchall()
                if lit.split(".", 1)[1] not in block)
        self.assertEqual(missing, [],
                         "sealed literals absent from canon's own "
                         f"authoritative table: {missing}")


if __name__ == "__main__":
    unittest.main()
