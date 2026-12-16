"""Live PG18 (`spine_app` + `FORCE RLS` + admin) integration suite for Batch 53Y
(#3244, #3245, #3246, #3247, #3248).

Verifies against real PostgreSQL 18 migrations, triggers, CHECK constraints,
`FORCE ROW LEVEL SECURITY`, and non-superuser `spine_app` (`NOBYPASSRLS`):

  1. #3244 [P0]: `CrossTenantStr(T2, T1)`, `EvilUUID`, forged `object.__new__(UUID)`,
     `HostileRepr`, and `urn:uuid:` blocked under BOTH superuser `admin` (where
     RLS does NOT bind!) and `spine_app` + `FORCE RLS` across `dispatch.py` and
     `restore_reach.py` with zero cross-tenant PII reads, task mutations, or
     outbox mutations; valid non-canonical UUID forms canonicalize cleanly.
  2. #3245 [P0]: Real psycopg3 `conn.isolation_level = IsolationLevel.REPEATABLE_READ`
     and `SERIALIZABLE` on `autocommit=True` IDLE connections (where outside-tx
     `SHOW transaction_isolation` still reports `'read committed'`) rejected by
     `_assert_connection_contract` and all dispatch entry points; exported
     `proceed_to_wire_in_tx()` refuses IDLE connections and `REPEATABLE READ`
     transactions, and succeeds cleanly inside a `READ COMMITTED` transaction.
  3. #3246 [P1]: `ExpiredClockBypassDT` rejected across `dispatch.py` clocks
     (including expired notice & expired DC grant); `FlipBool` / non-bool
     `fictional_only` rejected; `restore_reach.resolve_restore_reach_task()`
     rejects `SplitActorStr`, non-`str` iterables, control/bidi/surrogate chars,
     and cleanly resolves a real open task with single-pass `.strip()`, sealing
     consistent actor/reason and folding via `fold_staging()`.
  4. #3247 [P1]: `verify_hold_epoch()` does NOT consume a fresh countersigned
     `over_cap_send` grant on `stamp_thaw=False`, `budget_available=False`, or
     quiet-hours non-due `routable_channels`, preserving `revoke_dual_control()`
     and staging zero `consumed` events, while consuming cleanly when all 4
     preconditions hold; `claim_for_send()` rejects Ruling-140 shield seats
     (`ShieldSeatRefused`) and deactivated operators (`PermissionError`) before
     leasing `spine.outbox`; `proceed_to_wire_in_tx()` propagates
     `ShieldSeatRefused` instead of swallowing it into `EpochStale`.
  5. #3248 [P1]: Tenancy-first ordering (`assert_session_tenant` before secondary
     validations, `clear_notice_thaw` never returning `None` silently on
     malformed `notice_id`, `open_restore_reach_tasks` never swallowing `22P02`
     in `owed.hold_unheld`) and pre-SQL secondary UUID validation (zero PG `22P02`).

Fictional data only (`@example.edu`, `555-01xx`).
"""
from __future__ import annotations

import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import dual_control as dc  # noqa: E402
from packages.spine import roles as roles_mod  # noqa: E402
from packages.spine.notify import dispatch as dispatch_mod  # noqa: E402
from packages.spine.notify import restore_reach as rr_mod  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-0000000053b9"
RELEASE_T1 = "notify-53y-graph-t1/v1"
RELEASE_T2 = "notify-53y-graph-t2/v1"
APPROVER_T1 = "dean-rivera"
PROVOST_T1 = "provost-53y"
SHIELD_T1 = "shield-officer"  # Seeded by migration 0137 (one shield_officer per tenant)
RETIRED_T1 = "retired-53y"
APPROVER_T2 = "rival-dean-53y"


class CrossTenantStr(str):
    def __new__(cls, real_val: str, spoofed_val: str):
        obj = super().__new__(cls, real_val)
        obj._spoofed = spoofed_val
        return obj

    def __str__(self) -> str:
        return self._spoofed


class EvilUUID(uuid.UUID):
    def __str__(self) -> str:
        return T1


class HostileRepr:
    def __repr__(self) -> str:
        raise AssertionError("HostileRepr.__repr__ must never be invoked")

    def __str__(self) -> str:
        raise AssertionError("HostileRepr.__str__ must never be invoked")


