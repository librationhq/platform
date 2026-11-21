"""N1 · D-8 — the TSA seam in the worker's process entry.

`worker.assemble_signer` reads `SPINE_LOCAL_TSA_DIR`. Unset is an honest
`unconfigured` that names the variable; a directory holding `tsa.cnf` is a
LOCAL test authority whose token its own CA verifies; a named directory
without one, or whose authority fails a TRIAL SIGN (no key; a token the pin
— its own `ca.crt` unless `SPINE_TSA_CA` names another — refuses; no pin to
read), REFUSES the boot — before `main()` opens any connection.
Then `main()` itself, over a real database, twice on one card: unset,
the beat folds and the boot says `anchoring unconfigured`; set, the same
card is anchored with a token the local CA verifies. And AFTER a good
boot, another authority's signer — or a WHOLE other authority, its signer
and its `ca.crt` together (door 4465 A2) — swapped into the directory:
every token is verified against the PIN read at boot before it is stored,
so the next beat stores NOTHING and says so in `errors["chain"]`, and once
the files are restored the following beat anchors the same card. The
refused beat still REPORTS what moved (door 4465 A1): the fold's counts
beside the refusal, and a card anchored before the refusal in the same
beat stays counted — the beat line and the store agree. A
`ca.crt` swapped in ALONE changes nothing, because the directory is never
consulted for trust after boot. THE PIN (door 4470 A5): `SPINE_TSA_CA`
that is not a certificate, is another authority's, or cannot be read
refuses the boot in a pinned sentence; set without a signer, the boot
names the terminal `unconfigured`. No network and no real authority is
touched — which one is trusted is his configuration
(`proof/TSA_CHARTER.md`), never a test's.

And the STANDING process (G-J4-d: maker 4547's finding, door 4553's (1)):
a real `python3 -m packages.spine.worker --interval 1` whose connection is
terminated under it, and then whose server is restarted under it,
reconnects after `BACKOFF_SECONDS` and its mark moves again. Before the
cure every organ caught the dead connection, so `run_forever`'s `WORLD`
reconnect never fired and the mark stood still for good. Beside it, the
half that must not move: an operational error on a LIVE connection (a
statement timeout) stays one organ's error, and the beat goes on.
And a SIGTERM while its server is STOPPED (door 4564 A1) is honoured in
the backoff, not once the database answers: the process exits 0 within a
third of `BACKOFF_SECONDS` and says why. A SIGTERM in the sleep BETWEEN
beats (door 4588 A1) exits 0 within a quarter of the interval, with no
further beat: its mark stays the last completed beat's. A negative
`--interval` is refused at the command line (door 4603 A4).
"""
import base64
import contextlib
import hashlib
import io
import json
import os
import pathlib
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_digest, local_tsa_signer, make_query, verify_reply,
    verify_token)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.app_role_fixture import (  # noqa: E402
    install_app_login, install_fold_login)
# The CA ceremony IMPORTED, never re-typed — `test_console_ledger.py` says
# why: a drifted copy would be a test-local CA proving a test-local claim.
from packages.spine.tests.test_proof_export import (  # noqa: E402
    _generate_local_tsa)

VAR = "SPINE_LOCAL_TSA_DIR"
PIN = "SPINE_TSA_CA"
TENANT = "00000000-0000-4000-8000-0000000000a5"
REPO = pathlib.Path(__file__).resolve().parents[3]
FOLD_DSN = (f"postgresql://spine_fold:fictional-fold@127.0.0.1:"
            f"{db_util.PORT}/postgres")


def _fictional_fold_login(cls):
    """The isolated DB enables the migration's NOLOGIN role for this test."""
    cls.fold_dsn = install_fold_login(cls)


def _local_tsa(cls):
    d = tempfile.mkdtemp(prefix="libration-seams-tsa-")
    cls.addClassCleanup(shutil.rmtree, d, ignore_errors=True)
    _generate_local_tsa(d)
    return d


