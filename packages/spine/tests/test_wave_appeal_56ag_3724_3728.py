"""Zero-DB red-first regression tests for Batch 56AG `appeal.py` + `record_requests.py`.

Covers:
  - #3724 [P0] W6-3 (`appeal.py`):
      * delegates to `console.ledger._canonical_seat_ref_parts` with per-operator
        exact-case matching (never fusing case-distinct 0092 operators
        `Shield-Officer` vs `shield-officer` via `casefold()`).
      * fixed-point multi-hop UUID-handle alias expansion (scan-order independent).
      * fail closed on `seat=None` or blank/invisible/unparseable `seat` on ANY
        elevated appeal (`open_appeals`, `_appeal_hidden_from_seat`,
        `_seat_matches_implicated`).
      * distinguish `implicated_refs is None / []` (pre-routing, shield-only) from
        non-empty `implicated_refs` containing blank/invisible/NULL/unparseable
        elements (corrupted -> fail closed for ALL callers including shield seats).
      * check container type BEFORE emptiness so bare `""`/`b""`/dict/non-iterables
        never silently collapse to `set()`.
  - #3727 [P0] W6-3 (`appeal.py`):
      * all 9 appeal-elevation SQL predicates (`_route`, `_same_words`,
        `open_appeal`, `_settle`, `_ELIGIBLE_ACTIVE_HOLDER_SQL`, `_locked`,
        `receipt`, `contests`, `open_appeals`) evaluate elevation AND union
        `implicated_refs` across BOTH `a.card_id` AND UUID-validated `#1063` born
        emergency card `a.concerns->'emergency'->>'card_id'`.
      * `has_pre_routing` across `{a.card_id, emergency_card_id}` hides from
        non-shield seats while still hiding from implicated shield seats.
      * `_hold_cards` lock set includes UUID-validated emergency `card_id` sorted
        before locking `cards -> reports FOR SHARE`.
  - #3726 [P1] (`record_requests.py` + `appeal.py`):
      * `_seats()` / `anyone_can_read()` folded into ONE atomic SQL query over
        `r.role IN ('shield_officer', 'shield_backup')`.
      * `_read_snapshot(conn)` wraps `her_state_with_tie()`, `list_requests()`,
        `fictional()`, and `appeal.open_appeals()`; refuses `conn=None`, `closed`,
        `broken`, `INERROR`/`ACTIVE`/`UNKNOWN`; opens `REPEATABLE READ, READ ONLY`
        on `IDLE` for multi-statement or `autocommit=False`.
      * `record_requests._assert_read_committed()` checks `conn.isolation_level`.
  - #3725 [P1] (`appeal.py`):
      * `_SQL_STRIP_SEAT_RE` synced to `reasons.SQL_INVISIBLE_CHARS_REGEX` +
        `_EXTRA_IGNORABLE_SEAT_CHARS`; SQL peels ONLY outer braces (never interior
        `translate(..., '{}', '')`).
      * `_redact_elevated_concerns()` requires exact `dict`, single-read locals,
        and `require_canonical_uuid` on `report_id`/`card_id` (zero raw prose).
      * `READ COMMITTED` + `operators FOR SHARE -> LOCK TABLE operator_roles IN
        SHARE MODE` before `cards -> reports FOR SHARE` on elevated shield paths,
        and `cards -> reports FOR SHARE` before collapse reads.
      * Pre-W6-3 `_hold_cards()` 503 oracle eliminated on hidden elevated
        `checked_cards` (uniform 409) and mid-wait retro-elevated hidden appeals
        (flat 404).
  - #3728 [P2] (`appeal.py` + `record_requests.py`):
      * `_MEMBER_ACTS`, `_NON_CONTESTED_ACTS`, `_FOLD_IGNORED_ACTS` frozen as
        `tuple`s; psycopg3 adapts `appeal.py` params cleanly and `_contested_sql`
        inlines `ARRAY[...]::text[]` so `paging.py` / `page_delivery.py` callers
        work identically without attempting to adapt a tuple.
      * `record_requests._clock_row()` requires `type(minutes) is Decimal` and
        `type(version) is int and version >= 1`.
      * `record_requests.sweep()` scrub predicate and `words_scrubbed_at` use
        `clock_timestamp()`.
"""
from __future__ import annotations

import unittest
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from decimal import Decimal
from unittest import mock

import psycopg
from psycopg._queries import PostgresQuery
from psycopg.adapt import Transformer

from packages.spine import appeal, reasons, record_requests

TENANT = "00000000-0000-4000-8000-000000005601"
APPEAL_ID = "00000000-0000-4000-8000-000000005611"
CARD_ID = "00000000-0000-4000-8000-000000005621"
EM_CARD_ID = "00000000-0000-4000-8000-000000005622"
OTHER_CARD_ID = "00000000-0000-4000-8000-000000005623"
REPORT_ID = "00000000-0000-4000-8000-000000005631"
EM_REPORT_ID = "00000000-0000-4000-8000-000000005632"
REQ_ID = "00000000-0000-4000-8000-000000005641"
FLOOD_ID = "00000000-0000-4000-8000-000000005642"
OP_UPPER = "00000000-0000-4000-8000-000000005651"
OP_LOWER = "00000000-0000-4000-8000-000000005652"
OP_A = "00000000-0000-4000-8000-000000005661"
OP_B = "00000000-0000-4000-8000-000000005662"
OP_C = "00000000-0000-4000-8000-000000005663"
OP_SHIELD = "00000000-0000-4000-8000-000000005671"
OP_BACKUP = "00000000-0000-4000-8000-000000005672"
OPENED_AT = datetime(2026, 12, 20, 6, 0, tzinfo=timezone.utc)
SECRET_WORDS = "Fictional sensitive appeal prose at example.edu +1-555-0142."


