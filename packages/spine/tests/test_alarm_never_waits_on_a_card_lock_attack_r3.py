"""The attack on issue 690's cure, round three (pull request head
`8cbd74ad`): one OPEN finding, a documented expected failure that names what
it waits for.

OPEN: her 911 page through the form on her receipt page waits for her card's
holder. Her first alarm through the form held her card and sealed the
deflection she was shown (`api/app.py`, `_seal_deflection`, which moves the
card to `contact_attempted`). She is still in danger and sends the same words
again through the same form. A second session holds her card's row FOR
UPDATE (the handoff sweep's own lock, held across its call to the provider
that pages the on-call). Her repeat folds into her first alarm without the
card's lock and commits (this change's part). The door then seals the render
again (`_seal_deflection`): `SELECT ... FOR UPDATE OF c` on her card, with no
bound, though the deflection is already sealed and nothing is left to write.
Her page, the one that tells her to call 911, is returned only when the
holder lets go. Main waits too, earlier (at `open_appeal`'s locked read, with
both campus locks held), so this change does not bring it, and it does not
touch `api/app.py`: OPEN. The description names it as a limit and the
Side-Kick's audit of round two as its finding 2; no test pinned it, so main
would not show the day it is cured.

Entries are public: her report, her alarms through `POST /r/{receipt}`, as a
browser posts the form. The state is held open by a session holding her
card's row, never by a sleep. Fictional campus and identities only.
"""
import os
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake import damper  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_alarm_never_waits_on_a_card_lock as cure  # noqa: E402
from packages.spine.tests import test_repeat_alarm_holds as made  # noqa: E402

ONCALL = made.ONCALL


class CureAttackRoundThree(unittest.TestCase):
    """One class database (`start_db`); #669's helpers, borrowed by name so
    none of their tests runs twice."""

    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": db_util.TENANT,
            "SPINE_SESSION_SECRET": "test-session-secret",
        })
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.client = made._client()
        cls.addClassCleanup(cls.client.close)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (db_util.TENANT,))
        cls.conn.execute(
            "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
            "VALUES (%s, %s)", (db_util.TENANT, ONCALL))

    def setUp(self):
        self.client.cookies.clear()
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))

    _rows = made.RepeatAlarmHolds._rows
    _card = made.RepeatAlarmHolds._card
    _appeals = made.RepeatAlarmHolds._appeals
    _report = made.RepeatAlarmHolds._report
    _burst_live = made.RepeatAlarmHolds._burst_live

    def _form(self, client, receipt, words):
        """Her words through the form on her receipt page, as a browser
        posts it."""
        return client.post(f"/r/{receipt}", data={"why": words})

    def _seals(self, card_id):
        [(seals,)] = self._rows(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'redirect.deflection_sealed'",
            db_util.TENANT, card_id)
        return seals

    @unittest.expectedFailure
    def test_OPEN_her_911_page_through_her_receipt_form_never_waits_for_her_card_s_holder(self):
        """OPEN (attack on issue 690's cure, round three). Her first alarm
        through the form on her receipt page holds her card and seals the
        deflection her page showed (`contact_attempted`, one seal). She sends
        the same words again through the same form while a second session
        holds her card's row FOR UPDATE (the handoff sweep's lock across its
        provider call). Her repeat folds and commits without the card's lock
        (this change); the door then asks for her card FOR UPDATE to seal a
        render that is already sealed (`_seal_deflection`, no bound), so the
        page that tells her to call 911 waits for the holder. Main waits the
        same, earlier. Issue 690: "A person who sends an alarm gets her
        reply, and its 911 line, at once".
        EXPECTED_FAILURE: #690, the next change in `api/app.py`: her emergency page through the form on her receipt page (`POST /r/{receipt}`) is returned while another session holds her card's row; `_seal_deflection` no longer waits without a bound for that row before her page is sent
        EXPECTED_FAILURE_PATH: packages/spine/api/app.py
        """
        from packages.spine.api import receipt_door
        report, tag = self._report()
        alarm = made._alarm(tag)
        hers = made._client()
        self.addCleanup(hers.close)
        first = self._form(hers, report["receipt"], alarm)
        self.assertEqual((first.status_code, first.text),
                         (200, receipt_door.deflection_page(queued=False)),
                         "fixture: her first alarm through the form was not "
                         "shown the deflection")
        self.assertEqual(self._card(report["card_id"]),
                         ("contact_attempted", "received"),
                         "fixture: her first alarm through the form did not "
                         "hold her card and seal its render")
        self.assertEqual(self._seals(report["card_id"]), 1)
        [contest] = self._appeals(report["report_id"])
        self._burst_live(report["report_id"], alarm)
        holder = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(holder.close)
        holder.execute("SELECT set_config('app.tenant_id', %s, false)",
                       (db_util.TENANT,))
        with holder.transaction():
            # the sweep's own lock on her card (`handoff._rows`)
            holder.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                           "AND card_id = %s FOR UPDATE",
                           (db_util.TENANT, report["card_id"]))
            th, bh = made._run(
                lambda: self._form(hers, report["receipt"], alarm))
            her_waited = cure._wait_or_done(self.conn, 1, th)
            folded = self._appeals(report["report_id"])
            held_back = th.is_alive()
        page = made._result(self, th, bh)
        self.assertEqual((page.status_code, page.text),
                         (200, receipt_door.deflection_page(queued=False)))
        self.assertEqual(folded, [contest],
                         "fixture: her repeat did not fold into her first "
                         "alarm while the row was held")
        self.assertEqual(self._seals(report["card_id"]), 1)
        self.assertEqual(
            (her_waited, held_back), (False, False),
            "her 911 page through the form on her receipt page waited for "
            "the session holding her card's row, after her repeat had "
            "folded and committed")


if __name__ == "__main__":
    unittest.main()
