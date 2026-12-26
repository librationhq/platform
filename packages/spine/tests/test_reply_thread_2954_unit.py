"""Zero-DB unit witnesses for [P2] #2954 in ``packages/spine/reply_thread.py``.

Drives ``reply_thread.thread``, ``reply_thread.provenance``, and
``reply_thread._THREAD_SQL`` with zero database connection (verified via
``road/suite.py list --tree . --no-database``). Live PG18 ``spine_app`` +
``FORCE RLS`` witnesses live in ``test_reply_thread_2954_pg.py``.

Failure modes witnessed:
  - FM-1 (#2954-1): ``thread()`` accepted non-``'sms'`` channels (such as
    ``'email'`` at ``state = 'dispatched'`` before MX SMTP 250 or bounce per
    §5.6a / ``0089``) and non-``str`` endpoints instead of refusing loudly with
    ``ValueError`` before touching the database; and ran SQL on blank/invisible/
    multiline/control/bidi ``str`` endpoints instead of short-circuiting to
    ``[]`` with zero DB calls and zero PII in logs (``THREADING NEVER BLOCKS A
    REPORT``).
  - FM-2 (#2954-2): ``_THREAD_SQL`` filtered only ``d.accepted_at > now() - %s``
    with no upper bound ``AND d.accepted_at <= clock_timestamp()`` and used
    transaction-start ``now()``, admitting future-dated rows indefinitely and
    evaluating stale transaction-start timestamps inside open transactions.
  - FM-3 (#2954-3): ``provenance()`` accepted non-``'sms'`` channels, arbitrary
    non-UUID / PII strings in ``delivery_id``, and arbitrary ``match`` values
    without validation or lowercase dashed UUID canonicalization.
  - FM-4 (#2954 P0 life-safety): ``POST /webhooks/sms/inbound`` passes
    untrusted ``body.from_number`` into ``reply_thread.thread()``; invalid
    single-line/visible/bidi/control ``from_number`` strings accepted by
    ``SmsInboundIn`` must return HTTP 200, call ``submit_report()``, omit
    ``notice_thread``, and log zero PII with zero edits to ``api/app.py``.

All fixtures use fictional data only (``555-01xx``, ``example.edu``).
"""
from __future__ import annotations

import logging
import os
import unittest
import uuid
from contextlib import nullcontext
from datetime import timedelta
from unittest import mock

from fastapi.testclient import TestClient

from packages.spine import reply_thread
from packages.spine.api import app as api_app

TENANT_ID = "00000000-0000-4000-8000-000000002954"
DELIVERY_ID_LOWER = "11111111-1111-4111-8111-111111112954"
DELIVERY_ID_UPPER = "AAAAAAAA-BBBB-4CCC-8DDD-EEEEEEEE2954"
DELIVERY_ID_UPPER_NORM = DELIVERY_ID_UPPER.lower()
NOTICE_ID = "22222222-2222-4222-8222-222222222954"
CARD_ID = "33333333-3333-4333-8333-333333332954"
PHONE_SMS = "+12015550151"
EMAIL_FICTIONAL = "fictional-member@example.edu"


class _SubStr(str):
    """Subclass of str to verify exact `type(x) is str` enforcement."""


class _SubUUID(uuid.UUID):
    """Subclass of uuid.UUID whose __str__ would spoof PII if unchecked."""

    def __str__(self) -> str:
        return EMAIL_FICTIONAL


class _RecordingConnection:
    def __init__(self):
        self.transactions = 0

    def transaction(self):
        self.transactions += 1
        return nullcontext()


class _RecordingCursor:
    def __init__(self, *, rows=(), tenant_id=TENANT_ID):
        self.connection = _RecordingConnection()
        self._rows = list(rows)
        self._tenant_id = tenant_id
        self.executed: list[tuple[str, object]] = []
        self._last_sql = ""

    def execute(self, sql, params=None):
        self.executed.append((sql, params))
        self._last_sql = sql

    def fetchone(self):
        if "spine.current_tenant()" in self._last_sql:
            return (self._tenant_id,)
        return (None,)

    def fetchall(self):
        return list(self._rows)


