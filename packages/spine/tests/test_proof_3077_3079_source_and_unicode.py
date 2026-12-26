r"""Regression tests for #3077 and #3079 across proof/export.py,
proof/verify.py, and standalone verifier/verify_libration_export.py.

All tests are zero-DB, use real OpenSSL RFC-3161 TSA tokens, and drive
public entry points (including head-pinned bundles) for BOTH verifiers plus
`read_export()`.

Failure modes covered:
  #3077 — `_verify_leaf_sources()` fail-closed enforcement (migration 0145):
    1. Non-dict `payload` (`None`, `list`, `str`, `int`, `bool`) on
       `verification.class_selected` fails closed (`RED [source]`), even
       when head-pinned.
    2. Non-dict `payload` (`None`, `list`, `str`, `int`, `bool`) on
       `verification.confirmed` fails closed (`RED [source]`), even when
       head-pinned.
    3. Leaked `_leaf_source_staging_id` on `verification.class_selected`
       (marked v1, unmarked legacy machine, and ratified; string or `None`
       value) fails closed (`RED [source]`), even when head-pinned.
    4. Leaked `_class_selection_staging_id` on `verification.confirmed`
       (string or `None` value, alongside marked or unmarked selection)
       fails closed (`RED [source]`), even when head-pinned.
    5. Clean `verification.class_selected` + `verification.confirmed` (and
       unrelated events with non-dict payloads) remain `GREEN`.

  #3079 — RFC-8259 Unicode scalar & PostgreSQL NUL-byte hygiene:
    6. Lone UTF-16 surrogates (`\uD800`, `\uDBFF`, `\uDC00`, `\uDFFF`,
       reversed `\uDC00\uD800`, high+ASCII `\uD800a`) and NUL bytes (`\x00`,
       `"a\x00b"`) are rejected across EVERY event string column
       (`tenant_id`, `card_id`, `event_id`, `literal`, `actor_type`,
       `actor_ref`) — even with re-derived canonical bytes, valid TSA
       checkpoints, and pinned head — in `read_export()` (`ValueError`),
       `proof/verify.py::verify_export()` (`unusable`), and standalone
       `verifier/verify_libration_export.py::verify_export()` (`UNUSABLE`).
    7. Same rejection recursively across nested `payload` keys and string
       values (and bare-string `payload`), `card_merkle`, `checkpoints`
       (`checkpoint_id` even beside a valid checkpoint), and top-level
       metadata keys/values.
    8. Direct `_canonical()` / `canonical()` calls refuse lone surrogates
       and NUL bytes with `ValueError`.
    9. Valid non-ASCII Unicode (accented Latin, CJK, astral emoji in both
       literal UTF-8 and valid `\uD83D\uDE00` surrogate-pair JSON escape,
       plus literal ASCII text mentioning `\\ud800`/`\\u0000`) passes
       `GREEN` across all three entry points, even when head-pinned.
   10. Cyclic containers (dict/list/tuple-list) and depth-30 shared-reference
       DAGs complete in linear time without hanging (`_find_string_defect`,
       `_too_deep`, `_canonical`, `verify_export`, and standalone twins).
   11. `str`/`dict`/`list`/`tuple` subclass spoofing (`EvilEncodeStr`,
       `EvilContainsStr`, `EvilDict`, `EvilList`, `EvilTuple`) cannot bypass
       surrogate/NUL checks.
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
import time
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.spine.proof.export import read_export  # noqa: E402
from packages.spine.proof.verify import (  # noqa: E402
    _canonical as in_tree_canonical,
    _find_string_defect as in_tree_find_string_defect,
    _too_deep as in_tree_too_deep,
    verify_export,
)
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_digest,
    local_tsa_signer,
    make_query,
    tenant_root,
)
from packages.spine.store.merkle import leaf_hash, merkle_root  # noqa: E402
from verifier import verify_libration_export as standalone  # noqa: E402

VERIFIER_CLI = str(ROOT / "verifier" / "verify_libration_export.py")

# Fictional UUIDs reserved for #3077 / #3079 regression tests.
T_3077 = "00000000-0000-4000-8000-00000030770a"
CARD_A = "00000000-0000-4000-8000-0000003077a1"
STAGING_UUID = "00000000-0000-4000-8000-0000003077ff"
CP_UUID_1 = "00000000-0000-4000-8000-0000003077c1"
CP_UUID_2 = "00000000-0000-4000-8000-0000003077c2"


def _make_tsa(workdir: str, days: int = 2) -> None:
    def run(*args: str) -> None:
        subprocess.run(
            ["openssl", *args], check=True, capture_output=True,
            cwd=workdir, timeout=30,
        )

    run("req", "-x509", "-newkey", "rsa:2048", "-keyout", "ca.key",
        "-out", "ca.crt", "-days", str(days), "-nodes", "-subj",
        "/CN=Libration 3077 3079 Test CA")
    run("req", "-newkey", "rsa:2048", "-keyout", "tsa.key",
        "-out", "tsa.csr", "-nodes", "-subj",
        "/CN=Libration 3077 3079 Test TSA")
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


def _raw_canon(envelope: dict) -> bytes:
    """Deliberately unvalidated JSON serialization used only to craft
    adversarial test bundles (including lone surrogates / NUL bytes)."""
    return json.dumps(
        envelope, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
    ).encode("ascii")


def _build_events(specs: list[dict]) -> list[dict]:
    events: list[dict] = []
    prev: bytes | None = None
    for idx, spec in enumerate(specs, start=1):
        seq = spec.get("seq", idx)
        tenant_id = spec.get("tenant_id", T_3077)
        card_id = spec.get("card_id", CARD_A)
        event_id = spec.get("event_id", f"ev-3077-{idx}")
        literal = spec["literal"]
        actor_type = spec.get("actor_type", "human")
        actor_ref = spec.get("actor_ref", "operator@example.edu")
        payload = spec["payload"]
        canon = _raw_canon({
            "tenant_id": tenant_id,
            "seq": seq,
            "card_id": card_id,
            "literal": literal,
            "actor": {"type": actor_type, "ref": actor_ref},
            "payload": payload,
        })
        row_hash = hashlib.sha256((prev or b"") + canon).digest()
        events.append({
            "event_id": event_id,
            "tenant_id": tenant_id,
            "seq": seq,
            "card_id": card_id,
            "literal": literal,
            "actor_type": actor_type,
            "actor_ref": actor_ref,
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


def _build_v2_bundle(sign, events: list[dict], *, extra_top: dict | None = None,
                     extra_checkpoints: list[dict] | None = None,
                     extra_merkle: list[dict] | None = None) -> dict:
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
            CP_UUID_1 if idx == 0 else f"card-{idx}",
        ))
    if extra_merkle:
        card_merkle.extend(extra_merkle)
    checkpoints.append(_sign_cp(
        sign, tenant_root([e["row_hash"] for e in events]),
        events[0]["seq"], events[-1]["seq"],
        CP_UUID_2,
    ))
    if extra_checkpoints:
        checkpoints.extend(extra_checkpoints)
    bundle = {
        "format_version": 2,
        "events": events,
        "card_merkle": card_merkle,
        "checkpoints": checkpoints,
    }
    if extra_top:
        bundle.update(extra_top)
    return bundle


def _write_raw_bundle_json(bundle: dict, path: str, *,
                           ensure_ascii: bool = True) -> None:
    out = copy.deepcopy(bundle)
    for e in out["events"]:
        for key in ("canonical_bytes", "prev_hash", "row_hash"):
            if e[key] is not None:
                e[key] = base64.b64encode(e[key]).decode("ascii")
    for m in out["card_merkle"]:
        if isinstance(m.get("leaf_hash"), bytes):
            m["leaf_hash"] = base64.b64encode(m["leaf_hash"]).decode("ascii")
    for cp in out["checkpoints"]:
        if isinstance(cp.get("root_hash"), bytes):
            cp["root_hash"] = base64.b64encode(cp["root_hash"]).decode("ascii")
    text = json.dumps(out, sort_keys=True, indent=2, ensure_ascii=ensure_ascii)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text + "\n")


def _layer_from_verdict(verdict: str) -> str | None:
    first = verdict.partition("\n")[0]
    if first.startswith("GREEN"):
        return None
    if first.startswith("UNUSABLE"):
        return "unusable"
    return first.split("[", 1)[1].split("]", 1)[0]


def _head_of(bundle: dict) -> dict:
    last = bundle["events"][-1]
    return {"seq": last["seq"], "row_hash": last["row_hash"]}


class _ProofTestBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.workdir = tempfile.mkdtemp(prefix="libration-3077-3079-")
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

    def _next_path(self, suffix: str = ".json") -> str:
        type(self)._counter += 1
        return os.path.join(self.workdir, f"case-{type(self)._counter}{suffix}")

    def _run_standalone(self, path: str, *, head: dict | None = None):
        st_ok, st_verdict = standalone.verify_export(
            path, [self.ca_path], self.openssl, lambda *_a, **_k: None,
            expected_head=head,
        )
        cli_args = [sys.executable, VERIFIER_CLI, path, "--ca", self.ca_path,
                    "--openssl", self.openssl]
        if head is not None:
            cli_args += ["--head", f"{head['seq']}:{head['row_hash'].hex()}"]
        cli = subprocess.run(cli_args, capture_output=True, text=True, timeout=60)
        if cli.returncode != 2 or "OpenSSL 3.x" not in cli.stdout:
            self.assertEqual(cli.stdout, st_verdict + "\n")
            want_rc = 0 if st_ok is True else (2 if st_ok is None else 1)
            self.assertEqual(cli.returncode, want_rc)
        return st_ok, st_verdict

    def _verify_both_from_file(self, bundle: dict, *, head: dict | None = None,
                               ensure_ascii: bool = True):
        path = self._next_path()
        _write_raw_bundle_json(bundle, path, ensure_ascii=ensure_ascii)
        loaded = read_export(path)
        in_res = verify_export(loaded, trusted_ca_pem=self.ca_pem,
                               expected_head=head)
        st_ok, st_verdict = self._run_standalone(path, head=head)
        diag = (f"in-tree=({in_res.ok}, {in_res.failed_layer}, {in_res.detail!r}); "
                f"standalone=({st_ok}, {st_verdict!r})")
        self.assertEqual(in_res.ok, bool(st_ok), diag)
        self.assertEqual(in_res.failed_layer, _layer_from_verdict(st_verdict), diag)
        return in_res, st_verdict, diag


class TestIssue3077LeafSourceHardening(_ProofTestBase):
    """#3077: _verify_leaf_sources() fails closed on non-dict payloads and
    migration 0145 staging-link leaks on verification.class_selected and
    verification.confirmed (both unpinned and head-pinned)."""

    def _route_spec(self) -> dict:
        return {
            "literal": "route.resolved",
            "actor_type": "system_job",
            "actor_ref": "routing.engine",
            "payload": {
                "issue_class": "access.entrance",
                "issue_class_run": "run-3077-01",
            },
        }

    def _clean_marked_selection_spec(self) -> dict:
        return {
            "literal": "verification.class_selected",
            "actor_type": "human",
            "actor_ref": "operator@example.edu",
            "payload": {
                "class": "operator_attestation",
                "leaf": "access.entrance",
                "leaf_source": "machine",
                "leaf_proof_version": 1,
                "leaf_seq": 1,
                "issue_class_run": "run-3077-01",
            },
        }

    def _clean_confirmed_spec(self) -> dict:
        return {
            "literal": "verification.confirmed",
            "actor_type": "human",
            "actor_ref": "operator@example.edu",
            "payload": {
                "class": "operator_attestation",
                "outcome": "confirmed",
            },
        }

    def test_clean_marked_selection_and_confirmation_pass_green(self):
        events = _build_events([
            self._route_spec(),
            self._clean_marked_selection_spec(),
            self._clean_confirmed_spec(),
        ])
        bundle = _build_v2_bundle(self.sign, events)
        for head in (None, _head_of(bundle)):
            with self.subTest(head_pinned=head is not None):
                in_res, st_verdict, diag = self._verify_both_from_file(bundle, head=head)
                self.assertTrue(in_res.ok, diag)
                self.assertIn("verified source: operator_attestation seq 2 uses routing seq 1",
                              in_res.detail, diag)
                self.assertIn("verified source: operator_attestation seq 2 uses routing seq 1",
                              st_verdict, diag)

    def test_clean_unmarked_legacy_selection_and_generic_non_dict_payload_pass_green(self):
        events = _build_events([
            self._route_spec(),
            {
                "literal": "notice.approved",
                "actor_type": "human",
                "actor_ref": "dean@example.edu",
                "payload": ["non-dict-generic-payload"],
            },
            {
                "literal": "verification.class_selected",
                "actor_type": "human",
                "actor_ref": "operator@example.edu",
                "payload": {
                    "class": "operator_attestation",
                    "leaf": "access.entrance",
                    "leaf_source": "machine",
                },
            },
            self._clean_confirmed_spec(),
        ])
        bundle = _build_v2_bundle(self.sign, events)
        in_res, _st_verdict, diag = self._verify_both_from_file(
            bundle, head=_head_of(bundle),
        )
        self.assertTrue(in_res.ok, diag)

    def test_non_dict_payload_on_class_selected_fails_source(self):
        bad_payloads = [
            ("none", None),
            ("list", ["operator_attestation"]),
            ("str", "operator_attestation"),
            ("int", 1),
            ("bool", True),
        ]
        for label, bad_payload in bad_payloads:
            events = _build_events([
                self._route_spec(),
                {
                    "literal": "verification.class_selected",
                    "actor_type": "human",
                    "actor_ref": "operator@example.edu",
                    "payload": bad_payload,
                },
            ])
            bundle = _build_v2_bundle(self.sign, events)
            for head in (None, _head_of(bundle)):
                with self.subTest(payload_type=label, head_pinned=head is not None):
                    in_res, st_verdict, diag = self._verify_both_from_file(
                        bundle, head=head,
                    )
                    self.assertFalse(in_res.ok, diag)
                    self.assertEqual(in_res.failed_layer, "source", diag)
                    self.assertTrue(st_verdict.startswith("RED [source]:"), diag)

    def test_non_dict_payload_on_confirmed_fails_source(self):
        bad_payloads = [
            ("none", None),
            ("list", ["confirmed"]),
            ("str", "confirmed"),
            ("int", 1),
            ("bool", False),
        ]
        for label, bad_payload in bad_payloads:
            events = _build_events([
                self._route_spec(),
                self._clean_marked_selection_spec(),
                {
                    "literal": "verification.confirmed",
                    "actor_type": "human",
                    "actor_ref": "operator@example.edu",
                    "payload": bad_payload,
                },
            ])
            bundle = _build_v2_bundle(self.sign, events)
            for head in (None, _head_of(bundle)):
                with self.subTest(payload_type=label, head_pinned=head is not None):
                    in_res, st_verdict, diag = self._verify_both_from_file(
                        bundle, head=head,
                    )
                    self.assertFalse(in_res.ok, diag)
                    self.assertEqual(in_res.failed_layer, "source", diag)
                    self.assertTrue(st_verdict.startswith("RED [source]:"), diag)

    def test_leaked_leaf_source_staging_id_on_class_selected_fails_source(self):
        variants = [
            ("marked_uuid", {
                "class": "operator_attestation",
                "leaf": "access.entrance",
                "leaf_source": "machine",
                "leaf_proof_version": 1,
                "leaf_seq": 1,
                "issue_class_run": "run-3077-01",
                "_leaf_source_staging_id": STAGING_UUID,
            }),
            ("marked_null_value", {
                "class": "reporter_ride_back",
                "leaf": "access.entrance",
                "leaf_source": "machine",
                "leaf_proof_version": 1,
                "leaf_seq": 1,
                "issue_class_run": "run-3077-01",
                "_leaf_source_staging_id": None,
            }),
            ("unmarked_legacy_machine", {
                "class": "operator_attestation",
                "leaf": "access.entrance",
                "leaf_source": "machine",
                "_leaf_source_staging_id": STAGING_UUID,
            }),
            ("ratified_selection", {
                "class": "operator_attestation",
                "leaf": "access.entrance",
                "leaf_source": "ratified",
                "_leaf_source_staging_id": STAGING_UUID,
            }),
        ]
        for label, payload in variants:
            events = _build_events([
                self._route_spec(),
                {
                    "literal": "verification.class_selected",
                    "actor_type": "human",
                    "actor_ref": "operator@example.edu",
                    "payload": payload,
                },
            ])
            bundle = _build_v2_bundle(self.sign, events)
            for head in (None, _head_of(bundle)):
                with self.subTest(variant=label, head_pinned=head is not None):
                    in_res, st_verdict, diag = self._verify_both_from_file(
                        bundle, head=head,
                    )
                    self.assertFalse(in_res.ok, diag)
                    self.assertEqual(in_res.failed_layer, "source", diag)
                    self.assertTrue(st_verdict.startswith("RED [source]:"), diag)
                    self.assertIn("_leaf_source_staging_id", in_res.detail, diag)
                    self.assertIn("_leaf_source_staging_id", st_verdict, diag)

    def test_leaked_class_selection_staging_id_on_confirmed_fails_source(self):
        variants = [
            ("uuid_with_marked_selection", self._clean_marked_selection_spec(), STAGING_UUID),
            ("null_with_marked_selection", self._clean_marked_selection_spec(), None),
            ("uuid_with_unmarked_selection", {
                "literal": "verification.class_selected",
                "actor_type": "human",
                "actor_ref": "operator@example.edu",
                "payload": {
                    "class": "operator_attestation",
                    "leaf": "access.entrance",
                    "leaf_source": "machine",
                },
            }, STAGING_UUID),
        ]
        for label, selection_spec, leaked_value in variants:
            events = _build_events([
                self._route_spec(),
                selection_spec,
                {
                    "literal": "verification.confirmed",
                    "actor_type": "human",
                    "actor_ref": "operator@example.edu",
                    "payload": {
                        "class": "operator_attestation",
                        "outcome": "confirmed",
                        "_class_selection_staging_id": leaked_value,
                    },
                },
            ])
            bundle = _build_v2_bundle(self.sign, events)
            for head in (None, _head_of(bundle)):
                with self.subTest(variant=label, head_pinned=head is not None):
                    in_res, st_verdict, diag = self._verify_both_from_file(
                        bundle, head=head,
                    )
                    self.assertFalse(in_res.ok, diag)
                    self.assertEqual(in_res.failed_layer, "source", diag)
                    self.assertTrue(st_verdict.startswith("RED [source]:"), diag)
                    self.assertIn("_class_selection_staging_id", in_res.detail, diag)
                    self.assertIn("_class_selection_staging_id", st_verdict, diag)


class TestIssue3079SurrogateAndNulHygiene(_ProofTestBase):
    """#3079: Reject lone UTF-16 surrogates (U+D800..U+DFFF) and NUL bytes
    (\\x00) across read_export(), proof/verify.py, and standalone
    verifier/verify_libration_export.py, while allowing valid non-ASCII UTF-8
    and astral emoji."""

    BAD_STRINGS = [
        ("high_surrogate_d800", f"bad-{chr(0xD800)}-text"),
        ("high_surrogate_dbff", chr(0xDBFF)),
        ("low_surrogate_dc00", chr(0xDC00)),
        ("low_surrogate_dfff", f"tail{chr(0xDFFF)}"),
        ("reversed_surrogate_pair", chr(0xDC00) + chr(0xD800)),
        ("high_followed_by_ascii", chr(0xD800) + "a"),
        ("nul_byte_only", "\x00"),
        ("nul_byte_embedded", "prefix\x00suffix"),
    ]

    def _assert_rejected_everywhere(self, bundle: dict, *, label: str) -> None:
        path = self._next_path()
        _write_raw_bundle_json(bundle, path, ensure_ascii=True)
        head = _head_of(bundle)

        # 1. read_export() refuses the malformed JSON file.
        with self.assertRaises(ValueError, msg=f"{label}: read_export must raise ValueError"):
            read_export(path)

        # 2. proof/verify.py refuses in-memory dicts directly (pinned & unpinned).
        for pin in (None, head):
            in_res = verify_export(bundle, trusted_ca_pem=self.ca_pem,
                                   expected_head=pin)
            self.assertFalse(
                in_res.ok,
                f"{label} (pinned={pin is not None}): in-tree verify_export must not pass",
            )
            self.assertEqual(
                in_res.failed_layer, "unusable",
                f"{label} (pinned={pin is not None}): got {in_res}",
            )

        # 3. standalone verifier refuses the file (pinned & unpinned) with parity.
        for pin in (None, head):
            st_ok, st_verdict = self._run_standalone(path, head=pin)
            self.assertIsNone(
                st_ok,
                f"{label} (pinned={pin is not None}): standalone got ({st_ok}, {st_verdict!r})",
            )
            self.assertTrue(
                st_verdict.startswith("UNUSABLE:"),
                f"{label} (pinned={pin is not None}): standalone verdict={st_verdict!r}",
            )
            in_res = verify_export(bundle, trusted_ca_pem=self.ca_pem,
                                   expected_head=pin)
            self.assertEqual(st_verdict, f"UNUSABLE: {in_res.detail}")

    def test_event_string_columns_reject_surrogates_and_nul(self):
        columns = ("tenant_id", "card_id", "event_id", "literal", "actor_type", "actor_ref")
        samples = [
            ("high_surrogate", f"x{chr(0xD800)}y"),
            ("low_surrogate", f"x{chr(0xDC00)}y"),
            ("reversed_pair", chr(0xDC00) + chr(0xD800)),
            ("nul_byte", "x\x00y"),
        ]
        for col in columns:
            for bad_name, bad_val in samples:
                spec = {
                    "literal": "notice.approved",
                    "actor_type": "human",
                    "actor_ref": "operator@example.edu",
                    "payload": {"note": "clean"},
                }
                spec[col] = bad_val
                events = _build_events([spec])
                bundle = _build_v2_bundle(self.sign, events)
                with self.subTest(column=col, defect=bad_name):
                    self._assert_rejected_everywhere(bundle, label=f"{col}/{bad_name}")

    def test_nested_payload_keys_and_values_reject_all_bad_forms(self):
        for bad_name, bad_val in self.BAD_STRINGS:
            payload_shapes = [
                ("top_value", {"note": bad_val}),
                ("deep_nested_value", {"a": {"b": [{"c": bad_val}]}}),
                ("top_key", {bad_val: "clean"}),
                ("deep_nested_key", {"a": [{"b": {bad_val: 1}}]}),
                ("bare_string_payload", bad_val),
            ]
            for shape_name, payload in payload_shapes:
                events = _build_events([{
                    "literal": "notice.approved",
                    "actor_type": "human",
                    "actor_ref": "operator@example.edu",
                    "payload": payload,
                }])
                bundle = _build_v2_bundle(self.sign, events)
                with self.subTest(defect=bad_name, shape=shape_name):
                    self._assert_rejected_everywhere(
                        bundle, label=f"payload.{shape_name}/{bad_name}",
                    )

    def test_checkpoints_merkle_and_top_level_metadata_reject_surrogates_and_nul(self):
        base_events = _build_events([{
            "literal": "notice.approved",
            "actor_type": "human",
            "actor_ref": "operator@example.edu",
            "payload": {"note": "clean"},
        }])
        for bad_name, bad_val in (
            ("lone_surrogate", f"meta-{chr(0xD800)}"),
            ("reversed_pair", chr(0xDC00) + chr(0xD800)),
            ("nul_byte", "meta\x00tail"),
        ):
            # 1. Malicious checkpoint_id alongside valid checkpoints
            cp_bundle = _build_v2_bundle(
                self.sign, base_events,
                extra_checkpoints=[{
                    "checkpoint_id": bad_val,
                    "root_hash": b"\x11" * 32,
                    "tsa1_ref": base64.b64encode(b"junk").decode("ascii"),
                    "seq_from": 1,
                    "seq_to": 1,
                }],
            )
            with self.subTest(location="checkpoint_id", defect=bad_name):
                self._assert_rejected_everywhere(cp_bundle, label=f"checkpoint/{bad_name}")

            # 2. Malicious extra card_merkle entry
            merkle_bundle = _build_v2_bundle(
                self.sign, base_events,
                extra_merkle=[{
                    "card_id": CARD_A,
                    "event_id": bad_val,
                    "leaf_hash": b"\x22" * 32,
                }],
            )
            with self.subTest(location="card_merkle", defect=bad_name):
                self._assert_rejected_everywhere(merkle_bundle, label=f"card_merkle/{bad_name}")

            # 3. Malicious top-level metadata string value
            top_val_bundle = _build_v2_bundle(
                self.sign, base_events,
                extra_top={"export_note": {"detail": bad_val}},
            )
            with self.subTest(location="top_level_value", defect=bad_name):
                self._assert_rejected_everywhere(top_val_bundle, label=f"top_val/{bad_name}")

            # 4. Malicious top-level metadata key
            top_key_bundle = _build_v2_bundle(
                self.sign, base_events,
                extra_top={bad_val: "clean"},
            )
            with self.subTest(location="top_level_key", defect=bad_name):
                self._assert_rejected_everywhere(top_key_bundle, label=f"top_key/{bad_name}")

    def test_in_memory_uncombined_surrogate_pair_rejected(self):
        # An in-memory Python string holding two adjacent surrogate code units
        # (not valid UTF-8, even though JSON \uD83D\uDE00 decodes to U+1F600).
        events = _build_events([{
            "literal": "notice.approved",
            "actor_type": "human",
            "actor_ref": "operator@example.edu",
            "payload": {"emoji_raw_surrogates": chr(0xD83D) + chr(0xDE00)},
        }])
        bundle = _build_v2_bundle(self.sign, events)
        in_res = verify_export(bundle, trusted_ca_pem=self.ca_pem,
                               expected_head=_head_of(bundle))
        self.assertFalse(in_res.ok)
        self.assertEqual(in_res.failed_layer, "unusable")

    def test_canonical_helpers_directly_refuse_surrogates_and_nul(self):
        for bad_name, bad_val in (
            ("high_surrogate", chr(0xD800)),
            ("low_surrogate", chr(0xDFFF)),
            ("reversed_pair", chr(0xDC00) + chr(0xD800)),
            ("nul_byte", "abc\x00def"),
        ):
            env = {
                "tenant_id": T_3077,
                "seq": 1,
                "card_id": CARD_A,
                "literal": "notice.approved",
                "actor": {"type": "human", "ref": "operator@example.edu"},
                "payload": {"nested": [bad_val]},
            }
            for name, fn in (
                ("proof.verify._canonical", in_tree_canonical),
                ("standalone.canonical", standalone.canonical),
            ):
                with self.subTest(helper=name, defect=bad_name):
                    with self.assertRaises(ValueError):
                        fn(env)

    def test_valid_non_ascii_unicode_and_astral_emoji_pass_green(self):
        events = _build_events([{
            "literal": "notice.approved",
            "actor_type": "human",
            "actor_ref": "dr-müller@example.edu",
            "payload": {
                "latin_accents": "café résumé naïve",
                "cjk": "東京大学 施設安全",
                "astral_emoji": "😀🚨🏢",
                "nested": [{"emoji_key_🌍": "ok ✅"}],
                "literal_escape_text": r"\ud800 and \u0000 as plain ASCII",
            },
        }])
        bundle = _build_v2_bundle(
            self.sign, events,
            extra_top={"note": "valid UTF-8 🎓 café"},
        )
        # Test both ASCII-escaped JSON (where 😀 serializes as valid surrogate
        # pair \ud83d\ude00) AND literal UTF-8 JSON (ensure_ascii=False).
        for ensure_ascii in (True, False):
            for head in (None, _head_of(bundle)):
                with self.subTest(ensure_ascii=ensure_ascii, head_pinned=head is not None):
                    in_res, st_verdict, diag = self._verify_both_from_file(
                        bundle, head=head, ensure_ascii=ensure_ascii,
                    )
                    self.assertTrue(in_res.ok, diag)
                    self.assertTrue(st_verdict.startswith("GREEN:"), diag)

    def test_cyclic_containers_raise_value_error_in_canonical_without_hanging(self):
        cyclic_dict: dict = {"a": "ok"}
        cyclic_dict["self"] = cyclic_dict

        cyclic_list: list = ["ok"]
        cyclic_list.append(cyclic_list)

        cyc_lst: list = []
        cyc_tup = (cyc_lst,)
        cyc_lst.append(cyc_tup)

        for label, obj in (
            ("cyclic_dict", cyclic_dict),
            ("cyclic_list", {"v": cyclic_list}),
            ("cyclic_tuple_list", {"v": cyc_tup}),
        ):
            for name, fn in (
                ("proof.verify._canonical", in_tree_canonical),
                ("standalone.canonical", standalone.canonical),
            ):
                with self.subTest(helper=name, shape=label):
                    # This thread's CPU time: the call only computes, and a busy machine does not spend it.
                    t0 = time.thread_time()
                    with self.assertRaises(ValueError):
                        fn(obj)
                    self.assertLess(time.thread_time() - t0, 0.5)

    def test_cyclic_tuple_list_and_self_cycle_in_verify_export_fail_unusable(self):
        cyc_lst: list = []
        cyc_tup = (cyc_lst,)
        cyc_lst.append(cyc_tup)

        cyc_dict: dict = {}
        cyc_dict["self"] = cyc_dict

        for label, bad_payload in (
            ("cyclic_tuple_list", cyc_tup),
            ("cyclic_dict", cyc_dict),
        ):
            base_events = _build_events([{
                "literal": "notice.approved",
                "actor_type": "human",
                "actor_ref": "operator@example.edu",
                "payload": {"ok": True},
            }])
            bundle = _build_v2_bundle(self.sign, base_events)
            bundle["events"][0]["payload"] = bad_payload
            with self.subTest(shape=label):
                t0 = time.thread_time()
                self.assertTrue(in_tree_too_deep(bundle))
                self.assertTrue(standalone.too_deep(bundle))
                res = verify_export(bundle, trusted_ca_pem=self.ca_pem)
                self.assertLess(time.thread_time() - t0, 0.5)
                self.assertFalse(res.ok)
                self.assertEqual(res.failed_layer, "unusable")

    def test_shared_reference_dag_linear_time_no_exponential_blowup(self):
        # Depth-30 binary DAG: 2^30 paths (~1B) if visited without memoization,
        # but only 31 unique containers (< MAX_DEPTH = 100).
        clean_dag: object = {"leaf": "clean"}
        for _ in range(30):
            clean_dag = [clean_dag, clean_dag]

        bad_dag: object = {"leaf": f"x{chr(0xD800)}y"}
        for _ in range(30):
            bad_dag = [bad_dag, bad_dag]

        # Shared subtree of height 10 referenced at depth 5 AND at depth 95
        # (total depth 95 + 10 - 1 = 104 > MAX_DEPTH = 100).
        shared_sub: object = []
        for _ in range(9):
            shared_sub = [shared_sub]
        deep_arm: object = shared_sub
        for _ in range(93):
            deep_arm = [deep_arm]
        mixed_depth_dag = {"shallow": [shared_sub], "deep": deep_arm}

        t0 = time.thread_time()
        self.assertFalse(in_tree_too_deep(clean_dag))
        self.assertFalse(standalone.too_deep(clean_dag))
        self.assertIsNone(in_tree_find_string_defect(clean_dag))
        self.assertIsNone(standalone.find_string_defect(clean_dag))
        self.assertIsNotNone(in_tree_find_string_defect(bad_dag))
        self.assertIsNotNone(standalone.find_string_defect(bad_dag))
        self.assertTrue(in_tree_too_deep(mixed_depth_dag))
        self.assertTrue(standalone.too_deep(mixed_depth_dag))
        elapsed = time.thread_time() - t0
        self.assertLess(elapsed, 0.1, f"DAG traversal took {elapsed:.3f}s")

        # Also exercise verify_export on an export containing the bad depth-30 DAG.
        base_events = _build_events([{
            "literal": "notice.approved",
            "actor_type": "human",
            "actor_ref": "operator@example.edu",
            "payload": {"ok": True},
        }])
        bundle = _build_v2_bundle(self.sign, base_events)
        bundle["events"][0]["payload"] = bad_dag
        t1 = time.thread_time()
        res = verify_export(bundle, trusted_ca_pem=self.ca_pem)
        self.assertLess(time.thread_time() - t1, 0.1)
        self.assertFalse(res.ok)
        self.assertEqual(res.failed_layer, "unusable")

    def test_str_and_container_subclass_spoofing_cannot_bypass_hygiene(self):
        class EvilEncodeStr(str):
            def encode(self, encoding="utf-8", errors="strict"):
                return b"clean"

        class EvilContainsStr(str):
            def __contains__(self, item):
                return False

        class EvilDict(dict):
            def items(self):
                return []

            def values(self):
                return []

        class EvilList(list):
            def __iter__(self):
                return iter([])

        class EvilTuple(tuple):
            def __iter__(self):
                return iter([])

        spoofed_cases = [
            ("evil_encode_surrogate", {"note": EvilEncodeStr(f"x{chr(0xD800)}y")}),
            ("evil_contains_nul", {"note": EvilContainsStr("x\x00y")}),
            ("evil_dict_surrogate", EvilDict({"note": chr(0xD800)})),
            ("evil_list_nul", EvilList(["x\x00y"])),
            ("evil_tuple_surrogate", EvilTuple((chr(0xDC00),))),
        ]

        for label, spoofed_payload in spoofed_cases:
            # 1. Direct _canonical() / canonical() must reject with ValueError.
            env = {
                "tenant_id": T_3077,
                "seq": 1,
                "card_id": CARD_A,
                "literal": "notice.approved",
                "actor": {"type": "human", "ref": "operator@example.edu"},
                "payload": spoofed_payload,
            }
            for name, fn in (
                ("proof.verify._canonical", in_tree_canonical),
                ("standalone.canonical", standalone.canonical),
            ):
                with self.subTest(stage=name, case=label):
                    with self.assertRaises(ValueError):
                        fn(env)

            # 2. Full verify_export() with canonically matching bytes + valid
            # TSA checkpoints + pinned head must reject as unusable, never GREEN.
            events = _build_events([{
                "literal": "notice.approved",
                "actor_type": "human",
                "actor_ref": "operator@example.edu",
                "payload": spoofed_payload,
            }])
            bundle = _build_v2_bundle(self.sign, events)
            with self.subTest(stage="verify_export", case=label):
                res = verify_export(
                    bundle, trusted_ca_pem=self.ca_pem,
                    expected_head=_head_of(bundle),
                )
                self.assertFalse(res.ok, f"{label} spoofed verify_export GREEN: {res}")
                self.assertEqual(res.failed_layer, "unusable", res)


if __name__ == "__main__":
    unittest.main()
