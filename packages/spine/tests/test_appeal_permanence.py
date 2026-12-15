"""FLOOR 3 (3_Engineering.md, section 7), SECOND HALF, MADE REAL — "none can remove the human appeal."

Until migration 0112, that sentence was enforced against ONE route only: a
hollow seal (the `answered_is_sealed` CHECK, driven by the apply harness's
wired `expect_fail` probe). D-121's four-floors module measured and said so:
*"its DELETE path has no guard at all."* Preparing this arc found a THIRD
route the CHECK cannot see: **it binds only while `state='answered'`, so an
UPDATE flipping an answered appeal back to 'opened' with the answer fields
nulled SATISFIES the constraint** — un-answering is removal by another
route. And rewriting `concerns` — the appellant's own words — is removal
wearing the row's id.

RED-FIRST: this module ran BEFORE 0112 existed and failed CLEAN — the
DELETE and the un-answer UPDATE both SUCCEEDED against the unguarded
schema. The captured RED is the proof the guard was ever needed.

The guard is the DATABASE's own voice (`spine.an_appeal_is_not_removed()`,
in the family of 0051's `a_mirrored_belief_is_not_rewritten()`), so it
binds every role and every path — psql included — not just the app.
"""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT


def _open_appeal(cur, ref):
    cur.execute(
        "INSERT INTO spine.appeals (tenant_id, opened_by, concerns) "
        "VALUES (%s, %s, '{\"q\": \"was my building covered?\"}') "
        "RETURNING appeal_id", (T1, ref))
    return cur.fetchone()[0]


def _answer(cur, appeal_id):
    cur.execute(
        "UPDATE spine.appeals SET state='routed', routed_to='ops' "
        "WHERE appeal_id=%s", (appeal_id,))
    cur.execute(
        "INSERT INTO spine.operators (tenant_id, handle, display_name, "
        "password_hash) VALUES (%s, 'a-named-human', 'A Named Human', "
        "crypt('fictional-fixture', gen_salt('bf'))) "
        "ON CONFLICT (tenant_id, handle) DO NOTHING", (T1,))
    cur.execute(
        "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
        "payload) VALUES (%s, NULL, 'appeal.answered', %s)",
        (T1, json.dumps({
            "scope": "tenant", "appeal_id": str(appeal_id),
            "outcome": "covered",
            "reason": "Fictional: verified by a named human.",
            "_actor": {"type": "human", "ref": "a-named-human"},
        })))
    cur.execute(
        "UPDATE spine.appeals SET state='answered', "
        "answer_class='covered', answered_by='a-named-human' "
        "WHERE appeal_id=%s", (appeal_id,))


