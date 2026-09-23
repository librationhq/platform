"""Disabled instrument component: finite read-only owned-PostgreSQL wait samples.

This observer does not infer database wait from wall-minus-CPU time. Only actual
catalogue wait/state and pg_blocking_pids observations are recorded. Its extra
connection/queries/CPU may perturb the run; gaps are not absence-of-wait proof.
"""
import threading
import time

import psycopg

INTERVAL_SECONDS = 0.05
DURATION_SECONDS = 60.0
SAMPLE_CAP = 1200
ROWS_PER_SAMPLE = 64
TOTAL_ROW_CAP = 32768
BLOCKER_CAP = 64
START_WAIT_SECONDS = 4.0
STOP_JOIN_SECONDS = 5.0

# Fixed metadata columns only. Never request query, application_name, usernames,
# prompts, parameters or connection strings. Current database is the disposable
# parent-owned fictional database; exclude this observer and non-client workers.
WAIT_SQL = """
SELECT pid, datid::bigint,
       (extract(epoch FROM backend_start)*1000000)::bigint,
       state, wait_event_type, wait_event,
       (extract(epoch FROM xact_start)*1000000)::bigint,
       (extract(epoch FROM query_start)*1000000)::bigint,
       (extract(epoch FROM state_change)*1000000)::bigint,
       pg_blocking_pids(pid)
FROM pg_catalog.pg_stat_activity
WHERE datid=(SELECT oid FROM pg_catalog.pg_database WHERE datname=current_database())
  AND backend_type='client backend' AND pid<>pg_backend_pid()
ORDER BY pid
LIMIT 65
"""


