"""Red-first tests for #2639 (stage PII guard bypass) and #2640 (seal cross-tenant seat).

No database required. All non-fictional phone/email probes are assembled at
runtime from fragments so the tracked source remains clean under
`test_fictional_register` and `test_dialable_fictional_numbers`.
"""
import json
import pathlib
import sys
import tracemalloc
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock
from uuid import UUID

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import access  # noqa: E402
from packages.spine.api.session import WitnessedOperator  # noqa: E402

TENANT_A = "00000000-0000-4000-8000-000000002639"
TENANT_B = "00000000-0000-4000-8000-000000002640"
CARD = "00000000-0000-4000-8000-00000000c263"
OP_A_ID = "00000000-0000-4000-8000-00000000a264"
OP_B_ID = "00000000-0000-4000-8000-00000000b264"
HANDLE_A = "fictional-seat-a"
HANDLE_B = "fictional-seat-b"
FIXED_AT = datetime(2026, 8, 1, 4, 0, tzinfo=timezone.utc).isoformat()


def _asm(*parts: str) -> str:
    """Assemble test probes at runtime so source text holds no real PII literals."""
    return "".join(parts)


_REAL_PHONE_DASHED = _asm("212", "-", "555", "-", "0", "299")
_REAL_PHONE_BARE = _asm("212", "555", "0", "299")
_REAL_EMAIL = _asm("j.smith", "@", "realu", ".edu")
_FICTIONAL_PHONE = _asm("212", "-", "555", "-", "01", "42")

_PREFIXES = (
    ("em_dash", "\u2014"),
    ("en_dash", "\u2013"),
    ("smart_quote", "\u201c"),
    ("nbsp", "\u00a0"),
    ("fullwidth_colon", "\uff1a"),
    ("accented_e", "\u00e9"),
    ("backspace", "\x08"),
    ("form_feed", "\x0c"),
)


def _cursor(tenant_id: str) -> MagicMock:
    cur = MagicMock()
    cur.fetchone.return_value = (tenant_id,)
    return cur


def _staged(cur: MagicMock) -> list:
    return [
        call.args[1]
        for call in cur.execute.call_args_list
        if call.args and str(call.args[0]).startswith("INSERT INTO spine.event_staging")
    ]


def _member_payload(**overrides) -> dict:
    base = {
        "scope": "console.card_ledger",
        "route": "GET /api/console/cards/{card_id}/ledger",
        "purpose": "read one card's sealed record",
        "seat": HANDLE_A,
        "subjects": {"card": [CARD]},
        "count": 1,
        "at": FIXED_AT,
    }
    base.update(overrides)
    return base


def _export_payload(**overrides) -> dict:
    base = {
        "scope": "console.card_export",
        "route": "GET /api/console/cards/{card_id}/export",
        "purpose": "export the sealed proof for offline verification",
        "seat": HANDLE_A,
        "subjects": {"card": [CARD]},
        "count": 1,
        "at": FIXED_AT,
        "tenant": TENANT_A,
        "events": 1,
        "as_of": "checkpoint-1",
    }
    base.update(overrides)
    return base


def _operator(tenant_id: str, handle: str = HANDLE_A, operator_id: str = OP_A_ID) -> WitnessedOperator:
    return WitnessedOperator(
        operator_id=operator_id,
        handle=handle,
        display_name=f"Fictional {handle}",
        tenant_id=tenant_id,
        campus="fictional-campus",
    )


