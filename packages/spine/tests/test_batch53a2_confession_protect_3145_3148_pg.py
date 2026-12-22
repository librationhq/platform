"""Batch 53A-2 ([P1] #3145, [P1] #3146, [P1] #3148, [P2] #3147) — live PG18
witnesses (real migrations, real `spine_app` role, real TSA anchor, real
`autocommit=False` psycopg3 connections).

Fictional data only (`example.edu`, `555-01xx`).
"""
from __future__ import annotations

import json
import pathlib
import shutil
import sys
import tempfile
import unittest
import uuid
from datetime import datetime, timedelta, timezone

import psycopg
from psycopg.pq import TransactionStatus

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import protect, worker  # noqa: E402
from packages.spine.console.holds import read_holds  # noqa: E402
from packages.spine.notify.confession import (  # noqa: E402
    authorize_confession_send,
    compose_and_approve_confession,
    mint_correction_audience,
)
from packages.spine.notify.correction import (  # noqa: E402
    active_correction_holds,
    reopen_for_correction,
)
from packages.spine.notify.lifecycle import (  # noqa: E402
    resolve_notice,
    withdraw_from_approved_notice,
)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests._approver_seed import seed_approver_cur  # noqa: E402
from packages.spine.tests.test_proof_export import _generate_local_tsa  # noqa: E402

NOW = datetime(2026, 8, 14, 14, 0, tzinfo=timezone.utc)
APP_LOGIN = "batch53a2_spine_app"
APP_PASSWORD = "fictional-53a2-app-pw"


