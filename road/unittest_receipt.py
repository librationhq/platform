"""A worker's optional JSONL receipt, written by the outer unittest runner.

Only identities, repository-relative assertion coordinates, and result metadata
belong here. Output from tests, including other unittest runners, is separate.
An exit without a preceding result is an incomplete run, including exit zero.
Readers can consume complete lines during a run. Module activity is a stack:
a module start may enclose teardown of the preceding module. A module_end
closes its matching start. A result or exit closes all activity.
"""
from collections import deque
from contextlib import ExitStack, contextmanager, suppress
import errno
import json
import os
from pathlib import Path
import re
import signal
import stat
import sys
from time import monotonic  # by its own name: a test may replace time.monotonic, and what is measured here stays real
from typing import NamedTuple
import unittest

MAX_EVENT = 256 * 1024
MAX_SPOOL = 32 * 1024 * 1024
MAX_PLAN = 256 * 1024
MAX_WORKERS = 16
_MAX_NUMBER = 2**31 - 1
_SOURCE = re.compile(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*[.]py")
_BOOTSTRAP = "import runpy, sys; runpy.run_path(sys.argv.pop(1), run_name='__main__')"
_OUTCOMES = ("ok", "skipped", "expected failure")
_FAILURE_LABELS = {"assertion": "FAIL", "error": "ERROR", "unexpected_success": "UNEXPECTED SUCCESS"}
_PHASES = frozenset({"load", "module_setup", "class_setup", "test", "class_teardown", "module_teardown"})
_EVENTS = frozenset({"start", "module", "module_end", "failure", "result", "exit"})


class ReceiptVerdict(NamedTuple):
    ok: bool
    code: int
    recorded_exit: int | None
    tests: int
    errors: tuple[str, ...]
    tail: tuple[str, ...]


def _require_leaf(name):
    leaf = os.fspath(name)
    if (not isinstance(leaf, str) or not leaf or leaf in (".", "..")
            or "/" in leaf or (os.sep != "/" and os.sep in leaf)
            or (os.altsep and os.altsep in leaf)):
        raise ValueError(f"expected a basename leaf: {name!r}")
    return leaf


class PinnedDirectory:
    """A receipt directory pinned by an open O_NOFOLLOW directory file descriptor."""

    def __init__(self, path, dir_fd, identity):
        self.path = Path(path)
        self.dir_fd = dir_fd
        self.identity = identity

    def verify(self):
        """Fail closed if the pinned path was renamed, removed, or swapped."""
        if self.dir_fd is None:
            raise OSError(errno.EBADF, "pinned directory is closed", os.fspath(self.path))
        st = os.lstat(os.fspath(self.path))
        if not stat.S_ISDIR(st.st_mode) or (st.st_dev, st.st_ino) != self.identity:
            raise OSError(errno.ELOOP, "receipt directory changed or replaced", os.fspath(self.path))

    def close(self):
        if self.dir_fd is not None:
            fd, self.dir_fd = self.dir_fd, None
            os.close(fd)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False


def pin_directory(directory):
    """Open an existing non-symlink directory and pin its (dir_fd, (st_dev, st_ino))."""
    path = Path(os.path.abspath(os.fspath(directory)))
    flags = (os.O_RDONLY
             | getattr(os, "O_DIRECTORY", 0)
             | getattr(os, "O_NOFOLLOW", 0))
    dir_fd = os.open(os.fspath(path), flags)
    try:
        st = os.fstat(dir_fd)
        if not stat.S_ISDIR(st.st_mode):
            raise OSError(errno.ENOTDIR, "not a directory", os.fspath(path))
        pinned = PinnedDirectory(path, dir_fd, (st.st_dev, st.st_ino))
        pinned.verify()
        return pinned
    except BaseException:
        os.close(dir_fd)
        raise


def open_regular(path, mode="rb", *, dir_fd=None, expected_identity=None):
    """Open an existing regular file without following symlinks or blocking on FIFOs."""
    flags_by_mode = {
        "rb": os.O_RDONLY,
        "r+b": os.O_RDWR,
        "ab": os.O_WRONLY | os.O_APPEND,
    }
    if mode not in flags_by_mode:
        raise ValueError(f"unsupported mode: {mode!r}")
    target = _require_leaf(path) if dir_fd is not None else os.fspath(path)
    flags = (flags_by_mode[mode]
             | getattr(os, "O_NOFOLLOW", 0)
             | getattr(os, "O_NONBLOCK", 0)
             | getattr(os, "O_BINARY", 0))
    fd = os.open(target, flags, dir_fd=dir_fd)
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise OSError(errno.EINVAL, "not a regular file", target)
        if expected_identity is not None and (st.st_dev, st.st_ino) != expected_identity:
            raise OSError(errno.EINVAL, "receipt file identity changed", target)
        if hasattr(os, "set_blocking"):
            os.set_blocking(fd, True)
    except BaseException:
        os.close(fd)
        raise
    return os.fdopen(fd, mode)


def open_regular_under(root, rel_parts, mode="rb"):
    """Open a regular file under root via component-wise O_NOFOLLOW dir_fd traversal."""
    if isinstance(rel_parts, (str, bytes)):
        raise TypeError("rel_parts must be a sequence of path components, not str/bytes")
    parts = tuple(_require_leaf(part) for part in rel_parts)
    if not parts:
        raise ValueError("rel_parts must not be empty")
    dir_flags = (os.O_RDONLY
                 | getattr(os, "O_DIRECTORY", 0)
                 | getattr(os, "O_NOFOLLOW", 0))
    root_path = os.path.abspath(os.fspath(root))
    current_fd = os.open(root_path, dir_flags)
    try:
        if not stat.S_ISDIR(os.fstat(current_fd).st_mode):
            raise OSError(errno.ENOTDIR, "not a directory", root_path)
        for part in parts[:-1]:
            next_fd = os.open(part, dir_flags, dir_fd=current_fd)
            prev_fd, current_fd = current_fd, next_fd
            os.close(prev_fd)
            if not stat.S_ISDIR(os.fstat(current_fd).st_mode):
                raise OSError(errno.ENOTDIR, "not a directory", part)
        return open_regular(parts[-1], mode, dir_fd=current_fd)
    finally:
        os.close(current_fd)


def _parse_event(line):
    try:
        event = json.loads(line.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError, RecursionError):
        return None
    if type(event) is not dict:
        return None
    kind = event.get("event")
    if not isinstance(kind, str) or kind not in _EVENTS:
        return None
    if kind == "start":
        worker = event.get("worker")
        modules = event.get("modules")
        if (type(worker) is not int or not (1 <= worker <= _MAX_NUMBER)
                or not isinstance(modules, list)
                or not all(m is None or isinstance(m, str) for m in modules)):
            return None
    elif kind in ("module", "module_end"):
        if "module" not in event:
            return None
        module = event["module"]
        phase = event.get("phase")
        if (module is not None and not isinstance(module, str)) or not isinstance(phase, str) or phase not in _PHASES:
            return None
    elif kind == "failure":
        failure_kind = event.get("kind")
        if (not isinstance(failure_kind, str) or failure_kind not in _FAILURE_LABELS
                or "assertion" not in event or "test" not in event):
            return None
        if event["test"] is not None and not isinstance(event["test"], str):
            return None
        if event["assertion"] is not None and type(event["assertion"]) is not dict:
            return None
    elif kind == "result":
        tests = event.get("tests")
        if type(tests) is not int or not (0 <= tests <= _MAX_NUMBER) or type(event.get("success")) is not bool:
            return None
    elif kind == "exit":
        code = event.get("code")
        if type(code) is not int or not (-_MAX_NUMBER <= code <= _MAX_NUMBER):
            return None
    return event


def _format_failure_event(event):
    name = _name(event.get("test"))
    kind = event["kind"]
    module = _name(event.get("module"))
    label = f"{name.rsplit('.', 1)[-1]} ({name})" if name else module or "outer fixture or loader"
    site = event["assertion"]
    if (isinstance(site, dict)
            and isinstance(path := site.get("path"), str) and _SOURCE.fullmatch(path)
            and type(number := site.get("line")) is int and number > 0):
        label += f" at {path}:{number}"
    return f"{_FAILURE_LABELS[kind]}: {label}"


def log_lines(stream, *, failures_only=False):
    """Render only completed outer result events, with no child prose."""
    while True:
        try:
            offset = stream.tell()
            line = stream.readline(MAX_EVENT + 1)
        except OSError:
            yield "ERROR: malformed receipt (unreadable stream)"
            return
        if not line:
            return
        if len(line) > MAX_EVENT:
            yield "ERROR: malformed receipt record"
            return
        if not line.endswith(b"\n"):
            try:
                stream.seek(offset)
            except OSError:
                yield "ERROR: malformed receipt (unreadable stream)"
            return
        event = _parse_event(line)
        if event is None:
            yield "ERROR: malformed receipt record"
            return
        if event["event"] == "failure":
            yield _format_failure_event(event)
        elif not failures_only and event["event"] == "module_end":
            name = _name(event.get("test"))
            outcome = event.get("outcome")
            if name is not None and isinstance(outcome, str) and outcome in _OUTCOMES:
                yield f"{name.rsplit('.', 1)[-1]} ({name}) ... {outcome}"


def command(path, unittest_args, *, active_fd=None, timing_fd=None):
    # Keep the worker's tree on the import path as python -m unittest does.
    opts = []
    if active_fd is not None:
        opts.extend(["--active-test-fd", str(active_fd)])
    if timing_fd is not None:
        opts.extend(["--timing-fd", str(timing_fd)])
    return [sys.executable, "-c", _BOOTSTRAP, str(Path(__file__).resolve()), str(path), *opts, *unittest_args]


@contextmanager
def _seconds_per_test(result, unit, stream):
    """Write each outer test's seconds, and the seconds before each class's first test (its set-up, the import, the
    tear-down of the class before). Names only: nothing a test printed is here."""
    start, stop = result.startTest, result.stopTest
    last, began, current = monotonic(), 0.0, None

    def write(cls, test, seconds):
        stream.write(json.dumps({"unit": unit, "class": f"{cls.__module__}.{cls.__qualname__}", "test": test,
                                 "seconds": round(seconds, 3)}) + "\n")
        stream.flush()

    def start_test(test):
        nonlocal began, current
        began = monotonic()
        if type(test) is not current:
            current = type(test)
            write(current, None, began - last)
        start(test)

    def stop_test(test):
        nonlocal last
        stop(test)
        last = monotonic()
        write(type(test), getattr(test, "_testMethodName", None) or "", last - began)

    result.startTest, result.stopTest = start_test, stop_test
    try:
        yield
    finally:
        del result.startTest, result.stopTest


def _reds(result):
    """How many times the result was told of something that makes it not successful."""
    return len(result.failures) + len(result.errors) + len(result.unexpectedSuccesses)


DATABASE = "packages.spine.tests.db_util"  # the helper that starts a process's test database


def _builds():
    """The seconds of each database this process has built so far, as the helper keeps them; None where it keeps none."""
    helper = sys.modules.get(DATABASE)
    try:
        return [] if helper is None else [float(seconds) for seconds in helper.BUILDS]
    except (AttributeError, TypeError, ValueError):
        return None


def _starts(before, after, seconds):
    """What a target of `seconds` paid for its process's first database, and for later ones; None where nobody can say.
    It only measures: a target reports its seconds and its tests with or without it."""
    if before is None or after is None:
        return None
    new = after[len(before):] if after[:len(before)] == before else after  # a test may have loaded the helper anew
    first = new[0] if new and not before else 0.0
    return (first, sum(new) - first) if all(s >= 0 for s in new) and sum(new) <= seconds + 0.01 else None


def timed_group_suite(suite_base=unittest.TestSuite, *, stop_at_red=False):
    """Build a TestSuite subclass that loads, runs, tears down, and times each target independently.
    Only a target that ran to its end gets a time: not one that an exception or `result.stop()` cut short.
    A target with a red test is named as red by the name it was given, which an inherited test's id does not show.
    What a target paid for the start of the test database is written beside its time (`_starts`).
    stop_at_red: start no further target once one is red, or once the job has said with SIGUSR1 that it is stopped."""
    class GroupSuite(suite_base):
        def __init__(self, names, loader, stream):
            super().__init__()
            self._names = list(names)
            self._loader = loader
            self._stream = stream

        def run(self, result, debug=False):
            for name in self._names:
                if result.shouldStop or (stop_at_red and not result.wasSuccessful()):
                    break
                started, built = monotonic(), _builds()
                tests_before, red_before = result.testsRun, _reds(result)
                try:
                    with _seconds_per_test(result, name, self._stream):
                        loaded = self._loader.loadTestsFromName(name)
                        suite_base([loaded]).run(result, debug=debug)
                finally:
                    if _reds(result) > red_before:
                        self._stream.write(json.dumps({"red": name}) + "\n")
                        self._stream.flush()
                        with suppress(OSError):  # a line of output, for the reader looks at the times when one comes
                            os.write(2, b"\n")
                    result._testRunEntered = False
                    result._previousTestClass = None
                    result._moduleSetUpFailed = False
                if not result.shouldStop:
                    seconds = monotonic() - started
                    if starts := _starts(built, _builds(), seconds):
                        self._stream.write(json.dumps({"start": name, "first": starts[0], "again": starts[1]}) + "\n")
                    self._stream.write(
                        json.dumps([name, seconds, result.testsRun - tests_before]) + "\n"
                    )
                    self._stream.flush()
            return result

    class StopAtRed(GroupSuite):
        def run(self, result, debug=False):
            stopped = []

            def stop(number, _frame):
                stopped.append(number)
                result.stop()
                result.printErrors()  # the runner prints none after an interrupt, and the test may be slow to end
                os.killpg(0, signal.SIGINT)  # this process and its children

            # SIGINT keeps Python's own handler, as without stop_at_red: a test may interrupt itself and pass.
            signal.signal(signal.SIGINT, signal.default_int_handler)  # a job started in the background ignores it
            signal.signal(signal.SIGUSR1, stop)
            try:
                super().run(result, debug)
            finally:  # the tracebacks and the database's removal are left: no stop may cut them
                signal.signal(signal.SIGUSR1, signal.SIG_IGN)
            if stopped:  # a test swallowed the interrupt: its module was cut short all the same
                raise KeyboardInterrupt
            return result

    return StopAtRed if stop_at_red else GroupSuite


def _write(stream, event, **fields):
    stream.write((json.dumps(dict(event=event, **fields), ensure_ascii=True) + "\n").encode("ascii"))
    stream.flush()


def _name(value):
    if isinstance(value, str) and all(part.isidentifier() for part in value.split(".")):
        return value
    return None


def _test_name(test):
    # Fixture holders and loader placeholders never ran as tests.
    if isinstance(test, unittest.TestCase) and type(test).__module__ != "unittest.loader":
        return _name(unittest.TestCase.id(test))
    return None


def _requested_module(tree, name):
    # A loader placeholder can keep only the failed component of a dotted
    # name. The original request is the evidence of which file was selected.
    module = _name(name)
    while module and "." in module:
        source = tree.joinpath(*module.split(".")).with_suffix(".py")
        if source.is_file() and source.resolve().is_relative_to(tree):
            return module
        module, _, _ = module.rpartition(".")
    return None


def _assertion(tree, error):
    site = None
    frame = error[2]
    while frame:
        path = Path(frame.tb_frame.f_code.co_filename)
        line = frame.tb_lineno
        frame = frame.tb_next
        if not path.is_relative_to(tree) or line <= 0:
            continue
        try:
            source = path.resolve(strict=True)
        except (OSError, RuntimeError, ValueError):
            continue
        if source.is_relative_to(tree):
            relative = source.relative_to(tree).as_posix()
            if _SOURCE.fullmatch(relative) and source.is_file():
                site = dict(path=relative, line=line)
    return site


def prepare(directory, lanes, started_at):
    lanes = list(lanes)
    if not lanes or len(lanes) > MAX_WORKERS:
        raise ValueError(f"lanes must contain between 1 and {MAX_WORKERS} workers")
    seen_workers = set()
    for worker, _modules in lanes:
        if type(worker) is not int or not (1 <= worker <= MAX_WORKERS) or worker in seen_workers:
            raise ValueError(f"worker IDs must be unique integers in 1..{MAX_WORKERS}")
        seen_workers.add(worker)
    path = Path(os.path.abspath(os.fspath(directory)))
    if os.path.islink(os.fspath(path)):
        raise FileExistsError(errno.EEXIST, "receipt directory is a symlink", os.fspath(path))
    os.mkdir(os.fspath(path), 0o700)
    pinned = pin_directory(path)
    try:
        plan = dict(started_at=started_at, lanes=[f"{worker}:" + ",".join(modules) for worker, modules in lanes])
        flags = (os.O_WRONLY | os.O_CREAT | os.O_EXCL
                 | getattr(os, "O_NOFOLLOW", 0)
                 | getattr(os, "O_BINARY", 0))
        fd = os.open("lanes.tmp", flags, 0o600, dir_fd=pinned.dir_fd)
        with os.fdopen(fd, "w", encoding="ascii") as stream:
            json.dump(plan, stream, ensure_ascii=True)
        os.rename("lanes.tmp", "lanes.json", src_dir_fd=pinned.dir_fd, dst_dir_fd=pinned.dir_fd)
        pinned.verify()
    except BaseException:
        pinned.close()
        raise
    return pinned


def begin(path, worker, modules, *, dir_fd=None):
    target = _require_leaf(path) if dir_fd is not None else os.fspath(path)
    flags = (os.O_WRONLY | os.O_CREAT | os.O_EXCL
             | getattr(os, "O_NOFOLLOW", 0)
             | getattr(os, "O_BINARY", 0))
    fd = os.open(target, flags, 0o600, dir_fd=dir_fd)
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise OSError(errno.EINVAL, "not a regular file", target)
        identity = (st.st_dev, st.st_ino)
    except BaseException:
        os.close(fd)
        raise
    with os.fdopen(fd, "wb") as stream:
        _write(stream, "start", worker=worker, modules=[_name(module) for module in modules])
    return identity


def _active_case(active, offset, stopped):
    try:
        active.seek(0)
        line = active.readline()
    except OSError:
        return None
    # A prior or partial update cannot identify the current JSONL activity.
    marker = line[:1]
    prefix = f"{offset}:".encode("ascii")
    if (not line.endswith(b"\n") or not line[1:].startswith(prefix)
            or marker not in (b"+", b"!") or (stopped and marker != b"!")):
        return None
    return _name(line[1 + len(prefix):-1].decode("utf-8", errors="replace"))


def verify_and_finish(
    path,
    code,
    *,
    worker=None,
    modules=None,
    active=None,
    report_interruption=None,
    report_error=None,
    dir_fd=None,
    expected_identity=None,
    pinned_dir=None,
    tail_limit=25,
):
    """Verify a lane receipt fail-closed BEFORE appending the outer exit event.

    Used by both road/suite.py and evals/statespec_shards.py so a failed,
    incomplete, oversized, or tampered receipt (including pre-existing "exit"
    events, contradictions, or premature zero-exit workers) can never produce
    a passing verdict or a contradictory exit(code=0) record.
    """
    error_sink = report_interruption if report_error is None else report_error
    fail_code = code if code != 0 else 1
    expected_modules = None if modules is None else [_name(m) for m in modules]

    def reject(message):
        if error_sink is not None:
            error_sink(message)
        return ReceiptVerdict(
            ok=False, code=fail_code, recorded_exit=None, tests=0, errors=(message,), tail=(message,),
        )

    active_test, stopped = None, False
    failure_tail = deque(maxlen=tail_limit) if tail_limit > 0 else deque(maxlen=0)
    saw_start = False
    saw_result = False
    result_tests = 0
    result_success = False
    saw_failure = False
    active_stack = []

    try:
        if pinned_dir is not None:
            pinned_dir.verify()
            if dir_fd is None:
                dir_fd = pinned_dir.dir_fd
        with open_regular(path, "r+b", dir_fd=dir_fd, expected_identity=expected_identity) as stream:
            if os.fstat(stream.fileno()).st_size > MAX_SPOOL:
                return reject("ERROR: receipt rejected (size limit exceeded)")
            complete = 0
            while True:
                line = stream.readline(MAX_EVENT + 1)
                if not line:
                    break
                if len(line) > MAX_EVENT:
                    return reject("ERROR: malformed receipt record")
                if not line.endswith(b"\n"):
                    if saw_result:
                        return reject("ERROR: malformed receipt record")
                    # Only complete events survive an interruption.
                    stream.truncate(complete)
                    stream.seek(complete)
                    break
                complete += len(line)
                if complete > MAX_SPOOL:
                    return reject("ERROR: receipt rejected (size limit exceeded)")
                row = _parse_event(line)
                if row is None:
                    return reject("ERROR: malformed receipt record")
                kind = row["event"]
                if not saw_start:
                    if kind != "start":
                        return reject("ERROR: malformed receipt record")
                    if worker is not None and row["worker"] != worker:
                        return reject("ERROR: malformed receipt record")
                    if expected_modules is not None and row["modules"] != expected_modules:
                        return reject("ERROR: malformed receipt record")
                    saw_start = True
                    continue
                if kind in ("start", "exit") or saw_result:
                    return reject("ERROR: malformed receipt record")
                if kind == "result":
                    if row["success"] != (not saw_failure):
                        return reject("ERROR: malformed receipt record")
                    saw_result = True
                    result_tests = row["tests"]
                    result_success = row["success"]
                    active_stack.clear()
                    active_test = None
                elif kind == "module":
                    active_stack.append((row["module"], row["phase"]))
                    if active is not None and report_interruption is not None:
                        active_test = (row["module"], complete - len(line)) if row["phase"] == "test" else None
                        stopped = False
                elif kind == "module_end":
                    if not active_stack or active_stack[-1] != (row["module"], row["phase"]):
                        return reject("ERROR: malformed receipt record")
                    active_stack.pop()
                    if active is not None and report_interruption is not None:
                        stopped = True
                elif kind == "failure":
                    saw_failure = True
                    if tail_limit > 0:
                        failure_tail.append(_format_failure_event(row))
            if not saw_start:
                return reject("ERROR: malformed receipt record")
            if pinned_dir is not None:
                pinned_dir.verify()
            # Never append a contradictory exit(code=0) over a recorded failure.
            # An exit(code=0) with no result and no failure stays recorded as 0 so
            # downstream readers distinguish no_result from a failing exit, while
            # verdict.ok=False and verdict.code=fail_code still fail closed.
            recorded_exit = fail_code if saw_failure else code
            exit_line = (json.dumps(dict(event="exit", code=recorded_exit), ensure_ascii=True) + "\n").encode("ascii")
            if complete + len(exit_line) > MAX_SPOOL:
                return reject("ERROR: receipt rejected (size limit exceeded)")
            if os.fstat(stream.fileno()).st_size != complete:
                stream.truncate(complete)
            stream.seek(complete)
            stream.write(exit_line)
            stream.flush()
    except (OSError, ValueError):
        return reject("ERROR: receipt rejected (not a regular file or unreadable)")

    if active_test is not None:
        module, offset = active_test
        case = _active_case(active, offset, stopped)
        if _name(module) and case:
            report_interruption(f"INTERRUPTED: {case.rsplit('.', 1)[-1]} ({module}.{case})")

    if code == 0 and saw_result and result_success and not saw_failure and result_tests > 0:
        return ReceiptVerdict(ok=True, code=0, recorded_exit=recorded_exit, tests=result_tests, errors=(), tail=())

    if failure_tail:
        tail = tuple(failure_tail)
    elif not saw_result:
        tail = ("No outer result was recorded before the worker exited.",)
    elif result_tests <= 0:
        tail = ("No tests were recorded before the worker exited.",)
    else:
        tail = ("No outer failure was recorded before the worker exited.",)
    return ReceiptVerdict(
        ok=False, code=fail_code, recorded_exit=recorded_exit, tests=result_tests, errors=(), tail=tail,
    )


def finish(path, code, *, active=None, report_interruption=None, report_error=None,
           dir_fd=None, expected_identity=None, pinned_dir=None):
    """Verify the receipt, append the exit, report any interrupted test, and return the observed count."""
    return verify_and_finish(
        path,
        code,
        active=active,
        report_interruption=report_interruption,
        report_error=report_error,
        dir_fd=dir_fd,
        expected_identity=expected_identity,
        pinned_dir=pinned_dir,
    ).tests


def run(path, args, *, active=None, loader_base=unittest.TestLoader, dir_fd=None, timing=None):
    tree = Path.cwd().resolve()
    if dir_fd is None:
        resolved = Path(os.path.abspath(os.fspath(path)))
        with pin_directory(resolved.parent) as pinned:
            receipt_stream = open_regular(resolved.name, "ab", dir_fd=pinned.dir_fd)
    else:
        receipt_stream = open_regular(_require_leaf(path), "ab", dir_fd=dir_fd)
    with receipt_stream as stream:
        def record(event, **fields):
            _write(stream, event, **fields)

        active_modules = []

        @contextmanager
        def activity(module, phase):
            name = _name(module)
            record("module", module=name, phase=phase)
            active_modules.append(name)
            try:
                yield
            finally:
                active_modules.pop()
                record("module_end", module=name, phase=phase)

        class Suite(unittest.TestSuite):
            # Use unittest's fixture boundaries so the receipt is live even
            # if a setup never reaches startTest. Leave fixture calls and
            # ordering to the standard runner.
            def _handleModuleFixture(self, test, result):
                module = type(test).__module__
                if module == self._get_previous_module(result):
                    return super()._handleModuleFixture(test, result)
                with activity(module, "module_setup"):
                    return super()._handleModuleFixture(test, result)

            def _handleModuleTearDown(self, result):
                module = self._get_previous_module(result)
                if module is None:
                    return super()._handleModuleTearDown(result)
                with activity(module, "module_teardown"):
                    return super()._handleModuleTearDown(result)

            def _handleClassSetUp(self, test, result):
                cls = type(test)
                if cls == getattr(result, "_previousTestClass", None):
                    return super()._handleClassSetUp(test, result)
                with activity(cls.__module__, "class_setup"):
                    return super()._handleClassSetUp(test, result)

            def _tearDownPreviousClass(self, test, result):
                cls = getattr(result, "_previousTestClass", None)
                if cls is None or cls == type(test):
                    return super()._tearDownPreviousClass(test, result)
                with activity(cls.__module__, "class_teardown"):
                    return super()._tearDownPreviousClass(test, result)

        GroupSuite = timed_group_suite(Suite) if timing is not None else None

        class Loader(loader_base):
            suiteClass = Suite

            def loadTestsFromNames(self, names, module=None):
                if GroupSuite is not None and module is None:
                    return GroupSuite(names, self, timing)
                return super().loadTestsFromNames(names, module)

            def loadTestsFromName(self, name, module=None):
                target = getattr(self, "_receipt_name", lambda value: value)(name)
                activity_module = (
                    _requested_module(tree, target)
                    or (module is not None and _requested_module(tree, getattr(module, "__name__", "")))
                    or target
                )
                with activity(activity_module, "load"):
                    try:
                        tests = super().loadTestsFromName(name, module)
                    except Exception:
                        # A load can abort before unittest constructs a runner.
                        failed_module = _requested_module(tree, target)
                        identity = {"module": failed_module} if failed_module else {}
                        record("failure", kind="error", test=None, assertion=None, **identity)
                        raise
                if type(tests) is Suite:
                    for test in tests:
                        if type(test) is unittest.loader._FailedTest:
                            test._road_receipt_module = _requested_module(tree, target)
                return tests

        class Result(unittest.TextTestResult):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.failures_seen = {}
                self.case_stream = active if self.showAll else None

            def startTest(self, test):
                self.outcome = None
                module = _name(type(test).__module__)
                if self.case_stream is not None:
                    name = _test_name(test)
                    case = name[len(module) + 1:] if module and name and name.startswith(module + ".") else ""
                    # Flush the identity before recording the start at this byte offset.
                    identity = f"+{stream.tell()}:{case}\n".encode("utf-8")
                    self.case_stream.seek(0)
                    self.case_stream.write(identity)
                    self.case_stream.flush()
                record("module", module=module, phase="test")
                super().startTest(test)

            def stopTest(self, test):
                super().stopTest(test)
                # Only the suite asks for verbose per-test progress. The
                # oracle and receipt summary need no success identities.
                progress = {}
                if self.showAll:
                    if self.outcome and (name := _test_name(test)) is not None:
                        progress = dict(test=name, outcome=self.outcome)
                    # unittest calls stopTest while a SIGINT unwinds the test.
                    if self.case_stream is not None and isinstance(sys.exc_info()[1], KeyboardInterrupt):
                        self.case_stream.seek(0)
                        self.case_stream.write(b"!")
                        self.case_stream.flush()
                record("module_end", module=_name(type(test).__module__), phase="test",
                       **progress)

            def addSuccess(self, test):
                self.outcome = "ok"
                super().addSuccess(test)

            def addSkip(self, test, reason):
                if _test_name(test):
                    self.outcome = "skipped"
                super().addSkip(test, reason)

            def addExpectedFailure(self, test, error):
                self.outcome = "expected failure"
                super().addExpectedFailure(test, error)

            def observe_failure(self, test, kind, assertion=None):
                name = _test_name(test)
                if name is not None:
                    if name in self.failures_seen:
                        if self.failures_seen[name] or assertion is None:
                            return
                    self.failures_seen[name] = assertion is not None
                identity = {}
                if name is None:
                    if type(test) is unittest.loader._FailedTest:
                        module = getattr(test, "_road_receipt_module", None)
                    else:
                        fixture = active_modules[-1] if active_modules else None
                        module = fixture if _requested_module(tree, fixture) == fixture else None
                    if module is not None:
                        identity["module"] = module
                record("failure", kind=kind, test=name, assertion=assertion, **identity)

            def addFailure(self, test, error):
                self.observe_failure(test, "assertion", _assertion(tree, error))
                super().addFailure(test, error)

            def addError(self, test, error):
                if issubclass(error[0], AssertionError):
                    self.observe_failure(test, "assertion", _assertion(tree, error))
                else:
                    self.observe_failure(test, "error")
                super().addError(test, error)

            def addSubTest(self, test, subtest, error):
                if error is not None:
                    if issubclass(error[0], test.failureException):
                        self.observe_failure(test, "assertion", _assertion(tree, error))
                    else:
                        self.observe_failure(test, "error")
                super().addSubTest(test, subtest, error)

            def addUnexpectedSuccess(self, test):
                self.observe_failure(test, "unexpected_success")
                super().addUnexpectedSuccess(test)

        class Runner(unittest.TextTestRunner):
            resultclass = Result

            def run(self, tests):
                result = super().run(tests)
                record("result", tests=result.testsRun, success=result.wasSuccessful())
                return result

        sys.argv = ["python -m unittest", *args]
        unittest.main(module=None, testLoader=Loader(), testRunner=Runner)


def own_order_for_children():
    """A worker's first act: it has its order of sets, and forgets the PYTHONHASHSEED that gave it. A process that a test
    starts would take the value over and be the twin of the first one; a server that starts again is not, so a product that
    keeps a `hash()` or the order of a set would pass here and fail after a restart."""
    os.environ.pop("PYTHONHASHSEED", None)


if __name__ == "__main__":
    own_order_for_children()
    path, *args = sys.argv[1:]
    active_fd = timing_fd = None
    while len(args) >= 2 and args[0] in ("--active-test-fd", "--timing-fd"):
        flag, val = args[0], int(args[1])
        args = args[2:]
        if flag == "--active-test-fd":
            active_fd = val
        else:
            timing_fd = val
    with ExitStack() as resources:
        active = timing = None
        if active_fd is not None:
            os.set_inheritable(active_fd, False)
            active = resources.enter_context(os.fdopen(active_fd, "wb"))
        if timing_fd is not None:
            os.set_inheritable(timing_fd, False)
            timing = resources.enter_context(os.fdopen(timing_fd, "w", encoding="utf-8"))
        run(path, args, active=active, timing=timing)
