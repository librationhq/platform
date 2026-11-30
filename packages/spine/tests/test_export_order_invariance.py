"""A STRANGER'S VERDICT DOES NOT DEPEND ON THE ORDER OF THE FILE'S ARRAYS
(issue 513): a regression guard on both readers of a card's export.

A stranger who verifies a card's export may receive it re-serialised by
whatever JSON tool sat between the operator and them, its arrays in another
order. Both readers, `proof/verify.py` in process and the standalone
`verifier/verify_libration_export.py` in its own process, must give that
stranger the same verdict, word for word, for any order of the same valid
rows, and must agree with each other on what is anchored. On main both do.
This module keeps them doing so.

THE FAILURE MODES, NAMED BEFORE THE TEST:
  O1  a reader reads `events` in file order: a reordered file breaks the
      chain's linkage check, or names another head, and a valid export is
      refused (the seq sort at `verify.py`'s `events = sorted(...)` and the
      verifier's).
  O2  a reader picks the tenant checkpoint in file order: with two or more
      tenant checkpoints on the campus, the `anchored: tenant chain` line
      names an older one when `checkpoints` is reordered (the `-seq_to`
      sort in each reader's tenant loop).
  O3  a reader's verdict lines follow the file's order of anything else
      (cards, leaves, checkpoint rows): its text differs between orderings.
  O4  the two readers disagree, for one file, on a line after the first:
      which checkpoint anchors a card, or the tenant chain.
  O5  the comparison cannot fail: a control that must refuse in both
      readers (a head pinned one row early; the tail event dropped) is
      refused at `truncation` in each, or this module measures nothing.

THE CAMPUS, fictional (`example.edu`): two reports filed through
`POST /api/reports`; `worker.beat` with a local test authority and a clock
passed in folds and anchors them, one beat per report; a seat closes card A,
then card B, as not the campus's through
`POST /api/console/cards/{id}/not-campus`, a beat after each. So the chain
interleaves A, B, A, B (reversed, B comes first); the campus carries four
tenant checkpoints, each over a longer prefix; and each card carries a stale
checkpoint over its earlier root. Then `store.anchor.checkpoint_card`, the call the beat's chain organ
makes, re-anchors card A over its unchanged root: no route and no beat
re-anchors a card that has no new event, so this one step is a fixture.
A signed-in operator fetches `GET /api/console/cards/{a}/export`; the head
is the walk's own read of `spine.chain_state` (no route publishes it).

THE ORDERINGS: the served file, and each of `events`, `card_merkle` and
`checkpoints` reversed or not, eight files in all, the served bytes untouched
as the first. Each file goes through both readers with the CA and the head
pinned.

WHAT IT WITNESSES (each break applied once to main's reader, the module run
red, the file restored byte for byte; the kill table is in issue 513's pull
request):
  * the seq sort of `events`, in each reader (O1);
  * the tenant loop's `-seq_to` sort, in each reader (O2; this needs two or
    more tenant checkpoints, asserted below), and its first seq read in
    file order;
  * a reader that groups cards in file order (O3), and a reader that picks
    a re-anchored card's latest genTime (O4);
  * the head check skipped (O5).
WHAT IT DOES NOT: the per-card `card_events.sort` and the sort of the
checkpoints over one root are redundant on a valid export (the events are
already in seq order, and the anchoring checkpoint is the earliest genTime,
then the name, whatever the order); removing either turns nothing here red,
which is issue 467's question. Format-1 bundles, merged cards, rows without
`checkpoint_id`, the card-scoped export and a failing row over a card's root
are not exercised. The terminal organ (`worker.py`'s `_terminal`) is a third
reader; it always receives the producer's order (`export.py` orders each
array in SQL), and `test_proof_export` pins that order.
"""
import base64
import collections
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from itertools import product
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.proof.export import read_export  # noqa: E402
from packages.spine.proof.verify import verify_export  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_card, tenant_root)
from packages.spine.store.merkle import leaf_hash, merkle_root  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[3]
VERIFIER = str(ROOT / "verifier" / "verify_libration_export.py")
T1 = db_util.TENANT
SEAT, PW = "dean-rivera", "meridian-sandbox"  # 0092's seeded fictional seat
#: the beat's clock, passed in
NOW = datetime(2026, 11, 30, 9, 0, tzinfo=timezone.utc)
ARRAYS = ("events", "card_merkle", "checkpoints")


def _client():
    from fastapi.testclient import TestClient
    from packages.spine.api.app import app
    return TestClient(app)


