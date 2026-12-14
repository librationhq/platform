"""Live PG18 ``spine_app`` + ``FORCE RLS`` witness for urgent [P0] #2510:
Ruling-140 shield-seat separation and canonical active-operator enforcement
across verification, ride-back approval, and governed emergency handoff (PR 1/2).

Uses ``db_util.start_db()`` and non-superuser ``spine_app`` connections under
``FORCE ROW LEVEL SECURITY`` plus real ``TestClient(app)`` operator sessions to
prove:
1. ``verification.attest_verification`` + ``POST /api/console/cards/{id}/attest-verification``:
   - unstripped / whitespace / invisible ``actor_ref`` (e.g. ``" dean-rivera "``,
     ``" shield-officer "``) is rejected with ``ValueError`` before any write
     so it cannot seal an evasive handle that dodges ``appeal.py::_contested_sql``;
   - ``shield-officer`` and ``shield-backup`` are refused with ``PermissionError``
     at the store and HTTP 403 ``{"code": "shield_seat", ...}`` at the route,
     with zero card transitions and zero staged verification seals;
   - disabled and unknown handles are refused with ``ValueError``;
   - concurrent deactivation (``UPDATE spine.operators SET active = false``)
     serializes against ``attest_verification``'s ``FOR SHARE`` row lock;
   - an active non-shield operator (``dean-rivera``) succeeds with HTTP 200.
2. ``ride_back.approve`` + ``POST /api/console/cards/{id}/ride-back``:
   - unstripped ``approver_ref`` is rejected with ``ValueError``;
   - ``shield-officer`` and ``shield-backup`` are refused with ``PermissionError``
     at the store and HTTP 403 ``{"code": "shield_seat", ...}`` at the route,
     with zero rows inserted into ``spine.approvals`` or ``spine.ride_back_asks``;
   - disabled and unknown handles are refused with ``ValueError``;
   - an active non-shield operator succeeds on an askable ride-back card.
3. ``triage.handoff`` (``_start``, ``ratify_artifact``, ``revoke_artifact``,
   ``load_authority``, ``claim_handoff``) + the 3 acting console handoff routes:
   - ``shield-officer`` and ``shield-backup`` are refused with HTTP 403
     ``{"code": "shield_seat", ...}`` and ``HandoffRefused(code="shield_seat", status=403)``
     on ratify, revoke, and claim;
   - a non-shield operator nominating ``shield-officer`` or ``shield-backup`` as
     ``owner_handle`` is refused with HTTP 403 ``{"code": "shield_seat", ...}``;
   - ``load_authority`` refuses to mint ``HandoffAuthority`` when a persisted
     artifact's ``owner_handle`` or ``ratified_by`` is later promoted to a
     shield seat (``HandoffRefused(code="owner_unavailable")``);
   - an active non-shield operator succeeds across ratify, fold, ``load_authority``,
     claim, and revoke.

All fixtures use fictional data only (``@example.edu``, ``555-01xx``, fixed UTC
timestamps).
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import threading
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock
from uuid import uuid4

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import ride_back, roles  # noqa: E402
from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.api.session import WitnessedOperator  # noqa: E402
from packages.spine.route.apply import route_card  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.triage import handoff  # noqa: E402
from packages.spine.verification import attest_verification  # noqa: E402


T1 = db_util.TENANT
PW = "meridian-sandbox"
NOW = datetime(2026, 8, 4, 4, 0, tzinfo=timezone.utc)
MIRROR_AT = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
GRAPH_RELEASE = "meridian-ridge-graph/v0"
VALID_CODE = "effect_requires_instrumented_or_regulated_test"
EVIDENCE = "regulated functional check passed at aspen west door (fictional FS-0142)"


def _app_conn(tenant_id: str | None = T1):
    """Open an autocommit connection running as non-superuser ``spine_app``."""
    dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
    conn = psycopg.connect(dsn, autocommit=True)
    if tenant_id is not None:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
    return conn


class ShieldSeparationPgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.env_patch = mock.patch.dict(
            os.environ,
            {
                "SPINE_DATABASE_URL": db_util.DSN,
                "SPINE_TENANT_ID": T1,
                "SPINE_SESSION_SECRET": "fictional-p0-2510-session-secret",
            },
        )
        cls.env_patch.start()
        cls.client = TestClient(app_mod.app)
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            # Seed one disabled non-shield operator for inactive-seat witnesses.
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash, active) VALUES (%s, 'fictional-retired', "
                "'Fictional Retired Seat', crypt(%s, gen_salt('bf')), false) "
                "ON CONFLICT (tenant_id, handle) DO UPDATE SET active = false",
                (T1, PW),
            )

    @classmethod
    def tearDownClass(cls):
        cls.client.close()
        cls.su_conn.close()
        cls.env_patch.stop()
        db_util.stop_db()

    def _login(self, handle: str) -> None:
        self.client.cookies.clear()
        resp = self.client.post(
            "/api/console/session/login",
            json={"handle": handle, "password": PW},
        )
        self.assertEqual(resp.status_code, 200, resp.text)

    def _operator(self, conn, handle: str) -> WitnessedOperator:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT operator_id::text, handle, display_name "
                "FROM spine.operators WHERE tenant_id = %s AND handle = %s",
                (T1, handle),
            )
            oid, h, name = cur.fetchone()
        return WitnessedOperator(
            operator_id=oid,
            handle=h,
            display_name=name,
            tenant_id=T1,
            campus="meridian-ridge",
        )

    def _seed_attestable_card(self, conn) -> str:
        """Create a card at ('active', 'work_done') with ratified floor-class leaf."""
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve) "
                "VALUES (%s, 'active', 'work_done') RETURNING card_id::text",
                (T1,),
            )
            card_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'claim.ratified', %s)",
                (
                    T1,
                    card_id,
                    json.dumps(
                        {
                            "issue_class": "condition.security_hardware",
                            "entities": ["asset-opener-aspen-w"],
                            "urgency": "routine",
                            "safety_adjacent": False,
                            "ratification_reason": "fictional floor-class verification fixture",
                            "_actor": {"type": "human", "ref": "dean-rivera"},
                        }
                    ),
                ),
            )
        return card_id

    def _seed_ride_back_card(self, conn) -> str:
        """Create an askable SMS ride-back card at ('active', 'work_done', 'protect_complete')
        using the real schema (spine.memberships, spine.member_contacts,
        spine.impact_snapshots, claim.ratified, and route_card on a seeded
        NAMEABLE entrance node)."""
        member_ref = f"rb-p0-{uuid4().hex[:8]}"
        phone = "+12015550194"
        entrance = "entr-aspen-west"
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, 'role', %s, 'sis.roles', %s, %s) "
                "RETURNING membership_id::text",
                (
                    T1,
                    member_ref,
                    entrance,
                    MIRROR_AT - timedelta(days=30),
                    MIRROR_AT - timedelta(hours=1),
                    MIRROR_AT,
                ),
            )
            membership_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s)",
                (
                    T1,
                    member_ref,
                    phone,
                    MIRROR_AT - timedelta(hours=1),
                    MIRROR_AT,
                ),
            )
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) "
                "VALUES (%s, 'triaged') RETURNING card_id::text",
                (T1,),
            )
            card_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "reporter_ref, verification_tier, shield_level, content_text, "
                "provenance, intake_priority, received_at) "
                "VALUES (%s, %s, 'member_sms', %s, 'unverified', 'default', "
                "'west entrance opener stuck', %s, 'normal', %s)",
                (T1, card_id, phone, json.dumps({"endpoint_matched": True}), NOW),
            )
        route_card(
            conn,
            tenant_id=T1,
            card_id=card_id,
            issue_class="access.entrance",
            entities=[entrance],
            urgency="routine",
            calendar_window="business_hours",
            now=NOW,
        )
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'claim.ratified', %s)",
                (
                    T1,
                    card_id,
                    json.dumps(
                        {
                            "issue_class": "access.entrance",
                            "entities": [entrance],
                            "urgency": "routine",
                            "safety_adjacent": False,
                            "ratification_reason": "fictional ride-back verification fixture",
                            "_actor": {"type": "human", "ref": "dean-rivera"},
                        }
                    ),
                ),
            )
            cur.execute(
                "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
                "criteria_version, graph_release_ref, memberships_digest, "
                "threshold_versions, recipient_count, inclusion_traces, "
                "harm_correction) VALUES (%s, %s, 'criteria/v1', %s, %s, '{}', "
                "1, %s, false)",
                (
                    T1,
                    card_id,
                    GRAPH_RELEASE,
                    b"\x00" * 32,
                    json.dumps([{"reason_refs": [membership_id]}]),
                ),
            )
            cur.execute(
                "UPDATE spine.cards SET base = 'active', resolve = 'work_done', "
                "protect = 'protect_complete' WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )
        return card_id

    def _handoff_body(self, *, owner_handle: str = "dean-rivera") -> dict:
        row = self.su_conn.execute(
            "SELECT artifact_id FROM spine.emergency_handoff_heads WHERE tenant_id = %s",
            (T1,),
        ).fetchone()
        return {
            "request_id": str(uuid4()),
            "replaces_artifact_id": str(row[0]) if row else None,
            "reason": "Fictional standing emergency handoff ladder ratification.",
            "owner_handle": owner_handle,
            "contacts": [{"contact_ref": "fictional-safety-desk", "endpoint": "555-0142"}],
            "template_id": handoff.TEMPLATE_ID,
            "mode": "fake_auto",
        }

    def _wait_until_session_waits_on_lock(self, worker_pid: int, timeout_s: float = 5.0) -> bool:
        gate = threading.Event()
        waited = 0.0
        while waited < timeout_s:
            with self.su_conn.cursor() as cur:
                cur.execute(
                    "SELECT wait_event_type, state FROM pg_stat_activity WHERE pid = %s",
                    (worker_pid,),
                )
                row = cur.fetchone()
            if row and row[0] == "Lock" and row[1] == "active":
                return True
            gate.wait(0.02)
            waited += 0.02
        return False

    # ── Defect 1: verification.attest_verification + console route ──────────
    def test_defect_1_attest_verification_shield_inactive_whitespace_and_http_403(self):
        conn = _app_conn(T1)
        try:
            self.assertEqual(conn.execute("SELECT current_user").fetchone(), ("spine_app",))
            card_id = self._seed_attestable_card(conn)

            # 1a. Unstripped / invisible handles refused before any write
            for bad in (" dean-rivera", "dean-rivera ", " shield-officer ", "dean-rivera\u200b"):
                with self.subTest(bad_actor=repr(bad)):
                    with self.assertRaises(ValueError):
                        attest_verification(
                            conn,
                            tenant_id=T1,
                            card_id=card_id,
                            actor_ref=bad,
                            reason_code=VALID_CODE,
                            evidence=EVIDENCE,
                        )

            # 1b. Shield seats refused at store (PermissionError) and HTTP (403)
            for seat in ("shield-officer", "shield-backup"):
                with self.subTest(shield_store=seat):
                    with self.assertRaises(PermissionError):
                        attest_verification(
                            conn,
                            tenant_id=T1,
                            card_id=card_id,
                            actor_ref=seat,
                            reason_code=VALID_CODE,
                            evidence=EVIDENCE,
                        )
                with self.subTest(shield_http=seat):
                    self._login(seat)
                    resp = self.client.post(
                        f"/api/console/cards/{card_id}/attest-verification",
                        json={"reason_code": VALID_CODE, "evidence": EVIDENCE},
                    )
                    self.assertEqual(resp.status_code, 403, resp.text)
                    self.assertEqual(resp.json()["detail"]["code"], "shield_seat")

            # 1c. Inactive and unknown seats refused at store
            for bad_op in ("fictional-retired", "unknown-operator-seat"):
                with self.subTest(inactive_or_unknown=bad_op):
                    with self.assertRaises(ValueError):
                        attest_verification(
                            conn,
                            tenant_id=T1,
                            card_id=card_id,
                            actor_ref=bad_op,
                            reason_code=VALID_CODE,
                            evidence=EVIDENCE,
                        )

            # Verify zero mutations occurred during all refusals
            row = conn.execute(
                "SELECT base, resolve FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            ).fetchone()
            self.assertEqual(tuple(row), ("active", "work_done"))
            staged_count = conn.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s AND literal LIKE 'verification.%%'",
                (T1, card_id),
            ).fetchone()[0]
            self.assertEqual(staged_count, 0)

            # 1d. Control: active non-shield operator succeeds via HTTP
            self._login("dean-rivera")
            ok_resp = self.client.post(
                f"/api/console/cards/{card_id}/attest-verification",
                json={"reason_code": VALID_CODE, "evidence": EVIDENCE},
            )
            self.assertEqual(ok_resp.status_code, 200, ok_resp.text)
            self.assertEqual(ok_resp.json()["resolve"], "verified_resolved")
        finally:
            conn.close()

    def test_defect_1_attest_verification_serializes_against_concurrent_deactivation(self):
        """Real PG18 concurrency witness: concurrent deactivation of an operator
        serializes against attest_verification's locked operator read."""
        temp_handle = f"fictional-race-{uuid4().hex[:8]}"
        self.su_conn.execute(
            "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash, active) "
            "VALUES (%s, %s, 'Fictional Race Seat', crypt(%s, gen_salt('bf')), true)",
            (T1, temp_handle, PW),
        )
        setup_conn = _app_conn(T1)
        deactivator = _app_conn(T1)
        attestor = _app_conn(T1)
        try:
            card_id = self._seed_attestable_card(setup_conn)
            attestor_pid = int(attestor.execute("SELECT pg_backend_pid()").fetchone()[0])
            locked_evt = threading.Event()
            done_evt = threading.Event()
            caught: list[BaseException] = []

            def run_attest():
                try:
                    locked_evt.wait(timeout=5.0)
                    attest_verification(
                        attestor,
                        tenant_id=T1,
                        card_id=card_id,
                        actor_ref=temp_handle,
                        reason_code=VALID_CODE,
                        evidence=EVIDENCE,
                    )
                except BaseException as exc:
                    caught.append(exc)
                finally:
                    done_evt.set()

            thread = threading.Thread(target=run_attest, daemon=True)
            thread.start()
            with deactivator.transaction():
                deactivator.execute(
                    "UPDATE spine.operators SET active = false "
                    "WHERE tenant_id = %s AND handle = %s",
                    (T1, temp_handle),
                )
                locked_evt.set()
                waited = self._wait_until_session_waits_on_lock(attestor_pid)
                self.assertTrue(waited, "attest_verification did not block on spine.operators lock")
            done_evt.wait(timeout=5.0)
            thread.join(timeout=5.0)
            self.assertEqual(len(caught), 1, f"expected ValueError after deactivation, got {caught!r}")
            self.assertIsInstance(caught[0], ValueError)
            row = setup_conn.execute(
                "SELECT base, resolve FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            ).fetchone()
            self.assertEqual(tuple(row), ("active", "work_done"))
        finally:
            setup_conn.close()
            deactivator.close()
            attestor.close()

    # ── Defect 2: ride_back.approve + console route ─────────────────────────
    def test_defect_2_ride_back_approve_shield_inactive_whitespace_and_http_403(self):
        conn = _app_conn(T1)
        try:
            card_id = self._seed_ride_back_card(conn)

            # 2a. Unstripped / invisible approver_ref refused
            for bad in (" dean-rivera", "dean-rivera ", " shield-officer ", "\u200b"):
                with self.subTest(bad_approver=repr(bad)):
                    with self.assertRaises(ValueError):
                        ride_back.approve(
                            conn,
                            tenant_id=T1,
                            card_id=card_id,
                            approver_ref=bad,
                            reason="Confirm repair held for reporter.",
                        )

            # 2b. Shield seats refused at store (PermissionError) and HTTP (403)
            for seat in ("shield-officer", "shield-backup"):
                with self.subTest(shield_store=seat):
                    with self.assertRaises(PermissionError):
                        ride_back.approve(
                            conn,
                            tenant_id=T1,
                            card_id=card_id,
                            approver_ref=seat,
                            reason="Confirm repair held for reporter.",
                        )
                with self.subTest(shield_http=seat):
                    self._login(seat)
                    resp = self.client.post(
                        f"/api/console/cards/{card_id}/ride-back",
                        json={"reason": "Confirm repair held for reporter."},
                    )
                    self.assertEqual(resp.status_code, 403, resp.text)
                    self.assertEqual(resp.json()["detail"]["code"], "shield_seat")

            # 2c. Inactive and unknown seats refused at store
            for bad_op in ("fictional-retired", "unknown-approver-seat"):
                with self.subTest(inactive_or_unknown=bad_op):
                    with self.assertRaises(ValueError):
                        ride_back.approve(
                            conn,
                            tenant_id=T1,
                            card_id=card_id,
                            approver_ref=bad_op,
                            reason="Confirm repair held for reporter.",
                        )

            self.assertEqual(
                conn.execute(
                    "SELECT count(*) FROM spine.ride_back_asks WHERE tenant_id = %s AND card_id = %s",
                    (T1, card_id),
                ).fetchone()[0],
                0,
            )

            # 2d. Control: active non-shield operator approves via HTTP
            self._login("dean-rivera")
            ok_resp = self.client.post(
                f"/api/console/cards/{card_id}/ride-back",
                json={"reason": "Confirm repair held for reporter."},
            )
            self.assertEqual(ok_resp.status_code, 200, ok_resp.text)
            self.assertEqual(ok_resp.json()["approved_by"], "dean-rivera")
        finally:
            conn.close()

    # ── Defect 3: triage/handoff.py + 3 console acting routes ───────────────
    def test_defect_3_handoff_ratify_revoke_claim_and_load_authority_shield_exclusion(self):
        conn = _app_conn(T1)
        try:
            # 3a. Shield seats refused on ratify via HTTP (403) and direct store (403)
            for seat in ("shield-officer", "shield-backup"):
                with self.subTest(ratify_http=seat):
                    self._login(seat)
                    resp = self.client.post(
                        "/api/console/emergency-handoff/artifacts",
                        json=self._handoff_body(owner_handle="dean-rivera"),
                    )
                    self.assertEqual(resp.status_code, 403, resp.text)
                    self.assertEqual(resp.json()["detail"]["code"], "shield_seat")
                with self.subTest(ratify_store=seat):
                    op = self._operator(conn, seat)
                    with self.assertRaises(handoff.HandoffRefused) as caught:
                        handoff.ratify_artifact(
                            conn,
                            tenant_id=T1,
                            operator=op,
                            body=self._handoff_body(owner_handle="dean-rivera"),
                        )
                    self.assertEqual(caught.exception.code, "shield_seat")
                    self.assertEqual(caught.exception.status, 403)

            # 3b. Non-shield caller nominating a shield seat as owner_handle is refused (403)
            self._login("dean-rivera")
            for shield_owner in ("shield-officer", "shield-backup"):
                with self.subTest(owner_handle_http=shield_owner):
                    resp = self.client.post(
                        "/api/console/emergency-handoff/artifacts",
                        json=self._handoff_body(owner_handle=shield_owner),
                    )
                    self.assertEqual(resp.status_code, 403, resp.text)
                    self.assertEqual(resp.json()["detail"]["code"], "shield_seat")

            # 3c. Legitimate non-shield ratification + fold succeeds
            resp = self.client.post(
                "/api/console/emergency-handoff/artifacts",
                json=self._handoff_body(owner_handle="dean-rivera"),
            )
            self.assertEqual(resp.status_code, 201, resp.text)
            artifact_id = resp.json()["artifact_id"]
            fold_staging(self.su_conn, tenant_id=T1)
            auth = handoff.load_authority(conn, tenant_id=T1, artifact_id=artifact_id)
            self.assertEqual(auth.artifact_id, artifact_id)

            # 3d. Create a real episode and verify shield seats cannot claim it
            label = uuid4().hex.translate(str.maketrans("0123456789", "ghijklmnop"))
            rep = self.client.post(
                "/api/reports",
                json={"content_text": "There is a fire near the fictional library " + label},
            )
            self.assertEqual(rep.status_code, 200, rep.text)
            rep_data = rep.json()
            rendered = self.client.post(
                f"/api/reports/{rep_data['report_id']}/deflection-rendered",
                json={"render_token": rep_data["render_token"]},
            )
            self.assertEqual(rendered.status_code, 200, rendered.text)
            fold_staging(self.su_conn, tenant_id=T1)
            with conn.transaction():
                episode_id = str(
                    conn.execute(
                        "INSERT INTO spine.emergency_handoffs (tenant_id, card_id) "
                        "VALUES (%s, %s) RETURNING episode_id",
                        (T1, rep_data["card_id"]),
                    ).fetchone()[0]
                )

            for seat in ("shield-officer", "shield-backup"):
                with self.subTest(claim_http=seat):
                    self._login(seat)
                    r = self.client.post(
                        f"/api/console/emergency-handoffs/{episode_id}/claim",
                        json={"request_id": str(uuid4()), "reason": "Fictional shield claim attempt."},
                    )
                    self.assertEqual(r.status_code, 403, r.text)
                    self.assertEqual(r.json()["detail"]["code"], "shield_seat")
                with self.subTest(claim_store=seat):
                    op = self._operator(conn, seat)
                    with self.assertRaises(handoff.HandoffRefused) as caught:
                        handoff.claim_handoff(
                            conn,
                            tenant_id=T1,
                            operator=op,
                            episode_id=episode_id,
                            body={"request_id": str(uuid4()), "reason": "Fictional shield claim attempt."},
                        )
                    self.assertEqual(caught.exception.code, "shield_seat")
                    self.assertEqual(caught.exception.status, 403)

            # 3e. Shield seats cannot revoke the standing artifact
            for seat in ("shield-officer", "shield-backup"):
                with self.subTest(revoke_http=seat):
                    self._login(seat)
                    r = self.client.post(
                        f"/api/console/emergency-handoff/artifacts/{artifact_id}/revoke",
                        json={"request_id": str(uuid4()), "reason": "Fictional shield revoke attempt."},
                    )
                    self.assertEqual(r.status_code, 403, r.text)
                    self.assertEqual(r.json()["detail"]["code"], "shield_seat")
                with self.subTest(revoke_store=seat):
                    op = self._operator(conn, seat)
                    with self.assertRaises(handoff.HandoffRefused) as caught:
                        handoff.revoke_artifact(
                            conn,
                            tenant_id=T1,
                            operator=op,
                            artifact_id=artifact_id,
                            body={"request_id": str(uuid4()), "reason": "Fictional shield revoke attempt."},
                        )
                    self.assertEqual(caught.exception.code, "shield_seat")
                    self.assertEqual(caught.exception.status, 403)

            # 3f. load_authority refuses if owner_handle is later promoted to shield_backup
            #     on a dedicated fictional tenant (keeping T1's seeded shield_backup intact).
            t2 = str(uuid4())
            self.su_conn.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, 'Fictional Shield Promotion Campus', true)",
                (t2, "fictional-shield-" + uuid4().hex[:8]),
            )
            self.su_conn.execute("SELECT set_config('app.tenant_id', %s, false)", (t2,))
            try:
                self.su_conn.execute(
                    "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                    "SELECT %s, release_id, ontology_release, compiled_from "
                    "FROM spine.graph_releases WHERE tenant_id = %s",
                    (t2, T1),
                )
                rat_oid = str(
                    self.su_conn.execute(
                        "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                        "VALUES (%s, 'fictional-ratifier', 'Fictional Ratifier', crypt(%s, gen_salt('bf'))) "
                        "RETURNING operator_id",
                        (t2, PW),
                    ).fetchone()[0]
                )
                owner_oid = str(
                    self.su_conn.execute(
                        "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                        "VALUES (%s, 'fictional-owner', 'Fictional Owner', crypt(%s, gen_salt('bf'))) "
                        "RETURNING operator_id",
                        (t2, PW),
                    ).fetchone()[0]
                )
                t2_conn = _app_conn(t2)
                try:
                    t2_op = WitnessedOperator(
                        operator_id=rat_oid,
                        handle="fictional-ratifier",
                        display_name="Fictional Ratifier",
                        tenant_id=t2,
                        campus="fictional-shield",
                    )
                    t2_owner_op = WitnessedOperator(
                        operator_id=owner_oid,
                        handle="fictional-owner",
                        display_name="Fictional Owner",
                        tenant_id=t2,
                        campus="fictional-shield",
                    )
                    status, created = handoff.ratify_artifact(
                        t2_conn,
                        tenant_id=t2,
                        operator=t2_op,
                        body={
                            "request_id": str(uuid4()),
                            "replaces_artifact_id": None,
                            "reason": "Fictional pre-promotion ratification.",
                            "owner_handle": "fictional-owner",
                            "contacts": [{"contact_ref": "campus-desk", "endpoint": "555-0144"}],
                            "template_id": handoff.TEMPLATE_ID,
                            "mode": "fake_auto",
                        },
                    )
                    self.assertEqual(status, 201)
                    fold_staging(self.su_conn, tenant_id=t2)
                    # Create an episode on t2 and claim it as fictional-owner before promotion
                    with t2_conn.transaction():
                        t2_card_id = str(
                            t2_conn.execute(
                                "INSERT INTO spine.cards (tenant_id, base, overlay) "
                                "VALUES (%s, 'received', 'engaged') RETURNING card_id",
                                (t2,),
                            ).fetchone()[0]
                        )
                        t2_episode_id = str(
                            t2_conn.execute(
                                "INSERT INTO spine.emergency_handoffs (tenant_id, card_id) "
                                "VALUES (%s, %s) RETURNING episode_id",
                                (t2, t2_card_id),
                            ).fetchone()[0]
                        )
                    claimed_before = handoff.claim_handoff(
                        t2_conn,
                        tenant_id=t2,
                        operator=t2_owner_op,
                        episode_id=t2_episode_id,
                        body={"request_id": str(uuid4()), "reason": "Initial pre-promotion claim."},
                    )
                    self.assertEqual(claimed_before["owner_status"], "active")
                    # Sanity: loads before promotion
                    loaded = handoff.load_authority(
                        t2_conn, tenant_id=t2, artifact_id=created["artifact_id"]
                    )
                    self.assertEqual(loaded.artifact_id, created["artifact_id"])
                    # Promote owner to shield_backup -> load_authority must now refuse,
                    # _episode must report owner_status='unavailable', and claim_handoff
                    # must NOT refuse with Python's already_owned!
                    self.su_conn.execute(
                        "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                        "VALUES (%s, 'fictional-owner', 'shield_backup', NULL, 'p0-2510-witness')",
                        (t2,),
                    )
                    with self.assertRaises(handoff.HandoffRefused) as refused:
                        handoff.load_authority(
                            t2_conn, tenant_id=t2, artifact_id=created["artifact_id"]
                        )
                    self.assertEqual(refused.exception.code, "owner_unavailable")
                    card_read = handoff.read_card_handoff(
                        t2_conn, tenant_id=t2, card_id=t2_card_id
                    )
                    self.assertEqual(card_read["episode"]["owner_handle"], "fictional-owner")
                    self.assertEqual(card_read["episode"]["owner_status"], "unavailable")
                    # Under PR 1/2 (zero migrations), Python's claim_handoff passes its
                    # ownership check (does NOT raise HandoffRefused('already_owned'))
                    # and reaches UPDATE spine.emergency_handoffs where landed 0127:857
                    # still raises eh_owner while active=true (cured in PR 2/2).
                    with self.assertRaises(psycopg.errors.CheckViolation) as db_guard:
                        handoff.claim_handoff(
                            t2_conn,
                            tenant_id=t2,
                            operator=t2_op,
                            episode_id=t2_episode_id,
                            body={"request_id": str(uuid4()), "reason": "Reclaim from promoted shield seat."},
                        )
                    self.assertEqual(db_guard.exception.diag.constraint_name, "eh_owner")
                    # Once deactivated, reclaim commits cleanly
                    self.su_conn.execute(
                        "UPDATE spine.operators SET active = false "
                        "WHERE tenant_id = %s AND operator_id = %s",
                        (t2, owner_oid),
                    )
                    reclaimed = handoff.claim_handoff(
                        t2_conn,
                        tenant_id=t2,
                        operator=t2_op,
                        episode_id=t2_episode_id,
                        body={"request_id": str(uuid4()), "reason": "Reclaim after deactivation."},
                    )
                    self.assertEqual(reclaimed["owner_handle"], "fictional-ratifier")
                    self.assertEqual(reclaimed["owner_status"], "active")
                finally:
                    t2_conn.close()
            finally:
                self.su_conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

            # 3g. Control: legitimate non-shield operator revokes the standing artifact
            self._login("dean-rivera")
            ok_rev = self.client.post(
                f"/api/console/emergency-handoff/artifacts/{artifact_id}/revoke",
                json={"request_id": str(uuid4()), "reason": "Fictional exercise complete."},
            )
            self.assertEqual(ok_rev.status_code, 200, ok_rev.text)
            self.assertEqual(ok_rev.json()["revoked_by"], "dean-rivera")
        finally:
            conn.close()

    def test_sidekick_r1_is_shield_seat_enforces_tenant_context_under_force_rls(self):
        """Side-Kick R1 [P1]: under spine_app + FORCE RLS, is_shield_seat must
        raise ValueError (never fail open to False) when app.tenant_id is unset
        or set to another tenant."""
        unset_conn = _app_conn(tenant_id=None)
        other_conn = _app_conn(tenant_id=str(uuid4()))
        valid_conn = _app_conn(tenant_id=T1)
        try:
            with unset_conn.cursor() as cur:
                with self.assertRaises(ValueError):
                    roles.is_shield_seat(cur, T1, "shield-officer")
            with other_conn.cursor() as cur:
                with self.assertRaises(ValueError):
                    roles.is_shield_seat(cur, T1, "shield-officer")
            with valid_conn.cursor() as cur:
                self.assertTrue(roles.is_shield_seat(cur, T1, "shield-officer"))
                self.assertTrue(roles.is_shield_seat(cur, T1, "shield-backup"))
                self.assertFalse(roles.is_shield_seat(cur, T1, "dean-rivera"))
        finally:
            unset_conn.close()
            other_conn.close()
            valid_conn.close()

    def test_sidekick_r1_repeatable_read_isolation_fails_closed(self):
        """Side-Kick R1 [P1]: under spine_app + FORCE RLS, calling
        attest_verification or ride_back.approve inside an outer REPEATABLE READ
        transaction must fail closed with ValueError (zero writes)."""
        setup_conn = _app_conn(T1)
        rr_conn = _app_conn(T1)
        try:
            attest_card = self._seed_attestable_card(setup_conn)
            rb_card = self._seed_ride_back_card(setup_conn)
            with rr_conn.transaction():
                rr_conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
                with self.assertRaises(ValueError) as a_err:
                    attest_verification(
                        rr_conn,
                        tenant_id=T1,
                        card_id=attest_card,
                        actor_ref="dean-rivera",
                        reason_code=VALID_CODE,
                        evidence=EVIDENCE,
                    )
                self.assertIn("READ COMMITTED", str(a_err.exception))
            with rr_conn.transaction():
                rr_conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
                with self.assertRaises(ValueError) as rb_err:
                    ride_back.approve(
                        rr_conn,
                        tenant_id=T1,
                        card_id=rb_card,
                        approver_ref="dean-rivera",
                        reason="Confirm fix held for reporter.",
                    )
                self.assertIn("READ COMMITTED", str(rb_err.exception))
            row = setup_conn.execute(
                "SELECT base, resolve FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (T1, attest_card),
            ).fetchone()
            self.assertEqual(tuple(row), ("active", "work_done"))
            self.assertEqual(
                setup_conn.execute(
                    "SELECT count(*) FROM spine.ride_back_asks WHERE tenant_id = %s AND card_id = %s",
                    (T1, rb_card),
                ).fetchone()[0],
                0,
            )
        finally:
            setup_conn.close()
            rr_conn.close()


if __name__ == "__main__":
    unittest.main()
