"""Issue #2528 — live PG18 witness for `seal_assessment` `memberships_digest`.

Mirrors `test_criteria_seal.py`'s real PostgreSQL schema and verifies through
`seal_assessment()` -> `spine.impact_snapshots` -> `notify/token.py::snapshot_commitment()`
that flipping any of `high_need`, `membership_ref`, `under_doubt`, `stale`, or
`entity_path` breaks both `memberships_digest` and `snapshot_commitment()`,
while deterministic tie-breaking and session-timezone invariance hold.
"""
from __future__ import annotations

import dataclasses
import hashlib
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.criteria.people import (  # noqa: E402
    NO_DOUBT_EXPANSION_CEILING,
    NO_MAGNITUDE_SEEDS,
    Audience,
    Recipient,
    dedupe,
    seal_assessment,
)
from packages.spine.notify.token import snapshot_commitment  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
NOW = datetime(2026, 8, 4, 12, 0, tzinfo=timezone.utc)
RELEASE = "meridian-ridge-graph/v0"


def _opaque(*parts: str) -> str:
    return hashlib.blake2b("::".join(parts).encode(), digest_size=8).hexdigest()


def _recipient(
    member_ref: str = "member-2528-pg-a",
    entity_ref: str = "space-2528-pg-a",
    *,
    entity_path=(("space-2528-pg-seed", "contains", "space-2528-pg-a"),),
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
            else _opaque(member_ref, entity_ref, "pg-base")
        ),
    )


class CriteriaMembershipsDigest2528PgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def _card(self) -> str:
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                "RETURNING card_id",
                (T1,),
            )
            return str(cur.fetchone()[0])

    def _seal(self, recipients: tuple[Recipient, ...]) -> tuple[bytes, bytes, int]:
        card_id = self._card()
        audience = dedupe(Audience(
            recipients=recipients,
            tenant_id=T1,
            card_id=card_id,
            release_id=RELEASE,
            ontology_release="synthetic-campus-ontology/v0",
            freshness_threshold_seconds=172800,
            thresholds={
                "depth_bound": 3,
                "doubt_expansion": {"doubt": False, "relations": None},
            },
        ))
        sid = seal_assessment(
            self.conn,
            audience=audience,
            criteria_version="criteria/v1",
            registry_thresholds={
                "magnitude_seeds": NO_MAGNITUDE_SEEDS,
                "doubt_expansion_ceiling": NO_DOUBT_EXPANSION_CEILING,
            },
        )
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT memberships_digest, recipient_count "
                "FROM spine.impact_snapshots WHERE snapshot_id = %s",
                (sid,),
            )
            digest, count = cur.fetchone()
        commitment = snapshot_commitment(self.conn, tenant_id=T1, snapshot_id=sid)
        return bytes(digest), commitment, count

    def test_each_five_fields_and_combined_break_pg_memberships_digest_and_commitment(self):
        base = _recipient(declared=True, source="member.declaration", high_need=True)
        d_base, c_base, n_base = self._seal((base,))
        self.assertEqual(len(d_base), 32)
        self.assertEqual(n_base, 1)

        mutations = {
            "high_need": dataclasses.replace(base, high_need=False),
            "membership_ref": dataclasses.replace(
                base, membership_ref=_opaque("pg-row", "swapped"),
            ),
            "under_doubt": dataclasses.replace(base, under_doubt=True),
            "stale": dataclasses.replace(base, stale=True),
            "entity_path": dataclasses.replace(
                base,
                entity_path=(
                    ("space-2528-pg-seed", "adjacent_to", "space-2528-pg-a"),
                ),
            ),
            "all_five": dataclasses.replace(
                base,
                high_need=False,
                membership_ref=_opaque("pg-row", "combined"),
                under_doubt=True,
                stale=True,
                entity_path=(),
            ),
        }
        seen_digests = {d_base}
        for label, mutated in mutations.items():
            with self.subTest(mutation=label):
                d_mut, c_mut, n_mut = self._seal((mutated,))
                self.assertEqual(n_mut, n_base)
                self.assertNotEqual(
                    d_base, d_mut,
                    f"PG memberships_digest stayed identical when mutating {label}",
                )
                self.assertNotEqual(
                    c_base, c_mut,
                    f"PG snapshot_commitment stayed identical when mutating {label}",
                )
                self.assertNotIn(d_mut, seen_digests)
                seen_digests.add(d_mut)

    def test_pg_deterministic_tie_breaking_across_all_five_new_fields(self):
        base = _recipient()
        tie_pairs = {
            "membership_ref": (
                dataclasses.replace(base, membership_ref=_opaque("pg-tie", "1")),
                dataclasses.replace(base, membership_ref=_opaque("pg-tie", "2")),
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
                    entity_path=(("space-2528-pg-seed", "adjacent_to", "space-2528-pg-a"),),
                ),
                dataclasses.replace(
                    base,
                    entity_path=(("space-2528-pg-seed", "contains", "space-2528-pg-a"),),
                ),
            ),
        }
        for axis, (r1, r2) in tie_pairs.items():
            with self.subTest(tie_axis=axis):
                d_12, c_12, _ = self._seal((r1, r2))
                d_21, c_21, _ = self._seal((r2, r1))
                d_11, _, _ = self._seal((r1, r1))
                self.assertEqual(d_12, d_21, f"PG tie-breaking on {axis} depended on order")
                self.assertEqual(c_12, c_21)
                self.assertNotEqual(d_12, d_11)

    def test_pg_digest_remains_session_timezone_invariant(self):
        digests = []
        for zone in ("UTC", "America/New_York"):
            with self.conn.cursor() as cur:
                cur.execute(f"SET TimeZone = '{zone}'")
                cur.execute("SELECT %s::timestamptz", (NOW,))
                as_of_from_pg, = cur.fetchone()
            try:
                rec = _recipient(
                    as_of=as_of_from_pg,
                    high_need=True,
                    under_doubt=True,
                    stale=True,
                    entity_path=(
                        ("space-2528-pg-seed", "contains", "space-2528-pg-a"),
                    ),
                )
                d, _, _ = self._seal((rec,))
                digests.append(d)
            finally:
                with self.conn.cursor() as cur:
                    cur.execute("RESET TimeZone")
        self.assertEqual(len(set(digests)), 1)


if __name__ == "__main__":
    unittest.main()
