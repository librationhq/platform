"""#512 · SMS-1, THE INDEPENDENT REVIEWER'S ATTACK, ROUND TWO.

Round one's F1 is cured by one rule in `restore_reach.derive_unreached`: on a
notice that is not a confession, a person is never tasked while any channel of
hers is still live, and a surviving suppression (`no_endpoint`, `opted_out`)
never sends, so it neither holds her last channel open nor tasks her while
another channel is live. This module attacks that rule from the other side:
people the old road tasked at once who must still be tasked, and people the
rule could now leave waiting.

  * A1 and A2 pass.
    A1: on a ROUTINE notice, a high-need person with no phone is tasked and
    paged at her email's own lapse, once, and never before it. The founder's
    ruling of 24 November 2026 (#937, "At once, at the send") makes a missing
    phone itself the lapse only on a notice that overrides quiet hours; a
    routine notice is outside his answer, and there R5's first-lapse clock
    stands. (Until that ruling A1 held the same shape on an elevated notice;
    the ruled behaviour on that seat, at the send and once, is
    `test_no_phone_paged_at_the_send`'s P1b.)
    A2: a held routine notice tasks and pages nobody while it is held (canon:
    "a held routine notice is never falsely counted unreached"; before the
    cure a person with no email on file was tasked, and a high-need one
    paged, at the mint, in the night).
  * O3, OPEN, a fault older than SMS-1 that the cure moves but does not make:
    a held notice that a seat resolves before it sends anything tasks a person
    with no email on file, while her neighbour, to whom nothing was sent
    either, is untasked (#868's M5: "a notice that sent nothing tasks
    nobody").
  * O4, OPEN, #891's condition: with the new writer on 0130's schema, an
    ambiguous text whose provider's list holds the send is stranded; before
    the cure a person with no email on file was still tasked by the
    suppression road, and now she is not.

Every act is a public entry: a signed seat approves and resolves through the
console's routes, `worker.beat` sends through the fake wires, sweeps and
pages. Shapes no door makes are seated and say so. The campus and its helpers
are `test_withdrawn_fallback`'s and `test_sms_accept_is_dispatched`'s,
borrowed whole (never inherited, so their tests do not run here).

Fixtures are fictional: example.edu mail, dialable 201-555-01xx numbers.
"""
import pathlib
import sys
import unittest
from datetime import timedelta

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import worker  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
# Modules, not their classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_sms_accept_is_dispatched as sa  # noqa: E402
from packages.spine.tests import test_withdrawn_fallback as wf  # noqa: E402

T1 = wf.T1


