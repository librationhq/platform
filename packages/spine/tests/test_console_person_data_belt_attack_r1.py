"""The attack on issue 1116's belt, round one: what still seals a real-looking
address or number after it, through the public doors.

Each finding is OPEN by REVIEW.md: a fault that was there before the change
and that it neither touches nor makes reachable. Each is held as a documented
expected failure; its mark names what it waits for and the paths that bring
it about. Fictional data only: every real-looking probe is assembled at run
time (the `_asm` precedent), so this source carries no person-data literal.
"""
import pathlib
import sys
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_governed_handoff as gh  # noqa: E402


def _asm(*parts: str) -> str:
    return "".join(parts)


def _number() -> str:
    return _asm("415", "-", "867", "-", "5309")


#: Pieces of the number: any of them in a stored row is the number kept.
PIECES = (_asm("867", "-", "5309"), _asm("867", "5309"))


class StillSealed(unittest.TestCase):
    """A fresh fictional campus per test, with the seed's graph and its seat
    `dean-rivera` (`gh.handoff_isolated_store_fixture`), signed in."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        import importlib
        cls.api = importlib.import_module("packages.spine.api.app")

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)
        self.T = db_util.TENANT
        gh.handoff_login(self)

    def _kept(self):
        """Every staged payload and every governed-handoff artifact row of
        this campus that holds a piece of the number."""
        found = []
        for piece in PIECES:
            found += self.conn.execute(
                "SELECT literal FROM spine.event_staging WHERE tenant_id = %s "
                "AND payload::text LIKE %s", (self.T, f"%{piece}%")).fetchall()
            found += self.conn.execute(
                "SELECT 'artifact' FROM spine.emergency_handoff_artifacts a "
                "WHERE tenant_id = %s AND to_jsonb(a)::text LIKE %s",
                (self.T, f"%{piece}%")).fetchall()
        return found

    def _card(self, base):
        return str(self.conn.execute(
            "INSERT INTO spine.cards (tenant_id, base, overlay) VALUES "
            "(%s, %s, 'none') RETURNING card_id", (self.T, base)).fetchone()[0])

    @unittest.expectedFailure
    def test_RATIFY_still_seals_a_number_typed_into_its_reason(self):
        """EXPECTED_FAILURE: issue 1116's own list of sibling routes, first
        entry: the ratify act's typed reason is refused like the handoff
        confirmation's. Today it answers 200 and stages `claim.ratified`
        with the number, into the campus's append-only record and every
        export of it. Waits for: the subject DD-024 needs for ratify's
        `reason` (its row is OWED in test_console_person_data_belt.ROWS),
        then one `_refuse_person_data` call in `console_ratify_card`.
        EXPECTED_FAILURE_PATH: packages/spine/api/console_api.py
        """
        card = self._card("triage_review")
        space = self.conn.execute(
            "SELECT node_id FROM spine.graph_nodes WHERE tenant_id = %s AND "
            "node_type = 'space' ORDER BY node_id LIMIT 1",
            (self.T,)).fetchone()[0]
        r = self.client.post(f"/api/console/cards/{card}/ratify", json={
            "issue_class": "water", "entity_ref": space,
            "urgency": "routine", "safety_adjacent": False,
            "reason": "Rang her back on " + _number()})
        self.assertEqual(self._kept(), [], "the number was sealed")
        self.assertEqual(r.status_code, 422, r.text)

    @unittest.expectedFailure
    def test_a_notice_WITHDRAW_still_seals_a_number_typed_into_its_reason(self):
        """EXPECTED_FAILURE: issue 1116's sibling `notices/{id}/withdraw`
        refuses a reason holding a real-looking number. Today it answers 200
        and stages `notice.withdrawn` with the number. Waits for: the
        subject DD-024 needs for withdraw's `reason` (OWED in
        test_console_person_data_belt.ROWS), then one `_refuse_person_data`
        call in `console_withdraw_notice`.
        EXPECTED_FAILURE_PATH: packages/spine/api/console_api.py
        """
        card = self._card("triaged")
        self.conn.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                          "audience_idx) VALUES (%s, %s, 0)", (self.T, card))
        approval = self.conn.execute(
            "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
            "reason, rendering_hash, artifact) VALUES (%s, %s, 'dean-rivera',"
            " 'the wing is dark', '\\x00'::bytea, '{}'::jsonb) "
            "RETURNING approval_id", (self.T, card)).fetchone()[0]
        notice = self.conn.execute(
            "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
            "state, owner_ref, approval_id, expiry) VALUES (%s, %s, 0, "
            "'approved', 'facilities-day', %s, now() + interval '2 days') "
            "RETURNING notice_id", (self.T, card, approval)).fetchone()[0]
        r = self.client.post(f"/api/console/notices/{notice}/withdraw",
                             json={"reason": "Rang her on " + _number()})
        self.assertEqual(self._kept(), [], "the number was sealed")
        self.assertEqual(r.status_code, 422, r.text)

    @unittest.expectedFailure
    def test_the_GOVERNED_HANDOFF_ratify_still_keeps_a_number_in_its_reason(self):
        """EXPECTED_FAILURE: DD-024's "every text of the governed handoff's
        own requests": a standing handoff whose reason holds a real-looking
        number is refused in the family's own {code, message} shape. Today
        it answers 201 and the artifact keeps the number; an emergency then
        arms that artifact. Waits for: the raw-body walk DD-024 names
        (`invalid_body` raised after `governed_handoff.parse_body` and
        before `_handoff_conn()`), whose three routes are OWED in
        test_console_person_data_belt.BODILESS.
        EXPECTED_FAILURE_PATH: packages/spine/api/console_api.py
        """
        body = gh.handoff_body(self)
        body["reason"] = "Fictional exercise; the desk is on " + _number()
        r = self.client.post("/api/console/emergency-handoff/artifacts",
                             json=body)
        self.assertEqual(self._kept(), [], "the number was kept")
        self.assertEqual(r.status_code, 422, r.text)
        self.assertEqual(r.json()["code"], "invalid_body", r.text)

    @unittest.expectedFailure
    def test_an_address_with_a_NON_ASCII_letter_passes_the_belt(self):
        """EXPECTED_FAILURE: the belt's one judgment sees a real-looking
        e-mail address whose domain or local part holds a non-ASCII letter.
        `pii.py`'s header says e-mail addresses are checked and lists no such
        exception, but its `EMAIL` pattern is ASCII-only, so the handoff
        confirmation (and every belted act) answers 200 and seals it. Waits
        for: `pii.EMAIL` (shared with the repo-wide source scan) reading
        such an address, or its header naming the shape as unchecked.
        EXPECTED_FAILURE_PATH: packages/spine/pii.py
        """
        domain = _asm("m", "ü", "nchen-mail", ".de")
        local = _asm("jo.zo", "ë")
        for address in (_asm("jo.k", "@", domain),
                        _asm(local, "@", "realu", ".edu")):
            card = str(self.conn.execute(
                "INSERT INTO spine.cards (tenant_id, base, overlay) VALUES "
                "(%s, 'triage_review', 'contact_attempted') RETURNING "
                "card_id", (self.T,)).fetchone()[0])
            r = self.client.post(
                f"/api/console/cards/{card}/handoff-confirmed",
                json={"reason": "Wrote to her at " + address})
            self.assertEqual(r.status_code, 422, r.text)

    @unittest.expectedFailure
    def test_handoff_confirmed_answers_a_MISSING_card_and_a_BLANK_reason_as_the_attempt_does(self):
        """EXPECTED_FAILURE: issue 1116's second cure: on
        `handoff-confirmed` a card that does not exist answers the flat 404
        (`_FLAT_MISS`, as `contact-attempted` does) and a reason with nothing
        visible answers 422. Today both answer 409: "the overlay is 'no
        such card'" and the store's blank-reason sentence. Waits for: the
        separate issue the charge's DECISION 4 names (a `LookupError` from
        `release.confirm_handoff` and a visible-character check in
        `console_handoff_confirmed`).
        EXPECTED_FAILURE_PATH: packages/spine/api/console_api.py
        EXPECTED_FAILURE_PATH: packages/spine/triage/release.py
        """
        missing = self.client.post(
            f"/api/console/cards/{uuid.uuid4()}/handoff-confirmed",
            json={"reason": "She reached the emergency line herself"})
        card = str(self.conn.execute(
            "INSERT INTO spine.cards (tenant_id, base, overlay) VALUES "
            "(%s, 'triage_review', 'contact_attempted') RETURNING card_id",
            (self.T,)).fetchone()[0])
        blank = self.client.post(
            f"/api/console/cards/{card}/handoff-confirmed",
            json={"reason": "   "})
        self.assertEqual((missing.status_code, blank.status_code), (404, 422),
                         missing.text + " / " + blank.text)


if __name__ == "__main__":
    unittest.main()
