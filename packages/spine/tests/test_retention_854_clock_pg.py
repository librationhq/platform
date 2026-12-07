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
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import appeal, retention, worker  # noqa: E402
from packages.spine.console.ledger import read_ledger  # noqa: E402
from packages.spine.console.queue import read_evidence, read_queue  # noqa: E402
from packages.spine.intake.damper import submit_report  # noqa: E402
from packages.spine.intake.intake import intake_report  # noqa: E402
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

        # 5. Worker beat learns active policy & backfills pre-policy report idempotently.
        beat1 = worker.beat(app, tenant_id=T1, sign=self.sign, now=T0 + timedelta(hours=1))
        self.assertEqual(beat1["errors"], {}, beat1)
        self.assertEqual(beat1["retention"].get("attached"), 1)
        pre_clk = self._q(
            app,
            "SELECT policy_ref, state FROM spine.retention_clocks "
            "WHERE tenant_id = %s AND subject_ref = %s",
            T1,
            retention.report_subject_ref(pre_out["report_id"]),
        )
        self.assertEqual(pre_clk, [("meridian-content-7d", "running")])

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
        with app.cursor() as cur:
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
                # Execute real shred inside savepoint, then crash before outer commit!
                real_shred(conn, tenant_id=tenant_id, dek_id=dek_id)
                raise RuntimeError("simulated worker crash mid-transaction on second")
            real_shred(conn, tenant_id=tenant_id, dek_id=dek_id)

        with mock.patch("packages.spine.retention.shred_envelope", side_effect=flaky_shred):
            b_crash = worker.beat(app3, tenant_id=t3, sign=self.sign, now=due)
        # Worker catches the organ crash in out["errors"]["retention"] without crashing beat!
        self.assertIn("retention", b_crash["errors"])
        self.assertIn("simulated worker crash", b_crash["errors"]["retention"])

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


if __name__ == "__main__":
    unittest.main()
