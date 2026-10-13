# HARDENER-1 · `spine.harden_graph_ri()` NAMES ITS CATALOGS. RED-FIRST.
#
# Investigator 5076 established the defect against a control
# (`exchange/session-2026-10-11-claude/INV-HARDENER-1-5076.md`, item 4).
# The body `0047` left is SECURITY INVOKER with no pinned search_path, and
# `0035`'s event trigger `graph_ri_stays_always` runs it on every
# successful DDL as the role that ran the DDL, under THAT session's
# search_path. PostgreSQL searches `pg_temp` first for a relation name, so
# its four unqualified catalogs were whatever the session had put there.
#
# The ways it fails, written before the cure (TESTING_DOCTRINE):
#   F1  a STALE temp `pg_trigger` in an owner's session hides the RI
#       triggers a new foreign key creates; they stay origin-only (`O`), and
#       under `session_replication_role = replica` that key binds nothing.
#   F2  a temp `pg_class` with a SHORT column list makes the hardener raise,
#       so the owner's DDL fails, starting with the shadow's own CREATE.
#   F3  an operator placed ahead of pg_catalog in the owner's search_path
#       re-aims the body's `<>`. A schema name cannot reach an operator in
#       this body, so the pinned search_path is that half's only defence.
#
# Each leg runs in ONE transaction and rolls it back: the shadow, the probe
# key and the operator never outlive the leg.
#
# ponytail: qualification and the pin both cover the relation names; while
# the pin holds, no behaviour can show a qualifier missing, so that half
# has no biting witness here. A `prosrc` scan would be the upgrade if a
# later body ever drops the pin on purpose.
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402

ADD_FK = ("ALTER TABLE spine.graph_edges ADD CONSTRAINT {} FOREIGN KEY "
          "(tenant_id) REFERENCES spine.tenants (tenant_id)")


class HardenerNamesItsCatalogsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()

    def _session(self):
        # NOT autocommit: the whole leg is one transaction, rolled back.
        conn = psycopg.connect(db_util.DSN)
        self.addCleanup(conn.close)
        return conn

    def _new_ri_states(self, cur, fk: str) -> list[str]:
        """The child-side internal RI triggers of `fk`, read from the REAL
        catalog by its schema name — the session reading them may be the
        shadowed one."""
        cur.execute(
            "SELECT tg.tgenabled FROM pg_catalog.pg_trigger tg "
            "WHERE tg.tgrelid = 'spine.graph_edges'::pg_catalog.regclass "
            "AND tg.tgconstraint = (SELECT k.oid FROM pg_catalog.pg_constraint k "
            "WHERE k.conname = %s)", (fk,))
        return sorted(r[0] for r in cur.fetchall())

    def _assert_hardened(self, states: list[str], leg: str) -> None:
        self.assertEqual(len(states), 2,
                         f"{leg}: found {states} — the probe key made no "
                         "child-side RI trigger, so the check below is vacuous")
        self.assertEqual(
            states, ["A", "A"],
            f"{leg}: the new foreign key's RI triggers are {states}, not "
            "ENABLE ALWAYS. The hardener read what the session put in front "
            "of the catalog, and under `session_replication_role = replica` "
            "this key stops binding")

    def test_a_STALE_pg_trigger_SHADOW_does_not_hide_a_new_foreign_key(self):
        """F1, beside its control. The control first: a clean session's key
        is hardened, so a red in the shadowed session is the shadow's."""
        control = self._session()
        with control.cursor() as cur:
            cur.execute(ADD_FK.format("w5081_ctrl_fk"))
            states = self._new_ri_states(cur, "w5081_ctrl_fk")
        control.rollback()
        self._assert_hardened(states, "control, no shadow")

        conn = self._session()
        with conn.cursor() as cur:
            cur.execute("CREATE TEMP TABLE pg_trigger AS "
                        "SELECT * FROM pg_catalog.pg_trigger")
            cur.execute(ADD_FK.format("w5081_fk"))
            states = self._new_ri_states(cur, "w5081_fk")
        conn.rollback()
        self._assert_hardened(states, "stale pg_trigger shadow")

    def test_a_SHORT_pg_class_SHADOW_does_not_break_the_owners_DDL(self):
        """F2. The hardener must not read the shadow at all — not merely
        survive it."""
        conn = self._session()
        try:
            with conn.cursor() as cur:
                cur.execute("CREATE TEMP TABLE pg_class (x int)")
                cur.execute(ADD_FK.format("w5081_short_fk"))
                states = self._new_ri_states(cur, "w5081_short_fk")
        except psycopg.Error as e:
            self.fail("a temp pg_class with one column made the owner's DDL "
                      f"fail — the hardener read it: {type(e).__name__}: "
                      f"{str(e).splitlines()[0]}")
        finally:
            conn.rollback()
        self._assert_hardened(states, "short pg_class shadow")

    def test_an_OPERATOR_ahead_of_pg_catalog_does_not_re_aim_the_body(self):
        """F3. `public.<>` on `"char"` that answers false would make the
        body's `tg.tgenabled <> 'A'` admit nothing, so no key is ever
        hardened again in that session."""
        conn = self._session()
        with conn.cursor() as cur:
            cur.execute('CREATE FUNCTION public.w5081_never("char", "char") '
                        "RETURNS boolean LANGUAGE sql IMMUTABLE "
                        "AS $$ SELECT false $$")
            cur.execute('CREATE OPERATOR public.<> (LEFTARG = "char", '
                        'RIGHTARG = "char", FUNCTION = public.w5081_never)')
            cur.execute("SET LOCAL search_path = public, pg_catalog")
            cur.execute(ADD_FK.format("w5081_op_fk"))
            states = self._new_ri_states(cur, "w5081_op_fk")
        conn.rollback()
        self._assert_hardened(states, "operator ahead of pg_catalog")


if __name__ == "__main__":
    unittest.main()
