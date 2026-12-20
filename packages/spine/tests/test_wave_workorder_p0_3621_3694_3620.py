"""Zero-DB regression witnesses for workorder wave P0/P1 (#3621, #3694, #3620).

Drives ``packages/spine/workorder/{contract,store,stub}.py`` through public entry
points with zero database connection (included in ``road/suite.py --no-database``).
All fixtures use fictional data only (``@example.edu``, ``555-01xx``, fixed UTC
timestamps).
"""
from __future__ import annotations

import json
import unittest
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from types import MappingProxyType
from unittest import mock

import psycopg

from packages.spine.workorder.contract import (
    CONTRACT_VERSION,
    UNCOMPOSABLE_V1,
    Created,
    CreateRequest,
    PollResult,
    RedactedPacketView,
    Refused,
    _FrozenMapping,
    _sanitize_packet_value,
    idempotency_key,
)
from packages.spine.workorder.store import (
    OwnStore,
    _refuse_a_foreign_contract,
    draft_work_order,
    packet_sha256,
    record_poll,
)
from packages.spine.workorder.stub import StubbedVendor


TENANT_ID = "00000000-0000-4000-8000-0000000000f4"
OTHER_TENANT = "00000000-0000-4000-8000-0000000000f5"
CARD_ID = "11111111-0000-4000-8000-0000000000a4"
WO_ID = "22222222-0000-4000-8000-0000000000b4"
STAMP_OK = "2026-08-04T04:00:00Z"


def _valid_packet_kwargs(**overrides):
    base = dict(
        card_id="card-aspen-04",
        locations=("asset-opener-aspen-w",),
        priority="normal",
        received_at=STAMP_OK,
        report_count=2,
        graph_release="meridian-ridge-graph/v0",
        elevated=False,
        unresolved_count=0,
        absent_fields=UNCOMPOSABLE_V1,
    )
    base.update(overrides)
    return base


class _HashableMapping(Mapping):
    """Hashable Mapping subclass usable as a dict key or yielded by Mapping.items()."""

    def __init__(self, pairs):
        self._pairs = tuple(pairs)

    def __getitem__(self, key):
        for k, v in self._pairs:
            if k == key:
                return v
        raise KeyError(key)

    def __iter__(self):
        for k, _v in self._pairs:
            yield k

    def __len__(self):
        return len(self._pairs)

    def __hash__(self):
        return hash(self._pairs)


class _ItemsMapping(Mapping):
    """Mapping whose items() yields arbitrary (key, value) pairs."""

    def __init__(self, pairs):
        self._pairs = tuple(pairs)

    def __getitem__(self, key):
        for k, v in self._pairs:
            if k == key:
                return v
        raise KeyError(key)

    def __iter__(self):
        for k, _v in self._pairs:
            yield k

    def __len__(self):
        return len(self._pairs)

    def items(self):
        return iter(self._pairs)


class _EvilStr(str):
    pass


class _FakeCursor:
    def __init__(self, state):
        self._state = state
        self.rowcount = 0
        self._next_row = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        self._state["queries"].append((sql, params))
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
        else:
            self._next_row = result
            self.rowcount = 1 if result is not None else 0

    def fetchone(self):
        return self._next_row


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


class _UntouchedConn:
    """Allows session-tenant check only; fails if any table query or tx starts."""

    def cursor(self):
        class _Cur:
            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def execute(self, sql, params=None):
                if "SELECT spine.current_tenant()" in sql:
                    return
                raise AssertionError(f"unexpected query before guard refusal: {sql}")

            def fetchone(self):
                return (TENANT_ID,)

        return _Cur()

    def transaction(self):
        raise AssertionError("pre-DB guard must refuse before opening a transaction")


