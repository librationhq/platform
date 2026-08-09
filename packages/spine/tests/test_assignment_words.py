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
        """The re-door's P1-2, hardened twice by doors three and four: the
        canon leg now parses ARCHITECTURE §5.7's table into NAMESPACE
        SEGMENTS and requires each DB literal's suffix as an EXACT TOKEN
        inside its own namespace's segment — no char-window prose, no
        delimiter words, no sibling-namespace cover, no same-namespace
        substring cover (dispatched vs addition_dispatched). Removing any
        literal's own table entry turns this red."""
        import pathlib as _pl, re as _re
        arch = _pl.Path(__file__).resolve().parents[3] / "ARCHITECTURE.md"
        text = arch.read_text()
        i = text.find("THE CLOSED LITERAL TABLE")
        self.assertGreater(i, 0)
        i = text.find(":**", i) + 3          # past the header sentence
        j = text.find("A literal not in this table does not exist")
        self.assertGreater(j, i)
        block = text[i:j]
        # segments: "`ns.`" starts a namespace's run of suffix tokens
        parts = _re.split(r"`([a-z_]+)\.`", block)
        segments = {}
        for k in range(1, len(parts), 2):
            segments.setdefault(parts[k], []).append(parts[k + 1])
        with self.conn.cursor() as cur:
            cur.execute("SELECT literal FROM spine.event_literals")
            missing = []
            for (lit,) in cur.fetchall():
                ns, suffix = lit.split(".", 1)
                seg = " ".join(segments.get(ns, []))
                tokens = set(_re.findall(r"[a-z_]+", seg))
                if suffix not in tokens:
                    missing.append(lit)
        self.assertEqual(sorted(missing), [],
                         "sealed literals absent from their own namespace "
                         f"segment of canon's authoritative table: {missing}")

if __name__ == "__main__":
    unittest.main()
