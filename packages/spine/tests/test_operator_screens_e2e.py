"""THE FOUR OPERATOR SCREENS, END TO END: the real components against the real
API, on the fictional campus (operator-screens-1; ruling 147; the testing
doctrine's primary verdict).

**WHAT RUNS.** The real app under uvicorn in a thread, on loopback and an
ephemeral port, over a real database under this worker's id. Then
`npx vitest run --config vitest.e2e.config.ts` in `web/` as a subprocess, one
story per test method, told the origin, the seat credentials and the ids by
environment. `web/e2e/operator-screens.e2e.tsx` renders the real `Handoffs`,
`Storm`, `Appeals` and `Confessions` in jsdom and performs each act through the
real controls (type, select, Space-hold on `HOLD_MS`). Its `fetch` shim adds the
origin and the session cookie from the real login route and answers nothing.

**WHAT EACH STORY HOLDS.** On the screen: the before-state, the sent request
against the real answer, the after-state from the re-read, focus on the result,
and a real refusal rendered from the real store. Back here: one beat, then the
record, then the export verified by the published verifier in its own process.

**NODE OR `web/node_modules` MISSING FAILS LOUDLY, NEVER SKIPS.** A module whose
tests all skip exits 0 and prints green. CI's gate legs already install node
and run `npm ci`; `setUpClass` refuses without them.

**NOT WALKED, EACH NAMED.** A real browser, real assistive technology, and the
unknown-outcome paths: the shim may not fail a request, so a rejected fetch is
the vitest witnesses' (`web/src/console/*.test.tsx`). The story does replay one
claim's own body against the real store, which is what those paths rely on.
"""
import json
import os
import pathlib
import shutil
import socket
import subprocess
import tempfile
import threading
import time
import unittest

os.environ.setdefault("SPINE_SESSION_SECRET", "test-session-secret")

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.appeal import open_appeal  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import stranger_capture as capture  # noqa: E402,F401
# Modules, not classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_journey_2_operator_accepts as j2  # noqa: E402,E501
from packages.spine.tests import test_living_loop as loop  # noqa: E402
from packages.spine.tests.test_proof_export import (  # noqa: E402
    _generate_local_tsa)
from packages.spine.understand.health_store import (  # noqa: E402
    DbProviderHealth)
from packages.spine.window import assemble_window  # noqa: E402

T1, NOW, DESK, HALL, ANNEX = (loop.T1, loop.NOW, loop.DESK, loop.HALL,
                              loop.ANNEX)
SEAT, SECOND_SEAT = loop.SEAT, loop.OTHER_SEAT
WEB = pathlib.Path(__file__).resolve().parents[3] / "web"


