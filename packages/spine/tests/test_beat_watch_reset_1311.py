"""Tests for #1311: beat_watch NULL-reset grace -> stop reason and page.

Zero-database unit and SQLite-journal integration tests proving:
  - After a beat was recorded (`ever_recorded=True`), resetting `last_beat_at`
    to NULL stays `completion_mark_absent_after_rebaseline` (no page) while
    elapsed time is strictly below `startup_grace_seconds`, and transitions to
    the stop reason `no_completion_observed_after_rebaseline` (in
    `STOPPED_REASONS`) once grace ends, paging exactly once.
  - Grace state persists in the local SQLite observer journal (`SCHEMA = 1`)
    across observer restarts so restarting mid-grace never resets grace.
  - Healthy recovery during grace clears the NULL-reset clock with 0 pages;
    recovery after paging closes the episode and allows a subsequent NULL
    reset to page cleanly again.
  - Never-recorded startup grace, disabled/observation_only/pre-expectation
    guards, clock skew / negative elapsed / exact boundaries, open-episode
    `_stop_subject`, and legacy SQLite journal compatibility all hold.

Fictional data only.
"""
from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock, patch
from uuid import UUID, uuid5

from packages.spine import page_delivery, paging
from packages.spine.operations import beat_watch as bw
from packages.spine.operations.alert_port import FictionalLocalPort, Outcome

FICTIONAL_TENANT = "00000000-0000-4000-8000-000000001311"
DSN = "hostaddr=127.0.0.1 dbname=fictional"
BASE_EPOCH = 1767225600  # 2026-01-01T00:00:00+00:00


def _stamp(offset: float) -> str:
    return datetime.fromtimestamp(BASE_EPOCH + offset, timezone.utc).isoformat()


def _sample(
    mono: float,
    db: float | None,
    mark: float | None,
    *,
    outcome: str = "read",
    probe_duration: float = 0.01,
) -> dict:
    return dict(
        outcome=outcome,
        observed_tenant_id=FICTIONAL_TENANT if outcome == "read" else None,
        mark=None if mark is None else _stamp(mark),
        db_time=None if db is None else _stamp(db),
        mono_start=mono,
        mono_end=mono + probe_duration,
        wall_started_at=_stamp(db if db is not None else mono),
    )


def _config(
    folder: str,
    *,
    enabled: bool = True,
    mode: str = "fictional_local",
    expected_since: str = "2026-01-01T00:00:00+00:00",
    configured_generation: str = "fictional-gen-1311",
    poll_seconds: float = 0.15,
    stale_seconds: float = 2.5,
    corroboration_seconds: float = 0.4,
    startup_grace_seconds: float = 3.0,
    clock_tolerance_seconds: float = 0.3,
) -> bw.Config:
    return bw.Config(
        observer_id="fictional-observer-1311",
        tenant_id=FICTIONAL_TENANT,
        configured_generation=configured_generation,
        enabled=enabled,
        expected_since=expected_since,
        mode=mode,
        state_dir=folder,
        receiver_id="fictional-receiver-1311" if mode == "fictional_local" else None,
        socket_path=str(Path(folder) / "r.sock") if mode == "fictional_local" else None,
        policy=bw.Policy(
            policy_id="fictional-1311-v1",
            poll_seconds=poll_seconds,
            stale_seconds=stale_seconds,
            corroboration_seconds=corroboration_seconds,
            startup_grace_seconds=startup_grace_seconds,
            clock_tolerance_seconds=clock_tolerance_seconds,
            connect_timeout_seconds=1,
            statement_timeout_seconds=1.0,
            io_timeout_seconds=0.4,
            retry_seconds=0.2,
            max_attempts=4,
            alert_unavailable=True,
        ),
    )


class _FakePagingStore:
    """In-memory witness of `paging.page_stopped_beat`'s unique-per-subject_id contract."""

    def __init__(self):
        self.calls: list[dict] = []
        self.pages_by_subject: dict[str, dict] = {}

    def page_stopped_beat(self, conn, *, tenant_id: str, episode_id: str, reason: str, opened_at: str) -> dict:
        call = dict(tenant_id=tenant_id, episode_id=episode_id, reason=reason, opened_at=opened_at)
        self.calls.append(call)
        if episode_id in self.pages_by_subject:
            return {"stopped_beat_pages": 0}
        self.pages_by_subject[episode_id] = call
        return {"stopped_beat_pages": 1}


def _mock_write_conn(tenant_id: str = FICTIONAL_TENANT) -> MagicMock:
    conn = MagicMock()
    conn.__enter__.return_value = conn
    cur = conn.cursor.return_value.__enter__.return_value
    cur.fetchone.return_value = (tenant_id,)
    return conn


def _run_samples(config: bw.Config, samples: list[dict], store: _FakePagingStore) -> dict:
    conn = _mock_write_conn(config.tenant_id)
    with (
        patch.object(bw, "probe", side_effect=samples),
        patch.object(bw.time, "sleep"),
        patch.object(FictionalLocalPort, "submit", return_value=Outcome("refused", "temporary_refusal")),
        patch.object(bw, "write_connection", return_value=conn),
        patch.object(bw, "assert_session_tenant"),
        patch.object(paging, "page_stopped_beat", side_effect=store.page_stopped_beat),
        patch.object(page_delivery, "beat", return_value={"sent": 0, "accepted": 0}),
    ):
        bw.run(config, samples=len(samples), dsn=DSN)
    journal = bw.Journal(config, readonly=True)
    try:
        return journal.export()
    finally:
        journal.close()


