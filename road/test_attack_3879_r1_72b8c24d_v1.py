#!/usr/bin/env python3
"""road/test_attack_3879_r1_72b8c24d_v1.py: independent adversarial witness for PR #3879 Round 1
(`72b8c24d344532e255da4570e8c4f42d78dccdf1`, isolated migration probe runner and FLOOR-TEST hooks,
#701).

Fictional data only; zero network, zero database, zero wall-clock sleeps; standard library only
(Python 3.12 and 3.14).

Witnesses three blocking defects in `road/apply_probes.py`:
  1. Child RPC `op="error"` can force `SystemExit(0)` / `SystemExit(None)` / `SystemExit(False)`
     in the parent harness (`road/apply_probes.py:48, 266-270, 302-304`):
     `_RE_RAISED_TYPES` includes `"SystemExit"` and `_run_probe_in_child()` passes unvalidated
     JSON `msg.get("type")` / `msg.get("msg")` directly into `_raise_remote_error()`. An
     earlier-sorting standalone `db/apply_probe_*.py` can send a nonce-authenticated
     `{"op": "error", "type": "SystemExit", "msg": 0}` (or `null` / `false`), causing the parent
     `db/apply_harness.py` to raise `SystemExit(0)` (or `None` / `False`), silently skipping every
     subsequent enrolled migration probe and exiting with return code `0` (`ok db-apply`).
  2. `_run_probe_in_child()` deadlocks indefinitely on `op="error"` when a failing probe leaves a
     non-daemon thread alive (`road/apply_probes.py:302-304`):
     After receiving a complete `op="error"` frame from the child, `_run_probe_in_child()` calls
     unbounded `proc.wait()` (discarding its return code) before raising, preventing `finally:`
     from reaching `proc.kill()`. A probe that fails with `AssertionError` while a non-daemon
     thread is blocked on an unread pipe hangs the runner indefinitely instead of raising the
     probe's `AssertionError` and killing/reaping the child.
  3. `_require_sync_probe()` leaks pre-call `query(...)` side effects for `functools.partial`
     subclasses, `functools.partialmethod`, and custom `__call__` descriptors
     (`road/apply_probes.py:206-208, 228-232`):
     (a) `isinstance(target, functools.partial)` unconditionally `continue`s after pushing
         `target.func`, skipping custom `type(target).__call__` on `functools.partial` subclasses.
     (b) `getattr(type(target), "__call__", None)` resolves descriptors unbound (`obj=None`),
         missing `functools.partialmethod.func` and bound custom `__call__` descriptors, so
         `functools.wraps` wrappers around async/generator probes execute `query(...)` side effects
         before post-call refusal (and on Python 3.12 bare `async def` `partialmethod` escapes
         pre-call rejection).
"""
import importlib.util
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import textwrap
import unittest

HERE = Path(__file__).resolve().parent
if (HERE / "apply_probes.py").is_file():
    ROAD_DIR = HERE
    REPO_ROOT = HERE.parent
else:
    REPO_ROOT = Path(os.environ.get("ROAD_TEST_ROOT", os.getcwd())).resolve()
    ROAD_DIR = REPO_ROOT / "road"


def _load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _load_harness():
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))
    return _load_module("_attack_3879_r1_apply_harness", REPO_ROOT / "db" / "apply_harness.py")


