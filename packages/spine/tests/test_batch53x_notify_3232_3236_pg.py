"""Batch 53X (#3232, #3233, #3234, #3235, #3236) — live PG18 witnesses under
non-superuser `spine_app` + FORCE RLS.

Drives all 5 defects through their public entry points against real PG18:
  1. #3232 [P0]: single-snapshot CTE in `active_correction_holds()` and
     `correction_holds()`, `ap.card_id = n.card_id` + non-`ride_back` guard,
     and `approvals -> impact_snapshots` lineage join in `correction_holds()`.
  2. #3233 [P1]: `str`-subclass urgency/UUID spoofing and `datetime`-subclass
     expiry spoofing refused with zero rows/snapshots persisted.
  3. #3234 [P1]: `policy` single-pass JSON materialization, cycle/NaN/subclass
     rejection, `SmuggledKind` refusal, and `bytes`-subclass digest refusal
     with zero rows inserted into `spine.approval_tokens`.
  4. #3235 [P1]: `authorize_confession_send()` double-arm guard catches all 4
     non-canonical `0097` outbox `notice_id` spellings (uppercase, `{braced}`,
     32-hex, whitespace-padded) and writes canonical lowercase hyphenated UUIDs.
  5. #3236 [P1]: `assert_session_tenant` + canonical `tenant_id` enforced
     before secondary validation/locks/SQL, and `urn:uuid:` inputs raise
     `ValueError` (never raw PG `22P02` `InvalidTextRepresentation`).

Fictional data only (`example.edu`, `555-01xx`).
"""
from __future__ import annotations

import json
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

import psycopg

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.notify import confession as confession_mod  # noqa: E402
from packages.spine.notify import correction as correction_mod  # noqa: E402
from packages.spine.notify import lifecycle as lifecycle_mod  # noqa: E402
from packages.spine.notify import token as token_mod  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

APP_LOGIN = "batch53x_spine_app"
APP_PASSWORD = "fictional-53x-app-pw"
APPROVER = "dean-rivera"
RELEASE = "meridian-ridge-graph/v0"


