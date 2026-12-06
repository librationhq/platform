"""Issue #844: a clock-ended dispatch (`dispatch_expired`) whose signed
audience cannot be read must fail closed by opening a card escalation task
naming the notice in the same transaction that serves its audience slot.

Zero-DB unit and contract witnesses driving `notify/lifecycle.py` through
`_end_notice` and its audience-readability helpers. Fictional identifiers
only (`example.edu`, `555-01xx`, synthetic UUIDs).
"""
from __future__ import annotations

import contextlib
import json
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.notify import lifecycle  # noqa: E402
from packages.spine.statespec.model import TERMINALS  # noqa: E402

TENANT = "00000000-0000-4000-8000-000000000844"
CARD = "11111111-1111-4111-8111-111111111844"
NOTICE = "22222222-2222-4222-8222-222222222844"
NOTICE_2 = "33333333-3333-4333-8333-333333333844"
APPROVAL = "44444444-4444-4444-8444-444444444844"
SNAPSHOT = "55555555-5555-4555-8555-555555555844"
REF_A = "66666666-6666-4666-8666-666666666844"
REF_B = "77777777-7777-4777-8777-777777777844"
REF_C = "88888888-8888-4888-8888-888888888844"
MEMBER_1 = "member-844-alpha"
MEMBER_2 = "member-844-bravo"
EXPIRY = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)


class _FakeCursor:
    """Scripted cursor for zero-DB contract checks."""

    def __init__(self, conn, responder):
        self.connection = conn
        self._responder = responder
        self.executed = []
        self._one = None
        self._many = []

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql, params=None):
        self.executed.append((sql, params))
        res = self._responder(sql, params)
        if isinstance(res, tuple) and len(res) == 2 and res[0] == "many":
            self._many = res[1]
            self._one = res[1][0] if res[1] else None
        else:
            self._one = res
            self._many = [res] if res is not None else []

    def fetchone(self):
        return self._one

    def fetchall(self):
        return list(self._many)


class _FakeConn:
    """Fake psycopg connection tracking nested savepoints (`transaction()`)."""

    def __init__(self, responder, *, closed=False):
        self._responder = responder
        self.closed = closed
        self.tx_depth = 0
        self.tx_entered = 0
        self.tx_rolled_back = 0
        self.cursors = []

    @contextlib.contextmanager
    def transaction(self):
        self.tx_depth += 1
        self.tx_entered += 1
        try:
            yield
        except Exception:
            self.tx_rolled_back += 1
            raise
        finally:
            self.tx_depth -= 1

    def cursor(self):
        cur = _FakeCursor(self, self._responder)
        self.cursors.append(cur)
        return cur


