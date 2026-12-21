"""Zero-DB regression tests for beat_watch._defer_sigint() signal-mask leak
and worker._install_signal_handlers() inherited-mask unblock (#3766 / #3795)."""

import pathlib
import signal
import subprocess
import sys
import threading
import unittest
from unittest import mock

from packages.spine.operations import beat_watch as bw

REPO_ROOT = str(pathlib.Path(__file__).resolve().parents[3])


@unittest.skipUnless(
    hasattr(signal, "pthread_sigmask") and hasattr(signal, "pthread_kill"),
    "requires POSIX pthread_sigmask and pthread_kill",
)
class BeatWatchSigmaskCureTests(unittest.TestCase):
    def test_defer_sigint_os_kill_with_background_thread_never_leaks_mask_or_handler(self):
        wrapped = (
            "import os, signal, threading\n"
            "from packages.spine.operations import beat_watch as bw\n"
            "stop = threading.Event()\n"
            "t = threading.Thread(target=stop.wait, daemon=True)\n"
            "t.start()\n"
            "before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "before_handler = signal.getsignal(signal.SIGINT)\n"
            "completed = 0\n"
            "def _drive():\n"
            "    global completed\n"
            "    while completed < 200:\n"
            "        try:\n"
            "            with bw._defer_sigint():\n"
            "                os.kill(os.getpid(), signal.SIGINT)\n"
            "        except KeyboardInterrupt:\n"
            "            pass\n"
            "        mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "        handler = signal.getsignal(signal.SIGINT)\n"
            "        assert mask == before_mask, f'mask leak at {completed}: {mask!r}'\n"
            "        assert handler is before_handler, f'handler leak at {completed}: {handler!r}'\n"
            "        completed += 1\n"
            "    signal.signal(signal.SIGINT, signal.SIG_IGN)\n"
            "while completed < 200:\n"
            "    try:\n"
            "        _drive()\n"
            "    except KeyboardInterrupt:\n"
            "        pass\n"
            "signal.signal(signal.SIGINT, signal.SIG_IGN)\n"
            "assert signal.pthread_sigmask(signal.SIG_BLOCK, set()) == before_mask\n"
            "stop.set()\n"
            "print(f'OK {completed}')\n"
        )
        res = subprocess.run(
            [sys.executable, "-c", wrapped],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
        self.assertIn("OK 200", res.stdout)

    def test_defer_sigint_pthread_kill_with_background_thread_raises_and_restores(self):
        stop = threading.Event()
        bg = threading.Thread(target=stop.wait, daemon=True)
        bg.start()
        before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())
        before_handler = signal.getsignal(signal.SIGINT)
        caught = 0
        try:
            for i in range(50):
                try:
                    with bw._defer_sigint():
                        signal.pthread_kill(threading.get_ident(), signal.SIGINT)
                except KeyboardInterrupt:
                    caught += 1
                self.assertEqual(signal.pthread_sigmask(signal.SIG_BLOCK, set()), before_mask, f"iter {i}")
                self.assertIs(signal.getsignal(signal.SIGINT), before_handler, f"iter {i}")
        finally:
            stop.set()
            bg.join(timeout=5)
        self.assertEqual(caught, 50)

    def test_defer_sigint_restores_handlers_on_setup_and_restore_exceptions(self):
        prev_int = signal.getsignal(signal.SIGINT)
        prev_term = signal.getsignal(signal.SIGTERM)
        dummy_term = lambda _s, _f: None  # noqa: E731
        signal.signal(signal.SIGTERM, dummy_term)
        try:
            real_signal = signal.signal
            calls = []

            def fail_second_install(sig, handler):
                calls.append((sig, handler))
                if len(calls) == 2:
                    raise RuntimeError("boom on second install")
                return real_signal(sig, handler)

            with mock.patch.object(signal, "signal", side_effect=fail_second_install):
                with self.assertRaisesRegex(RuntimeError, "boom on second install"):
                    with bw._defer_sigint():
                        self.fail("body must not run when setup fails")
            self.assertIs(signal.getsignal(signal.SIGINT), prev_int)
            self.assertIs(signal.getsignal(signal.SIGTERM), dummy_term)

            restored = []
            raised = False

            def fail_first_restore(sig, handler):
                nonlocal raised
                # Let the two setup calls succeed; fail only the first restore call.
                if len(restored) >= 2 and not raised:
                    raised = True
                    restored.append((sig, handler, "raise"))
                    raise KeyboardInterrupt("simulated interrupt during restore")
                restored.append((sig, handler, "ok"))
                return real_signal(sig, handler)

            with mock.patch.object(signal, "signal", side_effect=fail_first_restore):
                with self.assertRaises(KeyboardInterrupt):
                    with bw._defer_sigint():
                        pass
            self.assertEqual(len(restored), 4, restored)
            self.assertEqual(restored[2][2], "raise")
            self.assertEqual(restored[3][2], "ok")
            # The first restore call raised before invoking real_signal; the second
            # signal MUST still have been restored to its original handler.
            self.assertIs(restored[3][1], prev_int if restored[3][0] == signal.SIGINT else dummy_term)
            self.assertIs(
                signal.getsignal(restored[3][0]),
                prev_int if restored[3][0] == signal.SIGINT else dummy_term,
            )
        finally:
            signal.signal(signal.SIGINT, prev_int)
            signal.signal(signal.SIGTERM, prev_term)

    def test_worker_install_signal_handlers_unblocks_inherited_sigblk(self):
        script = (
            "import os, signal, time\n"
            "signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGTERM, signal.SIGINT})\n"
            "from packages.spine import worker\n"
            "worker._STOPPING = False\n"
            "worker._install_signal_handlers()\n"
            "mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "assert signal.SIGTERM not in mask and signal.SIGINT not in mask, f'still blocked: {mask!r}'\n"
            "os.kill(os.getpid(), signal.SIGTERM)\n"
            "deadline = time.monotonic() + 2.0\n"
            "while not worker._STOPPING and time.monotonic() < deadline:\n"
            "    time.sleep(0.01)\n"
            "assert worker._STOPPING is True, 'SIGTERM did not trigger _STOPPING'\n"
            "print('WORKER_UNBLOCK_OK')\n"
        )
        res = subprocess.run(
            [sys.executable, "-c", script],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
        self.assertIn("WORKER_UNBLOCK_OK", res.stdout)


if __name__ == "__main__":
    unittest.main()
