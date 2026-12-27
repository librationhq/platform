"""G-A14-a (RA-1): a standing notice's LIVING audience is compared, by
identity, with the audience its approval bound; a change beyond §7d row 6
is parked for a named person to answer; it applies and sends nothing.

The witnesses of the hand's RA-1 plan (investigator 4763), its Errata 1 and
its plan door (4774), written by a witness maker BEFORE any product byte, red
first. Three founder rulings underlie these witnesses, and they are kept
on `main` as rulings 164, 175 and 178 of `exchange/RULINGS_2026-09-30.md`.
Dated 2026-09-30: RA-1's comparison is worked out again from the start, and
an addition inside the guard is logged while nothing goes out to it until
canon can carry additions. Dated 2026-10-01: each direction meets the guard
alone, against the approved count, and a count of zero parks every newcomer.

FAILURE MODES, written before the code:
  W1  the audience of a standing notice moves past row 6 with no named person
      warned; or a smaller change parks; or the park repeats; or something is
      sent to the changed audience; or the park needs the mind.
  W2  row 6's strict boundary is computed with `>=`, rounding or floats, or
      the zero base drifts.
  W3  a notice whose snapshot recorded no seeds is observed with guessed seeds.
  W4  two workers record one delta twice.
  W5  a named human's answer to a park is refused (a deadlock, an HTTP 500)
      because the machine is recording a new delta on the same card.
  W6  the organ reads person membership on a non-synthetic tenant before
      §10's access logging is ON (the enclosure — a privacy boundary).
  W7  a seed that is not name-shaped is sealed into the INSERT-only snapshot
      row (the seeds refusal; door 4774's re-check, A6).

THE CONTRACT A BUILD MUST MEET (the errata's §1.3 and §8, nothing wider):
`packages/spine/notify/living_audience.py` with the keyword-only
`exceeds_guard(*, changed, baseline)` and `observe_standing_notices(conn, *,
tenant_id, now)`, calling its module-level `acquire_candidate` and
`open_task` (W4 and W5 patch those two names); park tasks of kind
`living_audience_parked`; seals `impact.reassessed` by the actor
`system_job / notify.living_audience` with exactly the keys `SEAL_KEYS`, the
sealed cause formatted from `audience_delta._SEEDS["D048-row6"]` (A4), never
a prose copy of its numbers; the beat's `last_inch` carrying
`living_audience` whenever anything was recorded, parked, unobservable,
errored or enclosed; `seal_assessment(..., seeds=...)`.

**`approved_count` IS THE APPROVED AUDIENCE STILL OWED** — the signed members
less any self-withdrawal — not the count the approval bound: after a
revocation it would be 19 for an approval that bound 20 (A7).

FIRST RED AT r17 (`d3c31be4`), declared:
  W1 FAILS at leg 2's "exactly one organ seal", which finds 0 — behavioural.
  W2, W4, W5 ERROR on an ImportError of `notify.living_audience`, raised
     inside the test — declared, not behavioural.
  W3, W6 ERROR on a KeyError of `out["last_inch"]["living_audience"]`.
  W7 ERRORS on a TypeError: `seal_assessment` takes no `seeds` keyword.
The module itself imports at r17: its top level names only modules that exist.

ISOLATION (the errata's A6). Three classes, run alphabetically. `Guard` is
pure. `LivingAudienceEdges` builds one database; its methods run in
alphabetical order, each on ITS OWN fictional place, and each lands its card
there by `test_confession::_a_signed_notice`'s measured pattern — a `triaged`
card, `assess_and_draft(entities=[its own place])`, `record_approval`, one
wired beat to `notice_active` (door 4774's re-check, A2).
`LivingAudienceJourney` builds one database for W1 alone. Every seal and task is filtered by its
notice or its card, every error and refusal by its notice id.

WHAT THIS CANNOT DO. The model, the wires and the TSA are the living loop's
fakes — nothing leaves this machine (the founder's ruling 71 of 2026-09-24).
Every person is fictional: letter-only refs, 555-01xx, example.edu. The
mirror's changes are fixture writes (no product writer of `spine.memberships`
or of a declaration's `revoked_at` exists). W5's yield rests on PostgreSQL's
default `deadlock_timeout` of 1 s, which nothing in the repo sets. W4 and W5
force their order of events instead of catching it (#874): each step waits
on an event the step before it raises, and W5 releases the organ only when
`pg_locks` shows the human waiting. When a runner is too slow to set a race
up, the fixture raises `CannotJudge`, an ERROR by name, never a product
assertion and never a pass. No E* admission and no SIGNAL/S2 claim is made
by this file.
"""
import concurrent.futures
import functools
import json
import os
import threading
import time
import unittest
import uuid
import weakref
from datetime import timedelta
from unittest import mock

import psycopg
from psycopg.conninfo import conninfo_to_dict, make_conninfo

from packages.spine import worker
from packages.spine.criteria import people
from packages.spine.notify import draft
from packages.spine.notify.audience_delta import _SEEDS
from packages.spine.notify.compose import record_approval
from packages.spine.tests import db_util
from packages.spine.tests import test_living_loop as loop
from packages.spine.tests.own_work import noted_sleeps, noted_statements

T1, HALL, NOW = loop.T1, loop.HALL, loop.NOW
PARK_KIND = "living_audience_parked"
ACTOR = ("system_job", "notify.living_audience")
SEAL_KEYS = ["approval_id", "approved_count", "cause", "classification",
             "delta", "notice_id", "observed_count", "task_id"]
#: Row 6's numbers, read from the ONE copy the build reuses (D-14).
P, Q, ABSOLUTE = _SEEDS["D048-row6"]
#: How long a fixture waits for a runner to reach a step it has already been
#: told to take. Its expiry raises `CannotJudge`, never a verdict. A stalled
#: runner reaches it, and so does a product that hangs in Python with no
#: statement running (a hang inside a statement is cut by the guard first).
SLOW_BOUND = 120
#: How much sooner than the human's own deadlock check the organ's park write
#: must yield (W5): the human begins waiting first, and the organ this much
#: later at most still lets go of her in time.
W5_MARGIN_MS = 100


#: The record step's lock on the card, and all it sends from there to its park
#: write. The race is judged by its timers' values, so a slow record step is
#: not felt here: one more statement is a choice to make on purpose.
CARD_LOCK = "SELECT base, protect FROM spine.cards"
WHILE_SHE_WAITS = ["SELECT card_id, audience_idx,",
                   "SELECT living_delta_digest, living_delta_parked",
                   "UPDATE spine.notices SET",
                   "INSERT INTO spine.escalation_tasks"]


