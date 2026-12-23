"""Zero-DB witness for the workorder shield belt, `_is_stamp` ASCII law, and CMMS contract.

Drives `packages/spine/workorder/{contract,stub,store}.py` through public entry points
with zero database connection (verified via `road.suite.no_database`). All fixtures use
fictional data only (`@example.edu`, `555-01xx` inside prose, fixed timestamps).
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
import unittest
from collections import deque
from dataclasses import asdict, dataclass
from unittest import mock

import psycopg

from packages.spine.workorder.contract import (
    CONFLICT_MATRIX,
    CONTRACT_VERSION,
    DIVERGENT_STATUS,
    FOREIGN_STATUS,
    POLLABLE_STATES,
    POLL_OUTCOMES,
    UNCOMPOSABLE_V1,
    Created,
    CreateRequest,
    PollResult,
    RedactedPacketView,
    Refused,
    WorkOrderPort,
    _STAMP,
    _every_string,
    _is_stamp,
    idempotency_key,
    is_name_shaped,
)
from packages.spine.workorder.store import (
    CLOSE_CAUSES,
    OwnStore,
    _refuse_a_foreign_contract,
    abandon_draft,
    close_work_order,
    compose_packet,
    draft_work_order,
    manual_entry_packet,
    packet_sha256,
    record_manual_entry,
    record_poll,
)
from packages.spine.workorder.stub import StubbedVendor


TENANT_ID = "00000000-0000-4000-8000-0000000000f1"
CARD_ID = "11111111-0000-4000-8000-0000000000a1"
WO_ID = "22222222-0000-4000-8000-0000000000b2"
STAMP_OK = "2026-05-01T12:00:00Z"


def _valid_packet_kwargs(**overrides):
    base = dict(
        card_id="card-aspen-01",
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


class _CustomIterable:
    """Custom non-sequence Iterable for proving `_every_string` uses no type list."""

    def __init__(self, items):
        self._items = items

    def __iter__(self):
        return iter(self._items)


class _FakeWalk:
    def __init__(self, reached=(), unknown_entities=(), graph_release="meridian-ridge-graph/v0"):
        self.reached = list(reached)
        self.unknown_entities = list(unknown_entities)
        self.graph_release = graph_release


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
        if "SELECT spine.current_tenant()" in sql:
            self.rowcount = 1
            self._next_row = (TENANT_ID,)
            return
        if "INSERT INTO spine.event_staging" in sql:
            tenant_id, card_id, literal, payload_json = params
            self._state["seals"].append((tenant_id, card_id, literal, json.loads(payload_json)))
            self.rowcount = 1
            self._next_row = None
            return
        handler = self._state["handler"]
        result = handler(sql, params)
        if isinstance(result, tuple) and len(result) == 2 and result[0] == "__rowcount__":
            self.rowcount = result[1]
            self._next_row = None
        else:
            self._next_row = result
            self.rowcount = 1 if result is not None else 0

    def fetchone(self):
        return self._next_row

    def fetchall(self):
        if self._next_row is None:
            return []
        if isinstance(self._next_row, list):
            return list(self._next_row)
        return [self._next_row]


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
    """Pure in-memory cursor/transaction double — zero database dependency."""

    def __init__(self, handler=None):
        self.state = {
            "queries": [],
            "seals": [],
            "tx_depth": 0,
            "handler": handler or (lambda _sql, _params: None),
        }

    def cursor(self):
        return _FakeCursor(self.state)

    def transaction(self):
        return _FakeTx(self.state)


class _UntouchedConn:
    """Fails immediately if a pre-DB guard queries any table or opens a write
    transaction (allows tenancy-first `SELECT spine.current_tenant()` per #3267)."""

    def cursor(self):
        class _TenancyCur:
            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def execute(self, sql, params=None):
                if "SELECT spine.current_tenant()" in sql:
                    return
                raise AssertionError(
                    "pre-DB guard must refuse before querying any table"
                )

            def fetchone(self):
                return (TENANT_ID,)

        return _TenancyCur()

    def transaction(self):
        raise AssertionError("pre-DB guard must refuse before opening a transaction")


class TimestampAsciiBeltTest(unittest.TestCase):
    """Witnesses for `_is_stamp` and `RedactedPacketView.received_at`."""

    def test_valid_utc_iso8601_instants_and_leap_days_are_accepted(self):
        valid = (
            "2026-05-01T12:00:00Z",
            "2026-08-04T04:00:00Z",
            "2000-01-01T00:00:00Z",
            "2099-12-31T23:59:59Z",
            "2028-02-29T00:00:00Z",
            "2000-02-29T23:59:59Z",
            "0001-01-01T00:00:00Z",
            "9999-12-31T23:59:59Z",
        )
        for stamp in valid:
            with self.subTest(stamp=stamp):
                self.assertTrue(_is_stamp(stamp))
                pkt = RedactedPacketView(**_valid_packet_kwargs(received_at=stamp))
                self.assertEqual(pkt.received_at, stamp)

    def test_non_ascii_unicode_digits_are_rejected_in_every_position(self):
        """Python's `strptime` compiles `\\d` without `re.ASCII`, admitting non-ASCII digits."""
        non_ascii_cases = (
            ("arabic-indic year", "٢٠٢٦-08-04T04:00:00Z"),
            ("fullwidth year", "２０２６-08-04T04:00:00Z"),
            ("devanagari year", "२०२६-08-04T04:00:00Z"),
            ("arabic-indic all fields", "٢٠٢٦-٠٨-٠٤T٠٤:٠٠:٠٠Z"),
            ("fullwidth all fields", "２０２６-０８-０４T０４:００:００Z"),
            ("devanagari all fields", "२०२६-०८-०४T०४:००:००Z"),
            ("arabic-indic day", "2026-08-1٤T04:00:00Z"),
            ("arabic-indic hour", "2026-08-04T1٢:00:00Z"),
            ("arabic-indic minute", "2026-08-04T04:0٥:00Z"),
            ("arabic-indic second", "2026-08-04T04:00:0٩Z"),
            ("fullwidth second", "2026-08-04T04:00:0９Z"),
            ("devanagari day", "2026-08-1४T04:00:00Z"),
        )
        for label, bad in non_ascii_cases:
            with self.subTest(label=label, bad=bad):
                self.assertFalse(_is_stamp(bad), f"_is_stamp admitted {label}: {bad!r}")
                with self.assertRaises(ValueError, msg=f"RedactedPacketView admitted {label}: {bad!r}"):
                    RedactedPacketView(**_valid_packet_kwargs(received_at=bad))

    def test_unpadded_and_space_padded_single_digit_fields_are_rejected(self):
        cases = (
            "2026-5-1T9:5:3Z",
            "2026-5-01T09:05:03Z",
            "2026-05-1T09:05:03Z",
            "2026-05-01T9:05:03Z",
            "2026-05-01T09:5:03Z",
            "2026-05-01T09:05:3Z",
            "2026-08- 4T04:00:00Z",
            "2026-08-04T 4:00:00Z",
            "2026-08- 4T 4:00:00Z",
        )
        for bad in cases:
            with self.subTest(bad=bad):
                self.assertFalse(_is_stamp(bad), f"_is_stamp admitted {bad!r}")
                with self.assertRaises(ValueError):
                    RedactedPacketView(**_valid_packet_kwargs(received_at=bad))

    def test_trailing_newline_case_variants_offsets_and_separators_are_rejected(self):
        cases = (
            "2026-05-01T12:00:00Z\n",
            "2026-05-01T12:00:00Z\r\n",
            "\n2026-05-01T12:00:00Z",
            " 2026-05-01T12:00:00Z",
            "2026-05-01T12:00:00Z ",
            "2026-05-01T12:00:00z",
            "2026-05-01t12:00:00Z",
            "2026-05-01t12:00:00z",
            "2026-05-01 12:00:00Z",
            "2026-05-01T12:00:00+00:00",
            "2026-05-01T12:00:00-00:00",
            "2026-05-01T12:00:00+00",
            "2026-05-01T12:00:00.000Z",
            "12026-05-01T12:00:00Z",
            "026-05-01T12:00:00Z",
            "2026/05/01T12:00:00Z",
            "2026-05-01",
            "banana",
            "",
        )
        for bad in cases:
            with self.subTest(bad=bad):
                self.assertFalse(_is_stamp(bad), f"_is_stamp admitted {bad!r}")
                with self.assertRaises(ValueError):
                    RedactedPacketView(**_valid_packet_kwargs(received_at=bad))
        # Isolate the `_STAMP` regex belt itself: `\Z` must reject trailing `\n`
        # independently of `strptime` (would fail if `\Z` were weakened to `$`).
        self.assertIsNone(_STAMP.match("2026-05-01T12:00:00Z\n"))
        self.assertIsNone(_STAMP.match("\n2026-05-01T12:00:00Z"))

    def test_calendar_impossible_dates_and_clock_times_are_rejected(self):
        cases = (
            "2026-02-29T00:00:00Z",  # non-leap year
            "1900-02-29T00:00:00Z",  # century non-leap year
            "2026-02-30T00:00:00Z",
            "2026-04-31T00:00:00Z",
            "2026-06-31T00:00:00Z",
            "2026-13-01T00:00:00Z",
            "2026-00-01T00:00:00Z",
            "2026-01-00T00:00:00Z",
            "2026-01-32T00:00:00Z",
            "0000-01-01T00:00:00Z",
            "2026-01-01T24:00:00Z",
            "2026-01-01T00:60:00Z",
            "2026-01-01T00:00:60Z",
            "2026-13-45T99:99:99Z",
        )
        for bad in cases:
            with self.subTest(bad=bad):
                self.assertFalse(_is_stamp(bad), f"_is_stamp admitted impossible calendar {bad!r}")
                with self.assertRaises(ValueError):
                    RedactedPacketView(**_valid_packet_kwargs(received_at=bad))

    def test_non_string_inputs_return_false_and_raise_value_error_on_packet(self):
        self.assertFalse(_is_stamp(None))  # type: ignore[arg-type]
        for bad in (20260501, 0, True, False, b"2026-05-01T12:00:00Z", ["2026-05-01T12:00:00Z"], {"t": STAMP_OK}):
            with self.subTest(bad=bad):
                self.assertFalse(_is_stamp(bad))  # type: ignore[arg-type]
                with self.assertRaises(ValueError) as ctx:
                    RedactedPacketView(**_valid_packet_kwargs(received_at=bad))
                self.assertIn("received_at", str(ctx.exception))
        # None is explicitly permitted on RedactedPacketView (elevated minimal form).
        pkt = RedactedPacketView(**_valid_packet_kwargs(received_at=None))
        self.assertIsNone(pkt.received_at)


class NameBeltAndShieldTypeTest(unittest.TestCase):
    """Witnesses for `is_name_shaped`, `_every_string`, and `RedactedPacketView`."""

    def test_is_name_shaped_enforces_exact_ascii_range_and_length_bounds(self):
        admitted = (
            "!",
            "~",
            "!~",
            "a",
            "a" * 64,
            "asset-opener-aspen-w",
            "meridian-ridge-graph/v0",
            "ops.kim",
            "CMMS-42",
        )
        for token in admitted:
            with self.subTest(admitted=token):
                self.assertTrue(is_name_shaped(token))

        refused = (
            "",
            "a" * 65,
            " ",
            "a b",
            "asset-1\n",
            "asset-1\r",
            "asset-1\t",
            "\x00abc",
            "a\x1cb",
            "a\x1db",
            "a\x1eb",
            "a\x1fb",
            "a\x7fb",
            "a\x85b",
            "a\xa0b",
            "a\u202fb",
            "a\u200bb",
            "\ufeffasset",
            "a\u3000b",
            "a\u00adb",
            "café",
            "asset-字",
            "٢٠٢٦",
            "２０２６",
        )
        for token in refused:
            with self.subTest(refused=token):
                self.assertFalse(is_name_shaped(token))

    def test_redacted_packet_schema_defaults_and_immutability(self):
        expected_fields = {
            "card_id",
            "locations",
            "priority",
            "received_at",
            "report_count",
            "graph_release",
            "elevated",
            "unresolved_count",
            "absent_fields",
        }
        self.assertEqual(set(RedactedPacketView.__dataclass_fields__), expected_fields)
        for forbidden in ("reporter", "reporter_ref", "content", "content_text", "narrative", "phone", "email"):
            self.assertNotIn(forbidden, RedactedPacketView.__dataclass_fields__)

        pkt = RedactedPacketView(
            card_id="c-1",
            locations=("asset-opener-aspen-w",),
            priority="normal",
            received_at=None,
            report_count=None,
            graph_release=None,
            elevated=True,
        )
        self.assertEqual(pkt.unresolved_count, 0)
        self.assertEqual(pkt.absent_fields, UNCOMPOSABLE_V1)
        with self.assertRaises(dataclasses.FrozenInstanceError):
            pkt.card_id = "mutated"  # type: ignore[misc]

    def test_redacted_packet_refuses_prose_and_pii_in_every_field(self):
        prose_phone = "call 555-0142 — Rowan said the west door broke"
        prose_email = "mallory.witness@example.edu reported this"
        for field_name, bad in (
            ("card_id", ""),
            ("card_id", "x" * 65),
            ("card_id", prose_phone),
            ("card_id", "card-1\n"),
            ("locations", (prose_phone,)),
            ("locations", ("asset-ok", prose_email)),
            ("locations", ("asset\xa0nbsp",)),
            ("priority", prose_phone),
            ("priority", "normal\n"),
            ("graph_release", prose_email),
            ("graph_release", "release\x1cv1"),
            ("absent_fields", ("issue_description", prose_phone)),
            ("received_at", prose_phone),
        ):
            with self.subTest(field=field_name, bad=bad):
                with self.assertRaises(ValueError) as ctx:
                    RedactedPacketView(**_valid_packet_kwargs(**{field_name: bad}))
                self.assertIn(field_name, str(ctx.exception))

    def test_every_string_walks_mappings_iterables_nested_structures_and_ignores_bytes(self):
        prose = "call 555-0164 Rowan in facilities"
        self.assertEqual(list(_every_string("plain")), ["plain"])
        self.assertEqual(list(_every_string(b"raw-bytes")), [])
        self.assertEqual(list(_every_string(42)), [])
        self.assertEqual(list(_every_string(None)), [])
        self.assertEqual(
            list(_every_string({"k1": ["v1", ("v2", {"k2": _CustomIterable(["v3", b"skip", 7])})]})),
            ["k1", "v1", "v2", "k2", "v3"],
        )

        containers = (
            ["asset-ok", prose],
            {prose},
            frozenset([prose]),
            deque([prose]),
            {"west": prose},
            {prose: "west"},
            _CustomIterable([prose]),
            [{"nested": ({"deep": _CustomIterable([prose])},)}],
        )
        for container in containers:
            with self.subTest(container_type=type(container).__name__):
                with self.assertRaises(ValueError):
                    RedactedPacketView(**_valid_packet_kwargs(locations=container))

    def test_shield_belt_derives_fields_dynamically_from_dataclass(self):
        """A future subclass field must be guarded without editing `__post_init__`."""

        @dataclass(frozen=True)
        class _ExtendedPacket(RedactedPacketView):
            extra_tag: str = "safe-tag"

        ok = _ExtendedPacket(**_valid_packet_kwargs(extra_tag="safe-tag"))
        self.assertEqual(ok.extra_tag, "safe-tag")
        with self.assertRaises(ValueError) as ctx:
            _ExtendedPacket(**_valid_packet_kwargs(extra_tag="Rowan said call 555-0164"))
        self.assertIn("extra_tag", str(ctx.exception))


class ContractVocabulariesHashAndStubTest(unittest.TestCase):
    """Witnesses for CMMS vocabularies, conflict matrix, idempotency key, hashing, and stub."""

    def test_contract_constants_and_conflict_matrix_are_closed_and_exact(self):
        self.assertEqual(CONTRACT_VERSION, "contract/v1")
        self.assertEqual(
            UNCOMPOSABLE_V1,
            ("issue_description", "recommended_first_action", "missing_information", "affected_people"),
        )
        self.assertEqual(FOREIGN_STATUS, ("in_progress", "closed", "canceled", "merged", "reassigned"))
        self.assertEqual(len(set(FOREIGN_STATUS)), len(FOREIGN_STATUS))
        self.assertEqual(DIVERGENT_STATUS, ("canceled", "merged", "reassigned"))
        self.assertTrue(set(DIVERGENT_STATUS) < set(FOREIGN_STATUS))
        self.assertEqual(POLLABLE_STATES, ("linked", "status_synced"))
        self.assertEqual(POLL_OUTCOMES, ("status_synced", "closed", "conflict_detected", "unchanged"))
        self.assertEqual(CLOSE_CAUSES, ("done", "released", "cancelled"))
        self.assertEqual(
            CONFLICT_MATRIX,
            {
                "status": "theirs",
                "assignee": "theirs",
                "close": "theirs",
                "cancel": "theirs",
                "impact": "card",
                "notification": "card",
                "verification": "card",
            },
        )
        self.assertTrue(hasattr(WorkOrderPort, "create"))
        self.assertTrue(hasattr(WorkOrderPort, "poll"))

    def test_contract_dataclasses_defaults_and_immutability(self):
        pkt = RedactedPacketView(**_valid_packet_kwargs())
        req = CreateRequest(idempotency_key="k1", packet=pkt)
        self.assertEqual(req.contract_version, CONTRACT_VERSION)
        created = Created(their_ref="WO-1")
        self.assertEqual(created.their_ref, "WO-1")
        refused = Refused(cause="in_flight")
        self.assertIsNone(refused.packet_sha256)
        self.assertIsNone(refused.idempotency_key)
        poll = PollResult(their_ref="WO-1", status="in_progress")
        self.assertIsNone(poll.assignee)
        for obj, attr in ((req, "idempotency_key"), (created, "their_ref"), (refused, "cause"), (poll, "status")):
            with self.assertRaises(dataclasses.FrozenInstanceError):
                setattr(obj, attr, "mutated")

    def test_idempotency_key_format_generation_and_content_independence(self):
        k0 = idempotency_key(TENANT_ID, CARD_ID)
        self.assertEqual(k0, f"{TENANT_ID}:{CARD_ID}:{CONTRACT_VERSION}:g0")
        self.assertEqual(k0, idempotency_key(TENANT_ID, CARD_ID, generation=0))
        k1 = idempotency_key(TENANT_ID, CARD_ID, generation=1)
        self.assertEqual(k1, f"{TENANT_ID}:{CARD_ID}:{CONTRACT_VERSION}:g1")
        self.assertNotEqual(k0, k1)
        self.assertNotEqual(k0, idempotency_key("other-tenant", CARD_ID))
        self.assertNotEqual(k0, idempotency_key(TENANT_ID, "other-card"))

        p1 = RedactedPacketView(**_valid_packet_kwargs(locations=("asset-a",)))
        p2 = RedactedPacketView(**_valid_packet_kwargs(locations=("asset-a", "asset-b")))
        self.assertNotEqual(packet_sha256(p1), packet_sha256(p2))
        self.assertNotIn(packet_sha256(p1), k0)

    def test_packet_sha256_is_canonical_and_sensitive_to_every_field(self):
        base = RedactedPacketView(**_valid_packet_kwargs())
        expected = hashlib.sha256(json.dumps(asdict(base), sort_keys=True).encode()).hexdigest()
        digest = packet_sha256(base)
        self.assertEqual(digest, expected)
        self.assertEqual(len(digest), 64)
        self.assertEqual(digest, packet_sha256(RedactedPacketView(**_valid_packet_kwargs())))

        variations = (
            dict(card_id="card-aspen-02"),
            dict(locations=("asset-opener-aspen-e",)),
            dict(priority="tripwire_lexicon"),
            dict(received_at="2026-05-01T12:00:01Z"),
            dict(report_count=3),
            dict(graph_release="meridian-ridge-graph/v1"),
            dict(elevated=True),
            dict(unresolved_count=1),
            dict(absent_fields=("issue_description",)),
        )
        for delta in variations:
            with self.subTest(delta=delta):
                other = RedactedPacketView(**_valid_packet_kwargs(**delta))
                self.assertNotEqual(packet_sha256(other), digest)

    def test_refuse_a_foreign_contract_checks_exact_version(self):
        pkt = RedactedPacketView(**_valid_packet_kwargs())
        _refuse_a_foreign_contract(CreateRequest(idempotency_key="k", packet=pkt, contract_version=CONTRACT_VERSION))
        for bad_version in ("contract/v2", "contract/v0", "", "CONTRACT/V1", "contract/v1 "):
            with self.subTest(bad_version=bad_version):
                req = CreateRequest(idempotency_key="k", packet=pkt, contract_version=bad_version)
                with self.assertRaises(ValueError) as ctx:
                    _refuse_a_foreign_contract(req)
                self.assertIn(CONTRACT_VERSION, str(ctx.exception))
                self.assertIn(repr(bad_version), str(ctx.exception))

    def test_stubbed_vendor_never_returns_created_records_would_have_crossed_and_refuses_foreign_and_poll(self):
        pkt = RedactedPacketView(**_valid_packet_kwargs())
        req = CreateRequest(idempotency_key=idempotency_key(TENANT_ID, CARD_ID), packet=pkt)
        stub_a = StubbedVendor()
        stub_b = StubbedVendor()

        out = stub_a.create(req)
        self.assertIsInstance(out, Refused)
        self.assertNotIsInstance(out, Created)
        self.assertEqual(out.cause, "wire_stubbed")
        self.assertEqual(out.packet_sha256, packet_sha256(pkt))
        self.assertEqual(out.idempotency_key, req.idempotency_key)
        self.assertEqual(stub_a.would_have_crossed, [req])
        self.assertEqual(stub_b.would_have_crossed, [])

        # Foreign contract version raises BEFORE appending to would_have_crossed.
        foreign = CreateRequest(idempotency_key="k-foreign", packet=pkt, contract_version="contract/v99")
        with self.assertRaises(ValueError):
            stub_b.create(foreign)
        self.assertEqual(stub_b.would_have_crossed, [])

        # Poll is always loud refusal.
        with self.assertRaises(ValueError) as ctx:
            stub_a.poll("CMMS-42")
        self.assertIn("nothing to poll", str(ctx.exception))


class StoreZeroDbContractBoundaryTest(unittest.TestCase):
    """Zero-DB witnesses for `packages/spine/workorder/store.py` boundaries and orchestration."""

    def test_own_store_contract_version_translation_and_refusals(self):
        self.assertEqual(
            OwnStore._AS_FOREIGN,
            {"linked": "in_progress", "status_synced": "in_progress", "closed": "closed"},
        )
        self.assertTrue(set(OwnStore._AS_FOREIGN.values()) <= set(FOREIGN_STATUS))

        pkt = RedactedPacketView(**_valid_packet_kwargs())
        # Foreign contract version refuses BEFORE touching DB.
        with self.assertRaises(ValueError):
            OwnStore(_UntouchedConn(), TENANT_ID).create(
                CreateRequest(idempotency_key="k", packet=pkt, contract_version="contract/v99")
            )

        # Missing drafted row raises ValueError (skipped lease).
        missing_conn = _FakeConn(lambda _sql, _p: None)
        with self.assertRaises(ValueError) as ctx:
            OwnStore(missing_conn, TENANT_ID).create(CreateRequest(idempotency_key="k-miss", packet=pkt))
        self.assertIn("k-miss", str(ctx.exception))

        # Existing drafted row returns Created(their_ref=wo_id).
        present_conn = _FakeConn(lambda _sql, _p: (WO_ID,))
        out = OwnStore(present_conn, TENANT_ID).create(CreateRequest(idempotency_key="k-ok", packet=pkt))
        self.assertEqual(out, Created(their_ref=WO_ID))

        # OwnStore.poll translates crossed states and refuses missing or pre-crossing states.
        for state, expected_foreign in (("linked", "in_progress"), ("status_synced", "in_progress"), ("closed", "closed")):
            with self.subTest(state=state):
                conn = _FakeConn(lambda _sql, _p, s=state: (s,))
                self.assertEqual(
                    OwnStore(conn, TENANT_ID).poll(WO_ID),
                    PollResult(their_ref=WO_ID, status=expected_foreign),
                )
        with self.assertRaises(ValueError):
            OwnStore(_FakeConn(lambda _sql, _p: None), TENANT_ID).poll(WO_ID)
        for pre_crossing in ("draft", "pushed", "push_failed"):
            with self.subTest(pre_crossing=pre_crossing):
                with self.assertRaises(ValueError):
                    OwnStore(_FakeConn(lambda _sql, _p, s=pre_crossing: (s,)), TENANT_ID).poll(WO_ID)

    def test_compose_packet_shield_plain_elevated_and_no_walk(self):
        walk = _FakeWalk(
            reached=["asset-opener-aspen-w"],
            unknown_entities=[
                "call 555-0164 Rowan said the west door broke",
                "rowan-hale-said-the-west-door-was-propped",
                "asset-fake-unratified",
            ],
            graph_release="meridian-ridge-graph/v0",
        )
        for rank, expected_priority in ((0, "tripwire_lexicon"), (1, "lep_low_confidence"), (2, "normal"), (None, None)):
            conn = _FakeConn(lambda _sql, _p, r=rank: (STAMP_OK, 3, r))
            with (
                mock.patch("packages.spine.workorder.store._card_is_elevated", return_value=False),
                mock.patch("packages.spine.workorder.store.walk_facts", return_value=walk),
            ):
                pkt = compose_packet(conn, tenant_id=TENANT_ID, card_id=CARD_ID)
            self.assertEqual(pkt.card_id, CARD_ID)
            self.assertEqual(pkt.locations, ("asset-opener-aspen-w",))
            self.assertEqual(pkt.priority, expected_priority)
            self.assertEqual(pkt.received_at, STAMP_OK)
            self.assertEqual(pkt.report_count, 3)
            self.assertEqual(pkt.graph_release, "meridian-ridge-graph/v0")
            self.assertFalse(pkt.elevated)
            self.assertEqual(pkt.unresolved_count, 3)
            self.assertEqual(pkt.absent_fields, UNCOMPOSABLE_V1)
            raw = json.dumps(asdict(pkt))
            self.assertNotIn("Rowan", raw)
            self.assertNotIn("rowan-hale", raw)
            self.assertNotIn("asset-fake-unratified", raw)

        # Elevated card: minimal form withholds clock, count, graph_release and clamps unresolved_count to 0-or-1.
        for unknown_list, expected_clamped in (([], 0), (["u1"], 1), (["u1", "u2", "u3", "u4"], 1)):
            w = _FakeWalk(reached=["asset-opener-aspen-w"], unknown_entities=unknown_list)
            conn = _FakeConn(lambda _sql, _p: (STAMP_OK, 7, 0))
            with (
                mock.patch("packages.spine.workorder.store._card_is_elevated", return_value=True),
                mock.patch("packages.spine.workorder.store.walk_facts", return_value=w),
            ):
                pkt = compose_packet(conn, tenant_id=TENANT_ID, card_id=CARD_ID)
            self.assertTrue(pkt.elevated)
            self.assertIsNone(pkt.received_at)
            self.assertIsNone(pkt.report_count)
            self.assertIsNone(pkt.graph_release)
            self.assertEqual(pkt.locations, ("asset-opener-aspen-w",))
            self.assertEqual(pkt.priority, "tripwire_lexicon")
            self.assertEqual(pkt.unresolved_count, expected_clamped)

        # No walk record -> empty locations, zero unresolved, None release.
        conn = _FakeConn(lambda _sql, _p: (STAMP_OK, 1, 2))
        with (
            mock.patch("packages.spine.workorder.store._card_is_elevated", return_value=False),
            mock.patch("packages.spine.workorder.store.walk_facts", return_value=None),
        ):
            pkt = compose_packet(conn, tenant_id=TENANT_ID, card_id=CARD_ID)
        self.assertEqual(pkt.locations, ())
        self.assertEqual(pkt.unresolved_count, 0)
        self.assertIsNone(pkt.graph_release)

    def test_draft_work_order_handles_created_stub_and_untrusted_port_their_ref(self):
        pkt = RedactedPacketView(**_valid_packet_kwargs())
        sha = packet_sha256(pkt)

        def make_draft_conn(generation=0):
            def handler(sql, _params):
                if "SELECT spine.current_tenant()" in sql:
                    return (TENANT_ID,)
                if "FROM spine.cards" in sql and "FOR SHARE" in sql:
                    return (1,)
                if "SELECT count(*)" in sql:
                    return (generation,)
                if "INSERT INTO spine.work_orders" in sql:
                    return (WO_ID,)
                if "UPDATE spine.work_orders" in sql:
                    return ("__rowcount__", 1)
                return None

            return _FakeConn(handler)

        # 1. Untrusted port returning prose/blank/overlong `their_ref` becomes typed Refused, never leaked.
        prose_ref = "Rowan Hale said call 555-0164"
        for bad_ref in (prose_ref, "", None, "x" * 65, "bad\nref"):
            with self.subTest(bad_ref=bad_ref):
                conn = make_draft_conn(generation=2)

                class _BadPort:
                    def create(self, _request):
                        return Created(their_ref=bad_ref)  # type: ignore[arg-type]

                with mock.patch("packages.spine.workorder.store.compose_packet", return_value=pkt):
                    wo, outcome = draft_work_order(conn, tenant_id=TENANT_ID, card_id=CARD_ID, port=_BadPort())
                self.assertEqual(wo, WO_ID)
                self.assertEqual(
                    outcome,
                    Refused(
                        cause="their_ref_not_a_name",
                        packet_sha256=sha,
                        idempotency_key=idempotency_key(TENANT_ID, CARD_ID, generation=2),
                    ),
                )
                literals = [lit for _, _, lit, _ in conn.state["seals"]]
                self.assertEqual(literals, ["workorder.drafted", "workorder.sync_degraded"])
                degraded = conn.state["seals"][1][3]
                self.assertEqual(degraded["cause"], "their_ref_not_a_name")
                self.assertTrue(degraded["manual_entry_available"])
                self.assertNotIn("Rowan", json.dumps(conn.state["seals"]))

        # 2. StubbedVendor returns Refused(wire_stubbed) and seals sync_degraded.
        stub_conn = make_draft_conn(generation=0)
        vendor = StubbedVendor()
        with mock.patch("packages.spine.workorder.store.compose_packet", return_value=pkt):
            wo, outcome = draft_work_order(stub_conn, tenant_id=TENANT_ID, card_id=CARD_ID, port=vendor)
        self.assertEqual(wo, WO_ID)
        self.assertEqual(outcome.cause, "wire_stubbed")
        self.assertEqual([lit for _, _, lit, _ in stub_conn.state["seals"]], ["workorder.drafted", "workorder.sync_degraded"])

        # 3. Lawful Created transitions draft -> pushed -> linked and seals all three.
        ok_conn = make_draft_conn(generation=1)

        class _GoodPort:
            def create(self, request):
                self.seen = request
                return Created(their_ref="CMMS-501")

        good_port = _GoodPort()
        with mock.patch("packages.spine.workorder.store.compose_packet", return_value=pkt):
            wo, outcome = draft_work_order(ok_conn, tenant_id=TENANT_ID, card_id=CARD_ID, port=good_port)
        self.assertEqual(wo, WO_ID)
        self.assertEqual(outcome, Created(their_ref="CMMS-501"))
        self.assertEqual(good_port.seen.idempotency_key, idempotency_key(TENANT_ID, CARD_ID, generation=1))
        self.assertEqual(
            [lit for _, _, lit, _ in ok_conn.state["seals"]],
            ["workorder.drafted", "workorder.pushed", "workorder.linked"],
        )
        self.assertEqual(ok_conn.state["seals"][2][3]["their_ref"], "CMMS-501")
        draft_updates = [params for sql, params in ok_conn.state["queries"] if "state = ANY(%s)" in sql]
        self.assertEqual(len(draft_updates), 1)
        self.assertEqual(draft_updates[0][3], ["draft"])

        # 3b. CAS loss between pushed and linked (`rowcount == 0`) refuses loudly without sealing linked.
        def pushed_cas_loss(sql, _params):
            if "SELECT spine.current_tenant()" in sql:
                return (TENANT_ID,)
            if "FROM spine.cards" in sql and "FOR SHARE" in sql:
                return (1,)
            if "SELECT count(*)" in sql:
                return (0,)
            if "INSERT INTO spine.work_orders" in sql:
                return (WO_ID,)
            if "SET state = 'linked'" in sql:
                return ("__rowcount__", 0)
            if "UPDATE spine.work_orders" in sql:
                return ("__rowcount__", 1)
            return None

        cas_draft_conn = _FakeConn(pushed_cas_loss)
        with mock.patch("packages.spine.workorder.store.compose_packet", return_value=pkt):
            with self.assertRaises(ValueError) as ctx:
                draft_work_order(cas_draft_conn, tenant_id=TENANT_ID, card_id=CARD_ID, port=_GoodPort())
        self.assertIn("left 'pushed'", str(ctx.exception))
        self.assertEqual([lit for _, _, lit, _ in cas_draft_conn.state["seals"]], ["workorder.drafted", "workorder.pushed"])

        # 4. UniqueViolation on draft INSERT (per-card lease held) -> typed Refused(in_flight)
        # without calling port.create or sealing workorder.drafted.
        def unique_violation_handler(sql, _params):
            if "SELECT spine.current_tenant()" in sql:
                return (TENANT_ID,)
            if "FROM spine.cards" in sql and "FOR SHARE" in sql:
                return (1,)
            if "SELECT count(*)" in sql:
                return (3,)
            if "INSERT INTO spine.work_orders" in sql:
                raise psycopg.errors.UniqueViolation("duplicate key violates lease")
            return None

        class _FailIfCalledPort:
            def create(self, _request):
                raise AssertionError("port.create must not be called when lease is held")

        uv_conn = _FakeConn(unique_violation_handler)
        with mock.patch("packages.spine.workorder.store.compose_packet", return_value=pkt):
            uv_outcome = draft_work_order(uv_conn, tenant_id=TENANT_ID, card_id=CARD_ID, port=_FailIfCalledPort())
        self.assertEqual(
            uv_outcome,
            Refused(cause="in_flight", idempotency_key=idempotency_key(TENANT_ID, CARD_ID, generation=3)),
        )
        self.assertEqual(uv_conn.state["seals"], [])

    def test_record_poll_pre_db_guards_never_echo_untrusted_text(self):
        secret_status = "Rowan Hale private status 555-0142"
        with self.assertRaises(ValueError) as ctx:
            record_poll(
                _UntouchedConn(),
                tenant_id=TENANT_ID,
                wo_id=WO_ID,
                result=PollResult(their_ref="CMMS-1", status=secret_status),
            )
        self.assertNotIn("Rowan", str(ctx.exception))
        self.assertNotIn(secret_status, str(ctx.exception))
        self.assertIn(str(len(secret_status)), str(ctx.exception))

        prose = "call 555-0164 Rowan said so"
        for bad_result in (
            PollResult(their_ref=prose, status="in_progress"),
            PollResult(their_ref="", status="in_progress"),
            PollResult(their_ref="a" * 65, status="in_progress"),
            PollResult(their_ref="CMMS-1", status="in_progress", assignee=prose),
            PollResult(their_ref="CMMS-1", status="canceled", assignee=prose),
            PollResult(their_ref="CMMS-1", status="in_progress", assignee="ops\xa0kim"),
        ):
            with self.subTest(bad_result=bad_result):
                with self.assertRaises(ValueError) as ctx:
                    record_poll(_UntouchedConn(), tenant_id=TENANT_ID, wo_id=WO_ID, result=bad_result)
                self.assertNotIn("Rowan", str(ctx.exception))

    def test_record_poll_state_guards_divergence_cadence_and_resolve_walk(self):
        resolve_start = ("resolve_start", {"expect_base": "active", "expect_resolve": "acknowledged"})
        resolve_work_done = ("resolve_work_done", {"expect_base": "active", "expect_resolve": "in_progress"})

        # Missing row, single-fault uncrossed row, and non-pollable states refuse cleanly.
        with self.assertRaises(ValueError) as ctx:
            record_poll(
                _FakeConn(lambda _sql, _p: None),
                tenant_id=TENANT_ID,
                wo_id=WO_ID,
                result=PollResult(their_ref="CMMS-1", status="in_progress"),
            )
        self.assertIn("no work order", str(ctx.exception))
        with self.assertRaises(ValueError) as ctx:
            record_poll(
                _FakeConn(lambda _sql, _p: (CARD_ID, "linked", None)),
                tenant_id=TENANT_ID,
                wo_id=WO_ID,
                result=PollResult(their_ref="CMMS-1", status="in_progress"),
            )
        self.assertIn("has not crossed", str(ctx.exception))
        for non_pollable in ("closed", "draft", "pushed", "push_failed"):
            with self.subTest(non_pollable=non_pollable):
                with self.assertRaises(ValueError) as ctx:
                    record_poll(
                        _FakeConn(lambda _sql, _p, s=non_pollable: (CARD_ID, s, "CMMS-1")),
                        tenant_id=TENANT_ID,
                        wo_id=WO_ID,
                        result=PollResult(their_ref="CMMS-1", status="in_progress"),
                    )
                self.assertIn("not a state a poll may depart from", str(ctx.exception))

        # Divergent cases: id mismatch + canceled/merged/reassigned -> conflict_detected, no UPDATE.
        for result, expected_reason in (
            (PollResult(their_ref="OTHER-9", status="in_progress"), "different work-order id"),
            (PollResult(their_ref="CMMS-1", status="canceled"), "canceled"),
            (PollResult(their_ref="CMMS-1", status="merged"), "merged"),
            (PollResult(their_ref="CMMS-1", status="reassigned"), "reassigned"),
        ):
            with self.subTest(result=result):
                conn = _FakeConn(lambda _sql, _p: (CARD_ID, "linked", "CMMS-1"))
                out = record_poll(conn, tenant_id=TENANT_ID, wo_id=WO_ID, result=result)
                self.assertEqual(out, "conflict_detected")
                self.assertEqual(len(conn.state["seals"]), 1)
                lit, payload = conn.state["seals"][0][2], conn.state["seals"][0][3]
                self.assertEqual(lit, "workorder.conflict_detected")
                self.assertIn(expected_reason, payload["reason"])
                self.assertEqual(payload["operator_task_surface"], "absent (AC-7)")
                self.assertFalse(any("UPDATE spine.work_orders" in q for q, _ in conn.state["queries"]))

        # Unchanged cadence -> returns "unchanged" and seals nothing.
        def unchanged_handler(sql, _params):
            if "FROM spine.work_orders" in sql:
                return (CARD_ID, "status_synced", "CMMS-1")
            if "FROM spine.event_staging" in sql:
                return ({"wo_id": WO_ID, "their_status": "in_progress", "their_assignee": "seat-a"},)
            return None

        unchanged_conn = _FakeConn(unchanged_handler)
        self.assertEqual(
            record_poll(
                unchanged_conn,
                tenant_id=TENANT_ID,
                wo_id=WO_ID,
                result=PollResult(their_ref="CMMS-1", status="in_progress", assignee="seat-a"),
            ),
            "unchanged",
        )
        self.assertEqual(unchanged_conn.state["seals"], [])

        # Single-field negative controls for `_already_recorded`: differing on ONE of
        # (wo_id, their_status, their_assignee) must NOT return "unchanged" and must seal.
        for label, prior_seal, poll_res, expected_out, expected_lit in (
            (
                "different_wo_id",
                {"wo_id": "other-wo-id", "their_status": "in_progress", "their_assignee": "seat-a"},
                PollResult(their_ref="CMMS-1", status="in_progress", assignee="seat-a"),
                "status_synced",
                "workorder.status_changed",
            ),
            (
                "different_status",
                {"wo_id": WO_ID, "their_status": "in_progress", "their_assignee": "seat-a"},
                PollResult(their_ref="CMMS-1", status="closed", assignee="seat-a"),
                "closed",
                "workorder.closed",
            ),
            (
                "different_assignee",
                {"wo_id": WO_ID, "their_status": "in_progress", "their_assignee": "seat-a"},
                PollResult(their_ref="CMMS-1", status="in_progress", assignee="seat-b"),
                "status_synced",
                "workorder.status_changed",
            ),
        ):
            with self.subTest(cadence_negative=label):
                def neg_handler(sql, _params, prior=prior_seal):
                    if "FROM spine.work_orders" in sql:
                        return (CARD_ID, "status_synced", "CMMS-1")
                    if "FROM spine.event_staging" in sql:
                        return (prior,)
                    if "FROM spine.cards" in sql:
                        return ("active", "owner_assigned")
                    if "UPDATE spine.work_orders" in sql:
                        return ("__rowcount__", 1)
                    return None

                neg_conn = _FakeConn(neg_handler)
                with mock.patch("packages.spine.workorder.store.commit_action"):
                    out = record_poll(neg_conn, tenant_id=TENANT_ID, wo_id=WO_ID, result=poll_res)
                self.assertEqual(out, expected_out)
                self.assertEqual([lit for _, _, lit, _ in neg_conn.state["seals"]], [expected_lit])

        # Sync in_progress advances resolve_start ONLY from ("active", "acknowledged")
        # and passes exact single-element CAS source set [state] to `_move`.
        for tracks, expect_calls in (
            (("active", "acknowledged"), [resolve_start]),
            (("active", "owner_assigned"), []),
            (("active", "in_progress"), []),
            (("triaged", "acknowledged"), []),
        ):
            with self.subTest(in_progress_tracks=tracks):
                def sync_handler(sql, _params, tr=tracks):
                    if "FROM spine.work_orders" in sql:
                        return (CARD_ID, "linked", "CMMS-1")
                    if "FROM spine.event_staging" in sql:
                        return None
                    if "FROM spine.cards" in sql:
                        return tr
                    if "UPDATE spine.work_orders" in sql:
                        return ("__rowcount__", 1)
                    return None

                conn = _FakeConn(sync_handler)
                with mock.patch("packages.spine.workorder.store.commit_action") as commit_mock:
                    out = record_poll(
                        conn,
                        tenant_id=TENANT_ID,
                        wo_id=WO_ID,
                        result=PollResult(their_ref="CMMS-1", status="in_progress", assignee="seat-b"),
                    )
                self.assertEqual(out, "status_synced")
                self.assertEqual([lit for _, _, lit, _ in conn.state["seals"]], ["workorder.status_changed"])
                updates = [params for sql, params in conn.state["queries"] if "UPDATE spine.work_orders" in sql]
                self.assertEqual(len(updates), 1)
                self.assertEqual(updates[0][3], ["linked"])
                self.assertEqual([(c.args[3], c.kwargs) for c in commit_mock.call_args_list], expect_calls)

        # Foreign close walks resolve track for acknowledged/in_progress only, never verified,
        # and passes exact single-element CAS source set [state] to `_move`.
        for tracks, expect_calls in (
            (("active", "acknowledged"), [resolve_start, resolve_work_done]),
            (("active", "in_progress"), [resolve_work_done]),
            (("active", "owner_assigned"), []),
            (("triaged", "in_progress"), []),
        ):
            with self.subTest(closed_tracks=tracks):
                def close_handler(sql, _params, tr=tracks):
                    if "FROM spine.work_orders" in sql:
                        return (CARD_ID, "status_synced", "CMMS-1")
                    if "FROM spine.event_staging" in sql:
                        return None
                    if "FROM spine.cards" in sql:
                        return tr
                    if "UPDATE spine.work_orders" in sql:
                        return ("__rowcount__", 1)
                    return None

                conn = _FakeConn(close_handler)
                with mock.patch("packages.spine.workorder.store.commit_action") as commit_mock:
                    out = record_poll(
                        conn,
                        tenant_id=TENANT_ID,
                        wo_id=WO_ID,
                        result=PollResult(their_ref="CMMS-1", status="closed"),
                    )
                self.assertEqual(out, "closed")
                self.assertEqual([lit for _, _, lit, _ in conn.state["seals"]], ["workorder.closed"])
                self.assertIn("reason", conn.state["seals"][0][3])
                updates = [params for sql, params in conn.state["queries"] if "UPDATE spine.work_orders" in sql]
                self.assertEqual(len(updates), 1)
                self.assertEqual(updates[0][3], ["status_synced"])
                self.assertEqual([(c.args[3], c.kwargs) for c in commit_mock.call_args_list], expect_calls)

        # `_move` CAS refusal (`rowcount == 0`) raises ValueError without sealing or walking.
        def cas_miss_handler(sql, _params):
            if "FROM spine.work_orders" in sql:
                return (CARD_ID, "linked", "CMMS-1")
            if "FROM spine.event_staging" in sql:
                return None
            if "FROM spine.cards" in sql:
                return ("active", "acknowledged")
            if "UPDATE spine.work_orders" in sql:
                return ("__rowcount__", 0)
            return None

        cas_conn = _FakeConn(cas_miss_handler)
        with mock.patch("packages.spine.workorder.store.commit_action") as commit_mock:
            with self.assertRaises(ValueError) as ctx:
                record_poll(
                    cas_conn,
                    tenant_id=TENANT_ID,
                    wo_id=WO_ID,
                    result=PollResult(their_ref="CMMS-1", status="in_progress"),
                )
        self.assertIn("was not in", str(ctx.exception))
        self.assertEqual(cas_conn.state["seals"], [])
        self.assertEqual(commit_mock.call_args_list, [])

    def test_close_work_order_cause_actor_and_resolve_walk_boundaries(self):
        # Untrusted cause is refused before touching DB and NOT echoed.
        secret_cause = "Rowan custom cause 555-0142"
        with self.assertRaises(ValueError) as ctx:
            close_work_order(_UntouchedConn(), tenant_id=TENANT_ID, wo_id=WO_ID, cause=secret_cause)
        self.assertNotIn("Rowan", str(ctx.exception))
        self.assertNotIn(secret_cause, str(ctx.exception))

        # Blank or invisible actor_ref is refused before touching DB.
        for blank_actor in ("", "   ", "\t\n", "\u200b"):
            with self.subTest(blank_actor=blank_actor):
                with self.assertRaises(ValueError):
                    close_work_order(
                        _UntouchedConn(),
                        tenant_id=TENANT_ID,
                        wo_id=WO_ID,
                        cause="done",
                        actor_ref=blank_actor,
                    )

        # Missing work order raises ValueError.
        with self.assertRaises(ValueError):
            close_work_order(_FakeConn(lambda _sql, _p: None), tenant_id=TENANT_ID, wo_id=WO_ID, cause="done")

        def make_close_conn(update_rowcount=1):
            def handler(sql, _params):
                if "FROM spine.work_orders" in sql:
                    return (CARD_ID,)
                if "FROM spine.cards" in sql:
                    return ("active", "acknowledged")
                if "FROM spine.reports" in sql:
                    return [("report-1", "default")]
                if "UPDATE spine.work_orders" in sql:
                    return ("__rowcount__", update_rowcount)
                return None

            return _FakeConn(handler)

        expected_walk = [
            ("resolve_start", {"expect_base": "active", "expect_resolve": "acknowledged"}),
            ("resolve_work_done", {"expect_base": "active", "expect_resolve": "in_progress"}),
        ]

        # Machine done close: seals human_asserted=False, checks CAS source set, walks resolve track.
        m_conn = make_close_conn()
        with mock.patch("packages.spine.workorder.store.commit_action") as commit_mock:
            close_work_order(m_conn, tenant_id=TENANT_ID, wo_id=WO_ID, cause="done", reason="fixed")
        seal = m_conn.state["seals"][0][3]
        self.assertIs(seal["human_asserted"], False)
        self.assertEqual(seal["_actor"], {"type": "system_job", "ref": "workorder.close"})
        m_updates = [params for sql, params in m_conn.state["queries"] if "UPDATE spine.work_orders" in sql]
        self.assertEqual(len(m_updates), 1)
        self.assertEqual(m_updates[0][3], ["linked", "status_synced"])
        self.assertEqual([(c.args[3], c.kwargs) for c in commit_mock.call_args_list], expected_walk)

        # Human done close: seals human actor, omits human_asserted, checks CAS source set, walks resolve track.
        h_conn = make_close_conn()
        with mock.patch("packages.spine.workorder.store.commit_action") as commit_mock:
            close_work_order(h_conn, tenant_id=TENANT_ID, wo_id=WO_ID, cause="done", actor_ref="ops.kim")
        seal = h_conn.state["seals"][0][3]
        self.assertNotIn("human_asserted", seal)
        self.assertEqual(seal["_actor"], {"type": "human", "ref": "ops.kim"})
        h_updates = [params for sql, params in h_conn.state["queries"] if "UPDATE spine.work_orders" in sql]
        self.assertEqual(len(h_updates), 1)
        self.assertEqual(h_updates[0][3], ["linked", "status_synced"])
        self.assertEqual([(c.args[3], c.kwargs) for c in commit_mock.call_args_list], expected_walk)

        # `_move` CAS refusal (`rowcount == 0`) on close_work_order raises ValueError without sealing or walking.
        cas_fail_conn = make_close_conn(update_rowcount=0)
        with mock.patch("packages.spine.workorder.store.commit_action") as commit_mock:
            with self.assertRaises(ValueError) as ctx:
                close_work_order(cas_fail_conn, tenant_id=TENANT_ID, wo_id=WO_ID, cause="done", actor_ref="ops.kim")
        self.assertIn("was not in", str(ctx.exception))
        self.assertEqual(cas_fail_conn.state["seals"], [])
        self.assertEqual(commit_mock.call_args_list, [])

        # released / cancelled NEVER walk resolve track.
        for non_done in ("released", "cancelled"):
            with self.subTest(cause=non_done):
                c_conn = make_close_conn()
                with mock.patch("packages.spine.workorder.store.commit_action") as commit_mock:
                    close_work_order(c_conn, tenant_id=TENANT_ID, wo_id=WO_ID, cause=non_done, actor_ref="ops.kim")
                self.assertEqual(commit_mock.call_args_list, [])
                self.assertEqual(c_conn.state["seals"][0][3]["cause"], non_done)

    def test_record_manual_entry_abandon_draft_and_manual_entry_packet_boundaries(self):
        # record_manual_entry: refuses missing wo, bad their_ref, bad actor_ref, non-push_failed row.
        with self.assertRaises(ValueError):
            record_manual_entry(
                _FakeConn(lambda _sql, _p: None),
                tenant_id=TENANT_ID,
                wo_id=WO_ID,
                their_ref="CMMS-1",
                actor_ref="ops.kim",
            )
        prose = "call 555-0164 Rowan"
        for bad_ref, bad_actor in ((prose, "ops.kim"), ("", "ops.kim"), ("CMMS-1", prose), ("CMMS-1", "")):
            with self.subTest(bad_ref=bad_ref, bad_actor=bad_actor):
                with self.assertRaises(ValueError):
                    record_manual_entry(
                        _FakeConn(lambda _sql, _p: (CARD_ID,)),
                        tenant_id=TENANT_ID,
                        wo_id=WO_ID,
                        their_ref=bad_ref,
                        actor_ref=bad_actor,
                    )

        # Non-push_failed row (rowcount == 0) refuses.
        def non_failed(sql, _params):
            if "SELECT card_id" in sql:
                return (CARD_ID,)
            if "UPDATE spine.work_orders" in sql:
                return ("__rowcount__", 0)
            return None

        with self.assertRaises(ValueError):
            record_manual_entry(
                _FakeConn(non_failed),
                tenant_id=TENANT_ID,
                wo_id=WO_ID,
                their_ref="CMMS-1",
                actor_ref="ops.kim",
            )

        # Lawful manual entry seals workorder.linked with human actor and manual_entry=True.
        def ok_manual(sql, _params):
            if "SELECT card_id" in sql:
                return (CARD_ID,)
            if "UPDATE spine.work_orders" in sql:
                return ("__rowcount__", 1)
            return None

        m_conn = _FakeConn(ok_manual)
        record_manual_entry(m_conn, tenant_id=TENANT_ID, wo_id=WO_ID, their_ref="CMMS-77", actor_ref="ops.kim")
        self.assertEqual(m_conn.state["seals"][0][2], "workorder.linked")
        self.assertEqual(
            m_conn.state["seals"][0][3],
            {
                "wo_id": WO_ID,
                "their_ref": "CMMS-77",
                "manual_entry": True,
                "_actor": {"type": "human", "ref": "ops.kim"},
            },
        )

        # abandon_draft: refuses missing wo or crossed row; seals abandoned=True on pre-crossing row.
        with self.assertRaises(ValueError):
            abandon_draft(_FakeConn(lambda _sql, _p: None), tenant_id=TENANT_ID, wo_id=WO_ID, reason="dup")
        with self.assertRaises(ValueError):
            abandon_draft(_FakeConn(non_failed), tenant_id=TENANT_ID, wo_id=WO_ID, reason="dup")

        a_conn = _FakeConn(ok_manual)
        abandon_draft(a_conn, tenant_id=TENANT_ID, wo_id=WO_ID, reason="orphaned before port answered")
        self.assertEqual(a_conn.state["seals"][0][2], "workorder.closed")
        self.assertIs(a_conn.state["seals"][0][3]["abandoned"], True)
        self.assertEqual(a_conn.state["seals"][0][3]["reason"], "orphaned before port answered")

        # manual_entry_packet: refuses missing row and every state other than push_failed.
        with self.assertRaises(ValueError):
            manual_entry_packet(_FakeConn(lambda _sql, _p: None), tenant_id=TENANT_ID, wo_id=WO_ID)
        for bad_state in ("draft", "pushed", "linked", "status_synced", "closed"):
            with self.subTest(bad_state=bad_state):
                with self.assertRaises(ValueError):
                    manual_entry_packet(
                        _FakeConn(lambda _sql, _p, s=bad_state: (CARD_ID, s, "k1")),
                        tenant_id=TENANT_ID,
                        wo_id=WO_ID,
                    )

        pkt = RedactedPacketView(**_valid_packet_kwargs())
        p_conn = _FakeConn(lambda _sql, _p: (CARD_ID, "push_failed", "k-manual"))
        with mock.patch("packages.spine.workorder.store.compose_packet", return_value=pkt):
            rendered = manual_entry_packet(p_conn, tenant_id=TENANT_ID, wo_id=WO_ID)
        self.assertEqual(
            rendered,
            {"work_order": WO_ID, "correlation_key": "k-manual", "packet": asdict(pkt)},
        )


if __name__ == "__main__":
    unittest.main()
