"""THE PROVIDER'S ANSWER — both doors, and what each rung is worth.

**HALF ONE (the original slice): the cascade cancels its fallback.** The
D3 door found the "cascade" was a STAGGER, not a fallback — nothing read
the sibling row's fate, so a member whose SMS arrived still got the
staggered email when the window elapsed. The honest cancel needs the
carrier's answer (a DLR), which arrives at `record_dlr`. When the primary
is CONFIRMED delivered while the fallback still waits, the still-queued
sibling is withdrawn-not-sent — the person has the notice already.

A sibling already AT THE WIRE (sending/gateway_accepted) is deliberately
NOT cancelled: its bytes may be out, and canon's duplicates-over-drops
tolerates that. The cancel prevents a send that has not happened.

**THE SMS RUNG THAT CANCELS IS THE CARRIER'S (the founder's ruling of
2026-09-30).** §5.6a's SMS row grounds `dispatched` in the provider's API
accept and `gateway_accepted` in the carrier's DLR `delivered`, so an SMS
primary rests at `dispatched` until its carrier reports, and only that
report — `dispatched → gateway_accepted` — cancels the held sibling.

**AND THE ESP'S DOOR ANSWERS ONLY FOR EMAIL.** `POST /webhooks/email/events`
finds a row by its provider ref alone, so without a door check a
`Delivery` posted there with an SMS row's ref would earn that row the
carrier's rung, and a `Bounce` would kill it. Both are refused, the row
kept, and the log line names the row's channel and the door, never the
ref or the number. The carrier's half is `record_dlr(…, door="sms")`,
played here through the library until a carrier-report route exists.

**HALF TWO: `record_dlr` LEARNS EMAIL, AND THE WEBHOOK THAT FEEDS IT.**
Until now this function was SMS-shaped in every joint — hard-filtered to
`state='gateway_accepted'`, with no channel predicate at all — so an
email "delivered" fed to it wrote `carrier_delivered`, a rung §5.6a
(ARCHITECTURE.md:799) gives email on NO evidence whatsoever. The canon
table for email reads: ESP accept = `dispatched` · **recipient MX SMTP
250 = `gateway_accepted`** · bounces DEMOTE · confirmed-read never
claimed. So the three ratified email moves are `dispatched →
gateway_accepted` (the MX answered), `dispatched → failed` (a bounce
before it ever did), and `gateway_accepted → failed` (the async bounce,
which is what "bounces demote" MEANS).

**AND THE SIBLING CANCEL DOES NOT FOLLOW EMAIL UP.** Its law is about
*"CONFIRMED delivered"* proof, and an MX 250 is canon's own stated
ceiling — *"accepted by their mail server"*, not a person. Cancelling a
queued SMS on it would trade a tolerated DUPLICATE for a possible DROP
(the mailbox can still bounce afterwards — that is why the demote edge
exists), which is canon's duplicates-over-drops rule run backwards. The
cancel is keyed on the RUNG REACHED, not on the word received, so it
stays where the proof is.

**AN ESP COMPLAINT LANDS (founder ruling 7, 2026-08-11).** A complaint is
the RECIPIENT's own STOP, said to their provider instead of to us, and it
is honored like one: the endpoint is suppressed in `channel_suppressions`
(source='complaint' — ruling 5's ONE store) and the row goes `failed`,
with 'dlr:complaint' in the seal so a complaint and a hard bounce never
read the same. It was refused BY NAME until the ruling existed, which was
honest then and would be a silent drop now. The ratified Q-38 band still
overrides the suppression for safety classes — `test_cascade_wire` holds
that half.

**HALF THREE: TWO PROVIDER EVENTS RACING ABOUT ONE SEND DO NOT CANCEL
EACH OTHER OUT.** A Delivery and a Bounce can both read `dispatched`,
and the CAS admits exactly one of them. Answering the LOSER like a
duplicate — which the route's anti-oracle 200 does — stops the ESP's
retries, so a Bounce that lost to a Delivery is GONE FOREVER and the row
reads *"their mail server accepted it"* for a message that bounced: no
restore-reach opens, no hard bounce ever suppresses. The two racers are
the same fact only when they carry the same word. So `record_dlr`
RE-DECIDES a lost race against what the winner actually wrote, and the
losing bounce lands `gateway_accepted → failed` — the demote edge this
file's own half-two witness ratifies. The witness below races both
events on TWO DOZEN rows and holds every one of them to `failed` — the
count said "a dozen" and the witness runs 24 (lens A's F3: a witness
described smaller than it is teaches the next reader to trust a weaker
proof than the one that actually ran).
"""
import json
import logging
import os
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.restore_reach import (  # noqa: E402
    open_restore_reach_tasks)
from packages.spine.notify.send import record_dlr  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)


