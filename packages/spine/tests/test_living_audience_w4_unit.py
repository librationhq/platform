"""#933 — W4 ONCE-ONLY GUARD READ BEFORE A NOWAIT LOCK (zero-DB unit witnesses).

Drives the real `test_living_audience.LivingAudienceEdges.test_b_TWO_WORKERS_record_one_delta_ONCE`
method in-process against an in-memory Read-Committed MVCC + row-lock + `pg_locks`
model (no PostgreSQL server started), proving W4's synchronization and verdicts
across sound products, `#933`'s read-before-NOWAIT mutant, slow-`open_task`
races, and deadlock-freedom:

  * W4-U1  sound product (blocking lock, digest read after lock): W4 PASSES in
           one pass (`overlapped`), 1 seal, 1 park.
  * W4-U2  `#933` mutant (guard read before lock + card taken `NOWAIT`, zero
           `pg_locks` wait): W4 FAILS with `"two workers recorded one delta twice"`,
           never `CannotJudge` and never pass.
  * W4-U3  sound product + `NOWAIT` lock (guard read after lock, zero wait):
           all product assertions hold and W4 still raises `CannotJudge` (the
           `overlapped` guard is intact and unweakened).
  * W4-U4  guard read before lock + slow `open_task` (blocking lock, pass 1
           yields, pass 2 waits and proceeds): W4 FAILS with
           `"two workers recorded one delta twice"`.
  * W4-U5  sound product + slow `open_task` (blocking lock, pass 1 yields,
           pass 2 waits and proceeds): W4 PASSES.
  * W4-U6  guard read inside the record transaction before `lock_notice_parent`
           + `NOWAIT` lock: W4 FAILS with `"two workers recorded one delta twice"`.
  * W4-U7  pass 3 raises before reaching `lock_notice_parent`: worker 0 wakes
           on `ended-1-3` without deadlocking; W4 reports the unexpected error
           as a product FAIL rather than hanging.

Fictional data only (fixed synthetic UUIDs and letter-only `edge-b-*` refs).
"""
import inspect
import json
import pathlib
import sys
import textwrap
import threading
import time
import types
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify import living_audience  # noqa: E402
from packages.spine.notify.draft import CRITERIA_VERSION  # noqa: E402
from packages.spine.tests import test_living_audience as witnessed  # noqa: E402

CARD_ID = "00000000-0000-4000-8000-000000000933"
NOTICE_ID = "00000000-0000-4000-8000-000000000934"
APPROVAL_ID = "00000000-0000-4000-8000-000000000935"
SNAPSHOT_ID = "00000000-0000-4000-8000-000000000936"
TASK_ID_BASE = "00000000-0000-4000-8000-0000000093"


def _parse_timeout_s(raw: str) -> float:
    text = raw.strip()
    if text.endswith("ms"):
        return int(text[:-2]) / 1000.0
    if text.endswith("s"):
        return float(text[:-1])
    return float(text)


class _FakeDB:
    """In-memory Read-Committed MVCC + row-lock + `pg_locks` model for W4."""

    def __init__(self, *, place: str):
        self.place = place
        self._cond = threading.Condition()
        self._next_pid = 100
        self._next_task = 1
        # Committed state
        self.digest = None
        self.parked = None
        self.parks = []    # [(task_id, is_open)]
        self.seals = []    # [(actor_type, payload_without_actor)]
        # Lock table: key -> holder_pid; waiting: waiter_pid -> holder_pid
        self._locks = {}
        self._waiting = {}

    def connect(self):
        with self._cond:
            self._next_pid += 1
            pid = self._next_pid
        return _FakeConn(self, pid)

    def acquire_lock(self, pid: int, key: tuple, *, nowait: bool,
                     timeout_s: float | None):
        with self._cond:
            holder = self._locks.get(key)
            if holder is None or holder == pid:
                self._locks[key] = pid
                return
            if nowait:
                raise psycopg.errors.LockNotAvailable(
                    f"could not obtain lock on {key[0]}")
            self._waiting[pid] = holder
            self._cond.notify_all()
            deadline = (None if timeout_s is None
                        else time.monotonic() + timeout_s)
            try:
                while True:
                    holder = self._locks.get(key)
                    if holder is None or holder == pid:
                        self._locks[key] = pid
                        return
                    self._waiting[pid] = holder
                    if deadline is not None:
                        remaining = deadline - time.monotonic()
                        if remaining <= 0:
                            raise psycopg.errors.LockNotAvailable(
                                "canceling statement due to lock timeout")
                        self._cond.wait(timeout=remaining)
                    else:
                        self._cond.wait()
            finally:
                self._waiting.pop(pid, None)
                self._cond.notify_all()

    def is_waiting(self, waiter_pid: int, blocker_pid: int) -> bool:
        with self._cond:
            return self._waiting.get(waiter_pid) == blocker_pid

    def read_committed_delta(self):
        with self._cond:
            return (self.digest, self.parked)

    def has_open_park(self) -> bool:
        with self._cond:
            return any(is_open for _, is_open in self.parks)

    def commit(self, pid: int, tx: "_FakeTx"):
        with self._cond:
            if tx.staged_delta is not None:
                self.digest, self.parked = tx.staged_delta
            if tx.staged_task is not None and not any(
                    is_open for _, is_open in self.parks):
                self.parks.append((tx.staged_task, True))
            for actor_type, payload in tx.staged_seals:
                self.seals.append((actor_type, payload))
            self._release_locked(pid)

    def rollback(self, pid: int):
        with self._cond:
            self._release_locked(pid)

    def _release_locked(self, pid: int):
        for key in [k for k, h in self._locks.items() if h == pid]:
            del self._locks[key]
        self._waiting.pop(pid, None)
        self._cond.notify_all()

    def next_task_id(self) -> str:
        with self._cond:
            n = self._next_task
            self._next_task += 1
            return f"{TASK_ID_BASE}{n:02d}"