class OperatorScreensEndToEnd(unittest.TestCase):
    _sign_in = loop.LivingLoop._sign_in
    _report = loop.LivingLoop._report
    _notice_of = loop.LivingLoop._notice_of
    _skeptic = loop.LivingLoop._skeptic
    _card = j2.OperatorAccepts._card

    @classmethod
    def setUpClass(cls):
        missing = [what for what, there in (
            ("node", shutil.which("node")), ("npx", shutil.which("npx")),
            ("web/node_modules", (WEB / "node_modules").is_dir())) if not there]
        if missing:
            raise AssertionError(
                f"missing {missing}: this module drives the real components "
                "and refuses rather than skips (run `npm ci` in web/)")
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        import uvicorn
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        # THE CAMPUS — journey 2's, only what these stories need.
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (C2-1)',"
                "'2026-08-13','the living-loop campus')", (loop.RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, loop.RELEASE, ontology,
                 '{"source":"synthetic fixture","ingestion_run":"e2e"}'))
            for node, kind, label in ((HALL, "space", "Loop Hall"),
                                      (ANNEX, "space", "Loop Annex"),
                                      (DESK, "duty_seat", "Loop Facilities")):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,%s,%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, loop.RELEASE, ontology, node, kind, label))
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                "ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance, attrs) VALUES "
                "(%s,%s,%s,'route_to',%s,%s,'asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}',"
                "'{\"issue_class\":\"utility.electric_power\"}')",
                (T1, loop.RELEASE, ontology, HALL, DESK))
            for ref, endpoint in loop.EP.items():
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                    "'sis.housing',%s,%s)",
                    (T1, ref, HALL, NOW - j2.timedelta(days=30),
                     NOW - j2.timedelta(hours=1), NOW))
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'sms',%s,'sis.contacts',"
                    "%s,%s)",
                    (T1, ref, endpoint, NOW - j2.timedelta(hours=1), NOW))
            cur.execute("UPDATE spine.tenants SET timezone = %s "
                        "WHERE tenant_id = %s", ("America/Los_Angeles", T1))
            cur.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                        "contact_ref) VALUES (%s, %s)", (T1, j2.ONCALL))
        # THE REAL SERVER, on loopback and a port the kernel picks.
        sock = socket.socket()
        sock.bind(("127.0.0.1", 0))
        cls.port = sock.getsockname()[1]
        server = uvicorn.Server(uvicorn.Config(app, log_level="warning"))
        thread = threading.Thread(target=server.run,
                                  kwargs={"sockets": [sock]}, daemon=True)
        thread.start()

        def stop():
            server.should_exit = True
            thread.join(30)
            sock.close()
        cls.addClassCleanup(stop)
        deadline = time.monotonic() + 60
        while not server.started:
            if time.monotonic() > deadline:
                raise AssertionError("the real app did not start under uvicorn")
            time.sleep(0.1)
        # ONE AUTHORITY FOR THE CLASS. The chain is the campus's: an export
        # carries anchors from earlier stories' beats, and a stranger pins one
        # CA. The first cut minted one per test, and the verifier refused it.
        tsa = tempfile.mkdtemp(prefix="libration-operator-screens-tsa-")
        cls.addClassCleanup(shutil.rmtree, tsa, True)
        _generate_local_tsa(tsa)
        signer, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
        cls.sign = staticmethod(signer)
        cls.ca = os.path.join(tsa, "ca.crt")

    def setUp(self):
        self.window, unconfigured = assemble_window(self.conn, tenant_id=T1)
        self.assertIsNone(unconfigured)

    # ── the worker's clock, and the one way the web runs ────────────────
    def _beat(self, answers=None):
        mind = answers and worker.Understanding(
            call=lambda step, prompt, on_progress: answers(step),
            prompts_for=loop._scripted_prompt,
            model_for=lambda step: ("stub-model", "v0"),
            taxonomy_release="issue-taxonomy/v0", window_at=self.window,
            health=DbProviderHealth(
                lambda: psycopg.connect(db_util.DSN, autocommit=True)))
        out = worker.beat(self.conn, tenant_id=T1, adapter=loop.FakeWire(),
                          understanding=mind, sign=self.sign,
                          window_at=self.window, now=NOW)
        self.assertEqual(out["errors"], {}, out)
        return out

    def _story(self, story, **ids):
        """One story through the real components. Fictional seats and ids
        only. Exactly one test must pass: an all-skip exits 0 and says nothing."""
        env = {**os.environ, "E2E_STORY": story,
               "E2E_ORIGIN": f"http://127.0.0.1:{self.port}",
               "E2E_SEAT": SEAT, "E2E_SECOND_SEAT": SECOND_SEAT,
               "E2E_PASSWORD": loop.PW,
               **{f"E2E_{k.upper()}": v for k, v in ids.items()}}
        run = subprocess.run(
            ["npx", "vitest", "run", "--config", "vitest.e2e.config.ts"],
            cwd=WEB, env=env, capture_output=True, text=True, timeout=540)
        said = run.stdout + run.stderr
        self.assertEqual(run.returncode, 0, said[-6000:])
        self.assertRegex(said, r"Tests\s+1 passed \(1\)", said[-6000:])

    def _events(self, card, literal):
        with self.conn.cursor() as cur:
            cur.execute("SELECT actor_type, actor_ref, payload FROM spine.events "
                        "WHERE tenant_id = %s AND card_id = %s AND literal = %s "
                        "ORDER BY seq", (T1, card, literal))
            return cur.fetchall()

    # ── THE STORIES ─────────────────────────────────────────────────────
    def test_a_seat_CLAIMS_an_emergency_handoff_from_the_console(self):
        made = self.client.post("/api/reports", json={
            "content_text": "There is a fire near the fictional library annex"})
        self.assertEqual(made.status_code, 200, made.text)
        report, card = made.json()["report_id"], made.json()["card_id"]
        self.assertEqual(self.client.post(
            f"/api/reports/{report}/deflection-rendered").status_code, 200)
        self._beat()
        self._beat()
        with self.conn.cursor() as cur:
            cur.execute("SELECT episode_id, owner_operator_id FROM "
                        "spine.emergency_handoffs WHERE tenant_id = %s AND "
                        "card_id = %s", (T1, card))
            episode, owner = cur.fetchone()
        self.assertIsNone(owner, "the beat claimed what a person must")

        self._story("handoff", episode=str(episode), card=card)

        with self.conn.cursor() as cur:
            cur.execute("SELECT o.handle FROM spine.emergency_handoffs h JOIN "
                        "spine.operators o ON o.tenant_id = h.tenant_id AND "
                        "o.operator_id = h.owner_operator_id WHERE "
                        "h.tenant_id = %s AND h.episode_id = %s", (T1, episode))
            self.assertEqual(cur.fetchone()[0], SEAT)
        self._beat()
        self.assertTrue(self._skeptic(card, self.ca))

    def test_a_seat_RATIFIES_what_the_machine_would_not_finish(self):
        card = self._report("The lights are out in Loop Hall and in the Loop "
                            "Annex next door.")
        self._beat(j2.AMBIGUOUS)
        self.assertEqual(self._card(card)[0], "triage_review")

        self._story("ratify", card=card, hall=HALL, annex=ANNEX)

        self.assertEqual(self._card(card)[0], "triaged")
        self._beat()
        self.assertEqual(self._card(card), ("active", "owner_assigned"))
        self._beat()    # the fold: the beat that routes stages the seal
        [(actor_type, actor, payload)] = self._events(card, "claim.ratified")
        self.assertEqual((actor_type, actor), ("human", SEAT))
        self.assertIs(payload["safety_adjacent"], False)
        self.assertEqual(payload["entities"], [HALL])
        [(routed_by, _, routed)] = self._events(card, "route.resolved")[:1]
        self.assertEqual((routed_by, routed["owner_ref"]), ("system_job", DESK))
        self.assertTrue(self._skeptic(card, self.ca))

    def test_a_seat_ANSWERS_an_appeal_from_the_console(self):
        opened = open_appeal(self.conn, tenant_id=T1, by="fictional@example.edu",
                             words="the notice about the hall never reached me")
        card = opened["card_id"]

        self._story("appeal", appeal=opened["appeal_id"], card=card)

        self._beat()
        [(actor_type, actor, payload)] = self._events(card, "appeal.answered")
        self.assertEqual((actor_type, actor), ("human", SEAT))
        self.assertEqual(payload["outcome"], "covered")
        self.assertEqual(payload["appeal_id"], opened["appeal_id"])
        self.assertNotIn("policy", payload)
        self.assertTrue(self._skeptic(card, self.ca))

    def test_a_seat_AUTHORIZES_a_confession_it_does_not_sign(self):
        card = self._report("The east corridor of Loop Hall lost power and "
                            "the exit signs are dark.")
        self._beat(loop._confident)
        notice, _ = self._notice_of(card)
        self._sign_in(SEAT)
        self.assertEqual(self.client.post(
            f"/api/console/notices/{notice}/approve",
            json={"reason": "the corridor must be told"}).status_code, 200)
        self._beat()
        with self.conn.cursor() as cur:
            cur.execute("SELECT event_id FROM spine.events WHERE tenant_id = %s "
                        "AND card_id = %s AND literal = 'notice.approved'",
                        (T1, card))
            approved = str(cur.fetchone()[0])
        for harmed in ([], [loop.OKAFOR]):
            r = self.client.post(f"/api/console/cards/{card}/corrections", json={
                "reason": f"the west stair was dark as well ({len(harmed)})",
                "corrects_event_id": approved, "corrects_notice_id": notice,
                "harmed_recipients": harmed})
            self.assertEqual(r.status_code, 200, r.text)
            self._beat()
        with self.conn.cursor() as cur:
            cur.execute("SELECT event_id FROM spine.events WHERE tenant_id = %s "
                        "AND card_id = %s AND literal = 'correction.issued' "
                        "ORDER BY seq", (T1, card))
            nobody, harm = [str(row[0]) for row in cur.fetchall()]

        self._story("confession", card=card, nobody=nobody, harm=harm)

        with self.conn.cursor() as cur:
            cur.execute("SELECT n.state, a.approver_ref FROM spine.notices n "
                        "JOIN spine.approvals a ON a.tenant_id = n.tenant_id "
                        "AND a.approval_id = n.approval_id WHERE n.tenant_id = "
                        "%s AND n.correction_event_id = %s", (T1, harm))
            [(state, approver)] = cur.fetchall()
        self.assertEqual(state, "approved")
        self.assertEqual(approver, SEAT, "the apology carries the posting seat")
        self.assertNotEqual(approver, SECOND_SEAT)
        self._beat()
        events = self._skeptic(card, self.ca)
        self.assertIn("correction.issued", [e["literal"] for e in events])


if __name__ == "__main__":
    print(json.dumps({"module": __name__}))
    unittest.main()
