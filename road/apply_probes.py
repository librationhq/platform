"""road/apply_probes.py: standalone migration probe discovery and isolated execution (#701).

Imported only by db/apply_harness.py so the guest-image oracle_ref() AST allowlist
stays closed (and database_ref() never admits road.apply_probes). Standalone probes
execute inside an isolated `python -I -B` child process communicating with the
parent harness via JSON-lines RPC so probe code cannot inspect or mutate parent
globals or load modules into the parent process.

Standard library only; runs on Python 3.12+.
"""
from __future__ import annotations

import _thread
import ast
import atexit
import base64
import collections.abc
import concurrent.futures
import contextvars
import functools
import gc
import inspect
import json
import os
import pathlib
import re
import runpy
import secrets
import selectors
import signal
import subprocess
import sys
import threading
import time
import traceback
import types

if __name__ == "__main__":
    _here = pathlib.Path(__file__).resolve().parent
    for _entry in (str(_here), str(_here.parent)):
        if _entry not in sys.path:
            sys.path.insert(0, _entry)

try:
    from road import scan, tier
except ModuleNotFoundError:
    import scan, tier

DB_DIR = pathlib.Path(__file__).resolve().parent.parent / "db"
_APPLY_PROBE_NAME = getattr(tier, "APPLY_PROBE_NAME", re.compile(r"apply_probe_[a-z0-9][a-z0-9_]*\.py\Z"))
_BINDING_NAME = "INSERT_ONLY_TABLES"
_CHILD_WAIT_TIMEOUT = 1.0  # after an unexpected end of the RPC: the probe is refused either way, this waits for its exit code
# For the exit work that the child runs before `done`, all of it, and again for its exit after `done`: ends a hang only.
# Slow is no fault, and a sound probe on a stalled machine may leave late.
_CHILD_EXIT_HANG = 60.0
_SD_METHOD_PROBE = functools.singledispatchmethod(lambda self, _x: None).__get__(object(), object)
_DISPATCH_CODES = frozenset(
    code
    for code in (
        functools.singledispatch(lambda _x: None).__code__,
        _SD_METHOD_PROBE.__code__ if type(_SD_METHOD_PROBE) is types.FunctionType else None,
    )
    if code is not None
)
_ALLOWED_QUERY_KWARGS = frozenset({"expect_fail", "tenant", "user", "named"})
_RE_RAISED_TYPES = {
    "AssertionError": AssertionError,
    "KeyError": KeyError,
    "RuntimeError": RuntimeError,
    "TypeError": TypeError,
    "ValueError": ValueError,
}
_NAMED_BINDINGS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.ExceptHandler)
_MATCH_NAMED = tuple(getattr(ast, attr) for attr in ("MatchAs", "MatchStar") if hasattr(ast, attr))
_MATCH_MAPPING = (ast.MatchMapping,) if hasattr(ast, "MatchMapping") else ()


def _migration_probe_files(folder):
    m = tier.load_map()
    for path in sorted(pathlib.Path(folder).glob("apply_probe_*.py")):
        try:
            klass, _rule, _wants = tier.measure(f"db/{path.name}", m)
        except (tier.PortableNameError, tier.UnwritablePathError):
            raise ValueError("invalid migration probe file <unreadable path>") from None
        if klass == "WALL-FOUNDER":
            continue
        if not _APPLY_PROBE_NAME.fullmatch(path.name) or path.is_symlink() or not path.is_file():
            raise ValueError(f"invalid migration probe file {scan.shown(path.name)}")
        yield path


