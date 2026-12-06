"""A worker's optional JSONL receipt, written by the outer unittest runner.

Only identities, repository-relative assertion coordinates, and result metadata
belong here. Output from tests, including other unittest runners, is separate.
An exit without a preceding result is an incomplete run, including exit zero.
Readers can consume complete lines during a run. Module activity is a stack:
a module start may enclose teardown of the preceding module. A module_end
closes its matching start. A result or exit closes all activity.
"""
from contextlib import contextmanager, nullcontext
import errno
import json
import os
from pathlib import Path
import re
import stat
import sys
import unittest

_SOURCE = re.compile(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*[.]py")
_BOOTSTRAP = "import runpy, sys; runpy.run_path(sys.argv.pop(1), run_name='__main__')"
_OUTCOMES = ("ok", "skipped", "expected failure")
_FAILURE_LABELS = {"assertion": "FAIL", "error": "ERROR", "unexpected_success": "UNEXPECTED SUCCESS"}
_EVENTS = frozenset({"start", "module", "module_end", "failure", "result", "exit"})


def open_regular(path, mode="rb"):
    """Open an existing regular file without following symlinks or blocking on FIFOs."""
    flags_by_mode = {
        "rb": os.O_RDONLY,
        "r+b": os.O_RDWR,
        "ab": os.O_WRONLY | os.O_APPEND,
    }
    if mode not in flags_by_mode:
        raise ValueError(f"unsupported mode: {mode!r}")
    flags = (flags_by_mode[mode]
             | getattr(os, "O_NOFOLLOW", 0)
             | getattr(os, "O_NONBLOCK", 0)
             | getattr(os, "O_BINARY", 0))
    fd = os.open(os.fspath(path), flags)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise OSError(errno.EINVAL, "not a regular file", os.fspath(path))
        if hasattr(os, "set_blocking"):
            os.set_blocking(fd, True)
    except BaseException:
        os.close(fd)
        raise
    return os.fdopen(fd, mode)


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
        if type(event.get("worker")) is not int or not isinstance(event.get("modules"), list):
            return None
    elif kind in ("module", "module_end"):
        if "module" not in event or not isinstance(event.get("phase"), str):
            return None
    elif kind == "failure":
        failure_kind = event.get("kind")
        if (not isinstance(failure_kind, str) or failure_kind not in _FAILURE_LABELS
                or "assertion" not in event or "test" not in event):
            return None
    elif kind == "result":
        if type(event.get("tests")) is not int or event["tests"] < 0 or type(event.get("success")) is not bool:
            return None
    elif kind == "exit":
        if type(event.get("code")) is not int:
            return None
    return event


def log_lines(stream, *, failures_only=False):
    """Render only completed outer result events, with no child prose."""
    while True:
        try:
            offset = stream.tell()
            line = stream.readline()
        except OSError:
            yield "ERROR: malformed receipt (unreadable stream)"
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
        name = _name(event.get("test"))
        if event["event"] == "failure":
            kind = event["kind"]
            module = _name(event.get("module"))
            label = f"{name.rsplit('.', 1)[-1]} ({name})" if name else module or "outer fixture or loader"
            site = event["assertion"]
            if (isinstance(site, dict)
                    and isinstance(path := site.get("path"), str) and _SOURCE.fullmatch(path)
                    and type(number := site.get("line")) is int and number > 0):
                label += f" at {path}:{number}"
            yield f"{_FAILURE_LABELS[kind]}: {label}"
        elif not failures_only and event["event"] == "module_end" and name is not None:
            outcome = event.get("outcome")
            if isinstance(outcome, str) and outcome in _OUTCOMES:
                yield f"{name.rsplit('.', 1)[-1]} ({name}) ... {outcome}"


def command(path, unittest_args, *, active_fd=None):
    # Keep the worker's tree on the import path as python -m unittest does.
    activity = [] if active_fd is None else ["--active-test-fd", str(active_fd)]
    return [sys.executable, "-c", _BOOTSTRAP, str(Path(__file__).resolve()), str(path), *activity, *unittest_args]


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
    directory.mkdir(mode=0o700)
    plan = dict(started_at=started_at, lanes=[f"{worker}:" + ",".join(modules) for worker, modules in lanes])
    pending = directory / "lanes.tmp"
    with pending.open("x", encoding="ascii") as stream:
        json.dump(plan, stream, ensure_ascii=True)
    pending.rename(directory / "lanes.json")


def begin(path, worker, modules):
    flags = (os.O_WRONLY | os.O_CREAT | os.O_EXCL
             | getattr(os, "O_NOFOLLOW", 0)
             | getattr(os, "O_BINARY", 0))
    fd = os.open(os.fspath(path), flags, 0o600)
    with os.fdopen(fd, "wb") as stream:
        _write(stream, "start", worker=worker, modules=[_name(module) for module in modules])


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


def finish(path, code, *, active=None, report_interruption=None, report_error=None):
    """Append the exit, report any interrupted test, and return the observed count."""
    error_sink = report_interruption if report_error is None else report_error
    tests, active_test, stopped = 0, None, False
    try:
        with open_regular(path, "r+b") as stream:
            complete = 0
            for line in stream:
                if not line.endswith(b"\n"):
                    # Only complete events survive an interruption.
                    stream.truncate(complete)
                    stream.seek(complete)
                    break
                complete += len(line)
                row = _parse_event(line)
                if row is None:
                    if error_sink is not None:
                        error_sink("ERROR: malformed receipt record")
                    return 0
                kind = row["event"]
                if kind == "result":
                    tests = row["tests"]
                    active_test = None
                elif active is not None and report_interruption is not None:
                    if kind == "module":
                        active_test = (row["module"], complete - len(line)) if row["phase"] == "test" else None
                        stopped = False
                    elif kind == "module_end":
                        stopped = True
            _write(stream, "exit", code=code)
    except OSError:
        if error_sink is not None:
            error_sink("ERROR: receipt rejected (not a regular file or unreadable)")
        return 0
    if active_test is not None:
        module, offset = active_test
        case = _active_case(active, offset, stopped)
        if _name(module) and case:
            report_interruption(f"INTERRUPTED: {case.rsplit('.', 1)[-1]} ({module}.{case})")
    return tests


def run(path, args, *, active=None, loader_base=unittest.TestLoader):
    tree = Path.cwd().resolve()
    with open_regular(path, "ab") as stream:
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

        class Loader(loader_base):
            suiteClass = Suite

            def loadTestsFromName(self, name, module=None):
                target = getattr(self, "_receipt_name", lambda value: value)(name)
                with activity(target, "load"):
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


if __name__ == "__main__":
    path, *args = sys.argv[1:]
    activity = nullcontext()
    if args[:1] == ["--active-test-fd"]:
        fd = int(args[1])
        os.set_inheritable(fd, False)
        activity = os.fdopen(fd, "wb")
        args = args[2:]
    with activity as active:
        run(path, args, active=active)
