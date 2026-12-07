"""Phase 3 [P1] Automatic Harm-Risk Paging Triggers — live PostgreSQL 18 witnesses.

Exercises migration 0153 (`spine.harm_risk_episodes` + widened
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
from packages.spine.understand.health_store import DbProviderHealth  # noqa: E402

T1 = "00000000-0000-4000-8000-0000000008e1"
T2 = "00000000-0000-4000-8000-0000000008e2"
ONCALL_T1 = "warden-kofi"
ONCALL_T2 = "warden-naomi"
EP_T1 = "+12015550171"
EP_T2 = "+12015550172"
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
            ):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                    "synthetic) VALUES (%s, %s, %s, true) ON CONFLICT DO NOTHING",
                    (tid, slug, name),
                )
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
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

    @classmethod
    def tearDownClass(cls):
        cls.admin.close()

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

    def _new_card(self, tenant_id: str) -> str:
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                "RETURNING card_id",
                (tenant_id,),
            )
            return str(cur.fetchone()[0])

    # ── 1. Migration 0153 schema, FORCE RLS, and ENABLE ALWAYS guard ─────────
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


if __name__ == "__main__":
    unittest.main()
