"""A dead-lettered appeal, re-admitted by a seat, is opened as that appeal.

Past the web door's cap an appeal waits in `spine.intake_overflow` with an
`appeal` key in its payload. A drain that cannot open it files the row in
`spine.staging_quarantine`, and a seat may re-admit it
(`POST /api/console/quarantine/{id}/readmit`). Filed as a report instead, a
new report and card are made of the member's words, the row is marked handled,
its copy is cut, and nobody ever reviews what she contested.

The ways this can fail, each with its witness:
  1. a report is made of an appeal's words, or the appeal loses its words, its
     identity, its report or the moment the door received it (the two opened);
  2. it jumps a full window, or is lost there (ruling C4-3, the overflowed);
  3. an appeal that cannot be opened is marked handled (the refused);
  4. a second re-admission opens a second appeal (the unanchored);
  5. the seat that put it back is read as a seat she contests, so a one-seat
     campus has nobody to answer her next one (the anchored);
  6. her words are cut from the copy though no appeal holds them (the folded);
  7. a re-admitted REPORT stops becoming a report (the control).

Driven through the HTTP doors as the restricted `spine_app` role; the owner's
connection is the reader and the fixtures. Fictional campus and identities
only (`example.edu`, `555-01xx`).
"""
from __future__ import annotations

import os
import pathlib
import sys
import unittest
from datetime import datetime
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import appeal  # noqa: E402
from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_appeal_holder_answers as base  # noqa: E402

T1, OPS, OKAFOR = base.T1, base.OPS, base.OKAFOR
ALARM = "There is smoke in the fictional Loop Hall {} stairwell right now."


