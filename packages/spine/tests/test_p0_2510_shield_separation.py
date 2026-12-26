"""Zero-DB red-first witness for urgent [P0] #2510: Ruling-140 shield-seat
separation and canonical active-operator enforcement across verification,
ride-back approval, and governed emergency handoff (PR 1/2).

Classified ``--no-database`` by ``road/suite.py`` (no ``db_util`` import).

Proves without a database:
1. ``verification.attest_verification``:
   - rejects leading/trailing whitespace, embedded whitespace, invisible, and
     control characters on ``actor_ref`` before writing or sealing anything
     (blocking ``appeal.py::_contested_sql`` exact-handle evasion);
   - enforces locked ``spine.operators.active`` (``FOR SHARE``) and
     ``LOCK TABLE spine.operator_roles IN SHARE MODE`` + ``roles.SHIELD_SEATS``
     exclusion inside the transaction;
   - refuses ``shield_officer`` / ``shield_backup`` with ``PermissionError``,
     refuses inactive/missing operators with ``ValueError``, and admits an
     active non-shield operator.
   - ``POST /api/console/cards/{card_id}/attest-verification`` refuses shield
     seats with HTTP 403 ``{"code": "shield_seat", ...}`` both at the route
     boundary and if ``PermissionError`` / ``ShieldSeatRefused`` escapes the
     store under a race.
2. ``ride_back.approve``:
   - rejects unstripped/whitespace/invisible/control ``approver_ref``;
   - enforces locked ``spine.operators.active`` and ``roles.SHIELD_SEATS``
     exclusion inside the transaction;
   - refuses ``shield_officer`` / ``shield_backup`` with ``PermissionError``,
     refuses inactive/missing operators with ``ValueError``, and admits an
     active non-shield operator.
   - ``POST /api/console/cards/{card_id}/ride-back`` refuses shield seats with
     HTTP 403 ``{"code": "shield_seat", ...}``.
3. ``triage.handoff`` (``_start``, ``ratify_artifact``, ``revoke_artifact``,
   ``load_authority``, ``claim_handoff``) + the 3 acting console handoff routes:
   - refuses shield seats in ``ratify_artifact``, ``revoke_artifact``, and
     ``claim_handoff`` with ``HandoffRefused(code="shield_seat", status=403)``;
   - refuses ``ratify_artifact`` when a non-shield caller nominates a shield
     seat as ``owner_handle`` with ``HandoffRefused(code="shield_seat", status=403)``;
   - refuses ``load_authority`` when either ``ratified_by`` or ``owner_handle``
     holds a shield seat (``HandoffRefused(code="owner_unavailable")``);
   - ``POST /api/console/emergency-handoff/artifacts``,
     ``POST /api/console/emergency-handoff/artifacts/{id}/revoke``, and
     ``POST /api/console/emergency-handoffs/{id}/claim`` refuse shield seats
     with HTTP 403 ``{"code": "shield_seat", ...}``.

All fixtures use fictional data only (``@example.edu``, ``555-01xx``, fixed UTC
timestamps).
"""
from __future__ import annotations

import hashlib
import json
import os
import unittest
from contextlib import contextmanager
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

from fastapi.testclient import TestClient
import psycopg
from psycopg.pq import TransactionStatus

from packages.spine import ride_back
from packages.spine.api import app as app_mod
from packages.spine.api import console_api
from packages.spine.api.session import WitnessedOperator, require_operator
from packages.spine.triage import handoff
from packages.spine.verification import attest_verification


TENANT_ID = "00000000-0000-4000-8000-000000000001"
CARD_ID = "11111111-1111-4111-8111-111111111111"
REPORT_ID = "22222222-2222-4222-8222-222222222222"
ARTIFACT_ID = "33333333-3333-4333-8333-333333333333"
EPISODE_ID = "44444444-4444-4444-8444-444444444444"
REQUEST_ID = "55555555-5555-4555-8555-555555555555"
APPROVAL_ID = "66666666-6666-4666-8666-666666666666"
ASK_ID = "77777777-7777-4777-8777-777777777777"
STAGING_ID = "88888888-8888-4888-8888-888888888888"

OP_DEAN_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaa1"
OP_SHIELD_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaa2"
OP_BACKUP_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaa3"
OP_INACTIVE_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaa4"

FIXED_NOW = datetime(2026, 8, 4, 4, 0, tzinfo=timezone.utc)
FIXED_EXPIRES = datetime(2026, 8, 11, 4, 0, tzinfo=timezone.utc)
VALID_CODE = "effect_requires_instrumented_or_regulated_test"
EVIDENCE = "regulated functional check passed at aspen west door (fictional FS-0142)"


def _witnessed(handle: str, operator_id: str) -> WitnessedOperator:
    return WitnessedOperator(
        operator_id=operator_id,
        handle=handle,
        display_name=f"Fictional {handle}",
        tenant_id=TENANT_ID,
        campus="meridian-ridge",
    )


class _FakeCursor:
    def __init__(self, state):
        self._state = state
        self.rowcount = 0
        self._next_row = None
        self._next_rows = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        self._state["queries"].append((sql, params, self._state["tx_depth"]))
        upper = " ".join(sql.split()).upper()
        if (upper.startswith("INSERT INTO ")
                or upper.startswith("UPDATE ")
                or upper.startswith("DELETE ")):
            self._state["writes"].append((sql, params))
        result = self._state["handler"](sql, params, self._state)
        if isinstance(result, tuple) and len(result) == 2 and result[0] == "__rows__":
            self._next_rows = list(result[1])
            self.rowcount = len(self._next_rows)
            self._next_row = self._next_rows[0] if self._next_rows else None
        else:
            self._next_row = result
            self._next_rows = [result] if result is not None else []
            self.rowcount = 1 if result is not None else 0
        return self

    def fetchone(self):
        return self._next_row

    def fetchall(self):
        return list(self._next_rows)


class _FakeTx:
    def __init__(self, state, conn):
        self._state = state
        self._conn = conn

    def __enter__(self):
        self._state["tx_depth"] += 1
        self._conn.info.transaction_status = TransactionStatus.INTRANS
        return self

    def __exit__(self, exc_type, exc, tb):
        self._state["tx_depth"] -= 1
        if self._state["tx_depth"] == 0:
            self._conn.info.transaction_status = TransactionStatus.IDLE
        return False


class _FakeConn:
    def __init__(self, handler, *, isolation_level=None):
        self.closed = False
        self.autocommit = True
        self.isolation_level = isolation_level
        self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)
        self.state = {
            "queries": [],
            "writes": [],
            "tx_depth": 0,
            "handler": handler,
        }

    def cursor(self):
        return _FakeCursor(self.state)

    def transaction(self):
        return _FakeTx(self.state, self)

    def execute(self, sql, params=None):
        cur = _FakeCursor(self.state)
        cur.execute(sql, params)
        return cur


def _default_directory():
    return {
        "dean-rivera": {"operator_id": OP_DEAN_ID, "active": True, "shield": False},
        "shield-officer": {"operator_id": OP_SHIELD_ID, "active": True, "shield": True},
        "shield-backup": {"operator_id": OP_BACKUP_ID, "active": True, "shield": True},
        "fictional-retired": {"operator_id": OP_INACTIVE_ID, "active": False, "shield": False},
    }