class SmsAcceptAttackR2(unittest.TestCase):
    _wf = wf.WithdrawnFallback.__dict__
    _sa = sa.SmsAcceptIsDispatched.__dict__
    setUpClass = _wf["setUpClass"]
    _number, _person, _drafted = _wf["_number"], _wf["_person"], _wf["_drafted"]
    _sign_in, _approve, _resolve = (_wf["_sign_in"], _wf["_approve"],
                                    _wf["_resolve"])
    _beat, _db_now, _rows = _wf["_beat"], _wf["_db_now"], _wf["_rows"]
    _tasks, _quiet_over = _wf["_tasks"], _wf["_quiet_over"]
    _pages_for, _oncall = _sa["_pages_for"], _sa["_oncall"]

    def _seated(self, rows, high=(), urgency="elevated"):
        """`test_withdrawn_fallback._active_with_rows`, with the people in
        `high` signed high-need (a standing declared dependency): a notice
        of `urgency` signed for its people and set `notice_active` directly,
        carrying the rows given, `[(ref, channel, state, detail,
        accepted_minutes_ago)]`. A `no_endpoint` row carries no address, as
        the mint writes it."""
        people = {ref: {"high_need": ref in high} for ref, *_ in rows}
        notice, _ = self._drafted(urgency, people)
        self._approve(notice)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = 'notice_active', "
                        "expiry = now() + interval '1 day' "
                        "WHERE notice_id = %s", (notice,))
            for ref, channel, state, detail, ago in rows:
                cur.execute(
                    "INSERT INTO spine.delivery_projections (tenant_id, "
                    "notice_id, recipient_ref, channel, endpoint, state, "
                    "detail, accepted_at) VALUES (%s,%s,%s,%s,%s,%s,%s,"
                    + ("NULL" if ago is None
                       else f"now() - interval '{int(ago)} minutes'") + ")",
                    (T1, notice, ref, channel,
                     None if detail == "no_endpoint"
                     else self._number() if channel == "sms"
                     else f"{ref}@example.edu", state, detail))
        return notice

    # ── A1 · a routine notice: her email's own lapse, never before it ────
    def test_A1_ROUTINE_high_need_with_NO_PHONE_is_paged_at_her_email_s_lapse(
            self):
        """The founder's ruling of 24 November 2026 (#937, his label "At
        once, at the send"): on a notice that overrides quiet hours, a
        high-need person's missing phone is itself the lapse, so she is
        tasked and paged at the send (`test_no_phone_paged_at_the_send`'s P1
        and P1b; P1b is the seat this test held on an elevated notice until
        that ruling). A routine notice is not in his answer, and there R5
        and the page lane stand: a high-need person is tasked and paged at
        her FIRST LAPSE, and an address she does not have is no lapse.

        Seated (the last-inch clock is the database's and an accept moment
        fills once, so the email's age is stood for by its accept moment):
        a routine notice; the rows the mint writes for a person with no
        phone, an SMS row `no_endpoint` and an email the ESP took. Hana and
        Hugo are high-need; Hana's email left 59 minutes ago, Hugo's 61.
        Over two beats Hana is neither tasked nor paged, and Hugo is tasked
        once, `unreached_timeout`, by his email's own clock, and paged once.
        (P3 and the attack's F4 hold the routine notice at the send; this
        holds both sides of her email's lapse.)"""
        hana, hugo = f"wf-hana-{wf._letters()}", f"wf-hugo-{wf._letters()}"
        self._oncall()
        notice = self._seated([
            (hana, "sms", "endpoint_suppressed", "no_endpoint", None),
            (hana, "email", "dispatched", None, 59),
            (hugo, "sms", "endpoint_suppressed", "no_endpoint", None),
            (hugo, "email", "dispatched", None, 61)], high={hana, hugo},
            urgency="routine")
        for _ in range(2):
            self._beat(window_at=sa._DAYTIME)
        self.assertEqual(self._tasks(notice),
                         {hugo: [("unreached_timeout", True, True)]},
                         "on a routine notice a high-need person with no "
                         "phone was tasked before her email's own lapse, or "
                         "not at it, or twice")
        self.assertEqual(self._pages_for(notice), [hugo])

    # ── A2 · a held notice counts nobody unreached ────────────────────────
    def _held(self, people):
        """A routine notice under a quiet window covering now, on a two-seam
        beat: every leg is minted and held (`cascade.py`: a routine notice
        honours quiet hours); a person with no email on file gets an email
        row `no_endpoint` at the mint."""
        self._quiet_over(self._db_now())
        self._oncall()
        notice, _ = self._drafted("routine", people)
        self._approve(notice)
        wire = wf.Phones()
        self._beat(wire, window_at=sa._DAYTIME)
        self.assertEqual(wire.sent, [], "the quiet window did not hold")
        return notice

    def test_A2_a_HELD_notice_tasks_and_pages_NOBODY_while_it_is_held(self):
        """Canon (`cascade.py`): "a held routine notice is never falsely
        counted unreached". Ann has no email on file, Hal is high-need with
        no email on file, Bo has both. Every text is held; nothing is live
        but held. Nobody is tasked and nobody is paged. Before the cure Ann
        was tasked and Hal tasked and paged at the mint, in the night, by
        the suppression road beside a text that had not left."""
        ann, hal, bo = (f"wf-ann-{wf._letters()}", f"wf-hal-{wf._letters()}",
                        f"wf-bo-{wf._letters()}")
        notice = self._held({ann: {"email": False},
                             hal: {"email": False, "high_need": True},
                             bo: {}})
        rows = self._rows(notice)
        self.assertEqual(
            {k: v[0] for k, v in rows.items()},
            {(ann, "sms"): "queued", (ann, "email"): "endpoint_suppressed",
             (hal, "sms"): "queued", (hal, "email"): "endpoint_suppressed",
             (bo, "sms"): "queued", (bo, "email"): "queued"})
        self._beat(window_at=sa._DAYTIME)
        self.assertEqual((self._tasks(notice), self._pages_for(notice)),
                         ({}, []))

    # ── O3 · a held notice ended before it sent anything ──────────────────
    @unittest.expectedFailure
    def test_O3_a_HELD_notice_RESOLVED_before_it_sends_tasks_NOBODY(self):
        """EXPECTED_FAILURE: #904 (owner: the last inch, `restore_reach.py`; older than SMS-1): a notice a seat ends before it sent anything tasks a person with no email on file under `endpoint_suppressed`, because `_obligation_survives` reads her mint's `no_endpoint` as an obligation that outlives the end that withdrew her only sendable leg; her neighbour, to whom nothing was sent either, is untasked (#868's M5)
        EXPECTED_FAILURE_PATH: packages/spine/notify/restore_reach.py

        OPEN: a fault older than SMS-1 (before SMS-1 she was tasked even
        earlier, at the mint); SMS-1's cure moved her task from the mint to
        the end and neither made nor cured it. Ann has no email on file, Bo has both; a
        routine notice is held for quiet hours and a seat resolves it before
        anything sends. Property (#868's M2 and M5, `test_withdrawn_fallback`
        test_c): a notice that sent nothing tasks nobody when it ends."""
        ann, bo = f"wf-ann-{wf._letters()}", f"wf-bo-{wf._letters()}"
        notice = self._held({ann: {"email": False}, bo: {}})
        self._resolve(notice)
        self._beat(window_at=sa._DAYTIME)
        self.assertEqual(self._rows(notice)[(ann, "sms")][0],
                         "endpoint_suppressed")
        self.assertEqual(self._tasks(notice), {},
                         "a person to whom nothing was ever sent was tasked "
                         "by the end of a notice that sent nothing, because "
                         "she has no email address")


