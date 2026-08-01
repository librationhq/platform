# G-12 pass 2 — the typed API edge over the live store. The TestClient
# exercises the REAL FastAPI app against the REAL migration-zero DB —
# the same Docker protocol as test_intake, run SEQUENTIALLY (each class
# owns the container for its lifetime; start_db force-removes any prior).
import pathlib
import sys
import unittest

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
            "content_text": "A forged-provenance attempt.",
            "provenance": {"source": "member_web", "chain": "direct"}})
        self.assertEqual(r.status_code, 422,
                         "the member edge must refuse client-asserted "
                         "tier/channel outright")

    def test_channel_and_tier_are_server_derived(self):
        r = self.client.post("/api/reports", json={
            "reporter_ref": "member-vik@example.edu",
            "content_text": "The lecture-hall projector will not wake.",
            "provenance": {"source": "member_web", "chain": "direct"}})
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

    def test_typed_report_lands_through_the_api(self):
        r = self.client.post("/api/reports", json={
            "reporter_ref":"member-noor@example.edu",
            "content_text":"The accessible door button by the cafe "
                            "does not respond.",
            "provenance": {"source": "member_web", "chain": "direct"}})
        self.assertEqual(r.status_code, 200, r.text)
        body = r.json()
        self.assertIn("card_id", body)
        self.assertFalse(body["emergency_redirect"])

    def test_emergency_text_returns_redirect_flag(self):
        r = self.client.post("/api/reports", json={
            "reporter_ref":"member-ada@example.edu",
            "content_text":"Hay humo y una persona atrapada en el "
                            "ascensor.",
            "provenance": {"source": "member_web",
                           "chain": "direct"}})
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
            "content_text": "x",
            "provenance": {"source": "member_web", "chain": "direct"}})
        self.assertEqual(r.status_code, 422,
                         "the typed edge refuses client-asserted tiers at "
                         "the schema, before any store write")

    def test_empty_content_is_refused(self):
        # Everything else valid, so the 422 is attributable to the empty
        # content alone — never a vacuous pass.
        r = self.client.post("/api/reports", json={
            "reporter_ref": "member-quinn@example.edu",
            "content_text": "",
            "provenance": {"source": "member_web", "chain": "direct"}})
        self.assertEqual(r.status_code, 422)

    def test_deflection_seal_stages_at_confirmed_render(self):
        # §5.8 + the pass-2 design note: redirect.deflection_sealed stages
        # ONLY when the surface confirms the deflection rendered — a seal
        # for an unshown surface is a false event.
        r = self.client.post("/api/reports", json={
            "reporter_ref":"member-iris@example.edu",
            "content_text":"There is a fire in the trash can outside "
                            "the west stairwell.",
            "provenance": {"source": "member_web",
                           "chain": "direct"}})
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

    def test_deflection_seal_survives_concurrency(self):
        # The leg-3 door's F1 (P2, reproduced): the check-then-insert
        # raced — two barrier-synced callers both sealed, and the
        # duplicate entered the INSERT-only chain. The cure serializes
        # per card (FOR UPDATE); this test is the contention proof.
        import threading
        r = self.client.post("/api/reports", json={
            "reporter_ref":"member-lena@example.edu",
            "content_text":"Smoke is coming from the loading dock "
                            "vents.",
            "provenance": {"source": "member_web",
                           "chain": "direct"}})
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
            "content_text":"The corridor recycling bin is overflowing.",
            "provenance": {"source": "member_web",
                           "chain": "direct"}})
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


if __name__ == "__main__":
    unittest.main()