def _match_operator_query(sql: str, params, directory: dict, *,
                          session_tenant: str = TENANT_ID,
                          isolation: str = "read committed"):
    """Handle standard directory & shield-role SELECTs against ``directory``."""
    compact = " ".join(sql.split())
    if compact == "SELECT spine.current_tenant()":
        return (session_tenant,)
    if compact == "SHOW transaction_isolation":
        return (isolation,)
    if compact.startswith("SET LOCAL ") or compact.startswith("LOCK TABLE "):
        return None
    if compact.startswith("SELECT set_config("):
        return ("ok",)
    if "FROM spine.operator_roles" in compact and "FROM spine.operators" not in compact:
        # Pure is_shield_seat query: SELECT EXISTS (SELECT 1 FROM (...SHIELD_SEATS...) s WHERE s.handle = %(h)s)
        handle = params.get("h") if isinstance(params, dict) else params[-1]
        entry = directory.get(handle)
        return (bool(entry and entry["shield"]),)
    if "FROM spine.operators" in compact and "operator_roles" in compact:
        # _has_shield_actor: SELECT 1 FROM spine.operators o WHERE o.tenant_id = %(t)s
        # AND o.operator_id = ANY(%(oids)s::uuid[]) AND o.handle IN (...SHIELD_SEATS...)
        if isinstance(params, dict) and "oids" in params:
            want_oids = {str(x) for x in params["oids"]}
            for _h, entry in directory.items():
                if entry["operator_id"] in want_oids and entry["shield"]:
                    return (1,)
            return None
        # Combined active + shield lookup (either by handle or by operator_id)
        if isinstance(params, dict) and "h" in params:
            entry = directory.get(params["h"])
            if entry is None:
                return None
            if "o.active" in compact and "EXISTS" in compact and compact.startswith("SELECT o.active"):
                return (entry["active"], entry["shield"])
            if "AND o.active" in compact and "NOT IN" in compact:
                if entry["active"] and not entry["shield"]:
                    return (params["h"],)
                return None
        if isinstance(params, dict) and "oid" in params:
            oid = str(params["oid"])
            for h, entry in directory.items():
                if entry["operator_id"] == oid:
                    if "SELECT o.active" in compact and "NOT IN" in compact:
                        if not entry["shield"]:
                            return (entry["active"],)
                        return None
                    if "AND o.active" in compact and "NOT IN" in compact:
                        if entry["active"] and not entry["shield"]:
                            return (h,)
                        return None
                    if compact.startswith("SELECT o.handle, o.active"):
                        return (h, entry["active"], entry["shield"])
                    return (h,)
            return None
    if "FROM spine.operators" in compact:
        if isinstance(params, dict):
            oid = params.get("oid") or params.get("operator_id")
            h = params.get("h") or params.get("handle")
        else:
            vals = list(params or ())
            oid = str(vals[1]) if len(vals) >= 2 else None
            h = vals[2] if len(vals) >= 3 else None
        for handle, entry in directory.items():
            matched_id = oid is not None and (oid == entry["operator_id"] or oid == handle)
            matched_handle = oid is None and h is not None and h == handle
            if matched_id or matched_handle:
                if "AND active" in compact or "AND o.active" in compact:
                    if not entry["active"]:
                        return None
                if h is not None and h != handle:
                    return None
                if compact.startswith("SELECT 1"):
                    return (1,)
                if "handle,active" in compact or "handle, active" in compact:
                    return (handle, entry["active"])
                if compact.startswith("SELECT active") or compact.startswith("SELECT o.active"):
                    return (entry["active"],)
                return (handle,)
        return None
    return "__UNHANDLED__"


