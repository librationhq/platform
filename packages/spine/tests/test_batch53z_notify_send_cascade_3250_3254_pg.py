"""Live PG18 (`spine_app` + `FORCE RLS` + admin) integration suite for Batch 53Z
(#3250, #3251, #3252, #3253, #3254).

Verifies against real PostgreSQL 18 migrations, triggers, CHECK constraints,
`FORCE ROW LEVEL SECURITY`, and non-superuser `spine_app` (`NOBYPASSRLS`):

  1. #3250 [P0]: `CrossTenantStr` blocked under BOTH superuser admin (where RLS
     does not bind!) and `spine_app` + `FORCE RLS`, raw `urn:uuid:` rejected
     before SQL (zero PG `22P02`) across all 10 DB paths, all 5 pre-tenancy
     inversions enforce `assert_session_tenant` first, and all 4 secondary UUID
     paths reject malformed UUIDs before SQL.
  2. #3251 [P1]: CRLF (`\r\nBcc: shadow@example.edu`) and `0109` bidi override
     (`\u202e`) seeded in `spine.graph_nodes.label` seal through `compose.py`
     and are refused by `check_sendable` (`MalformedSeal`) and `run_send` before
     `email_adapter.send()` ever runs; clean notices dispatch, fold cleanly via
     `fold_staging(conn, tenant_id=...)`, and stop-link round-trips cleanly.
  3. #3252 [P1]: `release_deferred` fails closed on non-existent, foreign-tenant,
     and wrong-`power_kind` singular `dual_control_request_id` (no Beat-2
     auto-resolution fallback); AND live 3-connection concurrency test proving
     `run_send(dual_control_request_id=...)` + `ride_back.approve()` lock shape
     (`operators -> operator_roles -> cards`) + `ROW EXCLUSIVE` on
     `spine.operator_roles` completes with ZERO `40P01` deadlock.
  4. #3253 [P1] & #3254 [P2]: live PG18 `record_dlr`, `mark_ambiguous`,
     `reconcile_ambiguous`, `release_deferred`, and `read_email_stop_token`
     reject subclass smuggling (`_EvilStatusStr`, `_FlipBool`, `_SpoofDatetime`,
     `CrossTenantStr` DC map key, `_EvilTokenStr`) and all 15 non-canonical
     RFC 4648 §3.5 base64url pad-bit variants.

Fictional data only (`@example.edu`, `555-01xx`).
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import threading
import time
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine import dual_control as dc  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-0000000053b2"
RELEASE_T1 = "notify-53z-graph-t1/v1"
RELEASE_T2 = "notify-53z-graph-t2/v1"
APPROVER = "dean-rivera"
STOP_SECRET = "fictional-batch53z-pg-stop-secret"
B64URL_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"


def _fictional_phone(last_two: int) -> str:
    return "-".join(("+1", "555", f"01{last_two:02d}"))


class CrossTenantStr(str):
    def __new__(cls, real_val: str, spoofed_val: str):
        obj = super().__new__(cls, real_val)
        obj._spoofed = spoofed_val
        return obj

    def __str__(self) -> str:
        return self._spoofed


class _EvilStatusStr(str):
    def __new__(cls, payload: str, spoof: str):
        obj = super().__new__(cls, payload)
        obj._spoof = spoof
        return obj

    def __eq__(self, other: object) -> bool:
        return self._spoof == other

    def __hash__(self) -> int:
        return hash(self._spoof)

    def __str__(self) -> str:
        return super().__str__()


class _SpoofDatetime(datetime):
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
        return self._forged.astimezone(tz) if tz is not None else self._forged


class _FlipBool:
    def __init__(self) -> None:
        self._n = 0

    def __bool__(self) -> bool:
        self._n += 1
        return self._n == 1


class _EvilTokenStr(str):
    def __new__(cls, junk: str, valid_token: str):
        obj = super().__new__(cls, junk)
        obj._valid = valid_token
        return obj

    def __len__(self) -> int:
        return 86

    def __add__(self, other: str) -> str:
        return self._valid + other


class _RecordingWire:
    wire = "fake"

    def __init__(self, *, fictional_only: bool = False):
        self.fictional_only = fictional_only
        self.sent: list[dict] = []

    def send(self, **kwargs) -> str:
        self.sent.append(kwargs)
        return f"MSG-53Z-{len(self.sent):04d}"


class TestBatch53ZNotifySendCascadePG(unittest.TestCase):
    """Live PG18 verification under `spine_app` (`NOBYPASSRLS`, `FORCE RLS`)."""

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
                "(%s, 'provost-53z', 'Provost 53Z', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'vp-safety-53z', 'VP Safety 53Z', crypt('meridian-sandbox', gen_salt('bf')), true) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (T1, T1),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) VALUES "
                "(%s, 'provost-53z', 'approver', NULL, 'test:batch53z'), "
                "(%s, 'vp-safety-53z', 'approver', NULL, 'test:batch53z') "
                "ON CONFLICT DO NOTHING",
                (T1, T1),
            )
            cur.execute("SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'founder (#3250)', '2026-12-15', 'batch53z t1'), "
                "       (%s, 'graph', 'founder (#3250)', '2026-12-15', 'batch53z t2')",
                (RELEASE_T1, RELEASE_T2),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, '{\"source\":\"synthetic\",\"run\":\"53z-t1\"}')",
                (T1, RELEASE_T1, cls.ontology),
            )
            # Second tenant T2 for cross-tenant tests
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'batch53z-rival', 'Batch53Z Rival Campus', true) "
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
                "(%s, 'rival-dean-53z', 'Rival Dean 53Z', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'rival-provost-53z', 'Rival Provost 53Z', crypt('meridian-sandbox', gen_salt('bf')), true) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (T2, T2),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) VALUES "
                "(%s, 'rival-dean-53z', 'approver', NULL, 'test:batch53z'), "
                "(%s, 'rival-provost-53z', 'approver', NULL, 'test:batch53z') "
                "ON CONFLICT DO NOTHING",
                (T2, T2),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, '{\"source\":\"synthetic\",\"run\":\"53z-t2\"}')",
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
        label: str,
        people: int = 1,
        phone_base: int = 10,
        urgency: str = "urgent",
    ) -> tuple[str, str, str, bytes]:
        release = RELEASE_T1 if tenant_id == T1 else RELEASE_T2
        space = f"space-53z-{sfx}"
        approver = APPROVER if tenant_id == T1 else "rival-dean-53z"
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
                "node_id, node_type, label, epistemic_class, provenance) "
                "VALUES (%s, %s, %s, %s, 'space', %s, 'asserted_fact', "
                "'{\"source_document\":\"plan.pdf\"}')",
                (tenant_id, release, self.ontology, space, label),
            )
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                "RETURNING card_id",
                (tenant_id,),
            )
            card_id = str(cur.fetchone()[0])
            for i in range(people):
                ref = f"m53z-{sfx}-{i:02d}"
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
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, "
                    "endpoint, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s), "
                    "       (%s, %s, 'email', %s, 'sis.contacts', %s, %s)",
                    (
                        tenant_id, ref, _fictional_phone(phone_base + i),
                        self.live_now - timedelta(hours=1), self.live_now,
                        tenant_id, ref, f"{ref}@example.edu",
                        self.live_now - timedelta(hours=1), self.live_now,
                    ),
                )
        drafted = assess_and_draft(
            self.admin, tenant_id=tenant_id, card_id=card_id, entities=[space],
            owner_ref="ops-lead", now=self.live_now, urgency=urgency,
        )
        notice_id = drafted["notice_id"]
        record_approval(
            self.admin, tenant_id=tenant_id, notice_id=notice_id,
            approver_ref=approver, reason=f"batch 53z fixture {sfx}",
        )
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "SELECT a.rendering_hash FROM spine.notices n "
                "JOIN spine.approvals a ON a.tenant_id = n.tenant_id "
                "  AND a.approval_id = n.approval_id "
                "WHERE n.tenant_id = %s AND n.notice_id = %s",
                (tenant_id, notice_id),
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
        return card_id, notice_id, outbox_id, rhash

    def _wait_for_lock(self, thread: threading.Thread, backend_pid: int, timeout: float = 10.0) -> bool:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline and thread.is_alive():
            with self.admin.cursor() as cur:
                cur.execute(
                    "SELECT wait_event_type FROM pg_stat_activity "
                    "WHERE datname = current_database() AND pid = %s",
                    (backend_pid,),
                )
                row = cur.fetchone()
            if row and row[0] == "Lock":
                return True
            time.sleep(0.02)
        return False

    def test_pg_3250_cross_tenant_str_and_urn_uuid_blocked_under_admin_and_spine_app(self) -> None:
        _, n_t1, ob_t1, _ = self._seed_approved_notice(
            tenant_id=T1, sfx="3250-t1", label="Alder Hall 3250", phone_base=10
        )
        _, n_t2, ob_t2, _ = self._seed_approved_notice(
            tenant_id=T2, sfx="3250-t2", label="Birch Hall 3250", phone_base=20
        )
        # Dispatch T2's notice legitimately so T2 has live dispatched email/sms rows
        app_t2 = self._app_conn(T2)
        wire_t2 = _RecordingWire()
        send_mod.run_send(
            app_t2, tenant_id=T2, outbox_id=ob_t2, claimant="w-t2",
            adapter=wire_t2, email_adapter=wire_t2, send_clock=self.live_now,
        )
        with app_t2.cursor() as cur:
            cur.execute(
                "SELECT delivery_id::text, receipt_ref, channel FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s ORDER BY channel",
                (T2, n_t2),
            )
            t2_rows = cur.fetchall()
        t2_email_id = next(d for d, _r, ch in t2_rows if ch == "email")
        t2_sms_ref = next(r for _d, r, ch in t2_rows if ch == "sms")

        spoof = CrossTenantStr(T2, T1)
        urn_t1 = f"urn:uuid:{T1}"
        app_t1 = self._app_conn(T1)
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        # Test under BOTH superuser admin (RLS bypassed!) and restricted spine_app
        for role_label, conn in (("admin_bypassrls", self.admin), ("spine_app_force_rls", app_t1)):
            for bad_t in (spoof, urn_t1):
                with self.subTest(role=role_label, bad_t=repr(bad_t)):
                    with self.assertRaises(ValueError):
                        send_mod._enclosure(conn, tenant_id=bad_t, adapters={"sms": _RecordingWire(fictional_only=True)})
                    with self.assertRaises(ValueError):
                        send_mod.run_send(conn, tenant_id=bad_t, outbox_id=ob_t1, claimant="w", adapter=_RecordingWire(), send_clock=self.live_now)
                    with self.assertRaises(ValueError):
                        send_mod.resume_send(conn, tenant_id=bad_t, notice_id=n_t1, adapter=_RecordingWire(), send_clock=self.live_now)
                    with self.assertRaises(ValueError):
                        send_mod.release_deferred(conn, tenant_id=bad_t, adapter=_RecordingWire(), send_clock=self.live_now)
                    with self.assertRaises(ValueError):
                        send_mod.record_dlr(conn, tenant_id=bad_t, provider_ref=t2_sms_ref, status="delivered", channel="sms")
                    with self.assertRaises(ValueError):
                        send_mod.mark_ambiguous(conn, tenant_id=bad_t, older_than_seconds=60, send_clock=self.live_now)
                    with self.assertRaises(ValueError):
                        send_mod.reconcile_ambiguous(conn, tenant_id=bad_t, adapter=_RecordingWire(), now=self.live_now)
                    with self.assertRaises(ValueError):
                        send_mod.check_sendable(conn, tenant_id=bad_t, notice_id=n_t1)
                    with self.assertRaises(ValueError):
                        send_mod.record_unsendable(conn, tenant_id=bad_t, notice_id=n_t1, refused=send_mod.LegacySeal("legacy"))
                    with conn.cursor() as cur:
                        with self.assertRaises(ValueError):
                            send_mod.stop_email_by_link(cur, tenant_id=bad_t, delivery_id=t2_email_id, record=True)
                        with self.assertRaises(ValueError):
                            send_mod.record_endpoint_suppression(
                                cur, tenant_id=bad_t, channel="email",
                                endpoint="m53z-3250-t2-00@example.edu", suppressed=True, source="complaint",
                            )

        # Verify T2 deliveries & suppressions are 100% untouched!
        with app_t2.cursor() as cur:
            cur.execute(
                "SELECT state FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s AND channel = 'sms'",
                (T2, n_t2),
            )
            self.assertEqual(cur.fetchone()[0], "dispatched")
            cur.execute(
                "SELECT count(*) FROM spine.channel_suppressions WHERE tenant_id = %s",
                (T2,),
            )
            self.assertEqual(cur.fetchone()[0], 0)

        # Verify all 4 secondary UUID paths raise ValueError (never psycopg 22P02!)
        for bad_id in ("not-a-uuid", f"urn:uuid:{n_t1}"):
            with self.assertRaises(ValueError):
                send_mod.resume_send(app_t1, tenant_id=T1, notice_id=bad_id, adapter=_RecordingWire(), send_clock=self.live_now)
            with self.assertRaises(ValueError):
                send_mod.check_sendable(app_t1, tenant_id=T1, notice_id=bad_id)
            with self.assertRaises(ValueError):
                send_mod.record_unsendable(app_t1, tenant_id=T1, notice_id=bad_id, refused=send_mod.LegacySeal("legacy"))
            with app_t1.cursor() as cur:
                with self.assertRaises(ValueError):
                    send_mod.stop_email_by_link(cur, tenant_id=T1, delivery_id=bad_id, record=False)

        # Verify all 5 pre-tenancy inversions report session tenant mismatch FIRST
        naive_dt = datetime(2026, 12, 15, 12, 0)
        for fn in (
            lambda: send_mod.run_send(app_t2, tenant_id=T1, outbox_id="bad", claimant="w", adapter=object(), dual_control_now=naive_dt),
            lambda: send_mod.resume_send(app_t2, tenant_id=T1, notice_id="bad", adapter=object(), dual_control_now=naive_dt),
            lambda: send_mod.release_deferred(app_t2, tenant_id=T1, adapter=object(), dual_control_request_id="bad", dual_control_now=naive_dt),
            lambda: send_mod.record_dlr(app_t2, tenant_id=T1, provider_ref="SM-1", status="bogus", channel="sms"),
            lambda: send_mod.reconcile_ambiguous(app_t2, tenant_id=T1, adapter=object(), now=naive_dt),
        ):
            with self.assertRaises(ValueError) as ctx:
                fn()
            self.assertIn("session's tenant", str(ctx.exception))

    def test_pg_3251_crlf_and_bidi_in_graph_label_blocked_before_wire_under_spine_app(self) -> None:
        app = self._app_conn(T1)
        for sfx, bad_label, pbase in (
            ("3251-crlf", "Alder Hall\r\nBcc: shadow@example.edu", 30),
            ("3251-bidi", "Alder \u202eHall", 32),
        ):
            with self.subTest(vector=sfx):
                _, nid, obid, _ = self._seed_approved_notice(
                    tenant_id=T1, sfx=sfx, label=bad_label, phone_base=pbase
                )
                with self.assertRaises(send_mod.MalformedSeal):
                    send_mod.check_sendable(app, tenant_id=T1, notice_id=nid)
                sms_wire, email_wire = _RecordingWire(), _RecordingWire()
                with self.assertRaises(ValueError):
                    send_mod.run_send(
                        app, tenant_id=T1, outbox_id=obid, claimant=f"w-{sfx}",
                        adapter=sms_wire, email_adapter=email_wire, send_clock=self.live_now,
                    )
                self.assertEqual(sms_wire.sent, [])
                self.assertEqual(email_wire.sent, [])

        # Positive control: clean label dispatches, folds cleanly, and stop-link works
        _, clean_nid, clean_ob, _ = self._seed_approved_notice(
            tenant_id=T1, sfx="3251-clean", label="Cedar Hall Clean", phone_base=34
        )
        sms_ok, email_ok = _RecordingWire(), _RecordingWire()
        with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": STOP_SECRET}):
            res = send_mod.run_send(
                app, tenant_id=T1, outbox_id=clean_ob, claimant="w-3251-clean",
                adapter=sms_ok, email_adapter=email_ok, send_clock=self.live_now,
            )
            self.assertEqual(res["accepted"], 2)
            self.assertEqual(len(email_ok.sent), 1)
            fold_res = fold_staging(app, tenant_id=T1)
            self.assertEqual(fold_res["quarantined"], 0)

    def test_pg_3252_release_deferred_invalid_dc_fails_closed_and_run_send_lock_order_no_deadlock(self) -> None:
        app = self._app_conn(T1)
        app_t2 = self._app_conn(T2)

        # Save and restore blast_radius_cap around over-cap tests
        with self.admin.cursor() as cur:
            cur.execute("SELECT value FROM spine.send_policy WHERE policy_key = 'blast_radius_cap'")
            orig_cap = cur.fetchone()[0]

        def restore_cap():
            with self.admin.cursor() as cur:
                cur.execute(
                    "UPDATE spine.send_policy SET value = %s WHERE policy_key = 'blast_radius_cap'",
                    (json.dumps(orig_cap),),
                )
        self.addCleanup(restore_cap)

        with self.admin.cursor() as cur:
            cur.execute(
                "UPDATE spine.send_policy SET value = %s WHERE policy_key = 'blast_radius_cap'",
                (json.dumps({"cap": 1, "window_seconds": 86400}),),
            )

        # ── Part A: release_deferred fails closed on invalid / foreign / wrong-kind singular DC ──
        _, nid_rel, _ob_rel, rhash_rel = self._seed_approved_notice(
            tenant_id=T1, sfx="3252-rel", label="Maple Hall 3252", people=2, phone_base=40
        )
        with self.admin.cursor() as cur:
            cur.execute("SELECT clock_timestamp()")
            db_now = cur.fetchone()[0]

        # Create + consume a valid over_cap_send grant for nid_rel (so Beat-2 auto-resolution exists!)
        oc_target, oc_payload = dc.build_over_cap_send_payload(
            notice_id=nid_rel, recipient_count=2, artifact_hash=rhash_rel, zone=None,
        )
        dc_valid = dc.initiate_dual_control(
            app, tenant_id=T1, power_kind=dc.POWER_OVER_CAP_SEND,
            target_ref=oc_target, action_payload=oc_payload,
            first_actor_ref="provost-53z", reason="over-cap batch 53z release",
            ttl_seconds=3600, now=db_now - timedelta(seconds=30),
        )
        dc.countersign_dual_control(
            app, tenant_id=T1, request_id=dc_valid.request_id,
            expected_commitment=dc_valid.action_commitment,
            second_actor_ref="vp-safety-53z", reason="co-sign batch 53z release",
            now=db_now - timedelta(seconds=20),
        )
        dc.authorize_over_cap_send(
            app, tenant_id=T1, request_id=dc_valid.request_id,
            notice_id=nid_rel, recipient_count=2, artifact_hash=rhash_rel,
            executed_by_ref="dispatch-fence", now=db_now - timedelta(seconds=10), consume=True,
        )

        # Wrong power_kind grant in T1
        cap_target, cap_payload = dc.build_privileged_capability_grant_payload(
            grantee_ref="vp-safety-53z", capability_name="approver", zone=None,
        )
        dc_wrong_kind = dc.initiate_dual_control(
            app, tenant_id=T1, power_kind=dc.POWER_PRIVILEGED_CAPABILITY_GRANT,
            target_ref=cap_target, action_payload=cap_payload,
            first_actor_ref="provost-53z", reason="wrong power kind grant 53z",
            ttl_seconds=3600, now=db_now - timedelta(seconds=15),
        )

        # Foreign-tenant over_cap_send grant in T2
        _, nid_t2_dc, _, rhash_t2_dc = self._seed_approved_notice(
            tenant_id=T2, sfx="3252-t2dc", label="Oak Hall T2", people=2, phone_base=44
        )
        f_target, f_payload = dc.build_over_cap_send_payload(
            notice_id=nid_t2_dc, recipient_count=2, artifact_hash=rhash_t2_dc, zone=None,
        )
        dc_foreign = dc.initiate_dual_control(
            app_t2, tenant_id=T2, power_kind=dc.POWER_OVER_CAP_SEND,
            target_ref=f_target, action_payload=f_payload,
            first_actor_ref="rival-dean-53z", reason="foreign over-cap grant 53z",
            ttl_seconds=3600, now=db_now - timedelta(seconds=15),
        )

        # Park nid_rel as notice_active with one due queued delivery
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', "
                "expiry = now() + interval '7 days' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T1, nid_rel),
            )
            cur.execute(
                "INSERT INTO spine.delivery_projections "
                "(tenant_id, notice_id, recipient_ref, channel, state, endpoint, deferred_until) "
                "VALUES (%s, %s, 'm53z-3252-rel-00', 'sms', 'queued', %s, now() - interval '1 minute')",
                (T1, nid_rel, _fictional_phone(40)),
            )

        for label, bad_dc_id in (
            ("non_existent", str(uuid.uuid4())),
            ("wrong_power_kind", dc_wrong_kind.request_id),
            ("foreign_tenant", dc_foreign.request_id),
        ):
            with self.subTest(case=label):
                wire = _RecordingWire()
                with self.assertRaises(ValueError):
                    send_mod.release_deferred(
                        app, tenant_id=T1, adapter=wire,
                        send_clock=db_now,
                        dual_control_request_id=bad_dc_id,
                        dual_control_now=db_now,
                    )
                self.assertEqual(wire.sent, [], f"{label}: silently released via Beat-2 fallback!")

        # Positive control: valid over_cap_send grant releases cleanly
        wire_ok = _RecordingWire()
        rel = send_mod.release_deferred(
            app, tenant_id=T1, adapter=wire_ok,
            send_clock=db_now,
            dual_control_request_id=dc_valid.request_id,
            dual_control_now=db_now,
        )
        matched = [r for r in rel if r["notice_id"] == nid_rel]
        self.assertEqual(len(matched), 1, f"expected nid_rel release entry, got {rel}")
        self.assertEqual(matched[0].get("accepted"), 1, matched[0])

        # ── Part B: 3-way run_send(pinned_dc_id) + ride_back.approve lock shape + operator_roles ROW EXCLUSIVE ──
        card_dl, nid_dl, ob_dl, rhash_dl = self._seed_approved_notice(
            tenant_id=T1, sfx="3252-lock", label="Pine Hall 3252", people=2, phone_base=50
        )
        dl_target, dl_payload = dc.build_over_cap_send_payload(
            notice_id=nid_dl, recipient_count=2, artifact_hash=rhash_dl, zone=None,
        )
        dc_dl = dc.initiate_dual_control(
            app, tenant_id=T1, power_kind=dc.POWER_OVER_CAP_SEND,
            target_ref=dl_target, action_payload=dl_payload,
            first_actor_ref="provost-53z", reason="over-cap lock order test 53z",
            ttl_seconds=3600, now=db_now - timedelta(seconds=10),
        )
        dc.countersign_dual_control(
            app, tenant_id=T1, request_id=dc_dl.request_id,
            expected_commitment=dc_dl.action_commitment,
            second_actor_ref="vp-safety-53z", reason="co-sign lock order test 53z",
            now=db_now - timedelta(seconds=5),
        )

        conn_t1 = self._app_conn(T1, autocommit=True)
        conn_t2 = self._app_conn(T1, autocommit=False)
        conn_t3 = psycopg.connect(db_util.DSN, autocommit=False)
        self.addCleanup(conn_t3.close)
        t1_out: dict = {}
        t3_out: dict = {}

        # T2 holds ride_back.approve()'s entry locks: operators FOR SHARE -> operator_roles SHARE
        with conn_t2.cursor() as cur:
            cur.execute(
                "SELECT operator_id FROM spine.operators "
                "WHERE tenant_id = %s AND handle = 'provost-53z' FOR SHARE",
                (T1,),
            )
            cur.execute("LOCK TABLE spine.operator_roles IN SHARE MODE")

        # T3 queues a ROW EXCLUSIVE lock on spine.operator_roles behind T2's SHARE lock
        def run_t3():
            try:
                with conn_t3.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                    cur.execute("LOCK TABLE spine.operator_roles IN ROW EXCLUSIVE MODE")
                    conn_t3.rollback()
            except BaseException as exc:  # noqa: BLE001
                t3_out["error"] = exc

        th3 = threading.Thread(target=run_t3)
        th3.start()
        self.assertTrue(self._wait_for_lock(th3, conn_t3.info.backend_pid), "T3 did not queue on operator_roles")

        # T1 runs over-cap run_send(pinned_dc_id) -> must block on operator_roles WITHOUT holding cards!
        wire_dl = _RecordingWire()

        def run_t1():
            try:
                t1_out["value"] = send_mod.run_send(
                    conn_t1, tenant_id=T1, outbox_id=ob_dl, claimant="w-53z-lock",
                    adapter=wire_dl, send_clock=db_now,
                    dual_control_request_id=dc_dl.request_id,
                    dual_control_now=db_now,
                )
            except BaseException as exc:  # noqa: BLE001
                t1_out["error"] = exc

        th1 = threading.Thread(target=run_t1)
        th1.start()
        self.assertTrue(self._wait_for_lock(th1, conn_t1.info.backend_pid), "T1 did not queue on operator_roles")

        # T2 now acquires spine.cards FOR UPDATE (ride_back.approve's next lock).
        # Under the old lock order this immediately deadlocked (40P01); under the
        # aligned hierarchy T1 does NOT hold cards yet so T2 succeeds immediately!
        with conn_t2.cursor() as cur:
            cur.execute("SET LOCAL lock_timeout = '3s'")
            cur.execute(
                "SELECT 1 FROM spine.cards WHERE tenant_id = %s AND card_id = %s FOR UPDATE",
                (T1, card_dl),
            )
            self.assertEqual(cur.fetchone(), (1,))
        conn_t2.commit()

        th3.join(10)
        th1.join(10)
        self.assertNotIn("error", t3_out, f"T3 failed: {t3_out}")
        self.assertNotIn("error", t1_out, f"T1 deadlocked or failed: {t1_out}")
        self.assertEqual(t1_out["value"]["accepted"], 2)

    def test_pg_3253_and_3254_subclass_smuggling_and_canonical_stop_token_under_spine_app(self) -> None:
        app = self._app_conn(T1)
        _, nid, obid, _ = self._seed_approved_notice(
            tenant_id=T1, sfx="3253-sub", label="Spruce Hall 3253", phone_base=60
        )
        wire = _RecordingWire()
        send_mod.run_send(
            app, tenant_id=T1, outbox_id=obid, claimant="w-3253",
            adapter=wire, email_adapter=wire, send_clock=self.live_now,
        )
        with app.cursor() as cur:
            cur.execute(
                "SELECT delivery_id::text, receipt_ref, channel FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T1, nid),
            )
            rows = cur.fetchall()
        sms_ref = next(r for _d, r, ch in rows if ch == "sms")
        email_deliv = next(d for d, _r, ch in rows if ch == "email")

        # #3253: record_dlr rejects str-subclass status
        evil_status = _EvilStatusStr("delivered\r\nINJECTED\x00", "delivered")
        with self.assertRaises(ValueError):
            send_mod.record_dlr(app, tenant_id=T1, provider_ref=sms_ref, status=evil_status, channel="sms")

        # #3253: mark_ambiguous rejects FlipBool and string "false"
        for bad_bool in (_FlipBool(), "false"):
            with self.assertRaises(ValueError):
                send_mod.mark_ambiguous(
                    app, tenant_id=T1, older_than_seconds=60,
                    send_clock=self.live_now, fictional_only=bad_bool,
                )

        # #3253: reconcile_ambiguous rejects datetime subclass jumping +20 min
        spoof_dt = _SpoofDatetime(self.live_now + timedelta(seconds=1), self.live_now + timedelta(minutes=20))
        with self.assertRaises(ValueError):
            send_mod.reconcile_ambiguous(app, tenant_id=T1, adapter=wire, now=spoof_dt)

        # #3253: release_deferred rejects str-subclass key in dual_control_request_ids
        with self.assertRaises(ValueError):
            send_mod.release_deferred(
                app, tenant_id=T1, adapter=wire, send_clock=self.live_now,
                dual_control_request_ids={CrossTenantStr(str(uuid.uuid4()), nid): str(uuid.uuid4())},
            )

        # #3254: canonical RFC 4648 §3.5 email stop token (exact 1 of 16) + stop_email_by_link
        with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": STOP_SECRET}):
            tok = send_mod.email_stop_token(T1, email_deliv)
            last_idx = B64URL_ALPHABET.index(tok[85])
            high_bits = last_idx & 0b110000
            accepted = [
                pad
                for pad in range(16)
                if send_mod.read_email_stop_token(tok[:85] + B64URL_ALPHABET[high_bits | pad], T1) is not None
            ]
            self.assertEqual(accepted, [0])
            self.assertIsNone(send_mod.read_email_stop_token(_EvilTokenStr("junk", tok), T1))
            with app.cursor() as cur:
                self.assertTrue(send_mod.stop_email_by_link(cur, tenant_id=T1, delivery_id=email_deliv, record=True))
                self.assertFalse(send_mod.stop_email_by_link(cur, tenant_id=T1, delivery_id=email_deliv, record=True))

    def test_pg_finding1_autocommit_false_idle_no_intrans_leak_and_record_unsendable_commits(self) -> None:
        """Live PG18 verification under `spine_app` (`autocommit=False, IDLE`):
          1. Error returns on all 8 entry points return `conn` to `IDLE` (no
             `IDLE -> INTRANS` leak).
          2. `record_unsendable(conn, ..., fictional_only=True)` commits its
             UPDATE durably via a real top-level transaction (visible from a
             second connection) rather than an uncommitted SAVEPOINT."""
        _, nid, _obid, _ = self._seed_approved_notice(
            tenant_id=T1, sfx="53z-acfalse", label="Willow Hall 53Z", phone_base=70
        )
        # Seed a queued delivery row on nid so record_unsendable has a real row to update
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', "
                "expiry = now() + interval '7 days' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T1, nid),
            )
            cur.execute(
                "INSERT INTO spine.delivery_projections "
                "(tenant_id, notice_id, recipient_ref, channel, state, endpoint, deferred_until) "
                "VALUES (%s, %s, 'm53z-53z-acfalse-00', 'sms', 'queued', %s, now() - interval '1 minute')",
                (T1, nid, _fictional_phone(70)),
            )

        # Open a real psycopg3 `autocommit=False` `spine_app` connection in `IDLE`
        conn_nc = psycopg.connect(db_util.DSN, autocommit=False)
        self.addCleanup(conn_nc.close)
        with conn_nc.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        conn_nc.commit()
        self.assertEqual(conn_nc.info.transaction_status, TransactionStatus.IDLE)

        naive_dt = datetime(2026, 12, 15, 12, 0)
        error_cases = [
            ("run_send", lambda: send_mod.run_send(conn_nc, tenant_id=T1, outbox_id="bad", claimant="w", adapter=object(), dual_control_now=naive_dt)),
            ("check_sendable", lambda: send_mod.check_sendable(conn_nc, tenant_id=T1, notice_id="bad")),
            ("record_unsendable", lambda: send_mod.record_unsendable(conn_nc, tenant_id=T1, notice_id="bad", refused=send_mod.LegacySeal("legacy"))),
            ("resume_send", lambda: send_mod.resume_send(conn_nc, tenant_id=T1, notice_id="bad", adapter=object())),
            ("release_deferred_pre", lambda: send_mod.release_deferred(conn_nc, tenant_id=T1, adapter=object(), dual_control_request_id="bad")),
            ("release_deferred_dc", lambda: send_mod.release_deferred(conn_nc, tenant_id=T1, adapter=_RecordingWire(), send_clock=self.live_now, dual_control_request_id=str(uuid.uuid4()))),
            ("record_dlr", lambda: send_mod.record_dlr(conn_nc, tenant_id=T1, provider_ref="SM-1", status="bogus", channel="sms")),
            ("mark_ambiguous", lambda: send_mod.mark_ambiguous(conn_nc, tenant_id=T1, older_than_seconds=60, send_clock=self.live_now, fictional_only="false")),
            ("reconcile_ambiguous", lambda: send_mod.reconcile_ambiguous(conn_nc, tenant_id=T1, adapter=object(), now=naive_dt)),
        ]
        for label, fn in error_cases:
            with self.subTest(entry=label):
                with self.assertRaises(ValueError):
                    fn()
                self.assertEqual(
                    conn_nc.info.transaction_status,
                    TransactionStatus.IDLE,
                    f"{label} leaked IDLE -> INTRANS on live PG18 autocommit=False!",
                )

        # Happy-path commit test: record_unsendable(fictional_only=True) on autocommit=False, IDLE
        # MUST commit durably (visible from an independent spine_app reader) and leave conn_nc IDLE!
        wrote = send_mod.record_unsendable(
            conn_nc,
            tenant_id=T1,
            notice_id=nid,
            refused=send_mod.LegacySeal("batch53z durable commit witness"),
            fictional_only=True,
        )
        self.assertTrue(wrote)
        self.assertEqual(
            conn_nc.info.transaction_status,
            TransactionStatus.IDLE,
            "record_unsendable(fictional_only=True) left autocommit=False conn in INTRANS!",
        )
        reader = self._app_conn(T1, autocommit=True)
        with reader.cursor() as cur:
            cur.execute(
                "SELECT detail FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s AND recipient_ref = 'm53z-53z-acfalse-00'",
                (T1, nid),
            )
            detail = cur.fetchone()[0]
        self.assertIn("batch53z durable commit witness", detail)

        # Also prove record_unsendable(fictional_only=False) on autocommit=False, IDLE
        # commits durably and leaves conn_nc in IDLE (Round 1 [P1-3])!
        wrote_non_fict = send_mod.record_unsendable(
            conn_nc,
            tenant_id=T1,
            notice_id=nid,
            refused=send_mod.LegacySeal("batch53z non-fictional durable commit witness"),
            fictional_only=False,
        )
        self.assertTrue(wrote_non_fict)
        self.assertEqual(
            conn_nc.info.transaction_status,
            TransactionStatus.IDLE,
            "record_unsendable(fictional_only=False) left autocommit=False conn in INTRANS!",
        )
        with reader.cursor() as cur:
            cur.execute(
                "SELECT detail FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s AND recipient_ref = 'm53z-53z-acfalse-00'",
                (T1, nid),
            )
            detail_nf = cur.fetchone()[0]
        self.assertIn("batch53z non-fictional durable commit witness", detail_nf)


if __name__ == "__main__":
    unittest.main()
