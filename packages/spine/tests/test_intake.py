# G-12 slice 1, pass 1 — the typed intake path against the LIVE store.
# RED-FIRST (v1.20 governed growth): these tests state the slice's law
# before the code exists.
#
#   · a member report lands as card + report + staged report.received in
#     ONE transaction (§5.7's atomicity law) — half-landing is impossible
#   · the fold seals staging → events with the hash chain linked (0002)
#   · the §5.1a tripwire fires the emergency overlay with NO model,
#     multilingual, and the payload records which lexicon judged
#   · an unverified report still enters (tier is provenance, not a verdict)
#
# Fixtures are fictional-register only (@example.edu).
import hashlib
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402 — D-081.4: a missing dep FAILS loudly, never skips

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.intake.tripwire import TRIPWIRE_VERSION  # noqa: E402
from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402

T = db_util.TENANT


def _connect():
    # autocommit + explicit transaction() blocks — psycopg's recommended
    # shape: intake_report()'s atomic block is a REAL transaction, and the
    # test's own reads never hold an implicit transaction open around it.
    conn = psycopg.connect(db_util.DSN, autocommit=True)
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
    return conn


class IntakeSliceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = _connect()

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def test_report_lands_atomically(self):
        out = intake_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref="member-maya@example.edu",
            verification_tier="authenticated_member",
            content_text="The elevator by the east entrance is not working.",
            provenance={"source": "member_web", "chain": "direct",
                        "time": "reported"})
        card = self._q(
            "SELECT base, overlay FROM spine.cards WHERE card_id = %s",
            out["card_id"])
        self.assertEqual(card, [("received", "none")])
        rep = self._q(
            "SELECT source_channel, verification_tier, shield_level "
            "FROM spine.reports WHERE report_id = %s", out["report_id"])
        self.assertEqual(rep, [("member_web", "authenticated_member",
                                "default")])
        staged = self._q(
            "SELECT literal, folded, payload FROM spine.event_staging "
            "WHERE card_id = %s", out["card_id"])
        self.assertEqual(len(staged), 1)
        literal, folded, payload = staged[0]
        self.assertEqual(literal, "report.received")
        self.assertFalse(folded)
        self.assertEqual(payload["tier"], "authenticated_member")
        self.assertEqual(payload["tripwire"],
                         {"version": TRIPWIRE_VERSION, "hit": False})

    def test_intake_is_one_transaction(self):
        before = self._q("SELECT count(*) FROM spine.cards")[0][0]
        with self.assertRaises(Exception):
            intake_report(
                self.conn, tenant_id=T, source_channel="member_web",
                reporter_ref="member-theo@example.edu",
                verification_tier="authenticated_member",
                content_text=None,  # violates reports.content_text NOT NULL
                provenance={"source": "member_web"})
        after = self._q("SELECT count(*) FROM spine.cards")[0][0]
        self.assertEqual(before, after,
                         "a failed intake must leave NO card behind — "
                         "the atomicity law (§5.7)")

    def test_fold_seals_the_chain(self):
        a = intake_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref="member-ida@example.edu",
            verification_tier="authenticated_member",
            content_text="Water fountain leaking on floor 2.",
            provenance={"source": "member_web"})
        n1 = fold_staging(self.conn, tenant_id=T)
        self.assertGreaterEqual(n1, 1)
        ev = self._q(
            "SELECT seq, prev_hash, row_hash, canonical_bytes "
            "FROM spine.events WHERE card_id = %s "
            "AND literal = 'report.received'", a["card_id"])
        self.assertEqual(len(ev), 1)
        seq_a, prev_a, hash_a, canon_a = ev[0]
        recomputed = hashlib.sha256(
            (bytes(prev_a) if prev_a is not None else b"")
            + bytes(canon_a)).digest()
        self.assertEqual(bytes(hash_a), recomputed,
                         "row_hash must equal sha256(prev_hash ‖ canonical)")
        json.loads(bytes(canon_a).decode())  # canonical bytes are real JSON
        b = intake_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref="member-omar@example.edu",
            verification_tier="authenticated_member",
            content_text="Door closer slams in the west stairwell.",
            provenance={"source": "member_web"})
        fold_staging(self.conn, tenant_id=T)
        ev_b = self._q(
            "SELECT seq, prev_hash FROM spine.events WHERE card_id = %s "
            "AND literal = 'report.received'", b["card_id"])
        seq_b, prev_b = ev_b[0]
        self.assertEqual(seq_b, seq_a + 1)
        self.assertEqual(bytes(prev_b), bytes(hash_a),
                         "the chain must link: prev_hash == prior row_hash")
        left = self._q(
            "SELECT count(*) FROM spine.event_staging WHERE folded = false")
        self.assertEqual(left[0][0], 0)

    def test_tripwire_fires_overlay_english(self):
        out = intake_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref="member-noa@example.edu",
            verification_tier="authenticated_member",
            content_text="There is smoke in the hallway and someone is "
                         "trapped in the elevator.",
            provenance={"source": "member_web"})
        card = self._q("SELECT overlay FROM spine.cards WHERE card_id = %s",
                       out["card_id"])
        self.assertEqual(card, [("engaged",)],
                         "the §5.1a tripwire is model-free and fires the "
                         "overlay axis (H-5: engaged) — redirect is a "
                         "state, not an exit")
        staged = self._q(
            "SELECT payload FROM spine.event_staging WHERE card_id = %s",
            out["card_id"])
        self.assertEqual(staged[0][0]["tripwire"],
                         {"version": TRIPWIRE_VERSION, "hit": True})

    def test_tripwire_is_multilingual(self):
        out = intake_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref="member-luz@example.edu",
            verification_tier="unverified",
            content_text="Hay humo en el pasillo, una persona atrapada.",
            provenance={"source": "member_web"})
        card = self._q("SELECT overlay FROM spine.cards WHERE card_id = %s",
                       out["card_id"])
        self.assertEqual(card, [("engaged",)],
                         "BS-26: the 2:14 AM reporter is disproportionately "
                         "LEP — the floor is multilingual")

    def test_tripwire_recall_bias_door_f1(self):
        # The pass-1 door's F1 (P2): the lexicon had narrowed the law's own
        # seed "gas" and missed the mobile keyboard's curly apostrophe —
        # the precision direction on a recall-biased floor. These lines pin
        # the cure (lexicon v1.2 — see the version history in tripwire.py).
        from packages.spine.intake.tripwire import tripwire_hit
        self.assertTrue(tripwire_hit("I smell gas in the basement"))
        self.assertTrue(tripwire_hit("hay gas en el pasillo"))
        self.assertTrue(tripwire_hit("she can’t breathe"))  # curly '
        self.assertTrue(tripwire_hit("se está desangrando"))
        self.assertFalse(tripwire_hit("the gasket on the door is worn"),
                         "word boundaries still hold — 'gasket' is not "
                         "'gas'")
        # The re-read's catch (v1.1 → v1.2): both-boundary on EVERY word
        # killed plural/inflected recall — only 'gas' had the proven
        # collision. The six regression lines, pinned:
        self.assertTrue(tripwire_hit("he has weapons in the car"))
        self.assertTrue(tripwire_hit("two explosions were heard"))
        self.assertTrue(tripwire_hit("small fires burning on the roof"))
        self.assertTrue(tripwire_hit("dos personas inconscientes"))
        self.assertTrue(tripwire_hit("tiene armas"))
        self.assertTrue(tripwire_hit("hay fuegos en el techo"))

    def test_fold_actor_mapping_door_f7(self):
        # The pass-1 door's F7 (P3): the suite owns what the checker's
        # probes proved — _actor never leaks into the sealed payload and
        # lands in the NOT NULL actor columns.
        out = intake_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref="member-ren@example.edu",
            verification_tier="authenticated_member",
            content_text="Loose handrail on the mezzanine stair.",
            provenance={"source": "member_web"})
        fold_staging(self.conn, tenant_id=T)
        row = self._q(
            "SELECT actor_type, actor_ref, payload FROM spine.events "
            "WHERE card_id = %s AND literal = 'report.received'",
            out["card_id"])[0]
        actor_type, actor_ref, payload = row
        self.assertEqual((actor_type, actor_ref),
                         ("human", "member-ren@example.edu"))
        self.assertNotIn("_actor", payload,
                         "the transport-only _actor key must never enter "
                         "the sealed payload")

    def test_unverified_report_still_enters(self):
        out = intake_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref=None,
            verification_tier="unverified",
            content_text="The bike rack by the library is bent.",
            provenance={"source": "member_web"})
        rep = self._q(
            "SELECT verification_tier FROM spine.reports "
            "WHERE report_id = %s", out["report_id"])
        self.assertEqual(rep, [("unverified",)],
                         "a tier is provenance, never a verdict (Goal §4.1)")

    def test_content_commitment_is_salted_door_f2(self):
        # The pass-1 door's F2 (P2), cured at its own deadline: the sealed
        # payload carries H(salt‖content) with the salt in the per-
        # (person×class×card) DEK envelope (D-022) — never a bare
        # dictionary-attackable hash.
        text = "Exposed wiring near the loading dock door."
        out = intake_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref="member-kai@example.edu",
            verification_tier="authenticated_member",
            content_text=text,
            provenance={"source": "member_web"})
        payload = self._q(
            "SELECT payload FROM spine.event_staging WHERE card_id = %s",
            out["card_id"])[0][0]
        self.assertNotIn("content_sha256", payload,
                         "the bare hash must be gone from the sealed shape")
        com = payload["content_commitment"]
        self.assertEqual(com["alg"], "sha256-salted-v1")
        self.assertNotEqual(com["hex"],
                            hashlib.sha256(text.encode()).hexdigest(),
                            "salted means NOT the bare content hash")
        env = self._q(
            "SELECT dek_id, wrapped_dek, salt_commitment, data_class "
            "FROM spine.dek_registry WHERE tenant_id = %s AND card_id = %s "
            "AND person_ref = %s", T, out["card_id"],
            "member-kai@example.edu")
        self.assertEqual(len(env), 1, "one envelope per person×class×card")
        dek_id, wrapped, salt_com, data_class = env[0]
        self.assertEqual(str(dek_id), com["dek_ref"])
        self.assertEqual(data_class, "report_content")
        salt = bytes(wrapped)
        self.assertGreaterEqual(len(salt), 16)
        self.assertEqual(
            com["hex"], hashlib.sha256(salt + text.encode()).hexdigest(),
            "the commitment must recompute from the envelope's salt")
        self.assertEqual(bytes(salt_com),
                         hashlib.sha256(salt).digest(),
                         "salt_commitment binds which salt was used")

    def test_shred_kills_the_commitment_door_f2(self):
        # E10.3 both directions: after crypto-shred the chain keeps the
        # commitment (proof intact) but the salt is destroyed — the sealed
        # hash is no longer recomputable or dictionary-attackable.
        from packages.spine.store.envelope import shred_envelope
        text = "Handrail loose on the north stair, second floor."
        out = intake_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref="member-svea@example.edu",
            verification_tier="authenticated_member",
            content_text=text,
            provenance={"source": "member_web"})
        fold_staging(self.conn, tenant_id=T)
        env = self._q(
            "SELECT dek_id FROM spine.dek_registry WHERE tenant_id = %s "
            "AND card_id = %s", T, out["card_id"])
        shred_envelope(self.conn, tenant_id=T, dek_id=env[0][0])
        after = self._q(
            "SELECT wrapped_dek, shredded_at FROM spine.dek_registry "
            "WHERE dek_id = %s", env[0][0])[0]
        self.assertEqual(bytes(after[0]), b"",
                         "the shred destroys the salt material")
        self.assertIsNotNone(after[1], "the shred is dated")
        sealed = self._q(
            "SELECT payload FROM spine.events WHERE card_id = %s "
            "AND literal = 'report.received'", out["card_id"])[0][0]
        self.assertIn("content_commitment", sealed,
                      "content gone, proof intact — the sealed record "
                      "keeps the commitment")


if __name__ == "__main__":
    unittest.main()
