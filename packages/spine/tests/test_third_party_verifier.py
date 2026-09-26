"""THE VERIFIER ARC (D-128 ruling 3) — the STANDALONE tool, driven the way
a skeptic drives it: a subprocess, a file, a CA path, an exit code.

RED-FIRST, and the order in this file is the law's order: FIVE tampered
bundles are refused — each at its named layer — BEFORE the untampered
bundle is ever allowed to pass. A verifier trusted on a real export before
it has refused a forged one is a rubber stamp with a hash function.

The fixture walk is `test_proof_export.py`'s (a real card through draft →
approval → fold → checkpoint against a LOCAL test-TSA whose CA the caller
trusts out of band). The tool under test imports NO Libration code — the
last leg proves that from its AST, so the skeptic's audit surface can
never silently grow a dependency on the producers it checks.
"""
import ast
import base64
import hashlib
import json
import os
import pathlib
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_card, checkpoint_digest, local_tsa_signer, make_query)
from packages.spine.proof.export import (  # noqa: E402
    export_card, read_export, write_export)
from packages.spine.proof.verify import (  # noqa: E402
    _canonical, verify_export)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_proof_export import (  # noqa: E402
    _generate_local_tsa)
from packages.spine.tests.test_proof_verify import (  # noqa: E402
    A4_CARD, BREAKS, PLANTED, TOO_DEEP, _deep_file, _hostile_bundles,
    _percard_bundle, _restatus, _shape_bundles, _typed_bundles)
from packages.spine.tests.test_tsa_charter import (  # noqa: E402
    _authority, _shapes, _stamped, cli)

TENANT = "00000000-0000-4000-8000-0000000000d7"
RELEASE = "third-party-verifier-graph/v1"
# safely in the past for the freshness guard (a_mirrored_belief_is_not_rewritten refuses future as_of)
NOW = datetime(2026, 8, 20, 4, 0, tzinfo=timezone.utc)
VERIFIER = str(pathlib.Path(__file__).resolve().parents[3]
               / "verifier" / "verify_libration_export.py")
#: Names for the checkpoints P-1's legs add to the bundle (fictional ids).
FOREIGN_ID = "00000000-0000-4000-8000-00000000f0d7"
LATER_ID = "00000000-0000-4000-8000-00000000a7d7"
#: The malformed row's name, when it has one (P-1b; fictional).
BAD_ID = "00000000-0000-4000-8000-00000000bad7"


def _row(**changes):
    """A malformed copy of the card's own checkpoint row, named BAD_ID: each
    key set to its value, or dropped where the value is `...`."""
    def made(row):
        row = dict(row, checkpoint_id=BAD_ID, **changes)
        return {k: v for k, v in row.items() if v is not ...}
    return made


#: P-1b (door 4483 A1): every class of malformed checkpoint row measured on
#: a20742df — each made from the card's own row, with the defect BOTH
#: verifiers now name it by. Before the cure the CLI refused the WHOLE bundle
#: UNUSABLE on each but `root_hash null` and the numeric string and float
#: (which it coerced, and ANCHORED on, where the in-tree one refused them).
MALFORMED = {
    "a string, not a row": (lambda row: "not a checkpoint",
                            "[row] not a JSON object"),
    "null, not a row": (lambda row: None, "[row] not a JSON object"),
    "root_hash missing": (_row(root_hash=...), "[root_hash] missing"),
    "root_hash null": (_row(root_hash=None), "[root_hash] null"),
    "root_hash not base64": (_row(root_hash="not base64!"),
                             "[root_hash] not base64"),
    "root_hash a number": (_row(root_hash=7), "[root_hash] not base64"),
    "tsa1_ref missing": (_row(tsa1_ref=...), "[tsa1_ref] missing"),
    "tsa1_ref null": (_row(tsa1_ref=None), "[tsa1_ref] null"),
    "tsa1_ref not base64": (_row(tsa1_ref="not base64!"),
                            "[tsa1_ref] not base64"),
    "tsa1_ref a number": (_row(tsa1_ref=7), "[tsa1_ref] not base64"),
    "seq_from missing": (_row(seq_from=...), "[seq_from] missing"),
    "seq_to null": (_row(seq_to=None), "[seq_to] null"),
    "seq_from not a number": (_row(seq_from="not-a-number"),
                              "[seq_from] not an integer"),
    "seq_from its own value as a string": (
        lambda row: _row(seq_from=str(row["seq_from"]))(row),
        "[seq_from] not an integer"),
    "seq_from its own value as a float": (
        lambda row: _row(seq_from=float(row["seq_from"]))(row),
        "[seq_from] not an integer"),
    "seq_from negative": (_row(seq_from=-1), "[seq_from] out of range"),
    "seq_to 2**64": (_row(seq_to=2**64), "[seq_to] out of range"),
}


def _named(at, made, defect):
    """How a malformed row at position `at` is named: its position, its id
    when the row is a JSON object that carries one, its defect."""
    k = made.get("checkpoint_id") if isinstance(made, dict) else None
    return f"row #{at}" + (f" (checkpoint {k})" if k else "") + f" {defect}"