class AppealPermanence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=False)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        cls.conn.commit()

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def setUp(self):
        # every test runs in its own transaction and rolls back — the DB
        # is left untouched, and a refused statement poisons only its own tx
        self.conn.rollback()
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,true)", (T1,))

    def tearDown(self):
        self.conn.rollback()

    # ── T1/T2 — the route D-121 named ────────────────────────────────────
    def test_T1_an_opened_appeal_cannot_be_deleted(self):
        with self.conn.cursor() as cur:
            aid = _open_appeal(cur, "member-appeal-t1")
            with self.assertRaises(psycopg.errors.RaiseException) as caught:
                cur.execute("DELETE FROM spine.appeals WHERE appeal_id=%s",
                            (aid,))
            self.assertIn("human appeal", str(caught.exception),
                          "something refused, but not the appeal guard")

    def test_T2_an_answered_appeal_cannot_be_deleted(self):
        with self.conn.cursor() as cur:
            aid = _open_appeal(cur, "member-appeal-t2")
            _answer(cur, aid)
            with self.assertRaises(psycopg.errors.RaiseException):
                cur.execute("DELETE FROM spine.appeals WHERE appeal_id=%s",
                            (aid,))

    # ── T3 — the route the CHECK cannot see ──────────────────────────────
    def test_T3_an_answered_appeal_cannot_be_unanswered(self):
        """The `answered_is_sealed` CHECK binds only WHILE state='answered'.
        Flipping the state away while nulling the answer SATISFIES it —
        measured against 0004's schema. This is the un-answer attack."""
        with self.conn.cursor() as cur:
            aid = _open_appeal(cur, "member-appeal-t3")
            _answer(cur, aid)
            with self.assertRaises(psycopg.errors.RaiseException) as caught:
                cur.execute(
                    "UPDATE spine.appeals SET state='opened', "
                    "answer_class=NULL, answered_by=NULL "
                    "WHERE appeal_id=%s", (aid,))
            self.assertIn("un-answer", str(caught.exception).lower(),
                          "refused, but not for the un-answer route")

    # ── T4 — the appellant's words ───────────────────────────────────────
    def test_T4_the_appellants_words_cannot_be_rewritten(self):
        with self.conn.cursor() as cur:
            aid = _open_appeal(cur, "member-appeal-t4")
            with self.assertRaises(psycopg.errors.RaiseException):
                cur.execute(
                    "UPDATE spine.appeals SET concerns='{\"q\": "
                    "\"a different question\"}' WHERE appeal_id=%s", (aid,))

    # ── T5 — the guard must not eat the lawful path ──────────────────────
    def test_T5_the_lawful_path_stays_open(self):
        """A guard that refuses open→route→answer has replaced one covenant
        breach with another. Two-sided by design."""
        with self.conn.cursor() as cur:
            aid = _open_appeal(cur, "member-appeal-t5")
            _answer(cur, aid)  # raises = FAIL
            cur.execute("SELECT state, answer_class, answered_by "
                        "FROM spine.appeals WHERE appeal_id=%s", (aid,))
            self.assertEqual(cur.fetchone(),
                             ("answered", "covered", "a-named-human"))

    # ── T6 — the witness bites the GUARD, not luck ───────────────────────
    def test_T6_without_the_trigger_the_attack_succeeds(self):
        """Sabotage leg, rolled back: drop the trigger inside this tx and
        T1's DELETE must SUCCEED — proving the refusals above come from the
        guard, not from RLS, an FK, or a fixture accident. Without this leg,
        'it raised' is equally true of a broken fixture."""
        with self.conn.cursor() as cur:
            cur.execute("DROP TRIGGER an_appeal_is_not_removed "
                        "ON spine.appeals")
            aid = _open_appeal(cur, "member-appeal-t6")
            cur.execute("DELETE FROM spine.appeals WHERE appeal_id=%s",
                        (aid,))
            cur.execute("SELECT count(*) FROM spine.appeals "
                        "WHERE appeal_id=%s", (aid,))
            self.assertEqual(cur.fetchone()[0], 0,
                             "the DELETE was refused even with the trigger "
                             "dropped — the refusal is coming from "
                             "somewhere this witness does not understand")
        # tearDown's rollback restores the trigger with the transaction

    # ── T7–T9 — the three routes a DOOR found still open (2026-08-25) ────
    def test_T7_replica_mode_does_not_walk_through(self):
        """A door measured `SET LOCAL session_replication_role=replica`
        walking straight past the v1 trigger (`DELETE 1`, silently) —
        ordinary triggers do not fire in replica mode, and the corpus's own
        census law says only ENABLE ALWAYS is lawful here
        (`test_schema_immutability.py`'s trigger census). RED-first: this
        leg FAILED against the v1 trigger; ENABLE ALWAYS is the cure."""
        with self.conn.cursor() as cur:
            aid = _open_appeal(cur, "member-appeal-t7")
            cur.execute("SET LOCAL session_replication_role = replica")
            with self.assertRaises(psycopg.errors.RaiseException):
                cur.execute("DELETE FROM spine.appeals WHERE appeal_id=%s",
                            (aid,))

    def test_T8_truncate_does_not_remove_the_appeals(self):
        """Row triggers never fire on TRUNCATE — a door measured
        `TRUNCATE spine.appeals` succeeding against v1. The family's own
        form (0083's `*_no_truncate` statement triggers) is the cure."""
        with self.conn.cursor() as cur:
            _open_appeal(cur, "member-appeal-t8")
            with self.assertRaises(psycopg.errors.RaiseException):
                cur.execute("TRUNCATE spine.appeals")

    def test_T9_an_appeal_cannot_be_rekeyed(self):
        """A door measured `UPDATE … SET appeal_id = gen_random_uuid()`
        LANDING against v1 — the identity clause omitted the PK, so an
        appeal could be re-keyed, dangling every external reference: the
        mirror image of a removed appeal wearing its own id."""
        with self.conn.cursor() as cur:
            aid = _open_appeal(cur, "member-appeal-t9")
            with self.assertRaises(psycopg.errors.RaiseException):
                cur.execute("UPDATE spine.appeals SET appeal_id = "
                            "gen_random_uuid() WHERE appeal_id=%s", (aid,))


if __name__ == "__main__":
    unittest.main()
