"""G-23 slice D2 — THE NOTICE LANDING PAGE, and what an open may claim.

**CANON RULED THE HARD PART, NOT ME.** §5.6a's per-channel evidence table
says of SMS: confirmed-read is *"never — link-tap proxy only, bot-filtered,
branded short domain"* (email: "never claimed"). So the page-open is
recorded as a FIRST-PARTY PROXY FACT on the delivery row
(`first_opened_at`, `open_count`) and NEVER as a state move: a tap is not a
read — a handset prefetch opens links with no human present, and a
forwarded link is opened by someone who is not the recipient. These
witnesses hold the machine to exactly that:

  * a real walk → a real token → the page renders §5.6's TRIAD and the
    open is recorded, while the ceiling STILL refuses `confirmed_read` on
    that row (the fact and the claim stay separate);
  * an unknown token is a flat 404 — no enumeration oracle;
  * an EXPIRED notice still renders, saying so with its date (a notice
    that silently vanishes is a rewrite of what the institution told
    someone);
  * re-opens COUNT and never re-date the first;
  * the page carries NO other person's anything — an SMS URL is
    inherently shareable, so it must be safe in a stranger's hands.

**NOT SEALED INTO THE PROOF CHAIN, AND WHY:** 0002's ratified `delivery.*`
vocabulary has no literal for a page-open (`state_changed` would be a lie
— nothing moved). Q-27 asks the founder to ratify a word; until then the
fact lives on the row and the chain does not claim it.
"""
import json
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import os  # noqa: E402

import psycopg  # noqa: E402

from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.send import run_send  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "notice-page-graph/v1"
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
APPROVER = "dean-rivera"


class Adapter:
    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, body, client_ref))
        return f"SM-{client_ref[:8]}"


