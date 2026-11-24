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
up, the fixture raises `RunnerTooSlow`, an ERROR by name, never a product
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

from packages.spine import worker
from packages.spine.criteria import people
from packages.spine.notify import draft
from packages.spine.notify.audience_delta import _SEEDS
from packages.spine.notify.compose import record_approval
from packages.spine.tests import db_util
from packages.spine.tests import test_living_loop as loop

T1, HALL, NOW = loop.T1, loop.HALL, loop.NOW
PARK_KIND = "living_audience_parked"
ACTOR = ("system_job", "notify.living_audience")
SEAL_KEYS = ["approval_id", "approved_count", "cause", "classification",
             "delta", "notice_id", "observed_count", "task_id"]
#: Row 6's numbers, read from the ONE copy the build reuses (D-14).
P, Q, ABSOLUTE = _SEEDS["D048-row6"]
#: How long a fixture waits for a runner to reach a step it has already been
#: told to take. A bound on the MACHINE, never on the product: its expiry
#: raises `RunnerTooSlow`, which says nothing of what the product does.
SLOW_BOUND = 120


class RunnerTooSlow(Exception):
    """Raised by a fixture, never by the product: this runner did not set
    the witness's state up within `SLOW_BOUND` (or within the timing the
    race itself requires), so the run judges nothing. It is not an
    `AssertionError`, so unittest reports it as an ERROR, never a FAIL."""


class HangGuardFired(RunnerTooSlow):
    """A statement on a witness's own connection ran past the witnesses'
    hang guard (`HANG_GUARD`, a `statement_timeout`) and was cancelled. A
    runner that slow, or a hang, cannot be judged: whatever the pass then
    reported, the test ends here, by this name (#874, round two)."""


#: The witnesses' hang guard: no statement of theirs runs longer. One
#: statement on this fictional campus takes milliseconds; the guard only
#: decides how soon a hang is reported, since its expiry is `HangGuardFired`.
HANG_GUARD_MS = 10_000
HANG_GUARD = f"{HANG_GUARD_MS}ms"
#: The connections whose statement the guard has cancelled.
_GUARD_CANCELLED = weakref.WeakSet()
#: Witness connection -> the side connection its TestCase made beside it
#: (on the database that TestCase built), on which a cancellation is read.
_GUARD_SIDE = weakref.WeakKeyDictionary()


class _GuardedCursor(psycopg.Cursor):
    """Every cursor of a witness's connection. When one of its statements is
    cancelled by a statement timeout, it reads — before re-raising, while
    its session sends nothing else, on the side connection its TestCase
    made — the session's `pg_stat_activity` row: the cancelled statement's
    start and the moment it was cancelled, by the server's clock. The
    connection is marked as the hang guard's ONLY if that statement ran at
    least `HANG_GUARD_MS` on the server. A statement timeout shorter than
    the guard — one the product set (#874, round three) — cannot produce
    that, and the guard always does; with no side connection nothing is
    marked, and the product is judged. The exception is re-raised either
    way: the product still sees its own exception, the fixture knows whose
    it was."""

    def execute(self, *args, **kwargs):
        try:
            return super().execute(*args, **kwargs)
        except psycopg.errors.QueryCanceled as exc:
            side = _GUARD_SIDE.get(self.connection)
            if "statement timeout" in str(exc) and side is not None:
                [ran] = side.execute(
                    "SELECT extract(epoch FROM state_change - query_start) "
                    "* 1000 FROM pg_stat_activity WHERE pid = %s",
                    (self.connection.info.backend_pid,)).fetchone()
                if ran is not None and ran >= HANG_GUARD_MS:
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