class ExportOrderInvariance(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": T1,
            "SPINE_SESSION_SECRET": "test-session-secret",
        })
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.work = tempfile.mkdtemp(prefix="libration-order-")
        cls.addClassCleanup(shutil.rmtree, cls.work, True)
        tsa = os.path.join(cls.work, "tsa")
        os.mkdir(tsa)
        _generate_local_tsa(tsa)
        cls.ca_path = os.path.join(tsa, "ca.crt")
        with open(cls.ca_path, "rb") as f:
            cls.ca = f.read()
        sign, why = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
        assert sign is not None, why
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (T1,))
        cls.client = _client()
        cls.addClassCleanup(cls.client.close)

        def beat():
            out = worker.beat(cls.conn, tenant_id=T1, sign=sign, now=NOW,
                              claimant="fictional-order-513")
            assert out["errors"] == {}, out
            assert out["chain"].get("tenant_anchored") == 1, out

        def report(where):
            r = cls.client.post("/api/reports", json={
                "reporter_ref": f"order-{where}@example.edu",
                "content_text": f"The fictional {where} hall light is out."})
            assert r.status_code == 200, r.text
            return r.json()["card_id"]

        def sign_in():
            r = cls.client.post("/api/console/session/login",
                                json={"handle": SEAT, "password": PW})
            assert r.status_code == 200, r.text

        cls.a = report("Aspen")
        beat()
        cls.b = report("Birch")
        beat()
        for card in (cls.a, cls.b):
            sign_in()
            r = cls.client.post(f"/api/console/cards/{card}/not-campus",
                                json={"reason": "A fictional test card: the "
                                                "hall is not on this campus."})
            assert r.status_code == 200, r.text
            cls.client.cookies.clear()
            beat()
        checkpoint_card(cls.conn, tenant_id=T1, card_id=cls.a, sign=sign)

        [(seq, head)] = cls.conn.execute(
            "SELECT head_seq, head_hash FROM spine.chain_state "
            "WHERE tenant_id = %s", (T1,)).fetchall()
        cls.head = {"seq": seq, "row_hash": bytes(head)}
        r = cls.client.get(f"/api/console/cards/{cls.a}/export")
        assert r.status_code == 401, "the export answered without a session"
        sign_in()
        cls.served = cls.client.get(f"/api/console/cards/{cls.a}/export")
        cls.client.cookies.clear()
        assert cls.served.status_code == 200, cls.served.text

    # ── the two readers ──────────────────────────────────────────────────
    def _write(self, name, data):
        path = os.path.join(self.work, name)
        with open(path, "wb") as f:
            f.write(data)
        return path

    def _both(self, path, head):
        """(in-process result, CLI exit code, CLI stdout) for one file."""
        res = verify_export(read_export(path), trusted_ca_pem=self.ca,
                            expected_head=head)
        cli = subprocess.run(
            [sys.executable, VERIFIER, path, "--ca", self.ca_path,
             "--head", f"{head['seq']}:{head['row_hash'].hex()}"],
            capture_output=True, text=True, timeout=600,
            env={"PATH": os.environ["PATH"]})
        return res, cli.returncode, cli.stdout + cli.stderr

    def _orderings(self):
        """[(name, bytes)] — the served bytes first, then the seven files
        that reverse one or more of the three arrays."""
        bundle = json.loads(self.served.content)
        out = []
        for flips in product((False, True), repeat=3):
            if not any(flips):
                out.append(("served", self.served.content))
                continue
            b = dict(bundle)
            for key, flip in zip(ARRAYS, flips):
                b[key] = bundle[key][::-1] if flip else bundle[key]
            name = "-".join(k for k, f in zip(ARRAYS, flips) if f)
            out.append((name, json.dumps(b).encode()))
        return out

    # ── the campus is the one the claim needs ────────────────────────────
    def test_0_the_campus_carries_what_each_witness_needs(self):
        bundle = json.loads(self.served.content)
        events = bundle["events"]
        self.assertEqual([e["seq"] for e in events],
                         sorted(e["seq"] for e in events),
                         "the producer's order is not seq order")
        self.assertEqual(events[-1]["seq"], self.head["seq"])
        cards = [e["card_id"] for e in events if e["card_id"]]
        self.assertEqual(set(cards), {self.a, self.b})
        # interleaved: A's events lie on both sides of one of B's, and the
        # first card read changes when the events are reversed
        b_seq = min(e["seq"] for e in events if e["card_id"] == self.b)
        self.assertTrue(any(e["card_id"] == self.a and e["seq"] > b_seq
                            for e in events), "the chain is not A, B, A")
        self.assertEqual((cards[0], cards[-1]), (self.a, self.b),
                         "reversing the events does not change the first "
                         "card read")
        first = events[0]["seq"]
        tenant = [c for c in bundle["checkpoints"] if c["seq_from"] == first
                  and base64.b64decode(c["root_hash"]) == tenant_root(
                      [base64.b64decode(e["row_hash"]) for e in events
                       if e["seq"] <= c["seq_to"]])]
        self.assertGreaterEqual(len({c["seq_to"] for c in tenant}), 2,
                                "fewer than two tenant checkpoints: the "
                                "tenant sort is not witnessed")
        self.assertIn(self.head["seq"], {c["seq_to"] for c in tenant})
        a_root = merkle_root([leaf_hash(base64.b64decode(e["row_hash"]))
                              for e in events if e["card_id"] == self.a])
        over_a = [c for c in bundle["checkpoints"]
                  if base64.b64decode(c["root_hash"]) == a_root]
        self.assertEqual(len(over_a), 2, "card A is not re-anchored")
        for key in ARRAYS:
            self.assertGreaterEqual(len(bundle[key]), 2, key)
            self.assertNotEqual(bundle[key], bundle[key][::-1], key)

    # ── O1-O4: eight orderings, both readers ────────────────────────────
    def test_1_eight_orderings_give_one_verdict_per_reader_and_the_readers_agree(self):
        files = self._orderings()
        self.assertEqual(len({data for _, data in files}), 8,
                         "the eight files are not byte-distinct")
        served = json.loads(self.served.content)

        def rows(b):
            return {k: collections.Counter(json.dumps(r, sort_keys=True)
                                           for r in b[k]) for k in ARRAYS}
        verdicts = {}
        for name, data in files:
            with self.subTest(ordering=name):
                b = json.loads(data)
                self.assertEqual(rows(b), rows(served),
                                 "the file does not carry the served rows")
                self.assertEqual({k: v for k, v in b.items()
                                  if k not in ARRAYS},
                                 {k: v for k, v in served.items()
                                  if k not in ARRAYS})
                res, rc, out = self._both(
                    self._write(f"{name}.json", data), self.head)
                verdicts[name] = (res.detail, out)
                said = f"{name}: in-process {res.detail!r}; CLI {rc}: {out!r}"
                self.assertTrue(res.ok, said)
                self.assertEqual(rc, 0, said)
                self.assertTrue(out.startswith("GREEN: 2 anchored card(s); "),
                                said)
                ours, theirs = res.detail.splitlines(), out.splitlines()
                self.assertEqual(ours[1:], theirs[1:],
                                 f"the readers disagree on what is anchored "
                                 f"— {said}")
                anchored = [ln for ln in ours if ln.startswith("anchored: ")]
                self.assertEqual(len(anchored), 3, said)
                self.assertTrue(
                    any(ln.startswith(f"anchored: tenant chain seq "
                                      f"{served['events'][0]['seq']}.."
                                      f"{self.head['seq']} at ")
                        for ln in anchored),
                    f"the tenant line does not name the checkpoint at the "
                    f"head — {said}")
        first = verdicts["served"]
        for name, said in verdicts.items():
            self.assertEqual(said[0], first[0],
                             f"the in-process verdict on {name} is not the "
                             "served file's")
            self.assertEqual(said[1], first[1],
                             f"the standalone verdict on {name} is not the "
                             "served file's")

    # ── O5: the controls refuse at truncation in both readers ───────────
    def test_2_a_pin_one_row_early_and_a_dropped_tail_refuse_in_both(self):
        bundle = json.loads(self.served.content)
        before = bundle["events"][-2]
        early = {"seq": before["seq"],
                 "row_hash": base64.b64decode(before["row_hash"])}
        dropped = dict(bundle, events=bundle["events"][:-1])
        for name, path, head in (
                ("pin-one-early", self._write("served.json",
                                              self.served.content), early),
                ("dropped-tail", self._write(
                    "dropped.json", json.dumps(dropped).encode()), self.head)):
            with self.subTest(control=name):
                res, rc, out = self._both(path, head)
                said = f"{name}: in-process {res.detail!r}; CLI {rc}: {out!r}"
                self.assertEqual(res.failed_layer, "truncation", said)
                self.assertEqual(rc, 1, said)
                self.assertTrue(out.startswith("RED [truncation]: "), said)


if __name__ == "__main__":
    unittest.main()
