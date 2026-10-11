"""Independent finite normal adapter controls; live native56 is a separate proof.

No acquisition/import IO at module scope. Synthetic faults here demonstrate
adapter refusal/public rendering, never native SQL or product discrimination.
Actual normal fault/restored56 and catalogue observations require root's serial
source/command/profile/resource/capture qualification and distinct result review.
"""
import ast
import copy
import hashlib
from dataclasses import replace
from contextlib import ExitStack, contextmanager
from types import SimpleNamespace
import importlib
import io
import json
import math
from pathlib import Path
import tempfile
import unittest
from unittest import mock

ORIGINAL_SELECTORS = ('test_positive_chain_and_actual_reader_role',
 'test_actual_app_and_registrar_cannot_set_role_invalidator',
 'test_actual_creator_future_sequence_defaults',
 'test_actual_mixed_write_40P01_victim',
 'test_application_dml_and_definer_call_denied',
 'test_apply_fixture_act_actual_mixed_cycle',
 'test_case_token_revocation_source_hook',
 'test_complete_admitted_source_hook_matrix',
 'test_constructor_and_trusted_context_errors',
 'test_cross_tenant_tables_and_function_refuse',
 'test_denied_signed_content_preserves_epoch_and_decision',
 'test_deterministic_reader_rollback_survivor',
 'test_deterministic_writer_rollback_survivor',
 'test_exact_replay_and_changed_request_bytes',
 'test_exact_sql_nested_numeric_text_vector',
 'test_expiry_change_stales_and_expired_revoke_commits',
 'test_fresh_ratify_authorize_after_elapsed_and_frozen_readiness',
 'test_global_cap_version_source_hook',
 'test_global_change_and_frozen_stop',
 'test_grant_chain_error_rolls_back_and_explicit_same_request_retry',
 'test_guard_update_zero_rows_and_self_assignment_refuse',
 'test_helper_acl_closure_and_actual_creator_future_objects',
 'test_immutable_history_and_registrar_source_ddl_denial',
 'test_independent_request_and_act_canonical_vectors',
 'test_independent_six_source_arrays',
 'test_invalidator_has_no_authority_or_source_acl',
 'test_lock_success_is_separate_from_guard_writes',
 'test_missing_authorize_in_otherwise_eligible_fixture',
 'test_missing_owner_provisioned_control_refuses',
 'test_non_synthetic_gate_evidence_is_missing_binding',
 'test_notice_safety_source_hook',
 'test_notice_urgency_source_hook',
 'test_null_expiry_cannot_persist_positive',
 'test_operator_name_source_hook',
 'test_per_call_time_advances_inside_one_transaction',
 'test_production_reader_owns_global_tenant_control_order',
 'test_published_fixed_bundle_vector_and_null_predecessor',
 'test_record_fixture_bundle_actual_mixed_cycle',
 'test_registrar_authorize_without_ratify_and_pointer_bypass',
 'test_registrar_direct_chain_and_generated_input_acl',
 'test_registrar_grant_attempt_leaves_forbidden_effective_acl_unchanged',
 'test_revoke_after_ended_notice_and_source_restore',
 'test_revoke_after_synthetic_flip',
 'test_revoke_disabled_actor_and_nonrevival',
 'test_revoke_exact_target_and_no_second_revoke',
 'test_revoke_tenant_then_control_and_no_global_readiness_lock',
 'test_revoke_when_global_policy_is_missing',
 'test_role_membership_table_ownership_and_force_rls',
 'test_same_tenant_actor_prior_bundle_binding_negatives',
 'test_source_change_rollback_is_coherent',
 'test_source_helper_return_shape_and_application_encoder_denial',
 'test_stale_revision_and_competing_live_scope_refuse',
 'test_state_only_bookkeeping_preserves_bundle',
 'test_installed_function_trigger_and_constraint_closure',
 'test_ordinary_bypass_and_hostile_search_path_controls',
 'test_stored_foreign_and_self_bundle_predecessors_refuse')
PUBLIC_CODES = frozenset({"PRECONDITION", "DEADLINE", "SOURCE", "RUNTIME", "AUTHORITY",
                         "DISPATCH", "SEMANTIC", "APPARATUS", "RETIREMENT",
                         "PERSISTENCE", "CANCELLED"})


def _support():
    return importlib.import_module("packages.spine.tests.notification_activation_store_support")


def _normal():
    return importlib.import_module("packages.spine.tests.test_notification_activation_store")


#: The entry's imports, call targets, names and attribute chains, by text (doors
#: 5016's A1 and 5020's A1). Any not listed in these three sets, a launcher among
#: them, is refused by name; a change to the entry's text is a change to these
#: sets, which shows in the diff.
ENTRY_IMPORTS = frozenset({"hashlib", "json", "unittest", "pathlib.Path",
                           ".notification_activation_store_support.approved_selectors"})
ENTRY_CALLS = frozenset({
    "Path", "Path(__file__).resolve", "_pin", "_read", "native56_drift", "approved_selectors",
    "hashlib.sha256", "hashlib.sha256(body).hexdigest", "json.loads", "path.is_file", "path.read_bytes",
    "body.split", "body.split(b'```json\\n', 1)[1].split", "bound['pins'].items", "drift.append",
    "verdicts.values", "sorted", "len", "any", "self.assertEqual"})
#: Every name the entry reads and every attribute chain it spells (door 5020's
#: A1): a launcher reached as a value, or a rebinding through `__builtins__`,
#: has to spell a name or chain that is not here.
ENTRY_NAMES = frozenset({
    "NAMED", "Path", "RECORD", "RECORD_PIN", "ROOT", "__file__", "_pin", "_read", "any",
    "approved_selectors", "body", "bound", "drift", "hashlib", "json", "len", "name", "native56_drift",
    "path", "record", "record_pin", "root", "self", "sorted", "unittest", "value", "verdicts", "want",
    "Path(__file__).resolve", "Path(__file__).resolve().parents", "body.split",
    "body.split(b'```json\\n', 1)[1].split", "bound['pins'].items", "drift.append", "hashlib.sha256",
    "hashlib.sha256(body).hexdigest", "json.loads", "path.is_file", "path.read_bytes", "self.assertEqual",
    "unittest.TestCase", "verdicts.values"})


def _entry_vocabulary(source):
    """Every import (with any alias); every call target, decorator or metaclass;
    and every name read and attribute chain, each as text."""
    imports, calls, names = set(), set(), set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            names.add(node.id)
        elif isinstance(node, ast.Attribute):
            names.add(ast.unparse(node))
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            base = "." * node.level + (node.module + "." if node.module else "") if isinstance(node, ast.ImportFrom) else ""
            imports |= {base + alias.name + ("" if alias.asname is None else " as " + alias.asname) for alias in node.names}
        elif isinstance(node, ast.Call):
            calls.add(ast.unparse(node.func))
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            calls |= {ast.unparse(decorator) for decorator in node.decorator_list}
            calls |= {ast.unparse(keyword.value) for keyword in getattr(node, "keywords", [])}
    return imports, calls, names


def _ack(identity=None):
    # All receipts below are synthetic predicate operands, never actual evidence.
    if identity is None:
        identity = _model_pin(b"{}")
    return {"schema_version": 1, "overall": "all_56_pass", "internal_cases": 56,
            "private_complete": True, "custody_clear": True,
            "result_identity": list(identity)}


MODEL_COMMIT = "ee6ace945e50c7d64c7db1294b95b5444b9b93b0"
MODEL_TREE = "ad1830487b5465484ec4fc66c9cb9c83dcd56bc5"
DATA_PINS = {
    "native-source.json": (29548, "c987d2271ebaafad6370be22921278e91d638acfee0b0206817cad6ff957b283"),
    "cached-local-profile.json": (176054, "88759cb8d4e893c453820ca39f019e0b6274d983f016c586a1e4c6778ac9afc0"),
    "authority-index.json": (2683, "a54cb2573e902d69f24cb4f7a2b851d432dc1c5199f39c67489034473cb96cec"),
}


def _model_pin(body):
    return len(body), hashlib.sha256(body).hexdigest()


def _public_data(support, name):
    # Only the named repository JSON source. Never follow a cache/receipt pointer.
    body = (support.DATA / name).read_bytes()
    if _model_pin(body) != DATA_PINS[name]:
        raise AssertionError("witness public source binding changed")
    return json.loads(body)


def _empty_result(support, *, returncode=0, ack=None, capture_complete=True):
    body = b"{}"
    return support.Native56Result({}, returncode, _ack() if ack is None else ack, {},
                                  capture_complete, _model_pin(body), (), (), body)


def _model_envelope(support, payload, expectations, resources):
    body = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    identity = _model_pin(body)
    ack = _ack(identity)
    stdout = json.dumps(ack, sort_keys=True, separators=(",", ":")).encode()
    rows = []
    for role, stream in (("stdout", stdout), ("stderr", b"")):
        n, h = _model_pin(stream)
        rows.append({"role": role, "bytes": n, "sha256": h, "closed": True, "fsynced": True})
    inner = tuple({"ordinal": case["ordinal"], "files": copy.deepcopy(case["captures"])}
                  for case in payload["cases"])
    return support.Native56Result(payload, 0, ack, expectations, True, identity,
                                  tuple(rows), tuple(resources), body, inner)


