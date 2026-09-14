"""An approval binds the review the operator actually received.

Regression basis: ARCHITECTURE.md §5.6 and D-086 content binding. These
HTTP tests use the existing fictional instruction fixture and real database.
No provider sends occur. The first test reproduces the reason-only bypass
without depending on the proposed review endpoint existing.
"""
import unittest
import uuid

from fastapi.testclient import TestClient

from packages.spine.api.app import app
from packages.spine.tests import test_console_instruction as fixtures


class ApprovalReview(unittest.TestCase):
    setUpClass = classmethod(fixtures.InstructionRoute.setUpClass.__func__)
    tearDownClass = classmethod(fixtures.InstructionRoute.tearDownClass.__func__)
    setUp = fixtures.InstructionRoute.setUp
    _drafted = fixtures.InstructionRoute._drafted
    _sign_in = fixtures.InstructionRoute._sign_in
    _type = fixtures.InstructionRoute._type

    def _review(self, notice):
        response = self.client.get(
            f"/api/console/notices/{notice}/approval-review")
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def _approve(self, notice, review):
        return self.client.post(
            f"/api/console/notices/{notice}/approve",
            json={"reason": "Reviewed these words and this audience.",
                  "review_commitment": review["commitment"]})

    def _assert_unsigned(self, card, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, approval_id FROM spine.notices "
                        "WHERE tenant_id=%s AND notice_id=%s",
                        (fixtures.T1, notice))
            self.assertEqual(cur.fetchone(), ("draft", None))
            cur.execute("SELECT count(*) FROM spine.approvals "
                        "WHERE tenant_id=%s AND card_id=%s",
                        (fixtures.T1, card))
            self.assertEqual(cur.fetchone()[0], 0)
            cur.execute("SELECT count(*) FROM spine.event_staging "
                        "WHERE tenant_id=%s AND card_id=%s "
                        "AND literal='notice.approved'", (fixtures.T1, card))
            self.assertEqual(cur.fetchone()[0], 0)

    def test_reason_only_cannot_approve_unreviewed_replacement(self):
        card, notice = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        self.assertEqual(self._type(notice, line=fixtures.LINE).status_code, 200)
        shown = self.client.get(f"/api/console/cards/{card}/notices")
        self.assertIn(fixtures.LINE, shown.text)
        replacement = "Use the Cadwell Commons entrance until this is cleared."
        self.assertEqual(self._type(notice, line=replacement).status_code, 200)
        response = self.client.post(
            f"/api/console/notices/{notice}/approve",
            json={"reason": "Reviewed the displayed instruction."})
        self.assertEqual(response.status_code, 422, response.text)
        self._assert_unsigned(card, notice)

    def test_review_requires_a_session_and_missing_notice_is_flat(self):
        card, notice = self._drafted()
        response = self.client.get(
            f"/api/console/notices/{notice}/approval-review")
        self.assertEqual(response.status_code, 401, response.text)
        self.assertEqual(self._sign_in().status_code, 200)
        missing = self.client.get(
            f"/api/console/notices/{uuid.uuid4()}/approval-review")
        self.assertEqual(missing.status_code, 404, missing.text)
        self._assert_unsigned(card, notice)

    def test_second_operator_cannot_replace_the_first_operators_review(self):
        card, notice = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        self.assertEqual(self._type(notice, line=fixtures.LINE).status_code, 200)
        review = self._review(notice)
        self.assertIn(fixtures.LINE, review["artifact"]["rendered_body"])
        other = TestClient(app)
        self.assertEqual(other.post(
            "/api/console/session/login",
            json={"handle": "ops-lead", "password": fixtures.PW}
        ).status_code, 200)
        replacement = "Use the Cadwell Commons entrance until this is cleared."
        self.assertEqual(other.post(
            f"/api/console/notices/{notice}/instruction",
            json={"line": replacement}).status_code, 200)
        refused = self._approve(notice, review)
        self.assertEqual(refused.status_code, 409, refused.text)
        self._assert_unsigned(card, notice)

    def test_unchanged_review_seals_the_exact_artifact_and_witnessed_actor(self):
        card, notice = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        self.assertEqual(self._type(notice, line=fixtures.LINE).status_code, 200)
        review = self._review(notice)
        self.assertEqual(review["notice_id"], notice)
        self.assertEqual(review["approver_ref"], fixtures.SEAT)
        approved = self._approve(notice, review)
        self.assertEqual(approved.status_code, 200, approved.text)
        with self.conn.cursor() as cur:
            cur.execute("SELECT approver_ref, artifact FROM spine.approvals "
                        "WHERE tenant_id=%s AND card_id=%s",
                        (fixtures.T1, card))
            rows = cur.fetchall()
            self.assertEqual(rows, [(fixtures.SEAT, review["artifact"])])
            cur.execute("SELECT payload FROM spine.event_staging "
                        "WHERE tenant_id=%s AND card_id=%s "
                        "AND literal='notice.approved'", (fixtures.T1, card))
            payload = cur.fetchone()[0]
            self.assertEqual(payload["review_commitment"], review["commitment"])

    def test_review_from_another_notice_is_not_transferable(self):
        _first_card, first = self._drafted()
        second_card, second = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        refused = self._approve(second, self._review(first))
        self.assertEqual(refused.status_code, 409, refused.text)
        self._assert_unsigned(second_card, second)

    def test_session_change_requires_the_new_operator_to_review(self):
        card, notice = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        review = self._review(notice)
        self.assertEqual(self._sign_in(handle="ops-lead").status_code, 200)
        refused = self._approve(notice, review)
        self.assertEqual(refused.status_code, 409, refused.text)
        self._assert_unsigned(card, notice)


if __name__ == "__main__":
    unittest.main()