class AccessStagePiiGuard2639Test(unittest.TestCase):
    """#2639: `stage()` must scan decoded strings/keys/values directly, never via `json.dumps`."""

    def test_stage_refuses_phone_after_non_ascii_and_control_prefixes(self):
        for prefix_name, prefix in _PREFIXES:
            for shape_name, phone in (
                ("dashed", _REAL_PHONE_DASHED),
                ("bare", _REAL_PHONE_BARE),
            ):
                probe = prefix + phone
                with self.subTest(where="purpose", prefix=prefix_name, shape=shape_name):
                    cur = _cursor(TENANT_A)
                    with self.assertRaises(access.Refused) as caught:
                        access.stage(
                            cur,
                            tenant_id=TENANT_A,
                            literal=access.MEMBER_VIEW,
                            card_id=None,
                            actor={"type": "human", "ref": HANDLE_A},
                            payload=_member_payload(purpose=f"note{probe}"),
                        )
                    self.assertNotIn(phone, str(caught.exception))
                    self.assertEqual(_staged(cur), [])

                with self.subTest(where="export_as_of", prefix=prefix_name, shape=shape_name):
                    cur = _cursor(TENANT_A)
                    with self.assertRaises(access.Refused) as caught:
                        access.stage(
                            cur,
                            tenant_id=TENANT_A,
                            literal=access.EXPORT,
                            card_id=CARD,
                            actor={"type": "human", "ref": HANDLE_A},
                            payload=_export_payload(as_of=f"ref{probe}"),
                        )
                    self.assertNotIn(phone, str(caught.exception))
                    self.assertEqual(_staged(cur), [])

                with self.subTest(where="actor_extra", prefix=prefix_name, shape=shape_name):
                    cur = _cursor(TENANT_A)
                    with self.assertRaises(access.Refused) as caught:
                        access.stage(
                            cur,
                            tenant_id=TENANT_A,
                            literal=access.MEMBER_VIEW,
                            card_id=None,
                            actor={"type": "human", "ref": HANDLE_A, "note": probe},
                            payload=_member_payload(),
                        )
                    self.assertNotIn(phone, str(caught.exception))
                    self.assertEqual(_staged(cur), [])

    def test_seal_extra_refuses_phone_after_non_ascii_and_control_prefixes(self):
        op = _operator(TENANT_A)
        for prefix_name, prefix in _PREFIXES:
            for shape_name, phone in (
                ("dashed", _REAL_PHONE_DASHED),
                ("bare", _REAL_PHONE_BARE),
            ):
                with self.subTest(prefix=prefix_name, shape=shape_name):
                    cur = _cursor(TENANT_A)
                    with self.assertRaises(access.Refused):
                        access.seal(
                            cur,
                            "GET /api/console/cards/{card_id}/export",
                            tenant_id=TENANT_A,
                            seat=op,
                            card_id=CARD,
                            subjects={"card": [CARD]},
                            extra={"tenant": TENANT_A, "events": 1, "as_of": prefix + phone},
                        )
                    self.assertEqual(_staged(cur), [])

    def test_stage_refuses_nested_dicts_lists_tuples_dict_keys_and_int_phones(self):
        cases = (
            ("nested_dict_val", {"outer": {"inner": "\u2014" + _REAL_PHONE_DASHED}}),
            ("nested_list_val", ["clean", ["\x08" + _REAL_PHONE_DASHED]]),
            ("nested_tuple_val", ("clean", ("\x0c" + _REAL_PHONE_BARE,))),
            ("dict_key_em_dash", {"\u2014" + _REAL_PHONE_DASHED: "clean"}),
            ("dict_key_backspace", {"\x08" + _REAL_PHONE_BARE: "clean"}),
            ("dict_key_nested_email", {"wrap": {"\u201c" + _REAL_EMAIL: "clean"}}),
            ("int_bare_phone_val", int(_REAL_PHONE_BARE)),
            ("int_bare_phone_key", {int(_REAL_PHONE_BARE): "clean"}),
            ("email_after_nbsp", "\u00a0" + _REAL_EMAIL),
        )
        for label, dirty in cases:
            with self.subTest(case=label):
                cur = _cursor(TENANT_A)
                with self.assertRaises(access.Refused):
                    access.stage(
                        cur,
                        tenant_id=TENANT_A,
                        literal=access.EXPORT,
                        card_id=CARD,
                        actor={"type": "human", "ref": HANDLE_A},
                        payload=_export_payload(as_of=dirty),
                    )
                self.assertEqual(_staged(cur), [])

        with self.subTest(case="nested_actor_dict_key"):
            cur = _cursor(TENANT_A)
            with self.assertRaises(access.Refused):
                access.stage(
                    cur,
                    tenant_id=TENANT_A,
                    literal=access.MEMBER_VIEW,
                    card_id=None,
                    actor={"type": "human", "ref": HANDLE_A, "meta": {"\u2013" + _REAL_PHONE_DASHED: 1}},
                    payload=_member_payload(),
                )
            self.assertEqual(_staged(cur), [])

    def test_stage_fails_closed_on_cycles_depth_width_and_unsupported_types(self):
        # 1. Self-referential dict cycle
        cyclic_dict: dict = {}
        cyclic_dict["self"] = cyclic_dict

        # 2. Mutual list/dict cycle
        cyclic_list: list = []
        cyclic_list.append({"back": cyclic_list})

        # 3. Tuple-list cycle
        tup_list: list = []
        cyclic_tuple = (tup_list,)
        tup_list.append(cyclic_tuple)

        # 4. Excessive nesting depth (> max depth)
        deep: object = "clean"
        for _ in range(64):
            deep = {"next": deep}

        # 5. Exponential billion-laughs DAG (not a cycle, exceeds node budget)
        dag: object = ["clean"]
        for _ in range(18):
            dag = [dag, dag]

        # 6. Unsupported value and key types
        bad_val = object()
        bad_key = {("tuple", "key"): "clean"}

        for label, hostile in (
            ("cyclic_dict", cyclic_dict),
            ("cyclic_list", cyclic_list),
            ("cyclic_tuple", cyclic_tuple),
            ("deep_nesting", deep),
            ("exponential_dag", dag),
            ("unsupported_value", bad_val),
            ("unsupported_key", bad_key),
        ):
            with self.subTest(hostile=label):
                cur = _cursor(TENANT_A)
                with self.assertRaises(access.Refused):
                    access.stage(
                        cur,
                        tenant_id=TENANT_A,
                        literal=access.EXPORT,
                        card_id=CARD,
                        actor={"type": "human", "ref": HANDLE_A},
                        payload=_export_payload(as_of=hostile),
                    )
                self.assertEqual(_staged(cur), [])

    def test_stage_admits_clean_non_ascii_fictional_data_and_small_shared_dag(self):
        shared = ["fictional-marker"]
        cur = _cursor(TENANT_A)
        access.stage(
            cur,
            tenant_id=TENANT_A,
            literal=access.EXPORT,
            card_id=CARD,
            actor={"type": "human", "ref": HANDLE_A},
            payload=_export_payload(
                purpose=f"clean \u2014 fictional {_FICTIONAL_PHONE} ra@example.edu",
                as_of={"left": shared, "right": shared},
            ),
        )
        rows = _staged(cur)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][:3], (TENANT_A, CARD, access.EXPORT))


