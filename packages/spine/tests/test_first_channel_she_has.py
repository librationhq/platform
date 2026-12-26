"""#905: THE FIRST CHANNEL SHE HAS FIRES AT THE PLAN'S BASE MOMENT.

The send plan is made once per notice from the campus's channels
(`send.py`, the mint), and `cascade.plan_channels` staggers the second channel
15 minutes behind the first on every class that is not parallel (slate G). A
person with no phone on file has no first channel: her SMS leg is withheld
`no_endpoint`, and her only message, the email, waited the 15 minutes that
exist to give a text time to arrive. The same holds for a person whose SMS is
withheld `opted_out` on a routine or elevated notice (Q-38 honours it; Q-37
honours the endpoint's own STOP), because that leg is never driven.

The rule: for each person, the first channel she can actually be sent on
fires at the plan's base moment, and the stagger counts from it. A person with
both channels is unchanged; urgent is parallel and unchanged; a held routine
notice releases everyone at the window's end, her email included.

Every act is a public entry: a signed-in seat approves through the console's
route; `worker.beat` dispatches with the send clock passed in (`send_clock`,
never the wall clock) and sends through the fake wires, which record what
they receive. The draft is `assess_and_draft`'s, as in `test_send_clock`.
The roster's own opt-out (`member_contacts.opted_out`, the SIS mirror) is
fixture data, as every contact here is.

Fixtures are fictional: example.edu mail, dialable 201-555-01xx numbers.
"""
import pathlib
import sys
import unittest
from datetime import timedelta
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import worker  # noqa: E402
from packages.spine.tests import test_withdrawn_fallback as wf  # noqa: E402

T1 = wf.T1
#: the campus clock `_quiet_over` sets: a zone without daylight saving
TZ = "America/Phoenix"
STAGGER = "staggered 15 min behind the primary channel"


