"""J-3.delivery · JOURNEY 3'S FAILURE PATH — AN AMBIGUOUS SEND IS
RECONCILED, RESENT ONCE OR HANDED TO A HUMAN, walked as one story across
the worker, the console and a stranger's process.

**THE UNIT.** The capability ledger's J-3.delivery row
(`exchange/CAPABILITY_LEDGER.md:234`) says "An ambiguous send is terminal
with no reconcile", and that "the last-inch sweep opens no task" for a
person with a single row, an ambiguous one; G-A10-b (`:182`) asks for
"the 15-minute reconcile-or-escalate window". This module witnesses what
main's reconcile does with an `outcome_ambiguous` send, on the living
loop's campus, through the worker's own beats: RECONCILED and RESENT ONCE,
the two ways out of ambiguity the reconcile names (`send.py:1846-1847`),
and EXHAUSTED, where a row still ambiguous after its one resend stays
ambiguous and the person's task opens for a human. It claims no state
move: a row moves only at a landing whose door cites the witness
(`CAPABILITY_LEDGER.md:86-101`), and J-3.delivery and G-A10-b are left as
the ledger has them.

**ONE METHOD, ON PURPOSE** (journey 3's reason): every beat is campus-wide,
so a leg split into its own test would be walked by another test's beat,
and the stranger's export at the end must carry every leg.

**WHICH SIDE OF THE LINE EACH ACT IS ON** (journey 3's rule, kept): after
the campus fixture every act of a member or a named human is an HTTP route
and every machine act is `worker.beat` — except the one statement named
under THE STAND-IN, NAMED, and its thirty-two applications. `Wire` below
is journey 3's `Phones` with the provider's message list a reconcile reads:
it records each provider call's `client_ref` per number, keeps the sends it
took, and answers `lookup` for a taken send only once its receipt has
arrived (`test_ac10_crash_replay.py`'s `Lost`, `:616-636`).

| leg | boundary crossed | property |
|---|---|---|
| A · dispatch and the window | route (report, approve) → beat → fake wire; the stand-in → beat | Okafor, Wren and Tam each `outcome_ambiguous` at attempt 1, Nadia `endpoint_suppressed`; the notice is `notice_active`; Wren's and Tam's window clocks each equal the instant of the move that left the row ambiguous, as its staged seal records it; on the next beat both are still waiting, with no resend seal staged or folded, Tam is on no queue, and neither clock moved; then the window is walked at the worker's cadence, both clocks' ages set in steps of thirty seconds from thirty seconds to fourteen and a half minutes, then to fourteen minutes fifty seconds, one beat per step, and after every step's beat both are still waiting at attempt 1, no resend seal exists, its reconcile counts exactly two waiting, the queue is Nadia alone, and neither clock moved from what the stand-in wrote |
| B · RECONCILED | beat's dispatch organ → `send.reconcile_ambiguous` → the wire's `lookup` → 0130's edge | Okafor's receipt arrives and the beat moves her row to `gateway_accepted` carrying the provider's ref, attempt 1, no seal |
| C · RESENT ONCE | the stand-in → beat's reconcile → 0130's trigger → `release_deferred` → the wire | past the window Wren and Tam are resent; each resend seal is staged; Wren lands `gateway_accepted` at attempt 2, both her provider calls carrying her delivery id as the client ref; Tam is `outcome_ambiguous` at attempt 2 |
| D · EXHAUSTED | beat's last-inch organ → `restore_reach.py` → `GET /api/console/escalations` | the beat that resent Tam opens his task under `outcome_unknown`; his window clock equals the instant of the move that left him ambiguous again, as its staged seal records it, and that instant is at or after the database's clock read just before that beat; the next beat, his row past the window again, counts him `exhausted`, does not resend him, and his one resend seal stays one; after that beat and after leg E's, his clock still holds what the stand-in wrote |
| E · the stranger | export route → the published CLI in its own process | GREEN, CA and head pinned; from this card's verified events: the reconcile's move with its wire and channel, exactly two resend seals with their actor and attempt and none for Okafor, each seal between its row's first and second send, Tam's `restore_reach.opened` with `outcome_unknown`, and only the reporter's and the seat's human acts |

**THE STAND-IN, NAMED.** One SQL statement, a compare-and-set on the
window's clock (`_age` below): `UPDATE spine.delivery_projections SET
updated_at = now() - <offset> WHERE tenant_id = <the campus> AND
delivery_id = <the named row> AND updated_at = <the expected clock>
RETURNING updated_at`, with one row matched asserted per execution. The
expected clock has two sources, and neither is a read of the row's own
clock: the instant of the row's last move as its staged seal records it
(`_moved_at` below), or the value the previous application returned. The
record holds that instant because every move a send makes is one
transaction holding both the row's `updated_at = now()` and the staged
`delivery.state_changed` (`_move`, `send.py:227-270`; `_seal`,
`:168-173`); `_seal`'s INSERT names no `created_at`, so the staged row
takes the column's default, `now()`
(`db/migrations/0002_sealed_store.sql:162`), and `now()` is the start of
the transaction, one instant for both statements (the column comment at
`db/migrations/0096_the_staged_seals_learn_their_order.sql:98-100` says
the same of `created_at`); a staged row is kept as it was staged
(`db/migrations/0131_a_staged_event_is_kept.sql`). This module asserts the
row's clock equal to that record wherever it reads the clock after a
move. So a clock moved after the move, or after the previous application
wrote it, refuses the stand-in itself, and no application can erase a
restart. The product guards its own clock the same way (`_move`'s
`since`, `send.py:239-243`; the resend's `AND updated_at = %s`,
`send.py:2029-2033`).

The offsets are three literals, never computed from
`send.RECONCILIATION_WINDOW`, so a sabotage of the window cannot move them
with it: `STEP`, thirty seconds, the worker's default cadence
(`BEAT_SECONDS`, `packages/spine/worker.py:355`); `EDGE`, fourteen minutes
fifty seconds, ten seconds inside the ratified fifteen; and `PAST`,
sixteen minutes, a minute past. The base is the database's clock at the
write, not the record: each beat then sees its offset plus only the
seconds between the write and that beat's reconcile and the difference
between the test process's clock (which the reconcile reads) and the
database's, however long the run has taken; the compare-and-set, not the
base, binds the write to the expected clock. At `EDGE` the margin to the
window's edge is ten seconds less those two. Why a stand-in at all: the
window's clock is the process's wall clock (`now = now or
datetime.now(timezone.utc)`, `send.py:1904`) compared with the row's
`updated_at` (`send.py:1932`), and the only product caller, the dispatch
organ (`packages/spine/worker.py:920-922`), passes no `now`; so through
the beat the window is passed only by real time or by this statement.

It is applied thirty-two times, sixty-three executions in all: thirty
times to Wren's and Tam's SMS rows, the walk, at `STEP` times one to
twenty-nine and then at `EDGE`, the first from the record and each later
one from the previous return, with one beat and the full check after
each; once to the same rows at `PAST`, from the walk's last return,
before leg C; and once to Tam's alone at `PAST`, from the record of the
move that left him ambiguous again, before leg D's second beat. 0130's
resend trigger fires only `BEFORE UPDATE OF state`
(`0130_an_ambiguous_send_reconciles_or_resends.sql:309-312`), and
`delivery_moves_are_lawful` admits a row whose state is unchanged, so the
statement moves nothing else. Unlike `test_ac10_crash_replay.py`'s `_age`
(`:726`), it never subtracts from whatever clock a row holds.

Its ceiling, measured: a restart gated on a band of clock age that holds
none of the walk's sampled ages still passes, and every such band lies
between two sampled ages no more than one step and the beats' seconds
apart, or inside the window's last ten seconds less the beat's seconds.
Measured on main with this
module, the reconcile's waiting branch restarting a row's clock only when
its age is past fourteen minutes fifty-five seconds, or only when it is
between seven minutes five seconds and seven minutes twenty-five, passes.
Tam's second window is not walked along its length: a restart gated on an
age inside it is not sampled, and it could change only the count his row
gets on leg D's second beat, since his task opened on the beat that
resent him and both the reconcile's bound and 0130's once-check hold.
Only those rows' clocks move: every other clock on the campus (the
notice's expiry, the email cascade, `restore_reach.py`'s accepted-at
interval in `_CLOSED`, `:313-317`) does not see the time pass. No
real-time run is done, which needs about thirty minutes of real waits.
The cure that removes the stand-in is a product change: a clock the beat
passes to the reconcile, or the window as a `send_policy` row
(`send.py:1826-1829` anticipates that row).

**WHAT THIS CANNOT DO.**
  * The reaper and the dead-letter (G-A10-a, `CAPABILITY_LEDGER.md:181`) are
    not built, so they are not walked.
  * U11i's reach holds are not walked here.
  * The window's arithmetic at its exact edge is
    `test_ac10_crash_replay.py:816`'s, with an injected `now`. Its length is
    bounded here only by the literals: a window no longer than the walk's
    last sampled age (fourteen minutes fifty seconds, plus that beat's
    seconds and the clock difference named above) is red inside the walk;
    one longer than sixteen minutes plus leg C's beat's seconds and that
    clock difference is red at leg C.
  * The stand-in's ceiling, above: a restart gated on an age band the walk
    does not sample passes; Tam's second window is not walked along its
    length; no real-time run is done.
  * The kill points K1-K5 are `test_ac10_crash_replay.py`'s.
  * `mark_ambiguous`'s sweep of a stranded `sending` row is not walked: the
    ambiguity here is the wire's `SendAmbiguous`.
  * The `ended` disposition (an ambiguous row whose notice a human ended,
    `send.py:1872-1877`, `:2025-2027`) is not walked: the notice here stays
    in effect.
  * The degraded list (a `lookup` that raises, `send.py:1920-1923`) is not
    walked: this module's wire always answers. Its walker is
    `test_ac10_crash_replay.py`'s degraded trials (`:409`, `:493`, `:546`).
  * A seam with no `lookup` at all (`send.py:1919-1921`) is not walked past
    the window, and the reconcile's own docstring says no product adapter
    has one today (`send.py:1888-1891`): this module's wire always has a
    list.
  * No email-channel reconcile: no email seam is on the dispatch beat, and
    the notice mints no email row.
  * No real wire: the model is a stub and both wires are fakes (ruling 71),
    so every `gateway_accepted` here is a fake's accept. The anchoring
    authority is the local test-TSA. The beat's clock is the lender's fixed
    `NOW` (`test_living_loop.py:107`, passed at `:566`); the dispatch organ
    and the reconcile never receive it.

**RED-FIRST — MEASURED on main `7d9185ace` with this module: sixteen
changes, each to one product file and applied alone, the module run, the
file restored and `git diff --quiet` checked; sixteen red, none green.**
Each entry names the leg that refused it and quotes its failing message:
  * the reconcile ignored (`send.py:1925` `if ref:` → `if False:`) → leg B:
    `leg B: Okafor's row is not on her channel's accept rung carrying the
    provider's receipt`;
  * no window (`send.py:1932` → `elif False:`) → leg A: `leg A: the first
    send's fates` (all three resent and lost again on the first beat);
  * the window a day (`send.py:1830` → `timedelta(days=1)`) → leg C:
    `leg C: the resends' seals` (`Counter()`), which is why the offsets are
    literals; it passes the walk by design;
  * 0130's resend edge made a self-edge (`:248`) → leg C: `leg C: the
    resends' seals` (`Counter()`; the reconcile counted the refusal);
  * 0130's reconcile edge made a self-edge (`:251`) → leg B: `leg B:
    Okafor's row is not on her channel's accept rung carrying the provider's
    receipt`;
  * 0130's seal INSERT removed (`:296-305`) → leg C: `leg C: the resends'
    seals` (`Counter()`), where journey 3 is green;
  * `_CLOSED` without `_EXHAUSTED` (`restore_reach.py:313`) → leg D:
    `leg D: the beat that resent Tam opened no task` (`0 != 1`);
  * the resend sent under another client ref than the delivery id
    (`send.py:1045`) → leg C: `leg C: her two provider calls are not linked
    by her delivery id`;
  * the reconcile's waiting branch restarting the row's clock on every beat
    (an `UPDATE … SET updated_at = now()` after `send.py:1933`) → leg A, on
    the first beat: `leg A: a waiting row's window clock is not the instant
    of the move that left it ambiguous`;
  * the same restart only on a clock more than a minute old → leg A, in the
    walk: `leg A: at 0:01:00 into the window, a beat moved a waiting row's
    window clock, so the window restarts and the row never comes due`;
  * the same restart only on a clock more than a minute and less than ten
    minutes old → leg A, in the walk: `leg A: at 0:01:00 into the window, a
    beat moved a waiting row's window clock, so the window restarts and the
    row never comes due`;
  * the same restart only on a clock at least the window less thirty
    seconds old → leg A, in the walk: `leg A: at 0:14:30 into the window, a
    beat moved a waiting row's window clock, so the window restarts and the
    row never comes due`;
  * the last-inch sweep restarting every ambiguous row's clock before its
    first transaction (`restore_reach.py:788`) → leg A, on the first beat:
    `leg A: a waiting row's window clock is not the instant of the move
    that left it ambiguous`;
  * the last-inch sweep restarting, at the same place, the clock of every
    ambiguous row sent more than once (`attempt_count > 1`) → leg D:
    `leg D: something moved Tam's window clock after the move that left him
    ambiguous again`;
  * no move restarting a row's clock (`_move`'s `updated_at = now()`,
    `send.py:236`, and the resend's, `:2030`, each made
    `updated_at = updated_at`) → leg A: `leg A: a waiting row's window
    clock is not the instant of the move that left it ambiguous`;
  * the ratified window shortened to five minutes (`send.py:1830`) → leg A,
    in the walk: `leg A: at 0:05:00 into the window, loop-wren is not
    waiting at attempt 1` (resent inside the window).
"""
import collections
import pathlib
import sys
import unittest
import uuid
from datetime import timedelta

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

