"""Pure-state witnesses for actual installed-store controller custody functions.

No controller/module is imported. A separately qualified fixed loader supplies
the two whole controller byte buffers and independently bound source pins.
Only their genuine FunctionDef units are compiled when these tests are run.
All filesystem/process/clock/signal/entropy collaborators below are fictional.
No product, SQL, Docker, native process, real sleep or acquisition is exercised.
"""
import ast
import copy
import hashlib
import json
import traceback
import unittest
from types import SimpleNamespace

CONTROLLER_BODIES = None
CONTROLLER_PINS = None
SOURCE_ROLES = ("native", "contrasts")
SELECTORS = (
    "test_lawful_retired_state_command_proceeds",
    "test_prior_unknown_acquisition_refuses_before_mutation",
    "test_prior_live_original_handle_refuses_before_mutation",
    "test_uncertain_create_stops_recovery_acquisition",
    "test_late_retirement_uncertainty_stops_remaining_acquisitions",
    "test_later_basis_cannot_escape_case_custody",
)

class PassiveObservationReached(BaseException):
    """Stops only the fictional passive observer; not a controller success."""

class FictionalPath:
    def __init__(self, fixture, name):
        self.fixture, self.name = fixture, str(name)
    def __truediv__(self, part):
        return FictionalPath(self.fixture, self.name + "/" + str(part))
    def __str__(self):
        return self.name
    def __lt__(self, other):
        return self.name < other.name
    def open(self, mode):
        self.fixture.events.append(("stream_open", self.name))
        if mode != "xb" or self.name in self.fixture.files:
            raise AssertionError("fictional exclusive stream prerequisite")
        self.fixture.files[self.name] = b""
        return FictionalStream(self.fixture, self.name)
    def mkdir(self, mode):
        if self.name in self.fixture.directories:
            raise AssertionError("fictional directory already exists")
        self.fixture.directories.add(self.name)
    def exists(self):
        return self.name in self.fixture.files or self.name in self.fixture.directories
    def is_symlink(self):
        return False
    def is_file(self):
        return self.name in self.fixture.files
    def stat(self):
        return SimpleNamespace(st_size=len(self.fixture.files[self.name]))
    def read_bytes(self):
        return self.fixture.files[self.name]
    def write_bytes(self, value):
        self.fixture.files[self.name] = value
        return len(value)
    def glob(self, pattern):
        if pattern != "raw-*":
            raise AssertionError("undeclared fictional enumeration")
        return [FictionalPath(self.fixture, n) for n in self.fixture.files
                if n.startswith(self.name + "/raw-")
                and "/" not in n[len(self.name) + 1:]]

class FictionalStream:
    def __init__(self, fixture, name):
        self.fixture, self.name, self.closed = fixture, name, False
    def close(self):
        self.closed = True
        self.fixture.events.append(("stream_close", self.name))

class FictionalOriginal:
    def __init__(self, returncode):
        self.returncode, self.pid = returncode, 101
        self.wait_calls = []
    def wait(self, timeout):
        self.wait_calls.append(timeout)
        if self.returncode is None:
            raise AssertionError("live original must remain retained by this control")
        return self.returncode