class CannotJudge(Exception):
    """This run judges nothing. Either the runner did not bring the
    witness's state about within `SLOW_BOUND`, or the timing the race itself
    requires was not met (W4's overlap). The second can also
    be reached by a product that is slow in that very place: the database
    cannot tell a slow product from a stalled runner there, so the message
    says so and prints what was measured. It is not an `AssertionError`, so
    unittest reports it as an ERROR: never a pass, and never a statement
    that the product is sound."""


class HangGuardFired(CannotJudge):
    """A statement on a witness's own connection ran past the witnesses'
    hang guard (`HANG_GUARD`, a `statement_timeout`) and was cancelled. A
    runner that slow, or a hang, cannot be judged: whatever the pass then
    reported, the test ends here, by this name (#874, round two)."""


#: The witnesses' hang guard: no statement of theirs runs longer. One
#: statement on this fictional campus takes milliseconds; the guard only
#: decides how soon a hang is reported, since its expiry is `HangGuardFired`.
HANG_GUARD_MS = 10_000
HANG_GUARD = f"{HANG_GUARD_MS}ms"
#: A cancellation is the guard's when the call's span on the client's clock is
#: at least this fraction of `HANG_GUARD_MS` (9 500 ms). The database arms its
#: timer by its own clock, and that clock moves against the client's: on a
#: loaded runner, over 10 s windows, it ran ahead of the client's monotonic
#: clock by up to 11.37 ms (in 741 windows, beyond each sample's round trip;
#: never when quiet), while the guard's own cancellation outlasted 10 000 ms
#: by only 0.6 ms quiet. So "at least 10 000 ms" could miss it on a correct
#: product (#930, round two). DECLARED REACH: a product statement, or a
#: product timeout, of 9.5 s or more is read as the guard (before, 10 s or
#: more). The guard still tells itself from a product timeout in the hundreds
#: of milliseconds (#886's P4 is 250 ms), almost forty times shorter.
HANG_GUARD_FRACTION = 0.95
#: The connections whose statement the guard has cancelled.
_GUARD_CANCELLED = weakref.WeakSet()


def _the_guards_cancellation(exc, span):
    """Whether `exc`, raised by a call that took `span` seconds on the
    client's monotonic clock, is the hang guard's own cancellation: a
    statement-timeout `QueryCanceled` whose call took at least
    `HANG_GUARD_FRACTION` of `HANG_GUARD_MS`. Pure: no clock, no database."""
    return (isinstance(exc, psycopg.errors.QueryCanceled)
            and "statement timeout" in str(exc)
            and span >= HANG_GUARD_FRACTION * HANG_GUARD_MS / 1000)


class _GuardedCursor(psycopg.Cursor):
    """Every cursor of a witness's connection. It times each call with the
    client's own monotonic clock. When a statement is cancelled by a
    statement timeout, the connection is marked as the hang guard's ONLY if
    `_the_guards_cancellation` says so. The server's timer starts only once
    it has received the statement, and the client sees the error only after
    the server cancels it, so the client's span contains the server's whole
    timer, with parameters or without, however long the statement sat
    before Execute (#874, part B), up to the few milliseconds by which the
    server's clock can run ahead of the client's: hence the fraction. A
    product's own shorter statement timeout takes less, unless the runner
    stalls the call to that length. The exception is re-raised either way:
    the product still sees its own exception, the fixture knows whose it
    was."""

    def execute(self, *args, **kwargs):
        began = time.monotonic()
        try:
            return super().execute(*args, **kwargs)
        except psycopg.errors.QueryCanceled as exc:
            if _the_guards_cancellation(exc, time.monotonic() - began):
                _GUARD_CANCELLED.add(self.connection)
            raise


def _judged_inside_the_hang_guard(test):
    """Run a witness; if the hang guard cancelled a statement on any of its
    connections, end it with `HangGuardFired` whatever it then asserted —
    a product-looking FAIL, another error, or a pass."""
    @functools.wraps(test)
    def run(self):
        def fired():
            return [c for c in getattr(self, "_witness_conns", ())
                    if c in _GUARD_CANCELLED]
        try:
            test(self)
        except Exception as exc:
            if fired():
                raise HangGuardFired(
                    f"a statement ran past the hang guard (statement_timeout "
                    f"{HANG_GUARD}) and was cancelled; what followed judges "
                    f"nothing: {type(exc).__name__}: {exc}") from exc
            raise
        if fired():
            raise HangGuardFired(
                f"a statement ran past the hang guard (statement_timeout "
                f"{HANG_GUARD}) and was cancelled; the pass judges nothing")
    return run


class _Steps:
    """Named steps that threads mark and others wait on — a condition, not
    a sleep: a waiter wakes the moment a step it waits for is marked."""

    def __init__(self):
        self._moved, self.marked = threading.Condition(), {}

    def mark(self, step, value=True):
        with self._moved:
            self.marked[step] = value
            self._moved.notify_all()

    def until(self, *steps, every=False, bound=None):
        """Block until one of `steps` (or `every` one) is marked; returns
        whether that happened before `bound` seconds (None: no bound)."""
        test = all if every else any
        with self._moved:
            return self._moved.wait_for(
                lambda: test(s in self.marked for s in steps), timeout=bound)


def _cause(added, dropped, owed):
    """The sealed cause, its guard numbers formatted from the seed row."""
    return (f"observed, not applied: added {added}, dropped {dropped}, "
            f"against {owed} approved and still owed; guard: more than "
            f"{P}/{Q} or more than {ABSOLUTE} in either direction "
            "(GROUNDWORK §7d row 6)")


def _member(conn, ref, place, endpoint=None):
    """One residence in the mirror, shaped as `prepare_living_campus` writes
    one — a fixture write."""
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO spine.memberships (tenant_id, member_ref, "
            "entity_ref, relation, valid_from, source, as_of, mirrored_at) "
            "VALUES (%s,%s,%s,'residence',%s,'sis.housing',%s,%s)",
            (T1, ref, place, NOW - timedelta(days=30),
             NOW - timedelta(hours=1), NOW))
        if endpoint:
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) VALUES "
                "(%s,%s,'sms',%s,'sis.contacts',%s,%s)",
                (T1, ref, endpoint, NOW - timedelta(hours=1), NOW))


def _open_campus(cls):
    env = mock.patch.dict(os.environ)
    cls.addClassCleanup(env.stop)
    env.start()
    cls.addClassCleanup(lambda: getattr(cls, "conn", None)
                        and cls.conn.close())
    cls.addClassCleanup(lambda: getattr(cls, "client", None)
                        and cls.client.close())
    loop.prepare_living_campus(cls)
    loop.patient_mind(cls)


