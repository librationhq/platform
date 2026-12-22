"""Post-#3466 access.py hardening (#3488, #3589, #3592) — zero-DB witnesses.

Covers all three post-#3327 defects in ``packages/spine/access.py``:
  1. #3488 [P1]:
     - Metaclass ``__eq__`` spoof in ``seal()`` (``subjects`` container type
       check) and ``subjects_of()`` (``str``/``UUID`` type check) fails closed
       with ``Refused`` (or ignores non-subclass spoof) instead of crashing
       with uncaught ``TypeError`` in ``frozenset.__iter__`` or running
       attacker ``__str__``.
     - Lone UTF-16 surrogates (``"\\ud800"``, ``"\\udfff"``) and NUL bytes
       (``"\\x00"``) in any key or leaf of ``payload`` / ``actor`` / ``extra``
       are rejected in ``_materialize_json()`` / ``stage()`` / ``seal()`` with
       ``Refused`` before PII checks, ``json.dumps``, or SQL ``INSERT``.
  2. #3589 [P1]:
     - Polymorphic ``dict``/``list``/``tuple`` subclass TOCTOU in
       ``subjects_of(served)`` (and via ``seal(served=...)``) fails closed with
       ``Refused`` without calling overridden ``.items()`` / ``__iter__()``.
     - Forged ``object.__new__(UUID)`` (missing ``.int``, oversized ``.int``,
       negative ``.int``, ``bool`` ``.int``, ``int``-subclass ``.int``, ``str``
       ``.int``) fails closed with ``Refused`` instead of crashing with
       ``AttributeError``/``TypeError`` or smuggling non-UUID strings.
     - Non-``WitnessedOperator`` / malformed ``seat`` (raw ``str``, ``dict``,
       ``object()``, missing ``handle``, ``handle=None`` on ``MEMBER_VIEW``,
       non-exact ``str`` handle, exploding property) raises ``Refused`` instead
       of ``AttributeError`` or silent downgrade to ``system_job``.
  3. #3592 [P2]:
     - All 7 module-global E10.2 tables (``ROUTES``, ``_SEAL``, ``_EXTRA``,
       ``_KINDS``, ``_OWN``, ``_NONE``, ``_CONSOLE_STATIC``) are wrapped in
       ``types.MappingProxyType`` and refuse mutation.
     - DB outage / transaction errors (``OperationalError``, ``InterfaceError``,
       ``InFailedSqlTransaction``, ``QueryCanceled``) wrapped by
       ``tenancy.assert_session_tenant()`` propagate as their underlying
       ``psycopg.Error`` in ``stage()`` and ``seal()`` instead of being
       misclassified as ``Refused``; genuine tenancy refusals (unset, wrong
       tenant, malformed ``InvalidTextRepresentation``) still raise ``Refused``.

Fictional data only (``example.edu``, ``555-01xx``).
"""
from __future__ import annotations

import json
import pathlib
import sys
import unittest
from datetime import datetime, timezone
from types import MappingProxyType, SimpleNamespace
from unittest import mock
from uuid import UUID

import psycopg
from pydantic import BaseModel

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import access  # noqa: E402
from packages.spine.api.session import WitnessedOperator  # noqa: E402

T1 = "00000000-0000-4000-8000-000000003488"
T2 = "00000000-0000-4000-8000-000000003589"
CARD_ID = "00000000-0000-4000-8000-000000003592"
TASK_ID = "00000000-0000-4000-8000-000000003593"
OP_ID = "00000000-0000-4000-8000-000000003594"
HANDLE = "dean-rivera"


class _SpyCursor:
    """In-memory cursor stub implementing ``SELECT spine.current_tenant()``."""

    def __init__(self, *, session_tenant: str | None = T1, tenant_exc: Exception | None = None):
        self.session_tenant = session_tenant
        self.tenant_exc = tenant_exc
        self.queries: list[tuple[str, tuple]] = []
        self._last_row = None

    def execute(self, sql: str, params=()):
        self.queries.append((sql, tuple(params) if params else ()))
        if sql == "SELECT spine.current_tenant()":
            if self.tenant_exc is not None:
                raise self.tenant_exc
            self._last_row = (self.session_tenant,)
        else:
            self._last_row = None

    def fetchone(self):
        return self._last_row

    def inserts(self) -> list[tuple]:
        return [
            params
            for sql, params in self.queries
            if sql.startswith("INSERT INTO spine.event_staging")
        ]


