# A CLONE OF THE WORKER'S TEMPLATE MUST CARRY NOTHING FROM ONE CLASS TO THE NEXT.
#
# Today `db_util.start_db()` removes the worker's container and applies every
# migration again, so each database-backed class gets a database nothing else
# ever touched. Investigator 4735's plan (§1.2–§1.6) replaces that with a CLONE
# of one sealed, migrated template per worker: faster, and safe only if
# isolation between classes survives. Each method below is the named witness
# of one way a clone could carry one class's state into the next, written
# BEFORE the mechanism: the plan's §5 witnesses as plan door 4750 amended them
# and the hand adjudicated (the mutation witness split one per mutation; a
# template re-opened, written and re-sealed; a parameter privilege granted to
# the application role; a container left behind by the process that built it;
# a system setting written without a reload).
# Each is red against today's fixture, or its docstring says it is green by
# construction and names the sabotage that reddens it once the build is green.
#
# THE NAME IS CHOSEN AGAINST THE SEALED RUNNER'S `partition()`: it deals the
# non-HEAVY modules alphabetically, round-robin, so a name that sorts after
# `test_writer_order` is dealt last — into shard 4, the lightest — and moves
# none of the 153 other modules (measured at aec4670b with the runner's own
# `partition()`, imported and never run).
#
# NOT SHARD-SAFE THE WAY test_gate_shards IS: this module builds, removes and
# rebuilds its worker's container, and starts child processes on the same
# worker id. Run it under your own SPINE_TEST_WORKER; unset is worker 0.
#
# CEILINGS NO WITNESS HERE REACHES CHEAPLY (door 4750's A1), each a hazard
# today as well, with a longer gap: the container's own filesystem (a
# superuser's server-side `COPY … TO PROGRAM`), except the settings file,
# which test_o witnesses through `pg_file_settings`; an advisory lock held by a
# leaked backend on ANOTHER database, which a cluster-wide `pg_locks` count in
# the next class still sees; a leaked child process that reconnects into the
# next class's clone.
import contextlib
import io
import os
import re
import subprocess
import sys
import unittest
from unittest import mock

import psycopg

from packages.spine.tests import db_util

#: The rebuild announcement the plan fixes (§1.2), printed on every rebuild
#: after a process's first; a rebuild is never silent (§2).
REBUILT = f"db_util: building the template in {db_util.CONTAINER}: "
TEMPLATE = "spine_template"
SEQ = "spine.event_staging_staging_seq_seq"


def _row(n):
    """A fictional campus row of its own for each witness that writes one, so
    a row one witness leaked cannot collide with the next witness's insert."""
    return ("INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            f"synthetic) VALUES ('00000000-0000-4000-8000-00000000475{n}', "
            f"'template-witness-{n}', 'Template Witness College {n}', true)")

#: The columns a migration mints a new value into on every run — a random
#: UUID, a per-run salted hash, a timestamp — measured by investigator 4735
#: (at main and r17) and door 4750 (at main) as the only data in which a
#: fresh migration's dump differs from a clone's. (Door 4750, dumping with
#: `--create`, also found initdb's `COMMENT ON DATABASE postgres` absent from
#: the clone; nothing reads it, and this dump does not print it.) After the
#: build they are shared by every class of one process (door 4750's A8).
MINTED = {"spine.operators": {"operator_id", "password_hash", "created_at"},
          "spine.schema_migrations": {"applied_at"},
          "spine.send_policy": {"updated_at"},
          "spine.tenants": {"created_at"}}

#: A child process that builds, runs one class that never calls `stop_db()`
#: (the plan's §1.3 counts 35-plus such classes in the suite), and exits.
ONE_CLASS = """
import unittest
import psycopg
from packages.spine.tests import db_util

class OneClass(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()

    def test_it_reads_its_database(self):
        psycopg.connect(db_util.DSN).close()

unittest.main(argv=["one-class"])
"""


