"""Issue #2646 zero-DB unit & SQL-contract witnesses.

Proves both halves of the belt-and-suspenders fix for confession-of-confession
`seeds=NULL` deadlocks (#1107) and silent `high_need` demotions (#560):

1. Carry-forward half: `mint_correction_audience()` seals the resolved
   originating `seeds` into `seal_assessment(..., harm_correction=True, seeds=...)`
   instead of leaving `seeds=NULL` on the new confession's immutable snapshot.
2. Ancestor-walk half: when the direct corrected notice's snapshot already has
   `seeds IS NULL` (legacy pre-fix rows or multi-hop legacy chains),
   `mint_correction_audience()` walks
   `correction_event_id -> spine.events (correction.issued) -> payload->>'corrects_notice_id'`
   strictly inside `(tenant_id, card_id)`, bounded by
   `MAX_CORRECTION_LINEAGE_HOPS` and cycle-safe via canonical UUID tracking,
   until reaching the nearest ancestor approved snapshot with non-NULL `seeds`.
3. Edge cases:
   - Explicit empty `seeds=[]` is never confused with missing `seeds=None`.
   - Cross-tenant and cross-card lineage pointer injections never cross scope.
   - Cycles (self-loop across UUID spellings, 2-cycle, lasso 3-cycle) terminate.
   - Exact hop bound (`MAX_CORRECTION_LINEAGE_HOPS` succeeds; `+1` stops safely).
   - Malformed `corrects_notice_id` values stop safely without crashing.
   - Direct non-NULL `seeds` short-circuits with zero ancestor queries.
"""
from __future__ import annotations

import types
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, patch
from uuid import UUID

from packages.spine.criteria.people import Audience, Recipient
from packages.spine.notify import confession

TENANT_A = "00000000-0000-4000-8000-000000002646"
TENANT_B = "00000000-0000-4000-8000-000000002647"
CARD_1 = "00000000-0000-4000-8000-00000000c101"
CARD_2 = "00000000-0000-4000-8000-00000000c102"
RELEASE_1 = "00000000-0000-4000-8000-00000000a101"
ONTOLOGY_1 = "ont/2026-12"
CRITERIA_V1 = "criteria/v1"
HALL_SEED = "space-hall-lift"
OTHER_TENANT_SEED = "space-other-campus-hall"
FIXED_AS_OF = datetime(2026, 12, 1, 10, 0, tzinfo=timezone.utc)
DEP_ID_DEC = "00000000-0000-4000-8000-00000000d001"
DEP_ID_DUAL = "00000000-0000-4000-8000-00000000d002"
MEM_ID_DUAL = "00000000-0000-4000-8000-00000000e002"
MEM_ID_ONLY = "00000000-0000-4000-8000-00000000e003"

THRESHOLDS = {
    "depth_bound": 2,
    "doubt_expansion": {"doubt": False},
    "freshness_threshold_seconds": 86400,
    "ontology_release": ONTOLOGY_1,
    "rules_applied": [["contains", "fwd"]],
    "doubt_expansion_ceiling": {
        "consumed": False,
        "ratified_value": "GROUNDWORK 7d row 9",
        "why": "not consumed in unit witness",
    },
    "magnitude_seeds": {
        "consumed": False,
        "ratified_value": "GROUNDWORK 7d row 6",
        "why": "not consumed in unit witness",
    },
}


def _nid(index: int) -> str:
    return f"00000000-0000-4000-8000-00000001{index:04x}"


def _eid(index: int) -> str:
    return f"00000000-0000-4000-8000-00000002{index:04x}"


