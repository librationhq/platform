"""Focused regression tests for PR #1240 recovery cures (P1-1, P1-2, P2).

Covers:
  - P1-1: `read_beat_alarm` executes in a single `REPEATABLE READ, READ ONLY`
    snapshot (before `assert_session_tenant`) so concurrent delivery + freeze
    mutations cannot produce torn `held_by_send_freeze` / `not_yet_delivered`
    states, and acknowledged pages without an attempt row report
    `no_delivery_attempt` instead of `None` or live freeze/roster fallback
    states.
  - P1-2: `beat_watch.alarm` stamps `observer_looked_at` and
    `observer_look_again_by` with `clock_timestamp()` post-lock rather than
    `now()`, and `paging._observer_silent_arm` compares
    `first_sent_at < observer_look_again_by` so `SHARE`-lock / NTP timestamp
    inversion (`observer_looked_at <= first_sent_at < observer_look_again_by`)
    still pages a second silence instead of colliding on `page_one_per_subject`.
  - P2: `beat_watch._defer_sigint` defers `SIGTERM` across SQLite commits so a
    `SIGTERM` mid-append completes the commit, still exits via `SIGTERM`
    without calling `end_mark()`, and leaves no hot journal.

Fictional data only.
"""
from __future__ import annotations

from datetime import timezone
import json
import os
import pathlib
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from uuid import UUID, uuid5

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import page_delivery, paging  # noqa: E402
from packages.spine.console.posture import read_beat_alarm  # noqa: E402
from packages.spine.notify.freeze import set_freeze  # noqa: E402
from packages.spine.operations import beat_watch as bw  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.stopped_beat_alarm_fixture import (  # noqa: E402
    AFTER_HOURS, FakeWire, ONCALL, SEAT, StoppedBeatAlarmFixture, tenant_id)


class _RecordingCursorProxy:
    """Thin proxy around a real psycopg cursor to record SQL order and fire an
    optional deterministic callback right after a matching query executes."""

    def __init__(self, real_cur, executed, on_after_execute=None):
        self._real = real_cur
        self._executed = executed
        self._on_after_execute = on_after_execute

    def __enter__(self):
        self._real.__enter__()
        return self

    def __exit__(self, exc_type, exc, tb):
        return self._real.__exit__(exc_type, exc, tb)

    def execute(self, query, params=None, *args, **kwargs):
        self._executed.append(str(query))
        result = self._real.execute(query, params, *args, **kwargs)
        if self._on_after_execute is not None:
            self._on_after_execute(str(query))
        return result

    def __getattr__(self, name):
        return getattr(self._real, name)


class _RecordingConnProxy:
    def __init__(self, real_conn, executed, on_after_execute=None):
        self._real = real_conn
        self._executed = executed
        self._on_after_execute = on_after_execute

    def transaction(self, *args, **kwargs):
        return self._real.transaction(*args, **kwargs)

    def cursor(self, *args, **kwargs):
        return _RecordingCursorProxy(
            self._real.cursor(*args, **kwargs),
            self._executed,
            self._on_after_execute,
        )

    def __getattr__(self, name):
        return getattr(self._real, name)


