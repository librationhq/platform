"""TWO STRANGERS ON THE WEB DOOR STAY TWO (issue #504, slice D).

The report page sent one fictional address as every web report's
reference, so the permanent record sealed every web report on a campus
under one "person" and linked them all. The page now sends no reference.
This module is the witness that a report body naming nobody does not merge
two strangers into one anywhere the record keeps them apart.

The failure mode, named before the page changed: two reports that carry no
reference collide, because something keys on the reference alone. Driven
through the public entry, `POST /api/reports`, with the body the page sends
(`{content_text}` and nothing else), the same words from both:

  - each report gets its own card, its own encryption envelope (distinct
    `dek_id`, the one its sealed commitment cites) and its own receipt;
  - each is sealed with the actor `anonymous`, and its reports row holds
    NULL, never a stand-in address;
  - an anchored contest through each receipt, again the same words, opens
    its own appeal on its own report's card, keyed `reporter-of:<report>`;
    neither folds into the other, and each receipt's page shows its own.

Every campus, report and word here is fictional.
"""
import os
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
# The appeals module's own fixtures, reused (its class is not imported, so
# its tests are not collected here).
from packages.spine.tests import test_appeals as appeals  # noqa: E402

T1 = db_util.TENANT
WORDS = "The fictional Loop Hall lounge lights are out."
WRONG = "This was wrong."


class WebReportsNameNobody(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
            cur.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                        "contact_ref) VALUES (%s, %s)", (T1, appeals.ONCALL))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        os.environ["SPINE_TENANT_ID"] = T1
        self.client.cookies.clear()
        # the web door's cap is not what this witnesses (Appeals.setUp's)
        from packages.spine.intake import damper
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))

    _q = appeals.Appeals._q
    _contest = appeals.Appeals._contest
    _staged = appeals.Appeals._staged
    _shown = appeals.Appeals._shown
    _contested = appeals.Appeals._contested

    def _report_naming_nobody(self):
        """The body the report page sends: her words and nothing else."""
        r = self.client.post("/api/reports", json={"content_text": WORDS})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        return r.json()

    def test_TWO_reports_naming_NOBODY_stay_TWO_strangers(self):
        from packages.spine.store.fold import fold_staging

        a = self._report_naming_nobody()
        b = self._report_naming_nobody()

        # two cards, two reports, two receipts
        self.assertNotEqual(a["card_id"], b["card_id"],
                            "two strangers' reports landed on one card")
        self.assertNotEqual(a["report_id"], b["report_id"])
        for mine in (a, b):
            self.assertTrue(mine["receipt"], "a report was given no receipt")
        # compared, never printed: a receipt is her capability
        self.assertFalse(a["receipt"] == b["receipt"],
                         "two strangers were handed one receipt")

        # two envelopes: the one each report's sealed commitment cites…
        cited = []
        for mine in (a, b):
            [(payload,)] = self._q(
                "SELECT payload FROM spine.event_staging WHERE tenant_id = "
                "%s AND card_id = %s::uuid AND literal = 'report.received'",
                T1, mine["card_id"])
            cited.append(payload["content_commitment"]["dek_ref"])
        self.assertNotEqual(
            cited[0], cited[1],
            "two strangers' reports share one encryption envelope: erasing "
            "one would erase the other, and the record links them")
        # …is its own card's, and the only one there
        for mine, dek_id in zip((a, b), cited):
            self.assertEqual(
                self._q("SELECT dek_id::text, person_ref FROM "
                        "spine.dek_registry WHERE tenant_id = %s AND "
                        "card_id = %s::uuid", T1, mine["card_id"]),
                [(dek_id, "anonymous")],
                "a report's envelope is not its own card's alone")

        # the reports rows hold no stand-in reference
        for mine in (a, b):
            self.assertEqual(
                self._q("SELECT reporter_ref FROM spine.reports WHERE "
                        "tenant_id = %s AND report_id = %s::uuid", T1,
                        mine["report_id"]), [(None,)])

        # each is sealed with the actor `anonymous`, which names no one
        self.assertEqual(fold_staging(self.conn, tenant_id=T1)["quarantined"],
                         0, "a staged row could not be sealed")
        for mine in (a, b):
            self.assertEqual(
                self._q("SELECT actor_type, actor_ref FROM spine.events "
                        "WHERE tenant_id = %s AND card_id = %s::uuid AND "
                        "literal = 'report.received'", T1, mine["card_id"]),
                [("human", "anonymous")],
                "a web report was sealed under someone")

        # an anchored contest on each, the same words, opens its own appeal
        x = self._contest(a, WRONG)
        y = self._contest(b, WRONG)
        for mine, got in ((a, x), (b, y)):
            self.assertEqual(got.status_code, 200, got.text)
            self.assertEqual(got.json()["disposition"], "appealed", got.text)
            self.assertEqual(got.json()["report_id"], mine["report_id"],
                             "a contest landed on another's report")
        self.assertNotEqual(x.json()["appeal_id"], y.json()["appeal_id"],
                            "one stranger's contest folded into the other's")
        for mine, got in ((a, x), (b, y)):
            [(_, card)] = self._staged(got.json()["appeal_id"],
                                       "appeal.opened")
            self.assertEqual(card, mine["card_id"],
                             "a contest opened on another's card")
            self.assertEqual(
                self._q("SELECT opened_by FROM spine.appeals WHERE "
                        "tenant_id = %s AND appeal_id = %s::uuid", T1,
                        got.json()["appeal_id"]),
                [(f"reporter-of:{mine['report_id']}",)])
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.appeals WHERE tenant_id = "
                    "%s", T1), [(2,)])
        # …and each receipt's page shows its own contest
        for mine in (a, b):
            status, texts, _ = self._shown(mine["receipt"])
            self.assertEqual(status, 200)
            self.assertEqual(texts[2], self._contested(appeals.HELD))


if __name__ == "__main__":
    unittest.main()
