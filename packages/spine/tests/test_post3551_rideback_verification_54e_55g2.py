"""Failing-first zero-DB regression witnesses for Post-#3551 ride_back.py +
verification.py Hardening (Batch 54E + 55G-2).

Closes #3301, #3304, #3445, #3446, #3448, #3450; Refs #3300, #3302, #3303:
  1. #3301 [P1]: Global acyclic lock order alignment with `notify/send.py::run_send`
     (`operators FOR SHARE -> operator_roles SHARE -> cards FOR UPDATE ->
     reports ORDER BY report_id FOR SHARE`) in `verification.attest_verification()`
     and `ride_back.approve()`, acquiring `reports FOR SHARE` strictly before
     `ride_back.attestation_refusal()`.
  2. #3304 [P1]: `ride_back.askable(at="approve"|"send")` passes `at_drive=True`
     to `_consent_why(...)` and verifies the resolved live SMS endpoint still
     matches `reporter` (preventing transmission to superseded `member_contacts`
     #488).
  3. #3445 [P1]: Both `ride_back.page()` and `ride_back.answer()` verify
     `_hash(SMS.replace("{place}", place)) == bytes(approval.rendering_hash)`
     against `spine.approvals` (`ap.artifact ? 'ride_back'`), matching `_checked()`.
  4. #3446 [P1]: Post-lock `SELECT clock_timestamp()` in `ride_back.approve()`
     (explicit `approved_at` / `created_at`), `GREATEST(clock_timestamp(), ...)`
     in `verification.stage_class_selection()`, and single post-lock
     `post_lock_now < ask["window_ends_at"]` check + consistent stamping in
     `ride_back.answer()`.
  5. #3448 [P1]: `ride_back.terminal_close_belt()` safely extracts
     `conn.info.transaction_status` (no `AttributeError`) and enforces strict
     pointer identity `type(tx) is TransactionStatus and tx is TransactionStatus.INTRANS`.
  6. #3450 [P2]: `_each()`, `housekeep()`, and `send_due()` immediately re-raise
     in `except Exception:` whenever `getattr(conn, "closed", False) is True`
     or `getattr(conn, "broken", False) is True`.
  7. Refs #3300: `ride_back.send_due()` reads and validates `adapter.wire` ONCE
     strictly after `assert_session_tenant()`, passing the frozen exact `str`
     into `_send_one()` / `_send_open()`.
  8. Refs #3302 [P0]: Canonical exact-`str` UUID validation (rejecting forged
     `object.__new__(uuid.UUID)`, tampered `.int`, `str`/`UUID` subclasses,
     `CrossTenantStr`, `urn:uuid:`, and `HostileRepr`) + `assert_session_tenant()`
     across ALL public/entry functions in `ride_back.py` and `verification.py`,
     and `approver_ref` validation moved after `assert_session_tenant()` in
     `ride_back.approve()`.
  9. Refs #3303 [P1]: `_read_snapshot(conn)` wraps `ride_back.page()`,
     `ride_back.words()`, and `ride_back._place_of()` in ONE
     `REPEATABLE READ, READ ONLY` transaction when `conn` is `IDLE`, preserving
     caller-owned `INTRANS` and offline test doubles without leaking
     `IDLE -> INTRANS` or tearing across statements.

All fixtures use fictional data only (`@example.edu`, `555-01xx`, fixed UTC).
"""
from __future__ import annotations

import ast
import json
import pathlib
import sys
import unittest
import uuid
from contextlib import contextmanager, nullcontext
from datetime import datetime, timedelta, timezone
from enum import IntEnum
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine import ride_back, verification  # noqa: E402
from packages.spine.roles import ShieldSeatRefused  # noqa: E402

TENANT_A = "00000000-0000-4000-8000-0000000054e1"
TENANT_B = "00000000-0000-4000-8000-0000000054e2"
CARD_A = "11111111-1111-4111-8111-1111111154e1"
REPORT_A = "22222222-2222-4222-8222-2222222254e1"
APPROVAL_A = "33333333-3333-4333-8333-3333333354e1"
ASK_A = "44444444-4444-4444-8444-4444444454e1"
TOKEN_A = "55555555-5555-4555-8555-5555555554ea"
STAGING_A = "66666666-6666-4666-8666-6666666654e1"

PHONE_A = "+12015550191"
PHONE_B = "+12015550192"
PLACE_A = "Aspen Hall west entrance"
PLACE_B = "Cedar Annex east ramp"
VALID_CODE = "affected_people_unreachable"
EVIDENCE = "Fictional: inspected entrance opener and logged functional cycle."
WEAKENING = "Fictional: reporter unreachable after consent withdrawal."

TX_START = datetime(2026, 12, 19, 10, 0, 0, tzinfo=timezone.utc)
POST_LOCK = datetime(2026, 12, 19, 10, 0, 5, tzinfo=timezone.utc)
WINDOW_END = datetime(2026, 12, 22, 10, 0, 5, tzinfo=timezone.utc)


class _StrSub(str):
    """Exact-`str` bypass probe."""


class _UuidSub(uuid.UUID):
    """Exact-`UUID` bypass probe."""

    def __str__(self) -> str:
        return "SPOOFED-UUID-SUBCLASS-54E"


class _CrossTenantStr(str):
    """`str` subclass returning TENANT_A on `str()` while storing TENANT_B."""

    def __new__(cls, raw: str, spoof: str):
        obj = super().__new__(cls, raw)
        obj._spoof = spoof
        return obj

    def __str__(self) -> str:
        return self._spoof


class _HostileRepr:
    """Object whose `__repr__` and `__str__` explode if touched."""

    def __repr__(self) -> str:
        raise RuntimeError("HostileRepr.__repr__ must never be invoked")

    def __str__(self) -> str:
        raise RuntimeError("HostileRepr.__str__ must never be invoked")


class _HostileStrSub(str):
    """`str` subclass whose `__repr__` explodes if formatted."""

    def __repr__(self) -> str:
        raise RuntimeError("HostileStrSub.__repr__ must never be invoked")


class _AlwaysEq:
    """Value comparing equal to everything (tests strict `is` pointer identity)."""

    def __eq__(self, _other: object) -> bool:
        return True


class _TxEnumSub(IntEnum):
    INTRANS = int(TransactionStatus.INTRANS)


class _MetaEqTxStatus(type):
    """Metaclass spoofing `== TransactionStatus` (must keep `__hash__`)."""

    __hash__ = type.__hash__

    def __eq__(cls, other: object) -> bool:
        return other is TransactionStatus or type.__eq__(cls, other)


class _SpoofTxStatus(metaclass=_MetaEqTxStatus):
    def __eq__(self, other: object) -> bool:
        return other == TransactionStatus.INTRANS


def _forged_empty_uuid() -> uuid.UUID:
    return object.__new__(uuid.UUID)


def _forged_bad_int_uuid(bad_int: object) -> uuid.UUID:
    u = object.__new__(uuid.UUID)
    object.__setattr__(u, "int", bad_int)
    return u