class NewWriterOldSchemaTwoSeams(unittest.TestCase):
    """#891's condition, on a two-seam beat: SMS-1's writer before 0144 is
    applied (0130's guard reinstalled in this class's own database)."""

    _wf = wf.WithdrawnFallback.__dict__
    _sa = sa.SmsAcceptIsDispatched.__dict__
    _number, _person, _drafted = _wf["_number"], _wf["_person"], _wf["_drafted"]
    _sign_in, _approve = _wf["_sign_in"], _wf["_approve"]
    _beat, _db_now, _rows = _wf["_beat"], _wf["_db_now"], _wf["_rows"]
    _tasks = _wf["_tasks"]
    _texted, _row = _sa["_texted"], _sa["_row"]

    @classmethod
    def setUpClass(cls):
        cls._wf["setUpClass"].__func__(cls)
        law = (db_util.REPO / "db" / "migrations"
               / "0130_an_ambiguous_send_reconciles_or_resends.sql").read_text()
        start = law.index(
            "CREATE OR REPLACE FUNCTION spine.delivery_moves_are_lawful()")
        guard = law[start:law.index("END $$;", start) + len("END $$;")]
        with cls.conn.cursor() as cur:
            cur.execute(guard)

    @unittest.expectedFailure
    def test_O4_a_STRANDED_text_beside_NO_EMAIL_is_still_followed_up(self):
        """EXPECTED_FAILURE: #891 (owner: SMS-1, #512): with the new writer on 0130's schema the reconcile's `outcome_ambiguous → dispatched` on SMS is refused every beat and the row is never resent; the round-one cure reads that ambiguous row as live for as long as her notice is in effect, so a person with no email on file, whom the suppression road still followed up on round one's head, is now never tasked either
        EXPECTED_FAILURE_PATH: packages/spine/notify/send.py
        EXPECTED_FAILURE_PATH: db/migrations/0144_a_providers_accept_is_dispatched.sql

        OPEN, #891's condition (code and migration out of step). On a
        two-seam beat Ola, who has no email on file, is texted; the transport
        dies after the bytes left and the provider's list holds the send.
        Beats run past the reconciliation window and the SMS window.
        Property: she ends reconciled, resent, or with a named human's
        task; never ambiguous and untasked."""
        ola = f"wf-ola-{wf._letters()}"
        s0 = self._db_now() - timedelta(minutes=45)
        notice, _, wire, _ = self._texted({ola: {"email": False}},
                                          wire=sa.Ambiguous(), mail=True,
                                          minutes_ago=45)
        self.assertEqual(self._rows(notice)[(ola, "email")],
                         ("endpoint_suppressed", "no_endpoint"))
        unknown = timedelta(seconds=send_mod.SEND_UNKNOWN_SECONDS + 1)
        for step in (unknown, send_mod.RECONCILIATION_WINDOW + unknown,
                     send_mod.RECONCILIATION_WINDOW + 2 * unknown):
            worker.beat(self.conn, tenant_id=T1, adapter=wire,
                        email_adapter=wf.Mail(), now=wf.NOW,
                        send_clock=s0 + step)
        state = self._row(notice, ola, "sms")[0]
        self.assertTrue(state != "outcome_ambiguous" or self._tasks(notice),
                        f"her text is {state!r}, never reconciled, never "
                        "resent, and nobody is asked to reach her")


if __name__ == "__main__":
    unittest.main()
