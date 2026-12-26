"""A place in a console list is read from a URL: what is not one is refused before any read.

`test_last_inch_pages_pg` asks the pages themselves on real PostgreSQL. No database here.

Fictional data only (`example.edu`, `555-01xx`).
"""
from __future__ import annotations

import os
import pathlib
import sys
import unittest
from unittest import mock
from urllib.parse import quote

from fastapi.testclient import TestClient

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.api import console_api  # noqa: E402
from packages.spine.api import session as session_mod  # noqa: E402

T1 = "00000000-0000-4000-8000-000000000001"
URL = "/api/console/escalations"
ID = "0b0e7a52-7c1f-4a5e-9f0a-3d2c1b0a9f8e"
GOOD = f"0_1766666666123456_{ID}"
NOT_A_PLACE = {
    "a word": "2",
    "a NUL": GOOD + "\x00",
    "a line end": GOOD + "\n",
    "a space before": " " + GOOD,
    "digits that are not ASCII": GOOD.replace("1766", "١٧٦٦"),
    "an id in capitals": GOOD.upper(),
    "no id": "0_1766666666123456_",
    "a rank below 0": "-1_0_00000000-0000-0000-0000-000000000000",
    "a moment past bigint": f"0_{'9' * 19}_{ID}",
    "a fraction": f"0_1766666666.123456_{ID}",
    "10,000 digits": "9" * 10_000,
    "a place 200 times": GOOD * 200,
    "SQL": f"0_0_{ID}'::uuid) OR true --",
}


class APlaceFromAUrl(unittest.TestCase):
    def setUp(self):
        env = mock.patch.dict(os.environ, {
            "SPINE_TENANT_ID": T1, "SPINE_DATABASE_URL": "postgresql://fictional/db",
            "SPINE_SESSION_SECRET": "fictional-test-secret"})
        env.start()
        self.addCleanup(env.stop)
        seat = session_mod.WitnessedOperator(
            operator_id="00000000-0000-4000-8000-0000000000a1", handle="dean-rivera",
            display_name="Dean Rivera", tenant_id=T1,
            campus="Meridian Ridge University (synthetic)")
        overrides = app_mod.app.dependency_overrides
        overrides[session_mod.require_operator] = lambda: seat
        overrides[console_api._require_non_shield_operator] = lambda: seat
        self.addCleanup(overrides.clear)
        self.client = TestClient(app_mod.app, raise_server_exceptions=False)

    def test_what_is_not_a_place_is_refused_before_a_connection_is_opened(self):
        with mock.patch.object(console_api, "_open_conn", side_effect=AssertionError) as opened:
            for name, raw in NOT_A_PLACE.items():
                with self.subTest(name):
                    r = self.client.get(f"{URL}?after={quote(raw, safe='')}")
                    self.assertEqual(r.status_code, 422, r.text)
                    self.assertLess(len(r.content), 200, "the refusal gives back what was sent")
            opened.assert_not_called()


if __name__ == "__main__":
    unittest.main()
