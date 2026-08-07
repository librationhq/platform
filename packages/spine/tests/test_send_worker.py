"""G-23 slice D1 — THE SEND WORKER + the SMS adapter seam.

The first machinery that would actually reach a person: the worker takes an
AUTHORIZED outbox item through the EXISTING §5.7 fence (claim →
`proceed_to_wire`, untouched), moves the notice `approved → dispatching`
under CAS + seals the ratified `notice.dispatched` IN ONE TRANSACTION
(§5.7's atomicity), resolves the SIGNED audience (the approval's sealed
snapshot — never the newest), and drives per-recipient `spine.deliveries`
rows through HONEST per-channel states: `queued → sending →
provider_accepted → carrier_delivered / failed`, with `outcome_ambiguous`
for the §5.7 provider-boundary crash (a transport death after the bytes
left cannot be distinguished from never-arrived — ambiguity is the ONLY
honest state) and `suppressed` (+ the ratified
`delivery.endpoint_suppressed`) for a member with no consented endpoint.
Every state move seals `delivery.state_changed` — the record IS the
projection.

**THE SEAM IS THE ADAPTER PROTOCOL, and that is the measured choice:** the
WORKER is this slice's subject, so the witness drives a fake ADAPTER
object (accepts / refuses / dies ambiguous); the real Twilio adapter —
and the local fake HTTP server that will witness IT the understand-client
way — land at the wire gate with the founder's credentials. NOTHING here
can reach a real phone: there is no provider, no credential, no network.

NOT DONE (named): the landing-page URL in the body (D2 — the body carries
a placeholder line; the content piece is a founder item); the fallback
cascade (D3); consent/STOP webhook machinery (D4 — `opted_out` is honored
here, its webhook lands there); resend-on-ambiguity (the ratified
`delivery.resent_on_ambiguity` awaits the reconcile worker).
"""
import json
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.send import mark_ambiguous, record_dlr, run_send  # noqa: E402
from packages.spine.notify.sms import SendAmbiguous, SendRefused  # noqa: E402
from packages.spine.notify.dispatch import EpochStale  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "send-worker-graph/v1"
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
APPROVER = "dean-rivera"


class FakeAdapter:
    """The seam's fake: per-endpoint scripted behavior, all in-process."""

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


class SendWorker(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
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
            for sfx in ("ok", "ref", "amb", "gap", "frz"):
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
        with self.conn.cursor() as cur:   # freezes OFF between tests
            cur.execute("UPDATE spine.send_policy SET value = "
                        "jsonb_set(value,'{frozen}','false') "
                        "WHERE policy_key = 'global_send_freeze'")
            cur.execute("UPDATE spine.tenant_send_freeze SET frozen = false "
                        "WHERE tenant_id = %s", (T1,))

    def _authorized(self, sfx, people=3, contacts=True):
        """A real walk to an authorized outbox item: members (+ sms
        contacts), assess, approve, outbox row. Returns ids."""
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
                        (T1, ref, f"+1555010{i:02d}",
                         NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(
            self.conn, tenant_id=T1, card_id=card, entities=[space],
            owner_ref="ops-lead", now=NOW)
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

    def _deliveries(self, notice_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT member_ref, state, provider_ref FROM "
                        "spine.deliveries WHERE notice_id = %s "
                        "ORDER BY member_ref", (notice_id,))
            return cur.fetchall()

    def test_the_HAPPY_path_dispatches_and_DLRs_confirm(self):
        card, notice, outbox = self._authorized("ok")
        adapter = FakeAdapter()
        out = run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="w-d1", adapter=adapter)
        self.assertEqual(out["accepted"], 3, out)
        rows = self._deliveries(notice)
        self.assertEqual([s for _, s, _ in rows], ["provider_accepted"] * 3)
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
                       status="delivered")
        record_dlr(self.conn, tenant_id=T1, provider_ref=rows[2][2],
                   status="failed")
        self.assertEqual([s for _, s, _ in self._deliveries(notice)],
                         ["carrier_delivered", "carrier_delivered", "failed"])

    def test_a_REFUSAL_is_failed_never_dressed_as_delivered(self):
        card, notice, outbox = self._authorized("ref")
        adapter = FakeAdapter(refuse={"+155501001"})
        out = run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="w-ref", adapter=adapter)
        self.assertEqual((out["accepted"], out["failed"]), (2, 1), out)
        states = {m: s for m, s, _ in self._deliveries(notice)}
        self.assertEqual(states["d1-ref-01"], "failed",
                         "a provider refusal must land as failed")

    def test_a_TRANSPORT_DEATH_is_outcome_ambiguous(self):
        card, notice, outbox = self._authorized("amb")
        adapter = FakeAdapter(ambiguous={"+155501000"})
        out = run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="w-amb", adapter=adapter)
        self.assertEqual(out["ambiguous"], 1, out)
        states = {m: s for m, s, _ in self._deliveries(notice)}
        self.assertEqual(states["d1-amb-00"], "outcome_ambiguous",
                         "accept-vs-never-arrived cannot be known — "
                         "ambiguity is the only honest state")
        # ...and a row STUCK in `sending` (the true crash schedule) is
        # swept to ambiguous by the reconciler, never left to lie.
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.deliveries SET state='sending', "
                        "updated_at = now() - interval '10 minutes' "
                        "WHERE notice_id=%s AND member_ref='d1-amb-01'",
                        (notice,))
        swept = mark_ambiguous(self.conn, tenant_id=T1, older_than_seconds=300)
        self.assertEqual(swept, 1, "the stale sending row was not swept")

    def test_NO_ENDPOINT_or_opt_out_is_SUPPRESSED_and_sealed(self):
        card, notice, outbox = self._authorized("gap", people=3,
                                                contacts=False)
        with self.conn.cursor() as cur:   # one contact, one opted out
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) VALUES "
                "(%s,'d1-gap-00','sms','+15550110','sis.contacts',%s,%s)",
                (T1, NOW - timedelta(hours=1), NOW))
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s,'d1-gap-01','sms','+15550111','sis.contacts',"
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
            cur.execute("SELECT count(*) FROM spine.deliveries WHERE "
                        "notice_id=%s", (notice,))
            self.assertEqual(cur.fetchone()[0], 0,
                             "delivery rows exist for a frozen tenant")
            cur.execute("SELECT state FROM spine.notices WHERE notice_id=%s",
                        (notice,))
            self.assertEqual(cur.fetchone()[0], "approved",
                             "the notice moved despite the freeze")


if __name__ == "__main__":
    unittest.main()
