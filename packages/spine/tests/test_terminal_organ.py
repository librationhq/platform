"""D-7 · the terminal organ's two refusals, each on a campus of its own.

A card at the gate — `(active, verified_resolved, protect_complete)` —
reaches `resolved` only over an export its pinned authority verifies;
`test_living_loop.py::LivingLoop::test_the_LOOP_ENDS_AT_RESOLVED_and_a_
SKEPTIC_VERIFIES_THE_ROUTE_EXPORT` walks that story to GREEN. Here, the
two ways it must not:

  * ONE BYTE FLIPPED in a stored checkpoint's token: the export no longer
    verifies, so the card HOLDS at `resolved_pending_proof`, the beat names
    the layer (`timestamp`) and the card it failed on, and no
    `card.proof_finalized` is ever staged;
  * an OPEN CLOCK on the card (`stale_pending`, an unanswered escalation):
    the statespec's own guard, asked of the real rows, keeps it `active`;
    once a named human answers the clock, the next beat ends it.

Each leg has its own tenant, because a flipped byte is permanent: the store
is INSERT-only, so the flip is made the one way it can be — the insert-only
trigger disabled and re-enabled INSIDE ONE TRANSACTION, the schema back
exactly as it was when it commits. Fictional campuses, no network, and a
local test authority (`openssl`) only.
"""
import base64
import pathlib
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.escalation import resolve_stale_task  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
# The CA ceremony IMPORTED, never re-typed (`test_worker_seams.py`'s rule).
from packages.spine.tests.test_proof_export import (  # noqa: E402
    _generate_local_tsa)


class TheTerminalHolds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        tsa = tempfile.mkdtemp(prefix="libration-terminal-tsa-")
        cls.addClassCleanup(shutil.rmtree, tsa, ignore_errors=True)
        _generate_local_tsa(tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
        cls.sign = staticmethod(sign)  # a function, never bound to `self`
        with open(pathlib.Path(tsa) / "ca.crt", "rb") as f:
            cls.ca = f.read()

    @classmethod
    def tearDownClass(cls):
        db_util.stop_db()

    def _gate(self, tenant, slug):
        """A fictional campus with a BYSTANDER card and one card AT THE
        GATE, each carrying one staged event for the next beat to fold and
        anchor. Returns the connection and the two card ids."""
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        cards = []
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,%s,%s,true)",
                (tenant, slug, f"{slug} (synthetic)"))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (tenant,))
            for tracks in (("triaged", "none", "none"),
                           ("active", "verified_resolved",
                            "protect_complete")):
                cur.execute(
                    "INSERT INTO spine.cards (tenant_id, base, resolve, "
                    "protect) VALUES (%s,%s,%s,%s) RETURNING card_id::text",
                    (tenant, *tracks))
                cards.append(cur.fetchone()[0])
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES (%s,%s,"
                    "'understand.pipeline_completed',%s)",
                    (tenant, cards[-1], '{"degraded": false, "_actor": '
                     '{"type": "ai_run", "ref": "understand.pipeline"}}'))
        return conn, *cards

    @staticmethod
    def _base(conn, tenant, card):
        with conn.cursor() as cur:
            cur.execute("SELECT base FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s", (tenant, card))
            return cur.fetchone()[0]

    def test_a_FLIPPED_BYTE_in_a_stored_token_HOLDS_the_card_and_NAMES_the_layer(
            self):
        tenant = "00000000-0000-4000-8000-0000000000e1"
        conn, bystander, card = self._gate(tenant, "terminal-tamper")
        # The chain anchors both cards; with no pinned authority the
        # terminal is `unconfigured` and the card does not move.
        out = worker.beat(conn, tenant_id=tenant, sign=self.sign)
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["chain"]["anchored"], 2)
        self.assertEqual(set(out["terminal"]), {"unconfigured"})
        self.assertEqual(self._base(conn, tenant, card), "active")

        with conn.transaction(), conn.cursor() as cur:
            cur.execute(
                "SELECT c.checkpoint_id, c.tsa1_ref FROM spine.checkpoints c "
                "JOIN spine.events e ON e.tenant_id = c.tenant_id "
                "AND e.seq = c.seq_from WHERE c.tenant_id = %s "
                "AND e.card_id = %s", (tenant, bystander))
            [(checkpoint, token)] = cur.fetchall()
            der = bytearray(base64.b64decode(token))
            der[-1] ^= 0x01  # the signature's last byte
            cur.execute("ALTER TABLE spine.checkpoints "
                        "DISABLE TRIGGER checkpoints_insert_only")
            cur.execute("UPDATE spine.checkpoints SET tsa1_ref = %s "
                        "WHERE tenant_id = %s AND checkpoint_id = %s",
                        (base64.b64encode(der).decode("ascii"), tenant,
                         checkpoint))
            cur.execute("ALTER TABLE spine.checkpoints "
                        "ENABLE ALWAYS TRIGGER checkpoints_insert_only")

        out = worker.beat(conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["terminal"]["resolved"], 0)
        [held] = out["terminal"]["held"]
        self.assertEqual((held["card_id"], held["layer"]),
                         (card, "timestamp"), held)
        self.assertIn(bystander, held["detail"])
        self.assertEqual(self._base(conn, tenant, card),
                         "resolved_pending_proof",
                         "the terminal did not HOLD where it cannot finalize")
        with conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "tenant_id = %s AND literal = 'card.proof_finalized'",
                        (tenant,))
            self.assertEqual(cur.fetchone()[0], 0,
                             "a seal was staged over an export that does "
                             "not verify")

    def test_an_OPEN_CLOCK_keeps_the_card_ACTIVE_until_a_human_answers_it(
            self):
        tenant = "00000000-0000-4000-8000-0000000000e2"
        conn, _, card = self._gate(tenant, "terminal-clock")
        with conn.cursor() as cur:
            # `escalation.py::_open`'s two rows: the task and the axis.
            cur.execute("INSERT INTO spine.escalation_tasks (tenant_id, "
                        "card_id, kind) VALUES (%s,%s,'notice_draft') "
                        "RETURNING task_id::text", (tenant, card))
            task = cur.fetchone()[0]
            cur.execute("UPDATE spine.cards SET stale_pending = true "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (tenant, card))
        out = worker.beat(conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["terminal"], {"resolved": 0, "held": [
            {"card_id": card, "layer": "guard",
             "detail": "resolve_pending_proof"}]})
        self.assertEqual(self._base(conn, tenant, card), "active")

        resolve_stale_task(conn, tenant_id=tenant, task_id=task,
                           actor_ref="dean-rivera",
                           reason="the all-clear draft was signed at the seat")
        out = worker.beat(conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["terminal"], {"resolved": 1, "held": []})
        self.assertEqual(self._base(conn, tenant, card), "resolved")


if __name__ == "__main__":
    unittest.main()
