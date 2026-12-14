"""Live PG18 integration tests for issue #2245: route/apply.py atomicity.

Proves end-to-end against PostgreSQL 18 (`spine.cards`, `spine.event_staging`,
`spine.events`, `spine.staging_quarantine`) and `store.fold.fold_staging()` that:
  1. Simultaneous `literal=` and `rides=` raises `ValueError`, leaves
     `spine.cards` unchanged, and inserts 0 staging rows.
  2. Non-dict / invalid-`_actor` / `NaN` payloads raise before mutating
     `spine.cards` (0 card mutations, 0 staging rows, 0 quarantined fold rows).
  3. Lawful `commit_action()` calls commit both `spine.cards` and
     `spine.event_staging` and fold cleanly through `fold_staging()` with 0
     quarantined rows.
"""
from __future__ import annotations

import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.route.apply import commit_action  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T = "00000000-0000-4000-8000-000000002245"


class RouteApply2245AtomicityDBTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, 'route-apply-2245', "
                "'Route Apply 2245 College', true) ON CONFLICT DO NOTHING",
                (T,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
            fold_staging(self.conn, tenant_id=T)
            cur.execute(
                "DELETE FROM spine.staging_quarantine WHERE tenant_id = %s",
                (T,),
            )

    def _card(self, base: str = "triaged", resolve: str = "none",
              protect: str = "none") -> str:
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
                "VALUES (%s, %s, %s, %s) RETURNING card_id",
                (T, base, resolve, protect),
            )
            return str(cur.fetchone()[0])

    def _state(self, card_id: str) -> tuple[str, str, str]:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT base, resolve, protect FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s",
                (T, card_id),
            )
            return cur.fetchone()

    def _staging_count(self, card_id: str) -> int:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s",
                (T, card_id),
            )
            return cur.fetchone()[0]

    def _events(self, card_id: str) -> list[tuple[str, str, str]]:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT literal, actor_type, actor_ref FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s ORDER BY seq",
                (T, card_id),
            )
            return cur.fetchall()

    def _quarantine_count(self) -> int:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.staging_quarantine "
                "WHERE tenant_id = %s",
                (T,),
            )
            return cur.fetchone()[0]

    def test_simultaneous_literal_and_rides_leaves_card_and_staging_untouched(self):
        triage_card = self._card(base="triage_review")
        with self.assertRaises(ValueError):
            commit_action(
                self.conn,
                T,
                triage_card,
                "operator_ratify",
                {"_actor": {"type": "human", "ref": "dean-rivera"}},
                expect_base="triage_review",
                literal="claim.ratified",
                rides="claim.reratified",
            )
        self.assertEqual(self._state(triage_card), ("triage_review", "none", "none"))
        self.assertEqual(self._staging_count(triage_card), 0)

        triaged_card = self._card(base="triaged")
        with self.assertRaises(ValueError):
            commit_action(
                self.conn,
                T,
                triaged_card,
                "routing_success",
                {"_actor": {"type": "system_job", "ref": "route.resolve"}},
                expect_base="triaged",
                literal="route.resolved",
                rides="route.resolved",
            )
        self.assertEqual(self._state(triaged_card), ("triaged", "none", "none"))
        self.assertEqual(self._staging_count(triaged_card), 0)
        self.assertEqual(
            fold_staging(self.conn, tenant_id=T),
            {"sealed": 0, "quarantined": 0},
        )
        self.assertEqual(self._quarantine_count(), 0)

    def test_invalid_payloads_and_actors_leave_card_staging_and_quarantine_untouched(
        self,
    ):
        cases = [
            ("callable_none", "routing_success", lambda _before: None),
            ("none_payload", "routing_success", None),
            ("list_payload", "routing_success", ["not-a-dict"]),
            ("missing_actor_human_act", "early_not_campus", {"disposition": "not_campus"}),
            (
                "blank_ref_human_act",
                "early_not_campus",
                {"disposition": "not_campus", "_actor": {"type": "human", "ref": "   "}},
            ),
            (
                "zwsp_ref_human_act",
                "early_not_campus",
                {
                    "disposition": "not_campus",
                    "_actor": {"type": "human", "ref": "\u200b"},
                },
            ),
            (
                "extra_actor_key",
                "routing_success",
                {
                    "owner_ref": "seat-a",
                    "_actor": {
                        "type": "system_job",
                        "ref": "route.resolve",
                        "extra": "bad",
                    },
                },
            ),
            (
                "invalid_actor_type",
                "routing_success",
                {"_actor": {"type": "operator", "ref": "dean-rivera"}},
            ),
            (
                "non_str_actor_ref",
                "routing_success",
                {"_actor": {"type": "system_job", "ref": 123}},
            ),
            (
                "nan_payload",
                "routing_success",
                {
                    "score": float("nan"),
                    "_actor": {"type": "system_job", "ref": "route.resolve"},
                },
            ),
        ]
        for name, action, payload in cases:
            with self.subTest(case=name):
                card = self._card(base="triaged")
                with self.assertRaises(ValueError):
                    commit_action(
                        self.conn, T, card, action, payload, expect_base="triaged"
                    )
                self.assertEqual(self._state(card), ("triaged", "none", "none"))
                self.assertEqual(self._staging_count(card), 0)
                self.assertEqual(
                    fold_staging(self.conn, tenant_id=T),
                    {"sealed": 0, "quarantined": 0},
                )
                self.assertEqual(self._quarantine_count(), 0)

    def test_valid_commit_action_commits_card_and_folds_cleanly(self):
        # 1. Human-act literal with valid human _actor
        c1 = self._card(base="triaged")
        commit_action(
            self.conn,
            T,
            c1,
            "early_not_campus",
            {
                "disposition": "not_campus",
                "disposition_reason": "off campus",
                "_actor": {"type": "human", "ref": "dean-rivera"},
            },
            expect_base="triaged",
        )
        self.assertEqual(self._state(c1), ("closed_not_campus", "none", "none"))
        self.assertEqual(self._staging_count(c1), 1)
        self.assertEqual(
            fold_staging(self.conn, tenant_id=T),
            {"sealed": 1, "quarantined": 0},
        )
        self.assertEqual(
            self._events(c1), [("report.dispositioned", "human", "dean-rivera")]
        )

        # 2. Machine literal with explicit system_job _actor
        c2 = self._card(base="triaged")
        commit_action(
            self.conn,
            T,
            c2,
            "routing_success",
            {
                "owner_ref": "seat-facilities",
                "_actor": {"type": "system_job", "ref": "route.resolve"},
            },
            expect_base="triaged",
        )
        self.assertEqual(
            self._state(c2), ("active", "owner_assigned", "impact_assessing")
        )
        self.assertEqual(self._staging_count(c2), 1)
        self.assertEqual(
            fold_staging(self.conn, tenant_id=T),
            {"sealed": 1, "quarantined": 0},
        )
        self.assertEqual(
            self._events(c2), [("route.resolved", "system_job", "route.resolve")]
        )

        # 3. Non-human literal omitting _actor still folds as system_job/unattributed
        c3 = self._card(base="triaged")
        commit_action(
            self.conn,
            T,
            c3,
            "routing_success",
            {"owner_ref": "seat-facilities"},
            expect_base="triaged",
        )
        self.assertEqual(
            fold_staging(self.conn, tenant_id=T),
            {"sealed": 1, "quarantined": 0},
        )
        self.assertEqual(
            self._events(c3), [("route.resolved", "system_job", "unattributed")]
        )

        # 4. Valid rides-only (audience_added) mutates card + audience with 0 staging rows
        c4 = self._card(
            base="active", resolve="owner_assigned", protect="protect_complete"
        )
        commit_action(
            self.conn,
            T,
            c4,
            "audience_added",
            None,
            rides="impact.assessed",
        )
        self.assertEqual(self._state(c4), ("active", "owner_assigned", "guiding"))
        self.assertEqual(self._staging_count(c4), 0)
        self.assertEqual(
            fold_staging(self.conn, tenant_id=T),
            {"sealed": 0, "quarantined": 0},
        )
        self.assertEqual(self._quarantine_count(), 0)


if __name__ == "__main__":
    unittest.main()
