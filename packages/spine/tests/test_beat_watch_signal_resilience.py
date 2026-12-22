"""Zero-DB + subprocess signal-resilience tests for beat_watch, worker, and receiver.

Verifies:
- `beat_watch._defer_sigint` uses process-wide Python signal handlers without
  mutating the thread signal mask (`SigBlk`) or leaking handlers under
  multithreaded `os.kill`.
- `SIGTERM` under `SIG_DFL` is deferred across `Journal.append()` even when
  background threads are live, completing the SQLite commit cleanly with no hot
  journal and terminating via `-SIGTERM`.
- Deferred `SIGINT` + `SIGTERM` replay in first-arrival order even when the
  first handler raises `KeyboardInterrupt` or the second is `SIG_DFL`.
- `SIG_IGN`, `None` dispositions, and non-main threads are untouched.
- Setup and restore exceptions still restore the remaining signal slot and
  replay any already-deferred signal.
- `worker._install_signal_handlers` unblocks inherited blocked `SIGTERM`/`SIGINT`
  only after installing `_handler`, handling both post-install kills and
  already-pending `pthread_kill` signals without terminating `-15`.
- `beat_watch_receiver.serve` unblocks inherited blocked `SIGTERM` and restores
  the prior signal mask on exit.

Fictional local fixture data only.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest import mock

from packages.spine.operations import beat_watch as bw

REPO_ROOT = Path(__file__).resolve().parents[3]


def _fictional_config(state_dir: Path) -> dict:
    return dict(
        observer_id='fictional-sigres-obs',
        tenant_id='00000000-0000-4000-8000-0000a1a0f099',
        configured_generation='fictional-gen-1',
        enabled=True,
        expected_since='2026-01-01T00:00:00+00:00',
        mode='observation_only',
        state_dir=str(state_dir),
        policy=dict(
            policy_id='fictional-sigres-v1',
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


def _run_python(code: str, *, cwd: Path = REPO_ROOT, timeout: float = 30.0) -> subprocess.CompletedProcess:
    env = dict(os.environ, PYTHONPATH=str(REPO_ROOT), PYTHONDONTWRITEBYTECODE='1')
    return subprocess.run(
        [
            sys.executable,
            '-B',
            '-W', 'error::DeprecationWarning',
            '-W', 'error::ResourceWarning',
            '-c', code,
        ],
        cwd=str(cwd),
        env=env,
        capture_output=True,
        text=True,
        timeout=timeout,
    )


class BeatWatchSignalResilienceTests(unittest.TestCase):
    def test_defer_sigint_never_mutates_sigblk_or_leaks_handler_under_multithreaded_os_kill(self):
        self.assertNotIn('pthread_sigmask', Path(bw.__file__).read_text(encoding='utf-8'))
        code = (
            'import os, signal, threading, time\n'
            'from packages.spine.operations import beat_watch as bw\n'
            'stop = threading.Event()\n'
            'bg_ready = threading.Event()\n'
            'bg_masks = []\n'
            'def bg():\n'
            '    bg_ready.set()\n'
            '    while not stop.is_set():\n'
            '        if hasattr(signal, "pthread_sigmask"):\n'
            '            bg_masks.append(signal.pthread_sigmask(signal.SIG_BLOCK, set()))\n'
            '        time.sleep(0.001)\n'
            't = threading.Thread(target=bg)\n'
            't.start()\n'
            'assert bg_ready.wait(timeout=5)\n'
            'seen = []\n'
            'def on_int(signum, _frame):\n'
            '    seen.append(signum)\n'
            'signal.signal(signal.SIGINT, on_int)\n'
            'init_term = signal.getsignal(signal.SIGTERM)\n'
            'has_mask = hasattr(signal, "pthread_sigmask")\n'
            'init_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set()) if has_mask else None\n'
            'try:\n'
            '    for i in range(200):\n'
            '        before = len(seen)\n'
            '        with bw._defer_sigint():\n'
            '            if has_mask:\n'
            '                assert signal.pthread_sigmask(signal.SIG_BLOCK, set()) == init_mask, f"mask mutated inside iter {i}"\n'
            '            os.kill(os.getpid(), signal.SIGINT)\n'
            '            assert len(seen) == before, f"SIGINT ran inside defer on iter {i}"\n'
            '        deadline = time.monotonic() + 2.0\n'
            '        while len(seen) == before and time.monotonic() < deadline:\n'
            '            time.sleep(0.001)\n'
            '        assert len(seen) == before + 1, f"SIGINT lost on iter {i}"\n'
            '        assert signal.getsignal(signal.SIGINT) is on_int, f"SIGINT handler leaked on iter {i}"\n'
            '        assert signal.getsignal(signal.SIGTERM) == init_term, f"SIGTERM handler leaked on iter {i}"\n'
            '        if has_mask:\n'
            '            assert signal.pthread_sigmask(signal.SIG_BLOCK, set()) == init_mask, f"mask mutated after iter {i}"\n'
            'finally:\n'
            '    stop.set()\n'
            '    t.join(timeout=5)\n'
            'if has_mask:\n'
            '    assert all(m == init_mask for m in bg_masks), "background thread mask changed"\n'
            'assert len(seen) == 200\n'
        )
        proc = _run_python(code)
        self.assertEqual(
            proc.returncode,
            0,
            f'expected exit 0, got {proc.returncode}; stdout={proc.stdout!r}; stderr={proc.stderr!r}',
        )

    def test_defer_sigint_sigterm_sigdfl_defers_across_journal_append_including_multithreaded(self):
        with tempfile.TemporaryDirectory(prefix='bw-sigres-term-') as td_str:
            td = Path(td_str)
            cfg_path = td / 'config.json'
            cfg_path.write_text(json.dumps(_fictional_config(td)), encoding='utf-8')
            cfg = bw.load_config(cfg_path)
            bw.initialize(cfg)
            after_marker = td / 'after_append.marker'

            code = (
                'import os, pathlib, signal, threading, time\n'
                'from packages.spine.operations import beat_watch as bw\n'
                'signal.signal(signal.SIGTERM, signal.SIG_DFL)\n'
                'stop = threading.Event()\n'
                'ready = threading.Barrier(5)\n'
                'def spinner():\n'
                '    ready.wait(timeout=5)\n'
                '    while not stop.is_set():\n'
                '        time.sleep(0.002)\n'
                'threads = [threading.Thread(target=spinner, daemon=True) for _ in range(4)]\n'
                'for t in threads:\n'
                '    t.start()\n'
                'ready.wait(timeout=5)\n'
                f'cfg = bw.load_config({str(cfg_path)!r})\n'
                'j = bw.Journal(cfg)\n'
                'real = j.conn\n'
                'class SigTermConn:\n'
                '    def __getattr__(self, name):\n'
                '        return getattr(real, name)\n'
                '    def execute(self, sql, *args):\n'
                '        res = real.execute(sql, *args)\n'
                '        if sql.startswith("INSERT"):\n'
                '            os.kill(os.getpid(), signal.SIGTERM)\n'
                '            time.sleep(0.05)\n'
                '        return res\n'
                'j.conn = SigTermConn()\n'
                'try:\n'
                '    j.append([("run_start", {"run_id": "run-mt-sigterm", "config": cfg.snapshot()})])\n'
                f'    pathlib.Path({str(after_marker)!r}).write_text("reached", encoding="utf-8")\n'
                'finally:\n'
                '    stop.set()\n'
                '    j.close()\n'
            )
            proc = _run_python(code)
            self.assertEqual(
                proc.returncode,
                -signal.SIGTERM,
                f'expected -SIGTERM ({-signal.SIGTERM}), got {proc.returncode}; stderr={proc.stderr!r}',
            )
            self.assertFalse(after_marker.exists(), 'code after Journal.append() ran despite deferred SIGTERM')
            self.assertFalse(
                (td / 'journal.sqlite-journal').exists(),
                'multithreaded SIGTERM left a SQLite hot journal behind',
            )
            ro = bw.Journal(cfg, readonly=True)
            try:
                exported = ro.export()
            finally:
                ro.close()
            self.assertEqual([r['run_id'] for r in exported['runs']], ['run-mt-sigterm'])

    def test_defer_sigint_replays_both_sigint_and_sigterm_in_arrival_order(self):
        orig_int = signal.getsignal(signal.SIGINT)
        orig_term = signal.getsignal(signal.SIGTERM)
        try:
            with self.subTest(case='sigint_keyboardinterrupt_plus_custom_sigterm'):
                order = []

                def on_term(signum, _frame):
                    order.append(signum)

                signal.signal(signal.SIGINT, signal.default_int_handler)
                signal.signal(signal.SIGTERM, on_term)
                with self.assertRaises(KeyboardInterrupt):
                    with bw._defer_sigint():
                        signal.raise_signal(signal.SIGINT)
                        signal.raise_signal(signal.SIGTERM)
                        self.assertEqual(order, [])
                self.assertEqual(order, [signal.SIGTERM])
                self.assertIs(signal.getsignal(signal.SIGINT), signal.default_int_handler)
                self.assertIs(signal.getsignal(signal.SIGTERM), on_term)

            with self.subTest(case='custom_handlers_preserve_first_arrival_order_and_dedupe'):
                for seq, expected in (
                    ((signal.SIGINT, signal.SIGTERM, signal.SIGINT), [signal.SIGINT, signal.SIGTERM]),
                    ((signal.SIGTERM, signal.SIGINT, signal.SIGTERM), [signal.SIGTERM, signal.SIGINT]),
                ):
                    order = []

                    def record(signum, _frame):
                        order.append(signum)

                    signal.signal(signal.SIGINT, record)
                    signal.signal(signal.SIGTERM, record)
                    with bw._defer_sigint():
                        for sig in seq:
                            signal.raise_signal(sig)
                        self.assertEqual(order, [])
                    self.assertEqual(order, expected)
                    self.assertIs(signal.getsignal(signal.SIGINT), record)
                    self.assertIs(signal.getsignal(signal.SIGTERM), record)
        finally:
            signal.signal(signal.SIGINT, orig_int)
            signal.signal(signal.SIGTERM, orig_term)

        with self.subTest(case='subprocess_sigint_plus_sigterm_sigdfl_exits_sigterm'):
            code = (
                'import signal, sys\n'
                'from packages.spine.operations import beat_watch as bw\n'
                'signal.signal(signal.SIGINT, signal.default_int_handler)\n'
                'signal.signal(signal.SIGTERM, signal.SIG_DFL)\n'
                'try:\n'
                '    with bw._defer_sigint():\n'
                '        signal.raise_signal(signal.SIGINT)\n'
                '        signal.raise_signal(signal.SIGTERM)\n'
                'except KeyboardInterrupt:\n'
                '    sys.exit(42)\n'
                'sys.exit(41)\n'
            )
            proc = _run_python(code)
            self.assertEqual(
                proc.returncode,
                -signal.SIGTERM,
                f'expected -SIGTERM ({-signal.SIGTERM}), got {proc.returncode}; stderr={proc.stderr!r}',
            )

    def test_defer_sigint_respects_sig_ign_and_non_main_thread(self):
        orig_int = signal.getsignal(signal.SIGINT)
        orig_term = signal.getsignal(signal.SIGTERM)
        try:
            with self.subTest(case='both_sig_ign'):
                signal.signal(signal.SIGINT, signal.SIG_IGN)
                signal.signal(signal.SIGTERM, signal.SIG_IGN)
                with bw._defer_sigint():
                    self.assertEqual(signal.getsignal(signal.SIGINT), signal.SIG_IGN)
                    self.assertEqual(signal.getsignal(signal.SIGTERM), signal.SIG_IGN)
                    signal.raise_signal(signal.SIGINT)
                    signal.raise_signal(signal.SIGTERM)
                self.assertEqual(signal.getsignal(signal.SIGINT), signal.SIG_IGN)
                self.assertEqual(signal.getsignal(signal.SIGTERM), signal.SIG_IGN)

            with self.subTest(case='mixed_sig_ign_and_callable'):
                seen = []

                def on_term(signum, _frame):
                    seen.append(signum)

                signal.signal(signal.SIGINT, signal.SIG_IGN)
                signal.signal(signal.SIGTERM, on_term)
                with bw._defer_sigint():
                    self.assertEqual(signal.getsignal(signal.SIGINT), signal.SIG_IGN)
                    self.assertIsNot(signal.getsignal(signal.SIGTERM), on_term)
                    signal.raise_signal(signal.SIGINT)
                    signal.raise_signal(signal.SIGTERM)
                    self.assertEqual(seen, [])
                self.assertEqual(seen, [signal.SIGTERM])
                self.assertEqual(signal.getsignal(signal.SIGINT), signal.SIG_IGN)
                self.assertIs(signal.getsignal(signal.SIGTERM), on_term)

            with self.subTest(case='none_disposition_untouched'):
                with (
                    mock.patch.object(bw.signal, 'getsignal', return_value=None),
                    mock.patch.object(bw.signal, 'signal') as signal_mock,
                ):
                    with bw._defer_sigint():
                        pass
                signal_mock.assert_not_called()

            with self.subTest(case='non_main_thread_noop'):
                def marker(_signum, _frame):
                    pass

                signal.signal(signal.SIGINT, marker)
                signal.signal(signal.SIGTERM, marker)
                observed = []
                err = []

                def worker_thread():
                    try:
                        with bw._defer_sigint():
                            observed.append((
                                signal.getsignal(signal.SIGINT),
                                signal.getsignal(signal.SIGTERM),
                            ))
                    except BaseException as exc:  # pragma: no cover
                        err.append(exc)

                t = threading.Thread(target=worker_thread)
                t.start()
                t.join(timeout=5)
                self.assertEqual(err, [])
                self.assertEqual(observed, [(marker, marker)])
                self.assertIs(signal.getsignal(signal.SIGINT), marker)
                self.assertIs(signal.getsignal(signal.SIGTERM), marker)
        finally:
            signal.signal(signal.SIGINT, orig_int)
            signal.signal(signal.SIGTERM, orig_term)

    def test_defer_sigint_restores_remaining_handler_on_setup_and_restore_exceptions(self):
        orig_int = signal.getsignal(signal.SIGINT)
        orig_term = signal.getsignal(signal.SIGTERM)
        real_signal = signal.signal
        try:
            with self.subTest(case='setup_exception_restores_slot0_and_replays_without_clobbering_slot1'):
                seen = []

                def h_int(signum, _frame):
                    seen.append(('int', signum))

                def h_term(signum, _frame):
                    seen.append(('term', signum))

                real_signal(signal.SIGINT, h_int)
                real_signal(signal.SIGTERM, h_term)
                calls = []

                def flaky_setup_signal(sig, handler):
                    calls.append((sig, handler))
                    if sig == signal.SIGTERM and handler is not h_term:
                        # Deliver SIGINT after slot 0 installed and before slot 1 fails.
                        signal.raise_signal(signal.SIGINT)
                        raise RuntimeError('setup_boom_slot1')
                    return real_signal(sig, handler)

                with mock.patch.object(bw.signal, 'signal', side_effect=flaky_setup_signal):
                    with self.assertRaisesRegex(RuntimeError, 'setup_boom_slot1'):
                        with bw._defer_sigint():
                            self.fail('body must not run when setup fails')

                self.assertIs(signal.getsignal(signal.SIGINT), h_int)
                self.assertIs(signal.getsignal(signal.SIGTERM), h_term)
                self.assertEqual(seen, [('int', signal.SIGINT)])
                # Slot 1 was never installed, so restore must not have called signal(SIGTERM, h_term).
                self.assertNotIn((signal.SIGTERM, h_term), calls)

            with self.subTest(case='restore_exception_on_slot1_still_restores_slot0_and_replays'):
                seen = []

                def h_int(signum, _frame):
                    seen.append(('int', signum))

                def h_term(signum, _frame):
                    seen.append(('term', signum))

                real_signal(signal.SIGINT, h_int)
                real_signal(signal.SIGTERM, h_term)

                def flaky_restore_signal(sig, handler):
                    if sig == signal.SIGTERM and handler is h_term:
                        raise RuntimeError('restore_boom_slot1')
                    return real_signal(sig, handler)

                try:
                    with mock.patch.object(bw.signal, 'signal', side_effect=flaky_restore_signal):
                        with self.assertRaisesRegex(RuntimeError, 'restore_boom_slot1'):
                            with bw._defer_sigint():
                                signal.raise_signal(signal.SIGINT)
                    self.assertIs(signal.getsignal(signal.SIGINT), h_int)
                    self.assertEqual(seen, [('int', signal.SIGINT)])
                finally:
                    real_signal(signal.SIGTERM, h_term)
        finally:
            real_signal(signal.SIGINT, orig_int)
            real_signal(signal.SIGTERM, orig_term)

    @unittest.skipUnless(hasattr(signal, 'pthread_sigmask'), 'requires POSIX pthread_sigmask')
    def test_worker_install_signal_handlers_unblocks_inherited_sigterm_and_sigint(self):
        cases = (
            (
                'blocked_then_os_kill_sigterm',
                'import os, signal\n'
                'from packages.spine import worker\n'
                'signal.signal(signal.SIGTERM, signal.SIG_DFL)\n'
                'signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGTERM, signal.SIGINT})\n'
                'worker._install_signal_handlers()\n'
                'mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n'
                'assert signal.SIGTERM not in mask and signal.SIGINT not in mask, mask\n'
                'assert not worker._stop_requested()\n'
                'os.kill(os.getpid(), signal.SIGTERM)\n'
                'assert worker._stop_requested() is True\n',
            ),
            (
                'blocked_then_os_kill_sigint',
                'import os, signal\n'
                'from packages.spine import worker\n'
                'signal.signal(signal.SIGINT, signal.default_int_handler)\n'
                'signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGTERM, signal.SIGINT})\n'
                'worker._install_signal_handlers()\n'
                'mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n'
                'assert signal.SIGTERM not in mask and signal.SIGINT not in mask, mask\n'
                'assert not worker._stop_requested()\n'
                'os.kill(os.getpid(), signal.SIGINT)\n'
                'assert worker._stop_requested() is True\n',
            ),
            (
                'blocked_with_pending_pthread_kill_sigterm_before_install',
                'import signal, threading\n'
                'from packages.spine import worker\n'
                'signal.signal(signal.SIGTERM, signal.SIG_DFL)\n'
                'signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGTERM, signal.SIGINT})\n'
                'signal.pthread_kill(threading.get_ident(), signal.SIGTERM)\n'
                'worker._install_signal_handlers()\n'
                'mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n'
                'assert signal.SIGTERM not in mask and signal.SIGINT not in mask, mask\n'
                'assert worker._stop_requested() is True\n',
            ),
            (
                'blocked_with_pending_pthread_kill_sigint_before_install',
                'import signal, threading\n'
                'from packages.spine import worker\n'
                'signal.signal(signal.SIGINT, signal.default_int_handler)\n'
                'signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGTERM, signal.SIGINT})\n'
                'signal.pthread_kill(threading.get_ident(), signal.SIGINT)\n'
                'worker._install_signal_handlers()\n'
                'mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n'
                'assert signal.SIGTERM not in mask and signal.SIGINT not in mask, mask\n'
                'assert worker._stop_requested() is True\n',
            ),
        )
        for label, code in cases:
            with self.subTest(case=label):
                proc = _run_python(code)
                self.assertEqual(
                    proc.returncode,
                    0,
                    f'{label}: expected exit 0, got {proc.returncode}; '
                    f'stdout={proc.stdout!r}; stderr={proc.stderr!r}',
                )

    @unittest.skipUnless(hasattr(signal, 'pthread_sigmask'), 'requires POSIX pthread_sigmask')
    def test_beat_watch_receiver_unblocks_inherited_sigterm_and_restores_mask(self):
        with tempfile.TemporaryDirectory(prefix='bw-sigres-recv-') as td_str:
            td = Path(td_str)
            sock_rel = 'r.sock'
            state_path = td / 'receiver.sqlite'
            code = (
                'import argparse, os, signal, socket\n'
                'from packages.spine.tests import beat_watch_receiver as bwr\n'
                'signal.signal(signal.SIGTERM, signal.SIG_DFL)\n'
                'signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGTERM})\n'
                'real_sock = socket.socket\n'
                'class HookSock(real_sock):\n'
                '    def listen(self, *a, **kw):\n'
                '        res = super().listen(*a, **kw)\n'
                '        mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n'
                '        assert signal.SIGTERM not in mask, mask\n'
                '        os.kill(os.getpid(), signal.SIGTERM)\n'
                '        return res\n'
                'bwr.socket.socket = HookSock\n'
                f'args = argparse.Namespace(socket={sock_rel!r}, state={str(state_path)!r}, '
                'receiver_id="fictional-sigres-recv", budget=10.0, finish_file=None, '
                'refuse_first=0, page_delay=0)\n'
                'bwr.serve(args)\n'
                'after_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n'
                'assert signal.SIGTERM in after_mask, after_mask\n'
            )
            proc = _run_python(code, cwd=td)
            self.assertEqual(
                proc.returncode,
                0,
                f'expected exit 0, got {proc.returncode}; stderr={proc.stderr!r}',
            )
            self.assertFalse((td / sock_rel).exists(), 'receiver leaked socket file')


if __name__ == '__main__':
    unittest.main()
