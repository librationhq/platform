"""#1042 — THE SEALED END OF A NOTICE SAYS WHOSE CLOCK ENDED IT, TRULY.

When a notice ends by its own clock, the sweeper seals the end with a reason,
and every row the end withdraws carries that reason too. On main `19964a22`
the reason said "a human set this clock at dispatch" for every notice. An
ordinary notice's clock is seated by the dispatch itself (`send.py`
`run_send`: its send clock plus 7 days, when nothing seated one before), and
the approval route takes no expiry from the approver. The one window a named
human chooses on this tree is a confession's: the seat that posts it chooses
its expiry, and that seat and window are sealed in its `notice.approved`
(NA-1).

The failure modes, written before the code, each with its witness:
  C1. the end of a clock the dispatch seated says a human set it (test_a,
      test_b);
  C2. the cure names a human, any seat's handle, for a clock no human chose
      (test_a, test_b, test_d);
  C3. the end of a window a named human chose does not name that human, or
      names the approver in the authorizer's place (test_c);
  C4. a clock whose source the record does not show (an expiry written after
      dispatch, or after a human chose a window) is credited to the dispatch
      or to a human (test_d, test_e);
  C5. the withdrawn rows keep the old words, or lose the mark the readers key
      on (`notice <act>d: never sent — `, `restore_reach._ENDING_MARKS`)
      (test_a, test_b);
  C6. the change moves when anything expires: the sealed expiry is not the
      send clock plus 7 days, or not the window the human chose (test_a,
      test_c);
  C7. the attribution cannot be read and the notice is not ended at all, so
      its held rows wait and nobody is owed a follow-up (test_f);
  C8. (round two, the attack's O2) the attribution cannot be read and the
      end seals that the record does not show who set the clock, while the
      record's own `notice.dispatched` shows it (test_f);
  C9. (round two, the attack's W1) one sweep ends notices with different
      setters and credits a later notice with an earlier one's setter
      (test_g);
  C10. (round two, the attack's W2) the dispatch's words say, in any words,
      that a human chose its clock (test_a, test_b, test_g: the attribution
      is held to the dispatch's whole sentence, and no word of it but "no
      human chose it" speaks of a human or a choice).
  C11. (round three, the attack's W3, and its whole family) in one sweep a
      notice's sealed end depends on anything but its OWN read: a failed
      read keeps the answer an earlier notice's read gave, a good read
      keeps an earlier failure, an answer is read once and reused, or the
      failure of a dispatch-expired notice's read skips its end, seals
      other words, or is counted as a refusal (test_h, a table of sweeps
      over every order of the four attributions, in both ending states).

Every human act is a console route: a member reports, `dean-rivera` approves,
names a harm and reopens, `ops-lead` posts the confession with its window. The
machine's acts are `worker.beat` with the send clock passed in. The sealed end
is read through the console's export, the bundle a stranger verifies.

THE CLOCK. test_a ends a dispatch whose send clock was passed in eight days
back, so its own expiry has passed on the database's clock and the beat's
lifecycle organ ends it; nothing is written to the store. An ACTIVE notice's
end reads the process clock inside the beat (`worker._expire`), which a test
cannot pass in without sleeping, so test_b to test_g call the organ's own
function, `lifecycle.expire_due_notices`, with the clock passed in (`now=`),
and the beat that follows folds and signs the end. test_d and test_e write
the expiry directly, as several witnesses on this tree do, because that is
the shape C4 is about. Fictional data only: example.edu, 201-555-01xx.
"""
import os
import re
import shutil
import tempfile
import unittest
import uuid
from collections import namedtuple
from datetime import datetime, timedelta, timezone
from itertools import pairwise
from unittest import mock

from packages.spine import worker
from packages.spine.intake import damper
from packages.spine.notify import lifecycle
from packages.spine.notify.lifecycle import expire_due_notices
from packages.spine.notify.restore_reach import _ENDING_MARKS
from packages.spine.tests import db_util
from packages.spine.tests import test_confession_authorizer_sealed as na1
from packages.spine.tests import test_living_loop as loop
from packages.spine.tests.local_tsa import _generate_local_tsa