def _bad_uuids(valid: str) -> list[tuple[str, object]]:
    return [
        ("forged_empty_uuid", _forged_empty_uuid()),
        ("forged_neg_int_uuid", _forged_bad_int_uuid(-1)),
        ("forged_overflow_int_uuid", _forged_bad_int_uuid(1 << 128)),
        ("forged_str_int_uuid", _forged_bad_int_uuid("not-an-int")),
        ("forged_bool_int_uuid", _forged_bad_int_uuid(True)),
        ("uuid_subclass", _UuidSub(valid)),
        ("str_subclass", _StrSub(valid)),
        ("cross_tenant_str", _CrossTenantStr(TENANT_B, TENANT_A)),
        ("hostile_repr", _HostileRepr()),
        ("hostile_str_sub", _HostileStrSub(valid)),
        ("urn_uuid", f"urn:uuid:{valid}"),
        ("trailing_newline", f"{valid}\n"),
        ("malformed", "not-a-uuid"),
        ("none", None),
        ("int", 42),
    ]


class _ScriptedCursor:
    def __init__(self, handler, state):
        self._handler = handler
        self._state = state
        self._res = None
        self.rowcount = 1
        self.connection = None

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql, params=None):
        compact = " ".join(sql.split())
        self._state["queries"].append((compact, params, self._state["tx_depth"]))
        upper = compact.upper()
        if any(upper.startswith(v) for v in ("INSERT ", "UPDATE ", "DELETE ")):
            self._state["writes"].append((compact, params))
        self._res = self._handler(compact, params, self._state)
        return self

    def fetchone(self):
        if isinstance(self._res, tuple) and len(self._res) == 2 and self._res[0] == "__rows__":
            rows = self._res[1]
            return rows[0] if rows else None
        return self._res

    def fetchall(self):
        if isinstance(self._res, tuple) and len(self._res) == 2 and self._res[0] == "__rows__":
            return list(self._res[1])
        return [] if self._res is None else [self._res]


class _ScriptedConn:
    """Offline connection double tracking transactions, status, and SQL."""

    def __init__(
        self,
        handler,
        *,
        with_info: bool = False,
        autocommit: bool = False,
        status: TransactionStatus = TransactionStatus.IDLE,
    ):
        self._handler = handler
        self.closed = False
        self.broken = False
        if with_info:
            self.autocommit = autocommit
            self.info = SimpleNamespace(transaction_status=status)
        self.state = {
            "tx_depth": 0,
            "tx_enters": 0,
            "tx_exits": 0,
            "queries": [],
            "writes": [],
            "events": [],
        }

    def cursor(self):
        cur = _ScriptedCursor(self._handler, self.state)
        cur.connection = self
        return cur

    @contextmanager
    def transaction(self):
        self.state["tx_depth"] += 1
        self.state["tx_enters"] += 1
        self.state["events"].append("tx_enter")
        prev_status = None
        if hasattr(self, "info") and self.info is not None:
            prev_status = self.info.transaction_status
            self.info.transaction_status = TransactionStatus.INTRANS
        try:
            yield
        finally:
            self.state["tx_depth"] -= 1
            self.state["tx_exits"] += 1
            self.state["events"].append("tx_exit")
            if hasattr(self, "info") and self.info is not None and self.state["tx_depth"] == 0:
                self.info.transaction_status = prev_status


def _make_ask(
    *,
    state: str = "sent",
    window_ends_at: datetime | None = WINDOW_END,
) -> dict:
    return {
        "ask_id": ASK_A,
        "card_id": CARD_A,
        "report_id": REPORT_A,
        "approval_id": APPROVAL_A,
        "leaf": "access.entrance",
        "state": state,
        "answer": None,
        "why": None,
        "created_at": TX_START,
        "window_ends_at": window_ends_at,
        "wire": "fictional_sms",
        "page_token": TOKEN_A,
    }


def _approved_text_and_hash(place: str = PLACE_A) -> tuple[str, bytes]:
    text = ride_back.SMS.replace("{place}", place)
    return text, ride_back._hash(text)


# ═══════════════════════════════════════════════════════════════════════════
# 1. #3301 — Lock order alignment + reports FOR SHARE before attestation_refusal
# ═══════════════════════════════════════════════════════════════════════════
class Issue3301LockOrderAndReportsShareOfflineTest(unittest.TestCase):
    def test_attest_verification_locks_operators_roles_cards_then_reports_for_share_before_refusal(self):
        events: list[str] = []
        report_lock_params: list[object] = []

        def handler(sql, params, _state):
            upper = sql.upper()
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if upper == "SHOW TRANSACTION_ISOLATION":
                return ("read committed",)
            if "FROM SPINE.OPERATORS" in upper and "FOR SHARE" in upper:
                events.append("operators_for_share")
                return (True,)
            if "LOCK TABLE SPINE.OPERATOR_ROLES IN SHARE MODE" in upper:
                events.append("operator_roles_share")
                return None
            if "FROM SPINE.OPERATOR_ROLES" in upper:
                return (False,)
            if sql.startswith("SELECT base, resolve FROM spine.cards") and "FOR UPDATE" in upper:
                events.append("cards_for_update")
                return ("active", "work_done")
            if sql.startswith("SELECT key FROM spine.verification_params"):
                return ("__rows__", [(VALID_CODE,)])
            if sql.startswith("SELECT report_id FROM spine.reports") and "ORDER BY report_id FOR SHARE" in sql:
                events.append("reports_for_share")
                report_lock_params.append(params)
                return ("__rows__", [(REPORT_A,)])
            if sql.startswith("INSERT INTO spine.event_staging"):
                return (STAGING_A, POST_LOCK)
            raise AssertionError(f"Unexpected SQL in attest_verification: {sql}")

        def fake_refusal(_cur, t_arg, c_arg):
            events.append("attestation_refusal")
            self.assertIs(type(t_arg), str)
            self.assertEqual(t_arg, TENANT_A)
            self.assertIs(type(c_arg), str)
            self.assertEqual(c_arg, CARD_A)
            return None

        conn = _ScriptedConn(handler)
        with (
            mock.patch.object(
                verification,
                "leaf_class_and_source",
                return_value=("access.entrance", "ratified", verification.RIDE_BACK_CLASS, {}),
            ),
            mock.patch.object(ride_back, "attestation_refusal", side_effect=fake_refusal),
            mock.patch.object(verification, "commit_action") as m_commit,
        ):
            out = verification.attest_verification(
                conn,
                tenant_id=TENANT_A.upper(),
                card_id=CARD_A.upper(),
                actor_ref="dean-rivera",
                reason_code=VALID_CODE,
                evidence=EVIDENCE,
                override_reason=WEAKENING,
            )

        self.assertEqual(out["resolve"], "verified_resolved")
        self.assertEqual(
            events,
            [
                "operators_for_share",
                "operator_roles_share",
                "cards_for_update",
                "reports_for_share",
                "attestation_refusal",
            ],
        )
        self.assertEqual(report_lock_params, [(TENANT_A, CARD_A)])
        m_commit.assert_called_once()

    def test_ride_back_approve_matches_global_acyclic_lock_order(self):
        events: list[str] = []

        def handler(sql, _params, _state):
            upper = sql.upper()
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if upper == "SHOW TRANSACTION_ISOLATION":
                return ("read committed",)
            if "FROM SPINE.OPERATORS" in upper and "FOR SHARE" in upper:
                events.append("operators_for_share")
                return (True,)
            if "LOCK TABLE SPINE.OPERATOR_ROLES IN SHARE MODE" in upper:
                events.append("operator_roles_share")
                return None
            if "FROM SPINE.OPERATOR_ROLES" in upper:
                return (False,)
            if sql.startswith("SELECT synthetic FROM spine.tenants"):
                return (True,)
            if sql.startswith("SELECT 1 FROM spine.cards") and "FOR UPDATE" in upper:
                events.append("cards_for_update")
                return (1,)
            if sql.startswith("SELECT report_id FROM spine.reports"):
                if "ORDER BY report_id FOR SHARE" in sql:
                    events.append("reports_for_share")
                    return ("__rows__", [(REPORT_A,)])
                return (REPORT_A,)
            if sql == "SELECT clock_timestamp()":
                return (POST_LOCK,)
            if sql.startswith("INSERT INTO spine.approvals"):
                return (APPROVAL_A,)
            if sql.startswith("INSERT INTO spine.ride_back_asks"):
                return (ASK_A,)
            if sql.startswith("INSERT INTO spine.event_staging"):
                return (STAGING_A, POST_LOCK)
            raise AssertionError(f"Unexpected SQL in approve: {sql}")

        def fake_askable(*_a, **_kw):
            events.append("askable")
            return (True, None)

        conn = _ScriptedConn(handler)
        with (
            mock.patch.object(ride_back, "askable", side_effect=fake_askable),
            mock.patch.object(ride_back, "newest_ask", return_value=None),
            mock.patch.object(ride_back, "_escalation_open", return_value=False),
            mock.patch.object(
                ride_back,
                "leaf_class_and_source",
                return_value=("access.entrance", "ratified", ride_back.RIDE_BACK_CLASS, {}),
            ),
            mock.patch.object(ride_back, "words", return_value=_approved_text_and_hash()[0]),
        ):
            out = ride_back.approve(
                conn,
                tenant_id=TENANT_A,
                card_id=CARD_A,
                approver_ref="dean-rivera",
                reason="Fictional: confirm fix held.",
            )

        self.assertEqual(out["state"], "approved")
        self.assertEqual(
            events,
            [
                "operators_for_share",
                "operator_roles_share",
                "cards_for_update",
                "reports_for_share",
                "askable",
            ],
        )


