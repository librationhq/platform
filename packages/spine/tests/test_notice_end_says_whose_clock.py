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
from datetime import datetime, timedelta, timezone
from unittest import mock

from packages.spine import worker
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


if __name__ == "__main__":
    unittest.main()