class _FakeSpineStore:
    """In-memory SQL contract simulator for `mint_correction_audience`."""

    def __init__(
        self,
        *,
        session_tenant: str = TENANT_A,
        notices: dict[tuple[str, str, str], dict] | None = None,
        events: dict[tuple[str, str, str], dict] | None = None,
        memberships: dict[tuple[str, str], list[tuple]] | None = None,
    ) -> None:
        self.session_tenant = session_tenant
        # keyed by (tenant_id, card_id, canonical_notice_id)
        self.notices = notices or {}
        # keyed by (tenant_id, card_id, canonical_event_id)
        self.events = events or {}
        # keyed by (tenant_id, member_ref)
        self.memberships = memberships or {}
        self.executed: list[tuple[str, tuple]] = []

    def make_conn(self):
        store = self

        class _Cursor:
            def __init__(self) -> None:
                self._one = None
                self._many = []

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

            def execute(self, sql: str, params=()):
                norm = " ".join(sql.split())
                store.executed.append((norm, tuple(params)))
                self._one = None
                self._many = []

                if "spine.current_tenant()" in norm:
                    self._one = (UUID(store.session_tenant),)
                    return

                if "FROM spine.notices n" in norm and "s.graph_release_ref" in norm:
                    tenant_id, notice_id, card_id = params
                    canon_nid = str(UUID(str(notice_id).strip()))
                    row = store.notices.get((tenant_id, card_id, canon_nid))
                    if row is not None and row.get("approved", True):
                        if "n.correction_event_id" in norm:
                            self._one = (
                                row.get("release_id", RELEASE_1),
                                row.get("criteria_version", CRITERIA_V1),
                                row.get("thresholds", THRESHOLDS),
                                row.get("seeds"),
                                row.get("correction_event_id"),
                            )
                        else:
                            self._one = (
                                row.get("release_id", RELEASE_1),
                                row.get("criteria_version", CRITERIA_V1),
                                row.get("thresholds", THRESHOLDS),
                                row.get("seeds"),
                            )
                    return

                if "FROM spine.events" in norm and "corrects_notice_id" in norm:
                    if (
                        "tenant_id = %s" not in norm
                        or "card_id = %s" not in norm
                        or "literal = 'correction.issued'" not in norm
                    ):
                        raise AssertionError(
                            f"ancestor event query missing tenant/card/literal scope: {norm}"
                        )
                    tenant_id, card_id, event_id = params
                    canon_eid = str(UUID(str(event_id).strip()))
                    ev = store.events.get((tenant_id, card_id, canon_eid))
                    if ev is not None and ev.get("literal", "correction.issued") == "correction.issued":
                        self._one = (ev.get("corrects_notice_id"),)
                    return

                if "FROM spine.notices n" in norm and "SELECT s.seeds, n.correction_event_id" in norm:
                    if (
                        "n.tenant_id = %s" not in norm
                        or "n.card_id = %s" not in norm
                        or "a.card_id = n.card_id" not in norm
                        or "s.card_id = n.card_id" not in norm
                    ):
                        raise AssertionError(
                            f"ancestor notice query missing tenant/card scope: {norm}"
                        )
                    tenant_id, notice_id, card_id = params
                    canon_nid = str(UUID(str(notice_id).strip()))
                    row = store.notices.get((tenant_id, card_id, canon_nid))
                    if (
                        row is not None
                        and row.get("approved", True)
                        and row.get("harm_match", True)
                    ):
                        self._one = (row.get("seeds"), row.get("correction_event_id"))
                    return

                if "FROM spine.memberships" in norm:
                    tenant_id, harmed = params
                    rows = []
                    for member in harmed:
                        rows.extend(store.memberships.get((tenant_id, member), []))
                    self._many = rows
                    return

                raise AssertionError(f"unexpected SQL in zero-DB witness: {norm} params={params!r}")

            def fetchone(self):
                return self._one

            def fetchall(self):
                return list(self._many)

        conn = MagicMock()
        conn.cursor.side_effect = lambda: _Cursor()
        return conn


def _declared_recipients_for(seeds: list[str]) -> tuple[Recipient, ...]:
    if HALL_SEED not in seeds:
        return ()
    return (
        Recipient(
            member_ref="c2646-dec-only",
            entity_ref=HALL_SEED,
            entity_path=(),
            relation="depends on lift",
            source="member.declaration",
            as_of=FIXED_AS_OF,
            stale=False,
            high_need=True,
            declared=True,
            membership_ref=DEP_ID_DEC,
        ),
        Recipient(
            member_ref="c2646-dual",
            entity_ref=HALL_SEED,
            entity_path=(),
            relation="depends on lift",
            source="member.declaration",
            as_of=FIXED_AS_OF,
            stale=False,
            high_need=True,
            declared=True,
            membership_ref=DEP_ID_DUAL,
        ),
    )


