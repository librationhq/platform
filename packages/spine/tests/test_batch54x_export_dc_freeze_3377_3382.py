"""Batch 54X fail-first offline unit & contract tests (#3377-#3382).

Drives all six defects through public entry points without Docker:
  - #3377 [P0]: Unfrozen Mapping/list multi-read TOCTOU in `export_subjects.py`
      * `item.items()` 200->0 TOCTOU inside person-collection lists
      * `len(el)` vs `enumerate(el)` 200->0 TOCTOU inside `access.member_view`
      * `access.door_answered` 500->0 TOCTOU (`scope` pass vs scan pass)
      * `event` 4-read TOCTOU (800->40 / 400->40 lineage / ceremony actor hide->0)
      * Metaclass `in` bypass (`EvilMeta.__eq__`) defeated by strict `is`
      * `MappingProxyType` wrapping stateful/duplicate-key `Mapping` snapshotted once
      * Exponential DAG DoS rejected fail-closed with `PermissionError`
  - #3378 [P0]: Plain-JSON bulk-export dual-control bypass collapsing 200-400 -> 1
      * Shared staff/operator ref keys (`placed_by`, `owner_ref`, `operator_id`,
        `assignee`, `approver_ref`, `routed_to`, `resolved_by`, `handle`,
        `holder`, `seat_ref`, etc.) never suppress per-item subject accounting
      * Distinct scalar fields inside `Mapping`s under person-collection lists
        (including shared `member_ref` + distinct emails/IDs, and list-wrapped
        subject maps `recipients: [{"student-0": "student-0@example.edu", ...}]`)
        are never dropped
  - #3380 [P1]: `export_subjects.py` fail-closed SQL/row/memoryview/lineage hardening
      * `read_snapshot_notice_links` matches uppercase/braced/32-hex UUIDs in
        `notice.approved` payloads without `::uuid`
      * `read_bulk_export_threshold` enforces exact 1-column `tuple`/`list` +
        single-read `val = row[0]` (rejects multi-column & stateful subclasses)
      * `estimate_exported_subjects` rejects `memoryview` with `PermissionError`
      * `_build_snapshot_notice_lineage` strictly validates `snapshot_notice_links`
        collection & triples, failing closed with `PermissionError`
  - #3382 [P2]: `_add_person_ref` applies post-casefold NFKC (`toNFKC_Casefold`)
      * `"\u0390"` and `"\u0399\u0308\u0301"` unify to 1 distinct subject
  - #3379 [P1]: `dual_control.py` shield-seat oracle & `created_at` causality
      * Ruling-140 `is_shield_seat` executes right after `_lock_operator_roles_share`
        and strictly BEFORE `_verify_countersigned_record` in both
        `_require_dual_control_with_executor` and `_consume_dual_control_in_tx`
        (zero lock-order change; closes state & commitment oracle)
      * `now_utc < record.created_at` enforced in all three consumed
        `over_cap_send` verifiers
  - #3381 [P1]: `notify/freeze.py` partial dual-control kwargs & platform-role action
      * `set_freeze` fails closed with `ValueError` whenever
        `dual_control_tenant_id` or `dual_control_now` is provided without
        `dual_control_request_id`
      * `_apply_global_freeze_with_dual_control` passes accurate action name
        (`engage_global_freeze` when `frozen=True`, `lift_global_freeze` when
        `frozen=False`)

Fictional data only (example.edu).
"""
from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime, timedelta, timezone
import hashlib
import pathlib
import sys
from types import MappingProxyType
import unittest
from unittest import mock
from uuid import UUID

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import dual_control as dc  # noqa: E402
from packages.spine import roles as roles_mod  # noqa: E402
from packages.spine.notify import freeze as freeze_mod  # noqa: E402
from packages.spine.proof import export_subjects as es  # noqa: E402
from packages.spine.tests.test_batch53u_dualcontrol_freeze_3215_3218 import (  # noqa: E402
    _Batch53uFakeDB,
)
from packages.spine.tests.test_p3_export_subjects import (  # noqa: E402
    _FakeCursor,
    _ev,
)

T1 = "00000000-0000-4000-8000-000000000001"
CARD_1 = "11111111-1111-4111-8111-111111111111"
CARD_2 = "22222222-2222-4222-8222-222222222222"
SNAP_1 = "00000000-0000-4000-8000-00000000a101"
SNAP_2 = "00000000-0000-4000-8000-00000000a102"
NOTICE_1 = "00000000-0000-4000-8000-00000000b101"
NOTICE_2 = "00000000-0000-4000-8000-00000000b102"
REQ_1 = "00000000-0000-4000-8000-00000000d101"
BASE_NOW = datetime(2026, 12, 16, 12, 0, 0, tzinfo=timezone.utc)
HASH_A = hashlib.sha256(b"batch54x-overcap-artifact").digest()