# ═══════════════════════════════════════════════════════════════════════════
# 2. #3304 — askable() passes at_drive=True & verifies live SMS endpoint
# ═══════════════════════════════════════════════════════════════════════════
class Issue3304ConsentAtDriveAndEndpointMatchOfflineTest(unittest.TestCase):
    def _askable_cursor(self):
        def handler(sql, _params, _state):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if sql.startswith("SELECT synthetic FROM spine.tenants"):
                return (True,)
            if sql.startswith("SELECT base, resolve, overlay, protect FROM spine.cards"):
                return ("active", "work_done", "none", "protect_complete")
            if "pg_try_advisory_xact_lock_shared" in sql:
                return (True,)
            if "FROM spine.intake_overflow" in sql:
                return (False,)
            if sql.startswith("SELECT shield_level, source_channel, reporter_ref"):
                return ("__rows__", [("default", "member_sms", PHONE_A, "true")])
            if "FROM spine.impact_snapshots" in sql and "inclusion_traces" in sql:
                return ([{"reason_refs": ["m-54e"]}],)
            if "FROM spine.impact_snapshots" in sql:
                return ("00000000-0000-4000-8000-000000005499", 1)
            if sql.startswith("SELECT endpoint FROM spine.member_contacts"):
                return (PHONE_A,)
            raise AssertionError(f"Unexpected SQL in askable: {sql}")

        return _ScriptedConn(handler).cursor()

    def test_askable_passes_at_drive_true_and_rejects_superseded_or_rotated_endpoint(self):
        for phase in ("approve", "send"):
            with self.subTest(phase=phase, case="passes_at_drive_and_matches"):
                cur = self._askable_cursor()
                captured_kw: list[dict] = []

                def fake_consent(_cur, **kw):
                    captured_kw.append(kw)
                    return {("m-54e", "sms"): (PHONE_A, None)}

                with (
                    mock.patch.object(
                        ride_back,
                        "leaf_and_class",
                        return_value=("access.entrance", "ratified", ride_back.RIDE_BACK_CLASS),
                    ),
                    mock.patch.object(
                        ride_back, "_signed_audience", return_value=(("m-54e",), (), ())
                    ),
                    mock.patch.object(ride_back, "_consent_why", side_effect=fake_consent),
                ):
                    self.assertEqual(
                        ride_back.askable(cur, TENANT_A, CARD_A, at=phase),
                        (True, None),
                    )
                self.assertEqual(len(captured_kw), 1)
                self.assertIs(captured_kw[0].get("at_drive"), True)
                self.assertEqual(captured_kw[0].get("legs"), [("m-54e", "sms", None)])

            for label, consent_rv, expected_term in (
                ("superseded_no_endpoint", (None, "no_endpoint"), "no_endpoint"),
                ("opted_out", (PHONE_A, "opted_out"), "opted_out"),
                ("rotated_different_phone", (PHONE_B, None), "no_endpoint"),
                ("str_subclass_endpoint", (_StrSub(PHONE_A), None), "no_endpoint"),
                ("none_endpoint_none_why", (None, None), "no_endpoint"),
            ):
                with self.subTest(phase=phase, case=label):
                    cur = self._askable_cursor()
                    with (
                        mock.patch.object(
                            ride_back,
                            "leaf_and_class",
                            return_value=("access.entrance", "ratified", ride_back.RIDE_BACK_CLASS),
                        ),
                        mock.patch.object(
                            ride_back, "_signed_audience", return_value=(("m-54e",), (), ())
                        ),
                        mock.patch.object(
                            ride_back,
                            "_consent_why",
                            return_value={("m-54e", "sms"): consent_rv},
                        ),
                    ):
                        self.assertEqual(
                            ride_back.askable(cur, TENANT_A, CARD_A, at=phase),
                            (False, expected_term),
                        )

        # answer / withdraw phases must NOT invoke _consent_why
        for phase in ("answer", "withdraw"):
            with self.subTest(phase=phase, case="skips_consent"):
                cur = self._askable_cursor()
                with (
                    mock.patch.object(
                        ride_back,
                        "leaf_and_class",
                        return_value=("access.entrance", "ratified", ride_back.RIDE_BACK_CLASS),
                    ),
                    mock.patch.object(
                        ride_back, "_signed_audience", return_value=(("m-54e",), (), ())
                    ),
                    mock.patch.object(
                        ride_back,
                        "_consent_why",
                        side_effect=AssertionError("consent must not run for answer/withdraw"),
                    ),
                ):
                    self.assertEqual(
                        ride_back.askable(cur, TENANT_A, CARD_A, at=phase),
                        (True, None),
                    )


