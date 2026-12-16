"""Offline zero-DB TDD witnesses for Batch 55G-1 (#3447 [P0], #3449 [P1], #3451 [P2]).

Covers:
  1. #3447 [P0] (`packages/spine/walk.py::_advance_to_triaged`):
     - Tenancy-first enforcement inside `conn.transaction()` before any SQL.
     - Canonical exact-`str` materialization of `tenant_id` and `card_id`
       (defeating `CrossTenantStr`, `EvilUUID`, metaclass `__eq__` spoofs,
       forged `object.__new__(uuid.UUID)`, `urn:uuid:`, `uuid:`, unbalanced
       braces, misplaced hyphens, whitespace/newlines) with zero raw input
       reflection and zero `UPDATE`/distress tenant split-brain.
  2. #3449 [P1] (`packages/spine/verification.py::walk_facts`, `stage_class_selection`):
     - `walk_facts()` selects the newest row carrying key `'reached'` without
       filtering `jsonb_typeof(payload->'reached') = 'array'` in `WHERE`, so a
       newer malformed/null walk seal can never resurrect a stale older walk.
     - `walk_facts()` rejects non-`str` elements in `reached` and non-`str`
       `graph_release` (returning `None`), while preserving `reached=[]`,
       `graph_release=None`, and `manual_route` override skipping.
     - `stage_class_selection()` validates `type(payload) is dict` (immune to
       metaclass `__eq__` spoofs) and recursively materializes exact JSON
       builtins (rejecting `EvilPayload(dict)` overriding `__contains__`,
       scalar/container subclasses, `NaN`/`Infinity`, NUL `\\x00`, lone UTF-16
       surrogates, and cyclic containers) plus tenancy-first UUID validation.
  3. #3451 [P2] (`packages/spine/tenancy.py::_canonical`, `assert_session_tenant`):
     - `assert_session_tenant()` scrubs `{session_tenant!r}` and raw
       `{tenant_id!r}` from its mismatch `ValueError` while preserving
       compatibility with `api.app._is_tenancy_violation()` and all existing
       guard assertions.
     - `_canonical()` / `assert_session_tenant()` refuse PostgreSQL-invalid
       UUID forms (`{{{...}`, misplaced hyphens, `uuid:`, `urn:uuid:`,
       whitespace/newlines), subclasses, and forged `object.__new__(UUID)`
       objects without reflecting raw untrusted input.

Fictional data only (`example.edu`, synthetic UUIDs).
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import unittest
import uuid
from contextlib import contextmanager

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import tenancy, verification, walk  # noqa: E402
from packages.spine.api import app as spine_app  # noqa: E402

T_A = "0000abcd-0000-4000-8000-0000000055a1"
T_B = "0000dcba-0000-4000-8000-0000000055b2"
CARD_A = "0000cafe-0000-4000-8000-0000000055c1"
CARD_B = "0000beef-0000-4000-8000-0000000055c2"
STAGING_ID = "0000feed-0000-4000-8000-0000000055d1"


class CrossTenantStr(str):
    """`str` subclass carrying `wire` bytes while spoofing `__str__` as `spoofed`."""

    def __new__(cls, wire: str, spoofed: str):
        obj = super().__new__(cls, wire)
        obj._spoofed = spoofed
        return obj

    def __str__(self) -> str:
        return self._spoofed


class EvilUUID(uuid.UUID):
    """`uuid.UUID` subclass carrying `wire` UUID while spoofing `__str__` as `spoofed`."""

    def __init__(self, wire: str, spoofed: str):
        super().__init__(wire)
        object.__setattr__(self, "_spoofed", spoofed)

    def __str__(self) -> str:
        return object.__getattribute__(self, "_spoofed")


class _MetaEqStr(type):
    def __eq__(cls, other: object) -> bool:
        return other is str or super().__eq__(other)


class SpoofedStr(str, metaclass=_MetaEqStr):
    """Subclass whose metaclass claims `type(x) == str` via `__eq__`."""


class _MetaEqDict(type):
    def __eq__(cls, other: object) -> bool:
        return other is dict or super().__eq__(other)


class EvilPayload(dict, metaclass=_MetaEqDict):
    """`dict` subclass hiding `'leaf_proof_version'` from `__contains__`."""

    def __contains__(self, key: object) -> bool:
        if key == "leaf_proof_version":
            return False
        return super().__contains__(key)


class _StrSub(str):
    pass


class _IntSub(int):
    pass


class _FloatSub(float):
    pass


class _ListSub(list):
    pass


class _DictSub(dict):
    pass


def _forged_uuid_missing_int() -> uuid.UUID:
    return object.__new__(uuid.UUID)


def _forged_uuid_bad_int(bad_value: object) -> uuid.UUID:
    obj = object.__new__(uuid.UUID)
    object.__setattr__(obj, "int", bad_value)
    return obj


class _WalkFakeCursor:
    def __init__(self, conn: "_WalkFakeConn"):
        self._conn = conn
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql: str, params=()):
        norm = " ".join(sql.split())
        low = norm.lower()
        self._conn.executed.append((norm, tuple(params)))
        self._rows = []
        self.rowcount = 0

        if low == "select spine.current_tenant()":
            self._rows = [(self._conn.session_tenant,)]
            return

        if low.startswith("update spine.cards set base = %s, resolve = %s, protect = %s"):
            base, _resolve, _protect, tid, cid = params
            # Simulate psycopg wire encoding: str subclasses send raw `str.__str__`
            # (the wire payload), NOT overridden `__str__`.
            wire_tid = str.__str__(tid) if isinstance(tid, str) else str(tid)
            wire_cid = str.__str__(cid) if isinstance(cid, str) else str(cid)
            self._conn.update_wire_params.append((tid, cid, wire_tid, wire_cid))
            card = self._conn.cards.get((wire_tid.lower(), wire_cid.lower()))
            if card is not None and card["base"] == "understanding":
                card["base"] = base
                self.rowcount = 1
            return

        if low.startswith("select base from spine.cards where"):
            tid, cid = params
            wire_tid = str.__str__(tid) if isinstance(tid, str) else str(tid)
            wire_cid = str.__str__(cid) if isinstance(cid, str) else str(cid)
            card = self._conn.cards.get((wire_tid.lower(), wire_cid.lower()))
            self._rows = [(card["base"],)] if card is not None else []
            return

        if low.startswith("select (exists (select 1 from spine.cards"):
            c_tid, c_cid = params[0], params[1]
            self._conn.distress_params.append((c_tid, c_cid))
            card = self._conn.cards.get((str(c_tid).lower(), str(c_cid).lower()))
            self._rows = [(bool(card and card.get("distressed")),)]
            return

        raise AssertionError(f"Unexpected SQL in _WalkFakeCursor: {norm}")

    def fetchone(self):
        return self._rows[0] if self._rows else None


class _WalkFakeConn:
    def __init__(self, *, session_tenant: str | None = T_A, cards: dict | None = None):
        self.session_tenant = session_tenant
        self.cards = cards if cards is not None else {}
        self.executed: list[tuple[str, tuple]] = []
        self.update_wire_params: list[tuple] = []
        self.distress_params: list[tuple] = []
        self.tx_entered = 0
        self.tx_committed = 0
        self.tx_rolled_back = 0

    def cursor(self):
        return _WalkFakeCursor(self)

    @contextmanager
    def transaction(self):
        self.tx_entered += 1
        try:
            yield
        except BaseException:
            self.tx_rolled_back += 1
            raise
        else:
            self.tx_committed += 1


class _StageFakeCursor:
    """Cursor stub simulating PostgreSQL `spine.current_tenant()`, `walk_facts`, and `stage_class_selection`."""

    def __init__(self, *, session_tenant: str | None = T_A, staging_rows: list[dict] | None = None):
        self.session_tenant = session_tenant
        self.staging_rows = list(staging_rows or [])
        self.executed: list[tuple[str, tuple]] = []
        self._rows: list[tuple] = []

    def execute(self, sql: str, params=()):
        norm = " ".join(sql.split())
        low = norm.lower()
        self.executed.append((norm, tuple(params)))
        self._rows = []

        if low == "select spine.current_tenant()":
            self._rows = [(self.session_tenant,)]
            return

        if "from spine.event_staging" in low and "order by created_at desc" in low:
            tid, cid, literals = params
            matching = []
            for idx, r in enumerate(self.staging_rows):
                if r["tenant_id"] != tid or r["card_id"] != cid:
                    continue
                if r["literal"] not in literals:
                    continue
                payload = r["payload"]
                if "jsonb_typeof(payload->'reached') = 'array'" in low.split("where", 1)[1]:
                    # Old buggy WHERE-filter semantics
                    if not isinstance(payload.get("reached"), list):
                        continue
                elif "payload->'reached' is not null" in low or "payload ? 'reached'" in low:
                    if "reached" not in payload:
                        continue
                matching.append((r["created_at"], idx, payload))
            matching.sort(key=lambda item: (item[0], item[1]), reverse=True)
            if matching:
                pl = matching[0][2]
                reached = pl.get("reached")
                if "case when jsonb_typeof(payload->'reached') = 'array'" in low:
                    reached = reached if type(reached) is list else None
                self._rows = [(reached, pl.get("unknown_entities"), pl.get("graph_release"))]
            return

        if low.startswith("insert into spine.event_staging"):
            self._rows = [(STAGING_ID, "2026-12-16T05:00:00Z")]
            return

        raise AssertionError(f"Unexpected SQL in _StageFakeCursor: {norm}")

    def fetchone(self):
        return self._rows[0] if self._rows else None


class Issue3447WalkAdvanceToTriagedTest(unittest.TestCase):
    """#3447 [P0]: `_advance_to_triaged()` tenancy-first & canonical UUID enforcement."""

    def test_cross_tenant_str_and_evil_uuid_cannot_split_brain_update_and_distress(self):
        for label, evil_tid in (
            ("CrossTenantStr", CrossTenantStr(T_B, T_A)),
            ("EvilUUID", EvilUUID(T_B, T_A)),
            ("SpoofedStr", SpoofedStr(T_A)),
            ("forged_uuid_missing_int", _forged_uuid_missing_int()),
            ("forged_uuid_neg_int", _forged_uuid_bad_int(-1)),
            ("forged_uuid_overflow_int", _forged_uuid_bad_int(1 << 128)),
        ):
            with self.subTest(attack=label):
                conn = _WalkFakeConn(
                    session_tenant=T_A,
                    cards={
                        (T_B, CARD_B): {"base": "understanding", "distressed": True},
                        (T_A, CARD_B): {"base": "understanding", "distressed": False},
                    },
                )
                with self.assertRaises(ValueError) as ctx:
                    walk._advance_to_triaged(conn, tenant_id=evil_tid, card_id=CARD_B)
                # Neither T_B's card nor T_A's card moved; zero UPDATEs ran; tx rolled back cleanly.
                self.assertEqual(conn.cards[(T_B, CARD_B)]["base"], "understanding")
                self.assertEqual(conn.cards[(T_A, CARD_B)]["base"], "understanding")
                self.assertEqual(conn.update_wire_params, [])
                self.assertEqual(conn.distress_params, [])
                self.assertEqual(conn.tx_entered, 1)
                self.assertEqual(conn.tx_rolled_back, 1)
                self.assertNotIn(T_B, str(ctx.exception))
                self.assertNotIn(T_A, str(ctx.exception))

    def test_tenancy_refused_first_before_card_id_validation_and_without_update(self):
        for session_t, expected_substr in (
            (None, "app.tenant_id"),
            (T_B, "session's tenant"),
        ):
            with self.subTest(session_tenant=session_t):
                conn = _WalkFakeConn(session_tenant=session_t)
                with self.assertRaises(ValueError) as ctx:
                    walk._advance_to_triaged(
                        conn,
                        tenant_id=T_A,
                        card_id="SENTINEL-NOT-A-CARD-UUID",
                    )
                msg = str(ctx.exception)
                self.assertIn(expected_substr, msg)
                self.assertNotIn("SENTINEL-NOT-A-CARD-UUID", msg)
                self.assertEqual([s for s, _ in conn.executed], ["SELECT spine.current_tenant()"])
                self.assertEqual(conn.tx_rolled_back, 1)

    def test_non_canonical_urn_uuid_and_malformed_ids_rejected_without_reflection(self):
        sentinel = "SENTINEL-UNTRUSTED-WALK-REF"
        bad_tenants = {
            "urn_uuid": f"urn:uuid:{T_A}",
            "uuid_prefix": f"uuid:{T_A}",
            "unbalanced_braces": "{{{" + T_A + "}",
            "misplaced_hyphens": "0000abcd0000-4000-8000-0000000055a1",
            "trailing_newline": f"{T_A}\n",
            "sentinel": sentinel,
        }
        for label, bad_tid in bad_tenants.items():
            with self.subTest(field="tenant_id", case=label):
                conn = _WalkFakeConn(session_tenant=T_A)
                with self.assertRaises(ValueError) as ctx:
                    walk._advance_to_triaged(conn, tenant_id=bad_tid, card_id=CARD_A)
                msg = str(ctx.exception)
                self.assertNotIn(sentinel, msg)
                self.assertNotIn("urn:uuid:", msg)
                self.assertNotIn(T_A, msg)
                self.assertEqual(conn.update_wire_params, [])
                self.assertEqual(conn.tx_rolled_back, 1)

        bad_cards = {
            "urn_uuid": f"urn:uuid:{CARD_A}",
            "uuid_prefix": f"uuid:{CARD_A}",
            "unbalanced_braces": "{{{" + CARD_A + "}",
            "trailing_newline": f"{CARD_A}\n",
            "str_subclass": _StrSub(CARD_A),
            "evil_uuid": EvilUUID(CARD_B, CARD_A),
            "forged_uuid": _forged_uuid_missing_int(),
            "sentinel": sentinel,
        }
        for label, bad_cid in bad_cards.items():
            with self.subTest(field="card_id", case=label):
                conn = _WalkFakeConn(session_tenant=T_A)
                with self.assertRaises(ValueError) as ctx:
                    walk._advance_to_triaged(conn, tenant_id=T_A, card_id=bad_cid)
                msg = str(ctx.exception)
                self.assertIn("card_id", msg)
                self.assertNotIn(sentinel, msg)
                self.assertNotIn(CARD_A, msg)
                self.assertEqual(conn.update_wire_params, [])
                self.assertEqual(conn.tx_rolled_back, 1)

    def test_valid_pg_uuid_variants_canonicalize_to_exact_str_for_update_and_distress(self):
        variants = (
            (T_A.upper(), CARD_A.upper()),
            (T_A.replace("-", ""), CARD_A.replace("-", "")),
            (f"{{{T_A.upper()}}}", f"{{{CARD_A.upper()}}}"),
            (uuid.UUID(T_A), uuid.UUID(CARD_A)),
        )
        for tid_var, cid_var in variants:
            with self.subTest(tenant=repr(tid_var), card=repr(cid_var)):
                conn = _WalkFakeConn(
                    session_tenant=T_A,
                    cards={(T_A, CARD_A): {"base": "understanding", "distressed": True}},
                )
                distressed = walk._advance_to_triaged(conn, tenant_id=tid_var, card_id=cid_var)
                self.assertTrue(distressed)
                self.assertEqual(conn.cards[(T_A, CARD_A)]["base"], "triaged")
                self.assertEqual(len(conn.update_wire_params), 1)
                bound_tid, bound_cid, _, _ = conn.update_wire_params[0]
                self.assertIs(type(bound_tid), str)
                self.assertIs(type(bound_cid), str)
                self.assertEqual((bound_tid, bound_cid), (T_A, CARD_A))
                self.assertEqual(conn.distress_params, [(T_A, CARD_A)])
                self.assertEqual(conn.tx_committed, 1)