def _fake_expand(cur, *, tenant_id, release_id, ontology_release, seeds, max_depth, doubt=False):
    if not seeds:
        raise ValueError("no affected entities were given.")
    return types.SimpleNamespace(
        seeds=list(seeds),
        reached=tuple(
            types.SimpleNamespace(node=s, depth=0, path=(), under_doubt=False)
            for s in seeds
        ),
        ontology_release=ontology_release,
    )


def _fake_union(cur, *, tenant_id, card_id, expansion, ontology_release, audience):
    return Audience(recipients=_declared_recipients_for(expansion.seeds))


class ConfessionSeedsCarryForwardAndLineage2646Tests(unittest.TestCase):
    def _run_mint(
        self,
        store: _FakeSpineStore,
        *,
        corrected_notice_id: str,
        harmed_recipients: list[str],
        tenant_id: str = TENANT_A,
        card_id: str = CARD_1,
    ):
        captured: dict = {}

        def fake_seal(conn, **kwargs):
            captured["kwargs"] = kwargs
            return "00000000-0000-4000-8000-00000000f999"

        conn = store.make_conn()
        with (
            patch.object(confession, "expand", side_effect=_fake_expand) as expand_mock,
            patch.object(
                confession, "union_declared_dependencies", side_effect=_fake_union
            ),
            patch.object(confession, "seal_assessment", side_effect=fake_seal) as seal_mock,
        ):
            snap_id = confession.mint_correction_audience(
                conn,
                tenant_id=tenant_id,
                card_id=card_id,
                corrected_notice_id=corrected_notice_id,
                harmed_recipients=harmed_recipients,
            )
        return snap_id, captured.get("kwargs"), expand_mock, seal_mock

    def test_carry_forward_seals_originating_seeds_on_new_confession(self):
        """Half 1: mint_correction_audience must pass originating seeds into
        seal_assessment(..., harm_correction=True, seeds=[...]) and run zero
        ancestor queries when the direct notice already carries non-NULL seeds."""
        n0 = _nid(0)
        store = _FakeSpineStore(
            notices={
                (TENANT_A, CARD_1, n0): {
                    "seeds": [HALL_SEED],
                    "correction_event_id": None,
                }
            },
            memberships={
                (TENANT_A, "c2646-dual"): [
                    (
                        "c2646-dual",
                        HALL_SEED,
                        "residence",
                        "sis.housing",
                        FIXED_AS_OF,
                        MEM_ID_DUAL,
                    )
                ]
            },
        )
        snap_id, seal_kwargs, expand_mock, _ = self._run_mint(
            store,
            corrected_notice_id=n0,
            harmed_recipients=["c2646-dec-only", "c2646-dual"],
        )
        self.assertEqual(snap_id, "00000000-0000-4000-8000-00000000f999")
        self.assertTrue(seal_kwargs["harm_correction"])
        self.assertEqual(seal_kwargs.get("seeds"), [HALL_SEED])
        expand_mock.assert_called_once()
        self.assertEqual(expand_mock.call_args.kwargs["seeds"], [HALL_SEED])

        by_member = {p.member_ref: p for p in seal_kwargs["audience"].people}
        self.assertEqual(sorted(by_member), ["c2646-dec-only", "c2646-dual"])
        self.assertTrue(by_member["c2646-dec-only"].declared)
        self.assertTrue(by_member["c2646-dec-only"].high_need)
        self.assertTrue(by_member["c2646-dual"].declared)
        self.assertTrue(by_member["c2646-dual"].high_need)
        self.assertEqual(len(by_member["c2646-dual"].reasons), 2)

        # Direct non-NULL seeds must NOT issue any ancestor event lookups.
        self.assertFalse(
            any("FROM spine.events" in sql for sql, _ in store.executed),
            f"unexpected ancestor query on non-NULL seeds: {store.executed}",
        )

    def test_legacy_seeds_null_confession_walks_lineage_resolves_decl_only_and_high_need_and_heals(
        self,
    ):
        """Half 2: a legacy pre-fix confession N1 (seeds=NULL) correcting N0
        (seeds=[HALL_SEED]) resolves both declaration-only (#1107) and dual
        membership+declared high_need=True (#560) and seals seeds onto N2."""
        n0, n1 = _nid(0), _nid(1)
        c1 = _eid(1)
        store = _FakeSpineStore(
            notices={
                (TENANT_A, CARD_1, n0): {
                    "seeds": [HALL_SEED],
                    "correction_event_id": None,
                },
                (TENANT_A, CARD_1, n1): {
                    "seeds": None,
                    "correction_event_id": c1,
                },
            },
            events={
                (TENANT_A, CARD_1, c1): {"corrects_notice_id": n0},
            },
            memberships={
                (TENANT_A, "c2646-dual"): [
                    (
                        "c2646-dual",
                        HALL_SEED,
                        "residence",
                        "sis.housing",
                        FIXED_AS_OF,
                        MEM_ID_DUAL,
                    )
                ]
            },
        )
        _snap_id, seal_kwargs, expand_mock, _ = self._run_mint(
            store,
            corrected_notice_id=n1,
            harmed_recipients=["c2646-dec-only", "c2646-dual"],
        )
        self.assertEqual(seal_kwargs.get("seeds"), [HALL_SEED])
        self.assertTrue(seal_kwargs["harm_correction"])
        expand_mock.assert_called_once()
        self.assertEqual(expand_mock.call_args.kwargs["seeds"], [HALL_SEED])

        by_member = {p.member_ref: p for p in seal_kwargs["audience"].people}
        self.assertTrue(by_member["c2646-dec-only"].declared)
        self.assertTrue(by_member["c2646-dec-only"].high_need)
        self.assertTrue(by_member["c2646-dual"].declared)
        self.assertTrue(by_member["c2646-dual"].high_need)
        self.assertEqual(len(by_member["c2646-dual"].reasons), 2)

    def test_legacy_seeds_null_confession_for_dual_member_alone_does_not_demote_high_need(
        self,
    ):
        """#560 silent-demotion witness: when ONLY a dual membership+declared
        member is named on a legacy seeds=NULL confession N1, step 2 alone
        would silently succeed with high_need=False, declared=False; the
        lineage walk must recover originating seeds and preserve high_need=True."""
        n0, n1 = _nid(40), _nid(41)
        c1 = _eid(41)
        store = _FakeSpineStore(
            notices={
                (TENANT_A, CARD_1, n0): {"seeds": [HALL_SEED], "correction_event_id": None},
                (TENANT_A, CARD_1, n1): {"seeds": None, "correction_event_id": c1},
            },
            events={(TENANT_A, CARD_1, c1): {"corrects_notice_id": n0}},
            memberships={
                (TENANT_A, "c2646-dual"): [
                    (
                        "c2646-dual",
                        HALL_SEED,
                        "residence",
                        "sis.housing",
                        FIXED_AS_OF,
                        MEM_ID_DUAL,
                    )
                ]
            },
        )
        _snap, seal_kwargs, expand_mock, _ = self._run_mint(
            store,
            corrected_notice_id=n1,
            harmed_recipients=["c2646-dual"],
        )
        expand_mock.assert_called_once()
        self.assertEqual(seal_kwargs.get("seeds"), [HALL_SEED])
        [person] = seal_kwargs["audience"].people
        self.assertEqual(person.member_ref, "c2646-dual")
        self.assertTrue(person.high_need)
        self.assertTrue(person.declared)
        self.assertEqual(len(person.reasons), 2)

    def test_multi_hop_legacy_chain_walks_to_originating_seeds(self):
        """N0(seeds) <- N1(NULL) <- N2(NULL) <- N3(NULL): minting N4 against N3
        walks 3 hops back to N0, resolves decl-only + high_need, and seals seeds."""
        n0, n1, n2, n3 = _nid(0), _nid(1), _nid(2), _nid(3)
        c1, c2, c3 = _eid(1), _eid(2), _eid(3)
        store = _FakeSpineStore(
            notices={
                (TENANT_A, CARD_1, n0): {"seeds": [HALL_SEED], "correction_event_id": None},
                (TENANT_A, CARD_1, n1): {"seeds": None, "correction_event_id": c1},
                (TENANT_A, CARD_1, n2): {"seeds": None, "correction_event_id": c2},
                (TENANT_A, CARD_1, n3): {"seeds": None, "correction_event_id": c3},
            },
            events={
                (TENANT_A, CARD_1, c1): {"corrects_notice_id": n0},
                (TENANT_A, CARD_1, c2): {"corrects_notice_id": n1},
                (TENANT_A, CARD_1, c3): {"corrects_notice_id": n2},
            },
        )
        _snap_id, seal_kwargs, _expand, _ = self._run_mint(
            store,
            corrected_notice_id=n3,
            harmed_recipients=["c2646-dec-only"],
        )
        self.assertEqual(seal_kwargs.get("seeds"), [HALL_SEED])
        by_member = {p.member_ref: p for p in seal_kwargs["audience"].people}
        self.assertTrue(by_member["c2646-dec-only"].high_need)

    def test_hop_bound_allows_exact_max_and_stops_at_max_plus_one(self):
        """MAX_CORRECTION_LINEAGE_HOPS hops reaches N0; MAX+1 stops cleanly
        without unbounded queries and leaves seeds=None."""
        cap = confession.MAX_CORRECTION_LINEAGE_HOPS
        self.assertGreaterEqual(cap, 1)

        def build_chain(hops: int) -> tuple[_FakeSpineStore, str]:
            notices = {
                (TENANT_A, CARD_1, _nid(0)): {
                    "seeds": [HALL_SEED],
                    "correction_event_id": None,
                }
            }
            events = {}
            for i in range(1, hops + 1):
                notices[(TENANT_A, CARD_1, _nid(i))] = {
                    "seeds": None,
                    "correction_event_id": _eid(i),
                }
                events[(TENANT_A, CARD_1, _eid(i))] = {
                    "corrects_notice_id": _nid(i - 1)
                }
            return (
                _FakeSpineStore(
                    notices=notices,
                    events=events,
                    memberships={
                        (TENANT_A, "c2646-mem-only"): [
                            (
                                "c2646-mem-only",
                                HALL_SEED,
                                "residence",
                                "sis.housing",
                                FIXED_AS_OF,
                                MEM_ID_ONLY,
                            )
                        ]
                    },
                ),
                _nid(hops),
            )

        store_ok, tip_ok = build_chain(cap)
        _snap, seal_ok, _, _ = self._run_mint(
            store_ok, corrected_notice_id=tip_ok, harmed_recipients=["c2646-dec-only"]
        )
        self.assertEqual(seal_ok.get("seeds"), [HALL_SEED])

        store_over, tip_over = build_chain(cap + 1)
        _snap, seal_over, expand_over, _ = self._run_mint(
            store_over, corrected_notice_id=tip_over, harmed_recipients=["c2646-mem-only"]
        )
        self.assertIsNone(seal_over.get("seeds"))
        expand_over.assert_not_called()
        event_queries = [sql for sql, _ in store_over.executed if "FROM spine.events" in sql]
        self.assertEqual(len(event_queries), cap)

    def test_cycles_terminate_safely_including_uuid_case_and_braces(self):
        """Self-loops (across UUID spellings), 2-cycles, and lasso cycles must
        terminate immediately via canonical visited tracking."""
        n1, n2, n3 = _nid(1), _nid(2), _nid(3)
        c1, c2, c3 = _eid(1), _eid(2), _eid(3)
        memberships = {
            (TENANT_A, "c2646-mem-only"): [
                (
                    "c2646-mem-only",
                    HALL_SEED,
                    "residence",
                    "sis.housing",
                    FIXED_AS_OF,
                    MEM_ID_ONLY,
                )
            ]
        }

        cases = (
            (
                "self_loop_uppercase_braced",
                n1,
                {(TENANT_A, CARD_1, n1): {"seeds": None, "correction_event_id": c1}},
                {(TENANT_A, CARD_1, c1): {"corrects_notice_id": f"{{{n1.upper()}}}"}},
                1,
            ),
            (
                "two_cycle",
                n2,
                {
                    (TENANT_A, CARD_1, n1): {"seeds": None, "correction_event_id": c1},
                    (TENANT_A, CARD_1, n2): {"seeds": None, "correction_event_id": c2},
                },
                {
                    (TENANT_A, CARD_1, c2): {"corrects_notice_id": n1},
                    (TENANT_A, CARD_1, c1): {"corrects_notice_id": n2},
                },
                2,
            ),
            (
                "lasso_three_cycle",
                n3,
                {
                    (TENANT_A, CARD_1, n1): {"seeds": None, "correction_event_id": c1},
                    (TENANT_A, CARD_1, n2): {"seeds": None, "correction_event_id": c2},
                    (TENANT_A, CARD_1, n3): {"seeds": None, "correction_event_id": c3},
                },
                {
                    (TENANT_A, CARD_1, c3): {"corrects_notice_id": n2},
                    (TENANT_A, CARD_1, c2): {"corrects_notice_id": n1},
                    (TENANT_A, CARD_1, c1): {"corrects_notice_id": n2},
                },
                3,
            ),
        )
        for label, tip, notices, events, expected_ev_queries in cases:
            with self.subTest(cycle=label):
                store = _FakeSpineStore(
                    notices=notices, events=events, memberships=memberships
                )
                _snap, seal_kwargs, expand_mock, _ = self._run_mint(
                    store,
                    corrected_notice_id=tip,
                    harmed_recipients=["c2646-mem-only"],
                )
                self.assertIsNone(seal_kwargs.get("seeds"))
                expand_mock.assert_not_called()
                ev_queries = [
                    sql for sql, _ in store.executed if "FROM spine.events" in sql
                ]
                self.assertEqual(len(ev_queries), expected_ev_queries)

    def test_cross_tenant_cross_card_and_malformed_pointers_never_leak_seeds(self):
        """Lineage walk must never follow a pointer into another tenant, another
        card, a non-correction event, or crash on a malformed UUID."""
        n0_other, n1 = _nid(10), _nid(11)
        c1 = _eid(11)
        memberships = {
            (TENANT_A, "c2646-mem-only"): [
                (
                    "c2646-mem-only",
                    HALL_SEED,
                    "residence",
                    "sis.housing",
                    FIXED_AS_OF,
                    MEM_ID_ONLY,
                )
            ]
        }

        cases = (
            (
                "cross_tenant_notice",
                {
                    (TENANT_B, CARD_1, n0_other): {
                        "seeds": [OTHER_TENANT_SEED],
                        "correction_event_id": None,
                    },
                    (TENANT_A, CARD_1, n1): {"seeds": None, "correction_event_id": c1},
                },
                {(TENANT_A, CARD_1, c1): {"corrects_notice_id": n0_other}},
            ),
            (
                "cross_tenant_event",
                {
                    (TENANT_A, CARD_1, n0_other): {
                        "seeds": [HALL_SEED],
                        "correction_event_id": None,
                    },
                    (TENANT_A, CARD_1, n1): {"seeds": None, "correction_event_id": c1},
                },
                {(TENANT_B, CARD_1, c1): {"corrects_notice_id": n0_other}},
            ),
            (
                "cross_card_notice",
                {
                    (TENANT_A, CARD_2, n0_other): {
                        "seeds": [HALL_SEED],
                        "correction_event_id": None,
                    },
                    (TENANT_A, CARD_1, n1): {"seeds": None, "correction_event_id": c1},
                },
                {(TENANT_A, CARD_1, c1): {"corrects_notice_id": n0_other}},
            ),
            (
                "wrong_event_literal",
                {
                    (TENANT_A, CARD_1, n0_other): {
                        "seeds": [HALL_SEED],
                        "correction_event_id": None,
                    },
                    (TENANT_A, CARD_1, n1): {"seeds": None, "correction_event_id": c1},
                },
                {
                    (TENANT_A, CARD_1, c1): {
                        "literal": "notice.approved",
                        "corrects_notice_id": n0_other,
                    }
                },
            ),
            (
                "malformed_corrects_notice_id",
                {(TENANT_A, CARD_1, n1): {"seeds": None, "correction_event_id": c1}},
                {(TENANT_A, CARD_1, c1): {"corrects_notice_id": "not-a-uuid"}},
            ),
            (
                "blank_corrects_notice_id",
                {(TENANT_A, CARD_1, n1): {"seeds": None, "correction_event_id": c1}},
                {(TENANT_A, CARD_1, c1): {"corrects_notice_id": "   "}},
            ),
            (
                "null_corrects_notice_id",
                {(TENANT_A, CARD_1, n1): {"seeds": None, "correction_event_id": c1}},
                {(TENANT_A, CARD_1, c1): {"corrects_notice_id": None}},
            ),
        )
        for label, notices, events in cases:
            with self.subTest(case=label):
                store = _FakeSpineStore(
                    notices=notices, events=events, memberships=memberships
                )
                _snap, seal_kwargs, expand_mock, _ = self._run_mint(
                    store,
                    corrected_notice_id=n1,
                    harmed_recipients=["c2646-mem-only"],
                )
                self.assertIsNone(seal_kwargs.get("seeds"))
                expand_mock.assert_not_called()

    def test_explicit_empty_seeds_list_is_never_confused_with_none(self):
        """Explicit `seeds=[]` (either directly on N1 or on an ancestor N0) must
        NOT be treated as `None` and must NOT walk past `[]`; step 3b must fail
        loudly via `expand` BEFORE `seal_assessment` is called."""
        n0, n1 = _nid(20), _nid(21)
        c1 = _eid(21)
        memberships = {
            (TENANT_A, "c2646-mem-only"): [
                (
                    "c2646-mem-only",
                    HALL_SEED,
                    "residence",
                    "sis.housing",
                    FIXED_AS_OF,
                    MEM_ID_ONLY,
                )
            ]
        }

        # Case 1: direct notice has explicit seeds=[], even though ancestor N0 has seeds.
        store_direct = _FakeSpineStore(
            notices={
                (TENANT_A, CARD_1, n0): {"seeds": [HALL_SEED], "correction_event_id": None},
                (TENANT_A, CARD_1, n1): {"seeds": [], "correction_event_id": c1},
            },
            events={(TENANT_A, CARD_1, c1): {"corrects_notice_id": n0}},
            memberships=memberships,
        )
        conn1 = store_direct.make_conn()
        with (
            patch.object(confession, "expand", side_effect=_fake_expand) as exp1,
            patch.object(confession, "seal_assessment") as seal1,
        ):
            with self.assertRaises(ValueError):
                confession.mint_correction_audience(
                    conn1,
                    tenant_id=TENANT_A,
                    card_id=CARD_1,
                    corrected_notice_id=n1,
                    harmed_recipients=["c2646-mem-only"],
                )
        exp1.assert_called_once()
        self.assertEqual(exp1.call_args.kwargs["seeds"], [])
        seal1.assert_not_called()
        self.assertFalse(
            any("FROM spine.events" in sql for sql, _ in store_direct.executed),
            "explicit seeds=[] must not trigger ancestor walk",
        )

        # Case 2: direct notice has seeds=None, ancestor N0 has explicit seeds=[].
        store_ancestor = _FakeSpineStore(
            notices={
                (TENANT_A, CARD_1, n0): {"seeds": [], "correction_event_id": None},
                (TENANT_A, CARD_1, n1): {"seeds": None, "correction_event_id": c1},
            },
            events={(TENANT_A, CARD_1, c1): {"corrects_notice_id": n0}},
            memberships=memberships,
        )
        conn2 = store_ancestor.make_conn()
        with (
            patch.object(confession, "expand", side_effect=_fake_expand) as exp2,
            patch.object(confession, "seal_assessment") as seal2,
        ):
            with self.assertRaises(ValueError):
                confession.mint_correction_audience(
                    conn2,
                    tenant_id=TENANT_A,
                    card_id=CARD_1,
                    corrected_notice_id=n1,
                    harmed_recipients=["c2646-mem-only"],
                )
        exp2.assert_called_once()
        self.assertEqual(exp2.call_args.kwargs["seeds"], [])
        seal2.assert_not_called()

    def test_pre_0139_ordinary_notice_with_null_seeds_and_no_correction_event_keeps_seeds_none(
        self,
    ):
        """An ordinary notice sealed before migration 0139 (seeds=NULL,
        correction_event_id=NULL) still mints membership-only confessions with
        seeds=None and zero ancestor queries."""
        n0 = _nid(30)
        store = _FakeSpineStore(
            notices={
                (TENANT_A, CARD_1, n0): {"seeds": None, "correction_event_id": None}
            },
            memberships={
                (TENANT_A, "c2646-mem-only"): [
                    (
                        "c2646-mem-only",
                        HALL_SEED,
                        "residence",
                        "sis.housing",
                        FIXED_AS_OF,
                        MEM_ID_ONLY,
                    )
                ]
            },
        )
        _snap, seal_kwargs, expand_mock, _ = self._run_mint(
            store,
            corrected_notice_id=n0,
            harmed_recipients=["c2646-mem-only"],
        )
        self.assertIsNone(seal_kwargs.get("seeds"))
        expand_mock.assert_not_called()
        self.assertFalse(
            any("FROM spine.events" in sql for sql, _ in store.executed)
        )


if __name__ == "__main__":
    unittest.main()