def _declared_tables(path):
    """Read at most one unconditional top-level simple literal INSERT_ONLY_TABLES binding."""
    tree = ast.parse(path.read_bytes(), filename=str(path))
    declarations = []
    allowed_targets = set()
    for statement in tree.body:
        if isinstance(statement, ast.Assign):
            if (
                len(statement.targets) == 1
                and isinstance(statement.targets[0], ast.Name)
                and statement.targets[0].id == _BINDING_NAME
            ):
                declarations.append(statement.value)
                allowed_targets.add(id(statement.targets[0]))
        elif isinstance(statement, ast.AnnAssign):
            if (
                statement.simple == 1
                and isinstance(statement.target, ast.Name)
                and statement.target.id == _BINDING_NAME
                and statement.value is not None
            ):
                declarations.append(statement.value)
                allowed_targets.add(id(statement.target))

    for node in ast.walk(tree):
        if isinstance(node, (ast.Global, ast.Nonlocal)) and _BINDING_NAME in node.names:
            raise ValueError(f"{path.name} cannot declare global or nonlocal {_BINDING_NAME}")
        if isinstance(node, ast.NamedExpr) and node.target.id == _BINDING_NAME:
            raise ValueError(f"{path.name} cannot bind {_BINDING_NAME} in an expression")
        if isinstance(node, ast.Name) and node.id == _BINDING_NAME:
            if isinstance(node.ctx, (ast.Store, ast.Del)) and id(node) not in allowed_targets:
                raise ValueError(f"{path.name} must bind {_BINDING_NAME} only once as a top-level literal")
        if isinstance(node, ast.alias) and (node.asname or node.name.split(".")[0]) == _BINDING_NAME:
            raise ValueError(f"{path.name} cannot import into {_BINDING_NAME}")
        if isinstance(node, _NAMED_BINDINGS) and node.name == _BINDING_NAME:
            raise ValueError(f"{path.name} cannot redefine {_BINDING_NAME}")
        if isinstance(node, ast.arg) and node.arg == _BINDING_NAME:
            raise ValueError(f"{path.name} cannot shadow {_BINDING_NAME}")
        if _MATCH_NAMED and isinstance(node, _MATCH_NAMED) and node.name == _BINDING_NAME:
            raise ValueError(f"{path.name} cannot bind {_BINDING_NAME} in a pattern")
        if _MATCH_MAPPING and isinstance(node, _MATCH_MAPPING) and node.rest == _BINDING_NAME:
            raise ValueError(f"{path.name} cannot bind {_BINDING_NAME} in a pattern")

    if not declarations:
        return ()
    if len(declarations) != 1:
        raise ValueError(f"{path.name} needs a single {_BINDING_NAME} assignment")
    tables = ast.literal_eval(declarations[0])
    if not isinstance(tables, tuple) or any(
        not isinstance(table, str) or not re.fullmatch(r"spine\.[a-z_][a-z0-9_]*", table)
        for table in tables
    ):
        raise ValueError(f"{path.name} needs a tuple of schema-qualified {_BINDING_NAME}")
    return tables


def _is_non_sync_function(obj):
    return (
        inspect.isgeneratorfunction(obj)
        or inspect.iscoroutinefunction(obj)
        or inspect.isasyncgenfunction(obj)
    )


def _validate_query_kwargs(kwargs):
    if not isinstance(kwargs, dict):
        raise TypeError("query kwargs must be a dict")
    for key, value in kwargs.items():
        if key not in _ALLOWED_QUERY_KWARGS:
            raise TypeError(f"unsupported psql keyword argument: {key}")
        if key == "expect_fail":
            if type(value) is not bool:
                raise TypeError("expect_fail must be a bool")
        elif key == "user":
            if not isinstance(value, str):
                raise TypeError("user must be a str")
        elif value is not None and not isinstance(value, str):
            raise TypeError(f"{key} must be a str or None")


def _encode_query_request(sql, kwargs):
    if not isinstance(sql, (str, bytes)):
        raise TypeError("sql must be a str or bytes")
    _validate_query_kwargs(kwargs)
    payload = {"op": "query"}
    if isinstance(sql, bytes):
        payload["sql_b64"] = base64.b64encode(sql).decode("ascii")
    else:
        payload["sql"] = sql
    if kwargs:
        payload["kwargs"] = kwargs
    return payload