class Batch53A2ConfessionProtectPgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        tsa = tempfile.mkdtemp(prefix="libration-53a2-tsa-")
        cls.addClassCleanup(shutil.rmtree, tsa, ignore_errors=True)
        _generate_local_tsa(tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
        cls.sign = staticmethod(sign)
        cls.ca = (pathlib.Path(tsa) / "ca.crt").read_bytes()
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")
                cur.execute(
                    f"CREATE ROLE {APP_LOGIN} LOGIN PASSWORD '{APP_PASSWORD}' "
                    "NOSUPERUSER NOBYPASSRLS"
                )
                cur.execute(f"GRANT spine_app TO {APP_LOGIN}")
        cls.addClassCleanup(cls._drop_login)

    @classmethod
    def _drop_login(cls):
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                    "WHERE usename = %s",
                    (APP_LOGIN,),
                )
                cur.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")

    def _campus(self, tenant: str, slug: str):
        owner = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(owner.close)
        with owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, %s, true) ON CONFLICT DO NOTHING",
                (tenant, slug, f"{slug} (synthetic)"),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
            seed_approver_cur(cur, tenant, "dean-rivera")
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                "VALUES (%s, 'ops-lead', 'Ops Lead', crypt('fictional-pw', gen_salt('bf'))) "
                "ON CONFLICT (tenant_id, handle) DO UPDATE SET display_name = EXCLUDED.display_name "
                "RETURNING operator_id::text",
                (tenant,),
            )
            op_id = cur.fetchone()[0]
        app_dsn = db_util.DSN.replace("postgres:test@", f"{APP_LOGIN}:{APP_PASSWORD}@")
        app = psycopg.connect(app_dsn, autocommit=True)
        self.addCleanup(app.close)
        with app.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
        return owner, app, {"operator_id": op_id, "handle": "ops-lead"}, app_dsn

    def _connect_default_idle(self, dsn: str, tenant: str, *, use_spine_app: bool = True):
        """Open a REAL default psycopg3 connection (`autocommit=False`, `IDLE`)."""
        conn = psycopg.connect(dsn, autocommit=False)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            if use_spine_app:
                cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
        conn.commit()
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
        return conn

    @staticmethod
    def _card(conn, tenant: str, *, base="active", resolve="verified_resolved",
              protect_state="protect_complete") -> tuple[str, str]:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect, overlay) "
                "VALUES (%s, %s, %s, %s, 'none') RETURNING card_id::text",
                (tenant, base, resolve, protect_state),
            )
            card_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'understand.pipeline_completed', %s)",
                (
                    tenant,
                    card_id,
                    json.dumps({
                        "degraded": False,
                        "_actor": {"type": "ai_run", "ref": "understand.pipeline"},
                    }),
                ),
            )
        fold_staging(conn, tenant_id=tenant)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT event_id::text FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s ORDER BY seq LIMIT 1",
                (tenant, card_id),
            )
            ev_id = cur.fetchone()[0]
        return card_id, ev_id

    @staticmethod
    def _seed_signed_ordinary_notice(conn, tenant: str, card_id: str) -> tuple[str, str, str]:
        member = f"m53a2-{uuid.uuid4().hex[:8]}@example.edu"
        release = f"b53a2-graph/{tenant[-4:]}"
        thresholds = {
            "depth_bound": 2,
            "doubt_expansion": {"doubt": False},
            "freshness_threshold_seconds": 86400,
            "ontology_release": "ont/v1",
            "rules_applied": [],
            "doubt_expansion_ceiling": {
                "consumed": False,
                "ratified_value": "10pct",
                "why": "not consumed",
            },
            "magnitude_seeds": {
                "consumed": False,
                "ratified_value": "5pct",
                "why": "not consumed",
            },
        }
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s, 'graph', 'fixture', '2026-08-14', "
                "'batch 53a2 fixture') ON CONFLICT (release_id) DO NOTHING",
                (release,),
            )
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
                "relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'space-53a2', 'residence', %s, 'sis.housing', %s, %s) "
                "RETURNING membership_id::text",
                (tenant, member, NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW),
            )
            mem_id = cur.fetchone()[0]
            trace = [{"reason_refs": [mem_id], "high_need": False}]
            cur.execute(
                "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
                "criteria_version, graph_release_ref, memberships_digest, "
                "threshold_versions, recipient_count, inclusion_traces, harm_correction) "
                "VALUES (%s, %s, 'criteria/v1', %s, %s, %s::jsonb, 1, %s::jsonb, false) "
                "RETURNING snapshot_id::text",
                (tenant, card_id, release, b"\x00" * 32, json.dumps(thresholds), json.dumps(trace)),
            )
            snap_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s, 0, 'served') ON CONFLICT DO NOTHING",
                (tenant, card_id),
            )
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                "reason, rendering_hash, artifact) VALUES (%s, %s, 'dean-rivera', "
                "'ordinary signed', '\\x00'::bytea, %s::jsonb) RETURNING approval_id::text",
                (tenant, card_id, json.dumps({"snapshot_id": snap_id})),
            )
            appr_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, "
                "owner_ref, approval_id, expiry, harm_correction) "
                "VALUES (%s, %s, 0, 'notice_resolved', 'ops-lead', %s, "
                "now() + interval '2 days', false) RETURNING notice_id::text",
                (tenant, card_id, appr_id),
            )
            notice_id = cur.fetchone()[0]
        return member, snap_id, notice_id

    @staticmethod
    def _seed_confession_snapshot(conn, tenant: str, card_id: str) -> tuple[str, str]:
        member = f"m53a2-c-{uuid.uuid4().hex[:8]}@example.edu"
        release = f"b53a2-graph/{tenant[-4:]}"
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s, 'graph', 'fixture', '2026-08-14', "
                "'batch 53a2 fixture') ON CONFLICT (release_id) DO NOTHING",
                (release,),
            )
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
                "relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'space-53a2', 'residence', %s, 'sis.housing', %s, %s) "
                "RETURNING membership_id::text",
                (tenant, member, NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW),
            )
            mem_id = cur.fetchone()[0]
            trace = [{"reason_refs": [mem_id], "high_need": False}]
            cur.execute(
                "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
                "criteria_version, graph_release_ref, memberships_digest, "
                "threshold_versions, recipient_count, inclusion_traces, harm_correction) "
                "VALUES (%s, %s, 'criteria/v1', %s, %s, '{}', 1, %s::jsonb, true) "
                "RETURNING snapshot_id::text",
                (tenant, card_id, release, b"\x00" * 32, json.dumps(trace)),
            )
            snap_id = cur.fetchone()[0]
        return member, snap_id

    def test_3145_doctored_harmed_recipients_refused_without_sealing(self):
        tenant = "00000000-0000-4000-8000-0000000053a1"
        owner, app, authorizer, _ = self._campus(tenant, "b53a2-3145")
        card, ev_id = self._card(owner, tenant)
        member, _, orig_notice = self._seed_signed_ordinary_notice(owner, tenant, card)
        expiry = datetime.now(timezone.utc) + timedelta(days=2)

        with owner.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.impact_snapshots WHERE tenant_id = %s AND card_id = %s",
                (tenant, card),
            )
            snaps_before = cur.fetchone()[0]

        # Direct mint_correction_audience refusals
        for bad in (
            {member: "note"},
            member,
            42,
            True,
            [member, ""],
            [member, "   "],
            [member, "\u200b"],
            [member, "line1\nline2"],
            [member, 123],
        ):
            with self.subTest(direct=repr(bad)):
                with self.assertRaises(ValueError):
                    mint_correction_audience(
                        app,
                        tenant_id=tenant,
                        card_id=card,
                        corrected_notice_id=orig_notice,
                        harmed_recipients=bad,
                    )

        # Doctored sealed correction.issued events through authorize_confession_send
        for label, bad_harmed in (
            ("dict", {member: "note"}),
            ("bare_str", "m1"),
            ("int", 42),
            ("mixed_blank", [member, ""]),
            ("mixed_zwsp", [member, "\u200b"]),
            ("mixed_newline", [member, "other\nspoof"]),
            ("mixed_int", [member, 123]),
        ):
            with self.subTest(sealed=label):
                with owner.cursor() as cur:
                    cur.execute(
                        "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                        "VALUES (%s, %s, 'correction.issued', %s::jsonb)",
                        (
                            tenant,
                            card,
                            json.dumps({
                                "corrects_event_id": ev_id,
                                "corrects_notice_id": orig_notice,
                                "reason": "doctored payload test",
                                "harmed_recipients": bad_harmed,
                                "_actor": {"type": "human", "ref": "dean-rivera"},
                            }),
                        ),
                    )
                fold_staging(owner, tenant_id=tenant)
                with owner.cursor() as cur:
                    cur.execute(
                        "SELECT event_id::text FROM spine.events "
                        "WHERE tenant_id = %s AND card_id = %s AND literal = 'correction.issued' "
                        "ORDER BY seq DESC LIMIT 1",
                        (tenant, card),
                    )
                    corr_ev = cur.fetchone()[0]
                with self.assertRaises(ValueError):
                    authorize_confession_send(
                        app,
                        tenant_id=tenant,
                        card_id=card,
                        correction_event_id=corr_ev,
                        expiry=expiry,
                        authorizer=authorizer,
                    )

        with owner.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.impact_snapshots WHERE tenant_id = %s AND card_id = %s",
                (tenant, card),
            )
            self.assertEqual(cur.fetchone()[0], snaps_before)

    def test_3146_reopen_and_mint_commit_on_default_autocommit_false_idle_and_nest_in_tx(self):
        tenant = "00000000-0000-4000-8000-0000000053a2"
        owner, _app, _authorizer, app_dsn = self._campus(tenant, "b53a2-3146")

        # 1. reopen_for_correction on default autocommit=False, IDLE commits cleanly
        card_reopen, _ = self._card(owner, tenant, base="resolved")
        conn1 = self._connect_default_idle(app_dsn, tenant)
        res = reopen_for_correction(
            conn1,
            tenant_id=tenant,
            card_id=card_reopen,
            actor_ref="dean-rivera",
            reason="reopen durability witness",
        )
        self.assertEqual(res["base"], "reopened_for_correction")
        self.assertEqual(conn1.info.transaction_status, TransactionStatus.IDLE)
        conn1.close()  # No manual commit!

        # Verify on independent connection that reopen persisted
        with owner.cursor() as cur:
            cur.execute(
                "SELECT base, prior_terminal FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s",
                (tenant, card_reopen),
            )
            self.assertEqual(cur.fetchone(), ("reopened_for_correction", "resolved"))

        # Refusal on autocommit=False, IDLE leaves connection IDLE
        card_active, _ = self._card(owner, tenant, base="active")
        conn_refuse = self._connect_default_idle(app_dsn, tenant)
        with self.assertRaises(ValueError):
            reopen_for_correction(
                conn_refuse,
                tenant_id=tenant,
                card_id=card_active,
                actor_ref="dean-rivera",
                reason="cannot reopen active card",
            )
        self.assertEqual(conn_refuse.info.transaction_status, TransactionStatus.IDLE)

        # 2. mint_correction_audience on default autocommit=False, IDLE commits cleanly
        member, _, orig_notice = self._seed_signed_ordinary_notice(owner, tenant, card_active)
        conn2 = self._connect_default_idle(app_dsn, tenant)
        snap_id = mint_correction_audience(
            conn2,
            tenant_id=tenant,
            card_id=card_active,
            corrected_notice_id=orig_notice,
            harmed_recipients=[member],
        )
        self.assertEqual(conn2.info.transaction_status, TransactionStatus.IDLE)
        conn2.close()  # No manual commit!

        # Verify on independent connection that snapshot & impact.assessed persisted
        with owner.cursor() as cur:
            cur.execute(
                "SELECT harm_correction, recipient_count FROM spine.impact_snapshots "
                "WHERE tenant_id = %s AND snapshot_id = %s",
                (tenant, snap_id),
            )
            self.assertEqual(cur.fetchone(), (True, 1))

        # Refusal on mint_correction_audience leaves autocommit=False conn IDLE
        conn_mint_refuse = self._connect_default_idle(app_dsn, tenant)
        with self.assertRaises(ValueError):
            mint_correction_audience(
                conn_mint_refuse,
                tenant_id=tenant,
                card_id=card_active,
                corrected_notice_id=orig_notice,
                harmed_recipients=["ghost-53a2@example.edu"],
            )
        self.assertEqual(conn_mint_refuse.info.transaction_status, TransactionStatus.IDLE)

        # 3. Caller-managed INTRANS rollback undoes both reopen & mint atomically
        card_nest, _ = self._card(owner, tenant, base="resolved")
        conn_nest = self._connect_default_idle(app_dsn, tenant)
        with self.assertRaisesRegex(RuntimeError, "caller abort"):
            with conn_nest.transaction():
                reopen_for_correction(
                    conn_nest,
                    tenant_id=tenant,
                    card_id=card_nest,
                    actor_ref="dean-rivera",
                    reason="nested rollback witness",
                )
                self.assertEqual(conn_nest.info.transaction_status, TransactionStatus.INTRANS)
                raise RuntimeError("caller abort")
        self.assertEqual(conn_nest.info.transaction_status, TransactionStatus.IDLE)
        with owner.cursor() as cur:
            cur.execute(
                "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (tenant, card_nest),
            )
            self.assertEqual(cur.fetchone()[0], "resolved")

    def test_3148_direct_c1b_recall_rejected_reuse_and_orphan_discharge_unblock_terminal(self):
        tenant = "00000000-0000-4000-8000-0000000053a3"
        owner, app, authorizer, _ = self._campus(tenant, "b53a2-3148")
        expiry = datetime.now(timezone.utc) + timedelta(days=2)

        # Scenario A: direct-C1b recall -> retry reuses slot -> completes cleanly
        card_a, _ = self._card(owner, tenant, protect_state="protect_complete")
        with owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s, 0, 'served')",
                (tenant, card_a),
            )
        member_a, snap_a = self._seed_confession_snapshot(owner, tenant, card_a)
        n1 = compose_and_approve_confession(
            app,
            tenant_id=tenant,
            card_id=card_a,
            confession_snapshot_id=snap_a,
            approver_ref="dean-rivera",
            reason="first direct C1b confession",
            authorizer=authorizer,
            expiry=expiry,
            correction_event_id=None,
        )
        withdraw_from_approved_notice(
            app,
            tenant_id=tenant,
            notice_id=n1,
            actor_ref="dean-rivera",
            reason="recalled direct C1b confession",
        )
        n2 = compose_and_approve_confession(
            app,
            tenant_id=tenant,
            card_id=card_a,
            confession_snapshot_id=snap_a,
            approver_ref="dean-rivera",
            reason="retried direct C1b confession",
            authorizer=authorizer,
            expiry=expiry,
            correction_event_id=None,
        )
        with owner.cursor() as cur:
            cur.execute(
                "SELECT audience_idx FROM spine.audiences "
                "WHERE tenant_id = %s AND card_id = %s ORDER BY audience_idx",
                (tenant, card_a),
            )
            self.assertEqual([r[0] for r in cur.fetchall()], [0, 1])
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', expiry = %s "
                "WHERE tenant_id = %s AND notice_id = %s",
                (expiry, tenant, n2),
            )
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
                "recipient_ref, channel, state) VALUES (%s, %s, %s, 'sms', 'gateway_accepted')",
                (tenant, n2, member_a),
            )
        resolve_notice(
            app,
            tenant_id=tenant,
            notice_id=n2,
            actor_ref="dean-rivera",
            reason="direct C1b reached harmed person",
        )
        out_a = worker.beat(
            owner, tenant_id=tenant, sign=self.sign, trusted_ca_pem=self.ca, now=NOW,
        )
        self.assertEqual(out_a["errors"], {}, out_a)
        with owner.cursor() as cur:
            cur.execute(
                "SELECT base, protect FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (tenant, card_a),
            )
            self.assertEqual(cur.fetchone(), ("resolved", "protect_complete"))

        # Scenario B: rejected direct-C1b draft slot is reused on retry ->
        # completes with told_first=True -> complete_protect() succeeds cleanly
        card_b, _ = self._card(owner, tenant, protect_state="guiding")
        member_b, snap_b = self._seed_confession_snapshot(owner, tenant, card_b)
        with owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s, 0, 'served'), (%s, %s, 1, 'unserved')",
                (tenant, card_b, tenant, card_b),
            )
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, "
                "owner_ref, harm_correction, correction_event_id) "
                "VALUES (%s, %s, 1, 'rejected', 'ops-lead', true, NULL)",
                (tenant, card_b),
            )
        n_b = compose_and_approve_confession(
            app,
            tenant_id=tenant,
            card_id=card_b,
            confession_snapshot_id=snap_b,
            approver_ref="dean-rivera",
            reason="retry over rejected draft",
            authorizer=authorizer,
            expiry=expiry,
            correction_event_id=None,
        )
        with owner.cursor() as cur:
            cur.execute(
                "SELECT audience_idx FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                (tenant, n_b),
            )
            self.assertEqual(cur.fetchone()[0], 1)
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', expiry = %s "
                "WHERE tenant_id = %s AND notice_id = %s",
                (expiry, tenant, n_b),
            )
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
                "recipient_ref, channel, state) VALUES (%s, %s, %s, 'sms', 'gateway_accepted')",
                (tenant, n_b, member_b),
            )
        resolve_notice(
            app,
            tenant_id=tenant,
            notice_id=n_b,
            actor_ref="dean-rivera",
            reason="retried rejected draft reached harmed person",
        )
        with owner.cursor() as cur:
            cur.execute(
                "SELECT base, protect FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (tenant, card_b),
            )
            self.assertEqual(cur.fetchone(), ("active", "protect_complete"))

        # Scenario C (HR-2 fail-closed): an unrelated completed direct-C1b
        # confession (Alice on slot 1, resolved + folded + told_first=True)
        # MUST NOT allow discharging a later unconfessed withdrawn direct-C1b
        # slot (Bob on slot 2, correction_event_id IS NULL).
        card_c, _ = self._card(owner, tenant, protect_state="guiding")
        alice_c, snap_alice = self._seed_confession_snapshot(owner, tenant, card_c)
        with owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s, 1, 'unserved'), (%s, %s, 2, 'unserved')",
                (tenant, card_c, tenant, card_c),
            )
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                "reason, rendering_hash, artifact) VALUES (%s, %s, 'dean-rivera', "
                "'alice direct confession', '\\x00'::bytea, %s::jsonb) RETURNING approval_id",
                (tenant, card_c, json.dumps({"snapshot_id": snap_alice})),
            )
            appr_alice = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, "
                "owner_ref, approval_id, expiry, harm_correction, correction_event_id) "
                "VALUES (%s, %s, 1, 'notice_active', 'ops-lead', %s, %s, true, NULL) "
                "RETURNING notice_id::text",
                (tenant, card_c, appr_alice, expiry),
            )
            n_alice = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
                "recipient_ref, channel, state) VALUES (%s, %s, %s, 'sms', 'gateway_accepted')",
                (tenant, n_alice, alice_c),
            )
            # Bob's withdrawn direct-C1b confession on slot 2 (zero deliveries, never told)
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, "
                "owner_ref, harm_correction, correction_event_id) "
                "VALUES (%s, %s, 2, 'withdrawn', 'ops-lead', true, NULL)",
                (tenant, card_c),
            )

        resolve_notice(
            app,
            tenant_id=tenant,
            notice_id=n_alice,
            actor_ref="dean-rivera",
            reason="alice reached",
        )
        fold_staging(owner, tenant_id=tenant)

        # Attempting to discharge Bob's unconfessed direct-C1b slot 2 MUST FAIL CLOSED!
        with self.assertRaisesRegex(ValueError, "harm_correction"):
            protect.discharge_audience(
                app,
                tenant_id=tenant,
                card_id=card_c,
                audience_idx=2,
                actor_ref="dean-rivera",
                reason="unrelated alice confession must not discharge bob slot",
            )
        with owner.cursor() as cur:
            cur.execute(
                "SELECT status FROM spine.audiences "
                "WHERE tenant_id = %s AND card_id = %s AND audience_idx = 2",
                (tenant, card_c),
            )
            self.assertEqual(cur.fetchone()[0], "unserved")
            cur.execute(
                "SELECT base, protect FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (tenant, card_c),
            )
            self.assertEqual(cur.fetchone(), ("active", "guiding"))

    def test_3147_lineage_parity_active_holds_and_event_approval_uuid(self):
        tenant = "00000000-0000-4000-8000-0000000053a4"
        owner, app, _authorizer, _ = self._campus(tenant, "b53a2-3147")
        expiry = datetime.now(timezone.utc) + timedelta(days=2)

        # Part 1: clearing mutable spine.notices.harm_correction on an ended
        # direct-C1b confession MUST NOT drop active_correction_holds()!
        card_h, _ = self._card(owner, tenant, protect_state="protect_complete")
        _member_h, snap_h = self._seed_confession_snapshot(owner, tenant, card_h)
        with owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s, 0, 'served')",
                (tenant, card_h),
            )
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                "reason, rendering_hash, artifact) VALUES (%s, %s, 'dean-rivera', "
                "'direct confession', '\\x00'::bytea, %s::jsonb) RETURNING approval_id",
                (tenant, card_h, json.dumps({"snapshot_id": snap_h})),
            )
            appr_h = cur.fetchone()[0]
            # Notice ended (`notice_resolved`) with mutable harm_correction tampered FALSE
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, "
                "owner_ref, approval_id, expiry, harm_correction, correction_event_id) "
                "VALUES (%s, %s, 0, 'notice_resolved', 'ops-lead', %s, %s, false, NULL) "
                "RETURNING notice_id::text",
                (tenant, card_h, appr_h, expiry),
            )
            tampered_notice = cur.fetchone()[0]

        holds = active_correction_holds(app, tenant_id=tenant, card_id=card_h)
        self.assertEqual(len(holds), 1)
        self.assertEqual(holds[0]["notice_id"], tampered_notice)
        self.assertEqual(holds[0]["reason"], "reach_unreadable")
        card_holds = read_holds(app, tenant_id=tenant, card_id=card_h)
        self.assertEqual([(h.notice_id, h.reason) for h in card_holds.correction_holds],
                         [(tampered_notice, "reach_unreadable")])
        out = worker.beat(
            owner, tenant_id=tenant, sign=self.sign, trusted_ca_pem=self.ca, now=NOW,
        )
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(out["terminal"]["resolved"], 0)
        with owner.cursor() as cur:
            cur.execute(
                "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (tenant, card_h),
            )
            self.assertEqual(cur.fetchone()[0], "active")

        # Part 2: protect._EVENT_APPROVAL_UUID with non-UUID approval_id MUST NOT
        # mask a valid UUID in superseded_approval_id (real PG18 evaluation +
        # real discharge_audience refusal)!
        card_p, _ = self._card(owner, tenant, protect_state="guiding")
        _, snap_p = self._seed_confession_snapshot(owner, tenant, card_p)
        with owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s, 1, 'unserved')",
                (tenant, card_p),
            )
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                "reason, rendering_hash, artifact) VALUES (%s, %s, 'dean-rivera', "
                "'recalled confession', '\\x00'::bytea, %s::jsonb) RETURNING approval_id::text",
                (tenant, card_p, json.dumps({"snapshot_id": snap_p})),
            )
            appr_p = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, "
                "owner_ref, approval_id, harm_correction, correction_event_id) "
                "VALUES (%s, %s, 1, 'withdrawn', 'ops-lead', NULL, false, NULL) "
                "RETURNING notice_id::text",
                (tenant, card_p),
            )
            nid_p = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'notice.withdrawn', %s::jsonb)",
                (
                    tenant,
                    card_p,
                    json.dumps({
                        "notice_id": nid_p,
                        "approval_id": "not-a-uuid",
                        "superseded_approval_id": appr_p,
                        "reason": "recalled",
                        "_actor": {"type": "human", "ref": "dean-rivera"},
                    }),
                ),
            )
            # Direct PG18 SQL expression check across key combinations
            u1 = "11111111-1111-4111-8111-111111111111"
            u2 = "22222222-2222-4222-8222-222222222222"
            for payload_obj, expected in (
                ({"approval_id": "not-a-uuid", "superseded_approval_id": u2}, u2),
                ({"approval_id": "   ", "superseded_approval_id": u2}, u2),
                ({"approval_id": u1, "superseded_approval_id": u2}, u1),
                ({"approval_id": "bad", "superseded_approval_id": "also-bad"}, None),
            ):
                cur.execute(
                    f"SELECT ({protect._EVENT_APPROVAL_UUID})::text "
                    "FROM (SELECT %s::jsonb AS payload) ev",
                    (json.dumps(payload_obj),),
                )
                self.assertEqual(cur.fetchone()[0], expected)

        with self.assertRaisesRegex(ValueError, "harm_correction"):
            protect.discharge_audience(
                app,
                tenant_id=tenant,
                card_id=card_p,
                audience_idx=1,
                actor_ref="dean-rivera",
                reason="non-UUID approval_id must not mask confession superseded_approval_id",
            )


if __name__ == "__main__":
    unittest.main()