T1 = loop.T1
A = loop.SEAT          # approves, names the harm, reopens
B = loop.OTHER_SEAT    # posts the confession and chooses its window
SEATS = (A, B)
#: The words main sealed, which credit a human with the dispatch's act.
OLD = "a human set this clock"
#: The dispatch's rule as `send.py` has it: the send clock plus 7 days.
RULE = timedelta(days=7)
#: The mark every reader of a withdrawn row keys on: the end's act, then
#: `restore_reach._ENDING_MARKS[0]`, then the join before the reason.
MARK = re.compile(r"(?:^| — )notice (expired|dispatch_expired)"
                  + re.escape(_ENDING_MARKS[0]) + " — ")
#: The end's frame: the instant it enforces, then whose clock it was.
FRAME = re.compile(r"the notice's own expiry (\S+) passed — (.+), and the "
                   r"sweeper enforces it")
#: Whose clock, in the words each case must seal (written out here, never
#: read from the code under test, so a change of the words is seen).
DISPATCH = ("the dispatch set this clock by its own rule (its send clock "
            "plus 7 days); no human chose it")
UNATTRIBUTED = "the record does not show who set this clock"
UNREAD = "the sweeper could not read who set this clock"

#: ── C11's table: sweeps, each a sequence of notices ended by ONE call of
#: the organ. A notice is (whose, state, over): WHOSE clock its end must
#: name: a seat chose its window ("seat", a confession), the dispatch seated
#: it ("dispatch", an ordinary notice), its read fails ("failed"), or the
#: record lacks the fact ("lacks", an ordinary notice whose expiry was
#: written after its dispatch); the STATE it ends in; and, for a failed
#: read, what the record would have said ("over": a seat's window or the
#: dispatch's clock).
Swept = namedtuple("Swept", "whose state over", defaults=(None,))
SEAT, SEATED, FAILED, LACKS = "seat", "dispatch", "failed", "lacks"
X, DX = "expired", "dispatch_expired"
WHOSE = {SEAT: f"{B} chose this clock when authorizing this notice",
         SEATED: DISPATCH, FAILED: UNREAD, LACKS: UNATTRIBUTED}
#: Every order: each ordered pair of different attributions stands adjacent
#: in some sweep, and each attribution ends in each state it can reach. A
#: confession cannot end `dispatch_expired` without waiting: its window must
#: be in the future when its seat posts it, and only its passing on the
#: database's clock while it is still dispatching would end it so. It is
#: not built (C11's one gap, named in the description's Limits).
SWEEPS = (
    ("a good read, then a failed one, then the record lacks, all "
     "dispatch-expired; then a seat's window",
     (Swept(SEATED, DX), Swept(FAILED, DX, SEATED), Swept(LACKS, DX),
      Swept(SEAT, X))),
    ("the record lacks (expired), then a failed read, then a good one "
     "(dispatch-expired); then a seat's window",
     (Swept(LACKS, X), Swept(FAILED, DX, SEATED), Swept(SEATED, DX),
      Swept(SEAT, X))),
    ("a seat, a failed read, a seat, the record lacks, the dispatch, all "
     "expired",
     (Swept(SEAT, X), Swept(FAILED, X, SEATED), Swept(SEAT, X),
      Swept(LACKS, X), Swept(SEATED, X))),
    ("a seat, the dispatch, the record lacks, then a failed read over a "
     "seat's window, all expired",
     (Swept(SEAT, X), Swept(SEATED, X), Swept(LACKS, X),
      Swept(FAILED, X, SEAT))),
)
#: Where each failed read fails, by sweep: a real failed statement on the
#: sweep's own (autocommit) connection, or an error that is not the
#: database's. Both are a failed read.
FAILS_BY = ("statement", "other", "statement", "other")