class VerificationShieldSeparationZeroDbTest(unittest.TestCase):
    """Defect 1: verification.attest_verification + console_attest_verification."""

    def _make_attest_conn(self, directory=None, *, isolation: str = "read committed",
                          session_tenant: str = TENANT_ID):
        directory = directory or _default_directory()

        def handler(sql, params, state):
            matched = _match_operator_query(
                sql, params, directory,
                session_tenant=session_tenant, isolation=isolation,
            )
            if matched != "__UNHANDLED__":
                return matched
            compact = " ".join(sql.split())
            if compact.startswith("SELECT base, resolve FROM spine.cards"):
                return ("active", "work_done")
            if compact.startswith("SELECT key FROM spine.verification_params"):
                return ("__rows__", [(VALID_CODE,)])
            if compact.startswith("INSERT INTO spine.event_staging"):
                return (STAGING_ID, FIXED_NOW)
            raise AssertionError(f"Unexpected SQL in verification zero-DB test: {compact}")

        return _FakeConn(handler)

    def test_unstripped_and_invisible_actor_ref_rejected_before_any_write(self):
        """Defect 1: unstripped or invisible/control actor_ref must raise
        ValueError before touching cards or staging verification seals."""
        bad_handles = (
            " dean-rivera",
            "dean-rivera ",
            " shield-officer ",
            "\tdean-rivera",
            "dean-rivera\n",
            "dean rivera",
            "dean-rivera\u200b",
            "\ufeffdean-rivera",
            "dean-rivera\u034f",
            "dean-rivera\u2800",
            "dean-rivera\u3164",
            "a" * 65,
            "dean\x07rivera",
            "dean\x00rivera",
        )
        for bad in bad_handles:
            with self.subTest(actor_ref=repr(bad)):
                conn = self._make_attest_conn()
                with mock.patch(
                    "packages.spine.verification.leaf_class_and_source",
                    return_value=("utility.fuel_gas", "ratified", "operator_attestation", {}),
                ), mock.patch("packages.spine.verification.commit_action") as m_commit:
                    with self.assertRaises(ValueError):
                        attest_verification(
                            conn,
                            tenant_id=TENANT_ID,
                            card_id=CARD_ID,
                            actor_ref=bad,
                            reason_code=VALID_CODE,
                            evidence=EVIDENCE,
                        )
                    self.assertEqual(conn.state["writes"], [])
                    self.assertEqual(
                        [q for q, _, _ in conn.state["queries"]],
                        ["SELECT spine.current_tenant()"],
                    )
                    m_commit.assert_not_called()

    def test_shield_seats_refused_by_attest_verification_with_zero_writes(self):
        """Defect 1: shield_officer and shield_backup must be refused with
        PermissionError under locked operator/role checks, with zero writes."""
        for seat in ("shield-officer", "shield-backup"):
            with self.subTest(seat=seat):
                conn = self._make_attest_conn()
                with mock.patch(
                    "packages.spine.verification.leaf_class_and_source",
                    return_value=("utility.fuel_gas", "ratified", "operator_attestation", {}),
                ), mock.patch("packages.spine.verification.commit_action") as m_commit:
                    with self.assertRaises(PermissionError):
                        attest_verification(
                            conn,
                            tenant_id=TENANT_ID,
                            card_id=CARD_ID,
                            actor_ref=seat,
                            reason_code=VALID_CODE,
                            evidence=EVIDENCE,
                        )
                    self.assertEqual(conn.state["writes"], [])
                    m_commit.assert_not_called()
                    locked_ops = [
                        q for q, _, depth in conn.state["queries"]
                        if "spine.operators" in q and "FOR SHARE" in q.upper() and depth >= 1
                    ]
                    self.assertTrue(
                        locked_ops,
                        "attest_verification must lock spine.operators FOR SHARE inside tx",
                    )
                    locked_roles = [
                        q for q, _, depth in conn.state["queries"]
                        if "LOCK TABLE SPINE.OPERATOR_ROLES IN SHARE MODE" in " ".join(q.split()).upper()
                        and depth >= 1
                    ]
                    self.assertTrue(
                        locked_roles,
                        "attest_verification must lock spine.operator_roles IN SHARE MODE inside tx",
                    )

    def test_inactive_and_unknown_operators_refused_by_attest_verification(self):
        """Defect 1: disabled or absent spine.operators handle must be refused."""
        for handle in ("fictional-retired", "ghost-not-in-directory"):
            with self.subTest(handle=handle):
                conn = self._make_attest_conn()
                with mock.patch(
                    "packages.spine.verification.leaf_class_and_source",
                    return_value=("utility.fuel_gas", "ratified", "operator_attestation", {}),
                ), mock.patch("packages.spine.verification.commit_action") as m_commit:
                    with self.assertRaises(ValueError):
                        attest_verification(
                            conn,
                            tenant_id=TENANT_ID,
                            card_id=CARD_ID,
                            actor_ref=handle,
                            reason_code=VALID_CODE,
                            evidence=EVIDENCE,
                        )
                    self.assertEqual(conn.state["writes"], [])
                    m_commit.assert_not_called()
                    if handle == "ghost-not-in-directory":
                        locked_roles = [
                            q for q, _, _ in conn.state["queries"]
                            if "LOCK TABLE SPINE.OPERATOR_ROLES" in " ".join(q.split()).upper()
                        ]
                        self.assertEqual(
                            locked_roles,
                            [],
                            "unknown handle must fail before locking spine.operator_roles",
                        )

    def test_non_read_committed_isolation_refused_by_attest_and_ride_back(self):
        """Side-Kick R1 [P1]: REPEATABLE READ / SERIALIZABLE snapshots cannot
        bypass LOCK TABLE spine.operator_roles IN SHARE MODE."""
        for iso in ("repeatable read", "serializable"):
            with self.subTest(isolation=iso):
                conn = self._make_attest_conn(isolation=iso)
                with mock.patch(
                    "packages.spine.verification.leaf_class_and_source",
                    return_value=("utility.fuel_gas", "ratified", "operator_attestation", {}),
                ), mock.patch("packages.spine.verification.commit_action") as m_commit:
                    with self.assertRaises(ValueError) as caught:
                        attest_verification(
                            conn,
                            tenant_id=TENANT_ID,
                            card_id=CARD_ID,
                            actor_ref="dean-rivera",
                            reason_code=VALID_CODE,
                            evidence=EVIDENCE,
                        )
                    self.assertIn("READ COMMITTED", str(caught.exception))
                    self.assertEqual(conn.state["writes"], [])
                    m_commit.assert_not_called()
                rb_conn = self._make_attest_conn(isolation=iso)
                with self.assertRaises(ValueError) as rb_caught:
                    ride_back.approve(
                        rb_conn,
                        tenant_id=TENANT_ID,
                        card_id=CARD_ID,
                        approver_ref="dean-rivera",
                        reason="Confirm fix held for reporter.",
                    )
                self.assertIn("READ COMMITTED", str(rb_caught.exception))
                self.assertEqual(rb_conn.state["writes"], [])

    def test_is_shield_seat_enforces_assert_session_tenant(self):
        """Side-Kick R1 [P1]: is_shield_seat must call assert_session_tenant and
        never fail open to False when app.tenant_id is unset or mismatched."""
        from packages.spine import roles

        for bad_tenant in ("", "00000000-0000-4000-8000-000000000099"):
            with self.subTest(session_tenant=repr(bad_tenant)):
                conn = self._make_attest_conn(session_tenant=bad_tenant)
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        roles.is_shield_seat(cur, TENANT_ID, "shield-officer")

    def test_active_non_shield_operator_succeeds_in_attest_verification(self):
        """Control: active non-shield operator passes locked checks and commits."""
        conn = self._make_attest_conn()
        with mock.patch(
            "packages.spine.verification.leaf_class_and_source",
            return_value=("utility.fuel_gas", "ratified", "operator_attestation", {}),
        ), mock.patch("packages.spine.verification.commit_action") as m_commit:
            result = attest_verification(
                conn,
                tenant_id=TENANT_ID,
                card_id=CARD_ID,
                actor_ref="dean-rivera",
                reason_code=VALID_CODE,
                evidence=EVIDENCE,
            )
        self.assertEqual(result["resolve"], "verified_resolved")
        self.assertEqual(result["attested_by"], "dean-rivera")
        m_commit.assert_called_once()

    def test_http_console_attest_verification_refuses_shield_seats_403(self):
        """Defect 1 HTTP boundary: shield_officer & shield_backup receive 403
        and attest_verification is never called."""
        directory = _default_directory()
        for handle, oid in (("shield-officer", OP_SHIELD_ID), ("shield-backup", OP_BACKUP_ID)):
            with self.subTest(seat=handle):
                conn = self._make_attest_conn(directory)

                @contextmanager
                def fake_conn():
                    yield conn

                app_mod.app.dependency_overrides[require_operator] = (
                    lambda h=handle, o=oid: _witnessed(h, o)
                )
                try:
                    with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                            mock.patch.object(console_api, "_conn", fake_conn), \
                            mock.patch.object(console_api, "_shield_conn", fake_conn), \
                            mock.patch.object(
                                console_api, "attest_verification",
                                side_effect=AssertionError("store must not be entered for shield seat"),
                            ):
                        client = TestClient(app_mod.app)
                        resp = client.post(
                            f"/api/console/cards/{CARD_ID}/attest-verification",
                            json={"reason_code": VALID_CODE, "evidence": EVIDENCE},
                        )
                finally:
                    app_mod.app.dependency_overrides.pop(require_operator, None)
                self.assertEqual(resp.status_code, 403, resp.text)
                self.assertEqual(resp.json()["detail"]["code"], "shield_seat")

    def test_http_console_attest_and_ride_back_translate_store_shield_race_to_403(self):
        """Defense-in-depth: if a concurrent shield promotion happens after the
        route precheck and the store raises ShieldSeatRefused under lock, both
        HTTP routes still translate it to HTTP 403."""
        from packages.spine.roles import ShieldSeatRefused

        directory = _default_directory()
        cases = (
            (
                "attest",
                f"/api/console/cards/{CARD_ID}/attest-verification",
                {"reason_code": VALID_CODE, "evidence": EVIDENCE},
                console_api,
                "attest_verification",
            ),
            (
                "ride_back",
                f"/api/console/cards/{CARD_ID}/ride-back",
                {"reason": "Confirm fix held for reporter."},
                ride_back,
                "approve",
            ),
        )
        for label, path, payload, target_mod, attr in cases:
            with self.subTest(route=label):
                conn = self._make_attest_conn(directory)

                @contextmanager
                def fake_conn():
                    yield conn

                app_mod.app.dependency_overrides[require_operator] = (
                    lambda: _witnessed("dean-rivera", OP_DEAN_ID)
                )
                try:
                    with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                            mock.patch.object(console_api, "_conn", fake_conn), \
                            mock.patch.object(console_api, "_shield_conn", fake_conn), \
                            mock.patch.object(target_mod, attr, side_effect=ShieldSeatRefused()):
                        client = TestClient(app_mod.app)
                        resp = client.post(path, json=payload)
                finally:
                    app_mod.app.dependency_overrides.pop(require_operator, None)
                self.assertEqual(resp.status_code, 403, resp.text)
                self.assertEqual(resp.json()["detail"]["code"], "shield_seat")