def _decode_query_request(msg):
    has_sql = "sql" in msg
    has_b64 = "sql_b64" in msg
    if has_sql == has_b64:
        raise TypeError("query RPC requires exactly one of sql or sql_b64")
    if has_sql:
        sql = msg["sql"]
        if not isinstance(sql, str):
            raise TypeError("sql must be a str")
    else:
        raw_b64 = msg["sql_b64"]
        if not isinstance(raw_b64, str):
            raise TypeError("sql_b64 must be a str")
        try:
            sql = base64.b64decode(raw_b64, validate=True)
        except ValueError as exc:
            raise TypeError(f"invalid base64 sql payload: {exc}") from None
    kwargs = msg.get("kwargs", {})
    _validate_query_kwargs(kwargs)
    return sql, kwargs


def _require_sync_probe(probe, name):
    """Enforce the strict plain synchronous function contract (Founder Ruling F5)."""
    stack = [(probe, 0)]
    seen = {}
    while stack:
        target, depth = stack.pop()
        if depth > 32:
            raise ValueError(f"{name} probe callable wrapper nesting is too deep")
        if _is_non_sync_function(target):
            raise ValueError(f"{name} probe must be a plain synchronous callable function")
        obj_id = id(target)
        if obj_id in seen:
            continue
        # Retain visited objects for the whole walk so CPython cannot reuse an id().
        seen[obj_id] = target

        if type(target) is types.FunctionType:
            if (
                target.__code__ in _DISPATCH_CODES
                or isinstance(getattr(target, "registry", None), collections.abc.Mapping)
            ):
                raise ValueError(f"{name} probe must be a plain synchronous callable function")
            wrapped = target.__dict__.get("__wrapped__")
            if wrapped is not None and wrapped is not target:
                stack.append((wrapped, depth + 1))
        elif type(target) is functools.partial:
            inner = functools.partial.func.__get__(target)
            stack.append((inner, depth + 1))
            wrapped = (getattr(target, "__dict__", None) or {}).get("__wrapped__")
            if wrapped is not None and wrapped is not target:
                stack.append((wrapped, depth + 1))
        else:
            raise ValueError(f"{name} probe must be a plain synchronous callable function")


def _reject_deferred_result(result, name):
    if inspect.iscoroutine(result):
        result.close()
        raise ValueError(f"{name} probe must be synchronous, not a coroutine")
    if inspect.isgenerator(result):
        result.close()
        raise ValueError(f"{name} probe must be synchronous, not a generator")
    if inspect.isasyncgen(result):
        raise ValueError(f"{name} probe must be synchronous, not an async generator")
    if isinstance(result, collections.abc.AsyncIterable):
        kind = "async iterator" if isinstance(result, collections.abc.AsyncIterator) else "async iterable"
        raise ValueError(f"{name} probe must be synchronous, not an {kind}")
    if inspect.isawaitable(result):
        closer = getattr(result, "close", None)
        if callable(closer):
            closer()
        raise ValueError(f"{name} probe must be synchronous, not awaitable")
    res_type = type(result)
    if (hasattr(res_type, "__enter__") and hasattr(res_type, "__exit__")) or (
        hasattr(res_type, "__aenter__") and hasattr(res_type, "__aexit__")
    ):
        raise ValueError(f"{name} probe must be synchronous, not a context manager")
    if isinstance(result, concurrent.futures.Future):
        raise ValueError(f"{name} probe must be synchronous, not a Future")
    if isinstance(result, collections.abc.Iterator):
        closer = getattr(result, "close", None)
        if callable(closer):
            closer()
        raise ValueError(f"{name} probe must be synchronous, not an iterator")


