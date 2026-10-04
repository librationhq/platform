"""Nine source-only ACT1 ordering witnesses; external native setup is required.

Importing this module imports only the standard library. No discovery/setup,
connection creation, credentials, provider, or automatic execution is supplied.
Evidence records survive failed assertions for the separately qualified caller.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
import marshal
import dis
import json
import os
from pathlib import Path
import re
import sys
from struct import pack
from threading import Event, Lock, Thread, get_ident
from time import monotonic
from types import CodeType, ModuleType
import traceback
import unittest
from uuid import UUID, uuid4

WAIT = 10.0
JOIN = 40.0
SELECTORS = (
    "test_no_writer_resume_enters_two",
    "test_writer_first_helper_stop",
    "test_writer_first_direct_stop",
    "test_helper_stop_rollback",
    "test_writer_first_registrar_revoke",
    "test_entry_first_helper_stop",
    "test_entry_first_direct_stop",
    "test_entry_first_registrar_revoke",
    "test_prepared_data_loss_no_repeat",
)
SUBCASES = (
    ("control",), ("helper",), ("direct",), ("rollback",), ("revoke",),
    ("early", "late"), ("early", "late"), ("revoke",), ("loss",),
)
PINS = {
    "packages.spine.activation.authority": (16942, "150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2"),
    "packages.spine.notify.send": (96444, "d81b284c0f8a61aa9dc83da6975bf710c8c8a444f6274bd72ae4f4d7c2182c1f"),
    "packages.spine.notify.entry": (17380, "896a86ccb5d84c06b85958da55c2dd2cdc491a56c3b5a53742fd6535e4319cf1"),
    "packages.spine.notify.dispatch": (60904, "d5b973457b092dc25c86cb47eaa3c37c3e2c75687a5f08fb7becc5c348c82b6c"),
    "packages.spine.notify.locking": (2530, "a052e41999cbfea84386594ec1454c3a1a022ff3ac38b216c3ff025d675340b6"),
    "packages.spine.tenancy": (8608, "8396652410b2249fda0f5cee338ce0c33f595b8f34fa56c77e01a9ea2f454c8e"),
    "packages.spine.notify.compose": (53354, "ddec23b8b4692840b36ee30fa03a5110fed5a8d409702ea34176da5e47dc9452"),
    "packages.spine.notify.token": (25480, "cdeefa6c2cd7cdaca35c34760d4a1cd2caebe65a7e74ac4d7115c8b0c19665ac"),
    "packages.spine.notify.cascade": (10932, "67d2ee066a6818b1097509c287367c4150d4269a355bef5569a95306fdfab962"),
}
ORIGIN = ("origin_notice_id", "origin_approval_id", "origin_bundle_id",
          "origin_authorize_act_id", "origin_authority_revision",
          "origin_source_epoch", "origin_global_source_epoch",
          "origin_bundle_digest", "origin_provenance_class", "origin_outbox_id")
SOURCES = {
    "contacts": "spine.member_contacts", "memberships": "spine.memberships",
    "declarations": "spine.declared_dependencies", "suppressions": "spine.channel_suppressions",
    "control": "activation.campus_control", "acts": "activation.notice_acts",
    "bundles": "activation.notice_bundles", "approvals": "spine.approvals",
    "tokens": "spine.approval_tokens", "snapshots": "spine.impact_snapshots",
    "freeze": "spine.tenant_send_freeze", "episodes": "spine.send_freeze_episodes",
    "tenants": "spine.tenants",
}
TRACE_STARTS = {"mint": (1694, 1724), "guard": (382,),
                "prepared": (1188, 1232), "final": (672,)}
HANDLES = ("mint_data", "mint_guard", "data", "guard", "recovery_data",
           "recovery_guard", "stop", "registrar", "blocker", "observer")


class ApparatusFailure(RuntimeError):
    """Missing setup, observer identity or bounded synchronization failure."""


@dataclass(frozen=True, kw_only=True)
class ModulePin:
    name: str
    path: str
    size: int
    digest: str

    def __post_init__(self):
        if (type(self.name) is not str or type(self.path) is not str
                or not Path(self.path).is_absolute() or type(self.size) is not int
                or self.size < 0 or type(self.digest) is not str
                or re.fullmatch(r"[0-9a-f]{64}", self.digest) is None):
            raise ApparatusFailure("exact module pin required")


@dataclass(frozen=True, kw_only=True)
class OrderingSchedule:
    """One fresh approved source context and ten preauthenticated resources.

    Future owner supplies production constructor/supplement/import custody.
    Each subcase has distinct tenant/notice/source IDs and handles. Early/late may share the method's database.
    Connections use autocommit, UTC, READ COMMITTED and statement_timeout=30s.
    No setup factory, decision callback or transport is accepted.
    """
    label: str
    driver: ModuleType
    authority: ModuleType
    send: ModuleType
    entry: ModuleType
    dispatch: ModuleType
    locking: ModuleType
    tenancy: ModuleType
    compose: ModuleType
    token: ModuleType
    cascade: ModuleType
    module_pins: tuple[ModulePin, ...]
    first_witness: ModuleType
    first_witness_pin: ModulePin
    product_root: str
    mint_data: object
    mint_guard: object
    data: object
    guard: object
    recovery_data: object
    recovery_guard: object
    stop: object
    registrar: object
    blocker: object
    observer: object
    database: str
    tenant_id: UUID
    card_id: UUID
    notice_id: UUID
    approval_id: UUID
    snapshot_id: UUID
    case_token_id: UUID
    operator_id: UUID
    outbox_id: UUID
    member_refs: tuple[str, str]
    membership_ids: tuple[UUID, UUID]
    witnessed_tenant: object
    # Digest of external immutable source-construction and supplement custody,
    # not a substitute for the checks below or a supplied authority decision.
    construction_custody_path: str
    construction_custody_size: int
    construction_custody_sha256: str
    endpoint: str = "555-0101"
    claimant: str = "act1-sender-ordering-fixture"
    page_base_url: str = "https://notice.example.edu"

    def __post_init__(self):
        for name in ("tenant_id", "card_id", "notice_id", "approval_id", "snapshot_id",
                     "case_token_id", "operator_id", "outbox_id"):
            if type(getattr(self, name)) is not UUID:
                raise ApparatusFailure("exact source UUID objects required")
        if (type(self.member_refs) is not tuple or len(self.member_refs) != 2
                or self.member_refs != tuple(sorted(set(self.member_refs)))
                or any(type(x) is not str or not x.endswith("@example.edu") for x in self.member_refs)
                or type(self.membership_ids) is not tuple or len(self.membership_ids) != 2
                or len(set(self.membership_ids)) != 2
                or any(type(x) is not UUID for x in self.membership_ids)
                or type(self.module_pins) is not tuple
                or any(type(x) is not ModulePin for x in self.module_pins)
                or not Path(self.product_root).is_absolute()
                or not Path(self.construction_custody_path).is_absolute()
                or type(self.construction_custody_size) is not int
                or not 0 < self.construction_custody_size <= 1000000
                or re.fullmatch(r"[0-9a-f]{64}", self.construction_custody_sha256) is None
                or self.endpoint != "555-0101"
                or self.claimant != "act1-sender-ordering-fixture"
                or self.page_base_url != "https://notice.example.edu"):
            raise ApparatusFailure("exact immutable fictional schedule required")


def _frozen(value):
    if isinstance(value, dict):
        return tuple((k, _frozen(v)) for k, v in sorted(value.items()))
    if isinstance(value, (list, tuple)):
        return tuple(_frozen(v) for v in value)
    return value


@dataclass(frozen=True, kw_only=True)
class Evidence:
    phase: str
    thread: int
    observed_monotonic: float
    facts: tuple


def _error(exc):
    diag = getattr(exc, "diag", None)
    return {"type": type(exc).__module__ + "." + type(exc).__qualname__,
            "message": str(exc), "code": getattr(exc, "code", None),
            "sqlstate": getattr(exc, "sqlstate", None),
            "primary": getattr(diag, "message_primary", None),
            "detail": getattr(diag, "message_detail", None),
            "context": getattr(diag, "context", None),
            "frames": tuple((f.filename, f.name, f.lineno)
                            for f in traceback.extract_tb(exc.__traceback__)),
            "notes": tuple(getattr(exc, "__notes__", ())),
            "cleanup": tuple((name, _error(getattr(exc, name))) for name in
                             ("guard_cleanup_error", "owned_phase_cleanup_error", "witness_cleanup_error")
                             if hasattr(exc, name))}


def _find_code(code, qualname):
    if code.co_qualname == qualname:
        return code
    for child in code.co_consts:
        if isinstance(child, CodeType):
            found = _find_code(child, qualname)
            if found is not None:
                return found
    return None


def _same_constant(left, right):
    """Compare supported compiled constants without cross-type equality."""
    if type(left) is not type(right):
        return False
    kind = type(left)
    if kind is CodeType:
        return _same_code(left, right)
    if left is None or left is Ellipsis:
        return True
    if kind in (bool, int, str, bytes):
        return left == right
    if kind is float:
        return pack("!d", left) == pack("!d", right)
    if kind is complex:
        return pack("!dd", left.real, left.imag) == pack("!dd", right.real, right.imag)
    if kind is slice:
        return all(_same_constant(a, b) for a, b in
                   zip((left.start, left.stop, left.step),
                       (right.start, right.stop, right.step)))
    if kind is tuple:
        return len(left) == len(right) and all(
            _same_constant(a, b) for a, b in zip(left, right))
    if kind is frozenset:
        unmatched = list(right)
        for item in left:
            for index, candidate in enumerate(unmatched):
                if _same_constant(item, candidate):
                    unmatched.pop(index)
                    break
            else:
                return False
        return not unmatched
    return False


def _same_code(left, right):
    """Exact executable, constant and location identity; marshal is metadata."""
    if type(left) is not CodeType or type(right) is not CodeType:
        return False
    fields = (
        "co_argcount", "co_posonlyargcount", "co_kwonlyargcount", "co_nlocals",
        "co_stacksize", "co_flags", "co_code", "co_consts", "co_names",
        "co_varnames", "co_freevars", "co_cellvars", "co_filename", "co_name",
        "co_qualname", "co_firstlineno", "co_linetable", "co_exceptiontable",
    )
    return (all(_same_constant(getattr(left, name), getattr(right, name))
                for name in fields)
            and _same_constant(tuple(left.co_lines()), tuple(right.co_lines()))
            and _same_constant(tuple(left.co_positions()), tuple(right.co_positions())))


class _Cut:
    def __init__(self):
        self.reached, self.release = Event(), Event()


class _Trace:
    """Current-thread observer of verified code; reads locals, never writes."""
    def __init__(self, witness, f, pauses=()):
        self.witness, self.f = witness, f
        self.pauses = {key: _Cut() for key in pauses}
        self.hits, self.frames, self.frame_rows = {}, {}, {}
        self.thread = None
        self.codes = {
            "mint": (f.send.run_send.__code__, 760),
            "guard": (f.send._drive_queued.__code__, 888),
            "prepared": (f.send._drive_queued.__code__, 923),
            "final": (f.entry.NoticeEntryV1.acknowledge_entry.__code__, 368),
        }
        self.offsets = {}
        if sys.version_info[:3] != (3, 14, 3):
            raise ApparatusFailure("qualified Python3.14.3 trace metadata required")
        for name, (code, line) in self.codes.items():
            path = Path(code.co_filename)
            module = f.send if code.co_filename == f.send.__file__ else f.entry
            if path.resolve() != Path(module.__file__).resolve():
                raise ApparatusFailure("trace filename does not name loaded module")
            compiled = compile(path.read_bytes(), str(path), "exec", optimize=sys.flags.optimize)
            expected = _find_code(compiled, code.co_qualname)
            if expected is None or not _same_code(expected, code):
                raise ApparatusFailure("loaded trace code differs from exact source")
            starts = tuple(offset for offset, lineno in dis.findlinestarts(code) if lineno == line)
            if starts != TRACE_STARTS[name]:
                raise ApparatusFailure("exact qualified trace bytecode offsets differ")
            self.offsets[name] = starts
            witness._record("trace_binding", function=code.co_qualname,
                file=code.co_filename, line=line, offsets=starts, selected_offset=starts[0],
                code_sha256=sha256(marshal.dumps(code)).hexdigest())

    def __call__(self, frame, event, arg):
        if event != "line":
            return self
        for name, (code, line) in self.codes.items():
            if frame.f_code is code and frame.f_lineno == line:
                thread = get_ident()
                if self.thread not in (None, thread):
                    raise ApparatusFailure("observer crossed worker threads")
                self.thread = thread
                identity = frame
                if identity not in self.frames:
                    self.frames[identity] = len(self.frames) + 1
                if name == "guard":
                    self.frame_rows[identity] = self.frame_rows.get(identity, 0) + 1
                if name in ("guard", "prepared"):
                    loop_row = self.frame_rows.get(identity, 0)
                    delivery = frame.f_locals.get("delivery_id")
                    row = self.witness.ids.index(delivery) + 1
                elif name == "final":
                    item = frame.f_locals.get("self")
                    delivery = getattr(item, "_delivery", None)
                    row = self.witness.ids.index(delivery) + 1
                    loop_row = None
                else:
                    row, delivery, loop_row = 0, None, None
                if frame.f_lasti not in self.offsets[name]:
                    raise ApparatusFailure("line event is outside qualified bytecode offsets")
                if frame.f_lasti != self.offsets[name][0]:
                    # Multiline arguments legitimately return to the call line.
                    # Observe that continuation; do not count/pause the logical
                    # first cut a second time or alter the pending statement.
                    self.witness._record("trace_continuation", function=code.co_qualname,
                        file=code.co_filename, line=line, offset=frame.f_lasti,
                        frame=self.frames[identity], frame_object_id=id(frame),
                        row=row, loop_row=loop_row, delivery=delivery)
                    continue
                key = (name, row)
                self.hits[key] = self.hits.get(key, 0) + 1
                if self.hits[key] != 1:
                    raise ApparatusFailure("extra timing cut")
                if delivery is not None and delivery != self.witness.ids[row - 1]:
                    raise ApparatusFailure("trace delivery/row ordinal differs")
                self.witness._record("trace", function=code.co_qualname,
                    file=code.co_filename, line=line, offset=frame.f_lasti,
                    frame=self.frames[identity],
                    frame_object_id=id(frame),
                    row=row, loop_row=loop_row, delivery=delivery, hit=self.hits[key])
                cut = self.pauses.get(key)
                if cut is not None:
                    cut.reached.set()
                    if not cut.release.wait(WAIT):
                        raise ApparatusFailure("bounded timing cut release missing")
        return self

    def await_cut(self, key):
        if not self.pauses[key].reached.wait(WAIT):
            raise ApparatusFailure("missing expected timing cut")

    def release(self, key):
        self.pauses[key].release.set()

    def release_all(self):
        for cut in self.pauses.values():
            cut.release.set()

    def exact(self, expected):
        if self.hits != expected:
            raise ApparatusFailure("exact trace hit inventory differs")


class _Worker:
    """One worker owns its handles; original exceptions remain actual objects."""
    def __init__(self, witness, name, target, trace=None):
        self.witness, self.name, self.target, self.trace = witness, name, target, trace
        self.result, self.error, self.done = None, None, Event()
        self.thread = Thread(target=self._run, name="act1-ordering-" + name, daemon=False)

    def _run(self):
        prior = sys.gettrace()
        try:
            if prior is not None:
                raise ApparatusFailure("worker already has a trace")
            if self.trace is not None:
                sys.settrace(self.trace)
            self.result = self.target()
        except BaseException as exc:
            self.error = exc
            self.witness._record("worker_error", worker=self.name, error=_error(exc))
        finally:
            sys.settrace(prior)
            self.witness._record("worker_end", worker=self.name,
                                 trace_restored=sys.gettrace() is prior)
            self.done.set()

    def start(self):
        self.thread.start()
        self.witness.workers.append(self)
        return self

    def join(self):
        self.thread.join(JOIN)
        if self.thread.is_alive():
            raise ApparatusFailure("worker join deadline exceeded")
        if not self.done.is_set():
            raise ApparatusFailure("worker completion missing")
        return self.result

    def successful(self):
        result = self.join()
        if self.error is not None:
            raise self.error
        return result


class NotificationActivationSenderOrdering(unittest.TestCase):
    fixtures: dict[str, tuple[OrderingSchedule, ...]] = {}
    # Native callers retain this tuple even when an assertion fails.
    evidence_by_test: dict[str, tuple[Evidence, ...]] = {}

    def setUp(self):
        self.records, self.workers, self.traces, self.releases = [], [], [], []
        self.record_lock = Lock()
        self.seen_pids = set()
        self.closed_handles = set()
        self.schedule = None
        self.ids = ()

    def _record(self, phase, **facts):
        facts = {"schedule": self.schedule, **facts}
        record = Evidence(phase=phase, thread=get_ident(),
                          observed_monotonic=monotonic(), facts=_frozen(facts))
        with self.record_lock:
            self.records.append(record)
            type(self).evidence_by_test[self._testMethodName] = tuple(self.records)

    def tearDown(self):
        # Release scheduling apparatus first, allowing actual product finally
        # blocks and each writer/blocker owner to end their own transactions.
        for trace in self.traces:
            trace.release_all()
        for event in self.releases:
            event.set()
        cleanup = []
        for worker in self.workers:
            try:
                worker.join()
            except BaseException as exc:
                cleanup.append(_error(exc))
        self._record("witness_cleanup", errors=cleanup,
                     workers_alive=tuple(w.name for w in self.workers if w.thread.is_alive()))
        if cleanup:
            raise ApparatusFailure("bounded worker cleanup failed; evidence retained")

    def _rows(self, conn, sql, params=()):
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _one(self, conn, sql, params=()):
        rows = self._rows(conn, sql, params)
        self.assertEqual(len(rows), 1, "actual native row missing/ambiguous")
        return rows[0]

    def _snapshot(self, f):
        result = {}
        for label, relation in SOURCES.items():
            result[label] = tuple(row[0] for row in self._rows(f.observer,
                "SELECT to_jsonb(q)::text FROM " + relation +
                " q WHERE tenant_id=%s ORDER BY 1", (f.tenant_id,)))
        result["global"] = tuple(row[0] for row in self._rows(f.observer,
            "SELECT to_jsonb(q)::text FROM activation.global_source_epoch q ORDER BY 1"))
        result["policy"] = tuple(row[0] for row in self._rows(f.observer,
            "SELECT to_jsonb(q)::text FROM spine.send_policy q ORDER BY 1"))
        return result

    def _capture(self, f, phase):
        rows = tuple(row[0] for row in self._rows(f.observer,
            "SELECT to_jsonb(d) FROM spine.delivery_projections d "
            "WHERE tenant_id=%s AND notice_id=%s ORDER BY recipient_ref,channel",
            (f.tenant_id, f.notice_id)))
        admissions = tuple(row[0] for row in self._rows(f.observer,
            "SELECT to_jsonb(a) FROM activation.notice_delivery_admissions a "
            "WHERE tenant_id=%s ORDER BY delivery_id", (f.tenant_id,)))
        seals = tuple(row[0] for row in self._rows(f.observer,
            "SELECT to_jsonb(e) FROM spine.event_staging e WHERE tenant_id=%s "
            "AND card_id=%s ORDER BY to_jsonb(e)::text", (f.tenant_id, f.card_id)))
        notice = self._one(f.observer, "SELECT state,expiry FROM spine.notices "
            "WHERE tenant_id=%s AND notice_id=%s", (f.tenant_id, f.notice_id))
        outbox = self._one(f.observer, "SELECT to_jsonb(o) FROM spine.outbox o "
            "WHERE tenant_id=%s AND outbox_id=%s", (f.tenant_id, f.outbox_id))[0]
        capture = {"deliveries": rows, "admissions": admissions, "seals": seals,
                   "notice": notice, "outbox": outbox}
        self._record(phase, **capture)
        return capture

    def _sessions(self, f):
        stamps = {}
        for name in HANDLES:
            conn = getattr(f, name)
            role = "spine_activation_registrar" if name == "registrar" else "spine_app"
            self.assertIs(type(conn), f.driver.Connection)
            self.assertFalse(conn.closed)
            self.assertIs(conn.autocommit, True)
            self.assertEqual(conn.info.transaction_status, 0)
            row = self._one(conn,
                "SELECT current_database(),session_user,current_user,pg_backend_pid(),"
                "inet_server_addr()::text,inet_server_port(),spine.current_tenant(),"
                "current_setting('app.tenant_id',true),current_setting('TimeZone'),"
                "current_setting('transaction_isolation'),current_setting('statement_timeout'),"
                "r.rolsuper,r.rolbypassrls,r.rolcreatedb,r.rolcreaterole,r.rolreplication,"
                "EXISTS(SELECT 1 FROM pg_namespace n WHERE n.nspname IN ('spine','activation') "
                "AND n.nspowner=r.oid),pg_has_role(session_user,'spine_activation_invalidator','MEMBER'),"
                "EXISTS(SELECT 1 FROM pg_namespace n WHERE n.nspname IN ('spine','activation') "
                "AND pg_has_role(r.oid,n.nspowner,'MEMBER')) "
                "FROM pg_roles r WHERE r.rolname=session_user")
            self.assertEqual(row[:3], (f.database, role, role), name)
            self.assertEqual((row[6], UUID(row[7])), (f.tenant_id, f.tenant_id), name)
            self.assertEqual(row[8:11], ("UTC", "read committed", "30s"), name)
            self.assertEqual(row[11:], (False,) * 8, name)
            stamps[name] = row
        self.assertEqual(len({v[3] for v in stamps.values()}), len(HANDLES))
        self.assertTrue(self.seen_pids.isdisjoint(v[3] for v in stamps.values()))
        self.seen_pids.update(v[3] for v in stamps.values())
        self.assertEqual(len({v[4:6] for v in stamps.values()}), 1)
        self._record("authenticated_handles", stamps=stamps)
        return {key: row[3] for key, row in stamps.items()}

    def _modules(self, f):
        names = {"driver": "psycopg", "authority": "packages.spine.activation.authority",
                 **{n: "packages.spine.notify." + n for n in
                    ("send", "entry", "dispatch", "locking", "compose", "token", "cascade")},
                 "tenancy": "packages.spine.tenancy"}
        pins = {pin.name: pin for pin in f.module_pins}
        self.assertEqual(len(pins), len(f.module_pins))
        self.assertEqual(set(pins), set(names.values()))
        for attr, name in names.items():
            module, pin = getattr(f, attr), pins[name]
            self.assertIs(type(module), ModuleType)
            self.assertEqual(module.__name__, name)
            pin.__post_init__()
            actual = Path(module.__file__).resolve()
            self.assertEqual(actual, Path(pin.path))
            body = actual.read_bytes()
            self.assertEqual((len(body), sha256(body).hexdigest()), (pin.size, pin.digest))
            if name != "psycopg":
                self.assertEqual(actual, (Path(f.product_root) /
                    (name.replace(".", "/") + ".py")).resolve())
                self.assertEqual((pin.size, pin.digest), PINS[name])
        self.assertEqual((f.driver.__version__, f.driver.pq.__impl__), ("3.3.4", "binary"))
        helper = f.first_witness
        self.assertIs(type(helper), ModuleType)
        self.assertEqual(helper.__name__, "act1_sender_frozen_witness")
        hp = f.first_witness_pin
        self.assertIs(type(hp), ModulePin)
        hp.__post_init__()
        self.assertEqual(hp.name, helper.__name__)
        actual = Path(helper.__file__).resolve()
        self.assertEqual(actual, Path(hp.path))
        body = actual.read_bytes()
        self.assertEqual((len(body), sha256(body).hexdigest()),
            (30104, "1cd67c5bf442673137e874c08a3d990400a6be490da0e3086c52a914f3a396ce"))
        self.assertEqual((hp.size, hp.digest),
            (30104, "1cd67c5bf442673137e874c08a3d990400a6be490da0e3086c52a914f3a396ce"))
        code = helper.NotificationActivationSender._grant.__code__
        compiled = compile(body, str(actual), "exec", optimize=sys.flags.optimize)
        self.assertTrue(_same_code(code,
            _find_code(compiled, "NotificationActivationSender._grant")))
        custody_path = Path(f.construction_custody_path)
        self.assertEqual(custody_path, custody_path.resolve())
        self.assertTrue(custody_path.is_relative_to(Path(f.product_root).resolve().parent))
        self.assertFalse(custody_path.is_symlink())
        self.assertEqual(custody_path.stat().st_size, f.construction_custody_size)
        custody = custody_path.read_bytes()
        self.assertEqual((len(custody), sha256(custody).hexdigest()),
                         (f.construction_custody_size, f.construction_custody_sha256))
        self._record("module_custody", pins=f.module_pins, first_helper=hp,
                     construction_path=str(custody_path),
                     construction_size=len(custody), construction_sha256=sha256(custody).hexdigest())

    def _fixtures(self):
        value = self.fixtures.get(self._testMethodName)
        wanted = SUBCASES[SELECTORS.index(self._testMethodName)]
        if (type(value) is not tuple or len(value) != len(wanted)
                or any(type(f) is not OrderingSchedule for f in value)
                or tuple(f.label for f in value) != wanted):
            raise ApparatusFailure("complete explicit fresh schedule tuple required")
        source_sets = []
        handles = []
        for f in value:
            f.__post_init__()
            sources = {f.tenant_id, f.card_id, f.notice_id, f.approval_id,
                       f.snapshot_id, f.case_token_id, f.operator_id, f.outbox_id, *f.membership_ids}
            self.assertEqual(len(sources), 10)
            self.assertTrue(all(sources.isdisjoint(old) for old in source_sets))
            source_sets.append(sources)
            handles.extend(id(getattr(f, name)) for name in HANDLES)
        self.assertEqual(len(handles), len(set(handles)), "fresh schedules cannot reuse handles")
        return value

    def _base(self, f):
        if any(w.thread.is_alive() for w in self.workers):
            raise ApparatusFailure("prior fresh schedule has a live worker")
        self.closed_handles = set()
        self.schedule = f.label
        self.f = f
        self._modules(f)
        self.pids = self._sessions(f)
        self.assertIs(type(f.witnessed_tenant), f.authority.WitnessedTenantV1)
        self.assertEqual(f.witnessed_tenant.tenant_id, f.tenant_id)
        self.assertEqual(os.environ.get("SPINE_PAGE_BASE_URL", f.page_base_url), f.page_base_url)
        facts = self._one(f.observer,
            "SELECT n.card_id,n.approval_id,n.state,n.expiry,n.urgency,n.safety_adjacent,"
            "n.harm_correction,a.artifact,a.rendering_hash,a.snapshot_digest,t.synthetic,t.timezone,"
            "clock_timestamp(),n.template_release,n.template_id,n.template_slots,n.instruction "
            "FROM spine.notices n JOIN spine.approvals a "
            "ON (a.tenant_id,a.approval_id)=(n.tenant_id,n.approval_id) "
            "JOIN spine.tenants t ON t.tenant_id=n.tenant_id "
            "WHERE n.tenant_id=%s AND n.notice_id=%s", (f.tenant_id, f.notice_id))
        self.assertEqual(facts[:3], (f.card_id, f.approval_id, "approved"))
        self.assertIs(type(facts[3]), datetime)
        self.assertGreater(facts[3], facts[12])
        self.assertEqual(facts[4:7], ("elevated", False, False))
        self.assertIs(facts[10], True)
        self.assertIs(type(facts[7]), dict)
        self.artifact, self.expiry, self.start_clock = facts[7], facts[3], facts[12]
        self.assertEqual(UUID(self.artifact["snapshot_id"]), f.snapshot_id)
        self.assertEqual(self.artifact["recipient_count"], 2)
        self.assertEqual([self.artifact.get(k) for k in
            ("template_release", "template_id", "template_slots", "instruction")], list(facts[13:17]))
        self.assertEqual(bytes(facts[8]), f.compose.artifact_hash(self.artifact))
        self.assertEqual(bytes(facts[9]), f.token.snapshot_commitment(f.observer,
            tenant_id=str(f.tenant_id), snapshot_id=str(f.snapshot_id)))
        self.assertEqual(self._one(f.observer,
            "SELECT approval_id,kind,digest,revoked_at FROM spine.approval_tokens "
            "WHERE tenant_id=%s AND token_id=%s", (f.tenant_id, f.case_token_id)),
            (f.approval_id, "case", facts[9], None))
        count, traces = self._one(f.observer,
            "SELECT recipient_count,inclusion_traces FROM spine.impact_snapshots "
            "WHERE tenant_id=%s AND snapshot_id=%s AND card_id=%s",
            (f.tenant_id, f.snapshot_id, f.card_id))
        self.assertEqual((count, len(traces)), (2, 2))
        reason_refs = {UUID(x) for t in traces for x in t["reason_refs"]}
        self.assertEqual(reason_refs, set(f.membership_ids))
        members = self._rows(f.observer, "SELECT member_ref,membership_id FROM spine.memberships "
            "WHERE tenant_id=%s AND membership_id=ANY(%s::uuid[]) ORDER BY member_ref",
            (f.tenant_id, list(f.membership_ids)))
        self.assertEqual(members, list(zip(f.member_refs, f.membership_ids)))
        self.assertEqual(self._rows(f.observer, "SELECT dep_id FROM spine.declared_dependencies "
            "WHERE tenant_id=%s AND dep_id=ANY(%s::uuid[])",
            (f.tenant_id, list(f.membership_ids))), [])
        self.assertEqual(self._rows(f.observer,
            "SELECT member_ref,channel,endpoint,opted_out FROM spine.member_contacts "
            "WHERE tenant_id=%s AND superseded_at IS NULL ORDER BY member_ref,channel",
            (f.tenant_id,)), [(m, "sms", f.endpoint, False) for m in f.member_refs])
        self.assertEqual(self._stop_rows(f), ())
        readiness = dict(self._rows(f.observer,
            "SELECT policy_key,value FROM spine.send_policy"))
        self.assertIs(readiness["global_send_freeze"]["frozen"], False)
        self.assertGreaterEqual(readiness["blast_radius_cap"]["cap"], 2)
        plan = f.cascade.plan_channels(urgency="elevated", safety_adjacent=False,
            harm_correction=False, channels=["sms"], tenant_timezone=facts[11],
            quiet_hours=readiness["quiet_hours"],
            cascade_window_minutes=int(readiness["fallback_cascade_window"]["minutes"]),
            now=facts[12])
        self.assertEqual(len(plan), 1)
        self.assertEqual((plan[0].channel, plan[0].deferred_until, plan[0].refused),
                         ("sms", None, False))
        freeze = self._one(f.observer, "SELECT frozen,thrown_by,reason,version FROM "
            "spine.tenant_send_freeze WHERE tenant_id=%s", (f.tenant_id,))
        self.assertIs(freeze[0], False)
        self.assertEqual(freeze[1], "act1-fixture-operator")
        self.assertTrue(freeze[2])
        self.assertGreaterEqual(freeze[3], 1)
        episodes = self._rows(f.observer, "SELECT action,actor_ref,reason FROM "
            "spine.send_freeze_episodes WHERE tenant_id=%s ORDER BY at,episode_id", (f.tenant_id,))
        self.assertEqual([x[:2] for x in episodes],
            [("frozen", "act1-fixture-operator"), ("unfrozen", "act1-fixture-operator")])
        self.assertTrue(all(x[2] for x in episodes))
        self.origin = f.first_witness.NotificationActivationSender._grant(self, f)
        self.assertEqual(self._one(f.observer,
            "SELECT state,claimant,claimed_epoch FROM spine.outbox "
            "WHERE tenant_id=%s AND outbox_id=%s", (f.tenant_id, f.outbox_id)),
            ("pending", None, None))
        before = self._capture(f, "before_mint")
        self.assertEqual(before["deliveries"], ())
        self.assertEqual(before["admissions"], ())
        self.sources = self._snapshot(f)
        attachments = self._rows(f.observer,
            "SELECT t.tgname,t.tgenabled,pg_get_triggerdef(t.oid) FROM pg_trigger t "
            "WHERE t.tgrelid='spine.channel_suppressions'::regclass AND NOT t.tgisinternal ORDER BY 1")
        self.assertTrue(attachments)
        self.assertTrue(all(enabled in ("O", "A") for _, enabled, _ in attachments))
        required = {"aa_notice_consent_before", "zz_notice_consent_after",
                    "aa_notice_consent_no_truncate"}
        self.assertEqual({name for name, enabled, _ in attachments
                          if name in required and enabled == "A"}, required)
        self._record("source_preconditions", origin=self.origin, facts=facts,
                     traces=traces, freeze=freeze, episodes=episodes, attachments=attachments,
                     sources=self.sources, schedule=f.label)
        self.adapter = f.entry.LocalSmsReceiptV1()
        self.assertEqual(self.adapter.calls, ())
        trace = self._new_trace(f, (("mint", 0),))
        worker = self._sender(f, "mint", trace, mint=True)
        trace.await_cut(("mint", 0))
        minted = self._capture(f, "mint_commit")
        self.assertEqual(minted["notice"], ("dispatching", self.expiry))
        self.assertEqual(minted["outbox"]["state"], "executed")
        self.assertEqual(len(minted["deliveries"]), 2)
        self.ids = tuple(UUID(row["delivery_id"]) for row in minted["deliveries"])
        self.minted = minted
        self._mint_seal(f, before, minted)
        self._states(f, minted, ("queued", "queued"))
        self.assertEqual(f.mint_data.info.transaction_status, 0)
        self.closed_handles.add("mint_data")
        f.mint_data.close()  # Declared synchronized coordinator close at cut760.
        self._record("declared_mint_data_close", closed=f.mint_data.closed,
                     status=int(f.mint_data.info.transaction_status), pid=self.pids["mint_data"])
        self.assertTrue(f.mint_data.closed)
        self.assertEqual(f.mint_data.info.transaction_status, f.driver.pq.TransactionStatus.UNKNOWN)
        trace.release(("mint", 0))
        worker.join()
        self._closed_refusal(f, worker, ("run_send", "_drive_queued", "owned_phase", "_idle"))
        trace.exact({("mint", 0): 1})
        self.assertEqual(self._capture(f, "stranded"), minted)
        self.assertEqual(f.mint_guard.info.transaction_status, 0)
        return minted

    def _new_trace(self, f, pauses=()):
        trace = _Trace(self, f, pauses)
        self.traces.append(trace)
        return trace

    def _sender(self, f, name, trace=None, *, mint=False, recovery=False, deferred=False):
        data = f.mint_data if mint else f.recovery_data if recovery else f.data
        guard = f.mint_guard if mint else f.recovery_guard if recovery else f.guard
        def target():
            if mint:
                return f.send.run_send(data, tenant_id=str(f.tenant_id),
                    outbox_id=str(f.outbox_id), claimant=f.claimant, adapter=self.adapter,
                    guard_conn=guard, witnessed_tenant=f.witnessed_tenant)
            if deferred:
                return f.send.release_deferred(data, tenant_id=str(f.tenant_id),
                    adapter=self.adapter, guard_conn=guard, witnessed_tenant=f.witnessed_tenant)
            return f.send.resume_send(data, tenant_id=str(f.tenant_id),
                notice_id=str(f.notice_id), adapter=self.adapter,
                guard_conn=guard, witnessed_tenant=f.witnessed_tenant)
        return _Worker(self, name, target, trace).start()

    def _closed_refusal(self, f, worker, required_frames):
        exc = worker.error
        self.assertIs(type(exc), f.authority.ActivationRefusal)
        self.assertEqual((exc.code, str(exc), exc.__cause__), ("CONTEXT_INVALID", "CONTEXT_INVALID", None))
        actual = tuple(frame.name for frame in traceback.extract_tb(exc.__traceback__))
        for name in required_frames:
            self.assertIn(name, actual)
        self.assertNotIsInstance(exc, ApparatusFailure)
        self.assertEqual(self.adapter.calls, ())
        self._record("exact_closed_context_refusal", error=_error(exc))

    def _stop_rows(self, f):
        return tuple(row[0] for row in self._rows(f.observer,
            "SELECT to_jsonb(s)::text FROM spine.channel_suppressions s "
            "WHERE tenant_id=%s AND channel='sms' AND endpoint=%s ORDER BY suppression_id",
            (f.tenant_id, f.endpoint)))


    def _locks(self, f, names):
        pids = [self.pids[n] for n in names]
        rows = self._rows(f.observer,
            "SELECT pid,locktype,mode,granted,relation::regclass::text,"
            "transactionid::text,virtualxid,page,tuple FROM pg_locks "
            "WHERE pid=ANY(%s::int[]) ORDER BY pid,locktype,mode,granted,relation,transactionid",
            (pids,))
        self._record("native_locks", owners=tuple(zip(names, pids)), rows=rows)
        return rows

    def _wait(self, f, waiter, blockers, worker):
        deadline = monotonic() + WAIT
        waiting_pid = self.pids[waiter]
        while monotonic() < deadline:
            if worker.done.is_set():
                if worker.error is not None:
                    raise worker.error
                raise AssertionError("writer/data completed before required native wait")
            actual = self._one(f.observer,
                "SELECT pg_blocking_pids(%s),clock_timestamp()", (waiting_pid,))
            found = set(actual[0])
            wanted = {self.pids[n] for n in blockers}
            if found and found <= wanted:
                rows = self._locks(f, (waiter, *blockers))
                awaited = {r[5] for r in rows if r[0] == waiting_pid
                           and r[1] == "transactionid" and not r[3]}
                held = {r[5] for r in rows if r[0] in found
                        and r[1] == "transactionid" and r[3] and r[2] == "ExclusiveLock"}
                if awaited and awaited <= held:
                    self._record("native_wait", waiter=waiter, waiter_pid=waiting_pid,
                                 blocking_pids=tuple(sorted(found)), clock=actual[1])
                    return found
            # Bounded condition polling only; elapsed time is never evidence.
            worker.done.wait(0.01)
        raise ApparatusFailure("native blocking evidence deadline exceeded")

    def _guard_retained(self, f):
        self.assertEqual(f.guard.info.transaction_status, 2)
        self.assertEqual(f.data.info.transaction_status, 0)
        activity = self._one(f.observer,
            "SELECT state,xact_start,backend_xid::text,clock_timestamp() "
            "FROM pg_stat_activity WHERE pid=%s AND datname=current_database() "
            "AND usename='spine_app'", (self.pids["guard"],))
        self.assertEqual(activity[0], "idle in transaction")
        self.assertIsNotNone(activity[1])
        locks = self._locks(f, ("guard",))
        required = {"activation.global_source_epoch", "spine.tenants", "activation.campus_control"}
        self.assertTrue(required <= {r[4] for r in locks if r[3] and r[2] == "RowShareLock"})
        self._record("retained_guard", pid=self.pids["guard"], activity=activity,
                     data_status=int(f.data.info.transaction_status),
                     guard_status=int(f.guard.info.transaction_status), calls=self.adapter.calls)

    def _rollback_owned(self, conn, owner, original=None):
        try:
            if not conn.closed and conn.info.transaction_status != 0:
                before = int(conn.info.transaction_status)
                conn.rollback()
                self._record("worker_rollback", owner=owner, before=before,
                             after=int(conn.info.transaction_status))
        except BaseException as cleanup:
            self._record("worker_cleanup_error", owner=owner, error=_error(cleanup))
            if original is not None:
                original.witness_cleanup_error = cleanup
                original.add_note("witness transaction cleanup failed: " + type(cleanup).__name__)
            else:
                raise

    def _stop_worker(self, f, *, direct=False, rollback=False, held=False):
        changed, release = Event(), Event()
        if not held:
            release.set()
        self.releases.append(release)
        def target():
            original = None
            try:
                with f.stop.cursor() as cur:
                    cur.execute("BEGIN")
                    self._record("stop_begin", pid=self.pids["stop"],
                                 status=int(f.stop.info.transaction_status), direct=direct)
                    if direct:
                        cur.execute("INSERT INTO spine.channel_suppressions "
                            "(tenant_id,channel,endpoint,suppressed,source,as_of) "
                            "VALUES (%s,'sms',%s,true,'fixture.ordering.direct',clock_timestamp())",
                            (f.tenant_id, f.endpoint))
                    else:
                        f.send.record_endpoint_suppression(cur,
                            tenant_id=str(f.tenant_id), channel="sms", endpoint=f.endpoint,
                            suppressed=True, source="fixture.ordering.helper")
                    cur.execute("SELECT to_jsonb(s)::text FROM spine.channel_suppressions s "
                        "WHERE tenant_id=%s AND channel='sms' AND endpoint=%s ORDER BY suppression_id",
                        (f.tenant_id, f.endpoint))
                    own = cur.fetchall()
                    self.assertEqual(len(own), 1)
                    self._record("stop_uncommitted", rows=own,
                                 status=int(f.stop.info.transaction_status), direct=direct)
                changed.set()
                if not release.wait(WAIT):
                    raise ApparatusFailure("STOP transaction release deadline exceeded")
                if rollback:
                    f.stop.rollback()
                else:
                    f.stop.commit()
                self._record("stop_transaction_end", rollback=rollback,
                             status=int(f.stop.info.transaction_status), pid=self.pids["stop"])
                self.assertEqual(f.stop.info.transaction_status, 0)
            except BaseException as exc:
                original = exc
                raise
            finally:
                self._rollback_owned(f.stop, "stop", original)
        worker = _Worker(self, "stop", target).start()
        return worker, changed, release

    def _revoke_worker(self, f):
        # Observe current committed revision and exact authorization identity,
        # rather than manufacture a prior/request decision.
        revision, prior = self._one(f.observer,
            "SELECT authority_revision,last_act_id FROM activation.campus_control "
            "WHERE tenant_id=%s", (f.tenant_id,))
        self.assertEqual((revision, prior), (2, self.origin[3]))
        request = f.authority.ActRequestV1(tenant_id=f.tenant_id,
            request_id=uuid4(), act_id=uuid4(), bundle_id=self.origin[2], act_kind="revoke",
            actor_operator_id=f.operator_id, expected_revision=revision, prior_act_id=prior)
        context = f.authority.CallerContextV1(tenant_id=f.tenant_id, operator_id=f.operator_id)
        def target():
            receipt = f.authority.apply_fixture_act(f.registrar, context, request)
            self._record("revoke_receipt", request=request, receipt=receipt,
                         status=int(f.registrar.info.transaction_status))
            return receipt
        return _Worker(self, "registrar", target).start(), request

    def _blocker(self, f):
        reached, release = Event(), Event()
        self.releases.append(release)
        def target():
            original = None
            try:
                with f.blocker.cursor() as cur:
                    cur.execute("BEGIN")
                    cur.execute("SELECT delivery_id FROM spine.delivery_projections "
                        "WHERE tenant_id=%s AND delivery_id=%s AND state='queued' FOR NO KEY UPDATE",
                        (f.tenant_id, self.ids[0]))
                    self.assertEqual(cur.fetchall(), [(self.ids[0],)])
                    self._record("delivery_blocker_held", delivery=self.ids[0],
                        pid=self.pids["blocker"], status=int(f.blocker.info.transaction_status))
                reached.set()
                if not release.wait(WAIT):
                    raise ApparatusFailure("delivery blocker release deadline exceeded")
                f.blocker.rollback()
                self._record("delivery_blocker_end", status=int(f.blocker.info.transaction_status))
            except BaseException as exc:
                original = exc
                raise
            finally:
                self._rollback_owned(f.blocker, "blocker", original)
        worker = _Worker(self, "blocker", target).start()
        if not reached.wait(WAIT):
            if worker.done.is_set() and worker.error is not None:
                raise worker.error
            raise ApparatusFailure("delivery blocker failed to reach actual row lock")
        return worker, release

    def _states(self, f, capture, states):
        rows = capture["deliveries"]
        self.assertEqual(len(rows), 2)
        self.assertEqual(tuple(UUID(r["delivery_id"]) for r in rows), self.ids)
        self.assertEqual(tuple(r["recipient_ref"] for r in rows), f.member_refs)
        self.assertEqual(tuple(r["state"] for r in rows), states)
        origin = tuple(str(v) if isinstance(v, UUID) else
                       "\\x" + v.hex() if isinstance(v, bytes) else v for v in self.origin)
        prepared = []
        for index, row in enumerate(rows):
            self.assertEqual((row["notice_id"], row["channel"], row["endpoint"], row["deferred_until"]),
                             (str(f.notice_id), "sms", f.endpoint, None))
            self.assertEqual(tuple(row[key] for key in ORIGIN), origin + (str(f.outbox_id),))
            self.assertEqual(tuple(row[key] for key in ("delivery_id", "page_token", *ORIGIN)),
                tuple(self.minted["deliveries"][index][key] for key in ("delivery_id", "page_token", *ORIGIN)))
            self.assertIs(type(UUID(row["page_token"])), UUID)
            if row["state"] in ("sending", "gateway_accepted"):
                self.assertEqual(row["attempt_count"], 1)
                self.assertIs(type(row["preparation_transaction_id"]), str)
                self.assertRegex(row["preparation_transaction_id"], r"^[0-9]+$")
                prepared.append(row["delivery_id"])
            else:
                self.assertEqual(row["attempt_count"], 0)
                self.assertIsNone(row["preparation_transaction_id"])
            if row["state"] == "gateway_accepted":
                self.assertEqual(row["receipt_ref"], "fixture:" + row["delivery_id"])
                self.assertIs(type(datetime.fromisoformat(row["accepted_at"])), datetime)
            else:
                self.assertIsNone(row["receipt_ref"])
                self.assertIsNone(row["accepted_at"])
            if row["state"] == "endpoint_suppressed":
                self.assertEqual(row["detail"], "opted_out")
        admissions = {r["delivery_id"]: r for r in capture["admissions"]}
        self.assertEqual(set(admissions), set(prepared))
        for admission in admissions.values():
            self.assertEqual((admission["outbox_id"], admission["observed_authority_revision"],
                              admission["provenance_class"]),
                             (str(f.outbox_id), 2, "fixture_declared"))
            self.assertIs(type(datetime.fromisoformat(admission["observed_at"])), datetime)

    def _calls(self, f, capture, entered):
        calls = self.adapter.calls
        self.assertIs(type(calls), tuple)
        self.assertEqual(tuple(c.delivery_id for c in calls), tuple(self.ids[i] for i in entered))
        for index, call in zip(entered, calls):
            self.assertIs(type(call), f.entry.LocalSmsCallV1)
            row = capture["deliveries"][index]
            admission = next(a for a in capture["admissions"] if a["delivery_id"] == str(call.delivery_id))
            expected = {
                "endpoint": f.endpoint, "body": self.artifact["rendered_body"] + "\n" +
                    f.page_base_url + "/n/" + row["page_token"],
                "client_ref": str(call.delivery_id), "tenant_id": f.tenant_id,
                "notice_id": f.notice_id, "approval_id": f.approval_id,
                "outbox_id": f.outbox_id, "bundle_id": self.origin[2],
                "authorize_act_id": self.origin[3], "origin_authority_revision": 2,
                "observed_authority_revision": 2, "source_epoch": self.origin[5],
                "global_source_epoch": self.origin[6], "bundle_digest": self.origin[7],
                "provenance_class": "fixture_declared",
            }
            for key, value in expected.items():
                self.assertEqual(getattr(call, key), value, key)
            self.assertEqual(call.entered_at.utcoffset(), timezone.utc.utcoffset(call.entered_at))
            self.assertLessEqual(datetime.fromisoformat(admission["observed_at"]), call.entered_at)
            self.assertLessEqual(call.entered_at, self._one(f.observer, "SELECT clock_timestamp()")[0])
            self.assertEqual(row["receipt_ref"], "fixture:" + str(call.delivery_id))
        self._record("immutable_calls", calls=calls)

    def _seals(self, f, capture, transitions, suppressed=()):
        baseline = {json.dumps(e, sort_keys=True) for e in self.minted["seals"]}
        new = [e for e in capture["seals"] if json.dumps(e, sort_keys=True) not in baseline]
        actual = []
        withheld = []
        origin_payload = {"origin_bundle_id": str(self.origin[2]),
            "origin_authorize_act_id": str(self.origin[3]), "origin_authority_revision": 2,
            "origin_source_epoch": self.origin[5], "origin_global_source_epoch": self.origin[6],
            "origin_bundle_digest": self.origin[7].hex(), "provenance_class": "fixture_declared"}
        for event in new:
            self.assertEqual((event["tenant_id"], event["card_id"]),
                             (str(f.tenant_id), str(f.card_id)))
            payload = event["payload"]
            self.assertEqual(payload["_actor"], {"type": "system_job", "ref": "notify.send"})
            for key, value in origin_payload.items():
                self.assertEqual(payload[key], value)
            if event["literal"] == "delivery.state_changed":
                self.assertEqual((payload["wire"], payload["channel"], payload["detail"]),
                                 ("fake", "sms", None))
                actual.append((UUID(payload["delivery_id"]), payload["from"], payload["to"]))
            elif event["literal"] == "delivery.endpoint_suppressed":
                self.assertEqual((payload["notice_id"], payload["channel"], payload["why"]),
                                 (str(f.notice_id), "sms", "opted_out"))
                withheld.append(payload["member_ref"])
            else:
                self.fail("unexpected new sender seal")
        self.assertEqual(sorted(actual), sorted(transitions))
        self.assertEqual(sorted(withheld), sorted(f.member_refs[i] for i in suppressed))
        self.assertTrue(all(e in capture["seals"] for e in self.minted["seals"]))

    def _unchanged_sources(self, f, *, stop=False, revoke=False):
        after = self._snapshot(f)
        allowed = {"suppressions"} if stop else {"control", "acts"} if revoke else set()
        for key in self.sources.keys() - allowed:
            self.assertEqual(after[key], self.sources[key], key)
        if stop:
            rows = self._rows(f.observer, "SELECT suppressed,superseded_at,source FROM "
                "spine.channel_suppressions WHERE tenant_id=%s AND channel='sms' AND endpoint=%s",
                (f.tenant_id, f.endpoint))
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0][:2], (True, None))
            self.assertIn(rows[0][2], ("fixture.ordering.helper", "fixture.ordering.direct"))
        if revoke:
            self.assertTrue(set(self.sources["acts"]) <= set(after["acts"]))
            self.assertEqual(len(after["acts"]), len(self.sources["acts"]) + 1)
            self.assertEqual(self._one(f.observer, "SELECT authority_revision,source_epoch FROM "
                "activation.campus_control WHERE tenant_id=%s", (f.tenant_id,)),
                (3, self.origin[5]))
        self._record("source_preservation", before=self.sources, after=after)

    def _idle_end(self, f):
        for label in HANDLES:
            conn = getattr(f, label)
            if conn.closed:
                self.assertIn(label, self.closed_handles)
                self.assertEqual(conn.info.transaction_status, f.driver.pq.TransactionStatus.UNKNOWN)
            else:
                self.assertIs(conn.autocommit, True)
                self.assertEqual(conn.info.transaction_status, 0, label)
                role = "spine_activation_registrar" if label == "registrar" else "spine_app"
                self.assertEqual(self._one(conn, "SELECT current_database(),current_user,"
                    "session_user,pg_backend_pid()"), (f.database, role, role, self.pids[label]))
                self.assertEqual(self._one(conn, "SELECT spine.current_tenant(),"
                    "current_setting('TimeZone'),current_setting('transaction_isolation')"),
                    (f.tenant_id, "UTC", "read committed"))
        self._record("all_handle_terminal_status",
            statuses={name: (getattr(f, name).closed,
                            int(getattr(f, name).info.transaction_status)) for name in HANDLES})

    def _trace_expected(self, states):
        result = {("guard", i + 1): 1 for i in range(2)}
        for i, state in enumerate(states):
            if state == "gateway_accepted":
                result[("prepared", i + 1)] = result[("final", i + 1)] = 1
        return result

    def _resume_success(self, f, states, *, recovery=False):
        trace = self._new_trace(f)
        result = self._sender(f, "resume", trace, recovery=recovery).successful()
        expected = {"notice_id": str(f.notice_id), "accepted": states.count("gateway_accepted"),
                    "failed": 0, "ambiguous": 0, "unroutable": 0,
                    "withheld": states.count("endpoint_suppressed")}
        self.assertEqual(result, expected)
        trace.exact(self._trace_expected(states))
        after = self._capture(f, "resume_complete")
        self._states(f, after, states)
        self.assertEqual(after["notice"], ("notice_active", self.expiry))
        return after


    def _mint_seal(self, f, before, minted):
        old = {json.dumps(e, sort_keys=True) for e in before["seals"]}
        new = [e for e in minted["seals"] if json.dumps(e, sort_keys=True) not in old]
        self.assertEqual(len(new), 1)
        event = new[0]
        self.assertEqual((event["literal"], event["tenant_id"], event["card_id"]),
                         ("notice.dispatched", str(f.tenant_id), str(f.card_id)))
        payload = event["payload"]
        self.assertEqual((payload["notice_id"], payload["signed_count"],
                          payload["recipient_count"], payload["withdrawn_count"]),
                         (str(f.notice_id), 2, 2, 0))
        self.assertEqual(payload["channels"], {"sms": {"deferred_until": None, "reason": None}})
        self.assertEqual(payload["expiry"], self.expiry.isoformat())
        self.assertEqual(payload["_actor"], {"type": "system_job", "ref": "notify.send"})
        for key, value in {
            "origin_bundle_id": str(self.origin[2]), "origin_authorize_act_id": str(self.origin[3]),
            "origin_authority_revision": 2, "origin_source_epoch": self.origin[5],
            "origin_global_source_epoch": self.origin[6],
            "origin_bundle_digest": self.origin[7].hex(), "provenance_class": "fixture_declared",
        }.items():
            self.assertEqual(payload[key], value)

    def _revoke_observed(self, f, worker, request):
        receipt = worker.successful()
        self.assertIs(type(receipt), f.authority.ActReceiptV1)
        self.assertEqual((receipt.tenant_id, receipt.bundle_id, receipt.request_id,
                          receipt.act_id, receipt.revision),
                         (f.tenant_id, self.origin[2], request.request_id, request.act_id, 3))
        self.assertEqual(self._one(f.observer,
            "SELECT act_kind,expected_revision,prior_act_id,actor_operator_id,revision "
            "FROM activation.notice_acts WHERE tenant_id=%s AND act_id=%s",
            (f.tenant_id, request.act_id)),
            ("revoke", 2, self.origin[3], f.operator_id, 3))
        self.assertEqual(self._one(f.observer,
            "SELECT authority_revision,last_act_id,source_epoch FROM activation.campus_control "
            "WHERE tenant_id=%s", (f.tenant_id,)), (3, request.act_id, self.origin[5]))
        self._record("revoke_commit_observed", receipt=receipt,
                     clock=self._one(f.observer, "SELECT clock_timestamp()")[0])

    def _stop_observed(self, f, worker, *, rollback=False):
        worker.successful()
        rows = self._stop_rows(f)
        if rollback:
            self.assertEqual(rows, ())
        else:
            self.assertEqual(len(rows), 1)
            value = json.loads(rows[0])
            self.assertEqual((value["tenant_id"], value["channel"], value["endpoint"],
                              value["suppressed"], value["superseded_at"]),
                             (str(f.tenant_id), "sms", f.endpoint, True, None))
        self._record("stop_end_observed", rollback=rollback, rows=rows,
                     clock=self._one(f.observer, "SELECT clock_timestamp()")[0])

    def _revoke_refusal(self, f, worker, *, at_row=False):
        worker.join()
        self.assertIs(type(worker.error), f.authority.ActivationRefusal)
        self.assertEqual((worker.error.code, str(worker.error)), ("REVOKED", "REVOKED"))
        frames = tuple(frame.name for frame in traceback.extract_tb(worker.error.__traceback__))
        self.assertIn("require_notice_authority", frames)
        if at_row:
            self.assertIn("_drive_queued", frames)
            self.assertIn("begin_guard", frames)
        else:
            self.assertIn("resume_send", frames)
            self.assertNotIn("_drive_queued", frames)
        self._record("exact_revoke_refusal", error=_error(worker.error), at_row=at_row)

    def test_no_writer_resume_enters_two(self):
        f, = self._fixtures()
        self._base(f)
        after = self._resume_success(f, ("gateway_accepted", "gateway_accepted"))
        self._calls(f, after, (0, 1))
        self._seals(f, after, [(d, a, b) for d in self.ids for a, b in
            (("queued", "sending"), ("sending", "gateway_accepted"))])
        self._unchanged_sources(f)
        self._idle_end(f)

    def _writer_first_stop(self, f, *, direct=False, rollback=False):
        self._base(f)
        writer, changed, release = self._stop_worker(f, direct=direct, rollback=rollback, held=True)
        if not changed.wait(WAIT):
            if writer.done.is_set() and writer.error is not None:
                raise writer.error
            raise ApparatusFailure("STOP source write not reached")
        self.assertEqual(f.stop.info.transaction_status, 2)
        self.assertEqual(self._stop_rows(f), (), "uncommitted STOP leaked to observer")
        self._locks(f, ("stop",))
        release.set()
        self._stop_observed(f, writer, rollback=rollback)
        states = ("gateway_accepted",) * 2 if rollback else ("endpoint_suppressed",) * 2
        after = self._resume_success(f, states)
        self._calls(f, after, (0, 1) if rollback else ())
        self._seals(f, after, [(d, a, b) for d in self.ids for a, b in
            (("queued", "sending"), ("sending", "gateway_accepted"))] if rollback else [],
            suppressed=() if rollback else (0, 1))
        self._unchanged_sources(f, stop=not rollback)
        self._idle_end(f)

    def test_writer_first_helper_stop(self):
        f, = self._fixtures()
        self._writer_first_stop(f)

    def test_writer_first_direct_stop(self):
        f, = self._fixtures()
        self._writer_first_stop(f, direct=True)

    def test_helper_stop_rollback(self):
        f, = self._fixtures()
        self._writer_first_stop(f, rollback=True)

    def test_writer_first_registrar_revoke(self):
        f, = self._fixtures()
        baseline = self._base(f)
        writer, request = self._revoke_worker(f)
        self._revoke_observed(f, writer, request)
        trace = self._new_trace(f)
        sender = self._sender(f, "revoked_resume", trace)
        self._revoke_refusal(f, sender)
        trace.exact({})
        self.assertEqual(self._capture(f, "writer_first_revoke_end"), baseline)
        self.assertEqual(self.adapter.calls, ())
        self._unchanged_sources(f, revoke=True)
        self._idle_end(f)

    def _entry_first(self, f, *, direct=False, revoke=False):
        self._base(f)
        late = f.label == "late"
        blocker, release_blocker = self._blocker(f)
        trace = self._new_trace(f, (("prepared", 1), ("final", 1), ("guard", 2)))
        sender = self._sender(f, "entry_first_resume", trace)
        self._wait(f, "data", ("blocker",), sender)
        self.assertEqual(f.guard.info.transaction_status, 2)
        writer = request = None
        if not late:
            if revoke:
                writer, request = self._revoke_worker(f)
                waiter = "registrar"
            else:
                writer, _, _ = self._stop_worker(f, direct=direct)
                waiter = "stop"
            self._wait(f, waiter, ("guard", "data"), writer)
            self.assertEqual(self._stop_rows(f), ())
        release_blocker.set()
        blocker.successful()
        self.assertEqual(f.blocker.info.transaction_status, 0)
        trace.await_cut(("prepared", 1))
        prepared = self._capture(f, "preparation_commit")
        self._states(f, prepared, ("sending", "queued"))
        self._calls(f, prepared, ())
        self._seals(f, prepared, [(self.ids[0], "queued", "sending")])
        self._guard_retained(f)
        if writer is not None:
            self.assertEqual(self._wait(f, waiter, ("guard",), writer), {self.pids["guard"]})
            self.assertFalse(writer.done.is_set())
        trace.release(("prepared", 1))
        trace.await_cut(("final", 1))
        final = self._capture(f, "after_final_refresh")
        self.assertEqual(final, prepared)
        self._guard_retained(f)
        self.assertEqual(self.adapter.calls, ())
        self.assertEqual(f.blocker.info.transaction_status, 0)
        if late:
            self.assertIsNone(writer)
            self._record("late_writer_start", final_cut_hit=trace.hits[("final", 1)],
                         guard_pid=self.pids["guard"], baseline=self._stop_rows(f))
            writer, _, _ = self._stop_worker(f, direct=direct)
            waiter = "stop"
        self.assertEqual(self._wait(f, waiter, ("guard",), writer), {self.pids["guard"]})
        self.assertEqual(self._stop_rows(f), ())
        self.assertEqual(self._capture(f, "writer_wait_after_final_reads"), prepared)
        trace.release(("final", 1))
        trace.await_cut(("guard", 2))
        first = self._capture(f, "first_outcome_before_second_guard")
        self._states(f, first, ("gateway_accepted", "queued"))
        self._calls(f, first, (0,))
        self._seals(f, first, [(self.ids[0], "queued", "sending"),
                              (self.ids[0], "sending", "gateway_accepted")])
        self.assertEqual(f.guard.info.transaction_status, 0)
        if revoke:
            self._revoke_observed(f, writer, request)
        else:
            self._stop_observed(f, writer)
        trace.release(("guard", 2))
        if revoke:
            self._revoke_refusal(f, sender, at_row=True)
            trace.exact({("guard", 1): 1, ("prepared", 1): 1,
                         ("final", 1): 1, ("guard", 2): 1})
            after = self._capture(f, "entry_first_revoke_end")
            self.assertEqual(after, first)
            self.assertEqual(after["notice"], ("dispatching", self.expiry))
            self._unchanged_sources(f, revoke=True)
        else:
            result = sender.successful()
            self.assertEqual(result, {"notice_id": str(f.notice_id), "accepted": 1,
                "failed": 0, "ambiguous": 0, "unroutable": 0, "withheld": 1})
            trace.exact({("guard", 1): 1, ("prepared", 1): 1,
                         ("final", 1): 1, ("guard", 2): 1})
            after = self._capture(f, "entry_first_stop_end")
            self._states(f, after, ("gateway_accepted", "endpoint_suppressed"))
            self.assertEqual(after["notice"], ("notice_active", self.expiry))
            self._seals(f, after, [(self.ids[0], "queued", "sending"),
                                  (self.ids[0], "sending", "gateway_accepted")], suppressed=(1,))
            self._unchanged_sources(f, stop=True)
        self.assertEqual(after["deliveries"][0], first["deliveries"][0])
        self.assertEqual(after["admissions"], first["admissions"])
        self._calls(f, after, (0,))
        self._idle_end(f)

    def test_entry_first_helper_stop(self):
        for f in self._fixtures():
            with self.subTest(schedule=f.label):
                try:
                    self._entry_first(f)
                finally:
                    self._schedule_cleanup()

    def test_entry_first_direct_stop(self):
        for f in self._fixtures():
            with self.subTest(schedule=f.label):
                try:
                    self._entry_first(f, direct=True)
                finally:
                    self._schedule_cleanup()

    def test_entry_first_registrar_revoke(self):
        f, = self._fixtures()
        self._entry_first(f, revoke=True)

    def test_prepared_data_loss_no_repeat(self):
        f, = self._fixtures()
        self._base(f)
        trace = self._new_trace(f, (("prepared", 1),))
        sender = self._sender(f, "prepared_loss_resume", trace)
        trace.await_cut(("prepared", 1))
        prepared = self._capture(f, "before_declared_prepared_data_close")
        self._states(f, prepared, ("sending", "queued"))
        self._seals(f, prepared, [(self.ids[0], "queued", "sending")])
        self._guard_retained(f)
        self.assertEqual(self.adapter.calls, ())
        self.closed_handles.add("data")
        f.data.close()  # Declared coordinator close while worker is paused at923.
        self.assertTrue(f.data.closed)
        self.assertEqual(f.data.info.transaction_status, f.driver.pq.TransactionStatus.UNKNOWN)
        self._record("declared_prepared_data_close", pid=self.pids["data"],
                     closed=f.data.closed, status=int(f.data.info.transaction_status))
        trace.release(("prepared", 1))
        sender.join()
        self._closed_refusal(f, sender,
            ("resume_send", "_drive_queued", "_prepared", "_committed_identity", "owned_phase", "_idle"))
        trace.exact({("guard", 1): 1, ("prepared", 1): 1})
        self.assertEqual(f.guard.info.transaction_status, 0)
        self.assertEqual(self._capture(f, "loss_preserves_preparation"), prepared)
        recovery = self._new_trace(f)
        result = self._sender(f, "fresh_resume", recovery, recovery=True).successful()
        self.assertEqual(result, {"notice_id": str(f.notice_id), "accepted": 1,
            "failed": 0, "ambiguous": 0, "unroutable": 0, "withheld": 0})
        recovery.exact({("guard", 2): 1, ("prepared", 2): 1, ("final", 2): 1})
        after = self._capture(f, "fresh_resume_only_other_id")
        self._states(f, after, ("sending", "gateway_accepted"))
        self.assertEqual(after["notice"], ("notice_active", self.expiry))
        self.assertEqual(after["deliveries"][0], prepared["deliveries"][0])
        first_admission = prepared["admissions"][0]
        self.assertIn(first_admission, after["admissions"])
        self._calls(f, after, (1,))
        self._seals(f, after, [(self.ids[0], "queued", "sending"),
                              (self.ids[1], "queued", "sending"),
                              (self.ids[1], "sending", "gateway_accepted")])
        calls = self.adapter.calls
        for ordinal in (1, 2):
            swept = self._new_trace(f)
            self.assertEqual(self._sender(f, "release_" + str(ordinal), swept,
                             recovery=True, deferred=True).successful(), [])
            swept.exact({})
            self.assertEqual(self._capture(f, "release_no_repeat_" + str(ordinal)), after)
            self.assertEqual(self.adapter.calls, calls)
        refused = self._new_trace(f)
        active = self._sender(f, "active_resume_refusal", refused, recovery=True)
        active.join()
        self.assertIs(type(active.error), ValueError)
        self.assertEqual(str(active.error),
            "resume_send is for a stranded 'dispatching' notice; " +
            repr(str(f.notice_id)) + " is 'notice_active' " +
            "\u2014 an approved notice goes through the fence, never around it")
        refused.exact({})
        self.assertEqual(self._capture(f, "active_resume_unchanged"), after)
        self.assertEqual(self.adapter.calls, calls)
        self._unchanged_sources(f)
        self._idle_end(f)


    def _schedule_cleanup(self):
        for trace in self.traces:
            trace.release_all()
        for event in self.releases:
            event.set()
        errors = []
        for worker in self.workers:
            try:
                worker.join()
            except BaseException as exc:
                errors.append(_error(exc))
        self._record("schedule_cleanup", errors=errors,
                     workers_alive=tuple(w.name for w in self.workers if w.thread.is_alive()))
        if errors:
            original = sys.exception()
            if original is not None:
                original.add_note("ordering schedule cleanup errors retained separately")
            else:
                raise ApparatusFailure("schedule cleanup failed")
