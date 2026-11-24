"""JOURNEY 4 x AN INTERRUPTED SESSION — A STANDING WORKER ACROSS A DATABASE
RESTART: the worker a maintainer left running loses its database mid-night,
a report is filed after the server is back, and a stranger's copy of the
published CLI is the verdict.

**THE JOURNEY (the capability ledger's G-J4-d):** one real standing worker
process, the production entry, beats on this class's own campus. A report
is filed and the worker folds and anchors it. The class's own Postgres
container is restarted under the worker. A second report is filed after
the restart. The same process reconnects, which the operator reads as the
health route's last beat, and it folds and anchors the second report. The
artifact the story ends in is the route's export of that card, GREEN in
the published CLI's own process with the CA and the head pinned, its chain
holding both reports' intake events: the night it verifies spans the
restart (TESTING_DOCTRINE.md §2's model). The capability ledger lists
G-J4-d's witnesses as tests of `test_worker_seams.py::
StandingWorkerReconnects`; this module walks the same restart across the
route, the worker process and the CLI.

**THE LEGS — each asserts the property and the evidence that shows it:**

| leg | property | evidence |
|---|---|---|
| ① the standing worker | `python3 -m packages.spine.worker --interval 1`, a real process whose environment is PATH, the database, the tenant and the local authority with its CA pinned, and nothing else, beats twice; its mind is unconfigured and its anchor is not | two marks of `spine.tenants.last_beat_at`, each read on a fresh connection, the second later than the first; its output names `understanding: unconfigured` and never `anchoring unconfigured` |
| ② before the restart | report A, filed through `POST /api/reports`, is admitted, then folded and anchored by that process | A's export, signed in, answers 200 with a Merkle leaf over each of A's events, within `BACKOFF_SECONDS` + 30 s |
| ③ the restart | `docker restart` of this class's own container returns 0 | a fresh connection is answered, and the mark it reads is `down` |
| ④ after the restart | report B is filed through the route and admitted | the receipt's `disposition` |
| ⑤ the reconnect | within `BACKOFF_SECONDS` + 30 s the same process reconnects, beats, and folds and anchors B; on SIGTERM it exits 0 | the reconnect: the operator's `GET /api/console/health` shows a `last_beat_at` later than `down`, the process's `poll()` is None, and B's export answers 200 with a Merkle leaf over each of B's events; then exit 0, and its output holds the reconnect line at least once. The same read's `db_reachable` is asserted too, but it is the route's own reads reaching the database, not the worker's connection |
| ⑥ the stranger | with the worker gone, B's export bytes are GREEN in the published CLI's own process, CA and head pinned, and that chain holds A's and B's `report.received` events | `verifier/verify_libration_export.py`'s exit 0, `GREEN:` and `head pinned and reached`; the literals read from the exported events |

**WHICH SIDE OF THE LINE.** Every human act is a route crossed through
`TestClient` in this process: two reports filed, a sign-in, the operator's
health read, the exports fetched. Every machine act is the one real worker
process started by its production entry. The restart is `docker restart` of
`db_util.CONTAINER`, the container this class's own `setUpClass` built with
`start_db()`, and no other. The verdict is the CLI in its own process. The
test's own SQL is reads only, each on a fresh connection: the mark and the
head. Nothing in this process calls `worker.beat`, folds or anchors; the
only export built here is the route's own, behind `TestClient`; and the
test writes nothing by SQL beyond the migrations `start_db()` applies.
No other producer runs on this campus, so only a beat after the
restart can fold and anchor B: ⑤ needs no claim about the race in ④.

**WHAT THIS CANNOT DO.**

  * **No model.** The worker runs with no provider key in its environment and
    `main()` assembles the mind with no loopback override, so the mind
    stays unconfigured and both wires stay unconfigured. The report filed
    after the restart is therefore folded and anchored by the reconnected
    worker and verified GREEN by the CLI; no model reads it. A model
    outage under a beat is journey 4's leg ③, not this module's.
  * **The race in ④ is not decided.** Whether B is filed while the worker
    still holds its dead connection or while it sleeps in its backoff is
    not asserted.
  * **Later beats are not walked.** B is filed before the reconnect is
    observed, so ⑤ shows that the beats after the reconnect fold and
    anchor B. It does not show that later beats keep doing so.
  * **Two deaths are not walked:** a half-open socket psycopg has not
    noticed (`worker.py`'s ponytail in `beat`'s `organ()` helper), and a
    database that is down at the worker's boot (`main()` ends the process).
  * **The API is not a real process here.** The routes are crossed through
    `TestClient` in this process, and each request opens its own
    connection, so no long-lived API connection crosses the restart.
    `test_process_export.py`'s first line names that module G-J4-b and its
    subject a real loopback API and worker.
  * **This module moves no ledger row and admits nothing.** A state
    changes only by a landing whose door cites the witness (the capability
    ledger's law), and E* grows only by a dated append to the testing
    doctrine; this module cannot admit itself.
  * OpenSSL is this machine's, for the local authority and the CLI alike.

**RED-FIRST — two sabotages, each one hunk of product bytes in
`packages/spine/worker.py`, applied, the module run, the file restored.
Both were RED as a failure (`Ran 1 test`, `FAILED (failures=1)`), each at
⑤'s assertion that the operator's read shows a beat later than `down`,
after ① to ④ had passed; the module was green again once both were
restored. The code below this docstring is unchanged since it was
measured, except the logins: since FOLD-ROLE-1 (#482) the routes and the
worker sign in as the application and the fold roles, not as the owner;
the sabotages were not re-measured after that change.**

  * **S1, the cure removed:** `if conn.closed: raise
    psycopg.OperationalError(...)` deleted from `beat`'s `organ()` helper.
    The output the failure printed holds the mark's own error,
    `OperationalError: the connection is closed`, at least once, and the
    reconnect line not at all.
  * **S2, the reconnect keeps the corpse:** `conn = None` deleted from
    `run_forever`'s `WORLD` handler. The output the failure printed holds
    the reconnect line at least once.
"""
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock

import psycopg

from packages.spine import worker
from packages.spine.tests import db_util
from packages.spine.tests.app_role_fixture import (install_app_login,
                                                   install_fold_login)
from packages.spine.tests.local_tsa import _generate_local_tsa
# Modules, not classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_living_loop as loop
from packages.spine.tests import test_worker_seams as seams

REPO = Path(__file__).resolve().parents[3]
VERIFIER = REPO / "verifier" / "verify_libration_export.py"
# FOLD-ROLE-1 (#482): a connection seen closed inside an organ is raised as
# `worker._WorldFailure` (an OperationalError) and the reconnect line names
# that class, as `test_worker_seams.StandingWorkerReconnects` reads it.
RECONNECTING = "the world failed (_WorldFailure) — reconnecting"


class StandingWorkerAcrossADatabaseRestart(unittest.TestCase):
    # BORROWED, never re-typed and never inherited (a subclass would run
    # every borrowed class's tests again): the seams' retry-while-down read
    # of the mark, on a fresh connection every time, and its deadline poll;
    # the living loop's sign-in as the seed seat and its admitted report.
    _mark = seams.StandingWorkerReconnects._mark
    _moved = seams.StandingWorkerReconnects._moved
    _sign_in = loop.LivingLoop._sign_in
    _report = loop.LivingLoop._report

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)  # even if database setup fails
        db_util.start_db()
        # The application and the fold each sign in as their own role, as in
        # `test_worker_seams.StandingWorkerReconnects`; the owner DSN stays
        # for this test's own reads of the mark and the head.
        cls.app_dsn = install_app_login(cls)
        cls.fold_dsn = install_fold_login(cls)
        tsa = tempfile.TemporaryDirectory(prefix="j4-interrupted-tsa-")
        cls.addClassCleanup(tsa.cleanup)
        _generate_local_tsa(tsa.name)
        cls.tsa, cls.ca = tsa.name, os.path.join(tsa.name, "ca.crt")
        # What the routes read, seated as the living loop's campus seats it,
        # and restored when the class ends.
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": cls.app_dsn,
            "SPINE_TENANT_ID": db_util.TENANT,
            "SPINE_SESSION_SECRET": "test-session-secret"})
        env.start()
        cls.addClassCleanup(env.stop)
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)

    @staticmethod
    def _said(out):
        """The child's output so far. Copied from `test_worker_seams.py`'s
        `said()`: pread, because a seek would move the offset the child
        shares."""
        fd = out.fileno()
        return os.pread(fd, os.fstat(fd).st_size, 0).decode(errors="replace")

    def _anchored(self, card):
        """`card`'s export through the route, parsed, when it answers 200
        and a Merkle leaf covers every event of `card` in it (folded AND
        anchored); else None. Any answer but 200 or 404 fails now."""
        r = self.client.get(f"/api/console/cards/{card}/export")
        self.assertIn(r.status_code, (200, 404), r.text)
        if r.status_code != 200:
            return None
        export = r.json()
        leaves = {m["event_id"] for m in export["card_merkle"]}
        mine = {e["event_id"] for e in export["events"]
                if e["card_id"] == card}
        return export if mine and mine <= leaves else None

    def test_a_STANDING_worker_carries_a_report_filed_AFTER_its_DATABASE_RESTARTS_to_a_GREEN_export(  # noqa: E501
            self):
        bound = worker.BACKOFF_SECONDS + 30  # the seams' bound
        procs = []

        def reap():  # registered before the process exists
            for p in procs:
                if p.poll() is None:
                    p.kill()
                    p.wait()
        self.addCleanup(reap)
        out = tempfile.TemporaryFile("w+")  # a file, never a pipe that fills
        self.addCleanup(out.close)

        # ① THE STANDING WORKER: the production entry, five variables, no
        # provider key, no session secret.
        standing = subprocess.Popen(
            [sys.executable, "-m", "packages.spine.worker", "--interval", "1"],
            cwd=REPO, stdout=out, stderr=subprocess.STDOUT, text=True,
            env={"PATH": os.environ["PATH"],
                 "SPINE_DATABASE_URL": self.app_dsn,
                 "SPINE_FOLD_DATABASE_URL": self.fold_dsn,
                 "SPINE_TENANT_ID": db_util.TENANT,
                 "SPINE_LOCAL_TSA_DIR": self.tsa,
                 "SPINE_TSA_CA": self.ca})
        procs.append(standing)
        first = self._moved(None, 60)
        self.assertIsNotNone(first, "the standing worker never beat")
        self.assertIsNotNone(self._moved(first, 30),
                             "the standing worker never beat twice")
        said = self._said(out)
        self.assertIn("understanding: unconfigured", said)
        self.assertNotIn("anchoring unconfigured", said)

        # ② BEFORE THE RESTART: report A filed, then folded and anchored by
        # the standing process (no other producer runs).
        card_a = self._report(
            "The fictional Restart Hall laundry room door will not latch.")
        self._sign_in()
        deadline = time.monotonic() + bound
        while self._anchored(card_a) is None:
            self.assertLess(time.monotonic(), deadline,
                            f"report A was never folded and anchored in "
                            f"{bound} s\n{self._said(out)[-3000:]}")
            time.sleep(0.5)

        # ③ THE RESTART of this class's own container, and no other. The
        # server can refuse briefly after the restart returns, so `_mark`
        # retries until a fresh connection is answered.
        restarted = subprocess.run(["docker", "restart", db_util.CONTAINER],
                                   capture_output=True, text=True,
                                   timeout=120)
        self.assertEqual(restarted.returncode, 0, restarted.stderr)
        down = self._mark()

        # ④ AFTER THE RESTART: report B, filed through the route. Whether the
        # worker holds its dead connection or sleeps in its backoff is not
        # asserted; only a beat after the restart can fold and anchor B.
        card_b = self._report(
            "The fictional Restart Hall stairwell light has gone out.")

        # ⑤ THE RECONNECT, read through the operator's route, polled under
        # the seams' bound and never decided by a fixed sleep.
        deadline = time.monotonic() + bound
        while True:
            seen = self.client.get("/api/console/health")
            self.assertEqual(seen.status_code, 200, seen.text)
            health = seen.json()
            beat = (datetime.fromisoformat(health["last_beat_at"])
                    if health["last_beat_at"] else None)
            exported_b = self._anchored(card_b)
            if ((beat is not None and beat > down and exported_b)
                    or standing.poll() is not None
                    or time.monotonic() >= deadline):
                break
            time.sleep(0.5)
        self.assertTrue(health["db_reachable"], health)
        self.assertTrue(
            beat is not None and beat > down,
            f"its database restarted, the worker never reconnected: the "
            f"operator's read shows the last beat at {beat}, the mark read "
            f"after the restart was {down}, for {bound} s\n"
            f"{self._said(out)[-3000:]}")
        self.assertIsNone(standing.poll(),
                          "the worker died instead of reconnecting")
        self.assertIsNotNone(
            exported_b, f"report B was never folded and anchored in {bound} s")
        standing.send_signal(signal.SIGTERM)
        self.assertEqual(standing.wait(timeout=120), 0)
        out.seek(0)  # the child is gone: nothing shares the offset now
        said = out.read()
        self.assertGreaterEqual(said.count(RECONNECTING), 1, said[-3000:])

        # ⑥ THE STRANGER. The worker has exited, so nothing can move the
        # chain between this head read and the export.
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            head_seq, head_hash = c.execute(
                "SELECT head_seq, head_hash FROM spine.chain_state "
                "WHERE tenant_id = %s", (db_util.TENANT,)).fetchone()
        head = f"{head_seq}:{bytes(head_hash).hex()}"
        served = self.client.get(f"/api/console/cards/{card_b}/export")
        self.assertEqual(served.status_code, 200, served.text)
        d = tempfile.TemporaryDirectory(prefix="j4-interrupted-proof-")
        self.addCleanup(d.cleanup)
        proof = os.path.join(d.name, "proof.json")
        with open(proof, "wb") as f:
            f.write(served.content)
        skeptic = subprocess.run(
            [sys.executable, str(VERIFIER), proof, "--ca", self.ca,
             "--head", head], capture_output=True, text=True, timeout=600)
        self.assertEqual(skeptic.returncode, 0,
                         skeptic.stdout + skeptic.stderr)
        self.assertTrue(skeptic.stdout.startswith("GREEN:"), skeptic.stdout)
        self.assertIn("head pinned and reached", skeptic.stdout)
        with open(proof, encoding="utf-8") as f:
            verified = {(e["card_id"], e["literal"])
                        for e in json.load(f)["events"]}
        self.assertIn((card_a, "report.received"), verified)
        self.assertIn((card_b, "report.received"), verified)


if __name__ == "__main__":
    unittest.main()