def _reject_unfinished_threads(failed, name):
    """`done` means that every check has run: refuse a probe whose thread still runs, or ended with an error.
    A thread that is about to end (a cancelled Timer) has 100 turns of 10 ms to do so. Turns and not a second by the
    clock: a machine that stands still costs one turn. A daemon thread is not waited for by the interpreter either,
    and is not seen here; nor is the error in a future that the probe never asks for its result."""
    main = threading.main_thread()
    for _turn in range(100):
        running = [t for t in threading.enumerate() if t is not main and not t.daemon]
        if not running:
            break
        running[0].join(0.01)
    else:
        raise ValueError(f"{name} probe must be synchronous: it left a thread running")
    if failed:
        raise failed[0]


def _heard(failed, show, value_of):
    """A hook that keeps the error it is told of, and then does what `show` does."""
    def hook(*args, **kwargs):
        value = value_of(*args)
        if not (show is threading.__excepthook__ and isinstance(value, SystemExit)):  # so a thread may end itself
            failed.append(RuntimeError("an error without a value") if value is None else value)
        return show(*args, **kwargs)
    return hook


def _run_exit_work(failed, name, on_sys):
    """Run what waits for the interpreter's exit now, before `done`, while the parent still answers a query and hears
    of a check that fails: exit handlers, finalizers, the processes that multiprocessing waits for, and `__del__` of
    what only the probe's file held, or hung on `sys` (all but the names `on_sys`): nothing is heard once that goes.
    Exit work can leave more of its kind, so this goes on until none is left.
    An object that the probe hung on something that lives on, a module say, is deleted after `done` only: when its
    `__del__` fails, the child leaves with status 1. A daemon thread or process is ended, not waited for."""
    import multiprocessing.process  # here, not in the parent, which has no use for it

    processes = []

    class Children(set):
        def add(self, process):
            super().add(process)
            if not process.daemon:
                processes.append(process)

    multiprocessing.process._children, left = Children(), multiprocessing.process._children
    for process in left:
        multiprocessing.process._children.add(process)
    hooks, register, later = threading._threading_atexits, atexit.register, []

    def register_later(handler, *args, **kwargs):  # atexit forgets, without a run, what is registered while it runs
        later.append((handler, args, kwargs))
        return handler

    sys.unraisablehook = _heard(failed, sys.__unraisablehook__, lambda args: args.exc_value)  # again: a probe may replace it
    sys.excepthook = _heard(failed, sys.excepthook, lambda _kind, value, _trace: value)  # weakref.finalize
    print_exc = traceback.print_exc
    traceback.print_exc = _heard(failed, print_exc, lambda *_: sys.exc_info()[1])  # multiprocessing.util
    atexit.register = register_later
    for _turn in range(10):
        _reject_unfinished_threads(failed, name)
        while later:
            handler, args, kwargs = later.pop(0)
            register(handler, *args, **kwargs)
        while hooks:  # threading's own, which come before those of atexit
            try:
                hooks.pop()()
            except BaseException as exc:
                failed.append(exc)
        atexit._run_exitfuncs()
        getattr(_thread, "_shutdown", int)()  # from 3.13 on: waits for a thread that `threading` does not list
        for added in vars(sys).keys() - on_sys:
            delattr(sys, added)
        gc.collect()
        _reject_unfinished_threads(failed, name)
        while processes:
            process = processes.pop()
            process.join()
            if process.exitcode not in (0, -signal.SIGTERM):  # SIGTERM: the probe ended it
                raise ValueError(f"{name} probe left a process that ended with status {process.exitcode}")
        if not (hooks or later or atexit._ncallbacks()):
            break
    else:
        raise ValueError(f"{name} probe must be synchronous: its exit work leaves more exit work without end")

    def fails_after_done(args, show, leave):
        show(args)
        leave(1)

    # No hook of this module stays, and the last one has none of its globals: one that holds them keeps what the probe
    # hung on this module from being deleted at all.
    atexit.register, traceback.print_exc = register, print_exc
    sys.excepthook, threading.excepthook = sys.__excepthook__, threading.__excepthook__
    multiprocessing.process._children = set(multiprocessing.process._children)
    sys.unraisablehook = types.FunctionType(fails_after_done.__code__, {}, None, (sys.__unraisablehook__, os._exit))


