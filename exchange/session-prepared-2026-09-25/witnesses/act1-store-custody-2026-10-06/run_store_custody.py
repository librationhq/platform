"""Fixed six-method store-custody loader; source only until root dispatch.

No controller module is imported, no test discovery occurs, and no captures
are created here. The separately reviewed command owns private output streams.
The JSON operand is an explicitly qualified technical input, never a grant to
read an unrelated source root.
"""
import ast
import hashlib
import json
import os
import stat
import sys
import types
import unittest
from pathlib import Path

CONTROLLER_RELATIVE = "exchange/session-prepared-2026-09-25/source/act1-store-integration-2026-10-06"
CONTROLLER_PINS = {
    "native": {"bytes": 58937, "sha256": "dee9501b905c5054c20c5d5da8e9f89d5783b2d732ae3958a2df16d56d6a1b62"},
    "contrasts": {"bytes": 64660, "sha256": "35bb1370f0539d929025ab1ffdb0f53deb0bea570d9f7fc6ec8e4ebbede3e941"},
}
WITNESS_PIN = {"bytes": 20368, "sha256": "3c6be1bdb0a85a129dbc3df97101c9719cb03a333991e61a602b2fbd759a0181"}
RUNTIME_PIN = {"bytes": 52448, "sha256": "cbf84109626aa1013bbe408fbb9590bd0f1c1548f038b2221c6b8b87de26ca43"}
NAMES = (
    "test_lawful_retired_state_command_proceeds",
    "test_prior_unknown_acquisition_refuses_before_mutation",
    "test_prior_live_original_handle_refuses_before_mutation",
    "test_uncertain_create_stops_recovery_acquisition",
    "test_late_retirement_uncertainty_stops_remaining_acquisitions",
    "test_later_basis_cannot_escape_case_custody",
)

def read_fixed(path, expected=None, *, private=False, ceiling=None):
    path = Path(path)
    if not path.is_absolute() or path.resolve() != path:
        raise ValueError("fixed real absolute input required")
    before = os.lstat(path)
    if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1:
        raise ValueError("nonregular or multilink input")
    if private and (before.st_uid != os.getuid()
                    or stat.S_IMODE(before.st_mode) != 0o600):
        raise ValueError("private input ownership/mode mismatch")
    if ceiling is not None and before.st_size > ceiling:
        raise ValueError("technical input exceeds proposed metadata boundary")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as stream:
        opened = os.fstat(stream.fileno())
        if (opened.st_dev, opened.st_ino) != (before.st_dev, before.st_ino):
            raise ValueError("opened input identity changed")
        body = stream.read()
    after = os.lstat(path)
    fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
    if any(getattr(before, k) != getattr(after, k) for k in fields):
        raise ValueError("input changed while read")
    if expected is not None and (len(body) != expected["bytes"]
                                or hashlib.sha256(body).hexdigest() != expected["sha256"]):
        raise ValueError("fixed input byte identity mismatch")
    return body

class RecordedResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.events = []
        self.subtest_rows = []
    def startTest(self, test):
        self.events.append(["start", test._testMethodName])
        super().startTest(test)
    def stopTest(self, test):
        self.events.append(["stop", test._testMethodName])
        super().stopTest(test)
    def addSubTest(self, test, subtest, err):
        status = ("pass" if err is None else
                  "failure" if issubclass(err[0], test.failureException) else "error")
        self.subtest_rows.append({
            "method": test._testMethodName,
            "parameters": dict(subtest.params),
            "status": status,
            "exception_type": None if err is None else err[0].__name__,
            "message": None if err is None else str(err[1]),
        })
        super().addSubTest(test, subtest, err)

