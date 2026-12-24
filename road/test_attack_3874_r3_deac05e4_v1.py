#!/usr/bin/env python3
"""road/test_attack_3874_r3_deac05e4_v1.py: independent adversarial witness for PR #3874 Round 3
(`deac05e4a5280077b37f19956e2f30fbb219ae3a`, standalone migration probes with main-tip enrollment
and Wall-9 blocking, #701).

Fictional data only (fictional table `spine.example_events`, fictional tenant UUID
`00000000-0000-4000-8000-000000000001`); zero network, zero database, zero wall-clock sleeps;
standard library only (Python 3.12 and 3.14).

Witnesses three blocking defects introduced by PR #3874 Round 3 (`road/apply_probes.py`):
  1. Standalone `probe(psql)` RPC breaks the `db/apply_harness.psql` contract
     (`road/apply_probes.py:247-255, 310-318`, `db/apply_harness.py:181-207, 889-891, 3429`):
     Every existing migration probe in `db/apply_harness.py` (10/10) calls `psql(...)` with
     keyword arguments (`expect_fail=True`, `named=...`, `tenant=...`, `user="spine_app"`) to
     verify named SQL refusals (door N-2 / F-1), tenant RLS isolation, and the `spine_app` role,
     and `psql` also accepts `sql: str | bytes`. The child RPC wrapper `_rpc_query(sql)` accepts
     only a single positional `str`, immediately crashing with `TypeError` on any keyword argument
     or `bytes` SQL, while `psql`'s `SystemExit` bypasses `except Exception:` in the parent so no
     standalone probe can witness a single SQL refusal.
  2. `_run_probe_in_child()` `finally:` leaks an unkilled child process and open pipe FD on
     `BrokenPipeError` (`road/apply_probes.py:258-265`):
     When `proc.stdin.flush()` fails with `BrokenPipeError` (child closed its RPC input pipe
     before reading a reply), `finally:` calls `proc.stdin.close()` unguarded, flushing the
     remaining buffer and raising a second `BrokenPipeError` that aborts `finally:` before
     `proc.stdout.close()`, `proc.kill()`, and `proc.wait()` execute. The child process remains
     alive and `proc.stdout` stays unclosed (`ResourceWarning` under `-W error::ResourceWarning`).
  3. Deferred `AsyncIterable` probes silently pass green and `update_wrapper(partial(...))` leaks
     pre-call query side effects (`road/apply_probes.py:139-167, 187-188`):
     (a) `_reject_deferred_result()` checks only `collections.abc.AsyncIterator`, omitting
         `collections.abc.AsyncIterable` (`async def __aiter__` / `def __aiter__` returning an
         async generator), so deferred async-iterable probes containing failing assertions pass
         silently with zero assertions executed.
     (b) `_require_sync_probe()` unwraps `functools.partial` before checking `__wrapped__`, so
         `functools.update_wrapper(functools.partial(_sync), _async_or_gen)` executes `query(...)`
         side effects before post-call refusal; and class probes with `async def __init__` /
         generator `__init__` escape pre-call inspection, raising `TypeError` and emitting
         `RuntimeWarning: coroutine ... was never awaited` instead of pre-call `ValueError`.
"""
import gc
import importlib.util
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import textwrap
import unittest
import warnings

HERE = Path(__file__).resolve().parent
if (HERE / "apply_probes.py").is_file():
    ROAD_DIR = HERE
    REPO_ROOT = HERE.parent
else:
    REPO_ROOT = Path(os.environ.get("ROAD_TEST_ROOT", os.getcwd())).resolve()
    ROAD_DIR = REPO_ROOT / "road"

FICTIONAL_TENANT = "00000000-0000-4000-8000-000000000001"


def _load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _load_harness():
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))
    return _load_module("_attack_3874_r3_apply_harness", REPO_ROOT / "db" / "apply_harness.py")


