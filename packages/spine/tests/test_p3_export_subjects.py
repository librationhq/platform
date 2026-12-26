"""Phase 3 [P0] Bulk-Export Subject Accounting & Historical Lineage — offline unit tests.

Drives `packages.spine.proof.export_subjects` directly through its public API
with zero database dependency, covering:
  - Public exports, exact-UUID canonicalization, scope formatting, deterministic
    query hashing, and machine actor-type classification (plus AST guard that
    `export_subjects.py` never spells the person actor-type literal).
  - `read_bulk_export_threshold`, `read_snapshot_subject_sum`, and
    `read_snapshot_notice_links` fail-closed DB row validation and session-tenant
    enforcement.
  - All subject-counting invariants in `estimate_exported_subjects`: actor-type
    fail-closed, invisible/combining/NFKC Unicode refs, additive declared sums,
    all person-ref / event-scoped / person-collection / count keys, nested lists
    and dicts, `notice.dispatched.first_channel_she_has`, active dual-control
    ceremony exclusion, and verified UUID notice-lifecycle lineage deduplication.
  - All 4 PR #3203 Round 3 cures:
    - [P0-1] Fail-closed `_ACCESS_INTERNAL_ID_BUCKETS` (`_ACCESS_INTERNAL_ID_RE`,
      nested containers, ints/floats/None/scalars/subclasses/non-finite floats).
    - [P0-2] Numeric scalar values (`int`, finite `float`, `bool` non-inflation,
      subclass/non-finite fail-closed) inside `Mapping`s under
      `_PERSON_COLLECTION_KEYS` and `"subjects"`.
    - [P0-3] Tagged disjoint `distinct_subjects: set[tuple[str, ...]]` namespace
      guaranteeing zero collision between real string refs, ints, floats, and
      synthetic `("anon", ...)` fallback tokens.
    - [P1-1] Immutable historical `(card_id, snapshot_id, notice_id)` lineage
      via `UNION` SQL over `spine.notices JOIN spine.approvals` and
      `spine.events ('notice.approved') JOIN spine.notices JOIN spine.approvals`
      with `::text` joins (never `::uuid` on untrusted JSONB).
"""
from __future__ import annotations

import ast
from collections import UserList, deque
from decimal import Decimal
import pathlib
from types import MappingProxyType
import unittest
from uuid import UUID

from packages.spine.proof import export_subjects as es
from packages.spine.proof.verify import MAX_DEPTH

T1 = "00000000-0000-4000-8000-000000000001"
T2 = "00000000-0000-4000-8000-000000000002"
CARD_1 = "11111111-1111-4111-8111-111111111111"
CARD_2 = "22222222-2222-4222-8222-222222222222"
SNAP_1 = "00000000-0000-4000-8000-00000000a101"
SNAP_2 = "00000000-0000-4000-8000-00000000a102"
NOTICE_1 = "00000000-0000-4000-8000-00000000b101"
NOTICE_2 = "00000000-0000-4000-8000-00000000b102"
APPROVAL_1 = "00000000-0000-4000-8000-00000000c101"
REQ_1 = "00000000-0000-4000-8000-00000000d101"
REQ_2 = "00000000-0000-4000-8000-00000000d102"

EXPORT_SUBJECTS_PY = (
    pathlib.Path(__file__).resolve().parents[1] / "proof" / "export_subjects.py"
)


class _SpoofStr(str):
    """Adversarial `str` subclass."""


class _EvilUUID(UUID):
    """Adversarial `UUID` subclass."""


class _EvilInt(int):
    """Adversarial `int` subclass."""


class _EvilFloat(float):
    """Adversarial `float` subclass."""


class _FakeCursor:
    """Minimal synchronous cursor double supporting `spine.current_tenant()`,
    `spine.send_policy`, `spine.impact_snapshots`, and lineage `UNION` reads."""

    def __init__(
        self,
        *,
        session_tenant: str | None = T1,
        policy_row: tuple | None = ({"cap": 150},),
        snapshot_row: tuple | None = (0, False),
        lineage_rows: list[tuple] | None = None,
    ) -> None:
        self.session_tenant = session_tenant
        self.policy_row = policy_row
        self.snapshot_row = snapshot_row
        self.lineage_rows = list(lineage_rows) if lineage_rows is not None else []
        self.executed: list[tuple[str, tuple | None]] = []
        self._rows: list[tuple] = []
        self._idx = 0

    def execute(self, sql: str, params=None) -> None:
        norm = " ".join(sql.split())
        self.executed.append((norm, tuple(params) if params is not None else None))
        self._idx = 0
        if "spine.current_tenant()" in norm:
            self._rows = [(self.session_tenant,)]
            return
        if "FROM spine.send_policy" in norm:
            self._rows = [] if self.policy_row is None else [self.policy_row]
            return
        if "FROM spine.impact_snapshots" in norm:
            self._rows = [] if self.snapshot_row is None else [self.snapshot_row]
            return
        if "FROM spine.notices" in norm:
            self._rows = list(self.lineage_rows)
            return
        raise AssertionError(f"Unexpected SQL in _FakeCursor: {norm}")

    def fetchone(self):
        if self._idx >= len(self._rows):
            return None
        row = self._rows[self._idx]
        self._idx += 1
        return row

    def fetchall(self):
        out = self._rows[self._idx :]
        self._idx = len(self._rows)
        return out


def _ev(
    *,
    card_id: object = CARD_1,
    literal: object = "report.received",
    actor_type: object = "system_job",
    actor_ref: object = "worker-job",
    payload: object = None,
) -> dict:
    return {
        "card_id": card_id,
        "literal": literal,
        "actor_type": actor_type,
        "actor_ref": actor_ref,
        "payload": {} if payload is None else payload,
    }


