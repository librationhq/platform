"""A drift in the console reader's catalog stops the console's reads, never
a member's report (#482, decision D4, 2026-11-22).

As first composed, the Fold checked the reduced console reader's exact
catalog inside every application socket's admission. Stage two measured the
cost of that: one harmless extra view granted to the reader, and every new
application socket refused, so a member's report (a gas-worded one
included) answered 500 and was neither saved nor queued. The reader's
catalog is the console's concern. The socket keeps identity, campus and the
narrowed writes; the reader's catalog is checked where the reader is used,
inside both console reads before `SET LOCAL ROLE`, and once at apply (0142).

The failure modes named before this was written:
  F1. a reader drift refuses the report door (the composed behaviour): the
      first witness requires the report to be stored and answered;
  F2. a widened reader is entered anyway once admission stops checking it:
      the second witness requires both console reads to refuse, with the
      cause named, while the drift stands;
  F3. the refusal is an unreadable 500: the second witness requires a 503
      whose body names the reader and the drift;
  F4. the refusal outlives the drift: both reads answer again once the
      extra grant is gone.

Fictional campus and identities only (`example.edu`).
"""

import os
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.app_role_fixture import install_app_login  # noqa: E402

T = db_util.TENANT
DRIFT = "console.reader_drift_probe"


class ReaderDriftKeepsIntake(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": install_app_login(cls),
            "SPINE_TENANT_ID": T,
            "SPINE_SESSION_SECRET": "test-session-secret"})
        env.start()
        cls.addClassCleanup(env.stop)
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app, raise_server_exceptions=False)
        cls.addClassCleanup(cls.client.close)
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        cls.owner.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (T,))

    def _drift(self):
        """One harmless, additive grant to the reader: a view of a constant.
        Undone at cleanup, so each witness starts from the applied catalog."""
        self.addCleanup(self.owner.execute, f"DROP VIEW IF EXISTS {DRIFT}")
        self.owner.execute(f"CREATE VIEW {DRIFT} AS SELECT 1 AS one")
        self.owner.execute(f"GRANT SELECT ON {DRIFT} TO spine_console_reader")

    def _reports(self, words):
        return self.owner.execute(
            "SELECT count(*) FROM spine.reports WHERE tenant_id = %s "
            "AND content_text = %s", (T, words)).fetchone()[0]

    def _queued(self, words):
        return self.owner.execute(
            "SELECT count(*) FROM spine.intake_overflow WHERE tenant_id = %s "
            "AND payload->>'content_text' = %s", (T, words)).fetchone()[0]

    def test_a_report_is_taken_while_the_reader_has_drifted(self):
        self._drift()
        for words, redirect in (
                ("The fictional Birch Hall east stair light is out.", False),
                ("I smell gas in the fictional Birch Hall basement.", True)):
            with self.subTest(words=words):
                r = self.client.post("/api/reports", json={
                    "reporter_ref": "member-ines@example.edu",
                    "content_text": words})
                self.assertEqual(r.status_code, 200, r.text)
                body = r.json()
                self.assertIn(body["disposition"], ("admitted", "queued"))
                self.assertIs(body["emergency_redirect"], redirect)
                self.assertEqual(
                    self._reports(words) + self._queued(words), 1,
                    "the report was neither saved nor queued")
        posture = self.client.get("/api/intake/safety-posture")
        self.assertEqual(posture.status_code, 200, posture.text)

    def test_both_console_reads_refuse_with_the_cause_named(self):
        card = self.owner.execute(
            "INSERT INTO spine.cards (tenant_id) VALUES (%s) "
            "RETURNING card_id::text", (T,)).fetchone()[0]
        self.assertEqual(self.client.get("/api/console/queue").status_code,
                         200)
        self._drift()
        for path in ("/api/console/queue",
                     f"/api/console/cards/{card}/evidence"):
            with self.subTest(path=path):
                r = self.client.get(path)
                self.assertEqual(r.status_code, 503, r.text)
                detail = r.json()["detail"]
                self.assertEqual(detail["refused"], "console_reader")
                self.assertIn("console reader relation rights drift",
                              detail["cause"])
        self.owner.execute(f"DROP VIEW {DRIFT}")
        for path in ("/api/console/queue",
                     f"/api/console/cards/{card}/evidence"):
            with self.subTest(path=path, drift="undone"):
                self.assertEqual(self.client.get(path).status_code, 200)


if __name__ == "__main__":
    unittest.main()
