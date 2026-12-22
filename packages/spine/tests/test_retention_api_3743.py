"""Issue #3743 (Founder Ruling B3) — Zero-DB tests for Retention Policies
(two-human dual control), Legal Holds, and Retention Clock Pauses HTTP + engine.

Covers:
  1. Expand-only migration `db/migrations/0170_retention_policy_proposals.sql`,
     its `.ledger.toml`, and `db/field_purposes.toml` structural/RLS/trigger/FK laws.
  2. Engine primitives in `packages/spine/retention.py`:
     - deterministic canonical SHA-256 `compute_policy_proposal_commitment`;
     - two-human `propose_retention_policy`, `co_sign_retention_policy`,
       `refuse_retention_policy_proposal`, `revoke_retention_policy_proposal`
       (distinct `operator_id` AND distinct NFKC+casefold handle, expiry
       boundary `now >= expires_at`, constant-time commitment mismatch,
       unauthorized role refusal, card-free proof-chain staging);
     - read helpers `list_retention_policies`, `list_retention_policy_proposals`,
       `list_legal_holds` (W6-3 filtering + C3-4 `person_ref` redaction for
       non-shield seats), `list_retention_clocks` (W6-3 filtering + open pauses
       with `is_worker_pause`).
  3. HTTP router `packages/spine/api/retention_api.py` mounted on `app`:
     - all 9 routes exist and carry `Depends(require_operator)`;
     - NO single-human policy establish endpoint exists;
     - `shield_officer` and `shield_backup` are NOT barred by Ruling 140
       `_forbid_shield_seat`; unauthorized seats get 403;
     - strict JSON (`require_strict_json`), `extra="forbid"`, strict types
       (reject booleans for `int` fields), single-line visible reason validation;
     - transaction-local W6-3 session GUCs set on DB transactions;
     - `GET /api/console/retention` calls `access.seal(...)` with zero PII;
     - clean status mapping: 403, flat 404, 409, 422.

Fictional data only (`example.edu`, `555-01xx`).
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import json
import os
import pathlib
import re
import sys
import unittest
from unittest import mock

from fastapi.testclient import TestClient

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from packages.spine import access, retention  # noqa: E402
from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.api import retention_api  # noqa: E402
from packages.spine.api import session as session_mod  # noqa: E402
from packages.spine.tests.sqltext import strip_comments  # noqa: E402

T1 = "00000000-0000-4000-8000-000000000001"
T2 = "00000000-0000-4000-8000-000000000002"
OP_DEAN = "00000000-0000-4000-8000-0000000000a1"
OP_SHIELD = "00000000-0000-4000-8000-0000000000a2"
OP_BACKUP = "00000000-0000-4000-8000-0000000000a3"
OP_ONCALL = "00000000-0000-4000-8000-0000000000a4"
PROPOSAL_1 = "00000000-0000-4000-8000-000000000101"
POLICY_1 = "00000000-0000-4000-8000-000000000201"
HOLD_1 = "00000000-0000-4000-8000-000000000301"
HOLD_2 = "00000000-0000-4000-8000-000000000302"
CLOCK_1 = "00000000-0000-4000-8000-000000000401"
PAUSE_1 = "00000000-0000-4000-8000-000000000501"
CARD_1 = "00000000-0000-4000-8000-000000000601"
CARD_HIDDEN = "00000000-0000-4000-8000-000000000602"
REPORT_1 = "00000000-0000-4000-8000-000000000701"
REPORT_HIDDEN = "00000000-0000-4000-8000-000000000702"

T0 = datetime(2026, 12, 20, 12, 0, 0, tzinfo=timezone.utc)
MIG_0170 = REPO / "db" / "migrations" / "0170_retention_policy_proposals.sql"
LEDGER_0170 = REPO / "db" / "migrations" / "0170_retention_policy_proposals.ledger.toml"


class _ScriptedCursor:
    def __init__(self, handlers):
        self._handlers = handlers
        self._rows = []
        self.executed: list[tuple[str, object]] = []

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def execute(self, sql, params=None):
        self.executed.append((sql, params))
        for pred, result in self._handlers:
            if pred(sql, params):
                if callable(result):
                    val = result(sql, params)
                else:
                    val = result
                self._rows = list(val) if val is not None else []
                return
        self._rows = []

    def fetchone(self):
        return self._rows.pop(0) if self._rows else None

    def fetchall(self):
        out = list(self._rows)
        self._rows = []
        return out


class _ScriptedConn:
    def __init__(self, handlers):
        self.handlers = handlers
        self.isolation_level = None
        self.cursors: list[_ScriptedCursor] = []
        self.tx_count = 0

    @contextmanager
    def transaction(self):
        self.tx_count += 1
        yield self

    def cursor(self):
        cur = _ScriptedCursor(self.handlers)
        self.cursors.append(cur)
        return cur

    @property
    def all_sql(self) -> list[tuple[str, object]]:
        return [item for c in self.cursors for item in c.executed]


def _make_operator(
    *,
    operator_id: str = OP_DEAN,
    handle: str = "dean-rivera",
    display_name: str = "Dean Rivera",
    tenant_id: str = T1,
    campus: str = "Meridian Ridge University (synthetic)",
) -> session_mod.WitnessedOperator:
    return session_mod.WitnessedOperator(
        operator_id=operator_id,
        handle=handle,
        display_name=display_name,
        tenant_id=tenant_id,
        campus=campus,
    )


class Migration0170StructureTest(unittest.TestCase):
    def test_0170_migration_and_ledger_exist_and_satisfy_rls_and_immutability_laws(self):
        self.assertTrue(MIG_0170.is_file(), f"Missing migration {MIG_0170}")
        self.assertTrue(LEDGER_0170.is_file(), f"Missing ledger {LEDGER_0170}")
        raw_sql = MIG_0170.read_text(encoding="utf-8")
        sql = strip_comments(raw_sql)

        self.assertIn("CREATE TABLE spine.retention_policy_proposals", sql)
        self.assertIn("ALTER TABLE spine.retention_policy_proposals ENABLE ROW LEVEL SECURITY", sql)
        self.assertIn("ALTER TABLE spine.retention_policy_proposals FORCE ROW LEVEL SECURITY", sql)
        self.assertIn("CREATE POLICY tenant_isolation ON spine.retention_policy_proposals", sql)
        self.assertIn("co_signed_operator_id IS NULL OR co_signed_operator_id <> proposed_operator_id", sql)
        self.assertIn("state IN ('pending', 'approved', 'refused', 'revoked')", sql)
        self.assertIn("data_class = 'report_content'", sql)
        self.assertIn("retention_seconds >= 60 AND retention_seconds <= 315360000", sql)
        self.assertNotIn("BETWEEN", sql.upper())

        # Expand-only columns on spine.retention_policies + immutability guard
        self.assertIn("ALTER TABLE spine.retention_policies ADD COLUMN co_signed_by text", sql)
        self.assertIn("ALTER TABLE spine.retention_policies ADD COLUMN proposal_id uuid", sql)
        self.assertIn("ENABLE ALWAYS TRIGGER", sql)
        self.assertGreaterEqual(len(re.findall(r"ENABLE\s+ALWAYS\s+TRIGGER", sql, re.I)), 3)
        self.assertIn("SET search_path = pg_catalog, pg_temp", sql)
        self.assertIn("INSERT INTO spine.schema_migrations", sql)
        self.assertIn("'0170'", sql)

        # Pure expand-only: zero weakening shapes (no GRANT, no DROP, no CREATE OR REPLACE)
        self.assertNotRegex(sql, r"\bCREATE\s+OR\s+REPLACE\b", "0170 must be pure expand-only")
        self.assertNotRegex(sql, r"\bDROP\s+(?:CONSTRAINT|TRIGGER|POLICY|TABLE|COLUMN)\b")
        self.assertNotRegex(sql, r"\bGRANT\s+", "0170 must ride 0116 default privileges without GRANT")


class RetentionDualControlEngineTest(unittest.TestCase):
    def test_commitment_is_deterministic_canonical_and_tamper_evident(self):
        c1 = retention.compute_policy_proposal_commitment(
            tenant_id=T1.upper(),
            data_class="report_content",
            policy_ref="meridian-30d-v1",
            retention_seconds=2_592_000,
        )
        c2 = retention.compute_policy_proposal_commitment(
            tenant_id=T1.lower(),
            data_class="report_content",
            policy_ref="meridian-30d-v1",
            retention_seconds=2_592_000,
        )
        self.assertEqual(len(c1), 32)
        self.assertEqual(c1, c2)

        # Changing any parameter changes the commitment
        c_diff_sec = retention.compute_policy_proposal_commitment(
            tenant_id=T1,
            data_class="report_content",
            policy_ref="meridian-30d-v1",
            retention_seconds=2_592_001,
        )
        c_diff_ref = retention.compute_policy_proposal_commitment(
            tenant_id=T1,
            data_class="report_content",
            policy_ref="meridian-30d-v2",
            retention_seconds=2_592_000,
        )
        c_diff_tenant = retention.compute_policy_proposal_commitment(
            tenant_id=T2,
            data_class="report_content",
            policy_ref="meridian-30d-v1",
            retention_seconds=2_592_000,
        )
        self.assertNotEqual(c1, c_diff_sec)
        self.assertNotEqual(c1, c_diff_ref)
        self.assertNotEqual(c1, c_diff_tenant)

        # Booleans rejected for retention_seconds
        with self.assertRaises(ValueError):
            retention.compute_policy_proposal_commitment(
                tenant_id=T1,
                data_class="report_content",
                policy_ref="meridian-30d-v1",
                retention_seconds=True,  # type: ignore[arg-type]
            )

    def test_propose_retention_policy_validates_role_and_stages_card_free_event(self):
        def _handlers(active=True, op_id=OP_DEAN, ref_exists=False):
            return [
                (lambda sql, _p: sql == "SHOW transaction_isolation", [("read committed",)]),
                (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
                (lambda sql, _p: "FROM spine.operators o" in sql, [(active, op_id)]),
                (lambda sql, _p: "FROM spine.retention_policies" in sql and "policy_ref" in sql, [(1,)] if ref_exists else []),
                (
                    lambda sql, _p: "INSERT INTO spine.retention_policy_proposals" in sql,
                    [(PROPOSAL_1, T0, T0 + timedelta(hours=1))],
                ),
            ]

        # Unauthorized role refused
        conn_denied = _ScriptedConn(_handlers())
        with mock.patch("packages.spine.retention.holds_role", return_value=False):
            with self.assertRaises(PermissionError):
                retention.propose_retention_policy(
                    conn_denied,
                    tenant_id=T1,
                    policy_ref="meridian-30d-v1",
                    retention_seconds=2_592_000,
                    proposed_by="r-okafor",
                    reason="Adopt 30-day schedule",
                    ttl_seconds=3600,
                    now=T0,
                )

        # Existing policy_ref conflict
        conn_dup = _ScriptedConn(_handlers(ref_exists=True))
        with mock.patch("packages.spine.retention.holds_role", return_value=True):
            with self.assertRaises(retention.RetentionConflictError):
                retention.propose_retention_policy(
                    conn_dup,
                    tenant_id=T1,
                    policy_ref="meridian-30d-v1",
                    retention_seconds=2_592_000,
                    proposed_by="dean-rivera",
                    reason="Adopt 30-day schedule",
                    ttl_seconds=3600,
                    now=T0,
                )

        # Authorized proposal succeeds and stages card-free proof-chain event
        conn_ok = _ScriptedConn(_handlers())
        with mock.patch("packages.spine.retention.holds_role", return_value=True):
            out = retention.propose_retention_policy(
                conn_ok,
                tenant_id=T1,
                policy_ref="meridian-30d-v1",
                retention_seconds=2_592_000,
                proposed_by="dean-rivera",
                reason="Adopt 30-day schedule",
                ttl_seconds=3600,
                now=T0,
            )
        expected_hex = retention.compute_policy_proposal_commitment(
            tenant_id=T1,
            data_class="report_content",
            policy_ref="meridian-30d-v1",
            retention_seconds=2_592_000,
        ).hex()
        self.assertEqual(out["proposal_id"], PROPOSAL_1)
        self.assertEqual(out["state"], "pending")
        self.assertEqual(out["action_commitment"], expected_hex)
        staged = [p for sql, p in conn_ok.all_sql if "INSERT INTO spine.event_staging" in sql]
        self.assertEqual(len(staged), 1)
        payload = json.loads(staged[0][2])
        self.assertEqual(payload["scope"], "retention_policy_dual_control")
        self.assertEqual(payload["act"], "proposed")

    def test_co_sign_enforces_distinct_human_expiry_and_commitment_then_establishes(self):
        comm = retention.compute_policy_proposal_commitment(
            tenant_id=T1,
            data_class="report_content",
            policy_ref="meridian-90d-v2",
            retention_seconds=7_776_000,
        )

        def _proposal_row(*, state="pending", expires_at=None, proposed_by="dean-rivera", proposed_op=OP_DEAN):
            return (
                PROPOSAL_1,
                T1,
                "report_content",
                "meridian-90d-v2",
                7_776_000,
                comm,
                state,
                proposed_by,
                proposed_op,
                "Adopt 90-day schedule",
                T0,
                3600,
                expires_at or (T0 + timedelta(hours=1)),
                None,
                None,
                None,
                None,
                None,
                None,
                None,
                None,
                None,
            )

        def _make_conn(signer_op, prop_row, prior_policy=None, signer_handle="shield-officer"):
            return _ScriptedConn([
                (lambda sql, _p: sql == "SHOW transaction_isolation", [("read committed",)]),
                (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
                (
                    lambda sql, _p: "FROM spine.operators o" in sql and "ORDER BY o.operator_id ASC" in sql,
                    [(OP_DEAN, "dean-rivera", True), (signer_op, signer_handle, True)],
                ),
                (
                    lambda sql, _p: "FROM spine.retention_policy_proposals" in sql and "FOR UPDATE" in sql,
                    [prop_row] if prop_row is not None else [],
                ),
                (
                    lambda sql, _p: "FROM spine.retention_policies" in sql and "FOR UPDATE" in sql,
                    [prior_policy] if prior_policy is not None else [],
                ),
                (
                    lambda sql, _p: "INSERT INTO spine.retention_policies" in sql,
                    [(POLICY_1, T0 + timedelta(minutes=5))],
                ),
            ])

        # 1. Same operator_id refused (PermissionError)
        conn_self = _make_conn(OP_DEAN, _proposal_row(), signer_handle="dean-rivera")
        with mock.patch("packages.spine.retention.holds_role", return_value=True):
            with self.assertRaises(PermissionError):
                retention.co_sign_retention_policy(
                    conn_self,
                    tenant_id=T1,
                    proposal_id=PROPOSAL_1,
                    expected_commitment=comm.hex(),
                    co_signed_by="dean-rivera",
                    reason="Self-approving attempt",
                    now=T0 + timedelta(minutes=5),
                )

        # 2. Same NFKC+casefold handle (different operator_id) STILL refused (PermissionError)
        conn_case = _make_conn(
            OP_SHIELD,
            _proposal_row(proposed_by="dean-rivera", proposed_op=OP_DEAN),
            signer_handle="DEAN-RIVERA",
        )
        with mock.patch("packages.spine.retention.holds_role", return_value=True):
            with self.assertRaises(PermissionError):
                retention.co_sign_retention_policy(
                    conn_case,
                    tenant_id=T1,
                    proposal_id=PROPOSAL_1,
                    expected_commitment=comm.hex(),
                    co_signed_by="DEAN-RIVERA",
                    reason="Case-variant self-sign",
                    now=T0 + timedelta(minutes=5),
                )

        # 3. Exact expiry boundary now == expires_at refused (RetentionConflictError)
        conn_exp = _make_conn(OP_SHIELD, _proposal_row(expires_at=T0 + timedelta(hours=1)))
        with mock.patch("packages.spine.retention.holds_role", return_value=True):
            with self.assertRaises(retention.RetentionConflictError):
                retention.co_sign_retention_policy(
                    conn_exp,
                    tenant_id=T1,
                    proposal_id=PROPOSAL_1,
                    expected_commitment=comm.hex(),
                    co_signed_by="shield-officer",
                    reason="Too late",
                    now=T0 + timedelta(hours=1),
                )

        # 4. Wrong commitment refused (RetentionConflictError)
        conn_bad_comm = _make_conn(OP_SHIELD, _proposal_row())
        with mock.patch("packages.spine.retention.holds_role", return_value=True):
            with self.assertRaises(retention.RetentionConflictError):
                retention.co_sign_retention_policy(
                    conn_bad_comm,
                    tenant_id=T1,
                    proposal_id=PROPOSAL_1,
                    expected_commitment="0" * 64,
                    co_signed_by="shield-officer",
                    reason="Mismatched digest",
                    now=T0 + timedelta(minutes=5),
                )

        # 5. Distinct authorized second human co-signs and atomically establishes policy
        conn_ok = _make_conn(OP_SHIELD, _proposal_row())
        with mock.patch("packages.spine.retention.holds_role", return_value=True):
            res = retention.co_sign_retention_policy(
                conn_ok,
                tenant_id=T1,
                proposal_id=PROPOSAL_1,
                expected_commitment=comm.hex(),
                co_signed_by="shield-officer",
                reason="Independent review confirms 90d institutional policy",
                now=T0 + timedelta(minutes=5),
            )
        self.assertEqual(res["proposal"]["state"], "approved")
        self.assertEqual(res["proposal"]["co_signed_by"], "shield-officer")
        self.assertEqual(res["proposal"]["resulting_policy_id"], POLICY_1)
        self.assertEqual(res["policy"]["policy_id"], POLICY_1)
        self.assertEqual(res["policy"]["co_signed_by"], "shield-officer")
        self.assertEqual(res["policy"]["proposal_id"], PROPOSAL_1)

    def test_list_legal_holds_filters_w6_3_and_redacts_person_ref_for_non_shield(self):
        holds_rows = [
            (HOLD_1, {"kind": "person", "person_ref": "student-a@example.edu"}, "dean-rivera", T0, None),
            (HOLD_2, {"kind": "card", "card_id": CARD_HIDDEN}, "shield-officer", T0, None),
        ]

        def _make_list_conn(*, is_shield: bool):
            return _ScriptedConn([
                (lambda sql, _p: sql == "SHOW transaction_isolation", [("read committed",)]),
                (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
                (lambda sql, _p: "FROM spine.operators o" in sql, [(True, OP_SHIELD if is_shield else OP_DEAN)]),
                (lambda sql, _p: "current_setting('app.reader_seat'" in sql, [("", "", "", "")]),
                (
                    lambda sql, _p: "FROM spine.operator_roles r" in sql and "shield_officer" in sql,
                    [(OP_SHIELD, "shield-officer")],
                ),
                (lambda sql, _p: "FROM spine.legal_holds" in sql, holds_rows),
                (lambda sql, _p: "FROM spine.reports" in sql and "reporter_ref" in sql, [(CARD_1,)]),
                (
                    lambda sql, _p: "FROM spine.cards c" in sql and "implicated_refs" in sql,
                    [(CARD_HIDDEN, ["dean-rivera"])],
                ),
                (
                    lambda sql, _p: "SELECT operator_id, handle FROM spine.operators" in sql,
                    [(OP_DEAN, "dean-rivera"), (OP_SHIELD, "shield-officer")],
                ),
            ])

        # Non-shield approver: hidden card hold omitted AND person_ref redacted!
        conn_dean = _make_list_conn(is_shield=False)
        with mock.patch("packages.spine.retention.holds_role", return_value=True):
            out_dean = retention.list_legal_holds(
                conn_dean,
                tenant_id=T1,
                viewer_ref="dean-rivera",
                viewer_operator_id=OP_DEAN,
            )
        self.assertEqual([h["hold_id"] for h in out_dean], [HOLD_1])
        self.assertEqual(out_dean[0]["scope"], {"kind": "person", "person_ref_redacted": True})
        self.assertNotIn("student-a@example.edu", json.dumps(out_dean, default=str))

        # Designated shield seat: sees person_ref and is not implicated on CARD_HIDDEN
        conn_shield = _make_list_conn(is_shield=True)
        with mock.patch("packages.spine.retention.holds_role", return_value=True):
            out_shield = retention.list_legal_holds(
                conn_shield,
                tenant_id=T1,
                viewer_ref="shield-officer",
                viewer_operator_id=OP_SHIELD,
            )
        self.assertEqual([h["hold_id"] for h in out_shield], [HOLD_1, HOLD_2])
        self.assertEqual(
            out_shield[0]["scope"],
            {"kind": "person", "person_ref": "student-a@example.edu", "person_ref_redacted": False},
        )


class RetentionHttpApiTest(unittest.TestCase):
    def setUp(self):
        self.env = mock.patch.dict(
            os.environ,
            {
                "SPINE_TENANT_ID": T1,
                "SPINE_DATABASE_URL": "postgresql://fictional/db",
                "SPINE_SESSION_SECRET": "fictional-test-secret",
            },
        )
        self.env.start()
        self.addCleanup(self.env.stop)

    def _client_with_operator(self, operator: session_mod.WitnessedOperator | None):
        client = TestClient(app_mod.app, raise_server_exceptions=False)
        if operator is not None:
            app_mod.app.dependency_overrides[session_mod.require_operator] = lambda: operator
            self.addCleanup(app_mod.app.dependency_overrides.clear)
        return client

    def test_exact_nine_routes_mounted_and_no_single_human_policy_establish_route(self):
        def _walk_routes(seq):
            for r in seq:
                eff = getattr(r, "effective_candidates", None)
                if callable(eff):
                    yield from _walk_routes(eff())
                else:
                    sub = getattr(r, "routes", None)
                    if sub is not None and not hasattr(r, "endpoint"):
                        yield from _walk_routes(sub)
                    else:
                        yield r

        routes = set()
        for r in _walk_routes(app_mod.app.routes):
            path = getattr(r, "path", "")
            methods = getattr(r, "methods", set()) or set()
            if path.startswith("/api/console/retention"):
                for m in methods - {"HEAD", "OPTIONS"}:
                    routes.add(f"{m} {path}")
        expected = {
            "GET /api/console/retention",
            "POST /api/console/retention/policies/proposals",
            "POST /api/console/retention/policies/proposals/{proposal_id}/co-sign",
            "POST /api/console/retention/policies/proposals/{proposal_id}/refuse",
            "POST /api/console/retention/policies/proposals/{proposal_id}/revoke",
            "POST /api/console/retention/legal-holds",
            "POST /api/console/retention/legal-holds/{hold_id}/lift",
            "POST /api/console/retention/clocks/{clock_id}/pause",
            "POST /api/console/retention/clocks/{clock_id}/resume",
        }
        self.assertEqual(routes, expected)
        self.assertNotIn("POST /api/console/retention/policies", routes)
        self.assertNotIn("POST /api/console/retention/policies/establish", routes)

        # Verify access.py classifies all 9 routes
        self.assertIn("GET /api/console/retention", access._SEAL)
        for route in expected - {"GET /api/console/retention"}:
            self.assertIn(route, access._NONE)

    def test_get_retention_sets_w6_3_gucs_and_seals_access_for_shield_and_approver(self):
        from packages.spine.api import retention_api

        for op in (
            _make_operator(operator_id=OP_SHIELD, handle="shield-officer", display_name="Shield Officer"),
            _make_operator(operator_id=OP_DEAN, handle="dean-rivera", display_name="Dean Rivera"),
        ):
            with self.subTest(handle=op.handle):
                conn = _ScriptedConn([
                    (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
                ])
                client = self._client_with_operator(op)
                with (
                    mock.patch.object(retention_api, "_conn", side_effect=lambda: _cm(conn)),
                    mock.patch.object(
                        retention,
                        "retention_seat_capabilities",
                        return_value={
                            "can_manage_policy": True,
                            "can_manage_holds": True,
                            "can_manage_person_holds": op.handle == "shield-officer",
                        },
                    ),
                    mock.patch.object(retention, "list_retention_policies", return_value=[]),
                    mock.patch.object(retention, "list_retention_policy_proposals", return_value=[]),
                    mock.patch.object(retention, "list_legal_holds", return_value=[]),
                    mock.patch.object(retention, "list_retention_clocks", return_value=[]),
                    mock.patch.object(access, "seal") as seal_mock,
                ):
                    r = client.get("/api/console/retention")
                self.assertEqual(r.status_code, 200, r.text)
                body = r.json()
                self.assertEqual(
                    set(body),
                    {
                        "active_policy",
                        "policy_history",
                        "pending_proposals",
                        "legal_holds",
                        "clocks",
                        "can_manage_policy",
                        "can_manage_holds",
                        "can_manage_person_holds",
                    },
                )
                self.assertEqual(body["can_manage_person_holds"], op.handle == "shield-officer")
                seal_mock.assert_called_once()
                # Verify all 4 W6-3 session GUCs were set transaction-locally
                guc_calls = [sql for sql, _ in conn.all_sql if "set_config('app.tenant_id'" in sql]
                self.assertTrue(guc_calls, "Expected transaction-local W6-3 session GUCs")
                self.assertIn("app.operator_id", guc_calls[0])
                self.assertIn("app.operator_ref", guc_calls[0])
                self.assertIn("app.reader_seat", guc_calls[0])

    def test_get_retention_403_for_unauthorized_seat_without_sealing(self):
        from packages.spine.api import retention_api

        conn = _ScriptedConn([
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
        ])
        client = self._client_with_operator(
            _make_operator(operator_id=OP_ONCALL, handle="r-okafor", display_name="R. Okafor")
        )
        with (
            mock.patch.object(retention_api, "_conn", return_value=_cm(conn)),
            mock.patch.object(
                retention,
                "retention_seat_capabilities",
                side_effect=PermissionError("not authorized"),
            ),
            mock.patch.object(access, "seal") as seal_mock,
        ):
            r = client.get("/api/console/retention")
        self.assertEqual(r.status_code, 403)
        seal_mock.assert_not_called()

    def test_strict_json_extra_forbid_boolean_int_and_invisible_reason_rejected_422(self):
        client = self._client_with_operator(_make_operator())
        conn = _ScriptedConn([
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
        ])
        with (
            mock.patch.object(retention_api, "_conn", side_effect=lambda: _cm(conn)),
            mock.patch.object(
                retention,
                "retention_seat_capabilities",
                return_value={
                    "can_manage_policy": True,
                    "can_manage_holds": True,
                    "can_manage_person_holds": False,
                },
            ),
        ):
            # Duplicate JSON key rejected by require_strict_json
            r_dup = client.post(
                "/api/console/retention/policies/proposals",
                content=b'{"policy_ref":"p1","policy_ref":"p2","retention_seconds":3600,"reason":"valid"}',
                headers={"Content-Type": "application/json"},
            )
            self.assertEqual(r_dup.status_code, 422)

            # Extra field rejected (extra="forbid")
            r_extra = client.post(
                "/api/console/retention/policies/proposals",
                json={
                    "policy_ref": "p1",
                    "retention_seconds": 3600,
                    "reason": "valid reason",
                    "proposed_by": "spoofed-seat",
                },
            )
            self.assertEqual(r_extra.status_code, 422)

            # Boolean for retention_seconds rejected (strict int!)
            r_bool = client.post(
                "/api/console/retention/policies/proposals",
                json={
                    "policy_ref": "p1",
                    "retention_seconds": True,
                    "reason": "valid reason",
                },
            )
            self.assertEqual(r_bool.status_code, 422)

            # Invisible-only reason (ZWSP U+200B) rejected
            r_zwsp = client.post(
                "/api/console/retention/legal-holds",
                json={"scope": {"kind": "tenant"}, "reason": "\u200b"},
            )
            self.assertEqual(r_zwsp.status_code, 422)

            # Control char / newline in reason rejected
            r_nl = client.post(
                "/api/console/retention/legal-holds",
                json={"scope": {"kind": "tenant"}, "reason": "line one\nline two"},
            )
            self.assertEqual(r_nl.status_code, 422)

    def test_error_mapping_403_flat_404_and_409_across_mutation_endpoints(self):
        from packages.spine.api import retention_api

        conn = _ScriptedConn([
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
        ])
        client = self._client_with_operator(_make_operator())
        caps_ok = {
            "can_manage_policy": True,
            "can_manage_holds": True,
            "can_manage_person_holds": False,
        }

        # LookupError -> flat 404
        with (
            mock.patch.object(retention_api, "_conn", side_effect=lambda: _cm(conn)),
            mock.patch.object(retention, "retention_seat_capabilities", return_value=caps_ok),
            mock.patch.object(retention, "lift_legal_hold", side_effect=LookupError("missing")),
        ):
            r404 = client.post(
                f"/api/console/retention/legal-holds/{HOLD_1}/lift",
                json={"reason": "Matter closed"},
            )
        self.assertEqual(r404.status_code, 404)
        self.assertEqual(r404.json()["detail"], retention_api._FLAT_MISS_RETENTION)

        # PermissionError -> 403 (e.g. self co-sign)
        with (
            mock.patch.object(retention_api, "_conn", side_effect=lambda: _cm(conn)),
            mock.patch.object(retention, "retention_seat_capabilities", return_value=caps_ok),
            mock.patch.object(
                retention,
                "co_sign_retention_policy",
                side_effect=PermissionError("second distinct operator required"),
            ),
        ):
            r403 = client.post(
                f"/api/console/retention/policies/proposals/{PROPOSAL_1}/co-sign",
                json={"expected_commitment": "a" * 64, "reason": "Trying self co-sign"},
            )
        self.assertEqual(r403.status_code, 403)

        # State conflict -> 409 (e.g. worker pause cannot be resumed manually)
        with (
            mock.patch.object(retention_api, "_conn", side_effect=lambda: _cm(conn)),
            mock.patch.object(retention, "retention_seat_capabilities", return_value=caps_ok),
            mock.patch.object(
                retention,
                "resume_retention_clock",
                side_effect=ValueError("worker-managed and cannot be resumed manually"),
            ),
        ):
            r409 = client.post(
                f"/api/console/retention/clocks/{CLOCK_1}/resume",
                json={"reason": "Attempt manual resume of worker pause"},
            )
        self.assertEqual(r409.status_code, 409)

    def test_refuse_revoke_and_list_clocks_w6_3_and_worker_pause(self):
        comm = retention.compute_policy_proposal_commitment(
            tenant_id=T1,
            data_class="report_content",
            policy_ref="meridian-60d-v3",
            retention_seconds=5_184_000,
        )
        prop_row = (
            PROPOSAL_1, T1, "report_content", "meridian-60d-v3", 5_184_000,
            comm, "pending", "dean-rivera", OP_DEAN, "Adopt 60-day schedule",
            T0, 3600, T0 + timedelta(hours=1),
            None, None, None, None, None, None, None, None, None,
        )
        # Refuse by proposer himself -> PermissionError
        conn_self_refuse = _ScriptedConn([
            (lambda sql, _p: sql == "SHOW transaction_isolation", [("read committed",)]),
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
            (
                lambda sql, _p: "FROM spine.operators o" in sql and "ORDER BY o.operator_id ASC" in sql,
                [(OP_DEAN, "dean-rivera", True), (OP_SHIELD, "shield-officer", True)],
            ),
            (lambda sql, _p: "FROM spine.retention_policy_proposals" in sql, [prop_row]),
        ])
        with mock.patch("packages.spine.retention.holds_role", return_value=True):
            with self.assertRaises(PermissionError):
                retention.refuse_retention_policy_proposal(
                    conn_self_refuse,
                    tenant_id=T1,
                    proposal_id=PROPOSAL_1,
                    refused_by="dean-rivera",
                    reason="Trying to refuse own proposal",
                    now=T0 + timedelta(minutes=2),
                )

        # Refuse by distinct peer -> refused
        conn_peer_refuse = _ScriptedConn([
            (lambda sql, _p: sql == "SHOW transaction_isolation", [("read committed",)]),
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
            (
                lambda sql, _p: "FROM spine.operators o" in sql and "ORDER BY o.operator_id ASC" in sql,
                [(OP_DEAN, "dean-rivera", True), (OP_SHIELD, "shield-officer", True)],
            ),
            (lambda sql, _p: "FROM spine.retention_policy_proposals" in sql, [prop_row]),
        ])
        with mock.patch("packages.spine.retention.holds_role", return_value=True):
            refused = retention.refuse_retention_policy_proposal(
                conn_peer_refuse,
                tenant_id=T1,
                proposal_id=PROPOSAL_1,
                refused_by="shield-officer",
                reason="Too short for active accreditation cycle",
                now=T0 + timedelta(minutes=2),
            )
        self.assertEqual(refused["state"], "refused")
        self.assertEqual(refused["decided_by"], "shield-officer")

        # Revoke by proposer himself -> revoked
        conn_self_revoke = _ScriptedConn([
            (lambda sql, _p: sql == "SHOW transaction_isolation", [("read committed",)]),
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
            (
                lambda sql, _p: "FROM spine.operators o" in sql and "ORDER BY o.operator_id ASC" in sql,
                [(OP_DEAN, "dean-rivera", True), (OP_SHIELD, "shield-officer", True)],
            ),
            (lambda sql, _p: "FROM spine.retention_policy_proposals" in sql, [prop_row]),
        ])
        with mock.patch("packages.spine.retention.holds_role", return_value=True):
            revoked = retention.revoke_retention_policy_proposal(
                conn_self_revoke,
                tenant_id=T1,
                proposal_id=PROPOSAL_1,
                revoked_by="dean-rivera",
                reason="Superseded by updated committee draft",
                now=T0 + timedelta(minutes=2),
            )
        self.assertEqual(revoked["state"], "revoked")
        self.assertEqual(revoked["decided_by"], "dean-rivera")

        # list_retention_clocks filters W6-3 hidden card AND labels worker pause
        conn_clocks = _ScriptedConn([
            (lambda sql, _p: sql == "SHOW transaction_isolation", [("read committed",)]),
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
            (lambda sql, _p: "FROM spine.operators o" in sql, [(True, OP_DEAN)]),
            (lambda sql, _p: "current_setting('app.reader_seat'" in sql, [("", "", "", "")]),
            (lambda sql, _p: "FROM spine.operator_roles r" in sql, [(OP_SHIELD, "shield-officer")]),
            (
                lambda sql, _p: "FROM spine.retention_clocks" in sql,
                [
                    (CLOCK_1, f"report:{REPORT_1}", "report_content", "meridian-30d-v1", T0 + timedelta(days=10), "paused"),
                    ("00000000-0000-4000-8000-000000000402", f"report:{REPORT_HIDDEN}", "report_content", "meridian-30d-v1", T0 + timedelta(days=11), "running"),
                ],
            ),
            (
                lambda sql, _p: "SELECT report_id, card_id FROM spine.reports" in sql,
                [(REPORT_1, CARD_1), (REPORT_HIDDEN, CARD_HIDDEN)],
            ),
            (
                lambda sql, _p: "FROM spine.cards c" in sql and "implicated_refs" in sql,
                [(CARD_HIDDEN, ["dean-rivera"])],
            ),
            (
                lambda sql, _p: "SELECT operator_id, handle FROM spine.operators" in sql,
                [(OP_DEAN, "dean-rivera"), (OP_SHIELD, "shield-officer")],
            ),
            (
                lambda sql, _p: "FROM spine.retention_pauses" in sql,
                [(PAUSE_1, CLOCK_1, "hold", T0)],
            ),
            (
                lambda sql, _p: "FROM spine.events" in sql and "retention.clock_paused" in sql,
                [("system_job", "worker.retention", "worker.retention")],
            ),
        ])
        with mock.patch("packages.spine.retention.holds_role", return_value=True):
            clocks = retention.list_retention_clocks(
                conn_clocks,
                tenant_id=T1,
                viewer_ref="dean-rivera",
                viewer_operator_id=OP_DEAN,
            )
        self.assertEqual([c["clock_id"] for c in clocks], [CLOCK_1])
        self.assertEqual(len(clocks[0]["open_pauses"]), 1)
        self.assertTrue(clocks[0]["open_pauses"][0]["is_worker_pause"])
        self.assertEqual(clocks[0]["open_pauses"][0]["paused_by"], "worker.retention")

    def test_all_eight_post_endpoints_happy_paths(self):
        from packages.spine.api import retention_api

        conn = _ScriptedConn([
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
        ])
        client = self._client_with_operator(_make_operator(operator_id=OP_SHIELD, handle="shield-officer", display_name="Shield Officer"))
        sample_prop = {
            "proposal_id": PROPOSAL_1,
            "tenant_id": T1,
            "data_class": "report_content",
            "policy_ref": "meridian-90d-v2",
            "retention_seconds": 7_776_000,
            "action_commitment": "a" * 64,
            "state": "pending",
            "proposed_by": "shield-officer",
            "proposal_reason": "Adopt 90-day schedule",
            "proposed_at": T0,
            "ttl_seconds": 3600,
            "expires_at": T0 + timedelta(hours=1),
            "co_signed_by": None,
            "co_sign_reason": None,
            "co_signed_at": None,
            "decided_by": None,
            "decision_reason": None,
            "decided_at": None,
            "resulting_policy_id": None,
        }
        sample_pol = {
            "policy_id": POLICY_1,
            "tenant_id": T1,
            "data_class": "report_content",
            "policy_ref": "meridian-90d-v2",
            "retention_seconds": 7_776_000,
            "established_by": "dean-rivera",
            "established_at": T0,
            "superseded_at": None,
            "superseded_by": None,
            "co_signed_by": "shield-officer",
            "proposal_id": PROPOSAL_1,
        }
        with (
            mock.patch.object(retention_api, "_conn", side_effect=lambda: _cm(conn)),
            mock.patch.object(
                retention,
                "retention_seat_capabilities",
                return_value={
                    "can_manage_policy": True,
                    "can_manage_holds": True,
                    "can_manage_person_holds": True,
                },
            ),
            mock.patch.object(retention, "propose_retention_policy", return_value=sample_prop),
            mock.patch.object(
                retention,
                "co_sign_retention_policy",
                return_value={"proposal": {**sample_prop, "state": "approved", "co_signed_by": "shield-officer", "resulting_policy_id": POLICY_1}, "policy": sample_pol},
            ),
            mock.patch.object(
                retention,
                "refuse_retention_policy_proposal",
                return_value={**sample_prop, "state": "refused", "decided_by": "shield-officer"},
            ),
            mock.patch.object(
                retention,
                "revoke_retention_policy_proposal",
                return_value={**sample_prop, "state": "revoked", "decided_by": "shield-officer"},
            ),
            mock.patch.object(
                retention,
                "place_legal_hold",
                return_value={"hold_id": HOLD_1, "tenant_id": T1, "scope": {"kind": "person", "person_ref": "student-a@example.edu"}, "placed_by": "shield-officer", "placed_at": T0, "affected_cards": [CARD_1]},
            ),
            mock.patch.object(
                retention,
                "lift_legal_hold",
                return_value={"hold_id": HOLD_1, "tenant_id": T1, "lifted_by": "shield-officer", "lifted_at": T0, "affected_cards": [CARD_1]},
            ),
            mock.patch.object(
                retention,
                "pause_retention_clock",
                return_value={"pause_id": PAUSE_1, "clock_id": CLOCK_1, "tenant_id": T1, "cause": "discovery", "paused_at": T0, "state": "paused"},
            ),
            mock.patch.object(
                retention,
                "resume_retention_clock",
                return_value={"clock_id": CLOCK_1, "resumed_pause_ids": [PAUSE_1], "state": "running", "effective_expires_at": T0 + timedelta(days=5)},
            ),
        ):
            r1 = client.post("/api/console/retention/policies/proposals", json={"policy_ref": "meridian-90d-v2", "retention_seconds": 7_776_000, "reason": "Adopt 90-day schedule", "ttl_seconds": 3600})
            self.assertEqual(r1.status_code, 200, r1.text)
            r2 = client.post(f"/api/console/retention/policies/proposals/{PROPOSAL_1}/co-sign", json={"expected_commitment": "a" * 64, "reason": "Confirmed"})
            self.assertEqual(r2.status_code, 200, r2.text)
            self.assertEqual(r2.json()["policy"]["policy_id"], POLICY_1)
            r3 = client.post(f"/api/console/retention/policies/proposals/{PROPOSAL_1}/refuse", json={"reason": "Declined"})
            self.assertEqual(r3.status_code, 200, r3.text)
            r4 = client.post(f"/api/console/retention/policies/proposals/{PROPOSAL_1}/revoke", json={"reason": "Withdrawn"})
            self.assertEqual(r4.status_code, 200, r4.text)
            r5 = client.post("/api/console/retention/legal-holds", json={"scope": {"kind": "person", "person_ref": "student-a@example.edu"}, "reason": "Preservation notice"})
            self.assertEqual(r5.status_code, 200, r5.text)
            self.assertEqual(r5.json()["scope"], {"kind": "person", "person_ref_redacted": True})
            self.assertNotIn("affected_cards", r5.json())
            r6 = client.post(f"/api/console/retention/legal-holds/{HOLD_1}/lift", json={"reason": "Closed"})
            self.assertEqual(r6.status_code, 200, r6.text)
            self.assertNotIn("affected_cards", r6.json())
            r7 = client.post(f"/api/console/retention/clocks/{CLOCK_1}/pause", json={"cause": "discovery", "reason": "Audit review"})
            self.assertEqual(r7.status_code, 200, r7.text)
            r8 = client.post(f"/api/console/retention/clocks/{CLOCK_1}/resume", json={"reason": "Audit complete", "pause_id": PAUSE_1})
            self.assertEqual(r8.status_code, 200, r8.text)


class RetentionR2HardeningTest(unittest.TestCase):
    """Fail-first witnesses for R2 brutal-attacker findings P0-2..3, P1-1..2, P2-1..2."""

    def setUp(self):
        self.env = mock.patch.dict(
            os.environ,
            {
                "SPINE_TENANT_ID": T1,
                "SPINE_DATABASE_URL": "postgresql://fictional/db",
                "SPINE_SESSION_SECRET": "fictional-test-secret",
            },
        )
        self.env.start()
        self.addCleanup(self.env.stop)

    def test_r2_p0_2_and_p0_3_list_legal_holds_implicated_shield_world0_oracle_and_redaction(self):
        # Case A (P0-2): Implicated designated shield seat on a person hold whose ONLY
        # covered card is CARD_HIDDEN (not placed by shield seat) -> MUST be omitted!
        holds_hidden_only = [
            (HOLD_1, {"kind": "person", "person_ref": "target-a@example.edu"}, "dean-rivera", T0, None),
        ]
        conn_shield_impl = _ScriptedConn([
            (lambda sql, _p: sql == "SHOW transaction_isolation", [("read committed",)]),
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
            (lambda sql, _p: "FROM spine.operators o" in sql, [(True, OP_SHIELD)]),
            (lambda sql, _p: "current_setting('app.reader_seat'" in sql, [("", "", "", "")]),
            (
                lambda sql, _p: "FROM spine.operator_roles r" in sql and "shield_officer" in sql,
                [(OP_SHIELD, "shield-officer")],
            ),
            (lambda sql, _p: "FROM spine.legal_holds" in sql, holds_hidden_only),
            (lambda sql, _p: "FROM spine.reports" in sql and "reporter_ref" in sql, [(CARD_HIDDEN,)]),
            (
                lambda sql, _p: "FROM spine.cards c" in sql and "implicated_refs" in sql,
                [(CARD_HIDDEN, ["shield-officer"])],
            ),
            (
                lambda sql, _p: "SELECT operator_id, handle FROM spine.operators" in sql,
                [(OP_DEAN, "dean-rivera"), (OP_SHIELD, "shield-officer")],
            ),
        ])
        with mock.patch("packages.spine.retention.holds_role", return_value=True):
            out_impl = retention.list_legal_holds(
                conn_shield_impl,
                tenant_id=T1,
                viewer_ref="shield-officer",
                viewer_operator_id=OP_SHIELD,
            )
        self.assertEqual(out_impl, [], "P0-2: implicated shield seat must not see all-hidden person hold")

        # Case B (P0-3 World-0 vs World-1 oracle): A person hold with ZERO cards (World 0)
        # placed by another seat must ALSO be omitted, indistinguishable from World 1!
        conn_world0 = _ScriptedConn([
            (lambda sql, _p: sql == "SHOW transaction_isolation", [("read committed",)]),
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
            (lambda sql, _p: "FROM spine.operators o" in sql, [(True, OP_DEAN)]),
            (lambda sql, _p: "current_setting('app.reader_seat'" in sql, [("", "", "", "")]),
            (
                lambda sql, _p: "FROM spine.operator_roles r" in sql and "shield_officer" in sql,
                [(OP_SHIELD, "shield-officer")],
            ),
            (
                lambda sql, _p: "FROM spine.legal_holds" in sql,
                [(HOLD_1, {"kind": "person", "person_ref": "target-0@example.edu"}, "shield-officer", T0, None)],
            ),
            (lambda sql, _p: "FROM spine.reports" in sql and "reporter_ref" in sql, []),
            (
                lambda sql, _p: "SELECT operator_id, handle FROM spine.operators" in sql,
                [(OP_DEAN, "dean-rivera"), (OP_SHIELD, "shield-officer")],
            ),
        ])
        with mock.patch("packages.spine.retention.holds_role", return_value=True):
            out_w0 = retention.list_legal_holds(
                conn_world0,
                tenant_id=T1,
                viewer_ref="dean-rivera",
                viewer_operator_id=OP_DEAN,
            )
        self.assertEqual(out_w0, [], "P0-3: World-0 zero-card non-self person hold must match World-1 omission")

        # Case C (R3 P0-R2-1 non-interference): Shield seat sees CARD_1 and is
        # implicated on CARD_HIDDEN covered by the SAME person hold -> hold is
        # listed identically to World 0 ([CARD_1]) without flipping person_ref_redacted
        # (which would broadcast the existence of CARD_HIDDEN).
        conn_partial = _ScriptedConn([
            (lambda sql, _p: sql == "SHOW transaction_isolation", [("read committed",)]),
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
            (lambda sql, _p: "FROM spine.operators o" in sql, [(True, OP_SHIELD)]),
            (lambda sql, _p: "current_setting('app.reader_seat'" in sql, [("", "", "", "")]),
            (
                lambda sql, _p: "FROM spine.operator_roles r" in sql and "shield_officer" in sql,
                [(OP_SHIELD, "shield-officer")],
            ),
            (lambda sql, _p: "FROM spine.legal_holds" in sql, holds_hidden_only),
            (
                lambda sql, _p: "FROM spine.reports" in sql and "reporter_ref" in sql,
                [(CARD_1,), (CARD_HIDDEN,)],
            ),
            (
                lambda sql, _p: "FROM spine.cards c" in sql and "implicated_refs" in sql,
                [(CARD_HIDDEN, ["shield-officer"])],
            ),
            (
                lambda sql, _p: "SELECT operator_id, handle FROM spine.operators" in sql,
                [(OP_DEAN, "dean-rivera"), (OP_SHIELD, "shield-officer")],
            ),
        ])
        with mock.patch("packages.spine.retention.holds_role", return_value=True):
            out_partial = retention.list_legal_holds(
                conn_partial,
                tenant_id=T1,
                viewer_ref="shield-officer",
                viewer_operator_id=OP_SHIELD,
            )
        self.assertEqual(len(out_partial), 1)
        self.assertEqual(
            out_partial[0]["scope"],
            {"kind": "person", "person_ref": "target-a@example.edu", "person_ref_redacted": False},
        )

    def test_r2_p1_1_0170_cross_table_proposal_policy_trigger_guards(self):
        sql = strip_comments(MIG_0170.read_text(encoding="utf-8"))
        # Proposal approval must verify resulting_policy_id matches proposal parameters + co_signed_by
        self.assertIn("FROM spine.retention_policies rp", sql)
        self.assertIn("rp.proposal_id = OLD.proposal_id", sql)
        self.assertIn("rp.co_signed_by = NEW.co_signed_by", sql)
        # Policy INSERT with proposal_id must verify referenced proposal exists, state = 'pending',
        # unexpired, and matches (data_class, policy_ref, retention_seconds, established_by = proposed_by)
        self.assertIn("BEFORE INSERT OR UPDATE ON spine.retention_policies", sql)
        self.assertIn("FROM spine.retention_policy_proposals p", sql)
        self.assertIn("p.state = 'pending'", sql)
        self.assertIn("NEW.established_at < p.expires_at", sql)

    def test_r2_p1_2_person_scope_rejects_line_separators_and_bidi_override_422(self):
        client = TestClient(app_mod.app, raise_server_exceptions=False)
        app_mod.app.dependency_overrides[session_mod.require_operator] = lambda: _make_operator()
        self.addCleanup(app_mod.app.dependency_overrides.clear)
        conn = _ScriptedConn([
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
        ])
        with (
            mock.patch.object(retention_api, "_conn", side_effect=lambda: _cm(conn)),
            mock.patch.object(
                retention,
                "retention_seat_capabilities",
                return_value={
                    "can_manage_policy": True,
                    "can_manage_holds": True,
                    "can_manage_person_holds": True,
                },
            ),
        ):
            for bad_ref in ("student\u2028line@example.edu", "student\u2029para@example.edu", "student\u202ebidi@example.edu"):
                with self.subTest(bad_ref=repr(bad_ref)):
                    r = client.post(
                        "/api/console/retention/legal-holds",
                        json={"scope": {"kind": "person", "person_ref": bad_ref}, "reason": "Preservation"},
                    )
                    self.assertEqual(r.status_code, 422, f"Expected 422 for {bad_ref!r}, got {r.status_code}")

    def test_r2_p2_1_w63_session_gucs_bind_reader_operator_id(self):
        from packages.spine.api import retention_api

        conn = _ScriptedConn([
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
        ])
        client = TestClient(app_mod.app, raise_server_exceptions=False)
        app_mod.app.dependency_overrides[session_mod.require_operator] = lambda: _make_operator()
        self.addCleanup(app_mod.app.dependency_overrides.clear)
        with (
            mock.patch.object(retention_api, "_conn", side_effect=lambda: _cm(conn)),
            mock.patch.object(
                retention,
                "retention_seat_capabilities",
                return_value={
                    "can_manage_policy": True,
                    "can_manage_holds": True,
                    "can_manage_person_holds": False,
                },
            ),
            mock.patch.object(retention, "list_retention_policies", return_value=[]),
            mock.patch.object(retention, "list_retention_policy_proposals", return_value=[]),
            mock.patch.object(retention, "list_legal_holds", return_value=[]),
            mock.patch.object(retention, "list_retention_clocks", return_value=[]),
            mock.patch.object(access, "seal"),
        ):
            r = client.get("/api/console/retention")
        self.assertEqual(r.status_code, 200, r.text)
        guc_calls = [sql for sql, _ in conn.all_sql if "set_config('app.tenant_id'" in sql]
        self.assertTrue(guc_calls)
        self.assertIn("app.reader_operator_id", guc_calls[0])

    def test_r2_p2_2_list_retention_clocks_filters_card_prefixed_non_report_subject_for_shield(self):
        conn_clocks = _ScriptedConn([
            (lambda sql, _p: sql == "SHOW transaction_isolation", [("read committed",)]),
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
            (lambda sql, _p: "FROM spine.operators o" in sql, [(True, OP_SHIELD)]),
            (lambda sql, _p: "current_setting('app.reader_seat'" in sql, [("", "", "", "")]),
            (
                lambda sql, _p: "FROM spine.operator_roles r" in sql and "shield_officer" in sql,
                [(OP_SHIELD, "shield-officer")],
            ),
            (
                lambda sql, _p: "FROM spine.retention_clocks" in sql,
                [
                    (CLOCK_1, f"card:{CARD_HIDDEN}", "report_content", "meridian-30d-v1", T0 + timedelta(days=5), "running"),
                ],
            ),
            (
                lambda sql, _p: "FROM spine.cards c" in sql and "implicated_refs" in sql,
                [(CARD_HIDDEN, ["shield-officer"])],
            ),
            (
                lambda sql, _p: "SELECT operator_id, handle FROM spine.operators" in sql,
                [(OP_DEAN, "dean-rivera"), (OP_SHIELD, "shield-officer")],
            ),
        ])
        with mock.patch("packages.spine.retention.holds_role", return_value=True):
            clocks = retention.list_retention_clocks(
                conn_clocks,
                tenant_id=T1,
                viewer_ref="shield-officer",
                viewer_operator_id=OP_SHIELD,
            )
        self.assertEqual(clocks, [], "P2-2: card:<hidden_uuid> clock must be filtered even for shield seat")


class RetentionR3HardeningTest(unittest.TestCase):
    """Fail-first witnesses for R3 brutal-attacker findings P0-R2-1 and P2-R2-1."""

    def setUp(self):
        self.env = mock.patch.dict(
            os.environ,
            {
                "SPINE_TENANT_ID": T1,
                "SPINE_DATABASE_URL": "postgresql://fictional/db",
                "SPINE_SESSION_SECRET": "fictional-test-secret",
            },
        )
        self.env.start()
        self.addCleanup(self.env.stop)

    def _run_shield_person_hold(self, *, placed_by: str, person_ref: str, covered_cards: list[str]):
        conn = _ScriptedConn([
            (lambda sql, _p: sql == "SHOW transaction_isolation", [("read committed",)]),
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
            (lambda sql, _p: "FROM spine.operators o" in sql, [(True, OP_SHIELD)]),
            (lambda sql, _p: "current_setting('app.reader_seat'" in sql, [("", "", "", "")]),
            (
                lambda sql, _p: "FROM spine.operator_roles r" in sql and "shield_officer" in sql,
                [(OP_SHIELD, "shield-officer")],
            ),
            (
                lambda sql, _p: "FROM spine.legal_holds" in sql,
                [(HOLD_1, {"kind": "person", "person_ref": person_ref}, placed_by, T0, None)],
            ),
            (
                lambda sql, _p: "FROM spine.reports" in sql and "reporter_ref" in sql,
                [(cid,) for cid in covered_cards],
            ),
            (
                lambda sql, _p: "FROM spine.cards c" in sql and "implicated_refs" in sql,
                [(CARD_HIDDEN, ["shield-officer"])] if CARD_HIDDEN in covered_cards else [],
            ),
            (
                lambda sql, _p: "SELECT operator_id, handle FROM spine.operators" in sql,
                [(OP_DEAN, "dean-rivera"), (OP_SHIELD, "shield-officer")],
            ),
        ])
        with mock.patch("packages.spine.retention.holds_role", return_value=True):
            return retention.list_legal_holds(
                conn,
                tenant_id=T1,
                viewer_ref="shield-officer",
                viewer_operator_id=OP_SHIELD,
            )

    def test_r3_p0_1_exploit_a_shield_canary_self_hold_world0_equals_world1(self):
        # Exploit A: Implicated shield seat's own canary self-hold must produce
        # byte-identical output in World 0 ([]) and World 1 ([CARD_HIDDEN]).
        out_w0 = self._run_shield_person_hold(
            placed_by="shield-officer",
            person_ref="canary@example.edu",
            covered_cards=[],
        )
        out_w1 = self._run_shield_person_hold(
            placed_by="shield-officer",
            person_ref="canary@example.edu",
            covered_cards=[CARD_HIDDEN],
        )
        self.assertEqual(len(out_w0), 1)
        self.assertEqual(
            out_w0[0]["scope"],
            {"kind": "person", "person_ref": "canary@example.edu", "person_ref_redacted": False},
        )
        self.assertEqual(out_w0, out_w1, "P0-R2-1 Exploit A: World 0 must equal World 1 on canary self-hold")

    def test_r3_p0_1_exploit_b_shield_peer_hold_with_ordinary_card_world0_equals_world1(self):
        # Exploit B: Peer-placed person hold covering an ordinary visible card must
        # produce byte-identical output in World 0 ([CARD_1]) and World 1 ([CARD_1, CARD_HIDDEN]).
        out_w0 = self._run_shield_person_hold(
            placed_by="dean-rivera",
            person_ref="student-b@example.edu",
            covered_cards=[CARD_1],
        )
        out_w1 = self._run_shield_person_hold(
            placed_by="dean-rivera",
            person_ref="student-b@example.edu",
            covered_cards=[CARD_1, CARD_HIDDEN],
        )
        self.assertEqual(len(out_w0), 1)
        self.assertEqual(
            out_w0[0]["scope"],
            {"kind": "person", "person_ref": "student-b@example.edu", "person_ref_redacted": False},
        )
        self.assertEqual(out_w0, out_w1, "P0-R2-1 Exploit B: World 0 must equal World 1 on peer hold with ordinary card")

    def test_r3_p2_1_sql_0170_pending_only_and_forbids_refuse_revoke_with_existing_policy(self):
        sql = strip_comments(MIG_0170.read_text(encoding="utf-8"))
        self.assertIn("AND p.state = 'pending'", sql)
        self.assertNotIn("p.state IN ('pending', 'approved')", sql)
        # In the refused/revoked branch of a_retention_policy_proposal_is_kept,
        # reject transitioning to refused/revoked if a policy already references OLD.proposal_id.
        refuse_idx = sql.index("-- refused or revoked") if "-- refused or revoked" in sql else sql.index("decided_operator_id does not match decided_by")
        # strip_comments removes SQL comments; inspect slice between approved RETURN NEW and decided_operator_id
        slice_start = sql.index("approved retention policy proposal must link")
        slice_end = sql.index("decided_operator_id does not match decided_by")
        refuse_branch = sql[slice_start:slice_end]
        self.assertIn("FROM spine.retention_policies rp", refuse_branch)
        self.assertIn("rp.proposal_id = OLD.proposal_id", refuse_branch)

    def test_p1_5_0170_trigger_functions_revoke_public_and_omit_pg_catalog_prefix(self):
        sql = strip_comments(MIG_0170.read_text(encoding="utf-8"))
        self.assertRegex(
            sql,
            r"REVOKE\s+ALL\s+ON\s+FUNCTION\s+spine\.a_retention_policy_proposal_is_kept\(\)\s+FROM\s+PUBLIC",
        )
        self.assertRegex(
            sql,
            r"REVOKE\s+ALL\s+ON\s+FUNCTION\s+spine\.a_retention_policy_dual_control_is_kept\(\)\s+FROM\s+PUBLIC",
        )
        self.assertNotIn("pg_catalog.current_setting", sql)

    def test_p2_6_urn_uuid_path_and_query_params_rejected_422(self):
        from fastapi import FastAPI

        app = FastAPI()
        app.include_router(retention_api.router)
        op = session_mod.WitnessedOperator(
            operator_id=OP_SHIELD,
            handle="shield-officer",
            display_name="Shield Officer",
            tenant_id=T1,
            campus="meridian-ridge",
            seat="shield-officer",
        )
        app.dependency_overrides[retention_api.require_operator] = lambda: op
        client = TestClient(app, raise_server_exceptions=False)

        urn_card = f"urn:uuid:{CARD_1}"
        urn_prop = f"urn:uuid:{PROPOSAL_1}"
        urn_hold = f"urn:uuid:{HOLD_1}"
        urn_clock = f"urn:uuid:{CLOCK_1}"
        comm_hex = "a" * 64
        auth_conn = _ScriptedConn([
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
        ])

        with (
            mock.patch.object(retention_api, "_conn", side_effect=lambda: _cm(auth_conn)),
            mock.patch.object(
                retention,
                "retention_seat_capabilities",
                return_value={
                    "can_manage_policy": True,
                    "can_manage_holds": True,
                    "can_manage_person_holds": True,
                },
            ),
            mock.patch.object(retention, "list_retention_clocks", side_effect=AssertionError("must not read on 422")),
            mock.patch.object(retention, "co_sign_retention_policy", side_effect=AssertionError("must not mutate on 422")),
            mock.patch.object(retention, "refuse_retention_policy_proposal", side_effect=AssertionError("must not mutate on 422")),
            mock.patch.object(retention, "revoke_retention_policy_proposal", side_effect=AssertionError("must not mutate on 422")),
            mock.patch.object(retention, "lift_legal_hold", side_effect=AssertionError("must not mutate on 422")),
            mock.patch.object(retention, "pause_retention_clock", side_effect=AssertionError("must not mutate on 422")),
            mock.patch.object(retention, "resume_retention_clock", side_effect=AssertionError("must not mutate on 422")),
        ):
            r_get = client.get(f"/api/console/retention?card_id={urn_card}")
            self.assertEqual(r_get.status_code, 422, r_get.text)

            for path, payload in [
                (
                    f"/api/console/retention/policies/proposals/{urn_prop}/co-sign",
                    {"expected_commitment": comm_hex, "reason": "Valid reason"},
                ),
                (
                    f"/api/console/retention/policies/proposals/{urn_prop}/refuse",
                    {"reason": "Valid reason"},
                ),
                (
                    f"/api/console/retention/policies/proposals/{urn_prop}/revoke",
                    {"reason": "Valid reason"},
                ),
                (
                    f"/api/console/retention/legal-holds/{urn_hold}/lift",
                    {"reason": "Valid reason"},
                ),
                (
                    f"/api/console/retention/clocks/{urn_clock}/pause",
                    {"cause": "hold", "reason": "Valid reason"},
                ),
                (
                    f"/api/console/retention/clocks/{urn_clock}/resume",
                    {"reason": "Valid reason"},
                ),
            ]:
                resp = client.post(path, json=payload)
                self.assertEqual(resp.status_code, 422, f"{path}: {resp.status_code} {resp.text}")

    def test_p2_7_direct_establish_rejects_proposal_id_and_co_sign_locks_proposal_before_policy(self):
        # Direct call to establish_retention_policy with proposal_id/co_signed_by must fail closed
        # so callers cannot invert lock order or leave the proposal orphaned in pending.
        conn_unused = _ScriptedConn([])
        with self.assertRaisesRegex(ValueError, "co_sign_retention_policy"):
            retention.establish_retention_policy(
                conn_unused,
                tenant_id=T1,
                policy_ref="meridian-90d-v2",
                retention_seconds=7_776_000,
                established_by="dean-rivera",
                co_signed_by="shield-officer",
                proposal_id=PROPOSAL_1,
                now=T0,
            )
        self.assertEqual(conn_unused.all_sql, [])

        # Verify co_sign_retention_policy acquires proposal advisory lock BEFORE policy advisory lock.
        comm = retention.compute_policy_proposal_commitment(
            tenant_id=T1,
            data_class="report_content",
            policy_ref="meridian-90d-v2",
            retention_seconds=7_776_000,
        )
        prop_row = (
            PROPOSAL_1, T1, "report_content", "meridian-90d-v2", 7_776_000, comm,
            "pending", "dean-rivera", OP_DEAN, "Adopt 90-day schedule",
            T0, 3600, T0 + timedelta(hours=1),
            None, None, None, None, None, None, None, None, None,
        )
        conn_ok = _ScriptedConn([
            (lambda sql, _p: sql == "SHOW transaction_isolation", [("read committed",)]),
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
            (
                lambda sql, _p: "FROM spine.operators o" in sql and "ORDER BY o.operator_id ASC" in sql,
                [(OP_DEAN, "dean-rivera", True), (OP_SHIELD, "shield-officer", True)],
            ),
            (lambda sql, _p: "FROM spine.retention_policy_proposals" in sql and "FOR UPDATE" in sql, [prop_row]),
            (lambda sql, _p: "FROM spine.retention_policies" in sql and "FOR UPDATE" in sql, []),
            (lambda sql, _p: "INSERT INTO spine.retention_policies" in sql, [(POLICY_1, T0 + timedelta(minutes=5))]),
        ])
        with mock.patch("packages.spine.retention.holds_role", return_value=True):
            res = retention.co_sign_retention_policy(
                conn_ok,
                tenant_id=T1,
                proposal_id=PROPOSAL_1,
                expected_commitment=comm.hex(),
                co_signed_by="shield-officer",
                reason="Verified lock order and atomic approve",
                now=T0 + timedelta(minutes=5),
            )
        self.assertEqual(res["proposal"]["state"], "approved")
        lock_keys = [
            p[0]
            for sql, p in conn_ok.all_sql
            if "pg_advisory_xact_lock" in sql and p
        ]
        self.assertEqual(len(lock_keys), 2)
        self.assertIn(PROPOSAL_1, lock_keys[0])
        self.assertIn("report_content", lock_keys[1])


class RetentionRound2AttackCureTest(unittest.TestCase):
    """Red-first witnesses for PR #3858 Round 2 Backend/SQL/API findings."""

    def setUp(self):
        self.env = mock.patch.dict(
            os.environ,
            {
                "SPINE_TENANT_ID": T1,
                "SPINE_DATABASE_URL": "postgresql://fictional/db",
                "SPINE_SESSION_SECRET": "fictional-test-secret",
            },
        )
        self.env.start()
        self.addCleanup(self.env.stop)

    def _client_with_operator(self, operator: session_mod.WitnessedOperator):
        client = TestClient(app_mod.app, raise_server_exceptions=False)
        app_mod.app.dependency_overrides[session_mod.require_operator] = lambda: operator
        self.addCleanup(app_mod.app.dependency_overrides.clear)
        return client

    def test_p0_1_person_holds_shield_only_omitted_from_non_shield_and_no_affected_cards(self):
        # 1. retention_seat_capabilities reports can_manage_person_holds=False for approver, True for shield
        for handle, op_id, expect_shield in (
            ("dean-rivera", OP_DEAN, False),
            ("shield-officer", OP_SHIELD, True),
            ("shield-backup", OP_BACKUP, True),
        ):
            conn_cap = _ScriptedConn([
                (lambda sql, _p: sql == "SHOW transaction_isolation", [("read committed",)]),
                (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
                (lambda sql, _p: "FROM spine.operators o" in sql, [(True, op_id)]),
                (lambda sql, _p: "current_setting('app.reader_seat'" in sql, [("", "", "", "")]),
                (
                    lambda sql, _p: "FROM spine.operator_roles r" in sql and "shield_officer" in sql,
                    [(OP_SHIELD, "shield-officer"), (OP_BACKUP, "shield-backup")],
                ),
            ])
            with mock.patch(
                "packages.spine.retention.holds_role",
                side_effect=lambda _c, *, tenant_id, handle, role, zone: (
                    (handle == "dean-rivera" and role == "approver")
                    or (handle == "shield-officer" and role == "shield_officer")
                    or (handle == "shield-backup" and role == "shield_backup")
                ),
            ):
                caps = retention.retention_seat_capabilities(
                    conn_cap,
                    tenant_id=T1,
                    viewer_ref=handle,
                    viewer_operator_id=op_id,
                )
            self.assertIn("can_manage_person_holds", caps)
            self.assertEqual(caps["can_manage_person_holds"], expect_shield, handle)

        # 2. list_legal_holds completely omits shield-placed person hold from non-shield approver
        #    even when visible cards exist (zero existence or identity disclosure).
        conn_list_dean = _ScriptedConn([
            (lambda sql, _p: sql == "SHOW transaction_isolation", [("read committed",)]),
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
            (lambda sql, _p: "FROM spine.operators o" in sql, [(True, OP_DEAN)]),
            (lambda sql, _p: "current_setting('app.reader_seat'" in sql, [("", "", "", "")]),
            (
                lambda sql, _p: "FROM spine.operator_roles r" in sql and "shield_officer" in sql,
                [(OP_SHIELD, "shield-officer")],
            ),
            (
                lambda sql, _p: "FROM spine.legal_holds" in sql,
                [
                    (HOLD_1, {"kind": "person", "person_ref": "student-a@example.edu"}, "shield-officer", T0, None),
                    (HOLD_2, {"kind": "card", "card_id": CARD_1}, "dean-rivera", T0, None),
                ],
            ),
            (lambda sql, _p: "FROM spine.reports" in sql and "reporter_ref" in sql, [(CARD_1,)]),
            (lambda sql, _p: "FROM spine.cards c" in sql and "implicated_refs" in sql, []),
            (
                lambda sql, _p: "SELECT operator_id, handle FROM spine.operators" in sql,
                [(OP_DEAN, "dean-rivera"), (OP_SHIELD, "shield-officer")],
            ),
        ])
        with mock.patch("packages.spine.retention.holds_role", return_value=True):
            out_dean = retention.list_legal_holds(
                conn_list_dean,
                tenant_id=T1,
                viewer_ref="dean-rivera",
                viewer_operator_id=OP_DEAN,
            )
        self.assertEqual([h["hold_id"] for h in out_dean], [HOLD_2])

        # 3. place_legal_hold(..., shield_only_person_holds=True) refuses non-shield approver
        conn_place_denied = _ScriptedConn([
            (lambda sql, _p: sql == "SHOW transaction_isolation", [("read committed",)]),
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
            (lambda sql, _p: "FROM spine.operators o" in sql, [(True, OP_DEAN)]),
            (lambda sql, _p: "current_setting('app.reader_seat'" in sql, [("", "", "", "")]),
            (
                lambda sql, _p: "FROM spine.operator_roles r" in sql and "shield_officer" in sql,
                [(OP_SHIELD, "shield-officer")],
            ),
        ])
        with mock.patch("packages.spine.retention.holds_role", return_value=True):
            with self.assertRaises(PermissionError):
                retention.place_legal_hold(
                    conn_place_denied,
                    tenant_id=T1,
                    scope={"kind": "person", "person_ref": "student-a@example.edu"},
                    placed_by="dean-rivera",
                    reason="Non-shield attempt on person hold",
                    shield_only_person_holds=True,
                )

        # 4. lift_legal_hold(..., shield_only_person_holds=True) returns flat LookupError
        #    for non-shield approver even if the person hold is ALREADY lifted (zero state oracle).
        conn_lift_denied = _ScriptedConn([
            (lambda sql, _p: sql == "SHOW transaction_isolation", [("read committed",)]),
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
            (lambda sql, _p: "FROM spine.operators o" in sql, [(True, OP_DEAN)]),
            (
                lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                [({"kind": "person", "person_ref": "student-a@example.edu"}, T0, T0 + timedelta(minutes=5), "shield-officer", None)],
            ),
            (lambda sql, _p: "current_setting('app.reader_seat'" in sql, [("", "", "", "")]),
            (
                lambda sql, _p: "FROM spine.operator_roles r" in sql and "shield_officer" in sql,
                [(OP_SHIELD, "shield-officer")],
            ),
            (
                lambda sql, _p: "SELECT operator_id, handle FROM spine.operators" in sql,
                [(OP_DEAN, "dean-rivera"), (OP_SHIELD, "shield-officer")],
            ),
        ])
        with mock.patch("packages.spine.retention.holds_role", return_value=True):
            with self.assertRaises(LookupError):
                retention.lift_legal_hold(
                    conn_lift_denied,
                    tenant_id=T1,
                    hold_id=HOLD_1,
                    lifted_by="dean-rivera",
                    reason="Non-shield probe on already-lifted person hold",
                    shield_only_person_holds=True,
                )

        # 5. HTTP POST /legal-holds and POST /legal-holds/{id}/lift omit affected_cards
        self.assertNotIn("affected_cards", retention_api.LegalHoldOut.model_fields)
        self.assertNotIn("affected_cards", retention_api.LegalHoldLiftOut.model_fields)
        self.assertIn("can_manage_person_holds", retention_api.RetentionOverviewOut.model_fields)

    def test_p1_1_0170_approved_shape_guards_null_decided_fields_in_check_and_trigger(self):
        sql = strip_comments(MIG_0170.read_text(encoding="utf-8"))
        self.assertIn("decided_by IS NOT NULL", sql)
        self.assertIn("decided_operator_id IS NOT NULL", sql)
        self.assertIn("decision_reason IS NOT NULL", sql)
        self.assertIn("decided_at IS NOT NULL", sql)
        # Verify explicit IS NOT NULL inside approved_shape CHECK specifically
        chk_start = sql.index("CONSTRAINT retention_policy_proposals_approved_shape")
        chk_end = sql.index("CONSTRAINT retention_policy_proposals_refused_shape")
        approved_chk = sql[chk_start:chk_end]
        for col in ("decided_by", "decided_operator_id", "decision_reason", "decided_at"):
            self.assertIn(f"{col} IS NOT NULL", approved_chk)
        # Verify trigger defense-in-depth IS DISTINCT FROM on NEW.state = 'approved'
        trig_start = sql.index("IF NEW.state = 'approved' THEN")
        trig_end = sql.index("approved retention policy proposal must link")
        trig_approved = sql[trig_start:trig_end]
        for col in ("decided_by", "decided_operator_id", "decision_reason", "decided_at"):
            self.assertIn(f"NEW.{col} IS DISTINCT FROM", trig_approved)

    def test_p1_2_proposal_lock_order_no_for_share_after_role_lock_and_d8_1_and_proposer_identity(self):
        comm = retention.compute_policy_proposal_commitment(
            tenant_id=T1,
            data_class="report_content",
            policy_ref="meridian-90d-v2",
            retention_seconds=7_776_000,
        )
        prop_row = (
            PROPOSAL_1, T1, "report_content", "meridian-90d-v2", 7_776_000, comm,
            "pending", "dean-rivera", OP_DEAN, "Adopt 90-day schedule",
            T0, 3600, T0 + timedelta(hours=1),
            None, None, None, None, None, None, None, None, None,
        )

        def _assert_canonical_lock_order(sql_list: list[str], *, expect_proposal_lock: bool = True):
            ops_share_indices = [
                i for i, s in enumerate(sql_list)
                if "FROM spine.operators" in s and "FOR SHARE" in s
            ]
            roles_lock_indices = [
                i for i, s in enumerate(sql_list)
                if "LOCK TABLE spine.operator_roles IN SHARE MODE" in s
            ]
            self.assertEqual(len(ops_share_indices), 1, f"Expected single operators FOR SHARE: {sql_list}")
            self.assertEqual(len(roles_lock_indices), 1, f"Expected single operator_roles lock: {sql_list}")
            self.assertIn("ORDER BY o.operator_id ASC", sql_list[ops_share_indices[0]])
            self.assertLess(
                ops_share_indices[0],
                roles_lock_indices[0],
                "operators FOR SHARE must precede LOCK TABLE spine.operator_roles",
            )
            if expect_proposal_lock:
                adv_idx = next(i for i, s in enumerate(sql_list) if "pg_advisory_xact_lock" in s)
                prop_upd_idx = next(
                    i for i, s in enumerate(sql_list)
                    if "FROM spine.retention_policy_proposals" in s and "FOR UPDATE" in s
                )
                self.assertLess(adv_idx, prop_upd_idx)
                self.assertLess(prop_upd_idx, ops_share_indices[0])

        # 1. co_sign canonical lock order + zero extra FOR SHARE inside _establish_retention_policy_locked
        conn_co = _ScriptedConn([
            (lambda sql, _p: sql == "SHOW transaction_isolation", [("read committed",)]),
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
            (lambda sql, _p: "FROM spine.retention_policy_proposals" in sql and "FOR UPDATE" in sql, [prop_row]),
            (
                lambda sql, _p: "FROM spine.operators o" in sql and "ORDER BY o.operator_id ASC" in sql,
                [(OP_DEAN, "dean-rivera", True), (OP_SHIELD, "shield-officer", True)],
            ),
            (lambda sql, _p: "FROM spine.retention_policies" in sql and "FOR UPDATE" in sql, []),
            (lambda sql, _p: "INSERT INTO spine.retention_policies" in sql, [(POLICY_1, T0 + timedelta(minutes=5))]),
        ])
        with mock.patch("packages.spine.retention.holds_role", return_value=True):
            res = retention.co_sign_retention_policy(
                conn_co,
                tenant_id=T1,
                proposal_id=PROPOSAL_1,
                expected_commitment=comm.hex(),
                co_signed_by="shield-officer",
                reason="Verified canonical lock order",
                now=T0 + timedelta(minutes=5),
            )
        self.assertEqual(res["proposal"]["state"], "approved")
        _assert_canonical_lock_order([s for s, _ in conn_co.all_sql], expect_proposal_lock=True)

        # 2. refuse & revoke canonical lock order
        for fn, actor_kw, handle in (
            (retention.refuse_retention_policy_proposal, "refused_by", "shield-officer"),
            (retention.revoke_retention_policy_proposal, "revoked_by", "dean-rivera"),
        ):
            conn_rr = _ScriptedConn([
                (lambda sql, _p: sql == "SHOW transaction_isolation", [("read committed",)]),
                (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
                (lambda sql, _p: "FROM spine.retention_policy_proposals" in sql and "FOR UPDATE" in sql, [prop_row]),
                (
                    lambda sql, _p: "FROM spine.operators o" in sql and "ORDER BY o.operator_id ASC" in sql,
                    [(OP_DEAN, "dean-rivera", True), (OP_SHIELD, "shield-officer", True)],
                ),
            ])
            with mock.patch("packages.spine.retention.holds_role", return_value=True):
                fn(
                    conn_rr,
                    tenant_id=T1,
                    proposal_id=PROPOSAL_1,
                    reason="Canonical lock order witness",
                    now=T0 + timedelta(minutes=5),
                    **{actor_kw: handle},
                )
            _assert_canonical_lock_order([s for s, _ in conn_rr.all_sql], expect_proposal_lock=True)

        # 3. D8(1) zero oracle: unauthorized caller on nonexistent proposal_id gets PermissionError BEFORE LookupError
        conn_d8 = _ScriptedConn([
            (lambda sql, _p: sql == "SHOW transaction_isolation", [("read committed",)]),
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
            (lambda sql, _p: "FROM spine.retention_policy_proposals" in sql and "FOR UPDATE" in sql, []),
            (
                lambda sql, _p: "FROM spine.operators o" in sql and "ORDER BY o.operator_id ASC" in sql,
                [(OP_ONCALL, "r-okafor", True)],
            ),
        ])
        with mock.patch("packages.spine.retention.holds_role", return_value=False):
            with self.assertRaises(PermissionError):
                retention.co_sign_retention_policy(
                    conn_d8,
                    tenant_id=T1,
                    proposal_id=PROPOSAL_1,
                    expected_commitment=comm.hex(),
                    co_signed_by="r-okafor",
                    reason="Unauthorized probe on nonexistent proposal",
                    now=T0 + timedelta(minutes=5),
                )

        # 4. Mismatched persisted (proposed_operator_id, proposed_by) is refused (PermissionError)
        conn_mismatch = _ScriptedConn([
            (lambda sql, _p: sql == "SHOW transaction_isolation", [("read committed",)]),
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
            (lambda sql, _p: "FROM spine.retention_policy_proposals" in sql and "FOR UPDATE" in sql, [prop_row]),
            (
                lambda sql, _p: "FROM spine.operators o" in sql and "ORDER BY o.operator_id ASC" in sql,
                [(OP_DEAN, "renamed-handle", True), (OP_SHIELD, "shield-officer", True)],
            ),
        ])
        with mock.patch("packages.spine.retention.holds_role", return_value=True):
            with self.assertRaises(PermissionError):
                retention.co_sign_retention_policy(
                    conn_mismatch,
                    tenant_id=T1,
                    proposal_id=PROPOSAL_1,
                    expected_commitment=comm.hex(),
                    co_signed_by="shield-officer",
                    reason="Persisted proposer handle mismatch",
                    now=T0 + timedelta(minutes=5),
                )

        # 5. establish_retention_policy with distinct superseded_by uses single ORDER BY operator_id ASC FOR SHARE
        conn_sup = _ScriptedConn([
            (lambda sql, _p: sql == "SHOW transaction_isolation", [("read committed",)]),
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
            (
                lambda sql, _p: "FROM spine.operators o" in sql and "ORDER BY o.operator_id ASC" in sql,
                [(OP_DEAN, "dean-rivera", True), (OP_SHIELD, "shield-officer", True)],
            ),
            (lambda sql, _p: "FROM spine.retention_policies" in sql and "FOR UPDATE" in sql, []),
            (lambda sql, _p: "INSERT INTO spine.retention_policies" in sql, [(POLICY_1, T0)]),
        ])
        with mock.patch("packages.spine.retention.holds_role", return_value=True):
            retention.establish_retention_policy(
                conn_sup,
                tenant_id=T1,
                policy_ref="meridian-60d-v1",
                retention_seconds=5_184_000,
                established_by="dean-rivera",
                superseded_by="shield-officer",
                now=T0,
            )
        _assert_canonical_lock_order([s for s, _ in conn_sup.all_sql], expect_proposal_lock=False)

    def test_p1_3_read_apis_enforce_transaction_and_read_committed(self):
        import psycopg

        for name, call in (
            (
                "retention_seat_capabilities",
                lambda c: retention.retention_seat_capabilities(c, tenant_id=T1, viewer_ref="dean-rivera"),
            ),
            (
                "list_legal_holds",
                lambda c: retention.list_legal_holds(c, tenant_id=T1, viewer_ref="dean-rivera"),
            ),
            (
                "list_retention_clocks",
                lambda c: retention.list_retention_clocks(c, tenant_id=T1, viewer_ref="dean-rivera"),
            ),
        ):
            with self.subTest(api=name):
                # 1. Client-side isolation_level != READ_COMMITTED refused BEFORE opening tx
                conn_rr_attr = _ScriptedConn([])
                conn_rr_attr.isolation_level = psycopg.IsolationLevel.REPEATABLE_READ
                with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
                    call(conn_rr_attr)
                self.assertEqual(conn_rr_attr.tx_count, 0)

                # 2. Server-side SHOW transaction_isolation == 'repeatable read' refused inside tx
                conn_rr_srv = _ScriptedConn([
                    (lambda sql, _p: sql == "SHOW transaction_isolation", [("repeatable read",)]),
                ])
                with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
                    call(conn_rr_srv)
                self.assertEqual(conn_rr_srv.tx_count, 1)

                # 3. Healthy READ COMMITTED opens conn.transaction() and checks SHOW transaction_isolation
                conn_ok = _ScriptedConn([
                    (lambda sql, _p: sql == "SHOW transaction_isolation", [("read committed",)]),
                    (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
                    (lambda sql, _p: "FROM spine.operators o" in sql, [(True, OP_DEAN)]),
                    (lambda sql, _p: "current_setting('app.reader_seat'" in sql, [("", "", "", "")]),
                    (lambda sql, _p: "FROM spine.operator_roles r" in sql, [(OP_SHIELD, "shield-officer")]),
                    (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                    (lambda sql, _p: "FROM spine.retention_clocks" in sql, []),
                ])
                with mock.patch("packages.spine.retention.holds_role", return_value=True):
                    call(conn_ok)
                self.assertEqual(conn_ok.tx_count, 1)
                self.assertTrue(any(sql == "SHOW transaction_isolation" for sql, _ in conn_ok.all_sql))

    def test_p1_4_u2f_zero_untrusted_reflection_in_422_across_all_uuid_params_and_fields(self):
        canary = "CANARY_U2F_NO_ECHO_" + ("X" * 981)
        self.assertEqual(len(canary), 1000)

        conn = _ScriptedConn([
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
        ])
        client = self._client_with_operator(
            _make_operator(operator_id=OP_SHIELD, handle="shield-officer", display_name="Shield Officer")
        )
        comm_hex = "a" * 64
        with (
            mock.patch.object(retention_api, "_conn", side_effect=lambda: _cm(conn)),
            mock.patch.object(
                retention,
                "retention_seat_capabilities",
                return_value={
                    "can_manage_policy": True,
                    "can_manage_holds": True,
                    "can_manage_person_holds": True,
                },
            ),
        ):
            # All 7 path/query UUID params
            r_get = client.get(f"/api/console/retention?card_id={canary}")
            self.assertEqual(r_get.status_code, 422, r_get.text)
            self.assertNotIn("CANARY_U2F_NO_ECHO_", r_get.text)

            for path, payload in (
                (f"/api/console/retention/policies/proposals/{canary}/co-sign", {"expected_commitment": comm_hex, "reason": "Valid reason"}),
                (f"/api/console/retention/policies/proposals/{canary}/refuse", {"reason": "Valid reason"}),
                (f"/api/console/retention/policies/proposals/{canary}/revoke", {"reason": "Valid reason"}),
                (f"/api/console/retention/legal-holds/{canary}/lift", {"reason": "Valid reason"}),
                (f"/api/console/retention/clocks/{canary}/pause", {"cause": "hold", "reason": "Valid reason"}),
                (f"/api/console/retention/clocks/{canary}/resume", {"reason": "Valid reason"}),
                # All 3 body UUID fields
                ("/api/console/retention/legal-holds", {"scope": {"kind": "card", "card_id": canary}, "reason": "Valid reason"}),
                ("/api/console/retention/legal-holds", {"scope": {"kind": "report", "report_id": canary}, "reason": "Valid reason"}),
                (f"/api/console/retention/clocks/{CLOCK_1}/resume", {"reason": "Valid reason", "pause_id": canary}),
            ):
                with self.subTest(path=path[:72]):
                    resp = client.post(path, json=payload)
                    self.assertEqual(resp.status_code, 422, f"{path}: {resp.status_code} {resp.text}")
                    self.assertNotIn("CANARY_U2F_NO_ECHO_", resp.text)

    def test_p1_5_pre_authz_403_before_422_or_415_across_all_nine_routes(self):
        all_post_paths = [
            "/api/console/retention/policies/proposals",
            "/api/console/retention/policies/proposals/not-a-uuid/co-sign",
            "/api/console/retention/policies/proposals/not-a-uuid/refuse",
            "/api/console/retention/policies/proposals/not-a-uuid/revoke",
            "/api/console/retention/legal-holds",
            "/api/console/retention/legal-holds/not-a-uuid/lift",
            "/api/console/retention/clocks/not-a-uuid/pause",
            "/api/console/retention/clocks/not-a-uuid/resume",
        ]
        policy_post_paths = all_post_paths[:4]

        # 1. Wrong-campus operator: 403 BEFORE DB open on all 9 routes + malformed inputs
        wrong_campus_op = _make_operator(operator_id=OP_SHIELD, handle="shield-officer", tenant_id=T2)
        client = self._client_with_operator(wrong_campus_op)
        with mock.patch.object(
            retention_api, "_conn", side_effect=AssertionError("DB must not be opened for wrong campus")
        ):
            r_get = client.get("/api/console/retention?include_lifted=notabool&card_id=not-a-uuid")
            self.assertEqual(r_get.status_code, 403, r_get.text)
            for path in all_post_paths:
                for label, content, ctype in (
                    ("malformed_json", b"{not valid json", "application/json"),
                    ("bad_content_type", b"hello", "text/plain"),
                    ("dup_keys", b'{"a":1,"a":2}', "application/json"),
                ):
                    with self.subTest(actor="wrong_campus", path=path, case=label):
                        r = client.post(path, content=content, headers={"Content-Type": ctype})
                        self.assertEqual(r.status_code, 403, f"{path} {label}: {r.status_code} {r.text}")

        # 2. on_call seat: 403 on all 9 routes even on malformed JSON/query/path/Content-Type
        oncall_op = _make_operator(operator_id=OP_ONCALL, handle="r-okafor", display_name="R. Okafor")
        client_oc = self._client_with_operator(oncall_op)
        conn_oc = _ScriptedConn([
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
        ])
        with (
            mock.patch.object(retention_api, "_conn", side_effect=lambda: _cm(conn_oc)),
            mock.patch.object(
                retention,
                "retention_seat_capabilities",
                side_effect=PermissionError("on_call not authorized"),
            ),
        ):
            r_get = client_oc.get("/api/console/retention?include_lifted=notabool&card_id=not-a-uuid")
            self.assertEqual(r_get.status_code, 403, r_get.text)
            for path in all_post_paths:
                for label, content, ctype in (
                    ("malformed_json", b"{not valid json", "application/json"),
                    ("bad_content_type", b"hello", "text/plain"),
                ):
                    with self.subTest(actor="on_call", path=path, case=label):
                        r = client_oc.post(path, content=content, headers={"Content-Type": ctype})
                        self.assertEqual(r.status_code, 403, f"{path} {label}: {r.status_code} {r.text}")

        # 3. shield_backup seat: 403 on all 4 policy routes even on malformed JSON/path/Content-Type
        backup_op = _make_operator(operator_id=OP_BACKUP, handle="shield-backup", display_name="Shield Backup")
        client_bk = self._client_with_operator(backup_op)
        conn_bk = _ScriptedConn([
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
        ])
        with (
            mock.patch.object(retention_api, "_conn", side_effect=lambda: _cm(conn_bk)),
            mock.patch.object(
                retention,
                "retention_seat_capabilities",
                return_value={
                    "can_manage_policy": False,
                    "can_manage_holds": True,
                    "can_manage_person_holds": True,
                },
            ),
        ):
            for path in policy_post_paths:
                for label, content, ctype in (
                    ("malformed_json", b"{not valid json", "application/json"),
                    ("bad_content_type", b"hello", "text/plain"),
                ):
                    with self.subTest(actor="shield_backup", path=path, case=label):
                        r = client_bk.post(path, content=content, headers={"Content-Type": ctype})
                        self.assertEqual(r.status_code, 403, f"{path} {label}: {r.status_code} {r.text}")

    def test_p1_6_translate_retention_error_reraises_tenancy_context_error_never_409(self):
        from packages.spine.tenancy import TenancyContextError

        err = TenancyContextError("app.tenant_id unset")
        with self.assertRaises(TenancyContextError):
            retention_api._translate_retention_error(err)

    def test_p0_extra_json_key_never_reflected_in_422_loc_across_post_routes(self):
        sentinel_key = "SECRET-SENTINEL-DO-NOT-ECHO"
        conn = _ScriptedConn([
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
        ])
        client = self._client_with_operator(
            _make_operator(operator_id=OP_SHIELD, handle="shield-officer", display_name="Shield Officer")
        )
        comm_hex = "a" * 64
        post_cases = (
            (
                "/api/console/retention/policies/proposals",
                {"policy_ref": "p1", "retention_seconds": 3600, "reason": "Valid reason", sentinel_key: 1},
            ),
            (
                f"/api/console/retention/policies/proposals/{PROPOSAL_1}/co-sign",
                {"expected_commitment": comm_hex, "reason": "Valid reason", sentinel_key: 1},
            ),
            (
                f"/api/console/retention/policies/proposals/{PROPOSAL_1}/refuse",
                {"reason": "Valid reason", sentinel_key: 1},
            ),
            (
                f"/api/console/retention/policies/proposals/{PROPOSAL_1}/revoke",
                {"reason": "Valid reason", sentinel_key: 1},
            ),
            (
                "/api/console/retention/legal-holds",
                {"scope": {"kind": "tenant"}, "reason": "Valid reason", sentinel_key: 1},
            ),
            (
                f"/api/console/retention/legal-holds/{HOLD_1}/lift",
                {"reason": "Valid reason", sentinel_key: 1},
            ),
            (
                f"/api/console/retention/clocks/{CLOCK_1}/pause",
                {"cause": "hold", "reason": "Valid reason", sentinel_key: 1},
            ),
            (
                f"/api/console/retention/clocks/{CLOCK_1}/resume",
                {"reason": "Valid reason", sentinel_key: 1},
            ),
        )
        with (
            mock.patch.object(retention_api, "_conn", side_effect=lambda: _cm(conn)),
            mock.patch.object(
                retention,
                "retention_seat_capabilities",
                return_value={
                    "can_manage_policy": True,
                    "can_manage_holds": True,
                    "can_manage_person_holds": True,
                },
            ),
        ):
            for path, payload in post_cases:
                with self.subTest(path=path):
                    r = client.post(path, json=payload)
                    self.assertEqual(r.status_code, 422, r.text)
                    self.assertNotIn(sentinel_key, r.text)
                    detail = r.json()["detail"]
                    self.assertIsInstance(detail, list)
                    self.assertTrue(detail)
                    for entry in detail:
                        self.assertEqual(entry["loc"], ["body"])


@contextmanager
def _cm(val):
    yield val


if __name__ == "__main__":
    unittest.main()
