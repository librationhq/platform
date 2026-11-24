"""G-23 slice D1 — THE SEND WORKER + the SMS adapter seam.

The first machinery that would actually reach a person: the worker takes an
AUTHORIZED outbox item through the EXISTING §5.7 fence (claim →
`proceed_to_wire`, untouched), moves the notice `approved → dispatching`
under CAS + seals the ratified `notice.dispatched` IN ONE TRANSACTION
(§5.7's atomicity), resolves the SIGNED audience (the approval's sealed
snapshot — never the newest), and drives per-recipient `spine.delivery_projections`
rows (the RATIFIED incumbent, 0006 — §5.6a's ceiling holds by schema)
through HONEST per-channel states: `queued → sending → dispatched →
gateway_accepted / failed` (since #512: the carrier's report earns the
ceiling), with `outcome_ambiguous` for the §5.7
provider-boundary crash (a transport death after the bytes left cannot be
distinguished from never-arrived — ambiguity is the ONLY honest state)
and `endpoint_suppressed` (sealed) for a member with no consented
endpoint.
Every state move seals `delivery.state_changed` — the record IS the
projection.

**THE SEAM IS THE ADAPTER PROTOCOL, and that is the measured choice:** the
WORKER is this slice's subject, so the witness drives a fake ADAPTER
object (accepts / refuses / dies ambiguous); the real Twilio adapter —
and the local fake HTTP server that will witness IT the understand-client
way — land at the wire gate with the founder's credentials. NOTHING here
can reach a real phone: there is no provider, no credential, no network.

**THE WORDS ON THE WIRE ARE THE SIGNED ONES (D-086 clause (2), piece 2).**
`_drive_queued` sources subject+body from the approval's SIGNED artifact —
recomputing `artifact_hash` against `approvals.rendering_hash` first, so a
mismatch REFUSES at the wire — and appends each recipient's own capability
link OUTSIDE the signed bytes (F-A45-7 fork (a)). The old literal is GONE,
and the "the wire carries the SIGNED words" witnesses below hold all of
that (`test_the_WIRE_carries_the_SIGNED_body…` and its refusal legs).

NOT DONE (named): the fallback cascade (D3); consent/STOP webhook
machinery (D4 — `opted_out` is honored here, its webhook lands there);
resend-on-ambiguity (the ratified `delivery.resent_on_ambiguity` awaits
the reconcile worker). *(Corrected 2026-10-12, AC-10 round 2: the reconcile
exists — `send.reconcile_ambiguous` on the beat, the resend's seal staged
by 0130's trigger — and is witnessed in `test_ac10_crash_replay`.)*
"""
import json
import os
import pathlib
import threading
import uuid
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.compose import (  # noqa: E402
    artifact_hash, record_approval)
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify.send import (  # noqa: E402
    _drive_queued, mark_ambiguous, record_dlr, release_deferred,
    resume_send, run_send)
from packages.spine.notify.sms import SendAmbiguous, SendRefused  # noqa: E402
from packages.spine.notify.dispatch import EpochStale  # noqa: E402
from packages.spine.notify.lifecycle import expire_due_notices  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "send-worker-graph/v1"
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
APPROVER = "dean-rivera"


class FakeAdapter:
    """The seam's fake: per-endpoint scripted behavior, all in-process."""

    wire = "fake"

    def __init__(self, refuse=(), ambiguous=()):
        self.refuse = set(refuse)
        self.ambiguous = set(ambiguous)
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        if endpoint in self.refuse:
            raise SendRefused("the provider refused this endpoint")
        if endpoint in self.ambiguous:
            raise SendAmbiguous("transport died after the bytes left")
        self.sent.append((endpoint, body, client_ref))
        return f"SM-{client_ref[:8]}"


class FakeEmailAdapter:
    """The EMAIL seam's fake (`notify/email.py`'s shape — the subject is
    part of it). Its returned id means the ESP ACCEPTED the message and
    nothing more: SES bounces arrive minutes or hours later on a webhook,
    long after this call returned success."""

    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, subject, body, client_ref):
        self.sent.append((endpoint, subject, client_ref))
        return f"SES-{client_ref[:8]}"


