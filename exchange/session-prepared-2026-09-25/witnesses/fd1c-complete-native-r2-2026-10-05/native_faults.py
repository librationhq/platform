"""Real native lineage faults and observation cuts for the owned fixture only."""
from __future__ import annotations
import threading
import inspect
import time
import sys
from contextlib import contextmanager
from uuid import uuid4
from .contracts import ApparatusFailure, WAIT, POLL, JOIN
from .native_records import now

class Cut:
    def __init__(self, fixture, operation):
        self.f, self.operation = fixture, operation
        self.start = len(fixture.records.events)
        self.entered, self.allowed = threading.Event(), threading.Event()
        self.values, self.steps = None, []
        self.original_fault = None

    def observe(self, phase, **values):
        event = self.f.records.actual("observation-only-product-cut", {"phase": phase}, values)
        self.steps.append({"phase": phase, "target_relation": "spine.member_web_attempts",
                           **values, "absolute_native_record_index": event})

    def rendezvous(self, phase, connection, **extra):
        # Called by the actual worker, with the real transaction already open.
        result = connection.execute("SELECT pg_backend_pid(),txid_current()").fetchone()
        self.values = {"backend_pid": result[0], "transaction_id": result[1],
                       "attempt_id": self.f.selected_attempt, "phase": phase, **extra}
        self.observe(phase, **{key:value for key,value in self.values.items() if key != "phase"})
        self.entered.set()
        if not self.allowed.wait(WAIT):
            raise ApparatusFailure("owned observation cut release missing")

    def wait(self, bound):
        if not self.entered.wait(bound) or self.values is None:
            raise ApparatusFailure("actual selected product cut was not reached")
        return dict(self.values)

    def release(self):
        self.allowed.set()

    def receipt(self):
        if not self.steps:
            raise ApparatusFailure("actual lineage cut never occurred")
        return self.f.records.receipt(self.operation, self.start, self.steps,
                                      self.f.drainer.info.backend_pid)