def _campus(conn, tenant, slug, name, cards=1):
    """A fictional campus with `cards` cards (ONE by default), ONE staged
    event on each — what the next beat folds, and then has to anchor."""
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s,%s,%s,true)", (tenant, slug, name))
        cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                    (tenant,))
        for _ in range(cards):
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
                               (foreign, "the pinned authority refused the "
                                         "token"),
                               (caless, "cannot be read (FileNotFoundError)")):
            with self.assertRaises(SystemExit, msg=named) as refused:
                worker.assemble_signer({VAR: named})
            self.assertIn(named, str(refused.exception))
            self.assertIn(failure, str(refused.exception))

    def test_the_PIN_is_read_at_boot_and_REFUSES_what_it_does_not_verify(
            self):
        """Door 4470 A5: `SPINE_TSA_CA` that was not a certificate, or was
        another authority's, booted and then held every pending card at
        `timestamp` on every beat. It is THE PIN now — its bytes read once,
        the trial sign verified against them — so both refuse the boot, in
        these sentences exactly, and so does one that cannot be read."""
        root = tempfile.mkdtemp(prefix="libration-seams-pin-")
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        garbage = os.path.join(root, "not-a-certificate.pem")
        with open(garbage, "wb") as f:
            f.write(b"a fictional campus note, not a certificate\n")
        foreign = os.path.join(self.other_tsa, "ca.crt")
        for pin in (garbage, foreign):
            with self.assertRaises(SystemExit, msg=pin) as refused:
                worker.assemble_signer({VAR: self.tsa_dir, PIN: pin})
            self.assertEqual(
                str(refused.exception),
                f"worker: SPINE_LOCAL_TSA_DIR names {self.tsa_dir!r}, whose "
                "trial sign failed (the pinned authority refused the token; "
                f"the pin is {pin!r}) — a worker told to anchor refuses to "
                "run on a broken authority")
        absent = os.path.join(root, "absent.crt")
        with self.assertRaises(SystemExit) as refused:
            worker.assemble_signer({VAR: self.tsa_dir, PIN: absent})
        self.assertEqual(
            str(refused.exception),
            f"worker: the pin {absent!r} cannot be read (FileNotFoundError) "
            "— a worker told to anchor refuses to run without the authority "
            "it verifies against")
        # The control: THIS authority's CA, pinned from elsewhere, is the
        # bytes the signer carries — the ones `main` hands the terminal.
        copy = os.path.join(root, "pinned-ca.crt")
        shutil.copy(os.path.join(self.tsa_dir, "ca.crt"), copy)
        sign, reason = worker.assemble_signer({VAR: self.tsa_dir, PIN: copy})
        self.assertIsNone(reason)
        with open(copy, "rb") as f:
            self.assertEqual(sign.pin, f.read())

    def test_a_BROKEN_authority_refuses_BEFORE_any_connection(self):
        # `_connect` is a tripwire here, not a database: the signer is
        # asked FIRST, so a broken authority never touches a campus.
        empty = tempfile.mkdtemp(prefix="libration-seams-empty-")
        self.addCleanup(shutil.rmtree, empty, ignore_errors=True)
        tripwire = AssertionError("main() connected before the broken "
                                  "authority refused the boot")
        # The second leg is a good directory under ANOTHER authority's pin
        # (door 4470 A5): it must end the boot before a connection too.
        for env, said in (({VAR: empty}, "holds no tsa.cnf"),
                          ({VAR: self.tsa_dir,
                            PIN: os.path.join(self.other_tsa, "ca.crt")},
                           "the pinned authority refused the token")):
            with mock.patch.dict(os.environ, {
                    "SPINE_DATABASE_URL":
                        "postgresql://fictional.invalid/none",
                    "SPINE_FOLD_DATABASE_URL": "fictional-unused",
                    "SPINE_TENANT_ID": TENANT}), \
                    mock.patch.object(worker, "_install_signal_handlers"), \
                    mock.patch.object(worker, "_connect",
                                      side_effect=tripwire), \
                    self.assertRaises(SystemExit) as refused:
                os.environ.pop(PIN, None)  # a developer shell's, not ours
                os.environ.update(env)
                worker.main(["--once"])
            # PINNED (door 4460 A4): argparse's own SystemExit would satisfy
            # a bare `assertRaises` — the exit must be the authority's
            # refusal.
            self.assertIn(said, str(refused.exception))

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
        cls.addClassCleanup(db_util.stop_db)  # even if database setup fails
        db_util.start_db()
        cls.app_dsn = install_app_login(cls)
        _fictional_fold_login(cls)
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

        with mock.patch.dict(os.environ, {"SPINE_DATABASE_URL": self.app_dsn,
                                          "SPINE_FOLD_DATABASE_URL": FOLD_DSN,
                                          "SPINE_TENANT_ID": TENANT}), \
                mock.patch.object(worker, "run_forever", spy), \
                contextlib.redirect_stdout(io.StringIO()) as boot:
            os.environ.pop(VAR, None)
            os.environ.pop(PIN, None)  # door 4470 A8: a shell's pin too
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
        # each card's row, and the tenant's over the moved head (D11,
        # proof-tenant-checkpoint round 2): every token verifies below
        self.assertEqual(out["chain"]["tenant_anchored"], 1)
        self.assertEqual(len(rows), out["chain"]["anchored"] + 1)
        for root, seq_from, seq_to, token in rows:
            self.assertTrue(verify_token(
                base64.b64decode(token),
                checkpoint_digest(bytes(root), seq_from, seq_to),
                os.path.join(self.tsa_dir, "ca.crt")))

    def _booted(self, tenant, slug, cards=1):
        """A campus of its own and a GOOD boot over a private copy of the
        authority — the directory a later swap is made in."""
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        _campus(conn, tenant, slug, "Worker Seams Swap College", cards)
        tsa = os.path.join(tempfile.mkdtemp(prefix="libration-seams-swap-"),
                           "tsa")
        self.addCleanup(shutil.rmtree, os.path.dirname(tsa),
                        ignore_errors=True)
        shutil.copytree(self.tsa_dir, tsa)
        sign, reason = worker.assemble_signer({VAR: tsa})  # the good boot
        self.assertIsNone(reason)
        return conn, tsa, sign

    @staticmethod
    def _stored(conn, tenant):
        with conn.cursor() as cur:
            cur.execute("SELECT root_hash, seq_from, seq_to, tsa1_ref "
                        "FROM spine.checkpoints WHERE tenant_id = %s",
                        (tenant,))
            return cur.fetchall()

    @staticmethod
    def _events(conn, tenant):
        with conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.events "
                        "WHERE tenant_id = %s", (tenant,))
            return cur.fetchone()[0]

    def _line(self, out):
        """The beat line `run_forever` logs for `out` (`_log_beat`), read
        back as the JSON an operator reads."""
        with self.assertLogs(worker.log, "INFO") as logged:
            worker._log_beat(out)
        [line] = logged.output
        return json.loads(line.split("beat: ", 1)[1])

    def _swapped_after_boot(self, tenant, slug, swapped):
        """A GOOD boot, then `swapped` replaced by ANOTHER authority's (door
        4460; door 4465 A2): the next beat stores NO checkpoint and says so
        in `errors["chain"]`; restored, the following beat anchors the
        card."""
        conn, tsa, sign = self._booted(tenant, slug)
        for name in swapped:
            shutil.copy(os.path.join(self.other_tsa, name), tsa)
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=sign)
        self.assertEqual(out["errors"], {
            "chain": "ValueError: the pinned authority refused the token"})
        # ~~`_seal` is untouched and raised, so `beat` carries no `chain`
        # report at all — no count claims an anchor that is not there.~~
        # F1, F7 (door 4465 A1): the fold COMMITTED before the refusal, so
        # the refused beat still counts it — and still claims no anchor.
        self.assertEqual(out["chain"], {"sealed": 1, "quarantined": 0,
                                        "anchored": 0, "anchoring": "on"})
        self.assertEqual(self._stored(conn, tenant), [])
        line = self._line(out)  # the line an operator reads, as the store
        self.assertEqual((line["chain"], line["errors"]),
                         (out["chain"], out["errors"]))
        self.assertEqual(self._events(conn, tenant), line["chain"]["sealed"])
        for name in swapped:  # restored: the same card, the next beat
            shutil.copy(os.path.join(self.tsa_dir, name), tsa)
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=sign)
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["chain"]["anchoring"], "on")
        # Nothing new was folded: the card was RETRIED, not re-triggered.
        self.assertEqual(out["chain"]["sealed"], 0)
        self.assertEqual(out["chain"]["anchored"], 1)
        # the card's row and the tenant's over the moved head (D11): both
        # are the restored authority's, and both verify
        self.assertEqual(out["chain"]["tenant_anchored"], 1)
        rows = self._stored(conn, tenant)
        self.assertEqual(len(rows), 2)
        for root, seq_from, seq_to, token in rows:
            self.assertTrue(verify_token(
                base64.b64decode(token),
                checkpoint_digest(bytes(root), seq_from, seq_to),
                os.path.join(tsa, "ca.crt")))

    def test_ANOTHER_signer_after_boot_stores_NOTHING_until_restored(self):
        self._swapped_after_boot("00000000-0000-4000-8000-0000000000a6",
                                 "worker-seams-signer", ("tsa.crt", "tsa.key"))

    def test_a_WHOLE_other_authority_after_boot_stores_NOTHING_until_restored(
            self):
        """Door 4465 A2: a signer and its OWN `ca.crt`, swapped in
        together, vouch for each other — the first cut verified each token
        against the directory's current `ca.crt` and stored them. Against
        the pin read at boot they are strangers."""
        self._swapped_after_boot("00000000-0000-4000-8000-0000000000a8",
                                 "worker-seams-authority",
                                 ("tsa.crt", "tsa.key", "ca.crt"))

    def test_card_1_ANCHORED_card_2_REFUSED_card_1_STAYS_COUNTED(self):
        """F3, F5, F10 (door 4465 A1, the mid-loop case): one beat, two
        cards; the first is anchored and COMMITTED, then the authority is
        swapped, so the second is refused by the pin. The first card's
        anchor stays in the report, the refusal is named, the beat line's
        counts are the store's — and the next beat, restored, anchors only
        the card that was refused."""
        tenant = "00000000-0000-4000-8000-0000000000aa"
        conn, tsa, sign = self._booted(tenant, "worker-seams-midloop", 2)

        def first_then_swapped(query):
            token = sign(query)  # card 1: the booted authority, verified
            for name in ("tsa.crt", "tsa.key"):
                shutil.copy(os.path.join(self.other_tsa, name), tsa)
            return token

        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=first_then_swapped)
        self.assertEqual(out["errors"], {
            "chain": "ValueError: the pinned authority refused the token"})
        self.assertEqual(out["chain"], {"sealed": 2, "quarantined": 0,
                                        "anchored": 1, "anchoring": "on"})
        [(root, seq_from, seq_to, token)] = self._stored(conn, tenant)
        self.assertTrue(verify_token(
            base64.b64decode(token),
            checkpoint_digest(bytes(root), seq_from, seq_to),
            os.path.join(self.tsa_dir, "ca.crt")))
        line = self._line(out)
        self.assertEqual((line["chain"], line["errors"]),
                         (out["chain"], out["errors"]))
        self.assertEqual((self._events(conn, tenant), 1),
                         (line["chain"]["sealed"], line["chain"]["anchored"]))

        for name in ("tsa.crt", "tsa.key"):  # restored: the refused card
            shutil.copy(os.path.join(self.tsa_dir, name), tsa)
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=sign)
        self.assertEqual(out["errors"], {})
        # and the tenant's row over the head, now owed (D11)
        self.assertEqual(out["chain"], {"sealed": 0, "quarantined": 0,
                                        "anchored": 1, "anchoring": "on",
                                        "tenant_anchored": 1})
        self.assertEqual(len(self._stored(conn, tenant)), 3)

    def test_ANOTHER_ca_alone_after_boot_is_NOT_trusted_the_PIN_is(self):
        """~~"another CA after boot stores NOTHING until restored"~~ — true
        while the directory's `ca.crt` was what each token answered to (door
        4460 A1). It is not, since the pin (door 4465 A2): swapped in alone
        after boot, `ca.crt` changes nothing. The unchanged signer's token
        is stored, verifies against the PIN, and does NOT verify against
        the file that now sits in the directory."""
        tenant = "00000000-0000-4000-8000-0000000000a7"
        conn, tsa, sign = self._booted(tenant, "worker-seams-ca")
        shutil.copy(os.path.join(self.other_tsa, "ca.crt"), tsa)
        out = worker.beat(conn, fold_conn=conn, tenant_id=tenant, sign=sign)
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["chain"]["anchored"], 1)
        # the card's row and the tenant's over the moved head (D11): each
        # verifies against the PIN and not against the swapped-in file
        self.assertEqual(out["chain"]["tenant_anchored"], 1)
        rows = self._stored(conn, tenant)
        self.assertEqual(len(rows), 2)
        for root, seq_from, seq_to, token in rows:
            token = base64.b64decode(token)
            digest = checkpoint_digest(bytes(root), seq_from, seq_to)
            self.assertTrue(verify_token(
                token, digest, os.path.join(self.tsa_dir, "ca.crt")))
            self.assertFalse(verify_token(token, digest,
                                          os.path.join(tsa, "ca.crt")))

    def test_the_BOOT_says_WHICH_authority_is_PINNED(self):
        """Door 4470 A5: the pin, said aloud in these lines exactly — on a
        campus of its own, because a beat here must not anchor the class
        campus before the process-entry leg above counts its anchors."""
        old = {s: signal.getsignal(s) for s in (signal.SIGTERM, signal.SIGINT)}
        self.addCleanup(lambda: [signal.signal(s, h) for s, h in old.items()])
        tenant = "00000000-0000-4000-8000-0000000000a9"
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        _campus(conn, tenant, "worker-seams-pin", "Worker Seams Pin College")
        ca = os.path.join(self.tsa_dir, "ca.crt")
        here = {"SPINE_TENANT_ID": tenant}

        # A PIN WITHOUT A SIGNER: nothing anchors, so nothing can verify.
        boot, out = self._main({**here, PIN: ca})
        self.assertIn("worker: terminal unconfigured — SPINE_TSA_CA is set, "
                      "but nothing anchors without SPINE_LOCAL_TSA_DIR, and "
                      "an unanchored export cannot verify\n", boot)
        self.assertEqual(set(out["terminal"]), {"unconfigured"})

        # A SIGNER WITHOUT A PIN: the local authority's own, said aloud —
        # and the terminal is handed it (`main` wires `sign.pin` through).
        boot, out = self._main({**here, VAR: self.tsa_dir})
        self.assertIn(f"worker: SPINE_TSA_CA unset — the pin is the local "
                      f"authority's own {ca}, read once at boot\n", boot)
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["terminal"], {"resolved": 0, "returned": 0, "held": []})

        # BOTH: the pin named is the pin used, and nothing more is said.
        boot, out = self._main({**here, VAR: self.tsa_dir, PIN: ca})
        self.assertNotIn("SPINE_TSA_CA", boot)
        self.assertEqual(out["terminal"], {"resolved": 0, "returned": 0, "held": []})


