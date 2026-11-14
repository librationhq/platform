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
# Each shadow/operator leg runs in ONE transaction and rolls it back: the
# shadow, the probe key and the operator never outlive the leg.
#
# ponytail: qualification and the pin both cover the relation names; while
# the pin holds, no behaviour can show a qualifier missing, so that half
# has no biting witness here. A `prosrc` scan would be the upgrade if a
# later body ever drops the pin on purpose.
import difflib
import pathlib
import sys
import time
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg import sql  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402

ADD_FK = ("ALTER TABLE spine.graph_edges ADD CONSTRAINT {} FOREIGN KEY "
          "(tenant_id) REFERENCES spine.tenants (tenant_id)")

# F-B1 failure modes: a small new-FK leg can hide recursive work that fails
# on a real backlog; a dump comparison without executing a restore cannot
# show that the restored keys bind. These witnesses keep the installed DDL
# callback active, use the unchanged 120s bounds, and never install a helper
# body or a recursion bypass. They do not establish a recursion-depth bound.
RI_CENSUS = """
SELECT n.nspname, c.relname, tg.tgname, tg.tgenabled
FROM pg_catalog.pg_trigger tg
JOIN pg_catalog.pg_class c ON c.oid = tg.tgrelid
JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname NOT LIKE 'pg\\_%'
  AND n.nspname <> 'information_schema'
  AND tg.tgisinternal
  AND EXISTS (SELECT 1 FROM pg_catalog.pg_attribute a
              WHERE a.attrelid = c.oid AND a.attname = 'tenant_id'
                AND NOT a.attisdropped)
ORDER BY 1, 2, 3
"""


# PG18 preserves a nested AND made by BETWEEN during parse analysis, but
# reparsing pg_dump's explicit AND chain flattens that left child. Pin the
# complete three definitions from migrations 0083/0106, not just their names.
# This is a directional, fail-closed allowance of exactly six parentheses;
# every other schema byte, including all constraint literals, still compares.
# PostgreSQL REL_18_6: parse_expr.c transformAExprBetween/transformBoolExpr,
# gram.y makeAndExpr, ruleutils.c get_rule_expr's T_BoolExpr arm.
RESTORE_CHECK_LINE_PAIRS = (
    (
        b"\n    CONSTRAINT an_instruction_is_a_visible_line CHECK (((instruction IS NULL) OR (((length(instruction) >= 1) AND (length(instruction) <= 512)) AND (btrim(instruction) <> ''::text) AND (instruction !~ '[[:cntrl:]]'::text)))),\n",
        b"\n    CONSTRAINT an_instruction_is_a_visible_line CHECK (((instruction IS NULL) OR ((length(instruction) >= 1) AND (length(instruction) <= 512) AND (btrim(instruction) <> ''::text) AND (instruction !~ '[[:cntrl:]]'::text)))),\n",
    ),
    (
        b"\n    CONSTRAINT send_freeze_episodes_reason_check CHECK ((((length(reason) >= 1) AND (length(reason) <= 512)) AND (btrim(reason) <> ''::text) AND (reason !~ '[[:cntrl:]]'::text))),\n",
        b"\n    CONSTRAINT send_freeze_episodes_reason_check CHECK (((length(reason) >= 1) AND (length(reason) <= 512) AND (btrim(reason) <> ''::text) AND (reason !~ '[[:cntrl:]]'::text))),\n",
    ),
    (
        b"\n    CONSTRAINT tenant_send_freeze_reason_is_stated CHECK ((((length(reason) >= 1) AND (length(reason) <= 512)) AND (btrim(reason) <> ''::text) AND (reason !~ '[[:cntrl:]]'::text))),\n",
        b"\n    CONSTRAINT tenant_send_freeze_reason_is_stated CHECK (((length(reason) >= 1) AND (length(reason) <= 512) AND (btrim(reason) <> ''::text) AND (reason !~ '[[:cntrl:]]'::text))),\n",
    ),
)


