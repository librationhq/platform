"""N1 · D-8 — the TSA seam in the worker's process entry.

`worker.assemble_signer` reads `SPINE_LOCAL_TSA_DIR`. Unset is an honest
`unconfigured` that names the variable; a directory holding `tsa.cnf` is a
LOCAL test authority whose token its own CA verifies; a named directory
without one, or whose authority fails a TRIAL SIGN (no key; a token its own
`ca.crt` refuses), REFUSES the boot — before `main()` opens any connection.
Then `main()` itself, over a real database, twice on one card: unset,
the beat folds and the boot says `anchoring unconfigured`; set, the same
card is anchored with a token the local CA verifies. No network and no
real authority is touched — which one is trusted is his configuration
(`proof/TSA_CHARTER.md`), never a test's.
"""
import base64
import contextlib
import hashlib
import io
import os
import pathlib
import shutil
import signal
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_digest, make_query, verify_token)
from packages.spine.tests import db_util  # noqa: E402
# The CA ceremony IMPORTED, never re-typed — `test_console_ledger.py` says
# why: a drifted copy would be a test-local CA proving a test-local claim.
from packages.spine.tests.test_proof_export import (  # noqa: E402
    _generate_local_tsa)

VAR = "SPINE_LOCAL_TSA_DIR"
TENANT = "00000000-0000-4000-8000-0000000000a5"


def _local_tsa(cls):
    d = tempfile.mkdtemp(prefix="libration-seams-tsa-")
    cls.addClassCleanup(shutil.rmtree, d, ignore_errors=True)
    _generate_local_tsa(d)
    return d


