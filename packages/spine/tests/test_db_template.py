"""The per-worker template database: the written failure modes, each with its
witness (suite-speed, maker 7108, 2026-11-03; `db_util.py`'s header).

`start_db()` no longer re-creates the container and re-applies every
migration for each class. It builds that database once, freezes it as a
template, and clones it per class. Each way that can go wrong, named before
the code was written:

- (a) EQUIVALENCE. A clone differs from what the old protocol left: a
  schema object, a database-level property, a seeded row, a role or
  membership. Witness: the schema dump (`pg_dump --schema-only --create`),
  the data dump and the roles dump of a clone handed out by the REUSE path
  equal those of the database the old protocol built, byte for byte. Both
  are read in one container, so a seeded row's timestamp is equal here; see
  `db_util.py` on what an aged template means for those timestamps.
- (b) ISOLATION. Something of class A survives into class B: a table or row,
  a sequence value, an advisory lock, a listener, an open transaction, an
  open connection (to the class database or to any other).
- (c) A STALE TEMPLATE. A migration's bytes change and the old template is
  still handed out.
- (d) THE SERVER'S ARGUMENTS. A reused container lacks the
  `max_connections=150` AC-10's hundred-way race needs.
- (e) CLUSTER STATE. A class changes what a database copy cannot reset (a
  role, ALTER SYSTEM) and the next class inherits it.
- (f) A BLIND FINGERPRINT. A term of the fingerprint never moves, so (e)'s
  rebuild would not fire for it; or a term moves and never returns, so a
  class that cleaned up after itself forces a rebuild for nothing.
- (g) A WRONG REUSE. A container that is stopped, or not this protocol's, is
  reused; `stop_db()` leaves a connection or the database behind; a second
  process cannot reuse what the first built, or rebuilds it needlessly.

Each is red under a sabotage of `db_util.py` recorded in the maker's report.
"""
import subprocess
import sys
import tempfile
import time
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
    """Schema with the database's own properties, then its data, then every
    role: what a class can see of its database and of the cluster's roles."""
    out = []
    for argv in (("pg_dump", "-U", "postgres", "--schema-only", "--create",
                  "postgres"),
                 ("pg_dump", "-U", "postgres", "--data-only", "postgres"),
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

    def _fingerprint(self):
        with db_util._admin() as admin:
            return admin.execute(db_util._CLUSTER).fetchone()[0]

    def _docker_exec(self, *argv):
        r = subprocess.run(["docker", "exec", db_util.CONTAINER, *argv],
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)

    def _until(self, moved, baseline):
        """The fingerprint, once it has moved (or returned); a reload reaches
        a new backend when the postmaster has read it, so this is bounded,
        never a fixed sleep."""
        deadline = time.monotonic() + 15
        while True:
            now = self._fingerprint()
            if (now != baseline) == moved or time.monotonic() > deadline:
                return now
            time.sleep(0.1)

    def test_f_every_TERM_of_the_fingerprint_MOVES_and_RETURNS(self):
        db_util.start_db()
        admin = db_util._admin()
        self.addCleanup(admin.close)
        pgdata = admin.execute("SHOW data_directory").fetchone()[0]
        directory = "/var/lib/postgresql/witness_f"
        self._docker_exec("mkdir", "-p", directory)
        self._docker_exec("chown", "postgres", directory)
        self.addCleanup(self._docker_exec, "rm", "-rf", directory)
        before = self._fingerprint()
        # Exists throughout, so the event-trigger case moves that count alone.
        admin.execute("CREATE FUNCTION public.witness_e() RETURNS event_trigger "
                      "LANGUAGE plpgsql AS 'BEGIN NULL; END'")
        baseline = self._fingerprint()
        rm = lambda path: lambda: self._docker_exec("rm", path)
        # name: (what moves the term, what returns it). Two terms have no
        # case and cannot move here: `seclabel` (this image loads no label
        # provider) and `prepared` (max_prepared_transactions is 0, witness b).
        cases = {
            "role": (["CREATE ROLE witness_f NOLOGIN"], ["DROP ROLE witness_f"]),
            "role attribute": (["ALTER ROLE spine_app BYPASSRLS"],
                               ["ALTER ROLE spine_app NOBYPASSRLS"]),
            "member": (["GRANT spine_app TO spine_graph_owner"],
                       ["REVOKE spine_app FROM spine_graph_owner"]),
            "rolesetting": (["ALTER ROLE spine_app SET work_mem = '7108kB'"],
                            ["ALTER ROLE spine_app RESET work_mem"]),
            "file": (["ALTER SYSTEM SET work_mem = '7108kB'"],
                     ["ALTER SYSTEM RESET work_mem"]),
            "tablespace": ([f"CREATE TABLESPACE witness_f LOCATION '{directory}'"],
                           ["DROP TABLESPACE witness_f"]),
            "database": (["CREATE DATABASE witness_f TEMPLATE template0"],
                         ["DROP DATABASE witness_f"]),
            "slot": (["SELECT pg_create_physical_replication_slot('witness_f')"],
                     ["SELECT pg_drop_replication_slot('witness_f')"]),
            "origin": (["SELECT pg_replication_origin_create('witness_f')"],
                       ["SELECT pg_replication_origin_drop('witness_f')"]),
            "a subscription, seen as its origin": (
                ["CREATE SUBSCRIPTION witness_f CONNECTION 'dbname=witness_f' "
                 "PUBLICATION witness_f WITH (connect = false, enabled = false, "
                 "create_slot = false, slot_name = NONE)"],
                ["DROP SUBSCRIPTION witness_f"]),
            "comment": (["COMMENT ON ROLE spine_app IS 'witness_f'"],
                        ["COMMENT ON ROLE spine_app IS NULL"]),
            "template1 table": (["CREATE TABLE public.witness_f ()"],
                                ["DROP TABLE public.witness_f"]),
            "template1 function": (
                ["CREATE FUNCTION public.witness_f() RETURNS int "
                 "LANGUAGE sql AS 'SELECT 1'"], ["DROP FUNCTION public.witness_f()"]),
            "template1 schema": (["CREATE SCHEMA witness_f"],
                                 ["DROP SCHEMA witness_f"]),
            "template1 extension": (["CREATE EXTENSION vector"],
                                    ["DROP EXTENSION vector"]),
            "template1 large object": (["SELECT lo_create(7108)"],
                                       ["SELECT lo_unlink(7108)"]),
            "template1 default acl": (
                ["ALTER DEFAULT PRIVILEGES GRANT SELECT ON TABLES TO spine_app"],
                ["ALTER DEFAULT PRIVILEGES REVOKE SELECT ON TABLES FROM spine_app"]),
            "template1 event trigger": (
                ["CREATE EVENT TRIGGER witness_f ON ddl_command_end "
                 "EXECUTE FUNCTION public.witness_e()"],
                ["DROP EVENT TRIGGER witness_f"]),
            "file in pgdata": ([f"COPY (SELECT 1) TO '{pgdata}/witness_f'"],
                               [rm(f"{pgdata}/witness_f")]),
            "file in tmp": (["COPY (SELECT 1) TO '/tmp/witness_f'"],
                            [rm("/tmp/witness_f")]),
        }

        def act(steps):
            for step in steps:
                step() if callable(step) else admin.execute(step)

        for name, (moves, returns) in cases.items():
            with self.subTest(term=name):
                try:
                    act(moves)
                    self.assertNotEqual(self._until(True, baseline), baseline,
                                        "this change is invisible to the fingerprint")
                finally:
                    act(returns)
                self.assertEqual(self._until(False, baseline), baseline,
                                 "the term moved and did not return")
        admin.execute("DROP FUNCTION public.witness_e()")
        self.assertEqual(self._fingerprint(), before)
        # Last, because a reload does not return: the image's own config says
        # max_connections=100 under our command-line 150, so the first reload
        # sets its `pending_restart` for good (measured). A class that reloads
        # gets the next class a rebuild, which is the safe direction.
        admin.execute("SELECT pg_reload_conf()")
        reloaded = self._until(True, before)
        self.assertNotEqual(reloaded, before, "a reload is invisible")
        admin.execute("ALTER SYSTEM SET work_mem = '7108kB'")
        admin.execute("SELECT pg_reload_conf()")
        self._until(True, reloaded)
        # The file is back to where it was, so only the `setting` term moved.
        admin.execute("ALTER SYSTEM RESET work_mem")
        self.assertNotEqual(self._fingerprint(), reloaded,
                            "a live setting is invisible to the fingerprint")
        admin.execute("SELECT pg_reload_conf()")
        self.assertEqual(self._until(False, reloaded), reloaded)

    def test_g_a_STOPPED_or_FOREIGN_container_is_NOT_reused(self):
        db_util.start_db()
        built = _container_id()
        subprocess.run(["docker", "stop", db_util.CONTAINER],
                       capture_output=True, timeout=120, check=True)
        db_util.start_db()
        rebuilt = _container_id()
        self.assertNotEqual(rebuilt, built, "a stopped container was reused")
        self.assertEqual(self._connect().execute("SELECT 1").fetchone()[0], 1)
        db_util.remove_container()
        self.assertEqual(_container_id(), "", "remove_container left it")
        # A server holding the RIGHT template under a container this protocol
        # did not label: only the label refuses it, so it is the leg that
        # bites (a label-less container with no template fails on the template).
        with mock.patch.object(db_util, "LABEL", "libration.someone-else"):
            db_util.start_db()
        foreign = _container_id()
        db_util.start_db()
        self.assertNotEqual(_container_id(), foreign,
                            "a container without the label was reused")
        self.assertEqual(self._connect().execute(
            "SHOW max_connections").fetchone()[0], "150")

    def test_h_STOP_ends_the_database_and_a_SECOND_PROCESS_reuses(self):
        db_util.start_db()
        built = _container_id()
        open_one = self._connect()
        open_one.execute("CREATE TABLE public.witness_h ()")
        db_util.stop_db()
        self.assertEqual(_container_id(), built, "stop_db removed the container")
        with self.assertRaises(psycopg.OperationalError):
            open_one.execute("SELECT 1")
        with self.assertRaises(psycopg.OperationalError):
            psycopg.connect(db_util.DSN, connect_timeout=5)
        child = subprocess.run(
            [sys.executable, "-c",
             "from packages.spine.tests import db_util; db_util.start_db()"],
            cwd=db_util.REPO, capture_output=True, text=True, timeout=300)
        self.assertEqual(child.returncode, 0, child.stderr)
        self.assertNotIn("rebuilding", child.stderr)
        self.assertEqual(_container_id(), built, "the second process rebuilt")
        self.assertIsNone(self._connect().execute(
            "SELECT to_regclass('public.witness_h')").fetchone()[0])


if __name__ == "__main__":
    unittest.main()
