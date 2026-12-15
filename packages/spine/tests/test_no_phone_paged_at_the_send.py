"""THE FOUNDER'S DECISION OF 24 NOVEMBER 2026 (#512, #563): A HIGH-NEED PERSON
WITH NO PHONE ON FILE IS PAGED AT THE SEND.

His chosen label, verbatim: "At once, at the send (Recommended)". The
question: a high-need person has no phone on file and an elevated notice goes
out; when is the on-call paged to send a human to her? His answer: at once,
when the notice is sent; for her the missing phone is itself the lapse.

The rule here: on a notice that overrides quiet hours and is not a
confession, a high-need person whose text leg is `no_endpoint` at the mint is
followed up on the send beat under `endpoint_suppressed` (the lexicon's
sentence: "their endpoint is suppressed, and they are still owed this notice
on another handle — the obligation survives the suppression"), and the page
lane pages that task once. Not in his answer, so not built: a text she opted
out of, a person who is not high-need, a routine notice. A held routine
notice tasks and pages nobody while it is held.

Every act is a public entry: a signed-in seat approves through the console's
route and sets the on-call roster; `worker.beat` dispatches on a passed-in
send clock and sweeps, pages and delivers the page over the SMS seam; the
on-call's fake wire records what it receives; the escalations read is a
signed-in seat's. One witness is seated and says so (P1b): the last-inch
clock is the database's and no seam moves it, and an accept moment fills
once, so her email's own lapse is stood for by rows inserted with an email
accepted 61 minutes ago.

Fixtures are fictional: example.edu mail, dialable 201-555-01xx numbers.
"""
import pathlib
import sys
import unittest
from datetime import timedelta

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import worker  # noqa: E402
from packages.spine.tests import test_first_channel_she_has as fc  # noqa: E402
from packages.spine.tests import test_sms_accept_is_dispatched as sa  # noqa: E402
from packages.spine.tests import test_withdrawn_fallback as wf  # noqa: E402

T1 = wf.T1
ONCALL, ONCALL_PHONE = "oncall-fictional", "+12015550199"