class Issue3449VerificationWalkFactsAndStageSelectionTest(unittest.TestCase):
    """#3449 [P1]: `walk_facts()` stale resurrection / shape checks & `stage_class_selection()` JSON hardening."""

    def test_walk_facts_never_resurrects_stale_walk_behind_newer_malformed_seal(self):
        for label, newer_reached in (
            ("null", None),
            ("string", "bldg-new"),
            ("int", 42),
            ("dict", {"entity": "bldg-new"}),
            ("bool", True),
            ("non_str_elem_dict", [{"non_str": 1}, None]),
            ("non_str_elem_int", ["bldg-new", 99]),
            ("str_subclass_elem", [_StrSub("bldg-new")]),
        ):
            with self.subTest(newer_reached=label):
                cur = _StageFakeCursor(
                    staging_rows=[
                        {
                            "tenant_id": T_A,
                            "card_id": CARD_A,
                            "literal": "route.resolved",
                            "created_at": 1,
                            "payload": {
                                "reached": ["bldg-stale-old"],
                                "unknown_entities": [],
                                "graph_release": "graph/v0",
                            },
                        },
                        {
                            "tenant_id": T_A,
                            "card_id": CARD_A,
                            "literal": "route.resolved",
                            "created_at": 2,
                            "payload": {
                                "reached": newer_reached,
                                "unknown_entities": [],
                                "graph_release": "graph/v1",
                            },
                        },
                    ]
                )
                self.assertIsNone(
                    verification.walk_facts(cur, T_A, CARD_A),
                    f"stale older walk resurrected behind newer reached={newer_reached!r}",
                )

    def test_walk_facts_rejects_non_str_graph_release_and_preserves_override_skip(self):
        for bad_release in ({"bad_release": 99}, 123, ["graph/v0"], True, _StrSub("graph/v0")):
            with self.subTest(graph_release=repr(bad_release)):
                cur = _StageFakeCursor(
                    staging_rows=[
                        {
                            "tenant_id": T_A,
                            "card_id": CARD_A,
                            "literal": "route.resolved",
                            "created_at": 1,
                            "payload": {
                                "reached": ["bldg-aspen"],
                                "unknown_entities": [],
                                "graph_release": bad_release,
                            },
                        }
                    ]
                )
                self.assertIsNone(verification.walk_facts(cur, T_A, CARD_A))

        # Manual override (absent `'reached'` key) is still skipped in favor of prior walk seal;
        # `graph_release=None` and `reached=[]` remain valid; malformed `unknown_entities` -> `[]`.
        cur_ok = _StageFakeCursor(
            staging_rows=[
                {
                    "tenant_id": T_A,
                    "card_id": CARD_A,
                    "literal": "route.resolved",
                    "created_at": 1,
                    "payload": {
                        "reached": ["bldg-aspen"],
                        "unknown_entities": [{"bad": 1}],
                        "graph_release": None,
                    },
                },
                {
                    "tenant_id": T_A,
                    "card_id": CARD_A,
                    "literal": "route.resolved",
                    "created_at": 2,
                    "payload": {
                        "owner": "seat-facilities",
                        "override_reason": "Operator override.",
                    },
                },
            ]
        )
        facts = verification.walk_facts(cur_ok, T_A.upper(), CARD_A.upper())
        self.assertEqual(facts, verification.WalkFacts(["bldg-aspen"], [], None))

    def test_stage_class_selection_rejects_evil_payload_subclasses_nan_nul_surrogates_cycles(self):
        evil_contains = EvilPayload(
            {
                "class": "operator_attestation",
                "leaf_proof_version": 1,
                "_leaf_source_staging_id": STAGING_ID,
            }
        )
        cyclic: dict = {"a": 1}
        cyclic["self"] = cyclic

        bad_payloads = {
            "evil_payload_subclass": evil_contains,
            "dict_subclass": _DictSub({"class": "operator_attestation"}),
            "list_not_dict": ["not", "a", "dict"],
            "none": None,
            "key_subclass": {_StrSub("class"): "operator_attestation"},
            "key_non_str": {1: "operator_attestation"},
            "key_nul": {"bad\x00key": "ok"},
            "key_surrogate_hi": {"bad\ud800key": "ok"},
            "key_surrogate_lo": {"bad\udfffkey": "ok"},
            "val_str_subclass": {"class": _StrSub("operator_attestation")},
            "val_int_subclass": {"leaf_proof_version": _IntSub(1)},
            "val_float_subclass": {"score": _FloatSub(1.5)},
            "val_list_subclass": {"items": _ListSub(["a"])},
            "val_tuple": {"items": ("a", "b")},
            "val_nested_dict_subclass": {"_actor": _DictSub({"type": "human"})},
            "val_nan": {"score": math.nan},
            "val_pos_inf": {"score": math.inf},
            "val_neg_inf": {"score": -math.inf},
            "val_nul": {"evidence": "ok\x00tail"},
            "val_surrogate_hi": {"evidence": "ok\ud800tail"},
            "val_surrogate_lo": {"evidence": "ok\udffftail"},
            "nested_nul": {"override": {"reason": "bad\x00line"}},
            "nested_list_surrogate": {"items": ["ok", "bad\ud800"]},
            "cyclic_dict": cyclic,
        }
        for label, bad in bad_payloads.items():
            with self.subTest(payload=label):
                cur = _StageFakeCursor(session_tenant=T_A)
                with self.assertRaises(ValueError):
                    verification.stage_class_selection(cur, T_A, CARD_A, bad)  # type: ignore[arg-type]
                inserts = [s for s, _ in cur.executed if s.startswith("INSERT")]
                self.assertEqual(inserts, [], f"{label}: must not execute INSERT")

    def test_stage_class_selection_tenancy_first_and_clean_serialization(self):
        # Unset/mismatched session tenant fails BEFORE payload validation
        for session_t, needle in ((None, "app.tenant_id"), (T_B, "session's tenant")):
            cur = _StageFakeCursor(session_tenant=session_t)
            with self.assertRaises(ValueError) as ctx:
                verification.stage_class_selection(cur, T_A, "not-a-card", "not-a-dict")  # type: ignore[arg-type]
            self.assertIn(needle, str(ctx.exception))
            self.assertEqual([s for s, _ in cur.executed], ["SELECT spine.current_tenant()"])

        # Valid payload with leaf_proof_version -> causal clamp True & canonical UUID params
        cur_ok = _StageFakeCursor(session_tenant=T_A)
        payload = {
            "class": "operator_attestation",
            "leaf": "condition.security_hardware",
            "leaf_proof_version": 1,
            "score": 1.0,
            "flag": True,
            "extra": None,
            "tags": ["fictional"],
            "_actor": {"type": "human", "ref": "dean-rivera"},
        }
        row = verification.stage_class_selection(cur_ok, T_A.upper(), f"{{{CARD_A.upper()}}}", payload)
        self.assertEqual(row[0], STAGING_ID)
        insert_sql, insert_params = cur_ok.executed[-1]
        self.assertIn("INSERT INTO spine.event_staging", insert_sql)
        self.assertEqual(insert_params[0], T_A)
        self.assertEqual(insert_params[1], CARD_A)
        self.assertEqual(json.loads(insert_params[2]), payload)
        self.assertEqual(insert_params[3], T_A)
        self.assertEqual(insert_params[4], CARD_A)
        self.assertIs(insert_params[5], True)

        # Valid payload without leaf_proof_version -> causal clamp False
        cur_no_proof = _StageFakeCursor(session_tenant=T_A)
        verification.stage_class_selection(
            cur_no_proof, T_A, CARD_A, {"class": "operator_attestation"}
        )
        self.assertIs(cur_no_proof.executed[-1][1][5], False)


