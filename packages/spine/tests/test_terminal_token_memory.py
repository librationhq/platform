"""The worker's memory of verified tokens (`proof/verify.py::TokenMemory`),
driven through `worker.beat` on a real database with a local test authority.

The terminal organ verifies the whole campus on every beat that has a card to
close or one held at `resolved_pending_proof`, and it asked openssl three
times per token ever earned, each time. The witness is a COUNT of the
processes `proof/verify.py` starts, never a clock:

  * a token already verified costs none on the next beat, a new one three,
    and the verdict is the one a beat with no memory gives, word for word;
  * with the memory WARM, each of these still holds the card: a flipped byte
    in a token, another card's token, a rewritten row with its leaf, a
    removed checkpoint, another pinned authority, a certificate that has
    ended (an entry aged out, and one the certificate would not have
    outlived), and an instant at which an authority of two certificates has
    none in force;
  * at every instant a remembered token gets the answer openssl gives, the
    machine's clock set back during a call included (`TheClock`);
  * a refusal and a timeout are never remembered; a memory is bounded, holds
    hashes and times only, and is nobody's default.

Fictional campuses, no network. A stored row is rewritten the one way it can
be: its insert-only trigger disabled and re-enabled inside one transaction.
"""
import base64
import hashlib
import inspect
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.proof import export as proof_export  # noqa: E402
from packages.spine.proof import verify  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    local_tsa_signer, make_query)
from packages.spine.store.fold import _canonical  # noqa: E402
from packages.spine.store.merkle import leaf_hash  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_terminal_organ as organ  # noqa: E402
from packages.spine.tests.local_tsa import WIDE, _generate_local_tsa  # noqa: E402

HOUR = 3600
#: longer than an entry may stand, so whether one is kept never rests on
#: which token drew the longest age
DAYS = 2


def _authority(d, name, **certificates):
    """A test authority in `d` whose certificates have the dates given, in
    seconds from the epoch: `ca=[(begins, ends), ...]`, several of one name
    and one key; `issuing=` the same for a second authority between them,
    carried inside its tokens; `signer=(begins, ends)`. By `openssl ca`,
    the one command whose start date every OpenSSL here has. Returns the
    signer and the CA certificates' PEM."""
    _generate_local_tsa(d, name=name)

    def run(*args):
        subprocess.run(["openssl", *args], check=True, capture_output=True,
                       cwd=d, timeout=30)

    def write(name, text):
        pathlib.Path(d, name).write_text(text)
    write("dated.cnf", "[ca]\ndefault_ca=x\n[x]\ndatabase=./index.txt\n"
          "new_certs_dir=.\nserial=./dated.srl\ndefault_md=sha256\n"
          "policy=p\nunique_subject=no\n[p]\ncommonName=supplied\n"
          "[ca_ext]\nbasicConstraints=critical,CA:TRUE\n"
          "[signer_ext]\nextendedKeyUsage=critical,timeStamping\n"
          "[req]\ndistinguished_name=n\n[n]\n")
    write("index.txt", "")
    write("dated.srl", "1000\n")

    def issue(who, subject, spans, ext, by):
        if not pathlib.Path(d, f"{who}.key").exists():
            run("genrsa", "-out", f"{who}.key", "2048")
        run("req", "-new", "-config", "dated.cnf", "-key", f"{who}.key",
            "-subj", f"/CN={subject}", "-out", f"{who}.csr")
        out = b""
        for span in spans:
            begins, ends = (time.strftime("%Y%m%d%H%M%SZ", time.gmtime(t))
                            for t in span)
            run("ca", "-batch", "-notext", "-config", "dated.cnf", "-in",
                f"{who}.csr", "-out", f"{who}.new", "-keyfile", f"{by}.key",
                *(["-selfsign"] if by == who else ["-cert", f"{by}.one"]),
                "-startdate", begins, "-enddate", ends, "-extensions", ext)
            pem = pathlib.Path(d, f"{who}.new").read_bytes()
            pathlib.Path(d, f"{who}.one").write_bytes(pem)
            out += pem
        pathlib.Path(d, f"{who}.crt").write_bytes(out)
        return out
    ca = issue("ca", f"{name} CA", certificates["ca"], "ca_ext", "ca")
    by, inside = "ca", ca
    if "issuing" in certificates:
        by = "issuing"
        inside = issue(by, f"{name} Issuing CA", certificates[by], "ca_ext",
                       "ca")
    issue("tsa", name, [certificates["signer"]], "signer_ext", by)
    write("ca.crt", inside.decode())  # what `tsa.cnf` puts in every token
    return local_tsa_signer(d, load_pin=False), ca


