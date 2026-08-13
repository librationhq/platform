"""G-22 arc step 2 — THE PROOF CHAIN over the walk's sealed events.

The provable walking skeleton's first REAL proof: the events the 1a walk
seals — `impact.assessed`, `notice.drafted`, `notice.approved` — fold
into `spine.events` as a per-tenant hash chain, and the chain VERIFIES by
the same recomputation a standalone verifier will make:
`row_hash = sha256(prev_hash ‖ canonical_bytes)`, each row's `prev_hash`
the prior row's `row_hash`. This is the differentiator (D-014): proof
that earns trust — recomputed, not asserted.

**ISOLATED TENANT.** `fold_staging` is per-tenant and folds ALL of a
tenant's staged rows; on the shared campus tenant the chain would
interleave every other test's events and folding would mutate state they
depend on. So this seeds its OWN tenant — the chain is exactly this
walk's three events, seq 1·2·3, and nothing else is touched.

**THE HUMAN IS IN THE CHAIN.** `notice.approved` folds with
`actor_type='human'` and the approver's ref — the covenant made
provable: a verifier sees a NAMED PERSON, not the machine, authorized
the reach.

**NOT DONE HERE (step 4's verifier):** re-deriving `canonical_bytes`
from each event's own columns (proving the bytes reflect the event, not
just that the hashes chain). This step proves the hash LINKAGE over the
stored canonical — the chain itself; the standalone verifier adds the
canonicalization check and runs with no access to our systems.
"""
import hashlib
import json
import sys
import pathlib
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

#: A fresh tenant of this run's own — never the shared campus, so the
#: chain is exactly this walk and folding touches nobody else.
TENANT = "00000000-0000-4000-8000-0000000000c2"
#: 0096's witness gets its OWN campus for the same reason, one layer down:
#: `fold_staging` folds ALL of a tenant's staged rows, so sharing a campus
#: with the walk above would make each test's chain depend on which ran first
#: — and this one's whole subject is that the chain does not depend on luck.
TIE_TENANT = "00000000-0000-4000-8000-0000000000c3"
#: How many events the tie witness stages in ONE transaction. The number is
#: the witness's strength: a random tiebreak reproduces insertion order with
#: probability 1/N!, so ten leaves a 1-in-3,628,800 false pass — stated rather
#: than left for a reader to work out, because a probabilistic RED that is not
#: labelled reads as a flake the first time somebody meets it.
TIED_EVENTS = 10
RELEASE = "proof-chain-graph/v1"
NOW = datetime(2026, 8, 5, 4, 0, tzinfo=timezone.utc)
APPROVER = "dean-rivera"


