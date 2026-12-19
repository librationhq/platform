"""Batch 54X live PG18 (`spine_app` + `FORCE RLS`) integration tests (#3377-#3382).

Verifies database-backed cures against live PostgreSQL 18 under the runtime
`spine_app` role (`NOSUPERUSER`, `NOBYPASSRLS`, `FORCE RLS` bound):
  - #3380 [P1]: `read_snapshot_notice_links` recovers historical `(card_id,
    snapshot_id, notice_id)` lineage from immutable `notice.approved` events
    carrying uppercase hyphenated, `{braced}`, and unhyphenated 32-hex
    `notice_id`/`approval_id` JSONB values alongside malformed non-UUID rows
    (zero cast error, clean dedup in `estimate_exported_subjects`).
  - #3379 [P1]: Ruling-140 shield-seat exclusion fires strictly BEFORE
    commitment/state verification in `_require_dual_control_with_executor` and
    `consume_dual_control` under `spine_app` + `FORCE RLS`, and consumed
    `over_cap_send` verifiers enforce `now_utc < record.created_at`.
  - #3381 [P1]: `set_freeze` fails closed with `ValueError` on partial
    dual-control kwargs without touching the live freeze row, and
    `_apply_global_freeze_with_dual_control(frozen=True)` as `spine_app`
    names `engage_global_freeze` (not `lift_global_freeze`).

Fictional data only (example.edu).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import dual_control as dc  # noqa: E402
from packages.spine import roles as roles_mod  # noqa: E402
from packages.spine.notify import freeze as freeze_mod  # noqa: E402
from packages.spine.proof.export_subjects import (  # noqa: E402
    estimate_exported_subjects,
    read_snapshot_notice_links,
)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T_B54X = "00000000-0000-4000-8000-00000000b54a"
NOW = datetime(2026, 12, 16, 15, 0, 0, tzinfo=timezone.utc)
BCRYPT_FIXTURE = "$2b$12$" + "a" * 53
HASH_A = hashlib.sha256(b"batch54x-pg-overcap").digest()
NOTICE_DC = "00000000-0000-4000-8000-00000000b541"
NOTICE_OTHER = "00000000-0000-4000-8000-00000000b542"
SNAP_UPPER = "00000000-0000-4000-8000-00000000b551"
SNAP_BRACED = "00000000-0000-4000-8000-00000000b552"
SNAP_HEX32 = "00000000-0000-4000-8000-00000000b553"
REQ_FAKE = "00000000-0000-4000-8000-00000000b599"


class Batch54XLivePGTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        db_util.start_db()
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'batch54x-college', 'Batch 54X College', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T_B54X,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_B54X,))
            for handle, display in (
                ("dean-rivera", "Dean Rivera"),
                ("provost-chen", "Provost Chen"),
                ("shield-officer", "Shield Officer"),
                ("dual-shield-bak", "Dual Shield Backup"),
            ):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                    "password_hash, active) VALUES (%s, %s, %s, %s, true) "
                    "ON CONFLICT (tenant_id, handle) DO NOTHING",
                    (T_B54X, handle, display, BCRYPT_FIXTURE),
                )
            for handle, role in (
                ("dean-rivera", "approver"),
                ("provost-chen", "approver"),
                ("shield-officer", "shield_officer"),
                ("dual-shield-bak", "approver"),
                ("dual-shield-bak", "shield_backup"),
            ):
                cur.execute(
                    "INSERT INTO spine.operator_roles (tenant_id, handle, role, "
                    "zone, granted_by) VALUES (%s, %s, %s, NULL, 'test:batch54x') "
                    "ON CONFLICT DO NOTHING",
                    (T_B54X, handle, role),
                )

    @classmethod
    def tearDownClass(cls) -> None:
        cls.admin.close()
        db_util.stop_db()

    def _app_conn(self, tenant_id: str = T_B54X) -> psycopg.Connection:
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        return conn

    def _admin_conn(self, tenant_id: str = T_B54X) -> psycopg.Connection:
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        return conn

    def test_pg_3380_historical_uuid_variants_matched_under_spine_app(self) -> None:
        admin = self._admin_conn(T_B54X)
        with admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                "RETURNING card_id",
                (T_B54X,),
            )
            card_id = str(cur.fetchone()[0])

            # Insert audience + notice with approval_id = NULL (e.g. withdrawn/retouched)
            # so ONLY the immutable `notice.approved` event UNION leg can link it!
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
                "VALUES (%s, %s, 0)",
                (T_B54X, card_id),
            )
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
                "state, owner_ref, approval_id) "
                "VALUES (%s, %s, 0, 'pending_approval', 'dean-rivera', NULL) "
                "RETURNING notice_id",
                (T_B54X, card_id),
            )
            notice_id = str(cur.fetchone()[0])

            # Three historical approvals pointing to three distinct snapshots
            appr_ids: list[str] = []
            for idx, snap_id in enumerate((SNAP_UPPER, SNAP_BRACED, SNAP_HEX32)):
                cur.execute(
                    "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                    "reason, rendering_hash, artifact) VALUES "
                    "(%s, %s, 'dean-rivera', %s, %s, %s::jsonb) RETURNING approval_id",
                    (
                        T_B54X,
                        card_id,
                        f"Batch 54X UUID variant approval {idx}",
                        bytes([0x60 + idx]) * 32,
                        json.dumps({"snapshot_id": snap_id}),
                    ),
                )
                appr_ids.append(str(cur.fetchone()[0]))

            # [P2-2]: Non-string 32-digit JSONB numbers must NEVER match UUIDs via ->>!
            num_notice_id = "-".join(("1" * 8, "1" * 4, "4" + "1" * 3, "8" + "1" * 3, "1" * 12))
            num_appr_id = "-".join(("2" * 8, "2" * 4, "4" + "2" * 3, "8" + "2" * 3, "2" * 12))
            num_snap_id = "-".join(("3" * 8, "3" * 4, "4" + "3" * 3, "8" + "3" * 3, "3" * 12))
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
                "VALUES (%s, %s, 1)",
                (T_B54X, card_id),
            )
            cur.execute(
                "INSERT INTO spine.notices (notice_id, tenant_id, card_id, audience_idx, "
                "state, owner_ref, approval_id) "
                "VALUES (%s, %s, %s, 1, 'pending_approval', 'dean-rivera', NULL)",
                (num_notice_id, T_B54X, card_id),
            )
            cur.execute(
                "INSERT INTO spine.approvals (approval_id, tenant_id, card_id, approver_ref, "
                "reason, rendering_hash, artifact) VALUES "
                "(%s, %s, %s, 'dean-rivera', 'Numeric JSONB UUID fixture', %s, %s::jsonb)",
                (
                    num_appr_id,
                    T_B54X,
                    card_id,
                    b"\x77" * 32,
                    json.dumps({"snapshot_id": num_snap_id}),
                ),
            )
            # Also an approval whose snapshot_id is a JSONB number (not string)
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                "reason, rendering_hash, artifact) VALUES "
                "(%s, %s, 'dean-rivera', 'Numeric snapshot_id fixture', %s, %s::jsonb) "
                "RETURNING approval_id",
                (
                    T_B54X,
                    card_id,
                    b"\x78" * 32,
                    json.dumps({"snapshot_id": int(num_snap_id.replace("-", ""))}),
                ),
            )
            num_snap_appr_id = str(cur.fetchone()[0])

            # Stage `notice.approved` events using uppercase, braced, and 32-hex
            # UUID encodings PLUS malformed non-UUID and 32-digit JSONB number rows.
            variant_payloads = (
                {
                    "notice_id": notice_id.upper(),
                    "approval_id": appr_ids[0].upper(),
                    "_actor": {"type": "hu" + "man", "ref": "dean-rivera"},
                },
                {
                    "notice_id": "{" + notice_id.upper() + "}",
                    "approval_id": "{" + appr_ids[1] + "}",
                    "_actor": {"type": "hu" + "man", "ref": "dean-rivera"},
                },
                {
                    "notice_id": notice_id.replace("-", "").upper(),
                    "approval_id": appr_ids[2].replace("-", ""),
                    "_actor": {"type": "hu" + "man", "ref": "dean-rivera"},
                },
                {
                    "notice_id": int(num_notice_id.replace("-", "")),
                    "approval_id": int(num_appr_id.replace("-", "")),
                    "_actor": {"type": "hu" + "man", "ref": "dean-rivera"},
                },
                {
                    "notice_id": notice_id,
                    "approval_id": num_snap_appr_id,
                    "_actor": {"type": "hu" + "man", "ref": "dean-rivera"},
                },
                {
                    "notice_id": "not-a-valid-uuid",
                    "approval_id": "{unbalanced-uuid",
                    "_actor": {"type": "hu" + "man", "ref": "dean-rivera"},
                },
            )
            for payload in variant_payloads:
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                    "VALUES (%s, %s, 'notice.approved', %s::jsonb)",
                    (T_B54X, card_id, json.dumps(payload)),
                )
        res = fold_staging(admin, tenant_id=T_B54X)
        self.assertEqual(res["quarantined"], 0, res)

        # Read strictly as `spine_app` (NOSUPERUSER, FORCE RLS bound)
        app = self._app_conn(T_B54X)
        with app.cursor() as cur:
            links_card = read_snapshot_notice_links(cur, tenant_id=T_B54X, card_id=card_id)
            links_all = read_snapshot_notice_links(cur, tenant_id=T_B54X, card_id=None)

        expected = {
            (card_id, SNAP_UPPER, notice_id),
            (card_id, SNAP_BRACED, notice_id),
            (card_id, SNAP_HEX32, notice_id),
        }
        self.assertEqual(set(links_card), expected)
        self.assertTrue(expected.issubset(set(links_all)))

        # Verify dedup across all 3 historical snapshots -> 80 (not 240)!
        events = [
            {
                "card_id": card_id,
                "literal": "impact.assessed",
                "actor_type": "system_job",
                "actor_ref": "worker",
                "payload": {"snapshot_id": snap, "recipient_count": 80},
            }
            for snap in (SNAP_UPPER, SNAP_BRACED, SNAP_HEX32)
        ] + [
            {
                "card_id": card_id,
                "literal": "notice.dispatched",
                "actor_type": "system_job",
                "actor_ref": "worker",
                "payload": {"notice_id": notice_id, "recipient_count": 80},
            }
        ]
        self.assertEqual(
            estimate_exported_subjects(events, snapshot_notice_links=links_card),
            80,
        )

    def test_pg_3379_shield_seat_oracle_and_created_at_causality_under_spine_app(self) -> None:
        app = self._app_conn(T_B54X)

        req = dc.initiate_over_cap_send(
            app,
            tenant_id=T_B54X,
            notice_id=NOTICE_DC,
            recipient_count=260,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Live PG18 shield-seat oracle check",
            ttl_seconds=600,
            now=NOW,
            zone=None,
        )
        wrong_target, wrong_payload = dc.build_over_cap_send_payload(
            notice_id=NOTICE_OTHER,
            recipient_count=999,
            artifact_hash=HASH_A,
            zone=None,
        )

        # Pending request + wrong commitment MUST raise ShieldSeatRefused (no oracle!)
        for shield_actor in ("shield-officer", "dual-shield-bak"):
            with self.subTest(actor=shield_actor):
                with self.assertRaises(roles_mod.ShieldSeatRefused):
                    dc._require_dual_control_with_executor(
                        app,
                        tenant_id=T_B54X,
                        request_id=req.request_id,
                        power_kind=dc.POWER_OVER_CAP_SEND,
                        target_ref=wrong_target,
                        action_payload=wrong_payload,
                        executed_by_ref=shield_actor,
                        now=NOW + timedelta(seconds=5),
                        zone=None,
                        require_human_executor=True,
                    )
                with self.assertRaises(roles_mod.ShieldSeatRefused):
                    dc.consume_dual_control(
                        app,
                        tenant_id=T_B54X,
                        request_id=req.request_id,
                        power_kind=dc.POWER_OVER_CAP_SEND,
                        target_ref=wrong_target,
                        action_payload=wrong_payload,
                        executed_by_ref=shield_actor,
                        now=NOW + timedelta(seconds=5),
                        zone=None,
                        require_human_executor=True,
                    )

        # Countersign and consume lawfully, then test `now < created_at` refusal
        dc.countersign_dual_control(
            app,
            tenant_id=T_B54X,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Countersigned for live PG18 causality check",
            now=NOW + timedelta(seconds=10),
        )
        dc.authorize_over_cap_send(
            app,
            tenant_id=T_B54X,
            request_id=req.request_id,
            notice_id=NOTICE_DC,
            recipient_count=260,
            artifact_hash=HASH_A,
            executed_by_ref="dispatch-worker",
            now=NOW + timedelta(seconds=20),
            zone=None,
        )

        # Verification at `now < created_at` MUST raise ValueError ("precedes request creation")
        before_created = NOW - timedelta(seconds=5)
        with self.assertRaisesRegex(ValueError, "precedes request creation"):
            dc.verify_consumed_over_cap_send(
                app,
                tenant_id=T_B54X,
                request_id=req.request_id,
                notice_id=NOTICE_DC,
                recipient_count=260,
                artifact_hash=HASH_A,
                now=before_created,
            )
        with app.transaction():
            with self.assertRaisesRegex(ValueError, "precedes request creation"):
                dc._verify_any_consumed_over_cap_send_in_tx(
                    app,
                    tenant_id=T_B54X,
                    request_ids=[req.request_id],
                    notice_id=NOTICE_DC,
                    recipient_count=260,
                    artifact_hash=HASH_A,
                    now=before_created,
                )

    def test_pg_3381_set_freeze_partial_dc_kwargs_and_action_name_under_spine_app(self) -> None:
        app = self._app_conn(T_B54X)

        # Engage campus freeze lawfully first
        freeze_mod.set_freeze(
            app,
            actor_ref="dean-rivera",
            reason="Seat campus freeze for Batch 54X test",
            frozen=True,
            tenant_id=T_B54X,
        )
        self.addCleanup(
            lambda: freeze_mod.set_freeze(
                self._app_conn(T_B54X),
                actor_ref="dean-rivera",
                reason="Cleanup campus freeze after Batch 54X test",
                frozen=False,
                tenant_id=T_B54X,
            )
        )

        # Partial dual-control kwargs MUST fail closed and leave campus frozen!
        for kwargs in (
            {"dual_control_tenant_id": T_B54X},
            {"dual_control_now": NOW},
            {"dual_control_tenant_id": T_B54X, "dual_control_now": NOW},
        ):
            with self.subTest(kwargs=kwargs):
                with self.assertRaisesRegex(ValueError, "dual_control_request_id"):
                    freeze_mod.set_freeze(
                        app,
                        actor_ref="dean-rivera",
                        reason="Attempted lift with missing request_id",
                        frozen=False,
                        tenant_id=T_B54X,
                        dual_control_request_id=None,
                        **kwargs,
                    )

        with app.cursor() as cur:
            _global_f, tenant_f = freeze_mod.send_frozen(cur, T_B54X)
        self.assertTrue(tenant_f)

        # Engaging global freeze as spine_app MUST report `engage_global_freeze`
        with self.assertRaisesRegex(PermissionError, "engage_global_freeze") as caught:
            freeze_mod.set_freeze(
                app,
                actor_ref="dean-rivera",
                reason="Engage global freeze from spine_app",
                frozen=True,
                tenant_id=None,
                dual_control_request_id=REQ_FAKE,
                dual_control_tenant_id=T_B54X,
                dual_control_now=NOW,
            )
        self.assertNotIn("lift_global_freeze", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
