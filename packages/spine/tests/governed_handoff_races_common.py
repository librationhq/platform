"""Shared fixtures, constants, connection apparatus, and non-TestCase helpers
for governed handoff race tests.

Non-test module (not discovered by unittest's `test*.py` glob) so split
`test_governed_handoff_races*.py` modules share identical apparatus without
importing `unittest.TestCase` subclasses across test modules.
"""
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
from contextlib import closing, contextmanager
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import psycopg
from psycopg.conninfo import make_conninfo

from packages.spine.tests import db_util
from packages.spine.tests import governed_handoff_common as gh


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode()


FAKE_LOG = "packages.spine.triage.handoff_fake"


NOT_ENROLLED = f"WARNING:{FAKE_LOG}:fixture file is not the enrolled store"


NO_ENROLLMENT = f"WARNING:{FAKE_LOG}:fixture enrollment unavailable"


def fresh_folder(case, prefix="fictional-handoff-enrollment-"):
    folder = tempfile.TemporaryDirectory(prefix=prefix)
    case.addCleanup(folder.cleanup)
    return Path(folder.name).resolve()


def enrollment_record(case, store_uuid, path, identity=None, **changed):
    """A hand-written canonical enrollment naming `path` and its own lstat
    identity unless `identity` (device, inode) is given."""
    import os
    named = os.lstat(path)
    device, inode = identity or (named.st_dev, named.st_ino)
    record = Path(fresh_folder(case)) / "enrollment.json"
    record.write_bytes(encoded({
        "schema": "emergency-handoff-enrollment/v1", "store_uuid": store_uuid,
        "path": str(path), "device": device, "inode": inode, **changed}))
    return record


def enrolled_fake(path, store_uuid, enrollment):
    from packages.spine.triage.handoff_fake import GovernedHandoffFake
    return GovernedHandoffFake(path, store_uuid=store_uuid, enrollment=enrollment)


def same_uuid_store(case, store_uuid):
    """A fresh, lawfully enrolled store in its own folder that carries an
    existing store's UUID: setup's minting patched, as nothing else can."""
    from unittest import mock
    from packages.spine.triage import handoff_fake
    with mock.patch.object(handoff_fake, "_new_store_uuid", return_value=store_uuid):
        path, made = handoff_fake.initialize_fake_store(
            fresh_folder(case, "fictional-handoff-"),
            enrollment=fresh_folder(case) / "enrollment.json")
    case.assertEqual(made, store_uuid)
    return path


def swap_in(case, path, aside, substitute):
    """Rename the store at `path` to `aside` (kept alive, so its inode is
    never reused) and `substitute` onto `path`; no -wal or -shm may lie
    beside either end of either rename."""
    import os
    for end in (path, aside, substitute):
        for suffix in ("-wal", "-shm"):
            case.assertFalse(os.path.lexists(f"{end}{suffix}"), f"{end}{suffix}")
    os.rename(path, aside)
    os.rename(substitute, path)


SIBLINGS = ("-journal", "-wal", "-shm")


def captured_wal(case, store_uuid, schema_source):
    """#539: the bytes of a log the enrolled store never wrote: the -wal of a
    fresh store carrying `store_uuid` and the schema of a COPY of
    `schema_source`, its whole content in that -wal (copied while its
    connection was open), in a folder of this test's own."""
    import shutil
    folder = fresh_folder(case, "fictional-substitute-")
    source = folder / "schema-source.sqlite3"
    shutil.copyfile(schema_source, source)
    with closing(sqlite3.connect(source)) as conn:
        schema = [r[0] for r in conn.execute(
            "SELECT sql FROM sqlite_master WHERE sql IS NOT NULL ORDER BY rowid")]
    made = folder / "made.sqlite3"
    conn = sqlite3.connect(made, isolation_level=None)
    try:
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("BEGIN IMMEDIATE")
        for statement in schema:
            conn.execute(statement)
        conn.execute("INSERT INTO store VALUES (1,1,?,?)", (store_uuid, b"[]"))
        conn.execute("COMMIT")
        return Path(f"{made}-wal").read_bytes()
    finally:
        conn.close()


