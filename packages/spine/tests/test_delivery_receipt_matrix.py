"""PR58: real-store receipt matrix and completed SMS replay, not full AC3.

64 producer cells are eight lawful store origins x two Phase1 channels x
four event words. They are not the ordered state-pair floor, 1000 seeded
sequences/channel, or the unavailable twelve mandatory conditions. New
expectations live in a plain independent model, never in _DLR_MOVE.
Organic fake sends witness the two red replays separately from seeded
store-origin cells. The interrupted-cancellation test deliberately retains
an unresolved boundary; it does not claim whole-call atomicity or recovery.
"""
import itertools
import json
import pathlib
import sys
import threading
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from packages.spine.notify import send  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.provider import SendAmbiguous, SendRefused  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.delivery_receipt_model import (  # noqa: E402
    CHANNELS, EVENTS, STATES, expected)

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000000002"
NOW = datetime(2026, 8, 6, 14, tzinfo=timezone.utc)
RELEASE = "receipt-matrix/v1"


class FakeWire:
    wire = "fake"

    def __init__(self, outcome="accept"):
        self.outcome = outcome
        self.calls = []

    def send(self, *, endpoint, body, client_ref, subject=None):
        self.calls.append((endpoint, client_ref))
        if self.outcome == "refused":
            raise SendRefused("fictional provider refused before accept")
        if self.outcome == "ambiguous":
            raise SendAmbiguous("fictional transport lost its answer")
        return f"receipt-{client_ref}"


