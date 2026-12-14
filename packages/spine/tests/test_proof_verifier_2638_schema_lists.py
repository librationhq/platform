"""Regression tests for #2638: top-level export schema validation across
`packages/spine/proof/export.py::read_export`,
`packages/spine/proof/verify.py::verify_export`, and
`verifier/verify_libration_export.py::verify_export` + CLI.

Kill table (every case driven zero-DB with real OpenSSL RFC-3161 TSA tokens):
  1. Non-list top-level `card_merkle` (`""`, `{}`, `None`, `0`, `False`, `"[]"`,
     `{"a": 1}`, `"abc"`, missing key; plus in-memory `()`, `set()`, `b""`) on a
     valid v2 card-free export MUST be refused (`read_export` raises;
     `proof/verify.py` returns `unusable`; standalone verifier returns
     `UNUSABLE` / CLI exit 2) — NEVER certified `ok=True` / `GREEN` (exit 0).
  2. Non-list top-level `events` (`""`, `{}`, `None`, `0`, `False`, `"[]"`,
     `{"a": 1}`, `"abc"`, missing key; plus in-memory `()`, `set()`) MUST be
     refused `UNUSABLE` (exit 2) — NEVER misclassified as `RED [chain]`
     (exit 1). Lawful empty `"events": []` stays `RED [chain]` (exit 1).
  3. Non-list top-level `checkpoints` (`""`, `{}`, `None`, `0`, `False`, `"[]"`,
     `{"a": 1}`, `"abc"`, missing key; plus in-memory `()`, `set()`) MUST be
     refused `UNUSABLE` (exit 2) — NEVER misclassified as `RED [merkle]` or
     `RED [coverage]` (exit 1). Lawful empty `"checkpoints": []` stays
     `RED [merkle]` / `RED [coverage]` (exit 1).
  4. Non-dict top-level export (`[]`, `""`, `None`, `0`, `False`, `123`,
     `"export"`, `["events"]`; plus in-memory `()`, `set()`) MUST be refused
     `UNUSABLE` (exit 2) without crashing.
  5. Non-dict element rows inside `events` (`["x"]`, `[1]`, `[None]`, `[[]]`) or
     `card_merkle` (`["x"]`, `[1]`, `[None]`, `[[]]`, `[{}]`) MUST be refused
     `UNUSABLE` (exit 2) without crashing (`AttributeError`/`KeyError`/`TypeError`)
     or certifying `GREEN`. Non-dict elements inside `checkpoints` preserve P-1b:
     all-malformed `[1]` / `["x"]` / `[None]` returns `UNUSABLE` (exit 2) naming
     `row #0 [row] not a JSON object`, while `[1, valid_cp]` stays `GREEN`
     (exit 0) naming the malformed row.
  6. Lawful positive controls (v2 card-free with `"card_merkle": []`, v2 mixed,
     v1 card-only, pinned head) verify `ok=True` / `GREEN` / CLI exit 0, and
     the standalone verifier stays 100% pure stdlib with zero `packages.*`
     imports.
"""
from __future__ import annotations

import ast
import base64
import copy
import hashlib
import json
import os
import pathlib
import shlex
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

# Fictional campus & card UUIDs reserved for #2638 tests.
T_2638 = "00000000-0000-4000-8000-00000026380a"
CARD_A = "00000000-0000-4000-8000-0000002638a1"

NON_LIST_JSON_VALUES = (
    ("empty string", ""),
    ("empty object", {}),
    ("null", None),
    ("zero", 0),
    ("false", False),
    ("stringified brackets", "[]"),
    ("non-empty object", {"a": 1}),
    ("non-empty string", "abc"),
)

NON_LIST_INMEM_VALUES = (
    ("empty tuple", ()),
    ("empty set", set()),
    ("empty bytes", b""),
)

