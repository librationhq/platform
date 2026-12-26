"""Adversarial attack witness for PR #3790 Round 1 (head ab31cb8e7779).

Covers three blocking defects introduced by PR #3790:
- B1 (REVIEW.md:112 test weakening): BeatWatchProcesses.test_continued_real_beats_do_not_open_stale_episode
  raises policy.stale_seconds from 2.5 to 8.0 while leaving watcher --run-budget at 5, so
  run_budget (5s) < stale_seconds (8.0s). The watcher always exits before stale_seconds can elapse,
  passing vacuously with 0 episodes even when beats stop after beat 1 or stale reset is broken.
  Since that test moves the database's clock instead of waiting, what it observes is the sum of
  those steps, and its --run-budget only ends a hang; the witness holds the steps to the bound.
- B2 (cleanup timeout / leaked receiver process): BeatWatchProcesses.test_real_stopped_worker_receipt_recovery_restart_second_episode
  raises receiver budget from 20s to 45s while ProcessFixture.close_children() still calls
  p.communicate(timeout=45) without signaling surviving receivers. Because beat_watch_receiver.py
  starts its 45s deadline after Python startup, SQLite init, and bind(), any early test failure
  hits subprocess.TimeoutExpired in close_children(), leaving the receiver alive and r.sock open.
- B3 (signal handler lifetime / orphaned socket): beat_watch_receiver.serve() installs SIGINT/SIGTERM
  handlers only after sock.bind() has already published the socket file (polled by callers as
  readiness) and restores SIG_DFL in the inner finally before sock.close()/path.unlink()/conn.close()
  run in the outer finally, so SIGTERM arriving right after bind or during teardown kills the
  process with -15 and orphans the Unix socket on disk.

Fictional local fixture data only; dual-Python (3.14 full venv + 3.12 stdlib) compatible.
"""
from __future__ import annotations

import ast
from datetime import datetime, timezone
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from packages.spine.operations import alert_port
from packages.spine.tests import beat_watch_receiver as bwr

REPO_ROOT = Path(bwr.__file__).resolve().parents[3]
TEST_BEAT_WATCH = REPO_ROOT / 'packages' / 'spine' / 'tests' / 'test_beat_watch.py'
HAS_PSYCOPG = importlib.util.find_spec('psycopg') is not None


def _const_number(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return node.value
    return None


def _extract_fixture_policy_defaults(tree: ast.AST) -> dict[str, float]:
    defaults: dict[str, float] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == 'fixture_config':
            for sub in ast.walk(node):
                if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Name) and sub.func.id == 'dict':
                    for kw in sub.keywords:
                        val = _const_number(kw.value)
                        if kw.arg in ('stale_seconds', 'corroboration_seconds') and val is not None:
                            defaults[kw.arg] = float(val)
    return defaults


def _find_method(tree: ast.AST, class_name: str, method_name: str) -> ast.FunctionDef:
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            for item in node.body:
                if isinstance(item, ast.FunctionDef) and item.name == method_name:
                    return item
    raise AssertionError(f'{class_name}.{method_name} not found in {TEST_BEAT_WATCH}')


