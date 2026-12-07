"""Zero-DB contract witnesses for issue #696: an appeal is answered ONLY
together with its sealed `appeal.answered` act by a named human seat.

RED-FIRST: before the cure in `escalation.py`, `paging.py`, and `appeal.py`:
  - `escalation` has no `sealed_appeal_answer_sql` / `appeal_unanswered_sql`
    predicate;
  - `read_stale_tasks`, `sweep_appeal_clocks`, `paging._appeal_arm`, and
    `paging._page` check only `a.state <> 'answered'`, so a bare row write
    (`UPDATE spine.appeals SET state = 'answered', ...`) drops her appeal
    from open clocks, stops escalation, and silences paging;
  - `appeal.answer_appeal` updates `spine.appeals` BEFORE staging
    `appeal.answered`;
  - `appeal.receipt` / `appeal.contests` / `appeal._said` crash with
    `AttributeError` when `state = 'answered'` has no matching staged
    `appeal.answered` payload (`answer is None`).

Every identity, campus and id here is fictional.
"""
from __future__ import annotations

import json
import unittest
from contextlib import nullcontext
from datetime import datetime, timezone
from unittest import mock

from packages.spine import appeal, escalation, paging

T1 = "00000000-0000-4000-8000-000000000001"
APPEAL_ID = "00000000-0000-4000-8000-000000000696"
CARD_ID = "00000000-0000-4000-8000-000000000697"
REPORT_ID = "00000000-0000-4000-8000-000000000698"
SEAT = "ops-lead"


class _RecordingCursor:
    def __init__(self, *, ones=None, alls=None):
        self.calls: list[tuple[str, object]] = []
        self._ones = list(ones or [])
        self._alls = list(alls or [])
        self.rowcount = 1

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql, params=None):
        self.calls.append((sql, params))

    def fetchone(self):
        return self._ones.pop(0) if self._ones else None

    def fetchall(self):
        return self._alls.pop(0) if self._alls else []


class _RecordingConn:
    def __init__(self, cur: _RecordingCursor):
        self._cur = cur

    def cursor(self):
        return self._cur

    def transaction(self):
        return nullcontext()