def _raise_remote_error(error_type, message):
    if not isinstance(error_type, str) or not isinstance(message, str):
        raise RuntimeError("invalid probe error RPC payload")
    exc_cls = _RE_RAISED_TYPES.get(error_type, RuntimeError)
    if exc_cls is RuntimeError and error_type and error_type != "RuntimeError":
        raise RuntimeError(f"{error_type}: {message}")
    raise exc_cls(message)


def _run_probe_in_child(path, query):
    nonce = secrets.token_hex(32)
    proc = subprocess.Popen(
        [sys.executable, "-I", "-B", str(pathlib.Path(__file__).resolve()), "--run-probe", str(path)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        encoding="utf-8",
    )
    held, ends = b"", None  # what is read and not used yet; when exit work has to be over
    unending = f"{path.name} probe left work for its exit that did not end (timed out)"

    def next_line():
        """The child's next line, or what there is at the end of the pipe. A blocking read would have no end when the
        child's exit work hangs, also not by killing it: a process that it forked holds the pipe open."""
        nonlocal held
        with selectors.DefaultSelector() as selector:
            selector.register(proc.stdout, selectors.EVENT_READ)
            while b"\n" not in held:
                if ends is not None and not selector.select(max(0, ends - time.monotonic())):
                    raise RuntimeError(unending)
                more = os.read(proc.stdout.fileno(), 65536)
                if not more:
                    break
                held += more
        line, newline, held = held.partition(b"\n")
        return (line + newline).decode("utf-8")

    try:
        proc.stdin.write(json.dumps({"nonce": nonce}) + "\n")
        proc.stdin.flush()
        while True:
            line = next_line()
            if not line:
                try:
                    rc = proc.wait(timeout=_CHILD_WAIT_TIMEOUT)
                except subprocess.TimeoutExpired:
                    raise RuntimeError(f"{path.name} probe exited unexpectedly (timed out)") from None
                raise RuntimeError(f"{path.name} probe exited unexpectedly (rc={rc})")
            msg = json.loads(line)
            if not isinstance(msg, dict):
                raise RuntimeError(f"{path.name} probe sent invalid RPC message")
            got_nonce = msg.get("nonce")
            if not isinstance(got_nonce, str) or not secrets.compare_digest(got_nonce, nonce):
                raise RuntimeError(f"{path.name} probe sent unauthenticated RPC message")
            op = msg.get("op")
            if op == "leaving":
                ends = ends or time.monotonic() + _CHILD_EXIT_HANG
                continue
            if op == "done":
                try:
                    rc = proc.wait(timeout=_CHILD_EXIT_HANG)
                except subprocess.TimeoutExpired:
                    raise RuntimeError(f"{path.name} probe did not exit after done (timed out)") from None
                if rc != 0:
                    raise RuntimeError(f"{path.name} probe exited with status {rc}")
                return
            if op == "error":
                _raise_remote_error(msg.get("type", "RuntimeError"), msg.get("msg", ""))
            if op == "query":
                if ends is not None and time.monotonic() > ends:
                    raise RuntimeError(unending)
                sql, kwargs = _decode_query_request(msg)
                try:
                    value = query(sql, **kwargs) if kwargs else query(sql)
                except SystemExit:
                    raise
                except Exception as exc:
                    reply = {"ok": False, "type": type(exc).__name__, "msg": str(exc)}
                else:
                    reply = {"ok": True, "value": value}
                proc.stdin.write(json.dumps(reply) + "\n")
                proc.stdin.flush()
            else:
                raise RuntimeError(f"{path.name} probe sent invalid RPC op")
    finally:
        if proc.stdin is not None:
            try:
                proc.stdin.close()
            except OSError:
                pass
        if proc.stdout is not None:
            try:
                proc.stdout.close()
            except OSError:
                pass
        if proc.poll() is None:
            try:
                proc.kill()
            except OSError:
                pass
        try:
            proc.wait()
        except OSError:
            pass


def run_migration_probes(query, folder=DB_DIR):
    """Run standalone probe(psql) callbacks in isolated `-I -B` child processes."""
    for path in _migration_probe_files(folder):
        _declared_tables(path)
        _run_probe_in_child(path, query)


def declared_insert_only_tables(folder=DB_DIR):
    return {table for path in _migration_probe_files(folder) for table in _declared_tables(path)}


def _child_send(rpc_out, nonce, payload):
    rpc_out.write(json.dumps({**payload, "nonce": nonce}) + "\n")
    rpc_out.flush()


def _run_probe(path, query):
    """In the child. What the probe's file holds is free again when this returns."""
    tables = _declared_tables(path)
    module = runpy.run_path(str(path), run_name=f"db.{path.stem}")
    probe = module.get("probe")
    if module.get(_BINDING_NAME, ()) != tables:
        raise ValueError(f"{path.name} needs a literal {_BINDING_NAME} assignment")
    if (probe is None and not tables) or (probe is not None and not callable(probe)):
        raise ValueError(f"{path.name} needs a callable probe or an insert-only table declaration")
    if probe is not None:
        _require_sync_probe(probe, path.name)
        _reject_deferred_result(probe(query), path.name)


def _child_main(probe_path_text):
    rpc_in_fd = os.dup(0)
    rpc_out_fd = os.dup(1)
    devnull_fd = os.open(os.devnull, os.O_RDONLY)
    try:
        os.dup2(devnull_fd, 0)
        os.dup2(2, 1)
    finally:
        os.close(devnull_fd)
    rpc_in = os.fdopen(rpc_in_fd, "r", encoding="utf-8")
    rpc_out = os.fdopen(rpc_out_fd, "w", encoding="utf-8", buffering=1)
    old_stdin, old_stdout = sys.stdin, sys.stdout
    devnull_stream = open(os.devnull, "r", encoding="utf-8")
    sys.stdin = devnull_stream
    sys.stdout = sys.stderr

    nonce = ""
    try:
        handshake_line = rpc_in.readline()
        if not handshake_line:
            return 2
        handshake = json.loads(handshake_line)
        if not isinstance(handshake, dict) or not isinstance(handshake.get("nonce"), str) or not handshake["nonce"]:
            return 2
        nonce = handshake["nonce"]

        def _rpc_query(sql, **kwargs):
            _child_send(rpc_out, nonce, _encode_query_request(sql, kwargs))
            reply_line = rpc_in.readline()
            if not reply_line:
                raise RuntimeError("parent harness closed RPC channel")
            reply = json.loads(reply_line)
            if not reply.get("ok"):
                _raise_remote_error(reply.get("type", "RuntimeError"), reply.get("msg", ""))
            return reply.get("value")

        exit_code = 0
        failed = []  # the errors that no caller of the probe can catch
        threading.excepthook = _heard(failed, threading.__excepthook__, lambda args: args.exc_value)
        sys.unraisablehook = _heard(failed, sys.__unraisablehook__, lambda args: args.exc_value)
        try:
            path = pathlib.Path(probe_path_text)
            on_sys = set(vars(sys))
            contextvars.copy_context().run(_run_probe, path, _rpc_query)  # its context variables go with it
            _child_send(rpc_out, nonce, {"op": "leaving"})
            _run_exit_work(failed, path.name, on_sys)
            _child_send(rpc_out, nonce, {"op": "done"})
        except KeyboardInterrupt:
            exit_code = 130
        except BaseException as exc:
            _child_send(rpc_out, nonce, {"op": "error", "type": type(exc).__name__, "msg": str(exc)})
            exit_code = 1
        return exit_code
    finally:
        sys.stdin = old_stdin
        sys.stdout = old_stdout
        devnull_stream.close()
        rpc_in.close()
        rpc_out.close()


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--run-probe":
        raise SystemExit(_child_main(sys.argv[2]))
    raise SystemExit(2)
