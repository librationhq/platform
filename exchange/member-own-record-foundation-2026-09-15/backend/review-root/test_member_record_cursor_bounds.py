"""Root-added boundary regressions from the independent source review.

Select only these two methods; the base class suite is selected separately.
The caller has a real fictional member session. Only the keyset timestamp is
invalid, so the route should return its bounded cursor rejection.
"""
import base64
import json
from uuid import uuid4

from packages.spine.tests.test_member_record import MemberRecord


class MemberRecordCursorBounds(MemberRecord):
    def assert_time_rejected(self, value):
        identity = self.login()
        page = self.assert_page(self.read())
        cursor = {"v": 1, **{k: identity[k] for k in ("tenant_id", "member_id", "session_id")},
                  "kind": "reports", "cutoff": page["pagination_cutoff"],
                  "after_at": value, "after_id": str(uuid4())}
        token = base64.urlsafe_b64encode(json.dumps(cursor).encode()).rstrip(b"=").decode()
        before = len(self.audit())
        response = self.read(cursor=token)
        self.assertEqual(response.status_code, 409, response.text)
        self.assertEqual(response.headers.get("cache-control"), "no-store")
        self.assertNotIn("items", response.json())
        self.assertEqual(len(self.audit()), before)

    def test_cursor_utc_underflow_is_rejected(self):
        self.assert_time_rejected("0001-01-01T00:00:00+01:00")

    def test_cursor_utc_overflow_is_rejected(self):
        self.assert_time_rejected("9999-12-31T23:59:59-01:00")
