"""Attack on #1366, round 2 (head 9c28032b): one finding, as a failing test.

The change refuses a campus's spend reading when that campus's month holds a
run with a negative token count (`SpendScopeUnavailable`). The operator's
health route reads that spend and catches only database errors, so the
refusal escapes it: the route answers 500, and keeps answering 500 for that
campus until the UTC month ends, because `spine.ai_runs` is insert-only.
That 500 hides the whole picture the route exists to give a named operator
(the last beat, whether the database answers, the provider breaker, the
mind), not only the spend.

Fictional campus, fictional operator; a far month, read through the same
clock seam the change's own health witness uses.
"""
from __future__ import annotations

import os
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timezone
from functools import partial
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand import spend as S  # noqa: E402


class OperatorHealthWithACorruptRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)

    @classmethod
    def tearDownClass(cls):
        cls.owner.close()
        db_util.stop_db()

    def test_a_negative_token_run_does_not_take_down_the_operator_health_route(self):
        """FINDING (BLOCKING): `console_api.console_health` answers 500 when
        the campus's month holds one run with a negative token count; the
        route must still answer, and must not call that month under its
        ceiling (`spend_ceiling_reached` False) when the spend could not be
        read."""
        from fastapi.testclient import TestClient
        from packages.spine.api import console_api
        from packages.spine.api.app import app as api_app
        from packages.spine.api.session import WitnessedOperator, require_operator

        campus = str(uuid.uuid4())
        at = datetime(2113, 2, 9, tzinfo=timezone.utc)
        with self.owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (campus,))
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, %s, %s, true)",
                (campus, f"atk-{campus[:8]}", "Attack Health University (synthetic)"))
            cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                        "RETURNING card_id", (campus,))
            card = cur.fetchone()[0]
            for tokens_out in (2_000_000, -100):
                cur.execute(
                    "INSERT INTO spine.ai_runs (tenant_id, card_id, step, "
                    "model_id, model_version, prompt_hash, input_refs, output, "
                    "tokens_in, tokens_out, provider, created_at) VALUES "
                    "(%s, %s, 'u1', 'm', 'v', '\\x00'::bytea, '[]', '{}', 0, "
                    "%s, NULL, %s)", (campus, card, tokens_out, at))

        operator = WitnessedOperator(
            operator_id=str(uuid.uuid4()), handle="fictional-health-op",
            display_name="Fictional Health Operator", tenant_id=campus,
            campus="Fictional Campus")
        api_app.dependency_overrides[require_operator] = lambda: operator
        self.addCleanup(api_app.dependency_overrides.pop, require_operator, None)
        with (
            patch.dict(os.environ, {"SPINE_TENANT_ID": campus,
                                    "SPINE_DATABASE_URL": db_util.DSN}),
            patch.object(console_api, "spend_ceiling_reached",
                         partial(S.spend_ceiling_reached, now=at)),
            patch.object(console_api, "spend_this_month_usd",
                         partial(S.spend_this_month_usd, now=at)),
        ):
            resp = TestClient(api_app, raise_server_exceptions=False).get(
                "/api/console/health")

        self.assertEqual(resp.status_code, 200, resp.text[:200])
        body = resp.json()
        self.assertTrue(body["db_reachable"])
        self.assertIsNot(body["spend_ceiling_reached"], False)


if __name__ == "__main__":
    unittest.main()