class DeliveryReceiptMatrix(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute("INSERT INTO spine.releases "
                        "(release_id,kind,ratified_by,ratified_at,note) "
                        "VALUES (%s,'graph','fictional reviewer',%s,'fixture')",
                        (RELEASE, NOW))
            cur.execute("INSERT INTO spine.graph_releases "
                        "(tenant_id,release_id,ontology_release,compiled_from) "
                        "VALUES (%s,%s,%s,%s)", (T1, RELEASE, cls.ontology,
                        '{"source":"synthetic fixture","ingestion_run":"receipt"}'))

    def _notice(self, organic=False):
        key = uuid.uuid4().hex.translate(str.maketrans("0123456789", "ghijklmnop"))
        ref = f"receipt-{key}"
        space = f"space-{key}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.graph_nodes (tenant_id,release_id,"
                        "ontology_release,node_id,node_type,label,epistemic_class,"
                        "provenance) VALUES (%s,%s,%s,%s,'space','Receipt Hall',"
                        "'asserted_fact','{\"source_document\":\"fictional.pdf\"}')",
                        (T1, RELEASE, self.ontology, space))
            cur.execute("INSERT INTO spine.cards (tenant_id,base) "
                        "VALUES (%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            cur.execute("INSERT INTO spine.memberships (tenant_id,member_ref,"
                        "entity_ref,relation,valid_from,source,as_of,mirrored_at) "
                        "VALUES (%s,%s,%s,'residence',%s,'sis.housing',%s,%s)",
                        (T1, ref, space, NOW-timedelta(days=30),
                         NOW-timedelta(hours=1), NOW))
            if organic:
                for channel, endpoint in (("sms", "+15550123"),
                                          ("email", key+"@example.edu")):
                    cur.execute("INSERT INTO spine.member_contacts (tenant_id,"
                                "member_ref,channel,endpoint,source,as_of,mirrored_at) "
                                "VALUES (%s,%s,%s,%s,'sis.contacts',%s,%s)",
                                (T1, ref, channel, endpoint, NOW-timedelta(hours=1), NOW))
        draft = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                 entities=[space], owner_ref="fictional-ops", now=NOW)
        notice = draft["notice_id"]
        if organic:
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.notices SET urgency='urgent' "
                            "WHERE notice_id=%s", (notice,))
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref="fictional-reviewer", reason="Receipt Hall outage")
        with self.conn.cursor() as cur:
            if organic:
                cur.execute("INSERT INTO spine.outbox (tenant_id,side_effect_type,"
                            "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                            "RETURNING outbox_id",
                            (T1, json.dumps({"notice_id": notice})))
                outbox = str(cur.fetchone()[0])
            else:
                cur.execute("UPDATE spine.notices SET state='notice_active', "
                            "expiry=now()+interval '1 day' WHERE notice_id=%s", (notice,))
                outbox = None
        return card, notice, ref, outbox

    def _insert(self, notice, channel, state, ref=None, receipt=None, legacy_accept=False):
        key = uuid.uuid4().hex.translate(str.maketrans("0123456789", "ghijklmnop"))
        ref = ref or key
        receipt = receipt or "seed-"+key
        endpoint = key+"@example.edu" if channel == "email" else "+15550123"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.delivery_projections (tenant_id,notice_id,"
                        "recipient_ref,channel,endpoint,state,receipt_ref,accepted_at) "
                        "VALUES (%s,%s,%s,%s,%s,%s,%s,%s) RETURNING delivery_id",
                        (T1, notice, ref, channel, endpoint, state, receipt,
                         NOW if not legacy_accept and state in (
                             "dispatched", "gateway_accepted", "carrier_delivered") else None))
            delivery = str(cur.fetchone()[0])
        return delivery, receipt, endpoint

    def _row(self, delivery, conn=None):
        with (conn or self.conn).cursor() as cur:
            cur.execute("SELECT to_jsonb(d) FROM spine.delivery_projections d "
                        "WHERE delivery_id=%s", (delivery,))
            return cur.fetchone()[0]

    def _events(self, card, conn=None):
        with (conn or self.conn).cursor() as cur:
            cur.execute("SELECT to_jsonb(e) FROM spine.event_staging e "
                        "WHERE card_id=%s", (card,))
            return sorted((r[0] for r in cur.fetchall()), key=lambda v: json.dumps(v, sort_keys=True))

    def _suppressions(self, channel, endpoint):
        with self.conn.cursor() as cur:
            cur.execute("SELECT to_jsonb(s) FROM spine.channel_suppressions s "
                        "WHERE tenant_id=%s AND channel=%s AND endpoint=%s",
                        (T1, channel, endpoint))
            return sorted((r[0] for r in cur.fetchall()), key=lambda v: json.dumps(v, sort_keys=True))

    def _observe(self, case, **values):
        print("RECEIPT_OBSERVATION "+json.dumps({"case": case, **values}, sort_keys=True), flush=True)

    def _organic(self, outcome="accept"):
        card, notice, ref, outbox = self._notice(organic=True)
        sms, email = FakeWire(outcome), FakeWire(outcome)
        result = send.run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                               claimant="receipt-fixture", adapter=sms, email_adapter=email)
        self.assertEqual(len(sms.calls), 1)
        self.assertEqual(len(email.calls), 1)
        with self.conn.cursor() as cur:
            cur.execute("SELECT channel,delivery_id FROM spine.delivery_projections "
                        "WHERE notice_id=%s", (notice,))
            rows = {channel: str(delivery) for channel, delivery in cur.fetchall()}
        self.assertEqual(set(rows), {"sms", "email"})
        return card, notice, rows, result

    def _completed_replay(self, word, final):
        card, _, rows, _ = self._organic()
        delivery = rows["sms"]
        initial = self._row(delivery)
        self.assertEqual(initial["state"], "gateway_accepted")
        receipt = initial["receipt_ref"]
        before = self._events(card)
        send.record_dlr(self.conn, tenant_id=T1, provider_ref=receipt, status=word)
        first = self._row(delivery)
        first_events = self._events(card)
        self.assertEqual(first["state"], final)
        self.assertEqual(len(first_events)-len(before), 1)
        suppression = self._suppressions("sms", initial["endpoint"])
        error = None
        try:
            send.record_dlr(self.conn, tenant_id=T1, provider_ref=receipt, status=word)
        except ValueError as exc:
            error = str(exc)
        self._observe("organic-replay-"+word, first=first, after=self._row(delivery),
                      first_event_delta=len(first_events)-len(before), replay_error=error,
                      replay_event_delta=len(self._events(card))-len(first_events))
        self.assertIsNone(error, "the already recorded same SMS fact was refused")
        self.assertEqual(self._row(delivery), first)
        self.assertEqual(self._events(card), first_events)
        self.assertEqual(self._suppressions("sms", initial["endpoint"]), suppression)

    def test_completed_sms_delivered_replay_is_identity(self):
        self._completed_replay("delivered", "carrier_delivered")

    def test_completed_sms_failed_replay_is_identity(self):
        self._completed_replay("failed", "failed")

    def test_all_64_store_origin_receipt_cells(self):
        card, notice, _, _ = self._notice()
        visited = set()
        for channel, state, word in itertools.product(CHANNELS, STATES, EVENTS):
            case = (channel, state, word)
            with self.subTest(case=case):
                delivery, receipt, endpoint = self._insert(notice, channel, state)
                before = self._row(delivery)
                events = self._events(card)
                suppression = self._suppressions(channel, endpoint)
                want = expected(*case)
                error = None
                try:
                    send.record_dlr(self.conn, tenant_id=T1, provider_ref=receipt, status=word)
                except ValueError as exc:
                    error = str(exc)
                after = self._row(delivery)
                after_events = self._events(card)
                after_suppression = self._suppressions(channel, endpoint)
                visited.add(case)
                self._observe("matrix", channel=channel, origin=state, word=word,
                              error=error, before=before, after=after,
                              event_delta=len(after_events)-len(events),
                              suppression_delta=len(after_suppression)-len(suppression))
                self.assertEqual(error is None, want.admitted)
                self.assertEqual(after["state"], want.state)
                self.assertEqual(len(after_events)-len(events), int(want.admitted and want.state != state))
                self.assertEqual(len(after_suppression)-len(suppression), int(want.suppress))
                if want.suppress:
                    self.assertTrue(after_suppression[-1]["suppressed"])
                if not want.admitted or want.state == state:
                    self.assertEqual(after, before)
                else:
                    for field in ("receipt_ref", "accepted_at", "channel", "recipient_ref", "endpoint"):
                        self.assertEqual(after[field], before[field])
        self.assertEqual(visited, set(itertools.product(CHANNELS, STATES, EVENTS)))
        self.assertEqual(len(visited), 64)

    def test_fake_send_outcomes_keep_each_channels_evidence(self):
        for outcome in ("accept", "refused", "ambiguous"):
            with self.subTest(outcome=outcome):
                _, _, rows, _ = self._organic(outcome)
                for channel, delivery in rows.items():
                    row = self._row(delivery)
                    want = ({"sms": "gateway_accepted", "email": "dispatched"}[channel]
                            if outcome == "accept" else
                            {"refused": "failed", "ambiguous": "outcome_ambiguous"}[outcome])
                    self._observe("fake-send", outcome=outcome, channel=channel, row=row)
                    self.assertEqual(row["state"], want)
                    self.assertEqual(row["receipt_ref"] is not None, outcome == "accept")

    def test_unmatched_ambiguous_and_foreign_receipts_do_not_guess(self):
        card, notice, _, _ = self._notice()
        first, receipt, _ = self._insert(notice, "sms", "gateway_accepted")
        second, _, _ = self._insert(notice, "sms", "gateway_accepted", receipt=receipt)
        for label, ref, tenant in (("missing", "absent-fictional-receipt", T1),
                                   ("ambiguous", receipt, T1), ("foreign", receipt, T2)):
            before = [self._row(first), self._row(second), self._events(card)]
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
            try:
                with self.assertRaises(ValueError) as caught:
                    send.record_dlr(self.conn, tenant_id=tenant, provider_ref=ref, status="delivered")
            finally:
                with self.conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            self._observe("receipt-"+label, error=str(caught.exception))
            self.assertEqual([self._row(first), self._row(second), self._events(card)], before)

    def test_missing_malformed_and_wrong_tenant_refuse_before_moving(self):
        card, notice, _, _ = self._notice()
        delivery, receipt, _ = self._insert(notice, "sms", "gateway_accepted")
        for setting in ("", "bad-tenant", T2):
            before = [self._row(delivery), self._events(card)]
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)", (setting,))
            try:
                with self.assertRaises(ValueError) as caught:
                    send.record_dlr(self.conn, tenant_id=T1, provider_ref=receipt, status="delivered")
            finally:
                with self.conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            self._observe("tenant-refusal", setting=setting, error=str(caught.exception))
            self.assertEqual([self._row(delivery), self._events(card)], before)

    def test_same_word_concurrent_sms_calls_all_return_once(self):
        for word, final in (("delivered", "carrier_delivered"), ("failed", "failed")):
            with self.subTest(word=word):
                card, notice, _, _ = self._notice()
                delivery, receipt, _ = self._insert(notice, "sms", "gateway_accepted")
                before = self._events(card)
                barrier = threading.Barrier(4, timeout=10)
                answers = []
                def race():
                    try:
                        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
                            conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
                            barrier.wait()
                            send.record_dlr(conn, tenant_id=T1, provider_ref=receipt, status=word)
                        answers.append("returned")
                    except Exception as exc:
                        answers.append(type(exc).__name__+": "+str(exc))
                threads = [threading.Thread(target=race) for _ in range(4)]
                for thread in threads:
                    thread.start()
                for thread in threads:
                    thread.join(timeout=20)
                self.assertFalse(any(t.is_alive() for t in threads))
                self._observe("concurrent-"+word, answers=answers, row=self._row(delivery),
                              event_delta=len(self._events(card))-len(before))
                self.assertEqual(len(answers), 4)
                self.assertEqual(answers, ["returned"]*4)
                self.assertEqual(self._row(delivery)["state"], final)
                self.assertEqual(len(self._events(card))-len(before), 1)

    def test_completed_sms_cancellation_replay_preserves_sibling_and_seals(self):
        for sibling_state in ("queued", "sending", "gateway_accepted"):
            with self.subTest(sibling=sibling_state):
                card, notice, ref, _ = self._notice()
                delivery, receipt, _ = self._insert(notice, "sms", "gateway_accepted", ref=ref)
                sibling, _, _ = self._insert(notice, "email", sibling_state, ref=ref)
                send.record_dlr(self.conn, tenant_id=T1, provider_ref=receipt, status="delivered")
                self.assertEqual(self._row(sibling)["state"],
                                 "endpoint_suppressed" if sibling_state == "queued" else sibling_state)
                snapshot = [self._row(delivery), self._row(sibling), self._events(card)]
                send.record_dlr(self.conn, tenant_id=T1, provider_ref=receipt, status="delivered")
                self.assertEqual([self._row(delivery), self._row(sibling), self._events(card)], snapshot)
                self._observe("completed-sibling", origin=sibling_state,
                              delivery=snapshot[0], sibling=snapshot[1])

    def test_interrupted_cancellation_is_explicitly_not_repaired_by_identity(self):
        card, notice, ref, _ = self._notice()
        delivery, receipt, _ = self._insert(notice, "sms", "gateway_accepted", ref=ref)
        sibling, _, _ = self._insert(notice, "email", "queued", ref=ref)
        real_move = send._move
        class Interruption(RuntimeError):
            pass
        def after_real_commit(*args, **kwargs):
            real_move(*args, **kwargs)
            raise Interruption("after real carrier commit, before sibling cancellation")
        before = self._events(card)
        with mock.patch.object(send, "_move", side_effect=after_real_commit):
            with self.assertRaises(Interruption):
                send.record_dlr(self.conn, tenant_id=T1, provider_ref=receipt, status="delivered")
        with psycopg.connect(db_util.DSN, autocommit=True) as reader:
            reader.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            self.assertEqual(self._row(delivery, reader)["state"], "carrier_delivered")
            self.assertEqual(self._row(sibling, reader)["state"], "queued")
            self.assertEqual(len(self._events(card, reader))-len(before), 1)
        committed = [self._row(delivery), self._row(sibling), self._events(card)]
        error = None
        try:
            send.record_dlr(self.conn, tenant_id=T1, provider_ref=receipt, status="delivered")
        except ValueError as exc:
            error = str(exc)
            self.assertIn("no lawful move", error)
        self._observe("interrupted-cancellation-unrepaired", replay_error=error,
                      delivery=self._row(delivery), sibling=self._row(sibling),
                      event_delta=len(self._events(card))-len(before))
        self.assertEqual([self._row(delivery), self._row(sibling), self._events(card)], committed)

    def test_sms_and_email_never_claim_read_or_rewrite_receipt(self):
        card, notice, _, _ = self._notice()
        for channel in CHANNELS:
            delivery, _, _ = self._insert(notice, channel, "gateway_accepted")
            before = self._row(delivery)
            for column, value in (("state", "confirmed_read"),
                                   ("receipt_ref", "forged-receipt"), ("channel", "in_app")):
                with self.subTest(channel=channel, field=column):
                    with self.assertRaises(psycopg.Error):
                        with self.conn.transaction():
                            self.conn.execute(f"UPDATE spine.delivery_projections SET {column}=%s "
                                              "WHERE delivery_id=%s", (value, delivery))
                    self.assertEqual(self._row(delivery), before)
                    self._observe("store-refusal", channel=channel, field=column, row=before)

    def test_legacy_email_null_accept_anchor_fills_once_then_stays(self):
        card, notice, _, _ = self._notice()
        delivery, receipt, _ = self._insert(notice, "email", "dispatched", legacy_accept=True)
        self.assertIsNone(self._row(delivery)["accepted_at"])
        before = self._events(card)
        send.record_dlr(self.conn, tenant_id=T1, provider_ref=receipt, status="delivered")
        first = self._row(delivery)
        events = self._events(card)
        self.assertEqual(first["state"], "gateway_accepted")
        self.assertIsNotNone(first["accepted_at"])
        self.assertEqual(len(events)-len(before), 1)
        send.record_dlr(self.conn, tenant_id=T1, provider_ref=receipt, status="delivered")
        self.assertEqual(self._row(delivery), first)
        self.assertEqual(self._events(card), events)
        self._observe("legacy-email-null-anchor", row=first, first_event_delta=1,
                      replay_event_delta=0)
