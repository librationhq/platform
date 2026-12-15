"""Live PG18 ``spine_app`` + ``FORCE RLS`` witnesses for [P2] #2954 in
``packages/spine/reply_thread.py``.

Uses ``db_util.start_db()``, non-superuser ``spine_app`` connections under
``FORCE ROW LEVEL SECURITY``, real ``POST /webhooks/sms/inbound`` requests,
and ``fold_staging`` to prove:

1. (#2954-1) ``reply_thread.thread`` refuses ``channel='email'`` (including an
   in-window email row at ``state = 'dispatched'``), ``channel='voice'``, and
   non-``str`` endpoints with ``ValueError`` before executing SQL; short-circuits
   blank/invisible/control/bidi ``str`` endpoints to ``[]`` without touching the
   DB so ``POST /webhooks/sms/inbound`` never blocks or HTTP-500s on an untrusted
   sender; and SMS threading never returns an email ``'dispatched'`` row even
   when the same endpoint string appears on both channels.
2. (#2954-2) Future-dated ``accepted_at`` rows (e.g. ``clock_timestamp() +
   interval '1 hour'``) are excluded from ``reply_thread.thread`` under
   ``spine_app`` + ``FORCE RLS`` and omitted from sealed ``report.received``
   provenance; and inside an open transaction where ``now()`` stays frozen
   while ``clock_timestamp()`` advances past ``pg_sleep(0.35)``, both the
   72-hour lower bound and the upper bound evaluate against live
   ``clock_timestamp()``.
3. (#2954-3) ``reply_thread.provenance`` accepts real ``spine_app`` ``thread``
   output and refuses non-``'sms'`` channel, non-UUID/PII ``delivery_id``, and
   ``match != 'exact'`` loudly with ``ValueError``.

All fixtures use fictional data only (``555-01xx``, ``example.edu``).
"""
from __future__ import annotations

import json
import os
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

import psycopg
from fastapi.testclient import TestClient
from psycopg.conninfo import make_conninfo

from packages.spine import reply_thread
from packages.spine.api.app import SMS_SAFETY_LINE, app
from packages.spine.intake import damper
from packages.spine.notify.compose import record_approval
from packages.spine.notify.draft import assess_and_draft
from packages.spine.notify.send import run_send
from packages.spine.store.fold import fold_staging
from packages.spine.tests import db_util

T1 = db_util.TENANT
RELEASE = "reply-thread-2954-graph/v1"
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
SPACES = ("scope", "future", "open-tx", "prov")


class _FakeSmsAdapter:
    wire = "fake"

    def send(self, *, endpoint, body, client_ref):
        return f"SM-{client_ref}"


def _app_conn(tenant_id: str = T1, *, autocommit: bool = True):
    """Connection running as non-superuser ``spine_app`` under FORCE RLS."""
    dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
    conn = psycopg.connect(dsn, autocommit=autocommit)
    if autocommit:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
    return conn