class Issue3694ReinitBypassTest(unittest.TestCase):
    """[P0] #3694: _FrozenMapping and frozen contract dataclasses refuse re-__init__."""

    def test_frozen_mapping_reinit_refused_without_mutating_proxy(self):
        fm = _FrozenMapping({"loc": "asset-opener-aspen-w"})
        with self.assertRaises((TypeError, AttributeError)):
            fm.__init__({"loc": "Rowan Hale called 555-0142"})
        self.assertEqual(dict(fm), {"loc": "asset-opener-aspen-w"})
        self.assertEqual(fm["loc"], "asset-opener-aspen-w")

        with self.assertRaises((TypeError, AttributeError)):
            fm.__init__(123)  # type: ignore[arg-type]
        self.assertEqual(dict(fm), {"loc": "asset-opener-aspen-w"})

        pkt = RedactedPacketView(**_valid_packet_kwargs(locations={"loc": "asset-opener-aspen-w"}))
        orig_sha = packet_sha256(pkt)
        with self.assertRaises((TypeError, AttributeError)):
            pkt.locations.__init__({"loc": "Rowan Hale called 555-0142"})
        self.assertEqual(dict(pkt.locations), {"loc": "asset-opener-aspen-w"})
        self.assertEqual(packet_sha256(pkt), orig_sha)

    def test_redacted_packet_view_reinit_refused_immediately_without_mutation(self):
        pkt = RedactedPacketView(**_valid_packet_kwargs())
        orig_dict = asdict(pkt)
        orig_sha = packet_sha256(pkt)

        # Re-init with different valid args must raise TypeError/AttributeError without mutating.
        with self.assertRaises((TypeError, AttributeError)):
            pkt.__init__(**_valid_packet_kwargs(card_id="card-mutated-99"))
        self.assertEqual(asdict(pkt), orig_dict)
        self.assertEqual(packet_sha256(pkt), orig_sha)

        # Re-init with PII/invalid args must raise TypeError/AttributeError BEFORE any write.
        with self.assertRaises((TypeError, AttributeError)):
            pkt.__init__(**_valid_packet_kwargs(card_id="Rowan Hale called 555-0142"))
        self.assertEqual(pkt.card_id, "card-aspen-04")
        self.assertEqual(asdict(pkt), orig_dict)
        self.assertEqual(packet_sha256(pkt), orig_sha)

        # Direct unbound class __init__ call and direct __post_init__ call must also fail cleanly.
        with self.assertRaises((TypeError, AttributeError)):
            RedactedPacketView.__init__(
                pkt, **_valid_packet_kwargs(locations=("Rowan Hale 555-0142",))
            )
        self.assertEqual(asdict(pkt), orig_dict)

        with self.assertRaises((TypeError, AttributeError)):
            pkt.__post_init__()
        self.assertEqual(asdict(pkt), orig_dict)

        self.assertFalse(hasattr(RedactedPacketView.__init__, "__wrapped__"))

    def test_hollow_redacted_packet_failed_init_is_atomic_and_writes_no_fields(self):
        hollow = object.__new__(RedactedPacketView)
        with self.assertRaises(ValueError):
            hollow.__init__(
                **_valid_packet_kwargs(
                    card_id="card-atomic-check",
                    absent_fields=("Rowan Hale called 555-0142",),
                )
            )
        with self.assertRaises(AttributeError):
            object.__getattribute__(hollow, "card_id")
        with self.assertRaises(AttributeError):
            object.__getattribute__(hollow, "locations")
        with self.assertRaises(ValueError):
            packet_sha256(hollow)
        with self.assertRaises(ValueError):
            CreateRequest(idempotency_key="k-atomic", packet=hollow)

    def test_all_other_contract_dataclasses_refuse_reinit_without_mutating(self):
        pkt_a = RedactedPacketView(**_valid_packet_kwargs(card_id="card-a"))
        pkt_b = RedactedPacketView(**_valid_packet_kwargs(card_id="card-b"))

        req = CreateRequest(idempotency_key="k-a", packet=pkt_a)
        with self.assertRaises((TypeError, AttributeError)):
            req.__init__(idempotency_key="k-b", packet=pkt_b, contract_version="contract/v99")
        self.assertEqual(req.idempotency_key, "k-a")
        self.assertIs(req.packet, pkt_a)
        self.assertEqual(req.contract_version, CONTRACT_VERSION)
        self.assertFalse(hasattr(CreateRequest.__init__, "__wrapped__"))

        created = Created(their_ref="CMMS-100")
        with self.assertRaises((TypeError, AttributeError)):
            created.__init__(their_ref="Rowan Hale 555-0142")
        self.assertEqual(created.their_ref, "CMMS-100")
        self.assertFalse(hasattr(Created.__init__, "__wrapped__"))

        refused = Refused(cause="wire_stubbed", packet_sha256="abc", idempotency_key="k-1")
        with self.assertRaises((TypeError, AttributeError)):
            refused.__init__(cause="Rowan Hale 555-0142", packet_sha256="zzz", idempotency_key="k-2")
        self.assertEqual(refused.cause, "wire_stubbed")
        self.assertEqual(refused.packet_sha256, "abc")
        self.assertEqual(refused.idempotency_key, "k-1")
        self.assertFalse(hasattr(Refused.__init__, "__wrapped__"))

        poll = PollResult(their_ref="CMMS-100", status="in_progress", assignee="ops.kim")
        with self.assertRaises((TypeError, AttributeError)):
            poll.__init__(their_ref="CMMS-999", status="closed", assignee="Rowan Hale 555-0142")
        self.assertEqual(poll.their_ref, "CMMS-100")
        self.assertEqual(poll.status, "in_progress")
        self.assertEqual(poll.assignee, "ops.kim")
        self.assertFalse(hasattr(PollResult.__init__, "__wrapped__"))


