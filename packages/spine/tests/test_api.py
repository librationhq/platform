# G-12 pass 2 — the typed API edge over the live store. The TestClient
# exercises the REAL FastAPI app against the REAL migration-zero DB —
# the same Docker protocol as test_intake, run SEQUENTIALLY (each class
# owns the container for its lifetime; start_db force-removes any prior).
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import os  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402


class ApiSliceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = db_util.TENANT
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        db_util.stop_db()

    def test_typed_report_lands_through_the_api(self):
        r = self.client.post("/api/reports", json={
            "source_channel": "member_web",
            "reporter_ref": "member-noor@example.edu",
            "verification_tier": "authenticated_member",
            "content_text": "The accessible door button by the cafe "
                            "does not respond.",
            "provenance": {"source": "member_web", "chain": "direct"}})
        self.assertEqual(r.status_code, 200, r.text)
        body = r.json()
        self.assertIn("card_id", body)
        self.assertFalse(body["emergency_redirect"])

    def test_emergency_text_returns_redirect_flag(self):
        r = self.client.post("/api/reports", json={
            "source_channel": "member_web",
            "reporter_ref": "member-ada@example.edu",
            "verification_tier": "authenticated_member",
            "content_text": "Hay humo y una persona atrapada en el "
                            "ascensor.",
            "provenance": {"source": "member_web"}})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertTrue(r.json()["emergency_redirect"],
                        "the surface must learn the tripwire fired so the "
                        "§5.8 deflection can render")

    def test_invalid_tier_is_refused_typed(self):
        r = self.client.post("/api/reports", json={
            "source_channel": "member_web",
            "verification_tier": "definitely_not_a_tier",
            "content_text": "x",
            "provenance": {}})
        self.assertEqual(r.status_code, 422,
                         "the typed edge refuses unknown tiers at the "
                         "schema, before any store write")

    def test_empty_content_is_refused(self):
        r = self.client.post("/api/reports", json={
            "source_channel": "member_web",
            "verification_tier": "unverified",
            "content_text": "",
            "provenance": {}})
        self.assertEqual(r.status_code, 422)

    def test_openapi_schema_emits_the_seam(self):
        r = self.client.get("/openapi.json")
        self.assertEqual(r.status_code, 200)
        schema = r.json()
        self.assertIn("ReportIn", schema["components"]["schemas"],
                      "the D-003 seam: generated TS types consume this")


if __name__ == "__main__":
    unittest.main()
