# G-12 pass 2 — the typed API edge over the live store. The TestClient
# exercises the REAL FastAPI app against the REAL migration-zero DB —
# the same Docker protocol as test_intake, run SEQUENTIALLY (each class
# owns the container for its lifetime; start_db force-removes any prior).
import pathlib
import sys
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import os  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402


class ApiSliceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = db_util.TENANT
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        db_util.stop_db()

    def setUp(self):
        # G-13's damper makes the intake window SHARED STATE: a flood
        # test would otherwise starve every test that runs after it.
        # Each test owns a clean window — isolation the suite needed
        # anyway, and the damper is what exposed the coupling.
        import psycopg
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (db_util.TENANT,))
                for table in ("intake_overflow", "event_staging", "reports",
                              "dek_registry", "cards"):
                    cur.execute(f"DELETE FROM spine.{table}")

    def test_forged_tier_and_channel_refused_at_the_edge(self):
        # REDUNDANCY-PASS P1 (both examiners, live-proven): the edge took
        # verification_tier and source_channel from the untrusted body and
        # the chain SEALED them as true provenance — an anonymous caller
        # could seal `tier: operator`. §5.0: "a tier is provenance, never
        # a verdict" — provenance must be TRUE. The trust boundary now
        # refuses to even discuss them.
        r = self.client.post("/api/reports", json={
            "source_channel": "operator_console",
            "verification_tier": "operator",
            "reporter_ref": "dean@example.edu",
            "content_text": "A forged-provenance attempt."})
        self.assertEqual(r.status_code, 422,
                         "the member edge must refuse client-asserted "
                         "tier/channel outright")

    def test_channel_and_tier_are_server_derived(self):
        r = self.client.post("/api/reports", json={
            "reporter_ref": "member-vik@example.edu",
            "content_text": "The lecture-hall projector will not wake."})
        self.assertEqual(r.status_code, 200, r.text)
        import psycopg
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (db_util.TENANT,))
                cur.execute(
                    "SELECT source_channel, verification_tier "
                    "FROM spine.reports WHERE report_id = %s::uuid",
                    (r.json()["report_id"],))
                self.assertEqual(
                    cur.fetchone(), ("member_web", "unverified"),
                    "the channel is the ROUTE's own truth; the tier is "
                    "what the server can witness — no session layer yet, "
                    "so 'unverified' is the honest seal")

    def test_provenance_shape_enforced_at_the_edge(self):
        r = self.client.post("/api/reports", json={
            "reporter_ref": "member-jo@example.edu",
            "content_text": "Shapeless provenance must not enter.",
            "provenance": {"lol": 1}})
        self.assertEqual(r.status_code, 422,
                         "§5.0's Report schema names provenance"
                         "{source, chain, time}")

    def test_provenance_is_server_derived_door_f2(self):
        # REDUNDANCY-CURE DOOR F2 (P2): cure 1 stopped the client
        # asserting tier/channel — but provenance{source, chain} was
        # still taken from the body and SEALED, so an anonymous caller
        # could seal `source: operator_console`. The same class, one
        # field over. Provenance for this channel is the SERVER's fact.
        r = self.client.post("/api/reports", json={
            "reporter_ref": "member-mika@example.edu",
            "content_text": "Trying to assert my own provenance.",
            "provenance": {"source": "operator_console",
                           "chain": "relayed"}})
        self.assertEqual(r.status_code, 422,
                         "provenance is not the client's to assert")

    def test_server_seals_its_own_provenance(self):
        r = self.client.post("/api/reports", json={
            "reporter_ref": "member-sol@example.edu",
            "content_text": "The east stairwell light is out."})
        self.assertEqual(r.status_code, 200, r.text)
        import psycopg
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (db_util.TENANT,))
                cur.execute(
                    "SELECT payload FROM spine.event_staging "
                    "WHERE card_id = %s::uuid", (r.json()["card_id"],))
                prov = cur.fetchone()[0]["provenance"]
        self.assertEqual(prov["source"], "member_web")
        self.assertEqual(prov["chain"], "direct")
        self.assertIn("time", prov)

    def test_oversize_reporter_ref_refused_door_f3(self):
        # Door F3: content_text was capped at 20k but reporter_ref was
        # unbounded — 200KB sealed straight past the cap.
        r = self.client.post("/api/reports", json={
            "reporter_ref": "x" * 200_000,
            "content_text": "A normal report."})
        self.assertEqual(r.status_code, 422)

    def test_flood_queues_at_the_edge_and_says_so_honestly(self):
        # G-13 wired: under flood the edge returns disposition "queued",
        # never a refusal and never a false "received". §5.0: overflow is
        # visibly queued and never dropped.
        from packages.spine.intake.damper import ADMISSION
        seen = set()
        for i in range(ADMISSION["unverified_per_window"] + 5):
            r = self.client.post("/api/reports", json={
                "reporter_ref": f"member-flood{i}@example.edu",
                "content_text": f"Flood submission number {i}."})
            self.assertEqual(r.status_code, 200, r.text)
            seen.add(r.json()["disposition"])
        self.assertIn("queued", seen,
                      "past the structural cap the edge must say QUEUED")
        self.assertIn("admitted", seen)

    def test_emergency_deflection_does_not_wait_on_the_queue(self):
        # The §5.1a floor is guidance to a PERSON, not a record of work:
        # a queued submission with emergency phrasing must still get the
        # deflection immediately.
        from packages.spine.intake.damper import ADMISSION
        for i in range(ADMISSION["unverified_per_window"] + 2):
            self.client.post("/api/reports", json={
                "reporter_ref": f"member-q{i}@example.edu",
                "content_text": f"Ordinary queued submission {i}."})
        r = self.client.post("/api/reports", json={
            "reporter_ref": "member-urgent@example.edu",
            "content_text": "There is a fire in the west stairwell."})
        self.assertEqual(r.status_code, 200, r.text)
        body = r.json()
        self.assertEqual(body["disposition"], "queued")
        self.assertTrue(body["emergency_redirect"],
                        "the 911 deflection never waits behind a queue")

    def test_typed_report_lands_through_the_api(self):
        r = self.client.post("/api/reports", json={
            "reporter_ref":"member-noor@example.edu",
            "content_text":"The accessible door button by the cafe "
                            "does not respond."})
        self.assertEqual(r.status_code, 200, r.text)
        body = r.json()
        self.assertIn("card_id", body)
        self.assertFalse(body["emergency_redirect"])

    def test_emergency_text_returns_redirect_flag(self):
        r = self.client.post("/api/reports", json={
            "reporter_ref":"member-ada@example.edu",
            "content_text":"Hay humo y una persona atrapada en el "
                            "ascensor."})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertTrue(r.json()["emergency_redirect"],
                        "the surface must learn the tripwire fired so the "
                        "§5.8 deflection can render")

    def test_invalid_tier_is_refused_typed(self):
        # Still true, now by a STRONGER rule: the tier field is not merely
        # enum-checked, it is forbidden at this edge entirely (the
        # redundancy pass's P1) — no store write can precede that refusal.
        r = self.client.post("/api/reports", json={
            "source_channel": "member_web",
            "verification_tier": "definitely_not_a_tier",
            "content_text": "x"})
        self.assertEqual(r.status_code, 422,
                         "the typed edge refuses client-asserted tiers at "
                         "the schema, before any store write")

    def test_empty_content_is_refused(self):
        # Everything else valid, so the 422 is attributable to the empty
        # content alone — never a vacuous pass.
        r = self.client.post("/api/reports", json={
            "reporter_ref": "member-quinn@example.edu",
            "content_text": ""})
        self.assertEqual(r.status_code, 422)

    def test_deflection_seal_stages_at_confirmed_render(self):
        # §5.8 + the pass-2 design note: redirect.deflection_sealed stages
        # ONLY when the surface confirms the deflection rendered — a seal
        # for an unshown surface is a false event.
        r = self.client.post("/api/reports", json={
            "reporter_ref":"member-iris@example.edu",
            "content_text":"There is a fire in the trash can outside "
                            "the west stairwell."})
        self.assertTrue(r.json()["emergency_redirect"])
        report_id = r.json()["report_id"]
        s = self.client.post(f"/api/reports/{report_id}/deflection-rendered")
        self.assertEqual(s.status_code, 200, s.text)
        import psycopg
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, false)",
                    (db_util.TENANT,))
                cur.execute(
                    "SELECT count(*) FROM spine.event_staging "
                    "WHERE literal = 'redirect.deflection_sealed' "
                    "AND card_id = %s::uuid",
                    (r.json()["card_id"],))
                self.assertEqual(cur.fetchone()[0], 1)
        # Idempotent: a second confirmed render never double-seals.
        s2 = self.client.post(
            f"/api/reports/{report_id}/deflection-rendered")
        self.assertEqual(s2.status_code, 200)
        self.assertTrue(s2.json()["already_sealed"])
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, false)",
                    (db_util.TENANT,))
                cur.execute(
                    "SELECT count(*) FROM spine.event_staging "
                    "WHERE literal = 'redirect.deflection_sealed' "
                    "AND card_id = %s::uuid",
                    (r.json()["card_id"],))
                self.assertEqual(cur.fetchone()[0], 1)

    def test_the_confirmed_render_ADVANCES_the_overlay_and_seals_it(self):
        """**RULING ④'s MACHINE HALF, witnessed at the route (the M5a
        door's #2: the whole app.py advance had zero assertions — revert
        it and everything stayed green).** The confirmed render IS the
        contact attempt: overlay engaged → contact_attempted, ONE
        `redirect.contact_attempted` seal, and a re-confirmed render
        answers already_sealed without a second seal or a false 409."""
        r = self.client.post("/api/reports", json={
            "reporter_ref": "member-tomas@example.edu",
            "content_text": "A person collapsed near the east gym "
                            "entrance and is not responding."})
        self.assertTrue(r.json()["emergency_redirect"])
        report_id, card_id = r.json()["report_id"], r.json()["card_id"]
        s1 = self.client.post(
            f"/api/reports/{report_id}/deflection-rendered")
        self.assertEqual(s1.status_code, 200, s1.text)
        import psycopg
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, "
                            "false)", (db_util.TENANT,))
                cur.execute("SELECT overlay FROM spine.cards WHERE "
                            "card_id = %s::uuid", (card_id,))
                self.assertEqual(cur.fetchone()[0], "contact_attempted",
                                 "the rendered deflection did not advance "
                                 "the overlay — the machine half is "
                                 "decoration again")
                cur.execute(
                    "SELECT count(*) FROM spine.event_staging WHERE "
                    "literal = 'redirect.contact_attempted' AND "
                    "card_id = %s::uuid", (card_id,))
                self.assertEqual(cur.fetchone()[0], 1)
        s2 = self.client.post(
            f"/api/reports/{report_id}/deflection-rendered")
        self.assertEqual(s2.status_code, 200,
                         "a re-confirmed render under contact_attempted "
                         "must answer already_sealed, never a false 409")
        self.assertTrue(s2.json()["already_sealed"])
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, "
                            "false)", (db_util.TENANT,))
                cur.execute(
                    "SELECT count(*) FROM spine.event_staging WHERE "
                    "literal = 'redirect.contact_attempted' AND "
                    "card_id = %s::uuid", (card_id,))
                self.assertEqual(cur.fetchone()[0], 1,
                                 "the advance double-sealed")

    def test_handoff_confirmed_without_a_session_is_401(self):
        """The M5a door's #9: the release route had no HTTP witness at
        all. The gate is the cheapest and the most load-bearing."""
        r = self.client.post(
            f"/api/console/cards/{uuid.uuid4()}/handoff-confirmed",
            json={"reason": "no session should reach the body"})
        self.assertEqual(r.status_code, 401)

    def test_deflection_seal_survives_concurrency(self):
        # The leg-3 door's F1 (P2, reproduced): the check-then-insert
        # raced — two barrier-synced callers both sealed, and the
        # duplicate entered the INSERT-only chain. The cure serializes
        # per card (FOR UPDATE); this test is the contention proof.
        import threading
        r = self.client.post("/api/reports", json={
            "reporter_ref":"member-lena@example.edu",
            "content_text":"Smoke is coming from the loading dock "
                            "vents."})
        report_id = r.json()["report_id"]
        card_id = r.json()["card_id"]
        barrier = threading.Barrier(2)
        results = []

        def hit():
            barrier.wait()
            resp = self.client.post(
                f"/api/reports/{report_id}/deflection-rendered")
            results.append(resp.status_code)

        threads = [threading.Thread(target=hit) for _ in range(2)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(results, [200, 200])
        import psycopg
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, false)",
                    (db_util.TENANT,))
                cur.execute(
                    "SELECT count(*) FROM spine.event_staging "
                    "WHERE literal = 'redirect.deflection_sealed' "
                    "AND card_id = %s::uuid", (card_id,))
                self.assertEqual(
                    cur.fetchone()[0], 1,
                    "one seal per card must hold UNDER CONTENTION — a "
                    "raced duplicate would enter the INSERT-only chain")

    def test_deflection_seal_malformed_id_is_422(self):
        # The leg-3 door's F4: garbage in the path refuses at the typed
        # edge, never a 500 from the store driver.
        s = self.client.post(
            "/api/reports/not-a-uuid/deflection-rendered")
        self.assertEqual(s.status_code, 422)

    def test_deflection_seal_refused_without_live_deflection(self):
        r = self.client.post("/api/reports", json={
            "reporter_ref":"member-tomas@example.edu",
            "content_text":"The corridor recycling bin is overflowing."})
        self.assertFalse(r.json()["emergency_redirect"])
        s = self.client.post(
            f"/api/reports/{r.json()['report_id']}/deflection-rendered")
        self.assertEqual(s.status_code, 409,
                         "no live deflection on this card — sealing it "
                         "would be a false event")

    def test_openapi_schema_emits_the_seam(self):
        r = self.client.get("/openapi.json")
        self.assertEqual(r.status_code, 200)
        schema = r.json()
        self.assertIn("ReportIn", schema["components"]["schemas"],
                      "the D-003 seam: generated TS types consume this")


