"""PR59: real-store receipt replay and queued-sibling recovery, not full AC3.

64 producer cells are eight lawful store origins x two Phase1 channels x
four event words. They are not the ordered state-pair floor, 1000 seeded
sequences/channel, or the unavailable twelve mandatory conditions. New
expectations live in a plain independent model, never in _DLR_MOVE.
Organic fake sends witness the two red replays separately from seeded
store-origin cells. Positive retry witnesses replace the refused PR58 non-repair requirement.
That original remains on its preserved branch and in raw history. This unit
claims recovery only upon an explicit delivered-receipt retry, not whole-call
atomicity, automatic recovery, or the full crash matrix.

G-A3 (ruling 149 of 2026-09-30) adds, in this one class, the ordered state
pairs per channel at the store and 1,000 seeded sequences per channel through
the send path and `record_dlr`, both against the plain model. The failures
they witness, written before them: an unlawful pair admitted or a lawful one
refused; a refusal not in the store's own name; an upward coercion (read on
sms or email above all); a move without its one staged event, or a refusal or
replay with one; the accept anchor moved; a guard in 0089's text that lets any
write its predicate refuses through; a state the store names that the matrix
skips; a receipt answered with a state the model does not give; a bounce that
does not demote; a generator that stops short of the model's reachable cells.
"Upward" and "coercion" are the store's own ladder and edge list, not canon's
evidence table; whether the SMS accept rung matches canon's table is not what
these witnesses can see. "Staged" means an `event_staging` row, not an
anchored proof. The twelve named conditions stay absent: NAMED_CONDITIONS is
empty until the founder publishes them.
"""
import itertools
import json
import pathlib
import random
import re
import sys
import threading
import unittest
import uuid
from collections import Counter
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from packages.spine.notify import send  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.provider import SendAmbiguous, SendRefused  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests._approver_seed import seed_approver_cur  # noqa: E402
from packages.spine.tests.delivery_receipt_model import (  # noqa: E402
    ACCEPT, CHANNELS, EVENTS, HISTORY, NAMED_CONDITIONS, READ, STATES,
    expected, store_move, upward)

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000000002"
NOW = datetime(2026, 8, 6, 14, tzinfo=timezone.utc)
RELEASE = "receipt-matrix/v1"

#: G-A3's generator: fixed, finite, and printed in every failure it raises.
#: ponytail: the pairs and sequences walk CHANNELS (ruling 71's sms and email)
#: only; the store admits in_app, push and voice too, where read is lawful.
#: Add them to the pair matrix when one of them gets a wire.
SEED = 20260930
SEQUENCES = 1000  # per channel
#: People per notice: under E9.2's blast-radius cap (150), and the 555-01xx
#: fiction has exactly 100 numbers.
#: ponytail: so the ten notices reuse the same sms numbers, harmless while no
#: step suppresses an sms endpoint; give each notice its own numbers if an
#: sms STOP or consent leg joins the sequences.
CROWD = 100
#: ponytail: at most seven steps per sequence (the send and six words); raise
#: it if a published named condition needs a longer history.
MAX_WORDS = 6
#: The model's recognized receipt words; an unknown one is the 64 cells' case.
WORDS = ("delivered", "failed", "complaint")
OUTCOMES = ("accept", "refused", "ambiguous")
#: The trigger's NEWEST text, which is the one the store runs: 0130's since
#: AC-10 (2026-10-11) — 0089's seven guards and fourteen edges byte for byte
#: plus 0130's three out of `outcome_ambiguous` (the diff is measured in
#: 0130's header). "0089" below names the guards, which 0130 did not move.
#: Round 2 (2026-10-12): two of the three are channel-checked (the model's
#: `CHANNEL_EDGES`), and the resend has its own trigger, outside this text.
#: Since 0144 (#512, founder ruling 161) the newest text is 0144's: 0130's
#: with `sending → gateway_accepted` removed and the SMS reconcile onto
#: `dispatched` (its header measures the diff).
LAW = db_util.REPO / "db" / "migrations" / "0144_a_providers_accept_is_dispatched.sql"
#: Writes each 0089 guard must refuse, keyed by a phrase of the guard's own
#: sentence: every direction its predicate forbids, not one. The first guard's
#: writes are one per HISTORY column (below); the edge guard is the pairs' own.
GUARD_PROBES = (
    ("the provider receipt", "receipt_ref = receipt_ref || '-forged'"),
    ("the provider receipt", "receipt_ref = NULL"),
    ("the accept moment", "accepted_at = accepted_at + interval '1 second'"),
    ("the accept moment", "accepted_at = accepted_at - interval '1 second'"),
    ("the accept moment", "accepted_at = NULL"),
    ("the first fetch", "first_fetched_at = first_fetched_at + interval '1 second'"),
    ("the first fetch", "first_fetched_at = first_fetched_at - interval '1 second'"),
    ("the first fetch", "first_fetched_at = NULL"),
    ("counted forward only", "fetch_count = fetch_count - 1"),
    ("counted forward only", "fetch_count = 0"),
    ("never pushed back", "deferred_until = deferred_until + interval '1 hour'"),
)
#: A write that changes a HISTORY column, by the column's type.
REWRITE = {"text": "COALESCE({0}, '') || '-x'", "uuid": "gen_random_uuid()",
           "timestamp with time zone": "{0} + interval '1 second'"}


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


