"""Actual normal-app mount; no substitute FastAPI application is built here."""
from __future__ import annotations
import logging
import threading
import time
from contextlib import contextmanager
from .contracts import ApparatusFailure, WAIT, JOIN, POLL
from .native_records import Connection, encoded
from .native_faults import Cut

class ApplicationLogs(logging.Handler):
    def __init__(self, records):
        super().__init__()
        self.records, self.active = records, None

    def emit(self, record):
        if self.active is not None:
            value = {"logger": record.name, "level": record.levelname,
                     "message": record.getMessage(), "created": record.created,
                     "process": record.process, "thread": record.thread}
            index = self.records.actual("logging.Handler.emit", {"logger": record.name}, value)
            self.active.entries.append(value)
            self.active.indices.append(index)

    @contextmanager
    def capture(self):
        if self.active is not None:
            raise ApparatusFailure("overlapping access/application log bracket")
        capture = LogBracket(self.records)
        self.active = capture
        try:
            yield capture
        finally:
            self.active = None

class LogBracket:
    def __init__(self, records):
        self.store, self.start = records, len(records.events)
        self.entries, self.indices = [], []
    def records(self):
        return list(self.entries)
    def receipt(self):
        if not self.entries:
            raise ApparatusFailure("actual logging bracket captured no records")
        return self.store.receipt("log-capture", self.start,
            [{"phase": "actual-application-access-log",
              "records_sha256": __import__("hashlib").sha256(
                __import__("json").dumps(self.entries,ensure_ascii=False,
                    separators=(",",":"),allow_nan=False).encode()).hexdigest(),
              "absolute_native_record_index": self.indices[-1]}])

