"""Regression witnesses for #2622, #2624, and #2625 (non-console API routes).

Zero-DB tests driving the real FastAPI public entry point
(`packages.spine.api.app.app`) and standalone `record_requests_api.router`
with fictional data only (`example.edu`, `+12015550140`, `555-0142`).

Scope (PR 1/2 — strictly non-console API routes):
  * #2622: `app.py` handlers (`_appeal`, `_contest_from_page`, `email_events`,
    `notice_page`) never swallow `assert_session_tenant()` / `session_tenant()`
    tenancy violations into 422/200 or leak internal GUC/RLS diagnostics.
  * #2624: direct tenant-scoped SQL cursors in `app.py` (`_appeal`
    `SELECT synthetic FROM spine.tenants`, `_record_fetch`
    `UPDATE spine.delivery_projections`) and `ask_door.py` (`_report`
    `SELECT overlay FROM spine.cards`) enforce `assert_session_tenant()`
    before querying/mutating and guard `fetchone() is None` without `TypeError`.
  * #2625: strict RFC-8259 JSON parsing across every JSON POST route in
    `app.py` and `record_requests_api.py` rejects duplicate object keys
    (top-level, nested, and Unicode-escaped), non-finite constants
    (`NaN`/`Infinity`/`-Infinity`), float overflow, and excessive nesting
    depth with static HTTP 422 (or HTTP 400 on `/webhooks/sms/inbound`),
    preserving webhook signature precedence (#2468), operator auth precedence,
    streaming body limits (#2579), form-encoded doors, and valid JSON strings.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import contextlib
import hashlib
import hmac
import json
import os
import pathlib
import sys
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from fastapi import FastAPI  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from packages.spine import appeal, record_requests  # noqa: E402
from packages.spine.api import app as api  # noqa: E402
from packages.spine.api import (  # noqa: E402
    ask_door,
    receipt_door,
    record_requests_api,
    session,
)
from packages.spine.tenancy import assert_session_tenant, session_tenant  # noqa: E402

TENANT_A = "00000000-0000-4000-8000-000000002622"
TENANT_B = "00000000-0000-4000-8000-000000002624"
FICTIONAL_ID = "00000000-0000-4000-8000-000000002625"
FICTIONAL_PHONE = "+12015550140"
SMS_SECRET = "fictional-sms-webhook-secret-2625"
EMAIL_SECRET = "fictional-email-webhook-secret-2625"
RECEIPT_KEY = "fictional-receipt-key-2622"

FICTIONAL_OPERATOR = session.WitnessedOperator(
    operator_id="00000000-0000-4000-8000-000000000099",
    handle="shield-officer-rivera",
    display_name="Officer Rivera (fictional)",
    tenant_id=TENANT_A,
    campus="Meridian Ridge",
)

TENANCY_LEAK_NEEDLES = (
    "app.tenant_id",
    "row-level security",
    "ROW-LEVEL SECURITY",
    "console.*",
    "the session's tenant is",
    "not a readable tenant id",
    "no tenant context",
    TENANT_A,
    TENANT_B,
)


def _hmac_sha256(secret: str, raw_body: bytes) -> str:
    digest = hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


class _StubCursor:
    """In-memory cursor modeling `set_config`, `spine.current_tenant()`, and canned rows."""

    def __init__(self, conn: "_StubConn") -> None:
        self._conn = conn
        self._next_row = None

    def __enter__(self) -> "_StubCursor":
        return self

    def __exit__(self, *_exc) -> bool:
        return False

    def execute(self, query, params=None) -> None:
        sql = " ".join(str(query).split())
        self._conn.executed.append((sql, params))
        if sql.startswith("SELECT set_config('app.tenant_id'"):
            if self._conn.honor_set_config and params:
                self._conn.session_tenant = params[0] or None
            self._next_row = (self._conn.session_tenant,)
            return
        if sql == "SELECT spine.current_tenant()":
            if self._conn.current_tenant_exc is not None:
                raise self._conn.current_tenant_exc
            self._next_row = (self._conn.session_tenant,)
            return
        for needle, row in self._conn.responses:
            if needle in sql:
                self._next_row = row
                return
        self._next_row = None

    def fetchone(self):
        return self._next_row

    def fetchall(self):
        return [] if self._next_row is None else [self._next_row]


class _StubConn:
    """In-memory connection tracking transactions and executed SQL."""

    def __init__(
        self,
        *,
        session_tenant_id: str | None,
        honor_set_config: bool = False,
        current_tenant_exc: Exception | None = None,
        responses: list[tuple[str, object]] | None = None,
    ) -> None:
        self.session_tenant = session_tenant_id
        self.honor_set_config = honor_set_config
        self.current_tenant_exc = current_tenant_exc
        self.responses = list(responses or [])
        self.executed: list[tuple[str, object]] = []

    def __enter__(self) -> "_StubConn":
        return self

    def __exit__(self, *_exc) -> bool:
        return False

    def cursor(self) -> _StubCursor:
        return _StubCursor(self)

    @contextlib.contextmanager
    def transaction(self):
        yield


def _real_tenancy_violations() -> list[tuple[str, ValueError]]:
    """Produce genuine `ValueError` instances raised by `packages.spine.tenancy`."""
    cases: list[tuple[str, ValueError]] = []

    def _capture(label: str, fn) -> None:
        try:
            fn()
        except ValueError as exc:
            cases.append((label, exc))
        else:
            raise AssertionError(f"{label} did not raise ValueError")

    unset_conn = _StubConn(session_tenant_id=None)
    mismatch_conn = _StubConn(session_tenant_id=TENANT_B)
    malformed_conn = _StubConn(
        session_tenant_id=None,
        current_tenant_exc=psycopg.errors.InvalidTextRepresentation("bad uuid"),
    )

    with unset_conn.cursor() as cur:
        _capture("assert_unset", lambda: assert_session_tenant(cur, TENANT_A))
        _capture("session_tenant_unset", lambda: session_tenant(cur))
    with mismatch_conn.cursor() as cur:
        _capture("assert_mismatch", lambda: assert_session_tenant(cur, TENANT_A))
    with malformed_conn.cursor() as cur:
        _capture("assert_malformed", lambda: assert_session_tenant(cur, TENANT_A))
    return cases


@contextlib.contextmanager
def _clean_env(**overrides: str):
    keys = (
        "SPINE_TENANT_ID",
        "SPINE_RECEIPT_KEY",
        "SPINE_WEBHOOK_REQUIRE_SIGNATURE",
        "SPINE_SMS_WEBHOOK_SECRET",
        "SPINE_SMS_WEBHOOK_URL",
        "SPINE_EMAIL_WEBHOOK_SECRET",
    )
    saved = {k: os.environ.get(k) for k in keys}
    try:
        for k in keys:
            os.environ.pop(k, None)
        os.environ["SPINE_TENANT_ID"] = TENANT_A
        os.environ["SPINE_RECEIPT_KEY"] = RECEIPT_KEY
        for k, v in overrides.items():
            os.environ[k] = v
        yield
    finally:
        for k, prev in saved.items():
            if prev is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = prev


@contextlib.contextmanager
def _with_operator(target_app: FastAPI):
    prev = target_app.dependency_overrides.get(session.require_operator)
    target_app.dependency_overrides[session.require_operator] = lambda: FICTIONAL_OPERATOR
    try:
        yield
    finally:
        if prev is None:
            target_app.dependency_overrides.pop(session.require_operator, None)
        else:
            target_app.dependency_overrides[session.require_operator] = prev


class TenancyViolationFailClosed2622Tests(unittest.TestCase):
    """Issue #2622: `app.py` broad `except ValueError` blocks must not swallow
    `assert_session_tenant` / `session_tenant` violations or leak GUC/RLS strings."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.client = TestClient(api.app, raise_server_exceptions=False)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client.close()

    def _assert_no_tenancy_leak(self, text: str, label: str) -> None:
        for needle in TENANCY_LEAK_NEEDLES:
            self.assertNotIn(
                needle,
                text,
                f"{label}: leaked internal tenancy diagnostic {needle!r} in response",
            )

    def test_appeal_route_fails_closed_500_on_tenancy_violation_and_keeps_422_on_domain_error(self):
        payload = {
            "content_text": "The earlier closure missed Loop Hall West.",
            "reporter_ref": "member@example.edu",
            "appeal": {"where": "Loop Hall West"},
        }
        with _clean_env():
            for label, exc in _real_tenancy_violations():
                with self.subTest(case=label):
                    stub = _StubConn(session_tenant_id=TENANT_A, honor_set_config=True)

                    @contextlib.contextmanager
                    def _fake_conn():
                        yield stub

                    with (
                        mock.patch.object(api, "_conn", _fake_conn),
                        mock.patch.object(appeal, "submit_appeal", side_effect=exc),
                    ):
                        resp = self.client.post("/api/reports", json=payload)
                    self.assertEqual(resp.status_code, 500, f"{label}: got {resp.status_code} {resp.text}")
                    self.assertEqual(resp.text, "Internal Server Error")
                    self._assert_no_tenancy_leak(resp.text, label)

            # Domain ValueError (e.g. damper _validate) still returns the fixed 422 refusal.
            stub = _StubConn(session_tenant_id=TENANT_A, honor_set_config=True)

            @contextlib.contextmanager
            def _fake_conn():
                yield stub

            with (
                mock.patch.object(api, "_conn", _fake_conn),
                mock.patch.object(
                    appeal,
                    "submit_appeal",
                    side_effect=ValueError("content_text must be a non-empty string"),
                ),
            ):
                resp_domain = self.client.post("/api/reports", json=payload)
            self.assertEqual(resp_domain.status_code, 422, resp_domain.text)
            self.assertEqual(resp_domain.json(), {"detail": "Invalid report input."})

    def test_contest_from_page_fails_closed_500_on_tenancy_violation_and_keeps_422_on_domain_error(self):
        report_id = str(uuid.uuid4())
        with _clean_env():
            receipt = receipt_door.token(TENANT_A, report_id)
            for label, exc in _real_tenancy_violations():
                for accept in ("*/*", "text/html"):
                    with self.subTest(case=label, accept=accept):
                        stub = _StubConn(session_tenant_id=TENANT_A, honor_set_config=True)

                        @contextlib.contextmanager
                        def _fake_conn():
                            yield stub

                        with (
                            mock.patch.object(api, "_conn", _fake_conn),
                            mock.patch.object(appeal, "submit_appeal", side_effect=exc),
                            mock.patch.object(receipt_door, "status") as status_mock,
                        ):
                            resp = self.client.post(
                                f"/r/{receipt}",
                                data={"why": "This decision missed the north exit."},
                                headers={"accept": accept},
                            )
                        self.assertEqual(
                            resp.status_code,
                            500,
                            f"{label}/{accept}: got {resp.status_code} {resp.text}",
                        )
                        status_mock.assert_not_called()
                        self._assert_no_tenancy_leak(resp.text, f"{label}/{accept}")

            # Genuine domain ValueError from damper._validate still falls back to 422 status page.
            stub = _StubConn(session_tenant_id=TENANT_A, honor_set_config=True)

            @contextlib.contextmanager
            def _fake_conn():
                yield stub

            fake_status = mock.MagicMock(name="status")
            with (
                mock.patch.object(api, "_conn", _fake_conn),
                mock.patch.object(
                    appeal,
                    "submit_appeal",
                    side_effect=ValueError("content_text must be a non-empty string"),
                ),
                mock.patch.object(receipt_door, "status", return_value=fake_status),
                mock.patch.object(receipt_door, "render", return_value="<html>status</html>"),
                mock.patch.object(api.access, "seal_page"),
            ):
                resp_domain = self.client.post(
                    f"/r/{receipt}",
                    data={"why": "This decision missed the north exit."},
                )
            self.assertEqual(resp_domain.status_code, 422, resp_domain.text)

    def test_email_events_fails_closed_500_on_tenancy_violation_and_keeps_200_anti_oracle(self):
        with _clean_env():
            for label, exc in _real_tenancy_violations():
                with self.subTest(case=label):
                    stub = _StubConn(session_tenant_id=TENANT_A, honor_set_config=True)

                    @contextlib.contextmanager
                    def _fake_conn():
                        yield stub

                    with (
                        mock.patch.object(api, "_conn", _fake_conn),
                        mock.patch.object(api, "record_dlr", side_effect=exc),
                    ):
                        resp = self.client.post(
                            "/webhooks/email/events",
                            json={"provider_ref": "ses-msg-2622", "event": "bounce"},
                        )
                    self.assertEqual(resp.status_code, 500, f"{label}: got {resp.status_code} {resp.text}")
                    self.assertEqual(resp.text, "Internal Server Error")
                    self._assert_no_tenancy_leak(resp.text, label)

            # Attacker-crafted provider_ref naming `app.tenant_id` in a normal unknown-ref
            # domain ValueError must NOT trigger 500 (preserves the anti-oracle 200).
            stub = _StubConn(session_tenant_id=TENANT_A, honor_set_config=True)

            @contextlib.contextmanager
            def _fake_conn():
                yield stub

            with (
                mock.patch.object(api, "_conn", _fake_conn),
                mock.patch.object(
                    api,
                    "record_dlr",
                    side_effect=ValueError(
                        "no email delivery carries ref 'app.tenant_id' — "
                        "a DLR for a send this record does not know is refused, never absorbed"
                    ),
                ),
            ):
                resp_unknown = self.client.post(
                    "/webhooks/email/events",
                    json={"provider_ref": "app.tenant_id", "event": "delivery"},
                )
            self.assertEqual(resp_unknown.status_code, 200, resp_unknown.text)
            self.assertEqual(resp_unknown.json(), {"disposition": "accepted"})

    def test_transient_db_error_wrapped_by_assert_session_tenant_handled_safely(self):
        """Transient psycopg errors (OperationalError, QueryCanceled) wrapped by
        `assert_session_tenant()` must:
          - return 503 unavailable_page() with 911 line in `_contest_from_page`;
          - keep HTTP 200 + 911 line in `GET /n/{token}` (`_record_fetch`);
          - still fail closed 500 (never 422/200) in `_appeal` and `email_events`."""
        report_id = str(uuid.uuid4())
        delivery_id = str(uuid.uuid4())
        card_id = str(uuid.uuid4())
        token = uuid.uuid4()
        now = datetime.now(timezone.utc)
        expiry = now + timedelta(days=2)

        def _wrapped_transient(exc_cls):
            conn = _StubConn(
                session_tenant_id=TENANT_A,
                current_tenant_exc=exc_cls("fictional transient db timeout"),
            )
            with conn.cursor() as cur:
                try:
                    assert_session_tenant(cur, TENANT_A)
                except ValueError as wrapped:
                    return wrapped
            raise AssertionError("assert_session_tenant did not raise")

        with _clean_env():
            receipt = receipt_door.token(TENANT_A, report_id)
            for exc_cls in (psycopg.OperationalError, psycopg.errors.QueryCanceled):
                wrapped = _wrapped_transient(exc_cls)
                with self.subTest(route="contest_from_page", exc=exc_cls.__name__):
                    stub = _StubConn(session_tenant_id=TENANT_A, honor_set_config=True)

                    @contextlib.contextmanager
                    def _fake_conn():
                        yield stub

                    with (
                        mock.patch.object(api, "_conn", _fake_conn),
                        mock.patch.object(appeal, "submit_appeal", side_effect=wrapped),
                    ):
                        resp = self.client.post(
                            f"/r/{receipt}",
                            data={"why": "This missed the north wing report."},
                        )
                    self.assertEqual(resp.status_code, 503, resp.text)
                    self.assertEqual(resp.text, receipt_door.unavailable_page())
                    self.assertIn("911", resp.text)

                with self.subTest(route="appeal", exc=exc_cls.__name__):
                    stub = _StubConn(session_tenant_id=TENANT_A, honor_set_config=True)

                    @contextlib.contextmanager
                    def _fake_conn():
                        yield stub

                    with (
                        mock.patch.object(api, "_conn", _fake_conn),
                        mock.patch.object(appeal, "submit_appeal", side_effect=wrapped),
                    ):
                        resp = self.client.post(
                            "/api/reports",
                            json={
                                "content_text": "Missed Loop Hall report.",
                                "reporter_ref": "member@example.edu",
                                "appeal": {"where": "Loop Hall"},
                            },
                        )
                    self.assertEqual(resp.status_code, 500, resp.text)
                    self.assertEqual(resp.text, "Internal Server Error")

                with self.subTest(route="email_events", exc=exc_cls.__name__):
                    stub = _StubConn(session_tenant_id=TENANT_A, honor_set_config=True)

                    @contextlib.contextmanager
                    def _fake_conn():
                        yield stub

                    with (
                        mock.patch.object(api, "_conn", _fake_conn),
                        mock.patch.object(api, "record_dlr", side_effect=wrapped),
                    ):
                        resp = self.client.post(
                            "/webhooks/email/events",
                            json={"provider_ref": "ses-transient-2622", "event": "bounce"},
                        )
                    self.assertEqual(resp.status_code, 500, resp.text)
                    self.assertEqual(resp.text, "Internal Server Error")

                # GET /n/{token}: transient DB outage inside `_record_fetch`'s
                # `assert_session_tenant` must keep HTTP 200 emergency notice page + 911 line.
                with self.subTest(route="notice_page_record_fetch", exc=exc_cls.__name__):
                    calls = {"n": 0}

                    class _NoticeConn(_StubConn):
                        def cursor(self):
                            base = super().cursor()
                            orig_exec = base.execute

                            def _exec(query, params=None):
                                sql = " ".join(str(query).split())
                                if sql == "SELECT spine.current_tenant()":
                                    calls["n"] += 1
                                    if calls["n"] >= 2:
                                        raise exc_cls("fictional fetch timeout")
                                return orig_exec(query, params)

                            base.execute = _exec
                            return base

                    nconn = _NoticeConn(
                        session_tenant_id=TENANT_A,
                        honor_set_config=True,
                        responses=[
                            (
                                "FROM spine.delivery_projections",
                                (delivery_id, "Campus Ops", expiry, "notice_active", "Dean Rivera", now, card_id),
                            ),
                            ("FROM spine.tenants", (True,)),
                        ],
                    )

                    @contextlib.contextmanager
                    def _fake_nconn():
                        yield nconn

                    with (
                        mock.patch.object(api, "_conn", _fake_nconn),
                        mock.patch.object(
                            api, "_notice_words", return_value=api._Said(words="Evacuate Hall C.", fictional=True)
                        ),
                    ):
                        # First SELECT spine.current_tenant() is _record_fetch itself when _notice_words is stubbed.
                        calls["n"] = 1
                        resp = self.client.get(f"/n/{token}")
                    self.assertEqual(resp.status_code, 200, resp.text)
                    self.assertIn("911", resp.text)
                    self.assertIn("Evacuate Hall C.", resp.text)

            # Genuine tenancy violation (InvalidTextRepresentation / unset / mismatch) in
            # `_record_fetch` during GET /n/{token} MUST still fail closed HTTP 500.
            for label, bad_tid, bad_exc in (
                ("unset_guc", None, None),
                ("mismatched_guc", TENANT_B, None),
                ("malformed_uuid", TENANT_A, psycopg.errors.InvalidTextRepresentation("bad uuid")),
            ):
                with self.subTest(route="notice_page_record_fetch_fail_closed", case=label):
                    nconn = _StubConn(
                        session_tenant_id=bad_tid,
                        honor_set_config=False,
                        current_tenant_exc=bad_exc,
                        responses=[
                            (
                                "FROM spine.delivery_projections",
                                (delivery_id, "Campus Ops", expiry, "notice_active", "Dean Rivera", now, card_id),
                            ),
                        ],
                    )

                    @contextlib.contextmanager
                    def _fake_bad_nconn():
                        yield nconn

                    with (
                        mock.patch.object(api, "_conn", _fake_bad_nconn),
                        mock.patch.object(
                            api, "_notice_words", return_value=api._Said(words="Evacuate Hall C.", fictional=True)
                        ),
                    ):
                        resp = self.client.get(f"/n/{token}")
                    self.assertEqual(resp.status_code, 500, f"{label}: got {resp.status_code} {resp.text}")
                    self.assertEqual(resp.text, "Internal Server Error")


