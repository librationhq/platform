"""Batch 53A-1 unit tests for `[P0] #3143` and `[P0] #3144` in `packages/spine/retention.py`.

Covers:
  1. [P0] #3143 — `_backfill_clock_start()` / `_backfill_missing_clocks()` MUST
                  anchor strictly to server-recorded `received_at` (matching
                  `intake.py`'s clock anchor), NEVER trusting caller/channel-
                  supplied `provenance->>'time'`:
                  (a) past forged `provenance["time"] = "2000-01-01T00:00:00Z"`
                      cannot cause immediate 365d early evidence spoliation;
                  (b) future forged `provenance["time"] = "2099-12-31T23:59:59Z"`
                      cannot freeze deletion for 74 years across a shared slice;
                  (c) non-UTC aware `received_at` converts to UTC; `None` / naive
                      `received_at` still fails closed with `ValueError`.
  2. [P0] #3144 — `_is_genuine_self_lift()` / `lift_legal_hold()` authority-
                  granting self-lift check MUST resolve `placed_by` strictly to
                  at most ONE `spine.operators` row by exact case-sensitive
                  `handle` or exact canonical UUID `operator_id` (never
                  `.casefold()`-merging distinct case-colliding operators):
                  (a) case-distinct operators (`op_1` `"Dean-Rivera"` vs `op_2`
                      `"dean-rivera"`): implicated `"dean-rivera"` attempting
                      to lift `"Dean-Rivera"`'s broad hold (`visible_cards == []`)
                      fails with flat `LookupError` and cannot probe
                      `already lifted` or `cannot precede placed_at`;
                  (b) spoofing `lifted_by="Dean-Rivera"` with `op_2` session
                      GUCs (`app.operator_id`, `app.reader_operator_id`,
                      `app.reader_seat`, `app.operator_ref`) fails with flat
                      `LookupError`;
                  (c) whitespace, control, invisible, or wrapped-UUID GUC /
                      handle tokens fail closed (`False` / flat `LookupError`);
                  (d) ambiguous `placed_by` colliding across two operator rows
                      (handle == another operator's UUID) fails closed;
                  (e) unlinked `placed_by` not in `spine.operators` matches
                      ONLY exact case-sensitive string (never case-folded);
                  (f) genuine exact self-lift (`"Dean-Rivera"` with `op_1`
                      handle/UUID GUCs, or hold placed by `op_1`'s canonical
                      UUID) succeeds and preserves protective card hold;
                  (g) W6-3 denial (`_elevated_implicated_card_ids`) remains
                      fail-closed and case-folded.

Fictional data only (`@example.edu`).
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import json
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import uuid

import psycopg

from packages.spine import retention

T1 = "00000000-0000-4000-8000-000000005301"
CARD_ELEV = "00000000-0000-4000-8000-0000000053c1"
REP_PAST = "00000000-0000-4000-8000-0000000053a1"
REP_FUTURE = "00000000-0000-4000-8000-0000000053a2"
DEK_1 = "00000000-0000-4000-8000-0000000053d1"
CLK_1 = "00000000-0000-4000-8000-0000000053e1"
HOLD_1 = "00000000-0000-4000-8000-0000000053f1"
OP_UPPER_ID = "00000000-0000-4000-8000-000000005311"
OP_LOWER_ID = "00000000-0000-4000-8000-000000005312"

RECV_T0 = datetime(2026, 12, 15, 10, 0, 0, tzinfo=timezone.utc)
DAYS_365 = 365 * 86400


class _ScriptedCursor:
    def __init__(self, handlers, connection=None):
        self.handlers = handlers
        self.connection = connection
        self.executed: list[tuple[str, object]] = []
        self._result: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        norm = " ".join(str(sql).split())
        self.executed.append((norm, params))
        for predicate, action in self.handlers:
            if predicate(norm, params):
                res = action(norm, params) if callable(action) else action
                self._result = list(res) if res is not None else []
                return
        self._result = []

    def fetchone(self):
        return self._result[0] if self._result else None

    def fetchall(self):
        return list(self._result)


class _ScriptedConn:
    def __init__(
        self,
        handlers,
        *,
        autocommit: bool = True,
        isolation_level=None,
        transaction_status=psycopg.pq.TransactionStatus.IDLE,
    ):
        self.handlers = handlers
        self.closed = False
        self.autocommit = autocommit
        self.isolation_level = isolation_level
        self.info = SimpleNamespace(transaction_status=transaction_status)
        self.executed: list[tuple[str, object]] = []
        self.tx_committed = 0
        self.tx_rolled_back = 0

    def cursor(self):
        cur = _ScriptedCursor(self.handlers, connection=self)
        orig_exec = cur.execute

        def tracked(sql, params=None):
            orig_exec(sql, params)
            self.executed.append(cur.executed[-1])

        cur.execute = tracked
        return cur

    @contextmanager
    def transaction(self):
        try:
            yield
        except BaseException:
            self.tx_rolled_back += 1
            raise
        self.tx_committed += 1


def _operator_rows_case_pair() -> list[tuple[str, str]]:
    return [
        (OP_UPPER_ID, "Dean-Rivera"),
        (OP_LOWER_ID, "dean-rivera"),
    ]


def _base_handlers(*, tenant: str = T1, op_id: str = OP_LOWER_ID):
    return [
        (lambda sql, _p: "SHOW transaction_isolation" in sql, [("read committed",)]),
        (lambda sql, _p: "spine.current_tenant()" in sql, [(tenant,)]),
        (
            lambda sql, _p: "FROM spine.operators" in sql and "FOR SHARE" in sql,
            [(True, op_id)],
        ),
        (
            lambda sql, _p: "SELECT operator_id, handle FROM spine.operators" in sql,
            _operator_rows_case_pair(),
        ),
        (lambda sql, _p: "pg_try_advisory_xact_lock" in sql, [(True,)]),
    ]


class Issue3143BackfillClockStartTest(unittest.TestCase):
    """[P0] #3143: `_backfill_clock_start` / `_backfill_missing_clocks` ignore `provenance.time`."""

    def test_backfill_clock_start_ignores_past_and_future_forged_provenance_time(self):
        for forged in (
            "2000-01-01T00:00:00Z",
            "2099-12-31T23:59:59Z",
            "2010-06-01T00:00:00+00:00",
            "2050-01-01T12:00:00-05:00",
            "not-a-timestamp",
            None,
        ):
            self.assertEqual(
                retention._backfill_clock_start(RECV_T0, forged),
                RECV_T0,
                f"forged provenance_time={forged!r} must never override server received_at",
            )

    def test_backfill_clock_start_normalizes_aware_non_utc_and_refuses_none_or_naive(self):
        offset_minus_5 = timezone(timedelta(hours=-5))
        aware_local = datetime(2026, 12, 15, 5, 0, 0, tzinfo=offset_minus_5)
        self.assertEqual(
            retention._backfill_clock_start(aware_local, "2000-01-01T00:00:00Z"),
            RECV_T0,
        )
        for bad_received in (
            None,
            datetime(2026, 12, 15, 10, 0, 0),  # naive
            "2026-12-15T10:00:00Z",
        ):
            with self.assertRaises(ValueError, msg=f"must refuse received_at={bad_received!r}"):
                retention._backfill_clock_start(
                    bad_received,  # type: ignore[arg-type]
                    "2026-12-15T10:00:00Z",
                )

    def test_backfill_missing_clocks_prevents_early_spoliation_and_74y_freeze(self):
        """365d policy + forged past (2000-01-01Z) and future (2099-12-31Z) provenance.time
        BOTH anchor strictly to server `received_at` (2026-12-15T10:00:00Z + 365d)."""
        inserted: dict[str, datetime] = {}
        conn = _ScriptedConn(
            [
                (
                    lambda sql, _p: "FROM spine.retention_policies" in sql,
                    [("pol-365d", DAYS_365)],
                ),
                (
                    lambda sql, _p: "FROM spine.reports r WHERE r.tenant_id" in sql,
                    [
                        (REP_PAST, RECV_T0, "2000-01-01T00:00:00Z"),
                        (REP_FUTURE, RECV_T0, "2099-12-31T23:59:59Z"),
                    ],
                ),
                (
                    lambda sql, _p: "INSERT INTO spine.retention_clocks" in sql,
                    lambda _s, p: inserted.__setitem__(p[1], p[4]) or [(CLK_1,)],
                ),
            ]
            + _base_handlers()
        )
        attached = retention._backfill_missing_clocks(conn, tenant_id=T1)
        self.assertEqual(attached, 2)
        expected_expiry = RECV_T0 + timedelta(days=365)
        self.assertEqual(inserted[f"report:{REP_PAST}"], expected_expiry)
        self.assertEqual(inserted[f"report:{REP_FUTURE}"], expected_expiry)
        # Neither is due immediately at RECV_T0 + 1h, and both expire after 365d!
        self.assertGreater(inserted[f"report:{REP_PAST}"], RECV_T0 + timedelta(hours=1))
        self.assertLessEqual(inserted[f"report:{REP_FUTURE}"], RECV_T0 + timedelta(days=366))