class StandingWorkerReconnects(unittest.TestCase):
    """G-J4-d. The failure modes, written before the cure:

    F1  the worker's backend is terminated: every organ catches the dead
        connection, the reconnect never fires, the mark never moves again;
    F2  its server restarts: the same, from the server's side;
    F3  the cure over-reaches: an operational error on a LIVE connection
        (a statement or lock timeout, a deadlock: each an
        `OperationalError`, so each in `WORLD`) ends the beat instead of
        staying one organ's error;
    F4  the cure raises what `WORLD` does not hold, so the process ends
        instead of reconnecting;
    F5  a stop during the reconnect backoff waits for the database (door
        4564 A1): the backoff sleeps `BACKOFF_SECONDS` and loops to
        `_connect` without asking whether a stop was requested, so a
        SIGTERM while the server is down is honoured only once it
        answers, and a supervisor's stop timeout SIGKILLs the worker.
    F6  a stop during the sleep BETWEEN beats waits the interval out (door
        4588 A1): `time.sleep(interval)` never reads the flag and PEP 475
        resumes it after the handler, so at the default 30 s the stop sits
        at a supervisor's stop timeout;
    F7  and then one more beat runs, every organ skipped, whose mark still
        stamps: the mark claims a beat completed after the stop was asked;
    F8  the cure over-reaches: the sliced sleep returns without a stop, and
        the worker beats again inside its interval;
    F9  a NEGATIVE `--interval` (door 4603 A4): the bare sleep raised
        `ValueError`, outside `WORLD`, and ended the process after one
        beat; the sliced sleep never runs, so the worker beats back to back
        as `--interval 0` does. The command line refuses it instead.
    """

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)  # even if database setup fails
        db_util.start_db()
        cls.app_dsn = install_app_login(cls)
        _fictional_fold_login(cls)

    def _mark(self):
        """The campus's mark, read on a connection of its own every time:
        the server may be mid-restart, so a refused connect is retried."""
        for _ in range(120):
            try:
                with psycopg.connect(db_util.DSN, autocommit=True) as c:
                    return c.execute(
                        "SELECT last_beat_at FROM spine.tenants "
                        "WHERE tenant_id = %s",
                        (db_util.TENANT,)).fetchone()[0]
            except psycopg.OperationalError:
                time.sleep(0.5)
        self.fail("the database never came back")

    def _moved(self, since, seconds):
        """The first mark later than `since` (any mark, when `since` is
        None) within `seconds`; else None."""
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            mark = self._mark()
            if mark is not None and (since is None or mark > since):
                return mark
            time.sleep(0.5)
        return None

    def test_a_KILLED_connection_then_a_RESTARTED_server_RECONNECT(self):
        err = tempfile.TemporaryFile("w+")  # a file, never a pipe that fills
        self.addCleanup(err.close)
        standing = subprocess.Popen(
            [sys.executable, "-m", "packages.spine.worker", "--interval", "1"],
            cwd=REPO, stdout=subprocess.DEVNULL, stderr=err, text=True,
            env={"PATH": os.environ["PATH"],
                 "SPINE_DATABASE_URL": self.app_dsn,
                 "SPINE_FOLD_DATABASE_URL": FOLD_DSN,
                 "SPINE_TENANT_ID": db_util.TENANT})

        def reap():
            if standing.poll() is None:
                standing.kill()
                standing.wait()
        self.addCleanup(reap)
        # One backoff, then a beat, with room for a slow runner.
        bound = worker.BACKOFF_SECONDS + 30
        first = self._moved(None, 60)
        self.assertIsNotNone(first, "the standing worker never beat")
        self.assertIsNotNone(self._moved(first, 30),
                             "the standing worker never beat twice")

        def said():
            return os.pread(err.fileno(), os.fstat(err.fileno()).st_size, 0).decode(
                errors='replace')

        def sockets():
            with psycopg.connect(db_util.DSN, autocommit=True) as c:
                rows = c.execute(
                    "SELECT usename,pid,backend_start FROM pg_stat_activity "
                    "WHERE backend_type='client backend' AND usename IN ('spine_app','spine_fold')"
                ).fetchall()
            return {role: {(pid, started) for name, pid, started in rows if name == role}
                    for role in ('spine_app', 'spine_fold')}

        def reconnected(since, old_sockets, offset):
            # One original timing bound covers mark, pair replacement and log
            # adoption together; the mark can commit just before its log line.
            deadline = time.monotonic() + bound
            while time.monotonic() < deadline:
                mark, current, phase_log = self._mark(), sockets(), said()[offset:]
                if (mark is not None and (since is None or mark > since)
                        and all(current[role] and old_sockets[role].isdisjoint(current[role])
                                for role in old_sockets)
                        and 'the world failed (_WorldFailure) — reconnecting' in phase_log):
                    reports = [json.loads(line.split('beat: ', 1)[1])
                               for line in phase_log.splitlines() if line.startswith('beat: {')]
                    self.assertTrue(any(report.get('errors', {}).get('world')
                                        for report in reports), phase_log)
                    self.assertIsNone(standing.poll())
                    return current
                time.sleep(0.5)
            self.fail(f'no mark + replacement pair + world report within {bound}s: {said()[offset:]}')

        original_sockets = sockets()
        self.assertTrue(all(original_sockets.values()), original_sockets)
        first_log = len(said())
        # F1. Only the fold backend is terminated. The app connection stays
        # live; the worker must still close and reopen the pair.
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            killed = c.execute(
                "SELECT count(*) FILTER (WHERE pg_terminate_backend(pid, "
                "5000)) FROM pg_stat_activity WHERE pid <> pg_backend_pid() "
                "AND backend_type = 'client backend' "
                "AND usename = 'spine_fold'").fetchone()[0]
        self.assertGreaterEqual(killed, 1)
        dead = self._mark()
        after_kill = reconnected(dead, original_sockets, first_log)
        second_log = len(said())

        # F2. Its server restarted under it.
        restarted = subprocess.run(["docker", "restart", db_util.CONTAINER],
                                   capture_output=True, text=True,
                                   timeout=120)
        self.assertEqual(restarted.returncode, 0, restarted.stderr)
        down = self._mark()
        reconnected(down, after_kill, second_log)

        # F4. The same process did it, said so, and still stops clean.
        self.assertIsNone(standing.poll(),
                          "the worker died instead of reconnecting")
        standing.send_signal(signal.SIGTERM)
        self.assertEqual(standing.wait(timeout=120), 0)
        err.seek(0)
        said = err.read()
        self.assertIn("the world failed (_WorldFailure) — reconnecting", said)
        self.assertGreaterEqual(said.count(
            "the world failed (_WorldFailure) — reconnecting"), 2)

    def test_a_STOP_BETWEEN_BEATS_EXITS_0_and_the_MARK_STAYS(self):
        err = tempfile.TemporaryFile("w+")  # a file, never a pipe that fills
        self.addCleanup(err.close)

        def said():  # pread: a seek would move the offset the child shares
            fd = err.fileno()
            return os.pread(fd, os.fstat(fd).st_size, 0).decode(
                errors="replace")
        interval = 20  # long, so that waiting it out cannot hide in the bound
        before = self._mark()  # an earlier test's mark is not this process's
        standing = subprocess.Popen(
            [sys.executable, "-m", "packages.spine.worker",
             "--interval", str(interval)],
            cwd=REPO, stdout=subprocess.DEVNULL, stderr=err, text=True,
            env={"PATH": os.environ["PATH"],
                 "SPINE_DATABASE_URL": self.app_dsn,
                 "SPINE_FOLD_DATABASE_URL": FOLD_DSN,
                 "SPINE_TENANT_ID": db_util.TENANT})

        def reap():
            if standing.poll() is None:
                standing.kill()
                standing.wait()
        self.addCleanup(reap)
        first = self._moved(before, 60)
        self.assertIsNotNone(first, "the standing worker never beat")
        # The mark is the beat's last statement, so a second after it is
        # read the worker is inside its sleep, and (F8) still there.
        time.sleep(1)
        self.assertEqual(self._mark(), first,
                         f"it beat again inside its {interval} s interval")

        # F6. Two bounds, and neither rests on how fast THIS process runs.
        # Prompt: the cure's exit is one 1 s slice, a connection close and
        # an interpreter exit (0.80 s and 0.84 s measured), so a quarter of
        # the interval from the SIGTERM leaves a loaded runner four seconds.
        # Before the next beat was due, by the database's clock read once
        # the process is gone (door 4603 A5): a sleep blind to the flag
        # cannot end before `first + interval` however late the SIGTERM
        # left, so a slow test can delay this witness but never pass it.
        bound = interval / 4
        standing.send_signal(signal.SIGTERM)
        asked = time.monotonic()
        try:
            code = standing.wait(timeout=bound)
        except subprocess.TimeoutExpired:
            code = None
        self.assertEqual(
            code, 0,
            f"SIGTERM between beats: exit {code} (None: still alive) "
            f"{time.monotonic() - asked:.1f} s later\n{said()[-2000:]}")
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            gone = c.execute("SELECT clock_timestamp()").fetchone()[0]
        self.assertLess((gone - first).total_seconds(), interval,
                        f"it exited only once the next beat was due"
                        f"\n{said()[-2000:]}")
        # F7. No further beat, read only once the process is gone, never
        # on a clock: the mark read again by SQL is the first beat's, and
        # no beat line lists organs a stop skipped (every beat that starts
        # after the stop skips them all and names them in `stopped_before`).
        self.assertEqual(self._mark(), first, said()[-2000:])
        self.assertNotIn("stopped_before", said(), said()[-2000:])
        self.assertIn("beat: stop requested between beats — exiting",
                      said())

    def test_a_STOP_during_the_BACKOFF_EXITS_0_with_the_server_DOWN(self):
        def start():  # whatever happens below, the class's server is back
            subprocess.run(["docker", "start", db_util.CONTAINER],
                           capture_output=True, timeout=120)
            self._mark()  # and answering, for the tests after this one
        self.addCleanup(start)  # registered first, so it runs after reap
        err = tempfile.TemporaryFile("w+")  # a file, never a pipe that fills
        self.addCleanup(err.close)

        def said():  # pread: a seek would move the offset the child shares
            fd = err.fileno()
            return os.pread(fd, os.fstat(fd).st_size, 0).decode(
                errors="replace")
        standing = subprocess.Popen(
            [sys.executable, "-m", "packages.spine.worker", "--interval", "1"],
            cwd=REPO, stdout=subprocess.DEVNULL, stderr=err, text=True,
            env={"PATH": os.environ["PATH"],
                 "SPINE_DATABASE_URL": self.app_dsn,
                 "SPINE_FOLD_DATABASE_URL": FOLD_DSN,
                 "SPINE_TENANT_ID": db_util.TENANT})

        def reap():
            if standing.poll() is None:
                standing.kill()
                standing.wait()
        self.addCleanup(reap)
        first = self._moved(None, 60)
        self.assertIsNotNone(first, "the standing worker never beat")
        self.assertIsNotNone(self._moved(first, 30),
                             "the standing worker never beat twice")

        # F5. Its server STOPPED (its own container, as F2 restarts it), and
        # the SIGTERM sent only once the worker has noticed, so it lands in
        # the backoff and not in a beat.
        stopped = subprocess.run(["docker", "stop", db_util.CONTAINER],
                                 capture_output=True, text=True, timeout=120)
        self.assertEqual(stopped.returncode, 0, stopped.stderr)
        deadline = time.monotonic() + 30
        while "reconnecting in" not in said():
            self.assertLess(time.monotonic(), deadline,
                            f"the worker never noticed: {said()[-2000:]}")
            time.sleep(0.2)
        bound = worker.BACKOFF_SECONDS / 3  # well under one backoff
        standing.send_signal(signal.SIGTERM)
        asked = time.monotonic()
        try:
            code = standing.wait(timeout=bound)
        except subprocess.TimeoutExpired:
            code = None
        self.assertEqual(
            code, 0,
            f"SIGTERM in the backoff with the server down: exit {code} "
            f"(None: still alive) {time.monotonic() - asked:.1f} s later"
            f"\n{said()[-2000:]}")
        self.assertIn("stop requested during the reconnect backoff — "
                      "exiting", said())

    def test_a_NEGATIVE_interval_is_REFUSED_at_the_command_line(self):
        said = io.StringIO()
        # An empty environment: without the refusal, main reaches the boot's
        # KeyError, never a live loop in this process.
        with mock.patch.dict(os.environ, clear=True), \
                contextlib.redirect_stderr(said), \
                self.assertRaises(SystemExit) as refused:
            worker.main(["--interval", "-1"])  # F9
        self.assertEqual(refused.exception.code, 2, said.getvalue())
        self.assertIn("--interval must be 0 or more seconds, not -1",
                      said.getvalue())

    def test_an_ERROR_on_a_LIVE_connection_stays_ONE_ORGANS(self):
        conn = worker._connect(self.app_dsn, db_util.TENANT)
        self.addCleanup(conn.close)
        fold = worker._connect_fold(FOLD_DSN, db_util.TENANT)
        self.addCleanup(fold.close)
        timeout = psycopg.errors.QueryCanceled(
            "canceling statement due to statement timeout")
        self.assertIsInstance(timeout, worker.WORLD)  # F3 bites on the class
        with mock.patch.object(worker, "_expire", side_effect=timeout):
            out = worker.beat(conn, fold_conn=fold, tenant_id=db_util.TENANT)
        self.assertEqual(out["errors"].get("lifecycle"),
                         "QueryCanceled: canceling statement due to "
                         "statement timeout")
        self.assertIn("page", out, "the organs after it never ran")
        self.assertNotIn("last_beat", out["errors"])
        self.assertFalse(conn.closed)


