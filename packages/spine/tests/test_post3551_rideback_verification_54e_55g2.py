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
from datetime import datetime, timedelta, timezone, tzinfo
from enum import IntEnum
from types import MappingProxyType, SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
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
    u.__setstate__({"int": bad_int})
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
        info = getattr(self, "info", None)
        if info is not None:
            prev_status = info.transaction_status
            info.transaction_status = TransactionStatus.INTRANS
        try:
            yield
        finally:
            self.state["tx_depth"] -= 1
            self.state["tx_exits"] += 1
            self.state["events"].append("tx_exit")
            info_exit = getattr(self, "info", None)
            if info_exit is not None and self.state["tx_depth"] == 0:
                info_exit.transaction_status = prev_status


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
            if sql.startswith("SELECT implicated_refs FROM spine.cards"):
                return (None,)
            if sql.startswith("SELECT EXISTS (SELECT 1 FROM spine.reports"):
                return (False,)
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

        # 4. Frozen 3-tuple FLOOR-TEST _MockBase still renders cleanly, while
        #    non-_MockBase connections returning 3-tuples fail closed (#3445).
        conn_floor_mock = mock.MagicMock()
        cur_floor_mock = conn_floor_mock.cursor.return_value.__enter__.return_value
        cur_floor_mock.fetchone.return_value = (ASK_A, CARD_A, "access.entrance")
        with (
            mock.patch.object(ride_back, "assert_session_tenant"),
            mock.patch.object(ride_back, "receivable", return_value=(True, None)),
            mock.patch.object(ride_back, "_place_of", return_value=PLACE_A),
        ):
            floor_html = ride_back.page(conn_floor_mock, tenant_id=TENANT_A, token=TOKEN_A)
        self.assertIsNotNone(floor_html)
        self.assertIn(f"formaction='/n/{TOKEN_A}/yes'", floor_html)

        conn_non_mock_3 = make_conn((ASK_A, CARD_A, "access.entrance"))
        with (
            mock.patch.object(ride_back, "receivable", return_value=(True, None)),
            mock.patch.object(ride_back, "_place_of", return_value=PLACE_A),
        ):
            self.assertIsNone(ride_back.page(conn_non_mock_3, tenant_id=TENANT_A, token=TOKEN_A))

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
            if sql.startswith("SELECT implicated_refs FROM spine.cards"):
                return (None,)
            if sql.startswith("SELECT EXISTS (SELECT 1 FROM spine.reports"):
                return (False,)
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
# 10. Round 2 Cure + #3662 Fold-In Regression Witnesses (Fail-First)
# ═══════════════════════════════════════════════════════════════════════════
class Round2CureAndIssue3662OfflineTest(unittest.TestCase):
    """Fail-first witnesses for Round 2 attacker findings #1-#8 and #3662."""

    def test_r2_f1_3300_validate_wire_rejects_control_bidi_surrogate_and_edge_whitespace(self):
        bad_wires = (
            ("newline", "fictional\nsms"),
            ("cr", "fictional\rsms"),
            ("nul", "fictional\x00sms"),
            ("tab", "fictional\tsms"),
            ("c1_nel", "fictional\x85sms"),
            ("line_sep", "fictional\u2028sms"),
            ("bidi_rlo", "fictional\u202esms"),
            ("lone_surrogate", "fictional\ud800sms"),
            ("leading_space", " fictional_sms"),
            ("trailing_space", "fictional_sms "),
            ("leading_nbsp", "\u00a0fictional_sms"),
            ("trailing_ideographic_space", "fictional_sms\u3000"),
            ("str_subclass", _StrSub("fictional_sms")),
        )
        for label, bad in bad_wires:
            with self.subTest(fn="send_due", case=label):
                conn = _ScriptedConn(lambda sql, _p, _s: (TENANT_A,))
                with self.assertRaisesRegex(ValueError, "wire"):
                    ride_back.send_due(
                        conn,
                        tenant_id=TENANT_A,
                        adapter=SimpleNamespace(wire=bad),
                        claimant="w-r2",
                        limit=5,
                    )
            with self.subTest(fn="_send_one", case=label):
                conn_no = _ScriptedConn(
                    lambda sql, _p, _s: (_ for _ in ()).throw(AssertionError(f"SQL ran: {sql}"))
                )
                with self.assertRaisesRegex(ValueError, "wire"):
                    ride_back._send_one(
                        conn_no,
                        TENANT_A,
                        ASK_A,
                        SimpleNamespace(wire="fictional_sms"),
                        "w-r2",
                        wire=bad,
                    )
            with self.subTest(fn="_send_open", case=label):
                conn_no = _ScriptedConn(
                    lambda sql, _p, _s: (_ for _ in ()).throw(AssertionError(f"SQL ran: {sql}"))
                )
                with self.assertRaisesRegex(ValueError, "wire"):
                    ride_back._send_open(
                        conn_no,
                        TENANT_A,
                        ASK_A,
                        SimpleNamespace(wire="fictional_sms"),
                        "w-r2",
                        SimpleNamespace(),
                        "text",
                        PHONE_A,
                        wire=bad,
                    )

    def test_r2_f2_3303_read_snapshot_single_read_leaf_mock_and_forged_status(self):
        # 1. Single-read on conn.info (zero hasattr+getattr TOCTOU)
        reads = {"info": 0}

        class _SingleReadInfoConn:
            closed = False
            broken = False
            autocommit = False

            @property
            def info(self):
                reads["info"] += 1
                if reads["info"] > 1:
                    raise AssertionError("conn.info read more than once (TOCTOU)")
                return SimpleNamespace(transaction_status=TransactionStatus.INTRANS)

        with ride_back._read_snapshot(_SingleReadInfoConn()):
            pass
        self.assertEqual(reads["info"], 1)

        # 2. Leaf-only _MockBase: m.info = None and explicit bad transaction_status fail closed!
        m_none = mock.MagicMock()
        m_none.info = None
        with self.assertRaises(RuntimeError):
            with ride_back._read_snapshot(m_none):
                pass

        for label, bad_tx in (
            ("mock_inerror", TransactionStatus.INERROR),
            ("mock_active", TransactionStatus.ACTIVE),
            ("mock_unknown", TransactionStatus.UNKNOWN),
            ("mock_none", None),
            ("mock_raw_int_2", 2),
            ("mock_bool_false", False),
        ):
            with self.subTest(case=label):
                m = mock.MagicMock()
                m.info.transaction_status = bad_tx
                with self.assertRaises(RuntimeError):
                    with ride_back._read_snapshot(m):
                        pass

        # Positive control: unconfigured MagicMock still yields cleanly (FLOOR-TEST compat)
        entered = {"ok": False}
        with ride_back._read_snapshot(mock.MagicMock()):
            entered["ok"] = True
        self.assertTrue(entered["ok"])

        # 3. Forged int.__new__(TransactionStatus, 2) raises RuntimeError("forged"), never AttributeError
        for raw_val in (0, 2, 99):
            with self.subTest(forged_val=raw_val):
                forged = int.__new__(TransactionStatus, raw_val)
                conn_f = SimpleNamespace(
                    closed=False,
                    broken=False,
                    autocommit=False,
                    info=SimpleNamespace(transaction_status=forged),
                )
                with self.assertRaisesRegex(RuntimeError, "forged"):
                    with ride_back._read_snapshot(conn_f):
                        pass

    def test_r2_f3_3446_post_lock_clock_and_window_ends_at_require_exact_tz_datetime(self):
        class _DatetimeSub(datetime):
            pass

        class _EvilAlwaysLt:
            def __gt__(self, _other: object) -> bool:
                return True

            def __lt__(self, _other: object) -> bool:
                return False

        _, digest_a = _approved_text_and_hash(PLACE_A)
        bad_clocks = (
            ("none_row", None),
            ("none_val", (None,)),
            ("naive_dt", (datetime(2026, 12, 19, 10, 0, 5),)),
            ("datetime_subclass", (_DatetimeSub(2026, 12, 19, 10, 0, 5, tzinfo=timezone.utc),)),
            ("str_val", ("2026-12-19T10:00:05Z",)),
        )

        # 1. approve() refuses invalid post-lock clock_timestamp() with RuntimeError and zero writes
        for label, clock_row in bad_clocks:
            with self.subTest(fn="approve", clock=label):
                def handler_ap(sql, _params, _state, row=clock_row):
                    upper = sql.upper()
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if upper == "SHOW TRANSACTION_ISOLATION":
                        return ("read committed",)
                    if "FROM SPINE.OPERATORS" in upper:
                        return (True,)
                    if "LOCK TABLE SPINE.OPERATOR_ROLES" in upper:
                        return None
                    if "FROM SPINE.OPERATOR_ROLES" in upper:
                        return (False,)
                    if sql.startswith("SELECT synthetic FROM spine.tenants"):
                        return (True,)
                    if sql.startswith("SELECT 1 FROM spine.cards"):
                        return (1,)
                    if sql.startswith("SELECT implicated_refs FROM spine.cards"):
                        return (None,)
                    if sql.startswith("SELECT EXISTS (SELECT 1 FROM spine.reports"):
                        return (False,)
                    if sql.startswith("SELECT report_id FROM spine.reports"):
                        return ("__rows__", [(REPORT_A,)]) if "FOR SHARE" in upper else (REPORT_A,)
                    if sql == "SELECT clock_timestamp()":
                        return row
                    raise AssertionError(f"Unexpected SQL: {sql}")

                conn = _ScriptedConn(handler_ap)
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
                    with self.assertRaises(RuntimeError):
                        ride_back.approve(
                            conn,
                            tenant_id=TENANT_A,
                            card_id=CARD_A,
                            approver_ref="dean-rivera",
                            reason="Fictional.",
                        )
                self.assertEqual(conn.state["writes"], [])

        # 2. answer() refuses invalid clock_timestamp() with RuntimeError and zero writes
        for label, clock_row in bad_clocks:
            with self.subTest(fn="answer_bad_clock", clock=label):
                ask = _make_ask(state="sent", window_ends_at=WINDOW_END)

                def handler_ans(sql, _params, _state, row=clock_row):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if "FROM spine.ride_back_asks a" in sql:
                        return (ASK_A, CARD_A, "access.entrance", TOKEN_A, digest_a)
                    if "SELECT rendering_hash FROM spine.approvals" in sql:
                        return (digest_a,)
                    if sql == "SELECT clock_timestamp()":
                        return row
                    raise AssertionError(f"Unexpected SQL: {sql}")

                conn = _ScriptedConn(handler_ans)
                with (
                    mock.patch.object(ride_back, "_lock", return_value=ask),
                    mock.patch.object(ride_back, "receivable", return_value=(True, None)),
                    mock.patch.object(ride_back, "_place_of", return_value=PLACE_A),
                    mock.patch.object(ride_back, "commit_action") as m_commit,
                ):
                    with self.assertRaises(RuntimeError):
                        ride_back.answer(conn, tenant_id=TENANT_A, token=TOKEN_A, word="unsure")
                self.assertEqual(conn.state["writes"], [])
                m_commit.assert_not_called()

        # 3. answer() refuses naive, subclass, and _EvilAlwaysLt window_ends_at -> returns False cleanly
        bad_windows = (
            ("naive_window", datetime(2026, 12, 22, 10, 0, 5)),
            ("subclass_window", _DatetimeSub(2026, 12, 22, 10, 0, 5, tzinfo=timezone.utc)),
            ("evil_always_lt", _EvilAlwaysLt()),
        )
        for label, bad_win in bad_windows:
            with self.subTest(fn="answer_bad_window", window=label):
                ask = _make_ask(state="sent", window_ends_at=bad_win)

                def handler_win(sql, _params, _state):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if "FROM spine.ride_back_asks a" in sql:
                        return (ASK_A, CARD_A, "access.entrance", TOKEN_A, digest_a)
                    if "SELECT rendering_hash FROM spine.approvals" in sql:
                        return (digest_a,)
                    if sql == "SELECT clock_timestamp()":
                        return (POST_LOCK,)
                    raise AssertionError(f"Unexpected SQL: {sql}")

                conn = _ScriptedConn(handler_win)
                with (
                    mock.patch.object(ride_back, "_lock", return_value=ask),
                    mock.patch.object(ride_back, "receivable", return_value=(True, None)),
                    mock.patch.object(ride_back, "_place_of", return_value=PLACE_A),
                    mock.patch.object(ride_back, "commit_action") as m_commit,
                ):
                    self.assertFalse(
                        ride_back.answer(conn, tenant_id=TENANT_A, token=TOKEN_A, word="unsure")
                    )
                self.assertEqual(conn.state["writes"], [])
                m_commit.assert_not_called()

    def test_r2_f4_3448_terminal_close_belt_checks_none_closed_broken_before_info(self):
        class _ExplodingInfoConn:
            def __init__(self, *, closed=False, broken=False):
                self.closed = closed
                self.broken = broken

            @property
            def info(self):
                raise AssertionError("conn.info must not be read when closed/broken")

            def cursor(self):
                raise AssertionError("cursor must not open")

        for label, bad_conn in (
            ("conn_none", None),
            ("closed_true", _ExplodingInfoConn(closed=True)),
            ("broken_true", _ExplodingInfoConn(broken=True)),
            ("closed_int_1", _ExplodingInfoConn(closed=1)),
            ("broken_str", _ExplodingInfoConn(broken="yes")),
            ("closed_none", _ExplodingInfoConn(closed=None)),
        ):
            with self.subTest(case=label):
                with self.assertRaisesRegex(
                    RuntimeError, "the ride-back terminal check requires the close transaction"
                ):
                    ride_back.terminal_close_belt(bad_conn, TENANT_A, None)

    def test_r2_f5_3450_conn_dead_detects_psycopg_errors_hostile_flags_none_info_and_inerror(self):
        # 1. OperationalError / InterfaceError propagate immediately even with closed=False, broken=False
        for exc_cls in (psycopg.OperationalError, psycopg.InterfaceError):
            with self.subTest(fn="_each", exc=exc_cls.__name__):
                calls = {"n": 0}

                class _Conn:
                    closed = False
                    broken = False

                    @contextmanager
                    def transaction(self):
                        calls["n"] += 1
                        raise exc_cls("link lost")
                        yield  # pragma: no cover

                report: dict = {}
                with self.assertRaises(exc_cls):
                    ride_back._each(_Conn(), TENANT_A, report, "lapse", [ASK_A, CARD_A], lambda *_: None)
                self.assertEqual(calls["n"], 1)
                self.assertEqual(report, {})

            with self.subTest(fn="send_due", exc=exc_cls.__name__):
                def handler(sql, _p, _s):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if "FROM spine.ride_back_asks a" in sql:
                        return ("__rows__", [(ASK_A,), (CARD_A,)])
                    raise AssertionError(f"Unexpected SQL: {sql}")

                conn = _ScriptedConn(handler)
                seen: list[str] = []

                def boom(_c, _t, aid, *_a, **_kw):
                    seen.append(aid)
                    raise exc_cls("tcp reset")

                with mock.patch.object(ride_back, "_send_one", side_effect=boom):
                    with self.assertRaises(exc_cls):
                        ride_back.send_due(
                            conn,
                            tenant_id=TENANT_A,
                            adapter=SimpleNamespace(wire="fictional_sms"),
                            claimant="w-r2",
                            limit=5,
                        )
                self.assertEqual(seen, [ASK_A])

            with self.subTest(fn="housekeep", exc=exc_cls.__name__):
                conn = _ScriptedConn(lambda sql, _p, _s: (TENANT_A,))
                with (
                    mock.patch.object(ride_back, "_not_sent", side_effect=exc_cls("backend dead")),
                    mock.patch.object(
                        ride_back, "_recover", side_effect=AssertionError("must not continue")
                    ),
                ):
                    with self.assertRaises(exc_cls):
                        ride_back.housekeep(conn, tenant_id=TENANT_A)

        # 2. _conn_dead direct checks: conn=None, hostile flags, info=None, INERROR, UNKNOWN, leaf mock
        self.assertTrue(ride_back._conn_dead(None))
        self.assertTrue(ride_back._conn_dead(SimpleNamespace(closed="yes", broken=False)))
        self.assertTrue(ride_back._conn_dead(SimpleNamespace(closed=False, broken=1)))
        self.assertTrue(ride_back._conn_dead(SimpleNamespace(closed=False, broken=False, info=None)))
        for bad_tx in (TransactionStatus.INERROR, TransactionStatus.UNKNOWN):
            with self.subTest(status=bad_tx.name):
                self.assertTrue(
                    ride_back._conn_dead(
                        SimpleNamespace(
                            closed=False,
                            broken=False,
                            info=SimpleNamespace(transaction_status=bad_tx),
                        )
                    )
                )
                m = mock.MagicMock()
                m.info.transaction_status = bad_tx
                self.assertTrue(ride_back._conn_dead(m))
        m_none = mock.MagicMock()
        m_none.info = None
        self.assertTrue(ride_back._conn_dead(m_none))
        # Positive control: unconfigured MagicMock + plain RuntimeError is NOT treated as dead conn
        self.assertFalse(ride_back._conn_dead(mock.MagicMock(), RuntimeError("per-ask error")))
        self.assertFalse(
            ride_back._conn_dead(
                SimpleNamespace(
                    closed=False,
                    broken=False,
                    info=SimpleNamespace(transaction_status=TransactionStatus.IDLE),
                ),
                RuntimeError("per-ask error"),
            )
        )

    def test_r2_f6_3302_approve_validates_card_id_strictly_after_tenancy_and_shield_seat(self):
        bad_cards = (
            ("malformed", "not-a-uuid"),
            ("cross_tenant_str", _CrossTenantStr(TENANT_B, TENANT_A)),
            ("hostile_repr", _HostileRepr()),
            ("forged_uuid", _forged_empty_uuid()),
        )

        # 1. Unset / wrong-tenant session fails tenancy BEFORE card_id validation
        for session_t in (None, TENANT_B):
            for label, bad_card in bad_cards:
                with self.subTest(mode="tenancy_first", session=session_t, card=label):
                    conn = _ScriptedConn(lambda sql, _p, _s: (session_t,))
                    with self.assertRaises(ValueError) as ctx:
                        ride_back.approve(
                            conn,
                            tenant_id=TENANT_A,
                            card_id=bad_card,
                            approver_ref="dean-rivera",
                            reason="Fictional.",
                        )
                    msg = str(ctx.exception).lower()
                    self.assertTrue("tenant" in msg or "session" in msg, msg)
                    self.assertEqual(
                        [q for q, _, _ in conn.state["queries"]],
                        ["SELECT spine.current_tenant()"],
                    )

        # 2. Shield-seat caller receives ShieldSeatRefused BEFORE card_id validation (Ruling 140)
        for label, bad_card in bad_cards:
            with self.subTest(mode="shield_seat_first", card=label):
                def handler_shield(sql, _p, _s):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if sql.upper() == "SHOW TRANSACTION_ISOLATION":
                        return ("read committed",)
                    if "FROM spine.operators" in sql:
                        return (True,)
                    if "LOCK TABLE spine.operator_roles" in sql:
                        return None
                    if "FROM spine.operator_roles" in sql:
                        return (True,)  # shield seat!
                    raise AssertionError(f"Unexpected SQL after shield check: {sql}")

                conn = _ScriptedConn(handler_shield)
                with self.assertRaises(ShieldSeatRefused):
                    ride_back.approve(
                        conn,
                        tenant_id=TENANT_A,
                        card_id=bad_card,
                        approver_ref="shield-officer",
                        reason="Fictional.",
                    )

        # 3. Active non-shield operator with bad card_id fails with ValueError before card/tenant/write SQL
        for label, bad_card in bad_cards:
            with self.subTest(mode="active_op_bad_card", card=label):
                def handler_ok_op(sql, _p, _s):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if sql.upper() == "SHOW TRANSACTION_ISOLATION":
                        return ("read committed",)
                    if "FROM spine.operators" in sql:
                        return (True,)
                    if "LOCK TABLE spine.operator_roles" in sql:
                        return None
                    if "FROM spine.operator_roles" in sql:
                        return (False,)
                    raise AssertionError(f"Card/tenant/write SQL must not run for bad card_id: {sql}")

                conn = _ScriptedConn(handler_ok_op)
                with self.assertRaises(ValueError):
                    ride_back.approve(
                        conn,
                        tenant_id=TENANT_A,
                        card_id=bad_card,
                        approver_ref="dean-rivera",
                        reason="Fictional.",
                    )
                self.assertEqual(conn.state["writes"], [])

    def test_r2_f7_3445_exact_hash_bytes_rejects_released_memoryview_and_subclasses(self):
        class _BytesSub(bytes):
            pass

        class _BytearraySub(bytearray):
            pass

        _, digest_a = _approved_text_and_hash(PLACE_A)

        def _released_mv() -> memoryview:
            mv = memoryview(bytearray(digest_a))
            mv.release()
            return mv

        bad_hashes = (
            ("released_memoryview", _released_mv),
            ("bytes_subclass", lambda: _BytesSub(digest_a)),
            ("bytearray_subclass", lambda: _BytearraySub(digest_a)),
            ("none", lambda: None),
            ("str", lambda: "not-bytes"),
        )

        # 1. _checked() withdraws with words_changed cleanly (never raises ValueError/TypeError)
        for label, make_hash in bad_hashes:
            with self.subTest(fn="_checked", raw=label):
                ask = _make_ask(state="approved", window_ends_at=None)
                ended: list[tuple] = []

                def handler_chk(sql, _p, _s, raw=make_hash()):
                    if "SELECT rendering_hash FROM spine.approvals" in sql:
                        return (raw,)
                    raise AssertionError(f"Unexpected SQL: {sql}")

                conn = _ScriptedConn(handler_chk)
                with conn.cursor() as cur:
                    with (
                        mock.patch.object(ride_back, "_lock", return_value=ask),
                        mock.patch.object(ride_back, "askable", return_value=(True, None)),
                        mock.patch.object(ride_back, "send_frozen", return_value=(False, False)),
                        mock.patch.object(ride_back, "_clock", return_value=(POST_LOCK, "UTC", None)),
                        mock.patch.object(ride_back, "_quiet", return_value=False),
                        mock.patch.object(ride_back, "words", return_value=_approved_text_and_hash()[0]),
                        mock.patch.object(
                            ride_back, "_end", side_effect=lambda _c, _t, aid, st, why: ended.append((aid, st, why))
                        ),
                    ):
                        outcome = ride_back._checked(conn, cur, TENANT_A, ASK_A)
                self.assertEqual(outcome, "withdrawn")
                self.assertEqual(ended, [(ASK_A, "withdrawn", "words_changed")])

        # 2. page() returns None cleanly
        for label, make_hash in bad_hashes:
            with self.subTest(fn="page", raw=label):
                raw = make_hash()

                def handler_pg(sql, _p, _s, h=raw):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if "FROM spine.ride_back_asks a" in sql:
                        return (ASK_A, CARD_A, "access.entrance", TOKEN_A, h)
                    raise AssertionError(f"Unexpected SQL: {sql}")

                conn = _ScriptedConn(handler_pg)
                with (
                    mock.patch.object(ride_back, "receivable", return_value=(True, None)),
                    mock.patch.object(ride_back, "_place_of", return_value=PLACE_A),
                ):
                    self.assertIsNone(ride_back.page(conn, tenant_id=TENANT_A, token=TOKEN_A))

        # 3. answer() returns False cleanly with zero writes
        for label, make_hash in bad_hashes:
            with self.subTest(fn="answer", raw=label):
                raw = make_hash()
                ask = _make_ask(state="sent", window_ends_at=WINDOW_END)

                def handler_ans(sql, _p, _s, h=raw):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if "FROM spine.ride_back_asks a" in sql:
                        return (ASK_A, CARD_A, "access.entrance", TOKEN_A, digest_a)
                    if "SELECT rendering_hash FROM spine.approvals" in sql:
                        return (h,)
                    raise AssertionError(f"Unexpected SQL: {sql}")

                conn = _ScriptedConn(handler_ans)
                with (
                    mock.patch.object(ride_back, "_lock", return_value=ask),
                    mock.patch.object(ride_back, "receivable", return_value=(True, None)),
                    mock.patch.object(ride_back, "_place_of", return_value=PLACE_A),
                    mock.patch.object(ride_back, "commit_action") as m_commit,
                ):
                    self.assertFalse(
                        ride_back.answer(conn, tenant_id=TENANT_A, token=TOKEN_A, word="yes")
                    )
                self.assertEqual(conn.state["writes"], [])
                m_commit.assert_not_called()

    def test_r2_f8_and_3662_askable_exact_str_reporter_and_safe_phase_error(self):
        # 1. HostileRepr for `at` raises ValueError with type name without invoking __repr__
        cur_p = _ScriptedConn(lambda sql, _p, _s: (TENANT_A,)).cursor()
        with self.assertRaises(ValueError) as ctx_hostile:
            ride_back.askable(cur_p, TENANT_A, CARD_A, at=_HostileRepr())
        self.assertEqual(str(ctx_hostile.exception), "no such phase (_HostileRepr)")

        # 2. Invalid string `at` raises ValueError without reflecting caller input (#3662)
        cur_s = _ScriptedConn(lambda sql, _p, _s: (TENANT_A,)).cursor()
        with self.assertRaises(ValueError) as ctx_str:
            ride_back.askable(cur_s, TENANT_A, CARD_A, at="SECRET-RAW-PHASE-3662")
        self.assertNotIn("SECRET-RAW-PHASE-3662", str(ctx_str.exception))

        # 3. Non-exact-str reporter in spine.reports -> (False, "not_an_sms_report")
        for label, bad_reporter in (
            ("str_subclass", _StrSub(PHONE_A)),
            ("int_reporter", 12345),
        ):
            with self.subTest(reporter=label):
                def handler_rep(sql, _p, _s, rep=bad_reporter):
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
                        return ("__rows__", [("default", "member_sms", rep, "true")])
                    raise AssertionError(f"Unexpected SQL: {sql}")

                cur_r = _ScriptedConn(handler_rep).cursor()
                with (
                    mock.patch.object(
                        ride_back,
                        "leaf_and_class",
                        return_value=("access.entrance", "ratified", ride_back.RIDE_BACK_CLASS),
                    ),
                    mock.patch.object(
                        ride_back,
                        "_the_one_person",
                        side_effect=AssertionError("must refuse before _the_one_person"),
                    ),
                ):
                    self.assertEqual(
                        ride_back.askable(cur_r, TENANT_A, CARD_A, at="approve"),
                        (False, "not_an_sms_report"),
                    )

    def test_3662_waiting_alarm_state_wraps_autocommit_false_idle_and_fails_closed(self):
        class _SpoofIdle:
            def __eq__(self, other: object) -> bool:
                return other == TransactionStatus.IDLE

        def _make_alarm_cursor(*, closed=False, broken=False, autocommit=False, info_val=None, has_info=True):
            events: list[str] = []

            class _AlarmConn:
                def __init__(self):
                    self.closed = closed
                    self.broken = broken
                    self.autocommit = autocommit
                    if has_info:
                        self.info = info_val

                @contextmanager
                def transaction(self):
                    events.append("tx_enter")
                    prev = self.info.transaction_status
                    self.info.transaction_status = TransactionStatus.INTRANS
                    try:
                        yield
                    finally:
                        self.info.transaction_status = prev
                        events.append("tx_exit")

            class _AlarmCur:
                def __init__(self, conn_obj):
                    self.connection = conn_obj
                    self._one = None

                def execute(self, sql, _params=()):
                    if "pg_try_advisory_xact_lock_shared" in sql:
                        events.append("lock_stmt")
                        self._one = (True,)
                    elif "FROM spine.intake_overflow" in sql:
                        events.append("overflow_stmt")
                        self._one = (True,)
                    else:
                        raise AssertionError(f"Unexpected SQL: {sql}")

                def fetchone(self):
                    return self._one

            conn_obj = _AlarmConn()
            return _AlarmCur(conn_obj), conn_obj, events

        # 1. Default autocommit=False + IDLE MUST wrap in conn.transaction() and return to IDLE!
        cur_f, conn_f, ev_f = _make_alarm_cursor(
            autocommit=False, info_val=SimpleNamespace(transaction_status=TransactionStatus.IDLE)
        )
        self.assertTrue(ride_back._waiting_alarm_state(cur_f, TENANT_A, CARD_A))
        self.assertEqual(ev_f, ["tx_enter", "lock_stmt", "overflow_stmt", "tx_exit"])
        self.assertIs(conn_f.info.transaction_status, TransactionStatus.IDLE)

        # 2. autocommit=True + IDLE wraps in conn.transaction() and returns to IDLE
        cur_t, conn_t, ev_t = _make_alarm_cursor(
            autocommit=True, info_val=SimpleNamespace(transaction_status=TransactionStatus.IDLE)
        )
        self.assertTrue(ride_back._waiting_alarm_state(cur_t, TENANT_A, CARD_A))
        self.assertEqual(ev_t, ["tx_enter", "lock_stmt", "overflow_stmt", "tx_exit"])
        self.assertIs(conn_t.info.transaction_status, TransactionStatus.IDLE)

        # 3. INTRANS preserves caller-owned transaction without nesting
        cur_in, _conn_in, ev_in = _make_alarm_cursor(
            autocommit=False, info_val=SimpleNamespace(transaction_status=TransactionStatus.INTRANS)
        )
        self.assertTrue(ride_back._waiting_alarm_state(cur_in, TENANT_A, CARD_A))
        self.assertEqual(ev_in, ["lock_stmt", "overflow_stmt"])

        # 4. Closed, broken, truthy autocommit, False/0/_SpoofIdle/forged/INERROR/UNKNOWN/info=None fail closed!
        bad_cases = (
            ("closed_true", dict(closed=True, autocommit=True, info_val=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("broken_true", dict(broken=True, autocommit=True, info_val=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("autocommit_1_tx_false", dict(autocommit=1, info_val=SimpleNamespace(transaction_status=False))),
            ("autocommit_yes_tx_0", dict(autocommit="yes", info_val=SimpleNamespace(transaction_status=0))),
            ("autocommit_1_idle", dict(autocommit=1, info_val=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("autocommit_0_idle", dict(autocommit=0, info_val=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("autocommit_yes_intrans", dict(autocommit="yes", info_val=SimpleNamespace(transaction_status=TransactionStatus.INTRANS))),
            ("autocommit_1_intrans", dict(autocommit=1, info_val=SimpleNamespace(transaction_status=TransactionStatus.INTRANS))),
            ("spoof_idle", dict(autocommit=True, info_val=SimpleNamespace(transaction_status=_SpoofIdle()))),
            ("forged_idle", dict(autocommit=True, info_val=SimpleNamespace(transaction_status=int.__new__(TransactionStatus, 0)))),
            ("inerror", dict(autocommit=False, info_val=SimpleNamespace(transaction_status=TransactionStatus.INERROR))),
            ("unknown", dict(autocommit=False, info_val=SimpleNamespace(transaction_status=TransactionStatus.UNKNOWN))),
            ("info_none", dict(autocommit=False, info_val=None)),
        )
        for label, kwargs in bad_cases:
            with self.subTest(case=label):
                cur_b, _conn_b, ev_b = _make_alarm_cursor(**kwargs)
                with self.assertRaises(RuntimeError):
                    ride_back._waiting_alarm_state(cur_b, TENANT_A, CARD_A)
                self.assertEqual(ev_b, [], f"{label} must not enter transaction or run SQL")

    def test_3662_module_seated_words_and_actor_dicts_are_frozen_and_seal_serializes(self):
        for name in ("QUESTIONS", "BUTTONS", "_ACTOR"):
            with self.subTest(global_name=name):
                obj = getattr(ride_back, name)
                self.assertIsInstance(obj, MappingProxyType)
                with self.assertRaises(TypeError):
                    obj["mutated"] = "poison"

        # Verify _seal_sent() still serializes frozen _ACTOR cleanly via json.dumps
        captured: list[dict] = []

        def handler_seal(sql, params, _s):
            if sql.startswith("INSERT INTO spine.event_staging"):
                captured.append(json.loads(params[2]))
                return None
            raise AssertionError(f"Unexpected SQL: {sql}")

        cur = _ScriptedConn(handler_seal).cursor()
        ride_back._seal_sent(
            cur,
            TENANT_A,
            _make_ask(state="sent"),
            window=WINDOW_END,
            wire="fictional_sms",
            outcome="dispatched",
        )
        self.assertEqual(len(captured), 1)
        self.assertEqual(captured[0]["_actor"], {"type": "system_job", "ref": "worker.ride_back"})

    def test_r2_p2_conn_dead_matches_snapshot_and_fliptz_normalizes_utc_once(self):
        # P2-1 (#3450): _conn_dead() treats ACTIVE, raw int, and forged IntEnum
        # identically to _read_snapshot() while keeping IDLE/INTRANS healthy.
        for label, tx, expected in (
            ("IDLE", TransactionStatus.IDLE, False),
            ("INTRANS", TransactionStatus.INTRANS, False),
            ("ACTIVE", TransactionStatus.ACTIVE, True),
            ("INERROR", TransactionStatus.INERROR, True),
            ("UNKNOWN", TransactionStatus.UNKNOWN, True),
            ("raw_int_3", 3, True),
            ("raw_int_0", 0, True),
            ("forged_3", int.__new__(TransactionStatus, 3), True),
            ("forged_0", int.__new__(TransactionStatus, 0), True),
        ):
            with self.subTest(conn_dead_tx=label):
                fake = SimpleNamespace(
                    closed=False,
                    broken=False,
                    info=SimpleNamespace(transaction_status=tx),
                )
                self.assertIs(ride_back._conn_dead(fake, ValueError("x")), expected)

        # P2-2 (#3446): single-read UTC normalization defeats flipping tzinfo.
        class _FlipTz(tzinfo):
            def __init__(self, first_offset: timedelta | None):
                self._calls = 0
                self._first = first_offset

            def utcoffset(self, dt):
                self._calls += 1
                return self._first if self._calls == 1 else None

            def dst(self, dt):
                return timedelta(0)

            def tzname(self, dt):
                return "FLIP"

        flip_tz = _FlipTz(timedelta(hours=2))
        flip_dt = datetime(2026, 12, 19, 12, 0, 5, tzinfo=flip_tz)
        norm = ride_back._as_utc_datetime(flip_dt)
        self.assertEqual(flip_tz._calls, 1)
        self.assertEqual(norm, datetime(2026, 12, 19, 10, 0, 5, tzinfo=timezone.utc))
        self.assertIs(norm.tzinfo, timezone.utc)
        self.assertIsInstance(norm < WINDOW_END, bool)
        self.assertIsNone(ride_back._as_utc_datetime(datetime(2026, 12, 19, 10, 0, 5)))
        self.assertIsNone(ride_back._as_utc_datetime(datetime(2026, 12, 19, 10, 0, 5, tzinfo=_FlipTz(None))))


# ═══════════════════════════════════════════════════════════════════════════
# 11. Side-Kick Round 1 Pre-Merge Attack Cures (5 Findings — Fail-First)
# ═══════════════════════════════════════════════════════════════════════════
class SideKickRound1CureOfflineTest(unittest.TestCase):
    """Fail-first witnesses for Side-Kick PR #3677 Round 1 findings #1-#5."""

    def test_sk_f1_mock_flag_rejected_on_non_mock_connection_across_all_three_guards(self):
        for flag_name in ("closed", "broken"):
            kwargs = {
                "closed": False,
                "broken": False,
                "autocommit": False,
                "info": SimpleNamespace(transaction_status=TransactionStatus.INTRANS),
            }
            kwargs[flag_name] = mock.MagicMock()
            non_mock_conn = SimpleNamespace(**kwargs)
            with self.subTest(flag=flag_name):
                with self.assertRaises(RuntimeError):
                    with ride_back._read_snapshot(non_mock_conn):
                        pass
                with self.assertRaises(RuntimeError):
                    ride_back.terminal_close_belt(non_mock_conn, TENANT_A, None)
                self.assertTrue(ride_back._conn_dead(non_mock_conn))

        # Direct _flag_is_bad defaults to allow_mock=False
        self.assertTrue(ride_back._flag_is_bad(mock.MagicMock()))
        self.assertFalse(ride_back._flag_is_bad(mock.MagicMock(), allow_mock=True))

        # Positive control: genuine MagicMock connection remains compatible
        m_conn = mock.MagicMock()
        entered = {"ok": False}
        with ride_back._read_snapshot(m_conn):
            entered["ok"] = True
        self.assertTrue(entered["ok"])
        self.assertFalse(ride_back._conn_dead(m_conn))

    def test_sk_f2_property_attribute_error_and_runtime_error_fail_closed_across_all_three_guards(self):
        for exc_cls in (AttributeError, RuntimeError):
            # 1. conn.closed / conn.broken / conn.info raising AttributeError or RuntimeError
            for prop_name in ("closed", "broken", "info"):
                with self.subTest(prop=prop_name, exc=exc_cls.__name__):
                    class _ExplodingConn:
                        closed = False
                        broken = False
                        autocommit = False
                        info = SimpleNamespace(transaction_status=TransactionStatus.INTRANS)

                    def _boom(_self, _exc=exc_cls):
                        raise _exc("SECRET_DEAD_LINK")

                    setattr(_ExplodingConn, prop_name, property(_boom))
                    bad_conn = _ExplodingConn()

                    with self.assertRaises(RuntimeError) as ctx_rs:
                        with ride_back._read_snapshot(bad_conn):
                            pass
                    self.assertNotIn("SECRET_DEAD_LINK", str(ctx_rs.exception))

                    with self.assertRaises(RuntimeError) as ctx_tcb:
                        ride_back.terminal_close_belt(bad_conn, TENANT_A, None)
                    self.assertNotIn("SECRET_DEAD_LINK", str(ctx_tcb.exception))

                    self.assertTrue(ride_back._conn_dead(bad_conn))

            # 2. info.transaction_status raising AttributeError or RuntimeError
            with self.subTest(prop="transaction_status", exc=exc_cls.__name__):
                class _ExplodingInfo:
                    @property
                    def transaction_status(self):
                        raise exc_cls("SECRET_TX_STATUS")

                bad_info_conn = SimpleNamespace(
                    closed=False,
                    broken=False,
                    autocommit=False,
                    info=_ExplodingInfo(),
                )
                with self.assertRaises(RuntimeError) as ctx_rs:
                    with ride_back._read_snapshot(bad_info_conn):
                        pass
                self.assertNotIn("SECRET_TX_STATUS", str(ctx_rs.exception))

                with self.assertRaises(RuntimeError) as ctx_tcb:
                    ride_back.terminal_close_belt(bad_info_conn, TENANT_A, None)
                self.assertNotIn("SECRET_TX_STATUS", str(ctx_tcb.exception))

                self.assertTrue(ride_back._conn_dead(bad_info_conn))

            # 3. conn.autocommit raising AttributeError or RuntimeError on BOTH IDLE and INTRANS
            for tx_st in (TransactionStatus.IDLE, TransactionStatus.INTRANS):
                with self.subTest(prop="autocommit", tx=tx_st.name, exc=exc_cls.__name__):
                    class _ExplodingAutocommitConn:
                        closed = False
                        broken = False
                        info = SimpleNamespace(transaction_status=tx_st)

                        @property
                        def autocommit(self):
                            raise exc_cls("SECRET_AUTOCOMMIT")

                    with self.assertRaises(RuntimeError) as ctx_ac:
                        with ride_back._read_snapshot(_ExplodingAutocommitConn()):
                            pass
                    self.assertNotIn("SECRET_AUTOCOMMIT", str(ctx_ac.exception))

        # Positive control: legitimate __getattr__ proxy (like _ParkingConn) delegates cleanly
        class _ProxyConn:
            def __init__(self, inner):
                self._inner = inner

            def __getattr__(self, name):
                return getattr(self._inner, name)

        inner_idle = _ScriptedConn(
            lambda sql, _p, _s: None,
            with_info=True,
            autocommit=False,
            status=TransactionStatus.IDLE,
        )
        proxy_idle = _ProxyConn(inner_idle)
        with ride_back._read_snapshot(proxy_idle):
            self.assertIs(proxy_idle.info.transaction_status, TransactionStatus.INTRANS)
        self.assertIs(proxy_idle.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(inner_idle.state["tx_enters"], 1)
        self.assertFalse(ride_back._conn_dead(proxy_idle))

        # Positive control: minimal offline stub without info yields cleanly
        minimal = SimpleNamespace(closed=False, broken=False)
        with ride_back._read_snapshot(minimal):
            pass
        self.assertFalse(ride_back._conn_dead(minimal))

    def test_sk_f3_waiting_alarm_state_fails_closed_on_explicit_none_or_raising_connection(self):
        class _NoSqlCursor:
            def execute(self, sql, _params=()):
                raise AssertionError(f"SQL must not run: {sql}")

        # 1. Explicit cur.connection = None -> RuntimeError, zero SQL
        cur_none = _NoSqlCursor()
        cur_none.connection = None
        with self.assertRaises(RuntimeError):
            ride_back._waiting_alarm_state(cur_none, TENANT_A, CARD_A)

        # 2. @property def connection raising AttributeError or RuntimeError -> RuntimeError, zero SQL
        for exc_cls in (AttributeError, RuntimeError):
            with self.subTest(exc=exc_cls.__name__):
                class _BadPropCur(_NoSqlCursor):
                    @property
                    def connection(self):
                        raise exc_cls("SECRET_CURSOR_CONN")

                with self.assertRaises(RuntimeError) as ctx:
                    ride_back._waiting_alarm_state(_BadPropCur(), TENANT_A, CARD_A)
                self.assertNotIn("SECRET_CURSOR_CONN", str(ctx.exception))

        # 3. Positive control: cursor with NO connection attribute runs _an_alarm_waits cleanly
        class _BareCur:
            def __init__(self):
                self._one = None
                self.seen: list[str] = []

            def execute(self, sql, _params=()):
                self.seen.append(sql)
                if "pg_try_advisory_xact_lock_shared" in sql:
                    self._one = (True,)
                elif "FROM spine.intake_overflow" in sql:
                    self._one = (False,)
                else:
                    raise AssertionError(f"Unexpected SQL: {sql}")

            def fetchone(self):
                return self._one

        bare = _BareCur()
        self.assertIs(ride_back._waiting_alarm_state(bare, TENANT_A, CARD_A), False)
        self.assertEqual(len(bare.seen), 2)

        # 4. Positive control: __getattr__ cursor wrapper delegates .connection and wraps IDLE
        class _ProxyCur:
            def __init__(self, inner):
                self._inner = inner

            def __getattr__(self, name):
                return getattr(self._inner, name)

        inner_conn = _ScriptedConn(
            lambda sql, _p, _s: (True,) if "pg_try_advisory_xact_lock_shared" in sql else (False,),
            with_info=True,
            autocommit=False,
            status=TransactionStatus.IDLE,
        )
        proxy_cur = _ProxyCur(inner_conn.cursor())
        self.assertIs(ride_back._waiting_alarm_state(proxy_cur, TENANT_A, CARD_A), False)
        self.assertEqual(inner_conn.state["tx_enters"], 1)
        self.assertIs(inner_conn.info.transaction_status, TransactionStatus.IDLE)

    def test_sk_f4_page_3tuple_fallback_refused_on_non_mock_connections(self):
        # Non-_MockBase connection returning a 3-tuple MUST fail closed (None),
        # never skipping #3445 rendering_hash verification!
        def handler_3tuple(sql, _p, _s):
            if sql.startswith("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"):
                return None
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if "FROM spine.ride_back_asks a" in sql:
                return (ASK_A, CARD_A, "access.entrance")
            raise AssertionError(f"Unexpected SQL: {sql}")

        for with_info in (False, True):
            with self.subTest(with_info=with_info):
                conn = _ScriptedConn(
                    handler_3tuple,
                    with_info=with_info,
                    autocommit=False,
                    status=TransactionStatus.IDLE,
                )
                with (
                    mock.patch.object(ride_back, "receivable", return_value=(True, None)),
                    mock.patch.object(ride_back, "_place_of", return_value=PLACE_A),
                ):
                    self.assertIsNone(ride_back.page(conn, tenant_id=TENANT_A, token=TOKEN_A))

        # Positive control: _MockBase (MagicMock) returning 3-tuple still works for FLOOR-TESTs
        m_conn = mock.MagicMock()
        m_conn.cursor.return_value.__enter__.return_value.fetchone.return_value = (
            ASK_A,
            CARD_A,
            "access.entrance",
        )
        with (
            mock.patch.object(ride_back, "assert_session_tenant"),
            mock.patch.object(ride_back, "receivable", return_value=(True, None)),
            mock.patch.object(ride_back, "_place_of", return_value=PLACE_A),
        ):
            rendered = ride_back.page(m_conn, tenant_id=TENANT_A, token=TOKEN_A)
        self.assertIsNotNone(rendered)
        self.assertIn(f"formaction='/n/{TOKEN_A}/yes'", rendered)

    def test_sk_f5_as_utc_datetime_catches_arbitrary_utcoffset_exceptions(self):
        _, digest_a = _approved_text_and_hash(PLACE_A)
        for exc_cls in (RuntimeError, KeyError, ZeroDivisionError):
            class _RaisingTz(tzinfo):
                def utcoffset(self, _dt, _exc=exc_cls):
                    raise _exc("boom")

                def dst(self, _dt):
                    return timedelta(0)

                def tzname(self, _dt):
                    return "BOOM"

            bad_dt = datetime(2026, 12, 19, 10, 0, 5, tzinfo=_RaisingTz())
            with self.subTest(exc=exc_cls.__name__):
                self.assertIsNone(ride_back._as_utc_datetime(bad_dt))
                self.assertFalse(ride_back._is_tz_datetime(bad_dt))

                # answer() with raising tzinfo on window_ends_at fails closed (False, zero writes)
                ask = _make_ask(state="sent", window_ends_at=bad_dt)

                def handler_ans(sql, _p, _s):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if "FROM spine.ride_back_asks a" in sql:
                        return (ASK_A, CARD_A, "access.entrance", TOKEN_A, digest_a)
                    if "SELECT rendering_hash FROM spine.approvals" in sql:
                        return (digest_a,)
                    if sql == "SELECT clock_timestamp()":
                        return (POST_LOCK,)
                    raise AssertionError(f"Unexpected SQL: {sql}")

                conn = _ScriptedConn(handler_ans)
                with (
                    mock.patch.object(ride_back, "_lock", return_value=ask),
                    mock.patch.object(ride_back, "receivable", return_value=(True, None)),
                    mock.patch.object(ride_back, "_place_of", return_value=PLACE_A),
                    mock.patch.object(ride_back, "commit_action") as m_commit,
                ):
                    self.assertFalse(
                        ride_back.answer(conn, tenant_id=TENANT_A, token=TOKEN_A, word="unsure")
                    )
                self.assertEqual(conn.state["writes"], [])
                m_commit.assert_not_called()

    def test_sk_delta_custom_descriptor_and_dunder_attribute_errors_fail_closed(self):
        class _RaisingDescriptor:
            def __get__(self, _obj, _owner=None):
                raise AttributeError("SECRET_DESC")

        class _NoSqlCursor:
            def execute(self, sql, _params=()):
                raise AssertionError(f"SQL must not run: {sql}")

        # 1. Non-property descriptor whose __get__(None, cls) ALSO raises AttributeError
        for attr_name in ("closed", "broken", "info"):
            with self.subTest(kind="descriptor", attr=attr_name):
                class _DescConn:
                    closed = False
                    broken = False
                    autocommit = False
                    info = SimpleNamespace(transaction_status=TransactionStatus.INTRANS)

                setattr(_DescConn, attr_name, _RaisingDescriptor())
                bad_conn = _DescConn()

                with self.assertRaises(RuntimeError) as ctx_rs:
                    with ride_back._read_snapshot(bad_conn):
                        pass
                self.assertNotIn("SECRET_DESC", str(ctx_rs.exception))

                with self.assertRaises(RuntimeError) as ctx_tcb:
                    ride_back.terminal_close_belt(bad_conn, TENANT_A, None)
                self.assertNotIn("SECRET_DESC", str(ctx_tcb.exception))

                self.assertTrue(ride_back._conn_dead(bad_conn))

        with self.subTest(kind="descriptor", attr="transaction_status"):
            class _DescInfo:
                transaction_status = _RaisingDescriptor()

            bad_info_conn = SimpleNamespace(
                closed=False,
                broken=False,
                autocommit=False,
                info=_DescInfo(),
            )
            with self.assertRaises(RuntimeError) as ctx_rs:
                with ride_back._read_snapshot(bad_info_conn):
                    pass
            self.assertIn("could not be read", str(ctx_rs.exception))
            self.assertNotIn("SECRET_DESC", str(ctx_rs.exception))

            with self.assertRaises(RuntimeError) as ctx_tcb:
                ride_back.terminal_close_belt(bad_info_conn, TENANT_A, None)
            self.assertNotIn("SECRET_DESC", str(ctx_tcb.exception))

            self.assertTrue(ride_back._conn_dead(bad_info_conn))

        for tx_st in (TransactionStatus.IDLE, TransactionStatus.INTRANS):
            with self.subTest(kind="descriptor", attr="autocommit", tx=tx_st.name):
                class _DescAcConn:
                    closed = False
                    broken = False
                    info = SimpleNamespace(transaction_status=tx_st)
                    autocommit = _RaisingDescriptor()

                with self.assertRaises(RuntimeError) as ctx_ac:
                    with ride_back._read_snapshot(_DescAcConn()):
                        pass
                self.assertIn("could not be read", str(ctx_ac.exception))
                self.assertNotIn("SECRET_DESC", str(ctx_ac.exception))

        with self.subTest(kind="descriptor", attr="connection"):
            class _DescCur(_NoSqlCursor):
                connection = _RaisingDescriptor()

            with self.assertRaises(RuntimeError) as ctx_cur:
                ride_back._waiting_alarm_state(_DescCur(), TENANT_A, CARD_A)
            self.assertIn("could not be read", str(ctx_cur.exception))
            self.assertNotIn("SECRET_DESC", str(ctx_cur.exception))

        # 2. Custom __getattr__ and __getattribute__ raising AttributeError
        for hook in ("__getattr__", "__getattribute__"):
            for attr_name in ("closed", "broken", "info"):
                with self.subTest(kind=hook, attr=attr_name):
                    def _make_conn(_hook=hook, _target=attr_name):
                        base_vals = {
                            "closed": False,
                            "broken": False,
                            "autocommit": False,
                            "info": SimpleNamespace(transaction_status=TransactionStatus.INTRANS),
                        }
                        if _hook == "__getattr__":
                            class _HookConn:
                                def __getattr__(self, name):
                                    if name == _target:
                                        raise AttributeError("SECRET_HOOK")
                                    return base_vals[name]

                            return _HookConn()

                        class _GaConn:
                            def __getattribute__(self, name):
                                if name == _target:
                                    raise AttributeError("SECRET_HOOK")
                                return base_vals[name]

                        return _GaConn()

                    bad_conn = _make_conn()
                    with self.assertRaises(RuntimeError) as ctx_rs:
                        with ride_back._read_snapshot(bad_conn):
                            pass
                    self.assertNotIn("SECRET_HOOK", str(ctx_rs.exception))

                    with self.assertRaises(RuntimeError) as ctx_tcb:
                        ride_back.terminal_close_belt(bad_conn, TENANT_A, None)
                    self.assertNotIn("SECRET_HOOK", str(ctx_tcb.exception))

                    self.assertTrue(ride_back._conn_dead(bad_conn))

            with self.subTest(kind=hook, attr="transaction_status"):
                if hook == "__getattr__":
                    class _HookInfo:
                        def __getattr__(self, name):
                            if name == "transaction_status":
                                raise AttributeError("SECRET_HOOK")
                            raise AttributeError(name)
                else:
                    class _HookInfo:
                        def __getattribute__(self, name):
                            if name == "transaction_status":
                                raise AttributeError("SECRET_HOOK")
                            return object.__getattribute__(self, name)

                bad_info_conn = SimpleNamespace(
                    closed=False,
                    broken=False,
                    autocommit=False,
                    info=_HookInfo(),
                )
                with self.assertRaises(RuntimeError) as ctx_rs:
                    with ride_back._read_snapshot(bad_info_conn):
                        pass
                self.assertIn("could not be read", str(ctx_rs.exception))
                self.assertNotIn("SECRET_HOOK", str(ctx_rs.exception))

                with self.assertRaises(RuntimeError) as ctx_tcb:
                    ride_back.terminal_close_belt(bad_info_conn, TENANT_A, None)
                self.assertNotIn("SECRET_HOOK", str(ctx_tcb.exception))

                self.assertTrue(ride_back._conn_dead(bad_info_conn))

            for tx_st in (TransactionStatus.IDLE, TransactionStatus.INTRANS):
                with self.subTest(kind=hook, attr="autocommit", tx=tx_st.name):
                    if hook == "__getattr__":
                        class _HookAcConn:
                            closed = False
                            broken = False
                            info = SimpleNamespace(transaction_status=tx_st)

                            def __getattr__(self, name):
                                if name == "autocommit":
                                    raise AttributeError("SECRET_HOOK")
                                raise AttributeError(name)
                    else:
                        class _HookAcConn:
                            closed = False
                            broken = False
                            info = SimpleNamespace(transaction_status=tx_st)

                            def __getattribute__(self, name):
                                if name == "autocommit":
                                    raise AttributeError("SECRET_HOOK")
                                return object.__getattribute__(self, name)

                    with self.assertRaises(RuntimeError) as ctx_ac:
                        with ride_back._read_snapshot(_HookAcConn()):
                            pass
                    self.assertIn("could not be read", str(ctx_ac.exception))
                    self.assertNotIn("SECRET_HOOK", str(ctx_ac.exception))

            with self.subTest(kind=hook, attr="connection"):
                if hook == "__getattr__":
                    class _HookCur(_NoSqlCursor):
                        def __getattr__(self, name):
                            if name == "connection":
                                raise AttributeError("SECRET_HOOK")
                            raise AttributeError(name)
                else:
                    class _HookCur(_NoSqlCursor):
                        def __getattribute__(self, name):
                            if name == "connection":
                                raise AttributeError("SECRET_HOOK")
                            return object.__getattribute__(self, name)

                with self.assertRaises(RuntimeError) as ctx_cur:
                    ride_back._waiting_alarm_state(_HookCur(), TENANT_A, CARD_A)
                self.assertIn("could not be read", str(ctx_cur.exception))
                self.assertNotIn("SECRET_HOOK", str(ctx_cur.exception))

    def test_sk_delta_unset_slots_member_descriptor_fails_closed(self):
        class _NoSqlCursor:
            def execute(self, sql, _params=()):
                raise AssertionError(f"SQL must not run: {sql}")

        # Unset __slots__ raise C-level AttributeError (tb.tb_next.tb_next is None),
        # exercising every _type_* fallback directly.
        with self.subTest(slot="closed"):
            class _UnsetClosedConn:
                __slots__ = ("closed", "broken", "autocommit", "info")

                def __init__(self):
                    self.broken = False
                    self.autocommit = False
                    self.info = SimpleNamespace(transaction_status=TransactionStatus.INTRANS)

            bad = _UnsetClosedConn()
            with self.assertRaises(RuntimeError) as ctx_rs:
                with ride_back._read_snapshot(bad):
                    pass
            self.assertIn("closed or broken", str(ctx_rs.exception))
            with self.assertRaises(RuntimeError):
                ride_back.terminal_close_belt(bad, TENANT_A, None)
            self.assertTrue(ride_back._conn_dead(bad))

        with self.subTest(slot="broken"):
            class _UnsetBrokenConn:
                __slots__ = ("closed", "broken", "autocommit", "info")

                def __init__(self):
                    self.closed = False
                    self.autocommit = False
                    self.info = SimpleNamespace(transaction_status=TransactionStatus.INTRANS)

            bad = _UnsetBrokenConn()
            with self.assertRaises(RuntimeError) as ctx_rs:
                with ride_back._read_snapshot(bad):
                    pass
            self.assertIn("closed or broken", str(ctx_rs.exception))
            with self.assertRaises(RuntimeError):
                ride_back.terminal_close_belt(bad, TENANT_A, None)
            self.assertTrue(ride_back._conn_dead(bad))

        with self.subTest(slot="info"):
            class _UnsetInfoConn:
                __slots__ = ("closed", "broken", "autocommit", "info")

                def __init__(self):
                    self.closed = False
                    self.broken = False
                    self.autocommit = False

            bad = _UnsetInfoConn()
            with self.assertRaises(RuntimeError) as ctx_rs:
                with ride_back._read_snapshot(bad):
                    pass
            self.assertIn("could not be read", str(ctx_rs.exception))
            with self.assertRaises(RuntimeError):
                ride_back.terminal_close_belt(bad, TENANT_A, None)
            self.assertTrue(ride_back._conn_dead(bad))

        with self.subTest(slot="transaction_status"):
            class _UnsetTxInfo:
                __slots__ = ("transaction_status",)

            bad = SimpleNamespace(
                closed=False,
                broken=False,
                autocommit=False,
                info=_UnsetTxInfo(),
            )
            with self.assertRaises(RuntimeError) as ctx_rs:
                with ride_back._read_snapshot(bad):
                    pass
            self.assertIn("could not be read", str(ctx_rs.exception))
            with self.assertRaises(RuntimeError):
                ride_back.terminal_close_belt(bad, TENANT_A, None)
            self.assertTrue(ride_back._conn_dead(bad))

        for tx_st in (TransactionStatus.IDLE, TransactionStatus.INTRANS):
            with self.subTest(slot="autocommit", tx=tx_st.name):
                class _UnsetAcConn:
                    __slots__ = ("closed", "broken", "autocommit", "info")

                    def __init__(self, _st=tx_st):
                        self.closed = False
                        self.broken = False
                        self.info = SimpleNamespace(transaction_status=_st)

                with self.assertRaises(RuntimeError) as ctx_ac:
                    with ride_back._read_snapshot(_UnsetAcConn()):
                        pass
                self.assertIn("could not be read", str(ctx_ac.exception))

        with self.subTest(slot="connection"):
            class _UnsetConnCur(_NoSqlCursor):
                __slots__ = ("connection",)

            with self.assertRaises(RuntimeError) as ctx_cur:
                ride_back._waiting_alarm_state(_UnsetConnCur(), TENANT_A, CARD_A)
            self.assertIn("could not be read", str(ctx_cur.exception))


# ═══════════════════════════════════════════════════════════════════════════
# 12. Standing AST `"human"` count invariant (`test_human_act_actor.py`)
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