def _structural_result(support):
    """Synthetic typed input for the real validator; no SQL/fixture observation.

    Reusing approved public graph identities here proves only parser/refusal
    mechanics. It never reconstructs or replaces any accepted private result.
    """
    source = _public_data(support, "native-source.json")
    profile = _public_data(support, "cached-local-profile.json")
    index = _public_data(support, "authority-index.json")
    authority = {role: {"prior_relative_reference": row["original"]["relative_reference"],
                        "bytes": row["bytes"], "sha256": row["sha256"]}
                 for role, row in index["records"].items()}
    modules = {name: source["product_graph"][path] for name, path in {
        "packages.spine.criteria.people": "packages/spine/criteria/people.py",
        "packages.spine.notify.compose": "packages/spine/notify/compose.py",
        "packages.spine.notify.token": "packages/spine/notify/token.py",
        "packages.spine.activation.authority": "packages/spine/activation/authority.py"}.items()}
    site = {path: [size, digest] for path, size, digest in profile["installed_site_identity"]}
    modules.update({name: site[path] for name, path in {
        "psycopg": "psycopg/__init__.py", "pydantic": "pydantic/__init__.py",
        "pydantic_core": "pydantic_core/__init__.py"}.items()})
    expectations = {"controller": {
        "operate": "ee580235c99a3388e00dce857731b833f1b3abdb72348f339527bbd40863d210",
        "case_caller": "efa83184549f6e9770355c73274093251e0cebae710551c875b0050432d71a53"},
        "inputs": source["inputs"], "authority_inputs": authority,
        "acquisition": {"model_only": True}, "subject": MODEL_COMMIT, "tree": MODEL_TREE,
        "product_graph": source["product_graph"], "creator": "act1_store_creator",
        "database": "act1_store_20261004", "image": profile["image"], "loaded_modules": modules}
    ledger = {Path(path).name[:4]: pin[1] for path, pin in source["product_graph"].items()
              if path.startswith("db/migrations/")}
    incumbent = {version: digest for version, digest in ledger.items() if version != "0129"}
    payload = {"scope": "installed-store-56", "overall": "all_56_pass", "unrun": [],
               "authority_inputs": copy.deepcopy(authority), "acquisition": {"model_only": True},
               "inputs": copy.deepcopy(source["inputs"]), "controller": copy.deepcopy(expectations["controller"]),
               "materialized": {"basis": MODEL_COMMIT, "incumbent": copy.deepcopy(source["product_graph"])},
               "source_after": {"subject": MODEL_COMMIT, "tree": MODEL_TREE, "clean": True}, "cases": []}
    resources = []
    primary_tenant = "00000000-0000-4000-8000-000000000001"
    foreign_tenant = "00000000-0000-4000-8000-000000000002"
    for ordinal, selector in enumerate(ORIGINAL_SELECTORS, 1):
        nonce, cid = f"{ordinal:064x}", f"{1000 + ordinal:064x}"
        resources.append({"ordinal": ordinal, "cid": cid, "nonce": nonce, "image": profile["image"]})
        foreign = selector in ("test_cross_tenant_tables_and_function_refuse",
                               "test_stored_foreign_and_self_bundle_predecessors_refuse")
        roles = (expectations["creator"], "spine_app", "spine_activation_registrar", "spine_app",
                 "spine_app" if foreign else expectations["creator"])
        sessions = [{"label": label, "identity": [expectations["database"], role, role,
                     foreign_tenant if foreign and label == "observer" else primary_tenant, i],
                     "transaction_status": 0, "flags": [False] * 5}
                    for i, (label, role) in enumerate(zip(("owner", "app", "registrar", "writer", "observer"), roles), 1)]
        child = {"ordinal": ordinal, "selector": selector, "nonce": nonce, "disposition": "pass",
                 "cleanup_errors": [], "sources": {"database": expectations["database"],
                 "creator": expectations["creator"], "typed_class": "act1_store_owned_factory.PreparedSources",
                 "operation_clock_utc": "2026-10-08T00:00:00+00:00", "expiry_utc": "2026-10-09T00:00:00+00:00",
                 "primary_tenant": primary_tenant, "foreign_tenant": foreign_tenant,
                 "notice": "00000000-0000-4000-8000-000000000003", "approval": "00000000-0000-4000-8000-000000000004"},
                 "unittest": {"testsRun": 1, "successful": True, "apparatus": False,
                              **{key: [] for key in ("errors", "failures", "skips", "expectedFailures",
                                                    "unexpectedSuccesses", "exceptions_and_subtests")}},
                 "supplemental_apply": {"registered_migration": True, "complete": True,
                    "creator": expectations["creator"], "database": expectations["database"],
                    "transaction_status": 0, "input_sha256": ledger["0129"], "status_messages": ["BEGIN", "COMMIT"]},
                 "catalog_after_apply": {"ledger": [[version, digest] for version, digest in ledger.items()]}, "sessions": sessions}
        for stage in ("loaded_before", "loaded_seated", "loaded_after"):
            child[stage] = {name: {"bytes": pin[0], "sha256": pin[1]} for name, pin in modules.items()}
        payload["cases"].append({"ordinal": ordinal, "selector": selector, "nonce": nonce,
            "effective_disposition": "pass", "disposition": "pass", "cleanup_errors": [],
            "incumbent_ledger": copy.deepcopy(incumbent), "child_returncode": 0, "child_result": child,
            "retirement": {"ownership": "proved", "retired": True, "stopped": True, "removed": True,
                "errors": [], "nologin_restored_for_all_existing_roles": True, "absent_runtime_roles": [],
                "nologin_actual": ["spine_activation_registrar|f", "spine_app|f"], "cid": cid},
            "captures": [{"name": "raw-1.stderr", "bytes": 0, "sha256": _model_pin(b"")[1]},
                         {"name": "raw-1.stdout", "bytes": len(b"example-native-output"),
                          "sha256": _model_pin(b"example-native-output")[1]}],
            "commands": [{"sequence": 1, "returncode": 0, "reaped": True,
                          "stdout_sha256": _model_pin(b"example-native-output")[1],
                          "stderr_sha256": _model_pin(b"")[1]}]})
    return _model_envelope(support, payload, expectations, resources)


def _reseal_model(support, result, mutate):
    payload, expected, receipts = copy.deepcopy(result.payload), copy.deepcopy(result.expectations), copy.deepcopy(result.resource_receipts)
    mutate(payload, expected, receipts)
    return _model_envelope(support, payload, expected, receipts)


class _UnexpectedProfileRead(AssertionError):
    pass


def _origin_model(support, changes=None):
    repository = Path(support.__file__).resolve().parents[3]
    producer_bytes = (repository / "evals/run_evals.py").read_bytes()
    producer = {"path": "evals/run_evals.py", "bytes": len(producer_bytes),
                "sha256": hashlib.sha256(producer_bytes).hexdigest()}
    clock = {"implementation": "example-monotonic", "monotonic": True,
             "adjustable": False, "resolution": 1e-9}
    origin = {"schema_version": 1, "producer": producer, "command_start_monotonic": 900.0,
              "command_finish_monotonic": 2700.0, "operation_finish_monotonic": 2550.0,
              "command": ["python3", "evals/statespec_shards.py"], "original_pid": 100,
              "invocation_nonce": "1" * 64, "source_subject": MODEL_COMMIT, "source_tree": MODEL_TREE,
              "parent_chain": [100, 301, 302], "clock_id": clock}
    if changes:
        origin.update(changes)
    body = json.dumps(origin).encode()
    invocation = {key: copy.deepcopy(origin[key]) for key in ("original_pid", "invocation_nonce",
                  "parent_chain", "clock_id", "command_start_monotonic", "command_finish_monotonic")}
    normal = {"profile_id": "local-cpython3143-macosarm64", "deadline_record": "/example-model/deadline.json",
              "deadline_identity": list(_model_pin(body)), "source_admission_record": "/example-model/source.json",
              "source_admission_identity": [1, "0" * 64], "invocation": invocation}
    producers = json.dumps({"schema_version": 1, "state": "INDEPENDENTLY_QUALIFIED_ORIGIN_HANDOFF",
                            "producers": [producer]}).encode()
    def public_read(path):
        if path.name == "deadline-producers.json": return producers
        if path.name == "run_evals.py": return producer_bytes
        raise _UnexpectedProfileRead("origin crossed its source-binding boundary")
    return repository, normal, body, public_read


@contextmanager
def _origin_context(support, body, reader, now=1000.0):
    # Explicit cooperative model; no actual producer/PID/clock is admitted.
    with ExitStack() as stack:
        stack.enter_context(mock.patch.object(support, "_private_regular", return_value=body))
        stack.enter_context(mock.patch.object(Path, "read_bytes", autospec=True, side_effect=reader))
        stack.enter_context(mock.patch("time.monotonic", return_value=now))
        stack.enter_context(mock.patch("time.get_clock_info", return_value=SimpleNamespace(
            implementation="example-monotonic", monotonic=True, adjustable=False, resolution=1e-9)))
        stack.enter_context(mock.patch("os.getppid", return_value=301))
        stack.enter_context(mock.patch("os.getpid", return_value=302))
        yield