NON_DICT_JSON_VALUES = (
    ("empty list", []),
    ("empty string", ""),
    ("null", None),
    ("zero", 0),
    ("false", False),
    ("integer", 123),
    ("string", "export"),
    ("list of string", ["events"]),
)

NON_DICT_INMEM_VALUES = (
    ("empty tuple", ()),
    ("empty set", set()),
)


def _make_tsa(workdir: str, days: int = 2) -> None:
    def run(*args: str) -> None:
        subprocess.run(["openssl", *args], check=True, capture_output=True,
                       cwd=workdir, timeout=30)

    run("req", "-x509", "-newkey", "rsa:2048", "-keyout", "ca.key",
        "-out", "ca.crt", "-days", str(days), "-nodes", "-subj",
        "/CN=Libration 2638 Test CA")
    run("req", "-newkey", "rsa:2048", "-keyout", "tsa.key",
        "-out", "tsa.csr", "-nodes", "-subj", "/CN=Libration 2638 Test TSA")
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


def _cli_openssl(workdir: str, real_openssl: str) -> str:
    """Use `real_openssl` directly when it is OpenSSL 3.x; on OpenSSL 4.x
    installs, wrap only `version` inside the test workdir so the CLI subprocess
    executes the full bundle-verification path and returns real 0/1/2 exit
    codes instead of stopping at the OpenSSL 3.x version gate."""
    r = subprocess.run([real_openssl, "version"], capture_output=True,
                       text=True, timeout=30)
    ver = r.stdout.partition("\n")[0]
    if r.returncode == 0 and ver.startswith("OpenSSL 3."):
        return real_openssl
    if r.returncode == 0 and ver.startswith("OpenSSL 4."):
        shim = os.path.join(workdir, "openssl-v3-compat")
        with open(shim, "w", encoding="utf-8") as f:
            f.write(
                "#!/bin/sh\n"
                'if [ "$1" = version ]; then\n'
                "  printf 'OpenSSL 3.6.3\\n'\n"
                "  exit 0\n"
                "fi\n"
                f"exec {shlex.quote(real_openssl)} \"$@\"\n"
            )
        os.chmod(shim, 0o755)
        return shim
    return real_openssl


def _canon(envelope: dict) -> bytes:
    return json.dumps(envelope, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True).encode()


def _build_chain(tenant: str, rows: list[tuple[int, str | None]]) -> list[dict]:
    events: list[dict] = []
    prev: bytes | None = None
    for seq, card_id in rows:
        payload = ({"notice_id": f"n-2638-{seq}"} if card_id else
                   {"page_id": f"p-2638-{seq}", "scope": "system"})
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
            "event_id": f"ev-2638-{seq}",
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


def _build_bundle(sign, rows: list[tuple[int, str | None]], *,
                  version: int | None = 2,
                  include_tenant_cp: bool = True) -> dict:
    events = _build_chain(T_2638, rows)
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
    if include_tenant_cp:
        checkpoints.append(_sign_cp(
            sign, tenant_root([e["row_hash"] for e in events]),
            events[0]["seq"], events[-1]["seq"],
            "tenant-cp",
        ))
    bundle: dict = {
        "events": events,
        "card_merkle": card_merkle,
        "checkpoints": checkpoints,
    }
    if version is not None:
        bundle["format_version"] = version
    return bundle


def _encode_bundle_json(bundle: dict) -> dict:
    out = copy.deepcopy(bundle)
    if isinstance(out.get("events"), list):
        for e in out["events"]:
            if isinstance(e, dict):
                for key in ("canonical_bytes", "prev_hash", "row_hash"):
                    if key in e and isinstance(e[key], bytes):
                        e[key] = base64.b64encode(e[key]).decode("ascii")
    if isinstance(out.get("card_merkle"), list):
        for m in out["card_merkle"]:
            if isinstance(m, dict) and isinstance(m.get("leaf_hash"), bytes):
                m["leaf_hash"] = base64.b64encode(
                    m["leaf_hash"]).decode("ascii")
    if isinstance(out.get("checkpoints"), list):
        for cp in out["checkpoints"]:
            if isinstance(cp, dict) and isinstance(cp.get("root_hash"), bytes):
                cp["root_hash"] = base64.b64encode(
                    cp["root_hash"]).decode("ascii")
    return out