def _extract_continued_beats_params(tree: ast.AST) -> tuple[float, float, float | None, list[float]]:
    defaults = _extract_fixture_policy_defaults(tree)
    stale_seconds = defaults['stale_seconds']
    corroboration_seconds = defaults['corroboration_seconds']
    run_budget: float | None = None
    clock_steps: list[float] = []  # the database clock's steps, one entry for each time round a loop
    method = _find_method(tree, 'BeatWatchProcesses', 'test_continued_real_beats_do_not_open_stale_episode')
    for stmt in method.body:
        times = 1
        if isinstance(stmt, ast.For) and isinstance(stmt.iter, ast.Call) and ast.unparse(stmt.iter.func) == 'range':
            times = int(_const_number(stmt.iter.args[-1]) or 0)
        steps = [_const_number(sub.args[0]) for sub in ast.walk(stmt)
                 if isinstance(sub, ast.Call) and ast.unparse(sub.func) == 'db_util.step_clock']
        clock_steps += [float(step) for step in steps] * times
    for sub in ast.walk(method):
        if isinstance(sub, ast.Assign) and len(sub.targets) == 1:
            target = sub.targets[0]
            if isinstance(target, ast.Subscript) and isinstance(target.slice, ast.Constant):
                val = _const_number(sub.value)
                if target.slice.value == 'stale_seconds' and val is not None:
                    stale_seconds = float(val)
                elif target.slice.value == 'corroboration_seconds' and val is not None:
                    corroboration_seconds = float(val)
        if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute) and sub.func.attr == 'spawn':
            const_args = [a.value if isinstance(a, ast.Constant) else None for a in sub.args]
            if '--run-budget' in const_args:
                idx = const_args.index('--run-budget')
                if idx + 1 < len(sub.args):
                    val = _const_number(sub.args[idx + 1])
                    if val is not None:
                        run_budget = float(val)
    return stale_seconds, corroboration_seconds, run_budget, clock_steps


def _extract_receiver_and_cleanup_timeouts(tree: ast.AST) -> tuple[float, float | None, bool]:
    primary = _find_method(tree, 'BeatWatchProcesses', 'test_real_stopped_worker_receipt_recovery_restart_second_episode')
    receiver_budget = 22.0
    for sub in ast.walk(primary):
        if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute) and sub.func.attr == 'receiver':
            if sub.args:
                val = _const_number(sub.args[0])
                if val is not None:
                    receiver_budget = float(val)
            for kw in sub.keywords:
                if kw.arg == 'seconds':
                    val = _const_number(kw.value)
                    if val is not None:
                        receiver_budget = float(val)

    close_fn = _find_method(tree, 'ProcessFixture', 'close_children')
    cleanup_timeout: float | None = None
    signals_or_finishes = False
    for sub in ast.walk(close_fn):
        if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute):
            if sub.func.attr == 'communicate':
                for kw in sub.keywords:
                    if kw.arg == 'timeout':
                        val = _const_number(kw.value)
                        if val is not None:
                            cleanup_timeout = float(val)
            if sub.func.attr in ('send_signal', 'terminate', 'kill', 'touch'):
                signals_or_finishes = True
    return receiver_budget, cleanup_timeout, signals_or_finishes


