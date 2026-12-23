"""Phase 3 [P1] Automatic Harm-Risk Paging Triggers — live PostgreSQL 18 witnesses.

Exercises migration 0172 (`spine.harm_risk_episodes` + widened
`spine.pages.subject_kind`), `packages.spine.harm_risk_paging`,
`packages.spine.paging`, `packages.spine.page_delivery`, and
`packages.spine.worker.beat` end-to-end against real PostgreSQL 18 under the
non-superuser application role `spine_app` (`NOSUPERUSER NOBYPASSRLS`,
`FORCE ROW LEVEL SECURITY`).

Fictional data only (`example.edu`, `555-01xx`).
"""
from __future__ import annotations

import json
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import harm_risk_paging as hrp  # noqa: E402
from packages.spine import page_delivery, paging, worker  # noqa: E402
from packages.spine.notify.freeze import set_freeze  # noqa: E402
from packages.spine.notify.living_audience import PARK_KIND  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests._approver_seed import _DUMMY_BCRYPT  # noqa: E402
from packages.spine.understand.health_store import DbProviderHealth  # noqa: E402

T1 = "00000000-0000-4000-8000-0000000008e1"
T2 = "00000000-0000-4000-8000-0000000008e2"
T3 = "00000000-0000-4000-8000-0000000008e3"
T4 = "00000000-0000-4000-8000-0000000008e4"
T5 = "00000000-0000-4000-8000-0000000008e5"
T6 = "00000000-0000-4000-8000-0000000008e6"
ONCALL_T1 = "warden-kofi"
ONCALL_T2 = "warden-naomi"
ONCALL_T3 = "warden-amara"
ONCALL_T4 = "warden-tariq"
ONCALL_T5 = "warden-sana"
BACKUP_T5 = "warden-devon"
EP_T1 = "+12015550171"
EP_T2 = "+12015550172"
EP_T3 = "+12015550173"
EP_T4 = "+12015550174"
EP_T5 = "+12015550175"
EP_T5_BACKUP = "+12015550176"
RELEASE_REF = "synthetic-campus-ontology/v0"
BUSINESS_HOURS = lambda _now: "business_hours"  # noqa: E731
AFTER_HOURS = lambda _now: "after_hours"  # noqa: E731


class _FakeSmsWire:
    """Minimal `sms.py`-shaped fake wire (A9) recording outbound pages."""

    wire = "fake"

    def __init__(self) -> None:
        self.sent: list[tuple[str, str, str]] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        self.sent.append((endpoint, body, client_ref))
        return f"SM-{client_ref[:8]}"


