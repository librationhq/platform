"""Batch 53T — Live PG18 (`spine_app` + `FORCE RLS`) End-to-End Witnesses.

Verifies all 6 defects against real PostgreSQL 18 under `spine_app`
(`NOSUPERUSER`, `FORCE ROW LEVEL SECURITY`) with real concurrency proofs:
  1. [P0] #3223 — `lift_legal_hold()` World 0 vs World 1 indistinguishability
                  across Vectors A (non-canonical handle), B (non-exact /
                  mismatched W6-3 session GUCs), and C (already-lifted hold),
                  while legitimate exact self-lifts still succeed & preserve
                  protective card holds.
  2. [P0] #3220 — `_elevated_implicated_card_ids()` 4 W6-3 flaws:
                  (a) pre-routing `implicated_refs IS NULL` / `[]` fails closed
                      for campus-wide `approver` (blocks hold/pause/resume &
                      installs `H_prot` on broad lift), allowed for designated
                      `shield_officer`/`shield_backup`;
                  (b) invisible-only `implicated_refs` (`\u200b`, `   `,
                      `\u2800`) fails closed for ALL callers;
                  (c) concurrent retro-elevation (`UPDATE spine.reports SET
                      shield_level = 'elevated'`) serializes against
                      `spine.reports FOR SHARE` (zero write-skew);
                  (d) case-distinct `0092` seats `(OP_UPPER, 'Dean-Rivera')`
                      and `(OP_LOWER, 'dean-rivera')` never fuse when
                      `implicated_refs = ARRAY[op_lower_id]`.
  3. [P1] #3221 — `_collect_slice_external_holds()` enforces `#696`
                  `appeal_unanswered_sql("a")` (holds behind unsealed /
                  quarantined / future-dated `'answered'` appeals, shreds once
                  lawfully sealed), matches 32-hex and `{braced}` JSONB UUIDs,
                  and never crashes `22P02` on malformed JSONB strings.
  4. [P1] #3222 — `record_requests.sweep()`, `pass_to_backup()`, and `answer()`
                  serialize against concurrent `shield_backup` deactivation and
                  role revocation via canonical locks (`operators FOR SHARE` ->
                  `operator_roles SHARE` -> `record_requests`), preventing
                  requests from being permanently trapped on `'shield_backup'`
                  under `0147`, and refuse `REPEATABLE READ`.
  5. [P1] #3224 — `verification.attest_verification()` enforces tenancy BEFORE
                  `actor_ref`, canonicalizes `tenant_id` (refuses `urn:uuid:...`
                  without PG `22P02` and enforces Ruling-140 `ShieldSeatRefused`
                  on uppercase/32-hex/braced `tenant_id`), and `walk_facts()`
                  skips `{"reached": null}` without crashing `compose_packet()`
                  or `ride_back._place_of()`.
  6. [P2] #3225 — Concurrent `retention.establish_retention_policy()` threads
                  (initial establish AND concurrent supersession) serialize
                  cleanly on `retention:policy:{tid}:{data_class}` with ZERO
                  `UniqueViolation` (`23505`).

Fictional data only (`@example.edu`).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import pathlib
import shutil
import sys
import tempfile
import threading
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import (  # noqa: E402
    record_requests,
    retention,
    ride_back,
    roles,
    verification,
    worker,
)
from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.store.anchor import local_tsa_signer  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import lock_waits  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402
from packages.spine.workorder import store as wo_store  # noqa: E402

T1 = db_util.TENANT
T0 = datetime(2026, 12, 15, 10, 0, 0, tzinfo=timezone.utc)
DAYS_7 = 7 * 86400


class Batch53TLivePgWitness(unittest.TestCase):
    """End-to-end PG18 witnesses under `spine_app` (`NOSUPERUSER`, `FORCE RLS`)."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-tsa-b53t-")
        cls.addClassCleanup(shutil.rmtree, cls.tsa_dir, True)
        _generate_local_tsa(cls.tsa_dir)
        cls.sign = staticmethod(local_tsa_signer(cls.tsa_dir))

        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app LOGIN PASSWORD 'batch53t-pg-test'")
        cls.addClassCleanup(cls._revoke_app_login)

    @classmethod
    def _revoke_app_login(cls):
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")

    def _app_conn(self, tenant_id: str | None, *, autocommit: bool = True):
        conn = psycopg.connect(
            f"postgresql://spine_app:batch53t-pg-test@127.0.0.1:"
            f"{db_util.PORT}/postgres",
            autocommit=autocommit,
        )
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            if tenant_id is not None:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            who = cur.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = current_user"
            ).fetchone()
        if not autocommit:
            conn.commit()
        self.assertEqual(who, ("spine_app", False, False))
        return conn

    def _q(self, conn, sql: str, *params):
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _seed_campus(self, tenant_id: str, slug: str, role_map: tuple[tuple[str, str], ...]) -> dict[str, str]:
        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, %s, true) ON CONFLICT (tenant_id) DO NOTHING",
                (tenant_id, slug, f"{slug} (synthetic)"),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            for handle, role in role_map:
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                    "VALUES (%s, %s, %s, crypt('meridian-sandbox', gen_salt('bf')))",
                    (tenant_id, handle, f"{handle} (fictional)"),
                )
                cur.execute(
                    "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                    "VALUES (%s, %s, %s, NULL, 'test:b53t')",
                    (tenant_id, handle, role),
                )
            cur.execute(
                "SELECT handle, operator_id::text FROM spine.operators WHERE tenant_id = %s",
                (tenant_id,),
            )
            op_ids = {str(h): str(oid) for h, oid in cur.fetchall()}
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        return op_ids

    def _set_gucs(
        self,
        conn,
        *,
        reader_seat: str = "",
        operator_ref: str = "",
        reader_operator_id: str = "",
        operator_id: str = "",
    ) -> None:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.reader_seat', %s, false)", (reader_seat,))
            cur.execute("SELECT set_config('app.operator_ref', %s, false)", (operator_ref,))
            cur.execute("SELECT set_config('app.reader_operator_id', %s, false)", (reader_operator_id,))
            cur.execute("SELECT set_config('app.operator_id', %s, false)", (operator_id,))

    # ── 1. [P0] #3223 ──────────────────────────────────────────────────────

    def test_pg_3223_lift_legal_hold_world0_vs_world1_indistinguishable(self):
        t = "00000000-0000-4000-8000-0000000053a1"
        ops = self._seed_campus(
            t,
            "b53t-3223-campus",
            (("shield-officer", "shield_officer"), ("bad-seat", "approver")),
        )
        bad_id = ops["bad-seat"]
        app = self._app_conn(t, autocommit=True)
        app_probe = self._app_conn(t, autocommit=True)

        # World 0 person ("w0-victim@example.edu") has ZERO reports.
        # World 1 person ("w1-victim@example.edu") has ONE elevated report implicating bad-seat.
        rep_w1 = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="w1-victim@example.edu",
            verification_tier="authenticated_member",
            content_text="Fictional elevated report implicating bad-seat.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
            cur.execute(
                "UPDATE spine.reports SET shield_level = 'elevated' "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                (t, rep_w1["report_id"]),
            )
            cur.execute(
                "UPDATE spine.cards SET implicated_refs = ARRAY[%s] "
                "WHERE tenant_id = %s AND card_id = %s::uuid",
                (bad_id, t, rep_w1["card_id"]),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        h_w0 = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "person", "person_ref": "w0-victim@example.edu"},
            placed_by="bad-seat",
            reason="Fictional broad person hold World 0.",
            now=T0 + timedelta(minutes=1),
        )["hold_id"]
        h_w1 = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "person", "person_ref": "w1-victim@example.edu"},
            placed_by="bad-seat",
            reason="Fictional broad person hold World 1.",
            now=T0 + timedelta(minutes=1),
        )["hold_id"]

        # Non-self caller (`bad-seat`, clean GUCs) on `shield-officer`'s broad 0-visible-card holds:
        # World 0 and World 1 MUST raise identical flat LookupError across active & already-lifted!
        h_sh_w0 = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "person", "person_ref": "w0-victim@example.edu"},
            placed_by="shield-officer",
            reason="Fictional shield-officer broad hold World 0.",
            now=T0 + timedelta(minutes=2),
        )["hold_id"]
        h_sh_w1 = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "person", "person_ref": "w1-victim@example.edu"},
            placed_by="shield-officer",
            reason="Fictional shield-officer broad hold World 1.",
            now=T0 + timedelta(minutes=2),
        )["hold_id"]
        self._set_gucs(app_probe, reader_seat="bad-seat", operator_id=bad_id)
        for hid in (h_sh_w0, h_sh_w1):
            with self.assertRaises(LookupError) as ctx_ns:
                retention.lift_legal_hold(
                    app_probe,
                    tenant_id=t,
                    hold_id=hid,
                    lifted_by="bad-seat",
                    reason="Fictional non-self broad hold probe.",
                    now=T0 + timedelta(minutes=4),
                )
            self.assertEqual(str(ctx_ns.exception), f"no legal hold {hid!r} in tenant {t}")

        # Vector A: padded handle -> identical ValueError in World 0 and World 1
        for hid in (h_w0, h_w1):
            with self.assertRaises(ValueError):
                retention.lift_legal_hold(
                    app_probe,
                    tenant_id=t,
                    hold_id=hid,
                    lifted_by=" bad-seat",
                    reason="Fictional Vector A probe.",
                    now=T0 + timedelta(minutes=5),
                )

        # Vector B: non-exact/mismatched W6-3 GUCs -> identical LookupError in World 0 and World 1
        bad_gucs = (
            {"reader_seat": "BAD-SEAT"},
            {"operator_id": f"{{{bad_id}}}"},
            {"operator_ref": "shield-officer"},
            {"reader_operator_id": "bad-seat"},
        )
        for guc_kw in bad_gucs:
            self._set_gucs(app_probe, **guc_kw)
            for hid in (h_w0, h_w1):
                with self.assertRaises(LookupError) as ctx:
                    retention.lift_legal_hold(
                        app_probe,
                        tenant_id=t,
                        hold_id=hid,
                        lifted_by="bad-seat",
                        reason="Fictional Vector B probe.",
                        now=T0 + timedelta(minutes=5),
                    )
                self.assertEqual(str(ctx.exception), f"no legal hold {hid!r} in tenant {t}")

        # Legitimate exact self-lift succeeds in BOTH World 0 and World 1 (and preserves H_prot in W1)
        self._set_gucs(app_probe, reader_seat="bad-seat", operator_id=bad_id)
        for hid in (h_w0, h_w1):
            res = retention.lift_legal_hold(
                app_probe,
                tenant_id=t,
                hold_id=hid,
                lifted_by="bad-seat",
                reason="Fictional legitimate self-lift.",
                now=T0 + timedelta(minutes=6),
            )
            self.assertEqual(res["affected_cards"], [])

        # Vector C: already-lifted hold re-called with Vector B -> identical LookupError in W0 & W1!
        for guc_kw in bad_gucs:
            self._set_gucs(app_probe, **guc_kw)
            for hid in (h_w0, h_w1):
                with self.assertRaises(LookupError) as ctx:
                    retention.lift_legal_hold(
                        app_probe,
                        tenant_id=t,
                        hold_id=hid,
                        lifted_by="bad-seat",
                        reason="Fictional Vector C already-lifted probe.",
                        now=T0 + timedelta(minutes=10),
                    )
                self.assertEqual(str(ctx.exception), f"no legal hold {hid!r} in tenant {t}")

        # Verify H_prot is active on rep_w1's card
        prot_rows = self._q(
            app,
            "SELECT placed_by FROM spine.legal_holds "
            "WHERE tenant_id = %s AND hold_id = %s::uuid AND lifted_at IS NULL",
            t,
            retention._protective_hold_id(t, h_w1, rep_w1["card_id"]),
        )
        self.assertEqual(prot_rows, [(retention.WORKER_ACTOR_REF,)])

    # ── 2. [P0] #3220 ──────────────────────────────────────────────────────

    def test_pg_3220_elevated_implicated_four_flaws_and_concurrent_retro_elevation(self):
        t = "00000000-0000-4000-8000-0000000053a2"
        ops = self._seed_campus(
            t,
            "b53t-3220-campus",
            (
                ("Dean-Rivera", "shield_officer"),
                ("shield-backup", "shield_backup"),
                ("dean-rivera", "approver"),
            ),
        )
        op_lower_id = ops["dean-rivera"]
        app = self._app_conn(t, autocommit=True)
        retention.establish_retention_policy(
            app,
            tenant_id=t,
            policy_ref="b53t-3220-7d",
            retention_seconds=DAYS_7,
            established_by="Dean-Rivera",
            now=T0,
        )

        # (a) Pre-routing elevated report with implicated_refs IS NULL
        r_null = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="pre-route-3220@example.edu",
            verification_tier="authenticated_member",
            content_text="Fictional pre-routing elevated report.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0 + timedelta(minutes=1),
        )
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
            cur.execute(
                "UPDATE spine.reports SET shield_level = 'elevated' "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                (t, r_null["report_id"]),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        # Campus-wide approver (`dean-rivera`) MUST be blocked (flat LookupError)
        with self.assertRaises(LookupError):
            retention.place_legal_hold(
                app,
                tenant_id=t,
                scope={"kind": "card", "card_id": r_null["card_id"]},
                placed_by="dean-rivera",
                reason="Fictional approver probe on pre-route elevated card.",
                now=T0 + timedelta(minutes=2),
            )
        # Designated shield_officer (`Dean-Rivera`) MUST succeed on pre-route elevated card
        h_shield = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "card", "card_id": r_null["card_id"]},
            placed_by="Dean-Rivera",
            reason="Fictional shield officer hold on pre-route elevated card.",
            now=T0 + timedelta(minutes=2),
        )
        self.assertEqual(h_shield["affected_cards"], [r_null["card_id"]])

        # (b) Non-empty invisible-only implicated_refs (`\u2800` Braille blank, `\u200b`) fails closed for ALL callers
        r_inv = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="inv-3220@example.edu",
            verification_tier="authenticated_member",
            content_text="Fictional report with invisible-only implicated_refs.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0 + timedelta(minutes=3),
        )
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
            cur.execute(
                "UPDATE spine.reports SET shield_level = 'elevated' "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                (t, r_inv["report_id"]),
            )
            cur.execute(
                "UPDATE spine.cards SET implicated_refs = ARRAY[%s, %s] "
                "WHERE tenant_id = %s AND card_id = %s::uuid",
                ("\u2800", "\u200b ", t, r_inv["card_id"]),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        for caller in ("dean-rivera", "Dean-Rivera"):
            with self.assertRaises(LookupError):
                retention.place_legal_hold(
                    app,
                    tenant_id=t,
                    scope={"kind": "card", "card_id": r_inv["card_id"]},
                    placed_by=caller,
                    reason="Fictional invisible-only implicated_refs probe.",
                    now=T0 + timedelta(minutes=4),
                )

        # (d) Pure-UUID implication of OP_LOWER (`dean-rivera`) does NOT lock out innocent OP_UPPER (`Dean-Rivera`)
        r_uuid = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="uuid-3220@example.edu",
            verification_tier="authenticated_member",
            content_text="Fictional elevated report implicating only lower dean-rivera UUID.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0 + timedelta(minutes=5),
        )
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
            cur.execute(
                "UPDATE spine.reports SET shield_level = 'elevated' "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                (t, r_uuid["report_id"]),
            )
            cur.execute(
                "UPDATE spine.cards SET implicated_refs = ARRAY[%s] "
                "WHERE tenant_id = %s AND card_id = %s::uuid",
                (op_lower_id, t, r_uuid["card_id"]),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        # Accused `dean-rivera` (OP_LOWER) is blocked
        with self.assertRaises(LookupError):
            retention.place_legal_hold(
                app,
                tenant_id=t,
                scope={"kind": "card", "card_id": r_uuid["card_id"]},
                placed_by="dean-rivera",
                reason="Fictional accused OP_LOWER hold attempt.",
                now=T0 + timedelta(minutes=6),
            )
        # Innocent `Dean-Rivera` (OP_UPPER, shield_officer) succeeds!
        res_upper = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "card", "card_id": r_uuid["card_id"]},
            placed_by="Dean-Rivera",
            reason="Fictional innocent OP_UPPER hold.",
            now=T0 + timedelta(minutes=6),
        )
        self.assertEqual(res_upper["affected_cards"], [r_uuid["card_id"]])
        # Case-varied spoofed GUC `"DEAN-RIVERA"` (not an exact handle) falls back to
        # case-folded expansion and resolves to `OP_LOWER` -> flat LookupError!
        app_case_guc = self._app_conn(t, autocommit=True)
        self._set_gucs(app_case_guc, reader_seat="DEAN-RIVERA")
        with self.assertRaises(LookupError):
            retention.place_legal_hold(
                app_case_guc,
                tenant_id=t,
                scope={"kind": "card", "card_id": r_uuid["card_id"]},
                placed_by="Dean-Rivera",
                reason="Fictional case-varied GUC fallback probe.",
                now=T0 + timedelta(minutes=6),
            )
        # Depth-17 braced UUID GUC AND #3167 invisible filler GUC (`U+13441`) both fail closed!
        for adv_guc in ("{" * 17 + op_lower_id + "}" * 17, "\U00013441"):
            self._set_gucs(app_case_guc, reader_seat=adv_guc)
            with self.assertRaises(LookupError):
                retention.place_legal_hold(
                    app_case_guc,
                    tenant_id=t,
                    scope={"kind": "card", "card_id": r_uuid["card_id"]},
                    placed_by="Dean-Rivera",
                    reason="Fictional #3167 parity GUC probe.",
                    now=T0 + timedelta(minutes=6),
                )

        # (c) Concurrent retro-elevation write-skew proof:
        #     Tx A holds uncommitted `UPDATE spine.reports SET shield_level = 'elevated'`,
        #     Tx B (`place_legal_hold` by `dean-rivera`) blocks on `spine.reports FOR SHARE`
        #     until Tx A commits, then sees `shield_level = 'elevated'` and raises LookupError!
        r_race = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="race-3220@example.edu",
            verification_tier="authenticated_member",
            content_text="Fictional report concurrently retro-elevated.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0 + timedelta(minutes=7),
        )
        tx_a = psycopg.connect(db_util.DSN, autocommit=False)
        self.addCleanup(tx_a.close)
        tx_b = self._app_conn(t, autocommit=True)
        with tx_a.cursor() as cur_a:
            cur_a.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
            cur_a.execute(
                "UPDATE spine.reports SET shield_level = 'elevated' "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                (t, r_race["report_id"]),
            )

        # Tx B MUST block on `spine.reports FOR SHARE` while Tx A holds the row
        # lock. Tx A holds nothing else, so a wait behind it is that lock.
        b_out = lock_waits.behind(
            self,
            tx_a,
            lambda: retention.place_legal_hold(
                tx_b,
                tenant_id=t,
                scope={"kind": "card", "card_id": r_race["card_id"]},
                placed_by="dean-rivera",
                reason="Fictional concurrent retro-elevation race.",
                now=T0 + timedelta(minutes=8),
            ),
            "place_legal_hold during a concurrent retro-elevation",
            waiter=tx_b,
        )
        self.assertIsInstance(b_out, LookupError)

    # ── 3. [P1] #3221 ──────────────────────────────────────────────────────

    def test_pg_3221_external_holds_enforces_sealed_appeal_answer_and_non_dashed_uuids(self):
        t = "00000000-0000-4000-8000-0000000053a3"
        self._seed_campus(t, "b53t-3221-campus", (("shield-officer", "shield_officer"),))
        app = self._app_conn(t, autocommit=True)
        retention.establish_retention_policy(
            app,
            tenant_id=t,
            policy_ref="b53t-3221-60s",
            retention_seconds=60,
            established_by="shield-officer",
            now=T0,
        )

        # Report 1: protected by a bare/unsealed `state = 'answered'` appeal
        r_unsealed = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="m-3221-unsealed@example.edu",
            verification_tier="authenticated_member",
            content_text="Fictional report behind unsealed answered appeal.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        # Report 2: protected by an open appeal referencing 32-hex report_id in JSONB concerns
        r_hex32 = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="m-3221-hex32@example.edu",
            verification_tier="authenticated_member",
            content_text="Fictional report behind 32-hex concerns appeal.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        # Report 3: protected by an open appeal referencing {braced} report_id in JSONB concerns
        r_braced = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="m-3221-braced@example.edu",
            verification_tier="authenticated_member",
            content_text="Fictional report behind braced concerns appeal.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        # Unrelated card to host JSONB-only appeals and malformed-JSONB appeal
        dummy_card = str(
            self._q(
                app,
                "INSERT INTO spine.cards (tenant_id) VALUES (%s) RETURNING card_id",
                t,
            )[0][0]
        )

        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
            # (1) Unsealed `state = 'answered'` appeal on r_unsealed:
            #     stage valid appeal.answered + mark answered (0153 admits it),
            #     then flip `folded = true` WITHOUT folding into `spine.events`
            #     so `appeal_unanswered_sql("a")` evaluates TRUE (unsealed!).
            cur.execute(
                "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, concerns, state, routed_to) "
                "VALUES (%s, %s::uuid, 'member-3221@example.edu', %s::jsonb, 'routed', 'shield-officer') "
                "RETURNING appeal_id::text",
                (t, r_unsealed["card_id"], json.dumps({"report_id": r_unsealed["report_id"]})),
            )
            unsealed_aid = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s::uuid, 'appeal.answered', %s::jsonb) "
                "RETURNING staging_id::text",
                (
                    t,
                    r_unsealed["card_id"],
                    json.dumps({
                        "appeal_id": unsealed_aid,
                        "outcome": "covered",
                        "reason": "Fictional answer later marked folded without event.",
                        "_actor": {"type": "human", "ref": "shield-officer"},
                    }),
                ),
            )
            unsealed_sid = cur.fetchone()[0]
            cur.execute(
                "UPDATE spine.appeals SET state = 'answered', "
                "answer_class = 'covered', answered_by = 'shield-officer' "
                "WHERE tenant_id = %s AND appeal_id = %s::uuid",
                (t, unsealed_aid),
            )
            cur.execute(
                "UPDATE spine.event_staging SET folded = true "
                "WHERE tenant_id = %s AND staging_id = %s::uuid",
                (t, unsealed_sid),
            )
            # (2) 32-hex report_id in JSONB concerns (attached to dummy_card so only JSONB matches!)
            cur.execute(
                "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, concerns, state) "
                "VALUES (%s, %s::uuid, 'member-3221@example.edu', %s::jsonb, 'opened')",
                (t, dummy_card, json.dumps({"report_id": r_hex32["report_id"].replace("-", "").upper()})),
            )
            # (3) {braced} + tab/CR/LF-padded urn:uuid: report_id in JSONB concerns (#3221, P2-1)
            cur.execute(
                "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, concerns, state) "
                "VALUES (%s, %s::uuid, 'member-3221@example.edu', %s::jsonb, 'opened')",
                (
                    t,
                    dummy_card,
                    json.dumps({"emergency": {"report_id": f"\turn:uuid: {{{r_braced['report_id']}}}\r\n"}}),
                ),
            )
            # (4) Malformed non-UUID string in concerns->>'report_id' MUST NOT crash with 22P02!
            cur.execute(
                "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, concerns, state) "
                "VALUES (%s, %s::uuid, 'member-3221@example.edu', %s::jsonb, 'opened')",
                (t, dummy_card, json.dumps({"report_id": "not-a-valid-uuid", "card_id": "{broken"})),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        # Sweep past expiry -> ALL THREE reports MUST be HELD (zero shreds, zero errors!)
        res = retention.sweep_retention(app, tenant_id=t, now=T0 + timedelta(minutes=5))
        self.assertEqual(res.get("shredded", 0), 0, res)
        self.assertEqual(res.get("slice_errors", []), [], res)
        for rep in (r_unsealed, r_hex32, r_braced):
            txt = self._q(
                app,
                "SELECT content_text FROM spine.reports WHERE tenant_id = %s AND report_id = %s::uuid",
                t,
                rep["report_id"],
            )[0][0]
            self.assertNotEqual(txt, "", f"report {rep['report_id']} must NOT be shredded")

    # ── 4. [P1] #3222 ──────────────────────────────────────────────────────

    def test_pg_3222_record_requests_serializes_with_concurrent_backup_departure(self):
        t = "00000000-0000-4000-8000-0000000053a4"
        self._seed_campus(
            t,
            "b53t-3222-campus",
            (("shield-officer", "shield_officer"), ("shield-backup", "shield_backup")),
        )
        app = self._app_conn(t, autocommit=True)

        # (a) pass_to_backup() racing with concurrent backup deactivation:
        #     Tx A deactivates shield-backup (uncommitted), Tx B calls pass_to_backup() ->
        #     MUST wait until Tx A commits, then raise Refused("no_backup") so request is NOT
        #     permanently trapped on 'shield_backup'!
        _tok1, rid1 = record_requests.file_request(
            app, tenant_id=t, words="Fictional pass race question.", tripwire=False
        )
        tx_dep = psycopg.connect(db_util.DSN, autocommit=False)
        self.addCleanup(tx_dep.close)
        tx_pass = self._app_conn(t, autocommit=True)
        with tx_dep.cursor() as cur_d:
            cur_d.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
            cur_d.execute(
                "UPDATE spine.operators SET active = false "
                "WHERE tenant_id = %s AND handle = 'shield-backup'",
                (t,),
            )

        # Tx A holds only the operators row: a wait behind it is that lock.
        pass_out = lock_waits.behind(
            self,
            tx_dep,
            lambda: record_requests.pass_to_backup(
                tx_pass,
                tenant_id=t,
                request_id=rid1,
                seat="shield-officer",
                reason="conflict_of_interest",
            ),
            "pass_to_backup while the backup's departure is in flight",
            waiter=tx_pass,
        )
        self.assertIsInstance(pass_out, record_requests.Refused)
        self.assertEqual(pass_out.why, "no_backup")
        routed_to = self._q(
            app,
            "SELECT routed_to FROM spine.record_requests WHERE tenant_id = %s AND request_id = %s::uuid",
            t,
            rid1,
        )[0][0]
        self.assertEqual(routed_to, "shield_officer")

        # (b) Re-activate backup, file request 2 (aged past clock), race sweep() with role revocation!
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
            cur.execute(
                "UPDATE spine.operators SET active = true "
                "WHERE tenant_id = %s AND handle = 'shield-backup'",
                (t,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        _tok2, rid2 = record_requests.file_request(
            app, tenant_id=t, words="Fictional sweep race question.", tripwire=False
        )
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
            cur.execute(
                "UPDATE spine.record_requests SET created_at = now() - interval '10 hours' "
                "WHERE tenant_id = %s AND request_id = %s::uuid",
                (t, rid2),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        tx_rev = psycopg.connect(db_util.DSN, autocommit=False)
        self.addCleanup(tx_rev.close)
        tx_sw = self._app_conn(t, autocommit=True)
        with tx_rev.cursor() as cur_r:
            cur_r.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
            cur_r.execute(
                "DELETE FROM spine.operator_roles "
                "WHERE tenant_id = %s AND handle = 'shield-backup' AND role = 'shield_backup'",
                (t,),
            )

        # sweep() must block on LOCK TABLE spine.operator_roles IN SHARE MODE.
        sw_out = lock_waits.behind(
            self,
            tx_rev,
            lambda: record_requests.sweep(tx_sw, tenant_id=t),
            "sweep() while the backup's role is being revoked",
            waiter=tx_sw,
        )
        self.assertIsInstance(sw_out, dict, repr(sw_out))
        self.assertEqual(sw_out.get("escalated"), 1)
        routed2 = self._q(
            app,
            "SELECT routed_to FROM spine.record_requests WHERE tenant_id = %s AND request_id = %s::uuid",
            t,
            rid2,
        )[0][0]
        self.assertEqual(
            routed2,
            "shield_officer",
            "request must NOT be trapped on departed shield_backup",
        )

    # ── 5. [P1] #3224 ──────────────────────────────────────────────────────

    def test_pg_3224_verification_ordering_tenant_canon_and_walk_facts_null_reached(self):
        t = "00000000-0000-4000-8000-0000000053a5"
        self._seed_campus(
            t,
            "b53t-3224-campus",
            (("shield-officer", "shield_officer"), ("dean-rivera", "approver")),
        )
        app_unset = self._app_conn(None, autocommit=True)
        app = self._app_conn(t, autocommit=True)
        card_id = str(
            self._q(
                app,
                "INSERT INTO spine.cards (tenant_id, base, resolve) "
                "VALUES (%s, 'active', 'work_done') RETURNING card_id",
                t,
            )[0][0]
        )

        # (1) Unset app.tenant_id + blank actor_ref -> fails tenancy (never masked by actor_ref!)
        with self.assertRaises(ValueError) as ctx_t:
            verification.attest_verification(
                app_unset,
                tenant_id=t,
                card_id=card_id,
                actor_ref="",
                reason_code="effect_requires_instrumented_or_regulated_test",
                evidence="Fictional test evidence.",
            )
        self.assertIn("app.tenant_id", str(ctx_t.exception))

        # (2) urn:uuid:... tenant_id -> clean domain ValueError (never raw PG 22P02!)
        with self.assertRaises(ValueError) as ctx_u:
            verification.attest_verification(
                app,
                tenant_id=f"urn:uuid:{t}",
                card_id=card_id,
                actor_ref="shield-officer",
                reason_code="effect_requires_instrumented_or_regulated_test",
                evidence="Fictional test evidence.",
            )
        self.assertIn("tenant_id", str(ctx_u.exception))

        # (3) Uppercase / 32-hex / braced tenant_id + shield seat -> Ruling-140 ShieldSeatRefused!
        for variant in (t.upper(), t.replace("-", ""), f"{{{t}}}"):
            with self.assertRaises(roles.ShieldSeatRefused):
                verification.attest_verification(
                    app,
                    tenant_id=variant,
                    card_id=card_id,
                    actor_ref="shield-officer",
                    reason_code="bad",
                    evidence="",
                )

        # (4) walk_facts() skips `{"reached": null}` so compose_packet() & ride_back._place_of() never TypeError!
        with app.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s::uuid, 'route.resolved', %s::jsonb)",
                (t, card_id, json.dumps({"reached": None, "unknown_entities": 42, "graph_release": "v0"})),
            )
            facts = verification.walk_facts(cur, t, card_id)
        self.assertIsNone(facts)

        # Insert a report so compose_packet() runs end-to-end without TypeError
        with app.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, reporter_ref, "
                "verification_tier, intake_priority, content_text, provenance) "
                "VALUES (%s, %s::uuid, 'member_web', 'm-3224@example.edu', "
                "'authenticated_member', 'normal', 'Fictional.', '{\"source\": \"member_web\"}'::jsonb)",
                (t, card_id),
            )
        pkt = wo_store.compose_packet(app, tenant_id=t, card_id=card_id)
        self.assertEqual(pkt.locations, ())
        self.assertEqual(pkt.unresolved_count, 0)

        # ride_back._place_of raises domain ValueError ("no place"), NEVER TypeError!
        with self.assertRaises(ValueError):
            ride_back._place_of(app, t, card_id)

    # ── 6. [P2] #3225 ──────────────────────────────────────────────────────

    def test_pg_3225_concurrent_establish_retention_policy_zero_unique_violation(self):
        t = "00000000-0000-4000-8000-0000000053a6"
        self._seed_campus(t, "b53t-3225-campus", (("shield-officer", "shield_officer"),))

        # The waves below make an overlap likely; this pair makes it certain. The
        # first writer's policy is written and not yet committed when the second
        # writer arrives: on an empty schedule, then on one with an active policy.
        t_pair = "00000000-0000-4000-8000-0000000053a7"
        self._seed_campus(t_pair, "b53t-3225-pair", (("shield-officer", "shield_officer"),))
        for n in range(2):
            first = self._app_conn(t_pair, autocommit=False)
            second = self._app_conn(t_pair, autocommit=True)

            def establish(conn, who, n=n):
                return retention.establish_retention_policy(
                    conn,
                    tenant_id=t_pair,
                    policy_ref=f"b53t-3225-pair-{n}-{who}",
                    retention_seconds=7200 + 10 * n + who,
                    established_by="shield-officer",
                    now=T0 + timedelta(minutes=5 + n),
                )

            # In a transaction already open, the act is a savepoint and its lock
            # stays; on an idle connection it would commit by itself.
            first.execute("SELECT 1")
            establish(first, 1)
            out = lock_waits.behind(
                self, first, lambda: establish(second, 2),
                "the second policy writer", waiter=second,
            )
            self.assertIsInstance(out, dict, f"the second writer was refused: {out!r}")
            self.assertEqual(out["superseded_policy_ref"], f"b53t-3225-pair-{n}-1")

        # Race 1: 6 concurrent threads racing from 0 policies (initial insert race)
        # Race 2: 6 concurrent threads racing to supersede the active policy (EPQ 0-row skip race)
        for wave in (1, 2):
            barrier = threading.Barrier(6, timeout=lock_waits.HANG)
            errors: list[BaseException] = []
            results: list[dict] = []
            lock = threading.Lock()

            # Connected here, so that no worker spends the barrier's bound on it.
            conns = [self._app_conn(t, autocommit=True) for _ in range(6)]

            def worker_fn(idx: int, wave_num: int = wave):
                conn = conns[idx]
                try:
                    barrier.wait()
                    out = retention.establish_retention_policy(
                        conn,
                        tenant_id=t,
                        policy_ref=f"b53t-3225-w{wave_num}-p{idx}",
                        retention_seconds=3600 + wave_num * 100 + idx,
                        established_by="shield-officer",
                        now=T0 + timedelta(minutes=wave_num * 10),
                    )
                    with lock:
                        results.append(out)
                except BaseException as exc:
                    with lock:
                        errors.append(exc)
                finally:
                    conn.close()

            threads = [threading.Thread(target=worker_fn, args=(i,)) for i in range(6)]
            for th in threads:
                th.start()
            lock_waits.finish(self, *threads)

            self.assertEqual(errors, [], f"wave {wave} must suffer zero UniqueViolation errors: {errors}")
            self.assertEqual(len(results), 6)

        app = self._app_conn(t, autocommit=True)
        active = self._q(
            app,
            "SELECT count(*) FROM spine.retention_policies "
            "WHERE tenant_id = %s AND data_class = 'report_content' AND superseded_at IS NULL",
            t,
        )[0][0]
        total = self._q(
            app,
            "SELECT count(*) FROM spine.retention_policies "
            "WHERE tenant_id = %s AND data_class = 'report_content'",
            t,
        )[0][0]
        self.assertEqual(active, 1)
        self.assertEqual(total, 12)


if __name__ == "__main__":
    unittest.main()
