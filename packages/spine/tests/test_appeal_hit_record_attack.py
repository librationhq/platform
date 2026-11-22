"""AP1 attack, round one, on e1877b65 (issue #481): the reviewer's finding.

One defect, OPEN under REVIEW.md (it does not block): what her receipt page
shows when her receipt holds two contests. It is shown on two roads, each a
test marked an expected failure; the first test's docstring is the mark,
naming what it waits for and the paths that would bring it about.
Fictional campus and identities only.

Every state is held by rows: nothing here depends on how fast the machine
answers (the burst clock, 60 s on main, is lengthened for the class).
"""
import os
import pathlib
import sys
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake.damper import content_key  # noqa: E402
from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402


TENANT = db_util.TENANT
SEAT = "dean-rivera"  # 0092's fictional seeded seat


class AppealHitRecordAttack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": TENANT,
            "SPINE_SESSION_SECRET": "test-session-secret",
        })
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (TENANT,))
            cur.execute(
                "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, %s)", (TENANT, "ops-lead"))

    def setUp(self):
        self.client.cookies.clear()
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))
        # the burst clock held open by construction, not by speed
        self.enterContext(mock.patch.dict(
            damper.BURST, {"window_seconds": 3600}))

    def _rows(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _report(self):
        tag = uuid.uuid4().hex[:12]
        response = self.client.post("/api/reports", json={
            "reporter_ref": f"report-{tag}@example.edu",
            "content_text": f"The fictional {tag} hall light is out."})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["disposition"], "admitted")
        return response.json(), tag

    def _contest(self, receipt, words):
        response = self.client.post("/api/reports", json={
            "content_text": words, "appeal": {"receipt": receipt}})
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def _two_open_contests(self, *, same_words):
        """A calm contest, then an alarm, from one receipt: two open
        appeals. `same_words`: the alarm's words share the calm contest's
        content key and differ only in the tripwire's verdict (the road this
        change opens). Otherwise the words differ (a road main has)."""
        report, tag = self._report()
        alarm = f"There is smoke in the fictional {tag} hall."
        calm = (alarm.replace("smoke", "s​moke", 1) if same_words
                else f"Nobody told me the fictional {tag} hall was shut.")
        self.assertTrue(tripwire_hit(alarm), "fixture: the alarm missed")
        self.assertFalse(tripwire_hit(calm), "fixture: the calm words hit")
        self.assertEqual(content_key(calm) == content_key(alarm), same_words,
                         "fixture: the content keys are not as named")
        first = self._contest(report["receipt"], calm)
        second = self._contest(report["receipt"], alarm)
        self.assertNotEqual(first["appeal_id"], second["appeal_id"],
                            "fixture: the receipt holds one contest only")
        self.assertEqual(self._rows(
            "SELECT appeal_id::text, state FROM spine.appeals "
            "WHERE tenant_id = %s AND concerns->>'report_id' = %s "
            "ORDER BY created_at, appeal_id", TENANT, report["report_id"]),
            [(first["appeal_id"], "routed"), (second["appeal_id"], "routed")],
            "fixture: her two contests are not both open and held")
        return report, first["appeal_id"], second["appeal_id"]

    def _sign_in(self):
        signed_in = self.client.post(
            "/api/console/session/login",
            json={"handle": SEAT, "password": "meridian-sandbox"})
        self.assertEqual(signed_in.status_code, 200, signed_in.text)

    def _answer(self, appeal_id, outcome):
        self._sign_in()
        response = self.client.post(
            f"/api/console/appeals/{appeal_id}/answer",
            json={"outcome": outcome,
                  "reason": "The fictional notice was reviewed."})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(self._rows(
            "SELECT state, answer_class FROM spine.appeals WHERE "
            "tenant_id = %s AND appeal_id = %s", TENANT, appeal_id),
            [("answered", outcome)], "fixture: the answer was not sealed")

    def _her_page(self, receipt):
        self.client.cookies.clear()
        page = self.client.get(f"/r/{receipt}")
        self.assertEqual(page.status_code, 200, page.text)
        return page.text

    def _each_answer_reaches_her_page(self, *, same_words):
        from packages.spine import appeal
        report, calm, alarm = self._two_open_contests(same_words=same_words)
        # the seat answers her first contest, in her favour
        self._answer(calm, "should_have_been")
        told = appeal.OUTCOME_WORDS["should_have_been"]
        self.assertIn(
            told, self._her_page(report["receipt"]),
            "a named human answered her first contest in her favour, and "
            "her receipt page, the one place she can read it, does not say "
            "so: it shows her newer contest only")
        # and after the newer one is answered too, both answers are hers
        self._answer(alarm, "covered")
        page = self._her_page(report["receipt"])
        self.assertIn(told, page,
                      "with both contests answered her page shows one "
                      "answer and never the other")
        self.assertIn(appeal.OUTCOME_WORDS["covered"], page)

    @unittest.expectedFailure
    def test_OPEN_her_page_shows_each_answer_when_the_alarm_repeats_her_words(self):
        """OPEN (AP1 attack, round one, on e1877b65). The road this change
        opens: a calm contest, then the same words tripping the wire inside
        the burst, are now two appeals, each answered alone. Her receipt
        page reads the newest only (`appeal.receipt`: `ORDER BY a.created_at
        DESC LIMIT 1`), so the answer to her first contest never reaches her.

        The read is main's and this change does not touch it; main reaches
        the same state by other words (the test below). WAITS FOR the
        founder's word on what her receipt page shows when her receipt holds
        more than one contest. PATHS that would bring it about:
        `packages/spine/appeal.py` (`receipt`, `_said`),
        `packages/spine/api/receipt_door.py` (`status`, `render`), the
        receipt page's seated words."""
        self._each_answer_reaches_her_page(same_words=True)

    @unittest.expectedFailure
    def test_OPEN_her_page_shows_each_answer_when_the_alarm_uses_other_words(self):
        """OPEN, the same defect on the road main already has (a hit steps
        the identity leg aside and other words carry another content key):
        shown here so that it is read as older than this change. Same
        WAITS FOR and PATHS as the test above."""
        self._each_answer_reaches_her_page(same_words=False)


if __name__ == "__main__":
    unittest.main()