class StoppedBeatAlarmSnapshotCure(StoppedBeatAlarmFixture, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.open_conn()

    def test_read_beat_alarm_repeatable_read_snapshot_blocks_torn_freeze_and_delivery_states(self):
        """P1-1: read_beat_alarm runs in one REPEATABLE READ, READ ONLY
        transaction starting before assert_session_tenant, so concurrent
        delivery + freeze flips mid-read never tear its answer."""
        # Case A: open sends -> concurrent delivery + campus freeze after attempt read.
        self.campus(tenant_id(0x80))
        writer = self.session()
        out = paging.page_stopped_beat(
            writer, tenant_id=self.tenant,
            episode_id="00000000-0000-4000-8000-0000a1a0f080",
            reason="no_completed_beat_recorded",
            opened_at="2026-11-04T00:00:00+00:00")
        self.assertEqual(out, {"stopped_beat_pages": 1})
        [(page_id, *_)] = self.pages()

        reader = self.session()
        executed = []
        raced = []

        def race_deliver_and_freeze(sql):
            if "spine.page_delivery_attempts" in sql and not raced:
                raced.append("open_to_delivered_and_frozen")
                wire = FakeWire()
                res = page_delivery.beat(writer, tenant_id=self.tenant, wire=wire)
                self.assertEqual(res["accepted"], 1, res)
                set_freeze(writer, actor_ref=SEAT, reason="concurrent race freeze",
                           frozen=True, tenant_id=self.tenant)

        alarm = read_beat_alarm(
            _RecordingConnProxy(reader, executed, race_deliver_and_freeze),
            tenant_id=self.tenant)
        self.assertEqual(raced, ["open_to_delivered_and_frozen"])
        self.assertGreaterEqual(len(executed), 2)
        self.assertIn("REPEATABLE READ, READ ONLY", executed[0])
        self.assertIn("current_tenant", executed[1])
        self.assertEqual(reader.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)
        # Pre-race snapshot: no attempt AND sends open -> not_yet_delivered (never torn held_by_send_freeze).
        self.assertEqual(alarm.page_id, page_id)
        self.assertEqual(alarm.delivery, "not_yet_delivered")
        self.assertIsNone(alarm.hold_scope)
        # Next read sees the committed post-race delivery.
        after = read_beat_alarm(reader, tenant_id=self.tenant)
        self.assertEqual(after.delivery, "handed_to_wire")
        self.assertEqual(after.seat_ref, ONCALL)

        # Case B: campus frozen -> concurrent lift + delivery after attempt read.
        self.campus(tenant_id(0x81))
        writer2 = self.session()
        set_freeze(writer2, actor_ref=SEAT, reason="pre-read freeze",
                   frozen=True, tenant_id=self.tenant)
        out2 = paging.page_stopped_beat(
            writer2, tenant_id=self.tenant,
            episode_id="00000000-0000-4000-8000-0000a1a0f081",
            reason="no_completed_beat_recorded",
            opened_at="2026-11-04T00:00:00+00:00")
        self.assertEqual(out2, {"stopped_beat_pages": 1})
        [(page_id2, *_)] = self.pages()

        reader2 = self.session()
        executed2 = []
        raced2 = []

        def race_lift_and_deliver(sql):
            if "spine.page_delivery_attempts" in sql and not raced2:
                raced2.append("frozen_to_lifted_and_delivered")
                set_freeze(writer2, actor_ref=SEAT, reason="concurrent lift",
                           frozen=False, tenant_id=self.tenant)
                wire = FakeWire()
                res = page_delivery.beat(writer2, tenant_id=self.tenant, wire=wire)
                self.assertEqual(res["accepted"], 1, res)

        alarm2 = read_beat_alarm(
            _RecordingConnProxy(reader2, executed2, race_lift_and_deliver),
            tenant_id=self.tenant)
        self.assertEqual(raced2, ["frozen_to_lifted_and_delivered"])
        self.assertIn("REPEATABLE READ, READ ONLY", executed2[0])
        self.assertEqual(reader2.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)
        # Pre-race snapshot: frozen -> held_by_send_freeze (never torn not_yet_delivered).
        self.assertEqual(alarm2.page_id, page_id2)
        self.assertEqual(alarm2.delivery, "held_by_send_freeze")
        self.assertEqual(alarm2.hold_scope, "campus")
        # Next read sees the committed post-race delivery.
        after2 = read_beat_alarm(reader2, tenant_id=self.tenant)
        self.assertEqual(after2.delivery, "handed_to_wire")
        self.assertEqual(after2.seat_ref, ONCALL)

    def test_read_beat_alarm_acknowledged_page_without_attempt_reports_no_delivery_attempt(self):
        """P1-1 / R3: an acknowledged stopped_beat page with no delivery attempt
        reports 'no_delivery_attempt' rather than None or live freeze/roster
        fallback states."""
        self.campus(tenant_id(0x82))
        conn = self.session()
        self.assertEqual(paging.page_stopped_beat(
            conn, tenant_id=self.tenant,
            episode_id="00000000-0000-4000-8000-0000a1a0f082",
            reason="no_completed_beat_recorded",
            opened_at="2026-11-04T00:00:00+00:00"), {"stopped_beat_pages": 1})
        [(page_id, *_)] = self.pages()
        paging.acknowledge_page(conn, tenant_id=self.tenant, page_id=page_id, actor_ref=ONCALL)

        # Sends open, no attempt: delivery must be no_delivery_attempt (not None or not_yet_delivered).
        alarm_open = read_beat_alarm(conn, tenant_id=self.tenant)
        self.assertEqual(alarm_open.page_id, page_id)
        self.assertEqual(alarm_open.acknowledged_by, ONCALL)
        self.assertIsNotNone(alarm_open.acknowledged_at)
        self.assertEqual(alarm_open.delivery, "no_delivery_attempt")
        self.assertIsNone(alarm_open.hold_scope)
        self.assertIsNone(alarm_open.seat_ref)

        # Throw a campus freeze later: must STILL be no_delivery_attempt (not held_by_send_freeze).
        set_freeze(conn, actor_ref=SEAT, reason="later freeze", frozen=True, tenant_id=self.tenant)
        alarm_frozen = read_beat_alarm(conn, tenant_id=self.tenant)
        self.assertEqual(alarm_frozen.delivery, "no_delivery_attempt")
        self.assertIsNone(alarm_frozen.hold_scope)

        # Control: an acknowledged page WITH an attempt still reports that attempt.
        self.campus(tenant_id(0x83))
        conn2 = self.session()
        self.assertEqual(paging.page_stopped_beat(
            conn2, tenant_id=self.tenant,
            episode_id="00000000-0000-4000-8000-0000a1a0f083",
            reason="no_completed_beat_recorded",
            opened_at="2026-11-04T00:00:00+00:00"), {"stopped_beat_pages": 1})
        [(page_id2, *_)] = self.pages()
        self.assertEqual(page_delivery.beat(conn2, tenant_id=self.tenant, wire=FakeWire())["accepted"], 1)
        paging.acknowledge_page(conn2, tenant_id=self.tenant, page_id=page_id2, actor_ref=ONCALL)
        alarm_acked_delivered = read_beat_alarm(conn2, tenant_id=self.tenant)
        self.assertEqual(alarm_acked_delivered.delivery, "handed_to_wire")
        self.assertEqual(alarm_acked_delivered.seat_ref, ONCALL)
        self.assertEqual(alarm_acked_delivered.acknowledged_by, ONCALL)

    def test_observer_silent_pages_second_silence_under_looked_at_timestamp_inversion(self):
        """P1-2: when observer_looked_at <= first_sent_at < observer_look_again_by
        (SHARE-lock / now() inversion or backward NTP step) and look_again_by
        has lapsed, _observer_silent_arm writes the second observer_silent page
        instead of silently colliding on page_one_per_subject."""
        for label, offset_sql, tid in (
            ("strictly_inverted", "- interval '1 second'", tenant_id(0x84)),
            ("equal_timestamps", "+ interval '0 seconds'", tenant_id(0x85)),
        ):
            with self.subTest(case=label):
                self.campus(tid)
                run_id = f"00000000-0000-4000-8000-0000a1a000{tid[-2:]}"
                conn = self.session()
                # First silence: deadline already lapsed.
                conn.execute(
                    "UPDATE spine.tenants SET observer_run_id = %s, "
                    "observer_looked_at = now() - interval '30 seconds', "
                    "observer_look_again_by = now() - interval '20 seconds' "
                    "WHERE tenant_id = %s",
                    (run_id, self.tenant))
                first_out = paging.sweep_pages(conn, tenant_id=self.tenant, window_at=AFTER_HOURS)
                self.assertEqual(first_out.get("observer_silent_pages"), 1, first_out)
                self.assertEqual(len(self.pages("observer_silent")), 1)
                [(first_sent_at,)] = self.rows(
                    "SELECT sent_at FROM spine.pages WHERE tenant_id = %s "
                    "AND subject_kind = 'observer_silent'", self.tenant)

                # Repeated beat during the same first silence writes 0 pages.
                repeat1 = paging.sweep_pages(conn, tenant_id=self.tenant, window_at=AFTER_HOURS)
                self.assertNotIn("observer_silent_pages", repeat1, repeat1)

                # Second look of the SAME run with inverted/equal observer_looked_at,
                # pushing observer_look_again_by past first_sent_at.
                conn.execute(
                    f"UPDATE spine.tenants SET observer_looked_at = %s {offset_sql}, "
                    "observer_look_again_by = %s + interval '50 milliseconds' "
                    "WHERE tenant_id = %s",
                    (first_sent_at, first_sent_at, self.tenant))
                [(looked_at, look_again_by)] = self.rows(
                    "SELECT observer_looked_at, observer_look_again_by "
                    "FROM spine.tenants WHERE tenant_id = %s", self.tenant)
                self.assertLessEqual(looked_at, first_sent_at)
                self.assertLess(first_sent_at, look_again_by)

                # Wait for the new deadline to lapse on the database clock.
                self.assertTrue(self.wait(
                    lambda: self.rows(
                        "SELECT observer_look_again_by < now() FROM spine.tenants "
                        "WHERE tenant_id = %s", self.tenant)[0][0],
                    seconds=5, what="second deadline lapse"))

                second_out = paging.sweep_pages(conn, tenant_id=self.tenant, window_at=AFTER_HOURS)
                self.assertEqual(second_out.get("observer_silent_pages"), 1,
                                 f"second silence missed under {label}: {second_out}")
                pages = self.pages("observer_silent")
                self.assertEqual(len(pages), 2, pages)
                expected_second = str(uuid5(UUID(run_id), look_again_by.astimezone(timezone.utc).isoformat()))
                self.assertEqual(pages[0][1], run_id)
                self.assertEqual(pages[1][1], expected_second)

                # Repeated beat during the same second silence stays idempotent.
                repeat2 = paging.sweep_pages(conn, tenant_id=self.tenant, window_at=AFTER_HOURS)
                self.assertNotIn("observer_silent_pages", repeat2, repeat2)
                self.assertEqual(len(self.pages("observer_silent")), 2)

    def test_beat_watch_mark_stamps_clock_timestamp_post_lock(self):
        """P1-2: beat_watch.alarm stamps observer_looked_at and
        observer_look_again_by with clock_timestamp() after acquiring the row
        lock on spine.tenants, rather than freezing at transaction_timestamp()."""
        self.campus(tenant_id(0x86))
        self.config["policy"]["statement_timeout_seconds"] = 5.0
        self.config["policy"]["io_timeout_seconds"] = 5.0
        self.save_config()
        self.observer("init")
        cfg = bw.load_config(self.config_path)
        run_id = "00000000-0000-4000-8000-0000a1a00086"
        journal = bw.Journal(cfg)
        try:
            sample = dict(outcome="read", observed_tenant_id=self.tenant,
                          mark="2026-01-01T00:00:01+00:00",
                          db_time="2026-01-01T00:00:01+00:00",
                          mono_start=1.0, mono_end=1.0)
            bw.record_observation(journal, cfg, run_id, sample, dict(previous=None))
        finally:
            journal.close()

        # Hold FOR SHARE on spine.tenants while alarm() starts its UPDATE.
        holder = psycopg.connect(db_util.DSN)
        self.addCleanup(holder.close)
        holder.execute("SELECT set_config('app.tenant_id', %s, false)", (self.tenant,))
        holder.execute("SELECT 1 FROM spine.tenants WHERE tenant_id = %s FOR SHARE", (self.tenant,))
        holder_pid = holder.info.backend_pid

        err = []

        def run_alarm():
            thread_journal = bw.Journal(cfg)
            try:
                bw.alarm(thread_journal, cfg, run_id, db_util.DSN, wire=None)
            except BaseException as exc:  # pragma: no cover
                err.append(exc)
            finally:
                thread_journal.close()

        t = threading.Thread(target=run_alarm)
        t.start()
        try:
            # Wait until alarm()'s UPDATE is genuinely blocked behind our FOR SHARE lock.
            blocked = self.wait(lambda: err or self.conn.execute(
                "SELECT EXISTS (SELECT 1 FROM pg_stat_activity "
                "WHERE %s = ANY(pg_blocking_pids(pid)))", (holder_pid,)).fetchone()[0],
                seconds=10, what="alarm blocked behind FOR SHARE")
            self.assertEqual(err, [])
            self.assertTrue(blocked, "alarm UPDATE never queued behind FOR SHARE lock")
            time.sleep(0.25)
            lock_release_at = holder.execute("SELECT clock_timestamp()").fetchone()[0]
            holder.commit()
        finally:
            t.join(timeout=15)
        self.assertEqual(err, [])
        [(looked_at, look_again_by)] = self.rows(
            "SELECT observer_looked_at, observer_look_again_by "
            "FROM spine.tenants WHERE tenant_id = %s", self.tenant)
        self.assertIsNotNone(looked_at)
        self.assertIsNotNone(look_again_by)
        self.assertGreaterEqual(
            looked_at, lock_release_at,
            f"observer_looked_at ({looked_at}) froze before lock release ({lock_release_at})")
        self.assertGreater(look_again_by, looked_at)

    def test_sigterm_during_journal_append_defers_across_commit_and_leaves_export_readable(self):
        """P2: SIGTERM arriving mid-Journal.append() completes the SQLite
        COMMIT atomically, still exits via SIGTERM without calling end_mark(),
        and leaves no hot journal so readonly export succeeds."""
        with tempfile.TemporaryDirectory(prefix="bw-sigterm-") as td:
            cfg_raw = dict(
                observer_id="fictional-sigterm-obs",
                tenant_id=tenant_id(0x87),
                configured_generation="fictional-gen-1",
                enabled=True,
                expected_since="2026-01-01T00:00:00+00:00",
                mode="observation_only",
                state_dir=td,
                policy=dict(
                    policy_id="fictional-sigterm-v1",
                    poll_seconds=0.15,
                    stale_seconds=2.5,
                    corroboration_seconds=0.4,
                    startup_grace_seconds=3.0,
                    clock_tolerance_seconds=0.3,
                    connect_timeout_seconds=1,
                    statement_timeout_seconds=1,
                    io_timeout_seconds=0.4,
                    retry_seconds=0.2,
                    max_attempts=4,
                    alert_unavailable=True,
                ),
            )
            cfg_path = pathlib.Path(td) / "config.json"
            cfg_path.write_text(json.dumps(cfg_raw), encoding="utf-8")
            cfg = bw.load_config(cfg_path)
            bw.initialize(cfg)

            child_code = (
                "import os, signal\n"
                "from packages.spine.operations import beat_watch as bw\n"
                f"cfg = bw.load_config({str(cfg_path)!r})\n"
                "j = bw.Journal(cfg)\n"
                "real = j.conn\n"
                "class SigTermConn:\n"
                "    def __getattr__(self, n):\n"
                "        return getattr(real, n)\n"
                "    def execute(self, sql, *a):\n"
                "        res = real.execute(sql, *a)\n"
                "        if sql.startswith('INSERT'):\n"
                "            os.kill(os.getpid(), signal.SIGTERM)\n"
                "        return res\n"
                "j.conn = SigTermConn()\n"
                "j.append([('run_start', {'run_id': 'run-sigterm', 'config': cfg.snapshot()})])\n"
            )
            proc = subprocess.run(
                [sys.executable, "-c", child_code],
                cwd=pathlib.Path(__file__).resolve().parents[3],
                env=self.env, capture_output=True, text=True, timeout=30)
            self.assertEqual(proc.returncode, -signal.SIGTERM,
                             f"expected SIGTERM exit, got {proc.returncode}: {proc.stderr}")
            self.assertFalse((pathlib.Path(td) / "journal.sqlite-journal").exists(),
                             "SIGTERM left a SQLite hot journal behind")
            ro = bw.Journal(cfg, readonly=True)
            try:
                exported = ro.export()
            finally:
                ro.close()
            self.assertEqual([r["run_id"] for r in exported["runs"]], ["run-sigterm"])


class BeatWatchSidecarRaceCure(unittest.TestCase):
    def test_check_journal_sidecars_retries_transient_delete_journal_race_and_refuses_symlinks(self):
        import os
        import tempfile
        from unittest import mock
        from packages.spine.operations import beat_watch as bw

        with tempfile.TemporaryDirectory() as td:
            state_dir = pathlib.Path(td)
            journal_sidecar = state_dir / "journal.sqlite-journal"
            journal_sidecar.write_bytes(b"rollback")
            dir_fd = os.open(state_dir, os.O_RDONLY)
            try:
                dir_st = os.fstat(dir_fd)
                real_lstat = os.lstat
                # Simulate a DELETE-mode commit unlinking journal.sqlite-journal between
                # dir_fd lstat (sees regular file) and full-path lstat (sees ENOENT).
                unlinked = {"done": False}

                def racy_lstat(path, *, dir_fd=None):
                    st = real_lstat(path, dir_fd=dir_fd)
                    if dir_fd is not None and path == "journal.sqlite-journal" and not unlinked["done"]:
                        unlinked["done"] = True
                        journal_sidecar.unlink()
                    return st

                with mock.patch.object(bw.os, "lstat", side_effect=racy_lstat):
                    bw._check_journal_sidecars(state_dir, dir_fd, dir_st=dir_st)
                self.assertTrue(unlinked["done"])

                # Symlinked sidecar must fail immediately on attempt 0 without sleeping/retrying.
                os.symlink(state_dir / "outside", journal_sidecar)
                with mock.patch.object(bw.time, "sleep") as sleep_mock:
                    with self.assertRaises(bw.Refusal) as ctx:
                        bw._check_journal_sidecars(state_dir, dir_fd, dir_st=dir_st)
                self.assertEqual(ctx.exception.code, 3)
                sleep_mock.assert_not_called()
                journal_sidecar.unlink()

                # Swapped state_dir between attempts must fail immediately.
                alt_dir = state_dir / "alt"
                alt_dir.mkdir()
                alt_st = os.lstat(alt_dir)
                with self.assertRaises(bw.Refusal) as ctx:
                    bw._check_journal_sidecars(state_dir, dir_fd, dir_st=alt_st)
                self.assertEqual(ctx.exception.code, 3)

                # forbid_existing=True must still refuse a regular sidecar immediately with zero retries.
                journal_sidecar.write_bytes(b"hot")
                with mock.patch.object(bw.time, "sleep") as sleep_mock:
                    with self.assertRaises(bw.Refusal) as ctx:
                        bw._check_journal_sidecars(state_dir, dir_fd, forbid_existing=True, dir_st=dir_st)
                self.assertEqual(ctx.exception.code, 3)
                sleep_mock.assert_not_called()
            finally:
                os.close(dir_fd)


if __name__ == "__main__":
    unittest.main()