class ReplyThread2954ChannelAndEndpointTest(unittest.TestCase):
    """#2954-1: thread() enforces channel == 'sms' and visible str endpoint before DB."""

    def test_thread_refuses_email_and_non_sms_channels_with_zero_db_calls(self):
        bad_channels = (
            "email",
            "voice",
            "SMS",
            " sms",
            "sms ",
            "sms\n",
            "",
            None,
            123,
            True,
            b"sms",
            _SubStr("sms"),
            EMAIL_FICTIONAL,
        )
        for bad in bad_channels:
            with self.subTest(channel=bad):
                cur = _RecordingCursor(rows=[(DELIVERY_ID_LOWER, NOTICE_ID, CARD_ID)])
                with self.assertRaises(ValueError) as ctx:
                    reply_thread.thread(
                        cur,
                        tenant_id=TENANT_ID,
                        endpoint=PHONE_SMS,
                        channel=bad,  # type: ignore[arg-type]
                    )
                self.assertEqual(
                    cur.executed,
                    [("SELECT spine.current_tenant()", None)],
                    "must execute only session-tenant check and zero domain SQL on bad channel (#3294)",
                )
                self.assertEqual(
                    cur.connection.transactions,
                    1,
                    "must run tenancy check inside a single guarded transaction (#3294)",
                )
                self.assertNotIn(EMAIL_FICTIONAL, str(ctx.exception))

    def test_thread_refuses_non_str_endpoints_with_value_error_zero_db(self):
        non_str_endpoints = (
            None,
            12015550151,
            True,
            b"+12015550151",
            _SubStr(PHONE_SMS),
        )
        for bad in non_str_endpoints:
            with self.subTest(endpoint=repr(bad)):
                cur = _RecordingCursor(rows=[(DELIVERY_ID_LOWER, NOTICE_ID, CARD_ID)])
                with self.assertRaises(ValueError) as ctx:
                    reply_thread.thread(
                        cur,
                        tenant_id=TENANT_ID,
                        endpoint=bad,  # type: ignore[arg-type]
                        channel="sms",
                    )
                self.assertEqual(
                    cur.executed,
                    [("SELECT spine.current_tenant()", None)],
                    "must execute only session-tenant check and zero domain SQL on non-str endpoint (#3294)",
                )
                self.assertEqual(
                    cur.connection.transactions,
                    1,
                    "must run tenancy check inside a single guarded transaction (#3294)",
                )
                self.assertNotIn(PHONE_SMS, str(ctx.exception))

    def test_thread_skips_invalid_str_endpoints_with_empty_list_zero_db_and_zero_pii(self):
        invalid_str_endpoints = (
            "",
            "   ",
            "\t\n\r",
            "\u200b",
            "\u200d",
            "\ufeff",
            "\u00a0",
            "\u3000",
            f"{PHONE_SMS}\x00",
            f"{PHONE_SMS}\n",
            f"{PHONE_SMS}\r",
            f"{PHONE_SMS}\t",
            f"{PHONE_SMS}\x1b",
            f"{PHONE_SMS}\u2028",
            f"{PHONE_SMS}\u2029",
            f"{PHONE_SMS}\ud800",
            f"\u202a{PHONE_SMS}\u202c",
            f"\u2066{PHONE_SMS}\u2069",
            f"{PHONE_SMS}\u202e",
        )
        for bad in invalid_str_endpoints:
            with self.subTest(endpoint=repr(bad)):
                cur = _RecordingCursor(rows=[(DELIVERY_ID_LOWER, NOTICE_ID, CARD_ID)])
                records: list[logging.LogRecord] = []
                handler = logging.Handler(logging.DEBUG)
                handler.emit = records.append
                logger = logging.getLogger("packages.spine.reply_thread")
                logger.addHandler(handler)
                old_level = logger.level
                logger.setLevel(logging.DEBUG)
                try:
                    got = reply_thread.thread(
                        cur,
                        tenant_id=TENANT_ID,
                        endpoint=bad,
                        channel="sms",
                    )
                finally:
                    logger.removeHandler(handler)
                    logger.setLevel(old_level)

                self.assertEqual(got, [])
                self.assertEqual(
                    cur.executed,
                    [("SELECT spine.current_tenant()", None)],
                    "must execute only session-tenant check and zero domain SQL on invalid endpoint (#3294)",
                )
                self.assertEqual(
                    cur.connection.transactions,
                    1,
                    "must run tenancy check inside a single guarded transaction (#3294)",
                )
                self.assertEqual(len(records), 1)
                msg = records[0].getMessage()
                self.assertEqual(msg, "reply thread skipped: invalid_endpoint")
                self.assertNotIn(PHONE_SMS, msg)
                self.assertNotIn(PHONE_SMS[-7:], msg)
                if any(ch.isdigit() for ch in bad):
                    self.assertNotIn(bad, msg)

    def test_thread_accepts_sms_and_valid_endpoint_including_w5_hostile_ascii(self):
        hostile = ("+1555'\"\\--0183" + "x" * 32)[:32]
        for ep in (PHONE_SMS, hostile):
            with self.subTest(endpoint=ep):
                cur = _RecordingCursor(rows=[(DELIVERY_ID_LOWER, NOTICE_ID, CARD_ID)])
                got = reply_thread.thread(
                    cur, tenant_id=TENANT_ID, endpoint=ep, channel="sms"
                )
                self.assertEqual(
                    got,
                    [
                        {
                            "delivery_id": DELIVERY_ID_LOWER,
                            "notice_id": NOTICE_ID,
                            "card_id": CARD_ID,
                            "match": "exact",
                        }
                    ],
                )
                self.assertEqual(cur.connection.transactions, 1)