class _FakeTx:
    def __init__(self, conn: "_FakeConn"):
        self._conn = conn
        self.lock_timeout_s = None
        self.staged_delta = None
        self.staged_task = None
        self.staged_seals = []

    def __enter__(self):
        self._conn._tx = self
        return self

    def __exit__(self, exc_type, exc, tb):
        self._conn._tx = None
        if exc_type is None:
            self._conn._db.commit(self._conn._pid, self)
        else:
            self._conn._db.rollback(self._conn._pid)
        return False


class _FakeCursor:
    def __init__(self, conn: "_FakeConn"):
        self.connection = conn
        self._rows = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql: str, params=None):
        db = self.connection._db
        pid = self.connection._pid
        tx = self.connection._tx
        norm = " ".join(sql.split())
        self._rows = []
        self.rowcount = 0

        if "SELECT spine.current_tenant()" in norm:
            self._rows = [(witnessed.T1,)]
        elif "FROM pg_locks" in norm:
            waiter_pid, blocker_pid, _ = params
            self._rows = [(db.is_waiting(waiter_pid, blocker_pid),)]
        elif "SELECT synthetic" in norm and "spine.tenants" in norm:
            self._rows = [(True,)]
        elif "SELECT notice_id" in norm and "state = 'notice_active'" in norm:
            self._rows = [(NOTICE_ID,)]
        elif "SELECT n.card_id, n.approval_id, s.snapshot_id" in norm:
            self._rows = [(CARD_ID, APPROVAL_ID, SNAPSHOT_ID,
                           [db.place], CRITERIA_VERSION)]
        elif "SELECT base" in norm and "spine.cards" in norm and "FOR NO KEY UPDATE" not in norm:
            self._rows = [("triaged",)]
        elif "SELECT set_config('lock_timeout'" in norm:
            if tx is not None:
                tx.lock_timeout_s = _parse_timeout_s(params[0])
            self._rows = [(params[0],)]
        elif ("SELECT card_id, audience_idx, harm_correction" in norm
              and "FOR NO KEY UPDATE" not in norm):
            self._rows = [(CARD_ID, 0, False)]
        elif "spine.cards" in norm and "FOR NO KEY UPDATE" in norm:
            nowait = "NOWAIT" in norm
            timeout_s = None if tx is None else tx.lock_timeout_s
            db.acquire_lock(pid, ("card", CARD_ID),
                            nowait=nowait, timeout_s=timeout_s)
            if "SELECT base, protect" in norm:
                self._rows = [("triaged", "none")]
            else:
                self._rows = [(1,)]
        elif "spine.notices" in norm and "FOR NO KEY UPDATE" in norm:
            nowait = "NOWAIT" in norm
            timeout_s = None if tx is None else tx.lock_timeout_s
            db.acquire_lock(pid, ("notice", NOTICE_ID),
                            nowait=nowait, timeout_s=timeout_s)
            self._rows = [(CARD_ID, 0, False, "notice_active", APPROVAL_ID)]
        elif "living_delta_digest, living_delta_parked" in norm:
            if tx is not None and tx.staged_delta is not None:
                self._rows = [tx.staged_delta]
            else:
                self._rows = [db.read_committed_delta()]
        elif "SET living_delta_digest =" in norm:
            digest, parked = params[0], params[1]
            if tx is not None:
                tx.staged_delta = (digest, parked)
            else:
                with db._cond:
                    db.digest, db.parked = digest, parked
            self.rowcount = 1
        elif "escalation_tasks" in norm and "INSERT INTO" in norm:
            already_open = db.has_open_park() or (
                tx is not None and tx.staged_task is not None)
            if already_open:
                self._rows = []
            else:
                tid = db.next_task_id()
                if tx is not None:
                    tx.staged_task = tid
                else:
                    with db._cond:
                        db.parks.append((tid, True))
                self._rows = [(tid,)]
        elif "SET stale_pending = true" in norm:
            self.rowcount = 1
        elif "event_staging" in norm and "impact.reassessed" in norm:
            payload = json.loads(params[2])
            actor_type = payload["_actor"]["type"]
            clean = {k: v for k, v in payload.items() if k != "_actor"}
            if tx is not None:
                tx.staged_seals.append((actor_type, clean))
            else:
                with db._cond:
                    db.seals.append((actor_type, clean))
            self.rowcount = 1
        else:
            raise AssertionError(f"unexpected SQL in fake cursor: {norm}")
        return self

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _FakeConn:
    def __init__(self, db: _FakeDB, pid: int):
        self._db = db
        self._pid = pid
        self._tx = None
        self.info = types.SimpleNamespace(backend_pid=pid)

    def cursor(self):
        return _FakeCursor(self)

    def transaction(self):
        return _FakeTx(self)

    def execute(self, sql: str, params=None):
        cur = _FakeCursor(self)
        return cur.execute(sql, params)

    def close(self):
        self._db.rollback(self._pid)


