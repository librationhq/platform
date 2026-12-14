"""Issue #2528 — zero-DB offline witness for `seal_assessment` `memberships_digest`.

`notify/token.py::snapshot_commitment()` commits strictly to
`(criteria_version, graph_release_ref, memberships_digest, threshold_versions)`
and intentionally omits `inclusion_traces`. Therefore every safety- and
audit-critical field on `Recipient` — including `high_need`, `membership_ref`,
`under_doubt`, `stale`, and `entity_path` — must be canonically bound into
`memberships_digest` with deterministic sorting and tie-breaking.
"""
from __future__ import annotations

import contextlib
import dataclasses
import hashlib
import itertools
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.criteria.people import (  # noqa: E402
    NO_DOUBT_EXPANSION_CEILING,
    NO_MAGNITUDE_SEEDS,
    Audience,
    Recipient,
    dedupe,
    seal_assessment,
)
from packages.spine.notify.token import snapshot_commitment  # noqa: E402

T1 = "00000000-0000-4000-8000-000000002528"
CARD = "11111111-2222-4333-8444-555555552528"
RELEASE = "meridian-ridge-graph/v0"
NOW = datetime(2026, 8, 4, 12, 0, tzinfo=timezone.utc)


def _opaque(*parts: str) -> str:
    return hashlib.blake2b("::".join(parts).encode(), digest_size=8).hexdigest()


class _SealCursor:
    """In-memory cursor faithful to `seal_assessment()` and `snapshot_commitment()`."""

    def __init__(self, state: dict):
        self._s = state
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql: str, params=None):
        q = " ".join(sql.split())
        self._rows = []
        if q == "SELECT spine.current_tenant()":
            self._rows = [(self._s["tenant_id"],)]
        elif q.startswith("SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s"):
            self._rows = [("triaged",)]
        elif q.startswith("INSERT INTO spine.impact_snapshots"):
            (
                tenant_id,
                card_id,
                criteria_version,
                graph_release_ref,
                memberships_digest,
                threshold_versions,
                recipient_count,
                inclusion_traces,
                harm_correction,
                seeds,
            ) = params
            self._s["seq"] += 1
            sid = f"22222222-0000-4000-8000-{self._s['seq']:012d}"
            self._s["snapshots"][sid] = {
                "tenant_id": tenant_id,
                "card_id": card_id,
                "criteria_version": criteria_version,
                "graph_release_ref": graph_release_ref,
                "memberships_digest": bytes(memberships_digest),
                "threshold_versions": threshold_versions,
                "recipient_count": recipient_count,
                "inclusion_traces": inclusion_traces,
                "harm_correction": harm_correction,
                "seeds": seeds,
            }
            self._rows = [(sid,)]
        elif q.startswith("INSERT INTO spine.event_staging"):
            self._s["events"].append(params)
        elif q.startswith(
            "SELECT criteria_version, graph_release_ref, memberships_digest, "
            "threshold_versions::text FROM spine.impact_snapshots WHERE "
            "tenant_id = %s AND snapshot_id = %s"
        ):
            tid, sid = params
            row = self._s["snapshots"].get(sid)
            if row is not None and row["tenant_id"] == tid:
                self._rows = [(
                    row["criteria_version"],
                    row["graph_release_ref"],
                    row["memberships_digest"],
                    row["threshold_versions"],
                )]
        else:
            raise AssertionError(f"unexpected SQL in offline seal cursor: {q}")

    def fetchone(self):
        return self._rows[0] if self._rows else None


class _SealConn:
    def __init__(self, tenant_id: str = T1):
        self.state = {
            "tenant_id": tenant_id,
            "seq": 0,
            "snapshots": {},
            "events": [],
        }

    def cursor(self):
        return _SealCursor(self.state)

    @contextlib.contextmanager
    def transaction(self):
        yield


