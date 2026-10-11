"""GATE A FOR THE FAKE: the fictional deployment runs on the app login
(rulings 244 and 256 of 2026-10-11).

**WHAT THIS WITNESSES.** Ruling 244 brought Gate A forward for the fictional
campus: the running fake (its API, its worker, its console) connects as
0116's `spine_app` through a LOGIN the founder places, and Q-12's grantee,
the role allowed to assume `spine_console_reader`, is that app role. The
login's password is placed by him on the activation sheet (ruling 256) and
never enters the repository. This module rehearses his act on its own
throwaway database only (`ALTER ROLE spine_app LOGIN PASSWORD ...`, with a
password minted at run time and held in memory), points
`SPINE_DATABASE_URL` at that login, and walks one report on the living
loop's campus with every act of the fake on it.

**THE FAILURE MODES, WRITTEN BEFORE THE CODE** (ruling 99's doctrine):
  F1 the witness, or the routes it drives, run as the superuser or another
     BYPASSRLS role, so every green below would be about the wrong role:
     step 0, which asks the login AND each API module's own connection;
  F2 the console's queue and evidence reads cannot assume the reduced reader
     on the app login (0015 grants it to the migrating role only; Q-12):
     step 4, RED before the Q-12 grant;
  F3 the shipped worker entry cannot beat on the login: step 2;
  F4 an organ meets an RLS-empty campus and "succeeds" while moving nothing:
     steps 3 and 6 assert what MOVED, never only that nothing raised;
  F5 a STOP taken on the login is not honoured by a send made on the login:
     step 6;
  F6 the record the login wrote does not verify: step 7, the published
     verifier in its own process, with the CA and the head pinned.

**WHICH SIDE OF THE LINE.** The campus is SEEDED as the superuser
(`prepare_living_campus`: the roster, the graph and the clock are
activation's facts, not the fake's acts), and the witness READS as the
superuser. Every act of the fake (each route, each beat, the worker
process) runs on the login.

**WHAT THIS CANNOT DO.** The mind is the living loop's stub and both wires
are fakes; nothing leaves this machine. The sender's consent triggers (which
refuse a write unless the effective role is `spine_app`) are not on this
base, so STOP and the send are witnessed through what is: the SMS webhook's
consent and the dispatch organ's suppression. The intake damper's overflow
drain still DELETEs from `spine.intake_overflow`, which the app role may not
(INV-L's P2; unit OV-1 owns it), so no report here is queued past the cap.
No real deployment, account or campus is touched.
"""
import json
import os
import pathlib
import secrets
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import psycopg
from psycopg import sql

from packages.spine import worker
from packages.spine.tests import db_util
from packages.spine.tests import test_living_loop as loop
from packages.spine.tests.local_tsa import _generate_local_tsa
from packages.spine.understand.health_store import DbProviderHealth

REPO = pathlib.Path(__file__).resolve().parents[3]
VERIFIER = REPO / "verifier" / "verify_libration_export.py"
T1 = loop.T1


