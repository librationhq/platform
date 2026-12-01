"""THE NEXT FLOOD COUNTED FROM THE CLOSE: the marks review (pull request 1150).

The change touches `packages/spine/record_requests.py`, a path the mark of
`test_ask_a_named_human_attack_r2.ClosedFloodPages` names (#938: record-
request pages are not yet one page per beat). This module drives that mark's
own assertion, "one beat after a flood's close paged the on-call N times",
through the door the change alters (`POST /ask`, `file_request`'s count, now
from the later of the hour and the campus's latest close) and reads the
receiving side: the rows in `spine.pages` and the texts on the fictional
on-call's wire. A clock runs out by moving the request's start earlier
through the owner connection (the maker's own seam); the beat takes its
window passed in; no test waits on the machine.

Every campus, seat, word and number here is fictional.
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import test_ask_a_named_human as base  # noqa: E402

T1 = base.T1
BACKUP = base.BACKUP
AFTER_HOURS = base.AFTER_HOURS
RECORD_KINDS = ("record_request_unanswered", "record_request_flood")


class AfterABulkClose(base._Flooding):

    def test_after_a_bulk_close_the_next_requests_page_the_on_call_once_a_beat(self):  # noqa: E501
        """BLOCKING. A flood of thirty is closed by a seat WITH the bulk
        answer, the seat's whole remedy: the closed flood's own requests are
        answered and page nothing. Then `FLOOD_PER_HOUR` more questions are
        filed through `/ask` in the same hour, by anyone (no identity is
        needed). Before this change they opened a new flood and the on-call
        was paged once for it; now the count starts at the close, so none of
        them is marked, and when their clocks run out together one
        after-hours beat pages the on-call once per question (twenty pages
        on one beat, measured on the change's head; one on its base). Each
        further close opens the same budget again.
        The fault: `record_requests.file_request`, the count from
        `GREATEST(now() - 1 hour, the campus's latest flood_closed_at)`,
        read with `paging.sweep_pages`'s record-request arm, which pages
        every unmarked request on its own (no one-page-per-beat batch, #938).
        """
        from packages.spine.record_requests import FLOOD_PER_HOUR
        self._flood(30, "storm")
        [(opener,)] = self._q("SELECT request_id::text FROM "
                              "spine.record_requests WHERE tenant_id = %s "
                              "AND flood_opens AND flood_closed_at IS NULL",
                              T1)
        self._sign_in(BACKUP)
        r = self.client.post(
            f"/api/console/record-requests/floods/{opener}/end",
            json={"answer_all_not_a_record_request": True})
        self.client.cookies.clear()
        self.assertEqual(r.status_code, 200, r.text)
        after = [rid for _t, rid, _ in self._flood(FLOOD_PER_HOUR, "after")]
        for rid in after:
            self._age(rid, 241)
        count = ("SELECT count(*) FROM spine.pages WHERE tenant_id = %s "
                 "AND subject_kind = ANY(%s)")
        before = self._q(count, T1, list(RECORD_KINDS))[0][0]
        wire = base.FakeWire()
        self._beat(AFTER_HOURS, wire)
        sent = self._q(count, T1, list(RECORD_KINDS))[0][0] - before
        texts = sum(1 for e, _b, _c in wire.sent if e == base.EP_ONCALL)
        self.assertEqual(
            (sent <= 1, texts <= 1), (True, True),
            f"one beat after a flood's close (with the bulk answer) paged the "
            f"on-call {sent} times ({texts} texts on the fake wire) for "
            f"{len(after)} questions filed after it")


if __name__ == "__main__":
    unittest.main()