def _member_view_payload(**overrides) -> dict:
    base = {
        "scope": "console.card_ledger",
        "route": "GET /api/console/cards/{card_id}/ledger",
        "purpose": "read one card's sealed record",
        "seat": HANDLE,
        "subjects": {"card": [CARD_ID]},
        "count": 1,
        "at": datetime.now(timezone.utc).isoformat(),
    }
    base.update(overrides)
    return base


def _export_payload(**overrides) -> dict:
    base = {
        "scope": "console.card_export",
        "route": "GET /api/console/cards/{card_id}/export",
        "purpose": "export the sealed proof for offline verification",
        "seat": HANDLE,
        "subjects": {"card": [CARD_ID]},
        "count": 1,
        "at": datetime.now(timezone.utc).isoformat(),
        "tenant": T1,
        "events": 2,
        "as_of": "cp-1",
    }
    base.update(overrides)
    return base


def _witnessed_seat(handle: str = HANDLE) -> WitnessedOperator:
    return WitnessedOperator(
        operator_id=OP_ID,
        handle=handle,
        display_name="Dean Rivera",
        tenant_id=T1,
        campus="Fictional Campus",
    )


class _EqListMeta(type):
    __hash__ = type.__hash__

    def __eq__(cls, other):
        return other is list


class _EqTupleMeta(type):
    __hash__ = type.__hash__

    def __eq__(cls, other):
        return other is tuple


class _EqSetMeta(type):
    __hash__ = type.__hash__

    def __eq__(cls, other):
        return other is set


class _EqFrozensetMeta(type):
    __hash__ = type.__hash__

    def __eq__(cls, other):
        return other is frozenset


class _EqStrMeta(type):
    __hash__ = type.__hash__

    def __eq__(cls, other):
        return other is str


class _EqUUIDMeta(type):
    __hash__ = type.__hash__

    def __eq__(cls, other):
        return other is UUID


class _EqDictMeta(type):
    __hash__ = type.__hash__

    def __eq__(cls, other):
        return other is dict


class _SpoofList(list, metaclass=_EqListMeta):
    pass


class _SpoofTuple(tuple, metaclass=_EqTupleMeta):
    pass


class _SpoofSet(set, metaclass=_EqSetMeta):
    pass


class _SpoofFrozenset(frozenset, metaclass=_EqFrozensetMeta):
    pass


class _SpoofNonContainer(metaclass=_EqListMeta):
    pass


class _SpoofStrObj(metaclass=_EqStrMeta):
    def __str__(self) -> str:
        raise AssertionError("__str__ must not run on metaclass-spoofed str")


class _SpoofUUIDObj(metaclass=_EqUUIDMeta):
    def __str__(self) -> str:
        raise AssertionError("__str__ must not run on metaclass-spoofed UUID")


class _SpoofStrSub(str, metaclass=_EqStrMeta):
    pass


class _SpoofUUIDSub(UUID, metaclass=_EqUUIDMeta):
    pass


class _SubStr(str):
    pass


class _EvilInt(int):
    def __format__(self, spec: str) -> str:
        return "smuggled-non-uuid"


class _FlipDict(dict):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.items_called = False

    def items(self):
        self.items_called = True
        return []


class _FlipMetaDict(dict, metaclass=_EqDictMeta):
    def items(self):
        raise AssertionError("items() must not execute on metaclass-spoofed dict")


class _FlipList(list):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.iter_called = False

    def __iter__(self):
        self.iter_called = True
        return iter(())


class _FlipTuple(tuple):
    def __iter__(self):
        raise AssertionError("__iter__() must not execute on tuple subclass")


class _SampleResponseModel(BaseModel):
    card_id: str
    items: list[dict[str, str]]


class _UuidResponseModel(BaseModel):
    card_id: UUID


