"""Zero-DB unit witnesses for [P0] #2717 (W6-3 reporter-shield leak) and
[P1] #2718 (carrier-failed SMS delivery threading) in ``packages/spine/reply_thread.py``.

Drives ``reply_thread.thread``, ``reply_thread.provenance``, and
``POST /webhooks/sms/inbound`` with zero database connection (verified via
``road.suite.no_database``). Live PG18 ``spine_app`` + ``FORCE RLS`` proof
lives in ``test_reply_thread_2717_2718_pg.py``.

Failure modes witnessed:
  - FM-1 (#2717): ``_THREAD_SQL`` omitted ``spine.cards`` and ``spine.reports``
    shield filtering, allowing deliveries for notices on elevated cards
    (``spine.reports.shield_level <> 'default'``) to thread into ordinary
    inbound SMS reports and leak elevated-card existence to implicated seats.
  - FM-2 (#2717): ``_THREAD_SQL`` did not check ``spine.cards.implicated_refs``,
    the W6-3 presumptive implicated-chain belt recorded by routing refusal.
  - FM-3 (#2718): ``_THREAD_SQL`` filtered only on write-once ``0089``
    ``d.accepted_at > now() - %s`` with no ``d.state`` whitelist, falsely
    threading carrier-failed (``failed``), ambiguous (``outcome_ambiguous``),
    suppressed (``endpoint_suppressed``), ``sending``, and ``queued`` rows.
  - FM-4: ``reply_thread.thread`` must fail closed to ``[]`` on DB errors
    without leaking sender endpoints, tenant ids, or delivery ids in logs,
    and keep ``test_reply_thread.py`` W5's ``d.accepted_at`` patch hook valid.

All fixtures use fictional data only (``555-01xx``).
"""
from __future__ import annotations

import logging
import os
import re
import unittest
from contextlib import nullcontext
from datetime import timedelta
from unittest import mock

from fastapi.testclient import TestClient

from packages.spine import reply_thread
from packages.spine.api import app as app_mod
from packages.spine.notify.aggregate_cap import DELIVERY_STATES_0070

TENANT_ID = "00000000-0000-4000-8000-000000000271"
DELIVERY_ID = "11111111-1111-4111-8111-111111111111"
NOTICE_ID = "22222222-2222-4222-8222-222222222222"
CARD_ID = "33333333-3333-4333-8333-333333333333"
PHONE_A = "+12015550131"
PHONE_B = "+12015550132"

EXPECTED_THREADABLE = frozenset({
    "dispatched",
    "gateway_accepted",
    "carrier_delivered",
    "confirmed_read",
})
EXPECTED_EXCLUDED = frozenset({
    "failed",
    "outcome_ambiguous",
    "endpoint_suppressed",
    "sending",
    "queued",
})


class _RecordingConnection:
    def __init__(self):
        self.transactions = 0

    def transaction(self):
        self.transactions += 1
        return nullcontext()


class _RecordingCursor:
    def __init__(self, *, rows=(), tenant_id=TENANT_ID, raise_on_thread=None):
        self.connection = _RecordingConnection()
        self._rows = list(rows)
        self._tenant_id = tenant_id
        self._raise_on_thread = raise_on_thread
        self.executed: list[tuple[str, object]] = []
        self._last_sql = ""

    def execute(self, sql, params=None):
        self.executed.append((sql, params))
        self._last_sql = sql
        if "FROM spine.delivery_projections" in sql and self._raise_on_thread is not None:
            raise self._raise_on_thread

    def fetchone(self):
        if "spine.current_tenant()" in self._last_sql:
            return (self._tenant_id,)
        return (False,)

    def fetchall(self):
        return list(self._rows)