class Issue3621ObjectNewForgeryAndLeaseWedgeTest(unittest.TestCase):
    """[P0] #3621: defeat object.__new__ forgery and uncaught AttributeError lease wedge."""

    def _forged_packet(self, **overrides):
        pkt = object.__new__(RedactedPacketView)
        vals = _valid_packet_kwargs(**overrides)
        for k, v in vals.items():
            object.__setattr__(pkt, k, v)
        return pkt

    def _forged_request(self, *, idempotency_key_val="k-forged", packet_val=None, version=CONTRACT_VERSION):
        req = object.__new__(CreateRequest)
        object.__setattr__(req, "idempotency_key", idempotency_key_val)
        object.__setattr__(req, "packet", packet_val)
        object.__setattr__(req, "contract_version", version)
        return req

    def test_forged_hollow_populated_subclass_and_tampered_packets_refused_everywhere(self):
        @dataclass(frozen=True)
        class _SubPacket(RedactedPacketView):
            pass

        hollow_pkt = object.__new__(RedactedPacketView)
        forged_pii_pkt = self._forged_packet(locations=("Rowan Hale called 555-0142",))
        forged_clean_pkt = self._forged_packet()
        forged_list_pkt = self._forged_packet(locations=["asset-opener-aspen-w"])
        sub_pkt = _SubPacket(**_valid_packet_kwargs())
        tampered_pii_pkt = RedactedPacketView(**_valid_packet_kwargs())
        object.__setattr__(tampered_pii_pkt, "locations", ("Rowan Hale called 555-0142",))
        tampered_list_pkt = RedactedPacketView(**_valid_packet_kwargs())
        object.__setattr__(tampered_list_pkt, "locations", ["asset-opener-aspen-w"])

        bad_packets = (
            ("hollow", hollow_pkt),
            ("forged_pii", forged_pii_pkt),
            ("forged_clean", forged_clean_pkt),
            ("forged_list", forged_list_pkt),
            ("subclass", sub_pkt),
            ("tampered_pii", tampered_pii_pkt),
            ("tampered_list", tampered_list_pkt),
        )
        for label, bad_pkt in bad_packets:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    CreateRequest(idempotency_key="k-1", packet=bad_pkt)
                with self.assertRaises(ValueError):
                    packet_sha256(bad_pkt)

                forged_req = self._forged_request(packet_val=bad_pkt)
                with self.assertRaises(ValueError):
                    _refuse_a_foreign_contract(forged_req)

                stub = StubbedVendor()
                with self.assertRaises(ValueError):
                    stub.create(forged_req)
                self.assertEqual(stub.would_have_crossed, [])

                with self.assertRaises(ValueError):
                    OwnStore(_UntouchedConn(), TENANT_ID).create(forged_req)

                # Even if placed on an otherwise sealed CreateRequest via object.__setattr__,
                # boundary re-validation must still refuse before crossing!
                good_pkt = RedactedPacketView(**_valid_packet_kwargs())
                tampered_req = CreateRequest(idempotency_key="k-tampered", packet=good_pkt)
                object.__setattr__(tampered_req, "packet", bad_pkt)
                with self.assertRaises(ValueError):
                    _refuse_a_foreign_contract(tampered_req)
                stub2 = StubbedVendor()
                with self.assertRaises(ValueError):
                    stub2.create(tampered_req)
                self.assertEqual(stub2.would_have_crossed, [])
                with self.assertRaises(ValueError):
                    OwnStore(_UntouchedConn(), TENANT_ID).create(tampered_req)

    def test_hollow_and_forged_create_request_refused_with_value_error_and_no_stub_mutation(self):
        good_pkt = RedactedPacketView(**_valid_packet_kwargs())
        hollow_req = object.__new__(CreateRequest)
        partial_req = object.__new__(CreateRequest)
        object.__setattr__(partial_req, "contract_version", CONTRACT_VERSION)
        object.__setattr__(partial_req, "idempotency_key", "k-partial")
        forged_full_req = self._forged_request(packet_val=good_pkt)

        for label, bad_req in (
            ("hollow", hollow_req),
            ("partial", partial_req),
            ("forged_full", forged_full_req),
        ):
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    _refuse_a_foreign_contract(bad_req)

                stub = StubbedVendor()
                with self.assertRaises(ValueError):
                    stub.create(bad_req)
                self.assertEqual(stub.would_have_crossed, [])

                with self.assertRaises(ValueError):
                    OwnStore(_UntouchedConn(), TENANT_ID).create(bad_req)

    def test_hollow_or_forged_port_outcomes_degrade_cleanly_without_lease_wedge(self):
        pkt = RedactedPacketView(**_valid_packet_kwargs())
        sha = packet_sha256(pkt)
        expected_key = idempotency_key(TENANT_ID, CARD_ID, generation=0)

        forged_created = object.__new__(Created)
        object.__setattr__(forged_created, "their_ref", "CMMS-FORGED")
        forged_refused = object.__new__(Refused)
        object.__setattr__(forged_refused, "cause", "wire_stubbed")

        bad_outcomes = (
            ("hollow_created", object.__new__(Created)),
            ("forged_created", forged_created),
            ("hollow_refused", object.__new__(Refused)),
            ("forged_refused", forged_refused),
        )
        for label, raw in bad_outcomes:
            with self.subTest(case=label):
                def handler(sql, _params, _state):
                    if "SELECT spine.current_tenant()" in sql:
                        return (TENANT_ID,)
                    if "FROM spine.cards" in sql and "FOR SHARE" in sql:
                        return (1,)
                    if "bool_or(shield_level = 'elevated')" in sql:
                        return (False,)
                    if "SELECT count(*)" in sql:
                        return (0,)
                    if "INSERT INTO spine.work_orders" in sql:
                        return (WO_ID,)
                    if "UPDATE spine.work_orders" in sql:
                        return ("__rowcount__", 1)
                    return None

                conn = _FakeConn(handler)

                class _BadOutcomePort:
                    def create(self, _request, _raw=raw):
                        return _raw

                with mock.patch("packages.spine.workorder.store.compose_packet", return_value=pkt):
                    wo, outcome = draft_work_order(
                        conn, tenant_id=TENANT_ID, card_id=CARD_ID, port=_BadOutcomePort()
                    )
                self.assertEqual(wo, WO_ID)
                self.assertEqual(
                    outcome,
                    Refused(
                        cause="port_outcome_invalid",
                        packet_sha256=sha,
                        idempotency_key=expected_key,
                    ),
                )
                self.assertEqual(
                    [lit for _, _, lit, _ in conn.state["seals"]],
                    ["workorder.drafted", "workorder.sync_degraded"],
                )
                degraded = conn.state["seals"][1][3]
                self.assertEqual(degraded["cause"], "port_outcome_invalid")
                self.assertTrue(degraded["manual_entry_available"])
                updates = [
                    params for sql, params in conn.state["queries"]
                    if "UPDATE spine.work_orders" in sql
                ]
                self.assertEqual(len(updates), 1)
                self.assertEqual(updates[0][0], "push_failed")

    def test_hollow_and_forged_poll_result_raise_value_error_not_attribute_error(self):
        hollow_poll = object.__new__(PollResult)
        forged_poll = object.__new__(PollResult)
        object.__setattr__(forged_poll, "their_ref", "CMMS-1")
        object.__setattr__(forged_poll, "status", "in_progress")
        object.__setattr__(forged_poll, "assignee", None)

        for label, bad_poll in (("hollow", hollow_poll), ("forged", forged_poll)):
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    record_poll(
                        _UntouchedConn(),
                        tenant_id=TENANT_ID,
                        wo_id=WO_ID,
                        result=bad_poll,
                    )


