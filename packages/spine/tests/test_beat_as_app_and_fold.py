"""THE BEAT AS IT RUNS: a whole report's life on the application's and the
fold's own logins (#482, decision C4 iv, 2026-11-23).

Every other module drives `worker.beat` on the owner's connection for both
the application and the fold (`beat(self.conn, fold_conn=self.conn)`), so no
standing test proved that the beat the standing worker runs (an admitted
`spine_app` socket and a `spine_fold` login, `run_forever`'s pair) can carry
a report from her words to a verified, sealed proof. The independent check
of stage three proved it once by a harness (504 beats re-driven, 0 privilege
errors). This module keeps that proof standing.

It runs the living loop's two whole-life walks unchanged
(`test_living_loop.LivingLoop`): the incident carried by the worker's own
beats (her report, understanding, routing, a draft, a named human's
signature, dispatch, a freeze and its lift, a correction, a confession and
the apology on the wire, each sealed) and the loop that ends at `resolved`
with the route's export verified by a skeptic. Every beat those walks take
is driven on the worker's own pair instead of the owner's connection:

  * the application's socket is admitted by `open_app_connection`
    (session and current user `spine_app`, its campus, its narrowed rights),
  * the fold's socket is `worker._connect_fold` (the `spine_fold` login),
  * the two are verified to share one database (`_verify_connection_pair`),
  * and the mind's durable breaker reads through an admitted app socket.

The failure modes named before this was written:
  B1. an organ needs a right the Fold took from the application (a write to
      the sealed chain, a DELETE, a constructor): the beat reports it under
      `errors`, which every walk requires empty;
  B2. the fold lacks a right its seal needs: `chain` stops sealing, and the
      walks' sealed-literal and verified-export assertions fail;
  B3. the walk silently falls back to the owner: every beat is counted and
      each must have run on the pair, asserted by its session users;
  B4. an organ's failure is a privilege refusal hidden as another error:
      every organ error of every beat is checked for 42501's words.

Fictional campus and identities only (the living loop's own fixtures).
"""

import unittest
from unittest import mock

from packages.spine import worker
from packages.spine.runtime_identity import open_app_connection
from packages.spine.tests import test_living_loop as loop
from packages.spine.tests.app_role_fixture import install_fold_login
from packages.spine.understand.health_store import DbProviderHealth

T1 = loop.T1

#: The walks this module re-runs on the worker's own pair.
WALKS = ("test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS",
         "test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT")

_PRIVILEGE_WORDS = ("permission denied", "InsufficientPrivilege", "42501",
                    "must be owner")


class BeatAsAppAndFold(loop.LivingLoop):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()   # its DB, its campus, the app login for the API
        import os
        cls.app_dsn = os.environ["SPINE_DATABASE_URL"]
        cls.fold_dsn = install_fold_login(cls)
        cls.app = open_app_connection(cls.app_dsn, T1)
        cls.fold = worker._connect_fold(cls.fold_dsn, T1)
        worker._verify_connection_pair(cls.app, cls.fold)
        cls.pair = (cls.app.execute("SELECT session_user, current_user")
                    .fetchone(),
                    cls.fold.execute("SELECT session_user, current_user")
                    .fetchone())

    @classmethod
    def tearDownClass(cls):
        cls.app.close()
        cls.fold.close()
        super().tearDownClass()

    def setUp(self):
        super().setUp()
        self.assertEqual(self.pair, (("spine_app", "spine_app"),
                                     ("spine_fold", "spine_fold")))
        self.beats = []
        real = worker.beat

        def on_the_pair(conn, *args, fold_conn, tenant_id, **seams):
            # The walks pass the owner's connection for both; the standing
            # worker never does. B3: nothing else may reach this point.
            self.assertIs(conn, self.conn, "a walk passed another socket")
            self.assertIs(fold_conn, self.conn)
            out = real(self.app, *args, fold_conn=self.fold,
                       tenant_id=tenant_id, **seams)
            self.beats.append(out)
            return out
        self.enterContext(mock.patch.object(worker, "beat", on_the_pair))

    def tearDown(self):
        refused = [(n, organ, err) for n, out in enumerate(self.beats)
                   for organ, err in (out.get("errors") or {}).items()
                   if any(w in str(err) for w in _PRIVILEGE_WORDS)]
        self.assertEqual(refused, [], "an organ was refused a right (B1/B4)")
        self.assertGreaterEqual(len(self.beats), 2,
                                "the walk ran no beat on the pair (B3)")
        super().tearDown()

    def _understanding(self, urgency="elevated"):
        """The living loop's stubbed mind, its durable breaker read through
        an admitted application socket, as `api/app.py` builds it."""
        return super()._understanding(urgency)._replace(
            health=DbProviderHealth(
                lambda: open_app_connection(self.app_dsn, T1)))


def load_tests(loader, tests, pattern):
    return unittest.TestSuite(BeatAsAppAndFold(name) for name in WALKS)


if __name__ == "__main__":
    unittest.main()