class BarrierCustody:
    """Exact fixture-owned partial setup ledger; no uncertain object deletion."""
    def __init__(self, faults, cut, phase):
        self.faults, self.f, self.cut, self.phase = faults, faults.f, cut, phase
        self.name = "fd1c_" + uuid4().hex
        self.key = int(uuid4().int % (2**62))
        self.relation = "intake_overflow" if phase == "delete" else "member_web_attempts"
        self.body = (" BEGIN IF " + ("OLD" if phase == "delete" else "NEW") +
            ".tenant_id='" + self.f.tenant_id + "'::uuid THEN PERFORM pg_advisory_xact_lock(" +
            str(self.key) + "); END IF; RETURN " + ("OLD" if phase == "delete" else "NEW") + "; END ")
        self.role = None
        self.blocker_pid = self.f.blocker.info.backend_pid
        self.lock_attempted = self.lock_acquired = self.lock_released = False
        self.release_attempted = False
        self.setup_attempted = self.retired = False
        self.trigger_signature = None
        self.retirement_error = None

    def catalog(self):
        functions = self.f.owner.execute(
            "SELECT p.oid,r.rolname,l.lanname,p.prorettype::regtype::text,p.pronargs,p.prosrc "
            "FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace "
            "JOIN pg_roles r ON r.oid=p.proowner JOIN pg_language l ON l.oid=p.prolang "
            "WHERE n.nspname='spine' AND p.proname=%s", (self.name,)).fetchall()
        triggers = self.f.owner.execute(
            "SELECT t.oid,t.tgfoid,n.nspname,c.relname,t.tgisinternal,pg_get_triggerdef(t.oid) "
            "FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid "
            "JOIN pg_namespace n ON n.oid=c.relnamespace WHERE t.tgname=%s",
            (self.name,)).fetchall()
        return functions, triggers

    def prepare(self):
        # Absence/owner qualification precedes every lock or DDL side effect.
        self.role = self.f.owner.execute("SELECT current_user").fetchone()[0]
        functions, triggers = self.catalog()
        if functions or triggers:
            raise ApparatusFailure("generated barrier name occupied; no adoption")
        existing_lock = self.f.blocker.execute(
            "SELECT count(*) FROM pg_locks WHERE locktype='advisory' AND pid=%s "
            "AND classid::bigint=%s AND objid::bigint=%s AND objsubid=1",
            (self.blocker_pid, self.key >> 32, self.key & 0xffffffff)).fetchone()
        if existing_lock != (0,):
            raise ApparatusFailure("generated advisory key occupied on owned blocker; no adoption")
        self.setup_attempted = True
        self.lock_attempted = True
        self.f.blocker.execute("SELECT pg_advisory_lock(%s)", (self.key,))
        self.lock_acquired = True
        # Real atomic DDL: setup SQL/capture errors inside this transaction roll back.
        # An uncertain commit or postcommit capture leaves the ledger pending.
        with self.f.owner.transaction():
            self.f.owner.execute("CREATE FUNCTION spine." + self.name +
                "() RETURNS trigger LANGUAGE plpgsql AS $$" + self.body + "$$")
            if self.phase == "delete":
                sql = ("CREATE TRIGGER " + self.name + " BEFORE DELETE ON spine.intake_overflow "
                       "FOR EACH ROW EXECUTE FUNCTION spine." + self.name + "()")
            else:
                sql = ("CREATE CONSTRAINT TRIGGER " + self.name +
                    " AFTER UPDATE ON spine.member_web_attempts DEFERRABLE INITIALLY DEFERRED "
                    "FOR EACH ROW WHEN (NEW.current_report_id IS DISTINCT FROM OLD.current_report_id "
                    "AND NEW.current_report_id IS NOT NULL) EXECUTE FUNCTION spine." + self.name + "()")
            self.f.owner.execute(sql)
        functions, triggers = self.catalog()
        if len(functions) != 1 or len(triggers) != 1:
            raise ApparatusFailure("complete native barrier setup catalog absent")
        self.trigger_signature = tuple(triggers[0])

    def release(self):
        if self.lock_released:
            self.cut.allowed.set()
            return
        if self.lock_attempted:
            if self.release_attempted:
                raise ApparatusFailure("prior uncertain advisory release; retain custody without retry")
            self.release_attempted = True
            if self.f.blocker.info.backend_pid != self.blocker_pid:
                raise ApparatusFailure("barrier blocker identity changed; retain lock custody")
            row = self.f.blocker.execute("SELECT pg_advisory_unlock(%s)", (self.key,)).fetchone()
            if row not in ((True,), (False,)) or (self.lock_acquired and row != (True,)):
                raise ApparatusFailure("owned advisory release not earned")
            # False is allowed only after an uncertain acquisition attempt, not known ownership.
        self.lock_released = True
        self.cut.allowed.set()

    def retire(self):
        if self.retired:
            return
        if self.retirement_error is not None:
            raise ApparatusFailure("prior uncertain barrier retirement retained; no automatic retry")
        if self.f.live_workers() or any(
                c.info.transaction_status.name != "IDLE"
                for c in (self.f.owner, self.f.drainer, self.f.blocker)):
            raise ApparatusFailure("barrier actors/transactions live; retain native inventory")
        self.release()
        if not self.setup_attempted:
            # No side effect was admitted; an occupied generated name is never ours.
            self.retired = True
            return
        with self.f.owner.transaction():
            functions, triggers = self.catalog()
            if functions:
                if len(functions) != 1 or tuple(functions[0][1:]) != (
                        self.role, "plpgsql", "trigger", 0, self.body):
                    raise ApparatusFailure("partial barrier function ownership/body differs; retain")
            if triggers:
                if (len(triggers) != 1 or not functions or self.trigger_signature is None
                        or tuple(triggers[0]) != self.trigger_signature
                        or triggers[0][1] != functions[0][0]
                        or tuple(triggers[0][2:5]) != ("spine", self.relation, False)):
                    raise ApparatusFailure("barrier trigger ownership/signature uncertain; retain")
                self.f.owner.execute("DROP TRIGGER " + self.name + " ON spine." + self.relation)
            if functions:
                self.f.owner.execute("DROP FUNCTION spine." + self.name + "()")
        functions, triggers = self.catalog()
        if functions or triggers:
            raise ApparatusFailure("barrier retirement catalog not empty")
        self.retired = True