class SeededWire(FakeWire):
    """A fake wire answering each endpoint as the seeded plan says."""

    def __init__(self, plan):
        super().__init__()
        self.plan = plan

    def send(self, *, endpoint, body, client_ref, subject=None):
        self.outcome = self.plan[endpoint]
        return super().send(endpoint=endpoint, body=body,
                            client_ref=client_ref, subject=subject)


def _law():
    """0089's trigger body, and each RAISE sentence in it (adjacent
    literals joined, '' unescaped): the guards, enumerated from the text."""
    body = LAW.read_text(encoding="utf-8").split("AS $$", 1)[1].split("$$;", 1)[0]
    return body, ["".join(re.findall(r"'((?:[^']|'')*)'", run)).replace("''", "'")
                  for run in re.findall(r"RAISE EXCEPTION\s+((?:'(?:[^']|'')*'\s*)+)", body)]


def _sequences(channel):
    """SEQUENCES seeded (send outcome, receipt words). Only an accepted send
    carries a receipt a provider can answer, so any other ends at the send."""
    rng = random.Random(f"{SEED}:{channel}")
    plans = []
    for _ in range(SEQUENCES):
        outcome = rng.choices(OUTCOMES, weights=(8, 1, 1))[0]
        size = rng.randint(1, MAX_WORDS) if outcome == "accept" else 0
        plans.append((outcome, tuple(rng.choice(WORDS) for _ in range(size))))
    return plans


def _reachable(channel):
    """Every send outcome, and every (state, word) cell the model reaches
    from the channel's accept."""
    cells, todo = {("sending", outcome) for outcome in OUTCOMES}, [ACCEPT[channel]]
    while todo:
        state = todo.pop()
        for word in WORDS:
            if (state, word) not in cells:
                cells.add((state, word))
                todo.append(expected(channel, state, word).state)
    return cells


def _without(row, *columns):
    return {k: v for k, v in row.items() if k not in columns}