def _source_model(support):
    repository = Path(support.__file__).resolve().parents[3]
    package = "exchange/session-prepared-2026-09-25/source/act1-store-integration-2026-10-06/"
    required = {package + item for item in ("native/operate.py", "native/case_caller.py",
                "contrasts/operate.py", "contrasts/case_caller.py")}
    required |= {"packages/spine/tests/notification_activation_store_support.py",
                 "packages/spine/tests/test_notification_activation_store.py"}
    required |= {str(path.relative_to(repository)) for path in support.DATA.rglob("*.json")}
    # Synthetic whole-source observations exercise integrity checks only.
    # They are not an external admitted receipt or actual parent runtime.
    bodies = {relative: ("example-source:" + relative).encode() for relative in required}
    parent_bytes = b"example-parent-python"
    profile = {"implementation": "CPython", "version": [3, 14, 3], "platform": "linux",
               "machine": "example-architecture", "executable": list(_model_pin(parent_bytes))}
    admission = {"schema_version": 1, "source_subject": MODEL_COMMIT, "source_tree": MODEL_TREE,
                 "files": {relative: list(_model_pin(body)) for relative, body in bodies.items()},
                 "parent_profile": profile}
    return repository, bodies, parent_bytes, admission


@contextmanager
def _source_context(support, repository, bodies, parent_bytes, admission):
    # Native binary/cache reads are neither performed nor simulated as approval.
    import sysconfig
    body = json.dumps(admission).encode()
    binding = {"subject": MODEL_COMMIT, "tree": MODEL_TREE, "normal": {
        "source_admission_record": "/example-model/source.json",
        "source_admission_identity": list(_model_pin(body))}}
    def read(path):
        if str(path) == "/example-model/python": return parent_bytes
        return bodies[str(path.relative_to(repository))]
    with ExitStack() as stack:
        stack.enter_context(mock.patch.object(support, "_private_regular", return_value=body))
        stack.enter_context(mock.patch.object(Path, "read_bytes", autospec=True, side_effect=read))
        stack.enter_context(mock.patch("sys.executable", "/example-model/python"))
        stack.enter_context(mock.patch("sys.platform", "linux"))
        stack.enter_context(mock.patch("sys.version_info", (3, 14, 3)))
        stack.enter_context(mock.patch("platform.python_implementation", return_value="CPython"))
        stack.enter_context(mock.patch("platform.machine", return_value="example-architecture"))
        yield binding


class _StreamProbe:
    def __init__(self, role, events, *, flush_error=None, close_error=None):
        self.role, self.events = role, events
        self.flush_error, self.close_error = flush_error, close_error
    def flush(self):
        self.events.append((self.role, "flush"))
        if self.flush_error is not None: raise self.flush_error
    def fileno(self): return 501 if self.role == "stdout" else 502
    def close(self):
        self.events.append((self.role, "close"))
        if self.close_error is not None: raise self.close_error


class _CaptureStream(io.StringIO):
    def __init__(self, state):
        super().__init__(); self.state = state
    def fileno(self): return 17  # Explicit model descriptor; no OS operation.
    def close(self):
        self.state["text"] = self.getvalue(); self.state["closed"] = True
        super().close()
        if self.state.get("close_error") is not None: raise self.state["close_error"]


class _CapturePath:
    def __init__(self, state): self.state = state
    def __truediv__(self, name):
        if name != "preflight-or-dispatch.private.json": raise AssertionError("unexpected model capture")
        return self
    def open(self, mode):
        if mode != "x": raise AssertionError("model capture must be exclusive")
        self.state["opens"] = self.state.get("opens", 0) + 1
        return _CaptureStream(self.state)


class _ReprFault(OSError):
    def __init__(self, message, diagnostic):
        super().__init__(message); self.diagnostic = diagnostic
    def __repr__(self): raise self.diagnostic


class _NoteFault(RuntimeError):
    def __init__(self, message, diagnostic):
        super().__init__(message); self.diagnostic = diagnostic
    def add_note(self, note): raise self.diagnostic