class _BoomRepr:
    def __repr__(self) -> str:
        raise AssertionError("__repr__ must never run on untrusted tenant_id/card_id")


class _FakeModelBoom:
    @property
    def __class__(self):
        return BaseModel

    def model_dump(self, *args, **kwargs):
        raise AssertionError("spoofed __class__ must never trigger BaseModel.model_dump")


class Issue3488MetaclassAndUtf8Test(unittest.TestCase):
    """#3488: metaclass __eq__ spoofs and lone surrogate / NUL rejection."""

    def test_seal_rejects_metaclass_spoofed_subject_containers_with_refused(self):
        seat = _witnessed_seat()
        bad_containers = (
            ("spoof_list", _SpoofList([CARD_ID])),
            ("spoof_tuple", _SpoofTuple((CARD_ID,))),
            ("spoof_set", _SpoofSet([CARD_ID])),
            ("spoof_frozenset", _SpoofFrozenset([CARD_ID])),
            ("spoof_non_container", _SpoofNonContainer()),
        )
        for label, bad in bad_containers:
            with self.subTest(container=label):
                cur = _SpyCursor(session_tenant=T1)
                with self.assertRaises(access.Refused):
                    access.seal(
                        cur,
                        "GET /api/console/cards/{card_id}/ledger",
                        tenant_id=T1,
                        seat=seat,
                        subjects={"card": bad},
                    )
                self.assertEqual(cur.inserts(), [])

    def test_subjects_of_ignores_non_subclass_metaclass_spoofs_and_refuses_subclasses(self):
        # Non-subclass metaclass spoofs must never trigger __eq__ or __str__.
        self.assertEqual(access.subjects_of({"card_id": _SpoofStrObj()}), {})
        self.assertEqual(access.subjects_of({"card_id": _SpoofUUIDObj()}), {})

        # Subclasses (with or without metaclass __eq__) must fail closed with Refused.
        for label, bad in (
            ("spoof_str_sub", _SpoofStrSub(CARD_ID)),
            ("spoof_uuid_sub", _SpoofUUIDSub(CARD_ID)),
            ("plain_str_sub", _SubStr(CARD_ID)),
        ):
            with self.subTest(value=label):
                with self.assertRaises(access.Refused):
                    access.subjects_of({"card_id": bad})

    def test_stage_and_seal_refuse_nul_bytes_and_lone_utf16_surrogates(self):
        bad_strings = (
            ("nul_leaf", "ok\x00tail"),
            ("only_nul", "\x00"),
            ("high_surrogate", "bad\ud800text"),
            ("low_surrogate", "bad\udffftext"),
            ("surrogate_pair_codepoints", "\ud800\udc00"),
        )
        for label, bad in bad_strings:
            cases = (
                ("payload_purpose", _member_view_payload(purpose=bad), {"type": "human", "ref": HANDLE}, access.MEMBER_VIEW, None),
                ("payload_nested_val", _export_payload(as_of={"nested": [bad]}), {"type": "human", "ref": HANDLE}, access.EXPORT, CARD_ID),
                ("payload_nested_key", _export_payload(as_of={bad: "ok"}), {"type": "human", "ref": HANDLE}, access.EXPORT, CARD_ID),
                ("actor_ref", _member_view_payload(), {"type": "human", "ref": bad}, access.MEMBER_VIEW, None),
                ("actor_key", _member_view_payload(), {"type": "human", "ref": HANDLE, bad: "x"}, access.MEMBER_VIEW, None),
            )
            for case_name, payload, actor, literal, card_id in cases:
                with self.subTest(bad=label, case=case_name):
                    cur = _SpyCursor(session_tenant=T1)
                    with self.assertRaises(access.Refused) as caught:
                        access.stage(
                            cur,
                            tenant_id=T1,
                            literal=literal,
                            card_id=card_id,
                            payload=payload,
                            actor=actor,
                        )
                    self.assertEqual(cur.inserts(), [])
                    self.assertNotIn(bad, str(caught.exception))

            with self.subTest(bad=label, case="seal_extra"):
                cur = _SpyCursor(session_tenant=T1)
                with self.assertRaises(access.Refused) as caught:
                    access.seal(
                        cur,
                        "GET /api/console/cards/{card_id}/export",
                        tenant_id=T1,
                        seat=_witnessed_seat(),
                        card_id=CARD_ID,
                        subjects={"card": [CARD_ID]},
                        extra={"tenant": T1, "events": 1, "as_of": bad},
                    )
                self.assertEqual(cur.inserts(), [])
                self.assertNotIn(bad, str(caught.exception))

    def test_valid_utf8_non_ascii_text_still_stages_cleanly(self):
        cur = _SpyCursor(session_tenant=T1)
        access.seal(
            cur,
            "GET /api/console/cards/{card_id}/export",
            tenant_id=T1,
            seat=_witnessed_seat(),
            card_id=CARD_ID,
            subjects={"card": [CARD_ID]},
            extra={"tenant": T1, "events": 1, "as_of": "cp-caf\u00e9-\u2713"},
        )
        self.assertEqual(len(cur.inserts()), 1)
        body = json.loads(cur.inserts()[0][3])
        self.assertEqual(body["as_of"], "cp-caf\u00e9-\u2713")