class ProofChain(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'proof-chain','Proof Chain College',"
                "true) ON CONFLICT DO NOTHING", (TENANT,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (TENANT,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (G-22 step 2)',"
                "'2026-08-05','the proof-chain campus') ON CONFLICT DO NOTHING",
                (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (TENANT, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"pc"}'))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class, "
                "provenance) VALUES (%s,%s,%s,'space-pc-1','space','Proof Hall',"
                "'asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (TENANT, RELEASE, cls.ontology))
            # 0096's campus. It needs no graph and no members: the tie witness
            # stages seals DIRECTLY (the shape `run_send` produces), so the
            # only rows it owns are a card and its staged events. It works on
            # its OWN connection (see `_tied_batch`) so its session tenant
            # never has to be swapped in and out from under the walk above.
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'proof-chain-tie','Proof Chain Tie "
                "College',true) ON CONFLICT DO NOTHING", (TIE_TENANT,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _walk(self):
        """A real card through the 1a back seam: assess+draft (machine) →
        approve (a named human). Real producers, so the events are the
        ones production seals, not a fixture of them."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (TENANT,))
            card = str(cur.fetchone()[0])
            for i in range(3):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'space-pc-1','residence',"
                    "%s,'sis.housing',%s,%s)",
                    (TENANT, f"pc-{i:02d}", NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(
            self.conn, tenant_id=TENANT, card_id=card,
            entities=["space-pc-1"], owner_ref="ops-lead", now=NOW)
        record_approval(self.conn, tenant_id=TENANT,
                        notice_id=drafted["notice_id"], approver_ref=APPROVER,
                        reason="the outage affects Proof Hall")
        return card

    def test_THE_WALK_FOLDS_INTO_A_CHAIN_THAT_RECOMPUTES(self):
        self._walk()
        result = fold_staging(self.conn, tenant_id=TENANT)
        self.assertEqual(result["quarantined"], 0,
                         "a walk event was unfoldable (poison)")
        self.assertEqual(
            result["sealed"], 3,
            "the walk did not seal exactly its three events "
            "(impact.assessed, notice.drafted, notice.approved)")

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT seq, literal, actor_type, actor_ref, prev_hash, "
                "row_hash, canonical_bytes FROM spine.events "
                "WHERE tenant_id = %s ORDER BY seq", (TENANT,))
            rows = cur.fetchall()

        self.assertEqual(
            [r[1] for r in rows],
            ["impact.assessed", "notice.drafted", "notice.approved"],
            "the walk's three events did not chain in walk order")
        self.assertEqual([r[0] for r in rows], [1, 2, 3],
                         "the chain seq is not dense from 1")

        # **THE COVENANT IS IN THE SEALED BYTES, not only a column.** The
        # column is what a UI reads; the CHAIN hashes `canonical_bytes`, so
        # the named human must be THERE, or a tamperer could show one
        # approver and seal another and the recompute would stay green. A
        # door proved exactly that gap — so bind BOTH: the column (what the
        # console shows) and the sealed canonical (what the chain proves).
        # Re-deriving the canonical FROM the columns for an ARBITRARY event
        # — catching a column-vs-canonical disagreement in ANY row — is the
        # standalone verifier's job at step 4; here we prove this walk's
        # human is in the bytes the chain seals.
        at, ar = rows[2][2], rows[2][3]
        self.assertEqual((at, ar), ("human", APPROVER),
                         "notice.approved's actor columns do not record the "
                         "named human")
        sealed_actor = json.loads(bytes(rows[2][6]))["actor"]
        self.assertEqual(sealed_actor, {"type": "human", "ref": APPROVER},
                         "the SEALED canonical bytes do not bind the named "
                         "human — the chain would hash a reach nobody owns")

        # **THE PROOF — recompute the chain exactly as a standalone verifier
        # will (D-014):** row_hash = sha256(prev_hash ‖ canonical_bytes),
        # and each prev_hash is the prior row's row_hash. Tamper any event
        # and every hash after it breaks.
        prev = b""
        for seq, _lit, _at, _ar, prev_hash, row_hash, canonical in rows:
            got_prev = bytes(prev_hash) if prev_hash is not None else b""
            self.assertEqual(got_prev, prev,
                             f"seq {seq}: prev_hash is not the prior row's "
                             "row_hash — the chain does not link")
            recomputed = hashlib.sha256(prev + bytes(canonical)).digest()
            self.assertEqual(recomputed, bytes(row_hash),
                             f"seq {seq}: sha256(prev‖canonical) does not "
                             "reproduce row_hash — the seal is unverifiable")
            prev = bytes(row_hash)

    # ── 0096 · THE FOLD'S ORDER IS NOT A COIN TOSS (founder ruling C2-1) ──
    def _tied_batch(self):
        """Stage `TIED_EVENTS` distinguishable seals in ONE transaction —
        `notify/send.py::run_send`'s own shape, which stages
        `notice.dispatched` and one `delivery.endpoint_suppressed` per
        withheld leg inside a single `conn.transaction()` (send.py:440, :459,
        :529). Returns the card and the payloads IN THE ORDER THEY WERE
        STAGED, which is the fact the chain must reproduce and the only fact
        this test holds independently of the database.

        ITS OWN CONNECTION, with its own session tenant: the walk's connection
        carries TENANT's context and this campus is a different one, so
        borrowing it would mean swapping a GUC back and forth between two
        tests whose order the loader picks."""
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (TIE_TENANT,))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (TIE_TENANT,))
            card = str(cur.fetchone()[0])
        staged = [{"notice_id": "n-tie", "member_ref": f"tie-person-{i:02d}",
                   "channel": "sms", "why": "opted_out",
                   "_actor": {"type": "system_job", "ref": "notify.send"}}
                  for i in range(TIED_EVENTS)]
        with conn.transaction():               # ONE transaction, N events
            with conn.cursor() as cur:
                for payload in staged:
                    cur.execute(
                        "INSERT INTO spine.event_staging (tenant_id, card_id,"
                        " literal, payload) VALUES "
                        "(%s,%s,'delivery.endpoint_suppressed',%s)",
                        (TIE_TENANT, card, json.dumps(payload)))
        return conn, card, staged

    def test_A_MULTI_EVENT_TRANSACTION_FOLDS_THE_SAME_CHAIN_EVERY_TIME(self):
        """**0096 — THE FOLD-TIE DEFECT, CURED AT THE ROOT** (founder ruling
        C2-1, THE SECOND COUNCIL 2026-08-13: the living loop's entry
        conditions, *"multi-event txns already make row_hash
        non-reproducible"*).

        `event_staging.created_at` DEFAULTs to `now()` = TRANSACTION START, so
        every event a producer stages in one transaction ties to the
        microsecond; the fold's old tiebreak was `staging_id`, a random uuid.
        That order assigns `seq`, and `seq` is INSIDE the canonical bytes the
        row hashes — so the toss did not merely shuffle a display, it minted a
        DIFFERENT HASH CHAIN over identical facts. Measured before the cure:
        27/200 folded in insertion order, flat across all six permutations of
        three events.

        **THIS WITNESS HOLDS THE PRODUCER'S OWN ORDER INDEPENDENTLY** and
        requires the chain to reproduce it twice over:

          1. the TIE IS REAL — all N rows carry ONE `created_at`, so the
             assertions below are measuring the shape they claim to (without
             this, a future clock change could make the whole test vacuous
             while it kept printing green);
          2. the SEALED ORDER is the STAGED ORDER;
          3. the HASH CHAIN RE-DERIVES from the staged order alone —
             recomputed here in python, byte-for-byte, the way a second fold
             on a second machine would compute it. A chain that agreed only
             with itself would pass under the coin toss, because the recompute
             would read whatever order the toss produced; deriving from the
             INSERTION order is what makes the recompute an independent
             statement rather than a tautology.

        RED-first: revert `fold.py`'s ORDER BY to `created_at, staging_id` and
        both (2) and (3) go RED — with a 1-in-3,628,800 chance of a false pass
        at `TIED_EVENTS = 10`."""
        conn, card, staged = self._tied_batch()

        with conn.cursor() as cur:
            cur.execute("SELECT count(DISTINCT created_at), count(*) FROM "
                        "spine.event_staging WHERE tenant_id = %s AND "
                        "card_id = %s", (TIE_TENANT, card))
            distinct_clock, rows_staged = cur.fetchone()
        self.assertEqual(rows_staged, TIED_EVENTS)
        self.assertEqual(
            distinct_clock, 1,
            f"the {TIED_EVENTS} events staged in ONE transaction carry "
            f"{distinct_clock} distinct created_at values, not 1 — the tie "
            "this test exists to hold has stopped happening, so every "
            "assertion below is now measuring nothing. Find out what changed "
            "before deleting this")

        result = fold_staging(conn, tenant_id=TIE_TENANT)
        self.assertEqual(result["sealed"], TIED_EVENTS)
        self.assertEqual(result["quarantined"], 0)

        with conn.cursor() as cur:
            cur.execute("SELECT seq, payload, prev_hash, row_hash, "
                        "canonical_bytes FROM spine.events WHERE "
                        "tenant_id = %s ORDER BY seq", (TIE_TENANT,))
            sealed = cur.fetchall()

        self.assertEqual(
            [r[1]["member_ref"] for r in sealed],
            [p["member_ref"] for p in staged],
            "the chain sealed a multi-event transaction in an order that is "
            "not the order it was staged in — `seq` was assigned by a "
            "tiebreak that does not know insertion order, so this chain is "
            "one of N! chains the same facts could have produced")

        # (3) THE SAME BYTES A SECOND DERIVATION COMPUTES. `_actor` is lifted
        # out of the payload and into the envelope's `actor` by the fold; that
        # is reproduced here from the staged dict rather than read back from
        # the row, so a fold that sealed the right ORDER with the wrong BYTES
        # is caught by the same assertion.
        prev = b""
        for (seq, _payload, prev_hash, row_hash, _canon), payload in zip(
                sealed, staged):
            envelope = {
                "tenant_id": TIE_TENANT, "seq": seq, "card_id": card,
                "literal": "delivery.endpoint_suppressed",
                "actor": payload["_actor"],
                "payload": {k: v for k, v in payload.items() if k != "_actor"},
            }
            canonical = json.dumps(envelope, sort_keys=True,
                                   separators=(",", ":"),
                                   ensure_ascii=True).encode()
            expected = hashlib.sha256(prev + canonical).digest()
            self.assertEqual(
                bytes(row_hash), expected,
                f"seq {seq}: the sealed row_hash is not the hash a second "
                "derivation from the STAGED ORDER computes — the chain over "
                "these facts is not reproducible, so 'the record cannot be "
                "quietly rewritten' would be a statement about luck")
            got_prev = bytes(prev_hash) if prev_hash is not None else b""
            self.assertEqual(got_prev, prev,
                             f"seq {seq}: the chain does not link")
            prev = expected


if __name__ == "__main__":
    unittest.main()
