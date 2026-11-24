"""EX1 (#483) composed on #898 (#873's first change): A NOTICE THE WIRE
REFUSED, WHOSE OWN EXPIRY PASSES WHILE IT IS STILL `dispatching`.

#898: the wire refuses a notice whose signed words do not hold (`seal`,
`belt`, `legacy`, …). Its rows stay `queued` with the wire's sentence, the
beat's dispatch alarm names it by its kind, and the case room's notices
read classes its rungs `did_not_go` with the kind. #873 leaves open where
its people are handed to a human.

EX1 (design A, the founder's answer A on #717): when the notice's own clock
reaches the database's clock while it is `dispatching`, the beat's
lifecycle organ ends it `dispatch_expired`, withdraws its queued rows, and
every signed person the end did not prove reached is ONE follow-up under
`dispatch_expired`, with the notice's owner; a high-need person is paged
once.

The failure modes (`ex1/r8/FAILURE-MODES.md` in the session's scratch, A1
to A6): the notice not ended; its people tasked under another reason,
twice, or not at all; the high-need person paged never or twice; THE ONLY
TRACE THAT THE WIRE REFUSED IT ERASED at the end (the alarm no longer names
an ended notice, and the case room's rungs lose the kind once its rows are
withdrawn); the trace kept by new words or a new seal; her page untrue.

Every act is a public entry or the change's own witness's: a hand-minted
legacy seal (no route can make one; `test_notice_page_content._hand_mint`),
the beat on a passed-in send clock, the past expiry set by an UPDATE (the
tree's own way, as #898's witnesses set it), and the signed seat's
escalations and notices reads, the pages, and her page on the wire. The
campus is the living loop's, borrowed as #898's own module borrows it.
Fictional data only.
"""
import unittest
from datetime import timedelta

from packages.spine.notify import send
from packages.spine.tests import db_util
from packages.spine.tests import test_journey_3_recipient_guided as j3
from packages.spine.tests import test_living_loop as loop
from packages.spine.tests import test_refused_seal_holds_nobody_back as rs

T1 = loop.T1
REASON = "dispatch_expired"
RESIDENTS = (loop.WREN, loop.OKAFOR, loop.NADIA, loop.TAM)