def _recipient(
    member_ref: str = "member-2528-a",
    entity_ref: str = "space-2528-a",
    *,
    entity_path=(("space-2528-seed", "contains", "space-2528-a"),),
    relation: str = "residence",
    source: str = "sis.housing",
    as_of: datetime | None = None,
    stale: bool = False,
    high_need: bool = False,
    declared: bool = False,
    under_doubt: bool = False,
    membership_ref: str | None = None,
) -> Recipient:
    return Recipient(
        member_ref=member_ref,
        entity_ref=entity_ref,
        entity_path=entity_path,
        relation=relation,
        source=source,
        as_of=as_of if as_of is not None else NOW - timedelta(hours=1),
        stale=stale,
        high_need=high_need,
        declared=declared,
        under_doubt=under_doubt,
        membership_ref=(
            membership_ref
            if membership_ref is not None
            else _opaque(member_ref, entity_ref, "base")
        ),
    )


def _seal(conn: _SealConn, recipients: tuple[Recipient, ...]) -> tuple[bytes, bytes, int]:
    audience = dedupe(Audience(
        recipients=recipients,
        tenant_id=T1,
        card_id=CARD,
        release_id=RELEASE,
        ontology_release="synthetic-campus-ontology/v0",
        freshness_threshold_seconds=172800,
        thresholds={
            "depth_bound": 3,
            "doubt_expansion": {"doubt": False, "relations": None},
        },
    ))
    sid = seal_assessment(
        conn,
        audience=audience,
        criteria_version="criteria/v1",
        registry_thresholds={
            "magnitude_seeds": NO_MAGNITUDE_SEEDS,
            "doubt_expansion_ceiling": NO_DOUBT_EXPANSION_CEILING,
        },
    )
    row = conn.state["snapshots"][sid]
    commitment = snapshot_commitment(conn, tenant_id=T1, snapshot_id=sid)
    return row["memberships_digest"], commitment, row["recipient_count"]


