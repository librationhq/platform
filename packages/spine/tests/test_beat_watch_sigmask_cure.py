"""Zero-DB regression witnesses for beat_watch._defer_sigint signal-mask cleanup
and worker._install_signal_handlers unmasking of inherited SIGTERM/SIGINT.

Prevents the multi-threaded Linux race where a pending SIGINT delivered during
signal.signal() restoration inside _defer_sigint()'s finally block skipped
signal.pthread_sigmask(SIG_UNBLOCK, {SIGINT, SIGTERM}), leaving SigBlk=0x4002
permanently masked in the parent process and inherited by spawned workers.
"""
from __future__ import annotations

import os
import signal
import subprocess
import sys
import unittest
from unittest import mock

from packages.spine.operations import beat_watch as bw


class TestBeatWatchAndWorkerSignalMask(unittest.TestCase):
    @unittest.skipUnless(
        hasattr(signal, "pthread_sigmask"),
        "POSIX pthread_sigmask required",
    )
    def test_defer_sigint_unblocks_sigmask_even_when_handler_restore_raises_keyboard_interrupt(self):
        before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())
        self.assertFalse(
            before_mask & {signal.SIGINT, signal.SIGTERM},
            f"test entered with SIGINT/SIGTERM already masked: {before_mask}",
        )
        before_sigint = signal.getsignal(signal.SIGINT)
        before_sigterm = signal.getsignal(signal.SIGTERM)
        real_signal = signal.signal
        restore_calls = []

        def racing_signal(sig, handler):
            res = real_signal(sig, handler)
            if sig == signal.SIGINT and handler is before_sigint:
                restore_calls.append(sig)
                raise KeyboardInterrupt("simulated sibling-thread SIGINT delivery during restore")
            return res

        try:
            with mock.patch.object(signal, "signal", side_effect=racing_signal):
                with self.assertRaises(KeyboardInterrupt):
                    with bw._defer_sigint():
                        pass
            after_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())
            self.assertEqual(restore_calls, [signal.SIGINT])
            self.assertFalse(
                after_mask & {signal.SIGINT, signal.SIGTERM},
                f"_defer_sigint leaked blocked signals after KeyboardInterrupt: {after_mask}",
            )
            self.assertIs(signal.getsignal(signal.SIGINT), before_sigint)
            self.assertIs(signal.getsignal(signal.SIGTERM), before_sigterm)
        finally:
            signal.pthread_sigmask(signal.SIG_UNBLOCK, {signal.SIGINT, signal.SIGTERM})
            real_signal(signal.SIGINT, before_sigint)
            real_signal(signal.SIGTERM, before_sigterm)

    @unittest.skipUnless(
        hasattr(signal, "pthread_sigmask"),
        "POSIX pthread_sigmask required",
    )
    def test_defer_sigint_restores_all_captured_handlers_and_unblocks_when_first_restore_raises(self):
        before_sigint = signal.getsignal(signal.SIGINT)
        before_sigterm = signal.getsignal(signal.SIGTERM)
        real_signal = signal.signal

        def dummy_term(_signum, _frame):
            return None

        real_signal(signal.SIGTERM, dummy_term)
        try:
            def racing_signal(sig, handler):
                res = real_signal(sig, handler)
                if sig == signal.SIGINT and handler is before_sigint:
                    raise KeyboardInterrupt("first restore interrupted")
                return res

            with mock.patch.object(signal, "signal", side_effect=racing_signal):
                with self.assertRaises(KeyboardInterrupt):
                    with bw._defer_sigint():
                        pass

            after_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())
            self.assertFalse(
                after_mask & {signal.SIGINT, signal.SIGTERM},
                f"leaked blocked signals: {after_mask}",
            )
            self.assertIs(signal.getsignal(signal.SIGINT), before_sigint)
            self.assertIs(signal.getsignal(signal.SIGTERM), dummy_term)
        finally:
            signal.pthread_sigmask(signal.SIG_UNBLOCK, {signal.SIGINT, signal.SIGTERM})
            real_signal(signal.SIGINT, before_sigint)
            real_signal(signal.SIGTERM, before_sigterm)

    @unittest.skipUnless(
        hasattr(signal, "pthread_sigmask"),
        "POSIX pthread_sigmask required",
    )
    def test_worker_install_signal_handlers_unblocks_inherited_sigterm_and_sigint(self):
        script = (
            "import os, signal, time\n"
            "from packages.spine import worker\n"
            "worker._install_signal_handlers()\n"
            "mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "assert not (mask & {signal.SIGTERM, signal.SIGINT}), f'still blocked: {mask}'\n"
            "os.kill(os.getpid(), signal.SIGTERM)\n"
            "assert worker._stop_requested(), 'SIGTERM handler did not run after unmask'\n"
            "print('UNMASKED_AND_HONORED')\n"
        )
        # Spawn child with SIGTERM and SIGINT explicitly blocked in inherited SigBlk.
        before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGTERM, signal.SIGINT})
        try:
            proc = subprocess.run(
                [sys.executable, "-B", "-c", script],
                capture_output=True,
                text=True,
                timeout=15,
                check=False,
            )
        finally:
            to_unblock = {signal.SIGTERM, signal.SIGINT} - before_mask
            if to_unblock:
                signal.pthread_sigmask(signal.SIG_UNBLOCK, to_unblock)
        self.assertEqual(proc.returncode, 0, f"stderr={proc.stderr!r} stdout={proc.stdout!r}")
        self.assertIn("UNMASKED_AND_HONORED", proc.stdout)


if __name__ == "__main__":
    unittest.main()
