"""Regression tests for #2570: falsy printable `checkpoint_id` values
(`0`, `""`, `False`, `[]`, `{}`, `0.0`) must not be dropped to array index `#i`
by a truthiness check (`if k`), preserving P-1 list-order invariance and
diagnostic parity across BOTH `packages/spine/proof/verify.py` and
`verifier/verify_libration_export.py`.

Failure modes killed here (all zero-DB, real OpenSSL RFC-3161 TSA tokens,
every case driven through BOTH `packages/spine/proof/verify.py::verify_export`
and `verifier/verify_libration_export.py::verify_export` + CLI parity):
  1. Valid card checkpoint carrying a falsy printable `checkpoint_id`
     (`0`, `""`, `False`, `[]`, `{}`, `0.0`) beside a sibling checkpoint:
     reversing `checkpoints[]` must produce identical verdicts naming
     `(checkpoint <repr(k)>)`, never `#0`/`#1`.
  2. Unverified card checkpoint carrying a falsy printable `checkpoint_id`
     beside a valid sibling: reversing `checkpoints[]` must produce identical
     `unverified: checkpoint <repr(k)> [timestamp] ...` lines, never `#0`/`#1`.
  3. Malformed checkpoint row carrying a falsy printable `checkpoint_id`
     (both readable `root_hash` and `root_hash=None`, and all-malformed
     `unusable` bundles) must include `(checkpoint <repr(k)>)` in `malformed:`
     and `<repr(k)>` in `unverified:` (matching `checkpoint_id=1`).
  4. Format version 2 full-chain and card-scoped tenant checkpoints carrying
     falsy `checkpoint_id=0` (and `""`, `False`, `[]`, `{}`) must preserve
     list-order invariance in `anchored: tenant chain ... (checkpoint <repr(k)>)`
     and `SCOPED proof, as of tenant checkpoint <repr(k)>`.
  5. Controls: omitted `checkpoint_id`, `checkpoint_id=None`, and unprintable
     `checkpoint_id` (`"bad\\nid"`, `"bad\\rid"`, `"\\x1b[2K"`) still omit
     `(checkpoint ...)` in `malformed:` and fall back to `#i`; UUID stays bare;
     non-UUID truthy values stay `repr(k)`.
"""
from __future__ import annotations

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

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.spine.proof.export import (  # noqa: E402
    _tenant_path, read_export, write_export)
from packages.spine.proof.verify import verify_export  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_digest, local_tsa_signer, make_query, tenant_root)
from packages.spine.store.merkle import leaf_hash, merkle_root  # noqa: E402
from verifier import verify_libration_export as standalone  # noqa: E402

VERIFIER_CLI = str(ROOT / "verifier" / "verify_libration_export.py")

# Fictional campus, card, and checkpoint UUIDs reserved for #2570 tests.
T_2570 = "00000000-0000-4000-8000-00000025700a"
CARD_A = "00000000-0000-4000-8000-0000002570a1"
UUID_CP = "00000000-0000-4000-8000-0000002570c1"

# Every JSON-representable falsy value whose str(k).isprintable() is True.
FALSY_IDS = (0, "", False, [], {}, 0.0)


def _make_tsa(workdir: str, cn_suffix: str, days: int = 2) -> None:
    def run(*args: str) -> None:
        subprocess.run(["openssl", *args], check=True, capture_output=True,
                       cwd=workdir, timeout=30)

    run("req", "-x509", "-newkey", "rsa:2048", "-keyout", "ca.key",
        "-out", "ca.crt", "-days", str(days), "-nodes", "-subj",
        f"/CN=Libration 2570 Test CA {cn_suffix}")
    run("req", "-newkey", "rsa:2048", "-keyout", "tsa.key",
        "-out", "tsa.csr", "-nodes", "-subj",
        f"/CN=Libration 2570 Test TSA {cn_suffix}")
    with open(os.path.join(workdir, "ext.cnf"), "w", encoding="utf-8") as f:
        f.write("[ext]\nextendedKeyUsage=critical,timeStamping\n")
    run("x509", "-req", "-in", "tsa.csr", "-CA", "ca.crt", "-CAkey", "ca.key",
        "-CAcreateserial", "-out", "tsa.crt", "-days", str(days),
        "-extfile", "ext.cnf", "-extensions", "ext")
    with open(os.path.join(workdir, "tsa.cnf"), "w", encoding="utf-8") as f:
        f.write("[tsa]\nserial=./serial\ncrypto_device=builtin\n"
                "signer_cert=./tsa.crt\ncerts=./ca.crt\nsigner_key=./tsa.key\n"
                "signer_digest=sha256\ndefault_policy=1.2.3.4.1\n"
                "digests=sha256\naccuracy=secs:1\nclock_precision_digits=0\n"
                "ordering=yes\ntsa_name=yes\ness_cert_id_chain=no\n")
    with open(os.path.join(workdir, "serial"), "w", encoding="utf-8") as f:
        f.write("01\n")