class Fixture:
    """Explicit dependencies; the custody predicate remains real source."""
    def __init__(self, testcase, role):
        if type(CONTROLLER_BODIES) is not dict or type(CONTROLLER_PINS) is not dict:
            raise AssertionError("fixed source loader inputs are missing")
        if set(CONTROLLER_BODIES) != set(SOURCE_ROLES) or set(CONTROLLER_PINS) != set(SOURCE_ROLES):
            raise AssertionError("exact two controller roles required")
        body = CONTROLLER_BODIES[role]
        expected = CONTROLLER_PINS[role]
        if type(body) is not bytes or len(body) != expected["bytes"] or hashlib.sha256(body).hexdigest() != expected["sha256"]:
            raise AssertionError("whole controller byte identity mismatch")
        parsed = ast.parse(body)
        functions = [n for n in parsed.body if isinstance(n, ast.FunctionDef)]
        if any(n.decorator_list for n in functions):
            raise AssertionError("new controller decorator needs source qualification")
        required = {"command", "docker", "inspect", "owned", "psql", "retire",
                    "run_case", "basis", "run", "remaining", "terminate", "problem"}
        if not required <= {n.name for n in functions}:
            raise AssertionError("actual required controller functions are missing")
        self.testcase, self.role = testcase, role
        self.events, self.files, self.directories, self.saved = [], {}, set(), {}
        self.command_errors = []
        self.targeted_fault = None
        self.tick, self.fault, self.fault_event_index = 0, None, None
        self.first = RuntimeError("FICTIONAL_ORIGINAL_ACQUISITION_FAILURE")
        self.first_uncertainty = None
        self.fault_sequence = None
        self.cid, self.nonce = "a" * 64, "fictional-example.edu-owner"
        self.ns = {
            "__name__": "fixed_store_custody_functions",
            "__file__": "controller/" + role + "/operate.py",
            "Path": lambda value: FictionalPath(self, value),
            "json": json, "hashlib": hashlib, "traceback": traceback,
            "time": SimpleNamespace(monotonic=self.monotonic, sleep=self.sleep),
            "signal": SimpleNamespace(SIGALRM=14, SIGTERM=15, SIGKILL=9,
                                      alarm=lambda value: self.events.append(("alarm", value))),
            "os": SimpleNamespace(killpg=self.no_signal),
            "subprocess": SimpleNamespace(Popen=self.popen, PIPE="fictional-pipe",
                                         TimeoutExpired=TimeoutError),
            "secrets": SimpleNamespace(token_hex=lambda size: self.nonce),
            "sys": SimpleNamespace(stderr=None),
            "SEQ": 0, "ACQUISITION_UNCERTAIN": None, "CHILDREN": [],
            "COMMANDS": [], "CLEANUP_ERRORS": [], "CLEANING": False,
            "WORK": FictionalPath(self, "fictional-work"),
            "ATTEMPT": FictionalPath(self, "fictional-attempt"),
            "END": 100000, "OP_END": 100000, "NAME": "fictional-owned-name",
            "RUN_PREFIX": "fictional-example-edu", "PASSWORDS": [],
            "DOCKER": "fictional-docker", "IMAGE": "sha256:" + "b" * 64,
            "DB": "fictional_db", "CREATOR": "fictional_creator", "PORT": 55444,
            "C": "fictional-subject", "BASIS": "c" * 40, "TREE": "d" * 40,
            "SCOPE": ("installed-store-56" if role == "native"
                      else "installed-store-contrasts-15"),
            "SELECTORS": ["fictional-case"],
            "DISPATCH": "fictional-custody-state-only",
            "AUTHORITY_REFS": {}, "INPUTS": {}, "BINDING": {"authority_paths": {}},
        }
        units = ast.Module(body=functions, type_ignores=[])
        exec(compile(units, self.ns["__file__"], "exec"), self.ns)
        # Persistence/source/materialization are explicit fictional prerequisites.
        # They do not decide or replicate the controller's custody condition.
        self.ns.update(save=self.save, redacted=lambda value: value,
                       acquisition_identity=lambda: {"fictional": True},
                       source_identity=lambda: {"fictional": True},
                       materialize=lambda *args: {"migrations": []})
        actual_command = self.ns["command"]
        def record_command(*args, **kwargs):
            self.events.append(("command_entry", list(args[0])))
            try:
                return actual_command(*args, **kwargs)
            except BaseException as exc:
                self.command_errors.append(exc)
                raise
            finally:
                if self.ns["ACQUISITION_UNCERTAIN"] is not None and self.first_uncertainty is None:
                    self.first_uncertainty = self.ns["ACQUISITION_UNCERTAIN"]
        self.ns["command"] = record_command

    def monotonic(self):
        self.tick += 1
        return self.tick

    def sleep(self, seconds):
        self.events.append(("passive_observation", seconds))
        if self.ns["ACQUISITION_UNCERTAIN"] and seconds == 2:
            raise PassiveObservationReached()
        # Only simulated recovery-loop clock progress; no real sleep.

    def no_signal(self, *args):
        self.events.append(("signal", tuple(args)))
        raise AssertionError("fictional control did not authorize any signal")

    def save(self, name, value, exclusive=False):
        if exclusive and name in self.saved:
            raise AssertionError("fictional record collision")
        self.saved[name] = copy.deepcopy(value)

    def popen(self, argv, **kwargs):
        argv = list(argv)
        self.events.append(("Popen", argv))
        kind = ("create" if "create" in argv else
                "inspect" if "container" in argv and "inspect" in argv else
                "psql" if "psql" in argv else
                "stop" if "stop" in argv else
                "rm" if "rm" in argv else "other")
        if self.fault == kind:
            self.fault = None
            self.targeted_fault = kind
            self.fault_event_index = len(self.events)
            self.fault_sequence = self.ns["SEQ"]
            raise self.first
        rc, out, err = 0, b"fictional-byte-proof", b""
        if kind == "inspect":
            if self.create_case:
                rc, out, err = 1, b"", b"No such fictional container"
            else:
                info = [self.cid, self.ns["IMAGE"],
                        {"libration.act1.owner": "act1-store-20261004",
                         "libration.act1.intent": self.nonce}]
                out = " ".join(json.dumps(v) for v in info).encode()
        elif "image" in argv and "inspect" in argv:
            out = json.dumps(self.ns["IMAGE"]).encode()
        elif kind == "psql":
            out = b"spine_activation_registrar|f\nspine_app|f\n"
        elif argv[0] == "/usr/bin/git":
            if "cat-file" in argv:
                out = b"commit\n"
            elif "status" in argv:
                out = b""
            elif any(str(v).endswith("^{tree}") for v in argv):
                out = (self.ns["TREE"] + "\n").encode()
            else:
                out = (self.ns["BASIS"] + "\n").encode()
        process = FictionalOriginal(None)
        def communicate(input, timeout):
            self.files[kwargs["stdout"].name] = out
            self.files[kwargs["stderr"].name] = err
            process.returncode = rc
        process.communicate = communicate
        return process

    create_case = False

    def assert_no_later_command_or_mutation(self):
        self.testcase.assertIsNotNone(self.fault_event_index,
                                     "fictional acquisition failure was not reached")
        if self.targeted_fault is not None:
            self.testcase.assertTrue(any(exc is self.first for exc in self.command_errors),
                                     "STORE_CUSTODY_ORIGINAL_EXCEPTION_IDENTITY_MISSING")
        later = self.events[self.fault_event_index:]
        self.testcase.assertEqual(
            [e for e in later if e[0] in ("command_entry", "stream_open", "Popen")], [],
            "STORE_CUSTODY_LATE_CALLER_CONTINUATION")
        self.testcase.assertEqual(self.ns["SEQ"], self.fault_sequence,
                                  "STORE_CUSTODY_LATE_SEQUENCE_MUTATION")
        self.testcase.assertIsNotNone(self.ns["ACQUISITION_UNCERTAIN"])
        if self.first_uncertainty is not None:
            self.testcase.assertIs(self.ns["ACQUISITION_UNCERTAIN"], self.first_uncertainty)
        original = self.ns["ACQUISITION_UNCERTAIN"]["original_exception"]
        self.testcase.assertEqual(original["message"], str(self.first))
        self.testcase.assertFalse(any(e[0] == "signal" for e in self.events))

