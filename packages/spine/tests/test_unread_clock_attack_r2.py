"""THE ATTACK ON THE UNREAD-REPORT CLOCK, ROUND TWO (issue #892, slice one;
pull request #938 at e2e4ce04).

Each test names the failure it shows, the person it fails, and whether it
blocks. They drive the public entries the change's own witnesses drive
(`test_unread_clock.py`, whose campus fixture and held-page helper they reuse):
her report through her door, the worker's beat with its clock passed in, the
console's routes as a signed-in seat, and the texts the stand-in pager
receives. Elapsed time is stood in by moving the database's own stamps
earlier (`_Campus.age`, `age_unread_pages`), never by waiting.

Every identity, campus, seat and number here is fictional.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests.test_unread_clock import (  # noqa: E402
    BUSINESS, M, R, _HeldAndOpened)


# ── F · a page about nothing is sent down the manual path ─────────────────
class APageAboutNothingGoesManual(_HeldAndOpened):
    def test_F_a_page_whose_every_report_was_opened_is_never_owed_a_manual_path(self):
        """BLOCKING. Decision 2 of the round: a text whose true count is zero
        is not sent and writes no try, and its page row stays unanswered on
        the lane. On a campus with a window seam that page's ack clock still
        runs: the page lane seals it stale and the delivery moves it to the
        manual path (here, a roster with no backup: at once; with a backup,
        after the backup's own clock, its text skipped as zero). The desk is
        then told, by `GET /api/console/pages/manual-required` and by the
        lane's "Manual path required" act on the page, "These pages remain
        unacknowledged. Use your campus's manual path from its runbook now",
        about a page every report of which a seat had opened. The people
        failed: the desk sent to its runbook's phone tree, at any hour, for
        nothing, which teaches it to read past the manual-path prompt, the
        page lane's last net for a page nobody answered."""
        self.addCleanup(self._freeze, False)
        self._freeze(True)
        card = self.web(who="held@example.edu")
        self.age(card, M + 1)
        self.beat(BUSINESS)
        [page] = self.unread_pages()
        self.open_card(card)
        self._freeze(False)
        self.beat(BUSINESS)
        self.assertEqual(self.unread_texts(), [],
                         "a text was sent about a page nothing waits on")
        # its ack clock runs out, unanswered (nobody acknowledges a page
        # nothing waits on)
        self.age_unread_pages(R + 1)
        self.beat(BUSINESS)
        self._sign_in()
        lane = self.client.get("/api/console/dispatch")
        self.assertEqual(lane.status_code, 200, lane.text)
        entry = [u for u in lane.json()["unread"] if u["page_id"] == page[0]]
        self.assertTrue(all(c["opened"] for u in entry for c in u["cards"]),
                        "a report the page names still waits: not the state "
                        "this test is about")
        owed = self.client.get("/api/console/pages/manual-required")
        self.assertEqual(owed.status_code, 200, owed.text)
        self.assertNotIn(page[0], [p["page_id"] for p in owed.json()["pages"]],
                         "the desk is told to run the campus's manual path "
                         "for a page whose every report a seat had opened")
        self.assertEqual(
            [p["manual_required_at"] for p in lane.json()["pages"]
             if p["page_id"] == page[0] and p["manual_required_at"]], [],
            "the lane asks for a manual-path record for a page about nothing")
