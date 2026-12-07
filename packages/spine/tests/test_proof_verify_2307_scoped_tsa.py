"""Regression tests for #2307: scoped/gapped v2 bundles must NEVER enter the
full-chain tenant-checkpoint verification loop.

Failure modes killed here (all zero-DB, real OpenSSL RFC-3161 TSA tokens,
every case driven through BOTH `packages/spine/proof/verify.py::verify_export`
and `verifier/verify_libration_export.py::verify_export` + CLI):
  1. Card-free mid-chain gapped subset `[e2, e4]` + public-TSA-stamped
     `CP_synth(2..4)` must fail COVERAGE (both unpinned and with `--head`
     pinned to `e4`) and never emit `anchored: tenant chain`.
  2. Genesis-starting gapped subset `[e1(card A), e3(card A), e4(None)]` +
     `CP_synth(1..4)` must fail COVERAGE (refusing uncovered `e4`) and never
     emit `anchored: tenant chain`.
  3. Non-gapped mid-chain slice `[e2, e3]` (`e2.prev_hash != None`) +
     `CP_synth(2..3)` (both card-free and mixed with an anchored card) must
     fail COVERAGE and never emit `anchored: tenant chain`.
  4. Contiguous genesis-starting scoped bundle (`scoped is not None`,
     `gapped == []`) + `CP_synth` must never enter the full-chain tenant loop:
     card-free events fail COVERAGE, and card-only scoped bundles emit no
     forged `anchored: tenant chain` line.
  5. Tampered `CP_synth` on a valid scoped bundle must not trigger the
     full-chain tenant loop or emit `unverified: ... over the tenant chain`.
  6. Legitimate full-chain v2 campus exports (with `prev_hash=None` or
     `prev_hash=b""`, pinned or unpinned) still pass GREEN with
     `anchored: tenant chain`.
  7. Legitimate card-scoped v2 exports (both genesis-starting and mid-chain)
     still pass GREEN (SCOPED) with no full-chain `anchored: tenant chain`
     line.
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

# Fictional campus & card UUIDs reserved for #2307 tests.
T_2307 = "00000000-0000-4000-8000-00000023070a"
CARD_A = "00000000-0000-4000-8000-0000002307a1"
CARD_B = "00000000-0000-4000-8000-0000002307b1"


def _make_tsa(workdir: str, days: int = 2) -> None:
    def run(*args: str) -> None:
        subprocess.run(["openssl", *args], check=True, capture_output=True,
                       cwd=workdir, timeout=30)

    run("req", "-x509", "-newkey", "rsa:2048", "-keyout", "ca.key",
        "-out", "ca.crt", "-days", str(days), "-nodes", "-subj",
        "/CN=Libration 2307 Test CA")
    run("req", "-newkey", "rsa:2048", "-keyout", "tsa.key",
        "-out", "tsa.csr", "-nodes", "-subj", "/CN=Libration 2307 Test TSA")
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


def _build_chain(tenant: str, rows: list[tuple[int, str | None]],
                 genesis_prev: bytes | None = None) -> list[dict]:
    events: list[dict] = []
    prev = genesis_prev
    for seq, card_id in rows:
        payload = ({"notice_id": f"n-2307-{seq}"} if card_id else
                   {"page_id": f"p-2307-{seq}", "scope": "system"})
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
            "event_id": f"ev-2307-{seq}",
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


def _sign_cp(sign, root: bytes, seq_from: int, seq_to: int, name: str) -> dict:
    token = sign(make_query(checkpoint_digest(root, seq_from, seq_to)))
    return {
        "checkpoint_id": name,
        "root_hash": root,
        "tsa1_ref": base64.b64encode(token).decode("ascii"),
        "seq_from": seq_from,
        "seq_to": seq_to,
    }


def _build_full_v2_bundle(sign, events: list[dict]) -> dict:
    cards: dict[str, list[dict]] = {}
    card_merkle: list[dict] = []
    checkpoints: list[dict] = []
    for e in events:
        if e["card_id"] is not None:
            cards.setdefault(e["card_id"], []).append(e)
    for idx, (card_id, card_events) in enumerate(sorted(cards.items())):
        leaves = [leaf_hash(e["row_hash"]) for e in card_events]
        for e, lf in zip(card_events, leaves):
            card_merkle.append({
                "card_id": card_id,
                "event_id": e["event_id"],
                "leaf_hash": lf,
            })
        checkpoints.append(_sign_cp(
            sign, merkle_root(leaves),
            card_events[0]["seq"], card_events[-1]["seq"],
            f"card-{idx}",
        ))
    checkpoints.append(_sign_cp(
        sign, tenant_root([e["row_hash"] for e in events]),
        events[0]["seq"], events[-1]["seq"],
        "tenant-real",
    ))
    return {
        "format_version": 2,
        "events": events,
        "card_merkle": card_merkle,
        "checkpoints": checkpoints,
    }


def _write_bundle_json(bundle: dict, path: str) -> None:
    out = copy.deepcopy(bundle)
    for e in out["events"]:
        for key in ("canonical_bytes", "prev_hash", "row_hash"):
            if e[key] is not None:
                e[key] = base64.b64encode(e[key]).decode("ascii")
    for m in out["card_merkle"]:
        m["leaf_hash"] = base64.b64encode(m["leaf_hash"]).decode("ascii")
    for cp in out["checkpoints"]:
        cp["root_hash"] = base64.b64encode(cp["root_hash"]).decode("ascii")
    write_export(path, out)


def _layer_from_verdict(verdict: str) -> str | None:
    first = verdict.partition("\n")[0]
    if first.startswith("GREEN"):
        return None
    if first.startswith("UNUSABLE"):
        return "unusable"
    return first.split("[", 1)[1].split("]", 1)[0]


class TestScopedTsaCheckpointForgery2307(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.workdir = tempfile.mkdtemp(prefix="libration-2307-")
        _make_tsa(cls.workdir, days=2)
        cls.ca_path = os.path.join(cls.workdir, "ca.crt")
        with open(cls.ca_path, "rb") as f:
            cls.ca_pem = f.read()
        cls.sign = staticmethod(local_tsa_signer(cls.workdir))
        cls.openssl = shutil.which("openssl")
        assert cls.openssl is not None, "openssl binary required"
        cls._counter = 0

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree(cls.workdir, ignore_errors=True)

    def _verify_both(self, bundle: dict, *, head: dict | None = None):
        type(self)._counter += 1
        path = os.path.join(self.workdir, f"case-{type(self)._counter}.json")
        _write_bundle_json(bundle, path)

        in_res = verify_export(read_export(path), trusted_ca_pem=self.ca_pem,
                               expected_head=head)
        st_ok, st_verdict = standalone.verify_export(
            path, [self.ca_path], self.openssl, lambda *_a, **_k: None,
            expected_head=head)

        cli_args = [sys.executable, VERIFIER_CLI, path, "--ca", self.ca_path,
                    "--openssl", self.openssl]
        if head is not None:
            cli_args += ["--head", f"{head['seq']}:{head['row_hash'].hex()}"]
        cli = subprocess.run(cli_args, capture_output=True, text=True,
                             timeout=60)

        diag = (f"in-process=({in_res.ok}, {in_res.failed_layer}, "
                f"{in_res.detail!r}); "
                f"standalone=({st_ok}, {st_verdict!r}); "
                f"cli=({cli.returncode}, {cli.stdout!r}, {cli.stderr!r})")

        self.assertEqual(in_res.ok, bool(st_ok), diag)
        self.assertEqual(in_res.failed_layer, _layer_from_verdict(st_verdict),
                         diag)
        # CLI also requires OpenSSL 3.x; check exact parity with standalone.
        if cli.returncode != 2 or "OpenSSL 3.x" not in cli.stdout:
            self.assertEqual(cli.stdout, st_verdict + "\n", diag)
            self.assertEqual(
                cli.returncode,
                {None: 0, "unusable": 2}.get(in_res.failed_layer, 1),
                diag,
            )
        return in_res, st_verdict, diag

    def _with_paths(self, full_events: list[dict], subset_seqs: set[int],
                    pathed_seqs: set[int] | None = None) -> list[dict]:
        all_hashes = [e["row_hash"] for e in full_events]
        seq_to_idx = {e["seq"]: i for i, e in enumerate(full_events)}
        want_path = subset_seqs if pathed_seqs is None else pathed_seqs
        out = []
        for e in full_events:
            if e["seq"] in subset_seqs:
                ev = copy.deepcopy(e)
                if e["seq"] in want_path:
                    ev["tenant_path"] = _tenant_path(all_hashes,
                                                     seq_to_idx[e["seq"]])
                out.append(ev)
        return out

    def _cp_synth(self, subset: list[dict], name: str = "cp-synth") -> dict:
        return _sign_cp(
            self.sign,
            tenant_root([e["row_hash"] for e in subset]),
            subset[0]["seq"],
            subset[-1]["seq"],
            name,
        )

    def test_exploit_1_card_free_mid_chain_gapped_with_cp_synth_rejected(self):
        """Stripping all cards and seq 1, 3 from [e1(A), e2(None), e3(A),
        e4(None)] to ship [e2, e4] + CP_synth(2..4) must fail COVERAGE even
        with --head pinned to e4."""
        full = _build_full_v2_bundle(
            self.sign,
            _build_chain(T_2307, [(1, CARD_A), (2, None), (3, CARD_A), (4, None)]),
        )
        subset = self._with_paths(full["events"], {2, 4})
        forged = {
            "format_version": 2,
            "events": subset,
            "card_merkle": [],
            "checkpoints": [
                copy.deepcopy(full["checkpoints"][-1]),  # genuine CP_T (1..4)
                self._cp_synth(subset),                  # forged CP_synth (2..4)
            ],
        }
        head = {"seq": 4, "row_hash": subset[-1]["row_hash"]}

        for pin in (None, head):
            with self.subTest(pinned=pin is not None):
                in_res, st_verdict, diag = self._verify_both(forged, head=pin)
                self.assertFalse(in_res.ok, diag)
                self.assertEqual(in_res.failed_layer, "coverage", diag)
                self.assertNotIn("anchored: tenant chain", in_res.detail, diag)
                self.assertNotIn("anchored: tenant chain", st_verdict, diag)
                self.assertFalse(st_verdict.startswith("GREEN"), diag)

    def test_exploit_2_genesis_starting_gapped_with_card_free_and_cp_synth_rejected(self):
        """Carrying [e1(A), e3(A), e4(None)] (omitting e2) + CP_synth(1..4)
        must fail COVERAGE and never emit `anchored: tenant chain seq 1..4`."""
        full = _build_full_v2_bundle(
            self.sign,
            _build_chain(T_2307, [(1, CARD_A), (2, None), (3, CARD_A), (4, None)]),
        )
        head = {"seq": 4, "row_hash": full["events"][-1]["row_hash"]}

        for pathed_seqs in ({1, 3, 4}, {3}):
            for pin in (None, head):
                with self.subTest(pathed=sorted(pathed_seqs),
                                  pinned=pin is not None):
                    subset = self._with_paths(full["events"], {1, 3, 4},
                                              pathed_seqs=pathed_seqs)
                    forged = {
                        "format_version": 2,
                        "events": subset,
                        "card_merkle": copy.deepcopy(full["card_merkle"]),
                        "checkpoints": copy.deepcopy(full["checkpoints"]) + [
                            self._cp_synth(subset),
                        ],
                    }
                    in_res, st_verdict, diag = self._verify_both(
                        forged, head=pin)
                    self.assertFalse(in_res.ok, diag)
                    self.assertEqual(in_res.failed_layer, "coverage", diag)
                    self.assertNotIn("anchored: tenant chain", in_res.detail,
                                     diag)
                    self.assertNotIn("anchored: tenant chain", st_verdict,
                                     diag)
                    self.assertIn("seq 4", in_res.detail, diag)
                    self.assertIn("seq 4", st_verdict, diag)

    def test_exploit_3_non_gapped_mid_chain_slice_with_cp_synth_rejected(self):
        """Contiguous mid-chain slice [e2, e3] (e2.prev_hash != None, e3 links
        to e2) + CP_synth(2..3) must fail COVERAGE in both card-free and
        mixed-card variants."""
        # Variant A: card-free [e2(None), e3(None)]
        full_cf = _build_full_v2_bundle(
            self.sign,
            _build_chain(T_2307, [(1, CARD_A), (2, None), (3, None), (4, CARD_B)]),
        )
        sub_cf = self._with_paths(full_cf["events"], {2, 3}, pathed_seqs={2})
        forged_cf = {
            "format_version": 2,
            "events": sub_cf,
            "card_merkle": [],
            "checkpoints": [
                copy.deepcopy(full_cf["checkpoints"][-1]),
                self._cp_synth(sub_cf),
            ],
        }
        in_res, st_verdict, diag = self._verify_both(forged_cf)
        self.assertFalse(in_res.ok, diag)
        self.assertEqual(in_res.failed_layer, "coverage", diag)
        self.assertNotIn("anchored: tenant chain", in_res.detail + st_verdict,
                         diag)

        # Variant B: mixed [e2(CARD_B), e3(None)] where CARD_B is anchored
        full_mix = _build_full_v2_bundle(
            self.sign,
            _build_chain(T_2307, [(1, CARD_A), (2, CARD_B), (3, None), (4, CARD_A)]),
        )
        sub_mix = self._with_paths(full_mix["events"], {2, 3}, pathed_seqs={2})
        forged_mix = {
            "format_version": 2,
            "events": sub_mix,
            "card_merkle": [m for m in full_mix["card_merkle"]
                            if m["card_id"] == CARD_B],
            "checkpoints": copy.deepcopy(full_mix["checkpoints"]) + [
                self._cp_synth(sub_mix),
            ],
        }
        in_res, st_verdict, diag = self._verify_both(forged_mix)
        self.assertFalse(in_res.ok, diag)
        self.assertEqual(in_res.failed_layer, "coverage", diag)
        self.assertNotIn("anchored: tenant chain", in_res.detail + st_verdict,
                         diag)
        self.assertIn("seq 3", in_res.detail, diag)

    def test_exploit_4_contiguous_genesis_scoped_bundle_skips_full_chain_loop(self):
        """Even when gapped==[] and events[0].prev_hash is None, carrying any
        tenant_path marks the bundle SCOPED and must never run the full-chain
        tenant-checkpoint loop."""
        full = _build_full_v2_bundle(
            self.sign,
            _build_chain(T_2307, [(1, CARD_A), (2, None), (3, CARD_B)]),
        )
        # (a) Contiguous prefix [e1(A), e2(None)] with tenant_path + CP_synth(1..2)
        sub_with_cf = self._with_paths(full["events"], {1, 2})
        forged = {
            "format_version": 2,
            "events": sub_with_cf,
            "card_merkle": [m for m in full["card_merkle"]
                            if m["card_id"] == CARD_A],
            "checkpoints": copy.deepcopy(full["checkpoints"]) + [
                self._cp_synth(sub_with_cf),
            ],
        }
        in_res, st_verdict, diag = self._verify_both(forged)
        self.assertFalse(in_res.ok, diag)
        self.assertEqual(in_res.failed_layer, "coverage", diag)
        self.assertNotIn("anchored: tenant chain", in_res.detail + st_verdict,
                         diag)

        # (b) Contiguous prefix [e1(A)] (legitimately anchored card) with
        # tenant_path + CP_synth(1..1): passes GREEN (SCOPED) but MUST NOT
        # emit a forged full-chain `anchored: tenant chain seq 1..1` line.
        sub_card_only = self._with_paths(full["events"], {1})
        scoped_with_synth = {
            "format_version": 2,
            "events": sub_card_only,
            "card_merkle": [m for m in full["card_merkle"]
                            if m["card_id"] == CARD_A],
            "checkpoints": copy.deepcopy(full["checkpoints"]) + [
                self._cp_synth(sub_card_only),
            ],
        }
        in_res, st_verdict, diag = self._verify_both(scoped_with_synth)
        self.assertTrue(in_res.ok, diag)
        self.assertTrue(in_res.detail.startswith("SCOPED proof"), diag)
        self.assertTrue(st_verdict.startswith("GREEN (SCOPED)"), diag)
        self.assertNotIn("anchored: tenant chain", in_res.detail + st_verdict,
                         diag)

    def test_exploit_5_bad_token_cp_synth_on_scoped_bundle_not_evaluated(self):
        """A bad-token CP_synth matching a scoped subset root must not be
        evaluated by the full-chain tenant loop (no unverified tenant line)."""
        full = _build_full_v2_bundle(
            self.sign,
            _build_chain(T_2307, [(1, CARD_A), (2, None), (3, CARD_A), (4, None)]),
        )
        subset = self._with_paths(full["events"], {1, 3})
        bad_synth = self._cp_synth(subset, name="bad-synth")
        der = bytearray(base64.b64decode(bad_synth["tsa1_ref"]))
        der[-1] ^= 0x01
        bad_synth["tsa1_ref"] = base64.b64encode(der).decode("ascii")

        bundle = {
            "format_version": 2,
            "events": subset,
            "card_merkle": copy.deepcopy(full["card_merkle"]),
            "checkpoints": copy.deepcopy(full["checkpoints"]) + [bad_synth],
        }
        in_res, st_verdict, diag = self._verify_both(bundle)
        self.assertTrue(in_res.ok, diag)
        self.assertNotIn("over the tenant chain", in_res.detail + st_verdict,
                         diag)
        self.assertNotIn("anchored: tenant chain", in_res.detail + st_verdict,
                         diag)

    def test_legitimate_v2_full_chain_campus_export_passes_green(self):
        """Full genesis-rooted v2 bundle with card_id=None events and real
        tenant checkpoint passes GREEN (with both prev_hash=None and b'')."""
        for genesis_prev in (None, b""):
            with self.subTest(genesis_prev=genesis_prev):
                events = _build_chain(
                    T_2307,
                    [(1, CARD_A), (2, None), (3, CARD_A), (4, None)],
                    genesis_prev=genesis_prev,
                )
                full = _build_full_v2_bundle(self.sign, events)
                head = {"seq": 4, "row_hash": events[-1]["row_hash"]}
                for pin in (None, head):
                    in_res, st_verdict, diag = self._verify_both(
                        full, head=pin)
                    self.assertTrue(in_res.ok, diag)
                    self.assertTrue(st_verdict.startswith("GREEN: "), diag)
                    self.assertIn("anchored: tenant chain seq 1..4 at ",
                                  in_res.detail, diag)
                    self.assertIn("anchored: tenant chain seq 1..4 at ",
                                  st_verdict, diag)

    def test_legitimate_v2_scoped_card_exports_pass_green_scoped(self):
        """Genuine card-scoped v2 bundles (gapped genesis-starting CARD_A and
        mid-chain CARD_B) pass GREEN (SCOPED) with no full-chain tenant line."""
        full = _build_full_v2_bundle(
            self.sign,
            _build_chain(T_2307, [(1, CARD_A), (2, None), (3, CARD_A),
                                  (4, CARD_B), (5, None)]),
        )
        for card, seqs in ((CARD_A, {1, 3}), (CARD_B, {4})):
            with self.subTest(card=card):
                subset = self._with_paths(full["events"], seqs)
                scoped_bundle = {
                    "format_version": 2,
                    "events": subset,
                    "card_merkle": [m for m in full["card_merkle"]
                                    if m["card_id"] == card],
                    "checkpoints": copy.deepcopy(full["checkpoints"]),
                }
                in_res, st_verdict, diag = self._verify_both(scoped_bundle)
                self.assertTrue(in_res.ok, diag)
                self.assertTrue(in_res.detail.startswith("SCOPED proof"), diag)
                self.assertTrue(st_verdict.startswith("GREEN (SCOPED)"), diag)
                self.assertIn("1 anchored card(s)", in_res.detail, diag)
                self.assertIn("1 anchored card(s)", st_verdict, diag)
                self.assertNotIn("anchored: tenant chain",
                                 in_res.detail + st_verdict, diag)


if __name__ == "__main__":
    unittest.main()