class _FakeInfo:
    def __init__(self, tx_status):
        self.transaction_status = tx_status


class _FakeCursor:
    def __init__(self, conn, handler):
        self.connection = conn
        self._handler = handler
        self._one = None
        self._all = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql, params=None):
        compact = " ".join(sql.split())
        self.connection.calls.append((compact, params))
        res = self._handler(compact, params)
        if isinstance(res, tuple) and len(res) == 2 and res[0] == "__rows__":
            self._all = list(res[1])
            self._one = self._all[0] if self._all else None
            self.rowcount = len(self._all)
        else:
            self._one = res
            self._all = [res] if res is not None else []
            self.rowcount = 1 if res is not None else 0

    def fetchone(self):
        return self._one

    def fetchall(self):
        return list(self._all)


class _FakeConn:
    def __init__(
        self,
        handler,
        *,
        tx_status=None,
        autocommit=False,
        closed=False,
        broken=False,
        isolation_level=None,
    ):
        self._handler = handler
        self.calls = []
        self.tx_entries = 0
        self.tx_exits = 0
        self.closed = closed
        self.broken = broken
        self.autocommit = autocommit
        self.isolation_level = isolation_level
        self.info = _FakeInfo(tx_status)
        self.cur = _FakeCursor(self, handler)

    def cursor(self):
        return self.cur

    @contextmanager
    def transaction(self):
        self.tx_entries += 1
        try:
            yield
        finally:
            self.tx_exits += 1


class Issue3724W63CanonicalizationAndFailClosedTest(unittest.TestCase):
    def test_case_distinct_0092_operators_never_fuse_via_casefold(self):
        ops = [(OP_UPPER, "Shield-Officer"), (OP_LOWER, "shield-officer")]
        alias_sets = appeal._operator_alias_sets(ops)
        self.assertFalse(
            appeal._seat_matches_implicated(
                "shield-officer", ["Shield-Officer"], alias_sets
            )
        )
        self.assertFalse(
            appeal._seat_matches_implicated("shield-officer", [OP_UPPER], alias_sets)
        )
        self.assertTrue(
            appeal._seat_matches_implicated("Shield-Officer", [OP_UPPER], alias_sets)
        )
        # Unknown case variant fails closed against both rows.
        self.assertTrue(
            appeal._seat_matches_implicated(
                "SHIELD-OFFICER", ["Shield-Officer"], alias_sets
            )
        )
        self.assertTrue(
            appeal._seat_matches_implicated(
                "shield-officer", ["SHIELD-OFFICER"], alias_sets
            )
        )

    def test_multi_hop_alias_expansion_is_fixed_point_and_scan_order_independent(self):
        # OP_A has handle OP_B; OP_B has handle OP_C; OP_C has handle "ops-lead"
        forward = [(OP_A, OP_B), (OP_B, OP_C), (OP_C, "ops-lead")]
        reverse = list(reversed(forward))
        for ops in (forward, reverse):
            alias_sets = appeal._operator_alias_sets(ops)
            with self.subTest(order="forward" if ops is forward else "reverse"):
                self.assertTrue(
                    appeal._seat_matches_implicated("ops-lead", [OP_A], alias_sets)
                )
                self.assertTrue(
                    appeal._seat_matches_implicated(OP_A, ["ops-lead"], alias_sets)
                )
                self.assertFalse(
                    appeal._seat_matches_implicated("shield-backup", [OP_A], alias_sets)
                )

    def test_seat_none_and_blank_invisible_fail_closed_on_populated_elevated(self):
        alias_sets = appeal._operator_alias_sets([(OP_SHIELD, "shield-officer")])
        for bad_seat in (None, "", "   ", "\u200b", "\u2800", "\u3164"):
            with self.subTest(seat=repr(bad_seat)):
                self.assertTrue(
                    appeal._seat_matches_implicated(
                        bad_seat, ["ops-lead"], alias_sets
                    )
                )
                dummy = _FakeConn(lambda _s, _p: (_ for _ in ()).throw(
                    AssertionError("no SQL expected for blank/None seat")
                ))
                self.assertTrue(
                    appeal._appeal_hidden_from_seat(
                        dummy.cur,
                        TENANT,
                        bad_seat,
                        elevated=True,
                        implicated_refs=["ops-lead"],
                        is_active_shield=True,
                        alias_sets=alias_sets,
                    )
                )
                row_conn = _FakeConn(
                    lambda sql, _p: (TENANT,)
                    if sql == "SELECT spine.current_tenant()"
                    else (
                        "__rows__",
                        [
                            (
                                APPEAL_ID, CARD_ID, "routed", "shield-officer",
                                {"report_id": REPORT_ID, "description": SECRET_WORDS},
                                OPENED_AT, "none", False, False, False,
                                True, ["ops-lead"], False, True,
                                [[OP_SHIELD, "shield-officer"]],
                            )
                        ],
                    )
                )
                self.assertEqual(
                    appeal.open_appeals(row_conn, tenant_id=TENANT, seat=bad_seat),
                    [],
                )

    def test_corrupted_non_empty_implicated_refs_fail_closed_even_for_shield_seats(self):
        for bad_refs in (
            [None],
            [""],
            ["   "],
            ["\u200b"],
            ["\u2800"],
            ["ops-lead", None],
            ["ops-lead", "   "],
            ["ops-lead", "\u2800"],
            [123],
        ):
            with self.subTest(refs=bad_refs):
                dummy = _FakeConn(lambda _s, _p: (True,))
                self.assertTrue(
                    appeal._appeal_hidden_from_seat(
                        dummy.cur,
                        TENANT,
                        "shield-officer",
                        elevated=True,
                        implicated_refs=bad_refs,
                        is_active_shield=True,
                        alias_sets=[],
                    )
                )
                row_conn = _FakeConn(
                    lambda sql, _p, _refs=bad_refs: (TENANT,)
                    if sql == "SELECT spine.current_tenant()"
                    else (
                        "__rows__",
                        [
                            (
                                APPEAL_ID, CARD_ID, "routed", "shield-officer",
                                {"report_id": REPORT_ID, "description": SECRET_WORDS},
                                OPENED_AT, "none", False, True, False,
                                True, _refs, True, True,
                                [[OP_SHIELD, "shield-officer"]],
                            )
                        ],
                    )
                )
                self.assertEqual(
                    appeal.open_appeals(
                        row_conn, tenant_id=TENANT, seat="shield-officer"
                    ),
                    [],
                )
                self.assertIsNone(
                    appeal._filter_elevated_holder(
                        "shield-officer",
                        elevated=True,
                        implicated_refs=bad_refs,
                        ops_raw=[[OP_SHIELD, "shield-officer"]],
                    )
                )
                # _route returns None on corrupted non-empty implicated_refs
                def route_handler(sql, _p, _refs=bad_refs):
                    if "SHOW transaction_isolation" in sql:
                        return ("read committed",)
                    if "FROM spine.operators o" in sql and "FOR SHARE" in sql:
                        return ("__rows__", [(OP_SHIELD,)])
                    if "LOCK TABLE spine.operator_roles IN SHARE MODE" in sql:
                        return None
                    if "shield_level <> 'default'" in sql:
                        return (True, _refs)
                    if "shield_officer" in sql:
                        return ("__rows__", [(OP_SHIELD, "shield-officer")])
                    raise AssertionError(f"Unexpected SQL: {sql}")

                self.assertIsNone(
                    appeal._route(
                        _FakeConn(route_handler).cur, TENANT, CARD_ID, anchored=True
                    )
                )

    def test_container_type_checked_before_emptiness(self):
        for bad_container in ("", b"", bytearray(), {}, memoryview(b""), 0, 123, object()):
            with self.subTest(container=repr(bad_container)):
                with self.assertRaises(ValueError):
                    appeal._canonical_implicated_set(bad_container)
        # Valid empty containers / None still mean pre-routing (empty set).
        for empty in (None, [], (), set(), frozenset()):
            self.assertEqual(appeal._canonical_implicated_set(empty), set())