class RideBackShieldSeparationZeroDbTest(unittest.TestCase):
    """Defect 2: ride_back.approve + console_approve_ride_back."""

    def _make_ride_back_conn(self, directory=None):
        directory = directory or _default_directory()

        def handler(sql, params, state):
            matched = _match_operator_query(sql, params, directory)
            if matched != "__UNHANDLED__":
                return matched
            compact = " ".join(sql.split())
            if compact.startswith("SELECT synthetic FROM spine.tenants"):
                return (True,)
            if compact.startswith("SELECT 1 FROM spine.cards"):
                return (1,)
            if compact.startswith("SELECT implicated_refs FROM spine.cards"):
                return (None,)
            if compact.startswith("SELECT EXISTS (SELECT 1 FROM spine.reports"):
                return (False,)
            if compact.startswith("SELECT report_id FROM spine.reports"):
                return (REPORT_ID,)
            if compact == "SELECT clock_timestamp()":
                return (FIXED_NOW,)
            if compact.startswith("INSERT INTO spine.approvals"):
                return (APPROVAL_ID,)
            if compact.startswith("INSERT INTO spine.ride_back_asks"):
                return (ASK_ID,)
            if compact.startswith("INSERT INTO spine.event_staging"):
                return (STAGING_ID, FIXED_NOW)
            raise AssertionError(f"Unexpected SQL in ride_back zero-DB test: {compact}")

        return _FakeConn(handler)

    def test_unstripped_and_invisible_approver_ref_rejected_before_any_write(self):
        """Defect 2: unstripped or invisible/control approver_ref must raise
        ValueError before inserting approvals or asks."""
        for bad in ("", "   ", "\u200b", " dean-rivera", "dean-rivera ", " shield-officer ", "dean\trivera"):
            with self.subTest(approver_ref=repr(bad)):
                conn = self._make_ride_back_conn()
                with self.assertRaises(ValueError):
                    ride_back.approve(
                        conn,
                        tenant_id=TENANT_ID,
                        card_id=CARD_ID,
                        approver_ref=bad,
                        reason="Confirm fix held for reporter.",
                    )
                self.assertEqual(conn.state["writes"], [])
                # #3302: tenancy runs strictly before approver_ref validation;
                # zero operator, card, approval, or ask SQL executes.
                self.assertEqual(
                    [q for q, _, _ in conn.state["queries"]],
                    ["SELECT spine.current_tenant()"],
                )

    def test_shield_seats_refused_by_ride_back_approve_with_zero_writes(self):
        """Defect 2: shield_officer and shield_backup refused with PermissionError."""
        for seat in ("shield-officer", "shield-backup"):
            with self.subTest(seat=seat):
                conn = self._make_ride_back_conn()
                with mock.patch.object(ride_back, "askable", return_value=(True, None)), \
                        mock.patch.object(ride_back, "newest_ask", return_value=None), \
                        mock.patch.object(ride_back, "_escalation_open", return_value=False), \
                        mock.patch.object(
                            ride_back, "leaf_class_and_source",
                            return_value=("access.entrance", "machine", "reporter_ride_back", {}),
                        ), \
                        mock.patch.object(ride_back, "words", return_value="Did the fix hold?"):
                    with self.assertRaises(PermissionError):
                        ride_back.approve(
                            conn,
                            tenant_id=TENANT_ID,
                            card_id=CARD_ID,
                            approver_ref=seat,
                            reason="Confirm fix held for reporter.",
                        )
                self.assertEqual(conn.state["writes"], [])
                locked_ops = [
                    q for q, _, depth in conn.state["queries"]
                    if "spine.operators" in q and "FOR SHARE" in q.upper() and depth >= 1
                ]
                self.assertTrue(
                    locked_ops,
                    "ride_back.approve must lock spine.operators FOR SHARE inside tx",
                )

    def test_inactive_and_unknown_operators_refused_by_ride_back_approve(self):
        """Defect 2: disabled or unknown approver_ref refused with ValueError."""
        for handle in ("fictional-retired", "ghost-approver"):
            with self.subTest(handle=handle):
                conn = self._make_ride_back_conn()
                with mock.patch.object(ride_back, "askable", return_value=(True, None)), \
                        mock.patch.object(ride_back, "newest_ask", return_value=None), \
                        mock.patch.object(ride_back, "_escalation_open", return_value=False):
                    with self.assertRaises(ValueError):
                        ride_back.approve(
                            conn,
                            tenant_id=TENANT_ID,
                            card_id=CARD_ID,
                            approver_ref=handle,
                            reason="Confirm fix held for reporter.",
                        )
                self.assertEqual(conn.state["writes"], [])

    def test_active_non_shield_operator_succeeds_in_ride_back_approve(self):
        """Control: active non-shield operator approves ride-back ask."""
        conn = self._make_ride_back_conn()
        with mock.patch.object(ride_back, "askable", return_value=(True, None)), \
                mock.patch.object(ride_back, "newest_ask", return_value=None), \
                mock.patch.object(ride_back, "_escalation_open", return_value=False), \
                mock.patch.object(
                    ride_back, "leaf_class_and_source",
                    return_value=("access.entrance", "machine", "reporter_ride_back", {}),
                ), \
                mock.patch.object(ride_back, "words", return_value="Did the fix hold?"):
            out = ride_back.approve(
                conn,
                tenant_id=TENANT_ID,
                card_id=CARD_ID,
                approver_ref="dean-rivera",
                reason="Confirm fix held for reporter.",
            )
        self.assertEqual(out["state"], "approved")
        self.assertEqual(out["approved_by"], "dean-rivera")

    def test_http_console_approve_ride_back_refuses_shield_seats_403(self):
        """Defect 2 HTTP boundary: shield_officer & shield_backup receive 403."""
        directory = _default_directory()
        for handle, oid in (("shield-officer", OP_SHIELD_ID), ("shield-backup", OP_BACKUP_ID)):
            with self.subTest(seat=handle):
                conn = self._make_ride_back_conn(directory)

                @contextmanager
                def fake_conn():
                    yield conn

                app_mod.app.dependency_overrides[require_operator] = (
                    lambda h=handle, o=oid: _witnessed(h, o)
                )
                try:
                    with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                            mock.patch.object(console_api, "_conn", fake_conn), \
                            mock.patch.object(console_api, "_shield_conn", fake_conn), \
                            mock.patch.object(
                                ride_back, "approve",
                                side_effect=AssertionError("store must not be entered for shield seat"),
                            ):
                        client = TestClient(app_mod.app)
                        resp = client.post(
                            f"/api/console/cards/{CARD_ID}/ride-back",
                            json={"reason": "Confirm fix held for reporter."},
                        )
                finally:
                    app_mod.app.dependency_overrides.pop(require_operator, None)
                self.assertEqual(resp.status_code, 403, resp.text)
                self.assertEqual(resp.json()["detail"]["code"], "shield_seat")


