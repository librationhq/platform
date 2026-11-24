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
from packages.spine.tests.app_role_fixture import install_app_login  # noqa: E402


TENANT = db_util.TENANT
SEAT = "dean-rivera"  # 0092's fictional seeded seat
HOLDER = "ops-lead"   # the on-call seated below, which holds her contests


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
        # The Fold (#482): the API's sockets are the fictional app login.
        os.environ["SPINE_DATABASE_URL"] = install_app_login(cls)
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
                "VALUES (%s, %s)", (TENANT, HOLDER))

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
        # (2026-11-22, issue #651: ~~SEAT~~: only the seat that holds a
        # contest answers it, and this module's contests are held by the
        # on-call it seats, `HOLDER`)
        signed_in = self.client.post(
            "/api/console/session/login",
            json={"handle": HOLDER, "password": "meridian-sandbox"})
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

    def test_her_page_shows_each_answer_when_the_alarm_repeats_her_words(self):
        """Found OPEN by AP1's attack (round one on e1877b65; it stood at
        f469ba09): a calm contest, then the same words tripping the wire
        inside the burst, are two appeals (AP1's road), each answered alone,
        and her receipt page read the newest only, so the answer to her first
        contest never reached her. The founder decided on #481 (21 November
        2026): land AP1 as scoped and fix the page as its own issue, #624.
        (2026-11-22, issue #624: cured. Her page lists every contest on her
        receipt, each in its own state; the expected-failure mark that waited
        for #624 is removed with that change and this stands as an ordinary
        test.)
        """
        self._each_answer_reaches_her_page(same_words=True)

    def test_her_page_shows_each_answer_when_the_alarm_uses_other_words(self):
        """The same defect on the road main already had (a hit steps the
        identity leg aside and other words carry another content key).
        (2026-11-22, issue #624: cured; its mark is removed with that
        change.)
        """
        self._each_answer_reaches_her_page(same_words=False)

    # ── finding 2: a repeat alarm on a reopened card is never held ───────
    def test_a_repeat_alarm_engages_her_card_once_it_is_reopened(self):
        """Found OPEN by AP1's attack (round two, on f469ba09). Her contest
        tripped the wire while her report's card was closed, so the hit was
        sealed true on its own `appeal.opened` and the engage
        compare-and-swap did nothing (a terminal card cannot hold). A named
        human then reopened the card for correction: overlay `none`, base
        `reopened_for_correction`, eligible. She repeated the same alarm
        inside the burst. It collapsed into the earlier appeal, whose
        recorded hit was true, and the collapse attempted no engagement: the
        reply led with 911, the card stayed unheld, and no sweep could take
        it to a human. Main collapsed the same repeat into the same appeal
        (the content leg collapsed every same-receipt repeat there); AP1
        kept that for a recorded true hit (`_same_words`) and did not touch
        the collapse's return in `open_appeal`.
        (2026-11-22, issue #669: cured. A repeat of her true alarm folds
        only while her card cannot hold; on a card that can, it opens its
        own appeal and act, which engage the card. The expected-failure mark
        that waited for #669 is removed with that change and this stands as
        an ordinary test.)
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