def _schema_after_pg18_restore(source):
    """Expected dump after only the three pinned BETWEEN grouping changes."""
    for before, after in RESTORE_CHECK_LINE_PAIRS:
        count = source.count(before)
        if count != 1:
            name = before.split()[1].decode('ASCII')
            raise AssertionError(
                f'source schema has {count} exact definitions for {name}; '
                'the restore grouping allowance needs review')
        source = source.replace(before, after)
    return source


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

    def _ri_census(self, cur):
        cur.execute(RI_CENSUS)
        return cur.fetchall()

    def _hardener_posture(self, cur):
        """Portable function/callback identities and privilege metadata, no OIDs."""
        cur.execute(
            "SELECT p.proname, pg_catalog.pg_get_functiondef(p.oid), "
            "pg_catalog.pg_get_userbyid(p.proowner), p.prosecdef, p.proconfig, "
            "p.proacl::text FROM pg_catalog.pg_proc p "
            "JOIN pg_catalog.pg_namespace n ON n.oid=p.pronamespace "
            "WHERE n.nspname='spine' AND p.proname IN "
            "('harden_graph_ri','harden_graph_ri_on_ddl') ORDER BY 1")
        functions = cur.fetchall()
        self.assertEqual([row[0] for row in functions],
                         ['harden_graph_ri', 'harden_graph_ri_on_ddl'])
        self.assertFalse(functions[0][3], 'restore hardener must remain invoker')
        self.assertEqual(functions[0][4], ['search_path=pg_catalog, pg_temp'])
        cur.execute(
            "SELECT e.evtname, e.evtevent, pg_catalog.pg_get_userbyid(e.evtowner), "
            "e.evtenabled, e.evttags, n.nspname, p.proname "
            "FROM pg_catalog.pg_event_trigger e "
            "JOIN pg_catalog.pg_proc p ON p.oid=e.evtfoid "
            "JOIN pg_catalog.pg_namespace n ON n.oid=p.pronamespace "
            "WHERE e.evtname='graph_ri_stays_always'")
        event = cur.fetchall()
        self.assertEqual(len(event), 1)
        self.assertEqual(event[0][0:2], ('graph_ri_stays_always', 'ddl_command_end'))
        self.assertEqual(event[0][3:],
                         ('O', None, 'spine', 'harden_graph_ri_on_ddl'))
        return functions, event

    def _dump(self, database, *options):
        result = db_util._run('docker', 'exec', db_util.CONTAINER,
                              'pg_dump', '-U', 'postgres', *options, database)
        self.assertEqual(result.returncode, 0, result.stderr.decode(errors='replace'))
        return result.stdout

    def _comparable_dump(self, database, option):
        # PG18's random client-side restrict token is not database content.
        return b'\n'.join(line for line in self._dump(database, option).splitlines()
                          if not line.startswith((b'\\restrict', b'\\unrestrict')))

    def _dump_difference(self, expected, actual, label):
        # Diagnostic only: retain the complete raw source/restored difference.
        # A custom assertion message retains every changed hunk, without the
        # abbreviated bytes repr that hid the original restore difference.
        return '\n'.join(difflib.unified_diff(
            expected.decode('UTF8', errors='backslashreplace').splitlines(),
            actual.decode('UTF8', errors='backslashreplace').splitlines(),
            fromfile='source-' + label, tofile='restored-' + label, lineterm=''))

    def test_a_256_TRIGGER_BACKLOG_is_drained_with_the_installed_callback(self):
        """64 real composite FKs, half in each tenant schema; all DDL rolls back."""
        conn = self._session()
        pending = None
        elapsed = None
        try:
            with conn.cursor() as cur:
                cur.execute("SET LOCAL statement_timeout='120s'")
                posture = self._hardener_posture(cur)
                before = self._ri_census(cur)
                self.assertTrue(before)
                self.assertEqual([row for row in before if row[3] != 'A'], [])
                # The O event remains installed/enabled. Replica is used only
                # to accumulate the backlog, then restored BEFORE hardening.
                cur.execute('SET LOCAL session_replication_role=replica')
                for i in range(64):
                    schema = 'spine' if i < 32 else 'intake_meta'
                    cur.execute(sql.SQL(
                        'CREATE TABLE {}.{} (tenant_id uuid NOT NULL, '
                        'card_id uuid NOT NULL, CONSTRAINT {} '
                        'FOREIGN KEY(tenant_id,card_id) '
                        'REFERENCES spine.cards(tenant_id,card_id))').format(
                            sql.Identifier(schema), sql.Identifier(f'w9084_capacity_{i}'),
                            sql.Identifier(f'w9084_capacity_fk_{i}')))
                cur.execute('SET LOCAL session_replication_role=origin')
                cur.execute('SHOW session_replication_role')
                self.assertEqual(cur.fetchone()[0], 'origin')
                census = self._ri_census(cur)
                pending = [row for row in census if row[3] != 'A']
                self.assertGreaterEqual(len(pending), 256)
                self.assertEqual(len(census), len(before) + 256)
                cur.execute(
                    "SELECT k.conname, count(tg.oid) FROM pg_catalog.pg_constraint k "
                    "JOIN pg_catalog.pg_trigger tg ON tg.tgconstraint=k.oid "
                    "WHERE k.conname LIKE 'w9084_capacity_fk_%' "
                    "GROUP BY k.oid, k.conname ORDER BY k.conname")
                counts = cur.fetchall()
                self.assertEqual(len(counts), 64)
                self.assertEqual({count for _, count in counts}, {4})
                start = time.monotonic()
                try:
                    cur.execute('SELECT spine.harden_graph_ri()')
                finally:
                    elapsed = time.monotonic() - start
                self.assertLess(elapsed, 120)
                after = self._ri_census(cur)
                self.assertEqual(len(after), len(census))
                self.assertEqual([row for row in after if row[3] != 'A'], [])
                self.assertEqual(self._hardener_posture(cur), posture)
        finally:
            conn.rollback()
            print(f'F-B1 capacity: pending={None if pending is None else len(pending)} '
                  f'hardener_elapsed_seconds={elapsed} statement_bound_seconds=120',
                  flush=True)

    def test_LOGICAL_RESTORE_then_explicit_hardening_restores_REPLICA_RI(self):
        """Real pg_dump -> psql into an owned fresh DB, on this fixture's container.

        Compare complete schema/data dumps and ledger rows plus hardener/event
        metadata. Cluster roles already exist in this same container: this is
        not a cross-cluster role/extension installation or physical/PITR proof.
        """
        database = 'w9084_restore_' + uuid.uuid4().hex
        source = self._session()
        with source.cursor() as cur:
            posture = self._hardener_posture(cur)
            original = self._ri_census(cur)
            self.assertTrue(original)
            self.assertEqual([row for row in original if row[3] != 'A'], [])
            cur.execute('SELECT * FROM spine.schema_migrations ORDER BY version')
            ledger = cur.fetchall()
        source.rollback()
        schema = self._comparable_dump('postgres', '--schema-only')
        data = self._comparable_dump('postgres', '--data-only')
        dump = self._dump('postgres')
        restored = None
        with psycopg.connect(db_util._ADMIN_DSN, autocommit=True) as admin:
            admin.execute("SET statement_timeout='120s'")
            # CREATE has no IF NOT EXISTS: a collision never gives ownership.
            admin.execute(sql.SQL('CREATE DATABASE {} TEMPLATE template0').format(
                sql.Identifier(database)))
            try:
                start = time.monotonic()
                try:
                    result = db_util._run(
                        'docker', 'exec', '-i', db_util.CONTAINER, 'psql',
                        '-X', '-U', 'postgres', '-d', database,
                        '-v', 'ON_ERROR_STOP=1', stdin=dump)
                finally:
                    print(f'F-B1 restore: database={database} '
                          f'elapsed_seconds={time.monotonic() - start:.6f} '
                          'runner_bound_seconds=120', flush=True)
                self.assertEqual(result.returncode, 0,
                                 result.stderr.decode(errors='replace'))
                restored = psycopg.connect(
                    psycopg.conninfo.make_conninfo(db_util.DSN, dbname=database))
                with restored.cursor() as cur:
                    cur.execute("SET LOCAL statement_timeout='120s'")
                    self.assertEqual(self._hardener_posture(cur), posture)
                    prior = self._ri_census(cur)
                    self.assertEqual(len(prior), len(original))
                    start = time.monotonic()
                    try:
                        cur.execute('SELECT spine.harden_graph_ri()')
                    finally:
                        elapsed = time.monotonic() - start
                        print(f'F-B1 restored hardener: '
                              f'pending={sum(row[3] != "A" for row in prior)} '
                              f'elapsed_seconds={elapsed:.6f} '
                              'statement_bound_seconds=120', flush=True)
                    self.assertLess(elapsed, 120)
                    after = self._ri_census(cur)
                    self.assertEqual(len(after), len(original))
                    self.assertEqual([row for row in after if row[3] != 'A'], [])
                    self.assertEqual(self._hardener_posture(cur), posture)
                    cur.execute('SELECT * FROM spine.schema_migrations ORDER BY version')
                    self.assertEqual(cur.fetchall(), ledger)
                restored.commit()
                restored_schema = self._comparable_dump(database, '--schema-only')
                self.assertEqual(restored_schema, _schema_after_pg18_restore(schema),
                                 self._dump_difference(schema, restored_schema, 'schema'))
                restored_data = self._comparable_dump(database, '--data-only')
                self.assertEqual(restored_data, data,
                                 self._dump_difference(data, restored_data, 'data'))
                # Complete lawful and foreign rows isolate the named composite
                # FK from NOT NULL, uniqueness and RLS errors. Fixture superuser
                # matches the explicit invoker's required executor capability.
                with restored.transaction(force_rollback=True), restored.cursor() as cur:
                    cur.execute("SET LOCAL statement_timeout='120s'")
                    other, own_card, foreign_card = (uuid.uuid4() for _ in range(3))
                    cur.execute(
                        "INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
                        "VALUES(%s,'w9084-restore','Fictional Restore Campus',true)", (other,))
                    cur.execute('INSERT INTO spine.cards(tenant_id,card_id) '
                                'VALUES(%s,%s),(%s,%s)',
                                (db_util.TENANT, own_card, other, foreign_card))
                    cur.execute('SET LOCAL session_replication_role=replica')
                    insert = ('INSERT INTO spine.work_orders '
                              '(tenant_id,card_id,idempotency_key,packet_sha256) '
                              'VALUES(%s,%s,%s,%s)')
                    cur.execute(insert, (db_util.TENANT, own_card, 'w9084-own', 'sha'))
                    self.assertEqual(cur.rowcount, 1)
                    with self.assertRaises(psycopg.errors.ForeignKeyViolation) as caught, \
                            restored.transaction(force_rollback=True):
                        cur.execute(insert, (db_util.TENANT, foreign_card, 'w9084-foreign', 'sha'))
                    self.assertEqual(caught.exception.sqlstate, '23503')
                    self.assertEqual(caught.exception.diag.constraint_name,
                                     'work_orders_tenant_card_fkey')
                    cur.execute("SELECT count(*) FROM spine.work_orders "
                                "WHERE idempotency_key IN ('w9084-own','w9084-foreign')")
                    self.assertEqual(cur.fetchone()[0], 1)
            finally:
                if restored is not None:
                    restored.close()
                # A timed-out docker client can leave its psql backend alive.
                # FORCE is scoped to this exact freshly created owned database.
                admin.execute(sql.SQL('DROP DATABASE {} WITH (FORCE)').format(
                    sql.Identifier(database)))
                exists = admin.execute('SELECT 1 FROM pg_catalog.pg_database '
                                       'WHERE datname=%s', (database,)).fetchall()
                self.assertEqual(exists, [], 'owned restore database survived cleanup')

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