class Issue3727EmergencyCardElevationAcrossAll9QueriesTest(unittest.TestCase):
    def _assert_checks_emergency_card(self, sql: str, label: str):
        compact = " ".join(sql.split())
        self.assertIn("emergency", compact, f"{label} missing emergency card check")
        self.assertIn("jsonb_typeof", compact, f"{label} missing jsonb_typeof guard")
        self.assertIn("shield_level <> 'default'", compact, f"{label} missing elevation")
        self.assertIn("implicated_refs", compact, f"{label} missing implicated_refs")
        self.assertIn("card_id", compact, f"{label} missing card_id")

    def test_eligible_active_holder_sql_unions_emergency_card(self):
        self._assert_checks_emergency_card(
            appeal._ELIGIBLE_ACTIVE_HOLDER_SQL, "_ELIGIBLE_ACTIVE_HOLDER_SQL"
        )

    def test_all_remaining_8_queries_union_emergency_card(self):
        # 1. _route (with emergency_card_id)
        conn_route = _FakeConn(
            lambda sql, _p: (True, ["shield-officer"])
            if "shield_level <> 'default'" in sql
            else ("read committed",)
            if "SHOW transaction_isolation" in sql
            else ("__rows__", [(OP_SHIELD, "shield-officer"), (OP_BACKUP, "shield-backup")])
            if "shield_officer" in sql or "SELECT operator_id, handle" in sql
            else ("__rows__", [(OP_SHIELD,)])
            if "FROM spine.operators o" in sql
            else None
        )
        got = appeal._route(
            conn_route.cur, TENANT, CARD_ID, anchored=True, emergency_card_id=EM_CARD_ID
        )
        self.assertEqual(got, "shield-backup")
        route_sql, route_params = next(
            (q, p) for q, p in conn_route.calls if "shield_level <> 'default'" in q
        )
        self.assertIn("ANY(", route_sql)
        # Regression: mixed uuid.UUID + str (as returned by PG18 card_id +
        # emergency["card_id"]) must normalize to homogeneous types so psycopg3
        # never raises DataError: cannot dump lists of mixed types.
        conn_mixed = _FakeConn(
            lambda sql, _p: (False, None)
            if "shield_level <> 'default'" in sql
            else None
        )
        appeal._route(
            conn_mixed.cur,
            TENANT,
            uuid.UUID(CARD_ID),
            anchored=True,
            emergency_card_id=EM_CARD_ID,
        )
        mixed_sql, mixed_params = next(
            (q, p) for q, p in conn_mixed.calls if "shield_level <> 'default'" in q
        )
        self.assertEqual(len({type(x) for x in mixed_params["cards"]}), 1)
        PostgresQuery(Transformer()).convert(mixed_sql, mixed_params)
        # Same homogeneity check on _hold_cards with mixed UUID + str.
        conn_hc = _FakeConn(
            lambda sql, _p: ("0",)
            if "current_setting" in sql
            else (3,)
            if "FROM pg_trigger" in sql
            else None
        )
        appeal._hold_cards(conn_hc.cur, TENANT, [uuid.UUID(CARD_ID), EM_CARD_ID])
        for hc_sql, hc_params in conn_hc.calls:
            if "ANY(" in hc_sql:
                self.assertEqual(len({type(x) for x in hc_params[1]}), 1)
                PostgresQuery(Transformer()).convert(hc_sql, hc_params)

        # 2. _same_words
        conn_sw = _FakeConn(lambda _s, _p: ("__rows__", []))
        with mock.patch.object(appeal.damper, "record_content_key", return_value=2):
            appeal._same_words(conn_sw.cur, TENANT, "k", REPORT_ID, False, CARD_ID, False)
        sw_sql = next(q for q, _ in conn_sw.calls if "FROM spine.appeals a" in q)
        self._assert_checks_emergency_card(sw_sql, "_same_words")

        # 3. open_appeal identity collapse
        def open_handler(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT,)
            if "SHOW transaction_isolation" in sql:
                return ("read committed",)
            if "FROM spine.reports r JOIN spine.tenants" in sql:
                return (CARD_ID, "unverified")
            if "FROM spine.appeals a" in sql and "ORDER BY a.created_at LIMIT 1" in sql:
                return (
                    APPEAL_ID, CARD_ID, "shield-officer", REPORT_ID,
                    True, ["shield-officer"], [[OP_SHIELD, "shield-officer"]],
                )
            return None

        conn_open = _FakeConn(open_handler)
        collapsed = appeal.open_appeal(
            conn_open, tenant_id=TENANT, by=None, words="Calm repeat.", report_id=REPORT_ID
        )
        self.assertIsNone(collapsed["held_by"])
        open_sql = next(
            q for q, _ in conn_open.calls if "ORDER BY a.created_at LIMIT 1" in q
        )
        self._assert_checks_emergency_card(open_sql, "open_appeal")

        # 4. _settle
        conn_settle = _FakeConn(
            lambda sql, _p: (TENANT,)
            if sql == "SELECT spine.current_tenant()"
            else (CARD_ID, True, OPENED_AT, "routed", True, ["ops-lead"], True)
            if "FROM spine.appeals a LEFT JOIN spine.cards c" in sql
            else (False,)
            if "spine.operator_roles" in sql
            else ("__rows__", [(OP_SHIELD, "shield-officer")])
        )
        with self.assertRaises(LookupError):
            appeal._settle(conn_settle, TENANT, APPEAL_ID, by="dean-rivera")
        settle_sql = next(
            q for q, _ in conn_settle.calls if "FROM spine.appeals a LEFT JOIN spine.cards c" in q
        )
        self._assert_checks_emergency_card(settle_sql, "_settle")

        # 5. _locked
        conn_locked = _FakeConn(
            lambda sql, _p: ("routed", "shield-officer", CARD_ID, True, OPENED_AT)
            if "FOR UPDATE" in sql
            else ("shield-officer", True, ["ops-lead"])
        )
        appeal._locked(conn_locked.cur, TENANT, APPEAL_ID)
        locked_meta = next(
            q for q, _ in conn_locked.calls if "FROM spine.appeals a LEFT JOIN spine.cards c" in q
        )
        self._assert_checks_emergency_card(locked_meta, "_locked")

        # 6. receipt
        conn_rec = _FakeConn(
            lambda _s, _p: ("shield-officer", None, None, False, True, ["shield-officer"], [[OP_SHIELD, "shield-officer"]])
        )
        self.assertEqual(
            appeal.receipt(conn_rec.cur, tenant_id=TENANT, appeal_id=APPEAL_ID),
            appeal.UNHELD,
        )
        self._assert_checks_emergency_card(conn_rec.calls[0][0], "receipt")

        # 7. contests
        conn_con = _FakeConn(
            lambda _s, _p: (
                "__rows__",
                [("shield-officer", None, None, None, OPENED_AT, False, True, ["shield-officer"], [[OP_SHIELD, "shield-officer"]])],
            )
        )
        self.assertEqual(
            appeal.contests(conn_con.cur, tenant_id=TENANT, report_id=REPORT_ID),
            (appeal.UNHELD,),
        )
        self._assert_checks_emergency_card(conn_con.calls[0][0], "contests")

        # 8. open_appeals + has_pre_routing semantics (main NULL elevated, em=['shield-officer'] elevated)
        conn_oa = _FakeConn(
            lambda sql, _p: (TENANT,)
            if sql == "SELECT spine.current_tenant()"
            else (
                "__rows__",
                [
                    (
                        APPEAL_ID, CARD_ID, "routed", "shield-backup",
                        {"report_id": REPORT_ID, "emergency": {"card_id": EM_CARD_ID, "report_id": EM_REPORT_ID}},
                        OPENED_AT, "none", False, False, True,
                        True, ["shield-officer"], False, True,
                        [[OP_SHIELD, "shield-officer"], [OP_BACKUP, "shield-backup"]],
                        True,  # has_pre_routing
                    )
                ],
            )
        )
        self.assertEqual(
            appeal.open_appeals(conn_oa, tenant_id=TENANT, seat="dean-rivera"), []
        )
        oa_sql = next(q for q, _ in conn_oa.calls if "FROM spine.appeals a" in q)
        self._assert_checks_emergency_card(oa_sql, "open_appeals")

    def test_answer_and_take_over_lock_sorted_main_and_emergency_cards(self):
        # EM_CARD_ID > CARD_ID; verify sorted lock list includes BOTH.
        locked_lists = []

        def handler(sql, params):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT,)
            if "SHOW transaction_isolation" in sql:
                return ("read committed",)
            if "FROM spine.operators o" in sql and "FOR SHARE" in sql:
                return ("__rows__", [(OP_SHIELD,)])
            if "LOCK TABLE spine.operator_roles IN SHARE MODE" in sql:
                return None
            if "concerns->'emergency'" in sql and "FROM spine.appeals" in sql and "LEFT JOIN spine.cards c" not in sql:
                return (EM_CARD_ID,)
            if "current_setting('lock_timeout')" in sql:
                return ("0",)
            if "set_config('lock_timeout'" in sql:
                return None
            if "FROM spine.cards" in sql and "FOR SHARE" in sql:
                locked_lists.append(list(params[1]))
                return None
            if "FROM spine.reports" in sql and "FOR SHARE" in sql:
                return None
            if "FROM pg_trigger" in sql:
                return (3,)
            if sql.startswith("SELECT pg_advisory_xact_lock_shared(") and "appeal.esc_fence:" in sql:
                return None
            if sql.startswith("SELECT pg_advisory_xact_lock(") and "appeal.card_fence:" in sql:
                return None
            if "FROM spine.appeals a" in sql and "FOR UPDATE" in sql:
                return ("routed", "shield-officer", CARD_ID, True, OPENED_AT)
            if "FROM spine.appeals a LEFT JOIN spine.cards c" in sql:
                return ("shield-officer", True, ["ops-lead"])
            if "cardinality(_ec2.implicated_refs) = 0" in sql:
                return (False,)
            if "spine.operator_roles" in sql:
                return (False,)
            if "SELECT operator_id, handle FROM spine.operators" in sql:
                return ("__rows__", [(OP_SHIELD, "shield-officer")])
            raise AssertionError(f"Unexpected SQL: {sql}")

        for fn in (
            lambda c: appeal.answer_appeal(
                c, tenant_id=TENANT, appeal_id=APPEAL_ID, by="dean-rivera",
                outcome="covered", reason="Fictional check.",
            ),
            lambda c: appeal.take_over_appeal(
                c, tenant_id=TENANT, appeal_id=APPEAL_ID, by="dean-rivera",
                reason="Fictional check.",
            ),
        ):
            locked_lists.clear()
            with mock.patch.object(appeal, "_settle", return_value=(CARD_ID, True)):
                with self.assertRaises(appeal.NotThisSeat):
                    fn(_FakeConn(handler))
            self.assertEqual(locked_lists, [sorted([CARD_ID, EM_CARD_ID])])