class WaitSampler:
    """One owned non-daemon thread/connection, bounded metadata and sticky faults."""
    def __init__(self):
        self.stop_requested = threading.Event()
        self.start_complete = threading.Event()
        self.thread = threading.Thread(target=self._run, name='fictional-pg-wait-observer', daemon=False)
        self.record = dict(samples=[], errors=[], overflow=False, duration_expired=False,
            connected=False, validated=False, closed=False, joined=False, thread_started=False,
            observer_pid=None, target_interval_seconds=INTERVAL_SECONDS,
            duration_cap_seconds=DURATION_SECONDS, sample_cap=SAMPLE_CAP,
            rows_per_sample_cap=ROWS_PER_SAMPLE, total_row_cap=TOTAL_ROW_CAP,
            blocker_cap=BLOCKER_CAP, total_rows=0,
            scope='owned fictional database client backends, observer excluded; test window only',
            read_only_account='existing fictional setup account, startup read-only, no added role/grant',
            interval_semantics='query completion plus target interval; actual timestamps retained',
            coverage='no inference about unsampled instants or later product-thread cleanup')

    def _error(self, region, exc):
        # Do not copy exception text: libpq errors can contain connection details.
        if len(self.record['errors']) < 8:
            code = getattr(exc, 'sqlstate', None)
            self.record['errors'].append(dict(region=region, type=type(exc).__name__,
                sqlstate=code if type(code) is str and len(code) == 5 else None))
        else:
            self.record['overflow'] = True

    def start(self):
        self.thread.start()
        self.record['thread_started'] = True
        if not self.start_complete.wait(START_WAIT_SECONDS):
            self.record['errors'].append(dict(region='startup', type='StartWaitExpired', sqlstate=None))
            self.stop_requested.set()
            raise RuntimeError('Read-only wait observer did not become ready in its bound.')
        if not self.record['validated'] or self.record['errors']:
            raise RuntimeError('Read-only wait observer setup failed.')

    def _run(self):
        conn = None
        self.record['thread_ident'] = threading.get_ident()
        self.record['started_at'] = time.monotonic()
        cpu_start = time.thread_time()
        try:
            # All endpoint/options fixed; this connects only to the parent-owned
            # fictional Postgres. The existing admin is needed to see waits for
            # all fixture roles, but this connection executes SELECTs only.
            conn = psycopg.connect(host='127.0.0.1', hostaddr='127.0.0.1', port=9878,
                dbname='postgres', user='postgres', password='test', connect_timeout=3,
                sslmode='disable', gssencmode='disable', autocommit=True,
                options='-c default_transaction_read_only=on -c statement_timeout=1000 '
                        '-c lock_timeout=500 -c application_name=fictional-wait-observer')
            self.record['connected'] = True
            actual = conn.execute("SELECT pg_backend_pid(), current_database(), "
                "current_setting('transaction_read_only'), current_setting('default_transaction_read_only'), "
                "current_setting('statement_timeout'), current_setting('lock_timeout'), "
                "current_setting('transaction_isolation'), current_setting('track_activities')").fetchone()
            if (not conn.autocommit or conn.info.host != '127.0.0.1' or conn.info.port != 9878
                    or conn.info.dbname != 'postgres' or actual[1:] !=
                    ('postgres', 'on', 'on', '1s', '500ms', 'read committed', 'on')
                    or type(actual[0]) is not int or actual[0] <= 0
                    or actual[0] != conn.info.backend_pid):
                raise RuntimeError('The physical read-only observer connection differs from its scope.')
            self.record.update(observer_pid=actual[0], validated=True,
                actual_autocommit=conn.autocommit, actual_read_only=True,
                actual_isolation='read committed', actual_statement_timeout_ms=1000,
                actual_lock_timeout_ms=500, actual_track_activities=True)
            self.record['sampling_started_at'] = time.monotonic()
            end = self.record['sampling_started_at'] + DURATION_SECONDS
            self.start_complete.set()
            while not self.stop_requested.is_set():
                if time.monotonic() >= end:
                    self.record['duration_expired'] = True
                    break
                if len(self.record['samples']) >= SAMPLE_CAP:
                    self.record['overflow'] = True
                    break
                before, cpu_before = time.monotonic(), time.thread_time()
                raw = conn.execute(WAIT_SQL).fetchall()
                after, cpu_after = time.monotonic(), time.thread_time()
                if (len(raw) > ROWS_PER_SAMPLE or
                        self.record['total_rows'] + len(raw) > TOTAL_ROW_CAP):
                    self.record['overflow'] = True
                    break
                rows = []
                for pid, datid, birth, state, wait_type, wait, xact, query, changed, blockers in raw:
                    numeric = (pid, datid, birth, xact, query, changed)
                    if (any(v is not None and type(v) is not int for v in numeric)
                            or type(pid) is not int or pid <= 0 or pid == actual[0]
                            or any(v is not None and (type(v) is not str or len(v) > 64)
                                   for v in (state, wait_type, wait))
                            or type(blockers) is not list or len(blockers) > BLOCKER_CAP
                            or any(type(v) is not int or v < 0 for v in blockers)):
                        raise RuntimeError('Unexpected or unbounded wait metadata.')
                    rows.append(dict(pid=pid, database_oid=datid, backend_start_epoch_us=birth,
                        state=state, wait_event_type=wait_type, wait_event=wait,
                        xact_start_epoch_us=xact, query_start_epoch_us=query,
                        state_change_epoch_us=changed, blocking_pids=blockers))
                self.record['samples'].append(dict(index=len(self.record['samples']),
                    before=before, after=after, query_wall_seconds=after-before,
                    observer_thread_cpu_seconds=cpu_after-cpu_before, rows=rows))
                self.record['total_rows'] += len(rows)
                if after >= end:
                    self.record['duration_expired'] = True
                    break
                self.stop_requested.wait(min(INTERVAL_SECONDS, max(0, end-time.monotonic())))
        except BaseException as exc:
            self._error('sampling', exc)
        finally:
            self.start_complete.set()
            try:
                if conn is not None:
                    conn.close()
                    self.record['closed'] = bool(conn.closed)
                else:
                    self.record['closed'] = True
            except BaseException as exc:
                self._error('close', exc)
            self.record['stopped_at'] = time.monotonic()
            self.record['thread_cpu_seconds'] = time.thread_time() - cpu_start

    def stop(self):
        self.record['stop_requested_at'] = time.monotonic()
        self.stop_requested.set()
        try:
            if self.thread.ident is not None:
                self.thread.join(STOP_JOIN_SECONDS)
            self.record['joined'] = not self.thread.is_alive()
        except BaseException as exc:
            self._error('join', exc)
        # This result is rechecked after the ordinary product-thread cleanup.
        return self.is_clean()

    def is_clean(self):
        return bool(self.record['thread_started'] and self.record['validated']
            and self.record['closed'] and self.record['joined'] and not self.thread.is_alive()
            and self.record['samples'] and not self.record['errors']
            and not self.record['overflow'] and not self.record['duration_expired'])