class Issue3620StoreAndContractHardeningTest(unittest.TestCase):
    """[P1] #3620: UniqueViolation tenancy, missing-card FOR SHARE, frozen _AS_FOREIGN, str keys."""

    def test_unique_violation_recovery_enforces_assert_session_tenant(self):
        pkt = RedactedPacketView(**_valid_packet_kwargs())

        # Case 1: Session tenant lost or switched after UniqueViolation rollback -> ValueError!
        for recovery_tenant in (None, OTHER_TENANT):
            with self.subTest(recovery_tenant=recovery_tenant):
                uv_triggered = {"done": False}

                def handler(sql, _params, _state, rt=recovery_tenant):
                    if "SELECT spine.current_tenant()" in sql:
                        return (rt,) if uv_triggered["done"] else (TENANT_ID,)
                    if "FROM spine.cards" in sql and "FOR SHARE" in sql:
                        return (1,)
                    if "bool_or(shield_level = 'elevated')" in sql:
                        return (False,)
                    if "SELECT count(*)" in sql:
                        if uv_triggered["done"]:
                            raise AssertionError(
                                "UniqueViolation recovery must check assert_session_tenant "
                                "before querying spine.work_orders"
                            )
                        return (2,)
                    if "INSERT INTO spine.work_orders" in sql:
                        uv_triggered["done"] = True
                        raise psycopg.errors.UniqueViolation("lease held")
                    return None

                conn = _FakeConn(handler)
                with mock.patch("packages.spine.workorder.store.compose_packet", return_value=pkt):
                    with self.assertRaises(ValueError):
                        draft_work_order(conn, tenant_id=TENANT_ID, card_id=CARD_ID, port=StubbedVendor())

        # Case 2: Valid session tenant during recovery -> asserts tenant BEFORE count(*) and returns in_flight.
        uv_triggered_ok = {"done": False}

        def ok_handler(sql, _params, _state):
            if "SELECT spine.current_tenant()" in sql:
                return (TENANT_ID,)
            if "FROM spine.cards" in sql and "FOR SHARE" in sql:
                return (1,)
            if "bool_or(shield_level = 'elevated')" in sql:
                return (False,)
            if "SELECT count(*)" in sql:
                return (4,)
            if "INSERT INTO spine.work_orders" in sql:
                uv_triggered_ok["done"] = True
                raise psycopg.errors.UniqueViolation("lease held")
            return None

        ok_conn = _FakeConn(ok_handler)
        with mock.patch("packages.spine.workorder.store.compose_packet", return_value=pkt):
            outcome = draft_work_order(ok_conn, tenant_id=TENANT_ID, card_id=CARD_ID, port=StubbedVendor())
        self.assertEqual(
            outcome,
            Refused(cause="in_flight", idempotency_key=idempotency_key(TENANT_ID, CARD_ID, generation=4)),
        )
        insert_idx = next(
            i for i, (sql, _) in enumerate(ok_conn.state["queries"])
            if "INSERT INTO spine.work_orders" in sql
        )
        post_insert = [sql for sql, _ in ok_conn.state["queries"][insert_idx + 1 :]]
        tenant_pos = next(i for i, sql in enumerate(post_insert) if "SELECT spine.current_tenant()" in sql)
        count_pos = next(i for i, sql in enumerate(post_insert) if "SELECT count(*)" in sql)
        self.assertLess(tenant_pos, count_pos)

    def test_draft_work_order_missing_card_for_share_raises_value_error_immediately(self):
        class _FailIfCalledPort:
            def create(self, _request):
                raise AssertionError("port.create must not be called for a missing card")

        for refuse_flag in (False, True):
            with self.subTest(refuse_elevated=refuse_flag):
                def handler(sql, _params, _state):
                    if "SELECT spine.current_tenant()" in sql:
                        return (TENANT_ID,)
                    if "FROM spine.cards" in sql and "FOR SHARE" in sql:
                        return None
                    raise AssertionError(
                        f"draft_work_order must refuse immediately when card is missing: {sql}"
                    )

                conn = _FakeConn(handler)
                with self.assertRaises(ValueError) as ctx:
                    draft_work_order(
                        conn,
                        tenant_id=TENANT_ID,
                        card_id=CARD_ID,
                        port=_FailIfCalledPort(),
                        refuse_elevated=refuse_flag,
                    )
                self.assertIn(CARD_ID, str(ctx.exception))
                self.assertEqual(conn.state["seals"], [])
                self.assertEqual(conn.state["tx_depth"], 0)

    def test_own_store_as_foreign_is_mapping_proxy_and_immutable(self):
        self.assertIsInstance(OwnStore._AS_FOREIGN, MappingProxyType)
        self.assertEqual(
            OwnStore._AS_FOREIGN,
            {"linked": "in_progress", "status_synced": "in_progress", "closed": "closed"},
        )
        with self.assertRaises(TypeError):
            OwnStore._AS_FOREIGN["draft"] = "in_progress"  # type: ignore[index]
        with self.assertRaises(TypeError):
            del OwnStore._AS_FOREIGN["linked"]  # type: ignore[attr-defined]
        with self.assertRaises(AttributeError):
            OwnStore._AS_FOREIGN.clear()  # type: ignore[attr-defined]

    def test_sanitize_packet_value_enforces_exact_str_keys_and_never_raises_unhashable_typeerror(self):
        nested_hashable = _HashableMapping((("k", "v"),))
        nested_proxy = MappingProxyType({"k": "v"})

        bad_mappings = (
            ("dict_hashable_mapping_key", {nested_hashable: "ok"}),
            ("mapping_proxy_key", _ItemsMapping(((nested_proxy, "ok"),))),
            ("mapping_hashable_mapping_key", _ItemsMapping(((nested_hashable, "ok"),))),
            ("dict_int_key", {1: "ok"}),
            ("dict_none_key", {None: "ok"}),
            ("dict_tuple_key", {("a", "b"): "ok"}),
            ("dict_bool_key", {True: "ok"}),
            ("dict_evil_str_key", {_EvilStr("ok"): "ok"}),
            ("mapping_int_key", _ItemsMapping(((1, "ok"),))),
            ("mapping_evil_str_key", _ItemsMapping(((_EvilStr("ok"), "ok"),))),
            ("hollow_frozen_mapping", object.__new__(_FrozenMapping)),
        )
        for label, bad in bad_mappings:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    _sanitize_packet_value(bad, field_name="locations")
                with self.assertRaises(ValueError):
                    RedactedPacketView(**_valid_packet_kwargs(locations=bad))

        # Lawful mappings with exact str keys still construct, freeze, and hash cleanly.
        for label, good in (
            ("plain_dict", {"zone": "asset-opener-aspen-w"}),
            ("mapping_proxy", MappingProxyType({"zone": "asset-opener-aspen-w"})),
        ):
            with self.subTest(good_case=label):
                pkt = RedactedPacketView(**_valid_packet_kwargs(locations=good))
                self.assertIs(type(pkt.locations), _FrozenMapping)
                self.assertEqual(dict(pkt.locations), {"zone": "asset-opener-aspen-w"})
                self.assertEqual(len(packet_sha256(pkt)), 64)


if __name__ == "__main__":
    unittest.main()
