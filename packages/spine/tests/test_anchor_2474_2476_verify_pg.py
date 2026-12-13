"""Live PG18 integration tests for #2474 and #2476 under `SET ROLE spine_app` +
`FORCE RLS` + `checkpoints_insert_only ENABLE ALWAYS`:

- #2474: corrupt/non-cert `trusted_ca_pem` (`b"\\n"`, private-key PEM, truncated
  `ca.crt`, non-PEM bytes, `str` PEM) never launders a rewritten chain or
  triggers infinite duplicate head checkpoints in `spine.checkpoints`.
- #2476: wrong-CA signer, real OpenSSL `PKIStatus = rejection (2)` DER
  `TimeStampResp`, wrong-digest token, and wrong-nonce replay token all raise
  `ValueError` with ZERO committed rows in INSERT-only `spine.checkpoints`,
  leaving campus exports clean of `unverified: checkpoint ... [timestamp]`.
"""
from __future__ import annotations

import hashlib
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.proof.export import export_card, read_export, write_export  # noqa: E402
from packages.spine.proof.verify import verify_export  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_digest,
    checkpoint_tenant,
    local_tsa_signer,
    make_query,
    tenant_root,
)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_proof_tenant_checkpoint import (  # noqa: E402
    _campus,
    _card_free_page,
    _gate_card,
    _long_lived_tsa,
    _rewrite_at_rest,
)

T_LAUNDER = "00000000-0000-4000-8000-000000247401"
T_POSTSIGN = "00000000-0000-4000-8000-000000247601"