class NormalMount:
    def __init__(self, fixture, actual_app, uvicorn, front, connection_factory,
                 host, port, cert_path, key_path):
        self.f, self.module, self.uvicorn, self.front = fixture, actual_app, uvicorn, front
        self.factory, self.host, self.port = connection_factory, host, port
        self.cert_path, self.key_path = cert_path, key_path
        self.server, self.thread, self.failure = None, None, None
        self.original_driver = actual_app.psycopg
        self.pids = {}
        self.connections = []
        self.logs = ApplicationLogs(fixture.records)
        self._patches = []
        self._boundary = None
        self._mapping_fault = None
        self._lost_commit_ack = False
        self._health_waiting = False

    def _connect(self, dsn, *, autocommit):
        if autocommit is not True:
            raise ApparatusFailure("normal app connection lost outer ownership")
        # The admitted factory validates its exact supplied DSN without reading
        # ambient config. The original normal _conn calls this actual bridge.
        connection = self.factory(dsn, "application")
        if not isinstance(connection, Connection):
            raise ApparatusFailure("native captured application handle absent")
        connection._fd1c_mapping_commit = False
        pid = connection.info.backend_pid
        def observe(sql, params):
            text=str(sql)
            if ("FROM spine.member_web_attempts" in text and
                    "attempt_id=%s" in text and params and len(params)>=2):
                self.pids[str(params[1])]=pid
                if self._boundary is not None and self._health_waiting:
                    # The fresh protected read is the real health/recovery path
                    # after a deliberately lost COMMIT acknowledgement. Kill
                    # only this captured owned receiver, using genuine SQL.
                    ended=self.f.owner.execute("SELECT pg_terminate_backend(%s)",(pid,)).fetchone()
                    if ended!=(True,):
                        raise ApparatusFailure("owned recovery backend fault was not earned")
                    self._health_waiting=False
                    self._boundary.observe("postcommit-health",backend_pid=pid,
                        actual_backend_terminated=True,prior_commit_ack_lost=True)
            if "UPDATE spine.member_web_attempts SET state='COMMITTED'" in text:
                connection._fd1c_mapping_commit=True
                if self._mapping_fault is not None:
                    self._mapping_fault.observe("new-lineage-path",backend_pid=pid,
                        constraint_name=self._mapping_fault.constraint_name,
                        actual_phase="initial-mapping-update")
        def after_transaction(error):
            if (self._mapping_fault is not None and error is not None
                    and self._mapping_fault.operation=="lineage-transaction-exit"):
                if (getattr(error,"sqlstate",None)=="23503" and
                    error.diag.constraint_name==self._mapping_fault.constraint_name):
                    self._mapping_fault.observe("transaction-exit",backend_pid=pid,
                        constraint_name=error.diag.constraint_name,original_sqlstate=error.sqlstate)
            if (error is None and connection._fd1c_mapping_commit
                    and connection.info.transaction_status.name=="IDLE"
                    and self._boundary is not None
                    and self._boundary.operation=="postcommit-health" and not self._lost_commit_ack):
                self._lost_commit_ack=True
                self._health_waiting=True
                self._boundary.observe("actual-commit-exit",backend_pid=pid,
                    actual_transaction_status="IDLE")
                raise RuntimeError("FD1C_FICTIONAL_LOST_COMMIT_ACK")
        def after_close():
            if (self._boundary is not None and self._boundary.operation=="postcommit-close"
                    and connection._fd1c_mapping_commit and connection.actual.closed):
                self._boundary.observe("postcommit-close",backend_pid=pid,actual_connection_closed=True)
                raise RuntimeError("FD1C_FICTIONAL_AFTER_ACTUAL_CLOSE")
        connection.before_execute=observe
        connection.after_transaction=after_transaction
        connection.after_close=after_close
        self.connections.append(connection)
        return connection

    def request_pid(self, attempt):
        return self.pids.get(attempt)

    def start(self):
        if self.thread is not None or self.module._member_web_context is not None:
            raise ApparatusFailure("fresh normal module/mount absent")
        # No route is replaced; install already captured real _conn/model/
        # producer. Only its driver factory namespace is observation-bound.
        class DriverNamespace:
            connect = staticmethod(self._connect)
        self.module.psycopg = DriverNamespace
        self.module.bind_member_web_context(self.f.context)
        for name in ("uvicorn.access","uvicorn.error"):
            logging.getLogger(name).addHandler(self.logs)
        config = self.uvicorn.Config(self.module.app, host=self.host, port=self.port,
            ssl_certfile=str(self.cert_path), ssl_keyfile=str(self.key_path),
            access_log=True, log_config=None)
        self.server = self.uvicorn.Server(config)
        def run():
            try:
                self.server.run()
            except BaseException as error:
                self.failure = error
        self.thread = threading.Thread(target=run, name="fd1c-owned-normal-app", daemon=True)
        self.thread.start()
        end = time.monotonic() + WAIT
        while not self.server.started:
            if self.failure is not None or not self.thread.is_alive():
                raise ApparatusFailure("actual normal app startup failed") from self.failure
            if time.monotonic() >= end:
                raise ApparatusFailure("actual normal app startup bound expired")
            time.sleep(POLL)
        return self.f.records.actual("uvicorn.Server.run.started",
            {"host": self.host,"port": self.port,"app_module": self.module.__name__},
            {"actual_started": self.server.started, "thread_alive": self.thread.is_alive()})

    def stop(self):
        host=self.f.runtime.host
        if host is not None and getattr(host,"child",None) is not None and not getattr(host,"terminal",False):
            host.stop_child(self.f.records)
        if self.server is None or self.thread is None:
            raise ApparatusFailure("no owned server handle")
        self.server.should_exit = True
        self.thread.join(JOIN)
        if self.thread.is_alive():
            raise ApparatusFailure("normal server still live; resource custody remains")
        for connection in self.connections:
            if not connection.actual.closed and connection.info.transaction_status.name != "IDLE":
                raise ApparatusFailure("normal server stopped with unclosed native transaction")
        for name in ("uvicorn.access","uvicorn.error"):
            logging.getLogger(name).removeHandler(self.logs)
        self.module.psycopg = self.original_driver
        if self.failure is not None:
            raise ApparatusFailure("original server failure retained") from self.failure
        return self.f.records.actual("uvicorn.Server.run.joined", {},
                                     {"thread_alive": self.thread.is_alive()})

    def quiesce_workers(self):
        # The concrete programme must run lifecycle transitions after request
        # actors join. It cannot use this check as an operation stop substitute.
        live = [c for c in self.connections if not c.actual.closed]
        if live:
            raise ApparatusFailure("actual request actors are still live at restore")
        if self.f.live_workers():
            raise ApparatusFailure("owned non-HTTP workers are still live at restore")

    def joined_workers(self):
        self.quiesce_workers()
        return {"request_connections_closed": len(self.connections),
                "owned_worker_handles_joined": self.f.worker_join_count()}

    def resume_workers(self):
        if self.server is None or not self.server.started or not self.thread.is_alive():
            raise ApparatusFailure("actual serving mount not available after restore")

    def restart_same_source_and_generation(self, records):
        # A fresh interpreter/module is required because normal trusted context
        # can only bind once. Do not clear/reimport an occupied normal module.
        return self.f.host.restart_normal_server(self.f, records)

    @contextmanager
    def boundary(self, kind, records):
        cut = Cut(self.f, kind)
        cut.eraser_pid = lambda: self.f.owner.info.backend_pid
        old_producer = self.module.submit_report
        old_redirect = self.front.RedirectResponse
        phase_names = {"before-producer","after-producer","after-queue-or-report",
                       "after-eligibility-lock-before-producer"}
        if kind in phase_names:
            def producer(conn, *args, **kwargs):
                if kind == "after-eligibility-lock-before-producer":
                    locked = conn.execute(
                        "SELECT EXISTS(SELECT 1 FROM pg_locks WHERE pid=pg_backend_pid() "
                        "AND locktype='transactionid' AND mode='ExclusiveLock' AND granted)").fetchone()[0]
                    # Publish the independently observed native lock predicate
                    # before the observer is allowed to inspect the reached cut.
                    cut.rendezvous(kind, conn, lock_held=locked)
                    return old_producer(conn, *args, **kwargs)
                if kind == "before-producer":
                    cut.observe(kind, backend_pid=conn.info.backend_pid)
                    raise RuntimeError("FD1C_FICTIONAL_BEFORE_PRODUCER")
                result = old_producer(conn, *args, **kwargs)
                cut.observe(kind, backend_pid=conn.info.backend_pid,
                            report_id=result.get("report_id"),overflow_id=result.get("overflow_id"))
                raise RuntimeError("FD1C_FICTIONAL_AFTER_PRODUCER")
            self.module.submit_report = producer
        elif kind == "postcommit-render":
            def redirect(*args, **kwargs):
                result = old_redirect(*args, **kwargs)
                if kwargs.get("status_code")==303:
                    cut.observe(kind, response_status=result.status_code)
                    raise RuntimeError("FD1C_FICTIONAL_POSTCOMMIT_RENDER")
                return result
            self.front.RedirectResponse = redirect
        elif kind in ("ledger-update","commit-exit"):
            # Exact native mapping constraints are reused; no fake driver error.
            selector = "check" if kind=="ledger-update" else "transaction-exit"
            with self.f.faults.real_lineage_fault(selector) as native:
                self._mapping_fault=native
                try:
                    yield native
                finally:
                    self._mapping_fault=None
            return
        elif kind in ("postcommit-health","postcommit-close"):
            self._boundary=cut
            self._lost_commit_ack=False
            self._health_waiting=False
        else:
            raise ApparatusFailure("unknown normal-app boundary selector")
        try:
            yield cut
            if not cut.steps:
                raise ApparatusFailure("selected actual callback was not reached")
        finally:
            self.module.submit_report = old_producer
            self.front.RedirectResponse = old_redirect
            self._boundary=None
            self._lost_commit_ack=False
            self._health_waiting=False
