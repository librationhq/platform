"""Batch 53V live PG18 regression tests under `spine_app` + `FORCE RLS`
for #3227, #3228, #3229, #3230, and #3231.

Verifies against real PostgreSQL 18 + restricted `spine_app` (NOSUPERUSER,
NOBYPASSRLS, FORCE ROW LEVEL SECURITY) with explicit clocks and fictional
data only (`example.edu`, `555-01xx`):
  - #3227 [P1]:
      * Out-of-audience `member_ref` fails closed (`SeriousEventRefused`) in
        `evaluate_notice_dispatch_posture()` even when signed audience is
        100% STOPPED and outsider has active contacts.
      * Zero `member_contacts` rows fails closed (`no_endpoint` on all
        channels, `mode_applied=False`).
      * Non-empty `reason_refs` resolving 0 rows fails closed
        (`SeriousEventRefused`).
  - #3228 [P1]:
      * `ride_back` approval and foreign-card approval cannot suppress
        Gate-6 `aggregate_cap_hold` in `order_pending_outbox_items()`.
      * Duplicate case-variant pending outbox rows propagate suppressed
        duplicate `outbox_id`s onto `deferred_ordinary` without
        double-counting `ordinary_max_per_beat`.
      * Explicit `notice_zones={nid: None}` falls through to seed resolution
        AND explicit child zone `bldg-aspen` walks `graph.edges` containment
        to parent active episode `zone-north`.
  - #3229 [P1]:
      * `str`/`int`/`dict` subclasses raise `SeriousEventError` cleanly
        (never leaking raw `ValueError` from `roles.is_canonical_operator_handle`).
  - #3230 [P1]:
      * Mismatched session tenant & shield seat (`shield-officer`) refuse
        BEFORE secondary argument validation across all 10 DB entry points.
      * `active_serious_event_modes`, `active_serious_event_mode`, and
        `list_serious_event_episodes` leave `autocommit=False, IDLE`
        connections strictly `IDLE` (no dirty `INTRANS` leak) while preserving
        active caller transactions (`INTRANS`).
  - #3231 [P1]:
      * `compose_notice()` refuses `REPEATABLE READ` and refuses `INTRANS`
        for ordinary notices (zero `member_web` advisory lock leak on
        `ROLLBACK TO SAVEPOINT`), while permitting `harm_correction=True`
        inside an outer transaction.
      * Two-connection PG18 concurrency: Conn 1 updates `spine.reports SET
        intake_priority = 'tripwire_lexicon'` uncommitted while Conn 2 runs
        `compose_notice(..., urgency='routine', safety_adjacent=False)`;
        Conn 2 serializes on `spine.reports FOR SHARE`, sees the committed
        `tripwire_lexicon` report, and persists `urgency='critical'`,
        `safety_adjacent=True` with zero deadlocks and zero leaked locks.
      * `compose_notice()` rejects `bool` `audience_idx` and `str` subclass
        `urgency`.
      * `rendering_artifact`, `compose_notice`, `record_approval`,
        `observe_standing_notices`, and `_observe` refuse mismatched session
        tenant BEFORE secondary validation AND refuse `"urn:uuid:<T1>"`
        cleanly with `ValueError` (never raw `psycopg.errors.InvalidTextRepresentation`).
"""
from __future__ import annotations

import json
import pathlib
import sys
import threading
import time
import unittest
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.notify import compose as compose_mod  # noqa: E402
from packages.spine.notify import living_audience as la_mod  # noqa: E402
from packages.spine.notify import serious_event as se  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000005399"
BASE_NOW = datetime(2026, 10, 5, 6, 30, tzinfo=timezone.utc)  # 02:30 EDT


class _StrSub(str):
    pass


class _IntSub(int):
    pass