class NoticeEndSaysWhoseClock(unittest.TestCase):
    _understanding = loop.LivingLoop._understanding
    _report = loop.LivingLoop._report
    _notice_of = loop.LivingLoop._notice_of
    _sign_in = loop.LivingLoop._sign_in
    _beat = loop.LivingLoop._beat
    _work_orders_of = loop.LivingLoop._work_orders_of
    _tuple_of = loop.LivingLoop._tuple_of
    _to_the_gate = loop.LivingLoop._to_the_gate
    _close_the_circuit = loop.LivingLoop._close_the_circuit
    _signed_beat = na1.ConfessionAuthorizerSealed._signed_beat
    _sealed = na1.ConfessionAuthorizerSealed._sealed
    _corrected_card = na1.ConfessionAuthorizerSealed._corrected_card
    _post_confession = na1.ConfessionAuthorizerSealed._post_confession

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)
        cls.tsa = tempfile.mkdtemp(prefix="libration-1042-tsa-")
        _generate_local_tsa(cls.tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": cls.tsa})
        cls.sign = staticmethod(sign)
        with open(os.path.join(cls.tsa, "ca.crt"), "rb") as f:
            cls.ca = f.read()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tsa, True)
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        self._close_the_circuit()

    # ── the acts ────────────────────────────────────────────────────────
    def _db_now(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT now()")
            return cur.fetchone()[0]

    def _send_beat(self, send_clock, understanding=False):
        """One beat of the real worker, signed, on the send clock given."""
        out = worker.beat(self.conn, tenant_id=T1, adapter=loop.FakeWire(),
                          email_adapter=loop.FakeMail(), sign=self.sign,
                          understanding=(self._understanding()
                                         if understanding else None),
                          trusted_ca_pem=self.ca, now=loop.NOW,
                          send_clock=send_clock)
        for organ in ("lifecycle", "dispatch", "last_inch", "chain"):
            self.assertNotIn(organ, out["errors"], out["errors"])
        return out

    def _approved(self, text):
        """A member's report, drafted by a beat and approved by `A` through
        the console's route, which takes no expiry."""
        card = self._report(text)
        self._send_beat(self._db_now(), understanding=True)
        notice, state = self._notice_of(card)
        self.assertEqual(state, "draft")
        self._sign_in(A)
        r = self.client.post(f"/api/console/notices/{notice}/approve",
                             json={"reason": "the hall must be told"})
        self.assertEqual(r.status_code, 200, r.text)
        return card, notice

    def _state_and_expiry(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, expiry FROM spine.notices WHERE "
                        "tenant_id = %s AND notice_id = %s", (T1, notice))
            return cur.fetchone()

    def _end_on(self, now):
        """The lifecycle organ's own function on the clock passed in; then
        a beat folds and signs what it sealed."""
        errors = []
        ended = expire_due_notices(self.conn, tenant_id=T1, now=now,
                                   errors=errors)
        self.assertEqual(errors, [])
        self._send_beat(self._db_now())
        return ended

    # ── the reads ───────────────────────────────────────────────────────
    def _sealed_end(self, card, notice):
        """The end's sealed payload, as the console's export serves it."""
        self._sign_in(A)
        r = self.client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(r.status_code, 200, r.text[:400])
        [end] = [e for e in r.json()["events"]
                 if e["literal"] == "notice.expired"
                 and e["payload"]["notice_id"] == notice]
        return {**end["payload"], "actor": (end["actor_type"],
                                            end["actor_ref"])}

    def _withdrawn(self, notice):
        """Each row the end withdrew: its detail (a table read beside the
        export, never instead of it)."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT detail FROM spine.delivery_projections WHERE "
                        "tenant_id = %s AND notice_id = %s AND state = "
                        "'endpoint_suppressed' AND detail LIKE %s",
                        (T1, notice, f"%{_ENDING_MARKS[0]}%"))
            return [d for (d,) in cur.fetchall()]

    def _names_no_seat(self, reason):
        for seat in SEATS:
            self.assertNotIn(seat, reason,
                             f"C2: the end names {seat}, who chose no clock")

    def _whose(self, reason, expiry):
        """Whose clock the sealed reason says it was; the frame must cite
        exactly the instant the notice's clock held."""
        m = FRAME.fullmatch(reason)
        self.assertIsNotNone(m, f"the end's frame is not the sweeper's: "
                                f"{reason!r}")
        self.assertEqual(datetime.fromisoformat(m.group(1)), expiry, reason)
        return m.group(2)

    def _credits_the_dispatch(self, reason, expiry):
        """C1, C2, C10: the whole of the dispatch's sentence, and no other
        word of it speaks of a human or of a choice."""
        whose = self._whose(reason, expiry)
        self.assertEqual(whose, DISPATCH,
                         "C10: the end of a clock the dispatch seated does "
                         "not say exactly that the dispatch set it")
        self.assertNotRegex(whose.replace("no human chose it", ""),
                            r"(?i)\b(human|person|seat|chose|chosen)\b",
                            "C10: the dispatch's words credit a human")
        self._names_no_seat(reason)

    def _rows_carry(self, notice, reason, act):
        rows = self._withdrawn(notice)
        self.assertTrue(rows, "the end withdrew no held row to read")
        for detail in rows:
            m = MARK.search(detail)
            self.assertIsNotNone(m, f"C5: the readers' mark is gone: "
                                    f"{detail!r}")
            self.assertEqual(m.group(1), act, detail)
            self.assertTrue(detail.endswith(reason),
                            f"C5: the row does not carry the end's reason: "
                            f"{detail!r}")
            self.assertNotIn(OLD, detail)

    # ── the witnesses ───────────────────────────────────────────────────
    def test_a_a_dispatch_the_clock_ended_says_the_dispatch_set_the_clock(
            self):
        """C1, C2, C5, C6. The send clock is passed in eight days back, so
        the expiry the dispatch seats (send clock plus 7 days) has passed:
        the dispatch cannot hand anything over, and the next beat ends it
        `dispatch_expired`."""
        card, notice = self._approved(
            "The Loop Hall lifts stopped between floors.")
        s0 = self._db_now() - timedelta(days=8)
        self._send_beat(s0)
        state, expiry = self._state_and_expiry(notice)
        self.assertEqual(state, "dispatching")
        self.assertEqual(expiry, s0 + RULE, "C6: the dispatch's clock moved")
        out = self._send_beat(self._db_now())
        self.assertEqual(out["lifecycle"].get("dispatch_expired"), 1, out)
        self.assertEqual(self._state_and_expiry(notice)[0],
                         "dispatch_expired")

        end = self._sealed_end(card, notice)
        reason = end["reason"]
        self.assertNotIn(OLD, reason,
                         "C1: the sealed end credits a human with the clock "
                         "the dispatch set")
        self.assertIn(expiry.isoformat(), reason)
        self._credits_the_dispatch(reason, expiry)
        self.assertEqual(datetime.fromisoformat(end["expiry"]), s0 + RULE)
        self.assertEqual(end["actor"],
                         ("system_job", "notify.expiry_sweeper"))
        self._rows_carry(notice, reason, "dispatch_expired")

    def test_b_an_active_notice_its_dispatch_clocked_says_the_same(self):
        """C1, C2, C5. The notice dispatches on the present send clock and
        activates; its emails wait behind the texts. The organ's clock is
        passed in one second past the expiry the dispatch seated."""
        card, notice = self._approved(
            "The Loop Hall fire doors are propped open.")
        s0 = self._db_now()
        self._send_beat(s0)
        state, expiry = self._state_and_expiry(notice)
        self.assertEqual(state, "notice_active")
        self.assertEqual(expiry, s0 + RULE)
        self.assertEqual(len(self._end_on(expiry + timedelta(seconds=1))), 1)
        self.assertEqual(self._state_and_expiry(notice)[0], "expired")

        reason = self._sealed_end(card, notice)["reason"]
        self.assertNotIn(OLD, reason, "C1")
        self._credits_the_dispatch(reason, expiry)
        self._rows_carry(notice, reason, "expired")

    def test_c_a_window_a_named_human_chose_names_that_human(self):
        """C3, C6. `B` posts the confession and chooses its window; `A` is
        its approver (C1b). Its end names `B`, never `A`, and never the
        dispatch. (Its one person's text was sent, so its end withdraws no
        row; test_a and test_b read the rows.)"""
        card, _, correction = self._corrected_card(
            "The north stair of Loop Hall is dark.")
        window = (self._db_now().astimezone(
            timezone(timedelta(hours=5, minutes=30)))
                  + timedelta(days=2)).replace(microsecond=0)
        posted = self._post_confession(card, correction, B, window)
        self.assertEqual(posted.status_code, 200, posted.text)
        confession = posted.json()["notice_id"]
        self._signed_beat(loop.FakeWire())
        state, expiry = self._state_and_expiry(confession)
        self.assertEqual(state, "notice_active")
        self.assertEqual(expiry, window, "C6: the chosen window moved")
        self.assertEqual(len(self._end_on(expiry + timedelta(seconds=1))), 1)
        self.assertEqual(self._state_and_expiry(confession)[0], "expired")

        reason = self._sealed_end(card, confession)["reason"]
        self.assertNotIn(OLD, reason)
        self.assertEqual(self._whose(reason, expiry),
                         f"{B} chose this clock when authorizing this notice",
                         "C3: the end does not name the human who chose it")
        self.assertNotIn(A, reason, "C3: the approver is named in the "
                                    "authorizer's place")
        self.assertNotIn("the dispatch set", reason)

    def test_d_a_clock_the_record_does_not_attribute_is_credited_to_nobody(
            self):
        """C4, C2. The expiry is written after dispatch, the store write
        several witnesses on this tree make; neither the dispatch's seal nor
        an authorizer's carries it, so the end names no one."""
        card, notice = self._approved(
            "The Loop Hall boiler room door will not latch.")
        s0 = self._db_now()
        self._send_beat(s0)
        moved = s0 + timedelta(days=1)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET expiry = %s WHERE "
                        "tenant_id = %s AND notice_id = %s",
                        (moved, T1, notice))
        self.assertEqual(len(self._end_on(moved + timedelta(seconds=1))), 1)

        reason = self._sealed_end(card, notice)["reason"]
        self.assertNotIn(OLD, reason, "C4")
        self.assertNotIn("the dispatch set", reason,
                         "C4: a clock the dispatch did not seat is credited "
                         "to it")
        self.assertNotIn("chose this clock", reason)
        self.assertEqual(self._whose(reason, moved), UNATTRIBUTED, "C4")
        self._names_no_seat(reason)

    def test_e_a_chosen_window_moved_afterwards_is_not_credited_to_its_human(
            self):
        """C4, C3. `B` chose a window; the expiry is then written to
        another instant, the same store write as test_d. `B` did not choose
        the clock that ended it, so the end does not name `B`."""
        card, _, correction = self._corrected_card(
            "The south stair of Loop Hall is dark.")
        window = (self._db_now().astimezone(timezone.utc)
                  + timedelta(days=2)).replace(microsecond=0)
        posted = self._post_confession(card, correction, B, window)
        self.assertEqual(posted.status_code, 200, posted.text)
        confession = posted.json()["notice_id"]
        self._signed_beat(loop.FakeWire())
        self.assertEqual(self._state_and_expiry(confession),
                         ("notice_active", window))
        moved = window + timedelta(hours=1)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET expiry = %s WHERE "
                        "tenant_id = %s AND notice_id = %s",
                        (moved, T1, confession))
        self.assertEqual(len(self._end_on(moved + timedelta(seconds=1))), 1)

        reason = self._sealed_end(card, confession)["reason"]
        self.assertNotIn("chose this clock", reason,
                         "C4: a seat is credited with a clock it did not "
                         "choose")
        self.assertNotIn("the dispatch set", reason)
        self.assertEqual(self._whose(reason, moved), UNATTRIBUTED, "C4")
        self._names_no_seat(reason)

    def test_f_an_attribution_that_cannot_be_read_never_holds_the_end_back(
            self):
        """C7, C8. The attribution's read fails (its function is made to
        raise, the one seam it has); the notice still ends on its clock, its
        held rows are withdrawn, and its reason names no one. It says the
        read failed, never that the record does not show who set the clock:
        this notice's `notice.dispatched` sealed exactly this instant."""
        card, notice = self._approved(
            "The Loop Hall laundry room is flooding.")
        s0 = self._db_now()
        self._send_beat(s0)
        state, expiry = self._state_and_expiry(notice)
        self.assertEqual(state, "notice_active")
        with mock.patch.object(lifecycle, "_whose_clock",
                               side_effect=RuntimeError("fictional")):
            with self.assertLogs(lifecycle._LOG, "ERROR"):
                ended = self._end_on(expiry + timedelta(seconds=1))
        self.assertEqual(len(ended), 1, "C7: the end waited on its words")
        self.assertEqual(self._state_and_expiry(notice)[0], "expired")
        reason = self._sealed_end(card, notice)["reason"]
        self.assertEqual(self._whose(reason, expiry), UNREAD,
                         "C8: a failed read is sealed as a fact of the record")
        self.assertNotIn(UNATTRIBUTED, reason, "C8")
        self.assertNotIn(OLD, reason)
        self._names_no_seat(reason)
        self._rows_carry(notice, reason, "expired")

    def test_g_one_sweep_credits_each_notice_to_its_own_setter(self):
        """C9, C3, C10. A confession whose window `B` chose and an ordinary
        notice whose clock the dispatch seated are both due at ONE call of
        the organ. The sweep takes them in expiry order, the confession's
        window first, so an answer read once and reused would credit `B`
        with the dispatch's clock (and the other order would tell the
        confession's readers no human chose its window). Each end names its
        own setter. (The confession's card's first notice may end in the
        same sweep; it is not read here.)"""
        card_c, _, correction = self._corrected_card(
            "The west stair of Loop Hall is dark.")
        window = (self._db_now().astimezone(timezone.utc)
                  + timedelta(days=2)).replace(microsecond=0)
        posted = self._post_confession(card_c, correction, B, window)
        self.assertEqual(posted.status_code, 200, posted.text)
        confession = posted.json()["notice_id"]
        self._signed_beat(loop.FakeWire())
        self.assertEqual(self._state_and_expiry(confession),
                         ("notice_active", window))
        card_o, ordinary = self._approved(
            "The Loop Hall loading dock gate is stuck open.")
        s0 = self._db_now()
        self._send_beat(s0)
        state, expiry = self._state_and_expiry(ordinary)
        self.assertEqual(state, "notice_active")
        self.assertEqual(expiry, s0 + RULE)
        self.assertLess(window, expiry, "the confession is not swept first")

        ended = self._end_on(expiry + timedelta(seconds=1))
        self.assertTrue({confession, ordinary}
                        <= {str(e["notice_id"]) for e in ended},
                        f"both did not end in one sweep: {ended}")
        chose = self._sealed_end(card_c, confession)["reason"]
        self.assertEqual(self._whose(chose, window),
                         f"{B} chose this clock when authorizing this notice",
                         "C9: the confession's end is credited to another "
                         "notice's setter")
        seated = self._sealed_end(card_o, ordinary)["reason"]
        self._credits_the_dispatch(seated, expiry)

    # ── C11: the table ──────────────────────────────────────────────────
    def _at(self, sweep, i, e_d, late):
        """Where the sweep's order puts notice `i`: the instant its clock
        must hold when the organ is called. Notices that end
        `dispatch_expired` on the dispatch's own clock share it (`e_d`) and
        are ordered by their ids, as the organ orders them; every other
        clock is placed around them."""
        tied = [j for j, s in enumerate(sweep) if s.state == DX
                and s.whose != LACKS]
        s = sweep[i]
        if s.state == DX and s.whose != LACKS:
            return e_d
        if tied and i < tied[0]:
            self.assertEqual(s.whose, LACKS, "table: only a written clock "
                             "can pass before a dispatch-expired one")
            return e_d - timedelta(hours=tied[0] - i)
        if s.state == DX:
            return e_d + timedelta(minutes=i - (tied[-1] if tied else 0))
        return late + timedelta(hours=i)

    def _ordinary_active(self, text, send_clock):
        card, notice = self._approved(text)
        self._send_beat(send_clock)
        state, expiry = self._state_and_expiry(notice)
        self.assertEqual(state, "notice_active", "table: not active")
        self.assertEqual(expiry, send_clock + RULE, "table: the dispatch's "
                         "clock moved")
        return card, notice

    def _confession_active(self, text, window):
        card, _, correction = self._corrected_card(text)
        posted = self._post_confession(card, correction, B, window)
        self.assertEqual(posted.status_code, 200, posted.text)
        notice = posted.json()["notice_id"]
        self._signed_beat(loop.FakeWire())
        self.assertEqual(self._state_and_expiry(notice),
                         ("notice_active", window), "table: the window moved")
        return card, notice

    def _dispatching(self, texts, send_clock):
        """Ordinary notices drafted by one beat, each approved by `A`
        through the console's route, and dispatched together on a send
        clock old enough that the clock the dispatch seats has passed: each
        stays `dispatching`. No beat may follow before the sweep (the next
        would end them)."""
        cards = [self._report(t) for t in texts]
        self._send_beat(self._db_now(), understanding=True)
        notices = []
        for card in cards:
            notice, state = self._notice_of(card)
            self.assertEqual(state, "draft")
            self._sign_in(A)
            r = self.client.post(f"/api/console/notices/{notice}/approve",
                                 json={"reason": "the hall must be told"})
            self.assertEqual(r.status_code, 200, r.text)
            notices.append((card, notice))
        self._send_beat(send_clock)
        for _, notice in notices:
            self.assertEqual(self._state_and_expiry(notice),
                             ("dispatching", send_clock + RULE),
                             "table: not dispatching on the dispatch's clock")
        return notices

    def _fails_for(self, failing, how):
        """The one seam the read has, failing for the notices named and
        for no other; every other notice gets the real read."""
        real = lifecycle._whose_clock

        def read(conn, tenant_id, notice_id, expiry):
            if str(notice_id) in failing:
                if how == "statement":
                    with conn.cursor() as cur:
                        cur.execute("SELECT 1 / 0")
                raise RuntimeError("fictional: this notice's read fails")
            return real(conn, tenant_id, notice_id, expiry)
        return mock.patch.object(lifecycle, "_whose_clock", read)

    def _sweep(self, r, sweep, how):
        """Build one sweep's notices, end them in ONE call of the organ,
        and return [(card, notice, expiry)] in the sweep's order."""
        t0 = self._db_now().replace(microsecond=0)
        sent_old = t0 - timedelta(days=8)
        e_d = sent_old + RULE
        late = t0 + timedelta(days=2)
        at = [self._at(sweep, i, e_d, late) for i in range(len(sweep))]
        built = [None] * len(sweep)
        for i, s in enumerate(sweep):
            self.assertFalse(s.state == X and s.whose != LACKS and any(
                o.state == DX for o in sweep[i + 1:]), "table: a clock a "
                "seat or the dispatch seated cannot pass before a "
                "dispatch-expired one")
            text = f"The Loop Hall door {r}{i} is jammed shut."
            if s.state == DX:
                continue
            if SEAT in (s.whose, s.over):
                built[i] = self._confession_active(text, at[i])
            elif s.whose == LACKS:
                built[i] = self._ordinary_active(text, self._db_now())
            else:
                built[i] = self._ordinary_active(text, at[i] - RULE)
        dx = [i for i, s in enumerate(sweep) if s.state == DX]
        if dx:
            made = sorted(self._dispatching(
                [f"The Loop Hall vent {r}{i} is blowing smoke." for i in dx],
                sent_old), key=lambda cn: uuid.UUID(cn[1]))
            for i in dx:      # the organ orders a tie by id: the tied first
                if sweep[i].whose != LACKS:
                    built[i] = made.pop(0)
            for i in dx:
                if sweep[i].whose == LACKS:
                    built[i] = made.pop(0)
        for i, s in enumerate(sweep):   # the clock written after dispatch
            if s.whose == LACKS:
                with self.conn.cursor() as cur:
                    cur.execute("UPDATE spine.notices SET expiry = %s WHERE "
                                "tenant_id = %s AND notice_id = %s",
                                (at[i], T1, built[i][1]))
        rows = []
        for i, (card, notice) in enumerate(built):
            state, expiry = self._state_and_expiry(notice)
            self.assertEqual(expiry, at[i], "table: the clock is not placed")
            rows.append((card, notice, expiry))
        failing = {built[i][1] for i, s in enumerate(sweep)
                   if s.whose == FAILED}
        now = max(at[i] for i, s in enumerate(sweep) if s.state == X)
        errors = []
        with self._fails_for(failing, how), self.assertLogs(
                lifecycle._LOG, "ERROR") as logged:
            ended = expire_due_notices(self.conn, tenant_id=T1,
                                       now=now + timedelta(seconds=1),
                                       errors=errors)
        self.assertEqual(errors, [], "C11: a failed read was counted as a "
                                     "refusal")
        for notice in failing:
            self.assertTrue(any(notice in m for m in logged.output),
                            f"C11: the failed read of {notice} is not logged")
        self.assertEqual([str(e["notice_id"]) for e in ended],
                         [n for _, n, _ in rows], "C11: the sweep did not end "
                         "exactly these notices, in this order")
        self._send_beat(self._db_now())
        return rows

    def test_h_each_notice_of_a_sweep_says_its_own_setter_in_every_order(
            self):
        """C11 (the attack's W3, closed as a family). Each row of `SWEEPS`
        is ONE call of the organ that ends three to five notices in the
        order the row gives. Across the rows every ordered pair of different
        attributions stands adjacent at least once (a good read then a
        failed one and the reverse, a seat then the dispatch and the
        reverse, and the rest), and each attribution ends both `expired` and
        `dispatch_expired`, but a seat's window, which cannot end
        `dispatch_expired` without waiting (see `SWEEPS`). For every notice
        of every row: it ended, in the state the row gives; its sealed end
        is the WHOLE sentence its own setter owes; a failed read is logged
        and never counted as a refusal; and no end sealed earlier, in this
        row or another, changed. Expired notices end on the clock passed in
        (`now=`); dispatch-expired ones on the database's own clock, which
        their dispatch's clock (sent eight days back) has passed."""
        pairs = {(a.whose, b.whose) for _, sweep in SWEEPS
                 for a, b in pairwise(sweep) if a.whose != b.whose}
        self.assertEqual(pairs, {(a, b) for a in WHOSE for b in WHOSE
                                 if a != b}, "table: an order is missing")
        self.assertEqual({(s.whose, s.state) for _, w in SWEEPS for s in w},
                         {(a, st) for a in WHOSE for st in (X, DX)}
                         - {(SEAT, DX)}, "table: a state is missing")
        self.assertEqual({s.over for _, w in SWEEPS for s in w
                          if s.whose == FAILED}, {SEAT, SEATED})
        sealed = {}
        # The table lands more reports in a minute than §5.0's damper admits
        # in its window (counted on the database's own clock), and only
        # waiting would empty that window. The damper is not what this
        # witness reads, so its cap is opened for the table, as
        # test_completion_walk_attack_g and test_ledger_withholds_member_
        # contact open it.
        open_cap = mock.patch.dict(damper.ADMISSION,
                                   {"unverified_per_window": 10 ** 6})
        for r, ((name, sweep), how) in enumerate(zip(SWEEPS, FAILS_BY)):
            with self.subTest(sweep=name, fails_by=how), open_cap:
                rows = self._sweep(r, sweep, how)
                for s, (card, notice, expiry) in zip(sweep, rows):
                    self.assertEqual(self._state_and_expiry(notice)[0],
                                     s.state, f"C11: {notice} did not end")
                    end = self._sealed_end(card, notice)
                    self.assertEqual(
                        end["reason"],
                        f"the notice's own expiry {expiry.isoformat()} "
                        f"passed — {WHOSE[s.whose]}, and the sweeper "
                        f"enforces it",
                        f"C11: the {s.whose} notice of '{name}' is "
                        f"credited with another notice's answer")
                    self.assertEqual(end["actor"],
                                     ("system_job", "notify.expiry_sweeper"))
                    sealed[notice] = (card, end["reason"])
                for notice, (card, reason) in sealed.items():
                    self.assertEqual(self._sealed_end(card, notice)["reason"],
                                     reason, f"C11: the end of {notice}, "
                                     "sealed before, changed")


if __name__ == "__main__":
    unittest.main()
