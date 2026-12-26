#!/usr/bin/env python3
"""road/test_attack_3879_r2_879d5736_v1.py: independent adversarial witness for PR #3879 Round 2
(`879d5736967cf36e4c21d8799f0cdfbb467ceef1`, isolated migration probe runner and FLOOR-TEST hooks,
#701).

Fictional data only; zero network, zero database, zero wall-clock sleeps; standard library only
(Python 3.12 and 3.14).

Witnesses three blocking defects in `road/apply_probes.py`:
  1. `_run_probe_in_child()` deadlocks indefinitely in unbounded `proc.wait()` on unexpected EOF
     (`road/apply_probes.py:297-299, 417-418`):
     Round 2 removed unbounded `proc.wait()` only from `op="error"` while adding a dedicated
     `except KeyboardInterrupt: exit_code = 130` handler in `_child_main()` that closes `rpc_out`
     without sending `op="error"`. When a probe with a non-daemon thread blocked on an unread pipe
     raises `KeyboardInterrupt` (or closes the RPC output pipe while blocked), the parent reads EOF
     (`not line`) and hangs indefinitely in `rc = proc.wait()` at line 298 instead of raising
     `RuntimeError` and killing/reaping the child in `finally:`. (Line 308 carries the same
     unbounded `proc.wait()` pattern on `op="done"`.)
  2. `_require_sync_probe()` stores raw `id(target)` in `seen` without retaining references to
     visited callables (`road/apply_probes.py:202, 209-212`):
     Ephemeral callable instances produced by descriptor `__get__` calls are freed as soon as the
     loop advances; CPython's allocator reuses their address two hops later (total depth 6, well
     under the 32-hop limit), causing `obj_id in seen` to falsely stop inspection. A descriptor
     chain terminating in `@functools.wraps(async_fn)` or bare `async def __call__` escapes
     pre-call inspection and executes `query("PRE_CALL_SIDE_EFFECT")` against the database.
  3. `_require_sync_probe()` bypasses pre-call inspection for `functools.partialmethod` on class
     `__new__`/`__init__` and skips `__get__` binding for `functools.partialmethod` wrapping
     descriptors, `partialmethod` subclasses, and metaclass `__call__` `partialmethod`s
     (`road/apply_probes.py:191-196, 222-236`):
     (a) Class `getattr(target, "__new__")` / `getattr(target, "__init__")` resolves
         `functools.partialmethod` unbound (`_make_unbound_method()`), hiding `__wrapped__` on both
         Python 3.14 and 3.12 (leaking `query("PRE_CALL_SIDE_EFFECT")` and raising `TypeError` +
         unawaited-coroutine `RuntimeWarning` for `__init__`) and hiding bare async/generator
         `partialmethod` `__init__`/`__new__` on Python 3.12.
     (b) `_push_descriptor_call()` pushes `functools.partialmethod` without calling `__get__`,
         missing descriptors inside `partialmethod.func`, `partialmethod` subclasses overriding
         `__get__`, and metaclass `__call__ = functools.partialmethod(descriptor, ...)`, leaking
         `query("PRE_CALL_SIDE_EFFECT")` on both Python 3.14 and 3.12.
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
    return _load_module("_attack_3879_r2_apply_harness", REPO_ROOT / "db" / "apply_harness.py")


class TestUnexpectedEofDoesNotDeadlockOnLiveChild(unittest.TestCase):
    """Finding 1: `_run_probe_in_child()` must raise `RuntimeError` promptly and kill/reap the
    child on unexpected EOF (`KeyboardInterrupt` with a live non-daemon thread, or closed RPC pipe)
    instead of hanging indefinitely in `proc.wait()`."""

    def test_unexpected_eof_with_blocked_child_raises_runtime_error_and_kills_child(self):
        harness = _load_harness()

        # Positive control: an ordinary early exit (`os._exit(1)`) raises RuntimeError promptly.
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "apply_probe_early_exit.py").write_text(
                "import os\ndef probe(query):\n    os._exit(1)\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(RuntimeError, "exited unexpectedly"):
                harness.run_migration_probes(lambda _sql: None, folder)

        # Attack 1a: probe with a non-daemon thread blocked strictly by construction on an unread
        # pipe raises KeyboardInterrupt -> _child_main closes rpc_out without sending op="error"
        # and blocks forever in threading._shutdown() while parent deadlocks in proc.wait().
        # Attack 1b: probe closes rpc_out while main thread blocks on an unread pipe -> parent
        # reads EOF and deadlocks in proc.wait().
        eof_cases = (
            (
                "keyboard_interrupt_nondaemon_thread",
                """\
                import os
                import threading

                def probe(query):
                    with open({pid_file!r}, "w", encoding="utf-8") as fh:
                        fh.write(str(os.getpid()))
                        fh.flush()
                        os.fsync(fh.fileno())
                    r_fd, _w_fd = os.pipe()
                    threading.Thread(target=os.read, args=(r_fd, 1), daemon=False).start()
                    raise KeyboardInterrupt("fictional interrupt")
                """,
            ),
            (
                "closed_rpc_out_blocked_main",
                """\
                import os
                import sys

                def probe(query):
                    with open({pid_file!r}, "w", encoding="utf-8") as fh:
                        fh.write(str(os.getpid()))
                        fh.flush()
                        os.fsync(fh.fileno())
                    frame = sys._getframe(1)
                    while frame is not None:
                        if "rpc_out" in frame.f_locals:
                            frame.f_locals["rpc_out"].close()
                            break
                        frame = frame.f_back
                    r_fd, _w_fd = os.pipe()
                    os.read(r_fd, 1)
                """,
            ),
        )

        for label, tmpl in eof_cases:
            with self.subTest(case=label):
                with tempfile.TemporaryDirectory() as folder:
                    pid_file = Path(folder) / "child.pid"
                    (Path(folder) / "apply_probe_eof_hang.py").write_text(
                        textwrap.dedent(tmpl).format(pid_file=str(pid_file)),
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
                            from road import apply_probes

                            # The child below never exits: how long the runner waits for its exit code only costs time.
                            assert 0 < apply_probes._CHILD_WAIT_TIMEOUT < 60
                            apply_probes._CHILD_WAIT_TIMEOUT = 0.05
                            try:
                                apply_harness.run_migration_probes(lambda _sql: None, {str(folder)!r})
                            except RuntimeError as exc:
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
                    alive_after = False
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

                    self.assertFalse(
                        hung,
                        f"{label}: _run_probe_in_child() deadlocked in proc.wait() after unexpected "
                        "RPC EOF instead of raising RuntimeError and killing the child",
                    )
                    self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                    self.assertIn("CAUGHT:", proc.stdout)
                    self.assertFalse(alive_after, f"{label}: child process remained alive after EOF")


class TestRequireSyncProbeIdReuseEscape(unittest.TestCase):
    """Finding 2: `_require_sync_probe()` must keep references to visited objects in `seen` so
    CPython allocator `id()` reuse on ephemeral descriptor results cannot abort inspection."""

    def test_ephemeral_descriptor_chain_id_reuse_never_skips_precall_inspection(self):
        harness = _load_harness()

        # Under Founder Ruling F5 (plain synchronous functions / exact functools.partial only),
        # descriptor-chain instances are refused pre-call; plain-function __wrapped__ cycles pass.
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "apply_probe_0001_sync_chain.py").write_text(
                textwrap.dedent("""\
                    class LeafSync:
                        __slots__ = ("n",)
                        def __init__(self, n):
                            self.n = n
                        def __call__(self, query):
                            query("SELECT 'sync-chain-ok';")

                    class ChainNode:
                        __slots__ = ("n",)
                        def __init__(self, n):
                            self.n = n
                        class _Desc:
                            def __get__(self, obj, owner=None):
                                if obj is None:
                                    return self
                                if obj.n > 1:
                                    return ChainNode(obj.n - 1)
                                return LeafSync(0)
                        __call__ = _Desc()

                    probe = ChainNode(6)
                """),
                encoding="utf-8",
            )
            seen = []
            with self.assertRaisesRegex(ValueError, "synchronous callable"):
                harness.run_migration_probes(seen.append, folder)
            self.assertEqual(seen, [])
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "apply_probe_0002_sync_cycle.py").write_text(
                textwrap.dedent("""\
                    def _a(query):
                        query("SELECT 'sync-cycle-ok';")
                    def _b(query):
                        return _a(query)
                    _a.__wrapped__ = _b
                    _b.__wrapped__ = _a
                    probe = _a
                """),
                encoding="utf-8",
            )
            seen = []
            harness.run_migration_probes(seen.append, folder)
            self.assertEqual(seen, ["SELECT 'sync-cycle-ok';"])

        # Attack 2a: 6-hop __slots__ descriptor chain ending in @functools.wraps(async_fn) must
        # refuse pre-call without executing query("PRE_CALL_SIDE_EFFECT").
        wrapped_chain = textwrap.dedent("""\
            import functools

            async def _inner(query):
                assert False, "id-reuse wrapped async probe never ran"

            class LeafWrapped:
                __slots__ = ("n",)
                def __init__(self, n):
                    self.n = n
                @functools.wraps(_inner)
                def __call__(self, query):
                    query("PRE_CALL_SIDE_EFFECT")
                    return _inner(query)

            class ChainNode:
                __slots__ = ("n",)
                def __init__(self, n):
                    self.n = n
                class _Desc:
                    def __get__(self, obj, owner=None):
                        if obj is None:
                            return self
                        if obj.n > 1:
                            return ChainNode(obj.n - 1)
                        return LeafWrapped(0)
                __call__ = _Desc()

            probe = ChainNode(6)
        """)

        # Attack 2b: same 6-hop chain ending in bare async def __call__ must refuse pre-call
        # ("synchronous callable"), not after invoking the chain ("not a coroutine").
        bare_async_chain = textwrap.dedent("""\
            class LeafAsync:
                __slots__ = ("n",)
                def __init__(self, n):
                    self.n = n
                async def __call__(self, query):
                    assert False, "id-reuse bare async probe never ran"

            class ChainNode:
                __slots__ = ("n",)
                def __init__(self, n):
                    self.n = n
                class _Desc:
                    def __get__(self, obj, owner=None):
                        if obj is None:
                            return self
                        if obj.n > 1:
                            return ChainNode(obj.n - 1)
                        return LeafAsync(0)
                __call__ = _Desc()

            probe = ChainNode(6)
        """)

        for label, source in (
            ("id_reuse_wrapped_async_side_effect", wrapped_chain),
            ("id_reuse_bare_async_precall", bare_async_chain),
        ):
            with self.subTest(kind=label):
                with tempfile.TemporaryDirectory() as folder:
                    (Path(folder) / "apply_probe_id_reuse.py").write_text(source, encoding="utf-8")
                    ran = []
                    with self.assertRaisesRegex(
                        ValueError,
                        "synchronous callable",
                        msg=f"{label} escaped pre-call synchronous-callable refusal due to id() reuse",
                    ):
                        harness.run_migration_probes(ran.append, folder)
                    self.assertEqual(
                        ran,
                        [],
                        f"{label} executed query side effects {ran!r} before refusal",
                    )


class TestPreCallSyncInspectionPartialmethodClassAndDescriptors(unittest.TestCase):
    """Finding 3: `_require_sync_probe()` must inspect `functools.partialmethod` on class
    `__new__`/`__init__` and bind `__get__` for `partialmethod` wrapping descriptors,
    `partialmethod` subclasses, and metaclass `__call__` `partialmethod`s."""

    def test_partialmethod_on_class_new_init_and_descriptors_never_leak_side_effects(self):
        harness = _load_harness()

        # Under Founder Ruling F5 (plain synchronous functions / exact functools.partial only),
        # class probes and partialmethod descriptors are refused pre-call.
        for label, source in (
            (
                "sync_init_pm",
                textwrap.dedent("""\
                    import functools

                    class SyncInitPM:
                        def _init(self, tag, query):
                            query(tag)
                        __init__ = functools.partialmethod(_init, "SELECT 'sync-init-pm';")

                    probe = SyncInitPM
                """),
            ),
            (
                "sync_new_pm",
                textwrap.dedent("""\
                    import functools

                    class SyncNewPM:
                        def _new(cls, tag, query):
                            query(tag)
                            return object.__new__(cls)
                        __new__ = functools.partialmethod(_new, "SELECT 'sync-new-pm';")

                    probe = SyncNewPM
                """),
            ),
            (
                "sync_pm_desc",
                textwrap.dedent("""\
                    import functools

                    class SyncCallDesc:
                        def __get__(self, obj, owner=None):
                            if obj is None:
                                return self
                            def _bound(tag, query):
                                query(tag)
                            return _bound

                    class SyncPMDesc:
                        __call__ = functools.partialmethod(SyncCallDesc(), "SELECT 'sync-pm-desc';")

                    probe = SyncPMDesc()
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

        # Attack 3a: wrapped async/generator probes via partialmethod on __init__/__new__,
        # partialmethod(descriptor), partialmethod subclass, and metaclass partialmethod must
        # refuse pre-call with ValueError("synchronous callable") and ZERO query side effects.
        side_effect_cases = (
            (
                "class_init_partialmethod_wraps_async",
                textwrap.dedent("""\
                    import functools

                    async def _inner(query):
                        assert False, "class __init__ partialmethod wrapped async never ran"

                    class Probe:
                        @functools.wraps(_inner)
                        def _init(self, _tag, query):
                            query("PRE_CALL_SIDE_EFFECT")
                            return _inner(query)
                        __init__ = functools.partialmethod(_init, "fictional")

                    probe = Probe
                """),
            ),
            (
                "class_new_partialmethod_wraps_async",
                textwrap.dedent("""\
                    import functools

                    async def _inner(query):
                        assert False, "class __new__ partialmethod wrapped async never ran"

                    class Probe:
                        @functools.wraps(_inner)
                        def _new(cls, _tag, query):
                            query("PRE_CALL_SIDE_EFFECT")
                            return _inner(query)
                        __new__ = functools.partialmethod(_new, "fictional")

                    probe = Probe
                """),
            ),
            (
                "partialmethod_wrapping_descriptor_wraps_async",
                textwrap.dedent("""\
                    import functools

                    async def _inner(query):
                        assert False, "partialmethod descriptor wrapped async never ran"

                    class CallDesc:
                        def __get__(self, obj, owner=None):
                            if obj is None:
                                return self
                            @functools.wraps(_inner)
                            def _bound(_tag, query):
                                query("PRE_CALL_SIDE_EFFECT")
                                return _inner(query)
                            return _bound

                    class Probe:
                        __call__ = functools.partialmethod(CallDesc(), "fictional")

                    probe = Probe()
                """),
            ),
            (
                "partialmethod_subclass_custom_get_wraps_async",
                textwrap.dedent("""\
                    import functools

                    async def _inner(query):
                        assert False, "partialmethod subclass wrapped async never ran"

                    class SubPM(functools.partialmethod):
                        def __get__(self, obj, cls=None):
                            @functools.wraps(_inner)
                            def _bound(query):
                                query("PRE_CALL_SIDE_EFFECT")
                                return _inner(query)
                            return _bound

                    class Probe:
                        __call__ = SubPM(lambda self, _q: None)

                    probe = Probe()
                """),
            ),
            (
                "metaclass_partialmethod_descriptor_wraps_async",
                textwrap.dedent("""\
                    import functools

                    async def _inner(query):
                        assert False, "metaclass partialmethod descriptor wrapped async never ran"

                    class MetaDesc:
                        def __get__(self, obj, owner=None):
                            if obj is None:
                                return self
                            @functools.wraps(_inner)
                            def _bound(_tag, query):
                                query("PRE_CALL_SIDE_EFFECT")
                                return _inner(query)
                            return _bound

                    class Meta(type):
                        __call__ = functools.partialmethod(MetaDesc(), "fictional")

                    class Probe(metaclass=Meta):
                        pass

                    probe = Probe
                """),
            ),
        )

        # Attack 3b: bare async/generator partialmethod on __init__/__new__ and descriptor must
        # refuse pre-call ("synchronous callable"), never raising TypeError or post-call ValueError.
        precall_cases = (
            (
                "partialmethod_wrapping_descriptor_bare_async",
                textwrap.dedent("""\
                    import functools

                    class CallDesc:
                        def __get__(self, obj, owner=None):
                            if obj is None:
                                return self
                            async def _bound(_tag, query):
                                assert False, "partialmethod descriptor bare async never ran"
                            return _bound

                    class Probe:
                        __call__ = functools.partialmethod(CallDesc(), "fictional")

                    probe = Probe()
                """),
            ),
            (
                "class_init_partialmethod_bare_async",
                textwrap.dedent("""\
                    import functools

                    class Probe:
                        async def _init(self, _tag, query):
                            assert False, "class __init__ partialmethod bare async never ran"
                        __init__ = functools.partialmethod(_init, "fictional")

                    probe = Probe
                """),
            ),
            (
                "class_init_partialmethod_bare_gen",
                textwrap.dedent("""\
                    import functools

                    class Probe:
                        def _init(self, _tag, query):
                            assert False, "class __init__ partialmethod bare gen never ran"
                            yield
                        __init__ = functools.partialmethod(_init, "fictional")

                    probe = Probe
                """),
            ),
            (
                "class_new_partialmethod_bare_async",
                textwrap.dedent("""\
                    import functools

                    class Probe:
                        async def _new(cls, _tag, query):
                            assert False, "class __new__ partialmethod bare async never ran"
                        __new__ = functools.partialmethod(_new, "fictional")

                    probe = Probe
                """),
            ),
        )

        for label, source in side_effect_cases + precall_cases:
            with self.subTest(kind=label):
                with tempfile.TemporaryDirectory() as folder:
                    (Path(folder) / "apply_probe_pm_bypass.py").write_text(source, encoding="utf-8")
                    ran = []
                    try:
                        with self.assertRaisesRegex(
                            ValueError,
                            "synchronous callable",
                            msg=f"{label} escaped pre-call synchronous-callable refusal",
                        ):
                            harness.run_migration_probes(ran.append, folder)
                    except TypeError as exc:
                        self.fail(
                            f"{label} escaped pre-call refusal and raised TypeError: {exc} "
                            f"(ran={ran!r})"
                        )
                    self.assertEqual(
                        ran,
                        [],
                        f"{label} executed query side effects {ran!r} before refusal",
                    )


if __name__ == "__main__":
    unittest.main()