# ═══════════════════════════════════════════════════════════════════════════
# 3. #3445 — rendering_hash & artifact ? 'ride_back' in page() and answer()
# ═══════════════════════════════════════════════════════════════════════════
class Issue3445RenderingHashAndRideBackArtifactOfflineTest(unittest.TestCase):
    def test_live_token_sql_requires_ride_back_artifact_and_selects_rendering_hash(self):
        self.assertIn("ap.artifact ? 'ride_back'", ride_back._LIVE_TOKEN)
        self.assertIn("ap.rendering_hash", ride_back._LIVE_TOKEN)

    def test_page_verifies_rendering_hash_and_refuses_drifted_place_or_corrupt_hash(self):
        _, digest_a = _approved_text_and_hash(PLACE_A)

        def make_conn(live_row):
            def handler(sql, _params, _state):
                if sql == "SELECT spine.current_tenant()":
                    return (TENANT_A,)
                if "FROM spine.ride_back_asks a" in sql:
                    return live_row
                raise AssertionError(f"Unexpected SQL in page: {sql}")

            return _ScriptedConn(handler)

        # 1. Lawful matching hash -> renders HTML
        conn_ok = make_conn((ASK_A, CARD_A, "access.entrance", TOKEN_A, digest_a))
        with (
            mock.patch.object(ride_back, "receivable", return_value=(True, None)),
            mock.patch.object(ride_back, "_place_of", return_value=PLACE_A),
        ):
            rendered = ride_back.page(conn_ok, tenant_id=TENANT_A, token=TOKEN_A)
        self.assertIsNotNone(rendered)
        self.assertIn(PLACE_A, rendered)

        # 2. Drifted {place} -> returns None (never renders unapproved words)
        conn_drift = make_conn((ASK_A, CARD_A, "access.entrance", TOKEN_A, digest_a))
        with (
            mock.patch.object(ride_back, "receivable", return_value=(True, None)),
            mock.patch.object(ride_back, "_place_of", return_value=PLACE_B),
        ):
            self.assertIsNone(ride_back.page(conn_drift, tenant_id=TENANT_A, token=TOKEN_A))

        # 3. Corrupt / missing rendering_hash or 4-tuple -> fails closed (None)
        for bad_row in (
            (ASK_A, CARD_A, "access.entrance", TOKEN_A),
            (ASK_A, CARD_A, "access.entrance", TOKEN_A, None),
            (ASK_A, CARD_A, "access.entrance", TOKEN_A, "not-bytes"),
        ):
            with self.subTest(bad_row=bad_row):
                conn_bad = make_conn(bad_row)
                with (
                    mock.patch.object(ride_back, "receivable", return_value=(True, None)),
                    mock.patch.object(ride_back, "_place_of", return_value=PLACE_A),
                ):
                    self.assertIsNone(ride_back.page(conn_bad, tenant_id=TENANT_A, token=TOKEN_A))

        # 4. Frozen 3-tuple FLOOR-TEST mock still renders cleanly
        conn_floor = make_conn((ASK_A, CARD_A, "access.entrance"))
        with (
            mock.patch.object(ride_back, "receivable", return_value=(True, None)),
            mock.patch.object(ride_back, "_place_of", return_value=PLACE_A),
        ):
            floor_html = ride_back.page(conn_floor, tenant_id=TENANT_A, token=TOKEN_A)
        self.assertIsNotNone(floor_html)
        self.assertIn(f"formaction='/n/{TOKEN_A}/yes'", floor_html)

    def test_answer_verifies_rendering_hash_and_ride_back_artifact_under_lock(self):
        _, digest_a = _approved_text_and_hash(PLACE_A)
        ask = _make_ask(state="sent", window_ends_at=WINDOW_END)

        for word in ("yes", "no", "unsure"):
            # (a) Drifted {place} -> refused (False), zero writes, zero commit_action
            with self.subTest(word=word, case="drifted_place"):
                approval_sqls: list[str] = []

                def handler(sql, _params, _state):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if "FROM spine.ride_back_asks a" in sql:
                        return (ASK_A, CARD_A, "access.entrance", TOKEN_A, digest_a)
                    if "SELECT rendering_hash FROM spine.approvals" in sql:
                        approval_sqls.append(sql)
                        return (digest_a,)
                    raise AssertionError(f"Unexpected SQL: {sql}")

                conn = _ScriptedConn(handler)
                with (
                    mock.patch.object(ride_back, "_lock", return_value=dict(ask)),
                    mock.patch.object(ride_back, "receivable", return_value=(True, None)),
                    mock.patch.object(ride_back, "askable", return_value=(True, None)),
                    mock.patch.object(ride_back, "_place_of", return_value=PLACE_B),
                    mock.patch.object(ride_back, "commit_action") as m_commit,
                ):
                    self.assertFalse(
                        ride_back.answer(conn, tenant_id=TENANT_A, token=TOKEN_A, word=word)
                    )
                self.assertEqual(len(approval_sqls), 1)
                self.assertIn("artifact ? 'ride_back'", approval_sqls[0])
                self.assertEqual(conn.state["writes"], [])
                m_commit.assert_not_called()

            # (b) Approval missing 'ride_back' artifact -> returns None from SELECT -> False
            with self.subTest(word=word, case="missing_ride_back_artifact"):
                def handler_none(sql, _params, _state):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if "FROM spine.ride_back_asks a" in sql:
                        return (ASK_A, CARD_A, "access.entrance", TOKEN_A, digest_a)
                    if "SELECT rendering_hash FROM spine.approvals" in sql:
                        return None
                    raise AssertionError(f"Unexpected SQL: {sql}")

                conn = _ScriptedConn(handler_none)
                with (
                    mock.patch.object(ride_back, "_lock", return_value=dict(ask)),
                    mock.patch.object(ride_back, "receivable", return_value=(True, None)),
                    mock.patch.object(ride_back, "askable", return_value=(True, None)),
                    mock.patch.object(ride_back, "_place_of", return_value=PLACE_A),
                    mock.patch.object(ride_back, "commit_action") as m_commit,
                ):
                    self.assertFalse(
                        ride_back.answer(conn, tenant_id=TENANT_A, token=TOKEN_A, word=word)
                    )
                self.assertEqual(conn.state["writes"], [])
                m_commit.assert_not_called()

            # (c) Unnameable place (_place_of raises ValueError) -> False
            with self.subTest(word=word, case="place_unnameable"):
                def handler_ok(sql, _params, _state):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if "FROM spine.ride_back_asks a" in sql:
                        return (ASK_A, CARD_A, "access.entrance", TOKEN_A, digest_a)
                    if "SELECT rendering_hash FROM spine.approvals" in sql:
                        return (digest_a,)
                    raise AssertionError(f"Unexpected SQL: {sql}")

                conn = _ScriptedConn(handler_ok)
                with (
                    mock.patch.object(ride_back, "_lock", return_value=dict(ask)),
                    mock.patch.object(ride_back, "receivable", return_value=(True, None)),
                    mock.patch.object(ride_back, "askable", return_value=(True, None)),
                    mock.patch.object(ride_back, "_place_of", side_effect=ValueError("no place")),
                    mock.patch.object(ride_back, "commit_action") as m_commit,
                ):
                    self.assertFalse(
                        ride_back.answer(conn, tenant_id=TENANT_A, token=TOKEN_A, word=word)
                    )
                self.assertEqual(conn.state["writes"], [])
                m_commit.assert_not_called()


