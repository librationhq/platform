"""Regression witnesses for [P1] #2582 (PR 1/2 — Python half):

1. Cross-card `report_id` and `approval_id` binding in `packages/spine/ride_back.py`:
   - `_checked()` must bind BOTH `spine.approvals` and `spine.reports` queries
     with `AND card_id = %s` matching the ask's `card_id`, withdrawing any
     cross-card ask before opening the SMS wire.
   - `receivable()`, `_LIVE_TOKEN`, and `_withdraw()` must also enforce that
     both `a.approval_id` and `a.report_id` belong to `a.card_id`, so a live
     cross-card ask cannot render a page, accept an answer, seal
     `reporter-of:<other_report>` onto another card's chain, or stay live.
2. Strict canonical UUID validation & HTML escaping in `page()` / `answer()`:
   - Non-`str`, blank, non-UUID, whitespace/newline/NUL, lone-surrogate,
     non-ASCII, braced `{...}`, uppercase, compact 32-hex, `urn:uuid:`, and
     HTML-injection tokens must be rejected BEFORE any SQL query — returning
     `None` from `page()` and `False` from `answer()` without raising
     `InvalidTextRepresentation` or injecting raw input into `formaction`.
   - `_LIVE_TOKEN` selects `a.page_token::text` and `page()` renders
     `html.escape(canonical_db_token, quote=True)` from the DB row's canonical
     token (never raw caller input), while preserving compatibility with the
     frozen 3-column FLOOR-TEST mock.

Contains both:
- `RideBack2582OfflineTest`: zero-DB unit witnesses (run directly without PG18).
- `RideBack2582PgTest`: live PG18 (`spine_app` + `FORCE ROW LEVEL SECURITY`)
  witnesses using `db_util.start_db()`.

All fixtures use fictional data only (`@example.edu`, `555-01xx`, fixed UTC
clocks).
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import unittest
import uuid
from contextlib import contextmanager, nullcontext
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import ride_back  # noqa: E402
from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.route.apply import route_card  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402


TENANT = "00000000-0000-4000-8000-000000000001"
CARD_A = "00000000-0000-4000-8000-000000000011"
CARD_B = "00000000-0000-4000-8000-000000000012"
REPORT_A = "00000000-0000-4000-8000-000000000021"
REPORT_B = "00000000-0000-4000-8000-000000000022"
APPROVAL_A = "00000000-0000-4000-8000-000000000031"
APPROVAL_B = "00000000-0000-4000-8000-000000000032"
ASK_ID = "00000000-0000-4000-8000-000000000041"
TOKEN_A = "00000000-0000-4000-8000-00000000005a"
TOKEN_DB = "00000000-0000-4000-8000-00000000005b"
PHONE_A = "+12015550191"
PHONE_B = "+12015550192"
PHONE_C = "+12015550193"
PHONE_D = "+12015550194"
PHONE_E = "+12015550195"
PLACE = "Aspen Hall west entrance"
NOW = datetime(2026, 8, 4, 15, 0, tzinfo=timezone.utc)
MIRROR_AT = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
GRAPH_RELEASE = "meridian-ridge-graph/v0"
T1 = db_util.TENANT


class _SneakyStr(str):
    """A `str` subclass that must be rejected by strict `type(token) is str`."""


def _bad_tokens(live_token: str) -> list[tuple[str, object]]:
    """Adversarial non-UUID and PostgreSQL-accepted non-canonical tokens."""
    hex_idx = next(
        (i for i, ch in enumerate(live_token) if "a" <= ch <= "f"),
        None,
    )
    if hex_idx is None:
        raise ValueError(
            "live_token must contain at least one lowercase hex letter [a-f] "
            "so uppercase/mixed_case cases are deterministic"
        )
    mixed_case = (
        live_token[:hex_idx]
        + live_token[hex_idx].upper()
        + live_token[hex_idx + 1:]
    )
    cases: list[tuple[str, object]] = [
        ("none", None),
        ("int", 12345),
        ("bytes", live_token.encode("ascii")),
        ("uuid_obj", uuid.UUID(live_token)),
        ("list", [live_token]),
        ("dict", {"token": live_token}),
        ("str_subclass", _SneakyStr(live_token)),
        ("empty", ""),
        ("spaces", "   "),
        ("non_uuid", "not-a-uuid"),
        ("bad_hex", "00000000-0000-4000-8000-00000000005g"),
        ("leading_space", f" {live_token}"),
        ("trailing_space", f"{live_token} "),
        ("trailing_newline", f"{live_token}\n"),
        ("trailing_crlf", f"{live_token}\r\n"),
        ("leading_tab", f"\t{live_token}"),
        ("nul_byte", f"{live_token}\x00"),
        ("braced", f"{{{live_token}}}"),
        ("uppercase", live_token.upper()),
        ("mixed_case", mixed_case),
        ("compact_32_hex", live_token.replace("-", "")),
        ("urn_uuid", f"urn:uuid:{live_token}"),
        ("attr_injection", f"{live_token}' onclick='alert(1)"),
        ("braced_injection", f"{{{live_token}}}' autofocus onfocus='alert(1)"),
        ("script_tag", "<script>alert(1)</script>"),
        ("lone_surrogate", "\ud800"),
        ("token_with_surrogate", f"{live_token[:-1]}\ud800"),
        ("fullwidth_digit", "\uff10" + live_token[1:]),
    ]
    for label, bad in cases:
        if type(bad) is str and bad == live_token:
            raise AssertionError(
                f"_bad_tokens({label!r}) produced live_token unchanged"
            )
    return cases


class _CapturingSmsAdapter:
    """Minimal fictional SMS seam matching `provider.opened`."""

    wire = "fictional_sms_2582"

    def __init__(self):
        self.sent: list[dict] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        self.sent.append(
            {"endpoint": endpoint, "body": body, "client_ref": client_ref}
        )
        return f"SM-fictional-{len(self.sent)}"


class _CrossCardFakeStore:
    """In-memory SQL cursor enforcing real `WHERE` filters for `_checked()`."""

    def __init__(self, *, ask: dict, approvals: dict, reports: dict):
        self.ask = dict(ask)
        self.approvals = dict(approvals)  # approval_id -> (card_id, rendering_hash)
        self.reports = dict(reports)      # report_id -> (card_id, reporter_ref)
        self.rows: list[tuple] = []
        self.ended: list[tuple[str, str]] = []
        self.queries: list[tuple[str, tuple]] = []

    def cursor(self):
        return nullcontext(self)

    @contextmanager
    def transaction(self):
        yield

    def execute(self, sql: str, params=()):
        self.rows = []
        compact = " ".join(sql.split())
        self.queries.append((compact, tuple(params)))

        if compact.startswith("SELECT rendering_hash FROM spine.approvals WHERE "):
            has_card = "card_id = %s" in compact
            if has_card:
                # Expect (tenant_id, card_id, approval_id) or (tenant_id, approval_id, card_id)
                where_part = compact.split("WHERE ", 1)[1]
                card_pos = where_part.index("card_id = %s")
                appr_pos = where_part.index("approval_id = %s")
                if card_pos < appr_pos:
                    _t, card_id, approval_id = params
                else:
                    _t, approval_id, card_id = params
                rec = self.approvals.get(approval_id)
                if rec is not None and rec[0] == card_id:
                    self.rows = [(rec[1],)]
            else:
                _t, approval_id = params
                rec = self.approvals.get(approval_id)
                if rec is not None:
                    self.rows = [(rec[1],)]
            return

        if compact.startswith("SELECT reporter_ref FROM spine.reports WHERE "):
            has_card = "card_id = %s" in compact
            if has_card:
                where_part = compact.split("WHERE ", 1)[1]
                card_pos = where_part.index("card_id = %s")
                rep_pos = where_part.index("report_id = %s")
                if card_pos < rep_pos:
                    _t, card_id, report_id = params
                else:
                    _t, report_id, card_id = params
                rec = self.reports.get(report_id)
                if rec is not None and rec[0] == card_id:
                    self.rows = [(rec[1],)]
            else:
                _t, report_id = params
                rec = self.reports.get(report_id)
                if rec is not None:
                    self.rows = [(rec[1],)]
            return

        if compact.startswith("UPDATE spine.ride_back_asks SET state = %s, why = %s"):
            state, why, _t, _ask_id = params
            self.ask["state"] = state
            self.ask["why"] = why
            self.ended.append((state, why))
            return

        if compact.startswith("UPDATE spine.ride_back_asks SET state = 'sending'"):
            self.ask["state"] = "sending"
            return

        if compact.startswith("UPDATE spine.ride_back_asks SET state = %s, provider_ref = %s"):
            self.ask["state"] = params[0]
            self.rows = [(NOW + timedelta(hours=72),)]
            return

        raise AssertionError(f"unexpected SQL in _CrossCardFakeStore: {compact}")

    def fetchone(self):
        return self.rows[0] if self.rows else None


class _NoSqlAllowedConn:
    """Connection/cursor double that fails immediately if ANY SQL is executed."""

    def cursor(self):
        return nullcontext(self)

    @contextmanager
    def transaction(self):
        raise AssertionError("transaction must not be opened for invalid token")
        yield  # pragma: no cover

    def execute(self, sql, params=()):
        raise AssertionError(
            f"SQL must not execute for invalid token; ran: {sql!r} with {params!r}"
        )


class RideBack2582OfflineTest(unittest.TestCase):
    """Zero-DB unit tests proving every claim of [P1] #2582 (PR 1/2)."""

    def _run_checked(self, *, ask_card: str, ask_report: str, ask_approval: str):
        text = ride_back.SMS.replace("{place}", PLACE)
        digest = ride_back._hash(text)
        ask = {
            "ask_id": ASK_ID,
            "card_id": ask_card,
            "report_id": ask_report,
            "approval_id": ask_approval,
            "leaf": "access.entrance",
            "state": "approved",
            "answer": None,
            "why": None,
            "created_at": NOW,
            "window_ends_at": None,
            "wire": None,
            "page_token": TOKEN_A,
        }
        store = _CrossCardFakeStore(
            ask=ask,
            approvals={
                APPROVAL_A: (CARD_A, digest),
                APPROVAL_B: (CARD_B, digest),  # matching words hash, WRONG card!
            },
            reports={
                REPORT_A: (CARD_A, PHONE_A),
                REPORT_B: (CARD_B, PHONE_B),
            },
        )
        with (
            mock.patch.object(ride_back, "_lock", return_value=store.ask),
            mock.patch.object(ride_back, "askable", return_value=(True, None)),
            mock.patch.object(ride_back, "send_frozen", return_value=[]),
            mock.patch.object(ride_back, "_clock", return_value=(NOW, None, None)),
            mock.patch.object(ride_back, "_quiet", return_value=False),
            mock.patch.object(ride_back, "_place_of", return_value=PLACE),
        ):
            outcome = ride_back._checked(store, store, TENANT, ASK_ID)
        return outcome, store

    def test_checked_refuses_cross_card_approval_id(self):
        outcome, store = self._run_checked(
            ask_card=CARD_A, ask_report=REPORT_A, ask_approval=APPROVAL_B
        )
        self.assertEqual(outcome, "withdrawn")
        self.assertEqual(store.ask["state"], "withdrawn")
        self.assertEqual(store.ask["why"], "approval_card_mismatch")
        # Must never even query spine.reports once approval binding fails.
        self.assertFalse(
            any("FROM spine.reports" in q for q, _p in store.queries),
            "cross-card approval must be rejected before reading reports",
        )

    def test_checked_refuses_cross_card_report_id(self):
        outcome, store = self._run_checked(
            ask_card=CARD_A, ask_report=REPORT_B, ask_approval=APPROVAL_A
        )
        self.assertEqual(outcome, "withdrawn")
        self.assertEqual(store.ask["state"], "withdrawn")
        self.assertEqual(store.ask["why"], "report_card_mismatch")

    def test_checked_refuses_cross_card_report_and_approval_and_never_opens_wire(self):
        text = ride_back.SMS.replace("{place}", PLACE)
        digest = ride_back._hash(text)
        ask = {
            "ask_id": ASK_ID,
            "card_id": CARD_A,
            "report_id": REPORT_B,
            "approval_id": APPROVAL_B,
            "leaf": "access.entrance",
            "state": "approved",
            "answer": None,
            "why": None,
            "created_at": NOW,
            "window_ends_at": None,
            "wire": None,
            "page_token": TOKEN_A,
        }
        store = _CrossCardFakeStore(
            ask=ask,
            approvals={APPROVAL_A: (CARD_A, digest), APPROVAL_B: (CARD_B, digest)},
            reports={REPORT_A: (CARD_A, PHONE_A), REPORT_B: (CARD_B, PHONE_B)},
        )
        adapter = _CapturingSmsAdapter()
        with (
            mock.patch.object(ride_back, "_lock", return_value=store.ask),
            mock.patch.object(ride_back, "askable", return_value=(True, None)),
            mock.patch.object(ride_back, "send_frozen", return_value=[]),
            mock.patch.object(ride_back, "_clock", return_value=(NOW, None, None)),
            mock.patch.object(ride_back, "_quiet", return_value=False),
            mock.patch.object(ride_back, "_place_of", return_value=PLACE),
            mock.patch.object(ride_back, "_window_hours", return_value=72),
            mock.patch.object(ride_back, "_seal_sent"),
        ):
            outcome = ride_back._send_one(
                store, TENANT, ASK_ID, adapter, "fictional-worker"
            )
        self.assertEqual(outcome, "withdrawn")
        self.assertEqual(adapter.sent, [])

    def test_checked_allows_lawful_same_card_ask(self):
        outcome, store = self._run_checked(
            ask_card=CARD_A, ask_report=REPORT_A, ask_approval=APPROVAL_A
        )
        self.assertIsInstance(outcome, tuple)
        ask, text, endpoint = outcome
        self.assertEqual(ask["ask_id"], ASK_ID)
        self.assertEqual(endpoint, PHONE_A)
        self.assertIn(PLACE, text)
        self.assertEqual(store.ended, [])

    def test_receivable_and_live_token_enforce_card_id_bindings(self):
        # Verify _LIVE_TOKEN selects a.page_token::text and checks both bindings.
        self.assertIn("a.page_token::text", ride_back._LIVE_TOKEN)
        self.assertIn("spine.approvals", ride_back._LIVE_TOKEN)
        self.assertIn("spine.reports", ride_back._LIVE_TOKEN)

        cur = mock.MagicMock()
        cur.fetchone.side_effect = [(TENANT,), (True, True, True, False, False, True)]
        self.assertEqual(
            ride_back.receivable(cur, TENANT, ASK_ID),
            (False, "approval_card_mismatch"),
        )
        sql_sent = cur.execute.call_args_list[-1][0][0]
        self.assertIn("spine.approvals", sql_sent)
        self.assertIn("ap.card_id = a.card_id", sql_sent)
        self.assertIn("ar.card_id = a.card_id", sql_sent)

        cur.fetchone.side_effect = [(TENANT,), (True, True, True, False, True, False)]
        self.assertEqual(
            ride_back.receivable(cur, TENANT, ASK_ID),
            (False, "report_card_mismatch"),
        )

        cur.fetchone.side_effect = [(TENANT,), (True, True, True, False, True, True)]
        self.assertEqual(ride_back.receivable(cur, TENANT, ASK_ID), (True, None))

    def test_withdraw_pass_4a_refuses_approved_cross_card_asks(self):
        base_ask = {
            "ask_id": ASK_ID,
            "card_id": CARD_A,
            "report_id": REPORT_A,
            "approval_id": APPROVAL_A,
            "leaf": "access.entrance",
            "state": "approved",
            "answer": None,
            "why": None,
            "created_at": NOW,
            "window_ends_at": None,
            "wire": None,
            "page_token": TOKEN_A,
        }
        cases = (
            ("bad_approval", (False, True), "approval_card_mismatch", {"withdrawn": 1}),
            ("bad_report", (True, False), "report_card_mismatch", {"withdrawn": 1}),
            ("both_bound", (True, True), None, {}),
        )
        for label, binding_row, expected_why, expected_report in cases:
            with self.subTest(case=label):
                conn = mock.MagicMock()
                cur = conn.cursor.return_value.__enter__.return_value
                cur.fetchone.return_value = binding_row
                ended = []
                report = {}
                with (
                    mock.patch.object(ride_back, "_asks_in", return_value=[ASK_ID]),
                    mock.patch.object(ride_back, "_lock", return_value=dict(base_ask)),
                    mock.patch.object(ride_back, "askable", return_value=(True, None)),
                    mock.patch.object(
                        ride_back,
                        "_end",
                        side_effect=lambda _c, _t, aid, st, why: ended.append((aid, st, why)),
                    ),
                ):
                    ride_back._withdraw(conn, TENANT, report)
                self.assertEqual(report, expected_report)
                if expected_why is None:
                    self.assertEqual(ended, [])
                else:
                    self.assertEqual(ended, [(ASK_ID, "withdrawn", expected_why)])

    def test_page_rejects_invalid_and_non_canonical_tokens_before_sql(self):
        conn = _NoSqlAllowedConn()
        for live in (TOKEN_A, "00000000-0000-4000-8000-00000000ab59"):
            for label, bad in _bad_tokens(live):
                with self.subTest(live=live, case=label):
                    self.assertIsNone(
                        ride_back.page(conn, tenant_id=TENANT, token=bad)
                    )

    def test_bad_tokens_is_deterministic_even_when_uuid_ends_with_digit(self):
        digit_ending = "00000000-0000-4000-8000-00000000ab59"
        cases = dict(_bad_tokens(digit_ending))
        self.assertEqual(
            cases["mixed_case"], "00000000-0000-4000-8000-00000000Ab59"
        )
        self.assertNotEqual(cases["mixed_case"], digit_ending)
        self.assertNotEqual(cases["mixed_case"], cases["uppercase"])
        with self.assertRaises(ValueError):
            _bad_tokens("00000000-0000-4000-8000-000000000059")

    def test_answer_rejects_invalid_and_non_canonical_tokens_before_sql(self):
        conn = _NoSqlAllowedConn()
        for label, bad in _bad_tokens(TOKEN_A):
            for word in ("yes", "no", "unsure"):
                with self.subTest(case=label, word=word):
                    self.assertFalse(
                        ride_back.answer(
                            conn, tenant_id=TENANT, token=bad, word=word
                        )
                    )
        # Non-str / unhashable `word` must also return False cleanly before SQL.
        for bad_word in (None, 1, [], {}, "maybe"):
            with self.subTest(bad_word=repr(bad_word)):
                self.assertFalse(
                    ride_back.answer(
                        conn, tenant_id=TENANT, token=TOKEN_A, word=bad_word
                    )
                )

    def test_page_renders_escaped_canonical_db_token_and_refuses_corrupt_db_token(self):
        conn = mock.MagicMock()
        cur = conn.cursor.return_value.__enter__.return_value
        digest = ride_back._hash(ride_back.SMS.replace("{place}", PLACE))
        with (
            mock.patch.object(ride_back, "assert_session_tenant"),
            mock.patch.object(ride_back, "receivable", return_value=(True, None)),
            mock.patch.object(ride_back, "_place_of", return_value=PLACE),
        ):
            # 1. DB returns canonical 5-tuple with TOKEN_DB != caller TOKEN_A:
            #    HTML must render TOKEN_DB (from DB's a.page_token::text), never caller TOKEN_A.
            cur.fetchone.return_value = (ASK_ID, CARD_A, "access.entrance", TOKEN_DB, digest)
            html_out = ride_back.page(conn, tenant_id=TENANT, token=TOKEN_A)
            self.assertIsNotNone(html_out)
            for word in ("yes", "no", "unsure"):
                self.assertIn(f"formaction='/n/{TOKEN_DB}/{word}'", html_out)
                self.assertNotIn(TOKEN_A, html_out)

            # 2. Corrupt/non-canonical DB token fails closed (None), never injected into HTML.
            for bad_db in (
                f"{TOKEN_DB}' onclick='alert(1)",
                f"{{{TOKEN_DB}}}",
                TOKEN_DB.upper(),
                "",
            ):
                with self.subTest(bad_db=bad_db):
                    cur.fetchone.return_value = (
                        ASK_ID, CARD_A, "access.entrance", bad_db, digest
                    )
                    self.assertIsNone(
                        ride_back.page(conn, tenant_id=TENANT, token=TOKEN_A)
                    )

            # 3. Frozen FLOOR-TEST 3-tuple mock still renders canonical validated token.
            cur.fetchone.return_value = (ASK_ID, CARD_A, "access.entrance")
            legacy_out = ride_back.page(conn, tenant_id=TENANT, token=TOKEN_A)
            self.assertIsNotNone(legacy_out)
            for word in ("yes", "no", "unsure"):
                self.assertIn(f"formaction='/n/{TOKEN_A}/{word}'", legacy_out)