class ReplyThread2954PgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        env = mock.patch.dict(
            os.environ,
            {
                "SPINE_DATABASE_URL": db_util.DSN,
                "SPINE_TENANT_ID": T1,
            },
        )
        env.start()
        cls.addClassCleanup(env.stop)
        cap = mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 10000})
        cap.start()
        cls.addClassCleanup(cap.stop)
        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.app_conn = _app_conn(T1, autocommit=True)
        cls.addClassCleanup(cls.app_conn.close)
        cls.contacted: set[str] = set()
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1"
            )
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s, 'graph', 'founder (2954)', "
                "'2026-08-06', 'fictional reply-thread 2954 campus')",
                (RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s, %s, %s, %s)",
                (
                    T1,
                    RELEASE,
                    ontology,
                    '{"source":"synthetic fixture","ingestion_run":"2954"}',
                ),
            )
            for sfx in SPACES:
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s, %s, %s, %s, 'space', %s, 'asserted_fact', "
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, RELEASE, ontology, f"space-2954-{sfx}", f"Thread Hall {sfx}"),
                )

    def _seed_notice(self, sfx: str, people: list[tuple[str, str]]) -> tuple[str, str, list[tuple]]:
        space = f"space-2954-{sfx}"
        with self.conn.cursor() as cur:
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
                "VALUES (%s, %s, 'member_web', 'fictional-reporter@example.edu', "
                "'authenticated_member', 'default', 'fictional fixture report', %s, "
                "'normal', %s)",
                (T1, card_id, json.dumps({"source": "member_web"}), NOW),
            )
            for ref, phone in people:
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                    (
                        T1,
                        ref,
                        space,
                        NOW - timedelta(days=30),
                        NOW - timedelta(hours=1),
                        NOW,
                    ),
                )
                if ref not in self.contacted:
                    self.contacted.add(ref)
                    cur.execute(
                        "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                        "channel, endpoint, source, as_of, mirrored_at) "
                        "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s)",
                        (T1, ref, phone, NOW - timedelta(hours=1), NOW),
                    )
        drafted = assess_and_draft(
            self.conn,
            tenant_id=T1,
            card_id=card_id,
            entities=[space],
            owner_ref="ops-lead",
            now=NOW,
        )
        record_approval(
            self.conn,
            tenant_id=T1,
            notice_id=drafted["notice_id"],
            approver_ref="dean-rivera",
            reason="fictional notice affecting Thread Hall",
        )
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref) "
                "VALUES (%s, 'notice.dispatch', %s) RETURNING outbox_id",
                (T1, json.dumps({"notice_id": drafted["notice_id"]})),
            )
            outbox_id = str(cur.fetchone()[0])
        run_send(
            self.conn,
            tenant_id=T1,
            outbox_id=outbox_id,
            claimant=f"w-2954-{sfx}",
            adapter=_FakeSmsAdapter(),
        )
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT delivery_id::text, endpoint, accepted_at, state "
                "FROM spine.delivery_projections WHERE tenant_id = %s "
                "AND notice_id = %s AND channel = 'sms' ORDER BY recipient_ref",
                (T1, drafted["notice_id"]),
            )
            rows = cur.fetchall()
        return card_id, drafted["notice_id"], rows

    def _insert_delivery_sql_ts(
        self,
        notice_id: str,
        recipient_ref: str,
        *,
        channel: str,
        endpoint: str,
        state: str,
        accepted_sql: str,
        accepted_params: tuple = (),
    ) -> str:
        with self.conn.cursor() as cur:
            cur.execute(
                f"INSERT INTO spine.delivery_projections "
                f"(tenant_id, notice_id, recipient_ref, channel, endpoint, state, accepted_at) "
                f"VALUES (%s, %s, %s, %s, %s, %s, {accepted_sql}) "
                f"RETURNING delivery_id::text",
                (T1, notice_id, recipient_ref, channel, endpoint, state, *accepted_params),
            )
            return cur.fetchone()[0]

    def _thread_as_spine_app(self, endpoint: str, *, channel: str = "sms") -> list[dict]:
        with self.app_conn.cursor() as cur:
            cur.execute("SELECT current_user")
            self.assertEqual(cur.fetchone()[0], "spine_app")
            return reply_thread.thread(
                cur, tenant_id=T1, endpoint=endpoint, channel=channel
            )

    def _latest_report_and_sealed(self, sender: str) -> tuple[str, dict, dict]:
        fold_staging(self.conn, tenant_id=T1)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT card_id::text, provenance FROM spine.reports "
                "WHERE tenant_id = %s AND reporter_ref = %s "
                "ORDER BY received_at DESC, report_id DESC LIMIT 1",
                (T1, sender),
            )
            card_id, prov = cur.fetchone()
            cur.execute(
                "SELECT payload FROM spine.events WHERE tenant_id = %s "
                "AND card_id = %s AND literal = 'report.received'",
                (T1, card_id),
            )
            sealed_rows = cur.fetchall()
        self.assertEqual(len(sealed_rows), 1)
        return card_id, prov, sealed_rows[0][0]

    # ── #2954-1: SMS-only scope & email 'dispatched' refusal ──────────

    def test_2954_1_email_dispatched_and_non_sms_channels_refused_under_spine_app(self):
        sms_phone = "+12015550151"
        email_addr = "fictional-2954@example.edu"
        _card, notice_id, sms_rows = self._seed_notice(
            "scope", [("rt-2954-scope-sms", sms_phone)]
        )
        sms_delivery_id = sms_rows[0][0]

        # Seed email 'dispatched' (before MX SMTP 250) and email 'gateway_accepted' rows,
        # plus an email 'dispatched' row sharing the SMS endpoint string.
        self._insert_delivery_sql_ts(
            notice_id,
            "rt-2954-email-disp",
            channel="email",
            endpoint=email_addr,
            state="dispatched",
            accepted_sql="clock_timestamp() - interval '5 minutes'",
        )
        self._insert_delivery_sql_ts(
            notice_id,
            "rt-2954-email-acc",
            channel="email",
            endpoint=email_addr,
            state="gateway_accepted",
            accepted_sql="clock_timestamp() - interval '4 minutes'",
        )
        self._insert_delivery_sql_ts(
            notice_id,
            "rt-2954-email-same-ep",
            channel="email",
            endpoint=sms_phone,
            state="dispatched",
            accepted_sql="clock_timestamp() - interval '3 minutes'",
        )

        with self.assertRaises(ValueError):
            self._thread_as_spine_app(email_addr, channel="email")
        with self.assertRaises(ValueError):
            self._thread_as_spine_app(sms_phone, channel="voice")
        for non_str_ep in (None, 12015550151, b"+12015550151"):
            with self.subTest(non_str_endpoint=repr(non_str_ep)):
                with self.assertRaises(ValueError):
                    self._thread_as_spine_app(non_str_ep, channel="sms")  # type: ignore[arg-type]
        for bad_str_ep in ("", "   ", "\u200b", f"{sms_phone}\n", f"\u202a{sms_phone}\u202c"):
            with self.subTest(invalid_str_endpoint=repr(bad_str_ep)):
                self.assertEqual(self._thread_as_spine_app(bad_str_ep, channel="sms"), [])

        # SMS query on sms_phone returns ONLY the SMS delivery, never the email row.
        got = self._thread_as_spine_app(sms_phone, channel="sms")
        self.assertEqual([row["delivery_id"] for row in got], [sms_delivery_id])

    # ── #2954-2: future-dated accepted_at excluded + open-tx clock_timestamp() ──

    def test_2954_2_future_dated_accepted_at_excluded_under_spine_app_and_webhook(self):
        mixed_phone = "+12015550152"
        future_only_phone = "+12015550153"
        _card, notice_id, _rows = self._seed_notice(
            "future", [("rt-2954-fut-seed", "+12015550154")]
        )
        valid_id = self._insert_delivery_sql_ts(
            notice_id,
            "rt-2954-past",
            channel="sms",
            endpoint=mixed_phone,
            state="gateway_accepted",
            accepted_sql="clock_timestamp() - interval '10 minutes'",
        )
        self._insert_delivery_sql_ts(
            notice_id,
            "rt-2954-fut-1h",
            channel="sms",
            endpoint=mixed_phone,
            state="gateway_accepted",
            accepted_sql="clock_timestamp() + interval '1 hour'",
        )
        self._insert_delivery_sql_ts(
            notice_id,
            "rt-2954-fut-10s",
            channel="sms",
            endpoint=mixed_phone,
            state="dispatched",
            accepted_sql="clock_timestamp() + interval '10 seconds'",
        )
        future_only_id = self._insert_delivery_sql_ts(
            notice_id,
            "rt-2954-fut-only",
            channel="sms",
            endpoint=future_only_phone,
            state="gateway_accepted",
            accepted_sql="clock_timestamp() + interval '1 hour'",
        )

        # Only the past delivery threads; both future-dated rows are excluded.
        got_mixed = self._thread_as_spine_app(mixed_phone, channel="sms")
        self.assertEqual([row["delivery_id"] for row in got_mixed], [valid_id])

        # Sender with only a future-dated delivery gets zero threads and no sealed notice_thread.
        self.assertEqual(self._thread_as_spine_app(future_only_phone, channel="sms"), [])
        resp = self.client.post(
            "/webhooks/sms/inbound",
            json={
                "from_number": future_only_phone,
                "body": "checking whether the hallway door is unlocked",
            },
        )
        self.assertEqual(resp.status_code, 200, resp.text)
        self.assertEqual(
            resp.json()["reply"], "Your report was received. " + SMS_SAFETY_LINE
        )
        _new_card, prov, sealed = self._latest_report_and_sealed(future_only_phone)
        self.assertNotIn("notice_thread", prov)
        self.assertNotIn("notice_thread", sealed["provenance"])
        self.assertNotIn(future_only_id, json.dumps(sealed))

    def test_2954_2_open_transaction_evaluates_live_clock_timestamp_not_stale_now(self):
        phone_expired = "+12015550155"
        phone_recent = "+12015550156"
        _card, notice_id, _rows = self._seed_notice(
            "open-tx", [("rt-2954-tx-seed", "+12015550157")]
        )

        with _app_conn(T1, autocommit=False) as tx_conn:
            with tx_conn.transaction():
                with tx_conn.cursor() as cur:
                    cur.execute("SELECT current_user")
                    self.assertEqual(cur.fetchone()[0], "spine_app")
                    cur.execute("SELECT set_config('app.tenant_id', %s, true)", (T1,))
                    cur.execute("SELECT now()")
                    tx_now = cur.fetchone()[0]

                    # Committed via owner conn: inside 72h relative to frozen tx_now
                    # (+150ms), so stale now() would erroneously thread it even after
                    # 350ms of wall time elapse.
                    self._insert_delivery_sql_ts(
                        notice_id,
                        "rt-2954-stale-lower",
                        channel="sms",
                        endpoint=phone_expired,
                        state="gateway_accepted",
                        accepted_sql="%s - interval '72 hours' + interval '150 milliseconds'",
                        accepted_params=(tx_now,),
                    )

                    # Advance wall clock past frozen tx_now inside the SAME transaction.
                    cur.execute("SELECT pg_sleep(0.35)")
                    cur.execute(
                        "SELECT now() = %s, clock_timestamp() > %s + interval '200 milliseconds'",
                        (tx_now, tx_now),
                    )
                    now_frozen, clock_advanced = cur.fetchone()
                    self.assertIs(now_frozen, True)
                    self.assertIs(clock_advanced, True)

                    # Committed after tx_now (accepted_at > tx_now), yet strictly <= clock_timestamp().
                    recent_id = self._insert_delivery_sql_ts(
                        notice_id,
                        "rt-2954-after-tx-now",
                        channel="sms",
                        endpoint=phone_recent,
                        state="gateway_accepted",
                        accepted_sql="clock_timestamp() - interval '5 milliseconds'",
                    )

                    # Lower bound uses live clock_timestamp(): expired delivery excluded.
                    got_expired = reply_thread.thread(
                        cur, tenant_id=T1, endpoint=phone_expired, channel="sms"
                    )
                    self.assertEqual(got_expired, [])

                    # Upper bound uses live clock_timestamp(): post-tx_now delivery admitted.
                    got_recent = reply_thread.thread(
                        cur, tenant_id=T1, endpoint=phone_recent, channel="sms"
                    )
                    self.assertEqual([row["delivery_id"] for row in got_recent], [recent_id])

    # ── #2954-3: provenance() round-trip & refusal under live data ────

    def test_2954_3_provenance_round_trip_and_tamper_refusal(self):
        phone = "+12015550158"
        _card, _notice_id, rows = self._seed_notice("prov", [("rt-2954-prov", phone)])
        delivery_id = rows[0][0]

        threads = self._thread_as_spine_app(phone, channel="sms")
        self.assertEqual([t["delivery_id"] for t in threads], [delivery_id])
        prov = reply_thread.provenance(threads, channel="sms")
        self.assertEqual(
            prov,
            {
                "notice_thread": {
                    "channel": "sms",
                    "deliveries": [delivery_id.lower()],
                    "matches": ["exact"],
                    "sender_verified": False,
                }
            },
        )

        # Tampered channel, PII delivery_id, or non-exact match all raise ValueError.
        with self.assertRaises(ValueError):
            reply_thread.provenance(threads, channel="email")
        with self.assertRaises(ValueError):
            reply_thread.provenance(
                [{**threads[0], "delivery_id": phone}], channel="sms"
            )
        with self.assertRaises(ValueError):
            reply_thread.provenance(
                [{**threads[0], "match": "fuzzy"}], channel="sms"
            )


if __name__ == "__main__":
    unittest.main()