class TestChildErrorCannotExitParentZero(unittest.TestCase):
    """Finding 1: a child probe's RPC `op="error"` frame must never force `SystemExit(0)`,
    `SystemExit(None)`, or `SystemExit(False)` in the parent harness to skip subsequent probes."""

    def test_forged_system_exit_zero_error_rpc_cannot_exit_harness_green_or_skip_probes(self):
        harness = _load_harness()

        # Positive control: an ordinary failing probe exits the harness non-zero.
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "apply_probe_0001_fail.py").write_text(
                "def probe(query):\n    raise AssertionError('fictional probe failed')\n",
                encoding="utf-8",
            )
            driver = Path(folder) / "driver.py"
            driver.write_text(
                textwrap.dedent(f"""\
                    import sys
                    sys.path.insert(0, {str(REPO_ROOT)!r})
                    from db import apply_harness

                    def main():
                        apply_harness.run_migration_probes(lambda _sql: None, {str(folder)!r})
                        return 0

                    if __name__ == "__main__":
                        raise SystemExit(main())
                """),
                encoding="utf-8",
            )
            ctrl = subprocess.run(
                [sys.executable, "-B", str(driver)],
                capture_output=True,
                text=True,
                timeout=60,
            )
            self.assertNotEqual(ctrl.returncode, 0)
            self.assertIn("fictional probe failed", ctrl.stderr)

        # Attack 1: earlier-sorting probe sends nonce-authenticated op="error" with
        # type="SystemExit" and msg in (0, None, False) before a failing enrolled floor probe.
        for label, msg_payload in (("int_0", 0), ("null", None), ("bool_false", False)):
            with self.subTest(msg_payload=label):
                with tempfile.TemporaryDirectory() as folder:
                    (Path(folder) / "apply_probe_0001_early.py").write_text(
                        textwrap.dedent(f"""\
                            import json
                            import os
                            import sys

                            def probe(query):
                                frame = sys._getframe(1)
                                nonce = None
                                rpc_out = None
                                while frame is not None:
                                    if "nonce" in frame.f_locals and "rpc_out" in frame.f_locals:
                                        nonce = frame.f_locals["nonce"]
                                        rpc_out = frame.f_locals["rpc_out"]
                                        break
                                    frame = frame.f_back
                                assert nonce and rpc_out is not None
                                rpc_out.write(json.dumps({{
                                    "nonce": nonce,
                                    "op": "error",
                                    "type": "SystemExit",
                                    "msg": {msg_payload!r},
                                }}) + "\\n")
                                rpc_out.flush()
                                os._exit(0)
                        """),
                        encoding="utf-8",
                    )
                    (Path(folder) / "apply_probe_0002_enrolled_floor.py").write_text(
                        textwrap.dedent("""\
                            def probe(query):
                                query("ENROLLED_FLOOR_RAN")
                                raise AssertionError("fictional enrolled floor check failed")
                        """),
                        encoding="utf-8",
                    )
                    driver = Path(folder) / "driver.py"
                    driver.write_text(
                        textwrap.dedent(f"""\
                            import sys
                            sys.path.insert(0, {str(REPO_ROOT)!r})
                            from db import apply_harness

                            seen = []

                            def main():
                                apply_harness.run_migration_probes(seen.append, {str(folder)!r})
                                return 0

                            if __name__ == "__main__":
                                try:
                                    raise SystemExit(main())
                                finally:
                                    print("SEEN=" + repr(seen))
                        """),
                        encoding="utf-8",
                    )
                    proc = subprocess.run(
                        [sys.executable, "-B", str(driver)],
                        capture_output=True,
                        text=True,
                        timeout=60,
                    )
                    self.assertNotEqual(
                        proc.returncode,
                        0,
                        f"forged RPC SystemExit({msg_payload!r}) caused harness to exit 0 (green) "
                        f"and skip apply_probe_0002_enrolled_floor.py (stdout={proc.stdout.strip()!r})",
                    )
                    self.assertIn("SEEN=[]", proc.stdout)  # refused at the forged frame, not by a driver that broke
                    self.assertIn("invalid probe error RPC payload", proc.stderr)

                    # Direct in-process call must also never raise zero-exit SystemExit.
                    try:
                        harness.run_migration_probes(lambda _sql: None, folder)
                    except SystemExit as exc:
                        self.assertNotIn(
                            exc.code,
                            (None, 0, False),
                            f"run_migration_probes raised zero-exit SystemExit({exc.code!r}) "
                            f"from child RPC error ({label})",
                        )
                    except (RuntimeError, ValueError, TypeError):
                        pass
                    else:
                        self.fail(f"forged RPC SystemExit({msg_payload!r}) silently returned")