def _canon(envelope: dict) -> bytes:
    return json.dumps(envelope, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True).encode()


def _build_chain(tenant: str, rows: list[tuple[int, str | None]]) -> list[dict]:
    events: list[dict] = []
    prev: bytes | None = None
    for seq, card_id in rows:
        payload = ({"notice_id": f"n-2570-{seq}"} if card_id else
                   {"page_id": f"p-2570-{seq}", "scope": "system"})
        literal = "notice.approved" if card_id else "page.sent"
        canon = _canon({
            "tenant_id": tenant,
            "seq": seq,
            "card_id": card_id,
            "literal": literal,
            "actor": {"type": "system_job", "ref": "paging.sweep"},
            "payload": payload,
        })
        row_hash = hashlib.sha256((prev or b"") + canon).digest()
        events.append({
            "event_id": f"ev-2570-{seq}",
            "tenant_id": tenant,
            "seq": seq,
            "card_id": card_id,
            "literal": literal,
            "actor_type": "system_job",
            "actor_ref": "paging.sweep",
            "payload": payload,
            "canonical_bytes": canon,
            "prev_hash": prev,
            "row_hash": row_hash,
        })
        prev = row_hash
    return events


def _sign_cp(sign, root: bytes, seq_from: int, seq_to: int, cp_id=...) -> dict:
    token = sign(make_query(checkpoint_digest(root, seq_from, seq_to)))
    cp = {
        "root_hash": root,
        "tsa1_ref": base64.b64encode(token).decode("ascii"),
        "seq_from": seq_from,
        "seq_to": seq_to,
    }
    if cp_id is not ...:
        cp["checkpoint_id"] = cp_id
    return cp


def _write_bundle_json(bundle: dict, path: str) -> None:
    out = copy.deepcopy(bundle)
    for e in out["events"]:
        for key in ("canonical_bytes", "prev_hash", "row_hash"):
            if e[key] is not None:
                e[key] = base64.b64encode(e[key]).decode("ascii")
    for m in out["card_merkle"]:
        m["leaf_hash"] = base64.b64encode(m["leaf_hash"]).decode("ascii")
    for cp in out["checkpoints"]:
        if isinstance(cp, dict) and isinstance(cp.get("root_hash"), bytes):
            cp["root_hash"] = base64.b64encode(cp["root_hash"]).decode("ascii")
    write_export(path, out)


def _layer_from_verdict(verdict: str) -> str | None:
    first = verdict.partition("\n")[0]
    if first.startswith("GREEN"):
        return None
    if first.startswith("UNUSABLE"):
        return "unusable"
    return first.split("[", 1)[1].split("]", 1)[0]