def _build_read_early(*, inside_tx: bool = False):
    """Clone `living_audience._observe` with the once-only guard read moved
    before `lock_notice_parent` (either before the transaction or inside it)."""
    source = textwrap.dedent(inspect.getsource(living_audience._observe))
    if not inside_tx:
        moves = (
            ("    # THE RECORD: one short transaction",
             "    with conn.cursor() as early_cur:\n"
             "        early_cur.execute(\n"
             "            \"SELECT living_delta_digest, living_delta_parked \"\n"
             "            \"FROM spine.notices WHERE tenant_id = %s AND \"\n"
             "            \"notice_id = %s\", (tenant_id, notice_id))\n"
             "        early = early_cur.fetchone()\n"
             "    # THE RECORD: one short transaction"),
            ("        stored, handled = cur.fetchone()\n",
             "        cur.fetchone()\n        stored, handled = early\n"))
    else:
        moves = (
            ("        try:\n            locked = lock_notice_parent(",
             "        cur.execute(\n"
             "            \"SELECT living_delta_digest, living_delta_parked \"\n"
             "            \"FROM spine.notices WHERE tenant_id = %s AND \"\n"
             "            \"notice_id = %s\", (tenant_id, notice_id))\n"
             "        early = cur.fetchone()\n"
             "        try:\n            locked = lock_notice_parent("),
            ("        stored, handled = cur.fetchone()\n",
             "        cur.fetchone()\n        stored, handled = early\n"))
    for old, new in moves:
        if source.count(old) != 1:
            raise RuntimeError(f"_observe no longer matches: {old!r}")
        source = source.replace(old, new)
    space = dict(vars(living_audience))
    exec(compile(source, living_audience.__file__, "exec"), space)
    built = space["_observe"]
    fn = types.FunctionType(built.__code__, vars(living_audience),
                            built.__name__)
    fn.__kwdefaults__ = built.__kwdefaults__
    return fn


def _nowait_wrapper():
    real_lock = living_audience.lock_notice_parent

    def nowait(cur, **kwargs):
        cur.execute(
            "SELECT 1 FROM spine.cards WHERE tenant_id = %s AND card_id "
            "= (SELECT card_id FROM spine.notices WHERE tenant_id = %s "
            "AND notice_id = %s) FOR NO KEY UPDATE NOWAIT",
            (kwargs["tenant_id"], kwargs["tenant_id"], kwargs["notice_id"]))
        return real_lock(cur, **kwargs)
    return nowait


def _delay_pass_3(fn, delay_s: float = 0.06):
    """Delay worker 1's 3rd `_observe` call before its pre-lock reads so that
    a broken `hold` that does not wait for pass 3 commits before those reads
    run (killing `Mut-B1` deterministically instead of passing by speed)."""
    lock = threading.Lock()
    per_pid = {}

    def wrapped(conn, **kwargs):
        with lock:
            n = per_pid.get(conn._pid, 0) + 1
            per_pid[conn._pid] = n
        if n == 3:
            time.sleep(delay_s)
        return fn(conn, **kwargs)
    return wrapped