class ReadmittedAppeal(base._Campus):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        app_dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
        env = mock.patch.dict(os.environ, {"SPINE_DATABASE_URL": app_dsn})
        env.start()
        cls.addClassCleanup(env.stop)
        cls.app = psycopg.connect(app_dsn, autocommit=True)
        cls.addClassCleanup(cls.app.close)
        cls.app.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))

    # ── fixtures ─────────────────────────────────────────────────────────
    def _queue(self, body):
        """Her submission through the public door while the window is full.
        Returns (overflow_id, payload)."""
        self.client.cookies.clear()
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            r = self.client.post("/api/reports", json=body)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "queued", r.text)
        [row] = self._q(
            "SELECT overflow_id::text, payload FROM spine.intake_overflow "
            "WHERE tenant_id = %s AND drained_at IS NULL", T1)
        return row

    def _drain(self):
        return damper.drain_overflow(self.app, tenant_id=T1,
                                     source_channel="member_web")

    def _dead_letter(self, body, organ="packages.spine.appeal.open_appeal"):
        """Queued, then dead-lettered by the drain's own writer: only the
        failure of the organ that lands the row is the fixture's. Returns
        (quarantine_id, payload)."""
        overflow_id, payload = self._queue(body)
        with mock.patch(organ, side_effect=ValueError("the fixture's")):
            self.assertEqual(self._drain(), [])
        return self._quarantined(overflow_id), payload

    def _quarantined(self, overflow_id):
        [(qid,)] = self._q(
            "SELECT quarantine_id::text FROM spine.staging_quarantine WHERE "
            "tenant_id = %s AND staging_row->>'overflow_id' = %s "
            "AND reconciled_at IS NULL", T1, overflow_id)
        return qid

    def _readmit(self, qid, seat=OKAFOR):
        return self._as(seat, "POST", f"/api/console/quarantine/{qid}/readmit",
                        {"reason": "Fictional: the drain's fault is cured."})

    def _copy(self, qid):
        """(staging_row, is it still open)"""
        [row] = self._q(
            "SELECT staging_row, reconciled_at IS NULL FROM "
            "spine.staging_quarantine WHERE quarantine_id = %s", qid)
        return row

    def _made_of(self, words):
        """(reports, appeals) holding these words."""
        [(reports,)] = self._q(
            "SELECT count(*) FROM spine.reports WHERE tenant_id = %s AND "
            "content_text = %s", T1, words)
        appeals = self._q(
            "SELECT appeal_id::text, card_id::text, opened_by, concerns "
            "FROM spine.appeals WHERE tenant_id = %s AND "
            "COALESCE(concerns->'uncovered_claim'->>'description', "
            "concerns->>'description') = %s", T1, words)
        return reports, appeals

    def _assert_received_at(self, appeal_id, payload):
        """Her clock and her sealed act keep the moment the door took her."""
        received = payload["provenance"]["time"]
        [(opened,)] = self._staged(appeal_id, "appeal.opened")
        self.assertEqual(opened["provenance"]["time"], received)
        [(started,)] = self._q("SELECT started_at FROM spine.appeal_clocks "
                               "WHERE appeal_id = %s", appeal_id)
        self.assertEqual(started, datetime.fromisoformat(received))

    def _assert_sealed(self, qid, card_id, appeal_id, seat=OKAFOR):
        """One reversal, sealed on the appeal's card, naming the appeal and
        no report."""
        self._fold()
        sealed = self._q(
            "SELECT card_id::text, actor_type, actor_ref, "
            "payload->>'appeal_id', payload ? 'report_id' FROM spine.events "
            "WHERE literal = 'quarantine.readmitted' AND "
            "payload->>'quarantine_id' = %s", qid)
        self.assertEqual(sealed, [(card_id, "human", seat, appeal_id, False)])

    # ── the witnesses ────────────────────────────────────────────────────
    def test_an_UNANCHORED_appeal_is_opened_as_itself_and_only_once(self):
        """RED on the old code: one report and no appeal hold her words."""
        self._on_call(OPS)
        words = "Nobody told me the fictional Readmit Annex was shut."
        qid, payload = self._dead_letter({
            "reporter_ref": "readmit-bare@example.edu", "content_text": words,
            "appeal": {"where": "Readmit Annex", "when": "Tuesday"}})

        r = self._readmit(qid)
        self.assertEqual(r.status_code, 200, r.text)
        reports, appeals = self._made_of(words)
        self.assertEqual((reports, len(appeals)), (0, 1),
                         "(reports, appeals) made of an appeal's words")
        [(appeal_id, card_id, opened_by, concerns)] = appeals
        self.assertEqual(opened_by, "readmit-bare@example.edu")
        self.assertEqual(concerns, {"uncovered_claim": {
            "description": words, "where": "Readmit Annex",
            "when": "Tuesday"}})
        self.assertEqual(self._row(appeal_id)[:2], ("routed", OPS),
                         "no named human holds it")
        self._assert_received_at(appeal_id, payload)
        self.assertEqual(
            {k: v for k, v in r.json().items() if k != "readmitted_at"},
            {"quarantine_id": qid, "readmitted_by": OKAFOR,
             "disposition": "appealed", "appeal_id": appeal_id})
        copy, still_open = self._copy(qid)
        self.assertFalse(still_open)
        self.assertEqual(copy["payload"], {"source_channel": "member_web"},
                         "the copy keeps what her appeal now holds")
        self._assert_sealed(qid, card_id, appeal_id)

        again = self._readmit(qid, OPS)
        self.assertEqual(again.status_code, 409, again.text)
        self.assertEqual(self._made_of(words), (0, appeals))

    def test_an_ANCHORED_alarm_is_opened_on_the_report_it_contests(self):
        """RED on the old code: a new report on a new card, with no reporter,
        and her report's page shows no contest. The seat that put it back
        stays free to take her next one."""
        self._on_call(OPS)
        mine = self._report("readmit-anchored")
        words = ALARM.format("west")
        self.assertTrue(tripwire_hit(words))
        qid, payload = self._dead_letter({
            "content_text": words, "appeal": {"receipt": mine["receipt"]}})
        self.assertIsNone(payload["reporter_ref"])

        r = self._readmit(qid)
        self.assertEqual(r.status_code, 200, r.text)
        reports, appeals = self._made_of(words)
        self.assertEqual((reports, len(appeals)), (0, 1),
                         "(reports, appeals) made of an appeal's words")
        [(appeal_id, card_id, opened_by, concerns)] = appeals
        self.assertEqual(card_id, mine["card_id"])
        self.assertEqual(opened_by, f"reporter-of:{mine['report_id']}")
        self.assertEqual(concerns, {"report_id": mine["report_id"],
                                    "description": words})
        self._assert_received_at(appeal_id, payload)
        self.assertEqual(
            self._q("SELECT overlay FROM spine.cards WHERE card_id = %s",
                    card_id), [("engaged",)], "her emergency holds no card")
        self.assertIn(base.HELD, self._her_page(mine["receipt"]))
        self.assertEqual(sorted(r.json()), [
            "appeal_id", "disposition", "quarantine_id", "readmitted_at",
            "readmitted_by"], "the answer names more than the appeal")
        self._assert_sealed(qid, card_id, appeal_id)

        # a calm contest now folds into it, and the seat may take the next
        self.assertEqual(self._contest(mine)["appeal_id"], appeal_id)
        self.client.cookies.clear()
        r = self.client.post("/api/reports", json={
            "content_text": ALARM.format("east"),
            "appeal": {"receipt": mine["receipt"]}})
        self.assertNotEqual(r.json()["appeal_id"], appeal_id, r.text)
        took = self._take(OKAFOR, r.json()["appeal_id"])
        self.assertEqual(took.status_code, 200, took.text)

    def test_into_a_FULL_window_it_waits_as_an_appeal_and_the_drain_opens_it(
            self):
        """RED on the old code: the queue holds her words as a report."""
        words = "Nobody told me the fictional Full Annex was shut."
        qid, payload = self._dead_letter({
            "reporter_ref": "readmit-full@example.edu", "content_text": words,
            "appeal": {"where": "Full Annex", "when": "Monday"}})
        before, _ = self._copy(qid)
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            r = self._readmit(qid)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "overflowed", r.text)
        self.assertEqual(self._made_of(words), (0, []))
        self.assertEqual(
            self._q("SELECT payload FROM spine.intake_overflow WHERE "
                    "overflow_id = %s", r.json()["overflow_id"]),
            [(payload,)], "it does not wait as the appeal it is")
        self.assertEqual(self._copy(qid), (before, False),
                         "the copy was cut before any appeal held her words")

        self.assertEqual(len(self._drain()), 1)
        reports, appeals = self._made_of(words)
        self.assertEqual((reports, len(appeals)), (0, 1))
        self._assert_received_at(appeals[0][0], payload)

    def test_what_cannot_be_opened_is_REFUSED_and_stays_open(self):
        """RED on the old code: 200, and the row is marked handled. The cause
        is the real one that dead-letters an anchored appeal: her receipt
        names no report of a fictional campus when the queue drains."""
        mine = self._report("readmit-refused")
        words = ALARM.format("north")
        overflow_id, _ = self._queue({
            "content_text": words, "appeal": {"receipt": mine["receipt"]}})
        flag = ("UPDATE spine.tenants SET synthetic = %s WHERE tenant_id = %s")
        self.addCleanup(self._q, flag, True, T1)
        self._q(flag, False, T1)
        self.assertEqual(self._drain(), [])
        qid = self._quarantined(overflow_id)
        copy, before = self._copy(qid), self._written()

        r = self._readmit(qid)
        self.assertEqual(r.status_code, 409, r.text)
        self.assertEqual(self._copy(qid), copy, "a refusal moved the row")
        self.assertTrue(copy[1])
        self.assertEqual(self._written(), before, "a refusal wrote")
        self.assertEqual(self._made_of(words), (0, []))

        self._q(flag, True, T1)
        r = self._readmit(qid)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(len(self._made_of(words)[1]), 1,
                         "once the cause is cured it does not open")

    def test_FOLDED_into_her_open_appeal_the_copy_keeps_her_words(self):
        """RED on the old code: a report. As at the door, one identity has one
        open appeal; it holds none of these words, so the copy keeps them."""
        ref = "readmit-fold@example.edu"
        words = "Nobody told me the fictional Fold Annex was shut."
        qid, _ = self._dead_letter({
            "reporter_ref": ref, "content_text": words,
            "appeal": {"where": "Fold Annex", "when": "Monday"}})
        self.client.cookies.clear()
        r = self.client.post("/api/reports", json={
            "reporter_ref": ref, "content_text": "Nor about the lift there.",
            "appeal": {"where": "Fold Annex", "when": "Friday"}})
        open_one = r.json()["appeal_id"]
        before, _ = self._copy(qid)
        r = self._readmit(qid)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json().get("appeal_id"), open_one, r.text)
        self.assertEqual(self._made_of(words), (0, []))
        self.assertEqual(self._copy(qid), (before, False),
                         "the only copy of her words was cut")

    def test_CONTROL_a_dead_lettered_REPORT_still_becomes_a_report(self):
        """GREEN on the old code and the new."""
        words = "The fictional Loop Hall control handrail is loose."
        qid, _ = self._dead_letter(
            {"reporter_ref": "readmit-report@example.edu",
             "content_text": words},
            organ="packages.spine.intake.damper.intake_report")
        r = self._readmit(qid)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        self.assertEqual(self._made_of(words), (1, []))


if __name__ == "__main__":
    unittest.main()