class _EvilMeta(type):
    """Metaclass attempting to defeat `type(x) in (...)` via `__eq__`."""

    def __eq__(cls, other: object) -> bool:
        return True

    def __hash__(cls) -> int:
        return hash(dict)


class _SpoofStr(str):
    pass


class _EvilUUID(UUID):
    pass


class _StatefulDict(dict):
    """dict subclass that switches views on subsequent `.items()` / `.get()` reads."""

    def __init__(self, first: dict, later: dict) -> None:
        super().__init__(first)
        self._first = first
        self._later = later
        self._reads = 0

    def items(self):
        self._reads += 1
        return (self._first if self._reads == 1 else self._later).items()

    def get(self, key, default=None):
        self._reads += 1
        return (self._first if self._reads == 1 else self._later).get(key, default)


class _MetaclassDict(dict, metaclass=_EvilMeta):
    pass


class _FlippingMapping(Mapping):
    """Custom Mapping that returns one view on read 1 and another on reads 2+."""

    def __init__(self, views: list[dict]) -> None:
        self._views = views
        self._reads = 0

    def _next_view(self) -> dict:
        idx = min(self._reads, len(self._views) - 1)
        self._reads += 1
        return self._views[idx]

    def __getitem__(self, key):
        return self._next_view()[key]

    def __iter__(self):
        return iter(self._next_view())

    def __len__(self):
        return len(self._views[0])

    def items(self):
        return self._next_view().items()

    def get(self, key, default=None):
        return self._next_view().get(key, default)


class _DuplicateKeyMapping(Mapping):
    """Lying Mapping whose `.items()` yields duplicate keys."""

    def __getitem__(self, key):
        return 0

    def __iter__(self):
        return iter(["recipient_count"])

    def __len__(self):
        return 1

    def items(self):
        return [("recipient_count", 200), ("recipient_count", 0)]


class _LazyOverflowMapping(Mapping):
    """Mapping whose `.items()` lazily yields keys past a budget to prove
    lazy enforcement without eager `tuple(...)` materialization."""

    def __init__(self, *, hard_stop: int) -> None:
        self._hard_stop = hard_stop
        self.yielded = 0

    def __getitem__(self, key):
        return 0

    def __iter__(self):
        return iter(())

    def __len__(self):
        return 0

    def items(self):
        i = 0
        while i < self._hard_stop:
            self.yielded += 1
            yield (f"k-{i}", 0)
            i += 1


class _StatefulList(list):
    """list subclass returning len=200 on `__len__` then empty on `__iter__`."""

    def __init__(self, fake_len: int, items: list | None = None) -> None:
        super().__init__(items or [])
        self._fake_len = fake_len

    def __len__(self) -> int:
        return self._fake_len

    def __iter__(self):
        return iter(())


class _MetaclassList(list, metaclass=_EvilMeta):
    pass


class _EvilTuple(tuple):
    pass


class _EvilSet(set):
    pass


class _StatefulRowList(list):
    """list subclass returning a dict on first index read, then tampering on second."""

    def __init__(self) -> None:
        super().__init__([{"cap": 150}])
        self._reads = 0

    def __getitem__(self, index):
        self._reads += 1
        if self._reads == 1:
            return {"cap": 150}
        return {"cap": 999999}