class LineageCustody:
    """Atomic owned lineage DDL with exact catalog signatures and no adoption."""
    def __init__(self, faults, name, kind):
        self.f,self.name,self.kind=faults.f,name,kind
        self.signature=None
        self.setup_attempted=False
        self.retired=False
        self.retirement_attempted=False
        self.retirement_error=None

    def catalog(self):
        name=self.name
        queries=(
            ("constraints","SELECT c.oid,c.conrelid,c.confrelid,c.contype,c.condeferrable,"
             "c.condeferred,pg_get_constraintdef(c.oid) FROM pg_constraint c "
             "JOIN pg_namespace n ON n.oid=c.connamespace WHERE n.nspname='spine' AND c.conname=%s",name),
            ("tables","SELECT c.oid,r.rolname,c.relkind FROM pg_class c "
             "JOIN pg_namespace n ON n.oid=c.relnamespace JOIN pg_roles r ON r.oid=c.relowner "
             "WHERE n.nspname='spine' AND c.relname=%s",name+"_target"),
            ("functions","SELECT p.oid,r.rolname,l.lanname,p.prorettype::regtype::text,p.pronargs,p.prosrc "
             "FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace "
             "JOIN pg_roles r ON r.oid=p.proowner JOIN pg_language l ON l.oid=p.prolang "
             "WHERE n.nspname='spine' AND p.proname=%s",name),
            ("triggers","SELECT t.oid,t.tgrelid,t.tgfoid,t.tgisinternal,pg_get_triggerdef(t.oid) "
             "FROM pg_trigger t WHERE t.tgname=%s",name))
        return {key:tuple(tuple(row) for row in self.f.owner.execute(sql,(value,)).fetchall())
                for key,sql,value in queries}

    def prepare(self):
        if any(self.catalog().values()):
            raise ApparatusFailure("generated lineage object already exists; never adopt")
        self.setup_attempted=True
        name=self.name
        with self.f.owner.transaction():
            if self.kind=="check":
                self.f.owner.execute("ALTER TABLE spine.member_web_attempts ADD CONSTRAINT "+name+
                                     " CHECK (current_report_id IS NULL) NOT VALID")
            elif self.kind in {"foreign-key","transaction-exit"}:
                self.f.owner.execute("CREATE TABLE spine."+name+"_target "
                                     "(tenant_id uuid,report_id uuid,PRIMARY KEY(tenant_id,report_id))")
                self.f.owner.execute("ALTER TABLE spine.member_web_attempts ADD CONSTRAINT "+name+
                    " FOREIGN KEY (tenant_id,current_report_id) REFERENCES spine."+name+
                    "_target(tenant_id,report_id)"+
                    (" DEFERRABLE INITIALLY DEFERRED" if self.kind=="transaction-exit" else ""))
            elif self.kind=="affected-row":
                self.f.owner.execute("CREATE FUNCTION spine."+name+
                    "() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RETURN NULL; END $$")
                self.f.owner.execute("CREATE TRIGGER "+name+
                    " BEFORE UPDATE OF current_report_id ON spine.member_web_attempts "
                    "FOR EACH ROW EXECUTE FUNCTION spine."+name+"()")
            else:
                raise ApparatusFailure("lineage DDL selector is not admitted")
            signature=self.catalog()
        # Signature is published only after actual setup transaction exit.
        self.signature=signature

    def retire(self):
        if self.retired:
            return
        if self.retirement_attempted:
            raise ApparatusFailure("uncertain lineage retirement cannot be retried")
        self.retirement_attempted=True
        try:
            for worker in self.f.runtime.workers:
                if worker.is_alive():
                    worker.join(JOIN)
            if self.f.live_workers() or any(
                not c.actual.closed and c.info.transaction_status.name!="IDLE"
                for c in self.f.runtime.owned_connections):
                raise ApparatusFailure("lineage actor/transaction live; retain objects")
            with self.f.owner.transaction():
                actual=self.catalog()
                if any(actual.values()):
                    if self.signature is None or actual!=self.signature:
                        raise ApparatusFailure("lineage ownership/signature uncertain; retain")
                    name=self.name
                    if actual["tables"]:
                        self.f.owner.execute("LOCK TABLE spine."+name+"_target IN ACCESS EXCLUSIVE MODE")
                        count=self.f.owner.execute("SELECT count(*) FROM spine."+name+"_target").fetchone()
                        if count!=(0,):
                            raise ApparatusFailure("lineage target acquired unexpected rows; retain")
                    if actual["constraints"]:
                        self.f.owner.execute("ALTER TABLE spine.member_web_attempts DROP CONSTRAINT "+name)
                    if actual["triggers"]:
                        self.f.owner.execute("DROP TRIGGER "+name+" ON spine.member_web_attempts")
                    if actual["functions"]:
                        self.f.owner.execute("DROP FUNCTION spine."+name+"()")
                    if actual["tables"]:
                        self.f.owner.execute("DROP TABLE spine."+name+"_target")
            if any(self.catalog().values()):
                raise ApparatusFailure("lineage objects remain after native retirement")
            self.retired=True
        except BaseException as error:
            self.retirement_error=error
            self.f.runtime.quarantined=True
            raise

