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
    holds its own card at its own gate, beside a control that resolves;
  * TWO CHECKPOINTS over one root, one tampered, in either order (door
    4481 A1): the seal names the one that verifies against the pin, never
    the tampered one; a root no checkpoint over verifies, or none is over,
    holds at `seal` in words (A5);
  * a verdict that names cards LINE BY LINE (A2): each hold carries only
    its own lines, and a stray row over a sealing card's root is reported;
  * the ANCHOR REFUSED AFTER THE SEAL (door 4465 A1's shape in this organ):
    the card stays `resolved` and COUNTED, the refusal is named in
    `errors["terminal"]` by its class alone, and the next beat's chain
    organ anchors what was refused.

And the RETURN (U11i, door 4471 A4) — a reopened card goes back to the base
it left only once a confession's honest end is sealed AFTER its reopen, and
only over the same verified export:

  * a confession served BEFORE the reopen (door 4471 P7's active-time
    confession) is not the reopened stretch's correction: the card waits,
    and returns only once one served after it is sealed (F1b);
  * a second confession approved while the export is being verified holds
    the card at `guard` — the statespec's guard, asked of the card under the
    engine's lock, not the selection made before it (F4a);
  * a flipped byte holds the reopened card at `timestamp` and stages no
    `card.reterminalized` (F7a);
  * a card reopened from `resolved_pending_proof` returns THERE, and its
    word says so; its proof seals on the next beat, over a checkpoint that
    covers the return, so the chain reads the return before the proof
    (F7c);
  * (door 4525) a confession whose sealed harmed set the record cannot
    read holds the return — an EMPTY confession is never a complete one
    (C7); a harmed resident whose only row the sweeper's expiry withdrew
    unsent holds it too, with the reason on the card's own read and no
    person in it (C2, C3); and the returns to `closed_unverified` and
    `closed_not_campus` land there, while a live overlay holds a return
    to a terminal and rides beneath a return to pending proof.

And the OTHER return on §5.9's row (J-1.outsider, ruling 117; door 4611
A1, A2, A10) — a card reopened from `closed_not_campus` on which no notice
was ever dispatched goes back to `triaged`:

  * a flipped byte holds it at `timestamp` too, still reopened, and no
    `card.reterminalized` is staged;
  * only `closed_not_campus` goes back to triage: a card reopened from
    `resolved` with nothing dispatched waits for its confession, untouched
    and unheld, beside one that returns; and the card's own read says
    `returns_to_triage` for the one and `awaiting_confession` for the other.

And THE ZERO-AUDIENCE REST (ruling 118, 2026-09-25) — a card whose
protection reached nobody (no audience slot `served`) rests only when
nothing it armed is still on §5.7's rail:

  * a DRAFT still ARMED (an approved notice returned to the seat with its
    rail item live) holds the card `active` at layer `rest`, and the card's
    own read says `draft_armed`; beside it a card with nothing armed rests,
    and a card whose protection DID reach someone rests with a recall still
    in flight — the ruling is the zero-audience card's alone;
  * a RECALL still IN FLIGHT (a dispatcher held the claim when the human
    recalled the notice) holds it `recall_in_flight`; once the claimant's
    fence lets the item go, the next beat's rail ends it and the card
    rests — and the proof it seals carries the recall as a superseded
    approval and no reach for that notice at all.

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
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.console.holds import read_holds  # noqa: E402
from packages.spine.notify.dispatch import (  # noqa: E402
    EpochStale, claim_for_send, proceed_to_wire)
from packages.spine.notify.lifecycle import (  # noqa: E402
    withdraw_from_approved_notice)
from packages.spine.notify.restore_reach import (  # noqa: E402
    resolve_restore_reach_task)
from packages.spine.escalation import resolve_stale_task  # noqa: E402
from packages.spine.proof.export import (  # noqa: E402
    export_card, read_export, write_export)
from packages.spine.proof.verify import (  # noqa: E402
    VerifyResult, verify_export)
from packages.spine.protect import discharge_audience  # noqa: E402
from packages.spine.store.anchor import checkpoint_card  # noqa: E402
# The producer's own canonical form and leaf, IMPORTED: a launder built on
# re-typed copies would prove a test-local claim (the CA ceremony's rule).
from packages.spine.store.fold import _canonical  # noqa: E402
from packages.spine.store.merkle import leaf_hash, merkle_root  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.app_role_fixture import (  # noqa: E402
    install_app_login, install_fold_login)
from packages.spine.tests.fold_guard_util import assert_guard_census  # noqa: E402
# The CA ceremony IMPORTED, never re-typed (`test_worker_seams.py`'s rule).
from packages.spine.tests.test_proof_export import (  # noqa: E402
    _generate_local_tsa)
# The SMS seam's fake the rehearsal already drives — no provider, no network.
from packages.spine.tests.test_living_loop import FakeWire  # noqa: E402
from packages.spine.tests.test_proof_tenant_checkpoint import _cli, _cli_layer  # noqa: E402,E501


