"""A worker's optional JSONL receipt, written by the outer unittest runner.

Only identities, repository-relative assertion coordinates, and result metadata
belong here. Output from tests, including other unittest runners, is separate.
An exit without a preceding result is an incomplete run, including exit zero.
"""
import json
from pathlib import Path
import re
import sys
import unittest

_SOURCE = re.compile(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*[.]py")
_BOOTSTRAP = "import runpy, sys; runpy.run_path(sys.argv.pop(1), run_name='__main__')"


def command(path, unittest_args):
    # Keep the worker's tree on the import path as python -m unittest does.
    return [sys.executable, "-c", _BOOTSTRAP, str(Path(__file__).resolve()), str(path), *unittest_args]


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


def begin(path, worker, modules):
    with path.open("xb") as stream:
        _write(stream, "start", worker=worker, modules=[_name(module) for module in modules])


def finish(path, code):
    """Append the subprocess exit and return the outer runner's observed count."""
    tests = 0
    with path.open("r+b") as stream:
        complete = 0
        for line in stream:
            if not line.endswith(b"\n"):
                # Only complete events survive an interruption.
                stream.truncate(complete)
                stream.seek(complete)
                break
            complete += len(line)
            row = json.loads(line)
            if row["event"] == "result":
                tests = row["tests"]
        _write(stream, "exit", code=code)
    return tests


def run(path, args):
    tree = Path.cwd().resolve()
    with Path(path).open("ab") as stream:
        def record(event, **fields):
            _write(stream, event, **fields)

        class Loader(unittest.TestLoader):
            def loadTestsFromName(self, name, module=None):
                record("module", module=_name(name), phase="load")
                return super().loadTestsFromName(name, module)

        class Result(unittest.TextTestResult):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.failures_seen = {}
                self.module = None

            def startTest(self, test):
                module = _name(type(test).__module__)
                if module != self.module:
                    self.module = module
                    record("module", module=module, phase="test")
                super().startTest(test)

            def observe_failure(self, test, kind, assertion=None):
                name = _test_name(test)
                if name is not None:
                    if name in self.failures_seen:
                        if self.failures_seen[name] or assertion is None:
                            return
                    self.failures_seen[name] = assertion is not None
                record("failure", kind=kind, test=name, assertion=assertion)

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
    run(sys.argv[1], sys.argv[2:])