class ReplyThread2717ShieldSqlTest(unittest.TestCase):
    """#2717: elevated cards and W6-3 implicated cards must be excluded in SQL."""

    def test_sql_joins_cards_and_excludes_elevated_reports(self):
        sql = " ".join(reply_thread._THREAD_SQL.split())
        self.assertRegex(
            sql,
            r"JOIN\s+spine\.cards\s+c\s+ON\s+c\.tenant_id\s*=\s*n\.tenant_id\s+AND\s+c\.card_id\s*=\s*n\.card_id",
            "_THREAD_SQL must INNER JOIN spine.cards on (tenant_id, card_id)",
        )
        self.assertIn(
            "c.tenant_id = %s",
            sql,
            "_THREAD_SQL must bind c.tenant_id explicitly alongside RLS",
        )
        self.assertRegex(
            sql,
            r"NOT\s+EXISTS\s*\(\s*SELECT\s+1\s+FROM\s+spine\.reports\s+r\s+WHERE\s+r\.tenant_id\s*=\s*c\.tenant_id\s+AND\s+r\.card_id\s*=\s*c\.card_id\s+AND\s+r\.shield_level\s+(?:IS\s+DISTINCT\s+FROM|<>)\s+'default'\s*\)",
            "_THREAD_SQL must fail-closed exclude any card having a non-default shield_level report",
        )

    def test_sql_also_excludes_cards_with_implicated_refs(self):
        sql = " ".join(reply_thread._THREAD_SQL.split())
        self.assertRegex(
            sql,
            r"c\.implicated_refs\s+IS\s+NULL\s+OR\s+cardinality\(c\.implicated_refs\)\s*=\s*0",
            "_THREAD_SQL must exclude cards with W6-3 presumptive implicated_refs",
        )

    def test_thread_binds_three_tenant_ids_and_returns_exact_match_shape(self):
        cur = _RecordingCursor(rows=[(DELIVERY_ID, NOTICE_ID, CARD_ID)])
        got = reply_thread.thread(
            cur, tenant_id=TENANT_ID, endpoint=PHONE_A, channel="sms"
        )
        self.assertEqual(
            got,
            [
                {
                    "delivery_id": DELIVERY_ID,
                    "notice_id": NOTICE_ID,
                    "card_id": CARD_ID,
                    "match": "exact",
                }
            ],
        )
        thread_calls = [
            (sql, params)
            for sql, params in cur.executed
            if "FROM spine.delivery_projections" in sql
        ]
        self.assertEqual(len(thread_calls), 1)
        sql, params = thread_calls[0]
        self.assertEqual(sql.count("%s"), len(params))
        self.assertEqual(params[:3], (TENANT_ID, TENANT_ID, TENANT_ID))
        self.assertEqual(params[3], "sms")
        self.assertEqual(params[4], PHONE_A)
        self.assertEqual(params[-1], timedelta(hours=72))