def _q(sql, db="postgres"):
    with psycopg.connect(db_util.DSN.rsplit("/", 1)[0] + "/" + db,
                         autocommit=True) as conn:
        cur = conn.execute(sql)
        return cur.fetchall() if cur.description else None


def _container():
    """The worker container's id as `docker inspect` prints it; '' if none."""
    r = db_util._run("docker", "inspect", "--format", "{{.Id}}",
                     db_util.CONTAINER)
    return r.stdout.decode().strip() if r.returncode == 0 else ""


def _start():
    """`start_db()` as the next class calls it; returns what it said on stderr."""
    err = io.StringIO()
    with contextlib.redirect_stderr(err):
        db_util.start_db()
    return err.getvalue()


def _witness_rows(n):
    return _q("SELECT count(*) FROM spine.tenants "
              f"WHERE slug = 'template-witness-{n}'")[0][0]


def _exec(*cmd):
    r = db_util._run("docker", "exec", db_util.CONTAINER, *cmd)
    if r.returncode:  # an empty dump on both sides must never compare equal
        raise RuntimeError(f"{cmd[0]} failed: {r.stderr.decode()}")
    return [ln for ln in r.stdout.decode().splitlines()
            if not ln.startswith(("\\restrict", "\\unrestrict"))]


def _masked(dump):
    out, cols, mask = [], None, set()
    for line in dump:
        if cols is None:
            if m := re.match(r"COPY (\S+) \((.*)\) FROM stdin;$", line):
                cols = [c.strip().strip('"') for c in m.group(2).split(",")]
                mask = MINTED.get(m.group(1), set())
        elif line == "\\.":
            cols = None
        elif mask:
            line = "\t".join("*" if col in mask else value
                             for col, value in zip(cols, line.split("\t")))
        out.append(line)
    return out


def _as_the_class_sees_it():
    """The class's database as `pg_dump` prints it and the cluster's roles as
    `pg_dumpall` prints them, the minted values and the superuser's password
    masked; and the database-level state `CREATE DATABASE` does not copy."""
    roles = "\n".join(_exec("pg_dumpall", "-U", "postgres", "--roles-only"))
    return (_masked(_exec("pg_dump", "-U", "postgres", "--no-owner",
                          "-d", "postgres")),
            re.sub(r"PASSWORD '[^']*'", "PASSWORD '*'", roles),
            _q("SELECT datacl::text, datconnlimit FROM pg_database "
               "WHERE datname = 'postgres'"),
            _q("SELECT s.setrole, s.setconfig FROM pg_db_role_setting s "
               "JOIN pg_database d ON d.oid = s.setdatabase "
               "WHERE d.datname = 'postgres'"))