def kept_warnings(case):
    """The fake's warnings from now on, as a list this test reads."""
    import logging
    kept, handler = [], logging.Handler()
    handler.emit = lambda record: kept.append(record.getMessage())
    logger = logging.getLogger(FAKE_LOG)
    logger.addHandler(handler)
    case.addCleanup(logger.removeHandler, handler)
    return kept


def store_rows(path):
    """Every row of a store file; `mode=rw` never creates a missing file."""
    with closing(sqlite3.connect(Path(path).as_uri() + "?mode=rw", uri=True)) as conn:
        return {name: conn.execute(f"SELECT * FROM {name}").fetchall()
                for name in ("receipts", "calls", "store")}


class CutCCursor(psycopg.Cursor):
    """Apparatus: records each statement's text on its connection and runs an
    optional hook before sending it (a pause, never a change to the SQL)."""
    def execute(self, query, params=None, **kwargs):
        text = query if isinstance(query, str) else str(query)
        self.connection.cutc_seen.append(text)
        if self.connection.cutc_before_statement:
            self.connection.cutc_before_statement(text)
        return super().execute(query, params, **kwargs)


class CutCWatch(psycopg.Connection):
    """Apparatus: a real psycopg connection that watches its own transaction
    boundaries (psycopg sends BEGIN/COMMIT through `_exec_command`).

    `cutc_before_begin()` runs before a top-level BEGIN is sent — a pause
    point where this connection holds no lock. `cutc_at_commit(seen)` sees the
    statements of the transaction being committed and returns None (forward
    it), 'exit' (the process dies before COMMIT is sent: F3), or 'lose_ack'
    (COMMIT is sent and its result read, then the socket is closed and the
    caller gets a connection error: the acknowledgment is lost, U8 / F8).
    """
    # ponytail: rides psycopg's private `_exec_command` (3.3.4, the version CI
    # pins). If an upgrade renames it, no hook fires, the child finishes its
    # fence normally and the witness fails loudly on its expected state; the
    # upgrade path is a local TCP relay that withholds the COMMIT reply.
    cutc_before_statement = cutc_before_begin = cutc_at_commit = None

    def _exec_command(self, command, result_format=psycopg.pq.Format.TEXT):
        raw = command if isinstance(command, bytes) else b''
        if raw.startswith(b'BEGIN'):
            if self.cutc_before_begin:
                self.cutc_before_begin()
            self.cutc_seen = []
        elif raw == b'COMMIT' and self.cutc_at_commit:
            verdict = self.cutc_at_commit(self.cutc_seen)
            if verdict == 'exit':
                os._exit(31)
            if verdict == 'lose_ack':
                yield from super()._exec_command(command, result_format)
                self.pgconn.finish()
                raise psycopg.OperationalError('fictional acknowledgment loss after COMMIT was sent')
        return (yield from super()._exec_command(command, result_format))


def cutc_watch(dsn, tenant, **hooks):
    conn = CutCWatch.connect(dsn, autocommit=True)
    conn.cursor_factory = CutCCursor
    conn.cutc_seen = []
    for name, hook in hooks.items():
        setattr(conn, 'cutc_' + name, hook)
    conn.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
    return conn


def cutc_app(tenant, **hooks):
    """A session-level spine_app connection (plan v2 A8), B's own idiom."""
    return cutc_watch(make_conninfo(db_util.DSN, options='-c role=spine_app'), tenant, **hooks)


