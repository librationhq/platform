"""#512 · SMS-1 — A PROVIDER'S ACCEPT IS `dispatched`; ONLY THE CARRIER'S
REPORT EARNS `gateway_accepted` (founder ruling 161: *"A provider's accept
becomes "dispatched"; only the carrier's delivery report earns
"gateway-accepted" and counts as reached."*).

§5.6a's evidence table (ARCHITECTURE.md:843) grounds SMS `gateway-accepted` in
the carrier's DLR `delivered`. Until SMS-1 the send path wrote that rung at the
provider's accept, the last-inch sweep counted it as reach, and the ratified
30-minute SMS window timed nothing: a texted person no carrier ever reached
was "reached" for ever and no human was asked to reach her.

Every act here is a public entry where the product has one: a signed-in seat
approves, resolves and walks through the console's routes; `worker.beat`
sends through the fake wire, sweeps and pages; the email events door is
`POST /webhooks/email/events`; the reads are the signed escalations list and
the case room. SMS-1 has NO SMS carrier-report door (that is #512's next
slice, with #561's authentication), so the carrier's report enters at the
store, `send.record_dlr(channel="sms")`, and every such witness says so. Shapes
the product never makes are seated directly and say so.

Fixtures are fictional: example.edu mail, dialable 201-555-01xx numbers. The
campus and its helpers are `test_withdrawn_fallback`'s, borrowed whole (the
journey 5 precedent), so the two units read one fixture.
"""
import pathlib
import sys
import unittest
from datetime import timedelta
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import worker  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
# A module, not its class: a TestCase imported here would be run here too.
from packages.spine.tests import test_withdrawn_fallback as wf  # noqa: E402

T1 = wf.T1


def _DAYTIME(moment):
    """The campus window seam (`window.assemble_window`'s shape): business
    hours, so the page lane's after-hours arms stay quiet and only its
    any-hour arm, the unreached high-need person, pages."""
    return "business_hours"


class Ambiguous(wf.Phones):
    """A wire that dies after the bytes left, and whose provider's message
    list holds every send it was handed (`reconcile_ambiguous`'s seam)."""

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        raise send_mod.SendAmbiguous("the transport died after the bytes left")

    def lookup(self, *, client_ref):
        return f"SM-wf-{client_ref[:8]}"