class CriteriaMembershipsDigest2528Test(unittest.TestCase):
    def test_high_need_flip_moves_memberships_digest_and_snapshot_commitment(self):
        """Downgrading high_need=True -> False must break memberships_digest and
        snapshot_commitment under constant recipient_count."""
        conn = _SealConn()
        for declared, source in (
            (True, "member.declaration"),
            (False, "sis.housing"),
        ):
            with self.subTest(declared=declared):
                base = _recipient(declared=declared, source=source, high_need=True)
                downgraded = dataclasses.replace(base, high_need=False)
                d_high, c_high, n_high = _seal(conn, (base,))
                d_low, c_low, n_low = _seal(conn, (downgraded,))
                self.assertEqual(len(d_high), 32)
                self.assertEqual(n_high, n_low)
                self.assertNotEqual(
                    d_high, d_low,
                    "downgrading high_need=True -> False yielded a byte-identical memberships_digest",
                )
                self.assertNotEqual(
                    c_high, c_low,
                    "downgrading high_need=True -> False yielded a byte-identical snapshot_commitment",
                )

    def test_membership_ref_swap_moves_memberships_digest_and_snapshot_commitment(self):
        """Swapping membership_ref (membership_id / dep_id resolved by _signed_audience)
        must break memberships_digest and snapshot_commitment."""
        conn = _SealConn()
        base = _recipient(membership_ref=_opaque("row", "1"))
        swapped = dataclasses.replace(base, membership_ref=_opaque("row", "2"))
        d_a, c_a, n_a = _seal(conn, (base,))
        d_b, c_b, n_b = _seal(conn, (swapped,))
        self.assertEqual(n_a, n_b)
        self.assertNotEqual(
            d_a, d_b,
            "swapping membership_ref yielded a byte-identical memberships_digest",
        )
        self.assertNotEqual(
            c_a, c_b,
            "swapping membership_ref yielded a byte-identical snapshot_commitment",
        )

    def test_under_doubt_flip_moves_memberships_digest_and_snapshot_commitment(self):
        conn = _SealConn()
        base = _recipient(under_doubt=False)
        flipped = dataclasses.replace(base, under_doubt=True)
        d_a, c_a, n_a = _seal(conn, (base,))
        d_b, c_b, n_b = _seal(conn, (flipped,))
        self.assertEqual(n_a, n_b)
        self.assertNotEqual(
            d_a, d_b,
            "flipping under_doubt yielded a byte-identical memberships_digest",
        )
        self.assertNotEqual(
            c_a, c_b,
            "flipping under_doubt yielded a byte-identical snapshot_commitment",
        )

    def test_stale_flip_moves_memberships_digest_and_snapshot_commitment(self):
        conn = _SealConn()
        base = _recipient(stale=False)
        flipped = dataclasses.replace(base, stale=True)
        d_a, c_a, n_a = _seal(conn, (base,))
        d_b, c_b, n_b = _seal(conn, (flipped,))
        self.assertEqual(n_a, n_b)
        self.assertNotEqual(
            d_a, d_b,
            "flipping stale yielded a byte-identical memberships_digest",
        )
        self.assertNotEqual(
            c_a, c_b,
            "flipping stale yielded a byte-identical snapshot_commitment",
        )

    def test_entity_path_mutation_moves_memberships_digest_and_snapshot_commitment(self):
        """Altering edge type, hop count, edge order, or emptying entity_path
        must break memberships_digest and snapshot_commitment."""
        conn = _SealConn()
        two_hop = (
            ("space-2528-seed", "contains", "space-2528-mid"),
            ("space-2528-mid", "adjacent_to", "space-2528-a"),
        )
        base = _recipient(entity_path=two_hop)
        d_base, c_base, _ = _seal(conn, (base,))

        variants = {
            "different_edge_type": (
                ("space-2528-seed", "contains", "space-2528-mid"),
                ("space-2528-mid", "contains", "space-2528-a"),
            ),
            "shorter_path": (
                ("space-2528-seed", "contains", "space-2528-a"),
            ),
            "reordered_edges": (
                ("space-2528-mid", "adjacent_to", "space-2528-a"),
                ("space-2528-seed", "contains", "space-2528-mid"),
            ),
            "empty_path": (),
        }
        seen_digests = {d_base}
        for label, path in variants.items():
            with self.subTest(variant=label):
                d_var, c_var, _ = _seal(conn, (dataclasses.replace(base, entity_path=path),))
                self.assertNotEqual(
                    d_base, d_var,
                    f"entity_path mutation ({label}) yielded a byte-identical memberships_digest",
                )
                self.assertNotEqual(
                    c_base, c_var,
                    f"entity_path mutation ({label}) yielded a byte-identical snapshot_commitment",
                )
                self.assertNotIn(d_var, seen_digests, f"entity_path variant {label} collided")
                seen_digests.add(d_var)

    def test_combined_five_field_mutation_and_every_recipient_field_covered(self):
        """Every single field on Recipient (all 11 fields) plus flipping all 5
        newly bound fields simultaneously must move memberships_digest."""
        conn = _SealConn()
        base = _recipient()
        d_base, c_base, _ = _seal(conn, (base,))

        single_mutations = {
            "member_ref": dataclasses.replace(base, member_ref="member-2528-b"),
            "entity_ref": dataclasses.replace(base, entity_ref="space-2528-b"),
            "entity_path": dataclasses.replace(
                base,
                entity_path=(("space-2528-seed", "adjacent_to", "space-2528-a"),),
            ),
            "relation": dataclasses.replace(base, relation="registration"),
            "source": dataclasses.replace(base, source="sis.registrar"),
            "as_of": dataclasses.replace(base, as_of=NOW - timedelta(hours=2)),
            "stale": dataclasses.replace(base, stale=True),
            "high_need": dataclasses.replace(base, high_need=True),
            "declared": dataclasses.replace(base, declared=True),
            "under_doubt": dataclasses.replace(base, under_doubt=True),
            "membership_ref": dataclasses.replace(
                base, membership_ref=_opaque("member-2528-a", "space-2528-a", "alt"),
            ),
        }
        # Assert our mutation table covers 100% of Recipient dataclass fields.
        self.assertEqual(
            set(single_mutations),
            {f.name for f in dataclasses.fields(Recipient)},
        )

        digests_by_field = {}
        for field_name, mutated in single_mutations.items():
            with self.subTest(field=field_name):
                d_mut, c_mut, _ = _seal(conn, (mutated,))
                self.assertNotEqual(
                    d_base, d_mut,
                    f"mutating Recipient.{field_name} left memberships_digest unchanged",
                )
                self.assertNotEqual(
                    c_base, c_mut,
                    f"mutating Recipient.{field_name} left snapshot_commitment unchanged",
                )
                digests_by_field[field_name] = d_mut

        combined = dataclasses.replace(
            base,
            high_need=True,
            membership_ref=_opaque("combined", "ref"),
            under_doubt=True,
            stale=True,
            entity_path=(("space-2528-seed", "adjacent_to", "space-2528-a"),),
        )
        d_comb, c_comb, _ = _seal(conn, (combined,))
        self.assertNotEqual(d_base, d_comb)
        self.assertNotEqual(c_base, c_comb)
        for field_name in ("high_need", "membership_ref", "under_doubt", "stale", "entity_path"):
            self.assertNotEqual(d_comb, digests_by_field[field_name])

    def test_deterministic_sorting_and_tie_breaking_across_all_five_new_fields(self):
        """Two records identical on the original 6 fields and differing only on
        one of the 5 new fields must sort deterministically across orderings and
        remain distinct from duplicating either record."""
        conn = _SealConn()
        base = _recipient()
        tie_pairs = {
            "membership_ref": (
                dataclasses.replace(base, membership_ref=_opaque("tie", "1")),
                dataclasses.replace(base, membership_ref=_opaque("tie", "2")),
            ),
            "high_need": (
                dataclasses.replace(base, high_need=False),
                dataclasses.replace(base, high_need=True),
            ),
            "under_doubt": (
                dataclasses.replace(base, under_doubt=False),
                dataclasses.replace(base, under_doubt=True),
            ),
            "stale": (
                dataclasses.replace(base, stale=False),
                dataclasses.replace(base, stale=True),
            ),
            "entity_path": (
                dataclasses.replace(
                    base,
                    entity_path=(("space-2528-seed", "adjacent_to", "space-2528-a"),),
                ),
                dataclasses.replace(
                    base,
                    entity_path=(("space-2528-seed", "contains", "space-2528-a"),),
                ),
            ),
        }
        for axis, (r1, r2) in tie_pairs.items():
            with self.subTest(tie_axis=axis):
                d_12, c_12, _ = _seal(conn, (r1, r2))
                d_21, c_21, _ = _seal(conn, (r2, r1))
                d_11, _, _ = _seal(conn, (r1, r1))
                d_22, _, _ = _seal(conn, (r2, r2))
                self.assertEqual(
                    d_12, d_21,
                    f"tie-breaking on {axis} depended on input order",
                )
                self.assertEqual(c_12, c_21)
                self.assertNotEqual(d_12, d_11)
                self.assertNotEqual(d_12, d_22)

        # Full 4-record permutation check where all 4 share the original 6 fields
        # and differ only across the 5 newly included fields.
        records = (
            dataclasses.replace(base, membership_ref="ref-01", high_need=False, under_doubt=False),
            dataclasses.replace(base, membership_ref="ref-01", high_need=True, under_doubt=False),
            dataclasses.replace(base, membership_ref="ref-02", high_need=False, stale=True),
            dataclasses.replace(
                base,
                membership_ref="ref-02",
                high_need=False,
                stale=True,
                entity_path=(),
            ),
        )
        perm_digests = {_seal(conn, perm)[0] for perm in itertools.permutations(records)}
        self.assertEqual(
            len(perm_digests), 1,
            "input ordering changed memberships_digest across tied records",
        )

    def test_entity_path_list_and_tuple_canonicalize_identically(self):
        """Caller-supplied list-of-lists entity_path must canonicalize identically
        to tuple-of-tuples and sort cleanly beside tuple-of-tuples."""
        conn = _SealConn()
        tuple_rec = _recipient(
            entity_path=(("space-2528-seed", "contains", "space-2528-a"),),
        )
        list_rec = _recipient(
            entity_path=[["space-2528-seed", "contains", "space-2528-a"]],
        )
        alt_list_rec = _recipient(
            entity_path=[["space-2528-seed", "adjacent_to", "space-2528-a"]],
        )
        d_tuple, _, _ = _seal(conn, (tuple_rec,))
        d_list, _, _ = _seal(conn, (list_rec,))
        self.assertEqual(d_tuple, d_list)
        # Mixing list and tuple entity_paths in one audience must sort deterministically.
        d_mix_a, _, _ = _seal(conn, (tuple_rec, alt_list_rec))
        d_mix_b, _, _ = _seal(conn, (alt_list_rec, tuple_rec))
        self.assertEqual(d_mix_a, d_mix_b)
        self.assertNotEqual(d_mix_a, _seal(conn, (tuple_rec, tuple_rec))[0])

    def test_none_membership_ref_sorts_deterministically_and_stays_distinct(self):
        """Records tied on the original 6 fields where one has membership_ref=None
        and another has '' or 'ref-1' must sort deterministically in both input
        orderings without TypeError, and None vs '' vs 'null' must stay distinct."""
        conn = _SealConn()
        base = _recipient()
        r_none = dataclasses.replace(base, membership_ref=None)
        r_empty = dataclasses.replace(base, membership_ref="")
        r_str = dataclasses.replace(base, membership_ref="ref-1")
        r_null_str = dataclasses.replace(base, membership_ref="null")

        for label, pair in (
            ("none_vs_empty", (r_none, r_empty)),
            ("none_vs_str", (r_none, r_str)),
        ):
            with self.subTest(pair=label):
                a, b = pair
                d_ab, c_ab, _ = _seal(conn, (a, b))
                d_ba, c_ba, _ = _seal(conn, (b, a))
                d_aa, _, _ = _seal(conn, (a, a))
                d_bb, _, _ = _seal(conn, (b, b))
                self.assertEqual(d_ab, d_ba)
                self.assertEqual(c_ab, c_ba)
                self.assertNotEqual(d_ab, d_aa)
                self.assertNotEqual(d_ab, d_bb)

        # None (JSON null), "" (JSON ""), and "null" (JSON "null") must all produce
        # cryptographically distinct digests and snapshot commitments.
        singles = {
            "none": _seal(conn, (r_none,)),
            "empty": _seal(conn, (r_empty,)),
            "null_str": _seal(conn, (r_null_str,)),
        }
        self.assertEqual(len({v[0] for v in singles.values()}), 3)
        self.assertEqual(len({v[1] for v in singles.values()}), 3)

    def test_none_in_entity_path_edge_sorts_deterministically_beside_str(self):
        """Records tied on the first 10 fields where one entity_path edge contains
        None beside a str must sort deterministically in both input orderings
        without TypeError, and None vs '' vs 'null' edge elements stay distinct."""
        conn = _SealConn()
        base = _recipient()
        r_ep_str = dataclasses.replace(
            base,
            entity_path=(("space-2528-seed", "contains", "space-2528-a"),),
        )
        r_ep_none_src = dataclasses.replace(
            base,
            entity_path=((None, "contains", "space-2528-a"),),
        )
        r_ep_none_dst = dataclasses.replace(
            base,
            entity_path=(("space-2528-seed", "contains", None),),
        )
        r_ep_empty_src = dataclasses.replace(
            base,
            entity_path=(("", "contains", "space-2528-a"),),
        )
        r_ep_null_str_src = dataclasses.replace(
            base,
            entity_path=(("null", "contains", "space-2528-a"),),
        )

        for label, pair in (
            ("str_vs_none_src", (r_ep_str, r_ep_none_src)),
            ("str_vs_none_dst", (r_ep_str, r_ep_none_dst)),
        ):
            with self.subTest(pair=label):
                a, b = pair
                d_ab, c_ab, _ = _seal(conn, (a, b))
                d_ba, c_ba, _ = _seal(conn, (b, a))
                d_aa, _, _ = _seal(conn, (a, a))
                self.assertEqual(d_ab, d_ba)
                self.assertEqual(c_ab, c_ba)
                self.assertNotEqual(d_ab, d_aa)

        singles = {
            "none": _seal(conn, (r_ep_none_src,)),
            "empty": _seal(conn, (r_ep_empty_src,)),
            "null_str": _seal(conn, (r_ep_null_str_src,)),
        }
        self.assertEqual(len({v[0] for v in singles.values()}), 3)
        self.assertEqual(len({v[1] for v in singles.values()}), 3)


if __name__ == "__main__":
    unittest.main()
