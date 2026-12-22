"""Ruling 213 (2026-10-01), issue #534: every console read needs a seat.

The founder took "Gate every console read": *"Every console route requires a
witnessed operator session; the guard test's open list is emptied."* Four
reads answered a caller with no session before this module: the queue (a
member's own words), a card's evidence (why the machine concluded what it
did), the campus send posture (who stopped every send, and why) and a card's
notices (the signed body, the operator's instruction, the approver and their
reason).

What "a seat" means here is what `session.require_operator` enforces and
nothing more: a signed, unexpired session cookie naming an ACTIVE seat of
THIS campus. No role is asked for; ruling 213 names none.

Each read is driven through the real application, the way a browser or a
stranger reaches it:

  * refused, with the session seam's own 401 and its own sentence, for no
    cookie, a garbage cookie, a tampered signature, an expired session, a
    seat disabled after it signed in, and a seat of another campus (its own
    campus's token, and a token that claims this campus);
  * served to a signed-in active seat of this campus, and what is served is
    exactly what the read function behind the route returns over the same
    database: the route adds the gate and changes nothing of the answer.

The expired session is minted at the epoch through `mint_token(now=0)`, the
product's own clock seam; no test here reads the wall clock.
"""
import json
import os
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.api.session import (  # noqa: E402
    SESSION_COOKIE, _unwitnessed, mint_token)
from packages.spine.console.notice_read import read_notices  # noqa: E402
from packages.spine.console.posture import read_send_posture  # noqa: E402
from packages.spine.console.queue import read_evidence, read_queue  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand.runs import report_ref  # noqa: E402

TENANT = "00000000-0000-4000-8000-0000000005a4"
RIVAL = "00000000-0000-4000-8000-0000000005a5"
RELEASE = "console-reads-need-a-seat/v1"
PW = "fictional-reads-password"
DESK, RETIRED, RIVAL_DESK = "reads-desk", "reads-retired", "rival-desk"
#: In the past: the membership mirror refuses an `as_of` later than now().
NOW = datetime(2026, 8, 1, 4, 0, tzinfo=timezone.utc)
WORDS = "The north stair in Cadwell Commons has no light at all tonight."
THROWN_FOR = "drill: every send on this fictional campus holds"

#: The four reads ruling 213 closes, by the route key the census uses.
READS = ("GET /api/console/queue",
         "GET /api/console/cards/{card_id}/evidence",
         "GET /api/console/send-posture",
         "GET /api/console/cards/{card_id}/notices")

#: The seam's one refusal, as the wire carries it.
REFUSED = {"detail": _unwitnessed().detail}


