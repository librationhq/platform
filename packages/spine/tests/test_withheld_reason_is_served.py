"""Issue 515, slice 1 — THE NOTICE READ SERVES WHY EACH MESSAGE WAS WITHHELD.

Every withheld message carries its reason on its row (`delivery_projections.
detail`) and in its `delivery.endpoint_suppressed` seal (`why`). The signed-in
notice read grouped those rows by channel and state alone, so a person with no
phone and a person who texted STOP came back as one count with no reason, and
the case room told the human who must act that both chose not to be reached.

Every act is a public entry: a signed-in seat approves and resolves through
the console's routes; `worker.beat` sends through the fake wire with a
passed-in send clock; her STOP arrives at `POST /webhooks/sms/inbound`; the
email stop link is `POST /stop-email/{token}`; the read is the signed-in
`GET /api/console/cards/{card_id}/notices`. Main has no carrier route, so the
carrier's report enters through the production receipt writer,
`send.record_dlr`. The campus and its helpers are `test_withdrawn_fallback`'s,
borrowed whole. Fixtures are fictional: example.edu mail, dialable
201-555-01xx numbers.
"""
import pathlib
import sys
import unittest
from datetime import timedelta

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.notify import restore_reach  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
# A module, not its class: a TestCase imported here would be run here too.
from packages.spine.tests import test_withdrawn_fallback as wf  # noqa: E402

T1 = wf.T1
SECOND = ("fictional-reason-seat", "meridian-sandbox")


def _withheld_why(detail):
    """The parser, imported when asked: on a base without it, the read's own
    assertions fail first, for their own reason."""
    from packages.spine.notify.withheld import withheld_why
    return withheld_why(detail)