class TheTerminalHolds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        tsa = tempfile.mkdtemp(prefix="libration-terminal-tsa-")
        cls.addClassCleanup(shutil.rmtree, tsa, ignore_errors=True)
        _generate_local_tsa(tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
        cls.sign = staticmethod(sign)  # a function, never bound to `self`
        cls.tsa = tsa  # copied, for the leg whose authority loses its key
        with open(pathlib.Path(tsa) / "ca.crt", "rb") as f:
            cls.ca = f.read()

    @classmethod
    def tearDownClass(cls):
        db_util.stop_db()

    def _assert_terminal(self, beat_report, expected, message=None):
        """Keep each existing action assertion and pin trailing seal counts."""
        actual = beat_report["terminal"]
        moves = (expected.get("resolved", 0) + expected.get("returned", 0)
                 + expected.get("closed", 0))
        if moves:
            self.assertIn("sealing", actual, message)
            self.assertGreaterEqual(actual["sealing"]["sealed"], moves,
                                    message)
        else:
            self.assertNotIn("sealing", actual, message)
        self.assertEqual({key: value for key, value in actual.items()
                          if key != "sealing"}, expected, message)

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
    def _own(cur, tenant, card, rows):
        """Of `rows` (checkpoint_id first, root_hash and seq_to last), the
        card's OWN: its root IS the card's Merkle root over its events up
        to the row's seq_to. Since the tenant checkpoint (D11, round 2) a
        row over the whole chain also starts at the first card's seq."""
        cur.execute("SELECT seq, row_hash FROM spine.events WHERE "
                    "tenant_id = %s AND card_id = %s ORDER BY seq",
                    (tenant, card))
        events = [(s, bytes(h)) for s, h in cur.fetchall()]
        return [r[:-2] for r in rows if bytes(r[-2]) == merkle_root(
            [leaf_hash(h) for s, h in events if s <= r[-1]] or [b""])]

    @staticmethod
    def _tenant_rows(conn, tenant):
        """How many rows are the TENANT's: from the chain's first seq, over
        the tenant root of the chain as the store holds it (D11)."""
        from packages.spine.store.anchor import tenant_root
        with conn.cursor() as cur:
            cur.execute("SELECT seq, row_hash FROM spine.events WHERE "
                        "tenant_id = %s ORDER BY seq", (tenant,))
            chain = [(s, bytes(h)) for s, h in cur.fetchall()]
            cur.execute("SELECT seq_from, seq_to, root_hash FROM "
                        "spine.checkpoints WHERE tenant_id = %s", (tenant,))
            return sum(1 for f, t, r in cur.fetchall() if f == chain[0][0]
                       and bytes(r) == tenant_root(
                           [h for s, h in chain if s <= t]))

    @staticmethod
    def _named(conn, tenant):
        """The checkpoint each staged seal names."""
        with conn.cursor() as cur:
            cur.execute("SELECT payload->>'checkpoint_id' FROM "
                        "spine.event_staging WHERE tenant_id = %s "
                        "AND literal = 'card.proof_finalized'", (tenant,))
            return [c for (c,) in cur.fetchall()]

    @staticmethod
    def _over(conn, tenant, card):
        """`card`'s checkpoints, oldest first (its own: `_own`)."""
        with conn.cursor() as cur:
            cur.execute(
                "SELECT c.checkpoint_id::text, c.root_hash, c.seq_to "
                "FROM spine.checkpoints c "
                "JOIN spine.events e ON e.tenant_id = c.tenant_id "
                "AND e.seq = c.seq_from WHERE c.tenant_id = %s "
                "AND e.card_id = %s ORDER BY c.issued_at, c.checkpoint_id",
                (tenant, card))
            return [c for (c,) in TheTerminalHolds._own(
                cur, tenant, card, cur.fetchall())]

    @staticmethod
    def _flip(conn, tenant, card, checkpoint=None):
        """The last byte of `card`'s own stored token, flipped at rest — the
        `checkpoint` named, where its root carries two."""
        before = conn.execute(
            "SELECT current_setting('event_triggers')").fetchone()[0]
        with conn.transaction(), conn.cursor() as cur:
            # Administrator-only sabotage fixture: the protected row is
            # corrupted, but the event guard is suspended only for this tx.
            cur.execute("SET LOCAL event_triggers = off")
            cur.execute(
                "SELECT c.checkpoint_id::text, c.tsa1_ref, c.root_hash, "
                "c.seq_to FROM spine.checkpoints c "
                "JOIN spine.events e ON e.tenant_id = c.tenant_id "
                "AND e.seq = c.seq_from WHERE c.tenant_id = %s "
                "AND e.card_id = %s", (tenant, card))
            [(checkpoint, token)] = [row for row in TheTerminalHolds._own(
                cur, tenant, card, cur.fetchall())
                if checkpoint in (None, row[0])]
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
        if conn.execute("SELECT current_setting('event_triggers')").fetchone()[0] != before:
            raise AssertionError("admin fixture left event triggers suspended")
        assert_guard_census(conn)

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

    def test_direct_app_and_fold_logins_complete_terminal_proof_and_replay(self):
        """One fictional production-path beat crosses both authenticated roles."""
        tenant = "00000000-0000-4000-8000-000000000f41"
        owner, bystander, card = self._gate(tenant, "terminal-split-roles")
        app_dsn = install_app_login(self)
        fold_dsn = install_fold_login(self)
        app = worker._connect(app_dsn, tenant)
        self.addCleanup(app.close)
        fold = worker._connect_fold(fold_dsn, tenant)
        self.addCleanup(fold.close)
        with app.cursor() as cur:
            cur.execute("SELECT session_user, current_user")
            self.assertEqual(cur.fetchone(), ("spine_app", "spine_app"))
            # Four legitimate producer columns. The malformed actor is
            # quarantined by the fold, without blocking the two valid rows.
            cur.execute(
                "INSERT INTO spine.event_staging "
                "(tenant_id, card_id, literal, payload) "
                "VALUES (%s,%s,'understand.pipeline_completed',%s)",
                (tenant, bystander,
                 '{"_actor":{"type":"unknown","ref":"fictional"}}'))
        first = worker.beat(app, fold_conn=fold, tenant_id=tenant,
                            sign=self.sign, trusted_ca_pem=self.ca)
        self.assertEqual(first["errors"], {}, first)
        self.assertGreaterEqual(first["chain"]["sealed"], 2)
        self.assertEqual(first["chain"]["quarantined"], 1)
        self.assertEqual(first["chain"]["anchored"], 2)
        self.assertEqual(first["chain"]["tenant_anchored"], 1)
        self.assertEqual(first["terminal"]["resolved"], 1)
        self.assertEqual(first["terminal"]["sealing"]["sealed"], 1)
        self.assertEqual(first["terminal"]["sealing"]["anchored"], 1)
        self.assertEqual(first["terminal"]["sealing"]["tenant_anchored"], 1)
        self.assertEqual(self._base(owner, tenant, card), "resolved")
        with owner.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.staging_quarantine "
                        "WHERE tenant_id=%s", (tenant,))
            self.assertEqual(cur.fetchone()[0], 1)
            cur.execute("SELECT count(*) FROM spine.events WHERE "
                        "tenant_id=%s AND literal='card.proof_finalized'",
                        (tenant,))
            self.assertEqual(cur.fetchone()[0], 1,
                             "the terminal's trailing seal did not fold")
        anchors = self._checkpoints(owner, tenant)
        self.assertGreaterEqual(anchors, 5)
        second = worker.beat(app, fold_conn=fold, tenant_id=tenant,
                             sign=self.sign, trusted_ca_pem=self.ca)
        self.assertEqual(second["errors"], {}, second)
        self.assertEqual(second["chain"]["sealed"], 0)
        self.assertNotIn("sealing", second["terminal"])
        self.assertEqual(self._checkpoints(owner, tenant), anchors,
                         "replay duplicated a card or tenant anchor")
        with owner.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.events WHERE "
                        "tenant_id=%s AND literal='card.proof_finalized'",
                        (tenant,))
            self.assertEqual(cur.fetchone()[0], 1)

    def test_terminal_trailing_seal_world_failure_keeps_committed_counts(self):
        """A closed fold socket after terminal commit carries its own report."""
        tenant = "00000000-0000-4000-8000-000000000f42"
        owner, _, card = self._gate(tenant, "terminal-world-after-seal")
        app_dsn = install_app_login(self)
        fold_dsn = install_fold_login(self)
        app = worker._connect(app_dsn, tenant)
        self.addCleanup(app.close)
        fold = worker._connect_fold(fold_dsn, tenant)
        self.addCleanup(fold.close)
        worker._verify_connection_pair(app, fold)
        real_seal = worker._seal
        calls = 0

        def close_after_terminal_seal(*args, **kwargs):
            nonlocal calls
            report = real_seal(*args, **kwargs)
            calls += 1
            if calls == 2:
                kwargs["fold_conn"].close()
            return report

        with mock.patch.object(worker, "_seal",
                               side_effect=close_after_terminal_seal):
            with self.assertRaises(worker._WorldFailure) as failure:
                worker.beat(app, fold_conn=fold, tenant_id=tenant,
                            sign=self.sign, trusted_ca_pem=self.ca)
        self.assertEqual(calls, 2)
        partial = failure.exception.report
        self.assertEqual(partial["terminal"]["resolved"], 1)
        self.assertEqual(partial["terminal"]["sealing"]["sealed"], 1)
        self.assertEqual(partial["terminal"]["sealing"]["anchored"], 1)
        self.assertEqual(partial["terminal"]["sealing"]["tenant_anchored"], 1)
        self.assertIn("world", partial["errors"])
        self.assertEqual(self._base(owner, tenant, card), "resolved")
        with owner.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.events WHERE "
                        "tenant_id=%s AND literal='card.proof_finalized'",
                        (tenant,))
            self.assertEqual(cur.fetchone()[0], 1)
        anchors = self._checkpoints(owner, tenant)
        with worker._connect_fold(fold_dsn, tenant) as fresh:
            worker._verify_connection_pair(app, fresh)
            replay = worker.beat(app, fold_conn=fresh, tenant_id=tenant,
                                 sign=self.sign, trusted_ca_pem=self.ca)
        self.assertEqual(replay["errors"], {}, replay)
        self.assertEqual(replay["chain"]["sealed"], 0)
        self.assertEqual(replay["terminal"]["resolved"], 0)
        self.assertNotIn("sealing", replay["terminal"])
        self.assertEqual(self._checkpoints(owner, tenant), anchors)
        with owner.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.events WHERE "
                        "tenant_id=%s AND literal='card.proof_finalized'",
                        (tenant,))
            self.assertEqual(cur.fetchone()[0], 1)

    def test_a_FLIPPED_BYTE_in_a_stored_token_HOLDS_the_card_and_NAMES_the_layer(
            self):
        tenant = "00000000-0000-4000-8000-0000000000e1"
        conn, bystander, card = self._gate(tenant, "terminal-tamper")
        # The chain anchors both cards; with no pinned authority the
        # terminal is `unconfigured` and the card does not move.
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign)
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["chain"]["anchored"], 2)
        self.assertEqual(set(out["terminal"]), {"unconfigured"})
        self.assertEqual(self._base(conn, tenant, card), "active")

        self._flip(conn, tenant, bystander)
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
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
        worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign)
        anchored = self._checkpoints(conn, tenant)
        # the two cards' rows and the tenant's over the head (D11)
        self.assertEqual((anchored, self._tenant_rows(conn, tenant)), (3, 1))

        self._flip(conn, tenant, card)
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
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
        worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign)
        anchored = self._checkpoints(conn, tenant)
        before = conn.execute(
            "SELECT current_setting('event_triggers')").fetchone()[0]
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
            # Administrator-only sabotage; SET LOCAL ends at this commit.
            cur.execute("SET LOCAL event_triggers = off")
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
        self.assertEqual(conn.execute(
            "SELECT current_setting('event_triggers')").fetchone()[0], before)
        assert_guard_census(conn)

        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["terminal"]["resolved"], 0,
                         "the card resolved over a laundered root")
        [held] = out["terminal"]["held"]
        self.assertEqual((held["card_id"], held["layer"]),
                         (card, "merkle"), held)
        self.assertIn(card, held["detail"])
        self.assertEqual(self._base(conn, tenant, card),
                         "resolved_pending_proof")
        self.assertEqual(self._sealed(conn, tenant), 0)
        # The rewrite is in place: the head keeps its seq and changes its
        # bytes, so the tenant row signed over 1..2 no longer matches the
        # chain. The chain organ refuses to sign over it (round 5, doors
        # 7647 and 7648 B1) and says why; NO row of any kind is signed
        # after the rewrite, which is what this guards
        self.assertEqual(self._checkpoints(conn, tenant), anchored,
                         "the terminal signed the laundered root")
        self.assertEqual(self._tenant_rows(conn, tenant), 0)
        self.assertEqual(self._over(conn, tenant, card), [],
                         "the terminal signed the laundered root")
        self.assertEqual(set(out["errors"]), {"chain"}, out["errors"])
        for words in ("ValueError: the chain no longer matches checkpoint ",
                      " over seq 1..2, a row already signed"):
            self.assertIn(words, out["errors"]["chain"])
        # round 6 (D38): the card's export through BOTH verifiers, in
        # process and the standalone CLI, each holding at `merkle`
        d = tempfile.mkdtemp(prefix="libration-terminal-launder-")
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        path = pathlib.Path(d) / "launder.json"
        write_export(path, export_card(conn, tenant_id=tenant, card_id=card))
        res = verify_export(read_export(path), trusted_ca_pem=self.ca)
        rc, cli = _cli(path, pathlib.Path(self.tsa) / "ca.crt")
        said = (f"in-process {res.failed_layer}: {res.detail!r}; "
                f"CLI {rc}: {cli!r}")
        print(f"\nlaunder verdicts — {said}", file=sys.stderr)
        self.assertEqual(res.failed_layer, _cli_layer(rc, cli), said)
        self.assertEqual(rc, {None: 0, "unusable": 2}.get(res.failed_layer,
                                                           1), said)
        self.assertEqual(res.failed_layer, "merkle", said)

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
            out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                              trusted_ca_pem=self.ca)
            self.assertEqual(out["errors"], {})
            self._assert_terminal(out, {"resolved": 0, "returned": 0, "held": [
                {"card_id": card, "layer": "guard", "detail": "seal_proof"}]})
            counts.append(self._checkpoints(conn, tenant))
        # two cards' rows and the tenant's, from the first beat (D11)
        self.assertEqual(counts, [3, 3, 3],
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
        # PR-42: pending-proof plus owed/live children cannot commit. The
        # full beat still runs on valid rows (these two held by the permitted
        # pending-proof overlay); below, the real terminal organ reads each
        # child clause without that overlay in a rollback-only transaction.
        live = self._card(conn, tenant, "resolved_pending_proof", overlay="engaged")
        unserved = self._card(conn, tenant, "resolved_pending_proof", overlay="engaged")
        engaged = self._card(conn, tenant, "resolved_pending_proof",
                             overlay="engaged")
        control = self._card(conn, tenant)

        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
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

        with conn.transaction(force_rollback=True):
            conn.execute("UPDATE spine.cards SET overlay='none' WHERE "
                         "tenant_id=%s AND card_id IN (%s,%s)", (tenant, live, unserved))
            self._notice(conn, tenant, live, "notice_active")
            with conn.cursor() as cur:
                cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                            "audience_idx) VALUES (%s,%s,0)", (tenant, unserved))
            guarded = worker._terminal(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                                       trusted_ca_pem=self.ca)
            self.assertEqual(guarded["resolved"], 0)
            self.assertEqual(
                {h["card_id"]: (h["layer"], h["detail"])
                 for h in guarded["held"] if h["card_id"] in (live, unserved)},
                {live: ("guard", "seal_proof"), unserved: ("guard", "seal_proof")})
            self.assertEqual(conn.execute(
                "SELECT overlay FROM spine.cards WHERE card_id IN (%s,%s)",
                (live, unserved)).fetchall(), [("none",), ("none",)])
        self.assertEqual(conn.execute(
            "SELECT count(*) FROM spine.audiences WHERE card_id IN (%s,%s)",
            (live, unserved)).fetchone()[0], 0, "temporary contradictions escaped rollback")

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
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self._assert_terminal(out, {"resolved": 0, "returned": 0, "held": [
            {"card_id": card, "layer": "guard",
             "detail": "resolve_pending_proof"}]})
        self.assertEqual(self._base(conn, tenant, card), "active")

        resolve_stale_task(conn, tenant_id=tenant, task_id=task,
                           actor_ref="dean-rivera",
                           reason="the all-clear draft was signed at the seat")
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self._assert_terminal(out, {"resolved": 1, "returned": 0, "held": []})
        self.assertEqual(self._base(conn, tenant, card), "resolved")

    def test_the_SEAL_names_only_a_checkpoint_that_VERIFIES_in_either_order(
            self):
        """Door 4481 A1: the seal named the NEWEST checkpoint over the
        card's root and checked nothing, so a row whose token does not
        verify could sit in `card.proof_finalized` for ever while the
        verdict beside it was honest. Two checkpoints over one root, the
        tampered one first older, then newer; the seal names the one that
        verifies. Older tampered, newer verifying: driven through this
        base's verifier, which keeps the LAST row per root in heap order
        (the newer row, written after the flip, is last). Older
        verifying, newer tampered: that verifier holds the card at
        `timestamp`, so the any-verifies verdict (P-1, landing separately)
        is stood in by a stub carrying its lines — and its `unverified:`
        line over the sealing card is reported, never dropped."""
        tenant = "00000000-0000-4000-8000-0000000000e7"
        conn, _, card = self._gate(tenant, "terminal-seal-newer")
        worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign)
        self._flip(conn, tenant, card)  # its only checkpoint, now the OLDER
        newer = checkpoint_card(conn, tenant_id=tenant, card_id=card,
                                sign=self.sign)
        self.assertEqual(worker._checkpoint_over(
            conn, tenant_id=tenant, card_id=card, trusted_ca_pem=self.ca),
            newer)
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self.assertEqual((out["terminal"]["resolved"],
                          out["terminal"]["held"]), (1, []))
        self.assertEqual(self._named(conn, tenant), [newer])

        tenant = "00000000-0000-4000-8000-0000000000e8"
        conn, bystander, card = self._gate(tenant, "terminal-seal-older")
        worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign)
        [older] = self._over(conn, tenant, card)
        newer = checkpoint_card(conn, tenant_id=tenant, card_id=card,
                                sign=self.sign)
        self._flip(conn, tenant, card, newer)  # the NEWER row, tampered
        self.assertEqual(worker._checkpoint_over(
            conn, tenant_id=tenant, card_id=card, trusted_ca_pem=self.ca),
            older)
        stray = (f"unverified: checkpoint {newer} [timestamp] over card "
                 f"{card}'s root")
        green = VerifyResult(True, None, "\n".join([
            "2 anchored card(s); all 2 events covered and verified (HEAD "
            "NOT PINNED)",
            f"anchored: card {bystander} at 2026-09-24T09:00:00Z "
            "(checkpoint 00000000-0000-4000-8000-00000000c0a1)",
            f"anchored: card {card} at 2026-09-24T09:00:00Z "
            f"(checkpoint {older})", stray]))
        with mock.patch.object(worker, "verify_export", return_value=green):
            out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                              trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self._assert_terminal(out,
                         {"resolved": 1, "returned": 0, "held": [], "unverified": [stray]})
        self.assertEqual(self._named(conn, tenant), [older],
                         "the seal named a checkpoint that does not verify")

    def test_a_ROOT_no_checkpoint_over_VERIFIES_HOLDS_at_seal_IN_WORDS(self):
        """Door 4481 A5: with no checkpoint over the card's root the seal's
        hold read `TypeError: 'NoneType' object is not subscriptable`. A
        root whose ONLY checkpoint is tampered holds at `timestamp` under
        the verifier — and, were a verdict to say GREEN anyway (a stub
        stands in for a verifier that erred), at `seal` under the seal's
        own check, in words; so does a root no checkpoint is over. Nothing
        is sealed either way."""
        tenant = "00000000-0000-4000-8000-0000000000e9"
        conn = self._campus(tenant, "terminal-seal-words")
        tampered = self._card(conn, tenant)
        worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign)
        self._flip(conn, tenant, tampered)
        unsigned = self._card(conn, tenant)
        worker._seal(conn, fold_conn=conn, tenant_id=tenant, sign=None)  # folded, unanchored

        out = worker._terminal(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                               trusted_ca_pem=self.ca)
        self.assertEqual([(h["card_id"], h["layer"]) for h in out["held"]],
                         [(tampered, "timestamp"), (unsigned, "timestamp")])
        green = VerifyResult(True, None, "2 anchored card(s)")
        with mock.patch.object(worker, "verify_export", return_value=green):
            out = worker._terminal(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                                   trusted_ca_pem=self.ca)
        self.assertEqual(out, {"resolved": 0, "returned": 0, "held": [
            {"card_id": tampered, "layer": "seal",
             "detail": "no checkpoint over this card's root verifies "
                       "against the pinned authority"},
            {"card_id": unsigned, "layer": "seal",
             "detail": "no checkpoint is over this card's current root"}]})
        self.assertEqual(self._sealed(conn, tenant), 0)
        self.assertEqual({self._base(conn, tenant, c)
                          for c in (tampered, unsigned)},
                         {"resolved_pending_proof"})

    def test_a_HOLD_carries_ONLY_ITS_OWN_LINES_and_a_STRAY_ROW_is_REPORTED(
            self):
        """Door 4481 A2, against the any-verifies verifier's line shapes
        (P-1: after the first line, `anchored: card C at T (checkpoint K)`
        and `unverified: checkpoint K [layer] over card C's root`), stood in
        by stub verdicts. RED: each held card carries the first line and
        only its own lines — never every card's in every hold, every beat.
        GREEN: an `unverified:` line over a card this beat seals is
        reported under `unverified`; one over a card it does not seal, and
        an `anchored:` line, are not. A verdict with no such lines — this
        base's — adds no key: the witnesses above assert the whole dict."""
        tenant = "00000000-0000-4000-8000-0000000000ea"
        conn, bystander, a = self._gate(tenant, "terminal-lines")
        b = self._card(conn, tenant)
        first = (f"card {bystander}: the RFC-3161 token does not verify over "
                 "the root+range digest against the pinned CA")
        own = {a: f"anchored: card {a} at 2026-09-24T09:00:00Z (checkpoint "
                  "00000000-0000-4000-8000-00000000c0a1)",
               b: "unverified: checkpoint 00000000-0000-4000-8000-"
                  f"00000000c0b2 [timestamp] over card {b}'s root"}
        other = ("unverified: checkpoint 00000000-0000-4000-8000-"
                 f"00000000c0c3 [timestamp] over card {bystander}'s root")
        red = VerifyResult(False, "timestamp",
                           "\n".join([first, own[a], own[b], other]))
        with mock.patch.object(worker, "verify_export", return_value=red):
            out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                              trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self._assert_terminal(out, {"resolved": 0, "returned": 0, "held": [
            {"card_id": a, "layer": "timestamp",
             "detail": f"{first}\n{own[a]}"},
            {"card_id": b, "layer": "timestamp",
             "detail": f"{first}\n{own[b]}"}]})

        green = VerifyResult(True, None, "\n".join([
            "3 anchored card(s); all 3 events covered and verified (HEAD "
            "NOT PINNED)", own[a], own[b], other]))
        with mock.patch.object(worker, "verify_export", return_value=green):
            out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                              trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self._assert_terminal(out,
                         {"resolved": 2, "returned": 0, "held": [], "unverified": [own[b]]})

    def test_the_ANCHOR_REFUSED_after_the_SEAL_keeps_RESOLVED_and_NAMES_it(
            self):
        """F8 (door 4465 A1's shape in organ 10): the card seals, and the
        anchor the seal itself needs is refused — its authority lost its
        key after a good boot. The first cut raised out of the terminal and
        the beat dropped `resolved: 1` for a card that WAS resolved; a
        `_seal` that returned instead would have been swallowed here, and
        one that raised its carrier through would have filed the chain's
        counts under `terminal`. Now: the terminal's own report, the
        refusal by its CLASS alone (F6: openssl's argv carries the
        directory), and the next beat's chain organ anchors what waited."""
        tenant = "00000000-0000-4000-8000-0000000000eb"
        conn, _, card = self._gate(tenant, "terminal-anchor-refused")
        tsa = pathlib.Path(tempfile.mkdtemp(prefix="libration-terminal-"
                                            "keyloss-")) / "tsa"
        self.addCleanup(shutil.rmtree, tsa.parent, ignore_errors=True)
        shutil.copytree(self.tsa, tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": str(tsa)})
        worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=sign)  # both anchored
        anchored = self._checkpoints(conn, tenant)
        # and the tenant's row over the head (D11)
        self.assertEqual((anchored, self._tenant_rows(conn, tenant)), (3, 1))

        (tsa / "tsa.key").unlink()
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {"terminal": "CalledProcessError"})
        self._assert_terminal(out, {"resolved": 1, "returned": 0, "held": []})
        self.assertEqual(out["terminal"]["sealing"]["sealed"], 1)
        self.assertEqual(out["terminal"]["sealing"]["anchored"], 0)
        self.assertNotIn("tenant_anchored", out["terminal"]["sealing"])
        self.assertEqual(self._base(conn, tenant, card), "resolved")
        self.assertEqual(self._checkpoints(conn, tenant), anchored)

        shutil.copy(pathlib.Path(self.tsa) / "tsa.key", tsa)
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        # the card's row, and the tenant's over the head the seal moved
        self.assertEqual(out["chain"], {"sealed": 0, "quarantined": 0,
                                        "anchored": 1, "anchoring": "on",
                                        "tenant_anchored": 1})
        self.assertEqual(self._checkpoints(conn, tenant), anchored + 2)


    # ── U11i · the return from a correction (door 4471 A4) ──────────────
    MARK = "zq4523mark"  # the humans' reasons carry it; no hold may echo it

    @staticmethod
    def _stage(conn, tenant, card, literal, payload):
        with conn.cursor() as cur:
            cur.execute("INSERT INTO spine.event_staging (tenant_id, card_id, "
                        "literal, payload) VALUES (%s,%s,%s,%s)",
                        (tenant, card, literal, json.dumps(payload)))

    @staticmethod
    def _harmed(conn, tenant, card):
        """ONE harmed resident's sealed set, the shape C1a seals: a
        membership row, and a harm_correction snapshot whose trace names it
        by reference (no person in the trace; the `high_need` key present,
        as `criteria/people.py` writes it). Returns the member and the
        snapshot. Fictional throughout."""
        member = f"rt-{uuid.uuid4().hex[:8]}"
        release = f"terminal-return/{tenant[-2:]}"
        day = datetime(2026, 8, 12, 14, 0, tzinfo=timezone.utc)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (fixture)',"
                "'2026-08-07','the return campus') "
                "ON CONFLICT (release_id) DO NOTHING", (release,))
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,'space-rt','residence',%s,"
                "'sis.housing',%s,%s) RETURNING membership_id::text",
                (tenant, member, day - timedelta(days=30),
                 day - timedelta(hours=1), day))
            trace = [{"reason_refs": [cur.fetchone()[0]], "high_need": False}]
            cur.execute(
                "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
                "criteria_version, graph_release_ref, memberships_digest, "
                "threshold_versions, recipient_count, inclusion_traces, "
                "harm_correction) VALUES (%s,%s,'criteria/v1',%s,%s,'{}',1,"
                "%s,true) RETURNING snapshot_id::text",
                (tenant, card, release, b"\x00" * 32, json.dumps(trace)))
            return member, cur.fetchone()[0]

    def _confession(self, conn, tenant, card, state="notice_resolved",
                    reach="gateway_accepted", expiry="2 days", tied=True):
        """One confession on slot 0, tied to a sealed correction's id, at
        `state`, bound to ONE harmed resident's sealed set whose one row is
        at `reach` (`None`: no row; `"unreadable"`: an approval that binds
        no snapshot at all) — and, when `state` is its honest end, the
        named human's `notice.resolved` staged now. Returns the
        correction's id."""
        correction = str(uuid.uuid4()) if tied else None
        member, artifact = None, "{}"
        if reach != "unreadable":
            member, snapshot = self._harmed(conn, tenant, card)
            artifact = json.dumps({"snapshot_id": snapshot})
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, "
                "approver_ref, reason, rendering_hash, artifact) "
                "VALUES (%s,%s,'dean-rivera',%s,'\\x00'::bytea,%s::jsonb) "
                "RETURNING approval_id",
                (tenant, card, f"sorry {self.MARK}", artifact))
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
                "state, owner_ref, approval_id, expiry, harm_correction, "
                "correction_event_id) VALUES (%s,%s,0,%s,'facilities-day',%s,"
                "now() + %s::interval,true,%s) RETURNING notice_id::text",
                (tenant, card, state, cur.fetchone()[0], expiry, correction))
            notice = cur.fetchone()[0]
            if member and reach in ("gateway_accepted", "queued", "failed"):
                cur.execute(
                    "INSERT INTO spine.delivery_projections (tenant_id, "
                    "notice_id, recipient_ref, channel, state) "
                    "VALUES (%s,%s,%s,'sms',%s)",
                    (tenant, notice, member, reach))
            if member and reach == "declaration_revoked":
                # `send.py`'s own shape for a member who withdrew their
                # declaration: suppressed, with the one INSERT-time word
                cur.execute(
                    "INSERT INTO spine.delivery_projections (tenant_id, "
                    "notice_id, recipient_ref, channel, state, detail) "
                    "VALUES (%s,%s,%s,'sms','endpoint_suppressed',"
                    "'declaration_revoked')", (tenant, notice, member))
        if state == "notice_resolved":
            self._stage(conn, tenant, card, "notice.resolved", {
                "notice_id": notice, "actor_ref": "dean-rivera",
                "reason": f"told {self.MARK}", "held_rows_withdrawn": 0,
                "_actor": {"type": "human", "ref": "dean-rivera"}})
        return correction

    def _reopened(self, conn, tenant, served_before_reopen=False,
                  prior="resolved", resolve="verified_resolved",
                  overlay="none", reach="gateway_accepted",
                  sealed_before_reopen=False):
        """A card reopened from `prior` as U11g's row writes it — its one
        slot served at the terminal, `card.reopened` sealed by a named human
        — carrying ONE confession served AFTER the reopen, or, with
        `served_before_reopen`, only one served BEFORE it; its one harmed
        resident's row at `reach`. Returns the card and that confession's
        correction id."""
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect, "
                "overlay, prior_terminal) VALUES (%s,'reopened_for_correction',"
                "%s,'protect_complete',%s,%s) "
                "RETURNING card_id::text", (tenant, resolve, overlay, prior))
            card = cur.fetchone()[0]
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx, status) VALUES (%s,%s,0,'served')",
                        (tenant, card))
        self._stage(conn, tenant, card, "understand.pipeline_completed", {
            "degraded": False,
            "_actor": {"type": "ai_run", "ref": "understand.pipeline"}})
        if served_before_reopen:
            correction = self._confession(conn, tenant, card, reach=reach)
        if sealed_before_reopen:
            # canon's own trigger (ARCHITECTURE.md:1442): the harm found
            # after the card closed, sealed on the terminal card, and never
            # confessed — `correction.py::issue_correction`'s payload shape
            self._stage(conn, tenant, card, "correction.issued",
                        self._harm_correction())
        self._stage(conn, tenant, card, "card.reopened", {
            "prior_terminal": prior, "reason": f"harm {self.MARK}",
            "_actor": {"type": "human", "ref": "dean-rivera"}})
        if not served_before_reopen:
            correction = self._confession(conn, tenant, card, reach=reach)
        return card, correction

    def _harm_correction(self):
        return {"corrects_event_id": str(uuid.uuid4()),
                "reason": f"harm {self.MARK}",
                "harmed_recipients": [f"rt-{uuid.uuid4().hex[:8]}"],
                "_actor": {"type": "human", "ref": "dean-rivera"}}

    @staticmethod
    def _sealed_corrections(conn, tenant, card):
        with conn.cursor() as cur:
            cur.execute("SELECT event_id::text FROM spine.events WHERE "
                        "tenant_id = %s AND card_id = %s AND literal = "
                        "'correction.issued' ORDER BY seq", (tenant, card))
            return [e for (e,) in cur.fetchall()]

    @staticmethod
    def _returned(conn, tenant):
        """The `card.reterminalized` payloads staged in this tenant."""
        with conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "tenant_id = %s AND literal = 'card.reterminalized'",
                        (tenant,))
            return [p for (p,) in cur.fetchall()]

    def test_a_CONFESSION_served_BEFORE_the_REOPEN_does_not_RETURN_the_card(
            self):
        """F1b: the statespec's guard is true the moment a card is reopened
        (every slot ended at the terminal, nothing in flight), so the store
        says when the correction COMPLETED: a confession whose honest end is
        sealed after the card's latest `card.reopened`. One served while the
        card was still active is history, not this correction — the card
        waits; the one served after the reopen returns it."""
        tenant = "00000000-0000-4000-8000-0000000000f1"
        conn = self._campus(tenant, "terminal-return-early")
        card, _ = self._reopened(conn, tenant, served_before_reopen=True)
        worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign)  # fold, anchor
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self._assert_terminal(out, {"resolved": 0, "returned": 0, "held": []})
        self.assertEqual(self._base(conn, tenant, card),
                         "reopened_for_correction",
                         "a confession served BEFORE the reopen returned the "
                         "card — the reopened stretch's correction never flew")
        self.assertEqual(self._returned(conn, tenant), [])

        correction = self._confession(conn, tenant, card)  # served after
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self._assert_terminal(out,
                         {"resolved": 0, "returned": 1, "held": []})
        self.assertEqual(self._base(conn, tenant, card), "resolved")
        [back] = self._returned(conn, tenant)
        self.assertEqual(back["from_correction"], [correction])

    def test_a_SECOND_CONFESSION_approved_in_the_EXPORT_WINDOW_holds_at_guard(
            self):
        """F4a: the organ picks its returning cards, then spends seconds on
        the export and the verifier before it writes. A second confession a
        named human approves in that window is a notice IN FLIGHT: the
        return must be refused by the statespec's own guard, asked of the
        card under the engine's lock — never by the selection made before
        it. The hold names the card, the layer and the act, and no human's
        words."""
        tenant = "00000000-0000-4000-8000-0000000000f2"
        conn = self._campus(tenant, "terminal-return-race")
        card, _ = self._reopened(conn, tenant)
        worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign)  # fold, anchor
        real = worker.verify_export

        def approved_meanwhile(*args, **kwargs):
            self._confession(conn, tenant, card, state="approved", reach=None)
            return real(*args, **kwargs)

        with mock.patch.object(worker, "verify_export",
                               side_effect=approved_meanwhile):
            out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                              trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self._assert_terminal(out, {"resolved": 0, "returned": 0, "held": [
            {"card_id": card, "layer": "guard", "detail": "reterminalize"}]})
        self.assertEqual(self._base(conn, tenant, card),
                         "reopened_for_correction",
                         "the card returned over a confession in flight")
        self.assertEqual(self._returned(conn, tenant), [])
        self.assertNotIn(self.MARK, json.dumps(out))

    def test_a_FLIPPED_BYTE_holds_a_RETURNING_card_and_stages_NO_WORD(self):
        """F7a — X-11 for the return: every `card.reterminalized` commits
        only over an export its pinned authority verifies. A flipped byte in
        a bystander's stored token holds the reopened card at `timestamp`,
        and no word is staged."""
        tenant = "00000000-0000-4000-8000-0000000000f3"
        conn = self._campus(tenant, "terminal-return-tamper")
        bystander = self._card(conn, tenant, "triaged", "none", "none")
        card, _ = self._reopened(conn, tenant)
        worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign)  # fold, anchor
        self._flip(conn, tenant, bystander)
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        [held] = out["terminal"]["held"]
        self.assertEqual((held["card_id"], held["layer"]),
                         (card, "timestamp"), held)
        self.assertEqual(out["terminal"]["returned"], 0)
        self.assertEqual(self._base(conn, tenant, card),
                         "reopened_for_correction",
                         "the card returned over an export that does not "
                         "verify")
        self.assertEqual(self._returned(conn, tenant), [])

    def test_a_card_reopened_at_PENDING_PROOF_returns_THERE_then_SEALS_after(
            self):
        """F7c: §5.9's reopen row includes `resolved_pending_proof`, and the
        return goes back to the base the card LEFT — here the antechamber,
        not `resolved` — and the sealed word says which. The proof then
        seals on the NEXT beat: the returns run after the pending leg's
        selection, so `card.proof_finalized` names a checkpoint over a root
        that already carries `card.reterminalized`, and the chain reads the
        return before the proof."""
        tenant = "00000000-0000-4000-8000-0000000000f4"
        conn = self._campus(tenant, "terminal-return-pending")
        card, _ = self._reopened(conn, tenant,
                                 prior="resolved_pending_proof")
        worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign)  # fold, anchor
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self._assert_terminal(out,
                         {"resolved": 0, "returned": 1, "held": []})
        self.assertEqual(self._base(conn, tenant, card),
                         "resolved_pending_proof")
        [back] = self._returned(conn, tenant)
        self.assertEqual(back["prior_terminal"], "resolved_pending_proof",
                         "the sealed return names a base the card never "
                         "left")
        self.assertEqual(self._sealed(conn, tenant), 0,
                         "the proof sealed in the beat that returned the "
                         "card, over a checkpoint that cannot cover it")

        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self._assert_terminal(out, {"resolved": 1, "returned": 0, "held": []})
        self.assertEqual(self._base(conn, tenant, card), "resolved")
        with conn.cursor() as cur:
            cur.execute("SELECT literal FROM spine.events WHERE "
                        "tenant_id = %s AND card_id = %s AND literal IN "
                        "('card.reterminalized', 'card.proof_finalized') "
                        "ORDER BY seq", (tenant, card))
            self.assertEqual([lit for (lit,) in cur.fetchall()],
                             ["card.reterminalized", "card.proof_finalized"])

    def _holds(self, conn, tenant, card):
        """The card's own read — `GET /cards/{id}/holds`'s reader — as
        `(correction, reason, people)`, the notice left out because each
        fixture confession is the only one on its correction."""
        return [(h.correction_event_id, h.reason, h.people) for h in
                read_holds(conn, tenant_id=tenant, card_id=card)
                .correction_holds]

    def test_a_confession_whose_HARMED_SET_cannot_be_READ_holds_the_return(
            self):
        """C7 (door 4525 B1's family): the return reads each harmed
        person's reach off the confession's SEALED harmed set
        (`confession_reach`), and a confession whose approval binds no
        snapshot has no set to read. An empty confession is never a
        complete one: the card holds, and its read says why."""
        tenant = "00000000-0000-4000-8000-0000000000f5"
        conn = self._campus(tenant, "terminal-return-unreadable")
        card, correction = self._reopened(conn, tenant, reach="unreadable")
        worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign)  # fold, anchor
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self._assert_terminal(out,
                         {"resolved": 0, "returned": 0, "held": []})
        self.assertEqual(self._base(conn, tenant, card),
                         "reopened_for_correction",
                         "the card returned over a confession whose harmed "
                         "set nobody can read")
        self.assertEqual(self._returned(conn, tenant), [])
        self.assertEqual(self._holds(conn, tenant, card),
                         [(correction, "reach_unreadable", 0)])

    def test_a_harmed_resident_NEVER_SENT_at_the_sweepers_EXPIRY_holds_the_return_IN_WORDS(  # noqa: E501
            self):
        """C2 + C3 (door 4525's B1 by the sweeper, and its could-not-verify
        `": never sent"` shape), driven by the worker's own lifecycle organ.
        The confession's one harmed resident has a row still queued when the
        clock a human set runs out; the expiry withdraws it unsent, and
        `restore_reach.py`'s `_ENDING_MARKS` opens no last-inch task for
        it. What that person is promised is the founder's question (ruling
        100: a promise to a person is never presumed), so the return
        decides nothing: it HOLDS, and the card's own read names the reason
        — ids, a count and a machine word, never the person."""
        tenant = "00000000-0000-4000-8000-0000000000f6"
        conn = self._campus(tenant, "terminal-return-never-sent")
        card, _ = self._reopened(conn, tenant, served_before_reopen=True)
        # this stretch's confession: in flight, one row still queued, and
        # its human-set clock already past
        mine = self._confession(conn, tenant, card, state="notice_active",
                                reach="queued", expiry="-1 minute")
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign)
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["lifecycle"], {"expired": 1})
        with conn.cursor() as cur:
            cur.execute(
                "SELECT d.recipient_ref, d.state, d.detail FROM "
                "spine.delivery_projections d JOIN spine.notices n "
                "ON n.tenant_id = d.tenant_id AND n.notice_id = d.notice_id "
                "WHERE d.tenant_id = %s AND n.correction_event_id = %s",
                (tenant, mine))
            [(member, state, detail)] = cur.fetchall()
            cur.execute("SELECT count(*) FROM spine.restore_reach_tasks "
                        "WHERE tenant_id = %s", (tenant,))
            tasks = cur.fetchone()[0]
        self.assertEqual(state, "endpoint_suppressed")
        self.assertIn(": never sent", detail)
        self.assertEqual(tasks, 0, "the never-sent shape opened a task")

        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self._assert_terminal(out,
                         {"resolved": 0, "returned": 0, "held": []})
        self.assertEqual(self._base(conn, tenant, card),
                         "reopened_for_correction",
                         "the card returned over a harmed resident whose "
                         "confession was never sent")
        self.assertEqual(self._returned(conn, tenant), [])
        self.assertEqual(self._holds(conn, tenant, card),
                         [(mine, "never_sent", 1)])
        read = read_holds(conn, tenant_id=tenant, card_id=card)
        self.assertNotIn(member, read.model_dump_json(),
                         "the card's read named the person")
        self.assertNotIn(self.MARK, read.model_dump_json())

    def test_the_RETURNS_to_the_CLOSED_BASES_and_the_OVERLAY_clause(self):
        """Door 4525's could-not-verify drive. A card reopened from
        `closed_unverified` or `closed_not_campus` returns THERE, its tracks
        as the reopen kept them. The statespec's overlay clause, asked of the
        real card under the engine's lock: a live overlay holds a return to
        a TERMINAL at `guard`, and rides beneath a return to the
        pending-proof antechamber, exactly as its first entry did."""
        tenant = "00000000-0000-4000-8000-0000000000f7"
        conn = self._campus(tenant, "terminal-return-closed")
        cu, _ = self._reopened(conn, tenant, prior="closed_unverified",
                               resolve="closed_unverified")
        cnc, _ = self._reopened(conn, tenant, prior="closed_not_campus",
                                resolve="in_progress")
        held, _ = self._reopened(conn, tenant, prior="closed_not_campus",
                                 resolve="in_progress", overlay="engaged")
        under, _ = self._reopened(conn, tenant,
                                  prior="resolved_pending_proof",
                                  overlay="engaged")
        worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign)  # fold, anchor
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self._assert_terminal(out, {"resolved": 0, "returned": 3,
                                           "held": [
            {"card_id": held, "layer": "guard", "detail": "reterminalize"}]})
        with conn.cursor() as cur:
            cur.execute("SELECT card_id::text, base, resolve, protect, "
                        "overlay, prior_terminal FROM spine.cards "
                        "WHERE tenant_id = %s", (tenant,))
            rows = {c: rest for c, *rest in cur.fetchall()}
        self.assertEqual(rows[cu], ["closed_unverified", "closed_unverified",
                                    "protect_complete", "none", None])
        self.assertEqual(rows[cnc], ["closed_not_campus", "in_progress",
                                     "protect_complete", "none", None])
        self.assertEqual(rows[held], ["reopened_for_correction", "in_progress",
                                      "protect_complete", "engaged",
                                      "closed_not_campus"])
        self.assertEqual(rows[under], ["resolved_pending_proof",
                                       "verified_resolved", "protect_complete",
                                       "engaged", None])
        self.assertEqual(sorted(p["prior_terminal"]
                                for p in self._returned(conn, tenant)),
                         ["closed_not_campus", "closed_unverified",
                          "resolved_pending_proof"])

    def test_a_correction_sealed_BEFORE_the_REOPEN_and_never_CONFESSED_holds_the_return(  # noqa: E501
            self):
        """B3 (door 4525's re-check, its D4 shape): the harm found after the
        card closed is sealed ON the terminal card — the corrections route
        has no base check, and it is canon's own trigger for the reopen
        (ARCHITECTURE.md:1442) — and THEN the card is reopened. A second
        correction's confession is served and reaches its resident. The
        first correction's harmed resident has never been told: the card
        HOLDS, and its own read names that correction."""
        tenant = "00000000-0000-4000-8000-0000000000f8"
        conn = self._campus(tenant, "terminal-return-sealed-before")
        card, served = self._reopened(conn, tenant, sealed_before_reopen=True)
        worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign)  # fold, anchor
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self._assert_terminal(out,
                         {"resolved": 0, "returned": 0, "held": []})
        self.assertEqual(self._base(conn, tenant, card),
                         "reopened_for_correction",
                         "the card returned over the very correction that "
                         "reopened it, never confessed")
        self.assertEqual(self._returned(conn, tenant), [])
        [first] = self._sealed_corrections(conn, tenant, card)
        self.assertEqual(self._holds(conn, tenant, card),
                         [(first, "awaiting_confession", 1)])

    def test_a_correction_STAGED_after_the_FOLD_holds_the_return_that_BEAT(
            self):
        """A6 (door 4525's re-check, `RC.test_r5_staged_window`): the chain
        organ folds, then a named human posts a correction — `issue_correction`
        only STAGES it — and then the terminal organ reads. A read of the
        folded chain alone cannot see it, and the card would return in the
        very beat whose chain then carries the correction before the return.
        It holds, as `correction_not_sealed` (no event id exists until the
        fold); the next beat's fold turns it into the sealed correction
        awaiting its confession."""
        tenant = "00000000-0000-4000-8000-0000000000f9"
        conn = self._campus(tenant, "terminal-return-staged")
        card, _ = self._reopened(conn, tenant)
        worker._seal(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign)  # the fold
        self._stage(conn, tenant, card, "correction.issued",
                    self._harm_correction())
        out = worker._terminal(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                               trusted_ca_pem=self.ca)
        self.assertEqual(out, {"resolved": 0, "returned": 0, "held": []})
        self.assertEqual(self._base(conn, tenant, card),
                         "reopened_for_correction",
                         "the card returned over a correction staged in the "
                         "beat's own window")
        self.assertEqual(self._returned(conn, tenant), [])
        self.assertEqual(self._holds(conn, tenant, card),
                         [(None, "correction_not_sealed", 1)])
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self._assert_terminal(out,
                         {"resolved": 0, "returned": 0, "held": []})
        [staged] = self._sealed_corrections(conn, tenant, card)
        self.assertEqual(self._holds(conn, tenant, card),
                         [(staged, "awaiting_confession", 1)])

    def test_a_harmed_resident_the_machine_will_NEVER_TASK_holds_as_NO_LAST_INCH(  # noqa: E501
            self):
        """A10 (door 4525's re-check): `unreached` says the machine is still
        working — a live channel whose clock has not run out, whose task
        WILL open. Two harmed residents are unreached where it will not:
        one whose every row is withdrawn by their own `declaration_revoked`
        (`restore_reach.py`'s `_OBLIGATION_ENDED`), and one with no delivery
        row at all. Neither ever gets a last-inch task, so neither may be
        read as `unreached`: each HOLDS as `no_last_inch`, beside
        `never_sent` — a hold nothing in the machine clears."""
        tenant = "00000000-0000-4000-8000-0000000000fa"
        conn = self._campus(tenant, "terminal-return-no-last-inch")
        revoked, c_revoked = self._reopened(conn, tenant,
                                            reach="declaration_revoked")
        rowless, c_rowless = self._reopened(conn, tenant, reach=None)
        worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign)  # fold, sweep
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self._assert_terminal(out,
                         {"resolved": 0, "returned": 0, "held": []})
        with conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.restore_reach_tasks "
                        "WHERE tenant_id = %s", (tenant,))
            self.assertEqual(cur.fetchone()[0], 0,
                             "the machine tasked a person it says it never "
                             "will")
        self.assertEqual(self._holds(conn, tenant, revoked),
                         [(c_revoked, "no_last_inch", 1)])
        self.assertEqual(self._holds(conn, tenant, rowless),
                         [(c_rowless, "no_last_inch", 1)])

    def test_a_confession_ended_BEFORE_the_REOPEN_its_harmed_UNREACHED_holds_the_return(  # noqa: E501
            self):
        """B4 (door 4525's second re-check, its E7): a confession that ended
        BEFORE the latest reopen — flown while the card was active (door
        4471 P7's shape), whose harmed resident's carrier refused the number
        — has an OPEN last-inch task no named human has taken. The card's
        first terminal never read reach (outside the unit), so the promise
        is still owed: canon's guard is per harm correction, not per
        stretch. The return HOLDS on it after this stretch's own confession
        is served and reached; a named human walks the last inch; the next
        beat returns — and the sealed word names only the correction this
        reopen completed, never one it did not (§11.1 E-c)."""
        tenant = "00000000-0000-4000-8000-0000000000fb"
        conn = self._campus(tenant, "terminal-return-earlier-reach")
        card, before = self._reopened(conn, tenant, served_before_reopen=True,
                                      reach="failed")
        after = self._confession(conn, tenant, card)  # this stretch's, reached
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign)
        self.assertEqual(out["errors"], {})
        with conn.cursor() as cur:
            cur.execute("SELECT task_id::text, resolved_at FROM "
                        "spine.restore_reach_tasks WHERE tenant_id = %s",
                        (tenant,))
            [(task, resolved)] = cur.fetchall()
        self.assertIsNone(resolved, "the sweep opened no OPEN task")
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self._assert_terminal(out,
                         {"resolved": 0, "returned": 0, "held": []})
        self.assertEqual(self._base(conn, tenant, card),
                         "reopened_for_correction",
                         "the card returned over a harmed resident of an "
                         "earlier confession, unreached, the last inch open")
        self.assertEqual(self._returned(conn, tenant), [])
        self.assertEqual(self._holds(conn, tenant, card),
                         [(before, "last_inch_open", 1)])

        resolve_restore_reach_task(conn, tenant_id=tenant, task_id=task,
                                   resolver_ref="dean-rivera",
                                   reason="reached the resident at the desk")
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self._assert_terminal(out,
                         {"resolved": 0, "returned": 1, "held": []})
        self.assertEqual(self._base(conn, tenant, card), "resolved")
        [back] = self._returned(conn, tenant)
        self.assertEqual(back["from_correction"], [after],
                         "the return named a correction this reopen did not "
                         "complete")

    def test_a_correction_the_record_CANNOT_READ_holds_the_return_and_raises_NOTHING(  # noqa: E501
            self):
        """A11 + A11b (door 4525's second re-check): two corrections the
        record cannot read. One carries no human, so the real fold
        QUARANTINES it and marks it folded "so it blocks nothing" — neither
        staged nor sealed; nothing in the tree re-stages an event-shaped
        quarantine row. The other is sealed with a harmed list that is not
        a list — the fold checks no payload shape — and a length read over
        it used to RAISE, taking the terminal organ down for the whole
        campus every beat. Both HOLD, as `correction_unreadable`; neither
        raises."""
        tenant = "00000000-0000-4000-8000-0000000000fc"
        conn = self._campus(tenant, "terminal-return-unreadable-correction")
        card, _ = self._reopened(conn, tenant)
        nobody = self._harm_correction()
        del nobody["_actor"]
        self._stage(conn, tenant, card, "correction.issued", nobody)
        self._stage(conn, tenant, card, "correction.issued",
                    {**self._harm_correction(),
                     "harmed_recipients": "rt-not-a-list"})
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign)
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["chain"]["quarantined"], 1)
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {},
                         "an unreadable correction took the organ down")
        self._assert_terminal(out,
                         {"resolved": 0, "returned": 0, "held": []})
        self.assertEqual(self._base(conn, tenant, card),
                         "reopened_for_correction",
                         "the card returned over a correction nobody can read")
        self.assertEqual(self._returned(conn, tenant), [])
        [sealed] = self._sealed_corrections(conn, tenant, card)
        self.assertEqual(self._holds(conn, tenant, card),
                         [(None, "correction_unreadable", 0),
                          (sealed, "correction_unreadable", 0)])

    def test_an_UNTIED_confession_its_harmed_UNREACHED_holds_the_return(self):
        """§11.1 E-d: a harm_correction notice with no tie to a sealed
        correction (composed straight through C1b — `confession_reach`'s own
        named NULL shape) whose harmed resident is unreached, the last inch
        open. The guard reads the harmed set off the confession's approval,
        not off the tie, so its promise is not tie-bound: the return HOLDS
        on it, beside this stretch's own confession served and reached."""
        tenant = "00000000-0000-4000-8000-0000000000fd"
        conn = self._campus(tenant, "terminal-return-untied")
        card, _ = self._reopened(conn, tenant)
        self._confession(conn, tenant, card, reach="failed", tied=False)
        worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign)  # fold, sweep
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self._assert_terminal(out,
                         {"resolved": 0, "returned": 0, "held": []})
        self.assertEqual(self._base(conn, tenant, card),
                         "reopened_for_correction",
                         "the card returned over an untied confession's "
                         "unreached harmed resident")
        self.assertEqual(self._holds(conn, tenant, card),
                         [(None, "last_inch_open", 1)])

    def _turned_away(self, conn, tenant, prior="closed_not_campus",
                     resolve="none", protect="none"):
        """A card reopened from `prior` by a named human with NO notice on
        it at all — for `closed_not_campus`, G-4's reporter-facing branch
        (J-1.outsider): nobody was ever told anything, so nothing is owed
        but the verdict. Returns the card."""
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect, "
                "prior_terminal) VALUES (%s,'reopened_for_correction',%s,%s,"
                "%s) RETURNING card_id::text", (tenant, resolve, protect,
                                               prior))
            card = cur.fetchone()[0]
        self._stage(conn, tenant, card, "understand.pipeline_completed", {
            "degraded": False,
            "_actor": {"type": "ai_run", "ref": "understand.pipeline"}})
        self._stage(conn, tenant, card, "card.reopened", {
            "prior_terminal": prior, "reason": f"verdict {self.MARK}",
            "_actor": {"type": "human", "ref": "dean-rivera"}})
        return card

    def test_a_FLIPPED_BYTE_holds_a_card_going_BACK_TO_TRIAGE_and_stages_NO_WORD(  # noqa: E501
            self):
        """F7a's sibling for the other return (door 4611 A1): the verdict
        error's return rides the same gate as every `card.reterminalized`
        (X-11). A flipped byte in a bystander's stored token holds the
        turned-away card at `timestamp`, still reopened, and no word is
        staged."""
        tenant = "00000000-0000-4000-8000-0000000000fe"
        conn = self._campus(tenant, "terminal-triage-tamper")
        bystander = self._card(conn, tenant, "triaged", "none", "none")
        card = self._turned_away(conn, tenant)
        worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign)  # fold, anchor
        self._flip(conn, tenant, bystander)
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self.assertEqual([(h["card_id"], h["layer"])
                          for h in out["terminal"]["held"]],
                         [(card, "timestamp")],
                         "the card went back to triage over an export that "
                         "does not verify")
        self.assertEqual(out["terminal"]["returned"], 0)
        self.assertEqual(self._base(conn, tenant, card),
                         "reopened_for_correction")
        self.assertEqual(self._returned(conn, tenant), [])

    def test_only_a_card_reopened_from_CLOSED_NOT_CAMPUS_goes_BACK_TO_TRIAGE(
            self):
        """Door 4611 A2 and A10: G-4's reporter-facing branch is
        `closed_not_campus`'s alone. A card reopened from `resolved` with
        nothing dispatched on it waits for its confession — untouched, and
        not held at the statespec's guard beat after beat — while beside it
        the turned-away card goes back to triage. Before that beat the
        card's own read says what is true of each: `returns_to_triage` for
        the one, `awaiting_confession` for the other."""
        tenant = "00000000-0000-4000-8000-0000000000ff"
        conn = self._campus(tenant, "terminal-triage-only-cnc")
        card = self._turned_away(conn, tenant)
        waiting = self._turned_away(conn, tenant, prior="resolved",
                                    resolve="verified_resolved",
                                    protect="protect_complete")
        worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign)  # fold, anchor
        self.assertEqual(self._holds(conn, tenant, card),
                         [(None, "returns_to_triage", 0)],
                         "the card's read says it waits for a confession "
                         "nobody owes; it goes back to triage")
        self.assertEqual(self._holds(conn, tenant, waiting),
                         [(None, "awaiting_confession", 0)])
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self._assert_terminal(out,
                         {"resolved": 0, "returned": 1, "held": []},
                         "a card reopened from another terminal was taken "
                         "for G-4's reporter-facing branch")
        self.assertEqual((self._base(conn, tenant, card),
                          self._base(conn, tenant, waiting)),
                         ("triaged", "reopened_for_correction"))
        [back] = self._returned(conn, tenant)
        self.assertEqual((back["verdict_error"], back["prior_terminal"]),
                         (True, "closed_not_campus"))

    # ── ruling 118: THE ZERO-AUDIENCE REST ───────────────────────────────
    # The failure modes, written before the code: (F1) a card whose
    # protection reached nobody rests while a recall has not reached the
    # rail; (F2) it rests while a draft is still armed there; (F3) it holds
    # and no read says why; (F4) the hold reaches a card that DID protect
    # someone, which the ruling leaves alone; (F5) it holds a card with
    # nothing armed; (F6) a recall never completes, so the card never
    # rests; (F7) the rail's completion ends a draft's live arm; (F8) it
    # ends an item a dispatcher still holds; (F9) the proof claims the
    # recalled notice reached someone.
    @staticmethod
    def _slot(conn, tenant, card, idx, status="unserved"):
        with conn.cursor() as cur:
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx, status) VALUES (%s,%s,%s,%s)",
                        (tenant, card, idx, status))

    def _approved(self, conn, tenant, card, idx=0):
        """One notice APPROVED on slot `idx` — the triad its CHECKs demand,
        and `notice.approved` staged as `record_approval` stages it, so the
        proof carries the approval a recall supersedes. Returns the notice
        and its approval."""
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, "
                "approver_ref, reason, rendering_hash, artifact) "
                "VALUES (%s,%s,'dean-rivera','the east wing must be told',"
                "'\\x00'::bytea,'{}'::jsonb) RETURNING approval_id::text",
                (tenant, card))
            approval = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, "
                "audience_idx, state, owner_ref, approval_id, expiry) "
                "VALUES (%s,%s,%s,'approved','facilities-day',%s,"
                "now() + interval '2 days') RETURNING notice_id::text",
                (tenant, card, idx, approval))
            notice = cur.fetchone()[0]
        self._stage(conn, tenant, card, "notice.approved", {
            "notice_id": notice, "approval_id": approval,
            "_actor": {"type": "human", "ref": "dean-rivera"}})
        return notice, approval

    def _recall(self, conn, tenant, notice):
        withdraw_from_approved_notice(
            conn, tenant_id=tenant, notice_id=notice, actor_ref="dean-rivera",
            reason=f"the east wing is lit again {self.MARK}")

    def _discharge(self, conn, tenant, card, idx):
        discharge_audience(
            conn, tenant_id=tenant, card_id=card, audience_idx=idx,
            actor_ref="dean-rivera",
            reason=f"nobody is left in the east wing {self.MARK}")

    @staticmethod
    def _rail(conn, tenant, notice):
        with conn.cursor() as cur:
            cur.execute("SELECT outbox_id::text, state FROM spine.outbox "
                        "WHERE tenant_id = %s "
                        "AND payload_ref->>'notice_id' = %s", (tenant, notice))
            return cur.fetchall()

    @staticmethod
    def _protect(conn, tenant, card):
        with conn.cursor() as cur:
            cur.execute("SELECT protect FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s", (tenant, card))
            return cur.fetchone()[0]

    @staticmethod
    def _waits(conn, tenant, card):
        """The card's own read — `GET /cards/{id}/holds`'s reader — of what
        holds its rest, as `(notice, state, reason)`."""
        return [(h.notice_id, h.state, h.reason) for h in
                read_holds(conn, tenant_id=tenant, card_id=card).rest_holds]

    def test_a_ZERO_AUDIENCE_card_RESTS_only_with_NOTHING_ARMED_and_SAYS_WHY(
            self):
        """Ruling 118, witnesses (a), (b) and the ruling's scope (F2–F5,
        F7). Three cards, each protect-complete by a named human's discharge
        after a recall — nobody protected on two of them:

          * NOTHING ARMED — its notice was recalled before any beat armed
            it: it RESTS (a);
          * A DRAFT ARMED — approved, armed, then returned to the seat
            (`reassess.py`'s retouch, which clears the approval and leaves
            the rail item): it stays `active`, held at layer `rest` and
            named `draft_armed` on its own read, and the rail keeps the
            draft's arm, because a human may still re-sign it (b);
          * PROTECTION THAT REACHED SOMEONE (one slot served) — its other
            slot's recall still in flight: it RESTS, because the ruling is
            the zero-audience card's alone."""
        tenant = "00000000-0000-4000-8000-0000000000c1"
        conn = self._campus(tenant, "terminal-zero-rest")
        nothing = self._card(conn, tenant, protect="guiding")
        self._slot(conn, tenant, nothing, 0)
        n0, _ = self._approved(conn, tenant, nothing)
        self._recall(conn, tenant, n0)
        armed = self._card(conn, tenant, protect="guiding")
        self._slot(conn, tenant, armed, 0)
        n1, a1 = self._approved(conn, tenant, armed)
        served = self._card(conn, tenant, protect="guiding")
        self._slot(conn, tenant, served, 0, "served")
        self._slot(conn, tenant, served, 1)
        n2, _ = self._approved(conn, tenant, served, idx=1)
        self.assertEqual(worker._arm_approved(conn, tenant_id=tenant), 2)
        with conn.cursor() as cur:  # `reassess.py`'s retouch, its own CAS
            cur.execute(
                "UPDATE spine.notices SET state = 'pending_approval', "
                "approval_id = NULL WHERE tenant_id = %s AND notice_id = %s "
                "AND state = 'approved' AND approval_id = %s",
                (tenant, n1, a1))
        [(i2, _)] = self._rail(conn, tenant, n2)
        claim_for_send(conn, tenant_id=tenant, outbox_id=i2,
                       claimant="terminal-stalled", lease_seconds=600)
        self._recall(conn, tenant, n2)
        for card, idx in ((nothing, 0), (armed, 0), (served, 1)):
            self._discharge(conn, tenant, card, idx)
        self.assertEqual(
            {c: self._protect(conn, tenant, c)
             for c in (nothing, armed, served)},
            dict.fromkeys((nothing, armed, served), "protect_complete"))

        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, adapter=FakeWire(),
                          sign=self.sign, trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self._assert_terminal(out, {
            "resolved": 2, "returned": 0,
            "held": [{"card_id": armed, "layer": "rest",
                      "detail": f"draft_armed {n1}"}]})
        self.assertEqual(
            {c: self._base(conn, tenant, c) for c in (nothing, armed, served)},
            {nothing: "resolved", armed: "active", served: "resolved"})
        self.assertEqual(self._waits(conn, tenant, armed),
                         [(n1, "pending_approval", "draft_armed")])
        self.assertEqual(self._waits(conn, tenant, served), [])
        self.assertEqual([s for _, s in self._rail(conn, tenant, n1)],
                         ["pending"], "the rail ended a draft's live arm")

    def test_a_ZERO_AUDIENCE_card_WAITS_on_a_RECALL_IN_FLIGHT_then_RESTS_and_its_PROOF_claims_NO_REACH(  # noqa: E501
            self):
        """Ruling 118, witnesses (c) and (d) (F1, F3, F6, F8, F9). A named
        human recalls the card's one notice while a dispatcher holds its
        rail item's claim, then discharges the slot: the track completes
        with nobody protected. The beat holds the card `active`,
        `recall_in_flight` on its own read, and the rail leaves the claimed
        item alone. The claimant wakes; its fence refuses the recalled
        approval and lets the item go; the next beat's rail ENDS it and the
        card rests and seals. The proof a stranger verifies names the recall
        as the approval it superseded, and carries no dispatch, no ending
        that serves and no delivery for that notice — no reach at all."""
        tenant = "00000000-0000-4000-8000-0000000000c2"
        conn = self._campus(tenant, "terminal-zero-recall")
        card = self._card(conn, tenant, protect="guiding")
        self._slot(conn, tenant, card, 0)
        notice, approval = self._approved(conn, tenant, card)
        self.assertEqual(worker._arm_approved(conn, tenant_id=tenant), 1)
        [(item, _)] = self._rail(conn, tenant, notice)
        claim_for_send(conn, tenant_id=tenant, outbox_id=item,
                       claimant="terminal-stalled", lease_seconds=600)
        self._recall(conn, tenant, notice)
        # door 4613's D7 / A5: off the rest gate — `guiding`, its slot still
        # owed — the read carries no rest hold; the card is not resting for
        # a reason the four clauses already name.
        self.assertEqual(self._waits(conn, tenant, card), [])
        self._discharge(conn, tenant, card, 0)
        self.assertEqual(self._protect(conn, tenant, card), "protect_complete")

        wire = FakeWire()
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, adapter=wire,
                          sign=self.sign, trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self._assert_terminal(out, {
            "resolved": 0, "returned": 0,
            "held": [{"card_id": card, "layer": "rest",
                      "detail": f"recall_in_flight {notice}"}]})
        self.assertEqual(self._base(conn, tenant, card), "active")
        self.assertEqual(self._waits(conn, tenant, card),
                         [(notice, "withdrawn", "recall_in_flight")])
        self.assertEqual(self._rail(conn, tenant, notice), [(item, "claimed")],
                         "the rail ended an item a dispatcher still holds")

        with self.assertRaises(EpochStale):
            proceed_to_wire(conn, tenant_id=tenant, outbox_id=item,
                            claimant="terminal-stalled")
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, adapter=wire,
                          sign=self.sign, trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self._assert_terminal(out,
                         {"resolved": 1, "returned": 0, "held": [],
                          "recalled": 1})
        self.assertEqual(self._base(conn, tenant, card), "resolved")
        self.assertEqual(self._rail(conn, tenant, notice),
                         [(item, "dead_letter")])
        self.assertEqual(self._waits(conn, tenant, card), [])
        self.assertEqual(wire.sent, [])

        # (d) THE PROOF'S CLAIM — the export a stranger verifies, read back
        # through its own reader and verified against the pinned authority.
        with tempfile.TemporaryDirectory() as d:
            path = pathlib.Path(d) / "export.json"
            write_export(path, export_card(conn, tenant_id=tenant,
                                           card_id=card))
            export = read_export(path)
        self.assertTrue(verify_export(export, trusted_ca_pem=self.ca).ok)
        mine = [e for e in export["events"] if e["card_id"] == card]
        literals = [e["literal"] for e in mine]
        self.assertEqual(
            [e["literal"] for e in mine
             if e["payload"].get("notice_id") == notice],
            ["notice.approved", "notice.withdrawn"])
        [recalled] = [e["payload"] for e in mine
                      if e["literal"] == "notice.withdrawn"]
        self.assertEqual(
            (recalled["from_state"], recalled["superseded_approval_id"]),
            ("approved", approval))
        self.assertEqual(
            [lit for lit in literals
             if lit in ("notice.dispatched", "notice.resolved",
                        "notice.expired") or lit.startswith("delivery.")],
            [], "the proof claims a reach the recall undid")
        self.assertLess(literals.index("protect.obligation_discharged"),
                        literals.index("card.proof_finalized"))

    def test_a_PENDING_RECALL_completes_and_the_card_RESTS_with_NO_SMS_SEAM(
            self):
        """Door 4613's D5 and A3 (F6 on a campus with no SMS seam): the
        dispatch organ is `unconfigured` there, so a recall the rail must
        still let go would hold the card forever if only that organ completed
        it. The terminal organ completes it itself, per tenant, and the card
        rests in the same beat. (The arm is the worker's own function, called
        as if a seam had been configured once.)"""
        tenant = "00000000-0000-4000-8000-0000000000c3"
        conn = self._campus(tenant, "terminal-zero-noseam")
        card = self._card(conn, tenant, protect="guiding")
        self._slot(conn, tenant, card, 0)
        notice, _ = self._approved(conn, tenant, card)
        self.assertEqual(worker._arm_approved(conn, tenant_id=tenant), 1)
        [(item, _)] = self._rail(conn, tenant, notice)
        self._recall(conn, tenant, notice)
        self._discharge(conn, tenant, card, 0)
        self.assertEqual(self._waits(conn, tenant, card),
                         [(notice, "withdrawn", "recall_in_flight")])

        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self.assertIn("unconfigured", out["dispatch"])
        self._assert_terminal(out, {"resolved": 1, "returned": 0,
                                           "held": [], "recalled": 1})
        self.assertEqual(self._base(conn, tenant, card), "resolved")
        self.assertEqual(self._rail(conn, tenant, notice),
                         [(item, "dead_letter")])
        self.assertEqual(self._waits(conn, tenant, card), [])


if __name__ == "__main__":
    unittest.main()