class _Openssl:
    """`verify.py`'s own openssl processes, counted, and the wall clock they
    and the memory read. `at` moves both: the real openssl is asked with
    `-attime`, which is its own word for "as if it were then"."""
    SubprocessError = subprocess.SubprocessError

    def __init__(self):
        self.at = None
        self.started = 0
        self.stall = None  # a predicate over argv: that process times out

    def run(self, args, **kwargs):
        self.started += 1
        if self.stall is not None and self.stall(args):
            raise subprocess.TimeoutExpired(args, 30)
        if self.at is not None and "-verify" in args and "-attime" not in args:
            args = [*args, "-attime", str(int(self.at))]
        return subprocess.run(args, **kwargs)

    def time(self):
        return time.time() if self.at is None else self.at


class TheTokenMemory(unittest.TestCase):
    _campus = organ.TheTerminalHolds._campus
    _card = staticmethod(organ.TheTerminalHolds._card)
    _flip = staticmethod(organ.TheTerminalHolds._flip)
    _over = staticmethod(organ.TheTerminalHolds._over)
    _sealed = staticmethod(organ.TheTerminalHolds._sealed)

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.sign, cls.ca = cls._authority("Export TSA")

    @classmethod
    def _authority(cls, name):
        d = tempfile.mkdtemp(prefix="libration-token-memory-tsa-")
        cls.addClassCleanup(shutil.rmtree, d, ignore_errors=True)
        _generate_local_tsa(d, name=name, days=DAYS)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": d})
        return staticmethod(sign), sign.pin

    def setUp(self):
        self.openssl = _Openssl()
        # past every date in a token signed now: a token stamped in the
        # second it is checked is remembered from the next check on. By an
        # hour: with a minute, a machine that stalled for longer was red
        self.openssl.at = time.time() + HOUR
        for name in ("subprocess", "time"):
            patch = mock.patch.object(verify, name, self.openssl)
            patch.start()
            self.addCleanup(patch.stop)

    def _beat(self, conn, tenant, memory, ca=None):
        """One beat, and how many openssl processes its verdict started."""
        before = self.openssl.started
        out = worker.beat(conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=ca or self.ca, token_memory=memory)
        return out, self.openssl.started - before

    def _warm(self, n, slug, each=3):
        """A campus of two bystanders and one card HELD at the seal's guard
        (an engaged overlay), its four tokens (three cards', the tenant's)
        verified once into a fresh memory."""
        tenant = f"00000000-0000-4000-8000-0000000061{n:02d}"
        conn = self._campus(tenant, f"token-memory-{slug}")
        cards = [self._card(conn, tenant, "triaged", "none", "none")
                 for _ in range(2)]
        held = self._card(conn, tenant, "resolved_pending_proof",
                          overlay="engaged")
        memory = verify.TokenMemory()
        out, started = self._beat(conn, tenant, memory)
        self.assertEqual(out["errors"], {})
        self._held(out, held, "guard")
        self.assertEqual(started, 4 * each)
        return conn, tenant, cards, held, memory

    def _held(self, out, card, layer):
        [hold] = out["terminal"]["held"]
        self.assertEqual((hold["card_id"], hold["layer"]), (card, layer), hold)
        self.assertEqual(out["terminal"]["resolved"], 0)
        return hold["detail"]

    def _release(self, conn, tenant, card):
        """The held card may close now: only the proof can hold it."""
        conn.execute("UPDATE spine.cards SET overlay = 'none' WHERE "
                     "tenant_id = %s AND card_id = %s", (tenant, card))

    def _rewrite(self, conn, tables, *statements):
        with conn.transaction():
            for t in tables:
                conn.execute(f"ALTER TABLE spine.{t} "
                             f"DISABLE TRIGGER {t}_insert_only")
            for sql, params in statements:
                self.assertEqual(conn.execute(sql, params).rowcount, 1)
            for t in tables:
                conn.execute(f"ALTER TABLE spine.{t} "
                             f"ENABLE ALWAYS TRIGGER {t}_insert_only")

    def _refused(self, conn, tenant, memory, held, layer, ca=None):
        """The beat holds `held` at `layer`, and says exactly what a beat
        with no memory says."""
        self._release(conn, tenant, held)
        with_memory, _ = self._beat(conn, tenant, memory, ca)
        without, _ = self._beat(conn, tenant, None, ca)
        self._held(with_memory, held, layer)
        self.assertEqual(with_memory["terminal"], without["terminal"])
        self.assertEqual(self._sealed(conn, tenant), 0,
                         "a seal was staged over an export that does not "
                         "verify")

    # ── the work, counted ────────────────────────────────────────────────
    def test_a_VERIFIED_token_costs_NO_PROCESS_and_a_NEW_one_THREE(self):
        conn, tenant, _, held, memory = self._warm(1, "count")
        verdicts = []
        real = proof_export.verify_export

        def heard(*args, **kwargs):
            verdicts.append(real(*args, **kwargs))
            return verdicts[-1]

        with mock.patch.object(proof_export, "verify_export", heard):
            _, warm = self._beat(conn, tenant, memory)
            _, cold = self._beat(conn, tenant, None)
        self.assertEqual((warm, cold), (0, 4 * 3))
        # the authority's times and the checkpoints named: the same words
        self.assertTrue(verdicts[0].ok)
        self.assertIn("anchored: tenant chain", verdicts[0].detail)
        self.assertEqual(verdicts[0], verdicts[1])

        # one more card: its own token, and the tenant's over the new head
        self._card(conn, tenant, "triaged", "none", "none")
        _, started = self._beat(conn, tenant, memory)
        self.assertEqual(started, 2 * 3)

        # and the card closes over the remembered tokens, its seal naming a
        # checkpoint `_checkpoint_over` asked openssl about itself
        self._release(conn, tenant, held)
        with mock.patch.object(worker, "verify_token",
                               wraps=worker.verify_token) as asked:
            out, started = self._beat(conn, tenant, memory)
        self.assertEqual((out["terminal"]["resolved"], started), (1, 0))
        self.assertEqual(asked.call_count, 1)

    def test_the_LOOP_hands_ONE_memory_to_every_beat_across_a_RECONNECT(self):
        handed = []

        def beat(_conn, **seams):
            handed.append(seams["token_memory"])
            if len(handed) == 2:
                raise psycopg.OperationalError("the server went away")
            return {"errors": {}}

        def run():
            with mock.patch.object(worker, "_connect"), \
                    mock.patch.object(worker, "beat", beat), \
                    mock.patch.object(worker, "_sleep_unless_stopped",
                                      lambda _s: len(handed) % 3 == 0):
                worker.run_forever("postgresql://fictional", tenant_id=(
                    "00000000-0000-4000-8000-000000006100"))
        run()
        self.assertEqual(len(handed), 3)
        self.assertIs(type(handed[0]), verify.TokenMemory)
        self.assertEqual(len({id(m) for m in handed}), 1)
        run()  # another loop, another memory: nothing is the module's own
        self.assertIsNot(handed[3], handed[0])

    def test_NOBODY_ELSE_is_given_a_memory(self):
        """An export a person takes, verified in the process whose memory
        is warm, still asks openssl about every token."""
        conn, tenant, cards, _, _ = self._warm(2, "default")
        bundle = proof_export.parse_export_bytes(
            proof_export.serialize_export_bytes(proof_export.export_card(
                conn, tenant_id=tenant, card_id=cards[0])))
        for _ in range(2):
            before = self.openssl.started
            self.assertTrue(verify.verify_export(
                bundle, trusted_ca_pem=self.ca).ok)
            self.assertEqual(self.openssl.started - before, 4 * 3)
        for fn in (verify.verify_export, worker.beat, worker._terminal,
                   proof_export.verify_export_for_terminal_seal):
            self.assertIsNone(inspect.signature(fn).parameters[
                "token_memory"].default, fn.__name__)

        class Agreeable(verify.TokenMemory):
            def recall(self, key):
                return True
        got = verify.verify_export(bundle, trusted_ca_pem=self.ca,
                                   token_memory=Agreeable())
        self.assertEqual((got.ok, got.failed_layer), (False, "unusable"))

    # ── what must stay RED with the memory warm ──────────────────────────
    def test_a_FLIPPED_BYTE_in_a_remembered_token_HOLDS(self):
        conn, tenant, cards, held, memory = self._warm(3, "flip")
        self._flip(conn, tenant, cards[0])
        self._refused(conn, tenant, memory, held, "timestamp")

    def test_ANOTHER_CARDS_remembered_token_HOLDS(self):
        """The other token verified, over its own root. Over this one it was
        never asked."""
        conn, tenant, cards, held, memory = self._warm(4, "other-card")
        mine, other = (self._over(conn, tenant, c)[0] for c in cards)
        self._rewrite(conn, ["checkpoints"], (
            "UPDATE spine.checkpoints SET tsa1_ref = (SELECT tsa1_ref FROM "
            "spine.checkpoints WHERE tenant_id = %s AND checkpoint_id = %s) "
            "WHERE tenant_id = %s AND checkpoint_id = %s",
            (tenant, other, tenant, mine)))
        self._refused(conn, tenant, memory, held, "timestamp")

    def test_a_REWRITTEN_ROW_with_its_LEAF_HOLDS(self):
        """The tail event rewritten whole: canonical bytes, row hash, leaf
        and chain head agree, and every stored token is one the memory
        holds. No checkpoint is over the new root."""
        conn, tenant, _, held, memory = self._warm(5, "rewrite")
        event, owner, canonical, prev = conn.execute(
            "SELECT event_id, card_id::text, canonical_bytes, prev_hash FROM "
            "spine.events WHERE tenant_id = %s ORDER BY seq DESC LIMIT 1",
            (tenant,)).fetchone()
        self.assertEqual(owner, held)
        envelope = json.loads(bytes(canonical))
        envelope["payload"]["degraded"] = True
        canonical = _canonical(envelope)
        row_hash = hashlib.sha256(bytes(prev) + canonical).digest()
        self._rewrite(
            conn, ["events", "card_merkle"],
            ("UPDATE spine.events SET payload = %s, canonical_bytes = %s, "
             "row_hash = %s WHERE tenant_id = %s AND event_id = %s",
             (json.dumps(envelope["payload"]), canonical, row_hash, tenant,
              event)),
            ("UPDATE spine.card_merkle SET leaf_hash = %s WHERE tenant_id = "
             "%s AND event_id = %s", (leaf_hash(row_hash), tenant, event)))
        conn.execute("UPDATE spine.chain_state SET head_hash = %s WHERE "
                     "tenant_id = %s", (row_hash, tenant))
        self._refused(conn, tenant, memory, held, "merkle")

    def test_a_REMOVED_checkpoint_HOLDS(self):
        """Its token was remembered. A memory answers only what is asked,
        and with the row gone nothing asks."""
        conn, tenant, cards, held, memory = self._warm(6, "removed")
        self._rewrite(conn, ["checkpoints"], (
            "DELETE FROM spine.checkpoints WHERE tenant_id = %s AND "
            "checkpoint_id = %s",
            (tenant, self._over(conn, tenant, cards[0])[0])))
        self._refused(conn, tenant, memory, held, "merkle")

    def test_ANOTHER_PINNED_AUTHORITY_HOLDS(self):
        conn, tenant, _, held, memory = self._warm(7, "other-pin")
        _, other = self._authority("Another TSA")
        self._refused(conn, tenant, memory, held, "timestamp", ca=other)

    # ── the clock, openssl's other input ─────────────────────────────────
    def test_a_CERTIFICATE_THAT_ENDED_HOLDS_whatever_was_remembered(self):
        """Checked at once, an entry ages out before the authority's
        certificates end; checked four hours before that end, its age
        would outlast them, so it is not kept at all, and not looked
        ahead for either."""
        end = DAYS * 24 * HOUR
        for n, checked, each, seen in ((8, HOUR, 3, 0),
                                       (9, end - 4 * HOUR, 2, 4 * 2)):
            with self.subTest(checked=checked):
                now = time.time()
                self.openssl.at = now + checked
                conn, tenant, _, held, memory = self._warm(
                    n, f"ended-{n}", each)
                self.openssl.at += HOUR
                _, started = self._beat(conn, tenant, memory)
                self.assertEqual(started, seen)
                self.openssl.at = now + end + 60
                self._refused(conn, tenant, memory, held, "timestamp")

    def test_a_GAP_between_two_certificates_of_ONE_authority_HOLDS(self):
        """Two authorities are pinned, and the closing card's own token is
        by the one in force. A bystander's is by the other, renewed late:
        its first certificate ends in two hours, its second begins in ten.
        Between them no check without a memory is GREEN."""
        now, d = time.time(), tempfile.mkdtemp(prefix="libration-gap-tsa-")
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        late, gap = _authority(
            d, "Late TSA", signer=(now - HOUR, now + 999 * HOUR),
            ca=[(now - HOUR, now + 2 * HOUR),
                (now + 10 * HOUR, now + 999 * HOUR)])
        pin, memory = self.ca + gap, verify.TokenMemory()
        tenant = "00000000-0000-4000-8000-000000006113"
        conn = self._campus(tenant, "token-memory-gap")
        self._card(conn, tenant, "triaged", "none", "none")
        worker._seal(conn, tenant_id=tenant, sign=late, trusted_ca_pem=pin)
        held = self._card(conn, tenant, "resolved_pending_proof",
                          overlay="engaged")
        out, _ = self._beat(conn, tenant, memory, pin)
        self.assertEqual(out["errors"], {})
        self._held(out, held, "guard")
        self.openssl.at += 5 * HOUR
        self._refused(conn, tenant, memory, held, "timestamp", ca=pin)

    def test_an_AGED_entry_and_a_clock_SET_BACK_are_asked_again(self):
        """Within half the age every token is remembered; between that and
        the whole age they come due spread out, never all at once."""
        memory = verify.TokenMemory()
        keys = [memory.key(b"verified", bytes([i])) for i in range(200)]
        self.openssl.at = start = 1_800_000_000.0
        for key in keys:
            memory.keep(key, start, memory.until(key, start), True)

        def standing(at):
            self.openssl.at = at
            return sum(memory.recall(k) is not None for k in keys)
        age = verify.TOKEN_MEMORY_SECONDS
        self.assertEqual(standing(start + age / 2 - 1), 200)
        self.assertTrue(70 < standing(start + age * 3 / 4) < 130)
        self.assertEqual(standing(start + age), 0)
        self.assertEqual(standing(start - 1), 0)
        self.assertEqual(standing(start), 200)

    # ── only a pass is remembered ────────────────────────────────────────
    def test_a_REFUSAL_and_a_TIMEOUT_are_NOT_REMEMBERED(self):
        conn, tenant, cards, held, memory = self._warm(10, "refusal")
        [(checkpoint, token)] = conn.execute(
            "SELECT checkpoint_id, tsa1_ref FROM spine.checkpoints WHERE "
            "tenant_id = %s AND checkpoint_id = %s",
            (tenant, self._over(conn, tenant, cards[0])[0])).fetchall()
        self._flip(conn, tenant, cards[0])
        for _ in range(2):  # asked again, one process, refused again
            out, started = self._beat(conn, tenant, memory)
            self._held(out, held, "timestamp")
            self.assertEqual(started, 1)
        self._rewrite(conn, ["checkpoints"], (
            "UPDATE spine.checkpoints SET tsa1_ref = %s WHERE tenant_id = %s "
            "AND checkpoint_id = %s", (token, tenant, checkpoint)))
        out, started = self._beat(conn, tenant, memory)
        self._held(out, held, "guard")  # GREEN: only the overlay holds it
        self.assertEqual(started, 0)

        # a timeout on the check itself is a hold, and is asked again
        fresh = verify.TokenMemory()
        self.openssl.stall = lambda args: "-verify" in args
        out, started = self._beat(conn, tenant, fresh)
        self.assertIn("TimeoutExpired", self._held(out, held, "export"))
        self.assertEqual((started, fresh._kept), (1, {}))
        # one on the look ahead alone leaves the verdict as it is today,
        # and the token unremembered
        ahead = str(int(self.openssl.at) + HOUR)
        self.openssl.stall = lambda args: "-attime" in args and args[-1] > ahead
        out, started = self._beat(conn, tenant, fresh)
        self._held(out, held, "guard")
        self.assertEqual(started, 4 * 3)
        self.openssl.stall = None
        _, started = self._beat(conn, tenant, fresh)
        self.assertEqual(started, 4 * 3)
        self.assertEqual(self._beat(conn, tenant, fresh)[1], 0)

    # ── what it is asked with, and what it holds ─────────────────────────
    def test_the_STRICT_TYPES_are_asked_BEFORE_the_memory(self):
        """A warm memory answers exact bytes only."""
        class Bytes(bytes):
            pass
        conn, tenant, cards, _, memory = self._warm(11, "types")
        [(root, a, b, ref)] = conn.execute(
            "SELECT root_hash, seq_from, seq_to, tsa1_ref FROM "
            "spine.checkpoints WHERE tenant_id = %s AND checkpoint_id = %s",
            (tenant, self._over(conn, tenant, cards[0])[0])).fetchall()
        asked = [base64.b64decode(ref),
                 verify._checkpoint_digest(bytes(root), a, b), self.ca]
        before = self.openssl.started
        self.assertIsNone(verify._token_refusal(*asked, memory))
        self.assertIsNotNone(verify._gen_time(asked[0], memory))
        for i, part in enumerate(asked):
            for wrong in (Bytes(part), bytearray(part), b"", None):
                args = [*asked[:i], wrong, *asked[i + 1:]]
                self.assertEqual(verify._token_refusal(*args, memory),
                                 "ts-verify failed")
        self.assertIsNone(verify._gen_time(Bytes(asked[0]), memory))
        self.assertEqual(self.openssl.started, before)
        # the lengths are in the key: a byte moved across a border is
        # another question
        self.assertNotEqual(memory.key(b"verified", b"ab", b"c"),
                            memory.key(b"verified", b"a", b"bc"))

    def test_it_is_BOUNDED_and_holds_HASHES_and_TIMES_only(self):
        conn, tenant, _, held, memory = self._warm(12, "bounded")
        self.assertEqual(len(memory._kept), 4 * 2)
        for key, (since, until, answer) in memory._kept.items():
            self.assertEqual((type(key), len(key)), (bytes, 32))
            self.assertEqual((type(since), type(until)), (int, int))
            self.assertTrue(answer is True or type(answer).__name__ ==
                            "datetime", answer)
        with mock.patch.object(verify, "TOKEN_MEMORY_ENTRIES", 5):
            small = verify.TokenMemory()
            started = [self._beat(conn, tenant, small)[1] for _ in range(3)]
            self.assertEqual(len(small._kept), 5)
            # what fits stays and helps; the rest is asked, never blessed
            self.assertTrue(0 < started[1] < 4 * 3 <= started[0])
            self.assertEqual(started[1], started[2])
            self._flip(conn, tenant, held)
            self._held(self._beat(conn, tenant, small)[0], held, "timestamp")
            # and what aged out makes room
            self.openssl.at += verify.TOKEN_MEMORY_SECONDS + 1
            small.keep(b"k" * 32, self.openssl.at, int(self.openssl.at) + 9,
                       True)
            self.assertEqual(list(small._kept), [b"k" * 32])


