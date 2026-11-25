"""THE ATTACK ON THE UNREAD-REPORT CLOCK, ROUND ONE (issue #892, slice one;
pull request #938 at 674bc215).

Each test names the failure it shows, the person it fails, and whether it
blocks. They drive the same public entries the change's own witnesses drive
(`test_unread_clock.py`, whose campus fixture they reuse): her report through
her door, the worker's beat with its clock passed in, the console's routes as
a signed-in seat, and the texts the stand-in pager receives. Elapsed time is
stood in by moving the database's own stamps earlier (`_Campus.age`,
`age_unread_pages`), never by waiting: nothing here depends on how fast the
machine is.

Every identity, campus, seat and number here is fictional.
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests.test_unread_clock import (  # noqa: E402
    BUSINESS, M, ONCALL, ONCALL_EP, T1, _Campus)


# ── A · a report put back from the dead letter ──────────────────────────────
class ARestoredReport(_Campus):
    def test_A_a_report_put_back_from_the_dead_letter_is_still_paged_at_M(self):
        """BLOCKING. The drain dead-letters a queued report it cannot land
        (the machine's poison branch); a seat re-admits it from the
        quarantine surface, which by its own decision serves NO words
        (`console/quarantine_read.py`: "no person-data at all"). The
        re-admission seals `quarantine.readmitted`, in the seat's name, on
        the card the re-entry mints; `unread.SEAT_OPEN_LITERALS` is the
        ledger's whole seat set, so the clock reads that seal as the card
        being opened at birth, and it never pages her. Nobody has read her
        words. The person failed: the reporter whose report the machine
        already destroyed once ("He hit me last night and he is outside
        now"), now left to the 240-minute after-hours clock, the harm #892
        exists to end."""
        from packages.spine.intake import worker as intake_worker
        for i in range(20):
            self.web(f"filler {i}", who=f"f{i}@example.edu")
        words = "He hit me last night and he is outside now (restored)"
        r = self.client.post("/api/reports",
                             json={"reporter_ref": "her@example.edu",
                                   "content_text": words})
        self.assertEqual(r.json()["disposition"], "queued", r.text)
        # the window has room again (F2's own move), and the store refuses
        # her one row when the drain lands it: the machine dead-letters it
        self._q("UPDATE spine.reports SET received_at = received_at - "
                "interval '2 minutes' WHERE tenant_id = %s", T1)
        self._q("CREATE FUNCTION pg_temp.refuse_her() RETURNS trigger "
                "LANGUAGE plpgsql AS $$ BEGIN IF position('(restored)' IN "
                "NEW.content_text) > 0 THEN RAISE EXCEPTION 'a stand-in "
                "refusal of one row'; END IF; RETURN NEW; END $$")
        self._q("CREATE TRIGGER refuse_her BEFORE INSERT ON spine.reports "
                "FOR EACH ROW EXECUTE FUNCTION pg_temp.refuse_her()")
        try:
            intake_worker.drain_tick(self.conn, tenant_id=T1)
        finally:
            self._q("DROP TRIGGER refuse_her ON spine.reports")
        dead = self._q("SELECT quarantine_id::text FROM "
                       "spine.staging_quarantine WHERE tenant_id = %s AND "
                       "reconciled_at IS NULL", T1)
        self.assertEqual(len(dead), 1, "the drain did not dead-letter her row")
        # a seat re-admits it from the surface that shows no words
        self._sign_in()
        listed = self.client.get("/api/console/quarantine")
        self.assertEqual(listed.status_code, 200, listed.text)
        self.assertNotIn("outside now", listed.text)
        back = self.client.post(f"/api/console/quarantine/{dead[0][0]}/readmit",
                                json={"reason": "the stand-in refusal is cured"})
        self.assertEqual(back.status_code, 200, back.text)
        self.assertEqual(back.json()["disposition"], "admitted", back.text)
        card = back.json()["card_id"]
        self.client.cookies.clear()
        self.assertEqual(self.staged(card, "card.opened"), [],
                         "nobody opened her restored report")
        self.age(card, M + 1)
        self.beat(BUSINESS)
        self.assertIn(card, self.paged_cards(),
                      "a seat's re-admission, made on a surface that shows no "
                      "words, was read as the report being opened: nobody is "
                      "paged about the report the machine destroyed once")
        self.assertEqual(len(self.unread_texts()), 1)


# ── B · D2 beside a report a seat has opened ───────────────────────────────
class D2BesideAnOpenedReport(_Campus):
    def test_B_the_lane_never_says_nobody_opened_a_report_a_seat_opened(self):
        """BLOCKING. Under a standing unread page, the dispatch read serves
        D2 ("Nobody has opened this report for N minutes.") for every card
        of the batch, the ones a seat HAS opened included (`unread.
        dispatch_entries` formats the reason without reading `opened`), and
        the console renders it verbatim beside the word "opened". The
        person failed: the on-call who answers the page reads, on the one
        list that says which reports wait, that nobody opened a report a
        colleague opened; the line D2 was written to make true is false."""
        card = self.web()
        self.age(card, M + 1)
        self.beat(BUSINESS)
        self.assertEqual(len(self.unread_pages()), 1)
        self.open_card(card)
        self._sign_in()
        lane = self.client.get("/api/console/dispatch")
        self.assertEqual(lane.status_code, 200, lane.text)
        rows = [c for u in lane.json()["unread"] for c in u["cards"]
                if c["card_id"] == card]
        self.assertEqual(len(rows), 1, lane.text)
        self.assertTrue(rows[0]["opened"])
        self.assertNotIn("Nobody has opened", rows[0]["reason"],
                         "the lane says nobody opened a report a seat opened")


# ── C · the batch nobody could be paged about counts what was opened ──────
class TheUnpagedCountKeepsOpenedReports(_Campus):
    roster = False

    def test_C_D9_and_the_first_text_count_only_reports_nobody_opened(self):
        """BLOCKING. With no on-call contact the batch takes in every report
        that falls due, and `unread.posture` counts the batch's whole card
        list, never re-read against the opens. A seat opens the report; the
        always-mounted line still says D9, "No on-call is set: 1 report(s)
        wait with nobody opening them", and it can only grow. When a contact
        is then set, the first text tells the on-call "1 member report(s)
        waited 15 minutes with nobody opening them" about a report a seat
        opened. The people failed: the desk that opens every report and is
        told, on every screen, that reports wait unopened (it cannot find
        which, and learns to read past the one line that says nobody can be
        paged); and the on-call woken at any hour by a page that is untrue."""
        card = self.web()
        self.age(card, M + 1)
        self.beat(BUSINESS)
        self._sign_in()
        before = self.client.get("/api/console/unread").json()
        self.assertEqual(before["unpaged"], 1, before)
        self.client.cookies.clear()
        self.open_card(card)
        self._sign_in()
        after = self.client.get("/api/console/unread").json()
        self.assertEqual((after["unpaged"], after["line"]), (0, None),
                         f"D9 still counts a report a seat opened: {after}")
        r = self.client.put("/api/console/oncall/roster",
                            json={"primary_ref": ONCALL,
                                  "primary_endpoint": ONCALL_EP})
        self.assertEqual(r.status_code, 200, r.text)
        self.client.cookies.clear()
        self.beat(BUSINESS)
        self.assertEqual(self.unread_texts(), [],
                         "the on-call was texted that a report nobody opened "
                         "waits, about a report a seat had opened")


# ── D · the pause reads the campus's designated owner as a claim ──────────
class APauseThatNeverLifts(_Campus):
    def test_D_an_acknowledged_never_claimed_emergency_is_paged_by_this_clock(self):
        """BLOCKING. The change's own promise (F14; `unread.py`, THE
        EMERGENCY'S OWN PAGE): the clock pauses for a card only while its
        episode is CLAIMED or its emergency page stands unacknowledged;
        acknowledged and never claimed (#903), the card is due like any
        other. `_PAUSED` reads "claimed" as `owner_operator_id IS NOT NULL`,
        but on a campus that has ratified its governed handoff artifact the
        machine writes that column at DISCOVERY, from the artifact's
        designated owner (0127's episode trigger, `owner_operator_id :=
        a.owner_operator_id`), with no claim and no human act
        (`claim_requests` stays empty; every handoff fact on the card is the
        worker's). So on such a campus the pause never lifts until a human
        confirms the handoff. F14 passes only on a campus with no artifact.
        The person failed: the reporter whose emergency was recognised and
        paged, the page acknowledged and the episode never claimed, left
        silent until the 240-minute after-hours clock, the #903 gap this
        slice says it stops pausing for."""
        from packages.spine.tests.test_governed_handoff import (
            handoff_body, handoff_fold)
        self._sign_in()
        r = self.client.post("/api/console/emergency-handoff/artifacts",
                             json=handoff_body(self))
        self.assertEqual(r.status_code, 201, r.text)
        handoff_fold(self)
        got = self.client.post("/api/reports", json={
            "content_text": "There is a fire near the fictional library hall"})
        self.assertEqual(got.status_code, 200, got.text)
        data = got.json()
        self.assertTrue(data["emergency_redirect"], data)
        card = data["card_id"]
        shown = self.client.post(
            f"/api/reports/{data['report_id']}/deflection-rendered",
            json={"render_token": data["render_token"]})
        self.assertEqual(shown.status_code, 200, shown.text)
        handoff_fold(self)
        self.client.cookies.clear()
        self.beat(BUSINESS)
        emergency = self._q("SELECT page_id::text FROM spine.pages WHERE "
                            "tenant_id = %s AND card_id = %s AND "
                            "subject_kind = 'emergency_handoff'", T1, card)
        self.assertEqual(len(emergency), 1, "the handoff did not page")
        self.assertEqual(self._q(
            "SELECT owner_operator_id IS NOT NULL, claim_requests = '{}' "
            "FROM spine.emergency_handoffs WHERE tenant_id = %s AND "
            "card_id = %s", T1, card), [(True, True)],
            "the episode carries the designated owner and no claim")
        self._sign_in()
        ack = self.client.post(
            f"/api/console/pages/{emergency[0][0]}/acknowledge", json={})
        self.assertEqual(ack.status_code, 200, ack.text)
        self.client.cookies.clear()
        self.age(card, M + 1)
        self.beat(BUSINESS)
        self.assertIn(card, self.paged_cards(),
                      "an acknowledged, never-claimed emergency went silent: "
                      "the artifact's designated owner was read as a claim")


if __name__ == "__main__":
    unittest.main()