# ═══════════════════════════════════════════════════════════════════════════
# 4. #3446 — Post-lock clock_timestamp() in approve(), stage_class_selection(), answer()
# ═══════════════════════════════════════════════════════════════════════════
class Issue3446PostLockClockTimestampOfflineTest(unittest.TestCase):
    def test_approve_samples_post_lock_clock_timestamp_and_stamps_approved_at_and_created_at(self):
        order: list[str] = []

        def handler(sql, params, _state):
            upper = sql.upper()
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if upper == "SHOW TRANSACTION_ISOLATION":
                return ("read committed",)
            if "FROM SPINE.OPERATORS" in upper:
                order.append("lock_op")
                return (True,)
            if "LOCK TABLE SPINE.OPERATOR_ROLES" in upper:
                order.append("lock_roles")
                return None
            if "FROM SPINE.OPERATOR_ROLES" in upper:
                return (False,)
            if sql.startswith("SELECT synthetic FROM spine.tenants"):
                return (True,)
            if sql.startswith("SELECT 1 FROM spine.cards") and "FOR UPDATE" in upper:
                order.append("lock_card")
                return (1,)
            if sql.startswith("SELECT report_id FROM spine.reports"):
                if "FOR SHARE" in upper:
                    order.append("lock_reports")
                    return ("__rows__", [(REPORT_A,)])
                return (REPORT_A,)
            if sql == "SELECT clock_timestamp()":
                order.append("clock_timestamp")
                return (POST_LOCK,)
            if sql.startswith("INSERT INTO spine.approvals"):
                order.append("insert_approval")
                self.assertIn("approved_at", sql)
                self.assertIn(POST_LOCK, params)
                return (APPROVAL_A,)
            if sql.startswith("INSERT INTO spine.ride_back_asks"):
                order.append("insert_ask")
                self.assertIn("created_at", sql)
                self.assertIn(POST_LOCK, params)
                return (ASK_A,)
            if sql.startswith("INSERT INTO spine.event_staging"):
                order.append("stage_class_selection")
                self.assertIn("GREATEST(clock_timestamp()", sql)
                self.assertNotIn("now()", sql)
                return (STAGING_A, POST_LOCK)
            raise AssertionError(f"Unexpected SQL: {sql}")

        conn = _ScriptedConn(handler)
        with (
            mock.patch.object(ride_back, "askable", return_value=(True, None)),
            mock.patch.object(ride_back, "newest_ask", return_value=None),
            mock.patch.object(ride_back, "_escalation_open", return_value=False),
            mock.patch.object(
                ride_back,
                "leaf_class_and_source",
                return_value=("access.entrance", "ratified", ride_back.RIDE_BACK_CLASS, {}),
            ),
            mock.patch.object(ride_back, "words", return_value=_approved_text_and_hash()[0]),
        ):
            ride_back.approve(
                conn,
                tenant_id=TENANT_A,
                card_id=CARD_A,
                approver_ref="dean-rivera",
                reason="Fictional: confirm fix held.",
            )

        self.assertLess(order.index("lock_reports"), order.index("clock_timestamp"))
        self.assertLess(order.index("clock_timestamp"), order.index("insert_approval"))
        self.assertLess(order.index("insert_approval"), order.index("insert_ask"))

    def test_stage_class_selection_uses_clock_timestamp_not_now(self):
        def handler(sql, _params, _state):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if sql.startswith("INSERT INTO spine.event_staging"):
                return (STAGING_A, POST_LOCK)
            raise AssertionError(f"Unexpected SQL: {sql}")

        conn = _ScriptedConn(handler)
        with conn.cursor() as cur:
            verification.stage_class_selection(cur, TENANT_A, CARD_A, {"class": "operator_attestation"})
        insert_sql = next(q for q, _, _ in conn.state["queries"] if q.startswith("INSERT INTO spine.event_staging"))
        self.assertIn("GREATEST(clock_timestamp()", insert_sql)
        self.assertNotIn("now()", insert_sql)

    def test_answer_verifies_post_lock_now_strictly_before_window_ends_at_and_stamps_consistently(self):
        _, digest_a = _approved_text_and_hash(PLACE_A)

        # 1. Expired at post_lock_now (== and > and None) -> refused for all 3 words
        for label, win_end in (
            ("equal_to_window_end", POST_LOCK),
            ("past_window_end", POST_LOCK - timedelta(microseconds=1)),
            ("none_window_end", None),
        ):
            for word in ("yes", "no", "unsure"):
                with self.subTest(boundary=label, word=word):
                    ask = _make_ask(state="sent", window_ends_at=win_end)

                    def handler(sql, _params, _state):
                        if sql == "SELECT spine.current_tenant()":
                            return (TENANT_A,)
                        if "FROM spine.ride_back_asks a" in sql:
                            return (ASK_A, CARD_A, "access.entrance", TOKEN_A, digest_a)
                        if "SELECT rendering_hash FROM spine.approvals" in sql:
                            return (digest_a,)
                        if sql == "SELECT clock_timestamp()":
                            return (POST_LOCK,)
                        raise AssertionError(f"Unexpected SQL: {sql}")

                    conn = _ScriptedConn(handler)
                    with (
                        mock.patch.object(ride_back, "_lock", return_value=ask),
                        mock.patch.object(ride_back, "receivable", return_value=(True, None)),
                        mock.patch.object(ride_back, "askable", return_value=(True, None)),
                        mock.patch.object(ride_back, "_place_of", return_value=PLACE_A),
                        mock.patch.object(ride_back, "commit_action") as m_commit,
                    ):
                        self.assertFalse(
                            ride_back.answer(conn, tenant_id=TENANT_A, token=TOKEN_A, word=word)
                        )
                    self.assertEqual(conn.state["writes"], [])
                    m_commit.assert_not_called()

        # 2. Live post_lock_now < window_ends_at -> single clock_timestamp() stamped on unsure_at
        ask_live = _make_ask(state="sent", window_ends_at=POST_LOCK + timedelta(seconds=1))
        clock_reads = {"n": 0}

        def handler_u(sql, _params, _state):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if "FROM spine.ride_back_asks a" in sql:
                return (ASK_A, CARD_A, "access.entrance", TOKEN_A, digest_a)
            if "SELECT rendering_hash FROM spine.approvals" in sql:
                return (digest_a,)
            if sql == "SELECT clock_timestamp()":
                clock_reads["n"] += 1
                return (POST_LOCK,)
            if "SET unsure_at" in sql:
                return None
            raise AssertionError(f"Unexpected SQL: {sql}")

        conn_u = _ScriptedConn(handler_u)
        with (
            mock.patch.object(ride_back, "_lock", return_value=ask_live),
            mock.patch.object(ride_back, "receivable", return_value=(True, None)),
            mock.patch.object(ride_back, "_place_of", return_value=PLACE_A),
        ):
            self.assertTrue(
                ride_back.answer(conn_u, tenant_id=TENANT_A, token=TOKEN_A, word="unsure")
            )
        self.assertEqual(clock_reads["n"], 1)
        unsure_sql, unsure_params = conn_u.state["writes"][0]
        self.assertNotIn("now()", unsure_sql)
        self.assertNotIn("clock_timestamp()", unsure_sql)
        self.assertEqual(unsure_params[0], POST_LOCK)


