"""J-3.delivery · JOURNEY 3'S FAILURE PATH — AN AMBIGUOUS SEND LEAVES
AMBIGUITY, walked as one story across the worker, the console and a
stranger's process.

**THE UNIT.** The capability ledger's J-3.delivery row
(`exchange/CAPABILITY_LEDGER.md:234`) says "An ambiguous send is terminal
with no reconcile", and that "the last-inch sweep opens no task for a person
whose only row is ambiguous"; G-A10-b (`:182`) asks for "the 15-minute
reconcile-or-escalate window". This module witnesses the three exits main
now has for an `outcome_ambiguous` send — RECONCILED, RESENT ONCE and
EXHAUSTED — on the living loop's campus, through the worker's own beats.
It claims no state move: a row moves only at a landing whose door cites
the witness (`CAPABILITY_LEDGER.md:86-101`), and J-3.delivery and G-A10-b
are left as the ledger has them.

**ONE METHOD, ON PURPOSE** (journey 3's reason): every beat is campus-wide,
so a leg split into its own test would be walked by another test's beat,
and the stranger's export at the end must carry every leg.

**WHICH SIDE OF THE LINE EACH ACT IS ON** (journey 3's rule, kept): after
the campus fixture every act of a member or a named human is an HTTP route
and every machine act is `worker.beat` — except the one statement named
under THE STAND-IN, NAMED, and its three applications. `Wire` below is
journey 3's `Phones` with the provider's message list a reconcile reads: it
records each provider call's `client_ref` per number, keeps the sends it
took, and answers `lookup` for a taken send only once its receipt has
arrived (`test_ac10_crash_replay.py`'s `Lost`, `:616-636`).

| leg | boundary crossed | property |
|---|---|---|
| A · dispatch and the window | route (report, approve) → beat → fake wire; the stand-in → beat | Okafor, Wren and Tam each `outcome_ambiguous` at attempt 1, Nadia `endpoint_suppressed`; the notice is `notice_active`; on the next beat Wren and Tam are still waiting, with no resend seal staged or folded, Tam is on no queue, and neither row's window clock moved; on a beat late in the window (both clocks fourteen minutes old) the same holds, its reconcile counts exactly two waiting, and neither clock moved |
| B · RECONCILED | beat's dispatch organ → `send.reconcile_ambiguous` → the wire's `lookup` → 0130's edge | Okafor's receipt arrives and the beat moves her row to `gateway_accepted` carrying the provider's ref, attempt 1, no seal |
| C · RESENT ONCE | the stand-in → beat's reconcile → 0130's trigger → `release_deferred` → the wire | past the window Wren and Tam are resent; each resend seal is staged; Wren lands `gateway_accepted` at attempt 2, both her provider calls carrying her delivery id as the client ref; Tam is `outcome_ambiguous` at attempt 2 |
| D · EXHAUSTED | beat's last-inch organ → `restore_reach.py` → `GET /api/console/escalations` | the beat that resent Tam opens his task under `outcome_unknown` and restarts his window clock (at or after the database's clock read just before that beat); the next beat, his row past the window again, counts him `exhausted`, does not resend him, and his one resend seal stays one |
| E · the stranger | export route → the published CLI in its own process | GREEN, CA and head pinned; from this card's verified events: the reconcile's move with its wire and channel, exactly two resend seals with their actor and attempt and none for Okafor, each seal between its row's first and second send, Tam's `restore_reach.opened` with `outcome_unknown`, and only the reporter's and the seat's human acts |

**THE STAND-IN, NAMED.** One SQL statement, a compare-and-set on the
window's clock (`_age` below): `UPDATE spine.delivery_projections SET
updated_at = now() - <offset> WHERE tenant_id = <the campus> AND
delivery_id = <the named row> AND updated_at = <the clock this module last
read for it> RETURNING updated_at`, with one row matched asserted per
execution. A clock that moved since this module read it therefore refuses
the stand-in itself, and the stand-in can never erase a restart. The
expected clock is the reading taken after the first send, or the value the
previous application returned — never a fresh read just before the write,
which would carry a restart into the guard. The product guards its own
clock the same way (`_move`'s `since`, `send.py:239-243`; the resend's
`AND updated_at = %s`, `send.py:2029-2033`). The offset is one of two
literals, fourteen minutes (a minute inside the ratified fifteen) and
sixteen (a minute past), never computed from `send.RECONCILIATION_WINDOW`,
so a sabotage of the window cannot move them with it. The base is the
database's clock at the write, not the entry reading: the late beat then
sits a minute inside the window less only the seconds between the write
and that beat's reconcile, however long the run has taken since the first
send; the compare-and-set, not the base, binds the write to the clock this
module read. Why a stand-in at all: the window's clock is the process's
wall clock (`now = now or datetime.now(timezone.utc)`, `send.py:1904`)
compared with the row's `updated_at` (`send.py:1932`), and the only product
caller, the dispatch organ (`packages/spine/worker.py:920`), passes no
`now`; so through the beat the window is passed only by real time or by
this statement. It is applied three times: to Wren's and Tam's SMS rows,
fourteen minutes, before the late beat; to the same rows, sixteen minutes,
before leg C; and to Tam's alone, sixteen minutes, before leg D's second
beat, from his clock read after his resend restarted it (asserted). 0130's
resend trigger fires only `BEFORE UPDATE OF state`
(`0130_an_ambiguous_send_reconciles_or_resends.sql:309-312`), and
`delivery_moves_are_lawful` admits a row whose state is unchanged, so the
statement moves nothing else. Unlike `test_ac10_crash_replay.py`'s `_age`
(`:726`), it never subtracts from whatever clock a row holds. Its ceiling:
a restart gated between fourteen and fifteen minutes of clock age still
passes; only those rows' clocks move — every other clock on the campus
(the notice's expiry, the email cascade, `restore_reach.py`'s accepted-at
interval in `_CLOSED`, `:313-317`) does not see the time pass; and no
real-time run is done, which needs about thirty minutes of real waits. The
cure that removes it is a product change: a clock the beat passes to the
reconcile, or the window as a `send_policy` row, which `send.py:1826-1829`
anticipates.

**WHAT THIS CANNOT DO.**
  * The reaper and the dead-letter (G-A10-a, `CAPABILITY_LEDGER.md:181`) are
    not built, so they are not walked.
  * U11i's reach holds are not walked here.
  * The window's arithmetic at its exact edge is
    `test_ac10_crash_replay.py:816`'s, with an injected `now`. Its length is
    bounded here only by the two literals: fourteen minutes or less is red
    late in the window, longer than sixteen is red at leg C.
  * The stand-in's ceiling, above: a restart gated between fourteen and
    fifteen minutes of clock age passes, and no real-time run is done.
  * The kill points K1-K5 are `test_ac10_crash_replay.py`'s.
  * `mark_ambiguous`'s sweep of a stranded `sending` row is not walked: the
    ambiguity here is the wire's `SendAmbiguous`.
  * No email-channel reconcile: no email seam is on the dispatch beat, and
    the notice mints no email row.
  * No real wire: the model is a stub and both wires are fakes (ruling 71),
    so every `gateway_accepted` here is a fake's accept. The anchoring
    authority is the local test-TSA. The beat's clock is the lender's fixed
    `NOW` (`test_living_loop.py:107`, passed at `:566`); the dispatch organ
    and the reconcile never receive it.

**RED-FIRST — MEASURED on main `7d9185ace` with this module: twelve hunks,
each one hunk of product bytes applied alone, the module run, the file
restored and `git diff --quiet` checked; twelve red, none green.** Each with
the leg that refused it and its failing line:
  * the reconcile ignored (`send.py:1925` `if ref:` → `if False:`) → leg B:
    `leg B: Okafor's row is not on her channel's accept rung carrying the
    provider's receipt`;
  * no window (`send.py:1932` → `elif False:`) → leg A: `leg A: the first
    send's fates` (all three resent and lost again on the first beat);
  * the window a day (`send.py:1830` → `timedelta(days=1)`) → leg C:
    `leg C: the resends' seals` (`Counter()`), which is why the offsets are
    literals; it passes the late beat by design;
  * 0130's resend edge made a self-edge (`:248`) → leg C: `leg C: the
    resends' seals` (`Counter()`; the reconcile counted the refusal);
  * 0130's reconcile edge made a self-edge (`:251`) → leg B: `leg B:
    Okafor's row is not on her channel's accept rung carrying the provider's
    receipt`;
  * 0130's seal INSERT removed (`:296-305`) → leg C: `leg C: the resends'
    seals` (`Counter()`), where journey 3 is green;
  * `_EXHAUSTED` removed from `_CLOSED` (`restore_reach.py:313`) → leg D:
    `leg D: the beat that resent Tam opened no task` (`0 != 1`);
  * the resend sent under another client ref than the delivery id
    (`send.py:1045`) → leg C: `leg C: her two provider calls are not linked
    by her delivery id`;
  * the reconcile's waiting branch restarting the row's clock on every beat
    (an `UPDATE … SET updated_at = now()` after `send.py:1933`) → leg A:
    `leg A: an in-window beat moved a waiting row's window clock, so the
    window restarts and the row never comes due`;
  * the same restart only on a clock more than a minute old → leg A, late
    in the window: `leg A: a beat late in the window moved a waiting row's
    window clock, so the window restarts and the row never comes due`;
  * the last-inch sweep restarting every ambiguous row's clock before its
    first transaction (`restore_reach.py:788`) → leg A: `leg A: an in-window
    beat moved a waiting row's window clock, so the window restarts and the
    row never comes due`;
  * the ratified window shortened to five minutes (`send.py:1830`) → leg A,
    late in the window: `is not waiting at attempt 1 late in the window`
    (resent inside the window).
The last four were each green on the previous version of this module,
whose stand-in subtracted sixteen minutes from whatever clock a row held.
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
#: THE STAND-IN'S LATE OFFSET: a literal, a minute inside the ratified
#: fifteen — never read from `send.RECONCILIATION_WINDOW`.
LATE = timedelta(minutes=14)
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
                                 f"the stand-in: {m}'s window clock moved "
                                 f"since this module read it ({clock}), so "
                                 f"the stand-in will not carry it")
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
        # The window clocks as they entered ambiguity: what the stand-in
        # expects the rows to hold, never re-read before it writes.
        waiting = {m: ids[m] for m in (WREN, TAM)}
        entry = self._clocks(waiting)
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

        # ── A, LATE IN THE WINDOW: the stand-in moves the clocks read at
        # entry to fourteen minutes; state is asserted first, the clock last.
        late = self._age(entry, LATE)
        b_late = beat(wire)
        rows = self._sms(notice)
        for m in (WREN, TAM):
            self.assertEqual(rows[m][1:3], ("outcome_ambiguous", 1),
                             f"leg A: {m} is not waiting at attempt 1 late "
                             f"in the window")
        self.assertEqual(self._seals(card), {},
                         "leg A: a resend was sealed late in the window")
        self.assertEqual(b_late["dispatch"]["reconcile"], {
            "reconciled": 0, "resent": 0, "waiting": 2, "exhausted": 0,
            "raced": 0, "ended": 0, "refused": 0, "refused_other": 0},
            "leg A: the late beat's reconcile did not leave both waiting "
            "inside the window")
        self.assertEqual(owed(notice), [(NADIA, "endpoint_suppressed",
                                         False)],
                         "leg A: the queue late in the window is not Nadia "
                         "alone")
        self.assertEqual(self._clocks(waiting), late,
                         "leg A: a beat late in the window moved a waiting "
                         "row's window clock, so the window restarts and the "
                         "row never comes due")

        # ── C · RESENT ONCE, past the window: the stand-in moves the clocks
        # it wrote to sixteen minutes.
        self._age(late, PAST)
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
        # His resend restarted his window by design, so his second window's
        # clock is read here, and asserted to be that restart.
        resent_clock = self._clocks({TAM: ids[TAM]})
        self.assertGreaterEqual(resent_clock[TAM][1], before_b3,
                                "leg D: Tam's resend did not restart his "
                                "window clock")
        self._age(resent_clock, PAST)
        b4 = beat(wire)
        self.assertEqual(self._sms(notice)[TAM][1:3],
                         ("outcome_ambiguous", 2),
                         "leg D: Tam was resent a second time")
        self.assertEqual(wire.calls[EP[TAM]], [ids[TAM], ids[TAM]])
        self.assertEqual(self._seals(card)[ids[TAM]], 1)
        self.assertEqual(b4["dispatch"]["reconcile"]["exhausted"], 1,
                         "leg D: the reconcile counts")

        # ── E · THE STRANGER. One beat folds and anchors; the route's export
        # is verified by the published CLI in its own process, the CA and
        # the head pinned, and every leg is read from this card's events.
        beat()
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