# Modules, not classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_journey_3_recipient_guided as j3  # noqa: E402
from packages.spine.tests import test_living_loop as loop  # noqa: E402

T1, SEAT = loop.T1, loop.SEAT
WREN, OKAFOR, NADIA, TAM = loop.WREN, loop.OKAFOR, loop.NADIA, loop.TAM
EP = loop.EP
#: THE WALK'S STEP: a literal, the worker's default cadence — never
#: read from `worker.BEAT_SECONDS`.
STEP = timedelta(seconds=30)
#: THE WALK'S LAST OFFSET: a literal, ten seconds inside the ratified
#: fifteen — never read from `send.RECONCILIATION_WINDOW`.
EDGE = timedelta(minutes=14, seconds=50)
#: THE STAND-IN'S PAST OFFSET: a literal, a minute past the ratified
#: fifteen — never read from `send.RECONCILIATION_WINDOW`.
PAST = timedelta(minutes=16)
RESENT = "delivery.resent_on_ambiguity"


class Wire(j3.Phones):
    """Journey 3's SMS fake, with the provider's own record: every call's
    `client_ref` per number (`calls`), the sends it took (`log`), and the
    message list a reconcile asks (`lookup`), which shows a taken send only
    once its receipt has `arrived`. `took` names the numbers whose lost
    sends the provider nonetheless accepted."""

    def __init__(self, *, lose=(), took=()):
        super().__init__(lose=lose)
        self.took, self.calls, self.log = set(took), {}, {}
        self.arrived, self.asked = set(), []

    def send(self, *, endpoint, body, client_ref):
        self.calls.setdefault(endpoint, []).append(client_ref)
        if endpoint in self.lose and endpoint in self.took:
            self.log[client_ref] = f"SM-took-{uuid.uuid4().hex}"
        ref = super().send(endpoint=endpoint, body=body, client_ref=client_ref)
        self.log[client_ref] = ref
        self.arrived.add(client_ref)
        return ref

    def lookup(self, *, client_ref):
        self.asked.append(client_ref)
        return self.log.get(client_ref) if client_ref in self.arrived else None


