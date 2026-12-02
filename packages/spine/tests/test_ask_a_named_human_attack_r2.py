"""ANYONE CAN ASK A NAMED HUMAN: the attack, round two (issue #528, slice 0).

Round two attacks the cures of round one. Each test drives a public entry
(her pages holding no cookie, the shield seats' console routes, the worker's
beat with the window passed in) into a state a person can reach. A clock
runs out by moving her request's start earlier through the owner
connection, the one direction the guard admits (the maker's own seam); no
test waits on the machine. A seat that has left is `active` false (0092),
through the maker's own `_leave`.

Every identity, campus, seat, word and number here is fictional. Failure
messages carry labels and counts, never a token or a salt.
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import test_ask_a_named_human as base  # noqa: E402

T1 = base.T1
OFFICER, BACKUP = base.OFFICER, base.BACKUP
AFTER_HOURS, BUSINESS = base.AFTER_HOURS, base.BUSINESS
WORDS = base.WORDS
RECORD_KINDS = ("record_request_unanswered", "record_request_flood")


def _record_pages(test):
    return test._q("SELECT count(*) FROM spine.pages WHERE tenant_id = %s "
                   "AND subject_kind = ANY(%s)", T1, list(RECORD_KINDS))[0][0]


# ── R2-1: the last shield seat leaves after an interim answer ──────────────
class InterimWithNoSeat(base._Door):

    def test_R2_1_an_interim_request_with_no_shield_seat_is_told_to_someone(self):  # noqa: E501
        """The officer answers her `proofing_needed`: her page tells her to
        call the campus safety office and give the number at the top of her
        page (A-1). Then both shield seats leave. Nobody on the campus can
        read or answer her request now (every other seat gets 403), and
        decision A says a request is never without a clock or a human who
        can answer it. Her request has neither: an interim request never
        escalates, and the page lane's no-shield-seat arm pages only a
        request with no answer of any kind (`r.interim_class IS NULL`), at
        any hour and after hours alike. She calls, gives her number, and
        nobody can find it; nobody is ever paged about it."""
        token, rid, _ = self._asked(f"{WORDS} (interim, then nobody)")
        self.assertEqual(self._answer(rid, "proofing_needed").status_code,
                         200)
        self._leave(OFFICER)
        self._leave(BACKUP)
        self._beat(BUSINESS, base.FakeWire())
        self._age(rid, 241)
        self._beat(AFTER_HOURS, base.FakeWire())
        paged = self._q(
            "SELECT count(*) FROM spine.pages WHERE tenant_id = %s AND "
            "subject_id = %s", T1, self._subject(rid))[0][0]
        self.assertEqual(
            (base._states(self._her(token)), paged >= 1), (["A-1"], True),
            "her page tells her to call and give her number, no active seat "
            "can read or answer her request, and nobody is paged for it on "
            "any beat, in business hours or after")


# ── R2-2: a closed flood releases one page per marked request at once ──────
class ClosedFloodPages(base._Flooding):

    @unittest.expectedFailure
    def test_R2_2_a_flood_closed_without_the_bulk_answer_pages_once_a_beat(self):  # noqa: E501
        """OPEN (a stated limit: record-request pages are not yet one page
        per beat, owed before real use with #938's batch). Anyone can open a
        flood episode: no identity is needed. Thirty questions are marked.
        A seat closes the episode without the bulk answer, so as not to
        give a genuine asker among them A-4 (round one's R1-1 cure: each
        marked request goes back to its own clock). Their clocks run out
        together, and on the first beat after hours the on-call's phone
        receives one page per marked request, thirty on one beat, where the
        open episode paged once. The flood mark's bound (20 an hour, one
        page per episode) does not reach them once the episode is closed.
        EXPECTED_FAILURE: #1522, record-request pages join the one-page-per-beat batch of pull request #938, so a closed flood's marked requests page the on-call once on a beat, not once each
        EXPECTED_FAILURE_PATH: packages/spine/paging.py
        EXPECTED_FAILURE_PATH: packages/spine/record_requests.py
        """
        asked = self._flood(51, "storm")
        [(opener,)] = self._q("SELECT request_id::text FROM "
                              "spine.record_requests WHERE tenant_id = %s "
                              "AND flood_opens", T1)
        marked = [rid for _t, rid, _ in asked[21:]]
        self._sign_in(BACKUP)
        r = self.client.post(
            f"/api/console/record-requests/floods/{opener}/end",
            json={"answer_all_not_a_record_request": False})
        self.client.cookies.clear()
        self.assertEqual(r.status_code, 200, r.text)
        for rid in marked:
            self._age(rid, 241)
        before = _record_pages(self)
        wire = base.FakeWire()
        self._beat(AFTER_HOURS, wire)
        sent = _record_pages(self) - before
        self.assertLessEqual(
            sent, 1, f"one beat after a flood's close paged the on-call {sent} "
                     f"times ({len(wire.sent)} texts on the fake wire)")


# ── R2-3: with no shield seat, every question rings the on-call at once ────
class NoSeatPages(base._Door):

    @unittest.expectedFailure
    def test_R2_3_with_no_shield_seat_the_on_call_is_paged_once_a_beat(self):  # noqa: E501
        """OPEN (the same stated limit, #938's batch). Ten questions wait
        unanswered when the last shield seat leaves; then a sender with no
        identity files five more, in business hours. The no-shield-seat arm
        pages the on-call at once, at any hour, once per request: ten pages
        on the first beat, then one more per question on the next. Anyone
        who can reach `/ask` on such a campus makes the on-call's phone ring
        at will, at night or by day, up to the flood mark (20 an hour, then
        one page per episode).
        EXPECTED_FAILURE: #1522, record-request pages join the one-page-per-beat batch of pull request #938, so a campus with no shield seat pages the on-call once on a beat, not once per question
        EXPECTED_FAILURE_PATH: packages/spine/paging.py
        """
        for i in range(10):
            self._asked(f"{WORDS} (waiting {i})")
        self._leave(OFFICER)
        self._leave(BACKUP)
        before = _record_pages(self)
        self._beat(BUSINESS, base.FakeWire())
        first = _record_pages(self) - before
        for i in range(5):
            self._asked(f"Fictional question from nobody, number {i}.")
        self._beat(BUSINESS, base.FakeWire())
        second = _record_pages(self) - before - first
        self.assertEqual(
            (first <= 1, second <= 1), (True, True),
            f"with no shield seat the on-call was paged {first} times on one "
            f"beat and {second} on the next")


if __name__ == "__main__":
    unittest.main()
