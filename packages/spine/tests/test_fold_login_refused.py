"""A login the server refuses ends the heartbeat at once, named; the world's
failures are retried (#482, decision C3, 2026-11-23).

The independent check of stage three measured (its F3, case A): with the
fold's password changed, the standing worker stayed up, logged only
"beat: the world failed (OperationalError) — reconnecting in 30s", and
never beat again: nothing was sealed, paged, dispatched or handed off for
anyone on the campus. The code's branch for an authentication refusal read
`exc.sqlstate`, which psycopg leaves None on every failed connect, so it
never ran.

What psycopg exposes on a failed connect, measured on this database
(#482's stage-four probe; psycopg 3.3.4, libpq 18): `sqlstate` and
`diag` are None in every case. `exc.pgconn.used_password` is True for a
refused password, an unknown role, a missing database and a NOLOGIN role
(the server asked for the credential, then refused the session), and False
for a refused TCP connection; a timeout and an unresolvable host carry no
`pgconn`. The rule: refused after the server asked for the credential is
configuration and ends the worker; anything else is the world, retried.
Since #482 E3 (2026-11-24) one exception: a server out of connection
slots ("remaining connection slots are reserved ...") also answers after
the credential, and it is the world's, retried.

The failure modes named before this was written:
  L1. a refused fold password is retried for ever as weather (measured);
  L2. a missing database is retried for ever as weather;
  L3. the application's own refused login is retried for ever once the
      pair reconnects;
  L4. the cure over-reaches and ends the worker on the world's failures:
      an unreachable port must still be retried;
  L5. the worker ends without naming why: the cause is in its message.

Every witness drives the worker's public entry (`run_forever`, and the
`python -m packages.spine.worker` process itself) on real logins.
Fictional campus and identities only.
"""

import os
import pathlib
import socket
import subprocess
import sys
import time
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.runtime_identity import AppConnectionRefused  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.app_role_fixture import (  # noqa: E402
    install_app_login, install_fold_login)

T = db_util.TENANT
ROOT = pathlib.Path(__file__).resolve().parents[3]


def _free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


