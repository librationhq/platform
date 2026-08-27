"""G-22 arc step 1 (founder ruling Q-14) — the DURABLE provider breaker.

`ProviderHealth` in `understand/pipeline.py` is an in-memory rolling window:
per-process, so `run_pipeline`'s `health or ProviderHealth()` hands a FRESH
breaker per call and `is_open` is structurally always-false for any reader in
another process. §5.1a(iii)'s "under an open breaker the intake surfaces
elevate the 911 line to a prominent interstitial" cannot be built on that —
a false negative THERE means a person does not call 911.

Founder ruling Q-14 (2026-08-06): breaker state lives in a DURABLE
`spine.provider_health` table, so every worker AND the member-intake surface
read the same `is_open`. `DbProviderHealth` ports the in-memory semantics
faithfully — rolling window, sample floor, `is_open` a PURE read, `admit`
spends exactly ONE half-open probe (now a transactional CAS across
processes) — over a caller-supplied connection factory (one short
transaction per op, so concurrent daemon-thread records each get their own).

This witness proves the two properties the in-memory version cannot give a
cross-process reader:
  (1) DURABILITY — outcomes recorded on one connection open the circuit for a
      SEPARATE connection's `is_open` read, and recovery closes it.
  (2) THE ONE-PROBE CAS — when the open window elapses, two CONCURRENT
      connections both calling `admit()` spend exactly ONE probe. The
      in-memory P0 (a token crossing a one-probe circuit twice) must not
      reappear as a cross-connection race.
"""
import pathlib
import sys
import threading
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.understand.health_store import DbProviderHealth  # noqa: E402
from packages.spine.understand.pipeline import BREAKER  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

PROVIDER = "test-provider"


class DurableBreaker(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()

    def _connect(self):
        return psycopg.connect(db_util.DSN, autocommit=True)

    def setUp(self):
        with self._connect() as c, c.cursor() as cur:
            cur.execute("DELETE FROM spine.provider_health WHERE provider=%s",
                        (PROVIDER,))

    def _health(self):
        # a caller-supplied connection FACTORY: each op gets its own txn, so
        # this is safe under the pipeline's concurrent daemon-thread records.
        return DbProviderHealth(self._connect, provider=PROVIDER)

    def _age_the_open_window(self):
        # elapse open_seconds WITHOUT waiting: stamp opened_at into the past.
        with self._connect() as c, c.cursor() as cur:
            cur.execute(
                "UPDATE spine.provider_health SET opened_at = "
                "now() - make_interval(secs => %s) WHERE provider = %s",
                (BREAKER["open_seconds"] + 5, PROVIDER))

    def test_an_outage_on_one_connection_opens_it_for_another(self):
        writer = self._health()
        writer.record(False)                          # 1 sample: below floor
        self.assertFalse(self._health().is_open,
                         "opened below the sample floor")
        for _ in range(BREAKER["min_samples"]):       # cross the floor, all bad
            writer.record(False)
        self.assertTrue(self._health().is_open,
                        "a SEPARATE connection cannot see the open circuit — "
                        "breaker state is not durable (Q-14's whole point)")
        for _ in range(BREAKER["window"]):            # recovery
            writer.record(True)
        self.assertFalse(self._health().is_open,
                         "recovery did not close the circuit for a reader")

    def test_exactly_one_probe_crosses_when_two_connections_race(self):
        h = self._health()
        for _ in range(BREAKER["window"]):
            h.record(False)                           # wide open
        self._age_the_open_window()
        results, ready = [], threading.Barrier(2)

        def race():
            hh = self._health()
            ready.wait()
            results.append(hh.admit())

        threads = [threading.Thread(target=race) for _ in range(2)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        spent = [probe for _allowed, probe in results if probe]
        self.assertEqual(
            len(spent), 1,
            f"a one-probe circuit spent {len(spent)} tokens across a "
            f"concurrent race (results={results}) — two probes crossed")

    def test_release_probe_returns_a_token_that_was_not_spent_on_the_wire(self):
        h = self._health()
        for _ in range(BREAKER["window"]):
            h.record(False)
        self._age_the_open_window()
        self.assertEqual(h.admit(), (True, True), "the probe did not go")
        self.assertEqual(h.admit(), (False, False),
                         "a second probe crossed a one-probe circuit")
        h.release_probe()
        self.assertEqual(h.admit(), (True, True),
                         "the released token was not re-admittable")

    def test_the_DURABLE_breaker_carries_the_LATENCY_half_too(self):
        """The same §5.1 law the in-memory breaker gained (Movement 4),
        on the durable port — slow counts as bad over the same window.
        RED-first: pre-change, all-success-but-glacial stays closed."""
        h = self._health()
        for _ in range(BREAKER["window"]):
            h.record(True, 25_000)
        self.assertTrue(self._health().is_open,
                        "a glacial-but-successful provider left the "
                        "DURABLE circuit closed — the 911 elevation and "
                        "the skip-wire relief both sleep through the "
                        "slow-burn mode")
        for _ in range(BREAKER["window"]):
            h.record(True, 2_000)
        self.assertFalse(self._health().is_open,
                         "healthy-speed recovery did not close it")

    def test_a_STRANDED_probe_SELF_HEALS_after_the_lease(self):
        """THE RECKONING'S OPERATOR HIGH. A process took the probe and DIED
        (deploy/OOM/SIGKILL), or threw between `_await_round` and the
        re-await, without ever calling `record`/`release_probe`: `probing`
        stranded true. Before the lease, every later `admit` returned
        (False,False) FOREVER — Understand dark fleet-wide, the 911 line
        stuck elevated, releasable only by an undocumented manual UPDATE.
        The lease self-heals it: an `admit` past `probe_lease_seconds`
        re-takes the dead holder's token. RED-first: without the lease the
        final admit is (False,False)."""
        h = self._health()
        for _ in range(BREAKER["window"]):
            h.record(False)                           # wide open
        self._age_the_open_window()
        self.assertEqual(h.admit(), (True, True), "the first probe did not go")
        # STRAND it — the holder died without reporting; `probing` stays true.
        # Age its `updated_at` past the lease, as a dead holder's would be.
        with self._connect() as c, c.cursor() as cur:
            cur.execute(
                "UPDATE spine.provider_health SET updated_at = "
                "now() - make_interval(secs => %s) WHERE provider = %s",
                (BREAKER["probe_lease_seconds"] + 5, PROVIDER))
        self.assertEqual(
            h.admit(), (True, True),
            "a stranded probe past its lease was not re-taken — the durable "
            "latch still forms and Understand stays dark until manual SQL")


if __name__ == "__main__":
    unittest.main()