class RestoreSchemaGroupingAllowanceTest(unittest.TestCase):
    """Changed pinned source definitions must fail closed before substitution."""

    def test_only_the_pinned_three_groupings_are_allowed(self):
        source = b''.join(before for before, _ in RESTORE_CHECK_LINE_PAIRS)
        expected = b''.join(after for _, after in RESTORE_CHECK_LINE_PAIRS)
        self.assertEqual(_schema_after_pg18_restore(source), expected)
        self.assertEqual(len(source) - len(expected), 6)
        for before, after in RESTORE_CHECK_LINE_PAIRS:
            for old, new in ((b'>= 1', b'>= 0'), (b'<= 512', b'<= 513'),
                             (b' AND ', b' OR '), (b'!~', b'~'),
                             (b'[[:cntrl:]]', b'[[:space:]]')):
                with self.subTest(constraint=before.split()[1], change=(old, new)):
                    self.assertIn(old, before)
                    changed_source = source.replace(
                        before, before.replace(old, new, 1), 1)
                    with self.assertRaises(AssertionError):
                        _schema_after_pg18_restore(changed_source)
            for changed_source in (source.replace(before, b'', 1),
                                   source + before,
                                   source.replace(before, after, 1)):
                with self.subTest(source_definition=before.split()[1]):
                    with self.assertRaises(AssertionError):
                        _schema_after_pg18_restore(changed_source)


if __name__ == "__main__":
    unittest.main()
