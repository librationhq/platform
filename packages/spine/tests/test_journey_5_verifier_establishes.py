"""ESSENTIAL JOURNEY 5 — THE VERIFIER, ESTABLISHING WHAT HAPPENED: one story,
and a stranger's copy of the published CLI is the verdict.

**THE JOURNEY (the capability ledger's J-5):** a stranger verifies an
operator-fetched export with the published CLI. One fictional story on the
living loop's campus: a card reaches `resolved` (D-7's walk, borrowed whole),
harm is found after it closed, a named human corrects and reopens it, the
confession reaches the harmed resident, and the terminal organ returns the
card (U11i). Then a stranger, who holds no session and only what the
operator hands over (the file, the CA and the head, each out of band),
establishes what happened from the bundle alone and refuses every rewrite of
it. The artifact the story ends in is that bundle, GREEN in the CLI's own
process (TESTING_DOCTRINE.md §2's model).

**THE LEGS — each asserts the property and the refusal that proves it:**

| leg | property | refusal |
|---|---|---|
| ① privacy (J-all.privacy) | the export and the ledger are the operator's to read | a cookieless GET of either is the guard's flat 401, naming neither the card nor the harmed resident; a seat asking for a card id not on this campus gets the export's flat 404, the id not echoed |
| ② the verdict (J-5) | the route's bytes, as a file, are GREEN in the CLI's own process, CA and head pinned (the living loop's `_skeptic`) | ④ |
| ③ what happened (J-5, U11i) | this card's story in order; the return is the chain's last word, the machine's, naming the one correction and a checkpoint the bundle carries; the correction and the reopen are the named human's; the card carries EXACTLY two approvals, one per notice (the notice's and the apology's), each naming that human — never the machine, never another seat, never an extra one in any seal order — and the apology's approver is the correction's own actor (C1b) | a forged approval the product sealed faithfully is GREEN in the CLI, so ③ is the reader that refuses it |
| ④a a flipped byte | — | one byte of the correction id the return names: RED [canonical] at the return's seq |
| ④b a rewritten tail event | — | the return rewritten to name no correction, re-hashed, its leaf rewritten: RED [truncation] with the head pinned, RED [merkle] without it |
| ④c a planted imprint | — | on the composed (ESS) path Sectigo's tokens take, a genuine token over ANOTHER digest with this card's digest planted in its reply's unsigned status: RED [timestamp], naming the checkpoint; the honest bundle passes by that same path first |

**WHICH SIDE OF THE LINE.** Every human act is a route — approve, resolve,
assign, acknowledge, answer the clock, attest (inside `_to_the_gate`),
correct, reopen, confess, end the confession, fetch the export. Every
machine act is `worker.beat`. The seams are D-7's, inherited and named in
its own docstring: the CMMS's `closed` through `record_poll`, and the
protect axis written once after D-6's law is read true. The model is
stubbed, both wires are fakes (ruling 71), the authority is the local test
TSA (`worker.assemble_signer`'s `SPINE_LOCAL_TSA_DIR`), and ④c's `openssl`
is the verifier arc's shim that refuses `ts -verify` as Sectigo's tokens do.

**LEGS NOT WALKED — the tree cannot walk them, so they are named, never
stubbed:**

  * **the as-of question** (AC-9; G-A9-a): no query, function or route
    answers "what did the system know about card X at time T". The CLI
    judges only the checkpoints over a card's CURRENT root, so an earlier
    state of a card is not verifiable from the bundle either;
  * **the appeal** (J-1.appeals; AC-13; G-A13-b): ~~nothing produces one.
    The table (0004), its literals (0002) and its permanence guard (0112)
    are the whole of it: no route, service or organ opens, routes or
    answers an appeal;~~ — corrected 2026-10-11, words only (ruling 252,
    maker 4976): the report door opens one and a witnessed seat answers it
    (`packages/spine/appeal.py`), and journey 1's ⑦ walks it into the
    chain its stranger verifies; this journey walks none;
  * **a person's own record** (E10.6; G-A13-a): the export route's own
    docstring names it a future door, not this one;
  * **the export's reach** (J-all.privacy; G-A16-c): the bundle for one card
    is the tenant's whole chain, every payload's person refs in it. This
    campus holds one card, so ① is the only privacy leg walked;
  * **a substituted content blob behind an intact chain** (AC-12): the
    export carries no content and neither verifier reads a commitment.
    Nothing the stranger holds could refuse it.

**WHAT THIS CANNOT DO.** The stranger reads THAT the card returned and FROM
WHICH correction. Whether the return was lawful — every harmed person
reached — is the organ's read (`correction_holds`), witnessed by the living
loop's U11i test; this module does not re-derive it from the bundle, where
a `delivery.state_changed` names a `delivery_id` and never a person.
OpenSSL is this machine's: doors 4506 and 4510 could not verify CI's
OpenSSL 3.0.x.

**RED-FIRST — MEASURED on this module at `9cda4210`, each sabotage applied
to the tree, the module run, the file restored:**

  * the export route without `Depends(require_operator)` → ① RED (200);
  * the ledger route without it → ① RED (200);
  * the export's flat miss echoing the card id → ① RED;
  * the terminal organ's return naming `from_correction: []` → ③ RED;
  * every approval sealed as the machine (`compose.py`'s `_actor` as
    `system_job`) → ③ RED, the CLI still GREEN (door 4549's d1);
  * the apology's approver bound to another seat (`confession.py`'s
    `approver_ref="ops-lead"`) → ③ RED, the CLI still GREEN (its d2);
  * a second approval by another seat on the same notice, sealed BEFORE
    the real one, and again AFTER it (`compose.py`) → ③ RED both ways,
    the CLI still GREEN (its e1, e2);
  * the CLI's CANONICAL layer skipped → ④a RED (the flipped byte is GREEN);
  * the CLI's HEAD check skipped → ④b RED (`[merkle]`, not `[truncation]`);
  * the CLI's composed-path imprint EQUALITY skipped → ④c RED (GREEN over
    a digest no token signed).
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

from packages.spine.tests import stranger_capture as capture
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import worker  # noqa: E402
from packages.spine.proof.verify import _canonical  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_digest, make_query)
from packages.spine.store.merkle import leaf_hash, merkle_root  # noqa: E402
# Modules, not classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_living_loop as loop  # noqa: E402
from packages.spine.tests import test_third_party_verifier as tpv  # noqa: E402
from packages.spine.tests.test_proof_verify import _restatus  # noqa: E402


class VerifierEstablishes(unittest.TestCase):
    # BORROWED WHOLE, never re-typed and never inherited (a subclass would
    # run every LivingLoop test again): the living loop's campus — its
    # `setUpClass` builds this class its own database with `start_db()` —
    # its seams and D-7's walk to the gate; and the verifier arc's ESS shim,
    # which writes into `self.workdir`.
    setUpClass = loop.LivingLoop.__dict__["setUpClass"]
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]
    _understanding = loop.LivingLoop._understanding
    _beat = loop.LivingLoop._beat
    _report = loop.LivingLoop._report
    _notice_of = loop.LivingLoop._notice_of
    _sign_in = loop.LivingLoop._sign_in
    _work_orders_of = loop.LivingLoop._work_orders_of
    _tuple_of = loop.LivingLoop._tuple_of
    _to_the_gate = loop.LivingLoop._to_the_gate
    _authority = loop.LivingLoop._authority
    _skeptic = loop.LivingLoop._skeptic
    _ess_openssl = tpv.TheStandaloneVerifier._ess_openssl

    def _stranger(self, bundle, name, *args):
        """The published CLI in its own process over one COPY of the
        operator's bundle, the CA pinned: its exit status and its words."""
        path = os.path.join(self.workdir, name)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(bundle, f)
        capture.before_invocation(self, name, [sys.executable, tpv.VERIFIER, path, '--ca', self.ca_path, *args])
        r = subprocess.run(
            [sys.executable, tpv.VERIFIER, path, "--ca", self.ca_path, *args],
            capture_output=True, text=True, timeout=600)
        capture.invocation(self, name, r)
        return r.returncode, r.stdout + r.stderr

    def test_a_STRANGER_ESTABLISHES_WHAT_HAPPENED_and_REFUSES_every_REWRITE(
            self):
        sign, ca, self.ca_path = self._authority()
        self.workdir = tempfile.mkdtemp(prefix="libration-j5-")
        self.addCleanup(shutil.rmtree, self.workdir, True)
        waiting = {"resolved": 0, "returned": 0, "held": []}

        def beat(wire=None):
            def stored():
                return self.conn.execute(
                    "SELECT (SELECT count(*) FROM spine.events WHERE tenant_id=%s "
                    "AND literal IN ('card.proof_finalized','card.reterminalized')), "
                    "(SELECT count(*) FROM spine.checkpoints WHERE tenant_id=%s)",
                    (loop.T1, loop.T1)).fetchone()
            before = stored()
            out = worker.beat(self.conn, fold_conn=self.conn, tenant_id=loop.T1,
                              adapter=wire or loop.FakeWire(), sign=sign,
                              trusted_ca_pem=ca, now=loop.NOW)
            self.assertEqual(out["errors"], {})
            terminal = dict(out['terminal'])
            moved = terminal['resolved'] + terminal['returned']
            after = stored()
            self.assertEqual(after[0] - before[0], moved)
            if moved:
                self.assertEqual(terminal.pop('sealing'), {
                    'sealed': moved, 'quarantined': 0, 'anchored': moved,
                    'anchoring': 'on', 'tenant_anchored': 1})
                # Card and domain-separated tenant checkpoints share the one
                # checkpoint store; the terminal seal owes both kinds.
                self.assertGreaterEqual(after[1] - before[1], moved + 1)
            else:
                self.assertNotIn('sealing', terminal)
            self.assertEqual(set(terminal), {'resolved', 'returned', 'held'})
            return terminal

        def sealed(literal):
            return [e["event_id"] for e in self.client.get(
                f"/api/console/cards/{card}/ledger").json()["entries"]
                if e["literal"] == literal]

        # ── WHAT HAPPENED. D-7's walk to the gate, the ending under the
        # pinned authority, then U11i's order: harm found after the card
        # closed, corrected by a named human, reopened, confessed, reached,
        # ended — and the beat returns the card.
        card, notice = self._to_the_gate(
            "The north stair of Loop Hall is dark and its exit sign is out.")
        self.assertEqual(beat(), {"resolved": 1, "returned": 0, "held": []})
        self._sign_in()
        corrected = self.client.post(
            f"/api/console/cards/{card}/corrections",
            json={"reason": "the notice named the north stair, which was "
                            "dark; a resident was sent down it",
                  "corrects_event_id": sealed("notice.approved")[0],
                  "corrects_notice_id": notice,
                  "harmed_recipients": [loop.OKAFOR]})
        self.assertEqual(corrected.status_code, 200, corrected.text)
        reopened = self.client.post(
            f"/api/console/cards/{card}/reopen",
            json={"reason": "the notice sent a resident to the dark stair"})
        self.assertEqual(reopened.status_code, 200, reopened.text)
        self.assertEqual(beat(), waiting)
        [correction] = sealed("correction.issued")
        confessed = self.client.post(
            f"/api/console/cards/{card}/confessions",
            json={"correction_event_id": correction,
                  "expiry": (datetime.now(timezone.utc)
                             + timedelta(days=2)).isoformat()})
        self.assertEqual(confessed.status_code, 200, confessed.text)
        confession, _ = self._notice_of(card, harm=True)
        reaching = loop.FakeWire()
        self.assertEqual(beat(reaching), waiting)
        self.assertEqual(reaching.sent, [loop.EP[loop.OKAFOR]])
        ended = self.client.post(
            f"/api/console/notices/{confession}/resolve",
            json={"reason": "the resident was told by the apology"})
        self.assertEqual(ended.status_code, 200, ended.text)
        self.assertEqual(beat(), {"resolved": 0, "returned": 1, "held": []})
        self.assertEqual(self._tuple_of(card),
                         ("resolved", "verified_resolved", "protect_complete"))

        # ── ① THE STRANGER CANNOT ASK THE ROUTE. The bundle names people,
        # so it is the operator's to fetch and hand over; the refusal names
        # nobody and nothing it guards.
        self.client.cookies.clear()
        for route in ("export", "ledger"):
            asked = self.client.get(f"/api/console/cards/{card}/{route}")
            self.assertEqual(asked.status_code, 401,
                             f"{route}: {asked.text[:400]}")
            self.assertIn("no witnessed session", asked.json()["detail"])
            for guarded in (card, loop.OKAFOR, "member_ref"):
                self.assertNotIn(guarded, asked.text,
                                 f"the {route} refusal names what it guards")
        self._sign_in()
        absent = "00000000-0000-4000-8000-00000000d0e5"
        missing = self.client.get(f"/api/console/cards/{absent}/export")
        self.assertEqual(missing.status_code, 404, missing.text[:400])
        self.assertNotIn(absent, missing.text,
                         "the miss echoes the id: an enumeration oracle")

        # ── ② THE OPERATOR FETCHES; THE STRANGER VERIFIES — the route's
        # bytes, a file, the published CLI in its own process, the CA and
        # the head pinned out of band.
        events = self._skeptic(card, self.ca_path)

        # ── ③ WHAT THE STRANGER ESTABLISHES, FROM THE BUNDLE ALONE.
        this_card = [e for e in events if e["card_id"] == card]
        rest = [e["literal"] for e in this_card]
        for literal in ("report.received", "notice.approved",
                        "card.proof_finalized", "correction.issued",
                        "card.reopened", "notice.approved",
                        "notice.dispatched", "notice.resolved",
                        "card.reterminalized"):
            self.assertIn(literal, rest,
                          f"the verified chain does not carry {literal!r} "
                          f"AFTER the acts before it, ON THIS CARD")
            rest = rest[rest.index(literal) + 1:]
        tail = events[-1]
        self.assertEqual((tail["card_id"], tail["literal"]),
                         (card, "card.reterminalized"),
                         "the return is not the record's last word")
        back = tail["payload"]
        self.assertEqual((back["from_correction"], back["prior_terminal"]),
                         ([correction], "resolved"))
        self.assertIn(correction, {e["event_id"] for e in this_card
                                   if e["literal"] == "correction.issued"},
                      "the return points at a correction the bundle does "
                      "not carry")
        acts = {(e["literal"], e["actor_type"], e["actor_ref"])
                for e in this_card}
        for act in (("correction.issued", "human", loop.SEAT),
                    ("card.reopened", "human", loop.SEAT),
                    ("card.reterminalized", "system_job", "worker.terminal")):
            self.assertIn(act, acts)
        [named] = [(e["actor_type"], e["actor_ref"]) for e in this_card
                   if e["event_id"] == correction]
        self.assertEqual(named, ("human", loop.SEAT))
        # a list, never a dict: every approval in the bundle is counted,
        # so an extra one by any seat, in any seal order, is seen
        approvals = sorted((e["payload"]["notice_id"], e["actor_type"],
                            e["actor_ref"]) for e in this_card
                           if e["literal"] == "notice.approved")
        self.assertEqual(
            approvals, sorted([(notice, "human", loop.SEAT),
                               (confession, *named)]),
            "the approvals on this card are not exactly one per notice by "
            "the human who made it — the machine, another seat, or one "
            "approval too many or too few")
        self._sign_in()
        capture_before = capture.before_response(self, loop.T1)
        captured_response = self.client.get(f"/api/console/cards/{card}/export")
        capture.response(self, "secondary", captured_response, self.ca_path, capture_before)
        bundle = captured_response.json()
        self.assertEqual(sorted(bundle["events"], key=lambda e: e["seq"]),
                         events, "the operator's copy is not the verified one")
        self.assertIn(back["checkpoint_id"],
                      {c["checkpoint_id"] for c in bundle["checkpoints"]},
                      "the return names a checkpoint the bundle does not "
                      "carry")

        # ── ④ EVERY REWRITE IS REFUSED BY THE STRANGER'S CLI, the head it
        # just reached pinned (② proved it is the chain's).
        # ponytail: one card on this campus, so the tail is always this
        # card's; walk a second card here when G-A16-c's shielded export
        # changes what one card's bundle carries.
        head = ("--head",
                f"{tail['seq']}:{base64.b64decode(tail['row_hash']).hex()}")

        def the_return(b):
            [e] = [e for e in b["events"] if e["seq"] == tail["seq"]]
            return e

        # ④a · A FLIPPED BYTE in the correction the return names.
        flipped = copy.deepcopy(bundle)
        ids = the_return(flipped)["payload"]["from_correction"]
        ids[0] = ids[0][:-1] + ("0" if ids[0][-1] != "0" else "1")
        code, said = self._stranger(flipped, "flipped.json", *head)
        self.assertEqual(code, 1, said)
        self.assertTrue(said.startswith(
            f"RED [canonical]: event seq {tail['seq']} "), said)

        # ④b · A REWRITTEN TAIL EVENT: the return names no correction, and
        # the forger re-derives its bytes, its hash and its leaf.
        rewritten = copy.deepcopy(bundle)
        e = the_return(rewritten)
        e["payload"]["from_correction"] = []
        canon = _canonical({"tenant_id": e["tenant_id"], "seq": e["seq"],
                            "card_id": e["card_id"], "literal": e["literal"],
                            "actor": {"type": e["actor_type"],
                                      "ref": e["actor_ref"]},
                            "payload": e["payload"]})
        row = hashlib.sha256(base64.b64decode(e["prev_hash"])
                             + canon).digest()
        e["canonical_bytes"] = base64.b64encode(canon).decode()
        e["row_hash"] = base64.b64encode(row).decode()
        [m] = [m for m in rewritten["card_merkle"]
               if m["event_id"] == e["event_id"]]
        m["leaf_hash"] = base64.b64encode(leaf_hash(row)).decode()
        code, said = self._stranger(rewritten, "rewritten.json", *head)
        self.assertEqual(code, 1, said)
        self.assertTrue(said.startswith("RED [truncation]: "), said)
        code, said = self._stranger(rewritten, "rewritten-unpinned.json")
        self.assertEqual(code, 1, said)
        self.assertTrue(said.startswith(
            f"RED [merkle]: card {card} — no checkpoint carries"), said)

        # ④c · A PLANTED IMPRINT on the composed path: the honest bundle
        # passes BY that path first, or the refusal below measures nothing.
        ess = ("--openssl", self._ess_openssl(), "--explain", *head)
        code, said = self._stranger(bundle, "honest-ess.json", *ess)
        self.assertEqual(code, 0, said)
        self.assertIn("the ESS wrinkle path", said)
        root = merkle_root([leaf_hash(base64.b64decode(e["row_hash"]))
                            for e in this_card])
        planted = copy.deepcopy(bundle)
        [cp] = [c for c in planted["checkpoints"]
                if base64.b64decode(c["root_hash"]) == root]
        digest = checkpoint_digest(root, cp["seq_from"], cp["seq_to"])
        # openssl's hexdump of the digest, as the verifier arc's planted
        # leg renders it (test_third_party_verifier.py)
        dump = "\n".join(
            f"    {o:04x} - " + " ".join(f"{b:02x}" for b in digest[o:o + 8])
            + "-" + " ".join(f"{b:02x}" for b in digest[o + 8:o + 16])
            + "   ................" for o in (0, 16))
        other = sign(make_query(hashlib.sha256(b"another history").digest()))
        cp["tsa1_ref"] = base64.b64encode(
            _restatus(other, "ok\n" + dump)).decode()
        code, said = self._stranger(planted, "planted.json", *ess)
        self.assertEqual(code, 1, "a PLANTED imprint anchored a digest no "
                         f"token signed: {said}")
        self.assertIn(f"RED [timestamp]: card {card} ", said)
        self.assertIn(f"unverified: checkpoint {cp['checkpoint_id']} "
                      f"[timestamp] over card {card}'s root", said)


if __name__ == "__main__":
    unittest.main()