class DatabaseFixtureCleanup(unittest.TestCase):
    def test_each_database_fixture_releases_on_completion_and_setup_failure(self):
        """F1-F4: a fixture must release its database even when setup raises,
        and an acquired connection must close before its database goes away.
        Run the actual setup through unittest's class-cleanup lifecycle.
        """
        for fixture in (ProcessEntryAnchors, StandingWorkerReconnects):
            phases = ("complete", "start", "app_login", "fold_login")
            if fixture is ProcessEntryAnchors:
                phases += ("campus",)
            for phase in phases:
                with self.subTest(fixture=fixture.__name__, phase=phase):
                    events = []

                    def start():
                        events.append("start")
                        if phase == "start":
                            raise RuntimeError("fictional database setup failed")

                    def campus(*args):
                        events.append("campus")
                        if phase == "campus":
                            raise RuntimeError("fictional campus setup failed")

                    def connect(*args, **kwargs):
                        events.append("connect")
                        return mock.Mock(close=lambda: events.append("close"))

                    def login(role):
                        def install(cls):
                            events.append(role + '_login')
                            cls.addClassCleanup(lambda: events.append(role + '_restore'))
                            if phase == role + '_login':
                                raise RuntimeError('fictional ' + role + ' login setup failed')
                            return 'fictional-' + role + '-dsn'
                        return install

                    # A fresh class gets its own cleanup stack, without
                    # running or changing the fixture's product tests.
                    probe = type("FixtureProbe", (unittest.TestCase,), {
                        "setUpClass": classmethod(fixture.setUpClass.__func__),
                        "runTest": lambda self: events.append("test"),
                    })
                    result = unittest.TestResult()
                    with mock.patch.object(db_util, "start_db", start), \
                            mock.patch.object(db_util, "stop_db",
                                              lambda: events.append("stop")), \
                            mock.patch(__name__ + '.install_app_login', login('app')), \
                            mock.patch(__name__ + '.install_fold_login', login('fold')), \
                            mock.patch(__name__ + "._local_tsa",
                                       return_value="fictional-local-tsa"), \
                            mock.patch.object(psycopg, "connect", connect), \
                            mock.patch(__name__ + "._campus", campus):
                        unittest.TestSuite([probe()]).run(result)

                    self.assertEqual(result.testsRun, int(phase == "complete"))
                    self.assertEqual(len(result.errors), int(phase != "complete"))
                    self.assertEqual(result.failures, [])
                    if result.errors:
                        self.assertIn("fictional", result.errors[0][1])
                    expected = ["start"]
                    if phase != 'start':
                        expected.append('app_login')
                    if phase not in ('start', 'app_login'):
                        expected.append('fold_login')
                    connected = (fixture is ProcessEntryAnchors
                                 and phase in ('complete', 'campus'))
                    if connected:
                        expected += ["connect", "campus"]
                    if phase == "complete":
                        expected.append("test")
                    if connected:
                        expected.append("close")
                    if phase not in ('start', 'app_login'):
                        expected.append('fold_restore')
                    if phase != 'start':
                        expected.append('app_restore')
                    self.assertEqual(events, expected + ["stop"])


if __name__ == "__main__":
    unittest.main()
