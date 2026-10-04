"""Four finite ACT1 native-failure witnesses; external source/native setup required.

Standard-library imports only. The exact ordering helper is supplied externally.
The exact R3 helper source is externally qualified; R1 remains historical.
These four methods still require separate native support and execution.
No authored connection, credentials, discovery, retry or runtime is supplied.
"""
from datetime import datetime, timezone
import dis
from hashlib import sha256
import json
import marshal
from pathlib import Path
import sys
from threading import Event
from time import monotonic
from types import ModuleType, FunctionType
import traceback
import unittest
from uuid import UUID

HELPER_PATH = Path('/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/witnesses/act1-sender-ordering-core-2026-10-04/test_notification_activation_sender_ordering.py')
HELPER_PIN = (72037, "9ed25bef2564d43f3a3411e00302b6437c79291615457aebc288df27723df6ec")
_H = sys.modules.get("act1_sender_ordering_witness")
if not isinstance(_H, ModuleType):
    raise RuntimeError("externally supplied exact ordering helper module required")
if (Path(_H.__file__).resolve() != HELPER_PATH
        or (len(HELPER_PATH.read_bytes()), sha256(HELPER_PATH.read_bytes()).hexdigest()) != HELPER_PIN):
    raise RuntimeError("externally supplied ordering helper identity differs")
ApparatusFailure = _H.ApparatusFailure
_BOUND_TRACE, _BOUND_WORKER, _BOUND_ERROR = _H._Trace, _H._Worker, _H._error
WAIT, JOIN = _H.WAIT, _H.JOIN
SELECTORS = (
    "test_resume_blocker_control",
    "test_cancel_active_delivery_query",
    "test_guard_close_after_final_reads",
    "test_either_victim_native_deadlock",
)
LABELS = ("control", "cancel", "guard_loss", "deadlock")
HELPERS = ('setUp', 'tearDown', '_record', '_rows', '_one', '_snapshot', '_capture', '_sessions', '_modules', '_base', '_new_trace', '_sender', '_closed_refusal', '_stop_rows', '_locks', '_wait', '_guard_retained', '_rollback_owned', '_stop_worker', '_blocker', '_states', '_calls', '_seals', '_unchanged_sources', '_idle_end', '_trace_expected', '_resume_success', '_mint_seal')
DRIVER_ROOT = Path("/private/tmp/libration-act1-f2-20261004")
RECEIPT_PIN = (174090, "506e230a7d02dd409f4ccb461274184ac1971508644268c9b86e48abb2d72544")
DRIVER_SOURCE_PINS = {
    "psycopg/connection.py": (19666, "5dfacd2ef35f748c5a60c07c8bf5d6e6a2fa25438ee1794591b4a4e4e70afd7e"),
    "psycopg/_connection_base.py": (24130, "7add2044e037e5042f582c2a1436fbb5d00d41db2cea20980d6f270e5469d5e0"),
    "psycopg/errors.py": (46355, "1ffb960395cc66eb6e5f4702fbaf8f58f48db8c6a84b810c6577a8de1489f2bb"),
    "psycopg/transaction.py": (10060, "f89cce45506110593f930bc6d5111bced43b122b70266b6b4eb279bba014c8b4"),
    "psycopg/generators.py": (12702, "6edac492cd964b7ffa01220d78ede036b9f2b7715935857b0b06f2602da31c75"),
    "psycopg/_capabilities.py": (5387, "00dc9a63cc9ac76a20494f95f478b69c6aa775728b195574358bc634b7cb70c5"),
    "psycopg/pq/abc.py": (8095, "55d9619e21dbc7d550f352290326633c38a6cd278f5c68c35022a2f2e979939b"),
}