class SendWorker(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            # 0083: the gravest switch refuses an ANONYMOUS flip, and
            # the freeze legs below are thrown by bare SQL — so the
            # fixture names itself, once, for the whole session.
            cur.execute("SELECT set_config('app.freeze_actor','test-"
                        "fixture',false), set_config('app.freeze_reason',"
                        "'fixture: the freeze legs under witness',false)")
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (G-23 D1)',"
                "'2026-08-06','the send-worker campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"d1"}'))
            for sfx in ("ok", "ref", "amb", "amb2", "gap", "frz", "dep",
                        "mfrz", "ceil", "rev", "tup", "byp", "mail",
                        "byt", "leg", "tmp", "bla", "blb", "wir",
                        "wrs", "blk", "fexaccept", "fexunknown"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, RELEASE, cls.ontology, f"space-d1-{sfx}",
                     f"Send Hall {sfx}"))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def setUp(self):
        # freezes OFF between tests — each leg carrying its own state
        # test, because 0083 REFUSES BY NAME a write that puts a switch
        # where it already is: seating a world is asking, not asserting.
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.send_policy SET value = "
                        "jsonb_set(value,'{frozen}','false') "
                        "WHERE policy_key = 'global_send_freeze' "
                        "AND (value->>'frozen')::boolean")
            cur.execute("UPDATE spine.tenant_send_freeze SET frozen = false "
                        "WHERE tenant_id = %s AND frozen", (T1,))

    def _authorized(self, sfx, people=3, contacts=True, instruction=None):
        """A real walk to an authorized outbox item: members (+ sms
        contacts), assess, (optionally) the operator's typed line, approve,
        outbox row. Returns ids. The line is typed BETWEEN draft and
        signature — the only lawful window (0106 seals content after
        approval) — by SQL, the way the piece-3 well will write it."""
        space = f"space-d1-{sfx}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            for i in range(people):
                ref = f"d1-{sfx}-{i:02d}"
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                    "'sis.housing',%s,%s)",
                    (T1, ref, space, NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
                if contacts:
                    cur.execute(
                        "INSERT INTO spine.member_contacts (tenant_id, "
                        "member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at) VALUES (%s,%s,'sms',%s,'sis.contacts',"
                        "%s,%s)",
                        (T1, ref, "+1201" + f"55501{i:02d}",
                         NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(
            self.conn, tenant_id=T1, card_id=card, entities=[space],
            owner_ref="ops-lead", now=NOW)
        if instruction is not None:
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.notices SET instruction = %s "
                            "WHERE notice_id = %s",
                            (instruction, drafted["notice_id"]))
        record_approval(self.conn, tenant_id=T1,
                        notice_id=drafted["notice_id"], approver_ref=APPROVER,
                        reason="the outage affects Send Hall")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id",
                (T1, json.dumps({"notice_id": drafted["notice_id"]})))
            outbox = str(cur.fetchone()[0])
        return card, drafted["notice_id"], outbox

    def _tenant_freeze(self, frozen):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenant_send_freeze (tenant_id, frozen, "
                "reason) VALUES (%s,%s,'d1 witness') "
                "ON CONFLICT (tenant_id) DO UPDATE SET frozen = %s",
                (T1, frozen, frozen))

    def _deliveries(self, notice_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_ref, state, receipt_ref FROM "
                        "spine.delivery_projections WHERE notice_id = %s "
                        "ORDER BY recipient_ref", (notice_id,))
            return cur.fetchall()

    def test_the_HAPPY_path_dispatches_and_DLRs_confirm(self):
        card, notice, outbox = self._authorized("ok")
        adapter = FakeAdapter()
        out = run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="w-d1", adapter=adapter)
        self.assertEqual(out["accepted"], 3, out)
        rows = self._deliveries(notice)
        self.assertEqual([s for _, s, _ in rows], ["dispatched"] * 3)
        self.assertTrue(all(pr for _, _, pr in rows),
                        "an accepted send carries no provider_ref")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE notice_id=%s",
                        (notice,))
            self.assertEqual(cur.fetchone()[0], "notice_active",
                             "the dispatch act did not advance the notice")
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "card_id=%s AND literal='notice.dispatched'", (card,))
            self.assertEqual(cur.fetchone()[0], 1,
                             "notice.dispatched must seal exactly once")
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "card_id=%s AND literal='delivery.state_changed'",
                        (card,))
            self.assertGreaterEqual(cur.fetchone()[0], 6,
                                    "the per-recipient moves are not sealed")
        # the carrier confirms two, denies one — honest, per recipient.
        for _, _, pr in rows[:2]:
            record_dlr(self.conn, tenant_id=T1, provider_ref=pr,
                       status="delivered", channel="sms")
        record_dlr(self.conn, tenant_id=T1, provider_ref=rows[2][2],
                   status="failed", channel="sms")
        self.assertEqual([s for _, s, _ in self._deliveries(notice)],
                         ["gateway_accepted", "gateway_accepted", "failed"])

    def test_an_EMAIL_ACCEPT_lands_at_DISPATCHED_and_SMS_IS_UNMOVED(self):
        """**§5.6a's EMAIL ROW, FINALLY WALKED (ARCHITECTURE.md:799).**
        The canon table grounds each honest state in the evidence its
        channel can actually give, and it separates two facts email
        people conflate: `dispatched` = **ESP accept** ("our provider
        took it"), `gateway_accepted` = **recipient MX SMTP 250** ("their
        own mail server answered"). An adapter call that returns a
        message id can only prove the first — SES bounces arrive minutes
        or hours later, on a webhook — so recording it at
        `gateway_accepted` claimed the recipient's mail server had spoken
        when only the ESP had. One rung, and it is the rung the whole
        unreached-SLA clock is measured against.

        **SMS IS THE CONTROL, IN THE SAME SEND.** ~~A Twilio accept IS that
        channel's gateway rung per the same table~~ Since #512 (founder
        ruling 161) a Twilio accept is `dispatched` too, by the same table
        (canon's SMS row: "provider API accept"); each leg lands on its own
        channel's cell, and neither claims the far side's answer.

        Urgent, so the cascade fires both legs in parallel: the two rungs
        are then read off ONE send, side by side."""
        card, notice, outbox = self._authorized("mail", people=1)
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) VALUES "
                "(%s,'d1-mail-00','email','d1-mail-00@example.edu',"
                "'sis.contacts',%s,%s)",
                (T1, NOW - timedelta(hours=1), NOW))
            cur.execute("UPDATE spine.notices SET urgency = 'urgent' "
                        "WHERE notice_id = %s", (notice,))
        sms, email = FakeAdapter(), FakeEmailAdapter()
        out = run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="w-mail", adapter=sms, email_adapter=email)
        self.assertEqual(out["accepted"], 2, out)
        self.assertEqual(len(email.sent), 1, "the email leg never went")
        with self.conn.cursor() as cur:
            cur.execute("SELECT channel, state, receipt_ref FROM "
                        "spine.delivery_projections WHERE notice_id = %s "
                        "ORDER BY channel", (notice,))
            rows = cur.fetchall()
        self.assertEqual(
            [(c, s) for c, s, _ in rows],
            [("email", "dispatched"), ("sms", "dispatched")],
            "an ESP accept was recorded at the recipient-MX rung (or the "
            "sms leg was demoted with it) — §5.6a gives each channel its "
            "own evidence, and neither may borrow the other's")
        self.assertTrue(all(r for _, _, r in rows),
                        "an accepted send carries no provider ref, so no "
                        "webhook could ever be matched back to it")

    def test_a_REFUSAL_is_failed_never_dressed_as_delivered(self):
        card, notice, outbox = self._authorized("ref")
        adapter = FakeAdapter(refuse={"+12015550101"})
        out = run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="w-ref", adapter=adapter)
        self.assertEqual((out["accepted"], out["failed"]), (2, 1), out)
        states = {m: s for m, s, _ in self._deliveries(notice)}
        self.assertEqual(states["d1-ref-01"], "failed",
                         "a provider refusal must land as failed")

    def test_a_TRANSPORT_DEATH_is_outcome_ambiguous(self):
        card, notice, outbox = self._authorized("amb")
        adapter = FakeAdapter(ambiguous={"+12015550100"})
        out = run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="w-amb", adapter=adapter)
        self.assertEqual(out["ambiguous"], 1, out)
        states = {m: s for m, s, _ in self._deliveries(notice)}
        self.assertEqual(states["d1-amb-00"], "outcome_ambiguous",
                         "accept-vs-never-arrived cannot be known — "
                         "ambiguity is the only honest state")
        # ...and crash schedule (iii) — the worker DIES between the wire
        # and the record (an adapter error that is neither Refused nor
        # Ambiguous propagates; the row is left 'sending', honestly) —
        # is swept by the reconciler, never left to lie.
        card2, notice2, outbox2 = self._authorized("amb2", people=1)

        class Dies:
            wire = "fake"

            def send(self, *, endpoint, body, client_ref):
                raise RuntimeError("worker death mid-call")

        with self.assertRaises(RuntimeError):
            run_send(self.conn, tenant_id=T1, outbox_id=outbox2,
                     claimant="w-amb2", adapter=Dies())
        with self.conn.cursor() as cur:   # age it past the floor
            cur.execute("UPDATE spine.delivery_projections SET "
                        "updated_at = now() - interval '10 minutes' "
                        "WHERE notice_id=%s AND state='sending'", (notice2,))
        swept = mark_ambiguous(self.conn, tenant_id=T1, older_than_seconds=300)
        self.assertEqual(swept, 1, "the stale sending row was not swept")
        # N2c (door 4457 A1): the stranded row said which wire it was
        # handed to ON ITS MOVE IN, and the sweep's move out — which holds
        # no seam — adds nothing.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT payload->>'from', payload->>'to', payload->>'wire', "
                "payload->>'channel' FROM spine.event_staging WHERE "
                "tenant_id = %s AND card_id = %s AND literal = "
                "'delivery.state_changed'", (T1, card2))
            self.assertEqual(
                set(cur.fetchall()),
                {("queued", "sending", "fake", "sms"),
                 ("sending", "outcome_ambiguous", None, None)},
                "a row stranded in `sending` and swept discloses no wire "
                "in its sealed record")

    def test_NO_ENDPOINT_or_opt_out_is_SUPPRESSED_and_sealed(self):
        card, notice, outbox = self._authorized("gap", people=3,
                                                contacts=False)
        with self.conn.cursor() as cur:   # one contact, one opted out
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) VALUES "
                "(%s,'d1-gap-00','sms','+12015550110','sis.contacts',%s,%s)",
                (T1, NOW - timedelta(hours=1), NOW))
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s,'d1-gap-01','sms','+12015550111','sis.contacts',"
                "%s,%s,true)",
                (T1, NOW - timedelta(hours=1), NOW))
        out = run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="w-gap", adapter=FakeAdapter())
        self.assertEqual((out["accepted"], out["suppressed"]), (1, 2), out)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "card_id=%s AND "
                        "literal='delivery.endpoint_suppressed'", (card,))
            self.assertEqual(cur.fetchone()[0], 2,
                             "a person the machine could not reach is a "
                             "RECORDED fact, never a silent skip")

    def test_the_FENCE_still_governs_frozen_means_NOTHING_sends(self):
        card, notice, outbox = self._authorized("frz")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenant_send_freeze (tenant_id, frozen, "
                "reason) VALUES (%s,true,'d1 witness') "
                "ON CONFLICT (tenant_id) DO UPDATE SET frozen = true",
                (T1,))
        adapter = FakeAdapter()
        with self.assertRaises(EpochStale):
            run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                     claimant="w-frz", adapter=adapter)
        self.assertEqual(adapter.sent, [], "bytes moved under a freeze")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.delivery_projections WHERE "
                        "notice_id=%s", (notice,))
            self.assertEqual(cur.fetchone()[0], 0,
                             "delivery rows exist for a frozen tenant")
            cur.execute("SELECT state FROM spine.notices WHERE notice_id=%s",
                        (notice,))
            self.assertEqual(cur.fetchone()[0], "approved",
                             "the notice moved despite the freeze")

    # ── the D1 door-cure witnesses (F1 / F2 / F3 / F5-ceiling) ──

    def test_a_DECLARED_ONLY_person_is_ROWED_the_whole_shield(self):
        """F1: a declaration-only person (step-4 high_need — §5.5's
        most-at-risk) has reason_refs in declared_dependencies, not
        memberships. The first cut dropped them SILENTLY; the whole
        shield now resolves both halves, and the COUNT BELT refuses any
        resolution smaller than what the human signed."""
        space = "space-d1-dep"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            for i in range(2):
                ref = f"d1-dep-{i:02d}"
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                    "'sis.housing',%s,%s)",
                    (T1, ref, space, NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
            # the declaration-only person: NO membership, a standing
            # declared dependency on the space.
            cur.execute(
                "INSERT INTO spine.declared_dependencies (tenant_id, "
                "member_ref, target_ref, target_kind, relation, placed_at) "
                "VALUES (%s,'d1-dep-solo',%s,'space','depends on it',%s)",
                (T1, space, NOW - timedelta(days=5)))
            for ref, num in (("d1-dep-00", "+12015550120"),
                             ("d1-dep-01", "+12015550121"),
                             ("d1-dep-solo", "+12015550122")):
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'sms',%s,'sis.contacts',"
                    "%s,%s)", (T1, ref, num, NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(
            self.conn, tenant_id=T1, card_id=card, entities=[space],
            owner_ref="ops-lead", now=NOW)
        self.assertEqual(drafted["recipient_count"], 3,
                         "the fixture did not reach the declared person")
        record_approval(self.conn, tenant_id=T1,
                        notice_id=drafted["notice_id"],
                        approver_ref=APPROVER, reason="dep coverage")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id",
                (T1, json.dumps({"notice_id": drafted["notice_id"]})))
            outbox = str(cur.fetchone()[0])
        out = run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="w-dep", adapter=FakeAdapter())
        self.assertEqual(out["accepted"], 3, out)
        states = {m: s for m, s, _ in self._deliveries(drafted["notice_id"])}
        self.assertIn("d1-dep-solo", states,
                      "the declared-only person was dropped again")
        self.assertEqual(states["d1-dep-solo"], "dispatched")

    def test_a_MID_LOOP_freeze_STOPS_the_next_send_typed(self):
        """F2: the kill switch bites between two wire calls — the
        `queued→sending` move carries the freeze legs, the loop stops
        TYPED, the remainder stays honestly queued, and NOTHING more
        reaches the adapter. Then F3: after the thaw, `resume_send`
        finishes the stranded notice."""
        card, notice, outbox = self._authorized("mfrz")
        tenant_freezer = self._tenant_freeze

        class FreezesAfterFirst:
            wire = "fake"

            def __init__(self):
                self.sent = []

            def send(self, *, endpoint, body, client_ref):
                if len(self.sent) == 1:
                    tenant_freezer(True)   # the emergency stop, mid-loop
                self.sent.append(endpoint)
                return f"SM-{client_ref[:8]}"

        adapter = FreezesAfterFirst()
        with self.assertRaises(EpochStale):
            run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                     claimant="w-mfrz", adapter=adapter)
        self.assertEqual(len(adapter.sent), 2,
                         "the freeze did not stop the loop at the next "
                         "move (sends 1 and 2 flew; 3 must not)")
        states = [s for _, s, _ in self._deliveries(notice)]
        self.assertEqual(states.count("queued"), 1,
                         "the remainder is not honestly queued")
        self._tenant_freeze(False)
        out = resume_send(self.conn, tenant_id=T1, notice_id=notice,
                          adapter=FakeAdapter())
        self.assertEqual(out["accepted"], 1, out)
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE notice_id=%s",
                        (notice,))
            self.assertEqual(cur.fetchone()[0], "notice_active",
                             "resume did not finish activation")

    def test_the_CEILING_holds_an_sms_row_can_never_claim_read(self):
        """F5: §5.6a's ratified honesty ceiling, now schema-held over the
        worker's rows — a carrier hand-off is not eyes, and an SMS row
        that claims confirmed_read is refused by the DATABASE."""
        card, notice, outbox = self._authorized("ceil", people=1)
        run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                 claimant="w-ceil", adapter=FakeAdapter())
        with self.assertRaises(psycopg.errors.CheckViolation):
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.delivery_projections SET "
                    "state='confirmed_read' WHERE notice_id=%s", (notice,))

    def test_a_REVOKED_declaration_is_WITHHELD_and_recorded(self):
        """F7 (the re-door's new P1): a member who REVOKED their own
        declaration (E10.6 — their act, which `0054` makes un-undoable)
        must NOT be messaged, even though the approver signed a snapshot
        that included them. `criteria/people.py` states the law in bold —
        *a revoked declaration does not notify* — and a revocation that
        bound only future assessments would be a lie to the person who
        performed it. The withdrawal is HONORED and RECORDED per person
        (never a silent drop), while a person's OTHER live reason still
        reaches them."""
        space = "space-d1-rev"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,'d1-rev-stay',%s,'residence',%s,"
                "'sis.housing',%s,%s)",
                (T1, space, NOW - timedelta(days=30),
                 NOW - timedelta(hours=1), NOW))
            cur.execute(
                "INSERT INTO spine.declared_dependencies (tenant_id, "
                "member_ref, target_ref, target_kind, relation, placed_at) "
                "VALUES (%s,'d1-rev-solo',%s,'space','depends on it',%s) "
                "RETURNING dep_id",
                (T1, space, NOW - timedelta(days=5)))
            solo_dep = cur.fetchone()[0]
            for ref, num in (("d1-rev-stay", "+12015550130"),
                             ("d1-rev-solo", "+12015550131")):
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'sms',%s,'sis.contacts',"
                    "%s,%s)", (T1, ref, num, NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(
            self.conn, tenant_id=T1, card_id=card, entities=[space],
            owner_ref="ops-lead", now=NOW)
        self.assertEqual(drafted["recipient_count"], 2)
        record_approval(self.conn, tenant_id=T1,
                        notice_id=drafted["notice_id"],
                        approver_ref=APPROVER, reason="rev coverage")
        # …and THEN the member withdraws (after the human signed).
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.declared_dependencies SET "
                        "revoked_at = now() WHERE dep_id = %s", (solo_dep,))
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id",
                (T1, json.dumps({"notice_id": drafted["notice_id"]})))
            outbox = str(cur.fetchone()[0])
        adapter = FakeAdapter()
        out = run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="w-rev", adapter=adapter)
        self.assertEqual((out["accepted"], out["withdrawn"]), (1, 1), out)
        self.assertEqual([e for e, _, _ in adapter.sent], ["+12015550130"],
                         "the withdrawn member's number was handed to the "
                         "provider — their own revocation was ignored")
        states = {m: s for m, s, _ in self._deliveries(drafted["notice_id"])}
        self.assertEqual(states["d1-rev-solo"], "endpoint_suppressed",
                         "the withdrawal is not RECORDED per person")
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT detail FROM spine.delivery_projections WHERE "
                "notice_id=%s AND recipient_ref='d1-rev-solo'",
                (drafted["notice_id"],))
            self.assertEqual(cur.fetchone()[0], "declaration_revoked",
                             "the record does not say WHY they were not "
                             "messaged")

    def test_the_CEILING_survives_the_TWO_STEP_bypass(self):
        """F8 (the door's probe, now the law's witness): the ceiling is
        channel-dependent, so a guard that did not freeze `channel` let
        an SMS row become an in_app row and THEN claim `confirmed_read`
        — a human confirmed-read on a message we only know a carrier
        accepted, with the phone number still in `endpoint`. 0072
        freezes every column that is history; the bypass dies at step
        one, and `recipient_ref` (WHO we messaged) is frozen with it."""
        card, notice, outbox = self._authorized("byp", people=1)
        run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                 claimant="w-byp", adapter=FakeAdapter())
        for column, value in (("channel", "in_app"),
                              ("recipient_ref", "d1-someone-else"),
                              ("notice_id", str(notice))):
            with self.assertRaises(psycopg.errors.RaiseException,
                                   msg=f"{column} was rewritable"):
                with self.conn.cursor() as cur:
                    cur.execute(
                        f"UPDATE spine.delivery_projections SET {column} = "
                        "%s WHERE notice_id = %s AND recipient_ref = "
                        "'d1-byp-00'", (value if column != "notice_id"
                                        else str(uuid.uuid4()), notice))
        with self.conn.cursor() as cur:   # the two-step, end to end
            cur.execute("SELECT state, channel FROM "
                        "spine.delivery_projections WHERE notice_id = %s",
                        (notice,))
            self.assertEqual(cur.fetchone(), ("dispatched", "sms"),
                             "the row moved despite the guard")

    def test_the_ENDPOINT_and_the_RECEIPT_are_history_not_fields(self):
        """0071 (the re-door's P2): the transition guard compared ONE
        column, so the address we actually messaged and the receipt a
        carrier answer matches on were both rewritable in place."""
        card, notice, outbox = self._authorized("tup", people=1)
        run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                 claimant="w-tuple", adapter=FakeAdapter())
        with self.assertRaises(psycopg.errors.RaiseException):
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.delivery_projections SET "
                            "endpoint='+12015550140' WHERE notice_id=%s",
                            (notice,))
        with self.assertRaises(psycopg.errors.RaiseException):
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.delivery_projections SET "
                            "receipt_ref='SM-forged' WHERE notice_id=%s",
                            (notice,))

    # ── D-086 clause (2): the wire carries the SIGNED words ──────────
    #
    # His ruling, verbatim: "run_send sources the wire text FROM THAT SAME
    # SIGNED ARTIFACT — so what the operator read and what the phone
    # carries cannot differ." The refusal legs below drive `_drive_queued`
    # DIRECTLY — it is the one chokepoint BOTH production doors
    # (`run_send` ④b and `resume_send`) route through, and the legacy
    # shapes they refuse cannot be minted through the production
    # constructors precisely because piece 2 closed them.

    def test_the_WIRE_carries_the_SIGNED_body_plus_each_PERSONAL_link(self):
        """The happy path, byte-exact: every SMS body is the artifact's
        `rendered_body` (the typed line inside it, because the operator
        signed it) + THAT recipient's own capability link appended outside
        the signed bytes; the email subject is the signed bytes; and no
        person's token appears in the artifact (F-A45-7 fork (a))."""
        line = "Use the north stair."
        card, notice, outbox = self._authorized("byt", people=2,
                                                instruction=line)
        with self.conn.cursor() as cur:
            # one member also carries an email endpoint, so the email
            # leg's SUBJECT is witnessed on the same send; urgent, so the
            # cascade fires both legs in parallel (the email-accept
            # witness's own pattern) — urgency is DELIVERY class, not a
            # content column, so the post-approval flip is lawful and the
            # SIGNED bytes stay the unclassified sentence they were
            # signed as.
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) VALUES "
                "(%s,'d1-byt-00','email','byt-00@example.edu',"
                "'sis.contacts',%s,%s)",
                (T1, NOW - timedelta(hours=1), NOW))
            cur.execute("UPDATE spine.notices SET urgency = 'urgent' "
                        "WHERE notice_id = %s", (notice,))
        adapter, email = FakeAdapter(), FakeEmailAdapter()
        run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                 claimant="w-signed", adapter=adapter, email_adapter=email)
        with self.conn.cursor() as cur:
            cur.execute("SELECT a.artifact FROM spine.notices n "
                        "JOIN spine.approvals a "
                        "  ON a.approval_id = n.approval_id "
                        "WHERE n.notice_id = %s", (notice,))
            artifact = cur.fetchone()[0]
        rendered = artifact["rendered_body"]
        # `_authorized` drafts unclassified, so the ruled placement is
        # after the band clause, before the link line (council 5 ruling
        # 4); the LEADING placement is `test_notice_templates`' witness.
        self.assertIn(f"waiting. {line} Open the link", rendered,
                      "the operator's typed line is not in the signed "
                      "bytes the wire sources, at the ruled position")
        base = os.environ.get("SPINE_PAGE_BASE_URL",
                              "https://notice.example.edu")
        with self.conn.cursor() as cur:
            cur.execute("SELECT endpoint, page_token FROM "
                        "spine.delivery_projections WHERE notice_id = %s "
                        "AND channel = 'sms'", (notice,))
            token_of = {e: str(t) for e, t in cur.fetchall()}
        self.assertEqual(len(adapter.sent), 2, "both phones must ring")
        links = set()
        for endpoint, body, _ref in adapter.sent:
            self.assertEqual(
                body, f"{rendered}\n{base}/n/{token_of[endpoint]}",
                "an SMS body is not the SIGNED bytes plus this "
                "recipient's own link — what the operator read and what "
                "the phone carries differ (D-086 (2))")
            links.add(body.rsplit("\n", 1)[1])
        self.assertEqual(len(links), 2,
                         "two people got the same capability link")
        self.assertEqual([s for _, s, _ in email.sent], [rendered],
                         "the email subject is not the signed bytes — a "
                         "literal survived on the fallback channel")
        blob = json.dumps(artifact)
        for token in token_of.values():
            self.assertNotIn(token, blob,
                             "a person's capability token is inside the "
                             "SIGNED artifact — fork (a) records the rule, "
                             "never a person's token")
        self.assertIn("{base}/n/{page_token}", artifact["link_rule"],
                      "the artifact does not record the link rule")

    def test_the_LITERAL_is_GONE_from_the_send_module(self):
        """The grep-witness the spec names: the literal string exists
        nowhere in `send.py`. A surviving copy is a back door for F-D's
        byte-identity — one code path away from a critical evacuation
        reading like nothing at all."""
        src = pathlib.Path(send_mod.__file__).read_text()
        self.assertNotIn(
            "Campus notice from your institution", src,
            "the literal is still in the send module — the wire can "
            "still say machine words nobody signed")

    def _dispatching_with_hand_minted_approval(self, sfx, artifact,
                                               rendering_hash):
        """A `dispatching` notice whose approval was HAND-MINTED (the
        approvals store is INSERT-only, so a tampered or legacy seal can
        only exist as an inserted row — which RLS and the trigger allow;
        `record_approval` can no longer produce these shapes, which is the
        point of piece 2). Returns (card, notice). Each caller's OWN space,
        because a membership seeded on a shared space would widen every
        sibling assessment of it."""
        space = f"space-d1-{sfx}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                "'sis.housing',%s,%s)",
                (T1, f"d1-{sfx}-00", space, NOW - timedelta(days=30),
                 NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(
            self.conn, tenant_id=T1, card_id=card, entities=[space],
            owner_ref="ops-lead", now=NOW)
        notice = drafted["notice_id"]
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, "
                "approver_ref, reason, rendering_hash, artifact) "
                "VALUES (%s,%s,%s,'hand-minted seal (witness)',%s,%s) "
                "RETURNING approval_id",
                (T1, card, APPROVER, rendering_hash,
                 json.dumps(artifact)))
            approval = str(cur.fetchone()[0])
            cur.execute("UPDATE spine.notices SET state='approved', "
                        "approval_id=%s WHERE notice_id=%s",
                        (approval, notice))
            cur.execute("UPDATE spine.notices SET state='dispatching' "
                        "WHERE notice_id=%s", (notice,))
        return card, notice

    def test_a_notice_with_NO_signed_words_REFUSES_never_a_generic_line(
            self):
        """A LEGACY seal — sealed before piece 2, artifact without the
        content keys — REFUSES to send, by name. Falling back to any
        generic line would be F-D's byte-identity returning through the
        back door, so there is nothing to fall back TO."""
        legacy = {"snapshot_id": str(uuid.uuid4()), "recipient_count": 1,
                  "criteria_version": "criteria/v1", "criteria_trace": [],
                  "sample": [], "sample_suppressed": "below_k",
                  "k_threshold": 5}
        card, notice = self._dispatching_with_hand_minted_approval(
            "leg", legacy, b"\x00" * 32)
        adapter = FakeAdapter()
        with self.assertRaises(ValueError) as caught:
            _drive_queued(self.conn, tenant_id=T1, card_id=card,
                          notice_id=notice, adapters={"sms": adapter})
        self.assertIn("no signed rendered body", str(caught.exception))
        self.assertEqual(adapter.sent, [],
                         "bytes moved for a notice with no signed words")

    def test_a_TAMPERED_artifact_fails_the_hash_AT_THE_WIRE(self):
        """What makes the seal a SEAL at the wire: `_drive_queued`
        recomputes `artifact_hash(artifact)` against the sealed
        `rendering_hash` and refuses a mismatch. The mismatch is minted at
        INSERT (a compromised writer's shape — the store being INSERT-only
        means a tamper can only ever exist as a row whose seal does not
        match its bytes)."""
        smooth = {"snapshot_id": str(uuid.uuid4()), "recipient_count": 1,
                  "criteria_version": "criteria/v1", "criteria_trace": [],
                  "sample": [], "sample_suppressed": "below_k",
                  "k_threshold": 5,
                  "template_release": "notice-templates/v2",
                  "template_id": "ordinary.unclassified",
                  "template_slots": {"campus": "Meridian Ridge University "
                                               "(synthetic)",
                                     "place": "Send Hall ok"},
                  "instruction": None,
                  "rendered_body": "Campus notice about Send Hall ok. "
                                   "Not the words anyone signed.",
                  "link_rule": "{base}/n/{page_token}"}
        sealed_over_other_bytes = artifact_hash(
            {**smooth, "rendered_body": "the words that WERE signed"})
        card, notice = self._dispatching_with_hand_minted_approval(
            "tmp", smooth, sealed_over_other_bytes)
        adapter = FakeAdapter()
        with self.assertRaises(ValueError) as caught:
            _drive_queued(self.conn, tenant_id=T1, card_id=card,
                          notice_id=notice, adapters={"sms": adapter})
        self.assertIn("does not match", str(caught.exception))
        self.assertEqual(adapter.sent, [],
                         "bytes moved under a broken seal")

    def test_a_RE_POINTED_approval_is_refused_by_the_WIRE_BELT(self):
        """**THE DOOR'S BLOCKING FINDING, THE WIRE'S OWN LAYER.** A
        re-pointed `approval_id` defeats the hash check by construction —
        the other approval's artifact matches its OWN rendering_hash — so
        the wire ALSO holds the artifact's four content fields to the
        notice's frozen columns (the belt). Driven with the trigger
        DISABLED inside one ABANDONED transaction (`test_model_routing`'s
        schema-sabotage pattern: a rollback is the only undo that cannot
        be forgotten): the tamper is real when the drive runs, the refusal
        rolls everything back, and the end-state controls re-prove the
        world — then the SAME notice, un-tampered, flies."""
        line = "Use the west door."
        card_a, notice_a, outbox_a = self._authorized(
            "bla", people=1, instruction=line)
        _, notice_b, _ = self._authorized("blb", people=1)
        with self.conn.cursor() as cur:
            cur.execute("SELECT approval_id FROM spine.notices "
                        "WHERE notice_id = %s", (notice_a,))
            a_approval = cur.fetchone()[0]
            cur.execute("SELECT approval_id FROM spine.notices "
                        "WHERE notice_id = %s", (notice_b,))
            b_approval = cur.fetchone()[0]
        adapter = FakeAdapter()
        with self.assertRaises(ValueError) as caught:
            with self.conn.transaction():
                with self.conn.cursor() as cur:
                    cur.execute(
                        "ALTER TABLE spine.notices DISABLE TRIGGER "
                        "notices_content_sealed_after_approval")
                    cur.execute("UPDATE spine.notices SET approval_id = %s "
                                "WHERE notice_id = %s",
                                (b_approval, notice_a))
                    # the positive control: the forgery really stands when
                    # the drive runs
                    cur.execute("SELECT approval_id FROM spine.notices "
                                "WHERE notice_id = %s", (notice_a,))
                    self.assertEqual(cur.fetchone()[0], b_approval)
                _drive_queued(self.conn, tenant_id=T1, card_id=card_a,
                              notice_id=notice_a, adapters={"sms": adapter})
        self.assertIn("another notice's signed content",
                      str(caught.exception),
                      "the refusal is not the belt's — a re-pointed "
                      "approval reached the wire on its own valid hash")
        self.assertEqual(adapter.sent, [],
                         "bytes moved under a forged pointer")
        # end-state controls: the rollback restored the pointer AND the
        # trigger (ENABLE ALWAYS), byte-for-byte world
        with self.conn.cursor() as cur:
            cur.execute("SELECT approval_id FROM spine.notices "
                        "WHERE notice_id = %s", (notice_a,))
            self.assertEqual(cur.fetchone()[0], a_approval)
            cur.execute("SELECT tgenabled FROM pg_trigger WHERE tgname = "
                        "'notices_content_sealed_after_approval'")
            self.assertEqual(cur.fetchone()[0], "A",
                             "the abandoned transaction did not restore "
                             "ENABLE ALWAYS")
        # …and the un-tampered send flies: same notice, real outbox, full
        # fence — the belt refuses forgeries, never the lawful wire.
        out = run_send(self.conn, tenant_id=T1, outbox_id=outbox_a,
                       claimant="w-belt", adapter=adapter)
        self.assertEqual(out["accepted"], 1, out)
        self.assertTrue(adapter.sent[0][1].startswith(
            f"Campus notice about Send Hall bla. "),
            "the lawful send does not carry the signed words")

    def test_a_seam_that_declares_NO_WIRE_is_refused_BEFORE_THE_FENCE(
            self):
        """**N2b (ruling 71; door 4448 A1): the export says which wire
        answered, so a seam that cannot say drives nothing — and since N2c
        (door 4457 A2) it is asked BEFORE THE FENCE.** The SMS seam is
        declared and the email seam is not, and both channels would be due
        (urgent: no cascade hold). `run_send` refuses by name before
        `claim_for_send`: the notice is never moved to `dispatching`, the
        outbox item is never claimed, no delivery row is minted on EITHER
        channel, no bytes leave and nothing is sealed. The declared pair
        then takes the SAME item through the fence and drives all four
        rows."""
        card, notice, outbox = self._authorized("wir", people=2)
        with self.conn.cursor() as cur:
            for i in range(2):
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'email',%s,'sis.contacts',"
                    "%s,%s)",
                    (T1, f"d1-wir-{i:02d}", f"d1-wir-{i:02d}@example.edu",
                     NOW - timedelta(hours=1), NOW))
            cur.execute("UPDATE spine.notices SET urgency = 'urgent' "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (T1, notice))
            cur.execute("SELECT state, claimant, attempt_count FROM "
                        "spine.outbox WHERE tenant_id = %s AND "
                        "outbox_id = %s", (T1, outbox))
            item = cur.fetchone()
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "tenant_id = %s", (T1,))
            sealed = cur.fetchone()[0]

        class Undeclared:   # FakeEmailAdapter's shape, minus `wire`
            def __init__(self):
                self.sent = []

            def send(self, *, endpoint, subject, body, client_ref):
                self.sent.append(endpoint)
                return f"SES-{client_ref[:8]}"

        sms, bare = FakeAdapter(), Undeclared()
        with self.assertRaises(ValueError) as caught:
            run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                     claimant="w-wire", adapter=sms, email_adapter=bare)
        self.assertIn("email seam declares no visible `wire`",
                      str(caught.exception))
        self.assertEqual((sms.sent, bare.sent), ([], []),
                         "bytes left on a pass whose email seam cannot say "
                         "which wire it is")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE "
                        "tenant_id = %s AND notice_id = %s", (T1, notice))
            self.assertEqual(cur.fetchone()[0], "approved",
                             "the notice was moved to `dispatching` before "
                             "the seams were asked — the refusal sits below "
                             "the fence")
            cur.execute("SELECT state, claimant, attempt_count FROM "
                        "spine.outbox WHERE tenant_id = %s AND "
                        "outbox_id = %s", (T1, outbox))
            self.assertEqual(cur.fetchone(), item,
                             "the fence claimed or moved the outbox item "
                             "before the refusal")
            cur.execute("SELECT count(*) FROM spine.delivery_projections "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (T1, notice))
            self.assertEqual(cur.fetchone()[0], 0,
                             "a delivery row was minted before the refusal")
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "tenant_id = %s", (T1,))
            self.assertEqual(cur.fetchone()[0], sealed,
                             "something was sealed before the refusal")
        out = run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="w-wire", adapter=sms,
                       email_adapter=FakeEmailAdapter())
        self.assertEqual(out["accepted"], 4, out)

    def test_RESUME_and_RELEASE_ask_the_seams_FIRST_too(self):
        """**N2c (door 4457 A2): the other two doors into the drive ask
        the seams before they read anything.** A freeze thrown by the
        wire's first accept strands a `dispatching` notice with its second
        row `queued` and due — the world `resume_send` and
        `release_deferred` exist for — and the freeze is LEFT ON, so a door
        that asked only at the drive would meet the epoch first:
        `resume_send` would raise `EpochStale`, and `release_deferred`
        would write its refusal onto the row and seal
        `delivery.release_refused`. Asked first, each refuses the
        undeclared seam by name: no notice, outbox item or delivery row in
        the tenant moves, and nothing is sealed. Thawed and declared, the
        resume finishes."""
        card, notice, outbox = self._authorized("wrs", people=2)
        freezer = self._tenant_freeze

        class FreezesOnFirst(FakeAdapter):
            def send(self, *, endpoint, body, client_ref):
                freezer(True)   # the emergency stop, after these bytes
                return super().send(endpoint=endpoint, body=body,
                                    client_ref=client_ref)

        with self.assertRaises(EpochStale):
            run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                     claimant="w-wrs", adapter=FreezesOnFirst())
        self.assertEqual(sorted(s for _, s, _ in self._deliveries(notice)),
                         ["dispatched", "queued"],
                         "the world under witness is not one row stranded")

        class Undeclared:   # FakeAdapter's shape, minus `wire`
            def send(self, *, endpoint, body, client_ref):
                raise AssertionError("bytes handed to a seam with no wire")

        def world():
            reads = (
                "SELECT notice_id, state FROM spine.notices "
                "WHERE tenant_id = %s ORDER BY notice_id",
                "SELECT outbox_id, state, claimant, attempt_count FROM "
                "spine.outbox WHERE tenant_id = %s ORDER BY outbox_id",
                "SELECT delivery_id, state, detail, updated_at FROM "
                "spine.delivery_projections WHERE tenant_id = %s "
                "ORDER BY delivery_id",
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s")
            with self.conn.cursor() as cur:
                return [cur.execute(q, (T1,)).fetchall() for q in reads]

        before = world()
        for door, call in (
                ("resume_send", lambda: resume_send(
                    self.conn, tenant_id=T1, notice_id=notice,
                    adapter=Undeclared())),
                ("release_deferred", lambda: release_deferred(
                    self.conn, tenant_id=T1, adapter=Undeclared()))):
            with self.assertRaises(ValueError, msg=door) as caught:
                call()
            self.assertIn("sms seam declares no visible `wire`",
                          str(caught.exception), door)
            self.assertEqual(world(), before,
                             f"{door} moved a notice, an outbox item or a "
                             "delivery row, or sealed, before the refusal")
        self._tenant_freeze(False)
        out = resume_send(self.conn, tenant_id=T1, notice_id=notice,
                          adapter=FakeAdapter())
        self.assertEqual(out["accepted"], 1, out)

    def test_a_BLANK_wire_is_NO_wire_refused_by_name(self):
        """**N2c (door 4457 A4): a `wire` no reader can see would seal a
        blank disclosure.** Whitespace passed the old truthiness test.
        `reasons.has_visible_character` refuses it by name at the door —
        and the zero-width space `.strip()` would have let through. The
        declared seam then takes the same item through the fence."""
        card, notice, outbox = self._authorized("blk", people=1)
        for blank in ("   ", "\u200b"):
            seam = FakeAdapter()
            seam.wire = blank
            with self.assertRaises(ValueError, msg=repr(blank)) as caught:
                run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                         claimant="w-blank", adapter=seam)
            self.assertIn("sms seam declares no visible `wire`",
                          str(caught.exception))
            self.assertEqual(seam.sent, [], f"bytes left on {blank!r}")
        out = run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="w-blank", adapter=FakeAdapter())
        self.assertEqual(out["accepted"], 1, out)


    def test_expiry_while_provider_holds_bytes_preserves_answer_and_fences_next(self):
        """The first adapter call crosses the wire before expiry; the
        notice ends while it is in flight. Its later answer stays truthful,
        while the second selected row never reaches the adapter."""
        for suffix, ambiguous, expected in (
                # #512 (ruling 161): the provider's accept is `dispatched`
                ("fexaccept", False, "dispatched"),
                ("fexunknown", True, "outcome_ambiguous")):
            with self.subTest(outcome=suffix):
                card, notice, outbox = self._authorized(suffix, people=2)
                entered = threading.Event()
                release = threading.Event()

                class HeldProvider:
                    wire = "fake"

                    def __init__(self):
                        self.calls = []

                    def send(self, *, endpoint, body, client_ref):
                        self.calls.append((endpoint, client_ref))
                        entered.set()
                        if not release.wait(20):
                            raise RuntimeError("test provider was never released")
                        if ambiguous:
                            raise SendAmbiguous("fictional transport outcome unknown")
                        return f"SM-{client_ref[:8]}"

                provider = HeldProvider()

                def drive():
                    conn = psycopg.connect(db_util.DSN, autocommit=True)
                    try:
                        with conn.cursor() as cur:
                            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                                        (T1,))
                        return run_send(conn, tenant_id=T1, outbox_id=outbox,
                                        claimant=f"w-{suffix}", adapter=provider)
                    finally:
                        conn.close()

                with ThreadPoolExecutor(max_workers=1) as pool:
                    future = pool.submit(drive)
                    try:
                        self.assertTrue(entered.wait(15), "the provider was never entered")
                        with self.conn.cursor() as cur:
                            cur.execute("SELECT state FROM spine.delivery_projections "
                                        "WHERE tenant_id = %s AND notice_id = %s "
                                        "ORDER BY recipient_ref", (T1, notice))
                            self.assertEqual([r[0] for r in cur.fetchall()],
                                             ["sending", "queued"])
                            cur.execute("UPDATE spine.notices SET "
                                        "expiry = clock_timestamp() "
                                        "WHERE tenant_id = %s AND notice_id = %s",
                                        (T1, notice))
                        ended = expire_due_notices(self.conn, tenant_id=T1)
                        self.assertIn(notice, {r["notice_id"] for r in ended})
                    finally:
                        release.set()
                    with self.assertRaises((EpochStale, ValueError)):
                        future.result(timeout=20)
                self.assertEqual(len(provider.calls), 1,
                                 "a second wire call crossed after the end")
                with self.conn.cursor() as cur:
                    cur.execute("SELECT state FROM spine.delivery_projections "
                                "WHERE tenant_id = %s AND notice_id = %s "
                                "ORDER BY recipient_ref", (T1, notice))
                    self.assertEqual([r[0] for r in cur.fetchall()],
                                     [expected, "endpoint_suppressed"])
                with self.assertRaises(ValueError):
                    resume_send(self.conn, tenant_id=T1, notice_id=notice,
                                adapter=FakeAdapter())
                deferred = FakeAdapter()
                release_deferred(self.conn, tenant_id=T1, adapter=deferred)
                with self.conn.cursor() as cur:
                    cur.execute("SELECT delivery_id::text FROM "
                                "spine.delivery_projections WHERE "
                                "tenant_id = %s AND notice_id = %s",
                                (T1, notice))
                    mine = {r[0] for r in cur.fetchall()}
                self.assertFalse(any(call[2] in mine for call in deferred.sent),
                                 "a deferred row of the ended notice was sent")
                if ambiguous:
                    later = datetime.now(timezone.utc) + timedelta(hours=1)
                    send_mod.reconcile_ambiguous(
                        self.conn, tenant_id=T1, adapter=FakeAdapter(),
                        now=later)
                    with self.conn.cursor() as cur:
                        cur.execute("SELECT state FROM spine.delivery_projections "
                                    "WHERE tenant_id = %s AND notice_id = %s "
                                    "AND recipient_ref = %s",
                                    (T1, notice, f"d1-{suffix}-00"))
                        self.assertEqual(cur.fetchone()[0],
                                         "outcome_ambiguous")


if __name__ == "__main__":
    unittest.main()