class ARefusedNoticeTheClockEnds(rs._Refused, unittest.TestCase):
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)
        with cls.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                        "contact_ref) VALUES (%s,%s) ON CONFLICT DO NOTHING",
                        (T1, "oncall-fictional"))

    def setUp(self):
        self.sign, _, _ = self._authority()

    def _beat_at(self, send_clock, wire=None):
        """#898's beat (`rs._Refused._beat_at`), with the campus-window seam
        the page lane needs (`worker.beat` skips the page organ whole
        without one): business hours, so only the page lane's any-hour arm,
        the unreached high-need person, pages."""
        return loop.worker.beat(self.conn, tenant_id=T1, adapter=wire,
                                sign=self.sign, now=loop.NOW,
                                send_clock=send_clock,
                                window_at=lambda moment: "business_hours")

    def _notices_read(self, card, notice):
        self._sign_in()
        r = self.client.get(f"/api/console/cards/{card}/notices")
        self.assertEqual(r.status_code, 200, r.text)
        [mine] = [n for n in r.json()["notices"] if n["notice_id"] == notice]
        return mine

    def _rungs(self, mine):
        return sorted({(d["state"], d["honesty"], d.get("refused"))
                       for d in mine["deliveries"]})

    def _escalations(self, notice):
        self._sign_in()
        r = self.client.get("/api/console/escalations")
        self.assertEqual(r.status_code, 200, r.text)
        return {e["member_ref"]: (e["reason"], e["high_need"],
                                  e["notice_owner_ref"], e["notice_state"])
                for e in r.json()["escalations"] if e["notice_id"] == notice}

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

    def test_the_clock_ends_it_tasks_its_people_once_and_keeps_the_refusal_on_its_rungs(  # noqa: E501
            self):
        """Before its expiry: `dispatching`, its rows `queued`, the alarm
        naming it `legacy`, its queued rungs `queued · did_not_go · legacy`
        (Nadia's, withheld at the mint for her STOP, carries no kind); only
        Nadia tasked (`endpoint_suppressed`: nothing of hers is live), the
        others not (their rows are not closed: #873's open question).

        After the expiry, one beat: ended `dispatch_expired`; each signed
        resident ONE follow-up with the notice's owner (Wren, Okafor, Tam
        under `dispatch_expired`, Nadia keeping hers), Wren (high-need)
        paged once; the alarm no longer names an
        ended notice (it is in neither loop); and the case room still says
        the wire REFUSED it: every withdrawn rung carries
        `endpoint_suppressed · did_not_go · legacy`. Her page says the
        notice expired. A second beat changes nothing."""
        card, notice = self._drafted("refused-then-expired")
        self._hand_mint(card, notice, rs._legacy)
        s0 = rs._campus_at(12, 0)
        out = self._beat_at(s0, j3.Phones())
        self._alarm(out, [("legacy", notice)])
        before = self._notices_read(card, notice)
        self.assertEqual(before["state"], "dispatching")
        # Nadia's text was withheld at the mint (her STOP): that rung did not
        # go for her own reason; the rest are the refused notice's queued rows
        self.assertEqual(self._rungs(before),
                         [("endpoint_suppressed", "did_not_go", None),
                          ("queued", "did_not_go", "legacy")])
        # Nadia's every channel is withheld by her own STOP and nothing of
        # hers is live, so the surviving suppression tasks her at once
        # (SMS-1's rule); nobody else is tasked while the notice is in force
        owner = before["owner_ref"]
        self.assertEqual(self._escalations(notice), {
            loop.NADIA: ("endpoint_suppressed", False, owner, "dispatching")})

        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET expiry = now() - interval "
                        "'1 day' WHERE tenant_id = %s AND notice_id = %s "
                        "AND state = 'dispatching'", (T1, notice))
            self.assertEqual(cur.rowcount, 1, "precondition: in flight")
        step = timedelta(seconds=send.SEND_UNKNOWN_SECONDS + 1)
        out = self._beat_at(s0 + step, j3.Phones())
        self.assertNotIn(notice, out["errors"].get("dispatch", ""),
                         "the alarm names a notice its clock has ended")

        after = self._notices_read(card, notice)
        self.assertEqual(after["state"], "dispatch_expired",
                         "the clock did not end the refused dispatch (A1)")
        self.assertEqual(self._rungs(after),
                         [("endpoint_suppressed", "did_not_go", "legacy")],
                         "the end erased the only trace that the wire "
                         "refused this notice (A4)")
        self.assertEqual(after["owner_ref"], owner)
        # each signed resident ONE follow-up: Nadia keeps the one she had
        # (0091's one open task per person and notice), the rest are the
        # clock's end's, under dispatch_expired
        self.assertEqual(
            self._escalations(notice),
            {**{who: (REASON, who == loop.WREN, owner, "dispatch_expired")
                for who in (loop.WREN, loop.OKAFOR, loop.TAM)},
             loop.NADIA: ("endpoint_suppressed", False, owner,
                          "dispatch_expired")},
            "a signed resident of the refused notice is not one follow-up "
            "under dispatch_expired with its owner (A2)")
        self.assertEqual(self._pages_for(notice), [loop.WREN],
                         "the high-need resident was not paged once (A3)")

        token = self._tokens(notice)[loop.OKAFOR][0]
        self.client.cookies.clear()
        page = self.client.get(f"/n/{token}")
        self.assertEqual(page.status_code, 200, page.text)
        self.assertIn("This notice has expired.", page.text)

        self._beat_at(s0 + 2 * step, j3.Phones())
        self.assertEqual(self._pages_for(notice), [loop.WREN])
        self.assertEqual(set(self._escalations(notice)), set(RESIDENTS))
        self.assertEqual(self._rungs(self._notices_read(card, notice)),
                         [("endpoint_suppressed", "did_not_go", "legacy")])


if __name__ == "__main__":
    unittest.main()
