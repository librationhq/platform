"""N1 · D-8 — the TSA seam in the worker's process entry.

`worker.assemble_signer` reads `SPINE_LOCAL_TSA_DIR`. Unset is an honest
`unconfigured` that names the variable; a directory holding `tsa.cnf` is a
LOCAL test authority whose token its own CA verifies; a named directory
without one, or whose authority fails a TRIAL SIGN (no key; a token its own
`ca.crt` refuses), REFUSES the boot — before `main()` opens any connection.
Then `main()` itself, over a real database, twice on one card: unset,
the beat folds and the boot says `anchoring unconfigured`; set, the same
card is anchored with a token the local CA verifies. And AFTER a good
boot, another authority's signer or CA swapped into the directory (door
4460): every token is verified before it is stored, so the next beat
stores NOTHING and says so in `errors["chain"]`, and once the files are
restored the following beat anchors the same card. No network and no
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
    checkpoint_digest, local_tsa_signer, make_query, verify_reply,
    verify_token)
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


def _campus(conn, tenant, slug, name):
    """A fictional campus with ONE card and ONE staged event on it — what
    the next beat folds, and then has to anchor."""
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s,%s,%s,true)", (tenant, slug, name))
        cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                    (tenant,))
        cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                    "(%s,'triaged') RETURNING card_id", (tenant,))
        card = str(cur.fetchone()[0])
        cur.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, "
            "literal, payload) VALUES (%s,%s,"
            "'understand.pipeline_completed',%s)",
            (tenant, card, '{"degraded": false, "_actor": '
             '{"type": "ai_run", "ref": "understand.pipeline"}}'))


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
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(empty)
        absent = os.path.join(empty, "absent")
        resolved = os.path.abspath("absent")  # from inside `empty`
        # AS SPELLED — and a relative spelling also says where it resolved
        # (door 4460 A5); an absolute one has nothing to add.
        for named, said in ((empty, repr(empty)), (absent, repr(absent)),
                            ("absent", f"'absent' ({resolved})")):
            with self.assertRaises(SystemExit, msg=named) as refused:
                worker.assemble_signer({VAR: named})
            self.assertIn(f"names {said}, which holds no tsa.cnf",
                          str(refused.exception))

    def test_a_NAMED_authority_that_CANNOT_SIGN_REFUSES_the_boot(self):
        # The control: the good directory still assembles.
        sign, reason = worker.assemble_signer({VAR: self.tsa_dir})
        self.assertIsNone(reason)
        self.assertIsNotNone(sign)
        root = tempfile.mkdtemp(prefix="libration-seams-broken-")
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        keyless = os.path.join(root, "keyless")
        foreign = os.path.join(root, "foreign")
        caless = os.path.join(root, "caless")
        for d in (keyless, foreign, caless):
            shutil.copytree(self.tsa_dir, d)
        os.remove(os.path.join(keyless, "tsa.key"))  # openssl cannot sign
        shutil.copy(os.path.join(self.other_tsa, "ca.crt"), foreign)
        # A `tsa.cnf` that embeds no CA signs without one — and then there
        # is nothing to verify against, said as such (door 4460 A5).
        cnf = os.path.join(caless, "tsa.cnf")
        with open(cnf) as f:
            kept = [ln for ln in f if not ln.startswith("certs=")]
        with open(cnf, "w") as f:
            f.writelines(kept)
        os.remove(os.path.join(caless, "ca.crt"))
        for named, failure in ((keyless, "CalledProcessError"),
                               (foreign, "ca.crt refused the token"),
                               (caless, "has no ca.crt")):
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
                self.assertRaises(SystemExit) as refused:
            worker.main(["--once"])
        # PINNED (door 4460 A4): argparse's own SystemExit would satisfy a
        # bare `assertRaises` — the exit must be the authority's refusal.
        self.assertIn("holds no tsa.cnf", str(refused.exception))

    def test_a_REPLY_verifies_against_ITS_OWN_query_only(self):
        # `-queryfile` binds the nonce, which a digest alone cannot: the
        # same digest asked twice is two questions.
        digest = hashlib.sha256(b"a fictional campus checkpoint").digest()
        asked, again = make_query(digest), make_query(digest)
        reply = local_tsa_signer(self.tsa_dir)(asked)
        ca = os.path.join(self.tsa_dir, "ca.crt")
        self.assertTrue(verify_reply(asked, reply, ca))
        self.assertFalse(verify_reply(again, reply, ca))


class ProcessEntryAnchors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.tsa_dir = _local_tsa(cls)
        cls.other_tsa = _local_tsa(cls)  # another authority, for the swaps
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        _campus(cls.conn, TENANT, "worker-seams", "Worker Seams College")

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

    def _swapped_after_boot(self, tenant, slug, swapped):
        """A GOOD boot, then `swapped` replaced by ANOTHER authority's (door
        4460): the next beat stores NO checkpoint and says so in
        `errors["chain"]`; restored, the following beat anchors the card."""
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        _campus(conn, tenant, slug, "Worker Seams Swap College")
        tsa = os.path.join(tempfile.mkdtemp(prefix="libration-seams-swap-"),
                           "tsa")
        self.addCleanup(shutil.rmtree, os.path.dirname(tsa),
                        ignore_errors=True)
        shutil.copytree(self.tsa_dir, tsa)
        sign, reason = worker.assemble_signer({VAR: tsa})  # the good boot
        self.assertIsNone(reason)

        def stored():
            with conn.cursor() as cur:
                cur.execute("SELECT root_hash, seq_from, seq_to, tsa1_ref "
                            "FROM spine.checkpoints WHERE tenant_id = %s",
                            (tenant,))
                return cur.fetchall()

        for name in swapped:
            shutil.copy(os.path.join(self.other_tsa, name), tsa)
        out = worker.beat(conn, tenant_id=tenant, sign=sign)
        self.assertEqual(out["errors"], {
            "chain": "ValueError: the authority's ca.crt refused the token"})
        # `_seal` is untouched and raised, so `beat` carries no `chain`
        # report at all — no count claims an anchor that is not there.
        self.assertNotIn("chain", out)
        self.assertEqual(stored(), [])
        for name in swapped:  # restored: the same card, the next beat
            shutil.copy(os.path.join(self.tsa_dir, name), tsa)
        out = worker.beat(conn, tenant_id=tenant, sign=sign)
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["chain"]["anchoring"], "on")
        # Nothing new was folded: the card was RETRIED, not re-triggered.
        self.assertEqual(out["chain"]["sealed"], 0)
        self.assertEqual(out["chain"]["anchored"], 1)
        rows = stored()
        self.assertEqual(len(rows), 1)
        root, seq_from, seq_to, token = rows[0]
        self.assertTrue(verify_token(
            base64.b64decode(token),
            checkpoint_digest(bytes(root), seq_from, seq_to),
            os.path.join(tsa, "ca.crt")))

    def test_ANOTHER_signer_after_boot_stores_NOTHING_until_restored(self):
        self._swapped_after_boot("00000000-0000-4000-8000-0000000000a6",
                                 "worker-seams-signer", ("tsa.crt", "tsa.key"))

    def test_ANOTHER_ca_after_boot_stores_NOTHING_until_restored(self):
        self._swapped_after_boot("00000000-0000-4000-8000-0000000000a7",
                                 "worker-seams-ca", ("ca.crt",))


if __name__ == "__main__":
    unittest.main()