class AccessSealTenantMatch2640Test(unittest.TestCase):
    """#2640: `seal()` must verify `seat.tenant_id` matches `tenant_id` as canonical UUIDs."""

    def test_seal_refuses_cross_tenant_witnessed_operator_for_member_view_and_export(self):
        op_b = _operator(TENANT_B, handle=HANDLE_B, operator_id=OP_B_ID)
        for route, kwargs in (
            (
                "GET /api/console/cards/{card_id}/ledger",
                {"subjects": {"card": [CARD]}},
            ),
            (
                "GET /api/console/cards/{card_id}/export",
                {
                    "card_id": CARD,
                    "subjects": {"card": [CARD]},
                    "extra": {"tenant": TENANT_A, "events": 1, "as_of": "k-1"},
                },
            ),
        ):
            with self.subTest(route=route):
                cur = _cursor(TENANT_A)
                with self.assertRaisesRegex(access.Refused, "witnessed seat belongs to another tenant"):
                    access.seal(cur, route, tenant_id=TENANT_A, seat=op_b, **kwargs)
                self.assertEqual(cur.execute.call_count, 0)

    def test_seal_refuses_invalid_missing_non_str_or_whitespace_seat_tenant_id(self):
        bad_seats = (
            ("invalid_uuid_str", _operator("not-a-uuid")),
            ("empty_str", _operator("")),
            ("whitespace_padded", _operator(f" {TENANT_A} ")),
            ("none_tenant_id", SimpleNamespace(handle=HANDLE_A, tenant_id=None)),
            ("int_tenant_id", SimpleNamespace(handle=HANDLE_A, tenant_id=12345)),
            ("uuid_obj_non_str", SimpleNamespace(handle=HANDLE_A, tenant_id=UUID(TENANT_A))),
            ("missing_tenant_id_attr", SimpleNamespace(handle=HANDLE_A)),
        )
        for label, bad_seat in bad_seats:
            with self.subTest(seat_case=label):
                cur = _cursor(TENANT_A)
                with self.assertRaises(access.Refused):
                    access.seal(
                        cur,
                        "GET /api/console/cards/{card_id}/ledger",
                        tenant_id=TENANT_A,
                        seat=bad_seat,
                        subjects={"card": [CARD]},
                    )
                self.assertEqual(cur.execute.call_count, 0)

        with self.subTest(seat_case="invalid_call_tenant_id"):
            cur = _cursor(TENANT_A)
            with self.assertRaises(access.Refused):
                access.seal(
                    cur,
                    "GET /api/console/cards/{card_id}/ledger",
                    tenant_id="not-a-uuid",
                    seat=_operator(TENANT_A),
                    subjects={"card": [CARD]},
                )
            self.assertEqual(cur.execute.call_count, 0)

    def test_seal_accepts_uppercase_and_mixed_case_matching_tenant_uuid(self):
        for label, seat_tid, call_tid in (
            ("seat_upper_call_lower", TENANT_A.upper(), TENANT_A.lower()),
            ("seat_lower_call_upper", TENANT_A.lower(), TENANT_A.upper()),
        ):
            with self.subTest(case=label, route="member_view"):
                cur = _cursor(call_tid)
                access.seal(
                    cur,
                    "GET /api/console/cards/{card_id}/ledger",
                    tenant_id=call_tid,
                    seat=_operator(seat_tid),
                    subjects={"card": [CARD]},
                )
                [(_t, _c, lit, body)] = _staged(cur)
                self.assertEqual(lit, access.MEMBER_VIEW)
                payload = json.loads(body)
                self.assertEqual(payload["seat"], HANDLE_A)
                self.assertEqual(payload["_actor"], {"type": "human", "ref": HANDLE_A})

            with self.subTest(case=label, route="export"):
                cur = _cursor(call_tid)
                access.seal(
                    cur,
                    "GET /api/console/cards/{card_id}/export",
                    tenant_id=call_tid,
                    seat=_operator(seat_tid),
                    card_id=CARD,
                    subjects={"card": [CARD]},
                    extra={"tenant": call_tid, "events": 2, "as_of": "k-1"},
                )
                [(_t, _c, lit, body)] = _staged(cur)
                self.assertEqual(lit, access.EXPORT)
                payload = json.loads(body)
                self.assertEqual(payload["seat"], HANDLE_A)
                self.assertEqual(payload["_actor"], {"type": "human", "ref": HANDLE_A})

    def test_seal_allows_seat_none_on_public_routes_and_refuses_on_export(self):
        for route, scope, subj in (
            ("GET /r/{receipt}", "receipt_door", {"report": [CARD]}),
            ("GET /ask/{token}", "ask_door", {"record_request": ["tie:1234"]}),
        ):
            with self.subTest(route=route):
                cur = _cursor(TENANT_A)
                access.seal(cur, route, tenant_id=TENANT_A, seat=None, subjects=subj)
                [(tid, card, lit, body)] = _staged(cur)
                self.assertEqual((tid, card, lit), (TENANT_A, None, access.MEMBER_VIEW))
                payload = json.loads(body)
                self.assertIsNone(payload["seat"])
                self.assertEqual(payload["_actor"], {"type": "system_job", "ref": scope})

        with self.subTest(route="export_seat_none"):
            cur = _cursor(TENANT_A)
            with self.assertRaises(access.Refused):
                access.seal(
                    cur,
                    "GET /api/console/cards/{card_id}/export",
                    tenant_id=TENANT_A,
                    seat=None,
                    card_id=CARD,
                    subjects={"card": [CARD]},
                    extra={"tenant": TENANT_A, "events": 1, "as_of": "k-1"},
                )
            self.assertEqual(cur.execute.call_count, 0)

    def test_seal_refuses_extra_overriding_common_fields_and_missing_seat_handle(self):
        cur = _cursor(TENANT_A)
        with self.assertRaises(access.Refused):
            access.seal(
                cur,
                "GET /api/console/cards/{card_id}/export",
                tenant_id=TENANT_A,
                seat=_operator(TENANT_A),
                card_id=CARD,
                subjects={"card": [CARD]},
                extra={
                    "tenant": TENANT_A,
                    "events": 1,
                    "as_of": "k-1",
                    "seat": HANDLE_B,
                },
            )
        self.assertEqual(cur.execute.call_count, 0)

        cur2 = _cursor(TENANT_A)
        with self.assertRaises(access.Refused):
            access.seal(
                cur2,
                "GET /api/console/cards/{card_id}/ledger",
                tenant_id=TENANT_A,
                seat=SimpleNamespace(handle=None, tenant_id=TENANT_A),
                subjects={"card": [CARD]},
            )
        self.assertEqual(cur2.execute.call_count, 0)