class _Campus:
    """Reads and one beat over `self.conn` — no database is built here."""

    _understanding = loop.LivingLoop._understanding

    def _beat(self, *, wire=None, understanding=True, sign=None):
        return worker.beat(
            self.conn, tenant_id=T1, adapter=wire,
            understanding=self._understanding() if understanding else None,
            sign=sign, window_at=lambda now: "business_hours", now=NOW)

    def _seals(self, notice):
        """The organ's `impact.reassessed` seals on `notice`, oldest first,
        folded or still staged, as `(actor_type, payload)`; the staging
        envelope's `_actor` is set aside."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT 0, seq, actor_type, payload FROM spine.events "
                "WHERE tenant_id=%s AND literal='impact.reassessed' "
                "AND actor_ref=%s AND payload->>'notice_id'=%s "
                "UNION ALL SELECT 1, staging_seq, payload->'_actor'->>'type', "
                "payload FROM spine.event_staging WHERE tenant_id=%s "
                "AND NOT folded AND literal='impact.reassessed' "
                "AND payload->'_actor'->>'ref'=%s "
                "AND payload->>'notice_id'=%s ORDER BY 1, 2",
                (T1, ACTOR[1], notice, T1, ACTOR[1], notice))
            return [(t, {k: v for k, v in p.items() if k != "_actor"})
                    for _, _, t, p in cur.fetchall()]

    def _parks(self, card):
        """`(task_id, open)` of every park task on `card`, oldest first."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT task_id::text, resolved_at IS NULL FROM "
                "spine.escalation_tasks WHERE tenant_id=%s AND card_id=%s "
                "AND kind=%s ORDER BY opened_at, task_id",
                (T1, card, PARK_KIND))
            return cur.fetchall()


class Guard(unittest.TestCase):
    """W2 — the guard's boundary in integers, keyword calls only."""

    def test_the_GUARD_is_ROW_6_STRICT_and_ANY_addition_parks_at_ZERO(self):
        from packages.spine.notify.living_audience import exceeds_guard

        for baseline, changed, parks in (
                (500, 25, False),   # 5% exactly is not MORE than 5%
                (500, 26, True),    # more than 25 members
                (1000, 25, False),  # 25 is not more than 25
                (1000, 26, True),
                (100, 5, False),    # the percent term's equality never parks
                (100, 6, True),
                (20, 1, False),
                (19, 1, True),
                # Zero approved: one newcomer is already enough to park.
                # Per direction, on that count (the founder, 2026-10-01).
                (0, 1, True),
                (0, 0, False)):
            with self.subTest(baseline=baseline, changed=changed):
                self.assertIs(
                    exceeds_guard(changed=changed, baseline=baseline), parks)


class HangGuardReading(unittest.TestCase):
    """The hang guard's own cancellation, told from a product's, given only
    the cancellation and its span. The failures it witnesses (#930, round
    two): a guard cancellation a few milliseconds short on the client's
    clock read as the product's (a chance red on a correct product); and a
    product's own short timeout read as the guard (a defect excused)."""

    def test_the_GUARDS_CANCELLATION_is_read_by_its_SPAN(self):
        cancelled = psycopg.errors.QueryCanceled(
            "canceling statement due to statement timeout")
        for span, the_guards in ((9.990, True),     # the clock ran ahead
                                 (10.000, True),
                                 (9.400, False),
                                 (0.250, False)):   # #886's P4
            with self.subTest(span=span):
                self.assertIs(_the_guards_cancellation(cancelled, span),
                              the_guards)