class Issue3589SubjectsUuidAndSeatTest(unittest.TestCase):
    """#3589: polymorphic containers, forged UUIDs, and malformed seats."""

    def test_subjects_of_refuses_polymorphic_dict_list_tuple_subclasses_without_invoking_overrides(self):
        flip_dict = _FlipDict({"card_id": CARD_ID})
        flip_list = _FlipList([{"card_id": CARD_ID}])
        flip_tuple = _FlipTuple(({"card_id": CARD_ID},))
        flip_meta_dict = _FlipMetaDict({"card_id": CARD_ID})

        for label, served in (
            ("top_flip_dict", flip_dict),
            ("nested_flip_dict", {"row": _FlipDict({"card_id": CARD_ID})}),
            ("top_flip_meta_dict", flip_meta_dict),
            ("top_flip_list", flip_list),
            ("nested_flip_list", {"rows": _FlipList([{"card_id": CARD_ID}])}),
            ("top_flip_tuple", flip_tuple),
            ("nested_flip_tuple", {"rows": _FlipTuple(({"card_id": CARD_ID},))}),
            ("substr_dict_key", {_SubStr("card_id"): CARD_ID}),
        ):
            with self.subTest(served=label):
                with self.assertRaises(access.Refused):
                    access.subjects_of(served)
                cur = _SpyCursor(session_tenant=T1)
                with self.assertRaises(access.Refused):
                    access.seal(
                        cur,
                        "GET /api/console/cards/{card_id}/ledger",
                        tenant_id=T1,
                        seat=_witnessed_seat(),
                        served=served,
                    )
                self.assertEqual(cur.inserts(), [])

        self.assertFalse(flip_dict.items_called)
        self.assertFalse(flip_list.iter_called)

    def test_subjects_of_rejects_circular_containers_and_accepts_valid_dag_and_models(self):
        cyclic_dict: dict[str, object] = {}
        cyclic_dict["self"] = cyclic_dict
        with self.assertRaises(access.Refused):
            access.subjects_of(cyclic_dict)

        cyclic_list: list[object] = []
        cyclic_list.append(cyclic_list)
        with self.assertRaises(access.Refused):
            access.subjects_of(cyclic_list)

        # Shared non-cyclic DAG reference is valid.
        shared = {"task_id": TASK_ID}
        self.assertEqual(
            access.subjects_of({"a": shared, "b": (shared, {"card_id": UUID(CARD_ID)})}),
            {"card": [CARD_ID], "task": [TASK_ID]},
        )

        # Valid Pydantic BaseModel extracts cleanly.
        model = _SampleResponseModel(card_id=CARD_ID, items=[{"task_id": TASK_ID}])
        self.assertEqual(
            access.subjects_of(model),
            {"card": [CARD_ID], "task": [TASK_ID]},
        )

        # None and nullable subject keys remain valid.
        self.assertEqual(access.subjects_of(None), {})
        self.assertEqual(access.subjects_of({"card_id": None}), {})

    def test_subjects_of_rejects_forged_uuid_objects_and_accepts_valid_exact_uuid(self):
        uninit = object.__new__(UUID)

        def _forged(int_val: object) -> UUID:
            u = object.__new__(UUID)
            object.__setattr__(u, "int", int_val)
            return u

        bad_uuids = (
            ("uninitialized", uninit),
            ("oversized_int", _forged(1 << 128)),
            ("negative_int", _forged(-1)),
            ("bool_true", _forged(True)),
            ("bool_false", _forged(False)),
            ("evil_int_subclass", _forged(_EvilInt(42))),
            ("str_int", _forged("not-an-int")),
            ("none_int", _forged(None)),
        )
        for label, bad_u in bad_uuids:
            with self.subTest(forged_uuid=label):
                with self.assertRaises(access.Refused):
                    access.subjects_of({"card_id": bad_u})
                cur = _SpyCursor(session_tenant=T1)
                with self.assertRaises(access.Refused):
                    access.seal(
                        cur,
                        "GET /api/console/cards/{card_id}/ledger",
                        tenant_id=T1,
                        seat=_witnessed_seat(),
                        served={"card_id": bad_u},
                    )
                self.assertEqual(cur.inserts(), [])

        # Valid exact UUIDs (including boundary nil and max UUIDs) format deterministically.
        self.assertEqual(
            access.subjects_of({
                "card_id": UUID(CARD_ID),
                "rows": [
                    {"task_id": UUID(int=0)},
                    {"notice_id": UUID(int=(1 << 128) - 1)},
                ],
            }),
            {
                "card": [CARD_ID],
                "notice": ["ffffffff-ffff-ffff-ffff-ffffffffffff"],
                "task": ["00000000-0000-0000-0000-000000000000"],
            },
        )

    def test_canonical_tenant_and_card_id_and_seal_page_refuse_forged_uuid_and_boom_repr(self):
        def _forged(int_val: object) -> UUID:
            u = object.__new__(UUID)
            object.__setattr__(u, "int", int_val)
            return u

        bad_ids = (
            ("uninitialized_uuid", object.__new__(UUID)),
            ("oversized_uuid", _forged(1 << 128)),
            ("negative_uuid", _forged(-1)),
            ("bool_uuid", _forged(True)),
            ("evil_int_uuid", _forged(_EvilInt(42))),
            ("str_int_uuid", _forged("not-int")),
            ("boom_repr", _BoomRepr()),
        )
        for label, bad_id in bad_ids:
            with self.subTest(entry="canonical_tenant_id", bad=label):
                with self.assertRaises(access.Refused):
                    access._canonical_tenant_id(bad_id)

            with self.subTest(entry="canonical_card_id", bad=label):
                with self.assertRaises(access.Refused):
                    access._canonical_card_id(bad_id)

            with self.subTest(entry="seal_tenant", bad=label):
                cur = _SpyCursor(session_tenant=T1)
                with self.assertRaises(access.Refused):
                    access.seal(
                        cur,
                        "GET /api/console/cards/{card_id}/ledger",
                        tenant_id=bad_id,  # type: ignore[arg-type]
                        seat=_witnessed_seat(),
                        subjects={"card": [CARD_ID]},
                    )
                self.assertEqual(cur.queries, [])

            with self.subTest(entry="seal_card", bad=label):
                cur = _SpyCursor(session_tenant=T1)
                with self.assertRaises(access.Refused):
                    access.seal(
                        cur,
                        "GET /api/console/cards/{card_id}/export",
                        tenant_id=T1,
                        seat=_witnessed_seat(),
                        card_id=bad_id,  # type: ignore[arg-type]
                        subjects={"card": [CARD_ID]},
                        extra={"tenant": T1, "events": 1, "as_of": "cp-1"},
                    )
                self.assertEqual(cur.inserts(), [])

            with self.subTest(entry="seal_page", bad=label):
                with (
                    mock.patch.object(
                        access.psycopg,
                        "connect",
                        side_effect=AssertionError("connect must not run on bad tenant_id"),
                    ),
                    self.assertLogs("packages.spine.access", level="WARNING") as logs,
                ):
                    access.seal_page(
                        "GET /r/{receipt}",
                        tenant_id=bad_id,  # type: ignore[arg-type]
                        subjects={"report": [CARD_ID]},
                    )
                self.assertIn("ValueError", logs.output[0])

        # Valid exact UUID objects are accepted and canonicalized.
        self.assertEqual(access._canonical_tenant_id(UUID(T1)), T1)
        self.assertEqual(access._canonical_card_id(UUID(CARD_ID)), CARD_ID)

    def test_subjects_of_hardens_basemodel_against_forged_uuid_overflow_and_class_spoof(self):
        # Spoofed @property __class__ returning BaseModel must never run model_dump.
        self.assertEqual(access.subjects_of(_FakeModelBoom()), {})
        self.assertEqual(access.subjects_of({"row": _FakeModelBoom()}), {})

        # Real BaseModel holding a forged oversized UUID (raises OverflowError in pydantic_core)
        # must fail closed with Refused instead of crashing.
        forged_big = object.__new__(UUID)
        object.__setattr__(forged_big, "int", 1 << 128)
        broken_model = _UuidResponseModel.model_construct(card_id=forged_big)
        with self.assertRaises(access.Refused):
            access.subjects_of(broken_model)

    def test_subjects_of_handles_deep_diamond_dag_in_linear_time(self):
        node: dict[str, object] = {"card_id": CARD_ID}
        for _ in range(30):
            node = {"left": node, "right": node}
        self.assertEqual(access.subjects_of(node), {"card": [CARD_ID]})

    def test_seal_rejects_non_operator_and_malformed_seats_with_refused(self):
        class _ExplodingHandleSeat:
            @property
            def handle(self):
                raise RuntimeError("boom")

        class _HostileBoolSeat:
            handle = HANDLE

            def __bool__(self):
                raise AssertionError("__bool__ must not run on seat")

        bad_seats = (
            ("raw_str", HANDLE),
            ("raw_dict", {"handle": HANDLE}),
            ("plain_object", object()),
            ("empty_namespace", SimpleNamespace()),
            ("none_handle_member_view", SimpleNamespace(handle=None)),
            ("int_handle", SimpleNamespace(handle=123)),
            ("empty_handle", SimpleNamespace(handle="")),
            ("whitespace_handle", SimpleNamespace(handle="dean rivera")),
            ("substr_handle", SimpleNamespace(handle=_SubStr(HANDLE))),
            ("exploding_handle_prop", _ExplodingHandleSeat()),
            ("unconfigured_magicmock", mock.MagicMock()),
        )
        for label, bad_seat in bad_seats:
            with self.subTest(seat=label):
                cur = _SpyCursor(session_tenant=T1)
                with self.assertRaises(access.Refused):
                    access.seal(
                        cur,
                        "GET /api/console/cards/{card_id}/ledger",
                        tenant_id=T1,
                        seat=bad_seat,
                        subjects={"card": [CARD_ID]},
                    )
                self.assertEqual(cur.inserts(), [])

        # Valid WitnessedOperator, SimpleNamespace, Mock, and HostileBoolSeat with valid handle succeed.
        for label, good_seat in (
            ("witnessed_operator", _witnessed_seat()),
            ("simple_namespace", SimpleNamespace(handle=HANDLE)),
            ("mock_handle", mock.Mock(handle=HANDLE)),
            ("hostile_bool_with_valid_handle", _HostileBoolSeat()),
        ):
            with self.subTest(good_seat=label):
                cur = _SpyCursor(session_tenant=T1)
                access.seal(
                    cur,
                    "GET /api/console/cards/{card_id}/ledger",
                    tenant_id=T1,
                    seat=good_seat,
                    subjects={"card": [CARD_ID]},
                )
                self.assertEqual(len(cur.inserts()), 1)
                body = json.loads(cur.inserts()[0][3])
                self.assertEqual(body["seat"], HANDLE)
                self.assertEqual(body["_actor"], {"type": "human", "ref": HANDLE})