class TheClock(unittest.TestCase):
    """No database: one token at a time, asked as the verifier asks it. A
    pass from the memory at an instant openssl refuses is a proof nobody
    gives (the attack on this memory's first version, both its cases)."""
    DIGEST = hashlib.sha256(b"fictional").digest()

    def setUp(self):
        self.openssl = _Openssl()
        for name in ("subprocess", "time"):
            patch = mock.patch.object(verify, name, self.openssl)
            patch.start()
            self.addCleanup(patch.stop)
        self.t0 = int(time.time()) + HOUR  # as above
        self.openssl.at = self.t0

    def _token(self, **certificates):
        d = tempfile.mkdtemp(prefix="libration-clock-tsa-")
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        sign, ca = _authority(d, "Clock TSA", **{
            who: [(self.t0 + a * HOUR, self.t0 + b * HOUR) for a, b in spans]
            if who != "signer" else
            tuple(self.t0 + x * HOUR for x in spans)
            for who, spans in certificates.items()})
        return sign(make_query(self.DIGEST)), ca

    def _ask(self, token, pin, memory):
        before = self.openssl.started
        got = verify._token_refusal(token, self.DIGEST, pin, memory)
        return got, self.openssl.started - before

    def _at_every_instant(self, token, pin, red):
        """The memory asked over 30 hours, first warmed at `t0`; the count
        of processes its second question starts."""
        memory = verify.TokenMemory()
        self.openssl.at = self.t0
        self.assertIsNone(self._ask(token, pin, memory)[0])
        _, again = self._ask(token, pin, memory)
        for hours in (-0.5, 0, 1, 1.9, 2.1, 5, 9.9, 10.1, 11.9, 13, 23, 25, 30):
            self.openssl.at = self.t0 + hours * HOUR
            fresh, _ = self._ask(token, pin, None)
            self.assertEqual(self._ask(token, pin, memory)[0], fresh,
                             f"at {hours:+} h")
            self.assertEqual(fresh is not None, red(hours),
                             f"the case is not built, at {hours:+} h")
        return again

    def test_the_memory_says_what_openssl_says_AT_EVERY_INSTANT(self):
        ever, gap = (-9, 999), [(-9, 2), (10, 999)]

        def inside(h):
            return 2 < h < 10
        for case, certificates, red, again in (
                ("one certificate", dict(ca=[ever]), lambda h: False, 0),
                ("one that ends in 11 hours", dict(ca=[(-9, 11)]),
                 lambda h: h > 11, 2),
                ("two in the pin, a gap between", dict(ca=gap), inside, 2),
                ("two inside the token, a gap between",
                 dict(ca=[ever], issuing=gap), inside, 2),
                ("one in the pin that ended long ago",
                 dict(ca=[(-99, -9), ever]), lambda h: False, 0)):
            with self.subTest(case=case):
                token, pin = self._token(signer=ever, **certificates)
                self.assertEqual(self._at_every_instant(token, pin, red),
                                 again)

    def test_the_LOOK_AHEAD_stands_alone_too(self):
        """A date the search did not see: openssl's own answer for the
        entry's last instant still keeps the pass out of the memory."""
        token, pin = self._token(ca=[(-9, 11)], signer=(-9, 999))
        with mock.patch.object(verify, "_no_date_inside", lambda *_: True):
            self.assertEqual(
                self._at_every_instant(token, pin, lambda h: h > 11), 3)

    def test_a_CLOCK_SET_BACK_while_openssl_answers(self):
        """The signer's certificate began two hours ago; the clock goes back
        three as openssl's first answer comes. Before that beginning
        the token is refused, whatever was remembered."""
        token, pin = self._token(ca=[(-9, 999)], signer=(-2, 999))
        memory, answer = verify.TokenMemory(), self.openssl.run
        asked = []

        def step(args, **kwargs):
            asked.extend(int(args[i + 1]) for i, a in enumerate(args)
                         if a == "-attime")
            got = answer(args, **kwargs)
            self.openssl.at = self.t0 - 3 * HOUR
            return got
        with mock.patch.object(self.openssl, "run", step):
            self.assertIsNone(self._ask(token, pin, memory)[0])
        # openssl was asked, by name, for the entry's two ends and no other
        since, until, _ = memory._kept[memory.key(
            b"verified", token, self.DIGEST, pin)]
        self.assertEqual((asked, since), ([since, until], self.t0))
        self.openssl.at = self.t0 - 5 * HOUR / 2
        self.assertEqual(self._ask(token, pin, None)[0], "ts-verify failed")
        self.assertEqual(self._ask(token, pin, memory)[0], "ts-verify failed")

    def test_a_FULL_memory_costs_no_more_than_NONE(self):
        """A token the memory has no room for, with not one slot free and
        with only its genTime's: each beat starts the three processes a
        check without a memory does, never a fourth."""
        token, pin = self._token(ca=[(-9, 999)], signer=(-9, 999))

        def beat(memory):
            before = self.openssl.started
            self.assertIsNone(self._ask(token, pin, memory)[0])
            self.assertIsNotNone(verify._gen_time(token, memory))
            return self.openssl.started - before
        self.assertEqual(beat(None), 3)
        for free in (0, 1, 2):
            with self.subTest(free=free):
                memory = verify.TokenMemory()
                for n in range(verify.TOKEN_MEMORY_ENTRIES - free):
                    memory.keep(b"%d" % n, self.t0, self.t0 + 24 * HOUR, True)
                seen = []
                for _ in range(3):
                    seen.append(beat(memory))
                    self.openssl.at += 30
                self.assertEqual(seen, [3, 0, 0] if free == 2 else [3] * 3)
                self.assertEqual(
                    [memory.recall(k) is not None for k in (
                        memory.key(b"genTime", token),
                        memory.key(b"verified", token, self.DIGEST, pin))],
                    [free > 0, free > 1])

    def test_what_cannot_be_READ_is_not_remembered(self):
        """Every date of every certificate is found, and a pin that is not
        all certificates, or digits that are no date, count as unread."""
        token, pin = self._token(ca=[(-9, 700)], signer=(-8, 800))
        since = self.t0

        def free(since, until, token=token, pin=pin):
            return verify._no_date_inside(token, pin, since, until)
        self.assertTrue(free(since, since + 600 * HOUR))
        for hours in (-9, -8, 700, 800):
            at = self.t0 + hours * HOUR
            self.assertFalse(free(at, at), hours)
            self.assertFalse(free(at - 1, at), hours)
            self.assertFalse(free(at, at + 1), hours)
            self.assertTrue(free(at + 1, at + 9), hours)
        for text, year in ((b"491231235959Z", 2049), (b"500101000000Z", 1950),
                           (b"19491231235959Z", 2049),
                           (b"20550101000000Z", 2055)):
            at = int(datetime(year, *((12, 31, 23, 59, 59) if year == 2049
                                      else (1, 1)),
                              tzinfo=timezone.utc).timestamp())
            self.assertFalse(free(at, at, token + text), text)
            self.assertTrue(free(at + 1, at + 9, token + text), text)
        # one date, 2049-12-31 23:59:59, in the parts openssl also reads
        at = int(datetime(2049, 12, 31, 23, 59, 59,
                          tzinfo=timezone.utc).timestamp())
        for parts in (b"\x37\x11\x17\x05" b"49123\x17\x08" b"1235959Z",
                      b"\x37\x80\x04\x0c" b"491231235959\x04\x01Z\0\0",
                      b"\x38\x15\x04\x02" b"20\x04\x00\x04\x0d"
                      b"491231235959Z",
                      b"\x3f\x17\x11\x04\x0b" b"49123123595\x04\x02"
                      b"9Z"):
            self.assertFalse(free(at, at, token + parts), parts)
            self.assertTrue(free(at + 1, at + 9, token + parts), parts)
        self.assertFalse(free(since, since + 1, token + b"991399999999Z"))
        self.assertFalse(free(since, since + 1, pin=pin + b"-----BEGIN X509 "
                              b"CRL-----\nAA==\n-----END X509 CRL-----\n"))
        self.assertFalse(free(since, since + 1, pin=pin.replace(
            b"MII", b"MI!", 1)))

    def test_naming_the_INSTANT_changes_no_refusal(self):
        """With a memory openssl is told the time. Everything it refused
        without being told, it refuses, in the same words."""
        token, pin = self._token(ca=[(-9, 999)], signer=(-9, 999))
        _, other = self._token(ca=[(-9, 999)], signer=(-9, 999))
        wide = tempfile.mkdtemp(prefix="libration-clock-tsa-")
        self.addCleanup(shutil.rmtree, wide, ignore_errors=True)
        _generate_local_tsa(wide, digests=WIDE, name="Wide TSA", days=DAYS)
        sha3 = subprocess.run(
            ["openssl", "ts", "-query", "-digest", self.DIGEST.hex(),
             "-sha3-256", "-cert"], check=True, capture_output=True).stdout
        flipped = bytearray(token)
        flipped[-9] ^= 1
        wide_ca = pathlib.Path(wide, "ca.crt").read_bytes()
        for case, args, words in (
                ("a flipped byte", (bytes(flipped), self.DIGEST, pin),
                 "ts-verify failed"),
                ("cut short", (token[:-9], self.DIGEST, pin),
                 "ts-verify failed"),
                ("another digest", (token, b"\x11" * 32, pin),
                 "ts-verify failed"),
                ("another authority", (token, self.DIGEST, other),
                 "ts-verify failed"),
                ("another algorithm",
                 (local_tsa_signer(wide)(sha3), self.DIGEST, wide_ca),
                 "imprint algorithm not sha256")):
            with self.subTest(case=case):
                memory = verify.TokenMemory()
                self.assertEqual(verify._token_refusal(*args), words)
                self.assertEqual(verify._token_refusal(*args, memory), words)
                self.assertEqual(memory._kept, {})


if __name__ == "__main__":
    unittest.main()
