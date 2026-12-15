"""Batch 53A-2 ([P1] #3145, [P1] #3146, [P1] #3148, [P2] #3147) — zero-DB
unit witnesses.

Covers:
  1. #3145: `mint_correction_audience()` and `_authorize_under_the_lease_record()`
     reject non-list / non-iterable / bare-string / bytes / Mapping
     `harmed_recipients` and ANY blank, whitespace-only, invisible, multiline,
     control, bidi, or non-string entry with `ValueError` (never `TypeError`,
     never splitting strings, never iterating dict keys, never silently
     dropping invalid items).
  2. #3146: `reopen_for_correction()` and `mint_correction_audience()` on
     default psycopg3 `autocommit=False, IDLE` execute zero bare pre-tx
     queries, commit cleanly in a top-level transaction (`commits == 1`),
     leave `conn` `IDLE` on both success and refusal, and nest cleanly as
     savepoints when a caller is already `INTRANS`.
  3. #3148: `compose_and_approve_confession()` reuses zero-delivery
     `withdrawn` / `rejected` confession slots on `(active, guiding)` for BOTH
     keyed (`correction_event_id != None`) and direct-C1b
     (`correction_event_id is None`) retries without ever reusing slots with
     deliveries, non-confession notices, other states, or mismatched
     `correction_event_id`; and `protect.discharge_audience()` allows
     discharging a superseded zero-delivery `withdrawn`/`rejected` direct-C1b
     orphan slot ONLY when another direct-C1b confession on the same card has
     a sealed honest end with `told_first=True`.
  4. #3147: `active_correction_holds()` joins `spine.approvals ->
     spine.impact_snapshots` (`COALESCE(s.harm_correction, FALSE)`) so
     clearing mutable `spine.notices.harm_correction` on an ended direct-C1b
     confession cannot drop an HR-2 hold; and `protect._EVENT_APPROVAL_UUID`
     regex-guards `superseded_approval_id` so a non-UUID `approval_id` never
     masks a valid UUID in `superseded_approval_id`.

Fictional data only (`example.edu`, `555-01xx`). No database required.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys
import unittest
from contextlib import contextmanager, nullcontext
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest import mock

from psycopg.pq import TransactionStatus

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import protect  # noqa: E402
from packages.spine.notify import aggregate_cap  # noqa: E402
from packages.spine.notify import confession as confession_mod  # noqa: E402
from packages.spine.notify import correction as correction_mod  # noqa: E402

TENANT = "00000000-0000-4000-8000-000000003145"
CARD = "11111111-1111-4111-8111-111111113145"
NOTICE_ORIG = "22222222-2222-4222-8222-222222223145"
NOTICE_CONF = "33333333-3333-4333-8333-333333333145"
NOTICE_REP = "44444444-4444-4444-8444-444444443145"
CORR_EVENT = "55555555-5555-4555-8555-555555553145"
CORR_EVENT_OTHER = "66666666-6666-4666-8666-666666663145"
SNAP_CONF = "77777777-7777-4777-8777-777777773145"
APPROVAL_CONF = "88888888-8888-4888-8888-888888883145"
MEMBERSHIP_ID = "99999999-9999-4999-8999-999999993145"
OP_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaa3145"

EXPIRY = datetime(2026, 8, 16, 14, 0, tzinfo=timezone.utc)
NOW = datetime(2026, 8, 14, 14, 0, tzinfo=timezone.utc)
AUTHORIZER = {"operator_id": OP_ID, "handle": "ops-lead"}


class _TouchForbiddingConn:
    """Fails immediately if any DB method is touched before input validation."""

    def cursor(self):
        raise AssertionError("DB cursor touched despite invalid input")

    def transaction(self):
        raise AssertionError("DB transaction opened despite invalid input")


class _AutocommitFalseSpyConn:
    """Faithful spy of default psycopg3 `autocommit=False, TransactionStatus.IDLE`.

    Any `cur.execute()` run while `IDLE` outside `conn.transaction()`
    implicitly begins a transaction (exactly as PostgreSQL/psycopg3 does),
    flipping `transaction_status` to `INTRANS` so any subsequent
    `conn.transaction()` degrades into a `SAVEPOINT` with `commits == 0`.
    """

    def __init__(self, handler):
        self._handler = handler
        self.autocommit = False
        self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)
        self.commits = 0
        self.rollbacks = 0
        self.savepoints = 0
        self.pre_tx_queries = 0
        self.queries: list[tuple[str, tuple]] = []
        self._tx_depth = 0
        self._rows: list[tuple] = []
        self.rowcount = 0
        self.connection = self

    def cursor(self):
        return nullcontext(self)

    @contextmanager
    def transaction(self):
        if self.info.transaction_status == TransactionStatus.INTRANS:
            self.savepoints += 1
            self._tx_depth += 1
            try:
                yield
            finally:
                self._tx_depth -= 1
            return
        self.info.transaction_status = TransactionStatus.INTRANS
        self._tx_depth += 1
        try:
            yield
        except BaseException:
            self.rollbacks += 1
            self.info.transaction_status = TransactionStatus.IDLE
            raise
        else:
            self.commits += 1
            self.info.transaction_status = TransactionStatus.IDLE
        finally:
            self._tx_depth -= 1

    def execute(self, sql: str, params=()):
        q = " ".join(sql.split())
        if self.info.transaction_status == TransactionStatus.IDLE and not self.autocommit:
            self.pre_tx_queries += 1
            self.info.transaction_status = TransactionStatus.INTRANS
        self.queries.append((q, tuple(params) if isinstance(params, (list, tuple)) else (params,)))
        self._rows, self.rowcount = self._handler(q, params)

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class Issue3145HarmedRecipientsValidationTest(unittest.TestCase):
    def test_mint_correction_audience_rejects_bad_containers_and_scalars_before_db(self):
        conn = _TouchForbiddingConn()
        bad_containers = [
            ("dict_non_empty", {"member-1@example.edu": "note"}),
            ("dict_empty", {}),
            ("bare_str", "m1"),
            ("empty_str", ""),
            ("bytes", b"m1"),
            ("bytearray", bytearray(b"m1")),
            ("int_42", 42),
            ("int_0", 0),
            ("bool_true", True),
            ("bool_false", False),
            ("object", object()),
        ]
        for label, bad in bad_containers:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    confession_mod.mint_correction_audience(
                        conn,
                        tenant_id=TENANT,
                        card_id=CARD,
                        corrected_notice_id=NOTICE_ORIG,
                        harmed_recipients=bad,
                    )

    def test_mint_correction_audience_rejects_any_blank_invisible_multiline_control_or_non_str_item(self):
        conn = _TouchForbiddingConn()
        bad_lists = [
            ("empty_alone", [""]),
            ("spaces_alone", ["   "]),
            ("mixed_empty", ["member-1@example.edu", ""]),
            ("mixed_spaces", ["member-1@example.edu", "   "]),
            ("mixed_zwsp", ["member-1@example.edu", "\u200b"]),
            ("mixed_bom", ["member-1@example.edu", "\ufeff"]),
            ("mixed_newline", ["member-1@example.edu", "member-2\nspoof"]),
            ("mixed_cr", ["member-1@example.edu", "member-2\rspoof"]),
            ("mixed_tab", ["member-1@example.edu", "member-2\tspoof"]),
            ("mixed_nul", ["member-1@example.edu", "member-2\x00"]),
            ("mixed_bidi", ["member-1@example.edu", "member-2\u202e"]),
            ("mixed_int", ["member-1@example.edu", 123]),
            ("mixed_none", ["member-1@example.edu", None]),
            ("mixed_bool", ["member-1@example.edu", True]),
            ("mixed_dict", ["member-1@example.edu", {"ref": "x"}]),
            ("only_int", [123]),
        ]
        for label, items in bad_lists:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    confession_mod.mint_correction_audience(
                        conn,
                        tenant_id=TENANT,
                        card_id=CARD,
                        corrected_notice_id=NOTICE_ORIG,
                        harmed_recipients=items,
                    )

    def test_mint_correction_audience_preserves_none_and_empty_list_refusal_sentence(self):
        conn = _TouchForbiddingConn()
        for empty in (None, [], ["", "   "]):
            with self.subTest(empty=empty):
                with self.assertRaisesRegex(ValueError, "no harmed member was named"):
                    confession_mod.mint_correction_audience(
                        conn,
                        tenant_id=TENANT,
                        card_id=CARD,
                        corrected_notice_id=NOTICE_ORIG,
                        harmed_recipients=empty,
                    )

    def _lease_conn_with_payload(self, payload: dict):
        class _Cur:
            def __init__(self):
                self._rows: list[tuple] = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, sql: str, _params=()):
                q = " ".join(sql.split())
                self._rows = []
                if q == "SELECT spine.current_tenant()":
                    self._rows = [(TENANT,)]
                elif "FROM spine.events WHERE tenant_id = %s AND event_id = %s" in q:
                    self._rows = [
                        ("correction.issued", "human", "dean-rivera", payload, CARD)
                    ]
                else:
                    raise AssertionError(
                        f"_authorize_under_the_lease_record did not refuse before SQL: {q}"
                    )

            def fetchone(self):
                return self._rows[0] if self._rows else None

        class _Conn:
            def cursor(self):
                return _Cur()

        return _Conn()

    def test_authorize_under_lease_rejects_non_list_and_invalid_harmed_recipients_before_mint(self):
        bad_payloads = [
            ("dict_payload", {"member-1@example.edu": "note"}),
            ("dict_empty", {}),
            ("bare_str", "m1"),
            ("scalar_int", 42),
            ("scalar_bool", True),
            ("none_value", None),
            ("mixed_empty", ["member-1@example.edu", ""]),
            ("mixed_spaces", ["member-1@example.edu", "   "]),
            ("mixed_zwsp", ["member-1@example.edu", "\u200b"]),
            ("mixed_newline", ["member-1@example.edu", "member-2\nspoof"]),
            ("mixed_cr", ["member-1@example.edu", "member-2\r"]),
            ("mixed_bidi", ["member-1@example.edu", "member-2\u202e"]),
            ("mixed_int", ["member-1@example.edu", 123]),
            ("mixed_none", ["member-1@example.edu", None]),
        ]
        for label, raw_harmed in bad_payloads:
            with self.subTest(case=label):
                payload = {
                    "harmed_recipients": raw_harmed,
                    "corrects_notice_id": NOTICE_ORIG,
                    "reason": "wrong stair named",
                }
                conn = self._lease_conn_with_payload(payload)
                with (
                    mock.patch.object(confession_mod, "_refuse_under_freeze"),
                    mock.patch.object(confession_mod, "mint_correction_audience") as mint,
                ):
                    with self.assertRaises(ValueError) as caught:
                        confession_mod._authorize_under_the_lease_record(
                            conn,
                            tenant_id=TENANT,
                            card_id=CARD,
                            correction_event_id=CORR_EVENT,
                            expiry=EXPIRY,
                            authorizer=AUTHORIZER,
                            urgency="urgent",
                        )
                self.assertIn(CORR_EVENT, str(caught.exception))
                mint.assert_not_called()


class Issue3146TransactionBoundaryTest(unittest.TestCase):
    def _reopen_handler(self, *, card_state: tuple | None):
        def _handle(q: str, _params):
            if q == "SELECT spine.current_tenant()":
                return [(TENANT,)], 1
            if q.startswith("SELECT base, resolve, protect, overlay, prior_terminal"):
                return ([card_state] if card_state is not None else []), (1 if card_state else 0)
            if q.startswith(("SELECT audience_idx, status", "SELECT state, audience_idx")):
                return [], 0
            if q.startswith("SELECT EXISTS (SELECT 1 FROM spine.escalation_tasks"):
                return [(False,)], 1
            if q.startswith("UPDATE spine.cards SET base"):
                return [], 1
            if q.startswith("INSERT INTO spine.event_staging"):
                return [], 1
            raise AssertionError(f"unexpected SQL in reopen spy: {q}")

        return _handle

    def test_reopen_for_correction_commits_top_level_with_zero_savepoints_on_idle_autocommit_false(self):
        conn = _AutocommitFalseSpyConn(
            self._reopen_handler(
                card_state=("resolved", "verified_resolved", "protect_complete", "none", None, False)
            )
        )
        out = correction_mod.reopen_for_correction(
            conn,
            tenant_id=TENANT,
            card_id=CARD,
            actor_ref="dean-rivera",
            reason="reopen for confession",
        )
        self.assertEqual(out["base"], "reopened_for_correction")
        self.assertEqual(out["prior_terminal"], "resolved")
        self.assertEqual(conn.pre_tx_queries, 0)
        self.assertEqual(conn.commits, 1)
        self.assertEqual(conn.savepoints, 0)
        self.assertEqual(conn.rollbacks, 0)
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_reopen_for_correction_refusal_leaves_connection_idle_with_zero_savepoints(self):
        for label, card_state, exc_cls in (
            ("not_reopenable", ("active", "owner_assigned", "guiding", "none", None, False), ValueError),
            ("missing_card", None, LookupError),
        ):
            with self.subTest(case=label):
                conn = _AutocommitFalseSpyConn(self._reopen_handler(card_state=card_state))
                with self.assertRaises(exc_cls):
                    correction_mod.reopen_for_correction(
                        conn,
                        tenant_id=TENANT,
                        card_id=CARD,
                        actor_ref="dean-rivera",
                        reason="reopen refusal test",
                    )
                self.assertEqual(conn.pre_tx_queries, 0)
                self.assertEqual(conn.savepoints, 0)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_reopen_for_correction_nests_cleanly_when_caller_is_already_intrans(self):
        conn = _AutocommitFalseSpyConn(
            self._reopen_handler(
                card_state=("resolved", "verified_resolved", "protect_complete", "none", None, False)
            )
        )
        with conn.transaction():
            self.assertEqual(conn.info.transaction_status, TransactionStatus.INTRANS)
            out = correction_mod.reopen_for_correction(
                conn,
                tenant_id=TENANT,
                card_id=CARD,
                actor_ref="dean-rivera",
                reason="caller-owned tx",
            )
            self.assertEqual(out["base"], "reopened_for_correction")
            self.assertEqual(conn.commits, 0)
            self.assertEqual(conn.savepoints, 1)
            self.assertEqual(conn.info.transaction_status, TransactionStatus.INTRANS)
        self.assertEqual(conn.commits, 1)
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def _mint_handler(self, *, signed_row, membership_rows):
        def _handle(q: str, _params):
            if q == "SELECT spine.current_tenant()":
                return [(TENANT,)], 1
            if q.startswith("SELECT s.graph_release_ref, s.criteria_version"):
                return ([signed_row] if signed_row is not None else []), (1 if signed_row else 0)
            if q.startswith("SELECT member_ref, entity_ref, relation, source, as_of"):
                return list(membership_rows), len(membership_rows)
            if q.startswith("SELECT base FROM spine.cards"):
                return [("active",)], 1
            if q.startswith("INSERT INTO spine.impact_snapshots"):
                return [(SNAP_CONF,)], 1
            if q.startswith("INSERT INTO spine.event_staging"):
                return [], 1
            raise AssertionError(f"unexpected SQL in mint spy: {q}")

        return _handle

    def _valid_mint_rows(self):
        thresholds = {
            "depth_bound": 2,
            "doubt_expansion": {"doubt": False},
            "freshness_threshold_seconds": 86400,
            "ontology_release": "ont/v1",
            "rules_applied": [],
            "doubt_expansion_ceiling": {
                "consumed": False,
                "ratified_value": "10pct",
                "why": "not consumed",
            },
            "magnitude_seeds": {
                "consumed": False,
                "ratified_value": "5pct",
                "why": "not consumed",
            },
        }
        signed_row = ("graph/v1", "criteria/v1", thresholds, None)
        membership_rows = [
            ("student-a@example.edu", "space-hall", "residence", "sis.housing", NOW - timedelta(hours=1), MEMBERSHIP_ID),
        ]
        return signed_row, membership_rows

    def test_mint_correction_audience_top_level_commit_and_zero_pre_tx_queries_on_idle_autocommit_false(self):
        signed_row, membership_rows = self._valid_mint_rows()
        # With seal_assessment stubbed: exactly 1 commit and 0 savepoints
        conn_stub = _AutocommitFalseSpyConn(
            self._mint_handler(signed_row=signed_row, membership_rows=membership_rows)
        )
        with mock.patch.object(confession_mod, "seal_assessment", return_value=SNAP_CONF) as seal:
            sid = confession_mod.mint_correction_audience(
                conn_stub,
                tenant_id=TENANT,
                card_id=CARD,
                corrected_notice_id=NOTICE_ORIG,
                harmed_recipients=["student-a@example.edu"],
            )
        self.assertEqual(sid, SNAP_CONF)
        seal.assert_called_once()
        self.assertEqual(conn_stub.pre_tx_queries, 0)
        self.assertEqual(conn_stub.commits, 1)
        self.assertEqual(conn_stub.savepoints, 0)
        self.assertEqual(conn_stub.rollbacks, 0)
        self.assertEqual(conn_stub.info.transaction_status, TransactionStatus.IDLE)

        # With REAL seal_assessment (no mocks!): zero pre-tx queries, top-level
        # transaction commits (`commits == 1`), and conn returns cleanly to IDLE!
        conn_real = _AutocommitFalseSpyConn(
            self._mint_handler(signed_row=signed_row, membership_rows=membership_rows)
        )
        sid_real = confession_mod.mint_correction_audience(
            conn_real,
            tenant_id=TENANT,
            card_id=CARD,
            corrected_notice_id=NOTICE_ORIG,
            harmed_recipients=["student-a@example.edu"],
        )
        self.assertEqual(sid_real, SNAP_CONF)
        self.assertEqual(conn_real.pre_tx_queries, 0)
        self.assertEqual(conn_real.commits, 1)
        self.assertEqual(conn_real.rollbacks, 0)
        self.assertEqual(conn_real.info.transaction_status, TransactionStatus.IDLE)

    def test_mint_correction_audience_refusal_rolls_back_to_idle_on_autocommit_false(self):
        signed_row, _ = self._valid_mint_rows()
        for label, srow, mrows in (
            ("unsigned_notice", None, []),
            ("unresolvable_member", signed_row, []),
        ):
            with self.subTest(case=label):
                conn = _AutocommitFalseSpyConn(
                    self._mint_handler(signed_row=srow, membership_rows=mrows)
                )
                with self.assertRaises(ValueError):
                    confession_mod.mint_correction_audience(
                        conn,
                        tenant_id=TENANT,
                        card_id=CARD,
                        corrected_notice_id=NOTICE_ORIG,
                        harmed_recipients=["student-ghost@example.edu"],
                    )
                self.assertEqual(conn.pre_tx_queries, 0)
                self.assertEqual(conn.commits, 0)
                self.assertEqual(conn.rollbacks, 1)
                self.assertEqual(conn.savepoints, 0)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_mint_correction_audience_nests_cleanly_when_caller_is_already_intrans(self):
        signed_row, membership_rows = self._valid_mint_rows()
        conn = _AutocommitFalseSpyConn(
            self._mint_handler(signed_row=signed_row, membership_rows=membership_rows)
        )
        with conn.transaction():
            sid = confession_mod.mint_correction_audience(
                conn,
                tenant_id=TENANT,
                card_id=CARD,
                corrected_notice_id=NOTICE_ORIG,
                harmed_recipients=["student-a@example.edu"],
            )
            self.assertEqual(sid, SNAP_CONF)
            self.assertEqual(conn.commits, 0)
            self.assertGreaterEqual(conn.savepoints, 1)
            self.assertEqual(conn.info.transaction_status, TransactionStatus.INTRANS)
        self.assertEqual(conn.commits, 1)
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)


class Issue3148DirectC1bRecallAndRejectedReuseTest(unittest.TestCase):
    def _run_c1b_with_slots(
        self,
        *,
        slot_notices: dict[int, list[dict]],
        correction_event_id: str | None,
        card_state: tuple[str, str] = ("active", "guiding"),
    ):
        """Exercise REAL `compose_and_approve_confession` slot-reuse SQL
        semantics against an in-memory slot table."""
        captured_reuse_sql: list[str] = []

        def _eligible_slot(sql: str, params) -> list[tuple]:
            captured_reuse_sql.append(sql)
            # Enforce exact SQL clauses actually present in confession.py!
            allows_rejected = "'rejected'" in sql
            checks_zero_deliveries = "delivery_projections" in sql
            is_null_branch = "correction_event_id IS NULL" in sql or (
                "IS NOT DISTINCT FROM" in sql and params[2] is None
            )
            eligible: list[int] = []
            for idx, notices in sorted(slot_notices.items(), reverse=True):
                if not notices:
                    continue
                allowed_states = {"withdrawn", "rejected"} if allows_rejected else {"withdrawn"}
                ok = True
                for n in notices:
                    if not n.get("harm_correction"):
                        ok = False
                        break
                    if n["state"] not in allowed_states:
                        ok = False
                        break
                    if checks_zero_deliveries and n.get("has_deliveries"):
                        ok = False
                        break
                    if is_null_branch:
                        if n.get("correction_event_id") is not None:
                            ok = False
                            break
                    else:
                        if n.get("correction_event_id") != correction_event_id:
                            ok = False
                            break
                if ok:
                    eligible.append(idx)
            return [(eligible[0],)] if eligible else []

        class _Cur:
            def __init__(self):
                self._rows: list[tuple] = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, sql: str, params=()):
                q = " ".join(sql.split())
                self._rows = []
                if q == "SELECT spine.current_tenant()":
                    self._rows = [(TENANT,)]
                elif q.startswith("SELECT base, protect FROM spine.cards"):
                    self._rows = [card_state]
                elif q.startswith("SELECT a.audience_idx FROM spine.audiences a"):
                    self._rows = _eligible_slot(q, params)
                elif q.startswith("SELECT COALESCE(MAX(audience_idx), -1)"):
                    self._rows = [(max(slot_notices, default=0) + 1,)]
                elif q.startswith("UPDATE spine.notices SET correction_event_id"):
                    pass
                else:
                    raise AssertionError(f"unexpected SQL in slot-reuse stub: {q}")

            def fetchone(self):
                return self._rows[0] if self._rows else None

        class _Conn:
            def cursor(self):
                return _Cur()

            @contextmanager
            def transaction(self):
                yield

        with (
            mock.patch.object(confession_mod, "_refuse_under_freeze"),
            mock.patch.object(confession_mod, "commit_action") as ca,
            mock.patch.object(confession_mod, "compose_notice", return_value=NOTICE_CONF) as cn,
            mock.patch.object(confession_mod, "record_approval"),
            mock.patch.object(confession_mod, "_bound_snapshot_id", return_value=SNAP_CONF),
        ):
            confession_mod.compose_and_approve_confession(
                _Conn(),
                tenant_id=TENANT,
                card_id=CARD,
                confession_snapshot_id=SNAP_CONF,
                approver_ref="dean-rivera",
                reason="retry after recall or rejection",
                authorizer=AUTHORIZER,
                expiry=EXPIRY,
                correction_event_id=correction_event_id,
            )
        return cn.call_args.kwargs["audience_idx"], ca.called, captured_reuse_sql

    def test_direct_c1b_reuses_withdrawn_and_rejected_zero_delivery_slots_only(self):
        for state in ("withdrawn", "rejected"):
            with self.subTest(state=state):
                idx, added_slot, sqls = self._run_c1b_with_slots(
                    slot_notices={
                        1: [{
                            "harm_correction": True,
                            "correction_event_id": None,
                            "state": state,
                            "has_deliveries": False,
                        }]
                    },
                    correction_event_id=None,
                )
                self.assertEqual(idx, 1)
                self.assertFalse(added_slot)
                self.assertTrue(sqls)
                self.assertIn("delivery_projections", sqls[0])

    def test_keyed_retry_reuses_rejected_zero_delivery_slot(self):
        idx, added_slot, sqls = self._run_c1b_with_slots(
            slot_notices={
                1: [{
                    "harm_correction": True,
                    "correction_event_id": CORR_EVENT,
                    "state": "rejected",
                    "has_deliveries": False,
                }]
            },
            correction_event_id=CORR_EVENT,
        )
        self.assertEqual(idx, 1)
        self.assertFalse(added_slot)
        self.assertTrue(sqls)
        self.assertIn("'rejected'", sqls[0])

    def test_slot_reuse_refuses_deliveries_mismatched_correction_id_live_or_non_confession(self):
        negative_cases = [
            (
                "direct_c1b_with_deliveries",
                None,
                [{
                    "harm_correction": True,
                    "correction_event_id": None,
                    "state": "withdrawn",
                    "has_deliveries": True,
                }],
            ),
            (
                "keyed_with_deliveries",
                CORR_EVENT,
                [{
                    "harm_correction": True,
                    "correction_event_id": CORR_EVENT,
                    "state": "withdrawn",
                    "has_deliveries": True,
                }],
            ),
            (
                "direct_c1b_cannot_reuse_keyed_slot",
                None,
                [{
                    "harm_correction": True,
                    "correction_event_id": CORR_EVENT,
                    "state": "withdrawn",
                    "has_deliveries": False,
                }],
            ),
            (
                "keyed_cannot_reuse_direct_c1b_slot",
                CORR_EVENT,
                [{
                    "harm_correction": True,
                    "correction_event_id": None,
                    "state": "withdrawn",
                    "has_deliveries": False,
                }],
            ),
            (
                "keyed_cannot_reuse_other_correction_slot",
                CORR_EVENT,
                [{
                    "harm_correction": True,
                    "correction_event_id": CORR_EVENT_OTHER,
                    "state": "withdrawn",
                    "has_deliveries": False,
                }],
            ),
            (
                "mixed_withdrawn_and_approved_notice",
                None,
                [
                    {
                        "harm_correction": True,
                        "correction_event_id": None,
                        "state": "withdrawn",
                        "has_deliveries": False,
                    },
                    {
                        "harm_correction": True,
                        "correction_event_id": None,
                        "state": "approved",
                        "has_deliveries": False,
                    },
                ],
            ),
            (
                "non_harm_correction_withdrawn_slot",
                None,
                [{
                    "harm_correction": False,
                    "correction_event_id": None,
                    "state": "withdrawn",
                    "has_deliveries": False,
                }],
            ),
        ]
        for label, corr_id, notices in negative_cases:
            with self.subTest(case=label):
                idx, added_slot, _ = self._run_c1b_with_slots(
                    slot_notices={1: notices},
                    correction_event_id=corr_id,
                )
                self.assertTrue(added_slot, f"{label} should allocate a fresh slot")
                self.assertEqual(idx, 2)

    def _make_direct_c1b_discharge_store(
        self,
        *,
        slot_notices: list[dict],
        ended_replacements: dict[str | None, list[str]],
    ):
        class _Store:
            def __init__(self):
                self.status = "unserved"
                self.staged: list[dict] = []
                self.queries: list[str] = []
                self._rows: list[tuple] = []
                self.rowcount = 0

            def cursor(self):
                return nullcontext(self)

            @contextmanager
            def transaction(self):
                yield

            def execute(self, sql: str, params=()):
                q = " ".join(sql.split())
                self.queries.append(q)
                self._rows = []
                self.rowcount = 0
                if q == "SELECT spine.current_tenant()":
                    self._rows = [(TENANT,)]
                elif q.startswith("SELECT 1 FROM spine.cards"):
                    self._rows = [(1,)]
                elif q.startswith("UPDATE spine.audiences AS a SET status = 'discharged'"):
                    if "impact_snapshots" in q:
                        # Primary CAS refuses any harm_correction slot
                        self.rowcount = 0
                    else:
                        # Orphan CAS: check exact SQL predicates written in protect.py
                        forbids_null_corr = "n.correction_event_id IS NULL" in q
                        bad = any(
                            n["state"] not in ("withdrawn", "rejected")
                            or (forbids_null_corr and n.get("correction_event_id") is None)
                            or bool(n.get("has_deliveries"))
                            for n in slot_notices
                        )
                        if not bad and self.status == "unserved":
                            self.status = "discharged"
                            self.rowcount = 1
                elif q.startswith("SELECT a.status,"):
                    self._rows = [(self.status, None, True)]
                elif q.startswith("SELECT n.notice_id::text, n.state, n.correction_event_id::text"):
                    self._rows = [
                        (
                            n["notice_id"],
                            n["state"],
                            n.get("correction_event_id"),
                            bool(n.get("has_deliveries")),
                        )
                        for n in slot_notices
                    ]
                elif q.startswith("SELECT DISTINCT n2.notice_id::text"):
                    key = params[3] if len(params) >= 4 else None
                    self._rows = [(nid,) for nid in ended_replacements.get(key, [])]
                elif q.startswith("INSERT INTO spine.event_staging"):
                    self.staged.append(json.loads(params[2]))
                    self.rowcount = 1
                else:
                    raise AssertionError(f"unexpected SQL in direct-C1b discharge store: {q}")

            def fetchone(self):
                return self._rows[0] if self._rows else None

            def fetchall(self):
                return list(self._rows)

        return _Store()

    def test_direct_c1b_superseded_orphan_slot_discharges_only_when_direct_replacement_told_first(self):
        for orphan_state in ("withdrawn", "rejected"):
            with self.subTest(orphan_state=orphan_state):
                store = self._make_direct_c1b_discharge_store(
                    slot_notices=[{
                        "notice_id": NOTICE_CONF,
                        "state": orphan_state,
                        "correction_event_id": None,
                        "has_deliveries": False,
                    }],
                    ended_replacements={None: [NOTICE_REP]},
                )
                with (
                    mock.patch.object(protect, "complete_protect") as cp,
                    mock.patch.object(
                        protect,
                        "confession_told_first",
                        return_value={"told_first": True, "holding": {}},
                    ),
                ):
                    res = protect.discharge_audience(
                        store,
                        tenant_id=TENANT,
                        card_id=CARD,
                        audience_idx=1,
                        actor_ref="dean-rivera",
                        reason="superseded direct-C1b zero-delivery orphan",
                    )
                self.assertEqual(res["status"], "discharged")
                self.assertEqual(store.status, "discharged")
                self.assertEqual(len(store.staged), 1)
                cp.assert_called_once()

        # Refused when NO direct-C1b replacement exists (even if a keyed replacement exists!)
        store_no_direct_rep = self._make_direct_c1b_discharge_store(
            slot_notices=[{
                "notice_id": NOTICE_CONF,
                "state": "withdrawn",
                "correction_event_id": None,
                "has_deliveries": False,
            }],
            ended_replacements={CORR_EVENT: [NOTICE_REP]},
        )
        with (
            mock.patch.object(protect, "complete_protect") as cp,
            mock.patch.object(
                protect,
                "confession_told_first",
                return_value={"told_first": True, "holding": {}},
            ),
        ):
            with self.assertRaisesRegex(ValueError, "harm_correction"):
                protect.discharge_audience(
                    store_no_direct_rep,
                    tenant_id=TENANT,
                    card_id=CARD,
                    audience_idx=1,
                    actor_ref="dean-rivera",
                    reason="keyed replacement must not discharge direct-C1b orphan",
                )
        self.assertEqual(store_no_direct_rep.status, "unserved")
        cp.assert_not_called()

        # Refused when replacement direct-C1b has told_first=False
        store_unreached = self._make_direct_c1b_discharge_store(
            slot_notices=[{
                "notice_id": NOTICE_CONF,
                "state": "withdrawn",
                "correction_event_id": None,
                "has_deliveries": False,
            }],
            ended_replacements={None: [NOTICE_REP]},
        )
        with (
            mock.patch.object(protect, "complete_protect") as cp,
            mock.patch.object(
                protect,
                "confession_told_first",
                return_value={"told_first": False, "holding": {"unreached": 1}},
            ),
        ):
            with self.assertRaisesRegex(ValueError, "harm_correction"):
                protect.discharge_audience(
                    store_unreached,
                    tenant_id=TENANT,
                    card_id=CARD,
                    audience_idx=1,
                    actor_ref="dean-rivera",
                    reason="replacement not told_first yet",
                )
        self.assertEqual(store_unreached.status, "unserved")
        cp.assert_not_called()

        # Refused when direct-C1b orphan carries any delivery row
        store_deliveries = self._make_direct_c1b_discharge_store(
            slot_notices=[{
                "notice_id": NOTICE_CONF,
                "state": "withdrawn",
                "correction_event_id": None,
                "has_deliveries": True,
            }],
            ended_replacements={None: [NOTICE_REP]},
        )
        with (
            mock.patch.object(protect, "complete_protect") as cp,
            mock.patch.object(
                protect,
                "confession_told_first",
                return_value={"told_first": True, "holding": {}},
            ),
        ):
            with self.assertRaisesRegex(ValueError, "harm_correction"):
                protect.discharge_audience(
                    store_deliveries,
                    tenant_id=TENANT,
                    card_id=CARD,
                    audience_idx=1,
                    actor_ref="dean-rivera",
                    reason="orphan with deliveries must never discharge",
                )
        self.assertEqual(store_deliveries.status, "unserved")
        cp.assert_not_called()


class Issue3147LineageParityTest(unittest.TestCase):
    def test_active_correction_holds_joins_approvals_and_impact_snapshots_lineage(self):
        captured: list[str] = []

        class _Cur:
            def __init__(self):
                self._rows: list[tuple] = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, sql: str, _params=()):
                q = " ".join(sql.split())
                captured.append(q)
                self._rows = []
                if q == "SELECT spine.current_tenant()":
                    self._rows = [(TENANT,)]
                elif q.startswith("SELECT e.event_id::text,"):
                    self._rows = []
                elif q.startswith("SELECT CASE WHEN jsonb_typeof(payload->'harmed_recipients')"):
                    self._rows = []
                elif q.startswith("SELECT count(*) FROM spine.staging_quarantine"):
                    self._rows = [(0,)]
                elif q.startswith("SELECT n.notice_id::text, n.correction_event_id::text"):
                    self._rows = [(NOTICE_CONF, None)]
                else:
                    raise AssertionError(f"unexpected SQL: {q}")

            def fetchone(self):
                return self._rows[0] if self._rows else None

            def fetchall(self):
                return list(self._rows)

        class _Conn:
            def cursor(self):
                return _Cur()

        with mock.patch.object(
            correction_mod,
            "confession_told_first",
            return_value={"told_first": False, "holding": {"reach_unreadable": 0}},
        ):
            holds = correction_mod.active_correction_holds(
                _Conn(), tenant_id=TENANT, card_id=CARD
            )
        self.assertEqual(
            holds,
            [{
                "correction_event_id": None,
                "notice_id": NOTICE_CONF,
                "reason": "reach_unreadable",
                "people": 0,
            }],
        )
        ended_sql = [q for q in captured if q.startswith("SELECT n.notice_id::text, n.correction_event_id::text")]
        self.assertEqual(len(ended_sql), 1)
        sql = ended_sql[0]
        self.assertIn("LEFT JOIN spine.approvals", sql)
        self.assertIn("LEFT JOIN spine.impact_snapshots", sql)
        self.assertIn("COALESCE(s.harm_correction, FALSE)", sql)
        self.assertIn(aggregate_cap._UUID_REGEX, sql)

    def test_event_approval_uuid_guards_superseded_leg_against_non_uuid_approval_id(self):
        expr = protect._EVENT_APPROVAL_UUID
        # Must independently regex-guard `superseded_approval_id` inside an
        # outer COALESCE so a non-UUID `approval_id` never shadows a valid
        # `superseded_approval_id`!
        self.assertTrue(
            expr.startswith("COALESCE("),
            f"_EVENT_APPROVAL_UUID must wrap guarded legs in outer COALESCE: {expr}",
        )
        self.assertGreaterEqual(
            expr.count(aggregate_cap._UUID_REGEX),
            2,
            f"_EVENT_APPROVAL_UUID must regex-guard both legs independently: {expr}",
        )
        self.assertRegex(
            expr,
            r"CASE WHEN NULLIF\(btrim\(ev\.payload->>'superseded_approval_id'\), ''\)\s*~\*",
        )


if __name__ == "__main__":
    unittest.main()