class Issue3592ImmutableTablesAndDbOutageTest(unittest.TestCase):
    """#3592: immutable global E10.2 tables and psycopg DB outage propagation."""

    def test_all_seven_global_tables_are_immutable_mapping_proxies(self):
        tables = (
            ("ROUTES", access.ROUTES),
            ("_SEAL", access._SEAL),
            ("_EXTRA", access._EXTRA),
            ("_KINDS", access._KINDS),
            ("_OWN", access._OWN),
            ("_NONE", access._NONE),
            ("_CONSOLE_STATIC", access._CONSOLE_STATIC),
        )
        for name, tbl in tables:
            with self.subTest(table=name):
                self.assertIs(type(tbl), MappingProxyType)
                before_len = len(tbl)
                first_key = next(iter(tbl))
                with self.assertRaises(TypeError):
                    tbl["GET /rogue"] = "injected"  # type: ignore[index]
                with self.assertRaises(TypeError):
                    del tbl[first_key]  # type: ignore[attr-defined]
                self.assertFalse(hasattr(tbl, "clear"))
                self.assertFalse(hasattr(tbl, "pop"))
                self.assertFalse(hasattr(tbl, "update"))
                self.assertEqual(len(tbl), before_len)

        for k, v in access._EXTRA.items():
            self.assertIs(type(v), frozenset, k)
        for k, v in access._SEAL.items():
            self.assertIs(type(v), tuple, k)

    def test_stage_and_seal_propagate_db_outages_instead_of_refused(self):
        outages = (
            ("operational_error", psycopg.OperationalError("connection lost")),
            ("interface_error", psycopg.InterfaceError("cursor already closed")),
            ("in_failed_tx", psycopg.errors.InFailedSqlTransaction("aborted tx")),
            ("query_canceled", psycopg.errors.QueryCanceled("statement timeout")),
        )
        for label, err in outages:
            with self.subTest(entry="stage", error=label):
                cur = _SpyCursor(tenant_exc=err)
                with self.assertRaises(type(err)) as caught:
                    access.stage(
                        cur,
                        tenant_id=T1,
                        literal=access.MEMBER_VIEW,
                        card_id=None,
                        payload=_member_view_payload(),
                        actor={"type": "human", "ref": HANDLE},
                    )
                self.assertIs(caught.exception, err)
                self.assertEqual(cur.inserts(), [])

            with self.subTest(entry="seal", error=label):
                cur = _SpyCursor(tenant_exc=err)
                with self.assertRaises(type(err)) as caught:
                    access.seal(
                        cur,
                        "GET /api/console/cards/{card_id}/ledger",
                        tenant_id=T1,
                        seat=_witnessed_seat(),
                        subjects={"card": [CARD_ID]},
                    )
                self.assertIs(caught.exception, err)
                self.assertEqual(cur.inserts(), [])

    def test_genuine_tenancy_violations_still_raise_refused(self):
        tenancy_cases = (
            ("unset_tenant", {"session_tenant": None}),
            ("wrong_tenant", {"session_tenant": T2}),
            (
                "malformed_guc_invalid_text_rep",
                {"tenant_exc": psycopg.errors.InvalidTextRepresentation("invalid input syntax for type uuid")},
            ),
        )
        for label, cursor_kwargs in tenancy_cases:
            with self.subTest(entry="stage", case=label):
                cur = _SpyCursor(**cursor_kwargs)
                with self.assertRaises(access.Refused) as caught:
                    access.stage(
                        cur,
                        tenant_id=T1,
                        literal=access.MEMBER_VIEW,
                        card_id=None,
                        payload=_member_view_payload(),
                        actor={"type": "human", "ref": HANDLE},
                    )
                self.assertIn("bound tenant", str(caught.exception))
                self.assertEqual(cur.inserts(), [])

            with self.subTest(entry="seal", case=label):
                cur = _SpyCursor(**cursor_kwargs)
                with self.assertRaises(access.Refused) as caught:
                    access.seal(
                        cur,
                        "GET /api/console/cards/{card_id}/ledger",
                        tenant_id=T1,
                        seat=_witnessed_seat(),
                        subjects={"card": [CARD_ID]},
                    )
                self.assertIn("bound tenant", str(caught.exception))
                self.assertEqual(cur.inserts(), [])


if __name__ == "__main__":
    unittest.main()