class BeatWatchReset1311Tests(unittest.TestCase):
    def test_evaluate_null_after_recorded_beat_emits_stop_reason_after_grace(self):
        cfg = _config("/tmp/bw1311-eval", stale_seconds=10.0, corroboration_seconds=2.0, startup_grace_seconds=10.0)
        # 1) Normal recorded beat -> ever_recorded=True.
        dec, timing = bw.evaluate(cfg, _sample(0.0, 100.0, 99.0), {})
        self.assertTrue(timing["ever_recorded"])
        self.assertIsNone(dec["reason"])

        # 2) Mid-run reset to NULL -> rebaseline transition, no stop reason yet.
        dec, timing = bw.evaluate(cfg, _sample(1.0, 101.0, None), timing)
        self.assertTrue(dec["rebaseline"])
        self.assertEqual(dec["condition"], "source_regressed_rebaseline")
        self.assertIsNone(dec["reason"])

        # 3) Still NULL inside grace (9.5s < 10.0s) -> condition stays absent_after_rebaseline, reason None.
        dec, timing = bw.evaluate(cfg, _sample(10.5, 110.5, None), timing)
        self.assertEqual(dec["condition"], "completion_mark_absent_after_rebaseline")
        self.assertIsNone(dec["reason"])
        self.assertNotEqual(dec["reason"], "no_first_completion_observed")

        # 4) Still NULL at exact grace boundary (10.0s == 10.0s) -> stop reason in STOPPED_REASONS.
        dec, timing = bw.evaluate(cfg, _sample(11.0, 111.0, None), timing)
        self.assertEqual(dec["reason"], "no_completion_observed_after_rebaseline")
        self.assertEqual(dec["condition"], "no_completion_observed_after_rebaseline")
        self.assertIn(dec["reason"], bw.STOPPED_REASONS)
        self.assertNotEqual(dec["reason"], "no_first_completion_observed")

    def test_full_sqlite_observer_test_O1_timeline_pages_exactly_once(self):
        """Mirrors test_O1_a_worker_that_stays_stopped_after_its_mark_is_reset_is_paged:
        init -> 3 samples with beat -> reset to NULL -> watcher polls across grace ->
        in-grace observations show completion_mark_absent_after_rebaseline (0 pages) ->
        past grace opens one episode and pages EXACTLY ONCE with no duplicate pages."""
        with tempfile.TemporaryDirectory(prefix="bw1311-o1-", dir="/tmp") as td:
            cfg = _config(td, stale_seconds=2.5, startup_grace_seconds=3.0)
            bw.initialize(cfg)
            store = _FakePagingStore()

            # Run 1: 3 samples observing a non-NULL beat.
            run1_samples = [
                _sample(0.0, 100.0, 99.8),
                _sample(0.15, 100.15, 99.8),
                _sample(0.30, 100.30, 99.8),
            ]
            art1 = _run_samples(cfg, run1_samples, store)
            self.assertTrue(art1["observations"][-1]["timing"]["ever_recorded"])
            self.assertEqual(art1["episodes"], [])
            self.assertEqual(len(store.pages_by_subject), 0)

            # Reset last_beat_at = NULL; Run 2 polls at 0.5s steps across the 3.0s grace (0..5.5s).
            run2_samples = [_sample(i * 0.5, 105.0 + i * 0.5, None) for i in range(12)]
            art2 = _run_samples(cfg, run2_samples, store)

            run2_id = art2["runs"][-1]["run_id"]
            run2_obs = [o for o in art2["observations"] if o["run_id"] == run2_id]
            in_grace = [o for o in run2_obs if o["decision"]["condition"] == "completion_mark_absent_after_rebaseline"]
            post_grace = [o for o in run2_obs if o["decision"]["reason"] == "no_completion_observed_after_rebaseline"]

            # Samples at offsets 0.0, 0.5, 1.0, 1.5, 2.0, 2.5 are strictly within 3.0s grace (6 observations).
            self.assertEqual(len(in_grace), 6)
            self.assertTrue(all(o["decision"]["reason"] is None for o in in_grace))
            # Samples at offsets 3.0, 3.5, 4.0, 4.5, 5.0, 5.5 are at/past 3.0s grace (6 observations).
            self.assertEqual(len(post_grace), 6)

            self.assertEqual(len(art2["episodes"]), 1)
            ep = art2["episodes"][0]
            self.assertEqual(ep["reason"], "no_completion_observed_after_rebaseline")
            self.assertIsNone(ep["opening_mark"])
            self.assertEqual(len(store.pages_by_subject), 1)
            self.assertIn(ep["episode_id"], store.pages_by_subject)
            self.assertEqual(store.pages_by_subject[ep["episode_id"]]["reason"],
                             "no_completion_observed_after_rebaseline")
            # First post-grace alarm writes the page; remaining 5 see `exists` (no duplicate pages).
            self.assertEqual([a["page"] for a in art2["alarms"]], ["written"] + ["exists"] * 5)
            self.assertEqual(art2["schema_version"], bw.SCHEMA)

    def test_observer_restart_mid_grace_does_not_reset_grace_clock(self):
        # Part A: consistent DB clock across restarts.
        with tempfile.TemporaryDirectory(prefix="bw1311-restart-db-", dir="/tmp") as td:
            cfg = _config(td, stale_seconds=2.5, startup_grace_seconds=3.0)
            bw.initialize(cfg)
            store = _FakePagingStore()

            # Run 1: sees beat, then sees NULL for 1.0s (still within 3.0s grace), then exits.
            _run_samples(cfg, [
                _sample(0.0, 100.0, 99.5),
                _sample(1.0, 101.0, None),
                _sample(2.0, 102.0, None),
            ], store)
            self.assertEqual(len(store.pages_by_subject), 0)

            # Run 2 restarts 2.5s later (at db=104.5, already 3.5s after first NULL at db=101.0).
            # Sample 1 reacquires (previous=None -> no page yet); Sample 2 confirms -> pages immediately!
            art2 = _run_samples(cfg, [
                _sample(0.0, 104.5, None),
                _sample(0.2, 104.7, None),
            ], store)
            run2_obs = [o for o in art2["observations"] if o["run_id"] == art2["runs"][-1]["run_id"]]
            self.assertIsNone(run2_obs[0]["decision"]["reason"])
            self.assertEqual(run2_obs[0]["decision"]["condition"], "completion_mark_absent_after_rebaseline")
            self.assertEqual(run2_obs[1]["decision"]["reason"], "no_completion_observed_after_rebaseline")
            self.assertEqual(len(store.pages_by_subject), 1)

        # Part B: backward/skewed DB clock across restarts -> persisted monotonic coverage still expires!
        with tempfile.TemporaryDirectory(prefix="bw1311-restart-mono-", dir="/tmp") as td:
            cfg = _config(td, stale_seconds=2.5, startup_grace_seconds=3.0)
            bw.initialize(cfg)
            store = _FakePagingStore()

            # Run 1: beat at db=100, NULL at db=101, then backward DB clock (db=50) over 1.8s monotonic.
            art1 = _run_samples(cfg, [
                _sample(0.0, 100.0, 99.5, probe_duration=0.0),
                _sample(1.0, 101.0, None, probe_duration=0.0),
                _sample(2.8, 50.0, None, probe_duration=0.0),
            ], store)
            self.assertEqual(len(store.pages_by_subject), 0)
            self.assertAlmostEqual(
                art1["observations"][-1]["timing"]["rebaseline_null_observed_seconds"], 1.8, places=6
            )

            # Run 2: DB clock still backward (db=40 -> 39), 1.4s more monotonic -> total 3.2s >= 3.0s -> pages!
            art2 = _run_samples(cfg, [
                _sample(500.0, 40.0, None, probe_duration=0.0),
                _sample(501.4, 39.0, None, probe_duration=0.0),
            ], store)
            self.assertEqual(len(store.pages_by_subject), 1)
            self.assertEqual(art2["episodes"][0]["reason"], "no_completion_observed_after_rebaseline")

    def test_healthy_worker_recovery_during_grace_pages_nobody_and_clears_clock(self):
        with tempfile.TemporaryDirectory(prefix="bw1311-healthy-", dir="/tmp") as td:
            cfg = _config(td, stale_seconds=2.5, startup_grace_seconds=3.0)
            bw.initialize(cfg)
            store = _FakePagingStore()

            # Beat -> NULL for 2.0s (< 3.0s grace) -> worker beats fresh at db=103.5!
            art1 = _run_samples(cfg, [
                _sample(0.0, 100.0, 99.8),
                _sample(1.0, 101.0, None),
                _sample(2.0, 102.0, None),
                _sample(3.0, 103.0, None),
                _sample(3.5, 103.5, 103.4),
                _sample(4.0, 104.0, 103.9),
            ], store)
            self.assertEqual(art1["episodes"], [])
            self.assertEqual(len(store.pages_by_subject), 0)
            last_timing = art1["observations"][-1]["timing"]
            self.assertIsNone(last_timing["rebaseline_null_since"])
            self.assertEqual(last_timing["rebaseline_null_observed_seconds"], 0.0)
            self.assertFalse(last_timing["rebaseline_null_anchored"])

            # A second brief NULL reset later gets a fresh 3.0s grace window (2.0s still pages nobody).
            art2 = _run_samples(cfg, [
                _sample(0.0, 200.0, None),
                _sample(1.0, 201.0, None),
                _sample(2.0, 202.0, None),
            ], store)
            self.assertEqual(art2["episodes"], [])
            self.assertEqual(len(store.pages_by_subject), 0)

    def test_recovery_after_paged_null_reset_and_second_null_reset_pages_again(self):
        with tempfile.TemporaryDirectory(prefix="bw1311-recover-2nd-", dir="/tmp") as td:
            cfg = _config(td, stale_seconds=2.5, startup_grace_seconds=3.0)
            bw.initialize(cfg)
            store = _FakePagingStore()

            # 1) Beat -> NULL reset -> stays NULL past 3.0s grace -> Episode 1 + Page 1.
            art1 = _run_samples(cfg, [
                _sample(0.0, 100.0, 99.8),
                _sample(1.0, 101.0, None),
                _sample(2.5, 102.5, None),
                _sample(4.2, 104.2, None),
            ], store)
            self.assertEqual(len(art1["episodes"]), 1)
            ep1_id = art1["episodes"][0]["episode_id"]
            self.assertEqual(art1["episodes"][0]["state"], "open")
            self.assertEqual(list(store.pages_by_subject.keys()), [ep1_id])

            # 2) Worker resumes beating fresh -> Episode 1 recovers and NULL-reset clock clears.
            art2 = _run_samples(cfg, [
                _sample(0.0, 110.0, 109.9),
                _sample(0.5, 110.5, 110.4),
            ], store)
            self.assertEqual(art2["episodes"][0]["state"], "completion_resumed")
            self.assertIsNone(art2["observations"][-1]["timing"]["rebaseline_null_since"])
            self.assertEqual(art2["observations"][-1]["timing"]["rebaseline_null_observed_seconds"], 0.0)
            self.assertEqual(len(store.pages_by_subject), 1)

            # 3) Second NULL reset -> stays within grace (0 new pages) -> past grace -> Episode 2 + Page 2!
            art3 = _run_samples(cfg, [
                _sample(0.0, 120.0, None),
                _sample(1.5, 121.5, None),
            ], store)
            self.assertEqual(len(art3["episodes"]), 1)
            self.assertEqual(len(store.pages_by_subject), 1)

            art4 = _run_samples(cfg, [
                _sample(0.0, 123.5, None),
                _sample(0.5, 124.0, None),
            ], store)
            self.assertEqual(len(art4["episodes"]), 2)
            ep2_id = art4["episodes"][1]["episode_id"]
            self.assertNotEqual(ep1_id, ep2_id)
            self.assertEqual(art4["episodes"][1]["reason"], "no_completion_observed_after_rebaseline")
            self.assertEqual(set(store.pages_by_subject.keys()), {ep1_id, ep2_id})

    def test_never_recorded_tenant_preserves_existing_startup_grace_behavior(self):
        cfg = _config("/tmp/bw1311-never", expected_since=_stamp(500.0), stale_seconds=10.0,
                      corroboration_seconds=2.0, startup_grace_seconds=10.0)
        # Before expected_since: expectation_not_started, no reason.
        _, timing = bw.evaluate(cfg, _sample(0.0, 100.0, None), {})
        dec, timing = bw.evaluate(cfg, _sample(20.0, 120.0, None), timing)
        self.assertFalse(timing["ever_recorded"])
        self.assertEqual(dec["condition"], "never_recorded")
        self.assertEqual(dec["startup_timing"], "expectation_not_started")
        self.assertIsNone(dec["reason"])
        self.assertIsNone(timing["rebaseline_null_since"])
        self.assertEqual(timing["rebaseline_null_observed_seconds"], 0.0)

        # Past expected_since + startup_grace_seconds -> no_first_completion_observed (NOT rebaseline reason).
        _, timing = bw.evaluate(cfg, _sample(401.0, 501.0, None), timing)
        dec, timing = bw.evaluate(cfg, _sample(410.0, 510.0, None), timing)
        self.assertEqual(dec["reason"], "no_first_completion_observed")
        self.assertEqual(dec["startup_timing"], "source_clock_anchor")
        self.assertIsNone(timing["rebaseline_null_since"])

    def test_clock_skew_negative_elapsed_exact_boundary_and_transient_glitch_edge_cases(self):
        cfg = _config("/tmp/bw1311-edge", stale_seconds=10.0, corroboration_seconds=2.0, startup_grace_seconds=10.0)

        # 1) Exact boundary: 9.99s stays absent_after_rebaseline, 10.0s fires (Route 1 source clock).
        _, t0 = bw.evaluate(cfg, _sample(0.0, 100.0, 99.0, probe_duration=0.0), {})
        _, t1 = bw.evaluate(cfg, _sample(1.0, 101.0, None, probe_duration=0.0), t0)
        d_below, _ = bw.evaluate(cfg, _sample(10.99, 110.99, None, probe_duration=0.0), t1)
        self.assertIsNone(d_below["reason"])
        self.assertEqual(d_below["condition"], "completion_mark_absent_after_rebaseline")
        d_exact, _ = bw.evaluate(cfg, _sample(11.0, 111.0, None, probe_duration=0.0), t1)
        self.assertEqual(d_exact["reason"], "no_completion_observed_after_rebaseline")

        # 2) Exact boundary on Route 2 (inconsistent / backward DB clock -> negative source elapsed, monotonic fires).
        d_skew_below, t_skew = bw.evaluate(cfg, _sample(10.99, 50.0, None, probe_duration=0.0), t1)
        self.assertFalse(d_skew_below["clock_consistent"])
        self.assertIsNone(d_skew_below["reason"])
        self.assertEqual(d_skew_below["condition"], "completion_mark_absent_after_rebaseline")
        d_skew_exact, _ = bw.evaluate(cfg, _sample(11.0, 49.0, None, probe_duration=0.0), t1)
        self.assertEqual(d_skew_exact["reason"], "no_completion_observed_after_rebaseline")

        # 3) Negative monotonic delta is clamped to 0.0 (never reduces observed seconds).
        _, t_neg = bw.evaluate(cfg, _sample(5.0, 105.0, None, probe_duration=0.0), t1)
        before_obs = t_neg["rebaseline_null_observed_seconds"]
        self.assertAlmostEqual(before_obs, 4.0, places=6)
        _, t_neg2 = bw.evaluate(cfg, _sample(2.0, 102.0, None, probe_duration=0.0), t_neg)
        self.assertEqual(t_neg2["rebaseline_null_observed_seconds"], before_obs)

        # 4) Zero startup_grace_seconds still requires a corroborating read (previous is not None).
        zero_cfg = replace(cfg, policy=replace(cfg.policy, startup_grace_seconds=0.0))
        _, z_run2 = bw.evaluate(zero_cfg, _sample(0.0, 200.0, None), {"ever_recorded": True})
        self.assertTrue(z_run2["ever_recorded"])
        d_z1, z_t1 = bw.evaluate(zero_cfg, _sample(0.0, 200.0, None), {"ever_recorded": True})
        self.assertIsNone(d_z1["reason"])
        self.assertEqual(d_z1["condition"], "completion_mark_absent_after_rebaseline")
        d_z2, _ = bw.evaluate(zero_cfg, _sample(0.2, 200.2, None), z_t1)
        self.assertEqual(d_z2["reason"], "no_completion_observed_after_rebaseline")

        # 5) Transient backward clock glitch on uncorroborated Sample 1 does NOT cause early false fire on Sample 3.
        _, g1 = bw.evaluate(cfg, _sample(0.0, 10.0, None, probe_duration=0.0), {"ever_recorded": True})
        d_g2, g2 = bw.evaluate(cfg, _sample(1.0, 200.0, None, probe_duration=0.0), g1)
        self.assertFalse(d_g2["clock_consistent"])
        self.assertIsNone(d_g2["reason"])
        d_g3, g3 = bw.evaluate(cfg, _sample(2.0, 201.0, None, probe_duration=0.0), g2)
        self.assertTrue(d_g3["clock_consistent"])
        self.assertIsNone(d_g3["reason"])
        self.assertEqual(d_g3["condition"], "completion_mark_absent_after_rebaseline")
        # Still expires on schedule via monotonic/healed clock!
        d_g4, _ = bw.evaluate(cfg, _sample(10.0, 209.0, None, probe_duration=0.0), g3)
        self.assertEqual(d_g4["reason"], "no_completion_observed_after_rebaseline")

        # 6) Transient future clock glitch on uncorroborated Sample 1 heals on Sample 2.
        _, f1 = bw.evaluate(cfg, _sample(0.0, 5000.0, None, probe_duration=0.0), {"ever_recorded": True})
        _, f2 = bw.evaluate(cfg, _sample(1.0, 200.0, None, probe_duration=0.0), f1)
        self.assertEqual(f2["rebaseline_null_since"], _stamp(200.0))
        d_f3, f3 = bw.evaluate(cfg, _sample(2.0, 201.0, None, probe_duration=0.0), f2)
        self.assertIsNone(d_f3["reason"])
        # Restart 20s later: healed anchor (200.0) fires immediately on confirming sample!
        carried = {
            "ever_recorded": True,
            "rebaseline_null_since": f3["rebaseline_null_since"],
            "rebaseline_null_observed_seconds": f3["rebaseline_null_observed_seconds"],
            "rebaseline_null_anchored": f3["rebaseline_null_anchored"],
        }
        _, f4 = bw.evaluate(cfg, _sample(0.0, 220.0, None, probe_duration=0.0), carried)
        d_f5, _ = bw.evaluate(cfg, _sample(1.0, 221.0, None, probe_duration=0.0), f4)
        self.assertEqual(d_f5["reason"], "no_completion_observed_after_rebaseline")

        # 7) Disabled, observation_only, and pre-expectation never fire or spend pre-expectation grace.
        for inactive_cfg in (
            replace(cfg, enabled=False),
            _config("/tmp/bw1311-obs", mode="observation_only", stale_seconds=10.0,
                    corroboration_seconds=2.0, startup_grace_seconds=10.0),
            replace(cfg, expected_since=_stamp(500.0)),
        ):
            _, it = bw.evaluate(inactive_cfg, _sample(0.0, 100.0, 99.0), {})
            _, it = bw.evaluate(inactive_cfg, _sample(1.0, 101.0, None), it)
            d_in, it = bw.evaluate(inactive_cfg, _sample(25.0, 125.0, None), it)
            self.assertIsNone(d_in["reason"])
            self.assertEqual(it["rebaseline_null_observed_seconds"], 0.0)

        # Straddling expected_since excludes pre-expectation time from both anchor and observed coverage.
        future_cfg = replace(cfg, expected_since=_stamp(500.0))
        _, st = bw.evaluate(future_cfg, _sample(0.0, 100.0, 99.0, probe_duration=0.0), {})
        _, st = bw.evaluate(future_cfg, _sample(1.0, 101.0, None, probe_duration=0.0), st)
        d_straddle, st = bw.evaluate(future_cfg, _sample(401.0, 501.0, None, probe_duration=0.0), st)
        self.assertIsNone(d_straddle["reason"])
        self.assertEqual(st["rebaseline_null_observed_seconds"], 0.0)
        d_post, _ = bw.evaluate(future_cfg, _sample(410.0, 510.0, None, probe_duration=0.0), st)
        self.assertEqual(d_post["reason"], "no_completion_observed_after_rebaseline")

        # 8) Unreadable gap preserves anchor & observed seconds without counting the gap.
        _, ut = bw.evaluate(cfg, _sample(0.0, 100.0, 99.0, probe_duration=0.0), {})
        _, ut = bw.evaluate(cfg, _sample(1.0, 101.0, None, probe_duration=0.0), ut)
        _, ut = bw.evaluate(cfg, _sample(3.0, 103.0, None, probe_duration=0.0), ut)
        _, ut = bw.evaluate(cfg, _sample(8.0, None, None, outcome="source_unreadable", probe_duration=0.0), ut)
        self.assertEqual(ut["rebaseline_null_since"], _stamp(101.0))
        self.assertAlmostEqual(ut["rebaseline_null_observed_seconds"], 2.0, places=6)
        # First read after outage reacquires (previous is None -> no reason yet).
        d_u1, ut = bw.evaluate(cfg, _sample(12.0, 112.0, None, probe_duration=0.0), ut)
        self.assertIsNone(d_u1["reason"])
        self.assertAlmostEqual(ut["rebaseline_null_observed_seconds"], 2.0, places=6)
        # Second confirming read sees 113 - 101 = 12 >= 10 -> fires!
        d_u2, _ = bw.evaluate(cfg, _sample(13.0, 113.0, None, probe_duration=0.0), ut)
        self.assertEqual(d_u2["reason"], "no_completion_observed_after_rebaseline")

    def test_open_outage_and_suspended_episode_stop_subject_handling_on_null_reset(self):
        # Part A: Open outage episode -> DB returns with NULL -> in-grace does NOT page -> post-grace pages once.
        with tempfile.TemporaryDirectory(prefix="bw1311-outage-", dir="/tmp") as td:
            cfg = _config(td, stale_seconds=2.5, startup_grace_seconds=3.0)
            bw.initialize(cfg)
            store = _FakePagingStore()

            art1 = _run_samples(cfg, [
                _sample(0.0, 100.0, 99.8),
                _sample(1.0, None, None, outcome="source_unreadable"),
            ], store)
            self.assertEqual(len(art1["episodes"]), 1)
            outage_id = art1["episodes"][0]["episode_id"]
            self.assertEqual(art1["episodes"][0]["reason"], "source_observation_unavailable")
            self.assertEqual(len(store.pages_by_subject), 0)

            # DB returns with NULL inside grace (0..2s) -> still 0 pages!
            art2 = _run_samples(cfg, [
                _sample(0.0, 105.0, None),
                _sample(1.0, 106.0, None),
                _sample(2.0, 107.0, None),
            ], store)
            self.assertEqual(len(store.pages_by_subject), 0)
            self.assertEqual(art2["episodes"][0]["reason_history"][-1], "completion_mark_absent_after_rebaseline")

            # Past 3.0s grace (db=108.5, 109.0) -> pages ONCE under outage_id with stop's own db_time!
            art3 = _run_samples(cfg, [
                _sample(0.0, 108.5, None),
                _sample(0.5, 109.0, None),
                _sample(1.0, 109.5, None),
            ], store)
            self.assertEqual(list(store.pages_by_subject.keys()), [outage_id])
            self.assertEqual(store.pages_by_subject[outage_id]["opened_at"], _stamp(109.0))
            self.assertEqual(store.pages_by_subject[outage_id]["reason"],
                             "no_completion_observed_after_rebaseline")

        # Part B: Suspended non-NULL stop episode across config change -> subsequent NULL reset pages under distinct uuid5.
        with tempfile.TemporaryDirectory(prefix="bw1311-suspend-", dir="/tmp") as td:
            cfg1 = _config(td, stale_seconds=2.5, startup_grace_seconds=3.0, configured_generation="gen-1")
            bw.initialize(cfg1)
            store = _FakePagingStore()

            # Stop 1 on non-NULL mark.
            art1 = _run_samples(cfg1, [
                _sample(0.0, 100.0, 99.0),
                _sample(3.0, 103.0, 99.0),
            ], store)
            ep1_id = art1["episodes"][0]["episode_id"]
            self.assertEqual(list(store.pages_by_subject.keys()), [ep1_id])

            # Config change suspends Episode 1; worker beats once, then resets to NULL past grace.
            cfg2 = _config(td, stale_seconds=2.5, startup_grace_seconds=3.0, configured_generation="gen-2")
            art2 = _run_samples(cfg2, [
                _sample(0.0, 110.0, 109.9),
                _sample(1.0, 111.0, None),
                _sample(2.0, 112.0, None),
                _sample(4.5, 114.5, None),
                _sample(5.0, 115.0, None),
            ], store)
            last_nonnull_seq = max(
                o["sequence"] for o in art2["observations"]
                if o["sample"]["outcome"] == "read" and o["sample"]["mark"] is not None
            )
            expected_null_subject = str(uuid5(UUID(ep1_id), f"None:{last_nonnull_seq}"))
            self.assertEqual(set(store.pages_by_subject.keys()), {ep1_id, expected_null_subject})
            self.assertEqual(store.pages_by_subject[expected_null_subject]["opened_at"], _stamp(114.5))

    def test_legacy_sqlite_journal_without_rebaseline_keys_upgrades_cleanly(self):
        """An already-initialized SCHEMA=1 SQLite journal whose last observation
        predates the rebaseline_null_* timing keys runs without migration and
        pages once after grace elapses."""
        with tempfile.TemporaryDirectory(prefix="bw1311-legacy-", dir="/tmp") as td:
            cfg = _config(td, stale_seconds=2.5, startup_grace_seconds=3.0)
            bw.initialize(cfg)
            legacy_obs = dict(
                run_id="00000000-0000-4000-8000-000013110001",
                config_fingerprint=cfg.fingerprint,
                source_epoch=cfg.source_epoch,
                sample=_sample(0.0, 100.0, 99.8),
                decision=dict(
                    condition="reacquiring", progress=False, recover=False, reason=None,
                    clock_consistent=False, unchanged_seconds=0.0, source_age_seconds=0.2,
                    startup_timing="not_applicable", rebaseline=False,
                ),
                timing=dict(
                    previous=None, unchanged_since=0.01, null_observed_seconds=0.0, ever_recorded=True,
                ),
            )
            journal = bw.Journal(cfg)
            try:
                journal.append([("observation", legacy_obs)])
            finally:
                journal.close()

            store = _FakePagingStore()
            art = _run_samples(cfg, [
                _sample(0.0, 105.0, None),
                _sample(1.5, 106.5, None),
                _sample(3.5, 108.5, None),
                _sample(4.0, 109.0, None),
            ], store)
            self.assertEqual(len(art["episodes"]), 1)
            self.assertEqual(art["episodes"][0]["reason"], "no_completion_observed_after_rebaseline")
            self.assertEqual(len(store.pages_by_subject), 1)

    def test_B1a_uncorroborated_backward_glitch_across_restart_or_outage_does_not_false_page(self):
        """B1a: an uncorroborated backward DB clock glitch (db=10.0) followed by
        an unreadable probe or observer restart must NOT be promoted to anchored
        and must NOT cause a false immediate page during the 10.0s grace window."""
        cfg = _config("/tmp/bw1311-b1a", stale_seconds=10.0, corroboration_seconds=2.0, startup_grace_seconds=10.0)

        # Path 1: mid-run regressed backward glitch -> unreadable probe -> normal reads (1.2s elapsed < 10.0s).
        _, t = bw.evaluate(cfg, _sample(0.0, 100.0, 99.0, probe_duration=0.0), {})
        _, t = bw.evaluate(cfg, _sample(1.0, 10.0, None, probe_duration=0.0), t)
        self.assertFalse(t["rebaseline_null_anchored"])
        _, t = bw.evaluate(cfg, _sample(1.5, None, None, outcome="source_unreadable", probe_duration=0.0), t)
        d1, t = bw.evaluate(cfg, _sample(2.0, 102.0, None, probe_duration=0.0), t)
        self.assertIsNone(d1["reason"])
        self.assertEqual(t["rebaseline_null_since"], _stamp(102.0))
        d2, t = bw.evaluate(cfg, _sample(2.2, 102.2, None, probe_duration=0.0), t)
        self.assertIsNone(d2["reason"])
        self.assertEqual(d2["condition"], "completion_mark_absent_after_rebaseline")
        self.assertTrue(t["rebaseline_null_anchored"])
        # Still fires cleanly once the full 10.0s grace elapses from the healed 102.0 anchor.
        d3, _ = bw.evaluate(cfg, _sample(12.0, 112.0, None, probe_duration=0.0), t)
        self.assertEqual(d3["reason"], "no_completion_observed_after_rebaseline")

        # Path 2: across-run first-NULL backward glitch -> restart (SQLite) -> normal reads -> 0 early pages.
        with tempfile.TemporaryDirectory(prefix="bw1311-b1a-sql-", dir="/tmp") as td:
            scfg = _config(td, stale_seconds=10.0, corroboration_seconds=2.0, startup_grace_seconds=10.0)
            bw.initialize(scfg)
            store = _FakePagingStore()
            _run_samples(scfg, [_sample(0.0, 100.0, 99.0, probe_duration=0.0)], store)
            # Run 2: single glitched NULL sample (db=10.0), then observer exits/restarts.
            _run_samples(scfg, [_sample(0.0, 10.0, None, probe_duration=0.0)], store)
            # Run 3: normal DB clock (102.0 -> 102.2), only 0.2s in Run 3 -> MUST NOT false-page!
            art3 = _run_samples(scfg, [
                _sample(0.0, 102.0, None, probe_duration=0.0),
                _sample(0.2, 102.2, None, probe_duration=0.0),
            ], store)
            self.assertEqual(art3["episodes"], [])
            self.assertEqual(len(store.pages_by_subject), 0)

    def test_B1b_uncorroborated_forward_glitch_across_restart_or_outage_heals_and_pages_on_schedule(self):
        """B1b: an uncorroborated forward DB clock glitch (db=5000.0) followed by
        an unreadable probe or observer restart must heal to the normal DB clock
        rather than locking anchored=True on 5000.0 and silencing paging for 81m."""
        cfg = _config("/tmp/bw1311-b1b", stale_seconds=10.0, corroboration_seconds=2.0, startup_grace_seconds=10.0)

        # Path 1: mid-run regressed forward glitch -> unreadable probe -> normal reads -> pages at 112.0.
        _, t = bw.evaluate(cfg, _sample(0.0, 100.0, 99.0, probe_duration=0.0), {})
        _, t = bw.evaluate(cfg, _sample(1.0, 5000.0, None, probe_duration=0.0), t)
        self.assertFalse(t["rebaseline_null_anchored"])
        _, t = bw.evaluate(cfg, _sample(1.5, None, None, outcome="source_unreadable", probe_duration=0.0), t)
        _, t = bw.evaluate(cfg, _sample(2.0, 102.0, None, probe_duration=0.0), t)
        self.assertEqual(t["rebaseline_null_since"], _stamp(102.0))
        d_in, t = bw.evaluate(cfg, _sample(3.0, 103.0, None, probe_duration=0.0), t)
        self.assertIsNone(d_in["reason"])
        self.assertTrue(t["rebaseline_null_anchored"])
        # Restart after healing: 10s later (db=112.0 -> 112.2) fires via healed anchor (NOT blocked by 5000.0!).
        carried = {
            "ever_recorded": True,
            "rebaseline_null_since": t["rebaseline_null_since"],
            "rebaseline_null_observed_seconds": t["rebaseline_null_observed_seconds"],
            "rebaseline_null_anchored": t["rebaseline_null_anchored"],
        }
        _, t2 = bw.evaluate(cfg, _sample(0.0, 112.0, None, probe_duration=0.0), carried)
        d_fire, _ = bw.evaluate(cfg, _sample(0.2, 112.2, None, probe_duration=0.0), t2)
        self.assertEqual(d_fire["reason"], "no_completion_observed_after_rebaseline")

        # Path 2: SQLite observer restart after forward glitch (db=5000.0) heals and pages on schedule.
        with tempfile.TemporaryDirectory(prefix="bw1311-b1b-sql-", dir="/tmp") as td:
            scfg = _config(td, stale_seconds=10.0, corroboration_seconds=2.0, startup_grace_seconds=10.0)
            bw.initialize(scfg)
            store = _FakePagingStore()
            _run_samples(scfg, [
                _sample(0.0, 100.0, 99.0, probe_duration=0.0),
                _sample(1.0, 5000.0, None, probe_duration=0.0),
            ], store)
            # Restart -> heals anchor to 102.0 and corroborates at 103.0 (still in grace, 0 pages).
            _run_samples(scfg, [
                _sample(0.0, 102.0, None, probe_duration=0.0),
                _sample(1.0, 103.0, None, probe_duration=0.0),
            ], store)
            self.assertEqual(len(store.pages_by_subject), 0)
            # Another restart 9s later (db=112.0 -> 112.2): healed 102.0 anchor fires cleanly!
            art4 = _run_samples(scfg, [
                _sample(0.0, 112.0, None, probe_duration=0.0),
                _sample(0.2, 112.2, None, probe_duration=0.0),
            ], store)
            self.assertEqual(len(store.pages_by_subject), 1)
            self.assertEqual(art4["episodes"][0]["reason"], "no_completion_observed_after_rebaseline")

    def test_B1_clean_mid_run_regression_preserves_anchor_across_immediate_restart(self):
        """A clean mid-run non-NULL -> NULL regression whose clock bracket holds
        sets rebaseline_null_anchored=True immediately so an immediate restart
        preserves the first-NULL anchor instead of resetting grace."""
        with tempfile.TemporaryDirectory(prefix="bw1311-b1-clean-", dir="/tmp") as td:
            cfg = _config(td, stale_seconds=10.0, corroboration_seconds=2.0, startup_grace_seconds=10.0)
            bw.initialize(cfg)
            store = _FakePagingStore()

            # Run 1: clean beat at db=100, clean mid-run reset to NULL at db=101, immediate exit.
            art1 = _run_samples(cfg, [
                _sample(0.0, 100.0, 99.0, probe_duration=0.0),
                _sample(1.0, 101.0, None, probe_duration=0.0),
            ], store)
            last_t = art1["observations"][-1]["timing"]
            self.assertEqual(last_t["rebaseline_null_since"], _stamp(101.0))
            self.assertTrue(last_t["rebaseline_null_anchored"])
            self.assertEqual(len(store.pages_by_subject), 0)

            # Run 2 starts 10s later (db=111.0 -> 111.2): preserves 101.0 anchor -> pages on Sample 2!
            art2 = _run_samples(cfg, [
                _sample(0.0, 111.0, None, probe_duration=0.0),
                _sample(0.2, 111.2, None, probe_duration=0.0),
            ], store)
            self.assertEqual(len(store.pages_by_subject), 1)
            self.assertEqual(art2["episodes"][0]["reason"], "no_completion_observed_after_rebaseline")

        # Previous sample with a future mark must NOT promote the regression sample to anchored.
        _, ft = bw.evaluate(cfg, _sample(0.0, 100.0, 500.0, probe_duration=0.0), {})
        _, ft = bw.evaluate(cfg, _sample(1.0, 101.0, None, probe_duration=0.0), ft)
        self.assertFalse(ft["rebaseline_null_anchored"])

    def test_B2a_suspended_never_beaten_episode_pages_subsequent_null_reset(self):
        """B2a: a suspended no_first_completion_observed episode (opening_mark=None)
        that later sees a beat and then resets to NULL past grace MUST write a
        distinct Page 2 (never colliding on ep1_id) and stay idempotent across restarts."""
        with tempfile.TemporaryDirectory(prefix="bw1311-b2a-", dir="/tmp") as td:
            cfg1 = _config(td, stale_seconds=2.5, startup_grace_seconds=3.0, configured_generation="gen-1")
            bw.initialize(cfg1)
            store = _FakePagingStore()

            # 1) Never-beaten campus opens Episode 1 (opening_mark=None) -> Page 1 under ep1_id.
            art1 = _run_samples(cfg1, [
                _sample(0.0, 10.0, None),
                _sample(0.5, 10.5, None),
            ], store)
            self.assertEqual(len(art1["episodes"]), 1)
            ep1_id = art1["episodes"][0]["episode_id"]
            self.assertEqual(art1["episodes"][0]["reason"], "no_first_completion_observed")
            self.assertIsNone(art1["episodes"][0]["opening_mark"])
            self.assertEqual(list(store.pages_by_subject.keys()), [ep1_id])

            # 2) Config changes (suspends Episode 1); worker beats, then resets to NULL past 3.0s grace.
            cfg2 = _config(td, stale_seconds=2.5, startup_grace_seconds=3.0, configured_generation="gen-2")
            art2 = _run_samples(cfg2, [
                _sample(0.0, 20.0, 19.9),
                _sample(1.0, 21.0, None),
                _sample(2.0, 22.0, None),
                _sample(4.5, 24.5, None),
                _sample(5.0, 25.0, None),
            ], store)
            last_nonnull_seq = max(
                o["sequence"] for o in art2["observations"]
                if o["sample"]["outcome"] == "read" and o["sample"]["mark"] is not None
            )
            expected_page2_subject = str(uuid5(UUID(ep1_id), f"None:{last_nonnull_seq}"))
            self.assertNotEqual(expected_page2_subject, ep1_id)
            self.assertEqual(set(store.pages_by_subject.keys()), {ep1_id, expected_page2_subject})
            self.assertEqual(store.pages_by_subject[expected_page2_subject]["opened_at"], _stamp(24.5))
            self.assertEqual(store.pages_by_subject[expected_page2_subject]["reason"],
                             "no_completion_observed_after_rebaseline")

            # 3) Restart inside the same NULL stop must stay idempotent (still 2 pages, `exists`).
            art3 = _run_samples(cfg2, [
                _sample(0.0, 28.0, None),
                _sample(0.5, 28.5, None),
            ], store)
            self.assertEqual(len(store.pages_by_subject), 2)
            self.assertEqual(art3["alarms"][-1]["page"], "exists")

    def test_B2b_multiple_null_resets_inside_suspended_episode_each_page_once_with_own_start(self):
        """B2b: two distinct NULL resets separated by observed beats inside one
        suspended open episode MUST produce two distinct pages, each sealed with
        its own stop start time, and stay idempotent across restarts."""
        with tempfile.TemporaryDirectory(prefix="bw1311-b2b-", dir="/tmp") as td:
            cfg1 = _config(td, stale_seconds=2.5, startup_grace_seconds=3.0, configured_generation="gen-1")
            bw.initialize(cfg1)
            store = _FakePagingStore()

            # 1) Stop 1 (non-NULL) -> Episode 1 + Page 1 under ep1_id.
            art1 = _run_samples(cfg1, [
                _sample(0.0, 100.0, 99.0),
                _sample(3.0, 103.0, 99.0),
            ], store)
            ep1_id = art1["episodes"][0]["episode_id"]
            self.assertEqual(list(store.pages_by_subject.keys()), [ep1_id])

            # 2) Config changes (suspends Episode 1); Beat A -> NULL Stop #1 past grace -> Page 2.
            cfg2 = _config(td, stale_seconds=2.5, startup_grace_seconds=3.0, configured_generation="gen-2")
            art2 = _run_samples(cfg2, [
                _sample(0.0, 110.0, 109.9),
                _sample(1.0, 111.0, None),
                _sample(4.5, 114.5, None),
                _sample(5.0, 115.0, None),
            ], store)
            seq_beat_a = max(
                o["sequence"] for o in art2["observations"]
                if o["sample"]["outcome"] == "read" and o["sample"]["mark"] is not None
            )
            subj_null_1 = str(uuid5(UUID(ep1_id), f"None:{seq_beat_a}"))
            self.assertEqual(set(store.pages_by_subject.keys()), {ep1_id, subj_null_1})
            self.assertEqual(store.pages_by_subject[subj_null_1]["opened_at"], _stamp(114.5))

            # Restart inside NULL Stop #1 -> idempotent (still 2 pages).
            _run_samples(cfg2, [
                _sample(0.0, 118.0, None),
                _sample(0.5, 118.5, None),
            ], store)
            self.assertEqual(len(store.pages_by_subject), 2)

            # 3) Beat B arrives -> NULL Stop #2 past grace -> Page 3 with Stop #2's own start (124.5)!
            art4 = _run_samples(cfg2, [
                _sample(0.0, 120.0, 119.9),
                _sample(1.0, 121.0, None),
                _sample(4.5, 124.5, None),
                _sample(5.0, 125.0, None),
            ], store)
            seq_beat_b = max(
                o["sequence"] for o in art4["observations"]
                if o["sample"]["outcome"] == "read" and o["sample"]["mark"] is not None
            )
            self.assertGreater(seq_beat_b, seq_beat_a)
            subj_null_2 = str(uuid5(UUID(ep1_id), f"None:{seq_beat_b}"))
            self.assertNotEqual(subj_null_2, subj_null_1)
            self.assertEqual(set(store.pages_by_subject.keys()), {ep1_id, subj_null_1, subj_null_2})
            self.assertEqual(store.pages_by_subject[subj_null_2]["opened_at"], _stamp(124.5))
            self.assertGreater(
                datetime.fromisoformat(store.pages_by_subject[subj_null_2]["opened_at"]),
                datetime.fromisoformat(_stamp(119.9)),
            )

            # Restart inside NULL Stop #2 -> idempotent (still 3 pages, `exists`).
            art5 = _run_samples(cfg2, [
                _sample(0.0, 128.0, None),
                _sample(0.5, 128.5, None),
            ], store)
            self.assertEqual(len(store.pages_by_subject), 3)
            self.assertEqual(art5["alarms"][-1]["page"], "exists")


if __name__ == "__main__":
    unittest.main()
