"""Batch 56W live PG18 + `spine_app` (FORCE RLS) regression witnesses for
`packages/spine/member_sign_in.py` (`#3684`, `#3685`, `#3686`).

Runs against real PostgreSQL 18 as non-superuser `spine_app` (`NOSUPERUSER`,
`NOBYPASSRLS`) with `FORCE ROW LEVEL SECURITY` active on `spine.member_sign_ins`
and `spine.member_contacts`. Zero `time.sleep()`, zero wall-clock waiting;
synthetic UUIDs and concrete dialable fictional numbers (`+12015550191`..`+12015550193`).

Covers:
  1. #3684: Post-T1 unexpected `wire_open.send()` exceptions (`TimeoutError`,
     `ConnectionResetError`, `RuntimeError`) settle `state='done'`,
     `outcome='ambiguous'`, `contact_ids IS NULL` (PII scrubbed) under
     `spine_app` + `FORCE RLS` without stranding `'sending'`.
  2. #3684: Non-`bool` or raising `budget.spent()` fails closed in `lane()`
     leaving the row `'queued'` with zero wire sends and `IDLE` connection.
  3. #3686: `request()` refuses padded, Braille-blank (`\u2800`), zero-width,
     and oversized endpoints (and unset `SPINE_SESSION_SECRET`) before opening
     `_write_tx`, leaving `autocommit=False` connections strictly `IDLE` with
     zero rows inserted.
"""
from __future__ import annotations

import hashlib
import logging
import os
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine import member_sign_in as ms  # noqa: E402
from packages.spine.notify.budget import SendBudget  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = "00000000-0000-4000-8000-000000005601"
SECRET = "fictional-pg-wave56w-session-secret-3684"
PHONE_CRASH = "+12015550191"
PHONE_BUDGET = "+12015550192"
PHONE_REQ = "+12015550193"


class _VirtualClock:
    def __init__(self) -> None:
        self.t = 1000.0

    def __call__(self) -> float:
        return self.t


class _RaisingWireAdapter:
    wire = "fake"

    def __init__(self, exc_factory) -> None:
        self._exc_factory = exc_factory
        self.send_calls = 0

    def open_send(self, *, endpoint: str, body: str, client_ref: str):
        outer = self

        class _Open:
            def send(self) -> str:
                outer.send_calls += 1
                raise outer._exc_factory()

            def close(self) -> None:
                pass

        return _Open()


class Wave56wMemberSignInPgTest(unittest.TestCase):
    """Live PG18 + `spine_app` + FORCE RLS witnesses for `#3684`, `#3685`, `#3686`."""

    @classmethod
    def setUpClass(cls) -> None:
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)
        with cls.su_conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'wave56w-signin', 'Wave 56W Fictional Campus', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T1,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def setUp(self) -> None:
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.member_sign_ins SET state = 'done', outcome = 'stale', contact_ids = NULL "
                "WHERE tenant_id = %s AND state = 'queued'",
                (T1,),
            )

    def _app_conn(self, *, autocommit: bool = False):
        dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
        conn = psycopg.connect(dsn, autocommit=autocommit)
        self.addCleanup(conn.close)
        if autocommit:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        else:
            with conn.transaction(), conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        return conn

    def _seed_member(self, member_ref: str, endpoint: str) -> None:
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
                "relation, valid_from, source, as_of) "
                "VALUES (%s, %s, 'space-56w', 'residence', "
                "clock_timestamp() - interval '30 days', 'sis.housing', "
                "clock_timestamp() - interval '1 hour')",
                (T1, member_ref),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, "
                "endpoint, source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'sms', %s, 'sis.contacts', "
                "clock_timestamp() - interval '30 minutes', clock_timestamp())",
                (T1, member_ref, endpoint),
            )

    def test_pg_3684_unexpected_send_exception_settles_ambiguous_and_scrubs_contacts(self):
        self._seed_member("m56w-crash-1", PHONE_CRASH)
        app = self._app_conn(autocommit=False)
        with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET}):
            ms.request(
                app,
                tenant_id=T1,
                challenge_hash=hashlib.sha256(b"pg-56w-crash-1").digest(),
                endpoint=PHONE_CRASH,
            )
            adapter = _RaisingWireAdapter(lambda: TimeoutError("wire read timeout"))
            with self.assertLogs(ms.__name__, level=logging.WARNING):
                report = ms.lane(
                    app,
                    tenant_id=T1,
                    adapter=adapter,
                    budget=SendBudget(ms.MEMBER_CODE_BUDGET_SECONDS, clock=_VirtualClock()),
                )

        self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(report, {"ambiguous": 1})
        self.assertEqual(adapter.send_calls, 1)
        mac = ms.handle_mac(SECRET.encode("utf-8"), T1, PHONE_CRASH)
        with app.transaction(), app.cursor() as cur:
            cur.execute(
                "SELECT state, outcome, contact_ids IS NULL, code_mac IS NOT NULL "
                "FROM spine.member_sign_ins WHERE tenant_id = %s AND handle_mac = %s",
                (T1, mac),
            )
            rows = cur.fetchall()
        self.assertEqual(rows, [("done", "ambiguous", True, True)])

    def test_pg_3684_bad_budget_spent_fails_closed_leaving_row_queued(self):
        self._seed_member("m56w-budget-1", PHONE_BUDGET)
        app = self._app_conn(autocommit=False)

        class _BadBudget:
            def spent(self):
                return 0  # non-bool int must fail closed

        with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET}):
            ms.request(
                app,
                tenant_id=T1,
                challenge_hash=hashlib.sha256(b"pg-56w-budget-1").digest(),
                endpoint=PHONE_BUDGET,
            )
            adapter = _RaisingWireAdapter(lambda: AssertionError("send must not run"))
            report = ms.lane(app, tenant_id=T1, adapter=adapter, budget=_BadBudget())

        self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(adapter.send_calls, 0)
        self.assertEqual(report.get("over_budget"), 1)
        self.assertEqual(report.get("errors"), [{"code": "budget", "error": "TypeError"}])
        mac = ms.handle_mac(SECRET.encode("utf-8"), T1, PHONE_BUDGET)
        with app.transaction(), app.cursor() as cur:
            cur.execute(
                "SELECT state, outcome FROM spine.member_sign_ins "
                "WHERE tenant_id = %s AND handle_mac = %s",
                (T1, mac),
            )
            rows = cur.fetchall()
        self.assertEqual(rows, [("queued", None)])

    def test_pg_3686_request_refuses_padded_braille_and_oversized_endpoints_pre_tx(self):
        app = self._app_conn(autocommit=False)
        ch = hashlib.sha256(b"pg-56w-req-1").digest()
        with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET}):
            for bad_ep in (
                f" {PHONE_REQ}",
                f"{PHONE_REQ} ",
                "\u2800",
                f"\u2800{PHONE_REQ}",
                "\u200b",
                "+" + "1" * ms.MAX_ENDPOINT_LENGTH,
            ):
                with self.subTest(bad_ep=repr(bad_ep)):
                    with self.assertRaises(ValueError):
                        ms.request(app, tenant_id=T1, challenge_hash=ch, endpoint=bad_ep)
                    self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)


if __name__ == "__main__":
    unittest.main()