class NotificationActivationNativeFailures(unittest.TestCase):
    fixtures = {}
    evidence_by_test = {}
    setUp = _H.NotificationActivationSenderOrdering.setUp
    tearDown = _H.NotificationActivationSenderOrdering.tearDown
    _record = _H.NotificationActivationSenderOrdering._record
    _rows = _H.NotificationActivationSenderOrdering._rows
    _one = _H.NotificationActivationSenderOrdering._one
    _snapshot = _H.NotificationActivationSenderOrdering._snapshot
    _capture = _H.NotificationActivationSenderOrdering._capture
    _sessions = _H.NotificationActivationSenderOrdering._sessions
    _modules = _H.NotificationActivationSenderOrdering._modules
    _base = _H.NotificationActivationSenderOrdering._base
    _new_trace = _H.NotificationActivationSenderOrdering._new_trace
    _sender = _H.NotificationActivationSenderOrdering._sender
    _closed_refusal = _H.NotificationActivationSenderOrdering._closed_refusal
    _stop_rows = _H.NotificationActivationSenderOrdering._stop_rows
    _locks = _H.NotificationActivationSenderOrdering._locks
    _wait = _H.NotificationActivationSenderOrdering._wait
    _guard_retained = _H.NotificationActivationSenderOrdering._guard_retained
    _rollback_owned = _H.NotificationActivationSenderOrdering._rollback_owned
    _stop_worker = _H.NotificationActivationSenderOrdering._stop_worker
    _blocker = _H.NotificationActivationSenderOrdering._blocker
    _states = _H.NotificationActivationSenderOrdering._states
    _calls = _H.NotificationActivationSenderOrdering._calls
    _seals = _H.NotificationActivationSenderOrdering._seals
    _unchanged_sources = _H.NotificationActivationSenderOrdering._unchanged_sources
    _idle_end = _H.NotificationActivationSenderOrdering._idle_end
    _trace_expected = _H.NotificationActivationSenderOrdering._trace_expected
    _resume_success = _H.NotificationActivationSenderOrdering._resume_success
    _mint_seal = _H.NotificationActivationSenderOrdering._mint_seal

    def _helper_custody(self):
        if (sys.modules.get("act1_sender_ordering_witness") is not _H
                or _H._Trace is not _BOUND_TRACE or _H._Worker is not _BOUND_WORKER
                or _H._error is not _BOUND_ERROR or (_H.WAIT, _H.JOIN) != (10.0, 40.0)):
            raise ApparatusFailure("unchanged exact helper globals required")
        body = HELPER_PATH.read_bytes()
        if (len(body), sha256(body).hexdigest()) != HELPER_PIN:
            raise ApparatusFailure("frozen helper source changed")
        for name in HELPERS:
            function = type(self).__dict__[name]
            original = _H.NotificationActivationSenderOrdering.__dict__[name]
            if (function is not original or type(function) is not FunctionType
                    or function.__globals__ is not _H.__dict__
                    or Path(function.__code__.co_filename).resolve() != HELPER_PATH):
                raise ApparatusFailure("exact unchanged unbound helper required")
        self._record("helper_custody", path=str(HELPER_PATH), pin=HELPER_PIN, methods=HELPERS,
            trace_class=_BOUND_TRACE.__qualname__, worker_class=_BOUND_WORKER.__qualname__,
            inherited_trace_runtime="externally qualified ordering R3 source; four native-failure methods UNRUN")

    def _driver_custody(self, f):
        receipt_body = (DRIVER_ROOT / "acquired.json").read_bytes()
        if (len(receipt_body), sha256(receipt_body).hexdigest()) != RECEIPT_PIN:
            raise ApparatusFailure("exact cached driver receipt required")
        receipt = json.loads(receipt_body)
        received = {name: (size, digest) for name, size, digest in receipt["site"]}
        site = DRIVER_ROOT / "venv/lib/python3.14/site-packages"
        observed = {}
        for name, expected in DRIVER_SOURCE_PINS.items():
            path = site / name
            body = path.read_bytes()
            if (received.get(name) != expected
                    or (len(body), sha256(body).hexdigest()) != expected):
                raise ApparatusFailure("admitted cached public driver source differs")
            observed[name] = (str(path), *expected)
        if Path(f.driver.Connection.rollback.__code__.co_filename).resolve() != site / "psycopg/connection.py":
            raise ApparatusFailure("actual loaded driver rollback source required")
        errors = sys.modules.get("psycopg.errors")
        if (not isinstance(errors, ModuleType)
                or Path(errors.__file__).resolve() != site / "psycopg/errors.py"):
            raise ApparatusFailure("actual loaded driver error module required")
        self._record("driver_source_custody", receipt=RECEIPT_PIN, sources=observed,
            driver=f.driver.__version__, implementation=f.driver.pq.__impl__,
            runtime_libpq=f.driver.pq.version(), build_libpq=f.driver.pq.__build_version__)

    def _fixtures(self):
        self._helper_custody()
        wanted = LABELS[SELECTORS.index(self._testMethodName)]
        value = self.fixtures.get(self._testMethodName)
        if (type(value) is not tuple or len(value) != 1
                or type(value[0]) is not _H.OrderingSchedule or value[0].label != wanted):
            raise ApparatusFailure("one explicit fresh native-failure OrderingSchedule required")
        f, = value
        f.__post_init__()
        ids = {f.tenant_id, f.card_id, f.notice_id, f.approval_id, f.snapshot_id,
               f.case_token_id, f.operator_id, f.outbox_id, *f.membership_ids}
        if len(ids) != 10 or len({id(getattr(f, name)) for name in _H.HANDLES}) != 10:
            raise ApparatusFailure("fresh source IDs and ten distinct supplied handles required")
        self._modules(f)
        self._driver_custody(f)
        return value

    def _native_error(self, f, exc, expected_type, sqlstate, frames, phase, allowed_cleanup=()):
        self.assertIs(type(exc), expected_type)
        self.assertEqual(exc.sqlstate, sqlstate)
        actual = tuple((frame.filename, frame.name, frame.lineno)
                       for frame in traceback.extract_tb(exc.__traceback__))
        names = tuple(row[1] for row in actual)
        expected_files = {name:Path(f.send.__file__).resolve() for name in ("resume_send","_drive_queued")}
        expected_files.update({name:Path(f.entry.__file__).resolve() for name in
            ("owned_phase","authority_for_notice","send","acknowledge_entry","cleanup_guard")})
        expected_files["require_notice_authority"] = Path(f.authority.__file__).resolve()
        expected_files.update({name:DRIVER_ROOT/"venv/lib/python3.14/site-packages/psycopg/connection.py"
                               for name in ("rollback","wait")})
        expected_files["execute"] = Path(f.driver.Cursor.execute.__code__.co_filename).resolve()
        expected_files["target"] = Path(__file__).resolve()
        for name in frames:
            self.assertIn(name, names)
            self.assertTrue(any(Path(path).resolve()==expected_files[name] and function==name
                                for path,function,line in actual), name)
        self.assertNotIsInstance(exc, ApparatusFailure)
        self._record(phase, error=_H._error(exc), frames=actual, native=True)
        for name in ("guard_cleanup_error", "owned_phase_cleanup_error", "witness_cleanup_error"):
            if name not in allowed_cleanup:
                self.assertFalse(hasattr(exc, name), "unexpected cleanup attachment: " + name)
        return names

    def _two_entries(self, f, worker, trace, phase):
        result = worker.successful()
        self.assertEqual(result, {"notice_id":str(f.notice_id), "accepted":2, "failed":0,
                                  "ambiguous":0, "unroutable":0, "withheld":0})
        trace.exact(self._trace_expected(("gateway_accepted", "gateway_accepted")))
        after = self._capture(f, phase)
        self._states(f, after, ("gateway_accepted", "gateway_accepted"))
        self.assertEqual(after["notice"], ("notice_active", self.expiry))
        self._calls(f, after, (0,1))
        self._seals(f, after, [(delivery, a, b) for delivery in self.ids for a,b in
            (("queued","sending"),("sending","gateway_accepted"))])
        self._unchanged_sources(f)
        self._idle_end(f)
        return after

    def _active_delivery_wait(self, f, sender):
        self.assertEqual(self._wait(f, "data", ("blocker",), sender), {self.pids["blocker"]})
        self.assertEqual(f.data.info.transaction_status, f.driver.pq.TransactionStatus.ACTIVE)
        self.assertEqual(f.guard.info.transaction_status, f.driver.pq.TransactionStatus.INTRANS)
        activity = self._one(f.observer, "SELECT state,wait_event_type,wait_event,query,"
            "xact_start,backend_xid::text,clock_timestamp() FROM pg_stat_activity "
            "WHERE pid=%s AND datname=current_database() AND usename='spine_app'",
            (self.pids["data"],))
        self.assertEqual(activity[:3], ("active","Lock","transactionid"))
        self.assertTrue(activity[3].startswith(
            "SELECT recipient_ref,channel,endpoint,page_token,state FROM spine.delivery_projections "))
        self.assertTrue(activity[3].endswith("FOR NO KEY UPDATE"))
        self.assertIsNotNone(activity[4]); self.assertIsNotNone(activity[5])
        guard = self._one(f.observer, "SELECT state,xact_start,backend_xid::text,clock_timestamp() "
            "FROM pg_stat_activity WHERE pid=%s AND datname=current_database() AND usename='spine_app'",
            (self.pids["guard"],))
        self.assertEqual(guard[0], "idle in transaction"); self.assertIsNotNone(guard[1])
        locks = self._locks(f, ("data","guard","blocker"))
        required = {"activation.global_source_epoch","spine.tenants","activation.campus_control"}
        self.assertTrue(required <= {r[4] for r in locks if r[0]==self.pids["guard"]
                                     and r[3] and r[2]=="RowShareLock"})
        self.assertEqual(self.adapter.calls, ())
        # Sample only the declared worker's actual pending frame. A pending CALL
        # offset is not a line-start offset; retain both the instruction and line.
        frame = sys._current_frames().get(sender.thread.ident)
        matching = []
        while frame is not None:
            if frame.f_code is f.send._drive_queued.__code__:
                matching.append(frame)
            frame = frame.f_back
        if len(matching) != 1:
            raise ApparatusFailure("exact active delivery-query worker frame missing")
        frame = matching[0]
        self.assertIn(frame.f_lineno, (892,893,894))
        instruction = next((i for i in dis.get_instructions(frame.f_code, show_caches=True)
                            if i.offset == frame.f_lasti), None)
        if instruction is None:
            raise ApparatusFailure("pending query instruction metadata missing")
        self.assertIn(instruction.positions.lineno, (892,893,894))
        self._record("active_delivery_query_wait", data_pid=self.pids["data"],
            blocker_pid=self.pids["blocker"], guard_pid=self.pids["guard"],
            activity=activity, guard_activity=guard, locks=locks,
            worker_thread=sender.thread.ident, file=frame.f_code.co_filename,
            function=frame.f_code.co_qualname, line=frame.f_lineno, offset=frame.f_lasti,
            instruction=instruction.opname, instruction_line=instruction.positions.lineno,
            frame_object_id=id(frame), code_sha256=sha256(marshal.dumps(frame.f_code)).hexdigest())

    def _cancel_capability(self, f):
        capabilities = f.driver.Connection.cancel_safe.__globals__.get("capabilities")
        if capabilities is None:
            raise ApparatusFailure("actual pinned cancel_safe capability object missing")
        try:
            supported = capabilities.has_cancel_safe(check=True)
        except BaseException as exc:
            self._record("cancel_capability_error", error=_H._error(exc))
            raise ApparatusFailure("bounded cancel_safe native capability unavailable") from exc
        if (supported is not True or f.driver.pq.version() < 170000
                or f.driver.pq.__build_version__ < 170000):
            raise ApparatusFailure("runtime/build libpq17 bounded cancellation required")
        self._record("bounded_cancel_capability", supported=supported,
            runtime_libpq=f.driver.pq.version(), build_libpq=f.driver.pq.__build_version__,
            native_timeout_seconds=5.0, execution_registration="R209 proposal only")

    def _rollback_stop_control(self, f, phase):
        self.assertEqual(f.data.info.transaction_status, 0)
        writer, _, _ = self._stop_worker(f, rollback=True)
        writer.successful()
        rows = self._stop_rows(f)
        self.assertEqual(rows, ())
        self._record("actual_stop_rollback_observed", rows=rows,
                     clock=self._one(f.observer,"SELECT clock_timestamp()")[0])
        self.assertEqual(f.stop.info.transaction_status, 0)
        self.assertEqual(self._stop_rows(f), ())
        self._unchanged_sources(f)
        self._record(phase, stop_pid=self.pids["stop"], rolled_back=True)

    def _entry_at_final(self, f, trace):
        frames = [frame for frame in trace.frames
                  if frame.f_code is f.entry.NoticeEntryV1.acknowledge_entry.__code__]
        if len(frames) != 1:
            raise ApparatusFailure("exact first final-refresh entry frame missing")
        entry = frames[0].f_locals.get("self")
        self.assertIs(type(entry), f.entry.NoticeEntryV1)
        self.assertEqual(entry._delivery, self.ids[0])
        self.assertIs(entry._guard, f.guard); self.assertIs(entry._data, f.data)
        self.assertEqual(entry._state, "prepared")
        self._record("entry_before_guard_close", delivery=entry._delivery, state=entry._state,
            frame_object_id=id(frames[0]), line=frames[0].f_lineno, offset=frames[0].f_lasti)
        return entry

    def _no_repeat_after_guard_loss(self, f, prepared):
        trace = self._new_trace(f)
        self._record("explicit_guard_loss_recovery", data_pid=self.pids["recovery_data"],
                     guard_pid=self.pids["recovery_guard"])
        result = self._sender(f, "guard_loss_recovery", trace, recovery=True).successful()
        self.assertEqual(result, {"notice_id":str(f.notice_id), "accepted":1, "failed":0,
                                  "ambiguous":0, "unroutable":0, "withheld":0})
        trace.exact({("guard",2):1,("prepared",2):1,("final",2):1})
        after = self._capture(f, "guard_loss_only_other_id")
        self._states(f, after, ("sending","gateway_accepted"))
        self.assertEqual(after["notice"], ("notice_active", self.expiry))
        self.assertEqual(after["deliveries"][0], prepared["deliveries"][0])
        self.assertIn(prepared["admissions"][0], after["admissions"])
        self._calls(f, after, (1,))
        self._seals(f, after, [(self.ids[0],"queued","sending"),
                              (self.ids[1],"queued","sending"),
                              (self.ids[1],"sending","gateway_accepted")])
        calls = self.adapter.calls
        release = self._new_trace(f)
        self.assertEqual(self._sender(f, "guard_loss_release_empty", release,
                                     recovery=True, deferred=True).successful(), [])
        release.exact({})
        self.assertEqual(self._capture(f, "guard_loss_release_unchanged"), after)
        self.assertEqual(self.adapter.calls, calls)
        refused = self._new_trace(f)
        active = self._sender(f, "guard_loss_active_resume", refused, recovery=True)
        active.join()
        self.assertIs(type(active.error), ValueError)
        self.assertEqual(str(active.error),
            "resume_send is for a stranded 'dispatching' notice; '" + str(f.notice_id)
            + "' is 'notice_active' — an approved notice goes through the fence, never around it")
        refused.exact({})
        self._record("guard_loss_active_refusal", error=_H._error(active.error))
        self.assertEqual(self._capture(f, "guard_loss_active_unchanged"), after)
        self.assertEqual(self.adapter.calls, calls)
        self._unchanged_sources(f)
        self._idle_end(f)

    def _cycle_writer(self, f):
        changed, request_global = Event(), Event()
        self.releases.append(request_global)
        def target():
            original = None
            try:
                with f.stop.cursor() as cur:
                    cur.execute("BEGIN")
                    f.send.record_endpoint_suppression(cur, tenant_id=str(f.tenant_id),
                        channel="sms", endpoint=f.endpoint, suppressed=True,
                        source="fixture.ordering.helper")
                    cur.execute("SELECT to_jsonb(s)::text FROM spine.channel_suppressions s "
                        "WHERE tenant_id=%s AND channel='sms' AND endpoint=%s ORDER BY suppression_id",
                        (f.tenant_id,f.endpoint))
                    own = cur.fetchall()
                    self.assertEqual(len(own), 1)
                    self.assertEqual(f.stop.info.transaction_status, 2)
                    self._record("cycle_writer_tenant_held", pid=self.pids["stop"], rows=own,
                                 status=int(f.stop.info.transaction_status))
                    changed.set()
                    if not request_global.wait(WAIT):
                        raise ApparatusFailure("cycle writer global request gate missing")
                    self._record("cycle_writer_global_request", pid=self.pids["stop"])
                    try:
                        cur.execute("SELECT epoch FROM activation.global_source_epoch "
                                    "WHERE singleton=1 FOR UPDATE")
                        epoch, = cur.fetchone()
                    except sys.modules["psycopg.errors"].DeadlockDetected as exc:
                        original = exc
                        self._native_error(f,exc,sys.modules["psycopg.errors"].DeadlockDetected,
                                           "40P01",("target","execute"),"writer_deadlock_original")
                        self.assertEqual(f.stop.info.transaction_status,
                                         f.driver.pq.TransactionStatus.INERROR)
                        self._record("writer_victim_inerror", status=int(f.stop.info.transaction_status))
                        # This probe belongs only to the explicit writer victim.
                        try:
                            cur.execute("SELECT 1")
                        except sys.modules["psycopg.errors"].InFailedSqlTransaction as probe:
                            self._native_error(f,probe,sys.modules["psycopg.errors"].InFailedSqlTransaction,
                                               "25P02",("target","execute"),"writer_victim_25P02")
                        else:
                            self.fail("explicit aborted writer unexpectedly accepted SELECT1")
                        f.stop.rollback()
                        self.assertEqual(f.stop.info.transaction_status, 0)
                        self._record("writer_victim_rollback", status=int(f.stop.info.transaction_status))
                        raise
                f.stop.commit()
                self.assertEqual(f.stop.info.transaction_status, 0)
                self._record("cycle_writer_commit", epoch=epoch,
                    clock=self._one(f.stop,"SELECT clock_timestamp()")[0], pid=self.pids["stop"])
                return {"committed":True,"epoch":epoch}
            except BaseException as exc:
                if original is None: original = exc
                raise
            finally:
                self._rollback_owned(f.stop, "cycle_writer", original)
        return _H._Worker(self,"cycle_writer",target).start(), changed, request_global

    def _cycle_edges(self, f, sender, writer):
        deadline = monotonic() + WAIT
        pids = (self.pids["data"],self.pids["stop"])
        last = None
        while monotonic() < deadline:
            edges = self._rows(f.observer, "SELECT pid,pg_blocking_pids(pid),state,wait_event_type,"
                "wait_event,query,backend_xid::text,clock_timestamp() FROM pg_stat_activity "
                "WHERE pid=ANY(%s::int[]) AND datname=current_database() AND usename='spine_app' ORDER BY pid",
                (list(pids),))
            last = tuple(edges)
            by_pid = {row[0]:row for row in edges}
            if (set(by_pid)==set(pids)
                    and set(by_pid[pids[0]][1])=={pids[1]}
                    and set(by_pid[pids[1]][1])=={pids[0]}):
                locks = self._locks(f, ("data","stop"))
                def transaction_edge(waiter, holder):
                    waiting = {r[5] for r in locks if r[0]==waiter
                               and r[1]=="transactionid" and not r[3]}
                    held = {r[5] for r in locks if r[0]==holder
                            and r[1]=="transactionid" and r[3] and r[2]=="ExclusiveLock"}
                    return bool(waiting) and waiting<=held
                if transaction_edge(pids[0],pids[1]) and transaction_edge(pids[1],pids[0]):
                    self.assertTrue(all(row[2:5]==("active","Lock","transactionid") for row in edges))
                    self.assertIn("activation.read_notice_authority_v1",by_pid[pids[0]][5])
                    self.assertEqual(by_pid[pids[1]][5],
                                     "SELECT epoch FROM activation.global_source_epoch WHERE singleton=1 FOR UPDATE")
                    self.assertTrue({"activation.global_source_epoch","spine.tenants"} <=
                                    {r[4] for r in locks if r[3] and r[2]=="RowShareLock"})
                    self.assertEqual(f.guard.info.transaction_status,0)
                    self.assertEqual(self.adapter.calls,())
                    self._record("both_native_deadlock_edges", edges=edges, locks=locks,
                        data_pid=pids[0],stop_pid=pids[1],guard_status=int(f.guard.info.transaction_status))
                    return
            if sender.done.is_set() or writer.done.is_set():
                break
            sender.done.wait(0.005)
        self._record("missing_both_deadlock_edges", last_activity=last,
            sender_done=sender.done.is_set(),writer_done=writer.done.is_set())
        raise ApparatusFailure("both native cycle edges not observed; deadlock apparatus inconclusive")

    def test_resume_blocker_control(self):
        f, = self._fixtures()
        self._base(f)
        blocker, release = self._blocker(f)
        trace = self._new_trace(f, (("final",1),))
        sender = self._sender(f,"blocker_control_resume",trace)
        self._active_delivery_wait(f,sender)
        release.set();blocker.successful()
        self.assertEqual(f.blocker.info.transaction_status,0)
        trace.await_cut(("final",1))
        prepared = self._capture(f,"control_after_final_reads")
        self._states(f,prepared,("sending","queued"))
        self._seals(f,prepared,[(self.ids[0],"queued","sending")])
        self.assertEqual(self.adapter.calls,())
        self._guard_retained(f)
        trace.release(("final",1))
        self._two_entries(f,sender,trace,"control_two_entries")

    def test_cancel_active_delivery_query(self):
        f, = self._fixtures()
        self._base(f)
        self._cancel_capability(f)
        blocker, release = self._blocker(f)
        trace = self._new_trace(f)
        sender = self._sender(f,"cancel_active_resume",trace)
        self._active_delivery_wait(f,sender)
        self.assertEqual(self._capture(f,"queued_before_native_cancel"),self.minted)
        self._record("declared_cancel_safe_once", pid=self.pids["data"],
                     timeout_seconds=5.0, clock=datetime.now(timezone.utc))
        f.data.cancel_safe(timeout=5.0)  # The sole native cancellation request.
        self._record("cancel_request_returned", pid=self.pids["data"])
        sender.join()
        error_type = sys.modules["psycopg.errors"].QueryCanceled
        # contextlib restores a re-raised with-body exception's incoming
        # traceback; require its actual sender/query frames, not the generator.
        self._native_error(f,sender.error,error_type,"57014",
            ("resume_send","_drive_queued","execute"),"cancel_original_57014")
        self.assertEqual(sender.error.diag.message_primary,"canceling statement due to user request")
        trace.exact({("guard",1):1})
        self.assertEqual(f.data.info.transaction_status,0)
        self.assertEqual(f.guard.info.transaction_status,0)
        self.assertEqual(self._capture(f,"cancel_preserves_queued"),self.minted)
        self._states(f,self.minted,("queued","queued"))
        self.assertEqual(self.adapter.calls,())
        self.assertFalse(hasattr(sender.error,"guard_cleanup_error"))
        self.assertFalse(hasattr(sender.error,"owned_phase_cleanup_error"))
        release.set();blocker.successful()
        self._rollback_stop_control(f,"cancel_guard_release_rollback_control")
        self._record("explicit_cancel_recovery", data_pid=self.pids["recovery_data"],
                     guard_pid=self.pids["recovery_guard"])
        after = self._resume_success(f,("gateway_accepted","gateway_accepted"),recovery=True)
        self._calls(f,after,(0,1))
        self._seals(f,after,[(delivery,a,b) for delivery in self.ids for a,b in
            (("queued","sending"),("sending","gateway_accepted"))])
        self._unchanged_sources(f)
        self._idle_end(f)

    def test_guard_close_after_final_reads(self):
        f, = self._fixtures()
        self._base(f)
        trace = self._new_trace(f,(("final",1),))
        sender = self._sender(f,"guard_close_resume",trace)
        trace.await_cut(("final",1))
        prepared = self._capture(f,"guard_close_after_final_reads")
        self._states(f,prepared,("sending","queued"))
        self._seals(f,prepared,[(self.ids[0],"queued","sending")])
        self._guard_retained(f)
        self.assertEqual(self.adapter.calls,())
        entry = self._entry_at_final(f,trace)
        self.closed_handles.add("guard")
        f.guard.close()
        self.assertTrue(f.guard.closed)
        self.assertEqual(f.guard.info.transaction_status,f.driver.pq.TransactionStatus.UNKNOWN)
        self._record("declared_guard_close", pid=self.pids["guard"], closed=f.guard.closed,
                     status=int(f.guard.info.transaction_status))
        trace.release(("final",1));sender.join()
        native_type = sys.modules["psycopg.errors"].OperationalError
        self._native_error(f,sender.error,native_type,None,
            ("resume_send","_drive_queued","send","acknowledge_entry","rollback","wait"),
            "guard_original_rollback_failure", allowed_cleanup=("guard_cleanup_error",))
        self.assertEqual(entry._state,"failed")
        self._record("entry_failed_after_guard_close", delivery=entry._delivery,state=entry._state)
        cleanup = getattr(sender.error,"guard_cleanup_error",None)
        self.assertIsNot(cleanup,sender.error)
        self._native_error(f,cleanup,native_type,None,("cleanup_guard","rollback","wait"),
                           "separate_guard_cleanup_error")
        trace.exact({("guard",1):1,("prepared",1):1,("final",1):1})
        self.assertEqual(f.data.info.transaction_status,0)
        self.assertEqual(self.adapter.calls,())
        self.assertEqual(self._capture(f,"guard_loss_preserves_preparation"),prepared)
        self._rollback_stop_control(f,"guard_loss_release_rollback_control")
        self._no_repeat_after_guard_loss(f,prepared)

    def test_either_victim_native_deadlock(self):
        f, = self._fixtures()
        self._base(f)
        writer, changed, request_global = self._cycle_writer(f)
        if not changed.wait(WAIT):
            if writer.done.is_set() and writer.error is not None: raise writer.error
            raise ApparatusFailure("cycle writer tenant lock not reached")
        self.assertEqual(f.stop.info.transaction_status,2)
        self.assertEqual(self._stop_rows(f),())
        trace = self._new_trace(f)
        sender = self._sender(f,"native_cycle_resume",trace)
        self.assertEqual(self._wait(f,"data",("stop",),sender),{self.pids["stop"]})
        self.assertEqual(f.guard.info.transaction_status,0)
        self.assertEqual(self.adapter.calls,())
        self._record("cycle_reader_global_share_tenant_wait", locks=self._locks(f,("data","stop")),
                     guard_status=int(f.guard.info.transaction_status))
        request_global.set()
        self._cycle_edges(f,sender,writer)
        sender.join();writer.join()
        native_type = sys.modules["psycopg.errors"].DeadlockDetected
        victims = tuple(name for name,worker in (("sender",sender),("writer",writer))
                        if type(worker.error) is native_type and worker.error.sqlstate=="40P01")
        self.assertEqual(len(victims),1,"exactly one native40P01 victim required")
        victim, = victims
        self._record("actual_deadlock_victim", victim=victim,
            sender_error=None if sender.error is None else _H._error(sender.error),
            writer_error=None if writer.error is None else _H._error(writer.error),
            sender_status=int(f.data.info.transaction_status),writer_status=int(f.stop.info.transaction_status))
        if victim=="writer":
            self._native_error(f,writer.error,native_type,"40P01",("target","execute"),"writer_victim_final")
            self.assertEqual(f.stop.info.transaction_status,0)
            self.assertEqual(self._stop_rows(f),())
            self._record("deadlock_evidence_limit", sender_propagation=False,
                         earned="cycle and explicit writer victim/25P02/rollback; sender propagation remains owed")
            self._two_entries(f,sender,trace,"writer_victim_sender_survives")
        else:
            # The initial with-body native error keeps authority/query frames;
            # contextlib restores its incoming traceback across owned_phase.
            frames = self._native_error(f,sender.error,native_type,"40P01",
                ("resume_send","authority_for_notice","require_notice_authority","execute"),
                "sender_initial_authority_deadlock")
            self.assertNotIn("_send_head",frames); self.assertNotIn("_drive_queued",frames)
            self.assertEqual(f.data.info.transaction_status,0)
            self.assertEqual(f.guard.info.transaction_status,0)
            self.assertIsNone(writer.error);self.assertIs(writer.result["committed"],True)
            self.assertEqual(f.stop.info.transaction_status,0)
            trace.exact({})
            self.assertEqual(self._capture(f,"sender_victim_queued_preserved"),self.minted)
            self.assertEqual(self.adapter.calls,())
            self._unchanged_sources(f,stop=True)
            self._record("deadlock_evidence_limit", sender_propagation=True,
                         sender_probe="no25P02 probe after the service-owned rollback")
            self._record("explicit_sender_victim_recovery",data_pid=self.pids["recovery_data"],
                         guard_pid=self.pids["recovery_guard"])
            after = self._resume_success(f,("endpoint_suppressed","endpoint_suppressed"),recovery=True)
            self._calls(f,after,())
            self._seals(f,after,[],suppressed=(0,1))
            self._unchanged_sources(f,stop=True)
            self._idle_end(f)
