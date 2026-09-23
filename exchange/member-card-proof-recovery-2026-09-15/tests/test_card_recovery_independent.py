"""Prepared actual-PG card recovery contracts; no execution on import.

The root supplies exact candidate imports and the bounded worker_chain AST
loader. Fictional staging and local TSA signing are real; no full-worker import,
member API production, external TSA custody, or runtime claim is made here.
"""
from __future__ import annotations

import base64
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from urllib.parse import parse_qsl, urlparse
from uuid import uuid4

import psycopg
from independent_contract_tests import LocalTSA, tree
from packages.spine.store import anchor, fold
from packages.spine.proof import export as proof_export
from packages.spine.proof import verify as proof_verify
import worker_chain


_CONFIG = None
_DEFAULT = object()


def configure(*, admin_dsn, app_dsn, openssl_path, scratch_root):
    global _CONFIG
    for dsn, user in [(admin_dsn, "postgres"), (app_dsn, "proof_candidate")]:
        parsed = urlparse(dsn)
        if (parsed.scheme not in {"postgres", "postgresql"}
                or parsed.hostname != "127.0.0.1" or parsed.port != 9835
                or parsed.username != user or parsed.path != "/postgres"
                or parsed.fragment
                or any(key != "connect_timeout" or value != "3"
                       for key, value in parse_qsl(parsed.query, keep_blank_values=True))):
            raise ValueError("Use only root's worker 4334, port 9835, named-role fixture")
    executable, scratch = Path(openssl_path), Path(scratch_root)
    if not executable.is_absolute() or not scratch.is_absolute() or not scratch.is_dir():
        raise ValueError("Root must provide exact OpenSSL and existing owned scratch")
    _CONFIG = admin_dsn, app_dsn, executable, scratch


def set_tenant(conn, tenant):
    conn.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))


class CountedSigner:
    def __init__(self, signer):
        self.signer, self.calls = signer, 0

    def __call__(self, query):
        self.calls += 1
        return self.signer(query)


class FictionalSignerFailure(RuntimeError):
    pass


class CardRecoveryContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if _CONFIG is None:
            raise RuntimeError("Use the root-reviewed owned-PG harness")
        cls.admin_dsn, cls.app_dsn, executable, scratch = _CONFIG
        cls.temporary = tempfile.TemporaryDirectory(prefix="independent-card-recovery-", dir=scratch)
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.directory = Path(cls.temporary.name)
        cls.trusted = LocalTSA(cls.directory / "trusted", executable)
        cls.foreign = LocalTSA(cls.directory / "foreign", executable)

    def setUp(self):
        self.tenant, self.actor = str(uuid4()), str(uuid4())
        self.admin = self.connect(self.admin_dsn)
        self.addCleanup(self.admin.close)
        self.admin.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
                           "VALUES(%s,%s,'Fictional card recovery campus',true)",
                           (self.tenant, "fictional-card-" + self.tenant))
        self.app = self.connect(self.app_dsn)
        self.addCleanup(self.app.close)
        self.assertEqual(self.app.execute(
            "SELECT current_user,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user"
        ).fetchone(), ("proof_candidate", False, False))
        self.sign = CountedSigner(anchor.local_tsa_signer(str(self.trusted.directory)))
        self.foreign_sign = CountedSigner(anchor.local_tsa_signer(str(self.foreign.directory)))
        self.serial = 0

    def connect(self, dsn):
        conn = psycopg.connect(dsn, autocommit=True, connect_timeout=3)
        try:
            conn.execute("SET statement_timeout='8s'")
            conn.execute("SET lock_timeout='3s'")
            set_tenant(conn, self.tenant)
            return conn
        except BaseException:
            conn.close()
            raise

    def card(self):
        return str(self.admin.execute(
            "INSERT INTO spine.cards(tenant_id,base) VALUES(%s,'triaged') RETURNING card_id",
            (self.tenant,)).fetchone()[0])

    def stage(self, card=None):
        actor = {"type": "human", "ref": self.actor}
        if card is None:
            literal = "access.member_view"
            payload = {"_actor": actor,
                       "scope": {"kind": "member_record", "member_ref": self.actor},
                       "view_kind": "reports", "object_refs": [],
                       "pagination_cutoff": "2026-09-15T00:00:00+00:00",
                       "read_started_at": "2026-09-15T00:00:01+00:00"}
        else:
            literal = "report.received"
            payload = {"_actor": actor, "source": "fictional-card-recovery-fixture"}
        return str(self.admin.execute(
            "INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) "
            "VALUES(%s,%s,%s,%s) RETURNING staging_id",
            (self.tenant, card, literal, json.dumps(payload))).fetchone()[0])

    def fold_only(self, expected=1):
        self.assertEqual(fold.fold_staging(self.admin, tenant_id=self.tenant),
                         {"sealed": expected, "quarantined": 0})

    def seal(self, *, sign=_DEFAULT, ca=_DEFAULT):
        return worker_chain._seal(
            self.admin, tenant_id=self.tenant,
            sign=self.sign if sign is _DEFAULT else sign,
            trusted_ca_pem=self.trusted.ca_pem if ca is _DEFAULT else ca)

    def checkpoint(self, card, *, sign=_DEFAULT, ca=_DEFAULT):
        return anchor.checkpoint_card(
            self.admin, tenant_id=self.tenant, card_id=card,
            sign=self.sign if sign is _DEFAULT else sign,
            trusted_ca_pem=self.trusted.ca_pem if ca is _DEFAULT else ca)

    def snapshot(self, card):
        rows = self.admin.execute(
            "SELECT event_id,seq,row_hash FROM spine.events WHERE tenant_id=%s AND card_id=%s ORDER BY seq",
            (self.tenant, card)).fetchall()
        leaves = [hashlib.sha256(b"\0" + bytes(row[2])).digest() for row in rows]
        root = tree(leaves)
        start, end = rows[0][1], rows[-1][1]
        digest = hashlib.sha256(root + start.to_bytes(8, "big") + end.to_bytes(8, "big")).digest()
        return {"rows": rows, "leaves": leaves, "root": root, "start": start, "end": end, "digest": digest}

    def insert_leaf(self, card, event_id, leaf, *, conn=None):
        (conn or self.admin).execute(
            "INSERT INTO spine.card_merkle(tenant_id,card_id,event_id,leaf_hash) VALUES(%s,%s,%s,%s)",
            (self.tenant, card, event_id, leaf))

    def insert_leaves(self, card, snapshot):
        for row, leaf in zip(snapshot["rows"], snapshot["leaves"]):
            self.insert_leaf(card, row[0], leaf)

    def insert_receipt(self, snapshot, token, *, start=None, end=None):
        return str(self.admin.execute(
            "INSERT INTO spine.checkpoints(tenant_id,seq_from,seq_to,root_hash,tsa1_ref) "
            "VALUES(%s,%s,%s,%s,%s) RETURNING checkpoint_id",
            (self.tenant, snapshot["start"] if start is None else start,
             snapshot["end"] if end is None else end, snapshot["root"], token)).fetchone()[0])

    def receipts(self):
        return self.admin.execute(
            "SELECT checkpoint_id,seq_from,seq_to,root_hash,tsa1_ref,issued_at FROM spine.checkpoints "
            "WHERE tenant_id=%s ORDER BY checkpoint_id", (self.tenant,)).fetchall()

    def leaves(self):
        return self.admin.execute(
            "SELECT card_id,event_id,leaf_hash FROM spine.card_merkle WHERE tenant_id=%s ORDER BY event_id",
            (self.tenant,)).fetchall()

    def head(self):
        row = self.admin.execute("SELECT head_seq,head_hash FROM spine.chain_state WHERE tenant_id=%s",
                                  (self.tenant,)).fetchone()
        return {"seq": row[0], "row_hash": bytes(row[1])}

    def both_exports(self, card):
        values = []
        for label, encoded in [
            ("card", proof_export.export_card(self.app, tenant_id=self.tenant, card_id=card)),
            ("tenant", proof_export.export_tenant(self.app, tenant_id=self.tenant)),
        ]:
            self.serial += 1
            path = self.directory / f"{self._testMethodName}-{label}-{self.serial}.json"
            proof_export.write_export(path, encoded)
            values.append(proof_export.read_export(path))
        return values

    def verify(self, exported):
        return proof_verify.verify_export(exported, trusted_ca_pem=self.trusted.ca_pem,
                                          expected_head=self.head())

    def assert_both_valid(self, card):
        for exported in self.both_exports(card):
            result = self.verify(exported)
            self.assertTrue(result.ok, result.detail)

    def assert_metrics(self, result, *, sealed, cards, tenant, tenant_on=True):
        expected = {"sealed": sealed, "quarantined": 0, "anchored": cards, "anchoring": "on",
                    "card_verification": "configured" if tenant_on else "unconfigured",
                    "tenant_anchored": tenant,
                    "tenant_anchoring": "on" if tenant_on else "unconfigured"}
        self.assertEqual({key: result[key] for key in expected}, expected)

    def test_worker_repairs_bad_receipt_even_when_every_leaf_exists(self):
        card = self.card()
        self.stage(card)
        self.fold_only()
        snapshot = self.snapshot(card)
        self.insert_leaves(card, snapshot)
        self.insert_receipt(snapshot, base64.b64encode(b"fictional invalid DER").decode("ascii"))
        original = self.receipts()[0]
        self.assert_metrics(self.seal(), sealed=0, cards=1, tenant=1)
        self.assertEqual((self.sign.calls, len(self.receipts()), len(self.leaves())), (2, 2, 1))
        self.assertIn(original, self.receipts())
        self.assert_both_valid(card)
        self.assert_metrics(self.seal(), sealed=0, cards=0, tenant=0)
        self.assertEqual(self.sign.calls, 2)

    def test_historical_token_shapes_and_replacement_order_in_both_formats(self):
        card = self.card()
        self.stage(card)
        self.fold_only()
        snapshot = self.snapshot(card)
        self.insert_leaves(card, snapshot)
        historical = [None, "", "!!!", base64.b64encode(b"fictional invalid DER").decode("ascii"),
                      self.foreign.token(snapshot["digest"])]
        for token in historical:
            self.insert_receipt(snapshot, token)
        original = {str(row[0]): row for row in self.receipts()}
        self.assert_metrics(self.seal(), sealed=0, cards=1, tenant=1)
        after = {str(row[0]): row for row in self.receipts()}
        self.assertEqual(len(after), 6)
        self.assertEqual({key: after[key] for key in original}, original)
        exports = self.both_exports(card)
        self.assertNotIn("format", exports[0])
        self.assertEqual(exports[1]["format"], "libration-proof-with-tenant-head-v1")
        for exported in exports:
            good = [cp for cp in exported["checkpoints"] if cp["tsa1_ref"] not in historical]
            bad = [cp for cp in exported["checkpoints"] if cp["tsa1_ref"] in historical]
            self.assertEqual((len(good), len(bad)), (1, 5))
            for index in [0, 2, 5]:
                with self.subTest(format=exported.get("format", "legacy"), good_index=index):
                    candidate = deepcopy(exported)
                    candidate["checkpoints"] = bad[:index] + good + bad[index:]
                    result = self.verify(candidate)
                    self.assertTrue(result.ok, result.detail)
            without_repair = deepcopy(exported)
            without_repair["checkpoints"] = bad
            self.assertFalse(self.verify(without_repair).ok)

    def test_wrong_actual_range_only_refuses_then_exact_range_repairs(self):
        first, second = self.card(), self.card()
        self.stage(first)
        self.stage(second)
        self.fold_only(2)
        snapshot = self.snapshot(first)
        self.insert_leaves(first, snapshot)
        wrong_range = hashlib.sha256(snapshot["root"] + (1).to_bytes(8, "big")
                                     + (2).to_bytes(8, "big")).digest()
        self.insert_receipt(snapshot, self.trusted.token(wrong_range), start=1, end=2)
        self.checkpoint(second)
        anchor.checkpoint_tenant(self.app, tenant_id=self.tenant, sign=self.sign,
                                 trusted_ca_pem=self.trusted.ca_pem)
        for exported in self.both_exports(first):
            result = self.verify(exported)
            self.assertFalse(result.ok)
            self.assertEqual(result.failed_layer, "merkle")
        self.assertIsInstance(self.checkpoint(first), str)
        self.assert_both_valid(first)

    def test_card_growth_retains_old_receipts_and_leaves(self):
        card = self.card()
        self.stage(card)
        self.assert_metrics(self.seal(), sealed=1, cards=1, tenant=1)
        old_receipt, old_leaves = self.receipts()[0], self.leaves()
        self.stage()
        self.stage(card)
        self.assert_metrics(self.seal(), sealed=2, cards=1, tenant=1)
        self.assertIn(old_receipt, self.receipts())
        self.assertTrue(all(row in self.leaves() for row in old_leaves))
        self.assertEqual((len(self.receipts()), len(self.leaves()), self.sign.calls), (2, 2, 4))
        self.assert_both_valid(card)

    def test_invalid_and_failed_signing_add_no_leaves_or_receipts_then_retry(self):
        card = self.card()
        self.stage(card)
        self.stage(card)
        self.fold_only(2)
        snapshot = self.snapshot(card)
        self.insert_leaf(card, snapshot["rows"][0][0], snapshot["leaves"][0])
        before = self.leaves()

        def fail(_query):
            raise FictionalSignerFailure("fictional signer unavailable")

        wrong_digest = hashlib.sha256(b"fictional other card commitment").digest()
        self.assertNotEqual(wrong_digest, snapshot["digest"])
        wrong_token = base64.b64decode(self.trusted.token(wrong_digest), validate=True)
        cases = [("exception", fail, FictionalSignerFailure),
                 ("empty", lambda _query: b"", ValueError),
                 ("malformed", lambda _query: b"fictional invalid DER", ValueError),
                 ("wrong authority", self.foreign_sign, ValueError),
                 ("wrong digest", lambda _query: wrong_token, ValueError)]
        for name, signer, exception in cases:
            with self.subTest(attempt=name):
                with self.assertRaises(exception):
                    self.checkpoint(card, sign=signer)
                self.assertEqual(self.leaves(), before)
                self.assertEqual(self.receipts(), [])
        self.assert_metrics(self.seal(), sealed=0, cards=1, tenant=1)
        self.assertEqual((len(self.leaves()), len(self.receipts())), (2, 1))
        self.assert_both_valid(card)

    def test_worker_bad_new_token_preserves_fold_and_retries(self):
        card = self.card()
        self.stage(card)
        with self.assertRaises(ValueError):
            self.seal(sign=lambda _query: b"fictional invalid DER")
        self.assertEqual(self.head()["seq"], 1)
        self.assertEqual((self.leaves(), self.receipts()), ([], []))
        self.assertEqual(self.admin.execute("SELECT count(*) FROM spine.tenant_checkpoints WHERE tenant_id=%s",
                                           (self.tenant,)).fetchone()[0], 0)
        self.assert_metrics(self.seal(), sealed=0, cards=1, tenant=1)
        self.assert_both_valid(card)

    def test_verified_idle_reuses_receipt_without_signing(self):
        card = self.card()
        self.stage(card)
        self.fold_only()
        receipt = self.checkpoint(card)
        self.assertIsInstance(receipt, str)
        original = self.receipts()
        for _ in range(2):
            self.assertIsNone(self.checkpoint(card))
        self.assertEqual(self.sign.calls, 1)
        self.assertEqual(self.receipts(), original)
        self.assert_metrics(self.seal(), sealed=0, cards=0, tenant=1)
        self.assert_metrics(self.seal(), sealed=0, cards=0, tenant=0)
        self.assertEqual(self.sign.calls, 2)
        self.assert_both_valid(card)

    def test_existing_good_receipt_fills_missing_leaves_without_new_token(self):
        card = self.card()
        self.stage(card)
        self.stage(card)
        self.fold_only(2)
        snapshot = self.snapshot(card)
        self.insert_receipt(snapshot, self.trusted.token(snapshot["digest"]))
        original = self.receipts()
        self.assertEqual(self.leaves(), [])
        self.assertIsNone(self.checkpoint(card))
        self.assertEqual((self.sign.calls, len(self.leaves())), (0, 2))
        self.assertEqual(self.receipts(), original)
        self.assert_metrics(self.seal(), sealed=0, cards=0, tenant=1)
        self.assert_both_valid(card)

    def test_conflicting_existing_leaf_refuses_before_signing(self):
        card = self.card()
        self.stage(card)
        self.fold_only()
        snapshot = self.snapshot(card)
        conflict = bytes(32)
        self.assertNotEqual(conflict, snapshot["leaves"][0])
        self.insert_leaf(card, snapshot["rows"][0][0], conflict)
        before = self.leaves()
        with self.assertRaises(ValueError):
            self.checkpoint(card)
        self.assertEqual((self.sign.calls, self.receipts()), (0, []))
        self.assertEqual(self.leaves(), before)

    def test_conflict_inserted_during_signing_rolls_back_producer_writes(self):
        # Declared deterministic interleaving: a real second connection writes
        # after the initial read, inside the signer callback. No query is mocked.
        card = self.card()
        self.stage(card)
        self.stage(card)
        self.fold_only(2)
        snapshot = self.snapshot(card)
        conflict = bytes(32)
        self.assertNotEqual(conflict, snapshot["leaves"][1])

        def race(query):
            with self.connect(self.admin_dsn) as writer:
                self.insert_leaf(card, snapshot["rows"][1][0], conflict, conn=writer)
            return self.sign(query)

        with self.assertRaises(ValueError):
            self.checkpoint(card, sign=race)
        self.assertEqual(self.sign.calls, 1)
        self.assertEqual(self.receipts(), [])
        remaining = self.leaves()
        self.assertEqual(len(remaining), 1)
        self.assertEqual((str(remaining[0][1]), bytes(remaining[0][2])),
                         (str(snapshot["rows"][1][0]), conflict))

    def test_correct_hash_attributed_to_wrong_card_refuses_without_signing(self):
        target, wrong_card = self.card(), self.card()
        self.stage(target)
        self.fold_only()
        snapshot = self.snapshot(target)
        self.insert_leaf(wrong_card, snapshot["rows"][0][0], snapshot["leaves"][0])
        before = self.leaves()
        with self.assertRaises(ValueError):
            self.checkpoint(target)
        self.assertEqual((self.sign.calls, self.receipts()), (0, []))
        self.assertEqual(self.leaves(), before)

    def test_missing_ca_retains_unverified_additive_calls_and_old_worker_cadence(self):
        card = self.card()
        self.stage(card)
        self.fold_only()
        first = anchor.checkpoint_card(self.admin, tenant_id=self.tenant, card_id=card,
                                       sign=lambda _query: b"fictional invalid DER")
        second = self.checkpoint(card, sign=lambda _query: b"", ca=None)
        self.assertIsInstance(first, str)
        self.assertIsInstance(second, str)
        self.assertNotEqual(first, second)
        original = self.receipts()
        self.assert_metrics(self.seal(ca=None), sealed=0, cards=0, tenant=0, tenant_on=False)
        self.assertEqual((self.sign.calls, len(self.receipts())), (0, 2))
        self.assert_metrics(self.seal(), sealed=0, cards=1, tenant=1)
        self.assertTrue(all(row in self.receipts() for row in original))
        self.assert_both_valid(card)

    def test_invalid_explicit_ca_refuses_without_new_evidence(self):
        card = self.card()
        self.stage(card)
        self.fold_only()
        for ca in [b"", "fictional non-bytes CA"]:
            with self.subTest(ca_type=type(ca).__name__):
                with self.assertRaises(ValueError):
                    self.checkpoint(card, ca=ca)
        self.assertEqual((self.sign.calls, self.leaves(), self.receipts()), (0, [], []))

    def test_wrong_tenant_refuses_before_card_write_or_worker_fold(self):
        card = self.card()
        staged = self.stage(card)
        for context in ["", str(uuid4())]:
            set_tenant(self.admin, context)
            try:
                with self.assertRaises(ValueError):
                    self.checkpoint(card)
                with self.assertRaises(ValueError):
                    self.seal()
            finally:
                set_tenant(self.admin, self.tenant)
            self.assertEqual((self.sign.calls, self.leaves(), self.receipts()), (0, [], []))
            self.assertFalse(self.admin.execute(
                "SELECT folded FROM spine.event_staging WHERE tenant_id=%s AND staging_id=%s",
                (self.tenant, staged)).fetchone()[0])
        self.assert_metrics(self.seal(), sealed=1, cards=1, tenant=1)
        self.assert_both_valid(card)


if __name__ == "__main__":
    raise SystemExit("Prepared only: use the root-reviewed owned PostgreSQL harness")