class TheTemplateClone(unittest.TestCase):
    """Each test opens with a class start of its own (`start_db()`, or
    test_m's child process), so on a correct fixture no test's verdict
    depends on which test ran before it. On a broken one a failing witness
    can leave its leftover for the next: measured on the plan's prototype,
    test_c's leaked row made test_d's insert collide until each took a row
    of its own (`_row`). A witness left red by a leftover is still red; read
    the first red in name order."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()

    def assertSealed(self):
        with self.assertRaises(psycopg.OperationalError) as caught:
            _q("SELECT 1", db=TEMPLATE)
        self.assertIn("is not currently accepting connections",
                      str(caught.exception))

    def assertRebuilt(self, err, why=""):
        self.assertRegex(err, re.escape(REBUILT) + ".*" + re.escape(why),
                         "the next class was not given a rebuilt template, or "
                         "the rebuild was silent")

    def run_child(self, code):
        """A separate process on this worker's container, rooted in this tree."""
        r = subprocess.run(
            [sys.executable, "-c",
             f"import sys; sys.path.insert(0, {str(db_util.REPO)!r})\n" + code],
            cwd=db_util.REPO, capture_output=True, timeout=900,
            env=dict(os.environ, SPINE_TEST_WORKER=str(db_util.WORKER)))
        self.assertEqual(r.returncode, 0, r.stderr.decode()[-3000:])

    # ponytail: a mutating witness that fails leaves its mutation for the
    # next class in the process — the verdict is red either way; a restore
    # in cleanup would make a red run easier to read, if one ever needs it.
    def assertLeftoverGone(self, mutate, read, clean):
        db_util.start_db()
        _q(mutate)
        err = _start()
        self.assertEqual(_q(read), clean,
                         "one class's cluster-wide leftover reached the next")
        self.assertRebuilt(err, "moved since the seal")

    def test_a_the_NEXT_class_CLONES_in_the_SAME_container_and_STOP_keeps_it(self):
        """Failure mode: the mechanism rebuilds for every class anyway, or
        `stop_db()` removes the container a clone lives in — the suite pays
        today's cost and nobody is told. Compares `docker inspect`'s output
        text, never the process object (door 4750's A11).
        RED AT BASE at the first `assertEqual`: `start_db()` removes and
        re-runs the container, so its id changes."""
        db_util.start_db()
        first = _container()
        db_util.start_db()
        self.assertEqual(_container(), first,
                         "the next class did not clone: its container was "
                         "rebuilt")
        db_util.stop_db()
        self.assertEqual(_container(), first,
                         "stop_db() removed the container the clones live in")
        with self.assertRaises(psycopg.OperationalError) as caught:
            _q("SELECT 1")
        self.assertIn('database "postgres" does not exist',
                      str(caught.exception))
        db_util.start_db()

    def test_b_a_template_left_OPEN_is_RESEALED_by_a_rebuild(self):
        """Failure mode: a class leaves the template open (`ALLOW_CONNECTIONS
        true` is one superuser statement, and every test holds a superuser
        DSN), so a later class can write into what every later clone copies.
        The next class must get a rebuilt, sealed template.
        RED AT BASE at the first `assertSealed`: there is no template, so the
        refusal reads `does not exist`."""
        db_util.start_db()
        self.assertSealed()
        _q(f"ALTER DATABASE {TEMPLATE} WITH ALLOW_CONNECTIONS true")
        err = _start()
        self.assertSealed()
        self.assertRebuilt(err)

    def test_c_a_template_REOPENED_WRITTEN_and_RESEALED_is_NEVER_cloned(self):
        """Failure mode (door 4750's attack A1, driven on the plan's prototype:
        the row reached the next class and nothing was rebuilt): a superuser
        re-opens the template, writes a row and re-seals it, so every catalog
        a fingerprint reads is as it was. The next class must get a rebuild
        and must not see the row.
        RED AT BASE at the first `assertSealed` (`does not exist`)."""
        db_util.start_db()
        self.assertSealed()
        _q(f"ALTER DATABASE {TEMPLATE} WITH ALLOW_CONNECTIONS true")
        _q(_row(2), db=TEMPLATE)
        _q(f"ALTER DATABASE {TEMPLATE} WITH ALLOW_CONNECTIONS false")
        err = _start()
        self.assertEqual(_witness_rows(2), 0,
                         "a row written into the template after its seal "
                         "reached the next class")
        self.assertRebuilt(err)

    def test_d_a_ROW_and_a_SEQUENCE_step_left_by_one_class_are_GONE_for_the_next(self):
        """Failure mode: the clone step does not replace the class's database,
        so a class sees the previous class's rows and sequence position.
        GREEN BY CONSTRUCTION AT BASE: today's `start_db()` destroys the
        container, which satisfies it. Its tooth after the build: a clone
        that runs only after a rebuild (FAIL at the row's absence)."""
        db_util.start_db()
        fresh = _q(f"SELECT last_value, is_called FROM {SEQ}")
        _q(_row(3))
        _q(f"SELECT nextval('{SEQ}')")
        db_util.start_db()
        self.assertEqual(_witness_rows(3), 0,
                         "the previous class's row is in the next class's "
                         "database")
        self.assertEqual(_q(f"SELECT last_value, is_called FROM {SEQ}"), fresh,
                         "the previous class's sequence step carried over")

    def test_e_a_ROLE_ATTRIBUTE_left_by_one_class_is_REBUILT_away(self):
        """Failure mode: `test_console`'s exact flip, `ALTER ROLE
        spine_console_owner BYPASSRLS`, is left by a `finally` that did not
        run, and every later class reads RLS through a bypassing owner. One
        mutation alone, so a fingerprint blind to the attribute reddens this
        leg and no other (door 4750's A2: the bundled witness stayed green).
        RED AT BASE at `assertRebuilt`: today's rebuild is silent."""
        self.assertLeftoverGone(
            "ALTER ROLE spine_console_owner BYPASSRLS",
            "SELECT rolbypassrls FROM pg_roles "
            "WHERE rolname = 'spine_console_owner'", [(False,)])

    def test_f_a_ROLE_MEMBERSHIP_left_by_one_class_is_REBUILT_away(self):
        """Failure mode: a membership granted between two of the migrations'
        own roles reaches every later class. One mutation alone.
        RED AT BASE at `assertRebuilt`."""
        self.assertLeftoverGone(
            "GRANT spine_console_reader TO spine_app",
            "SELECT pg_has_role('spine_app', 'spine_console_reader', "
            "'MEMBER')", [(False,)])

    def test_g_a_ROLE_SETTING_left_by_one_class_is_REBUILT_away(self):
        """Failure mode: `ALTER ROLE … SET` on the application role reaches
        every later session of that role. One mutation alone.
        RED AT BASE at `assertRebuilt`."""
        self.assertLeftoverGone(
            "ALTER ROLE spine_app SET statement_timeout = '5s'",
            "SELECT count(*) FROM pg_db_role_setting WHERE setrole = "
            "(SELECT oid FROM pg_roles WHERE rolname = 'spine_app')", [(0,)])

    def test_h_a_NEW_ROLE_left_by_one_class_is_REBUILT_away(self):
        """Failure mode: a probe role a class created and did not drop reaches
        `test_access_matrix`, which counts every role. One mutation alone.
        RED AT BASE at `assertRebuilt`."""
        self.assertLeftoverGone(
            "CREATE ROLE template_witness_role NOLOGIN",
            "SELECT count(*) FROM pg_roles "
            "WHERE rolname = 'template_witness_role'", [(0,)])

    def test_i_a_PARAMETER_PRIVILEGE_granted_to_the_APPLICATION_ROLE_is_REBUILT_away(self):
        """Failure mode (door 4750's attack A2, driven on the plan's prototype:
        the privilege reached the next class and nothing was rebuilt): `GRANT
        SET ON PARAMETER` writes `pg_parameter_acl`, a shared catalog the
        plan's fingerprint does not read.
        RED AT BASE at `assertRebuilt`."""
        self.assertLeftoverGone(
            "GRANT SET ON PARAMETER log_statement TO spine_app",
            "SELECT has_parameter_privilege('spine_app', 'log_statement', "
            "'SET')", [(False,)])

    def test_j_a_template_built_from_ANOTHER_corpus_is_NEVER_cloned(self):
        """Failure mode: a template sealed from a patched corpus (as
        `test_store_hold_upgrade` builds one) is cloned for the next class,
        which then runs without the newest migration.
        RED AT BASE at `assertRebuilt`."""
        applied = ("SELECT count(*) FROM spine.schema_migrations WHERE "
                   f"version = '{db_util.MIGRATIONS[-1].name[:4]}'")
        with mock.patch.object(db_util, "MIGRATIONS", db_util.MIGRATIONS[:-1]):
            db_util.start_db()
        self.assertEqual(_q(applied), [(0,)],
                         "the class that patched the corpus got the full one")
        err = _start()
        self.assertEqual(_q(applied), [(1,)],
                         "the next class got the patched corpus's template")
        self.assertRebuilt(err, "the migration corpus differs from the sealed one")

    def test_k_a_container_REMOVED_under_the_process_is_REBUILT_not_cloned_into(self):
        """Failure mode: another path removes or replaces the container
        (`test_migration_release` runs its own under the same name; a hand
        `docker rm`), and the next class clones into one that holds no
        sealed template.
        RED AT BASE at `assertRebuilt`."""
        db_util.start_db()
        subprocess.run(["docker", "rm", "-f", "-v", db_util.CONTAINER],
                       check=True, capture_output=True, timeout=120)
        err = _start()
        self.assertEqual(_q("SELECT count(*) FROM spine.schema_migrations"),
                         [(len(db_util.MIGRATIONS),)])
        self.assertRebuilt(err, "the container is not the one this process sealed")

    def test_l_a_CLONE_EQUALS_a_FRESH_MIGRATION_but_for_the_values_MINTED_while_migrating(self):
        """Failure mode: a clone differs from a fresh migration — a
        database-level attribute `CREATE DATABASE` does not copy, a template
        built into the wrong database — so every class tests a schema the
        product never runs on. A future migration that mints another value
        turns this red, loudly and correctly: add the column to MINTED with
        its evidence. Second failure mode, same class start: the rebuild
        that follows a fresh cluster is silent (the plan's `_BUILT` flag,
        §1.2 and §2).
        RED AT BASE as an ERROR, the plan's honest first red (§5 W-7):
        `TypeError` — today's `start_db()` takes no `fresh_cluster`."""
        db_util.start_db(fresh_cluster=True)
        fresh = _as_the_class_sees_it()
        err = _start()
        self.assertEqual(_as_the_class_sees_it(), fresh)
        self.assertRebuilt(err)

    def test_m_a_process_that_BUILT_the_container_leaves_NONE_behind(self):
        """Failure mode (door 4750's A6): with clones `stop_db()` drops only
        the class's database, so every process that built a container — a
        hand-run, a door, the named replay — would leave it running on a
        shared Docker VM. At exit the fixture removes the worker's container
        if and only if this process built it.
        RED AT BASE at the `assertEqual`: a process whose last class never
        calls `stop_db()` leaves its container behind today."""
        self.run_child(ONE_CLASS)
        self.assertEqual(_container(), "",
                         "a process built the worker's container and left it "
                         "behind when it exited")

    def test_n_a_process_that_did_NOT_build_leaves_the_container_UNTOUCHED(self):
        """Failure mode: the exit hook removes the worker's container from a
        process that never built it — any process that imports `db_util`
        (this suite's static guards do) would destroy a live database.
        GREEN BY CONSTRUCTION AT BASE: nothing runs at exit today. Its tooth
        after the build: the exit hook without its 'this process built it'
        condition (FAIL at the `assertEqual`)."""
        db_util.start_db()
        mine = _container()
        self.run_child("from packages.spine.tests import db_util")
        self.assertEqual(_container(), mine,
                         "a process that never built the container removed "
                         "it at exit")

    def test_o_a_SYSTEM_SETTING_written_without_a_RELOAD_is_REBUILT_away(self):
        """Failure mode (door 4750's attack A3, before the reload): `ALTER
        SYSTEM` writes `postgresql.auto.conf` in the container, not a catalog,
        so `pg_settings` does not move until a reload — and any later reload
        or restart (`test_worker_seams` restarts the container) switches it on
        for whichever class runs then. The settings file must be read as part
        of the seal's state, so the next class gets a rebuild.
        RED AT BASE at `assertRebuilt`; the leftover half is GREEN BY
        CONSTRUCTION at base, whose next class gets a new container. Its tooth
        once the build is green: the settings-file term absent from the
        fingerprint (FAIL at the leftover, `[(1,)] != [(0,)]`)."""
        self.assertLeftoverGone(
            "ALTER SYSTEM SET work_mem = '7MB'",
            "SELECT count(*) FROM pg_file_settings WHERE name = 'work_mem'",
            [(0,)])


if __name__ == "__main__":
    unittest.main()
