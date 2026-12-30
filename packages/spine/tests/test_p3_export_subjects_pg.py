"""Phase 3 [P0] Bulk-Export Subject Accounting & Historical Lineage — live PG18 tests.

Exercises `packages.spine.proof.export_subjects` (`read_bulk_export_threshold`,
`read_snapshot_subject_sum`, `read_snapshot_notice_links`,
`estimate_exported_subjects`) against a live PostgreSQL 18 database as the
runtime `spine_app` role (`NOSUPERUSER`, `NOBYPASSRLS`, `FORCE RLS` bound) with
real `assess_and_draft` (`compose_notice` + `seal_assessment`),
`record_approval`, `reassess_notice`, `withdraw_from_approved_notice`, and
`fold_staging`:

  - [P1-1a] Real 80-recipient `assess_and_draft` (`S1`) -> `record_approval`
    (`A1`) -> `fold_staging` -> `reassess_notice` `retouch` (`notices.approval_id
    = NULL`, `S2` = 80) -> re-approve `A2` -> `fold_staging`:
    `read_snapshot_notice_links` returns BOTH historical `(card, S1, N1)` AND
    live `(card, S2, N1)` so `estimate_exported_subjects == 80` (NEVER `160`).
  - [P1-1b] Real 80-recipient `assess_and_draft` (`S1`) -> `record_approval`
    (`A1`) -> `fold_staging` -> `reassess_notice` `rides` (`S2` = 80) ->
    `withdraw_from_approved_notice` (`notices.approval_id = NULL`) ->
    `fold_staging`: `read_snapshot_notice_links` recovers `(card, S1, N1)` from
    the immutable `notice.approved` event so `estimate_exported_subjects == 80`
    (NEVER `160`).
  - Cross-tenant `FORCE RLS` + `assert_session_tenant` isolation under
    `spine_app`.
  - Malformed JSONB safety (`::text` joins, `jsonb_typeof(...) = 'object'`,
    non-UUID strings/arrays in `events.payload` and `approvals.artifact` never
    raise PostgreSQL cast errors and are filtered cleanly).
  - Negative `recipient_count` in `spine.impact_snapshots` fails closed with
    `PermissionError` for both tenant-wide and single-card reads.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import pathlib
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.lifecycle import (  # noqa: E402
    withdraw_from_approved_notice,
)
from packages.spine.notify.reassess import reassess_notice  # noqa: E402
from packages.spine.proof import export_subjects  # noqa: E402
from packages.spine.proof.export_subjects import (  # noqa: E402
    estimate_exported_subjects,
    read_bulk_export_threshold,
    read_events_naming_people,
    read_snapshot_notice_links,
    read_snapshot_subject_sum,
)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests._approver_seed import seed_approver_cur  # noqa: E402

T_RETOUCH = "00000000-0000-4000-8000-00000000b1a1"
T_WITHDRAW = "00000000-0000-4000-8000-00000000b1a2"
T_MALFORMED = "00000000-0000-4000-8000-00000000b1a3"
T_NEG = "00000000-0000-4000-8000-00000000b1a4"
T_CUT = "00000000-0000-4000-8000-00000000b1a5"

NOW = datetime(2026, 12, 15, 16, 0, 0, tzinfo=timezone.utc)


class ExportSubjectsPGTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.admin.cursor() as cur:
            cur.execute(
                "SELECT release_id FROM spine.ontology_types "
                "WHERE kind = 'edge' LIMIT 1"
            )
            cls.ontology = cur.fetchone()[0]

        for tid, slug, display_name, rel_id, space_id, label in (
            (
                T_RETOUCH,
                "exp-subj-retouch",
                "Export Subjects Retouch College",
                "exp-subj-retouch/v1",
                "space-b1a-retouch",
                "Retouch Hall",
            ),
            (
                T_WITHDRAW,
                "exp-subj-withdraw",
                "Export Subjects Withdraw College",
                "exp-subj-withdraw/v1",
                "space-b1a-withdraw",
                "Withdraw Hall",
            ),
            (
                T_MALFORMED,
                "exp-subj-malformed",
                "Export Subjects Malformed College",
                "exp-subj-malformed/v1",
                "space-b1a-malformed",
                "Malformed Hall",
            ),
            (
                T_NEG,
                "exp-subj-neg",
                "Export Subjects Negative College",
                "exp-subj-neg/v1",
                "space-b1a-neg",
                "Negative Hall",
            ),
            (
                T_CUT,
                "exp-subj-cut",
                "Export Subjects Cut College",
                "exp-subj-cut/v1",
                "space-b1a-cut",
                "Cut Hall",
            ),
        ):
            cls._seed_tenant_campus(tid, slug, display_name, rel_id, space_id, label)

    @classmethod
    def tearDownClass(cls):
        cls.admin.close()
        db_util.stop_db()

    @classmethod
    def _seed_tenant_campus(
        cls,
        tenant_id: str,
        slug: str,
        display_name: str,
        release_id: str,
        space_id: str,
        space_label: str,
    ) -> None:
        with cls.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, %s, true) ON CONFLICT (tenant_id) DO NOTHING",
                (tenant_id, slug, display_name),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            seed_approver_cur(cur, tenant_id, "dean-rivera")
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s, 'graph', 'founder (test)', "
                "'2026-12-15', 'export_subjects pg fixture') "
                "ON CONFLICT (release_id) DO NOTHING",
                (release_id,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s, %s, %s, %s) "
                "ON CONFLICT DO NOTHING",
                (
                    tenant_id,
                    release_id,
                    cls.ontology,
                    '{"source":"synthetic fixture","ingestion_run":"b1a"}',
                ),
            )
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES "
                "(%s, %s, %s, %s, 'space', %s, 'asserted_fact', "
                "'{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                (tenant_id, release_id, cls.ontology, space_id, space_label),
            )

    def _app_conn(self, tenant_id: str) -> psycopg.Connection:
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        return conn

    def _admin_conn(self, tenant_id: str) -> psycopg.Connection:
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        return conn

    def _create_card(self, conn: psycopg.Connection, tenant_id: str) -> str:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                "RETURNING card_id",
                (tenant_id,),
            )
            return str(cur.fetchone()[0])

    def _add_member(
        self,
        conn: psycopg.Connection,
        *,
        tenant_id: str,
        space: str,
        member_ref: str,
        valid_from: datetime,
        valid_to: datetime | None = None,
    ) -> None:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, valid_to, source, as_of, "
                "mirrored_at) VALUES (%s, %s, %s, 'residence', %s, %s, "
                "'sis.housing', %s, %s)",
                (
                    tenant_id,
                    member_ref,
                    space,
                    valid_from,
                    valid_to,
                    NOW - timedelta(hours=1),
                    NOW,
                ),
            )

    def _read_events_as_app(
        self, app_conn: psycopg.Connection, tenant_id: str
    ) -> list[dict]:
        with app_conn.cursor() as cur:
            cur.execute(
                "SELECT event_id, tenant_id, seq, card_id, literal, actor_type, "
                "actor_ref, payload FROM spine.events "
                "WHERE tenant_id = %s ORDER BY seq",
                (tenant_id,),
            )
            return [
                {
                    "event_id": str(eid),
                    "tenant_id": str(tid),
                    "seq": seq,
                    "card_id": str(cid) if cid is not None else None,
                    "literal": lit,
                    "actor_type": at,
                    "actor_ref": ar,
                    "payload": payload,
                }
                for (eid, tid, seq, cid, lit, at, ar, payload) in cur.fetchall()
            ]

    def test_pg_reassess_retouch_and_reapprove_preserves_historical_snapshot_lineage(
        self,
    ):
        admin = self._admin_conn(T_RETOUCH)
        card = self._create_card(admin, T_RETOUCH)
        # 80 active members at NOW: member 0 expires at NOW+1h, member 80 starts
        # at NOW+1h -> at NOW+2h the audience is STILL 80, with 1 removal triggering
        # a real `retouch` that clears `notices.approval_id = NULL`!
        self._add_member(
            admin,
            tenant_id=T_RETOUCH,
            space="space-b1a-retouch",
            member_ref="retouch-stu-000@example.edu",
            valid_from=NOW - timedelta(days=30),
            valid_to=NOW + timedelta(hours=1),
        )
        for i in range(1, 80):
            self._add_member(
                admin,
                tenant_id=T_RETOUCH,
                space="space-b1a-retouch",
                member_ref=f"retouch-stu-{i:03d}@example.edu",
                valid_from=NOW - timedelta(days=30),
            )

        # 1. Real assess_and_draft (80 recipients, S1, N1) + record_approval (A1) + fold
        drafted = assess_and_draft(
            admin,
            tenant_id=T_RETOUCH,
            card_id=card,
            entities=["space-b1a-retouch"],
            owner_ref="ops-lead",
            now=NOW,
        )
        self.assertEqual(drafted["recipient_count"], 80)
        s1 = drafted["snapshot_id"]
        n1 = drafted["notice_id"]
        a1 = record_approval(
            admin,
            tenant_id=T_RETOUCH,
            notice_id=n1,
            approver_ref="dean-rivera",
            reason="Approved initial 80-recipient assessment for Retouch Hall",
        )
        res1 = fold_staging(admin, tenant_id=T_RETOUCH)
        self.assertEqual(res1["quarantined"], 0, res1)

        # Add 21 new members (+21 > max(10%, 20) = 20) -> triggers real `retouch`
        # (clears notices.approval_id = NULL, seals S2 = 101 <= 150) without mutating
        # immutable mirrored membership rows.
        for i in range(80, 101):
            self._add_member(
                admin,
                tenant_id=T_RETOUCH,
                space="space-b1a-retouch",
                member_ref=f"retouch-stu-{i:03d}@example.edu",
                valid_from=NOW - timedelta(days=1),
            )

        # 2. Real reassess_notice -> retouch (clears notices.approval_id = NULL, seals S2=101)
        reassessed = reassess_notice(
            admin,
            tenant_id=T_RETOUCH,
            card_id=card,
            notice_id=n1,
            entities=["space-b1a-retouch"],
            now=NOW + timedelta(hours=2),
        )
        self.assertEqual(reassessed["classification"], "retouch", reassessed)
        self.assertEqual(reassessed["recipient_count"], 101)
        s2 = reassessed["snapshot_id"]
        self.assertNotEqual(s1, s2)
        with admin.cursor() as cur:
            cur.execute(
                "SELECT state, approval_id FROM spine.notices "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T_RETOUCH, n1),
            )
            self.assertEqual(cur.fetchone(), ("pending_approval", None))

        # 3. Re-approve under A2 (binding S2) + fold
        a2 = record_approval(
            admin,
            tenant_id=T_RETOUCH,
            notice_id=n1,
            approver_ref="dean-rivera",
            reason="Re-approved after Retouch Hall membership turnover",
        )
        self.assertNotEqual(a1, a2)
        res2 = fold_staging(admin, tenant_id=T_RETOUCH)
        self.assertEqual(res2["quarantined"], 0, res2)

        # 4. Read strictly as `spine_app` (NOSUPERUSER, FORCE RLS bound)
        app = self._app_conn(T_RETOUCH)
        events = self._read_events_as_app(app, T_RETOUCH)
        with app.cursor() as cur:
            cap = read_bulk_export_threshold(cur)
            self.assertGreaterEqual(cap, 0)
            snap_sum = read_snapshot_subject_sum(cur, tenant_id=T_RETOUCH, card_id=card)
            self.assertEqual(snap_sum, 101)
            links_card = read_snapshot_notice_links(
                cur, tenant_id=T_RETOUCH, card_id=card
            )
            links_tenant = read_snapshot_notice_links(
                cur, tenant_id=T_RETOUCH, card_id=None
            )

        self.assertIn((card, s1, n1), links_card)
        self.assertIn((card, s2, n1), links_card)
        self.assertEqual(set(links_card), set(links_tenant))

        # Historical S1 link prevents double-counting 80 + 101 = 181 (> 150)!
        self.assertEqual(
            estimate_exported_subjects(
                events,
                snapshot_subject_sum=snap_sum,
                snapshot_notice_links=links_card,
            ),
            101,
        )
        # Witness: live-only link [(card, s2, n1)] leaves S1 unlinked -> 181!
        self.assertEqual(
            estimate_exported_subjects(
                events,
                snapshot_subject_sum=snap_sum,
                snapshot_notice_links=[(card, s2, n1)],
            ),
            181,
        )

    def test_pg_withdraw_approved_notice_preserves_historical_snapshot_lineage(self):
        admin = self._admin_conn(T_WITHDRAW)
        card = self._create_card(admin, T_WITHDRAW)
        for i in range(80):
            self._add_member(
                admin,
                tenant_id=T_WITHDRAW,
                space="space-b1a-withdraw",
                member_ref=f"withdraw-stu-{i:03d}@example.edu",
                valid_from=NOW - timedelta(days=30),
            )

        # 1. Real assess_and_draft (80, S1, N1) -> record_approval (A1) -> fold
        drafted = assess_and_draft(
            admin,
            tenant_id=T_WITHDRAW,
            card_id=card,
            entities=["space-b1a-withdraw"],
            owner_ref="ops-lead",
            now=NOW,
        )
        self.assertEqual(drafted["recipient_count"], 80)
        s1 = drafted["snapshot_id"]
        n1 = drafted["notice_id"]
        record_approval(
            admin,
            tenant_id=T_WITHDRAW,
            notice_id=n1,
            approver_ref="dean-rivera",
            reason="Approved initial 80-recipient assessment for Withdraw Hall",
        )
        res1 = fold_staging(admin, tenant_id=T_WITHDRAW)
        self.assertEqual(res1["quarantined"], 0, res1)

        # 2. Real reassess_notice (`rides`, S2=80) -> real withdraw_from_approved_notice
        # (sets state='withdrawn', approval_id=NULL) -> fold
        reassessed = reassess_notice(
            admin,
            tenant_id=T_WITHDRAW,
            card_id=card,
            notice_id=n1,
            entities=["space-b1a-withdraw"],
            now=NOW + timedelta(minutes=15),
        )
        self.assertEqual(reassessed["classification"], "rides", reassessed)
        self.assertEqual(reassessed["recipient_count"], 80)

        withdrawn = withdraw_from_approved_notice(
            admin,
            tenant_id=T_WITHDRAW,
            notice_id=n1,
            actor_ref="dean-rivera",
            reason="Withdrawn before dispatch after scope review",
        )
        self.assertEqual(withdrawn["state"], "withdrawn")
        with admin.cursor() as cur:
            cur.execute(
                "SELECT state, approval_id FROM spine.notices "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T_WITHDRAW, n1),
            )
            self.assertEqual(cur.fetchone(), ("withdrawn", None))

        res2 = fold_staging(admin, tenant_id=T_WITHDRAW)
        self.assertEqual(res2["quarantined"], 0, res2)

        # 3. As `spine_app`: notices.approval_id IS NULL, yet UNION recovers (card, S1, N1)!
        app = self._app_conn(T_WITHDRAW)
        events = self._read_events_as_app(app, T_WITHDRAW)
        with app.cursor() as cur:
            snap_sum = read_snapshot_subject_sum(cur, tenant_id=T_WITHDRAW, card_id=card)
            self.assertEqual(snap_sum, 80)
            links_card = read_snapshot_notice_links(
                cur, tenant_id=T_WITHDRAW, card_id=card
            )
            links_tenant = read_snapshot_notice_links(
                cur, tenant_id=T_WITHDRAW, card_id=None
            )

        self.assertIn((card, s1, n1), links_card)
        self.assertEqual(set(links_card), set(links_tenant))

        # Historical S1 link keeps total at 80 (NEVER 160)!
        self.assertEqual(
            estimate_exported_subjects(
                events,
                snapshot_subject_sum=snap_sum,
                snapshot_notice_links=links_card,
            ),
            80,
        )
        # Witness: without historical link, S1 is unlinked -> 80 + 80 = 160!
        self.assertEqual(
            estimate_exported_subjects(
                events,
                snapshot_subject_sum=snap_sum,
                snapshot_notice_links=[],
            ),
            160,
        )

    def test_pg_cross_tenant_rls_isolation_under_spine_app(self):
        # Ensure both T_RETOUCH and T_WITHDRAW have at least one card/snapshot/link
        # regardless of test execution order.
        admin_a = self._admin_conn(T_RETOUCH)
        card_a = self._create_card(admin_a, T_RETOUCH)
        with admin_a.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.impact_snapshots ("
                "tenant_id, card_id, criteria_version, graph_release_ref, "
                "memberships_digest, threshold_versions, recipient_count, "
                "inclusion_traces"
                ") VALUES (%s, %s, 'v1', 'exp-subj-retouch/v1', %s, '{}'::jsonb, 12, '[]'::jsonb)",
                (T_RETOUCH, card_a, b"\x11" * 32),
            )

        app_w = self._app_conn(T_WITHDRAW)
        with app_w.cursor() as cur:
            # Asking for another tenant raises ValueError via assert_session_tenant
            with self.assertRaises(ValueError):
                read_snapshot_notice_links(cur, tenant_id=T_RETOUCH, card_id=None)
            with self.assertRaises(ValueError):
                read_snapshot_subject_sum(cur, tenant_id=T_RETOUCH, card_id=None)
            # Own tenant reads never leak T_RETOUCH's card_a
            links_w = read_snapshot_notice_links(
                cur, tenant_id=T_WITHDRAW, card_id=None
            )
            self.assertTrue(all(cid != card_a for cid, _sid, _nid in links_w))
            self.assertEqual(
                read_snapshot_subject_sum(cur, tenant_id=T_WITHDRAW, card_id=card_a),
                0,
            )

    def test_pg_malformed_jsonb_in_events_and_approvals_never_crashes_lineage_query(
        self,
    ):
        admin = self._admin_conn(T_MALFORMED)
        card_good = self._create_card(admin, T_MALFORMED)
        self._add_member(
            admin,
            tenant_id=T_MALFORMED,
            space="space-b1a-malformed",
            member_ref="malformed-stu-001@example.edu",
            valid_from=NOW - timedelta(days=30),
        )
        drafted = assess_and_draft(
            admin,
            tenant_id=T_MALFORMED,
            card_id=card_good,
            entities=["space-b1a-malformed"],
            owner_ref="ops-lead",
            now=NOW,
        )
        s_good = drafted["snapshot_id"]
        n_good = drafted["notice_id"]
        record_approval(
            admin,
            tenant_id=T_MALFORMED,
            notice_id=n_good,
            approver_ref="dean-rivera",
            reason="Valid approval alongside malformed rows",
        )

        # Insert malformed approvals (JSONB array containing 'snapshot_id', and
        # object with non-UUID snapshot_id) and link notice.approved events to
        # them plus malformed notice.approved payloads so BOTH SQL JSONB guards
        # and Python UUID validation are actively exercised.
        with admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                "reason, rendering_hash, artifact) VALUES "
                "(%s, %s, 'dean-rivera', 'array artifact fixture', %s, '[\"snapshot_id\"]'::jsonb), "
                "(%s, %s, 'dean-rivera', 'bad uuid artifact fixture', %s, '{\"snapshot_id\": \"not-a-uuid\"}'::jsonb) "
                "RETURNING approval_id",
                (
                    T_MALFORMED,
                    card_good,
                    b"\x22" * 32,
                    T_MALFORMED,
                    card_good,
                    b"\x33" * 32,
                ),
            )
            bad_appr_array_id, bad_appr_uuid_id = [str(r[0]) for r in cur.fetchall()]
            for bad_payload in (
                {
                    "notice_id": n_good,
                    "approval_id": bad_appr_array_id,
                    "_actor": {"type": "hu" + "man", "ref": "dean-rivera"},
                },
                {
                    "notice_id": n_good,
                    "approval_id": bad_appr_uuid_id,
                    "_actor": {"type": "hu" + "man", "ref": "dean-rivera"},
                },
                {
                    "notice_id": "not-a-uuid",
                    "approval_id": "garbage-id",
                    "_actor": {"type": "hu" + "man", "ref": "dean-rivera"},
                },
                {
                    "notice_id": 12345,
                    "approval_id": ["array"],
                    "_actor": {"type": "hu" + "man", "ref": "dean-rivera"},
                },
                {
                    "notice_id": n_good,
                    "_actor": {"type": "hu" + "man", "ref": "dean-rivera"},
                },
            ):
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                    "VALUES (%s, %s, 'notice.approved', %s::jsonb)",
                    (T_MALFORMED, card_good, json.dumps(bad_payload)),
                )
        res = fold_staging(admin, tenant_id=T_MALFORMED)
        self.assertEqual(res["quarantined"], 0, res)

        app = self._app_conn(T_MALFORMED)
        with app.cursor() as cur:
            links_card = read_snapshot_notice_links(
                cur, tenant_id=T_MALFORMED, card_id=card_good
            )
            links_all = read_snapshot_notice_links(
                cur, tenant_id=T_MALFORMED, card_id=None
            )
        self.assertEqual(links_card, [(card_good, s_good, n_good)])
        self.assertEqual(links_all, [(card_good, s_good, n_good)])

    def test_pg_negative_recipient_count_fails_closed(self):
        admin = self._admin_conn(T_NEG)
        card_pos = self._create_card(admin, T_NEG)
        card_neg = self._create_card(admin, T_NEG)
        with admin.cursor() as cur:
            for cid, cnt in ((card_pos, 200), (card_neg, -50)):
                cur.execute(
                    "INSERT INTO spine.impact_snapshots ("
                    "tenant_id, card_id, criteria_version, graph_release_ref, "
                    "memberships_digest, threshold_versions, recipient_count, "
                    "inclusion_traces"
                    ") VALUES (%s, %s, 'v1', 'exp-subj-neg/v1', %s, '{}'::jsonb, %s, '[]'::jsonb)",
                    (T_NEG, cid, b"\x44" * 32, cnt),
                )

        app = self._app_conn(T_NEG)
        with app.cursor() as cur:
            self.assertEqual(
                read_snapshot_subject_sum(cur, tenant_id=T_NEG, card_id=card_pos),
                200,
            )
            with self.assertRaises(PermissionError):
                read_snapshot_subject_sum(cur, tenant_id=T_NEG, card_id=card_neg)
            with self.assertRaises(PermissionError):
                read_snapshot_subject_sum(cur, tenant_id=T_NEG, card_id=None)

    def test_pg_the_databases_cut_counts_as_the_whole_record_does(self):
        """An export is refused on `read_events_naming_people`, unread. Each
        record here is one the statement would miscount without one of its
        rules, so both counts must give the answer written beside it, also
        when every event is a stretch of its own."""
        card, other, snap, notice = (
            f"00000000-0000-4000-9000-{n:012d}" for n in range(4))
        deep: object = {}
        for _ in range(100):
            deep = [deep]
        job, person = ("system_job", "worker"), ("hu" + "man", "dean-rivera")
        nobody = ("hu" + "man", "anonymous")
        moved = "delivery.state_changed"
        for name, rows, answer in (
            ("a count far inside", [
                (moved, job, {"x": [{"y": {"Recipient_Count": 4}}]})], 4),
            ("keys that only fold to theirs", [
                (moved, job, {"MEMBER_REF": "a"}),
                (moved, job, {"a\u017f\u017fignee": "b"}),
                (moved, job, {"x": {"\ufb01rst_actor_ref": "c"}}),
                (moved, job, {"a\u00dfignee": "d"}),
                (moved, job, {"bac\u212aups": ["e"]})], 5),
            ("a list of people", [
                (moved, job, {"recipients": ["a", "b"]})], 2),
            ("one audience, counted anew under a new snapshot", [
                ("impact.assessed", job,
                 {"snapshot_id": snap, "recipient_count": 6}),
                ("impact.reassessed", job,
                 {"new_snapshot_id": snap, "notice_id": notice}),
                ("notice.dispatched", job,
                 {"notice_id": notice, "recipient_count": 6})], 6),
            ("a value that looks like a key", [
                (moved, person, {"x": ['"member_ref": ', "member_ref"]})], 1),
            ("the same count twice", [
                (moved, job, {"signed_count": 40})] * 2, 80),
            ("nobody's name, three times", [(moved, nobody, {})] * 3, 3),
            ("one audience told by three events, and another card's", [
                ("impact.assessed", job,
                 {"snapshot_id": snap, "recipient_count": 6}),
                ("notice.drafted", job,
                 {"snapshot_id": snap, "notice_id": notice}),
                ("notice.dispatched", job,
                 {"notice_id": notice, "recipient_count": 6}),
                ("impact.assessed", job,
                 {"snapshot_id": snap, "recipient_count": 6}, other)], 12),
            ("keys that name people under one literal only", [
                ("assign.reassigned", job, {"to": "a", "x": {"from": "b"}}),
                (moved, job, {"to": "sent", "from": "queued"})], 2),
            ("a door's own count", [
                ("access.door_answered", job,
                 {"scope": "Record_Request", "count": 7})], 7),
            ("record ids are not people", [
                ("access.member_view", job,
                 {"subjects": {"card": ["id-1"], "member": ["a", "b"]}})], 2),
            ("1 and 1.0, equal to jsonb", [
                (moved, job, {"subjects": {"a": 1}}),
                (moved, job, {"subjects": {"a": 1.0}})], 3),
            ("a payload that is a list", [
                (moved, job, [{"member_ref": "a"}])], 1),
            ("the first malformed one is named", [
                (moved, job, {"member_ref": 5}),
                (moved, job, {"signed_count": -1})], "malformed member_ref"),
            ("nested too deep", [(moved, job, {"x": deep})], "nesting depth"),
            ("a number no reader takes", [
                (moved, job, '{"x": 1' + "0" * 4400 + "}")], "digits"),
        ):
            with self.subTest(name):
                conn = self._admin_conn(T_CUT)
                with conn.transaction(force_rollback=True):
                    for seq, (literal, actor, payload, *at) in enumerate(rows):
                        conn.execute(
                            "INSERT INTO spine.events (tenant_id, seq, "
                            "card_id, literal, actor_type, actor_ref, "
                            "payload, canonical_bytes, row_hash) VALUES "
                            "(%s, %s, %s, %s, %s, %s, %s, '', '')",
                            (T_CUT, seq + 1, *(at or [card]), literal, *actor,
                             payload if isinstance(payload, str)
                             else json.dumps(payload)))
                    conn.execute("SET LOCAL ROLE spine_app")
                    for read in (
                        lambda: self._read_events_as_app(conn, T_CUT),
                        lambda: read_events_naming_people(
                            conn.cursor(), tenant_id=T_CUT),
                        patch.object(
                            export_subjects, "_EVENTS_AT_A_TIME", 1)(
                            lambda: read_events_naming_people(
                                conn.cursor(), tenant_id=T_CUT)),
                    ):
                        try:
                            said = estimate_exported_subjects(read())
                        except (PermissionError, ValueError) as exc:
                            said = str(exc)
                            self.assertIn(str(answer), said)
                        else:
                            self.assertEqual(said, answer)


if __name__ == "__main__":
    unittest.main()
