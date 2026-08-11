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

**AN ESP COMPLAINT IS REFUSED BY NAME.** A complaint is a real event with
a real meaning and NO ratified home in this record: what it should do —
suppress the endpoint, and on what hard/soft policy — is the founder's
word to mint. Absorbing it as a bounce would invent that ruling; the
refusal names the gap instead.
"""
import json
import os
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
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
                        "cmp", "idem", "cd", "sib", "hook", "hookid",
                        "hookcmp", "hookrace"):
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
        """A notice with an SMS leg gateway_accepted (awaiting DLR) and an
        email sibling in `sib_state`."""
        notice, ref = self._active_notice(sfx)
        receipt = f"SM-{sfx}"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, "
                "receipt_ref) VALUES (%s,%s,%s,'sms','+15550153',"
                "'gateway_accepted',%s)", (T1, notice, ref, receipt))
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, "
                "deferred_until) VALUES (%s,%s,%s,'email',"
                "'m@example.edu',%s,now()+interval '10 minutes')",
                (T1, notice, ref, sib_state))
        return notice, ref, receipt

    def _email_leg(self, sfx, state, *, sms_state=None):
        """A notice whose EMAIL row sits in `state` carrying an ESP
        receipt — the shape a provider webhook answers about. `sms_state`
        adds a sibling SMS leg for the same person when the witness needs
        one. Rows are INSERTed at the state under test rather than driven
        there: creation-state freedom is `delivery_projections`' ratified
        grain (0070), and the WORKER's own landing has its own witness in
        `test_send_worker`."""
        notice, ref = self._active_notice(sfx)
        receipt = f"SES-{sfx}"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, "
                "receipt_ref) VALUES (%s,%s,%s,'email','m@example.edu',"
                "%s,%s)", (T1, notice, ref, state, receipt))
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

    def test_an_MX_ACCEPT_moves_the_email_row_UP_ONE_RUNG_NEVER_TWO(self):
        """§5.6a's email row: the recipient's MX answering SMTP 250 is
        `gateway_accepted` — *"the honest ceiling is 'accepted by their
        mail server'"* — and there is no higher rung email may ever
        reach. `record_dlr` had NO channel predicate, so this same event
        wrote `carrier_delivered`: a carrier hand-off fact on a channel
        with no carrier, one rung above the ceiling canon states in the
        table's own last column."""
        notice, ref, receipt = self._email_leg("mx", "dispatched")
        record_dlr(self.conn, tenant_id=T1, provider_ref=receipt,
                   status="delivered")
        self.assertEqual(
            self._state(notice, ref, "email"), "gateway_accepted",
            "an email row moved somewhere other than §5.6a's own rung for "
            "an MX accept")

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

    def test_an_ESP_COMPLAINT_HAS_NO_HOME_and_is_REFUSED_BY_NAME(self):
        """A complaint ("this is spam") is a real ESP event we UNDERSTAND
        and have nowhere lawful to put: what it should do — suppress the
        endpoint, under what hard/soft policy — is the founder's word to
        mint, not a mapping to guess. So it is refused by its OWN name,
        never absorbed as a bounce (which would silently rule the
        question) and never swallowed by the unknown-word refusal (which
        would say we could not read it, when we can)."""
        notice, ref, receipt = self._email_leg("cmp", "gateway_accepted")
        with self.assertRaises(send_mod.ComplaintUnratified) as caught:
            record_dlr(self.conn, tenant_id=T1, provider_ref=receipt,
                       status="complaint")
        self.assertIn("complaint", str(caught.exception).lower())
        self.assertEqual(
            self._state(notice, ref, "email"), "gateway_accepted",
            "the refused complaint moved the row anyway")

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

    def _hook(self, provider_ref, event):
        return self.client.post("/webhooks/email/events",
                                json={"provider_ref": provider_ref,
                                      "event": event})

    def test_the_WEBHOOK_carries_an_MX_accept_to_the_record(self):
        notice, ref, receipt = self._email_leg("hook", "dispatched")
        r = self._hook(receipt, "Delivery")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._state(notice, ref, "email"),
                         "gateway_accepted",
                         "the webhook accepted the event and recorded "
                         "nothing")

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
        identity-return."""
        import threading
        notice, ref, receipt = self._email_leg("hookrace", "dispatched")
        n = 8
        barrier = threading.Barrier(n)
        results = []

        def racer():
            barrier.wait()
            results.append(self._hook(receipt, "Delivery").status_code)

        threads = [threading.Thread(target=racer) for _ in range(n)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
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

    def test_the_WEBHOOK_is_IDEMPOTENT_on_the_ESPs_RETRY(self):
        notice, ref, receipt = self._email_leg("hookcmp", "dispatched")
        self.assertEqual(self._hook(receipt, "Delivery").status_code, 200)
        seals = self._state_seals()
        for _ in range(3):
            self.assertEqual(self._hook(receipt, "Delivery").status_code,
                             200)
        self.assertEqual(self._state_seals(), seals,
                         "the ESP's retries grew the chain")
        # ...and the complaint is refused AT THE DOOR, loudly, so the gap
        # is visible in the operator's own ESP console rather than
        # absorbed into a 200.
        refused = self._hook(receipt, "Complaint")
        self.assertEqual(refused.status_code, 422, refused.text)
        self.assertIn("complaint", refused.text.lower())
        self.assertEqual(self._state(notice, ref, "email"),
                         "gateway_accepted")
        # an event word no ESP of ours sends is refused the same way, and
        # BEFORE any lookup — so refusing it cannot leak a ref's existence.
        self.assertEqual(self._hook(receipt, "Rendering Failure").status_code,
                         422)
        self.assertEqual(
            self._hook("SES-nothing-here", "Rendering Failure").status_code,
            422, "an unknown event word answered differently for an "
                 "unknown ref — the refusal became an oracle")


if __name__ == "__main__":
    unittest.main()
