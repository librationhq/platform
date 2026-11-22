"""AP1 attack, round two, on f469ba09 (issue #481): the reviewer's findings.

Each finding is a test; each is OPEN under REVIEW.md (it does not block) and
is marked an expected failure in main's documented form, naming what it
waits for and the paths that would bring it about. Fictional campus and
identities only.

Every state is held by rows: the content key's burst is held live by its
own row in `intake_meta.content_keys` (a member who keeps repeating the same
words inside the minute), never by how fast the machine answers.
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
        # this module measures appeal collapse, not a full intake window
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))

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

    def _burst_live(self, report_id, words):
        """Her receipt's content key for these words is inside its burst:
        held by its own row, not by the machine's speed."""
        held = self._rows(
            "UPDATE intake_meta.content_keys SET expires_at = now() + "
            "interval '1 hour' WHERE tenant_id = %s AND source_channel = %s "
            "AND content_key = %s RETURNING seen_count",
            TENANT, f"appeal:{report_id}", content_key(words))
        self.assertEqual(len(held), 1, "fixture: no content key to hold")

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
        self.client.cookies.clear()

    def _her_page(self, receipt):
        self.client.cookies.clear()
        page = self.client.get(f"/r/{receipt}")
        self.assertEqual(page.status_code, 200, page.text)
        return page.text

    def _overlay(self, card_id):
        return self._rows("SELECT overlay, base FROM spine.cards WHERE "
                          "tenant_id = %s AND card_id = %s",
                          TENANT, card_id)[0]

    # ── finding 1 (round one's, standing): her page shows one contest ────
    def _two_open_contests(self, *, same_words):
        report, tag = self._report()
        alarm = f"There is smoke in the fictional {tag} hall."
        calm = (alarm.replace("smoke", "s​moke", 1) if same_words
                else f"Nobody told me the fictional {tag} hall was shut.")
        self.assertTrue(tripwire_hit(alarm), "fixture: the alarm missed")
        self.assertFalse(tripwire_hit(calm), "fixture: the calm words hit")
        self.assertEqual(content_key(calm) == content_key(alarm), same_words,
                         "fixture: the content keys are not as named")
        first = self._contest(report["receipt"], calm)
        if same_words:
            self._burst_live(report["report_id"], calm)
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

    def _each_answer_reaches_her_page(self, *, same_words):
        from packages.spine import appeal
        report, calm, alarm = self._two_open_contests(same_words=same_words)
        self._answer(calm, "should_have_been")
        told = appeal.OUTCOME_WORDS["should_have_been"]
        self.assertIn(
            told, self._her_page(report["receipt"]),
            "a named human answered her first contest in her favour, and "
            "her receipt page, the one place she can read it, does not say "
            "so: it shows her newer contest only")
        self._answer(alarm, "covered")
        page = self._her_page(report["receipt"])
        self.assertIn(told, page,
                      "with both contests answered her page shows one "
                      "answer and never the other")
        self.assertIn(appeal.OUTCOME_WORDS["covered"], page)

    @unittest.expectedFailure
    def test_OPEN_her_page_shows_each_answer_when_the_alarm_repeats_her_words(self):
        """OPEN (AP1 attack round one on e1877b65; stands at f469ba09). A calm
        contest, then the same words tripping the wire inside the burst, are
        now two appeals (this change's road), each answered alone. Her
        receipt page reads the newest only (`appeal.receipt`: `ORDER BY
        a.created_at DESC LIMIT 1`), so the answer to her first contest never
        reaches her. The read is main's and this change does not touch it;
        main reaches the same state by other words (the test below). The
        founder decided on #481 (21 November 2026): land AP1 as scoped and
        fix the page as its own issue, #624.
        EXPECTED_FAILURE: #624, her receipt page shows every contest on her receipt, each in its own state.
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        EXPECTED_FAILURE_PATH: packages/spine/api/receipt_door.py
        """
        self._each_answer_reaches_her_page(same_words=True)

    @unittest.expectedFailure
    def test_OPEN_her_page_shows_each_answer_when_the_alarm_uses_other_words(self):
        """OPEN, the same defect on the road main already has (a hit steps
        the identity leg aside and other words carry another content key).
        EXPECTED_FAILURE: #624, her receipt page shows every contest on her receipt, each in its own state.
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        EXPECTED_FAILURE_PATH: packages/spine/api/receipt_door.py
        """
        self._each_answer_reaches_her_page(same_words=False)

    # ── finding 2: a repeat alarm on a reopened card is never held ───────
    @unittest.expectedFailure
    def test_OPEN_a_repeat_alarm_engages_her_card_once_it_is_reopened(self):
        """OPEN (AP1 attack round two, on f469ba09). Her contest trips the
        wire while her report's card is closed, so the hit is sealed true on
        its own `appeal.opened` and the engage compare-and-swap does nothing
        (a terminal card cannot hold). A named human then reopens the card
        for correction: overlay `none`, base `reopened_for_correction`,
        eligible. She repeats the same alarm inside the burst. It collapses
        into the earlier appeal, whose recorded hit is true, and the
        collapse attempts no engagement: the reply leads with 911, the card
        stays unheld, and no sweep can take it to a human. Main collapses the
        same repeat into the same appeal (the content leg collapses every
        same-receipt repeat there); this change keeps that for a recorded
        true hit (`_same_words`) and does not touch the collapse's return
        in `open_appeal`.
        EXPECTED_FAILURE: #669, a hit that collapses into an open appeal still takes the card's overlay_engage compare-and-swap where the card can hold, or does not collapse into an appeal whose own act did not engage it.
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        """
        report, tag = self._report()
        alarm = f"There is smoke in the fictional {tag} hall."
        self.assertTrue(tripwire_hit(alarm), "fixture: the alarm missed")
        self._sign_in()
        closed = self.client.post(
            f"/api/console/cards/{report['card_id']}/not-campus",
            json={"reason": "Fictional: not this campus."})
        self.assertEqual(closed.status_code, 200, closed.text)
        self.client.cookies.clear()
        first = self._contest(report["receipt"], alarm)
        self.assertTrue(first["emergency_redirect"])
        self.assertEqual(self._overlay(report["card_id"]),
                         ("none", "closed_not_campus"),
                         "fixture: a closed card was held")
        [(verdict,)] = self._rows(
            "SELECT payload->'tripwire'->'hit' FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'appeal.opened' "
            "AND payload->>'appeal_id' = %s", TENANT, first["appeal_id"])
        self.assertIs(verdict, True, "fixture: the hit was not sealed true")
        self._sign_in()
        reopened = self.client.post(
            f"/api/console/cards/{report['card_id']}/reopen",
            json={"reason": "Fictional: it was ours after all."})
        self.assertEqual(reopened.status_code, 200, reopened.text)
        self.client.cookies.clear()
        self.assertEqual(self._overlay(report["card_id"]),
                         ("none", "reopened_for_correction"),
                         "fixture: the reopened card is not one that can hold")
        self._burst_live(report["report_id"], alarm)
        again = self._contest(report["receipt"], alarm)
        self.assertTrue(again["emergency_redirect"])
        self.assertEqual(
            self._overlay(report["card_id"]),
            ("engaged", "reopened_for_correction"),
            "her repeated alarm on a card that can now hold was folded into "
            "an appeal whose own act never engaged it: told 911, held by "
            "nothing, and no sweep will take it to a human")


if __name__ == "__main__":
    unittest.main()
