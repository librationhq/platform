"""G-22 arc step 4 — THE STANDALONE VERIFIER, against a real export.

Builds an EXPORT from a real walk (chain → Merkle → RFC-3161 anchor) and
runs `proof/verify.py` over it with NO producer imports — the skeptic's
path. The CA is PINNED by the caller (never read from the export). The
honest export PASSES; then each layer is TAMPERED and the verifier FAILS
AT THE RIGHT LAYER — including a door's forgeries: a token that does not
chain to the pinned CA (TIMESTAMP), and a fabricated UNANCHORED event
riding along (COVERAGE). A verifier that could be satisfied by a
self-authored bundle, or that blesses an unanchored event, is worse than
none — these tampers are its proof.

**ISOLATED TENANT** + a LOCAL test-TSA CA (the fixture) the caller trusts
out of band, and a SECOND, untrusted CA (the forger's). **NOT DONE HERE:**
the on-disk export FORMAT (step 5). The production TSA + which CA a skeptic
pins are founder/config choices (step 3).
"""
import base64
import copy
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.store.anchor import checkpoint_card, local_tsa_signer  # noqa: E402
from packages.spine.proof.verify import verify_export  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

TENANT = "00000000-0000-4000-8000-0000000000c4"
RELEASE = "proof-verify-graph/v1"
NOW = datetime(2026, 8, 5, 4, 0, tzinfo=timezone.utc)
APPROVER = "dean-rivera"


def _generate_local_tsa(d):
    def run(*args):
        subprocess.run(["openssl", *args], check=True, capture_output=True,
                       cwd=d, timeout=30)
    run("req", "-x509", "-newkey", "rsa:2048", "-keyout", "ca.key",
        "-out", "ca.crt", "-days", "1", "-nodes", "-subj", "/CN=Verify TSA CA")
    run("req", "-newkey", "rsa:2048", "-keyout", "tsa.key",
        "-out", "tsa.csr", "-nodes", "-subj", "/CN=Verify TSA")
    with open(os.path.join(d, "ext.cnf"), "w") as f:
        f.write("[ext]\nextendedKeyUsage=critical,timeStamping\n")
    run("x509", "-req", "-in", "tsa.csr", "-CA", "ca.crt", "-CAkey", "ca.key",
        "-CAcreateserial", "-out", "tsa.crt", "-days", "1",
        "-extfile", "ext.cnf", "-extensions", "ext")
    with open(os.path.join(d, "tsa.cnf"), "w") as f:
        f.write("[tsa]\nserial=./serial\ncrypto_device=builtin\n"
                "signer_cert=./tsa.crt\ncerts=./ca.crt\nsigner_key=./tsa.key\n"
                "signer_digest=sha256\ndefault_policy=1.2.3.4.1\n"
                "digests=sha256\naccuracy=secs:1\nclock_precision_digits=0\n"
                "ordering=yes\ntsa_name=yes\ness_cert_id_chain=no\n")
    with open(os.path.join(d, "serial"), "w") as f:
        f.write("01\n")


