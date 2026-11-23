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
(stage4/probes/probe_c3.json, psycopg 3.3.4, libpq 18): `sqlstate` and
`diag` are None in every case. `exc.pgconn.used_password` is True for a
refused password, an unknown role, a missing database and a NOLOGIN role
(the server asked for the credential, then refused the session), and False
for a refused TCP connection; a timeout and an unresolvable host carry no
`pgconn`. The rule: refused after the server asked for the credential is
configuration and ends the worker; anything else is the world, retried.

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


if __name__ == "__main__":
    unittest.main()
