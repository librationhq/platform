"""#512 · SMS-1, THE INDEPENDENT REVIEWER'S ATTACK, ROUND ONE.

SMS-1 makes a provider's accept `dispatched` and lets only the carrier's report
earn `gateway_accepted` (founder ruling 161). Every reader that used to stop at
the accept now waits for the carrier. This module drives the readers the
change did not name, and the properties it left unwitnessed.

FINDING F1, BLOCKING (its four tests fail until SMS-1 cures it): the last-inch
sweep has TWO roads to a task (`restore_reach.derive_unreached`). The clock
road is R5's: high-need at the first lapse, ordinary at the last. The other
road is the surviving suppression (`_obligation_survives`): a person who is
not reached and carries an `endpoint_suppressed` row whose reason survives
(`no_endpoint`, `opted_out`) is tasked AT ONCE, whatever her other channels
are doing. Before SMS-1 a texted person was reached at the provider's accept,
so that road never opened for her. Since SMS-1 she is not reached until a
carrier reports, so on a campus whose beat wires both seams, every texted
person with no email on file (`no_endpoint`), or whose email she opted out of
on a routine or elevated notice (`opted_out`), is tasked on the very beat
that sends her text, under `endpoint_suppressed`, and a high-need one is paged
at that moment, at any hour. Her text's 30-minute window never governs her,
and a person the carrier then reports reached stays on the escalations list
as unreached.

FINDING O1/O2, OPEN (expected failures naming #TBD-sms1-deploy-order): the
change states no order of deploy, and in either mixed order an ambiguous text
whose provider's message list holds it is refused by the schema on every beat,
never resent and never tasked. Every database here is built from migration
zero, and no product adapter has a `lookup` today.

Every act is a public entry: a signed seat approves through the console's
route, `worker.beat` sends through the fake wires, sweeps and pages, the email
events door is `POST /webhooks/email/events`, her page is `GET /n/{token}`,
the escalations read is the signed list. SMS-1 has no SMS carrier door, so a
carrier's report enters at the store (`send.record_dlr(channel="sms")`), as
the change's own witnesses do; each such step says so. Shapes no door makes
are seated directly and say so. The campus and its helpers are
`test_withdrawn_fallback`'s and `test_sms_accept_is_dispatched`'s, borrowed
whole (never inherited, so their tests do not run here).

Fixtures are fictional: example.edu mail, dialable 201-555-01xx numbers.
"""
import html
import pathlib
import sys
import unittest
from datetime import timedelta
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import worker  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
# Modules, not their classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_sms_accept_is_dispatched as sa  # noqa: E402
from packages.spine.tests import test_withdrawn_fallback as wf  # noqa: E402

T1 = wf.T1


class Told(wf.Phones):
    """The SMS fake, keeping each body it was handed (journey 3's `got`)."""

    def __init__(self, refuse=()):
        super().__init__(refuse)
        self.got = {}

    def send(self, *, endpoint, body, client_ref):
        ref = super().send(endpoint=endpoint, body=body, client_ref=client_ref)
        self.got[endpoint] = body
        return ref