class SmsAcceptIsDispatched(unittest.TestCase):
    # BORROWED WHOLE from `test_withdrawn_fallback`, never re-typed and never
    # inherited (a subclass of its TestCase would run its tests here too).
    _wf = wf.WithdrawnFallback.__dict__
    setUpClass = _wf["setUpClass"]
    _number, _person, _drafted = _wf["_number"], _wf["_person"], _wf["_drafted"]
    _sign_in, _approve, _resolve = (_wf["_sign_in"], _wf["_approve"],
                                    _wf["_resolve"])
    _beat, _db_now, _rows = _wf["_beat"], _wf["_db_now"], _wf["_rows"]
    _tasks, _escalations = _wf["_tasks"], _wf["_escalations"]
    _active_with_rows = _wf["_active_with_rows"]
    _quiet_over, _notice_state = _wf["_quiet_over"], _wf["_notice_state"]
    _resolve = _wf["_resolve"]

    # ── helpers of this unit ─────────────────────────────────────────
    def _texted(self, people, *, urgency="urgent", minutes_ago=0,
                sweep=True, mail=False, wire=None, window_at=None):
        """Draft, approve at the console, and text `people` with the send
        clock `minutes_ago` back (the accept moment's age). `mail=False`
        gives the beat no email seam, so the notice plans SMS alone
        (`send.py`: email joins the plan only when its seam is wired):
        SMS-only people, with no email row at all. `sweep=True` is one whole
        beat; `sweep=False` runs only the beat's dispatch organ, so a
        carrier's report can land before the sweep, as it would land
        seconds after the send in real time."""
        notice, phone = self._drafted(urgency, people)
        self._approve(notice)
        wire = wire or wf.Phones()
        clock = self._db_now() - timedelta(minutes=minutes_ago)
        email = wf.Mail() if mail else None
        if sweep:
            out = worker.beat(self.conn, tenant_id=T1, adapter=wire,
                              email_adapter=email, now=wf.NOW,
                              send_clock=clock, window_at=window_at)
            for organ in ("dispatch", "last_inch"):
                self.assertNotIn(organ, out["errors"], out["errors"])
        else:
            out = worker._dispatch(self.conn, tenant_id=T1, adapter=wire,
                                   email_adapter=email, claimant="sms1",
                                   send_clock=clock)
        return notice, phone, wire, out

    def _card(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT card_id FROM spine.notices WHERE "
                        "tenant_id = %s AND notice_id = %s", (T1, notice))
            return str(cur.fetchone()[0])

    def _row(self, notice, ref, channel):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT state, coalesce(detail,''), receipt_ref, accepted_at "
                "FROM spine.delivery_projections WHERE tenant_id = %s AND "
                "notice_id = %s AND recipient_ref = %s AND channel = %s",
                (T1, notice, ref, channel))
            return cur.fetchone()

    def _carrier(self, notice, ref, status):
        """THE CARRIER'S REPORT, AT THE STORE — said plainly: SMS-1 has no
        SMS status door (#512's next slice, with #561)."""
        receipt = self._row(notice, ref, "sms")[2]
        send_mod.record_dlr(self.conn, tenant_id=T1, provider_ref=receipt,
                            status=status, channel="sms")

    def _delivery(self, notice, ref):
        with self.conn.cursor() as cur:
            cur.execute("SELECT delivery_id::text FROM "
                        "spine.delivery_projections WHERE tenant_id = %s AND "
                        "notice_id = %s AND recipient_ref = %s AND "
                        "channel = 'sms'", (T1, notice, ref))
            return cur.fetchone()[0]

    def _rungs(self, card):
        """The case room's per-channel rungs for this card's notice."""
        r = self.client.get(f"/api/console/cards/{card}/notices")
        self.assertEqual(r.status_code, 200, r.text)
        [n] = r.json()["notices"]
        return {(d["channel"], d["state"]): (d["count"], d["honesty"],
                                             d["claims_read"])
                for d in n["deliveries"]}

    def _seals(self, card, literal):
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "tenant_id = %s AND card_id = %s AND literal = %s",
                        (T1, card, literal))
            return [p for (p,) in cur.fetchall()]

    def _suppressions(self, endpoint):
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.channel_suppressions "
                        "WHERE tenant_id = %s AND endpoint = %s",
                        (T1, endpoint))
            return cur.fetchone()[0]

    def _pages_for(self, notice):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT r.member_ref FROM spine.pages p "
                "JOIN spine.restore_reach_tasks r ON r.tenant_id = p.tenant_id "
                "  AND r.task_id = p.subject_id "
                "WHERE p.tenant_id = %s AND p.subject_kind = "
                "'restore_reach_high_need' AND r.notice_id = %s",
                (T1, notice))
            return sorted(m for (m,) in cur.fetchall())

    # ── W1 · the provider's accept is dispatched, and the clock times it ──
    def test_w1_a_TEXT_NO_CARRIER_CONFIRMED_is_a_FOLLOW_UP_at_31_not_29(self):
        """Ruling 161 and ruling 4's 30-minute SMS window. Ann is texted 29
        minutes ago, Ben 31: both rows are `dispatched` (the provider took
        it), each with its accept moment; Ben's window has closed, so the
        same beat opens his follow-up, `unreached_timeout`, on the signed
        list with the notice's owner. The case room reads `sms ·
        dispatched`, presumed, never read."""
        ann, ben = f"wf-ann-{wf._letters()}", f"wf-ben-{wf._letters()}"
        early, _, _, _ = self._texted({ann: {"email": False}}, minutes_ago=29)
        late, _, _, _ = self._texted({ben: {"email": False}}, minutes_ago=31)
        for notice, who, minutes in ((early, ann, 29), (late, ben, 31)):
            state, _, receipt, accepted = self._row(notice, who, "sms")
            self.assertEqual(state, "dispatched",
                             "a provider's accept was recorded as reach")
            self.assertTrue(receipt)
            age = (self._db_now() - accepted).total_seconds() / 60
            self.assertAlmostEqual(age, minutes, delta=1)
        self.assertEqual(self._tasks(early), {},
                         "29 minutes is inside the ratified SMS window")
        self.assertEqual(self._tasks(late),
                         {ben: [("unreached_timeout", False, True)]},
                         "the SMS window closed on a text no carrier "
                         "confirmed, and nobody was asked to reach him")
        _, listed = self._escalations(late)
        self.assertEqual(listed, {ben: ("unreached_timeout", False,
                                        wf.OWNER, "notice_active")})
        self.assertEqual(self._rungs(self._card(late)),
                         {("sms", "dispatched"): (1, "presumed", False)})

    # ── W2 · the high-need person at her first lapse, paged ──────────────
    def test_w2_HIGH_NEED_is_tasked_and_PAGED_at_her_first_lapse(self):
        """R5: high-need at the earliest lapse, ordinary at the last. An
        elevated notice cascades (email fifteen minutes behind). At minute
        31 Hal's (high-need) SMS window has closed: tasked and paged at any
        hour (`paging.py` arm 3); Ada's email was accepted sixteen minutes
        ago and is still inside its 60: not yet."""
        hal, ada = f"wf-hal-{wf._letters()}", f"wf-ada-{wf._letters()}"
        self._oncall()
        s0 = self._db_now() - timedelta(minutes=31)
        notice, _ = self._drafted("elevated", {hal: {"high_need": True},
                                               ada: {}})
        self._approve(notice)
        self._beat(wf.Phones(), send_clock=s0, window_at=_DAYTIME)
        self._beat(wf.Phones(), send_clock=s0 + timedelta(minutes=15),
                   window_at=_DAYTIME)
        self.assertEqual(self._row(notice, ada, "email")[0], "dispatched")
        self.assertEqual(self._tasks(notice),
                         {hal: [("unreached_timeout", True, True)]})
        self.assertEqual(self._pages_for(notice), [hal])

    def _oncall(self):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                        "contact_ref) VALUES (%s,%s) ON CONFLICT DO NOTHING",
                        (T1, "oncall-fictional"))

    # ── W3 · only the carrier's report earns the ceiling ─────────────────
    def test_w3_the_CARRIER_S_DELIVERED_earns_gateway_accepted_ONLY(self):
        """At the store (no SMS door in SMS-1). Cal is texted 31 minutes ago
        and the carrier reports "delivered" before the sweep: `dispatched →
        gateway_accepted`, detail `dlr:delivered`, the accept moment
        unchanged; no follow-up; the case room reads `gateway_accepted`. A
        repeated "delivered" writes nothing and seals nothing."""
        cal = f"wf-cal-{wf._letters()}"
        notice, _, _, out = self._texted({cal: {"email": False}},
                                         minutes_ago=31, sweep=False)
        self.assertEqual(out["dispatched"][0]["accepted"], 1, out)
        accepted = self._row(notice, cal, "sms")[3]
        self._carrier(notice, cal, "delivered")
        state, detail, _, still = self._row(notice, cal, "sms")
        self.assertEqual((state, detail, still),
                         ("gateway_accepted", "dlr:delivered", accepted))
        card = self._card(notice)
        moves = len(self._seals(card, "delivery.state_changed"))
        self._carrier(notice, cal, "delivered")
        self.assertEqual(len(self._seals(card, "delivery.state_changed")),
                         moves, "a repeated report grew the chain")
        self._beat()
        self.assertEqual(self._tasks(notice), {})
        self.assertEqual(self._rungs(card),
                         {("sms", "gateway_accepted"): (1, "presumed", False)})

    # ── W4 · the email door cannot touch an SMS row ──────────────────────
    def test_w4_the_EMAIL_DOOR_given_an_SMS_receipt_moves_NOTHING(self):
        """`POST /webhooks/email/events` with an SMS row's receipt: Delivery,
        Bounce and Complaint each answer 200 (the anti-oracle), and the SMS
        row, its card's seals and the suppression store are unchanged. Until
        SMS-1 the receipt was found by its reference alone, and the email
        door moved the SMS row (and, after SMS-1's writer, would have lifted
        a texted person to `gateway_accepted`)."""
        dee = f"wf-dee-{wf._letters()}"
        notice, phone, _, _ = self._texted({dee: {"email": False}},
                                           minutes_ago=5)
        card = self._card(notice)
        before = (self._row(notice, dee, "sms"),
                  len(self._seals(card, "delivery.state_changed")),
                  self._suppressions(phone[dee]))
        receipt = before[0][2]
        for event in ("Delivery", "Bounce", "Complaint"):
            r = self.client.post("/webhooks/email/events", json={
                "provider_ref": receipt, "event": event})
            self.assertEqual((r.status_code, r.json()),
                             (200, {"disposition": "accepted"}), event)
        self.assertEqual((self._row(notice, dee, "sms"),
                          len(self._seals(card, "delivery.state_changed")),
                          self._suppressions(phone[dee])), before)

    # ── W5 · two providers, one reference ────────────────────────────────
    def test_w5_ONE_REFERENCE_on_her_SMS_and_her_EMAIL_moves_only_its_door_s(
            self):
        """Seated (no fake issues colliding ids): her SMS row and her email
        row carry the same receipt. The email door's Bounce fails her email
        row only. Until SMS-1 both rows matched and the bounce was refused
        on every retry ("2 deliveries carry ref")."""
        eli = f"wf-eli-{wf._letters()}"
        notice = self._active_with_rows([
            (eli, "sms", "dispatched", None, 5),
            (eli, "email", "dispatched", None, 5)])
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.delivery_projections SET receipt_ref = "
                        "'SHARED-wf-ref' WHERE tenant_id = %s AND "
                        "notice_id = %s", (T1, notice))
        r = self.client.post("/webhooks/email/events", json={
            "provider_ref": "SHARED-wf-ref", "event": "Bounce"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual((self._row(notice, eli, "email")[0],
                          self._row(notice, eli, "sms")[0]),
                         ("failed", "dispatched"))

    # ── W6 · the reconcile lands on the provider's rung ──────────────────
    def test_w6_an_AMBIGUOUS_send_the_provider_holds_RECONCILES_to_dispatched(
            self):
        """The wire dies after the bytes left; the beat's reconcile asks the
        provider's message list, which holds the send: the row is reconciled
        to `dispatched` carrying the receipt (0144's channel-checked edge),
        never to the carrier's rung; the carrier's report then lands on it."""
        fay = f"wf-fay-{wf._letters()}"
        # one beat: the drive leaves her row ambiguous and the same dispatch
        # organ's reconcile asks the provider's list (`worker._dispatch`)
        notice, _, wire, _ = self._texted({fay: {"email": False}},
                                          wire=Ambiguous())
        state, detail, receipt, accepted = self._row(notice, fay, "sms")
        self.assertEqual((state, receipt), ("dispatched", wire.lookup(
            client_ref=self._delivery(notice, fay))))
        self.assertIsNotNone(accepted)
        self._carrier(notice, fay, "delivered")
        self.assertEqual(self._row(notice, fay, "sms")[0], "gateway_accepted")

    # ── W7 · the sibling cancel, on the carrier's word only ──────────────
    def test_w7_the_CARRIER_S_DELIVERED_cancels_her_held_EMAIL(self):
        """An elevated notice cascades; the carrier reports her SMS
        delivered (at the store): her held email is cancelled, sealed
        `why: sibling_delivered`."""
        gus = f"wf-gus-{wf._letters()}"
        notice, _, _, _ = self._texted({gus: {}}, urgency="elevated",
                                       mail=True)
        self.assertEqual(self._row(notice, gus, "email")[0], "queued")
        self._carrier(notice, gus, "delivered")
        state, detail, _, _ = self._row(notice, gus, "email")
        self.assertEqual(state, "endpoint_suppressed")
        self.assertIn("delivered first", detail)
        self.assertEqual([p["why"] for p in self._seals(
            self._card(notice), "delivery.endpoint_suppressed")
            if p["member_ref"] == gus], ["sibling_delivered"])

    def test_w7b_an_EMAIL_S_MX_250_never_cancels_a_held_SMS(self):
        """SEATED, and said plainly: the product never makes a queued SMS
        behind a sent email (`cascade.py`: `CASCADE_ORDER = ("sms",
        "email")`). Her email is at `dispatched` with a receipt, her SMS
        held; the email door's Delivery (the recipient's MX answered 250)
        moves her email to `gateway_accepted` and leaves her SMS queued: an
        MX is not her device, and cancelling on it trades a duplicate for a
        possible drop."""
        hob = f"wf-hob-{wf._letters()}"
        notice = self._active_with_rows([
            (hob, "email", "dispatched", None, 5),
            (hob, "sms", "queued", None, None)])
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.delivery_projections SET receipt_ref = "
                        "'EM-wf-hob' WHERE tenant_id = %s AND notice_id = %s "
                        "AND channel = 'email'", (T1, notice))
        r = self.client.post("/webhooks/email/events", json={
            "provider_ref": "EM-wf-hob", "event": "Delivery"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual((self._row(notice, hob, "email")[0],
                          self._row(notice, hob, "sms")[0]),
                         ("gateway_accepted", "queued"))

    # ── W8 · a carrier's "failed" after its "delivered" is recorded ──────
    def test_w8_FAILED_after_DELIVERED_is_RECORDED_and_she_is_FOLLOWED_UP(
            self):
        """The carrier said delivered, then failed (at the store). The
        record keeps the later fact and a human is asked to reach her, in
        each of three shapes: SMS only; SMS and email in parallel, the
        email's window closed; and the cascade, whose held email the
        "delivered" cancelled (a sibling cancelled "delivered first" is a
        CLOSED leg for a person not reached: it will never be sent)."""
        ida, jon, kit = (f"wf-ida-{wf._letters()}", f"wf-jon-{wf._letters()}",
                         f"wf-kit-{wf._letters()}")
        solo, _, _, _ = self._texted({ida: {"email": False}}, minutes_ago=5,
                                     sweep=False)
        pair, _, _, _ = self._texted({jon: {}}, minutes_ago=61, sweep=False,
                                     mail=True)
        cascade, _, _, _ = self._texted({kit: {}}, urgency="elevated",
                                        minutes_ago=5, sweep=False, mail=True)
        for notice, who in ((solo, ida), (pair, jon), (cascade, kit)):
            self._carrier(notice, who, "delivered")
            self.assertEqual(self._row(notice, who, "sms")[0],
                             "gateway_accepted")
            self._carrier(notice, who, "failed")
            self.assertEqual(self._row(notice, who, "sms")[0], "failed",
                             "the carrier's later failure was not recorded")
        self.assertEqual(self._row(cascade, kit, "email")[0],
                         "endpoint_suppressed")
        self._beat()
        for notice, who in ((solo, ida), (pair, jon), (cascade, kit)):
            self.assertEqual(self._tasks(notice),
                             {who: [("channel_failed", False, True)]}, who)

    def test_w8b_DELIVERED_after_FAILED_is_REFUSED_and_her_task_stands(self):
        """The other order is a late contradiction to a dead channel and is
        refused loudly; the row stays `failed` and her follow-up stands."""
        lia = f"wf-lia-{wf._letters()}"
        notice, _, _, _ = self._texted({lia: {"email": False}}, minutes_ago=5)
        self._carrier(notice, lia, "failed")
        self._beat()
        with self.assertRaisesRegex(ValueError, "no lawful move"):
            self._carrier(notice, lia, "delivered")
        self.assertEqual(self._row(notice, lia, "sms")[0], "failed")
        self.assertEqual(self._tasks(notice),
                         {lia: [("channel_failed", False, True)]})

    # ── the old writer against the new schema ───────────────────────────
    def test_w13_an_ACCEPT_that_claims_the_CEILING_is_refused_by_the_SCHEMA(
            self):
        """0144 removes `sending → gateway_accepted`: no writer earns the
        ceiling at an accept, on either channel. A reverted or second writer
        (the old `_ACCEPT_STATE`, patched here) is refused by the schema;
        the row is swept ambiguous, resent once, refused again, and ends as
        a named human's `outcome_unknown` task: a duplicate and a human,
        never a false reach."""
        max_ = f"wf-max-{wf._letters()}"
        notice, _ = self._drafted("urgent", {max_: {"email": False}})
        self._approve(notice)
        wire = wf.Phones()
        s0 = self._db_now() - timedelta(minutes=20)
        unknown = timedelta(seconds=send_mod.SEND_UNKNOWN_SECONDS + 1)
        with mock.patch.dict(send_mod._ACCEPT_STATE, {"sms": "gateway_accepted"}):
            for step in (timedelta(0), unknown,
                         send_mod.RECONCILIATION_WINDOW + unknown,
                         send_mod.RECONCILIATION_WINDOW + 2 * unknown):
                worker.beat(self.conn, tenant_id=T1, adapter=wire,
                            email_adapter=None, now=wf.NOW,
                            send_clock=s0 + step)
        self.assertEqual(len(wire.sent), 2, "the resend is the duplicate "
                         "canon tolerates; more is a loop")
        self.assertNotIn("gateway_accepted", [
            p["to"] for p in self._seals(self._card(notice),
                                         "delivery.state_changed")],
            "a provider's accept reached the carrier's rung")
        self.assertEqual(self._row(notice, max_, "sms")[0],
                         "outcome_ambiguous")
        self._beat()
        self.assertEqual(self._tasks(notice),
                         {max_: [("outcome_unknown", False, True)]})

    # ── the storm, as a count ────────────────────────────────────────────
    def test_w14_N_texted_and_no_carrier_report_open_EXACTLY_N_follow_ups(
            self):
        """A notice of N texted people (SMS only), no carrier report, the
        send clock 31 minutes back: the same beat opens exactly N follow-ups
        and pages exactly the high-need ones, one page each (#525's storm
        hold is not built; until it lands this is one page per high-need
        person with one generic body). A COUNT, never a time."""
        n, high = 24, 6
        people = {f"wf-vol-{wf._letters()}": {"email": False,
                                              "high_need": i < high}
                  for i in range(n)}
        self._oncall()
        notice, _, _, _ = self._texted(people, minutes_ago=31,
                                       window_at=_DAYTIME)
        tasks = self._tasks(notice)
        self.assertEqual(len(tasks), n)
        self.assertEqual(sorted(m for m, [t] in tasks.items() if t[1]),
                         sorted(m for m, h in people.items() if h["high_need"]))
        self.assertEqual(self._pages_for(notice),
                         sorted(m for m, h in people.items() if h["high_need"]))

    # ── the cancelled sibling is read by its own mark, never free text ────
    def test_w15_a_TYPED_REASON_that_says_delivered_first_tasks_NOBODY(self):
        """#871's review: the cancelled sibling counts as a closed leg, and
        a notice's end writes a seat's TYPED reason onto every held row it
        withdraws. A reason that says "sms delivered first" (the reviewer's
        own probe string, and one ending in the cancel's whole mark) must
        not make a withdrawn, never-attempted leg read as closed. A routine
        notice under a quiet window holds every leg; seats resolve it with
        those reasons; nobody is tasked."""
        self._quiet_over(self._db_now())
        for reason in ("sms delivered first, 100% _done_",
                       "the outage ended — cancelled: sms delivered first"):
            nan = f"wf-nan-{wf._letters()}"
            notice, _ = self._drafted("routine", {nan: {}})
            self._approve(notice)
            wire = wf.Phones()
            self._beat(wire)
            self.assertEqual(wire.sent, [], "the quiet window did not hold")
            self._sign_in()
            r = self.client.post(f"/api/console/notices/{notice}/resolve",
                                 json={"reason": reason})
            self.assertEqual(r.status_code, 200, r.text)
            self._beat()
            self.assertEqual(
                {(c, self._row(notice, nan, c)[0]) for c in ("sms", "email")},
                {("sms", "endpoint_suppressed"),
                 ("email", "endpoint_suppressed")}, reason)
            self.assertEqual(self._tasks(notice), {},
                             f"a typed reason ({reason!r}) read as the "
                             "sibling cancel's mark tasked a person for "
                             "whom nothing was ever attempted")

    # ── round one's F1: a live text is not a suppression's moment ─────────
    # The rule (#512 round one): on a notice that is not a confession, a
    # person is never tasked while any channel of hers is still live; a
    # surviving suppression (`no_endpoint`, `opted_out`) will never send, so
    # it never holds her last channel open, and it tasks her at once only
    # when nothing else of hers is live. A confession keeps its immediate
    # task (ruling R1). The reviewer's F1a-F1d hold the accept's moment;
    # these hold the rule's other edges.
    def _delivery_of(self, notice, ref, channel):
        with self.conn.cursor() as cur:
            cur.execute("SELECT delivery_id::text FROM "
                        "spine.delivery_projections WHERE tenant_id = %s AND "
                        "notice_id = %s AND recipient_ref = %s AND channel = %s",
                        (T1, notice, ref, channel))
            return cur.fetchone()[0]

    def test_w16_ONLY_a_suppression_tasks_her_AT_ONCE(self):
        """G2, G3 (seated: a person with no phone and no email, and one who
        opted out of both): nothing of hers is live, so the surviving
        suppression tasks her on the first beat, `endpoint_suppressed`, as
        before SMS-1."""
        una, duo = f"wf-una-{wf._letters()}", f"wf-duo-{wf._letters()}"
        notice = self._active_with_rows([
            (una, "sms", "endpoint_suppressed", "no_endpoint", None),
            (una, "email", "endpoint_suppressed", "no_endpoint", None),
            (duo, "sms", "endpoint_suppressed", "opted_out", None),
            (duo, "email", "endpoint_suppressed", "opted_out", None)])
        self._beat()
        self.assertEqual(self._tasks(notice), {
            una: [("endpoint_suppressed", False, True)],
            duo: [("endpoint_suppressed", False, True)]},
            "a person with no live channel at all waited for nothing")

    def test_w17_her_TEXT_S_WINDOW_closes_and_the_CLOCK_tasks_her(self):
        """G4. Through the product: a two-seam beat texts Ola, who has no
        email on file, with the send clock 31 minutes back. Her text's
        window has closed with no carrier report; her email will never send.
        She is tasked by the clock road, `unreached_timeout`."""
        ola = f"wf-ola-{wf._letters()}"
        notice, _, _, _ = self._texted({ola: {"email": False}}, mail=True,
                                       minutes_ago=31)
        self.assertEqual(self._row(notice, ola, "email")[:2],
                         ("endpoint_suppressed", "no_endpoint"))
        self.assertEqual(self._tasks(notice),
                         {ola: [("unreached_timeout", False, True)]})

    def test_w18_HIGH_NEED_with_no_email_is_PAGED_at_her_first_lapse(self):
        """G5, the other side of F1b: a high-need person with no email on
        file, her text sent 31 minutes ago: tasked and paged once at her
        first lapse."""
        hob = f"wf-hob-{wf._letters()}"
        self._oncall()
        notice, _, _, _ = self._texted(
            {hob: {"email": False, "high_need": True}}, mail=True,
            minutes_ago=31, window_at=_DAYTIME)
        self.assertEqual(self._tasks(notice),
                         {hob: [("unreached_timeout", True, True)]})
        self.assertEqual(self._pages_for(notice), [hob])

    def _stop_her_email(self, notice, ref):
        """Her own STOP through the public email stop link (the token names
        her held email row; `send.email_stop_token`)."""
        token = send_mod.email_stop_token(T1, self._delivery_of(
            notice, ref, "email"))
        r = self.client.post(f"/stop-email/{token}")
        self.assertEqual(r.status_code, 200, r.text)

    def test_w19_a_STOP_inside_her_window_waits_for_the_window(self):
        """G6. An elevated notice cascades; Pia's text leaves, her email is
        held; she stops email at the public link, and the release withholds
        it `opted_out`. At minute 5 her text is live: not tasked. Quin, the
        same shape at minute 31: tasked `unreached_timeout`."""
        for who, minutes, want in (("pia", 5, {}), ("quin", 31, None)):
            ref = f"wf-{who}-{wf._letters()}"
            s0 = self._db_now() - timedelta(minutes=minutes)
            notice, _ = self._drafted("elevated", {ref: {}})
            self._approve(notice)
            self._beat(wf.Phones(), send_clock=s0)
            self.assertEqual(self._row(notice, ref, "email")[0], "queued")
            self._stop_her_email(notice, ref)
            self._beat(wf.Phones(), send_clock=s0 + timedelta(minutes=15))
            self.assertEqual(self._row(notice, ref, "email")[:2],
                             ("endpoint_suppressed", "opted_out"))
            self._beat()
            self.assertEqual(self._tasks(notice), want if want is not None
                             else {ref: [("unreached_timeout", False, True)]},
                             f"{who} at minute {minutes}")

    def test_w20_a_text_REFUSED_at_the_wire_beside_no_email_is_channel_failed(
            self):
        """G7. Ray's text is refused at the wire and he has no email on
        file: nothing of his is live and his one attempted channel is dead,
        so he is tasked on the same beat under the dead channel's word,
        `channel_failed` (before this cure, `endpoint_suppressed`)."""
        ray = f"wf-ray-{wf._letters()}"
        notice, phone = self._drafted("urgent", {ray: {"email": False}})
        self._approve(notice)
        self._beat(wf.Phones(refuse={phone[ray]}))
        self.assertEqual(self._tasks(notice),
                         {ray: [("channel_failed", False, True)]})

    def test_w21_the_MIRROR_an_EMAIL_live_beside_a_suppressed_SMS(self):
        """G8. The rows the mint writes for a person with no phone on a
        two-seam beat (an SMS row `no_endpoint`, an email sent), inserted
        here directly. Sal's email was taken by the ESP 59 minutes ago:
        live, not tasked. Tod, the same at 61 minutes: tasked
        `unreached_timeout` by the email's own clock. (An email's accept was
        `dispatched` before SMS-1, so F1's road reached this person before
        SMS-1 too; the same rule cures it.)"""
        sal, tod = f"wf-sal-{wf._letters()}", f"wf-tod-{wf._letters()}"
        notice = self._active_with_rows([
            (sal, "sms", "endpoint_suppressed", "no_endpoint", None),
            (sal, "email", "dispatched", None, 59),
            (tod, "sms", "endpoint_suppressed", "no_endpoint", None),
            (tod, "email", "dispatched", None, 61)])
        self._beat()
        self.assertEqual(self._tasks(notice),
                         {tod: [("unreached_timeout", False, True)]})

    def test_w22_a_notice_ENDED_inside_her_window_waits_for_the_window(self):
        """G9. Uma, no email on file, texted 5 minutes ago; a seat resolves
        the notice: her text is still live, not tasked. Vic, the same at 31
        minutes: tasked `unreached_timeout`."""
        for who, minutes, want in (("uma", 5, {}), ("vic", 31, None)):
            ref = f"wf-{who}-{wf._letters()}"
            notice, _, _, _ = self._texted({ref: {"email": False}},
                                           mail=True, minutes_ago=minutes,
                                           sweep=False)
            self._resolve(notice)
            self._beat()
            self.assertEqual(self._tasks(notice), want if want is not None
                             else {ref: [("unreached_timeout", False, True)]},
                             f"{who} at minute {minutes}")

    def test_w23_a_withheld_leg_that_ENDS_the_obligation_is_not_the_END_s(
            self):
        """#868's M6 property after this cure (seated; the writer marks every
        channel of a withdrawn person, so this pair is not minted). On an
        ended notice, Gwen's SMS failed and her email was withheld
        `declaration_revoked`. That leg is not the end's withdrawal: read as
        one, it would close her last channel and task her `channel_failed`;
        read as what it is, it ends her obligation and she is not tasked."""
        gwen = f"wf-gwen-{wf._letters()}"
        notice = self._active_with_rows([
            (gwen, "sms", "failed", "the carrier refused this number", None),
            (gwen, "email", "endpoint_suppressed", "declaration_revoked",
             None)])
        self._resolve(notice)
        self._beat()
        self.assertEqual(self._tasks(notice), {})


if __name__ == "__main__":
    unittest.main()
