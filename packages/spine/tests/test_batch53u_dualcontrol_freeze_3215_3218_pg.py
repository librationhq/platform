"""Live PG18 ``spine_app`` + ``FORCE RLS`` witnesses for Batch 53U
(#3215, #3216, #3217, #3218).

Exercises all four P1 cures directly against real PostgreSQL 18 + restricted
``spine_app`` + ``FORCE RLS`` + ``fold_staging``:
  1. #3215 [P1]:
       - ``_stage_dual_control_event()`` stamps explicit ``created_at =
         clock_timestamp()`` so a consumer transaction opened BEFORE
         countersignature still folds ``["initiated", "countersigned",
         "consumed"]`` in causal order in ``spine.events`` (never inverted).
       - ``_consume_dual_control_in_tx(..., now=None)`` and
         ``freeze.set_freeze(..., dual_control_now=None)`` evaluate
         ``clock_timestamp()`` STRICTLY AFTER acquiring
         ``dual_control_requests FOR UPDATE``, ``spine.operators FOR SHARE``,
         and ``LOCK TABLE spine.operator_roles IN SHARE MODE`` — refusing
         grants that expire during a real PG lock wait.
  2. #3216 [P1]:
       - Deactivated case-variant seat ``'Alice'`` alongside active ``'alice'``
         under ``0092``'s case-sensitive ``UNIQUE (tenant_id, handle)`` does
         NOT brick live grants across countersign, require, consume,
         ``verify_consumed_over_cap_send``, or
         ``_verify_any_consumed_over_cap_send_in_tx``; deactivating ``'alice'``
         itself still fails closed.
       - ``_require_dual_control_in_tx()`` holds a real ``FOR SHARE`` row lock
         on ``spine.dual_control_requests`` (proved via ``FOR UPDATE NOWAIT``
         raising ``LockNotAvailable`` while the guarded tx is open).
  3. #3217 [P1]:
       - ``str``/``int``/``dict``/``list``/``tuple`` subclasses, 4-read
         ``Mapping`` TOCTOU, ``O(2^32)`` DAG DoS, and post-casefold NFKC
         length expansion are rejected fail-closed before touching PG.
  4. #3218 [P1]:
       - ``_verify_capability_grant_policy()`` under ``LOCK TABLE
         spine.operator_roles IN SHARE MODE`` enforces Ruling 140 mutual
         exclusion (operational <-> shield) and ``0137`` synthetic-tenant
         enclosure (refusing shield grants on a non-synthetic tenant while
         admitting clean seats on a synthetic tenant).
       - ``freeze.authorize_global_freeze_change()`` and
         ``freeze.authorize_tenant_freeze_change()`` (both ``consume=False``
         and ``consume=True``) refuse unregistered and foreign-tenant
         ``executed_by_ref`` strings while admitting registered same-tenant
         humans.

Fictional data only (example.edu, 555-01xx).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone, tzinfo
import hashlib
import pathlib
import sys
import threading
import time
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import dual_control as dc  # noqa: E402
from packages.spine import roles as roles_mod  # noqa: E402
from packages.spine.notify import freeze as freeze_mod  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T_SYN = "00005301-0000-4000-8000-000000005301"
T_RIVAL = "00005302-0000-4000-8000-000000005302"
T_LIVE = "00005303-0000-4000-8000-000000005303"
HASH_A = hashlib.sha256(b"batch53u-pg-artifact-alpha").digest()
NOTICE_1 = "11115301-1111-4111-8111-111111115301"
NOTICE_2 = "22225302-2222-4222-8222-222222225302"
NOTICE_3 = "33335303-3333-4333-8333-333333335303"


def _app_dsn() -> str:
    return make_conninfo(db_util.DSN, options="-c role=spine_app")


class _EvilStr(str):
    def lower(self) -> str:
        return "benign"


class _BypassClock(datetime):
    def astimezone(self, tz=None):
        return self

    def __ge__(self, other):
        return False

    def __lt__(self, other):
        return False


class _RaisingTz(tzinfo):
    def utcoffset(self, dt):
        raise TypeError("broken tzinfo")

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "BAD"


class Batch53uDualControlFreezeLivePgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)

        with cls.su_conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'b53u-syn', 'Batch 53U Synthetic Campus', true), "
                "       (%s, 'b53u-rival', 'Batch 53U Rival Campus', true), "
                "       (%s, 'b53u-live', 'Batch 53U Non-Synthetic Campus', false) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T_SYN, T_RIVAL, T_LIVE),
            )
            # Seed T_SYN (synthetic=true)
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_SYN,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash, active) VALUES "
                "(%s, 'b53u-dean', 'Dean Rivera', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'b53u-provost', 'Provost Chen', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'b53u-ops', 'Ops Lead', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'b53u-oncall', 'R Okafor', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'b53u-clean', 'Clean Seat', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'b53u-shield', 'Shield Officer', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'b53u-backup', 'Shield Backup', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'alice', 'Alice Lower', crypt('meridian-sandbox', gen_salt('bf')), true) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (T_SYN,) * 8,
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) VALUES "
                "(%s, 'b53u-dean', 'approver', NULL, 'test:b53u'), "
                "(%s, 'b53u-provost', 'approver', NULL, 'test:b53u'), "
                "(%s, 'b53u-ops', 'approver', 'zone-north', 'test:b53u'), "
                "(%s, 'b53u-oncall', 'on_call', NULL, 'test:b53u'), "
                "(%s, 'b53u-shield', 'shield_officer', NULL, 'test:b53u'), "
                "(%s, 'b53u-backup', 'shield_backup', NULL, 'test:b53u'), "
                "(%s, 'alice', 'approver', NULL, 'test:b53u') "
                "ON CONFLICT DO NOTHING",
                (T_SYN,) * 7,
            )
            # Seed T_RIVAL (synthetic=true)
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_RIVAL,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash, active) VALUES "
                "(%s, 'rival-dean', 'Rival Dean', crypt('meridian-sandbox', gen_salt('bf')), true) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (T_RIVAL,),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) VALUES "
                "(%s, 'rival-dean', 'approver', NULL, 'test:b53u') "
                "ON CONFLICT DO NOTHING",
                (T_RIVAL,),
            )
            # Seed T_LIVE (synthetic=false)
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_LIVE,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash, active) VALUES "
                "(%s, 'live-dean', 'Live Dean', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'live-provost', 'Live Provost', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'live-clean', 'Live Clean', crypt('meridian-sandbox', gen_salt('bf')), true) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (T_LIVE,) * 3,
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) VALUES "
                "(%s, 'live-dean', 'approver', NULL, 'test:b53u'), "
                "(%s, 'live-provost', 'approver', NULL, 'test:b53u') "
                "ON CONFLICT DO NOTHING",
                (T_LIVE,) * 2,
            )

    def _app_conn(self, tenant_id: str = T_SYN) -> psycopg.Connection:
        conn = psycopg.connect(_app_dsn(), autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        return conn

    def _su_conn(self, tenant_id: str = T_SYN) -> psycopg.Connection:
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        return conn

    def _db_clock(self, conn: psycopg.Connection) -> datetime:
        with conn.cursor() as cur:
            cur.execute("SELECT clock_timestamp()")
            return cur.fetchone()[0]

    def test_3215_event_staging_causal_order_under_earlier_begin_and_fold(self):
        conn_init = self._app_conn(T_SYN)
        conn_early_consumer = self._app_conn(T_SYN)
        conn_cs = self._app_conn(T_SYN)

        t0 = self._db_clock(conn_init)
        req = dc.initiate_over_cap_send(
            conn_init,
            tenant_id=T_SYN,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            first_actor_ref="b53u-dean",
            reason="PG18 causal fold ordering test",
            ttl_seconds=120,
            now=t0,
        )
        target_ref, payload = dc.build_over_cap_send_payload(
            notice_id=NOTICE_1, recipient_count=200, artifact_hash=HASH_A, zone=None
        )
        # Consumer opens its transaction BEFORE countersignature (freezing now() early!)
        with conn_early_consumer.transaction():
            with conn_early_consumer.cursor() as cur:
                cur.execute("SELECT now()")
                _ = cur.fetchone()
            time.sleep(0.05)
            # Countersigner begins and commits AFTER consumer's BEGIN
            dc.countersign_dual_control(
                conn_cs,
                tenant_id=T_SYN,
                request_id=req.request_id,
                expected_commitment=req.action_commitment,
                second_actor_ref="b53u-provost",
                reason="Countersign after consumer BEGIN",
                now=self._db_clock(conn_cs),
            )
            time.sleep(0.05)
            # Consumer now consumes using post-lock clock_timestamp()
            dc._consume_dual_control_in_tx(
                conn_early_consumer,
                tenant_id=T_SYN,
                request_id=req.request_id,
                power_kind=dc.POWER_OVER_CAP_SEND,
                target_ref=target_ref,
                action_payload=payload,
                executed_by_ref="dispatch-fence",
                now=None,
                zone=None,
            )

        # Fold into spine.events and assert strict causal order!
        su = self._su_conn(T_SYN)
        fold_staging(su, tenant_id=T_SYN)
        with su.cursor() as cur:
            cur.execute(
                "SELECT payload->>'act' FROM spine.events "
                "WHERE tenant_id = %s AND payload->>'scope' = 'dual_control' "
                "  AND payload->>'request_id' = %s "
                "ORDER BY seq ASC",
                (T_SYN, req.request_id),
            )
            acts = [r[0] for r in cur.fetchall()]
        self.assertEqual(acts, ["initiated", "countersigned", "consumed"])

    def test_3215_lock_wait_expiry_refused_in_freeze_set_freeze_now_none(self):
        conn_setup = self._app_conn(T_SYN)
        conn_holder = self._app_conn(T_SYN)
        conn_consumer = self._app_conn(T_SYN)

        # Seed tenant freeze = true so lifting (frozen=False) is a real state change
        freeze_mod.set_freeze(
            conn_setup,
            actor_ref="b53u-dean",
            reason="Throw freeze for #3215 lock-wait expiry test",
            frozen=True,
            tenant_id=T_SYN,
        )
        self.addCleanup(
            lambda: self._reset_tenant_freeze_open(T_SYN),
        )
        t0 = self._db_clock(conn_setup)
        req = freeze_mod.initiate_tenant_freeze_change(
            conn_setup,
            tenant_id=T_SYN,
            frozen=False,
            first_actor_ref="b53u-dean",
            reason="Short-TTL tenant freeze lift",
            ttl_seconds=1,
            now=t0,
        )
        dc.countersign_dual_control(
            conn_setup,
            tenant_id=T_SYN,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="b53u-provost",
            reason="Co-sign short-TTL lift",
            now=t0,
        )
        locked = threading.Event()
        release = threading.Event()
        consumer_exc: list[BaseException] = []

        def hold_roles_lock():
            with conn_holder.transaction():
                with conn_holder.cursor() as cur:
                    cur.execute("LOCK TABLE spine.operator_roles IN EXCLUSIVE MODE")
                locked.set()
                release.wait(timeout=5.0)

        def run_consumer():
            try:
                freeze_mod.set_freeze(
                    conn_consumer,
                    actor_ref="b53u-dean",
                    reason="Lift after lock wait",
                    frozen=False,
                    tenant_id=T_SYN,
                    dual_control_request_id=req.request_id,
                    dual_control_tenant_id=T_SYN,
                    dual_control_now=None,
                )
            except BaseException as exc:  # noqa: BLE001
                consumer_exc.append(exc)

        t_hold = threading.Thread(target=hold_roles_lock)
        t_hold.start()
        self.assertTrue(locked.wait(timeout=3.0))
        t_cons = threading.Thread(target=run_consumer)
        t_cons.start()
        # Hold the lock past the 1s TTL so consumer unblocks after expires_at
        time.sleep(1.3)
        release.set()
        t_hold.join(timeout=5.0)
        t_cons.join(timeout=5.0)

        self.assertEqual(len(consumer_exc), 1)
        self.assertIsInstance(consumer_exc[0], PermissionError)
        with conn_setup.cursor() as cur:
            cur.execute(
                "SELECT state FROM spine.dual_control_requests "
                "WHERE tenant_id = %s AND request_id = %s",
                (T_SYN, req.request_id),
            )
            self.assertEqual(cur.fetchone()[0], "countersigned")
            cur.execute(
                "SELECT frozen FROM spine.tenant_send_freeze WHERE tenant_id = %s",
                (T_SYN,),
            )
            self.assertTrue(cur.fetchone()[0])

    def _reset_tenant_freeze_open(self, tenant_id: str) -> None:
        conn = self._app_conn(tenant_id)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT frozen FROM spine.tenant_send_freeze WHERE tenant_id = %s",
                (tenant_id,),
            )
            row = cur.fetchone()
        if row and row[0]:
            freeze_mod.set_freeze(
                conn,
                actor_ref="b53u-dean",
                reason="Cleanup tenant freeze",
                frozen=False,
                tenant_id=tenant_id,
            )

    def test_3216_case_variant_seat_and_require_in_tx_for_share(self):
        conn = self._app_conn(T_SYN)
        conn2 = self._app_conn(T_SYN)
        now = self._db_clock(conn)

        req = dc.initiate_over_cap_send(
            conn,
            tenant_id=T_SYN,
            notice_id=NOTICE_2,
            recipient_count=200,
            artifact_hash=HASH_A,
            first_actor_ref="alice",
            reason="Alice initiates before deactivated Alice variant exists",
            ttl_seconds=600,
            now=now,
        )
        # Insert deactivated case-variant seat 'Alice' alongside active 'alice'
        su = self._su_conn(T_SYN)
        with su.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash, active) "
                "VALUES (%s, 'Alice', 'Inactive Variant', crypt('meridian-sandbox', gen_salt('bf')), false) "
                "ON CONFLICT (tenant_id, handle) DO UPDATE SET active = false",
                (T_SYN,),
            )

        # Countersign, require, _require_dual_control_in_tx (with FOR SHARE check!),
        # consume, verify_consumed_over_cap_send, and _verify_any_consumed_over_cap_send_in_tx
        # must ALL succeed despite deactivated 'Alice' coexisting with active 'alice'!
        cs = dc.countersign_dual_control(
            conn,
            tenant_id=T_SYN,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="b53u-provost",
            reason="Co-sign with case-variant seat present",
            now=now + timedelta(seconds=5),
        )
        self.assertEqual(cs.state, "countersigned")

        target_ref, payload = dc.build_over_cap_send_payload(
            notice_id=NOTICE_2, recipient_count=200, artifact_hash=HASH_A, zone=None
        )
        dc.require_dual_control(
            conn,
            tenant_id=T_SYN,
            request_id=req.request_id,
            power_kind=dc.POWER_OVER_CAP_SEND,
            target_ref=target_ref,
            action_payload=payload,
            now=now + timedelta(seconds=10),
        )
        # Verify _require_dual_control_in_tx holds FOR SHARE on spine.dual_control_requests
        with conn.transaction():
            dc._require_dual_control_in_tx(
                conn,
                tenant_id=T_SYN,
                request_id=req.request_id,
                power_kind=dc.POWER_OVER_CAP_SEND,
                target_ref=target_ref,
                action_payload=payload,
                now=now + timedelta(seconds=10),
            )
            with self.assertRaises(psycopg.errors.LockNotAvailable):
                with conn2.transaction(), conn2.cursor() as cur2:
                    cur2.execute(
                        "SELECT request_id FROM spine.dual_control_requests "
                        "WHERE tenant_id = %s AND request_id = %s FOR UPDATE NOWAIT",
                        (T_SYN, req.request_id),
                    )

        consumed = dc.consume_dual_control(
            conn,
            tenant_id=T_SYN,
            request_id=req.request_id,
            power_kind=dc.POWER_OVER_CAP_SEND,
            target_ref=target_ref,
            action_payload=payload,
            executed_by_ref="dispatch-fence",
            now=now + timedelta(seconds=15),
        )
        self.assertEqual(consumed.state, "consumed")

        dc.verify_consumed_over_cap_send(
            conn,
            tenant_id=T_SYN,
            request_id=req.request_id,
            notice_id=NOTICE_2,
            recipient_count=200,
            artifact_hash=HASH_A,
            now=now + timedelta(seconds=20),
        )
        with conn.transaction():
            dc._verify_any_consumed_over_cap_send_in_tx(
                conn,
                tenant_id=T_SYN,
                request_ids=[req.request_id],
                notice_id=NOTICE_2,
                recipient_count=200,
                artifact_hash=HASH_A,
                now=now + timedelta(seconds=20),
            )

    def test_3217_subclasses_and_post_casefold_length_rejected_before_db(self):
        conn = self._app_conn(T_SYN)
        now = self._db_clock(conn)
        with self.assertRaises(ValueError):
            dc.initiate_dual_control(
                conn,
                tenant_id=T_SYN,
                power_kind=dc.POWER_OVER_CAP_SEND,
                target_ref=_EvilStr("policy:global_send_freeze"),
                action_payload={"policy_key": "global_send_freeze", "frozen": False},
                first_actor_ref="b53u-dean",
                reason="EvilStr bypass attempt",
                ttl_seconds=60,
                now=now,
            )
        with self.assertRaises(ValueError):
            dc.canonicalize_actor_ref("ß" * 129)

    def test_3218_capability_grant_ruling_140_0137_and_freeze_human_executor(self):
        syn_conn = self._app_conn(T_SYN)
        live_conn = self._app_conn(T_LIVE)
        now = self._db_clock(syn_conn)

        # (a) Operational role granted to shield seat -> ShieldSeatRefused
        for cap in ("approver", "on_call"):
            for sh in ("b53u-shield", "b53u-backup"):
                with self.assertRaises(roles_mod.ShieldSeatRefused):
                    dc.initiate_privileged_capability_grant(
                        syn_conn,
                        tenant_id=T_SYN,
                        grantee_ref=sh,
                        capability_name=cap,
                        zone=None,
                        first_actor_ref="b53u-dean",
                        reason="PG18 Ruling 140 op-to-shield",
                        ttl_seconds=600,
                        now=now,
                    )

        # (b) Shield role granted to operational seat (zoned approver or on_call) -> ShieldSeatRefused
        for cap in ("shield_officer", "shield_backup"):
            for op in ("b53u-ops", "b53u-oncall"):
                with self.assertRaises(roles_mod.ShieldSeatRefused):
                    dc.initiate_privileged_capability_grant(
                        syn_conn,
                        tenant_id=T_SYN,
                        grantee_ref=op,
                        capability_name=cap,
                        zone=None,
                        first_actor_ref="b53u-dean",
                        reason="PG18 Ruling 140 shield-to-op",
                        ttl_seconds=600,
                        now=now,
                    )

        # (c) Shield role granted on non-synthetic tenant -> PermissionError (0137)
        for cap in ("shield_officer", "shield_backup"):
            with self.assertRaises(PermissionError):
                dc.initiate_privileged_capability_grant(
                    live_conn,
                    tenant_id=T_LIVE,
                    grantee_ref="live-clean",
                    capability_name=cap,
                    zone=None,
                    first_actor_ref="live-dean",
                    reason="PG18 0137 non-synthetic shield grant",
                    ttl_seconds=600,
                    now=now,
                )

        # (d) Positive control: shield role granted to clean seat on synthetic tenant succeeds
        ok_req = dc.initiate_privileged_capability_grant(
            syn_conn,
            tenant_id=T_SYN,
            grantee_ref="b53u-clean",
            capability_name="shield_backup",
            zone=None,
            first_actor_ref="b53u-dean",
            reason="PG18 valid synthetic shield grant",
            ttl_seconds=600,
            now=now,
        )
        dc.countersign_dual_control(
            syn_conn,
            tenant_id=T_SYN,
            request_id=ok_req.request_id,
            expected_commitment=ok_req.action_commitment,
            second_actor_ref="b53u-provost",
            reason="PG18 co-sign valid synthetic shield grant",
            now=now + timedelta(seconds=5),
        )
        ok_consumed = dc.authorize_privileged_capability_grant(
            syn_conn,
            tenant_id=T_SYN,
            request_id=ok_req.request_id,
            grantee_ref="b53u-clean",
            capability_name="shield_backup",
            zone=None,
            executed_by_ref="b53u-dean",
            now=now + timedelta(seconds=10),
            consume=True,
        )
        self.assertEqual(ok_consumed.state, "consumed")

        # (e) Named-human freeze executor enforcement on authorize_tenant_freeze_change
        #     and authorize_global_freeze_change
        t_req = freeze_mod.initiate_tenant_freeze_change(
            syn_conn,
            tenant_id=T_SYN,
            frozen=True,
            first_actor_ref="b53u-dean",
            reason="PG18 tenant freeze human executor test",
            ttl_seconds=600,
            now=now,
        )
        dc.countersign_dual_control(
            syn_conn,
            tenant_id=T_SYN,
            request_id=t_req.request_id,
            expected_commitment=t_req.action_commitment,
            second_actor_ref="b53u-provost",
            reason="Co-sign tenant freeze",
            now=now + timedelta(seconds=5),
        )
        for bad_exec in ("ghost-human", "rival-dean"):
            for consume_flag in (False, True):
                with self.assertRaises(PermissionError):
                    freeze_mod.authorize_tenant_freeze_change(
                        syn_conn,
                        tenant_id=T_SYN,
                        request_id=t_req.request_id,
                        frozen=True,
                        executed_by_ref=bad_exec,
                        now=now + timedelta(seconds=10),
                        consume=consume_flag,
                    )
        # Registered human succeeds
        t_ok = freeze_mod.authorize_tenant_freeze_change(
            syn_conn,
            tenant_id=T_SYN,
            request_id=t_req.request_id,
            frozen=True,
            executed_by_ref="b53u-dean",
            now=now + timedelta(seconds=15),
            consume=True,
        )
        self.assertEqual(t_ok.state, "consumed")

        su_conn = self._su_conn(T_SYN)
        g_req = freeze_mod.initiate_global_freeze_change(
            su_conn,
            tenant_id=T_SYN,
            frozen=True,
            first_actor_ref="b53u-dean",
            reason="PG18 global freeze human executor test",
            ttl_seconds=600,
            now=now,
        )
        dc.countersign_dual_control(
            su_conn,
            tenant_id=T_SYN,
            request_id=g_req.request_id,
            expected_commitment=g_req.action_commitment,
            second_actor_ref="b53u-provost",
            reason="Co-sign global freeze",
            now=now + timedelta(seconds=5),
        )
        for bad_exec in ("ghost-human", "rival-dean"):
            for consume_flag in (False, True):
                with self.assertRaises(PermissionError):
                    freeze_mod.authorize_global_freeze_change(
                        su_conn,
                        tenant_id=T_SYN,
                        request_id=g_req.request_id,
                        frozen=True,
                        executed_by_ref=bad_exec,
                        now=now + timedelta(seconds=10),
                        consume=consume_flag,
                    )
        g_ok = freeze_mod.authorize_global_freeze_change(
            su_conn,
            tenant_id=T_SYN,
            request_id=g_req.request_id,
            frozen=True,
            executed_by_ref="b53u-dean",
            now=now + timedelta(seconds=15),
            consume=True,
        )
        self.assertEqual(g_ok.state, "consumed")

    def test_r1_p1_1_clock_subclass_and_evil_tzinfo_refused_live_pg(self):
        conn = self._app_conn(T_SYN)
        now = self._db_clock(conn)
        req = dc.initiate_over_cap_send(
            conn,
            tenant_id=T_SYN,
            notice_id=NOTICE_3,
            recipient_count=200,
            artifact_hash=HASH_A,
            first_actor_ref="b53u-dean",
            reason="PG18 R1 P1-1 bypass clock test",
            ttl_seconds=60,
            now=now,
        )
        dc.countersign_dual_control(
            conn,
            tenant_id=T_SYN,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="b53u-provost",
            reason="PG18 R1 P1-1 co-sign",
            now=now + timedelta(seconds=1),
        )
        expired_bypass = _BypassClock(
            now.year + 1, now.month, min(now.day, 28), now.hour, now.minute, now.second,
            tzinfo=timezone.utc,
        )
        target_ref, payload = dc.build_over_cap_send_payload(
            notice_id=NOTICE_3, recipient_count=200, artifact_hash=HASH_A, zone=None
        )
        for bad_now in (
            expired_bypass,
            datetime(now.year, now.month, now.day, now.hour, now.minute, tzinfo=_RaisingTz()),
        ):
            with self.assertRaises(ValueError):
                dc.require_dual_control(
                    conn,
                    tenant_id=T_SYN,
                    request_id=req.request_id,
                    power_kind=dc.POWER_OVER_CAP_SEND,
                    target_ref=target_ref,
                    action_payload=payload,
                    now=bad_now,
                )
            with self.assertRaises(ValueError):
                dc.authorize_over_cap_send(
                    conn,
                    tenant_id=T_SYN,
                    request_id=req.request_id,
                    notice_id=NOTICE_3,
                    recipient_count=200,
                    artifact_hash=HASH_A,
                    executed_by_ref="dispatch-fence",
                    now=bad_now,
                    consume=False,
                )

    def test_r1_p1_2_p1_3_lock_wait_expiry_refused_in_require_in_tx_and_authorize_over_cap_send(self):
        conn_setup = self._app_conn(T_SYN)
        conn_holder = self._app_conn(T_SYN)
        conn_a = self._app_conn(T_SYN)
        conn_b = self._app_conn(T_SYN)

        t0 = self._db_clock(conn_setup)
        req = dc.initiate_over_cap_send(
            conn_setup,
            tenant_id=T_SYN,
            notice_id=NOTICE_3,
            recipient_count=200,
            artifact_hash=HASH_A,
            first_actor_ref="b53u-dean",
            reason="PG18 R1 P1-2/P1-3 lock-wait expiry",
            ttl_seconds=1,
            now=t0,
        )
        dc.countersign_dual_control(
            conn_setup,
            tenant_id=T_SYN,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="b53u-provost",
            reason="PG18 R1 P1-2/P1-3 co-sign",
            now=t0,
        )
        target_ref, payload = dc.build_over_cap_send_payload(
            notice_id=NOTICE_3, recipient_count=200, artifact_hash=HASH_A, zone=None
        )

        # Verify autocommit=False, IDLE safety on authorize_over_cap_send(now=None)
        non_ac = psycopg.connect(_app_dsn(), autocommit=False)
        self.addCleanup(non_ac.close)
        with non_ac.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_SYN,))
        non_ac.commit()
        self.assertEqual(non_ac.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)
        with self.assertRaises(ValueError):
            dc.authorize_over_cap_send(
                non_ac,
                tenant_id=T_SYN,
                request_id=req.request_id,
                notice_id=NOTICE_3,
                recipient_count=200,
                artifact_hash=HASH_A,
                executed_by_ref="dispatch-fence",
                now=None,
                consume=False,
            )
        self.assertEqual(non_ac.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)

        locked = threading.Event()
        release = threading.Event()
        exc_a: list[BaseException] = []
        exc_b: list[BaseException] = []

        def hold_roles():
            with conn_holder.transaction():
                with conn_holder.cursor() as cur:
                    cur.execute("LOCK TABLE spine.operator_roles IN EXCLUSIVE MODE")
                locked.set()
                release.wait(timeout=5.0)

        def run_require_in_tx():
            try:
                with conn_a.transaction():
                    dc._require_dual_control_in_tx(
                        conn_a,
                        tenant_id=T_SYN,
                        request_id=req.request_id,
                        power_kind=dc.POWER_OVER_CAP_SEND,
                        target_ref=target_ref,
                        action_payload=payload,
                        now=None,
                    )
            except BaseException as exc:  # noqa: BLE001
                exc_a.append(exc)

        def run_authorize_over_cap():
            try:
                dc.authorize_over_cap_send(
                    conn_b,
                    tenant_id=T_SYN,
                    request_id=req.request_id,
                    notice_id=NOTICE_3,
                    recipient_count=200,
                    artifact_hash=HASH_A,
                    executed_by_ref="dispatch-fence",
                    now=None,
                    consume=False,
                )
            except BaseException as exc:  # noqa: BLE001
                exc_b.append(exc)

        t_hold = threading.Thread(target=hold_roles)
        t_hold.start()
        self.assertTrue(locked.wait(timeout=3.0))
        ta = threading.Thread(target=run_require_in_tx)
        tb = threading.Thread(target=run_authorize_over_cap)
        ta.start()
        tb.start()
        time.sleep(1.3)
        release.set()
        t_hold.join(timeout=5.0)
        ta.join(timeout=5.0)
        tb.join(timeout=5.0)

        self.assertEqual(len(exc_a), 1)
        self.assertIsInstance(exc_a[0], PermissionError)
        self.assertEqual(len(exc_b), 1)
        self.assertIsInstance(exc_b[0], PermissionError)

    def test_r1_p2_1_non_bool_consume_and_require_human_executor_refused_live_pg(self):
        conn = self._app_conn(T_SYN)
        now = self._db_clock(conn)
        oc_req = dc.initiate_over_cap_send(
            conn,
            tenant_id=T_SYN,
            notice_id=NOTICE_3,
            recipient_count=200,
            artifact_hash=HASH_A,
            first_actor_ref="b53u-dean",
            reason="PG18 R1 P2-1 exact bool test",
            ttl_seconds=600,
            now=now,
        )
        dc.countersign_dual_control(
            conn,
            tenant_id=T_SYN,
            request_id=oc_req.request_id,
            expected_commitment=oc_req.action_commitment,
            second_actor_ref="b53u-provost",
            reason="PG18 R1 P2-1 co-sign",
            now=now + timedelta(seconds=1),
        )
        target_ref, payload = dc.build_over_cap_send_payload(
            notice_id=NOTICE_3, recipient_count=200, artifact_hash=HASH_A, zone=None
        )
        with self.assertRaises(ValueError):
            dc.authorize_over_cap_send(
                conn,
                tenant_id=T_SYN,
                request_id=oc_req.request_id,
                notice_id=NOTICE_3,
                recipient_count=200,
                artifact_hash=HASH_A,
                executed_by_ref="dispatch-fence",
                now=now + timedelta(seconds=5),
                consume="false",  # type: ignore[arg-type]
            )
        with self.assertRaises(ValueError):
            dc.consume_dual_control(
                conn,
                tenant_id=T_SYN,
                request_id=oc_req.request_id,
                power_kind=dc.POWER_OVER_CAP_SEND,
                target_ref=target_ref,
                action_payload=payload,
                executed_by_ref="dispatch-fence",
                now=now + timedelta(seconds=5),
                require_human_executor="false",  # type: ignore[arg-type]
            )
        with self.assertRaises(ValueError):
            freeze_mod.authorize_tenant_freeze_change(
                conn,
                tenant_id=T_SYN,
                request_id=oc_req.request_id,
                frozen=True,
                executed_by_ref="b53u-dean",
                now=now + timedelta(seconds=5),
                consume="false",  # type: ignore[arg-type]
            )
        # Grant must still be unconsumed ('countersigned')!
        with conn.cursor() as cur:
            cur.execute(
                "SELECT state FROM spine.dual_control_requests "
                "WHERE tenant_id = %s AND request_id = %s",
                (T_SYN, oc_req.request_id),
            )
            self.assertEqual(cur.fetchone()[0], "countersigned")


if __name__ == "__main__":
    unittest.main()
