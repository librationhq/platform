"""Zero-DB witness for issue #2357: work-order elevated promotion TOCTOU.

Proves (without any database connection; classified ``--no-database`` by
``road/suite.py``):
1. ``draft_work_order(..., refuse_elevated=True)`` checks
   ``assert_session_tenant``, acquires ``SELECT 1 FROM spine.cards ... FOR SHARE``
   inside the transaction before reading reports or composing a packet, re-checks
   ``shield_level = 'elevated'`` under that lock, and withholds with a typed
   ``Refused(cause="elevated_withheld")`` (zero ``work_orders`` inserts, zero
   ``workorder.*`` seals, zero ``port.create`` calls) when elevated mid-race.
2. ``worker._draft_work_orders()`` passes ``refuse_elevated=True`` to
   ``draft_work_order``, counts ``Refused(cause="elevated_withheld")`` in
   ``elevated_withheld`` (not ``drafted``, ``in_flight``, or ``failures``), and
   still counts ``Refused(cause="in_flight")`` in ``in_flight``.
3. ``draft_work_order(..., refuse_elevated=False)`` (default, explicit human
   draft) composes the packet INSIDE the ``FOR SHARE`` transaction so concurrent
   elevation yields minimal W6-2/W7-2 metadata (``elevated_minimal=True``,
   ``received_at/report_count/graph_release=None``, ``unresolved_count<=1``),
   and releases the transaction (``tx_depth == 0``) before calling
   ``port.create``.
4. Unset or mismatched session tenant raises ``ValueError`` before locking,
   inserting, sealing, or calling the port.

All fixtures use fictional data only (``@example.edu``, ``555-01xx``, fixed UTC
timestamps).
"""
from __future__ import annotations

import json
import unittest
from unittest import mock

from packages.spine import worker
from packages.spine.workorder.contract import (
    UNCOMPOSABLE_V1,
    Created,
    RedactedPacketView,
    Refused,
)
from packages.spine.workorder.store import draft_work_order


TENANT_ID = "00000000-0000-4000-8000-0000000000e1"
OTHER_TENANT = "00000000-0000-4000-8000-0000000000e2"
CARD_ID = "11111111-0000-4000-8000-0000000000c1"
WO_ID = "22222222-0000-4000-8000-0000000000d1"
STAMP_OK = "2026-08-04T04:00:00Z"


class _FakeWalk:
    def __init__(
        self,
        reached=("asset-opener-aspen-w",),
        unknown_entities=("unrecognised-token-1", "unrecognised-token-2"),
        graph_release="meridian-ridge-graph/v0",
    ):
        self.reached = list(reached)
        self.unknown_entities = list(unknown_entities)
        self.graph_release = graph_release


class _FakeCursor:
    def __init__(self, state):
        self._state = state
        self.rowcount = 0
        self._next_row = None
        self._next_rows = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        self._state["queries"].append((sql, params, self._state["tx_depth"]))
        if "INSERT INTO spine.event_staging" in sql:
            tenant_id, card_id, literal, payload_json = params
            self._state["seals"].append(
                (tenant_id, card_id, literal, json.loads(payload_json))
            )
            self.rowcount = 1
            self._next_row = None
            return
        result = self._state["handler"](sql, params, self._state)
        if isinstance(result, tuple) and len(result) == 2 and result[0] == "__rowcount__":
            self.rowcount = result[1]
            self._next_row = None
        elif isinstance(result, tuple) and len(result) == 2 and result[0] == "__rows__":
            self._next_rows = list(result[1])
            self.rowcount = len(self._next_rows)
            self._next_row = self._next_rows[0] if self._next_rows else None
        else:
            self._next_row = result
            self.rowcount = 1 if result is not None else 0

    def fetchone(self):
        return self._next_row

    def fetchall(self):
        return list(self._next_rows)


class _FakeTx:
    def __init__(self, state):
        self._state = state

    def __enter__(self):
        self._state["tx_depth"] += 1
        return self

    def __exit__(self, exc_type, exc, tb):
        self._state["tx_depth"] -= 1
        return False


class _FakeConn:
    def __init__(self, handler):
        self.state = {
            "queries": [],
            "seals": [],
            "tx_depth": 0,
            "handler": handler,
        }

    def cursor(self):
        return _FakeCursor(self.state)

    def transaction(self):
        return _FakeTx(self.state)