class PR3790AttackWitness(unittest.TestCase):
    def test_B1_continued_beats_budget_exceeds_stale_seconds_and_catches_stopped_beats(self):
        """B1 (REVIEW.md:112): test_continued_real_beats_do_not_open_stale_episode must
        observe past stale_seconds + corroboration_seconds so that a stopped worker or
        broken stale-reset check actually opens a stale episode instead of passing vacuously."""
        tree = ast.parse(TEST_BEAT_WATCH.read_text(encoding='utf-8'), filename=str(TEST_BEAT_WATCH))
        stale_seconds, corroboration_seconds, run_budget, clock_steps = _extract_continued_beats_params(tree)

        if run_budget is None:
            return  # State-driven teardown without a tight fixed budget is not truncated.
        observed = sum(clock_steps) or run_budget

        if HAS_PSYCOPG:
            from packages.spine.operations import beat_watch as bw
            from packages.spine.tests import test_beat_watch as tbw

            with tempfile.TemporaryDirectory(prefix='bw3790-b1-') as td_str:
                td = Path(td_str)
                raw = tbw.fixture_config(td, '/fictional/r.sock')
                raw['policy']['stale_seconds'] = stale_seconds
                raw['policy']['corroboration_seconds'] = corroboration_seconds
                raw['policy']['poll_seconds'] = 0.001
                cfg_path = td / 'config.json'
                cfg_path.write_text(json.dumps(raw), encoding='utf-8')
                cfg = bw.load_config(cfg_path)
                bw.initialize(cfg)

                # A hundred looks on a counted clock: over the run budget, or a
                # tenth of a second apart with the test's own clock steps between.
                looks, seconds = [], 0.1 if clock_steps else run_budget / 100
                base_epoch = 1767225600.0

                def stopped_after_first_advance(_config, _dsn):
                    looks.append(1)
                    now_m = 1000.0 + len(looks) * seconds
                    # One single beat advance at the third look (sets progress=True), then beats
                    # STOP, and the database's clock makes its steps, one before each further look.
                    dt = len(looks) * seconds + sum(clock_steps[:max(0, len(looks) - 3)])
                    mark_dt = 0.0 if len(looks) < 3 else 3 * seconds
                    now_iso = datetime.fromtimestamp(base_epoch + dt, timezone.utc).isoformat()
                    mark_iso = datetime.fromtimestamp(base_epoch + mark_dt, timezone.utc).isoformat()
                    return dict(
                        outcome='read',
                        observed_tenant_id=cfg.tenant_id,
                        mark=mark_iso,
                        db_time=now_iso,
                        wall_started_at=now_iso,
                        mono_start=now_m,
                        mono_end=now_m + 0.001,
                    )

                class NoopPort:
                    def submit(self, _message):
                        return alert_port.Outcome('unknown', 'fictional_probe')

                with (
                    mock.patch.object(bw, 'probe', side_effect=stopped_after_first_advance),
                    mock.patch.object(bw, 'FictionalLocalPort', return_value=NoopPort()),
                    mock.patch.object(bw, 'alarm', lambda *_a, **_kw: None),
                    mock.patch.object(bw, 'end_mark', lambda *_a, **_kw: None),
                ):
                    bw.run(cfg, samples=100, dsn=tbw.UNAVAILABLE_LOCAL_DSN)

                journal = bw.Journal(cfg, readonly=True)
                try:
                    artifact = journal.export()
                finally:
                    journal.close()

                has_progress = any(o['decision']['progress'] for o in artifact['observations'])
                self.assertTrue(has_progress, 'probe failed to record initial beat progress')
                self.assertGreaterEqual(
                    len(artifact['episodes']),
                    1,
                    f'test_continued_real_beats_do_not_open_stale_episode weakened: '
                    f'observed={observed}s < stale_seconds={stale_seconds}s '
                    f'(corroboration={corroboration_seconds}s) produced 0 episodes '
                    f'over {len(artifact["observations"])} observations even though '
                    f'beats stopped after beat 1',
                )

        self.assertGreater(
            observed,
            stale_seconds + corroboration_seconds,
            f'test_continued_real_beats_do_not_open_stale_episode weakened: '
            f'its clock steps or --run-budget ({observed}s) <= stale_seconds ({stale_seconds}s) + '
            f'corroboration_seconds ({corroboration_seconds}s), so the watcher exits '
            f'before staleness can ever be reached',
        )

    def test_B2_receiver_backstop_budget_fits_within_close_children_cleanup_timeout(self):
        """B2: ProcessFixture.close_children() must cleanly reap the receiver spawned by
        test_real_stopped_worker_receipt_recovery_restart_second_episode on early test
        failure instead of raising subprocess.TimeoutExpired and leaking the live process."""
        tree = ast.parse(TEST_BEAT_WATCH.read_text(encoding='utf-8'), filename=str(TEST_BEAT_WATCH))
        receiver_budget, cleanup_timeout, signals_or_finishes = _extract_receiver_and_cleanup_timeouts(tree)

        if signals_or_finishes or cleanup_timeout is None:
            return  # Cleanup explicitly terminates/finishes surviving receivers or has no tight cap.

        with tempfile.TemporaryDirectory(prefix='bw3790-b2-') as td_str:
            td = Path(td_str)
            sock_rel = 'r.sock'
            state_path = td / 'receiver.sqlite'
            env = dict(os.environ, PYTHONPATH=str(REPO_ROOT), PYTHONDONTWRITEBYTECODE='1')
            cmd = [
                sys.executable, '-B', '-m', 'packages.spine.tests.beat_watch_receiver',
                'serve', '--state', str(state_path), '--socket', sock_rel,
                '--receiver-id', 'fictional-receiver4650',
                '--budget', str(receiver_budget), '--refuse-first', '1',
            ]
            proc = subprocess.Popen(
                cmd, cwd=str(td), env=env,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            )
            timed_out = False
            still_alive = False
            sock_left = False
            try:
                proc.communicate(timeout=cleanup_timeout)
            except subprocess.TimeoutExpired:
                timed_out = True
                still_alive = proc.poll() is None
                sock_left = (td / sock_rel).exists()
            finally:
                if proc.poll() is None:
                    proc.send_signal(signal.SIGINT)
                    try:
                        proc.communicate(timeout=10)
                    except subprocess.TimeoutExpired:
                        proc.kill()
                        proc.communicate(timeout=5)
                elif proc.stdout is not None:
                    proc.stdout.close()
                if proc.stderr is not None and not proc.stderr.closed:
                    proc.stderr.close()

            self.assertFalse(
                timed_out,
                f'ProcessFixture.close_children() communicate(timeout={cleanup_timeout}) '
                f'timed out on beat_watch_receiver --budget {receiver_budget} '
                f'(still_alive={still_alive}, sock_still_exists={sock_left})',
            )

    def test_B3_receiver_handles_sigterm_post_bind_and_during_teardown_without_leaking_socket(self):
        """B3: beat_watch_receiver.serve() must install SIGINT/SIGTERM handlers before
        sock.bind() publishes the socket path and restore them only after sock.close(),
        path.unlink(), and conn.close() complete."""
        cases = (
            (
                'sigterm_right_after_bind_before_loop',
                'class HookSock(real_sock):\n'
                '    def listen(self, *a, **kw):\n'
                '        res = super().listen(*a, **kw)\n'
                '        os.kill(os.getpid(), signal.SIGTERM)\n'
                '        return res\n',
                10.0,
            ),
            (
                'sigterm_during_teardown_before_unlink',
                'class HookSock(real_sock):\n'
                '    def close(self):\n'
                '        os.kill(os.getpid(), signal.SIGTERM)\n'
                '        return super().close()\n',
                0.05,
            ),
        )
        for label, hook_cls, budget in cases:
            with self.subTest(case=label):
                with tempfile.TemporaryDirectory(prefix='bw3790-b3-') as td_str:
                    td = Path(td_str)
                    sock_rel = 'r.sock'
                    state_path = td / 'receiver.sqlite'
                    code = (
                        'import argparse, os, signal, socket, sys\n'
                        f'sys.path.insert(0, {str(REPO_ROOT)!r})\n'
                        'from packages.spine.tests import beat_watch_receiver as bwr\n'
                        'real_sock = socket.socket\n'
                        f'{hook_cls}'
                        'bwr.socket.socket = HookSock\n'
                        f'args = argparse.Namespace(socket={sock_rel!r}, state={str(state_path)!r}, '
                        f'receiver_id="fictional-b3", budget={budget!r}, finish_file=None, '
                        'refuse_first=0, page_delay=0)\n'
                        'bwr.serve(args)\n'
                    )
                    res = subprocess.run(
                        [sys.executable, '-B', '-W', 'error::DeprecationWarning',
                         '-W', 'error::ResourceWarning', '-c', code],
                        cwd=str(td), capture_output=True, text=True, timeout=120,
                    )
                    sock_orphaned = (td / sock_rel).exists()
                    (td / sock_rel).unlink(missing_ok=True)
                    self.assertEqual(
                        (res.returncode, sock_orphaned),
                        (0, False),
                        f'{label}: receiver exited {res.returncode} (sock_orphaned={sock_orphaned}, '
                        f'stderr={res.stderr!r})',
                    )


if __name__ == '__main__':
    unittest.main()
