#!/usr/bin/env python3
"""road/test_apply_probes.py: standalone tests for isolated migration probe discovery and execution (#701).

Zero network, zero database, fictional data only; standard library only (Python 3.12+).
"""
import importlib.util
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import textwrap
import threading
import types
import unittest
from unittest.mock import patch
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def put(root, rel, text=""):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path


class MigrationProbeDiscovery(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="apply-probes-")
        self.addCleanup(shutil.rmtree, self.dir, True)
        spec = importlib.util.spec_from_file_location("apply_harness", os.path.join(ROOT, "db", "apply_harness.py"))
        self.harness = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.harness)

    def test_runs_a_fresh_probe_in_order_and_reads_its_membership(self):
        put(self.dir, "apply_probe_0002.py", textwrap.dedent("""\
            INSERT_ONLY_TABLES = ("spine.example_events",)
            def probe(query):
                query("SELECT 'second fictional probe'")
            """))
        put(self.dir, "apply_probe_0001.py", textwrap.dedent("""\
            def probe(query):
                query("SELECT 'first fictional probe'")
            """))
        put(self.dir, "nested/apply_probe_hidden.py", "raise AssertionError('unexpected nested module')\n")
        put(self.dir, "apply_probe_other.txt", "raise AssertionError('unexpected text file')\n")
        received = []
        self.harness.run_migration_probes(received.append, self.dir)
        self.assertEqual(received, ["SELECT 'first fictional probe'", "SELECT 'second fictional probe'"])
        self.assertEqual(self.harness.declared_insert_only_tables(self.dir), {"spine.example_events"})

    def test_annotated_table_declaration_is_available_to_both_entries(self):
        put(self.dir, "apply_probe_example.py",
            'INSERT_ONLY_TABLES: tuple[str, ...] = ("spine.example_events",)\n')
        self.assertEqual(self.harness.declared_insert_only_tables(self.dir), {"spine.example_events"})
        self.harness.run_migration_probes(self.fail, self.dir)

    def test_invalid_annotated_declarations_are_refused(self):
        for source in (
            'INSERT_ONLY_TABLES: tuple[str, ...] = ["spine.example_events"]',
            'INSERT_ONLY_TABLES: tuple[str, ...] = ("example_events",)',
            'INSERT_ONLY_TABLES: tuple[str, ...] = tuple()',
            'INSERT_ONLY_TABLES = ()\nINSERT_ONLY_TABLES: tuple[str, ...] = ()',
        ):
            with self.subTest(declaration=source):
                put(self.dir, "apply_probe_example.py", source + "\n")
                with self.assertRaises(ValueError):
                    self.harness.declared_insert_only_tables(self.dir)
                with self.assertRaises(ValueError):
                    self.harness.run_migration_probes(self.fail, self.dir)

    def test_probe_assertions_and_empty_modules_fail_the_gate(self):
        put(self.dir, "apply_probe_example.py", "def probe(query):\n    raise AssertionError('fictional refusal failed')\n")
        with self.assertRaisesRegex(AssertionError, "fictional refusal failed"):
            self.harness.run_migration_probes(lambda _query: None, self.dir)
        put(self.dir, "apply_probe_example.py", "# a module with no declaration or probe\n")
        with self.assertRaisesRegex(ValueError, "apply_probe_example.py"):
            self.harness.run_migration_probes(lambda _query: None, self.dir)

    def test_reading_membership_uses_the_literal_without_running_the_module(self):
        put(self.dir, "apply_probe_example.py", textwrap.dedent("""\
            INSERT_ONLY_TABLES = ("spine.example_events",)
            raise AssertionError("membership reading ran the module")
            """))
        self.assertEqual(self.harness.declared_insert_only_tables(self.dir), {"spine.example_events"})

    def test_custom_awaitable_and_partial_callable_probes_are_rejected(self):
        cases = (
            ("custom_awaitable", textwrap.dedent("""\
                class CustomAwaitable:
                    def __await__(self):
                        return iter(())
                def probe(query):
                    return CustomAwaitable()
                """)),
            ("partial_async_callable", textwrap.dedent("""\
                import functools
                class AsyncCallableObj:
                    async def __call__(self, query):
                        query("SIDE_EFFECT")
                probe = functools.partial(AsyncCallableObj())
                """)),
            ("partial_gen_callable", textwrap.dedent("""\
                import functools
                class GenCallableObj:
                    def __call__(self, query):
                        query("SIDE_EFFECT")
                        yield
                probe = functools.partial(GenCallableObj())
                """)),
            ("partial_custom_awaitable", textwrap.dedent("""\
                import functools
                class CustomAwaitable:
                    def __await__(self):
                        return iter(())
                def _make(query):
                    return CustomAwaitable()
                probe = functools.partial(_make)
                """)),
        )
        for label, source in cases:
            with self.subTest(kind=label):
                put(self.dir, "apply_probe_example.py", source)
                seen = []
                with self.assertRaisesRegex(ValueError, "synchronous"):
                    self.harness.run_migration_probes(seen.append, self.dir)
                self.assertEqual(seen, [])

    def test_control_character_probe_filename_is_sanitized_in_errors(self):
        put(self.dir, "apply_probe_\x1b[31mBAD.py", "def probe(query):\n    pass\n")
        with self.assertRaises(ValueError) as ctx:
            self.harness.declared_insert_only_tables(self.dir)
        self.assertNotIn("\x1b", str(ctx.exception))
        self.assertIn("invalid migration probe file", str(ctx.exception))

    def test_child_process_isolates_stdio_and_early_exit_and_propagates_query_errors(self):
        put(self.dir, "apply_probe_stdio.py", textwrap.dedent("""\
            import os
            import sys
            def probe(query):
                assert sys.stdin.read() == ""
                os.write(1, b"")
                print("", end="", flush=True)
                query("SELECT 'stdio-ok'")
            """))
        seen = []
        self.harness.run_migration_probes(seen.append, self.dir)
        self.assertEqual(seen, ["SELECT 'stdio-ok'"])

        put(self.dir, "apply_probe_stdio.py", textwrap.dedent("""\
            def probe(query):
                try:
                    query("SELECT 'boom'")
                except RuntimeError as exc:
                    assert str(exc) == "query failed"
                    return
                raise AssertionError("query error did not propagate")
            """))

        def failing_query(_sql):
            raise RuntimeError("query failed")

        self.harness.run_migration_probes(failing_query, self.dir)

        put(self.dir, "apply_probe_stdio.py", textwrap.dedent("""\
            import os
            def probe(query):
                os._exit(0)
            """))
        with self.assertRaisesRegex(RuntimeError, "exited unexpectedly"):
            self.harness.run_migration_probes(lambda _sql: None, self.dir)

    def test_a_sound_probe_may_leave_late_and_one_that_never_leaves_is_refused_and_killed(self):
        """After `done` the child still has to shut its interpreter down. A machine that stalls it there for half a
        minute says nothing against the probe; a child that never leaves is refused, and is not left behind."""
        runner, started = self.harness.apply_probes, []

        class Late(subprocess.Popen):  # its exit is seen only by who waits 30 s or more, without the 30 s
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                started.append(self)

            def wait(self, timeout=None):
                if timeout is not None and timeout < 30:
                    raise subprocess.TimeoutExpired(self.args, timeout)
                return super().wait(timeout)

        put(self.dir, "apply_probe_example.py", "def probe(query):\n    query('SELECT 1')\n")
        seen = []
        with patch.object(runner.subprocess, "Popen", Late):
            self.harness.run_migration_probes(seen.append, self.dir)
        self.assertEqual((seen, [p.returncode for p in started]), (["SELECT 1"], [0]))

        started.clear()
        real = subprocess.Popen

        def start(*args, **kwargs):
            started.append(real(*args, **kwargs))
            guard = threading.Timer(60, started[-1].kill)  # frees a runner that waits without a bound: a wrong answer
            guard.daemon = True
            guard.start()
            self.addCleanup(guard.cancel)
            return started[-1]

        self.assertLess(runner._CHILD_EXIT_HANG, 600)  # finite as shipped; the child below never leaves, so any will do
        before, after = "left work for its exit that did not end", "did not exit after done"
        for label, body, words in (
            ("a finalizer", "weakref.finalize(os, hang)", before),
            ("a handler that asks without end", "atexit.register(lambda: [query('SELECT 1') for _ in iter(int, 1)])", before),
            ("a process that holds the pipe open", "multiprocessing.get_context('fork').Process(target=hang).start()", before),
            ("an object that lives until the interpreter's end", "os.kept = Kept()", after),
        ):
            with self.subTest(label):
                started.clear()
                put(self.dir, "apply_probe_example.py", textwrap.dedent(f"""\
                    import atexit, multiprocessing, os, signal, weakref
                    unread, _never_written = os.pipe()
                    def hang(read=os.read, unread=unread, main=os.getpid(), getpid=os.getpid, alarm=signal.alarm):
                        if getpid() != main:
                            alarm(20)  # the test leaves no process behind for longer
                        read(unread, 1)
                    class Kept:
                        def __del__(self, hang=hang):
                            hang()
                    def probe(query):
                        {body}
                    """))
                with patch.object(runner, "_CHILD_EXIT_HANG", 0.05), patch.object(runner.subprocess, "Popen", start):
                    with self.assertRaisesRegex(RuntimeError, words):
                        self.harness.run_migration_probes(lambda _sql: "1", self.dir)
                self.assertEqual([p.returncode for p in started], [-signal.SIGKILL])

    # In a probe: what a thread does first, so that it ends only once the child waits for it before it says `done`.
    UNTIL_WAITED_FOR = textwrap.dedent("""\
        import sys
        import threading
        import time
        def until_waited_for():
            while True:
                frame = sys._current_frames()[threading.main_thread().ident]
                while frame:
                    if (frame.f_code.co_name, frame.f_code.co_filename) == ("join", threading.__file__):
                        return
                    frame = frame.f_back
                time.sleep(0.001)
        """)

    def test_a_probe_that_leaves_a_check_running_is_refused(self):
        """Such a check runs when the probe has said `done`; it would fail, and nobody would hear of it."""
        late = textwrap.dedent("""\
            import concurrent.futures
            import threading
            def probe(query):
                def check():
                    threading.main_thread().join()  # `done` is said
                    assert query("SELECT 1") == "2", "the late check failed"
                {start}
            """)
        for label, start in (
            ("thread", "threading.Thread(target=check).start()"),
            ("future", "concurrent.futures.ThreadPoolExecutor().submit(check)"),
        ):
            with self.subTest(label):
                put(self.dir, "apply_probe_example.py", late.format(start=start))
                with self.assertRaisesRegex(ValueError, "it left a thread running"):
                    self.harness.run_migration_probes(lambda _sql: "1", self.dir)

    def test_a_check_that_fails_in_a_thread_is_heard(self):
        for label, tail in (("joined", "    late.join()\n"), ("left", "")):
            with self.subTest(label):
                put(self.dir, "apply_probe_example.py", self.UNTIL_WAITED_FOR + textwrap.dedent("""\
                    def check():
                        until_waited_for()
                        assert 1 == 2, "the check in a thread failed"
                    def probe(query):
                        late = threading.Thread(target=check)
                        late.start()
                    """) + tail)
                with self.assertRaisesRegex(AssertionError, "the check in a thread failed"):
                    self.harness.run_migration_probes(self.fail, self.dir)

    def test_a_thread_that_is_about_to_end_is_waited_for(self):
        """A cancelled Timer ends a moment after `cancel`, later on a busy machine: that says nothing against the probe."""
        put(self.dir, "apply_probe_example.py", self.UNTIL_WAITED_FOR + textwrap.dedent("""\
            def probe(query):
                threading.Thread(target=until_waited_for).start()
                threading.Thread(target=sys.exit).start()  # ends itself: no error
                query("SELECT 1")
            """))
        seen = []
        self.harness.run_migration_probes(seen.append, self.dir)
        self.assertEqual(seen, ["SELECT 1"])

    LEFT_FOR_THE_EXIT = (
        ("handler", "atexit.register(check, query)"),
        ("handler of a probe that silences errors", "sys.unraisablehook = print; atexit.register(check, query)"),
        ("handler of threading", "threading._register_atexit(check, query)"),
        ("finalizer", "weakref.finalize(os, check, query)"),
        ("object of the file", "global kept; kept = Kept(query)"),
        ("finalizer of multiprocessing", "multiprocessing.util.Finalize(None, check, (query,), exitpriority=1)"),
        ("object on sys", "sys.kept = Kept(query)"),
        ("object in a context variable", "os.kept = contextvars.ContextVar('kept'); os.kept.set(Kept(query))"),
        ("handler that a handler registers", "atexit.register(lambda: atexit.register(check, query))"),
        ("handler that a thread of a handler registers", "atexit.register(lambda: threading.Thread("
         "target=atexit.register, args=(check, query)).start())"),
        ("process of a handler", "atexit.register(lambda: multiprocessing.get_context('fork').Process("
         "target=check, args=(query,)).start())"),
        ("process", "multiprocessing.get_context('fork').Process(target=check, args=(query,)).start()"),
    )

    def leave(self, start, wanted):
        put(self.dir, "apply_probe_example.py", textwrap.dedent(f"""\
            import atexit, contextvars, multiprocessing.util, os, sys, threading, weakref
            def check(query):
                assert query("the late check") == {wanted!r}, "the late check failed"
            class Kept:
                def __init__(self, query):
                    self.query = query
                def __del__(self):
                    check(self.query)
            def probe(query):
                {start}
            """))

    def test_a_check_that_is_left_for_the_exit_is_heard(self):
        """It runs before `done`: its query is answered, and when it fails the probe is refused in its words."""
        for label, start in self.LEFT_FOR_THE_EXIT:
            with self.subTest(label):
                seen = []
                self.leave(start, "2")
                error, words = ((ValueError, "a process that ended with status 1") if label.startswith("process") else
                                (AssertionError, "the late check failed"))
                with self.assertRaisesRegex(error, words):
                    self.harness.run_migration_probes(lambda sql: seen.append(sql) or "1", self.dir)
                self.assertEqual(seen, ["the late check"])

    def test_an_object_that_is_deleted_after_done_and_fails_is_heard(self):
        for held_by in ("os.kept", "builtins.kept", "sys.modules['__main__'].kept"):
            with self.subTest(held_by):
                put(self.dir, "apply_probe_example.py", textwrap.dedent(f"""\
                    import builtins, os, sys
                    class Kept:
                        def __del__(self):
                            raise ValueError("the last check failed")
                    def probe(query):
                        {held_by} = Kept()
                    """))
                with self.assertRaisesRegex(RuntimeError, "exited with status 1"):
                    self.harness.run_migration_probes(self.fail, self.dir)

    @unittest.skipUnless(sys.version_info >= (3, 13), "no such thread before 3.13")
    def test_a_check_in_a_thread_that_threading_does_not_list_is_heard(self):
        put(self.dir, "apply_probe_example.py", textwrap.dedent("""\
            import _thread, time
            def check(query):
                time.sleep(1)  # so that only a wait for this thread can hear it; how long it takes decides nothing
                assert query("the late check") == "2", "the late check failed"
            def probe(query):
                _thread.start_joinable_thread(lambda: check(query), daemon=False)
            """))
        with self.assertRaisesRegex(AssertionError, "the late check failed"):
            self.harness.run_migration_probes(lambda _sql: "1", self.dir)

    def test_a_sound_check_that_is_left_for_the_exit_may_be_slow(self):
        """Half a minute passes while it runs, on the runner's clock; no real time does."""
        runner = self.harness.apply_probes
        for label, start in self.LEFT_FOR_THE_EXIT:
            with self.subTest(label):
                now, seen = [0.0], []

                def slow(sql):
                    now[0] += 30
                    seen.append(sql)
                    return "1"

                self.leave(start, "1")
                with patch.object(runner, "time", types.SimpleNamespace(monotonic=lambda: now[0])):
                    self.harness.run_migration_probes(slow, self.dir)
                self.assertEqual((seen, now), (["the late check"], [30.0]))

    def test_exit_work_that_never_runs_out_is_refused(self):
        put(self.dir, "apply_probe_example.py", textwrap.dedent("""\
            import atexit, threading
            def again():
                threading.Thread(target=atexit.register, args=(again,)).start()
            def probe(query):
                again()
            """))
        with self.assertRaisesRegex(ValueError, "leaves more exit work without end"):
            self.harness.run_migration_probes(self.fail, self.dir)

    def test_declared_tables_rejects_shadowing_and_bare_annotation(self):
        for label, source in (
            ("bare_ann", 'INSERT_ONLY_TABLES: tuple[str, ...]\n'),
            ("def_shadow", 'def INSERT_ONLY_TABLES():\n    pass\n'),
            ("import_shadow", 'import os as INSERT_ONLY_TABLES\n'),
            ("walrus_bind", 'x = (INSERT_ONLY_TABLES := ("spine.example_events",))\n'),
            ("param_shadow", 'def probe(INSERT_ONLY_TABLES):\n    pass\n'),
        ):
            with self.subTest(kind=label):
                put(self.dir, "apply_probe_example.py", source)
                with self.assertRaises(ValueError):
                    self.harness.declared_insert_only_tables(self.dir)

    def test_forged_fd_rpc_and_fake_async_iterator_and_metaclass_are_rejected(self):
        put(self.dir, "apply_probe_spoof.py", textwrap.dedent("""\
            import os
            def probe(query):
                for fd in range(3, 65):
                    try:
                        os.write(fd, b'{"op": "done"}\\n')
                    except OSError:
                        pass
                os._exit(0)
            """))
        with self.assertRaisesRegex(RuntimeError, "unauthenticated|exited unexpectedly"):
            self.harness.run_migration_probes(lambda _sql: None, self.dir)
        os.unlink(os.path.join(self.dir, "apply_probe_spoof.py"))

        put(self.dir, "apply_probe_asynciter.py", textwrap.dedent("""\
            class FakeAsyncIter:
                def __aiter__(self):
                    return self
                async def __anext__(self):
                    raise StopAsyncIteration
            def probe(query):
                return FakeAsyncIter()
            """))
        with self.assertRaisesRegex(ValueError, "async iterator"):
            self.harness.run_migration_probes(lambda _sql: None, self.dir)
        os.unlink(os.path.join(self.dir, "apply_probe_asynciter.py"))

        put(self.dir, "apply_probe_meta.py", textwrap.dedent("""\
            class Meta(type):
                async def __call__(cls, query):
                    query("SIDE_EFFECT")
            class probe(metaclass=Meta):
                pass
            """))
        seen = []
        with self.assertRaisesRegex(ValueError, "synchronous"):
            self.harness.run_migration_probes(seen.append, self.dir)
        self.assertEqual(seen, [])

    def test_psql_kwargs_bytes_and_system_exit_cannot_be_swallowed(self):
        orig_run = self.harness.run
        recorded = []

        def fake_run(*args, stdin=None, check=True, timeout=60):
            recorded.append((args, stdin))
            if b"FAIL_NOW" in stdin:
                return subprocess.CompletedProcess(args, 0, b"unexpected\n", b"")
            return subprocess.CompletedProcess(args, 0, b"ok\n", b"")

        self.harness.run = fake_run
        try:
            put(self.dir, "apply_probe_kw.py", textwrap.dedent("""\
                def probe(psql):
                    assert psql(b"SELECT 'bytes';", user="spine_app") == "ok"
                    assert psql("SELECT 'named';", tenant="00000000-0000-4000-8000-000000000001") == "ok"
                """))
            self.harness.run_migration_probes(self.harness.psql, self.dir)
            self.assertEqual(len(recorded), 2)
            self.assertEqual(recorded[0][1], b"SELECT 'bytes';")
            self.assertIn("spine_app", recorded[0][0])
            self.assertIn(b"SET app.tenant_id = '00000000-0000-4000-8000-000000000001';", recorded[1][1])
            os.unlink(os.path.join(self.dir, "apply_probe_kw.py"))

            # Probe cannot catch SystemExit raised by parent's psql(expect_fail=True).
            put(self.dir, "apply_probe_swallow.py", textwrap.dedent("""\
                def probe(psql):
                    try:
                        psql("SELECT 'FAIL_NOW';", expect_fail=True, named="guard_name")
                    except BaseException:
                        return
                """))
            with self.assertRaisesRegex(SystemExit, "expected refusal"):
                self.harness.run_migration_probes(self.harness.psql, self.dir)
            os.unlink(os.path.join(self.dir, "apply_probe_swallow.py"))

            # Bad sql type or disallowed kwargs fail cleanly with TypeError.
            for label, call_expr in (
                ("bad_sql", 'psql(123)'),
                ("bridge", 'psql("SELECT 1;", bridge="x")'),
                ("named_type", 'psql("SELECT 1;", named=42)'),
                ("tenant_type", 'psql("SELECT 1;", tenant=42)'),
            ):
                with self.subTest(case=label):
                    put(self.dir, "apply_probe_bad.py", f"def probe(psql):\n    {call_expr}\n")
                    with self.assertRaises(TypeError):
                        self.harness.run_migration_probes(self.harness.psql, self.dir)
        finally:
            self.harness.run = orig_run

    def test_parent_rejects_malformed_query_rpc_kwargs_and_base64(self):
        from road import apply_probes
        with self.assertRaises(TypeError):
            apply_probes._decode_query_request({"sql": "SELECT 1;", "sql_b64": "QQ=="})
        with self.assertRaises(TypeError):
            apply_probes._decode_query_request({"sql_b64": "not-base64!"})
        with self.assertRaises(TypeError):
            apply_probes._decode_query_request({"sql": "SELECT 1;", "kwargs": {"bridge": "forged"}})
        with self.assertRaises(TypeError):
            apply_probes._decode_query_request({"sql": "SELECT 1;", "kwargs": {"expect_fail": 1}})
        self.assertEqual(
            apply_probes._decode_query_request({"sql_b64": "U0VMRUNUIDE7"}),
            (b"SELECT 1;", {}),
        )

    def test_apply_harness_preserves_oracle_ref_and_database_ref_stays_closed(self):
        guest_dir = os.path.join(HERE, "runner", "guest-image")
        inserted = False
        if guest_dir not in sys.path:
            sys.path.insert(0, guest_dir)
            inserted = True
        try:
            db_spec = importlib.util.spec_from_file_location(
                "_apply_probes_test_db_image", os.path.join(guest_dir, "database_image.py")
            )
            database_image = importlib.util.module_from_spec(db_spec)
            db_spec.loader.exec_module(database_image)
            prov_spec = importlib.util.spec_from_file_location(
                "_apply_probes_test_prov_image", os.path.join(guest_dir, "provision_image.py")
            )
            provision_image = importlib.util.module_from_spec(prov_spec)
            prov_spec.loader.exec_module(provision_image)
        finally:
            if inserted and guest_dir in sys.path:
                sys.path.remove(guest_dir)

        shared = database_image.database_ref(Path(ROOT, "packages/spine/tests/db_util.py").read_bytes())
        harness_bytes = Path(ROOT, "db/apply_harness.py").read_bytes()
        # Isolate from main's single pre-existing `check.count("::text")` call.
        isolated = harness_bytes.replace(
            b'check.count("::text")',
            b'(len(check.split("::text")) - 1)',
            1,
        )
        self.assertEqual(provision_image.oracle_ref(isolated, shared), shared)

        blocked_db_util = (
            f"IMAGE = {shared!r}\n"
            "from road import apply_probes\n"
            "def start_db():\n"
            "    return apply_probes.declared_insert_only_tables()\n"
        )
        with self.assertRaises(ValueError):
            database_image.database_ref(blocked_db_util.encode("utf-8"))

    def test_run_migration_probes_refuses_generator_async_and_callable_generator_noops(self):
        cases = (
            ("generator", "def probe(query):\n    assert False, 'generator probe never ran'\n    yield\n"),
            ("async_def", "async def probe(query):\n    assert False, 'async probe never ran'\n"),
            (
                "callable_returning_generator",
                "class Probe:\n"
                "    def __call__(self, query):\n"
                "        assert False, 'callable generator probe never ran'\n"
                "        yield\n"
                "probe = Probe()\n",
            ),
        )
        for label, source in cases:
            with self.subTest(kind=label):
                put(self.dir, "apply_probe_noop.py", source)
                ran = []
                with warnings.catch_warnings():
                    warnings.simplefilter("error", RuntimeWarning)
                    with self.assertRaisesRegex(ValueError, "synchronous"):
                        self.harness.run_migration_probes(ran.append, self.dir)
                self.assertEqual(ran, [])

    def test_apply_harness_never_opens_or_executes_wall_founder_dossier_probes(self):
        if HERE not in sys.path:
            sys.path.insert(0, HERE)
        import tier

        m = tier.load_map(os.path.join(HERE, "path_map.toml"))
        founder_leaf = "apply_probe_fictional_dossier_secret.py"
        self.assertEqual(tier.classify(f"db/{founder_leaf}", m)[0], "WALL-FOUNDER")
        put(
            self.dir,
            founder_leaf,
            'INSERT_ONLY_TABLES = ("spine.fictional_dossier_table",)\n'
            'def probe(q):\n'
            '    q("RAN_WALL_FOUNDER_FILE")\n',
        )
        tables = set()
        try:
            tables = self.harness.declared_insert_only_tables(self.dir)
        except ValueError as exc:
            self.assertNotIn("fictional_dossier_secret", str(exc))
        self.assertNotIn("spine.fictional_dossier_table", tables)
        called = []
        try:
            self.harness.run_migration_probes(called.append, self.dir)
        except ValueError as exc:
            self.assertNotIn("fictional_dossier_secret", str(exc))
        self.assertEqual(called, [])

    def test_founder_ruling_f5_plain_sync_function_contract_refuses_metaprogramming(self):
        # Positive controls: plain def, lambda, partial, nested partial, wraps of sync fn,
        # and circular __wrapped__ on plain sync functions all execute cleanly.
        allowed = (
            ("plain_def", "def probe(q):\n    q('def')\n", ["def"]),
            ("lambda", "probe = lambda q: q('lam')\n", ["lam"]),
            (
                "partial",
                "import functools\ndef _f(t, q):\n    q(t)\nprobe = functools.partial(_f, 'p1')\n",
                ["p1"],
            ),
            (
                "nested_partial",
                "import functools\ndef _f(a, b, q):\n    q(a + b)\n"
                "probe = functools.partial(functools.partial(_f, 'p'), '2')\n",
                ["p2"],
            ),
            (
                "wraps_plain_sync",
                textwrap.dedent("""\
                    import functools
                    def _base(q):
                        q('w')
                    @functools.wraps(_base)
                    def probe(q):
                        _base(q)
                    """),
                ["w"],
            ),
            (
                "wrapped_cycle_sync",
                "def _a(q):\n    q('c')\ndef _b(q):\n    _a(q)\n"
                "_a.__wrapped__ = _b\n_b.__wrapped__ = _a\nprobe = _a\n",
                ["c"],
            ),
        )
        for label, source, want in allowed:
            with self.subTest(allowed=label):
                with tempfile.TemporaryDirectory() as folder:
                    put(folder, "apply_probe_ok.py", source)
                    seen = []
                    with warnings.catch_warnings():
                        warnings.simplefilter("error", RuntimeWarning)
                        self.harness.run_migration_probes(seen.append, folder)
                    self.assertEqual(seen, want)

        # Refused pre-call with ValueError("synchronous callable") and zero side effects.
        refused = (
            ("method_wrapper_fn_call", "def _f(q):\n    q('BAD')\nprobe = _f.__call__\n"),
            (
                "method_wrapper_partial_call",
                "import functools\ndef _f(q):\n    q('BAD')\nprobe = functools.partial(_f).__call__\n",
            ),
            (
                "class_property_init",
                textwrap.dedent("""\
                    class P:
                        @property
                        def __init__(self):
                            return lambda q: q('BAD')
                    probe = P
                    """),
            ),
            (
                "class_cached_property_init",
                textwrap.dedent("""\
                    import functools
                    class P:
                        @functools.cached_property
                        def __init__(self):
                            return lambda q: q('BAD')
                    probe = P
                    """),
            ),
            (
                "class_partialmethod_new",
                "import functools\nclass P:\n    def _n(cls, q):\n        q('BAD')\n"
                "    __new__ = functools.partialmethod(_n)\nprobe = P\n",
            ),
            (
                "class_custom_descriptor_init",
                "class D:\n    def __get__(self, o, c=None):\n        return lambda q: q('BAD')\n"
                "class P:\n    __init__ = D()\nprobe = P\n",
            ),
            (
                "singledispatch",
                textwrap.dedent("""\
                    import functools
                    @functools.singledispatch
                    def probe(q):
                        q('BAD')
                    """),
            ),
            (
                "singledispatchmethod",
                textwrap.dedent("""\
                    import functools
                    class P:
                        @functools.singledispatchmethod
                        def run(self, q):
                            q('BAD')
                    probe = P().run
                    """),
            ),
            (
                "partial_subclass_slot_shadow",
                "import functools\nclass S(functools.partial):\n    func = lambda self, q: q('BAD')\n"
                "probe = S(lambda q: q('BAD'))\n",
            ),
            (
                "staticmethod_subclass",
                "class S(staticmethod):\n    def __call__(self, q):\n        q('BAD')\n"
                "probe = S(lambda q: q('BAD'))\n",
            ),
            (
                "callable_instance",
                "class C:\n    def __call__(self, q):\n        q('BAD')\nprobe = C()\n",
            ),
            (
                "bound_method",
                "class C:\n    def m(self, q):\n        q('BAD')\nprobe = C().m\n",
            ),
            ("plain_class", "class C:\n    def __init__(self, q):\n        q('BAD')\nprobe = C\n"),
            (
                "metaclass",
                "class M(type):\n    def __call__(cls, q):\n        q('BAD')\n"
                "class C(metaclass=M):\n    pass\nprobe = C\n",
            ),
        )
        for label, source in refused:
            with self.subTest(refused=label):
                with tempfile.TemporaryDirectory() as folder:
                    put(folder, "apply_probe_bad.py", source)
                    seen = []
                    with warnings.catch_warnings():
                        warnings.simplefilter("error", RuntimeWarning)
                        with self.assertRaisesRegex(ValueError, "synchronous callable"):
                            self.harness.run_migration_probes(seen.append, folder)
                    self.assertEqual(seen, [])


if __name__ == "__main__":
    unittest.main()
