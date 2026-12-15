"""Live PG18 ``spine_app`` + ``FORCE RLS`` witnesses for [P0] #2717 (W6-3
reporter-shield leak) and [P1] #2718 (carrier-failed SMS delivery threading)
in ``packages/spine/reply_thread.py``.

Uses ``db_util.start_db()``, non-superuser ``spine_app`` connections under
``FORCE ROW LEVEL SECURITY``, real ``run_send`` + ``record_dlr`` transitions,
real ``POST /webhooks/sms/inbound`` requests, and ``fold_staging`` to prove:

1. (#2717) A notice delivery on an elevated card (``spine.reports.shield_level
   = 'elevated'``) is NEVER returned by ``reply_thread.thread`` and NEVER
   sealed into an ordinary inbound SMS report's ``provenance.notice_thread``
   (neither in ``spine.reports``, ``spine.event_staging``, nor folded
   ``spine.events``), while the SMS reply bytes remain anti-oracle identical.
2. (#2717) Mixed-scope card (one ``'default'`` report + one ``'elevated'``
   report) never threads any of its notice deliveries.
3. (#2717) When the same endpoint received notices on BOTH an elevated card
   and an ordinary card within 72h, ONLY the ordinary card's delivery threads.
4. (#2717) A card carrying W6-3 ``spine.cards.implicated_refs`` never threads
   even without inspecting reports, and retroactively elevating a card stops
   future replies from threading its prior notices.
5. (#2718) A real ``run_send`` SMS delivery (``state = 'dispatched'``,
   ``accepted_at IS NOT NULL``) threads before failure, then ceases to thread
   once ``record_dlr(..., status='failed', channel='sms')`` moves it to
   ``'failed'`` while write-once ``0089`` ``accepted_at`` stays non-NULL —
   both from ``dispatched -> failed`` and from ``gateway_accepted -> failed``.
6. (#2718) Exhaustive ``0070`` 9-state matrix under ``spine_app`` +
   ``FORCE RLS``: on SMS, only ``dispatched``, ``gateway_accepted``, and
   ``carrier_delivered`` thread; ``failed``, ``outcome_ambiguous`` (including
   real ``dispatched -> outcome_ambiguous`` with write-once ``accepted_at``),
   ``endpoint_suppressed``, ``sending``, and ``queued`` never thread; and
   non-SMS channels (such as ``voice``) are refused under #2954's SMS-only
   scope and never leak into SMS threading.

All fixtures use fictional data only (``555-01xx``, fixed UTC timestamps).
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
from packages.spine.notify.send import record_dlr, run_send
from packages.spine.store.fold import fold_staging
from packages.spine.tests import db_util

T1 = db_util.TENANT
RELEASE = "reply-thread-2717-2718-graph/v1"
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
SPACES = (
    "elev1",
    "mixed",
    "both-e",
    "both-n",
    "impl",
    "retro",
    "fail-d",
    "fail-g",
    "matrix",
    "ambig",
)


class _FakeSmsAdapter:
    wire = "fake"

    def send(self, *, endpoint, body, client_ref):
        return f"SM-{client_ref}"


def _app_conn(tenant_id: str = T1):
    """Autocommit connection running as non-superuser ``spine_app`` (FORCE RLS)."""
    dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
    conn = psycopg.connect(dsn, autocommit=True)
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
    return conn


class ReplyThread2717And2718PgTest(unittest.TestCase):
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
        cls.app_conn = _app_conn(T1)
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
                "ratified_at, note) VALUES (%s, 'graph', 'founder (2717-2718)', "
                "'2026-08-06', 'fictional reply-thread shield/dlr campus')",
                (RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s, %s, %s, %s)",
                (
                    T1,
                    RELEASE,
                    ontology,
                    '{"source":"synthetic fixture","ingestion_run":"2717-2718"}',
                ),
            )
            for sfx in SPACES:
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s, %s, %s, %s, 'space', %s, 'asserted_fact', "
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, RELEASE, ontology, f"space-rt-{sfx}", f"Shield Hall {sfx}"),
                )

    def _add_report(self, card_id: str, *, shield_level: str = "default") -> None:
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "reporter_ref, verification_tier, shield_level, content_text, "
                "provenance, intake_priority, received_at) "
                "VALUES (%s, %s, 'member_web', 'fictional-reporter@example.edu', "
                "'authenticated_member', %s, 'fictional fixture report', %s, "
                "'normal', %s)",
                (T1, card_id, shield_level, json.dumps({"source": "member_web"}), NOW),
            )

    def _send_notice(
        self,
        sfx: str,
        people: list[tuple[str, str]],
        *,
        shield_levels: tuple[str, ...] = ("default",),
        implicated_refs: list[str] | None = None,
    ) -> tuple[str, str, list[tuple]]:
        """Create card (+ optional reports / implicated_refs), draft, approve, and run_send."""
        space = f"space-rt-{sfx}"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, implicated_refs) "
                "VALUES (%s, 'triaged', %s) RETURNING card_id::text",
                (T1, implicated_refs),
            )
            card_id = cur.fetchone()[0]
            for lvl in shield_levels:
                cur.execute(
                    "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                    "reporter_ref, verification_tier, shield_level, content_text, "
                    "provenance, intake_priority, received_at) "
                    "VALUES (%s, %s, 'member_web', 'fictional-reporter@example.edu', "
                    "'authenticated_member', %s, 'fictional fixture report', %s, "
                    "'normal', %s)",
                    (T1, card_id, lvl, json.dumps({"source": "member_web"}), NOW),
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
            reason="fictional notice affecting Shield Hall",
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
            claimant=f"w-{sfx}",
            adapter=_FakeSmsAdapter(),
        )
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT delivery_id::text, endpoint, accepted_at, state, receipt_ref "
                "FROM spine.delivery_projections WHERE tenant_id = %s "
                "AND notice_id = %s AND channel = 'sms' ORDER BY recipient_ref",
                (T1, drafted["notice_id"]),
            )
            rows = cur.fetchall()
        return card_id, drafted["notice_id"], rows

    def _thread_as_spine_app(self, endpoint: str, *, channel: str = "sms") -> list[dict]:
        with self.app_conn.cursor() as cur:
            cur.execute("SELECT current_user")
            self.assertEqual(cur.fetchone()[0], "spine_app")
            return reply_thread.thread(
                cur, tenant_id=T1, endpoint=endpoint, channel=channel
            )

    def _post_sms(self, sender: str, text: str):
        return self.client.post(
            "/webhooks/sms/inbound", json={"from_number": sender, "body": text}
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

    # ── #2717: W6-3 reporter-shield leak witnesses ──────────────────────

    def test_2717_elevated_card_notice_never_threads_into_ordinary_sms_report(self):
        phone = "+12015550131"
        _card, _notice, rows = self._send_notice(
            "elev1", [("rt-elev1-00", phone)], shield_levels=("elevated",)
        )
        delivery_id, _ep, accepted_at, state, _ref = rows[0]
        self.assertIsNotNone(accepted_at)
        self.assertEqual(state, "dispatched")

        # Under spine_app + FORCE RLS: must be completely excluded.
        self.assertEqual(self._thread_as_spine_app(phone), [])

        # End-to-end inbound webhook + fold: zero notice_thread leak + W1 anti-oracle.
        resp = self._post_sms(phone, "the stairwell light is flickering")
        self.assertEqual(resp.status_code, 200, resp.text)
        self.assertEqual(
            resp.json()["reply"], "Your report was received. " + SMS_SAFETY_LINE
        )
        _new_card, prov, sealed = self._latest_report_and_sealed(phone)
        self.assertNotIn("notice_thread", prov)
        self.assertNotIn("notice_thread", sealed["provenance"])
        self.assertNotIn(delivery_id, json.dumps(sealed))

    def test_2717_mixed_scope_card_with_default_and_elevated_report_never_threads(self):
        phone = "+12015550132"
        _card, _notice, rows = self._send_notice(
            "mixed",
            [("rt-mixed-00", phone)],
            shield_levels=("default", "elevated"),
        )
        _delivery_id, _ep, _accepted_at, _state, receipt_ref = rows[0]
        record_dlr(
            self.conn,
            tenant_id=T1,
            provider_ref=receipt_ref,
            status="delivered",
            channel="sms",
        )
        self.assertEqual(self._thread_as_spine_app(phone), [])
        resp = self._post_sms(phone, "a hallway tile is loose")
        self.assertEqual(resp.status_code, 200, resp.text)
        _new_card, prov, sealed = self._latest_report_and_sealed(phone)
        self.assertNotIn("notice_thread", prov)
        self.assertNotIn("notice_thread", sealed["provenance"])

    def test_2717_elevated_and_normal_cards_same_recipient_threads_only_normal(self):
        phone = "+12015550133"
        _ecard, _enotice, erows = self._send_notice(
            "both-e", [("rt-both-00", phone)], shield_levels=("elevated",)
        )
        _ncard, _nnotice, nrows = self._send_notice(
            "both-n", [("rt-both-00", phone)], shield_levels=("default",)
        )
        elevated_delivery = erows[0][0]
        normal_delivery = nrows[0][0]

        threaded = self._thread_as_spine_app(phone)
        self.assertEqual([t["delivery_id"] for t in threaded], [normal_delivery])

        resp = self._post_sms(phone, "checking whether the hallway is open")
        self.assertEqual(resp.status_code, 200, resp.text)
        _new_card, prov, sealed = self._latest_report_and_sealed(phone)
        expected_thread = {
            "channel": "sms",
            "deliveries": [normal_delivery],
            "matches": ["exact"],
            "sender_verified": False,
        }
        self.assertEqual(prov.get("notice_thread"), expected_thread)
        self.assertEqual(sealed["provenance"].get("notice_thread"), expected_thread)
        self.assertNotIn(elevated_delivery, json.dumps(sealed))

    def test_2717_implicated_refs_card_never_threads(self):
        phone = "+12015550134"
        self._send_notice(
            "impl",
            [("rt-impl-00", phone)],
            shield_levels=("default",),
            implicated_refs=["ops-lead"],
        )
        self.assertEqual(self._thread_as_spine_app(phone), [])

    def test_2717_retroactively_elevated_card_stops_threading(self):
        phone = "+12015550135"
        card_id, _notice, rows = self._send_notice(
            "retro", [("rt-retro-00", phone)], shield_levels=("default",)
        )
        delivery_id = rows[0][0]
        self.assertEqual(
            [t["delivery_id"] for t in self._thread_as_spine_app(phone)],
            [delivery_id],
        )
        self._add_report(card_id, shield_level="elevated")
        self.assertEqual(self._thread_as_spine_app(phone), [])

    # ── #2718: carrier-failed & non-accepted delivery state witnesses ───

    def test_2718_carrier_failed_dlr_from_dispatched_never_threads(self):
        phone = "+12015550136"
        _card, _notice, rows = self._send_notice(
            "fail-d", [("rt-faild-00", phone)], shield_levels=("default",)
        )
        delivery_id, _ep, accepted_at, state, receipt_ref = rows[0]
        self.assertEqual(state, "dispatched")
        self.assertIsNotNone(accepted_at)
        self.assertEqual(
            [t["delivery_id"] for t in self._thread_as_spine_app(phone)],
            [delivery_id],
        )

        record_dlr(
            self.conn,
            tenant_id=T1,
            provider_ref=receipt_ref,
            status="failed",
            channel="sms",
        )
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT state, accepted_at FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND delivery_id = %s",
                (T1, delivery_id),
            )
            after_state, after_accepted = cur.fetchone()
        self.assertEqual(after_state, "failed")
        self.assertEqual(after_accepted, accepted_at)

        self.assertEqual(self._thread_as_spine_app(phone), [])
        resp = self._post_sms(phone, "is the heating back on yet")
        self.assertEqual(resp.status_code, 200, resp.text)
        _new_card, prov, sealed = self._latest_report_and_sealed(phone)
        self.assertNotIn("notice_thread", prov)
        self.assertNotIn("notice_thread", sealed["provenance"])

    def test_2718_carrier_failed_dlr_after_gateway_accepted_never_threads(self):
        phone = "+12015550137"
        _card, _notice, rows = self._send_notice(
            "fail-g", [("rt-failg-00", phone)], shield_levels=("default",)
        )
        delivery_id, _ep, accepted_at, _state, receipt_ref = rows[0]

        record_dlr(
            self.conn,
            tenant_id=T1,
            provider_ref=receipt_ref,
            status="delivered",
            channel="sms",
        )
        self.assertEqual(
            [t["delivery_id"] for t in self._thread_as_spine_app(phone)],
            [delivery_id],
        )

        record_dlr(
            self.conn,
            tenant_id=T1,
            provider_ref=receipt_ref,
            status="failed",
            channel="sms",
        )
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT state, accepted_at FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND delivery_id = %s",
                (T1, delivery_id),
            )
            after_state, after_accepted = cur.fetchone()
        self.assertEqual(after_state, "failed")
        self.assertEqual(after_accepted, accepted_at)
        self.assertEqual(self._thread_as_spine_app(phone), [])

    def test_2718_exhaustive_0070_state_matrix_and_dispatched_to_ambiguous(self):
        # Real dispatched -> outcome_ambiguous (0144 lawful edge keeping write-once accepted_at).
        ambig_phone = "+12015550138"
        _acard, _anotice, arows = self._send_notice(
            "ambig", [("rt-ambig-00", ambig_phone)], shield_levels=("default",)
        )
        ambig_delivery = arows[0][0]
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.delivery_projections SET state = 'outcome_ambiguous' "
                "WHERE tenant_id = %s AND delivery_id = %s",
                (T1, ambig_delivery),
            )
        self.assertEqual(self._thread_as_spine_app(ambig_phone), [])

        # All 9 lawful 0070 states on a normal card with accepted_at inside 72h.
        sms_phone = "+12015550139"
        voice_phone = "+12015550140"
        _mcard, notice_id, _mrows = self._send_notice(
            "matrix", [("rt-matrix-seed", "+12015550141")], shield_levels=("default",)
        )
        sms_states = (
            "queued",
            "sending",
            "dispatched",
            "gateway_accepted",
            "carrier_delivered",
            "outcome_ambiguous",
            "endpoint_suppressed",
            "failed",
        )
        sms_ids: dict[str, str] = {}
        voice_ids: dict[str, str] = {}
        with self.conn.cursor() as cur:
            for idx, st in enumerate(sms_states):
                cur.execute(
                    "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
                    "recipient_ref, channel, endpoint, state, accepted_at) "
                    "VALUES (%s, %s, %s, 'sms', %s, %s, now() - interval '1 hour') "
                    "RETURNING delivery_id::text",
                    (T1, notice_id, f"rt-mat-sms-{idx}", sms_phone, st),
                )
                sms_ids[st] = cur.fetchone()[0]
            # confirmed_read is lawful on voice (0006 honesty ceiling).
            for idx, st in enumerate(("confirmed_read", "failed", "outcome_ambiguous")):
                cur.execute(
                    "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
                    "recipient_ref, channel, endpoint, state, accepted_at) "
                    "VALUES (%s, %s, %s, 'voice', %s, %s, now() - interval '1 hour') "
                    "RETURNING delivery_id::text",
                    (T1, notice_id, f"rt-mat-voice-{idx}", voice_phone, st),
                )
                voice_ids[st] = cur.fetchone()[0]

        got_sms = {t["delivery_id"] for t in self._thread_as_spine_app(sms_phone, channel="sms")}
        self.assertEqual(
            got_sms,
            {
                sms_ids["dispatched"],
                sms_ids["gateway_accepted"],
                sms_ids["carrier_delivered"],
            },
        )
        # #2954: RP-1 is strictly SMS-only — non-SMS channels are refused
        # loudly and voice rows never leak into SMS threading.
        with self.assertRaises(ValueError):
            self._thread_as_spine_app(voice_phone, channel="voice")
        self.assertEqual(self._thread_as_spine_app(voice_phone, channel="sms"), [])


if __name__ == "__main__":
    unittest.main()