class Issue3144ExactSelfLiftAuthorityTest(unittest.TestCase):
    """[P0] #3144: `_is_genuine_self_lift` / `lift_legal_hold` reject case-colliding seats."""

    def _elevated_handler(self, card_id: str, implicated_refs: list[str]):
        return (
            lambda sql, p: "implicated_refs" in sql and "shield_level = 'elevated'" in sql,
            lambda _sql, p: [(card_id, implicated_refs)] if card_id in (p[1] or ()) else [],
        )

    def test_is_genuine_self_lift_rejects_case_distinct_operator_and_guc_spoof(self):
        cur = _ScriptedCursor(_base_handlers(op_id=OP_LOWER_ID))
        # (a) Implicated lowercase "dean-rivera" (op_2) attempting to lift "Dean-Rivera" (op_1)'s hold
        self.assertFalse(
            retention._is_genuine_self_lift(
                cur,
                tenant_id=T1,
                placed_by="Dean-Rivera",
                raw_handle="dean-rivera",
                actor="dean-rivera",
                operator_id=OP_LOWER_ID,
                session_gucs=("dean-rivera", None, None, OP_LOWER_ID),
            )
        )
        # (b) Spoofing lifted_by="Dean-Rivera" while session GUC carries op_2's operator_id or handle
        for bad_gucs in (
            (None, None, None, OP_LOWER_ID),
            (None, None, OP_LOWER_ID, None),
            ("dean-rivera", None, None, None),
            (None, "dean-rivera", None, None),
            ("Dean-Rivera", None, None, OP_LOWER_ID),
            ("dean-rivera", None, None, OP_UPPER_ID),
            ("DEAN-RIVERA", None, None, None),
        ):
            self.assertFalse(
                retention._is_genuine_self_lift(
                    cur,
                    tenant_id=T1,
                    placed_by="Dean-Rivera",
                    raw_handle="Dean-Rivera",
                    actor="Dean-Rivera",
                    operator_id=OP_UPPER_ID,
                    session_gucs=bad_gucs,
                ),
                f"must reject spoofed session_gucs={bad_gucs!r}",
            )

    def test_is_genuine_self_lift_rejects_whitespace_control_invisible_and_wrapped_uuid_tokens(self):
        cur = _ScriptedCursor(_base_handlers(op_id=OP_UPPER_ID))
        bad_tokens = (
            "   ",
            " Dean-Rivera",
            "Dean-Rivera ",
            "\u200bDean-Rivera",
            "Dean-Rivera\x00",
            "Dean-Rivera\n",
            f"urn:uuid:{OP_UPPER_ID}",
            f"{{{OP_UPPER_ID}}}",
            OP_UPPER_ID.replace("-", ""),
            12345,
        )
        for bad in bad_tokens:
            self.assertFalse(
                retention._is_genuine_self_lift(
                    cur,
                    tenant_id=T1,
                    placed_by="Dean-Rivera",
                    raw_handle="Dean-Rivera",
                    actor="Dean-Rivera",
                    operator_id=OP_UPPER_ID,
                    session_gucs=(bad, None, None, None),
                ),
                f"must reject non-exact session GUC token {bad!r}",
            )
        # Padded raw_handle must also fail closed
        self.assertFalse(
            retention._is_genuine_self_lift(
                cur,
                tenant_id=T1,
                placed_by="Dean-Rivera",
                raw_handle=" Dean-Rivera ",
                actor="Dean-Rivera",
                operator_id=OP_UPPER_ID,
                session_gucs=(None, None, None, None),
            )
        )

    def test_is_genuine_self_lift_fails_closed_on_ambiguous_handle_uuid_collision_and_unlinked_case(self):
        # (a) Ambiguous collision: op_2's handle literally equals op_1's operator_id UUID
        ambig_cur = _ScriptedCursor(
            [
                (
                    lambda sql, _p: "SELECT operator_id, handle FROM spine.operators" in sql,
                    [
                        (OP_UPPER_ID, "Dean-Rivera"),
                        (OP_LOWER_ID, OP_UPPER_ID),
                    ],
                )
            ]
        )
        self.assertFalse(
            retention._is_genuine_self_lift(
                ambig_cur,
                tenant_id=T1,
                placed_by=OP_UPPER_ID,
                raw_handle="Dean-Rivera",
                actor="Dean-Rivera",
                operator_id=OP_UPPER_ID,
                session_gucs=(None, None, None, None),
            )
        )
        # op_2 trying to lift op_1's hold using handle == op_1's UUID is also rejected by operator_id mismatch
        self.assertFalse(
            retention._is_genuine_self_lift(
                ambig_cur,
                tenant_id=T1,
                placed_by="Dean-Rivera",
                raw_handle=OP_UPPER_ID,
                actor=OP_UPPER_ID,
                operator_id=OP_LOWER_ID,
                session_gucs=(None, None, None, None),
            )
        )

        # (b) Unlinked placed_by not in spine.operators: exact match only (never case-folded)
        empty_cur = _ScriptedCursor(
            [
                (
                    lambda sql, _p: "SELECT operator_id, handle FROM spine.operators" in sql,
                    [],
                )
            ]
        )
        self.assertFalse(
            retention._is_genuine_self_lift(
                empty_cur,
                tenant_id=T1,
                placed_by="Legacy-Dean",
                raw_handle="legacy-dean",
                actor="legacy-dean",
                operator_id=None,
                session_gucs=(None, None, None, None),
            )
        )
        self.assertTrue(
            retention._is_genuine_self_lift(
                empty_cur,
                tenant_id=T1,
                placed_by="Legacy-Dean",
                raw_handle="Legacy-Dean",
                actor="Legacy-Dean",
                operator_id=None,
                session_gucs=("Legacy-Dean", "", None, None),
            )
        )

    def test_is_genuine_self_lift_allows_exact_operator_and_canonical_uuid_match(self):
        cur = _ScriptedCursor(_base_handlers(op_id=OP_UPPER_ID))
        # Exact handle + matching GUCs (both handle and canonical UUID, plus empty/None slots)
        self.assertTrue(
            retention._is_genuine_self_lift(
                cur,
                tenant_id=T1,
                placed_by="Dean-Rivera",
                raw_handle="Dean-Rivera",
                actor="Dean-Rivera",
                operator_id=OP_UPPER_ID,
                session_gucs=("Dean-Rivera", "", uuid.UUID(OP_UPPER_ID), OP_UPPER_ID),
            )
        )
        # Hold placed by canonical UUID of op_1, lifted by op_1 exact handle + UUID
        self.assertTrue(
            retention._is_genuine_self_lift(
                cur,
                tenant_id=T1,
                placed_by=OP_UPPER_ID,
                raw_handle="Dean-Rivera",
                actor="Dean-Rivera",
                operator_id=OP_UPPER_ID,
                session_gucs=("Dean-Rivera", None, None, OP_UPPER_ID.upper()),
            )
        )

    def test_lift_legal_hold_blocks_case_distinct_operator_with_flat_lookup_and_no_oracles(self):
        """End-to-end unit witness through `lift_legal_hold()`:
        - Implicated `dean-rivera` (op_2) lifting `Dean-Rivera` (op_1)'s broad hold
          with `visible_cards == []` gets flat `LookupError` across active,
          already-lifted, and backdated calls (zero state/timestamp oracle).
        - Spoofing `lifted_by='Dean-Rivera'` with `app.operator_id = op_2` gets
          flat `LookupError`.
        - Genuine exact self-lift by `Dean-Rivera` (op_1) succeeds and installs
          a protective `WORKER_ACTOR_REF` card hold on `CARD_ELEV`."""
        due_t = RECV_T0 + timedelta(days=1)

        for scope in (
            {"kind": "tenant"},
            {"kind": "person", "person_ref": "shielded-reporter@example.edu"},
        ):
            # (1) Active, already-lifted, and backdated attempts by implicated op_2 -> flat LookupError
            for lifted_at_val, probe_now in (
                (None, due_t),
                (due_t, due_t + timedelta(hours=1)),
                (None, RECV_T0 - timedelta(hours=1)),
            ):
                conn_op2 = _ScriptedConn(
                    [
                        (
                            lambda sql, _p: "current_setting('app.reader_seat'" in sql,
                            [("dean-rivera", None, None, OP_LOWER_ID)],
                        ),
                        self._elevated_handler(CARD_ELEV, [OP_LOWER_ID]),
                        (
                            lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                            [(scope, RECV_T0, lifted_at_val, "Dean-Rivera", None)],
                        ),
                        (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_ELEV,)]),
                    ]
                    + _base_handlers(op_id=OP_LOWER_ID)
                )
                with patch("packages.spine.retention.holds_role", return_value=True):
                    with self.assertRaises(LookupError) as ctx:
                        retention.lift_legal_hold(
                            conn_op2,
                            tenant_id=T1,
                            hold_id=HOLD_1,
                            lifted_by="dean-rivera",
                            reason="Fictional case-colliding lift attempt.",
                            now=probe_now,
                        )
                self.assertEqual(str(ctx.exception), f"no legal hold {HOLD_1!r} in tenant {T1}")
                self.assertFalse(any("UPDATE spine.legal_holds" in s for s, _ in conn_op2.executed))

            # (2) Spoofed lifted_by="Dean-Rivera" with session GUC app.operator_id = OP_LOWER_ID -> flat LookupError
            conn_spoof = _ScriptedConn(
                [
                    (
                        lambda sql, _p: "current_setting('app.reader_seat'" in sql,
                        [(None, None, None, OP_LOWER_ID)],
                    ),
                    self._elevated_handler(CARD_ELEV, [OP_LOWER_ID]),
                    (
                        lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                        [(scope, RECV_T0, None, "Dean-Rivera", None)],
                    ),
                    (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_ELEV,)]),
                ]
                + _base_handlers(op_id=OP_UPPER_ID)
            )
            with patch("packages.spine.retention.holds_role", return_value=True):
                with self.assertRaises(LookupError) as ctx_s:
                    retention.lift_legal_hold(
                        conn_spoof,
                        tenant_id=T1,
                        hold_id=HOLD_1,
                        lifted_by="Dean-Rivera",
                        reason="Fictional GUC spoof attempt.",
                        now=due_t,
                    )
            self.assertEqual(str(ctx_s.exception), f"no legal hold {HOLD_1!r} in tenant {T1}")
            self.assertFalse(any("UPDATE spine.legal_holds" in s for s, _ in conn_spoof.executed))

            # (3) Genuine exact self-lift by Dean-Rivera (op_1) succeeds & installs protective card hold
            inserted_holds: list[tuple] = []
            conn_self = _ScriptedConn(
                [
                    (
                        lambda sql, _p: "current_setting('app.reader_seat'" in sql,
                        [("Dean-Rivera", None, None, OP_UPPER_ID)],
                    ),
                    self._elevated_handler(CARD_ELEV, [OP_UPPER_ID]),
                    (
                        lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                        [(scope, RECV_T0, None, "Dean-Rivera", None)],
                    ),
                    (
                        lambda sql, _p: "INSERT INTO spine.legal_holds" in sql,
                        lambda _s, p: inserted_holds.append(p) or [(p[5], p[4])],
                    ),
                    (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_ELEV,)]),
                ]
                + _base_handlers(op_id=OP_UPPER_ID)
            )
            with patch("packages.spine.retention.holds_role", return_value=True):
                res = retention.lift_legal_hold(
                    conn_self,
                    tenant_id=T1,
                    hold_id=HOLD_1,
                    lifted_by="Dean-Rivera",
                    reason="Fictional genuine exact self-lift.",
                    now=due_t,
                )
            self.assertEqual(res["lifted_by"], "Dean-Rivera")
            self.assertEqual(res["affected_cards"], [])
            self.assertEqual(len(inserted_holds), 1)
            self.assertEqual(json.loads(inserted_holds[0][1]), {"kind": "card", "card_id": CARD_ELEV})
            self.assertEqual(inserted_holds[0][2], retention.WORKER_ACTOR_REF)

    def test_w63_denial_remains_fail_closed_case_folded(self):
        """W6-3 implication denial still blocks case-folded/canonicalized refs."""
        cur = _ScriptedCursor(
            [
                self._elevated_handler(CARD_ELEV, ["DEAN-RIVERA"]),
            ]
            + _base_handlers(op_id=OP_LOWER_ID)
        )
        blocked = retention._elevated_implicated_card_ids(
            cur,
            tenant_id=T1,
            card_ids=[CARD_ELEV],
            raw_handle="dean-rivera",
            actor="dean-rivera",
            operator_id=OP_LOWER_ID,
            session_gucs=(None, None, None, None),
        )
        self.assertEqual(blocked, {CARD_ELEV})

    def test_uuid_only_guc_slots_reject_handle_strings(self):
        """`session_gucs[2]` (`app.reader_operator_id`) and `session_gucs[3]`
        (`app.operator_id`) enforce `uuid_only=True` and reject handle strings."""
        cur = _ScriptedCursor(_base_handlers(op_id=OP_UPPER_ID))
        for bad_gucs, label in (
            ((None, None, "Dean-Rivera", None), "app.reader_operator_id carrying handle"),
            ((None, None, None, "Dean-Rivera"), "app.operator_id carrying handle"),
            (("Dean-Rivera", None, "Dean-Rivera", OP_UPPER_ID), "slot 2 handle alongside valid slot 0/3"),
            (("Dean-Rivera", None, OP_UPPER_ID, "Dean-Rivera"), "slot 3 handle alongside valid slot 0/2"),
        ):
            self.assertFalse(
                retention._is_genuine_self_lift(
                    cur,
                    tenant_id=T1,
                    placed_by="Dean-Rivera",
                    raw_handle="Dean-Rivera",
                    actor="Dean-Rivera",
                    operator_id=OP_UPPER_ID,
                    session_gucs=bad_gucs,
                ),
                f"must reject {label}: {bad_gucs!r}",
            )

    def test_cross_operator_uuid_handle_collision_all_four_vectors_and_already_lifted_oracle(self):
        """[P1] Cross-operator UUID-handle collision (`op_2.handle == op_1.operator_id`
        in lower or upper hex) fails closed across all 4 vectors (active + already-lifted):
          1. lower-reader_seat: op_2=(OP2, OP1_ID), GUC reader_seat=OP1_ID
          2. upper-reader_seat: op_2=(OP2, OP1_ID.upper()), GUC reader_seat=OP1_ID.upper()
          3. lower-operator_ref: op_2=(OP2, OP1_ID), GUC operator_ref=OP1_ID
          4. uuid-placed-upper-handle: op_2=(OP2, OP1_ID.upper()), placed_by=OP1_ID
        """
        due_t = RECV_T0 + timedelta(days=1)
        cases = (
            (
                "lower-reader_seat",
                OP_UPPER_ID,
                "Dean-Rivera",
                (OP_UPPER_ID, None, None, None),
            ),
            (
                "upper-reader_seat",
                OP_UPPER_ID.upper(),
                "Dean-Rivera",
                (OP_UPPER_ID.upper(), None, None, None),
            ),
            (
                "lower-operator_ref",
                OP_UPPER_ID,
                "Dean-Rivera",
                (None, OP_UPPER_ID, None, None),
            ),
            (
                "uuid-placed-upper-handle",
                OP_UPPER_ID.upper(),
                OP_UPPER_ID,
                (None, None, None, None),
            ),
        )

        for label, op2_handle, placed_by_val, guc_tuple in cases:
            collision_rows = [
                (OP_UPPER_ID, "Dean-Rivera"),
                (OP_LOWER_ID, op2_handle),
            ]
            # Direct `_is_genuine_self_lift` check (both with and without operator_id)
            for passed_op_id in (OP_UPPER_ID, None):
                cur = _ScriptedCursor(
                    [
                        (
                            lambda sql, _p: "SELECT operator_id, handle FROM spine.operators" in sql,
                            collision_rows,
                        ),
                    ]
                )
                self.assertFalse(
                    retention._is_genuine_self_lift(
                        cur,
                        tenant_id=T1,
                        placed_by=placed_by_val,
                        raw_handle="Dean-Rivera",
                        actor="Dean-Rivera",
                        operator_id=passed_op_id,
                        session_gucs=guc_tuple,
                    ),
                    f"direct _is_genuine_self_lift must fail closed for {label} (op_id={passed_op_id})",
                )

            # End-to-end `lift_legal_hold()` check: active AND already-lifted AND backdated
            # MUST ALL raise flat LookupError (zero state/timestamp oracle, zero UPDATE)!
            for lifted_at_val, probe_now, state_label in (
                (None, due_t, "active"),
                (due_t, due_t + timedelta(hours=1), "already-lifted"),
                (None, RECV_T0 - timedelta(hours=1), "backdated"),
            ):
                conn = _ScriptedConn(
                    [
                        (
                            lambda sql, _p: "current_setting('app.reader_seat'" in sql,
                            [guc_tuple],
                        ),
                        self._elevated_handler(CARD_ELEV, [OP_LOWER_ID]),
                        (
                            lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                            [({"kind": "tenant"}, RECV_T0, lifted_at_val, placed_by_val, None)],
                        ),
                        (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_ELEV,)]),
                        (
                            lambda sql, _p: "SELECT operator_id, handle FROM spine.operators" in sql,
                            collision_rows,
                        ),
                    ]
                    + _base_handlers(op_id=OP_UPPER_ID)
                )
                with patch("packages.spine.retention.holds_role", return_value=True):
                    with self.assertRaises(
                        LookupError, msg=f"{label} ({state_label}) must raise flat LookupError"
                    ) as ctx:
                        retention.lift_legal_hold(
                            conn,
                            tenant_id=T1,
                            hold_id=HOLD_1,
                            lifted_by="Dean-Rivera",
                            reason="Fictional UUID-handle collision spoof attempt.",
                            now=probe_now,
                        )
                self.assertEqual(str(ctx.exception), f"no legal hold {HOLD_1!r} in tenant {T1}")
                self.assertFalse(any("UPDATE spine.legal_holds" in s for s, _ in conn.executed))


if __name__ == "__main__":
    unittest.main()
