"""D-7 · the terminal organ's refusals, each on a campus of its own.

A card at the gate — `(active, verified_resolved, protect_complete)` —
reaches `resolved` only over an export its pinned authority verifies;
`test_living_loop.py::LivingLoop::test_the_LOOP_ENDS_AT_RESOLVED_and_a_
SKEPTIC_VERIFIES_THE_ROUTE_EXPORT` walks that story to GREEN. Here, the
ways it must not:

  * ONE BYTE FLIPPED in a stored checkpoint's token: the export no longer
    verifies, so the card HOLDS at `resolved_pending_proof`, the beat names
    the layer (`timestamp`) and the card it failed on, and no
    `card.proof_finalized` is ever staged;
  * the same flip in the FINALIZING card's OWN token, and a rewritten tail
    event with its leaf rewritten (door 4470 A1): the first cut re-anchored
    the card before exporting, and its fresh signature laundered both. They
    hold at `timestamp` and at `merkle` now, and NO new checkpoint appears;
  * a HELD card over three beats (door 4470 A3): the first cut signed a new
    permanent checkpoint for it on every beat; the count stands still now;
  * an OPEN CLOCK on the card (`stale_pending`, an unanswered escalation):
    the statespec's own guard, asked of the real rows, keeps it `active`;
    once a named human answers the clock, the next beat ends it;
  * EVERY OTHER CLAUSE the two guards read off the rows (door 4470 A4): an
    approved notice, a live notice, an unserved audience, an engaged
    overlay, an open task with the `stale_pending` column clear — each
    holds its own card at its own gate, beside a control that resolves.

Each leg has its own tenant, because a flipped byte is permanent: the store
is INSERT-only, so the flip is made the one way it can be — the insert-only
trigger disabled and re-enabled INSIDE ONE TRANSACTION, the schema back
exactly as it was when it commits. Fictional campuses, no network, and a
local test authority (`openssl`) only.
"""
import base64
import hashlib
import json
import pathlib
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.escalation import resolve_stale_task  # noqa: E402
# The producer's own canonical form and leaf, IMPORTED: a launder built on
# re-typed copies would prove a test-local claim (the CA ceremony's rule).
from packages.spine.store.fold import _canonical  # noqa: E402
from packages.spine.store.merkle import leaf_hash  # noqa: E402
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

    def _campus(self, tenant, slug):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,%s,%s,true)",
                (tenant, slug, f"{slug} (synthetic)"))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (tenant,))
        return conn

    @staticmethod
    def _card(conn, tenant, base="active", resolve="verified_resolved",
              protect="protect_complete", overlay="none"):
        """One card carrying ONE staged event for the next beat to fold
        and anchor — a card at the terminal has a history to prove."""
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, "
                "protect, overlay) VALUES (%s,%s,%s,%s,%s) "
                "RETURNING card_id::text",
                (tenant, base, resolve, protect, overlay))
            card = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s,%s,"
                "'understand.pipeline_completed',%s)",
                (tenant, card, '{"degraded": false, "_actor": '
                 '{"type": "ai_run", "ref": "understand.pipeline"}}'))
        return card

    def _gate(self, tenant, slug):
        """A fictional campus with a BYSTANDER card and one card AT THE
        GATE, each carrying one staged event for the next beat to fold and
        anchor. Returns the connection and the two card ids."""
        conn = self._campus(tenant, slug)
        bystander = self._card(conn, tenant, "triaged", "none", "none")
        return conn, bystander, self._card(conn, tenant)

    @staticmethod
    def _base(conn, tenant, card):
        with conn.cursor() as cur:
            cur.execute("SELECT base FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s", (tenant, card))
            return cur.fetchone()[0]

    @staticmethod
    def _checkpoints(conn, tenant):
        with conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.checkpoints "
                        "WHERE tenant_id = %s", (tenant,))
            return cur.fetchone()[0]

    @staticmethod
    def _sealed(conn, tenant):
        with conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "tenant_id = %s AND literal = 'card.proof_finalized'",
                        (tenant,))
            return cur.fetchone()[0]

    @staticmethod
    def _flip(conn, tenant, card):
        """The last byte of `card`'s own stored token, flipped at rest."""
        with conn.transaction(), conn.cursor() as cur:
            cur.execute(
                "SELECT c.checkpoint_id, c.tsa1_ref FROM spine.checkpoints c "
                "JOIN spine.events e ON e.tenant_id = c.tenant_id "
                "AND e.seq = c.seq_from WHERE c.tenant_id = %s "
                "AND e.card_id = %s", (tenant, card))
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

    @staticmethod
    def _notice(conn, tenant, card, state):
        """A notice IN FLIGHT on a SERVED slot, so the notice alone holds
        the card — the triad its CHECKs demand, built rather than dodged
        (`test_console_holds.py::_live_notice`)."""
        with conn.cursor() as cur:
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx, status) VALUES (%s,%s,0,'served')",
                        (tenant, card))
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, "
                "approver_ref, reason, rendering_hash, artifact) "
                "VALUES (%s,%s,'dean-rivera','the east wing must be told',"
                "'\\x00'::bytea,'{}'::jsonb) RETURNING approval_id",
                (tenant, card))
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, "
                "audience_idx, state, owner_ref, approval_id, expiry) "
                "VALUES (%s,%s,0,%s,'facilities-day',%s,"
                "now() + interval '2 days')",
                (tenant, card, state, cur.fetchone()[0]))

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

        self._flip(conn, tenant, bystander)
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
        self.assertEqual(self._sealed(conn, tenant), 0,
                         "a seal was staged over an export that does not "
                         "verify")

    def test_the_CARDS_OWN_TOKEN_flipped_HOLDS_it_and_ANCHORS_NOTHING(self):
        """Door 4470 A1: the flipped byte is in the FINALIZING card's own
        checkpoint. The first cut re-anchored the card before exporting,
        its fresh token over the same root superseded the flipped one, and
        the card resolved over a GREEN export. Nothing is signed before the
        verdict now, so the verdict sees the flip."""
        tenant = "00000000-0000-4000-8000-0000000000e3"
        conn, _, card = self._gate(tenant, "terminal-own-token")
        worker.beat(conn, tenant_id=tenant, sign=self.sign)
        anchored = self._checkpoints(conn, tenant)
        self.assertEqual(anchored, 2)

        self._flip(conn, tenant, card)
        out = worker.beat(conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["terminal"]["resolved"], 0,
                         "the card resolved over its own flipped token")
        [held] = out["terminal"]["held"]
        self.assertEqual((held["card_id"], held["layer"]),
                         (card, "timestamp"), held)
        self.assertIn(card, held["detail"])
        self.assertEqual(self._base(conn, tenant, card),
                         "resolved_pending_proof")
        self.assertEqual(self._sealed(conn, tenant), 0)
        self.assertEqual(self._checkpoints(conn, tenant), anchored,
                         "the terminal signed a new checkpoint over a card "
                         "whose export did not verify")

    def test_a_REWRITTEN_TAIL_EVENT_with_its_leaf_HOLDS_at_merkle(self):
        """Door 4470 A1's second leg (`launder.terminal`): the card's event
        is the tenant's TAIL, so rewriting it — canonical bytes, row hash,
        its leaf and the chain head, all consistent — leaves a chain that
        still verifies and a root no checkpoint signed. The first cut
        re-anchored the card and signed the laundered root; now the
        verdict finds no checkpoint over it and the card holds."""
        tenant = "00000000-0000-4000-8000-0000000000e4"
        conn, _, card = self._gate(tenant, "terminal-launder")
        worker.beat(conn, tenant_id=tenant, sign=self.sign)
        anchored = self._checkpoints(conn, tenant)
        with conn.transaction(), conn.cursor() as cur:
            cur.execute(
                "SELECT event_id, card_id::text, canonical_bytes, prev_hash "
                "FROM spine.events WHERE tenant_id = %s "
                "ORDER BY seq DESC LIMIT 1", (tenant,))
            event, owner, canonical, prev = cur.fetchone()
            self.assertEqual(owner, card, "the card's event is not the tail")
            envelope = json.loads(bytes(canonical))
            envelope["payload"]["degraded"] = True  # the rewrite
            canonical = _canonical(envelope)
            row_hash = hashlib.sha256(bytes(prev) + canonical).digest()
            for table in ("events", "card_merkle"):
                cur.execute(f"ALTER TABLE spine.{table} "
                            f"DISABLE TRIGGER {table}_insert_only")
            cur.execute("UPDATE spine.events SET payload = %s, "
                        "canonical_bytes = %s, row_hash = %s "
                        "WHERE tenant_id = %s AND event_id = %s",
                        (json.dumps(envelope["payload"]), canonical,
                         row_hash, tenant, event))
            cur.execute("UPDATE spine.card_merkle SET leaf_hash = %s "
                        "WHERE tenant_id = %s AND event_id = %s",
                        (leaf_hash(row_hash), tenant, event))
            cur.execute("UPDATE spine.chain_state SET head_hash = %s "
                        "WHERE tenant_id = %s", (row_hash, tenant))
            for table in ("events", "card_merkle"):
                cur.execute(f"ALTER TABLE spine.{table} "
                            f"ENABLE ALWAYS TRIGGER {table}_insert_only")

        out = worker.beat(conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["terminal"]["resolved"], 0,
                         "the card resolved over a laundered root")
        [held] = out["terminal"]["held"]
        self.assertEqual((held["card_id"], held["layer"]),
                         (card, "merkle"), held)
        self.assertIn(card, held["detail"])
        self.assertEqual(self._base(conn, tenant, card),
                         "resolved_pending_proof")
        self.assertEqual(self._sealed(conn, tenant), 0)
        self.assertEqual(self._checkpoints(conn, tenant), anchored,
                         "the terminal signed the laundered root")

    def test_a_HELD_card_is_NOT_RE_ANCHORED_beat_after_beat(self):
        """Door 4470 A3: a card held at the terminal earned a new permanent
        checkpoint, a TSA sign and an export on EVERY beat — measured
        `[1, 2, 3]` across three — against the chain organ's own cadence
        (`test_living_loop.py`: a card with nothing new is not re-signed).
        Held here by an ENGAGED overlay, so the export is GREEN and the
        seal's own guard is what holds it."""
        tenant = "00000000-0000-4000-8000-0000000000e5"
        conn, _, card = self._gate(tenant, "terminal-cadence")
        with conn.cursor() as cur:
            cur.execute("UPDATE spine.cards SET overlay = 'engaged' "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (tenant, card))
        counts = []
        for _ in range(3):
            out = worker.beat(conn, tenant_id=tenant, sign=self.sign,
                              trusted_ca_pem=self.ca)
            self.assertEqual(out["errors"], {})
            self.assertEqual(out["terminal"], {"resolved": 0, "held": [
                {"card_id": card, "layer": "guard", "detail": "seal_proof"}]})
            counts.append(self._checkpoints(conn, tenant))
        self.assertEqual(counts, [2, 2, 2],
                         "a held card was re-anchored on a beat that "
                         "brought it nothing new")

    def test_EVERY_CLAUSE_the_guards_read_OFF_THE_ROWS_holds_its_card(self):
        """Door 4470 A4: `_real_state` reads four clauses off the rows, and
        a door's sabotage of two of them left the suite green while a card
        with an approved notice resolved. Each clause holds its own card
        here, at the gate that reads it — `resolve_pending_proof` (the
        notice and the stale axis) or `seal_proof` (all four) — beside a
        CONTROL that resolves, so the export was GREEN and every hold is
        the guard's. The open task leaves `stale_pending` FALSE on purpose:
        the store's own CHECK (0115) cannot hold it; only the read can."""
        tenant = "00000000-0000-4000-8000-0000000000e6"
        conn = self._campus(tenant, "terminal-clauses")
        approved = self._card(conn, tenant)
        self._notice(conn, tenant, approved, "approved")
        tasked = self._card(conn, tenant)
        with conn.cursor() as cur:
            cur.execute("INSERT INTO spine.escalation_tasks (tenant_id, "
                        "card_id, kind) VALUES (%s,%s,'notice_draft')",
                        (tenant, tasked))
        live = self._card(conn, tenant, "resolved_pending_proof")
        self._notice(conn, tenant, live, "notice_active")
        unserved = self._card(conn, tenant, "resolved_pending_proof")
        with conn.cursor() as cur:
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx) VALUES (%s,%s,0)", (tenant, unserved))
        engaged = self._card(conn, tenant, "resolved_pending_proof",
                             overlay="engaged")
        control = self._card(conn, tenant)

        out = worker.beat(conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["terminal"]["resolved"], 1)
        self.assertEqual(
            {h["card_id"]: (h["layer"], h["detail"])
             for h in out["terminal"]["held"]},
            {approved: ("guard", "resolve_pending_proof"),
             tasked: ("guard", "resolve_pending_proof"),
             live: ("guard", "seal_proof"),
             unserved: ("guard", "seal_proof"),
             engaged: ("guard", "seal_proof")})
        self.assertEqual(
            {c: self._base(conn, tenant, c) for c in
             (approved, tasked, live, unserved, engaged, control)},
            {approved: "active", tasked: "active",
             live: "resolved_pending_proof",
             unserved: "resolved_pending_proof",
             engaged: "resolved_pending_proof", control: "resolved"})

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
