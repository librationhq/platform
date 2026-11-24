"""THE ATTACK ON "THE CLOSED LISTS ONLY GROW" (#923, the second design), ROUND ONE.

The law under attack (`test_closed_lists_only_grow`) reads every restatement of three closed lists from
`db/migrations` and holds that each keeps every entry of the one before it (and, for send_policy, every arm), then
anchors the last restatement read from text to the live constraint by its literals and its count of top-level arms.
Each test below runs the law's own `judge()` or `anchor()` on the real migrations plus planted ones, or on a live
constraint changed inside a transaction that is rolled back. No defect found here is BLOCKING: each is OPEN, marked
as an expected failure that names what it waits for. All data is fictional; planted names are `zz_...`.
"""
from __future__ import annotations

import pathlib
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_closed_lists_only_grow as law  # noqa: E402

MIGRATIONS = law.MIGRATIONS
C136 = (MIGRATIONS / "0136_nobody_answers_the_backup_then_the_manual_path.sql").read_text(encoding="utf-8")
_C0 = C136.index("ALTER TABLE spine.events ADD CONSTRAINT card_scope CHECK (")
#: card_scope's last restatement as 0136 writes it (no comments inside it).
CARD = C136[C136.index("CHECK (", _C0) + len("CHECK ("):C136.index("\n);\n", _C0) + 1]
P142 = (MIGRATIONS / "0142_an_unanswered_appeal_is_never_silent.sql").read_text(encoding="utf-8")
_P0 = P142.index("ALTER TABLE spine.send_policy ADD CONSTRAINT send_policy_value_is_typed CHECK (")
#: send_policy's last restatement as 0142 writes it, comments removed as the law removes them.
POLICY = law.strip_comments(P142[P142.index("CHECK (", _P0) + len("CHECK ("):P142.index("\n);\n", _P0) + 1])
ARTIFACT_ARM = "OR (card_id IS NULL AND payload ? 'scope'\n        AND literal IN ('emergency_handoff.artifact_ratified'"
CARD_FREE_NAMESPACES = "split_part(literal, '.', 1) IN ('degrade','restore','anchor')"
APPEAL_BOUND = "AND (value->>'minutes')::numeric <= 1440"


def card(body: str) -> str:
    return ("ALTER TABLE spine.events DROP CONSTRAINT card_scope;\n"
            f"ALTER TABLE spine.events ADD CONSTRAINT card_scope CHECK (\n{body});\n")


def judge_with(files: dict[str, str]) -> list[str]:
    """The law's sentences over the real migrations and the planted files after them."""
    with tempfile.TemporaryDirectory() as root:
        for path in MIGRATIONS.glob("*.sql"):
            shutil.copy(path, root)
        for name, text in files.items():
            (pathlib.Path(root) / name).write_text(text, encoding="utf-8")
        return law.judge(pathlib.Path(root))[0]


class TheCardFreeListIsHeldOnlyByItsLiterals(unittest.TestCase):
    @unittest.expectedFailure
    def test_a_card_scope_CONDITION_reverted_or_a_literal_dropped_from_ONE_arm_is_RED(self):
        """OPEN (#TBD-card-scope-held-by-its-literals-only; no change in flight alters card_scope's conditions, and a
        refused seal is quarantined and paged at fold time rather than lost in silence). The law holds card_scope by
        the SET of all its literals (`_entries` with no key), so two losses pass it. (a) A change widens the artifact
        arm (drops `payload ? 'scope'` there; nothing is lost, so it is green, rightly), and a stale restatement
        written from 0136's main puts the condition back: 'scope' is still a literal elsewhere, so the revert is
        green. (b) One restatement drops the `anchor` namespace from the card-free arm while the card-bound arm's
        `NOT IN` still names it: card-free `anchor.*` seals are refused from then on, and the set of literals is
        unchanged, so it is green with no declaration asked for. Run undecorated on bf37acaf: both cases return no
        sentence. The history shows the same blindness once already: 0003 also made `scope` required and refused
        card-bound system namespaces, and only its `access` literal reads as a change. What it does to a person: a
        seal she is owed (a page acknowledged, a manual path recorded) is refused when the fold reaches it, after
        every check was green. A possible cure, not measured here: hold each card_scope arm by its shape with its
        literal lists set aside, as send_policy's arms are held; on today's tree only 0003 changes a shape.
        EXPECTED_FAILURE: #TBD-card-scope-held-by-its-literals-only, a card_scope restatement that changes an arm's condition or drops a literal from one arm is red unless declared
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_closed_lists_only_grow.py
        """
        self.assertEqual(CARD.count(ARTIFACT_ARM), 1, "fixture: 0136's artifact arm")
        self.assertEqual(CARD.count(CARD_FREE_NAMESPACES), 1, "fixture: 0136's card-free namespaces")
        widened = CARD.replace(ARTIFACT_ARM, ARTIFACT_ARM.replace(" AND payload ? 'scope'", ""))
        self.assertEqual(judge_with({"0144_zz_widen.sql": card(widened)}), [], "fixture: a widening alone is green")
        cases = {
            "a stale restatement reverts the widened arm": {"0144_zz_widen.sql": card(widened),
                                                            "0145_zz_stale.sql": card(CARD)},
            "a namespace dropped from the card-free arm only": {
                "0144_zz_narrow.sql": card(CARD.replace(CARD_FREE_NAMESPACES,
                                                        "split_part(literal, '.', 1) IN ('degrade','restore')"))},
        }
        for label, files in cases.items():
            with self.subTest(label):
                self.assertTrue(judge_with(files), "the law returned no sentence")


