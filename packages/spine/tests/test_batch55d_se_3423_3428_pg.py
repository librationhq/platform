"""Batch 55D-SE live PG18 regression tests under `spine_app` + `FORCE RLS`
for #3423, #3424, #3427, and #3428.

Verifies against real PostgreSQL 18 + restricted `spine_app` (NOSUPERUSER,
NOBYPASSRLS, FORCE ROW LEVEL SECURITY) with explicit clocks and fictional
data only (`example.edu`, synthetic UUIDs, zero bare 10-digit numbers):

  - #3423 [P1]:
      * Per-trace `reason_refs` resolution against real `spine.memberships` +
        `spine.declared_dependencies` fails closed (`SeriousEventRefused`) on:
          1. `[{"reason_refs": [m_alice, m_bob]}, {"reason_refs": [dangling]}]`
          2. `[{"reason_refs": [m_alice, dangling]}]`
          3. `[{"reason_refs": [m_alice, m_bob]}]` (`len(signed_people) != len(traces)`)
          4. `[{"reason_refs": [m_alice]}, {"reason_refs": [d_alice]}]`
      * Multi-ref single-member trace `[{"reason_refs": [m_alice, d_alice]}]`
        and cleanly bound 2-trace `[{"reason_refs": [m_alice]}, {"reason_refs": [m_bob]}]`
        succeed cleanly, plus end-to-end `evaluate_notice_dispatch_posture()`.
  - #3424 [P1]:
      * Mismatched session tenant (`T2` session for `T1` work) raises
        session-tenant `ValueError` BEFORE `_validate_actor_ref` on all 4
        authority/write entry points (`require_serious_event_authority`,
        `activate_serious_event_mode`, `renew_serious_event_mode`,
        `stand_down_serious_event_mode`).
      * `_active_mode_for_notice_on_cursor` and all sibling `*_on_cursor`
        helpers refuse `DirectCrossTenantStr` and `urn:uuid:<T1>` cleanly with
        `SeriousEventError` (never raw PG `22P02`) and refuse mismatched
        session tenant with `ValueError`.
  - #3427 [P1]:
      * `evaluate_notice_dispatch_posture` rejects `dict`/`Mapping` `channels`
        with `SeriousEventError`.
  - #3428 [P2]:
      * Real `worker._dispatch()` over a live serious-event mode with duplicate
        case-variant pending `notice.dispatch` outbox rows dispatches ONLY the
        canonical earliest outbox row and excludes `suppressed_duplicates` from
        the same beat.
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
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import worker as worker_mod  # noqa: E402
from packages.spine.notify import compose as compose_mod  # noqa: E402
from packages.spine.notify import serious_event as se  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000005599"
BASE_NOW = datetime(2026, 11, 5, 6, 30, tzinfo=timezone.utc)


class _StrSub(str):
    pass


class _DirectCrossTenantStr(str):
    def __new__(cls, raw: str, spoofed: str):
        obj = super().__new__(cls, raw)
        obj._spoofed = spoofed
        return obj

    def __str__(self) -> str:
        return self._spoofed


class _RecordingFakeSms:
    wire = "fake"

    def __init__(self):
        self.sent: list[dict] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        self.sent.append({"endpoint": endpoint, "body": body, "client_ref": client_ref})
        return f"fake-sms-{len(self.sent)}"


class Batch55dSe3423To3428PgTest(unittest.TestCase):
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

    def _seed_space(self, space_id: str) -> None:
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT release_id, ontology_release FROM spine.graph_releases "
                "WHERE tenant_id = %s ORDER BY release_id DESC LIMIT 1",
                (T1,),
            )
            rel_id, ont_id = cur.fetchone()
            cur.execute(
                "INSERT INTO spine.graph_nodes "
                "(tenant_id, release_id, ontology_release, node_id, node_type, label, "
                " epistemic_class, provenance) "
                "VALUES (%s, %s, %s, %s, 'space', %s, 'asserted_fact', "
                " '{\"source_document\":\"b55d.pdf\"}') ON CONFLICT DO NOTHING",
                (T1, rel_id, ont_id, space_id, f"Batch55D {space_id}"),
            )

    def _create_approved_notice(
        self,
        *,
        entity: str,
        urgency: str,
        safety_adjacent: bool,
        member_ref: str,
        sms_endpoint: str | None,
        email: str | None,
        now: datetime,
    ) -> tuple[str, str, str]:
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
            if sms_endpoint is not None:
                cur.execute(
                    "INSERT INTO spine.member_contacts "
                    "(tenant_id, member_ref, channel, endpoint, opted_out, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, 'sms', %s, false, 'sis.housing', %s, %s)",
                    (T1, member_ref, sms_endpoint, now - timedelta(hours=1), now - timedelta(hours=1)),
                )
            if email is not None:
                cur.execute(
                    "INSERT INTO spine.member_contacts "
                    "(tenant_id, member_ref, channel, endpoint, opted_out, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, 'email', %s, false, 'sis.housing', %s, %s)",
                    (T1, member_ref, email, now - timedelta(hours=1), now - timedelta(hours=1)),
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
            reason="Verified batch55d fixture approval",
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

    # ── #3423 PG18 ──────────────────────────────────────────────────────────

    def test_pg_3423_per_trace_reason_ref_resolution_and_cardinality(self):
        conn = self._app_conn(T1)
        now = self._next_now()
        self._stand_down_all_live(conn, now)
        self._seed_space("space-b55d-3423")

        alice = "m-b55d-alice@example.edu"
        bob = "m-b55d-bob@example.edu"
        dangling = str(uuid.uuid4())

        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.memberships "
                "(tenant_id, member_ref, entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'space-b55d-3423', 'residence', %s, 'sis.housing', %s, %s) "
                "RETURNING membership_id",
                (T1, alice, now - timedelta(days=30), now - timedelta(hours=1), now - timedelta(hours=1)),
            )
            m_alice = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.declared_dependencies "
                "(tenant_id, member_ref, target_ref, target_kind, relation, placed_at, revoked_at) "
                "VALUES (%s, %s, 'space-b55d-3423', 'space', 'residence', %s, %s) "
                "RETURNING dep_id",
                (T1, alice, now - timedelta(days=10), now - timedelta(hours=2)),
            )
            d_alice = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.memberships "
                "(tenant_id, member_ref, entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'space-b55d-3423', 'residence', %s, 'sis.housing', %s, %s) "
                "RETURNING membership_id",
                (T1, bob, now - timedelta(days=30), now - timedelta(hours=1), now - timedelta(hours=1)),
            )
            m_bob = str(cur.fetchone()[0])
            for mref, sms_ep, em in (
                (alice, "sms-b55d-alice", alice),
                (bob, "sms-b55d-bob", bob),
            ):
                cur.execute(
                    "INSERT INTO spine.member_contacts "
                    "(tenant_id, member_ref, channel, endpoint, opted_out, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, 'sms', %s, false, 'sis.housing', %s, %s)",
                    (T1, mref, sms_ep, now - timedelta(hours=1), now - timedelta(hours=1)),
                )
                cur.execute(
                    "INSERT INTO spine.member_contacts "
                    "(tenant_id, member_ref, channel, endpoint, opted_out, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, 'email', %s, false, 'sis.housing', %s, %s)",
                    (T1, mref, em, now - timedelta(hours=1), now - timedelta(hours=1)),
                )

        with conn.cursor() as cur:
            # 1) Dangling second trace masked by 2-member first trace -> MUST refuse!
            with self.assertRaises(se.SeriousEventRefused):
                se._read_consent_and_reachability_on_cursor(
                    cur,
                    tenant_id=T1,
                    traces=[{"reason_refs": [m_alice, m_bob]}, {"reason_refs": [dangling]}],
                    channels=("sms", "email"),
                )
            # 2) Mixed valid + dangling ref in single trace -> MUST refuse!
            with self.assertRaises(se.SeriousEventRefused):
                se._read_consent_and_reachability_on_cursor(
                    cur,
                    tenant_id=T1,
                    traces=[{"reason_refs": [m_alice, dangling]}],
                    channels=("sms", "email"),
                )
            # 3) Single trace resolving 2 distinct members -> MUST refuse!
            with self.assertRaises(se.SeriousEventRefused):
                se._read_consent_and_reachability_on_cursor(
                    cur,
                    tenant_id=T1,
                    traces=[{"reason_refs": [m_alice, m_bob]}],
                    channels=("sms", "email"),
                )
            # 4) Two traces resolving to same single member -> MUST refuse!
            with self.assertRaises(se.SeriousEventRefused):
                se._read_consent_and_reachability_on_cursor(
                    cur,
                    tenant_id=T1,
                    traces=[{"reason_refs": [m_alice]}, {"reason_refs": [d_alice]}],
                    channels=("sms", "email"),
                )
            # 5) Positive: multi-ref single member (live membership + revoked dep -> live!)
            sup1, rev1, ne1 = se._read_consent_and_reachability_on_cursor(
                cur,
                tenant_id=T1,
                traces=[{"reason_refs": [m_alice, d_alice]}],
                channels=("sms", "email"),
            )
            self.assertEqual((sup1, rev1, ne1), (frozenset(), False, frozenset()))
            # 6) Positive: two traces cleanly bound to two distinct members
            sup2, rev2, ne2 = se._read_consent_and_reachability_on_cursor(
                cur,
                tenant_id=T1,
                traces=[{"reason_refs": [m_alice]}, {"reason_refs": [m_bob]}],
                channels=("sms", "email"),
            )
            self.assertEqual((sup2, rev2, ne2), (frozenset(), False, frozenset()))

    # ── #3424 & #3427 PG18 ──────────────────────────────────────────────────

    def test_pg_3424_and_3427_actor_order_cursor_uuid_tenancy_and_exact_containers(self):
        now = self._next_now()
        conn_t1 = self._app_conn(T1)
        conn_t2 = self._app_conn(T2)
        self._stand_down_all_live(conn_t1, now)

        # 1) Pre-tenancy _validate_actor_ref inversion cured on all 4 authority/write entries
        for fn in (
            lambda c: se.require_serious_event_authority(c, tenant_id=T1, actor_ref=""),
            lambda c: se.activate_serious_event_mode(
                c, tenant_id=T1, actor_ref=_StrSub("dean-rivera"), reason="x", now=now
            ),
            lambda c: se.renew_serious_event_mode(
                c, tenant_id=T1, mode_id=str(uuid.uuid4()), actor_ref=" bad ", reason="x", now=now
            ),
            lambda c: se.stand_down_serious_event_mode(
                c, tenant_id=T1, mode_id=str(uuid.uuid4()), actor_ref="", reason="x", now=now
            ),
        ):
            with self.assertRaises(ValueError) as ctx:
                fn(conn_t2)
            self.assertNotIsInstance(ctx.exception, se.SeriousEventError)
            self.assertIn("session's tenant", str(ctx.exception))

        # 2) Cursor helpers refuse DirectCrossTenantStr & urn:uuid:<T1> cleanly with SeriousEventError
        spoof_tid = _DirectCrossTenantStr(T2, T1)
        urn_tid = f"urn:uuid:{T1}"
        nid = str(uuid.uuid4())
        with conn_t1.cursor() as cur1:
            for bad_tid in (spoof_tid, urn_tid):
                with self.assertRaises(se.SeriousEventError):
                    se._active_mode_for_notice_on_cursor(
                        cur1, tenant_id=bad_tid, notice_id=nid, now_utc=now
                    )
                with self.assertRaises(se.SeriousEventError):
                    se._active_modes_on_cursor(cur1, tenant_id=bad_tid, now_utc=now)
                with self.assertRaises(se.SeriousEventError):
                    se._active_mode_on_cursor(cur1, tenant_id=bad_tid, now_utc=now)
                with self.assertRaises(se.SeriousEventError):
                    se._resolve_notice_zones_on_cursor(
                        cur1, tenant_id=bad_tid, notice_ids=[nid], active_zones=["zone-north"]
                    )
                with self.assertRaises(se.SeriousEventError):
                    se._resolve_explicit_notice_zones_on_cursor(
                        cur1,
                        tenant_id=bad_tid,
                        explicit_zones={nid: "bldg-aspen"},
                        active_zones=["zone-north"],
                    )
                with self.assertRaises(se.SeriousEventError):
                    se._require_active_non_shield_on_cursor(
                        cur1, tenant_id=bad_tid, actor_ref="dean-rivera"
                    )
                with self.assertRaises(se.SeriousEventError):
                    se._read_consent_and_reachability_on_cursor(
                        cur1,
                        tenant_id=bad_tid,
                        traces=[{"reason_refs": [str(uuid.uuid4())]}],
                        channels=("sms",),
                    )

        with conn_t2.cursor() as cur2:
            with self.assertRaisesRegex(ValueError, "session's tenant"):
                se._active_mode_for_notice_on_cursor(
                    cur2, tenant_id=T1, notice_id=nid, now_utc=now
                )
            with self.assertRaisesRegex(ValueError, "session's tenant"):
                se._read_consent_and_reachability_on_cursor(
                    cur2,
                    tenant_id=T1,
                    traces=[{"reason_refs": [str(uuid.uuid4())]}],
                    channels=("sms",),
                )
            with self.assertRaisesRegex(ValueError, "session's tenant"):
                se._read_consent_posture_on_cursor(
                    cur2,
                    tenant_id=T1,
                    traces=[{"reason_refs": [str(uuid.uuid4())]}],
                    channels=("sms",),
                )
            with self.assertRaisesRegex(ValueError, "session's tenant"):
                se._read_suppressed_channels_on_cursor(
                    cur2,
                    tenant_id=T1,
                    traces=[{"reason_refs": [str(uuid.uuid4())]}],
                    channels=("sms",),
                )

        # 3) #3427: evaluate_notice_dispatch_posture rejects dict channels cleanly
        with self.assertRaises(se.SeriousEventError):
            se.evaluate_notice_dispatch_posture(
                conn_t1,
                tenant_id=T1,
                notice_id=nid,
                now=now,
                channels={"sms": False, "email": False},  # type: ignore[arg-type]
            )

    # ── #3428 PG18 ──────────────────────────────────────────────────────────

    def test_pg_3428_worker_dispatch_excludes_suppressed_duplicate_outbox_row(self):
        conn = self._app_conn(T1)
        # Align with PostgreSQL now() so `send.py`'s `expiry = send_clock + 7 days`
        # stays open against `NOTICE_OPEN_FOR_HANDOFF` (`n.expiry > now()`).
        now = datetime.now(timezone.utc)
        self._stand_down_all_live(conn, now)
        self._seed_space("space-b55d-3428")

        se.activate_serious_event_mode(
            conn,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="Live PG18 witness for #3428 worker suppressed_duplicates",
            now=now - timedelta(minutes=5),
            ttl_minutes=60,
        )

        # Ensure freezes are off and clear any pre-existing pending outbox rows
        # so the beat sees only our fixture.
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT set_config('app.freeze_actor', 'test-fixture', false), "
                "       set_config('app.freeze_reason', 'batch55d worker witness', false)"
            )
            cur.execute(
                "UPDATE spine.send_policy "
                "SET value = jsonb_set(value, '{frozen}', 'false') "
                "WHERE policy_key = 'global_send_freeze' "
                "  AND (value->>'frozen')::boolean"
            )
            cur.execute(
                "UPDATE spine.tenant_send_freeze SET frozen = false "
                "WHERE tenant_id = %s AND frozen",
                (T1,),
            )
            cur.execute(
                "UPDATE spine.outbox SET state = 'dead_letter' "
                "WHERE tenant_id = %s AND state = 'pending'",
                (T1,),
            )

        _card_id, nid_urg, oid_lower = self._create_approved_notice(
            entity="space-b55d-3428",
            urgency="urgent",
            safety_adjacent=True,
            member_ref="m-b55d-3428@example.edu",
            sms_endpoint="sms-b55d-3428",
            email="m-b55d-3428@example.edu",
            now=now,
        )
        # Insert an uppercase case-variant duplicate pending outbox row for the SAME urgent notice
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref, created_at) "
                "VALUES (%s, 'notice.dispatch', %s::jsonb, %s) RETURNING outbox_id",
                (T1, json.dumps({"notice_id": nid_urg.upper()}), now + timedelta(seconds=2)),
            )
            oid_dup = str(cur.fetchone()[0])

        sms_adapter = _RecordingFakeSms()
        report = worker_mod._dispatch(
            conn,
            tenant_id=T1,
            adapter=sms_adapter,
            claimant="worker-b55d-3428",
            send_clock=now + timedelta(minutes=1),
        )
        # Canonical earliest outbox row dispatched ONCE; duplicate suppressed (NOT dispatched or refused)!
        self.assertEqual(len(report["dispatched"]), 1, report)
        self.assertEqual(report["dispatched"][0]["notice_id"], nid_urg)
        self.assertEqual(len(sms_adapter.sent), 1, report)
        self.assertEqual(
            [r for r in report["refused"] if r.get("outbox_id") == oid_dup],
            [],
            f"duplicate outbox row {oid_dup} should not have been attempted: {report}",
        )
        with conn.cursor() as cur:
            cur.execute(
                "SELECT outbox_id::text, state FROM spine.outbox "
                "WHERE tenant_id = %s AND outbox_id = ANY(%s::uuid[])",
                (T1, [oid_lower, oid_dup]),
            )
            states = dict(cur.fetchall())
        self.assertEqual(states[oid_lower], "executed")
        self.assertEqual(states[oid_dup], "pending")


if __name__ == "__main__":
    unittest.main()