class EveryConsoleReadNeedsASeat(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = TENANT
        os.environ["SPINE_SESSION_SECRET"] = "fictional-reads-secret"
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.seat = {}
        with cls.conn.cursor() as cur:
            for t, slug in ((TENANT, "reads-campus"), (RIVAL, "reads-rival")):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                    "synthetic) VALUES (%s,%s,%s,true)",
                    (t, slug, f"{slug} College (synthetic)"))
            for t, handle in ((TENANT, DESK), (TENANT, RETIRED),
                              (RIVAL, RIVAL_DESK)):
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (t,))
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, "
                    "display_name, password_hash) VALUES (%s,%s,%s,"
                    "crypt(%s,gen_salt('bf'))) RETURNING operator_id::text",
                    (t, handle, handle.replace("-", " ").title(), PW))
                cls.seat[handle] = cur.fetchone()[0]
            # A notice to read: the draft the real drafter writes for a card
            # whose space has residents (the `test_console_notices` fixture).
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (TENANT,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (fixture)',"
                "'2026-08-12','the reads campus') ON CONFLICT DO NOTHING",
                (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (TENANT, RELEASE, ontology,
                 '{"source":"synthetic fixture","ingestion_run":"reads"}'))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class, "
                "provenance) VALUES (%s,%s,%s,'space-reads-1','space',"
                "'Cadwell Commons','asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}')",
                (TENANT, RELEASE, ontology))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id::text", (TENANT,))
            cls.notice_card = cur.fetchone()[0]
            for i in range(3):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'space-reads-1','residence',"
                    "%s,'sis.housing',%s,%s)",
                    (TENANT, f"reads-member-{i}", NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
        cls.notice = assess_and_draft(
            cls.conn, tenant_id=TENANT, card_id=cls.notice_card,
            entities=["space-reads-1"], owner_ref=DESK,
            now=NOW)["notice_id"]
        # A card in the queue with a report and one run of evidence (the
        # `test_api` evidence fixture): the queue serves the words, the
        # evidence read serves the run.
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (TENANT,))
            cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                        "RETURNING card_id::text", (TENANT,))
            cls.card = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, verification_tier, content_text, "
                "provenance, intake_priority) VALUES (%s,%s,'member_web',"
                "'unverified',%s,'{}','normal') RETURNING report_id::text",
                (TENANT, cls.card, WORDS))
            report = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.ai_runs (tenant_id, card_id, step, "
                "model_id, model_version, prompt_hash, input_refs, output, "
                "source_refs, confidence) VALUES (%s,%s,'u1',"
                "'claude-haiku-4-5','20251001',%s,%s,%s,%s,0.8)",
                (TENANT, cls.card, b"\x01" * 32,
                 json.dumps([report_ref(report)]),
                 json.dumps({"rationale": "the fixture's reason"}),
                 json.dumps([report_ref(report)])))
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        # The seat that reads, signed in through the real login.
        cls.desk_cookie = cls._signed_in(DESK)
        # The send posture carries a human and a reason once a seat stops
        # the campus: thrown through the real act, by the signed-in seat.
        cls.client.cookies.clear()
        cls.client.cookies.set(SESSION_COOKIE, cls.desk_cookie)
        thrown = cls.client.post("/api/console/send-posture/freeze",
                                 json={"reason": THROWN_FOR})
        cls.client.cookies.clear()
        assert thrown.status_code == 200, thrown.text
        # The seat disabled AFTER it signed in: its cookie is still well
        # signed and unexpired; only the directory has changed.
        cls.retired_cookie = cls._signed_in(RETIRED)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (TENANT,))
            cur.execute("UPDATE spine.operators SET active = false WHERE "
                        "tenant_id = %s AND handle = %s", (TENANT, RETIRED))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    @classmethod
    def _signed_in(cls, handle):
        cls.client.cookies.clear()
        r = cls.client.post("/api/console/session/login",
                            json={"handle": handle, "password": PW})
        assert r.status_code == 200, r.text
        cookie = r.cookies[SESSION_COOKIE]
        cls.client.cookies.clear()
        return cookie

    def _path(self, key):
        card = self.notice_card if key.endswith("/notices") else self.card
        return key.split(" ", 1)[1].replace("{card_id}", card)

    def _get(self, key, cookie):
        self.client.cookies.clear()
        if cookie is not None:
            self.client.cookies.set(SESSION_COOKIE, cookie)
        try:
            return self.client.get(self._path(key))
        finally:
            self.client.cookies.clear()

    def _callers_without_a_seat(self):
        """Every way of arriving at a read without a witnessed active seat
        of this campus, each named."""
        msg, sig = self.desk_cookie.split(".")
        return {
            "no cookie": None,
            "a garbage cookie": "not-a-session",
            "a tampered signature":
                f"{msg}.{sig[:-1]}{'A' if sig[-1] != 'A' else 'B'}",
            "an expired session":
                mint_token(self.seat[DESK], TENANT, now=0),
            "a seat disabled after it signed in": self.retired_cookie,
            "another campus's seat, its own campus's token":
                mint_token(self.seat[RIVAL_DESK], RIVAL),
            "another campus's seat, claiming this campus":
                mint_token(self.seat[RIVAL_DESK], TENANT),
        }

    def test_every_read_REFUSES_a_caller_without_a_seat(self):
        """Ruling 213: refused with the seam's own status and sentence —
        never a 200 with an empty body, never a new shape — and nothing of
        this campus in the answer."""
        mine = (self.card, self.notice_card, self.notice, WORDS, THROWN_FOR,
                DESK)
        for key in READS:
            for who, cookie in self._callers_without_a_seat().items():
                with self.subTest(read=key, caller=who):
                    r = self._get(key, cookie)
                    self.assertEqual(
                        (r.status_code, r.json()), (401, REFUSED),
                        f"{key} answered {who} — ruling 213 says every "
                        "console read requires a witnessed operator session")
                    for fact in mine:
                        self.assertNotIn(fact, r.text)

    def test_a_signed_in_seat_reads_exactly_what_the_read_function_reads(self):
        """The gate changes nothing of the answer: for a signed-in active
        seat of this campus each route serves the body its read function
        returns over the same database. The content controls make sure the
        equality is not two empties agreeing."""
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (TENANT,))
            direct = {
                READS[0]: read_queue(conn, tenant_id=TENANT)
                .model_dump(mode="json"),
                READS[1]: [row.model_dump(mode="json") for row in
                           read_evidence(conn, tenant_id=TENANT,
                                         card_id=self.card)],
                READS[2]: read_send_posture(conn, tenant_id=TENANT)
                .model_dump(mode="json"),
                READS[3]: read_notices(conn, tenant_id=TENANT,
                                       card_id=self.notice_card,
                                       operator_ref=DESK)
                .model_dump(mode="json"),
            }
        served = {}
        for key in READS:
            with self.subTest(read=key):
                r = self._get(key, self.desk_cookie)
                self.assertEqual(r.status_code, 200, r.text)
                served[key] = r.json()
                self.assertEqual(served[key], direct[key],
                                 f"{key} served something other than its "
                                 "read function's answer")
        # the controls: each answer carries this campus's own facts
        self.assertIn(WORDS, [row["content_text"]
                              for row in served[READS[0]]["rows"]])
        self.assertEqual([row["model_id"] for row in served[READS[1]]],
                         ["claude-haiku-4-5"])
        self.assertEqual((served[READS[2]]["frozen_for_campus"],
                          served[READS[2]]["reason"]), (True, THROWN_FOR))
        self.assertEqual([n["notice_id"] for n in
                          served[READS[3]]["notices"]], [self.notice])

    def test_the_send_posture_names_the_campus_episode_of_the_real_throw(self):
        """Issue 941, slice 0b-1: the read the console keys her unsent freeze
        reasons by carries, through the route, the id of the episode in which
        this campus's own switch took its present position: the `frozen`
        episode `setUpClass`'s real throw wrote, read from the table."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT episode_id::text FROM spine.send_freeze_episodes "
                        "WHERE scope = 'tenant' AND tenant_id = %s "
                        "AND action = 'frozen' AND reason = %s",
                        (TENANT, THROWN_FOR))
            rows = [r[0] for r in cur.fetchall()]
        self.assertEqual(len(rows), 1, "the real throw wrote no one episode")
        r = self._get(READS[2], self.desk_cookie)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json().get("campus_episode"), rows[0],
                         "the route does not name the campus's own episode")

    def test_the_refusal_is_the_seams_and_not_a_lookup(self):
        """A card that does not exist is refused by the GATE first: a caller
        without a seat cannot tell a real card from a made-up one, because
        it never reaches the read."""
        made_up = str(uuid.uuid4())
        for key in (READS[1], READS[3]):
            with self.subTest(read=key):
                self.client.cookies.clear()
                r = self.client.get(key.split(" ", 1)[1]
                                    .replace("{card_id}", made_up))
                self.assertEqual((r.status_code, r.json()), (401, REFUSED))


if __name__ == "__main__":
    unittest.main()