def main():
    if len(sys.argv) != 2 or not (sys.flags.isolated and sys.flags.no_site
                                 and sys.flags.dont_write_bytecode):
        raise ValueError("exact no-site loader invocation required")
    operand = Path(sys.argv[1])
    parent = os.lstat(operand.parent)
    if not stat.S_ISDIR(parent.st_mode) or parent.st_uid != os.getuid() or stat.S_IMODE(parent.st_mode) != 0o700:
        raise ValueError("private technical input parent mismatch")
    value = json.loads(read_fixed(operand, private=True, ceiling=16384))
    if type(value) is not dict or set(value) != {"schema_version", "controller_root", "runtime", "environment"}:
        raise ValueError("closed technical input schema required")
    if type(value["schema_version"]) is not int or value["schema_version"] != 1:
        raise ValueError("technical input schema version mismatch")
    if type(value["runtime"]) is not str or type(value["controller_root"]) is not str:
        raise ValueError("fixed technical path operands required")
    read_fixed(value["runtime"], RUNTIME_PIN)
    if os.path.realpath(sys.executable) != value["runtime"]:
        raise ValueError("actual interpreter differs from qualified runtime")
    root = Path(value["controller_root"])
    if not root.is_absolute() or root.resolve() != root:
        raise ValueError("fixed controller root mismatch")
    environment = value["environment"]
    if type(environment) is not dict or set(environment) != {"PATH", "LC_ALL", "LANG", "TZ", "HOME", "TMPDIR"}:
        raise ValueError("exact supplied environment declaration required")
    if environment["PATH"] != "/usr/bin:/bin" or environment["LC_ALL"] != "C" or environment["LANG"] != "C" or environment["TZ"] != "UTC":
        raise ValueError("fixed clean environment values required")
    if any(type(v) is not str or os.environ.get(k) != v for k, v in environment.items()):
        raise ValueError("supplied environment value differs")
    if set(os.environ) - set(environment) - {"__CF_USER_TEXT_ENCODING"}:
        raise ValueError("unexpected startup environment key")
    # The qualified platform-added key is observed by presence only.
    witness_path = Path(__file__).resolve().with_name("test_store_custody.py")
    witness = read_fixed(witness_path, WITNESS_PIN)
    controllers = {role: read_fixed(root / CONTROLLER_RELATIVE / role / "operate.py", pin)
                   for role, pin in CONTROLLER_PINS.items()}
    parsed = ast.parse(witness)
    selected_class = next(n for n in parsed.body if isinstance(n, ast.ClassDef) and n.name == "StoreCustodyControls")
    actual_names = tuple(n.name for n in selected_class.body if isinstance(n, ast.FunctionDef) and n.name.startswith("test_"))
    if actual_names != NAMES:
        raise ValueError("fixed six-method selection drift")
    module = types.ModuleType("act1_store_custody_fixed")
    module.__file__ = str(witness_path)
    exec(compile(witness, str(witness_path), "exec"), module.__dict__)
    module.CONTROLLER_BODIES = controllers
    module.CONTROLLER_PINS = dict(CONTROLLER_PINS)
    if module.SELECTORS != NAMES:
        raise ValueError("witness selector declaration differs")
    suite = unittest.TestSuite(module.StoreCustodyControls(name) for name in NAMES)
    result = unittest.TextTestRunner(stream=sys.stderr, verbosity=2,
                                    resultclass=RecordedResult).run(suite)
    expected_pairs = [["start", name] for name in NAMES]
    expected_stops = [["stop", name] for name in NAMES]
    observed_starts = [e for e in result.events if e[0] == "start"]
    observed_stops = [e for e in result.events if e[0] == "stop"]
    expected_contexts = []
    for name in NAMES:
        for role in ("native", "contrasts"):
            if name == "test_late_retirement_uncertainty_stops_remaining_acquisitions":
                for fault in ("inspect", "psql", "stop", "rm"):
                    expected_contexts.append((name, {"controller": role, "fault": fault}))
            else:
                expected_contexts.append((name, {"controller": role}))
    observed_contexts = [(row["method"], row["parameters"]) for row in result.subtest_rows]
    complete = (result.testsRun == 6 and observed_starts == expected_pairs
                and observed_stops == expected_stops and observed_contexts == expected_contexts)
    summary = {
        "status": "UNADJUDICATED_PURE_CUSTODY_RESULT",
        "complete": complete, "testsRun": result.testsRun,
        "failures": len(result.failures), "errors": len(result.errors),
        "skipped": len(result.skipped), "selectors": list(NAMES),
        "events": result.events, "subtests": result.subtest_rows,
        "controller_module_imported": False,
        "product_native_SQL_or_DB_exercised": False,
    }
    print(json.dumps(summary, sort_keys=True), flush=True)
    return (0 if complete and result.wasSuccessful() else
            1 if complete else 2)

if __name__ == "__main__":
    raise SystemExit(main())