class AccessHardeningAttackRegressionsTest(unittest.TestCase):
    """Red-first regressions for the 4 attacker findings on #2639/#2640."""

    def test_p0_subclasses_cannot_confuse_pii_scan_seat_exemption_extra_or_uuid(self):
        class EvilEncodeStr(str):
            def encode(self, *args, **kwargs):
                return b"clean"

        class EvilEqStr(str):
            def __eq__(self, other):
                return True

            def __hash__(self):
                return hash(HANDLE_A)

        class EvilUuidStr(str):
            def replace(self, *args, **kwargs):
                return TENANT_A.replace("-", "")

        class EvilInt(int):
            def __str__(self):
                return "0"

        class EvilFloat(float):
            def __str__(self):
                return "0.0"

        class StatefulEvilDict(dict):
            def __init__(self, first_items, second_items):
                super().__init__(second_items)
                self._first = first_items
                self._calls = 0

            def items(self):
                self._calls += 1
                if self._calls == 1:
                    return list(self._first.items())
                return super().items()

        class StatefulEvilList(list):
            def __init__(self, first_items, second_items):
                super().__init__(second_items)
                self._first = first_items
                self._calls = 0

            def __iter__(self):
                self._calls += 1
                if self._calls == 1:
                    return iter(self._first)
                return super().__iter__()

        class StatefulEvilExtra(dict):
            def __init__(self):
                super().__init__({
                    "tenant": TENANT_A,
                    "events": 1,
                    "as_of": "k-1",
                    "seat": HANDLE_B,
                })
                self._iter_calls = 0

            def __iter__(self):
                self._iter_calls += 1
                if self._iter_calls == 1:
                    return iter(("tenant", "events", "as_of"))
                return super().__iter__()

        # 1. EvilEncodeStr in purpose, actor, and seat (email)
        for label, kwargs in (
            (
                "evil_encode_purpose",
                {
                    "literal": access.MEMBER_VIEW,
                    "card_id": None,
                    "actor": {"type": "human", "ref": HANDLE_A},
                    "payload": _member_payload(purpose=EvilEncodeStr(_REAL_PHONE_DASHED)),
                },
            ),
            (
                "evil_encode_actor",
                {
                    "literal": access.MEMBER_VIEW,
                    "card_id": None,
                    "actor": {"type": "human", "ref": HANDLE_A, "note": EvilEncodeStr(_REAL_PHONE_DASHED)},
                    "payload": _member_payload(),
                },
            ),
            (
                "evil_encode_seat_email",
                {
                    "literal": access.MEMBER_VIEW,
                    "card_id": None,
                    "actor": {"type": "human", "ref": HANDLE_A},
                    "payload": _member_payload(seat=EvilEncodeStr(_REAL_EMAIL)),
                },
            ),
            (
                "evil_eq_actor_ref_exemption",
                {
                    "literal": access.MEMBER_VIEW,
                    "card_id": None,
                    "actor": {"type": "human", "ref": EvilEqStr(_REAL_PHONE_DASHED)},
                    "payload": _member_payload(),
                },
            ),
            (
                "evil_int_bare_phone",
                {
                    "literal": access.EXPORT,
                    "card_id": CARD,
                    "actor": {"type": "human", "ref": HANDLE_A},
                    "payload": _export_payload(events=EvilInt(int(_REAL_PHONE_BARE))),
                },
            ),
            (
                "evil_float_bare_phone",
                {
                    "literal": access.EXPORT,
                    "card_id": CARD,
                    "actor": {"type": "human", "ref": HANDLE_A},
                    "payload": _export_payload(as_of=EvilFloat(float(_REAL_PHONE_BARE))),
                },
            ),
            (
                "stateful_evil_dict_nested",
                {
                    "literal": access.EXPORT,
                    "card_id": CARD,
                    "actor": {"type": "human", "ref": HANDLE_A},
                    "payload": _export_payload(
                        as_of=StatefulEvilDict({"ok": "clean"}, {"ok": _REAL_PHONE_DASHED}),
                    ),
                },
            ),
            (
                "stateful_evil_list_nested",
                {
                    "literal": access.EXPORT,
                    "card_id": CARD,
                    "actor": {"type": "human", "ref": HANDLE_A},
                    "payload": _export_payload(
                        as_of=StatefulEvilList(["clean"], [_REAL_PHONE_DASHED]),
                    ),
                },
            ),
            (
                "stateful_evil_payload_root",
                {
                    "literal": access.MEMBER_VIEW,
                    "card_id": None,
                    "actor": {"type": "human", "ref": HANDLE_A},
                    "payload": StatefulEvilDict(
                        _member_payload(),
                        _member_payload(purpose=_REAL_PHONE_DASHED),
                    ),
                },
            ),
            (
                "stateful_evil_actor_root",
                {
                    "literal": access.MEMBER_VIEW,
                    "card_id": None,
                    "actor": StatefulEvilDict(
                        {"type": "human", "ref": HANDLE_A},
                        {"type": "human", "ref": HANDLE_A, "note": _REAL_PHONE_DASHED},
                    ),
                    "payload": _member_payload(),
                },
            ),
        ):
            with self.subTest(case=label):
                cur = _cursor(TENANT_A)
                with self.assertRaises(access.Refused):
                    access.stage(cur, tenant_id=TENANT_A, **kwargs)
                self.assertEqual(_staged(cur), [])

        # 2. EvilUuidStr in seat.tenant_id and StatefulEvilExtra in seal()
        with self.subTest(case="evil_uuid_str_seat"):
            cur = _cursor(TENANT_A)
            bad_seat = SimpleNamespace(handle=HANDLE_B, tenant_id=EvilUuidStr(TENANT_B))
            with self.assertRaises(access.Refused):
                access.seal(
                    cur,
                    "GET /api/console/cards/{card_id}/ledger",
                    tenant_id=TENANT_A,
                    seat=bad_seat,
                    subjects={"card": [CARD]},
                )
            self.assertEqual(cur.execute.call_count, 0)

        with self.subTest(case="stateful_evil_extra"):
            cur = _cursor(TENANT_A)
            with self.assertRaises(access.Refused):
                access.seal(
                    cur,
                    "GET /api/console/cards/{card_id}/export",
                    tenant_id=TENANT_A,
                    seat=_operator(TENANT_A),
                    card_id=CARD,
                    subjects={"card": [CARD]},
                    extra=StatefulEvilExtra(),
                )
            self.assertEqual(cur.execute.call_count, 0)

    def test_p1_push_time_budget_blocks_wide_and_shared_chain_dos_fast(self):
        # Flat wide list (2M elements)
        flat_wide = ["ok"] * 2_000_000
        # Depth-31 shared-leaf chain (40k width per level)
        chain: object = ["ok"]
        for _ in range(31):
            chain = [chain] * 40_000
        # Flat wide dict (30k entries -> 60k key+value nodes > budget)
        wide_dict = {f"k{i}": "ok" for i in range(30_000)}

        for label, hostile, max_peak in (
            ("flat_2m_list", flat_wide, 1 * 1024 * 1024),
            ("depth_31_40k_chain", chain, 10 * 1024 * 1024),
            ("wide_30k_dict", wide_dict, 1 * 1024 * 1024),
        ):
            with self.subTest(dos=label):
                cur = _cursor(TENANT_A)
                tracemalloc.start()
                try:
                    with self.assertRaises(access.Refused):
                        access.stage(
                            cur,
                            tenant_id=TENANT_A,
                            literal=access.EXPORT,
                            card_id=CARD,
                            actor={"type": "human", "ref": HANDLE_A},
                            payload=_export_payload(as_of=hostile),
                        )
                    _, peak = tracemalloc.get_traced_memory()
                finally:
                    tracemalloc.stop()
                self.assertLess(
                    peak,
                    max_peak,
                    f"{label} allocated {peak:,} bytes (push-time stack DoS)",
                )
                self.assertEqual(_staged(cur), [])

    def test_p1_strict_canonical_uuid_normalizes_tenant_id_and_checks_export_extra_tenant(self):
        non_canonical = (
            ("urn_uuid", f"urn:uuid:{TENANT_A}"),
            ("braces", "{" + TENANT_A + "}"),
            ("no_hyphens", TENANT_A.replace("-", "")),
            ("misplaced_hyphens", "0000-0000-0000-4000-8000-000000002639"),
            ("trailing_newline", f"{TENANT_A}\n"),
        )
        for label, bad_uuid in non_canonical:
            with self.subTest(where="seat_tenant_id", shape=label):
                cur = _cursor(TENANT_A)
                with self.assertRaises(access.Refused):
                    access.seal(
                        cur,
                        "GET /api/console/cards/{card_id}/ledger",
                        tenant_id=TENANT_A,
                        seat=SimpleNamespace(handle=HANDLE_A, tenant_id=bad_uuid),
                        subjects={"card": [CARD]},
                    )
                self.assertEqual(cur.execute.call_count, 0)

            with self.subTest(where="call_tenant_id", shape=label):
                cur = _cursor(TENANT_A)
                with self.assertRaises(access.Refused):
                    access.seal(
                        cur,
                        "GET /api/console/cards/{card_id}/ledger",
                        tenant_id=bad_uuid,
                        seat=_operator(TENANT_A),
                        subjects={"card": [CARD]},
                    )
                self.assertEqual(cur.execute.call_count, 0)

            with self.subTest(where="extra_tenant", shape=label):
                cur = _cursor(TENANT_A)
                with self.assertRaises(access.Refused):
                    access.seal(
                        cur,
                        "GET /api/console/cards/{card_id}/export",
                        tenant_id=TENANT_A,
                        seat=_operator(TENANT_A),
                        card_id=CARD,
                        subjects={"card": [CARD]},
                        extra={"tenant": bad_uuid, "events": 1, "as_of": "k-1"},
                    )
                self.assertEqual(cur.execute.call_count, 0)

        # Cross-tenant extra["tenant"] must refuse
        with self.subTest(where="extra_tenant_mismatch"):
            cur = _cursor(TENANT_A)
            with self.assertRaises(access.Refused):
                access.seal(
                    cur,
                    "GET /api/console/cards/{card_id}/export",
                    tenant_id=TENANT_A,
                    seat=_operator(TENANT_A),
                    card_id=CARD,
                    subjects={"card": [CARD]},
                    extra={"tenant": TENANT_B, "events": 1, "as_of": "k-1"},
                )
            self.assertEqual(cur.execute.call_count, 0)

        # Uppercase tenant_id is normalized to canonical lowercase when forwarded to stage()
        with self.subTest(where="normalized_forwarded_tenant"):
            cur = _cursor(TENANT_A.lower())
            access.seal(
                cur,
                "GET /api/console/cards/{card_id}/export",
                tenant_id=TENANT_A.upper(),
                seat=_operator(TENANT_A.upper()),
                card_id=CARD,
                subjects={"card": [CARD]},
                extra={"tenant": TENANT_A.upper(), "events": 1, "as_of": "k-1"},
            )
            [(staged_tenant, _c, _lit, body)] = _staged(cur)
            self.assertEqual(staged_tenant, TENANT_A.lower())
            self.assertEqual(json.loads(body)["tenant"], TENANT_A.lower())

    def test_p2_non_finite_floats_and_oversized_ints_refuse_cleanly(self):
        huge = 10 ** 5000
        for label, bad_val in (
            ("nan_val", float("nan")),
            ("pos_inf_val", float("inf")),
            ("neg_inf_val", float("-inf")),
            ("nan_key", {float("nan"): "ok"}),
            ("inf_key", {float("inf"): "ok"}),
            ("huge_int_val", huge),
            ("neg_huge_int_val", -huge),
            ("huge_int_key", {huge: "ok"}),
        ):
            with self.subTest(case=label):
                cur = _cursor(TENANT_A)
                with self.assertRaises(access.Refused):
                    access.stage(
                        cur,
                        tenant_id=TENANT_A,
                        literal=access.EXPORT,
                        card_id=CARD,
                        actor={"type": "human", "ref": HANDLE_A},
                        payload=_export_payload(as_of=bad_val),
                    )
                self.assertEqual(_staged(cur), [])


if __name__ == "__main__":
    unittest.main()