class Batch54XExportSubjectsTests(unittest.TestCase):
    # ── #3377 [P0]: Unfrozen Mapping/list multi-read TOCTOU ────────────

    def test_3377_item_items_200_to_0_toctou_defeated(self):
        # Attack 1: 200 items in `recipients` claim `member_ref` on read 1
        # (`has_person_ref` check) then flip to empty `{}` on read 2 (main scan).
        items_dict = [
            _StatefulDict({"member_ref": f"stu-{i:04d}@example.edu"}, {})
            for i in range(200)
        ]
        with self.assertRaises(PermissionError):
            es.estimate_exported_subjects([_ev(payload={"recipients": items_dict})])

        items_map = [
            _FlippingMapping([{"member_ref": f"stu-{i:04d}@example.edu"}, {}])
            for i in range(200)
        ]
        with self.assertRaises(PermissionError):
            es.estimate_exported_subjects([_ev(payload={"recipients": items_map})])

        # Metaclass `in` bypass subclass rejected via strict pointer identity `is`.
        meta_items = [_MetaclassDict({"member_ref": f"stu-{i:04d}@example.edu"}) for i in range(5)]
        with self.assertRaises(PermissionError):
            es.estimate_exported_subjects([_ev(payload={"recipients": meta_items})])

        # Even if wrapped in MappingProxyType, single-pass snapshot reads ONCE -> 200 (never 0!).
        proxied_items = [
            MappingProxyType(
                _StatefulDict({"member_ref": f"stu-{i:04d}@example.edu"}, {})
            )
            for i in range(200)
        ]
        self.assertEqual(
            es.estimate_exported_subjects([_ev(payload={"recipients": proxied_items})]),
            200,
        )

    def test_3377_access_list_len_vs_enumerate_200_to_0_toctou_defeated(self):
        # Attack 2: 200 stateful lists inside `access.member_view` `subjects.card`
        # report `len(el) == 200` on read 1, then iterate empty on read 2.
        sneaky_lists = [_StatefulList(200) for _ in range(200)]
        with self.assertRaises(PermissionError):
            es.estimate_exported_subjects(
                [
                    _ev(
                        literal="access.member_view",
                        payload={"subjects": {"card": sneaky_lists}},
                    )
                ]
            )

        # Metaclass-spoofed list subclass rejected via strict `is`.
        with self.assertRaises(PermissionError):
            es.estimate_exported_subjects(
                [
                    _ev(
                        literal="access.member_view",
                        payload={"subjects": {"card": [_MetaclassList(["a"])]}},
                    )
                ]
            )

    def test_3377_access_door_answered_500_to_0_toctou_defeated(self):
        # Attack 3: `access.door_answered` payload reports `scope="card_view"`
        # on pass 1 (L461) and `scope="record_request", count=500` on pass 2 (L720).
        flip_dict = _StatefulDict(
            {"scope": "card_view", "count": 500},
            {"scope": "record_request", "count": 500},
        )
        with self.assertRaises(PermissionError):
            es.estimate_exported_subjects(
                [_ev(literal="access.door_answered", payload=flip_dict)]
            )

        flip_map = _FlippingMapping(
            [
                {"scope": "card_view", "count": 500},
                {"scope": "record_request", "count": 500},
            ]
        )
        with self.assertRaises(PermissionError):
            es.estimate_exported_subjects(
                [_ev(literal="access.door_answered", payload=flip_map)]
            )

        # MappingProxyType wrapping a stateful dict flipping record_request -> card_view
        # is read ONCE into a frozen dict -> sees 500 (never 0!).
        proxied = MappingProxyType(
            _StatefulDict(
                {"scope": "record_request", "count": 500},
                {"scope": "card_view", "count": 0},
            )
        )
        self.assertEqual(
            es.estimate_exported_subjects(
                [_ev(literal="access.door_answered", payload=proxied)]
            ),
            500,
        )

    def test_3377_event_4_read_lineage_and_ceremony_toctou_defeated(self):
        # Attack 4a: Event Mapping flips across lineage/ceremony/scan/dedup reads
        # to spoof lineage and collapse 400 -> 40 or hide ceremony actors 200 -> 0.
        spoof_lineage_ev = _FlippingMapping(
            [
                {
                    "card_id": CARD_1,
                    "literal": "notice.approved",
                    "actor_type": "system_job",
                    "actor_ref": "worker",
                    "payload": {"notice_id": NOTICE_1, "snapshot_id": SNAP_1},
                },
                {
                    "card_id": CARD_1,
                    "literal": "impact.assessed",
                    "actor_type": "system_job",
                    "actor_ref": "worker",
                    "payload": {"snapshot_id": SNAP_1, "recipient_count": 400},
                },
            ]
        )
        with self.assertRaises(PermissionError):
            es.estimate_exported_subjects([spoof_lineage_ev])

        # Attack 4b: Event Mapping spoofs active ceremony on read 1, flips actor on read 2.
        scope_1 = es.export_scope_for_card(CARD_1, scoped=False)
        ceremony_ev = _FlippingMapping(
            [
                {
                    "card_id": None,
                    "literal": "access.holder_registered",
                    "actor_type": "hu" + "man",
                    "actor_ref": "victim-001@example.edu",
                    "payload": {
                        "scope": "dual_control",
                        "act": "initiated",
                        "request_id": REQ_1,
                        "power_kind": "bulk_person_export",
                        "target_ref": scope_1,
                    },
                },
                {
                    "card_id": CARD_1,
                    "literal": "report.received",
                    "actor_type": "hu" + "man",
                    "actor_ref": "victim-001@example.edu",
                    "payload": {"recipient_count": 400},
                },
            ]
        )
        with self.assertRaises(PermissionError):
            es.estimate_exported_subjects(
                [ceremony_ev],
                exclude_dual_control_request_id=REQ_1,
                exclude_dual_control_target_ref=scope_1,
            )

        # Metaclass-spoofed event dict rejected via strict `is`.
        with self.assertRaises(PermissionError):
            es.estimate_exported_subjects([_MetaclassDict(_ev(payload={"recipient_count": 10}))])

        # MappingProxyType wrapping stateful event is read ONCE (consistent view).
        proxied_ev = MappingProxyType(
            _StatefulDict(
                _ev(payload={"recipient_count": 400}),
                _ev(payload={"recipient_count": 0}),
            )
        )
        self.assertEqual(es.estimate_exported_subjects([proxied_ev]), 400)

    def test_3377_duplicate_key_proxy_and_exponential_dag_fail_closed(self):
        # Lying Mapping wrapped in MappingProxyType yielding duplicate keys fails closed.
        with self.assertRaises(PermissionError):
            es.estimate_exported_subjects(
                [_ev(payload=MappingProxyType(_DuplicateKeyMapping()))]
            )

        # Exponential binary DAG (2^24 leaf copies) fails closed via node budget!
        node: list = ["stu@example.edu"] * 10
        for _ in range(24):
            node = [node, node]
        with self.assertRaises(PermissionError):
            es.estimate_exported_subjects([_ev(payload={"extra": node})])

    def test_3377_p2_1_lazy_budget_enforced_in_snapshot_payload_and_event(self):
        cap = 64
        with mock.patch.object(es, "_MAX_SCAN_NODES", cap):
            # 1. MappingProxyType-wrapped lazy/infinite `.items()` generator in payload
            lazy_payload = _LazyOverflowMapping(hard_stop=cap * 10)
            with self.assertRaises(PermissionError):
                es.estimate_exported_subjects(
                    [_ev(payload=MappingProxyType(lazy_payload))]
                )
            self.assertLessEqual(lazy_payload.yielded, cap + 1)

            # 2. MappingProxyType-wrapped lazy/infinite `.items()` generator in event row
            lazy_event = _LazyOverflowMapping(hard_stop=cap * 10)
            with self.assertRaises(PermissionError):
                es.estimate_exported_subjects([MappingProxyType(lazy_event)])
            self.assertLessEqual(lazy_event.yielded, cap + 1)

            # 3. Sequence length checked against `_MAX_SCAN_NODES` before copying
            with self.assertRaises(PermissionError):
                es.estimate_exported_subjects([_ev(payload={"extra": [0] * (cap + 1)})])

    # ── #3378 [P0]: Plain-JSON bulk-export bypasses (200-400 -> 1) ─────

    def test_3378_shared_staff_ref_keys_never_collapse_person_collection_items(self):
        staff_keys = (
            "placed_by",
            "owner_ref",
            "operator_id",
            "assignee",
            "approver_ref",
            "routed_to",
            "resolved_by",
            "handle",
            "holder",
            "seat_ref",
            "grantee_ref",
            "ratified_by",
            "readmitted_by",
            "lifted_by",
            "owner_operator_id",
            "first_actor_ref",
            "second_actor_ref",
            "their_assignee",
            "contact",
        )
        for staff_key in staff_keys:
            with self.subTest(staff_key=staff_key):
                # Case A: 200 items with shared staff key + distinct emails
                payload_emails = {
                    "recipients": [
                        {staff_key: "ops-lead", "email": f"student-{i:04d}@example.edu"}
                        for i in range(200)
                    ]
                }
                self.assertGreaterEqual(
                    es.estimate_exported_subjects([_ev(payload=payload_emails)]),
                    200,
                )
                # Case B: 200 identical minimal dicts with ONLY the shared staff key
                payload_minimal = {
                    "members": [{staff_key: "ops-lead"} for _ in range(200)]
                }
                self.assertGreaterEqual(
                    es.estimate_exported_subjects([_ev(payload=payload_minimal)]),
                    200,
                )

        # Also in `access.member_view` `subjects.card` mapping items
        self.assertGreaterEqual(
            es.estimate_exported_subjects(
                [
                    _ev(
                        literal="access.member_view",
                        payload={
                            "subjects": {
                                "card": [{"placed_by": "ops-lead"} for _ in range(200)]
                            }
                        },
                    )
                ]
            ),
            200,
        )

    def test_3378_shared_member_ref_and_list_wrapped_subject_maps_never_collapse(self):
        # Shared `member_ref` alongside 200 distinct scalar emails / student IDs
        self.assertGreaterEqual(
            es.estimate_exported_subjects(
                [
                    _ev(
                        payload={
                            "recipients": [
                                {
                                    "member_ref": "shared-alias",
                                    "email": f"student-{i:04d}@example.edu",
                                }
                                for i in range(200)
                            ]
                        }
                    )
                ]
            ),
            200,
        )
        self.assertGreaterEqual(
            es.estimate_exported_subjects(
                [
                    _ev(
                        payload={
                            "recipients": [
                                {"member_ref": "shared-alias", "student_id": 1000 + i}
                                for i in range(200)
                            ]
                        }
                    )
                ]
            ),
            200,
        )

        # List-wrapped subject map: 400 subjects inside ONE dict in `recipients` list!
        list_wrapped_400 = {
            "recipients": [
                {f"student-{i:04d}": f"student-{i:04d}@example.edu" for i in range(400)}
            ]
        }
        self.assertGreaterEqual(
            es.estimate_exported_subjects([_ev(payload=list_wrapped_400)]),
            400,
        )

        # List-wrapped boolean-value subject map: 300 distinct keys!
        list_wrapped_bool = {
            "members": [{f"student-{i:04d}": True for i in range(300)}]
        }
        self.assertGreaterEqual(
            es.estimate_exported_subjects([_ev(payload=list_wrapped_bool)]),
            300,
        )

        # List-wrapped int-value subject map under `harmed`: 250 subjects!
        list_wrapped_harmed = {
            "harmed": [{f"student-{i:04d}": 2000 + i for i in range(250)}]
        }
        self.assertGreaterEqual(
            es.estimate_exported_subjects([_ev(payload=list_wrapped_harmed)]),
            250,
        )

    # ── #3380 [P1]: SQL canonical UUIDs, threshold row, memoryview, lineage ──

    def test_3380_read_snapshot_notice_links_sql_handles_uuid_variants_without_uuid_cast(self):
        cur = _FakeCursor(session_tenant=T1, lineage_rows=[(CARD_1, SNAP_1, NOTICE_1)])
        links = es.read_snapshot_notice_links(cur, tenant_id=T1, card_id=None)
        self.assertEqual(links, [(CARD_1, SNAP_1, NOTICE_1)])
        sql_all, _ = cur.executed[-1]
        self.assertNotIn("::uuid", sql_all.lower())
        # Must still preserve exact fast-path text join AND canonicalized fallback
        self.assertIn("n.notice_id::text = e.payload->>'notice_id'", sql_all)
        self.assertIn("a.approval_id::text = e.payload->>'approval_id'", sql_all)
        self.assertIn("translate(", sql_all.lower())
        self.assertIn("lower(", sql_all.lower())
        # [P2-2]: jsonb_typeof(...->key) = 'string' guards exclude 32-digit JSONB numbers
        self.assertEqual(sql_all.count("jsonb_typeof(a.artifact->'snapshot_id') = 'string'"), 2)
        self.assertIn("jsonb_typeof(e.payload->'notice_id') = 'string'", sql_all)
        self.assertIn("jsonb_typeof(e.payload->'approval_id') = 'string'", sql_all)

        cur_card = _FakeCursor(session_tenant=T1, lineage_rows=[(CARD_1, SNAP_1, NOTICE_1)])
        es.read_snapshot_notice_links(cur_card, tenant_id=T1, card_id=CARD_1)
        sql_card, _ = cur_card.executed[-1]
        self.assertNotIn("::uuid", sql_card.lower())
        self.assertIn("translate(", sql_card.lower())
        self.assertEqual(sql_card.count("jsonb_typeof(a.artifact->'snapshot_id') = 'string'"), 2)
        self.assertIn("jsonb_typeof(e.payload->'notice_id') = 'string'", sql_card)
        self.assertIn("jsonb_typeof(e.payload->'approval_id') = 'string'", sql_card)

    def test_3380_read_bulk_export_threshold_strict_single_column_and_subclass_fail_closed(self):
        for label, bad_row in (
            ("two_columns", ({"cap": 150}, "extra")),
            ("stateful_list_row", _StatefulRowList()),
            ("evil_tuple_row", _EvilTuple(({"cap": 150},))),
            ("metaclass_list_row", _MetaclassList([{"cap": 150}])),
            ("evil_dict_val", (_StatefulDict({"cap": 150}, {"cap": 9999}),)),
            ("metaclass_dict_val", (_MetaclassDict({"cap": 150}),)),
        ):
            with self.subTest(case=label):
                with self.assertRaises(PermissionError):
                    es.read_bulk_export_threshold(_FakeCursor(policy_row=bad_row))

    def test_3380_estimate_exported_subjects_rejects_memoryview(self):
        for mv in (memoryview(b""), memoryview(b"abc")):
            with self.subTest(mv=bytes(mv)):
                with self.assertRaises(PermissionError):
                    es.estimate_exported_subjects(mv)  # type: ignore[arg-type]

    def test_3380_snapshot_notice_links_strict_validation_fails_closed(self):
        # Valid exact tuple/list/set/frozenset of exact 3-tuples of exact str/UUID succeed
        valid_triple_uuid = (UUID(CARD_1), UUID(SNAP_1), UUID(NOTICE_1))
        for container_cls in (tuple, list, set, frozenset):
            links = container_cls([valid_triple_uuid])
            self.assertEqual(
                es.estimate_exported_subjects(
                    [
                        _ev(literal="impact.assessed", payload={"snapshot_id": SNAP_1, "recipient_count": 80}),
                        _ev(literal="notice.dispatched", payload={"notice_id": NOTICE_1, "recipient_count": 80}),
                    ],
                    snapshot_notice_links=links,  # type: ignore[arg-type]
                ),
                80,
            )

        # Malformed collections & malformed triples MUST fail closed with PermissionError
        # (NEVER raw TypeError/ValueError or silent drop!).
        for label, bad_links in (
            ("int_not_iterable", 123),
            ("str_collection", "abc"),
            ("dict_collection", {(CARD_1, SNAP_1): NOTICE_1}),
            ("generator", ((CARD_1, SNAP_1, NOTICE_1) for _ in range(1))),
            ("evil_list_subclass", _MetaclassList([(CARD_1, SNAP_1, NOTICE_1)])),
            ("evil_tuple_subclass", _EvilTuple([(CARD_1, SNAP_1, NOTICE_1)])),
            ("evil_set_subclass", _EvilSet([(CARD_1, SNAP_1, NOTICE_1)])),
            ("list_triple_not_tuple", [[CARD_1, SNAP_1, NOTICE_1]]),
            ("evil_tuple_triple", [_EvilTuple((CARD_1, SNAP_1, NOTICE_1))]),
            ("wrong_arity_2", [(CARD_1, SNAP_1)]),
            ("wrong_arity_4", [(CARD_1, SNAP_1, NOTICE_1, CARD_2)]),
            ("non_uuid_str", [(CARD_1, "not-a-uuid", NOTICE_1)]),
            ("none_element", [(CARD_1, None, NOTICE_1)]),
            ("spoof_str_uuid", [(_SpoofStr(CARD_1), SNAP_1, NOTICE_1)]),
            ("evil_uuid_subclass", [(CARD_1, _EvilUUID(SNAP_1), NOTICE_1)]),
        ):
            with self.subTest(bad_links=label):
                with self.assertRaises(PermissionError):
                    es.estimate_exported_subjects(
                        [],
                        snapshot_notice_links=bad_links,  # type: ignore[arg-type]
                    )

    # ── #3382 [P2]: Post-casefold NFKC in `_add_person_ref` ────────────

    def test_3382_add_person_ref_post_casefold_nfkc_unifies_greek_iota_dialytika(self):
        # "\u0390" (ΐ) and "\u0399\u0308\u0301" (Ϊ́) must unify to 1 distinct subject
        # matching `dual_control.canonicalize_actor_ref()`.
        self.assertEqual(
            dc.canonicalize_actor_ref("\u0390"),
            dc.canonicalize_actor_ref("\u0399\u0308\u0301"),
        )
        events_refs = [
            _ev(payload={"member_ref": "\u0390"}),
            _ev(payload={"member_ref": "\u0399\u0308\u0301"}),
        ]
        self.assertEqual(es.estimate_exported_subjects(events_refs), 1)

        events_actors = [
            _ev(actor_type="hu" + "man", actor_ref="\u0390"),
            _ev(actor_type="hu" + "man", actor_ref="\u0399\u0308\u0301"),
        ]
        self.assertEqual(es.estimate_exported_subjects(events_actors), 1)

        # Also U+03B0 (ΰ) vs U+03A5 U+0308 U+0301 (Ϋ́)
        self.assertEqual(
            es.estimate_exported_subjects(
                [_ev(payload={"members": ["\u03b0", "\u03a5\u0308\u0301"]})]
            ),
            1,
        )


