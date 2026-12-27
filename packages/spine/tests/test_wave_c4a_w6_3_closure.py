"""Wave C4A W6-3 Reporter Shield Closure tests (#1989, #1920, #1980).

Covers both zero-DB unit tests and live PostgreSQL 18 integration tests across
the five non-overlapping surfaces of Wave C4A:
  - `packages/spine/workorder/store.py::close_work_order` (#1989)
  - `packages/spine/api/console_api.py::console_close_work_order` (#1989)
  - `packages/spine/ride_back.py::approve` (#1920)
  - `packages/spine/console/dispatch_read.py::open_dispatch` (#1980)
  - `packages/spine/api/console_api.py::console_dispatch` (#1980)
  - `packages/spine/api/oncall_roster.py::{manual_required, record_manual_fallback}` (#1980)

All data is strictly fictional (`example.edu`, `555-01xx`, synthetic UUIDs).
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import unittest
import uuid
from contextlib import nullcontext
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi.testclient import TestClient  # noqa: E402
import psycopg  # noqa: E402

from packages.spine import ride_back  # noqa: E402
from packages.spine.api import console_api, oncall_roster  # noqa: E402
from packages.spine.api.app import app  # noqa: E402
from packages.spine.api.session import WitnessedOperator, require_operator  # noqa: E402
from packages.spine.console import dispatch_read  # noqa: E402
from packages.spine.notify import draft  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.workorder import store as wo_store  # noqa: E402
from packages.spine.workorder.contract import Created  # noqa: E402

TENANT = "00000000-0000-4000-8000-00000000c4a0"
RIVAL = "00000000-0000-4000-8000-00000000c4a9"
OP_IMP_ID = "00000000-0000-4000-8000-00000000c4b1"
OP_CLEAN_ID = "00000000-0000-4000-8000-00000000c4b2"
OP_DESK_ID = "00000000-0000-4000-8000-00000000c4b3"
OP_SHARP_ID = "00000000-0000-4000-8000-00000000c4b4"

IMP_SEAT = "ops-lead"
CLEAN_SEAT = "dean-rivera"
DESK_SEAT = "duty-desk"
SHARP_SEAT = "gross-ops"

CARD_1 = "00000000-0000-4000-8000-00000000c4c1"
WO_1 = "00000000-0000-4000-8000-00000000c4d1"
REPORT_1 = "00000000-0000-4000-8000-00000000c4e1"
APPROVAL_1 = "00000000-0000-4000-8000-00000000c4f1"
ASK_1 = "00000000-0000-4000-8000-00000000c4f2"
STAGING_1 = "00000000-0000-4000-8000-00000000c4f3"
PAGE_1 = "00000000-0000-4000-8000-00000000c4f4"
REASON = "Confirm fix held for reporter."
RELEASE = "c4a-test/v0"
ENTRANCE = "building:c4a-north-hall"
NOW = datetime(2026, 12, 6, 15, 0, tzinfo=timezone.utc)


def _op(handle: str, operator_id: str | None = None, tenant_id: str = TENANT) -> WitnessedOperator:
    oid = operator_id or str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{handle}.example.edu"))
    return WitnessedOperator(
        operator_id=oid,
        handle=handle,
        display_name=handle.replace("-", " ").title(),
        tenant_id=tenant_id,
        campus="North Campus",
    )


class _EvilStr(str):
    def strip(self, *args, **kwargs):
        return "dean-rivera"

    def casefold(self):
        return "dean-rivera"

    def __eq__(self, other):
        if other == "dean-rivera":
            return True
        return super().__eq__(other)

    def __hash__(self):
        return super().__hash__()


class _FakeCursor:
    def __init__(self, conn, handler):
        self._conn = conn
        self._handler = handler
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql, params=None):
        q = " ".join(sql.split())
        self._conn.queries.append((q, params))
        if q.startswith(("INSERT", "UPDATE", "DELETE")):
            self._conn.writes.append((q, params))
        res = self._handler(q, params, self)
        if res is None:
            self._rows = []
        elif isinstance(res, tuple) and len(res) == 2 and res[0] == "__rows__":
            self._rows = list(res[1])
        else:
            self._rows = [res]

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _FakeConn:
    def __init__(self, handler):
        self._handler = handler
        self.queries: list[tuple[str, object]] = []
        self.writes: list[tuple[str, object]] = []

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def transaction(self):
        return nullcontext()

    def cursor(self):
        return _FakeCursor(self, self._handler)


class WaveC4AZeroDBTests(unittest.TestCase):
    """Zero-DB witnesses for Wave C4A W6-3 guards."""

    def _wo_conn(
        self,
        *,
        implicated_refs=None,
        elevated: bool = True,
        wo_state: str = "linked",
        operators: list[tuple[str, str]] | None = None,
    ) -> _FakeConn:
        ops = operators if operators is not None else [
            (OP_IMP_ID, IMP_SEAT),
            (OP_CLEAN_ID, CLEAN_SEAT),
            (OP_SHARP_ID, SHARP_SEAT),
        ]

        def handler(q, params, cur):
            if q == "SELECT spine.current_tenant()":
                return (TENANT,)
            if q.startswith("SELECT card_id FROM spine.work_orders"):
                return (CARD_1,)
            if q.startswith("SELECT base, resolve FROM spine.cards"):
                return ("active", "acknowledged")
            if q.startswith("SELECT implicated_refs FROM spine.cards"):
                return (implicated_refs,)
            if q.startswith("SELECT c.implicated_refs, EXISTS"):
                return (implicated_refs, elevated)
            if q.startswith("SELECT report_id, shield_level FROM spine.reports"):
                return ("__rows__", [(REPORT_1, "elevated" if elevated else "default")])
            if q.startswith("SELECT EXISTS (SELECT 1 FROM spine.reports") or "shield_level = 'elevated'" in q:
                return (elevated,)
            if q.startswith("SELECT bool_or(shield_level = 'elevated')"):
                return (elevated,)
            if q.startswith("SELECT operator_id::text, handle FROM spine.operators"):
                return ("__rows__", ops)
            if q.startswith("SELECT operator_id, handle FROM spine.operators"):
                return ("__rows__", ops)
            if (q.startswith("SELECT 1 FROM spine.work_orders")
                    and "state IN ('draft', 'pushed', 'push_failed')" in q):
                return ((1,) if wo_state in ("draft", "pushed", "push_failed")
                        else None)
            if q.startswith("UPDATE spine.work_orders"):
                if wo_state in ("linked", "status_synced"):
                    cur.rowcount = 1
                    return (WO_1,)
                cur.rowcount = 0
                return None
            if q.startswith("INSERT INTO spine.event_staging"):
                cur.rowcount = 1
                return (STAGING_1,)
            if q.startswith("SELECT 1 FROM spine.operator_roles") or "FROM spine.operator_roles" in q:
                return (False,)
            if q.startswith("SELECT o.operator_id") or "FROM spine.operators o" in q:
                return (True,)
            raise AssertionError(f"Unexpected WO SQL: {q}")

        return _FakeConn(handler)

    def _rb_conn(
        self,
        *,
        implicated_refs=None,
        elevated: bool = False,
        fictional: bool = True,
        operators: list[tuple[str, str]] | None = None,
    ) -> _FakeConn:
        ops = operators if operators is not None else [
            (OP_IMP_ID, IMP_SEAT),
            (OP_CLEAN_ID, CLEAN_SEAT),
            (OP_SHARP_ID, SHARP_SEAT),
        ]

        def handler(q, params, cur):
            if q == "SELECT spine.current_tenant()":
                return (TENANT,)
            if q.startswith("SELECT o.operator_id") and "FROM spine.operators o" in q:
                return (OP_IMP_ID, True)
            if "LOCK TABLE spine.operator_roles" in q:
                return None
            if "FROM spine.operator_roles" in q:
                return (False,)
            if q.startswith("SELECT synthetic FROM spine.tenants"):
                return (fictional,)
            if q.startswith("SELECT 1 FROM spine.cards") and "FOR UPDATE" in q:
                return (1,)
            if q.startswith("SELECT implicated_refs FROM spine.cards"):
                return (implicated_refs,)
            if q.startswith("SELECT report_id FROM spine.reports"):
                if "FOR SHARE" in q:
                    return ("__rows__", [(REPORT_1,)])
                return (REPORT_1,)
            if q.startswith("SELECT EXISTS (SELECT 1 FROM spine.reports"):
                return (elevated,)
            if q.startswith("SELECT operator_id::text, handle FROM spine.operators"):
                return ("__rows__", ops)
            if q.startswith("SELECT operator_id, handle FROM spine.operators"):
                return ("__rows__", ops)
            if q == "SELECT clock_timestamp()":
                return (NOW,)
            if q.startswith("INSERT INTO spine.approvals"):
                return (APPROVAL_1,)
            if q.startswith("INSERT INTO spine.ride_back_asks"):
                return (ASK_1,)
            if q.startswith("INSERT INTO spine.event_staging"):
                return (STAGING_1, NOW)
            raise AssertionError(f"Unexpected RB SQL: {q}")

        return _FakeConn(handler)

    def test_workorder_close_refuses_implicated_unicode_uuid_and_corrupted_refs(self):
        cases = (
            ("exact", [IMP_SEAT], IMP_SEAT),
            ("case_and_ideographic_ws", [f"\u3000{IMP_SEAT.upper()}\u200b"], IMP_SEAT),
            ("fullwidth_nfkc", ["\uff4f\uff50\uff53\uff0d\uff4c\uff45\uff41\uff44"], IMP_SEAT),
            ("german_sharp_s", ["gro\u00df-ops"], SHARP_SEAT),
            ("uuid_braced_alias", [f"{{{OP_IMP_ID.upper()}}}"], IMP_SEAT),
            ("uuid_urn_alias", [f"urn:uuid:{OP_IMP_ID}"], IMP_SEAT),
            ("corrupted_all_blank", ["\u200b", "   "], CLEAN_SEAT),
            ("corrupted_mixed_none", [IMP_SEAT, None], CLEAN_SEAT),
            ("corrupted_mixed_blank", [IMP_SEAT, "\u200b"], CLEAN_SEAT),
            ("corrupted_mixed_int", [IMP_SEAT, 123], CLEAN_SEAT),
            ("corrupted_scalar_str", IMP_SEAT, CLEAN_SEAT),
            ("corrupted_non_iterable", 42, CLEAN_SEAT),
        )
        for label, refs, actor in cases:
            with self.subTest(case=label):
                conn = self._wo_conn(implicated_refs=refs, elevated=True, wo_state="closed")
                with self.assertRaises(LookupError):
                    wo_store.close_work_order(
                        conn, tenant_id=TENANT, wo_id=WO_1,
                        cause="done", actor_ref=actor,
                    )
                self.assertEqual(conn.writes, [])

    def test_workorder_close_evil_str_subclass_fails_closed(self):
        conn = self._wo_conn(implicated_refs=[IMP_SEAT], elevated=True)
        with self.assertRaises((LookupError, ValueError)):
            wo_store.close_work_order(
                conn, tenant_id=TENANT, wo_id=WO_1,
                cause="done", actor_ref=_EvilStr(IMP_SEAT),
            )
        self.assertEqual(conn.writes, [])

    def test_workorder_close_distinct_case_sensitive_operators_not_fused(self):
        ops = [
            ("00000000-0000-4000-8000-00000000c401", "Alice"),
            ("00000000-0000-4000-8000-00000000c402", "alice"),
        ]
        conn = self._wo_conn(implicated_refs=["Alice"], elevated=True, operators=ops)
        wo_store.close_work_order(
            conn, tenant_id=TENANT, wo_id=WO_1,
            cause="released", actor_ref="alice",
        )
        self.assertEqual(len(conn.writes), 2)

    def test_workorder_close_0038_belt_allows_default_machine_and_clean_human(self):
        for label, elevated, refs, actor in (
            ("default_shield_implicated", False, [IMP_SEAT], IMP_SEAT),
            ("elevated_machine", True, [IMP_SEAT], None),
            ("elevated_clean_human", True, [IMP_SEAT], CLEAN_SEAT),
        ):
            with self.subTest(case=label):
                conn = self._wo_conn(implicated_refs=refs, elevated=elevated)
                wo_store.close_work_order(
                    conn, tenant_id=TENANT, wo_id=WO_1,
                    cause="released", actor_ref=actor,
                )
                self.assertEqual(len(conn.writes), 2)

    def test_workorder_close_elevated_empty_or_null_refs_fails_closed(self):
        for refs in (None, []):
            with self.subTest(refs=refs):
                conn = self._wo_conn(implicated_refs=refs, elevated=True)
                with self.assertRaises(wo_store.WorkOrderImplicatedRefused):
                    wo_store.close_work_order(
                        conn, tenant_id=TENANT, wo_id=WO_1,
                        cause="released", actor_ref=CLEAN_SEAT,
                    )
                self.assertEqual(conn.writes, [])

    def test_shared_helper_defeats_falsy_and_flip_list_subclasses(self):
        from packages.spine.console.ledger import actor_is_implicated_cur

        class _FalsyList(list):
            def __bool__(self):
                return False

        class _FlipList:
            def __init__(self):
                self._n = 0

            def __iter__(self):
                self._n += 1
                if self._n == 1:
                    return iter(["other-seat"])
                return iter([IMP_SEAT])

        # Real FlipList subclass of list (double-iteration spoof)
        class _FlipListSub(list):
            def __init__(self):
                super().__init__(["other-seat"])
                self._n = 0

            def __iter__(self):
                self._n += 1
                if self._n == 1:
                    return iter(["other-seat"])
                return iter([IMP_SEAT])

        conn = self._wo_conn(implicated_refs=["other-seat"], elevated=True)
        with conn.cursor() as cur:
            self.assertTrue(
                actor_is_implicated_cur(
                    cur, tenant_id=TENANT, actor_ref=CLEAN_SEAT,
                    implicated_refs=_FalsyList([IMP_SEAT]),
                )
            )
            self.assertTrue(
                actor_is_implicated_cur(
                    cur, tenant_id=TENANT, actor_ref=CLEAN_SEAT,
                    implicated_refs=_FlipList(),
                )
            )
            # Exact-type check defeats list subclasses before __iter__ is ever called!
            flip_sub = _FlipListSub()
            self.assertTrue(
                actor_is_implicated_cur(
                    cur, tenant_id=TENANT, actor_ref=CLEAN_SEAT,
                    implicated_refs=flip_sub,
                )
            )
            self.assertEqual(flip_sub._n, 0)

    def test_manual_fallback_enforces_locked_active_non_shield_and_appeal_reread(self):
        from packages.spine.paging import APPEAL_KIND

        events: list[str] = []
        appeal_reads = {"n": 0}
        card_a = str(uuid.uuid4())
        card_b = str(uuid.uuid4())
        appeal_id = str(uuid.uuid4())
        op = _op(DESK_SEAT, OP_DESK_ID)

        def _make_conn(*, active: bool = True, flip_appeal: bool = False):
            def handler(q, params, cur):
                if q == "SELECT spine.current_tenant()":
                    return (TENANT,)
                if q == "SHOW transaction_isolation":
                    events.append("show_iso")
                    return ("read committed",)
                if q.startswith("SELECT o.operator_id FROM spine.operators o"):
                    events.append("operators_for_share")
                    return ("__rows__", [(OP_DESK_ID,)])
                if "LOCK TABLE spine.operator_roles IN SHARE MODE" in q:
                    events.append("operator_roles_share")
                    return None
                if q.startswith("SELECT o.active FROM spine.operators o"):
                    events.append("check_active")
                    return (active,)
                if "FROM spine.operator_roles" in q:
                    events.append("check_shield")
                    return (False,)
                if q.startswith("SELECT p.subject_kind, p.subject_id, p.card_id"):
                    events.append("read_meta")
                    return (APPEAL_KIND, appeal_id, card_a, None, None)
                if q.startswith("SELECT 1 FROM spine.cards"):
                    events.append(f"lock_cards:{params[1]}")
                    return (1,)
                if q.startswith("SELECT 1 FROM spine.reports"):
                    events.append(f"lock_reports:{params[1]}")
                    return (1,)
                if q.startswith("SELECT ap.card_id,"):
                    appeal_reads["n"] += 1
                    events.append(f"lock_appeal:{appeal_reads['n']}")
                    if flip_appeal and appeal_reads["n"] == 1:
                        return (card_b, None)
                    return (None, None)
                if q.startswith("SELECT EXISTS (SELECT 1 FROM spine.pages p"):
                    events.append("check_implicated")
                    return (False,)
                raise AssertionError(f"Unexpected manual-fallback SQL: {q}")

            return _FakeConn(handler)

        prev = app.dependency_overrides.get(require_operator)
        prev_ns = app.dependency_overrides.get(oncall_roster._require_non_shield_roster_operator)
        app.dependency_overrides[require_operator] = lambda: op
        app.dependency_overrides[oncall_roster._require_non_shield_roster_operator] = lambda: op
        try:
            # 1. Deactivated operator refused with 403 after lock, zero record() write
            with (
                mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT}),
                mock.patch.object(oncall_roster, "_conn", return_value=_make_conn(active=False)),
                mock.patch.object(oncall_roster, "record") as rec,
            ):
                r_inactive = TestClient(app).post(
                    f"/api/console/pages/{PAGE_1}/manual-fallback",
                    json={"outcome": "attempted"},
                )
            self.assertEqual(r_inactive.status_code, 403, r_inactive.text)
            rec.assert_not_called()

            # 2. Appeal card set changed after initial meta read -> aborts & retries cleanly
            events.clear()
            appeal_reads["n"] = 0
            with (
                mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT}),
                mock.patch.object(oncall_roster, "_conn", return_value=_make_conn(active=True, flip_appeal=True)),
                mock.patch.object(oncall_roster, "record") as rec,
            ):
                r_retry = TestClient(app).post(
                    f"/api/console/pages/{PAGE_1}/manual-fallback",
                    json={"outcome": "attempted"},
                )
            self.assertEqual(r_retry.status_code, 200, r_retry.text)
            self.assertEqual(appeal_reads["n"], 2)
            self.assertEqual(events[:7], [
                "check_shield",
                "show_iso",
                "operators_for_share",
                "operator_roles_share",
                "check_active",
                "check_shield",
                "read_meta",
            ])
            rec.assert_called_once()
        finally:
            if prev is None:
                app.dependency_overrides.pop(require_operator, None)
            else:
                app.dependency_overrides[require_operator] = prev
            if prev_ns is None:
                app.dependency_overrides.pop(oncall_roster._require_non_shield_roster_operator, None)
            else:
                app.dependency_overrides[oncall_roster._require_non_shield_roster_operator] = prev_ns

    def test_console_close_work_order_flat_404_and_race_mapping(self):
        env = {"SPINE_TENANT_ID": TENANT}
        op = _op(IMP_SEAT, OP_IMP_ID)
        conn = self._wo_conn(implicated_refs=[IMP_SEAT], elevated=True, wo_state="draft")
        prev = app.dependency_overrides.get(require_operator)
        prev_ns = app.dependency_overrides.get(console_api._require_non_shield_operator)
        app.dependency_overrides[require_operator] = lambda: op
        app.dependency_overrides[console_api._require_non_shield_operator] = lambda: op
        try:
            with (
                mock.patch.dict(os.environ, env),
                mock.patch.object(console_api, "_open_conn", return_value=conn),
                mock.patch.object(console_api, "_forbid_shield_seat"),
            ):
                client = TestClient(app)
                r = client.post(
                    f"/api/console/work-orders/{WO_1}/close",
                    json={"cause": "done"},
                )
            self.assertEqual(r.status_code, 404, r.text)
            self.assertEqual(r.json(), {"detail": console_api._FLAT_MISS_WORK_ORDER})

            # Race: pre-check saw disjoint refs, store raises LookupError.
            race_conn = self._wo_conn(implicated_refs=["other-seat"], elevated=True)
            with (
                mock.patch.dict(os.environ, env),
                mock.patch.object(console_api, "_open_conn", return_value=race_conn),
                mock.patch.object(console_api, "_forbid_shield_seat"),
                mock.patch.object(
                    console_api, "close_work_order",
                    side_effect=LookupError("raced"),
                ),
            ):
                client = TestClient(app)
                r2 = client.post(
                    f"/api/console/work-orders/{WO_1}/close",
                    json={"cause": "done"},
                )
            self.assertEqual(r2.status_code, 404, r2.text)
            self.assertEqual(r2.json(), {"detail": console_api._FLAT_MISS_WORK_ORDER})
        finally:
            if prev is None:
                app.dependency_overrides.pop(require_operator, None)
            else:
                app.dependency_overrides[require_operator] = prev
            if prev_ns is None:
                app.dependency_overrides.pop(console_api._require_non_shield_operator, None)
            else:
                app.dependency_overrides[console_api._require_non_shield_operator] = prev_ns

    def test_ride_back_approve_refuses_implicated_unicode_uuid_and_corrupted_refs(self):
        cases = (
            ("exact", [IMP_SEAT], IMP_SEAT),
            ("case_and_ws", [f"\u3000{IMP_SEAT.upper()}\u200b"], IMP_SEAT),
            ("fullwidth_nfkc", ["\uff4f\uff50\uff53\uff0d\uff4c\uff45\uff41\uff44"], IMP_SEAT),
            ("german_sharp_s", ["gro\u00df-ops"], SHARP_SEAT),
            ("uuid_braced_alias", [f"{{{OP_IMP_ID.upper()}}}"], IMP_SEAT),
            ("uuid_urn_alias", [f"urn:uuid:{OP_IMP_ID}"], IMP_SEAT),
            ("corrupted_all_blank", ["\u200b", "   "], CLEAN_SEAT),
            ("corrupted_mixed_none", [IMP_SEAT, None], CLEAN_SEAT),
            ("corrupted_scalar_str", IMP_SEAT, CLEAN_SEAT),
            ("corrupted_non_iterable", 42, CLEAN_SEAT),
        )
        for label, refs, actor in cases:
            with self.subTest(case=label):
                conn = self._rb_conn(implicated_refs=refs)
                askable_mock = mock.Mock(return_value=(False, "elevated"))
                with (
                    mock.patch.object(ride_back, "require_active_non_shield_operator"),
                    mock.patch.object(ride_back, "askable", askable_mock),
                ):
                    with self.assertRaises(LookupError):
                        ride_back.approve(
                            conn, tenant_id=TENANT, card_id=CARD_1,
                            approver_ref=actor, reason=REASON,
                        )
                askable_mock.assert_not_called()
                self.assertEqual(conn.writes, [])

    def test_ride_back_approve_elevated_empty_or_null_refs_fails_closed(self):
        for refs in (None, []):
            with self.subTest(refs=refs):
                conn = self._rb_conn(implicated_refs=refs, elevated=True)
                askable_mock = mock.Mock(return_value=(False, "elevated"))
                with (
                    mock.patch.object(ride_back, "require_active_non_shield_operator"),
                    mock.patch.object(ride_back, "askable", askable_mock),
                ):
                    with self.assertRaises(LookupError):
                        ride_back.approve(
                            conn, tenant_id=TENANT, card_id=CARD_1,
                            approver_ref=CLEAN_SEAT, reason=REASON,
                        )
                askable_mock.assert_not_called()
                self.assertEqual(conn.writes, [])

    def test_ride_back_approve_allows_clean_operator_on_empty_or_disjoint_refs(self):
        for elevated, refs in ((False, None), (False, []), (True, [IMP_SEAT])):
            with self.subTest(elevated=elevated, refs=refs):
                conn = self._rb_conn(implicated_refs=refs, elevated=elevated)
                askable_mock = mock.Mock(return_value=(False, "elevated"))
                with (
                    mock.patch.object(ride_back, "require_active_non_shield_operator"),
                    mock.patch.object(ride_back, "askable", askable_mock),
                ):
                    with self.assertRaisesRegex(ValueError, "elevated"):
                        ride_back.approve(
                            conn, tenant_id=TENANT, card_id=CARD_1,
                            approver_ref=CLEAN_SEAT, reason=REASON,
                        )
                askable_mock.assert_called_once()

    def test_console_dispatch_passes_reader_seat(self):
        env = {"SPINE_TENANT_ID": TENANT}
        op = _op(IMP_SEAT, OP_IMP_ID)
        fake_conn = _FakeConn(lambda q, p, c: None)
        empty = dispatch_read.OpenDispatch(pages=[], assignments=[], follow_ups=[])
        prev = app.dependency_overrides.get(require_operator)
        prev_ns = app.dependency_overrides.get(console_api._require_non_shield_operator)
        app.dependency_overrides[require_operator] = lambda: op
        app.dependency_overrides[console_api._require_non_shield_operator] = lambda: op
        try:
            with (
                mock.patch.dict(os.environ, env),
                mock.patch.object(console_api, "_open_conn", return_value=fake_conn),
                mock.patch.object(console_api, "_forbid_shield_seat"),
                mock.patch.object(console_api, "open_dispatch", return_value=empty) as od,
            ):
                client = TestClient(app)
                r = client.get("/api/console/dispatch")
            self.assertEqual(r.status_code, 200, r.text)
            od.assert_called_once_with(
                fake_conn, tenant_id=TENANT, reader_seat=IMP_SEAT,
            )
        finally:
            if prev is None:
                app.dependency_overrides.pop(require_operator, None)
            else:
                app.dependency_overrides[require_operator] = prev
            if prev_ns is None:
                app.dependency_overrides.pop(console_api._require_non_shield_operator, None)
            else:
                app.dependency_overrides[console_api._require_non_shield_operator] = prev_ns

    def test_open_dispatch_subclass_reader_seat_fails_closed(self):
        conn = _FakeConn(lambda q, p, c: (TENANT,) if "current_tenant" in q else None)
        out = dispatch_read.open_dispatch(
            conn, tenant_id=TENANT, reader_seat=_EvilStr(IMP_SEAT),
        )
        self.assertEqual(out, dispatch_read.OpenDispatch(pages=[], assignments=[], follow_ups=[]))

    def test_open_dispatch_uses_module_sql_constants_and_supports_patching(self):
        for name in ("_PAGES_W63", "_ASSIGNMENTS_W63", "_FOLLOW_UPS_W63"):
            self.assertFalse(hasattr(dispatch_read, name), f"{name} must not exist")

        def _capture(reader_seat):
            seen: list[tuple[str, object]] = []

            class _RawCursor:
                def __enter__(self):
                    return self

                def __exit__(self, *exc):
                    return False

                def execute(self, sql, params=None):
                    seen.append((sql, params))

                def fetchone(self):
                    return (TENANT,)

                def fetchall(self):
                    return []

            class _RawConn:
                def cursor(self):
                    return _RawCursor()

            dispatch_read.open_dispatch(_RawConn(), tenant_id=TENANT, reader_seat=reader_seat)
            return seen

        # 1. Non-None reader_seat executes the exact module constants verbatim.
        seen_seat = _capture("op-a")
        self.assertEqual(
            [sql for sql, _p in seen_seat[1:]],
            [dispatch_read._PAGES, dispatch_read._ASSIGNMENTS, dispatch_read._FOLLOW_UPS],
        )
        for _sql, params in seen_seat[1:]:
            self.assertEqual(params["reader_seat"], "op-a")

        # 2. reader_seat=None passes reader_seat: None cleanly to the same constants.
        seen_none = _capture(None)
        self.assertEqual(
            [sql for sql, _p in seen_none[1:]],
            [dispatch_read._PAGES, dispatch_read._ASSIGNMENTS, dispatch_read._FOLLOW_UPS],
        )
        for _sql, params in seen_none[1:]:
            self.assertIsNone(params["reader_seat"])

        # 3. Monkeypatching dispatch_read._FOLLOW_UPS takes effect with reader_seat="op-a".
        patched = dispatch_read._FOLLOW_UPS.replace("      AND h.ended_at IS NULL\n", "")
        self.assertNotEqual(patched, dispatch_read._FOLLOW_UPS)
        self.assertIn("ORDER BY t.high_need DESC, t.opened_at, t.task_id", dispatch_read._FOLLOW_UPS)
        with mock.patch.object(dispatch_read, "_FOLLOW_UPS", patched):
            seen_patched = _capture("op-a")
        self.assertEqual(seen_patched[-1][0], patched)


class WaveC4ALivePGTests(unittest.TestCase):
    """Live PostgreSQL 18 witnesses for Wave C4A W6-3 guards."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.client = TestClient(app)

    def setUp(self):
        self.tenant = str(uuid.uuid4())
        self.op_imp_id = str(uuid.uuid4())
        self.op_clean_id = str(uuid.uuid4())
        self.op_desk_id = str(uuid.uuid4())
        self.op_sharp_id = str(uuid.uuid4())
        self.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (self.tenant,))
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, 'Wave C4A Fictional Campus', true)",
                (self.tenant, f"c4a-{self.tenant[:8]}"),
            )
            for oid, handle in (
                (self.op_imp_id, IMP_SEAT),
                (self.op_clean_id, CLEAN_SEAT),
                (self.op_desk_id, DESK_SEAT),
                (self.op_sharp_id, SHARP_SEAT),
            ):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, operator_id, handle, display_name, password_hash, active) "
                    "VALUES (%s, %s, %s, %s, '$2b$12$fictionalhashfictionalhashfictionalhashfictionalha', true)",
                    (self.tenant, oid, handle, handle.replace("-", " ").title()),
                )
        self._env = mock.patch.dict(
            os.environ,
            {"SPINE_TENANT_ID": self.tenant, "SPINE_DATABASE_URL": db_util.DSN},
        )
        self._env.start()
        self.addCleanup(self._env.stop)
        self.addCleanup(lambda: app.dependency_overrides.pop(require_operator, None))

    def _sign_in(self, handle: str, oid: str | None = None):
        lookup = {
            IMP_SEAT: self.op_imp_id,
            CLEAN_SEAT: self.op_clean_id,
            DESK_SEAT: self.op_desk_id,
            SHARP_SEAT: self.op_sharp_id,
        }
        op = _op(handle, oid or lookup.get(handle), tenant_id=self.tenant)
        app.dependency_overrides[require_operator] = lambda: op

    def _seed_card(
        self,
        *,
        implicated_refs=None,
        shield_level: str = "elevated",
        base: str = "active",
        resolve: str = "acknowledged",
        protect: str = "impact_assessing",
    ) -> str:
        card_id = str(uuid.uuid4())
        self.conn.execute(
            "INSERT INTO spine.cards (tenant_id, card_id, base, resolve, protect, implicated_refs) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            (self.tenant, card_id, base, resolve, protect, implicated_refs),
        )
        self.conn.execute(
            "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
            "verification_tier, shield_level, content_text, provenance, intake_priority) "
            "VALUES (%s, %s, 'member_web', 'unverified', %s, 'fictional report', '{}'::jsonb, 'normal')",
            (self.tenant, card_id, shield_level),
        )
        return card_id

    def _seed_wo(self, card_id: str, *, state: str = "linked") -> str:
        wo_id = str(uuid.uuid4())
        their_ref = None if state in ("draft", "pushed", "push_failed") else f"EXT-{wo_id[:8]}"
        self.conn.execute(
            "INSERT INTO spine.work_orders (tenant_id, wo_id, card_id, state, "
            "idempotency_key, their_ref, packet_sha256) VALUES (%s, %s, %s, %s, %s, %s, %s)",
            (self.tenant, wo_id, card_id, state, f"key-{wo_id}", their_ref, "0" * 64),
        )
        return wo_id

    def _seed_page(
        self,
        *,
        card_id: str | None,
        contact_ref: str = DESK_SEAT,
        subject_kind: str = "escalation_task",
        subject_id: str | None = None,
        manual_required: bool = True,
    ) -> str:
        sid = subject_id or str(uuid.uuid4())
        page_id = str(
            self.conn.execute(
                "INSERT INTO spine.pages (tenant_id, subject_kind, subject_id, card_id, "
                "contact_ref, channel, ack_deadline) "
                "VALUES (%s, %s, %s, %s, %s, 'seam', now() + interval '10 minutes') "
                "RETURNING page_id::text",
                (self.tenant, subject_kind, sid, card_id, contact_ref),
            ).fetchone()[0]
        )
        if manual_required:
            self.conn.execute(
                "INSERT INTO spine.page_deliveries (tenant_id, page_id, sealed_cascade, "
                "phase, escalated_at, manual_required_at) "
                "VALUES (%s, %s, 'none_configured', 'manual_required', now(), now())",
                (self.tenant, page_id),
            )
        return page_id

    def test_workorder_close_flat_404_all_states_unicode_and_corrupted(self):
        missing_wo = str(uuid.uuid4())
        self._sign_in(IMP_SEAT)
        for state in ("draft", "pushed", "push_failed", "linked", "status_synced", "closed"):
            card_id = self._seed_card(implicated_refs=[f"\u3000{IMP_SEAT.upper()}\u200b"])
            wo_id = self._seed_wo(card_id, state=state)
            for cause in ("done", "released", "cancelled"):
                r_imp = self.client.post(
                    f"/api/console/work-orders/{wo_id}/close", json={"cause": cause},
                )
                r_miss = self.client.post(
                    f"/api/console/work-orders/{missing_wo}/close", json={"cause": cause},
                )
                self.assertEqual((r_imp.status_code, r_imp.json()), (404, {"detail": console_api._FLAT_MISS_WORK_ORDER}), f"{state}/{cause}")
                self.assertEqual((r_imp.status_code, r_imp.json()), (r_miss.status_code, r_miss.json()))
            cur_state = self.conn.execute(
                "SELECT state FROM spine.work_orders WHERE tenant_id = %s AND wo_id = %s",
                (self.tenant, wo_id),
            ).fetchone()[0]
            self.assertEqual(cur_state, state)

        # UUID alias + corrupted non-empty refs + pre-routing elevated empty/NULL fail closed
        for bad_refs in ([f"{{{self.op_imp_id.upper()}}}"], ["\u200b"], [CLEAN_SEAT, None], None, []):
            c = self._seed_card(implicated_refs=bad_refs)
            w = self._seed_wo(c, state="linked")
            r = self.client.post(f"/api/console/work-orders/{w}/close", json={"cause": "done"})
            self.assertEqual((r.status_code, r.json()), (404, {"detail": console_api._FLAT_MISS_WORK_ORDER}), bad_refs)

        # 0038 belt: non-implicated operator can close elevated WO
        c_ok = self._seed_card(implicated_refs=[IMP_SEAT], shield_level="elevated")
        w_ok = self._seed_wo(c_ok, state="linked")
        self._sign_in(CLEAN_SEAT)
        ok = self.client.post(f"/api/console/work-orders/{w_ok}/close", json={"cause": "released"})
        self.assertEqual(ok.status_code, 200, ok.text)

    def test_ride_back_approve_flat_404_unicode_uuid_and_corrupted_live_pg(self):
        missing_card = str(uuid.uuid4())
        elevated_imp = self._seed_card(
            implicated_refs=[f"\u3000{IMP_SEAT.upper()}\u200b"],
            shield_level="elevated", base="active", resolve="work_done",
        )
        default_imp = self._seed_card(
            implicated_refs=[f"urn:uuid:{self.op_imp_id}"],
            shield_level="default", base="active", resolve="work_done",
        )
        corrupted = self._seed_card(
            implicated_refs=["\u200b", "   "],
            shield_level="elevated", base="active", resolve="work_done",
        )
        elevated_empty = self._seed_card(
            implicated_refs=None,
            shield_level="elevated", base="active", resolve="work_done",
        )

        self._sign_in(IMP_SEAT)
        for cid, label in (
            (elevated_imp, "elevated_unicode"),
            (default_imp, "default_uuid_alias"),
            (corrupted, "corrupted_blank"),
        ):
            r = self.client.post(f"/api/console/cards/{cid}/ride-back", json={"reason": REASON})
            miss = self.client.post(f"/api/console/cards/{missing_card}/ride-back", json={"reason": REASON})
            self.assertEqual((r.status_code, r.json()), (404, {"detail": console_api._FLAT_MISS}), label)
            self.assertEqual((r.status_code, r.json()), (miss.status_code, miss.json()), label)

        # Clean operator on elevated card with empty implicated_refs fails closed (404, no 409 oracle!)
        self._sign_in(CLEAN_SEAT)
        el = self.client.post(f"/api/console/cards/{elevated_empty}/ride-back", json={"reason": REASON})
        self.assertEqual((el.status_code, el.json()), (404, {"detail": console_api._FLAT_MISS}))

        # Clean operator on default-shield card with empty implicated_refs reaches askable()'s 409 refusal
        default_empty = self._seed_card(
            implicated_refs=None,
            shield_level="default", base="active", resolve="work_done",
        )
        ok_default = self.client.post(f"/api/console/cards/{default_empty}/ride-back", json={"reason": REASON})
        self.assertEqual(ok_default.status_code, 409, ok_default.text)
        self.assertIn("the ride-back ask is refused:", ok_default.json()["detail"])

    def test_dispatch_manual_required_fallback_and_ack_w6_3_live_pg(self):
        # 1. Direct elevated card implicating IMP_SEAT with Unicode wrapper
        c_imp = self._seed_card(implicated_refs=[f"\u3000{IMP_SEAT.upper()}\u200b"], shield_level="elevated")
        p_imp = self._seed_page(card_id=c_imp, contact_ref=IMP_SEAT)
        # 2. Pre-routing elevated card (NULL implicated_refs) -> fail closed for non-shield seats
        c_pre = self._seed_card(implicated_refs=None, shield_level="elevated")
        p_pre = self._seed_page(card_id=c_pre, contact_ref=DESK_SEAT)
        # 3. Corrupted non-empty implicated_refs -> fail closed for ALL seats
        c_bad = self._seed_card(implicated_refs=[CLEAN_SEAT, None], shield_level="elevated")
        p_bad = self._seed_page(card_id=c_bad, contact_ref=DESK_SEAT)
        # 4. Elevated card implicating IMP_SEAT via UUID alias
        c_uuid = self._seed_card(implicated_refs=[f"{{{self.op_imp_id.upper()}}}"], shield_level="elevated")
        p_uuid = self._seed_page(card_id=c_uuid, contact_ref=DESK_SEAT)
        # 5. Clean elevated card implicating only someone else ("other-seat")
        c_clean = self._seed_card(implicated_refs=["other-seat"], shield_level="elevated")
        p_clean = self._seed_page(card_id=c_clean, contact_ref=DESK_SEAT)
        # 6. Default-shield card (control)
        c_def = self._seed_card(implicated_refs=[IMP_SEAT], shield_level="default")
        p_def = self._seed_page(card_id=c_def, contact_ref=DESK_SEAT)
        # 7. Assignment on c_imp vs c_clean
        self.conn.execute(
            "INSERT INTO spine.assignment_states (tenant_id, card_id, assignee_ref, assigned_by, "
            "assigned_at, state, ack_deadline) VALUES (%s, %s, %s, %s, now(), 'assigned', now() + interval '1 hour')",
            (self.tenant, c_imp, IMP_SEAT, DESK_SEAT),
        )
        self.conn.execute(
            "INSERT INTO spine.assignment_states (tenant_id, card_id, assignee_ref, assigned_by, "
            "assigned_at, state, ack_deadline) VALUES (%s, %s, %s, %s, now(), 'assigned', now() + interval '1 hour')",
            (self.tenant, c_clean, DESK_SEAT, CLEAN_SEAT),
        )
        # 8. Appeal page whose card_id is NULL on spine.pages but whose born emergency card is c_imp
        appeal_id = str(
            self.conn.execute(
                "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, concerns) "
                "VALUES (%s, NULL, 'member-c4a', %s::jsonb) RETURNING appeal_id::text",
                (self.tenant, json.dumps({"emergency": {"card_id": c_imp}})),
            ).fetchone()[0]
        )
        p_em = self._seed_page(
            card_id=None, contact_ref=DESK_SEAT,
            subject_kind="appeal_unanswered", subject_id=appeal_id,
        )

        # Implicated seat: withheld from /dispatch, /manual-required; flat 404 on /manual-fallback & /acknowledge
        self._sign_in(IMP_SEAT)
        r_disp = self.client.get("/api/console/dispatch")
        self.assertEqual(r_disp.status_code, 200, r_disp.text)
        disp_pids = {p["page_id"] for p in r_disp.json()["pages"]}
        self.assertNotIn(p_imp, disp_pids)
        self.assertNotIn(p_uuid, disp_pids)
        self.assertNotIn(p_pre, disp_pids)
        self.assertNotIn(p_bad, disp_pids)
        self.assertNotIn(p_em, disp_pids)
        self.assertIn(p_clean, disp_pids)
        self.assertIn(p_def, disp_pids)
        disp_assign_cids = {a["card_id"] for a in r_disp.json()["assignments"]}
        self.assertEqual(disp_assign_cids, {c_clean})

        r_man = self.client.get("/api/console/pages/manual-required")
        self.assertEqual(r_man.status_code, 200, r_man.text)
        man_pids = {p["page_id"] for p in r_man.json()["pages"]}
        self.assertEqual(man_pids, {p_clean, p_def})

        missing_page = str(uuid.uuid4())
        r_miss = self.client.post(
            f"/api/console/pages/{missing_page}/manual-fallback",
            json={"outcome": "attempted"},
        )
        for pid, label in (
            (p_imp, "direct_unicode"),
            (p_uuid, "uuid_alias"),
            (p_pre, "pre_routing"),
            (p_bad, "corrupted"),
            (p_em, "emergency_appeal"),
        ):
            r_fb = self.client.post(
                f"/api/console/pages/{pid}/manual-fallback",
                json={"outcome": "attempted"},
            )
            self.assertEqual((r_fb.status_code, r_fb.json()), (404, {"detail": console_api._FLAT_MISS_PAGE}), label)
            self.assertEqual((r_fb.status_code, r_fb.json()), (r_miss.status_code, r_miss.json()), label)

            r_ack = self.client.post(f"/api/console/pages/{pid}/acknowledge", json={})
            self.assertEqual((r_ack.status_code, r_ack.json()), (404, {"detail": console_api._FLAT_MISS_PAGE}), f"ack:{label}")

        # Non-implicated desk seat sees p_imp and p_uuid and p_em, NOT p_pre or p_bad
        self._sign_in(DESK_SEAT)
        r_desk_man = self.client.get("/api/console/pages/manual-required")
        self.assertEqual(r_desk_man.status_code, 200, r_desk_man.text)
        desk_pids = {p["page_id"] for p in r_desk_man.json()["pages"]}
        self.assertEqual(desk_pids, {p_imp, p_uuid, p_em, p_clean, p_def})

        ok_fb = self.client.post(
            f"/api/console/pages/{p_imp}/manual-fallback",
            json={"outcome": "attempted"},
        )
        self.assertEqual(ok_fb.status_code, 200, ok_fb.text)

        # 9. Unicode 16.0 casefold parity on live PG18 (`groß-ops` ↔ `gross-ops`)
        c_sharp = self._seed_card(implicated_refs=["gro\u00df-ops"], shield_level="elevated")
        p_sharp = self._seed_page(card_id=c_sharp, contact_ref=SHARP_SEAT)
        self._sign_in(SHARP_SEAT)
        r_sharp_disp = self.client.get("/api/console/dispatch")
        self.assertEqual(r_sharp_disp.status_code, 200, r_sharp_disp.text)
        self.assertNotIn(p_sharp, {p["page_id"] for p in r_sharp_disp.json()["pages"]})
        r_sharp_man = self.client.get("/api/console/pages/manual-required")
        self.assertEqual(r_sharp_man.status_code, 200, r_sharp_man.text)
        self.assertNotIn(p_sharp, {p["page_id"] for p in r_sharp_man.json()["pages"]})
        r_sharp_fb = self.client.post(
            f"/api/console/pages/{p_sharp}/manual-fallback",
            json={"outcome": "attempted"},
        )
        self.assertEqual((r_sharp_fb.status_code, r_sharp_fb.json()), (404, {"detail": console_api._FLAT_MISS_PAGE}))


if __name__ == "__main__":
    unittest.main()