class Faults:
    def __init__(self, fixture, api, actual_app):
        self.f, self.api, self.app = fixture, api, actual_app
        self._owned = False
        self.pending_barriers = []
        self.pending_lineages = []

    @contextmanager
    def _exclusive(self):
        if self._owned or any(not b.retired for b in (*self.pending_barriers,*self.pending_lineages)):
            raise ApparatusFailure("overlapping fixture source cuts")
        self._owned = True
        try:
            yield
        finally:
            self._owned = False

    @contextmanager
    def real_lineage_fault(self, kind):
        with self._exclusive():
            cut = Cut(self.f, "lineage-" + kind)
            name = "fd1c_" + uuid4().hex
            cut.constraint_name = name
            original_link = self.f.damper.link_ordinary_receipt
            original_intake = self.f.damper.intake_report
            original_cursor = self.f.drainer.before_cursor
            original_exit = self.f.drainer.after_transaction
            custody = None
            if kind not in {"check","foreign-key","transaction-exit","affected-row","lookup","cursor-acquisition"}:
                raise ApparatusFailure("unqualified lineage fault selector")

            armed = False
            def intake(*args, **kwargs):
                nonlocal armed
                out = original_intake(*args, **kwargs)
                if (args and args[0] is self.f.drainer
                        and inspect.currentframe().f_back.f_code is self.f.damper._drain_locked.__code__):
                    armed = True
                    cut.observe("actual-intake-returned", report_id=out["report_id"],
                                card_id=out["card_id"])
                return out

            def cursor_acquisition():
                nonlocal armed
                if original_cursor is not None:
                    original_cursor()
                if armed:
                    armed = False
                    fault = RuntimeError("FD1C_FICTIONAL_LINKAGE_CURSOR_CUT")
                    cut.original_fault = fault
                    cut.observe("new-lineage-path", failed_cursor="new-linkage-acquisition",
                                helper_query_entered=False, original_fault_type=type(fault).__name__)
                    raise fault

            def link(cur, tenant, overflow, report):
                if kind == "lookup":
                    # Rename only after real intake, in the same owned native
                    # transaction. Failure rolls back the rename with the row.
                    cur.execute("ALTER TABLE spine.member_web_attempts RENAME TO " + name)
                    cut.observe("lookup-before-new-context", original_relation="spine.member_web_attempts")
                cut.observe("new-lineage-path", constraint_name=name if kind in
                            ("check", "foreign-key", "transaction-exit") else None,
                            overflow_id=str(overflow), report_id=str(report))
                return original_link(cur, tenant, overflow, report)

            def after_exit(error):
                if original_exit is not None:
                    original_exit(error)
                if (error is not None and isinstance(error,self.f.driver.Error)
                        and error.sqlstate == "23503"
                        and error.diag.constraint_name == name):
                    cut.observe("transaction-exit", constraint_name=name,
                        original_sqlstate=error.sqlstate,
                        actual_transaction_status=self.f.drainer.info.transaction_status.name)
            try:
                # Protection begins before any DDL or hook installation.
                if kind in {"check","foreign-key","transaction-exit","affected-row"}:
                    custody=LineageCustody(self,name,kind)
                    self.pending_lineages.append(custody)
                    custody.prepare()
                if kind == "transaction-exit":
                    self.f.drainer.after_transaction = after_exit
                self.f.damper.intake_report = intake
                if kind == "cursor-acquisition":
                    self.f.drainer.before_cursor = cursor_acquisition
                else:
                    self.f.damper.link_ordinary_receipt = link
                yield cut
            finally:
                primary=sys.exc_info()[1]
                self.f.damper.link_ordinary_receipt = original_link
                self.f.damper.intake_report = original_intake
                self.f.drainer.before_cursor = original_cursor
                self.f.drainer.after_transaction = original_exit
                try:
                    if custody is not None:
                        custody.retire()
                    else:
                        for worker in self.f.runtime.workers:
                            if worker.is_alive():
                                worker.join(JOIN)
                        if self.f.live_workers() or self.f.drainer.info.transaction_status.name!="IDLE":
                            self.f.runtime.quarantined=True
                            raise ApparatusFailure("lineage actors remain live; retain handles")
                except BaseException as cleanup:
                    self.f.records.error("lineage-retirement",{"kind":kind},cleanup)
                    if primary is None:
                        raise
                    try:
                        primary.witness_cleanup_error=cleanup
                    except BaseException:
                        pass

    @contextmanager
    def drain_barrier(self, phase):
        """Protect all setup, the live cut, and exact owned partial retirement."""
        if phase not in ("pre-helper", "delete", "transaction-exit"):
            raise ApparatusFailure("unqualified drain barrier phase")
        with self._exclusive():
            cut = Cut(self.f, "drain-barrier-" + phase)
            old = self.f.damper.intake_report
            custody = None
            def intake(*args, **kwargs):
                out = old(*args, **kwargs)
                if inspect.currentframe().f_back.f_code is self.f.damper._drain_locked.__code__:
                    cut.rendezvous("pre-helper", args[0])
                return out
            # The protected scope starts before hook, advisory acquisition or DDL.
            try:
                if phase == "pre-helper":
                    self.f.damper.intake_report = intake
                else:
                    custody = BarrierCustody(self, cut, phase)
                    self.pending_barriers.append(custody)
                    cut.release = custody.release
                    custody.prepare()
                    def wait_native_delete(bound):
                        deadline = time.monotonic() + bound
                        while time.monotonic() < deadline:
                            row = self.f.observer.execute(
                                "SELECT pid,backend_xid::text,wait_event_type,wait_event,"
                                "pg_blocking_pids(pid),query FROM pg_stat_activity WHERE pid=%s",
                                (self.f.drainer.info.backend_pid,)).fetchone()
                            if (row and row[2] == "Lock" and row[3] == "advisory"
                                    and self.f.blocker.info.backend_pid in row[4]
                                    and (phase != "transaction-exit" or row[5].lstrip().upper().startswith("COMMIT"))):
                                cut.values = {"backend_pid":row[0],"transaction_id":row[1],
                                    "blocking_pid":self.f.blocker.info.backend_pid,
                                    "attempt_id":self.f.selected_attempt,"phase":phase,"actual_backend_query":row[5]}
                                cut.observe(phase,**{k:v for k,v in cut.values.items() if k!="phase"})
                                cut.entered.set()
                                return dict(cut.values)
                            time.sleep(POLL)
                        raise ApparatusFailure("actual owned drain/commit advisory-block edge not earned")
                    cut.wait = wait_native_delete
                yield cut
            finally:
                primary = sys.exc_info()[1]
                failures = []
                try:
                    try:
                        cut.release()
                    except BaseException as error:
                        failures.append(error)
                    # Always try bounded joins, even if release/capture failed.
                    for worker in self.f.runtime.workers:
                        try:
                            if worker.is_alive():
                                worker.join(JOIN)
                            self.f.records.actual("threading.Thread.join",
                                {"name":worker.name,"bound":JOIN},
                                {"alive_after_join":worker.is_alive()})
                        except BaseException as error:
                            failures.append(error)
                    if self.f.live_workers() or self.f.drainer.info.transaction_status.name != "IDLE":
                        failures.append(ApparatusFailure("barrier actors/transaction remain live; retain handles/native inventory"))
                    if not failures and custody is not None:
                        try:
                            custody.retire()
                        except BaseException as error:
                            failures.append(error)
                finally:
                    self.f.damper.intake_report = old
                if failures:
                    self.f.runtime.quarantined = True
                    if custody is not None:
                        custody.retirement_error = failures[0]
                    # Safe error capture cannot replace the live original exception.
                    for error in failures:
                        self.f.records.error("owned-barrier-retirement", {"phase":phase}, error)
                    if primary is not None:
                        try:
                            primary.witness_cleanup_error = failures[0]
                            primary.witness_cleanup_errors = tuple(failures)
                        except BaseException:
                            pass
                    else:
                        raise failures[0]

    def retire_pending(self):
        # Called before fixture connection closure; unknown prior retirement never retried.
        for custody in (*self.pending_barriers,*self.pending_lineages):
            custody.retire()

    @contextmanager
    def issuer_entropy(self, *, secret):
        # Only the issuer's declared secret byte request is replaced. UUID,
        # nonce and signing-key generation remain real and independently tested.
        original = self.api.secrets.token_bytes
        used = []
        def bytes_at_issuer(size=None):
            frame = inspect.currentframe().f_back
            try:
                # Exact frozen issue() call site for the capability secret;
                # the separate nonce call at offset 28 retains actual entropy.
                if (size == 32 and frame.f_code is self.api.issue.__code__
                        and frame.f_lineno == self.api.issue.__code__.co_firstlineno + 25):
                    used.append(size)
                    return secret
                return original(size)
            finally:
                del frame
        with self._exclusive():
            self.api.secrets.token_bytes = bytes_at_issuer
            try:
                yield
                if not used:
                    raise ApparatusFailure("real issuer entropy seam was not reached")
            finally:
                self.api.secrets.token_bytes = original

    def poison_queued_payload(self, overflow):
        start = len(self.f.records.events)
        self.f.owner.execute("UPDATE spine.intake_overflow SET payload="
            "jsonb_set(payload,'{verification_tier}','\"invalid-fictional-tier\"'::jsonb) "
            "WHERE tenant_id=%s AND overflow_id=%s", (self.f.tenant_id, overflow))
        return self.f.records.receipt("poison_queued_payload", start,
            [{"phase": "actual-prehook-payload-fault",
              "absolute_native_record_index": self.f.owner.last_event}],
            self.f.owner.info.backend_pid)

    @contextmanager
    def world_lock(self):
        # Actual SQLSTATE55P03 is raised by PostgreSQL, not constructed here.
        self.f.drainer.execute("SELECT set_config('lock_timeout',%s,false)", (str(int(WAIT * 1000)) + "ms",))
        with self.f.blocker.transaction():
            self.f.blocker.execute("LOCK TABLE spine.intake_overflow IN ACCESS EXCLUSIVE MODE")
            try:
                yield self.f.blocker.info
            finally:
                if self.f.drainer.info.transaction_status.name != "IDLE":
                    raise ApparatusFailure("WORLD worker still live during lock retirement")
        self.f.drainer.execute("SET lock_timeout='0'")

    @contextmanager
    def commit_boundary(self, kind):
        # These source-defined cuts must be joined to the final normal module
        # callbacks before execution. Missing actual callback is setup failure.
        with self.f.server.boundary(kind, self.f.records) as cut:
            yield cut