class Issue3726AtomicShieldSeatsAndReadSnapshotTest(unittest.TestCase):
    def test_seats_and_anyone_can_read_use_one_atomic_sql_query(self):
        conn = _FakeConn(
            lambda sql, _p: (TENANT,)
            if sql == "SELECT spine.current_tenant()"
            else ("__rows__", [("shield_backup", "shield-backup")])
            if "IN ('shield_officer', 'shield_backup')" in sql
            else (_ for _ in ()).throw(AssertionError(f"Unexpected SQL: {sql}"))
        )
        officers, backups = record_requests._seats(conn, TENANT)
        self.assertEqual((officers, backups), ([], ["shield-backup"]))
        seat_sqls = [q for q, _ in conn.calls if "operator_roles" in q]
        self.assertEqual(len(seat_sqls), 1)
        conn2 = _FakeConn(
            lambda sql, _p: (TENANT,)
            if sql == "SELECT spine.current_tenant()"
            else ("__rows__", [("shield_officer", "shield-officer")])
        )
        self.assertTrue(record_requests.anyone_can_read(conn2, TENANT))
        self.assertEqual(
            len([q for q, _ in conn2.calls if "operator_roles" in q]), 1
        )

    def test_read_snapshot_fails_closed_and_manages_repeatable_read_on_idle(self):
        tx_status = psycopg.pq.TransactionStatus
        for mod_name, fn in (
            ("record_requests", record_requests._read_snapshot),
            ("appeal", appeal._read_snapshot),
        ):
            with self.subTest(module=mod_name):
                with self.assertRaises(RuntimeError):
                    with fn(None):
                        pass
                for bad_conn in (
                    _FakeConn(lambda _s, _p: None, closed=True),
                    _FakeConn(lambda _s, _p: None, broken=True),
                    _FakeConn(lambda _s, _p: None, tx_status=tx_status.INERROR),
                    _FakeConn(lambda _s, _p: None, tx_status=tx_status.ACTIVE),
                    _FakeConn(lambda _s, _p: None, tx_status=tx_status.UNKNOWN),
                ):
                    with self.assertRaises(RuntimeError):
                        with fn(bad_conn):
                            pass

                idle_conn = _FakeConn(
                    lambda _s, _p: None, tx_status=tx_status.IDLE, autocommit=False
                )
                with fn(idle_conn):
                    pass
                self.assertEqual((idle_conn.tx_entries, idle_conn.tx_exits), (1, 1))
                self.assertTrue(
                    any(
                        "REPEATABLE READ, READ ONLY" in q
                        for q, _ in idle_conn.calls
                    )
                )

                # multi_stmt=True opens REPEATABLE READ, READ ONLY even on autocommit=True
                ac_multi = _FakeConn(
                    lambda _s, _p: None, tx_status=tx_status.IDLE, autocommit=True
                )
                with fn(ac_multi, multi_stmt=True):
                    pass
                self.assertEqual((ac_multi.tx_entries, ac_multi.tx_exits), (1, 1))

                # INTRANS joins caller's tx without nesting BEGIN/SET TRANSACTION
                intrans = _FakeConn(
                    lambda _s, _p: None, tx_status=tx_status.INTRANS, autocommit=False
                )
                with fn(intrans, multi_stmt=True):
                    pass
                self.assertEqual((intrans.tx_entries, intrans.tx_exits), (0, 0))
                self.assertEqual(intrans.calls, [])

    def test_record_requests_readers_and_open_appeals_wrap_read_snapshot(self):
        tx_status = psycopg.pq.TransactionStatus
        token, _ = record_requests.new_token()
        c_fic = _FakeConn(
            lambda sql, _p: (TENANT,)
            if sql == "SELECT spine.current_tenant()"
            else (True,),
            tx_status=tx_status.IDLE,
            autocommit=False,
        )
        self.assertTrue(record_requests.fictional(c_fic, TENANT))
        self.assertEqual((c_fic.tx_entries, c_fic.tx_exits), (1, 1))

        c_her = _FakeConn(
            lambda sql, _p: (TENANT,)
            if sql == "SELECT spine.current_tenant()"
            else (REQ_ID, None, None, False, "shield_officer", None)
            if "FROM spine.record_requests r" in sql
            else ("__rows__", [("shield_officer", "shield-officer")]),
            tx_status=tx_status.IDLE,
            autocommit=True,
        )
        got = record_requests.her_state_with_tie(c_her, tenant_id=TENANT, token=token)
        self.assertEqual(got[1], "waiting")
        self.assertEqual((c_her.tx_entries, c_her.tx_exits), (1, 1))

        c_list = _FakeConn(
            lambda sql, _p: (TENANT,)
            if sql == "SELECT spine.current_tenant()"
            else (0,)
            if sql.startswith("SELECT count(*)")
            else ("__rows__", [])
            if "FROM spine.record_requests" in sql
            else ("__rows__", [("shield_backup", "shield-backup")]),
            tx_status=tx_status.IDLE,
            autocommit=True,
        )
        listed = record_requests.list_requests(c_list, tenant_id=TENANT, seat="shield-officer")
        self.assertTrue(listed["second_seat"])
        self.assertEqual((c_list.tx_entries, c_list.tx_exits), (1, 1))

        c_oa = _FakeConn(
            lambda sql, _p: (TENANT,)
            if sql == "SELECT spine.current_tenant()"
            else ("__rows__", []),
            tx_status=tx_status.IDLE,
            autocommit=True,
        )
        self.assertEqual(appeal.open_appeals(c_oa, tenant_id=TENANT, seat="ops-lead"), [])
        self.assertEqual((c_oa.tx_entries, c_oa.tx_exits), (1, 1))

    def test_assert_read_committed_checks_conn_isolation_level(self):
        for bad_iso in (
            psycopg.IsolationLevel.REPEATABLE_READ,
            psycopg.IsolationLevel.SERIALIZABLE,
            "serializable",
        ):
            conn = _FakeConn(
                lambda _s, _p: (_ for _ in ()).throw(
                    AssertionError("must fail before SHOW transaction_isolation")
                ),
                isolation_level=bad_iso,
            )
            with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
                record_requests._assert_read_committed(
                    conn.cur, action="record_requests.answer", conn=conn
                )


