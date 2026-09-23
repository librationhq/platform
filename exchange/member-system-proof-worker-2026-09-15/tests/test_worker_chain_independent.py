"""Prepared actual-PG worker-chain contracts; no execution on import.

worker_chain must be the root-reviewed AST extraction, never the full worker.
All staged events and local TSA identities are fictional. This suite does not
exercise member API production, beat's other organs, or external TSA custody.
"""
from __future__ import annotations

import base64
from contextlib import ExitStack, contextmanager
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import parse_qsl, urlparse
from uuid import uuid4

import psycopg
from independent_contract_tests import LocalTSA, tenant_digest
from packages.spine.store import anchor, fold
from packages.spine.proof import export as proof_export
from packages.spine.proof import verify as proof_verify
import worker_chain


_CONFIG = None
_DEFAULT = object()


def configure(*, admin_dsn, app_dsn, openssl_path, scratch_root):
    """Only root's named owned fixture; no environment or target discovery."""
    global _CONFIG
    for dsn, user in [(admin_dsn, "postgres"), (app_dsn, "proof_candidate")]:
        parsed = urlparse(dsn)
        if (parsed.scheme not in {"postgres", "postgresql"}
                or parsed.hostname != "127.0.0.1" or parsed.port != 9834
                or parsed.username != user or parsed.path != "/postgres"
                or parsed.fragment
                or any(key != "connect_timeout" or value != "3"
                       for key, value in parse_qsl(parsed.query, keep_blank_values=True))):
            raise ValueError("Use only root's worker 4333, port 9834, named-role fixture")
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


class WorkerChainContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if _CONFIG is None:
            raise RuntimeError("Use the root-reviewed owned-PG harness")
        cls.admin_dsn, cls.app_dsn, executable, scratch = _CONFIG
        cls.temporary = tempfile.TemporaryDirectory(prefix="independent-worker-chain-", dir=scratch)
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.directory = Path(cls.temporary.name)
        cls.trusted = LocalTSA(cls.directory / "trusted", executable)
        cls.foreign = LocalTSA(cls.directory / "foreign", executable)

    def setUp(self):
        self.tenant, self.actor = str(uuid4()), str(uuid4())
        self.admin = self.connect(self.admin_dsn)
        self.addCleanup(self.admin.close)
        self.admin.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
                           "VALUES(%s,%s,'Fictional worker proof campus',true)",
                           (self.tenant, "fictional-worker-" + self.tenant))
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
            payload = {"_actor": actor, "source": "fictional-worker-proof-fixture"}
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

    def checkpoint(self, *, conn=None, sign=_DEFAULT, ca=_DEFAULT):
        return anchor.checkpoint_tenant(
            conn or self.app, tenant_id=self.tenant,
            sign=self.sign if sign is _DEFAULT else sign,
            trusted_ca_pem=self.trusted.ca_pem if ca is _DEFAULT else ca)

    def head(self):
        row = self.admin.execute(
            "SELECT head_seq,head_hash FROM spine.chain_state WHERE tenant_id=%s",
            (self.tenant,)).fetchone()
        return {"seq": row[0], "row_hash": bytes(row[1])}

    def receipts(self):
        return self.admin.execute(
            "SELECT checkpoint_id,version,head_seq,head_hash,tsa1_ref FROM spine.tenant_checkpoints "
            "WHERE tenant_id=%s ORDER BY checkpoint_id", (self.tenant,)).fetchall()

    def event_count(self):
        return self.admin.execute("SELECT count(*) FROM spine.events WHERE tenant_id=%s",
                                  (self.tenant,)).fetchone()[0]

    def card_checkpoint_count(self):
        return self.admin.execute("SELECT count(*) FROM spine.checkpoints WHERE tenant_id=%s",
                                  (self.tenant,)).fetchone()[0]

    def assert_metrics(self, result, *, sealed, cards, tenant, card_on=True, tenant_on=True):
        expected = {"sealed": sealed, "quarantined": 0, "anchored": cards,
                    "anchoring": "on" if card_on else "unconfigured",
                    "tenant_anchored": tenant,
                    "tenant_anchoring": "on" if tenant_on else "unconfigured"}
        self.assertEqual({key: result[key] for key in expected}, expected)
        self.assertIs(type(result["tenant_anchored"]), int)

    def export_and_verify(self, *, ca=None):
        self.serial += 1
        path = self.directory / f"{self._testMethodName}-{self.serial}.json"
        proof_export.write_export(path, proof_export.export_tenant(self.app, tenant_id=self.tenant))
        exported = proof_export.read_export(path)
        verdict = proof_verify.verify_export(
            exported, trusted_ca_pem=self.trusted.ca_pem if ca is None else ca,
            expected_head=self.head())
        return exported, verdict

    @contextmanager
    def inert_other_organs(self):
        """Declared instrumentation: only chain's production body executes.

        The extracted beat gets inert named stand-ins for every unrelated
        organ. They prove call continuation/order, not those organs' behavior.
        """
        visited = []

        def inert(name):
            def call(conn, *, tenant_id, **_kwargs):
                self.assertIs(conn, self.admin)
                self.assertEqual(tenant_id, self.tenant)
                visited.append(name)
                return {"fixture_inert": name}
            return call

        with ExitStack() as stack:
            for name in ["_understand", "_expire", "_dispatch", "_sweep", "_route_ratified",
                         "sweep_stale", "sweep_pages", "_mark_beat"]:
                stack.enter_context(patch.object(worker_chain, name, inert(name), create=True))
            yield visited

    def beat(self, *, sign=_DEFAULT):
        # Object sentinels open the unrelated seam gates, with every unrelated
        # implementation explicitly replaced by inert_other_organs above.
        return worker_chain.beat(
            self.admin, tenant_id=self.tenant,
            sign=self.sign if sign is _DEFAULT else sign,
            trusted_ca_pem=self.trusted.ca_pem, adapter=object(),
            understanding=object(), window_at=object(), claimant="fictional-worker-contract")

    def assert_inert_organs_continued(self, visited):
        self.assertEqual(visited, ["_understand", "_expire", "_dispatch", "_sweep",
                                   "_route_ratified", "sweep_stale", "sweep_pages", "_mark_beat"])

    def test_extracted_beat_passes_explicit_ca_to_real_chain(self):
        self.stage()
        with self.inert_other_organs() as visited:
            result = self.beat()
        self.assertEqual(result["errors"], {})
        self.assert_metrics(result["chain"], sealed=1, cards=0, tenant=1)
        self.assert_inert_organs_continued(visited)
        self.assertEqual(result["stale"], {"fixture_inert": "sweep_stale"})
        self.assertEqual((self.sign.calls, len(self.receipts())), (1, 1))
        self.assertTrue(self.export_and_verify()[1].ok)

    def test_extracted_beat_reports_chain_error_and_continues_then_retries(self):
        self.stage()

        def fail(_query):
            raise FictionalSignerFailure("fictional signer unavailable")

        with self.inert_other_organs() as visited:
            result = self.beat(sign=fail)
        self.assertEqual(result["errors"], {"chain": "FictionalSignerFailure: fictional signer unavailable"})
        self.assertNotIn("chain", result)
        self.assert_inert_organs_continued(visited)
        self.assertEqual((self.event_count(), len(self.receipts())), (1, 0))
        with self.inert_other_organs() as retried:
            result = self.beat()
        self.assertEqual(result["errors"], {})
        self.assert_metrics(result["chain"], sealed=0, cards=0, tenant=1)
        self.assert_inert_organs_continued(retried)
        self.assertTrue(self.export_and_verify()[1].ok)

    def test_empty_tenant_and_zero_head_do_not_sign_or_insert(self):
        # First call has no sequencer; empty folding creates the zero head.
        self.assertIsNone(self.checkpoint())
        for _ in range(2):
            self.assert_metrics(self.seal(), sealed=0, cards=0, tenant=0)
        self.assertIsNone(self.checkpoint())
        self.assertEqual((self.sign.calls, self.event_count(), len(self.receipts())), (0, 0, 0))

    def test_system_staging_worker_receipt_file_and_unchanged_cadence(self):
        self.stage()
        self.assert_metrics(self.seal(), sealed=1, cards=0, tenant=1)
        original = self.receipts()
        exported, verdict = self.export_and_verify()
        self.assertTrue(verdict.ok, verdict.detail)
        self.assertEqual([(e["card_id"], e["literal"], e["actor_type"], e["actor_ref"])
                          for e in exported["events"]],
                         [(None, "access.member_view", "human", self.actor)])
        self.assertNotIn("_actor", exported["events"][0]["payload"])
        for _ in range(2):
            self.assert_metrics(self.seal(), sealed=0, cards=0, tenant=0)
        self.assertIsNone(self.checkpoint())
        self.assertEqual(self.sign.calls, 1)
        self.assertEqual(self.receipts(), original)
        self.stage()
        self.assert_metrics(self.seal(), sealed=1, cards=0, tenant=1)
        self.assertEqual((self.sign.calls, len(self.receipts())), (2, 2))
        self.assertTrue(self.export_and_verify()[1].ok)

    def test_mixed_worker_preserves_card_counts_and_full_proof_coverage(self):
        first, second = self.card(), self.card()
        for card in [first, None, first, second]:
            self.stage(card)
        self.assert_metrics(self.seal(), sealed=4, cards=2, tenant=1)
        self.assertEqual((self.sign.calls, self.card_checkpoint_count(), len(self.receipts())), (3, 2, 1))
        exported, verdict = self.export_and_verify()
        self.assertTrue(verdict.ok, verdict.detail)
        self.assertEqual([e["card_id"] for e in exported["events"]], [first, None, first, second])
        self.assertEqual(len(exported["card_merkle"]), 3)
        self.assert_metrics(self.seal(), sealed=0, cards=0, tenant=0)
        self.assertEqual((self.sign.calls, self.card_checkpoint_count(), len(self.receipts())), (3, 2, 1))

    def test_sign_exception_keeps_folded_events_and_retry_repairs(self):
        self.stage()

        def fail(_query):
            raise FictionalSignerFailure("fictional signer unavailable")

        failing = CountedSigner(fail)
        with self.assertRaises(FictionalSignerFailure):
            self.seal(sign=failing)
        self.assertEqual((failing.calls, self.event_count(), len(self.receipts())), (1, 1, 0))
        self.assert_metrics(self.seal(), sealed=0, cards=0, tenant=1)
        self.assertTrue(self.export_and_verify()[1].ok)

    def test_invalid_authority_digest_and_token_attempts_insert_nothing(self):
        self.stage()
        self.fold_only()
        head = self.head()
        wrong = hashlib.sha256(b"fictional unrelated timestamp query").digest()
        self.assertNotEqual(wrong, tenant_digest(self.tenant, head["seq"], head["row_hash"]))
        wrong_token = base64.b64decode(self.trusted.token(wrong), validate=True)
        cases = [
            ("malformed", lambda _query: b"fictional invalid ASN.1"),
            ("empty", lambda _query: b""),
            ("wrong type", lambda _query: "fictional token text"),
            ("wrong authority", self.foreign_sign),
            ("wrong digest", lambda _query: wrong_token),
        ]
        for name, signer in cases:
            with self.subTest(attempt=name):
                with self.assertRaises(ValueError):
                    self.checkpoint(sign=signer)
                self.assertEqual(self.receipts(), [])
        self.assert_metrics(self.seal(), sealed=0, cards=0, tenant=1)
        self.assertTrue(self.export_and_verify()[1].ok)

    def test_invalid_historical_receipts_remain_and_valid_replacement_exports(self):
        self.stage()
        self.fold_only()
        head = self.head()
        foreign = self.foreign.token(tenant_digest(self.tenant, head["seq"], head["row_hash"]))
        for token in ["!!!", base64.b64encode(b"fictional invalid DER").decode("ascii"), foreign]:
            self.admin.execute(
                "INSERT INTO spine.tenant_checkpoints(tenant_id,head_seq,head_hash,tsa1_ref) "
                "VALUES(%s,%s,%s,%s)", (self.tenant, head["seq"], head["row_hash"], token))
        original = {str(row[0]): row for row in self.receipts()}
        self.assertFalse(self.export_and_verify()[1].ok)
        self.assert_metrics(self.seal(), sealed=0, cards=0, tenant=1)
        after = {str(row[0]): row for row in self.receipts()}
        self.assertEqual(len(after), 4)
        self.assertEqual({key: after[key] for key in original}, original)
        exported, verdict = self.export_and_verify()
        self.assertTrue(verdict.ok, verdict.detail)
        self.assertEqual(len(exported["tenant_checkpoints"]), 4)
        self.assert_metrics(self.seal(), sealed=0, cards=0, tenant=0)
        self.assertEqual(self.sign.calls, 1)

    def test_changed_ca_rechecks_receipts_and_adds_a_valid_replacement(self):
        self.stage()
        self.assert_metrics(self.seal(), sealed=1, cards=0, tenant=1)
        original = self.receipts()[0]
        self.assertFalse(self.export_and_verify(ca=self.foreign.ca_pem)[1].ok)
        self.assert_metrics(self.seal(sign=self.foreign_sign, ca=self.foreign.ca_pem),
                            sealed=0, cards=0, tenant=1)
        self.assertEqual(len(self.receipts()), 2)
        self.assertIn(original, self.receipts())
        self.assertTrue(self.export_and_verify(ca=self.foreign.ca_pem)[1].ok)
        self.assert_metrics(self.seal(sign=self.foreign_sign, ca=self.foreign.ca_pem),
                            sealed=0, cards=0, tenant=0)
        self.assert_metrics(self.seal(), sealed=0, cards=0, tenant=0)
        self.assertEqual((self.sign.calls, self.foreign_sign.calls, len(self.receipts())), (1, 1, 2))

    def test_missing_signer_or_ca_keeps_folding_and_legacy_card_anchoring(self):
        self.stage()
        self.assert_metrics(self.seal(sign=None), sealed=1, cards=0, tenant=0,
                            card_on=False, tenant_on=False)
        card = self.card()
        self.stage(card)
        self.assert_metrics(self.seal(ca=None), sealed=1, cards=1, tenant=0, tenant_on=False)
        self.stage()
        self.assert_metrics(self.seal(ca=b""), sealed=1, cards=0, tenant=0, tenant_on=False)
        self.stage()
        self.assert_metrics(self.seal(sign=None, ca=None), sealed=1, cards=0, tenant=0,
                            card_on=False, tenant_on=False)
        self.assertEqual((self.event_count(), self.card_checkpoint_count(), len(self.receipts())), (4, 1, 0))
        self.assertEqual(self.sign.calls, 1)
        self.assert_metrics(self.seal(), sealed=0, cards=0, tenant=1)
        self.assertTrue(self.export_and_verify()[1].ok)

    def test_direct_api_requires_ca_and_signer_before_empty_or_cached_result(self):
        for populated in [False, True]:
            if populated:
                self.stage()
                self.assert_metrics(self.seal(), sealed=1, cards=0, tenant=1)
            before = self.receipts()
            for ca in [None, b"", "fictional non-bytes CA"]:
                with self.subTest(populated=populated, ca_type=type(ca).__name__):
                    with self.assertRaises(ValueError):
                        self.checkpoint(ca=ca)
            for signer in [None, "fictional non-callable signer"]:
                with self.subTest(populated=populated, signer_type=type(signer).__name__):
                    with self.assertRaises(ValueError):
                        self.checkpoint(sign=signer)
            with self.assertRaises(TypeError):
                anchor.checkpoint_tenant(self.app, tenant_id=self.tenant, sign=self.sign)
            self.assertEqual(self.receipts(), before)

    def test_wrong_admin_tenant_refuses_before_folding_queued_staging(self):
        staged = self.stage()
        for context in ["", str(uuid4())]:
            set_tenant(self.admin, context)
            try:
                with self.assertRaises(ValueError):
                    self.seal()
            finally:
                set_tenant(self.admin, self.tenant)
            self.assertEqual(self.event_count(), 0)
            self.assertFalse(self.admin.execute(
                "SELECT folded FROM spine.event_staging WHERE tenant_id=%s AND staging_id=%s",
                (self.tenant, staged)).fetchone()[0])
            self.assertEqual(self.receipts(), [])
        self.assertEqual(self.sign.calls, 0)
        self.assert_metrics(self.seal(), sealed=1, cards=0, tenant=1)
        for conn in [self.admin, self.app]:
            set_tenant(conn, str(uuid4()))
            try:
                with self.assertRaises(ValueError):
                    self.checkpoint(conn=conn)
            finally:
                set_tenant(conn, self.tenant)
        self.assertEqual((self.sign.calls, len(self.receipts())), (1, 1))

    def test_mismatched_or_rewound_chain_state_refuses_without_signing(self):
        self.stage()
        self.stage()
        self.fold_only(2)
        head = self.head()
        first = self.admin.execute("SELECT row_hash FROM spine.events WHERE tenant_id=%s AND seq=1",
                                   (self.tenant,)).fetchone()[0]
        for seq, value in [(2, bytes(32)), (1, bytes(first)), (0, None)]:
            with self.subTest(seq=seq):
                self.admin.execute("UPDATE spine.chain_state SET head_seq=%s,head_hash=%s WHERE tenant_id=%s",
                                   (seq, value, self.tenant))
                try:
                    with self.assertRaises(ValueError):
                        self.checkpoint()
                    self.assertEqual((self.sign.calls, len(self.receipts())), (0, 0))
                finally:
                    self.admin.execute("UPDATE spine.chain_state SET head_seq=%s,head_hash=%s WHERE tenant_id=%s",
                                       (head["seq"], head["row_hash"], self.tenant))
        self.assert_metrics(self.seal(), sealed=0, cards=0, tenant=1)
        self.assertTrue(self.export_and_verify()[1].ok)

    def test_missing_chain_state_with_existing_events_is_not_empty(self):
        self.stage()
        self.fold_only()
        head = self.head()
        self.admin.execute("DELETE FROM spine.chain_state WHERE tenant_id=%s", (self.tenant,))
        try:
            with self.assertRaises(ValueError):
                self.checkpoint()
            self.assertEqual((self.sign.calls, self.event_count(), len(self.receipts())), (0, 1, 0))
        finally:
            self.admin.execute("INSERT INTO spine.chain_state(tenant_id,head_seq,head_hash) VALUES(%s,%s,%s)",
                               (self.tenant, head["seq"], head["row_hash"]))
        self.assert_metrics(self.seal(), sealed=0, cards=0, tenant=1)
        self.assertTrue(self.export_and_verify()[1].ok)


if __name__ == "__main__":
    raise SystemExit("Prepared only: use the root-reviewed owned PostgreSQL harness")