def _app_conn(tenant_id: str | None = T1):
    """Open an autocommit connection running as non-superuser `spine_app`."""
    dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
    conn = psycopg.connect(dsn, autocommit=True)
    if tenant_id is not None:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
            )
    return conn


class RideBack2582PgTest(unittest.TestCase):
    """Live PG18 (`spine_app` + `FORCE ROW LEVEL SECURITY`) witnesses for #2582."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.env_patch = mock.patch.dict(
            os.environ,
            {
                "SPINE_DATABASE_URL": db_util.DSN,
                "SPINE_TENANT_ID": T1,
                "SPINE_SESSION_SECRET": "fictional-2582-session-secret",
            },
        )
        cls.env_patch.start()
        cls.client = TestClient(app_mod.app)
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT timezone FROM spine.tenants WHERE tenant_id = %s", (T1,)
            )
            cls._orig_tz = cur.fetchone()[0]
            cur.execute(
                "SELECT value FROM spine.send_policy "
                "WHERE policy_key = 'quiet_hours'"
            )
            cls._orig_quiet = cur.fetchone()[0]
            # Place quiet_hours strictly away from DB `now()` in UTC so sends
            # never stall on quiet_hours regardless of host clock.
            cur.execute("SELECT now() AT TIME ZONE 'UTC'")
            db_now = cur.fetchone()[0]
            q_start = (db_now + timedelta(hours=3)).strftime("%H:%M")
            q_end = (db_now + timedelta(hours=4)).strftime("%H:%M")
            cur.execute(
                "UPDATE spine.tenants SET timezone = 'UTC' "
                "WHERE tenant_id = %s",
                (T1,),
            )
            cur.execute(
                "UPDATE spine.send_policy SET value = %s "
                "WHERE policy_key = 'quiet_hours'",
                (json.dumps({"start": q_start, "end": q_end}),),
            )

    @classmethod
    def tearDownClass(cls):
        try:
            with cls.su_conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.tenants SET timezone = %s "
                    "WHERE tenant_id = %s",
                    (cls._orig_tz, T1),
                )
                cur.execute(
                    "UPDATE spine.send_policy SET value = %s "
                    "WHERE policy_key = 'quiet_hours'",
                    (json.dumps(cls._orig_quiet),),
                )
        finally:
            cls.su_conn.close()
            cls.env_patch.stop()
            db_util.stop_db()

    def _seed_ride_back_card(self, conn, *, phone: str) -> tuple[str, str]:
        """Seed one askable SMS ride-back card; returns `(card_id, report_id)`."""
        member_ref = f"rb-2582-{uuid.uuid4().hex[:8]}"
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
                "'west entrance opener stuck', %s, 'normal', %s) "
                "RETURNING report_id::text",
                (T1, card_id, phone, json.dumps({"endpoint_matched": True}), NOW),
            )
            report_id = cur.fetchone()[0]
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
                            "ratification_reason": "fictional 2582 verification fixture",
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
        # Fixture setup only: 0160 forbids non-superuser shortcut jumps across resolve/protect.
        with self.su_conn.cursor() as su_cur:
            su_cur.execute(
                "UPDATE spine.cards SET base = 'active', resolve = 'work_done', "
                "protect = 'protect_complete' WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )
        return card_id, report_id

    def _insert_approval(self, conn, *, card_id: str, text: str) -> str:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                "reason, rendering_hash, artifact) VALUES (%s, %s, %s, %s, %s, %s) "
                "RETURNING approval_id::text",
                (
                    T1,
                    card_id,
                    "dean-rivera",
                    "fictional 2582 approval",
                    ride_back._hash(text),
                    json.dumps({"ride_back": {"fixture": "2582"}}),
                ),
            )
            return cur.fetchone()[0]

    def test_pg_checked_and_send_due_refuse_cross_card_approval_and_report(self):
        with _app_conn() as conn:
            card_a, report_a = self._seed_ride_back_card(conn, phone=PHONE_A)
            card_b, report_b = self._seed_ride_back_card(conn, phone=PHONE_B)
            words_a = ride_back.words(conn, tenant_id=T1, card_id=card_a)
            approval_a1 = self._insert_approval(conn, card_id=card_a, text=words_a)
            approval_a2 = self._insert_approval(conn, card_id=card_a, text=words_a)
            # Same rendering_hash as card_a, but belongs to card_b!
            approval_b = self._insert_approval(conn, card_id=card_b, text=words_a)

            # 1. Cross-card approval_id on card_a -> withdrawn, zero SMS sent.
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.ride_back_asks (tenant_id, card_id, "
                    "report_id, approval_id, leaf, channel, state) VALUES "
                    "(%s, %s, %s, %s, 'access.entrance', 'sms', 'approved') "
                    "RETURNING ask_id::text",
                    (T1, card_a, report_a, approval_b),
                )
                ask_bad_appr = cur.fetchone()[0]
            adapter1 = _CapturingSmsAdapter()
            out1 = ride_back.send_due(
                conn, tenant_id=T1, adapter=adapter1, claimant="w-2582", limit=10
            )
            self.assertEqual(adapter1.sent, [])
            self.assertGreaterEqual(out1.get("withdrawn", 0), 1)
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT state, why FROM spine.ride_back_asks "
                    "WHERE tenant_id = %s AND ask_id = %s",
                    (T1, ask_bad_appr),
                )
                self.assertEqual(
                    cur.fetchone(), ("withdrawn", "approval_card_mismatch")
                )

            # 2. Cross-card report_id on card_a -> withdrawn, zero SMS sent to PHONE_B.
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.ride_back_asks (tenant_id, card_id, "
                    "report_id, approval_id, leaf, channel, state) VALUES "
                    "(%s, %s, %s, %s, 'access.entrance', 'sms', 'approved') "
                    "RETURNING ask_id::text",
                    (T1, card_a, report_b, approval_a1),
                )
                ask_bad_rep = cur.fetchone()[0]
            adapter2 = _CapturingSmsAdapter()
            out2 = ride_back.send_due(
                conn, tenant_id=T1, adapter=adapter2, claimant="w-2582", limit=10
            )
            self.assertEqual(adapter2.sent, [])
            self.assertGreaterEqual(out2.get("withdrawn", 0), 1)
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT state, why FROM spine.ride_back_asks "
                    "WHERE tenant_id = %s AND ask_id = %s",
                    (T1, ask_bad_rep),
                )
                self.assertEqual(
                    cur.fetchone(), ("withdrawn", "report_card_mismatch")
                )

            # 3. Lawful same-card ask on card_a -> sent to PHONE_A.
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.ride_back_asks (tenant_id, card_id, "
                    "report_id, approval_id, leaf, channel, state) VALUES "
                    "(%s, %s, %s, %s, 'access.entrance', 'sms', 'approved') "
                    "RETURNING ask_id::text",
                    (T1, card_a, report_a, approval_a2),
                )
                ask_good = cur.fetchone()[0]
            adapter3 = _CapturingSmsAdapter()
            out3 = ride_back.send_due(
                conn, tenant_id=T1, adapter=adapter3, claimant="w-2582", limit=10
            )
            self.assertGreaterEqual(out3.get("sent", 0), 1)
            sent_for_good = [
                m for m in adapter3.sent if m["client_ref"] == ask_good
            ]
            self.assertEqual(len(sent_for_good), 1)
            self.assertEqual(sent_for_good[0]["endpoint"], PHONE_A)

    def test_pg_page_answer_and_housekeep_refuse_live_cross_card_asks(self):
        with _app_conn() as conn:
            card_a, report_a = self._seed_ride_back_card(conn, phone=PHONE_C)
            card_b, report_b = self._seed_ride_back_card(conn, phone=PHONE_D)
            words_a = ride_back.words(conn, tenant_id=T1, card_id=card_a)
            approval_a = self._insert_approval(conn, card_id=card_a, text=words_a)
            approval_b = self._insert_approval(conn, card_id=card_b, text=words_a)

            cases = (
                ("cross_report", report_b, approval_a, "report_card_mismatch"),
                ("cross_approval", report_a, approval_b, "approval_card_mismatch"),
            )
            for label, rep_id, appr_id, expected_why in cases:
                with self.subTest(case=label):
                    with conn.cursor() as cur:
                        cur.execute(
                            "INSERT INTO spine.ride_back_asks (tenant_id, card_id, "
                            "report_id, approval_id, leaf, channel, state, wire, "
                            "window_ends_at) VALUES (%s, %s, %s, %s, "
                            "'access.entrance', 'sms', 'sent', 'fictional_sms_2582', "
                            "now() + interval '72 hours') "
                            "RETURNING ask_id::text, page_token::text",
                            (T1, card_a, rep_id, appr_id),
                        )
                        ask_id, page_token = cur.fetchone()
                    self.assertIsNone(
                        ride_back.page(conn, tenant_id=T1, token=page_token)
                    )
                    for word in ("yes", "no", "unsure"):
                        self.assertFalse(
                            ride_back.answer(
                                conn, tenant_id=T1, token=page_token, word=word
                            )
                        )
                    # Card A must remain untouched with zero verification seals.
                    with conn.cursor() as cur:
                        cur.execute(
                            "SELECT base, resolve FROM spine.cards "
                            "WHERE tenant_id = %s AND card_id = %s",
                            (T1, card_a),
                        )
                        self.assertEqual(cur.fetchone(), ("active", "work_done"))
                        cur.execute(
                            "SELECT count(*) FROM spine.event_staging "
                            "WHERE tenant_id = %s AND card_id = %s "
                            "AND literal IN ('verification.confirmed', 'verification.negative')",
                            (T1, card_a),
                        )
                        self.assertEqual(cur.fetchone()[0], 0)
                    # Housekeeping pass 4b withdraws the malformed live ask.
                    ride_back.housekeep(conn, tenant_id=T1)
                    with conn.cursor() as cur:
                        cur.execute(
                            "SELECT state, why FROM spine.ride_back_asks "
                            "WHERE tenant_id = %s AND ask_id = %s",
                            (T1, ask_id),
                        )
                        self.assertEqual(cur.fetchone(), ("withdrawn", expected_why))

    def test_pg_page_and_answer_strict_token_validation_and_canonical_html(self):
        with _app_conn() as conn:
            card_a, report_a = self._seed_ride_back_card(conn, phone=PHONE_E)
            words_a = ride_back.words(conn, tenant_id=T1, card_id=card_a)
            approval_a = self._insert_approval(conn, card_id=card_a, text=words_a)
            # Deterministic [a-f] presence (plus 80 random bits for uniqueness)
            # so uppercase and mixed_case mutations are 100% deterministic.
            seeded_token = (
                f"{uuid.uuid4().hex[:8]}-ab12-4c3d-8e5f-{uuid.uuid4().hex[:12]}"
            )
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.ride_back_asks (tenant_id, card_id, "
                    "report_id, approval_id, leaf, channel, page_token, state, "
                    "wire, window_ends_at) VALUES (%s, %s, %s, %s, "
                    "'access.entrance', 'sms', %s, 'sent', 'fictional_sms_2582', "
                    "now() + interval '72 hours') RETURNING page_token::text",
                    (T1, card_a, report_a, approval_a, seeded_token),
                )
                live_token = cur.fetchone()[0]
            self.assertEqual(live_token, seeded_token)
            self.assertTrue(any("a" <= ch <= "f" for ch in live_token))

            # Every non-UUID and PostgreSQL-accepted non-canonical representation
            # of the LIVE token must return None / False without raising.
            for label, bad in _bad_tokens(live_token):
                with self.subTest(case=label):
                    self.assertIsNone(
                        ride_back.page(conn, tenant_id=T1, token=bad)
                    )
                    self.assertFalse(
                        ride_back.answer(
                            conn, tenant_id=T1, token=bad, word="yes"
                        )
                    )

            # Exact canonical lowercase UUID renders escaped canonical DB token.
            rendered = ride_back.page(conn, tenant_id=T1, token=live_token)
            self.assertIsNotNone(rendered)
            for word in ("yes", "no", "unsure"):
                self.assertIn(f"formaction='/n/{live_token}/{word}'", rendered)

            # HTTP GET /n/{live_token} renders the same canonical formaction.
            resp_get = self.client.get(f"/n/{live_token}")
            self.assertEqual(resp_get.status_code, 200)
            self.assertIn(f"formaction='/n/{live_token}/yes'", resp_get.text)

            # Unsure and then Yes succeed on the lawful canonical token.
            self.assertTrue(
                ride_back.answer(
                    conn, tenant_id=T1, token=live_token, word="unsure"
                )
            )
            resp_post = self.client.post(f"/n/{live_token}/yes")
            self.assertEqual(resp_post.status_code, 200)
            self.assertIn(ride_back.THANKS, resp_post.text)


if __name__ == "__main__":
    unittest.main()