class Issue3725SqlParityRedactionLockingAnd503OracleTest(unittest.TestCase):
    def test_sql_strip_seat_re_synced_and_outer_braces_only(self):
        for snippet in (
            r"\u0600-\u0605",
            r"\u06DD",
            r"\u070F",
            r"\u180E",
            r"\u2800",
            r"\u3164",
            r"\uE000-\uF8FF",
            r"\U0001BCA0-\U0001BCA3",
            r"\U000F0000-\U000FFFFD",
            r"\U00100000-\U0010FFFD",
        ):
            with self.subTest(snippet=snippet):
                self.assertIn(snippet, appeal._SQL_STRIP_SEAT_RE)
        for ch in appeal._EXTRA_IGNORABLE_SEAT_CHARS:
            cp = ord(ch)
            token = f"\\u{cp:04X}" if cp <= 0xFFFF else f"\\U{cp:08X}"
            self.assertIn(token, appeal._SQL_STRIP_SEAT_RE)
        self.assertNotIn("translate(_nr.norm, '{}', '')", appeal._ELIGIBLE_ACTIVE_HOLDER_SQL)
        self.assertIn(r"^(?:[{}]|urn:uuid:|uuid:|urn:)+", appeal._ELIGIBLE_ACTIVE_HOLDER_SQL)
        self.assertIn(r"[{}]+$", appeal._ELIGIBLE_ACTIVE_HOLDER_SQL)
        # PG18 ARE uses \Z (not \z) and forbids backslash escapes in [...].
        self.assertIn(r"\Z", appeal._PG_UUID_ARE)
        self.assertNotIn(r"\z", appeal._PG_UUID_ARE)
        self.assertNotIn(r"\{", appeal._PG_UUID_ARE)
        self.assertNotIn(r"\}", appeal._PG_UUID_ARE)
        self.assertNotIn(r"\{", appeal._ELIGIBLE_ACTIVE_HOLDER_SQL)
        self.assertNotIn(r"\}", appeal._ELIGIBLE_ACTIVE_HOLDER_SQL)
        # Ensure all SQL_INVISIBLE_CHARS_REGEX ranges (except NUL) are represented
        core = reasons.SQL_INVISIBLE_CHARS_REGEX.replace(r"\u0000-\u0020", r"\u0001-\u0020")
        self.assertIn(core.strip("[]").replace(r"\u205F-\u2064\u2066-\u206F", r"\u205F-\u206F"), appeal._SQL_STRIP_SEAT_RE)

    def test_redact_elevated_concerns_exact_dict_and_canonical_uuids_only(self):
        class _HostileDict(dict):
            def __getitem__(self, key):
                return SECRET_WORDS

            def get(self, key, default=None):
                return SECRET_WORDS

        self.assertEqual(
            appeal._redact_elevated_concerns(
                _HostileDict({"report_id": REPORT_ID})
            ),
            {},
        )
        self.assertEqual(
            appeal._redact_elevated_concerns(
                {
                    "report_id": SECRET_WORDS,
                    "emergency": {"card_id": "not-a-uuid", "report_id": REPORT_ID},
                }
            ),
            {},
        )
        self.assertEqual(
            appeal._redact_elevated_concerns(
                {
                    "report_id": REPORT_ID.upper(),
                    "emergency": {
                        "card_id": "{" + EM_CARD_ID.upper() + "}",
                        "report_id": EM_REPORT_ID.replace("-", ""),
                        "description": SECRET_WORDS,
                    },
                    "description": SECRET_WORDS,
                }
            ),
            {
                "report_id": REPORT_ID,
                "emergency": {"card_id": EM_CARD_ID, "report_id": EM_REPORT_ID},
            },
        )

    def test_open_appeal_locks_directory_then_cards_reports_before_collapse_reads(self):
        executed = []

        def handler(sql, _p):
            executed.append(sql)
            if sql == "SELECT spine.current_tenant()":
                return (TENANT,)
            if "SHOW transaction_isolation" in sql:
                return ("read committed",)
            if "FROM spine.reports r JOIN spine.tenants" in sql:
                return (CARD_ID, "unverified")
            if "FROM spine.operators o" in sql and "FOR SHARE" in sql:
                return ("__rows__", [(OP_SHIELD,)])
            if "FROM spine.cards" in sql and "FOR KEY SHARE" in sql:
                return (1,)
            if "FROM spine.reports" in sql and "FOR SHARE" in sql:
                return ("__rows__", [(1,)])
            if "ORDER BY a.created_at LIMIT 1" in sql:
                return (APPEAL_ID, CARD_ID, "shield-officer", REPORT_ID, False, None, [])
            return None

        appeal.open_appeal(
            _FakeConn(handler), tenant_id=TENANT, by=None, words="Calm.", report_id=REPORT_ID
        )
        iso_i = next(i for i, q in enumerate(executed) if "SHOW transaction_isolation" in q)
        op_i = next(i for i, q in enumerate(executed) if "FROM spine.operators o" in q)
        role_i = next(i for i, q in enumerate(executed) if "LOCK TABLE spine.operator_roles IN SHARE MODE" in q)
        card_i = next(i for i, q in enumerate(executed) if "FROM spine.cards" in q and "FOR KEY SHARE" in q)
        rep_i = next(i for i, q in enumerate(executed) if "FROM spine.reports" in q and "FOR SHARE" in q)
        col_i = next(i for i, q in enumerate(executed) if "ORDER BY a.created_at LIMIT 1" in q)
        self.assertTrue(iso_i < op_i < role_i < card_i < rep_i < col_i, executed)

    def test_answer_appeal_eliminates_503_oracle_on_hidden_elevated_checked_cards(self):
        # 1. Pre-_hold_cards check refuses already-hidden elevated checked_card with 409 (no _hold_cards wait).
        def pre_handler(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT,)
            if "SHOW transaction_isolation" in sql:
                return ("read committed",)
            if "FROM spine.operators o" in sql and "FOR SHARE" in sql:
                return ("__rows__", [(OP_SHIELD,)])
            if "LOCK TABLE spine.operator_roles IN SHARE MODE" in sql:
                return None
            if "FROM unnest(" in sql:
                return ("__rows__", [(OTHER_CARD_ID, True, True, None)])
            if "spine.operator_roles" in sql:
                return (False,)
            if "FROM spine.cards" in sql and "FOR SHARE" in sql:
                raise AssertionError("_hold_cards must not lock hidden elevated checked_card")
            return None

        with mock.patch.object(appeal, "_settle", return_value=(CARD_ID, False)):
            with self.assertRaisesRegex(ValueError, "not readable here"):
                appeal.answer_appeal(
                    _FakeConn(pre_handler),
                    tenant_id=TENANT,
                    appeal_id=APPEAL_ID,
                    by="dean-rivera",
                    outcome="correctly_not_covered",
                    reason="Fictional check.",
                    checked_cards=[OTHER_CARD_ID],
                )

        # 2. Mid-wait retro-elevation: _hold_cards raises CardBusy -> tx rolls back ->
        #    post-rollback check sees hidden elevated checked_card -> converts to 409.
        calls = {"unnest": 0}

        def race_handler(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT,)
            if "SHOW transaction_isolation" in sql:
                return ("read committed",)
            if "FROM spine.operators o" in sql and "FOR SHARE" in sql:
                return ("__rows__", [(OP_SHIELD,)])
            if "LOCK TABLE spine.operator_roles IN SHARE MODE" in sql:
                return None
            if "FROM unnest(" in sql:
                calls["unnest"] += 1
                # First read (pre-lock): not yet elevated; second read (post-rollback): elevated & hidden!
                return ("__rows__", [(OTHER_CARD_ID, True, calls["unnest"] >= 2, None)])
            if "FROM spine.appeals a LEFT JOIN spine.cards c" in sql:
                return (False, None, False)
            if "spine.operator_roles" in sql:
                return (False,)
            if "concerns->'emergency'" in sql:
                return (None,)
            if "current_setting('lock_timeout')" in sql:
                return ("0",)
            if "set_config('lock_timeout'" in sql:
                return None
            if "FROM spine.cards" in sql and "FOR SHARE" in sql:
                raise psycopg.errors.LockNotAvailable("lock timeout")
            return None

        race_conn = _FakeConn(race_handler)
        with mock.patch.object(appeal, "_settle", return_value=(CARD_ID, False)):
            with self.assertRaisesRegex(ValueError, "not readable here"):
                appeal.answer_appeal(
                    race_conn,
                    tenant_id=TENANT,
                    appeal_id=APPEAL_ID,
                    by="dean-rivera",
                    outcome="correctly_not_covered",
                    reason="Fictional check.",
                    checked_cards=[OTHER_CARD_ID],
                )
        self.assertEqual(calls["unnest"], 2)


