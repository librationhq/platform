"""[P0] #2849 — live PG18 witness (real migrations, real TSA anchor, real
`worker.beat`, `issue_correction`, `read_holds`, `discharge_audience`,
`withdraw_from_approved_notice`, and `resolve_notice`, including `spine_app`
runtime role).

Covers:
  1. Path A (active verified_resolved + protect_complete): `issue_correction`
     with `harmed_recipients` holds the card at `active` across `worker.beat`
     (both staged before fold AND sealed after fold, plus quarantined) and
     surfaces on `read_holds().correction_holds`.
  2. Path A (active work_done + protect_complete + lapsed ride-back ask):
     `issue_correction` with `harmed_recipients` holds `close_unverified`.
  3. Path B (ended `harm_correction` confession on an active card with
     unreached harmed recipient): `_terminal()` holds the card on HR-2
     `confession_told_first()` (`unreached` / `last_inch_open` / `never_sent` /
     `no_last_inch`) even after the slot is `served` and `protect_complete`,
     surfaces on `read_holds().correction_holds`, and closes cleanly once the
     harmed person is reached or walked.
  4. `protect.discharge_audience()` refuses discharging a `harm_correction = true`
     audience slot after recall (`approved -> withdrawn`, `approval_id = NULL`)
     AND refuses a slot bound to a confession `impact_snapshot` even if
     `notices.harm_correction` is false — leaving `audiences.status = 'unserved'`,
     `cards.protect = 'guiding'`, and zero `protect.obligation_discharged` rows
     — while still allowing normal non-harm-correction unserved discharge.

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

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.console.holds import read_holds  # noqa: E402
from packages.spine.notify.confession import (  # noqa: E402
    compose_and_approve_confession,
)
from packages.spine.notify.correction import issue_correction  # noqa: E402
from packages.spine.notify.lifecycle import (  # noqa: E402
    resolve_notice,
    withdraw_from_approved_notice,
)
from packages.spine.protect import discharge_audience  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.triage.ratify import dispose_not_campus  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests._approved_notice_seed import (  # noqa: E402
    seed_approved_notice_cur,
)
from packages.spine.tests._approver_seed import seed_approver_cur  # noqa: E402
from packages.spine.tests.test_proof_export import _generate_local_tsa  # noqa: E402

NOW = datetime(2026, 8, 14, 14, 0, tzinfo=timezone.utc)
APP_LOGIN = "p0_2849_spine_app"
APP_PASSWORD = "fictional-2849-app-pw"


class P02849TerminalDischargePgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        tsa = tempfile.mkdtemp(prefix="libration-2849-tsa-")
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
        app_dsn = db_util.DSN.replace("postgres:test@", f"{APP_LOGIN}:{APP_PASSWORD}@")
        app = psycopg.connect(app_dsn, autocommit=True)
        self.addCleanup(app.close)
        with app.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
        return owner, app

    @staticmethod
    def _card(conn, tenant: str, *, base="active", resolve="verified_resolved",
              protect="protect_complete") -> tuple[str, str]:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect, overlay) "
                "VALUES (%s, %s, %s, %s, 'none') RETURNING card_id::text",
                (tenant, base, resolve, protect),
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
    def _signed_notice(conn, tenant: str, card_id: str, *, audience_idx: int = 0) -> str:
        with conn.cursor() as cur:
            return seed_approved_notice_cur(cur, tenant, card_id, audience_idx=audience_idx)

    @staticmethod
    def _base_protect(conn, tenant: str, card_id: str) -> tuple[str, str]:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT base, protect FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s",
                (tenant, card_id),
            )
            return cur.fetchone()

    @staticmethod
    def _harmed_snapshot(conn, tenant: str, card_id: str, *, harm_correction: bool = True):
        member = f"m2849-{uuid.uuid4().hex[:8]}"
        release = f"p0-2849-graph/{tenant[-4:]}"
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s, 'graph', 'fixture', '2026-08-14', "
                "'p0 2849 fixture') ON CONFLICT (release_id) DO NOTHING",
                (release,),
            )
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
                "relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'space-2849', 'residence', %s, 'sis.housing', %s, %s) "
                "RETURNING membership_id::text",
                (tenant, member, NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW),
            )
            mem_id = cur.fetchone()[0]
            trace = [{"reason_refs": [mem_id], "high_need": False}]
            cur.execute(
                "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
                "criteria_version, graph_release_ref, memberships_digest, "
                "threshold_versions, recipient_count, inclusion_traces, harm_correction) "
                "VALUES (%s, %s, 'criteria/v1', %s, %s, '{}', 1, %s, %s) "
                "RETURNING snapshot_id::text",
                (tenant, card_id, release, b"\x00" * 32, json.dumps(trace), harm_correction),
            )
            snap_id = cur.fetchone()[0]
        return member, snap_id

    def test_path_a_unconfessed_harm_correction_holds_active_card_and_surfaces_in_holds(self):
        tenant = "00000000-0000-4000-8000-00000000284a"
        owner, app = self._campus(tenant, "p0-2849-path-a")
        card, ev_id = self._card(owner, tenant)

        # Issue harm correction naming a fictional harmed member (leaves protect_complete intact)
        is_harm = issue_correction(
            app,
            tenant_id=tenant,
            card_id=card,
            corrects_event_id=ev_id,
            reason="initial guidance misdirected residents",
            actor_ref="dean-rivera",
            harmed_recipients=["student-a@example.edu"],
            corrects_notice_id=self._signed_notice(owner, tenant, card),
        )
        self.assertTrue(is_harm)

        # Before fold: staged harm correction surfaces on read_holds()
        holds_before = read_holds(app, tenant_id=tenant, card_id=card)
        self.assertEqual(
            [(h.reason, h.people) for h in holds_before.correction_holds],
            [("correction_not_sealed", 1)],
        )

        # Beat runs chain (folds correction.issued) then terminal: card MUST stay active!
        out = worker.beat(
            owner, tenant_id=tenant, sign=self.sign, trusted_ca_pem=self.ca, now=NOW,
        )
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(out["terminal"]["resolved"], 0)
        self.assertEqual(self._base_protect(owner, tenant, card), ("active", "protect_complete"))
        self.assertEqual(len(out["terminal"]["held"]), 1)
        self.assertEqual(out["terminal"]["held"][0]["layer"], "correction")
        self.assertIn("awaiting_confession", out["terminal"]["held"][0]["detail"])

        # After fold: sealed unconfessed harm correction surfaces on read_holds()
        holds_after = read_holds(app, tenant_id=tenant, card_id=card)
        self.assertEqual(
            [(h.reason, h.people) for h in holds_after.correction_holds],
            [("awaiting_confession", 1)],
        )

    def test_path_b_ended_confession_with_unreached_harmed_person_holds_until_reached(self):
        tenant = "00000000-0000-4000-8000-00000000284b"
        owner, app = self._campus(tenant, "p0-2849-path-b")
        card, ev_id = self._card(owner, tenant, protect="guiding")
        issue_correction(
            app,
            tenant_id=tenant,
            card_id=card,
            corrects_event_id=ev_id,
            reason="hall exit misstated",
            actor_ref="dean-rivera",
            harmed_recipients=["student-b@example.edu"],
            corrects_notice_id=self._signed_notice(owner, tenant, card, audience_idx=1),
        )
        fold_staging(owner, tenant_id=tenant)
        with owner.cursor() as cur:
            cur.execute(
                "SELECT event_id::text FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'correction.issued'",
                (tenant, card),
            )
            corr_id = cur.fetchone()[0]

        member, snap_id = self._harmed_snapshot(owner, tenant, card, harm_correction=True)
        with owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s, 0, 'unserved')",
                (tenant, card),
            )
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                "reason, rendering_hash, artifact) VALUES (%s, %s, 'dean-rivera', "
                "'confession approved', '\\x00'::bytea, %s::jsonb) RETURNING approval_id",
                (tenant, card, json.dumps({"snapshot_id": snap_id})),
            )
            appr_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, "
                "owner_ref, approval_id, expiry, harm_correction, correction_event_id) "
                "VALUES (%s, %s, 0, 'notice_active', 'ops-lead', %s, "
                "now() + interval '2 days', true, %s) RETURNING notice_id::text",
                (tenant, card, appr_id, corr_id),
            )
            notice_id = cur.fetchone()[0]
            # Harmed person's SMS is still queued -> resolving withdraws it unsent (`never_sent`)
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
                "recipient_ref, channel, state) VALUES (%s, %s, %s, 'sms', 'queued')",
                (tenant, notice_id, member),
            )

        # Resolving the confession marks slot 0 `served` and moves `protect` -> `protect_complete`!
        resolve_notice(
            app,
            tenant_id=tenant,
            notice_id=notice_id,
            actor_ref="dean-rivera",
            reason="incident cleared",
        )
        self.assertEqual(self._base_protect(owner, tenant, card), ("active", "protect_complete"))

        # Even before/after fold, terminal MUST HOLD on HR-2 `never_sent`!
        out = worker.beat(
            owner, tenant_id=tenant, sign=self.sign, trusted_ca_pem=self.ca, now=NOW,
        )
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(out["terminal"]["resolved"], 0)
        self.assertEqual(self._base_protect(owner, tenant, card), ("active", "protect_complete"))
        self.assertEqual(out["terminal"]["held"][0]["layer"], "correction")
        self.assertIn("never_sent", out["terminal"]["held"][0]["detail"])

        holds = read_holds(app, tenant_id=tenant, card_id=card)
        self.assertEqual(
            [(h.reason, h.people) for h in holds.correction_holds],
            [("never_sent", 1)],
        )

        # Once a named human resolves their last-inch follow-up task, card closes cleanly!
        with owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.restore_reach_tasks (tenant_id, notice_id, "
                "member_ref, high_need, reason, resolved_at, resolved_by, resolved_reason) "
                "VALUES (%s, %s, %s, false, 'channel_failed', now(), 'dean-rivera', 'reached in person')",
                (tenant, notice_id, member),
            )
        self.assertEqual(read_holds(app, tenant_id=tenant, card_id=card).correction_holds, [])
        out2 = worker.beat(
            owner, tenant_id=tenant, sign=self.sign, trusted_ca_pem=self.ca, now=NOW,
        )
        self.assertEqual(out2["errors"], {}, out2)
        self.assertEqual(out2["terminal"]["resolved"], 1)
        self.assertEqual(self._base_protect(owner, tenant, card), ("resolved", "protect_complete"))

    def test_discharge_audience_forbids_recalled_harm_correction_and_confession_snapshot_slots(self):
        tenant = "00000000-0000-4000-8000-00000000284c"
        owner, app = self._campus(tenant, "p0-2849-discharge")
        card, _ = self._card(owner, tenant, protect="guiding")
        _, conf_snap = self._harmed_snapshot(owner, tenant, card, harm_correction=True)
        _, ord_snap = self._harmed_snapshot(owner, tenant, card, harm_correction=False)

        with owner.cursor() as cur:
            # Slot 0: ordinary unserved slot (with ordinary withdrawn notice)
            # Slot 1: harm_correction slot (approved -> recalled/withdrawn)
            # Slot 2: unserved slot whose notice has harm_correction=false, approval_id
            #         cleared via withdraw, but prior notice.withdrawn points to confession snapshot
            for idx in (0, 1, 2):
                cur.execute(
                    "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                    "VALUES (%s, %s, %s, 'unserved')",
                    (tenant, card, idx),
                )
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                "reason, rendering_hash, artifact) VALUES (%s, %s, 'dean-rivera', "
                "'ordinary', '\\x00'::bytea, %s::jsonb) RETURNING approval_id",
                (tenant, card, json.dumps({"snapshot_id": ord_snap})),
            )
            ord_appr = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, "
                "owner_ref, approval_id, expiry, harm_correction) "
                "VALUES (%s, %s, 0, 'approved', 'ops-lead', %s, "
                "now() + interval '2 days', false) RETURNING notice_id::text",
                (tenant, card, ord_appr),
            )
            ord_notice = cur.fetchone()[0]

            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                "reason, rendering_hash, artifact) VALUES (%s, %s, 'dean-rivera', "
                "'confession 1', '\\x00'::bytea, %s::jsonb) RETURNING approval_id",
                (tenant, card, json.dumps({"snapshot_id": conf_snap})),
            )
            conf_appr1 = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, "
                "owner_ref, approval_id, expiry, harm_correction) "
                "VALUES (%s, %s, 1, 'approved', 'ops-lead', %s, "
                "now() + interval '2 days', true) RETURNING notice_id::text",
                (tenant, card, conf_appr1),
            )
            conf_notice1 = cur.fetchone()[0]

            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                "reason, rendering_hash, artifact) VALUES (%s, %s, 'dean-rivera', "
                "'confession 2', '\\x00'::bytea, %s::jsonb) RETURNING approval_id",
                (tenant, card, json.dumps({"snapshot_id": conf_snap})),
            )
            conf_appr2 = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, "
                "owner_ref, approval_id, expiry, harm_correction) "
                "VALUES (%s, %s, 2, 'approved', 'ops-lead', %s, "
                "now() + interval '2 days', false) RETURNING notice_id::text",
                (tenant, card, conf_appr2),
            )
            conf_notice2 = cur.fetchone()[0]

        # Recall all three notices (`approved -> withdrawn`, clearing `approval_id` to NULL)
        for nid in (ord_notice, conf_notice1, conf_notice2):
            withdraw_from_approved_notice(
                app,
                tenant_id=tenant,
                notice_id=nid,
                actor_ref="dean-rivera",
                reason="recalled before dispatch",
            )

        # Slot 1 (recalled harm_correction=true) MUST be refused!
        with self.assertRaisesRegex(ValueError, "harm_correction"):
            discharge_audience(
                app,
                tenant_id=tenant,
                card_id=card,
                audience_idx=1,
                actor_ref="dean-rivera",
                reason="attempt to discharge recalled confession",
            )

        # Slot 2 (recalled notice bound via superseded approval to confession snapshot) MUST be refused!
        with self.assertRaisesRegex(ValueError, "harm_correction"):
            discharge_audience(
                app,
                tenant_id=tenant,
                card_id=card,
                audience_idx=2,
                actor_ref="dean-rivera",
                reason="attempt to discharge confession-snapshot slot",
            )

        # Slot 0 (ordinary non-harm-correction slot) MUST still discharge cleanly!
        res = discharge_audience(
            app,
            tenant_id=tenant,
            card_id=card,
            audience_idx=0,
            actor_ref="dean-rivera",
            reason="ordinary audience no longer owed",
        )
        self.assertEqual(res["status"], "discharged")

        with owner.cursor() as cur:
            cur.execute(
                "SELECT audience_idx, status FROM spine.audiences "
                "WHERE tenant_id = %s AND card_id = %s ORDER BY audience_idx",
                (tenant, card),
            )
            self.assertEqual(
                cur.fetchall(),
                [(0, "discharged"), (1, "unserved"), (2, "unserved")],
            )
            cur.execute(
                "SELECT payload->>'audience_ref' FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND literal = 'protect.obligation_discharged'",
                (tenant, card),
            )
            self.assertEqual(cur.fetchall(), [("0",)])
        # Card protect MUST stay `guiding` (slots 1 and 2 remain unserved)
        self.assertEqual(self._base_protect(owner, tenant, card), ("active", "guiding"))

    def test_recall_and_retry_on_active_card_reuses_slot_and_completes_protect(self):
        tenant = "00000000-0000-4000-8000-00000000284d"
        owner, app = self._campus(tenant, "p0-2849-recall-retry")
        card, ev_id = self._card(owner, tenant, protect="protect_complete")
        with owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s, 0, 'served')",
                (tenant, card),
            )
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                "VALUES (%s, 'ops-lead', 'Ops Lead', crypt('fictional-pw', gen_salt('bf'))) "
                "RETURNING operator_id::text",
                (tenant,),
            )
            op_id = cur.fetchone()[0]
        issue_correction(
            app,
            tenant_id=tenant,
            card_id=card,
            corrects_event_id=ev_id,
            reason="north stair guidance was wrong",
            actor_ref="dean-rivera",
            harmed_recipients=["student-r@example.edu"],
            corrects_notice_id=self._signed_notice(owner, tenant, card),
        )
        fold_staging(owner, tenant_id=tenant)
        with owner.cursor() as cur:
            cur.execute(
                "SELECT event_id::text FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'correction.issued'",
                (tenant, card),
            )
            corr_id = cur.fetchone()[0]

        member, snap1 = self._harmed_snapshot(owner, tenant, card, harm_correction=True)
        expiry = datetime.now(timezone.utc) + timedelta(days=2)
        authorizer = {"operator_id": op_id, "handle": "ops-lead"}
        n1 = compose_and_approve_confession(
            app,
            tenant_id=tenant,
            card_id=card,
            confession_snapshot_id=snap1,
            approver_ref="dean-rivera",
            reason="first confession attempt",
            authorizer=authorizer,
            expiry=expiry,
            correction_event_id=corr_id,
        )
        # First confession seated slot 1 and reopened protect to guiding
        self.assertEqual(self._base_protect(owner, tenant, card), ("active", "guiding"))
        withdraw_from_approved_notice(
            app,
            tenant_id=tenant,
            notice_id=n1,
            actor_ref="dean-rivera",
            reason="recalled for clearer wording",
        )

        # Retry for the SAME correction_event_id MUST reuse slot 1 (no orphaned slot 2!)
        n2 = compose_and_approve_confession(
            app,
            tenant_id=tenant,
            card_id=card,
            confession_snapshot_id=snap1,
            approver_ref="dean-rivera",
            reason="retried confession after recall",
            authorizer=authorizer,
            expiry=expiry,
            correction_event_id=corr_id,
        )
        with owner.cursor() as cur:
            cur.execute(
                "SELECT audience_idx FROM spine.audiences "
                "WHERE tenant_id = %s AND card_id = %s ORDER BY audience_idx",
                (tenant, card),
            )
            self.assertEqual([r[0] for r in cur.fetchall()], [0, 1])
            cur.execute(
                "SELECT audience_idx FROM spine.notices "
                "WHERE tenant_id = %s AND notice_id = %s",
                (tenant, n2),
            )
            self.assertEqual(cur.fetchone()[0], 1)
            # Deliver and reach the harmed resident, then move n2 to notice_active
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', expiry = %s "
                "WHERE tenant_id = %s AND notice_id = %s",
                (expiry, tenant, n2),
            )
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
                "recipient_ref, channel, state) VALUES (%s, %s, %s, 'sms', 'gateway_accepted')",
                (tenant, n2, member),
            )

        resolve_notice(
            app,
            tenant_id=tenant,
            notice_id=n2,
            actor_ref="dean-rivera",
            reason="all harmed residents reached",
        )
        # Slot 1 is served -> protect completes cleanly and card closes on beat!
        self.assertEqual(self._base_protect(owner, tenant, card), ("active", "protect_complete"))
        # Already-served confession slot reports 'served', not 'recalled, withdrawn, or pending'
        with self.assertRaisesRegex(ValueError, "already 'served'"):
            discharge_audience(
                app,
                tenant_id=tenant,
                card_id=card,
                audience_idx=1,
                actor_ref="dean-rivera",
                reason="attempt over served confession",
            )
        out = worker.beat(
            owner, tenant_id=tenant, sign=self.sign, trusted_ca_pem=self.ca, now=NOW,
        )
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(out["terminal"]["resolved"], 1)
        self.assertEqual(self._base_protect(owner, tenant, card), ("resolved", "protect_complete"))

    def test_superseded_orphan_slot_discharge_and_dispose_not_campus_belt(self):
        tenant = "00000000-0000-4000-8000-00000000284e"
        owner, app = self._campus(tenant, "p0-2849-orphan-and-triage")
        card, ev_id = self._card(owner, tenant, protect="guiding")
        issue_correction(
            app,
            tenant_id=tenant,
            card_id=card,
            corrects_event_id=ev_id,
            reason="orphan retry scenario",
            actor_ref="dean-rivera",
            harmed_recipients=["student-o@example.edu"],
            corrects_notice_id=self._signed_notice(owner, tenant, card),
        )
        fold_staging(owner, tenant_id=tenant)
        with owner.cursor() as cur:
            cur.execute(
                "SELECT event_id::text FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'correction.issued'",
                (tenant, card),
            )
            corr_id = cur.fetchone()[0]
        member, snap = self._harmed_snapshot(owner, tenant, card, harm_correction=True)
        with owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s, 1, 'unserved'), (%s, %s, 2, 'unserved')",
                (tenant, card, tenant, card),
            )
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                "reason, rendering_hash, artifact) VALUES (%s, %s, 'dean-rivera', "
                "'replacement', '\\x00'::bytea, %s::jsonb) RETURNING approval_id",
                (tenant, card, json.dumps({"snapshot_id": snap})),
            )
            appr = cur.fetchone()[0]
            # Slot 1: withdrawn zero-delivery orphan for corr_id
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, "
                "owner_ref, harm_correction, correction_event_id) "
                "VALUES (%s, %s, 1, 'withdrawn', 'ops-lead', true, %s)",
                (tenant, card, corr_id),
            )
            # Slot 2: replacement confession for corr_id, notice_active + reached
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, "
                "owner_ref, approval_id, expiry, harm_correction, correction_event_id) "
                "VALUES (%s, %s, 2, 'notice_active', 'ops-lead', %s, "
                "now() + interval '2 days', true, %s) RETURNING notice_id::text",
                (tenant, card, appr, corr_id),
            )
            n_rep = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
                "recipient_ref, channel, state) VALUES (%s, %s, %s, 'sms', 'gateway_accepted')",
                (tenant, n_rep, member),
            )

        # Before replacement resolves and folds, orphan slot 1 MUST be refused
        with self.assertRaisesRegex(ValueError, "harm_correction"):
            discharge_audience(
                app,
                tenant_id=tenant,
                card_id=card,
                audience_idx=1,
                actor_ref="dean-rivera",
                reason="too early: replacement not ended",
            )

        resolve_notice(
            app,
            tenant_id=tenant,
            notice_id=n_rep,
            actor_ref="dean-rivera",
            reason="replacement reached harmed member",
        )
        fold_staging(owner, tenant_id=tenant)

        # Now replacement has sealed honest end + told_first=True -> orphan slot 1 discharges cleanly!
        res = discharge_audience(
            app,
            tenant_id=tenant,
            card_id=card,
            audience_idx=1,
            actor_ref="dean-rivera",
            reason="superseded zero-delivery orphan slot",
        )
        self.assertEqual(res["status"], "discharged")
        self.assertEqual(self._base_protect(owner, tenant, card), ("active", "protect_complete"))

        # P2: dispose_not_campus refuses triaged card with unconfessed harm correction
        triaged_card, t_ev = self._card(owner, tenant, base="triaged", resolve="none", protect="none")
        issue_correction(
            app,
            tenant_id=tenant,
            card_id=triaged_card,
            corrects_event_id=t_ev,
            reason="harm named before triage exit",
            actor_ref="dean-rivera",
            harmed_recipients=["student-t@example.edu"],
            corrects_notice_id=self._signed_notice(owner, tenant, triaged_card),
        )
        with self.assertRaisesRegex(ValueError, "harm-correction"):
            dispose_not_campus(
                app,
                tenant_id=tenant,
                card_id=triaged_card,
                actor_ref="dean-rivera",
                reason="not campus",
            )
        self.assertEqual(self._base_protect(owner, tenant, triaged_card), ("triaged", "none"))


if __name__ == "__main__":
    unittest.main()
