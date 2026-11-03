"""The per-worker template database: the written failure modes, each with its
witness (suite-speed, maker 7108, 2026-11-03; `db_util.py`'s header).

`start_db()` no longer re-creates the container and re-applies every
migration for each class. It builds that database once, freezes it as a
template, and clones it per class. Each way that can go wrong, named before
the code was written:

- (a) EQUIVALENCE. A clone differs from what the old protocol left: a
  schema object, a database-level property, a role or membership. Witness:
  the schema dump (`pg_dump --schema-only --create`) and the roles dump of a
  clone handed out by the REUSE path equal those of the database the old
  protocol built, byte for byte.
- (b) ISOLATION. Something of class A survives into class B: a table or row,
  a sequence value, an advisory lock, a listener, an open transaction, an
  open connection (to the class database or to any other).
- (c) A STALE TEMPLATE. A migration's bytes change and the old template is
  still handed out.
- (d) THE SERVER'S ARGUMENTS. A reused container lacks the
  `max_connections=150` AC-10's hundred-way race needs.
- (e) CLUSTER STATE. A class changes what a database copy cannot reset (a
  role, ALTER SYSTEM) and the next class inherits it.

Each is red under a sabotage of `db_util.py` recorded in the maker's report.
"""
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import psycopg

from packages.spine.tests import db_util


def _container_id() -> str:
    r = subprocess.run(["docker", "inspect", "--format", "{{.Id}}",
                        db_util.CONTAINER], capture_output=True, text=True,
                       timeout=60)
    return r.stdout.strip()


def _dump() -> str:
    """Schema with the database's own properties, then every role: what a
    class can see of its database's definition and of the cluster's."""
    out = []
    for argv in (("pg_dump", "-U", "postgres", "--schema-only", "--create",
                  "postgres"),
                 ("pg_dumpall", "-U", "postgres", "--roles-only",
                  "--no-role-passwords")):
        r = subprocess.run(["docker", "exec", db_util.CONTAINER, *argv],
                           capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, r.stderr
        # pg_dump 18 brackets its output with a random `\restrict` key.
        out += [line for line in r.stdout.splitlines()
                if not line.startswith(("\\restrict", "\\unrestrict"))]
    return "\n".join(out)


class TemplateDatabase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Each witness calls start_db() itself: most need a build of their
        # own, and a class-level build first would only be thrown away.
        cls.addClassCleanup(db_util.stop_db)

    def _connect(self, database="postgres"):
        conn = psycopg.connect(db_util.DSN.rsplit("/", 1)[0] + "/" + database,
                               autocommit=True)
        self.addCleanup(conn.close)
        return conn

    def test_a_a_REUSED_clone_EQUALS_the_old_protocols_database(self):
        db_util._fresh_container()          # the protocol as it was
        fresh = _dump()
        self.assertIn("CREATE DATABASE postgres", fresh)
        self.assertIn("CREATE ROLE spine_app", fresh)
        db_util._freeze(db_util._digest())  # template + first clone
        built = _container_id()
        db_util.start_db()                  # the reuse path's clone
        self.assertEqual(_container_id(), built,
                         "the container was rebuilt, so this compared the "
                         "old protocol with itself")
        self.assertEqual(_dump(), fresh)

    def test_b_NOTHING_of_class_A_SURVIVES_into_class_B(self):
        db_util.start_db()
        a = self._connect()
        seq = a.execute("SELECT format('%I.%I', schemaname, sequencename) "
                        "FROM pg_sequences ORDER BY 1 LIMIT 1").fetchone()[0]
        before = a.execute(f"SELECT last_value, is_called FROM {seq}").fetchone()
        a.execute("CREATE TABLE public.witness_b (n int)")
        a.execute("INSERT INTO public.witness_b VALUES (7108)")
        for _ in range(3):
            a.execute("SELECT nextval(%s)", (seq,))
        a.execute("SELECT pg_advisory_lock(7108)")
        a.execute("LISTEN witness_b")
        pending = self._connect()
        pending.execute("BEGIN")
        pending.execute("INSERT INTO public.witness_b VALUES (2)")
        elsewhere = self._connect("template1")
        elsewhere.execute("SELECT pg_advisory_lock(7108)")

        db_util.start_db()                  # the class boundary

        b = self._connect()
        self.assertIsNone(b.execute(
            "SELECT to_regclass('public.witness_b')").fetchone()[0])
        self.assertEqual(b.execute(
            f"SELECT last_value, is_called FROM {seq}").fetchone(), before)
        self.assertEqual(b.execute(
            "SELECT count(*) FROM pg_locks WHERE locktype = 'advisory'"
        ).fetchone()[0], 0)
        self.assertEqual(b.execute(
            "SELECT count(*) FROM pg_stat_activity WHERE pid <> "
            "pg_backend_pid() AND backend_type = 'client backend'"
        ).fetchone()[0], 0, "a connection of class A is still open")
        self.assertEqual(b.execute("SHOW max_prepared_transactions"
                                   ).fetchone()[0], "0",
                         "a prepared transaction could outlive its session")
        for old in (a, pending, elsewhere):
            with self.assertRaises(psycopg.OperationalError):
                old.execute("SELECT 1")

    def test_c_a_MIGRATION_BYTE_CHANGE_rebuilds_the_template(self):
        db_util.start_db()
        digest, last = db_util._digest(), db_util.MIGRATIONS[-1]
        scratch = Path(self.enterContext(tempfile.TemporaryDirectory()))
        commented = scratch / "commented" / last.name
        commented.parent.mkdir()
        commented.write_bytes(last.read_bytes() + b"\n-- one byte more\n")
        with mock.patch.object(db_util, "MIGRATIONS",
                               db_util.MIGRATIONS[:-1] + [commented]):
            self.assertNotEqual(db_util._digest(), digest,
                                "a comment-only change keeps the template")
        changed = scratch / last.name
        changed.write_bytes(last.read_bytes()
                            + b"\nCREATE TABLE public.witness_c ();\n")
        before = _container_id()
        with mock.patch.object(db_util, "MIGRATIONS",
                               db_util.MIGRATIONS[:-1] + [changed]):
            db_util.start_db()
        after = _container_id()
        self.assertNotEqual(after, before)
        self.assertIsNotNone(self._connect().execute(
            "SELECT to_regclass('public.witness_c')").fetchone()[0])
        db_util.start_db()                  # the real files again
        self.assertNotEqual(_container_id(), after)
        self.assertIsNone(self._connect().execute(
            "SELECT to_regclass('public.witness_c')").fetchone()[0])

    def test_d_a_REUSED_container_keeps_max_connections_150(self):
        db_util.start_db()
        built = _container_id()
        db_util.start_db()
        self.assertEqual(_container_id(), built, "not the reuse path")
        self.assertEqual(self._connect().execute(
            "SHOW max_connections").fetchone()[0], "150")

    def test_e_CLUSTER_STATE_a_class_changes_REBUILDS_for_the_next(self):
        db_util.start_db()
        built = _container_id()
        c = self._connect()
        c.execute("CREATE ROLE witness_e NOLOGIN")
        c.execute("ALTER SYSTEM SET work_mem = '7108kB'")
        c.close()
        db_util.start_db()
        self.assertNotEqual(_container_id(), built)
        c = self._connect()
        self.assertIsNone(c.execute(
            "SELECT 1 FROM pg_roles WHERE rolname = 'witness_e'").fetchone())
        self.assertIsNone(c.execute(
            "SELECT 1 FROM pg_file_settings WHERE name = 'work_mem'"
        ).fetchone())


if __name__ == "__main__":
    unittest.main()