class TestFalsyCheckpointId2570(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.workdir = tempfile.mkdtemp(prefix="libration-2570-")
        cls.trusted_dir = os.path.join(cls.workdir, "trusted")
        cls.foreign_dir = os.path.join(cls.workdir, "foreign")
        os.makedirs(cls.trusted_dir)
        os.makedirs(cls.foreign_dir)
        _make_tsa(cls.trusted_dir, "Trusted")
        _make_tsa(cls.foreign_dir, "Foreign")
        cls.ca_path = os.path.join(cls.trusted_dir, "ca.crt")
        with open(cls.ca_path, "rb") as f:
            cls.ca_pem = f.read()
        cls.sign = staticmethod(local_tsa_signer(cls.trusted_dir))
        cls.foreign_sign = staticmethod(local_tsa_signer(cls.foreign_dir))
        cls.openssl = shutil.which("openssl")
        assert cls.openssl is not None, "openssl binary required"
        cls._counter = 0

        # Pre-compute a single-card chain and its valid/foreign tokens once so
        # the whole test class stays fast.
        cls.card_events = _build_chain(T_2570, [(1, CARD_A)])
        cls.card_leaf = leaf_hash(cls.card_events[0]["row_hash"])
        cls.card_merkle = [{
            "card_id": CARD_A,
            "event_id": cls.card_events[0]["event_id"],
            "leaf_hash": cls.card_leaf,
        }]
        cls.card_root = merkle_root([cls.card_leaf])
        cls.valid_card_cp = _sign_cp(cls.sign, cls.card_root, 1, 1, 1)
        cls.foreign_card_cp = _sign_cp(cls.foreign_sign, cls.card_root, 1, 1, 1)

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree(cls.workdir, ignore_errors=True)

    def _verify_both(self, bundle: dict):
        type(self)._counter += 1
        path = os.path.join(self.workdir, f"case-{type(self)._counter}.json")
        _write_bundle_json(bundle, path)

        in_res = verify_export(read_export(path), trusted_ca_pem=self.ca_pem)
        st_ok, st_verdict = standalone.verify_export(
            path, [self.ca_path], self.openssl, lambda *_a, **_k: None)

        cli_args = [sys.executable, VERIFIER_CLI, path, "--ca", self.ca_path,
                    "--openssl", self.openssl]
        cli = subprocess.run(cli_args, capture_output=True, text=True,
                             timeout=60)

        diag = (f"in-process=({in_res.ok}, {in_res.failed_layer}, "
                f"{in_res.detail!r}); "
                f"standalone=({st_ok}, {st_verdict!r}); "
                f"cli=({cli.returncode}, {cli.stdout!r}, {cli.stderr!r})")

        self.assertEqual(in_res.ok, bool(st_ok), diag)
        self.assertEqual(in_res.failed_layer, _layer_from_verdict(st_verdict),
                         diag)
        # Exact parity on all trailing lines (malformed / anchored / unverified).
        self.assertEqual(
            in_res.detail.splitlines()[1:],
            st_verdict.splitlines()[1:],
            diag,
        )
        if cli.returncode != 2 or "OpenSSL 3.x" not in cli.stdout:
            self.assertEqual(cli.stdout, st_verdict + "\n", diag)
            self.assertEqual(
                cli.returncode,
                {None: 0, "unusable": 2}.get(in_res.failed_layer, 1),
                diag,
            )
        return in_res, st_verdict, diag

    def _card_bundle(self, checkpoints: list) -> dict:
        return {
            "events": copy.deepcopy(self.card_events),
            "card_merkle": copy.deepcopy(self.card_merkle),
            "checkpoints": checkpoints,
        }

    def test_valid_falsy_checkpoint_ids_preserve_list_order_invariance(self):
        """Reversing [cp_falsy, cp_other] must keep the exact same anchored
        checkpoint name (repr(k)) rather than flipping between #0 and #1."""
        for cp_id in FALSY_IDS:
            with self.subTest(checkpoint_id=cp_id):
                cp_falsy = dict(self.valid_card_cp, checkpoint_id=cp_id)
                cp_other = dict(self.foreign_card_cp, checkpoint_id=1)

                res_fwd, st_fwd, diag_fwd = self._verify_both(
                    self._card_bundle([cp_falsy, cp_other]))
                res_rev, st_rev, diag_rev = self._verify_both(
                    self._card_bundle([cp_other, cp_falsy]))

                self.assertTrue(res_fwd.ok, diag_fwd)
                self.assertEqual(res_fwd.detail, res_rev.detail,
                                 f"in-tree order mismatch:\n{diag_fwd}\n{diag_rev}")
                self.assertEqual(st_fwd, st_rev,
                                 f"standalone order mismatch:\n{diag_fwd}\n{diag_rev}")
                want_anchor = f"(checkpoint {cp_id!r})"
                self.assertIn(want_anchor, res_fwd.detail, diag_fwd)
                self.assertIn(want_anchor, st_fwd, diag_fwd)
                self.assertNotIn("(checkpoint #0)", res_fwd.detail, diag_fwd)
                self.assertNotIn("(checkpoint #1)", res_rev.detail, diag_rev)

    def test_equal_gentime_tiebreak_with_falsy_and_truthy_checkpoint_ids(self):
        """Two valid checkpoints over the same root with identical genTime
        (one falsy id, one truthy id `1`) must tie-break identically in both
        list orders, never letting positional `#0`/`#1` outrank `1`."""
        for cp_id in FALSY_IDS:
            with self.subTest(checkpoint_id=cp_id):
                cp_falsy = dict(self.valid_card_cp, checkpoint_id=cp_id)
                cp_truthy = dict(self.valid_card_cp, checkpoint_id=1)

                res_fwd, st_fwd, diag_fwd = self._verify_both(
                    self._card_bundle([cp_falsy, cp_truthy]))
                res_rev, st_rev, diag_rev = self._verify_both(
                    self._card_bundle([cp_truthy, cp_falsy]))

                self.assertTrue(res_fwd.ok, diag_fwd)
                self.assertEqual(res_fwd.detail, res_rev.detail,
                                 f"{diag_fwd}\n{diag_rev}")
                self.assertEqual(st_fwd, st_rev, f"{diag_fwd}\n{diag_rev}")
                winner = min(repr(cp_id), "1")
                self.assertIn(f"(checkpoint {winner})", res_fwd.detail, diag_fwd)
                self.assertIn(f"(checkpoint {winner})", st_fwd, diag_fwd)

    def test_unverified_falsy_checkpoint_ids_preserve_list_order_invariance(self):
        """An unverified sibling checkpoint carrying a falsy printable id must
        keep `unverified: checkpoint <repr(k)> [timestamp]` in both list orders."""
        for cp_id in FALSY_IDS:
            with self.subTest(checkpoint_id=cp_id):
                cp_bad = dict(self.foreign_card_cp, checkpoint_id=cp_id)
                cp_good = dict(self.valid_card_cp, checkpoint_id=1)

                res_fwd, st_fwd, diag_fwd = self._verify_both(
                    self._card_bundle([cp_bad, cp_good]))
                res_rev, st_rev, diag_rev = self._verify_both(
                    self._card_bundle([cp_good, cp_bad]))

                self.assertTrue(res_fwd.ok, diag_fwd)
                self.assertEqual(res_fwd.detail, res_rev.detail,
                                 f"in-tree order mismatch:\n{diag_fwd}\n{diag_rev}")
                self.assertEqual(st_fwd, st_rev,
                                 f"standalone order mismatch:\n{diag_fwd}\n{diag_rev}")
                want = f"unverified: checkpoint {cp_id!r} [timestamp] over card {CARD_A}'s root"
                self.assertIn(want, res_fwd.detail, diag_fwd)
                self.assertIn(want, st_fwd, diag_fwd)

    def test_malformed_falsy_checkpoint_ids_include_checkpoint_name(self):
        """A malformed checkpoint row carrying a falsy printable id (0, '',
        False, [], {}, 0.0) must include `(checkpoint <repr(k)>)` in malformed:
        and `<repr(k)>` in unverified:, matching truthy checkpoint_id=1."""
        for cp_id in (*FALSY_IDS, 1):
            with self.subTest(checkpoint_id=cp_id):
                # (a) Malformed with readable root_hash beside valid checkpoint
                bad_tok = dict(self.valid_card_cp, checkpoint_id=cp_id,
                               tsa1_ref=None)
                good = dict(self.valid_card_cp, checkpoint_id=UUID_CP)

                for idx, rows in ((0, [bad_tok, good]), (1, [good, bad_tok])):
                    res, st, diag = self._verify_both(self._card_bundle(rows))
                    self.assertTrue(res.ok, diag)
                    want_mal = (f"malformed: checkpoint row #{idx} "
                                f"(checkpoint {cp_id!r}) [tsa1_ref] null")
                    want_unv = (f"unverified: checkpoint {cp_id!r} [timestamp] "
                                f"over card {CARD_A}'s root")
                    self.assertIn(want_mal, res.detail, diag)
                    self.assertIn(want_unv, res.detail, diag)
                    self.assertIn(want_mal, st, diag)
                    self.assertIn(want_unv, st, diag)

                # (b) Malformed with unreadable root_hash beside valid checkpoint
                bad_root = dict(self.valid_card_cp, checkpoint_id=cp_id,
                                root_hash=None)
                res_r, st_r, diag_r = self._verify_both(
                    self._card_bundle([bad_root, good]))
                self.assertTrue(res_r.ok, diag_r)
                want_root_mal = (f"malformed: checkpoint row #0 "
                                 f"(checkpoint {cp_id!r}) [root_hash] null")
                self.assertIn(want_root_mal, res_r.detail, diag_r)
                self.assertIn(want_root_mal, st_r, diag_r)

                # (c) All-malformed bundle -> unusable, naming (checkpoint <repr(k)>)
                res_u, st_u, diag_u = self._verify_both(
                    self._card_bundle([bad_tok]))
                self.assertFalse(res_u.ok, diag_u)
                self.assertEqual(res_u.failed_layer, "unusable", diag_u)
                want_unusable = f"row #0 (checkpoint {cp_id!r}) [tsa1_ref] null"
                self.assertIn(want_unusable, res_u.detail, diag_u)
                self.assertIn(want_unusable, st_u, diag_u)

    def test_v2_full_chain_and_scoped_tenant_checkpoints_with_falsy_id(self):
        """Format version 2 full-chain and card-scoped tenant checkpoints with
        falsy checkpoint_id values preserve P-1 list-order invariance."""
        events = _build_chain(T_2570, [(1, CARD_A), (2, None)])
        c_leaf = leaf_hash(events[0]["row_hash"])
        c_merkle = [{"card_id": CARD_A, "event_id": events[0]["event_id"],
                     "leaf_hash": c_leaf}]
        cp_card = _sign_cp(self.sign, merkle_root([c_leaf]), 1, 1, UUID_CP)
        t_root = tenant_root([e["row_hash"] for e in events])
        base_tenant_cp = _sign_cp(self.sign, t_root, 1, 2, 0)

        for cp_id in FALSY_IDS:
            with self.subTest(mode="full_chain", checkpoint_id=cp_id):
                cp_t = dict(base_tenant_cp, checkpoint_id=cp_id)
                b_fwd = {
                    "format_version": 2,
                    "events": copy.deepcopy(events),
                    "card_merkle": copy.deepcopy(c_merkle),
                    "checkpoints": [cp_t, cp_card],
                }
                b_rev = {
                    "format_version": 2,
                    "events": copy.deepcopy(events),
                    "card_merkle": copy.deepcopy(c_merkle),
                    "checkpoints": [cp_card, cp_t],
                }
                res_fwd, st_fwd, diag_fwd = self._verify_both(b_fwd)
                res_rev, st_rev, diag_rev = self._verify_both(b_rev)
                self.assertTrue(res_fwd.ok, diag_fwd)
                self.assertEqual(res_fwd.detail, res_rev.detail,
                                 f"{diag_fwd}\n{diag_rev}")
                self.assertEqual(st_fwd, st_rev, f"{diag_fwd}\n{diag_rev}")
                self.assertIn(f"(checkpoint {cp_id!r})", res_fwd.detail, diag_fwd)
                self.assertIn(f"(checkpoint {cp_id!r})", st_fwd, diag_fwd)

        # Card-scoped v2 bundle carrying tenant_path on seq 1
        scoped_ev = copy.deepcopy(events[0])
        scoped_ev["tenant_path"] = _tenant_path([e["row_hash"] for e in events], 0)
        for cp_id in (0, "", False, [], {}):
            with self.subTest(mode="scoped", checkpoint_id=cp_id):
                cp_t = dict(base_tenant_cp, checkpoint_id=cp_id)
                s_fwd = {
                    "format_version": 2,
                    "events": [copy.deepcopy(scoped_ev)],
                    "card_merkle": copy.deepcopy(c_merkle),
                    "checkpoints": [cp_t, cp_card],
                }
                s_rev = {
                    "format_version": 2,
                    "events": [copy.deepcopy(scoped_ev)],
                    "card_merkle": copy.deepcopy(c_merkle),
                    "checkpoints": [cp_card, cp_t],
                }
                res_fwd, st_fwd, diag_fwd = self._verify_both(s_fwd)
                res_rev, st_rev, diag_rev = self._verify_both(s_rev)
                self.assertTrue(res_fwd.ok, diag_fwd)
                self.assertEqual(res_fwd.detail, res_rev.detail,
                                 f"{diag_fwd}\n{diag_rev}")
                self.assertEqual(st_fwd, st_rev, f"{diag_fwd}\n{diag_rev}")
                self.assertIn(f"as of tenant checkpoint {cp_id!r} ",
                              res_fwd.detail, diag_fwd)
                self.assertIn(f"as of tenant checkpoint {cp_id!r} ",
                              st_fwd, diag_fwd)

    def test_controls_absent_null_unprintable_uuid_and_spaced_ids(self):
        """Absent, null, and unprintable checkpoint_ids still fall back to #i
        and omit (checkpoint ...); UUID prints bare; spaced string prints repr."""
        good = dict(self.valid_card_cp, checkpoint_id=UUID_CP)

        # Absent and null valid checkpoints still use positional #0
        for label, extra in (("absent", ...), ("null", None)):
            with self.subTest(control=label):
                cp = copy.deepcopy(self.valid_card_cp)
                if extra is ...:
                    del cp["checkpoint_id"]
                else:
                    cp["checkpoint_id"] = None
                res, st, diag = self._verify_both(self._card_bundle([cp]))
                self.assertTrue(res.ok, diag)
                self.assertIn("(checkpoint #0)", res.detail, diag)
                self.assertIn("(checkpoint #0)", st, diag)

                bad = dict(cp, tsa1_ref=None)
                res_m, st_m, diag_m = self._verify_both(
                    self._card_bundle([bad, good]))
                self.assertTrue(res_m.ok, diag_m)
                self.assertIn("malformed: checkpoint row #0 [tsa1_ref] null",
                              res_m.detail, diag_m)
                self.assertIn(f"unverified: checkpoint #0 [timestamp] over card {CARD_A}'s root",
                              res_m.detail, diag_m)

        # Unprintable ids remain malformed [checkpoint_id] not printable and never print
        for bad_id in ("bad\nid", "bad\rid", "\x1b[2Kforged"):
            with self.subTest(unprintable=bad_id):
                bad = dict(self.valid_card_cp, checkpoint_id=bad_id)
                res, st, diag = self._verify_both(
                    self._card_bundle([bad, good]))
                self.assertTrue(res.ok, diag)
                self.assertIn("malformed: checkpoint row #0 [checkpoint_id] not printable",
                              res.detail, diag)
                self.assertNotIn("forged", res.detail + st, diag)
                self.assertIn(f"unverified: checkpoint #0 [timestamp] over card {CARD_A}'s root",
                              res.detail, diag)

        # UUID prints bare; spaced non-UUID prints repr
        for cp_id, want in ((UUID_CP, UUID_CP), ("cp 1", "'cp 1'")):
            with self.subTest(truthy_id=cp_id):
                cp = dict(self.valid_card_cp, checkpoint_id=cp_id)
                res, st, diag = self._verify_both(self._card_bundle([cp]))
                self.assertTrue(res.ok, diag)
                self.assertIn(f"(checkpoint {want})", res.detail, diag)
                self.assertIn(f"(checkpoint {want})", st, diag)


if __name__ == "__main__":
    unittest.main()
