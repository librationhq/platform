"""Exercise route availability before any fixture injects the router."""
import os
import unittest
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient
from packages.spine.api.app import app


class MemberRecordAssembly(unittest.TestCase):
    def test_assembled_app_requires_member_session_at_record_route(self):
        # No test include_router call, API mock or shared authenticated client.
        with patch.dict(os.environ, {
            "SPINE_TENANT_ID": str(uuid4()),
            "SPINE_DATABASE_URL": os.environ["MEMBER_RECORD_APP_DSN"],
        }):
            with TestClient(app, base_url="https://member.example.edu") as client:
                response = client.get("/api/member/record")
        self.assertEqual(response.status_code, 401, response.text)
        self.assertEqual(response.headers.get("cache-control"), "no-store")
        self.assertEqual(response.headers.get("vary"), "Cookie")
        self.assertNotIn("items", response.json())