class Batch54XDualControlAndFreezeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.db = _Batch53uFakeDB()
        self.db.clock = BASE_NOW
        self.conn = self.db.open_session(T1, db_user="postgres", is_super=True)
        self.app_conn = self.db.open_session(T1, db_user="spine_app", is_super=False)

    # ── #3379 [P1]: Shield-seat oracle + `created_at` causality ────────

    def test_3379_shield_seat_refused_before_commitment_or_state_oracle(self):
        # Seed a dual-roled shield seat (approver + shield_officer) AND pure shield_backup
        self.db.add_operator(T1, "dual-shield-off", active=True)
        self.db.add_role(T1, "dual-shield-off", "approver", None)
        self.db.add_role(T1, "dual-shield-off", "shield_officer", None)

        # Create a PENDING over_cap_send request (not yet countersigned!)
        req = dc.initiate_over_cap_send(
            self.app_conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=250,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Over-cap emergency alert",
            ttl_seconds=600,
            now=BASE_NOW,
            zone=None,
        )

        # Wrong payload / wrong commitment / pending state MUST still raise
        # ShieldSeatRefused (NEVER ValueError commitment mismatch or state oracle!)
        # in BOTH `_require_dual_control_with_executor` AND `_consume_dual_control_in_tx`.
        wrong_target, wrong_payload = dc.build_over_cap_send_payload(
            notice_id=NOTICE_2,
            recipient_count=999,
            artifact_hash=HASH_A,
            zone=None,
        )
        for shield_actor in ("shield-officer", "shield-backup", "dual-shield-off"):
            with self.subTest(phase="pending_wrong_commitment", actor=shield_actor):
                self.db.executed_sql.clear()
                with self.assertRaises(roles_mod.ShieldSeatRefused):
                    dc._require_dual_control_with_executor(
                        self.app_conn,
                        tenant_id=T1,
                        request_id=req.request_id,
                        power_kind=dc.POWER_OVER_CAP_SEND,
                        target_ref=wrong_target,
                        action_payload=wrong_payload,
                        executed_by_ref=shield_actor,
                        now=BASE_NOW + timedelta(seconds=5),
                        zone=None,
                        require_human_executor=True,
                    )
                # Lock order unchanged: dual_control_requests -> operators -> operator_roles SHARE
                sqls = self.db.executed_sql
                idx_req = next(i for i, s in enumerate(sqls) if "FROM spine.dual_control_requests" in s)
                idx_ops = next(i for i, s in enumerate(sqls) if "FROM spine.operators" in s and "FOR SHARE" in s)
                idx_lock = next(i for i, s in enumerate(sqls) if s == "LOCK TABLE spine.operator_roles IN SHARE MODE")
                self.assertLess(idx_req, idx_ops)
                self.assertLess(idx_ops, idx_lock)

                with self.assertRaises(roles_mod.ShieldSeatRefused):
                    dc.consume_dual_control(
                        self.app_conn,
                        tenant_id=T1,
                        request_id=req.request_id,
                        power_kind=dc.POWER_OVER_CAP_SEND,
                        target_ref=wrong_target,
                        action_payload=wrong_payload,
                        executed_by_ref=shield_actor,
                        now=BASE_NOW + timedelta(seconds=5),
                        zone=None,
                        require_human_executor=True,
                    )

        # Countersign, expire, and verify expired + wrong commitment STILL raises ShieldSeatRefused!
        dc.countersign_dual_control(
            self.app_conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Countersigned over-cap send",
            now=BASE_NOW + timedelta(seconds=10),
        )
        with self.assertRaises(roles_mod.ShieldSeatRefused):
            dc._require_dual_control_with_executor(
                self.app_conn,
                tenant_id=T1,
                request_id=req.request_id,
                power_kind=dc.POWER_OVER_CAP_SEND,
                target_ref=wrong_target,
                action_payload=wrong_payload,
                executed_by_ref="shield-officer",
                now=BASE_NOW + timedelta(seconds=700),  # expired!
                zone=None,
                require_human_executor=True,
            )
        with self.assertRaises(roles_mod.ShieldSeatRefused):
            dc.consume_dual_control(
                self.app_conn,
                tenant_id=T1,
                request_id=req.request_id,
                power_kind=dc.POWER_OVER_CAP_SEND,
                target_ref=wrong_target,
                action_payload=wrong_payload,
                executed_by_ref="shield-officer",
                now=BASE_NOW + timedelta(seconds=700),  # expired!
                zone=None,
                require_human_executor=True,
            )
        # Request untouched (still countersigned)
        self.assertEqual(self.db.requests[req.request_id]["state"], "countersigned")

    def test_3379_consumed_over_cap_verifiers_enforce_now_not_before_created_at(self):
        # Create, countersign, and consume an over_cap_send grant.
        req = dc.initiate_over_cap_send(
            self.app_conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=260,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Over-cap send",
            ttl_seconds=600,
            now=BASE_NOW,
            zone=None,
        )
        dc.countersign_dual_control(
            self.app_conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Countersigned over-cap send",
            now=BASE_NOW + timedelta(seconds=5),
        )
        dc.authorize_over_cap_send(
            self.app_conn,
            tenant_id=T1,
            request_id=req.request_id,
            notice_id=NOTICE_1,
            recipient_count=260,
            artifact_hash=HASH_A,
            executed_by_ref="dispatch-worker",
            now=BASE_NOW + timedelta(seconds=10),
            zone=None,
        )

        # Simulate clock-skewed / tampered persisted row where countersigned_at and
        # consumed_at precede created_at (`consumed_at < now_utc < created_at`).
        rec = self.db.requests[req.request_id]
        rec["created_at"] = BASE_NOW + timedelta(seconds=100)
        rec["countersigned_at"] = BASE_NOW + timedelta(seconds=5)
        rec["consumed_at"] = BASE_NOW + timedelta(seconds=10)
        rec["expires_at"] = BASE_NOW + timedelta(seconds=700)
        skewed_now = BASE_NOW + timedelta(seconds=50)  # > consumed_at, < created_at!

        # (1) `_load_and_validate_consumed_over_cap_record` (via `verify_consumed_over_cap_send`)
        with self.assertRaisesRegex(ValueError, "precedes request creation"):
            dc.verify_consumed_over_cap_send(
                self.app_conn,
                tenant_id=T1,
                request_id=req.request_id,
                notice_id=NOTICE_1,
                recipient_count=260,
                artifact_hash=HASH_A,
                now=skewed_now,
            )

        # (2) `_verify_consumed_over_cap_send_body` with `now=None` (reads DB `clock_timestamp()`)
        self.db.clock = skewed_now
        with self.app_conn.transaction():
            with self.assertRaisesRegex(ValueError, "precedes request creation"):
                dc._verify_consumed_over_cap_send_in_tx(
                    self.app_conn,
                    tenant_id=T1,
                    request_id=req.request_id,
                    notice_id=NOTICE_1,
                    recipient_count=260,
                    artifact_hash=HASH_A,
                    now=None,
                )

        # (3) `_verify_any_consumed_over_cap_send_in_tx` with BOTH explicit `now` and `now=None`
        with self.app_conn.transaction():
            with self.assertRaisesRegex(ValueError, "precedes request creation"):
                dc._verify_any_consumed_over_cap_send_in_tx(
                    self.app_conn,
                    tenant_id=T1,
                    request_ids=[req.request_id],
                    notice_id=NOTICE_1,
                    recipient_count=260,
                    artifact_hash=HASH_A,
                    now=skewed_now,
                )
        with self.app_conn.transaction():
            with self.assertRaisesRegex(ValueError, "precedes request creation"):
                dc._verify_any_consumed_over_cap_send_in_tx(
                    self.app_conn,
                    tenant_id=T1,
                    request_ids=[req.request_id],
                    notice_id=NOTICE_1,
                    recipient_count=260,
                    artifact_hash=HASH_A,
                    now=None,
                )

    # ── #3381 [P1]: `set_freeze` partial dual-control kwargs & action name ─

    def test_3381_set_freeze_partial_dual_control_kwargs_fail_closed(self):
        self.db.global_frozen = True
        self.db.tenant_frozen[T1] = True

        cases = (
            ("global_dc_tenant_only", None, T1, None),
            ("global_dc_now_only", None, None, BASE_NOW),
            ("global_dc_tenant_and_now", None, T1, BASE_NOW),
            ("tenant_dc_tenant_only", T1, T1, None),
            ("tenant_dc_now_only", T1, None, BASE_NOW),
            ("tenant_dc_tenant_and_now", T1, T1, BASE_NOW),
        )
        for label, tenant_arg, dc_tenant, dc_now in cases:
            with self.subTest(case=label):
                self.db.executed_sql.clear()
                with self.assertRaisesRegex(ValueError, "dual_control_request_id"):
                    freeze_mod.set_freeze(
                        self.conn,
                        actor_ref="dean-rivera",
                        reason="Attempted freeze lift with missing request_id",
                        frozen=False,
                        tenant_id=tenant_arg,
                        dual_control_request_id=None,
                        dual_control_tenant_id=dc_tenant,
                        dual_control_now=dc_now,
                    )
                # Must fail BEFORE executing any SQL and leave BOTH switches frozen!
                self.assertEqual(self.db.executed_sql, [])
                self.assertTrue(self.db.global_frozen)
                self.assertTrue(self.db.tenant_frozen[T1])

    def test_3381_apply_global_freeze_reports_accurate_action_name(self):
        # Engaging global freeze as spine_app MUST report `engage_global_freeze`
        # (NOT `lift_global_freeze`!).
        with self.assertRaisesRegex(PermissionError, "engage_global_freeze") as caught_on:
            freeze_mod.set_freeze(
                self.app_conn,
                actor_ref="dean-rivera",
                reason="Engage global freeze under dual control",
                frozen=True,
                tenant_id=None,
                dual_control_request_id=REQ_1,
                dual_control_tenant_id=T1,
                dual_control_now=BASE_NOW,
            )
        self.assertNotIn("lift_global_freeze", str(caught_on.exception))

        # Lifting global freeze as spine_app MUST still report `lift_global_freeze`.
        with self.assertRaisesRegex(PermissionError, "lift_global_freeze"):
            freeze_mod.lift_global_freeze(
                self.app_conn,
                tenant_id=T1,
                request_id=REQ_1,
                actor_ref="dean-rivera",
                reason="Lift global freeze under dual control",
                now=BASE_NOW,
            )


if __name__ == "__main__":
    unittest.main()