class LivingAudienceEdges(_Campus, unittest.TestCase):
    """W3–W7, each on its own place of four fictional residents."""

    PLACES = {c: f"space-edge-{c}" for c in "abcde"}

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        _open_campus(cls)
        for c, place in cls.PLACES.items():
            with cls.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, loop.RELEASE, cls.ontology, place,
                     f"Edge Hall {c.upper()}"))
            for r in "abcd":
                _member(cls.conn, f"edge-{c}-{r}", place)

    def _own_notice(self, place):
        """`test_confession::_a_signed_notice`'s pattern on `place`."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
        drafted = draft.assess_and_draft(
            self.conn, tenant_id=T1, card_id=card, entities=[place],
            owner_ref=loop.DESK, now=NOW)
        notice = str(drafted["notice_id"])
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref=loop.SEAT,
                        reason="the outage affects this hall")
        out = self._beat(wire=loop.FakeWire())
        self.assertEqual(out["errors"], {}, out)
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE tenant_id=%s "
                        "AND notice_id=%s", (T1, notice))
            self.assertEqual(cur.fetchone()[0], "notice_active")
        return card, notice

    def _newcomers(self, c, letters):
        for r in letters:
            _member(self.conn, f"edge-{c}-new{r}", self.PLACES[c])

    def _connection(self):
        """A witness's own connection, under the hang guard. (No session
        `lock_timeout` of its own any more: its expiry would raise the same
        `LockNotAvailable` as the product's own yield, and could never be
        told apart from it; `statement_timeout` bounds lock waits too.)"""
        conn = psycopg.connect(db_util.DSN, autocommit=True,
                               cursor_factory=_GuardedCursor)
        self.addCleanup(conn.close)
        self.__dict__.setdefault("_witness_conns", []).append(conn)
        conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        conn.execute(f"SET statement_timeout='{HANG_GUARD}'")
        return conn

    def _deadlock_checks_out_of_the_way(self, organ_conn):
        """No session of this test is refused by a deadlock check from here
        on. Returns the check a console session would have had, in ms."""
        from packages.spine.api import console_api

        as_shipped = console_api._dsn()
        with psycopg.connect(as_shipped, autocommit=True) as hers:
            [check_ms] = hers.execute(
                "SELECT setting::int FROM pg_settings "
                "WHERE name = 'deadlock_timeout'").fetchone()
        options = conninfo_to_dict(as_shipped).get("options") or ""
        patient = make_conninfo(
            as_shipped, options=f"{options} -c deadlock_timeout=1h".strip())
        patched = mock.patch.object(console_api, "_dsn", lambda: patient)
        patched.start()
        self.addCleanup(patched.stop)
        organ_conn.execute("SET deadlock_timeout = '1h'")
        return check_ms

    def _lock_timeouts_of_park_writes(self, organ_conn, card, seen):
        """The lock timeout (ms) in force on each park write `organ_conn`
        makes on `card`, as PostgreSQL reaches the wait; `seen` is called at
        each. The name sorts after every other trigger's, so it fires last."""
        self.conn.execute(
            "CREATE FUNCTION public.zzzz_w5_reads_lock_timeout() "
            "RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN "
            "RAISE NOTICE 'w5 % %', NEW.card_id, (SELECT setting FROM "
            "pg_settings WHERE name = 'lock_timeout'); RETURN NEW; END $$")
        self.addCleanup(self.conn.execute, "DROP FUNCTION "
                        "public.zzzz_w5_reads_lock_timeout() CASCADE")
        self.conn.execute(
            "CREATE TRIGGER zzzz_w5_reads_lock_timeout BEFORE INSERT ON "
            "spine.escalation_tasks FOR EACH ROW EXECUTE FUNCTION "
            "public.zzzz_w5_reads_lock_timeout()")
        read = []

        def notice(diagnostic):
            words = (diagnostic.message_primary or "").split()
            if words[:2] == ["w5", card]:
                read.append(int(words[2]))
                seen()

        organ_conn.add_notice_handler(notice)
        return read

    def test_a_a_snapshot_with_NO_SEEDS_is_UNOBSERVABLE_never_GUESSED(self):
        """W3. The notice's snapshot is sealed as every snapshot before the
        seeds column was: the first look's own seal, with `seeds` withheld."""
        real = draft.seal_assessment

        def unseeded(conn, **kwargs):
            kwargs.pop("seeds", None)
            return real(conn, **kwargs)

        with mock.patch.object(draft, "seal_assessment", unseeded):
            card, notice = self._own_notice(self.PLACES["a"])
        self._newcomers("a", "abc")          # 3 of 4: far beyond the guard
        out = self._beat()
        self.assertIn({"notice_id": notice, "code": "seeds_unrecorded"},
                      out["last_inch"]["living_audience"]["unobservable"],
                      out["last_inch"])
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(self._seals(notice), [],
                         "a notice with no recorded seeds was observed")
        self.assertEqual(self._parks(card), [],
                         "a notice with no recorded seeds parked")

    @_judged_inside_the_hang_guard
    def test_b_TWO_WORKERS_record_one_delta_ONCE(self):
        """W4. Two workers compute the same over-guard delta together (after
        its real observation, each waits until the other has observed too),
        then both go to record it, and exactly one records.

        The wait is on the other worker's STEP, not on a clock (#874): it
        ends when the other worker observes, or when the other worker's
        pass ENDS without observing (then this one records alone, and the
        `passed` assertion below fails for the product's reason). Only a
        runner that brings neither about within `SLOW_BOUND` ends the test,
        and it ends it with `CannotJudge`.

        WHAT EACH WORKER DID is the verdict (#874, round two), not only how
        many seals there are: for this notice a pass records (`parked`), is
        refused by the once-only guard (`unchanged`), or yields on a lock
        (`LockNotAvailable`: a lock it would not or could not wait for).

        THE RECORD STEPS WAIT 8 s HERE, just under the hang guard, not the
        shipped 250 ms: in 250 ms a stall between "worker 1 is waiting" and
        worker 0's commit let that wait expire, and nothing overlapped. The
        shipped yield is W5's to prove.

        THE TWO RECORD STEPS OVERLAP BY CONSTRUCTION (#874, part B), on
        events and `pg_locks` only. Worker 0 records; worker 1's record step
        is gated until worker 0 is inside `open_task` (its digest written,
        the card held, nothing committed). Worker 0 is held there until
        `pg_locks` shows worker 1 waiting behind it, then released. If worker
        1's first pass has already ended when worker 0's park INSERT returns
        (it yielded: a product that takes the lock `NOWAIT`), worker 0
        is held again and worker 1 passes again at once: its reads before
        the lock run against worker 0's uncommitted record, its lock request
        is gated until worker 0 is held, and worker 0 is released only when
        `pg_locks` shows that pass waiting behind it. If pass 2 also yields
        without ever waiting (e.g., a lock taken `NOWAIT`), worker 0 holds
        uncommitted while worker 1 runs pass 3's pre-lock reads and releases
        pass 3's lock only after worker 0's pass has ended: a once-only guard
        read before the lock then records twice even with no wait (#933).
        Either way worker 1 read before worker 0 committed and goes on after
        it did, so a guard read before the lock, a product with no locks at
        all, and an ineffective guard each record twice. A worker whose last
        pass still yielded passes once more after both have ended. The verdict
        needs a pass of worker 1 that waited behind worker 0 and then went on;
        if none did, the run is `CannotJudge` (the overlap did not happen)."""
        from packages.spine.notify import living_audience

        card, notice = self._own_notice(self.PLACES["b"])
        self._newcomers("b", "abc")
        steps, passed, who = _Steps(), set(), threading.local()
        did = []                     # (worker, pass, what that pass did)
        real = living_audience.acquire_candidate
        real_observe = living_audience._observe
        real_lock = living_audience.lock_notice_parent
        real_open = living_audience.open_task
        workers = [self._connection(), self._connection()]
        watch = self._connection()
        pids = [c.info.backend_pid for c in workers]

        def together(*args, **kwargs):
            answer = real(*args, **kwargs)
            mine, other = who.worker, 1 - who.worker
            steps.mark(f"observed-{mine}")
            if not steps.until(f"observed-{other}", f"ended-{other}",
                               bound=SLOW_BOUND):
                steps.mark("too_slow")
                raise CannotJudge(
                    f"worker {other} neither observed nor ended within "
                    f"{SLOW_BOUND} s of worker {mine}'s observation")
            if f"observed-{other}" in steps.marked:
                passed.add(mine)
            return answer

        def what_it_did(conn, *, tenant_id, notice_id, now):
            try:
                out = real_observe(conn, tenant_id=tenant_id,
                                   notice_id=notice_id, now=now)
            except Exception as exc:
                if notice_id == notice:
                    did.append((who.worker, who.pass_no, type(exc).__name__))
                raise
            if notice_id == notice:
                did.append((who.worker, who.pass_no, out))
            return out

        def bounded(*names):
            if not steps.until(*names, bound=SLOW_BOUND):
                steps.mark("too_slow")
                raise CannotJudge(f"none of {names} within {SLOW_BOUND} s")

        def gate(cur, **kwargs):
            if (getattr(who, "worker", None) == 1
                    and kwargs.get("notice_id") == notice):
                if who.pass_no == 1:    # contend while worker 0 records
                    bounded("recording-0", "ended-0")
                elif who.pass_no == 2:  # contend while worker 0 is held
                    bounded("written-0", "ended-0")
                elif who.pass_no == 3:  # reads ran uncommitted; lock follows commit
                    steps.mark("at-lock-1-3")
                    bounded("ended-0")
            return real_lock(cur, **kwargs)

        def until_seen_waiting(pass_no):
            """Hold worker 0 until `pg_locks` shows worker 1's pass waiting
            on a lock worker 0's session holds, or that pass ending."""
            bound = time.monotonic() + SLOW_BOUND
            while True:
                [waiting] = watch.execute(
                    "SELECT EXISTS (SELECT 1 FROM pg_locks WHERE pid = %s "
                    "AND NOT granted AND %s = ANY(pg_blocking_pids(%s)))",
                    (pids[1], pids[0], pids[1])).fetchone()
                if waiting:
                    steps.mark(f"seen-1-{pass_no}")
                    return
                if steps.until(f"ended-1-{pass_no}", "contender-done",
                               bound=0.002):
                    return
                if time.monotonic() > bound:
                    steps.mark("too_slow")
                    raise CannotJudge(
                        f"worker 1's pass {pass_no} neither waited behind "
                        f"worker 0 nor ended within {SLOW_BOUND} s")

        def hold(cur, **kwargs):
            if (getattr(who, "worker", None) != 0
                    or kwargs.get("card_id") != card
                    or "recording-0" in steps.marked):
                return real_open(cur, **kwargs)
            steps.mark("recording-0")
            until_seen_waiting(1)
            out = real_open(cur, **kwargs)
            if "ended-1-1" in steps.marked and \
                    "contender-done" not in steps.marked:
                steps.mark("written-0")
                until_seen_waiting(2)
            if ("ended-1-2" in steps.marked
                    and "seen-1-2" not in steps.marked
                    and "contender-done" not in steps.marked):
                steps.mark("hold-for-3")
                if not steps.until("at-lock-1-3", "ended-1-3", "contender-done",
                                   bound=SLOW_BOUND):
                    steps.mark("too_slow")
                    raise CannotJudge(
                        f"worker 1's pass 3 neither reached its lock nor "
                        f"ended within {SLOW_BOUND} s")
            else:
                steps.mark("no-hold-for-3")
            return out

        def observe(worker, conn, pass_no=1):
            who.worker, who.pass_no = worker, pass_no
            try:
                return living_audience.observe_standing_notices(
                    conn, tenant_id=T1, now=NOW)
            finally:
                steps.mark(f"ended-{worker}")
                steps.mark(f"ended-{worker}-{pass_no}")

        def contender(conn):
            try:
                out = [observe(1, conn, 1)]
                if [o for w, n, o in did if (w, n) == (1, 1)] == [
                        "LockNotAvailable"]:
                    out.append(observe(1, conn, 2))
                if [o for w, n, o in did if (w, n) == (1, 2)] == [
                        "LockNotAvailable"]:
                    if not steps.until("hold-for-3", "no-hold-for-3", "ended-0",
                                       bound=SLOW_BOUND):
                        steps.mark("too_slow")
                        raise CannotJudge(
                            f"worker 0 neither held for pass 3 nor ended "
                            f"within {SLOW_BOUND} s")
                    if "hold-for-3" in steps.marked:
                        out.append(observe(1, conn, 3))
                return out
            finally:
                steps.mark("contender-done")

        with mock.patch.object(living_audience, "acquire_candidate",
                               together), \
                mock.patch.object(living_audience, "RECORD_LOCK_TIMEOUT",
                                  "8s"), \
                mock.patch.object(living_audience, "_observe", what_it_did), \
                mock.patch.object(living_audience, "lock_notice_parent",
                                  gate), \
                mock.patch.object(living_audience, "open_task", hold):
            with concurrent.futures.ThreadPoolExecutor(2) as pool:
                futures = [pool.submit(observe, 0, workers[0]),
                           pool.submit(contender, workers[1])]
                if not steps.until("ended-0", "contender-done", every=True,
                                   bound=3 * SLOW_BOUND):
                    raise CannotJudge(
                        f"the two workers' passes did not end within "
                        f"{3 * SLOW_BOUND} s")
                results = [f.result() for f in futures]
            if "too_slow" in steps.marked:
                raise CannotJudge(
                    f"a worker never reached a step it was sent to: {did}")
            # A worker whose last pass still yielded passes once more, now
            # that neither holds anything.
            for worker in (0, 1):
                mine = [o for w, _, o in did if w == worker]
                if mine and mine[-1] == "LockNotAvailable":
                    observe(worker, workers[worker], 4)
        self.assertEqual(len(passed), 2,
                         f"the two workers never observed together: {results}")
        self.assertEqual(sorted({w for w, _, _ in did}), [0, 1],
                         f"a worker's pass did not reach this notice: {did}")
        self.assertEqual(
            [o for _, _, o in did
             if o not in ("parked", "unchanged", "LockNotAvailable")], [],
            f"a worker's pass ended in neither a record, the guard's "
            f"refusal nor a yield: {did}")
        self.assertEqual([o for _, _, o in did].count("parked"), 1,
                         f"two workers recorded one delta twice: {did}")
        self.assertEqual(len(self._seals(notice)), 1,
                         f"two workers recorded one delta twice: {did}")
        [recorder] = [w for w, _, o in did if o == "parked"]
        self.assertEqual(
            [o for w, _, o in did if w != recorder][-1], "unchanged",
            f"the other worker never met the once-only guard (its last pass "
            f"must be refused by it): {did}")
        self.assertLessEqual(sum(o for _, o in self._parks(card)), 1,
                             "two workers opened two parks for one delta")
        overlapped = [n for w, n, o in did if w == 1 and o != "LockNotAvailable"
                      and f"seen-1-{n}" in steps.marked]
        if not overlapped:
            raise CannotJudge(
                f"no pass of worker 1 waited behind worker 0 and then went "
                f"on, so the two record steps never overlapped. This run "
                f"cannot judge: a runner too slow to overlap them and a "
                f"product whose second worker never waits behind the first "
                f"look the same here: {did}")

    @_judged_inside_the_hang_guard
    def test_c_a_NAMED_HUMANS_ANSWER_is_not_REFUSED_the_MACHINE_YIELDS(self):
        """W5. The organ is paused inside its record step, holding the card,
        until PostgreSQL shows the human's resolve of the old park blocked
        behind it; then it opens the new park, whose row the human holds.
        The machine must yield (its 250 ms lock timeout) before PostgreSQL's
        deadlock check (1 s) refuses the human.

        THE RACE IS JUDGED BY ITS TWO TIMERS' VALUES, NOT BY RUNNING THEM.
        PostgreSQL checks the human for a deadlock once, `deadlock_timeout`
        after she began to wait, and refuses her if the organ is waiting for
        her then. So the organ must have let go sooner than that, by
        `W5_MARGIN_MS`. Run against each other on a stalled machine the two
        timers refuse her on a correct product. Read at their source they
        cannot:

        - the lock timeout is the one PostgreSQL ENFORCES on the park write's
          own wait, however it was set: a trigger of this test's, the last to
          fire before the INSERT waits, reports it. Several park writes in
          one record step add up;
        - the deadlock check is the one a console session really gets, asked
          of a connection opened as the console opens hers.

        What the machine does itself while it holds her card delays its yield
        as well. The statements it sends there are listed, and the CPU time it
        uses, from taking the card to the end of its pass, is added to the lock
        timeout: that is the thread's own, and a stalled machine spends none.

        Everything else then really happens, with both sessions' deadlock
        checks out of the way: she waits behind the organ, the organ yields,
        she is answered, the attempt that yielded leaves nothing, the next
        beat records. A human refused by anything is the product's FAIL, at
        any delay."""
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        from packages.spine.notify import living_audience

        card, notice = self._own_notice(self.PLACES["c"])
        self._newcomers("c", "a")
        self.assertEqual(self._beat()["errors"], {})
        parks = self._parks(card)
        self.assertEqual([o for _, o in parks], [True], "no first park")
        first = parks[0][0]
        with self.conn.cursor() as cur:
            cur.execute("SELECT kind FROM spine.escalation_tasks WHERE "
                        "tenant_id=%s AND card_id=%s AND resolved_at IS NULL",
                        (T1, card))
            self.assertEqual(cur.fetchall(), [(PARK_KIND,)],
                             "another open task on the card masks the race")
        self._newcomers("c", "b")            # a second over-guard delta
        sealed = len(self._seals(notice))
        # The application's own exception, not an opaque 500: a refusal
        # names its own error in the failure message.
        client = TestClient(app, raise_server_exceptions=True)
        self.addCleanup(client.close)
        signed = client.post("/api/console/session/login",
                             json={"handle": loop.SEAT, "password": loop.PW})
        self.assertEqual(signed.status_code, 200, signed.text)
        # THE ORDER IS FORCED, NOT CAUGHT (#874). (1) The organ, inside its
        # record step and holding the card, marks `holding` and then BLOCKS
        # on `release` — an event, no clock. (2) Only then is the human's
        # request started, after the database itself refuses a NOWAIT lock
        # on the card. (3) The organ is released only when `pg_locks` shows
        # the human waiting behind it. PostgreSQL raises no notification
        # when a backend BEGINS to wait, so step (3) has to read `pg_locks`
        # again and again; between reads it waits on the human's own
        # `ended` step, so a request that completes without ever waiting
        # ends the watch at once, as a product failure. No deadline decides
        # the verdict: `SLOW_BOUND` only turns a runner that never got there
        # into `CannotJudge`. (4) The organ's park write reports the lock
        # timeout it waits under (the docstring).
        organ_conn, watch = self._connection(), self._connection()
        organ_pid = organ_conn.info.backend_pid
        steps, result = _Steps(), {}
        her_check_ms = self._deadlock_checks_out_of_the_way(organ_conn)
        sent, while_she_waits, held_since, computing_ms = [], [], [], []

        def note(text):
            sent.append(text)
            if text.startswith(CARD_LOCK) and "holding" not in steps.marked:
                held_since[:] = [time.thread_time()]

        self.enterContext(noted_statements(organ_conn, note))
        slept = self.enterContext(noted_sleeps())

        def at_the_park_write():
            took_the_card = max((i for i, text in enumerate(sent)
                                 if text.startswith(CARD_LOCK)), default=-1)
            while_she_waits.append([" ".join(text.split()[:3])
                                    for text in sent[took_the_card + 1:]])
            steps.mark("park_write")

        yields_after_ms = self._lock_timeouts_of_park_writes(
            organ_conn, card, at_the_park_write)

        def in_time():
            """Whether the organ lets go of her before her own check: a lock
            timeout of 0 waits for ever."""
            return (all(yields_after_ms) and sum(yields_after_ms)
                    + W5_MARGIN_MS <= her_check_ms)
        real_open = living_audience.open_task

        def paused(cur, **kwargs):
            if kwargs.get("card_id") != card:
                return real_open(cur, **kwargs)
            steps.mark("holding")
            steps.until("release")
            return real_open(cur, **kwargs)

        def organ():
            try:
                result["organ"] = living_audience.observe_standing_notices(
                    organ_conn, tenant_id=T1, now=NOW)
            finally:
                computing_ms.extend(1000 * (time.thread_time() - since)
                                    for since in held_since)
                steps.mark("organ_ended")

        def human():
            try:
                r = client.post(f"/api/console/stale/{first}/resolve",
                                json={"reason": "checked the housing feed; "
                                                "the newcomer is real"})
                result["human"] = (r.status_code, r.text)
            except Exception as exc:  # what the server would answer 500 to
                result["human"] = (500, type(exc).__name__)
                result["human_refused_by"] = exc
            finally:
                steps.mark("human_ended")

        def human_waits_since():
            """When the human's request began waiting on a lock the organ
            holds, by the database's clock, or None while nobody does."""
            return watch.execute(
                "SELECT min(l.waitstart) FROM pg_locks l WHERE NOT l.granted "
                "AND %s = ANY(pg_blocking_pids(l.pid))",
                (organ_pid,)).fetchone()[0]

        def organ_waits_since():
            """When the organ's own session began waiting on a lock, by the
            database's clock, or None while it does not wait."""
            return watch.execute(
                "SELECT min(waitstart) FROM pg_locks WHERE pid = %s "
                "AND NOT granted", (organ_pid,)).fetchone()[0]

        human_started, organ_waited = False, False
        with mock.patch.object(living_audience, "open_task", paused):
            threading.Thread(target=organ, daemon=True).start()
            try:
                if not steps.until("holding", "organ_ended",
                                   bound=SLOW_BOUND):
                    raise CannotJudge(
                        f"the organ did not reach its park write within "
                        f"{SLOW_BOUND} s")
                self.assertIn("holding", steps.marked,
                              f"the organ's pass ended without reaching its "
                              f"park write: {result}")
                try:
                    with watch.transaction():
                        held = watch.execute(
                            "SELECT 1 FROM spine.cards WHERE tenant_id=%s "
                            "AND card_id=%s FOR NO KEY UPDATE NOWAIT",
                            (T1, card)).fetchone()
                except psycopg.errors.LockNotAvailable:
                    pass
                else:
                    self.fail("the organ reached its park write NOT holding "
                              "the card (another session locked it at once"
                              f"{'' if held else '; the card was not read'}"
                              "): a named person's resolve has nothing to "
                              "wait on, and the yield is not witnessed")
                threading.Thread(target=human, daemon=True).start()
                human_started = True
                bound = time.monotonic() + SLOW_BOUND
                while True:
                    if human_waits_since() is not None:
                        break
                    if steps.until("human_ended", bound=0.002):
                        self.fail(
                            "the human's resolve completed while the organ "
                            "held the card, and the database never showed "
                            f"it waiting behind the organ: {result}")
                    if time.monotonic() > bound:
                        raise CannotJudge(
                            f"the human's request did not reach its lock "
                            f"wait within {SLOW_BOUND} s")
                steps.mark("release")
                bound = time.monotonic() + SLOW_BOUND
                while True:
                    organ_waited |= organ_waits_since() is not None
                    if steps.until("park_write", "organ_ended", bound=0.002):
                        break
                    if time.monotonic() > bound:
                        raise CannotJudge(
                            f"the organ neither waited nor ended within "
                            f"{SLOW_BOUND} s of its release")
                if not in_time():           # both would only wait it out
                    organ_conn.cancel()
            finally:
                steps.mark("release")
                ended = steps.until(
                    "organ_ended",
                    *(("human_ended",) if human_started else ()),
                    every=True, bound=SLOW_BOUND)
        if not ended:
            raise CannotJudge(
                f"the organ and the human did not finish within {SLOW_BOUND} "
                f"s of the organ's release: {result}")
        self.assertTrue(
            in_time(),
            f"the machine does not yield to a named person in time: its park "
            f"write waits {yields_after_ms} ms for her, and her own deadlock "
            f"check refuses her after {her_check_ms} ms: {result}")
        [computed_ms] = computing_ms
        self.assertLessEqual(
            sum(yields_after_ms) + computed_ms + W5_MARGIN_MS, her_check_ms,
            f"the machine computes for {computed_ms:.0f} ms while it holds the "
            f"card a named person waits for, and lets go of her "
            f"{sum(yields_after_ms)} ms after that: too late for her own "
            f"deadlock check at {her_check_ms} ms")
        self.assertFalse(
            organ_waited and not yields_after_ms,
            f"the organ waited for a named person outside its park write, "
            f"under a lock timeout nothing here has read: {result}")
        self.assertEqual(result.get("human", (None,))[0], 200,
                         f"a named person's answer did not get 200: {result}")
        self.assertIn({"notice_id": notice, "error": "LockNotAvailable"},
                      result["organ"]["errors"], result)
        self.assertEqual(len(self._seals(notice)), sealed,
                         "the attempt that yielded left a seal")
        self.assertEqual(self._beat()["errors"], {})
        self.assertEqual(len(self._seals(notice)), sealed + 1,
                         "the next beat did not record the second delta")
        parks = self._parks(card)
        self.assertEqual([o for _, o in parks], [False, True], parks)
        self.assertEqual(parks[0][0], first)
        self.assertEqual(
            (while_she_waits, slept), ([WHILE_SHE_WAITS], []),
            "what the machine does while it holds the card she waits for is "
            "added to its yield, and her own check does not wait for it")

    def test_d_a_NON_FICTIONAL_tenant_is_ENCLOSED_and_NOTHING_is_read(self):
        """W6. A carve-out under the doctrine's §5: a privacy boundary."""
        card, notice = self._own_notice(self.PLACES["d"])
        self._newcomers("d", "abc")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET synthetic = false "
                        "WHERE tenant_id = %s", (T1,))
        self.addCleanup(self.conn.execute,
                        "UPDATE spine.tenants SET synthetic = true "
                        "WHERE tenant_id = %s", (T1,))
        out = self._beat()
        self.assertEqual(out["last_inch"]["living_audience"],
                         {"enclosed": "not_fictional"}, out["last_inch"])
        # The one lawful error of a beat on a non-synthetic tenant (door
        # 4774's re-check, A1): the governed handoff's own enclosure.
        self.assertEqual(set(out["errors"]), {"emergency_handoff"}, out)
        self.assertTrue(out["errors"]["emergency_handoff"].startswith(
            "HandoffRefused: "), out["errors"])
        self.assertEqual(self._seals(notice), [])
        self.assertEqual(self._parks(card), [])

    def test_e_a_seed_that_is_NOT_NAME_SHAPED_is_REFUSED_and_NOTHING_sealed(
            self):
        """W7. Seeds sealed into an INSERT-only row are held to the same
        name shape as everything else `seal_assessment` seals."""
        place = self.PLACES["e"]
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
        audience = people.dedupe(people.Audience(
            recipients=(people.Recipient(
                member_ref="edge-e-a", entity_ref=place,
                entity_path=((place, "contains", place),),
                relation="residence", source="sis.housing",
                as_of=NOW - timedelta(hours=1),
                membership_ref=str(uuid.uuid4())),),
            tenant_id=T1, card_id=card, release_id=loop.RELEASE,
            ontology_release=self.ontology,
            freshness_threshold_seconds=172800,
            thresholds={"depth_bound": draft.DEPTH_BOUND,
                        "doubt_expansion": {"doubt": False,
                                            "relations": None}}))

        def seal(seeds):
            return people.seal_assessment(
                self.conn, audience=audience,
                criteria_version=draft.CRITERIA_VERSION,
                registry_thresholds={
                    "magnitude_seeds": people.NO_MAGNITUDE_SEEDS,
                    "doubt_expansion_ceiling":
                        people.NO_DOUBT_EXPANSION_CEILING},
                seeds=seeds)

        def sealed():
            with self.conn.cursor() as cur:
                cur.execute("SELECT seeds FROM spine.impact_snapshots "
                            "WHERE tenant_id=%s AND card_id=%s", (T1, card))
                snapshots = [s for (s,) in cur.fetchall()]
                cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                            "tenant_id=%s AND card_id=%s AND "
                            "literal='impact.assessed'", (T1, card))
                return snapshots, cur.fetchone()[0]

        for bad in (["space edge e"], [""], [place + "\x07"], [], place, [7]):
            with self.subTest(seeds=bad):
                with self.assertRaises(ValueError):
                    seal(bad)
        self.assertEqual(sealed(), ([], 0),
                         "a refused seed left a snapshot or a staged seal")
        # The control: the same audience with a lawful seed IS sealed, and
        # the column holds exactly what was given.
        seal([place])
        self.assertEqual(sealed(), ([[place]], 1))


