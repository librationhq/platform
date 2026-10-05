"""Fixed QG unittest child; UNRUN. A separately qualified carrier must launch it."""
import importlib.util
import json
import os
from pathlib import Path
import sys
import time
import unittest

# Exact cached package root and fresh private result home are bound by the
# later private invocation. Neither authorizes an unresolved held import.
if len(sys.argv) != 3:
    raise ValueError("exact cached supplier root and result path required")
REPO = Path(__file__).resolve().parents[4]
SITE = Path(sys.argv[1])
RESULT = Path(sys.argv[2])
if not SITE.is_absolute() or not SITE.is_dir() or SITE.is_symlink():
    raise ValueError("cached supplier root mismatch")
if RESULT.exists() or RESULT.is_symlink():
    raise ValueError("new result path required")
sys.path[:0] = [str(REPO), str(SITE)]
package = Path(__file__).resolve().parent
plan = json.loads((package / "PROGRAMME.json").read_bytes())
if plan["status"] != "UNRUN_UNARMED_HELD_EDGE_RUNTIME_QUALIFICATION_OWED":
    raise ValueError("source proposal status mismatch")

# Executes the real package initializer (socket tripwire) before real app import.
from packages.spine.tests import test_console_route_guard as incumbent

spec = importlib.util.spec_from_file_location(
    "qg_f1_complete", package / "test_qg_f1.py")
if spec is None or spec.loader is None:
    raise RuntimeError("fixed witness loader unavailable")
witness = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = witness
try:
    spec.loader.exec_module(witness)
    suite = unittest.TestSuite(
        [incumbent.TheConsoleAuthorizationCensusIsDerived(name)
         for name in plan["original_method_names"]] +
        [witness.F1IndependentControls(name)
         for name in plan["new_method_names"]])
    events = []
    class ActualResult(unittest.TextTestResult):
        def startTest(self, test):
            events.append({"event": "start", "id": test.id(),
                           "monotonic_ns": time.monotonic_ns()})
            super().startTest(test)
        def stopTest(self, test):
            events.append({"event": "stop", "id": test.id(),
                           "monotonic_ns": time.monotonic_ns()})
            super().stopTest(test)
        def addSuccess(self, test):
            events.append({"event": "pass", "id": test.id()})
            super().addSuccess(test)
        def addFailure(self, test, err):
            events.append({"event": "failure", "id": test.id()})
            super().addFailure(test, err)
        def addError(self, test, err):
            events.append({"event": "error", "id": test.id()})
            super().addError(test, err)
        def addSkip(self, test, reason):
            events.append({"event": "skip", "id": test.id()})
            super().addSkip(test, reason)
        def addSubTest(self, test, subtest, err):
            events.append({"event": "subtest", "id": test.id(),
                           "outcome": "pass" if err is None else
                           "failure" if issubclass(err[0], test.failureException)
                           else "error"})
            super().addSubTest(test, subtest, err)
    started = time.monotonic_ns()
    result = unittest.TextTestRunner(verbosity=2, resultclass=ActualResult).run(suite)
    ended = time.monotonic_ns()
    data = {"schema_version": 1, "testsRun": result.testsRun,
            "failures": [t.id() for t, _ in result.failures],
            "errors": [t.id() for t, _ in result.errors],
            "skips": [t.id() for t, _ in result.skipped],
            "events": events, "monotonic_start_ns": started,
            "monotonic_end_ns": ended,
            "expected_tests": len(plan["original_method_names"]) +
                              len(plan["new_method_names"]),
            "successful": result.wasSuccessful()}
    os.umask(0o077)
    fd = os.open(RESULT, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "w") as stream:
        json.dump(data, stream, indent=2, sort_keys=True)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    raise SystemExit(0 if result.wasSuccessful() else 1)
finally:
    sys.modules.pop(spec.name, None)