class Issue3451TenancyCanonicalAndScrubbedErrorTest(unittest.TestCase):
    """#3451 [P2]: `tenancy._canonical()` strict PG UUID grammar & scrubbed mismatch `ValueError`."""

    def test_assert_session_tenant_mismatch_scrubs_session_and_raw_tenant_while_keeping_contract(self):
        ansi_probe = "\x1b[31mINJECTED-RAW-TENANT-SENTINEL\x1b[0m"
        for probe in (T_B, ansi_probe, f"urn:uuid:{T_A}", f"uuid:{T_A}", "{{{" + T_A + "}"):
            with self.subTest(probe=repr(probe)):
                cur = _StageFakeCursor(session_tenant=T_A)
                with self.assertRaises(ValueError) as ctx:
                    tenancy.assert_session_tenant(cur, probe)
                msg = str(ctx.exception)
                # Zero disclosure of session tenant UUID or raw untrusted tenant_id
                self.assertNotIn(T_A, msg)
                self.assertNotIn(T_B, msg)
                self.assertNotIn("INJECTED-RAW-TENANT-SENTINEL", msg)
                self.assertNotIn("\x1b", msg)
                self.assertNotIn("urn:uuid:", msg)
                self.assertNotIn("uuid:", msg)
                # Preserves every contract phrase required by app.py and existing suites
                self.assertTrue(msg.startswith("the session's tenant is "))
                self.assertIn("where row-level security binds", msg)
                self.assertIn("different campus", msg)
                self.assertIn("tenant_id", msg)
                self.assertTrue(
                    spine_app._is_tenancy_violation(ctx.exception),
                    f"api.app._is_tenancy_violation() must classify mismatch as 500 fail-closed: {msg!r}",
                )

    def test_canonical_and_assert_session_tenant_reject_pg_invalid_uuid_forms_and_subclasses(self):
        pg_invalid_strings = (
            ("unbalanced_open_braces", "{{{" + T_A + "}"),
            ("unbalanced_close_braces", "{" + T_A + "}}"),
            ("missing_close_brace", "{" + T_A),
            ("missing_open_brace", T_A + "}"),
            ("double_braced", "{{" + T_A + "}}"),
            ("misplaced_hyphens", "0000abcd0000-4000-8000-0000000055a1"),
            ("extra_hyphens", "0000-abcd-0000-4000-8000-0000000055a1"),
            ("uuid_prefix", f"uuid:{T_A}"),
            ("urn_uuid_prefix", f"urn:uuid:{T_A}"),
            ("leading_space", f" {T_A}"),
            ("trailing_newline", f"{T_A}\n"),
        )
        for label, bad in pg_invalid_strings:
            with self.subTest(case=label):
                with self.assertRaises(ValueError) as c_ctx:
                    tenancy._canonical(bad)
                self.assertNotIn(T_A, str(c_ctx.exception))
                self.assertNotIn("urn:uuid:", str(c_ctx.exception))
                self.assertNotIn("uuid:", str(c_ctx.exception))
                cur = _StageFakeCursor(session_tenant=T_A)
                with self.assertRaises(ValueError):
                    tenancy.assert_session_tenant(cur, bad)

        # Subclasses and forged UUID objects raise ValueError in _canonical() and fail assert_session_tenant()
        for label, evil in (
            ("CrossTenantStr", CrossTenantStr(T_B, T_A)),
            ("EvilUUID", EvilUUID(T_B, T_A)),
            ("SpoofedStr", SpoofedStr(T_A)),
            ("forged_uuid_missing_int", _forged_uuid_missing_int()),
            ("forged_uuid_neg_int", _forged_uuid_bad_int(-1)),
            ("forged_uuid_overflow_int", _forged_uuid_bad_int(1 << 128)),
            ("forged_uuid_str_int", _forged_uuid_bad_int("not-an-int")),
            ("int_obj", 42),
            ("none_obj", None),
        ):
            with self.subTest(evil=label):
                with self.assertRaises(ValueError) as c_ctx:
                    tenancy._canonical(evil)
                self.assertNotIn(T_A, str(c_ctx.exception))
                self.assertNotIn(T_B, str(c_ctx.exception))
                cur = _StageFakeCursor(session_tenant=T_A)
                with self.assertRaises(ValueError) as g_ctx:
                    tenancy.assert_session_tenant(cur, evil)  # type: ignore[arg-type]
                self.assertNotIn(T_A, str(g_ctx.exception))
                self.assertNotIn(T_B, str(g_ctx.exception))

    def test_canonical_accepts_all_valid_pg_uuid_forms_and_keeps_not_a_uuid_compat(self):
        for valid in (
            T_A,
            T_A.upper(),
            T_A.replace("-", ""),
            T_A.replace("-", "").upper(),
            f"{{{T_A}}}",
            f"{{{T_A.upper()}}}",
            "{" + T_A.replace("-", "").upper() + "}",
            uuid.UUID(T_A),
        ):
            with self.subTest(valid=repr(valid)):
                canon = tenancy._canonical(valid)
                self.assertIs(type(canon), str)
                self.assertEqual(canon, T_A)
                cur = _StageFakeCursor(session_tenant=uuid.UUID(T_A))
                tenancy.assert_session_tenant(cur, valid)  # type: ignore[arg-type]
        # Preserves test_tenancy_guard.py:321 contract for plain non-UUID str
        self.assertEqual(tenancy._canonical("not-a-uuid"), "not-a-uuid")


