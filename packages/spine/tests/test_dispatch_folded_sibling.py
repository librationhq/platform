"""Two real shift handoffs on different cards may use the same reason."""
import unittest

from packages.spine.tests import db_util, test_console_dispatch as dispatch


class FoldedSibling(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        dispatch.Dispatch.open_dispatch_fixture()
        cls.addClassCleanup(dispatch.Dispatch.tearDownClass)

    def test_known_success_qualifies_its_own_folded_card(self):
        case = dispatch.Dispatch()
        case._sign_in()
        sibling = case._card()
        reason = "facilities-day is off shift until Monday"
        original = case.client.post(
            f"/api/console/cards/{sibling}/assign",
            json={"assignee_ref": "facilities-day", "ack_minutes": 30},
        )
        self.assertEqual(original.status_code, 200)
        assignment = original.json()["assignment_id"]
        moved = case.client.post(
            f"/api/console/assignments/{assignment}/reassign",
            json={"assignee_ref": "switchboard-night", "reason": reason, "ack_minutes": 30},
        )
        self.assertEqual(moved.status_code, 200)
        case._fold_clean()

        # The candidate's ordinary successful case now acts on its own fresh card.
        try:
            case.test_the_REASSIGN_closes_the_old_row_mints_the_new_and_seals_BOTH()
        finally:
            # Independently establish the two transfers really happened and are separately attributed.
            folded = case.conn.execute(
                "SELECT card_id::text, actor_ref, payload->>'to' FROM spine.events "
                "WHERE tenant_id=%s AND literal='assign.reassigned' AND payload->>'reason'=%s",
                (dispatch.TENANT, reason),
            ).fetchall()
            self.assertEqual(len({card for card, _, _ in folded}), 2)
            self.assertIn((sibling, dispatch.HANDLE, "switchboard-night"), folded)
            [other] = [row for row in folded if row[0] != sibling]
            self.assertEqual(other[1:], (dispatch.HANDLE, "grounds-night"))