class NotificationActivationStoreSupport(unittest.TestCase):
    def test_approved_inventory_is_original_positive_first56(self):
        self.assertEqual(_support().approved_selectors(), ORIGINAL_SELECTORS)

    def test_dropped_duplicate_reordered_inventory_refuses(self):
        support = _support()
        changed = (ORIGINAL_SELECTORS[:-1],
                   ORIGINAL_SELECTORS[:-1] + ORIGINAL_SELECTORS[:1],
                   (ORIGINAL_SELECTORS[1], ORIGINAL_SELECTORS[0]) + ORIGINAL_SELECTORS[2:])
        for inventory in changed:
            with self.subTest(inventory_change=changed.index(inventory)):
                with self.assertRaises(support.StoreNormalFailure) as caught:
                    support.validate_native56_inventory(inventory)
                self.assertEqual(caught.exception.code, "SOURCE")

    def test_wrong_inventory_types_refuse(self):
        support = _support()
        for inventory in (None, set(ORIGINAL_SELECTORS), iter(ORIGINAL_SELECTORS)):
            with self.subTest(kind=type(inventory).__name__):
                with self.assertRaises(support.StoreNormalFailure):
                    support.validate_native56_inventory(inventory)

    def test_changed_disk_vector_cannot_approve_itself(self):
        support = _support()
        # A temporary fictional data file is not a native fixture or accepted source.
        changed = list(ORIGINAL_SELECTORS)
        changed[0], changed[1] = changed[1], changed[0]
        with tempfile.TemporaryDirectory(prefix="example-store-catalogue-") as directory:
            path = Path(directory)
            (path / "native-source.json").write_text(json.dumps({"selectors": changed}), encoding="utf-8")
            with mock.patch.object(support, "DATA", path):
                with self.assertRaises(support.StoreNormalFailure) as caught:
                    support.validate_native56_inventory(changed)
                self.assertEqual(caught.exception.code, "SOURCE")

    def test_support_has_no_module_owned_import_io(self):
        support = _support()
        tree = ast.parse(Path(support.__file__).read_bytes())
        effect_names = {"resolve", "read_bytes", "read_text", "write_bytes", "write_text",
                        "open", "mkdir", "run", "Popen", "connect",
                        "system", "fork", "posix_spawn", "posix_spawnp", "execv", "execvp"}
        for statement in tree.body:
            if isinstance(statement, (ast.Import, ast.ImportFrom, ast.FunctionDef,
                                      ast.AsyncFunctionDef, ast.ClassDef)):
                continue
            for node in ast.walk(statement):
                if isinstance(node, ast.Call):
                    name = (node.func.attr if isinstance(node.func, ast.Attribute)
                            else node.func.id if isinstance(node.func, ast.Name) else "")
                    self.assertNotIn(name, effect_names, "module-owned import effect")

    def test_public_projection_is_fixed_and_coordinate_free(self):
        support = _support()
        for requested in sorted(PUBLIC_CODES) + ["example-private-error"]:
            expected = requested if requested in PUBLIC_CODES else "APPARATUS"
            with self.subTest(code=expected):
                self.assertEqual(support.project_public_failure(requested), {
                    "schema_version": 1, "status": "refused", "code": expected,
                    "collected_cases": 1, "required_internal_cases": 56})
                self.assertEqual(str(support.StoreNormalFailure(requested)),
                                 "notification activation store: " + expected)

    # The normal entry's witnesses (ruling 239). The entry checks a by-hand
    # authority record instead of launching the 56; each witness copies the
    # accepted record and every input it pins into a temporary root, changes
    # one thing, and requires the entry to name exactly that thing.
    def _drift_root(self, normal):
        held = tempfile.TemporaryDirectory(prefix="native56-drift-")
        self.addCleanup(held.cleanup)
        root = Path(held.name)
        body = (normal.ROOT / normal.RECORD).read_bytes()
        bound = json.loads(body.split(b"```json\n", 1)[1].split(b"\n```", 1)[0])
        for name in (normal.RECORD, *bound["pins"]):
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            (root / name).write_bytes((normal.ROOT / name).read_bytes())
        return root, body, bound

    def test_one_normal_case_checks_the_record_and_launches_nothing(self):
        # A deny-list of five launchers plus an allow-list of the entry's imports,
        # call targets, names and attribute chains (doors 4995's A3, 5016's A1 and
        # 5020's A1). When this test runs before anything imports the entry, an
        # unlisted import, call or name is refused before it runs; in a whole-module
        # run three sibling tests import the entry first, and in the gate the shard
        # imports it first, so there the red comes after the run.
        source = (Path(__file__).resolve().parent / "test_notification_activation_store.py").read_text()
        imports, calls, names = _entry_vocabulary(source)
        self.assertEqual(sorted(imports - ENTRY_IMPORTS), [], "an import outside the entry's allow-list")
        self.assertEqual(sorted(calls - ENTRY_CALLS), [], "a call target outside the entry's allow-list")
        self.assertEqual(sorted(names - ENTRY_NAMES), [], "a name or attribute chain outside the entry's allow-list")
        normal = _normal()
        suite = unittest.TestLoader().loadTestsFromTestCase(normal.NotificationActivationStoreNormal)
        self.assertEqual(suite.countTestCases(), 1)
        launchers = ("subprocess.Popen", "os.system", "os.posix_spawn", "os.posix_spawnp", "os.fork")
        with ExitStack() as stack:
            launches = [stack.enter_context(mock.patch(name)) for name in launchers]
            check = stack.enter_context(mock.patch.object(normal, "native56_drift", wraps=normal.native56_drift))
            result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
        self.assertEqual([name for name, launch in zip(launchers, launches) if launch.called], [],
                         "a launcher on the deny-list was called")
        self.assertTrue(result.wasSuccessful(), "the accepted native56 record does not bind this tree: "
                        + "".join(text for _test, text in result.errors + result.failures))
        check.assert_called_once_with()

    def test_a_drifted_or_missing_pinned_input_is_refused_by_name(self):
        normal = _normal()
        root, _body, bound = self._drift_root(normal)
        self.assertEqual(normal.native56_drift(root), [])
        self.assertTrue(set(normal.NAMED) <= set(bound["pins"]))
        for name in bound["pins"]:
            with self.subTest(drifted=name):
                original = (root / name).read_bytes()
                (root / name).write_bytes(original + b"\n")
                self.assertEqual(normal.native56_drift(root), [name])
                (root / name).unlink()
                self.assertEqual(normal.native56_drift(root), [name])
                (root / name).write_bytes(original)
        self.assertEqual(normal.native56_drift(root), [])

    def test_a_changed_or_missing_record_is_refused(self):
        normal = _normal()
        root, body, _bound = self._drift_root(normal)
        (root / normal.RECORD).write_bytes(body.replace(b'"pass"', b'"semantic_failure"', 1))
        self.assertEqual(normal.native56_drift(root), [normal.RECORD])
        (root / normal.RECORD).unlink()
        self.assertEqual(normal.native56_drift(root), [normal.RECORD])

    def test_a_repinned_record_still_needs_56_passes_and_the_three_named_inputs(self):
        normal = _normal()
        root, body, bound = self._drift_root(normal)
        head, tail = body.split(b"```json\n", 1)[0], body.split(b"\n```", 1)[1]

        def rebound(change):
            value = copy.deepcopy(bound)
            change(value)
            text = head + b"```json\n" + json.dumps(value, indent=2, sort_keys=True).encode() + b"\n```" + tail
            (root / normal.RECORD).write_bytes(text)
            return normal.native56_drift(root, record_pin=list(_model_pin(text)))

        first = next(iter(bound["verdicts"]))
        self.assertEqual(rebound(lambda value: None), [])
        for label, change in (("one failing verdict", lambda v: v["verdicts"].__setitem__(first, "semantic_failure")),
                              ("55 verdicts", lambda v: v["verdicts"].pop(first)),
                              ("overall not all_56_pass", lambda v: v.__setitem__("overall", "apparatus_error"))):
            with self.subTest(record=label):
                self.assertEqual(rebound(change), ["verdicts"])
        for name in normal.NAMED:
            with self.subTest(unpinned=name):
                self.assertEqual(rebound(lambda v: v["pins"].pop(name)), [name])

    def test_invalid_result_type_is_apparatus_refusal(self):
        support = _support()
        for result in (None, {}):
            with self.subTest(kind=type(result).__name__):
                with self.assertRaises(support.StoreNormalFailure) as caught:
                    support.validate_native56_result(result)
                self.assertEqual(caught.exception.code, "APPARATUS")

    def test_missing_ack_or_outer_capture_cannot_pass(self):
        support = _support()
        for ack, complete in (({}, True), (_ack(), False)):
            with self.subTest(ack_present=bool(ack), capture_complete=complete):
                envelope = _empty_result(support, ack=ack, capture_complete=complete)
                with self.assertRaises(support.StoreNormalFailure) as caught:
                    support.validate_native56_result(envelope)
                self.assertEqual(caught.exception.code, "PERSISTENCE")

    def test_nonzero_original_controller_cannot_pass(self):
        support = _support()
        envelope = _empty_result(support, returncode=2)
        with self.assertRaises(support.StoreNormalFailure) as caught:
            support.validate_native56_result(envelope)
        self.assertEqual(caught.exception.code, "DISPATCH")

    def test_deadline_accounts_for_existing_elapsed_time_and_uncertainty(self):
        support = _support()
        args = {"observed_monotonic": 10000.0, "elapsed_lower_bound": 600.0,
                "lookup_latency": 2.0, "rounding_uncertainty": 1.0,
                "launch_uncertainty": 1.0, "reserve": 150.0}
        finish, operation = support.conservative_deadline(**args)
        self.assertEqual(finish, 11196.0)
        self.assertEqual(operation, 11046.0)
        for key in ("elapsed_lower_bound", "lookup_latency", "rounding_uncertainty", "launch_uncertainty"):
            with self.subTest(uncertainty=key):
                changed = dict(args, **{key: args[key] + 10.0})
                shortened = support.conservative_deadline(**changed)
                self.assertEqual(shortened, (finish - 10.0, operation - 10.0))

    def test_unqualified_or_exhausted_deadline_refuses(self):
        support = _support()
        base = {"observed_monotonic": 10000.0, "elapsed_lower_bound": 600.0,
                "lookup_latency": 2.0, "rounding_uncertainty": 1.0,
                "launch_uncertainty": 1.0, "reserve": 150.0}
        changes = ({"observed_monotonic": True}, {"elapsed_lower_bound": math.nan},
                   {"lookup_latency": math.inf}, {"rounding_uncertainty": -1.0},
                   {"launch_uncertainty": 0.0}, {"reserve": 149.0},
                   {"elapsed_lower_bound": 1700.0})
        for ordinal, change in enumerate(changes, 1):
            with self.subTest(malformed_deadline=ordinal):
                with self.assertRaises(support.StoreNormalFailure) as caught:
                    support.conservative_deadline(**dict(base, **change))
                self.assertEqual(caught.exception.code, "DEADLINE")


    def test_schema2_structural_success_is_not_live_native_credit(self):
        support = _support()
        result = _structural_result(support)
        self.assertEqual(support.validate_native56_result(result), {
            "schema_version": 1, "status": "passed", "collected_cases": 1, "internal_cases": 56})

    def test_exact_postcapture_dropped_row_refuses_original_receipt(self):
        support = _support()
        original = _structural_result(support)
        payload = copy.deepcopy(original.payload); payload["cases"] = payload["cases"][:-1]
        altered = replace(original, payload=payload)
        with self.assertRaises(support.StoreNormalFailure) as caught:
            support.validate_native56_result(altered)
        self.assertEqual(caught.exception.code, "PERSISTENCE")
        self.assertEqual(original.payload, json.loads(original.result_bytes))
        self.assertEqual(altered.result_bytes, original.result_bytes)
        self.assertEqual(altered.completion_ack, original.completion_ack)

    def test_schema2_resealed_missing_duplicate_reordered_cases_refuse(self):
        support = _support(); original = _structural_result(support)
        def dropped(p, e, r): p["cases"].pop()
        def duplicated(p, e, r): p["cases"][-1] = copy.deepcopy(p["cases"][0])
        def reordered(p, e, r): p["cases"][0], p["cases"][1] = p["cases"][1], p["cases"][0]
        for change in (dropped, duplicated, reordered):
            with self.subTest(corruption=change.__name__):
                with self.assertRaises(support.StoreNormalFailure) as caught:
                    support.validate_native56_result(_reseal_model(support, original, change))
                self.assertEqual(caught.exception.code, "SEMANTIC")

    def test_schema2_ack_and_complete_capture_receipts_refuse(self):
        support = _support(); original = _structural_result(support)
        changes = []
        for field, value in (("private_complete", False), ("custody_clear", False),
                             ("result_identity", [1, "0" * 64])):
            ack = copy.deepcopy(original.completion_ack); ack[field] = value
            changes.append(replace(original, completion_ack=ack))
        for field in ("closed", "fsynced"):
            captures = copy.deepcopy(original.outer_captures); captures[0][field] = False
            changes.append(replace(original, outer_captures=captures))
        changes.append(replace(original, result_bytes=original.result_bytes + b" "))
        for ordinal, changed in enumerate(changes, 1):
            with self.subTest(receipt_corruption=ordinal):
                with self.assertRaises(support.StoreNormalFailure) as caught:
                    support.validate_native56_result(changed)
                self.assertEqual(caught.exception.code, "PERSISTENCE")

    def test_original_nonce_cid_image_retirement_receipts_refuse(self):
        support = _support(); original = _structural_result(support)
        def nonce(p, e, r): r[0]["nonce"] = "f" * 64
        def cid(p, e, r): r[0]["cid"] = "f" * 64
        def image(p, e, r): r[0]["image"] = "sha256:" + "f" * 64
        def not_retired(p, e, r): p["cases"][0]["retirement"]["retired"] = False
        def not_restored(p, e, r): p["cases"][0]["retirement"]["nologin_restored_for_all_existing_roles"] = False
        def live_command(p, e, r): p["cases"][0]["commands"][0]["reaped"] = False
        for change in (nonce, cid, image, not_retired, not_restored, live_command):
            with self.subTest(retirement_corruption=change.__name__):
                with self.assertRaises(support.StoreNormalFailure) as caught:
                    support.validate_native56_result(_reseal_model(support, original, change))
                self.assertEqual(caught.exception.code, "RETIREMENT")

    def test_installed_creator_idle_and_128_129_ledgers_refuse(self):
        support = _support(); original = _structural_result(support)
        def creator(p, e, r): p["cases"][0]["child_result"]["supplemental_apply"]["creator"] = "example_wrong_creator"
        def not_idle(p, e, r): p["cases"][0]["child_result"]["supplemental_apply"]["transaction_status"] = 1
        def uncommitted(p, e, r): p["cases"][0]["child_result"]["supplemental_apply"]["status_messages"][-1] = "ROLLBACK"
        def base128(p, e, r): p["cases"][0]["incumbent_ledger"].pop("0001")
        def final129(p, e, r): p["cases"][0]["child_result"]["catalog_after_apply"]["ledger"].pop()
        for change, code in ((creator, "APPARATUS"), (not_idle, "APPARATUS"),
                             (uncommitted, "APPARATUS"), (base128, "APPARATUS"), (final129, "SOURCE")):
            with self.subTest(install_corruption=change.__name__):
                with self.assertRaises(support.StoreNormalFailure) as caught:
                    support.validate_native56_result(_reseal_model(support, original, change))
                self.assertEqual(caught.exception.code, code)

    def test_no_setup_error_skip_or_unexpected_outcome_earns_pass(self):
        support = _support(); original = _structural_result(support)
        for field in ("errors", "failures", "skips", "expectedFailures", "unexpectedSuccesses", "exceptions_and_subtests"):
            def mutate(p, e, r): p["cases"][0]["child_result"]["unittest"][field] = ["example-native-nonpass"]
            with self.subTest(original_outcome=field):
                with self.assertRaises(support.StoreNormalFailure) as caught:
                    support.validate_native56_result(_reseal_model(support, original, mutate))
                self.assertEqual(caught.exception.code, "SEMANTIC")

    def test_loaded_modules_before_seating_and_after_refuse_drift(self):
        support = _support(); original = _structural_result(support)
        for stage in ("loaded_before", "loaded_seated", "loaded_after"):
            def mutate(p, e, r): p["cases"][0]["child_result"][stage]["packages.spine.criteria.people"]["sha256"] = "f" * 64
            with self.subTest(module_stage=stage):
                with self.assertRaises(support.StoreNormalFailure) as caught:
                    support.validate_native56_result(_reseal_model(support, original, mutate))
                self.assertEqual(caught.exception.code, "RUNTIME")

    def test_genuine_constructor_evidence_cannot_be_omitted(self):
        support = _support(); original = _structural_result(support)
        for field in ("database", "creator", "typed_class", "operation_clock_utc", "expiry_utc", "notice", "approval"):
            def mutate(p, e, r): del p["cases"][0]["child_result"]["sources"][field]
            with self.subTest(constructor_omission=field):
                with self.assertRaises(support.StoreNormalFailure) as caught:
                    support.validate_native56_result(_reseal_model(support, original, mutate))
                self.assertEqual(caught.exception.code, "APPARATUS")
        for field in ("database", "creator"):
            def mutate(p, e, r): p["cases"][0]["child_result"]["sources"][field] = "example_wrong_source"
            with self.subTest(constructor_mismatch=field):
                with self.assertRaises(support.StoreNormalFailure) as caught:
                    support.validate_native56_result(_reseal_model(support, original, mutate))
                self.assertEqual(caught.exception.code, "APPARATUS")

    def test_nested_missing_apply_fields_are_fixed_apparatus_refusals(self):
        support = _support(); original = _structural_result(support)
        def absent_test(p, e, r): del p["cases"][0]["child_result"]["unittest"]
        def empty_status(p, e, r): p["cases"][0]["child_result"]["supplemental_apply"]["status_messages"] = []
        for change in (absent_test, empty_status):
            with self.subTest(malformed=change.__name__):
                with self.assertRaises(support.StoreNormalFailure) as caught:
                    support.validate_native56_result(_reseal_model(support, original, change))
                self.assertEqual(caught.exception.code, "APPARATUS")

    def test_unqualified_deadline_stops_before_native_dispatch(self):
        support = _support(); repository = Path(support.__file__).resolve().parents[3]
        normal = {"profile_id": "local-cpython3143-macosarm64", "deadline_record": "/example-model/unused.json",
                  "deadline_identity": [1, "0" * 64], "source_admission_record": "/example-model/unused-source.json",
                  "source_admission_identity": [1, "0" * 64], "invocation": {}}
        binding = {"schema_version": 2, "repository": str(repository), "subject": MODEL_COMMIT, "tree": MODEL_TREE,
                   "acquisition": "/example-model/cache", "attempt": "/example-model/attempt",
                   "native_paths": {}, "port": 54321, "run_prefix": "example-store", "authority_paths": {}, "normal": normal}
        producer = json.dumps({"schema_version": 1, "state": "UNQUALIFIED_ORIGIN_HANDOFF", "producers": []}).encode()
        with mock.patch.dict("os.environ", {"SPINE_STORE_NORMAL_BINDING": "/example-model/binding.json"}):
            with mock.patch.object(support, "_private_regular", return_value=json.dumps(binding).encode()):
                with mock.patch.object(Path, "read_bytes", autospec=True, return_value=producer):
                    with mock.patch("subprocess.Popen") as dispatch:
                        with self.assertRaises(support.StoreNormalFailure) as caught:
                            support._execute_normal_native56(Path("/example-model/capture"))
        self.assertEqual(caught.exception.code, "DEADLINE"); dispatch.assert_not_called()

    def test_future_origin_start_cannot_grant_a_fresh_deadline(self):
        support = _support()
        repository, normal, body, reader = _origin_model(support, {"command_start_monotonic": 1100.0,
            "command_finish_monotonic": 2900.0, "operation_finish_monotonic": 2750.0})
        with _origin_context(support, body, reader):
            with self.assertRaises(support.StoreNormalFailure) as caught:
                support.qualified_normal_deadline(normal, repository,
                    binding={"subject": MODEL_COMMIT, "tree": MODEL_TREE})
        self.assertEqual(caught.exception.code, "DEADLINE")

    def test_origin_source_subject_and_tree_must_match_normal_binding(self):
        support = _support()
        for field, changed in (("source_subject", "b" * 40), ("source_tree", "c" * 40), ("source_subject", None)):
            repository, normal, origin, reader = _origin_model(support, {field: changed})
            binding = {"schema_version": 2, "repository": str(repository), "subject": MODEL_COMMIT, "tree": MODEL_TREE,
                "acquisition": "/example-model/cache", "attempt": "/example-model/attempt", "native_paths": {},
                "port": 54321, "run_prefix": "example-store", "authority_paths": {}, "normal": normal}
            def private_read(path):
                return json.dumps(binding).encode() if path.name == "binding.json" else origin
            with self.subTest(origin_field=field, absent=changed is None):
                with mock.patch.dict("os.environ", {"SPINE_STORE_NORMAL_BINDING": "/example-model/binding.json"}):
                    with _origin_context(support, origin, reader):
                        with mock.patch.object(support, "_private_regular", side_effect=private_read):
                            with mock.patch("subprocess.Popen") as dispatch:
                                with self.assertRaises(support.StoreNormalFailure) as caught:
                                    support._execute_normal_native56(Path("/example-model/capture"))
            self.assertEqual(caught.exception.code, "DEADLINE"); dispatch.assert_not_called()

    def test_original_exception_is_saved_by_actual_public_boundary(self):
        support = _support(); primary = RuntimeError("example-first-dispatch-error"); state = {}
        with mock.patch.object(support, "Path", return_value=_CapturePath(state)):
            with mock.patch("tempfile.mkdtemp", return_value="/example-model/capture"):
                with mock.patch("os.umask"), mock.patch("os.fsync"):
                    with mock.patch.object(support, "_execute_normal_native56", side_effect=primary):
                        with self.assertRaises(support.StoreNormalFailure) as caught:
                            support.run_installed56()
        self.assertEqual(caught.exception.code, "APPARATUS")
        self.assertIs(caught.exception.private_failure, primary)
        self.assertEqual(json.loads(state["text"])["message"], "example-first-dispatch-error")
        self.assertEqual(state["opens"], 1); self.assertTrue(state["closed"])

    def test_private_close_failure_preserves_original_exception(self):
        support = _support(); primary = RuntimeError("example-first-error")
        secondary = OSError("example-private-close-error"); state = {"close_error": secondary}
        with mock.patch.object(support, "Path", return_value=_CapturePath(state)):
            with mock.patch("tempfile.mkdtemp", return_value="/example-model/capture"):
                with mock.patch("os.umask"), mock.patch("os.fsync"):
                    with mock.patch.object(support, "_execute_normal_native56", side_effect=primary):
                        with self.assertRaises(support.StoreNormalFailure) as caught:
                            support.run_installed56()
        self.assertEqual(caught.exception.code, "PERSISTENCE")
        self.assertIs(caught.exception.private_failure, primary)
        self.assertTrue(any("example-private-close-error" in note for note in primary.__notes__))
        self.assertEqual(state["opens"], 1); self.assertTrue(state["closed"])


    def test_inner_stream_observations_cannot_be_missing_or_changed(self):
        support = _support(); original = _structural_result(support)
        corruptions = [replace(original, inner_captures=()),
                       replace(original, inner_captures=original.inner_captures[:-1])]
        for field, value in (("bytes", 1), ("sha256", "f" * 64)):
            rows = copy.deepcopy(original.inner_captures); rows[0]["files"][0][field] = value
            corruptions.append(replace(original, inner_captures=rows))
        rows = copy.deepcopy(original.inner_captures); rows[0]["files"].pop()
        corruptions.append(replace(original, inner_captures=rows))
        for ordinal, changed in enumerate(corruptions, 1):
            with self.subTest(inner_capture_corruption=ordinal):
                with self.assertRaises(support.StoreNormalFailure) as caught:
                    support.validate_native56_result(changed)
                self.assertEqual(caught.exception.code, "PERSISTENCE")

    def test_inner_command_capture_digest_and_inventory_must_join(self):
        support = _support(); original = _structural_result(support)
        def digest(p, e, r): p["cases"][0]["commands"][0]["stdout_sha256"] = "f" * 64
        def duplicate(p, e, r): p["cases"][0]["captures"][1] = copy.deepcopy(p["cases"][0]["captures"][0])
        def sequence(p, e, r): p["cases"][0]["commands"][0]["sequence"] = 2
        for change in (digest, duplicate, sequence):
            with self.subTest(inner_join=change.__name__):
                with self.assertRaises(support.StoreNormalFailure) as caught:
                    support.validate_native56_result(_reseal_model(support, original, change))
                self.assertEqual(caught.exception.code, "PERSISTENCE")

    def test_cooperative_origin_keeps_original_finish_after_delayed_start(self):
        support = _support(); repository, normal, body, reader = _origin_model(support)
        for now in (1000.0, 2000.0):
            with self.subTest(delayed_start=now):
                with _origin_context(support, body, reader, now):
                    self.assertEqual(support.qualified_normal_deadline(normal, repository,
                        binding={"subject": MODEL_COMMIT, "tree": MODEL_TREE}), (2700.0, 2550.0))

    def test_source_receipt_refuses_changed_controller_before_dispatch(self):
        support = _support(); repository, bodies, parent_bytes, admission = _source_model(support)
        relative = "exchange/session-prepared-2026-09-25/source/act1-store-integration-2026-10-06/native/operate.py"
        bodies[relative] += b" changed"
        with _source_context(support, repository, bodies, parent_bytes, admission) as binding:
            with mock.patch("subprocess.Popen") as dispatch:
                with self.assertRaises(support.StoreNormalFailure) as caught:
                    support.verify_normal_source(binding, repository)
        self.assertEqual(caught.exception.code, "SOURCE"); dispatch.assert_not_called()

    def test_source_receipt_refuses_wrong_actual_normal_parent(self):
        support = _support(); repository, bodies, parent_bytes, admission = _source_model(support)
        admission["parent_profile"]["version"] = [3, 12, 0]
        with _source_context(support, repository, bodies, parent_bytes, admission) as binding:
            with self.assertRaises(support.StoreNormalFailure) as caught:
                support.verify_normal_source(binding, repository)
        self.assertEqual(caught.exception.code, "RUNTIME")

    def test_source_receipt_exact_body_and_source_tree_are_required(self):
        support = _support(); repository, bodies, parent_bytes, admission = _source_model(support)
        for corruption in ("receipt_identity", "subject", "tree"):
            changed = copy.deepcopy(admission)
            if corruption in ("subject", "tree"):
                changed["source_" + corruption] = "f" * 40
            with self.subTest(admission_corruption=corruption):
                with _source_context(support, repository, bodies, parent_bytes, changed) as binding:
                    if corruption == "receipt_identity": binding["normal"]["source_admission_identity"][1] = "f" * 64
                    with self.assertRaises(support.StoreNormalFailure) as caught:
                        support.verify_normal_source(binding, repository)
                self.assertEqual(caught.exception.code, "SOURCE")

    def test_actual_capture_helper_completes_two_good_streams(self):
        support = _support(); events = []
        streams = tuple((role, _StreamProbe(role, events)) for role in ("stdout", "stderr"))
        data = {"stdout": b"example-output", "stderr": b""}
        rows, errors, primary = support.finalize_outer_captures(streams,
            read_capture=lambda role: data[role], sync_capture=lambda fd: events.append((fd, "sync")))
        self.assertEqual(errors, []); self.assertIsNone(primary)
        self.assertEqual(rows, [{"role": role, "bytes": len(data[role]), "sha256": _model_pin(data[role])[1],
                                "closed": True, "fsynced": True} for role in ("stdout", "stderr")])
        self.assertEqual([event for event in events if event[1] == "close"], [("stdout", "close"), ("stderr", "close")])

    def test_original_wait_error_survives_postclose_read_failure(self):
        support = _support(); events = []; original = RuntimeError("example-original-wait-error")
        reread = OSError("example-postclose-read-error")
        def read(role):
            events.append((role, "read"))
            if role == "stdout": raise reread
            return b""
        streams = tuple((role, _StreamProbe(role, events)) for role in ("stdout", "stderr"))
        rows, errors, primary = support.finalize_outer_captures(streams,
            read_capture=read, sync_capture=lambda fd: None, original=original)
        self.assertIs(primary, original); self.assertEqual(len(errors), 1); self.assertIs(errors[0], reread)
        self.assertEqual([row["role"] for row in rows], ["stderr"])
        self.assertIn(("stderr", "close"), events); self.assertIn(("stderr", "read"), events)
        self.assertTrue(any("example-postclose-read-error" in note for note in original.__notes__))

    def test_flush_close_and_reread_errors_keep_first_object_and_both_streams(self):
        support = _support(); events = []
        first, close, reread = OSError("example-flush-error"), OSError("example-close-error"), OSError("example-reread-error")
        streams = (("stdout", _StreamProbe("stdout", events, flush_error=first, close_error=close)),
                   ("stderr", _StreamProbe("stderr", events)))
        def read(role):
            events.append((role, "read"))
            if role == "stdout": raise reread
            return b""
        rows, errors, primary = support.finalize_outer_captures(streams, read_capture=read, sync_capture=lambda fd: None)
        self.assertIs(primary, first)
        self.assertEqual(len(errors), 3)
        self.assertTrue(all(observed is expected for observed, expected in zip(errors, (first, close, reread))))
        self.assertEqual([row["role"] for row in rows], ["stderr"])
        self.assertIn(("stdout", "close"), events); self.assertIn(("stderr", "close"), events)
        self.assertIn(("stderr", "read"), events)


    def test_reread_repr_failure_retains_original_and_finishes_second_stream(self):
        support = _support(); events = []; original = RuntimeError("example-original-wait-error")
        formatting = RuntimeError("example-reread-repr-error")
        secondary = _ReprFault("example-reread-error", formatting)
        def read(role):
            events.append((role, "read"))
            if role == "stdout": raise secondary
            return b""
        streams = tuple((role, _StreamProbe(role, events)) for role in ("stdout", "stderr"))
        rows, errors, primary = support.finalize_outer_captures(streams,
            read_capture=read, sync_capture=lambda fd: None, original=original)
        self.assertIs(primary, original)
        for expected in (secondary, formatting):
            self.assertTrue(any(error is expected for error in errors), "original secondary object was lost")
        self.assertIn(("stdout", "close"), events); self.assertIn(("stderr", "close"), events)
        self.assertIn(("stderr", "read"), events)
        self.assertEqual([row["role"] for row in rows], ["stderr"])
        candidate = replace(_structural_result(support), outer_captures=tuple(rows))
        with self.assertRaises(support.StoreNormalFailure) as caught:
            support.validate_native56_result(candidate)
        self.assertEqual(caught.exception.code, "PERSISTENCE")
        self.assertEqual(support.project_public_failure(caught.exception.code), {
            "schema_version": 1, "status": "refused", "code": "PERSISTENCE",
            "collected_cases": 1, "required_internal_cases": 56})

    def test_add_note_failure_retains_both_actual_errors_and_second_stream(self):
        support = _support(); events = []; formatting = RuntimeError("example-add-note-error")
        original = _NoteFault("example-original-error", formatting)
        secondary = OSError("example-reread-error")
        def read(role):
            events.append((role, "read"))
            if role == "stdout": raise secondary
            return b""
        streams = tuple((role, _StreamProbe(role, events)) for role in ("stdout", "stderr"))
        rows, errors, primary = support.finalize_outer_captures(streams,
            read_capture=read, sync_capture=lambda fd: None, original=original)
        self.assertIs(primary, original)
        for expected in (secondary, formatting):
            self.assertTrue(any(error is expected for error in errors), "actual diagnostic object was lost")
        self.assertIn(("stdout", "close"), events); self.assertIn(("stderr", "close"), events)
        self.assertIn(("stderr", "read"), events)
        self.assertEqual([row["role"] for row in rows], ["stderr"])

    def test_public_private_save_repr_fault_keeps_original_and_secondary_objects(self):
        support = _support(); original = RuntimeError("example-original-dispatch-error")
        formatting = RuntimeError("example-private-save-repr-error")
        secondary = _ReprFault("example-private-close-error", formatting)
        state = {"close_error": secondary}
        with mock.patch.object(support, "Path", return_value=_CapturePath(state)):
            with mock.patch("tempfile.mkdtemp", return_value="/example-model/capture"):
                with mock.patch("os.umask"), mock.patch("os.fsync"):
                    with mock.patch.object(support, "_execute_normal_native56", side_effect=original):
                        with self.assertRaises(support.StoreNormalFailure) as caught:
                            support.run_installed56()
        public = caught.exception
        self.assertEqual(public.code, "PERSISTENCE"); self.assertIs(public.private_failure, original)
        self.assertIs(type(public.private_secondary_errors), list)
        for expected in (secondary, formatting):
            self.assertTrue(any(error is expected for error in public.private_secondary_errors),
                            "private original diagnostic object was lost")
        self.assertEqual(str(public), "notification activation store: PERSISTENCE")
        self.assertTrue(public.__suppress_context__)
        self.assertEqual(state["opens"], 1); self.assertTrue(state["closed"])

    def test_public_private_save_add_note_fault_does_not_replace_original(self):
        support = _support(); formatting = RuntimeError("example-save-add-note-error")
        original = _NoteFault("example-original-dispatch-error", formatting)
        secondary = OSError("example-private-close-error"); state = {"close_error": secondary}
        with mock.patch.object(support, "Path", return_value=_CapturePath(state)):
            with mock.patch("tempfile.mkdtemp", return_value="/example-model/capture"):
                with mock.patch("os.umask"), mock.patch("os.fsync"):
                    with mock.patch.object(support, "_execute_normal_native56", side_effect=original):
                        with self.assertRaises(support.StoreNormalFailure) as caught:
                            support.run_installed56()
        public = caught.exception
        self.assertEqual(public.code, "PERSISTENCE"); self.assertIs(public.private_failure, original)
        for expected in (secondary, formatting):
            self.assertTrue(any(error is expected for error in public.private_secondary_errors),
                            "private first error preservation failed")
        self.assertEqual(str(public), "notification activation store: PERSISTENCE")
        self.assertTrue(public.__suppress_context__)


    def test_passive_original_wait_error_preserves_handle_and_two_second_cadence(self):
        # Extract the one actual passive-custody loop, not a copied algorithm.
        # This finite fake reaches no dispatcher preflight, resource or process.
        support = _support()
        source = ast.parse(Path(support.__file__).read_text())
        dispatch = next(node for node in source.body if isinstance(node, ast.FunctionDef)
                        and node.name == "_execute_normal_native56")
        loops = [node for node in ast.walk(dispatch) if isinstance(node, ast.While)
                 and ast.unparse(node.test) ==
                 "acquisition_entered and (proc is None or proc.returncode is None)"]
        self.assertEqual(len(loops), 1)
        loop = copy.deepcopy(loops[0])
        events = []; original = RuntimeError("example-original-wait-error")
        secondary = OSError("example-passive-wait-error"); errors = []
        class OriginalHandle:
            returncode = None
            def wait(handle, *, timeout):
                self.assertIs(handle, proc); self.assertEqual(timeout, 2)
                events.append(("wait", timeout))
                if len([event for event in events if event[0] == "wait"]) == 1:
                    raise secondary
                handle.returncode = 1
        class TimeoutExpired(Exception):
            pass
        proc = OriginalHandle()
        namespace = {"acquisition_entered": True, "proc": proc, "original": original,
                     "secondary_errors": errors, "retain_secondary": support.retain_secondary,
                     "subprocess": SimpleNamespace(TimeoutExpired=TimeoutExpired),
                     "time": SimpleNamespace(sleep=lambda value: events.append(("sleep", value)))}
        body = ast.fix_missing_locations(ast.Module(body=[loop], type_ignores=[]))
        exec(compile(body, "<actual-passive-original-custody-loop>", "exec"), namespace)
        self.assertIs(namespace["proc"], proc); self.assertIs(namespace["original"], original)
        self.assertEqual(events, [("wait", 2), ("sleep", 2), ("wait", 2)])
        self.assertEqual(len(errors), 1); self.assertIs(errors[0], secondary)
        self.assertEqual(proc.returncode, 1)


    def test_passive_interval_failure_is_retained_before_same_handle_reobservation(self):
        # Use the actual passive loop; only insert finite guards outside its
        # exception handlers, so an unexpected repetition fails this control.
        support = _support()
        source = ast.parse(Path(support.__file__).read_text())
        dispatch = next(node for node in source.body if isinstance(node, ast.FunctionDef)
                        and node.name == "_execute_normal_native56")
        loops = [node for node in ast.walk(dispatch) if isinstance(node, ast.While)
                 and ast.unparse(node.test) ==
                 "acquisition_entered and (proc is None or proc.returncode is None)"]
        self.assertEqual(len(loops), 1)
        loop = copy.deepcopy(loops[0])
        intervals = [node for node in ast.walk(loop) if isinstance(node, ast.While)
                     and isinstance(node.test, ast.Constant) and node.test.value is True]
        self.assertEqual(len(intervals), 1)
        # Instrumentation limits only the test model; no production limit changes.
        loop.body.insert(0, ast.parse('guard("observation")').body[0])
        intervals[0].body.insert(0, ast.parse('guard("interval")').body[0])
        events = []; counts = {"observation": 0, "interval": 0}
        original = RuntimeError("example-original-wait-error")
        observation = OSError("example-passive-observation-error")
        interval = OSError("example-passive-interval-error"); errors = []
        def guard(phase):
            counts[phase] += 1
            self.assertLessEqual(counts[phase], 2, "passive model exceeded nominated calls")
        class OriginalHandle:
            returncode = None
            def wait(handle, *, timeout):
                self.assertIs(handle, proc); self.assertEqual(timeout, 2)
                events.append(("wait", timeout))
                if counts["observation"] == 1:
                    raise observation
                handle.returncode = 1
        class TimeoutExpired(Exception):
            pass
        def sleep(value):
            self.assertEqual(value, 2)
            if counts["interval"] == 1:
                events.append(("sleep_failed", value)); raise interval
            events.append(("sleep_completed", value))
        proc = OriginalHandle()
        namespace = {"acquisition_entered": True, "proc": proc, "original": original,
                     "secondary_errors": errors, "retain_secondary": support.retain_secondary,
                     "subprocess": SimpleNamespace(TimeoutExpired=TimeoutExpired),
                     "time": SimpleNamespace(sleep=sleep), "guard": guard}
        body = ast.fix_missing_locations(ast.Module(body=[loop], type_ignores=[]))
        exec(compile(body, "<actual-passive-interval-custody-loop>", "exec"), namespace)
        self.assertIs(namespace["original"], original); self.assertIs(namespace["proc"], proc)
        self.assertEqual(events, [("wait", 2), ("sleep_failed", 2),
                                  ("sleep_completed", 2), ("wait", 2)])
        self.assertEqual(counts, {"observation": 2, "interval": 2})
        self.assertEqual(len(errors), 2)
        self.assertIs(errors[0], observation); self.assertIs(errors[1], interval)
        self.assertEqual(proc.returncode, 1)


    def test_actual_dispatcher_retains_live_original_streams_until_terminal(self):
        # Actual dispatcher + real finalizer. All preflight identity observations
        # are modeled solely to reach this branch; none admits a real runtime.
        import os
        import signal
        import subprocess
        support = _support()
        repository = Path(support.__file__).resolve().parents[3]
        envelope = Path("/example-model/controller-capture")
        public_profile_path = support.DATA / "cached-local-profile.json"
        public_index_path = support.DATA / "authority-index.json"
        profile_bytes = public_profile_path.read_bytes()
        index_bytes = public_index_path.read_bytes()
        profile, index = json.loads(profile_bytes), json.loads(index_bytes)
        self.assertEqual(_model_pin(profile_bytes), (176054,
            "88759cb8d4e893c453820ca39f019e0b6274d983f016c586a1e4c6778ac9afc0"))
        self.assertEqual(_model_pin(index_bytes), (2683,
            "a54cb2573e902d69f24cb4f7a2b851d432dc1c5199f39c67489034473cb96cec"))
        # Opaque fictional bodies plus explicit mocked hash observations; no
        # private cache body is opened or reconstructed and no native is loaded.
        native_paths = {role: "/example-model/native/" + role for role in profile["native_roles"]}
        native_bodies = {role: bytes(expected[0]) for role, expected in profile["native_roles"].items()}
        modeled_hashes = {id(native_bodies[role]): expected[1] for role, expected in profile["native_roles"].items()}
        real_sha256 = hashlib.sha256
        binding = {"schema_version": 2, "repository": str(repository),
            "subject": "115b76bd36a3e61d6a7b2df6fea277e732a43303",
            "tree": "1d79a3df9d5f62d58457f6b473840e4e868655a4",
            "acquisition": "/example-model/cached-acquisition",
            "attempt": "/example-model/controller-attempt", "native_paths": native_paths,
            "port": 54321, "run_prefix": "example-controller",
            "authority_paths": {role: str((support.DATA / row["relative_path"]).resolve())
                                for role, row in index["records"].items()}, "normal": {}}
        # Only this fictional attempt's host-metadata predicates are modeled.
        # Repository and public authority origins still use real resolution.
        attempt_model = Path(binding["attempt"])
        real_resolve, real_exists, real_is_symlink = Path.resolve, Path.exists, Path.is_symlink
        def resolved(path, *args, **kwargs):
            if path == attempt_model: return path
            return real_resolve(path, *args, **kwargs)
        def exists(path):
            if path == attempt_model: return False
            return real_exists(path)
        def symlink(path):
            if path == attempt_model: return False
            return real_is_symlink(path)
        events = []; clock = {"now": 50.0}; finish = 60.0
        stream_data = {"stdout": b"", "stderr": b""}; reads = []; finalized = []
        first_timeout = subprocess.TimeoutExpired("example-controller", 10.0)
        wait_errors = []; signals = []; saved = {}
        class OriginalController:
            pid = 4001
            returncode = None
            wait_calls = 0
            def wait(controller, *, timeout):
                self.assertIs(controller, original_controller)
                controller.wait_calls += 1
                events.append(("wait", timeout))
                if controller.wait_calls > 5:
                    # Set a terminal model state before failing so an unexpected
                    # implementation cannot trap the unit test in a live loop.
                    controller.returncode = 1
                    raise AssertionError("controller model exceeded nominated observations")
                if controller.wait_calls == 1:
                    clock["now"] = finish + 0.5
                    stream_data["stdout"] += b"example work-bound late write\n"
                    events.append(("work_bound", clock["now"]))
                    raise first_timeout
                if timeout == 2 and clock["now"] > finish:
                    self.assertFalse(out.closed); self.assertFalse(err.closed)
                    self.assertEqual(reads, [], "live original was read as a complete capture")
                    self.assertEqual(finalized, [], "live original was finalized")
                    stream_data["stdout"] += b"example last original write\n"
                    events.append(("late_write", controller.pid))
                    controller.returncode = 0
                    events.append(("original_terminal", controller.pid))
                    return 0
                error = subprocess.TimeoutExpired("example-retirement-observation", timeout)
                wait_errors.append(error)
                raise error
        original_controller = OriginalController()
        class OriginalStream(_StreamProbe):
            closed = False
            def close(stream):
                self.assertIsNotNone(original_controller.returncode,
                    "original stream closed while its controller is live")
                super().close(); stream.closed = True
        out, err = OriginalStream("stdout", events), OriginalStream("stderr", events)
        class FailureRecord(io.StringIO):
            def fileno(record): return 503
            def close(record):
                if not record.closed:
                    saved["failure"] = record.getvalue()
                super().close()
        def read(path):
            if path == public_profile_path: return profile_bytes
            if path == public_index_path: return index_bytes
            for role, operand in native_paths.items():
                if path == Path(operand): return native_bodies[role]
            for role in ("stdout", "stderr"):
                if path == envelope / (role + ".private"):
                    self.assertIsNotNone(original_controller.returncode,
                        "capture read/hash attempted before original terminal")
                    reads.append(role); events.append((role, "read"))
                    return stream_data[role]
            raise AssertionError("unqualified model file read")
        def opened(path, mode, *args, **kwargs):
            if path == envelope / "stdout.private" and mode == "xb": return out
            if path == envelope / "stderr.private" and mode == "xb": return err
            if path == envelope / "failure.private.json" and mode == "x": return FailureRecord()
            raise AssertionError("unqualified model output")
        def observed_hash(data, *args, **kwargs):
            if id(data) in modeled_hashes:
                return SimpleNamespace(hexdigest=lambda: modeled_hashes[id(data)])
            return real_sha256(data, *args, **kwargs)
        def signal_original(pid, sig):
            self.assertEqual(pid, original_controller.pid)
            signals.append(sig); events.append(("signal", sig))
        def sync_capture(fd): events.append(("sync", fd))
        real_finalizer = support.finalize_outer_captures
        def finalizer(streams, **kwargs):
            events.append(("finalize_attempt", original_controller.returncode))
            self.assertIsNotNone(original_controller.returncode,
                "outer captures finalized while the original controller is still live")
            self.assertIs(streams[0][1], out); self.assertIs(streams[1][1], err)
            rows, errors, primary = real_finalizer(streams, **kwargs)
            finalized.extend(rows)
            self.assertEqual(errors, []); self.assertIs(primary, first_timeout)
            return rows, errors, primary
        with ExitStack() as patches:
            patches.enter_context(mock.patch.object(Path, "resolve", autospec=True, side_effect=resolved))
            patches.enter_context(mock.patch.object(Path, "exists", autospec=True, side_effect=exists))
            patches.enter_context(mock.patch.object(Path, "is_symlink", autospec=True, side_effect=symlink))
            patches.enter_context(mock.patch.dict(os.environ, {"SPINE_STORE_NORMAL_BINDING": "/example-model/binding"}))
            patches.enter_context(mock.patch.object(support, "_private_regular", return_value=json.dumps(binding).encode()))
            patches.enter_context(mock.patch.object(support, "qualified_normal_deadline", return_value=(finish, 55.0)))
            patches.enter_context(mock.patch.object(support, "verify_normal_source", return_value={}))
            patches.enter_context(mock.patch.object(support, "normal_authority_refs", return_value={}))
            patches.enter_context(mock.patch.object(Path, "read_bytes", autospec=True, side_effect=read))
            patches.enter_context(mock.patch.object(Path, "open", autospec=True, side_effect=opened))
            patches.enter_context(mock.patch.object(support.hashlib, "sha256", side_effect=observed_hash))
            patches.enter_context(mock.patch("os.umask"))
            patches.enter_context(mock.patch("os.killpg", side_effect=signal_original))
            patches.enter_context(mock.patch("os.fsync", side_effect=sync_capture))
            patches.enter_context(mock.patch("time.monotonic", side_effect=lambda: clock["now"]))
            patches.enter_context(mock.patch("time.sleep", side_effect=lambda seconds: events.append(("passive_interval", seconds))))
            launched = patches.enter_context(mock.patch("subprocess.Popen", return_value=original_controller))
            patches.enter_context(mock.patch.object(support, "finalize_outer_captures", side_effect=finalizer))
            with self.assertRaises(support.StoreNormalFailure) as caught:
                support._execute_normal_native56(envelope)
        public = caught.exception
        self.assertEqual(public.code, "CANCELLED"); self.assertIs(public.private_failure, first_timeout)
        self.assertTrue(public.__suppress_context__)
        launched.assert_called_once()
        self.assertIs(launched.call_args.kwargs["stdout"], out)
        self.assertIs(launched.call_args.kwargs["stderr"], err)
        self.assertLessEqual(original_controller.wait_calls, 5)
        self.assertEqual(len(signals), len(set(signals)), "new retirement signal series")
        self.assertTrue(set(signals) <= {signal.SIGTERM, signal.SIGKILL})
        for error in wait_errors:
            self.assertTrue(any(observed is error for observed in public.private_secondary_errors))
        self.assertTrue(out.closed); self.assertTrue(err.closed)
        terminal = next(i for i, event in enumerate(events) if event[0] == "original_terminal")
        finalization = next(i for i, event in enumerate(events) if event[0] == "finalize_attempt")
        self.assertLess(terminal, finalization)
        for role in ("stdout", "stderr"):
            self.assertLess(terminal, events.index((role, "flush")))
            self.assertLess(terminal, events.index((role, "close")))
            self.assertLess(terminal, events.index((role, "read")))
        self.assertEqual(reads, ["stdout", "stderr"])
        self.assertEqual(finalized, [{"role": role, "bytes": len(stream_data[role]),
            "sha256": real_sha256(stream_data[role]).hexdigest(), "closed": True, "fsynced": True}
            for role in ("stdout", "stderr")])
        self.assertIn(b"example last original write", stream_data["stdout"])
        self.assertIn("failure", saved)