class DeliveryReceiptMatrix(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            seed_approver_cur(cur, T1, "fictional-reviewer")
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
        cls._extra_tenants = {}

    def _fresh_tenant(self, tag):
        """Return a dedicated synthetic campus for organic sends and each
        100-person sequence block so independent blocks do not collide under
        Gate 6's rolling-window aggregate cap (#655) on this shared class DB."""
        tid = type(self)._extra_tenants.get(tag)
        if tid is None:
            tid = str(uuid.uuid5(
                uuid.NAMESPACE_DNS, f"receipt-matrix-{tag}.example.edu"))
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, "
                    "display_name, synthetic, timezone) VALUES "
                    "(%s, %s, %s, true, 'America/New_York') "
                    "ON CONFLICT (tenant_id) DO NOTHING",
                    (tid, f"receipt-{tag}", f"Receipt Campus {tag}"))
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (tid,))
                seed_approver_cur(cur, tid, "fictional-reviewer")
                cur.execute(
                    "INSERT INTO spine.graph_releases "
                    "(tenant_id,release_id,ontology_release,compiled_from) "
                    "VALUES (%s,%s,%s,%s) ON CONFLICT DO NOTHING",
                    (tid, RELEASE, self.ontology,
                     '{"source":"synthetic fixture","ingestion_run":"receipt"}'))
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T1,))
                seed_approver_cur(cur, T1, "fictional-reviewer")
            type(self)._extra_tenants[tag] = tid
        return tid

    def _notice(self, organic=False, members=None, tenant=T1):
        """`members`: (ref, sms, email) triples of one space (G-A3's crowd);
        None is the single member this fixture always had."""
        key = uuid.uuid4().hex.translate(str.maketrans("0123456789", "ghijklmnop"))
        ref = f"receipt-{key}"
        space = f"space-{key}"
        members = members or [(ref, "+12015550123", key+"@example.edu")]
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
            cur.execute("INSERT INTO spine.graph_nodes (tenant_id,release_id,"
                        "ontology_release,node_id,node_type,label,epistemic_class,"
                        "provenance) VALUES (%s,%s,%s,%s,'space','Receipt Hall',"
                        "'asserted_fact','{\"source_document\":\"fictional.pdf\"}')",
                        (tenant, RELEASE, self.ontology, space))
            cur.execute("INSERT INTO spine.cards (tenant_id,base) "
                        "VALUES (%s,'triaged') RETURNING card_id", (tenant,))
            card = str(cur.fetchone()[0])
            for member, sms, email in members:
                cur.execute("INSERT INTO spine.memberships (tenant_id,member_ref,"
                            "entity_ref,relation,valid_from,source,as_of,mirrored_at) "
                            "VALUES (%s,%s,%s,'residence',%s,'sis.housing',%s,%s)",
                            (tenant, member, space, NOW-timedelta(days=30),
                             NOW-timedelta(hours=1), NOW))
                if organic:
                    for channel, endpoint in (("sms", sms), ("email", email)):
                        cur.execute("INSERT INTO spine.member_contacts (tenant_id,"
                                    "member_ref,channel,endpoint,source,as_of,mirrored_at) "
                                    "VALUES (%s,%s,%s,%s,'sis.contacts',%s,%s)",
                                    (tenant, member, channel, endpoint, NOW-timedelta(hours=1), NOW))
        draft = assess_and_draft(self.conn, tenant_id=tenant, card_id=card,
                                 entities=[space], owner_ref="fictional-ops", now=NOW)
        notice = draft["notice_id"]
        if organic:
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.notices SET urgency='urgent' "
                            "WHERE notice_id=%s", (notice,))
        record_approval(self.conn, tenant_id=tenant, notice_id=notice,
                        approver_ref="fictional-reviewer", reason="Receipt Hall outage")
        with self.conn.cursor() as cur:
            if organic:
                cur.execute("INSERT INTO spine.outbox (tenant_id,side_effect_type,"
                            "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                            "RETURNING outbox_id",
                            (tenant, json.dumps({"notice_id": notice})))
                outbox = str(cur.fetchone()[0])
            else:
                cur.execute("UPDATE spine.notices SET state='notice_active', "
                            "expiry=now()+interval '1 day' WHERE notice_id=%s", (notice,))
                outbox = None
        return card, notice, ref, outbox

    def _insert(self, notice, channel, state, ref=None, receipt=None, legacy_accept=False, tenant=T1):
        key = uuid.uuid4().hex.translate(str.maketrans("0123456789", "ghijklmnop"))
        ref = ref or key
        receipt = receipt or "seed-"+key
        endpoint = key+"@example.edu" if channel == "email" else "+12015550123"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.delivery_projections (tenant_id,notice_id,"
                        "recipient_ref,channel,endpoint,state,receipt_ref,accepted_at) "
                        "VALUES (%s,%s,%s,%s,%s,%s,%s,%s) RETURNING delivery_id",
                        (tenant, notice, ref, channel, endpoint, state, receipt,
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

    def _suppressions(self, channel, endpoint, tenant=T1):
        with self.conn.cursor() as cur:
            cur.execute("SELECT to_jsonb(s) FROM spine.channel_suppressions s "
                        "WHERE tenant_id=%s AND channel=%s AND endpoint=%s",
                        (tenant, channel, endpoint))
            return sorted((r[0] for r in cur.fetchall()), key=lambda v: json.dumps(v, sort_keys=True))

    def _observe(self, case, **values):
        print("RECEIPT_OBSERVATION "+json.dumps({"case": case, **values}, sort_keys=True), flush=True)

    def _organic(self, outcome="accept"):
        tenant = self._fresh_tenant("organic")
        try:
            card, notice, ref, outbox = self._notice(organic=True, tenant=tenant)
            sms, email = FakeWire(outcome), FakeWire(outcome)
            result = send.run_send(self.conn, tenant_id=tenant, outbox_id=outbox,
                                   claimant="receipt-fixture", adapter=sms,
                                   email_adapter=email)
            self.assertEqual(len(sms.calls), 1)
            self.assertEqual(len(email.calls), 1)
            with self.conn.cursor() as cur:
                cur.execute("SELECT channel,delivery_id FROM spine.delivery_projections "
                            "WHERE notice_id=%s", (notice,))
                rows = {channel: str(delivery) for channel, delivery in cur.fetchall()}
            self.assertEqual(set(rows), {"sms", "email"})
            return card, notice, rows, result
        finally:
            self.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))

    def _completed_replay(self, word, final):
        card, _, rows, _ = self._organic()
        delivery = rows["sms"]
        initial = self._row(delivery)
        tenant = initial["tenant_id"]
        self.assertEqual(initial["state"], "dispatched")
        receipt = initial["receipt_ref"]
        before = self._events(card)
        try:
            self.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
            send.record_dlr(self.conn, tenant_id=tenant, provider_ref=receipt, status=word, channel="sms")
            first = self._row(delivery)
            first_events = self._events(card)
            self.assertEqual(first["state"], final)
            self.assertEqual(len(first_events)-len(before), 1)
            suppression = self._suppressions("sms", initial["endpoint"], tenant=tenant)
            error = None
            try:
                send.record_dlr(self.conn, tenant_id=tenant, provider_ref=receipt, status=word, channel="sms")
            except ValueError as exc:
                error = str(exc)
            self._observe("organic-replay-"+word, first=first, after=self._row(delivery),
                          first_event_delta=len(first_events)-len(before), replay_error=error,
                          replay_event_delta=len(self._events(card))-len(first_events))
            self.assertIsNone(error, "the already recorded same SMS fact was refused")
            self.assertEqual(self._row(delivery), first)
            self.assertEqual(self._events(card), first_events)
            self.assertEqual(self._suppressions("sms", initial["endpoint"], tenant=tenant), suppression)
        finally:
            self.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))

    def test_completed_sms_delivered_replay_is_identity(self):
        self._completed_replay("delivered", "gateway_accepted")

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
                    send.record_dlr(self.conn, tenant_id=T1, provider_ref=receipt, status=word, channel=channel)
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
                    want = ({"sms": "dispatched", "email": "dispatched"}[channel]
                            if outcome == "accept" else
                            {"refused": "failed", "ambiguous": "outcome_ambiguous"}[outcome])
                    self._observe("fake-send", outcome=outcome, channel=channel, row=row)
                    self.assertEqual(row["state"], want)
                    self.assertEqual(row["receipt_ref"] is not None, outcome == "accept")

    def test_unmatched_ambiguous_and_foreign_receipts_do_not_guess(self):
        card, notice, _, _ = self._notice()
        first, receipt, _ = self._insert(notice, "sms", "dispatched")
        second, _, _ = self._insert(notice, "sms", "dispatched", receipt=receipt)
        for label, ref, tenant in (("missing", "absent-fictional-receipt", T1),
                                   ("ambiguous", receipt, T1), ("foreign", receipt, T2)):
            before = [self._row(first), self._row(second), self._events(card)]
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
            try:
                with self.assertRaises(ValueError) as caught:
                    send.record_dlr(self.conn, tenant_id=tenant, provider_ref=ref, status="delivered", channel="sms")
            finally:
                with self.conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            self._observe("receipt-"+label, error=str(caught.exception))
            self.assertEqual([self._row(first), self._row(second), self._events(card)], before)

    def test_missing_malformed_and_wrong_tenant_refuse_before_moving(self):
        card, notice, _, _ = self._notice()
        delivery, receipt, _ = self._insert(notice, "sms", "dispatched")
        for setting in ("", "bad-tenant", T2):
            before = [self._row(delivery), self._events(card)]
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)", (setting,))
            try:
                with self.assertRaises(ValueError) as caught:
                    send.record_dlr(self.conn, tenant_id=T1, provider_ref=receipt, status="delivered", channel="sms")
            finally:
                with self.conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            self._observe("tenant-refusal", setting=setting, error=str(caught.exception))
            self.assertEqual([self._row(delivery), self._events(card)], before)

    def test_same_word_concurrent_sms_calls_all_return_once(self):
        for word, final in (("delivered", "gateway_accepted"), ("failed", "failed")):
            with self.subTest(word=word):
                card, notice, _, _ = self._notice()
                delivery, receipt, _ = self._insert(notice, "sms", "dispatched")
                before = self._events(card)
                barrier = threading.Barrier(4, timeout=10)
                answers = []
                def race():
                    try:
                        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
                            conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
                            barrier.wait()
                            send.record_dlr(conn, tenant_id=T1, provider_ref=receipt, status=word, channel="sms")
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
                delivery, receipt, _ = self._insert(notice, "sms", "dispatched", ref=ref)
                sibling, _, _ = self._insert(notice, "email", sibling_state, ref=ref)
                send.record_dlr(self.conn, tenant_id=T1, provider_ref=receipt, status="delivered", channel="sms")
                self.assertEqual(self._row(sibling)["state"],
                                 "endpoint_suppressed" if sibling_state == "queued" else sibling_state)
                snapshot = [self._row(delivery), self._row(sibling), self._events(card)]
                send.record_dlr(self.conn, tenant_id=T1, provider_ref=receipt, status="delivered", channel="sms")
                self.assertEqual([self._row(delivery), self._row(sibling), self._events(card)], snapshot)
                self._observe("completed-sibling", origin=sibling_state,
                              delivery=snapshot[0], sibling=snapshot[1])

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
        send.record_dlr(self.conn, tenant_id=T1, provider_ref=receipt, status="delivered", channel="email")
        first = self._row(delivery)
        events = self._events(card)
        self.assertEqual(first["state"], "gateway_accepted")
        self.assertIsNotNone(first["accepted_at"])
        self.assertEqual(len(events)-len(before), 1)
        send.record_dlr(self.conn, tenant_id=T1, provider_ref=receipt, status="delivered", channel="email")
        self.assertEqual(self._row(delivery), first)
        self.assertEqual(self._events(card), events)
        self._observe("legacy-email-null-anchor", row=first, first_event_delta=1,
                      replay_event_delta=0)

    def _interrupt_after_carrier_commit(self, card, delivery, receipt, sibling=None):
        before = self._events(card)
        real_move = send._move
        class Interruption(RuntimeError):
            pass
        def after_real_commit(*args, **kwargs):
            real_move(*args, **kwargs)
            raise Interruption("after real carrier commit, before sibling cancellation")
        with mock.patch.object(send, "_move", side_effect=after_real_commit):
            with self.assertRaises(Interruption):
                send.record_dlr(self.conn, tenant_id=T1, provider_ref=receipt, status="delivered", channel="sms")
        with psycopg.connect(db_util.DSN, autocommit=True) as reader:
            reader.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            self.assertEqual(self._row(delivery, reader)["state"], "gateway_accepted")
            if sibling is not None:
                self.assertEqual(self._row(sibling, reader)["state"], "queued")
            self.assertEqual(len(self._events(card, reader))-len(before), 1)
        self._observe("durable-interruption", primary=self._row(delivery),
                      sibling=self._row(sibling) if sibling else None,
                      primary_event_delta=1)

    def _foreign_queued(self, ref):
        # A lawful unrelated store fixture, not an organic provider send.
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants (tenant_id,slug,display_name,synthetic) "
                        "VALUES (%s,'receipt-foreign','Cedar Fixture University',true) "
                        "ON CONFLICT DO NOTHING", (T2,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T2,))
        try:
            with self.conn.cursor() as cur:
                cur.execute("INSERT INTO spine.cards (tenant_id,base) VALUES "
                            "(%s,'triaged') RETURNING card_id", (T2,))
                card = str(cur.fetchone()[0])
                cur.execute("INSERT INTO spine.audiences "
                            "(tenant_id,card_id,audience_idx,status) "
                            "VALUES (%s,%s,0,'unserved')", (T2, card))
                cur.execute("INSERT INTO spine.notices "
                            "(tenant_id,card_id,audience_idx,state,owner_ref,expiry) "
                            "VALUES (%s,%s,0,'draft','fictional-ops',now()+interval '1 day') "
                            "RETURNING notice_id", (T2, card))
                notice = str(cur.fetchone()[0])
            delivery, _, _ = self._insert(notice, "email", "queued", ref=ref, tenant=T2)
            return card, delivery
        finally:
            self.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))

    def _assert_only_one_cancellation(self, card, before, delivery, primary):
        self.assertEqual(self._row(delivery), primary)
        delta = [e for e in self._events(card) if e not in before]
        self.assertEqual(len(delta), 1)
        self.assertEqual(delta[0]["literal"], "delivery.endpoint_suppressed")
        self.assertEqual(delta[0]["payload"]["why"], "sibling_delivered")
        self.assertEqual(delta[0]["payload"]["channel"], "email")
        return delta

    def test_retry_recovers_only_same_notice_recipient_queued_sibling(self):
        card, notice, ref, _ = self._notice()
        delivery, receipt, _ = self._insert(notice, "sms", "dispatched", ref=ref)
        sibling, _, _ = self._insert(notice, "email", "queued", ref=ref)
        other_person, _, _ = self._insert(notice, "email", "queued")
        other_card, other_notice, _, _ = self._notice()
        other_notice_row, _, _ = self._insert(other_notice, "email", "queued", ref=ref)
        foreign_card, foreign_row = self._foreign_queued(ref)
        others = [other_person, other_notice_row, foreign_row]
        before_others = [self._row(d) for d in others]
        other_events = [self._events(c) for c in (other_card, foreign_card)]
        self._interrupt_after_carrier_commit(card, delivery, receipt, sibling)
        primary = self._row(delivery)
        committed = self._events(card)
        send.record_dlr(self.conn, tenant_id=T1, provider_ref=receipt, status="delivered", channel="sms")
        self._observe("positive-recovery", primary=self._row(delivery),
                      sibling=self._row(sibling), other_rows=[self._row(d) for d in others],
                      event_delta=len(self._events(card))-len(committed))
        self.assertEqual(self._row(sibling)["state"], "endpoint_suppressed")
        delta = self._assert_only_one_cancellation(card, committed, delivery, primary)
        self.assertEqual(delta[0]["payload"]["notice_id"], str(notice))
        self.assertEqual(delta[0]["payload"]["member_ref"], ref)
        self.assertEqual([self._row(d) for d in others], before_others)
        self.assertEqual([self._events(c) for c in (other_card, foreign_card)], other_events)
        all_after = [self._row(d) for d in [delivery, sibling, *others]], self._events(card)
        send.record_dlr(self.conn, tenant_id=T1, provider_ref=receipt, status="delivered", channel="sms")
        self.assertEqual(([self._row(d) for d in [delivery, sibling, *others]],
                          self._events(card)), all_after)

    def test_concurrent_recovery_cancels_once_without_second_primary_seal(self):
        card, notice, ref, _ = self._notice()
        delivery, receipt, _ = self._insert(notice, "sms", "dispatched", ref=ref)
        sibling, _, _ = self._insert(notice, "email", "queued", ref=ref)
        self._interrupt_after_carrier_commit(card, delivery, receipt, sibling)
        primary = self._row(delivery)
        committed = self._events(card)
        barrier = threading.Barrier(4, timeout=10)
        answers = []
        def race():
            try:
                with psycopg.connect(db_util.DSN, autocommit=True) as conn:
                    conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
                    barrier.wait()
                    send.record_dlr(conn, tenant_id=T1, provider_ref=receipt, status="delivered", channel="sms")
                answers.append("returned")
            except Exception as exc:
                answers.append(type(exc).__name__+": "+str(exc))
        threads = [threading.Thread(target=race) for _ in range(4)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout=20)
        self.assertFalse(any(t.is_alive() for t in threads))
        self._observe("concurrent-recovery", answers=answers, primary=self._row(delivery),
                      sibling=self._row(sibling), event_delta=len(self._events(card))-len(committed))
        self.assertEqual(len(answers), 4)
        self.assertEqual(answers, ["returned"]*4)
        self.assertEqual(self._row(sibling)["state"], "endpoint_suppressed")
        self._assert_only_one_cancellation(card, committed, delivery, primary)
        after = [self._row(delivery), self._row(sibling), self._events(card)]
        send.record_dlr(self.conn, tenant_id=T1, provider_ref=receipt, status="delivered", channel="sms")
        self.assertEqual([self._row(delivery), self._row(sibling), self._events(card)], after)

    def test_retry_uses_current_queued_sibling_without_inventing_a_time_cutoff(self):
        card, notice, ref, _ = self._notice()
        delivery, receipt, _ = self._insert(notice, "sms", "dispatched", ref=ref)
        send.record_dlr(self.conn, tenant_id=T1, provider_ref=receipt, status="delivered", channel="sms")
        primary = self._row(delivery)
        committed = self._events(card)
        sibling, _, _ = self._insert(notice, "email", "queued", ref=ref)
        send.record_dlr(self.conn, tenant_id=T1, provider_ref=receipt, status="delivered", channel="sms")
        self._observe("later-current-queued", primary=self._row(delivery),
                      sibling=self._row(sibling), event_delta=len(self._events(card))-len(committed))
        self.assertEqual(self._row(sibling)["state"], "endpoint_suppressed")
        self._assert_only_one_cancellation(card, committed, delivery, primary)

    # ── G-A3 (ruling 149): the ordered pairs and the seeded sequences ──

    def _one(self, guards, phrase):
        hits = [g for g in guards if phrase in g]
        self.assertEqual(len(hits), 1, f"{phrase!r} names {len(hits)} of 0089's guards")
        return hits[0]

    def _refusal(self, exc, guards):
        """The store's own name for a refusal: its CHECK's name, or the one
        0089 sentence the message is (each `%` there an argument)."""
        if exc.diag.constraint_name:
            return exc.diag.constraint_name
        said = exc.diag.message_primary or ""
        hits = [g for g in guards
                if re.fullmatch(".+?".join(map(re.escape, g.split("%"))), said, re.S)]
        return hits[0] if len(hits) == 1 else "unnamed: " + said

    def _state(self, card, delivery, tenant=T1):
        """The row, and the Counter of (from, to) its staged
        `delivery.state_changed` rows carry, read in one statement."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT to_jsonb(d), (SELECT jsonb_agg(jsonb_build_array("
                        "e.payload->>'from', e.payload->>'to')) FROM spine.event_staging e "
                        "WHERE e.tenant_id = d.tenant_id AND e.card_id = %s "
                        "AND e.literal = 'delivery.state_changed' "
                        "AND e.payload->>'delivery_id' = d.delivery_id::text) "
                        "FROM spine.delivery_projections d "
                        "WHERE d.tenant_id = %s AND d.delivery_id = %s", (card, tenant, delivery))
            row, moves = cur.fetchone()
        return row, Counter(map(tuple, moves or []))

    def test_every_ordered_state_pair_per_channel_at_the_store(self):
        """8 origins × 9 destinations per Phase 1 channel: the eight states an
        sms or email row can hold, into the nine the store's CHECK names; the
        ninth origin, read, is asserted unplaceable. A row is placed at `from`
        by INSERT (creation is the store's free grain, 0070) and moved by the
        product's one mover, `send._move`: an UPDATE keyed on tenant, delivery
        and `state = from`, its staged event in the same transaction. A
        same-state write is a bare `SET state`, because no product path asks
        `_move` for one. The role is the fixture's owner: 0089's trigger is
        ENABLE ALWAYS and fires for it. Expectations come from the model's
        `store_move`, never from `_DLR_MOVE`."""
        body, guards = _law()
        mutable = set(re.findall(r"'(\w+)'", re.search(
            r"mutable text\[\] := ARRAY\[(.*?)\]", body, re.S).group(1)))
        with self.conn.cursor() as cur:
            cur.execute("SELECT pg_get_constraintdef(oid) FROM pg_constraint WHERE "
                        "conrelid = 'spine.delivery_projections'::regclass "
                        "AND conname = 'delivery_projections_state_check'")
            store_states = set(re.findall(r"'(\w+)'::text", cur.fetchone()[0]))
            cur.execute("SELECT prosrc FROM pg_proc WHERE "
                        "oid = 'spine.delivery_moves_are_lawful()'::regprocedure")
            live = cur.fetchone()[0]
            cur.execute("SELECT column_name, data_type FROM information_schema.columns "
                        "WHERE table_schema = 'spine' AND table_name = 'delivery_projections'")
            types = dict(cur.fetchall())
        self.assertEqual(store_states, set(STATES) | {READ},
                         "the store names states this matrix does not walk")
        self.assertEqual(live.strip(), body.strip(),
                         "the store runs a move law that is not 0089's text")
        name = {"edge": self._one(guards, "no such edge"),
                "ceiling": "delivery_honesty_ceiling"}
        history = self._one(guards, "who was messaged")
        probes = [(history, f"{c} = " + REWRITE[types[c]].format(c)) for c in sorted(HISTORY)]
        probes += [(self._one(guards, phrase), write) for phrase, write in GUARD_PROBES]
        self.assertEqual({guard for guard, _ in probes} | {name["edge"]}, set(guards),
                         "a guard in 0089's text has no probe here")
        card, notice, _, _ = self._notice()
        seen = {channel: set() for channel in CHANNELS}
        visited, coerced, answers = set(), [], Counter()
        for channel, frm, to in itertools.product(CHANNELS, STATES, STATES + (READ,)):
            with self.subTest(channel=channel, pair=(frm, to)):
                delivery, _, _ = self._insert(notice, channel, frm)
                before, _ = self._state(card, delivery)
                error = None
                try:
                    if frm == to:
                        with self.conn.transaction():
                            self.conn.execute("UPDATE spine.delivery_projections SET state = %s "
                                              "WHERE tenant_id = %s AND delivery_id = %s",
                                              (to, T1, delivery))
                    else:
                        send._move(self.conn, tenant_id=T1, card_id=card,
                                   delivery_id=delivery, expect=frm, to=to)
                except psycopg.Error as exc:
                    error = self._refusal(exc, guards)
                    seen[channel].add(error)
                visited.add((channel, frm, to))
                answers[channel, "admitted" if error is None else "refused"] += 1
                after, moves = self._state(card, delivery)
                want = store_move(channel, frm, to)
                if error is None and want is not None and upward(frm, to):
                    coerced.append((channel, frm, to))
                self.assertEqual(error, name.get(want))
                if error is not None or frm == to:
                    self.assertEqual(after, before)
                    self.assertEqual(moves, Counter())
                else:
                    moved = ("state", "detail", "updated_at", "attempt_count", "accepted_at")
                    self.assertEqual(after["state"], to)
                    self.assertEqual(_without(after, *moved), _without(before, *moved))
                    if before["accepted_at"] is not None:
                        self.assertEqual(after["accepted_at"], before["accepted_at"])
                    self.assertEqual(moves, Counter({(frm, to): 1}))
        for channel in CHANNELS:
            with self.subTest(channel=channel, origin=READ):
                error = None
                try:
                    with self.conn.transaction():
                        self._insert(notice, channel, READ)
                except psycopg.Error as exc:
                    error = self._refusal(exc, guards)
                self.assertEqual(error, name["ceiling"], "a read row was placed")
            # Every probe on a row at each origin: a guard narrowed by the
            # row's state (a queued row's address rewritten before any send)
            # is refused here too. The row is given an accept moment, a fetch
            # record and a deferral first, so each predicate has one to guard.
            probed = 0
            for origin in STATES:
                delivery, _, _ = self._insert(notice, channel, origin)
                self.conn.execute("UPDATE spine.delivery_projections SET "
                                  "accepted_at = COALESCE(accepted_at, now()), "
                                  "first_fetched_at = now(), fetch_count = 2, "
                                  "deferred_until = now() + interval '1 day' "
                                  "WHERE tenant_id = %s AND delivery_id = %s", (T1, delivery))
                for guard, write in probes:
                    with self.subTest(channel=channel, origin=origin, write=write):
                        before, _ = self._state(card, delivery)
                        error = None
                        try:
                            with self.conn.transaction():
                                self.conn.execute(f"UPDATE spine.delivery_projections SET {write} "
                                                  "WHERE tenant_id = %s AND delivery_id = %s",
                                                  (T1, delivery))
                        except psycopg.Error as exc:
                            error = self._refusal(exc, guards)
                            seen[channel].add(error)
                        probed += 1
                        self.assertEqual(error, guard)
                        self.assertEqual(self._state(card, delivery)[0], before)
            self._observe("pair-matrix", channel=channel,
                          pairs=sum(1 for v in visited if v[0] == channel),
                          admitted=answers[channel, "admitted"],
                          refused=answers[channel, "refused"], probes=len(probes),
                          probe_origins=len(STATES), probe_writes=probed,
                          refusal_names_seen=len(seen[channel]), guards_in_0089=len(guards))
        self.assertEqual(visited, set(itertools.product(CHANNELS, STATES, STATES + (READ,))))
        self.assertEqual(len(visited), 144)
        self.assertEqual(coerced, [], "a pair coerced a row up the store's own ladder")
        for channel in CHANNELS:
            self.assertEqual(seen[channel], set(guards) | {name["ceiling"]},
                             f"{channel}: a store refusal was never seen, or seen unnamed")
        self.assertEqual(set(types) - mutable, HISTORY,
                         "0089's first guard keeps other columns than the model's HISTORY")

    def _walk(self, card, delivery, channel, index, plan, cells, tally, tenant=T1):
        """One seeded sequence: the send's outcome, then each receipt word
        through `record_dlr`. After every step the row and its staged moves
        are held to the model, so a failure names the first failing
        sequence's shortest failing prefix (not a shrunk counterexample)."""
        outcome, words = plan
        cells.add(("sending", outcome))
        tally[channel, "send:" + outcome] += 1
        landed = {"accept": ACCEPT[channel], "refused": "failed",
                  "ambiguous": "outcome_ambiguous"}[outcome]
        prefix = [f"send:{outcome}"]
        moves = [("queued", "sending"), ("sending", landed)]

        def where():
            return (f"seed {SEED}, block {index - index % CROWD}, {channel} sequence "
                    f"{index}, the first failing sequence's shortest failing prefix {prefix}")

        def held(staged):
            extra = staged - Counter(moves)
            self.assertFalse([m for m in extra if upward(*m)], "an upward coercion on the "
                             "store's own ladder (a read claim is one): " + where())
            self.assertEqual(staged, Counter(moves), "one staged event per state "
                             "change, none on a refusal or replay: " + where())

        row, staged = self._state(card, delivery, tenant=tenant)
        self.assertEqual((row["state"], row["receipt_ref"] is not None,
                          row["accepted_at"] is not None),
                         (landed, outcome == "accept", outcome == "accept"), where())
        held(staged)
        anchor, state = row["accepted_at"], landed
        for word in words:
            prefix.append(word)
            cells.add((state, word))
            want = expected(channel, state, word)
            before = row
            try:
                send.record_dlr(self.conn, tenant_id=tenant, provider_ref=row["receipt_ref"],
                                status=word, channel=channel)
                got = None
            except ValueError:
                got = "refused"
            except Exception as exc:  # anything but the writer's refusal is a failure
                got = f"{type(exc).__name__}: {exc}"
            row, staged = self._state(card, delivery, tenant=tenant)
            self.assertEqual((got, row["state"]),
                             (None if want.admitted else "refused", want.state), where())
            if got is None and want.state != state:
                kept = ("state", "detail", "updated_at")
                self.assertEqual(_without(row, *kept), _without(before, *kept), where())
                moves.append((state, want.state))
            else:
                self.assertEqual(row, before, where())
            held(staged)
            tally[channel, "refused" if got else
                  "moved" if want.state != state else "same fact"] += 1
            state = want.state
        self.assertEqual(row["accepted_at"], anchor, "the accept moment moved: " + where())

    def test_1000_seeded_sequences_per_channel_through_the_receipt_writer(self):
        """SEQUENCES seeded sequences per Phase 1 channel, CROWD people to a
        notice: the real send path over a seeded fake wire decides each
        row's outcome, then `record_dlr` takes each receipt word. After every
        step: the row the model gives, zero upward coercions on the store's
        own ladder (no read claimed), one staged event per state change and
        none on a refusal or replay, the accept anchor unmoved. At the end:
        every model cell reachable from the accept was visited within the
        bound. The SMS accept rung is the model's ACCEPT, as built."""
        # ponytail: receipt words enter `record_dlr` as a library call, not
        # through POST /webhooks/email/events, so the route's translation of
        # ESP event names is not walked here; drive the email leg through the
        # route if a route-level matrix is wanted.
        plans = {channel: _sequences(channel) for channel in CHANNELS}
        cells = {channel: set() for channel in CHANNELS}
        tally = Counter()
        # Gate 6 (#655) enforces the rolling-window aggregate cap across
        # single-signature notices of one campus. Each 100-person block of the
        # 1,000-sequence receipt matrix runs on its own synthetic campus so
        # each block stays under E9.2's 150 cap while keeping all 1,000
        # distinct recipients and every sequence assertion intact.
        try:
            for start in range(0, SEQUENCES, CROWD):
                block_tenant = self._fresh_tenant(f"seq-{start}")
                members = [(f"crowd-{start + j}", "+1201" + f"55501{j:02d}",
                            f"crowd-{start + j}@example.edu") for j in range(CROWD)]
                card, notice, _, outbox = self._notice(
                    organic=True, members=members, tenant=block_tenant)
                sms, email = (SeededWire({m[k]: plans[channel][start + j][0]
                                          for j, m in enumerate(members)})
                              for k, channel in ((1, "sms"), (2, "email")))
                block = f"seed {SEED}, block {start}"
                try:
                    send.run_send(self.conn, tenant_id=block_tenant, outbox_id=outbox,
                                  claimant="g-a3-sequences", adapter=sms,
                                  email_adapter=email)
                except Exception as exc:  # a send-path failure names its block too
                    self.fail(f"{block}: run_send raised {type(exc).__name__}: {exc}")
                self.assertEqual((len(sms.calls), len(email.calls)), (CROWD, CROWD), block)
                with self.conn.cursor() as cur:
                    cur.execute("SELECT recipient_ref, channel, delivery_id::text "
                                "FROM spine.delivery_projections "
                                "WHERE tenant_id = %s AND notice_id = %s",
                                (block_tenant, notice))
                    minted = {(ref, channel): d for ref, channel, d in cur.fetchall()}
                for j, (ref, _, _) in enumerate(members):
                    for channel in CHANNELS:
                        self._walk(card, minted[(ref, channel)], channel, start + j,
                                   plans[channel][start + j], cells[channel], tally,
                                   tenant=block_tenant)
        finally:
            self.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        for channel in CHANNELS:
            self._observe("seeded-sequences", channel=channel, seed=SEED,
                          sequences=SEQUENCES, cells=len(cells[channel]),
                          **{k: n for (c, k), n in sorted(tally.items()) if c == channel})
            missing = _reachable(channel) - cells[channel]
            self.assertEqual(missing, set(),
                             f"seed {SEED}: the bound of {SEQUENCES} {channel} sequences was "
                             "reached before these model cells were visited")

    def test_the_TWELVE_NAMED_CONDITIONS_are_ABSENT_and_the_FOUNDERS_to_publish(self):
        """AC-3's floor asserts the sealed lane's twelve named per-channel
        conditions as mandatory members of the generated coverage. Their list
        is in no file this repository may open: the founder publishes it
        (ruling 149 of 2026-09-30), and the model holds it as
        NAMED_CONDITIONS, empty until then. This test asserts that emptiness
        and nothing else, so its pass says the named leg is ABSENT, never that
        it is covered. The day the tuple fills, this reds until an agent that
        did not build it rewrites it into the membership assertion over the
        sequences' coverage."""
        self._observe("named-conditions", asserted=0,
                      whose="the founder's to publish (ruling 149)")
        self.assertEqual(NAMED_CONDITIONS, (),
                         "the twelve are published: assert each as a member of the "
                         "generated coverage here, by an agent that did not build it")
