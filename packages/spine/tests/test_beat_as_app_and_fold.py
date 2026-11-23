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
      each must have run on the pair, asserted by the session users of the
      connections the beat was ACTUALLY given (read inside the beat, at its
      chain organ: #482 E4 i, after the independent check of stage four
      handed a beat the owner's connection and this module stayed green);
  B4. an organ's failure is a privilege refusal hidden as another error:
      every organ error of every beat is checked for 42501's words;
  B5. #634's appeal clock needs a right the Fold took: one unanswered
      appeal, past its clock, is escalated by a beat on the pair and its
      seal is folded by the next (#482 E4 i).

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
         "test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT",
         "test_an_UNANSWERED_APPEAL_is_ESCALATED_and_SEALED_on_the_pair")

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
        self.marked, self.sealed = [], []
        real = worker.beat
        real_seal, real_mark = worker._seal, worker._mark_beat

        def who(conn):
            return conn.execute("SELECT session_user, current_user").fetchone()

        # B3, read INSIDE the beat, whatever the wrapper below passed: the
        # chain organ is handed the beat's own two connections, and the
        # beat's mark (which every completed beat stamps) its app socket.
        def seal_seen(conn, *, fold_conn, **kw):
            self.sealed.append((who(conn), who(fold_conn)))
            return real_seal(conn, fold_conn=fold_conn, **kw)

        def mark_seen(conn, **kw):
            self.marked.append(who(conn))
            return real_mark(conn, **kw)
        self.enterContext(mock.patch.object(worker, "_seal", seal_seen))
        self.enterContext(mock.patch.object(worker, "_mark_beat", mark_seen))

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
        self.assertEqual(self.marked,
                         [("spine_app", "spine_app")] * len(self.beats),
                         "a beat ran on another socket than the app's (B3)")
        chained = sum("chain" in out or "chain" in out["errors"]
                      for out in self.beats)
        self.assertGreaterEqual(chained, 1, "no beat ran the chain (B3)")
        # the terminal organ seals through the same helper: every call, on
        # the pair, and at least one per beat that ran the chain
        self.assertEqual(set(self.sealed),
                         {(("spine_app", "spine_app"),
                           ("spine_fold", "spine_fold"))},
                         "a beat sealed on other sockets than the pair (B3)")
        self.assertGreaterEqual(len(self.sealed), chained)
        super().tearDown()

    def _understanding(self, urgency="elevated"):
        """The living loop's stubbed mind, its durable breaker read through
        an admitted application socket, as `api/app.py` builds it."""
        return super()._understanding(urgency)._replace(
            health=DbProviderHealth(
                lambda: open_app_connection(self.app_dsn, T1)))


    def test_an_UNANSWERED_APPEAL_is_ESCALATED_and_SEALED_on_the_pair(self):
        """B5: her contest, its clock run out, one beat escalates it on the
        pair and the next folds the escalation's seal into the chain."""
        r = self.client.post("/api/reports", json={
            "reporter_ref": "tam@example.edu",
            "content_text": "The fictional Loop Annex side door does not "
                            "latch."})
        self.assertEqual(r.status_code, 200, r.text)
        mine = r.json()
        self.client.cookies.clear()   # she holds only her receipt
        r = self.client.post("/api/reports", json={
            "content_text": "Nobody told me the fictional annex door was "
                            "out of order.",
            "appeal": {"receipt": mine["receipt"]}})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "appealed", r.text)
        appeal_id = r.json()["appeal_id"]
        # her clock run out on the database's clock: its start moved
        # earlier, the one direction the clock's guard allows
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.appeal_clocks SET started_at = "
                        "started_at - interval '300 minutes' WHERE "
                        "tenant_id = %s AND appeal_id = %s", (T1, appeal_id))
            self.assertEqual(cur.rowcount, 1, "fixture: no clock row")
        first = self._beat(understanding=False)
        self.assertEqual(first["errors"], {}, first)
        self.assertEqual(first["appeal_clock"], {"escalated": 1}, first)
        second = self._beat(understanding=False)
        self.assertEqual(second["errors"], {}, second)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.events WHERE "
                        "tenant_id = %s AND literal = "
                        "'report.stale_escalated' AND "
                        "payload->>'appeal_id' = %s", (T1, appeal_id))
            self.assertEqual(cur.fetchone()[0], 1,
                             "the escalation was not sealed by the fold")


def load_tests(loader, tests, pattern):
    return unittest.TestSuite(BeatAsAppAndFold(name) for name in WALKS)


if __name__ == "__main__":
    unittest.main()