class StoreCustodyControls(unittest.TestCase):
    def test_lawful_retired_state_command_proceeds(self):
        for role in SOURCE_ROLES:
            with self.subTest(controller=role):
                f = Fixture(self, role)
                original = FictionalOriginal(0)
                f.ns["CHILDREN"].append(original)
                self.assertEqual(f.ns["command"](["fictional-lawful"]),
                                 (0, b"fictional-byte-proof", b""))
                self.assertEqual(f.ns["SEQ"], 1)
                self.assertEqual(len(f.ns["COMMANDS"]), 1)
                self.assertIs(f.ns["CHILDREN"][0], original)
                self.assertEqual(len(f.ns["CHILDREN"]), 2)
                self.assertTrue(all(c.returncode is not None for c in f.ns["CHILDREN"]))

    def test_prior_unknown_acquisition_refuses_before_mutation(self):
        for role in SOURCE_ROLES:
            with self.subTest(controller=role):
                f = Fixture(self, role)
                unknown = {"original_exception": {"message": "prior fictional failure"},
                           "no_handle": True, "sequence": 7}
                f.ns["ACQUISITION_UNCERTAIN"] = unknown
                f.ns["SEQ"] = 7
                caught = None
                try:
                    f.ns["command"](["fictional-forbidden"])
                except BaseException as exc:
                    caught = exc
                self.assertEqual([e for e in f.events if e[0] in ("stream_open", "Popen")],
                                 [], "STORE_CUSTODY_PREACQUISITION_MISSING")
                self.assertEqual(f.ns["SEQ"], 7)
                self.assertIs(f.ns["ACQUISITION_UNCERTAIN"], unknown)
                self.assertIsNotNone(caught)
                self.assertEqual(f.ns["CHILDREN"], [])
                self.assertEqual(f.ns["COMMANDS"], [])

    def test_prior_live_original_handle_refuses_before_mutation(self):
        for role in SOURCE_ROLES:
            with self.subTest(controller=role):
                f = Fixture(self, role)
                original = FictionalOriginal(None)
                f.ns["CHILDREN"].append(original)
                caught = None
                try:
                    f.ns["command"](["fictional-forbidden"])
                except BaseException as exc:
                    caught = exc
                self.assertEqual([e for e in f.events if e[0] in ("stream_open", "Popen")],
                                 [], "STORE_CUSTODY_LIVE_HANDLE_PREACQUISITION_MISSING")
                self.assertEqual(f.ns["SEQ"], 0)
                self.assertIsNotNone(caught)
                self.assertEqual(len(f.ns["CHILDREN"]), 1)
                self.assertIs(f.ns["CHILDREN"][0], original)
                self.assertIsNone(original.returncode)
                self.assertEqual(original.wait_calls, [])

    def test_uncertain_create_stops_recovery_acquisition(self):
        for role in SOURCE_ROLES:
            with self.subTest(controller=role):
                f = Fixture(self, role)
                f.create_case, f.fault = True, "create"
                result = f.ns["run_case"](1, "fictional-case", {"migrations": []})
                self.assertTrue(any(exc is f.first for exc in f.command_errors),
                                "STORE_CUSTODY_ORIGINAL_EXCEPTION_IDENTITY_MISSING")
                self.assertEqual(result["create_exception"]["message"], str(f.first))
                self.assertEqual(result["effective_disposition"], "apparatus_error")
                self.assertFalse(result["retirement"]["retired"])
                f.assert_no_later_command_or_mutation()

    def test_late_retirement_uncertainty_stops_remaining_acquisitions(self):
        for role in SOURCE_ROLES:
            for fault in ("inspect", "psql", "stop", "rm"):
                with self.subTest(controller=role, fault=fault):
                    f = Fixture(self, role)
                    original = FictionalOriginal(0)
                    f.ns["CHILDREN"].append(original)
                    f.fault = fault
                    result = f.ns["retire"](f.cid, f.nonce, True, True)
                    self.assertTrue(any(exc is f.first for exc in f.command_errors),
                                    "STORE_CUSTODY_ORIGINAL_EXCEPTION_IDENTITY_MISSING")
                    self.assertFalse(result["retired"],
                                     "STORE_CUSTODY_FALSE_RETIREMENT")
                    self.assertIs(f.ns["CHILDREN"][0], original)
                    self.assertEqual(original.wait_calls, [])
                    f.assert_no_later_command_or_mutation()

    def test_later_basis_cannot_escape_case_custody(self):
        for role in SOURCE_ROLES:
            with self.subTest(controller=role):
                f = Fixture(self, role)
                unknown = {"sequence": 5, "no_handle": True,
                           "original_exception": {"message": str(f.first)}}
                materialized = {"migrations": []}
                f.ns["materialize"] = lambda: materialized
                fictional_case = {"selector": "fictional-case", "variant": "fictional-clean"}
                fictional_variants = {"fictional-clean": {"fictional": True}}
                f.ns["CASES"] = [fictional_case]
                f.ns["VARIANTS"] = fictional_variants
                packet = {"matrix": f.ns["CASES"], "variants": fictional_variants}
                packet_bytes = json.dumps(packet, sort_keys=True).encode()
                packet_name = "fictional-contrast-packet"
                f.files[packet_name] = packet_bytes
                if role == "contrasts":
                    f.ns["INPUTS"] = {"contrast_manifest": [
                        packet_name, len(packet_bytes), hashlib.sha256(packet_bytes).hexdigest()]}
                def fictional_input_path(value):
                    self.assertEqual(value, packet_name)
                    f.events.append(("packet_read", value))
                    return FictionalPath(f, value)
                f.ns["input_path"] = fictional_input_path
                case_arguments = []
                def case_first_becomes_uncertain(*args):
                    self.assertEqual(args[:2], (1, "fictional-case"))
                    if role == "contrasts":
                        self.assertIs(args[2], fictional_case)
                        self.assertTrue(any(e[0] == "packet_read" for e in f.events),
                                        "fictional contrast packet initialization not reached")
                    else:
                        self.assertIs(args[2], materialized)
                    case_arguments.append(args)
                    f.ns["ACQUISITION_UNCERTAIN"] = unknown
                    f.first_uncertainty = unknown
                    f.fault_event_index = len(f.events)
                    f.fault_sequence = f.ns["SEQ"]
                    return {"effective_disposition": "apparatus_error",
                            "original_exception": {"message": str(f.first)}}
                # Only the already-failed case dependency is fictional here.
                # The actual run() orchestration, basis() and command() are real.
                f.ns["run_case"] = case_first_becomes_uncertain
                with self.assertRaises(PassiveObservationReached):
                    f.ns["run"]()
                saved = f.saved["RESULT.private.json"]
                self.assertEqual(len(case_arguments), 1,
                                 "STORE_CUSTODY_CONFIGURED_CASE_PREREQUISITE_MISSING")
                self.assertEqual(saved["scope"], "installed-store-56" if role == "native"
                                 else "installed-store-contrasts-15")
                if role == "contrasts":
                    self.assertEqual(saved["matrix"], [fictional_case])
                    self.assertEqual(saved["variants"], fictional_variants)
                else:
                    self.assertEqual(saved["materialized"], materialized)
                self.assertEqual(saved["overall"], "apparatus_error")
                self.assertEqual(f.saved["RESULT.private.json"]["cases"][0]["original_exception"]["message"],
                                 str(f.first))
                f.assert_no_later_command_or_mutation()
