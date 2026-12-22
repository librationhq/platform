"""Wave Y (#636) Round 3 — live PG18 integration tests for confession approval
authority, zero-orphan pre-mint refusal, and zoned seedless confession lineage.

Witnesses:
  - WITNESS R2 P1-1: unauthorized (`r-okafor`), shield (`shield-officer`), and
    wrong-zone (`south-approver` on a `zone-north` notice) calls to
    `POST /api/console/cards/{id}/confessions` return HTTP 403 and increase
    `spine.impact_snapshots` AND `spine.event_staging` (`impact.assessed`) by
    ZERO (+0).
  - WITNESS R2 P1-2:
    1. `ops-lead` (`zone-north`) approves an Aspen Hall (`zone-north`) notice
       (HTTP 200), issues `correction.issued`, and confesses via
       `POST /api/console/cards/{id}/confessions` (HTTP 200), while the minted
       confession snapshot keeps `seeds IS NULL` (preserving #1107's invariant).
    2. 2-hop chained confession (confessing a confession on `zone-north`):
       `ops-lead` succeeds (HTTP 200, `seeds IS NULL`), while `south-approver`
       (`zone-south`) fails closed (HTTP 403, +0 snapshots, +0 `impact.assessed`).
    3. On a `harm_correction=True` draft notice (`seeds=None`) tied via
       `correction_event_id` to a `zone-north` notice:
       `read_notices(..., operator_ref="ops-lead")` keeps `unapprovable_reason ==
       "harm_correction"` (`approvable_detail=None`, refusable), `reject_notice`
       and `record_approval` by `ops-lead` succeed, while `south-approver` gets
       `unapprovable_reason == "no_approval_authority"` (`approvable=False`,
       `approvable_detail=APPROVER_AUTHORITY_MESSAGE`) and `ApproverAuthorityError`
       from `reject_notice` and `record_approval`.
    4. If the corrected ordinary notice's own source snapshot has `seeds IS NULL`
       (pre-0139), a zoned approver STILL fails closed (HTTP 403, +0 snapshots,
       +0 `impact.assessed`) while campus-wide `dean-rivera` still succeeds (200).

Fictional data only (`@example.edu`).
"""
from __future__ import annotations

import os
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.console.notice_read import read_notices  # noqa: E402
from packages.spine.criteria.expand import expand  # noqa: E402
from packages.spine.criteria.people import (  # noqa: E402
    NO_DOUBT_EXPANSION_CEILING,
    NO_MAGNITUDE_SEEDS,
    dedupe,
    resolve_people,
    seal_assessment,
)
from packages.spine.notify import compose  # noqa: E402
from packages.spine.notify.compose import (  # noqa: E402
    APPROVER_AUTHORITY_MESSAGE,
    ApproverAuthorityError,
    compose_notice,
    record_approval,
)
from packages.spine.notify.confession import mint_correction_audience  # noqa: E402
from packages.spine.notify.correction import issue_correction  # noqa: E402
from packages.spine.notify.draft import (  # noqa: E402
    CRITERIA_VERSION,
    DEPTH_BOUND,
    FRESHNESS_THRESHOLD,
    IMPACT_WINDOW,
    assess_and_draft,
)
from packages.spine.notify.lifecycle import reject_notice  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "confession-636-r3-graph/v1"
NOW = datetime(2026, 8, 14, 14, 0, tzinfo=timezone.utc)
EXPIRY = datetime(2099, 1, 1, 12, 0, tzinfo=timezone.utc)
PW = "meridian-sandbox"

NORTH_ASSET = "asset-opener-aspen-w"
SOUTH_ASSET = "asset-opener-elm-e"
SOUTH_APPROVER = "south-approver"