class AmbiguousSendsLeaveAmbiguity(unittest.TestCase):
    # BORROWED WHOLE, never re-typed and never inherited (journey 3's
    # pattern): the living loop's campus, seams, reads, authority, skeptic.
    setUpClass = loop.LivingLoop.__dict__["setUpClass"]
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]
    _understanding = loop.LivingLoop._understanding
    _beat = loop.LivingLoop._beat
    _report = loop.LivingLoop._report
    _notice_of = loop.LivingLoop._notice_of
    _rows = loop.LivingLoop._rows
    _sign_in = loop.LivingLoop._sign_in
    _authority = loop.LivingLoop._authority
    _skeptic = loop.LivingLoop._skeptic

    def _clocks(self, ids):
        """A read: per member, (delivery id, window clock `updated_at`) of
        the named rows, `ids` being {member: delivery id}."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT delivery_id::text, updated_at FROM "
                        "spine.delivery_projections WHERE tenant_id = %s "
                        "AND delivery_id = ANY(%s::uuid[])",
                        (T1, list(ids.values())))
            clock = dict(cur.fetchall())
        return {m: (d, clock.get(d)) for m, d in ids.items()}

    def _moved_at(self, ids):
        """THE RECORD OF THE LAST MOVE, a read of the staged seals and never
        of the row: per member, (delivery id, `created_at` of the row's
        latest staged `delivery.state_changed`, folded or not), `ids` being
        {member: delivery id}; that move is asserted to be into
        `outcome_ambiguous`. Its shape is `_clocks`'s and `_age`'s."""
        moved = {}
        with self.conn.cursor() as cur:
            for m, delivery_id in ids.items():
                cur.execute("SELECT payload->>'to', created_at FROM "
                            "spine.event_staging WHERE tenant_id = %s AND "
                            "literal = %s AND payload->>'delivery_id' = %s "
                            "ORDER BY created_at DESC, staging_seq DESC "
                            "LIMIT 1", (T1, "delivery.state_changed",
                                        delivery_id))
                to, at = cur.fetchone()
                self.assertEqual(to, "outcome_ambiguous",
                                 f"the record: {m}'s last move is not into "
                                 "outcome_ambiguous")
                moved[m] = (delivery_id, at)
        return moved

    def _age(self, expected, offset):
        """THE STAND-IN (the docstring's paragraph): each named row's window
        clock set to the database's clock less `offset`, only where the row
        still holds the clock this module expects; returns what it wrote."""
        written = {}
        with self.conn.cursor() as cur:
            for m, (delivery_id, clock) in expected.items():
                cur.execute("UPDATE spine.delivery_projections SET "
                            "updated_at = now() - %s WHERE tenant_id = %s "
                            "AND delivery_id = %s::uuid AND updated_at = %s "
                            "RETURNING updated_at",
                            (offset, T1, delivery_id, clock))
                self.assertEqual(cur.rowcount, 1,
                                 f"the stand-in: {m}'s window clock moved since this module read it ({clock}), so "
                                 "the stand-in will not carry it")
                written[m] = (delivery_id, cur.fetchone()[0])
        return written

    def _sms(self, notice):
        """Per person: (delivery id, state, attempt, receipt) of the SMS row."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_ref, delivery_id::text, state, "
                        "attempt_count, receipt_ref FROM "
                        "spine.delivery_projections WHERE tenant_id = %s "
                        "AND notice_id = %s AND channel = 'sms'", (T1, notice))
            return {r[0]: tuple(r[1:]) for r in cur.fetchall()}

    def _seals(self, card):
        """The resend seals naming each delivery id: staged and not yet
        folded, plus folded (a staged row is kept after its fold, 0131)."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload->>'delivery_id' FROM "
                        "spine.event_staging WHERE tenant_id = %s AND "
                        "card_id = %s AND literal = %s AND NOT folded "
                        "UNION ALL SELECT payload->>'delivery_id' FROM "
                        "spine.events WHERE tenant_id = %s AND card_id = %s "
                        "AND literal = %s", (T1, card, RESENT, T1, card,
                                             RESENT))
            return collections.Counter(d for (d,) in cur.fetchall())

    def test_an_AMBIGUOUS_send_is_RECONCILED_RESENT_ONCE_or_handed_to_a_HUMAN(
            self):
        sign, _, ca_path = self._authority()

        def beat(wire=None):
            out = self._beat(wire=wire, sign=sign)
            self.assertEqual(out["errors"], {}, out)
            # the notice is `notice_active` from the first send on, so the
            # stranded-notice resume never touches it (it reads
            # `dispatching` only): no beat here carries `resumed`.
            self.assertNotIn("resumed", out.get("dispatch") or {}, out)
            return out

        def owed(notice_id):
            self._sign_in()
            r = self.client.get("/api/console/escalations")
            self.assertEqual(r.status_code, 200, r.text)
            return [(e["member_ref"], e["reason"], e["high_need"])
                    for e in r.json()["escalations"]
                    if e["notice_id"] == notice_id]

        # ── A · DISPATCH, AND THE IN-WINDOW HALF. A member reports; the beat
        # drafts and stops; a named human approves through the route.
        card = self._report("The south stair of Loop Hall is dark and its "
                            "exit sign is out.")
        beat()
        notice, state = self._notice_of(card)
        self.assertEqual(state, "draft")
        self._sign_in()
        signed = self.client.post(f"/api/console/notices/{notice}/approve",
                                  json={"reason": "every Loop Hall resident "
                                                  "must know the stair is "
                                                  "dark"})
        self.assertEqual(signed.status_code, 200, signed.text)
        wire = Wire(lose={EP[OKAFOR], EP[WREN], EP[TAM]}, took={EP[OKAFOR]})
        b1 = beat(wire)
        self.assertEqual(self._notice_of(card), (notice, "notice_active"))
        self.assertEqual(self._rows(notice, channel="email"), {},
                         "leg A: an email row exists, so Tam's SMS row is "
                         "not his only channel")
        rows = self._sms(notice)
        ids = {m: r[0] for m, r in rows.items()}
        self.assertEqual({m: r[1:3] for m, r in rows.items()}, {
            OKAFOR: ("outcome_ambiguous", 1), WREN: ("outcome_ambiguous", 1),
            TAM: ("outcome_ambiguous", 1), NADIA: ("endpoint_suppressed", 0)},
            "leg A: the first send's fates")
        self.assertEqual(wire.calls, {EP[m]: [ids[m]]
                                      for m in (OKAFOR, WREN, TAM)},
                         "leg A: a call that is not one per reachable "
                         "number, carrying its delivery id")
        self.assertEqual(b1["dispatch"].get("reconcile"), {
            "reconciled": 0, "resent": 0, "waiting": 3, "exhausted": 0,
            "raced": 0, "ended": 0, "refused": 0, "refused_other": 0},
            "leg A: the first beat's reconcile did not leave all three "
            "waiting inside the window")
        self.assertEqual(b1["last_inch"]["opened"], 1)
        # The window clocks as they entered ambiguity, taken from the record
        # of the move and never from the row: what the stand-in expects.
        waiting = {m: ids[m] for m in (WREN, TAM)}
        entry = self._moved_at(waiting)
        self.assertEqual(self._clocks(waiting), entry,
                         "leg A: a waiting row's window clock is not the "
                         "instant of the move that left it ambiguous")
        wire.arrived.add(ids[OKAFOR])  # her late receipt reaches the list
        wire.asked.clear()  # so leg B reads this beat's own ask
        b2 = beat(wire)
        rows = self._sms(notice)
        for m in (WREN, TAM):
            self.assertEqual(rows[m][1:3], ("outcome_ambiguous", 1),
                             f"leg A: {m} left ambiguity inside the window")
        self.assertEqual(self._seals(card), {},
                         "leg A: a resend was sealed inside the window")
        self.assertEqual(owed(notice), [(NADIA, "endpoint_suppressed",
                                         False)],
                         "leg A: the queue inside the window is not Nadia "
                         "alone — Tam is tasked while the reconcile still "
                         "works his row")
        self.assertEqual(self._clocks(waiting), entry,
                         "leg A: an in-window beat moved a waiting row's "
                         "window clock, so the window restarts and the row "
                         "never comes due")

        # ── B · RECONCILED, on the same beat.
        self.assertEqual(rows[OKAFOR][1:], ("gateway_accepted", 1,
                                            wire.log[ids[OKAFOR]]),
                         "leg B: Okafor's row is not on her channel's accept "
                         "rung carrying the provider's receipt")
        self.assertTrue(wire.log[ids[OKAFOR]].startswith("SM-took-"))
        self.assertIn(ids[OKAFOR], wire.asked,
                      "leg B: the list was not asked about her delivery id")
        self.assertEqual(wire.calls[EP[OKAFOR]], [ids[OKAFOR]],
                         "leg B: Okafor was sent again")
        self.assertEqual(b2["dispatch"]["reconcile"]["reconciled"], 1,
                         "leg B: the reconcile counts")
        self.assertEqual(b2["dispatch"]["reconcile"]["waiting"], 2,
                         "leg B: the reconcile counts")

        # ── A, THE WINDOW WALKED at the worker's cadence: the stand-in sets
        # both clocks one step older, the first time from the record and
        # then from what it last wrote, and one beat follows each step;
        # state is asserted first, the clock last.
        written = entry
        for offset in [STEP * k for k in range(1, 30)] + [EDGE]:
            written = self._age(written, offset)
            walked = beat(wire)
            rows = self._sms(notice)
            for m in (WREN, TAM):
                self.assertEqual(rows[m][1:3], ("outcome_ambiguous", 1),
                                 f"leg A: at {offset} into the window, {m} "
                                 "is not waiting at attempt 1")
            self.assertEqual(self._seals(card), {},
                             f"leg A: at {offset} into the window, a resend "
                             "was sealed")
            self.assertEqual(walked["dispatch"]["reconcile"], {
                "reconciled": 0, "resent": 0, "waiting": 2, "exhausted": 0,
                "raced": 0, "ended": 0, "refused": 0, "refused_other": 0},
                f"leg A: at {offset} into the window, the beat's reconcile "
                "did not leave both waiting")
            self.assertEqual(owed(notice), [(NADIA, "endpoint_suppressed",
                                             False)],
                             f"leg A: at {offset} into the window, the queue "
                             "is not Nadia alone")
            self.assertEqual(self._clocks(waiting), written,
                             f"leg A: at {offset} into the window, a beat "
                             "moved a waiting row's window clock, so the "
                             "window restarts and the row never comes due")

        # ── C · RESENT ONCE, past the window: the stand-in moves the clocks
        # it last wrote to sixteen minutes.
        self._age(written, PAST)
        wire.lose.discard(EP[WREN])
        with self.conn.cursor() as cur:
            cur.execute("SELECT now()")
            before_b3 = cur.fetchone()[0]
        b3 = beat(wire)
        rows = self._sms(notice)
        self.assertEqual(self._seals(card), {ids[WREN]: 1, ids[TAM]: 1},
                         "leg C: the resends' seals")
        self.assertEqual(rows[WREN][1:3], ("gateway_accepted", 2),
                         "leg C: Wren was not resent and delivered")
        self.assertEqual(wire.calls[EP[WREN]], [ids[WREN], ids[WREN]],
                         "leg C: her two provider calls are not linked by "
                         "her delivery id")
        self.assertEqual(rows[WREN][3], wire.log[ids[WREN]])
        self.assertEqual(rows[TAM][1:3], ("outcome_ambiguous", 2),
                         "leg C: Tam's resend")
        self.assertEqual(wire.calls[EP[TAM]], [ids[TAM], ids[TAM]])
        self.assertEqual(b3["dispatch"]["reconcile"]["resent"], 2,
                         "leg C: the reconcile counts")

        # ── D · EXHAUSTED, and the person's task — opened by B3's own
        # last-inch organ, after its dispatch organ (organ order:
        # `packages/spine/worker.py:1873-1879`), so it sees the lost resend.
        self.assertEqual(b3["last_inch"]["opened"], 1,
                         "leg D: the beat that resent Tam opened no task")
        self.assertEqual(owed(notice), [(NADIA, "endpoint_suppressed", False),
                                        (TAM, "outcome_unknown", False)],
                         "leg D: Tam's last inch did not open under "
                         "outcome_unknown on the beat that resent him")
        # His second window's clock, from the record of the move that left
        # him ambiguous again: that move is on B3 or later, and his row's
        # clock is asserted to be exactly that move's instant.
        tam_moved = self._moved_at({TAM: ids[TAM]})
        self.assertGreaterEqual(tam_moved[TAM][1], before_b3,
                                "leg D: Tam's resend did not restart his "
                                "window clock")
        self.assertEqual(self._clocks({TAM: ids[TAM]}), tam_moved,
                         "leg D: something moved Tam's window clock after "
                         "the move that left him ambiguous again")
        third = self._age(tam_moved, PAST)
        b4 = beat(wire)
        self.assertEqual(self._sms(notice)[TAM][1:3],
                         ("outcome_ambiguous", 2),
                         "leg D: Tam was resent a second time")
        self.assertEqual(wire.calls[EP[TAM]], [ids[TAM], ids[TAM]])
        self.assertEqual(self._seals(card)[ids[TAM]], 1)
        self.assertEqual(b4["dispatch"]["reconcile"]["exhausted"], 1,
                         "leg D: the reconcile counts")
        self.assertEqual(self._clocks({TAM: ids[TAM]}), third,
                         "leg D: a beat moved Tam's window clock after the "
                         "stand-in set it")

        # ── E · THE STRANGER. One beat folds and anchors; the route's export
        # is verified by the published CLI in its own process, the CA and
        # the head pinned, and every leg is read from this card's events.
        beat()
        self.assertEqual(self._clocks({TAM: ids[TAM]}), third,
                         "leg E: the folding beat moved Tam's window clock "
                         "after the stand-in set it")
        self.client.cookies.clear()
        self.assertEqual(self.client.get(
            f"/api/console/cards/{card}/export").status_code, 401,
            "leg E: the export answered a cookieless caller")
        events = self._skeptic(card, ca_path)
        mine = [e for e in events if e["card_id"] == card]
        moved = [(i, e["payload"]) for i, e in enumerate(mine)
                 if e["literal"] == "delivery.state_changed"]
        self.assertEqual(
            [(p["delivery_id"], p["to"], p.get("wire"), p.get("channel"))
             for _, p in moved if p["from"] == "outcome_ambiguous"
             and p["to"] != "queued"],
            [(ids[OKAFOR], "gateway_accepted", "fake", "sms")],
            "leg E: the verified reconcile")
        resent = [(i, e) for i, e in enumerate(mine) if e["literal"] == RESENT]
        self.assertEqual(
            sorted((e["payload"]["delivery_id"], e["payload"]["channel"],
                    e["payload"]["attempt"], e["actor_type"], e["actor_ref"])
                   for _, e in resent),
            sorted((ids[m], "sms", 2, "system_job",
                    "spine.an_ambiguous_send_is_resent_once")
                   for m in (WREN, TAM)),
            "leg E: the verified resend seals")
        for i, e in resent:
            sends = [j for j, p in moved if p["from"] == "sending"
                     and p["delivery_id"] == e["payload"]["delivery_id"]]
            self.assertEqual(len(sends), 2, "leg E: the row's two sends")
            self.assertTrue(sends[0] < i < sends[1],
                            "leg E: a resend seal is not between its row's "
                            "first and second send")
        self.assertEqual(
            [(e["payload"]["member_ref"], e["payload"]["reason"],
              e["payload"]["notice_id"]) for e in mine
             if e["literal"] == "restore_reach.opened"],
            [(NADIA, "endpoint_suppressed", notice),
             (TAM, "outcome_unknown", notice)],
            "leg E: the verified last-inch openings")
        self.assertEqual(
            collections.Counter((e["literal"], e["actor_ref"]) for e in mine
                                if e["actor_type"] == "human"),
            {("report.received", "wren@example.edu"): 1,
             ("notice.approved", SEAT): 1},
            "leg E: a human act on this card is not the reporter's or the "
            "seat's")
