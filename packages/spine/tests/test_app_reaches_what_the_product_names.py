"""The application's role reaches every spine relation the product names, and
a new one only by an explicit grant (#482, decision D3, 2026-11-22).

The Fold's migration (0143) keeps its revokes of 0116's DEFAULT PRIVILEGES
inside `spine`: a table, sequence or function created after it reaches
`spine_app` only by a GRANT in the migration that creates it. Five landed
units (0127, 0128, PG-1, PG-2, 0137) relied on those defaults and wrote no
GRANT (test_access_matrix's note). So the cost of the decision is a class of
failure: a later unit adds a table, its tests run as the owner and pass, and
the deployed application meets `permission denied` on a member's path.

This module makes that failure a red test on the day it is written:
  F1. product code names `INSERT INTO`, `UPDATE`, `FROM`/`JOIN` or `LOCK
      TABLE` on a spine relation the application cannot reach with that verb
      (and the fold does not hold it either): named, with the file;
  F2. product code names `DELETE FROM spine.<relation>` at all: the runtime
      deletes nothing (ruling 160; #482 D1);
  F3. the default revokes are lost and a new spine table silently reaches
      the application again: the third witness creates one in a rolled-back
      transaction and requires the application to hold nothing on it.
The sealing sinks the Fold closes to the application are required to be the
fold's instead. The doors themselves run as `spine_app` in their own modules
(test_api, test_sms_inbound, test_member_door, test_session, the console
modules, test_worker_seams, test_living_loop, ...).
"""

import pathlib
import re
import unittest

import psycopg

from packages.spine.tests import db_util

ROOT = pathlib.Path(__file__).resolve().parents[1]
VERBS = {
    "INSERT": re.compile(r"INSERT\s+INTO\s+spine\.(\w+)", re.I),
    "UPDATE": re.compile(r"\bUPDATE\s+spine\.(\w+)", re.I),
    "DELETE": re.compile(r"DELETE\s+FROM\s+spine\.(\w+)", re.I),
    "SELECT": re.compile(r"\b(?:FROM|JOIN)\s+spine\.(\w+)", re.I),
    "LOCK": re.compile(r"LOCK\s+TABLE\s+spine\.(\w+)", re.I),
}
#: Written by the fold's own socket (0143, ruling 262: "the app role unable
#: to append to the sealed chain"); the application must NOT hold these.
FOLD_ONLY = {("events", "INSERT"), ("chain_state", "INSERT"),
             ("chain_state", "UPDATE"), ("card_merkle", "INSERT"),
             ("checkpoints", "INSERT"), ("event_staging", "UPDATE")}


def named():
    """{(relation, verb): {product files}} over packages/spine, tests out."""
    out = {}
    for path in sorted(ROOT.rglob("*.py")):
        if "tests" in path.relative_to(ROOT).parts:
            continue
        text = path.read_text(encoding="utf-8")
        for verb, rx in VERBS.items():
            for m in rx.finditer(text):
                out.setdefault((m.group(1), verb), set()).add(
                    str(path.relative_to(ROOT)))
    return out