class LivingAudienceJourney(_Campus, unittest.TestCase):
    """W1 — end to end: a member reports, the worker beats on its own, a
    named person uses the routes, and the verifier we publish checks it all."""

    _report = loop.LivingLoop._report
    _notice_of = loop.LivingLoop._notice_of
    _sign_in = loop.LivingLoop._sign_in
    _authority = loop.LivingLoop._authority
    _skeptic = loop.LivingLoop._skeptic

    #: 4 fixture residents + these 15 + the declaration-only member = 20
    #: approved, so a `>=` in the percent term parks leg 2's single newcomer
    #: (1 × 20 ≥ 20) where the strict guard does not (door 4774's A2).
    RESIDENTS = tuple(f"loop-res{chr(97 + i)}" for i in range(15))
    DECLARED = "loop-decl"
    NEWCOMERS = {"loop-newa": "+12015550190", "loop-newb": "+12015550191",
                 "loop-newc": "+12015550192"}

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        _open_campus(cls)
        for i, ref in enumerate(cls.RESIDENTS):
            _member(cls.conn, ref, HALL, "+1201" + f"55501{60 + i}")
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.declared_dependencies (tenant_id, "
                "member_ref, target_ref, target_kind, relation, placed_at) "
                "VALUES (%s,%s,%s,'space','depends on it',%s)",
                (T1, cls.DECLARED, HALL, NOW - timedelta(days=5)))

    def _held_parks(self, card):
        """The park tasks the card's holds read shows open."""
        r = self.client.get(f"/api/console/cards/{card}/holds")
        self.assertEqual(r.status_code, 200, r.text)
        return [t["task_id"] for t in r.json()["open_tasks"]
                if t["kind"] == PARK_KIND]

    def _organ_seal(self, notice, count, *, classification, added, dropped,
                    observed):
        seals = self._seals(notice)
        self.assertEqual(len(seals), count,
                         f"expected exactly {count} organ seal(s): {seals}")
        actor_type, seal = seals[-1]
        self.assertEqual(actor_type, ACTOR[0])
        self.assertEqual(sorted(seal), SEAL_KEYS, seal)
        self.assertEqual(seal["notice_id"], notice)
        self.assertEqual(seal["approval_id"], self.approval)
        self.assertEqual(seal["classification"], classification, seal)
        self.assertEqual(seal["delta"], {"added": added, "dropped": dropped})
        self.assertEqual(
            seal["approved_count"], 20,
            "approved_count is the approved audience STILL OWED (the signed "
            "members less any self-withdrawal): all 20 the approval bound")
        self.assertEqual(seal["observed_count"], observed)
        self.assertEqual(seal["cause"], _cause(added, dropped, 20))
        return seal

    def test_a_CHANGED_AUDIENCE_beyond_the_guard_PARKS_and_NOTHING_is_sent(
            self):
        sign, _, ca_path = self._authority()
        outs = []

        def beat(**kwargs):
            out = self._beat(sign=sign, **kwargs)
            self.assertEqual(out["errors"], {}, out)
            outs.append(out)
            return out

        # ── leg 0: a member reports, the worker drafts, a named human signs,
        # the worker sends: a standing notice.
        card = self._report("Loop Hall lost power on every floor.")
        beat()
        notice, state = self._notice_of(card)
        self.assertEqual(state, "draft")
        self._sign_in()
        digest = next(
            n["rendering_hash"]
            for n in self.client.get(
                f"/api/console/cards/{card}/notices").json()["notices"]
            if n["notice_id"] == notice
        )
        signed = self.client.post(f"/api/console/notices/{notice}/approve",
                                  json={"reason": "residents need the "
                                                  "guidance",
                                        "rendering_hash": digest})
        self.assertEqual(signed.status_code, 200, signed.text)
        beat(wire=loop.FakeWire())
        self.assertEqual(self._notice_of(card)[1], "notice_active")
        with self.conn.cursor() as cur:
            cur.execute("SELECT approval_id::text FROM spine.notices WHERE "
                        "tenant_id=%s AND notice_id=%s", (T1, notice))
            self.approval = cur.fetchone()[0]

        # ── leg 1: nothing changed, nothing is sealed.
        beat()
        self.assertEqual(self._seals(notice), [],
                         "an unchanged audience sealed an observation")
        self.assertEqual(self._held_parks(card), [])

        # ── leg 2: one newcomer; 1 of 20 does not exceed 1/20, so it is
        # logged and nothing goes out (the founder, dated 2026-09-30).
        _member(self.conn, "loop-newa", HALL, self.NEWCOMERS["loop-newa"])
        beat()
        seal = self._organ_seal(notice, 1, classification="within_guard",
                                added=1, dropped=0, observed=21)
        self.assertIsNone(seal["task_id"])
        self.assertEqual(self._held_parks(card), [])

        # ── leg 3: two more, on a beat with NO understanding seam — the park
        # needs no mind.
        for ref in ("loop-newb", "loop-newc"):
            _member(self.conn, ref, HALL, self.NEWCOMERS[ref])
        wire = loop.FakeWire()
        out = beat(wire=wire, understanding=False)
        self.assertIn("unconfigured", out["understanding"], out)
        seal = self._organ_seal(notice, 2, classification="parked", added=3,
                                dropped=0, observed=23)
        self.assertIsNotNone(seal["task_id"])
        self.assertEqual(self._held_parks(card), [seal["task_id"]])
        stale = self.client.get("/api/console/stale")
        self.assertEqual(stale.status_code, 200, stale.text)
        self.assertIn(seal["task_id"], [t["task_id"] for t in
                                         stale.json()["tasks"]
                                         if t["kind"] == PARK_KIND])
        self.assertEqual(set(wire.sent) & set(self.NEWCOMERS.values()),
                         set(), "the changed audience was sent to")
        task = seal["task_id"]

        # ── leg 4: the same delta does not park again.
        beat()
        beat()
        self.assertEqual(len(self._seals(notice)), 2)
        self.assertEqual(self._parks(card), [(task, True)])

        # ── leg 5: a named human answers; the answered delta stays answered.
        answered = self.client.post(
            f"/api/console/stale/{task}/resolve",
            json={"reason": "checked the housing feed; the three newcomers "
                            "are real"})
        self.assertEqual(answered.status_code, 200, answered.text)
        beat()
        beat()
        self.assertEqual(len(self._seals(notice)), 2)
        self.assertEqual(self._parks(card), [(task, False)])

        # ── leg 6: two approved residents leave, and two of the newcomers go
        # again: the departure ALONE exceeds the guard (2 of 20), while the
        # one addition left does not — "in either direction".
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.memberships SET superseded_at = now() "
                        "WHERE tenant_id=%s AND member_ref = ANY(%s) AND "
                        "superseded_at IS NULL",
                        (T1, [loop.OKAFOR, loop.TAM, "loop-newb",
                              "loop-newc"]))
        beat()
        seal = self._organ_seal(notice, 3, classification="parked", added=1,
                                dropped=2, observed=19)
        self.assertEqual(self._parks(card),
                         [(task, False), (seal["task_id"], True)])

        # ── leg 7: the declaration-only member revokes their own
        # declaration. Nobody owes them the notice any more and nobody
        # observes them: nothing new to record.
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.declared_dependencies SET revoked_at = "
                        "now() WHERE tenant_id=%s AND member_ref=%s",
                        (T1, self.DECLARED))
        beat()
        self.assertEqual(len(self._seals(notice)), 3,
                         "a self-withdrawal was recorded as a departure")

        # ── leg 8: no person where it could travel.
        refs = [loop.WREN, loop.OKAFOR, loop.NADIA, loop.TAM, self.DECLARED,
                *self.RESIDENTS, *self.NEWCOMERS]
        told = (json.dumps([s for _, s in self._seals(notice)])
                + json.dumps([o["last_inch"] for o in outs]))
        self.assertEqual([r for r in refs if r in told], [])

        # ── leg 9: the published verifier, in its own process.
        events = self._skeptic(card, ca_path)
        self.assertEqual(
            [e["payload"]["classification"] for e in events
             if e["literal"] == "impact.reassessed"
             and e["payload"]["notice_id"] == notice],
            ["within_guard", "parked", "parked"])


if __name__ == "__main__":
    unittest.main()
