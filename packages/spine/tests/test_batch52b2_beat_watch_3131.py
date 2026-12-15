"""Tests for #3131: beat_watch.run() validates samples and budget before locking or opening Journal."""
from __future__ import annotations

import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from packages.spine.operations import beat_watch as bw

FICTIONAL_TENANT = '00000000-0000-4000-8000-000000003131'
UNAVAILABLE_LOCAL_DSN = 'postgresql://postgres:test@127.0.0.1:1/postgres'


class _IntSubclass(int):
    pass


class _FloatSubclass(float):
    pass


def _raw_config(state_dir: Path, *, generation: str = 'fictional-gen-3131', enabled: bool = True) -> dict:
    return dict(
        observer_id='fictional-observer-3131',
        tenant_id=FICTIONAL_TENANT,
        configured_generation=generation,
        enabled=enabled,
        expected_since='2026-01-01T00:00:00+00:00',
        mode='observation_only',
        state_dir=str(state_dir),
        policy=dict(
            policy_id='fictional-3131-v1',
            poll_seconds=0.01,
            stale_seconds=5.0,
            corroboration_seconds=1.0,
            startup_grace_seconds=5.0,
            clock_tolerance_seconds=0.5,
            connect_timeout_seconds=1,
            statement_timeout_seconds=1.0,
            io_timeout_seconds=1.0,
            retry_seconds=1.0,
            max_attempts=3,
            alert_unavailable=True,
        ),
    )


def _make_config(state_dir: Path, *, generation: str = 'fictional-gen-3131', enabled: bool = True) -> bw.Config:
    raw = _raw_config(state_dir, generation=generation, enabled=enabled)
    raw['policy'] = bw.Policy(**raw['policy'])
    return bw.Config(**raw)


def _fake_probe(_config, _dsn):
    return dict(
        outcome='read',
        observed_tenant_id=FICTIONAL_TENANT,
        mark='2026-01-01T00:00:00+00:00',
        db_time='2026-01-01T00:00:01+00:00',
        wall_started_at='2026-01-01T00:00:01+00:00',
        mono_start=100.0,
        mono_end=100.01,
    )


class BeatWatchRunBoundsValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='bw3131-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.state_dir = self.root / 'state'
        self.state_dir.mkdir()
        self.config = _make_config(self.state_dir)

    def _export_state(self, config: bw.Config | None = None) -> dict:
        journal = bw.Journal(config or self.config, readonly=True)
        try:
            return journal.export()
        finally:
            journal.close()

    def test_invalid_samples_refuses_before_lock_journal_or_materialize_mutation(self):
        bw.initialize(self.config)
        journal_path = self.state_dir / 'journal.sqlite'
        before_export = self._export_state()
        before_bytes = journal_path.read_bytes()

        invalid_samples = [0, -1, -5, False, True, 1.0, 1.5, '1', _IntSubclass(1)]
        for bad in invalid_samples:
            with self.subTest(samples=bad, sample_type=type(bad).__name__):
                with (
                    mock.patch.object(bw, 'lifetime_lock', side_effect=AssertionError('lifetime_lock called')) as lock_spy,
                    mock.patch.object(bw, 'Journal', side_effect=AssertionError('Journal opened')) as journal_spy,
                    mock.patch.object(bw, 'probe', side_effect=AssertionError('probe called')) as probe_spy,
                    mock.patch.object(bw, 'record_observation', side_effect=AssertionError('record_observation called')) as rec_spy,
                    mock.patch.object(bw, 'dispatch_pending', side_effect=AssertionError('dispatch_pending called')) as disp_spy,
                ):
                    with self.assertRaises(bw.Refusal) as ctx:
                        bw.run(self.config, samples=bad, dsn=UNAVAILABLE_LOCAL_DSN)
                self.assertEqual(ctx.exception.reason, 'invalid_sample_bound')
                self.assertEqual(ctx.exception.code, 2)
                lock_spy.assert_not_called()
                journal_spy.assert_not_called()
                probe_spy.assert_not_called()
                rec_spy.assert_not_called()
                disp_spy.assert_not_called()

        # Also verify with real lifetime_lock held and with an uninitialized state_dir:
        # validation must still fail with invalid_sample_bound (code 2), never code 3 or 4.
        with bw.lifetime_lock(self.config):
            with self.assertRaises(bw.Refusal) as ctx:
                bw.run(self.config, samples=0, dsn=UNAVAILABLE_LOCAL_DSN)
            self.assertEqual(ctx.exception.reason, 'invalid_sample_bound')
            self.assertEqual(ctx.exception.code, 2)

        uninit_dir = self.root / 'uninit-samples'
        uninit_dir.mkdir()
        uninit_cfg = _make_config(uninit_dir)
        with self.assertRaises(bw.Refusal) as ctx:
            bw.run(uninit_cfg, samples=-5, dsn=UNAVAILABLE_LOCAL_DSN)
        self.assertEqual(ctx.exception.reason, 'invalid_sample_bound')
        self.assertEqual(ctx.exception.code, 2)
        self.assertEqual(list(uninit_dir.iterdir()), [])

        self.assertEqual(self._export_state(), before_export)
        self.assertEqual(journal_path.read_bytes(), before_bytes)

    def test_invalid_budget_refuses_before_lock_journal_or_materialize_mutation(self):
        bw.initialize(self.config)
        journal_path = self.state_dir / 'journal.sqlite'
        before_export = self._export_state()
        before_bytes = journal_path.read_bytes()

        invalid_budgets = [
            0,
            0.0,
            -0.0,
            -1,
            -0.5,
            False,
            True,
            float('nan'),
            float('inf'),
            float('-inf'),
            '5',
            10 ** 400,
            _IntSubclass(1),
            _FloatSubclass(1.0),
        ]
        for bad in invalid_budgets:
            with self.subTest(budget=bad, budget_type=type(bad).__name__):
                with (
                    mock.patch.object(bw, 'lifetime_lock', side_effect=AssertionError('lifetime_lock called')) as lock_spy,
                    mock.patch.object(bw, 'Journal', side_effect=AssertionError('Journal opened')) as journal_spy,
                    mock.patch.object(bw, 'probe', side_effect=AssertionError('probe called')) as probe_spy,
                    mock.patch.object(bw, 'record_observation', side_effect=AssertionError('record_observation called')) as rec_spy,
                    mock.patch.object(bw, 'dispatch_pending', side_effect=AssertionError('dispatch_pending called')) as disp_spy,
                ):
                    with self.assertRaises(bw.Refusal) as ctx:
                        bw.run(self.config, budget=bad, dsn=UNAVAILABLE_LOCAL_DSN)
                self.assertEqual(ctx.exception.reason, 'invalid_run_budget')
                self.assertEqual(ctx.exception.code, 2)
                lock_spy.assert_not_called()
                journal_spy.assert_not_called()
                probe_spy.assert_not_called()
                rec_spy.assert_not_called()
                disp_spy.assert_not_called()

        # Held lock must not mask invalid_run_budget with observer_already_running (code 4).
        with bw.lifetime_lock(self.config):
            with self.assertRaises(bw.Refusal) as ctx:
                bw.run(self.config, budget=float('nan'), dsn=UNAVAILABLE_LOCAL_DSN)
            self.assertEqual(ctx.exception.reason, 'invalid_run_budget')
            self.assertEqual(ctx.exception.code, 2)

        uninit_dir = self.root / 'uninit-budget'
        uninit_dir.mkdir()
        uninit_cfg = _make_config(uninit_dir)
        with self.assertRaises(bw.Refusal) as ctx:
            bw.run(uninit_cfg, budget=0, dsn=UNAVAILABLE_LOCAL_DSN)
        self.assertEqual(ctx.exception.reason, 'invalid_run_budget')
        self.assertEqual(ctx.exception.code, 2)
        self.assertEqual(list(uninit_dir.iterdir()), [])

        self.assertEqual(self._export_state(), before_export)
        self.assertEqual(journal_path.read_bytes(), before_bytes)

    def test_invalid_bounds_with_changed_config_do_not_poison_materialize(self):
        bw.initialize(self.config)
        with mock.patch.object(bw, 'probe', side_effect=_fake_probe):
            bw.run(self.config, samples=1, dsn=UNAVAILABLE_LOCAL_DSN)
        before_export = self._export_state()
        self.assertEqual(len(before_export['runs']), 1)
        self.assertEqual(len(before_export['observations']), 1)

        changed_config = _make_config(self.state_dir, generation='fictional-gen-3131-v2', enabled=False)
        for kwargs, expected_reason in (
            (dict(samples=0), 'invalid_sample_bound'),
            (dict(samples=-5), 'invalid_sample_bound'),
            (dict(samples=False), 'invalid_sample_bound'),
            (dict(budget=0), 'invalid_run_budget'),
            (dict(budget=-1), 'invalid_run_budget'),
            (dict(budget=float('nan')), 'invalid_run_budget'),
        ):
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(bw.Refusal) as ctx:
                    bw.run(changed_config, dsn=UNAVAILABLE_LOCAL_DSN, **kwargs)
                self.assertEqual(ctx.exception.reason, expected_reason)

        after_export = self._export_state()
        self.assertEqual(after_export, before_export)
        self.assertFalse(any(e['kind'] == 'config_change' for e in after_export['events']))

    def test_valid_samples_and_budget_succeed_cleanly(self):
        bw.initialize(self.config)
        with mock.patch.object(bw, 'probe', side_effect=_fake_probe):
            bw.run(self.config, samples=1, dsn=UNAVAILABLE_LOCAL_DSN)
            bw.run(self.config, samples=1, budget=1, dsn=UNAVAILABLE_LOCAL_DSN)
            bw.run(self.config, samples=1, budget=0.5, dsn=UNAVAILABLE_LOCAL_DSN)
            bw.run(self.config, samples=None, budget=0.05, dsn=UNAVAILABLE_LOCAL_DSN)

        exported = self._export_state()
        self.assertEqual(len(exported['runs']), 4)
        self.assertTrue(all('ended_at' in r for r in exported['runs']))
        self.assertGreaterEqual(len(exported['observations']), 4)

        # Both samples=None and budget=None are valid (unbounded run until interrupted).
        calls = 0

        def _interrupt_after_first(_config, _dsn):
            nonlocal calls
            calls += 1
            if calls == 1:
                return _fake_probe(_config, _dsn)
            raise KeyboardInterrupt

        with mock.patch.object(bw, 'probe', side_effect=_interrupt_after_first):
            with self.assertRaises(KeyboardInterrupt):
                bw.run(self.config, samples=None, budget=None, dsn=UNAVAILABLE_LOCAL_DSN)
        self.assertEqual(calls, 2)

    def test_cli_main_consistency_for_invalid_and_valid_bounds(self):
        config_path = self.root / 'config.json'
        config_path.write_text(json.dumps(_raw_config(self.state_dir)))
        bw.initialize(self.config)
        before_export = self._export_state()

        cli_cases = [
            (['run', '--config', str(config_path), '--samples', '0'], 'invalid_sample_bound'),
            (['run', '--config', str(config_path), '--samples', '-3'], 'invalid_sample_bound'),
            (['run', '--config', str(config_path), '--run-budget', '0'], 'invalid_run_budget'),
            (['run', '--config', str(config_path), '--run-budget', '-1'], 'invalid_run_budget'),
            (['run', '--config', str(config_path), '--run-budget', 'nan'], 'invalid_run_budget'),
            (['run', '--config', str(config_path), '--run-budget', 'inf'], 'invalid_run_budget'),
        ]
        for argv, expected_reason in cli_cases:
            with self.subTest(argv=argv):
                stderr = io.StringIO()
                with (
                    mock.patch.dict(os.environ, {'BEAT_WATCH_DSN': UNAVAILABLE_LOCAL_DSN}, clear=False),
                    mock.patch.object(bw.sys, 'stderr', stderr),
                ):
                    code = bw.main(argv)
                self.assertEqual(code, 2)
                self.assertEqual(stderr.getvalue(), f'beat_watch: {expected_reason}\n')

        self.assertEqual(self._export_state(), before_export)

        stderr = io.StringIO()
        with (
            mock.patch.dict(os.environ, {'BEAT_WATCH_DSN': UNAVAILABLE_LOCAL_DSN}, clear=False),
            mock.patch.object(bw.sys, 'stderr', stderr),
            mock.patch.object(bw, 'probe', side_effect=_fake_probe),
        ):
            code = bw.main(['run', '--config', str(config_path), '--once'])
        self.assertEqual(code, 0, stderr.getvalue())
        self.assertEqual(stderr.getvalue(), '')
        exported = self._export_state()
        self.assertEqual(len(exported['runs']), 1)
        self.assertEqual(len(exported['observations']), 1)


if __name__ == '__main__':
    unittest.main()
