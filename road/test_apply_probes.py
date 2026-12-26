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

    def leave(self, start, query):
        """Run a probe that does `start`: it leaves something behind. `check(1, 1)` holds, `check(1, 2)` fails."""
        put(self.dir, "apply_probe_example.py", textwrap.dedent(f"""\
            import atexit, multiprocessing, os, signal, sys, threading, weakref
            unread, _never_written = os.pipe()
            def check(one, other):
                assert one == other, "the late check failed"
            def after_done(one, other):
                threading.main_thread().join()
                check(one, other)
            class Kept:
                def __init__(self, act, *args):
                    self.act = act, args
                def __del__(self):
                    self.act[0](*self.act[1])
            def probe(query):
                {start}
            """))
        self.harness.run_migration_probes(query, self.dir)

    def test_a_sound_probe_may_leave_late(self):
        """After `done` the child still has to shut its interpreter down. A machine that stalls it there for half a minute
        says nothing against the probe."""
        class Late(subprocess.Popen):  # its exit is seen only by who waits 30 s or more; the 30 s do not pass
            def wait(self, timeout=None):
                if timeout is not None and timeout < 30:
                    raise subprocess.TimeoutExpired(self.args, timeout)
                return super().wait(timeout)

        seen = []
        with patch.object(self.harness.apply_probes.subprocess, "Popen", Late):
            self.leave("query('SELECT 1')", seen.append)
        self.assertEqual(seen, ["SELECT 1"])

    def test_a_child_that_never_leaves_after_done_is_refused_and_killed(self):
        started = []

        class Soon(subprocess.Popen):  # who waits with a bound gives up after 50 ms, enough for a child that never leaves
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                started.append(self)
                self.guard = threading.Timer(60, self.kill)  # frees a runner that waits without a bound: a wrong answer
                self.guard.daemon = True
                self.guard.start()

            def wait(self, timeout=None):
                return super().wait(timeout and min(timeout, 0.05))

        for label, start in (
            ("thread", "threading.Thread(target=os.read, args=(unread, 1)).start()"),
            ("handler", "atexit.register(os.read, unread, 1)"),
            ("object", "os.kept = Kept(os.read, unread, 1)"),
        ):
            with self.subTest(label), patch.object(self.harness.apply_probes.subprocess, "Popen", Soon):
                started.clear()
                with self.assertRaisesRegex(RuntimeError, "did not exit after done"):
                    self.leave(start, self.fail)
                started[0].guard.cancel()
                self.assertEqual([p.returncode for p in started], [-signal.SIGKILL])

    def test_a_late_check_that_fails_is_heard(self):
        """No caller of the probe can catch these errors, and `done` may be said before them: the exit status tells."""
        for label, start in (
            ("thread that is joined", "late = threading.Thread(target=check, args=(1, 2)); late.start(); late.join()"),
            ("thread", "threading.Thread(target=after_done, args=(1, 2)).start()"),
            ("exit handler", "atexit.register(check, 1, 2)"),
            ("finalizer", "weakref.finalize(os, check, 1, 2)"),
            ("object of the file", "global kept; kept = Kept(check, 1, 2)"),
            ("object on another module", "os.kept = Kept(check, 1, 2)"),
            ("exit handler, its hook replaced", "sys.unraisablehook = print; atexit.register(check, 1, 2)"),
            ("finalizer, its hook replaced", "sys.excepthook = print; weakref.finalize(os, check, 1, 2)"),
            ("a question to the database, which is answered no more", "atexit.register(query, 'SELECT 1')"),
        ):
            with self.subTest(label):
                seen = []
                with self.assertRaisesRegex(RuntimeError, r"exited (with status 1|unexpectedly \(rc=1\))$"):
                    self.leave(start, seen.append)
                self.assertEqual(seen, [])

    def test_what_ends_well_after_the_probe_is_accepted(self):
        for label, start in (
            ("thread", "threading.Thread(target=after_done, args=(1, 1)).start()"),
            ("thread that ends itself", "threading.Thread(target=sys.exit).start()"),
            ("exit handler", "atexit.register(check, 1, 1)"),
            ("finalizer", "weakref.finalize(os, check, 1, 1)"),
            ("object", "os.kept = Kept(check, 1, 1)"),
            ("process that is joined", "late = multiprocessing.get_context('fork').Process(target=check, args=(1, 1)); "
             "late.start(); late.join()"),
        ):
            with self.subTest(label):
                self.leave(start, self.fail)

    def test_a_process_that_is_left_running_is_refused_and_ended(self):
        """It holds the pipe `alive` open, and writes to it only when nobody has ended it after 20 s."""
        alive = os.path.join(self.dir, "alive")
        os.mkfifo(alive)
        reader = os.open(alive, os.O_RDONLY | os.O_NONBLOCK)
        self.addCleanup(os.close, reader)
        with self.assertRaisesRegex(ValueError, "it left a process running"):
            self.leave(textwrap.indent(textwrap.dedent(f"""\
                alive = os.open({alive!r}, os.O_WRONLY)
                def stay():
                    os.close(1), os.close(2)  # the test's own output: whoever reads it would wait for this process
                    signal.signal(signal.SIGALRM, lambda *_: (os.write(alive, b"still there"), os._exit(0)))
                    signal.alarm(20)
                    while True:
                        os.read(unread, 1)
                multiprocessing.get_context("fork").Process(target=stay).start()
                """), " " * 16).strip(), self.fail)
        os.set_blocking(reader, True)
        self.assertEqual(os.read(reader, 100), b"")  # its end: no process holds the pipe any more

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