class TestStandaloneProbePsqlContract(unittest.TestCase):
    """Finding 1: standalone probes invoked via `db/apply_harness.run_migration_probes(psql)`
    must support `psql`'s documented keyword arguments (`expect_fail`, `named`, `tenant`, `user`)
    and `bytes` SQL while rejecting unapproved/hostile keyword arguments."""

    def test_standalone_probe_supports_real_psql_refusal_tenant_role_and_bytes_contract(self):
        harness = _load_harness()

        # Positive control: 1-arg callback and plain single-arg psql("SELECT ...") stay working.
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "apply_probe_plain.py").write_text(
                "def probe(query):\n    assert query('SELECT 1;') == '1'\n",
                encoding="utf-8",
            )
            seen = []

            def one_arg(sql):
                seen.append(sql)
                return "1"

            harness.run_migration_probes(one_arg, folder)
            self.assertEqual(seen, ["SELECT 1;"])

        # Attack 1a & 1b: drive real `db/apply_harness.psql` (with `apply_harness.run` stubbed)
        # using tenant, user="spine_app", expect_fail=True, named="...", and bytes SQL.
        recorded = []
        orig_run = harness.run

        def fake_run(*args, stdin=None, check=True, timeout=60):
            recorded.append((args, stdin))
            if b"REFUSE_NAMED" in stdin:
                return subprocess.CompletedProcess(
                    args, 1, b"", b"ERROR: forbid_release_mutation refused\n"
                )
            if b"REFUSE_OTHER" in stdin:
                return subprocess.CompletedProcess(
                    args, 1, b"", b"ERROR: unrelated_guard refused\n"
                )
            if b"BYTES_OK" in stdin:
                return subprocess.CompletedProcess(args, 0, b"bytes-ok\n", b"")
            return subprocess.CompletedProcess(args, 0, b"app-ok\n", b"")

        harness.run = fake_run
        try:
            with tempfile.TemporaryDirectory() as folder:
                (Path(folder) / "apply_probe_contract.py").write_text(
                    textwrap.dedent(f"""\
                        def probe(psql):
                            out = psql(
                                "SELECT 'app-ok';",
                                tenant={FICTIONAL_TENANT!r},
                                user="spine_app",
                            )
                            assert out == "app-ok", out
                            psql(
                                "UPDATE spine.example_events SET id = id; -- REFUSE_NAMED",
                                expect_fail=True,
                                named="forbid_release_mutation",
                                tenant={FICTIONAL_TENANT!r},
                                user="spine_app",
                            )
                            got_bytes = psql(b"SELECT 'BYTES_OK';")
                            assert got_bytes == "bytes-ok", got_bytes
                    """),
                    encoding="utf-8",
                )
                try:
                    harness.run_migration_probes(harness.psql, folder)
                except (TypeError, ValueError, RuntimeError, SystemExit) as exc:
                    self.fail(
                        f"standalone probe calling db/apply_harness.psql with tenant/user/"
                        f"expect_fail/named/bytes failed: {type(exc).__name__}: {exc}"
                    )

            self.assertEqual(len(recorded), 3)
            first_args, first_stdin = recorded[0]
            self.assertIn("spine_app", first_args)
            self.assertIn(f"SET app.tenant_id = '{FICTIONAL_TENANT}';".encode(), first_stdin)
            second_args, second_stdin = recorded[1]
            self.assertIn("spine_app", second_args)
            self.assertIn(b"REFUSE_NAMED", second_stdin)
            third_args, third_stdin = recorded[2]
            self.assertIn("postgres", third_args)
            self.assertEqual(third_stdin, b"SELECT 'BYTES_OK';")

            # Non-vacuity control: when expect_fail=True gets an unexpected success or wrong
            # constraint name (EMPTY WITNESS), db/apply_harness.psql MUST still fail closed.
            for label, sql, needle in (
                ("unexpected_success", "SELECT 'should_have_refused';", "expected refusal"),
                ("empty_witness", "UPDATE spine.example_events SET id = id; -- REFUSE_OTHER", "EMPTY WITNESS"),
            ):
                with self.subTest(control=label):
                    with tempfile.TemporaryDirectory() as folder:
                        (Path(folder) / "apply_probe_red.py").write_text(
                            f"def probe(psql):\n"
                            f"    psql({sql!r}, expect_fail=True, named='forbid_release_mutation')\n",
                            encoding="utf-8",
                        )
                        with self.assertRaises(SystemExit) as caught:
                            harness.run_migration_probes(harness.psql, folder)
                        self.assertIn(needle, str(caught.exception))

            # Security control: unapproved or mistyped kwargs must be rejected, never forwarded.
            bad_calls = (
                ("bridge_kwarg", 'psql("SELECT 1;", bridge="forged")'),
                ("unknown_kwarg", 'psql("SELECT 1;", unknown=1)'),
                ("bad_expect_fail_type", 'psql("SELECT 1;", expect_fail="yes")'),
                ("bad_user_type", 'psql("SELECT 1;", user=123)'),
            )
            for label, call_expr in bad_calls:
                with self.subTest(rejected=label):
                    with tempfile.TemporaryDirectory() as folder:
                        (Path(folder) / "apply_probe_badkw.py").write_text(
                            f"def probe(psql):\n    {call_expr}\n",
                            encoding="utf-8",
                        )
                        with self.assertRaises((TypeError, ValueError)):
                            harness.run_migration_probes(harness.psql, folder)
        finally:
            harness.run = orig_run