class TheFakeOnTheAppLogin(unittest.TestCase):
    # Borrowed, never inherited (journey 4's pattern): the living loop's
    # reads and its two route helpers. Each read runs on `self.conn`, the
    # superuser witness; each route runs on whatever the env names.
    _report = loop.LivingLoop._report
    _sign_in = loop.LivingLoop._sign_in
    _card_state = loop.LivingLoop._card_state
    _notice_of = loop.LivingLoop._notice_of
    _rows = loop.LivingLoop._rows

    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ)
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        loop.prepare_living_campus(cls)
        cls.addClassCleanup(cls.conn.close)
        # THE FOUNDER'S GATE A ACT, rehearsed on this throwaway database.
        # ponytail: the password lives in this process's memory only; the
        # real one is his, placed on the activation sheet (ruling 256).
        password = secrets.token_hex(16)
        with cls.conn.cursor() as cur:
            cur.execute(sql.SQL("ALTER ROLE spine_app LOGIN PASSWORD {}")
                        .format(sql.Literal(password)))
        cls.app_dsn = (f"postgresql://spine_app:{password}@127.0.0.1:"
                       f"{db_util.PORT}/postgres")
        os.environ["SPINE_DATABASE_URL"] = cls.app_dsn
        cls.app = worker._connect(cls.app_dsn, T1)
        cls.addClassCleanup(cls.app.close)
        cls.tsa = tempfile.mkdtemp(prefix="libration-app-login-tsa-")
        cls.addClassCleanup(shutil.rmtree, cls.tsa, True)
        _generate_local_tsa(cls.tsa)
        cls.ca_path = os.path.join(cls.tsa, "ca.crt")
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": cls.tsa})
        cls.sign = staticmethod(sign)  # a bare function would bind to self

    def _beat(self, wire):
        """One beat of the real worker on the LOGIN's connection, with the
        living loop's stub mind and a durable breaker built on the login."""
        return worker.beat(
            self.app, tenant_id=T1, adapter=wire, sign=self.sign,
            now=loop.NOW, understanding=worker.Understanding(
                call=lambda step, prompt, on_progress: loop._confident(step),
                prompts_for=loop._scripted_prompt,
                model_for=lambda step: ("stub-model", "v0"),
                taxonomy_release="issue-taxonomy/v0",
                window_at=lambda now: "business_hours",
                health=DbProviderHealth(lambda: psycopg.connect(
                    self.app_dsn, autocommit=True))))

    def test_the_FAKE_walks_one_report_end_to_end_on_the_APP_LOGIN(self):
        # 0 (F1): the connection IS the app role, and row security binds it.
        with psycopg.connect(self.app_dsn, autocommit=True) as probe:
            self.assertEqual(probe.execute(
                "SELECT current_user, session_user, rolsuper, rolbypassrls "
                "FROM pg_roles WHERE rolname = session_user").fetchone(),
                ("spine_app", "spine_app", False, False))
            self.assertEqual(probe.execute(
                "SELECT count(*) FROM spine.tenants").fetchone()[0], 0,
                "a login with no tenant context still reads a campus: row "
                "security does not bind it, so nothing below means anything")
        self.assertEqual(self.app.execute(
            "SELECT count(*) FROM spine.tenants WHERE tenant_id = %s",
            (T1,)).fetchone()[0], 1)
        # ...and the ROUTES connect as it too (door 4991's A1): each API
        # module's own `_conn`, the one its handlers open per request.
        from packages.spine.api import app as api_app
        from packages.spine.api import console_api, session
        for api in (api_app, console_api, session):
            with api._conn() as routed:
                self.assertEqual(routed.execute(
                    "SELECT current_user, session_user").fetchone(),
                    ("spine_app", "spine_app"), api.__name__)

        # 1: a member reports, through the route, on the login.
        card = self._report("The whole of Loop Hall lost power tonight and "
                            "the outlets in every room are dead.")

        # 2 (F3): the shipped worker entry, a real process, on the login.
        child = subprocess.run(
            [sys.executable, "-m", "packages.spine.worker", "--once"],
            cwd=REPO, capture_output=True, text=True, timeout=300,
            env={"PATH": os.environ["PATH"], "PYTHONDONTWRITEBYTECODE": "1",
                 "SPINE_DATABASE_URL": self.app_dsn, "SPINE_TENANT_ID": T1,
                 "SPINE_LOCAL_TSA_DIR": self.tsa,
                 "SPINE_TSA_CA": self.ca_path})
        said = child.stdout + child.stderr
        self.assertEqual(child.returncode, 0, said)
        [beat] = [json.loads(line.split("beat: ", 1)[1])
                  for line in said.splitlines() if "beat: {" in line]
        self.assertEqual(beat.get("errors", {}), {}, said)
        self._sign_in()
        health = self.client.get("/api/console/health")
        self.assertEqual(health.status_code, 200, health.text)
        self.assertIsNotNone(health.json()["last_beat_at"])

        # 3 (F4): a beat with the stub mind understands, routes and drafts.
        first = self._beat(loop.FakeWire())
        self.assertEqual(first["errors"], {}, first)
        self.assertEqual((first["understanding"]["understood"],
                          first["understanding"]["drafted"]), (1, 1),
                         first["understanding"])
        self.assertEqual(self._card_state(card), ("active", "owner_assigned"))

        # 4 (F2): the console's two reads, each under the reduced reader.
        with self.subTest("the queue"):
            queue = self.client.get("/api/console/queue")
            self.assertEqual(queue.status_code, 200, queue.text)
            self.assertIn(card, [r["card_id"] for r in queue.json()["rows"]])
        with self.subTest("the evidence"):
            evidence = self.client.get(f"/api/console/cards/{card}/evidence")
            self.assertEqual(evidence.status_code, 200, evidence.text)
            self.assertTrue(evidence.json(), "the login read no evidence for "
                            "a card its own beat understood")

        # 5 (F5): a resident says STOP, through the webhook, on the login.
        stop = self.client.post("/webhooks/sms/inbound",
                                json={"from_number": loop.EP[loop.TAM],
                                      "body": "STOP"})
        self.assertEqual(stop.status_code, 200, stop.text)
        self.assertEqual(stop.json()["disposition"], "consent", stop.text)

        # 6 (F4, F5): a named human signs; the next beat sends to the two
        # residents who may be reached and to neither who said STOP.
        notice, state = self._notice_of(card)
        self.assertEqual(state, "draft")
        self._sign_in()
        signed = self.client.post(
            f"/api/console/notices/{notice}/approve",
            json={"reason": "every Loop Hall resident is without power"})
        self.assertEqual(signed.status_code, 200, signed.text)
        wire = loop.FakeWire()
        second = self._beat(wire)
        self.assertEqual(second["errors"], {}, second)
        self.assertEqual(second["dispatch"]["armed"], 1, second["dispatch"])
        self.assertEqual(sorted(wire.sent),
                         sorted([loop.EP[loop.WREN], loop.EP[loop.OKAFOR]]))
        rows = self._rows(notice)
        for stopped in (loop.TAM, loop.NADIA):
            self.assertEqual(rows[stopped], ("endpoint_suppressed",
                                             "opted_out"), stopped)

        # 7 (F6): one more beat folds and anchors; the route's export of
        # what the login wrote is verified in another process, head pinned.
        self.assertEqual(self._beat(loop.FakeWire())["errors"], {})
        head_seq, head_hash = self.conn.execute(
            "SELECT head_seq, head_hash FROM spine.chain_state "
            "WHERE tenant_id = %s", (T1,)).fetchone()
        self._sign_in()
        served = self.client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(served.status_code, 200, served.text)
        out = tempfile.mkdtemp(prefix="libration-app-login-proof-")
        self.addCleanup(shutil.rmtree, out, True)
        proof = os.path.join(out, "proof.json")
        with open(proof, "wb") as f:
            f.write(served.content)
        skeptic = subprocess.run(
            [sys.executable, str(VERIFIER), proof, "--ca", self.ca_path,
             "--head", f"{head_seq}:{bytes(head_hash).hex()}"],
            capture_output=True, text=True, timeout=600)
        self.assertEqual(skeptic.returncode, 0,
                         skeptic.stdout + skeptic.stderr)
        self.assertTrue(skeptic.stdout.startswith("GREEN:"), skeptic.stdout)
        self.assertIn("head pinned and reached", skeptic.stdout)


if __name__ == "__main__":
    unittest.main()
