"""Offline zero-DB fail-first witnesses for #3742 (verifier linked seq-gap bypass).

Covers BOTH [P1] #3742 invariants across `packages/spine/proof/verify.py`,
standalone `verifier/verify_libration_export.py`, and the standalone CLI
(`--ca`, `--openssl`, `--head`) using real OpenSSL 3.x CA-signed RFC-3161 TSA
tokens and zero DB:
  1. Layer (b) CHAIN contiguity on linked events (`got_prev == prev`):
     - Reject linked non-contiguous integer `seq` jumps (e.g. `1 -> 5` omitting
       `2..4`, or `1 -> 2 -> 4`, or `1 -> 2 -> 3 -> 10`) in v2 full-chain
       (card-bearing and card-free), v1 full-chain, reversed-JSON-order,
       `prev_hash=b""` genesis, and v2 `tenant_path`/scoped bundles (including
       mid-chain `3 -> 5` linked jump).
  2. v2 full-chain tenant-checkpoint prefix contiguity (`_tenant_prefix_root`):
     - Reject overclaiming tenant checkpoints whose `seq_to` exceeds the
       carried contiguous sequence (e.g. contiguous `[1, 2]` with signed tenant
       checkpoint `1..5` over `tenant_root([H1, H2])`), even when Layer (b)
       CHAIN passes cleanly.
     - Direct defense-in-depth checks on `_tenant_prefix_root` in BOTH
       verifiers for gaps, overclaiming/huge `to`, duplicate `seq`s matching
       `len == to - first + 1`, out-of-order `seq`s, pre-`first` `seq`s,
       `bool`/`int`-subclass/non-`int` `seq`s, and malformed rows.
  3. Non-`int` / `bool` / `int`-subclass `seq` parity checks.
  4. Positive regression controls confirming honest contiguous full-chain v1/v2
     bundles and legitimate v2 `SCOPED` card bundles with real hash-chain gaps
     (including `[1, 3, 5]`, mixed contiguous+gapped `[1, 2, 4, 5]`, and
     mid-chain `[3, 4, 6]`) continue certifying `GREEN` / `GREEN (SCOPED)`.

Fictional data only (`@example.edu`).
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
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.spine.proof import tsa  # noqa: E402
from packages.spine.proof import verify as in_tree  # noqa: E402
from packages.spine.proof.export import read_export  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_digest,
    local_tsa_signer,
    make_query,
    tenant_root,
)
from packages.spine.store.merkle import leaf_hash, merkle_root  # noqa: E402
from packages.spine.tests.local_tsa import (  # noqa: E402
    WIDE,
    _generate_local_tsa,
)
from verifier import verify_libration_export as standalone  # noqa: E402

VERIFIER_CLI = str(ROOT / "verifier" / "verify_libration_export.py")

# Fictional UUIDs reserved for #3742 verifier seq-gap tests.
T_3742 = "00000000-0000-4000-8000-00000037420a"
CARD_A = "00000000-0000-4000-8000-0000003742a1"
CARD_B = "00000000-0000-4000-8000-0000003742b1"
CP_CARD_1 = "00000000-0000-4000-8000-0000003742c1"
CP_CARD_2 = "00000000-0000-4000-8000-0000003742c2"
CP_TENANT = "00000000-0000-4000-8000-0000003742d1"
CP_TENANT_2 = "00000000-0000-4000-8000-0000003742d2"


def _raw_canon(envelope: dict) -> bytes:
    return json.dumps(
        envelope, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode("ascii")


def _tenant_path(row_hashes: list[bytes], m: int) -> list[list[str]]:
    if len(row_hashes) == 1:
        return []
    k = 1
    while k * 2 < len(row_hashes):
        k *= 2
    if m < k:
        return _tenant_path(row_hashes[:k], m) + [
            ["R", tenant_root(row_hashes[k:]).hex()]
        ]
    return _tenant_path(row_hashes[k:], m - k) + [
        ["L", tenant_root(row_hashes[:k]).hex()]
    ]


def _build_events(specs: list[dict]) -> list[dict]:
    events: list[dict] = []
    prev: bytes | None = None
    for idx, spec in enumerate(specs, start=1):
        seq = spec["seq"] if "seq" in spec else idx
        tenant_id = spec.get("tenant_id", T_3742)
        card_id = spec["card_id"] if "card_id" in spec else CARD_A
        event_id = spec.get("event_id", f"ev-3742-{idx}")
        literal = spec.get(
            "literal",
            "notice.approved" if card_id is not None else "page.sent",
        )
        actor_type = spec.get("actor_type", "human")
        actor_ref = spec.get("actor_ref", "operator@example.edu")
        payload = spec.get("payload", {"n": idx})
        use_prev = spec["prev_hash"] if "prev_hash" in spec else prev
        canon = _raw_canon({
            "tenant_id": tenant_id,
            "seq": seq,
            "card_id": card_id,
            "literal": literal,
            "actor": {"type": actor_type, "ref": actor_ref},
            "payload": payload,
        })
        row_hash = hashlib.sha256((use_prev or b"") + canon).digest()
        ev = {
            "event_id": event_id,
            "tenant_id": tenant_id,
            "seq": seq,
            "card_id": card_id,
            "literal": literal,
            "actor_type": actor_type,
            "actor_ref": actor_ref,
            "payload": payload,
            "canonical_bytes": canon,
            "prev_hash": use_prev,
            "row_hash": row_hash,
        }
        if "tenant_path" in spec:
            ev["tenant_path"] = spec["tenant_path"]
        events.append(ev)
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


def _safe_cp_range(events: list[dict]) -> tuple[int, int]:
    seqs = [e["seq"] for e in events if type(e["seq"]) is int and e["seq"] >= 1]
    if seqs:
        return min(seqs), max(seqs)
    return 1, max(1, len(events))


def _build_bundle(
    sign,
    events: list[dict],
    *,
    v2: bool = True,
    include_tenant_cp: bool = True,
    tenant_cp_range: tuple[int, int] | None = None,
    extra_checkpoints: list[dict] | None = None,
) -> dict:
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
        sf, st = _safe_cp_range(card_events)
        checkpoints.append(_sign_cp(
            sign,
            merkle_root(leaves),
            sf,
            st,
            CP_CARD_1 if idx == 0 else CP_CARD_2,
        ))
    if include_tenant_cp and events:
        sf, st = tenant_cp_range if tenant_cp_range is not None else _safe_cp_range(events)
        checkpoints.append(_sign_cp(
            sign,
            tenant_root([e["row_hash"] for e in events]),
            sf,
            st,
            CP_TENANT,
        ))
    if extra_checkpoints:
        checkpoints.extend(extra_checkpoints)
    out: dict = {
        "events": events,
        "card_merkle": card_merkle,
        "checkpoints": checkpoints,
    }
    if v2:
        out["format_version"] = 2
    return out


def _head_of(bundle: dict) -> dict:
    last = bundle["events"][-1]
    return {"seq": last["seq"], "row_hash": last["row_hash"]}


def _write_json_bundle(bundle: dict, path: str) -> None:
    out = copy.deepcopy(bundle)
    for e in out["events"]:
        for key in ("canonical_bytes", "prev_hash", "row_hash"):
            if key in e and isinstance(e[key], bytes):
                e[key] = base64.b64encode(e[key]).decode("ascii")
    for m in out["card_merkle"]:
        if isinstance(m.get("leaf_hash"), bytes):
            m["leaf_hash"] = base64.b64encode(m["leaf_hash"]).decode("ascii")
    for cp in out["checkpoints"]:
        if isinstance(cp.get("root_hash"), bytes):
            cp["root_hash"] = base64.b64encode(cp["root_hash"]).decode("ascii")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, sort_keys=True, indent=2, ensure_ascii=True)
        f.write("\n")


def _layer_from_verdict(verdict: str) -> str | None:
    first = verdict.partition("\n")[0]
    if first.startswith("GREEN"):
        return None
    if first.startswith("UNUSABLE"):
        return "unusable"
    return first.split("[", 1)[1].split("]", 1)[0]


class _EvilInt(int):
    """Non-exact int subclass used to test strict exact-type enforcement."""


class TestIssue3742VerifierSeqGap(unittest.TestCase):
    """[P1] #3742: linked non-contiguous seq jumps and overclaiming tenant checkpoints."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.workdir = tempfile.mkdtemp(prefix="libration-3742-")
        _generate_local_tsa(cls.workdir, digests=WIDE)
        cls.ca_path = os.path.join(cls.workdir, "ca.crt")
        with open(cls.ca_path, "rb") as f:
            cls.ca_pem = f.read()
        cls.sign = staticmethod(local_tsa_signer(cls.workdir))
        brew_ossl3 = "/opt/homebrew/opt/openssl@3/bin/openssl"
        cls.openssl = brew_ossl3 if os.path.isfile(brew_ossl3) else tsa.OPENSSL
        cls._counter = 0

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree(cls.workdir, ignore_errors=True)

    def _next_path(self) -> str:
        type(self)._counter += 1
        return os.path.join(self.workdir, f"case-{type(self)._counter}.json")

    def _verify_all(
        self,
        bundle: dict,
        *,
        head: dict | None = None,
        check_cli: bool = True,
    ):
        path = self._next_path()
        _write_json_bundle(bundle, path)
        in_res = in_tree.verify_export(
            read_export(path),
            trusted_ca_pem=self.ca_pem,
            expected_head=head,
        )
        st_ok, st_verdict = standalone.verify_export(
            path,
            [self.ca_path],
            self.openssl,
            lambda *_a, **_k: None,
            expected_head=head,
        )
        cli_rc: int | None = None
        cli_out = ""
        if check_cli:
            cli_args = [
                sys.executable,
                VERIFIER_CLI,
                path,
                "--ca",
                self.ca_path,
                "--openssl",
                self.openssl,
            ]
            if head is not None and type(head.get("seq")) is int and head["seq"] >= 1:
                cli_args += ["--head", f"{head['seq']}:{head['row_hash'].hex()}"]
            cli = subprocess.run(
                cli_args, capture_output=True, text=True, timeout=60
            )
            cli_rc = cli.returncode
            cli_out = cli.stdout
            diag = (
                f"in_tree=({in_res.ok}, {in_res.failed_layer}, {in_res.detail!r}); "
                f"standalone=({st_ok}, {st_verdict!r}); "
                f"cli=({cli.returncode}, {cli.stdout!r}, {cli.stderr!r})"
            )
            self.assertEqual(cli.stdout, st_verdict + "\n", diag)
            want_rc = 0 if st_ok is True else (2 if st_ok is None else 1)
            self.assertEqual(cli.returncode, want_rc, diag)
        else:
            diag = (
                f"in_tree=({in_res.ok}, {in_res.failed_layer}, {in_res.detail!r}); "
                f"standalone=({st_ok}, {st_verdict!r})"
            )
        self.assertEqual(in_res.ok, bool(st_ok), diag)
        self.assertEqual(in_res.failed_layer, _layer_from_verdict(st_verdict), diag)
        return in_res, st_ok, st_verdict, cli_rc, cli_out, diag

    def test_linked_seq_jump_1_to_5_with_real_tsa_rejected_in_both_and_cli(self):
        """Headline #3742 attack: 2-event linked bundle [seq=1, seq=5] with
        prev_hash=H1 and real CA-signed TSA checkpoint covering 1..5 must FAIL
        [chain] (never full-chain GREEN) in BOTH verifiers and CLI."""
        variants = (
            (
                "v2_card_bearing",
                _build_bundle(
                    self.sign,
                    _build_events([
                        {"seq": 1, "card_id": CARD_A, "payload": {"n": 1}},
                        {"seq": 5, "card_id": CARD_A, "payload": {"n": 5}},
                    ]),
                    v2=True,
                    include_tenant_cp=True,
                ),
            ),
            (
                "v2_card_free",
                _build_bundle(
                    self.sign,
                    _build_events([
                        {"seq": 1, "card_id": None, "payload": {"n": 1}},
                        {"seq": 5, "card_id": None, "payload": {"n": 5}},
                    ]),
                    v2=True,
                    include_tenant_cp=True,
                ),
            ),
            (
                "v1_card_bearing",
                _build_bundle(
                    self.sign,
                    _build_events([
                        {"seq": 1, "card_id": CARD_A, "payload": {"n": 1}},
                        {"seq": 5, "card_id": CARD_A, "payload": {"n": 5}},
                    ]),
                    v2=False,
                    include_tenant_cp=False,
                ),
            ),
            (
                "v2_empty_bytes_genesis",
                _build_bundle(
                    self.sign,
                    _build_events([
                        {"seq": 1, "prev_hash": b"", "card_id": CARD_A, "payload": {"n": 1}},
                        {"seq": 5, "card_id": CARD_A, "payload": {"n": 5}},
                    ]),
                    v2=True,
                    include_tenant_cp=True,
                ),
            ),
        )
        for label, bundle in variants:
            head = _head_of(bundle)
            for pin in (None, head):
                with self.subTest(variant=label, pinned=pin is not None):
                    in_res, st_ok, st_verdict, cli_rc, cli_out, diag = (
                        self._verify_all(bundle, head=pin)
                    )
                    self.assertFalse(in_res.ok, diag)
                    self.assertEqual(in_res.failed_layer, "chain", diag)
                    self.assertIn("non-contiguous", in_res.detail, diag)
                    self.assertIs(st_ok, False, diag)
                    self.assertTrue(st_verdict.startswith("RED [chain]:"), diag)
                    self.assertIn("non-contiguous", st_verdict, diag)
                    self.assertEqual(cli_rc, 1, diag)
                    self.assertTrue(cli_out.startswith("RED [chain]:"), diag)

    def test_linked_seq_jump_with_reversed_json_and_multi_event_gaps_rejected(self):
        """Multi-event chains with linked gaps ([1, 2, 4], [1, 2, 3, 10]) and
        unsorted JSON arrays ([5, 1]) must all fail [chain] in BOTH verifiers."""
        cases = (
            ("gap_1_2_4", [1, 2, 4], False),
            ("gap_1_2_3_10", [1, 2, 3, 10], False),
            ("reversed_json_5_1", [1, 5], True),
        )
        for label, seqs, reverse_json in cases:
            events = _build_events([{"seq": s, "payload": {"n": s}} for s in seqs])
            bundle = _build_bundle(self.sign, events, v2=True, include_tenant_cp=True)
            head = _head_of(bundle)
            if reverse_json:
                bundle["events"].reverse()
            for pin in (None, head):
                with self.subTest(case=label, pinned=pin is not None):
                    in_res, st_ok, st_verdict, cli_rc, _, diag = self._verify_all(
                        bundle, head=pin
                    )
                    self.assertFalse(in_res.ok, diag)
                    self.assertEqual(in_res.failed_layer, "chain", diag)
                    self.assertIs(st_ok, False, diag)
                    self.assertTrue(st_verdict.startswith("RED [chain]:"), diag)
                    self.assertEqual(cli_rc, 1, diag)

    def test_linked_seq_jump_cannot_sneak_through_v2_scoped_tenant_path(self):
        """Even when both events carry valid tenant_paths into a signed tenant
        checkpoint, a hash-linked jump (got_prev == prev with seq != prior + 1)
        must fail [chain] — both from genesis [1 -> 5] and mid-chain [3 -> 5]."""
        # (a) Genesis-rooted linked jump [1, 5] with tenant_path on both events
        ev_gen = _build_events([
            {"seq": 1, "card_id": CARD_A, "payload": {"n": 1}},
            {"seq": 5, "card_id": CARD_A, "payload": {"n": 5}},
        ])
        rh_gen = [e["row_hash"] for e in ev_gen]
        ev_gen[0]["tenant_path"] = _tenant_path(rh_gen, 0)
        ev_gen[1]["tenant_path"] = _tenant_path(rh_gen, 1)
        b_gen = _build_bundle(self.sign, ev_gen, v2=True, include_tenant_cp=True)

        # (b) Mid-chain scoped start at seq=3, then linked jump 3 -> 5 (prev=H3)
        h_prior = hashlib.sha256(b"fictional-predecessor-seq-2").digest()
        ev_mid = _build_events([
            {"seq": 3, "prev_hash": h_prior, "card_id": CARD_A, "payload": {"n": 3}},
            {"seq": 5, "card_id": CARD_A, "payload": {"n": 5}},
        ])
        rh_mid = [e["row_hash"] for e in ev_mid]
        ev_mid[0]["tenant_path"] = _tenant_path(rh_mid, 0)
        ev_mid[1]["tenant_path"] = _tenant_path(rh_mid, 1)
        b_mid = _build_bundle(
            self.sign,
            ev_mid,
            v2=True,
            include_tenant_cp=True,
            tenant_cp_range=(1, 5),
        )

        for label, bundle in (("scoped_genesis_1_to_5", b_gen), ("scoped_mid_3_to_5", b_mid)):
            with self.subTest(case=label):
                in_res, st_ok, st_verdict, cli_rc, _, diag = self._verify_all(
                    bundle, head=_head_of(bundle)
                )
                self.assertFalse(in_res.ok, diag)
                self.assertEqual(in_res.failed_layer, "chain", diag)
                self.assertIs(st_ok, False, diag)
                self.assertTrue(st_verdict.startswith("RED [chain]:"), diag)
                self.assertEqual(cli_rc, 1, diag)

    def test_overclaiming_tenant_checkpoint_seq_to_rejected_even_on_contiguous_chain(self):
        """Fix #2 through the public entry point: a 100% contiguous chain [1, 2]
        passes Layer (b) CHAIN, yet a signed tenant checkpoint claiming seq_from=1,
        seq_to=5 over tenant_root([H1, H2]) must NEVER anchor the tenant chain
        because len(inside) == 2 != 5 - 1 + 1."""
        # (a) Card-free [1, 2] whose ONLY tenant checkpoint claims 1..5 -> must fail [coverage]
        ev_cf = _build_events([
            {"seq": 1, "card_id": None, "payload": {"n": 1}},
            {"seq": 2, "card_id": None, "payload": {"n": 2}},
        ])
        b_cf = _build_bundle(
            self.sign,
            ev_cf,
            v2=True,
            include_tenant_cp=True,
            tenant_cp_range=(1, 5),
        )
        for pin in (None, _head_of(b_cf)):
            with self.subTest(case="card_free_overclaim_1_5", pinned=pin is not None):
                in_res, st_ok, st_verdict, cli_rc, _, diag = self._verify_all(
                    b_cf, head=pin
                )
                self.assertFalse(in_res.ok, diag)
                self.assertEqual(in_res.failed_layer, "coverage", diag)
                self.assertNotIn("anchored: tenant chain", in_res.detail, diag)
                self.assertNotIn("anchored: tenant chain", st_verdict, diag)
                self.assertIs(st_ok, False, diag)
                self.assertEqual(cli_rc, 1, diag)

        # (b) Card-bearing [1, 2] with valid card CP 1..2 + forged overclaiming tenant CP 1..5
        #     Card stays anchored, but forged tenant CP 1..5 must NOT be reported anchored.
        ev_card = _build_events([
            {"seq": 1, "card_id": CARD_A, "payload": {"n": 1}},
            {"seq": 2, "card_id": CARD_A, "payload": {"n": 2}},
        ])
        b_card = _build_bundle(
            self.sign,
            ev_card,
            v2=True,
            include_tenant_cp=True,
            tenant_cp_range=(1, 5),
        )
        in_c, st_c_ok, st_c_v, _, _, diag_c = self._verify_all(
            b_card, head=_head_of(b_card)
        )
        self.assertTrue(in_c.ok, diag_c)
        self.assertTrue(st_c_ok, diag_c)
        self.assertNotIn("anchored: tenant chain", in_c.detail, diag_c)
        self.assertNotIn("anchored: tenant chain", st_c_v, diag_c)

        # (c) Card-free [1, 2] carrying BOTH forged overclaiming CP 1..5 and honest CP 1..2:
        #     verifier must skip 1..5 and anchor strictly 1..2.
        honest_cp = _sign_cp(
            self.sign,
            tenant_root([e["row_hash"] for e in ev_cf]),
            1,
            2,
            CP_TENANT_2,
        )
        b_both = _build_bundle(
            self.sign,
            ev_cf,
            v2=True,
            include_tenant_cp=True,
            tenant_cp_range=(1, 5),
            extra_checkpoints=[honest_cp],
        )
        in_b, st_b_ok, st_b_v, cli_b_rc, _, diag_b = self._verify_all(
            b_both, head=_head_of(b_both)
        )
        self.assertTrue(in_b.ok, diag_b)
        self.assertTrue(st_b_ok, diag_b)
        self.assertEqual(cli_b_rc, 0, diag_b)
        for text in (in_b.detail, st_b_v):
            self.assertIn("anchored: tenant chain seq 1..2 at ", text, diag_b)
            self.assertNotIn("seq 1..5", text, diag_b)

    def test_tenant_prefix_root_direct_defense_in_depth_both_verifiers(self):
        """Directly test `_tenant_prefix_root` in BOTH verifiers (as if Layer (b)
        were bypassed): gaps, overclaiming/huge `to`, duplicate seqs matching
        `to - first + 1`, out-of-order seqs, pre-first seqs, bool/int-subclass/
        non-int seqs, and malformed rows must all return None."""
        h1 = hashlib.sha256(b"fictional-h1").digest()
        h2 = hashlib.sha256(b"fictional-h2").digest()
        h3 = hashlib.sha256(b"fictional-h3").digest()
        h4 = hashlib.sha256(b"fictional-h4").digest()
        h5 = hashlib.sha256(b"fictional-h5").digest()

        def evs(pairs):
            return [{"seq": s, "row_hash": h} for s, h in pairs]

        reject_cases = (
            ("gap_1_5", evs([(1, h1), (5, h5)]), 1, 5),
            ("gap_1_2_4", evs([(1, h1), (2, h2), (4, h4)]), 1, 4),
            ("overclaim_1_2_to_5", evs([(1, h1), (2, h2)]), 1, 5),
            ("huge_to_no_oom", evs([(1, h1), (2, h2)]), 1, (1 << 63) - 1),
            ("dup_seq_same_len_1_2_2_3_to_4", evs([(1, h1), (2, h2), (2, h3), (3, h4)]), 1, 4),
            ("dup_seq_at_end_1_2_2_to_2", evs([(1, h1), (2, h2), (2, h3)]), 1, 2),
            ("out_of_order_1_3_2", evs([(1, h1), (3, h3), (2, h2)]), 1, 3),
            ("out_of_order_past_to_1_4_2", evs([(1, h1), (4, h4), (2, h2)]), 1, 2),
            ("pre_first_0_1_2_to_3", evs([(0, h1), (1, h2), (2, h3)]), 1, 3),
            ("bool_seq_true", evs([(True, h1)]), 1, 1),
            ("bool_first", evs([(1, h1)]), True, 1),
            ("bool_to", evs([(1, h1)]), 1, True),
            ("int_subclass_seq", evs([(_EvilInt(1), h1)]), 1, 1),
            ("int_subclass_first", evs([(1, h1)]), _EvilInt(1), 1),
            ("int_subclass_to", evs([(1, h1)]), 1, _EvilInt(1)),
            ("str_seq", evs([("1", h1)]), 1, 1),
            ("float_seq", evs([(1.0, h1)]), 1, 1),
            ("mixed_trailing_bool", evs([(1, h1), (2, h2), (True, h3)]), 1, 2),
            ("to_less_than_first", evs([(1, h1)]), 2, 1),
            ("first_zero", evs([(0, h1)]), 0, 0),
            ("empty_events", [], 1, 1),
            ("short_row_hash", [{"seq": 1, "row_hash": b"\x00" * 16}], 1, 1),
            ("non_list_events", "not-a-list", 1, 1),
        )
        for vname, fn in (
            ("in_tree", in_tree._tenant_prefix_root),
            ("standalone", standalone._tenant_prefix_root),
        ):
            for label, events, first, to in reject_cases:
                with self.subTest(verifier=vname, case=label):
                    self.assertIsNone(fn(events, first, to))
            # Positive controls
            self.assertEqual(
                fn(evs([(1, h1)]), 1, 1),
                tenant_root([h1]),
                vname,
            )
            self.assertEqual(
                fn(evs([(1, h1), (2, h2), (3, h3)]), 1, 3),
                tenant_root([h1, h2, h3]),
                vname,
            )
            self.assertEqual(
                fn(evs([(1, h1), (2, h2), (3, h3), (4, h4)]), 1, 2),
                tenant_root([h1, h2]),
                vname,
            )

    def test_bool_int_subclass_and_non_int_seq_rejected(self):
        """bool, float, None, and non-exact int subclass seqs are refused in
        BOTH verifiers without certifying GREEN."""
        json_cases = (
            ("bool_true_to_5", [True, 5], "chain"),
            ("bool_false_to_5", [False, 5], "chain"),
            ("int1_to_bool_true", [1, True], "chain"),
            ("bool_true_to_2", [True, 2], "chain"),
            ("float_1_to_5", [1.0, 5], "chain"),
            ("int1_to_float_5", [1, 5.0], "chain"),
            ("none_and_5", [None, 5], "unusable"),
        )
        for label, seqs, expected_layer in json_cases:
            with self.subTest(case=label):
                events = _build_events([{"seq": s, "payload": {"i": i}} for i, s in enumerate(seqs)])
                bundle = _build_bundle(self.sign, events, v2=True, include_tenant_cp=True)
                in_res, st_ok, st_verdict, _, _, diag = self._verify_all(bundle)
                self.assertFalse(in_res.ok, diag)
                self.assertEqual(in_res.failed_layer, expected_layer, diag)
                if expected_layer == "unusable":
                    self.assertIsNone(st_ok, diag)
                else:
                    self.assertIs(st_ok, False, diag)
                self.assertEqual(_layer_from_verdict(st_verdict), expected_layer, diag)

        # Direct in-memory int subclass (cannot travel via JSON; tests in-tree exact typing)
        for label, seqs in (
            ("subclass_1_2", [_EvilInt(1), _EvilInt(2)]),
            ("subclass_1_5", [_EvilInt(1), _EvilInt(5)]),
        ):
            with self.subTest(in_memory_case=label):
                events = _build_events([{"seq": int(s), "payload": {"i": i}} for i, s in enumerate(seqs)])
                bundle = _build_bundle(self.sign, events, v2=True, include_tenant_cp=True)
                for ev, s in zip(bundle["events"], seqs):
                    ev["seq"] = s
                in_res = in_tree.verify_export(bundle, trusted_ca_pem=self.ca_pem)
                self.assertFalse(in_res.ok, in_res)
                self.assertEqual(in_res.failed_layer, "unusable", in_res)

    def test_legitimate_full_chain_and_scoped_gapped_bundles_preserved(self):
        """Regression controls: contiguous full-chain v1/v2 bundles and
        legitimate v2 SCOPED bundles with real hash-chain gaps ([1, 3, 5],
        mixed [1, 2, 4, 5], and mid-chain [3, 4, 6]) remain GREEN / SCOPED."""
        # 1. Full-chain v2 with cards + card-free events
        full_events = _build_events([
            {"seq": 1, "card_id": CARD_A, "payload": {"n": 1}},
            {"seq": 2, "card_id": CARD_A, "payload": {"n": 2}},
            {"seq": 3, "card_id": None, "payload": {"n": 3}},
            {"seq": 4, "card_id": CARD_A, "payload": {"n": 4}},
            {"seq": 5, "card_id": CARD_A, "payload": {"n": 5}},
            {"seq": 6, "card_id": CARD_B, "payload": {"n": 6}},
        ])
        full_v2 = _build_bundle(self.sign, full_events, v2=True, include_tenant_cp=True)
        in_f, st_f_ok, st_f_v, cli_f_rc, _, diag_f = self._verify_all(
            full_v2, head=_head_of(full_v2)
        )
        self.assertTrue(in_f.ok, diag_f)
        self.assertTrue(st_f_ok, diag_f)
        self.assertEqual(cli_f_rc, 0, diag_f)
        self.assertNotIn("SCOPED", in_f.detail, diag_f)
        self.assertTrue(st_f_v.startswith("GREEN:"), diag_f)
        self.assertIn("anchored: tenant chain seq 1..6 at ", in_f.detail, diag_f)

        # 2. Full-chain v1 contiguous bundle
        v1_events = _build_events([
            {"seq": 1, "card_id": CARD_A, "payload": {"n": 1}},
            {"seq": 2, "card_id": CARD_A, "payload": {"n": 2}},
            {"seq": 3, "card_id": CARD_A, "payload": {"n": 3}},
        ])
        full_v1 = _build_bundle(self.sign, v1_events, v2=False, include_tenant_cp=False)
        in_v1, st_v1_ok, st_v1_v, cli_v1_rc, _, diag_v1 = self._verify_all(
            full_v1, head=_head_of(full_v1)
        )
        self.assertTrue(in_v1.ok, diag_v1)
        self.assertTrue(st_v1_ok, diag_v1)
        self.assertEqual(cli_v1_rc, 0, diag_v1)
        self.assertTrue(st_v1_v.startswith("GREEN:"), diag_v1)

        # 3. Legitimate v2 SCOPED bundle mixing contiguous runs + real gap: [1, 2, 4, 5]
        all_rh = [e["row_hash"] for e in full_events]
        scoped_mixed = []
        for idx in (0, 1, 3, 4):
            ev = copy.deepcopy(full_events[idx])
            ev["tenant_path"] = _tenant_path(all_rh, idx)
            scoped_mixed.append(ev)
        leaves_a = [leaf_hash(e["row_hash"]) for e in scoped_mixed]
        b_scoped_mixed = {
            "format_version": 2,
            "events": scoped_mixed,
            "card_merkle": [
                {"card_id": CARD_A, "event_id": e["event_id"], "leaf_hash": lf}
                for e, lf in zip(scoped_mixed, leaves_a)
            ],
            "checkpoints": [
                _sign_cp(self.sign, merkle_root(leaves_a), 1, 5, CP_CARD_1),
                _sign_cp(self.sign, tenant_root(all_rh), 1, 6, CP_TENANT),
            ],
        }
        in_sm, st_sm_ok, st_sm_v, cli_sm_rc, _, diag_sm = self._verify_all(
            b_scoped_mixed, head=_head_of(b_scoped_mixed)
        )
        self.assertTrue(in_sm.ok, diag_sm)
        self.assertTrue(st_sm_ok, diag_sm)
        self.assertEqual(cli_sm_rc, 0, diag_sm)
        self.assertTrue(in_sm.detail.startswith("SCOPED proof"), diag_sm)
        self.assertTrue(st_sm_v.startswith("GREEN (SCOPED):"), diag_sm)

        # 4. Legitimate v2 SCOPED mid-chain bundle with consecutive run + gap: [3, 4, 6]
        mid_chain = _build_events([
            {"seq": 1, "card_id": CARD_A, "payload": {"n": 1}},
            {"seq": 2, "card_id": CARD_A, "payload": {"n": 2}},
            {"seq": 3, "card_id": CARD_B, "payload": {"n": 3}},
            {"seq": 4, "card_id": CARD_B, "payload": {"n": 4}},
            {"seq": 5, "card_id": CARD_A, "payload": {"n": 5}},
            {"seq": 6, "card_id": CARD_B, "payload": {"n": 6}},
        ])
        mid_rh = [e["row_hash"] for e in mid_chain]
        scoped_b = []
        for idx in (2, 3, 5):
            ev = copy.deepcopy(mid_chain[idx])
            ev["tenant_path"] = _tenant_path(mid_rh, idx)
            scoped_b.append(ev)
        leaves_b = [leaf_hash(e["row_hash"]) for e in scoped_b]
        b_scoped_mid = {
            "format_version": 2,
            "events": scoped_b,
            "card_merkle": [
                {"card_id": CARD_B, "event_id": e["event_id"], "leaf_hash": lf}
                for e, lf in zip(scoped_b, leaves_b)
            ],
            "checkpoints": [
                _sign_cp(self.sign, merkle_root(leaves_b), 3, 6, CP_CARD_2),
                _sign_cp(self.sign, tenant_root(mid_rh), 1, 6, CP_TENANT),
            ],
        }
        in_mb, st_mb_ok, st_mb_v, cli_mb_rc, _, diag_mb = self._verify_all(
            b_scoped_mid, head=_head_of(b_scoped_mid)
        )
        self.assertTrue(in_mb.ok, diag_mb)
        self.assertTrue(st_mb_ok, diag_mb)
        self.assertEqual(cli_mb_rc, 0, diag_mb)
        self.assertTrue(in_mb.detail.startswith("SCOPED proof"), diag_mb)
        self.assertTrue(st_mb_v.startswith("GREEN (SCOPED):"), diag_mb)

        # 5. A caller's own `run` gets every openssl call and changes no answer.
        real = subprocess.run
        for bundle, answer in ((full_v2, in_f), (full_v1, in_v1), (b_scoped_mixed, in_sm)):
            run = mock.Mock(side_effect=real)
            with mock.patch.object(subprocess, "run", side_effect=AssertionError("not by `run`")):
                self.assertEqual(answer, in_tree.verify_export(
                    bundle, trusted_ca_pem=self.ca_pem, expected_head=_head_of(bundle), run=run))
            run.assert_called()


if __name__ == "__main__":
    unittest.main()