class HandoffShieldSeparationZeroDbTest(unittest.TestCase):
    """Defect 3: triage/handoff.py + 3 console_api handoff acting routes."""

    def _artifact_body(self, owner_handle: str = "dean-rivera") -> dict:
        return {
            "request_id": REQUEST_ID,
            "replaces_artifact_id": None,
            "reason": "Fictional standing emergency handoff ladder ratification.",
            "owner_handle": owner_handle,
            "contacts": [{"contact_ref": "campus-safety-desk", "endpoint": "555-0142"}],
            "template_id": handoff.TEMPLATE_ID,
            "mode": "fake_auto",
        }

    def _persisted_artifact_row(self, *, ratifier_id: str, ratified_by: str,
                                owner_id: str, owner_handle: str) -> dict:
        body = self._artifact_body(owner_handle=owner_handle)
        req_snap = {
            "action": "ratify",
            "tenant_id": TENANT_ID,
            "actor_id": ratifier_id,
            "body": body,
            "graph_release_ref": "meridian-ridge-graph/v0",
        }
        snap = {
            "schema": handoff.SCHEMA,
            "simulation": True,
            "tenant_id": TENANT_ID,
            "artifact_id": ARTIFACT_ID,
            "request_id": REQUEST_ID,
            "request_snapshot": req_snap,
            "revision": 1,
            "replaces_artifact_id": None,
            "class": "emergency_handoff",
            "mode": "fake_auto",
            "ratifier_operator_id": ratifier_id,
            "ratified_by": ratified_by,
            "owner_operator_id": owner_id,
            "owner_handle": owner_handle,
            "contacts": body["contacts"],
            "template_id": handoff.TEMPLATE_ID,
            "template_text": handoff.TEMPLATE,
            "slot_types": {"card_id": "uuid", "report_id": "uuid"},
            "graph_release_ref": "meridian-ridge-graph/v0",
            "settings_version": 1,
            "valid_from": FIXED_NOW.isoformat(),
            "expires_at": FIXED_EXPIRES.isoformat(),
        }
        canon_snap = handoff.canonical(snap)
        return {
            **snap,
            "artifact_snapshot": snap,
            "artifact_sha256": hashlib.sha256(canon_snap).hexdigest(),
            "artifact_canonical_hex": canon_snap.hex(),
            "request_canonical_hex": handoff.canonical(req_snap).hex(),
            "ratification_proof": {"artifact_id": ARTIFACT_ID, "_actor": {"type": "human", "ref": ratified_by}},
        }

    def _make_handoff_conn(self, directory=None, *, artifact_row=None,
                           episode_owner_id=None, isolation: str = "read committed",
                           isolation_level=None, intent_row=None, enter_actors=None,
                           enter_row=None, restore_row=None, runtime_reason=None):
        directory = directory or _default_directory()
        episode_state = {"owner_operator_id": episode_owner_id}

        def handler(sql, params, state):
            compact = " ".join(sql.split())
            if compact.startswith("WITH m AS (SELECT clock_timestamp() AS moment)"):
                return (None, runtime_reason)
            matched = _match_operator_query(
                sql, params, directory, isolation=isolation,
            )
            if matched != "__UNHANDLED__":
                return matched
            if compact.startswith("SELECT synthetic FROM spine.tenants"):
                return (True,)
            if compact.startswith("SELECT settings FROM spine.emergency_handoff_settings"):
                return (dict(handoff.SETTINGS),)
            if compact.startswith("SELECT tenant_id FROM spine.tenants"):
                return (TENANT_ID,)
            if compact.startswith("SELECT to_jsonb(a) FROM spine.emergency_handoff_artifacts"):
                if "request_id=" in compact:
                    return None
                return (artifact_row,) if artifact_row is not None else None
            if compact.startswith("SELECT artifact_id FROM spine.emergency_handoff_heads"):
                return (ARTIFACT_ID,)
            if compact.startswith("SELECT 1 FROM spine.emergency_handoff_revocations"):
                return None
            if compact.startswith("SELECT to_jsonb(r),r.revoked_at FROM spine.emergency_handoff_revocations"):
                return None
            if compact == "SELECT clock_timestamp()":
                return (FIXED_NOW,)
            if compact.startswith("SELECT r.release_id FROM spine.graph_releases"):
                return ("meridian-ridge-graph/v0",)
            if compact.startswith("SELECT card_id FROM spine.emergency_handoffs"):
                return (CARD_ID,)
            if compact.startswith("SELECT card_id FROM spine.cards") or compact.startswith("SELECT 1 FROM spine.cards"):
                return (CARD_ID,)
            if compact.startswith("SELECT 1 FROM spine.emergency_handoff_heads"):
                return (1,)
            if compact.startswith("SELECT 1 FROM spine.emergency_handoffs"):
                return (1,)
            if compact.startswith("SELECT 1 FROM spine.emergency_handoff_outbox"):
                return ("__rows__", [])
            if compact.startswith("SELECT a.attempt_id,a.status,a.outcome,a.expected_store_uuid"):
                return restore_row
            if compact.startswith("SELECT h.phase,h.contact_index,h.artifact_id,spine.eh_invalid_reason(h)"):
                return intent_row
            if compact.startswith("SELECT h.owner_operator_id, x.ratifier_operator_id, x.owner_operator_id"):
                return enter_actors
            if compact.startswith("SELECT a.request_snapshot,a.request_sha256,a.request_canonical_hex,a.expected_store_uuid"):
                return enter_row
            if compact.startswith("SELECT owner_operator_id,claim_requests,phase,recovery_pending"):
                return (episode_state["owner_operator_id"], {}, "awaiting_human", False)
            if compact.startswith("SELECT to_jsonb(h) FROM spine.emergency_handoffs h"):
                return ({
                    "episode_id": EPISODE_ID,
                    "card_id": CARD_ID,
                    "origin_at": FIXED_NOW.isoformat(),
                    "origin_basis": "callback_stage",
                    "first_due_at": FIXED_NOW.isoformat(),
                    "predecessor": None,
                    "phase": "awaiting_human",
                    "manual_reason": None,
                    "artifact_id": ARTIFACT_ID,
                    "artifact_sha256": "0" * 64,
                    "contact_index": 0,
                    "next_due_at": None,
                    "owner_operator_id": episode_state["owner_operator_id"],
                    "page_id": None,
                    "page_status": "not_due",
                    "first_attempt_at": None,
                    "first_deadline_missed_at": None,
                    "last_observed_at": FIXED_NOW.isoformat(),
                    "recovery_pending": False,
                },)
            if compact.startswith("SELECT to_jsonb(a),o.state FROM spine.emergency_handoff_attempts"):
                return ("__rows__", [])
            if compact.startswith("INSERT INTO spine.emergency_handoff_artifacts"):
                return (ARTIFACT_ID,)
            if compact.startswith("INSERT INTO spine.emergency_handoff_revocations"):
                return (FIXED_NOW, "dean-rivera")
            if compact.startswith("INSERT INTO spine.emergency_handoff_attempts"):
                return ("99999999-9999-4999-8999-999999999991",)
            if compact.startswith("UPDATE spine.emergency_handoff_outbox"):
                return (1,)
            if compact.startswith("INSERT INTO spine.emergency_handoff_permits"):
                return ("99999999-9999-4999-8999-999999999992",)
            if compact.startswith("UPDATE spine.emergency_handoffs"):
                episode_state["owner_operator_id"] = params[0]
                return None
            raise AssertionError(f"Unexpected SQL in handoff zero-DB test: {compact}")

        return _FakeConn(handler, isolation_level=isolation_level)

    def test_ratify_artifact_refuses_shield_seat_caller_403(self):
        """Defect 3: shield_officer / shield_backup cannot ratify standing authority."""
        for handle, oid in (("shield-officer", OP_SHIELD_ID), ("shield-backup", OP_BACKUP_ID)):
            with self.subTest(caller=handle):
                conn = self._make_handoff_conn()
                with self.assertRaises(handoff.HandoffRefused) as caught:
                    handoff.ratify_artifact(
                        conn,
                        tenant_id=TENANT_ID,
                        operator=_witnessed(handle, oid),
                        body=self._artifact_body(owner_handle="dean-rivera"),
                    )
                self.assertEqual(caught.exception.code, "shield_seat")
                self.assertEqual(caught.exception.status, 403)
                self.assertEqual(conn.state["writes"], [])

    def test_ratify_artifact_refuses_shield_seat_as_owner_handle_403(self):
        """Defect 3: non-shield caller cannot designate shield_officer / shield_backup
        as owner_handle in a standing emergency-handoff artifact."""
        for shield_owner in ("shield-officer", "shield-backup"):
            with self.subTest(owner_handle=shield_owner):
                conn = self._make_handoff_conn()
                with self.assertRaises(handoff.HandoffRefused) as caught:
                    handoff.ratify_artifact(
                        conn,
                        tenant_id=TENANT_ID,
                        operator=_witnessed("dean-rivera", OP_DEAN_ID),
                        body=self._artifact_body(owner_handle=shield_owner),
                    )
                self.assertEqual(caught.exception.code, "shield_seat")
                self.assertEqual(caught.exception.status, 403)
                self.assertEqual(conn.state["writes"], [])

    def test_revoke_artifact_refuses_shield_seat_caller_403(self):
        """Defect 3: shield_officer / shield_backup cannot revoke standing authority."""
        row = self._persisted_artifact_row(
            ratifier_id=OP_DEAN_ID, ratified_by="dean-rivera",
            owner_id=OP_DEAN_ID, owner_handle="dean-rivera",
        )
        for handle, oid in (("shield-officer", OP_SHIELD_ID), ("shield-backup", OP_BACKUP_ID)):
            with self.subTest(caller=handle):
                conn = self._make_handoff_conn(artifact_row=row)
                with self.assertRaises(handoff.HandoffRefused) as caught:
                    handoff.revoke_artifact(
                        conn,
                        tenant_id=TENANT_ID,
                        operator=_witnessed(handle, oid),
                        artifact_id=ARTIFACT_ID,
                        body={"request_id": REQUEST_ID, "reason": "Fictional revoke attempt."},
                    )
                self.assertEqual(caught.exception.code, "shield_seat")
                self.assertEqual(caught.exception.status, 403)
                self.assertEqual(conn.state["writes"], [])

    def test_revoke_artifact_admits_active_non_shield_caller_store_and_http(self):
        """Control: active non-shield operator revokes standing authority via both
        direct store call and HTTP POST /emergency-handoff/artifacts/{id}/revoke."""
        row = self._persisted_artifact_row(
            ratifier_id=OP_DEAN_ID, ratified_by="dean-rivera",
            owner_id=OP_DEAN_ID, owner_handle="dean-rivera",
        )
        conn = self._make_handoff_conn(artifact_row=row)
        out = handoff.revoke_artifact(
            conn,
            tenant_id=TENANT_ID,
            operator=_witnessed("dean-rivera", OP_DEAN_ID),
            artifact_id=ARTIFACT_ID,
            body={"request_id": REQUEST_ID, "reason": "Fictional exercise complete."},
        )
        self.assertEqual(out["artifact_id"], ARTIFACT_ID)
        self.assertEqual(out["revoked_by"], "dean-rivera")
        self.assertIs(out["already_recorded"], False)

        http_conn = self._make_handoff_conn(artifact_row=row)

        @contextmanager
        def fake_conn():
            yield http_conn

        app_mod.app.dependency_overrides[require_operator] = (
            lambda: _witnessed("dean-rivera", OP_DEAN_ID)
        )
        try:
            with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                    mock.patch.object(console_api, "_conn", fake_conn), \
                    mock.patch.object(console_api, "_shield_conn", fake_conn):
                client = TestClient(app_mod.app)
                resp = client.post(
                    f"/api/console/emergency-handoff/artifacts/{ARTIFACT_ID}/revoke",
                    json={"request_id": REQUEST_ID, "reason": "Fictional exercise complete."},
                )
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)
        self.assertEqual(resp.status_code, 200, resp.text)
        self.assertEqual(resp.json()["revoked_by"], "dean-rivera")

    def test_load_authority_refuses_shield_ratifier_or_shield_owner(self):
        """Defect 3: load_authority must refuse to mint HandoffAuthority when
        either ratified_by or owner_handle holds a shield seat."""
        cases = (
            ("shield_owner", OP_DEAN_ID, "dean-rivera", OP_SHIELD_ID, "shield-officer"),
            ("shield_backup_owner", OP_DEAN_ID, "dean-rivera", OP_BACKUP_ID, "shield-backup"),
            ("shield_ratifier", OP_SHIELD_ID, "shield-officer", OP_DEAN_ID, "dean-rivera"),
            ("shield_backup_ratifier", OP_BACKUP_ID, "shield-backup", OP_DEAN_ID, "dean-rivera"),
        )
        for label, rat_id, rat_handle, own_id, own_handle in cases:
            with self.subTest(case=label):
                row = self._persisted_artifact_row(
                    ratifier_id=rat_id, ratified_by=rat_handle,
                    owner_id=own_id, owner_handle=own_handle,
                )
                conn = self._make_handoff_conn(artifact_row=row)
                with mock.patch.object(handoff, "_proof_status", return_value="sealed"):
                    with self.assertRaises(handoff.HandoffRefused) as caught:
                        handoff.load_authority(conn, tenant_id=TENANT_ID, artifact_id=ARTIFACT_ID)
                self.assertEqual(caught.exception.code, "owner_unavailable")

    def test_load_authority_admits_active_non_shield_actors(self):
        """Control: active non-shield ratifier and owner load HandoffAuthority."""
        row = self._persisted_artifact_row(
            ratifier_id=OP_DEAN_ID, ratified_by="dean-rivera",
            owner_id=OP_DEAN_ID, owner_handle="dean-rivera",
        )
        conn = self._make_handoff_conn(artifact_row=row)
        with mock.patch.object(handoff, "_proof_status", return_value="sealed"):
            authority = handoff.load_authority(conn, tenant_id=TENANT_ID, artifact_id=ARTIFACT_ID)
        self.assertEqual(authority.artifact_id, ARTIFACT_ID)
        self.assertEqual(authority.owner_operator_id, OP_DEAN_ID)

    def test_claim_handoff_refuses_shield_seat_caller_403(self):
        """Defect 3: shield_officer / shield_backup cannot claim active episodes."""
        for handle, oid in (("shield-officer", OP_SHIELD_ID), ("shield-backup", OP_BACKUP_ID)):
            with self.subTest(caller=handle):
                conn = self._make_handoff_conn()
                with self.assertRaises(handoff.HandoffRefused) as caught:
                    handoff.claim_handoff(
                        conn,
                        tenant_id=TENANT_ID,
                        operator=_witnessed(handle, oid),
                        episode_id=EPISODE_ID,
                        body={"request_id": REQUEST_ID, "reason": "Fictional claim attempt."},
                    )
                self.assertEqual(caught.exception.code, "shield_seat")
                self.assertEqual(caught.exception.status, 403)
                self.assertEqual(conn.state["writes"], [])

    def test_claim_handoff_sends_the_claim_of_an_episode_owned_by_a_shield_seat(self):
        """When an episode's owner holds a shield seat, claim_handoff does not
        refuse with already_owned: it sends the ownership UPDATE. This fake has
        no database guard, so whether the takeover commits is proven only by
        test_p0_2510_shield_separation_pg.py's
        test_an_operator_takes_over_from_an_owner_given_a_shield_seat."""
        conn = self._make_handoff_conn(episode_owner_id=OP_SHIELD_ID)
        handoff.claim_handoff(
            conn,
            tenant_id=TENANT_ID,
            operator=_witnessed("dean-rivera", OP_DEAN_ID),
            episode_id=EPISODE_ID,
            body={"request_id": REQUEST_ID, "reason": "Reclaim episode from shield-promoted seat."},
        )
        [(sql, params)] = conn.state["writes"]
        self.assertIn("UPDATE spine.emergency_handoffs SET owner_operator_id", sql)
        self.assertEqual((params[0], params[3]), (OP_DEAN_ID, EPISODE_ID))

        # Control: active non-shield owner still refuses with already_owned
        conn_active = self._make_handoff_conn(episode_owner_id=OP_DEAN_ID)
        with self.assertRaises(handoff.HandoffRefused) as caught:
            handoff.claim_handoff(
                conn_active,
                tenant_id=TENANT_ID,
                operator=_witnessed("dean-rivera", OP_DEAN_ID),
                episode_id=EPISODE_ID,
                body={"request_id": REQUEST_ID, "reason": "Should be refused as already owned."},
            )
        self.assertEqual(caught.exception.code, "already_owned")
        self.assertEqual(conn_active.state["writes"], [])

    def test_episode_reports_unavailable_owner_status_for_shield_seat(self):
        """Side-Kick R1 [P2]: _episode() must report owner_status='unavailable'
        (never 'active') for a shield-promoted owner, matching load_authority."""
        cases = (
            ("shield_officer", OP_SHIELD_ID, "shield-officer", "unavailable"),
            ("shield_backup", OP_BACKUP_ID, "shield-backup", "unavailable"),
            ("active_non_shield", OP_DEAN_ID, "dean-rivera", "active"),
            ("disabled_non_shield", OP_INACTIVE_ID, "fictional-retired", "disabled"),
            ("unassigned", None, None, "unassigned"),
        )
        for label, owner_id, want_handle, want_status in cases:
            with self.subTest(case=label):
                conn = self._make_handoff_conn(episode_owner_id=owner_id)
                with conn.cursor() as cur:
                    ep = handoff._episode(cur, TENANT_ID, EPISODE_ID)
                self.assertEqual(ep["owner_handle"], want_handle)
                self.assertEqual(ep["owner_status"], want_status)

    def test_bindable_and_runtime_read_embed_correlated_shield_seats_fragment(self):
        """Side-Kick R2 [P1]+[P2]: _BINDABLE (preserved inside _MOVABLE) and
        _RUNTIME_READ must exclude shield seats via roles.SHIELD_SEATS_CORRELATED."""
        from packages.spine import roles

        self.assertTrue(hasattr(roles, "SHIELD_SEATS_CORRELATED"))
        self.assertIn(roles.SHIELD_SEATS_CORRELATED, handoff._BINDABLE)
        self.assertIn(handoff._BINDABLE, handoff._MOVABLE)
        self.assertIn(roles.SHIELD_SEATS_CORRELATED, handoff._RUNTIME_READ)

    def test_intent_refuses_shield_actor_or_episode_owner_without_burning_permits(self):
        """Side-Kick R2 [P1] #1+#2: _intent() must refuse with owner_unavailable
        BEFORE inserting attempts, claiming outbox, or burning permits when any of
        (ratifier, artifact owner, episode owner) holds a shield seat; 3 cycles via
        _isolated route to drift with 0 permits burned."""
        fake = SimpleNamespace(store_uuid="99999999-9999-4999-8999-999999999999")
        cases = (
            ("promoted_episode_owner", OP_DEAN_ID, OP_DEAN_ID, OP_SHIELD_ID),
            ("promoted_artifact_owner", OP_DEAN_ID, OP_SHIELD_ID, OP_DEAN_ID),
            ("promoted_ratifier", OP_SHIELD_ID, OP_DEAN_ID, OP_DEAN_ID),
        )
        for label, rat_oid, art_oid, ep_oid in cases:
            with self.subTest(case=label):
                intent_row = (
                    "queued", 0, ARTIFACT_ID, None, 1, None, None, None, None,
                    rat_oid, art_oid, ep_oid,
                )
                conn = self._make_handoff_conn(intent_row=intent_row)
                out = {"claimed": 0, "advanced": 0, "manual": {}, "held": {"drift": 0, "cap": 0},
                       "contention": 0, "failures": []}
                with self.assertRaises(handoff.HandoffRefused) as caught:
                    handoff._intent(conn, TENANT_ID, EPISODE_ID, fake, "claimant-r2", out)
                self.assertEqual(caught.exception.code, "owner_unavailable")
                self.assertEqual(conn.state["writes"], [])
                self.assertEqual(out["claimed"], 0)

                # 3 consecutive isolated cycles -> drift=3, 0 permits burned, 0 claimed
                def fake_drift(_c, _t, _ep, o):
                    o["held"]["drift"] += 1

                with mock.patch.object(handoff, "_drift", side_effect=fake_drift):
                    for _ in range(3):
                        handoff._isolated(
                            conn, TENANT_ID, EPISODE_ID, out,
                            lambda: handoff._intent(conn, TENANT_ID, EPISODE_ID, fake, "claimant-r2", out),
                        )
                self.assertEqual(out["held"]["drift"], 3)
                self.assertEqual(out["claimed"], 0)
                self.assertEqual(conn.state["writes"], [])

    def test_enter_refuses_promoted_episode_owner_before_fake_lookup_or_accept(self):
        """Side-Kick R2 [P1] #1: _enter() C.2 fence must refuse with owner_unavailable
        when h.owner_operator_id holds a shield seat (even if artifact ratifier/owner
        are non-shield), making 0 calls to fake.lookup or fake.accept."""
        row = self._persisted_artifact_row(
            ratifier_id=OP_DEAN_ID, ratified_by="dean-rivera",
            owner_id=OP_DEAN_ID, owner_handle="dean-rivera",
        )
        fake_req = {
            "artifact_id": ARTIFACT_ID,
            "artifact_sha256": row["artifact_sha256"],
            "contact_index": 0,
            "contact_ref": "campus-safety-desk",
            "endpoint": "555-0142",
        }
        raw = handoff.canonical(fake_req)
        digest = hashlib.sha256(raw).hexdigest()
        conn = self._make_handoff_conn(
            artifact_row=row,
            enter_actors=(OP_SHIELD_ID, OP_DEAN_ID, OP_DEAN_ID),
            enter_row=(fake_req, digest, raw.hex(), "99999999-9999-4999-8999-999999999999"),
        )

        class _NeverCallFake:
            def lookup(self, **_kw):
                raise AssertionError("fake.lookup must not be called for shield-owned episode")

            def accept(self, *_a, **_kw):
                raise AssertionError("fake.accept must not be called for shield-owned episode")

        out = {"entered": 0, "accepted": 0, "refused": 0, "unknown": 0,
               "over_budget": 0, "failures": []}
        with mock.patch.object(handoff, "_proof_status", return_value="sealed"):
            with self.assertRaises(handoff.HandoffRefused) as caught:
                handoff._enter(
                    conn, TENANT_ID, EPISODE_ID, _NeverCallFake(), "claimant-r2",
                    "99999999-9999-4999-8999-999999999991", 1,
                    "99999999-9999-4999-8999-999999999992", ARTIFACT_ID, out,
                )
        self.assertEqual(caught.exception.code, "owner_unavailable")
        self.assertEqual(out["entered"], 0)
        self.assertEqual(conn.state["writes"], [])

    def test_claim_handoff_refuses_autocommit_repeatable_read_and_tx_isolation(self):
        """Side-Kick R2 [P1] #3: _connection() refuses autocommit=True with
        IsolationLevel.REPEATABLE_READ/SERIALIZABLE even when idle SHOW returns
        'read committed', and claim_handoff() also checks SHOW inside its tx."""
        for level in (psycopg.IsolationLevel.REPEATABLE_READ, psycopg.IsolationLevel.SERIALIZABLE):
            with self.subTest(isolation_level=level):
                conn = self._make_handoff_conn(isolation="read committed", isolation_level=level)
                with self.assertRaises(handoff.HandoffRefused) as caught:
                    handoff.claim_handoff(
                        conn,
                        tenant_id=TENANT_ID,
                        operator=_witnessed("dean-rivera", OP_DEAN_ID),
                        episode_id=EPISODE_ID,
                        body={"request_id": REQUEST_ID, "reason": "Must refuse non-RC isolation."},
                    )
                self.assertEqual(caught.exception.code, "connection_contract")
                self.assertEqual(conn.state["writes"], [])

        # Also verify in-transaction SHOW transaction_isolation check inside claim_handoff
        call_count = {"show": 0}
        directory = _default_directory()

        def tx_iso_handler(sql, params, state):
            compact = " ".join(sql.split())
            if compact == "SHOW transaction_isolation":
                call_count["show"] += 1
                # First call is idle _connection(); second call is inside tx!
                return ("read committed",) if call_count["show"] == 1 else ("repeatable read",)
            return _match_operator_query(sql, params, directory)

        tx_conn = _FakeConn(tx_iso_handler)
        with self.assertRaises(handoff.HandoffRefused) as caught:
            handoff.claim_handoff(
                tx_conn,
                tenant_id=TENANT_ID,
                operator=_witnessed("dean-rivera", OP_DEAN_ID),
                episode_id=EPISODE_ID,
                body={"request_id": REQUEST_ID, "reason": "Must refuse non-RC inside tx."},
            )
        self.assertEqual(caught.exception.code, "connection_contract")
        self.assertEqual(tx_conn.state["writes"], [])

    def test_read_artifact_reports_owner_unavailable_for_shield_actor(self):
        """Side-Kick R2 [P2] #4: read_artifact() reports effective_status='owner_unavailable'
        and runtime_reason='owner_unavailable' when _RUNTIME_READ finds a shield actor,
        and 'valid' / None when active non-shield."""
        row = self._persisted_artifact_row(
            ratifier_id=OP_DEAN_ID, ratified_by="dean-rivera",
            owner_id=OP_SHIELD_ID, owner_handle="shield-officer",
        )
        conn_shield = self._make_handoff_conn(artifact_row=row, runtime_reason="owner_unavailable")
        with mock.patch.object(handoff, "_proof_status", return_value="sealed"):
            res_shield = handoff.read_artifact(conn_shield, tenant_id=TENANT_ID, artifact_id=ARTIFACT_ID)
        self.assertEqual(res_shield["effective_status"], "owner_unavailable")
        self.assertEqual(res_shield["runtime_reason"], "owner_unavailable")

        row_ok = self._persisted_artifact_row(
            ratifier_id=OP_DEAN_ID, ratified_by="dean-rivera",
            owner_id=OP_DEAN_ID, owner_handle="dean-rivera",
        )
        conn_ok = self._make_handoff_conn(artifact_row=row_ok, runtime_reason=None)
        with mock.patch.object(handoff, "_proof_status", return_value="sealed"):
            res_ok = handoff.read_artifact(conn_ok, tenant_id=TENANT_ID, artifact_id=ARTIFACT_ID)
        self.assertEqual(res_ok["effective_status"], "valid")
        self.assertIsNone(res_ok["runtime_reason"])

    def test_restore_refuses_shield_actors_before_lookup_or_phase_clear(self):
        """Local-Attacker [P1] life-safety: _restore() (Pass 3 arm 3) must refuse
        with owner_unavailable BEFORE fake.lookup() and BEFORE clearing
        phase='manual_required' / manual_reason=NULL when ratifier, artifact owner,
        or episode owner holds a shield seat."""
        store_uuid = "99999999-9999-4999-8999-999999999999"

        class _NeverCallFake:
            def __init__(self):
                self.store_uuid = store_uuid

            def lookup(self, **_kw):
                raise AssertionError("fake.lookup must not be called for shield-held restore")

        cases = (
            ("promoted_ratifier_no_attempt", None, OP_SHIELD_ID, OP_DEAN_ID, OP_DEAN_ID),
            ("promoted_artifact_owner_pending", "99999999-9999-4999-8999-999999999991", OP_DEAN_ID, OP_SHIELD_ID, OP_DEAN_ID),
            ("promoted_episode_owner_pending", "99999999-9999-4999-8999-999999999991", OP_DEAN_ID, OP_DEAN_ID, OP_BACKUP_ID),
        )
        for label, att_id, rat_oid, art_oid, ep_oid in cases:
            with self.subTest(case=label):
                restore_row = (
                    att_id, "prepared" if att_id else None, None, store_uuid if att_id else None,
                    "0" * 64 if att_id else None, "pending" if att_id else None, False,
                    rat_oid, art_oid, ep_oid,
                )
                conn = self._make_handoff_conn(restore_row=restore_row)
                out = {"restored": 0, "manual": {}, "held": {"drift": 0, "cap": 0},
                       "contention": 0, "failures": []}
                with self.assertRaises(handoff.HandoffRefused) as caught:
                    handoff._restore(conn, TENANT_ID, EPISODE_ID, _NeverCallFake(), out)
                self.assertEqual(caught.exception.code, "owner_unavailable")
                self.assertEqual(out["restored"], 0)
                self.assertEqual(conn.state["writes"], [])

                # Via _isolated(), routes cleanly to _drift() with restored=0
                def fake_drift(_c, _t, _ep, o):
                    o["held"]["drift"] += 1

                with mock.patch.object(handoff, "_drift", side_effect=fake_drift):
                    handoff._isolated(
                        conn, TENANT_ID, EPISODE_ID, out,
                        lambda: handoff._restore(conn, TENANT_ID, EPISODE_ID, _NeverCallFake(), out),
                    )
                self.assertEqual(out["held"]["drift"], 1)
                self.assertEqual(out["restored"], 0)
                self.assertEqual(conn.state["writes"], [])

    def test_http_three_console_handoff_acting_routes_refuse_shield_seats_403(self):
        """Defect 3 HTTP boundary: all 3 acting handoff routes refuse shield
        seats with HTTP 403 without invoking the store writers."""
        routes = (
            (
                "ratify",
                "/api/console/emergency-handoff/artifacts",
                self._artifact_body(),
                "ratify_artifact",
            ),
            (
                "revoke",
                f"/api/console/emergency-handoff/artifacts/{ARTIFACT_ID}/revoke",
                {"request_id": REQUEST_ID, "reason": "Fictional revoke."},
                "revoke_artifact",
            ),
            (
                "claim",
                f"/api/console/emergency-handoffs/{EPISODE_ID}/claim",
                {"request_id": REQUEST_ID, "reason": "Fictional claim."},
                "claim_handoff",
            ),
        )
        directory = _default_directory()
        for label, path, payload, store_fn in routes:
            for handle, oid in (("shield-officer", OP_SHIELD_ID), ("shield-backup", OP_BACKUP_ID)):
                with self.subTest(route=label, seat=handle):
                    conn = self._make_handoff_conn(directory)

                    @contextmanager
                    def fake_conn():
                        yield conn

                    app_mod.app.dependency_overrides[require_operator] = (
                        lambda h=handle, o=oid: _witnessed(h, o)
                    )
                    try:
                        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                                mock.patch.object(console_api, "_conn", fake_conn), \
                                mock.patch.object(console_api, "_shield_conn", fake_conn), \
                                mock.patch.object(
                                    handoff, store_fn,
                                    side_effect=AssertionError("store must not be entered for shield seat"),
                                ):
                            client = TestClient(app_mod.app)
                            resp = client.post(path, json=payload)
                    finally:
                        app_mod.app.dependency_overrides.pop(require_operator, None)
                    self.assertEqual(resp.status_code, 403, resp.text)
                    self.assertEqual(resp.json()["detail"]["code"], "shield_seat")


if __name__ == "__main__":
    unittest.main()