class ExpiredClockBypassDT(datetime):
    def __new__(cls, real_dt: datetime, forged_dt: datetime):
        obj = super().__new__(
            cls,
            real_dt.year, real_dt.month, real_dt.day,
            real_dt.hour, real_dt.minute, real_dt.second,
            real_dt.microsecond, tzinfo=real_dt.tzinfo,
        )
        obj._forged = forged_dt
        return obj

    def astimezone(self, tz=None):
        return self

    def __ge__(self, other):
        return False

    def __le__(self, other):
        return False

    def __lt__(self, other):
        return False

    def __sub__(self, other):
        return self._forged - other


class FlipBool:
    def __init__(self) -> None:
        self._n = 0

    def __bool__(self) -> bool:
        self._n += 1
        return self._n == 1


class SplitActorStr(str):
    def __new__(cls, base: str):
        obj = super().__new__(cls, base)
        obj._calls = 0
        return obj

    def __iter__(self):
        return iter("X")

    def strip(self, chars=None):
        self._calls += 1
        return f"actor-split-{self._calls}"


class TestBatch53YDispatchRestorePG(unittest.TestCase):
    """Live PG18 verification under `spine_app` (`NOBYPASSRLS`, `FORCE RLS`) and `admin`."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        cls.live_now = datetime.now(timezone.utc)
        with cls.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.tenants SET synthetic = true, timezone = %s "
                "WHERE tenant_id = %s",
                ("America/Los_Angeles", T1),
            )
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash, active) VALUES "
                "(%s, %s, 'Provost 53Y', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, %s, 'Retired 53Y', crypt('meridian-sandbox', gen_salt('bf')), false) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (T1, PROVOST_T1, T1, RETIRED_T1),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) VALUES "
                "(%s, %s, 'approver', NULL, 'test:batch53y') "
                "ON CONFLICT DO NOTHING",
                (T1, PROVOST_T1),
            )
            if not roles_mod.is_shield_seat(cur, T1, SHIELD_T1):
                raise RuntimeError(f"expected 0137 seeded shield seat {SHIELD_T1!r} on T1")
            cur.execute("SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'founder (#3244)', '2026-12-16', 'batch53y t1'), "
                "       (%s, 'graph', 'founder (#3244)', '2026-12-16', 'batch53y t2')",
                (RELEASE_T1, RELEASE_T2),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, '{\"source\":\"synthetic\",\"run\":\"53y-t1\"}')",
                (T1, RELEASE_T1, cls.ontology),
            )
            # Second tenant T2
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'batch53y-rival', 'Batch53Y Rival Campus', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T2,),
            )
            cur.execute(
                "UPDATE spine.tenants SET synthetic = true, timezone = %s "
                "WHERE tenant_id = %s",
                ("America/Los_Angeles", T2),
            )
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash, active) VALUES "
                "(%s, %s, 'Rival Dean 53Y', crypt('meridian-sandbox', gen_salt('bf')), true) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (T2, APPROVER_T2),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) VALUES "
                "(%s, %s, 'approver', NULL, 'test:batch53y') "
                "ON CONFLICT DO NOTHING",
                (T2, APPROVER_T2),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, '{\"source\":\"synthetic\",\"run\":\"53y-t2\"}')",
                (T2, RELEASE_T2, cls.ontology),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def _app_conn(self, tenant_id: str = T1, *, autocommit: bool = True) -> psycopg.Connection:
        conn = psycopg.connect(db_util.DSN, autocommit=autocommit)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "SELECT current_user, rolsuper, rolbypassrls FROM pg_catalog.pg_roles "
                "WHERE rolname = current_user"
            )
            self.assertEqual(cur.fetchone(), ("spine_app", False, False))
        return conn

    def _seed_approved_notice(
        self,
        *,
        tenant_id: str,
        sfx: str,
        people: int = 2,
        urgency: str = "urgent",
    ) -> tuple[str, str, str, bytes, str]:
        release = RELEASE_T1 if tenant_id == T1 else RELEASE_T2
        space = f"space-53y-{sfx}"
        approver = APPROVER_T1 if tenant_id == T1 else APPROVER_T2
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
                "node_id, node_type, label, epistemic_class, provenance) "
                "VALUES (%s, %s, %s, %s, 'space', %s, 'asserted_fact', "
                "'{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                (tenant_id, release, self.ontology, space, f"Hall 53Y {sfx}"),
            )
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                "RETURNING card_id",
                (tenant_id,),
            )
            card_id = str(cur.fetchone()[0])
            for i in range(people):
                ref = f"m53y-{sfx}-{i:03d}"
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
                    "relation, valid_from, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                    (
                        tenant_id, ref, space,
                        self.live_now - timedelta(days=30),
                        self.live_now - timedelta(hours=1),
                        self.live_now,
                    ),
                )
        drafted = assess_and_draft(
            self.admin, tenant_id=tenant_id, card_id=card_id, entities=[space],
            owner_ref="ops-lead", now=self.live_now, urgency=urgency,
        )
        notice_id = drafted["notice_id"]
        approval_id = record_approval(
            self.admin, tenant_id=tenant_id, notice_id=notice_id,
            approver_ref=approver, reason=f"batch 53y fixture {sfx}",
        )
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "SELECT a.rendering_hash FROM spine.approvals a "
                "WHERE a.tenant_id = %s AND a.approval_id = %s",
                (tenant_id, approval_id),
            )
            rhash = bytes(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref) "
                "VALUES (%s, 'notice.dispatch', jsonb_build_object('notice_id', %s::text)) "
                "RETURNING outbox_id",
                (tenant_id, notice_id),
            )
            outbox_id = str(cur.fetchone()[0])
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        return card_id, notice_id, outbox_id, rhash, approval_id

    def test_3244_cross_tenant_str_blocked_under_admin_and_spine_app(self):
        """#3244 [P0]: CrossTenantStr(T2, T1) under session T1 MUST be refused
        under BOTH superuser admin (RLS bypassed!) and spine_app (FORCE RLS),
        preventing T2 PII exfiltration, task closure, and outbox mutation."""
        _c2, n2, o2, _h2, _a2 = self._seed_approved_notice(
            tenant_id=T2, sfx="t2-victim", people=2,
        )
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
                "recipient_ref, channel, endpoint, state, detail, accepted_at) "
                "VALUES (%s, %s, %s, 'sms', '+12015550191', 'failed', 'carrier refused', NULL)",
                (T2, n2, "m53y-t2-victim-000"),
            )
            cur.execute(
                "INSERT INTO spine.restore_reach_tasks (tenant_id, notice_id, "
                "member_ref, reason, high_need) VALUES (%s, %s, %s, 'channel_failed', false) "
                "RETURNING task_id",
                (T2, n2, "m53y-t2-victim-000"),
            )
            t2_task_id = str(cur.fetchone()[0])
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        spoof = CrossTenantStr(T2, T1)
        forged_uuid = object.__new__(uuid.UUID)
        bad_tids = (spoof, EvilUUID(T2), forged_uuid, HostileRepr(), f"urn:uuid:{T1}")
        app_t1 = self._app_conn(T1)

        for conn_label, conn in (("admin_superuser", self.admin), ("spine_app_rls", app_t1)):
            for bad_tid in bad_tids:
                with self.subTest(conn=conn_label, bad_tid=type(bad_tid).__name__):
                    with self.assertRaises(ValueError):
                        dispatch_mod.current_epoch(conn, tenant_id=bad_tid, notice_id=n2)
                    with self.assertRaises(ValueError):
                        dispatch_mod.claim_for_send(
                            conn, tenant_id=bad_tid, outbox_id=o2,
                            claimant="worker-53y", lease_seconds=60,
                        )
                    with self.assertRaises(ValueError):
                        rr_mod.derive_unreached(conn, tenant_id=bad_tid, notice_id=n2)
                    with self.assertRaises(ValueError):
                        rr_mod.open_restore_reach_tasks(conn, tenant_id=bad_tid, notice_id=n2)
                    with self.assertRaises(ValueError):
                        rr_mod.resolve_restore_reach_task(
                            conn, tenant_id=bad_tid, task_id=t2_task_id,
                            resolver_ref=APPROVER_T1, reason="cross-tenant spoof attempt",
                        )

        # Verify T2 task is still open and T2 outbox is still pending!
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            cur.execute(
                "SELECT resolved_at FROM spine.restore_reach_tasks WHERE task_id = %s",
                (t2_task_id,),
            )
            self.assertIsNone(cur.fetchone()[0])
            cur.execute("SELECT state FROM spine.outbox WHERE outbox_id = %s", (o2,))
            self.assertEqual(cur.fetchone()[0], "pending")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_3245_repeatable_read_and_proceed_to_wire_in_tx_live_pg18(self):
        """#3245 [P0]: psycopg3 conn.isolation_level=REPEATABLE_READ/SERIALIZABLE
        is refused even though pre-tx SHOW transaction_isolation says 'read committed';
        proceed_to_wire_in_tx enforces INTRANS + READ COMMITTED on live PG18."""
        _c1, n1, o1, _h1, a1 = self._seed_approved_notice(
            tenant_id=T1, sfx="iso-3245", people=2,
        )
        # 1. autocommit=True + isolation_level=REPEATABLE_READ / SERIALIZABLE
        for bad_iso in (
            psycopg.IsolationLevel.REPEATABLE_READ,
            psycopg.IsolationLevel.SERIALIZABLE,
        ):
            rr_conn = self._app_conn(T1, autocommit=True)
            rr_conn.isolation_level = bad_iso
            # Outside any transaction, PG still reports 'read committed'!
            with rr_conn.cursor() as cur:
                cur.execute("SHOW transaction_isolation")
                self.assertEqual(cur.fetchone()[0], "read committed")
            with self.assertRaises(ValueError):
                dispatch_mod.current_epoch(rr_conn, tenant_id=T1, notice_id=n1)
            with self.assertRaises(ValueError):
                dispatch_mod.claim_for_send(
                    rr_conn, tenant_id=T1, outbox_id=o1,
                    claimant="worker-3245", lease_seconds=60,
                )

        # 2. Claim cleanly at READ COMMITTED
        app = self._app_conn(T1, autocommit=True)
        dispatch_mod.claim_for_send(
            app, tenant_id=T1, outbox_id=o1,
            claimant="worker-3245", lease_seconds=60,
        )
        # IDLE cursor to proceed_to_wire_in_tx -> ValueError
        with app.cursor() as cur:
            with self.assertRaises(ValueError):
                dispatch_mod.proceed_to_wire_in_tx(
                    cur, tenant_id=T1, outbox_id=o1,
                    claimant="worker-3245", notice_id=n1, pinned_approval_id=a1,
                )
        # REPEATABLE READ tx to proceed_to_wire_in_tx -> ValueError
        with app.transaction(), app.cursor() as cur:
            cur.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
            with self.assertRaises(ValueError):
                dispatch_mod.proceed_to_wire_in_tx(
                    cur, tenant_id=T1, outbox_id=o1,
                    claimant="worker-3245", notice_id=n1, pinned_approval_id=a1,
                )
        # READ COMMITTED tx to proceed_to_wire_in_tx -> succeeds!
        with app.transaction(), app.cursor() as cur:
            res = dispatch_mod.proceed_to_wire_in_tx(
                cur, tenant_id=T1, outbox_id=o1,
                claimant="worker-3245", notice_id=n1, pinned_approval_id=a1,
            )
            self.assertIsNone(res)
        with app.cursor() as cur:
            cur.execute("SELECT state FROM spine.outbox WHERE outbox_id = %s", (o1,))
            self.assertEqual(cur.fetchone()[0], "executed")

    def test_3247_verify_hold_epoch_non_consumption_revoke_and_shield_claimant(self):
        """#3247 [P1]:
        1. verify_hold_epoch does NOT consume fresh DC grant on stamp_thaw=False,
           budget_available=False, or quiet-hours non-due rows, preserving
           revoke_dual_control(); consumes cleanly when all 4 preconditions hold.
        2. claim_for_send rejects shield seat (ShieldSeatRefused) and deactivated
           operator (PermissionError) before leasing spine.outbox."""
        _c1, n1, o1, rhash, a1 = self._seed_approved_notice(
            tenant_id=T1, sfx="overcap-3247", people=155,
        )
        app = self._app_conn(T1, autocommit=True)
        # Grant 1: also used to verify shield seat refusal WITH dual_control_request_id!
        dc1 = dc.initiate_over_cap_send(
            app, tenant_id=T1, notice_id=n1, recipient_count=155,
            artifact_hash=rhash, first_actor_ref=APPROVER_T1,
            reason="Over-cap hold release test 1", ttl_seconds=3600,
            now=self.live_now, zone=None,
        )
        dc.countersign_dual_control(
            app, tenant_id=T1, request_id=dc1.request_id,
            expected_commitment=dc1.action_commitment,
            second_actor_ref=PROVOST_T1, reason="Co-sign test 1",
            now=self.live_now + timedelta(seconds=5),
        )
        dc_now = self.live_now + timedelta(seconds=10)
        # Claim rejections: shield seat (both WITHOUT and WITH dual_control_request_id)
        # and deactivated operator refused BEFORE current_epoch() or leasing!
        with self.assertRaises(roles_mod.ShieldSeatRefused):
            dispatch_mod.claim_for_send(
                app, tenant_id=T1, outbox_id=o1,
                claimant=SHIELD_T1, lease_seconds=60,
            )
        with self.assertRaises(roles_mod.ShieldSeatRefused):
            dispatch_mod.claim_for_send(
                app, tenant_id=T1, outbox_id=o1,
                claimant=SHIELD_T1, lease_seconds=60,
                dual_control_request_id=dc1.request_id,
                dual_control_now=dc_now,
            )
        with self.assertRaises(PermissionError):
            dispatch_mod.claim_for_send(
                app, tenant_id=T1, outbox_id=o1,
                claimant=RETIRED_T1, lease_seconds=60,
            )
        with app.cursor() as cur:
            cur.execute("SELECT state FROM spine.outbox WHERE outbox_id = %s", (o1,))
            self.assertEqual(cur.fetchone()[0], "pending")
            cur.execute(
                "SELECT state FROM spine.dual_control_requests WHERE request_id = %s",
                (dc1.request_id,),
            )
            self.assertEqual(cur.fetchone()[0], "countersigned")

        # Move notice to 'dispatching' with a deferred queued SMS row (quiet hours)
        deferred_ts = self.live_now + timedelta(hours=2)
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T1, n1),
            )
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
                "recipient_ref, channel, endpoint, state, deferred_until, detail) "
                "VALUES (%s, %s, 'm53y-overcap-3247-000', 'sms', '+12015550181', "
                "'queued', %s, 'held for quiet hours')",
                (T1, n1, deferred_ts),
            )

        # Grant 1: verify_hold_epoch on non-consuming paths preserves 'countersigned' & revocability!
        # (a) stamp_thaw=False (read-only pre-check)
        dispatch_mod.verify_hold_epoch(
            app, tenant_id=T1, notice_id=n1, stamp_thaw=False,
            dual_control_request_id=dc1.request_id, dual_control_now=dc_now,
        )
        # (b) budget_available=False
        dispatch_mod.verify_hold_epoch(
            app, tenant_id=T1, notice_id=n1, stamp_thaw=True, budget_available=False,
            dual_control_request_id=dc1.request_id, dual_control_now=dc_now,
        )
        # (c) quiet hours: due_clock BEFORE deferred_ts
        dispatch_mod.verify_hold_epoch(
            app, tenant_id=T1, notice_id=n1, stamp_thaw=True, budget_available=True,
            routable_channels=("sms",), due_clock=self.live_now + timedelta(minutes=30),
            dual_control_request_id=dc1.request_id, dual_control_now=dc_now,
        )
        with app.cursor() as cur:
            cur.execute(
                "SELECT state FROM spine.dual_control_requests WHERE request_id = %s",
                (dc1.request_id,),
            )
            self.assertEqual(cur.fetchone()[0], "countersigned")
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE literal = %s AND payload->>'request_id' = %s AND payload->>'act' = 'consumed'",
                (dc.DUAL_CONTROL_EVENT_LITERAL, dc1.request_id),
            )
            self.assertEqual(cur.fetchone()[0], 0)

        # Operator revokes dc1 cleanly!
        revoked = dc.revoke_dual_control(
            app, tenant_id=T1, request_id=dc1.request_id,
            revoked_by_ref=APPROVER_T1, reason="Changed mind before morning thaw",
            now=self.live_now + timedelta(seconds=20),
        )
        self.assertEqual(revoked.state, "revoked")

        # Grant 2: when all 4 preconditions hold (due_clock >= deferred_ts), consumes once!
        dc2 = dc.initiate_over_cap_send(
            app, tenant_id=T1, notice_id=n1, recipient_count=155,
            artifact_hash=rhash, first_actor_ref=APPROVER_T1,
            reason="Over-cap hold release test 2", ttl_seconds=3600,
            now=self.live_now + timedelta(seconds=25), zone=None,
        )
        dc.countersign_dual_control(
            app, tenant_id=T1, request_id=dc2.request_id,
            expected_commitment=dc2.action_commitment,
            second_actor_ref=PROVOST_T1, reason="Co-sign test 2",
            now=self.live_now + timedelta(seconds=30),
        )
        dispatch_mod.verify_hold_epoch(
            app, tenant_id=T1, notice_id=n1, stamp_thaw=True, budget_available=True,
            routable_channels=("sms",), due_clock=deferred_ts + timedelta(minutes=1),
            dual_control_request_id=dc2.request_id,
            dual_control_now=self.live_now + timedelta(seconds=35),
        )
        with app.cursor() as cur:
            cur.execute(
                "SELECT state FROM spine.dual_control_requests WHERE request_id = %s",
                (dc2.request_id,),
            )
            self.assertEqual(cur.fetchone()[0], "consumed")

    def test_3246_and_3248_resolve_restore_reach_tenancy_first_and_fold(self):
        """#3246 + #3248: resolve_restore_reach_task rejects subclass/non-str/control
        smuggling, enforces tenancy-first, validates secondary UUIDs before SQL
        (zero 22P02), and folds cleanly on valid resolution."""
        _c1, n1, o1, _h1, _a1 = self._seed_approved_notice(
            tenant_id=T1, sfx="rr-3246", people=1,
        )
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.restore_reach_tasks (tenant_id, notice_id, "
                "member_ref, reason, high_need) VALUES (%s, %s, 'm53y-rr-3246-000', "
                "'channel_failed', false) RETURNING task_id",
                (T1, n1),
            )
            task_id = str(cur.fetchone()[0])

        app_t1 = self._app_conn(T1, autocommit=True)
        app_t2 = self._app_conn(T2, autocommit=True)

        # #3248: tenancy-first under mismatched session T2 (including clear_notice_thaw!)
        with self.assertRaisesRegex(ValueError, "tenant"):
            dispatch_mod.clear_notice_thaw(
                app_t2, tenant_id=T1, notice_id="not-a-uuid", lease_id="lease-1",
            )
        with self.assertRaisesRegex(ValueError, "tenant"):
            rr_mod.resolve_restore_reach_task(
                app_t2, tenant_id=T1, task_id="not-a-uuid",
                resolver_ref="", reason="",
            )

        # #3248: malformed secondary UUIDs raise ValueError (never psycopg 22P02!)
        for bad_u in ("not-a-uuid", f"urn:uuid:{n1}"):
            with self.assertRaises(ValueError) as ctx:
                dispatch_mod.claim_for_send(
                    app_t1, tenant_id=T1, outbox_id=bad_u,
                    claimant="w-3248", lease_seconds=60,
                )
            self.assertNotIsInstance(ctx.exception, psycopg.Error)
            with self.assertRaises(ValueError) as ctx2:
                rr_mod.resolve_restore_reach_task(
                    app_t1, tenant_id=T1, task_id=bad_u,
                    resolver_ref=APPROVER_T1, reason="valid reason",
                )
            self.assertNotIsInstance(ctx2.exception, psycopg.Error)

        # #3246: ExpiredClockBypassDT, FlipBool, SplitActorStr, list rejected
        spoof_dt = ExpiredClockBypassDT(
            self.live_now + timedelta(days=7), self.live_now - timedelta(days=7),
        )
        with self.assertRaises(ValueError):
            dispatch_mod.current_epoch(
                app_t1, tenant_id=T1, notice_id=n1, window_clock=spoof_dt,
            )
        with self.assertRaises(ValueError):
            dispatch_mod.claim_for_send(
                app_t1, tenant_id=T1, outbox_id=o1, claimant="w-3246",
                lease_seconds=60, fictional_only=FlipBool(),  # type: ignore[arg-type]
            )
        for bad_actor in (SplitActorStr("\u200b"), [APPROVER_T1], "dean\nfake", "dean\u202e"):
            with self.assertRaises(ValueError):
                rr_mod.resolve_restore_reach_task(
                    app_t1, tenant_id=T1, task_id=task_id,
                    resolver_ref=bad_actor,  # type: ignore[arg-type]
                    reason="called resident",
                )

        # Valid resolution with padded exact str -> stripped once, consistent across DB & seal, folds cleanly!
        served = rr_mod.resolve_restore_reach_task(
            app_t1, tenant_id=T1.upper(), task_id=task_id.upper(),
            resolver_ref=f"  {APPROVER_T1}  ",
            reason="  knocked on residence hall door  ",
        )
        self.assertEqual(served["resolved_by"], APPROVER_T1)
        self.assertEqual(served["task_id"], task_id)
        with app_t1.cursor() as cur:
            cur.execute(
                "SELECT resolved_by, resolved_reason FROM spine.restore_reach_tasks "
                "WHERE task_id = %s",
                (task_id,),
            )
            self.assertEqual(cur.fetchone(), (APPROVER_T1, "knocked on residence hall door"))
        fold_staging(self.admin, tenant_id=T1)

    def test_3247_sidekick_r1_wire_time_midlease_demotion_and_shield_release(self):
        """#3247 Side-Kick R1 ([P1-1], [P1-2], [P1-3]) on live PG18 (`spine_app` + FORCE RLS):
        1. [P1-2]+[P1-3]: An operator who claims an under-cap notice (`pinned_dc_id=None`)
           and is deactivated mid-lease is refused with `PermissionError` in
           `proceed_to_wire()` and the outbox row is durably released back to `'pending'`.
        2. [P1-2]+[P1-3]: An operator who claims an under-cap notice (`pinned_dc_id=None`)
           and is promoted to Ruling-140 `shield_officer` mid-lease is refused with
           `ShieldSeatRefused` in `proceed_to_wire()` (and direct `proceed_to_wire_in_tx()`)
           and the outbox row is durably released back to `'pending'`.
        3. [P1-1]: `_is_notice_sendable_for_thaw()` refuses sealed CRLF and depth-120
           artifacts pointing to a live PG18 snapshot, matching `send.verified_signed_words()`."""
        from packages.spine.notify.compose import artifact_hash
        from packages.spine.notify import send as send_mod

        # 1. Mid-lease operator deactivation on T1 (under-cap, pinned_dc_id=None)
        op_deact = "op-53y-midlease-deact"
        _c1, n1, o1, _h1, a1 = self._seed_approved_notice(
            tenant_id=T1, sfx="r1-deact", people=2,
        )
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash, active) VALUES (%s, %s, 'Midlease Deact 53Y', "
                "crypt('meridian-sandbox', gen_salt('bf')), true) "
                "ON CONFLICT (tenant_id, handle) DO UPDATE SET active = true",
                (T1, op_deact),
            )
        app_t1 = self._app_conn(T1, autocommit=True)
        dispatch_mod.claim_for_send(
            app_t1, tenant_id=T1, outbox_id=o1, claimant=op_deact, lease_seconds=60,
        )
        with app_t1.cursor() as cur:
            cur.execute("SELECT state FROM spine.outbox WHERE outbox_id = %s", (o1,))
            self.assertEqual(cur.fetchone()[0], "claimed")

        # Deactivate operator mid-lease
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.operators SET active = false "
                "WHERE tenant_id = %s AND handle = %s",
                (T1, op_deact),
            )
        with self.assertRaises(PermissionError):
            dispatch_mod.proceed_to_wire(
                app_t1, tenant_id=T1, outbox_id=o1, claimant=op_deact,
            )
        with app_t1.cursor() as cur:
            cur.execute("SELECT state, claimant FROM spine.outbox WHERE outbox_id = %s", (o1,))
            self.assertEqual(cur.fetchone(), ("pending", None))

        # 2. Mid-lease promotion to Ruling-140 shield_officer on synthetic T2 (under-cap, pinned_dc_id=None)
        op_shield_promo = "op-53y-t2-shield-promo"
        _c2, n2, o2, _h2, a2 = self._seed_approved_notice(
            tenant_id=T2, sfx="r1-shield", people=2,
        )
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash, active) VALUES (%s, %s, 'Shield Promo 53Y', "
                "crypt('meridian-sandbox', gen_salt('bf')), true) "
                "ON CONFLICT (tenant_id, handle) DO UPDATE SET active = true",
                (T2, op_shield_promo),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        app_t2 = self._app_conn(T2, autocommit=True)
        dispatch_mod.claim_for_send(
            app_t2, tenant_id=T2, outbox_id=o2, claimant=op_shield_promo, lease_seconds=60,
        )
        # Promote to Ruling-140 shield_officer mid-lease
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                "VALUES (%s, %s, 'shield_officer', NULL, 'test:batch53y') "
                "ON CONFLICT DO NOTHING",
                (T2, op_shield_promo),
            )
            self.assertTrue(roles_mod.is_shield_seat(cur, T2, op_shield_promo))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        # Direct proceed_to_wire_in_tx refuses ShieldSeatRefused before UPDATE spine.outbox
        with app_t2.transaction(), app_t2.cursor() as cur:
            with self.assertRaises(roles_mod.ShieldSeatRefused):
                dispatch_mod.proceed_to_wire_in_tx(
                    cur, tenant_id=T2, outbox_id=o2, claimant=op_shield_promo,
                    notice_id=n2, pinned_approval_id=a2, pinned_dc_id=None,
                )
        # Full proceed_to_wire refuses ShieldSeatRefused AND durably releases claim -> 'pending'
        with self.assertRaises(roles_mod.ShieldSeatRefused):
            dispatch_mod.proceed_to_wire(
                app_t2, tenant_id=T2, outbox_id=o2, claimant=op_shield_promo,
            )
        with app_t2.cursor() as cur:
            cur.execute("SELECT state, claimant FROM spine.outbox WHERE outbox_id = %s", (o2,))
            self.assertEqual(cur.fetchone(), ("pending", None))

        # 3. [P1-1]: _is_notice_sendable_for_thaw parity with verified_signed_words on live snapshot
        with app_t1.cursor() as cur:
            cur.execute(
                "SELECT a.artifact, n.template_release, n.template_id, "
                "n.template_slots, n.instruction "
                "FROM spine.notices n JOIN spine.approvals a "
                "  ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
                "WHERE n.tenant_id = %s AND n.notice_id = %s",
                (T1, n1),
            )
            base_art, *base_own = cur.fetchone()
            crlf_art = dict(base_art, rendered_body="Cedar Hall\r\nBcc: spoof")
            crlf_hash = artifact_hash(crlf_art)
            with self.assertRaises(send_mod.MalformedSeal):
                send_mod.verified_signed_words(n1, crlf_art, crlf_hash, base_own)
            self.assertFalse(
                dispatch_mod._is_notice_sendable_for_thaw(
                    cur, tenant_id=T1, artifact=crlf_art,
                    rendering_hash=crlf_hash, own_content=tuple(base_own),
                    notice_id=n1,
                )
            )
            deep: dict = {"leaf": "ok"}
            for _ in range(120):
                deep = {"n": deep}
            deep_art = dict(base_art, template_slots=deep)
            deep_own = (base_own[0], base_own[1], deep, base_own[3])
            deep_hash = artifact_hash(deep_art)
            with self.assertRaises(send_mod.MalformedSeal):
                send_mod.verified_signed_words(n1, deep_art, deep_hash, deep_own)
            self.assertFalse(
                dispatch_mod._is_notice_sendable_for_thaw(
                    cur, tenant_id=T1, artifact=deep_art,
                    rendering_hash=deep_hash, own_content=deep_own,
                    notice_id=n1,
                )
            )


if __name__ == "__main__":
    unittest.main()