class WithheldReasonIsServed(unittest.TestCase):
    # BORROWED WHOLE from `test_withdrawn_fallback`, never inherited.
    _wf = wf.WithdrawnFallback.__dict__
    setUpClass = _wf["setUpClass"]
    _number, _drafted, _sign_in = _wf["_number"], _wf["_drafted"], _wf["_sign_in"]
    _approve, _beat, _db_now = _wf["_approve"], _wf["_beat"], _wf["_db_now"]
    _rows, _quiet_over = _wf["_rows"], _wf["_quiet_over"]
    _active_with_rows, _notice_state = (_wf["_active_with_rows"],
                                        _wf["_notice_state"])

    def _person(self, cur, ref, space, *, phone=True, **how):
        """`test_withdrawn_fallback`'s resident, or one with no phone on file
        (a residence and an email only), whom the mint withholds
        `no_endpoint` on SMS."""
        if phone:
            return self._wf["_person"](self, cur, ref, space, **how)
        cur.execute(
            "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
            "relation, valid_from, source, as_of, mirrored_at) VALUES "
            "(%s,%s,%s,'residence',%s,'sis.housing',%s,%s)",
            (T1, ref, space, wf.NOW - timedelta(days=30),
             wf.NOW - timedelta(hours=1), wf.NOW))
        cur.execute(
            "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, "
            "endpoint, source, as_of, mirrored_at) VALUES "
            "(%s,%s,'email',%s,'sis.contacts',%s,%s)",
            (T1, ref, f"{ref}@example.edu", wf.NOW - timedelta(hours=1), wf.NOW))
        return None

    # ── the reads ─────────────────────────────────────────────────────
    def _card(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT card_id FROM spine.notices WHERE "
                        "tenant_id = %s AND notice_id = %s", (T1, notice))
            return str(cur.fetchone()[0])

    def _get(self, notice, seat=None):
        """The signed-in read: `(the notice's deliveries, the whole body)`."""
        self.client.cookies.clear()
        if seat is None:
            self._sign_in()
        else:
            r = self.client.post("/api/console/session/login",
                                 json={"handle": seat[0], "password": seat[1]})
            self.assertEqual(r.status_code, 200, r.text)
        r = self.client.get(f"/api/console/cards/{self._card(notice)}/notices")
        self.assertEqual(r.status_code, 200, r.text)
        [n] = [n for n in r.json()["notices"] if n["notice_id"] == notice]
        return n["deliveries"], r.text

    def _withheld(self, deliveries):
        """`{(channel, why): count}` over the withheld rungs, by content."""
        out = {}
        for d in deliveries:
            if d["state"] == "endpoint_suppressed":
                key = (d["channel"], d.get("why"))
                self.assertNotIn(key, out, f"two rungs for {key}: {deliveries}")
                out[key] = d["count"]
        return out

    def _holds(self, notice, deliveries, *, seals=True):
        """The properties every test holds of its notice. Statement 4: per
        (channel, state) the counts sum to the rows. Statement 6: a withheld
        rung is `did_not_go`, claims no read and carries no refusal. Every
        rung but a withheld one has `why: null`. Statement 5 (`seals`): the
        read's (channel, why) counts are the counts of this notice's
        `delivery.endpoint_suppressed` seals in `event_staging` (folded seals
        stay there, so `events` is not added). T6's drift witness: on every
        detail this notice's writers produced, the parser and
        `restore_reach._obligation_survives` agree."""
        summed = {}
        for d in deliveries:
            k = (d["channel"], d["state"])
            summed[k] = summed.get(k, 0) + d["count"]
            if d["state"] == "endpoint_suppressed":
                self.assertEqual((d["honesty"], d["claims_read"], d["refused"]),
                                 ("did_not_go", False, None), d)
            else:
                self.assertIsNone(d.get("why"), d)
        with self.conn.cursor() as cur:
            cur.execute("SELECT channel, state, count(*) FROM "
                        "spine.delivery_projections WHERE tenant_id = %s AND "
                        "notice_id = %s GROUP BY 1, 2", (T1, notice))
            self.assertEqual(summed, {(c, s): n for c, s, n in cur.fetchall()})
            if seals:
                cur.execute(
                    "SELECT payload->>'channel', payload->>'why', count(*) "
                    "FROM spine.event_staging WHERE tenant_id = %s AND literal "
                    "= 'delivery.endpoint_suppressed' AND payload->>'notice_id'"
                    " = %s GROUP BY 1, 2", (T1, notice))
                self.assertEqual(self._withheld(deliveries),
                                 {(c, w): n for c, w, n in cur.fetchall()},
                                 "the read's reasons are not the sealed ones")
            cur.execute("SELECT detail FROM spine.delivery_projections WHERE "
                        "tenant_id = %s AND notice_id = %s AND state = "
                        "'endpoint_suppressed'", (T1, notice))
            details = [d for (d,) in cur.fetchall()]
        for detail in details:
            self._agree(detail)

    def _agree(self, detail):
        """The two readers of `detail`, set against each other on one row."""
        why = _withheld_why(detail)
        if why == "unclassified":
            with self.assertRaises((ValueError, TypeError), msg=detail):
                restore_reach._obligation_survives([detail], "wr-drift")
            return
        self.assertEqual(restore_reach._obligation_survives([detail], "wr-drift"),
                         why in ("no_endpoint", "opted_out"), (detail, why))

    def _ref(self, who):
        return f"wr-{who}-{wf._letters()}"

    # ── T1 · two reasons on one channel are two aggregates ─────────────
    def test_t1_NO_PHONE_and_STOP_are_TWO_aggregates_on_every_read(self):
        """The 26 November trace, in small. A routine notice under a quiet
        window is minted held. Ann has a phone; Bo has none on file (the mint
        withholds `no_endpoint`); Cy texts STOP at the SMS webhook after the
        mint and before the release, and the drive withholds her held text
        `opted_out`. The read says `no_endpoint` 1 and `opted_out` 1, never
        one count of 2. Read twice and once more by a second seat, the lists
        are equal element by element, and the body names none of them."""
        ann, bo, cy = self._ref("ann"), self._ref("bo"), self._ref("cy")
        s0 = self._db_now()
        self._quiet_over(s0)
        notice, phone = self._drafted("routine", {
            ann: {}, bo: {"phone": False}, cy: {}})
        self._approve(notice)
        wire = wf.Phones()
        self._beat(wire, send_clock=s0)
        self.assertEqual((wire.sent, self._rows(notice)[(cy, "sms")][0]),
                         ([], "queued"), "the quiet window did not hold")
        stop = self.client.post("/webhooks/sms/inbound",
                                json={"from_number": phone[cy], "body": "STOP"})
        self.assertEqual((stop.status_code, stop.json()["disposition"]),
                         (200, "consent"), stop.text)
        # the release, after `_quiet_over`'s window (sixty minutes on)
        self._beat(wire, send_clock=s0 + timedelta(minutes=90))
        self.assertEqual(wire.sent, [phone[ann]])
        rows = self._rows(notice)
        self.assertEqual((rows[(bo, "sms")], rows[(cy, "sms")]),
                         (("endpoint_suppressed", "no_endpoint"),
                          ("endpoint_suppressed", "opted_out")))

        first, body = self._get(notice)
        self.assertEqual(
            {k: v for k, v in self._withheld(first).items() if k[0] == "sms"},
            {("sms", "no_endpoint"): 1, ("sms", "opted_out"): 1},
            "a person with no phone and a person who texted STOP were served "
            "as one count with no reason")
        self._holds(notice, first)
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash, active) SELECT %s, %s, 'Fictional Reason Seat',"
                " password_hash, true FROM spine.operators WHERE tenant_id = %s"
                " AND handle = %s ON CONFLICT DO NOTHING",
                (T1, SECOND[0], T1, wf.SEAT))
        second, body2 = self._get(notice)
        third, body3 = self._get(notice, seat=SECOND)
        self.assertEqual(second, first, "two reads of one record differ")
        self.assertEqual(third, first, "a second seat reads another list")
        people = [ann, bo, cy, *(f"{p}@example.edu" for p in (ann, bo, cy)),
                  *(p for p in phone.values() if p),
                  *(p[1:] for p in phone.values() if p)]
        for text in (body, body2, body3):
            for leak in people:
                self.assertNotIn(leak, text, "the read names a person")

    # ── T2 · a sibling cancel and an email STOP on one channel ───────────
    def test_t2_a_SIBLING_cancel_and_an_EMAIL_STOP_are_TWO_aggregates(self):
        """One elevated notice cascades: SMS now, email held fifteen minutes.
        Dee's carrier reports her SMS delivered (at the store: main has no
        carrier route), and her held email is cancelled. Eli uses his email
        stop link, cookie-free, and the release withholds his email
        `opted_out`. The read says `sibling_delivered` 1 and `opted_out` 1."""
        dee, eli = self._ref("dee"), self._ref("eli")
        s0 = self._db_now() - timedelta(minutes=16)
        notice, _ = self._drafted("elevated", {dee: {}, eli: {}})
        self._approve(notice)
        self._beat(wf.Phones(), send_clock=s0)
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_ref, channel, receipt_ref, "
                        "delivery_id::text FROM spine.delivery_projections "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (T1, notice))
            ids = {(m, c): (r, i) for m, c, r, i in cur.fetchall()}
        send_mod.record_dlr(self.conn, tenant_id=T1,
                            provider_ref=ids[(dee, "sms")][0],
                            status="delivered", channel="sms")
        self.client.cookies.clear()
        token = send_mod.email_stop_token(T1, ids[(eli, "email")][1])
        r = self.client.post(f"/stop-email/{token}")
        self.assertEqual(r.status_code, 200, r.text)
        self._beat(wf.Phones(), send_clock=s0 + timedelta(minutes=15))
        rows = self._rows(notice)
        self.assertEqual((rows[(dee, "email")][0], rows[(eli, "email")]),
                         ("endpoint_suppressed",
                          ("endpoint_suppressed", "opted_out")))

        deliveries, _ = self._get(notice)
        self.assertEqual(
            {k: v for k, v in self._withheld(deliveries).items()
             if k[0] == "email"},
            {("email", "sibling_delivered"): 1, ("email", "opted_out"): 1},
            "an email cancelled because the text arrived and an email she "
            "stopped were served as one count with no reason")
        self._holds(notice, deliveries)

    # ── T3 · a typed reason that imitates another writer ────────────────
    def test_t3_a_TYPED_REASON_imitating_STOP_and_the_CANCEL_reads_RESOLVED(
            self):
        """A routine notice under a quiet window holds every leg; a seat
        resolves it with a reason that spells the drive's word and the
        sibling cancel's whole mark. Every withdrawn rung reads
        `notice_resolved`, and the typed reason never reaches the body."""
        token = f"ZQX-{wf._letters()}"
        reason = f"{token} opted_out — cancelled: sms delivered first"
        fay, gus = self._ref("fay"), self._ref("gus")
        self._quiet_over(self._db_now())
        notice, _ = self._drafted("routine", {fay: {}, gus: {}})
        self._approve(notice)
        wire = wf.Phones()
        self._beat(wire, send_clock=self._db_now())
        self.assertEqual(wire.sent, [], "the quiet window did not hold")
        self._sign_in()
        r = self.client.post(f"/api/console/notices/{notice}/resolve",
                             json={"reason": reason})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertTrue(all(reason in d for _, d in self._rows(notice).values()))

        deliveries, body = self._get(notice)
        self.assertEqual(self._withheld(deliveries),
                         {("sms", "notice_resolved"): 2,
                          ("email", "notice_resolved"): 2},
                         "a typed reason was read as another writer's mark")
        self._holds(notice, deliveries)
        self.assertNotIn(token, body, "the seat's typed reason left the read")

    # ── T4 · the notice's own clock ends it ──────────────────────────────
    def test_t4_EXPIRY_withdraws_the_held_and_the_STOP_keeps_its_count(self):
        """An elevated notice dispatches and is `notice_active`: Hal's SMS is
        refused at the wire, his email held behind it; Ida texted STOP after
        the approve. The notice's expiry is then set a day before the
        database's `now()` (seated: past on the database's clock and the
        host's, because the worker's expiry sweep reads the wall clock, not
        the beat's `now`), and the next beat's sweep ends it. The withdrawn
        rows read `notice_expired`; Ida's STOP still reads `opted_out` 1."""
        hal, ida = self._ref("hal"), self._ref("ida")
        notice, phone = self._drafted("elevated", {hal: {}, ida: {}})
        self._approve(notice)
        stop = self.client.post("/webhooks/sms/inbound",
                                json={"from_number": phone[ida], "body": "STOP"})
        self.assertEqual(stop.status_code, 200, stop.text)
        self._beat(wf.Phones(refuse={phone[hal]}), send_clock=self._db_now())
        self.assertEqual(self._notice_state(notice), "notice_active")
        held = [k for k, (s, _) in self._rows(notice).items() if s == "queued"]
        self.assertIn((hal, "email"), held)
        before, _ = self._get(notice)
        self.assertEqual(self._withheld(before), {("sms", "opted_out"): 1})

        with self.conn.cursor() as cur:
            # SEATED: a past expiry on the database's clock (and so on the
            # host's): the sweep compares the wall clock, never a fixture's.
            cur.execute("UPDATE spine.notices SET expiry = now() - interval "
                        "'1 day' WHERE tenant_id = %s AND notice_id = %s",
                        (T1, notice))
        self._beat(send_clock=self._db_now())
        self.assertEqual(self._notice_state(notice), "expired")
        after, _ = self._get(notice)
        want = {("sms", "opted_out"): 1}
        for _, channel in held:
            want[(channel, "notice_expired")] = (
                want.get((channel, "notice_expired"), 0) + 1)
        self.assertEqual(self._withheld(after), want,
                         "rows the clock withdrew were not served as expired")
        self._holds(notice, after)

    # ── T5 · a detail no writer writes ───────────────────────────────────
    def test_t5_an_UNKNOWN_or_NULL_detail_is_served_UNCLASSIFIED(self):
        """SEATED, and no product door makes any of these rows: two withheld
        SMS whose two different details no writer writes, and one withheld
        email with no detail at all. The read answers 200 and serves each
        channel as `unclassified`, the two SMS details summed into one rung.
        Exempt from the seal check by name: a seated row has no seal.
        (Named to run after the tests that beat: the last-inch sweep refuses
        a detail it does not know, by design.)"""
        jo, lu, kay = self._ref("jo"), self._ref("lu"), self._ref("kay")
        notice = self._active_with_rows([
            (jo, "sms", "endpoint_suppressed",
             "a legacy sentence no writer writes", None),
            (lu, "sms", "endpoint_suppressed",
             "another legacy sentence no writer writes", None),
            (kay, "email", "endpoint_suppressed", None, None)])
        deliveries, _ = self._get(notice)
        self.assertEqual(self._withheld(deliveries),
                         {("sms", "unclassified"): 2,
                          ("email", "unclassified"): 1})
        self._holds(notice, deliveries, seals=False)

    # ── T6 · the two readers of `detail` do not drift ───────────────────
    def test_t6_the_PARSER_and_RESTORE_REACH_agree_on_every_WRITER_S_form(
            self):
        """The witness of one failure and nothing more: the parser and
        `restore_reach._obligation_survives` (the Python reader only, not
        `restore_reach`'s SQL arms) answer one row's detail differently. T1
        to T4 set the two against each other on every detail their notices'
        writers produced (`_holds`); this sets them against one literal of
        each writer's form, including the one pull request 909 adds and main
        cannot produce yet. `_obligation_survives` reads its marks from
        `_OBLIGATION_SURVIVES`, `_OBLIGATION_ENDED`, `_ENDING_MARKS` and
        `_SIBLING_CANCEL_MARK`."""
        forms = {
            "no_endpoint": "no_endpoint", "opted_out": "opted_out",
            "declaration_revoked": "declaration_revoked",
            "cancelled: sms delivered first": "sibling_delivered",
            "release refused: seal — cancelled: sms delivered first":
                "sibling_delivered",
            "notice resolved: never sent — the power is back on":
                "notice_resolved",
            "held for quiet hours — notice resolved: never sent — x":
                "notice_resolved",
            "notice expired: never sent — the expiry passed — a human set it":
                "notice_expired",
            "notice dispatch_expired: never sent — x":
                "notice_dispatch_expired",
            "notice resolved: never sent — opted_out — cancelled: sms "
            "delivered first": "notice_resolved",
            "a sentence no writer writes": "unclassified",
            "": "unclassified", None: "unclassified"}
        for detail, why in forms.items():
            self.assertEqual(_withheld_why(detail), why, detail)
            self._agree(detail)


if __name__ == "__main__":
    unittest.main()