class ProofVerify(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'proof-verify','Proof Verify College',"
                "true) ON CONFLICT DO NOTHING", (TENANT,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (TENANT,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (G-22 step 4)',"
                "'2026-08-05','the proof-verify campus') ON CONFLICT DO NOTHING",
                (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (TENANT, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"pv"}'))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class, "
                "provenance) VALUES (%s,%s,%s,'space-pv-1','space','Verify "
                "Hall','asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (TENANT, RELEASE, cls.ontology))
        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-verify-tsa-")
        _generate_local_tsa(cls.tsa_dir)
        with open(os.path.join(cls.tsa_dir, "ca.crt"), "rb") as f:
            cls.trusted_ca = f.read()
        # A SECOND, UNTRUSTED CA — the forger's. A token chaining only to
        # this must be rejected when the caller pins the real CA.
        cls.other_dir = tempfile.mkdtemp(prefix="libration-other-ca-")
        subprocess.run(
            ["openssl", "req", "-x509", "-newkey", "rsa:2048", "-keyout",
             "o.key", "-out", "o.crt", "-days", "1", "-nodes", "-subj",
             "/CN=Some Other CA"],
            check=True, capture_output=True, cwd=cls.other_dir, timeout=30)
        with open(os.path.join(cls.other_dir, "o.crt"), "rb") as f:
            cls.other_ca = f.read()

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        shutil.rmtree(cls.tsa_dir, ignore_errors=True)
        shutil.rmtree(cls.other_dir, ignore_errors=True)

    def _walk(self):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (TENANT,))
            card = str(cur.fetchone()[0])
            for i in range(3):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'space-pv-1','residence',"
                    "%s,'sis.housing',%s,%s)",
                    (TENANT, f"pv-{card[:8]}-{i}", NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(
            self.conn, tenant_id=TENANT, card_id=card,
            entities=["space-pv-1"], owner_ref="ops-lead", now=NOW)
        record_approval(self.conn, tenant_id=TENANT,
                        notice_id=drafted["notice_id"], approver_ref=APPROVER,
                        reason="the outage affects Verify Hall")
        return card

    def _build_export(self):
        card = self._walk()
        fold_staging(self.conn, tenant_id=TENANT)
        checkpoint_card(self.conn, tenant_id=TENANT, card_id=card,
                        sign=local_tsa_signer(self.tsa_dir))
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT event_id, tenant_id, seq, card_id, literal, "
                "actor_type, actor_ref, payload, canonical_bytes, prev_hash, "
                "row_hash FROM spine.events WHERE tenant_id = %s ORDER BY seq",
                (TENANT,))
            events = []
            for (eid, tid, seq, cid, lit, at, ar, payload, canon,
                 prev, rh) in cur.fetchall():
                events.append({
                    "event_id": str(eid), "tenant_id": str(tid), "seq": seq,
                    "card_id": str(cid) if cid is not None else None,
                    "literal": lit, "actor_type": at, "actor_ref": ar,
                    "payload": payload, "canonical_bytes": bytes(canon),
                    "prev_hash": bytes(prev) if prev is not None else None,
                    "row_hash": bytes(rh),
                })
            cur.execute("SELECT card_id, event_id, leaf_hash FROM "
                        "spine.card_merkle WHERE tenant_id = %s", (TENANT,))
            card_merkle = [{"card_id": str(c), "event_id": str(e),
                            "leaf_hash": bytes(le)} for c, e, le in cur.fetchall()]
            cur.execute("SELECT root_hash, tsa1_ref, seq_from, seq_to FROM "
                        "spine.checkpoints WHERE tenant_id = %s", (TENANT,))
            checkpoints = [{"root_hash": bytes(r), "tsa1_ref": t,
                            "seq_from": sf, "seq_to": st}
                           for r, t, sf, st in cur.fetchall()]
        return {"events": events, "card_merkle": card_merkle,
                "checkpoints": checkpoints}

    def _head(self, export):
        """The pinned head a skeptic obtains out of band (D-141): the
        highest-seq event's seq + row_hash. Bound by the chain, so it is
        unforgeable; the verifier refuses any bundle that does not reach
        it."""
        tip = max(export["events"], key=lambda e: e["seq"])
        return {"seq": tip["seq"], "row_hash": tip["row_hash"]}

    def test_a_MID_CHAIN_WINDOW_cannot_prove_its_own_prefix(self):
        """**THE GENESIS-ROOTING LEG, WHICH THE MODULE CLAIMS IN TWO
        PLACES AND NOTHING WITNESSED.** `verify.py`'s header and layer
        (b)'s own comment both say it: *"The export must be GENESIS-ROOTED
        (the first event's `prev_hash` NULL) — a window that starts
        mid-chain cannot prove its own prefix and fails here honestly."*
        Measured 2026-08-14: seeding the chain walk from the first event's
        own `prev_hash` instead of `b""` — i.e. accepting ANY prefix —
        left `test_a_real_export_VERIFIES_and_every_forgery_FAILS` GREEN.
        Every tamper it drives (payload, row_hash, root, token, foreign
        CA, unanchored event, no checkpoint) leaves the export
        genesis-rooted, so the leg had no witness.

        **WHY IT MATTERS MORE THAN A MISSING ASSERTION.** A window is how
        a partial record is passed off as a whole one: hand a skeptic
        events 40→60 and every hash in it chains, every leaf matches,
        every token verifies. Without this leg `ok=True` would mean "these
        twenty events are internally consistent" while READING as "this is
        the record" — the export could omit the approval that authorized
        a send, or the correction that followed it, and still verify
        green. That is presumed shown as confirmed, in the one artifact
        whose entire job is to be doubted.

        THE ISOLATION: the honest export verifies first, then the ONLY
        change is dropping event one. The verdict asserted is the LAYER —
        `chain`, with genesis named in the detail — because a window that
        merely fails *somewhere* is what the mutation still produced
        (`merkle`, on the shortened card): a shorter card recomputes a
        different root. Naming the layer is what makes this bite the leg
        it is about rather than the first thing that happens to break.

        **⚠ THE SHAPE THIS WITNESS DRIVES IS NOT THE ONE THAT GOES GREEN,
        AND THE FIRST VERSION OF THIS DOCSTRING OVERSTATED IT (the door's
        F3, 2026-08-14).** Dropping event one out of a SINGLE-card export
        shortens that card, so under the genesis mutant it still fails —
        at `merkle`, on the changed root. This test is a real
        discriminator (it asserts the LAYER, and `merkle != chain`), but
        the export that verifies `ok=True, failed_layer=None` under the
        mutant is CARD-ALIGNED: a multi-card export with the genesis card
        dropped WHOLE, so every retained card's root still matches its
        own checkpoint. That is the forgery that reads as a record, and
        it is held by
        `test_a_CARD_ALIGNED_WINDOW_omitting_a_WHOLE_CARD_verifies_NOTHING`
        below. The two are complementary: this one pins the layer, that
        one pins the green.
        """
        export = self._build_export()
        honest = verify_export(export, trusted_ca_pem=self.trusted_ca)
        self.assertTrue(honest.ok,
                        f"the fixture is not a valid export: {honest.detail}")
        self.assertGreater(len(export["events"]), 1,
                           "a one-event export cannot be windowed — this "
                           "witness would prove nothing")

        window = copy.deepcopy(export)
        window["events"] = sorted(window["events"],
                                  key=lambda e: e["seq"])[1:]
        r = verify_export(window, trusted_ca_pem=self.trusted_ca)
        self.assertEqual(
            r.failed_layer, "chain",
            "a MID-CHAIN WINDOW verified, or failed at a layer that is not "
            "the chain's: an export that cannot prove its own prefix must "
            f"fail at (b) and say so (got {r.failed_layer}/{r.detail})")
        self.assertIn("genesis-rooted", r.detail,
                      "the chain refused the window without naming WHY — a "
                      "skeptic reading this cannot tell a windowed export "
                      "from a tampered hash")

    def test_a_CARD_ALIGNED_WINDOW_omitting_a_WHOLE_CARD_verifies_NOTHING(
            self):
        """**THE SHAPE THAT ACTUALLY GOES GREEN WITHOUT GENESIS-ROOTING —
        the door's F3.** A window that cuts a card in half is caught by
        MERKLE for the wrong reason (a shortened card has a different
        root). A window cut ON A CARD BOUNDARY is not: every retained
        card's leaves, root, checkpoint and token are exactly as issued,
        the chain links perfectly from the survivors' own first
        `prev_hash`, and coverage is complete over what remains. Measured
        2026-08-14: with `prev = b""` seeded from `events[0]["prev_hash"]`
        instead, this export returns **`ok=True, failed_layer=None`**.

        WHAT SUCH A BUNDLE OMITS IS THE POINT: the genesis card here is a
        whole walk — `impact.assessed`, `notice.drafted`,
        `notice.approved`. A skeptic handed the window sees a green proof
        of a later card while the assessment that SET THE AUDIENCE and the
        named human's APPROVAL of the reach are simply not in it, and
        nothing in the bundle says anything is missing. That is presumed
        shown as confirmed in the one artifact whose entire job is to be
        doubted — and it is why the export must be genesis-rooted rather
        than merely internally consistent.

        THE ISOLATION: the honest two-card export verifies first; the ONLY
        change is removing the genesis card's events and its leaves. The
        LAYER and the REASON are both asserted, so a bundle that failed
        for some other cause would not satisfy this. The omitted card's
        CHECKPOINT is deliberately left in place and is inert — an
        unclaimed root is never read — and the tip's failure landing at
        `chain` rather than `merkle`/`coverage` is what proves it inert.

        RED-first (2026-08-14): under the genesis mutant `failed_layer`
        is `None` and the assertion reads `None != 'chain'`.
        """
        export = self._build_export()
        if len({e["card_id"] for e in export["events"] if e["card_id"]}) < 2:
            export = self._build_export()   # a SECOND anchored card
        honest = verify_export(export, trusted_ca_pem=self.trusted_ca)
        self.assertTrue(honest.ok,
                        f"the fixture is not a valid export: {honest.detail}")

        by_seq = sorted(export["events"], key=lambda e: e["seq"])
        genesis_card = by_seq[0]["card_id"]
        self.assertIsNotNone(genesis_card,
                             "the lowest-seq event is system-scoped — this "
                             "witness needs a CARD to drop whole")
        self.assertTrue(
            any(e["card_id"] not in (None, genesis_card) for e in by_seq),
            "the export carries only one card, so there is no card-aligned "
            "window to cut — this witness would prove nothing")

        window = copy.deepcopy(export)
        window["events"] = [e for e in window["events"]
                            if e["card_id"] != genesis_card]
        window["card_merkle"] = [m for m in window["card_merkle"]
                                 if m["card_id"] != genesis_card]
        r = verify_export(window, trusted_ca_pem=self.trusted_ca)
        self.assertEqual(
            r.failed_layer, "chain",
            "a CARD-ALIGNED window verified — a bundle that silently omits "
            "an entire walk (its assessment AND the named human's approval) "
            f"read as a whole record (got {r.failed_layer}/{r.detail})")
        self.assertIn("genesis-rooted", r.detail,
                      "the chain refused the window without naming WHY — a "
                      "skeptic cannot tell an omitted card from a tampered "
                      "hash")

    # ── D-141 / THE RECKONING'S BLOCKER: tail-truncation and the head ──
    def _two_card_export(self):
        export = self._build_export()
        if len({e["card_id"] for e in export["events"] if e["card_id"]}) < 2:
            export = self._build_export()  # a SECOND anchored card
        return export

    def _drop_tail_card(self, export):
        by_seq = sorted(export["events"], key=lambda e: e["seq"])
        tail = by_seq[-1]["card_id"]
        self.assertNotEqual(tail, by_seq[0]["card_id"], "need two cards")
        w = copy.deepcopy(export)
        w["events"] = [e for e in w["events"] if e["card_id"] != tail]
        w["card_merkle"] = [m for m in w["card_merkle"] if m["card_id"] != tail]
        return w

    def test_a_TAIL_card_drop_WITH_the_head_pinned_is_REFUSED(self):
        """A whole TRAILING card deleted leaves a validly genesis-rooted
        prefix — the chain cannot tell it from the complete record, the
        PINNED HEAD can. RED-first (pre-D-141): this verified ok=True,
        `failed_layer=None` (the reckoning nailed it live 2026-08-27)."""
        export = self._two_card_export()
        head = self._head(export)  # the TRUE head, pinned out of band
        self.assertTrue(verify_export(export, trusted_ca_pem=self.trusted_ca,
                                      expected_head=head).ok)
        window = self._drop_tail_card(export)
        r = verify_export(window, trusted_ca_pem=self.trusted_ca,
                          expected_head=head)
        self.assertEqual(r.failed_layer, "truncation",
                         f"a deleted trailing card verified under a pinned "
                         f"head (got {r.failed_layer}/{r.detail})")

    def test_a_TAIL_card_drop_with_NO_pin_passes_but_SAYS_SO(self):
        """The honest limit (the founder's ruling): without a pinned head a
        self-contained bundle CANNOT detect its own tail-truncation, so it
        passes — but the verdict names the gap and never claims a
        completeness it cannot prove."""
        window = self._drop_tail_card(self._two_card_export())
        r = verify_export(window, trusted_ca_pem=self.trusted_ca)  # no pin
        self.assertTrue(r.ok, r.detail)
        self.assertIn("HEAD NOT PINNED", r.detail)

    def test_the_signed_seq_range_is_unforgeable(self):
        """The token signs the root BOUND to its seq range (D-141), so
        relabelling seq_to in the bundle makes the token refuse — the head
        cannot be up-claimed."""
        e = copy.deepcopy(self._build_export())
        e["checkpoints"][0]["seq_to"] = e["checkpoints"][0]["seq_to"] + 1000
        r = verify_export(e, trusted_ca_pem=self.trusted_ca)
        self.assertEqual(r.failed_layer, "timestamp",
                         f"a relabelled seq range verified (got "
                         f"{r.failed_layer}/{r.detail})")

    def test_the_honest_export_WITH_the_head_pinned_is_GREEN(self):
        export = self._build_export()
        r = verify_export(export, trusted_ca_pem=self.trusted_ca,
                          expected_head=self._head(export))
        self.assertTrue(r.ok, r.detail)
        self.assertIn("head pinned and reached", r.detail)

    def test_an_export_of_ONLY_SYSTEM_EVENTS_says_it_ANCHORS_NOTHING(self):
        """**THE `if not verified_cards` FLOOR, WHICH I WRONGLY CALLED
        UNREACHABLE (the door's F2).** My annotation on the (P1-1)
        assertion said no isolating witness was possible. It is: an export
        carrying ONLY `card_id=NULL` system events — the exact shape
        `verify.py`'s header names as a LIMITATION — reaches it, because
        `cards` is empty, so the per-card loop never runs and
        `verified_cards` is empty.

        BOTH PATHS REFUSE, so the VERDICT was never in doubt; what the
        floor decides is the REASON A HUMAN READS. At tip:
        *"no checkpoint verified — the export anchors nothing, so it
        proves nothing"* — the truth. With the floor deleted the same
        export is refused as *"event seq 1 (card None) is covered by no
        verified checkpoint"*, which blames a single event for a bundle
        that anchors nothing at all. So this asserts the DETAIL, not the
        verdict — that is the whole of the isolation, and it is why a
        `assertFalse(...ok)` here would measure nothing.

        RED-first (2026-08-14): with the floor deleted the detail reads
        "covered by no verified checkpoint" and the `assertIn` fails.
        """
        envelope = {"tenant_id": TENANT, "seq": 1, "card_id": None,
                    "literal": "access.export_generated",
                    "actor": {"type": "system_job", "ref": "exporter"},
                    "payload": {"scope": "tenant"}}
        canon = json.dumps(envelope, sort_keys=True, separators=(",", ":"),
                           ensure_ascii=True).encode()
        export = {
            "events": [{"event_id": "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa",
                        "tenant_id": TENANT, "seq": 1, "card_id": None,
                        "literal": "access.export_generated",
                        "actor_type": "system_job", "actor_ref": "exporter",
                        "payload": {"scope": "tenant"},
                        "canonical_bytes": canon, "prev_hash": None,
                        "row_hash": hashlib.sha256(canon).digest()}],
            "card_merkle": [], "checkpoints": []}
        r = verify_export(export, trusted_ca_pem=self.trusted_ca)
        self.assertEqual(r.failed_layer, "coverage",
                         f"a tenant-scoped export failed somewhere other "
                         f"than coverage ({r.failed_layer}/{r.detail})")
        self.assertIn(
            "anchors nothing", r.detail,
            "an export that anchors NOTHING was refused as though one "
            "event were uncovered — the reason a human reads blames the "
            "wrong thing, and the floor that states it is gone")

    def test_a_real_export_VERIFIES_and_every_forgery_FAILS(self):
        export = self._build_export()
        ca = self.trusted_ca

        # the honest export verifies, against the PINNED CA, every layer.
        r = verify_export(export, trusted_ca_pem=ca)
        self.assertTrue(r.ok, f"a real export failed to verify: {r.detail}")

        # (a) CANONICAL — a changed payload no longer produces the bytes.
        e = copy.deepcopy(export)
        e["events"][0]["payload"] = {"tampered": "yes"}
        self.assertEqual(verify_export(e, trusted_ca_pem=ca).failed_layer,
                         "canonical", "tampered payload not caught")

        # (b) CHAIN — a changed row_hash breaks sha256(prev‖canonical).
        e = copy.deepcopy(export)
        e["events"][-1]["row_hash"] = b"\x00" * 32
        self.assertEqual(verify_export(e, trusted_ca_pem=ca).failed_layer,
                         "chain", "tampered row_hash not caught")

        # (c) MERKLE — a changed checkpoint root matches no card's root.
        # **THIS TAMPER REACHES ONLY THE *ROOT-LINKAGE* HALF OF LAYER (c),
        # measured 2026-08-14 and annotated rather than rewritten:** it
        # fails at `no checkpoint whose root_hash is this card's Merkle
        # root`, three lines below the LEAF comparison, so deleting the
        # leaf check left this whole test GREEN. The leaf half is held by
        # `test_a_FORGED_card_merkle_LEAF_is_caught` below.
        e = copy.deepcopy(export)
        e["checkpoints"][0]["root_hash"] = b"\x11" * 32
        self.assertEqual(verify_export(e, trusted_ca_pem=ca).failed_layer,
                         "merkle", "tampered checkpoint root not caught")

        # (d) TIMESTAMP — a corrupted token no longer verifies.
        e = copy.deepcopy(export)
        tok = bytearray(base64.b64decode(e["checkpoints"][0]["tsa1_ref"]))
        tok[100] ^= 0xFF
        e["checkpoints"][0]["tsa1_ref"] = base64.b64encode(bytes(tok)).decode()
        self.assertEqual(verify_export(e, trusted_ca_pem=ca).failed_layer,
                         "timestamp", "corrupted token not caught")

        # (P0) FORGERY — the trust anchor is PINNED by the caller, NOT the
        # export. A token that chains only to some OTHER CA (a forger's own)
        # must be rejected when the skeptic pins the real CA. This is the
        # whole point: a self-authored bundle cannot verify.
        self.assertEqual(
            verify_export(export, trusted_ca_pem=self.other_ca).failed_layer,
            "timestamp",
            "a token not chaining to the PINNED CA was accepted — the "
            "verifier trusted the wrong anchor")

        # (e) COVERAGE — a fabricated UNANCHORED event (a valid canonical +
        # chain, card_id NULL, covered by no checkpoint) must NOT ride
        # inside a green proof.
        e = copy.deepcopy(export)
        last = e["events"][-1]
        envelope = {"tenant_id": last["tenant_id"], "seq": last["seq"] + 1,
                    "card_id": None, "literal": "access.export_generated",
                    "actor": {"type": "system_job", "ref": "forger"},
                    "payload": {"forged": True}}
        canon = json.dumps(envelope, sort_keys=True, separators=(",", ":"),
                           ensure_ascii=True).encode()
        rh = hashlib.sha256(last["row_hash"] + canon).digest()
        e["events"].append({
            "event_id": "ffffffff-ffff-4fff-8fff-ffffffffffff",
            "tenant_id": last["tenant_id"], "seq": last["seq"] + 1,
            "card_id": None, "literal": "access.export_generated",
            "actor_type": "system_job", "actor_ref": "forger",
            "payload": {"forged": True}, "canonical_bytes": canon,
            "prev_hash": last["row_hash"], "row_hash": rh})
        r = verify_export(e, trusted_ca_pem=ca)
        self.assertEqual(r.failed_layer, "coverage",
                         "a fabricated unanchored event rode inside a green "
                         f"proof (result: {r.failed_layer}/{r.detail})")

        # (P1-1) NO ANCHOR — an export with no checkpoint proves nothing.
        # **WHAT THIS ACTUALLY MEASURES (2026-08-14 mutation sweep; kept,
        # annotated, never weakened): the SYSTEM-level property, not the
        # `if not verified_cards` floor it reads as guarding.** Deleting
        # that floor leaves this GREEN, because a card with no matching
        # checkpoint already fails at MERKLE one layer up, and a
        # card-less export fails at the per-event COVERAGE check below
        # it.
        #
        # **AND THE SENTENCE THAT STOOD HERE — "the floor is UNREACHABLE
        # BY CONSTRUCTION, no isolating witness is possible" — WAS FALSE,
        # corrected by the door (F3-sweep, 2026-08-14) rather than
        # rewritten away.** It IS reachable: an export of only
        # `card_id=NULL` system events never enters the per-card loop, so
        # `verified_cards` is empty and the floor is what answers. Both
        # paths refuse, so the VERDICT this assertion checks is sound
        # either way — but the REASON differs, and the reason is what a
        # human reads. The isolating witness is
        # `test_an_export_of_ONLY_SYSTEM_EVENTS_says_it_ANCHORS_NOTHING`
        # above, and it asserts the DETAIL for exactly that reason.
        e = copy.deepcopy(export)
        e["checkpoints"] = []
        self.assertFalse(verify_export(e, trusted_ca_pem=ca).ok,
                         "an export anchoring nothing verified green")

    def test_a_FORGED_card_merkle_LEAF_is_caught(self):
        """**LAYER (c)'s LEAF HALF, which nothing witnessed.** `verify.py`
        states two obligations under MERKLE — *"recompute the RFC 6962
        root over a card's PER-CARD leaves"* AND link it to a checkpoint
        *"BY ROOT"* — and the sibling test only ever moved the ROOT.
        Measured 2026-08-14: deleting the leaf comparison
        (`stored.get(e["event_id"]) != leaf`) left the sibling GREEN.

        WHY THE LEAF TABLE MATTERS ON ITS OWN: the root is recomputed
        from the events' `row_hash`es, so a wrong `card_merkle` row never
        moves it — which is exactly why the check must be separate. That
        table is what a skeptic reads to see WHICH events an anchor
        covers; unchecked, an export could ship a leaf table naming a
        different set of events than the root commits to, and the bundle
        would still verify green. An inclusion proof drawn from it would
        attest an event the anchor never covered.

        THE ISOLATION: the honest export verifies; the ONLY change is one
        leaf byte-string. The root still matches its checkpoint and the
        token still verifies, so nothing else in layer (c) or (d) can be
        what fails — and the layer AND the reason are both asserted.

        RED-first (2026-08-14): with the leaf comparison deleted this
        export verifies `ok=True` and both assertions fail.
        """
        export = self._build_export()
        ca = self.trusted_ca
        honest = verify_export(export, trusted_ca_pem=ca)
        self.assertTrue(honest.ok,
                        f"the fixture is not a valid export: {honest.detail}")
        self.assertTrue(export["card_merkle"],
                        "the export carries no card_merkle rows — this "
                        "witness would tamper with nothing")

        e = copy.deepcopy(export)
        e["card_merkle"][0]["leaf_hash"] = b"\x22" * 32
        r = verify_export(e, trusted_ca_pem=ca)
        self.assertEqual(
            r.failed_layer, "merkle",
            "a forged card_merkle LEAF rode inside a green proof — the "
            "table a skeptic reads to see what an anchor covers was never "
            f"checked against the events (got {r.failed_layer}/{r.detail})")
        self.assertIn("leaf", r.detail,
                      "the refusal did not name the leaf — a reader cannot "
                      "tell a forged leaf table from a moved root")


if __name__ == "__main__":
    unittest.main()