class AppReachesWhatTheProductNames(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.named = named()

    def _reach(self, role, rel, verb):
        privilege = {"SELECT": "SELECT", "INSERT": "INSERT",
                     "UPDATE": "UPDATE"}.get(verb)
        if privilege:
            return self.conn.execute(
                "SELECT pg_catalog.has_any_column_privilege(%s, %s, %s)",
                (role, f"spine.{rel}", privilege)).fetchone()[0]
        # LOCK TABLE ... IN SHARE/ROW EXCLUSIVE MODE: UPDATE, DELETE,
        # TRUNCATE or MAINTAIN on the table (PostgreSQL's LOCK rule).
        return self.conn.execute(
            "SELECT pg_catalog.has_table_privilege(%s, %s, "
            "'UPDATE,DELETE,TRUNCATE,MAINTAIN')",
            (role, f"spine.{rel}")).fetchone()[0]

    def test_the_scan_reads_the_product(self):
        self.assertGreater(len({rel for rel, _ in self.named}), 40,
                           "the scan found almost nothing: it is not "
                           "reading the product's SQL")
        self.assertIn(("reports", "INSERT"), self.named)

    def test_every_relation_the_product_names_is_reachable_by_its_writer(self):
        unreachable, deleted, fold_missing, app_holds_sink = [], [], [], []
        for (rel, verb), files in sorted(self.named.items()):
            exists = self.conn.execute(
                "SELECT pg_catalog.to_regclass(%s) IS NOT NULL",
                (f"spine.{rel}",)).fetchone()[0]
            if not exists:
                continue  # prose naming no relation (a comment's example)
            where = sorted(files)
            if verb == "DELETE":
                deleted.append((rel, where))
            elif (rel, verb) in FOLD_ONLY:
                if not self._reach("spine_fold", rel, verb):
                    fold_missing.append((rel, verb, where))
                if verb == "INSERT" and self._reach("spine_app", rel, verb):
                    app_holds_sink.append((rel, verb))
            elif not self._reach("spine_app", rel, verb):
                unreachable.append((rel, verb, where))
        self.assertEqual(unreachable, [],
                         "product code names a spine relation the "
                         "application cannot reach with that verb: its "
                         "migration owes spine_app an explicit GRANT (0143 "
                         "revoked 0116's defaults inside spine)")
        self.assertEqual(deleted, [], "product code deletes from spine: the "
                                      "runtime deletes nothing (ruling 160)")
        self.assertEqual(fold_missing, [], "a sealing sink is not the fold's")
        self.assertEqual(app_holds_sink, [],
                         "the application can append to the sealed chain")

    def test_a_new_spine_table_reaches_the_application_only_by_a_grant(self):
        with self.assertRaises(_RolledBack):
            with self.conn.transaction():
                self.conn.execute(
                    "CREATE TABLE spine.d3_probe_table (id bigserial)")
                self.conn.execute(
                    "CREATE FUNCTION spine.d3_probe_fn() RETURNS integer "
                    "LANGUAGE sql AS 'SELECT 1'")
                held = self.conn.execute(
                    "SELECT pg_catalog.has_table_privilege('spine_app', "
                    "'spine.d3_probe_table', "
                    "'SELECT,INSERT,UPDATE,DELETE'), "
                    "pg_catalog.has_sequence_privilege('spine_app', "
                    "'spine.d3_probe_table_id_seq', 'USAGE,SELECT,UPDATE'), "
                    "pg_catalog.has_function_privilege('spine_app', "
                    "'spine.d3_probe_fn()', 'EXECUTE')").fetchone()
                # EXECUTE stays PUBLIC's built-in default (#482 D2): only a
                # definer is revoked by name. Table and sequence: nothing.
                self.assertEqual(held, (False, False, True))
                self.conn.execute(
                    "GRANT SELECT ON spine.d3_probe_table TO spine_app")
                self.assertTrue(self.conn.execute(
                    "SELECT pg_catalog.has_table_privilege('spine_app', "
                    "'spine.d3_probe_table', 'SELECT')").fetchone()[0])
                raise _RolledBack

    def test_the_application_holds_DELETE_on_no_table_of_the_product(self):
        """#482 C4 (v), the independent check's F6: socket admission sees a
        DELETE right only on the intake queue and the eight narrowed
        relations, so a `GRANT DELETE ON spine.reports TO spine_app` passed
        the DDL guard and every socket's admission. This reads the LIVE
        catalog: every relation (tables, partitioned tables, views, matviews,
        foreign tables) of every product schema, DELETE or TRUNCATE held by
        spine_app directly, through PUBLIC or by inheritance. The one
        exception is main's by design and named: intake_meta's two cache
        tables, which 0116 grants DELETE for the damper's window reset
        ("cache hygiene, not record destruction")."""
        held = self.conn.execute("""
            SELECT n.nspname || '.' || c.relname
              FROM pg_catalog.pg_class c
              JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
             WHERE n.nspname IN ('spine', 'console', 'graph', 'intake_meta',
                                 'spine_guard')
               AND c.relkind IN ('r', 'p', 'v', 'm', 'f')
               AND pg_catalog.has_table_privilege(
                       'spine_app', c.oid, 'DELETE,TRUNCATE')
             ORDER BY 1""").fetchall()
        self.assertEqual(
            [name for (name,) in held],
            ["intake_meta.content_keys", "intake_meta.report_meta"],
            "the application can delete from a product relation: the "
            "runtime deletes nothing (ruling 160; #482 D1)")
        # the reading is live: one stray grant, inside a rolled-back
        # transaction, is seen
        with self.assertRaises(_RolledBack):
            with self.conn.transaction():
                self.conn.execute("SET LOCAL event_triggers = off")
                self.conn.execute("GRANT DELETE ON spine.reports TO spine_app")
                self.assertIn(("spine.reports",), self.conn.execute(
                    "SELECT n.nspname || '.' || c.relname "
                    "FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n "
                    "ON n.oid = c.relnamespace WHERE n.nspname = 'spine' "
                    "AND pg_catalog.has_table_privilege('spine_app', c.oid, "
                    "'DELETE,TRUNCATE')").fetchall())
                raise _RolledBack


class _RolledBack(Exception):
    """Leaves the probe's transaction so nothing it created survives."""


if __name__ == "__main__":
    unittest.main()