class LoginRefusedEndsTheWorker(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.app_dsn = install_app_login(cls)
        cls.fold_dsn = install_fold_login(cls)

    def _owner(self, statement):
        with psycopg.connect(db_util.DSN, autocommit=True) as owner:
            owner.execute(statement)

    def _rotate(self, role, back):
        """The role's password changed elsewhere: the login this worker holds
        is now refused by the server. Restored at cleanup."""
        self.addCleanup(self._owner,
                        f"ALTER ROLE {role} PASSWORD '{back}'")
        self._owner(f"ALTER ROLE {role} PASSWORD 'fictional-rotated'")

    def _standing(self, app_dsn, fold_dsn):
        """The standing loop (`once=False`). Its backoff sleep is replaced
        by a stop request, so a retried failure returns `{}` after ONE
        backoff instead of looping for ever; the calls are returned."""
        slept = []

        def stop(seconds):
            slept.append(seconds)
            return True
        with mock.patch.object(worker, "_sleep_unless_stopped", stop):
            out = worker.run_forever(app_dsn, fold_dsn=fold_dsn,
                                     tenant_id=T, once=False)
        return out, slept

    def _process(self, app_dsn, fold_dsn):
        env = {"PATH": os.environ["PATH"], "SPINE_DATABASE_URL": app_dsn,
               "SPINE_FOLD_DATABASE_URL": fold_dsn, "SPINE_TENANT_ID": T,
               "TMPDIR": os.environ.get("TMPDIR", "")}
        return subprocess.run(
            [sys.executable, "-m", "packages.spine.worker"], cwd=str(ROOT),
            env=env, capture_output=True, text=True, timeout=120)

    def test_a_REFUSED_fold_password_ends_the_worker_at_once_named(self):
        self._rotate("spine_fold", "fictional-fold")
        with self.assertRaisesRegex(worker.FoldConnectionRefused,
                                    "password authentication failed") as no:
            self._standing(self.app_dsn, self.fold_dsn)
        self.assertNotIn("fictional-fold", str(no.exception))
        # the real process: it ends, non-zero, and says why
        r = self._process(self.app_dsn, self.fold_dsn)
        self.assertNotEqual(r.returncode, 0, r.stderr[-2000:])
        self.assertIn("FoldConnectionRefused", r.stderr)
        self.assertIn("password authentication failed", r.stderr)
        self.assertNotIn("the world failed", r.stderr + r.stdout)

    def test_a_MISSING_fold_database_ends_the_worker_at_once_named(self):
        missing = self.fold_dsn.rsplit("/", 1)[0] + "/no_such_database"
        with self.assertRaisesRegex(worker.FoldConnectionRefused,
                                    "does not exist"):
            self._standing(self.app_dsn, missing)

    def test_the_application_s_REFUSED_login_ends_the_worker_at_once(self):
        self._rotate("spine_app", "fictional-app")
        with self.assertRaisesRegex(AppConnectionRefused,
                                    "password authentication failed"):
            self._standing(self.app_dsn, self.fold_dsn)
        r = self._process(self.app_dsn, self.fold_dsn)
        self.assertNotEqual(r.returncode, 0, r.stderr[-2000:])
        self.assertIn("AppConnectionRefused", r.stderr)

    def test_an_UNREACHABLE_fold_port_is_the_world_and_is_retried(self):
        unreachable = (f"postgresql://spine_fold:fictional-fold@127.0.0.1:"
                       f"{_free_port()}/postgres")
        with self.assertLogs(worker.log, "WARNING") as logs:
            out, slept = self._standing(self.app_dsn, unreachable)
        self.assertEqual(out, {}, "no beat ran")
        self.assertEqual(slept, [worker.BACKOFF_SECONDS],
                         "the world's failure was not retried")
        self.assertIn("the world failed", "\n".join(logs.output))

    # ── #482 E3 (stage five, 2026-11-24): a capacity refusal is weather ──
    # The independent check of stage four filled the server's non-reserved
    # slots and the fold's login got "remaining connection slots are
    # reserved ..." AFTER the server asked for the password: the worker
    # ENDED as if its login were refused, in 0.04 s, with no backoff, so a
    # connection-exhaustion incident would stop sealing, paging and dispatch
    # for the campus (and crash-loop under a supervisor). The failure modes:
    #   L6. the server out of slots ends the worker (measured), for the
    #       application's login or the fold's;
    #   L7. ~~the cure over-reaches: a CONNECTION LIMIT an administrator set,
    #       for the role or the database, must still end it, named~~.
    #       Withdrawn by #482 G4 (2026-11-24): the law's attack of round one
    #       reached a role's limit of 2 with two of the API's own sockets
    #       held, and the worker ended on load. A CONNECTION LIMIT, for the
    #       role or the database, is capacity too: the world's, retried. A
    #       refused password, a missing role or database, NOLOGIN and no
    #       password still end the worker, named (the tests above).
    def _fill(self, leave):
        """Hold superuser sockets until `leave` ordinary logins fit before
        the server answers that the remaining slots are reserved. Returns
        the held sockets (closed at cleanup)."""
        held = [psycopg.connect(db_util.DSN, autocommit=True)]
        self.addCleanup(lambda: [c.close() for c in held])
        # a socket closed a moment ago may still hold its slot: count only
        # once this class's own last sockets have gone (bounded)
        deadline = time.monotonic() + 30
        while held[0].execute(
                "SELECT count(*) FROM pg_stat_activity WHERE backend_type = "
                "'client backend' AND pid <> pg_backend_pid()").fetchone()[0]:
            if time.monotonic() > deadline:
                raise AssertionError("fixture: other sockets never closed")
            time.sleep(0.05)
        count = held[0].execute(
            "SELECT current_setting('max_connections')::int "
            "- current_setting('superuser_reserved_connections')::int "
            "- current_setting('reserved_connections')::int "
            "- (SELECT count(*) FROM pg_stat_activity "
            "   WHERE backend_type = 'client backend')").fetchone()[0]
        for _ in range(count - leave):
            held.append(psycopg.connect(db_util.DSN, autocommit=True))
        return held

    def test_a_server_OUT_OF_SLOTS_is_the_world_and_is_retried(self):
        for who, leave in (("the application's login", 0),
                           ("the fold's login", 1)):
            with self.subTest(refused=who):
                held = self._fill(leave)
                seen = []
                real = worker._connect_fold

                def connect_fold(dsn, tenant_id):
                    try:
                        return real(dsn, tenant_id)
                    except BaseException as exc:
                        seen.append(str(exc))
                        raise
                try:
                    with mock.patch.object(worker, "_connect_fold",
                                           connect_fold), \
                            self.assertLogs(worker.log, "WARNING") as logs:
                        out, slept = self._standing(self.app_dsn,
                                                    self.fold_dsn)
                finally:
                    for c in held:
                        c.close()
                self.assertEqual(out, {}, "no beat ran")
                self.assertEqual(slept, [worker.BACKOFF_SECONDS],
                                 "the world's failure was not retried")
                self.assertIn("the world failed", "\n".join(logs.output))
                if leave:   # the app took the last slot; the fold was refused
                    self.assertEqual(len(seen), 1, seen)
                    self.assertIn("remaining connection slots are reserved",
                                  seen[0])

    def test_a_CONNECTION_LIMIT_reached_is_the_world_and_is_retried(self):
        """G4: ~~ends it named~~ (stage five's L7, ENDED); now RETRIED."""
        for limit, undo, said in (
                ("ALTER ROLE spine_fold CONNECTION LIMIT 0",
                 "ALTER ROLE spine_fold CONNECTION LIMIT -1",
                 "too many connections for role"),
                ("ALTER DATABASE postgres CONNECTION LIMIT 0",
                 "ALTER DATABASE postgres CONNECTION LIMIT -1",
                 "too many connections for database")):
            with self.subTest(limit=limit):
                self.addCleanup(self._owner, undo)
                self._owner(limit)
                refused = None
                try:
                    # the limit is live: the fold's own login meets it
                    with self.assertRaisesRegex(psycopg.OperationalError,
                                                said):
                        refused = psycopg.connect(self.fold_dsn)
                    with self.assertLogs(worker.log, "WARNING") as logs:
                        out, slept = self._standing(self.app_dsn,
                                                    self.fold_dsn)
                    self.assertEqual(out, {}, "no beat ran")
                    self.assertEqual(slept, [worker.BACKOFF_SECONDS],
                                     "the limit was not retried")
                    self.assertIn("the world failed", "\n".join(logs.output))
                finally:
                    if refused is not None:
                        refused.close()
                    self._owner(undo)


if __name__ == "__main__":
    unittest.main()