class ReplyThread2954WindowUpperBoundSqlTest(unittest.TestCase):
    """#2954-2: _THREAD_SQL uses clock_timestamp() for both lower and upper bounds."""

    def test_thread_sql_uses_clock_timestamp_with_lower_and_upper_bounds(self):
        sql = " ".join(reply_thread._THREAD_SQL.split())
        self.assertNotIn(
            "now()",
            sql,
            "_THREAD_SQL must not use transaction-start now()",
        )
        self.assertIn(
            "d.accepted_at > clock_timestamp() - %s",
            sql,
            "_THREAD_SQL must anchor the 72h lower bound on clock_timestamp()",
        )
        self.assertIn(
            "d.accepted_at <= clock_timestamp()",
            sql,
            "_THREAD_SQL must exclude future-dated accepted_at rows via upper bound",
        )

    def test_thread_sql_preserves_parameter_binding_and_w5_patch_hook(self):
        cur = _RecordingCursor(rows=[])
        reply_thread.thread(
            cur, tenant_id=TENANT_ID, endpoint=PHONE_SMS, channel="sms"
        )
        thread_calls = [
            (sql, params)
            for sql, params in cur.executed
            if "FROM spine.delivery_projections" in sql
        ]
        self.assertEqual(len(thread_calls), 1)
        sql, params = thread_calls[0]
        self.assertEqual(sql.count("%s"), len(params))
        self.assertEqual(params[-1], timedelta(hours=72))
        patched = reply_thread._THREAD_SQL.replace(
            "d.accepted_at", "d.no_such_column", 1
        )
        self.assertIn("d.no_such_column > clock_timestamp() - %s", patched)