def _run_w4(extra_patches=(), *, lock_timeout: str = "1s"):
    """Run the real W4 witness method in-process with zero DB."""
    db = _FakeDB(place=witnessed.LivingAudienceEdges.PLACES["b"])
    case = witnessed.LivingAudienceEdges(
        "test_b_TWO_WORKERS_record_one_delta_ONCE")

    def fake_candidate(conn, **kwargs):
        return {
            "context": {
                "approval_id": APPROVAL_ID,
                "signed_snapshot_id": SNAPSHOT_ID,
            },
            "approved_baseline": {
                "members": ("edge-b-a", "edge-b-b", "edge-b-c", "edge-b-d"),
            },
            "people": [
                {"member_ref": ref}
                for ref in ("edge-b-a", "edge-b-b", "edge-b-c", "edge-b-d",
                            "edge-b-newa", "edge-b-newb", "edge-b-newc")
            ],
        }

    patches = [
        mock.patch.object(case, "_own_notice",
                          return_value=(CARD_ID, NOTICE_ID)),
        mock.patch.object(case, "_newcomers", return_value=None),
        mock.patch.object(case, "_connection", side_effect=db.connect),
        mock.patch.object(case, "_seals", side_effect=lambda _n: list(db.seals)),
        mock.patch.object(case, "_parks", side_effect=lambda _c: list(db.parks)),
        mock.patch.object(living_audience, "acquire_candidate",
                          side_effect=fake_candidate),
        mock.patch.object(living_audience, "RECORD_LOCK_TIMEOUT", lock_timeout),
        mock.patch.object(witnessed, "SLOW_BOUND", 5),
        *extra_patches,
    ]
    for p in patches:
        p.start()
    try:
        case.test_b_TWO_WORKERS_record_one_delta_ONCE()
        return "ok", "", db
    except AssertionError as exc:
        return "fail", str(exc), db
    except Exception as exc:
        return "error", f"{type(exc).__name__}: {exc}", db
    finally:
        case.doCleanups()
        for p in reversed(patches):
            p.stop()