class CascadeCancel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)
        #: THE SAME APP, ANSWERING LIKE THE REAL SOCKET DOES. The default
        #: TestClient RE-RAISES a route's exception in the CALLER's thread
        #: instead of returning the 500 an ESP would receive — which in a
        #: barrier race means the losing racer DIES SILENTLY and its
        #: status code never reaches the assertion. The race witnesses
        #: below use this one, so a regression reads as an actual 5xx.
        cls.raw = TestClient(app, raise_server_exceptions=False)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.rel = "cascade-cancel/v1"
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            ont = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (cc)',"
                "'2026-08-08','cc') ON CONFLICT DO NOTHING", (cls.rel,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s) "
                "ON CONFLICT DO NOTHING", (T1, cls.rel, ont,
                '{"source":"synthetic fixture","ingestion_run":"cc"}'))
            for sfx in ("held", "failed", "wire", "mx", "bnc", "abnc",
                        "cmp", "cmpidem", "smscmp", "dupbnc", "cmpbnc", "idem",
                        "cd", "sib",
                        "hook", "hookid",
                        "hookcmp", "hookrace", "hookbnc", "door", "doorbnc"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',%s) "
                    "ON CONFLICT DO NOTHING",
                    (T1, cls.rel, ont, f"space-cc-{sfx}", f"CC {sfx}",
                     '{"source_document": "plan.pdf"}'))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _active_notice(self, sfx):
        """Walk a real card to an ACTIVE notice with one resident, ready
        to be given whatever delivery rows a witness needs. Its OWN card,
        so a seal-count assertion sees only its own test."""
        space = f"space-cc-{sfx}"
        ref = f"cc-{sfx}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            self.card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'residence',%s,'sis.housing',"
                "%s,%s)", (T1, ref, space, NOW - timedelta(days=30),
                           NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(self.conn, tenant_id=T1,
                                   card_id=self.card, entities=[space],
                                   owner_ref="ops-lead", now=NOW)
        notice = drafted["notice_id"]
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref="dean-rivera", reason="cc")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = 'notice_active', "
                        "expiry = now() + interval '1 day' "
                        "WHERE notice_id = %s", (notice,))
        return notice, ref

    def _two_channel_notice(self, sfx, sib_state):
        """A notice with an SMS leg at `dispatched` — the provider took it,
        and it awaits the carrier's DLR — and an email sibling in
        `sib_state`."""
        notice, ref = self._active_notice(sfx)
        receipt = f"SM-{sfx}"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, "
                "receipt_ref) VALUES (%s,%s,%s,'sms','+15550153',"
                "'dispatched',%s)", (T1, notice, ref, receipt))
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, "
                "deferred_until) VALUES (%s,%s,%s,'email',"
                "'m@example.edu',%s,now()+interval '10 minutes')",
                (T1, notice, ref, sib_state))
        return notice, ref, receipt

    def _email_leg(self, sfx, state, *, sms_state=None,
                   endpoint="m@example.edu"):
        """A notice whose EMAIL row sits in `state` carrying an ESP
        receipt — the shape a provider webhook answers about. `sms_state`
        adds a sibling SMS leg for the same person when the witness needs
        one. Rows are INSERTed at the state under test rather than driven
        there: creation-state freedom is `delivery_projections`' ratified
        grain (0070), and the WORKER's own landing has its own witness in
        `test_send_worker`.

        `endpoint` is a witness's own when it writes a SUPPRESSION: the
        store holds ONE LIVE row per (channel, endpoint), so witnesses
        sharing a mailbox would read each other's stops."""
        notice, ref = self._active_notice(sfx)
        receipt = f"SES-{sfx}"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, "
                "receipt_ref) VALUES (%s,%s,%s,'email',%s,"
                "%s,%s)", (T1, notice, ref, endpoint, state, receipt))
            if sms_state is not None:
                cur.execute(
                    "INSERT INTO spine.delivery_projections (tenant_id, "
                    "notice_id, recipient_ref, channel, endpoint, state, "
                    "deferred_until) VALUES (%s,%s,%s,'sms','+15550153',"
                    "%s,now()+interval '10 minutes')",
                    (T1, notice, ref, sms_state))
        return notice, ref, receipt

    def _state(self, notice, ref, channel):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.delivery_projections "
                        "WHERE notice_id = %s AND recipient_ref = %s "
                        "AND channel = %s", (notice, ref, channel))
            return cur.fetchone()[0]

    def _state_seals(self):
        """Every `delivery.state_changed` sealed on THIS test's own card —
        the chain-append count an unauthenticated webhook must not be able
        to grow (`api/app.py`'s `_sms_consent` lesson, one table over)."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "card_id = %s AND literal = "
                        "'delivery.state_changed'", (self.card,))
            return cur.fetchone()[0]

    def _email_state(self, notice, ref):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, detail FROM "
                        "spine.delivery_projections WHERE notice_id = %s "
                        "AND recipient_ref = %s AND channel = 'email'",
                        (notice, ref))
            return cur.fetchone()

    def test_a_DELIVERED_primary_CANCELS_the_held_fallback(self):
        notice, ref, receipt = self._two_channel_notice("held", "queued")
        record_dlr(self.conn, tenant_id=T1, provider_ref=receipt,
                   status="delivered")
        state, detail = self._email_state(notice, ref)
        self.assertEqual(state, "endpoint_suppressed",
                         "the fallback email fired even though the SMS was "
                         "delivered — the member got the notice twice")
        self.assertIn("delivered first", (detail or "").lower())
        # the cancellation is SEALED per row, not only projected.
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "card_id = %s AND literal = "
                        "'delivery.endpoint_suppressed' AND "
                        "payload->>'why' = 'sibling_delivered'",
                        (self.card,))
            self.assertEqual(cur.fetchone()[0], 1,
                             "the cancellation left no chain record")

    def test_a_FAILED_primary_does_NOT_cancel_the_fallback(self):
        """The whole point of a fallback: if the primary FAILED, the
        held email must still go."""
        notice, ref, receipt = self._two_channel_notice("failed", "queued")
        record_dlr(self.conn, tenant_id=T1, provider_ref=receipt,
                   status="failed")
        state, _ = self._email_state(notice, ref)
        self.assertEqual(state, "queued",
                         "a FAILED primary cancelled its own fallback — "
                         "the member gets nothing")

    def test_a_sibling_AT_THE_WIRE_is_NOT_cancelled(self):
        """A sibling already sending/accepted may have bytes out;
        duplicates-over-drops tolerates that — the cancel only prevents an
        un-happened send."""
        notice, ref, receipt = self._two_channel_notice(
            "wire", "gateway_accepted")
        record_dlr(self.conn, tenant_id=T1, provider_ref=receipt,
                   status="delivered")
        state, _ = self._email_state(notice, ref)
        self.assertEqual(state, "gateway_accepted",
                         "a sibling already at the wire was reached back "
                         "and cancelled — unsending what may already have "
                         "left")

    # ── HALF TWO: the DLR learns which channel it is answering about ──

    def test_a_BOUNCE_BEFORE_the_MX_EVER_ANSWERED_is_failed(self):
        """The ESP took it and the mailbox refused it — the message never
        reached a mail server that would keep it. `dispatched → failed`,
        the second of the three ratified email moves."""
        notice, ref, receipt = self._email_leg("bnc", "dispatched")
        record_dlr(self.conn, tenant_id=T1, provider_ref=receipt,
                   status="failed")
        self.assertEqual(self._state(notice, ref, "email"), "failed")

    def test_an_ASYNC_BOUNCE_AFTER_the_MX_accepted_DEMOTES_the_row(self):
        """**"BOUNCES DEMOTE" IS THE TABLE'S OWN PHRASE**, and this is the
        move it names: the MX said 250, and minutes later the mailbox
        bounced anyway. The record goes DOWN. A machine that only ever
        moved rows upward would hold `gateway_accepted` for a person
        nothing ever reached — the exact "sent can never quietly mean
        reached" failure §5.6a closes with."""
        notice, ref, receipt = self._email_leg("abnc", "gateway_accepted")
        record_dlr(self.conn, tenant_id=T1, provider_ref=receipt,
                   status="failed")
        self.assertEqual(
            self._state(notice, ref, "email"), "failed",
            "a bounce arriving after the MX accept left the row claiming "
            "the mail server still has it")

    def _live_suppression(self, endpoint, channel="email"):
        with self.conn.cursor() as cur:
            cur.execute("SELECT suppressed, source FROM "
                        "spine.channel_suppressions WHERE tenant_id = %s "
                        "AND channel = %s AND endpoint = %s "
                        "AND superseded_at IS NULL",
                        (T1, channel, endpoint))
            return cur.fetchall()

    def _seal_details(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "card_id = %s AND literal = "
                        "'delivery.state_changed' ORDER BY created_at",
                        (self.card,))
            return [p["detail"] for (p,) in cur.fetchall()]

    def test_an_ESP_COMPLAINT_SUPPRESSES_the_ENDPOINT_and_FAILS_the_row(self):
        """**FOUNDER RULING 7 (2026-08-11): THE COMPLAINT LANDS.** A
        complaint ("this is spam") is not evidence about anyone's mail
        server — it is the RECIPIENT's own STOP, said to their provider
        instead of to us, and the ruling honors it exactly like the STOP
        it is: the endpoint suppressed in `channel_suppressions`
        (source='complaint' — ruling 5's one store, 0007's table declared
        dead by 0090) and the row `failed` down its own ratified edge.

        Until the ruling it was refused BY NAME, which was honest while
        the question was open and would be a silent drop the day it was
        answered. THE SEAL SAYS WHICH FACT ENDED IT: 'dlr:complaint',
        never a bare failure — a complaint and a hard bounce are
        different things about a person and the record does not blur
        them. The suppression is not a silence: `test_cascade_wire` holds
        the other half, where the ratified Q-38 band still overrides
        it."""
        notice, ref, receipt = self._email_leg("cmp", "gateway_accepted",
                                               endpoint="cmp@example.edu")
        record_dlr(self.conn, tenant_id=T1, provider_ref=receipt,
                   status="complaint")
        self.assertEqual(
            self._state(notice, ref, "email"), "failed",
            "the complaint left the row claiming the recipient's mail "
            "server still holds a message they reported as spam")
        self.assertEqual(
            self._live_suppression("cmp@example.edu"),
            [(True, "complaint")],
            "the endpoint was not suppressed — the ruling's whole "
            "consequence, and the half a person actually feels")
        self.assertEqual(self._seal_details(), ["dlr:complaint"],
                         "the seal does not say the complaint ended this "
                         "row — a bounce and a complaint would read the "
                         "same in the record forever")

    def test_a_COMPLAINT_AFTER_A_BOUNCE_still_SUPPRESSES(self):
        """**THE ORDERING LAW, HELD (the arc-B door's P2-1).** The
        suppression is written FIRST and OUTSIDE the move's CAS for
        exactly one scenario: a complaint arriving AFTER a bounce
        already parked the row at `failed`. There the move is the
        identity return — and a suppression written behind it would be
        LOST, silently dropping ruling 7's whole consequence for
        precisely the person who bounced and then said "this is spam".
        The door proved the hole live: folding the write into the loop
        left 53/53 witnesses green while this exact person's STOP
        vanished. This witness is what now goes red instead."""
        notice, ref, receipt = self._email_leg("cmpbnc", "dispatched",
                                               endpoint="cb@example.edu")
        record_dlr(self.conn, tenant_id=T1, provider_ref=receipt,
                   status="failed")
        self.assertEqual(self._state(notice, ref, "email"), "failed",
                         "the bounce did not park the row")
        self.assertEqual(self._live_suppression("cb@example.edu"), [],
                         "a bare bounce must not suppress (ruling 6's "
                         "interim: no bounceType, no suppression)")
        record_dlr(self.conn, tenant_id=T1, provider_ref=receipt,
                   status="complaint")
        self.assertEqual(
            self._live_suppression("cb@example.edu"),
            [(True, "complaint")],
            "the complaint after the bounce suppressed NOTHING — the "
            "write sat behind the identity return and the person who "
            "bounced then said spam lost their STOP")

    def test_a_REPEATED_COMPLAINT_writes_NOTHING_NEW(self):
        """SNS retries. The endpoint is already stopped and the row is
        already `failed`, so a second complaint must add no second
        suppression row — the store is UNDELETABLE, so churn from an
        unauthenticated port is permanent — and seal no second state
        change (`_sms_consent`'s lesson and the notice page's
        first-counted-fetch-only seal, the same law a third time)."""
        notice, ref, receipt = self._email_leg("cmpidem", "dispatched",
                                               endpoint="idem@example.edu")
        record_dlr(self.conn, tenant_id=T1, provider_ref=receipt,
                   status="complaint")
        seals = self._state_seals()
        for _ in range(3):
            record_dlr(self.conn, tenant_id=T1, provider_ref=receipt,
                       status="complaint")
        self.assertEqual(self._state_seals(), seals,
                         "a retried complaint sealed another state change "
                         "— the record churns on the provider's retry "
                         "schedule")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.channel_suppressions "
                        "WHERE tenant_id = %s AND endpoint = %s",
                        (T1, "idem@example.edu"))
            self.assertEqual(cur.fetchone()[0], 1,
                             "the retries grew the suppression store, "
                             "which cannot be pruned afterwards")

    def test_a_COMPLAINT_about_an_SMS_row_SUPPRESSES_NOTHING(self):
        """**A CONSENT ACT MUST NOT BE INVENTED AT AN UNAUTHENTICATED
        PORT.** Ruling 7 is about an ESP complaint; `_dlr_row` finds a row
        by its PROVIDER REF and does not care which door the event came
        through. So an SMS receipt posted to the email webhook would stop
        a PHONE on a ruling that never mentioned one — unless the
        suppression is gated on the channels whose complaint law actually
        exists, which is derived from `_DLR_MOVE` itself so it can never
        outrun the moves. An unruled complaint suppresses nothing and
        refuses loudly: that is what unruled means."""
        notice, ref = self._active_notice("smscmp")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, "
                "receipt_ref) VALUES (%s,%s,%s,'sms','+15550151',"
                "'gateway_accepted','SM-smscmp')", (T1, notice, ref))
        with self.assertRaises(ValueError) as caught:
            record_dlr(self.conn, tenant_id=T1, provider_ref="SM-smscmp",
                       status="complaint")
        self.assertIn("no lawful move", str(caught.exception))
        self.assertEqual(
            self._live_suppression("+15550151", channel="sms"), [],
            "an ESP-shaped complaint stopped a PHONE — no ruling covers "
            "that, and the store cannot be un-written")
        self.assertEqual(self._state(notice, ref, "sms"), "gateway_accepted",
                         "the unruled complaint moved the row anyway")

    def test_a_DUPLICATE_BOUNCE_takes_the_SILENT_IDENTITY_RETURN(self):
        """**LENS A's F1: THE TAIL CLAUSE TOLD A DUPLICATE ITS FACT WAS
        LOST.** A retried Bounce reads a row already `failed` — the same
        fact told twice, exactly like the retried Delivery its twin
        witness covers. But `_DLR_MOVE` carried no
        ("email","failed","failed") key, so the duplicate fell through to
        the LOUD refusal and the webhook logged that this bounce is NOT
        on the record — about a bounce that IS on the record, by this
        function's own hand. That line is the only place an operator
        learns a provider is answering about sends we do not have, and
        every real SNS retry would have filled it with noise.

        So the log silence is asserted, not just the state: a witness
        that only checked the row would pass while the operator's one
        signal drowned."""
        notice, ref, receipt = self._email_leg("dupbnc", "dispatched",
                                               endpoint="dup@example.edu")
        self.assertEqual(self._hook(receipt, "Bounce").status_code, 200)
        self.assertEqual(self._state(notice, ref, "email"), "failed")
        seals = self._state_seals()
        with self.assertNoLogs("packages.spine.api.app", level="WARNING"):
            self.assertEqual(self._hook(receipt, "Bounce").status_code, 200,
                             "a duplicate bounce answered outside the "
                             "anti-oracle 200")
        self.assertEqual(self._state_seals(), seals,
                         "the duplicate bounce grew the chain")
        self.assertEqual(self._state(notice, ref, "email"), "failed")

    def test_a_REPEATED_delivery_event_CHANGES_NOTHING_AT_ALL(self):
        """**AN UNAUTHENTICATED PORT MUST NOT BE AN UNBOUNDED
        CHAIN-APPEND PRIMITIVE** — `_sms_consent`'s lesson (`opted_out IS
        DISTINCT FROM`) and the notice page's first-counted-fetch-only
        seal, both in `api/app.py`, are the same law. ESPs retry; a
        same-state move is LAWFUL in the schema (`OLD.state = NEW.state`
        returns NEW), so without a guard every retry would rewrite the
        row and seal another `delivery.state_changed` forever."""
        notice, ref, receipt = self._email_leg("idem", "dispatched")
        record_dlr(self.conn, tenant_id=T1, provider_ref=receipt,
                   status="delivered")
        after_first = self._state_seals()
        with self.conn.cursor() as cur:
            cur.execute("SELECT updated_at FROM spine.delivery_projections "
                        "WHERE notice_id = %s AND channel = 'email'",
                        (notice,))
            stamp = cur.fetchone()[0]
        record_dlr(self.conn, tenant_id=T1, provider_ref=receipt,
                   status="delivered")
        self.assertEqual(self._state(notice, ref, "email"),
                         "gateway_accepted")
        self.assertEqual(self._state_seals(), after_first,
                         "a retried delivery event sealed a second state "
                         "change — the record churns on the provider's "
                         "retry schedule")
        with self.conn.cursor() as cur:
            cur.execute("SELECT updated_at FROM spine.delivery_projections "
                        "WHERE notice_id = %s AND channel = 'email'",
                        (notice,))
            self.assertEqual(cur.fetchone()[0], stamp,
                             "the retry rewrote the row's clock")

    def test_a_BOUNCE_AFTER_carrier_delivered_dies_LOUDLY_at_the_SCHEMA(self):
        """`carrier_delivered → failed` is not in the edge list and this
        slice does not add it: a late contradiction after a carrier said
        DELIVERED is a recordability question nobody has ruled (the send
        worker's docstring names it as open). It must fail LOUDLY rather
        than quietly rewrite a delivery that was reported as made — and
        both doors are witnessed: the SCHEMA refuses the move by its own
        sentence, and `record_dlr` never even attempts it, because a
        terminal row is outside every channel's answerable set."""
        notice, ref = self._active_notice("cd")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, "
                "receipt_ref) VALUES (%s,%s,%s,'sms','+15550153',"
                "'carrier_delivered','SM-cd')", (T1, notice, ref))
        with self.assertRaises(psycopg.errors.RaiseException) as caught:
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.delivery_projections SET "
                            "state = 'failed' WHERE notice_id = %s",
                            (notice,))
        self.assertIn("no such edge", str(caught.exception))
        with self.assertRaises(ValueError):
            record_dlr(self.conn, tenant_id=T1, provider_ref="SM-cd",
                       status="failed")
        self.assertEqual(self._state(notice, ref, "sms"),
                         "carrier_delivered")

    def test_an_EMAIL_MX_ACCEPT_does_NOT_cancel_a_queued_SMS_sibling(self):
        """**THE CANCEL IS KEYED ON THE RUNG REACHED, NOT THE WORD
        RECEIVED — and this is the measurement behind that choice.** The
        sibling law (`send.py`) fires on *"the primary is CONFIRMED
        delivered"*. An MX 250 is not that: canon calls it *"accepted by
        their mail server"* and gives email no rung above it precisely
        because the mailbox can still bounce afterwards — which is why
        `gateway_accepted → failed` exists at all. Cancelling a queued SMS
        on that evidence trades a DUPLICATE (canon: tolerated) for a
        possible DROP (canon: *"this machine does not take that trade for
        anyone"*), backwards. So the SMS still goes."""
        notice, ref, receipt = self._email_leg("sib", "dispatched",
                                               sms_state="queued")
        record_dlr(self.conn, tenant_id=T1, provider_ref=receipt,
                   status="delivered")
        self.assertEqual(self._state(notice, ref, "email"),
                         "gateway_accepted")
        self.assertEqual(
            self._state(notice, ref, "sms"), "queued",
            "an ESP's MX accept cancelled the person's SMS — the notice "
            "now rests on a mail server that may still bounce it")

    # ── THE ESP'S OWN DOOR: POST /webhooks/email/events ──

    def _hook(self, provider_ref, event, client=None):
        return (client or self.client).post(
            "/webhooks/email/events",
            json={"provider_ref": provider_ref, "event": event})

    def test_the_WEBHOOK_IS_NOT_AN_ENUMERATION_ORACLE(self):
        """An event about a ref this record has never seen answers BYTE
        FOR BYTE like one it knows. Anything reaching this port can claim
        any provider ref (unauthenticated in the sandbox, said plainly in
        the route's own docstring), so a differing answer would let a
        stranger walk the id space and learn which sends exist — the
        notice page's flat-404 rule, one door over."""
        notice, ref, receipt = self._email_leg("hookid", "dispatched")
        known = self._hook(receipt, "Delivery")
        self.assertEqual(known.status_code, 200,
                         "the KNOWN leg must be a real 200 — without this "
                         "pin, 'identical' can mean identically absent "
                         "(the email-ladder door ran this witness green "
                         "over a dead 503 endpoint)")
        self.assertEqual(self._state(notice, ref, "email"),
                         "gateway_accepted",
                         "the known leg must have MOVED the record — the "
                         "oracle comparison is only meaningful between a "
                         "door that worked and a ref that does not exist")
        unknown = self._hook("SES-nothing-here", "Delivery")
        self.assertEqual((unknown.status_code, unknown.json()),
                         (known.status_code, known.json()),
                         "the webhook answers differently for a ref it "
                         "knows — an enumeration oracle on an "
                         "unauthenticated port")

    def test_CONCURRENT_ESP_retries_all_get_200_and_ONE_seal(self):
        """THE EMAIL-LADDER DOOR'S F1, made a witness: two SIMULTANEOUS
        retries both read the row, one loses record_dlr's CAS and
        surfaces EpochStale — and before the cure that escaped the route
        as HTTP 500, reachable ONLY for a ref that exists (the door
        measured 7 of 8 racers at 500). A 500 is an enumeration oracle
        on an unauthenticated port AND an ESP-retry amplifier (a 500
        does not stop the retries; it breeds them). Now every racer
        gets the identical anti-oracle 200 and exactly ONE
        delivery.state_changed is sealed — the CAS refuses the losers,
        the route treats a lost race as the same fact as the sequential
        identity-return.

        **AND THIS WITNESS USED TO GO RED THE WRONG WAY, WHICH THE
        COMMIT THAT SHIPPED IT NARRATED WRONG (the re-door's P2).** It
        ran on the default `TestClient`, which RE-RAISES the route's
        exception in the racer's own thread rather than answering the
        500 a real socket would: the loser died silently, `results`
        came back SHORT, and the sabotage read `Lists differ` on
        LENGTH — never a status code. It never "read 500s". So the
        race clients are `raise_server_exceptions=False`, the count is
        pinned FIRST and separately, and the codes are compared after:
        a hollowing refactor cannot pass this on an empty list."""
        import threading
        notice, ref, receipt = self._email_leg("hookrace", "dispatched")
        n = 8
        barrier = threading.Barrier(n)
        results = []

        def racer():
            barrier.wait()
            results.append(
                self._hook(receipt, "Delivery", client=self.raw).status_code)

        threads = [threading.Thread(target=racer) for _ in range(n)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(len(results), n,
                         "a racer never answered at all — the witness may "
                         "only be red about STATUS CODES, never about a "
                         "thread that died before recording one")
        self.assertEqual(results, [200] * n,
                         "a concurrent retry answered something other "
                         "than the anti-oracle 200 — only a real ref can "
                         "lose a race, so any other answer walks the id "
                         "space")
        self.assertEqual(self._state(notice, ref, "email"),
                         "gateway_accepted", "the record did not land")
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE literal = 'delivery.state_changed' "
                "AND payload->>'delivery_id' = ("
                "  SELECT delivery_id::text FROM spine.delivery_projections"
                "  WHERE receipt_ref = %s) "
                "AND payload->>'to' = 'gateway_accepted'", (receipt,))
            n_seals = cur.fetchone()[0]
        self.assertEqual(n_seals, 1,
                         "the racers grew the chain — the CAS must admit "
                         "exactly one winner")

    def test_a_BOUNCE_LOSING_ITS_RACE_TO_A_DELIVERY_STILL_LANDS(self):
        """**THE LOST RACE IS THE SAME FACT ONLY WHEN BOTH RACERS CARRY
        THE SAME WORD, AND SES SENDS TWO WORDS.** A Delivery and a Bounce
        both read `dispatched`; the Delivery wins the CAS and the
        Bounce's move refuses. Answer that refusal like a duplicate and
        the harm is total, not cosmetic: the 200 STOPS SNS's retries, so
        the bounce is gone FOREVER, the row claims the recipient's own
        mail server accepted a message that bounced, no restore-reach
        opens for the person nothing reached, and a hard bounce never
        reaches the suppression it was supposed to feed.

        So `record_dlr` RE-DECIDES a lost race against what the winner
        wrote: the losing bounce reads `gateway_accepted` and lands the
        ratified demote edge `gateway_accepted → failed`. Two dozen
        rows, each racing ONE Delivery against ONE Bounce on its own
        barrier: whichever racer wins, EVERY row must end `failed`.
        Before the cure roughly half of them end `gateway_accepted` with
        the bounce eaten, and every racer still answers 200 — which is
        exactly why nothing downstream could ever notice.

        **THE ROWS RACE ONE AT A TIME, AND THAT IS WHAT MAKES THE
        WITNESS DISCRIMINATE.** Releasing all forty-eight threads at
        once spends the timing budget on GIL and connect jitter, and the
        pairs drift apart — the door's first pass at this collided on
        only half the rows. Two threads per round collide nearly every
        time, so a regression is caught by TWO DOZEN independent chances
        (one per row, `n` below), not by luck."""
        import threading
        notice, ref = self._active_notice("hookbnc")
        n = 24
        receipts = [f"SES-hookbnc-{i}" for i in range(n)]
        with self.conn.cursor() as cur:
            for i, receipt in enumerate(receipts):
                cur.execute(
                    "INSERT INTO spine.delivery_projections (tenant_id, "
                    "notice_id, recipient_ref, channel, endpoint, state, "
                    "receipt_ref) VALUES (%s,%s,%s,'email','m@example.edu',"
                    "'dispatched',%s)", (T1, notice, f"{ref}-{i}", receipt))
        answers = {}

        def racer(receipt, event, gate):
            gate.wait()
            answers[(receipt, event)] = self._hook(
                receipt, event, client=self.raw).status_code

        for receipt in receipts:
            gate = threading.Barrier(2)
            pair = [threading.Thread(target=racer,
                                     args=(receipt, event, gate))
                    for event in ("Delivery", "Bounce")]
            for t in pair:
                t.start()
            for t in pair:
                t.join()
        self.assertEqual(len(answers), 2 * n,
                         "a racer never answered — the witness may only be "
                         "red about the RECORD and the codes, never about "
                         "a thread that died before recording one")
        self.assertEqual(sorted(set(answers.values())), [200],
                         f"a racer answered outside the anti-oracle 200: "
                         f"{sorted(set(answers.values()))}")
        with self.conn.cursor() as cur:
            cur.execute("SELECT receipt_ref, state FROM "
                        "spine.delivery_projections WHERE notice_id = %s",
                        (notice,))
            landed = dict(cur.fetchall())
        eaten = sorted(r for r in receipts if landed[r] != "failed")
        self.assertEqual(
            eaten, [],
            f"{len(eaten)} of {n} bounces were EATEN by a lost CAS "
            f"({[landed[r] for r in eaten]}): the Bounce read the same "
            "`dispatched` as the Delivery, lost the race, and was answered "
            "200 — so SNS stops retrying and the record now says their "
            "mail server accepted a message that bounced")

    def test_the_WEBHOOK_is_IDEMPOTENT_on_the_ESPs_RETRY(self):
        notice, ref, receipt = self._email_leg("hookcmp", "dispatched",
                                               endpoint="hook@example.edu")
        # FOLDED HERE (the deletion batch after ruling 99's fan-out, G3b's
        # dispositions §5): this first Delivery is the MX's 250 on a
        # `dispatched` email row, through the ESP's own door, and it lands
        # ONE rung up. σ G3b-063 (`_DLR_MOVE` sends it to
        # `carrier_delivered`, an edge the schema refuses) breaks this very
        # call, as it broke the tests it replaces:
        #   test_cascade_cancel.CascadeCancel.test_an_MX_ACCEPT_moves_the_email_row_UP_ONE_RUNG_NEVER_TWO
        #   test_cascade_cancel.CascadeCancel.test_the_WEBHOOK_carries_an_MX_accept_to_the_record
        #   test_cascade_cancel.CascadeCancel.test_an_EMAIL_MX_ACCEPT_does_NOT_cancel_a_queued_SMS_sibling
        #   test_cascade_cancel.CascadeCancel.test_a_REPEATED_delivery_event_CHANGES_NOTHING_AT_ALL (σ 063)
        #   test_cascade_wire.CascadeWire.test_the_ACCEPT_MOMENT_is_stamped_ONCE_and_NEVER_RE_DATED (σ 063)
        # ponytail: the queued SMS sibling surviving an MX accept is carried
        # by the restored (door 4565's B1, σ D4565-C)
        #   test_cascade_cancel.CascadeCancel.test_an_EMAIL_MX_ACCEPT_does_NOT_cancel_a_queued_SMS_sibling
        # — it and, by B3,
        #   test_cascade_wire.CascadeWire.test_the_ACCEPT_MOMENT_is_stamped_ONCE_and_NEVER_RE_DATED
        # are listed above but restored, not replaced. RESTORED (door 4571
        # B1): the retried row's unchanged clock is carried by
        #   test_cascade_cancel.CascadeCancel.test_a_REPEATED_delivery_event_CHANGES_NOTHING_AT_ALL
        # — listed above, restored, not replaced: door 4571's σ O4 (the
        # identity return rewrites `updated_at`) reddened that test and
        # nothing in E*.
        self.assertEqual(self._hook(receipt, "Delivery").status_code, 200)
        self.assertEqual(self._state(notice, ref, "email"), "gateway_accepted",
                         "the MX's 250 was answered 200 and did not land "
                         "one rung up")
        seals = self._state_seals()
        for _ in range(3):
            self.assertEqual(self._hook(receipt, "Delivery").status_code,
                             200)
        # FOLDED HERE (the same batch): a same-state retry takes the
        # identity return and seals nothing. σ G3b-065 (the `to == state`
        # return removed) reddens the line below, as it reddened:
        #   test_cascade_cancel.CascadeCancel.test_a_REPEATED_delivery_event_CHANGES_NOTHING_AT_ALL (σ 065)
        #   test_cascade_cancel.CascadeCancel.test_a_DUPLICATE_BOUNCE_takes_the_SILENT_IDENTITY_RETURN
        # RESTORED (door 4571 B1): both tests above are restored beside
        # this line, not replaced by it. The duplicate bounce's log silence
        # is carried by the second (door 4571's σ O3: `_DLR_MOVE` loses the
        # ("email","failed","failed") key; it reddened that test and nothing
        # in E*); the retried row's clock by the first (σ O4, above).
        self.assertEqual(self._state_seals(), seals,
                         "the ESP's retries grew the chain")
        # ...and the complaint now RIDES THIS DOOR (founder ruling 7).
        # It answered 422 while it had no ratified home — visible in the
        # operator's ESP console, which was the right shape for an open
        # question. Now it is an ordinary accepted event: the row is
        # demoted along the ratified `gateway_accepted → failed` edge and
        # the endpoint is stopped.
        landed = self._hook(receipt, "Complaint")
        self.assertEqual(landed.status_code, 200, landed.text)
        self.assertEqual(self._state(notice, ref, "email"), "failed",
                         "the complaint reached the door and the record "
                         "still says the mail server has it")
        self.assertEqual(self._live_suppression("hook@example.edu"),
                         [(True, "complaint")],
                         "the webhook accepted the complaint and "
                         "suppressed nothing")
        # (this line used to assert the row was still `gateway_accepted`
        # — the refused complaint's proof that it moved nothing. Ruling 7
        # replaced the refusal with a landing, so the row's honest state
        # here is `failed`, asserted above.)
        # an event word no ESP of ours sends is refused the same way, and
        # BEFORE any lookup — so refusing it cannot leak a ref's existence.
        self.assertEqual(self._hook(receipt, "Rendering Failure").status_code,
                         422)
        self.assertEqual(
            self._hook("SES-nothing-here", "Rendering Failure").status_code,
            422, "an unknown event word answered differently for an "
                 "unknown ref — the refusal became an oracle")

    def test_an_SMS_row_is_REFUSED_at_the_ESPs_door_and_earns_its_rung_only_at_the_carriers(  # noqa: E501
            self):
        """**THE DOOR (the founder's ruling of 2026-09-30).** The failure
        mode: an SMS row earns `gateway_accepted` — the carrier's rung —
        through the ESP's unauthenticated webhook, or dies there. The route
        finds a row by its provider ref alone, so a `Delivery` posted with
        an SMS row's ref would claim the person's phone had it, and a
        `Bounce` would demote the row to `failed`, which opens a last-inch
        task and pages a high-need person on a word no carrier said.

        Two SMS rows rest at `dispatched` (the provider took them). Each
        ESP event is answered the anti-oracle 200 and moves nothing: no
        state, no seal, no task. The CARRIER's half — `record_dlr` through
        the SMS door, the library seam until a carrier-report route exists
        — then earns the row its rung, and the move is sealed with the wire
        that answered and its channel. The refusal's log line carries the
        row's channel and the door, and never the ref, the person or the
        number.

        The ESP legs are green at birth by construction (there is no SMS
        move from `dispatched` before the build); their proof is the
        sabotage of the door check, under which both rows move."""
        def seat(sfx):
            notice, ref = self._active_notice(sfx)
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.delivery_projections (tenant_id, "
                    "notice_id, recipient_ref, channel, endpoint, state, "
                    "receipt_ref, accepted_at) VALUES (%s,%s,%s,'sms',"
                    "'+15550153','dispatched',%s,now()) RETURNING endpoint",
                    (T1, notice, ref, f"SM-{sfx}"))
                endpoint = cur.fetchone()[0]
            return notice, ref, f"SM-{sfx}", endpoint, self.card

        said = []
        for sfx, event in (("door", "Delivery"), ("doorbnc", "Bounce")):
            notice, ref, receipt, endpoint, card = seat(sfx)
            seals = self._state_seals()
            with self.assertLogs("packages.spine.api.app",
                                 level="WARNING") as logs:
                self.assertEqual(self._hook(receipt, event).status_code, 200)
                self.assertEqual(
                    self._state(notice, ref, "sms"), "dispatched",
                    f"an SMS row answered a {event} through the ESP's door — "
                    "a word no carrier said is now on a person's record")
                self.assertEqual(self._state_seals(), seals,
                                 f"the ESP's {event} sealed a move on an SMS "
                                 "row")
                self.assertEqual(
                    open_restore_reach_tasks(self.conn, tenant_id=T1,
                                             notice_id=notice), [],
                    f"the ESP's {event} opened a last-inch task for a text "
                    "the provider took")
            said += [(line, (receipt, ref, endpoint)) for line in logs.output]
            if event == "Delivery":
                carried = notice, ref, receipt, card

        notice, ref, receipt, card = carried
        record_dlr(self.conn, tenant_id=T1, provider_ref=receipt,
                   status="delivered", door="sms", wire="fake")
        self.assertEqual(self._state(notice, ref, "sms"), "gateway_accepted",
                         "the carrier's delivery report did not earn the "
                         "row its rung")
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "card_id = %s AND literal = "
                        "'delivery.state_changed'", (card,))
            [payload] = [p for (p,) in cur.fetchall()]
        self.assertEqual(
            {k: payload.get(k)
             for k in ("from", "to", "detail", "wire", "channel")},
            {"from": "dispatched", "to": "gateway_accepted",
             "detail": "dlr:delivered", "wire": "fake", "channel": "sms"},
            "the carrier's report is not sealed as the fake's, on its "
            "channel — a reader of the export would take it for a real "
            "carrier's word")
        self.assertEqual(len(said), 2, said)
        for line, private in said:
            self.assertIn("'sms' delivery answered through the 'email' door",
                          line)
            for value in private:
                self.assertNotIn(value, line,
                                 "the refusal's log line carries a ref, a "
                                 "person or a number")

    # ── U2f: THE DOOR's VALIDATION REFUSALS (doors 4455 A5, 4449 A4) ──

    def _written(self):
        """Every row this door can move or write, fingerprinted for the
        tenant."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT (SELECT count(*) FROM spine.event_staging WHERE "
                "tenant_id = %s), (SELECT count(*) FROM "
                "spine.channel_suppressions WHERE tenant_id = %s), (SELECT "
                "string_agg(state, ',' ORDER BY delivery_id) FROM "
                "spine.delivery_projections WHERE tenant_id = %s)",
                (T1, T1, T1))
            return cur.fetchone()

    def test_a_BAD_BODY_is_refused_422_with_nothing_echoed_under_a_root_path_too(
            self):
        """Door 4455 A5: `{"d4455": "\\ud800"}` answered 500, because
        FastAPI's default refusal echoed the surrogate and could not encode
        it. On the base, a NUL in `provider_ref` also opened a connection,
        and one in `event` came back quoted in the unknown-word 422. Each
        text field's NUL and lone surrogate (raw and escaped), an extra
        field and malformed JSON now get the handler's 422 list. Every
        field in it is the server's own: no `input`, no `ctx`, no piece of
        the body, and every `msg` is one of the server's own sentences (a
        NUL's is our validator's). Nothing is logged, no connection is
        opened and no row moves, with or without a `root_path`."""
        from fastapi.testclient import TestClient
        import packages.spine.api.app as api
        nul = "Value error, Text contains an unsupported null character."
        # every sentence the handler may send here (a surrogate is refused
        # by pydantic's bound or by our check, whichever runs first)
        ours = {"Invalid input.", nul,
                "Value error, Text is not encodable as UTF-8."}
        probes = (
            (b'{"d4455":"\\ud800"}', "d4455", None),
            (b'{"provider_ref":"SES-u2f-nul\\u0000","event":"Delivery"}',
             "SES-u2f-nul", nul),
            (b'{"provider_ref":"SES-x","event":"Delivery\\u0000u2f-nulev"}',
             "u2f-nulev", nul),
            (b'{"provider_ref":"SES-u2f-raw\xed\xa0\x80","event":"Delivery"}',
             "SES-u2f-raw", None),
            (b'{"provider_ref":"SES-x","event":"Delivery\xed\xa0\x80u2f-rawev"}',
             "u2f-rawev", None),
            (b'{"provider_ref":"SES-u2f-esc\\ud800","event":"Delivery"}',
             "SES-u2f-esc", None),
            (b'{"provider_ref":"SES-x","event":"Delivery\\ud800u2f-escev"}',
             "u2f-escev", None),
            (b'{"provider_ref":"SES-x","event":"Delivery",'
             b'"u2f-extra":"\\ud800u2f-extraval"}', "u2f-extra", None),
            (b'{"provider_ref":"SES-u2f-json",', "SES-u2f-json", None),
        )
        for root_path in ("", "/spine"):
            client = TestClient(api.app, raise_server_exceptions=False,
                                root_path=root_path)
            for raw, mark, sentence in probes:
                with self.subTest(root_path=root_path, mark=mark):
                    before = self._written()
                    with mock.patch.object(api, "_conn",
                                           wraps=api._conn) as opened, \
                            self.assertLogs(level="DEBUG") as logs:
                        logging.getLogger(__name__).debug("probe")
                        r = client.post(
                            root_path + "/webhooks/email/events", content=raw,
                            headers={"content-type": "application/json"})
                    self.assertEqual(r.status_code, 422, r.text)
                    self.assertNotIn(mark, r.text,
                                     "the refusal echoed the input")
                    self.assertNotIn(mark, "\n".join(logs.output),
                                     "a log line echoed the input")
                    detail = r.json()["detail"]
                    self.assertTrue(detail, r.text)
                    for err in detail:
                        self.assertEqual(set(err), {"type", "loc", "msg"},
                                         f"not only the server's own: {err}")
                    msgs = {e["msg"] for e in detail}
                    self.assertLessEqual(msgs, ours, r.text)
                    if sentence:
                        self.assertIn(sentence, msgs, r.text)
                    self.assertFalse(opened.called, "a refused body opened "
                                     "a database connection")
                    self.assertEqual(self._written(), before,
                                     "a refused body moved or wrote a row")

    def test_an_UNKNOWN_event_word_is_refused_by_naming_the_KNOWN_ones(self):
        """Door 4466 A6: this refusal quoted the caller's word back
        (`{body.event!r}`), the last refusal on the app that still did. It
        now names the closed set of words the record knows instead."""
        from packages.spine.api.app import ESP_EVENTS
        r = self._hook("SES-nothing-here", "u2g-a6-Qz7word")
        self.assertEqual(r.status_code, 422, r.text)
        self.assertNotIn("u2g-a6-Qz7word", r.text,
                         "the refusal quoted the caller's word")
        for word in ESP_EVENTS:
            self.assertIn(word, r.json()["detail"])


class TheExhaustionBoundIsPinned(unittest.TestCase):
    """**LENS A's F4: THE 3-ATTEMPT BOUND IS DERIVED, SO PIN WHAT IT IS
    DERIVED FROM.** `record_dlr` re-decides a lost CAS against what the
    winner wrote, bounded by `_DLR_ATTEMPTS`. Exhausting that bound is
    NOT a harmless outcome: the route answers the anti-oracle 200, which
    stops the ESP's retries, so the answer that did not land is gone —
    exactly the destroyed-bounce failure the re-decide loop exists to
    close. Today exhaustion is unreachable, and the reason is structural
    rather than lucky: `_DLR_MOVE`'s non-identity moves form an ACYCLIC
    chain at most two edges long (`dispatched → gateway_accepted →
    failed`), so a caller can lose at most twice before the table has no
    key left to re-decide with.

    That is a property of the TABLE, and the table is edited whenever a
    channel learns a new provider word — this piece added three
    complaint keys to it. So the property is measured here, from the
    table itself, and a future retry edge that made a three-loss walk
    possible goes RED on the day it lands instead of on the day an
    operator loses a bounce. No DB: the law is in the data structure."""

    def _chain(self):
        edges = {}
        for (_channel, _status, frm), to in send_mod._DLR_MOVE.items():
            if to != frm:                       # identities are not walks
                edges.setdefault(frm, set()).add(to)

        def longest(state, seen):
            return max((1 + longest(nxt, seen | {nxt})
                        for nxt in edges.get(state, ())
                        if nxt not in seen), default=0)

        return max((longest(s, {s}) for s in edges), default=0)

    def test_the_LONGEST_walk_is_SHORTER_than_the_attempt_bound(self):
        walk = self._chain()
        self.assertGreater(walk, 0,
                           "no non-identity move was found — the pin is "
                           "measuring an empty table and would pass "
                           "against any bound at all")
        self.assertLess(
            walk, send_mod._DLR_ATTEMPTS,
            f"the longest non-identity walk through _DLR_MOVE is {walk} "
            f"moves and the retry bound is {send_mod._DLR_ATTEMPTS}: a "
            "caller can now lose every attempt and reach the exhaustion "
            "backstop, which answers 200 and destroys the provider's "
            "answer. Raise _DLR_ATTEMPTS in the same edit that lengthens "
            "the chain, or the bound is a guess again")


if __name__ == "__main__":
    unittest.main()
