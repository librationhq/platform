"""#736's attack, round one (cross-harness fallback review): a confession window the route admits but
the approval cannot seal.

The route takes any timezone-aware window in the future. `record_approval` now seals that window in
UTC (`expiry.astimezone(timezone.utc)`), and it does so inside C1b's approval transaction, after C1a
has already sealed the harmed audience, the write the confession path treats as the one it cannot take
back. A window whose UTC instant lies past 9999-12-31 (the last hour of 9999 anywhere west of UTC)
passes the route's checks, then raises `OverflowError` there: the seat that chose it gets a 500, and an
impact snapshot no notice will ever use stays sealed. The harmed person is not left untold (a retry
with an ordinary window confesses), so the defect waits, marked, under a condition nobody has said we
support.

Fictional data only: the living loop's seeded seats and members.
"""
import os
import shutil
import tempfile
import unittest

from fastapi.testclient import TestClient

from packages.spine import worker
from packages.spine.tests import db_util
from packages.spine.tests import test_living_loop as loop
from packages.spine.tests.local_tsa import _generate_local_tsa

A = loop.SEAT          # names the harm
B = loop.OTHER_SEAT    # chooses the window
T1 = loop.T1
#: 23:30 on the last day of 9999 at UTC-05:00 is 04:30 on 1 January 10000 in UTC.
WINDOW = "9999-12-31T23:30:00-05:00"


class ConfessionWindowPastYear9999(unittest.TestCase):
    _understanding = loop.LivingLoop._understanding
    _beat = loop.LivingLoop._beat
    _report = loop.LivingLoop._report
    _notice_of = loop.LivingLoop._notice_of
    _sign_in = loop.LivingLoop._sign_in
    _work_orders_of = loop.LivingLoop._work_orders_of
    _tuple_of = loop.LivingLoop._tuple_of
    _to_the_gate = loop.LivingLoop._to_the_gate
    _close_the_circuit = loop.LivingLoop._close_the_circuit

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)
        cls.tsa = tempfile.mkdtemp(prefix="libration-736-r1-tsa-")
        _generate_local_tsa(cls.tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": cls.tsa})
        cls.sign = staticmethod(sign)
        with open(os.path.join(cls.tsa, "ca.crt"), "rb") as f:
            cls.ca = f.read()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tsa, True)
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        self._close_the_circuit()

    def _signed_beat(self):
        out = worker.beat(self.conn, tenant_id=T1, adapter=loop.FakeWire(), sign=self.sign,
                          trusted_ca_pem=self.ca, now=loop.NOW)
        self.assertEqual(out["errors"], {})

    def _sealed(self, card, literal):
        return [e["event_id"] for e in self.client.get(
            f"/api/console/cards/{card}/ledger").json()["entries"] if e["literal"] == literal]

    def _corrected_card(self, text):
        card, notice = self._to_the_gate(text)
        self._signed_beat()
        self._sign_in(A)
        corrected = self.client.post(
            f"/api/console/cards/{card}/corrections",
            json={"reason": "the notice named the north stair, which was dark; a resident was sent down it",
                  "corrects_event_id": self._sealed(card, "notice.approved")[0],
                  "corrects_notice_id": notice, "harmed_recipients": [loop.OKAFOR]})
        self.assertEqual(corrected.status_code, 200, corrected.text)
        reopened = self.client.post(f"/api/console/cards/{card}/reopen",
                                    json={"reason": "the notice sent a resident to the dark stair"})
        self.assertEqual(reopened.status_code, 200, reopened.text)
        self._signed_beat()
        [correction] = self._sealed(card, "correction.issued")
        return card, correction

    def _written(self, card, correction):
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.impact_snapshots WHERE tenant_id = %s", (T1,))
            snapshots = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM spine.notices WHERE tenant_id = %s AND card_id = %s "
                        "AND correction_event_id = %s", (T1, card, correction))
            return {"impact_snapshots": snapshots, "confession_notices": cur.fetchone()[0]}

    @unittest.expectedFailure
    def test_a_window_past_9999_in_UTC_is_refused_before_the_seal(self):
        """EXPECTED_FAILURE: The confession route refuses with 422, before C1a seals the harmed audience, a window whose UTC instant lies past 9999-12-31; today record_approval's UTC conversion raises OverflowError after that seal, so the seat gets a 500 and an unused impact snapshot stays sealed.
        EXPECTED_FAILURE_PATH: packages/spine/api/console_api.py
        EXPECTED_FAILURE_PATH: packages/spine/notify/confession.py
        EXPECTED_FAILURE_PATH: packages/spine/notify/compose.py
        """
        from packages.spine.api.app import app
        card, correction = self._corrected_card("The stairway lights in Loop Hall went out (year 9999).")
        before = self._written(card, correction)
        seat = TestClient(app, raise_server_exceptions=False)
        signed_in = seat.post("/api/console/session/login", json={"handle": B, "password": loop.PW})
        self.assertEqual(signed_in.status_code, 200, signed_in.text)
        r = seat.post(f"/api/console/cards/{card}/confessions",
                      json={"correction_event_id": correction, "expiry": WINDOW})
        self.assertEqual((r.status_code, self._written(card, correction)), (422, before), r.text[:300])


if __name__ == "__main__":
    unittest.main()
