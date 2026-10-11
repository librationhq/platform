"""CHAIN-1 · the campus is anchored: an event sealed with no card rides under
the tenant's own CAMPUS checkpoint, and nothing rides unanchored.

**THE GAP (maker 5006's F2 in AC-4, verified by the hand against main).**
The standing artifact's proof, `emergency_handoff.artifact_ratified`, is
sealed with no card (0127's eh_artifact_event_shape CHECK refuses it one).
The terminal organ exports the tenant's whole chain (`proof/export.py`); the
chain organ anchored only cards (`worker.py::_unanchored_cards`, `card_id IS
NOT NULL`); and the verifier's coverage floor refuses any event no verified
checkpoint covers. So on a campus that had ratified its artifact every card
at the gate held at `coverage` — `event seq N (card None) is covered by no
verified checkpoint` — and none could reach `resolved`.

**THE FAILURE MODES, WRITTEN BEFORE THE CODE (TESTING_DOCTRINE):**
  F1  a campus that ratified its artifact cannot resolve a card, and a
      stranger cannot verify its export — `TheCampusIsAnchored`, end to end:
      the artifact ratified by its route, one card walked to the gate by the
      living loop's own walk, the chain organ and the terminal organ run by
      the worker's beat, the route's export verified by the published
      verifier in its own process with the CA and the head pinned.
  F2  the cure exempts card-less events instead of anchoring them: an event
      sealed with no card AFTER the campus checkpoint rides inside a green
      proof — `NothingRidesUnanchored` (written after the cure: it reads a
      campus checkpoint, which main cannot make), both verifiers must
      refuse it at `coverage`.
  F3  the cure exempts a card's unanchored event — the same class's second
      leg, both verifiers must refuse it.
Each leg's export is the file the terminal organ writes (`export_card`,
`write_export`), so what is judged is what a stranger is handed.

Fictional campus (`db_util.TENANT`, the Meridian seed), `example.edu` and
`555-01xx` only; a local test authority (`openssl`), no network.
"""
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from uuid import uuid4

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.proof.export import (  # noqa: E402
    export_card, read_export, write_export)
from packages.spine.proof.verify import verify_export  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
# The living loop's walk and the terminal witness's card, borrowed whole and
# never re-typed: their modules, not their classes, so the loader collects
# none of their tests here.
from packages.spine.tests import test_living_loop as living  # noqa: E402
from packages.spine.tests import test_terminal_organ as terminal  # noqa: E402
from packages.spine.tests.test_third_party_verifier import (  # noqa: E402
    VERIFIER)

T1, NOW, FakeWire = living.T1, living.NOW, living.FakeWire
ARTIFACT = "emergency_handoff.artifact_ratified"


def _ratify(test):
    """The standing artifact, ratified through its own route by a named
    operator (`test_governed_handoff.py`'s Cut A body) — no SQL-seeded
    authority. Returns the artifact id."""
    test._sign_in()
    made = test.client.post("/api/console/emergency-handoff/artifacts", json={
        "request_id": str(uuid4()), "replaces_artifact_id": None,
        "reason": "Fictional campus approves its simulated safety ladder.",
        "owner_handle": living.SEAT,
        "contacts": [{"contact_ref": "fictional-safety-desk",
                      "endpoint": "555-0142"}],
        "template_id": "fictional_referral_v1", "mode": "fake_auto"})
    test.assertEqual(made.status_code, 201, made.text)
    return made.json()["artifact_id"]


class TheCampusIsAnchored(unittest.TestCase):
    """F1, end to end: the loop's last step on the campus the governed
    emergency handoff requires."""

    _understanding = living.LivingLoop._understanding
    _beat = living.LivingLoop._beat
    _notice_of = living.LivingLoop._notice_of
    _work_orders_of = living.LivingLoop._work_orders_of
    _sign_in = living.LivingLoop._sign_in
    _report = living.LivingLoop._report
    _authority = living.LivingLoop._authority
    _tuple_of = living.LivingLoop._tuple_of
    _to_the_gate = living.LivingLoop._to_the_gate
    _skeptic = living.LivingLoop._skeptic

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        living.prepare_living_campus(cls)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def test_a_campus_that_RATIFIED_ITS_ARTIFACT_RESOLVES_and_a_STRANGER_VERIFIES_it(  # noqa: E501
            self):
        sign, ca, ca_path = self._authority()
        _ratify(self)
        card, _ = self._to_the_gate(
            "The east corridor of Loop Hall lost power and the exit signs are "
            "dark.")

        # ── THE CHAIN ORGAN under the one authority; no pin, so the
        # terminal is `unconfigured` and nothing ends yet.
        anchored = worker.beat(self.conn, tenant_id=T1, adapter=FakeWire(),
                               sign=sign, now=NOW)
        self.assertEqual(anchored["errors"], {})
        self.assertEqual(set(anchored["terminal"]), {"unconfigured"})

        # ── THE ENDING: the signer and its pinned CA.
        out = worker.beat(self.conn, tenant_id=T1, adapter=FakeWire(),
                          sign=sign, trusted_ca_pem=ca, now=NOW)
        self.assertEqual(out["errors"], {})
        self.assertEqual(
            out["terminal"], {"resolved": 1, "returned": 0, "held": []},
            "a card at the gate did not resolve on a campus that ratified "
            "its standing artifact")
        self.assertEqual(self._tuple_of(card),
                         ("resolved", "verified_resolved", "protect_complete"))

        # ── THE STRANGER: the route's export, a file, the published
        # verifier in its own process, CA and head pinned — GREEN, and the
        # artifact's card-less proof is among the events it verified.
        events = self._skeptic(card, ca_path)
        [artifact] = [e for e in events if e["literal"] == ARTIFACT]
        self.assertIsNone(artifact["card_id"])
        self.assertIn(card, {e["card_id"] for e in events})