class HarmRiskPagingPgTest(unittest.TestCase):
    """End-to-end PG18 witnesses under `spine_app` (FORCE RLS, NOSUPERUSER)."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.admin.cursor() as cur:
            for tid, slug, name, seat, ep in (
                (T1, "harm-risk-alpha", "Harm Risk Alpha College", ONCALL_T1, EP_T1),
                (T2, "harm-risk-beta", "Harm Risk Beta College", ONCALL_T2, EP_T2),
                (T3, "harm-risk-gamma", "Harm Risk Gamma College", ONCALL_T3, EP_T3),
                (T4, "harm-risk-delta", "Harm Risk Delta College", ONCALL_T4, EP_T4),
                (T5, "harm-risk-epsilon", "Harm Risk Epsilon College", ONCALL_T5, EP_T5),
            ):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                    "synthetic) VALUES (%s, %s, %s, true) ON CONFLICT DO NOTHING",
                    (tid, slug, name),
                )
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                cur.execute(
                    "INSERT INTO spine.operators "
                    "(tenant_id, handle, display_name, password_hash, active) "
                    "VALUES (%s, %s, %s, %s, TRUE) "
                    "ON CONFLICT (tenant_id, handle) DO NOTHING",
                    (tid, seat, f"Seat {seat}", _DUMMY_BCRYPT),
                )
                cur.execute(
                    "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                    "VALUES (%s, %s) ON CONFLICT DO NOTHING",
                    (tid, seat),
                )
                cur.execute(
                    "INSERT INTO spine.oncall_roster (tenant_id, revision, slot, "
                    "seat_ref, endpoint, set_by) VALUES (%s, 1, 'primary', %s, "
                    "%s, 'ops-lead') ON CONFLICT DO NOTHING",
                    (tid, seat, ep),
                )
            # Backup slot on T5 for R2-F1 overdue escalation witness
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T5,))
            cur.execute(
                "INSERT INTO spine.operators "
                "(tenant_id, handle, display_name, password_hash, active) "
                "VALUES (%s, %s, %s, %s, TRUE) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (T5, BACKUP_T5, f"Seat {BACKUP_T5}", _DUMMY_BCRYPT),
            )
            cur.execute(
                "INSERT INTO spine.oncall_roster (tenant_id, revision, slot, "
                "seat_ref, endpoint, set_by) VALUES (%s, 1, 'backup', %s, "
                "%s, 'ops-lead') ON CONFLICT DO NOTHING",
                (T5, BACKUP_T5, EP_T5_BACKUP),
            )
            # T6 has intentionally NO oncall_contacts and NO oncall_roster (R2-P2-2)
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, %s, %s, true) ON CONFLICT DO NOTHING",
                (T6, "harm-risk-zeta", "Harm Risk Zeta College"),
            )

    @classmethod
    def tearDownClass(cls):
        try:
            cls.admin.close()
        finally:
            db_util.stop_db()

    def _app_conn(self, tenant_id: str | None):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        if tenant_id is not None:
            conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        conn.execute("SET ROLE spine_app")
        return conn

    def _db_now(self) -> datetime:
        with self.admin.cursor() as cur:
            cur.execute("SELECT now()")
            return cur.fetchone()[0].astimezone(timezone.utc)

    def _reset_global_signals(self) -> None:
        with self.admin.cursor() as cur:
            cur.execute("DELETE FROM spine.provider_health")
            cur.execute(
                "SELECT (value->>'frozen')::boolean FROM spine.send_policy "
                "WHERE policy_key = 'global_send_freeze'"
            )
            row = cur.fetchone()
            if row and row[0]:
                set_freeze(
                    self.admin,
                    actor_ref="ops-lead",
                    reason="reset fictional test state",
                    frozen=False,
                    tenant_id=None,
                )

    def _resolve_open_episodes(self, tenant_id: str) -> None:
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "UPDATE spine.harm_risk_episodes "
                "SET resolved_at = GREATEST(opened_at, last_observed_at, now()) "
                "WHERE tenant_id = %s AND resolved_at IS NULL",
                (tenant_id,),
            )

    def _new_card(self, tenant_id: str) -> str:
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                "RETURNING card_id",
                (tenant_id,),
            )
            return str(cur.fetchone()[0])

    # ── 1. Migration 0172 schema, FORCE RLS, and ENABLE ALWAYS guard ─────────
    def test_01_schema_rls_and_history_guard_under_spine_app(self):
        self._reset_global_signals()
        app1 = self._app_conn(T1)
        app2 = self._app_conn(T2)
        app_none = self._app_conn(None)

        # Verify spine_app is genuinely NOSUPERUSER NOBYPASSRLS
        with app1.cursor() as cur:
            cur.execute(
                "SELECT rolsuper, rolbypassrls FROM pg_roles WHERE rolname = current_user"
            )
            self.assertEqual(cur.fetchone(), (False, False))

        now = self._db_now()
        with app1.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.harm_risk_episodes ("
                "  tenant_id, signal_class, signal_kind, dedup_key, "
                "  opened_at, last_observed_at, observation_count, metrics"
                ") VALUES (%s, 'model', 'breaker_open', 'provider:probe-rls', "
                "%s, %s, 1, '{\"provider\":\"probe-rls\"}'::jsonb) "
                "RETURNING episode_id",
                (T1, now, now),
            )
            eid = str(cur.fetchone()[0])

        # FORCE RLS: T2 and unset-context sessions see ZERO rows of T1
        with app2.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.harm_risk_episodes WHERE episode_id = %s",
                (eid,),
            )
            self.assertEqual(cur.fetchone()[0], 0)
        with app_none.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.harm_risk_episodes WHERE episode_id = %s",
                (eid,),
            )
            self.assertEqual(cur.fetchone()[0], 0)

        # History guard under spine_app (InsufficientPrivilege on DELETE, CheckViolation on UPDATE)
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            app1.execute(
                "DELETE FROM spine.harm_risk_episodes WHERE tenant_id = %s AND episode_id = %s",
                (T1, eid),
            )
        with self.assertRaises(psycopg.errors.CheckViolation) as caught_id:
            app1.execute(
                "UPDATE spine.harm_risk_episodes SET dedup_key = 'provider:tampered' "
                "WHERE tenant_id = %s AND episode_id = %s",
                (T1, eid),
            )
        self.assertIn("a_harm_risk_episode_is_kept", str(caught_id.exception))

        # Direct trigger proofs on superuser (not shadowed by 0116 InsufficientPrivilege):
        # DELETE, TRUNCATE, and replica-mode UPDATE all hit ENABLE ALWAYS guard!
        with self.assertRaises(psycopg.errors.CheckViolation) as caught_del:
            self.admin.execute(
                "DELETE FROM spine.harm_risk_episodes WHERE tenant_id = %s AND episode_id = %s",
                (T1, eid),
            )
        self.assertIn("a_harm_risk_episode_is_kept", str(caught_del.exception))
        with self.assertRaises(psycopg.errors.CheckViolation) as caught_trunc:
            self.admin.execute("TRUNCATE spine.harm_risk_episodes")
        self.assertIn("a_harm_risk_episode_is_kept", str(caught_trunc.exception))
        with self.assertRaises(psycopg.errors.CheckViolation) as caught_rep:
            with self.admin.transaction():
                self.admin.execute("SET LOCAL session_replication_role = 'replica'")
                self.admin.execute(
                    "UPDATE spine.harm_risk_episodes SET dedup_key = 'provider:replica-tampered' "
                    "WHERE tenant_id = %s AND episode_id = %s",
                    (T1, eid),
                )
        self.assertIn("a_harm_risk_episode_is_kept", str(caught_rep.exception))

        app1.execute(
            "UPDATE spine.harm_risk_episodes SET resolved_at = %s "
            "WHERE tenant_id = %s AND episode_id = %s",
            (now + timedelta(seconds=5), T1, eid),
        )
        with self.assertRaises(psycopg.errors.CheckViolation) as caught_reopen:
            app1.execute(
                "UPDATE spine.harm_risk_episodes SET resolved_at = NULL "
                "WHERE tenant_id = %s AND episode_id = %s",
                (T1, eid),
            )
        self.assertIn("a_harm_risk_episode_is_kept", str(caught_reopen.exception))

        # harm_risk_times_finite refuses infinity and BC timestamps
        for bad_stamp in ("infinity", "0001-01-01 00:00:00+00 BC"):
            with self.assertRaises(psycopg.errors.CheckViolation) as caught_ts:
                app1.execute(
                    "INSERT INTO spine.harm_risk_episodes ("
                    "  tenant_id, signal_class, signal_kind, dedup_key, "
                    "  opened_at, last_observed_at, observation_count, metrics"
                    ") VALUES (%s, 'model', 'breaker_open', 'provider:bad-ts', "
                    "%s, %s, 1, '{}'::jsonb)",
                    (T1, bad_stamp, bad_stamp),
                )
            self.assertIn("harm_risk_times_finite", str(caught_ts.exception))

        # pages_subject_kind_check still refuses unlisted subject_kind
        with self.assertRaises(psycopg.errors.CheckViolation) as caught:
            app1.execute(
                "INSERT INTO spine.pages (tenant_id, subject_kind, subject_id, "
                "contact_ref, channel, ack_deadline) VALUES (%s, 'not_a_kind', "
                "%s, %s, 'seam', now() + interval '15 minutes')",
                (T1, str(uuid.uuid4()), ONCALL_T1),
            )
        self.assertIn("pages_subject_kind_check", str(caught.exception))

    # ── 2. Class A: breaker_open end-to-end through worker.beat & delivery ───
    def test_02_breaker_open_pages_delivers_dedups_and_reopens_via_worker_beat(self):
        self._reset_global_signals()
        self.addCleanup(self._reset_global_signals)

        # Open durable provider breaker via real DbProviderHealth
        health = DbProviderHealth(
            lambda: psycopg.connect(db_util.DSN, autocommit=True),
            provider="anthropic",
        )
        for _ in range(4):
            health.record(ok=False, latency_ms=25000)
        self.assertTrue(health.is_open)

        app1 = self._app_conn(T1)
        wire = _FakeSmsWire()
        t1 = self._db_now()

        # Beat 1 during BUSINESS_HOURS: any-hour harm-risk page fires & delivers!
        rep1 = worker.beat(
            app1, tenant_id=T1, adapter=wire, window_at=BUSINESS_HOURS, now=t1
        )
        self.assertNotIn("page", rep1["errors"], rep1["errors"])
        self.assertNotIn("page_delivery", rep1["errors"], rep1["errors"])
        self.assertGreaterEqual(rep1["page"].get("harm_risk_pages", 0), 1, rep1["page"])
        self.assertGreaterEqual(len(wire.sent), 1, wire.sent)
        self.assertEqual(wire.sent[0][0], EP_T1)

        with app1.cursor() as cur:
            cur.execute(
                "SELECT p.page_id, p.subject_kind, e.episode_id, e.observation_count "
                "FROM spine.harm_risk_episodes e "
                "JOIN spine.pages p ON p.tenant_id = e.tenant_id AND p.page_id = e.page_id "
                "WHERE e.tenant_id = %s AND e.signal_kind = %s AND e.resolved_at IS NULL",
                (T1, hrp.BREAKER_OPEN),
            )
            page_id, skind, ep1_id, obs_cnt = cur.fetchone()
        self.assertEqual(skind, hrp.MODEL_SUBJECT_KIND)
        self.assertEqual(obs_cnt, 1)

        # Beat 2: same ongoing open breaker -> ZERO duplicate pages!
        sent_before = len(wire.sent)
        rep2 = worker.beat(
            app1,
            tenant_id=T1,
            adapter=wire,
            window_at=BUSINESS_HOURS,
            now=t1 + timedelta(minutes=1),
        )
        self.assertEqual(rep2["page"].get("harm_risk_pages", 0), 0, rep2["page"])
        self.assertEqual(len(wire.sent), sent_before)

        # Fold staged events and acknowledge the harm-risk page as a named seat
        fold_staging(app1, tenant_id=T1)
        paging.acknowledge_page(
            app1, tenant_id=T1, page_id=str(page_id), actor_ref=ONCALL_T1
        )
        fold_staging(app1, tenant_id=T1)

        # Close breaker -> beat 3 resolves episode
        for _ in range(10):
            health.record(ok=True, latency_ms=200)
        self.assertFalse(health.is_open)
        rep3 = worker.beat(
            app1,
            tenant_id=T1,
            adapter=wire,
            window_at=BUSINESS_HOURS,
            now=t1 + timedelta(minutes=2),
        )
        self.assertGreaterEqual(rep3["page"].get("harm_risk_resolved", 0), 1, rep3["page"])

        # Reopen breaker -> beat 4 opens a BRAND NEW episode and pages immediately!
        # Rolling window now holds 10 successes (BREAKER["window"] = 10), so
        # >= 5 failures (>= 50% error_rate_to_open) are needed to reopen it.
        for _ in range(5):
            health.record(ok=False, latency_ms=25000)
        self.assertTrue(health.is_open)
        rep4 = worker.beat(
            app1,
            tenant_id=T1,
            adapter=wire,
            window_at=BUSINESS_HOURS,
            now=t1 + timedelta(minutes=3),
        )
        self.assertEqual(rep4["page"].get("harm_risk_pages", 0), 1, rep4["page"])
        self.assertEqual(len(wire.sent), sent_before + 1)

    # ── 3. Class A: model_confidence_collapse + cross-tenant isolation ───────
    def test_03_confidence_collapse_and_cross_tenant_isolation(self):
        self._reset_global_signals()
        card_t2 = self._new_card(T2)
        now = self._db_now()

        # Seed 6 collapsed runs ONLY in T2, plus 6 U5 skips in T1
        card_t1 = self._new_card(T1)
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            for _ in range(6):
                cur.execute(
                    "INSERT INTO spine.ai_runs ("
                    "  tenant_id, card_id, step, model_id, model_version, "
                    "  prompt_hash, input_refs, output, confidence, created_at"
                    ") VALUES (%s, %s, 'u5', 'fictional-m', 'v1', '\\x01'::bytea, "
                    "'[]'::jsonb, '{\"abstained\":true,\"failure_kind\":\"no_recall_producer\"}'::jsonb, "
                    "NULL, %s)",
                    (T1, card_t1, now - timedelta(seconds=30)),
                )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            for _ in range(6):
                cur.execute(
                    "INSERT INTO spine.ai_runs ("
                    "  tenant_id, card_id, step, model_id, model_version, "
                    "  prompt_hash, input_refs, output, confidence, created_at"
                    ") VALUES (%s, %s, 'u2', 'fictional-m', 'v1', '\\x02'::bytea, "
                    "'[]'::jsonb, '{\"abstained\":true,\"cause\":\"insufficient_evidence\"}'::jsonb, "
                    "0.12, %s)",
                    (T2, card_t2, now - timedelta(seconds=30)),
                )

        # T1 sees ZERO collapse pages (U5 skips excluded, T2 isolated!)
        app1 = self._app_conn(T1)
        res1 = hrp.sweep_harm_risk_pages(app1, tenant_id=T1, now=now)
        self.assertEqual(res1["harm_risk_pages"], 0, res1)

        # T2 sees 1 model_confidence_collapse page
        app2 = self._app_conn(T2)
        res2 = hrp.sweep_harm_risk_pages(app2, tenant_id=T2, now=now)
        self.assertEqual(res2["harm_risk_pages"], 1, res2)

    # ── 4. Class B: send freeze (zero PII), cap anomaly, dead-letter surge ───
    def test_04_notify_freeze_cap_and_dead_letter_anomalies_zero_pii(self):
        self._reset_global_signals()
        app1 = self._app_conn(T1)

        # (a) Campus send freeze with PII-bearing free-text reason
        set_freeze(
            self.admin,
            actor_ref="ops-lead",
            reason="Paused after call from student@example.edu at +12015550179",
            frozen=True,
            tenant_id=T1,
        )
        self.addCleanup(
            lambda: set_freeze(
                self.admin,
                actor_ref="ops-lead",
                reason="lifted after fictional test",
                frozen=False,
                tenant_id=T1,
            )
        )
        t_freeze = self._db_now()

        # Brief freeze (< default 300s freeze_grace_seconds) MUST NOT page yet
        brief = hrp.sweep_harm_risk_pages(app1, tenant_id=T1, now=t_freeze)
        self.assertEqual(brief["harm_risk_pages"], 0, brief)

        # Advance past default 5-minute freeze grace window (sustained freeze)
        now = t_freeze + timedelta(minutes=6)

        # (b) Urgent notice blocked by blast_radius_cap (300 > 150)
        card = self._new_card(T1)
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
                "VALUES (%s, %s, 1)",
                (T1, card),
            )
            cur.execute(
                "INSERT INTO spine.impact_snapshots ("
                "  tenant_id, card_id, criteria_version, graph_release_ref, "
                "  memberships_digest, threshold_versions, recipient_count"
                ") VALUES (%s, %s, 'v1', %s, '\\x01'::bytea, '{}'::jsonb, 300) "
                "RETURNING snapshot_id",
                (T1, card, RELEASE_REF),
            )
            snap_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.approvals ("
                "  tenant_id, card_id, approver_ref, reason, rendering_hash, artifact"
                ") VALUES (%s, %s, 'ops-lead', 'urgent evacuation drill', "
                "'\\x02'::bytea, %s::jsonb) RETURNING approval_id",
                (T1, card, json.dumps({"snapshot_id": snap_id})),
            )
            approval_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.notices ("
                "  tenant_id, card_id, audience_idx, state, owner_ref, "
                "  approval_id, expiry, urgency, safety_adjacent"
                ") VALUES (%s, %s, 1, 'approved', 'ops-lead', %s, "
                "%s, 'urgent', true) RETURNING notice_id",
                (T1, card, approval_id, now + timedelta(hours=2)),
            )
            notice_id = str(cur.fetchone()[0])

            # (c) Dead-letter surge: 2 dead-letter outbox rows (distinct notice_ids
            # per 0097's outbox_one_dispatch_per_notice unique index) + 1 failed delivery
            for dl_notice_id in (notice_id, str(uuid.uuid4())):
                cur.execute(
                    "INSERT INTO spine.outbox ("
                    "  tenant_id, side_effect_type, payload_ref, state, "
                    "  attempt_count, dead_lettered_at"
                    ") VALUES (%s, 'notice.dispatch', %s::jsonb, 'dead_letter', 5, %s)",
                    (T1, json.dumps({"notice_id": dl_notice_id}), t_freeze - timedelta(seconds=20)),
                )
            cur.execute(
                "INSERT INTO spine.delivery_projections ("
                "  tenant_id, notice_id, recipient_ref, channel, state, updated_at"
                ") VALUES (%s, %s, 'member-fictional-01', 'sms', 'failed', %s)",
                (T1, notice_id, t_freeze - timedelta(seconds=15)),
            )

        res = hrp.sweep_harm_risk_pages(app1, tenant_id=T1, now=now)
        self.assertEqual(res["harm_risk_pages"], 3, res)

        # Verify ZERO PII leaked into episodes or staged page.sent payloads!
        with app1.cursor() as cur:
            cur.execute(
                "SELECT signal_kind, metrics::text FROM spine.harm_risk_episodes "
                "WHERE tenant_id = %s AND resolved_at IS NULL",
                (T1,),
            )
            ep_rows = cur.fetchall()
            cur.execute(
                "SELECT payload::text FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'page.sent'",
                (T1,),
            )
            staged_rows = cur.fetchall()

        kinds = {r[0] for r in ep_rows}
        self.assertTrue(
            {hrp.NOTIFY_SEND_FREEZE, hrp.NOTIFY_CAP_ANOMALY, hrp.NOTIFY_DEAD_LETTER_SURGE}
            <= kinds,
            kinds,
        )
        blob = " ".join([r[1] for r in ep_rows] + [r[0] for r in staged_rows])
        for forbidden in ("student@example.edu", "+12015550179", "member-fictional-01", "Paused after call"):
            self.assertNotIn(forbidden, blob)

    # ── 5. Class B: notice_active living-audience park pages & resolves ──────
    def test_05_notice_active_living_audience_park_pages_and_resolves_on_task_resolution(self):
        self._reset_global_signals()
        app2 = self._app_conn(T2)
        now = self._db_now()

        # Seed a standing notice_active urgent notice with living_delta_parked = true
        # and an open PARK_KIND escalation task on T2 (recipient_count <= cap so ONLY
        # the living-audience aggregate hold triggers notify_cap_anomaly).
        card = self._new_card(T2)
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
                "VALUES (%s, %s, 1)",
                (T2, card),
            )
            cur.execute(
                "INSERT INTO spine.impact_snapshots ("
                "  tenant_id, card_id, criteria_version, graph_release_ref, "
                "  memberships_digest, threshold_versions, recipient_count"
                ") VALUES (%s, %s, 'v1', %s, '\\x03'::bytea, '{}'::jsonb, 40) "
                "RETURNING snapshot_id",
                (T2, card, RELEASE_REF),
            )
            snap_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.approvals ("
                "  tenant_id, card_id, approver_ref, reason, rendering_hash, artifact"
                ") VALUES (%s, %s, 'ops-lead', 'standing safety notice drill', "
                "'\\x04'::bytea, %s::jsonb) RETURNING approval_id",
                (T2, card, json.dumps({"snapshot_id": snap_id})),
            )
            approval_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.notices ("
                "  tenant_id, card_id, audience_idx, state, owner_ref, "
                "  approval_id, expiry, urgency, safety_adjacent, living_delta_parked"
                ") VALUES (%s, %s, 1, 'notice_active', 'ops-lead', %s, "
                "%s, 'urgent', true, true)",
                (T2, card, approval_id, now + timedelta(hours=2)),
            )
            cur.execute(
                "INSERT INTO spine.escalation_tasks (tenant_id, card_id, kind) "
                "VALUES (%s, %s, %s) RETURNING task_id",
                (T2, card, PARK_KIND),
            )
            task_id = str(cur.fetchone()[0])

        res_open = hrp.sweep_harm_risk_pages(app2, tenant_id=T2, now=now)
        self.assertGreaterEqual(res_open["harm_risk_pages"], 1, res_open)
        with app2.cursor() as cur:
            cur.execute(
                "SELECT page_id, paged_at, metrics "
                "FROM spine.harm_risk_episodes "
                "WHERE tenant_id = %s AND signal_kind = %s AND resolved_at IS NULL",
                (T2, hrp.NOTIFY_CAP_ANOMALY),
            )
            row = cur.fetchone()
        self.assertIsNotNone(row)
        self.assertIsNotNone(row[0])
        self.assertIsNotNone(row[1])
        self.assertEqual(row[2]["aggregate_hold_urgent_notices"], 1)

        # Resolving the PARK_KIND escalation task clears the harm-risk episode!
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            cur.execute(
                "UPDATE spine.escalation_tasks "
                "SET resolved_at = %s, resolved_by = 'ops-lead', "
                "    resolution_note = 'reviewed living audience delta' "
                "WHERE tenant_id = %s AND task_id = %s",
                (now + timedelta(minutes=1), T2, task_id),
            )
        res_clear = hrp.sweep_harm_risk_pages(
            app2, tenant_id=T2, now=now + timedelta(minutes=2)
        )
        self.assertGreaterEqual(res_clear["harm_risk_resolved"], 1, res_clear)
        with app2.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.harm_risk_episodes "
                "WHERE tenant_id = %s AND signal_kind = %s AND resolved_at IS NULL",
                (T2, hrp.NOTIFY_CAP_ANOMALY),
            )
            self.assertEqual(cur.fetchone()[0], 0)

    # ── 6. Round 1 F1: window_at=None still runs any-hour harm-risk paging ───
    def test_06_r1_f1_window_at_none_pages_and_delivers_harm_risk(self):
        self._reset_global_signals()
        self.addCleanup(self._reset_global_signals)
        self.addCleanup(self._resolve_open_episodes, T3)

        health = DbProviderHealth(
            lambda: psycopg.connect(db_util.DSN, autocommit=True),
            provider="anthropic",
        )
        for _ in range(4):
            health.record(ok=False, latency_ms=25000)
        self.assertTrue(health.is_open)

        app3 = self._app_conn(T3)
        wire = _FakeSmsWire()
        t1 = self._db_now()

        # Beat with window_at=None MUST still page & deliver harm-risk while
        # preserving the honest calendar_window unconfigured disclosure.
        rep = worker.beat(app3, tenant_id=T3, adapter=wire, window_at=None, now=t1)
        self.assertNotIn("page", rep["errors"], rep["errors"])
        self.assertNotIn("page_delivery", rep["errors"], rep["errors"])
        self.assertEqual(
            rep["page"].get("unconfigured"),
            "calendar_window (the page fires after hours)",
            rep["page"],
        )
        self.assertEqual(rep["page"].get("harm_risk_pages"), 1, rep["page"])
        self.assertGreaterEqual(len(wire.sent), 1, wire.sent)
        self.assertEqual(wire.sent[0][0], EP_T3)

        # Close breaker -> resolves cleanly, and next quiet beat with
        # window_at=None reports exact legacy unconfigured dict.
        for _ in range(10):
            health.record(ok=True, latency_ms=200)
        rep_clear = worker.beat(
            app3,
            tenant_id=T3,
            adapter=wire,
            window_at=None,
            now=t1 + timedelta(minutes=1),
        )
        self.assertEqual(rep_clear["page"].get("harm_risk_resolved"), 1, rep_clear["page"])
        rep_quiet = worker.beat(
            app3,
            tenant_id=T3,
            adapter=wire,
            window_at=None,
            now=t1 + timedelta(minutes=2),
        )
        self.assertEqual(
            rep_quiet["page"],
            {"unconfigured": "calendar_window (the page fires after hours)"},
        )

    # ── 7. Round 1 F2: poisoned global provider_health rows never silence ────
    def test_07_r1_f2_poisoned_provider_health_rows_never_silence_anthropic(self):
        self._reset_global_signals()
        self.addCleanup(self._reset_global_signals)

        app3 = self._app_conn(T3)
        now = self._db_now()
        long_provider = "p" * 60
        dated_provider = "fireworks-20261207"

        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.provider_health (provider, opened_at, outcomes) VALUES "
                "('anthropic', %s, '[[false,25000]]'::jsonb), "
                "(%s, %s, '[[false,25000]]'::jsonb), "
                "(%s, %s, '[[false,25000]]'::jsonb), "
                "('poison-inf', 'infinity'::timestamptz, '[[false,25000]]'::jsonb), "
                "('poison bad token', %s, '[[false,25000]]'::jsonb)",
                (
                    now - timedelta(seconds=30),
                    long_provider,
                    now - timedelta(seconds=20),
                    dated_provider,
                    now - timedelta(seconds=15),
                    now - timedelta(seconds=10),
                ),
            )

        res = hrp.sweep_harm_risk_pages(app3, tenant_id=T3, now=now)
        self.assertIn(hrp.BREAKER_OPEN, res["detector_errors"], res)
        self.assertEqual(res["harm_risk_pages"], 3, res)

        with app3.cursor() as cur:
            cur.execute(
                "SELECT dedup_key FROM spine.harm_risk_episodes "
                "WHERE tenant_id = %s AND signal_kind = %s AND resolved_at IS NULL",
                (T3, hrp.BREAKER_OPEN),
            )
            keys = {r[0] for r in cur.fetchall()}
        self.assertEqual(
            keys,
            {
                "provider:anthropic",
                f"provider:{long_provider}",
                f"provider:{dated_provider}",
            },
        )

        # Cleanup global provider_health and resolve episodes cleanly
        self._reset_global_signals()
        res_clear = hrp.sweep_harm_risk_pages(
            app3, tenant_id=T3, now=now + timedelta(minutes=1)
        )
        self.assertEqual(res_clear["harm_risk_resolved"], 3, res_clear)

    # ── 8. Round 1 F3 & P2#1: pending_approval, notice_active queued, recalls
    def test_08_r1_f3_cap_pending_and_active_queued_and_p2_1_lawful_recalls(self):
        self._reset_global_signals()
        app4 = self._app_conn(T4)
        now = self._db_now()

        # (a) P2#1: 3 lawful recalled notices (withdrawn/rejected) with
        # dead_letter outbox items MUST NOT trigger notify_dead_letter_surge!
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T4,))
            for recall_state in ("withdrawn", "withdrawn", "rejected"):
                c_id = self._new_card(T4)
                cur.execute(
                    "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
                    "VALUES (%s, %s, 1)",
                    (T4, c_id),
                )
                cur.execute(
                    "INSERT INTO spine.notices ("
                    "  tenant_id, card_id, audience_idx, state, owner_ref, urgency"
                    ") VALUES (%s, %s, 1, %s, 'ops-lead', 'routine') RETURNING notice_id",
                    (T4, c_id, recall_state),
                )
                n_id = str(cur.fetchone()[0])
                cur.execute(
                    "INSERT INTO spine.outbox ("
                    "  tenant_id, side_effect_type, payload_ref, state, "
                    "  attempt_count, dead_lettered_at"
                    ") VALUES (%s, 'notice.dispatch', %s::jsonb, 'dead_letter', 1, %s)",
                    (T4, json.dumps({"notice_id": n_id}), now - timedelta(seconds=10)),
                )

        res_recalls = hrp.sweep_harm_risk_pages(app4, tenant_id=T4, now=now)
        self.assertEqual(res_recalls["harm_risk_pages"], 0, res_recalls)

        # (b) F3 part 1: pending_approval urgent notice (approval_id IS NULL)
        # over blast_radius_cap (300 > 150) resolved via lineage snapshot!
        card_pa = self._new_card(T4)
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T4,))
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
                "VALUES (%s, %s, 1)",
                (T4, card_pa),
            )
            cur.execute(
                "INSERT INTO spine.impact_snapshots ("
                "  tenant_id, card_id, criteria_version, graph_release_ref, "
                "  memberships_digest, threshold_versions, recipient_count, harm_correction"
                ") VALUES (%s, %s, 'v1', %s, '\\x05'::bytea, '{}'::jsonb, 300, false)",
                (T4, card_pa, RELEASE_REF),
            )
            cur.execute(
                "INSERT INTO spine.notices ("
                "  tenant_id, card_id, audience_idx, state, owner_ref, "
                "  approval_id, urgency, safety_adjacent, harm_correction"
                ") VALUES (%s, %s, 1, 'pending_approval', 'ops-lead', "
                "NULL, 'urgent', true, false) RETURNING notice_id",
                (T4, card_pa),
            )
            pa_notice_id = str(cur.fetchone()[0])

        res_pa = hrp.sweep_harm_risk_pages(
            app4, tenant_id=T4, now=now + timedelta(seconds=10)
        )
        self.assertEqual(res_pa["harm_risk_pages"], 1, res_pa)
        with app4.cursor() as cur:
            cur.execute(
                "SELECT metrics FROM spine.harm_risk_episodes "
                "WHERE tenant_id = %s AND signal_kind = %s AND resolved_at IS NULL",
                (T4, hrp.NOTIFY_CAP_ANOMALY),
            )
            pa_metrics = cur.fetchone()[0]
        self.assertEqual(pa_metrics["over_cap_urgent_notices"], 1)
        self.assertEqual(pa_metrics["max_blocked_audience"], 300)

        # Withdraw pending_approval notice -> episode resolves cleanly
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T4,))
            cur.execute(
                "UPDATE spine.notices SET state = 'withdrawn' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T4, pa_notice_id),
            )
        res_pa_clear = hrp.sweep_harm_risk_pages(
            app4, tenant_id=T4, now=now + timedelta(seconds=20)
        )
        self.assertEqual(res_pa_clear["harm_risk_resolved"], 1, res_pa_clear)

        # (c) F3 part 2: notice_active urgent notice over cap (320 > 150) with
        # a queued delivery_projections row triggers notify_cap_anomaly!
        card_act = self._new_card(T4)
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T4,))
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
                "VALUES (%s, %s, 1)",
                (T4, card_act),
            )
            cur.execute(
                "INSERT INTO spine.impact_snapshots ("
                "  tenant_id, card_id, criteria_version, graph_release_ref, "
                "  memberships_digest, threshold_versions, recipient_count"
                ") VALUES (%s, %s, 'v1', %s, '\\x06'::bytea, '{}'::jsonb, 320) "
                "RETURNING snapshot_id",
                (T4, card_act, RELEASE_REF),
            )
            snap_act = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.approvals ("
                "  tenant_id, card_id, approver_ref, reason, rendering_hash, artifact"
                ") VALUES (%s, %s, 'ops-lead', 'active notice cap witness', "
                "'\\x07'::bytea, %s::jsonb) RETURNING approval_id",
                (T4, card_act, json.dumps({"snapshot_id": snap_act})),
            )
            appr_act = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.notices ("
                "  tenant_id, card_id, audience_idx, state, owner_ref, "
                "  approval_id, expiry, urgency, safety_adjacent"
                ") VALUES (%s, %s, 1, 'notice_active', 'ops-lead', %s, "
                "%s, 'urgent', true) RETURNING notice_id",
                (T4, card_act, appr_act, now + timedelta(hours=2)),
            )
            act_notice_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.delivery_projections ("
                "  tenant_id, notice_id, recipient_ref, channel, state, updated_at"
                ") VALUES (%s, %s, 'member-fictional-04', 'email', 'queued', %s)",
                (T4, act_notice_id, now),
            )

        res_act = hrp.sweep_harm_risk_pages(
            app4, tenant_id=T4, now=now + timedelta(seconds=30)
        )
        self.assertEqual(res_act["harm_risk_pages"], 1, res_act)
        with app4.cursor() as cur:
            cur.execute(
                "SELECT metrics FROM spine.harm_risk_episodes "
                "WHERE tenant_id = %s AND signal_kind = %s AND resolved_at IS NULL",
                (T4, hrp.NOTIFY_CAP_ANOMALY),
            )
            act_metrics = cur.fetchone()[0]
        self.assertEqual(act_metrics["max_blocked_audience"], 320)

    # ── 9. Round 1 F4 & P2#3: connection contract & NTP clock step-back ─────
    def test_09_r1_f4_connection_contract_and_p2_3_storm_clock_step_back(self):
        self._reset_global_signals()
        self.addCleanup(self._reset_global_signals)

        # F4 (a): autocommit=False, IDLE succeeds (#3291) and leaves conn IDLE;
        # an open transaction (INTRANS) on autocommit=False is refused loudly.
        no_ac = psycopg.connect(db_util.DSN, autocommit=False)
        self.addCleanup(no_ac.close)
        no_ac.execute("SELECT set_config('app.tenant_id', %s, false)", (T3,))
        no_ac.execute("SET ROLE spine_app")
        no_ac.commit()
        self.assertEqual(no_ac.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)
        hrp.sweep_harm_risk_pages(no_ac, tenant_id=T3, now=self._db_now())
        self.assertEqual(no_ac.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)
        no_ac.execute("SELECT 1")
        self.assertEqual(no_ac.info.transaction_status, psycopg.pq.TransactionStatus.INTRANS)
        with self.assertRaises(RuntimeError):
            hrp.sweep_harm_risk_pages(no_ac, tenant_id=T3, now=self._db_now())
        no_ac.rollback()

        # F4 (b): autocommit=True inside an open transaction (INTRANS) refused
        app3 = self._app_conn(T3)
        with app3.transaction():
            with self.assertRaises(RuntimeError):
                hrp.sweep_harm_risk_pages(app3, tenant_id=T3, now=self._db_now())

        # P2#3: NTP clock step-back does not bypass storm bound on PG18
        # (use T4, which has 0 prior breaker_open pages in this storm window)
        app4 = self._app_conn(T4)
        now = self._db_now()
        policy = hrp.HarmRiskPolicy(
            max_pages_per_signal_window=1, storm_window_seconds=3600
        )
        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.provider_health (provider, opened_at, outcomes) "
                "VALUES ('storm-prov', %s, '[[false,25000]]'::jsonb)",
                (now,),
            )
        r1 = hrp.sweep_harm_risk_pages(app4, tenant_id=T4, now=now, policy=policy)
        self.assertEqual(r1["harm_risk_pages"], 1, r1)

        with self.admin.cursor() as cur:
            cur.execute("DELETE FROM spine.provider_health")
        r_res = hrp.sweep_harm_risk_pages(
            app4, tenant_id=T4, now=now + timedelta(seconds=30), policy=policy
        )
        self.assertEqual(r_res["harm_risk_resolved"], 1, r_res)

        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.provider_health (provider, opened_at, outcomes) "
                "VALUES ('storm-prov', %s, '[[false,25000]]'::jsonb)",
                (now - timedelta(seconds=10),),
            )
        r_step = hrp.sweep_harm_risk_pages(
            app4, tenant_id=T4, now=now - timedelta(seconds=10), policy=policy
        )
        self.assertEqual(r_step["harm_risk_pages"], 0, r_step)
        self.assertEqual(r_step["harm_risk_suppressed"], 1, r_step)

    # ── 10. Round 2 R2-F1: window_at=None seals & escalates overdue harm-risk
    def test_10_r2_f1_window_at_none_escalates_overdue_harm_risk_page_to_backup(self):
        self._reset_global_signals()
        self.addCleanup(self._reset_global_signals)

        health = DbProviderHealth(
            lambda: psycopg.connect(db_util.DSN, autocommit=True),
            provider="anthropic",
        )
        for _ in range(4):
            health.record(ok=False, latency_ms=25000)

        app5 = self._app_conn(T5)
        wire = _FakeSmsWire()
        t1 = self._db_now()

        rep1 = worker.beat(app5, tenant_id=T5, adapter=wire, window_at=None, now=t1)
        self.assertEqual(rep1["errors"], {}, rep1)
        self.assertEqual(rep1["page"].get("harm_risk_pages"), 1, rep1["page"])
        self.assertEqual(wire.sent[0][0], EP_T5)

        with app5.cursor() as cur:
            cur.execute(
                "SELECT page_id FROM spine.pages "
                "WHERE tenant_id = %s AND subject_kind = %s AND acked_at IS NULL",
                (T5, hrp.MODEL_SUBJECT_KIND),
            )
            page_id = str(cur.fetchone()[0])

        # Move ack_deadline past now() so the unacknowledged page is overdue
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T5,))
            cur.execute(
                "UPDATE spine.pages SET ack_deadline = now() - interval '1 minute' "
                "WHERE tenant_id = %s AND page_id = %s",
                (T5, page_id),
            )

        # Beat 2 with window_at=None seals stale_sealed_at, stages
        # page.stale_escalated, and page_delivery escalates & delivers to backup!
        rep2 = worker.beat(
            app5, tenant_id=T5, adapter=wire, window_at=None, now=t1 + timedelta(minutes=1)
        )
        self.assertEqual(rep2["errors"], {}, rep2)
        self.assertEqual(rep2["page"].get("stale_pages"), 1, rep2["page"])
        self.assertEqual(rep2["page_delivery"].get("escalated"), 1, rep2["page_delivery"])
        self.assertTrue(
            any(ep == EP_T5_BACKUP for ep, _body, _ref in wire.sent),
            wire.sent,
        )
        with app5.cursor() as cur:
            cur.execute(
                "SELECT stale_sealed_at IS NOT NULL FROM spine.pages "
                "WHERE tenant_id = %s AND page_id = %s",
                (T5, page_id),
            )
            self.assertTrue(cur.fetchone()[0])
            cur.execute(
                "SELECT phase FROM spine.page_deliveries "
                "WHERE tenant_id = %s AND page_id = %s",
                (T5, page_id),
            )
            self.assertEqual(cur.fetchone()[0], "backup")

    # ── 11. Round 2 R2-F2 & R2-F3: phone-smuggling tokens & infinity freeze ──
    def test_11_r2_f2_phone_smuggling_tokens_and_r2_f3_infinity_freeze_fail_closed(self):
        self._reset_global_signals()
        self.addCleanup(self._reset_global_signals)

        app5 = self._app_conn(T5)
        now = self._db_now()

        # R2-F2: phone-smuggling dated tokens in provider_health MUST be rejected
        # per-row without silencing legitimate sibling provider 'fireworks-20261207'.
        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.provider_health (provider, opened_at, outcomes) VALUES "
                "('fireworks-20261207', %s, '[[false,25000]]'::jsonb), "
                "('tel-99-20261207', %s, '[[false,25000]]'::jsonb), "
                "('u201555-20261207', %s, '[[false,25000]]'::jsonb), "
                "('p91-20261207', %s, '[[false,25000]]'::jsonb)",
                (now, now, now, now),
            )

        # R2-F3: lawful INSERT into spine.tenant_send_freeze with updated_at = 'infinity'
        # MUST NOT crash with psycopg.DataError; it normalizes to since=None and
        # fails CLOSED, paging the active campus freeze!
        with self.admin.transaction(), self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T5,))
            cur.execute(
                "SELECT set_config('app.freeze_actor', 'ops-lead', true), "
                "set_config('app.freeze_reason', 'fictional infinity freeze witness', true)"
            )
            cur.execute(
                "INSERT INTO spine.tenant_send_freeze "
                "(tenant_id, frozen, thrown_by, reason, updated_at) "
                "VALUES (%s, true, 'ops-lead', 'fictional infinity freeze witness', 'infinity'::timestamptz)",
                (T5,),
            )
        self.addCleanup(
            lambda: set_freeze(
                self.admin,
                actor_ref="ops-lead",
                reason="lift fictional infinity freeze witness",
                frozen=False,
                tenant_id=T5,
            )
        )

        res = hrp.sweep_harm_risk_pages(app5, tenant_id=T5, now=now)
        self.assertIn(hrp.BREAKER_OPEN, res["detector_errors"], res)
        self.assertNotIn(hrp.NOTIFY_SEND_FREEZE, res["detector_errors"], res)
        self.assertEqual(res["harm_risk_pages"], 2, res)

        with app5.cursor() as cur:
            cur.execute(
                "SELECT signal_kind, dedup_key FROM spine.harm_risk_episodes "
                "WHERE tenant_id = %s AND resolved_at IS NULL",
                (T5,),
            )
            open_eps = set(cur.fetchall())
        self.assertIn((hrp.BREAKER_OPEN, "provider:fireworks-20261207"), open_eps)
        self.assertIn((hrp.NOTIFY_SEND_FREEZE, "freeze:campus"), open_eps)
        for bad in ("provider:tel-99-20261207", "provider:u201555-20261207", "provider:p91-20261207"):
            self.assertNotIn((hrp.BREAKER_OPEN, bad), open_eps)

    # ── 12. Round 2 R2-P2-2: window_at=None + missing oncall_contacts ────────
    def test_12_r2_p2_2_window_at_none_and_missing_contact_surfaces_unconfigured(self):
        self._reset_global_signals()
        self.addCleanup(self._reset_global_signals)

        health = DbProviderHealth(
            lambda: psycopg.connect(db_util.DSN, autocommit=True),
            provider="anthropic",
        )
        for _ in range(4):
            health.record(ok=False, latency_ms=25000)

        app6 = self._app_conn(T6)
        rep = worker.beat(app6, tenant_id=T6, window_at=None, now=self._db_now())
        self.assertEqual(rep["errors"], {}, rep)
        self.assertEqual(
            rep["page"].get("unconfigured"),
            "calendar_window (the page fires after hours)",
            rep["page"],
        )
        self.assertEqual(rep["page"].get("harm_risk_unpaged"), 1, rep["page"])
        self.assertEqual(
            rep["page"].get("harm_risk_unconfigured"), "oncall_contact", rep["page"]
        )


if __name__ == "__main__":
    unittest.main()