class TheStandaloneVerifier(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'tp-verifier','Third Party College',"
                "true) ON CONFLICT DO NOTHING", (TENANT,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (TENANT,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (D-128 r3)',"
                "'2026-08-27','the verifier campus') ON CONFLICT DO NOTHING",
                (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (TENANT, RELEASE, ontology,
                 '{"source":"synthetic fixture","ingestion_run":"tpv"}'))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class, "
                "provenance) VALUES (%s,%s,%s,'space-tpv-1','space','Verifier "
                "Hall','asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (TENANT, RELEASE, ontology))
        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-tpv-tsa-")
        _generate_local_tsa(cls.tsa_dir)
        cls.ca_path = os.path.join(cls.tsa_dir, "ca.crt")
        # ONE walk, ONE export file, shared by every leg (tampers are copies).
        with cls.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (TENANT,))
            cls.card = str(cur.fetchone()[0])
            for i in range(3):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'space-tpv-1','residence',"
                    "%s,'sis.housing',%s,%s)",
                    (TENANT, f"tpv-{cls.card[:8]}-{i}",
                     NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(
            cls.conn, tenant_id=TENANT, card_id=cls.card,
            entities=["space-tpv-1"], owner_ref="ops-lead", now=NOW)
        record_approval(cls.conn, tenant_id=TENANT,
                        notice_id=drafted["notice_id"],
                        approver_ref="dean-rivera",
                        reason="the outage affects Verifier Hall")
        fold_staging(cls.conn, tenant_id=TENANT)
        # the wall-clock window the card's ONE token is signed inside (P-1)
        cls.opened = datetime.now(timezone.utc).replace(microsecond=0)
        checkpoint_card(cls.conn, tenant_id=TENANT, card_id=cls.card,
                        sign=local_tsa_signer(cls.tsa_dir))
        cls.closed = datetime.now(timezone.utc)
        # a SECOND, WORKING authority (P-1): valid under ITS OWN CA only
        cls.foreign_dir = tempfile.mkdtemp(prefix="libration-tpv-foreign-")
        _generate_local_tsa(cls.foreign_dir)
        cls.workdir = tempfile.mkdtemp(prefix="libration-tpv-")
        cls.bundle = os.path.join(cls.workdir, "proof.json")
        write_export(cls.bundle,
                     export_card(cls.conn, tenant_id=TENANT, card_id=cls.card))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()
        shutil.rmtree(cls.tsa_dir, ignore_errors=True)
        shutil.rmtree(cls.workdir, ignore_errors=True)
        shutil.rmtree(cls.foreign_dir, ignore_errors=True)

    def _run(self, bundle, ca=None):
        return subprocess.run(
            [sys.executable, VERIFIER, bundle, "--ca", ca or self.ca_path],
            capture_output=True, text=True, timeout=120)

    def _tampered(self, mutate, name):
        with open(self.bundle) as f:
            obj = json.load(f)
        mutate(obj)
        path = os.path.join(self.workdir, name)
        with open(path, "w") as f:
            json.dump(obj, f)
        return path

    def _ess_openssl(self):
        """An `openssl` whose `ts -verify` refuses exactly as Sectigo's
        tokens do — layer 4's composed path, forced, for `--openssl`."""
        shim = os.path.join(self.workdir, "openssl-ess")
        with open(shim, "w") as f:
            f.write('#!/bin/sh\nif [ "$1" = ts ] && [ "$2" = -verify ]; then\n'
                    '  echo "ess cert id not found" >&2; exit 1\nfi\n'
                    f'exec {shutil.which("openssl")} "$@"\n')
        os.chmod(shim, 0o755)
        return shim

    # ── THE FIVE REFUSALS, FIRST ──────────────────────────────────────
    def test_a_CANONICAL_tamper_is_refused_by_name(self):
        def m(o):
            o["events"][0]["payload"] = {"forged": True}
        r = self._run(self._tampered(m, "t_canonical.json"))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("RED [canonical]", r.stdout)

    def test_a_CHAIN_tamper_is_refused_by_name(self):
        def m(o):
            rh = o["events"][0]["row_hash"]
            o["events"][0]["row_hash"] = ("B" if rh[0] != "B" else "A") + rh[1:]
        r = self._run(self._tampered(m, "t_chain.json"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("RED [chain]", r.stdout)

    def test_a_MERKLE_tamper_is_refused_by_name(self):
        def m(o):
            lh = o["card_merkle"][0]["leaf_hash"]
            o["card_merkle"][0]["leaf_hash"] = \
                ("B" if lh[0] != "B" else "A") + lh[1:]
        r = self._run(self._tampered(m, "t_merkle.json"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("RED [merkle]", r.stdout)

    def test_a_TIMESTAMP_tamper_is_refused_by_name(self):
        # The tamper is a VALID token over the WRONG digest — the real
        # attack (whoever owns a TSA can mint well-formed tokens at
        # will; what they cannot mint is one whose imprint matches
        # THIS merkle root). A mid-DER byte-flip stood here first and
        # was refused on one machine yet PASSED on CI: the fixture TSA
        # is generated fresh per run, DER layout varies with the key,
        # and a fixed offset lands in slack bytes on some layouts —
        # openssl still verified. Imprint mismatch is position-
        # independent: deterministic on every openssl, every layout.
        def m(o):
            import base64 as b, hashlib
            forged = local_tsa_signer(self.tsa_dir)(
                make_query(hashlib.sha256(b"the forged history").digest()))
            o["checkpoints"][0]["tsa1_ref"] = b.b64encode(forged).decode()
        r = self._run(self._tampered(m, "t_timestamp.json"))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("RED [timestamp]", r.stdout)
        # P-1: the card's ONLY checkpoint is the tampered one — so it stays
        # RED, and the checkpoint that failed is NAMED under the verdict
        self.assertIn(f"unverified: checkpoint "
                      f"{self._checkpoint()['checkpoint_id']} [timestamp] "
                      f"over card {self.card}'s root", r.stdout)

    def test_a_PLANTED_imprint_in_the_replys_status_is_REFUSED_on_the_ESS_path(
            self):
        """Door 4483 B1's sibling, on layer 4's SECOND way (the composed ESS
        path). An `openssl` whose `ts -verify` refuses exactly as Sectigo's
        tokens do forces it (the honest bundle then passes BY that path —
        asserted, or this measures nothing). The forgery: a genuine token
        from the PINNED authority over ANOTHER digest, its reply's UNSIGNED
        status carrying a hexdump of this bundle's digest. `cms -verify`
        passes (the token is genuine), so only the imprint read decides.
        RED-first (2026-09-24): reading the reply's rendering, the planted
        imprint passed — GREEN over a digest no token signed."""
        shim = self._ess_openssl()

        def run(bundle):
            return subprocess.run(
                [sys.executable, VERIFIER, bundle, "--ca", self.ca_path,
                 "--openssl", shim, "--explain"],
                capture_output=True, text=True, timeout=120)

        honest = run(self.bundle)
        self.assertEqual(honest.returncode, 0, honest.stdout + honest.stderr)
        self.assertIn("the ESS wrinkle path", honest.stdout)
        cp = self._checkpoint()
        digest = checkpoint_digest(base64.b64decode(cp["root_hash"]),
                                   cp["seq_from"], cp["seq_to"])
        rows = "\n".join(
            f"    {o:04x} - " + " ".join(f"{b:02x}" for b in digest[o:o + 8])
            + "-" + " ".join(f"{b:02x}" for b in digest[o + 8:o + 16])
            + "   ................" for o in (0, 16))
        other = local_tsa_signer(self.tsa_dir)(
            make_query(hashlib.sha256(b"the forged history").digest()))

        def m(o):
            o["checkpoints"][0]["tsa1_ref"] = base64.b64encode(
                _restatus(other, "ok\n" + rows)).decode()
        r = run(self._tampered(m, "t_ess_imprint.json"))
        self.assertEqual(r.returncode, 1, "a PLANTED imprint anchored a "
                         f"digest no token signed: {r.stdout}{r.stderr}")
        self.assertIn("RED [timestamp]", r.stdout)

    def test_a_LONGER_signed_imprint_holding_the_digest_is_REFUSED_on_the_ESS_path(
            self):
        """Door 4494 A1 (P-2b), in the stranger's tool: layer 4's composed
        path compared the SIGNED imprint by CONTAINMENT and never read its
        algorithm, so a stamp over a chosen 64-byte value holding THIS
        bundle's checkpoint digest anchored the card. Each of `_shapes`
        (test_tsa_charter's) is signed by a local authority whose CA is
        the one pinned, and the composed path is forced — so `cms -verify`
        passes and only the imprint decides (the genuine stamp anchoring
        is asserted, or this measures nothing). RED-first (2026-09-24):
        the three sha512 shapes and the sha3-256 one were GREEN."""
        wide = os.path.join(self.workdir, "wide-tsa")
        os.mkdir(wide)
        ca, shim = _authority(wide), self._ess_openssl()
        cp = self._checkpoint()
        d = checkpoint_digest(base64.b64decode(cp["root_hash"]),
                              cp["seq_from"], cp["seq_to"]).hex()
        said = {}
        for name, (alg, imprint) in _shapes(d).items():
            token = base64.b64encode(_stamped(wide, alg, imprint)).decode()

            def m(o, token=token):
                o["checkpoints"][0]["tsa1_ref"] = token
            r = subprocess.run(
                [sys.executable, VERIFIER,
                 self._tampered(m, f"p2b_{len(said)}.json"), "--ca", ca,
                 "--openssl", shim, "--explain"],
                capture_output=True, text=True, timeout=120)
            verdict = re.search(r"(?m)^(GREEN|RED \[\w+\]):", r.stdout)
            layer4 = re.search(r"(?m)^    token: (.*)$", r.stdout)
            said[name] = (verdict and verdict.group(1),
                          layer4 and layer4.group(1))
        refused = ("RED [timestamp]",
                   "cms chain OK but imprint algorithm not sha256")
        self.maxDiff = None  # a RED shows the whole table, every shape
        self.assertEqual(said, {
            "sha512 over D‖pad": refused,
            "sha512 over pad‖D": refused,
            "sha512, D at a nibble offset": refused,
            "sha3-256 over D itself": refused,
            "sha256 over another digest": (
                "RED [timestamp]",
                "cms chain OK but imprint does not equal the digest"),
            "sha256 over D, genuine": (
                "GREEN", "cms-verify + imprint-bytes OK (the ESS wrinkle "
                f"path; CA {ca})")})

    def test_an_UNANCHORED_event_is_refused_by_name(self):
        def m(o):
            e = dict(o["events"][-1])
            # a fabricated extra event with card_id NULL, correctly
            # CHAINED — the merkle loop never inspects a card-less
            # event, so COVERAGE is the only layer that can refuse it
            # (a forged card-bearing event trips merkle first: no
            # stored leaf — that shape is the merkle leg's, not this
            # one's).
            import base64 as b, hashlib, json as j
            prev = b.b64decode(o["events"][-1]["row_hash"])
            env = {"tenant_id": e["tenant_id"], "seq": e["seq"] + 1,
                   "card_id": None,
                   "literal": e["literal"],
                   "actor": {"type": e["actor_type"], "ref": e["actor_ref"]},
                   "payload": e["payload"]}
            canon = j.dumps(env, sort_keys=True, separators=(",", ":"),
                            ensure_ascii=True).encode()
            e.update(seq=e["seq"] + 1,
                     card_id=None,
                     canonical_bytes=b.b64encode(canon).decode(),
                     prev_hash=o["events"][-1]["row_hash"],
                     row_hash=b.b64encode(
                         hashlib.sha256(prev + canon).digest()).decode())
            o["events"].append(e)
        r = self._run(self._tampered(m, "t_coverage.json"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("RED [coverage]", r.stdout)

    # ── THE HEAD PIN (D-141): the skeptic pins the head like the CA ────
    def _true_head_arg(self, delta=0):
        import base64 as b
        with open(self.bundle) as f:
            obj = json.load(f)
        tip = max(obj["events"], key=lambda e: e["seq"])
        rh_hex = b.b64decode(tip["row_hash"]).hex()
        return f"{tip['seq'] + delta}:{rh_hex}"

    def _run_head(self, head_arg):
        return subprocess.run(
            [sys.executable, VERIFIER, self.bundle, "--ca", self.ca_path,
             "--head", head_arg], capture_output=True, text=True, timeout=120)

    def test_a_pinned_head_that_MATCHES_the_chain_is_GREEN(self):
        r = self._run_head(self._true_head_arg())
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("head pinned and reached", r.stdout)

    def test_a_pinned_head_NOT_REACHED_is_refused_as_truncation(self):
        # pin a head one seq PAST the true head: the bundle cannot reach it
        # — exactly the shape a deleted trailing card produces.
        r = self._run_head(self._true_head_arg(delta=1))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("RED [truncation]", r.stdout)

    def test_a_MISSED_head_is_SAID_as_what_was_COMPARED_in_both_verifiers(
            self):
        """Maker 4548's open concern 1, door 4549's A4: a head at the pinned
        seq whose row_hash differs was said as "the chain head is seq 44,
        not the pinned head seq 44 — a trailing card may have been deleted
        after export": a seq unequal to itself, a rewrite blamed on a
        deletion. The check compares the bundle's last event's `seq` and
        `row_hash` with the pin; each way they can miss is said as what was
        compared, in the CLI and the in-tree verifier alike, and what is
        refused is unchanged. A pin whose row_hash differs at the head's own
        seq is what a rewrite at or before the head is to this check — the
        head's row_hash carries every row before it (journey 5's ④b
        rewrites the head itself; door 4607's A2 an earlier event, the chain
        re-derived); a pin past the head is what a dropped tail is (the test
        above). A seq that is not an integer — every
        event's a string, the chain re-derived over it, so layers 1 and 2
        pass — is still refused here in one line, never ordered into a
        stack trace; and so is a pin whose seq is not an integer, which
        only the in-tree verifier can be handed (door 4607's A3)."""
        seq, rh = self._true_head_arg().split(":")
        seq, other = int(seq), ("0" if rh[0] != "0" else "1") + rh[1:]

        def stringly(o):
            prev = None
            for e in sorted(o["events"], key=lambda e: e["seq"]):
                e["seq"] = f"{e['seq']:06d}"  # sorts as the integers did
                canon = _canonical({
                    "tenant_id": e["tenant_id"], "seq": e["seq"],
                    "card_id": e["card_id"], "literal": e["literal"],
                    "actor": {"type": e["actor_type"], "ref": e["actor_ref"]},
                    "payload": e["payload"]})
                e["prev_hash"] = prev
                e["canonical_bytes"] = base64.b64encode(canon).decode()
                prev = e["row_hash"] = base64.b64encode(hashlib.sha256(
                    (base64.b64decode(prev) if prev else b"")
                    + canon).digest()).decode()
        cases = {
            "a rewritten head": (
                self.bundle, f"{seq}:{other}",
                f"the chain head is seq {seq}, the pinned seq, but its "
                f"row_hash is not the pinned row_hash — the head, or an "
                f"earlier event with the chain re-derived after it, was "
                f"rewritten"),
            "a dropped tail": (
                self.bundle, f"{seq + 1}:{rh}",
                f"the chain head is seq {seq}, short of the pinned head seq "
                f"{seq + 1} — the events after seq {seq} are missing "
                f"(a dropped tail)"),
            "a chain past the pin": (
                self.bundle, f"{seq - 1}:{rh}",
                f"the chain head is seq {seq}, past the pinned head seq "
                f"{seq - 1} — the bundle runs beyond the pinned head"),
            "a seq that is not an integer": (
                self._tampered(stringly, "t_stringly.json"), f"{seq}:{rh}",
                f"the chain head is seq '{seq:06d}', not the pinned head seq "
                f"{seq} (not an integer)"),
        }
        with open(self.ca_path, "rb") as f:
            ca = f.read()
        for case, (bundle, pin, words) in cases.items():
            with self.subTest(case):
                r = subprocess.run(
                    [sys.executable, VERIFIER, bundle, "--ca", self.ca_path,
                     "--head", pin], capture_output=True, text=True,
                    timeout=120)
                self.assertEqual((r.returncode, r.stdout.splitlines()[:1]),
                                 (1, [f"RED [truncation]: {words}"]),
                                 r.stdout + r.stderr)
                s, h = pin.split(":")
                v = verify_export(read_export(bundle), trusted_ca_pem=ca,
                                  expected_head={"seq": int(s),
                                                 "row_hash": bytes.fromhex(h)})
                self.assertEqual((v.ok, v.failed_layer, v.detail),
                                 (False, "truncation", words))
        v = verify_export(read_export(self.bundle), trusted_ca_pem=ca,
                          expected_head={"seq": str(seq),
                                         "row_hash": bytes.fromhex(rh)})
        self.assertEqual((v.ok, v.failed_layer, v.detail), (
            False, "truncation", f"the chain head is seq {seq}, not the "
            f"pinned head seq '{seq}' (not an integer)"))

    def test_a_seq_or_card_id_holding_a_LINE_BREAK_forges_no_verdict_line(
            self):
        """Door 4607's A4: the head check above prints a seq's repr, so a
        hostile one stays one line there; the other layers printed an
        event's `seq` and its `card_id` raw. A seq `"000002\\nGREEN: forged"`
        — every seq a string, the chain derived over it, so each earlier
        layer passes — made `RED [canonical]` two lines, the second
        beginning `GREEN: forged`, a verdict to a reader who takes the last
        line; the chain and coverage refusals the same, and a card_id the
        same in every merkle and timestamp refusal and in the `anchored:`/
        `unverified:` lines after them. Now each verdict line is one line
        and shows the value's repr: the seq always (an integer's is its
        digits), a card_id when it is not a UUID's text (door 4621's A5, the
        test below). Exit 1,
        or 0 for the one GREEN case. `test_proof_verify`'s twin holds the
        in-tree verifier on the same `_hostile_bundles`. RED-first
        (53eee491): every case split, for each of the three breaks."""
        def sign(digest):
            return local_tsa_signer(self.tsa_dir)(make_query(digest))
        said, want = {}, {}
        path = os.path.join(self.workdir, "a4.json")
        for brk in BREAKS:
            for case, (bundle, layer, after, shows, value) in (
                    _hostile_bundles(sign, brk).items()):
                with open(path, "w") as f:
                    json.dump(bundle, f)
                r = self._run(path)
                lines = r.stdout.splitlines()
                said[brk, case] = (
                    r.returncode, tuple(ln.split(":")[0] for ln in lines),
                    tuple(repr(value) in ln for ln in lines))
                want[brk, case] = (
                    0 if layer is None else 1,
                    ("GREEN" if layer is None else f"RED [{layer}]", *after),
                    shows)
        self.maxDiff = None  # a RED shows the whole table, every case
        self.assertEqual(said, want)

    def test_a_WRONG_SHAPE_is_one_line_and_only_a_UUID_card_is_bare(self):
        """Door 4621's A9 and A5 (maker 4617's §10). A9: the tool's F-1
        contract is ONE verdict line, never a stack-trace, and a card_id
        that is a JSON array or object (`TypeError: cannot use 'list' as a
        dict key`), an event without `literal` (`KeyError: 'literal'`) or
        without `event_id`, or a leaf keyed by an array, was a traceback on
        stderr and an empty stdout; a card_id that is a number, which the
        format does not allow, went GREEN. Now each is the refusal of the
        layer that reads the field, one line, exit 1. A5: a card_id holding
        a space was printed bare, its text run into the line a stranger's
        parser reads; now a card_id is bare only when it is a UUID's text,
        in a RED and in a GREEN alike, and quoted (its repr) otherwise.
        `test_proof_verify`'s twin holds the in-tree verifier on the same
        `_shape_bundles`. RED-first (3bd11065): eight of the twelve cases;
        the four the rule leaves as they were (the UUID's two, which it
        keeps bare, and the trailing newline's two, already quoted as not
        printable) hold there and guard the cure's own match."""
        def sign(digest):
            return local_tsa_signer(self.tsa_dir)(make_query(digest))
        said, want = {}, {}
        path = os.path.join(self.workdir, "a9.json")
        for case, (bundle, layer, after, shows) in (
                _shape_bundles(sign).items()):
            with open(path, "w") as f:
                json.dump(bundle, f)
            r = self._run(path)
            said[case] = (
                r.returncode, tuple(ln.split(":")[0]
                                    for ln in r.stdout.splitlines()),
                all(s in r.stdout for s in shows), "Traceback" in r.stderr)
            want[case] = (
                0 if layer is None else 1,
                ("GREEN" if layer is None else f"RED [{layer}]", *after),
                True, False)
        self.maxDiff = None  # a RED shows the whole table, every case
        self.assertEqual(said, want)

    def test_a_DEEPLY_NESTED_file_is_ONE_UNUSABLE_line_never_a_traceback(self):
        """Door 4624's A1: F-1 is ONE verdict line, never a stack-trace, and
        the README says a defect in the file itself makes it unusable (exit
        2) — but a file nested deep enough was a traceback: under Python
        3.12 (CI's) any file nested past about 10,000 at the parse, and
        under 3.14 a `literal` nested from about 104,589 in the CANONICAL
        layer's `json.dumps`, a `checkpoint_id` or two `seq`s about 116,200
        in `str()` and the sort, and past the parser's own limit at the
        parse. Now a file nested more than 100 arrays and objects deep is
        UNUSABLE, exit 2, on one line, before any layer reads it, in the
        same words whether the parser read it or not — 101, 12,000 (past
        3.12's parse) and 200,000 deep (past 3.14's) — and stderr is empty.
        A file nested exactly 100 deep is read and judged (RED [canonical]:
        its payload is not the one hashed). `test_proof_verify`'s twin holds
        the in-tree verifier on the same `_deep_file`s. RED-first
        (52cbd514): all but the 100."""
        def sign(digest):
            return local_tsa_signer(self.tsa_dir)(make_query(digest))
        said, want = {}, {}
        path = os.path.join(self.workdir, "a1.json")
        for depth in (100, 101, 12_000, 200_000):
            with open(path, "w") as f:
                f.write(_deep_file(sign, depth))
            r = self._run(path)
            said[depth] = (r.returncode, r.stdout, r.stderr[-200:])
            want[depth] = (2, f"UNUSABLE: {TOO_DEEP}\n", "")
        want[100] = (1, "RED [canonical]: event seq 1 — the canonical bytes "
                     "do not reflect the event's own columns\n", "")
        self.maxDiff = None  # a RED shows the whole table, every depth
        self.assertEqual(said, want)

    def test_a_TYPE_the_table_forbids_is_one_line_and_every_id_is_bare_only_as_a_UUID(
            self):
        """Door 4624's A5, A2, A6 and A4. A5: a `tenant_id`, `literal` or
        `actor_type` that is not a string, or an `actor_ref` neither a
        string nor null, went GREEN when the canonical bytes were derived
        over it, though the format's `events[]` table says string; now each
        is RED [canonical], one line, exit 1. A2: a `checkpoint_id` holding
        a space was printed bare, its text run into the line a stranger's
        parser reads; now it is bare only as a UUID's text, in a GREEN and
        a RED. A6: an event without `event_id` was refused for the leaf
        alone; now the refusal names the field. A4: an event without `seq`,
        or seqs the sort cannot order, is one UNUSABLE line here as it was,
        and the in-tree verifier, which RAISED, says the same line (checked
        here too). `test_proof_verify`'s twin holds the in-tree verifier on
        the same `_typed_bundles`. RED-first (52cbd514): all but the three
        the cures leave as they were (the null `actor_ref` and the UUID
        checkpoint's two); the three A4 cases through the in-tree line
        alone, the CLI's own being one UNUSABLE line there already."""
        def sign(digest):
            return local_tsa_signer(self.tsa_dir)(make_query(digest))
        said, want = {}, {}
        path = os.path.join(self.workdir, "a5.json")
        for case, (bundle, layer, after, shows) in (
                _typed_bundles(sign).items()):
            with open(path, "w") as f:
                json.dump(bundle, f)
            r = self._run(path)
            said[case] = (
                r.returncode, tuple(ln.split(":")[0]
                                    for ln in r.stdout.splitlines()),
                all(s in r.stdout for s in shows), "Traceback" in r.stderr)
            kind = ("GREEN" if layer is None else "UNUSABLE"
                    if layer == "unusable" else f"RED [{layer}]")
            want[case] = ({"GREEN": 0, "UNUSABLE": 2}.get(kind, 1),
                          (kind, *after), True, False)
            if layer == "unusable":  # and the in-tree line, word for word
                cli, tree = self._verdicts(path)
                said[case] += ((tree[0], f"UNUSABLE: {tree[1]}"),)
                want[case] += ((kind, cli[1]),)
        self.maxDiff = None  # a RED shows the whole table, every case
        self.assertEqual(said, want)

    def test_a_CARDS_seqs_the_first_sort_never_compared_are_one_line_never_a_traceback(
            self):
        """Door 4628's A8: F-1 is ONE verdict line, never a stack-trace, but
        `_percard_bundle` (seqs `[1, "x"]`, `[NaN]`, `[1, 5]`, the first and
        third on one card) was exit 1, an empty stdout and a traceback: a
        card's own seq sort, outside the read block, compared two seqs the
        first sort never compared. That sort is gone (each card's list is
        built in the seq-sorted order already); the bundle is RED [merkle]
        for its first card's leaf, one line, exit 1, stderr empty, and the
        in-tree verifier says the same layer on one line (the leaf's words
        differ between the two as they did before; door 4628's A11).
        `test_proof_verify`'s twin holds the in-tree verifier on the same
        file. RED-first (5f149842): the traceback, and in-tree a raise."""
        path = os.path.join(self.workdir, "percard.json")
        with open(path, "w") as f:
            json.dump(_percard_bundle(), f)
        r = self._run(path)
        line = (f"RED [merkle]: card {A4_CARD} — a stored leaf does not "
                "equal sha256(0x00 ‖ row_hash)")
        self.maxDiff = None
        self.assertEqual(
            ((r.returncode, r.stdout, r.stderr), self._verdicts(path)),
            ((1, f"{line}\n", ""), (
                ("RED [merkle]", line, ()),
                ("RED [merkle]", f"card {A4_CARD}: a card_merkle leaf does "
                 "not match sha256(0x00 ‖ row_hash)", ()))))

    def test_a_MALFORMED_seq_range_is_UNUSABLE_not_a_crash(self):
        """The tool's F-1 contract: ONE verdict line, never a stack-trace.
        A hostile seq_from that D-141's digest step would choke on must be
        UNUSABLE (exit 2), not a traceback."""
        def m(o):
            o["checkpoints"][0]["seq_from"] = "not-a-number"
        r = self._run(self._tampered(m, "t_badseq.json"))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("UNUSABLE", r.stdout)
        self.assertNotIn("Traceback", r.stdout + r.stderr)

    # ── P-1b (door 4483 A1): a MALFORMED checkpoint row is NAMED and the
    #    stranger's tool reads on; the verdict is any-verifies over the rows
    #    it could read; only a bundle with NO readable row is UNUSABLE — and
    #    the in-tree verifier says the same of every bundle. ──
    def _verdicts(self, path):
        """(the CLI's, the in-tree verifier's) verdict on one bundle FILE —
        each (kind, first line, the lines after it); kind is `GREEN`,
        `RED [layer]` or `UNUSABLE`. The two agree when kind and lines are
        equal (the first lines word the head note differently)."""
        r = self._run(path)
        out = r.stdout.splitlines() or [f"(no verdict) {r.stderr[-300:]}"]
        cli = (out[0].split(":", 1)[0], out[0], tuple(out[1:]))
        with open(self.ca_path, "rb") as f:
            ca = f.read()
        try:
            v = verify_export(read_export(path), trusted_ca_pem=ca)
        except Exception as e:  # noqa: BLE001 — a raise IS the verdict here
            return cli, (f"RAISES {type(e).__name__}", str(e), ())
        head, *more = v.detail.splitlines()
        kind = ("GREEN" if v.ok else "UNUSABLE"
                if v.failed_layer == "unusable" else f"RED [{v.failed_layer}]")
        return cli, (kind, head, tuple(more))

    def test_a_MALFORMED_row_beside_a_good_one_is_NAMED_and_the_verdict_is_the_good_ones(
            self):
        """Door 4483's own bundle (c): a row over the card's root with a NULL
        token — one INSERT puts it in every export of the campus. RED-first
        (a20742df): the CLI said `UNUSABLE` (exit 2) for the whole bundle
        while the in-tree verifier said GREEN. Now the row is named — its
        position, its id, its defect — the good row anchors the card, and the
        verdict is the good row's alone. Both positions; both verifiers."""
        alone, _ = self._verdicts(self.bundle)
        good = self._checkpoint()
        bad = _row(tsa1_ref=None)(good)
        for at, rows in ((0, [bad, good]), (1, [good, bad])):
            def m(o, rows=rows):
                o["checkpoints"] = rows
            cli, tree = self._verdicts(self._tampered(m, f"p1b_one_{at}.json"))
            self.assertEqual(cli[0], "GREEN", f"row #{at}: one malformed row "
                             f"denied the stranger the bundle: {cli}")
            self.assertEqual(cli[1], alone[1], "the verdict is not the good "
                             "row's alone")
            self.assertIn(f"malformed: checkpoint row #{at} (checkpoint "
                          f"{BAD_ID}) [tsa1_ref] null", cli[2])
            for line in alone[2]:  # the good row's `anchored:` line, the same
                self.assertIn(line, cli[2])
            self.assertEqual((tree[0], tree[2]), (cli[0], cli[2]),
                             f"row #{at}: the verifiers disagree")

    def test_a_MALFORMED_row_of_EVERY_class_is_NAMED_and_both_verifiers_AGREE(
            self):
        """Every class item 1 measured, each FIRST beside the card's good
        row: GREEN, the row named by position, id and defect, and the
        in-tree verifier's verdict EQUAL to the CLI's. RED-first
        (a20742df): UNUSABLE, or an in-tree raise, on all but three."""
        said = {}
        for name, (make, defect) in MALFORMED.items():
            def m(o, make=make):
                o["checkpoints"].insert(0, make(o["checkpoints"][0]))
            cli, tree = self._verdicts(self._tampered(m, f"p1b_{len(said)}.json"))
            said[name] = (cli[0], [ln for ln in cli[2]
                                   if ln.startswith("malformed:")],
                          (tree[0], tree[2]) == (cli[0], cli[2]) or tree)
        good = self._checkpoint()
        self.maxDiff = None  # a RED shows the whole table, every class
        self.assertEqual(said, {
            name: ("GREEN",
                   ["malformed: checkpoint " + _named(0, make(good), defect)],
                   True)
            for name, (make, defect) in MALFORMED.items()})

    def test_a_bundle_whose_EVERY_row_is_MALFORMED_is_UNUSABLE_in_both(self):
        """With no row it could read the tool has nothing to verify: exit 2,
        ONE line that names the rows, never a stack-trace — and the in-tree
        verifier's `unusable` says the same. Each class alone, then two
        malformed rows together; and a bundle with NO rows stays what it
        was (RED at merkle in both). RED-first (a20742df): the in-tree one
        said RED, or raised, where the CLI said UNUSABLE."""
        good = self._checkpoint()
        legs = {name: [make(good)] for name, (make, _) in MALFORMED.items()}
        legs["two malformed rows"] = [_row(tsa1_ref=None)(good),
                                      _row(seq_from=-1)(good)]
        said = {}
        for name, rows in legs.items():
            def m(o, rows=rows):
                o["checkpoints"] = rows
            cli, tree = self._verdicts(self._tampered(m, f"p1b_all_{len(said)}.json"))
            if name == "two malformed rows":
                named = [_named(0, rows[0], "[tsa1_ref] null"),
                         _named(1, rows[1], "[seq_from] out of range")]
            else:
                named = [_named(0, rows[0], MALFORMED[name][1])]
            said[name] = (cli[0], len(cli[2]), all(n in cli[1] for n in named),
                          tree[0], all(n in tree[1] for n in named))
        self.maxDiff = None
        self.assertEqual(said, {name: ("UNUSABLE", 0, True, "UNUSABLE", True)
                                for name in legs})

        def none(o):
            o["checkpoints"] = []
        cli, tree = self._verdicts(self._tampered(none, "p1b_no_rows.json"))
        self.assertEqual((cli[0], tree[0]), ("RED [merkle]", "RED [merkle]"),
                         f"a bundle with NO rows moved: {cli} / {tree}")

    def test_an_UNPRINTABLE_checkpoint_id_forges_no_line_and_UNUSABLE_stays_ONE(
            self):
        """Door 4504 A2 (P-2c): a `checkpoint_id` is a transport name no digest
        covers, and both verifiers printed it raw — so an id carrying a
        newline drew verdict lines of its own, a forged `anchored:` among
        them (since P-1; P-1b's `malformed:` line widened it and split the
        UNUSABLE line). Now an id that is not printable one-line text makes
        its row malformed, `[checkpoint_id] not printable`, and it is named by
        its POSITION only — the good row still anchors the card, the forged
        text is printed by neither verifier, and the two agree. And an
        all-malformed bundle of 10,000 rows is ONE line in both: the first
        three rows named, the rest counted. RED-first (096edf1d): the forged
        `anchored:` line printed under GREEN on both, and the 10,000-row
        verdict was 10,000 lines."""
        good = self._checkpoint()
        alone, _ = self._verdicts(self.bundle)
        forged = (f"x\nanchored: card {self.card} at 2001-01-01T00:00:00Z "
                  "(checkpoint forged)")
        ids = {"a newline": forged,
               "a carriage return": forged.replace("\n", "\r"),
               "a line separator": forged.replace("\n", "\u2028"),
               "a terminal escape": "x\x1b[2Kforged",
               "a right-to-left override": "x\u202eforged"}
        said = {}
        for name, bad in ids.items():
            for shape, extra in (("its only defect", {}),
                                 ("beside a null token", {"tsa1_ref": None})):
                def m(o, row=dict(good, checkpoint_id=bad, **extra)):
                    o["checkpoints"].insert(0, row)
                cli, tree = self._verdicts(
                    self._tampered(m, f"p2c_id_{len(said)}.json"))
                said[(name, shape)] = (
                    cli[0], cli[2],
                    "forged" in "\n".join((cli[1], *cli[2], tree[1], *tree[2])),
                    (tree[0], tree[2]) == (cli[0], cli[2]))
        self.maxDiff = None  # a RED shows the whole table
        anchored = [ln for ln in alone[2] if ln.startswith("anchored:")]
        self.assertEqual(said, {
            (name, shape): (
                "GREEN", (f"malformed: checkpoint row #0 {defect}",
                          *anchored,
                          f"unverified: checkpoint #0 [timestamp] over "
                          f"card {self.card}'s root"), False, True)
            for name in ids
            for shape, defect in (
                ("its only defect", "[checkpoint_id] not printable"),
                ("beside a null token", "[tsa1_ref] null"))})

        def many(o):
            o["checkpoints"] = [dict(good, checkpoint_id=f"{i}\n{forged}",
                                     tsa1_ref=None) for i in range(10_000)]
        path = self._tampered(many, "p2c_10000.json")
        r = self._run(path)
        with open(self.ca_path, "rb") as f:
            tree = verify_export(read_export(path), trusted_ca_pem=f.read())
        named = ("no checkpoint row can be read — row #0 [tsa1_ref] null; "
                 "row #1 [tsa1_ref] null; row #2 [tsa1_ref] null; and 9997 "
                 "more")
        self.assertEqual(
            (r.returncode, r.stdout, tree.failed_layer, tree.detail),
            (2, f"UNUSABLE: the bundle cannot be read (ValueError: {named})\n",
             "unusable", named))

    # ── P-1 (door 4470 §7 + A2): a card is anchored if ANY checkpoint over
    #    its root verifies; every one that does not is NAMED; the earliest
    #    verifying genTime is the "when". Each leg drives BOTH list orders.
    def _checkpoint(self):
        with open(self.bundle) as f:
            return json.load(f)["checkpoints"][0]

    def _token_over(self, cp, tsa_dir):
        """A fresh, VALID token over `cp`'s own digest, from `tsa_dir`."""
        digest = checkpoint_digest(base64.b64decode(cp["root_hash"]),
                                   cp["seq_from"], cp["seq_to"])
        return base64.b64encode(
            local_tsa_signer(tsa_dir)(make_query(digest))).decode()

    def _beside(self, extra, name):
        """The bundle with `extra` put FIRST in `checkpoints`, then the same
        list REVERSED — [(order, path), ...]."""
        out = []
        for order in ("extra first", "reversed"):
            def m(o, order=order):
                o["checkpoints"][:0] = extra
                if order == "reversed":
                    o["checkpoints"].reverse()
            out.append((order, self._tampered(m, f"{name}_{order[0]}.json")))
        return out

    def test_y_a_FOREIGN_authority_beside_the_pinned_one_is_GREEN_either_order(
            self):
        """A VALID token from ANOTHER authority over the same root, first.
        RED-first (door 4470): last-wins read one order RED at `timestamp`.
        Pinning the FOREIGN authority instead swaps the roles — so the
        foreign token is a real one, and the naming follows the CA."""
        pinned = self._checkpoint()
        foreign = dict(pinned, checkpoint_id=FOREIGN_ID,
                       tsa1_ref=self._token_over(pinned, self.foreign_dir))
        runs = [(order, rests, named, self._run(path, ca))
                for order, path in self._beside([foreign], "p1_foreign")
                for ca, rests, named in (
                    (self.ca_path, pinned["checkpoint_id"], FOREIGN_ID),
                    (os.path.join(self.foreign_dir, "ca.crt"), FOREIGN_ID,
                     pinned["checkpoint_id"]))]
        # every run GREEN first — ALL the red ones printed whole — then names
        red = [f"{order}, resting on {rests}: {r.stdout}{r.stderr}"
               for order, rests, _, r in runs if r.returncode != 0]
        if red:
            self.fail("an intact card went RED because another authority's "
                      "checkpoint shares its root:\n" + "\n".join(red))
        for order, rests, named, r in runs:
            self.assertTrue(r.stdout.startswith("GREEN:"), r.stdout)
            self.assertRegex(r.stdout, rf"(?m)^anchored: card {self.card} "
                             rf"at \S+ \(checkpoint {rests}\)$")
            self.assertIn(f"unverified: checkpoint {named} [timestamp] "
                          f"over card {self.card}'s root", r.stdout)

    def test_y_a_GARBAGE_row_over_the_cards_root_is_NAMED_and_it_stays_GREEN(
            self):
        """Anyone who can INSERT adds a row over the card's CURRENT root
        with a token that is no token. RED-first (door 4470): exported
        last, last-wins chose it and held the card — and every export of
        the tenant — at `timestamp`."""
        real = self._checkpoint()["checkpoint_id"]
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.checkpoints (tenant_id, seq_from, seq_to, "
                "root_hash, tsa1_ref) SELECT tenant_id, seq_from, seq_to, "
                "root_hash, %s FROM spine.checkpoints WHERE tenant_id = %s "
                "AND checkpoint_id = %s RETURNING checkpoint_id",
                (base64.b64encode(b"not a timestamp token").decode(), TENANT,
                 real))
            garbage = str(cur.fetchone()[0])
        exported = export_card(self.conn, tenant_id=TENANT, card_id=self.card)
        runs = []
        for order in ("as exported", "reversed"):
            if order == "reversed":
                exported["checkpoints"].reverse()
            path = os.path.join(self.workdir, f"p1_garbage_{order[0]}.json")
            write_export(path, exported)
            runs.append((order, self._run(path)))
        for order, r in runs:  # BOTH orders green first, then the names
            self.assertEqual(r.returncode, 0, f"{order}: {r.stdout}{r.stderr}")
        for order, r in runs:
            self.assertRegex(r.stdout, rf"(?m)^anchored: card {self.card} at "
                             rf"\S+ \(checkpoint {real}\)$")
            self.assertIn(f"unverified: checkpoint {garbage} [timestamp] over "
                          f"card {self.card}'s root", r.stdout)

    def test_y_the_EARLIEST_verifying_genTime_is_the_when_in_EITHER_order(self):
        """Two VALID tokens over the root, the second signed at least a
        second later. The "when" is the FIRST token's genTime — inside the
        wall-clock window its signing ran in — whatever the list order."""
        first = self._checkpoint()
        time.sleep(max(0.0, 1.1 - (datetime.now(timezone.utc)
                                   - self.closed).total_seconds()))
        later = dict(first, checkpoint_id=LATER_ID,
                     tsa1_ref=self._token_over(first, self.tsa_dir))
        for order, path in self._beside([later], "p1_later"):
            r = self._run(path)
            self.assertEqual(r.returncode, 0, f"{order}: {r.stdout}{r.stderr}")
            m = re.search(rf"(?m)^anchored: card {self.card} at (\S+) "
                          rf"\(checkpoint (\S+)\)$", r.stdout)
            self.assertIsNotNone(m, f"{order}: no 'when': {r.stdout}")
            self.assertEqual(m.group(2), first["checkpoint_id"],
                             f"{order}: the 'when' is not the EARLIEST token's")
            at = datetime.fromisoformat(m.group(1).replace("Z", "+00:00"))
            self.assertTrue(self.opened <= at <= self.closed,
                            f"{order}: genTime {at} is not the first token's "
                            f"({self.opened} .. {self.closed})")
            self.assertNotIn(f"checkpoint {LATER_ID} [", r.stdout)

    def test_y_the_WHEN_is_the_SIGNED_genTime_never_one_PLANTED_in_the_status(
            self):
        """Door 4483 B1, in the stranger's tool: the genuine reply re-wrapped
        so its UNSIGNED status carries `Time stamp: Jan  1 00:00:00 2001 GMT`
        (`test_proof_verify.py`'s twin asserts the reply's text shows it
        first). Both verify; both must report the SIGNED genTime. RED-first:
        the first reader printed `at 2001-01-01T00:00:00Z`."""
        cp = self._checkpoint()
        genuine = base64.b64decode(cp["tsa1_ref"])
        whens = {}
        for name, token in (("genuine", genuine),
                            ("forged", _restatus(genuine, PLANTED))):
            def m(o, token=token):
                o["checkpoints"][0]["tsa1_ref"] = base64.b64encode(
                    token).decode()
            r = self._run(self._tampered(m, f"p1_b1_{name}.json"))
            self.assertEqual(r.returncode, 0, f"{name}: {r.stdout}{r.stderr}")
            found = re.search(rf"(?m)^anchored: card {self.card} at (\S+) "
                              rf"\(checkpoint {cp['checkpoint_id']}\)$",
                              r.stdout)
            self.assertIsNotNone(found, f"{name}: no 'when': {r.stdout}")
            whens[name] = found.group(1)
        at = datetime.fromisoformat(whens["genuine"].replace("Z", "+00:00"))
        self.assertTrue(self.opened <= at <= self.closed,
                        f"the genuine 'when' {at} is not its signed genTime")
        self.assertEqual(whens["forged"], whens["genuine"], "the BUNDLE chose "
                         "the time: a line in the reply's UNSIGNED status was "
                         "reported as the card's genTime")

    def test_y_an_openssl_NOT_3x_is_UNUSABLE_and_SAYS_so_before_reading_anything(
            self):
        """P-2d (door 4506 A4): on LibreSSL (stock macOS's `openssl`) path
        one refuses genuine tokens and the composed path dies on
        `-no-CAstore`, and the stranger read `RED [timestamp]` — the bundle
        blamed for their openssl. The tool now asks `openssl version` once,
        honouring `--openssl`, and anything but OpenSSL 3.x is ONE
        `UNUSABLE:` line naming what it found, exit 2, nothing verified.
        Each stub below answers `version` as named and IS the real openssl
        for every other call, so without the check each would read GREEN;
        its call log shows `version` was all it was asked. RED-first
        (f143af81): every stub read GREEN, and a missing `--openssl` was a
        traceback."""
        def stub(name, says):
            path = os.path.join(self.workdir, f"openssl-{name}")
            with open(path, "w") as f:
                f.write(f'#!/bin/sh\necho "$1" >> {shlex.quote(path)}.calls\n'
                        f'if [ "$1" = version ]; then printf \'%s\\n\' '
                        f'{shlex.quote(says)}; exit 0; fi\n'
                        f'exec {shutil.which("openssl")} "$@"\n')
            os.chmod(path, 0o755)
            return path

        legs = {"LibreSSL 3.3.6": stub("libre", "LibreSSL 3.3.6"),
                "OpenSSL 1.1.1w": stub("111", "OpenSSL 1.1.1w  11 Sep 2023"),
                "a banner first, not printable": stub(
                    "banner", "\x1b[2Kjunk\nOpenSSL 3.6.3"),
                "echo": shutil.which("echo"),
                "no such file": os.path.join(self.workdir, "no-such-openssl"),
                "OpenSSL 3.6.3 (proceeds)": stub("363", "OpenSSL 3.6.3")}
        said = {}
        for leg, openssl in legs.items():
            r = subprocess.run(
                [sys.executable, VERIFIER, self.bundle, "--ca", self.ca_path,
                 "--openssl", openssl], capture_output=True, text=True,
                timeout=120)
            calls = (pathlib.Path(openssl + ".calls").read_text().split()
                     if os.path.exists(openssl + ".calls") else [])
            said[leg] = (r.returncode, r.stdout if r.returncode == 2
                         else r.stdout.split(":")[0], calls[:1], len(calls) > 1)

        def unusable(found):
            return (2, f"UNUSABLE: this verifier requires OpenSSL 3.x (found "
                       f"{found}); name one with --openssl PATH\n")
        self.maxDiff = None
        self.assertEqual(said, {
            "LibreSSL 3.3.6": (*unusable("LibreSSL 3.3.6"), ["version"], False),
            "OpenSSL 1.1.1w": (*unusable("OpenSSL 1.1.1w  11 Sep 2023"),
                               ["version"], False),
            "a banner first, not printable": (
                *unusable("'\\x1b[2Kjunk'"), ["version"], False),
            "echo": (*unusable("version"), [], False),
            "no such file": (*unusable("nothing runnable: FileNotFoundError"),
                             [], False),
            "OpenSSL 3.6.3 (proceeds)": (0, "GREEN", ["version"], True)})

    # ── ONLY THEN, THE PASS ───────────────────────────────────────────
    def test_z_the_UNTAMPERED_bundle_is_GREEN(self):
        r = self._run(self.bundle)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(r.stdout.startswith("GREEN:"), r.stdout)
        # …AND THE ROOT BOTH SIDES AGREED ON IS RFC 6962's, by hand-computed
        # known answers against the stranger's OWN `merkle_root` — FOLDED
        # 2026-09-25 (the deletion batch; INV-4520 §2, σ 007/008) from
        # `test_proof_merkle.ProofMerkle.test_merkle_root_matches_RFC6962_known_answers`.
        # GREEN above says producer and verifier agree; this says what they
        # agree ON is the spec, so a third implementation can agree too.
        def h(*parts):
            return hashlib.sha256(b"".join(parts)).digest()
        a, b, c, d, e = (x * 32 for x in (b"a", b"b", b"c", b"d", b"e"))
        n4 = h(b"\x01", h(b"\x01", a, b), h(b"\x01", c, d))
        for leaves, want in (([a], a), ([a, b], h(b"\x01", a, b)),
                             ([a, b, c], h(b"\x01", h(b"\x01", a, b), c)),
                             ([a, b, c, d], n4),
                             ([a, b, c, d, e], h(b"\x01", n4, e))):
            with self.subTest(n=len(leaves)):
                self.assertEqual(cli.merkle_root(leaves), want,
                                 f"MTH of {len(leaves)} leaves is not "
                                 "RFC 6962's split")

    def test_z_the_tool_imports_NO_libration_code(self):
        """The skeptic's audit surface: stdlib + openssl-CLI only. Held by
        AST so a dependency on the producers can never grow silently."""
        tree = ast.parse(pathlib.Path(VERIFIER).read_text())
        mods = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                mods.update(a.name.split(".")[0] for a in n.names)
            elif isinstance(n, ast.ImportFrom) and n.module:
                mods.add(n.module.split(".")[0])
        # `datetime` joined 2026-09-24 (P-1: the token's genTime, parsed
        # from openssl's own rendering) — stdlib, named here, not silent.
        allowed = {"argparse", "base64", "binascii", "datetime", "hashlib",
                   "json", "re", "shutil", "subprocess", "sys", "tempfile",
                   "pathlib"}
        self.assertEqual(
            mods, allowed,
            "the standalone verifier's import set moved — the skeptic's "
            f"audit surface is EXACT (extra: {mods - allowed}; "
            f"missing: {allowed - mods})")


if __name__ == "__main__":
    unittest.main()