class NothingRidesUnanchored(unittest.TestCase):
    """F2 and F3: the campus checkpoint covers what its leaves name and
    nothing else, and a card's unanchored event is refused as before. Each
    verdict is the terminal organ's own export, written to a file, judged by
    the in-tree verifier and by the published one in its own process."""

    _sign_in = living.LivingLoop._sign_in
    _authority = living.LivingLoop._authority
    _card = staticmethod(terminal.TheTerminalHolds._card)

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        env = patch.dict(os.environ, SPINE_DATABASE_URL=db_util.DSN,
                         SPINE_TENANT_ID=T1,
                         SPINE_SESSION_SECRET="fictional-chain1-secret")
        env.start()
        cls.addClassCleanup(env.stop)
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)

    def setUp(self):
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.conn.close)
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",
                          (T1,))
        self.sign, self.ca, self.ca_path = self._authority()

    def _judge(self, card):
        """(the in-tree verdict, the published verifier's run) over one
        export file — `export_card` and `write_export`, as the terminal
        organ writes it."""
        d = tempfile.mkdtemp(prefix="libration-chain1-")
        self.addCleanup(shutil.rmtree, d, True)
        path = os.path.join(d, "proof.json")
        write_export(path, export_card(self.conn, tenant_id=T1, card_id=card))
        return (verify_export(read_export(path), trusted_ca_pem=self.ca),
                subprocess.run([sys.executable, VERIFIER, path,
                                "--ca", self.ca_path],
                               capture_output=True, text=True, timeout=600))

    def _green(self, card, why):
        verdict, cli = self._judge(card)
        self.assertTrue(verdict.ok, f"{why}: {verdict.detail}")
        self.assertIn("anchored: card None at ", verdict.detail)
        self.assertEqual(cli.returncode, 0, cli.stdout + cli.stderr)
        self.assertIn("anchored: card None at ", cli.stdout)

    def test_the_campus_covers_ONLY_WHAT_ITS_LEAVES_NAME_and_no_card_is_EXEMPTED(  # noqa: E501
            self):
        artifact = _ratify(self)
        card = self._card(self.conn, T1, "triaged", "none", "none")
        out = worker.beat(self.conn, tenant_id=T1, sign=self.sign)
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["chain"]["anchored"], 2,
                         "the chain organ did not anchor the card AND the "
                         "campus")
        self._green(card, "the control: card and campus anchored")

        # ── F2: an event sealed with NO card AFTER the campus checkpoint —
        # the artifact revoked by its own route — folded and not anchored
        # (no signer). The campus still verifies; the new event must not
        # ride under it.
        revoked = self.client.post(
            f"/api/console/emergency-handoff/artifacts/{artifact}/revoke",
            json={"request_id": str(uuid4()),
                  "reason": "End this fictional exercise."})
        self.assertEqual(revoked.status_code, 200, revoked.text)
        out = worker.beat(self.conn, tenant_id=T1)
        self.assertEqual((out["errors"], out["chain"]["anchoring"]),
                         ({}, "unconfigured"))
        with self.conn.cursor() as cur:
            cur.execute("SELECT seq FROM spine.events WHERE tenant_id = %s "
                        "AND literal = 'emergency_handoff.artifact_revoked'",
                        (T1,))
            [(seq,)] = cur.fetchall()
        verdict, cli = self._judge(card)
        self.assertEqual(
            verdict.failed_layer, "coverage",
            f"a card-less event the campus never anchored was not refused "
            f"at coverage: {verdict.failed_layer}/{verdict.detail}")
        self.assertIn(f"event seq {seq} (card None) is covered by no "
                      "verified checkpoint", verdict.detail)
        self.assertIn("anchored: card None at ", verdict.detail,
                      "the campus did not verify, so this leg proves "
                      "nothing about a campus that does")
        self.assertEqual(cli.returncode, 1, cli.stdout + cli.stderr)
        self.assertTrue(cli.stdout.startswith(
            f"RED [coverage]: event seq {seq} rides under no verified "
            "checkpoint"), cli.stdout)
        self.assertIn("anchored: card None at ", cli.stdout)

        # the chain organ anchors what is not yet anchored: the campus again
        out = worker.beat(self.conn, tenant_id=T1, sign=self.sign)
        self.assertEqual((out["errors"], out["chain"]["anchored"]), ({}, 1))
        self._green(card, "the campus re-anchored over the revocation")

        # ── F3: a CARD's event, folded and not anchored — refused, as it
        # always was, at the card's leaf.
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s,%s,"
                "'understand.pipeline_completed',%s)",
                (T1, card, '{"degraded": false, "_actor": '
                 '{"type": "ai_run", "ref": "understand.pipeline"}}'))
        self.assertEqual(worker.beat(self.conn, tenant_id=T1)["errors"], {})
        verdict, cli = self._judge(card)
        self.assertEqual(
            (verdict.ok, verdict.failed_layer), (False, "merkle"),
            f"a card's unanchored event was not refused: {verdict.detail}")
        self.assertIn(f"card {card}: a card_merkle leaf does not match",
                      verdict.detail)
        self.assertEqual(cli.returncode, 1, cli.stdout + cli.stderr)
        self.assertTrue(cli.stdout.startswith(f"RED [merkle]: card {card}"),
                        cli.stdout)


if __name__ == "__main__":
    unittest.main()