class _StampedWrite:
    """The organ's cursor, handed on to its park write. Immediately BEFORE
    that write's INSERT it reads, on the same cursor inside the organ's own
    transaction, the lock timeout in force for the INSERT — whatever the
    record step or `open_task` itself set — which is what PostgreSQL will
    enforce on it (#874, round three). Right AFTER the INSERT returns or
    raises, and before its next statement, it reads the organ's own
    `pg_stat_activity` row on another connection: the server's start of
    that very INSERT (`query_start`), its end and its text."""

    def __init__(self, cur, *, clock, pid, steps):
        self._cur, self._clock, self._pid, self._steps = cur, clock, pid, steps

    def __getattr__(self, name):
        return getattr(self._cur, name)

    def execute(self, query, *args, **kwargs):
        if ("write" in self._steps.marked or not str(query).lstrip()
                .startswith("INSERT INTO spine.escalation_tasks")):
            return self._cur.execute(query, *args, **kwargs)
        [lt] = self._cur.execute(
            "SELECT setting::int FROM pg_settings WHERE name = "
            "'lock_timeout'").fetchone()
        granted = False
        try:
            out = self._cur.execute(query, *args, **kwargs)
            granted = True
            return out
        finally:
            start, end, text = self._clock.execute(
                "SELECT query_start, state_change, query FROM "
                "pg_stat_activity WHERE pid = %s", (self._pid,)).fetchone()
            self._steps.mark("write", {
                "start": start, "end": end, "text": text,
                "granted": granted, "lock_timeout_ms": lt})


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
        if "_guard_side" not in self.__dict__:
            # One plain connection per witness, on this class's database,
            # where the hang guard reads a cancellation (`_GuardedCursor`).
            self._guard_side = psycopg.connect(db_util.DSN, autocommit=True)
            self.addCleanup(self._guard_side.close)
        _GUARD_SIDE[conn] = self._guard_side
        conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        conn.execute(f"SET statement_timeout='{HANG_GUARD}'")
        return conn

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
        and it ends it with `RunnerTooSlow`.

        WHAT EACH WORKER DID is the verdict (#874, round two), not only how
        many seals there are. A worker's pass, for this notice, either
        records (`parked`), reaches the once-only guard and is refused by it
        (`unchanged`), or yields on the card (`LockNotAvailable`, its 250 ms
        record lock timeout, when the other's record step outlasts it). A
        worker that yielded gets one more pass after both have ended, and
        that pass MUST meet the guard. So however long the first record step
        takes, the second worker reaches the guard: with the guard gone, it
        records the delta a second time and this witness fails."""
        from packages.spine.notify import living_audience

        card, notice = self._own_notice(self.PLACES["b"])
        self._newcomers("b", "abc")
        steps, passed, who = _Steps(), set(), threading.local()
        did = []                         # (worker, what its pass did)
        real = living_audience.acquire_candidate
        real_observe = living_audience._observe

        def together(*args, **kwargs):
            answer = real(*args, **kwargs)
            mine, other = who.worker, 1 - who.worker
            steps.mark(f"observed-{mine}")
            if not steps.until(f"observed-{other}", f"ended-{other}",
                               bound=SLOW_BOUND):
                steps.mark("too_slow")
                raise RunnerTooSlow(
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
                    did.append((who.worker, type(exc).__name__))
                raise
            if notice_id == notice:
                did.append((who.worker, out))
            return out

        def observe(worker, conn):
            who.worker = worker
            try:
                return living_audience.observe_standing_notices(
                    conn, tenant_id=T1, now=NOW)
            finally:
                steps.mark(f"ended-{worker}")

        workers = [self._connection(), self._connection()]
        with mock.patch.object(living_audience, "acquire_candidate",
                               together), \
                mock.patch.object(living_audience, "_observe", what_it_did):
            with concurrent.futures.ThreadPoolExecutor(2) as pool:
                futures = [pool.submit(observe, i, c)
                           for i, c in enumerate(workers)]
                if not steps.until("ended-0", "ended-1", every=True,
                                   bound=2 * SLOW_BOUND):
                    raise RunnerTooSlow(
                        f"the two workers' passes did not end within "
                        f"{2 * SLOW_BOUND} s")
                results = [f.result() for f in futures]
            if "too_slow" in steps.marked:
                raise RunnerTooSlow(
                    f"one worker never reached its observation: {results}")
            first = list(did)
            # A worker that yielded meets the guard on its next pass, which
            # runs now that neither holds the card.
            for worker, outcome in first:
                if outcome == "LockNotAvailable":
                    observe(worker, workers[worker])
        self.assertEqual(len(passed), 2,
                         f"the two workers never observed together: {results}")
        self.assertEqual(sorted(w for w, _ in first), [0, 1],
                         f"a worker's pass did not reach this notice: {did}")
        self.assertEqual(
            [o for _, o in did
             if o not in ("parked", "unchanged", "LockNotAvailable")], [],
            f"a worker's pass ended in neither a record, the guard's "
            f"refusal nor a yield: {did}")
        self.assertEqual([o for _, o in did].count("parked"), 1,
                         f"two workers recorded one delta twice: {did}")
        self.assertEqual(len(self._seals(notice)), 1,
                         f"two workers recorded one delta twice: {did}")
        [recorder] = [w for w, o in did if o == "parked"]
        self.assertEqual(
            [o for w, o in did if w != recorder][-1], "unchanged",
            f"the other worker never met the once-only guard (its last pass "
            f"must be refused by it): {did}")
        self.assertLessEqual(sum(o for _, o in self._parks(card)), 1,
                             "two workers opened two parks for one delta")

    @_judged_inside_the_hang_guard
    def test_c_a_NAMED_HUMANS_ANSWER_is_not_REFUSED_the_MACHINE_YIELDS(self):
        """W5. The organ is paused inside its record step, holding the card,
        until PostgreSQL shows the human's resolve of the old park blocked
        behind it; then it opens the new park, whose row the human holds.
        The machine must yield (its 250 ms lock timeout) before PostgreSQL's
        deadlock check (1 s) refuses the human.

        WHO WON THE RACE IS READ FROM THE DATABASE (#874, round two). The
        human's deadlock check runs `dt` after the human began waiting; the
        organ yields `lt` after its park write began to wait. So the race can
        be judged only when the park write began within `dt - lt` of the
        human's wait. `lt` is read on the organ's own cursor, inside its own
        transaction, immediately before the park write's INSERT — whatever
        the record step or `open_task` set, what PostgreSQL enforces on that
        statement (#874, round three) — `dt` from the server, the human's wait
        from `pg_locks`, and the park write's start from the organ's own
        `pg_stat_activity` row (`_StampedWrite`). A park write that began
        later — a stalled runner, whoever spent the time — is
        `RunnerTooSlow` whatever the human then got. So is a human refused by
        `DeadlockDetected` while the park write was granted: the organ was
        still waiting at the human's check and had not timed out, so its wait
        began after `dt - lt` (lock timeout runs from the wait's start). A
        machine whose `lt` is not below `dt` cannot win on any runner: no
        timing is blamed, and the product assertions decide."""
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
        # The application's own exception, not an opaque 500: the human's
        # refusal is classed by it (`DeadlockDetected` or not).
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
        # into `RunnerTooSlow`. (4) Who then won is read from the database
        # (the docstring).
        organ_conn, watch, clock = (self._connection(), self._connection(),
                                    self._connection())
        organ_pid = organ_conn.info.backend_pid
        steps, result = _Steps(), {}
        real_open = living_audience.open_task

        def paused(cur, **kwargs):
            if kwargs.get("card_id") != card:
                return real_open(cur, **kwargs)
            steps.mark("holding")
            steps.until("release")
            return real_open(_StampedWrite(cur, clock=clock, pid=organ_pid,
                                           steps=steps), **kwargs)

        def organ():
            try:
                result["organ"] = living_audience.observe_standing_notices(
                    organ_conn, tenant_id=T1, now=NOW)
            finally:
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

        human_started, waitstart = False, None
        with mock.patch.object(living_audience, "open_task", paused):
            threading.Thread(target=organ, daemon=True).start()
            try:
                if not steps.until("holding", "organ_ended",
                                   bound=SLOW_BOUND):
                    raise RunnerTooSlow(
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
                    waitstart = human_waits_since()
                    if waitstart is not None:
                        break
                    if steps.until("human_ended", bound=0.002):
                        self.fail(
                            "the human's resolve completed while the organ "
                            "held the card, and the database never showed "
                            f"it waiting behind the organ: {result}")
                    if time.monotonic() > bound:
                        raise RunnerTooSlow(
                            f"the human's request did not reach its lock "
                            f"wait within {SLOW_BOUND} s")
            finally:
                steps.mark("release")
                ended = steps.until(
                    "organ_ended",
                    *(("human_ended",) if human_started else ()),
                    every=True, bound=SLOW_BOUND)
        if not ended:
            raise RunnerTooSlow(
                f"the organ and the human did not finish within {SLOW_BOUND} "
                f"s of the organ's release: {result}")
        # WHO WON, BY THE DATABASE (the docstring): the race is judged only
        # when the park write began within `dt - lt` of the human's wait.
        [dt] = watch.execute("SELECT setting::int FROM pg_settings WHERE "
                             "name = 'deadlock_timeout'").fetchone()
        write = steps.marked.get("write")
        lt = None if write is None else write["lock_timeout_ms"]
        if write is not None and 0 < lt < dt:
            if not write["text"].lstrip().startswith(
                    "INSERT INTO spine.escalation_tasks"):
                raise RuntimeError(f"the fixture stamped another statement "
                                   f"than the park write: {write['text']!r}")
            began = (write["start"] - waitstart).total_seconds()
            budget = (dt - lt) / 1000
            deadlocked = isinstance(result.get("human_refused_by"),
                                    psycopg.errors.DeadlockDetected)
            if began > budget or (deadlocked and write["granted"]):
                raise RunnerTooSlow(
                    f"the organ's park write began {began:.3f} s after the "
                    f"human began waiting (the database's clock); the race "
                    f"is judged only within {budget:.3f} s (deadlock_timeout "
                    f"{dt} ms less the organ's lock_timeout {lt} ms)"
                    + ("; the human was refused by the deadlock check while "
                       "the park write, granted, had not timed out: its wait "
                       "began later still" if deadlocked else "")
                    + f". Too slow to judge, which says nothing of the "
                    f"product: {result}")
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
        signed = self.client.post(f"/api/console/notices/{notice}/approve",
                                  json={"reason": "residents need the "
                                                  "guidance"})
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
