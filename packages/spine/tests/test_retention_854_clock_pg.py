"""Issue #854 — Live PG18 (`spine_app` + `FORCE RLS`) End-to-End Witness.

Proves all three verbatim Issue `#854` acceptance criteria through ordinary
intake (`submit_report` / `intake_report`), institutional policy/hold entry
points (`establish_retention_policy`, `place_legal_hold`, `lift_legal_hold`,
`pause_retention_clock`, `resume_retention_clock`, `appeal`), worker entry
point (`worker.beat`), entitled read paths (`read_queue`, `read_evidence`,
`read_ledger`), and independent proof verification (`export_card` +
`verify_export` against an out-of-band pinned RFC-3161 TSA CA):

  AC-1: Policy authorization (campus-wide `approver` or `shield_officer` only;
        `on_call`, zoned-only `approver`, inactive/unknown/foreign seats
        refused), policy persistence (`spine.retention_policies`), automatic
        clock attachment at ordinary intake, worker backfill learning the
        active schedule, and policy supersession keeping prior clocks intact.
  AC-2: Pre-expiry entitled read (`read_queue` + `read_evidence`); due-clock
        respect of all three active hold classes (`spine.legal_holds`,
        `spine.retention_pauses`, active `spine.appeals` contest) with
        recorded reasons (`retention.clock_paused`); after authorized release,
        single-shot slice-scoped erasure via `envelope.shred_envelope`
        (`report_content` + `ai_prose` erased, `content_shredded=True`,
        `evidence_withheld=True`, salted `content_commitment` preserved,
        proof export verifies GREEN); second report under different policy
        and third report under active hold remain completely readable.
  AC-3: Crash/retry idempotency around durable changes (mid-transaction abort,
        crash between shred+stage commit and chain fold, mid-batch interrupt),
        multi-tenant isolation under `spine_app` + `FORCE RLS`, and
        sibling-slice protection on multi-report cards.

Fictional data only (`@example.edu`).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import json
import pathlib
import shutil
import sys
import tempfile
import threading
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import appeal, retention, worker  # noqa: E402
from packages.spine.api import receipt_door  # noqa: E402
from packages.spine.console.ledger import read_ledger  # noqa: E402
from packages.spine.console.queue import read_evidence, read_queue  # noqa: E402
from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake.damper import submit_report  # noqa: E402
from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.notify import compose, correction  # noqa: E402
from packages.spine.proof.export import (  # noqa: E402
    export_card, read_export, write_export,
)
from packages.spine.proof.verify import verify_export  # noqa: E402
from packages.spine.store import envelope  # noqa: E402
from packages.spine.store.anchor import local_tsa_signer  # noqa: E402
from packages.spine.store.envelope import content_commitment  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402
from packages.spine.understand import contracts as C  # noqa: E402
from packages.spine.understand.runs import record_step, report_ref  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000000854"

T0 = datetime(2026, 10, 1, 12, 0, 0, tzinfo=timezone.utc)


class Retention854LivePgWitness(unittest.TestCase):
    """End-to-end PG18 witness under `spine_app` (NOSUPERUSER, FORCE RLS)."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-tsa-854-")
        cls.addClassCleanup(shutil.rmtree, cls.tsa_dir, True)
        _generate_local_tsa(cls.tsa_dir)
        cls.sign = staticmethod(local_tsa_signer(cls.tsa_dir))
        cls.ca_pem = pathlib.Path(cls.tsa_dir, "ca.crt").read_bytes()

        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        with cls.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            # Seed second synthetic campus T2 with its own operators/roles
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, 'retention-854-campus-b', "
                "'Retention 854 Campus B (synthetic)', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T2,),
            )
            cur.execute(
                "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, 'oncall-854@example.edu') "
                "ON CONFLICT DO NOTHING",
                (T1,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash) VALUES "
                "(%s, 'b-dean', 'Campus B Dean (fictional)', "
                " crypt('meridian-sandbox', gen_salt('bf'))), "
                "(%s, 'b-shield', 'Campus B Shield (fictional)', "
                " crypt('meridian-sandbox', gen_salt('bf'))) "
                "ON CONFLICT DO NOTHING",
                (T2, T2),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, "
                "zone, granted_by) VALUES "
                "(%s, 'b-dean', 'approver', NULL, 'test:854'), "
                "(%s, 'b-shield', 'shield_officer', NULL, 'test:854') "
                "ON CONFLICT DO NOTHING",
                (T2, T2),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            # Grant temporary LOGIN to spine_app for this scratch PG instance
            cur.execute(
                "ALTER ROLE spine_app LOGIN PASSWORD 'retention-854-test'"
            )
        cls.addClassCleanup(
            cls._revoke_app_login
        )

    @classmethod
    def _revoke_app_login(cls):
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")

    def _app_conn(self, tenant_id: str = T1):
        conn = psycopg.connect(
            f"postgresql://spine_app:retention-854-test@127.0.0.1:"
            f"{db_util.PORT}/postgres",
            autocommit=True,
        )
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            who = cur.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = current_user"
            ).fetchone()
        self.assertEqual(who, ("spine_app", False, False))
        return conn

    def _q(self, conn, sql: str, *params):
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _queue_row(self, tenant_id: str, card_id: str):
        page = read_queue(self.admin, tenant_id=tenant_id, limit=200)
        for row in page.rows:
            if row.card_id == card_id:
                return row
        return None

    def _verify_card_export(self, conn, *, tenant_id: str, card_id: str):
        exported = export_card(conn, tenant_id=tenant_id, card_id=card_id)
        with tempfile.TemporaryDirectory(prefix="libration-export-854-") as tmp:
            path = pathlib.Path(tmp) / "export.json"
            write_export(path, exported)
            return verify_export(read_export(path), trusted_ca_pem=self.ca_pem)

    def _record_prose(self, conn, *, tenant_id: str, card_id: str,
                      report_id: str, rationale: str) -> str:
        run_id, _ = record_step(
            conn,
            tenant_id=tenant_id,
            card_id=card_id,
            step="u1",
            model_id="claude-haiku-4-5",
            model_version="20251001",
            prompt="fictional retention 854 prompt",
            input_refs=[report_ref(report_id)],
            source_refs=[report_ref(report_id)],
            response=C.U1Relevance(
                rationale=rationale,
                confidence=0.92,
                campus_relevant=True,
                emergency_like=False,
                category_hint="facilities.lighting",
                person_implicating=False,
            ),
        )
        return run_id

    def test_ac1_policy_authority_intake_attachment_and_worker_backfill(self):
        app = self._app_conn(T1)

        # 1. Before any policy exists: intake works honestly with zero invented clock.
        pre_out = intake_report(
            app,
            tenant_id=T1,
            source_channel="member_web",
            reporter_ref="member-prepolicy@example.edu",
            verification_tier="authenticated_member",
            content_text="South hall hallway light flickers before policy exists.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        self.assertEqual(
            self._q(
                app,
                "SELECT clock_id FROM spine.retention_clocks "
                "WHERE tenant_id = %s AND subject_ref = %s",
                T1,
                retention.report_subject_ref(pre_out["report_id"]),
            ),
            [],
            "unconfigured campus must not invent a retention clock at intake",
        )

        # 2. Unauthorized seats are REFUSED from establishing a policy.
        for bad_handle in (
            "r-okafor",        # on_call only
            "ops-lead",        # zoned approver only (zone-north, not campus-wide)
            "b-dean",          # foreign campus seat
            "nobody-at-all",   # nonexistent seat
        ):
            with self.assertRaises(PermissionError, msg=f"must refuse {bad_handle}"):
                retention.establish_retention_policy(
                    app,
                    tenant_id=T1,
                    policy_ref=f"bad-by-{bad_handle}",
                    retention_seconds=7 * 86400,
                    established_by=bad_handle,
                    now=T0,
                )
        self.assertIsNone(retention.active_retention_policy(app, tenant_id=T1))

        # 3. Authorized campus-wide approver (`dean-rivera`) establishes schedule.
        pol1 = retention.establish_retention_policy(
            app,
            tenant_id=T1,
            policy_ref="meridian-content-7d",
            retention_seconds=7 * 86400,
            established_by="dean-rivera",
            now=T0,
        )
        self.assertEqual(pol1["policy_ref"], "meridian-content-7d")
        self.assertEqual(pol1["retention_seconds"], 7 * 86400)
        self.assertEqual(pol1["established_by"], "dean-rivera")
        self.assertIsNone(pol1["superseded_policy_ref"])

        # Schema guard refuses DELETE / rewrite on spine.retention_policies
        with self.assertRaises(psycopg.Error):
            self._q(
                app,
                "UPDATE spine.retention_policies SET retention_seconds = 60 "
                "WHERE tenant_id = %s AND policy_id = %s::uuid",
                T1,
                pol1["policy_id"],
            )

        # 4. Ordinary intake (`submit_report` -> `intake_report`) attaches clock.
        sub1 = submit_report(
            app,
            tenant_id=T1,
            source_channel="member_web",
            reporter_ref="member-ac1-a@example.edu",
            verification_tier="authenticated_member",
            content_text="North wing stairwell railing screw is loose.",
            provenance={"source": "member_web", "chain": "direct"},
        )
        self.assertEqual(sub1["disposition"], "admitted")
        rep1 = sub1["report_id"]
        rep1_received_at = self._q(
            app,
            "SELECT received_at FROM spine.reports "
            "WHERE tenant_id = %s AND report_id = %s::uuid",
            T1,
            rep1,
        )[0][0]
        clk1_rows = self._q(
            app,
            "SELECT clock_id, tenant_id, subject_ref, data_class, policy_ref, "
            "expires_at, state FROM spine.retention_clocks "
            "WHERE tenant_id = %s AND subject_ref = %s",
            T1,
            retention.report_subject_ref(rep1),
        )
        self.assertEqual(len(clk1_rows), 1)
        _, clk_tid, clk_sub, clk_cls, clk_pol, clk_exp, clk_state = clk1_rows[0]
        self.assertEqual(str(clk_tid), T1)
        self.assertEqual(clk_sub, f"report:{rep1}")
        self.assertEqual(clk_cls, "report_content")
        self.assertEqual(clk_pol, "meridian-content-7d")
        self.assertEqual(clk_exp, rep1_received_at + timedelta(days=7))
        self.assertEqual(clk_state, "running")

        # 5. Worker beat learns active policy & backfills pre-policy report idempotently
        #    anchored strictly to server-recorded received_at (#3143).
        pre_received_at = self._q(
            app,
            "SELECT received_at FROM spine.reports "
            "WHERE tenant_id = %s AND report_id = %s::uuid",
            T1,
            pre_out["report_id"],
        )[0][0]
        beat1 = worker.beat(app, tenant_id=T1, sign=self.sign, now=T0 + timedelta(hours=1))
        self.assertEqual(beat1["errors"], {}, beat1)
        self.assertEqual(beat1["retention"].get("attached"), 1)
        pre_clk = self._q(
            app,
            "SELECT policy_ref, state, expires_at FROM spine.retention_clocks "
            "WHERE tenant_id = %s AND subject_ref = %s",
            T1,
            retention.report_subject_ref(pre_out["report_id"]),
        )
        self.assertEqual(
            pre_clk,
            [("meridian-content-7d", "running", pre_received_at + timedelta(days=7))],
        )

        # Second beat attaches nothing more (idempotent).
        beat2 = worker.beat(app, tenant_id=T1, sign=self.sign, now=T0 + timedelta(hours=2))
        self.assertEqual(beat2["errors"], {}, beat2)
        self.assertEqual(beat2["retention"], {})

        # 6. Authorized `shield-officer` supersedes schedule to 90 days.
        pol2 = retention.establish_retention_policy(
            app,
            tenant_id=T1,
            policy_ref="meridian-content-90d",
            retention_seconds=90 * 86400,
            established_by="shield-officer",
            now=T0 + timedelta(days=1),
        )
        self.assertEqual(pol2["superseded_policy_ref"], "meridian-content-7d")
        # Earlier report keeps its 7-day clock; new report gets 90-day clock.
        sub2 = submit_report(
            app,
            tenant_id=T1,
            source_channel="member_web",
            reporter_ref="member-ac1-b@example.edu",
            verification_tier="authenticated_member",
            content_text="East terrace bench plank needs repainting.",
            provenance={"source": "member_web", "chain": "direct"},
        )
        rep2 = sub2["report_id"]
        rep2_received_at = self._q(
            app,
            "SELECT received_at FROM spine.reports "
            "WHERE tenant_id = %s AND report_id = %s::uuid",
            T1,
            rep2,
        )[0][0]
        self.assertEqual(
            self._q(
                app,
                "SELECT policy_ref FROM spine.retention_clocks "
                "WHERE tenant_id = %s AND subject_ref = %s",
                T1,
                retention.report_subject_ref(rep1),
            ),
            [("meridian-content-7d",)],
        )
        self.assertEqual(
            self._q(
                app,
                "SELECT policy_ref, expires_at FROM spine.retention_clocks "
                "WHERE tenant_id = %s AND subject_ref = %s",
                T1,
                retention.report_subject_ref(rep2),
            ),
            [("meridian-content-90d", rep2_received_at + timedelta(days=90))],
        )

    def test_ac2_holds_respected_recorded_release_shreds_once_and_proof_verifies(self):
        # Use Campus B (T2) as a clean isolated campus for full AC-2 proof verification!
        app = self._app_conn(T2)

        # Establish short 5-day schedule for Report 1, Report 3 (held), Report 4 (manual pause), Report 5 (appeal)
        retention.establish_retention_policy(
            app,
            tenant_id=T2,
            policy_ref="campus-b-5d",
            retention_seconds=5 * 86400,
            established_by="b-dean",
            now=T0,
        )

        # Report 1: eligible after legal hold release (also has ai_prose!)
        text1 = "Library west skylight leaks when it rains heavily."
        prose1 = "Member reports west skylight rain leak in library."
        r1 = submit_report(
            app,
            tenant_id=T2,
            source_channel="member_web",
            reporter_ref="member-ac2-1@example.edu",
            verification_tier="authenticated_member",
            content_text=text1,
            provenance={"source": "member_web", "chain": "direct"},
        )
        c1, rep1 = r1["card_id"], r1["report_id"]
        run1 = self._record_prose(
            app, tenant_id=T2, card_id=c1, report_id=rep1, rationale=prose1
        )
        base_t = self._q(
            app,
            "SELECT received_at FROM spine.reports "
            "WHERE tenant_id = %s AND report_id = %s::uuid",
            T2,
            rep1,
        )[0][0]

        # Report 3: stays under an active legal hold throughout
        text3 = "Chemistry hallway eyewash valve sticks intermittently."
        r3 = submit_report(
            app,
            tenant_id=T2,
            source_channel="member_web",
            reporter_ref="member-ac2-3@example.edu",
            verification_tier="authenticated_member",
            content_text=text3,
            provenance={"source": "member_web", "chain": "direct"},
        )
        c3, rep3 = r3["card_id"], r3["report_id"]

        # Report 4: held via explicit manual `spine.retention_pauses`
        text4 = "South courtyard drain grate is slightly shifted."
        r4 = submit_report(
            app,
            tenant_id=T2,
            source_channel="member_web",
            reporter_ref="member-ac2-4@example.edu",
            verification_tier="authenticated_member",
            content_text=text4,
            provenance={"source": "member_web", "chain": "direct"},
        )
        c4, rep4 = r4["card_id"], r4["report_id"]

        # Report 5: held via an active contest / appeal in `spine.appeals`
        text5 = "West quad bike shelter light sensor stays off."
        r5 = submit_report(
            app,
            tenant_id=T2,
            source_channel="member_web",
            reporter_ref="member-ac2-5@example.edu",
            verification_tier="authenticated_member",
            content_text=text5,
            provenance={"source": "member_web", "chain": "direct"},
        )
        c5, rep5 = r5["card_id"], r5["report_id"]

        # Now supersede campus B schedule to 60 days for Report 2 (different policy!)
        retention.establish_retention_policy(
            app,
            tenant_id=T2,
            policy_ref="campus-b-60d",
            retention_seconds=60 * 86400,
            established_by="b-shield",
            now=max(T0, base_t) + timedelta(minutes=5),
        )
        text2 = "Auditorium balcony step strip is scuffed near row C."
        r2 = submit_report(
            app,
            tenant_id=T2,
            source_channel="member_web",
            reporter_ref="member-ac2-2@example.edu",
            verification_tier="authenticated_member",
            content_text=text2,
            provenance={"source": "member_web", "chain": "direct"},
        )
        c2, rep2 = r2["card_id"], r2["report_id"]

        # Fold and anchor initial intake events
        b0 = worker.beat(app, tenant_id=T2, sign=self.sign, now=base_t + timedelta(hours=1))
        self.assertEqual(b0["errors"], {}, b0)
        self.assertEqual(b0["retention"], {})

        # Capture Report 1's pre-shred commitment + salt_commitment
        pre_dek_id, pre_salt, pre_salt_com = self._q(
            app,
            "SELECT dek_id, wrapped_dek, salt_commitment FROM spine.dek_registry "
            "WHERE tenant_id = %s AND card_id = %s::uuid "
            "AND data_class = 'report_content'",
            T2,
            c1,
        )[0]
        pre_event_com = self._q(
            app,
            "SELECT payload->'content_commitment' FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s::uuid "
            "AND literal = 'report.received'",
            T2,
            c1,
        )[0][0]
        self.assertEqual(
            pre_event_com["hex"],
            content_commitment(bytes(pre_salt), text1)["hex"],
        )

        # BEFORE EXPIRY (base_t + 2d): entitled reader reads Report 1 & evidence intact
        q_before = self._queue_row(T2, c1)
        self.assertIsNotNone(q_before)
        self.assertEqual(q_before.content_text, text1)
        self.assertFalse(q_before.content_shredded)
        ev_before = read_evidence(self.admin, tenant_id=T2, card_id=c1)
        self.assertEqual(len(ev_before), 1)
        self.assertFalse(ev_before[0].evidence_withheld)
        self.assertEqual(ev_before[0].claim["_prose"]["rationale"], prose1)

        # Place active holds on C1 (legal hold), C3 (legal hold), C4 (manual pause), C5 (active appeal)
        hold1 = retention.place_legal_hold(
            app,
            tenant_id=T2,
            scope={"kind": "card", "card_id": c1},
            placed_by="b-shield",
            reason="Fictional review before disposal.",
            now=base_t + timedelta(days=2),
        )
        retention.place_legal_hold(
            app,
            tenant_id=T2,
            scope={"kind": "report", "report_id": rep3},
            placed_by="b-shield",
            reason="Fictional standing litigation preservation on Report 3.",
            now=base_t + timedelta(days=2),
        )
        clk4_id = str(
            self._q(
                app,
                "SELECT clock_id FROM spine.retention_clocks "
                "WHERE tenant_id = %s AND subject_ref = %s",
                T2,
                retention.report_subject_ref(rep4),
            )[0][0]
        )
        pause4 = retention.pause_retention_clock(
            app,
            tenant_id=T2,
            clock_id=clk4_id,
            cause="discovery",
            paused_by="b-shield",
            reason="Fictional discovery pause on Report 4.",
            now=base_t + timedelta(days=5, minutes=1),
        )
        # Open an active appeal/contest on C5
        with app.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, "
                "concerns, state, routed_to) VALUES (%s, %s::uuid, "
                "'member-ac2-5@example.edu', %s, 'routed', 'b-dean') "
                "RETURNING appeal_id",
                (T2, c5, json.dumps({"kind": "report", "report_id": rep5})),
            )
            appeal5_id = str(cur.fetchone()[0])

        # WHEN EXPIRY IS DUE (base_t + 6d): worker respects ALL holds & records why!
        due_t = base_t + timedelta(days=6)
        b_held = worker.beat(app, tenant_id=T2, sign=self.sign, now=due_t)
        self.assertEqual(b_held["errors"], {}, b_held)
        self.assertEqual(b_held["retention"].get("shredded", 0), 0)
        self.assertEqual(b_held["retention"].get("held"), 4)

        # Verify sealed `retention.clock_paused` recorded WHY on C1, C3, C4, C5!
        c1_paused = self._q(
            app,
            "SELECT payload FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s::uuid "
            "AND literal = 'retention.clock_paused'",
            T2,
            c1,
        )
        self.assertEqual(len(c1_paused), 1)
        self.assertIn("legal_hold:card", c1_paused[0][0]["reasons"])
        self.assertEqual(c1_paused[0][0]["hold_ids"], [hold1["hold_id"]])

        c5_paused = self._q(
            app,
            "SELECT payload FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s::uuid "
            "AND literal = 'retention.clock_paused'",
            T2,
            c5,
        )
        self.assertEqual(len(c5_paused), 1)
        self.assertIn("active_appeal", c5_paused[0][0]["reasons"])
        self.assertEqual(c5_paused[0][0]["appeal_ids"], [appeal5_id])

        # Entitled reader can STILL read all held reports!
        for cid, expected_text in (
            (c1, text1), (c2, text2), (c3, text3), (c4, text4), (c5, text5)
        ):
            row = self._queue_row(T2, cid)
            self.assertEqual(row.content_text, expected_text)
            self.assertFalse(row.content_shredded)

        # Re-running worker beat while holds remain active is idempotent (no duplicate pause)
        b_held2 = worker.beat(
            app, tenant_id=T2, sign=self.sign, now=due_t + timedelta(hours=1)
        )
        self.assertEqual(b_held2["errors"], {}, b_held2)
        self.assertEqual(b_held2["retention"].get("shredded", 0), 0)
        self.assertEqual(
            len(
                self._q(
                    app,
                    "SELECT event_id FROM spine.events "
                    "WHERE tenant_id = %s AND card_id = %s::uuid "
                    "AND literal = 'retention.clock_paused'",
                    T2,
                    c1,
                )
            ),
            1,
            "repeated beat under active hold must not emit duplicate pause events",
        )

        # AUTHORIZED RELEASE on C1 ONLY (lift legal hold), plus C4 (resume pause), plus C5 (answer appeal)
        release_t = base_t + timedelta(days=7)
        retention.lift_legal_hold(
            app,
            tenant_id=T2,
            hold_id=hold1["hold_id"],
            lifted_by="b-shield",
            reason="Fictional review cleared for scheduled disposal.",
            now=release_t,
        )
        retention.resume_retention_clock(
            app,
            tenant_id=T2,
            clock_id=clk4_id,
            pause_id=pause4["pause_id"],
            resumed_by="b-shield",
            reason="Fictional discovery review closed.",
            now=release_t,
        )
        with app.transaction(), app.cursor() as cur:
            # 0153 (issue #696): marking an appeal answered requires a matching
            # due human `appeal.answered` event in the same transaction.
            cur.execute(
                "INSERT INTO spine.event_staging "
                "(tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s::uuid, 'appeal.answered', %s)",
                (
                    T2,
                    c5,
                    json.dumps({
                        "appeal_id": str(appeal5_id),
                        "outcome": "covered",
                        "reason": "Fictional appeal review closed.",
                        "_actor": {"type": "human", "ref": "b-dean"},
                    }),
                ),
            )
            cur.execute(
                "UPDATE spine.appeals SET state = 'answered', "
                "answer_class = 'covered', answered_by = 'b-dean' "
                "WHERE tenant_id = %s AND appeal_id = %s::uuid",
                (T2, appeal5_id),
            )

        # Spy on `envelope.shred_envelope` to prove it is called ONCE per eligible slice
        with mock.patch(
            "packages.spine.retention.shred_envelope",
            wraps=envelope.shred_envelope,
        ) as spy_shred:
            b_shred = worker.beat(app, tenant_id=T2, sign=self.sign, now=release_t)
            self.assertEqual(b_shred["errors"], {}, b_shred)
            self.assertEqual(b_shred["retention"].get("shredded"), 3)  # C1, C4, C5
            self.assertEqual(b_shred["retention"].get("held"), 1)      # C3 still held
            self.assertEqual(spy_shred.call_count, 3)

            # Next beat MUST NOT call shred_envelope again (idempotent!)
            b_after = worker.beat(
                app, tenant_id=T2, sign=self.sign, now=release_t + timedelta(hours=1)
            )
            self.assertEqual(b_after["errors"], {}, b_after)
            self.assertEqual(b_after["retention"].get("shredded", 0), 0)
            self.assertEqual(spy_shred.call_count, 3)

        # PROVE RESULT THROUGH ENTITLED READER (C1 erased; C2 different policy & C3 held remain readable!)
        q_c1_after = self._queue_row(T2, c1)
        self.assertEqual(q_c1_after.content_text, "")
        self.assertTrue(q_c1_after.content_shredded)

        ev_c1_after = read_evidence(self.admin, tenant_id=T2, card_id=c1)
        self.assertEqual(len(ev_c1_after), 1)
        self.assertTrue(ev_c1_after[0].evidence_withheld)
        self.assertIsNone(ev_c1_after[0].claim)

        # Both DEKs in C1's slice (`report_content` AND `ai_prose`) shredded; salt_commitment intact
        c1_deks = self._q(
            app,
            "SELECT data_class, wrapped_dek, shredded_at, salt_commitment "
            "FROM spine.dek_registry "
            "WHERE tenant_id = %s AND card_id = %s::uuid "
            "ORDER BY data_class",
            T2,
            c1,
        )
        self.assertEqual([d[0] for d in c1_deks], ["ai_prose", "report_content"])
        for cls_name, wrapped, shredded_at, salt_com in c1_deks:
            self.assertEqual(bytes(wrapped), b"", f"{cls_name} key must be destroyed")
            self.assertIsNotNone(shredded_at, f"{cls_name} shredded_at must be set")
            if cls_name == "report_content":
                self.assertEqual(bytes(salt_com), bytes(pre_salt_com))
        self.assertEqual(
            self._q(
                app,
                "SELECT prose FROM spine.ai_prose "
                "WHERE tenant_id = %s AND run_id = %s::uuid",
                T2,
                run1,
            ),
            [({},)],
        )

        # Second report (C2, 60-day policy) and third report (C3, active legal hold) STILL READABLE!
        q_c2_after = self._queue_row(T2, c2)
        self.assertEqual(q_c2_after.content_text, text2)
        self.assertFalse(q_c2_after.content_shredded)

        q_c3_after = self._queue_row(T2, c3)
        self.assertEqual(q_c3_after.content_text, text3)
        self.assertFalse(q_c3_after.content_shredded)

        # PROOF SPINE, LEDGER, CONTENT COMMITMENT & INDEPENDENT EXPORT VERIFICATION
        ledger_c1 = read_ledger(app, tenant_id=T2, card_id=c1)
        self.assertEqual(ledger_c1.chain.breaks, 0)
        self.assertGreaterEqual(ledger_c1.chain.entries, 6)
        literals_c1 = [e.literal for e in ledger_c1.entries]
        for expected_lit in (
            "report.received",
            "retention.hold_placed",
            "retention.clock_paused",
            "retention.hold_lifted",
            "retention.clock_resumed",
            "retention.shredded",
        ):
            self.assertIn(expected_lit, literals_c1)
        self.assertEqual(literals_c1.count("retention.shredded"), 1)

        post_event_com = self._q(
            app,
            "SELECT payload->'content_commitment' FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s::uuid "
            "AND literal = 'report.received'",
            T2,
            c1,
        )[0][0]
        self.assertEqual(
            post_event_com,
            pre_event_com,
            "salted content_commitment in sealed chain must survive shred unchanged",
        )

        verdict = self._verify_card_export(app, tenant_id=T2, card_id=c1)
        self.assertTrue(verdict.ok, f"proof export failed after shred: {verdict}")
        self.assertIsNone(verdict.failed_layer)

    def test_ac3_interrupt_retry_multi_tenant_and_sibling_slice_protection(self):
        # Create a fresh Campus C (T3) for clean crash/retry & multi-tenant verification
        t3 = "00000000-0000-4000-8000-000000000855"
        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, 'retention-854-campus-c', "
                "'Retention 854 Campus C (synthetic)', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (t3,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t3,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash) VALUES (%s, 'c-shield', 'Campus C Shield', "
                "crypt('meridian-sandbox', gen_salt('bf'))) "
                "ON CONFLICT DO NOTHING",
                (t3,),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, "
                "zone, granted_by) VALUES "
                "(%s, 'c-shield', 'shield_officer', NULL, 'test:854') "
                "ON CONFLICT DO NOTHING",
                (t3,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        app3 = self._app_conn(t3)
        retention.establish_retention_policy(
            app3,
            tenant_id=t3,
            policy_ref="campus-c-3d",
            retention_seconds=3 * 86400,
            established_by="c-shield",
            now=T0,
        )

        # Admit 3 reports on Campus C: A & B eligible after 3d; C held by legal hold
        ra = submit_report(
            app3,
            tenant_id=t3,
            source_channel="member_web",
            reporter_ref="member-c-a@example.edu",
            verification_tier="authenticated_member",
            content_text="Campus C north gate latch sticks in morning cold.",
            provenance={"source": "member_web", "chain": "direct"},
        )
        rb = submit_report(
            app3,
            tenant_id=t3,
            source_channel="member_web",
            reporter_ref="member-c-b@example.edu",
            verification_tier="authenticated_member",
            content_text="Campus C bicycle pump hose is cracked.",
            provenance={"source": "member_web", "chain": "direct"},
        )
        rc = submit_report(
            app3,
            tenant_id=t3,
            source_channel="member_web",
            reporter_ref="member-c-c@example.edu",
            verification_tier="authenticated_member",
            content_text="Campus C loading bay ramp sensor needs recalibration.",
            provenance={"source": "member_web", "chain": "direct"},
        )
        base_c = self._q(
            app3,
            "SELECT max(received_at) FROM spine.reports WHERE tenant_id = %s",
            t3,
        )[0][0]
        retention.place_legal_hold(
            app3,
            tenant_id=t3,
            scope={"kind": "card", "card_id": rc["card_id"]},
            placed_by="c-shield",
            reason="Fictional hold on Report C during crash-retry drill.",
            now=base_c + timedelta(hours=1),
        )

        # (1) Interrupt INSIDE shred transaction (simulated crash right after shred_envelope
        #     runs before commit — must roll back BOTH shred_envelope and event_staging!).
        #     Order by `card_id` (matching `sweep_retention`'s `ORDER BY r.card_id, person_ref`)
        #     so `first_r` deterministically commits and `second_r` deterministically crashes!
        (first_r, _first_text), (second_r, second_text) = sorted(
            [
                (ra, "Campus C north gate latch sticks in morning cold."),
                (rb, "Campus C bicycle pump hose is cracked."),
            ],
            key=lambda pair: pair[0]["card_id"],
        )
        due = base_c + timedelta(days=4)
        calls = {"n": 0}
        real_shred = envelope.shred_envelope

        def flaky_shred(conn, *, tenant_id: str, dek_id: str) -> None:
            calls["n"] += 1
            if calls["n"] == 2:
                # Execute real shred inside savepoint, then raise a WORLD error
                # before outer commit so slice 2 rolls back cleanly while worker.beat
                # records the organ error (W4: non-WORLD errors isolate per slice).
                real_shred(conn, tenant_id=tenant_id, dek_id=dek_id)
                raise psycopg.OperationalError(
                    "simulated worker crash mid-transaction on second"
                )
            real_shred(conn, tenant_id=tenant_id, dek_id=dek_id)

        with mock.patch("packages.spine.retention.shred_envelope", side_effect=flaky_shred):
            b_crash = worker.beat(app3, tenant_id=t3, sign=self.sign, now=due)
        # Worker catches the live-connection organ error in out["errors"]["retention"]
        # without crashing beat, keeping committed progress + zero-PII class name (#3209).
        self.assertIn("retention", b_crash["errors"])
        self.assertIn("OperationalError", b_crash["errors"]["retention"])
        self.assertEqual(b_crash["retention"].get("shredded"), 1, b_crash)
        self.assertEqual(b_crash["retention"].get("failed_slices"), 1, b_crash)

        # First slice committed cleanly (shredded + folded); second rolled back cleanly (still readable!)
        self.assertEqual(self._queue_row(t3, first_r["card_id"]).content_text, "")
        self.assertTrue(self._queue_row(t3, first_r["card_id"]).content_shredded)
        self.assertEqual(
            self._queue_row(t3, second_r["card_id"]).content_text,
            second_text,
        )
        self.assertFalse(self._queue_row(t3, second_r["card_id"]).content_shredded)

        # (2) Simulate crash AFTER shred+stage commit, BEFORE fold_staging runs!
        #     Call `sweep_retention` directly (commits second's shred + stages retention.shredded,
        #     without running `fold_staging`), then retry a full `worker.beat`!
        s_unfolded = retention.sweep_retention(app3, tenant_id=t3, now=due)
        self.assertEqual(s_unfolded.get("shredded"), 1)  # second shredded
        self.assertEqual(s_unfolded.get("held"), 1)      # C held
        # Confirm second's retention.shredded is staged but not yet folded
        unfolded_second = self._q(
            app3,
            "SELECT folded FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s::uuid "
            "AND literal = 'retention.shredded'",
            t3,
            second_r["card_id"],
        )
        self.assertEqual(unfolded_second, [(False,)])

        # Retry full worker beat -> skips both already-shredded slices, folds & anchors cleanly!
        b_retry = worker.beat(app3, tenant_id=t3, sign=self.sign, now=due + timedelta(minutes=1))
        self.assertEqual(b_retry["errors"], {}, b_retry)
        self.assertEqual(b_retry["retention"].get("shredded", 0), 0)
        self.assertEqual(b_retry["retention"].get("held"), 1)

        # Exactly ONE `retention.shredded` per shredded card; held Report C STILL readable!
        for cid in (first_r["card_id"], second_r["card_id"]):
            self.assertEqual(
                len(
                    self._q(
                        app3,
                        "SELECT event_id FROM spine.events "
                        "WHERE tenant_id = %s AND card_id = %s::uuid "
                        "AND literal = 'retention.shredded'",
                        t3,
                        cid,
                    )
                ),
                1,
            )
            self.assertTrue(self._queue_row(t3, cid).content_shredded)
        self.assertEqual(
            self._queue_row(t3, rc["card_id"]).content_text,
            "Campus C loading bay ramp sensor needs recalibration.",
        )
        self.assertFalse(self._queue_row(t3, rc["card_id"]).content_shredded)

        # Independent verifier still returns GREEN on Campus C's full export!
        ver_c = self._verify_card_export(app3, tenant_id=t3, card_id=first_r["card_id"])
        self.assertTrue(ver_c.ok, f"Campus C export failed after crash/retry: {ver_c}")

        # (3) Multi-tenant isolation under spine_app + FORCE RLS:
        #     mismatched tenant_id raises ValueError and touches nothing on T3.
        app_t1 = self._app_conn(T1)
        with self.assertRaises(ValueError):
            retention.sweep_retention(app_t1, tenant_id=t3, now=due)
        with self.assertRaises(ValueError):
            retention.active_retention_policy(app_t1, tenant_id=t3)

        # (4) Sibling-slice protection: two reports by the SAME reporter on ONE card
        #     with different expiries — expiring the first must NOT shred the shared
        #     slice while the sibling report is not yet due!
        sib_person = "member-sibling@example.edu"
        sib1 = intake_report(
            app3,
            tenant_id=t3,
            source_channel="member_web",
            reporter_ref=sib_person,
            verification_tier="authenticated_member",
            content_text="Sibling report one on shared card.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=base_c,
        )
        sib_card = sib1["card_id"]
        with app3.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "reporter_ref, verification_tier, content_text, provenance, "
                "intake_priority) VALUES (%s, %s::uuid, 'member_web', %s, "
                "'authenticated_member', 'Sibling report two longer clock.', "
                "%s, 'normal') RETURNING report_id",
                (
                    t3,
                    sib_card,
                    sib_person,
                    json.dumps({"source": "member_web", "chain": "direct",
                                "time": (base_c + timedelta(days=20)).isoformat()}),
                ),
            )
            sib2_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.retention_clocks (tenant_id, subject_ref, "
                "data_class, policy_ref, expires_at, state) VALUES "
                "(%s, %s, 'report_content', 'campus-c-30d', %s, 'running')",
                (t3, retention.report_subject_ref(sib2_id), base_c + timedelta(days=30)),
            )

        # At base_c+4d, sib1 is due (3d) while sib2 expires at base_c+30d -> MUST HOLD shared slice!
        b_sib = worker.beat(app3, tenant_id=t3, sign=self.sign, now=due)
        self.assertEqual(b_sib["errors"], {}, b_sib)
        self.assertEqual(b_sib["retention"].get("shredded", 0), 0)
        self.assertFalse(self._queue_row(t3, sib_card).content_shredded)

        # At base_c+31d, BOTH siblings are due -> shared slice shreds cleanly!
        b_sib_due = worker.beat(
            app3, tenant_id=t3, sign=self.sign, now=base_c + timedelta(days=31)
        )
        self.assertEqual(b_sib_due["errors"], {}, b_sib_due)
        self.assertGreaterEqual(b_sib_due["retention"].get("shredded", 0), 2)
        self.assertTrue(self._queue_row(t3, sib_card).content_shredded)

        # (5) [P0 #1 & #2] Sibling report-scoped legal hold blocks shared-slice
        #     shred (zero spoliation), AND after shared hold clears on a
        #     2-report slice, BOTH worker-paused clocks resume & shred ONCE
        #     together without mutual deadlock!
        pair_person = "member-pair-slice@example.edu"
        p1 = intake_report(
            app3,
            tenant_id=t3,
            source_channel="member_web",
            reporter_ref=pair_person,
            verification_tier="authenticated_member",
            content_text="Pair report one on shared slice.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=base_c,
        )
        pair_card = p1["card_id"]
        with app3.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "reporter_ref, verification_tier, content_text, provenance, "
                "intake_priority) VALUES (%s, %s::uuid, 'member_web', %s, "
                "'authenticated_member', 'Pair report two held by report hold.', "
                "%s, 'normal') RETURNING report_id",
                (
                    t3,
                    pair_card,
                    pair_person,
                    json.dumps({"source": "member_web", "chain": "direct",
                                "time": base_c.isoformat()}),
                ),
            )
            p2_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.retention_clocks (tenant_id, subject_ref, "
                "data_class, policy_ref, expires_at, state) VALUES "
                "(%s, %s, 'report_content', 'campus-c-3d', %s, 'running')",
                (t3, retention.report_subject_ref(p2_id), base_c + timedelta(days=3)),
            )
        # Place report-scoped legal hold on p2 ONLY -> p1 expiring MUST NOT shred p2!
        pair_hold = retention.place_legal_hold(
            app3,
            tenant_id=t3,
            scope={"kind": "report", "report_id": p2_id},
            placed_by="c-shield",
            reason="Fictional report-scoped hold on sibling R2.",
            now=base_c + timedelta(days=1),
        )
        b_pair_held = worker.beat(
            app3, tenant_id=t3, sign=self.sign, now=base_c + timedelta(days=4)
        )
        self.assertEqual(b_pair_held["errors"], {}, b_pair_held)
        self.assertFalse(self._queue_row(t3, pair_card).content_shredded)
        self.assertEqual(
            self._q(
                app3,
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                t3,
                p2_id,
            ),
            [("Pair report two held by report hold.",)],
        )
        # Lift hold -> BOTH worker-paused sibling clocks resume & shred ONCE together!
        lift_t = base_c + timedelta(days=5)
        retention.lift_legal_hold(
            app3,
            tenant_id=t3,
            hold_id=pair_hold["hold_id"],
            lifted_by="c-shield",
            reason="Fictional release of sibling report hold.",
            now=lift_t,
        )
        with mock.patch(
            "packages.spine.retention.shred_envelope",
            wraps=envelope.shred_envelope,
        ) as spy_pair_shred:
            b_pair_rel = worker.beat(app3, tenant_id=t3, sign=self.sign, now=lift_t)
            self.assertEqual(b_pair_rel["errors"], {}, b_pair_rel)
            self.assertEqual(spy_pair_shred.call_count, 1)
            self.assertEqual(b_pair_rel["retention"].get("resumed"), 2)
            self.assertEqual(b_pair_rel["retention"].get("shredded"), 2)
        self.assertTrue(self._queue_row(t3, pair_card).content_shredded)

        # (6) [P0 #3] Life-safety: 60s policy NEVER shreds an active emergency
        #     report (`overlay = 'engaged'` or `'contact_attempted'`).
        em_base = max(T0, base_c) + timedelta(days=32)
        retention.establish_retention_policy(
            app3,
            tenant_id=t3,
            policy_ref="campus-c-60s",
            retention_seconds=60,
            established_by="c-shield",
            now=em_base,
        )
        em_out = intake_report(
            app3,
            tenant_id=t3,
            source_channel="member_web",
            reporter_ref="member-emergency@example.edu",
            verification_tier="authenticated_member",
            content_text="There is smoke in the stairwell and someone is trapped.",
            intake_priority="tripwire_lexicon",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=em_base,
        )
        em_card = em_out["card_id"]
        # Confirm overlay is 'engaged' and worker does NOT shred past 60s
        b_em = worker.beat(
            app3,
            tenant_id=t3,
            sign=self.sign,
            now=em_base + timedelta(minutes=10),
        )
        self.assertEqual(b_em["errors"], {}, b_em)
        self.assertFalse(self._queue_row(t3, em_card).content_shredded)
        self.assertIn(
            "smoke in the stairwell",
            self._queue_row(t3, em_card).content_text,
        )

        # (7) [P1 #5] Overlapping manual pauses [T+1d, T+10d] and [T+2d, T+10d]
        #     extend expires_at by +9d (NOT +17d).
        ov_start = max(T0, base_c) + timedelta(days=33)
        retention.establish_retention_policy(
            app3,
            tenant_id=t3,
            policy_ref="campus-c-7d-overlap",
            retention_seconds=7 * 86400,
            established_by="c-shield",
            now=ov_start,
        )
        ov_out = intake_report(
            app3,
            tenant_id=t3,
            source_channel="member_web",
            reporter_ref="member-overlap@example.edu",
            verification_tier="authenticated_member",
            content_text="Overlap pause test report on campus C.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=ov_start,
        )
        ov_clk = str(
            self._q(
                app3,
                "SELECT clock_id FROM spine.retention_clocks "
                "WHERE tenant_id = %s AND subject_ref = %s",
                t3,
                retention.report_subject_ref(ov_out["report_id"]),
            )[0][0]
        )
        retention.pause_retention_clock(
            app3,
            tenant_id=t3,
            clock_id=ov_clk,
            cause="hold",
            paused_by="c-shield",
            reason="Fictional overlap pause 1.",
            now=ov_start + timedelta(days=1),
        )
        retention.pause_retention_clock(
            app3,
            tenant_id=t3,
            clock_id=ov_clk,
            cause="discovery",
            paused_by="c-shield",
            reason="Fictional overlap pause 2.",
            now=ov_start + timedelta(days=2),
        )
        res_ov = retention.resume_retention_clock(
            app3,
            tenant_id=t3,
            clock_id=ov_clk,
            resumed_by="c-shield",
            reason="Fictional release of overlapping pauses.",
            now=ov_start + timedelta(days=10),
        )
        # Nominal ov_start + 7d plus merged [1d..10d] = +9d => ov_start + 16d (NOT +24d!)
        self.assertEqual(
            res_ov["effective_expires_at"], ov_start + timedelta(days=16)
        )

    def _seed_campus(self, tenant_id: str, slug: str, shield_handle: str) -> None:
        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, %s, %s, true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (tenant_id, slug, f"{slug} (synthetic)"),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash) VALUES (%s, %s, 'Campus Shield (fictional)', "
                "crypt('meridian-sandbox', gen_salt('bf'))) "
                "ON CONFLICT DO NOTHING",
                (tenant_id, shield_handle),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, "
                "zone, granted_by) VALUES "
                "(%s, %s, 'shield_officer', NULL, 'test:854-r2'), "
                "(%s, %s, 'approver', NULL, 'test:854-r2') "
                "ON CONFLICT DO NOTHING",
                (tenant_id, shield_handle, tenant_id, shield_handle),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_pg_w1_concurrent_legal_hold_emergency_appeal_and_reopen_no_spoliation(self):
        """[P0 W1] Live PG18 concurrency witnesses for PG-W1a, PG-W1b, PG-W1c."""
        t4 = "00000000-0000-4000-8000-000000000856"
        self._seed_campus(t4, "retention-854-w1", "w1-shield")
        conn_actor = self._app_conn(t4)
        conn_worker = self._app_conn(t4)

        retention.establish_retention_policy(
            conn_actor,
            tenant_id=t4,
            policy_ref="w1-60s",
            retention_seconds=60,
            established_by="w1-shield",
            now=T0,
        )
        due = T0 + timedelta(minutes=10)

        # --- PG-W1a (forward): uncommitted place_legal_hold holds EXCL lock -> worker skips ---
        r_w1a = intake_report(
            conn_actor,
            tenant_id=t4,
            source_channel="member_web",
            reporter_ref="member-w1a@example.edu",
            verification_tier="authenticated_member",
            content_text="W1a evidence report subject to concurrent legal hold.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        with conn_actor.transaction():
            retention.place_legal_hold(
                conn_actor,
                tenant_id=t4,
                scope={"kind": "card", "card_id": r_w1a["card_id"]},
                placed_by="w1-shield",
                reason="Fictional concurrent legal hold W1a.",
                now=T0 + timedelta(seconds=30),
            )
            # While hold transaction is open & uncommitted, worker MUST skip (zero spoliation)
            res_mid = retention.sweep_retention(conn_worker, tenant_id=t4, now=due)
            self.assertEqual(res_mid.get("shredded", 0), 0)
            self.assertGreaterEqual(res_mid.get("skipped_locked", 0), 1)
        # After commit, worker sees committed legal hold and holds cleanly
        res_after = retention.sweep_retention(conn_worker, tenant_id=t4, now=due)
        self.assertEqual(res_after.get("shredded", 0), 0)
        self.assertGreaterEqual(res_after.get("held", 0), 1)
        self.assertEqual(
            self._queue_row(t4, r_w1a["card_id"]).content_text,
            "W1a evidence report subject to concurrent legal hold.",
        )

        # --- PG-W1a (reverse): worker mid-shred holds SHARED lock -> place_legal_hold waits then refuses ---
        r_w1a_rev = intake_report(
            conn_actor,
            tenant_id=t4,
            source_channel="member_web",
            reporter_ref="member-w1a-rev@example.edu",
            verification_tier="authenticated_member",
            content_text="W1a reverse-race report already shredding.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        shred_entered = threading.Event()
        allow_shred_finish = threading.Event()
        hold_outcome: dict[str, object] = {}
        real_shred = envelope.shred_envelope

        def gated_shred(conn, *, tenant_id: str, dek_id: str) -> None:
            real_shred(conn, tenant_id=tenant_id, dek_id=dek_id)
            shred_entered.set()
            allow_shred_finish.wait(timeout=10)

        def worker_runner():
            with mock.patch("packages.spine.retention.shred_envelope", side_effect=gated_shred):
                retention.sweep_retention(conn_worker, tenant_id=t4, now=due)

        def hold_runner():
            shred_entered.wait(timeout=10)
            try:
                retention.place_legal_hold(
                    conn_actor,
                    tenant_id=t4,
                    scope={"kind": "report", "report_id": r_w1a_rev["report_id"]},
                    placed_by="w1-shield",
                    reason="Fictional late hold during shred.",
                    now=due,
                )
                hold_outcome["ok"] = True
            except Exception as exc:  # noqa: BLE001
                hold_outcome["error"] = exc

        wt = threading.Thread(target=worker_runner)
        ht = threading.Thread(target=hold_runner)
        wt.start()
        ht.start()
        self.assertTrue(shred_entered.wait(timeout=10))
        # Wait until conn_actor is genuinely queued on the PG18 advisory lock
        waited_on_lock = False
        for _ in range(100):
            waiting = self._q(
                self.admin,
                "SELECT count(*) FROM pg_locks "
                "WHERE locktype = 'advisory' AND NOT granted",
            )[0][0]
            if waiting >= 1:
                waited_on_lock = True
                break
            threading.Event().wait(0.02)
        allow_shred_finish.set()
        wt.join(timeout=10)
        ht.join(timeout=10)
        self.assertTrue(waited_on_lock, "place_legal_hold must serialize on advisory lock")
        self.assertIsInstance(hold_outcome.get("error"), ValueError)
        self.assertIn("already shredded", str(hold_outcome["error"]))

        # --- PG-W1b: concurrent open_appeal() emergency hold uncommitted -> worker skips ---
        r_w1b = intake_report(
            conn_actor,
            tenant_id=t4,
            source_channel="member_web",
            reporter_ref="member-w1b@example.edu",
            verification_tier="authenticated_member",
            content_text="W1b ordinary report later escalated by emergency appeal.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        with conn_actor.transaction():
            appeal.open_appeal(
                conn_actor,
                tenant_id=t4,
                by=None,
                words="There is smoke in the stairwell and someone is trapped.",
                report_id=r_w1b["report_id"],
                provenance={
                    "source": "member_web",
                    "chain": "direct",
                    "time": (T0 + timedelta(seconds=45)).isoformat(),
                },
            )
            res_w1b_mid = retention.sweep_retention(conn_worker, tenant_id=t4, now=due)
            self.assertEqual(res_w1b_mid.get("shredded", 0), 0)
            self.assertGreaterEqual(res_w1b_mid.get("skipped_locked", 0), 1)
        res_w1b_after = retention.sweep_retention(conn_worker, tenant_id=t4, now=due)
        self.assertEqual(res_w1b_after.get("shredded", 0), 0)
        self.assertFalse(self._queue_row(t4, r_w1b["card_id"]).content_shredded)

        # --- PG-W1c: concurrent reopen_for_correction() uncommitted -> worker skips ---
        r_w1c = intake_report(
            conn_actor,
            tenant_id=t4,
            source_channel="member_web",
            reporter_ref="member-w1c@example.edu",
            verification_tier="authenticated_member",
            content_text="W1c closed report reopened concurrently for harm correction.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        with conn_actor.cursor() as cur:
            cur.execute(
                "UPDATE spine.cards SET base = 'closed_not_campus' "
                "WHERE tenant_id = %s AND card_id = %s::uuid",
                (t4, r_w1c["card_id"]),
            )
        with conn_actor.transaction():
            correction.reopen_for_correction(
                conn_actor,
                tenant_id=t4,
                card_id=r_w1c["card_id"],
                actor_ref="w1-shield",
                reason="Fictional concurrent reopen for harm correction W1c.",
            )
            res_w1c_mid = retention.sweep_retention(conn_worker, tenant_id=t4, now=due)
            self.assertEqual(res_w1c_mid.get("shredded", 0), 0)
            self.assertGreaterEqual(res_w1c_mid.get("skipped_locked", 0), 1)
        res_w1c_after = retention.sweep_retention(conn_worker, tenant_id=t4, now=due)
        self.assertEqual(res_w1c_after.get("shredded", 0), 0)
        self.assertFalse(self._queue_row(t4, r_w1c["card_id"]).content_shredded)

    def test_pg_w2_ai_prose_concurrency_understanding_hold_and_partial_shred_recovery(self):
        """[P0 W2] Live PG18 witness: base='understanding' held, concurrent record_step serialized,
        post-shred record_step withholds, and partially-shredded ai_prose is swept & erased."""
        t5 = "00000000-0000-4000-8000-000000000857"
        self._seed_campus(t5, "retention-854-w2", "w2-shield")
        conn_actor = self._app_conn(t5)
        conn_worker = self._app_conn(t5)

        retention.establish_retention_policy(
            conn_actor,
            tenant_id=t5,
            policy_ref="w2-60s",
            retention_seconds=60,
            established_by="w2-shield",
            now=T0,
        )
        due = T0 + timedelta(minutes=10)

        # (a) Active understanding (`base = 'understanding'`) MUST hold past expiry
        r_und = intake_report(
            conn_actor,
            tenant_id=t5,
            source_channel="member_web",
            reporter_ref="member-w2-u@example.edu",
            verification_tier="authenticated_member",
            content_text="W2 report actively in understanding.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        with conn_actor.cursor() as cur:
            cur.execute(
                "UPDATE spine.cards SET base = 'understanding' "
                "WHERE tenant_id = %s AND card_id = %s::uuid",
                (t5, r_und["card_id"]),
            )
        res_u = retention.sweep_retention(conn_worker, tenant_id=t5, now=due)
        self.assertEqual(res_u.get("shredded", 0), 0)
        self.assertFalse(self._queue_row(t5, r_und["card_id"]).content_shredded)
        self.assertTrue(
            any("active_understanding" in d["reasons"] for d in res_u.get("held_details", []))
        )

        # (b) Concurrent record_step uncommitted -> sweep skips; after commit -> BOTH DEKs shred
        r_conc = intake_report(
            conn_actor,
            tenant_id=t5,
            source_channel="member_web",
            reporter_ref="member-w2-conc@example.edu",
            verification_tier="authenticated_member",
            content_text="W2 concurrent record_step report.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        with conn_actor.transaction():
            self._record_prose(
                conn_actor,
                tenant_id=t5,
                card_id=r_conc["card_id"],
                report_id=r_conc["report_id"],
                rationale="Concurrent paraphrase must not survive shred.",
            )
            res_mid = retention.sweep_retention(conn_worker, tenant_id=t5, now=due)
            self.assertEqual(res_mid.get("shredded", 0), 0)
            self.assertGreaterEqual(res_mid.get("skipped_locked", 0), 1)
        res_both = retention.sweep_retention(conn_worker, tenant_id=t5, now=due)
        self.assertEqual(res_both.get("shredded"), 1)
        live_deks_conc = self._q(
            conn_worker,
            "SELECT count(*) FROM spine.dek_registry "
            "WHERE tenant_id = %s AND card_id = %s::uuid AND shredded_at IS NULL",
            t5,
            r_conc["card_id"],
        )[0][0]
        self.assertEqual(live_deks_conc, 0)
        self.assertEqual(
            self._q(
                conn_worker,
                "SELECT prose FROM spine.ai_prose "
                "WHERE tenant_id = %s AND card_id = %s::uuid",
                t5,
                r_conc["card_id"],
            ),
            [({},)],
        )

        # (c) Late record_step AFTER report_content shredded before any U-step -> MUST WITHHOLD
        r_late = intake_report(
            conn_actor,
            tenant_id=t5,
            source_channel="member_web",
            reporter_ref="member-w2-late@example.edu",
            verification_tier="authenticated_member",
            content_text="W2 report shredded before any U-step ran.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        res_late_shred = retention.sweep_retention(conn_worker, tenant_id=t5, now=due)
        self.assertEqual(res_late_shred.get("shredded"), 1)
        self._record_prose(
            conn_actor,
            tenant_id=t5,
            card_id=r_late["card_id"],
            report_id=r_late["report_id"],
            rationale="Late paraphrase must be withheld once report_content is shredded.",
        )
        self.assertEqual(
            self._q(
                conn_worker,
                "SELECT count(*) FROM spine.ai_prose "
                "WHERE tenant_id = %s AND card_id = %s::uuid",
                t5,
                r_late["card_id"],
            )[0][0],
            0,
        )
        self.assertEqual(
            self._q(
                conn_worker,
                "SELECT count(*) FROM spine.dek_registry "
                "WHERE tenant_id = %s AND card_id = %s::uuid AND shredded_at IS NULL",
                t5,
                r_late["card_id"],
            )[0][0],
            0,
        )

        # (d) Partially-shredded recovery: report_content shredded while ai_prose still live -> swept!
        r_part = intake_report(
            conn_actor,
            tenant_id=t5,
            source_channel="member_web",
            reporter_ref="member-w2-part@example.edu",
            verification_tier="authenticated_member",
            content_text="W2 partially-shredded recovery report.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        self._record_prose(
            conn_actor,
            tenant_id=t5,
            card_id=r_part["card_id"],
            report_id=r_part["report_id"],
            rationale="Surviving paraphrase on partially-shredded slice.",
        )
        # Simulate pre-fix partial state: report_content marked shredded while ai_prose remains live
        with conn_actor.cursor() as cur:
            cur.execute(
                "UPDATE spine.dek_registry SET wrapped_dek = %s, shredded_at = now() "
                "WHERE tenant_id = %s AND card_id = %s::uuid "
                "AND data_class = 'report_content'",
                (b"", t5, r_part["card_id"]),
            )
            cur.execute(
                "UPDATE spine.reports SET content_text = '' "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                (t5, r_part["report_id"]),
            )
        res_rec = retention.sweep_retention(conn_worker, tenant_id=t5, now=due)
        self.assertEqual(res_rec.get("shredded"), 1)
        self.assertEqual(
            self._q(
                conn_worker,
                "SELECT count(*) FROM spine.dek_registry "
                "WHERE tenant_id = %s AND card_id = %s::uuid AND shredded_at IS NULL",
                t5,
                r_part["card_id"],
            )[0][0],
            0,
        )
        self.assertEqual(
            self._q(
                conn_worker,
                "SELECT prose FROM spine.ai_prose "
                "WHERE tenant_id = %s AND card_id = %s::uuid",
                t5,
                r_part["card_id"],
            ),
            [({},)],
        )

    def test_pg_w3_unconfessed_harm_correction_and_inflight_notice_hold_active_card(self):
        """[P0 W3] Live PG18 witness: unconfessed correction.issued (staged or sealed) and
        in-flight harm_correction notice hold non-reopened active cards."""
        t6 = "00000000-0000-4000-8000-000000000858"
        self._seed_campus(t6, "retention-854-w3", "w3-shield")
        app6 = self._app_conn(t6)

        retention.establish_retention_policy(
            app6,
            tenant_id=t6,
            policy_ref="w3-60s",
            retention_seconds=60,
            established_by="w3-shield",
            now=T0,
        )
        due = T0 + timedelta(minutes=10)

        # (a) Active card with STAGED unconfessed harm correction -> MUST HOLD
        r_hc = intake_report(
            app6,
            tenant_id=t6,
            source_channel="member_web",
            reporter_ref="member-w3-hc@example.edu",
            verification_tier="authenticated_member",
            content_text="W3 active card report with unconfessed harm correction.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        # Fold report.received first so issue_correction has a real event_id to point at
        b_fold = worker.beat(app6, tenant_id=t6, sign=self.sign, now=T0 + timedelta(seconds=10))
        self.assertEqual(b_fold["errors"], {}, b_fold)
        ev_id = str(
            self._q(
                app6,
                "SELECT event_id FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s::uuid "
                "AND literal = 'report.received'",
                t6,
                r_hc["card_id"],
            )[0][0]
        )
        # Fixture setup only: 0160 forbids non-superuser received -> active shortcut jumps.
        with self.admin.transaction():
            with self.admin.cursor() as acur:
                acur.execute("SELECT set_config('app.tenant_id', %s, true)", (t6,))
                acur.execute(
                    "UPDATE spine.cards SET base = 'active' "
                    "WHERE tenant_id = %s AND card_id = %s::uuid",
                    (t6, r_hc["card_id"]),
                )
        is_harm = correction.issue_correction(
            app6,
            tenant_id=t6,
            card_id=r_hc["card_id"],
            corrects_event_id=ev_id,
            reason="Fictional harm correction on active card.",
            actor_ref="w3-shield",
            harmed_recipients=["member-harmed-w3@example.edu"],
        )
        self.assertTrue(is_harm)

        # Before fold (staged correction.issued): sweep MUST HOLD
        res_staged = retention.sweep_retention(app6, tenant_id=t6, now=due)
        self.assertEqual(res_staged.get("shredded", 0), 0)
        self.assertFalse(self._queue_row(t6, r_hc["card_id"]).content_shredded)
        self.assertTrue(
            any("active_harm_correction" in d["reasons"] for d in res_staged.get("held_details", []))
        )

        # After fold (sealed unconfessed correction.issued on active card): beat MUST STILL HOLD
        b_sealed = worker.beat(app6, tenant_id=t6, sign=self.sign, now=due + timedelta(minutes=1))
        self.assertEqual(b_sealed["errors"], {}, b_sealed)
        self.assertEqual(b_sealed["retention"].get("shredded", 0), 0)
        self.assertFalse(self._queue_row(t6, r_hc["card_id"]).content_shredded)

        # (b) Active card with in-flight harm_correction notice -> MUST HOLD
        r_notice = intake_report(
            app6,
            tenant_id=t6,
            source_channel="member_web",
            reporter_ref="member-w3-notice@example.edu",
            verification_tier="authenticated_member",
            content_text="W3 active card with in-flight harm_correction notice.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        # Fixture setup only: 0160 forbids non-superuser received -> active shortcut jumps.
        with self.admin.transaction():
            with self.admin.cursor() as acur:
                acur.execute("SELECT set_config('app.tenant_id', %s, true)", (t6,))
                acur.execute(
                    "UPDATE spine.cards SET base = 'active' "
                    "WHERE tenant_id = %s AND card_id = %s::uuid",
                    (t6, r_notice["card_id"]),
                )
        with app6.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s::uuid, 0, 'unserved')",
                (t6, r_notice["card_id"]),
            )
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, "
                "owner_ref, harm_correction) VALUES (%s, %s::uuid, 0, 'draft', "
                "'w3-shield', true)",
                (t6, r_notice["card_id"]),
            )
        res_notice = retention.sweep_retention(app6, tenant_id=t6, now=due + timedelta(minutes=2))
        self.assertEqual(res_notice.get("shredded", 0), 0)
        self.assertFalse(self._queue_row(t6, r_notice["card_id"]).content_shredded)

    def test_pg_w4_poisoned_slice_isolated_healthy_slices_shred_same_beat(self):
        """[P1 W4] Live PG18 witness: a non-WORLD ValueError on slice 1 rolls back slice 1,
        emits zero-PII slice_errors, and shreds subsequent healthy slice 2 on the same beat."""
        t7 = "00000000-0000-4000-8000-000000000859"
        self._seed_campus(t7, "retention-854-w4", "w4-shield")
        app7 = self._app_conn(t7)

        retention.establish_retention_policy(
            app7,
            tenant_id=t7,
            policy_ref="w4-60s",
            retention_seconds=60,
            established_by="w4-shield",
            now=T0,
        )
        due = T0 + timedelta(minutes=10)

        r1 = intake_report(
            app7,
            tenant_id=t7,
            source_channel="member_web",
            reporter_ref="member-w4-poison@example.edu",
            verification_tier="authenticated_member",
            content_text="W4 first report on campus.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        r2 = intake_report(
            app7,
            tenant_id=t7,
            source_channel="member_web",
            reporter_ref="member-w4-healthy@example.edu",
            verification_tier="authenticated_member",
            content_text="W4 second report on campus.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        first_r, second_r = sorted([r1, r2], key=lambda x: x["card_id"])
        first_dek = str(
            self._q(
                app7,
                "SELECT dek_id FROM spine.dek_registry "
                "WHERE tenant_id = %s AND card_id = %s::uuid",
                t7,
                first_r["card_id"],
            )[0][0]
        )
        real_shred = envelope.shred_envelope

        def poison_first(conn, *, tenant_id: str, dek_id: str) -> None:
            if dek_id == first_dek:
                real_shred(conn, tenant_id=tenant_id, dek_id=dek_id)
                raise ValueError("member-w4-poison@example.edu secret failure detail")
            real_shred(conn, tenant_id=tenant_id, dek_id=dek_id)

        with mock.patch("packages.spine.retention.shred_envelope", side_effect=poison_first):
            b_w4 = worker.beat(app7, tenant_id=t7, sign=self.sign, now=due)

        self.assertEqual(set(b_w4["errors"]), {"retention"}, b_w4)
        self.assertIn("ValueError", b_w4["errors"]["retention"])
        self.assertNotIn("member-w4-poison", b_w4["errors"]["retention"])
        self.assertEqual(b_w4["retention"].get("failed_slices"), 1)
        self.assertEqual(
            b_w4["retention"].get("slice_errors"),
            [{"card_id": first_r["card_id"], "error_type": "ValueError"}],
        )
        self.assertNotIn("member-w4-poison", json.dumps(b_w4["retention"]))
        self.assertEqual(b_w4["retention"].get("shredded"), 1)
        # First rolled back (still readable); second shredded cleanly on the SAME beat!
        self.assertFalse(self._queue_row(t7, first_r["card_id"]).content_shredded)
        self.assertTrue(self._queue_row(t7, second_r["card_id"]).content_shredded)

    def test_pg_w5_untrusted_scope_kind_two_person_review_and_backfill_alignment(self):
        """[P2 W5] Live PG18 witness: untrusted scope->>'kind' never interpolated into spine.events,
        non-dict two_person_review rejected, and backfill aligns clock start with arrived_at."""
        t8 = "00000000-0000-4000-8000-000000000860"
        self._seed_campus(t8, "retention-854-w5", "w5-shield")
        app8 = self._app_conn(t8)

        # (a) Non-dict two_person_review refused
        with self.assertRaises(ValueError):
            retention.place_legal_hold(
                app8,
                tenant_id=t8,
                scope={"kind": "tenant"},
                placed_by="w5-shield",
                reason="Fictional hold with bad review payload.",
                two_person_review=["not", "a", "dict"],  # type: ignore[arg-type]
                now=T0,
            )

        # (b) Pre-policy report -> backfilled clock anchors strictly to server received_at (#3143)
        pre_r = intake_report(
            app8,
            tenant_id=t8,
            source_channel="member_web",
            reporter_ref="member-w5@example.edu",
            verification_tier="authenticated_member",
            content_text="W5 pre-policy report testing backfill and constant hold reason.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        pre_r_recv = self._q(
            app8,
            "SELECT received_at FROM spine.reports "
            "WHERE tenant_id = %s AND report_id = %s::uuid",
            t8,
            pre_r["report_id"],
        )[0][0]
        retention.establish_retention_policy(
            app8,
            tenant_id=t8,
            policy_ref="w5-7d",
            retention_seconds=7 * 86400,
            established_by="w5-shield",
            now=T0,
        )
        # Insert an untrusted unknown-kind legal hold row directly
        with app8.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.legal_holds (tenant_id, scope, placed_by, placed_at) "
                "VALUES (%s, %s, 'w5-shield', %s)",
                (t8, json.dumps({"kind": "attacker-pii@example.edu"}), T0),
            )
        b_w5 = worker.beat(
            app8, tenant_id=t8, sign=self.sign, now=pre_r_recv + timedelta(days=8)
        )
        self.assertEqual(b_w5["errors"], {}, b_w5)
        self.assertEqual(b_w5["retention"].get("attached"), 1)
        self.assertEqual(b_w5["retention"].get("shredded", 0), 0)
        self.assertEqual(b_w5["retention"].get("held"), 1)

        # Backfilled clock anchored strictly to server received_at + 7d (#3143)
        exp = self._q(
            app8,
            "SELECT expires_at FROM spine.retention_clocks "
            "WHERE tenant_id = %s AND subject_ref = %s",
            t8,
            retention.report_subject_ref(pre_r["report_id"]),
        )[0][0]
        self.assertEqual(exp, pre_r_recv + timedelta(days=7))

        # Sealed retention.clock_paused uses constant reason and NEVER leaks untrusted kind
        paused_payload = self._q(
            app8,
            "SELECT payload FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s::uuid "
            "AND literal = 'retention.clock_paused'",
            t8,
            pre_r["card_id"],
        )[0][0]
        self.assertIn("legal_hold:unknown_scope_kind_fail_closed", paused_payload["reasons"])
        self.assertNotIn("attacker-pii@example.edu", json.dumps(paused_payload))

    def test_pg_f1_waiting_alarm_in_intake_overflow_and_member_web_lock(self):
        """[P0 F1] Live PG18 witness: concurrent member_web door lock skips slice, and
        undrained queued emergency appeal in spine.intake_overflow holds until drained."""
        t9 = "00000000-0000-4000-8000-000000000861"
        self._seed_campus(t9, "retention-854-f1", "f1-shield")
        conn_door = self._app_conn(t9)
        conn_worker = self._app_conn(t9)

        retention.establish_retention_policy(
            conn_door,
            tenant_id=t9,
            policy_ref="f1-60s",
            retention_seconds=60,
            established_by="f1-shield",
            now=T0,
        )
        due = T0 + timedelta(minutes=10)
        rep = intake_report(
            conn_door,
            tenant_id=t9,
            source_channel="member_web",
            reporter_ref="member-f1@example.edu",
            verification_tier="authenticated_member",
            content_text="F1 report subject to queued emergency appeal at web door cap.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )

        # (a) Uncommitted door write holding {t9}:member_web -> worker skips (zero spoliation)
        with conn_door.transaction():
            with conn_door.cursor() as cur:
                cur.execute(
                    "SELECT pg_advisory_xact_lock(hashtext(%s))",
                    (f"{t9}:member_web",),
                )
                cur.execute(
                    "INSERT INTO spine.intake_overflow (tenant_id, payload, priority) "
                    "VALUES (%s, %s, 'tripwire_lexicon') RETURNING overflow_id",
                    (
                        t9,
                        json.dumps({
                            "source_channel": "member_web",
                            "reporter_ref": "member-f1@example.edu",
                            "verification_tier": "unverified",
                            "content_text": "Smoke in the stairwell now.",
                            "provenance": {
                                "source": "member_web",
                                "chain": "direct",
                                "time": (T0 + timedelta(seconds=30)).isoformat(),
                            },
                            "occurred_at": None,
                            "appeal": {"where": None, "when": None, "report_id": rep["report_id"]},
                        }),
                    ),
                )
                overflow_id = str(cur.fetchone()[0])
            res_mid = retention.sweep_retention(conn_worker, tenant_id=t9, now=due)
            self.assertEqual(res_mid.get("shredded", 0), 0)
            self.assertGreaterEqual(res_mid.get("skipped_locked", 0), 1)

        # (b) After commit, undrained overflow row holds slice with waiting_alarm
        res_held = retention.sweep_retention(conn_worker, tenant_id=t9, now=due)
        self.assertEqual(res_held.get("shredded", 0), 0)
        self.assertEqual(res_held.get("held"), 1)
        self.assertIn("waiting_alarm", res_held["held_details"][0]["reasons"])
        self.assertFalse(self._queue_row(t9, rep["card_id"]).content_shredded)

        # (c) Once overflow row is drained (and no appeal/overlay remains), slice shreds cleanly
        with conn_door.cursor() as cur:
            cur.execute(
                "UPDATE spine.intake_overflow SET drained_at = now() "
                "WHERE tenant_id = %s AND overflow_id = %s::uuid",
                (t9, overflow_id),
            )
        res_done = retention.sweep_retention(
            conn_worker, tenant_id=t9, now=due + timedelta(minutes=1)
        )
        self.assertEqual(res_done.get("shredded"), 1)
        self.assertTrue(self._queue_row(t9, rep["card_id"]).content_shredded)

    # ── #2917: a contest the queue could not file is set aside, not answered ──

    def _due_report(self, conn, tenant_id: str, reporter_ref: str, text: str) -> dict:
        """A report whose 60 seconds are long over at `T0 + 10 minutes`."""
        return intake_report(
            conn,
            tenant_id=tenant_id,
            source_channel="member_web",
            reporter_ref=reporter_ref,
            verification_tier="authenticated_member",
            content_text=text,
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )

    def _words(self, conn, tenant_id: str, report_id: str) -> str:
        return self._q(
            conn,
            "SELECT content_text FROM spine.reports "
            "WHERE tenant_id = %s AND report_id = %s::uuid",
            tenant_id,
            report_id,
        )[0][0]

    def _contest_in_a_flood(self, conn, tenant_id: str, report_id: str) -> None:
        """Her emergency contest of `report_id`, at its door, past the door's cap: it waits
        in the queue."""
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            out = appeal.submit_appeal(
                conn,
                tenant_id=tenant_id,
                by=None,
                words="There is smoke in the stairwell and someone is trapped.",
                provenance={
                    "source": "member_web",
                    "chain": "direct",
                    "time": (T0 + timedelta(seconds=30)).isoformat(),
                },
                receipt=receipt_door.token(tenant_id, report_id),
            )
        self.assertEqual(out["disposition"], "queued")

    def _campus_is_fictional(self, tenant_id: str, value: bool) -> None:
        """A contest is filed on a fictional campus only (`appeal._proved`), so a drain that
        runs while the flag is off cannot file the ones that already wait."""
        with self.admin.cursor() as cur:
            cur.execute(
                "UPDATE spine.tenants SET synthetic = %s WHERE tenant_id = %s",
                (value, tenant_id),
            )

    def test_pg_2917_a_set_aside_contest_holds_for_as_long_as_its_row_is_open(self):
        """Door, queue, drain, sweep: while her contest is set aside the sweep reports her
        report as held (not as a failure), and a report nobody contests is erased on time.
        Once the row is closed, and nothing else holds her report, its clock runs again. The
        row is closed here by hand: what a re-admission makes of her contest is not asked."""
        t = "00000000-0000-4000-8000-000000291701"
        self._seed_campus(t, "retention-2917-a", "q1-shield")
        door, worker_conn = self._app_conn(t), self._app_conn(t)
        retention.establish_retention_policy(
            door, tenant_id=t, policy_ref="q1-60s", retention_seconds=60,
            established_by="q1-shield", now=T0,
        )
        hers = self._due_report(door, t, "member-q1@example.edu", "The report she contests.")
        plain = self._due_report(door, t, "member-q2@example.edu", "A report nobody contests.")
        self._contest_in_a_flood(door, t, hers["report_id"])

        due = T0 + timedelta(minutes=10)
        self._campus_is_fictional(t, False)
        try:
            # The drain moves the contest in one transaction, under the door's lock: a sweep
            # that runs meanwhile finds the lock taken and touches nothing.
            with door.transaction():
                with door.cursor() as cur:
                    cur.execute(
                        "SELECT pg_advisory_xact_lock(hashtext(%s))", (f"{t}:member_web",)
                    )
                with damper._locked_tx_scope(door):
                    self.assertEqual(
                        damper.drain_overflow(
                            door, tenant_id=t, source_channel="member_web", limit=1
                        ),
                        [],
                    )
                meanwhile = retention.sweep_retention(worker_conn, tenant_id=t, now=due)
                self.assertEqual(meanwhile, {"skipped_locked": 2})
        finally:
            self._campus_is_fictional(t, True)

        [(qid, source, reason, contested)] = self._q(
            door,
            "SELECT quarantine_id::text, staging_row->>'source', reason, "
            "staging_row->'payload'->'appeal'->>'report_id' "
            "FROM spine.staging_quarantine WHERE tenant_id = %s AND reconciled_at IS NULL",
            t,
        )
        self.assertEqual(source, damper.INTAKE_SOURCE)
        self.assertIn("NotYours", reason)
        self.assertEqual(contested, hers["report_id"])
        self.assertEqual(
            self._q(
                door,
                "SELECT count(*) FROM spine.intake_overflow "
                "WHERE tenant_id = %s AND drained_at IS NULL",
                t,
            ),
            [(0,)],
        )

        kept = retention.sweep_retention(worker_conn, tenant_id=t, now=due)
        self.assertEqual((kept.get("held"), kept.get("shredded")), (1, 1), kept)
        [detail] = kept["held_details"]
        self.assertEqual(detail["report_id"], hers["report_id"])
        self.assertEqual(detail["reasons"], ["active_appeal"])
        self.assertEqual(self._words(door, t, hers["report_id"]), "The report she contests.")
        self.assertEqual(self._words(door, t, plain["report_id"]), "")

        closed = self._q(
            door,
            "UPDATE spine.staging_quarantine SET reconciled_at = now(), "
            "reconciled_by = %s, reconciled_reason = %s "
            "WHERE tenant_id = %s AND quarantine_id = %s RETURNING quarantine_id",
            "q1-shield",
            "Closed by hand in this test.",
            t,
            qid,
        )
        self.assertEqual(len(closed), 1)
        after = retention.sweep_retention(
            worker_conn, tenant_id=t, now=due + timedelta(minutes=1)
        )
        self.assertEqual((after.get("resumed"), after.get("held")), (1, None), after)
        self.assertEqual(self._words(door, t, hers["report_id"]), "")

    def test_pg_2917_a_set_aside_contest_holds_the_other_reports_on_its_card(self):
        """An open contest and a queued one hold every report on the card; so does one set
        aside. Bob contests; Alice's report, on the same card, is the one that is due."""
        t = "00000000-0000-4000-8000-000000291702"
        self._seed_campus(t, "retention-2917-b", "q2-shield")
        door = self._app_conn(t)
        retention.establish_retention_policy(
            door, tenant_id=t, policy_ref="q2-60s", retention_seconds=60,
            established_by="q2-shield", now=T0,
        )
        alice = self._due_report(door, t, "alice-q@example.edu", "Alice's report.")
        envelope.ensure_envelope(
            door, tenant_id=t, person_ref="bob-q@example.edu",
            data_class="report_content", card_id=alice["card_id"],
        )
        [(bob,)] = self._q(
            door,
            "INSERT INTO spine.reports (tenant_id, card_id, source_channel, reporter_ref, "
            "verification_tier, content_text, provenance, intake_priority) VALUES "
            "(%s, %s::uuid, 'member_web', 'bob-q@example.edu', 'authenticated_member', "
            "'Bob''s report on the same card.', %s, 'normal') RETURNING report_id::text",
            t,
            alice["card_id"],
            json.dumps({"source": "member_web", "chain": "direct", "time": T0.isoformat()}),
        )
        self._contest_in_a_flood(door, t, bob)
        self._campus_is_fictional(t, False)
        try:
            damper.drain_overflow(door, tenant_id=t, source_channel="member_web", limit=1)
        finally:
            self._campus_is_fictional(t, True)

        out = retention.sweep_retention(door, tenant_id=t, now=T0 + timedelta(minutes=10))
        self.assertEqual(out.get("shredded", 0), 0, out)
        self.assertIn(
            (alice["report_id"], ["active_appeal"]),
            [(d["report_id"], d["reasons"]) for d in out["held_details"]],
        )
        self.assertEqual(self._words(door, t, alice["report_id"]), "Alice's report.")

    def test_pg_2917_the_statement_reads_every_spelling_on_postgres(self):
        """The one statement both the sweep and the shred ask, as `spine_app`."""
        t = "00000000-0000-4000-8000-000000291703"
        self._seed_campus(t, "retention-2917-c", "q3-shield")
        app = self._app_conn(t)
        mine = self._due_report(app, t, "member-q3@example.edu", "Contested.")
        rid, cid = mine["report_id"], mine["card_id"]
        for label, contest, covers in (
            ("the door's own row", {"where": None, "when": None, "report_id": rid}, True),
            ("32 digits, upper case", {"report_id": rid.replace("-", "").upper()}, True),
            ("braces", {"report_id": "{" + rid + "}"}, True),
            ("urn and white space", {"report_id": f" urn:uuid: {rid}\t"}, True),
            ("the card alone", {"card_id": cid}, True),
            ("inside emergency", {"emergency": {"card_id": cid.upper()}}, True),
            ("inside any other key", {"note": [{"where": rid}]}, True),
            ("a report, and a place", {"where": "Loop Hall", "when": None, "report_id": rid}, True),
            ("text, not an object", f"report:{rid}", True),
            ("a list", [rid], True),
            ("a number", 7, False),
            ("un-anchored", {"where": "Loop Hall", "when": "Monday", "report_id": None}, False),
            ("ids typed as a place", {"where": f"{rid} {cid}", "when": None, "report_id": None},
             False),
            ("ids typed as a time", {"where": None, "when": f"{rid} {cid}", "report_id": None},
             False),
            ("names nothing", {"report_id": "not-an-id"}, False),
            ("another report", {"report_id": "00000000-0000-4000-8000-0000000fffff"}, False),
        ):
            with self.subTest(label), app.transaction(force_rollback=True), app.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, reason) "
                    "VALUES (%s, %s, 'fixture')",
                    (t, json.dumps({
                        "source": damper.INTAKE_SOURCE,
                        "payload": {"source_channel": "member_web", "appeal": contest},
                    })),
                )
                self.assertIs(
                    envelope._set_aside_appeal_covers(cur, tenant_id=t, card_id=cid), covers
                )

    def test_pg_f2_ended_harm_correction_with_unreached_people_holds_active_card(self):
        """[P0 F2] Live PG18 witness: ended harm_correction notice with confession_told_first
        holding blocks shredding on non-reopened active card."""
        t10 = "00000000-0000-4000-8000-000000000862"
        self._seed_campus(t10, "retention-854-f2", "f2-shield")
        app10 = self._app_conn(t10)

        retention.establish_retention_policy(
            app10,
            tenant_id=t10,
            policy_ref="f2-60s",
            retention_seconds=60,
            established_by="f2-shield",
            now=T0,
        )
        due = T0 + timedelta(minutes=10)
        rep = intake_report(
            app10,
            tenant_id=t10,
            source_channel="member_web",
            reporter_ref="member-f2@example.edu",
            verification_tier="authenticated_member",
            content_text="F2 active card with ended harm_correction confession still unreached.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        # Fixture setup only: 0160 forbids non-superuser received -> active shortcut jumps.
        with self.admin.transaction():
            with self.admin.cursor() as acur:
                acur.execute("SELECT set_config('app.tenant_id', %s, true)", (t10,))
                acur.execute(
                    "UPDATE spine.cards SET base = 'active' "
                    "WHERE tenant_id = %s AND card_id = %s::uuid",
                    (t10, rep["card_id"]),
                )
        with app10.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s::uuid, 0, 'served')",
                (t10, rep["card_id"]),
            )
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, "
                "owner_ref, harm_correction) VALUES (%s, %s::uuid, 0, 'expired', "
                "'f2-shield', true)",
                (t10, rep["card_id"]),
            )

        res = retention.sweep_retention(app10, tenant_id=t10, now=due)
        self.assertEqual(res.get("shredded", 0), 0)
        self.assertEqual(res.get("held"), 1)
        self.assertIn("active_harm_correction", res["held_details"][0]["reasons"])
        self.assertFalse(self._queue_row(t10, rep["card_id"]).content_shredded)

    def test_pg_f3_f4a_f4b_f6_contract_uppercase_appeal_direct_shred_and_overflow_backfill(self):
        """[P0 F3/F4A/F4B, P1 F6] Live PG18 witnesses: connection contract enforcement,
        uppercase hex tenant_id appeal lock parity, direct shred_envelope vs record_step
        serialization, pre-policy partial-slice backfill, and extreme ISO offset backfill."""
        t11 = "a1b2c3d4-e5f6-4000-8000-000000000863"
        self._seed_campus(t11, "retention-854-f346", "f3-shield")
        conn_actor = self._app_conn(t11)
        conn_worker = self._app_conn(t11)

        # --- PG-F3: connection contract (autocommit=False, INTRANS, REPEATABLE READ) ---
        conn_no_ac = psycopg.connect(
            f"postgresql://spine_app:retention-854-test@127.0.0.1:"
            f"{db_util.PORT}/postgres",
            autocommit=False,
        )
        self.addCleanup(conn_no_ac.close)
        with conn_no_ac.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t11,))
        conn_no_ac.commit()
        with self.assertRaisesRegex(ValueError, "autocommit"):
            retention.sweep_retention(conn_no_ac, tenant_id=t11, now=T0)

        with conn_worker.transaction():
            with self.assertRaisesRegex(ValueError, "transaction"):
                retention.sweep_retention(conn_worker, tenant_id=t11, now=T0)

        conn_rr = self._app_conn(t11)
        conn_rr.isolation_level = psycopg.IsolationLevel.REPEATABLE_READ
        with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
            retention.sweep_retention(conn_rr, tenant_id=t11, now=T0)
        with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
            retention.place_legal_hold(
                conn_rr,
                tenant_id=t11,
                scope={"kind": "tenant"},
                placed_by="f3-shield",
                reason="Fictional hold under repeatable read.",
                now=T0,
            )

        # --- PG-F4B (pre-policy partial slice) + PG-F6 (extreme ISO provenance.time) ---
        r_partial = intake_report(
            conn_actor,
            tenant_id=t11,
            source_channel="member_web",
            reporter_ref="member-f4b-part@example.edu",
            verification_tier="authenticated_member",
            content_text="F4B pre-policy report with surviving ai_prose.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        self._record_prose(
            conn_actor,
            tenant_id=t11,
            card_id=r_partial["card_id"],
            report_id=r_partial["report_id"],
            rationale="Surviving pre-policy ai_prose paraphrase.",
        )
        with conn_actor.cursor() as cur:
            cur.execute(
                "UPDATE spine.dek_registry SET wrapped_dek = %s, shredded_at = now() "
                "WHERE tenant_id = %s AND card_id = %s::uuid AND data_class = 'report_content'",
                (b"", t11, r_partial["card_id"]),
            )
            cur.execute(
                "UPDATE spine.reports SET content_text = '' "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                (t11, r_partial["report_id"]),
            )
        r_extreme = intake_report(
            conn_actor,
            tenant_id=t11,
            source_channel="member_web",
            reporter_ref="member-f6-extreme@example.edu",
            verification_tier="authenticated_member",
            content_text="F6 report with extreme provenance time offset.",
            intake_priority="normal",
            provenance={
                "source": "member_web",
                "chain": "direct",
                "time": "9999-12-31T23:59:59-05:00",
            },
        )
        retention.establish_retention_policy(
            conn_actor,
            tenant_id=t11,
            policy_ref="f346-60s",
            retention_seconds=60,
            established_by="f3-shield",
            now=T0,
        )
        r_part_recv = self._q(
            conn_worker,
            "SELECT received_at FROM spine.reports "
            "WHERE tenant_id = %s AND report_id = %s::uuid",
            t11,
            r_partial["report_id"],
        )[0][0]
        r_ext_recv = self._q(
            conn_worker,
            "SELECT received_at FROM spine.reports "
            "WHERE tenant_id = %s AND report_id = %s::uuid",
            t11,
            r_extreme["report_id"],
        )[0][0]
        due = T0 + timedelta(minutes=10)
        bf_due = max(T0, r_part_recv, r_ext_recv) + timedelta(minutes=10)
        res_bf = retention.sweep_retention(conn_worker, tenant_id=t11, now=bf_due)
        self.assertEqual(res_bf.get("attached"), 2)
        self.assertGreaterEqual(res_bf.get("shredded", 0), 1)
        # Surviving pre-policy ai_prose DEK is now shredded!
        self.assertEqual(
            self._q(
                conn_worker,
                "SELECT count(*) FROM spine.dek_registry "
                "WHERE tenant_id = %s AND card_id = %s::uuid AND shredded_at IS NULL",
                t11,
                r_partial["card_id"],
            )[0][0],
            0,
        )
        # Extreme provenance.time report anchored cleanly to received_at + 60s without OverflowError
        self.assertEqual(
            self._q(
                conn_worker,
                "SELECT expires_at FROM spine.retention_clocks "
                "WHERE tenant_id = %s AND subject_ref = %s",
                t11,
                retention.report_subject_ref(r_extreme["report_id"]),
            ),
            [(r_ext_recv + timedelta(seconds=60),)],
        )

        # --- PG-F4A: open_appeal (uppercase hex tenant_id) serializes cleanly with sweep_retention ---
        r_f4a = intake_report(
            conn_actor,
            tenant_id=t11,
            source_channel="member_web",
            reporter_ref="member-f4a@example.edu",
            verification_tier="authenticated_member",
            content_text="F4A report contested via open_appeal.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        with conn_actor.transaction():
            appeal.open_appeal(
                conn_actor,
                tenant_id=t11.upper(),
                by=None,
                words="Routine calm question contesting this report.",
                report_id=r_f4a["report_id"],
                provenance={
                    "source": "member_web",
                    "chain": "direct",
                    "time": (T0 + timedelta(seconds=30)).isoformat(),
                },
            )
            res_f4a_mid = retention.sweep_retention(conn_worker, tenant_id=t11, now=due)
            self.assertEqual(res_f4a_mid.get("shredded", 0), 0)
            self.assertGreaterEqual(res_f4a_mid.get("skipped_locked", 0), 1)
        self.assertFalse(self._queue_row(t11, r_f4a["card_id"]).content_shredded)

        # --- PG-F4B (direct shred_envelope vs concurrent record_step serialization) ---
        r_direct = intake_report(
            conn_actor,
            tenant_id=t11,
            source_channel="member_web",
            reporter_ref="member-f4b-direct@example.edu",
            verification_tier="authenticated_member",
            content_text="F4B direct shred_envelope serialized with record_step.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        direct_dek = str(
            self._q(
                conn_actor,
                "SELECT dek_id FROM spine.dek_registry "
                "WHERE tenant_id = %s AND card_id = %s::uuid",
                t11,
                r_direct["card_id"],
            )[0][0]
        )
        shred_done = threading.Event()
        shred_err: list[Exception] = []

        def run_direct_shred():
            try:
                envelope.shred_envelope(
                    conn_worker, tenant_id=t11, dek_id=direct_dek
                )
            except Exception as exc:  # noqa: BLE001
                shred_err.append(exc)
            finally:
                shred_done.set()

        with conn_actor.transaction():
            self._record_prose(
                conn_actor,
                tenant_id=t11,
                card_id=r_direct["card_id"],
                report_id=r_direct["report_id"],
                rationale="Direct shred must wait for this record_step then erase it.",
            )
            st = threading.Thread(target=run_direct_shred)
            st.start()
            waited = False
            for _ in range(100):
                w = self._q(
                    self.admin,
                    "SELECT count(*) FROM pg_locks "
                    "WHERE locktype = 'advisory' AND NOT granted",
                )[0][0]
                if w >= 1:
                    waited = True
                    break
                threading.Event().wait(0.02)
            self.assertTrue(waited, "direct shred_envelope must block on slice advisory lock")
        st.join(timeout=10)
        self.assertTrue(shred_done.is_set())
        self.assertEqual(shred_err, [])
        # Both report_content and ai_prose erased atomically!
        self.assertEqual(
            self._q(
                conn_worker,
                "SELECT count(*) FROM spine.dek_registry "
                "WHERE tenant_id = %s AND card_id = %s::uuid AND shredded_at IS NULL",
                t11,
                r_direct["card_id"],
            )[0][0],
            0,
        )
        self.assertEqual(
            self._q(
                conn_worker,
                "SELECT prose FROM spine.ai_prose "
                "WHERE tenant_id = %s AND card_id = %s::uuid",
                t11,
                r_direct["card_id"],
            ),
            [({},)],
        )

    def test_pg_r2_1_concurrent_issue_correction_and_compose_harm_correction_no_spoliation(self):
        """[P0 R2-1] Live PG18 concurrency witnesses: uncommitted issue_correction(harmed)
        and compose_notice(harm_correction=True) hold spine.cards FOR NO KEY UPDATE so
        sweep_retention skips instead of shredding harm-correction evidence."""
        t12 = "00000000-0000-4000-8000-000000000864"
        self._seed_campus(t12, "retention-854-r2-1", "r2-shield")
        conn_actor = self._app_conn(t12)
        conn_worker = self._app_conn(t12)

        retention.establish_retention_policy(
            conn_actor,
            tenant_id=t12,
            policy_ref="r2-1-60s",
            retention_seconds=60,
            established_by="r2-shield",
            now=T0,
        )
        due = T0 + timedelta(minutes=10)

        # --- PG-R2-1a: concurrent uncommitted issue_correction(harmed) ---
        r_ic = intake_report(
            conn_actor,
            tenant_id=t12,
            source_channel="member_web",
            reporter_ref="member-r2-1a@example.edu",
            verification_tier="authenticated_member",
            content_text="R2-1a active card evidence protected during concurrent issue_correction.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        b_fold = worker.beat(conn_worker, tenant_id=t12, sign=self.sign, now=T0 + timedelta(seconds=10))
        self.assertEqual(b_fold["errors"], {}, b_fold)
        ev_id = str(
            self._q(
                conn_actor,
                "SELECT event_id FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s::uuid "
                "AND literal = 'report.received'",
                t12,
                r_ic["card_id"],
            )[0][0]
        )
        # Fixture setup only: 0160 forbids non-superuser received -> active shortcut jumps.
        with self.admin.transaction():
            with self.admin.cursor() as acur:
                acur.execute("SELECT set_config('app.tenant_id', %s, true)", (t12,))
                acur.execute(
                    "UPDATE spine.cards SET base = 'active' "
                    "WHERE tenant_id = %s AND card_id = %s::uuid",
                    (t12, r_ic["card_id"]),
                )
        with conn_actor.transaction():
            is_harm = correction.issue_correction(
                conn_actor,
                tenant_id=t12,
                card_id=r_ic["card_id"],
                corrects_event_id=ev_id,
                reason="Fictional concurrent harm correction R2-1a.",
                actor_ref="r2-shield",
                harmed_recipients=["member-harmed-r2-1a@example.edu"],
            )
            self.assertTrue(is_harm)
            res_ic_mid = retention.sweep_retention(conn_worker, tenant_id=t12, now=due)
            self.assertEqual(res_ic_mid.get("shredded", 0), 0)
            self.assertGreaterEqual(res_ic_mid.get("skipped_locked", 0), 1)
        res_ic_after = retention.sweep_retention(conn_worker, tenant_id=t12, now=due)
        self.assertEqual(res_ic_after.get("shredded", 0), 0)
        self.assertFalse(self._queue_row(t12, r_ic["card_id"]).content_shredded)

        # --- PG-R2-1b: concurrent uncommitted compose_notice(harm_correction=True) ---
        r_cn = intake_report(
            conn_actor,
            tenant_id=t12,
            source_channel="member_web",
            reporter_ref="member-r2-1b@example.edu",
            verification_tier="authenticated_member",
            content_text="R2-1b active card evidence protected during concurrent compose_notice.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        release_id = str(
            self._q(self.admin, "SELECT release_id FROM spine.releases LIMIT 1")[0][0]
        )
        # Fixture setup only: 0160 forbids non-superuser received -> active shortcut jumps.
        with self.admin.transaction():
            with self.admin.cursor() as acur:
                acur.execute("SELECT set_config('app.tenant_id', %s, true)", (t12,))
                acur.execute(
                    "UPDATE spine.cards SET base = 'active' "
                    "WHERE tenant_id = %s AND card_id = %s::uuid",
                    (t12, r_cn["card_id"]),
                )
        with conn_actor.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s::uuid, 0, 'unserved')",
                (t12, r_cn["card_id"]),
            )
            cur.execute(
                "INSERT INTO spine.impact_snapshots "
                "(tenant_id, card_id, criteria_version, graph_release_ref, "
                " memberships_digest, threshold_versions, recipient_count, harm_correction) "
                "VALUES (%s, %s::uuid, 'v1', %s, %s, %s, 1, true)",
                (t12, r_cn["card_id"], release_id, b"\x00" * 32, json.dumps({})),
            )
        with conn_actor.transaction():
            compose.compose_notice(
                conn_actor,
                tenant_id=t12,
                card_id=r_cn["card_id"],
                audience_idx=0,
                owner_ref="r2-shield",
                entities=[],
                urgency="urgent",
                safety_adjacent=True,
                harm_correction=True,
            )
            res_cn_mid = retention.sweep_retention(conn_worker, tenant_id=t12, now=due)
            self.assertEqual(res_cn_mid.get("shredded", 0), 0)
            self.assertGreaterEqual(res_cn_mid.get("skipped_locked", 0), 1)
        res_cn_after = retention.sweep_retention(conn_worker, tenant_id=t12, now=due)
        self.assertEqual(res_cn_after.get("shredded", 0), 0)
        self.assertFalse(self._queue_row(t12, r_cn["card_id"]).content_shredded)

    def test_pg_r2_2_r2_3_r2_5_pause_resume_contract_multireporter_alarm_and_hold_slice_lock(self):
        """[P0 R2-2, P1 R2-3, P2 R2-5] Live PG18 witnesses: REPEATABLE READ refusal and
        shred_envelope serialization on pause/resume, ai_prose-only pause/resume, multi-reporter
        card-wide intake_overflow waiting alarm, and place_legal_hold slice lock."""
        t13 = "00000000-0000-4000-8000-000000000865"
        self._seed_campus(t13, "retention-854-r2-235", "r2b-shield")
        conn_actor = self._app_conn(t13)
        conn_worker = self._app_conn(t13)

        retention.establish_retention_policy(
            conn_actor,
            tenant_id=t13,
            policy_ref="r2-235-60s",
            retention_seconds=60,
            established_by="r2b-shield",
            now=T0,
        )
        due = T0 + timedelta(minutes=10)

        # --- PG-R2-2a: REPEATABLE READ refused by pause_retention_clock & resume_retention_clock ---
        r_rr = intake_report(
            conn_actor,
            tenant_id=t13,
            source_channel="member_web",
            reporter_ref="member-r2-2a@example.edu",
            verification_tier="authenticated_member",
            content_text="R2-2a report testing REPEATABLE READ refusal on pause/resume.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        clk_rr = str(
            self._q(
                conn_actor,
                "SELECT clock_id FROM spine.retention_clocks "
                "WHERE tenant_id = %s AND subject_ref = %s",
                t13,
                retention.report_subject_ref(r_rr["report_id"]),
            )[0][0]
        )
        conn_rr = self._app_conn(t13)
        conn_rr.isolation_level = psycopg.IsolationLevel.REPEATABLE_READ
        with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
            retention.pause_retention_clock(
                conn_rr,
                tenant_id=t13,
                clock_id=clk_rr,
                cause="hold",
                paused_by="r2b-shield",
                reason="Fictional pause under repeatable read.",
                now=due,
            )
        with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
            retention.resume_retention_clock(
                conn_rr,
                tenant_id=t13,
                clock_id=clk_rr,
                resumed_by="r2b-shield",
                reason="Fictional resume under repeatable read.",
                now=due,
            )

        # --- PG-R2-2b (i): pause_retention_clock serializes with direct shred_envelope & refuses post-shred ---
        dek_rr = str(
            self._q(
                conn_actor,
                "SELECT dek_id FROM spine.dek_registry "
                "WHERE tenant_id = %s AND card_id = %s::uuid",
                t13,
                r_rr["card_id"],
            )[0][0]
        )
        pause_outcome: dict[str, object] = {}

        def run_pause():
            try:
                retention.pause_retention_clock(
                    conn_actor,
                    tenant_id=t13,
                    clock_id=clk_rr,
                    cause="hold",
                    paused_by="r2b-shield",
                    reason="Fictional concurrent pause during shred.",
                    now=due,
                )
                pause_outcome["ok"] = True
            except Exception as exc:  # noqa: BLE001
                pause_outcome["error"] = exc

        with conn_worker.transaction():
            envelope.shred_envelope(conn_worker, tenant_id=t13, dek_id=dek_rr)
            pt = threading.Thread(target=run_pause)
            pt.start()
            waited_p = False
            for _ in range(100):
                w = self._q(
                    self.admin,
                    "SELECT count(*) FROM pg_locks "
                    "WHERE locktype = 'advisory' AND NOT granted",
                )[0][0]
                if w >= 1:
                    waited_p = True
                    break
                threading.Event().wait(0.02)
            self.assertTrue(waited_p, "pause_retention_clock must serialize on slice advisory lock")
        pt.join(timeout=10)
        self.assertIsInstance(pause_outcome.get("error"), ValueError)
        self.assertIn("already shredded", str(pause_outcome["error"]))

        # --- PG-R2-2b (ii): partially shredded slice (report_content shredded, ai_prose live) can still pause & resume ---
        r_part = intake_report(
            conn_actor,
            tenant_id=t13,
            source_channel="member_web",
            reporter_ref="member-r2-2b-part@example.edu",
            verification_tier="authenticated_member",
            content_text="R2-2b partially shredded report with live ai_prose.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        self._record_prose(
            conn_actor,
            tenant_id=t13,
            card_id=r_part["card_id"],
            report_id=r_part["report_id"],
            rationale="Live ai_prose on partially shredded slice.",
        )
        with conn_actor.cursor() as cur:
            cur.execute(
                "UPDATE spine.dek_registry SET wrapped_dek = %s, shredded_at = now() "
                "WHERE tenant_id = %s AND card_id = %s::uuid AND data_class = 'report_content'",
                (b"", t13, r_part["card_id"]),
            )
            cur.execute(
                "UPDATE spine.reports SET content_text = '' "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                (t13, r_part["report_id"]),
            )
        clk_part = str(
            self._q(
                conn_actor,
                "SELECT clock_id FROM spine.retention_clocks "
                "WHERE tenant_id = %s AND subject_ref = %s",
                t13,
                retention.report_subject_ref(r_part["report_id"]),
            )[0][0]
        )
        p_part = retention.pause_retention_clock(
            conn_actor,
            tenant_id=t13,
            clock_id=clk_part,
            cause="hold",
            paused_by="r2b-shield",
            reason="Fictional pause preserving live ai_prose.",
            now=T0 + timedelta(seconds=30),
        )
        self.assertEqual(p_part["state"], "paused")
        res_part = retention.resume_retention_clock(
            conn_actor,
            tenant_id=t13,
            clock_id=clk_part,
            resumed_by="r2b-shield",
            reason="Fictional resume of live ai_prose.",
            now=T0 + timedelta(seconds=45),
        )
        self.assertEqual(res_part["state"], "running")

        # --- PG-R2-3: multi-reporter card — Bob's queued alarm in intake_overflow holds Alice's slice ---
        r_alice = intake_report(
            conn_actor,
            tenant_id=t13,
            source_channel="member_web",
            reporter_ref="alice-r2-3@example.edu",
            verification_tier="authenticated_member",
            content_text="Alice report on shared multi-reporter card.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        shared_card = r_alice["card_id"]
        with conn_actor.cursor() as cur:
            envelope.ensure_envelope(
                conn_actor,
                tenant_id=t13,
                person_ref="bob-r2-3@example.edu",
                data_class="report_content",
                card_id=shared_card,
            )
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "reporter_ref, verification_tier, content_text, provenance, "
                "intake_priority) VALUES (%s, %s::uuid, 'member_web', "
                "'bob-r2-3@example.edu', 'authenticated_member', "
                "'Bob co-report on shared card.', %s, 'normal') RETURNING report_id",
                (
                    t13,
                    shared_card,
                    json.dumps({"source": "member_web", "chain": "direct", "time": T0.isoformat()}),
                ),
            )
            rep_bob = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, priority) "
                "VALUES (%s, %s, 'tripwire_lexicon')",
                (
                    t13,
                    json.dumps({
                        "source_channel": "member_web",
                        "reporter_ref": "bob-r2-3@example.edu",
                        "verification_tier": "unverified",
                        "content_text": "Emergency smoke reported by Bob.",
                        "provenance": {"source": "member_web", "chain": "direct", "time": T0.isoformat()},
                        "occurred_at": None,
                        "appeal": {"where": None, "when": None, "report_id": rep_bob},
                    }),
                ),
            )
        # Put r_part under a hold so only r_alice's card is tested for waiting_alarm
        retention.pause_retention_clock(
            conn_actor,
            tenant_id=t13,
            clock_id=clk_part,
            cause="hold",
            paused_by="r2b-shield",
            reason="Keep r_part out of shred.",
            now=due,
        )
        res_multi = retention.sweep_retention(conn_worker, tenant_id=t13, now=due)
        self.assertEqual(res_multi.get("shredded", 0), 0)
        alice_details = [
            d for d in res_multi.get("held_details", [])
            if d["report_id"] == r_alice["report_id"]
        ]
        self.assertEqual(len(alice_details), 1)
        self.assertIn("waiting_alarm", alice_details[0]["reasons"])
        self.assertEqual(
            self._q(
                conn_worker,
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                t13,
                r_alice["report_id"],
            ),
            [("Alice report on shared multi-reporter card.",)],
        )

        # --- PG-R2-5: place_legal_hold acquires slice lock and serializes with direct shred_envelope ---
        r_r25 = intake_report(
            conn_actor,
            tenant_id=t13,
            source_channel="member_web",
            reporter_ref="member-r2-5@example.edu",
            verification_tier="authenticated_member",
            content_text="R2-5 report testing place_legal_hold vs direct shred_envelope.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        dek_r25 = str(
            self._q(
                conn_actor,
                "SELECT dek_id FROM spine.dek_registry "
                "WHERE tenant_id = %s AND card_id = %s::uuid",
                t13,
                r_r25["card_id"],
            )[0][0]
        )
        hold_outcome: dict[str, object] = {}

        def run_hold():
            try:
                retention.place_legal_hold(
                    conn_actor,
                    tenant_id=t13,
                    scope={"kind": "card", "card_id": r_r25["card_id"]},
                    placed_by="r2b-shield",
                    reason="Fictional hold racing direct shred_envelope.",
                    now=due,
                )
                hold_outcome["ok"] = True
            except Exception as exc:  # noqa: BLE001
                hold_outcome["error"] = exc

        with conn_worker.transaction():
            envelope.shred_envelope(conn_worker, tenant_id=t13, dek_id=dek_r25)
            ht = threading.Thread(target=run_hold)
            ht.start()
            waited_h = False
            for _ in range(100):
                w = self._q(
                    self.admin,
                    "SELECT count(*) FROM pg_locks "
                    "WHERE locktype = 'advisory' AND NOT granted",
                )[0][0]
                if w >= 1:
                    waited_h = True
                    break
                threading.Event().wait(0.02)
            self.assertTrue(waited_h, "place_legal_hold must block on slice advisory lock")
        ht.join(timeout=10)
        self.assertIsInstance(hold_outcome.get("error"), ValueError)
        self.assertIn("already shredded", str(hold_outcome["error"]))

    def test_pg_r3_1_uppercase_and_mixed_case_appeal_and_member_web_lock_parity(self):
        """[P0 R3-1] Live PG18 (`spine_app` + `FORCE RLS`) witnesses for consistent
        uppercase and mixed-case `SPINE_TENANT_ID` advisory-lock parity on both
        `{tenant_id}:member_web` (`appeal.submit_appeal`) and `{tenant_id}:appeal`
        (`appeal.open_appeal`)."""
        due = T0 + timedelta(minutes=10)
        prov_at_30s = {
            "source": "member_web",
            "chain": "direct",
            "time": (T0 + timedelta(seconds=30)).isoformat(),
        }

        # --- PG-R3-5a: consistent uppercase SPINE_TENANT_ID + appeal.submit_appeal queued emergency ---
        t_upper_a = "B2C3D4E5-F6A7-4000-8000-00000000A866"
        self._seed_campus(t_upper_a.lower(), "retention-854-r3-5a", "r3a-shield")
        c_actor_a = self._app_conn(t_upper_a)
        c_worker_a = self._app_conn(t_upper_a)
        retention.establish_retention_policy(
            c_actor_a,
            tenant_id=t_upper_a,
            policy_ref="r3-5a-60s",
            retention_seconds=60,
            established_by="r3a-shield",
            now=T0,
        )
        rep_5a = intake_report(
            c_actor_a,
            tenant_id=t_upper_a,
            source_channel="member_web",
            reporter_ref="member-r3-5a@example.edu",
            verification_tier="authenticated_member",
            content_text="R3-5a uppercase tenant report contested by queued emergency alarm.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        tok_5a = receipt_door.token(t_upper_a, rep_5a["report_id"])
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            with c_actor_a.transaction():
                out_5a = appeal.submit_appeal(
                    c_actor_a,
                    tenant_id=t_upper_a,
                    by=None,
                    words="There is smoke in the stairwell and someone is trapped.",
                    provenance=prov_at_30s,
                    receipt=tok_5a,
                )
                self.assertEqual(out_5a.get("disposition"), "queued")
                self.assertTrue(out_5a.get("overflow_id"))
                res_5a = retention.sweep_retention(c_worker_a, tenant_id=t_upper_a, now=due)
                self.assertEqual(res_5a.get("shredded", 0), 0)
                self.assertEqual(res_5a.get("skipped_locked"), 1)
        self.assertFalse(self._queue_row(t_upper_a, rep_5a["card_id"]).content_shredded)
        self.assertEqual(
            self._q(
                c_worker_a,
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                t_upper_a,
                rep_5a["report_id"],
            ),
            [("R3-5a uppercase tenant report contested by queued emergency alarm.",)],
        )
        res_5a_post = retention.sweep_retention(c_worker_a, tenant_id=t_upper_a, now=due)
        self.assertEqual(res_5a_post.get("shredded", 0), 0)
        self.assertEqual(res_5a_post.get("held"), 1)
        self.assertIn("waiting_alarm", res_5a_post["held_details"][0]["reasons"])

        # --- PG-R3-5b: consistent uppercase SPINE_TENANT_ID + appeal.open_appeal calm contest ---
        t_upper_b = "C3D4E5F6-A7B8-4000-8000-00000000B867"
        self._seed_campus(t_upper_b.lower(), "retention-854-r3-5b", "r3b-shield")
        c_actor_b = self._app_conn(t_upper_b)
        c_worker_b = self._app_conn(t_upper_b)
        retention.establish_retention_policy(
            c_actor_b,
            tenant_id=t_upper_b,
            policy_ref="r3-5b-60s",
            retention_seconds=60,
            established_by="r3b-shield",
            now=T0,
        )
        rep_5b = intake_report(
            c_actor_b,
            tenant_id=t_upper_b,
            source_channel="member_web",
            reporter_ref="member-r3-5b@example.edu",
            verification_tier="authenticated_member",
            content_text="R3-5b uppercase tenant report contested via open_appeal.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        with c_actor_b.transaction():
            appeal.open_appeal(
                c_actor_b,
                tenant_id=t_upper_b,
                by=None,
                words="Routine calm question contesting this uppercase tenant report.",
                report_id=rep_5b["report_id"],
                provenance=prov_at_30s,
            )
            res_5b = retention.sweep_retention(c_worker_b, tenant_id=t_upper_b, now=due)
            self.assertEqual(res_5b.get("shredded", 0), 0)
            self.assertEqual(res_5b.get("skipped_locked"), 1)
        self.assertFalse(self._queue_row(t_upper_b, rep_5b["card_id"]).content_shredded)
        self.assertEqual(
            self._q(
                c_worker_b,
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                t_upper_b,
                rep_5b["report_id"],
            ),
            [("R3-5b uppercase tenant report contested via open_appeal.",)],
        )

        # --- Mixed-case witness: consistent mixed-case SPINE_TENANT_ID on BOTH :appeal & :member_web ---
        t_mixed_ap = "D4e5F6a7-B8c9-4000-8000-00000000c868"
        self._seed_campus(t_mixed_ap.lower(), "retention-854-r3-mix-ap", "r3ma-shield")
        c_actor_ma = self._app_conn(t_mixed_ap)
        c_worker_ma = self._app_conn(t_mixed_ap)
        retention.establish_retention_policy(
            c_actor_ma,
            tenant_id=t_mixed_ap,
            policy_ref="r3-mix-ap-60s",
            retention_seconds=60,
            established_by="r3ma-shield",
            now=T0,
        )
        rep_ma = intake_report(
            c_actor_ma,
            tenant_id=t_mixed_ap,
            source_channel="member_web",
            reporter_ref="member-r3-mix-ap@example.edu",
            verification_tier="authenticated_member",
            content_text="R3 mixed-case report contested via open_appeal.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        with c_actor_ma.transaction():
            appeal.open_appeal(
                c_actor_ma,
                tenant_id=t_mixed_ap,
                by=None,
                words="Routine calm question contesting this mixed-case report.",
                report_id=rep_ma["report_id"],
                provenance=prov_at_30s,
            )
            res_ma = retention.sweep_retention(c_worker_ma, tenant_id=t_mixed_ap, now=due)
            self.assertEqual(res_ma.get("shredded", 0), 0)
            self.assertEqual(res_ma.get("skipped_locked"), 1)
        self.assertFalse(self._queue_row(t_mixed_ap, rep_ma["card_id"]).content_shredded)

        t_mixed_web = "E5f6A7b8-C9d0-4000-8000-00000000d869"
        self._seed_campus(t_mixed_web.lower(), "retention-854-r3-mix-web", "r3mw-shield")
        c_actor_mw = self._app_conn(t_mixed_web)
        c_worker_mw = self._app_conn(t_mixed_web)
        retention.establish_retention_policy(
            c_actor_mw,
            tenant_id=t_mixed_web,
            policy_ref="r3-mix-web-60s",
            retention_seconds=60,
            established_by="r3mw-shield",
            now=T0,
        )
        rep_mw = intake_report(
            c_actor_mw,
            tenant_id=t_mixed_web,
            source_channel="member_web",
            reporter_ref="member-r3-mix-web@example.edu",
            verification_tier="authenticated_member",
            content_text="R3 mixed-case report contested by queued emergency alarm.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        tok_mw = receipt_door.token(t_mixed_web, rep_mw["report_id"])
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            with c_actor_mw.transaction():
                out_mw = appeal.submit_appeal(
                    c_actor_mw,
                    tenant_id=t_mixed_web,
                    by=None,
                    words="There is smoke in the stairwell and someone is trapped.",
                    provenance=prov_at_30s,
                    receipt=tok_mw,
                )
                self.assertEqual(out_mw.get("disposition"), "queued")
                self.assertTrue(out_mw.get("overflow_id"))
                res_mw = retention.sweep_retention(c_worker_mw, tenant_id=t_mixed_web, now=due)
                self.assertEqual(res_mw.get("shredded", 0), 0)
                self.assertEqual(res_mw.get("skipped_locked"), 1)
        self.assertFalse(self._queue_row(t_mixed_web, rep_mw["card_id"]).content_shredded)
        self.assertEqual(
            self._q(
                c_worker_mw,
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                t_mixed_web,
                rep_mw["report_id"],
            ),
            [("R3 mixed-case report contested by queued emergency alarm.",)],
        )

    def test_pg_r2_sidekick_findings_replica_restore_locks_overflow_reasons_and_index(self):
        """[R2 F1-F5] Live PG18 witness under `spine_app` (`FORCE RLS`):
        - F1: `0156` permits logical restore (`session_replication_role = 'replica'`) of
          superseded `retention_policies` rows while UPDATE/DELETE/TRUNCATE & CHECKs still bind.
        - F2: All 5 mutators refuse `REPEATABLE READ` and serialize against concurrent
          operator deactivation via `spine.operators FOR SHARE` + `LOCK TABLE operator_roles`.
        - F3: 10-year policy + `arrived_at=9995-01-01Z` raises `ValueError` (never `OverflowError`)
          and rolls back `intake_report` atomically.
        - F4: Bidi/newline/NUL `reason` refused with `ValueError` before writes.
        - F5: `intake_overflow` uses `0155`'s generated `contested_report_id` and `appeals.concerns`
          matches uppercase UUIDs case-insensitively.
        """
        t_r2 = "f1e2d3c4-b5a6-4000-8000-00000000a201"
        t_r2_ovf = "f1e2d3c4-b5a6-4000-8000-00000000a202"
        self._seed_campus(t_r2, "retention-854-r2-sidekick", "r2-shield")
        self._seed_campus(t_r2_ovf, "retention-854-r2-overflow", "r2o-shield")
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t_r2,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash) VALUES (%s, 'r2-temp-approver', "
                "'Temporary Approver (fictional)', crypt('meridian-sandbox', gen_salt('bf'))) "
                "ON CONFLICT DO NOTHING",
                (t_r2,),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, "
                "zone, granted_by) VALUES "
                "(%s, 'r2-temp-approver', 'approver', NULL, 'test:854-r2') "
                "ON CONFLICT DO NOTHING",
                (t_r2,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        app = self._app_conn(t_r2)

        # --- F1: 0156 logical restore under session_replication_role = 'replica' ---
        with self.assertRaises(psycopg.errors.CheckViolation):
            self._q(
                app,
                "INSERT INTO spine.retention_policies "
                "(tenant_id, data_class, policy_ref, retention_seconds, "
                " established_by, established_at, superseded_at, superseded_by) "
                "VALUES (%s, 'report_content', 'forged-origin-superseded', 60, "
                " 'r2-shield', %s, %s, 'r2-shield')",
                t_r2,
                T0,
                T0 + timedelta(hours=1),
            )

        with self.admin.transaction(), self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, true)", (t_r2,))
            cur.execute("SET LOCAL session_replication_role = 'replica'")
            cur.execute(
                "INSERT INTO spine.retention_policies "
                "(tenant_id, data_class, policy_ref, retention_seconds, "
                " established_by, established_at, superseded_at, superseded_by) "
                "VALUES (%s, 'report_content', 'restored-historical-pol', 3600, "
                " 'r2-shield', %s, %s, 'r2-shield') RETURNING policy_id",
                (t_r2, T0 - timedelta(days=30), T0 - timedelta(days=10)),
            )
            restored_pid = str(cur.fetchone()[0])

            # CHECK constraint retention_policies_supersede_is_whole still binds under replica
            cur.execute("SAVEPOINT sp_chk")
            with self.assertRaises(psycopg.errors.CheckViolation):
                cur.execute(
                    "INSERT INTO spine.retention_policies "
                    "(tenant_id, data_class, policy_ref, retention_seconds, "
                    " established_by, established_at, superseded_at, superseded_by) "
                    "VALUES (%s, 'report_content', 'half-superseded', 3600, "
                    " 'r2-shield', %s, %s, NULL)",
                    (t_r2, T0 - timedelta(days=20), T0 - timedelta(days=5)),
                )
            cur.execute("ROLLBACK TO SAVEPOINT sp_chk")

            # UPDATE, DELETE, and TRUNCATE remain ENABLE ALWAYS even under replica
            cur.execute("SAVEPOINT sp_upd")
            with self.assertRaises(psycopg.errors.CheckViolation):
                cur.execute(
                    "UPDATE spine.retention_policies SET retention_seconds = 120 "
                    "WHERE tenant_id = %s AND policy_id = %s::uuid",
                    (t_r2, restored_pid),
                )
            cur.execute("ROLLBACK TO SAVEPOINT sp_upd")

            cur.execute("SAVEPOINT sp_del")
            with self.assertRaises(psycopg.errors.CheckViolation):
                cur.execute(
                    "DELETE FROM spine.retention_policies "
                    "WHERE tenant_id = %s AND policy_id = %s::uuid",
                    (t_r2, restored_pid),
                )
            cur.execute("ROLLBACK TO SAVEPOINT sp_del")

            cur.execute("SAVEPOINT sp_trunc")
            # CASCADE passes Migration 0170's FK from spine.retention_policy_proposals
            # so PostgreSQL reaches the ENABLE ALWAYS BEFORE TRUNCATE immutability triggers.
            with self.assertRaises(psycopg.errors.CheckViolation):
                cur.execute("TRUNCATE spine.retention_policies CASCADE")
            cur.execute("ROLLBACK TO SAVEPOINT sp_trunc")

        # --- F2: REPEATABLE READ refused on ALL 5 mutators + concurrent deactivation lock ---
        pol = retention.establish_retention_policy(
            app,
            tenant_id=t_r2,
            policy_ref="r2-active-60s",
            retention_seconds=60,
            established_by="r2-shield",
            now=T0,
        )
        self.assertIsNone(pol["superseded_policy_ref"])

        rep_r2 = intake_report(
            app,
            tenant_id=t_r2,
            source_channel="member_web",
            reporter_ref="member-r2-base@example.edu",
            verification_tier="authenticated_member",
            content_text="R2 baseline report for hold/pause witnesses.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        clk_r2 = str(
            self._q(
                app,
                "SELECT clock_id FROM spine.retention_clocks "
                "WHERE tenant_id = %s AND subject_ref = %s",
                t_r2,
                retention.report_subject_ref(rep_r2["report_id"]),
            )[0][0]
        )
        hold_r2 = retention.place_legal_hold(
            app,
            tenant_id=t_r2,
            scope={"kind": "report", "report_id": rep_r2["report_id"]},
            placed_by="r2-shield",
            reason="Fictional R2 hold for RR test.",
            now=T0 + timedelta(seconds=10),
        )

        rr_conn = self._app_conn(t_r2)
        with rr_conn.cursor() as cur:
            cur.execute(
                "SET SESSION CHARACTERISTICS AS TRANSACTION ISOLATION LEVEL REPEATABLE READ"
            )
        with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
            retention.establish_retention_policy(
                rr_conn,
                tenant_id=t_r2,
                policy_ref="rr-denied-pol",
                retention_seconds=120,
                established_by="r2-shield",
                now=T0 + timedelta(seconds=20),
            )
        with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
            retention.place_legal_hold(
                rr_conn,
                tenant_id=t_r2,
                scope={"kind": "tenant"},
                placed_by="r2-shield",
                reason="Fictional RR hold.",
                now=T0 + timedelta(seconds=20),
            )
        with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
            retention.lift_legal_hold(
                rr_conn,
                tenant_id=t_r2,
                hold_id=hold_r2["hold_id"],
                lifted_by="r2-shield",
                reason="Fictional RR lift.",
                now=T0 + timedelta(seconds=20),
            )
        with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
            retention.pause_retention_clock(
                rr_conn,
                tenant_id=t_r2,
                clock_id=clk_r2,
                cause="hold",
                paused_by="r2-shield",
                reason="Fictional RR pause.",
                now=T0 + timedelta(seconds=20),
            )
        with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
            retention.resume_retention_clock(
                rr_conn,
                tenant_id=t_r2,
                clock_id=clk_r2,
                resumed_by="r2-shield",
                reason="Fictional RR resume.",
                now=T0 + timedelta(seconds=20),
            )

        # Concurrent operator deactivation must serialize and refuse PermissionError
        admin_deact = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(admin_deact.close)
        thread_outcome: dict[str, object] = {}

        def _hold_as_temp():
            c_t = psycopg.connect(
                f"postgresql://spine_app:retention-854-test@127.0.0.1:"
                f"{db_util.PORT}/postgres",
                autocommit=True,
            )
            try:
                with c_t.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t_r2,))
                retention.place_legal_hold(
                    c_t,
                    tenant_id=t_r2,
                    scope={"kind": "tenant"},
                    placed_by="r2-temp-approver",
                    reason="Fictional concurrent deactivation race.",
                    now=T0 + timedelta(seconds=30),
                )
            except Exception as exc:  # noqa: BLE001
                thread_outcome["error"] = exc
            finally:
                c_t.close()

        with admin_deact.transaction():
            with admin_deact.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, true)", (t_r2,))
                cur.execute(
                    "UPDATE spine.operators SET active = FALSE "
                    "WHERE tenant_id = %s AND handle = 'r2-temp-approver'",
                    (t_r2,),
                )
            t_worker = threading.Thread(target=_hold_as_temp, daemon=True)
            t_worker.start()
            blocked = False
            for _ in range(150):
                w = self._q(
                    self.admin,
                    "SELECT COUNT(*) FROM pg_stat_activity "
                    "WHERE usename = 'spine_app' AND wait_event_type = 'Lock' "
                    "AND query LIKE %s",
                    "%FROM spine.operators%",
                )[0][0]
                if w >= 1:
                    blocked = True
                    break
                threading.Event().wait(0.02)
            self.assertTrue(blocked, "mutator must wait on spine.operators FOR SHARE")
        t_worker.join(timeout=10)
        self.assertIsInstance(thread_outcome.get("error"), PermissionError)

        # --- F4: Bidi / newline / NUL reason refusal before DB writes ---
        for bad_reason in ("ok\u202ebidi", "ok\nline2", "ok\x00nul"):
            with self.assertRaises(ValueError):
                retention.place_legal_hold(
                    app,
                    tenant_id=t_r2,
                    scope={"kind": "tenant"},
                    placed_by="r2-shield",
                    reason=bad_reason,
                    now=T0 + timedelta(seconds=40),
                )
            with self.assertRaises(ValueError):
                retention.lift_legal_hold(
                    app,
                    tenant_id=t_r2,
                    hold_id=hold_r2["hold_id"],
                    lifted_by="r2-shield",
                    reason=bad_reason,
                    now=T0 + timedelta(seconds=40),
                )
            with self.assertRaises(ValueError):
                retention.pause_retention_clock(
                    app,
                    tenant_id=t_r2,
                    clock_id=clk_r2,
                    cause="hold",
                    paused_by="r2-shield",
                    reason=bad_reason,
                    now=T0 + timedelta(seconds=40),
                )
            with self.assertRaises(ValueError):
                retention.resume_retention_clock(
                    app,
                    tenant_id=t_r2,
                    clock_id=clk_r2,
                    resumed_by="r2-shield",
                    reason=bad_reason,
                    now=T0 + timedelta(seconds=40),
                )

        # --- F3: 10-year policy + arrived_at=9995-01-01Z raises ValueError & rolls back ---
        app_ovf = self._app_conn(t_r2_ovf)
        retention.establish_retention_policy(
            app_ovf,
            tenant_id=t_r2_ovf,
            policy_ref="r2-10y-max",
            retention_seconds=retention.MAX_RETENTION_SECONDS,
            established_by="r2o-shield",
            now=T0,
        )
        with self.assertRaises(ValueError):
            intake_report(
                app_ovf,
                tenant_id=t_r2_ovf,
                source_channel="member_web",
                reporter_ref="member-ovf@example.edu",
                verification_tier="authenticated_member",
                content_text="Fictional 9995 overflow report.",
                intake_priority="normal",
                provenance={"source": "member_web", "chain": "direct"},
                arrived_at=datetime(9995, 1, 1, tzinfo=timezone.utc),
            )
        self.assertEqual(
            self._q(app_ovf, "SELECT COUNT(*) FROM spine.reports WHERE tenant_id = %s", t_r2_ovf)[0][0],
            0,
        )
        self.assertEqual(
            self._q(app_ovf, "SELECT COUNT(*) FROM spine.retention_clocks WHERE tenant_id = %s", t_r2_ovf)[0][0],
            0,
        )

        # --- F5: uppercase appeals.concerns UUID & 0155 contested_report_id hold detection ---
        rep_ap = intake_report(
            app,
            tenant_id=t_r2,
            source_channel="member_web",
            reporter_ref="member-r2-ap@example.edu",
            verification_tier="authenticated_member",
            content_text="Report protected by uppercase concerns UUID appeal.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        rep_ov = intake_report(
            app,
            tenant_id=t_r2,
            source_channel="member_web",
            reporter_ref="member-r2-ov@example.edu",
            verification_tier="authenticated_member",
            content_text="Report protected by 0155 contested_report_id overflow row.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        # Seed active appeal on a DIFFERENT card whose concerns references rep_ap in UPPERCASE
        with app.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.appeals "
                "(tenant_id, card_id, opened_by, concerns, state) "
                "VALUES (%s, %s::uuid, 'member-r2-ap@example.edu', %s, 'opened')",
                (
                    t_r2,
                    rep_r2["card_id"],
                    json.dumps({
                        "report_id": rep_ap["report_id"].upper(),
                        "description": "Fictional uppercase UUID contest.",
                    }),
                ),
            )
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, priority) "
                "VALUES (%s, %s, 'tripwire_lexicon') RETURNING contested_report_id",
                (
                    t_r2,
                    json.dumps({
                        "source_channel": "member_web",
                        "appeal": {"report_id": rep_ov["report_id"].upper()},
                    }),
                ),
            )
            gen_contested = str(cur.fetchone()[0])
        self.assertEqual(gen_contested, rep_ov["report_id"])

        due = T0 + timedelta(minutes=10)
        res_f5 = retention.sweep_retention(app, tenant_id=t_r2, now=due)
        self.assertEqual(res_f5.get("shredded", 0), 0)
        by_report = {d["report_id"]: d["reasons"] for d in res_f5.get("held_details", [])}
        self.assertIn("active_appeal", by_report[rep_ap["report_id"]])
        self.assertIn("waiting_alarm", by_report[rep_ov["report_id"]])
        self.assertFalse(self._queue_row(t_r2, rep_ap["card_id"]).content_shredded)
        self.assertFalse(self._queue_row(t_r2, rep_ov["card_id"]).content_shredded)


if __name__ == "__main__":
    unittest.main()