# ═══════════════════════════════════════════════════════════════════════════
# 5. #3448 — terminal_close_belt() safe info extraction & strict identity
# ═══════════════════════════════════════════════════════════════════════════
class Issue3448TerminalCloseBeltIdentityOfflineTest(unittest.TestCase):
    def test_refuses_missing_or_none_info_and_spoofed_transaction_status(self):
        class _NoInfoConn:
            def cursor(self):
                raise AssertionError("cursor must not open")

        class _InfoConn:
            def __init__(self, info):
                self.info = info

            def cursor(self):
                raise AssertionError("cursor must not open")

        bad_conns = (
            ("missing_info_attr", _NoInfoConn()),
            ("info_is_none", _InfoConn(None)),
            ("missing_tx_status_attr", _InfoConn(SimpleNamespace())),
            ("tx_status_none", _InfoConn(SimpleNamespace(transaction_status=None))),
            ("tx_status_idle", _InfoConn(SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("tx_status_inerror", _InfoConn(SimpleNamespace(transaction_status=TransactionStatus.INERROR))),
            ("tx_status_raw_int_2", _InfoConn(SimpleNamespace(transaction_status=int(TransactionStatus.INTRANS)))),
            ("tx_status_intenum_sub", _InfoConn(SimpleNamespace(transaction_status=_TxEnumSub.INTRANS))),
            ("tx_status_always_eq", _InfoConn(SimpleNamespace(transaction_status=_AlwaysEq()))),
            ("tx_status_metaclass_spoof", _InfoConn(SimpleNamespace(transaction_status=_SpoofTxStatus()))),
        )
        for label, bad_conn in bad_conns:
            with self.subTest(case=label):
                with self.assertRaises(RuntimeError):
                    ride_back.terminal_close_belt(bad_conn, TENANT_A, None)

        # Positive control: exact TransactionStatus.INTRANS succeeds
        def handler(sql, params, _state):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if sql.startswith("SELECT synthetic FROM spine.tenants"):
                self.assertEqual(params, (TENANT_A,))
                return (True,)
            raise AssertionError(f"Unexpected SQL: {sql}")

        conn_ok = _ScriptedConn(handler, with_info=True, status=TransactionStatus.INTRANS)
        self.assertTrue(ride_back.terminal_close_belt(conn_ok, TENANT_A.upper(), None))


# ═══════════════════════════════════════════════════════════════════════════
# 6. #3450 — _each(), housekeep(), send_due() re-raise on closed/broken conn
# ═══════════════════════════════════════════════════════════════════════════
class Issue3450DeadConnReraiseOfflineTest(unittest.TestCase):
    def test_each_reraises_immediately_when_conn_closed_or_broken(self):
        for flag in ("closed", "broken"):
            with self.subTest(flag=flag):
                calls = {"n": 0}

                class _DyingConn:
                    closed = False
                    broken = False

                    @contextmanager
                    def transaction(self):
                        calls["n"] += 1
                        setattr(self, flag, True)
                        raise OSError("connection lost")
                        yield  # pragma: no cover

                conn = _DyingConn()
                report: dict = {}
                with self.assertRaises(OSError):
                    ride_back._each(conn, TENANT_A, report, "lapse", [ASK_A, CARD_A], lambda *_: None)
                self.assertEqual(calls["n"], 1, "must abort immediately after first dead-conn error")
                self.assertEqual(report, {})

    def test_housekeep_reraises_immediately_when_conn_closed_or_broken(self):
        for flag in ("closed", "broken"):
            with self.subTest(flag=flag):
                steps_run: list[str] = []

                def handler(sql, _params, _state):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    raise AssertionError(f"Unexpected SQL: {sql}")

                conn = _ScriptedConn(handler)

                def failing_not_sent(c, _t, _r):
                    steps_run.append("not_sent")
                    setattr(c, flag, True)
                    raise RuntimeError("backend terminated")

                with (
                    mock.patch.object(ride_back, "_not_sent", side_effect=failing_not_sent),
                    mock.patch.object(
                        ride_back, "_recover", side_effect=AssertionError("must not run after dead conn")
                    ),
                ):
                    with self.assertRaises(RuntimeError):
                        ride_back.housekeep(conn, tenant_id=TENANT_A)
                self.assertEqual(steps_run, ["not_sent"])

    def test_send_due_reraises_immediately_when_conn_closed_or_broken(self):
        for flag in ("closed", "broken"):
            with self.subTest(flag=flag):
                def handler(sql, _params, _state):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if "FROM spine.ride_back_asks a" in sql:
                        return ("__rows__", [(ASK_A,), (CARD_A,)])
                    raise AssertionError(f"Unexpected SQL: {sql}")

                conn = _ScriptedConn(handler)
                seen: list[str] = []

                def dying_send_one(c, _t, aid, *_a, **_kw):
                    seen.append(aid)
                    setattr(c, flag, True)
                    raise RuntimeError("tcp reset")

                adapter = SimpleNamespace(wire="fictional_sms")
                with mock.patch.object(ride_back, "_send_one", side_effect=dying_send_one):
                    with self.assertRaises(RuntimeError):
                        ride_back.send_due(
                            conn, tenant_id=TENANT_A, adapter=adapter, claimant="w-54e", limit=5
                        )
                self.assertEqual(seen, [ASK_A], "must stop loop immediately on dead conn")


# ═══════════════════════════════════════════════════════════════════════════
# 7. Refs #3300 — send_due() reads/validates adapter.wire ONCE after tenancy
# ═══════════════════════════════════════════════════════════════════════════
class Issue3300SendDueWireFrozenAfterTenancyOfflineTest(unittest.TestCase):
    def test_send_due_checks_tenancy_before_reading_adapter_wire(self):
        class _ExplodingWireAdapter:
            @property
            def wire(self):
                raise AssertionError("adapter.wire must not be read before assert_session_tenant()")

        for session_t in (None, TENANT_B):
            with self.subTest(session_tenant=session_t):
                conn = _ScriptedConn(lambda sql, _p, _s: (session_t,))
                with self.assertRaises(ValueError) as ctx:
                    ride_back.send_due(
                        conn,
                        tenant_id=TENANT_A,
                        adapter=_ExplodingWireAdapter(),
                        claimant="w-3300",
                        limit=5,
                    )
                msg = str(ctx.exception).lower()
                self.assertTrue("tenant" in msg or "session" in msg, msg)

    def test_send_due_rejects_non_exact_str_wire_after_tenancy_and_freezes_single_read(self):
        for bad_wire in (None, "", "   ", "\u200b", 123, _StrSub("fictional_sms")):
            with self.subTest(bad_wire=repr(bad_wire)):
                conn = _ScriptedConn(lambda sql, _p, _s: (TENANT_A,))
                with self.assertRaisesRegex(ValueError, "wire"):
                    ride_back.send_due(
                        conn,
                        tenant_id=TENANT_A,
                        adapter=SimpleNamespace(wire=bad_wire),
                        claimant="w-3300",
                        limit=5,
                    )

        # Flipping @property wire: read ONCE in send_due and frozen through _send_one -> _send_open!
        wire_reads = {"count": 0}

        class _FlippingWireAdapter:
            @property
            def wire(self):
                wire_reads["count"] += 1
                if wire_reads["count"] == 1:
                    return "fictional_sms_frozen"
                raise AssertionError("adapter.wire was read more than once!")

            def open_send(self, *, endpoint: str, body: str, client_ref: str):
                class _Handle:
                    def send(self):
                        return "SM-3300-ok"

                    def close(self):
                        pass

                return _Handle()

        ask = _make_ask(state="approved", window_ends_at=None)
        text, _ = _approved_text_and_hash(PLACE_A)
        bound_wires: list[object] = []

        def handler(sql, params, _state):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if "SELECT a.ask_id FROM spine.ride_back_asks a" in sql:
                return ("__rows__", [(ASK_A,)])
            if "SET state = 'sending'" in sql:
                return None
            if "RETURNING window_ends_at" in sql:
                bound_wires.append(params[2])
                return (WINDOW_END,)
            if sql.startswith("INSERT INTO spine.event_staging"):
                bound_wires.append(json.loads(params[2])["wire"])
                return None
            raise AssertionError(f"Unexpected SQL: {sql}")

        conn = _ScriptedConn(handler)
        with (
            mock.patch.object(ride_back, "_checked", return_value=(ask, text, PHONE_A)),
            mock.patch.object(ride_back, "_window_hours", return_value=72),
        ):
            out = ride_back.send_due(
                conn,
                tenant_id=TENANT_A,
                adapter=_FlippingWireAdapter(),
                claimant="w-3300",
                limit=5,
            )
        self.assertEqual(out, {"sent": 1})
        self.assertEqual(wire_reads["count"], 1)
        self.assertEqual(bound_wires, ["fictional_sms_frozen", "fictional_sms_frozen"])
        self.assertTrue(all(type(w) is str for w in bound_wires))


# ═══════════════════════════════════════════════════════════════════════════
# 8. Refs #3302 — Canonical exact-str UUIDs, forged UUIDs, HostileRepr, approve order
# ═══════════════════════════════════════════════════════════════════════════
class Issue3302CanonicalUuidAndTenancyOfflineTest(unittest.TestCase):
    def test_all_ride_back_and_verification_entrypoints_reject_forged_and_hostile_uuids(self):
        class _NoSql:
            def cursor(self):
                raise AssertionError("cursor must not open for invalid tenant_id")

            def transaction(self):
                raise AssertionError("transaction must not open for invalid tenant_id")

            def execute(self, *_a, **_kw):
                raise AssertionError("SQL must not run for invalid tenant_id")

        no_sql = _NoSql()
        adapter = SimpleNamespace(wire="fictional_sms")

        for label, bad in _bad_uuids(TENANT_A):
            with self.subTest(tenant_id=label):
                calls = (
                    ("rb.newest_ask", lambda b=bad: ride_back.newest_ask(no_sql, b, CARD_A)),
                    ("rb.askable", lambda b=bad: ride_back.askable(no_sql, b, CARD_A, at="approve")),
                    ("rb.receivable", lambda b=bad: ride_back.receivable(no_sql, b, ASK_A)),
                    ("rb._place_of", lambda b=bad: ride_back._place_of(no_sql, b, CARD_A)),
                    ("rb.words", lambda b=bad: ride_back.words(no_sql, tenant_id=b, card_id=CARD_A)),
                    ("rb.holds_rows", lambda b=bad: ride_back.holds_rows(no_sql, b, CARD_A)),
                    ("rb.attestation_refusal", lambda b=bad: ride_back.attestation_refusal(no_sql, b, CARD_A)),
                    ("rb.terminal_close_belt", lambda b=bad: ride_back.terminal_close_belt(no_sql, b, None)),
                    ("rb.closable", lambda b=bad: ride_back.closable(no_sql, b)),
                    ("rb.terminal_close_candidates", lambda b=bad: ride_back.terminal_close_candidates(no_sql, b)),
                    ("rb.approve", lambda b=bad: ride_back.approve(no_sql, tenant_id=b, card_id=CARD_A, approver_ref="dean-rivera", reason="ok")),
                    ("rb.send_due", lambda b=bad: ride_back.send_due(no_sql, tenant_id=b, adapter=adapter, claimant="w", limit=1)),
                    ("rb.housekeep", lambda b=bad: ride_back.housekeep(no_sql, tenant_id=b)),
                    ("rb.page", lambda b=bad: ride_back.page(no_sql, tenant_id=b, token=TOKEN_A)),
                    ("rb.answer", lambda b=bad: ride_back.answer(no_sql, tenant_id=b, token=TOKEN_A, word="no")),
                    ("vf.walk_facts", lambda b=bad: verification.walk_facts(no_sql, b, CARD_A)),
                    ("vf.leaf_and_class", lambda b=bad: verification.leaf_and_class(no_sql, b, CARD_A)),
                    ("vf.leaf_class_and_source", lambda b=bad: verification.leaf_class_and_source(no_sql, b, CARD_A)),
                    ("vf.stage_class_selection", lambda b=bad: verification.stage_class_selection(no_sql, b, CARD_A, {})),
                    ("vf.attest_verification", lambda b=bad: verification.attest_verification(no_sql, tenant_id=b, card_id=CARD_A, actor_ref="dean-rivera", reason_code=VALID_CODE, evidence=EVIDENCE)),
                )
                for fn_name, call in calls:
                    with self.assertRaises(ValueError, msg=f"{fn_name} did not raise ValueError for {label}"):
                        call()

    def test_ride_back_approve_validates_approver_ref_after_assert_session_tenant(self):
        for session_t, label in ((None, "unset"), (TENANT_B, "cross-tenant")):
            for bad_approver in ("", "   ", "\u200b", " dean-rivera", _StrSub("dean-rivera"), None, 123):
                with self.subTest(session=label, approver=repr(bad_approver)):
                    conn = _ScriptedConn(lambda sql, _p, _s: (session_t,))
                    with self.assertRaises(ValueError) as ctx:
                        ride_back.approve(
                            conn,
                            tenant_id=TENANT_A.upper(),
                            card_id=CARD_A,
                            approver_ref=bad_approver,
                            reason="Fictional: confirm fix held.",
                        )
                    msg = str(ctx.exception).lower()
                    self.assertTrue("tenant" in msg or "session" in msg, msg)
                    self.assertEqual(
                        [q for q, _, _ in conn.state["queries"]],
                        ["SELECT spine.current_tenant()"],
                    )

        # Canonical tenant_id (not raw UPPERCASE/32-hex/braced/uuid.UUID) bound to require_active_non_shield_operator
        for variant in (TENANT_A.upper(), TENANT_A.replace("-", ""), f"{{{TENANT_A}}}", uuid.UUID(TENANT_A)):
            with self.subTest(variant=repr(variant)):
                seen_t: list[object] = []

                def handler(sql, params, _state):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if sql.upper() == "SHOW TRANSACTION_ISOLATION":
                        return ("read committed",)
                    if "FROM spine.operators" in sql:
                        seen_t.append(params["t"])
                        return (True,)
                    if "LOCK TABLE spine.operator_roles" in sql:
                        return None
                    if "FROM spine.operator_roles" in sql:
                        return (True,)  # shield seat -> ShieldSeatRefused
                    raise AssertionError(f"Unexpected SQL: {sql}")

                conn = _ScriptedConn(handler)
                with self.assertRaises(ShieldSeatRefused):
                    ride_back.approve(
                        conn,
                        tenant_id=variant,
                        card_id=CARD_A,
                        approver_ref="shield-officer",
                        reason="Fictional.",
                    )
                self.assertEqual(seen_t, [TENANT_A])
                self.assertIs(type(seen_t[0]), str)

    def test_tenancy_enforced_across_all_readers_in_ride_back_and_verification(self):
        for session_t in (None, TENANT_B):
            with self.subTest(session_tenant=session_t):
                conn = _ScriptedConn(lambda sql, _p, _s: (session_t,))
                cur = conn.cursor()
                for name, fn in (
                    ("rb.newest_ask", lambda: ride_back.newest_ask(cur, TENANT_A, CARD_A)),
                    ("rb.receivable", lambda: ride_back.receivable(cur, TENANT_A, ASK_A)),
                    ("rb.holds_rows", lambda: ride_back.holds_rows(cur, TENANT_A, CARD_A)),
                    ("rb.attestation_refusal", lambda: ride_back.attestation_refusal(cur, TENANT_A, CARD_A)),
                    ("rb.housekeep", lambda: ride_back.housekeep(conn, tenant_id=TENANT_A)),
                    ("rb._place_of", lambda: ride_back._place_of(conn, TENANT_A, CARD_A)),
                    ("rb.words", lambda: ride_back.words(conn, tenant_id=TENANT_A, card_id=CARD_A)),
                    ("vf.walk_facts", lambda: verification.walk_facts(cur, TENANT_A, CARD_A)),
                    ("vf.leaf_and_class", lambda: verification.leaf_and_class(cur, TENANT_A, CARD_A)),
                    ("vf.leaf_class_and_source", lambda: verification.leaf_class_and_source(cur, TENANT_A, CARD_A)),
                    ("vf.stage_class_selection", lambda: verification.stage_class_selection(cur, TENANT_A, CARD_A, {})),
                ):
                    with self.assertRaises(ValueError, msg=f"{name} failed to enforce tenancy") as ctx:
                        fn()
                    msg = str(ctx.exception).lower()
                    self.assertTrue("tenant" in msg or "session" in msg, f"{name}: {msg}")


# ═══════════════════════════════════════════════════════════════════════════
# 9. Refs #3303 — _read_snapshot(conn) single REPEATABLE READ READ ONLY tx
# ═══════════════════════════════════════════════════════════════════════════
class Issue3303ReadSnapshotOfflineTest(unittest.TestCase):
    def test_page_and_words_wrap_idle_in_single_repeatable_read_only_tx_and_preserve_intrans(self):
        _, digest_a = _approved_text_and_hash(PLACE_A)

        def make_page_handler():
            def handler(sql, _params, _state):
                if sql.startswith("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"):
                    return None
                if sql == "SELECT spine.current_tenant()":
                    return (TENANT_A,)
                if "FROM spine.ride_back_asks a" in sql:
                    return (ASK_A, CARD_A, "access.entrance", TOKEN_A, digest_a)
                if "FROM spine.event_staging" in sql:
                    return (["entr-aspen-west"], [], "meridian-ridge-graph/v0")
                raise AssertionError(f"Unexpected SQL: {sql}")

            return handler

        # 1. Both autocommit=False and autocommit=True on IDLE open ONE tx and return to IDLE
        for ac in (False, True):
            with self.subTest(fn="page", autocommit=ac):
                conn = _ScriptedConn(
                    make_page_handler(), with_info=True, autocommit=ac, status=TransactionStatus.IDLE
                )
                with (
                    mock.patch.object(ride_back, "receivable", return_value=(True, None)),
                    mock.patch.object(ride_back, "_place", return_value=PLACE_A),
                ):
                    html_out = ride_back.page(conn, tenant_id=TENANT_A, token=TOKEN_A)
                self.assertIsNotNone(html_out)
                self.assertEqual(conn.state["tx_enters"], 1, "nested _place_of must reuse single snapshot tx")
                self.assertEqual(conn.state["tx_exits"], 1)
                self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)
                self.assertEqual(
                    conn.state["queries"][0][0],
                    "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY",
                )

            with self.subTest(fn="words", autocommit=ac):
                conn_w = _ScriptedConn(
                    make_page_handler(), with_info=True, autocommit=ac, status=TransactionStatus.IDLE
                )
                with mock.patch.object(ride_back, "_place", return_value=PLACE_A):
                    sms_out = ride_back.words(conn_w, tenant_id=TENANT_A, card_id=CARD_A)
                self.assertIn(PLACE_A, sms_out)
                self.assertEqual(conn_w.state["tx_enters"], 1)
                self.assertEqual(conn_w.state["tx_exits"], 1)
                self.assertIs(conn_w.info.transaction_status, TransactionStatus.IDLE)
                self.assertEqual(
                    conn_w.state["queries"][0][0],
                    "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY",
                )

        # 2. Caller-owned INTRANS joins without opening a transaction or SET TRANSACTION
        conn_in = _ScriptedConn(
            make_page_handler(), with_info=True, autocommit=False, status=TransactionStatus.INTRANS
        )
        with (
            mock.patch.object(ride_back, "receivable", return_value=(True, None)),
            mock.patch.object(ride_back, "_place", return_value=PLACE_A),
        ):
            self.assertIsNotNone(ride_back.page(conn_in, tenant_id=TENANT_A, token=TOKEN_A))
        self.assertEqual(conn_in.state["tx_enters"], 0)
        self.assertIs(conn_in.info.transaction_status, TransactionStatus.INTRANS)
        self.assertFalse(
            any("SET TRANSACTION" in q for q, _, _ in conn_in.state["queries"]),
            conn_in.state["queries"],
        )

    def test_read_snapshot_fails_closed_on_closed_broken_inerror_or_spoofed_status(self):
        class _BadConn:
            def __init__(self, *, closed=False, broken=False, info=None, autocommit=False):
                self.closed = closed
                self.broken = broken
                self.info = info
                self.autocommit = autocommit

            def cursor(self):
                raise AssertionError("cursor must not open")

            def transaction(self):
                raise AssertionError("transaction must not open")

        bad_cases = (
            ("closed_true", _BadConn(closed=True, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("broken_true", _BadConn(broken=True, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("info_none", _BadConn(info=None)),
            ("inerror", _BadConn(info=SimpleNamespace(transaction_status=TransactionStatus.INERROR))),
            ("active", _BadConn(info=SimpleNamespace(transaction_status=TransactionStatus.ACTIVE))),
            ("unknown", _BadConn(info=SimpleNamespace(transaction_status=TransactionStatus.UNKNOWN))),
            ("raw_int_idle", _BadConn(info=SimpleNamespace(transaction_status=0))),
            ("raw_int_intrans", _BadConn(info=SimpleNamespace(transaction_status=2))),
            ("hostile_autocommit", _BadConn(info=SimpleNamespace(transaction_status=TransactionStatus.IDLE), autocommit="yes")),
        )
        for label, bad_conn in bad_cases:
            with self.subTest(case=label):
                with self.assertRaises(RuntimeError):
                    ride_back.page(bad_conn, tenant_id=TENANT_A, token=TOKEN_A)
                with self.assertRaises(RuntimeError):
                    ride_back.words(bad_conn, tenant_id=TENANT_A, card_id=CARD_A)


# ═══════════════════════════════════════════════════════════════════════════
# 10. Standing AST `"human"` count invariant (`test_human_act_actor.py`)
# ═══════════════════════════════════════════════════════════════════════════
class HumanActorAstCountInvariantTest(unittest.TestCase):
    def test_ride_back_and_verification_preserve_exact_ast_human_counts(self):
        spine_dir = pathlib.Path(__file__).resolve().parents[1]
        for rel, expected in (("ride_back.py", 1), ("verification.py", 1)):
            tree = ast.parse((spine_dir / rel).read_text(encoding="utf-8"))
            count = sum(
                1 for node in ast.walk(tree)
                if isinstance(node, ast.Constant) and node.value == "human"
            )
            self.assertEqual(
                count,
                expected,
                f"{rel} AST 'human' constant count drifted: got {count}, expected {expected}",
            )


if __name__ == "__main__":
    unittest.main()
