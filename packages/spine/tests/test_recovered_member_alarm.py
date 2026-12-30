"""A recovered alarm still contests the report named by the member's receipt."""
from datetime import datetime
from unittest import mock

from packages.spine import appeal
from packages.spine.intake import damper, worker
from packages.spine.tests import test_appeal_holder_answers as campus


T = campus.T1
ALARM = "There is smoke in the east stairwell."
# The original report fills the window. Keep it there without racing a minute.
FULL = {"unverified_per_window": 1, "window_seconds": 3600}


class _AlarmCampus(campus._Campus):
    def _waiting(self):
        [(report, queued, sent, priority)] = self._q(
            "SELECT contested_report_id::text, enqueued_at, "
            "(payload->'provenance'->>'time')::timestamptz, priority "
            "FROM spine.intake_overflow WHERE tenant_id=%s AND drained_at IS NULL", T)
        self.assertEqual(priority, "tripwire_lexicon")
        return report, queued, sent

    def _fail_open(self):
        # Leave the real worker to transfer the entry to quarantine.
        with mock.patch.object(appeal, "open_appeal", side_effect=appeal.NotYours) as fault:
            self.assertEqual(worker.drain_tick(self.conn, tenant_id=T)["drained"], 0)
            self.assertEqual(fault.call_count, 1)
        listed = self._as(campus.OKAFOR, "GET", "/api/console/quarantine")
        self.assertEqual(listed.status_code, 200)
        [entry] = listed.json()["quarantined"]
        return entry["quarantine_id"]

    def _restore(self, qid, seat, why, expected):
        reply = self._as(seat, "POST", f"/api/console/quarantine/{qid}/readmit",
                         {"reason": why})
        self.assertEqual(reply.status_code, 200)
        result = reply.json()
        self.assertEqual(result["disposition"], expected)
        return result, (datetime.fromisoformat(result["readmitted_at"]), seat, why)

    def _history(self):
        # The open list hides signed rows even while they still hold the words.
        return {qid: ((stamp, seat, why), words) for qid, stamp, seat, why, words in self._q(
            "SELECT quarantine_id::text, reconciled_at, reconciled_by, reconciled_reason, "
            "position(%s in staging_row::text)>0 FROM spine.staging_quarantine "
            "WHERE tenant_id=%s", ALARM, T)}

    def _queued_alarm(self):
        mine = self._report("north-gate")
        card, report = mine["card_id"], mine["report_id"]
        self._not_campus(campus.DEAN, card)
        with mock.patch.dict(damper.ADMISSION, FULL):
            filed = self.client.post("/api/reports", json={
                "content_text": ALARM, "appeal": {"receipt": mine["receipt"]}})
        self.assertEqual(filed.status_code, 200)
        self.assertEqual(filed.json()["disposition"], "queued")
        original, queued_at, sent = self._waiting()
        self.assertEqual(original, report)
        return mine, queued_at, sent