class _RecordingPort:
    def __init__(self, conn, their_ref="CMMS-2357"):
        self._conn = conn
        self._their_ref = their_ref
        self.requests = []
        self.tx_depths_at_create = []

    def create(self, request):
        self.requests.append(request)
        self.tx_depths_at_create.append(self._conn.state["tx_depth"])
        return Created(their_ref=self._their_ref)


class _FailIfCalledPort:
    def create(self, _request):
        raise AssertionError("port.create must not be called for withheld/refused draft")


class DraftWorkOrderElevatedToctouUnitTest(unittest.TestCase):
    """Zero-DB contract witnesses for issue #2357."""

    def test_refuse_elevated_locks_card_for_share_and_withholds_on_mid_race_promotion(self):
        """Under refuse_elevated=True, draft_work_order checks tenant context,
        locks spine.cards FOR SHARE, re-reads shield_level inside that lock, and
        returns Refused(cause='elevated_withheld') with zero writes/seals/pushes.
        """
        promoted_on_lock = {"elevated": False}

        def handler(sql, _params, _state):
            if "SELECT spine.current_tenant()" in sql:
                return (TENANT_ID,)
            if "FROM spine.cards" in sql and "FOR SHARE" in sql:
                # Simulate a concurrent promoter committing just as FOR SHARE is granted.
                promoted_on_lock["elevated"] = True
                return (1,)
            if "bool_or(shield_level = 'elevated')" in sql:
                return (promoted_on_lock["elevated"],)
            if "INSERT INTO spine.work_orders" in sql:
                raise AssertionError("must not insert work_orders for elevated withheld card")
            return None

        conn = _FakeConn(handler)
        out = draft_work_order(
            conn,
            tenant_id=TENANT_ID,
            card_id=CARD_ID,
            port=_FailIfCalledPort(),
            refuse_elevated=True,
        )

        self.assertEqual(out, Refused(cause="elevated_withheld"))
        self.assertEqual(conn.state["seals"], [])
        self.assertEqual(conn.state["tx_depth"], 0)

        # Verify exact query ordering inside the transaction (tx_depth >= 1):
        # assert_session_tenant -> SELECT 1 FROM spine.cards ... FOR SHARE -> bool_or(elevated)
        q_idx = {}
        for i, (sql, params, depth) in enumerate(conn.state["queries"]):
            if "SELECT spine.current_tenant()" in sql:
                q_idx.setdefault("tenant", (i, depth))
            if "FROM spine.cards" in sql and "FOR SHARE" in sql:
                self.assertEqual(params, (TENANT_ID, CARD_ID))
                q_idx.setdefault("lock", (i, depth))
            if "bool_or(shield_level = 'elevated')" in sql:
                self.assertEqual(params, (TENANT_ID, CARD_ID))
                q_idx.setdefault("elevated", (i, depth))

        self.assertIn("tenant", q_idx)
        self.assertIn("lock", q_idx)
        self.assertIn("elevated", q_idx)
        self.assertGreaterEqual(q_idx["tenant"][1], 1)
        self.assertGreaterEqual(q_idx["lock"][1], 1)
        self.assertGreaterEqual(q_idx["elevated"][1], 1)
        self.assertLess(q_idx["tenant"][0], q_idx["lock"][0])
        self.assertLess(q_idx["lock"][0], q_idx["elevated"][0])
        self.assertFalse(
            any("INSERT INTO spine.work_orders" in sql for sql, _, _ in conn.state["queries"])
        )

    def test_refuse_elevated_also_withholds_if_composed_packet_is_elevated(self):
        """Even if a report becomes elevated between the initial check and
        compose_packet, refuse_elevated=True withholds before INSERT/seal/push.
        """
        elevated_pkt = RedactedPacketView(
            card_id=CARD_ID,
            locations=("asset-opener-aspen-w",),
            priority="normal",
            received_at=None,
            report_count=None,
            graph_release=None,
            elevated=True,
            unresolved_count=1,
            absent_fields=UNCOMPOSABLE_V1,
        )

        def handler(sql, _params, _state):
            if "SELECT spine.current_tenant()" in sql:
                return (TENANT_ID,)
            if "FROM spine.cards" in sql and "FOR SHARE" in sql:
                return (1,)
            if "bool_or(shield_level = 'elevated')" in sql:
                return (False,)
            if "INSERT INTO spine.work_orders" in sql:
                raise AssertionError("must not insert when composed packet is elevated")
            return None

        conn = _FakeConn(handler)
        with mock.patch("packages.spine.workorder.store.compose_packet", return_value=elevated_pkt):
            out = draft_work_order(
                conn,
                tenant_id=TENANT_ID,
                card_id=CARD_ID,
                port=_FailIfCalledPort(),
                refuse_elevated=True,
            )

        self.assertEqual(out, Refused(cause="elevated_withheld"))
        self.assertEqual(conn.state["seals"], [])
        self.assertEqual(conn.state["tx_depth"], 0)

    def test_explicit_human_draft_refuse_elevated_false_composes_minimal_packet_under_lock(self):
        """Default refuse_elevated=False permits explicit human drafting of an
        elevated card, composes the packet INSIDE the FOR SHARE transaction so
        concurrent promotion yields minimal W6-2/W7-2 metadata, seals
        elevated_minimal=True, and calls port.create ONLY after tx release.
        """
        promoted_on_lock = {"elevated": False}
        walk_depths = []

        def fake_walk_facts(_cur, tenant_id, card_id):
            self.assertEqual((tenant_id, card_id), (TENANT_ID, CARD_ID))
            walk_depths.append(conn.state["tx_depth"])
            return _FakeWalk(
                reached=("asset-opener-aspen-w",),
                unknown_entities=("unknown-a", "unknown-b", "unknown-c"),
                graph_release="meridian-ridge-graph/v0",
            )

        def handler(sql, _params, _state):
            if "SELECT spine.current_tenant()" in sql:
                return (TENANT_ID,)
            if "FROM spine.cards" in sql and "FOR SHARE" in sql:
                promoted_on_lock["elevated"] = True
                return (1,)
            if "bool_or(shield_level = 'elevated')" in sql:
                return (promoted_on_lock["elevated"],)
            if "to_char(min(received_at)" in sql:
                return (STAMP_OK, 4, 0)
            if "SELECT count(*) FROM spine.work_orders" in sql:
                return (0,)
            if "INSERT INTO spine.work_orders" in sql:
                return (WO_ID,)
            if "UPDATE spine.work_orders" in sql:
                return ("__rowcount__", 1)
            return None

        conn = _FakeConn(handler)
        port = _RecordingPort(conn, their_ref="CMMS-ELEV-1")
        with mock.patch("packages.spine.workorder.store.walk_facts", side_effect=fake_walk_facts):
            wo_id, outcome = draft_work_order(
                conn,
                tenant_id=TENANT_ID,
                card_id=CARD_ID,
                port=port,
                refuse_elevated=False,
            )

        self.assertEqual(wo_id, WO_ID)
        self.assertEqual(outcome, Created(their_ref="CMMS-ELEV-1"))
        # compose_packet ran inside the locked transaction (tx_depth >= 1).
        self.assertEqual(walk_depths, [1])
        # port.create ran AFTER the transaction committed (no lock-across-I/O).
        self.assertEqual(port.tx_depths_at_create, [0])
        self.assertEqual(len(port.requests), 1)

        pkt = port.requests[0].packet
        self.assertTrue(pkt.elevated)
        self.assertIsNone(pkt.received_at)
        self.assertIsNone(pkt.report_count)
        self.assertIsNone(pkt.graph_release)
        self.assertEqual(pkt.locations, ("asset-opener-aspen-w",))
        self.assertEqual(pkt.priority, "tripwire_lexicon")
        self.assertEqual(pkt.unresolved_count, 1)

        # workorder.drafted seal must attest elevated_minimal: True.
        drafted_seals = [p for _, _, lit, p in conn.state["seals"] if lit == "workorder.drafted"]
        self.assertEqual(len(drafted_seals), 1)
        self.assertIs(drafted_seals[0]["elevated_minimal"], True)

        # Verify compose_packet's reports query happened AFTER FOR SHARE inside tx.
        lock_idx = next(
            i for i, (sql, _, _) in enumerate(conn.state["queries"])
            if "FROM spine.cards" in sql and "FOR SHARE" in sql
        )
        compose_idx, compose_depth = next(
            (i, d) for i, (sql, _, d) in enumerate(conn.state["queries"])
            if "to_char(min(received_at)" in sql
        )
        self.assertGreater(compose_idx, lock_idx)
        self.assertGreaterEqual(compose_depth, 1)

    def test_draft_work_order_refuses_unset_or_mismatched_session_tenant(self):
        """Missing or mismatched app.tenant_id fails loudly before lock/write/push."""
        for session_tenant in (None, OTHER_TENANT):
            for refuse_flag in (True, False):
                with self.subTest(session_tenant=session_tenant, refuse_elevated=refuse_flag):
                    def handler(sql, _params, _state, st=session_tenant):
                        if "SELECT spine.current_tenant()" in sql:
                            return (st,)
                        raise AssertionError(f"unexpected query after tenant mismatch: {sql}")

                    conn = _FakeConn(handler)
                    with self.assertRaises(ValueError):
                        draft_work_order(
                            conn,
                            tenant_id=TENANT_ID,
                            card_id=CARD_ID,
                            port=_FailIfCalledPort(),
                            refuse_elevated=refuse_flag,
                        )
                    self.assertEqual(conn.state["seals"], [])
                    self.assertEqual(conn.state["tx_depth"], 0)

    def test_worker_draft_work_orders_passes_refuse_elevated_and_counts_withheld_separately(self):
        """worker._draft_work_orders passes refuse_elevated=True and routes
        Refused(cause='elevated_withheld') into elevated_withheld (NOT in_flight,
        NOT drafted, NOT failures), while keeping Refused(cause='in_flight') in
        in_flight.
        """
        card_withheld = "11111111-0000-4000-8000-0000000000c1"
        card_in_flight = "11111111-0000-4000-8000-0000000000c2"
        card_drafted = "11111111-0000-4000-8000-0000000000c3"

        def worker_handler(sql, _params, _state):
            if "SELECT spine.current_tenant()" in sql:
                return (TENANT_ID,)
            if "SELECT count(*) FROM spine.cards c WHERE" in sql:
                return (2,)  # 2 already elevated at set-read time
            if "SELECT c.card_id FROM spine.cards c WHERE" in sql:
                return ("__rows__", [(card_withheld,), (card_in_flight,), (card_drafted,)])
            if "SELECT count(*) FROM spine.work_orders WHERE" in sql:
                return (0,)
            return None

        seen_calls = []

        def fake_draft(conn, *, tenant_id, card_id, port, refuse_elevated=False):
            seen_calls.append((tenant_id, card_id, refuse_elevated))
            if card_id == card_withheld:
                return Refused(cause="elevated_withheld")
            if card_id == card_in_flight:
                return Refused(cause="in_flight", idempotency_key="k-in-flight")
            return (WO_ID, Created(their_ref=WO_ID))

        conn = _FakeConn(worker_handler)
        with (
            mock.patch.object(worker, "_card_is_elevated", return_value=False),
            mock.patch.object(worker, "draft_work_order", fake_draft),
        ):
            report = worker._draft_work_orders(conn, tenant_id=TENANT_ID)

        self.assertEqual(
            seen_calls,
            [
                (TENANT_ID, card_withheld, True),
                (TENANT_ID, card_in_flight, True),
                (TENANT_ID, card_drafted, True),
            ],
        )
        self.assertEqual(report["elevated_withheld"], 3)
        self.assertEqual(report["in_flight"], 1)
        self.assertEqual(report["drafted"], 1)
        self.assertEqual(report["push_failed"], 0)
        self.assertEqual(report["failures"], [])

    def test_worker_draft_work_orders_stays_compatible_with_legacy_4arg_test_patch(self):
        """FLOOR test_workorder.py patches worker.draft_work_order with a 4-arg
        callable (conn, *, tenant_id, card_id, port); worker._draft_work_orders
        must still surface RuntimeError rather than TypeError on that double.
        """
        def worker_handler(sql, _params, _state):
            if "SELECT spine.current_tenant()" in sql:
                return (TENANT_ID,)
            if "SELECT count(*) FROM spine.cards c WHERE" in sql:
                return (0,)
            if "SELECT c.card_id FROM spine.cards c WHERE" in sql:
                return ("__rows__", [(CARD_ID,)])
            if "SELECT count(*) FROM spine.work_orders WHERE" in sql:
                return (0,)
            return None

        def legacy_dies(conn, *, tenant_id, card_id, port):
            raise RuntimeError("call rowan at 555-0199")

        conn = _FakeConn(worker_handler)
        with (
            mock.patch.object(worker, "_card_is_elevated", return_value=False),
            mock.patch.object(worker, "draft_work_order", legacy_dies),
        ):
            report = worker._draft_work_orders(conn, tenant_id=TENANT_ID)

        self.assertEqual(
            report["failures"],
            [{"card_id": CARD_ID, "error": "RuntimeError"}],
        )
        self.assertNotIn("555" + "-0199", repr(report))


if __name__ == "__main__":
    unittest.main()
