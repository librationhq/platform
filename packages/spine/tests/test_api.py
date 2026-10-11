# G-12 pass 2 — the typed API edge over the live store. The TestClient
# exercises the REAL FastAPI app against the REAL migration-zero DB —
# the same Docker protocol as test_intake, run SEQUENTIALLY (each class
# owns the container for its lifetime; start_db force-removes any prior).
import logging
import pathlib
import subprocess
import sys
import time
import unittest
import uuid
from unittest import mock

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

    def test_exact_leading_hit_reaches_priority_then_confirmed_deflection(self):
        # Real intake and rendering acknowledgement, never a manually staged
        # seal. TestClient proves this contract, not visual browser rendering.
        import psycopg
        from packages.spine.intake.tripwire import TRIPWIRE_VERSION

        def state(body):
            with psycopg.connect(db_util.DSN, autocommit=True) as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                                (db_util.TENANT,))
                    cur.execute(
                        "SELECT r.intake_priority, c.overlay FROM spine.reports r "
                        "JOIN spine.cards c USING (tenant_id, card_id) "
                        "WHERE r.report_id = %s::uuid", (body["report_id"],))
                    priority, overlay = cur.fetchone()
                    cur.execute(
                        "SELECT literal, payload FROM spine.event_staging "
                        "WHERE card_id = %s::uuid", (body["card_id"],))
                    return priority, overlay, cur.fetchall()

        for fragment, hit in (("xgas", True), ("gas", True), ("gasket", False)):
            with self.subTest(fragment=fragment):
                response = self.client.post("/api/reports", json={
                    "reporter_ref": f"member-{fragment}@example.edu",
                    "content_text": f"I smell {fragment} in the basement"})
                self.assertEqual(response.status_code, 200, response.text)
                body = response.json()
                self.assertEqual(body["disposition"], "admitted")
                self.assertEqual(body["emergency_redirect"], hit)
                priority, overlay, events = state(body)
                self.assertEqual(priority, "tripwire_lexicon" if hit else "normal")
                self.assertEqual(overlay, "engaged" if hit else "none")
                self.assertEqual([payload["tripwire"] for literal, payload in events
                                  if literal == "report.received"],
                                 [{"version": TRIPWIRE_VERSION, "hit": hit}])
                self.assertEqual(sum(literal == "redirect.deflection_sealed"
                                     for literal, _ in events), 0)
                route = f"/api/reports/{body['report_id']}/deflection-rendered"
                first = self.client.post(route)
                self.assertEqual(first.status_code, 200 if hit else 409, first.text)
                if hit:
                    self.assertFalse(first.json()["already_sealed"])
                    second = self.client.post(route)
                    self.assertEqual(second.status_code, 200, second.text)
                    self.assertTrue(second.json()["already_sealed"])
                _, overlay, events = state(body)
                self.assertEqual(overlay, "contact_attempted" if hit else "none")
                self.assertEqual(sum(literal == "redirect.deflection_sealed"
                                     for literal, _ in events), int(hit))

    def test_exact_leading_hit_redirects_while_queued_without_a_card(self):
        from packages.spine.intake.damper import ADMISSION
        for i in range(ADMISSION["unverified_per_window"] + 2):
            response = self.client.post("/api/reports", json={
                "reporter_ref": f"member-anchor-q{i}@example.edu",
                "content_text": f"Ordinary queued submission {i}."})
            self.assertEqual(response.status_code, 200, response.text)
        for fragment, hit in (("xgas", True), ("fire", True), ("gasket", False)):
            with self.subTest(fragment=fragment):
                response = self.client.post("/api/reports", json={
                    "reporter_ref": f"member-queued-{fragment}@example.edu",
                    "content_text": f"A report about {fragment} in the basement"})
                self.assertEqual(response.status_code, 200, response.text)
                body = response.json()
                self.assertEqual(body["disposition"], "queued")
                self.assertEqual(body["emergency_redirect"], hit)
                self.assertIsNone(body["card_id"])
                self.assertIsNone(body["report_id"])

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

    # ── U2f: THE VALIDATION HANDLER, CURED AT THE ROOT ───────────────────────
    # Doors 4455 A1–A5/A8, 4447 A5–A6, 4449 A4. One handler answers every
    # validation refusal on the app. The report route keeps U2b's fixed 422,
    # which landed with no test until this one. Every other route's list
    # carries nothing the caller sent. Both hold under a root_path, where
    # the raw path carries the prefix and the old literal match missed.

    def _intake_rows(self):
        """Every row the report route can write, counted for this tenant."""
        import psycopg
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (db_util.TENANT,))
                cur.execute(
                    "SELECT (SELECT count(*) FROM spine.reports WHERE "
                    "tenant_id = %s), (SELECT count(*) FROM spine.cards "
                    "WHERE tenant_id = %s), (SELECT count(*) FROM "
                    "spine.event_staging WHERE tenant_id = %s), (SELECT "
                    "count(*) FROM spine.intake_overflow WHERE tenant_id = %s)",
                    (db_util.TENANT,) * 4)
                return cur.fetchone()

    def test_every_bad_REPORT_body_gets_the_fixed_422_under_a_root_path_too(
            self):
        """A NUL, a lone surrogate (as raw invalid UTF-8 and as a `\\ud800`
        escape) in each text field, an extra field and malformed JSON. Each
        one gets exactly U2b's body, with no piece of the input in the
        answer or in any log line, no connection opened and no row written.
        Under `root_path="/spine"` with the prefixed URL, the literal
        `request.url.path` match missed: the NUL came back echoed in
        FastAPI's list and the surrogate answered 500."""
        from fastapi.testclient import TestClient
        import packages.spine.api.app as api
        probes = (
            (b'{"content_text":"x\\u0000u2f-r-nul"}', "u2f-r-nul"),
            (b'{"content_text":"ok","reporter_ref":"u2f-r-nulref\\u0000"}',
             "u2f-r-nulref"),
            (b'{"content_text":"x\xed\xa0\x80u2f-r-raw"}', "u2f-r-raw"),
            (b'{"content_text":"ok","reporter_ref":"\xed\xa0\x80u2f-r-rawref"}',
             "u2f-r-rawref"),
            (b'{"content_text":"x\\ud800u2f-r-esc"}', "u2f-r-esc"),
            (b'{"content_text":"ok","reporter_ref":"\\ud800u2f-r-escref"}',
             "u2f-r-escref"),
            (b'{"content_text":"ok","u2f-r-extra":"\\ud800u2f-r-extraval"}',
             "u2f-r-extra"),
            (b'{"content_text":"u2f-r-json",', "u2f-r-json"),
        )
        for root_path in ("", "/spine"):
            client = TestClient(api.app, raise_server_exceptions=False,
                                root_path=root_path)
            for raw, mark in probes:
                with self.subTest(root_path=root_path, mark=mark):
                    before = self._intake_rows()
                    with mock.patch.object(api, "_conn",
                                           wraps=api._conn) as opened, \
                            self.assertLogs(level="DEBUG") as logs:
                        logging.getLogger(__name__).debug("probe")
                        r = client.post(
                            root_path + "/api/reports", content=raw,
                            headers={"content-type": "application/json"})
                    self.assertEqual(r.status_code, 422, r.text)
                    self.assertEqual(r.json(),
                                     {"detail": "Invalid report input."})
                    self.assertNotIn(mark, r.text,
                                     "the refusal echoed the input")
                    self.assertNotIn(mark, "\n".join(logs.output),
                                     "a log line echoed the input")
                    self.assertFalse(opened.called, "a refused body opened "
                                     "a database connection")
                    self.assertEqual(self._intake_rows(), before,
                                     "a refused body wrote a row")

    def test_a_CONSOLE_routes_422_carries_nothing_the_caller_sent(self):
        """Door 4449 A4: every route but the two fixed ones answered FastAPI's
        default, pydantic's `input` included. The console routes inherit the
        app's handler. `GET /api/console/cards/{card_id}/notices` echoed a
        malformed id (as `input`, and one character of it in `uuid_parsing`'s
        `msg`). The sign-in route echoed the whole body, password included,
        when the handle was missing, and the password alone when it was too
        long. That route's docstring says the plaintext "never leaves this
        request"."""
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        probes = (
            ("GET", "/api/console/cards/u2f-console-card/notices", None,
             "u2f-console-card"),
            ("POST", "/api/console/session/login",
             {"password": "u2f-console-secret"}, "u2f-console-secret"),
            ("POST", "/api/console/session/login",
             {"handle": "u2f-seat", "password": "u2f-long" + "x" * 300},
             "u2f-long"),
        )
        for root_path in ("", "/spine"):
            client = TestClient(app, raise_server_exceptions=False,
                                root_path=root_path)
            for method, path, body, mark in probes:
                with self.subTest(root_path=root_path, path=path, mark=mark):
                    r = client.request(method, root_path + path, json=body)
                    self.assertEqual(r.status_code, 422, r.text)
                    self.assertNotIn(mark, r.text,
                                     "the refusal echoed the input")
                    detail = r.json()["detail"]
                    self.assertTrue(detail, r.text)
                    for err in detail:
                        self.assertEqual(set(err), {"type", "loc", "msg"},
                                         f"not only the server's own: {err}")
                    # no validator of ours refused these, so no message is
                    # pydantic's (uuid_parsing's quotes a character of the id)
                    self.assertEqual({e["msg"] for e in detail},
                                     {"Invalid input."}, r.text)

    def test_the_OPENAPI_document_declares_the_answers_the_wire_gives(self):
        """Doors 4447 A5, 4455 A4: both fixed-body routes advertised FastAPI's
        `422 HTTPValidationError`. The report route's 422 and the webhook's
        400 are now declared as `Refusal`, and the webhook no longer
        advertises the 422 it never answers. Every other route's generated
        422 is the list whose required keys are exactly the three the
        handler sends."""
        from packages.spine.api.app import app
        doc = app.openapi()
        refusal = {"$ref": "#/components/schemas/Refusal"}
        report = doc["paths"]["/api/reports"]["post"]["responses"]
        sms = doc["paths"]["/webhooks/sms/inbound"]["post"]["responses"]
        self.assertEqual(
            report["422"]["content"]["application/json"]["schema"], refusal)
        self.assertEqual(
            sms["400"]["content"]["application/json"]["schema"], refusal)
        self.assertNotIn("422", sms, "the webhook still advertises a 422 it "
                                     "never answers")
        # Door 4950 A6: a provider drops a reply carried by a non-2xx, so the
        # outbound seam's contract is stated where its builder reads it.
        contract = (
            "The outbound seam sends the reply of every answer that carries "
            "one, 2xx or 503: a 503 whose reply does not reach the wire drops "
            "the standing 911 line, so the wire gate's acceptance must check "
            "that the adapter sends it. The provider must receive a 2xx that "
            "carries the reply, or the reply goes out through the provider's "
            "send API; this route's status is for the seam, never for the "
            "provider.")
        self.assertIn(contract, sms["503"]["description"])
        self.assertIn(contract, " ".join(
            doc["paths"]["/webhooks/sms/inbound"]["post"]["description"]
            .split()), "the route's docstring does not state the contract")
        schemas = doc["components"]["schemas"]
        self.assertEqual(schemas["Refusal"]["properties"],
                         {"detail": {"type": "string", "title": "Detail"}})
        self.assertEqual(sorted(schemas["ValidationError"]["required"]),
                         ["loc", "msg", "type"])

    # ── J1: THE TWO INTAKE DOORS WHEN THE WORLD OR THE BODY FAILS ──────────
    # Witness 4936's P1-a, P2-b and P3 (2026-10-11). Failure modes, written
    # before the cure: (1) the database down answers 500 on both doors and
    # the SMS sender gets no reply, so no 911 line; (2) the answer echoes or
    # logs the body; (3) the answer says "received" when nothing was saved;
    # (4) the catch is wider than the submit, so a report that DID land is
    # told nothing was saved; (5) a whitespace-only or zero-width body
    # answers 500; (6) the tripwire reply says "received" twice.

    #: The 503 sentences, pinned whole.
    UNRECORDED_WEB = (
        "The report could not be recorded right now; nothing was saved. "
        "Please try again in a few minutes. If this is an emergency, call "
        "911 or campus safety now.")
    UNRECORDED_SMS = (
        "If this is an emergency, call 911 or campus safety now — do not "
        "wait for this channel. Your message could not be recorded right "
        "now; nothing was saved. Please send it again in a few minutes.")

    def _restart_db(self):
        """The class's server started again and answering, for the tests
        after this one; returns the intake rows once it answers. A refused
        connect is retried, as `test_worker_seams`' `_mark` does."""
        import psycopg
        subprocess.run(["docker", "start", db_util.CONTAINER],
                       capture_output=True, timeout=120)
        for _ in range(120):
            try:
                return self._intake_rows()
            except psycopg.OperationalError:
                time.sleep(0.5)
        self.fail("the database never came back")

    def test_a_STOPPED_database_answers_503_with_the_911_line_and_saves_nothing(
            self):
        """P1-a (drive D4.2): with the database down, both doors answered
        500, and the SMS sender got no reply and so no 911 line. Now each
        answers 503 with a fixed body: the SMS reply leads with
        `SMS_EMERGENCY_REDIRECT`, neither says "received", nothing of the
        body reaches the answer or a log line at DEBUG, and no row exists
        once the server is back. The server is STOPPED (`docker stop`, as
        `test_worker_seams` F5 does), not a wrong DSN."""
        from fastapi.testclient import TestClient
        import packages.spine.api.app as api
        before = self._intake_rows()
        self.addCleanup(self._restart_db)
        stopped = subprocess.run(["docker", "stop", db_util.CONTAINER],
                                 capture_output=True, text=True, timeout=120)
        self.assertEqual(stopped.returncode, 0, stopped.stderr)
        quiet = TestClient(api.app, raise_server_exceptions=False)
        with self.assertLogs(level="DEBUG") as logs:
            logging.getLogger(__name__).debug("probe")
            web = quiet.post("/api/reports", json={
                "reporter_ref": "member-j1-dead@example.edu",
                "content_text": "j1-dead-web The Loop Hall lift is stuck."})
            sms = quiet.post("/webhooks/sms/inbound", json={
                "from_number": "+15550149",
                "body": "j1-dead-sms There is a fire in the west stairwell."})
        self.assertEqual(web.status_code, 503, web.text)
        self.assertEqual(web.json(), {"detail": self.UNRECORDED_WEB})
        self.assertEqual(sms.status_code, 503, sms.text)
        self.assertEqual(sms.json(), {"reply": self.UNRECORDED_SMS})
        self.assertTrue(sms.json()["reply"].startswith(
            api.SMS_EMERGENCY_REDIRECT + " "), sms.text)
        for answer in (web.text, sms.text):
            self.assertNotIn("received", answer,
                             "it said received when nothing was saved")
        for said in (web.text, sms.text, "\n".join(logs.output)):
            self.assertNotIn("j1-dead", said, "the body was echoed or logged")
        self.assertNotIn("15550149", "\n".join(logs.output),
                         "the sender's number reached the log")
        self.assertEqual(self._restart_db(), before,
                         "a row was written while the database was down")
        doc = api.app.openapi()
        for path, model in (("/api/reports", "Refusal"),
                            ("/webhooks/sms/inbound", "SmsUnrecorded")):
            self.assertEqual(
                doc["paths"][path]["post"]["responses"]["503"]["content"]
                ["application/json"]["schema"],
                {"$ref": f"#/components/schemas/{model}"},
                f"{path} answers a 503 its OpenAPI document does not declare")

    def test_a_world_failure_AFTER_the_report_landed_is_never_told_nothing_was_saved(
            self):
        """Failure mode 4. The connection is closed on the way out of the
        real `submit_report`, after its transaction committed, so the
        route's next read fails with `OperationalError`. "Nothing was saved"
        would be false: the answer stays the 500 and the report is there."""
        from fastapi.testclient import TestClient
        import packages.spine.api.app as api
        real = api.submit_report

        def landed_then_lost(conn, **kw):
            out = real(conn, **kw)
            conn.close()
            return out
        quiet = TestClient(api.app, raise_server_exceptions=False)
        before = self._intake_rows()
        with mock.patch.object(api, "submit_report",
                               side_effect=landed_then_lost):
            r = quiet.post("/api/reports", json={
                "reporter_ref": "member-j1-lost@example.edu",
                "content_text": "The Loop Hall lounge light is out."})
        self.assertEqual(r.status_code, 500, r.text)
        self.assertNotIn("nothing was saved", r.text)
        self.assertEqual(self._intake_rows()[0], before[0] + 1,
                         "the report did not land, so this proves nothing")
        # The SMS door (door 4950 A3): nothing follows its submit inside the
        # block, so the failure is raised by the connection's own exit, after
        # the commit.
        import contextlib
        import psycopg
        real_conn = api._conn

        @contextlib.contextmanager
        def lost_on_the_way_out():
            with real_conn() as conn:
                yield conn
            raise psycopg.OperationalError("lost after the commit")
        before = self._intake_rows()
        with mock.patch.object(api, "_conn", lost_on_the_way_out):
            r = quiet.post("/webhooks/sms/inbound", json={
                "from_number": "+15550149",
                "body": "The Loop Hall lounge light is out."})
        self.assertEqual(r.status_code, 500, r.text)
        self.assertNotIn("nothing was saved", r.text)
        self.assertEqual(self._intake_rows()[0], before[0] + 1,
                         "the SMS report did not land, so this proves nothing")

    def test_a_ROW_shaped_error_inside_the_submit_stays_a_500_on_both_doors(
            self):
        """Door 4950 A2: the catch is `WORLD`, not `Exception`. An
        `IntegrityError` says something about the row, not the world, so
        "please try again" would be false; it stays the 500 on both doors."""
        import psycopg
        from fastapi.testclient import TestClient
        import packages.spine.api.app as api
        quiet = TestClient(api.app, raise_server_exceptions=False)
        with mock.patch.object(api, "submit_report", side_effect=(
                psycopg.IntegrityError("a row-shaped fixture failure"))):
            web = quiet.post("/api/reports", json={
                "content_text": "The Loop Hall lounge light is out."})
            sms = quiet.post("/webhooks/sms/inbound", json={
                "from_number": "+15550149",
                "body": "The Loop Hall lounge light is out."})
        self.assertEqual(web.status_code, 500, web.text)
        self.assertEqual(sms.status_code, 500, sms.text)

    def test_an_INVISIBLE_body_gets_each_doors_fixed_refusal_and_stores_nothing(
            self):
        """P2-b (drive D1.2): a whitespace-only or zero-width body passed the
        models, reached `damper._validate`'s `ValueError` and answered 500 on
        both doors. Each door's own fixed refusal answers now (the report
        route's 422, the webhook's 400), before any connection opens."""
        from fastapi.testclient import TestClient
        import packages.spine.api.app as api
        quiet = TestClient(api.app, raise_server_exceptions=False)
        for blank in (" ", "​", "\n\t"):
            for path, body, code, refusal in (
                    ("/api/reports", {"content_text": blank}, 422,
                     {"detail": "Invalid report input."}),
                    ("/webhooks/sms/inbound",
                     {"from_number": "+15550149", "body": blank}, 400,
                     {"detail": "Invalid inbound message."})):
                with self.subTest(path=path, blank=repr(blank)):
                    before = self._intake_rows()
                    with mock.patch.object(api, "_conn",
                                           wraps=api._conn) as opened:
                        r = quiet.post(path, json=body)
                    self.assertEqual(r.status_code, code, r.text)
                    self.assertEqual(r.json(), refusal)
                    self.assertFalse(opened.called, "a refused body opened "
                                     "a database connection")
                    self.assertEqual(self._intake_rows(), before,
                                     "a refused body wrote a row")

    def test_the_TRIPWIRE_reply_says_received_ONCE_pinned_WHOLE(self):
        """P3: the reply read "… Your report was still received. Your report
        was received." The journey test checks only `startswith`, and the
        tests that compare whole replies build them from the same constant,
        so the doubled sentence passed every one. Pinned here as text."""
        r = self.client.post("/webhooks/sms/inbound", json={
            "from_number": "+15550149",
            "body": "There is a fire in the west stairwell."})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json(), {
            "reply": "If this is an emergency, call 911 or campus safety "
                     "now — do not wait for this channel. Your report was "
                     "received.",
            "disposition": "admitted", "emergency_redirect": True})

    #: The consent 503s, pinned whole: the standing line first, then which
    #: act was not recorded and what to do about it.
    STOP_UNRECORDED = (
        "If this is an emergency, call 911 or campus safety now. Your STOP "
        "could not be recorded right now. Please send STOP again in a few "
        "minutes.")
    START_UNRECORDED = (
        "If this is an emergency, call 911 or campus safety now. Your START "
        "could not be recorded right now. Please send START again in a few "
        "minutes.")

    def _consent_rows(self, *endpoints):
        """The rows a STOP or START can write for these numbers."""
        import psycopg
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (db_util.TENANT,))
                cur.execute(
                    "SELECT (SELECT count(*) FROM spine.member_contacts "
                    "WHERE tenant_id = %s AND endpoint = ANY(%s)), (SELECT "
                    "count(*) FROM spine.channel_suppressions WHERE "
                    "tenant_id = %s AND endpoint = ANY(%s))",
                    (db_util.TENANT, list(endpoints)) * 2)
                return cur.fetchone()

    def test_a_STOPPED_database_answers_STOP_and_START_503_the_same_for_any_number(
            self):
        """STOP and START never reach `submit_report`: `_sms_consent` opens
        its own connection, so with the database down they answered 500 and
        the sender got no reply. Now each answers 503 with `SMS_SAFETY_LINE`
        first and a sentence saying the act was not recorded. The reply is
        the same text whether the number matched a member or not (the STOP
        confirmation's anti-oracle), and nothing is written."""
        import psycopg
        from fastapi.testclient import TestClient
        import packages.spine.api.app as api
        matched, stranger = "+15550141", "+15550148"
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (db_util.TENANT,))
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at) VALUES (%s, 'j1-consent-00', 'sms', %s, "
                    "'sis.contacts', now(), now())",
                    (db_util.TENANT, matched))
        before = (self._consent_rows(matched, stranger), self._intake_rows())
        self.addCleanup(self._restart_db)
        stopped = subprocess.run(["docker", "stop", db_util.CONTAINER],
                                 capture_output=True, text=True, timeout=120)
        self.assertEqual(stopped.returncode, 0, stopped.stderr)
        quiet = TestClient(api.app, raise_server_exceptions=False)
        with self.assertLogs(level="DEBUG") as logs:
            logging.getLogger(__name__).debug("probe")
            got = {(number, word): quiet.post("/webhooks/sms/inbound", json={
                       "from_number": number, "body": word})
                   for number in (matched, stranger)
                   for word in ("STOP", "START")}
        for number in ("15550141", "15550148"):
            self.assertNotIn(number, "\n".join(logs.output),
                             "a sender's number reached the log")
        for (number, word), r in got.items():
            with self.subTest(number=number, word=word):
                self.assertEqual(r.status_code, 503, r.text)
                self.assertEqual(r.json(), {"reply": self.STOP_UNRECORDED
                                            if word == "STOP" else
                                            self.START_UNRECORDED})
        for word in ("STOP", "START"):
            self.assertEqual(got[matched, word].text, got[stranger, word].text,
                             "the outage reply told a member's number apart "
                             "from a stranger's")
        intake = self._restart_db()
        self.assertEqual((self._consent_rows(matched, stranger), intake),
                         before, "a row was written while the database was "
                                 "down")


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