class HostileRepr:
    """Adversarial object whose `__repr__`, `__str__`, and `__eq__` all raise RuntimeError."""

    def __repr__(self) -> str:
        raise RuntimeError("HostileRepr.__repr__ must never be invoked")

    def __str__(self) -> str:
        raise RuntimeError("HostileRepr.__str__ must never be invoked")

    def __eq__(self, _other: object) -> bool:
        raise RuntimeError("HostileRepr.__eq__ must never be invoked")


class Round1AttackerFindingsRegressionTest(unittest.TestCase):
    """Fail-first regression witnesses for Brutal Local Attacker Round 1 (P1-1, P1-2, P2-1)."""

    def test_p1_1_hostile_repr_raises_clean_value_error_across_walk_and_verification(self):
        hostile = HostileRepr()

        # 1. walk._advance_to_triaged (card_id and tenant_id)
        conn_w = _WalkFakeConn(session_tenant=T_A)
        with self.assertRaises(ValueError) as ctx_w:
            walk._advance_to_triaged(conn_w, tenant_id=T_A, card_id=hostile)  # type: ignore[arg-type]
        self.assertIn("card_id", str(ctx_w.exception))
        self.assertEqual(conn_w.update_wire_params, [])

        conn_w2 = _WalkFakeConn(session_tenant=T_A)
        with self.assertRaises(ValueError):
            walk._advance_to_triaged(conn_w2, tenant_id=hostile, card_id=CARD_A)  # type: ignore[arg-type]
        self.assertEqual(conn_w2.update_wire_params, [])

        # 2. verification.walk_facts (tenant_id and card_id)
        cur_wf = _StageFakeCursor(session_tenant=T_A)
        with self.assertRaises(ValueError) as ctx_wf_t:
            verification.walk_facts(cur_wf, hostile, CARD_A)  # type: ignore[arg-type]
        self.assertIn("tenant_id", str(ctx_wf_t.exception))
        with self.assertRaises(ValueError) as ctx_wf_c:
            verification.walk_facts(cur_wf, T_A, hostile)  # type: ignore[arg-type]
        self.assertIn("card_id", str(ctx_wf_c.exception))
        self.assertEqual(cur_wf.executed, [])

        # 3. verification.stage_class_selection (tenant_id and card_id)
        cur_sc = _StageFakeCursor(session_tenant=T_A)
        with self.assertRaises(ValueError):
            verification.stage_class_selection(cur_sc, hostile, CARD_A, {"class": "operator_attestation"})  # type: ignore[arg-type]
        with self.assertRaises(ValueError) as ctx_sc_c:
            verification.stage_class_selection(cur_sc, T_A, hostile, {"class": "operator_attestation"})  # type: ignore[arg-type]
        self.assertIn("card_id", str(ctx_sc_c.exception))
        self.assertFalse(any(s.startswith("INSERT") for s, _ in cur_sc.executed))

        # 4. verification.attest_verification (card_id after active non-shield operator check)
        class _AttestFakeCursor:
            def __init__(self):
                self._res = None
                self.executed = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, sql, params=None):
                norm = " ".join(sql.split())
                self.executed.append((norm, params))
                up = norm.upper()
                if norm == "SELECT spine.current_tenant()":
                    self._res = (T_A,)
                elif up == "SHOW TRANSACTION_ISOLATION":
                    self._res = ("read committed",)
                elif "LOCK TABLE SPINE.OPERATOR_ROLES" in up:
                    self._res = None
                elif "FROM SPINE.OPERATORS" in up:
                    self._res = (True,)
                elif "FROM SPINE.OPERATOR_ROLES" in up:
                    self._res = (False,)
                else:
                    raise AssertionError(f"Unexpected SQL: {norm}")

            def fetchone(self):
                return self._res

        class _AttestFakeConn:
            def __init__(self):
                self.cur = _AttestFakeCursor()

            def cursor(self):
                return self.cur

            @contextmanager
            def transaction(self):
                yield

        conn_at = _AttestFakeConn()
        with self.assertRaises(ValueError) as ctx_at:
            verification.attest_verification(
                conn_at,
                tenant_id=T_A,
                card_id=hostile,  # type: ignore[arg-type]
                actor_ref="dean-rivera",
                reason_code="effect_requires_instrumented_or_regulated_test",
                evidence="Fictional test evidence.",
            )
        self.assertIn("card_id", str(ctx_at.exception))

        # Also directly on walk._canonical_uuid & verification._canonical_uuid
        with self.assertRaises(ValueError):
            walk._canonical_uuid(hostile, field="tenant_id")
        with self.assertRaises(ValueError):
            verification._canonical_uuid(hostile, field="tenant_id")

    def test_p1_2_stage_class_selection_rejects_spoofed_leaf_proof_version(self):
        for bad_lpv in (True, False, 1.0, "1", None, 0, 2, {}):
            with self.subTest(leaf_proof_version=repr(bad_lpv)):
                cur = _StageFakeCursor(session_tenant=T_A)
                with self.assertRaises(ValueError) as ctx:
                    verification.stage_class_selection(
                        cur,
                        T_A,
                        CARD_A,
                        {"class": "operator_attestation", "leaf_proof_version": bad_lpv},
                    )
                self.assertIn("leaf_proof_version", str(ctx.exception))
                self.assertFalse(any(s.startswith("INSERT") for s, _ in cur.executed))

        # Exact int 1 succeeds and clamps causal created_at
        cur_ok = _StageFakeCursor(session_tenant=T_A)
        verification.stage_class_selection(
            cur_ok,
            T_A,
            CARD_A,
            {"class": "operator_attestation", "leaf_proof_version": 1},
        )
        self.assertTrue(any(s.startswith("INSERT") for s, _ in cur_ok.executed))
        self.assertIs(cur_ok.executed[-1][1][5], True)

    def test_p2_1_tenancy_canonical_and_else_branch_reject_case_variants_empty_and_invisibles(self):
        bad_strings = (
            ("upper_urn_uuid", f"URN:UUID:{T_A}"),
            ("mixed_urn_uuid", f"Urn:Uuid:{T_A}"),
            ("upper_uuid_prefix", f"UUID:{T_A}"),
            ("upper_urn_prefix", f"URN:{T_A}"),
            ("lower_urn_prefix", f"urn:{T_A}"),
            ("empty_string", ""),
            ("trailing_nul", f"{T_A}\x00"),
            ("leading_zwsp", f"\u200b{T_A}"),
            ("zwsp_only", "\u200b"),
            ("nul_only", "\x00"),
        )
        for label, bad in bad_strings:
            with self.subTest(bad_str=label):
                with self.assertRaises(ValueError) as c_ctx:
                    tenancy._canonical(bad)
                self.assertNotIn(T_A, str(c_ctx.exception))
                cur = _StageFakeCursor(session_tenant=T_A)
                with self.assertRaises(ValueError):
                    tenancy.assert_session_tenant(cur, bad)

        # Degenerate else-branch pairs where both session_tenant and tenant_id are invalid
        for label, bad in (
            ("both_empty", ""),
            ("both_urn_uuid", f"urn:uuid:{T_A}"),
            ("both_upper_urn_uuid", f"URN:UUID:{T_A}"),
            ("both_zwsp", "\u200b"),
            ("both_nul", f"{T_A}\x00"),
        ):
            with self.subTest(degenerate_pair=label):
                cur = _StageFakeCursor(session_tenant=bad)
                with self.assertRaises(ValueError) as ctx:
                    tenancy.assert_session_tenant(cur, bad)
                self.assertTrue(spine_app._is_tenancy_violation(ctx.exception))

        # Positive controls preserved: test_tenancy_guard.py:321 & offline sentinel stubs
        self.assertEqual(tenancy._canonical("not-a-uuid"), "not-a-uuid")
        cur_stub = _StageFakeCursor(session_tenant="tenant-a")
        tenancy.assert_session_tenant(cur_stub, "tenant-a")


if __name__ == "__main__":
    unittest.main()