@contextmanager
def cutc_barrier(act):
    """Apparatus: the performer's C.1 call of B's `load_authority` — the one
    call between B's acknowledged intent and the fence (plan v2 §3.5) — runs
    `act` once, first. Patched on `packages.spine.triage.handoff`, the plan's
    performer module (§7 row 2); on B no beat calls it, so it never fires."""
    # ponytail: patches the module global the plan's performer calls (§7 row
    # 2). A performer that binds load_authority under another name never
    # meets the barrier, and the witness fails at its first assertion; patch
    # that name instead.
    from packages.spine.triage import handoff
    real, fired = handoff.load_authority, []

    def load_authority(*args, **kwargs):
        if not fired:
            fired.append(True)
            act()
        return real(*args, **kwargs)
    with patch.object(handoff, 'load_authority', load_authority):
        yield fired


_CUTC_INTENT = re.compile(r'INSERT\s+INTO\s+spine\.emergency_handoff_permits', re.I)


CUTC_CHILD = ('import sys; from packages.spine.tests.test_governed_handoff_races import cutc_child_main; '
              'sys.exit(cutc_child_main(sys.argv[1]))')


def cutc_child_main(spec):
    """The CHILD of the process-death witnesses: apparatus, never a test."""
    import logging
    args = json.loads(spec)
    cutc_record_sessions(args['sessions'])
    from packages.spine import worker
    from packages.spine.triage.handoff_fake import GovernedHandoffFake
    logging.basicConfig(level=logging.WARNING, stream=sys.stderr)
    mode, real_accept = args['mode'], GovernedHandoffFake.accept
    if mode == 'exit_at_lookup':
        GovernedHandoffFake.lookup = lambda self, **kw: os._exit(32)
    elif mode == 'exit_before_accept':
        GovernedHandoffFake.accept = lambda self, request, *, entry: os._exit(33)
    elif mode == 'exit_after_accept':
        def accept(self, request, *, entry):
            real_accept(self, request, entry=entry)
            os._exit(23)
        GovernedHandoffFake.accept = accept
    elif mode == 'exit_at_fake_commit':
        # #539: the child dies as the fake's own COMMIT returns, before its
        # SQLite connection is closed.
        real_connect = sqlite3.connect

        class Dying(sqlite3.Connection):
            def execute(self, sql, *params):
                done = super().execute(sql, *params)
                if sql == 'COMMIT':
                    os._exit(23)
                return done
        sqlite3.connect = lambda *a, **k: real_connect(*a, factory=Dying, **k)
    elif mode == 'slow_accept':
        def accept(self, request, *, entry):
            Path(args['marker']).write_text('inside the callback')
            # #912: held inside the live callback until the PARENT releases it
            # (after its D met this open fence), never for a fixed time; the
            # lease therefore expires during the callback by construction.
            released, deadline = Path(args['release']), time.monotonic() + 90
            while not released.exists():
                if time.monotonic() > deadline:
                    raise RuntimeError('bound reached: the parent never released the live callback in 90 s')
                time.sleep(0.05)
            return real_accept(self, request, entry=entry)
        GovernedHandoffFake.accept = accept
    elif mode == 'lock_staging_then_accept':
        from packages.spine.triage import handoff
        holders, real_enter = [], handoff._enter

        def accept(self, request, *, entry):
            holder = psycopg.connect(args['dsn'])  # not autocommit: the lock lasts until close
            holder.execute('LOCK TABLE spine.event_staging IN SHARE MODE')
            holders.append(holder)
            return real_accept(self, request, entry=entry)

        def enter(*a, **k):
            # door 4659 A10's named release, tied to the fence (#912), not to
            # a 1.5-s timer: the lock spans the whole fence, so its outcome
            # write always meets it, and it is gone before any later organ
            # (the fold) needs event_staging. `_dispatch` calls this module
            # global, so the wrap is the one it calls.
            try:
                return real_enter(*a, **k)
            finally:
                while holders:
                    holders.pop().close()
        GovernedHandoffFake.accept = accept
        handoff._enter = enter
    if mode in ('ack_lost_intent', 'exit_before_intent_commit'):
        verdict = 'exit' if mode == 'exit_before_intent_commit' else 'lose_ack'
        conn = cutc_watch(args['dsn'], args['tenant'], at_commit=lambda seen:
                          verdict if any(_CUTC_INTENT.search(s) for s in seen) else None)
    elif mode == 'ack_lost_outcome':
        conn = cutc_watch(args['dsn'], args['tenant'], at_commit=lambda seen:
                          'lose_ack' if any('eh_validate_entry' in s for s in seen) else None)
    else:
        conn = worker._connect(args['dsn'], args['tenant'])
    fake = GovernedHandoffFake(Path(args['path']), store_uuid=args['store_uuid'],
                               enrollment=Path(args['enrollment']))
    beats = []
    try:
        beats.append(worker.beat(conn, tenant_id=args['tenant'], adapter=fake, claimant='fictional-cutc-child'))
    except psycopg.OperationalError as exc:
        beats.append({'world': f'{type(exc).__name__}: {exc}'})
        again = worker._connect(args['dsn'], args['tenant'])  # plan v2: reconnect, then beat again
        beats.append(worker.beat(again, tenant_id=args['tenant'], adapter=fake, claimant='fictional-cutc-child'))
        again.close()
    print('CUTC_CHILD_BEATS ' + json.dumps(beats, default=str), flush=True)
    return 0