class Issue3728FrozenActsClockRowAndSweepClockTimestampTest(unittest.TestCase):
    def test_act_lists_are_frozen_tuples_and_psycopg_adapts_cleanly(self):
        self.assertIs(type(appeal._MEMBER_ACTS), tuple)
        self.assertIs(type(appeal._NON_CONTESTED_ACTS), tuple)
        self.assertIs(type(appeal._FOLD_IGNORED_ACTS), tuple)
        # _contested_sql inlines ARRAY[...]::text[], so paging.py/page_delivery.py
        # passing tuple _NON_CONTESTED_ACTS never triggers record adaptation.
        contested_sql = appeal._contested_sql("a.card_id", "a.created_at", "0")
        self.assertNotIn("%(non_contested)s", contested_sql)
        q = PostgresQuery(Transformer())
        q.convert(
            "SELECT EXISTS (SELECT 1 FROM (" + contested_sql + ") k)",
            {"t": TENANT, "non_contested": appeal._NON_CONTESTED_ACTS},
        )
        self.assertEqual(q.params, [bytearray(TENANT.encode("utf-8"))])

        # appeal.py call sites bind list for fold_ignored / non_contested
        conn = _FakeConn(lambda _s, _p: ("__rows__", []))
        with mock.patch.object(appeal.damper, "record_content_key", return_value=2):
            appeal._same_words(conn.cur, TENANT, "k", REPORT_ID, False, CARD_ID, False)
        _sql, params = conn.calls[0]
        self.assertIs(type(params["non_contested"]), list)
        self.assertIs(type(params["fold_ignored"]), list)

    def test_clock_row_requires_exact_decimal_and_positive_int_version(self):
        class _DecSub(Decimal):
            pass

        class _IntSub(int):
            pass

        for bad_row in (
            (240, 1),
            (240.0, 1),
            (True, 1),
            ("240", 1),
            (_DecSub(240), 1),
            (Decimal("240.5"), 1),
            (Decimal("NaN"), 1),
            (Decimal(240), True),
            (Decimal(240), 0),
            (Decimal(240), -1),
            (Decimal(240), Decimal(1)),
            (Decimal(240), _IntSub(1)),
            (Decimal(240), "1"),
        ):
            with self.subTest(row=bad_row):
                conn = _FakeConn(lambda _s, _p, _r=bad_row: _r)
                with self.assertRaises(ValueError):
                    record_requests._clock_row(conn.cur)

        conn_ok = _FakeConn(lambda _s, _p: (Decimal("240"), 1))
        self.assertEqual(record_requests._clock_row(conn_ok.cur), (240, 1))

    def test_sweep_scrub_uses_clock_timestamp(self):
        conn = _FakeConn(
            lambda sql, _p: (TENANT,)
            if sql == "SELECT spine.current_tenant()"
            else (Decimal(240), 1)
            if "FROM spine.send_policy" in sql
            else ("__rows__", [])
            if "SELECT request_id FROM spine.record_requests" in sql
            else None
        )
        record_requests.sweep(conn, tenant_id=TENANT)
        scrub_sql = next(
            q for q, _ in conn.calls if "SET words = NULL" in q
        )
        self.assertIn("words_scrubbed_at = clock_timestamp()", scrub_sql)
        self.assertIn("<= clock_timestamp()", scrub_sql)
        self.assertNotIn("words_scrubbed_at = now()", scrub_sql)
        self.assertNotIn("<= now()", scrub_sql)


if __name__ == "__main__":
    unittest.main()
