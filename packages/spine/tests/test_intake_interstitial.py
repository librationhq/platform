"""G-22 arc step 1, piece 2 — the §5.1a(iii) INTERSTITIAL.

Under an OPEN provider breaker, the intake surface elevates the standing 911
line to a PROMINENT interstitial. This witnesses the API contract the surface
reads: `GET /api/intake/safety-posture` and the `POST /api/reports` response
both carry the elevation signal, TRUE when the durable breaker (piece 1) is
open — and, per the piece-1 door's rule, TRUE whenever the breaker cannot be
read at all. **Fail TOWARD open:** uncertainty must never hide the crisis line
from a person who needs it. It is independent of `emergency_redirect` (that is
THIS report's own phrasing tripping §5.8; this is the whole pipeline being
degraded, so EVERY reporter sees the line elevated even if the tripwire missed
their words).

The elevated interstitial's RENDER lives in `web/` (outside the Python gate;
its render proof is piece 4's harness — `test_member_surface_floor` guards the
standing line meanwhile). This proves the SIGNAL that render reads.
"""
import os
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand.health_store import DbProviderHealth  # noqa: E402
from packages.spine.understand.pipeline import BREAKER  # noqa: E402


class Interstitial(unittest.TestCase):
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

    def setUp(self):
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            with c.cursor() as cur:
                cur.execute("DELETE FROM spine.provider_health")

    def _open_the_breaker(self):
        h = DbProviderHealth(
            lambda: psycopg.connect(db_util.DSN, autocommit=True))
        for _ in range(BREAKER["min_samples"]):
            h.record(False)
        self.assertTrue(h.is_open, "the breaker did not open under the outage")

    def test_a_closed_breaker_does_NOT_elevate(self):
        r = self.client.get("/api/intake/safety-posture")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertFalse(r.json()["elevate_safety_line"],
                         "the 911 line was elevated with no outage — a "
                         "permanent interstitial is one nobody reads")

    def test_an_open_breaker_ELEVATES_the_safety_line(self):
        self._open_the_breaker()
        r = self.client.get("/api/intake/safety-posture")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertTrue(r.json()["elevate_safety_line"],
                        "an open breaker did not elevate the 911 line — a "
                        "person in crisis would not see the interstitial")
        # a fresh submit carries the same elevation: the breaker may open
        # AFTER the form loaded, so the submit response re-states it.
        r = self.client.post("/api/reports", json={
            "content_text": "the north-stair elevator is stuck on 3 again"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertTrue(r.json()["safety_line_elevated"],
                        "the submit response dropped the elevation")

    def test_an_UNREADABLE_breaker_ELEVATES_fail_toward_open(self):
        # the piece-1 door's rule: ANY error reading the breaker → elevate.
        class _Boom:
            def __init__(self, *a, **k):
                pass

            @property
            def is_open(self):
                raise RuntimeError("provider_health unreadable")

        with mock.patch("packages.spine.api.app.DbProviderHealth", _Boom):
            r = self.client.get("/api/intake/safety-posture")
            self.assertEqual(r.status_code, 200, r.text)
            self.assertTrue(
                r.json()["elevate_safety_line"],
                "an unreadable breaker did not fail toward open — our "
                "uncertainty hid the crisis line from the person who needs it")


if __name__ == "__main__":
    unittest.main()
