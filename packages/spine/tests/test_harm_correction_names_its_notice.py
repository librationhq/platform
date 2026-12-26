"""Harmed people named with no notice are refused where they are named.

An apology is sealed against the approved notice that harmed (ruling 265). A
correction that names harmed people and no notice can never be confessed, and
the hold it opens has no other end. The routes and both acts are real, over a
recorded connection; whether a NAMED notice was approved is the database's
answer, so that half is `test_harm_correction_names_its_notice_pg.py`.
Fictional data only.
"""
from __future__ import annotations

import json
import os
import unittest
from contextlib import nullcontext
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient
from psycopg import pq

from packages.spine.api import console_api, session
from packages.spine.api.app import app
from packages.spine.notify import confession

TENANT = "00000000-0000-4000-8000-000000000001"
CARD = "00000000-0000-4000-8000-000000000002"
APPROVED_EVENT = "00000000-0000-4000-8000-000000000003"
CORRECTION = "00000000-0000-4000-8000-000000000004"
SEAT = {"operator_id": "00000000-0000-4000-8000-000000000007",
        "handle": "dean-rivera"}


class HarmCorrectionNamesItsNotice(unittest.TestCase):
    def setUp(self):
        self.staged: list[dict] = []
        self.conn = MagicMock(autocommit=True)
        self.conn.info.transaction_status = pq.TransactionStatus.IDLE
        cur = self.conn.cursor.return_value.__enter__.return_value
        rows: list[tuple | None] = []

        def execute(sql, params=None):
            rows.clear()
            if "spine.current_tenant()" in sql:
                rows.append((TENANT,))
            elif "FROM spine.operator_roles" in sql:
                rows.append((False,))                      # not a shield seat
            elif "INSERT INTO spine.event_staging" in sql:
                self.staged.append(json.loads(params[-1]))
            elif "SELECT event_id, card_id FROM spine.events" in sql:
                rows.append((APPROVED_EVENT, CARD))
            elif "SELECT 1 FROM spine.events" in sql:
                rows.append((1,))                          # the fold sealed it
            elif "SELECT literal, actor_type, actor_ref, payload" in sql:
                rows.append(("correction.issued", "human", SEAT["handle"],
                             self.staged[-1], CARD))
            elif "pg_advisory_unlock" in sql:
                rows.append((True,))

        cur.execute.side_effect = execute
        cur.fetchone.side_effect = lambda: rows[0] if rows else None
        cur.fetchall.return_value = []
        operator = session.WitnessedOperator(
            **SEAT, tenant_id=TENANT, display_name="Dean Rivera (fictional)",
            campus="example.edu")
        for p in (
            patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT}),
            patch.object(console_api, "_conn",
                         side_effect=lambda **_: nullcontext(self.conn)),
            patch.object(console_api, "_shield_conn",
                         side_effect=lambda **_: nullcontext(self.conn)),
            patch.object(session, "_verify_token", return_value={
                "op": SEAT["operator_id"], "tid": TENANT, "sid": CORRECTION}),
            patch.object(session, "_session_is_open", return_value=True),
            patch.object(session, "_resolve_operator", return_value=operator),
            patch.object(confession, "_refuse_under_freeze"),
        ):
            p.start()
            self.addCleanup(p.stop)
        self.client = TestClient(app, raise_server_exceptions=False)
        self.client.cookies.set(session.SESSION_COOKIE, "fictional-session")

    def _correct(self, **body):
        return self.client.post(
            f"/api/console/cards/{CARD}/corrections",
            json={"reason": "the notice sent residents to the closed stair",
                  "corrects_event_id": APPROVED_EVENT, **body})

    def test_naming_the_harmed_without_the_notice_is_refused(self):
        r = self._correct(harmed_recipients=["member-okafor"])
        if self.staged:
            c = self.client.post(
                f"/api/console/cards/{CARD}/confessions",
                json={"correction_event_id": CORRECTION,
                      "expiry": "2099-02-05T12:00:00Z"})
            self.fail(
                f"the correction was taken ({r.status_code} {r.text}) and the "
                f"confession it obliges is refused ({c.status_code} {c.text})")
        self.assertEqual(r.status_code, 409, r.text)
        said = r.json()["detail"]
        self.assertIn("corrects_notice_id", said)
        self.assertNotIn("member-okafor", said, "the refusal repeats a person")

    def test_a_correction_that_harmed_nobody_still_needs_no_notice(self):
        r = self._correct()
        self.assertEqual((r.status_code, r.json()["harm_correction"]),
                         (200, False), r.text)
        self.assertEqual(len(self.staged), 1)


if __name__ == "__main__":
    unittest.main()