class AssembleSigner(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tsa_dir = _local_tsa(cls)
        cls.other_tsa = _local_tsa(cls)  # another CA, for the foreign leg

    def test_UNSET_is_unconfigured_and_NAMES_the_variable(self):
        # An empty value names no directory: `os.path.join("", "tsa.cnf")`
        # would be the process's cwd, so it reads as unset, aloud.
        for env in ({}, {VAR: ""}):
            sign, reason = worker.assemble_signer(env)
            self.assertIsNone(sign)
            self.assertIn(VAR, reason)

    def test_a_LOCAL_TSA_signs_a_token_its_own_CA_verifies(self):
        # A RELATIVE spelling on purpose: `local_tsa_signer` runs openssl
        # inside the directory, so an unresolved relative path fails every
        # sign — the signer makes it absolute (measured). ONE hop, from the
        # parent: `relpath` from a deep cwd climbs to `/`, where the doubled
        # path collapses and the sabotage survived (door 4454 A2).
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(os.path.dirname(self.tsa_dir))
        sign, reason = worker.assemble_signer(
            {VAR: os.path.basename(self.tsa_dir)})
        self.assertIsNone(reason)
        digest = hashlib.sha256(b"a fictional campus checkpoint").digest()
        token = sign(make_query(digest))
        ca = os.path.join(self.tsa_dir, "ca.crt")
        self.assertTrue(verify_token(token, digest, ca))
        self.assertFalse(
            verify_token(token, hashlib.sha256(b"another").digest(), ca),
            "the CA verified the token over a digest it never signed — the "
            "positive above proves nothing")

    def test_a_NAMED_directory_without_tsa_cnf_REFUSES_the_boot(self):
        empty = tempfile.mkdtemp(prefix="libration-seams-empty-")
        self.addCleanup(shutil.rmtree, empty, ignore_errors=True)
        for named in (empty, os.path.join(empty, "absent")):
            with self.assertRaises(SystemExit, msg=named) as refused:
                worker.assemble_signer({VAR: named})
            self.assertIn("tsa.cnf", str(refused.exception))

    def test_a_NAMED_authority_that_CANNOT_SIGN_REFUSES_the_boot(self):
        # The control: the good directory still assembles.
        sign, reason = worker.assemble_signer({VAR: self.tsa_dir})
        self.assertIsNone(reason)
        self.assertIsNotNone(sign)
        root = tempfile.mkdtemp(prefix="libration-seams-broken-")
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        keyless = os.path.join(root, "keyless")
        foreign = os.path.join(root, "foreign")
        for d in (keyless, foreign):
            shutil.copytree(self.tsa_dir, d)
        os.remove(os.path.join(keyless, "tsa.key"))  # openssl cannot sign
        shutil.copy(os.path.join(self.other_tsa, "ca.crt"), foreign)
        for named, failure in ((keyless, "CalledProcessError"),
                               (foreign, "ca.crt refused the token")):
            with self.assertRaises(SystemExit, msg=named) as refused:
                worker.assemble_signer({VAR: named})
            self.assertIn(named, str(refused.exception))
            self.assertIn(failure, str(refused.exception))

    def test_a_BROKEN_authority_refuses_BEFORE_any_connection(self):
        # `_connect` is a tripwire here, not a database: the signer is
        # asked FIRST, so a broken authority never touches a campus.
        empty = tempfile.mkdtemp(prefix="libration-seams-empty-")
        self.addCleanup(shutil.rmtree, empty, ignore_errors=True)
        tripwire = AssertionError("main() connected before the broken "
                                  "authority refused the boot")
        with mock.patch.dict(os.environ, {
                "SPINE_DATABASE_URL": "postgresql://fictional.invalid/none",
                "SPINE_TENANT_ID": TENANT, VAR: empty}), \
                mock.patch.object(worker, "_install_signal_handlers"), \
                mock.patch.object(worker, "_connect", side_effect=tripwire), \
                self.assertRaises(SystemExit):
            worker.main(["--once"])


class ProcessEntryAnchors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.tsa_dir = _local_tsa(cls)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'worker-seams','Worker Seams College',"
                "true)", (TENANT,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (TENANT,))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (TENANT,))
            card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s,%s,"
                "'understand.pipeline_completed',%s)",
                (TENANT, card, '{"degraded": false, "_actor": '
                 '{"type": "ai_run", "ref": "understand.pipeline"}}'))

    def _main(self, env):
        """`python3 -m packages.spine.worker --once`, in-process: what the
        boot printed, and the report of the one REAL beat `run_forever`
        ran (the spy only keeps the return)."""
        beats = []
        real = worker.run_forever

        def spy(*a, **kw):
            beats.append(real(*a, **kw))
            return beats[-1]

        with mock.patch.dict(os.environ, {"SPINE_DATABASE_URL": db_util.DSN,
                                          "SPINE_TENANT_ID": TENANT}), \
                mock.patch.object(worker, "run_forever", spy), \
                contextlib.redirect_stdout(io.StringIO()) as boot:
            os.environ.pop(VAR, None)
            os.environ.update(env)
            self.assertEqual(worker.main(["--once"]), 0)
        return boot.getvalue(), beats[0]

    def test_the_PROCESS_ENTRY_anchors_with_the_local_TSA_and_SAYS_when_not(
            self):
        old = {s: signal.getsignal(s) for s in (signal.SIGTERM, signal.SIGINT)}
        self.addCleanup(lambda: [signal.signal(s, h) for s, h in old.items()])

        # UNSET — the control. The beat folds the staged event, anchors
        # nothing, and the boot says why.
        boot, out = self._main({})
        self.assertIn(f"worker: anchoring unconfigured — no {VAR}", boot)
        self.assertEqual(out["chain"]["anchoring"], "unconfigured",
                         out["errors"])
        self.assertEqual(out["chain"]["anchored"], 0)

        # SET — the same card, folded and under no leaf, is anchored.
        boot, out = self._main({VAR: self.tsa_dir})
        self.assertNotIn("anchoring unconfigured", boot)
        self.assertEqual(out["chain"]["anchoring"], "on", out["errors"])
        self.assertGreaterEqual(out["chain"]["anchored"], 1)
        # …with a REAL RFC-3161 token the local CA verifies over each
        # checkpoint's own digest — the report is not the proof; this is.
        with self.conn.cursor() as cur:
            cur.execute("SELECT root_hash, seq_from, seq_to, tsa1_ref FROM "
                        "spine.checkpoints WHERE tenant_id = %s", (TENANT,))
            rows = cur.fetchall()
        self.assertEqual(len(rows), out["chain"]["anchored"])
        for root, seq_from, seq_to, token in rows:
            self.assertTrue(verify_token(
                base64.b64decode(token),
                checkpoint_digest(bytes(root), seq_from, seq_to),
                os.path.join(self.tsa_dir, "ca.crt")))


if __name__ == "__main__":
    unittest.main()