class NoPhonePagedAtTheSend(unittest.TestCase):
    _wf = wf.WithdrawnFallback.__dict__
    _fc = fc.FirstChannelSheHas.__dict__
    _sa = sa.SmsAcceptIsDispatched.__dict__
    setUpClass = _wf["setUpClass"]
    _number, _drafted = _wf["_number"], _wf["_drafted"]
    _sign_in, _approve = _wf["_sign_in"], _wf["_approve"]
    _db_now, _quiet_over = _wf["_db_now"], _wf["_quiet_over"]
    _tasks, _escalations = _wf["_tasks"], _wf["_escalations"]
    _quiet_away, _rows = _fc["_quiet_away"], _fc["_rows"]
    _pages_for = _sa["_pages_for"]

    # ── fixture ──────────────────────────────────────────────────────
    def _person(self, cur, ref, space, *, phone=True, email=True,
                high_need=False, sms_opted_out=False):
        """A resident of `space` (high-need: §5.5's declared dependency on
        it) with the contacts the roster has for her."""
        if high_need:
            cur.execute(
                "INSERT INTO spine.declared_dependencies (tenant_id, "
                "member_ref, target_ref, target_kind, relation, placed_at) "
                "VALUES (%s,%s,%s,'space','depends on it',%s)",
                (T1, ref, space, wf.NOW - timedelta(days=5)))
        else:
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

    def setUp(self):
        """The on-call: the page lane's contact and the roster's primary
        seat, set by a signed-in seat through the console's route."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.operators (tenant_id, handle, "
                        "display_name, password_hash) VALUES (%s,%s,"
                        "'On-Call Fictional',crypt('meridian-sandbox',"
                        "gen_salt('bf'))) ON CONFLICT DO NOTHING",
                        (T1, ONCALL))
            cur.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                        "contact_ref) VALUES (%s,%s) ON CONFLICT DO NOTHING",
                        (T1, ONCALL))
        self._sign_in()
        r = self.client.put("/api/console/oncall/roster",
                            json={"primary_ref": ONCALL,
                                  "primary_endpoint": ONCALL_PHONE})
        self.assertEqual(r.status_code, 200, r.text)

    def _beat(self, send_clock):
        """One whole beat at `send_clock`, in business hours. Returns how
        many pages the on-call's phone received on it."""
        phones = wf.Phones()
        out = worker.beat(self.conn, tenant_id=T1, adapter=phones,
                          email_adapter=wf.Mail(), now=wf.NOW,
                          send_clock=send_clock, window_at=sa._DAYTIME)
        for organ in ("dispatch", "last_inch", "page", "page_delivery"):
            self.assertNotIn(organ, out["errors"], out["errors"])
        return phones.sent.count(ONCALL_PHONE)

    def _people(self, urgency, people):
        refs = {k: f"np-{k}-{wf._letters()}" for k in people}
        notice, _ = self._drafted(urgency, {refs[k]: how
                                            for k, how in people.items()})
        self._approve(notice)
        return notice, refs

    def _seated(self, rows, high=()):
        """SEATED (`test_withdrawn_fallback._active_with_rows` with high-need
        people): an elevated notice signed for its people and set
        `notice_active` directly, carrying the rows given, `[(ref, channel,
        state, detail, accepted_minutes_ago)]`."""
        people = {ref: {"high_need": ref in high, "phone": False}
                  for ref, *_ in rows}
        notice, _ = self._drafted("elevated", people)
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
                     None if channel == "sms" else f"{ref}@example.edu",
                     state, detail))
        return notice

    # ── the witnesses ────────────────────────────────────────────────
    def test_P1_ELEVATED_high_need_with_NO_PHONE_is_paged_ONCE_at_the_send(
            self):
        """N1, N2, N8. An elevated notice; Hana is high-need with an email
        and no phone. On the send beat her email leaves (#905) and the
        on-call's phone receives exactly one page; her follow-up is listed
        with its owner under `endpoint_suppressed`. When her email's own
        window later closes, no second task and no second page."""
        notice, p = self._people("elevated", {
            "hana": {"phone": False, "high_need": True}})
        hana = p["hana"]
        s0 = self._db_now()
        self.assertEqual(self._beat(s0), 1,
                         "the on-call was not paged at the send")
        self.assertEqual(self._rows(notice)[(hana, "email")][0], "dispatched")
        self.assertEqual(self._tasks(notice),
                         {hana: [("endpoint_suppressed", True, True)]})
        self.assertEqual(self._pages_for(notice), [hana])
        unsigned, listed = self._escalations(notice)
        self.assertEqual(unsigned, 401)
        self.assertEqual(listed, {hana: ("endpoint_suppressed", True,
                                         wf.OWNER, "notice_active")})
        self.assertEqual(self._beat(s0 + timedelta(minutes=1)), 0,
                         "the on-call was paged a second time")
        self.assertEqual(self._tasks(notice),
                         {hana: [("endpoint_suppressed", True, True)]})
        self.assertEqual(self._pages_for(notice), [hana])

    def test_P1b_her_EMAIL_S_LAPSE_opens_no_second_task_and_no_second_page(
            self):
        """N2 (seated). Hana's email was taken 59 minutes ago, Hugo's 61;
        neither has a phone, both are high-need. Hana is followed up at once
        (`endpoint_suppressed`); Hugo's email has lapsed too, and the clock's
        word comes first (`unreached_timeout`). Over two beats each has one
        task and one page: the open task is one per person and a page is one
        per task, so her email's later lapse adds nothing."""
        hana, hugo = f"np-hana-{wf._letters()}", f"np-hugo-{wf._letters()}"
        notice = self._seated([
            (hana, "sms", "endpoint_suppressed", "no_endpoint", None),
            (hana, "email", "dispatched", None, 59),
            (hugo, "sms", "endpoint_suppressed", "no_endpoint", None),
            (hugo, "email", "dispatched", None, 61)], high={hana, hugo})
        s0 = self._db_now()
        self.assertEqual(self._beat(s0), 2)
        self.assertEqual(self._beat(s0 + timedelta(minutes=1)), 0)
        self.assertEqual(self._tasks(notice), {
            hana: [("endpoint_suppressed", True, True)],
            hugo: [("unreached_timeout", True, True)]})
        self.assertEqual(self._pages_for(notice), sorted([hana, hugo]))

    def test_P2_URGENT_the_same(self):
        """N1. An urgent notice (parallel): the same page at the send."""
        notice, p = self._people("urgent", {
            "hugo": {"phone": False, "high_need": True}})
        self.assertEqual(self._beat(self._db_now()), 1)
        self.assertEqual(self._tasks(notice),
                         {p["hugo"]: [("endpoint_suppressed", True, True)]})

    def test_P3_a_ROUTINE_notice_in_the_DAYTIME_pages_nobody_at_the_send(self):
        """N3. Not in his answer: a routine notice. Her email leaves at the
        send (#905) and is live: nobody is tasked or paged."""
        s0 = self._db_now()
        self._quiet_away(s0)
        notice, _ = self._people("routine", {
            "rue": {"phone": False, "high_need": True}})
        self.assertEqual(self._beat(s0), 0)
        self.assertEqual((self._tasks(notice), self._pages_for(notice)),
                         ({}, []))

    def test_P4_a_HELD_routine_notice_pages_nobody_while_it_is_held(self):
        """N4, the reviewer's A2. Inside a quiet window everything is held;
        nothing is live but held, and nobody is tasked or paged."""
        s0 = self._db_now()
        self._quiet_over(s0)
        notice, p = self._people("routine", {
            "nell": {"phone": False, "high_need": True}})
        self.assertEqual(self._beat(s0), 0)
        self.assertEqual(self._rows(notice)[(p["nell"], "email")][0],
                         "queued")
        self.assertEqual((self._tasks(notice), self._pages_for(notice)),
                         ({}, []))

    def test_P5_HIGH_NEED_with_BOTH_channels_is_paged_at_her_lapse_not_the_send(
            self):
        """N5, F1b's side. A high-need person with a phone: her text left,
        her email waits the window; nobody is tasked or paged at the send."""
        notice, _ = self._people("elevated", {"hal": {"high_need": True}})
        self.assertEqual(self._beat(self._db_now()), 0)
        self.assertEqual((self._tasks(notice), self._pages_for(notice)),
                         ({}, []))

    def test_P6_NOT_high_need_with_NO_PHONE_waits_for_her_email(self):
        """N6. Not in his answer: a person who is not high-need. Her email
        is live: not tasked at the send."""
        notice, _ = self._people("elevated", {"ora": {"phone": False}})
        self.assertEqual(self._beat(self._db_now()), 0)
        self.assertEqual(self._tasks(notice), {})

    def test_P7_a_TEXT_she_OPTED_OUT_of_is_not_his_answer(self):
        """N7. Not in his answer: a text she opted out of. High-need, her
        SMS withheld `opted_out` (Q-38 honours it on an elevated notice):
        her email is live; nobody is tasked or paged at the send."""
        notice, _ = self._people("elevated", {
            "opal": {"high_need": True, "sms_opted_out": True}})
        self.assertEqual(self._beat(self._db_now()), 0)
        self.assertEqual((self._tasks(notice), self._pages_for(notice)),
                         ({}, []))


if __name__ == "__main__":
    unittest.main()