class Confession636ZonedPgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ)
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "confession-636-r3-session-secret"

        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT release_id FROM spine.ontology_types "
                "WHERE kind = 'edge' LIMIT 1"
            )
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s, 'graph', 'founder (#636 R3)', "
                "'2026-08-14', 'fictional two-zone confession graph') "
                "ON CONFLICT DO NOTHING",
                (RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s, %s, %s, %s) "
                "ON CONFLICT DO NOTHING",
                (
                    T1,
                    RELEASE,
                    cls.ontology,
                    '{"source":"synthetic fixture","ingestion_run":"c636r3"}',
                ),
            )
            nodes = (
                ("campus-meridian", "campus", "Meridian Ridge"),
                ("zone-north", "site_zone", "North Zone"),
                ("bldg-aspen", "building", "Aspen Hall"),
                (NORTH_ASSET, "asset", "Aspen west door opener"),
                ("zone-south", "site_zone", "South Zone"),
                ("bldg-elm", "building", "Elm Hall"),
                (SOUTH_ASSET, "asset", "Elm east door opener"),
            )
            for node_id, node_type, label in nodes:
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES (%s, %s, %s, %s, %s, "
                    "%s, 'asserted_fact', '{\"source_document\":\"plan.pdf\"}') "
                    "ON CONFLICT DO NOTHING",
                    (T1, RELEASE, cls.ontology, node_id, node_type, label),
                )
            edges = (
                ("contains", "campus-meridian", "zone-north"),
                ("contains", "zone-north", "bldg-aspen"),
                ("located_in", NORTH_ASSET, "bldg-aspen"),
                ("contains", "campus-meridian", "zone-south"),
                ("contains", "zone-south", "bldg-elm"),
                ("located_in", SOUTH_ASSET, "bldg-elm"),
            )
            for edge_type, src_node, dst_node in edges:
                cur.execute(
                    "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                    "ontology_release, edge_type, src_node, dst_node, "
                    "epistemic_class, provenance) VALUES (%s, %s, %s, %s, %s, "
                    "%s, 'asserted_fact', '{\"source_document\":\"plan.pdf\"}') "
                    "ON CONFLICT DO NOTHING",
                    (T1, RELEASE, cls.ontology, edge_type, src_node, dst_node),
                )
            # Seed south-approver (zone-south); ops-lead (zone-north),
            # dean-rivera (campus-wide), r-okafor (on_call), and shield-officer
            # are already seeded by migrations 0092 and 0137.
            cur.execute(
                "INSERT INTO spine.operators "
                "(tenant_id, handle, display_name, password_hash) VALUES "
                "(%s, %s, 'South Zone Approver (fictional)', "
                " crypt(%s, gen_salt('bf'))) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (T1, SOUTH_APPROVER, PW),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles "
                "(tenant_id, handle, role, zone, granted_by) VALUES "
                "(%s, %s, 'approver', 'zone-south', 'test:636-r3') "
                "ON CONFLICT ON CONSTRAINT operator_roles_one_grant_each "
                "DO NOTHING",
                (T1, SOUTH_APPROVER),
            )

        from fastapi.testclient import TestClient
        from packages.spine.api.app import app

        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)

    def setUp(self):
        self.client.cookies.clear()
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    _seq = 0

    def _sign_in(self, handle: str):
        self.client.cookies.clear()
        resp = self.client.post(
            "/api/console/session/login",
            json={"handle": handle, "password": PW},
        )
        self.assertEqual(resp.status_code, 200, resp.text)

    def _snapshot_and_assessed_counts(self, card_id: str) -> tuple[int, int]:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.impact_snapshots "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )
            snaps = cur.fetchone()[0]
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s "
                "  AND literal = 'impact.assessed'",
                (T1, card_id),
            )
            assessed = cur.fetchone()[0]
        return snaps, assessed

    def _make_approved_north_card(self) -> tuple[str, str, str]:
        """Create an active/guiding card on Aspen Hall (`zone-north`), approve
        its ordinary notice via HTTP as `ops-lead` (200), and return
        `(card_id, notice_id, member_ref)`."""
        type(self)._seq += 1
        member = f"aspen-r3-{self._seq:03d}@example.edu"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, protect) "
                "VALUES (%s, 'active', 'impact_assessing') RETURNING card_id",
                (T1,),
            )
            card_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                (
                    T1,
                    member,
                    NORTH_ASSET,
                    NOW - timedelta(days=30),
                    NOW - timedelta(hours=1),
                    NOW,
                ),
            )
        drafted = assess_and_draft(
            self.conn,
            tenant_id=T1,
            card_id=card_id,
            entities=[NORTH_ASSET],
            owner_ref="ops-lead",
            now=NOW,
        )
        notice_id = drafted["notice_id"]
        self._sign_in("ops-lead")
        read_resp = self.client.get(f"/api/console/cards/{card_id}/notices")
        self.assertEqual(read_resp.status_code, 200, read_resp.text)
        rendering_hash = read_resp.json()["notices"][0]["rendering_hash"]
        self.assertIsNotNone(rendering_hash)
        appr_resp = self.client.post(
            f"/api/console/notices/{notice_id}/approve",
            json={
                "reason": "Aspen Hall opener guidance approved",
                "rendering_hash": rendering_hash,
            },
        )
        self.assertEqual(appr_resp.status_code, 200, appr_resp.text)
        return card_id, notice_id, member

    def _issue_and_fold_correction(
        self,
        card_id: str,
        notice_id: str,
        harmed: list[str],
        *,
        actor_ref: str,
        reason: str = "Guidance pointed to the blocked entrance",
    ) -> str:
        fold_staging(self.conn, tenant_id=T1)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT event_id FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s "
                "  AND literal = 'notice.approved' "
                "ORDER BY seq DESC LIMIT 1",
                (T1, card_id),
            )
            approved_event_id = str(cur.fetchone()[0])
        issue_correction(
            self.conn,
            tenant_id=T1,
            card_id=card_id,
            corrects_event_id=approved_event_id,
            reason=reason,
            actor_ref=actor_ref,
            harmed_recipients=harmed,
            corrects_notice_id=notice_id,
        )
        fold_staging(self.conn, tenant_id=T1)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT event_id FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s "
                "  AND literal = 'correction.issued' "
                "ORDER BY seq DESC LIMIT 1",
                (T1, card_id),
            )
            return str(cur.fetchone()[0])

    # ── WITNESS R2 P1-1 ────────────────────────────────────────────────────

    def test_p1_1_refused_confessions_leave_zero_orphan_snapshots_or_events(self):
        """Unauthorized, shield, and wrong-zone POST /confessions return 403
        and add ZERO rows to spine.impact_snapshots or impact.assessed."""
        card_id, notice_id, member = self._make_approved_north_card()

        # 1. Unauthorized actor (r-okafor, no approver role) -> called TWICE,
        #    both 403, +0 snapshots, +0 impact.assessed.
        corr_unauth = self._issue_and_fold_correction(
            card_id, notice_id, [member], actor_ref="r-okafor",
        )
        self._sign_in("ops-lead")
        before = self._snapshot_and_assessed_counts(card_id)
        for _ in range(2):
            r = self.client.post(
                f"/api/console/cards/{card_id}/confessions",
                json={
                    "correction_event_id": corr_unauth,
                    "expiry": EXPIRY.isoformat(),
                },
            )
            self.assertEqual(r.status_code, 403, r.text)
            self.assertEqual(self._snapshot_and_assessed_counts(card_id), before)

        # 2a. Shield seat posting /confessions directly -> 403 shield_seat, +0.
        corr_north = self._issue_and_fold_correction(
            card_id, notice_id, [member], actor_ref="ops-lead",
        )
        self._sign_in("shield-officer")
        before_shield_post = self._snapshot_and_assessed_counts(card_id)
        r_shield_post = self.client.post(
            f"/api/console/cards/{card_id}/confessions",
            json={
                "correction_event_id": corr_north,
                "expiry": EXPIRY.isoformat(),
            },
        )
        self.assertEqual(r_shield_post.status_code, 403, r_shield_post.text)
        self.assertEqual(r_shield_post.json()["detail"]["code"], "shield_seat")
        self.assertEqual(
            self._snapshot_and_assessed_counts(card_id),
            before_shield_post,
        )

        # 2b. Shield seat named as correction actor -> operational seat posts
        #     /confessions -> 403 shield_seat BEFORE mint, +0.
        corr_shield_actor = self._issue_and_fold_correction(
            card_id, notice_id, [member], actor_ref="shield-officer",
        )
        self._sign_in("ops-lead")
        before_shield_actor = self._snapshot_and_assessed_counts(card_id)
        r_shield_actor = self.client.post(
            f"/api/console/cards/{card_id}/confessions",
            json={
                "correction_event_id": corr_shield_actor,
                "expiry": EXPIRY.isoformat(),
            },
        )
        self.assertEqual(r_shield_actor.status_code, 403, r_shield_actor.text)
        self.assertEqual(r_shield_actor.json()["detail"]["code"], "shield_seat")
        self.assertEqual(
            self._snapshot_and_assessed_counts(card_id),
            before_shield_actor,
        )

        # 3. Wrong-zone approver (zone-south on zone-north notice) -> 403, +0.
        corr_wrong_zone = self._issue_and_fold_correction(
            card_id, notice_id, [member], actor_ref=SOUTH_APPROVER,
        )
        self._sign_in(SOUTH_APPROVER)
        before_wrong_zone = self._snapshot_and_assessed_counts(card_id)
        r_wrong_zone = self.client.post(
            f"/api/console/cards/{card_id}/confessions",
            json={
                "correction_event_id": corr_wrong_zone,
                "expiry": EXPIRY.isoformat(),
            },
        )
        self.assertEqual(r_wrong_zone.status_code, 403, r_wrong_zone.text)
        self.assertEqual(
            self._snapshot_and_assessed_counts(card_id),
            before_wrong_zone,
        )

    # ── WITNESS R2 P1-2 ────────────────────────────────────────────────────

    def test_p1_2_zoned_approver_confesses_own_zone_and_2hop_chain_keeping_seeds_null(self):
        """ops-lead (zone-north) confesses own-zone notice (200) and 2-hop
        chained confession (200) with confession snapshots keeping seeds IS NULL,
        while south-approver fails closed (403, +0 snapshots) on the chain."""
        card_id, notice_id, member = self._make_approved_north_card()

        # 1-hop confession by ops-lead (zone-north).
        corr_1 = self._issue_and_fold_correction(
            card_id, notice_id, [member], actor_ref="ops-lead",
        )
        self._sign_in("ops-lead")
        r1 = self.client.post(
            f"/api/console/cards/{card_id}/confessions",
            json={"correction_event_id": corr_1, "expiry": EXPIRY.isoformat()},
        )
        self.assertEqual(r1.status_code, 200, r1.text)
        conf_notice_1 = r1.json()["notice_id"]
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT s.harm_correction, s.seeds "
                "FROM spine.notices n "
                "JOIN spine.approvals a ON a.tenant_id = n.tenant_id "
                "  AND a.approval_id = n.approval_id "
                "JOIN spine.impact_snapshots s ON s.tenant_id = n.tenant_id "
                "  AND s.snapshot_id = (a.artifact->>'snapshot_id')::uuid "
                "WHERE n.tenant_id = %s AND n.notice_id = %s",
                (T1, conf_notice_1),
            )
            hc1, seeds1 = cur.fetchone()
        self.assertTrue(hc1)
        self.assertIsNone(seeds1, "confession snapshot MUST keep seeds IS NULL")

        # 2-hop chained confession: wrong-zone (south-approver) fails closed 403, +0.
        corr_2_south = self._issue_and_fold_correction(
            card_id,
            conf_notice_1,
            [member],
            actor_ref=SOUTH_APPROVER,
            reason="South zone attempting to confess north confession",
        )
        self._sign_in(SOUTH_APPROVER)
        before_south = self._snapshot_and_assessed_counts(card_id)
        r2_south = self.client.post(
            f"/api/console/cards/{card_id}/confessions",
            json={
                "correction_event_id": corr_2_south,
                "expiry": EXPIRY.isoformat(),
            },
        )
        self.assertEqual(r2_south.status_code, 403, r2_south.text)
        self.assertEqual(
            self._snapshot_and_assessed_counts(card_id),
            before_south,
        )

        # 2-hop chained confession: ops-lead (zone-north) succeeds 200, seeds IS NULL.
        corr_2_north = self._issue_and_fold_correction(
            card_id,
            conf_notice_1,
            [member],
            actor_ref="ops-lead",
            reason="Follow-up confession correcting first Aspen confession",
        )
        self._sign_in("ops-lead")
        r2_north = self.client.post(
            f"/api/console/cards/{card_id}/confessions",
            json={
                "correction_event_id": corr_2_north,
                "expiry": EXPIRY.isoformat(),
            },
        )
        self.assertEqual(r2_north.status_code, 200, r2_north.text)
        conf_notice_2 = r2_north.json()["notice_id"]
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT s.harm_correction, s.seeds "
                "FROM spine.notices n "
                "JOIN spine.approvals a ON a.tenant_id = n.tenant_id "
                "  AND a.approval_id = n.approval_id "
                "JOIN spine.impact_snapshots s ON s.tenant_id = n.tenant_id "
                "  AND s.snapshot_id = (a.artifact->>'snapshot_id')::uuid "
                "WHERE n.tenant_id = %s AND n.notice_id = %s",
                (T1, conf_notice_2),
            )
            hc2, seeds2 = cur.fetchone()
        self.assertTrue(hc2)
        self.assertIsNone(seeds2, "chained confession snapshot MUST keep seeds IS NULL")

    def test_p1_2_harm_correction_draft_read_reject_and_approve_zoned_isolation(self):
        """On a harm_correction=True draft (seeds=None) tied via
        correction_event_id to a zone-north notice: ops-lead gets
        unapprovable_reason='harm_correction' (no authority block) and can
        reject or directly approve, while south-approver gets
        no_approval_authority and ApproverAuthorityError."""
        card_id, notice_id, member = self._make_approved_north_card()
        corr_ev = self._issue_and_fold_correction(
            card_id, notice_id, [member], actor_ref="ops-lead",
        )
        conf_snap_id = mint_correction_audience(
            self.conn,
            tenant_id=T1,
            card_id=card_id,
            corrected_notice_id=notice_id,
            harmed_recipients=[member],
        )
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT seeds FROM spine.impact_snapshots "
                "WHERE tenant_id = %s AND snapshot_id = %s",
                (T1, conf_snap_id),
            )
            self.assertIsNone(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
                "VALUES (%s, %s, 1), (%s, %s, 2)",
                (T1, card_id, T1, card_id),
            )

        draft_reject = compose_notice(
            self.conn,
            tenant_id=T1,
            card_id=card_id,
            audience_idx=1,
            owner_ref="ops-lead",
            entities=[],
            urgency="urgent",
            safety_adjacent=True,
            harm_correction=True,
        )
        draft_approve = compose_notice(
            self.conn,
            tenant_id=T1,
            card_id=card_id,
            audience_idx=2,
            owner_ref="ops-lead",
            entities=[],
            urgency="urgent",
            safety_adjacent=True,
            harm_correction=True,
        )
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET correction_event_id = %s "
                "WHERE tenant_id = %s AND notice_id = ANY(%s::uuid[])",
                (corr_ev, T1, [draft_reject, draft_approve]),
            )

        north_notices = {
            n.notice_id: n
            for n in read_notices(
                self.conn, tenant_id=T1, card_id=card_id, operator_ref="ops-lead",
            ).notices
        }
        south_notices = {
            n.notice_id: n
            for n in read_notices(
                self.conn, tenant_id=T1, card_id=card_id, operator_ref=SOUTH_APPROVER,
            ).notices
        }
        self.assertEqual(
            north_notices[draft_reject].unapprovable_reason, "harm_correction",
        )
        self.assertIsNone(north_notices[draft_reject].approvable_detail)
        self.assertFalse(south_notices[draft_reject].approvable)
        self.assertEqual(
            south_notices[draft_reject].unapprovable_reason,
            "no_approval_authority",
        )
        self.assertEqual(
            south_notices[draft_reject].approvable_detail,
            APPROVER_AUTHORITY_MESSAGE,
        )

        # south-approver refused on both reject_notice and record_approval.
        with self.assertRaises(ApproverAuthorityError):
            reject_notice(
                self.conn,
                tenant_id=T1,
                notice_id=draft_reject,
                actor_ref=SOUTH_APPROVER,
                reason="wrong-zone reject attempt",
            )
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT operator_id::text FROM spine.operators "
                "WHERE tenant_id = %s AND handle = 'ops-lead'",
                (T1,),
            )
            ops_id = cur.fetchone()[0]
        auth_sel = {"operator_id": ops_id, "handle": "ops-lead"}
        with self.assertRaises(ApproverAuthorityError):
            record_approval(
                self.conn,
                tenant_id=T1,
                notice_id=draft_approve,
                approver_ref=SOUTH_APPROVER,
                reason="wrong-zone approve attempt",
                authorized_by=auth_sel,
                expiry=EXPIRY,
            )

        # ops-lead (zone-north) succeeds on reject_notice and record_approval.
        rejected = reject_notice(
            self.conn,
            tenant_id=T1,
            notice_id=draft_reject,
            actor_ref="ops-lead",
            reason="zone-north approver rejects draft",
        )
        self.assertEqual(rejected["state"], "rejected")
        approved_id = record_approval(
            self.conn,
            tenant_id=T1,
            notice_id=draft_approve,
            approver_ref="ops-lead",
            reason="zone-north approver approves confession draft",
            authorized_by=auth_sel,
            expiry=EXPIRY,
        )
        self.assertTrue(approved_id)

    def test_p1_2_seedless_pre0139_source_fails_closed_for_zoned_approver(self):
        """If the corrected ordinary notice's own source snapshot has
        seeds IS NULL (pre-0139), a zoned approver STILL fails closed (403,
        +0 snapshots, +0 impact.assessed), while campus-wide dean-rivera passes."""
        type(self)._seq += 1
        member = f"legacy-r3-{self._seq:03d}@example.edu"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, protect) "
                "VALUES (%s, 'active', 'guiding') RETURNING card_id",
                (T1,),
            )
            card_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                (
                    T1,
                    member,
                    NORTH_ASSET,
                    NOW - timedelta(days=30),
                    NOW - timedelta(hours=1),
                    NOW,
                ),
            )
            expansion = expand(
                cur,
                tenant_id=T1,
                release_id=RELEASE,
                ontology_release=self.ontology,
                seeds=[NORTH_ASSET],
                max_depth=DEPTH_BOUND,
            )
            audience = resolve_people(
                cur,
                tenant_id=T1,
                card_id=card_id,
                expansion=expansion,
                window_start=NOW - IMPACT_WINDOW[0],
                window_end=NOW + IMPACT_WINDOW[1],
                now=NOW,
                freshness_threshold=FRESHNESS_THRESHOLD,
            )
        audience = dedupe(audience)
        legacy_snap = seal_assessment(
            self.conn,
            audience=audience,
            criteria_version=CRITERIA_VERSION,
            registry_thresholds={
                "magnitude_seeds": NO_MAGNITUDE_SEEDS,
                "doubt_expansion_ceiling": NO_DOUBT_EXPANSION_CEILING,
            },
            harm_correction=False,
            seeds=None,
        )
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT seeds FROM spine.impact_snapshots "
                "WHERE tenant_id = %s AND snapshot_id = %s",
                (T1, legacy_snap),
            )
            self.assertIsNone(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
                "VALUES (%s, %s, 0)",
                (T1, card_id),
            )
        legacy_notice = compose_notice(
            self.conn,
            tenant_id=T1,
            card_id=card_id,
            audience_idx=0,
            owner_ref="ops-lead",
            entities=[NORTH_ASSET],
            urgency="elevated",
            safety_adjacent=False,
            harm_correction=False,
        )
        record_approval(
            self.conn,
            tenant_id=T1,
            notice_id=legacy_notice,
            approver_ref="dean-rivera",
            reason="Campus-wide approval on pre-0139 seedless snapshot",
        )

        # Zoned ops-lead fails closed (403, +0 snapshots, +0 impact.assessed).
        corr_zoned = self._issue_and_fold_correction(
            card_id, legacy_notice, [member], actor_ref="ops-lead",
        )
        self._sign_in("ops-lead")
        before = self._snapshot_and_assessed_counts(card_id)
        r_zoned = self.client.post(
            f"/api/console/cards/{card_id}/confessions",
            json={
                "correction_event_id": corr_zoned,
                "expiry": EXPIRY.isoformat(),
            },
        )
        self.assertEqual(r_zoned.status_code, 403, r_zoned.text)
        self.assertEqual(self._snapshot_and_assessed_counts(card_id), before)

        # Control: campus-wide dean-rivera succeeds (200).
        corr_wide = self._issue_and_fold_correction(
            card_id, legacy_notice, [member], actor_ref="dean-rivera",
        )
        self._sign_in("dean-rivera")
        r_wide = self.client.post(
            f"/api/console/cards/{card_id}/confessions",
            json={
                "correction_event_id": corr_wide,
                "expiry": EXPIRY.isoformat(),
            },
        )
        self.assertEqual(r_wide.status_code, 200, r_wide.text)


if __name__ == "__main__":
    unittest.main()