class W4PassThreeConcurrencyWitness(unittest.TestCase):

    def test_u1_sound_product_passes_in_one_pass(self):
        kind, text, db = _run_w4()
        self.assertEqual(kind, "ok", text)
        self.assertEqual(len(db.seals), 1)
        self.assertEqual(len(db.parks), 1)

    def test_u2_read_before_nowait_lock_is_W4_FAIL_never_CannotJudge(self):
        """#933: once-only guard read before lock + NOWAIT lock (zero wait)
        must FAIL W4 at 'recorded one delta twice', even when pass 3's
        pre-lock read is delayed so worker 0 must stay held until pass 3
        reaches `lock_notice_parent`."""
        kind, text, db = _run_w4((
            mock.patch.object(living_audience, "_observe",
                              _delay_pass_3(_build_read_early(inside_tx=False))),
            mock.patch.object(living_audience, "lock_notice_parent",
                              _nowait_wrapper()),
        ))
        self.assertEqual(kind, "fail", f"expected product FAIL, got {kind}: {text}")
        self.assertIn("recorded one delta twice", text)
        self.assertEqual(len(db.seals), 2)

    def test_u3_sound_product_with_nowait_still_raises_CannotJudge(self):
        """Keeping the overlapped guard unweakened: a sound product whose
        second worker never waits in pg_locks still ends CannotJudge."""
        kind, text, db = _run_w4((
            mock.patch.object(living_audience, "lock_notice_parent",
                              _nowait_wrapper()),
        ))
        self.assertEqual(kind, "error", f"expected CannotJudge, got {kind}: {text}")
        self.assertIn("CannotJudge", text)
        self.assertEqual(len(db.seals), 1)

    def test_u4_read_before_lock_with_slow_open_task_is_W4_FAIL(self):
        """Blocking lock + slow open_task held until pass 1 yields (pass 2
        overlaps): still FAILs W4 at 'recorded one delta twice'."""
        real_open = living_audience.open_task
        real_mark = witnessed._Steps.mark
        pass1_ended = threading.Event()
        held_once = []

        def track_mark(steps_self, step, value=True):
            real_mark(steps_self, step, value)
            if step == "ended-1-1":
                pass1_ended.set()

        def slow_open(cur, **kwargs):
            if not held_once:
                held_once.append(1)
                self.assertTrue(
                    pass1_ended.wait(timeout=2.0),
                    "worker 1 pass 1 never ended with LockNotAvailable")
            return real_open(cur, **kwargs)

        kind, text, db = _run_w4((
            mock.patch.object(witnessed._Steps, "mark", track_mark),
            mock.patch.object(living_audience, "_observe",
                              _build_read_early(inside_tx=False)),
            mock.patch.object(living_audience, "open_task", slow_open),
        ), lock_timeout="250ms")
        self.assertEqual(kind, "fail", f"expected product FAIL, got {kind}: {text}")
        self.assertIn("recorded one delta twice", text)
        self.assertEqual(len(db.seals), 2)

    def test_u5_sound_product_with_slow_open_task_passes_on_pass_2(self):
        real_open = living_audience.open_task
        real_mark = witnessed._Steps.mark
        pass1_ended = threading.Event()
        held_once = []

        def track_mark(steps_self, step, value=True):
            real_mark(steps_self, step, value)
            if step == "ended-1-1":
                pass1_ended.set()

        def slow_open(cur, **kwargs):
            if not held_once:
                held_once.append(1)
                self.assertTrue(
                    pass1_ended.wait(timeout=2.0),
                    "worker 1 pass 1 never ended with LockNotAvailable")
            return real_open(cur, **kwargs)

        kind, text, db = _run_w4((
            mock.patch.object(witnessed._Steps, "mark", track_mark),
            mock.patch.object(living_audience, "open_task", slow_open),
        ), lock_timeout="250ms")
        self.assertEqual(kind, "ok", text)
        self.assertEqual(len(db.seals), 1)

    def test_u6_read_inside_tx_before_nowait_lock_is_W4_FAIL(self):
        """A once-only guard read inside the record transaction, after
        set_config but before lock_notice_parent, is also caught by pass 3,
        even when pass 3's pre-lock read is delayed."""
        kind, text, db = _run_w4((
            mock.patch.object(living_audience, "_observe",
                              _delay_pass_3(_build_read_early(inside_tx=True))),
            mock.patch.object(living_audience, "lock_notice_parent",
                              _nowait_wrapper()),
        ))
        self.assertEqual(kind, "fail", f"expected product FAIL, got {kind}: {text}")
        self.assertIn("recorded one delta twice", text)
        self.assertEqual(len(db.seals), 2)

    def test_u7_pass_3_error_before_lock_never_deadlocks_worker_0(self):
        """If worker 1's pass 3 fails before reaching lock_notice_parent AFTER
        worker 0 has actually entered bounded('at-lock-1-3', 'ended-1-3',
        'contender-done'), worker 0 wakes immediately and never hangs."""
        lock = threading.Lock()
        per_pid = {}
        real_observe = living_audience._observe
        real_until = witnessed._Steps.until
        entered_pass3_wait = threading.Event()
        woke_pass3_wait = threading.Event()

        def tracked_until(steps_self, *names, every=False, bound=None):
            if "at-lock-1-3" in names:
                entered_pass3_wait.set()
                out = real_until(steps_self, *names, every=every, bound=bound)
                woke_pass3_wait.set()
                return out
            return real_until(steps_self, *names, every=every, bound=bound)

        def fail_on_pass_3(conn, **kwargs):
            with lock:
                n = per_pid.get(conn._pid, 0) + 1
                per_pid[conn._pid] = n
            if n == 3:
                self.assertTrue(
                    entered_pass3_wait.wait(timeout=2.0),
                    "worker 0 never entered bounded('at-lock-1-3', ...) wait")
                raise RuntimeError("fictional pre-lock failure on pass 3")
            return real_observe(conn, **kwargs)

        started = time.monotonic()
        kind, text, _db = _run_w4((
            mock.patch.object(witnessed._Steps, "until", tracked_until),
            mock.patch.object(living_audience, "_observe", fail_on_pass_3),
            mock.patch.object(living_audience, "lock_notice_parent",
                              _nowait_wrapper()),
        ))
        elapsed = time.monotonic() - started
        self.assertTrue(entered_pass3_wait.is_set(),
                        "worker 0 never entered pass-3 wait")
        self.assertTrue(woke_pass3_wait.is_set(),
                        "worker 0 never woke from pass-3 wait")
        self.assertLess(elapsed, 2.0, "worker 0 hung waiting for pass 3")
        self.assertEqual(kind, "fail", f"expected product FAIL, got {kind}: {text}")
        self.assertIn("RuntimeError", text)


if __name__ == "__main__":
    unittest.main()
