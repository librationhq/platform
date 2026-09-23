"""Independent real-route compatibility check, prepared but not executed."""
import json
import os
from pathlib import Path
from unittest import mock
from uuid import uuid4

from fastapi.testclient import TestClient
from packages.spine.api import app as api
from packages.spine.tests.test_receipt_intake import ReceiptIntake


class AffirmativeWhitespace(ReceiptIntake):
    capture_directory: Path

    def test_affirmative_input_allowed_by_fixed_client_has_a_receipt(self):
        observations = []
        with mock.patch.dict(os.environ, {'SPINE_TENANT_ID': self.tenant}), \
                mock.patch.object(api, '_conn', self._app), \
                mock.patch.object(api, '_safety_line_elevated', return_value=False), \
                TestClient(api.app) as client:
            # Each is a distinct intentional submission. All are accepted by
            # the fixed v3 client's (!text.trim() && !affirmative) predicate.
            for text in ('', ' ', '\n', 'A fictional emergency request.'):
                request_id = str(uuid4())
                body = dict(request_id=request_id, content_text=text,
                            affirmative_emergency_request=True)
                response = client.post('/api/reports', json=body)
                receipt = self.owner.execute(
                    'SELECT receipt_id,affirmative_request FROM spine.intake_receipts '
                    'WHERE tenant_id=%s AND request_id=%s',
                    (self.tenant, request_id)).fetchall()
                observations.append(dict(input=body, status=response.status_code,
                                         response=response.json(), actual_receipts=receipt))
        (self.capture_directory / 'affirmative-whitespace.json').write_text(
            json.dumps(observations, default=str, indent=2) + '\n')
        # Collect valid-empty and visible controls before the known whitespace
        # expectations, so a red does not suppress the control observations.
        self.assertEqual([item['status'] for item in observations], [200] * 4)
        self.assertTrue(all(len(item['actual_receipts']) == 1 for item in observations))