class ReplyThread2954ProvenanceValidationTest(unittest.TestCase):
    """#2954-3: provenance() validates channel, canonical UUID delivery_id, and match."""

    def test_provenance_refuses_non_sms_channel_even_when_threads_empty(self):
        bad_channels = (
            "email",
            "voice",
            "SMS",
            " sms",
            "sms ",
            "",
            None,
            123,
            b"sms",
            _SubStr("sms"),
            EMAIL_FICTIONAL,
        )
        for bad in bad_channels:
            with self.subTest(channel=bad):
                with self.assertRaises(ValueError) as ctx:
                    reply_thread.provenance([], channel=bad)  # type: ignore[arg-type]
                self.assertNotIn(EMAIL_FICTIONAL, str(ctx.exception))
                with self.assertRaises(ValueError):
                    reply_thread.provenance(
                        [{"delivery_id": DELIVERY_ID_LOWER, "match": "exact"}],
                        channel=bad,  # type: ignore[arg-type]
                    )

    def test_provenance_empty_sms_returns_empty_dict_and_refuses_non_sequence(self):
        self.assertEqual(reply_thread.provenance([], channel="sms"), {})
        self.assertEqual(reply_thread.provenance((), channel="sms"), {})  # type: ignore[arg-type]
        for bad_threads in (
            None,
            "not-a-list",
            {"delivery_id": DELIVERY_ID_LOWER, "match": "exact"},
            123,
            True,
            {DELIVERY_ID_LOWER},
        ):
            with self.subTest(threads=bad_threads):
                with self.assertRaises(ValueError):
                    reply_thread.provenance(bad_threads, channel="sms")  # type: ignore[arg-type]

    def test_provenance_refuses_malformed_entry_shapes(self):
        bad_entries = (
            None,
            "not-a-dict",
            [DELIVERY_ID_LOWER, "exact"],
            {},
            {"delivery_id": DELIVERY_ID_LOWER},
            {"match": "exact"},
        )
        for entry in bad_entries:
            with self.subTest(entry=entry):
                with self.assertRaises(ValueError):
                    reply_thread.provenance([entry], channel="sms")  # type: ignore[list-item]

    def test_provenance_canonicalizes_uuid_objects_and_uppercase_uuid_strings(self):
        uid_obj = uuid.UUID(DELIVERY_ID_LOWER)
        got = reply_thread.provenance(
            [
                {"delivery_id": uid_obj, "notice_id": NOTICE_ID, "card_id": CARD_ID, "match": "exact"},
                {"delivery_id": DELIVERY_ID_UPPER, "match": "exact"},
                {"delivery_id": DELIVERY_ID_LOWER, "match": "exact"},
            ],
            channel="sms",
        )
        self.assertEqual(
            got,
            {
                "notice_thread": {
                    "channel": "sms",
                    "deliveries": [
                        DELIVERY_ID_LOWER,
                        DELIVERY_ID_UPPER_NORM,
                        DELIVERY_ID_LOWER,
                    ],
                    "matches": ["exact", "exact", "exact"],
                    "sender_verified": False,
                }
            },
        )
        self.assertIs(got["notice_thread"]["sender_verified"], False)

    def test_provenance_refuses_non_uuid_pii_and_non_canonical_delivery_ids(self):
        bad_ids = (
            PHONE_SMS,
            EMAIL_FICTIONAL,
            "not-a-uuid",
            "",
            "   ",
            f"urn:uuid:{DELIVERY_ID_LOWER}",
            f"{{{DELIVERY_ID_LOWER}}}",
            DELIVERY_ID_LOWER.replace("-", ""),
            "1111-11111111-4111-8111-111111112954",
            f"{DELIVERY_ID_LOWER}\n",
            f" {DELIVERY_ID_LOWER}",
            f"{DELIVERY_ID_LOWER} ",
            f"{DELIVERY_ID_LOWER}\x00",
            None,
            12345,
            True,
            DELIVERY_ID_LOWER.encode("ascii"),
            _SubStr(DELIVERY_ID_LOWER),
            _SubUUID(DELIVERY_ID_LOWER),
        )
        for bad_id in bad_ids:
            with self.subTest(delivery_id=repr(bad_id)):
                with self.assertRaises(ValueError) as ctx:
                    reply_thread.provenance(
                        [{"delivery_id": bad_id, "match": "exact"}],
                        channel="sms",
                    )
                self.assertNotIn(PHONE_SMS, str(ctx.exception))
                self.assertNotIn(EMAIL_FICTIONAL, str(ctx.exception))

    def test_provenance_refuses_non_exact_match_values(self):
        bad_matches = (
            "fuzzy",
            "prefix",
            "EXACT",
            " exact",
            "exact ",
            "exact\n",
            "",
            None,
            True,
            1,
            b"exact",
            _SubStr("exact"),
            EMAIL_FICTIONAL,
        )
        for bad_match in bad_matches:
            with self.subTest(match=repr(bad_match)):
                with self.assertRaises(ValueError) as ctx:
                    reply_thread.provenance(
                        [{"delivery_id": DELIVERY_ID_LOWER, "match": bad_match}],
                        channel="sms",
                    )
                self.assertNotIn(EMAIL_FICTIONAL, str(ctx.exception))