class Anchor2474And2476LivePostgresTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.pinned_dir = tempfile.mkdtemp(prefix="libration-2474-pg-pinned-")
        cls.rogue_dir = tempfile.mkdtemp(prefix="libration-2474-pg-rogue-")
        cls.workdir = tempfile.mkdtemp(prefix="libration-2474-pg-work-")
        _long_lived_tsa(cls.pinned_dir, 2, name="Live Pinned 2474 TSA")
        _long_lived_tsa(cls.rogue_dir, 2, name="Live Rogue 2474 TSA")
        cls.ca_path = os.path.join(cls.pinned_dir, "ca.crt")
        cls.ca_pem = pathlib.Path(cls.ca_path).read_bytes()
        cls.key_pem = pathlib.Path(cls.pinned_dir, "ca.key").read_bytes()
        cls.pinned_sign = staticmethod(local_tsa_signer(cls.pinned_dir))
        cls.rogue_sign = staticmethod(local_tsa_signer(cls.rogue_dir))

        with tempfile.TemporaryDirectory() as d:
            bad_q = os.path.join(d, "bad.tsq")
            rej_r = os.path.join(d, "rej.tsr")
            subprocess.run(
                [
                    "openssl", "ts", "-query",
                    "-digest", hashlib.sha512(b"pg-reject").hexdigest(),
                    "-sha512", "-out", bad_q,
                ],
                check=True, capture_output=True, timeout=30,
            )
            subprocess.run(
                [
                    "openssl", "ts", "-reply",
                    "-config", os.path.join(cls.pinned_dir, "tsa.cnf"),
                    "-section", "tsa", "-queryfile", bad_q, "-out", rej_r,
                ],
                check=True, capture_output=True, timeout=30, cwd=cls.pinned_dir,
            )
            cls.openssl_rejection_der = pathlib.Path(rej_r).read_bytes()

    @classmethod
    def tearDownClass(cls):
        cls.admin.close()
        shutil.rmtree(cls.pinned_dir, ignore_errors=True)
        shutil.rmtree(cls.rogue_dir, ignore_errors=True)
        shutil.rmtree(cls.workdir, ignore_errors=True)

    def _app_conn(self, tenant_id: str):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        with conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        self.addCleanup(conn.close)
        return conn

    def _checkpoint_count(self, conn, tenant_id: str) -> int:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.checkpoints WHERE tenant_id = %s",
                (tenant_id,),
            )
            return cur.fetchone()[0]

    def test_live_pg_corrupt_ca_pin_never_launders_rewritten_chain_or_restamps_head(self):
        t = T_LAUNDER
        _campus(self.admin, t, "anchor-2474-launder")
        _gate_card(self.admin, t)
        _card_free_page(self.admin, t)

        app_conn = self._app_conn(t)
        out = worker.beat(
            app_conn, tenant_id=t, sign=self.pinned_sign, trusted_ca_pem=self.ca_pem
        )
        self.assertEqual(out["errors"], {}, out)
        before_rewritten = self._checkpoint_count(app_conn, t)
        self.assertGreaterEqual(before_rewritten, 2)

        corrupt_cases = [
            ("newline", b"\n"),
            ("private_key", self.key_pem),
            ("truncated_ca", self.ca_pem[:120]),
            ("non_pem", b"not a pem certificate"),
            ("str_pem", self.ca_pem.decode("ascii")),
        ]
        # 1. Existing valid head + corrupt CA must fail closed (no infinite re-stamping).
        for label, bad_ca in corrupt_cases:
            with self.subTest(phase="head_dedup", case=label):
                with self.assertRaises(ValueError):
                    checkpoint_tenant(
                        app_conn,
                        tenant_id=t,
                        sign=self.pinned_sign,
                        trusted_ca_pem=bad_ca,
                    )
                self.assertEqual(self._checkpoint_count(app_conn, t), before_rewritten)

        # 2. Rewrite head event at rest, then attempt checkpoint_tenant with corrupt CA:
        #    must NEVER skip prior genuine checkpoints and launder a fresh checkpoint.
        with self.admin.cursor() as cur:
            cur.execute("SELECT max(seq) FROM spine.events WHERE tenant_id = %s", (t,))
            head_seq = cur.fetchone()[0]
        _rewrite_at_rest(self.admin, t, head_seq)

        for label, bad_ca in corrupt_cases:
            with self.subTest(phase="rewrite_launder", case=label):
                with self.assertRaises(ValueError):
                    checkpoint_tenant(
                        app_conn,
                        tenant_id=t,
                        sign=self.pinned_sign,
                        trusted_ca_pem=bad_ca,
                    )
                self.assertEqual(self._checkpoint_count(app_conn, t), before_rewritten)

    def test_live_pg_post_sign_refusals_commit_zero_rows_and_honest_export_is_clean(self):
        t = T_POSTSIGN
        _campus(self.admin, t, "anchor-2476-postsign")
        card = _gate_card(self.admin, t)
        _card_free_page(self.admin, t)

        app_conn = self._app_conn(t)
        fold_out = worker._seal(app_conn, tenant_id=t, sign=None)
        self.assertEqual(fold_out["sealed"], 2, fold_out)
        self.assertEqual(self._checkpoint_count(app_conn, t), 0)

        with app_conn.cursor() as cur:
            cur.execute(
                "SELECT seq, row_hash FROM spine.events WHERE tenant_id = %s ORDER BY seq",
                (t,),
            )
            chain = cur.fetchall()
        sf, st = chain[0][0], chain[-1][0]
        head_root = tenant_root([bytes(h) for _s, h in chain])
        head_digest = checkpoint_digest(head_root, sf, st)
        replayed_tok = self.pinned_sign(make_query(head_digest))
        wrong_digest_tok = self.pinned_sign(
            make_query(hashlib.sha256(b"wrong-pg-digest").digest())
        )

        bad_signers = [
            ("wrong_ca_rogue", self.rogue_sign),
            ("openssl_rejection", lambda _q: self.openssl_rejection_der),
            ("wrong_digest_pinned_ca", lambda _q: wrong_digest_tok),
            ("wrong_nonce_replay_pinned_ca", lambda _q: replayed_tok),
        ]
        for label, bad_sign in bad_signers:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    checkpoint_tenant(
                        app_conn,
                        tenant_id=t,
                        sign=bad_sign,
                        trusted_ca_pem=self.ca_pem,
                    )
                self.assertEqual(
                    self._checkpoint_count(app_conn, t),
                    0,
                    f"{label} committed a broken row into INSERT-only spine.checkpoints",
                )

        # Control: honest signer succeeds, deduplicates, and export has ZERO unverified lines.
        new_id = checkpoint_tenant(
            app_conn, tenant_id=t, sign=self.pinned_sign, trusted_ca_pem=self.ca_pem
        )
        self.assertIsNotNone(new_id)
        self.assertEqual(self._checkpoint_count(app_conn, t), 1)
        self.assertIsNone(
            checkpoint_tenant(
                app_conn, tenant_id=t, sign=self.pinned_sign, trusted_ca_pem=self.ca_pem
            )
        )

        out = worker.beat(
            app_conn, tenant_id=t, sign=self.pinned_sign, trusted_ca_pem=self.ca_pem
        )
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(out["terminal"]["resolved"], 1, out)

        path = os.path.join(self.workdir, "postsign-clean.json")
        write_export(path, export_card(app_conn, tenant_id=t, card_id=card))
        verdict = verify_export(read_export(path), trusted_ca_pem=self.ca_pem)
        self.assertTrue(verdict.ok, verdict.detail)
        self.assertNotIn("unverified:", verdict.detail)
        self.assertNotIn("malformed:", verdict.detail)


if __name__ == "__main__":
    unittest.main()