class TheAnchorHoldsLiteralsAndArmsOnly(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()

    def _restate(self, cur, table, name, body):
        cur.execute(f"ALTER TABLE {table} DROP CONSTRAINT {name}")
        cur.execute(f"ALTER TABLE {table} ADD CONSTRAINT {name} CHECK ({body}) NOT VALID")

    @unittest.expectedFailure
    def test_a_DYNAMIC_restatement_that_moves_a_BOUND_is_named_by_the_anchor(self):
        """OPEN (#TBD-the-anchor-reads-no-numbers; no migration restates a constraint by dynamic SQL today; the
        hardening migrations use `EXECUTE format` only for triggers). The description says of a restatement made by
        `EXECUTE format(...)`: "The anchor then names the disagreement between the text and the live list." It names
        a disagreement in LITERALS or in the COUNT of arms only. A dynamic restatement that raises the appeal clock's
        bound from 1440 to 100000 minutes keeps every literal and all 14 arms, so `anchor()` returns nothing, and an
        appeal clock of 99999 minutes is then accepted. Run undecorated on bf37acaf: `anchor(...) == []`. What it
        does to a person: no setting was to keep an unanswered appeal silent for more than a day (0142); with every
        check green, a setting can keep her silent for about ten weeks. A possible cure, not measured here: compare
        the numbers too, as a multiset, beside the literals; PostgreSQL prints `1440` as `1440`.
        EXPECTED_FAILURE: #TBD-the-anchor-reads-no-numbers, the anchor names a live constraint whose numbers differ from the last restatement read from text
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_closed_lists_only_grow.py
        """
        self.assertEqual(POLICY.count(APPEAL_BOUND), 1, "fixture: 0142's appeal bound")
        dynamic = POLICY.replace(APPEAL_BOUND, "AND (value->>'minutes')::numeric <= 100000").replace("'", "''")
        with psycopg.connect(db_util.DSN) as conn:
            with conn.cursor() as cur:
                cur.execute("DO $$ BEGIN EXECUTE 'ALTER TABLE spine.send_policy DROP CONSTRAINT "
                            "send_policy_value_is_typed'; EXECUTE format('ALTER TABLE spine.send_policy ADD CONSTRAINT "
                            f"%I CHECK (%s)', 'send_policy_value_is_typed', '{dynamic}'); END $$")
                cur.execute("UPDATE spine.send_policy SET value = '{\"minutes\": 99999}' "
                            "WHERE policy_key = 'appeal_answer_escalation'")
                self.assertEqual(cur.rowcount, 1, "fixture: the live list now admits a 99999-minute clock")
                said = law.anchor(cur, law.judge()[1])
            conn.rollback()
        self.assertTrue(said, "the anchor named nothing")

    @unittest.expectedFailure
    def test_POSTGRESQL_REPRINTING_a_typed_literal_or_a_left_nested_OR_is_not_a_MISREAD(self):
        """OPEN (#TBD-the-anchor-misreads-reprinting; a false red, and none of the three lists uses these forms
        today). The law's failure modes say re-printing changes neither the set of literals nor the count of arms.
        PostgreSQL folds a typed literal it can evaluate (`'true'::boolean` prints as `true`, `interval '15 minutes'`
        as `'00:15:00'::interval`), and it flattens a LEFT-nested group (`((a) OR (b)) OR (c)` prints as three arms;
        the text reader counts two). Each is a correct restatement, and the anchor reports "the reader misread the
        text". Run undecorated on bf37acaf: all three cases return that sentence. What it does to people: a correct
        migration is held by a sentence that blames the reader, until its maker rewrites SQL that PostgreSQL accepted.
        EXPECTED_FAILURE: #TBD-the-anchor-misreads-reprinting, the anchor accepts what PostgreSQL prints for a typed literal and for a left-nested OR
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_closed_lists_only_grow.py
        """
        arm1, arm2 = CARD.index("(card_id IS NOT NULL"), CARD.index("OR (\n        card_id IS NULL")
        arm3 = CARD.index("    OR (card_id IS NULL AND payload")
        cases = {
            "a boolean literal": ("send_policy_value_is_typed", "spine.send_policy",
                                  POLICY + "    OR (policy_key = 'zz_folded' AND jsonb_typeof(value) = 'object' "
                                           "AND (value->>'on')::boolean IS DISTINCT FROM 'true'::boolean)\n"),
            "an interval literal": ("send_policy_value_is_typed", "spine.send_policy",
                                    POLICY + "    OR (policy_key = 'zz_folded' AND jsonb_typeof(value) = 'object' "
                                             "AND (value->>'wait')::interval <= interval '15 minutes')\n"),
            "a left-nested OR in card_scope": ("card_scope", "spine.events",
                                               "(" + CARD[arm1:arm2].rstrip() + "\n" + CARD[arm2:arm3] + ")\n"
                                               + CARD[arm3:]),
        }
        steps = law.judge()[1]
        with psycopg.connect(db_util.DSN) as conn:
            for label, (name, table, body) in cases.items():
                with self.subTest(label), conn.cursor() as cur:
                    self._restate(cur, table, name, body)
                    read = dict(steps)
                    read[name] = steps[name] + [("9999_zz_planted.sql", law._entries(body, law.LISTS[name][2]),
                                                 law._arms(body), law._literals(body))]
                    said = law.anchor(cur, read)
                    conn.rollback()
                    self.assertEqual(said, [])


if __name__ == "__main__":
    unittest.main()