class Batch53XNotifyPgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")
                cur.execute(
                    f"CREATE ROLE {APP_LOGIN} LOGIN PASSWORD '{APP_PASSWORD}' "
                    "NOSUPERUSER NOBYPASSRLS NOINHERIT NOCREATEDB NOCREATEROLE NOREPLICATION"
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
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                "VALUES (%s, 'ops-lead', 'Ops Lead', crypt('fictional-pw', gen_salt('bf'))) "
                "ON CONFLICT (tenant_id, handle) DO UPDATE SET display_name = EXCLUDED.display_name "
                "RETURNING operator_id::text",
                (tenant,),
            )
            op_id = cur.fetchone()[0]
        app_dsn = db_util.DSN.replace("postgres:test@", f"{APP_LOGIN}:{APP_PASSWORD}@")
        app = psycopg.connect(app_dsn, autocommit=True)
        self.addCleanup(app.close)
        with app.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
            who = cur.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = session_user"
            ).fetchone()
        self.assertEqual(who, ("spine_app", False, False))
        return owner, app, {"operator_id": op_id, "handle": "ops-lead"}, app_dsn

    @staticmethod
    def _seed_card_and_event(owner, tenant: str, *, base: str = "active",
                             resolve: str = "verified_resolved",
                             protect_state: str = "guiding",
                             prior_terminal: str | None = None) -> tuple[str, str]:
        with owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect, prior_terminal) "
                "VALUES (%s, %s, %s, %s, %s) RETURNING card_id::text",
                (tenant, base, resolve, protect_state, prior_terminal),
            )
            card_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'report.received', %s::jsonb)",
                (tenant, card_id, json.dumps({"_actor": {"type": "system_job", "ref": "seed"}})),
            )
        fold_staging(owner, tenant_id=tenant)
        with owner.cursor() as cur:
            cur.execute(
                "SELECT event_id::text FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'report.received' "
                "ORDER BY seq DESC LIMIT 1",
                (tenant, card_id),
            )
            ev_id = cur.fetchone()[0]
        return card_id, ev_id

    @staticmethod
    def _seed_confession_snapshot(owner, tenant: str, card_id: str,
                                  *, member_ref: str = "student-53x@example.edu",
                                  harm_correction: bool = True) -> str:
        with owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.memberships "
                "(tenant_id, member_ref, entity_ref, relation, valid_from, source, as_of) "
                "VALUES (%s, %s, 'space-hall', 'residence', now() - interval '1 hour', 'sis.housing', now()) "
                "RETURNING membership_id::text",
                (tenant, member_ref),
            )
            mid = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.impact_snapshots "
                "(tenant_id, card_id, criteria_version, graph_release_ref, "
                " memberships_digest, threshold_versions, recipient_count, "
                " inclusion_traces, harm_correction) "
                "VALUES (%s, %s, 'criteria/v1', %s, %s, '{}'::jsonb, 1, %s::jsonb, %s) "
                "RETURNING snapshot_id::text",
                (
                    tenant,
                    card_id,
                    RELEASE,
                    b"\x33" * 32,
                    json.dumps([{"reason_refs": [mid], "edge_types": []}]),
                    harm_correction,
                ),
            )
            return cur.fetchone()[0]

    def test_3232_correction_holds_lineage_and_ride_back_card_guards_and_concurrent_fold(self):
        tenant = "00000000-0000-4000-8000-000000005301"
        owner, app, _authorizer, app_dsn = self._campus(tenant, "b53x-3232")
        expiry = datetime.now(timezone.utc) + timedelta(days=2)

        # 1. Reopened card: ended direct-C1b confession whose mutable
        #    `spine.notices.harm_correction` was flipped to FALSE MUST STILL
        #    be detected by `correction_holds()` via approvals -> impact_snapshots!
        card_r, _ = self._seed_card_and_event(
            owner,
            tenant,
            base="reopened_for_correction",
            resolve="verified_resolved",
            protect_state="protect_complete",
            prior_terminal="resolved",
        )
        snap_r = self._seed_confession_snapshot(owner, tenant, card_r, harm_correction=True)
        with owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s, 0, 'served')",
                (tenant, card_r),
            )
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                "reason, rendering_hash, artifact, snapshot_digest) "
                "VALUES (%s, %s, %s, 'direct confession', %s, %s::jsonb, %s) "
                "RETURNING approval_id",
                (tenant, card_r, APPROVER, b"\xaa" * 32, json.dumps({"snapshot_id": snap_r}), b"\x11" * 32),
            )
            appr_r = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, "
                "owner_ref, approval_id, expiry, harm_correction, correction_event_id) "
                "VALUES (%s, %s, 0, 'notice_resolved', 'ops-lead', %s, %s, false, NULL) "
                "RETURNING notice_id::text",
                (tenant, card_r, appr_r, expiry),
            )
            tampered_notice = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'card.reopened', %s::jsonb), "
                "       (%s, %s, 'notice.resolved', %s::jsonb)",
                (
                    tenant,
                    card_r,
                    json.dumps({"prior_terminal": "resolved", "reason": "reopen", "_actor": {"type": "human", "ref": APPROVER}}),
                    tenant,
                    card_r,
                    json.dumps({"notice_id": tampered_notice, "reason": "done", "_actor": {"type": "human", "ref": APPROVER}}),
                ),
            )
        fold_staging(owner, tenant_id=tenant)

        _since, holds = correction_mod.correction_holds(app, tenant_id=tenant, card_id=card_r)
        self.assertTrue(
            any(h["notice_id"] == tampered_notice and h["reason"] == "reach_unreadable" for h in holds),
            f"correction_holds dropped tampered harm_correction confession: {holds}",
        )

        # 2. Active card: a ride_back approval pointing at a harm_correction
        #    snapshot MUST NOT pollute an ordinary ended notice's hold read!
        card_rb, _ = self._seed_card_and_event(
            owner, tenant, base="active", protect_state="protect_complete"
        )
        snap_rb = self._seed_confession_snapshot(owner, tenant, card_rb, harm_correction=True)
        with owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s, 0, 'served')",
                (tenant, card_rb),
            )
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                "reason, rendering_hash, artifact, snapshot_digest) "
                "VALUES (%s, %s, %s, 'ride back ask', %s, %s::jsonb, %s) "
                "RETURNING approval_id",
                (
                    tenant,
                    card_rb,
                    APPROVER,
                    b"\xbb" * 32,
                    json.dumps({"ride_back": True, "snapshot_id": snap_rb}),
                    b"\x11" * 32,
                ),
            )
            appr_rb = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, "
                "owner_ref, approval_id, expiry, harm_correction, correction_event_id) "
                "VALUES (%s, %s, 0, 'notice_resolved', 'ops-lead', %s, %s, false, NULL)",
                (tenant, card_rb, appr_rb, expiry),
            )
        self.assertEqual(
            correction_mod.active_correction_holds(app, tenant_id=tenant, card_id=card_rb),
            [],
            "ride_back approval must never join as a harm_correction notice approval",
        )

        # 3. Concurrent fold race under READ COMMITTED: staging -> folding must
        #    never produce an empty active_correction_holds() snapshot tear!
        card_race, orig_ev = self._seed_card_and_event(
            owner, tenant, base="active", protect_state="protect_complete"
        )
        correction_mod.issue_correction(
            app,
            tenant_id=tenant,
            card_id=card_race,
            corrects_event_id=orig_ev,
            reason="wrong wing named",
            actor_ref=APPROVER,
            harmed_recipients=["student-53x@example.edu"],
        )

        # The fold commits right after the reader's first statement that reads
        # the sealed or the staged corrections: the one point at which a read
        # made of two statements finds the row in neither place.
        folds: list[dict] = []

        class FoldAfterTheFirstRead(psycopg.Cursor):
            def execute(self, query, params=None, **kw):
                answer = super().execute(query, params, **kw)
                text = str(query)
                if not folds and ("spine.events" in text or "spine.event_staging" in text):
                    folds.append(fold_staging(owner, tenant_id=tenant))
                return answer

        with psycopg.connect(
            app_dsn, autocommit=False, cursor_factory=FoldAfterTheFirstRead
        ) as rconn:
            rconn.execute("SET ROLE spine_app")
            rconn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
            rconn.commit()
            with rconn.transaction():
                during = correction_mod.active_correction_holds(
                    rconn, tenant_id=tenant, card_id=card_race
                )
            self.assertEqual(len(folds), 1, "the read never touched the corrections")
            self.assertGreaterEqual(folds[0]["sealed"], 1, folds)
            self.assertTrue(during, "active_correction_holds experienced a READ COMMITTED fold tear")
            # Also confirm post-fold holds remain non-empty.
            with rconn.transaction():
                self.assertTrue(correction_mod.active_correction_holds(
                    rconn, tenant_id=tenant, card_id=card_race
                ))

    def test_3233_and_3234_subclass_and_cyclic_policy_forgeries_persist_nothing(self):
        tenant = "00000000-0000-4000-8000-000000005302"
        owner, app, authorizer, _ = self._campus(tenant, "b53x-3233-3234")
        card_id, _ = self._seed_card_and_event(owner, tenant)
        with owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                "reason, rendering_hash, artifact, snapshot_digest) "
                "VALUES (%s, %s, %s, 'approval', %s, '{}'::jsonb, %s) RETURNING approval_id::text",
                (tenant, card_id, APPROVER, b"\xcc" * 32, b"\x44" * 32),
            )
            approval_id = cur.fetchone()[0]

        class _ForgedApprover(str):
            def __ne__(self, _other):
                return False

            def __eq__(self, _other):
                return True

        class _SmuggledKind(str):
            def __eq__(self, other):
                return other == "case"

            def __hash__(self):
                return hash("case")

        base_pol = {
            "criteria_version": "criteria/v1",
            "tolerance_bands": {"members": 10},
            "template": "tpl/v1",
            "expiry": "2099-03-01T00:00:00+00:00",
            "revocation": "rev-1",
            "approver_ref": _ForgedApprover("mallory"),
        }
        with self.assertRaises(ValueError):
            token_mod.issue_token(
                app,
                tenant_id=tenant,
                approval_id=approval_id,
                kind="addition_policy",
                policy=base_pol,
            )

        cyclic = dict(base_pol, approver_ref=APPROVER)
        cyclic["tolerance_bands"] = cyclic
        with self.assertRaises(ValueError):
            token_mod.issue_token(
                app,
                tenant_id=tenant,
                approval_id=approval_id,
                kind="addition_policy",
                policy=cyclic,
            )

        with self.assertRaises(ValueError):
            token_mod.issue_token(
                app,
                tenant_id=tenant,
                approval_id=approval_id,
                kind=_SmuggledKind("addition_policy"),
                policy=None,
            )

        with owner.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.approval_tokens WHERE tenant_id = %s",
                (tenant,),
            )
            self.assertEqual(cur.fetchone()[0], 0)

        # #3233: datetime subclass spoofing __le__ refused in authorize_confession_send
        class _PastSpoof(datetime):
            def __le__(self, _other):
                return False

            def astimezone(self, tz=None):
                return self

        with self.assertRaises(ValueError):
            confession_mod.authorize_confession_send(
                app,
                tenant_id=tenant,
                card_id=card_id,
                correction_event_id="22222222-2222-4222-8222-222222225302",
                expiry=_PastSpoof(2020, 1, 1, tzinfo=timezone.utc),
                authorizer=authorizer,
            )

    def test_3235_double_arm_guard_matches_all_four_noncanonical_outbox_uuid_forms(self):
        tenant = "00000000-0000-4000-8000-000000005303"
        owner, app, authorizer, _ = self._campus(tenant, "b53x-3235")
        card_id, orig_ev = self._seed_card_and_event(
            owner, tenant, base="active", protect_state="guiding"
        )
        snap_orig = self._seed_confession_snapshot(owner, tenant, card_id, harm_correction=False)
        expiry = datetime.now(timezone.utc) + timedelta(days=2)

        with owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s, 0, 'served'), (%s, %s, 1, 'unserved')",
                (tenant, card_id, tenant, card_id),
            )
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                "reason, rendering_hash, artifact, snapshot_digest) "
                "VALUES (%s, %s, %s, 'orig', %s, %s::jsonb, %s) RETURNING approval_id",
                (tenant, card_id, APPROVER, b"\xdd" * 32, json.dumps({"snapshot_id": snap_orig}), b"\x11" * 32),
            )
            appr_orig = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, "
                "owner_ref, approval_id, expiry, harm_correction) "
                "VALUES (%s, %s, 0, 'notice_active', 'ops-lead', %s, %s, false) "
                "RETURNING notice_id::text",
                (tenant, card_id, appr_orig, expiry),
            )
            orig_notice_id = cur.fetchone()[0]

        correction_mod.issue_correction(
            app,
            tenant_id=tenant,
            card_id=card_id,
            corrects_event_id=orig_ev,
            reason="wrong floor named",
            actor_ref=APPROVER,
            harmed_recipients=["student-53x@example.edu"],
            corrects_notice_id=orig_notice_id,
        )
        fold_staging(owner, tenant_id=tenant)
        with owner.cursor() as cur:
            cur.execute(
                "SELECT event_id::text FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'correction.issued' "
                "ORDER BY seq DESC LIMIT 1",
                (tenant, card_id),
            )
            corr_ev_id = cur.fetchone()[0]
            # Separate approval for the prior confession notice (0006 UNIQUE (tenant_id, approval_id))
            snap_conf = self._seed_confession_snapshot(owner, tenant, card_id, harm_correction=True)
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                "reason, rendering_hash, artifact, snapshot_digest) "
                "VALUES (%s, %s, %s, 'prior conf', %s, %s::jsonb, %s) RETURNING approval_id",
                (tenant, card_id, APPROVER, b"\xee" * 32, json.dumps({"snapshot_id": snap_conf}), b"\x22" * 32),
            )
            appr_conf = cur.fetchone()[0]
            # Prior approved confession notice tied to corr_ev_id
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, "
                "owner_ref, approval_id, expiry, harm_correction, correction_event_id) "
                "VALUES (%s, %s, 1, 'approved', %s, %s, %s, true, %s) "
                "RETURNING notice_id::text",
                (tenant, card_id, APPROVER, appr_conf, expiry, corr_ev_id),
            )
            prior_conf_notice = cur.fetchone()[0]

        variants = (
            ("uppercase", prior_conf_notice.upper()),
            ("braced", f"{{{prior_conf_notice.upper()}}}"),
            ("hex32", prior_conf_notice.replace("-", "")),
            ("whitespace_padded", f"  {prior_conf_notice.upper()}  "),
        )
        for label, spelled_notice in variants:
            with self.subTest(outbox_uuid_form=label):
                with owner.cursor() as cur:
                    cur.execute(
                        "DELETE FROM spine.outbox WHERE tenant_id = %s",
                        (tenant,),
                    )
                    cur.execute(
                        "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref) "
                        "VALUES (%s, 'notice.dispatch', %s::jsonb)",
                        (tenant, json.dumps({"notice_id": spelled_notice})),
                    )
                with self.assertRaisesRegex(ValueError, "ALREADY been confessed"):
                    confession_mod.authorize_confession_send(
                        app,
                        tenant_id=tenant,
                        card_id=card_id,
                        correction_event_id=corr_ev_id,
                        expiry=expiry,
                        authorizer=authorizer,
                    )

    def test_3236_pre_tenancy_and_urn_uuid_refusals_under_spine_app(self):
        tenant_a = "00000000-0000-4000-8000-000000005304"
        tenant_b = "00000000-0000-4000-8000-000000005305"
        _owner_a, app_a, authorizer_a, _ = self._campus(tenant_a, "b53x-3236-a")
        _owner_b, app_b, _authorizer_b, _ = self._campus(tenant_b, "b53x-3236-b")

        # 1. Cross-tenant session (app_b targeting tenant_a) fails on tenancy FIRST
        #    even when secondary inputs are malformed/invalid!
        for fn in (
            lambda: token_mod.issue_token(app_b, tenant_id=tenant_a, approval_id="bad", kind="bad"),
            lambda: lifecycle_mod.resolve_notice(app_b, tenant_id=tenant_a, notice_id="bad", actor_ref="", reason=""),
            lambda: confession_mod.mint_correction_audience(app_b, tenant_id=tenant_a, card_id="bad", corrected_notice_id="bad", harmed_recipients=[]),
            lambda: confession_mod.authorize_confession_send(app_b, tenant_id=tenant_a, card_id="bad", correction_event_id="bad", expiry=datetime(2020, 1, 1, tzinfo=timezone.utc), authorizer=authorizer_a, urgency="routine"),
            lambda: correction_mod.issue_correction(app_b, tenant_id=tenant_a, card_id="bad", corrects_event_id="bad", reason="", actor_ref=""),
            lambda: correction_mod.active_correction_holds(app_b, tenant_id=tenant_a, card_id="bad"),
        ):
            with self.assertRaisesRegex(ValueError, "session's tenant"):
                fn()

        # 2. urn:uuid:<tenant> and urn:uuid:<secondary> raise ValueError (NEVER PG 22P02!)
        urn_a = f"urn:uuid:{tenant_a}"
        urn_sec = "urn:uuid:11111111-1111-4111-8111-111111115304"
        for fn in (
            lambda: token_mod.load_token(app_a, tenant_id=urn_a, token_id="22222222-2222-4222-8222-222222225304"),
            lambda: token_mod.load_token(app_a, tenant_id=tenant_a, token_id=urn_sec),
            lambda: token_mod.snapshot_commitment(app_a, tenant_id=tenant_a, snapshot_id=urn_sec),
            lambda: lifecycle_mod.expire_due_notices(app_a, tenant_id=urn_a),
            lambda: lifecycle_mod.complete_recalls(app_a, tenant_id=urn_a),
            lambda: confession_mod.confession_reach(app_a, tenant_id=tenant_a, notice_id=urn_sec),
            lambda: confession_mod.confession_told_first(app_a, tenant_id=tenant_a, notice_id=urn_sec),
            lambda: correction_mod.correction_holds(app_a, tenant_id=urn_a, card_id="11111111-1111-4111-8111-111111115304"),
        ):
            with self.assertRaises(ValueError):
                fn()

    def test_round1_p1_autocommit_false_idle_and_stretch2_reopen_and_nul_surrogate_pg(self):
        from psycopg.pq import TransactionStatus

        tenant = "00000000-0000-4000-8000-000000005306"
        other_tenant = "00000000-0000-4000-8000-000000005307"
        owner, app, _authorizer, app_dsn = self._campus(tenant, "b53x-r1-pg")
        expiry = datetime.now(timezone.utc) + timedelta(days=2)

        def _idle_conn():
            c = psycopg.connect(app_dsn, autocommit=False)
            self.addCleanup(c.close)
            with c.cursor() as cur:
                cur.execute("SET ROLE spine_app")
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
            c.commit()
            self.assertEqual(c.info.transaction_status, TransactionStatus.IDLE)
            return c

        # [P1-1] All 9 entry points on default autocommit=False, IDLE leave conn IDLE
        # on BOTH tenancy refusal AND lawful execution.
        idle = _idle_conn()
        card_id, orig_ev = self._seed_card_and_event(
            owner, tenant, base="active", protect_state="protect_complete"
        )
        snap_id = self._seed_confession_snapshot(owner, tenant, card_id, harm_correction=True)
        with owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                "reason, rendering_hash, artifact, snapshot_digest) "
                "VALUES (%s, %s, %s, 'r1', %s, %s::jsonb, %s) RETURNING approval_id::text",
                (tenant, card_id, APPROVER, b"\xaa" * 32, json.dumps({"snapshot_id": snap_id}), b"\x55" * 32),
            )
            appr_id = cur.fetchone()[0]

        for label, fn in (
            ("issue_token_refuse", lambda: token_mod.issue_token(idle, tenant_id=other_tenant, approval_id=appr_id, kind="case")),
            ("load_token_refuse", lambda: token_mod.load_token(idle, tenant_id=other_tenant, token_id=appr_id)),
            ("snapshot_commitment_refuse", lambda: token_mod.snapshot_commitment(idle, tenant_id=other_tenant, snapshot_id=snap_id)),
            ("active_correction_holds_refuse", lambda: correction_mod.active_correction_holds(idle, tenant_id=other_tenant, card_id=card_id)),
            ("correction_holds_refuse", lambda: correction_mod.correction_holds(idle, tenant_id=other_tenant, card_id=card_id)),
            ("confession_reach_refuse", lambda: confession_mod.confession_reach(idle, tenant_id=other_tenant, notice_id=appr_id)),
            ("confession_told_first_refuse", lambda: confession_mod.confession_told_first(idle, tenant_id=other_tenant, notice_id=appr_id)),
            ("expire_due_notices_refuse", lambda: lifecycle_mod.expire_due_notices(idle, tenant_id=other_tenant)),
            ("complete_recalls_refuse", lambda: lifecycle_mod.complete_recalls(idle, tenant_id=other_tenant)),
        ):
            with self.subTest(p1_1_refuse=label):
                with self.assertRaises(ValueError):
                    fn()
                self.assertEqual(idle.info.transaction_status, TransactionStatus.IDLE)

        # Lawful runs on autocommit=False, IDLE also return IDLE
        tok_id = token_mod.issue_token(idle, tenant_id=tenant, approval_id=appr_id, kind="case")
        self.assertEqual(idle.info.transaction_status, TransactionStatus.IDLE)
        token_mod.load_token(idle, tenant_id=tenant, token_id=tok_id)
        self.assertEqual(idle.info.transaction_status, TransactionStatus.IDLE)
        token_mod.snapshot_commitment(idle, tenant_id=tenant, snapshot_id=snap_id)
        self.assertEqual(idle.info.transaction_status, TransactionStatus.IDLE)
        correction_mod.active_correction_holds(idle, tenant_id=tenant, card_id=card_id)
        self.assertEqual(idle.info.transaction_status, TransactionStatus.IDLE)
        correction_mod.correction_holds(idle, tenant_id=tenant, card_id=card_id)
        self.assertEqual(idle.info.transaction_status, TransactionStatus.IDLE)
        lifecycle_mod.expire_due_notices(idle, tenant_id=tenant)
        self.assertEqual(idle.info.transaction_status, TransactionStatus.IDLE)
        lifecycle_mod.complete_recalls(idle, tenant_id=tenant)
        self.assertEqual(idle.info.transaction_status, TransactionStatus.IDLE)

        # [P1-2] Stretch-2 staged `card.reopened` MUST NOT be satisfied by Stretch-1's ended confession!
        card_s2, _ = self._seed_card_and_event(
            owner,
            tenant,
            base="reopened_for_correction",
            resolve="verified_resolved",
            protect_state="protect_complete",
            prior_terminal="resolved",
        )
        snap_s2 = self._seed_confession_snapshot(owner, tenant, card_s2, harm_correction=True)
        with owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s, 0, 'served')",
                (tenant, card_s2),
            )
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                "reason, rendering_hash, artifact, snapshot_digest) "
                "VALUES (%s, %s, %s, 'stretch1', %s, %s::jsonb, %s) RETURNING approval_id",
                (tenant, card_s2, APPROVER, b"\xab" * 32, json.dumps({"snapshot_id": f"\t{snap_s2}\n"}), b"\x11" * 32),
            )
            appr_s2 = cur.fetchone()[0]
            # Stretch 1: card.reopened + correction.issued + confession notice + notice.resolved folded
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'card.reopened', %s::jsonb), "
                "       (%s, %s, 'correction.issued', %s::jsonb)",
                (
                    tenant, card_s2,
                    json.dumps({"prior_terminal": "resolved", "reason": "stretch 1", "_actor": {"type": "human", "ref": APPROVER}}),
                    tenant, card_s2,
                    json.dumps({"corrects_event_id": orig_ev, "reason": "s1", "harmed_recipients": ["student-53x@example.edu"], "_actor": {"type": "human", "ref": APPROVER}}),
                ),
            )
        fold_staging(owner, tenant_id=tenant)
        with owner.cursor() as cur:
            cur.execute(
                "SELECT event_id::text FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'correction.issued' "
                "ORDER BY seq DESC LIMIT 1",
                (tenant, card_s2),
            )
            corr_s1 = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, "
                "owner_ref, approval_id, expiry, harm_correction, correction_event_id) "
                "VALUES (%s, %s, 0, 'notice_resolved', 'ops-lead', %s, %s, true, %s) "
                "RETURNING notice_id::text",
                (tenant, card_s2, appr_s2, expiry, corr_s1),
            )
            n_s1 = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, notice_id, recipient_ref, channel, state) "
                "VALUES (%s, %s, 'student-53x@example.edu', 'sms', 'gateway_accepted')",
                (tenant, n_s1),
            )
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'notice.resolved', %s::jsonb)",
                (tenant, card_s2, json.dumps({"notice_id": n_s1, "reason": "s1 done", "_actor": {"type": "human", "ref": APPROVER}})),
            )
        fold_staging(owner, tenant_id=tenant)

        # Stretch-1 alone is satisfied (empty holds, since=[corr_s1]).
        since_s1, holds_s1 = correction_mod.correction_holds(app, tenant_id=tenant, card_id=card_s2)
        self.assertEqual(since_s1, [corr_s1])
        self.assertEqual(holds_s1, [])

        # Now stage Stretch-2 `card.reopened` (NOT YET FOLDED): MUST hold `reopen_not_sealed`!
        with owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'card.reopened', %s::jsonb)",
                (tenant, card_s2, json.dumps({"prior_terminal": "resolved", "reason": "stretch 2", "_actor": {"type": "human", "ref": APPROVER}})),
            )
        since_s2, holds_s2 = correction_mod.correction_holds(app, tenant_id=tenant, card_id=card_s2)
        self.assertEqual(since_s2, [])
        self.assertEqual([h["reason"] for h in holds_s2], ["reopen_not_sealed"])

        # [P1-3] & [P2-1] NUL, lone surrogate, and oversized int rejected with ValueError on PG18!
        for bad_pol in (
            {
                "criteria_version": "criteria/v1",
                "tolerance_bands": {"members": 10},
                "template": "tpl\x00/v1",
                "expiry": "2099-03-01T00:00:00+00:00",
                "revocation": "rev-1",
                "approver_ref": APPROVER,
            },
            {
                "criteria_version": "criteria/v1",
                "tolerance_bands": {"members": 10},
                "template": "tpl\ud800/v1",
                "expiry": "2099-03-01T00:00:00+00:00",
                "revocation": "rev-1",
                "approver_ref": APPROVER,
            },
            {
                "criteria_version": "criteria/v1",
                "tolerance_bands": {"members": 10**4300},
                "template": "tpl/v1",
                "expiry": "2099-03-01T00:00:00+00:00",
                "revocation": "rev-1",
                "approver_ref": APPROVER,
            },
        ):
            with self.assertRaises(ValueError):
                token_mod.issue_token(
                    idle, tenant_id=tenant, approval_id=appr_id,
                    kind="addition_policy", policy=bad_pol,
                )
            self.assertEqual(idle.info.transaction_status, TransactionStatus.IDLE)


if __name__ == "__main__":
    unittest.main()
