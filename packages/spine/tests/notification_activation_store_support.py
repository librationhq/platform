"""Closed normal-entry support for the installed notification authority witnesses.

Loading this module is inert. Acquisition and execution belong to run_installed56.
The separately dispatched comparison programme is never run by this module.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
import hashlib
import math
from pathlib import Path
from typing import Any

PUBLIC_FAILURE_CODES = frozenset({
    "PRECONDITION", "DEADLINE", "SOURCE", "RUNTIME", "AUTHORITY", "DISPATCH",
    "SEMANTIC", "APPARATUS", "RETIREMENT", "PERSISTENCE", "CANCELLED",
})
DATA = Path(__file__).parent / "notification_activation_store_data"


class StoreNormalFailure(AssertionError):
    """Only a fixed coordinate-free status crosses the normal public boundary."""
    def __init__(self, code: str):
        self.code = code if type(code) is str and code in PUBLIC_FAILURE_CODES else "APPARATUS"
        super().__init__("notification activation store: " + self.code)


def project_public_failure(code: str) -> dict[str, Any]:
    return {"schema_version": 1, "status": "refused",
            "code": code if type(code) is str and code in PUBLIC_FAILURE_CODES else "APPARATUS",
            "collected_cases": 1, "required_internal_cases": 56}


def approved_selectors() -> tuple[str, ...]:
    body = (DATA / "native-source.json").read_bytes()
    if (len(body), hashlib.sha256(body).hexdigest()) != (29548, 'c987d2271ebaafad6370be22921278e91d638acfee0b0206817cad6ff957b283'):
        raise StoreNormalFailure("SOURCE")
    value = json.loads(body)["selectors"]
    if (type(value) is not list or len(value) != 56 or len(set(value)) != 56
            or any(type(item) is not str or not item.startswith("test_") for item in value)):
        raise StoreNormalFailure("SOURCE")
    return tuple(value)


def validate_native56_inventory(selectors: Any) -> tuple[str, ...]:
    expected = approved_selectors()
    if type(selectors) not in (list, tuple) or tuple(selectors) != expected:
        raise StoreNormalFailure("SOURCE")
    return expected


def conservative_deadline(*, observed_monotonic: float, elapsed_lower_bound: float,
                          lookup_latency: float, rounding_uncertainty: float,
                          launch_uncertainty: float, reserve: float = 150.0) -> tuple[float, float]:
    """Return the one finish/operation deadline; every uncertainty shortens it.

    The caller must independently authenticate the original statespec ancestor.
    No module, unittest, controller, or child start earns a new 1800 seconds.
    """
    numbers = (observed_monotonic, elapsed_lower_bound, lookup_latency,
               rounding_uncertainty, launch_uncertainty, reserve)
    if any(type(n) not in (int, float) or not math.isfinite(n) or n < 0 for n in numbers):
        raise StoreNormalFailure("DEADLINE")
    if reserve < 150 or launch_uncertainty < 1:
        raise StoreNormalFailure("DEADLINE")
    finish = observed_monotonic + 1800 - elapsed_lower_bound - lookup_latency - rounding_uncertainty - launch_uncertainty
    operation = finish - reserve
    if operation <= observed_monotonic:
        raise StoreNormalFailure("DEADLINE")
    return finish, operation


@dataclass(frozen=True)
class Native56Result:
    payload: dict[str, Any]
    controller_returncode: int
    completion_ack: dict[str, Any]
    expectations: dict[str, Any]
    complete_outer_capture: bool
    result_identity: tuple[int, str]
    outer_captures: tuple[dict[str, Any], ...]
    resource_receipts: tuple[dict[str, Any], ...]
    result_bytes: bytes
    inner_captures: tuple[dict[str, Any], ...] = ()


def _require(condition: bool, code: str) -> None:
    if not condition:
        raise StoreNormalFailure(code)


def _hex(value: Any, width: int) -> bool:
    return type(value) is str and len(value) == width and all(c in "0123456789abcdef" for c in value)


def _validate_native56_result(result: Native56Result) -> dict[str, Any]:
    """Accept actual closed native evidence, never aggregate unittest counts."""
    _require(type(result) is Native56Result, "APPARATUS")
    p, ack, expected = result.payload, result.completion_ack, result.expectations
    _require(type(p) is dict and type(ack) is dict and type(expected) is dict, "APPARATUS")
    _require(type(result.controller_returncode) is int and result.controller_returncode == 0, "DISPATCH")
    _require(result.complete_outer_capture is True, "PERSISTENCE")
    _require(set(ack) == {"schema_version", "overall", "internal_cases", "private_complete", "custody_clear", "result_identity"}, "PERSISTENCE")
    _require(type(ack["schema_version"]) is int and ack["schema_version"] == 1
             and ack["overall"] == "all_56_pass" and type(ack["internal_cases"]) is int
             and ack["internal_cases"] == 56 and ack["private_complete"] is True
             and ack["custody_clear"] is True, "PERSISTENCE")
    _require(type(result.result_identity) is tuple and len(result.result_identity) == 2
             and type(result.result_identity[0]) is int and result.result_identity[0] > 0
             and _hex(result.result_identity[1], 64)
             and ack["result_identity"] == list(result.result_identity), "PERSISTENCE")
    _require(type(result.outer_captures) is tuple and len(result.outer_captures) == 2
             and [row.get("role") for row in result.outer_captures] == ["stdout", "stderr"]
             and all(type(row.get("bytes")) is int and row["bytes"] >= 0
                     and _hex(row.get("sha256"), 64) and row.get("closed") is True
                     and row.get("fsynced") is True for row in result.outer_captures), "PERSISTENCE")
    _require(set(expected) == {"controller", "inputs", "authority_inputs", "acquisition", "subject", "tree",
                              "product_graph", "creator", "database", "image", "loaded_modules"}, "SOURCE")
    source = json.loads((DATA / "native-source.json").read_bytes())
    _require(expected["product_graph"] == source["product_graph"]
             and expected["inputs"] == source["inputs"]
             and set(expected["authority_inputs"]) == set(source["authority_provenance"])
             and set(expected["controller"]) == {"operate", "case_caller"}
             and all(_hex(v, 64) for v in expected["controller"].values())
             and _hex(expected["subject"], 40) and _hex(expected["tree"], 40)
             and expected["creator"] == "act1_store_creator" and expected["database"] == "act1_store_20261004"
             and expected["image"].startswith("sha256:") and _hex(expected["image"][7:], 64), "SOURCE")
    _require(type(result.resource_receipts) is tuple and len(result.resource_receipts) == 56, "RETIREMENT")
    _require(type(result.result_bytes) is bytes and (len(result.result_bytes), hashlib.sha256(result.result_bytes).hexdigest()) == result.result_identity
             and json.loads(result.result_bytes) == p, "PERSISTENCE")
    required = {"scope", "overall", "cases", "unrun", "authority_inputs", "acquisition",
                "inputs", "controller", "materialized", "source_after"}
    _require(required <= set(p), "APPARATUS")
    _require(p["scope"] == "installed-store-56" and p["overall"] == "all_56_pass" and p["unrun"] == [], "SEMANTIC")
    _require(not any(key in p for key in ("original_exception", "private_persistence_exception", "normal_custody_quarantine")), "APPARATUS")
    _require(p["controller"] == expected["controller"] and p["inputs"] == expected["inputs"], "SOURCE")
    _require(p["authority_inputs"] == expected["authority_inputs"] and all(type(row) is dict
             and set(row) == {"prior_relative_reference", "bytes", "sha256"}
             and type(row["bytes"]) is int and row["bytes"] > 0 and _hex(row["sha256"], 64)
             for row in expected["authority_inputs"].values()), "AUTHORITY")
    _require(p["acquisition"] == expected["acquisition"], "RUNTIME")
    _require(p["source_after"] == {"subject": expected["subject"], "tree": expected["tree"], "clean": True}, "SOURCE")
    required_modules = {"packages.spine.criteria.people", "packages.spine.notify.compose", "packages.spine.notify.token",
                        "packages.spine.activation.authority", "psycopg", "pydantic", "pydantic_core"}
    _require(set(expected["loaded_modules"]) == required_modules and all(type(pin) is list and len(pin) == 2
             and type(pin[0]) is int and pin[0] > 0 and _hex(pin[1], 64) for pin in expected["loaded_modules"].values()), "RUNTIME")
    materialized = p["materialized"]
    _require(type(materialized) is dict and materialized.get("basis") == expected["subject"]
             and materialized.get("incumbent") == expected["product_graph"], "SOURCE")
    selectors = approved_selectors()
    cases = p["cases"]
    _require(type(cases) is list and len(cases) == 56, "SEMANTIC")
    _require([c.get("selector") for c in cases if type(c) is dict] == list(selectors), "SEMANTIC")
    expected_ledger = {Path(path).name[:4]: pin[1] for path, pin in expected["product_graph"].items()
                       if path.startswith("db/migrations/")}
    incumbent = {key: value for key, value in expected_ledger.items() if key != "0129"}
    _require(len(expected_ledger) == 129 and len(incumbent) == 128, "SOURCE")
    _require(type(result.inner_captures) is tuple and len(result.inner_captures) == 56, "PERSISTENCE")
    for ordinal, (case, selector, owned) in enumerate(zip(cases, selectors, result.resource_receipts), 1):
        _require(type(case) is dict and type(case.get("ordinal")) is int
                 and case["ordinal"] == ordinal and case["effective_disposition"] == "pass"
                 and case["disposition"] == "pass" and case["cleanup_errors"] == [], "SEMANTIC")
        _require(not any(key in case for key in ("original_exception", "persistence_exception", "retirement_exception", "create_exception")), "APPARATUS")
        _require(case["incumbent_ledger"] == incumbent and case["child_returncode"] == 0, "APPARATUS")
        _require(_hex(case["nonce"], 64) and type(owned) is dict
                 and set(owned) == {"ordinal", "cid", "nonce", "image"} and owned["ordinal"] == ordinal
                 and owned["nonce"] == case["nonce"] and owned["image"] == expected["image"]
                 and _hex(owned["cid"], 64), "RETIREMENT")
        retirement = case["retirement"]
        _require(type(retirement) is dict and retirement.get("ownership") == "proved"
                 and retirement.get("retired") is True and retirement.get("stopped") is True
                 and retirement.get("removed") is True and retirement.get("errors") == []
                 and retirement.get("nologin_restored_for_all_existing_roles") is True
                 and retirement.get("absent_runtime_roles") == []
                 and retirement.get("nologin_actual") == ["spine_activation_registrar|f", "spine_app|f"]
                 and retirement.get("cid") == owned["cid"], "RETIREMENT")
        child = case["child_result"]
        _require(type(child) is dict and child.get("ordinal") == ordinal and child.get("selector") == selector
                 and child.get("nonce") == case["nonce"] and child.get("disposition") == "pass"
                 and child.get("cleanup_errors") == [], "APPARATUS")
        for stage in ("loaded_before", "loaded_seated", "loaded_after"):
            loaded = child[stage]
            _require(type(loaded) is dict and set(expected["loaded_modules"]) <= set(loaded), "RUNTIME")
            for name, pin in expected["loaded_modules"].items():
                row = loaded[name]
                _require(type(row) is dict and [row.get("bytes"), row.get("sha256")] == pin, "RUNTIME")
        test = child["unittest"]
        _require(type(test) is dict and type(test.get("testsRun")) is int and test["testsRun"] == 1
                 and test.get("successful") is True and test.get("apparatus") is False
                 and all(test.get(key) == [] for key in ("errors", "failures", "skips", "expectedFailures",
                                                        "unexpectedSuccesses", "exceptions_and_subtests")), "SEMANTIC")
        apply = child["supplemental_apply"]
        _require(type(apply) is dict and apply.get("registered_migration") is True and apply.get("complete") is True
                 and apply.get("creator") == expected["creator"] and apply.get("database") == expected["database"]
                 and apply.get("transaction_status") == 0 and apply.get("input_sha256") == expected_ledger["0129"]
                 and type(apply.get("status_messages")) is list and apply["status_messages"][0] == "BEGIN"
                 and apply["status_messages"][-1] == "COMMIT", "APPARATUS")
        ledger = child["catalog_after_apply"]["ledger"]
        _require(type(ledger) is list and len(ledger) == 129 and dict(ledger) == expected_ledger, "SOURCE")
        from datetime import datetime, timedelta
        from uuid import UUID
        sources = child["sources"]
        _require(type(sources) is dict and set(sources) == {"operation_clock_utc", "expiry_utc", "database", "creator",
                    "typed_class", "primary_tenant", "foreign_tenant", "notice", "approval"}
                 and sources["database"] == expected["database"] and sources["creator"] == expected["creator"]
                 and sources["typed_class"] == "act1_store_owned_factory.PreparedSources", "APPARATUS")
        for key in ("primary_tenant", "foreign_tenant", "notice", "approval"):
            _require(type(sources[key]) is str and str(UUID(sources[key])) == sources[key], "APPARATUS")
        _require(sources["primary_tenant"] != sources["foreign_tenant"], "APPARATUS")
        observed, expiry = (datetime.fromisoformat(sources[key]) for key in ("operation_clock_utc", "expiry_utc"))
        _require(observed.utcoffset() == timedelta(0) and expiry.utcoffset() == timedelta(0)
                 and expiry - observed == timedelta(days=1), "APPARATUS")
        captures = result.inner_captures[ordinal - 1]
        _require(type(captures) is dict and set(captures) == {"ordinal", "files"} and captures["ordinal"] == ordinal
                 and captures["files"] == case["captures"], "PERSISTENCE")
        capture_map = {row["name"]: row for row in captures["files"]}
        _require(len(capture_map) == len(captures["files"]) and len(capture_map) == 2 * len(case["commands"]), "PERSISTENCE")
        _require(type(case["commands"]) is list and len(case["commands"]) > 0
                 and [command.get("sequence") for command in case["commands"]] == list(range(1, len(case["commands"]) + 1))
                 and all(type(command.get("sequence")) is int for command in case["commands"]), "PERSISTENCE")
        for command in case["commands"]:
            for stream in ("stdout", "stderr"):
                name = "raw-%d.%s" % (command["sequence"], stream)
                row = capture_map[name]
                _require(set(row) == {"name", "bytes", "sha256"} and type(row["bytes"]) is int
                         and 0 <= row["bytes"] <= 1048576 and _hex(row["sha256"], 64)
                         and row["sha256"] == command[stream + "_sha256"], "PERSISTENCE")
        sessions = child["sessions"]
        labels = ("owner", "app", "registrar", "writer", "observer")
        _require(type(sessions) is list and len(sessions) == 5
                 and [s.get("label") for s in sessions if type(s) is dict] == list(labels), "APPARATUS")
        foreign = selector in ("test_cross_tenant_tables_and_function_refuse", "test_stored_foreign_and_self_bundle_predecessors_refuse")
        roles = (expected["creator"], "spine_app", "spine_activation_registrar", "spine_app",
                 "spine_app" if foreign else expected["creator"])
        pids = []
        for session, role, label in zip(sessions, roles, labels):
            identity = session["identity"]
            _require(type(identity) is list and len(identity) == 5
                     and identity[:3] == [expected["database"], role, role]
                     and identity[3] == child["sources"]["foreign_tenant" if foreign and label == "observer" else "primary_tenant"]
                     and type(identity[4]) is int and identity[4] > 0
                     and type(session.get("transaction_status")) is int and session["transaction_status"] == 0, "APPARATUS")
            if role in ("spine_app", "spine_activation_registrar"):
                _require(session["flags"] == [False] * 5, "APPARATUS")
            pids.append(identity[4])
        _require(len(set(pids)) == 5, "APPARATUS")
        _require(type(case["commands"]) is list and all(command.get("reaped") is True
                 and type(command.get("returncode")) is int for command in case["commands"]), "RETIREMENT")
    return {"schema_version": 1, "status": "passed", "collected_cases": 1, "internal_cases": 56}


def validate_native56_result(result: Native56Result) -> dict[str, Any]:
    try:
        return _validate_native56_result(result)
    except StoreNormalFailure:
        raise
    except BaseException:
        raise StoreNormalFailure("APPARATUS") from None


def retain_secondary(original: BaseException, secondary: BaseException,
                     errors: list[BaseException], context: str) -> None:
    """Retain actual objects before optional diagnostics; never render a fault recursively."""
    errors.append(secondary)
    try:
        note = context + ": " + repr(secondary)
    except BaseException as formatting_failure:
        errors.append(formatting_failure)
        note = context + ": diagnostic unavailable"
    try:
        original.add_note(note)
    except BaseException as note_failure:
        errors.append(note_failure)


def private_failure_diagnostic(original: BaseException, errors: list[BaseException]) -> dict[str, Any]:
    """Best-effort private text; object custody survives every formatting failure."""
    try:
        import traceback
        return {"type": type(original).__name__, "message": str(original),
                "traceback": "".join(traceback.format_exception(type(original), original, original.__traceback__)),
                "secondary_errors": [repr(error) for error in errors]}
    except BaseException as formatting_failure:
        retain_secondary(original, formatting_failure, errors, "private diagnostic formatting failure")
        return {"diagnostic": "unavailable", "nonpassing": True}


def run_installed56() -> Native56Result:
    """Dispatch only after the separately qualified closed inputs/handoff exist."""
    import os
    import tempfile
    import traceback
    envelope = None
    try:
        os.umask(0o077)
        envelope = Path(tempfile.mkdtemp(prefix="store-normal-capture-", dir="/private/tmp" if os.sys.platform == "darwin" else "/tmp"))
        return _execute_normal_native56(envelope)
    except BaseException as failure:
        # Only our exact fixed public envelope carries a nominated earlier primary.
        # A secondary diagnostic failure never replaces that actual object.
        original = failure.private_failure if type(failure) is StoreNormalFailure and "private_failure" in failure.__dict__ else failure
        errors = failure.private_secondary_errors if type(failure) is StoreNormalFailure and "private_secondary_errors" in failure.__dict__ else []
        diagnostic_failed = False
        if envelope is not None:
            prior_errors = len(errors)
            body = private_failure_diagnostic(original, errors)
            diagnostic_failed = len(errors) != prior_errors
            try:
                with (envelope / "preflight-or-dispatch.private.json").open("x") as capture:
                    json.dump(body, capture)
                    capture.write("\n");capture.flush();os.fsync(capture.fileno())
            except BaseException as persistence_failure:
                retain_secondary(original, persistence_failure, errors, "private first-error capture failure")
                diagnostic_failed = True
        if type(failure) is StoreNormalFailure and not diagnostic_failed:
            failure.private_failure = original
            failure.private_secondary_errors = errors
            raise failure from None
        public = StoreNormalFailure("PERSISTENCE" if diagnostic_failed or envelope is None else "APPARATUS")
        public.private_failure = original
        public.private_secondary_errors = errors
        raise public from None


def _private_regular(path: Path) -> bytes:
    import os
    import stat
    st = path.lstat()
    if (not path.is_absolute() or path != path.resolve() or not stat.S_ISREG(st.st_mode)
            or st.st_uid != os.getuid() or st.st_nlink != 1 or stat.S_IMODE(st.st_mode) != 0o600):
        raise StoreNormalFailure("PRECONDITION")
    return path.read_bytes()


def qualified_normal_deadline(normal: dict[str, Any], repository: Path, *, binding: dict[str, Any],
                              controller: bool = False) -> tuple[float, float]:
    """Join the qualified cooperative prelaunch finish to this actual invocation.

    This is a cooperative chain contract, not hostile same-UID authentication.
    The current producer remains empty/unqualified and cannot launch resources.
    """
    import os
    import time
    required = {"profile_id", "deadline_record", "deadline_identity", "source_admission_record",
                "source_admission_identity", "invocation"}
    if type(normal) is not dict or set(normal) != required:
        raise StoreNormalFailure("PRECONDITION")
    if normal["profile_id"] != "local-cpython3143-macosarm64":
        raise StoreNormalFailure("RUNTIME")
    producers = json.loads((DATA / "deadline-producers.json").read_bytes())
    if producers.get("schema_version") != 1 or producers.get("state") != "INDEPENDENTLY_QUALIFIED_ORIGIN_HANDOFF":
        raise StoreNormalFailure("DEADLINE")
    body = _private_regular(Path(normal["deadline_record"]))
    if [len(body), hashlib.sha256(body).hexdigest()] != normal["deadline_identity"]:
        raise StoreNormalFailure("DEADLINE")
    origin = json.loads(body)
    keys = {"schema_version", "producer", "command_start_monotonic", "command_finish_monotonic",
            "operation_finish_monotonic", "command", "original_pid", "invocation_nonce", "source_subject",
            "source_tree", "parent_chain", "clock_id"}
    if type(origin) is not dict or set(origin) != keys or type(origin["schema_version"]) is not int or origin["schema_version"] != 1:
        raise StoreNormalFailure("DEADLINE")
    producer = origin["producer"]
    if (producer not in producers.get("producers", []) or type(producer) is not dict
            or set(producer) != {"path", "bytes", "sha256"} or producer["path"] != "evals/run_evals.py"):
        raise StoreNormalFailure("DEADLINE")
    actual = (repository / producer["path"]).read_bytes()
    if [len(actual), hashlib.sha256(actual).hexdigest()] != [producer["bytes"], producer["sha256"]]:
        raise StoreNormalFailure("DEADLINE")
    info = time.get_clock_info("monotonic")
    clock = {"implementation": info.implementation, "monotonic": info.monotonic,
             "adjustable": info.adjustable, "resolution": info.resolution}
    invocation = normal["invocation"]
    invocation_keys = {"original_pid", "invocation_nonce", "parent_chain", "clock_id",
                       "command_start_monotonic", "command_finish_monotonic"}
    chain = origin["parent_chain"]
    now = time.monotonic()
    start, finish, operation = (origin[k] for k in ("command_start_monotonic", "command_finish_monotonic", "operation_finish_monotonic"))
    if (type(invocation) is not dict or set(invocation) != invocation_keys
            or any(invocation[k] != origin[k] for k in invocation_keys)
            or origin["clock_id"] != clock or clock["monotonic"] is not True or clock["adjustable"] is not False
            or type(chain) is not list or len(chain) < 2 or len(set(chain)) != len(chain)
            or any(type(pid) is not int or pid <= 0 for pid in chain)
            or origin["original_pid"] != chain[0] or not _hex(origin["invocation_nonce"], 64)
            or (os.getppid() != chain[-1] if controller else [os.getppid(), os.getpid()] != chain[-2:])
            or origin["source_subject"] != binding["subject"] or origin["source_tree"] != binding["tree"]
            or not _hex(binding["subject"], 40) or not _hex(binding["tree"], 40)
            or any(type(x) not in (int, float) or not math.isfinite(x) for x in (start, finish, operation))
            or start < 0 or start > now or finish != start + 1800 or operation > finish - 150 or operation <= now
            or origin["command"] != ["python3", "evals/statespec_shards.py"]):
        raise StoreNormalFailure("DEADLINE")
    return finish, operation


def verify_normal_source(binding: dict[str, Any], repository: Path, *, controller: bool = False) -> dict[str, Any]:
    """Verify fixed external admission bytes and the actual normal parent.

    The exact private binding/receipt/command must first be independently/root
    qualified. Matching this receipt's shape or hash grants no qualification.
    The external receipt is created after its selected source commit and names
    that exact subject/tree; no checked-in receipt registry or commit cycle.
    """
    import platform
    import sys
    normal = binding["normal"]
    identity = normal["source_admission_identity"]
    if (type(identity) is not list or len(identity) != 2 or type(identity[0]) is not int
            or identity[0] <= 0 or not _hex(identity[1], 64)):
        raise StoreNormalFailure("SOURCE")
    body = _private_regular(Path(normal["source_admission_record"]))
    if [len(body), hashlib.sha256(body).hexdigest()] != identity:
        raise StoreNormalFailure("SOURCE")
    admission = json.loads(body)
    if (type(admission) is not dict or set(admission) != {"schema_version", "source_subject", "source_tree", "files", "parent_profile"}
            or admission["schema_version"] != 1 or admission["source_subject"] != binding["subject"]
            or admission["source_tree"] != binding["tree"]):
        raise StoreNormalFailure("SOURCE")
    package = "exchange/session-prepared-2026-09-25/source/act1-store-integration-2026-10-06/"
    required_files = {package + item for item in ("native/operate.py", "native/case_caller.py", "contrasts/operate.py", "contrasts/case_caller.py")}
    required_files |= {"packages/spine/tests/notification_activation_store_support.py", "packages/spine/tests/test_notification_activation_store.py"}
    required_files |= {str(path.relative_to(repository)) for path in DATA.rglob("*.json")}
    files = admission["files"]
    if type(files) is not dict or set(files) != required_files:
        raise StoreNormalFailure("SOURCE")
    for relative, pin in files.items():
        target = repository / relative
        if target.resolve() != target or target.is_symlink():
            raise StoreNormalFailure("SOURCE")
        actual = target.read_bytes()
        if [len(actual), hashlib.sha256(actual).hexdigest()] != pin:
            raise StoreNormalFailure("SOURCE")
    # Controller checks this source receipt too. Its own child profile is already
    # bound by the four native role checks; the normal parent checks its actual
    # process here, before controller acquisition, and again after consumption.
    if not controller:
        import sysconfig
        parent = admission["parent_profile"]
        actual = Path(sys.executable).resolve().read_bytes()
        profile = {"implementation": platform.python_implementation(), "version": list(sys.version_info[:3]),
                   "platform": sys.platform, "machine": platform.machine(),
                   "executable": [len(actual), hashlib.sha256(actual).hexdigest()]}
        if sys.platform == "darwin" and sysconfig.get_config_var("PYTHONFRAMEWORK"):
            framework = (Path(sysconfig.get_config_var("PYTHONFRAMEWORKPREFIX")) /
                         (sysconfig.get_config_var("PYTHONFRAMEWORK") + ".framework") /
                         "Versions" / sysconfig.get_config_var("VERSION") /
                         sysconfig.get_config_var("PYTHONFRAMEWORK"))
            raw = framework.resolve().read_bytes()
            profile["framework"] = [len(raw), hashlib.sha256(raw).hexdigest()]
        if parent != profile:
            raise StoreNormalFailure("RUNTIME")
    return admission


def normal_authority_refs(repository: Path) -> dict[str, list[Any]]:
    base = repository / "packages/spine/tests/notification_activation_store_data"
    body = (base / "authority-index.json").read_bytes()
    if (len(body), hashlib.sha256(body).hexdigest()) != (2683, "a54cb2573e902d69f24cb4f7a2b851d432dc1c5199f39c67489034473cb96cec"):
        raise StoreNormalFailure("AUTHORITY")
    index = json.loads(body)
    refs = {}
    for role, row in index["records"].items():
        target = base / row["relative_path"]
        value = target.read_bytes()
        if [len(value), hashlib.sha256(value).hexdigest()] != [row["bytes"], row["sha256"]]:
            raise StoreNormalFailure("AUTHORITY")
        record = json.loads(value)
        if record["original"] != row["original"] or record["excluded_receipt_spans"] != []:
            raise StoreNormalFailure("AUTHORITY")
        refs[role] = [row["original"]["relative_reference"], row["bytes"], row["sha256"]]
    return refs


def finalize_outer_captures(streams: tuple[tuple[str, Any], ...], *, read_capture: Any,
                            sync_capture: Any, original: BaseException | None = None
                            ) -> tuple[list[dict[str, Any]], list[BaseException], BaseException | None]:
    """Finish both actual streams while preserving the first error object.

    Explicit read/sync operation seams support independent coupled-fault controls.
    Production supplies the actual envelope read and os.fsync, with no fallback.
    Every opened stream is handled even if an earlier close or reread failed.
    """
    captures, capture_errors = [], []
    for role, stream in streams:
        if stream is None:
            continue
        complete = True
        try:
            stream.flush();sync_capture(stream.fileno())
        except BaseException as failure:
            complete = False
            if original is None:
                original = failure
                capture_errors.append(failure)
            else:
                retain_secondary(original, failure, capture_errors, 'secondary outer capture failure')
        try:
            stream.close()
        except BaseException as failure:
            complete = False
            if original is None:
                original = failure
                capture_errors.append(failure)
            else:
                retain_secondary(original, failure, capture_errors, 'secondary outer capture close failure')
        try:
            actual = read_capture(role)
            if complete:
                captures.append({"role": role, "bytes": len(actual), "sha256": hashlib.sha256(actual).hexdigest(), "closed": True, "fsynced": True})
        except BaseException as failure:
            if original is None:
                original = failure
                capture_errors.append(failure)
            else:
                retain_secondary(original, failure, capture_errors, 'secondary outer capture reread failure')
    return captures, capture_errors, original


def _execute_normal_native56(envelope: Path) -> Native56Result:
    import os
    import subprocess
    import tempfile
    import time
    import signal
    import traceback
    repository = Path(__file__).resolve().parents[3]
    value = os.environ.get("SPINE_STORE_NORMAL_BINDING")
    if not value:
        raise StoreNormalFailure("PRECONDITION")
    binding_bytes = _private_regular(Path(value))
    binding = json.loads(binding_bytes)
    required = {"schema_version", "repository", "subject", "tree", "acquisition", "attempt", "native_paths", "port", "run_prefix", "authority_paths", "normal"}
    if type(binding) is not dict or set(binding) != required or binding["schema_version"] != 2 or Path(binding["repository"]) != repository:
        raise StoreNormalFailure("PRECONDITION")
    finish, operation = qualified_normal_deadline(binding["normal"], repository, binding=binding)
    admission = verify_normal_source(binding, repository)
    profile_bytes = (DATA / "cached-local-profile.json").read_bytes()
    if (len(profile_bytes), hashlib.sha256(profile_bytes).hexdigest()) != (176054, "88759cb8d4e893c453820ca39f019e0b6274d983f016c586a1e4c6778ac9afc0"):
        raise StoreNormalFailure("RUNTIME")
    profile = json.loads(profile_bytes)
    refs = normal_authority_refs(repository)
    for role, pin in profile["native_roles"].items():
        operand = Path(binding["native_paths"][role])
        actual = operand.read_bytes()
        if [len(actual), hashlib.sha256(actual).hexdigest()] != pin:
            raise StoreNormalFailure("RUNTIME")
    for role, row in json.loads((DATA / "authority-index.json").read_bytes())["records"].items():
        if Path(binding["authority_paths"][role]) != (DATA / row["relative_path"]).resolve():
            raise StoreNormalFailure("AUTHORITY")
    attempt = Path(binding["attempt"])
    acquisition = Path(binding["acquisition"])
    if (not attempt.is_absolute() or attempt != attempt.resolve() or attempt.exists() or attempt.is_symlink()
            or attempt.is_relative_to(repository) or attempt.is_relative_to(acquisition)):
        raise StoreNormalFailure("PRECONDITION")
    source = repository / "exchange/session-prepared-2026-09-25/source/act1-store-integration-2026-10-06/native"
    # The separately root-qualified command retains one original controller object.
    # Cancellation/unknown-original custody is not turned into a passing exit.
    os.umask(0o077)
    out = err = proc = None
    captures = []
    original = None
    acquisition_entered = False
    capture_errors = []
    secondary_errors = []
    try:
        out = (envelope / "stdout.private").open("xb")
        err = (envelope / "stderr.private").open("xb")
        verify_normal_source(binding, repository)
        finish, operation = qualified_normal_deadline(binding["normal"], repository, binding=binding)
        acquisition_entered = True
        proc = subprocess.Popen([binding["native_paths"]["python"], "-I", "-S", "-B", str(source / "operate.py"),
                                 "--dispatch", "ACT1-STORE-INSTALLED-56-R1", "--binding", value],
                                stdin=subprocess.DEVNULL, stdout=out, stderr=err, cwd=repository,
                                env={"PATH": "/usr/bin:/bin", "LC_ALL": "C", "TZ": "UTC"}, start_new_session=True)
        proc.wait(timeout=max(0.001, finish - time.monotonic()))
    except BaseException as failure:
        original = failure
        if proc is not None and proc.returncode is None:
            # Exactly one original-object TERM/KILL/reap sequence; no PID lookup
            # or substituted object. Unresolved custody remains passive below.
            for sig in (signal.SIGTERM, signal.SIGKILL):
                try:
                    os.killpg(proc.pid, sig)
                except ProcessLookupError:
                    pass
                except BaseException as secondary:
                    retain_secondary(original, secondary, secondary_errors, "controller retirement signal failure")
                try:
                    proc.wait(timeout=min(2, max(0.001, finish - time.monotonic())))
                    break
                except BaseException as secondary:
                    retain_secondary(original, secondary, secondary_errors, "controller retirement wait failure")
    finally:
        if original is not None:
            # Preserves the original object/parent in passive custody. This branch
            # may outlast the cap and is expressly not qualified normal terminal fit.
            while acquisition_entered and (proc is None or proc.returncode is None):
                try:
                    if proc is None:
                        time.sleep(2)
                    else:
                        try: proc.wait(timeout=2)
                        except subprocess.TimeoutExpired: pass
                except BaseException as wait_failure:
                    retain_secondary(original, wait_failure, secondary_errors, "passive original custody wait failure")
                    # Keep the established observation spacing before retrying the
                    # same original handle. An interval fault stays in custody too.
                    while True:
                        try:
                            time.sleep(2)
                            break
                        except BaseException as interval_failure:
                            retain_secondary(original, interval_failure, secondary_errors, "passive original custody interval failure")
        captures, capture_errors, original = finalize_outer_captures(
            (("stdout", out), ("stderr", err)),
            read_capture=lambda role: (envelope / (role + ".private")).read_bytes(),
            sync_capture=os.fsync, original=original)
    if original is not None:
        secondary_errors.extend(capture_errors)
        prior_errors = len(secondary_errors)
        failure_body = private_failure_diagnostic(original, secondary_errors)
        diagnostic_failed = len(secondary_errors) != prior_errors
        failure_body.update(controller_acquired=proc is not None,
                            returncode=None if proc is None else proc.returncode,
                            unknown_acquisition=acquisition_entered and proc is None)
        try:
            with (envelope / "failure.private.json").open("x") as failure_file:
                json.dump(failure_body, failure_file);failure_file.write("\n");failure_file.flush();os.fsync(failure_file.fileno())
        except BaseException as persistence_failure:
            retain_secondary(original, persistence_failure, secondary_errors, "private outer failure persistence error")
            diagnostic_failed = True
        public = StoreNormalFailure("PERSISTENCE" if capture_errors or diagnostic_failed else "CANCELLED" if type(original).__name__ in ("TimeoutExpired", "KeyboardInterrupt") else "DISPATCH")
        public.private_failure = original
        public.private_secondary_errors = secondary_errors
        raise public from None
    if proc.returncode != 0:
        raise StoreNormalFailure("DISPATCH")
    stdout = (envelope / "stdout.private").read_bytes()
    ack = json.loads(stdout)
    result_bytes = (attempt / "RESULT.private.json").read_bytes()
    payload = json.loads(result_bytes)
    resources = []
    inner_captures = []
    for ordinal, selector in enumerate(approved_selectors(), 1):
        folder = attempt / ("case-%02d" % ordinal)
        owned = json.loads((folder / "cid.json").read_bytes())
        resources.append({"ordinal": ordinal, **owned})
        child_bytes = (folder / "case-result.json").read_bytes()
        case = payload["cases"][ordinal - 1]
        if [len(child_bytes), hashlib.sha256(child_bytes).hexdigest()] != case["child_result_identity"] or json.loads(child_bytes) != case["child_result"]:
            raise StoreNormalFailure("PERSISTENCE")
        rows = []
        actual_names = [path.name for path in sorted(folder.glob("raw-*"))]
        if actual_names != [capture["name"] for capture in case["captures"]]:
            raise StoreNormalFailure("PERSISTENCE")
        for capture in case["captures"]:
            name = capture["name"]
            if (type(name) is not str or Path(name).name != name or not name.startswith("raw-")
                    or not name.endswith((".stdout", ".stderr"))):
                raise StoreNormalFailure("PERSISTENCE")
            raw = _private_regular(folder / name)
            row = {"name": name, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
            if row != capture:
                raise StoreNormalFailure("PERSISTENCE")
            rows.append(row)
        inner_captures.append({"ordinal": ordinal, "files": rows})
    verify_normal_source(binding, repository)
    qualified_normal_deadline(binding["normal"], repository, binding=binding)
    if time.monotonic() >= finish:
        raise StoreNormalFailure("DEADLINE")
    source_inventory = json.loads((DATA / "native-source.json").read_bytes())
    expectations = {"controller": {"operate": admission["files"][str((source / "operate.py").relative_to(repository))][1],
                                   "case_caller": admission["files"][str((source / "case_caller.py").relative_to(repository))][1]},
        "inputs": source_inventory["inputs"], "authority_inputs": {key: {"prior_relative_reference": pin[0], "bytes": pin[1], "sha256": pin[2]} for key, pin in refs.items()},
        "acquisition": {"receipt": profile["receipt_pin"], "intent": profile["intent_pin"], "producer": profile["producer"],
                         "native": {binding["native_paths"][role]: pin for role, pin in profile["native_roles"].items()},
                         "wheels": [row[:3] for row in profile["wheels"]], "installed_file_count": profile["installed_file_count"]}, "subject": binding["subject"], "tree": binding["tree"],
        "product_graph": source_inventory["product_graph"], "creator": "act1_store_creator", "database": "act1_store_20261004",
        "image": profile["image"], "loaded_modules": {}}
    # Runtime expectations originate in the qualified receipt, not the result's
    # own proposed loaded-module map. Source names use the fixed admitted graph.
    site_rows = {key: [size, digest] for key, size, digest in profile["installed_site_identity"]}
    for name, rel in {"packages.spine.criteria.people": "packages/spine/criteria/people.py", "packages.spine.notify.compose": "packages/spine/notify/compose.py",
                      "packages.spine.notify.token": "packages/spine/notify/token.py", "packages.spine.activation.authority": "packages/spine/activation/authority.py"}.items():
        expectations["loaded_modules"][name] = source_inventory["product_graph"][rel]
    for name, rel in {"psycopg": "psycopg/__init__.py", "pydantic": "pydantic/__init__.py", "pydantic_core": "pydantic_core/__init__.py"}.items():
        expectations["loaded_modules"][name] = site_rows[rel]
    return Native56Result(payload, proc.returncode, ack, expectations, True,
                         (len(result_bytes), hashlib.sha256(result_bytes).hexdigest()), tuple(captures), tuple(resources), result_bytes, tuple(inner_captures))