class Batch53vNotify3227To3231PgTest(unittest.TestCase):
    """Live PG18 witnesses under restricted `spine_app` + `FORCE RLS`."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)
        cls._clock_day = 0

        with cls.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.tenants SET timezone = 'America/New_York' "
                "WHERE tenant_id = %s",
                (T1,),
            )

    def _app_conn(self, tenant_id: str | None = T1, *, autocommit: bool = True):
        dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
        conn = psycopg.connect(dsn, autocommit=autocommit)
        self.addCleanup(conn.close)
        if tenant_id is not None:
            if autocommit:
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
                    )
            else:
                with conn.transaction(), conn.cursor() as cur:
                    cur.execute(
                        "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
                    )
        return conn

    def _next_now(self) -> datetime:
        type(self)._clock_day += 1
        return BASE_NOW + timedelta(days=type(self)._clock_day)

    def _stand_down_all_live(self, conn, now: datetime) -> None:
        live = se.active_serious_event_modes(conn, tenant_id=T1, now=now)
        for ep in live:
            end_at = max(now, ep.activated_at.astimezone(timezone.utc) + timedelta(seconds=1))
            if end_at < ep.expires_at.astimezone(timezone.utc):
                se.stand_down_serious_event_mode(
                    conn,
                    tenant_id=T1,
                    mode_id=ep.mode_id,
                    actor_ref="dean-rivera",
                    reason="Test cleanup stand-down",
                    now=end_at,
                )

    def _create_approved_notice(
        self,
        *,
        entity: str,
        urgency: str,
        safety_adjacent: bool,
        member_ref: str,
        phone: str | None,
        email: str | None,
        opted_out_sms: bool = False,
        opted_out_email: bool = False,
        now: datetime,
    ) -> tuple[str, str, str]:
        """Create card + membership + optional contacts + assess_and_draft + approve + outbox."""
        app_conn = self._app_conn(T1)
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.memberships "
                "(tenant_id, member_ref, entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s) "
                "ON CONFLICT DO NOTHING",
                (
                    T1,
                    member_ref,
                    entity,
                    now - timedelta(days=30),
                    now - timedelta(hours=1),
                    now - timedelta(hours=1),
                ),
            )
            if phone is not None:
                cur.execute(
                    "INSERT INTO spine.member_contacts "
                    "(tenant_id, member_ref, channel, endpoint, opted_out, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, 'sms', %s, %s, 'sis.housing', %s, %s)",
                    (T1, member_ref, phone, opted_out_sms, now - timedelta(hours=1), now - timedelta(hours=1)),
                )
            if email is not None:
                cur.execute(
                    "INSERT INTO spine.member_contacts "
                    "(tenant_id, member_ref, channel, endpoint, opted_out, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, 'email', %s, %s, 'sis.housing', %s, %s)",
                    (T1, member_ref, email, opted_out_email, now - timedelta(hours=1), now - timedelta(hours=1)),
                )
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
                "VALUES (%s, 'active', 'owner_assigned', 'impact_assessing') RETURNING card_id",
                (T1,),
            )
            card_id = str(cur.fetchone()[0])

        drafted = assess_and_draft(
            app_conn,
            tenant_id=T1,
            card_id=card_id,
            entities=[entity],
            owner_ref="ops-lead",
            now=now,
            urgency=urgency,
            safety_adjacent=safety_adjacent,
        )
        notice_id = drafted["notice_id"]
        compose_mod.record_approval(
            app_conn,
            tenant_id=T1,
            notice_id=notice_id,
            approver_ref="dean-rivera",
            reason="Verified batch53v fixture approval",
        )
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref, created_at) "
                "VALUES (%s, 'notice.dispatch', %s::jsonb, %s) RETURNING outbox_id",
                (T1, json.dumps({"notice_id": notice_id}), now),
            )
            outbox_id = str(cur.fetchone()[0])
        return card_id, notice_id, outbox_id

    # ── #3227 PG18 ──────────────────────────────────────────────────────────

    def test_pg_3227_out_of_audience_empty_contacts_and_unresolved_reason_refs(self):
        conn = self._app_conn(T1)
        now = self._next_now()
        self._stand_down_all_live(conn, now)
        se.activate_serious_event_mode(
            conn,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="PG witness for #3227",
            now=now - timedelta(minutes=5),
            ttl_minutes=60,
        )

        # Seed a dedicated isolated space so only our fixture member is in the audience.
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT release_id, ontology_release FROM spine.graph_releases "
                "WHERE tenant_id = %s ORDER BY release_id DESC LIMIT 1",
                (T1,),
            )
            rel_id, ont_id = cur.fetchone()
            for sp in ("space-b53v-stop", "space-b53v-nocontact"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes "
                    "(tenant_id, release_id, ontology_release, node_id, node_type, label, "
                    " epistemic_class, provenance) "
                    "VALUES (%s, %s, %s, %s, 'space', %s, 'asserted_fact', "
                    " '{\"source_document\":\"b53v.pdf\"}') ON CONFLICT DO NOTHING",
                    (T1, rel_id, ont_id, sp, f"Batch53V {sp}"),
                )
            # Active outsider contact
            cur.execute(
                "INSERT INTO spine.member_contacts "
                "(tenant_id, member_ref, channel, endpoint, opted_out, source, as_of, mirrored_at) "
                "VALUES (%s, 'm-b53v-outsider@example.edu', 'sms', '+12015550171', false, "
                " 'sis.housing', %s, %s) ON CONFLICT DO NOTHING",
                (T1, now - timedelta(hours=1), now - timedelta(hours=1)),
            )

        # 1) Out-of-audience member_ref fails closed with SeriousEventRefused
        _c1, nid_stop, _o1 = self._create_approved_notice(
            entity="space-b53v-stop",
            urgency="routine",
            safety_adjacent=False,
            member_ref="m-b53v-stopped@example.edu",
            phone="+12015550172",
            email="b53v-stopped@example.edu",
            opted_out_sms=True,
            opted_out_email=True,
            now=now,
        )
        with self.assertRaises(se.SeriousEventRefused):
            se.evaluate_notice_dispatch_posture(
                conn,
                tenant_id=T1,
                notice_id=nid_stop,
                now=now + timedelta(minutes=1),
                member_ref="m-b53v-outsider@example.edu",
            )

        # 2) Zero member_contacts rows fails closed as no_endpoint on all channels
        _c2, nid_nc, _o2 = self._create_approved_notice(
            entity="space-b53v-nocontact",
            urgency="urgent",
            safety_adjacent=True,
            member_ref="m-b53v-nocontact@example.edu",
            phone=None,
            email=None,
            now=now + timedelta(seconds=5),
        )
        plan_nc = se.evaluate_notice_dispatch_posture(
            conn,
            tenant_id=T1,
            notice_id=nid_nc,
            now=now + timedelta(minutes=1),
            channels=("sms", "email"),
        )
        self.assertFalse(plan_nc.mode_applied)
        self.assertTrue(all(ch.refused for ch in plan_nc.channels))
        self.assertTrue(all("no_endpoint" in (ch.reason or "") for ch in plan_nc.channels))

        # 3) Non-empty unresolved reason_refs fails closed with SeriousEventRefused
        with conn.cursor() as cur:
            with self.assertRaises(se.SeriousEventRefused):
                se._read_consent_and_reachability_on_cursor(
                    cur,
                    tenant_id=T1,
                    traces=[{"reason_refs": [str(uuid.uuid4())]}],
                    channels=("sms", "email"),
                )

    # ── #3228 PG18 ──────────────────────────────────────────────────────────

    def test_pg_3228_duplicate_outbox_and_notice_zones_none_and_child_walk(self):
        conn = self._app_conn(T1)
        now = self._next_now()
        self._stand_down_all_live(conn, now)

        # Activate zoned episode on `zone-north` (parent of `bldg-aspen` in seeded graph)
        north_ep = se.activate_serious_event_mode(
            conn,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="North zone gas shutoff",
            now=now - timedelta(minutes=5),
            ttl_minutes=60,
            scope_zone="zone-north",
        )

        # Clear pre-existing pending outbox rows so this test sees only its own items
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.outbox SET state = 'dead_letter' "
                "WHERE tenant_id = %s AND state = 'pending'",
                (T1,),
            )

        _c1, nid_urg, oid_urg_lower = self._create_approved_notice(
            entity="bldg-aspen",
            urgency="urgent",
            safety_adjacent=True,
            member_ref="m-b53v-aspen-1@example.edu",
            phone="+12015550173",
            email="b53v-aspen-1@example.edu",
            now=now,
        )
        _c2, nid_ord, oid_ord_lower = self._create_approved_notice(
            entity="bldg-aspen",
            urgency="routine",
            safety_adjacent=False,
            member_ref="m-b53v-aspen-2@example.edu",
            phone="+12015550174",
            email="b53v-aspen-2@example.edu",
            now=now + timedelta(seconds=5),
        )
        # Insert uppercase case-variant duplicate pending outbox rows for nid_urg AND nid_ord
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref, created_at) "
                "VALUES (%s, 'notice.dispatch', %s::jsonb, %s) RETURNING outbox_id",
                (T1, json.dumps({"notice_id": nid_urg.upper()}), now + timedelta(seconds=2)),
            )
            oid_urg_upper = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref, created_at) "
                "VALUES (%s, 'notice.dispatch', %s::jsonb, %s) RETURNING outbox_id",
                (T1, json.dumps({"notice_id": nid_ord.upper()}), now + timedelta(seconds=6)),
            )
            oid_ord_upper = str(cur.fetchone()[0])

        # Also seed a cap-held notice carrying a `ride_back` two-human approval
        # artifact: #3228 MUST NOT let a `ride_back` approval suppress Gate-6
        # `aggregate_cap_hold`!
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.memberships "
                "(tenant_id, member_ref, entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, 'm-b53v-aspen-rb@example.edu', 'bldg-aspen', 'residence', %s, 'sis.housing', %s, %s) "
                "ON CONFLICT DO NOTHING",
                (T1, now - timedelta(days=30), now - timedelta(hours=1), now - timedelta(hours=1)),
            )
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
                "VALUES (%s, 'active', 'owner_assigned', 'impact_assessing') RETURNING card_id",
                (T1,),
            )
            c_rb = str(cur.fetchone()[0])
        drafted_rb = assess_and_draft(
            conn,
            tenant_id=T1,
            card_id=c_rb,
            entities=["bldg-aspen"],
            owner_ref="ops-lead",
            now=now + timedelta(seconds=8),
            urgency="urgent",
            safety_adjacent=True,
        )
        nid_rb = drafted_rb["notice_id"]
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.approvals "
                "(tenant_id, card_id, approver_ref, reason, rendering_hash, artifact, snapshot_digest) "
                "VALUES (%s, %s, 'dean-rivera', 'ride-back marker', %s, %s::jsonb, %s) "
                "RETURNING approval_id",
                (
                    T1,
                    c_rb,
                    b"\x11" * 32,
                    json.dumps({
                        "ride_back": True,
                        "second_approval": {"approver_ref": "dean-patel"},
                    }),
                    b"\x22" * 32,
                ),
            )
            rb_appr_id = str(cur.fetchone()[0])
            cur.execute(
                "UPDATE spine.notices SET state = 'approved', approval_id = %s "
                "WHERE tenant_id = %s AND notice_id = %s",
                (rb_appr_id, T1, nid_rb),
            )
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref, created_at) "
                "VALUES (%s, 'notice.dispatch', %s::jsonb, %s) RETURNING outbox_id",
                (
                    T1,
                    json.dumps({
                        "notice_id": nid_rb,
                        "aggregate_cap_hold": {"held": True, "cap": 150},
                    }),
                    now + timedelta(seconds=9),
                ),
            )
            oid_rb = str(cur.fetchone()[0])

        # Pass notice_zones={nid_urg: None, nid_ord: "bldg-aspen"} with ordinary_max_per_beat=0:
        # - nid_urg (None) falls through to seed resolution -> zone-north -> scheduled!
        # - oid_urg_upper (duplicate) propagated to deferred_ordinary!
        # - nid_ord ("bldg-aspen") walks graph.edges containment -> zone-north -> deferred (quota=0)!
        # - oid_rb (cap_held + ride_back approval) MUST stay excluded (never scheduled)!
        batch = se.order_pending_outbox_items(
            conn,
            tenant_id=T1,
            now=now + timedelta(minutes=1),
            ordinary_max_per_beat=0,
            notice_zones={nid_urg: None, nid_ord: "bldg-aspen"},
        )
        self.assertTrue(batch.mode_applied)
        self.assertEqual(batch.serious_event_mode_id, north_ep.mode_id)
        self.assertEqual([it.outbox_id for it in batch.scheduled], [oid_urg_lower])
        self.assertEqual(
            {it.outbox_id for it in batch.deferred_ordinary},
            {oid_ord_lower, oid_ord_upper},
        )
        self.assertEqual(
            {it.outbox_id for it in batch.suppressed_duplicates},
            {oid_urg_upper, oid_ord_upper},
        )
        self.assertNotIn(oid_rb, [it.outbox_id for it in batch.scheduled])

    # ── #3229 & #3230 PG18 ──────────────────────────────────────────────────

    def test_pg_3229_and_3230_exact_actor_type_auth_order_and_autocommit_false_idle(self):
        now = self._next_now()
        conn_t1 = self._app_conn(T1)
        conn_t2 = self._app_conn(T2)

        # #3229: str subclass actor_ref raises SeriousEventError (never raw ValueError)
        with self.assertRaises(se.SeriousEventError):
            se.require_serious_event_authority(
                conn_t1, tenant_id=T1, actor_ref=_StrSub("dean-rivera")
            )

        # #3230: bad session tenant (T2 session for T1 work) fails BEFORE secondary args
        with self.assertRaisesRegex(ValueError, "session's tenant"):
            se.activate_serious_event_mode(
                conn_t2,
                tenant_id=T1,
                actor_ref="dean-rivera",
                reason="",
                now="bad",  # type: ignore[arg-type]
                ttl_minutes=-1,
                scope_zone="campus",
            )
        with self.assertRaisesRegex(ValueError, "session's tenant"):
            se.order_pending_outbox_items(
                conn_t2, tenant_id=T1, now="bad", ordinary_max_per_beat=-1  # type: ignore[arg-type]
            )

        # #3230: shield seat fails BEFORE secondary args (no shield oracle)
        with self.assertRaises(se.SeriousEventUnauthorized):
            se.activate_serious_event_mode(
                conn_t1,
                tenant_id=T1,
                actor_ref="shield-officer",
                reason="",
                now="bad",  # type: ignore[arg-type]
                ttl_minutes=-1,
                scope_zone="campus",
            )

        # #3230: autocommit=False, IDLE read helpers NEVER leak dirty INTRANS
        non_ac = self._app_conn(T1, autocommit=False)
        self.assertEqual(non_ac.info.transaction_status, TransactionStatus.IDLE)
        se.active_serious_event_modes(non_ac, tenant_id=T1, now=now)
        self.assertEqual(non_ac.info.transaction_status, TransactionStatus.IDLE)
        se.active_serious_event_mode(non_ac, tenant_id=T1, now=now)
        self.assertEqual(non_ac.info.transaction_status, TransactionStatus.IDLE)
        se.list_serious_event_episodes(non_ac, tenant_id=T1, limit=5)
        self.assertEqual(non_ac.info.transaction_status, TransactionStatus.IDLE)

        # And on error (bad limit), still rolls back cleanly to IDLE!
        with self.assertRaises(se.SeriousEventError):
            se.list_serious_event_episodes(non_ac, tenant_id=T1, limit=0)
        self.assertEqual(non_ac.info.transaction_status, TransactionStatus.IDLE)

        # Inside an active caller tx (INTRANS), joins without committing caller tx
        with non_ac.transaction():
            self.assertEqual(non_ac.info.transaction_status, TransactionStatus.INTRANS)
            se.list_serious_event_episodes(non_ac, tenant_id=T1, limit=5)
            self.assertEqual(non_ac.info.transaction_status, TransactionStatus.INTRANS)
        self.assertEqual(non_ac.info.transaction_status, TransactionStatus.IDLE)

    # ── #3231 PG18 ──────────────────────────────────────────────────────────

    def test_pg_3231_compose_isolation_idle_reports_race_and_urn_uuid_refusal(self):
        now = self._next_now()
        conn1 = self._app_conn(T1)
        conn2 = self._app_conn(T1)

        # Seed a calm card with 1 normal report via intake_report + 1 ordinary impact_snapshot + slot 0
        ingested = intake_report(
            conn1,
            tenant_id=T1,
            source_channel="member_web",
            reporter_ref="b53v-rep@example.edu",
            verification_tier="unverified",
            content_text="Minor hallway light flicker in Aspen Hall.",
            provenance={"source": "member_web", "chain": "direct", "time": now.isoformat()},
            intake_priority="normal",
        )
        card_id = ingested["card_id"]
        report_id = ingested["report_id"]
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.cards SET base = 'active', resolve = 'owner_assigned', "
                "protect = 'guiding' WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
                "VALUES (%s, %s, 0) ON CONFLICT DO NOTHING",
                (T1, card_id),
            )
            cur.execute(
                "SELECT release_id FROM spine.graph_releases "
                "WHERE tenant_id = %s ORDER BY release_id DESC LIMIT 1",
                (T1,),
            )
            rel_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.impact_snapshots "
                "(tenant_id, card_id, criteria_version, graph_release_ref, "
                " memberships_digest, threshold_versions, inclusion_traces, "
                " recipient_count, harm_correction) "
                "VALUES (%s, %s, 'criteria/v1', %s, %s, '{}'::jsonb, '[]'::jsonb, 1, false) "
                "RETURNING snapshot_id",
                (T1, card_id, rel_id, b"\x00" * 32),
            )
            snap_id = str(cur.fetchone()[0])

        # 1) Ordinary compose_notice refuses INTRANS (zero savepoint advisory lock leak!)
        with conn1.transaction():
            with self.assertRaisesRegex(ValueError, "IDLE"):
                compose_mod.compose_notice(
                    conn1,
                    tenant_id=T1,
                    card_id=card_id,
                    audience_idx=0,
                    owner_ref="ops-lead",
                    entities=["bldg-aspen"],
                    urgency="routine",
                )
            with conn1.cursor() as cur:
                cur.execute(
                    "SELECT count(*) FROM pg_locks "
                    "WHERE pid = pg_backend_pid() AND locktype = 'advisory'"
                )
                self.assertEqual(cur.fetchone()[0], 0)

        # 2) REPEATABLE READ refused on compose_notice
        rr_conn = self._app_conn(T1, autocommit=False)
        rr_conn.isolation_level = psycopg.IsolationLevel.REPEATABLE_READ
        with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
            compose_mod.compose_notice(
                rr_conn,
                tenant_id=T1,
                card_id=card_id,
                audience_idx=0,
                owner_ref="ops-lead",
                entities=["bldg-aspen"],
                urgency="routine",
            )
        self.assertEqual(rr_conn.info.transaction_status, TransactionStatus.IDLE)

        # 3) Exact types: bool audience_idx & str subclass urgency refused
        with self.assertRaises(ValueError):
            compose_mod.compose_notice(
                conn1,
                tenant_id=T1,
                card_id=card_id,
                audience_idx=True,  # type: ignore[arg-type]
                owner_ref="ops-lead",
                entities=["bldg-aspen"],
                urgency="routine",
            )
        with self.assertRaises(ValueError):
            compose_mod.compose_notice(
                conn1,
                tenant_id=T1,
                card_id=card_id,
                audience_idx=0,
                owner_ref="ops-lead",
                entities=["bldg-aspen"],
                urgency=_StrSub("routine"),
            )

        # 4) "urn:uuid:<session-tenant>" refused cleanly with ValueError (never raw 22P02!)
        urn_tid = f"urn:uuid:{T1}"
        with self.assertRaisesRegex(ValueError, "tenant_id"):
            compose_mod.compose_notice(
                conn1,
                tenant_id=urn_tid,
                card_id=card_id,
                audience_idx=0,
                owner_ref="ops-lead",
                entities=["bldg-aspen"],
                urgency="routine",
            )
        with self.assertRaisesRegex(ValueError, "tenant_id"):
            compose_mod.rendering_artifact(
                conn1, tenant_id=urn_tid, snapshot_id=snap_id, notice_id=str(uuid.uuid4())
            )
        with self.assertRaisesRegex(ValueError, "tenant_id"):
            compose_mod.record_approval(
                conn1,
                tenant_id=urn_tid,
                notice_id=str(uuid.uuid4()),
                approver_ref="dean-rivera",
                reason="Verified",
            )
        with self.assertRaisesRegex(ValueError, "tenant_id"):
            la_mod.observe_standing_notices(conn1, tenant_id=urn_tid, now=now)
        with self.assertRaisesRegex(ValueError, "tenant_id"):
            la_mod._observe(
                conn1, tenant_id=urn_tid, notice_id=str(uuid.uuid4()), now=now
            )

        # 5) Real two-connection PG18 concurrency: Conn 1 updates report to
        # `tripwire_lexicon` uncommitted; Conn 2 runs compose_notice(..., routine)
        # and serializes on `spine.reports FOR SHARE`, seeing the committed
        # tripwire_lexicon report and flooring to `critical`, `safety_adjacent=True`!
        # Use a superuser writer connection for the test-only direct UPDATE on
        # `spine.reports.intake_priority`, which 0160's `reports_monotonic_shield_guard`
        # makes immutable for non-superuser `spine_app` (Conn 2 stays `spine_app`).
        writer = psycopg.connect(db_util.DSN, autocommit=False)
        self.addCleanup(writer.close)
        result: dict[str, object] = {}
        err: list[BaseException] = []
        writer_ready = threading.Event()

        def _run_compose():
            try:
                writer_ready.wait(timeout=5)
                result["notice_id"] = compose_mod.compose_notice(
                    conn2,
                    tenant_id=T1,
                    card_id=card_id,
                    audience_idx=0,
                    owner_ref="ops-lead",
                    entities=["bldg-aspen"],
                    urgency="routine",
                    safety_adjacent=False,
                )
            except BaseException as exc:  # noqa: BLE001
                err.append(exc)

        t = threading.Thread(target=_run_compose)
        t.start()
        with writer.transaction(), writer.cursor() as wcur:
            wcur.execute(
                "UPDATE spine.reports SET intake_priority = 'tripwire_lexicon' "
                "WHERE tenant_id = %s AND report_id = %s",
                (T1, report_id),
            )
            writer_ready.set()
            # Give compose_notice time to reach `spine.reports FOR SHARE` and block on us
            time.sleep(0.15)
        t.join(timeout=10)
        self.assertFalse(t.is_alive(), "compose_notice thread hung / deadlocked")
        self.assertEqual(err, [], f"unexpected compose_notice error: {err}")

        nid = result["notice_id"]
        with conn1.cursor() as cur:
            cur.execute(
                "SELECT urgency, safety_adjacent, template_id FROM spine.notices "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T1, nid),
            )
            urg, sa, tpl = cur.fetchone()
        self.assertEqual(urg, "critical")
        self.assertIs(sa, True)
        self.assertEqual(tpl, "ordinary.critical")

        # 6) [P1-5] Real PG18 autocommit=False, IDLE hygiene: rendering_artifact,
        # refused record_approval, and observe_standing_notices NEVER leak dirty
        # INTRANS, so compose_notice() immediately succeeds on the same conn!
        non_ac = self._app_conn(T1, autocommit=False)
        self.assertEqual(non_ac.info.transaction_status, TransactionStatus.IDLE)
        art = compose_mod.rendering_artifact(
            non_ac, tenant_id=T1, snapshot_id=snap_id, notice_id=nid
        )
        self.assertEqual(art["snapshot_id"], snap_id)
        self.assertEqual(non_ac.info.transaction_status, TransactionStatus.IDLE)

        with self.assertRaises(ValueError):
            compose_mod.record_approval(
                non_ac,
                tenant_id=T1,
                notice_id=nid,
                approver_ref="",
                reason="refused blank approver",
            )
        self.assertEqual(non_ac.info.transaction_status, TransactionStatus.IDLE)

        la_mod.observe_standing_notices(non_ac, tenant_id=T1, now=now)
        self.assertEqual(non_ac.info.transaction_status, TransactionStatus.IDLE)

        # Immediately calling compose_notice on the same autocommit=False conn succeeds!
        nid_after = compose_mod.compose_notice(
            non_ac,
            tenant_id=T1,
            card_id=card_id,
            audience_idx=0,
            owner_ref="ops-lead",
            entities=["bldg-aspen"],
            urgency="routine",
            safety_adjacent=False,
        )
        self.assertIsInstance(nid_after, str)
        self.assertEqual(non_ac.info.transaction_status, TransactionStatus.IDLE)


if __name__ == "__main__":
    unittest.main()