_CUTC_SESSIONS_LOCK = threading.Lock()


def cutc_record_sessions(path):
    """In the CHILD only (#912, #1190): every psycopg connection constructed
    here (through `psycopg.connect`, a `connect` bound by name at import,
    `Connection.connect`, `AsyncConnection.connect`, a `Connection` subclass
    such as `CutCWatch`, a pool, or `Connection(pgconn)`) appends to `path`
    its server identity, (pid, backend_start), at once inside
    `BaseConnection.__init__`, so the file outlives a child that dies. That
    pair is the server's own: no session can rename it, and a reused pid does
    not share its start. Read with libpq's own exec, so no connection's
    transaction state changes."""
    real = getattr(psycopg.BaseConnection.__init__, '_cutc_real', psycopg.BaseConnection.__init__)

    def init(self, pgconn, *args, **kwargs):
        real(self, pgconn, *args, **kwargs)
        row = self.pgconn.exec_(b'SELECT pid, backend_start::text FROM pg_stat_activity WHERE pid = pg_backend_pid()')
        if row.status != psycopg.pq.ExecStatus.TUPLES_OK or row.ntuples != 1:
            raise RuntimeError(f'cutc_record_sessions: failed to read session identity: {row.status} {row.error_message}')
        data = (json.dumps([int(row.get_value(0, 0)), row.get_value(0, 1).decode()]) + '\n').encode()
        with _CUTC_SESSIONS_LOCK:
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
            try:
                view = memoryview(data)
                while view:
                    view = view[os.write(fd, view):]
            finally:
                os.close(fd)
    init._cutc_real = real
    psycopg.BaseConnection.__init__ = init


def cutc_child_sessions(path):
    """The distinct (pid, backend_start) of every session the child opened."""
    path = Path(path)
    if not path.exists():
        return []
    return list(dict.fromkeys(tuple(json.loads(line)) for line in path.read_text().splitlines() if line.strip()))


def cutc_fence_sessions(rows):
    """The rows of C-W14's child-session snapshot that are idle in transaction
    holding the fence's PRE lock."""
    return [row for row in rows if row == ('idle in transaction', True)]


def cutc_child_spec(path, fake, mode, sessions, **extra):
    """The child records its sessions' server identities in `sessions`."""
    return json.dumps({'mode': mode, 'dsn': db_util.DSN, 'tenant': db_util.TENANT, 'path': str(path),
                       'store_uuid': fake.store_uuid, 'enrollment': str(fake.enrollment),
                       'sessions': str(sessions), **extra})