class ApiEvidenceTest(unittest.TestCase):
    """G-15 piece 3's endpoint, in its OWN class — and the reason is a
    real incompatibility, not tidiness.

    `ApiSliceTest.setUp` wipes `spine.cards` between tests, and this
    test must create `spine.ai_runs` rows, which are **immutable at
    rest** (0007 R4 — DELETE raises). So the wipe hits the FK and the
    NEXT test in that class dies. A card-wiping fixture and an
    insert-only table cannot share a class; separating them is the only
    honest fix that does not weaken either.
    """

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = db_util.TENANT
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        db_util.stop_db()

    def test_the_EVIDENCE_endpoint_carries_the_shield_it_did_not_write(self):
        """G-15 piece 3's surface, reachable at last.

        **The evidence existed for a whole piece with nothing able to
        read it** — `console.card_evidence` landed with no caller but
        its own tests, so "evidence-bearing" was true of the database
        and not of the console. This is the endpoint, and this witness
        is at the EDGE: it asks the HTTP surface, not the view.

        It asserts BOTH sides, because "withheld" alone is equally true
        of an endpoint that returns nothing at all: a `default` ancestor
        RENDERS, and the same row goes dark the moment the report is
        elevated — with the run untouched (X-2, read-time).

        **And `prompt_hash` goes dark with the claim.** A digest over
        withheld content is a confirmation oracle; AC-16's negative test
        is that content side channels are sealed.
        """
        import json

        import psycopg

        from packages.spine.understand.runs import report_ref
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (db_util.TENANT,))
                cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                            "RETURNING card_id", (db_util.TENANT,))
                card = str(cur.fetchone()[0])
                cur.execute(
                    "INSERT INTO spine.reports (tenant_id, card_id, "
                    "source_channel, verification_tier, content_text, "
                    "provenance, intake_priority) VALUES (%s, %s, "
                    "'member_web', 'unverified', 'the north stair light is "
                    "out', '{}', 'normal') RETURNING report_id",
                    (db_util.TENANT, card))
                report = str(cur.fetchone()[0])
                cur.execute(
                    "INSERT INTO spine.ai_runs (tenant_id, card_id, step, "
                    "model_id, model_version, prompt_hash, input_refs, "
                    "output, source_refs, confidence) VALUES (%s, %s, 'u1', "
                    "'claude-haiku-4-5', '20251001', %s, %s, %s, %s, 0.8)",
                    (db_util.TENANT, card, b"\x01" * 32,
                     json.dumps([report_ref(report)]),
                     json.dumps({"rationale": "the fixture's reason"}),
                     json.dumps([report_ref(report)])))

            got = self.client.get(f"/api/console/cards/{card}/evidence")
            self.assertEqual(got.status_code, 200)
            body = got.json()
            self.assertEqual(len(body), 1, "the endpoint returned nothing, "
                                           "so the withholding half below "
                                           "would prove nothing")
            self.assertFalse(body[0]["evidence_withheld"])
            self.assertEqual(body[0]["model_id"], "claude-haiku-4-5",
                             "the PINNED MODEL is what lets an operator "
                             "know which one said it")
            self.assertIsNotNone(body[0]["claim"])
            self.assertIsNotNone(body[0]["prompt_hash"])

            with conn.cursor() as cur:
                cur.execute("UPDATE spine.reports SET shield_level = "
                            "'elevated' WHERE report_id = %s", (report,))

            after = self.client.get(f"/api/console/cards/{card}/evidence")
            self.assertEqual(after.status_code, 200)
            row = after.json()
            self.assertEqual(len(row), 1, "the row VANISHED on elevation — "
                                          "an operator is told this card has "
                                          "no evidence, not that they may "
                                          "not see it")
            self.assertTrue(row[0]["evidence_withheld"])
            self.assertIsNone(row[0]["claim"])
            self.assertIsNone(row[0]["prompt_hash"],
                              "the digest survived the withholding at the "
                              "EDGE — a confirmation oracle over elevated "
                              "content, served over HTTP")


if __name__ == "__main__":
    unittest.main()

