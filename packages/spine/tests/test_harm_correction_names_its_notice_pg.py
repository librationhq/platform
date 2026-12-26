"""Harmed people are named against an approved notice, or not taken (ruling 265).

The apology is sealed against the snapshot a named human approved with the
notice that harmed. A correction naming a notice nobody approved can never be
confessed, and its `awaiting_confession` hold has no other end, so the card
never closes. Every human act is a route and every machine act a beat, on the
real schema. Fictional data only.
"""
from __future__ import annotations

import shutil
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from packages.spine import worker
from packages.spine.tests import db_util
from packages.spine.tests import test_living_loop as loop
from packages.spine.tests.local_tsa import _generate_local_tsa


class HarmCorrectionNamesAnApprovedNotice(unittest.TestCase):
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
        cls.addClassCleanup(db_util.stop_db)
        loop.prepare_living_campus(cls)
        cls.addClassCleanup(cls.conn.close)
        tsa = tempfile.mkdtemp(prefix="libration-harm-notice-tsa-")
        cls.addClassCleanup(shutil.rmtree, tsa, True)
        _generate_local_tsa(tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
        cls.sign = staticmethod(sign)
        cls.ca = (Path(tsa) / "ca.crt").read_bytes()

    def setUp(self):
        self._close_the_circuit()

    def _signed_beat(self):
        out = worker.beat(self.conn, tenant_id=loop.T1,
                          adapter=loop.FakeWire(), sign=self.sign,
                          trusted_ca_pem=self.ca, now=loop.NOW)
        self.assertEqual(out["errors"], {})

    def _sealed(self, card, literal):
        return [e["event_id"] for e in self.client.get(
            f"/api/console/cards/{card}/ledger").json()["entries"]
            if e["literal"] == literal]

    def _drafted(self, text):
        """A reported card whose notice is drafted and signed by nobody."""
        card = self._report(text)
        self.assertEqual(self._beat(wire=loop.FakeWire())["errors"], {})
        self._signed_beat()
        self._sign_in()
        notice, state = self._notice_of(card)
        self.assertIn(state, ("draft", "pending_approval"))
        return card, notice

    def _an_event(self, card):
        return self.client.get(f"/api/console/cards/{card}/ledger").json()[
            "entries"][0]["event_id"]

    def _correct(self, card, **body):
        return self.client.post(f"/api/console/cards/{card}/corrections", json={
            "reason": "the notice named the wrong stair",
            "corrects_event_id": self._an_event(card), **body})

    def _staged(self, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "tenant_id = %s AND card_id = %s AND "
                        "literal = 'correction.issued'", (loop.T1, card))
            return cur.fetchone()[0]

    def _refused_and_free(self, card, notice):
        r = self._correct(card, corrects_notice_id=notice,
                          harmed_recipients=[loop.OKAFOR])
        self.assertEqual(r.status_code, 409,
                         "a harm correction no confession can be sealed "
                         f"against was taken: {r.text}")
        self.assertIn("approved notice", r.json()["detail"])
        self.assertNotIn(loop.OKAFOR, r.text, "the refusal repeats a person")
        self.assertEqual(self._staged(card), 0)
        self.assertEqual(self.client.get(
            f"/api/console/cards/{card}/holds").json()["correction_holds"], [])

    def test_a_notice_nobody_signed_is_refused(self):
        card, draft = self._drafted("The north stair of Loop Hall is dark (a).")
        self._refused_and_free(card, draft)

    def test_a_notice_recalled_before_it_flew_is_refused(self):
        card, notice = self._drafted(
            "The north stair of Loop Hall is dark (b).")
        digest = next(n["rendering_hash"] for n in self.client.get(
            f"/api/console/cards/{card}/notices").json()["notices"]
            if n["notice_id"] == notice)
        for act, body in (("approve", {"reason": "the hall must be told",
                                       "rendering_hash": digest}),
                          ("withdraw", {"reason": "it names the wrong stair"})):
            r = self.client.post(f"/api/console/notices/{notice}/{act}",
                                 json=body)
            self.assertEqual(r.status_code, 200, r.text)
        self._refused_and_free(card, notice)

    def test_another_cards_notice_is_the_flat_miss(self):
        card, _ = self._drafted("The north stair of Loop Hall is dark (c).")
        _, elsewhere = self._drafted("The south stair of Loop Hall is dark (d).")
        r = self._correct(card, corrects_notice_id=elsewhere,
                          harmed_recipients=[loop.OKAFOR])
        self.assertEqual(r.status_code, 404, r.text)
        self.assertEqual(self._staged(card), 0)

    def test_a_correction_that_harmed_nobody_may_name_a_draft_or_nothing(self):
        card, draft = self._drafted("The north stair of Loop Hall is dark (e).")
        for body in ({}, {"corrects_notice_id": draft}):
            r = self._correct(card, **body)
            self.assertEqual((r.status_code, r.json().get("harm_correction")),
                             (200, False), r.text)
        self.assertEqual(self._staged(card), 2)

    def test_the_approved_notice_is_taken_and_its_apology_is_sealed(self):
        card, notice = self._to_the_gate(
            "The north stair of Loop Hall is dark (f).")
        self._signed_beat()
        self._sign_in()
        r = self._correct(card, corrects_notice_id=notice,
                          harmed_recipients=[loop.OKAFOR])
        self.assertEqual((r.status_code, r.json().get("harm_correction")),
                         (200, True), r.text)
        reopened = self.client.post(
            f"/api/console/cards/{card}/reopen",
            json={"reason": "the notice sent a resident to the dark stair"})
        self.assertEqual(reopened.status_code, 200, reopened.text)
        self._signed_beat()
        [correction] = self._sealed(card, "correction.issued")
        confessed = self.client.post(
            f"/api/console/cards/{card}/confessions",
            json={"correction_event_id": correction,
                  "expiry": (datetime.now(timezone.utc)
                             + timedelta(days=2)).isoformat()})
        self.assertEqual(confessed.status_code, 200, confessed.text)


if __name__ == "__main__":
    unittest.main()