class SmsInbound2954NonBlockingThreadTest(unittest.TestCase):
    """#2954 P0 life-safety: invalid untrusted from_number values accepted by
    SmsInboundIn must never HTTP-500 or drop an inbound SMS report."""

    def _run_inbound(self, *, sender: str, text: str, thread_rows=()):
        submitted: list[dict] = []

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
                    return (False,)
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
            submitted.append(kwargs)
            return {"disposition": "admitted", "card_id": CARD_ID}

        records: list[logging.LogRecord] = []
        handler = logging.Handler(logging.DEBUG)
        handler.emit = records.append
        root = logging.getLogger()
        old_level = root.level
        root.addHandler(handler)
        root.setLevel(logging.DEBUG)
        try:
            with (
                mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}),
                mock.patch.object(api_app, "_conn", return_value=_StubConn()),
                mock.patch.object(api_app, "submit_report", side_effect=_fake_submit),
                mock.patch.object(api_app, "_safety_line_elevated", return_value=False),
                TestClient(api_app.app, raise_server_exceptions=False) as client,
            ):
                resp = client.post(
                    "/webhooks/sms/inbound",
                    json={"from_number": sender, "body": text},
                )
        finally:
            root.removeHandler(handler)
            root.setLevel(old_level)
        return resp, submitted, records

    def test_inbound_sms_survives_all_14_adversarial_from_numbers_plus_normal_control(self):
        emergency_text = "911 fire in dorm"
        adversarial_from_numbers = (
            "     ",
            "\u200b\u200b\u200b\u200b\u200b",
            "\ufeff\ufeff\ufeff\ufeff\ufeff",
            "\u00a0\u00a0\u00a0\u00a0\u00a0",
            "\u3000\u3000\u3000\u3000\u3000",
            f"{PHONE_SMS}\n",
            f"{PHONE_SMS}\r",
            f"{PHONE_SMS}\t",
            f"{PHONE_SMS}\x1b",
            f"{PHONE_SMS}\u2028",
            f"{PHONE_SMS}\u2029",
            f"\u202a{PHONE_SMS}\u202c",
            f"\u2066{PHONE_SMS}\u2069",
            f"\u202e{PHONE_SMS}",
        )
        self.assertEqual(len(adversarial_from_numbers), 14)

        for sender in adversarial_from_numbers:
            with self.subTest(from_number=repr(sender)):
                resp, submitted, records = self._run_inbound(
                    sender=sender,
                    text=emergency_text,
                    thread_rows=[(DELIVERY_ID_LOWER, NOTICE_ID, CARD_ID)],
                )
                self.assertEqual(resp.status_code, 200, resp.text)
                self.assertIs(resp.json()["emergency_redirect"], True)
                self.assertEqual(len(submitted), 1, "submit_report must be called")
                self.assertEqual(submitted[0]["content_text"], emergency_text)
                self.assertEqual(submitted[0]["reporter_ref"], sender)
                self.assertNotIn("notice_thread", submitted[0]["provenance"])

                rt_warnings = [
                    r for r in records
                    if r.name == "packages.spine.reply_thread" and r.levelno == logging.WARNING
                ]
                self.assertEqual(
                    len(rt_warnings),
                    1,
                    [r.getMessage() for r in rt_warnings],
                )
                self.assertEqual(
                    rt_warnings[0].getMessage(),
                    "reply thread skipped: invalid_endpoint",
                )

                secrets = (PHONE_SMS, PHONE_SMS[-7:], emergency_text, "fire in dorm")
                for rec in records:
                    rendered = rec.getMessage() + repr(rec.args)
                    for secret in secrets:
                        self.assertNotIn(secret, rendered)
                    if any(ch.isdigit() for ch in sender):
                        self.assertNotIn(sender, rendered)

        # Normal control: valid SMS sender threads cleanly with zero warnings.
        resp, submitted, records = self._run_inbound(
            sender=PHONE_SMS,
            text=emergency_text,
            thread_rows=[(DELIVERY_ID_LOWER, NOTICE_ID, CARD_ID)],
        )
        self.assertEqual(resp.status_code, 200, resp.text)
        self.assertIs(resp.json()["emergency_redirect"], True)
        self.assertEqual(len(submitted), 1)
        self.assertEqual(
            submitted[0]["provenance"].get("notice_thread"),
            {
                "channel": "sms",
                "deliveries": [DELIVERY_ID_LOWER],
                "matches": ["exact"],
                "sender_verified": False,
            },
        )
        rt_warnings = [
            r for r in records
            if r.name == "packages.spine.reply_thread" and r.levelno == logging.WARNING
        ]
        self.assertEqual(rt_warnings, [])


if __name__ == "__main__":
    unittest.main()