class ReplyThread2718DeliveryStateWhitelistTest(unittest.TestCase):
    """#2718: only post-accept active/delivered states may thread."""

    def test_threadable_states_partitions_all_0070_states_exactly(self):
        self.assertTrue(
            hasattr(reply_thread, "THREADABLE_STATES"),
            "reply_thread must export THREADABLE_STATES whitelist",
        )
        actual = frozenset(reply_thread.THREADABLE_STATES)
        self.assertEqual(actual, EXPECTED_THREADABLE)
        self.assertEqual(DELIVERY_STATES_0070 - actual, EXPECTED_EXCLUDED)
        for bad in EXPECTED_EXCLUDED:
            self.assertNotIn(bad, actual)

    def test_thread_sql_and_params_enforce_state_whitelist(self):
        cur = _RecordingCursor(rows=[])
        got = reply_thread.thread(
            cur, tenant_id=TENANT_ID, endpoint=PHONE_B, channel="sms"
        )
        self.assertEqual(got, [])
        thread_calls = [
            (sql, params)
            for sql, params in cur.executed
            if "FROM spine.delivery_projections" in sql
        ]
        self.assertEqual(len(thread_calls), 1)
        sql, params = thread_calls[0]
        self.assertIn("d.state = ANY(%s)", sql)
        self.assertEqual(params[5], list(reply_thread.THREADABLE_STATES))
        self.assertNotIn("failed", params[5])
        self.assertNotIn("outcome_ambiguous", params[5])
        self.assertNotIn("endpoint_suppressed", params[5])
        self.assertNotIn("sending", params[5])
        self.assertNotIn("queued", params[5])

    def test_w5_accepted_at_patch_hook_remains_intact(self):
        patched = reply_thread._THREAD_SQL.replace(
            "d.accepted_at", "d.no_such_column", 1
        )
        self.assertIn("d.no_such_column > clock_timestamp() - %s", patched)

    def test_error_returns_empty_and_logs_class_only(self):
        cur = _RecordingCursor(
            raise_on_thread=RuntimeError(f"boom {PHONE_A} {TENANT_ID} {DELIVERY_ID}")
        )
        records = []
        handler = logging.Handler(logging.DEBUG)
        handler.emit = records.append
        logger = logging.getLogger("packages.spine.reply_thread")
        logger.addHandler(handler)
        old_level = logger.level
        logger.setLevel(logging.DEBUG)
        try:
            got = reply_thread.thread(
                cur, tenant_id=TENANT_ID, endpoint=PHONE_A, channel="sms"
            )
        finally:
            logger.removeHandler(handler)
            logger.setLevel(old_level)
        self.assertEqual(got, [])
        self.assertEqual(len(records), 1)
        msg = records[0].getMessage()
        self.assertIn("RuntimeError", msg)
        for secret in (PHONE_A, TENANT_ID, DELIVERY_ID):
            self.assertNotIn(secret, msg)


class SmsInboundProvenanceZeroDbTest(unittest.TestCase):
    """Verify sms_inbound omits notice_thread when thread() excludes a delivery."""

    def _run_sms_inbound(self, thread_rows):
        captured = {}

        class _StubCursor:
            def __init__(self, conn):
                self.connection = conn
                self._last = ""

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

            def execute(self, sql, params=None):
                self._last = sql

            def fetchone(self):
                if "spine.current_tenant()" in self._last:
                    return (TENANT_ID,)
                if "EXISTS(SELECT 1 FROM spine.member_contacts" in self._last:
                    return (True,)
                return (None,)

            def fetchall(self):
                return list(thread_rows)

        class _StubConn:
            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

            def transaction(self):
                return nullcontext()

            def cursor(self):
                return _StubCursor(self)

        def _fake_submit(conn, **kwargs):
            captured["provenance"] = kwargs["provenance"]
            return {"disposition": "admitted", "card_id": CARD_ID}

        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}),
            mock.patch.object(app_mod, "_conn", return_value=_StubConn()),
            mock.patch.object(app_mod, "submit_report", side_effect=_fake_submit),
            mock.patch.object(app_mod, "_safety_line_elevated", return_value=False),
            TestClient(app_mod.app) as client,
        ):
            resp = client.post(
                "/webhooks/sms/inbound",
                json={"from_number": PHONE_A, "body": "the stairwell bulb is out"},
            )
        self.assertEqual(resp.status_code, 200, resp.text)
        return captured["provenance"]

    def test_empty_thread_result_omits_notice_thread_from_provenance(self):
        prov = self._run_sms_inbound(thread_rows=[])
        self.assertNotIn("notice_thread", prov)
        self.assertIs(prov["endpoint_matched"], True)

    def test_admitted_thread_result_seals_notice_thread_with_sender_unverified(self):
        prov = self._run_sms_inbound(thread_rows=[(DELIVERY_ID, NOTICE_ID, CARD_ID)])
        self.assertEqual(
            prov["notice_thread"],
            {
                "channel": "sms",
                "deliveries": [DELIVERY_ID],
                "matches": ["exact"],
                "sender_verified": False,
            },
        )


if __name__ == "__main__":
    unittest.main()