class SealedAppealAnswerContract(unittest.TestCase):
    """Contract and SQL-predicate witnesses that require no database."""

    def test_predicate_enforces_every_sealed_human_answer_binding(self):
        """`sealed_appeal_answer_sql` and `appeal_unanswered_sql` bind
        `state`, `answer_class`, `answered_by`, `spine.operators`,
        `spine.event_staging` (`tenant_id`, NULL-safe `card_id`, literal
        `appeal.answered`, string `appeal_id`, string `outcome`, human
        `_actor.type`, matching visible `_actor.ref`, visible `reason`,
        `record_expired` policy, and non-quarantined staging row)."""
        pred = escalation.sealed_appeal_answer_sql("a")
        unanswered = escalation.appeal_unanswered_sql("a")
        self.assertEqual(unanswered, f"(NOT {pred})")
        for needle in (
            "a.state = 'answered'",
            "a.answer_class IS NOT NULL",
            "a.answered_by IS NOT NULL",
            "spine.operators _ans_op",
            "_ans_op.tenant_id = a.tenant_id",
            "_ans_op.handle = a.answered_by",
            "spine.event_staging _ans",
            "_ans.tenant_id = a.tenant_id",
            "_ans.card_id IS NOT DISTINCT FROM a.card_id",
            "_ans.literal = 'appeal.answered'",
            "jsonb_typeof(_ans.payload->'appeal_id') = 'string'",
            "_ans.payload->>'appeal_id' = a.appeal_id::text",
            "jsonb_typeof(_ans.payload->'outcome') = 'string'",
            "_ans.payload->>'outcome' = a.answer_class",
            "jsonb_typeof(_ans.payload->'_actor') = 'object'",
            "_ans.payload->'_actor'->>'type' = 'human'",
            "jsonb_typeof(_ans.payload->'_actor'->'ref') = 'string'",
            "_ans.payload->'_actor'->>'ref' = a.answered_by",
            "spine.is_visible_text(_ans.payload->'_actor'->>'ref')",
            "jsonb_typeof(_ans.payload->'reason') = 'string'",
            "spine.is_visible_text(_ans.payload->>'reason')",
            "a.answer_class <> 'record_expired'",
            "spine.is_visible_text(_ans.payload->>'policy')",
            "spine.staging_quarantine _ans_q",
            "_ans_q.staging_row->>'staging_id' = _ans.staging_id::text",
        ):
            self.assertIn(needle, pred, f"predicate missing binding: {needle}")

    def test_answer_appeal_stages_sealed_act_BEFORE_marking_row_answered(self):
        """`appeal.answer_appeal` writes the sealed `appeal.answered` event
        into `spine.event_staging` BEFORE updating `spine.appeals` to
        `state = 'answered'`, inside the same transaction under the appeal's
        row lock."""
        now = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)
        cur = _RecordingCursor(ones=[
            ("1s",),                # _hold_cards: current_setting lock_timeout
            ("routed", SEAT, CARD_ID, True, now, SEAT),  # _locked
            (False,),               # _shield
            (False,),               # _contests
            (now,),                 # _stage_under_the_lock: clock_timestamp()
            (now,),                 # _stage_under_the_lock: INSERT RETURNING
            (CARD_ID,),             # UPDATE spine.appeals RETURNING card_id
        ])
        conn = _RecordingConn(cur)
        with mock.patch.object(appeal, "_settle",
                               return_value=(CARD_ID, True)), \
                mock.patch.object(appeal, "assert_session_tenant"):
            out = appeal.answer_appeal(
                conn, tenant_id=T1, appeal_id=APPEAL_ID, by=SEAT,
                outcome="covered",
                reason="Fictional: notice delivery verified.")
        self.assertEqual(out, {
            "appeal_id": APPEAL_ID, "outcome": "covered", "answered_by": SEAT,
        })
        sqls = [sql for sql, _ in cur.calls]
        stage_idx = next(
            i for i, s in enumerate(sqls)
            if "INSERT INTO spine.event_staging" in s)
        update_idx = next(
            i for i, s in enumerate(sqls)
            if "UPDATE spine.appeals SET state = 'answered'" in s)
        self.assertLess(
            stage_idx, update_idx,
            "appeal.answered must be staged BEFORE spine.appeals is marked "
            "answered inside the transaction")
        stage_params = cur.calls[stage_idx][1]
        self.assertEqual(stage_params[:3], (T1, CARD_ID, "appeal.answered"))
        payload = json.loads(stage_params[3])
        self.assertEqual(payload["appeal_id"], APPEAL_ID)
        self.assertEqual(payload["outcome"], "covered")
        self.assertEqual(payload["_actor"], {"type": "human", "ref": SEAT})

    def test_read_stale_tasks_uses_sealed_answer_predicate(self):
        """`escalation.read_stale_tasks` requires a sealed human answer to
        drop an escalated appeal from the seat's open clocks."""
        cur = _RecordingCursor(alls=[[], []])
        conn = _RecordingConn(cur)
        with mock.patch.object(escalation, "assert_session_tenant"):
            self.assertEqual(escalation.read_stale_tasks(conn, tenant_id=T1),
                             [])
        appeal_sql = cur.calls[1][0]
        self.assertIn(escalation.appeal_unanswered_sql("a"), appeal_sql)
        self.assertNotIn("a.state <> 'answered'", appeal_sql)

    def test_sweep_appeal_clocks_uses_sealed_answer_predicate_in_both_reads(self):
        """`escalation.sweep_appeal_clocks` checks the sealed-answer predicate
        both when selecting due appeals and in the `FOR SHARE OF a` re-check
        so a forged row update before clock expiry cannot silence escalation."""
        from decimal import Decimal
        cur = _RecordingCursor(
            ones=[
                (Decimal(240), 1),  # _appeal_clock_row
                (SEAT,),            # FOR SHARE OF a re-check
                (1,),               # INSERT/ON CONFLICT appeal_clocks
            ],
            alls=[[(APPEAL_ID, CARD_ID)]],
        )
        conn = _RecordingConn(cur)
        with mock.patch.object(escalation, "assert_session_tenant"):
            out = escalation.sweep_appeal_clocks(conn, tenant_id=T1)
        self.assertEqual(out, {"escalated": 1})
        due_sql = cur.calls[1][0]
        recheck_sql = cur.calls[2][0]
        pred = escalation.appeal_unanswered_sql("a")
        self.assertIn(pred, due_sql)
        self.assertNotIn("a.state <> 'answered'", due_sql)
        self.assertIn(pred, recheck_sql)
        self.assertIn("FOR SHARE OF a", recheck_sql)
        self.assertNotIn("state <> 'answered'", recheck_sql)

    def test_paging_appeal_arm_and_page_recheck_use_sealed_answer_predicate(self):
        """Both `paging._page` (for `appeal_unanswered`) and `_appeal_arm`
        require a sealed human answer before suppressing pages."""
        cur = _RecordingCursor(ones=[None])
        conn = _RecordingConn(cur)
        n = paging._page(
            conn, tenant_id=T1, subject_kind=escalation.APPEAL_KIND,
            subject_id=APPEAL_ID, card_id=CARD_ID, contact_ref=SEAT,
            channel="seam", ack_minutes=15,
            extra={"kind": escalation.APPEAL_KIND})
        self.assertEqual(n, 0)
        recheck_sql = cur.calls[0][0]
        pred = escalation.appeal_unanswered_sql("a")
        self.assertIn(pred, recheck_sql)
        self.assertIn("FOR SHARE OF a", recheck_sql)
        self.assertNotIn("state <> 'answered'", recheck_sql)

        # Also inspect `_appeal_arm` via `sweep_pages` in after-hours window.
        arm_cur = _RecordingCursor(
            ones=[
                ({"minutes": 15},),  # _ack_minutes
                (SEAT, "seam"),      # oncall_contacts
            ],
            alls=[
                [],  # stale pages
                [],  # high_need
                [],  # no_shield_seat records
                [],  # escalation_tasks
                [],  # appeal_clocks (_appeal_arm)
                [],  # record_requests
                [],  # staging_quarantine
            ],
        )
        arm_conn = _RecordingConn(arm_cur)
        with mock.patch.object(paging, "assert_session_tenant"), \
                mock.patch.object(paging, "anyone_can_read", return_value=[]):
            paging.sweep_pages(
                arm_conn, tenant_id=T1,
                window_at=lambda _now: "after_hours")
        appeal_arm_sqls = [
            sql for sql, _ in arm_cur.calls
            if "FROM spine.appeal_clocks k" in sql]
        self.assertEqual(len(appeal_arm_sqls), 1)
        self.assertIn(pred, appeal_arm_sqls[0])
        self.assertNotIn("a.state <> 'answered'", appeal_arm_sqls[0])

    def test_member_receipt_and_contests_require_sealed_answer_and_never_crash(self):
        """A bare unsealed row write never crashes `appeal._said` with
        `AttributeError` and both `appeal.receipt` and `appeal.contests`
        require a valid, non-quarantined sealed human `appeal.answered`."""
        # Direct defense-in-depth on `_said` when answer payload is missing.
        self.assertEqual(appeal._said(SEAT, "covered", None), appeal.HELD)
        self.assertEqual(appeal._said(None, "covered", None), appeal.UNHELD)
        self.assertEqual(
            appeal._said(SEAT, "record_expired", {"policy": "90-day-retention"}),
            f"{appeal.HELD} Answered: the record has expired under "
            f"90-day-retention. {appeal.WHY_NOT['record_expired']}")

        # `receipt()` SQL joins via `_sealed_answer_row_sql` and guards outcome.
        rcur = _RecordingCursor(ones=[(SEAT, None, None)])
        self.assertEqual(
            appeal.receipt(rcur, tenant_id=T1, appeal_id=APPEAL_ID),
            appeal.HELD)
        rsql = rcur.calls[0][0]
        self.assertIn(escalation._sealed_answer_row_sql("a", "s"), rsql)
        self.assertIn("spine.operators _ans_op", rsql)

        # `contests()` SQL joins via `_sealed_answer_row_sql` and guards outcome.
        now = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)
        ccur = _RecordingCursor(alls=[[(SEAT, None, None, None, now)]])
        self.assertEqual(
            appeal.contests(ccur, tenant_id=T1, report_id=REPORT_ID),
            (appeal.HELD,))
        csql = ccur.calls[0][0]
        self.assertIn(escalation._sealed_answer_row_sql("a", "s"), csql)
        self.assertIn("spine.operators _ans_op", csql)


if __name__ == "__main__":
    unittest.main()