class DirectCursorTenancyGuard2624Tests(unittest.TestCase):
    """Issue #2624: direct tenant-scoped SQL cursors in `app.py` and `ask_door.py`
    enforce `assert_session_tenant(cur, tenant_id)` and guard `fetchone() is None`."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.client = TestClient(api.app, raise_server_exceptions=False)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client.close()

    def test_appeal_tenants_synthetic_cursor_enforces_tenancy_and_guards_none_row(self):
        payload = {
            "content_text": "Campus missed my report for North Annex.",
            "reporter_ref": "member@example.edu",
            "appeal": {"where": "North Annex"},
        }
        admitted_appeal = {
            "disposition": "appealed",
            "card_id": str(uuid.uuid4()),
            "report_id": None,
            "appeal_id": str(uuid.uuid4()),
            "held_by": False,
            "collapsed": False,
        }

        with _clean_env():
            # Unset GUC and mismatched cross-tenant GUC (simulating BYPASSRLS):
            # must fail closed HTTP 500 BEFORE querying spine.tenants.
            for label, bad_tenant in (("unset_guc", None), ("mismatched_guc", TENANT_B)):
                with self.subTest(case=label):
                    stub = _StubConn(
                        session_tenant_id=bad_tenant,
                        honor_set_config=False,
                        responses=[("FROM spine.tenants", (True,))],
                    )

                    @contextlib.contextmanager
                    def _fake_conn():
                        yield stub

                    with (
                        mock.patch.object(api, "_conn", _fake_conn),
                        mock.patch.object(appeal, "submit_appeal", return_value=admitted_appeal),
                        mock.patch.object(api, "_safety_line_elevated", return_value=False),
                    ):
                        resp = self.client.post("/api/reports", json=payload)
                    self.assertEqual(resp.status_code, 500, f"{label}: got {resp.status_code} {resp.text}")
                    sqls = [q for q, _ in stub.executed]
                    self.assertIn("SELECT spine.current_tenant()", sqls)
                    self.assertFalse(
                        any("FROM spine.tenants" in q for q in sqls),
                        f"{label}: queried spine.tenants despite tenancy failure: {sqls}",
                    )

            # Matching GUC but fetchone() returns None: must NOT raise TypeError;
            # fails closed to fictional=False (no unseated words/mark/receipt).
            none_stub = _StubConn(
                session_tenant_id=TENANT_A,
                honor_set_config=True,
                responses=[("FROM spine.tenants", None)],
            )

            @contextlib.contextmanager
            def _fake_none_conn():
                yield none_stub

            with (
                mock.patch.object(api, "_conn", _fake_none_conn),
                mock.patch.object(appeal, "submit_appeal", return_value=admitted_appeal),
                mock.patch.object(api, "_safety_line_elevated", return_value=False),
            ):
                resp_none = self.client.post("/api/reports", json=payload)
            self.assertEqual(resp_none.status_code, 200, resp_none.text)
            body = resp_none.json()
            self.assertEqual(body["disposition"], "appealed")
            self.assertIsNone(body["words"])
            self.assertIsNone(body["mark"])
            self.assertIsNone(body["receipt"])

            # Matching GUC and synthetic=True: succeeds and mints receipt + draft words.
            ok_stub = _StubConn(
                session_tenant_id=TENANT_A,
                honor_set_config=True,
                responses=[("FROM spine.tenants", (True,))],
            )

            @contextlib.contextmanager
            def _fake_ok_conn():
                yield ok_stub

            with (
                mock.patch.object(api, "_conn", _fake_ok_conn),
                mock.patch.object(appeal, "submit_appeal", return_value=admitted_appeal),
                mock.patch.object(api, "_safety_line_elevated", return_value=False),
            ):
                resp_ok = self.client.post("/api/reports", json=payload)
            self.assertEqual(resp_ok.status_code, 200, resp_ok.text)
            body_ok = resp_ok.json()
            self.assertIsNotNone(body_ok["receipt"])
            self.assertEqual(body_ok["words"], appeal.UNHELD)

    def test_ask_report_cards_overlay_cursor_enforces_tenancy_and_guards_none_row(self):
        admitted = {
            "disposition": "admitted",
            "card_id": str(uuid.uuid4()),
            "report_id": str(uuid.uuid4()),
        }
        emergency_words = "There is a gas leak in Loop Hall right now."

        with _clean_env():
            # Unset and mismatched GUC at post-commit card lookup: must fail closed HTTP 500
            # with DoorPolicy headers and NEVER execute SELECT overlay FROM spine.cards.
            for label, bad_tenant in (("unset_guc", None), ("mismatched_guc", TENANT_B)):
                with self.subTest(case=label):
                    stub = _StubConn(
                        session_tenant_id=bad_tenant,
                        honor_set_config=False,
                        responses=[("FROM spine.cards", ("engaged",))],
                    )

                    @contextlib.contextmanager
                    def _fake_conn(_tid: str):
                        yield stub

                    with (
                        mock.patch.object(ask_door, "_conn", _fake_conn),
                        mock.patch.object(record_requests, "fictional", return_value=True),
                        mock.patch.object(api, "submit_report", return_value=admitted),
                    ):
                        resp = self.client.post("/ask/report", data={"words": emergency_words})
                    self.assertEqual(resp.status_code, 500, f"{label}: got {resp.status_code} {resp.text}")
                    for k, v in ask_door.HEADERS.items():
                        self.assertEqual(resp.headers.get(k), v, f"{label}: missing DoorPolicy {k}")
                    sqls = [q for q, _ in stub.executed]
                    self.assertIn("SELECT spine.current_tenant()", sqls)
                    self.assertFalse(
                        any("FROM spine.cards" in q for q in sqls),
                        f"{label}: queried spine.cards despite tenancy failure: {sqls}",
                    )

            # Matching GUC, fetchone() returns None: must NOT crash with TypeError!
            # Preserves deflection guidance and receipt link on HTTP 200.
            none_stub = _StubConn(
                session_tenant_id=TENANT_A,
                honor_set_config=True,
                responses=[("FROM spine.cards", None)],
            )

            @contextlib.contextmanager
            def _fake_none_conn(_tid: str):
                yield none_stub

            with (
                mock.patch.object(ask_door, "_conn", _fake_none_conn),
                mock.patch.object(record_requests, "fictional", return_value=True),
                mock.patch.object(api, "submit_report", return_value=admitted),
                mock.patch.object(api, "_seal_deflection") as seal_mock,
            ):
                resp_none = self.client.post("/ask/report", data={"words": emergency_words})
            self.assertEqual(resp_none.status_code, 200, resp_none.text)
            self.assertIn(receipt_door.DEFLECTION_HEADING, resp_none.text)
            self.assertIn("/r/", resp_none.text)
            seal_mock.assert_not_called()

            # Transient psycopg.OperationalError during post-commit assert_session_tenant
            # unwraps to psycopg.Error and is isolated (#2789) -> preserves HTTP 200 with
            # 911 deflection, committed /r/ receipt link, and deflection seal (never bare 500
            # and never 503 discarding the committed receipt).
            op_stub = _StubConn(
                session_tenant_id=TENANT_A,
                honor_set_config=True,
                current_tenant_exc=psycopg.OperationalError("fictional transient drop"),
            )

            @contextlib.contextmanager
            def _fake_op_conn(_tid: str):
                yield op_stub

            with (
                mock.patch.object(ask_door, "_conn", _fake_op_conn),
                mock.patch.object(record_requests, "fictional", return_value=True),
                mock.patch.object(api, "submit_report", return_value=admitted),
                mock.patch.object(api, "_seal_deflection") as seal_op,
            ):
                resp_op = self.client.post("/ask/report", data={"words": emergency_words})
            self.assertEqual(resp_op.status_code, 200, resp_op.text)
            self.assertIn(receipt_door.DEFLECTION_HEADING, resp_op.text)
            self.assertIn("/r/", resp_op.text)
            seal_op.assert_called_once_with(TENANT_A, admitted["report_id"])

            # Matching GUC and overlay='engaged': seals deflection and returns HTTP 200.
            ok_stub = _StubConn(
                session_tenant_id=TENANT_A,
                honor_set_config=True,
                responses=[("FROM spine.cards", ("engaged",))],
            )

            @contextlib.contextmanager
            def _fake_ok_conn(_tid: str):
                yield ok_stub

            with (
                mock.patch.object(ask_door, "_conn", _fake_ok_conn),
                mock.patch.object(record_requests, "fictional", return_value=True),
                mock.patch.object(api, "submit_report", return_value=admitted),
                mock.patch.object(api, "_seal_deflection") as seal_ok,
            ):
                resp_ok = self.client.post("/ask/report", data={"words": emergency_words})
            self.assertEqual(resp_ok.status_code, 200, resp_ok.text)
            seal_ok.assert_called_once_with(TENANT_A, admitted["report_id"])

    def test_record_fetch_asserts_session_tenant_before_updating_delivery_projections(self):
        delivery_id = str(uuid.uuid4())
        card_id = str(uuid.uuid4())
        for label, bad_tenant in (("unset_guc", None), ("mismatched_guc", TENANT_B)):
            with self.subTest(case=label):
                stub = _StubConn(session_tenant_id=bad_tenant, honor_set_config=False)
                with self.assertRaises(ValueError):
                    api._record_fetch(stub, TENANT_A, delivery_id, card_id)
                sqls = [q for q, _ in stub.executed]
                self.assertEqual(sqls, ["SELECT spine.current_tenant()"])


class StrictJsonBoundary2625Tests(unittest.TestCase):
    """Issue #2625: FastAPI JSON POST endpoints across `app.py` and
    `record_requests_api.py` refuse duplicate JSON keys, non-finite constants,
    float overflow, and excessive nesting depth fail-closed."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.client = TestClient(api.app, raise_server_exceptions=False)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client.close()

    def test_reports_endpoint_rejects_duplicate_keys_nested_escaped_and_non_finite(self):
        bad_payloads = [
            ("top_level_dup", b'{"content_text":"calm report","content_text":"gas leak in hall"}'),
            ("unicode_escape_dup", b'{"content_text":"calm","content\\u005ftext":"gas leak"}'),
            (
                "nested_appeal_dup",
                b'{"content_text":"contest","reporter_ref":"m@example.edu",'
                b'"appeal":{"where":"Hall A","where":"Hall B"}}',
            ),
            ("nan_constant", b'{"content_text":"calm","occurred_at":NaN}'),
            ("infinity_constant", b'{"content_text":"calm","occurred_at":Infinity}'),
            ("neg_infinity_constant", b'{"content_text":"calm","occurred_at":-Infinity}'),
            ("float_overflow", b'{"content_text":"calm","occurred_at":1e309}'),
            ("deep_nesting", (b'{"a":' * 70) + b"1" + (b"}" * 70)),
        ]
        with _clean_env():
            for label, raw in bad_payloads:
                for ct in (
                    "application/json",
                    "application/json; charset=utf-8",
                    "APPLICATION/JSON",
                    "application/problem+json",
                    "application/+json",
                    "APPLICATION/+JSON; charset=utf-8",
                ):
                    with self.subTest(case=label, content_type=ct):
                        with mock.patch.object(api, "_conn") as opened:
                            resp = self.client.post(
                                "/api/reports",
                                content=raw,
                                headers={"content-type": ct},
                            )
                        self.assertEqual(resp.status_code, 422, f"{label}/{ct}: {resp.text}")
                        self.assertEqual(resp.json(), {"detail": "Invalid report input."})
                        opened.assert_not_called()

    def test_deflection_rendered_rejects_duplicate_keys_and_keeps_empty_body_404(self):
        tok_a = "A" * 43
        tok_b = "B" * 43
        dup = (
            f'{{"render_token":"{tok_a}","render_token":"{tok_b}"}}'
        ).encode("utf-8")
        with _clean_env():
            with mock.patch.object(api, "_seal_deflection") as seal_mock:
                resp = self.client.post(
                    f"/api/reports/{FICTIONAL_ID}/deflection-rendered",
                    content=dup,
                    headers={"content-type": "application/json"},
                )
            self.assertEqual(resp.status_code, 422, resp.text)
            self.assertNotIn(tok_a, resp.text)
            self.assertNotIn(tok_b, resp.text)
            seal_mock.assert_not_called()

            # Empty body still produces the existing 404 unknown report refusal.
            resp_empty = self.client.post(
                f"/api/reports/{FICTIONAL_ID}/deflection-rendered",
                content=b"",
                headers={"content-type": "application/json"},
            )
            self.assertEqual(resp_empty.status_code, 404, resp_empty.text)

    def test_webhooks_reject_duplicate_keys_and_preserve_signature_precedence(self):
        sms_dup = (
            f'{{"from_number":"{FICTIONAL_PHONE}","body":"STOP","body":"normal message"}}'
        ).encode("utf-8")
        email_dup = b'{"provider_ref":"ses-ref-1","event":"bounce","event":"delivery"}'

        # 1) Unconfigured sandbox: SMS returns fixed 400; email returns static 422.
        with _clean_env():
            with (
                mock.patch.object(api, "_conn") as opened,
                mock.patch.object(api, "_sms_consent") as consent,
            ):
                r_sms = self.client.post(
                    "/webhooks/sms/inbound",
                    content=sms_dup,
                    headers={"content-type": "application/json"},
                )
            self.assertEqual(r_sms.status_code, 400, r_sms.text)
            self.assertEqual(r_sms.json(), {"detail": "Invalid inbound message."})
            opened.assert_not_called()
            consent.assert_not_called()

            with mock.patch.object(api, "_conn") as opened:
                r_email = self.client.post(
                    "/webhooks/email/events",
                    content=email_dup,
                    headers={"content-type": "application/json"},
                )
            self.assertEqual(r_email.status_code, 422, r_email.text)
            self.assertNotIn("ses-ref-1", r_email.text)
            opened.assert_not_called()

        # 2) Signature configured: unsigned duplicate-key body MUST fail 403 first;
        #    validly signed duplicate-key body MUST fail 400 (SMS) / 422 (email).
        with _clean_env(
            SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET,
            SPINE_EMAIL_WEBHOOK_SECRET=EMAIL_SECRET,
        ):
            r_sms_unsigned = self.client.post(
                "/webhooks/sms/inbound",
                content=sms_dup,
                headers={"content-type": "application/json"},
            )
            self.assertEqual(r_sms_unsigned.status_code, 403, r_sms_unsigned.text)
            self.assertEqual(r_sms_unsigned.json(), {"detail": "Invalid webhook signature."})

            r_sms_signed = self.client.post(
                "/webhooks/sms/inbound",
                content=sms_dup,
                headers={
                    "content-type": "application/json",
                    "X-Libration-Signature": _hmac_sha256(SMS_SECRET, sms_dup),
                },
            )
            self.assertEqual(r_sms_signed.status_code, 400, r_sms_signed.text)
            self.assertEqual(r_sms_signed.json(), {"detail": "Invalid inbound message."})

            r_email_unsigned = self.client.post(
                "/webhooks/email/events",
                content=email_dup,
                headers={"content-type": "application/json"},
            )
            self.assertEqual(r_email_unsigned.status_code, 403, r_email_unsigned.text)
            self.assertEqual(r_email_unsigned.json(), {"detail": "Invalid webhook signature."})

            r_email_signed = self.client.post(
                "/webhooks/email/events",
                content=email_dup,
                headers={
                    "content-type": "application/json",
                    "X-Libration-Signature": _hmac_sha256(EMAIL_SECRET, email_dup),
                },
            )
            self.assertEqual(r_email_signed.status_code, 422, r_email_signed.text)

    def test_record_requests_routes_reject_duplicate_keys_and_keep_auth_precedence(self):
        cases = [
            (
                f"/api/console/record-requests/{FICTIONAL_ID}/answer",
                b'{"answer_class":"proofing_needed","answer_class":"not_a_record_request"}',
            ),
            (
                f"/api/console/record-requests/{FICTIONAL_ID}/pass",
                b'{"reason":"may_concern_me","reason":"conflict_of_interest"}',
            ),
            (
                f"/api/console/record-requests/floods/{FICTIONAL_ID}/end",
                b'{"answer_all_not_a_record_request":false,"answer_all_not_a_record_request":true}',
            ),
        ]
        with _clean_env():
            # Unauthenticated: 401 wins BEFORE strict JSON validation.
            for path, raw in cases:
                with self.subTest(auth="none", path=path):
                    resp = self.client.post(
                        path,
                        content=raw,
                        headers={"content-type": "application/json"},
                    )
                    self.assertEqual(resp.status_code, 401, f"{path}: {resp.text}")

            # Authenticated on full api.app: 422 with static detail, zero DB calls.
            with _with_operator(api.app):
                for path, raw in cases:
                    with self.subTest(auth="operator", path=path):
                        with mock.patch.object(record_requests_api, "_conn") as opened:
                            resp = self.client.post(
                                path,
                                content=raw,
                                headers={"content-type": "application/json"},
                            )
                        self.assertEqual(resp.status_code, 422, f"{path}: {resp.text}")
                        self.assertNotIn("answer_all_not_a_record_request", resp.text)
                        self.assertNotIn("not_a_record_request", resp.text)
                        opened.assert_not_called()

            # Standalone mount of record_requests_api.router enforces strict JSON too,
            # with static detail (never echoing attacker keys/values).
            bare = FastAPI()
            bare.include_router(record_requests_api.router)
            bare_client = TestClient(bare, raise_server_exceptions=False)
            self.addCleanup(bare_client.close)
            with _with_operator(bare):
                canary = "canary_secret_key_2625"
                raw = (
                    f'{{"answer_all_not_a_record_request":false,"{canary}":1,"{canary}":2}}'
                ).encode("utf-8")
                with mock.patch.object(record_requests_api, "_conn") as opened:
                    resp = bare_client.post(
                        f"/api/console/record-requests/floods/{FICTIONAL_ID}/end",
                        content=raw,
                        headers={"content-type": "application/json"},
                    )
                self.assertEqual(resp.status_code, 422, resp.text)
                self.assertNotIn(canary, resp.text)
                opened.assert_not_called()

    def test_application_plus_json_bare_subtype_rejected_across_all_seven_routes(self):
        """FastAPI treats `Content-Type: application/+json` as JSON via
        `subtype.endswith('+json')`; `require_strict_json` must reject duplicate
        keys under `application/+json` and `APPLICATION/+JSON; charset=utf-8`
        on every single JSON POST route in `app.py` and `record_requests_api.py`."""
        tok_a = "A" * 43
        tok_b = "B" * 43
        route_cases = [
            ("/api/reports", b'{"content_text":"calm","content_text":"gas leak"}', 422),
            (
                f"/api/reports/{FICTIONAL_ID}/deflection-rendered",
                f'{{"render_token":"{tok_a}","render_token":"{tok_b}"}}'.encode("utf-8"),
                422,
            ),
            (
                "/webhooks/sms/inbound",
                f'{{"from_number":"{FICTIONAL_PHONE}","body":"STOP","body":"hi"}}'.encode("utf-8"),
                400,
            ),
            (
                "/webhooks/email/events",
                b'{"provider_ref":"ses-ref-2","event":"bounce","event":"delivery"}',
                422,
            ),
            (
                f"/api/console/record-requests/{FICTIONAL_ID}/answer",
                b'{"answer_class":"proofing_needed","answer_class":"not_a_record_request"}',
                422,
            ),
            (
                f"/api/console/record-requests/{FICTIONAL_ID}/pass",
                b'{"reason":"may_concern_me","reason":"conflict_of_interest"}',
                422,
            ),
            (
                f"/api/console/record-requests/floods/{FICTIONAL_ID}/end",
                b'{"answer_all_not_a_record_request":false,"answer_all_not_a_record_request":true}',
                422,
            ),
        ]
        with _clean_env(), _with_operator(api.app):
            for ct in ("application/+json", "APPLICATION/+JSON; charset=utf-8"):
                for path, raw, expected_status in route_cases:
                    with self.subTest(content_type=ct, path=path):
                        with (
                            mock.patch.object(api, "_conn") as api_conn,
                            mock.patch.object(api, "_sms_consent") as sms_consent,
                            mock.patch.object(api, "_seal_deflection") as seal,
                            mock.patch.object(record_requests_api, "_conn") as rr_conn,
                        ):
                            resp = self.client.post(
                                path,
                                content=raw,
                                headers={"content-type": ct},
                            )
                        self.assertEqual(resp.status_code, expected_status, f"{ct} {path}: {resp.text}")
                        api_conn.assert_not_called()
                        sms_consent.assert_not_called()
                        seal.assert_not_called()
                        rr_conn.assert_not_called()

    def test_valid_json_with_braces_in_strings_and_body_limit_and_openapi_stay_intact(self):
        # String values containing JSON-like duplicate keys, NaN, and deep braces are VALID JSON.
        tricky_text = 'Quoted payload: {"a":1,"a":2} NaN Infinity ' + ("{" * 80) + ("}" * 80)
        valid_body = json.dumps({"from_number": FICTIONAL_PHONE, "body": "INFO"}).encode("utf-8")
        tricky_report = json.dumps({"content_text": tricky_text}).encode("utf-8")
        with _clean_env():
            r_sms = self.client.post(
                "/webhooks/sms/inbound",
                content=valid_body,
                headers={"content-type": "application/json"},
            )
            self.assertEqual(r_sms.status_code, 200, r_sms.text)
            self.assertEqual(r_sms.json()["disposition"], "help")

            fake_outcome = api._OrdinaryWebOutcome(
                response=api.ReportOut(
                    disposition="admitted",
                    card_id=FICTIONAL_ID,
                    report_id=FICTIONAL_ID,
                    emergency_redirect=False,
                )
            )
            with (
                mock.patch.object(api, "_conn", return_value=_StubConn(session_tenant_id=TENANT_A)),
                mock.patch.object(
                    api, "_receive_ordinary_web_report", return_value=fake_outcome
                ) as recv,
                mock.patch.object(api, "_safety_line_elevated", return_value=False),
            ):
                r_rep = self.client.post(
                    "/api/reports",
                    content=tricky_report,
                    headers={"content-type": "application/json"},
                )
            self.assertEqual(r_rep.status_code, 200, r_rep.text)
            recv.assert_called_once()
            self.assertEqual(recv.call_args.kwargs["content_text"], tricky_text)

            # Streaming body limit (413) still runs before strict JSON parsing.
            oversized = b'{"content_text":"' + (b"a" * 270_000) + b'","content_text":"b"}'
            r_big = self.client.post(
                "/api/reports",
                content=oversized,
                headers={"content-type": "application/json"},
            )
            self.assertEqual(r_big.status_code, 413, r_big.text)

            # OpenAPI schema still strips 422 from /webhooks/sms/inbound.
            schema = api.app.openapi()
            self.assertNotIn("422", schema["paths"]["/webhooks/sms/inbound"]["post"]["responses"])


if __name__ == "__main__":
    unittest.main()