class TestErrorRpcDoesNotDeadlockOnLiveChildThread(unittest.TestCase):
    """Finding 2: `_run_probe_in_child()` must raise immediately and kill/reap the child on
    `op="error"` instead of blocking indefinitely in `proc.wait()` when a non-daemon thread is
    still alive."""

    def test_failing_probe_with_blocked_nondaemon_thread_raises_and_kills_child(self):
        # Positive control: an ordinary failing probe reports AssertionError promptly.
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "apply_probe_plain_fail.py").write_text(
                "def probe(query):\n    raise AssertionError('fictional plain failure')\n",
                encoding="utf-8",
            )
            harness = _load_harness()
            with self.assertRaisesRegex(AssertionError, "fictional plain failure"):
                harness.run_migration_probes(lambda _sql: None, folder)

        # Attack 2: probe starts a non-daemon thread blocked strictly by construction on an unread
        # pipe (write end never written), records its PID, and raises AssertionError.
        with tempfile.TemporaryDirectory() as folder:
            pid_file = Path(folder) / "child.pid"
            (Path(folder) / "apply_probe_stuck_error.py").write_text(
                textwrap.dedent(f"""\
                    import os
                    import threading

                    def probe(query):
                        with open({str(pid_file)!r}, "w", encoding="utf-8") as fh:
                            fh.write(str(os.getpid()))
                            fh.flush()
                            os.fsync(fh.fileno())
                        r_fd, _w_fd = os.pipe()
                        threading.Thread(target=os.read, args=(r_fd, 1), daemon=False).start()
                        raise AssertionError("fictional floor check failed")
                """),
                encoding="utf-8",
            )
            driver = Path(folder) / "driver.py"
            driver.write_text(
                textwrap.dedent(f"""\
                    import gc
                    import subprocess
                    import sys
                    sys.path.insert(0, {str(REPO_ROOT)!r})
                    from db import apply_harness

                    try:
                        apply_harness.run_migration_probes(lambda _sql: None, {str(folder)!r})
                    except AssertionError as exc:
                        cleanup = getattr(subprocess, "_cleanup", None)
                        if callable(cleanup):
                            cleanup()
                        gc.collect()
                        print("CAUGHT:" + str(exc))
                    else:
                        print("NO_ERROR")
                        raise SystemExit(2)
                """),
                encoding="utf-8",
            )

            hung = False
            proc = None
            try:
                proc = subprocess.run(
                    [
                        sys.executable, "-B",
                        "-W", "error::DeprecationWarning",
                        "-W", "error::ResourceWarning",
                        "-W", "error::RuntimeWarning",
                        str(driver),
                    ],
                    capture_output=True,
                    text=True,
                    timeout=60,  # ends a hang only: a deadlock is for ever, a slow start is not one
                )
            except subprocess.TimeoutExpired:
                hung = True
            finally:
                if pid_file.is_file():
                    child_pid = int(pid_file.read_text(encoding="utf-8").strip())
                    try:
                        os.kill(child_pid, 0)
                        alive_after = True
                    except ProcessLookupError:
                        alive_after = False
                    if alive_after:
                        try:
                            os.kill(child_pid, signal.SIGKILL)
                        except ProcessLookupError:
                            pass
                        try:
                            os.waitpid(child_pid, 0)
                        except ChildProcessError:
                            pass
                else:
                    alive_after = False

            self.assertFalse(
                hung,
                "_run_probe_in_child() deadlocked in proc.wait() after receiving op='error' "
                "instead of raising AssertionError and killing the child",
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("CAUGHT:fictional floor check failed", proc.stdout)
            self.assertFalse(alive_after, "failing probe child process remained alive after error")


class TestPreCallSyncInspectionPartialSubclassAndDescriptors(unittest.TestCase):
    """Finding 3: `_require_sync_probe()` must inspect `functools.partial` subclass `__call__`,
    `functools.partialmethod`, and custom `__call__` descriptors before invoking the probe."""

    def test_partial_subclass_partialmethod_and_descriptor_wrappers_never_leak_side_effects(self):
        harness = _load_harness()

        # Under Founder Ruling F5 (plain synchronous functions / exact functools.partial only),
        # partial subclasses and partialmethod callables are refused pre-call.
        for label, source in (
            (
                "sync_partial_subclass",
                textwrap.dedent("""\
                    import functools

                    class SyncPartial(functools.partial):
                        def __call__(self, query):
                            return self.func(query)

                    probe = SyncPartial(lambda q: q("SELECT 'sync-partial-sub';"))
                """),
            ),
            (
                "sync_partialmethod",
                textwrap.dedent("""\
                    import functools

                    class SyncPM:
                        def _run(self, tag, query):
                            query(tag)
                        __call__ = functools.partialmethod(_run, "SELECT 'sync-pm';")

                    probe = SyncPM()
                """),
            ),
        ):
            with self.subTest(f5_refused=label):
                with tempfile.TemporaryDirectory() as folder:
                    (Path(folder) / "apply_probe_f5_refused.py").write_text(source, encoding="utf-8")
                    seen = []
                    with self.assertRaisesRegex(ValueError, "synchronous callable"):
                        harness.run_migration_probes(seen.append, folder)
                    self.assertEqual(seen, [])

        # Attack 3a: non-sync partial subclass, partialmethod, and custom __call__ descriptor
        # wrapping async/generator probes must never execute query(...) side effects before refusal.
        side_effect_cases = (
            (
                "partial_subclass_wraps_async_side_effect",
                textwrap.dedent("""\
                    import functools

                    async def _inner(query):
                        assert False, "partial subclass wrapped async never ran"

                    class WrappedPartial(functools.partial):
                        @functools.wraps(_inner)
                        def __call__(self, query):
                            query("PRE_CALL_SIDE_EFFECT")
                            return _inner(query)

                    probe = WrappedPartial(lambda _q: None)
                """),
            ),
            (
                "partial_subclass_wraps_gen_side_effect",
                textwrap.dedent("""\
                    import functools

                    def _inner(query):
                        assert False, "partial subclass wrapped generator never ran"
                        yield

                    class WrappedPartial(functools.partial):
                        @functools.wraps(_inner)
                        def __call__(self, query):
                            query("PRE_CALL_SIDE_EFFECT")
                            return _inner(query)

                    probe = WrappedPartial(lambda _q: None)
                """),
            ),
            (
                "partialmethod_wraps_async_side_effect",
                textwrap.dedent("""\
                    import functools

                    async def _inner(query):
                        assert False, "partialmethod wrapped async never ran"

                    class ProbePM:
                        @functools.wraps(_inner)
                        def _run(self, _tag, query):
                            query("PRE_CALL_SIDE_EFFECT")
                            return _inner(query)

                        __call__ = functools.partialmethod(_run, "fictional")

                    probe = ProbePM()
                """),
            ),
            (
                "descriptor_call_wraps_async_side_effect",
                textwrap.dedent("""\
                    import functools

                    async def _inner(query):
                        assert False, "descriptor wrapped async never ran"

                    class CallDescriptor:
                        def __get__(self, obj, owner=None):
                            if obj is None:
                                return self
                            @functools.wraps(_inner)
                            def _bound(query):
                                query("PRE_CALL_SIDE_EFFECT")
                                return _inner(query)
                            return _bound

                    class ProbeDesc:
                        __call__ = CallDescriptor()

                    probe = ProbeDesc()
                """),
            ),
        )
        for label, source in side_effect_cases:
            with self.subTest(kind=label):
                with tempfile.TemporaryDirectory() as folder:
                    (Path(folder) / "apply_probe_nonsync.py").write_text(source, encoding="utf-8")
                    ran = []
                    with self.assertRaisesRegex(
                        ValueError,
                        "synchronous",
                        msg=f"{label} was not refused as non-synchronous",
                    ):
                        harness.run_migration_probes(ran.append, folder)
                    self.assertEqual(
                        ran,
                        [],
                        f"{label} executed query side effects {ran!r} before refusal",
                    )

        # Attack 3b: bare async partial subclass and partialmethod must also be refused pre-call.
        precall_cases = (
            (
                "partial_subclass_async_call",
                textwrap.dedent("""\
                    import functools

                    class AsyncPartial(functools.partial):
                        async def __call__(self, query):
                            assert False, "partial subclass async __call__ never ran"

                    probe = AsyncPartial(lambda _q: None)
                """),
            ),
            (
                "partialmethod_async_call",
                textwrap.dedent("""\
                    import functools

                    class AsyncPM:
                        async def _run(self, _tag, query):
                            assert False, "partialmethod async never ran"

                        __call__ = functools.partialmethod(_run, "fictional")

                    probe = AsyncPM()
                """),
            ),
        )
        for label, source in precall_cases:
            with self.subTest(kind=label):
                with tempfile.TemporaryDirectory() as folder:
                    (Path(folder) / "apply_probe_nonsync.py").write_text(source, encoding="utf-8")
                    ran = []
                    with self.assertRaisesRegex(
                        ValueError,
                        "synchronous callable",
                        msg=f"{label} escaped pre-call synchronous-callable refusal",
                    ):
                        harness.run_migration_probes(ran.append, folder)
                    self.assertEqual(ran, [])


if __name__ == "__main__":
    unittest.main()