class UnreadableAudienceNamingTest(unittest.TestCase):
    def test_kind_canonicalizes_notice_uuid_and_pins_prefix(self):
        self.assertEqual(
            lifecycle.UNREADABLE_AUDIENCE_KIND_PREFIX,
            "dispatch_expired_unreadable_audience:")
        k1 = lifecycle.unreadable_audience_kind(NOTICE.upper())
        k2 = lifecycle.unreadable_audience_kind(uuid.UUID(NOTICE))
        k3 = lifecycle.unreadable_audience_kind(NOTICE_2)
        self.assertEqual(
            k1, f"dispatch_expired_unreadable_audience:{NOTICE}")
        self.assertEqual(k1, k2)
        self.assertNotEqual(k1, k3)
        self.assertIn(NOTICE, k1)

    def test_kind_refuses_non_uuid_input(self):
        for bad in ("", "ex1r2-not-a-snapshot", None, "notice-1"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    lifecycle.unreadable_audience_kind(bad)


class ParseSnapshotIdTest(unittest.TestCase):
    def test_accepts_pg_uuid_forms_preserving_raw_string(self):
        for raw in (
            SNAPSHOT,
            SNAPSHOT.upper(),
            SNAPSHOT.replace("-", ""),
            f"{{{SNAPSHOT}}}",
            f"{{{SNAPSHOT.replace('-', '')}}}",
        ):
            with self.subTest(raw=raw):
                self.assertEqual(lifecycle._parse_snapshot_id(raw), raw)

    def test_rejects_missing_malformed_or_python_only_uuid_forms(self):
        for bad in (
            None,
            "",
            "   ",
            "ex1r2-not-a-snapshot",
            f"urn:uuid:{SNAPSHOT}",
            f"{{{{{{{SNAPSHOT}}}}}}}",
            f"{{{SNAPSHOT}",
            f"{SNAPSHOT}}}",
            "55555555--5555-4555-8555-555555555844",
            "55555555-55554555-8555-555555555844",
            f"{SNAPSHOT}\n",
            f" {SNAPSHOT} ",
            123,
            True,
            {},
            [],
        ):
            with self.subTest(bad=bad):
                self.assertIsNone(lifecycle._parse_snapshot_id(bad))


class ValidatedTraceReasonRefsTest(unittest.TestCase):
    def test_accepts_valid_traces_preserving_raw_pg_uuids(self):
        raw_upper = REF_A.upper()
        raw_braced = f"{{{REF_B}}}"
        raw_compact = REF_C.replace("-", "")
        ok, refs = lifecycle._validated_trace_reason_refs(
            [{"reason_refs": [raw_upper], "high_need": False},
             {"reason_refs": [raw_braced, raw_compact], "high_need": True}],
            recipient_count=2)
        self.assertTrue(ok)
        self.assertEqual(refs, [[raw_upper], [raw_braced, raw_compact]])

        ok0, refs0 = lifecycle._validated_trace_reason_refs([], recipient_count=0)
        self.assertTrue(ok0)
        self.assertEqual(refs0, [])

    def test_rejects_corrupt_count_length_mismatch_or_container(self):
        one = [{"reason_refs": [REF_A], "high_need": False}]
        two = [
            {"reason_refs": [REF_A], "high_need": False},
            {"reason_refs": [REF_B], "high_need": True},
        ]
        cases = [
            ([], 1),
            (one, 3),   # truncated traces (len < recipient_count)
            (two, 1),   # excess traces (len > recipient_count)
            (one, 0),   # non-empty traces with zero recipient_count
            ([], -1),
            ([], True),
            ([], False),
            ([], "0"),
            (None, 0),
            ({}, 0),
            ("[]", 0),
            (42, 1),
            (["not-a-dict"], 1),
            ([None], 1),
        ]
        for traces, count in cases:
            with self.subTest(traces=traces, count=count):
                ok, refs = lifecycle._validated_trace_reason_refs(
                    traces, recipient_count=count)
                self.assertFalse(ok)
                self.assertEqual(refs, [])

    def test_rejects_missing_or_non_boolean_high_need(self):
        for trace in (
            {"reason_refs": [REF_A]},
            {"reason_refs": [REF_A], "high_need": None},
            {"reason_refs": [REF_A], "high_need": "private-badbool"},
            {"reason_refs": [REF_A], "high_need": "true"},
            {"reason_refs": [REF_A], "high_need": 1},
            {"reason_refs": [REF_A], "high_need": 0},
        ):
            with self.subTest(trace=trace):
                ok, refs = lifecycle._validated_trace_reason_refs(
                    [trace], recipient_count=1)
                self.assertFalse(ok)
                self.assertEqual(refs, [])

    def test_rejects_missing_empty_non_uuid_or_python_only_reason_refs(self):
        good = {"reason_refs": [REF_A], "high_need": False}
        bad_traces = (
            {"high_need": False},
            {"reason_refs": [], "high_need": False},
            {"reason_refs": None, "high_need": False},
            {"reason_refs": REF_A, "high_need": False},
            {"reason_refs": {REF_A: True}, "high_need": False},
            {"reason_refs": ["not-a-uuid"], "high_need": False},
            {"reason_refs": [f"urn:uuid:{REF_B}"], "high_need": False},
            {"reason_refs": [f"{{{{{{{REF_B}}}}}}}"], "high_need": False},
            {"reason_refs": ["77777777--7777-4777-8777-777777777844"],
             "high_need": False},
            {"reason_refs": [f"{REF_B}\n"], "high_need": False},
            {"reason_refs": [123], "high_need": False},
            {"reason_refs": [None], "high_need": False},
            {"reason_refs": [REF_B, "bad-second"], "high_need": True},
        )
        for bad in bad_traces:
            with self.subTest(bad=bad):
                ok, refs = lifecycle._validated_trace_reason_refs(
                    [good, bad], recipient_count=2)
                self.assertFalse(ok)
                self.assertEqual(refs, [])


class SignedAudienceReadableDbThinTest(unittest.TestCase):
    def _run_check(self, responder, *, approval_id=APPROVAL, closed=False):
        conn = _FakeConn(responder, closed=closed)
        with conn.cursor() as cur:
            result = lifecycle._signed_audience_readable(
                conn, cur, tenant_id=TENANT, approval_id=approval_id)
        return result, conn

    def _assert_tenant_scoped(self, sql, params):
        if "spine.approvals" in sql:
            self.assertIn("a.tenant_id = %s", sql)
            self.assertEqual(params, (TENANT, APPROVAL))
        elif "spine.impact_snapshots" in sql:
            self.assertIn("tenant_id = %s", sql)
            self.assertEqual(params[0], TENANT)
        elif "spine.memberships" in sql:
            self.assertEqual(sql.count("tenant_id = %s"), 2)
            self.assertEqual(params[0], TENANT)
            self.assertEqual(params[2], TENANT)
            self.assertEqual(params[1], params[3])
        else:
            raise AssertionError(f"unexpected SQL: {sql}")

    def test_none_approval_id_returns_false_without_querying(self):
        ok, conn = self._run_check(lambda sql, p: None, approval_id=None)
        self.assertFalse(ok)
        self.assertEqual(conn.tx_entered, 0)
        self.assertEqual(conn.cursors[0].executed, [])

    def test_missing_approval_or_bad_snapshot_id_or_missing_snapshot(self):
        # Missing approval row
        def missing_approval(sql, params):
            self._assert_tenant_scoped(sql, params)
            return None

        ok, conn = self._run_check(missing_approval)
        self.assertFalse(ok)
        self.assertEqual(conn.tx_entered, 1)
        self.assertEqual(conn.tx_rolled_back, 0)

        # Non-UUID and Python-only UUID forms in approval artifact
        for bad_snap in (
            "ex1r2-not-a-snapshot",
            f"urn:uuid:{SNAPSHOT}",
            f"{{{{{{{SNAPSHOT}}}}}}}",
            "55555555--5555-4555-8555-555555555844",
        ):
            with self.subTest(bad_snap=bad_snap):
                def bad_approval(sql, params, val=bad_snap):
                    self._assert_tenant_scoped(sql, params)
                    if "spine.approvals" in sql:
                        return (val,)
                    raise AssertionError(f"should not query snapshot: {sql}")

                ok, bad_conn = self._run_check(bad_approval)
                self.assertFalse(ok)
                self.assertEqual(len(bad_conn.cursors[0].executed), 1)
                self.assertEqual(bad_conn.tx_rolled_back, 0)

        # Valid UUID snapshot_id, missing snapshot row
        def missing_snap(sql, params):
            self._assert_tenant_scoped(sql, params)
            if "spine.approvals" in sql:
                return (SNAPSHOT,)
            self.assertEqual(params, (TENANT, SNAPSHOT))
            return None

        ok, miss_conn = self._run_check(missing_snap)
        self.assertFalse(ok)
        self.assertEqual(len(miss_conn.cursors[0].executed), 2)
        self.assertEqual(miss_conn.tx_rolled_back, 0)

    def test_passes_raw_pg_uuids_and_resolves_distinct_people(self):
        raw_snap = f"{{{SNAPSHOT.upper()}}}"
        raw_ref_a = REF_A.upper()
        raw_ref_b = f"{{{REF_B}}}"
        raw_ref_c = REF_C.replace("-", "")
        traces = [
            {"reason_refs": [raw_ref_a, raw_ref_b], "high_need": False},
            {"reason_refs": [raw_ref_c], "high_need": True},
        ]
        seen_params = {}

        def responder(sql, params):
            self._assert_tenant_scoped(sql, params)
            if "spine.approvals" in sql:
                return (raw_snap,)
            if "spine.impact_snapshots" in sql:
                seen_params["snapshot"] = params[1]
                return (traces, 2)
            if "spine.memberships" in sql:
                seen_params["refs"] = params[1]
                # PG returns canonical id::text; REF_A resolves to MEMBER_1
                # (REF_B missing, trace 1 still resolves to 1 person),
                # REF_C resolves to MEMBER_2 -> 2 distinct people == count 2
                return ("many", [(REF_A, MEMBER_1), (REF_C, MEMBER_2)])
            raise AssertionError(f"unexpected SQL: {sql}")

        ok, conn = self._run_check(responder)
        self.assertTrue(ok)
        self.assertEqual(conn.tx_entered, 1)
        self.assertEqual(seen_params["snapshot"], raw_snap)
        self.assertEqual(
            seen_params["refs"], sorted({raw_ref_a, raw_ref_b, raw_ref_c}))

    def test_returns_false_when_any_trace_has_zero_resolved_refs(self):
        traces = [
            {"reason_refs": [REF_A], "high_need": False},
            {"reason_refs": [REF_B], "high_need": True},
        ]

        def responder(sql, params):
            self._assert_tenant_scoped(sql, params)
            if "spine.approvals" in sql:
                return (SNAPSHOT,)
            if "spine.impact_snapshots" in sql:
                return (traces, 2)
            if "spine.memberships" in sql:
                return ("many", [(REF_A, MEMBER_1)])  # REF_B dangling
            raise AssertionError(f"unexpected SQL: {sql}")

        ok, conn = self._run_check(responder)
        self.assertFalse(ok)
        self.assertEqual(len(conn.cursors[0].executed), 3)
        self.assertEqual(conn.tx_rolled_back, 0)

    def test_returns_false_when_traces_collapse_onto_fewer_distinct_people(self):
        cases = [
            # Duplicate reason_ref across two traces
            ("same_ref",
             [{"reason_refs": [REF_A], "high_need": False},
              {"reason_refs": [REF_A], "high_need": True}],
             [(REF_A, MEMBER_1)]),
            # Distinct reason_refs that belong to the same member_ref
            ("two_refs_same_member",
             [{"reason_refs": [REF_A], "high_need": False},
              {"reason_refs": [REF_B], "high_need": True}],
             [(REF_A, MEMBER_1), (REF_B, MEMBER_1)]),
            # Single trace mixing two distinct people's reason_refs
            ("single_trace_two_members",
             [{"reason_refs": [REF_A, REF_B], "high_need": False}],
             [(REF_A, MEMBER_1), (REF_B, MEMBER_2)]),
            # Trace 1 mixes two people while trace 2 overlaps one (same total count!)
            ("mixed_trace_plus_overlap",
             [{"reason_refs": [REF_A, REF_B], "high_need": False},
              {"reason_refs": [REF_A], "high_need": True}],
             [(REF_A, MEMBER_1), (REF_B, MEMBER_2)]),
            # Trace 1 mixes two people while trace 2 is dangling (same total count!)
            ("mixed_trace_plus_dangling",
             [{"reason_refs": [REF_A, REF_B], "high_need": False},
              {"reason_refs": [REF_C], "high_need": True}],
             [(REF_A, MEMBER_1), (REF_B, MEMBER_2)]),
        ]
        for label, traces, mirror_rows in cases:
            with self.subTest(label=label):
                def responder(sql, params, tr=traces, rows=mirror_rows):
                    self._assert_tenant_scoped(sql, params)
                    if "spine.approvals" in sql:
                        return (SNAPSHOT,)
                    if "spine.impact_snapshots" in sql:
                        return (tr, len(tr))
                    if "spine.memberships" in sql:
                        return ("many", rows)
                    raise AssertionError(f"unexpected SQL: {sql}")

                ok, collapse_conn = self._run_check(responder)
                self.assertFalse(ok)
                self.assertEqual(len(collapse_conn.cursors[0].executed), 3)
                self.assertEqual(collapse_conn.tx_rolled_back, 0)

    def test_returns_false_when_traces_truncated_against_recipient_count(self):
        def responder(sql, params):
            self._assert_tenant_scoped(sql, params)
            if "spine.approvals" in sql:
                return (SNAPSHOT,)
            if "spine.impact_snapshots" in sql:
                return ([{"reason_refs": [REF_A], "high_need": False}], 3)
            raise AssertionError(f"should not query mirror: {sql}")

        ok, conn = self._run_check(responder)
        self.assertFalse(ok)
        self.assertEqual(len(conn.cursors[0].executed), 2)
        self.assertEqual(conn.tx_rolled_back, 0)

    def test_zero_recipient_snapshot_is_readable_without_mirror_query(self):
        queries = []

        def responder(sql, params):
            self._assert_tenant_scoped(sql, params)
            queries.append(sql)
            if "spine.approvals" in sql:
                return (SNAPSHOT,)
            if "spine.impact_snapshots" in sql:
                return ([], 0)
            raise AssertionError(f"unexpected SQL: {sql}")

        ok, zero_conn = self._run_check(responder)
        self.assertTrue(ok)
        self.assertEqual(len(queries), 2)
        self.assertEqual(zero_conn.tx_rolled_back, 0)

    def test_sql_error_rolls_back_savepoint_and_returns_false_if_conn_alive(self):
        def responder(sql, params):
            self._assert_tenant_scoped(sql, params)
            raise RuntimeError("malformed jsonb")

        ok, conn = self._run_check(responder, closed=False)
        self.assertFalse(ok)
        self.assertEqual(conn.tx_entered, 1)
        self.assertEqual(conn.tx_rolled_back, 1)

    def test_dead_connection_is_reraised_never_masked_as_unreadable(self):
        def responder(sql, params):
            self._assert_tenant_scoped(sql, params)
            raise RuntimeError("server closed the connection unexpectedly")

        with self.assertRaises(RuntimeError):
            self._run_check(responder, closed=True)


class EndNoticeUnreadableAudienceHoldContractTest(unittest.TestCase):
    def _drive_end(self, *, act="dispatch_expire", card_base="triaged",
                   readable=False):
        opened_tasks = []
        staged_events = []

        def responder(sql, params):
            if sql.startswith("UPDATE spine.notices SET state = %s"):
                return (CARD, APPROVAL, EXPIRY)
            if "UPDATE spine.delivery_projections" in sql:
                return ("many", [])
            if "SELECT delivery_id::text FROM spine.delivery_projections" in sql:
                return ("many", [])
            if "SELECT base FROM spine.cards" in sql:
                return (card_base,)
            if "INSERT INTO spine.event_staging" in sql:
                staged_events.append((params[2], json.loads(params[3])))
                return None
            return None

        conn = _FakeConn(responder)

        def fake_open_task(cur, *, tenant_id, card_id, kind):
            opened_tasks.append((tenant_id, card_id, kind, conn.tx_depth))
            return "99999999-9999-4999-8999-999999999844"

        with (
            mock.patch.object(lifecycle, "assert_session_tenant"),
            mock.patch.object(lifecycle, "lock_notice_parent"),
            mock.patch.object(lifecycle, "complete_protect"),
            mock.patch.object(lifecycle, "_signed_audience_readable",
                              return_value=readable) as read_mock,
            mock.patch.object(lifecycle, "open_task",
                              side_effect=fake_open_task),
            self.assertLogs("packages.spine.notify.lifecycle",
                            level="ERROR") if (
                                act == "dispatch_expire" and not readable
                            ) else contextlib.nullcontext() as logs,
        ):
            out = lifecycle._end_notice(
                conn, tenant_id=TENANT, notice_id=NOTICE,
                actor_ref="notify.expiry_sweeper",
                reason="the notice's own expiry passed",
                act=act, actor_type="system_job",
                require_due=(act in ("dispatch_expire", "expire")),
                due_before=None)
        return out, opened_tasks, staged_events, read_mock, logs

    def test_unreadable_dispatch_expired_opens_hold_in_same_transaction(self):
        out, tasks, events, read_mock, logs = self._drive_end(
            act="dispatch_expire", card_base="triaged", readable=False)
        self.assertEqual(out["state"], "dispatch_expired")
        read_mock.assert_called_once()
        self.assertEqual(
            tasks,
            [(TENANT, CARD, lifecycle.unreadable_audience_kind(NOTICE), 1)])
        self.assertEqual([lit for lit, _ in events], ["notice.expired"])
        self.assertIn("reached_at_end", events[0][1])
        self.assertIn(NOTICE, "\n".join(logs.output))
        self.assertIn(CARD, "\n".join(logs.output))

    def test_readable_dispatch_expired_opens_no_hold(self):
        out, tasks, events, read_mock, _ = self._drive_end(
            act="dispatch_expire", card_base="triaged", readable=True)
        self.assertEqual(out["state"], "dispatch_expired")
        read_mock.assert_called_once()
        self.assertEqual(tasks, [])
        self.assertEqual([lit for lit, _ in events], ["notice.expired"])

    def test_unreadable_dispatch_expired_on_terminal_card_skips_stale_flag(self):
        for base in sorted(b.value for b in TERMINALS):
            with self.subTest(base=base):
                out, tasks, events, read_mock, logs = self._drive_end(
                    act="dispatch_expire", card_base=base, readable=False)
                self.assertEqual(out["state"], "dispatch_expired")
                read_mock.assert_called_once()
                self.assertEqual(tasks, [])
                self.assertEqual([lit for lit, _ in events], ["notice.expired"])
                self.assertIn(NOTICE, "\n".join(logs.output))

    def test_active_expire_and_resolve_never_check_or_open_unreadable_hold(self):
        for act in ("expire", "resolve"):
            with self.subTest(act=act):
                out, tasks, events, read_mock, _ = self._drive_end(
                    act=act, card_base="active", readable=False)
                read_mock.assert_not_called()
                self.assertEqual(tasks, [])
                self.assertEqual(len(events), 1)


if __name__ == "__main__":
    unittest.main()