class RecoveredMemberAlarm(_AlarmCampus):
    def test_two_failed_openings_keep_one_challenge_and_release_both_copies(self):
        mine, queued_at, sent = self._queued_alarm()
        report = mine["report_id"]
        first = self._fail_open()
        with mock.patch.dict(damper.ADMISSION, FULL):
            _, signed = self._restore(first, campus.OKAFOR, "The intake fault cleared.",
                                      "overflowed")
        waiting = self._waiting()
        self.assertEqual(waiting[0], report, "staff recovery lost the contested report")
        self.assertEqual(waiting[1:], (queued_at, sent), "recovery restarted the wait")
        self.assertEqual(self._history(), {first: (signed, True)})

        # Observe the worker's admission inside its transaction, then undo it.
        before = self._written()
        with self.conn.transaction(force_rollback=True):
            [trial] = damper.drain_overflow(self.conn, tenant_id=T,
                                            source_channel="member_web", limit=1)
            self.assertTrue(trial.get("emergency"))
            with self.subTest(landing="worker"):
                self.assertEqual(self._history(), {first: (signed, False)},
                                 "the worker left the words in the signed copy")
        self.assertEqual(self._written(), before, "the tentative appeal survived rollback")
        self.assertEqual(self._waiting(), waiting)
        self.assertEqual(self._history(), {first: (signed, True)})

        # Another failed opening makes a second copy. This time there is room.
        second = self._fail_open()
        self.assertNotEqual(first, second)
        self.assertEqual(self._history(), {first: (signed, True),
                                           second: ((None, None, None), True)})
        landed, retried = self._restore(second, campus.DEAN, "The retry fault cleared.",
                                        "admitted")
        cleared = {first: (signed, False), second: (retried, False)}
        self.assertEqual(self._history(), cleared,
                         "direct admission must clear both copies and keep both decisions")

        listed = self._as(campus.OKAFOR, "GET", "/api/console/appeals")
        self.assertEqual(listed.status_code, 200)
        [item] = listed.json()["appeals"]
        aid, concern = item["appeal_id"], item["concerns"]
        self.assertEqual(item["held_by"], campus.OKAFOR)
        self.assertEqual(concern["report_id"], report)
        self.assertEqual(concern["description"], ALARM)
        self.assertEqual(concern["emergency"]["report_id"], landed["report_id"])
        self.assertEqual(self._q("SELECT started_at FROM spine.appeal_clocks "
                                 "WHERE tenant_id=%s AND appeal_id=%s", T, aid), [(sent,)])
        emergencies = self._q(
            "SELECT r.report_id::text, c.overlay FROM spine.reports r "
            "JOIN spine.cards c USING (tenant_id, card_id) WHERE r.tenant_id=%s "
            "AND r.provenance->'contest'->>'report_id'=%s", T, report)
        self.assertEqual(emergencies, [(landed["report_id"], "engaged")])

        outcome = appeal.HANDLING_STANDS
        answer = self._answer(campus.OKAFOR, aid, outcome)
        self.assertEqual(answer.status_code, 200)
        self.assertEqual(self._fold()["quarantined"], 0)
        self.assertTrue(appeal.OUTCOME_WORDS[outcome] in self._her_page(mine["receipt"]),
                        "the answer never reached the original receipt")
        self.assertEqual(self._history(), cleared)


class AlarmAfterMaintenance(_AlarmCampus):
    def test_second_return_keeps_the_first_enqueue_after_both_done_rows_are_removed(self):
        mine, queued_at, sent = self._queued_alarm()
        [(original,)] = self._q("SELECT overflow_id::text FROM spine.intake_overflow "
                                "WHERE tenant_id=%s AND drained_at IS NULL", T)
        first = self._fail_open()
        self.assertEqual(self._fold()["quarantined"], 0)
        with mock.patch.dict(damper.ADMISSION, FULL):
            returned, signed = self._restore(first, campus.OKAFOR, "Intake recovered.",
                                            "overflowed")
        retry = returned["overflow_id"]
        self.assertGreater(signed[0], queued_at)
        second = self._fail_open()

        # Ruling 172 maintenance removes both finished rows. They carried
        # the same wait, but the pending throttle dates the human return.
        removed = self._q(
            "DELETE FROM spine.intake_overflow WHERE tenant_id=%s AND drained_at IS NOT NULL "
            "AND overflow_id IN (%s,%s) RETURNING overflow_id::text, enqueued_at",
            T, original, retry)
        self.assertCountEqual(removed, [(original, queued_at), (retry, queued_at)])
        throttles = [(r["overflow_id"], r["sealed"], datetime.fromisoformat(r["throttled_at"]))
                     for r in damper.read_throttle_log(self.conn, tenant_id=T)]
        self.assertCountEqual(throttles, [(original, True, queued_at), (retry, False, signed[0])])

        with mock.patch.dict(damper.ADMISSION, FULL):
            _, retried = self._restore(second, campus.DEAN, "Retry cleared.", "overflowed")
        self.assertEqual(self._waiting(), (mine["report_id"], queued_at, sent),
                         "the second return restarted the original wait")
        self.assertEqual(self._history(), {first: (signed, True), second: (retried, True)})
        self.assertEqual(worker.drain_tick(self.conn, tenant_id=T)["drained"], 1)
        self.assertEqual(self._history(), {first: (signed, False), second: (retried, False)})
        self.assertTrue(campus.HELD in self._her_page(mine["receipt"]),
                        "the recovered contest never reached the original receipt")