class NoticePage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_PAGE_BASE_URL"] = "https://notice.example.edu"
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (G-23 D2)',"
                "'2026-08-06','the notice-page campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"d2"}'))
            for sfx in ("page", "exp", "two", "tok", "many"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, RELEASE, cls.ontology, f"space-d2-{sfx}",
                     f"Page Hall {sfx}"))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _sent_notice(self, sfx, people=1):
        space = f"space-d2-{sfx}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            for i in range(people):
                ref = f"d2-{sfx}-{i:02d}"
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                    "'sis.housing',%s,%s)",
                    (T1, ref, space, NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'sms',%s,'sis.contacts',"
                    # 555-01xx register only. Endpoints may repeat across
                    # fixtures — the one-live-contact index keys on the
                    # member, not the number.
                    "%s,%s)", (T1, ref, f"+1555010{i}",
                               NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(
            self.conn, tenant_id=T1, card_id=card, entities=[space],
            owner_ref="ops-lead", now=NOW)
        record_approval(self.conn, tenant_id=T1,
                        notice_id=drafted["notice_id"], approver_ref=APPROVER,
                        reason="the outage affects Page Hall")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id",
                (T1, json.dumps({"notice_id": drafted["notice_id"]})))
            outbox = str(cur.fetchone()[0])
        adapter = Adapter()
        run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                 claimant=f"w-{sfx}", adapter=adapter)
        with self.conn.cursor() as cur:
            cur.execute("SELECT page_token, delivery_id FROM "
                        "spine.delivery_projections WHERE notice_id = %s "
                        "ORDER BY recipient_ref", (drafted["notice_id"],))
            rows = cur.fetchall()
        return drafted["notice_id"], rows, adapter

    def test_the_page_RENDERS_the_triad_and_RECORDS_an_open_never_a_read(self):
        notice, rows, adapter = self._sent_notice("page")
        token, delivery_id = rows[0]
        # the SMS body carried THIS recipient's own capability URL.
        self.assertIn(f"/n/{token}", adapter.sent[0][1],
                      "the message did not carry the recipient's page URL")

        r = self.client.get(f"/n/{token}")
        self.assertEqual(r.status_code, 200, r.text)
        # §5.6's TRIAD, honestly rendered.
        self.assertIn("ops-lead", r.text, "the owner is not shown")
        self.assertIn(APPROVER, r.text, "the approver is not shown")
        self.assertIn("valid until", r.text, "the expiry is not shown")
        self.assertIn("911", r.text, "the standing safety line is missing")
        # the open is RECORDED...
        with self.conn.cursor() as cur:
            cur.execute("SELECT first_opened_at, open_count, state FROM "
                        "spine.delivery_projections WHERE delivery_id = %s",
                        (delivery_id,))
            first, count, state = cur.fetchone()
        self.assertIsNotNone(first, "the open was not recorded")
        self.assertEqual(count, 1)
        # ...and it is NOT a read: the state never moved, and the DATABASE
        # still refuses confirmed_read on an sms row.
        self.assertEqual(state, "gateway_accepted",
                         "an open moved the delivery state")
        with self.assertRaises(psycopg.errors.CheckViolation):
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.delivery_projections SET "
                            "state='confirmed_read' WHERE delivery_id=%s",
                            (delivery_id,))
        # nothing anywhere claims a read for this notice.
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "payload::text ILIKE '%%confirmed_read%%'")
            self.assertEqual(cur.fetchone()[0], 0,
                             "something sealed a read claim")

    def test_a_BOGUS_token_is_a_flat_404_no_enumeration_oracle(self):
        r = self.client.get(f"/n/{uuid.uuid4()}")
        self.assertEqual(r.status_code, 404)
        self.assertNotIn("ops-lead", r.text)

    def test_an_EXPIRED_notice_STILL_RENDERS_and_says_so(self):
        notice, rows, _ = self._sent_notice("exp")
        token, _ = rows[0]
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET expiry = now() - "
                        "interval '1 day' WHERE notice_id = %s", (notice,))
        r = self.client.get(f"/n/{token}")
        self.assertEqual(r.status_code, 200,
                         "an expired notice vanished — a silent rewrite of "
                         "what the institution told someone")
        self.assertIn("expired", r.text.lower(),
                      "the page does not say the notice expired")
        self.assertNotIn(
            "is valid until", r.text,
            "the page says the notice EXPIRED and that it IS valid until a "
            "past date — two claims in one breath, and the reader has to "
            "guess which the institution means")

    def test_RE_OPENS_are_counted_and_never_RE_DATE_the_first(self):
        notice, rows, _ = self._sent_notice("two")
        token, delivery_id = rows[0]
        self.client.get(f"/n/{token}")
        with self.conn.cursor() as cur:
            cur.execute("SELECT first_opened_at FROM "
                        "spine.delivery_projections WHERE delivery_id=%s",
                        (delivery_id,))
            first = cur.fetchone()[0]
        self.client.get(f"/n/{token}")
        self.client.get(f"/n/{token}")
        with self.conn.cursor() as cur:
            cur.execute("SELECT first_opened_at, open_count FROM "
                        "spine.delivery_projections WHERE delivery_id=%s",
                        (delivery_id,))
            first_again, count = cur.fetchone()
        self.assertEqual(first_again, first,
                         "a later tap re-dated the first open")
        self.assertEqual(count, 3, "re-opens were not counted")
        # and the schema itself refuses a re-dating, not just the code.
        with self.assertRaises(psycopg.errors.RaiseException):
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.delivery_projections SET "
                            "first_opened_at = now() WHERE delivery_id=%s",
                            (delivery_id,))

    def test_the_page_carries_NO_OTHER_PERSONS_ANYTHING(self):
        """An SMS URL is inherently shareable — forwarded, screenshotted,
        pasted into a group chat. So the page must be safe in a stranger's
        hands: it may name the STAFF accountable for the notice (§5.6's
        triad is the whole point — a notice with no named human is what
        this company exists to refuse), and not one thing about any other
        recipient. This was asserted in prose before it was asserted in
        code."""
        notice, rows, _ = self._sent_notice("many", people=3)
        self.assertEqual(len(rows), 3, "the fixture did not fan out")
        token, delivery_id = rows[0]
        r = self.client.get(f"/n/{token}")
        self.assertEqual(r.status_code, 200)
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_ref, endpoint, page_token FROM "
                        "spine.delivery_projections WHERE notice_id = %s "
                        "AND delivery_id <> %s", (notice, delivery_id))
            others = cur.fetchall()
        self.assertEqual(len(others), 2)
        for ref, endpoint, other_token in others:
            self.assertNotIn(ref, r.text, f"another member's ref leaked: {ref}")
            self.assertNotIn(endpoint, r.text,
                             "another member's phone number leaked")
            self.assertNotIn(str(other_token), r.text,
                             "another member's capability token leaked — the "
                             "page would hand a stranger their notice too")
        # nor this recipient's own contact details: the person holding the
        # link already knows their number, and printing it turns a shared
        # screenshot into a disclosure.
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_ref, endpoint FROM "
                        "spine.delivery_projections WHERE delivery_id = %s",
                        (delivery_id,))
            mine_ref, mine_endpoint = cur.fetchone()
        self.assertNotIn(mine_endpoint, r.text,
                         "the page prints the recipient's own phone number")
        self.assertNotIn(mine_ref, r.text,
                         "the page prints the recipient's own member ref")

    def test_the_TOKEN_is_a_capability_the_schema_freezes(self):
        notice, rows, _ = self._sent_notice("tok")
        _, delivery_id = rows[0]
        with self.assertRaises(psycopg.errors.RaiseException):
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.delivery_projections SET "
                            "page_token = gen_random_uuid() WHERE "
                            "delivery_id = %s", (delivery_id,))


if __name__ == "__main__":
    unittest.main()
