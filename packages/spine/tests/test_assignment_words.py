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
            ["assign.acknowledged", "assign.acknowledged_on_behalf",
             "assign.assigned", "assign.reassigned",
             "assign.stale_escalated"],
            "exactly five assign words: the Q-18 pair, the 4AM council's "
            "assign-forks pair (0122), and the untouched escalation "
            "sibling")

    def test_the_4AM_pair_exists_with_its_ruling_and_its_laws(self):
        """The assign forks' vocabulary (founder, the 4AM council
        2026-08-29; 0122): the reassignment's closure word and the
        dispatcher's own on-behalf close. Each note must carry the
        ratification AND the word's load-bearing law — `reassigned`
        names the typed reason; `acknowledged_on_behalf` says never
        dressed as the assignee's statement."""
        rows = dict(self._q(
            "SELECT literal, note FROM spine.event_literals WHERE "
            "literal IN ('assign.reassigned',"
            "'assign.acknowledged_on_behalf')"))
        self.assertEqual(len(rows), 2, "the 4AM pair must both exist")
        for lit, note in rows.items():
            self.assertIn("2026-08-29", note,
                          f"{lit} must carry the founder's ruling date")
            self.assertIn("4AM council", note,
                          f"{lit} must name the sitting that ratified it")
        self.assertIn("typed reason", rows["assign.reassigned"])
        self.assertIn("never dressed as the assignee",
                      rows["assign.acknowledged_on_behalf"])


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
        """The canon leg, hardened by doors three→five: anchored inside
        §5.7 first (the decoy-heading lesson test_criteria_seal already
        memorializes), the table parsed into namespace ENTRY CELLS (split
        on ·, citations stripped, one bare token per cell), and asserted
        SET-EQUAL to the sealed store BOTH ways — a canon-only word or a
        DB-only word each turns this red, and gloss prose covers
        nothing."""
        import pathlib as _pl, re as _re
        arch = _pl.Path(__file__).resolve().parents[3] / "ARCHITECTURE.md"
        text = arch.read_text()
        sect = text.index("### 5.7")
        i = text.index("THE CLOSED LITERAL TABLE", sect)
        i = text.index(":**", i) + 3
        j = text.index("A literal not in this table does not exist", i)
        block = text[i:j]
        parts = _re.split(r"`([a-z_]+)\.`", block)
        canon = set()
        for k in range(1, len(parts), 2):
            ns, seg = parts[k], parts[k + 1]
            for cell in seg.split("\u00b7"):
                cell = _re.sub(r"\*\([^)]*\)\*", "", cell)
                toks = _re.findall(r"[a-z_]{2,}", cell)
                if len(toks) == 1:
                    canon.add(f"{ns}.{toks[0]}")
        with self.conn.cursor() as cur:
            cur.execute("SELECT literal FROM spine.event_literals")
            db = {r[0] for r in cur.fetchall()}
        self.assertEqual(
            db, canon,
            f"canon/store drift — only in DB: {sorted(db - canon)}; "
            f"only in canon's table: {sorted(canon - db)}")

if __name__ == "__main__":
    unittest.main()