class SmsAcceptAttackR1(unittest.TestCase):
    _wf = wf.WithdrawnFallback.__dict__
    _sa = sa.SmsAcceptIsDispatched.__dict__
    setUpClass = _wf["setUpClass"]
    _number, _person, _drafted = _wf["_number"], _wf["_person"], _wf["_drafted"]
    _sign_in, _approve = _wf["_sign_in"], _wf["_approve"]
    _beat, _db_now, _rows = _wf["_beat"], _wf["_db_now"], _wf["_rows"]
    _tasks, _escalations = _wf["_tasks"], _wf["_escalations"]
    _active_with_rows = _wf["_active_with_rows"]
    _texted, _card, _row = _sa["_texted"], _sa["_card"], _sa["_row"]
    _carrier, _seals = _sa["_carrier"], _sa["_seals"]
    _suppressions, _pages_for = _sa["_suppressions"], _sa["_pages_for"]
    _oncall = _sa["_oncall"]

    # ── F1 · the surviving-suppression road opens at the accept ──────────
    def test_F1a_a_TEXTED_person_with_NO_EMAIL_is_not_tasked_inside_her_window(
            self):
        """F1, BLOCKING (#512): an ordinary person whose text the provider took seconds ago and whose email row is `no_endpoint` is tasked on the same beat under `endpoint_suppressed`, because `derive_unreached`'s suppression road does not wait for a live channel's window; before SMS-1 her accept was reach and the road never opened

        A two-seam beat (the email seam wired, as journeys 3 and 4 and the
        living loop wire it). Ann has a phone and no email on file; Bo has
        both. An urgent notice texts both now. Both texts are `dispatched`,
        inside the ratified 30 minutes, and no carrier has answered. R5: an
        ordinary person is tasked when her last channel closes. Property:
        nobody is tasked while every attempted channel is inside its window
        and no channel is dead; the two people differ only in an email
        address the machine never had."""
        ann, bo = f"wf-ann-{wf._letters()}", f"wf-bo-{wf._letters()}"
        notice, phone, wire, _ = self._texted(
            {ann: {"email": False}, bo: {}}, mail=True, minutes_ago=0)
        # both texts left (their rung is W1's subject, not this test's); her
        # email row records that there was no address; his email left too
        rows = self._rows(notice)
        self.assertEqual(sorted(wire.sent), sorted(phone.values()))
        self.assertEqual(rows[(ann, "email")],
                         ("endpoint_suppressed", "no_endpoint"))
        self.assertEqual(rows[(bo, "email")][0], "dispatched")
        self.assertEqual(
            self._tasks(notice), {},
            "a person whose text left seconds ago, inside its 30-minute "
            "window, was handed to a human at the accept, because she has no "
            "email address; her neighbour with one waits the window")

    def test_F1b_a_HIGH_NEED_person_with_NO_EMAIL_is_not_PAGED_at_the_accept(
            self):
        """F1, BLOCKING (#512): a high-need person with no email on file is tasked and the on-call is paged on the beat that sends her text (`paging.py` arm 3 pages every open high-need task, at any hour), not at her first lapse; the change's limit "no texted drill with a roster may run past minute 30" does not hold the page back

        R5 and the page lane's own reading of the founder (`paging.py`: "a
        named human immediately at timeout"): a high-need person is tasked
        and paged at her FIRST LAPSE. Hal's text left now; his first lapse is
        minute 30. Property: no page and no task for him on this beat."""
        hal = f"wf-hal-{wf._letters()}"
        self._oncall()
        notice, phone, wire, _ = self._texted(
            {hal: {"email": False, "high_need": True}}, mail=True,
            minutes_ago=0, window_at=sa._DAYTIME)
        self.assertEqual(wire.sent, [phone[hal]])
        self.assertEqual(self._rows(notice)[(hal, "email")],
                         ("endpoint_suppressed", "no_endpoint"))
        self.assertEqual(
            (self._pages_for(notice), self._tasks(notice)), ([], {}),
            "the on-call was paged about a high-need person whose text left "
            "seconds ago, before any window could lapse")

    def test_F1c_an_EMAIL_OPT_OUT_on_an_ELEVATED_notice_tasks_her_at_the_accept(
            self):
        """F1, BLOCKING (#512): the same road through `opted_out`: an elevated notice honours her email opt-out (Q-38), her email row is `endpoint_suppressed opted_out`, and she is tasked on the beat that sends her text

        Cy has a phone and an email she opted out of (the contact mirror's
        own column, as the roster sync writes it). An elevated notice texts
        her now and withholds the email (Q-38: elevated honours an
        opt-out). Property: not tasked while her text is inside its window."""
        cy = f"wf-cy-{wf._letters()}"
        notice, _ = self._drafted("elevated", {cy: {"email": False}})
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, opted_out, source, as_of, mirrored_at) "
                "VALUES (%s,%s,'email',%s,TRUE,'sis.contacts',%s,%s)",
                (T1, cy, f"{cy}@example.edu", wf.NOW - timedelta(hours=1),
                 wf.NOW))
        self._approve(notice)
        wire = wf.Phones()
        out = worker.beat(self.conn, tenant_id=T1, adapter=wire,
                          email_adapter=wf.Mail(), now=wf.NOW,
                          send_clock=self._db_now())
        self.assertNotIn("dispatch", out["errors"], out["errors"])
        self.assertEqual(len(wire.sent), 1, "her text did not leave")
        self.assertEqual(self._rows(notice)[(cy, "email")],
                         ("endpoint_suppressed", "opted_out"))
        self.assertEqual(self._tasks(notice), {},
                         "her text left seconds ago and she was handed to a "
                         "human because she opted out of email")

    def test_F1d_a_person_the_CARRIER_reports_REACHED_inside_her_window_is_not_on_the_list(
            self):
        """F1, BLOCKING (#512): the task opened at the accept by the suppression road stays open after the carrier reports her text delivered, so the signed escalations list keeps a reached person as unreached; her neighbour with an email address is never listed

        What it does to a person once the carrier's door lands (#512's next
        slice): Dee's text is sent, the carrier reports it delivered a
        minute later (at the store: SMS-1 has no SMS door), and a human is
        still asked to reach her. Property: a person whose carrier reported
        delivery inside her window is not on the escalations list."""
        dee, eve = f"wf-dee-{wf._letters()}", f"wf-eve-{wf._letters()}"
        notice, _, _, _ = self._texted({dee: {"email": False}, eve: {}},
                                       mail=True, minutes_ago=0)
        for who in (dee, eve):
            self._carrier(notice, who, "delivered")   # at the store
            self.assertEqual(self._row(notice, who, "sms")[0],
                             "gateway_accepted")
        self._beat()
        _, listed = self._escalations(notice)
        self.assertEqual(listed, {},
                         "a person her carrier reported reached is still on "
                         "the list a human works, as unreached")

    @unittest.expectedFailure
    def test_O2_the_OLD_writer_on_0144_with_a_provider_LIST_never_STRANDS_her(
            self):
        """EXPECTED_FAILURE: #TBD-sms1-deploy-order (owner: SMS-1, #512): W13 holds the old writer on 0144 only for a provider with no message list; where the list answers (`lookup`), the old reconcile asks for `outcome_ambiguous → gateway_accepted`, 0144 refuses it on every beat (`refused_other`), the row is never resent, and she is never tasked
        EXPECTED_FAILURE_PATH: packages/spine/notify/send.py
        EXPECTED_FAILURE_PATH: db/migrations/0144_a_providers_accept_is_dispatched.sql

        OPEN, under two conditions nobody has said we support: code from
        before SMS-1 running on 0144 (a deploy that migrates first), and a
        provider whose message list answers (no product adapter has a
        `lookup` today). The old `_ACCEPT_STATE` is patched in, as W13 does.
        Pia's transport dies after the bytes left; the list holds the send.
        Property: she ends reconciled, resent, or with a named human's
        task; never ambiguous and untasked."""
        pia = f"wf-pia-{wf._letters()}"
        s0 = self._db_now() - timedelta(minutes=45)
        with mock.patch.dict(send_mod._ACCEPT_STATE,
                             {"sms": "gateway_accepted"}):
            notice, _, wire, _ = self._texted({pia: {"email": False}},
                                              wire=sa.Ambiguous(),
                                              minutes_ago=45)
            unknown = timedelta(seconds=send_mod.SEND_UNKNOWN_SECONDS + 1)
            for step in (unknown, send_mod.RECONCILIATION_WINDOW + unknown,
                         send_mod.RECONCILIATION_WINDOW + 2 * unknown):
                worker.beat(self.conn, tenant_id=T1, adapter=wire,
                            email_adapter=None, now=wf.NOW,
                            send_clock=s0 + step)
        state = self._row(notice, pia, "sms")[0]
        self.assertTrue(state != "outcome_ambiguous" or self._tasks(notice),
                        f"her text is {state!r}, never reconciled, never "
                        "resent, and nobody is asked to reach her")

    def test_F1_control_the_same_people_on_an_SMS_ONLY_beat_wait_the_window(
            self):
        """The control F1a stands on (passes): the same two people, the
        beat wiring the SMS seam alone (no email rows at all), inside the
        window: nobody is tasked; past it (31 minutes), both are, once each,
        under `unreached_timeout` (W1's clock)."""
        ann, bo = f"wf-ann-{wf._letters()}", f"wf-bo-{wf._letters()}"
        early, _, _, _ = self._texted({ann: {"email": False}, bo: {}},
                                      minutes_ago=0)
        self.assertEqual(self._tasks(early), {})
        an2, bo2 = f"wf-ann-{wf._letters()}", f"wf-bo-{wf._letters()}"
        late, _, _, _ = self._texted({an2: {"email": False}, bo2: {}},
                                     minutes_ago=31)
        self.assertEqual(self._tasks(late), {
            an2: [("unreached_timeout", False, True)],
            bo2: [("unreached_timeout", False, True)]})

    # ── the complaint lookup's channel predicate is not dead (B2b) ───────
    def test_P1_a_COMPLAINT_on_a_SHARED_reference_suppresses_HER_EMAIL_alone(
            self):
        """The maker's break B2b (the channel predicate removed from the
        complaint's own lookup) turned nothing red. Seated (no fake issues
        colliding ids): her SMS row and her email row carry the same
        receipt, W5's shape, and the email door receives a Complaint. With
        the predicate the complaint's lookup finds her email row alone: the
        email address is suppressed (founder ruling 7), the email row
        fails, the SMS row and her phone are untouched. Without it the
        lookup finds two rows and refuses, and her complaint, the one act
        ruling 7 is about, is dropped on every retry."""
        fay = f"wf-fay-{wf._letters()}"
        notice = self._active_with_rows([
            (fay, "sms", "dispatched", None, 5),
            (fay, "email", "dispatched", None, 5)])
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.delivery_projections SET receipt_ref = "
                        "'SHARED-wf-cmp' WHERE tenant_id = %s AND "
                        "notice_id = %s", (T1, notice))
            cur.execute("SELECT channel, endpoint FROM "
                        "spine.delivery_projections WHERE tenant_id = %s AND "
                        "notice_id = %s", (T1, notice))
            ends = dict(cur.fetchall())
        r = self.client.post("/webhooks/email/events", json={
            "provider_ref": "SHARED-wf-cmp", "event": "Complaint"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual((self._row(notice, fay, "email")[:2],
                          self._row(notice, fay, "sms")[0]),
                         (("failed", "dlr:complaint"), "dispatched"))
        self.assertEqual((self._suppressions(ends["email"]),
                          self._suppressions(ends["sms"])), (1, 0),
                         "her complaint did not suppress her email address, "
                         "or it stopped her phone")

    def test_P2_an_SMS_COMPLAINT_suppresses_nothing_and_moves_nothing(self):
        """`_COMPLAINT_CHANNELS`, the second belt, lost its only witness:
        `test_cascade_cancel`'s complaint test now stops at the channel
        lookup (`no email delivery carries ref`) and stays green with the
        belt gone. The belt is what stands between the carrier's door to
        come (it will pass `channel="sms"`) and a phone stopped on a ruling
        about email. At the store: a `complaint` on her SMS row suppresses
        nothing and is refused by name; the row does not move."""
        gil = f"wf-gil-{wf._letters()}"
        notice, phone, _, _ = self._texted({gil: {"email": False}},
                                           minutes_ago=5)
        before = self._row(notice, gil, "sms")
        with self.assertRaisesRegex(ValueError, "no lawful move"):
            send_mod.record_dlr(self.conn, tenant_id=T1,
                                provider_ref=before[2], status="complaint",
                                channel="sms")
        self.assertEqual((self._row(notice, gil, "sms"),
                          self._suppressions(phone[gil])), (before, 0))

    # ── #870's page, read while her text is only dispatched ──────────────
    def test_P3_her_PAGE_shows_her_WORDS_at_dispatched_and_after_each_answer(
            self):
        """#870 (the notice page shows the words she was sent) composed with
        SMS-1. Ida and Jo are texted; nothing has answered: their rows are
        `dispatched`, and each link opens the words her phone got. The
        carrier then reports Ida's delivered and Jo's failed (at the store):
        each page still carries the same words, and no fetch moved a row."""
        ida, jo = f"wf-ida-{wf._letters()}", f"wf-jo-{wf._letters()}"
        wire = Told()
        notice, phone, _, _ = self._texted({ida: {"email": False},
                                            jo: {"email": False}},
                                           minutes_ago=5, wire=wire)
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_ref, page_token::text FROM "
                        "spine.delivery_projections WHERE tenant_id = %s "
                        "AND notice_id = %s AND channel = 'sms'",
                        (T1, notice))
            token = dict(cur.fetchall())

        def page(who):
            said, link = wire.got[phone[who]].rsplit("\n", 1)
            self.assertTrue(link.endswith(f"/n/{token[who]}"), link)
            r = self.client.get(f"/n/{token[who]}")
            self.assertEqual(r.status_code, 200, r.text)
            self.assertIn(html.escape(said, quote=True), r.text,
                          f"{who}'s page does not carry the words her "
                          "phone got")
            self.assertNotIn("cannot be shown", r.text)
        for who in (ida, jo):
            page(who)
            self.assertEqual(self._row(notice, who, "sms")[0], "dispatched",
                             "a page fetch moved her delivery")
        self._carrier(notice, ida, "delivered")   # at the store
        self._carrier(notice, jo, "failed")       # at the store
        for who, state in ((ida, "gateway_accepted"), (jo, "failed")):
            page(who)
            self.assertEqual(self._row(notice, who, "sms")[0], state)

    # ── a row written before SMS-1 ────────────────────────────────────────
    def test_P4_a_LEGACY_provider_accept_at_gateway_accepted_reads_as_before(
            self):
        """Seated, and said plainly: no product path writes it after SMS-1.
        A row at `gateway_accepted` from an accept recorded before SMS-1 is
        still read as reached (the description: rows already there are not
        moved): 31 minutes on, nobody is tasked. A carrier's "delivered" on
        it is an identity that cancels her held email; a later "failed" is
        recorded and she is tasked exactly once, `channel_failed`."""
        kim = f"wf-kim-{wf._letters()}"
        notice = self._active_with_rows([
            (kim, "sms", "gateway_accepted", None, 31),
            (kim, "email", "queued", None, None)])
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.delivery_projections SET receipt_ref = "
                        "'SM-wf-legacy' WHERE tenant_id = %s AND "
                        "notice_id = %s AND channel = 'sms'", (T1, notice))
            # the cascade's hold on her email (`cascade.py`): due in an hour,
            # so no beat here releases it
            cur.execute("UPDATE spine.delivery_projections SET "
                        "deferred_until = now() + interval '1 hour' WHERE "
                        "tenant_id = %s AND notice_id = %s AND "
                        "channel = 'email'", (T1, notice))
        self._beat()
        self.assertEqual(self._tasks(notice), {})
        send_mod.record_dlr(self.conn, tenant_id=T1,
                            provider_ref="SM-wf-legacy", status="delivered",
                            channel="sms")
        self.assertEqual((self._row(notice, kim, "sms")[0],
                          self._row(notice, kim, "email")[:2]),
                         ("gateway_accepted",
                          ("endpoint_suppressed",
                           "cancelled: sms delivered first")))
        send_mod.record_dlr(self.conn, tenant_id=T1,
                            provider_ref="SM-wf-legacy", status="failed",
                            channel="sms")
        self._beat()
        self._beat()
        self.assertEqual(self._tasks(notice),
                         {kim: [("channel_failed", False, True)]})

    # ── reports out of order and twice: one fact, one human ──────────────
    def test_P5_REPEATED_and_CONTRADICTED_reports_open_ONE_task_and_ONE_page(
            self):
        """At the store. Liv (high-need) and Max: each carrier says
        delivered, delivered, failed, failed, then delivered. The repeats
        write and seal nothing; the late "delivered" is refused; each is
        tasked once, `channel_failed`, across three beats, and the on-call is
        paged once, for Liv alone."""
        liv, max_ = f"wf-liv-{wf._letters()}", f"wf-max-{wf._letters()}"
        self._oncall()
        notice, _, _, _ = self._texted(
            {liv: {"email": False, "high_need": True},
             max_: {"email": False}}, minutes_ago=5, sweep=False)
        card = self._card(notice)
        for who in (liv, max_):
            for status in ("delivered", "delivered", "failed", "failed"):
                self._carrier(notice, who, status)
            with self.assertRaisesRegex(ValueError, "no lawful move"):
                self._carrier(notice, who, "delivered")
        moves = [p["to"] for p in self._seals(card, "delivery.state_changed")]
        self.assertEqual(sorted(moves).count("gateway_accepted"), 2, moves)
        self.assertEqual(sorted(moves).count("failed"), 2, moves)
        for _ in range(3):
            worker.beat(self.conn, tenant_id=T1, adapter=wf.Phones(),
                        email_adapter=None, now=wf.NOW,
                        window_at=sa._DAYTIME)
        self.assertEqual(self._tasks(notice), {
            liv: [("channel_failed", True, True)],
            max_: [("channel_failed", False, True)]})
        self.assertEqual(self._pages_for(notice), [liv])

    # ── the cancelled sibling beside a notice's end (#868's arm) ─────────
    def test_P6_a_SIBLING_cancelled_DELIVERED_FIRST_then_the_END_then_FAILED(
            self):
        """An elevated notice cascades; the carrier reports Nia's text
        delivered (at the store) and her held email is cancelled "delivered
        first". A seat then resolves the notice (nothing is left queued for
        the end to withdraw), and the carrier reports the text failed. The
        cancelled leg is closed, never read as the end's withdrawal: she is
        tasked once, `channel_failed`, on the signed list."""
        nia = f"wf-nia-{wf._letters()}"
        notice, _, _, _ = self._texted({nia: {}}, urgency="elevated",
                                       mail=True, sweep=False)
        self._carrier(notice, nia, "delivered")
        self._sign_in()
        r = self.client.post(f"/api/console/notices/{notice}/resolve",
                             json={"reason": "the power is back on"})
        self.assertEqual(r.status_code, 200, r.text)
        state, detail, _, _ = self._row(notice, nia, "email")
        # the cascade's own hold reason, then the cancel's mark (`record_dlr`)
        self.assertEqual(state, "endpoint_suppressed")
        self.assertTrue(detail.endswith(" — cancelled: sms delivered first"),
                        detail)
        self.assertNotIn(": never sent", detail)
        self._carrier(notice, nia, "failed")
        self._beat()
        self._beat()
        self.assertEqual(self._tasks(notice),
                         {nia: [("channel_failed", False, True)]})
        _, listed = self._escalations(notice)
        self.assertEqual(listed, {nia: ("channel_failed", False, wf.OWNER,
                                        "notice_resolved")})


