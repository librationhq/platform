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


if __name__ == "__main__":
    unittest.main()
