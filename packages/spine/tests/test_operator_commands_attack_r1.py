"""Round 1 adversarial attack witnesses for PR #3810 (operator commands 0165, #619).

Zero-DB witnesses driving the real FastAPI HTTP entry points
(`POST /api/console/cards/{card_id}/not-campus` with `X-Command-Id` and
`GET /api/console/commands/{command_id}`) with fictional data only.

Witnesses two blocking defects on PR #3810 head `9709a2d7`:
  1. Floor 2 / W6-3 & Ruling 312 bypass (`packages/spine/triage/operator_commands.py`):
     `_visible_card()` fails OPEN on (a) non-empty corrupted/blank/NULL-only
     `implicated_refs`, (b) non-`Cf` invisible/default-ignorable or internal
     control chars (e.g. U+2800 Braille Blank, U+3164 Hangul Filler, U+034F CGJ,
     U+FE0F Variation Selector, internal BEL), and (c) UUID-shaped operator
     handles (lawful under 0092) referenced via braced/compact/urn:uuid spellings.
     Every case fails closed (flat 404) in `console/ledger.py` (#3167).
  2. DD-052 / DD-053 / #2622 transient DB outage misclassification and tenancy
     diagnostic leak (`packages/spine/api/operator_commands.py`):
     `execute_with_command_id()` and `known_outcome()` catch `TenancyContextError`
     before `psycopg.Error` without unwrapping transient DB causes wrapped by
     `assert_session_tenant()`, answering HTTP 409 without `Cache-Control: no-store`
     and leaking internal RLS/GUC diagnostics (and foreign tenant UUIDs on
     mismatch) instead of HTTP 503 unknown-outcome (`REFUSAL_UNKNOWN`) or a
     non-leaking `no-store` 409.
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import os
import pathlib
import sys
import unittest
import uuid
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from packages.spine.api import (  # noqa: E402
    app as api_app,
    console_api,
    operator_commands as api_oc,
    session as api_session,
)
from packages.spine.console import ledger as console_ledger  # noqa: E402

TENANT_A = "00000000-0000-4000-8000-0000a0003810"
TENANT_B = "00000000-0000-4000-8000-0000a0003811"
OP_ID = "00000000-0000-4000-8000-0000a0000101"
HANDLE_UUID = "00000000-0000-4000-8000-0000a0000202"
CARD_ID = "00000000-0000-4000-8000-0000a0000303"

TENANCY_LEAK_NEEDLES = (
    "app.tenant_id",
    "row-level security",
    "ROW-LEVEL SECURITY",
    "console.*",
    "OperationalError",
    "QueryCanceled",
    "AdminShutdown",
    "InterfaceError",
    TENANT_B,
)


def _uuidv7() -> str:
    ms = int(datetime.now(timezone.utc).timestamp() * 1000)
    ent = uuid.uuid4().int & ((1 << 74) - 1)
    return str(
        uuid.UUID(
            int=(ms << 80)
            | (7 << 76)
            | (2 << 62)
            | ((ent >> 62) << 64)
            | (ent & ((1 << 62) - 1))
        )
    )


class _StubTx:
    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False


class _ElevatedCardCursor:
    def __init__(self, conn: "_ElevatedCardConn") -> None:
        self._conn = conn
        self._row = None
        self.rowcount = 1

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql, params=None) -> None:
        s = " ".join(str(sql).split())
        self.rowcount = 1
        if "SELECT spine.current_tenant()" in s:
            if self._conn.current_tenant_exc is not None:
                raise self._conn.current_tenant_exc
            self._row = (self._conn.session_tenant,)
        elif "FROM spine.tenants" in s:
            self._row = (1,)
        elif "FROM spine.operators" in s:
            self._row = (self._conn.handle,)
        elif "FROM spine.operator_roles" in s:
            self._row = (False,)
        elif "pg_try_advisory_xact_lock" in s:
            self._row = (True,)
        elif "FROM spine.operator_command_windows" in s:
            self._row = (True, self._conn.deadline)
        elif "FROM spine.operator_commands" in s:
            self._row = self._conn.stored_row
        elif "SELECT c.implicated_refs" in s:
            self._row = (self._conn.implicated_refs, self._conn.elevated)
        elif "FROM spine.cards" in s:
            self._row = (1,)
        elif "SELECT clock_timestamp() <" in s:
            self._row = (True,)
        elif "INSERT INTO spine.operator_commands" in s:
            self._conn.inserted.append(params)
            self.rowcount = 1
            self._row = None
        else:
            self._row = None

    def fetchone(self):
        return self._row


class _ElevatedCardConn:
    def __init__(
        self,
        *,
        session_tenant: str = TENANT_A,
        handle: str = "dean-rivera",
        implicated_refs=None,
        elevated: bool = True,
        stored_row=None,
        current_tenant_exc: BaseException | None = None,
    ) -> None:
        self.session_tenant = session_tenant
        self.handle = handle
        self.implicated_refs = implicated_refs
        self.elevated = elevated
        self.stored_row = stored_row
        self.current_tenant_exc = current_tenant_exc
        self.deadline = datetime.now(timezone.utc) + timedelta(hours=1)
        self.inserted: list = []

    def transaction(self):
        return _StubTx()

    def cursor(self):
        return _ElevatedCardCursor(self)


class OperatorCommandsAttackR1(unittest.TestCase):
    """Failing witnesses for PR #3810 Round 1 blocking findings."""

    def test_w63_elevated_card_implicated_refs_fail_closed_like_ledger(self):
        """Floor 2 / W6-3 & Ruling 312: corrupted/blank/invisible implicated_refs,
        non-Cf default-ignorable or internal control chars, and UUID-shaped
        handles aliased across UUID spellings must all return flat 404 on both
        POST .../not-campus (with X-Command-Id) and GET /api/console/commands/{id}."""
        cases = (
            ("corrupted-null-only", "dean-rivera", [None]),
            ("corrupted-spaces-only", "dean-rivera", ["   "]),
            ("corrupted-zwsp-only", "dean-rivera", ["\u200b"]),
            ("corrupted-braille-blank-only", "dean-rivera", ["\u2800"]),
            ("handle-braille-blank-suffix", "dean-rivera", ["dean-rivera\u2800"]),
            ("handle-hangul-filler-prefix", "dean-rivera", ["\u3164dean-rivera"]),
            ("handle-cgj-internal", "dean-rivera", ["dean\u034f-rivera"]),
            ("handle-variation-selector", "dean-rivera", ["dean\ufe0f-rivera"]),
            ("handle-internal-bel", "dean-rivera", ["dean\x07-rivera"]),
            ("op-uuid-braille-blank", "dean-rivera", [f"\u2800{OP_ID}"]),
            ("op-uuid-cgj-internal", "dean-rivera", [f"{OP_ID[:8]}\u034f{OP_ID[8:]}"]),
            ("uuid-handle-braced", HANDLE_UUID, [f"{{{HANDLE_UUID}}}"]),
            ("uuid-handle-compact-32hex", HANDLE_UUID, [HANDLE_UUID.replace("-", "")]),
            ("uuid-handle-urn-uuid", HANDLE_UUID, [f"urn:uuid:{HANDLE_UUID}"]),
            ("uuid-object-in-refs", "dean-rivera", [uuid.UUID(OP_ID)]),
        )
        for label, op_handle, refs in cases:
            with self.subTest(case=label):
                # Baseline parity: console.ledger already fails closed on every case.
                caller_parts, unparseable = console_ledger._collect_caller_claims(
                    op_handle, OP_ID, ()
                )
                with self.assertRaises(LookupError):
                    console_ledger._check_implicated_claims(
                        caller_parts=caller_parts,
                        has_unparseable_caller=unparseable,
                        implicated_refs=refs,
                        operators_iter=lambda h=op_handle: [(OP_ID, h)],
                    )

                operator = api_session.WitnessedOperator(
                    operator_id=OP_ID,
                    handle=op_handle,
                    display_name="Dean Rivera (fictional)",
                    tenant_id=TENANT_A,
                    campus="Meridian Ridge",
                )
                cmd_id = _uuidv7()
                writes: list = []
                post_conn = _ElevatedCardConn(
                    handle=op_handle, implicated_refs=refs, elevated=True,
                )
                stored_row = (
                    uuid.UUID(OP_ID),
                    uuid.UUID(CARD_ID),
                    "not-campus",
                    b"\x11" * 32,
                    "committed",
                    200,
                    {"disposed": "not_campus", "card_id": CARD_ID},
                    post_conn.deadline,
                )
                get_conn = _ElevatedCardConn(
                    handle=op_handle,
                    implicated_refs=refs,
                    elevated=True,
                    stored_row=stored_row,
                )

                @contextmanager
                def _post_conn(_c=post_conn):
                    yield _c

                @contextmanager
                def _get_conn(_c=get_conn):
                    yield _c

                with (
                    patch.dict(
                        api_app.app.dependency_overrides,
                        {api_session.require_operator: lambda op=operator: op},
                    ),
                    patch.dict(
                        os.environ,
                        {"SPINE_TENANT_ID": TENANT_A, "SPINE_DATABASE_URL": "dbname=example"},
                    ),
                    patch.object(console_api, "_conn", _post_conn),
                    patch.object(console_api, "_shield_conn", _post_conn),
                    patch.object(
                        console_api,
                        "dispose_not_campus",
                        side_effect=lambda *a, **kw: writes.append(kw),
                    ),
                    patch.object(api_oc, "_conn", _get_conn),
                ):
                    with TestClient(api_app.app) as client:
                        r_post = client.post(
                            f"/api/console/cards/{CARD_ID}/not-campus",
                            json={"reason": "Fictional disposition attempt."},
                            headers={api_oc.COMMAND_ID_HEADER: cmd_id},
                        )
                        r_get = client.get(f"/api/console/commands/{cmd_id}")

                self.assertEqual(r_post.status_code, 404, f"{label}: POST leaked {r_post.status_code} {r_post.text}")
                self.assertEqual(r_post.json(), {"detail": api_oc.REFUSAL_UNAVAILABLE})
                self.assertEqual(r_post.headers.get("Cache-Control"), "no-store")
                self.assertEqual(writes, [], f"{label}: implicated operator executed write")
                self.assertEqual(post_conn.inserted, [], f"{label}: stored command row for hidden card")

                self.assertEqual(r_get.status_code, 404, f"{label}: GET leaked {r_get.status_code} {r_get.text}")
                self.assertEqual(r_get.json(), {"detail": api_oc.REFUSAL_UNAVAILABLE})
                self.assertEqual(r_get.headers.get("Cache-Control"), "no-store")

    def test_transient_db_outage_in_assert_session_tenant_returns_503_not_409(self):
        """DD-052 / DD-053 / #2622: transient psycopg failures raised during
        `SELECT spine.current_tenant()` must answer HTTP 503 REFUSAL_UNKNOWN
        with `Cache-Control: no-store`, never HTTP 409 leaking RLS diagnostics."""
        operator = api_session.WitnessedOperator(
            operator_id=OP_ID,
            handle="dean-rivera",
            display_name="Dean Rivera (fictional)",
            tenant_id=TENANT_A,
            campus="Meridian Ridge",
        )
        cmd_id = _uuidv7()
        outages = (
            ("OperationalError", psycopg.OperationalError("connection dropped")),
            ("QueryCanceled", psycopg.errors.QueryCanceled("statement timeout")),
            ("InterfaceError", psycopg.InterfaceError("connection closed")),
            ("AdminShutdown", psycopg.errors.AdminShutdown("server restarting")),
        )
        for label, exc in outages:
            with self.subTest(outage=label):
                @contextmanager
                def _failing_conn(_e=exc):
                    yield _ElevatedCardConn(current_tenant_exc=_e)

                with (
                    patch.dict(
                        api_app.app.dependency_overrides,
                        {api_session.require_operator: lambda: operator},
                    ),
                    patch.dict(
                        os.environ,
                        {"SPINE_TENANT_ID": TENANT_A, "SPINE_DATABASE_URL": "dbname=example"},
                    ),
                    patch.object(console_api, "_conn", _failing_conn),
                    patch.object(console_api, "_shield_conn", _failing_conn),
                    patch.object(api_oc, "_conn", _failing_conn),
                ):
                    with TestClient(api_app.app) as client:
                        r_post = client.post(
                            f"/api/console/cards/{CARD_ID}/not-campus",
                            json={"reason": "Fictional building."},
                            headers={api_oc.COMMAND_ID_HEADER: cmd_id},
                        )
                        r_get = client.get(f"/api/console/commands/{cmd_id}")

                for method, resp in (("POST", r_post), ("GET", r_get)):
                    self.assertEqual(
                        resp.status_code,
                        503,
                        f"{label} {method} returned {resp.status_code} ({resp.text}) instead of 503",
                    )
                    self.assertEqual(resp.json(), {"detail": api_oc.REFUSAL_UNKNOWN})
                    self.assertEqual(resp.headers.get("Cache-Control"), "no-store")
                    for needle in TENANCY_LEAK_NEEDLES:
                        self.assertNotIn(needle, resp.text)

    def test_tenancy_mismatch_409_does_not_leak_foreign_tenant_or_rls_internals(self):
        """DD-053 / #2622: genuine TenancyContextError 409 on command-id routes
        must carry `Cache-Control: no-store` and never echo foreign tenant UUIDs
        or internal GUC/RLS diagnostic text."""
        operator = api_session.WitnessedOperator(
            operator_id=OP_ID,
            handle="dean-rivera",
            display_name="Dean Rivera (fictional)",
            tenant_id=TENANT_A,
            campus="Meridian Ridge",
        )
        cmd_id = _uuidv7()

        @contextmanager
        def _mismatch_conn():
            yield _ElevatedCardConn(session_tenant=TENANT_B)

        with (
            patch.dict(
                api_app.app.dependency_overrides,
                {api_session.require_operator: lambda: operator},
            ),
            patch.dict(
                os.environ,
                {"SPINE_TENANT_ID": TENANT_A, "SPINE_DATABASE_URL": "dbname=example"},
            ),
            patch.object(console_api, "_conn", _mismatch_conn),
            patch.object(console_api, "_shield_conn", _mismatch_conn),
            patch.object(api_oc, "_conn", _mismatch_conn),
        ):
            with TestClient(api_app.app) as client:
                r_post = client.post(
                    f"/api/console/cards/{CARD_ID}/not-campus",
                    json={"reason": "Fictional building."},
                    headers={api_oc.COMMAND_ID_HEADER: cmd_id},
                )
                r_get = client.get(f"/api/console/commands/{cmd_id}")

        for method, resp in (("POST", r_post), ("GET", r_get)):
            self.assertEqual(resp.status_code, 409, f"{method}: {resp.text}")
            self.assertEqual(resp.headers.get("Cache-Control"), "no-store")
            for needle in TENANCY_LEAK_NEEDLES:
                self.assertNotIn(needle, resp.text)

    def test_positive_controls_unimplicated_and_default_shield_still_succeed(self):
        """Negative control: unimplicated elevated cards and default-shield cards
        must still answer 200 on POST .../not-campus and GET /commands/{id}."""
        operator = api_session.WitnessedOperator(
            operator_id=OP_ID,
            handle="dean-rivera",
            display_name="Dean Rivera (fictional)",
            tenant_id=TENANT_A,
            campus="Meridian Ridge",
        )
        for label, refs, elevated in (
            ("unimplicated-elevated", ["example-second-seat"], True),
            ("implicated-default-shield", ["dean-rivera"], False),
        ):
            with self.subTest(control=label):
                cmd_id = _uuidv7()
                post_conn = _ElevatedCardConn(
                    handle=operator.handle, implicated_refs=refs, elevated=elevated,
                )
                stored_row = (
                    uuid.UUID(OP_ID),
                    uuid.UUID(CARD_ID),
                    "not-campus",
                    b"\x11" * 32,
                    "committed",
                    200,
                    {"disposed": "not_campus", "card_id": CARD_ID},
                    post_conn.deadline,
                )
                get_conn = _ElevatedCardConn(
                    handle=operator.handle,
                    implicated_refs=refs,
                    elevated=elevated,
                    stored_row=stored_row,
                )

                @contextmanager
                def _post_conn(_c=post_conn):
                    yield _c

                @contextmanager
                def _get_conn(_c=get_conn):
                    yield _c

                with (
                    patch.dict(
                        api_app.app.dependency_overrides,
                        {api_session.require_operator: lambda: operator},
                    ),
                    patch.dict(
                        os.environ,
                        {"SPINE_TENANT_ID": TENANT_A, "SPINE_DATABASE_URL": "dbname=example"},
                    ),
                    patch.object(console_api, "_conn", _post_conn),
                    patch.object(console_api, "_shield_conn", _post_conn),
                    patch.object(console_api, "dispose_not_campus", return_value=None),
                    patch.object(api_oc, "_conn", _get_conn),
                ):
                    with TestClient(api_app.app) as client:
                        r_post = client.post(
                            f"/api/console/cards/{CARD_ID}/not-campus",
                            json={"reason": "Fictional building."},
                            headers={api_oc.COMMAND_ID_HEADER: cmd_id},
                        )
                        r_get = client.get(f"/api/console/commands/{cmd_id}")
                self.assertEqual(r_post.status_code, 200, r_post.text)
                self.assertEqual(r_get.status_code, 200, r_get.text)


if __name__ == "__main__":
    unittest.main()