class FirstChannelSheHas(unittest.TestCase):
    _wf = wf.WithdrawnFallback.__dict__
    setUpClass = _wf["setUpClass"]
    _number, _drafted = _wf["_number"], _wf["_drafted"]
    _sign_in, _approve = _wf["_sign_in"], _wf["_approve"]
    _db_now, _quiet_over = _wf["_db_now"], _wf["_quiet_over"]

    # ── fixture ──────────────────────────────────────────────────────
    def _person(self, cur, ref, space, *, phone=True, email=True,
                sms_opted_out=False):
        """A resident of `space` with the contacts the roster has for her:
        a phone (or none), an email (or none), and the roster's own SMS
        opt-out."""
        cur.execute(
            "INSERT INTO spine.memberships (tenant_id, member_ref, "
            "entity_ref, relation, valid_from, source, as_of, "
            "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
            "'sis.housing',%s,%s)",
            (T1, ref, space, wf.NOW - timedelta(days=30),
             wf.NOW - timedelta(hours=1), wf.NOW))
        number = self._number() if phone else None
        contacts = []
        if phone:
            contacts.append(("sms", number, sms_opted_out))
        if email:
            contacts.append(("email", f"{ref}@example.edu", False))
        for channel, endpoint, opted_out in contacts:
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, opted_out, source, as_of, mirrored_at) "
                "VALUES (%s,%s,%s,%s,%s,'sis.contacts',%s,%s)",
                (T1, ref, channel, endpoint, opted_out,
                 wf.NOW - timedelta(hours=1), wf.NOW))
        return number

    def _quiet_away(self, instant):
        """A campus clock and a quiet window that does NOT cover `instant`
        (both restored afterwards): a routine notice in the daytime."""
        self._quiet_over(instant + timedelta(hours=4))

    def _beat(self, send_clock):
        """One beat at `send_clock`. Returns what the two fake wires received
        for THIS test's people only (`self.mine`): the class shares one
        database, and a later send clock also drives an earlier test's held
        rows."""
        phones, mail = wf.Phones(), wf.Mail()
        out = worker.beat(self.conn, tenant_id=T1, adapter=phones,
                          email_adapter=mail, now=wf.NOW,
                          send_clock=send_clock)
        self.assertNotIn("dispatch", out["errors"], out["errors"])
        return ([e for e in phones.sent if e in self.mine],
                sorted(e for e in mail.sent if e in self.mine), out)

    def _people(self, urgency, people):
        refs = {k: f"fc-{k}-{wf._letters()}" for k in people}
        notice, phone = self._drafted(urgency, {refs[k]: how
                                                for k, how in people.items()})
        self.mine = {e for e in phone.values() if e} | {
            f"{r}@example.edu" for r in refs.values()}
        return notice, refs, phone

    def _rows(self, notice):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT recipient_ref, channel, state, deferred_until, "
                "detail, accepted_at FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s", (T1, notice))
            return {(m, c): (s, d, why, acc)
                    for m, c, s, d, why, acc in cur.fetchall()}

    def _seal(self, notice):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT payload FROM spine.event_staging WHERE literal = "
                "'notice.dispatched' AND payload->>'notice_id' = %s",
                (notice,))
            [(payload,)] = cur.fetchall()
            return payload

    # ── the witnesses ────────────────────────────────────────────────
    def test_T1_ELEVATED_her_EMAIL_goes_at_the_SEND_when_she_has_NO_PHONE(
            self):
        """M1, M9, M11, M17. An elevated notice. Ann has an email and no
        phone; Bo has both. On the beat that sends: Bo's text and Ann's
        email arrive; Bo's email waits the window. Ann's email row carries
        no wait sentence, and the dispatch seal records her re-based clock
        beside the notice's plan."""
        s0 = self._db_now()
        notice, p, phone = self._people("elevated", {
            "ann": {"phone": False}, "bo": {}})
        ann, bo = p["ann"], p["bo"]
        self._approve(notice)
        texts, mails, _ = self._beat(s0)
        self.assertEqual(texts, [phone[bo]])
        self.assertEqual(mails, [f"{ann}@example.edu"],
                         "her only message waited for a text that does "
                         "not exist")
        rows = self._rows(notice)
        self.assertEqual(rows[(ann, "sms")][:3],
                         ("endpoint_suppressed", None, "no_endpoint"))
        self.assertEqual(rows[(ann, "email")][0], "dispatched")
        self.assertIsNone(rows[(ann, "email")][1])
        self.assertIsNone(rows[(ann, "email")][2],
                          "her row says why it waits, and it did not wait")
        state, until, why, _ = rows[(bo, "email")]
        self.assertEqual((state, until), ("queued", s0 + timedelta(
            minutes=15)))
        self.assertIn(STAGGER, why)
        seal = self._seal(notice)
        self.assertIn(STAGGER, seal["channels"]["email"]["reason"])
        self.assertEqual(seal["first_channel_she_has"], {
            "email": {"deferred_until": None, "reason": None, "people": 1}},
            seal)

    def test_T2_ROUTINE_in_the_DAYTIME_her_EMAIL_goes_at_the_SEND(self):
        """M1. The same on a routine notice outside quiet hours."""
        s0 = self._db_now()
        self._quiet_away(s0)
        notice, p, phone = self._people("routine", {
            "ann": {"phone": False}, "bo": {}})
        self._approve(notice)
        texts, mails, _ = self._beat(s0)
        self.assertEqual(texts, [phone[p["bo"]]])
        self.assertEqual(mails, [f"{p['ann']}@example.edu"])
        self.assertEqual(self._rows(notice)[(p["bo"], "email")][:2],
                         ("queued", s0 + timedelta(minutes=15)))

    def test_T3_a_person_with_BOTH_channels_is_spaced_EXACTLY_as_today(self):
        """M2, M3, M16. Bo alone (both channels) on an elevated notice: the
        text at the send, the email at the window and not before."""
        s0 = self._db_now()
        notice, p, phone = self._people("elevated", {"bo": {}})
        bo = p["bo"]
        self._approve(notice)
        texts, mails, _ = self._beat(s0)
        self.assertEqual((texts, mails), ([phone[bo]], []))
        _, mails, _ = self._beat(s0 + timedelta(minutes=14))
        self.assertEqual(mails, [], "his email doubled his text")
        _, mails, _ = self._beat(s0 + timedelta(minutes=15))
        self.assertEqual(mails, [f"{bo}@example.edu"])

    def test_T4_a_TEXT_she_OPTED_OUT_of_is_no_first_channel(self):
        """M4. An elevated notice honours her SMS opt-out (Q-38): Cy's text
        is withheld `opted_out` and will never be driven, so her email goes
        at the send."""
        s0 = self._db_now()
        notice, p, _ = self._people("elevated", {"cy": {"sms_opted_out": True}})
        cy = p["cy"]
        self._approve(notice)
        texts, mails, _ = self._beat(s0)
        self.assertEqual(texts, [])
        self.assertEqual(mails, [f"{cy}@example.edu"])
        self.assertEqual(self._rows(notice)[(cy, "sms")][::2],
                         ("endpoint_suppressed", "opted_out"))

    def test_T5_a_HELD_routine_notice_releases_her_EMAIL_at_the_WINDOW_S_END(
            self):
        """M5, M6, M9. A routine notice inside a quiet window: everything is
        held. At the window's end Bo's text and Ann's email go; Bo's email
        15 minutes later. Ann's row carries the hold's sentence, not the
        stagger's, and nothing of hers goes during the window."""
        s0 = self._db_now()
        self._quiet_over(s0)
        local = s0.astimezone(ZoneInfo(TZ))
        end = (local + timedelta(minutes=60)).replace(second=0, microsecond=0)
        notice, p, phone = self._people("routine", {
            "ann": {"phone": False}, "bo": {}})
        ann, bo = p["ann"], p["bo"]
        self._approve(notice)
        texts, mails, _ = self._beat(s0)
        self.assertEqual((texts, mails), ([], []),
                         "something was sent during quiet hours")
        rows = self._rows(notice)
        self.assertEqual(rows[(ann, "email")][1], end)
        self.assertIn("held for quiet hours", rows[(ann, "email")][2])
        self.assertNotIn("staggered", rows[(ann, "email")][2])
        self.assertEqual(rows[(bo, "sms")][1], end)
        self.assertEqual(rows[(bo, "email")][1], end + timedelta(minutes=15))
        texts, mails, _ = self._beat(end)
        self.assertEqual((texts, mails),
                         ([phone[bo]], [f"{ann}@example.edu"]))
        _, mails, _ = self._beat(end + timedelta(minutes=15))
        self.assertEqual(mails, [f"{bo}@example.edu"])

    def test_T6_URGENT_is_parallel_and_UNCHANGED(self):
        """M7. Urgent fires every channel at once, for both people."""
        s0 = self._db_now()
        notice, p, phone = self._people("urgent", {
            "ann": {"phone": False}, "bo": {}})
        self._approve(notice)
        texts, mails, _ = self._beat(s0)
        self.assertEqual(texts, [phone[p["bo"]]])
        self.assertEqual(mails, sorted(
            [f"{p['ann']}@example.edu", f"{p['bo']}@example.edu"]))
        self.assertNotIn("first_channel_she_has", self._seal(notice))

    def test_T7_her_REACH_WINDOW_counts_from_when_her_email_LEFT(self):
        """M12, M13. `restore_reach` counts each channel's window from the
        row's own accept moment. Ann's email was accepted on the send
        beat, so her 60 minutes run from the send, not from 15 minutes
        later."""
        s0 = self._db_now() - timedelta(minutes=5)
        notice, p, _ = self._people("elevated", {"ann": {"phone": False}})
        self._approve(notice)
        self._beat(s0)
        self.assertEqual(self._rows(notice)[(p["ann"], "email")][3], s0)


if __name__ == "__main__":
    unittest.main()
