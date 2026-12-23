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
import pathlib
import re
import unittest
from contextlib import nullcontext
from datetime import datetime, timezone
from unittest import mock

from packages.spine import appeal, escalation, paging

REPO = pathlib.Path(__file__).resolve().parents[3]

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
            "isfinite(_ans.created_at)",
            "_ans.created_at <= clock_timestamp()",
            "((_ans.payload->'_actor') - 'type' - 'ref') = '{}'::jsonb",
            "(_ans.card_id IS NOT NULL OR (_ans.payload ? 'scope'))",
            "a.answer_class <> 'record_expired'",
            "spine.is_visible_text(_ans.payload->>'policy')",
            "spine.staging_quarantine _ans_q",
            "_ans_q.staging_row->>'staging_id' = _ans.staging_id::text",
            "NOT _ans.folded OR EXISTS (SELECT 1 FROM spine.events _ans_ev",
            "_ans_ev.tenant_id = _ans.tenant_id",
            "_ans_ev.card_id IS NOT DISTINCT FROM _ans.card_id",
            "_ans_ev.literal = 'appeal.answered'",
            "_ans_ev.actor_type = 'human'",
            "_ans_ev.actor_ref = a.answered_by",
            "_ans_ev.payload->>'appeal_id' = a.appeal_id::text",
            "_ans_ev.payload->>'outcome' = a.answer_class",
            "spine.is_visible_text(_ans_ev.payload->>'reason')",
            "_ans_ev.payload->>'reason' = _ans.payload->>'reason'",
            "jsonb_typeof(_ans_ev.payload->'policy') = 'string'",
            "spine.is_visible_text(_ans_ev.payload->>'policy')",
            "_ans_ev.payload->>'policy' = _ans.payload->>'policy'",
        ):
            self.assertIn(needle, pred, f"predicate missing binding: {needle}")
        # D2 & D5 bindings must ALSO live in `_SEALED_ANSWER_ROW_SQL` (used by
        # `appeal.receipt` and `appeal.contests`).
        row_pred = escalation._sealed_answer_row_sql("a", "_ans")
        for needle in (
            "isfinite(_ans.created_at)",
            "_ans.created_at <= clock_timestamp()",
            "((_ans.payload->'_actor') - 'type' - 'ref') = '{}'::jsonb",
            "(_ans.card_id IS NOT NULL OR (_ans.payload ? 'scope'))",
            "_ans_ev.payload->>'reason' = _ans.payload->>'reason'",
            "jsonb_typeof(_ans_ev.payload->'policy') = 'string'",
            "spine.is_visible_text(_ans_ev.payload->>'policy')",
            "_ans_ev.payload->>'policy' = _ans.payload->>'policy'",
        ):
            self.assertIn(needle, row_pred,
                          f"row predicate missing binding: {needle}")
        self.assertIn("isfinite(_ans.created_at)", pred)
        self.assertIn("_ans.created_at <= clock_timestamp()", pred)
        self.assertNotIn("clock_timestamp() + interval", pred,
                         "escalation.py must keep STRICT <= clock_timestamp()")
        self.assertNotIn("clock_timestamp() + interval", row_pred,
                         "receipt/contests must keep STRICT <= clock_timestamp()")
        # Non-default alias rewriting keeps quarantine/events aliases distinct.
        custom = escalation._sealed_answer_row_sql("ap", "s")
        self.assertIn("s.tenant_id = ap.tenant_id", custom)
        self.assertIn("isfinite(s.created_at)", custom)
        self.assertIn("s.created_at <= clock_timestamp()", custom)
        self.assertIn("(s.card_id IS NOT NULL OR (s.payload ? 'scope'))", custom)
        self.assertIn("s_ev.payload->>'reason' = s.payload->>'reason'", custom)
        self.assertIn("s_ev.payload->>'policy' = s.payload->>'policy'", custom)
        self.assertIn("FROM spine.staging_quarantine s_q", custom)
        self.assertIn("FROM spine.events s_ev", custom)
        self.assertNotIn("_ans", custom)

    def test_migration_0153_enforces_sealed_answer_at_schema_layer(self):
        """D1: Migration 0153 adds an ENABLE ALWAYS AFTER INSERT OR UPDATE
        trigger on `spine.appeals` with pinned search_path, zero `btrim()`,
        zero `BETWEEN`, zero `SELECT ... INTO`, and mirrors every sealed-answer
        foldability/due-ness/chain-binding predicate."""
        sql_path = (REPO / "db" / "migrations" /
                    "0153_appeal_answered_requires_sealed_event.sql")
        ledger_path = (REPO / "db" / "migrations" /
                       "0153_appeal_answered_requires_sealed_event.ledger.toml")
        self.assertTrue(sql_path.exists(), f"missing migration: {sql_path}")
        self.assertTrue(ledger_path.exists(), f"missing ledger: {ledger_path}")
        text = sql_path.read_text(encoding="utf-8")
        # Strip SQL comments before checking forbidden constructs.
        stripped = re.sub(r"--[^\n]*", "", text)
        self.assertNotRegex(stripped, r"\bbtrim\s*\(", "0153 must not use btrim")
        self.assertNotRegex(stripped, r"\bBETWEEN\b", "0153 must not use BETWEEN")
        self.assertNotRegex(stripped, r"\bSELECT\b[^;]*\bINTO\s+[a-z_\"]",
                            "0153 must not use SELECT ... INTO")
        for needle in (
            "SET search_path = pg_catalog, pg_temp",
            "AFTER INSERT OR UPDATE ON spine.appeals",
            "ENABLE ALWAYS TRIGGER appeal_answered_requires_sealed_event",
            "REVOKE ALL ON FUNCTION spine.an_appeal_answer_requires_sealed_event() FROM PUBLIC",
            "pg_catalog.isfinite(_ans.created_at)",
            "_ans.created_at <= pg_catalog.clock_timestamp()",
            "_prior.card_id IS NOT DISTINCT FROM NEW.card_id",
            "_prior.literal IN ('appeal.opened', 'appeal.routed', 'report.stale_escalated')",
            "NOT _prior.folded",
            "_prior.created_at <= pg_catalog.clock_timestamp() + interval '2 days'",
            "_prior.staging_seq < _ans.staging_seq",
            "_ans.created_at = _prior.created_at",
            "((_ans.payload->'_actor') - 'type' - 'ref') = '{}'::jsonb",
            "(_ans.card_id IS NOT NULL OR (_ans.payload ? 'scope'))",
            "spine.is_visible_text(_ans.payload->>'policy')",
            "spine.staging_quarantine _ans_q",
            "spine.events _ans_ev",
            "_ans_ev.payload->>'reason' = _ans.payload->>'reason'",
            "_ans_ev.payload->>'policy' = _ans.payload->>'policy'",
        ):
            self.assertIn(needle, stripped, f"0153 missing: {needle}")
        self.assertNotIn(
            "_ans.created_at <= pg_catalog.clock_timestamp() + interval",
            stripped,
            "0153 must not carry arbitrary future-interval slack on _ans.created_at")

    def test_answer_appeal_stages_sealed_act_BEFORE_marking_row_answered(self):
        """`appeal.answer_appeal` writes the sealed `appeal.answered` event
        into `spine.event_staging` BEFORE updating `spine.appeals` to
        `state = 'answered'`, inside the same transaction under the appeal's
        row lock."""
        now = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)
        cur = _RecordingCursor(ones=[
            ("read committed",),    # _assert_read_committed (#3725)
            (None,),                # _fetch_emergency_card_id (#3727)
            ("1s",),                # _hold_cards: current_setting lock_timeout
            ("routed", SEAT, CARD_ID, True, now),  # _locked: short FOR UPDATE
            (SEAT, False, None),                   # _locked: post-lock meta
            (3,),                   # _fence_cards: _assert_card_fence_kept (0169)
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
        self.assertNotIn("scope", payload)

    def test_cardless_answer_and_take_over_include_tenant_scope(self):
        """F2: Legacy card-less appeals (`card_id IS NULL`) must carry
        `"scope": "tenant"` in staged `appeal.answered` and `appeal.routed`
        payloads so 0153 and `card_scope` admit and fold them."""
        now = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)
        cur = _RecordingCursor(ones=[
            ("read committed",),                   # _assert_read_committed (#3725)
            (None,),                               # _fetch_emergency_card_id (#3727)
            ("routed", SEAT, None, False, now),    # _locked: short FOR UPDATE
            (SEAT, False, None),                   # _locked: post-lock meta
            (False,),                              # _shield
            (now,),                                # clock_timestamp()
            (now,),                                # INSERT RETURNING
            (None,),                               # UPDATE RETURNING card_id
        ])
        with mock.patch.object(appeal, "_settle", return_value=(None, False)), \
                mock.patch.object(appeal, "assert_session_tenant"):
            out = appeal.answer_appeal(
                _RecordingConn(cur), tenant_id=T1, appeal_id=APPEAL_ID,
                by=SEAT, outcome="covered",
                reason="Fictional: answered card-less appeal.",
                checked_cards=[])
        self.assertEqual(out["appeal_id"], APPEAL_ID)
        stage_params = next(
            p for s, p in cur.calls if "INSERT INTO spine.event_staging" in s)
        self.assertIsNone(stage_params[1])
        payload = json.loads(stage_params[3])
        self.assertEqual(payload.get("scope"), "tenant")
        self.assertEqual(payload["checked_cards"], [])

        tcur = _RecordingCursor(ones=[
            ("read committed",),                         # _assert_read_committed (#3725)
            (None,),                                     # _fetch_emergency_card_id (#3727)
            ("routed", "other-seat", None, False, now),  # _locked: FOR UPDATE
            ("other-seat", False, None),                 # _locked: meta
            (False,),                                    # _shield
            (now,),                                      # clock
            (now,),                                      # INSERT
        ])
        with mock.patch.object(appeal, "_settle", return_value=(None, False)), \
                mock.patch.object(appeal, "assert_session_tenant"):
            tout = appeal.take_over_appeal(
                _RecordingConn(tcur), tenant_id=T1, appeal_id=APPEAL_ID,
                by=SEAT, reason="Fictional: take over card-less appeal.")
        self.assertEqual(tout["appeal_id"], APPEAL_ID)
        tstage_params = next(
            p for s, p in tcur.calls if "INSERT INTO spine.event_staging" in s)
        self.assertIsNone(tstage_params[1])
        tpayload = json.loads(tstage_params[3])
        self.assertEqual(tpayload.get("scope"), "tenant")

    def test_answer_appeal_refuses_invisible_record_expired_policy_with_value_error(self):  # noqa: E501
        """F4: `answer_appeal` pre-validates `has_visible_character(policy)`
        for `outcome == 'record_expired'` before touching the DB, raising
        `ValueError` (HTTP 409) instead of tripping 0153 CheckViolation
        (HTTP 500)."""
        for bad_policy in ("", "   ", "\u200b", "\t\n"):
            empty_cur = _RecordingCursor()
            with self.subTest(policy=bad_policy), \
                    self.assertRaises(ValueError):
                appeal.answer_appeal(
                    _RecordingConn(empty_cur), tenant_id=T1,
                    appeal_id=APPEAL_ID, by=SEAT, outcome="record_expired",
                    reason="Fictional: expired.", policy=bad_policy)
            self.assertEqual(empty_cur.calls, [])

    def test_record_expired_accepts_established_retention_policy_without_clocks(self):  # noqa: E501
        """Issue #3114: `answer_appeal(outcome='record_expired')` must check
        `spine.retention_policies` (established institutional retention
        schedules, active or superseded) in addition to
        `spine.retention_clocks`, while keeping strict tenant isolation and
        refusing unknown policies."""
        now = datetime(2026, 12, 15, 7, 0, tzinfo=timezone.utc)
        t2 = "00000000-0000-4000-8000-000000000002"
        retention_policies = {
            (T1, "campus-30d-v1"),
            (T1, "campus-30d-v2"),
        }
        retention_clocks = {
            (T1, "legacy-notice-clock-only"),
        }

        class _PolicyTableCursor(_RecordingCursor):
            def __init__(self, ones):
                super().__init__(ones=ones)
                self._next_policy_hit = None
                self._policy_mode = False

            def execute(self, sql, params=None):
                super().execute(sql, params)
                self._policy_mode = (
                    "spine.retention_policies" in sql
                    or "spine.retention_clocks" in sql
                )
                if not self._policy_mode:
                    return
                branches = re.split(r"\bUNION\s+ALL\b", sql, flags=re.IGNORECASE)
                p = list(params or ())
                idx = 0
                matched = False
                for branch in branches:
                    if "spine.retention_policies" in branch:
                        table = retention_policies
                    elif "spine.retention_clocks" in branch:
                        table = retention_clocks
                    else:
                        raise AssertionError(f"unexpected policy branch: {branch!r}")
                    if ("tenant_id = %s" not in branch
                            or "policy_ref = %s" not in branch
                            or "spine.is_visible_text(policy_ref)" not in branch):
                        raise AssertionError(
                            f"policy branch missing tenant/visible guard: {branch!r}")
                    pair = (p[idx], p[idx + 1])
                    idx += 2
                    if pair in table:
                        matched = True
                if idx != len(p):
                    raise AssertionError(
                        f"policy query param mismatch: consumed {idx} of {len(p)}")
                self._next_policy_hit = (1,) if matched else None

            def fetchone(self):
                if self._policy_mode:
                    self._policy_mode = False
                    return self._next_policy_hit
                return super().fetchone()

        def _run(tenant_id, policy):
            cur = _PolicyTableCursor(ones=[
                ("read committed",),                   # _assert_read_committed (#3725)
                (None,),                               # _fetch_emergency_card_id (#3727)
                ("1s",),                               # current_setting
                ("routed", SEAT, CARD_ID, True, now),  # _locked: FOR UPDATE
                (SEAT, False, None),                   # _locked: meta
                (3,),                                  # _fence_cards: _assert_card_fence_kept (0169)
                (False,),                              # _shield
                (False,),                              # _contests
                (now,),                                # clock_timestamp()
                (now,),                                # INSERT RETURNING
                (CARD_ID,),                            # UPDATE RETURNING
            ])
            with mock.patch.object(appeal, "_settle",
                                   return_value=(CARD_ID, True)), \
                    mock.patch.object(appeal, "assert_session_tenant"):
                out = appeal.answer_appeal(
                    _RecordingConn(cur), tenant_id=tenant_id,
                    appeal_id=APPEAL_ID, by=SEAT, outcome="record_expired",
                    reason="Fictional: expired under campus retention policy.",
                    policy=policy)
            return out, cur

        # 1. Established policies in spine.retention_policies with ZERO clock rows
        for pol in ("campus-30d-v2", "campus-30d-v1"):
            with self.subTest(established_policy=pol):
                out, cur = _run(T1, pol)
                self.assertEqual(out, {
                    "appeal_id": APPEAL_ID,
                    "outcome": "record_expired",
                    "answered_by": SEAT,
                })
                policy_sqls = [
                    (s, p) for s, p in cur.calls
                    if "spine.retention_policies" in s or "spine.retention_clocks" in s
                ]
                self.assertEqual(len(policy_sqls), 1)
                self.assertIn("spine.retention_policies", policy_sqls[0][0])
                self.assertIn("spine.retention_clocks", policy_sqls[0][0])
                self.assertEqual(policy_sqls[0][1], (T1, pol, T1, pol))
                stage_params = next(
                    p for s, p in cur.calls
                    if "INSERT INTO spine.event_staging" in s)
                self.assertEqual(json.loads(stage_params[3])["policy"], pol)

        # 2. Legacy clock-only policy in spine.retention_clocks still accepted
        out_legacy, _ = _run(T1, "legacy-notice-clock-only")
        self.assertEqual(out_legacy["outcome"], "record_expired")

        # 3. Cross-tenant policy (exists on T1, not T2) and unknown policy refused
        for bad_tenant, bad_pol in (
            (t2, "campus-30d-v2"),
            (T1, "never-established-policy"),
        ):
            with self.subTest(tenant=bad_tenant, refused_policy=bad_pol):
                cur = _PolicyTableCursor(ones=[
                    ("read committed",),
                    (None,),
                    ("1s",),
                    ("routed", SEAT, CARD_ID, True, now),
                    (SEAT, False, None),
                    (3,),
                    (False,),
                    (False,),
                ])
                with mock.patch.object(appeal, "_settle",
                                       return_value=(CARD_ID, True)), \
                        mock.patch.object(appeal, "assert_session_tenant"), \
                        self.assertRaisesRegex(
                            ValueError,
                            "this campus runs no retention policy by that name"):
                    appeal.answer_appeal(
                        _RecordingConn(cur), tenant_id=bad_tenant,
                        appeal_id=APPEAL_ID, by=SEAT, outcome="record_expired",
                        reason="Fictional: should be refused.",
                        policy=bad_pol)
                self.assertFalse(
                    any("INSERT INTO spine.event_staging" in s
                        or "UPDATE spine.appeals" in s for s, _ in cur.calls),
                    "refused policy must write nothing")

    def test_answer_and_take_over_canonicalize_uuid_appeal_id_and_reject_malformed(self):  # noqa: E501
        """D4: Non-canonical UUID `appeal_id` (uppercase / unhyphenated /
        braced) is canonicalized to lowercase hyphenated UUID before staging
        and querying; malformed UUID raises `LookupError`."""
        now = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)
        upper_id = "00000000-0000-4000-8000-000000000696".upper()
        # Use a UUID with hex letters A-F so `.upper()` actually differs!
        canonical_hex = "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee"
        non_canonical = canonical_hex.upper()
        self.assertNotEqual(non_canonical, canonical_hex)

        # answer_appeal canonicalizes uppercase UUID
        cur = _RecordingCursor(ones=[
            ("read committed",),
            (None,),
            ("1s",),
            ("routed", SEAT, CARD_ID, True, now),
            (SEAT, False, None),
            (3,),
            (False,),
            (False,),
            (now,),
            (now,),
            (CARD_ID,),
        ])
        conn = _RecordingConn(cur)
        with mock.patch.object(appeal, "_settle",
                               return_value=(CARD_ID, True)) as settle_mock, \
                mock.patch.object(appeal, "assert_session_tenant"):
            out = appeal.answer_appeal(
                conn, tenant_id=T1, appeal_id=non_canonical, by=SEAT,
                outcome="covered",
                reason="Fictional: canonicalized uppercase UUID.")
        self.assertEqual(out["appeal_id"], canonical_hex)
        self.assertEqual(settle_mock.call_args.args[2], canonical_hex)
        stage_params = next(
            p for s, p in cur.calls if "INSERT INTO spine.event_staging" in s)
        self.assertEqual(json.loads(stage_params[3])["appeal_id"],
                         canonical_hex)
        update_params = next(
            p for s, p in cur.calls
            if "UPDATE spine.appeals SET state = 'answered'" in s)
        self.assertEqual(update_params[3], canonical_hex)

        # take_over_appeal canonicalizes uppercase UUID too
        tcur = _RecordingCursor(ones=[
            ("read committed",),
            (None,),
            ("1s",),
            ("routed", "other-seat", CARD_ID, True, now),
            ("other-seat", False, None),
            (3,),
            (False,),
            (False,),
            (now,),
            (now,),
        ])
        tconn = _RecordingConn(tcur)
        with mock.patch.object(appeal, "_settle",
                               return_value=(CARD_ID, True)) as tsettle, \
                mock.patch.object(appeal, "assert_session_tenant"):
            tout = appeal.take_over_appeal(
                tconn, tenant_id=T1, appeal_id=non_canonical, by=SEAT,
                reason="Fictional: taking over with uppercase UUID.")
        self.assertEqual(tout["appeal_id"], canonical_hex)
        self.assertEqual(tsettle.call_args.args[2], canonical_hex)
        tstage_params = next(
            p for s, p in tcur.calls if "INSERT INTO spine.event_staging" in s)
        self.assertEqual(json.loads(tstage_params[3])["appeal_id"],
                         canonical_hex)

        # Malformed UUID raises LookupError before touching the database
        empty_cur = _RecordingCursor()
        with self.assertRaises(LookupError):
            appeal.answer_appeal(
                _RecordingConn(empty_cur), tenant_id=T1,
                appeal_id="not-a-uuid", by=SEAT, outcome="covered",
                reason="Fictional: bad id.")
        with self.assertRaises(LookupError):
            appeal.take_over_appeal(
                _RecordingConn(empty_cur), tenant_id=T1,
                appeal_id="not-a-uuid", by=SEAT,
                reason="Fictional: bad id.")
        self.assertEqual(empty_cur.calls, [])
        del upper_id

    def test_answer_appeal_raises_when_update_returns_no_row(self):
        """D6: `answer_appeal` refuses if `UPDATE spine.appeals ... RETURNING
        card_id` matches zero rows, rolling back the staged event."""
        now = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)
        cur = _RecordingCursor(ones=[
            ("read committed",),
            (None,),
            ("1s",),
            ("routed", SEAT, CARD_ID, True, now),
            (SEAT, False, None),
            (3,),
            (False,),
            (False,),
            (now,),
            (now,),
            None,  # UPDATE RETURNING card_id matched 0 rows
        ])
        conn = _RecordingConn(cur)
        with mock.patch.object(appeal, "_settle",
                               return_value=(CARD_ID, True)), \
                mock.patch.object(appeal, "assert_session_tenant"):
            with self.assertRaises(LookupError):
                appeal.answer_appeal(
                    conn, tenant_id=T1, appeal_id=APPEAL_ID, by=SEAT,
                    outcome="covered",
                    reason="Fictional: missing row on update.")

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
        when selecting due appeals, then acquires `FOR SHARE OF a` in a first
        statement before re-checking the predicate in a second statement
        (fresh READ COMMITTED snapshot after any racing `answer_appeal`
        commits, avoiding PG18 EvalPlanQual stale-snapshot reads)."""
        from decimal import Decimal
        cur = _RecordingCursor(
            ones=[
                ("read committed",),  # #3200: pre-loop SHOW transaction_isolation
                (Decimal(240), 1),    # _appeal_clock_row
                ("read committed",),  # #3200: per-appeal SHOW transaction_isolation
                (SEAT,),              # Statement 1: FOR SHARE OF a lock
                (SEAT,),              # Statement 2: fresh snapshot re-check
                (1,),                 # INSERT/ON CONFLICT appeal_clocks
            ],
            alls=[[(APPEAL_ID, CARD_ID)]],
        )
        conn = _RecordingConn(cur)
        with mock.patch.object(escalation, "assert_session_tenant"):
            out = escalation.sweep_appeal_clocks(conn, tenant_id=T1)
        self.assertEqual(out, {"escalated": 1})
        due_sql = cur.calls[2][0]
        lock_sql = cur.calls[4][0]
        recheck_sql = cur.calls[5][0]
        pred = escalation.appeal_unanswered_sql("a")
        self.assertIn(pred, due_sql)
        self.assertNotIn("a.state <> 'answered'", due_sql)
        self.assertIn("FOR SHARE OF a", lock_sql)
        self.assertNotIn("spine.event_staging", lock_sql)
        self.assertIn(pred, recheck_sql)
        self.assertNotIn("FOR SHARE", recheck_sql)
        self.assertNotIn("state <> 'answered'", recheck_sql)

    def test_paging_appeal_arm_and_page_recheck_use_sealed_answer_predicate(self):
        """Both `paging._page` (two-statement lock-then-recheck via
        `_appeal_page_recipient` in a fresh READ COMMITTED snapshot) and
        `_appeal_arm` require a sealed human answer before suppressing pages,
        while still returning `fallback` when unanswered with no active
        non-shield seat."""
        # Statement 1 locks the appeal row (FOR SHARE OF a), Statement 2
        # (`_appeal_page_recipient`) evaluates `appeal_unanswered_sql("a")`
        # in a fresh snapshot and returns None when answered -> 0 (no page).
        cur = _RecordingCursor(ones=[(1,), None])
        conn = _RecordingConn(cur)
        n = paging._page(
            conn, tenant_id=T1, subject_kind=escalation.APPEAL_KIND,
            subject_id=APPEAL_ID, card_id=CARD_ID, contact_ref=SEAT,
            channel="seam", ack_minutes=15,
            extra={"kind": escalation.APPEAL_KIND})
        self.assertEqual(n, 0)
        self.assertEqual(len(cur.calls), 2)
        lock_sql = cur.calls[0][0]
        recheck_sql = cur.calls[1][0]
        pred = escalation.appeal_unanswered_sql("a")
        self.assertIn("FOR SHARE OF a", lock_sql)
        self.assertNotIn("spine.event_staging", lock_sql)
        self.assertIn(pred, recheck_sql)
        self.assertNotIn("FOR SHARE", recheck_sql)
        self.assertNotIn("state <> 'answered'", recheck_sql)
        self.assertIn("JOIN ap ON true", recheck_sql)

        # Unanswered with zero active non-shield seats: sentinel row `(None,)`
        # preserves `fallback` rather than treating it as answered.
        fb_cur = _RecordingCursor(ones=[(None,)])
        self.assertEqual(
            paging._appeal_page_recipient(
                fb_cur, tenant_id=T1, appeal_id=APPEAL_ID, fallback=SEAT),
            SEAT)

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
                mock.patch.object(paging, "anyone_can_read", return_value=[]), \
                mock.patch(
                    "packages.spine.harm_risk_paging.sweep_harm_risk_pages",
                    return_value={
                        "harm_risk_pages": 0,
                        "harm_risk_resolved": 0,
                        "harm_risk_unpaged": 0,
                        "harm_risk_suppressed": 0,
                        "harm_risk_roster_unconfigured": False,
                        "detector_errors": {},
                    },
                ):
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
        # Direct defense-in-depth on `_said` when answer payload is missing,
        # or when `record_expired` policy is missing/non-string/invisible (D6).
        self.assertEqual(appeal._said(SEAT, "covered", None), appeal.HELD)
        self.assertEqual(appeal._said(None, "covered", None), appeal.UNHELD)
        for bad_answer in (
            {},
            {"policy": None},
            {"policy": ""},
            {"policy": "   "},
            {"policy": "\u200b"},
            {"policy": 123},
            {"policy": ["90-day-retention"]},
        ):
            self.assertEqual(
                appeal._said(SEAT, "record_expired", bad_answer),
                appeal.HELD,
                f"record_expired with {bad_answer!r} must fail closed")
            self.assertNotIn(
                "None", appeal._said(SEAT, "record_expired", bad_answer))
        self.assertEqual(
            appeal._said(SEAT, "record_expired", {"policy": "90-day-retention"}),
            f"{appeal.HELD} Answered: the record has expired under "
            f"90-day-retention. {appeal.WHY_NOT['record_expired']}")

        # `receipt()` SQL joins via `_sealed_answer_row_sql` and uses
        # `_RECEIPT_HOLDER_SQL` so an unsealed bare write with an inactive
        # holder never claims `HELD` on her receipt page.
        rcur = _RecordingCursor(ones=[(None, None, None)])
        self.assertEqual(
            appeal.receipt(rcur, tenant_id=T1, appeal_id=APPEAL_ID),
            appeal.UNHELD)
        rsql = rcur.calls[0][0]
        self.assertIn(escalation._sealed_answer_row_sql("a", "s"), rsql)
        self.assertIn(appeal._RECEIPT_HOLDER_SQL, rsql)
        self.assertNotIn(appeal._HOLDER_SQL, rsql)
        self.assertIn("spine.operators _ans_op", rsql)

        # `contests()` SQL joins via `_sealed_answer_row_sql` and uses
        # `_RECEIPT_HOLDER_SQL` too.
        now = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)
        ccur = _RecordingCursor(alls=[[(None, None, None, None, now)]])
        self.assertEqual(
            appeal.contests(ccur, tenant_id=T1, report_id=REPORT_ID),
            (appeal.UNHELD,))
        csql = ccur.calls[0][0]
        self.assertIn(escalation._sealed_answer_row_sql("a", "s"), csql)
        self.assertIn(appeal._RECEIPT_HOLDER_SQL, csql)
        self.assertNotIn(appeal._HOLDER_SQL, csql)
        self.assertIn("spine.operators _ans_op", csql)


if __name__ == "__main__":
    unittest.main()