def cutc_sessions_ended(case, sessions, bound=15):
    """#912 (the #902 shape): wait, bounded, until none of the child's
    `sessions` (pid, backend_start) is left in pg_stat_activity, so a dead
    child's transaction is rolled back and its locks are gone before the
    parent's next statement. A bounded wait for a state to become true, on
    the database's own view (`_session_gone`'s). Its breach is a FAIL like
    every bound in this module, naming what was still there."""
    pids, starts = [p for p, _ in sessions], [s for _, s in sessions]
    deadline = time.monotonic() + bound
    while True:
        left = case.conn.execute(
            'SELECT a.pid, a.state, a.xact_start, a.wait_event_type, left(a.query, 80) FROM pg_stat_activity a '
            'JOIN unnest(%s::int[], %s::timestamptz[]) s(pid, started) ON a.pid = s.pid AND a.backend_start = s.started',
            (pids, starts)).fetchall()
        if not left:
            return
        if time.monotonic() > deadline:
            case.fail(f"bound reached: a dead child's server sessions were still there {bound} s after it exited "
                      f'(pid, state, transaction start, wait, statement): {left}; a session that outlives its '
                      'process keeps its transaction and its locks')
        time.sleep(0.05)


def cutc_child(case, path, fake, mode):
    """One child to completion; `subprocess.run` reaps it, and a timeout kills,
    reaps and fails. Returns once the child's server sessions have ended."""
    folder = tempfile.TemporaryDirectory(prefix='fictional-cutc-sessions-')
    case.addCleanup(folder.cleanup)
    sessions = Path(folder.name) / 'sessions'
    try:
        done = subprocess.run([sys.executable, '-B', '-c', CUTC_CHILD, cutc_child_spec(path, fake, mode, sessions)],
                              cwd=db_util.REPO, capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired as exc:
        case.fail(f'bound reached: the {mode} child did not finish in 120 s ({exc})')
    cutc_sessions_ended(case, cutc_child_sessions(sessions))
    return done


def cutc_child_beats(stdout):
    lines = [l for l in (stdout or '').splitlines() if l.startswith('CUTC_CHILD_BEATS ')]
    return json.loads(lines[-1].split(' ', 1)[1]) if lines else []


def cutc_reap(proc):
    if proc.poll() is None:
        proc.kill()
    proc.wait(timeout=30)


CUTC_NOT_FICTIONAL ='HandoffRefused: This handoff unit serves the fictional enclosure only.'


class CutCUnsentCommit(psycopg.Connection):
    """Apparatus (R6): the COMMIT of the first transaction whose statements
    satisfy `cutc_withhold(seen)` is NEVER sent; a no-sqlstate
    `OperationalError` is raised in its place, so the connection stays open
    and in a transaction (libpq INTRANS) — the state door 4678 A3 names.
    Every other command is forwarded. Rides psycopg's private
    `_exec_command` exactly as `CutCWatch` does (3.3.4)."""
    cutc_before_statement = cutc_withhold = None
    fired = False

    def _exec_command(self, command, result_format=psycopg.pq.Format.TEXT):
        raw = command if isinstance(command, bytes) else b''
        if raw.startswith(b'BEGIN'):
            self.cutc_seen = []
        elif raw == b'COMMIT' and not self.fired and self.cutc_withhold(self.cutc_seen):
            self.fired = True
            raise psycopg.OperationalError('fictional COMMIT never sent; the connection stays open')
        return (yield from super()._exec_command(command, result_format))


class E27Locker(psycopg.Connection):
    """Apparatus (#912): the E27 races' locker connection. With
    `e27_defer_from` set, its `E27Deferring` cursors bind and keep, unsent,
    every statement from the first one that starts with it."""
    e27_defer_from = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.e27_deferred = []


class E27Deferring(psycopg.ClientCursor):
    """Apparatus (#912): binds client-side, so a batch of statements goes to
    the server as one simple query; defers as `E27Locker` says (a deferred
    statement is the caller's own text and parameters, bound, never changed)."""
    def execute(self, query, params=None, **kwargs):
        conn = self.connection
        text = query if isinstance(query, str) else str(query)
        if conn.e27_defer_from and (conn.e27_deferred or text.startswith(conn.e27_defer_from)):
            conn.e27_deferred.append(self.mogrify(query, params))
            return self
        return super().execute(query, params, **kwargs)


class CutCLiveAckLoss(psycopg.Connection):
    """Apparatus (Decision A5's committed half on a live connection): the
    COMMIT of the first transaction whose statements satisfy
    `cutc_lose(seen)` IS sent and its result read — the server committed —
    then a no-sqlstate `OperationalError` is raised while the connection
    stays OPEN and IDLE. The opposite of `CutCUnsentCommit`, which never
    sends it, and of `CutCWatch`'s 'lose_ack', which closes the socket.
    Rides psycopg's private `_exec_command` exactly as `CutCWatch` does."""
    cutc_before_statement = cutc_lose = None
    fired = False

    def _exec_command(self, command, result_format=psycopg.pq.Format.TEXT):
        raw = command if isinstance(command, bytes) else b''
        if raw.startswith(b'BEGIN'):
            self.cutc_seen = []
        elif raw == b'COMMIT' and not self.fired and self.cutc_lose(self.cutc_seen):
            self.fired = True
            yield from super()._exec_command(command, result_format)
            raise psycopg.OperationalError('fictional acknowledgment loss after a sent COMMIT; the connection stays open')
        return (yield from super()._exec_command(command, result_format))


class ProcessDeathHelpers:
    """Plain helper container (NOT a unittest.TestCase) for ProcessDeath methods."""

    def _campus(self, tenant, mode):
        with gh.cutc_on(self, tenant):
            artifact = gh.cutc_ratify(self)
            _, card = gh.cutc_card(self)
            path, fake = gh.cutc_fake(self)
            child = cutc_child(self, path, fake, mode)
        return SimpleNamespace(tenant=tenant, artifact=artifact, card=card, path=path, fake=fake, child=child)

    def _states(self, card):
        return [(a['outbox']['state'], a['outbox']['lease_generation']) for a in gh.cutc_attempts(self, card)]

    def _listed_open(self, episode_id):
        """The episode's (phase, manual_reason, recovery_pending) as the
        operator's open list shows it, or None when it is not listed."""
        gh.handoff_login(self)
        listed = self.client.get('/api/console/emergency-handoffs?scope=open')
        self.assertEqual(listed.status_code, 200, listed.text)
        items = [i for i in listed.json()['items'] if i['episode_id'] == episode_id]
        return (items[0]['phase'], items[0]['manual_reason'], items[0]['recovery_pending']) if items else None


class PerformerCureHelpers:
    """Plain helper container (NOT a unittest.TestCase) for PerformerCure/DrivenPaths methods."""

    def _oncall(self):
        self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s)',
                          (db_util.TENANT, 'fictional-cure-oncall'))

    def _probe(self, sql, params):
        """`gh.handoff_named`'s shape — the sqlstate and constraint name, read
        after `SET CONSTRAINTS ALL IMMEDIATE`, as `spine_app` — but always
        rolled back and RETURNED, so a witness asserts it last: None when the
        store admits the write, else (sqlstate, constraint). Any other error,
        or an update that matched no row, reads red, never a pass."""
        try:
            with self.conn.transaction(force_rollback=True):
                self.conn.execute('SET LOCAL ROLE spine_app')
                self.conn.execute(sql, params)
                self.conn.execute('SET CONSTRAINTS ALL IMMEDIATE')
        except psycopg.Error as exc:
            return exc.sqlstate, exc.diag.constraint_name
        return None

    def _world(self, conn, fake, claimant):
        """One beat on `conn`; returns the beat's value or the exception that
        left it, so a RED line can show what the beat did instead."""
        from packages.spine.worker import beat
        pid = conn.info.backend_pid
        try:
            left = beat(conn, tenant_id=db_util.TENANT, adapter=fake, claimant=claimant)
        except psycopg.OperationalError as exc:
            left = exc
        return left, pid
