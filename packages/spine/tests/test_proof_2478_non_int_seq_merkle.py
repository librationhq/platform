"""Regression tests for #2478: full-chain v2 exports with non-int `seq`
(float, bool, str, None) must NEVER be silently excluded from
`_tenant_root(inside)` or certified GREEN.

Failure modes killed here (all zero-DB, real OpenSSL RFC-3161 TSA tokens,
every case round-tripped through JSON on disk and driven through BOTH
`packages/spine/proof/verify.py::verify_export` AND
`verifier/verify_libration_export.py::verify_export` + CLI):
  1. Interior event with `seq=1.5` (float) between `seq=1` and `seq=2`,
     omitted from a real-TSA-signed 2-leaf tenant root `tenant_root([e0, e2])`,
     with `expected_head={'seq': 2, ...}` and unpinned — both mixed
     (card-free + card) and card-only variants MUST be refused.
  2. Interior event with `seq=True` (bool) or `seq=False` (bool), omitted
     from a real-TSA-signed 2-leaf tenant root, pinned and unpinned — MUST
     be refused.
  3. Boundary non-int `seq` (`1.0`, `2.0`, `True`, `False`) at genesis or
     head, pinned (including `2.0` vs `2`, `True` vs `1`, `False` vs `0`)
     and unpinned — MUST be refused.
  4. Non-int `seq` outside tenant `seq_to` (`seq=2.5` past `to=2`, both
     at tail and before an integer head `seq=3`), pinned and unpinned —
     MUST be refused.
  5. Non-int `seq` of type `str` or `None` in v2 bundles (unpinned) —
     MUST be refused.
  6. Boolean `seq_from`/`seq_to` (`True`/`False`) on checkpoint rows —
     MUST be refused as malformed `[seq_from] not an integer` /
     `[seq_to] not an integer`.
  7. Honest integer-`seq` full-chain v2 export — MUST continue returning
     `ok=True` / `GREEN (head pinned and reached)` with
     `anchored: tenant chain`.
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

from packages.spine.proof.export import read_export, write_export  # noqa: E402
from packages.spine.proof.verify import verify_export  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_digest, local_tsa_signer, make_query, tenant_root)
from packages.spine.store.merkle import leaf_hash, merkle_root  # noqa: E402
from verifier import verify_libration_export as standalone  # noqa: E402

VERIFIER_CLI = str(ROOT / "verifier" / "verify_libration_export.py")

# Fictional campus & card UUIDs reserved for #2478 tests.
T_2478 = "00000000-0000-4000-8000-000024780a01"
CARD_A = "00000000-0000-4000-8000-00002478a001"
CARD_B = "00000000-0000-4000-8000-00002478b001"


def _make_tsa(workdir: str, days: int = 2) -> None:
    def run(*args: str) -> None:
        subprocess.run(["openssl", *args], check=True, capture_output=True,
                       cwd=workdir, timeout=30)

    run("req", "-x509", "-newkey", "rsa:2048", "-keyout", "ca.key",
        "-out", "ca.crt", "-days", str(days), "-nodes", "-subj",
        "/CN=Libration 2478 Test CA")
    run("req", "-newkey", "rsa:2048", "-keyout", "tsa.key",
        "-out", "tsa.csr", "-nodes", "-subj", "/CN=Libration 2478 Test TSA")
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


def _build_chain(tenant: str, rows: list[tuple[object, str | None]]) -> list[dict]:
    events: list[dict] = []
    prev: bytes | None = None
    for idx, (seq, card_id) in enumerate(rows):
        payload = ({"notice_id": f"n-2478-{idx}"} if card_id else
                   {"page_id": f"p-2478-{idx}", "scope": "system"})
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
            "event_id": f"ev-2478-{idx}",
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


def _card_merkle_and_cps(sign, events: list[dict]) -> tuple[list[dict], list[dict]]:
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
            sign, merkle_root(leaves), 1, max(1, len(events)), f"card-{idx}",
        ))
    return card_merkle, checkpoints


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


class TestNonIntSeqMerkle2478(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.workdir = tempfile.mkdtemp(prefix="libration-2478-")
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
        if cli.returncode != 2 or "OpenSSL 3.x" not in cli.stdout:
            self.assertEqual(cli.stdout, st_verdict + "\n", diag)
            self.assertEqual(
                cli.returncode,
                {None: 0, "unusable": 2}.get(in_res.failed_layer, 1),
                diag,
            )
        return in_res, st_verdict, diag

    def test_exploit_interior_float_seq_1_5_omitted_from_tenant_merkle_refused(self):
        """Interior event with seq=1.5 omitted from the 2-leaf tenant root
        tenant_root([e0, e2]) must be refused by BOTH verifiers (both mixed
        card-free+card and card-only variants, pinned to seq 2 and unpinned)."""
        variants = (
            ("mixed_card_free", [(1, None), (1.5, CARD_A), (2, None)]),
            ("card_only", [(1, CARD_B), (1.5, CARD_A), (2, CARD_B)]),
        )
        for label, rows in variants:
            events = _build_chain(T_2478, rows)
            card_merkle, cps = _card_merkle_and_cps(self.sign, events)
            # Incomplete 2-leaf tenant root omitting interior e1 (seq=1.5).
            cps.append(_sign_cp(
                self.sign,
                tenant_root([events[0]["row_hash"], events[2]["row_hash"]]),
                1, 2, "tenant-incomplete",
            ))
            bundle = {
                "format_version": 2,
                "events": events,
                "card_merkle": card_merkle,
                "checkpoints": cps,
            }
            head = {"seq": 2, "row_hash": events[2]["row_hash"]}
            for pin in (head, None):
                with self.subTest(variant=label, pinned=pin is not None):
                    in_res, st_verdict, diag = self._verify_both(
                        bundle, head=pin)
                    self.assertFalse(in_res.ok, diag)
                    self.assertFalse(st_verdict.startswith("GREEN"), diag)
                    self.assertNotIn("anchored: tenant chain",
                                     in_res.detail + st_verdict, diag)
                    self.assertEqual(in_res.failed_layer, "merkle", diag)

    def test_exploit_interior_bool_seq_true_and_false_refused(self):
        """Interior event with seq=True (between 1 and 2) or seq=False
        (between 0 and 1), omitted from the 2-leaf tenant root, must be
        refused by BOTH verifiers (pinned and unpinned)."""
        cases = (
            ("bool_true_mixed", [(1, None), (True, CARD_A), (2, None)], 1, 2),
            ("bool_true_card_only", [(1, CARD_B), (True, CARD_A), (2, CARD_B)], 1, 2),
            ("bool_false_mixed", [(0, None), (False, CARD_A), (1, None)], 0, 1),
            ("bool_false_card_only", [(0, CARD_B), (False, CARD_A), (1, CARD_B)], 0, 1),
        )
        for label, rows, sf, st in cases:
            events = _build_chain(T_2478, rows)
            card_merkle, cps = _card_merkle_and_cps(self.sign, events)
            cps.append(_sign_cp(
                self.sign,
                tenant_root([events[0]["row_hash"], events[2]["row_hash"]]),
                sf, st, "tenant-incomplete-bool",
            ))
            bundle = {
                "format_version": 2,
                "events": events,
                "card_merkle": card_merkle,
                "checkpoints": cps,
            }
            head = {"seq": st, "row_hash": events[2]["row_hash"]}
            for pin in (head, None):
                with self.subTest(case=label, pinned=pin is not None):
                    in_res, st_verdict, diag = self._verify_both(
                        bundle, head=pin)
                    self.assertFalse(in_res.ok, diag)
                    self.assertFalse(st_verdict.startswith("GREEN"), diag)
                    self.assertNotIn("anchored: tenant chain",
                                     in_res.detail + st_verdict, diag)
                    self.assertEqual(in_res.failed_layer, "merkle", diag)

    def test_non_int_seq_at_boundary_refused(self):
        """Non-int seq at genesis or head boundary (1.0, 2.0, True, False)
        must be refused by BOTH verifiers, pinned and unpinned."""
        cases = (
            ("genesis_float_1_0", [(1.0, CARD_A), (2, CARD_A)], 2, "merkle"),
            ("head_float_2_0_cards", [(1, CARD_A), (2.0, CARD_A)], 2, "truncation"),
            ("head_float_2_0_with_tenant", [(1, None), (2.0, CARD_A)], 2, "truncation"),
            ("single_bool_true", [(True, CARD_A)], 1, "truncation"),
            ("single_bool_false", [(False, CARD_A)], 0, "truncation"),
            ("genesis_bool_false_to_int", [(False, CARD_A), (1, CARD_A)], 1, "merkle"),
        )
        for label, rows, pin_seq, pinned_layer in cases:
            events = _build_chain(T_2478, rows)
            card_merkle, cps = _card_merkle_and_cps(self.sign, events)
            # Also attach a real TSA tenant checkpoint over the int-only subset
            # when an int-starting event exists, mirroring the boundary bypass.
            int_hashes = [e["row_hash"] for e in events if type(e["seq"]) is int]
            if int_hashes and type(events[0]["seq"]) is int:
                cps.append(_sign_cp(
                    self.sign, tenant_root(int_hashes),
                    events[0]["seq"], pin_seq, "tenant-boundary",
                ))
            bundle = {
                "format_version": 2,
                "events": events,
                "card_merkle": card_merkle,
                "checkpoints": cps,
            }
            head = {"seq": pin_seq, "row_hash": events[-1]["row_hash"]}
            for pin, want_layer in ((head, pinned_layer), (None, "merkle")):
                with self.subTest(case=label, pinned=pin is not None):
                    in_res, st_verdict, diag = self._verify_both(
                        bundle, head=pin)
                    self.assertFalse(in_res.ok, diag)
                    self.assertFalse(st_verdict.startswith("GREEN"), diag)
                    self.assertEqual(in_res.failed_layer, want_layer, diag)

    def test_non_int_seq_outside_tenant_to_refused(self):
        """A non-int seq event outside the tenant checkpoint's `seq_to`
        (seq=2.5 past to=2, both at tail and followed by integer head seq=3)
        must be refused by BOTH verifiers."""
        # Case A: [1(None), 2(None), 2.5(CARD_A)] with tenant checkpoint 1..2
        ev_a = _build_chain(T_2478, [(1, None), (2, None), (2.5, CARD_A)])
        cm_a, cps_a = _card_merkle_and_cps(self.sign, ev_a)
        cps_a.append(_sign_cp(
            self.sign, tenant_root([ev_a[0]["row_hash"], ev_a[1]["row_hash"]]),
            1, 2, "tenant-1-2",
        ))
        bundle_a = {
            "format_version": 2,
            "events": ev_a,
            "card_merkle": cm_a,
            "checkpoints": cps_a,
        }
        in_res, st_verdict, diag = self._verify_both(bundle_a)
        self.assertFalse(in_res.ok, diag)
        self.assertFalse(st_verdict.startswith("GREEN"), diag)
        self.assertEqual(in_res.failed_layer, "merkle", diag)

        # Case B: [1(None), 2(None), 2.5(CARD_A), 3(CARD_A)] pinned to seq 3
        ev_b = _build_chain(
            T_2478, [(1, None), (2, None), (2.5, CARD_A), (3, CARD_A)],
        )
        cm_b, cps_b = _card_merkle_and_cps(self.sign, ev_b)
        cps_b.append(_sign_cp(
            self.sign, tenant_root([ev_b[0]["row_hash"], ev_b[1]["row_hash"]]),
            1, 2, "tenant-1-2",
        ))
        bundle_b = {
            "format_version": 2,
            "events": ev_b,
            "card_merkle": cm_b,
            "checkpoints": cps_b,
        }
        head_b = {"seq": 3, "row_hash": ev_b[-1]["row_hash"]}
        for pin in (head_b, None):
            with self.subTest(case="outside_to_with_int_head",
                              pinned=pin is not None):
                in_res, st_verdict, diag = self._verify_both(
                    bundle_b, head=pin)
                self.assertFalse(in_res.ok, diag)
                self.assertFalse(st_verdict.startswith("GREEN"), diag)
                self.assertEqual(in_res.failed_layer, "merkle", diag)

    def test_non_int_seq_str_and_none_in_v2_refused(self):
        """String or None seq values in v2 bundles (unpinned) must be refused
        by BOTH verifiers."""
        for label, rows in (
            ("str_seqs", [("1", CARD_A), ("2", CARD_A)]),
            ("none_seq", [(None, CARD_A)]),
        ):
            with self.subTest(case=label):
                events = _build_chain(T_2478, rows)
                cm, cps = _card_merkle_and_cps(self.sign, events)
                bundle = {
                    "format_version": 2,
                    "events": events,
                    "card_merkle": cm,
                    "checkpoints": cps,
                }
                in_res, st_verdict, diag = self._verify_both(bundle)
                self.assertFalse(in_res.ok, diag)
                self.assertFalse(st_verdict.startswith("GREEN"), diag)
                self.assertEqual(in_res.failed_layer, "merkle", diag)

    def test_checkpoint_bool_seq_from_and_seq_to_malformed_refused(self):
        """Boolean seq_from/seq_to (True/False) on checkpoint rows must be
        refused as `[seq_from] not an integer` / `[seq_to] not an integer`
        by BOTH verifiers (never coerced via isinstance(bool, int))."""
        events = _build_chain(T_2478, [(1, CARD_A)])
        cm, cps = _card_merkle_and_cps(self.sign, events)
        # Only checkpoint row has bool seq_from=True (which equals 1 in Python)
        bad_from = copy.deepcopy(cps[0])
        bad_from["seq_from"] = True
        bad_from["seq_to"] = 1
        bundle_from = {
            "format_version": 2,
            "events": events,
            "card_merkle": cm,
            "checkpoints": [bad_from],
        }
        in_res, st_verdict, diag = self._verify_both(bundle_from)
        self.assertFalse(in_res.ok, diag)
        self.assertEqual(in_res.failed_layer, "unusable", diag)
        self.assertIn("[seq_from] not an integer", in_res.detail, diag)
        self.assertIn("[seq_from] not an integer", st_verdict, diag)

        # Bool seq_to=False on a 0..0 checkpoint
        ev0 = _build_chain(T_2478, [(0, CARD_A)])
        cm0, _ = _card_merkle_and_cps(self.sign, ev0)
        root0 = merkle_root([leaf_hash(ev0[0]["row_hash"])])
        cp0 = _sign_cp(self.sign, root0, 0, 0, "card-0")
        cp0["seq_to"] = False
        bundle_to = {
            "format_version": 2,
            "events": ev0,
            "card_merkle": cm0,
            "checkpoints": [cp0],
        }
        in_res, st_verdict, diag = self._verify_both(bundle_to)
        self.assertFalse(in_res.ok, diag)
        self.assertEqual(in_res.failed_layer, "unusable", diag)
        self.assertIn("[seq_to] not an integer", in_res.detail, diag)
        self.assertIn("[seq_to] not an integer", st_verdict, diag)

    def test_honest_integer_seq_full_chain_v2_passes_green_pinned(self):
        """Honest full-chain v2 export with strictly integer seqs continues
        returning GREEN (head pinned and reached) with `anchored: tenant chain`."""
        events = _build_chain(
            T_2478,
            [(1, CARD_A), (2, None), (3, CARD_A), (4, None)],
        )
        cm, cps = _card_merkle_and_cps(self.sign, events)
        cps.append(_sign_cp(
            self.sign,
            tenant_root([e["row_hash"] for e in events]),
            1, 4, "tenant-real",
        ))
        bundle = {
            "format_version": 2,
            "events": events,
            "card_merkle": cm,
            "checkpoints": cps,
        }
        head = {"seq": 4, "row_hash": events[-1]["row_hash"]}
        for pin in (head, None):
            with self.subTest(pinned=pin is not None):
                in_res, st_verdict, diag = self._verify_both(bundle, head=pin)
                self.assertTrue(in_res.ok, diag)
                self.assertTrue(st_verdict.startswith("GREEN: "), diag)
                self.assertIn("anchored: tenant chain seq 1..4 at ",
                              in_res.detail, diag)
                self.assertIn("anchored: tenant chain seq 1..4 at ",
                              st_verdict, diag)
                if pin is not None:
                    self.assertIn("head pinned and reached",
                                  in_res.detail, diag)
                    self.assertIn("head pinned and reached",
                                  st_verdict, diag)


if __name__ == "__main__":
    unittest.main()
