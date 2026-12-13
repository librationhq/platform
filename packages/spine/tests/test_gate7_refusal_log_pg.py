"""Gate 7 — Refusal Log & Hard-Stop in Code (live PostgreSQL 18 witnesses).

Drives `spine.refusal_log`, `packages.spine.refusal`, `packages.spine.intake`,
and `packages.spine.notify.dispatch` against live PG18 under BOTH the runtime
NOBYPASSRLS role (`spine_app`, FORCE RLS) AND the owner role (including
`session_replication_role = replica` for `ENABLE ALWAYS` triggers).

Fictional data only (`@example.edu`, `555-01xx`). Clocks injected explicitly.
"""
from __future__ import annotations

import hashlib
import json
import logging
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.criteria.people import (  # noqa: E402
    Audience,
    NO_DOUBT_EXPANSION_CEILING,
    NO_MAGNITUDE_SEEDS,
    Recipient,
    dedupe,
    seal_assessment,
)
from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.notify import dispatch as dispatch_mod  # noqa: E402
from packages.spine.notify.compose import compose_notice, record_approval  # noqa: E402
from packages.spine.notify.dispatch import (  # noqa: E402
    claim_for_send,
    current_epoch,
    proceed_to_wire,
    verify_hold_epoch,
)
from packages.spine.notify.token import issue_token  # noqa: E402
from packages.spine.refusal import (  # noqa: E402
    RefusalCheckError,
    RefusedUseError,
    assert_not_refused_db,
    assert_tenant_not_refused_db,
    is_refused_db,
    list_refusals_db,
    record_refusal_db,
    refusal_fence_sql,
)
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000000077"
T3 = "00000000-0000-4000-8000-000000000078"
T4 = "00000000-0000-4000-8000-000000000079"
RELEASE = "meridian-ridge-graph/v0"
APPROVER = "dean-rivera"
FIXED_CLOCK = datetime(2026, 12, 7, 12, 0, 0, tzinfo=timezone.utc)


def _app_conn(tenant_id: str | None) -> psycopg.Connection:
    conn = psycopg.connect(db_util.DSN, autocommit=True)
    with conn.cursor() as cur:
        cur.execute("SET ROLE spine_app")
        if tenant_id is not None:
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
            )
    return conn