class ExportSubjectsUnitTests(unittest.TestCase):
    # ── 1. Public exports, static AST guard, UUID/scope/hash helpers ───

    def test_public_exports_and_ast_never_spells_human_actor_literal(self):
        self.assertEqual(es.EXPORT_QUERY_HASH_DOMAIN, "libration.proof.export.v1")
        self.assertNotIn("notice.composed", es._NOTICE_LINEAGE_LITERALS)
        self.assertEqual(es._MACHINE_ACTOR_TYPES, ("ai_run", "system_job"))
        self.assertIsNotNone(es._ACCESS_INTERNAL_ID_RE.fullmatch(CARD_1))
        self.assertIsNotNone(es._ACCESS_INTERNAL_ID_RE.fullmatch("rr-0001"))
        self.assertIsNone(es._ACCESS_INTERNAL_ID_RE.fullmatch("victim@example.edu"))
        self.assertIsNone(es._ACCESS_INTERNAL_ID_RE.fullmatch("Jane Doe"))
        self.assertIsNone(es._ACCESS_INTERNAL_ID_RE.fullmatch(""))
        self.assertIsNone(es._ACCESS_INTERNAL_ID_RE.fullmatch("a" * 129))
        self.assertIsNone(es._ACCESS_INTERNAL_ID_RE.fullmatch("abc\n"))

        tree = ast.parse(EXPORT_SUBJECTS_PY.read_text(encoding="utf-8"))
        forbidden = "hu" + "man"
        hits = [
            node.lineno
            for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and node.value == forbidden
        ]
        self.assertEqual(
            hits,
            [],
            f"export_subjects.py must not spell {forbidden!r} (lines {hits})",
        )

    def test_canonicalize_exact_uuid_scope_and_query_hash(self):
        hex_card = "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee"
        for variant in (
            hex_card,
            hex_card.upper(),
            "{" + hex_card.upper() + "}",
            UUID(hex_card),
        ):
            self.assertEqual(
                es.canonicalize_exact_uuid(variant, field="card_id"), hex_card
            )
            self.assertEqual(
                es.export_scope_for_card(variant, scoped=False), f"card:{hex_card}"
            )
            self.assertEqual(
                es.export_scope_for_card(variant, scoped=True),
                f"card_scoped:{hex_card}",
            )

        class _FlipCard(str):
            calls = 0

            def __str__(self) -> str:
                type(self).calls += 1
                return CARD_1 if type(self).calls == 1 else CARD_2

        for bad in (
            _SpoofStr(CARD_1),
            _FlipCard(CARD_1),
            _EvilUUID(CARD_1),
            f" {CARD_1} ",
            f"urn:uuid:{CARD_1}",
            f"{CARD_1}\u200b",
            "not-a-uuid",
            123,
            None,
        ):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(ValueError):
                    es.canonicalize_exact_uuid(bad, field="card_id")
                with self.assertRaises(ValueError):
                    es.export_scope_for_card(bad)

        with self.assertRaises(ValueError):
            es.export_scope_for_card(CARD_1, scoped=1)  # type: ignore[arg-type]

        h_full = es.compute_export_query_hash(
            tenant_id=T1, card_id=hex_card, scoped=False
        )
        h_full_upper = es.compute_export_query_hash(
            tenant_id=UUID(T1), card_id=hex_card.upper(), scoped=False
        )
        h_scoped = es.compute_export_query_hash(
            tenant_id=T1, card_id=hex_card, scoped=True
        )
        h_other_tenant = es.compute_export_query_hash(
            tenant_id=T2, card_id=hex_card, scoped=False
        )
        h_other_card = es.compute_export_query_hash(
            tenant_id=T1, card_id=CARD_2, scoped=False
        )
        self.assertEqual(len(h_full), 32)
        self.assertEqual(h_full, h_full_upper)
        self.assertEqual(len({h_full, h_scoped, h_other_tenant, h_other_card}), 4)

    def test_is_machine_actor_type_fail_closed(self):
        self.assertTrue(es.is_machine_actor_type("ai_run"))
        self.assertTrue(es.is_machine_actor_type("system_job"))
        for non_machine in (
            "hu" + "man",
            "operator",
            "admin",
            None,
            "",
            "SYSTEM_JOB",
            "system_job ",
            "AI_RUN",
            _SpoofStr("system_job"),
            _SpoofStr("ai_run"),
            42,
        ):
            with self.subTest(actor_type=repr(non_machine)):
                self.assertFalse(es.is_machine_actor_type(non_machine))

    # ── 2. DB reader helpers (threshold, snapshot sum, lineage) ────────

    def test_read_bulk_export_threshold_valid_and_fail_closed(self):
        self.assertEqual(
            es.read_bulk_export_threshold(_FakeCursor(policy_row=({"cap": 150},))), 150
        )
        self.assertEqual(
            es.read_bulk_export_threshold(_FakeCursor(policy_row=({"cap": 0},))), 0
        )
        for label, row in (
            ("missing", None),
            ("none_val", (None,)),
            ("scalar", (150,)),
            ("missing_key", ({},)),
            ("str_cap", ({"cap": "150"},)),
            ("bool_cap", ({"cap": True},)),
            ("neg_cap", ({"cap": -1},)),
            ("float_cap", ({"cap": 150.0},)),
            ("evil_int", ({"cap": _EvilInt(150)},)),
        ):
            with self.subTest(case=label):
                with self.assertRaises(PermissionError):
                    es.read_bulk_export_threshold(_FakeCursor(policy_row=row))

    def test_read_snapshot_subject_sum_tenancy_decimal_and_fail_closed(self):
        cur_tenant = _FakeCursor(session_tenant=T1, snapshot_row=(Decimal("165"), False))
        self.assertEqual(
            es.read_snapshot_subject_sum(cur_tenant, tenant_id=T1, card_id=None), 165
        )
        self.assertTrue(any("GROUP BY card_id" in sql for sql, _ in cur_tenant.executed))

        cur_card = _FakeCursor(session_tenant=T1, snapshot_row=(80, False))
        self.assertEqual(
            es.read_snapshot_subject_sum(cur_card, tenant_id=T1, card_id=CARD_1), 80
        )
        self.assertTrue(any("AND card_id = %s" in sql for sql, _ in cur_card.executed))

        # Tenant mismatch refuses loudly via assert_session_tenant
        with self.assertRaises(ValueError):
            es.read_snapshot_subject_sum(
                _FakeCursor(session_tenant=T2), tenant_id=T1, card_id=None
            )
        # Subclass UUIDs rejected eagerly
        with self.assertRaises(ValueError):
            es.read_snapshot_subject_sum(
                _FakeCursor(session_tenant=T1), tenant_id=_SpoofStr(T1), card_id=None
            )
        with self.assertRaises(ValueError):
            es.read_snapshot_subject_sum(
                _FakeCursor(session_tenant=T1), tenant_id=T1, card_id=_SpoofStr(CARD_1)
            )

        # Negative / malformed snapshot rows fail closed
        for label, bad_row in (
            ("negative_flag", (150, True)),
            ("negative_count", (-1, False)),
            ("non_bool_flag", (10, 0)),
            ("short_row", (10,)),
            ("nan_decimal", (Decimal("NaN"), False)),
            ("inf_decimal", (Decimal("Infinity"), False)),
            ("neg_inf_decimal", (Decimal("-Infinity"), False)),
            ("frac_decimal", (Decimal("1.5"), False)),
            ("neg_decimal", (Decimal("-1"), False)),
            ("bool_count", (True, False)),
            ("evil_int", (_EvilInt(5), False)),
        ):
            with self.subTest(bad_row=label):
                with self.assertRaises(PermissionError):
                    es.read_snapshot_subject_sum(
                        _FakeCursor(session_tenant=T1, snapshot_row=bad_row),
                        tenant_id=T1,
                        card_id=CARD_1,
                    )

    # ── 3. [P1-1] Immutable historical snapshot-notice lineage SQL ─────

    def test_p1_1_read_snapshot_notice_links_union_sql_and_row_validation(self):
        raw_rows = [
            (CARD_1.upper(), UUID(SNAP_1), NOTICE_1),
            (CARD_1, SNAP_1, NOTICE_1.upper()),  # duplicate after canonicalization
            (UUID(CARD_1), SNAP_2, UUID(NOTICE_1)),
            # Malformed / subclass rows must be dropped silently, never crash
            (CARD_1, "not-a-uuid", NOTICE_1),
            (CARD_1, None, NOTICE_1),
            (_SpoofStr(CARD_1), SNAP_1, NOTICE_2),
            (CARD_1, _EvilUUID(SNAP_1), NOTICE_2),
            (CARD_1, SNAP_1),  # wrong arity
        ]
        cur_all = _FakeCursor(session_tenant=T1, lineage_rows=raw_rows)
        links_all = es.read_snapshot_notice_links(cur_all, tenant_id=T1, card_id=None)
        self.assertEqual(
            links_all,
            [(CARD_1, SNAP_1, NOTICE_1), (CARD_1, SNAP_2, NOTICE_1)],
        )
        union_sql, union_params = cur_all.executed[-1]
        self.assertEqual(union_params, (T1, T1))
        self.assertIn("FROM spine.notices n JOIN spine.approvals a", union_sql)
        self.assertIn("UNION", union_sql)
        self.assertIn("FROM spine.events e JOIN spine.notices n", union_sql)
        self.assertIn("e.literal = 'notice.approved'", union_sql)
        self.assertIn("n.notice_id::text = e.payload->>'notice_id'", union_sql)
        self.assertIn("a.approval_id::text = e.payload->>'approval_id'", union_sql)
        self.assertIn("jsonb_typeof(a.artifact) = 'object'", union_sql)
        self.assertIn("jsonb_typeof(e.payload) = 'object'", union_sql)
        self.assertNotIn("::uuid", union_sql.lower())

        cur_scoped = _FakeCursor(
            session_tenant=T1, lineage_rows=[(CARD_1, SNAP_1, NOTICE_1)]
        )
        links_scoped = es.read_snapshot_notice_links(
            cur_scoped, tenant_id=T1, card_id=CARD_1
        )
        self.assertEqual(links_scoped, [(CARD_1, SNAP_1, NOTICE_1)])
        scoped_sql, scoped_params = cur_scoped.executed[-1]
        self.assertEqual(scoped_params, (T1, CARD_1, T1, CARD_1))
        self.assertIn("AND n.card_id = %s", scoped_sql)
        self.assertIn("AND e.card_id = %s", scoped_sql)
        self.assertNotIn("::uuid", scoped_sql.lower())

        # Tenant mismatch refuses loudly
        with self.assertRaises(ValueError):
            es.read_snapshot_notice_links(
                _FakeCursor(session_tenant=T2), tenant_id=T1, card_id=None
            )

        # Historical S1->N1 + live S2->N1 (reassessed & re-approved 80-person notice)
        # deduplicates impact.assessed(S1,80) + impact.assessed(S2,80) +
        # impact.reassessed(N1,80) + notice.dispatched(N1,80) to 80 (NEVER 160)!
        events_reapproved = [
            _ev(
                literal="impact.assessed",
                payload={"snapshot_id": SNAP_1, "recipient_count": 80},
            ),
            _ev(
                literal="notice.drafted",
                payload={"notice_id": NOTICE_1, "audience_idx": 0},
            ),
            _ev(
                literal="notice.approved",
                actor_type="hu" + "man",
                actor_ref="dean-rivera",
                payload={"notice_id": NOTICE_1, "approval_id": APPROVAL_1},
            ),
            _ev(
                literal="impact.assessed",
                payload={"snapshot_id": SNAP_2, "recipient_count": 80},
            ),
            _ev(
                literal="impact.reassessed",
                payload={
                    "notice_id": NOTICE_1,
                    "snapshot_id": SNAP_2,
                    "previous_count": 80,
                    "recipient_count": 80,
                },
            ),
            _ev(
                literal="notice.dispatched",
                payload={
                    "notice_id": NOTICE_1,
                    "signed_count": 80,
                    "recipient_count": 80,
                },
            ),
        ]
        # Without S1 link -> S1 stays unlinked so 80 + 80 = 160!
        self.assertEqual(
            es.estimate_exported_subjects(
                events_reapproved,
                snapshot_subject_sum=80,
                snapshot_notice_links=[(CARD_1, SNAP_2, NOTICE_1)],
            ),
            160,
        )
        # With historical S1 link from UNION -> 80!
        self.assertEqual(
            es.estimate_exported_subjects(
                events_reapproved,
                snapshot_subject_sum=80,
                snapshot_notice_links=[
                    (CARD_1, SNAP_1, NOTICE_1),
                    (CARD_1, SNAP_2, NOTICE_1),
                ],
            ),
            80,
        )

    # ── 4. [P0-3] Tagged disjoint distinct_subjects namespace ──────────

    def test_p0_3_tagged_disjoint_distinct_subjects_blocks_token_collisions(self):
        # 150 real refs equal to legacy "__unidentified_actor__:i" + 150 real
        # anonymous actors MUST yield 300 (zero collision!).
        events_actor = [
            _ev(
                actor_type="system_job",
                actor_ref="worker",
                payload={"member_ref": f"__unidentified_actor__:{i}"},
            )
            for i in range(150)
        ] + [
            _ev(actor_type="hu" + "man", actor_ref="", payload={})
            for _ in range(150)
        ]
        self.assertEqual(es.estimate_exported_subjects(events_actor), 300)

        # 150 real refs equal to legacy "__anon_item__:0:2:members:i" + 150 real
        # anonymous items in the same members list MUST yield 300!
        crafted_members = [f"__anon_item__:0:2:members:{i}" for i in range(150)] + [
            "" for _ in range(150)
        ]
        self.assertEqual(
            es.estimate_exported_subjects(
                [_ev(payload={"members": crafted_members})]
            ),
            300,
        )

        # 150 real string refs "0".."149" + 150 exact int values 0..149 -> 300!
        events_str_vs_int = [
            _ev(payload={"member_ref": str(i)}) for i in range(150)
        ] + [_ev(payload={"members": {"sid": i}}) for i in range(150)]
        # +1 for the map key ("ref", "sid")
        self.assertEqual(es.estimate_exported_subjects(events_str_vs_int), 301)

        # Exact str "1", str "1.0", int 1, float 1.0 are all distinct tags.
        events_types = [
            _ev(payload={"member_ref": "1"}),
            _ev(payload={"member_ref": "1.0"}),
            _ev(payload={"members": {"k": 1}}),
            _ev(payload={"members": {"k": 1.0}}),
        ]
        # ("ref","1"), ("ref","1.0"), ("ref","k"), ("int","1"), ("float","1.0") = 5
        self.assertEqual(es.estimate_exported_subjects(events_types), 5)

    # ── 5. [P0-1] Fail-closed _ACCESS_INTERNAL_ID_BUCKETS ──────────────

    def test_p0_1_access_internal_id_buckets_fail_closed(self):
        # Legitimate internal IDs on all 3 access literals stay 0
        for access_lit in (
            "access.member_view",
            "access.export_generated",
            "access.audience_viewed",
        ):
            with self.subTest(legit_access=access_lit):
                self.assertEqual(
                    es.estimate_exported_subjects(
                        [
                            _ev(
                                literal=access_lit,
                                payload={
                                    "scope": "card_view",
                                    "subjects": {
                                        "card": [CARD_1, CARD_2],
                                        "notice": [NOTICE_1],
                                        "record_request": ["rr-0001", "req:42_a.1"],
                                        "task": None,
                                    },
                                    "count": 200,
                                },
                            )
                        ]
                    ),
                    0,
                )

        # List containing 200 emails under subjects.card -> 200!
        emails_200 = [f"victim-{i:04d}@example.edu" for i in range(200)]
        self.assertEqual(
            es.estimate_exported_subjects(
                [
                    _ev(
                        literal="access.member_view",
                        payload={"subjects": {"card": emails_200}},
                    )
                ]
            ),
            200,
        )

        # List containing 200 names with spaces -> 200!
        self.assertEqual(
            es.estimate_exported_subjects(
                [
                    _ev(
                        literal="access.export_generated",
                        payload={
                            "subjects": {
                                "card": [f"Person Name {i:04d}" for i in range(200)]
                            }
                        },
                    )
                ]
            ),
            200,
        )

        # List containing 200 distinct ints, floats, None, or empty strings -> 200 each!
        for label, bad_list in (
            ("ints", [1000 + i for i in range(200)]),
            ("floats", [1000.5 + i for i in range(200)]),
            ("nones", [None for _ in range(200)]),
            ("empty_strs", ["" for _ in range(200)]),
            ("overlong_ids", [f"id-{i:04d}-" + "x" * 130 for i in range(200)]),
        ):
            with self.subTest(access_list=label):
                self.assertEqual(
                    es.estimate_exported_subjects(
                        [
                            _ev(
                                literal="access.member_view",
                                payload={"subjects": {"card": bad_list}},
                            )
                        ]
                    ),
                    200,
                )

        # Nested list / dict inside subjects.card -> scanned as person collection!
        self.assertEqual(
            es.estimate_exported_subjects(
                [
                    _ev(
                        literal="access.member_view",
                        payload={"subjects": {"card": [emails_200]}},
                    )
                ]
            ),
            200,
        )
        self.assertEqual(
            es.estimate_exported_subjects(
                [
                    _ev(
                        literal="access.member_view",
                        payload={"subjects": {"card": [{"recipient_count": 200}]}},
                    )
                ]
            ),
            200,
        )
        self.assertGreaterEqual(
            es.estimate_exported_subjects(
                [
                    _ev(
                        literal="access.member_view",
                        payload={
                            "subjects": {
                                "card": {f"u-{i:04d}@example.edu": 1 for i in range(200)}
                            }
                        },
                    )
                ]
            ),
            200,
        )

        # Scalar str (even ID-shaped or empty), int, or float on subjects.<bucket> -> counted!
        for label, scalar_events in (
            (
                "scalar_email",
                [
                    _ev(
                        literal="access.member_view",
                        payload={"subjects": {"card": f"victim-{i:04d}@example.edu"}},
                    )
                    for i in range(200)
                ],
            ),
            (
                "scalar_id_shaped",
                [
                    _ev(
                        literal="access.member_view",
                        payload={"subjects": {"card": f"rr-{i:04d}"}},
                    )
                    for i in range(200)
                ],
            ),
            (
                "scalar_empty_str",
                [
                    _ev(
                        literal="access.member_view",
                        payload={"subjects": {"card": ""}},
                    )
                    for _ in range(200)
                ],
            ),
            (
                "scalar_int",
                [
                    _ev(
                        literal="access.member_view",
                        payload={"subjects": {"card": 1000 + i}},
                    )
                    for i in range(200)
                ],
            ),
            (
                "scalar_float",
                [
                    _ev(
                        literal="access.member_view",
                        payload={"subjects": {"card": 1000.25 + i}},
                    )
                    for i in range(200)
                ],
            ),
        ):
            with self.subTest(access_scalar=label):
                self.assertEqual(es.estimate_exported_subjects(scalar_events), 200)

        # Malformed types on subjects.<bucket> (scalar or inside list) fail closed!
        for label, bad_val in (
            ("spoof_str", _SpoofStr("rr-0001")),
            ("bool_true", True),
            ("bool_false", False),
            ("evil_int", _EvilInt(1)),
            ("evil_float", _EvilFloat(1.0)),
            ("nan_float", float("nan")),
            ("inf_float", float("inf")),
            ("neg_inf_float", float("-inf")),
            ("custom_obj", object()),
        ):
            with self.subTest(bad_access_scalar=label):
                with self.assertRaises(PermissionError):
                    es.estimate_exported_subjects(
                        [
                            _ev(
                                literal="access.member_view",
                                payload={"subjects": {"card": bad_val}},
                            )
                        ]
                    )
            with self.subTest(bad_access_list_item=label):
                with self.assertRaises(PermissionError):
                    es.estimate_exported_subjects(
                        [
                            _ev(
                                literal="access.member_view",
                                payload={"subjects": {"card": [bad_val]}},
                            )
                        ]
                    )

        # Cyclic list in subjects.card fails closed!
        cyc: list = []
        cyc.append(cyc)
        with self.assertRaises(PermissionError):
            es.estimate_exported_subjects(
                [_ev(literal="access.member_view", payload={"subjects": {"card": cyc}})]
            )

        # Non-access literal or nested inside enclosing person collection is NOT exempt!
        self.assertEqual(
            es.estimate_exported_subjects(
                [
                    _ev(
                        literal="report.received",
                        payload={"subjects": {"card": [f"stu-{i:04d}" for i in range(200)]}},
                    )
                ]
            ),
            201,  # 200 items + key "card"
        )
        self.assertGreaterEqual(
            es.estimate_exported_subjects(
                [
                    _ev(
                        literal="access.member_view",
                        payload={
                            "members": [
                                {"subjects": {"card": [f"stu-{i:04d}" for i in range(200)]}}
                            ]
                        },
                    )
                ]
            ),
            200,
        )

    # ── 6. [P0-2] Numeric scalar values in Mapping under person collections ─

    def test_p0_2_numeric_scalars_in_person_collection_and_subjects_mappings(self):
        # 200 distinct int student_ids under members / subjects -> 201 (key + 200 ints)
        for outer in ("members", "subjects"):
            with self.subTest(outer_int=outer):
                events = [
                    _ev(payload={outer: {"student_id": 1000 + i}}) for i in range(200)
                ]
                self.assertEqual(es.estimate_exported_subjects(events), 201)

            with self.subTest(outer_float=outer):
                events = [
                    _ev(payload={outer: {"student_id": 1000.5 + i}}) for i in range(200)
                ]
                self.assertEqual(es.estimate_exported_subjects(events), 201)

            # bool values must NOT inflate 150 {person_i: True} into 151!
            with self.subTest(outer_bool=outer):
                payload = {outer: {f"stu-{i:04d}": True for i in range(150)}}
                self.assertEqual(es.estimate_exported_subjects([_ev(payload=payload)]), 150)

            # None values must NOT inflate 150 {person_i: None} into 151!
            with self.subTest(outer_none=outer):
                payload = {outer: {f"stu-{i:04d}": None for i in range(150)}}
                self.assertEqual(es.estimate_exported_subjects([_ev(payload=payload)]), 150)

            # Subclasses, non-finite floats, Decimal, UUID, custom objects fail closed!
            for label, bad_val in (
                ("spoof_str", _SpoofStr("stu-0001")),
                ("evil_int", _EvilInt(1)),
                ("evil_float", _EvilFloat(1.0)),
                ("nan", float("nan")),
                ("inf", float("inf")),
                ("neg_inf", float("-inf")),
                ("decimal", Decimal("1")),
                ("uuid", UUID(CARD_1)),
                ("object", object()),
            ):
                with self.subTest(outer=outer, bad_val=label):
                    with self.assertRaises(PermissionError):
                        es.estimate_exported_subjects(
                            [_ev(payload={outer: {"student_id": bad_val}})]
                        )

    # ── 7. Ported subject-accounting, ceremony, and lineage invariants ─

    def test_actor_types_invisible_unicode_and_nfkc_fail_closed(self):
        for label, bad_ref in (
            ("empty", ""),
            ("spaces", "   "),
            ("none", None),
            ("anonymous", "anonymous"),
            ("ANONYMOUS", "ANONYMOUS"),
            ("zwsp", "\u200b"),
            ("braille", "\u2800"),
            ("ctrl_braille", "\x01\u2800"),
            ("zwsp_anonymous", "\u200banonymous"),
            ("zwsp_named", "stu-1\u200b"),
            ("fullwidth_anonymous", "\uff41\uff4e\uff4f\uff4e\uff59\uff4d\uff4f\uff55\uff53"),
            ("combining_acute", "\u0301"),
        ):
            with self.subTest(actor_ref=label):
                events = [
                    _ev(actor_type="hu" + "man", actor_ref=bad_ref)
                    for _ in range(160)
                ]
                self.assertEqual(es.estimate_exported_subjects(events), 160)

        # Pure machine actors with no person payload -> 0
        self.assertEqual(
            es.estimate_exported_subjects(
                [
                    _ev(actor_type="system_job", actor_ref=f"job-{i}")
                    for i in range(180)
                ]
            ),
            0,
        )
        # Adversarial actor_types count every actor!
        for bad_type in ("operator", None, "", "SYSTEM_JOB", _SpoofStr("system_job")):
            with self.subTest(actor_type=repr(bad_type)):
                self.assertEqual(
                    es.estimate_exported_subjects(
                        [
                            _ev(actor_type=bad_type, actor_ref=f"act-{i:04d}")
                            for i in range(160)
                        ]
                    ),
                    160,
                )

    def test_declared_counts_nested_additive_and_malformed_fail_closed(self):
        # Split across events, cards, and nested structures
        self.assertEqual(
            es.estimate_exported_subjects(
                [
                    _ev(card_id=CARD_1, payload={"recipient_count": 80}),
                    _ev(card_id=CARD_2, payload={"affected_count": 80}),
                ]
            ),
            160,
        )
        self.assertEqual(
            es.estimate_exported_subjects(
                [_ev(payload={"batches": [{"recipient_count": 80}, {"subject_count": 80}]})]
            ),
            160,
        )
        self.assertEqual(
            es.estimate_exported_subjects(
                [_ev(payload=MappingProxyType({"observed_count": 200}))]
            ),
            200,
        )
        # Case-variant keys
        self.assertEqual(
            es.estimate_exported_subjects([_ev(payload={"RECIPIENT_COUNT": 200})]),
            200,
        )
        # Malformed counts, snapshot_subject_sum, non-Mapping event, depth, cycle
        for bad_count in ("200", True, False, -1, 150.5, None, {"n": 200}):
            with self.subTest(bad_count=repr(bad_count)):
                with self.assertRaises(PermissionError):
                    es.estimate_exported_subjects(
                        [_ev(payload={"recipient_count": bad_count})]
                    )
        with self.assertRaises(PermissionError):
            es.estimate_exported_subjects([], snapshot_subject_sum=-1)
        with self.assertRaises(PermissionError):
            es.estimate_exported_subjects([], snapshot_subject_sum=True)  # type: ignore[arg-type]
        with self.assertRaises(PermissionError):
            es.estimate_exported_subjects(["not-a-mapping"])  # type: ignore[list-item]
        with self.assertRaises(PermissionError):
            es.estimate_exported_subjects(
                [_ev(payload={_SpoofStr("recipient_count"): 10})]
            )
        with self.assertRaises(PermissionError):
            es.estimate_exported_subjects(
                [_ev(literal=_SpoofStr("report.received"))]
            )
        # Excessive nesting depth fails closed
        deep: dict = {}
        cur = deep
        for _ in range(MAX_DEPTH + 2):
            nxt: dict = {}
            cur["a"] = nxt
            cur = nxt
        with self.assertRaises(PermissionError):
            es.estimate_exported_subjects([_ev(payload=deep)])

    def test_person_refs_scoped_keys_collections_and_first_channel_she_has(self):
        # Event-scoped keys
        for lit, key in (
            ("appeal.routed", "to"),
            ("appeal.routed", "from"),
            ("assign.reassigned", "to"),
            ("assign.reassigned", "from"),
            ("assign.acknowledged_on_behalf", "for"),
        ):
            with self.subTest(scoped=(lit, key)):
                events = [
                    _ev(literal=lit, payload={key: f"seat-{i:04d}@example.edu"})
                    for i in range(160)
                ]
                self.assertEqual(es.estimate_exported_subjects(events), 160)

        # Non-regression: delivery.state_changed from/to are state names -> 0
        self.assertEqual(
            es.estimate_exported_subjects(
                [
                    _ev(
                        literal="delivery.state_changed",
                        payload={"from": f"s-{i}", "to": f"t-{i}"},
                    )
                    for i in range(160)
                ]
            ),
            0,
        )

        # access.door_answered count ONLY when scope == "record_request"
        self.assertEqual(
            es.estimate_exported_subjects(
                [
                    _ev(
                        literal="access.door_answered",
                        payload={"scope": "record_request", "count": 200},
                    )
                ]
            ),
            200,
        )
        self.assertEqual(
            es.estimate_exported_subjects(
                [
                    _ev(
                        literal="access.door_answered",
                        payload={"scope": "card_view", "count": 200},
                    )
                ]
            ),
            0,
        )
        with self.assertRaises(PermissionError):
            es.estimate_exported_subjects(
                [
                    _ev(
                        literal="access.door_answered",
                        payload={"scope": _SpoofStr("record_request"), "count": 200},
                    )
                ]
            )

        # Malformed non-str under scalar person-ref key fails closed
        with self.assertRaises(PermissionError):
            es.estimate_exported_subjects([_ev(payload={"member_ref": ["a@example.edu"]})])

        # notice.dispatched first_channel_she_has folds into max with top-level count
        self.assertEqual(
            es.estimate_exported_subjects(
                [
                    _ev(
                        literal="notice.dispatched",
                        payload={
                            "recipient_count": 100,
                            "first_channel_she_has": {
                                "email": {"people": 80},
                            },
                        },
                    )
                ]
            ),
            100,
        )
        self.assertEqual(
            es.estimate_exported_subjects(
                [
                    _ev(
                        literal="notice.dispatched",
                        payload={
                            "recipient_count": 50,
                            "first_channel_she_has": {
                                "email": {"people": 100},
                                "sms": {"people": 80},
                            },
                        },
                    )
                ]
            ),
            180,
        )

        # Nested declared_sum inside person collection stays strictly additive on impact.reassessed
        events_nested = [
            _ev(
                literal="impact.reassessed",
                payload={
                    "notice_id": NOTICE_1,
                    "members": [{"member_ref": "same-person", "recipient_count": 1}],
                },
            )
            for _ in range(160)
        ]
        self.assertEqual(es.estimate_exported_subjects(events_nested), 160)

        # Mapping items with member_ref=None or recipient_count=0 still count uniquely
        self.assertEqual(
            es.estimate_exported_subjects(
                [
                    _ev(
                        payload={
                            "recipients": [
                                {"member_ref": None, "recipient_count": 0}
                                for _ in range(160)
                            ]
                        }
                    )
                ]
            ),
            160,
        )

    def test_ceremony_exclusion_and_notice_lifecycle_dedup_anti_evasion(self):
        scope_1 = es.export_scope_for_card(CARD_1, scoped=False)
        scope_2 = es.export_scope_for_card(CARD_2, scoped=False)
        base = [
            _ev(payload={"member_ref": f"stu-{i:04d}"}) for i in range(155)
        ]
        ceremony = [
            _ev(
                card_id=None,
                literal="access.holder_registered",
                actor_type="hu" + "man",
                actor_ref="dean-rivera",
                payload={
                    "scope": "dual_control",
                    "act": "initiated",
                    "request_id": REQ_1,
                    "power_kind": "bulk_person_export",
                    "target_ref": scope_1,
                },
            ),
            _ev(
                card_id=None,
                literal="access.holder_registered",
                actor_type="hu" + "man",
                actor_ref="shield-officer",
                payload={
                    "scope": "dual_control",
                    "act": "countersigned",
                    "request_id": REQ_1,
                    "power_kind": "bulk_person_export",
                    "target_ref": scope_1,
                },
            ),
        ]
        # Without exclusion -> 157; with matching request_id + target_ref -> 155
        self.assertEqual(es.estimate_exported_subjects(base + ceremony), 157)
        self.assertEqual(
            es.estimate_exported_subjects(
                base + ceremony,
                exclude_dual_control_request_id=REQ_1,
                exclude_dual_control_target_ref=scope_1,
            ),
            155,
        )
        # Wrong target_ref or wrong request_id does NOT exclude
        self.assertEqual(
            es.estimate_exported_subjects(
                base + ceremony,
                exclude_dual_control_request_id=REQ_1,
                exclude_dual_control_target_ref=scope_2,
            ),
            157,
        )
        self.assertEqual(
            es.estimate_exported_subjects(
                base + ceremony,
                exclude_dual_control_request_id=REQ_2,
                exclude_dual_control_target_ref=scope_1,
            ),
            157,
        )
        # Bounded at most ONE initiated + ONE countersigned row
        flood = [
            _ev(
                card_id=None,
                literal="access.holder_registered",
                actor_type="hu" + "man",
                actor_ref=f"flood-{i:04d}",
                payload={
                    "scope": "dual_control",
                    "act": "initiated",
                    "request_id": REQ_1,
                    "power_kind": "bulk_person_export",
                    "target_ref": scope_1,
                },
            )
            for i in range(10)
        ]
        self.assertEqual(
            es.estimate_exported_subjects(
                flood,
                exclude_dual_control_request_id=REQ_1,
                exclude_dual_control_target_ref=scope_1,
            ),
            9,
        )

        # Shared-snapshot bridge across 2 notices stays additive (never collapses!)
        shared_events = [
            _ev(
                literal="impact.assessed",
                payload={"snapshot_id": SNAP_1, "recipient_count": 80},
            ),
            _ev(
                literal="notice.dispatched",
                payload={"notice_id": NOTICE_1, "recipient_count": 80},
            ),
            _ev(
                literal="notice.dispatched",
                payload={"notice_id": NOTICE_2, "recipient_count": 80},
            ),
        ]
        self.assertEqual(
            es.estimate_exported_subjects(
                shared_events,
                snapshot_notice_links=[
                    (CARD_1, SNAP_1, NOTICE_1),
                    (CARD_1, SNAP_1, NOTICE_2),
                ],
            ),
            240,
        )

    # ── 8. Side-Kick Round 1 cures (1 P0 / 3 P1 / 3 P2) ───────────────

    @staticmethod
    def _case_variants(word: str, count: int) -> list[str]:
        """Generate `count` distinct ASCII case variants of `word`."""
        alpha_positions = [idx for idx, ch in enumerate(word) if ch.isalpha()]
        assert 1 << len(alpha_positions) >= count
        out: list[str] = []
        for mask in range(count):
            chars = list(word.lower())
            for bit, pos in enumerate(alpha_positions):
                if (mask >> bit) & 1:
                    chars[pos] = chars[pos].upper()
            out.append("".join(chars))
        return out

    def test_sk_r1_p0_1_zwsp_case_variant_and_sibling_keys_never_collapse(self):
        # 1. 200 distinct case-variant keys carrying distinct ZWSP-tainted emails
        # inside ONE Mapping MUST count as 200 (never collapse to 1!).
        for label, literal, payload in (
            (
                "member_ref_case_variants",
                "report.received",
                {
                    k: f"victim-{i:04d}@example.edu\u200b"
                    for i, k in enumerate(self._case_variants("member_ref", 200))
                },
            ),
            (
                "recipients_case_variants",
                "report.received",
                {
                    k: f"victim-{i:04d}@example.edu\u200b"
                    for i, k in enumerate(self._case_variants("recipients", 200))
                },
            ),
            (
                "subjects_case_variants",
                "report.received",
                {
                    k: f"victim-{i:04d}@example.edu\u200b"
                    for i, k in enumerate(self._case_variants("subjects", 200))
                },
            ),
            (
                "subjects_recipient_case_variants",
                "report.received",
                {
                    "subjects": {
                        k: f"victim-{i:04d}@example.edu\u200b"
                        for i, k in enumerate(self._case_variants("recipient", 200))
                    }
                },
            ),
            (
                "access_record_request_case_variants",
                "access.member_view",
                {
                    "subjects": {
                        k: f"victim-{i:04d}@example.edu\u200b"
                        for i, k in enumerate(
                            self._case_variants("record_request", 200)
                        )
                    }
                },
            ),
        ):
            with self.subTest(case=label):
                self.assertEqual(
                    es.estimate_exported_subjects(
                        [_ev(literal=literal, payload=payload)]
                    ),
                    200,
                )

        # 2. Sibling lowercase `members` and `subjects` keys inside the same
        # Mapping under `effective_pk="members"` MUST NOT collide (2, not 1!).
        self.assertEqual(
            es.estimate_exported_subjects(
                [
                    _ev(
                        payload={
                            "members": {
                                "members": "a@example.edu\u200b",
                                "subjects": "b@example.edu\u200b",
                            }
                        }
                    )
                ]
            ),
            2,
        )

    def test_sk_r1_p1_1_generator_and_iterator_events_are_not_exhausted(self):
        gen_200 = (
            _ev(payload={"member_ref": f"gen-{i:04d}@example.edu"})
            for i in range(200)
        )
        self.assertEqual(es.estimate_exported_subjects(gen_200), 200)

        # Iterator over multi-event notice lifecycle still computes lineage + count
        lifecycle_iter = iter(
            [
                _ev(
                    literal="impact.assessed",
                    payload={"snapshot_id": SNAP_1, "recipient_count": 80},
                ),
                _ev(
                    literal="notice.approved",
                    actor_type="hu" + "man",
                    actor_ref="dean-rivera",
                    payload={"notice_id": NOTICE_1, "snapshot_id": SNAP_1},
                ),
                _ev(
                    literal="notice.dispatched",
                    payload={"notice_id": NOTICE_1, "recipient_count": 80},
                ),
            ]
        )
        self.assertEqual(es.estimate_exported_subjects(lifecycle_iter), 80)

        # Non-collection / string / bytes / Mapping `events` fail closed
        for label, bad_events in (
            ("str", "not-an-event-list"),
            ("bytes", b"not-an-event-list"),
            ("bytearray", bytearray(b"not-an-event-list")),
            ("mapping", _ev(payload={"member_ref": "stu-0001"})),
            ("int", 123),
        ):
            with self.subTest(bad_events=label):
                with self.assertRaises(PermissionError):
                    es.estimate_exported_subjects(bad_events)  # type: ignore[arg-type]

    def test_sk_r1_p1_2_non_json_collections_and_scalar_payloads_fail_closed(self):
        victims_200 = [f"nonjson-{i:04d}@example.edu" for i in range(200)]
        bad_payloads = [
            ("top_level_userlist", UserList([{"member_ref": v} for v in victims_200])),
            ("top_level_set", set(victims_200)),
            ("top_level_frozenset", frozenset(victims_200)),
            ("top_level_deque", deque(victims_200)),
            ("top_level_str", "raw-string-payload"),
            ("top_level_int", 42),
            ("top_level_bool", True),
            ("top_level_float", 3.14),
            ("nested_generic_userlist", {"extra": UserList([{"member_ref": v} for v in victims_200])}),
            ("nested_generic_set", {"extra": set(victims_200)}),
            ("nested_generic_deque", {"extra": deque(victims_200)}),
            ("nested_generic_generator", {"extra": (v for v in victims_200)}),
            ("nested_list_userlist", {"extra": [UserList(victims_200)]}),
            ("members_list_userlist", {"members": [UserList(victims_200)]}),
            ("members_list_set", {"members": [set(victims_200)]}),
            ("members_list_frozenset", {"members": [frozenset(victims_200)]}),
            ("members_list_deque", {"members": [deque(victims_200)]}),
            ("members_list_generator", {"members": [(v for v in victims_200)]}),
        ]
        for label, bad_payload in bad_payloads:
            with self.subTest(bad_payload=label):
                with self.assertRaises(PermissionError):
                    es.estimate_exported_subjects([_ev(payload=bad_payload)])

    def test_sk_r1_p1_3_nested_access_subjects_not_exempt_and_access_mapping_items_counted(
        self,
    ):
        id_refs_200 = [f"id-{i:04d}" for i in range(200)]

        # 1. Nested `extra.subjects.<bucket>` (depth > 0) on access literals MUST NOT
        # inherit internal-ID bucket exemption!
        for access_lit in (
            "access.member_view",
            "access.export_generated",
            "access.audience_viewed",
        ):
            with self.subTest(nested_access=access_lit):
                self.assertGreaterEqual(
                    es.estimate_exported_subjects(
                        [
                            _ev(
                                literal=access_lit,
                                payload={"extra": {"subjects": {"card": id_refs_200}}},
                            )
                        ]
                    ),
                    200,
                )

        # Top-level list payload wrapping `{"subjects": {"card": [...]}}` is depth > 0 -> NOT exempt!
        self.assertGreaterEqual(
            es.estimate_exported_subjects(
                [
                    _ev(
                        literal="access.member_view",
                        payload=[{"subjects": {"card": id_refs_200}}],
                    )
                ]
            ),
            200,
        )

        # 2. Mapping / empty-list items inside `subjects.<bucket>` list MUST NEVER yield 0!
        for label, bad_items in (
            ("mapping_null_member_ref", [{"member_ref": None} for _ in range(200)]),
            ("empty_mapping", [{} for _ in range(200)]),
            ("mapping_zero_count", [{"recipient_count": 0} for _ in range(200)]),
            ("empty_list", [[] for _ in range(200)]),
        ):
            with self.subTest(access_items=label):
                self.assertEqual(
                    es.estimate_exported_subjects(
                        [
                            _ev(
                                literal="access.member_view",
                                payload={"subjects": {"card": bad_items}},
                            )
                        ]
                    ),
                    200,
                )

    def test_sk_r1_p2_1_dead_reassessed_dedup_key_removed(self):
        self.assertFalse(hasattr(es, "_reassessed_dedup_key"))

    def test_sk_r1_p2_2_empty_tuple_policy_row_fails_closed(self):
        with self.assertRaises(PermissionError):
            es.read_bulk_export_threshold(_FakeCursor(policy_row=()))

    def test_sk_r1_p2_3_huge_int_over_4300_digits_counted_without_value_error(self):
        base = 10**5000
        # 200 distinct 5,000-digit ints in members dict -> 201 (key + 200 ints)
        self.assertEqual(
            es.estimate_exported_subjects(
                [_ev(payload={"members": {"sid": base + i}}) for i in range(200)]
            ),
            201,
        )
        # 200 distinct 5,000-digit ints in subjects dict -> 201
        self.assertEqual(
            es.estimate_exported_subjects(
                [_ev(payload={"subjects": {"sid": base + i}}) for i in range(200)]
            ),
            201,
        )
        # 200 distinct 5,000-digit ints in access.member_view list -> 200
        self.assertEqual(
            es.estimate_exported_subjects(
                [
                    _ev(
                        literal="access.member_view",
                        payload={"subjects": {"card": [base + i for i in range(200)]}},
                    )
                ]
            ),
            200,
        )
        # 200 distinct 5,000-digit ints as access.member_view scalar -> 200
        self.assertEqual(
            es.estimate_exported_subjects(
                [
                    _ev(
                        literal="access.member_view",
                        payload={"subjects": {"card": base + i}},
                    )
                    for i in range(200)
                ]
            ),
            200,
        )


if __name__ == "__main__":
    unittest.main()
