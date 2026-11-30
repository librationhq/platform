"""Check projection evidence against the fully migrated fictional database."""

import re
import unittest

import psycopg
from psycopg import sql

from packages.spine.tests import db_util, sqltext
from packages.spine.tests import test_console_lexicon as lexicon
from packages.spine.tests import test_projection_honesty as projection


def closed_vocabulary(conn, table, column):
    """Find the column's vocabulary by catalog identity, regardless of CHECK name."""
    checks = conn.execute(
        """
        SELECT c.conname, c.convalidated AND c.conenforced,
               pg_catalog.pg_get_constraintdef(c.oid)
        FROM pg_catalog.pg_class t
        JOIN pg_catalog.pg_attribute a ON a.attrelid = t.oid
        JOIN pg_catalog.pg_collation col ON col.oid = a.attcollation
        JOIN pg_catalog.pg_constraint c ON c.conrelid = t.oid
        WHERE t.oid = pg_catalog.to_regclass(%s)
          AND t.relkind = 'r' AND NOT t.relhassubclass
          AND a.attname = %s AND a.attnum > 0 AND NOT a.attisdropped
          AND a.atttypid = 'pg_catalog.text'::regtype
          AND col.collisdeterministic
          AND c.contype = 'c' AND c.conkey = ARRAY[a.attnum]
        """,
        (table, column),
    ).fetchall()

    # Multi-column CHECKs constrain combinations such as a read on a particular
    # channel. One enforced column-only CHECK must enumerate the text literals
    # of the axis. NULL is an absent value, for instance an unset urgency.
    field = f"{table}.{column}"
    if len(checks) != 1 or not checks[0][1]:
        raise AssertionError(
            f"{field}: cannot enumerate vocabulary without exactly one "
            "validated, enforced column CHECK on a text column"
        )
    name, _, definition = checks[0]
    words = sqltext.vocabulary_words(definition, column, field)
    members = definition.split("ARRAY[", 1)[1].split("]", 1)[0].split(", ")
    if not all(re.fullmatch(r"'[a-z][a-z0-9_]*'::text", member) for member in members):
        raise AssertionError(f"{field}: cannot enumerate nonliteral CHECK members")
    return name, words


class ProjectionHonestyCatalog(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)

    def assert_total(self):
        events = self.conn.execute("SELECT literal FROM spine.event_literals").fetchall()
        self.assertTrue(events, "event vocabulary is empty")
        schema = {f"event:{word}" for (word,) in events}
        for axis, table, column in lexicon.REGISTRIES:
            _, words = closed_vocabulary(self.conn, table, column)
            schema.update(f"{axis}:{word}" for word in words)
        votes = projection.evidence_votes()
        self.assertEqual(
            (sorted(schema - votes.keys()), sorted(votes.keys() - schema),
             sorted(word for word, count in votes.items() if count != 1)),
            ([], [], []),
            "migrated schema literals missing evidence, stale table literals, or duplicate assignments",
        )

    def test_evidence_is_total_and_unique_on_the_migrated_schema(self):
        self.assert_total()

    def test_a_renamed_vocabulary_check_still_counts(self):
        name, _ = closed_vocabulary(self.conn, "spine.delivery_projections", "state")
        with self.conn.transaction(force_rollback=True):
            self.conn.execute(sql.SQL(
                "ALTER TABLE spine.delivery_projections RENAME CONSTRAINT {} "
                "TO fictional_delivery_vocabulary"
            ).format(sql.Identifier(name)))
            self.assert_total()

    def test_both_check_spellings_enforce_evidence_for_a_new_state(self):
        name, states = closed_vocabulary(self.conn, "spine.delivery_projections", "state")
        added = "fictional_exercise_acknowledged"
        members = sql.SQL(", ").join(map(sql.Literal, sorted(states | {added})))
        for keyword in ("CHECK", "check"):
            with self.subTest(keyword=keyword), self.conn.transaction(force_rollback=True):
                self.conn.execute(sql.SQL(
                    "ALTER TABLE spine.delivery_projections DROP CONSTRAINT {}, "
                    "ADD CONSTRAINT fictional_delivery_vocabulary {} (state IN ({}))"
                ).format(sql.Identifier(name), sql.SQL(keyword), members))
                with self.assertRaisesRegex(AssertionError, f"delivery:{added}"):
                    self.assert_total()

    def test_an_expression_in_an_array_is_not_a_literal(self):
        name, states = closed_vocabulary(self.conn, "spine.delivery_projections", "state")
        members = sql.SQL(", ").join(map(sql.Literal, sorted(states)))
        with self.conn.transaction(force_rollback=True):
            self.conn.execute(sql.SQL(
                "ALTER TABLE spine.delivery_projections DROP CONSTRAINT {}, "
                "ADD CHECK (state = ANY (ARRAY[{}, lower('QUEUED'::text)]))"
            ).format(sql.Identifier(name), members))
            with self.assertRaisesRegex(AssertionError, "cannot enumerate nonliteral CHECK members"):
                self.assert_total()

    def test_an_event_lookup_row_needs_evidence(self):
        with self.conn.transaction(force_rollback=True):
            self.conn.execute(
                "INSERT INTO spine.event_literals (literal, namespace, added_version) "
                "SELECT 'fictional.projection', 'fictional', 'fixture'"
            )
            with self.assertRaisesRegex(AssertionError, r"event:fictional\.projection"):
                self.assert_total()

    def test_missing_or_open_checks_refuse_to_report_coverage(self):
        name, _ = closed_vocabulary(self.conn, "spine.delivery_projections", "state")
        with self.conn.transaction(force_rollback=True):
            self.conn.execute(sql.SQL(
                "ALTER TABLE spine.delivery_projections DROP CONSTRAINT {}"
            ).format(sql.Identifier(name)))
            with self.assertRaisesRegex(AssertionError, r"delivery_projections\.state: cannot enumerate"):
                self.assert_total()
            self.conn.execute(
                "ALTER TABLE spine.delivery_projections "
                "ADD CHECK (state <> 'fictional_retired_state')"
            )
            with self.assertRaisesRegex(AssertionError, r"delivery_projections\.state is not a CLOSED vocabulary"):
                self.assert_total()