class TestChildFinallyBrokenPipeCleanup(unittest.TestCase):
    """Finding 2: `_run_probe_in_child()` `finally:` must close `proc.stdout` and kill/reap the
    child process even when `proc.stdin` raises `BrokenPipeError`."""

    def test_broken_pipe_on_query_reply_still_kills_and_reaps_child_without_resource_warnings(self):
        harness = _load_harness()

        with tempfile.TemporaryDirectory() as folder:
            pid_file = Path(folder) / "child.pid"
            # Holds child alive strictly by construction (non-daemon thread blocked on an unread
            # pipe), locates and closes the inherited read-only RPC stdin pipe BEFORE sending the
            # query so parent's reply deterministically triggers BrokenPipeError with zero sleeps.
            (Path(folder) / "apply_probe_epipe.py").write_text(
                textwrap.dedent(f"""\
                    import fcntl
                    import os
                    import stat
                    import threading

                    def probe(query):
                        with open({str(pid_file)!r}, "w", encoding="utf-8") as fh:
                            fh.write(str(os.getpid()))
                            fh.flush()
                            os.fsync(fh.fileno())
                        rpc_in_fds = []
                        for fd in range(3, 64):
                            try:
                                st = os.fstat(fd)
                                flags = fcntl.fcntl(fd, fcntl.F_GETFL)
                            except OSError:
                                continue
                            if stat.S_ISFIFO(st.st_mode) and (flags & os.O_ACCMODE) == os.O_RDONLY:
                                rpc_in_fds.append(fd)
                        r_fd, _w_fd = os.pipe()
                        threading.Thread(target=os.read, args=(r_fd, 1), daemon=False).start()
                        for fd in rpc_in_fds:
                            os.close(fd)
                        query("SELECT 'epipe';")
                """),
                encoding="utf-8",
            )

            child_pid = None
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always", ResourceWarning)
                with self.assertRaises((BrokenPipeError, RuntimeError, OSError)):
                    harness.run_migration_probes(lambda _sql: "reply-payload", folder)
                cleanup = getattr(subprocess, "_cleanup", None)
                if callable(cleanup):
                    cleanup()
                gc.collect()

            self.assertTrue(pid_file.is_file(), "child probe did not record its PID before failing")
            child_pid = int(pid_file.read_text(encoding="utf-8").strip())

            still_alive = False
            try:
                os.kill(child_pid, 0)
                still_alive = True
            except ProcessLookupError:
                still_alive = False
            finally:
                if still_alive:
                    try:
                        os.kill(child_pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    try:
                        os.waitpid(child_pid, 0)
                    except ChildProcessError:
                        pass

            res_warnings = [
                f"{item.category.__name__}: {item.message}"
                for item in caught
                if issubclass(item.category, ResourceWarning)
            ]
            self.assertFalse(
                still_alive,
                f"probe child pid={child_pid} remained alive after BrokenPipeError in _run_probe_in_child()",
            )
            self.assertEqual(
                res_warnings,
                [],
                f"BrokenPipeError in _run_probe_in_child() leaked subprocess/pipe resources: {res_warnings}",
            )


class TestDeferredAsyncIterableAndWrappedPartialProbes(unittest.TestCase):
    """Finding 3: deferred `AsyncIterable` probes must never silently pass green,
    `functools.update_wrapper(functools.partial(...), ...)` must refuse pre-call without query
    side effects, and class probes with async/generator `__init__` must refuse pre-call cleanly."""

    def test_async_iterable_probes_and_wrapped_partials_and_async_init_refuse_cleanly(self):
        harness = _load_harness()

        # Positive control: synchronous function and partial of synchronous function execute cleanly.
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "apply_probe_sync.py").write_text(
                textwrap.dedent("""\
                    import functools
                    def _run(tag, query):
                        query(tag)
                    probe = functools.partial(_run, "SELECT 'sync-ok';")
                """),
                encoding="utf-8",
            )
            seen = []
            harness.run_migration_probes(seen.append, folder)
            self.assertEqual(seen, ["SELECT 'sync-ok';"])

        # Attack 3a: AsyncIterable probes (no __anext__) currently pass silently with 0 assertions run.
        # Attack 3b: update_wrapper(partial(...), async/gen) leaks query side effects before refusal.
        # Attack 3c: class with async/generator __init__ raises TypeError + RuntimeWarning instead of
        # pre-call ValueError.
        cases = (
            (
                "async_def_aiter_iterable",
                textwrap.dedent("""\
                    class DeferredAsyncIterable:
                        async def __aiter__(self):
                            assert False, "async iterable probe body never executed"
                            yield 1

                    def probe(query):
                        return DeferredAsyncIterable()
                """),
            ),
            (
                "sync_aiter_returning_asyncgen",
                textwrap.dedent("""\
                    class DeferredAsyncIterable:
                        def __aiter__(self):
                            async def _gen():
                                assert False, "async iterable generator never executed"
                                yield 1
                            return _gen()

                    def probe(query):
                        return DeferredAsyncIterable()
                """),
            ),
            (
                "update_wrapper_partial_async_side_effect",
                textwrap.dedent("""\
                    import functools

                    async def _inner(query):
                        assert False, "wrapped partial async probe never executed"

                    def _sync_wrapper(query):
                        query("PRE_CALL_SIDE_EFFECT")
                        return _inner(query)

                    probe = functools.update_wrapper(functools.partial(_sync_wrapper), _inner)
                """),
            ),
            (
                "update_wrapper_partial_gen_side_effect",
                textwrap.dedent("""\
                    import functools

                    def _inner(query):
                        assert False, "wrapped partial generator probe never executed"
                        yield

                    def _sync_wrapper(query):
                        query("PRE_CALL_SIDE_EFFECT")
                        return _inner(query)

                    probe = functools.update_wrapper(functools.partial(_sync_wrapper), _inner)
                """),
            ),
            (
                "class_async_init",
                textwrap.dedent("""\
                    class AsyncInitProbe:
                        async def __init__(self, query):
                            assert False, "async __init__ probe never executed"

                    probe = AsyncInitProbe
                """),
            ),
            (
                "class_generator_init",
                textwrap.dedent("""\
                    class GenInitProbe:
                        def __init__(self, query):
                            assert False, "generator __init__ probe never executed"
                            yield

                    probe = GenInitProbe
                """),
            ),
        )

        for label, source in cases:
            with self.subTest(kind=label):
                with tempfile.TemporaryDirectory() as folder:
                    (Path(folder) / "apply_probe_deferred.py").write_text(source, encoding="utf-8")
                    ran = []
                    try:
                        with self.assertRaisesRegex(
                            ValueError,
                            "synchronous",
                            msg=f"{label} probe was not refused as non-synchronous",
                        ):
                            harness.run_migration_probes(ran.append, folder)
                    except TypeError as exc:
                        self.fail(f"{label} raised TypeError instead of pre-call ValueError: {exc}")
                    self.assertEqual(
                        ran,
                        [],
                        f"{label} executed query side effects {ran!r} before refusal",
                    )


if __name__ == "__main__":
    unittest.main()