class Gate7RefusalLogPgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'refusal-campus-two', 'Refusal Campus Two (synthetic)', true), "
                "       (%s, 'refusal-campus-three', 'Refusal Campus Three (synthetic)', true), "
                "       (%s, 'refusal-campus-four', 'Refusal Campus Four (synthetic)', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T2, T3, T4),
            )

    @classmethod
    def tearDownClass(cls):
        cls.owner.close()
        db_util.stop_db()

    def _seed_approved_notice(self, conn, tenant_id: str, prefix: str = "g7"):
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                "RETURNING card_id",
                (tenant_id,),
            )
            card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
                "VALUES (%s, %s, 0)",
                (tenant_id, card),
            )
        recipients = tuple(
            Recipient(
                member_ref=f"{prefix}-{i:02d}",
                entity_ref="space-0",
                entity_path=(("space-0", "contains", "space-0"),),
                relation="residence",
                source="sis.housing",
                as_of=FIXED_CLOCK - timedelta(hours=1),
                membership_ref=hashlib.blake2b(
                    f"{prefix}/{i}".encode(), digest_size=8
                ).hexdigest(),
            )
            for i in range(4)
        )
        seal_assessment(
            conn,
            audience=dedupe(
                Audience(
                    recipients=recipients,
                    tenant_id=tenant_id,
                    card_id=card,
                    release_id=RELEASE,
                    ontology_release="synthetic-campus-ontology/v0",
                    freshness_threshold_seconds=172800,
                    thresholds={
                        "depth_bound": 3,
                        "doubt_expansion": {"doubt": False, "relations": None},
                    },
                )
            ),
            criteria_version="criteria/v1",
            registry_thresholds={
                "magnitude_seeds": NO_MAGNITUDE_SEEDS,
                "doubt_expansion_ceiling": NO_DOUBT_EXPANSION_CEILING,
            },
        )
        notice = compose_notice(
            conn,
            tenant_id=tenant_id,
            card_id=card,
            audience_idx=0,
            owner_ref="ops-lead",
            entities=["bldg-aspen"],
        )
        approval = record_approval(
            conn,
            tenant_id=tenant_id,
            notice_id=notice,
            approver_ref=APPROVER,
            reason="approved for fictional drill",
        )
        issue_token(conn, tenant_id=tenant_id, approval_id=approval, kind="case")
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref) "
                "VALUES (%s, 'notice.dispatch', %s) RETURNING outbox_id",
                (tenant_id, json.dumps({"notice_id": notice})),
            )
            outbox = str(cur.fetchone()[0])
        return card, notice, outbox

    def test_append_only_refuses_update_delete_and_truncate_under_spine_app_and_replica(self):
        app = _app_conn(T2)
        self.addCleanup(app.close)

        rec = record_refusal_db(
            app,
            tenant_id=T2,
            subject_kind="use_case",
            subject_ref="Mass Surveillance",
            reason="Gate 7 permanent refusal of mass surveillance.",
            decided_by="Founder Name",
            decided_at=FIXED_CLOCK,
        )
        self.assertEqual(rec.subject_ref, "mass surveillance")
        rows = list_refusals_db(app, tenant_id=T2)
        self.assertTrue(any(r.refusal_id == rec.refusal_id for r in rows))

        # Under spine_app: UPDATE, DELETE, TRUNCATE all refused!
        for sql in (
            f"UPDATE spine.refusal_log SET reason = 'rewritten' "
            f"WHERE tenant_id = '{T2}' AND refusal_id = '{rec.refusal_id}'",
            f"DELETE FROM spine.refusal_log "
            f"WHERE tenant_id = '{T2}' AND refusal_id = '{rec.refusal_id}'",
            "TRUNCATE spine.refusal_log",
        ):
            with self.subTest(role="spine_app", sql=sql.split()[0]):
                with self.assertRaises(psycopg.errors.Error):
                    with app.cursor() as cur:
                        cur.execute(sql)

        # Under owner AND under session_replication_role = replica (ENABLE ALWAYS):
        for replica in (False, True):
            for op, sql in (
                ("UPDATE", f"UPDATE spine.refusal_log SET reason = 'x' WHERE tenant_id = '{T2}'"),
                ("DELETE", f"DELETE FROM spine.refusal_log WHERE tenant_id = '{T2}'"),
                ("TRUNCATE", "TRUNCATE spine.refusal_log CASCADE"),
            ):
                with self.subTest(role="owner", replica=replica, op=op):
                    with psycopg.connect(db_util.DSN) as c:
                        with c.cursor() as cur:
                            cur.execute(
                                "SELECT set_config('app.tenant_id', %s, false)", (T2,)
                            )
                            if replica:
                                cur.execute("SET session_replication_role = replica")
                            with self.assertRaises(psycopg.errors.Error) as caught:
                                cur.execute(sql)
                            self.assertIn(
                                "a_refusal_record_is_kept", str(caught.exception)
                            )
                        c.rollback()

    def test_rls_isolation_and_fail_closed_session_context_under_spine_app(self):
        app2 = _app_conn(T2)
        app_unset = _app_conn(None)
        self.addCleanup(app2.close)
        self.addCleanup(app_unset.close)

        rec = record_refusal_db(
            app2,
            tenant_id=T2,
            subject_kind="domain",
            subject_ref="prohibited.example.edu",
            reason="Domain refused under Gate 7.",
            decided_by="Founder Name",
            decided_at=FIXED_CLOCK,
        )
        # T2 sees its refusal and blocks variants
        self.assertTrue(
            is_refused_db(
                app2,
                tenant_id=T2,
                subject_kind="domain",
                subject_ref="PROHIBITED.EXAMPLE.EDU.",
            )
        )
        with self.assertRaises(RefusedUseError) as caught:
            assert_not_refused_db(
                app2,
                tenant_id=T2,
                subject_kind="domain",
                subject_ref="PROHIBITED.EXAMPLE.EDU",
            )
        self.assertEqual(caught.exception.refusal_id, rec.refusal_id)

        # T3 (isolated under FORCE RLS) sees none of T2's rows and cannot write into T2
        app4 = _app_conn(T4)
        self.addCleanup(app4.close)
        self.assertFalse(
            is_refused_db(
                app4,
                tenant_id=T4,
                subject_kind="domain",
                subject_ref="prohibited.example.edu",
            )
        )
        with self.assertRaises(psycopg.errors.InsufficientPrivilege) as caught_rls:
            with app4.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.refusal_log "
                    "(tenant_id, subject_kind, subject_ref, reason, decided_by, decided_at) "
                    "VALUES (%s, 'domain', 'spoof.example.edu', 'spoof', 'nobody', %s)",
                    (T2, FIXED_CLOCK),
                )
        self.assertIn("row-level security", str(caught_rls.exception))

        # Unset session context MUST fail closed (never return False!)
        with self.assertRaises(RefusalCheckError) as caught_unset:
            assert_tenant_not_refused_db(app_unset, tenant_id=T2)
        self.assertEqual(caught_unset.exception.fail_closed_cause, "session_context")

    def test_hard_stop_blocks_intake_and_dispatch_for_refused_tenant_while_allowed_proceeds(self):
        # T1 is NOT refused: intake and dispatch both proceed normally (discriminator!)
        app1 = _app_conn(T1)
        self.addCleanup(app1.close)

        admitted = intake_report(
            app1,
            tenant_id=T1,
            source_channel="member_web",
            reporter_ref="member-g7-ok@example.edu",
            verification_tier="authenticated_member",
            content_text="North hall door hinge is loose.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
        )
        self.assertIn("card_id", admitted)

        # T3: verify intake works BEFORE refusal, then refuse T3 by tenant UUID
        app3 = _app_conn(T3)
        self.addCleanup(app3.close)
        before_refusal = intake_report(
            app3,
            tenant_id=T3,
            source_channel="member_web",
            reporter_ref="member-g7-t3@example.edu",
            verification_tier="authenticated_member",
            content_text="West staircase light is out.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
        )
        self.assertIn("card_id", before_refusal)

        # Record Gate-7 refusal for T3 (using uppercase hyphenless UUID to test canonicalization)
        with self.assertLogs("packages.spine.refusal", level=logging.WARNING) as logs:
            rec = record_refusal_db(
                app3,
                tenant_id=T3,
                subject_kind="tenant",
                subject_ref=T3.replace("-", "").upper(),
                reason="Gate 7 refusal: prohibited campus surveillance contract.",
                decided_by="Founder Name",
                decided_at=FIXED_CLOCK,
            )
            with self.assertRaises(RefusedUseError) as caught_intake:
                intake_report(
                    app3,
                    tenant_id=T3,
                    source_channel="member_web",
                    reporter_ref="member-g7-blocked@example.edu",
                    verification_tier="authenticated_member",
                    content_text="This report must not be admitted on a refused tenant.",
                    intake_priority="normal",
                    provenance={"source": "member_web", "chain": "direct"},
                )
        self.assertEqual(caught_intake.exception.refusal_id, rec.refusal_id)
        # Zero PII leaked in error or warning logs
        logged = str(caught_intake.exception) + "\n" + "\n".join(logs.output)
        self.assertNotIn("member-g7-blocked@example.edu", logged)
        self.assertNotIn("prohibited campus surveillance", logged)

        # Dispatch hard-stop on T1: seed notice, verify claim works before refusal,
        # then simulate a Gate-7 refusal landing IN THE RACE WINDOW after current_epoch!
        _card, notice, outbox = self._seed_approved_notice(app1, T1, prefix="g7race")
        claim_for_send(app1, tenant_id=T1, outbox_id=outbox, claimant="w-g7", lease_seconds=60)

        real_epoch = dispatch_mod.current_epoch

        def race_refusal(conn, *, tenant_id, notice_id):
            ep = real_epoch(conn, tenant_id=tenant_id, notice_id=notice_id)
            # Refusal lands AFTER current_epoch returned, BEFORE UPDATE spine.outbox!
            record_refusal_db(
                conn,
                tenant_id=T1,
                subject_kind="customer",
                subject_ref="MERIDIAN-RIDGE",
                reason="Gate 7 refusal recorded mid-dispatch.",
                decided_by="Founder Name",
                decided_at=FIXED_CLOCK,
            )
            return ep

        with mock.patch.object(dispatch_mod, "current_epoch", side_effect=race_refusal):
            with self.assertRaises(RefusedUseError):
                proceed_to_wire(app1, tenant_id=T1, outbox_id=outbox, claimant="w-g7")

        # Outbox item MUST NOT be executed (released back to pending)
        with app1.cursor() as cur:
            cur.execute(
                "SELECT state FROM spine.outbox WHERE tenant_id = %s AND outbox_id = %s",
                (T1, outbox),
            )
            self.assertEqual(cur.fetchone()[0], "pending")

        # Subsequent current_epoch and verify_hold_epoch also refuse immediately!
        with self.assertRaises(RefusedUseError):
            current_epoch(app1, tenant_id=T1, notice_id=notice)
        with self.assertRaises(RefusedUseError):
            verify_hold_epoch(app1, tenant_id=T1, notice_id=notice)

        # Damper hard-stop on refused T3: writes 0 rows to intake_overflow / intake_meta
        from packages.spine.intake.damper import submit_report

        with app3.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.intake_overflow WHERE tenant_id = %s",
                (T3,),
            )
            before_ov = cur.fetchone()[0]
        with self.assertRaises(RefusedUseError):
            submit_report(
                app3,
                tenant_id=T3,
                source_channel="member_web",
                reporter_ref="member-g7-damped@example.edu",
                verification_tier="unverified",
                content_text="Damped submission on refused tenant must write zero rows.",
                provenance={"source": "member_web", "chain": "direct"},
            )
        with app3.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.intake_overflow WHERE tenant_id = %s",
                (T3,),
            )
            self.assertEqual(cur.fetchone()[0], before_ov)

        # Per-recipient _move(..., to='sending') fence halts mid-loop on refused T1.
        # Set notice to 'dispatching' first so NOTICE_OPEN_FOR_HANDOFF passes and
        # the SQL NOT EXISTS (... spine.refusal_log ...) fence is load-bearing.
        from packages.spine.notify.send import _move

        with app1.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T1, notice),
            )
            cur.execute(
                "INSERT INTO spine.delivery_projections "
                "(tenant_id, notice_id, recipient_ref, channel, state) "
                "VALUES (%s, %s, 'g7-midloop', 'sms', 'queued') "
                "RETURNING delivery_id",
                (T1, notice),
            )
            delivery_id = str(cur.fetchone()[0])
        with self.assertRaises(RefusedUseError):
            _move(
                app1,
                tenant_id=T1,
                card_id=_card,
                delivery_id=delivery_id,
                expect="queued",
                to="sending",
                notice_id=notice,
                send_clock=FIXED_CLOCK,
            )
        with app1.cursor() as cur:
            cur.execute(
                "SELECT state FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND delivery_id = %s",
                (T1, delivery_id),
            )
            self.assertEqual(cur.fetchone()[0], "queued")

    def test_atomic_sql_fence_matches_unicode_casefold_and_nfkc_spaces_on_pg18(self):
        """PG18 live witness (F2): `refusal_fence_sql` uses PG18 Unicode
        `casefold(... COLLATE "unicode")` and collapses NFKC-surviving spaces
        (U+1680, U+2028, U+2029) identically to Python `canonicalize_subject`."""
        t_eszett = "00000000-0000-4000-8000-00000000007a"
        t_space = "00000000-0000-4000-8000-00000000007b"
        with self.owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'straße-campus', 'Strasse Campus (synthetic)', true), "
                "       (%s, 'straße\u1680campus\u2028north', 'Strasse Space Campus (synthetic)', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (t_eszett, t_space),
            )

        app_eszett = _app_conn(t_eszett)
        app_space = _app_conn(t_space)
        app4 = _app_conn(T4)
        self.addCleanup(app_eszett.close)
        self.addCleanup(app_space.close)
        self.addCleanup(app4.close)

        # Record refusals using canonical ASCII/casefolded forms
        record_refusal_db(
            app_eszett,
            tenant_id=t_eszett,
            subject_kind="customer",
            subject_ref="strasse-campus",
            reason="Gate 7 Unicode casefold witness.",
            decided_by="Founder Name",
            decided_at=FIXED_CLOCK,
        )
        record_refusal_db(
            app_space,
            tenant_id=t_space,
            subject_kind="institution",
            subject_ref="STRASSE CAMPUS NORTH",
            reason="Gate 7 Unicode space + casefold witness.",
            decided_by="Founder Name",
            decided_at=FIXED_CLOCK,
        )

        fence_query = "SELECT " + refusal_fence_sql("%(t)s::uuid")
        with app_eszett.cursor() as cur:
            cur.execute(fence_query, {"t": t_eszett})
            self.assertFalse(
                cur.fetchone()[0],
                "PG18 atomic SQL fence must block 'straße-campus' against 'strasse-campus'",
            )
        with app_space.cursor() as cur:
            cur.execute(fence_query, {"t": t_space})
            self.assertFalse(
                cur.fetchone()[0],
                "PG18 atomic SQL fence must block 'straße\\u1680campus\\u2028north' against 'strasse campus north'",
            )
        with app4.cursor() as cur:
            cur.execute(fence_query, {"t": T4})
            self.assertTrue(
                cur.fetchone()[0],
                "PG18 atomic SQL fence must allow unrefused tenant T4",
            )


if __name__ == "__main__":
    unittest.main()