class TestProofVerifier2638SchemaLists(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.workdir = tempfile.mkdtemp(prefix="libration-2638-")
        _make_tsa(cls.workdir, days=2)
        cls.ca_path = os.path.join(cls.workdir, "ca.crt")
        with open(cls.ca_path, "rb") as f:
            cls.ca_pem = f.read()
        cls.sign = staticmethod(local_tsa_signer(cls.workdir))
        cls.openssl = shutil.which("openssl")
        assert cls.openssl is not None, "openssl binary required"
        cls.cli_openssl = _cli_openssl(cls.workdir, cls.openssl)
        cls._counter = 0

        cls.v2_card_free = _build_bundle(
            cls.sign, [(1, None), (2, None)], version=2,
            include_tenant_cp=True,
        )
        cls.v2_mixed = _build_bundle(
            cls.sign, [(1, CARD_A), (2, None)], version=2,
            include_tenant_cp=True,
        )
        cls.v1_card_only = _build_bundle(
            cls.sign, [(1, CARD_A)], version=None,
            include_tenant_cp=False,
        )

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree(cls.workdir, ignore_errors=True)

    def _write_raw(self, obj) -> str:
        type(self)._counter += 1
        path = os.path.join(self.workdir, f"case-{type(self)._counter}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f, sort_keys=True, indent=2, ensure_ascii=True)
            f.write("\n")
        return path

    def _run_cli(self, path: str, *, head: dict | None = None):
        args = [sys.executable, VERIFIER_CLI, path, "--ca", self.ca_path,
                "--openssl", self.cli_openssl]
        if head is not None:
            args += ["--head", f"{head['seq']}:{head['row_hash'].hex()}"]
        return subprocess.run(args, capture_output=True, text=True, timeout=60)

    def _assert_all_unusable(self, inmem_obj, json_obj, *,
                             expect_read_exc=(KeyError, TypeError, ValueError),
                             label: str = "") -> None:
        path = self._write_raw(json_obj)

        # 1. read_export refuses with expected exception
        with self.assertRaises(expect_read_exc,
                               msg=f"{label}: read_export silently accepted"):
            read_export(path)

        # 2. in-tree verify_export returns unusable without raising
        in_res = verify_export(inmem_obj, trusted_ca_pem=self.ca_pem)
        self.assertFalse(in_res.ok, f"{label}: in-tree verified ok=True: {in_res}")
        self.assertEqual(in_res.failed_layer, "unusable",
                         f"{label}: in-tree wrong layer: {in_res}")

        # 3. standalone verify_export returns (None, "UNUSABLE: ...")
        st_ok, st_verdict = standalone.verify_export(
            path, [self.ca_path], self.openssl, lambda *_a, **_k: None)
        self.assertIsNone(st_ok, f"{label}: standalone ok={st_ok!r}: {st_verdict!r}")
        self.assertTrue(st_verdict.startswith("UNUSABLE: "),
                        f"{label}: standalone verdict not UNUSABLE: {st_verdict!r}")
        self.assertNotIn("OpenSSL 3.x", st_verdict, label)

        # 4. standalone CLI exits 2 with matching UNUSABLE verdict, no traceback
        cli = self._run_cli(path)
        diag = (f"{label}: in_res={in_res!r}; st=({st_ok!r}, {st_verdict!r}); "
                f"cli=({cli.returncode}, {cli.stdout!r}, {cli.stderr!r})")
        self.assertEqual(cli.returncode, 2, diag)
        self.assertEqual(cli.stdout, st_verdict + "\n", diag)
        self.assertNotIn("Traceback", cli.stderr, diag)
        self.assertNotIn("OpenSSL 3.x", cli.stdout, diag)

        # 5. Exact UNUSABLE detail parity between in-tree and standalone
        self.assertEqual(st_verdict, f"UNUSABLE: {in_res.detail}", diag)

    def test_01_lawful_positive_controls_verify_green_exit_0(self):
        """Baseline sanity: lawful v2 card-free (with card_merkle=[]), v2 mixed,
        and v1 card-only exports all pass read_export, verify_export, standalone
        verify_export, and CLI subprocess with exit 0."""
        cases = (
            ("v2 card-free unpinned", self.v2_card_free, None),
            ("v2 card-free pinned", self.v2_card_free, {
                "seq": self.v2_card_free["events"][-1]["seq"],
                "row_hash": self.v2_card_free["events"][-1]["row_hash"],
            }),
            ("v2 mixed", self.v2_mixed, None),
            ("v1 card-only", self.v1_card_only, None),
        )
        for label, bundle, head in cases:
            with self.subTest(label=label):
                path = self._write_raw(_encode_bundle_json(bundle))
                loaded = read_export(path)
                in_res = verify_export(loaded, trusted_ca_pem=self.ca_pem,
                                       expected_head=head)
                st_ok, st_verdict = standalone.verify_export(
                    path, [self.ca_path], self.openssl, lambda *_a, **_k: None,
                    expected_head=head)
                cli = self._run_cli(path, head=head)
                diag = (f"{label}: in_res={in_res!r}; st=({st_ok!r}, "
                        f"{st_verdict!r}); cli=({cli.returncode}, "
                        f"{cli.stdout!r}, {cli.stderr!r})")
                self.assertTrue(in_res.ok, diag)
                self.assertIsNone(in_res.failed_layer, diag)
                self.assertIs(st_ok, True, diag)
                self.assertTrue(st_verdict.startswith("GREEN: "), diag)
                self.assertEqual(cli.returncode, 0, diag)
                self.assertEqual(cli.stdout, st_verdict + "\n", diag)
                if label.startswith("v2"):
                    self.assertIn("anchored: tenant chain", in_res.detail, diag)
                    self.assertIn("anchored: tenant chain", st_verdict, diag)
                if head is not None:
                    self.assertIn("head pinned and reached", in_res.detail, diag)
                    self.assertIn("head pinned and reached", st_verdict, diag)

    def test_02_non_list_card_merkle_on_v2_card_free_never_green(self):
        """#2638 primary exploit: valid v2 card-free export with non-list
        `card_merkle` (including `""` and `{}` that iterate 0 times) MUST return
        UNUSABLE (exit 2) everywhere — NEVER `ok=True` / `GREEN` (exit 0)."""
        for name, bad in NON_LIST_JSON_VALUES:
            with self.subTest(kind=name):
                inmem = copy.deepcopy(self.v2_card_free)
                inmem["card_merkle"] = copy.deepcopy(bad)
                encoded = _encode_bundle_json(self.v2_card_free)
                encoded["card_merkle"] = copy.deepcopy(bad)
                self._assert_all_unusable(
                    inmem, encoded, expect_read_exc=TypeError,
                    label=f"v2 card-free card_merkle={name}")

        # Missing card_merkle key
        inmem_missing = copy.deepcopy(self.v2_card_free)
        del inmem_missing["card_merkle"]
        enc_missing = _encode_bundle_json(self.v2_card_free)
        del enc_missing["card_merkle"]
        self._assert_all_unusable(
            inmem_missing, enc_missing, expect_read_exc=KeyError,
            label="v2 card-free card_merkle missing")

        # In-memory Python iterables (tuple, set, bytes)
        for name, bad in NON_LIST_INMEM_VALUES:
            with self.subTest(inmem_kind=name):
                inmem = copy.deepcopy(self.v2_card_free)
                inmem["card_merkle"] = bad
                res = verify_export(inmem, trusted_ca_pem=self.ca_pem)
                self.assertFalse(res.ok, f"inmem card_merkle={name}: {res}")
                self.assertEqual(res.failed_layer, "unusable",
                                 f"inmem card_merkle={name}: {res}")

    def test_03_non_list_card_merkle_on_v2_mixed_is_unusable_not_merkle(self):
        """Non-list `card_merkle` on a card-bearing export must be UNUSABLE
        (exit 2), never misclassified as RED [merkle] (exit 1) or a crash."""
        for name, bad in NON_LIST_JSON_VALUES:
            with self.subTest(kind=name):
                inmem = copy.deepcopy(self.v2_mixed)
                inmem["card_merkle"] = copy.deepcopy(bad)
                encoded = _encode_bundle_json(self.v2_mixed)
                encoded["card_merkle"] = copy.deepcopy(bad)
                self._assert_all_unusable(
                    inmem, encoded, expect_read_exc=TypeError,
                    label=f"v2 mixed card_merkle={name}")

    def test_04_non_list_events_is_unusable_not_red_chain(self):
        """#2638 secondary exploit: non-list `events` (`""`, `{}`, etc.) must be
        UNUSABLE (exit 2), never misclassified as `RED [chain]` (exit 1). Lawful
        empty `"events": []` remains `RED [chain]` (exit 1)."""
        for name, bad in NON_LIST_JSON_VALUES:
            with self.subTest(kind=name):
                inmem = copy.deepcopy(self.v2_card_free)
                inmem["events"] = copy.deepcopy(bad)
                encoded = _encode_bundle_json(self.v2_card_free)
                encoded["events"] = copy.deepcopy(bad)
                self._assert_all_unusable(
                    inmem, encoded, expect_read_exc=TypeError,
                    label=f"v2 card-free events={name}")

        inmem_missing = copy.deepcopy(self.v2_card_free)
        del inmem_missing["events"]
        enc_missing = _encode_bundle_json(self.v2_card_free)
        del enc_missing["events"]
        self._assert_all_unusable(
            inmem_missing, enc_missing, expect_read_exc=KeyError,
            label="v2 card-free events missing")

        for name, bad in NON_LIST_INMEM_VALUES:
            with self.subTest(inmem_kind=name):
                inmem = copy.deepcopy(self.v2_card_free)
                inmem["events"] = bad
                res = verify_export(inmem, trusted_ca_pem=self.ca_pem)
                self.assertFalse(res.ok, f"inmem events={name}: {res}")
                self.assertEqual(res.failed_layer, "unusable",
                                 f"inmem events={name}: {res}")

        # Positive contrast: lawful empty events list stays RED [chain] (exit 1)
        empty_ev = _encode_bundle_json(self.v2_card_free)
        empty_ev["events"] = []
        path = self._write_raw(empty_ev)
        in_res = verify_export(read_export(path), trusted_ca_pem=self.ca_pem)
        st_ok, st_verdict = standalone.verify_export(
            path, [self.ca_path], self.openssl, lambda *_a, **_k: None)
        cli = self._run_cli(path)
        self.assertEqual((in_res.ok, in_res.failed_layer), (False, "chain"))
        self.assertIs(st_ok, False)
        self.assertTrue(st_verdict.startswith("RED [chain]:"), st_verdict)
        self.assertEqual(cli.returncode, 1, cli.stdout + cli.stderr)

    def test_05_non_list_checkpoints_is_unusable_not_red_merkle_or_coverage(self):
        """#2638 secondary exploit: non-list `checkpoints` (`""`, `{}`, etc.)
        must be UNUSABLE (exit 2), never bypassing to `RED [merkle]` or
        `RED [coverage]` (exit 1). Lawful empty `"checkpoints": []` stays
        `RED [merkle]` / `RED [coverage]` (exit 1)."""
        for base_name, base in (("v2 card-free", self.v2_card_free),
                                ("v2 mixed", self.v2_mixed)):
            for name, bad in NON_LIST_JSON_VALUES:
                with self.subTest(base=base_name, kind=name):
                    inmem = copy.deepcopy(base)
                    inmem["checkpoints"] = copy.deepcopy(bad)
                    encoded = _encode_bundle_json(base)
                    encoded["checkpoints"] = copy.deepcopy(bad)
                    self._assert_all_unusable(
                        inmem, encoded, expect_read_exc=TypeError,
                        label=f"{base_name} checkpoints={name}")

        inmem_missing = copy.deepcopy(self.v2_card_free)
        del inmem_missing["checkpoints"]
        enc_missing = _encode_bundle_json(self.v2_card_free)
        del enc_missing["checkpoints"]
        self._assert_all_unusable(
            inmem_missing, enc_missing, expect_read_exc=KeyError,
            label="v2 card-free checkpoints missing")

        for name, bad in NON_LIST_INMEM_VALUES:
            with self.subTest(inmem_kind=name):
                inmem = copy.deepcopy(self.v2_card_free)
                inmem["checkpoints"] = bad
                res = verify_export(inmem, trusted_ca_pem=self.ca_pem)
                self.assertFalse(res.ok, f"inmem checkpoints={name}: {res}")
                self.assertEqual(res.failed_layer, "unusable",
                                 f"inmem checkpoints={name}: {res}")

        # Positive contrast: lawful empty checkpoints list stays RED (exit 1)
        for base, expected_layer in ((self.v2_card_free, "coverage"),
                                     (self.v2_mixed, "merkle")):
            empty_cp = _encode_bundle_json(base)
            empty_cp["checkpoints"] = []
            path = self._write_raw(empty_cp)
            in_res = verify_export(read_export(path),
                                   trusted_ca_pem=self.ca_pem)
            st_ok, st_verdict = standalone.verify_export(
                path, [self.ca_path], self.openssl, lambda *_a, **_k: None)
            cli = self._run_cli(path)
            self.assertEqual((in_res.ok, in_res.failed_layer),
                             (False, expected_layer))
            self.assertIs(st_ok, False)
            self.assertTrue(st_verdict.startswith(f"RED [{expected_layer}]:"),
                            st_verdict)
            self.assertEqual(cli.returncode, 1, cli.stdout + cli.stderr)

    def test_06_non_dict_top_level_export_is_unusable(self):
        """Non-dict top-level exports must fail cleanly as UNUSABLE (exit 2)."""
        for name, bad in NON_DICT_JSON_VALUES:
            with self.subTest(kind=name):
                self._assert_all_unusable(
                    copy.deepcopy(bad), copy.deepcopy(bad),
                    expect_read_exc=TypeError,
                    label=f"top-level={name}")

        for name, bad in NON_DICT_INMEM_VALUES:
            with self.subTest(inmem_kind=name):
                res = verify_export(bad, trusted_ca_pem=self.ca_pem)
                self.assertFalse(res.ok, f"inmem top-level={name}: {res}")
                self.assertEqual(res.failed_layer, "unusable",
                                 f"inmem top-level={name}: {res}")

    def test_07_non_dict_elements_in_lists_handled_cleanly_without_crash(self):
        """Non-dict elements inside `events` or `card_merkle` must return
        UNUSABLE (exit 2) without AttributeError/TypeError crashes; non-dict
        elements inside `checkpoints` preserve P-1b malformed-row naming."""
        bad_rows = (
            ("string", ["x"]),
            ("integer", [1]),
            ("null", [None]),
            ("nested list", [[]]),
        )
        for name, bad in bad_rows:
            with self.subTest(field="events", kind=name):
                inmem = copy.deepcopy(self.v2_card_free)
                inmem["events"] = copy.deepcopy(bad)
                encoded = _encode_bundle_json(self.v2_card_free)
                encoded["events"] = copy.deepcopy(bad)
                self._assert_all_unusable(
                    inmem, encoded, expect_read_exc=TypeError,
                    label=f"events={name}")

            with self.subTest(field="card_merkle", kind=name):
                inmem = copy.deepcopy(self.v2_card_free)
                inmem["card_merkle"] = copy.deepcopy(bad)
                encoded = _encode_bundle_json(self.v2_card_free)
                encoded["card_merkle"] = copy.deepcopy(bad)
                self._assert_all_unusable(
                    inmem, encoded, expect_read_exc=TypeError,
                    label=f"card_merkle={name}")

        # card_merkle: [{}] (dict missing leaf_hash) on v2 card-free export
        inmem_empty_m = copy.deepcopy(self.v2_card_free)
        inmem_empty_m["card_merkle"] = [{}]
        enc_empty_m = _encode_bundle_json(self.v2_card_free)
        enc_empty_m["card_merkle"] = [{}]
        self._assert_all_unusable(
            inmem_empty_m, enc_empty_m, expect_read_exc=KeyError,
            label="card_merkle=[{}]")

        # checkpoints: all-malformed non-dict rows -> UNUSABLE naming row #0
        for name, bad in bad_rows:
            with self.subTest(field="checkpoints_all_bad", kind=name):
                encoded = _encode_bundle_json(self.v2_card_free)
                encoded["checkpoints"] = copy.deepcopy(bad)
                path = self._write_raw(encoded)
                loaded = read_export(path)
                in_res = verify_export(loaded, trusted_ca_pem=self.ca_pem)
                st_ok, st_verdict = standalone.verify_export(
                    path, [self.ca_path], self.openssl, lambda *_a, **_k: None)
                cli = self._run_cli(path)
                self.assertEqual((in_res.ok, in_res.failed_layer),
                                 (False, "unusable"))
                self.assertIn("row #0 [row] not a JSON object", in_res.detail)
                self.assertIsNone(st_ok)
                self.assertTrue(st_verdict.startswith("UNUSABLE: "))
                self.assertIn("row #0 [row] not a JSON object", st_verdict)
                self.assertEqual(cli.returncode, 2, cli.stdout + cli.stderr)

        # checkpoints: P-1b mixed malformed + valid row -> GREEN naming row #0
        mixed_cp = _encode_bundle_json(self.v2_card_free)
        mixed_cp["checkpoints"] = [1, *mixed_cp["checkpoints"]]
        path = self._write_raw(mixed_cp)
        loaded = read_export(path)
        in_res = verify_export(loaded, trusted_ca_pem=self.ca_pem)
        st_ok, st_verdict = standalone.verify_export(
            path, [self.ca_path], self.openssl, lambda *_a, **_k: None)
        cli = self._run_cli(path)
        self.assertTrue(in_res.ok, in_res)
        self.assertIn("malformed: checkpoint row #0 [row] not a JSON object",
                      in_res.detail)
        self.assertIs(st_ok, True)
        self.assertIn("malformed: checkpoint row #0 [row] not a JSON object",
                      st_verdict)
        self.assertEqual(cli.returncode, 0, cli.stdout + cli.stderr)

    def test_08_standalone_verifier_remains_pure_stdlib(self):
        """Standalone verifier must keep its exact stdlib-only import set and
        zero `packages.*` imports."""
        tree = ast.parse(pathlib.Path(VERIFIER_CLI).read_text(encoding="utf-8"))
        mods: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                mods.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                mods.add(node.module.split(".")[0])
        allowed = {
            "argparse", "base64", "binascii", "datetime", "hashlib", "json",
            "pathlib", "re", "shutil", "subprocess", "sys", "tempfile",
        }
        self.assertEqual(mods, allowed)
        self.assertNotIn("packages", mods)


if __name__ == "__main__":
    unittest.main()