class NewWriterOldSchema(unittest.TestCase):
    """The deploy's other order: SMS-1's writer running before 0144 is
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
    def test_O1_an_AMBIGUOUS_text_the_provider_holds_is_never_STRANDED(self):
        """EXPECTED_FAILURE: #TBD-sms1-deploy-order (owner: SMS-1, #512): the description states no order of deploy; with the new writer on 0130's schema the reconcile's `outcome_ambiguous → dispatched` on SMS is refused on every beat (`refused_other`), the row is never resent, and the ordinary person whose only row it is is never tasked (W6's shape)
        EXPECTED_FAILURE_PATH: packages/spine/notify/send.py
        EXPECTED_FAILURE_PATH: db/migrations/0144_a_providers_accept_is_dispatched.sql

        OPEN: a deploy that runs code before its migration is a condition
        nobody has said we support; every database here is built from
        migration zero. Ola's transport dies after the bytes left; the
        provider's list holds the send. Beats run past the reconciliation
        window and the SMS window. Property: she ends reconciled, resent,
        or with a named human's task; never ambiguous and untasked."""
        ola = f"wf-ola-{wf._letters()}"
        s0 = self._db_now() - timedelta(minutes=45)
        notice, _, wire, _ = self._texted({ola: {"email": False}},
                                          wire=sa.Ambiguous(),
                                          minutes_ago=45)
        unknown = timedelta(seconds=send_mod.SEND_UNKNOWN_SECONDS + 1)
        for step in (unknown, send_mod.RECONCILIATION_WINDOW + unknown,
                     send_mod.RECONCILIATION_WINDOW + 2 * unknown):
            worker.beat(self.conn, tenant_id=T1, adapter=wire,
                        email_adapter=None, now=wf.NOW, send_clock=s0 + step)
        state = self._row(notice, ola, "sms")[0]
        self.assertTrue(state != "outcome_ambiguous" or self._tasks(notice),
                        f"her text is {state!r}, never reconciled, never "
                        "resent, and nobody is asked to reach her")


if __name__ == "__main__":
    unittest.main()
