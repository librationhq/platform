"""The paid tranche runner connects as the application, attested (#482 D8).

`evals/tranche/run_tranche.py` connected as the owner and read its campus
from `spine.tenants`. Under the Fold the provider breaker's sockets
(`worker.durable_health`) are admitted only as `spine_app`, so an owner DSN
fails at the first breaker read, after the runner has started. D8 gives the
runner the application's login, taken the way the product's own entry points
take it (`runtime_identity.open_app_connection`).

No tranche runs here: no provider key exists and none is read. The start is
STUBBED at the one seam that would reach a provider, `worker.
assemble_understanding`, which answers "unconfigured", so `main()` returns 2
after it has connected, been admitted and read the route in force.

The failure modes named before this was written:
  F1. the runner opens an unadmitted socket (the owner, or any role): the
      first witness requires the socket `main()` uses to be `spine_app` on
      the named campus, admitted by `open_app_connection`;
  F2. an owner DSN is used and the refusal comes late, mid-run: the second
      witness requires `AppConnectionRefused` before any case is read.

Fictional campus only.
"""

import importlib.util
import os
import pathlib
import tempfile
import unittest
from unittest import mock

import psycopg

from packages.spine import runtime_identity
from packages.spine.tests import db_util
from packages.spine.tests.app_role_fixture import install_app_login

_SRC = (pathlib.Path(__file__).resolve().parents[3]
        / "evals" / "tranche" / "run_tranche.py")


def _load():
    spec = importlib.util.spec_from_file_location("tranche_runner_d8", _SRC)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TrancheStartsAsTheApplication(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.app_dsn = install_app_login(cls)
        cls.runner = _load()

    def _start(self, dsn):
        out = os.path.join(tempfile.mkdtemp(dir=os.environ.get("TMPDIR")),
                           "tranche.json")
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": dsn, "SPINE_TENANT_ID": db_util.TENANT,
            "TRANCHE_FILES": "danger_silence.json", "TRANCHE_OUT": out})
        opened = []
        real = runtime_identity.open_app_connection

        def spy(dsn_, tenant):
            conn = real(dsn_, tenant)
            opened.append(conn.execute(
                "SELECT session_user, current_user, "
                "current_setting('app.tenant_id')").fetchone())
            return conn

        with env, mock.patch.object(self.runner, "open_app_connection",
                                    side_effect=spy), \
                mock.patch.object(self.runner.worker,
                                  "assemble_understanding",
                                  return_value=None), \
                mock.patch.object(self.runner.worker, "understanding_gaps",
                                  return_value=["stubbed: no provider"]):
            code = self.runner.main()
        return code, opened, out

    def test_the_runner_starts_on_an_admitted_application_socket(self):
        code, opened, out = self._start(self.app_dsn)
        self.assertEqual(code, 2, "the stubbed start did not reach the "
                                  "understanding seam")
        self.assertEqual(opened, [("spine_app", "spine_app",
                                   db_util.TENANT)])
        self.assertFalse(os.path.exists(out), "a stubbed start wrote a "
                                              "tranche record")

    def test_an_owner_dsn_is_refused_before_any_case(self):
        with mock.patch.object(self.runner, "load_cases") as cases:
            with self.assertRaises(runtime_identity.AppConnectionRefused):
                self._start(db_util.DSN)
        cases.assert_not_called()
        # the owner's own socket still works: the refusal is admission's
        with psycopg.connect(db_util.DSN) as owner:
            self.assertEqual(owner.execute("SELECT 1").fetchone(), (1,))


if __name__ == "__main__":
    unittest.main()
