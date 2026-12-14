"""Adversarial unit tests for `packages.spine.subject_access_core` (PR-504a).

Covers the immutable, fail-closed, linear-time foundation primitives for the
subject-access redactor split (`#504`):
  - exact-type JSON container / scalar / surrogate / bigint validation;
  - push-time visit budget, depth cap (no silent drops), cycle & diamond-DAG
    handling via iterative traversal;
  - canonical identity, report-id, and strict ASCII control/enum token
    normalization (closing R3 witnesses for mixed-case non-UUID report IDs,
    REDACTION_MARKER bypasses, ZWSP/case appeal gating, U+017F Long S /
    U+212A Kelvin / Cyrillic confusables, and Unicode blank/filler chars);
  - deterministic canonical UTF-8 JSON serialization and SHA-256 hashing;
  - recursive iterative implicated-ref collection across nested `provenance`
    and `meta` subtrees with fail-closed rejection of malformed entries.
"""
from __future__ import annotations

import ast
import collections
import hashlib
import pathlib
import types
import unittest

from packages.spine import subject_access_core as core
from packages.spine.subject_access_core import (
    MAX_DEPTH,
    MAX_INT_DIGITS,
    MAX_STRING_BYTES,
    MAX_TOTAL_BYTES,
    MAX_VISITS,
    REDACTION_MARKER,
    SubjectAccessValidationError,
    canonical_appeal_via,
    canonical_bundle_bytes,
    canonical_bundle_sha256,
    canonical_claim_kind,
    canonical_identity,
    canonical_report_id,
    canonical_token,
    collect_implicated_refs,
    nfkc_casefold,
    strip_invisible_chars,
    validate_json_value,
    walk_json_preorder,
)


class _EvilStr(str):
    pass


class _EvilInt(int):
    pass


class _EvilFloat(float):
    pass


class _EvilDict(dict):
    pass


class _EvilList(list):
    pass


class _BombStr(str):
    def encode(self, *args, **kwargs):
        raise RuntimeError("must never invoke subclass method")


class _BombInt(int):
    def bit_length(self):
        raise RuntimeError("must never invoke subclass method")


class _BombDict(dict):
    def __len__(self):
        raise RuntimeError("must never invoke subclass method")

    def items(self):
        raise RuntimeError("must never invoke subclass method")


class _BombList(list):
    def __len__(self):
        raise RuntimeError("must never invoke subclass method")


class ConstantsAndZeroRegexTest(unittest.TestCase):
    def test_closed_constants_and_error_hierarchy(self):
        self.assertEqual(REDACTION_MARKER, "[REDACTED]")
        self.assertTrue(issubclass(SubjectAccessValidationError, ValueError))
        self.assertEqual(MAX_DEPTH, 64)
        self.assertEqual(MAX_VISITS, 50_000)
        self.assertEqual(MAX_STRING_BYTES, 2 * 1024 * 1024)
        self.assertEqual(MAX_TOTAL_BYTES, 16 * 1024 * 1024)
        self.assertEqual(MAX_INT_DIGITS, 4300)

    def test_core_module_contains_zero_regex_imports(self):
        src_path = pathlib.Path(core.__file__).resolve()
        tree = ast.parse(src_path.read_text(encoding="utf-8"))
        imported: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imported.add(alias.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".")[0])
        self.assertNotIn("re", imported)
        self.assertNotIn("regex", imported)


class ExactTypeValidationTest(unittest.TestCase):
    def test_accepts_valid_exact_json_primitives_and_containers(self):
        payload = {
            "none": None,
            "bool_t": True,
            "bool_f": False,
            "int_zero": 0,
            "int_neg": -42,
            "int_max_digits": 10**MAX_INT_DIGITS - 1,
            "int_min_digits": -(10**MAX_INT_DIGITS - 1),
            "float_val": 3.25,
            "float_neg_zero": -0.0,
            "str_ascii": "hello",
            "str_unicode": "café 日本語",
            "empty_list": [],
            "empty_dict": {},
            "nested": [{"k": [1, True, None, "v"]}],
        }
        self.assertIsNone(validate_json_value(payload))

    def test_rejects_evil_subclasses_and_non_json_types(self):
        bad_values = [
            _EvilStr("alice@example.edu"),
            _EvilInt(7),
            _EvilFloat(1.5),
            _EvilDict({"a": 1}),
            _EvilList([1, 2]),
            _BombStr("alice@example.edu"),
            _BombInt(7),
            _BombDict({"a": 1}),
            _BombList([1, 2]),
            collections.UserDict({"a": 1}),
            collections.OrderedDict([("a", 1)]),
            types.MappingProxyType({"a": 1}),
            (1, 2),
            {1, 2},
            frozenset({"a"}),
            b"bytes",
            bytearray(b"bytes"),
            object(),
        ]
        for bad in bad_values:
            with self.subTest(bad_type=type(bad).__name__):
                with self.assertRaises(SubjectAccessValidationError):
                    validate_json_value(bad)
                with self.assertRaises(SubjectAccessValidationError):
                    validate_json_value({"wrapped": [bad]})

    def test_rejects_evil_str_and_non_str_dict_keys(self):
        bad_dicts = [
            {_EvilStr("key"): "value"},
            {1: "value"},
            {True: "value"},
            {None: "value"},
            {(1, 2): "value"},
            {"bad\ud800key": "value"},
            {"bad\udfffkey": "value"},
        ]
        for bad in bad_dicts:
            with self.subTest(keys=[type(k).__name__ for k in bad]):
                with self.assertRaises(SubjectAccessValidationError):
                    validate_json_value(bad)

    def test_rejects_non_finite_floats_and_oversized_ints(self):
        for bad in (
            float("nan"),
            float("inf"),
            float("-inf"),
            10**MAX_INT_DIGITS,
            -(10**MAX_INT_DIGITS),
            1 << 100_000,
        ):
            with self.subTest(bad_type=type(bad).__name__):
                with self.assertRaises(SubjectAccessValidationError):
                    validate_json_value({"v": bad})

    def test_rejects_lone_and_paired_utf16_surrogates(self):
        for bad in ("\ud800", "\udfff", "prefix\ud83dsuffix", "\ud800\udc00"):
            with self.subTest(codepoints=[hex(ord(c)) for c in bad]):
                with self.assertRaises(SubjectAccessValidationError):
                    validate_json_value(bad)
                with self.assertRaises(SubjectAccessValidationError):
                    validate_json_value({"nested": [bad]})

    def test_enforces_max_string_bytes_for_ascii_and_multibyte_utf8(self):
        validate_json_value("a" * 16, max_string_bytes=16)
        validate_json_value("é" * 8, max_string_bytes=16)  # 8 * 2 = 16 bytes
        with self.assertRaises(SubjectAccessValidationError):
            validate_json_value("a" * 17, max_string_bytes=16)
        with self.assertRaises(SubjectAccessValidationError):
            validate_json_value("é" * 9, max_string_bytes=16)  # 18 UTF-8 bytes
        with self.assertRaises(SubjectAccessValidationError):
            validate_json_value({"é" * 9: 1}, max_string_bytes=16)

    def test_enforces_exact_positive_int_bounds_for_config_knobs(self):
        for bad in (0, -1, True, False, _EvilInt(10), 10.0, "10", None):
            with self.subTest(bound=repr(bad)):
                with self.assertRaises(SubjectAccessValidationError):
                    validate_json_value({}, max_depth=bad)
                with self.assertRaises(SubjectAccessValidationError):
                    validate_json_value({}, max_visits=bad)
                with self.assertRaises(SubjectAccessValidationError):
                    validate_json_value({}, max_string_bytes=bad)
                with self.assertRaises(SubjectAccessValidationError):
                    validate_json_value({}, max_total_bytes=bad)
                with self.assertRaises(SubjectAccessValidationError):
                    validate_json_value({}, max_int_digits=bad)
        with self.assertRaises(SubjectAccessValidationError):
            validate_json_value({}, max_int_digits=MAX_INT_DIGITS + 1)
        # walk_json_preorder must validate bounds eagerly before iterating
        with self.assertRaises(SubjectAccessValidationError):
            walk_json_preorder({}, max_depth=0)
        with self.assertRaises(SubjectAccessValidationError):
            walk_json_preorder({}, max_visits=True)
        with self.assertRaises(SubjectAccessValidationError):
            walk_json_preorder({}, max_total_bytes=False)


class DepthVisitCycleAndDagTest(unittest.TestCase):
    @staticmethod
    def _nested_dicts(depth: int, leaf: object = "ok") -> dict:
        cur: object = leaf
        for _ in range(depth):
            cur = {"k": cur}
        assert isinstance(cur, dict)
        return cur

    def test_depth_boundary_passes_at_max_and_raises_beyond_never_drops(self):
        at_limit = self._nested_dicts(MAX_DEPTH, leaf="ok")
        validate_json_value(at_limit)

        over_limit = self._nested_dicts(MAX_DEPTH + 1, leaf="ok")
        with self.assertRaises(SubjectAccessValidationError):
            validate_json_value(over_limit)

        # Custom smaller bound
        validate_json_value(self._nested_dicts(4, leaf="ok"), max_depth=4)
        with self.assertRaises(SubjectAccessValidationError):
            validate_json_value(self._nested_dicts(5, leaf="ok"), max_depth=4)

    def test_iterative_traversal_survives_depth_above_python_recursion_limit(self):
        cur: object = "leaf"
        for _ in range(1500):
            cur = [cur]
        # Default max_depth=64 fails closed cleanly without RecursionError
        with self.assertRaises(SubjectAccessValidationError):
            validate_json_value(cur)
        # Explicit high max_depth also succeeds iteratively without RecursionError
        validate_json_value(cur, max_depth=1600, max_visits=2000)

    def test_push_time_visit_budget_blocks_giant_flat_containers_and_exact_edge(self):
        # Exact boundary: root list + 4 elements = 5 nodes
        doc = [1, 2, 3, 4]
        validate_json_value(doc, max_visits=5)
        with self.assertRaises(SubjectAccessValidationError):
            validate_json_value(doc, max_visits=4)

        # Giant flat list must fail immediately at push time without OOM
        giant_list = [0] * 250_000
        with self.assertRaises(SubjectAccessValidationError):
            validate_json_value(giant_list, max_visits=100)

        # Giant flat dict must fail immediately at push time
        giant_dict = {f"k{i}": i for i in range(1000)}
        with self.assertRaises(SubjectAccessValidationError):
            validate_json_value(giant_dict, max_visits=50)

    def test_cycle_detection_rejects_direct_and_indirect_cycles(self):
        self_list: list = []
        self_list.append(self_list)
        with self.assertRaises(SubjectAccessValidationError):
            validate_json_value(self_list)

        self_dict: dict = {}
        self_dict["self"] = self_dict
        with self.assertRaises(SubjectAccessValidationError):
            validate_json_value(self_dict)

        node_a: dict = {}
        node_b: dict = {"a": node_a}
        node_a["b"] = node_b
        with self.assertRaises(SubjectAccessValidationError):
            validate_json_value(node_a)

    def test_diamond_dag_counts_every_edge_and_blocks_exponential_blowup(self):
        # Small non-cyclic shared list is valid and visited in BOTH branches
        shared = ["alice@example.edu"]
        small_dag = {"first": shared, "second": shared}
        walked = list(walk_json_preorder(small_dag))
        paths = [path for path, _ in walked]
        self.assertIn(("first", 0), paths)
        self.assertIn(("second", 0), paths)

        # 25-level diamond DAG has 2^25 (~33M) traversal leaves; must raise
        # quickly when visit budget is exceeded
        dag: list = [1, 2]
        for _ in range(25):
            dag = [dag, dag]
        with self.assertRaises(SubjectAccessValidationError):
            validate_json_value(dag, max_visits=5000)

    def test_cumulative_total_bytes_blocks_shared_ref_and_diamond_dag_amplification(self):
        # Exact serialized JSON byte invariant across all JSON types
        sample = {
            "ab": "cde",
            "utf8": "café",
            "esc": "a\x00\nb",
            "neg_i": -12345,
            "f": -0.0,
            "flags": [True, False, None, [], {}],
        }
        exact_len = len(canonical_bundle_bytes(sample))
        validate_json_value(sample, max_total_bytes=exact_len)
        self.assertEqual(
            len(canonical_bundle_bytes(sample, max_total_bytes=exact_len)),
            exact_len,
        )
        with self.assertRaises(SubjectAccessValidationError):
            validate_json_value(sample, max_total_bytes=exact_len - 1)
        with self.assertRaises(SubjectAccessValidationError):
            canonical_bundle_bytes(sample, max_total_bytes=exact_len - 1)

        # Shared dict key references charged on every visited edge
        shared_dict = {"k" * 1000: 1}
        shared_dicts = [shared_dict] * 20
        exact_shared = len(canonical_bundle_bytes(shared_dicts))
        validate_json_value(shared_dicts, max_total_bytes=exact_shared)
        with self.assertRaises(SubjectAccessValidationError):
            validate_json_value(shared_dicts, max_total_bytes=exact_shared - 1)

        # Finding 1 reproducer A: 10 shared copies of a 2 MiB string (> 16 MiB)
        big = "a" * (2 * 1024 * 1024)
        shared_list = [big] * 10
        with self.assertRaises(SubjectAccessValidationError):
            validate_json_value(shared_list)
        with self.assertRaises(SubjectAccessValidationError):
            canonical_bundle_bytes(shared_list)
        with self.assertRaises(SubjectAccessValidationError):
            canonical_bundle_sha256(shared_list)
        with self.assertRaises(SubjectAccessValidationError):
            collect_implicated_refs({"implicated_refs": shared_list})

        # Finding 1 reproducer B: 14-level diamond DAG over 10 KiB string
        # (~160 MiB output > 16 MiB cap, while visits == 32_767 < 50_000)
        dag: object = "x" * 10_240
        for _ in range(14):
            dag = [dag, dag]
        with self.assertRaises(SubjectAccessValidationError):
            validate_json_value(dag)
        with self.assertRaises(SubjectAccessValidationError):
            canonical_bundle_bytes(dag)

    def test_total_bytes_blocks_bigint_and_c0_json_escape_amplification(self):
        # Side-Kick R1 [P1] reproducer 1: unbudgeted bigint list (~205 MiB JSON)
        big_int = 10**4299
        bigint_list = [big_int] * 49_999
        with self.assertRaises(SubjectAccessValidationError):
            validate_json_value(bigint_list)
        with self.assertRaises(SubjectAccessValidationError):
            canonical_bundle_bytes(bigint_list)

        # Side-Kick R1 [P1] reproducer 2: 14-level bigint DAG (~67.2 MiB JSON)
        bigint_dag: object = big_int
        for _ in range(14):
            bigint_dag = [bigint_dag, bigint_dag]
        with self.assertRaises(SubjectAccessValidationError):
            validate_json_value(bigint_dag)
        with self.assertRaises(SubjectAccessValidationError):
            canonical_bundle_bytes(bigint_dag)

        # Side-Kick R1 [P1] reproducer 3: C0 escape 6x amplification (~91.6 MiB JSON)
        c0_list = ["\x00" * 1_000_000] * 16
        with self.assertRaises(SubjectAccessValidationError):
            validate_json_value(c0_list)
        with self.assertRaises(SubjectAccessValidationError):
            canonical_bundle_bytes(c0_list)

    def test_walk_json_preorder_yields_exact_paths_in_preorder(self):
        doc = {"a": [10, {"x": True}], "b": "end"}
        got = [(p, v) for p, v in walk_json_preorder(doc)]
        self.assertEqual(
            got,
            [
                ((), doc),
                (("a",), [10, {"x": True}]),
                (("a", 0), 10),
                (("a", 1), {"x": True}),
                (("a", 1, "x"), True),
                (("b",), "end"),
            ],
        )


class CanonicalNormalizationTest(unittest.TestCase):
    def test_strip_invisible_chars_and_nfkc_casefold_idempotence(self):
        invis = (
            "\u200b\u200c\u200d\u202e\ufeff\u00ad"
            "\x00\x07\x1f\x7f\u2028\u2029"
            "\U00013441\U00013442\U00016fe4\U0001bc9d\U0001d159"
        )
        self.assertEqual(strip_invisible_chars(f"a{invis}b"), "ab")

        sample = "Ａｌｉｃｅ.Ｓｔｒａßｅ@Ｅｘａｍｐｌｅ.ＥＤＵ"
        once = nfkc_casefold(sample)
        twice = nfkc_casefold(once)
        self.assertEqual(once, "alice.strasse@example.edu")
        self.assertEqual(once, twice)

    def test_canonical_identity_strips_invisibles_normalizes_and_rejects_bad(self):
        self.assertEqual(
            canonical_identity("  Alice\u200b\U00013441@Example.EDU  "),
            "alice@example.edu",
        )
        self.assertEqual(
            canonical_identity("reporter-of:RPT-2026-Alpha"),
            "reporter-of:rpt-2026-alpha",
        )
        self.assertEqual(
            canonical_identity(
                "reporter-of:550E8400E29B41D4A716446655440000"
            ),
            "reporter-of:550e8400-e29b-41d4-a716-446655440000",
        )
        # Side-Kick R1 [P2]: bare UUID spellings canonicalize identically
        expected_uuid = "550e8400-e29b-41d4-a716-446655440000"
        for spelling in (
            "550E8400-E29B-41D4-A716-446655440000",
            "550E8400E29B41D4A716446655440000",
            "{550E8400-E29B-41D4-A716-446655440000}",
            "urn:uuid:550E8400-E29B-41D4-A716-446655440000",
        ):
            with self.subTest(uuid_spelling=spelling):
                self.assertEqual(canonical_identity(spelling), expected_uuid)
        # Idempotence
        norm = canonical_identity("  Bob\u202e+tag@Example.ORG ")
        self.assertEqual(norm, "bob+tag@example.org")
        self.assertEqual(canonical_identity(norm), norm)

        # Rejections
        for bad in (
            "",
            "   ",
            "\u200b\ufeff",
            "\U00013441\U00013442\U00016fe4\U0001bc9d\U0001d159",
            REDACTION_MARKER,
            "[redacted]",
            "[\u200bREDACTED]",
            "\uff3bREDACTED\uff3d",
            f"reporter-of:{REDACTION_MARKER}",
            "reporter-of:[redacted]",
            "reporter-of:",
            "alice\ud800@example.edu",
            _EvilStr("alice@example.edu"),
            123,
            None,
        ):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(SubjectAccessValidationError):
                    canonical_identity(bad)  # type: ignore[arg-type]

    def test_canonical_report_id_handles_uuid_and_mixed_case_non_uuid(self):
        self.assertEqual(
            canonical_report_id("550E8400-E29B-41D4-A716-446655440000"),
            "550e8400-e29b-41d4-a716-446655440000",
        )
        self.assertEqual(
            canonical_report_id("550E8400E29B41D4A716446655440000"),
            "550e8400-e29b-41d4-a716-446655440000",
        )
        # Mixed-case non-UUID report IDs normalize identically (R3 [P1] cure)
        self.assertEqual(
            canonical_report_id("  RPT-Campus-2026-Alpha  "),
            canonical_report_id("rpt-campus-2026-alpha"),
        )
        self.assertEqual(
            canonical_report_id("RPT-Campus-2026-Alpha"),
            "rpt-campus-2026-alpha",
        )

        # Rejections: empty, control chars, surrogates, REDACTION_MARKER
        for bad in (
            "",
            "   ",
            "\u1680",
            "\u200b",
            "rep-1\x00",
            "rep-1\n",
            "rep-1\r",
            "rep-1\t",
            "rep-1\u2028",
            "rep-1\u2029",
            "rep-\ud800",
            REDACTION_MARKER,
            "[redacted]",
            "  [ReDaCtEd]  ",
            "[\u200bREDACTED]",
            "\u1680[REDACTED]\u1680",
            "\uff3bREDACTED\uff3d",
            _EvilStr("rpt-1"),
            42,
            None,
        ):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(SubjectAccessValidationError):
                    canonical_report_id(bad)  # type: ignore[arg-type]

    def test_canonical_token_appeal_via_and_claim_kind_block_confusables(self):
        # R3 [P1] appeal gating witnesses
        self.assertEqual(canonical_appeal_via("SELF_ASSERTED"), "self_asserted")
        self.assertEqual(
            canonical_appeal_via("self_asserted\u200b"), "self_asserted"
        )
        self.assertEqual(
            canonical_appeal_via("  self_asserted\U00013441\ufeff  "),
            "self_asserted",
        )
        self.assertEqual(canonical_appeal_via("RECEIPT"), "receipt")
        self.assertEqual(
            canonical_claim_kind("UNCOVERED_CLAIM"), "uncovered_claim"
        )
        self.assertEqual(
            canonical_claim_kind("uncovered_claim\u200b"), "uncovered_claim"
        )
        self.assertEqual(canonical_claim_kind("REPORT"), "report")
        self.assertEqual(canonical_token("FaceTime-Audio"), "facetime-audio")

        # R3 [P2] U+017F Long S, U+212A Kelvin, Cyrillic & fullwidth confusables
        # MUST be rejected before any casefold/NFKC grant!
        confusables = [
            "\u017fm\u017f",              # Long S -> would casefold to "sms"
            "\u017felf_asserted",         # Long S -> would casefold to "self_asserted"
            "uncovered_\u212alaim",       # Kelvin sign -> would casefold to "k"
            "\u212a",                     # Kelvin sign alone
            "s\u0435lf_asserted",         # Cyrillic 'е' (U+0435)
            "r\u0435ceipt",               # Cyrillic 'е'
            "\uff53elf_asserted",         # Fullwidth Latin 'ｓ'
            "t\u0435l",                   # Cyrillic scheme confusable
            "self asserted",              # Internal space
            "re\x00ceipt",                # Cc NUL
            "re\nceipt",                  # Cc LF
            "re\rceipt",                  # Cc CR
            "re\tceipt",                  # Cc TAB
            "re\x1bceipt",                # Cc ESC
            "re\x7fceipt",                # Cc DEL
            "re\u2028ceipt",              # Zl Line Separator
            "re\u2029ceipt",              # Zp Paragraph Separator
            "self_asserted\x00",
            "uncovered_claim\n",
            "report\r",
            "",
            "   ",
            "\u200b",
            REDACTION_MARKER,
            "[redacted]",
            "[\u200bREDACTED]",
            "ok\ud800",
            _EvilStr("self_asserted"),
            99,
            None,
        ]
        for bad in confusables:
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(SubjectAccessValidationError):
                    canonical_token(bad)  # type: ignore[arg-type]
                with self.assertRaises(SubjectAccessValidationError):
                    canonical_appeal_via(bad)  # type: ignore[arg-type]
                with self.assertRaises(SubjectAccessValidationError):
                    canonical_claim_kind(bad)  # type: ignore[arg-type]

    def test_reserved_default_ignorable_code_points_stripped_everywhere(self):
        reserved_cps = (
            "\u2065",
            "\ufff0",
            "\ufff8",
            "\U000e0000",
            "\U000e0002",
            "\U000e001f",
            "\U000e0080",
            "\U000e00ff",
            "\U000e01f0",
            "\U000e0fff",
        )
        for ch in reserved_cps:
            with self.subTest(cp=hex(ord(ch))):
                self.assertEqual(strip_invisible_chars(f"a{ch}b"), "ab")
                self.assertEqual(
                    canonical_identity(f"Alice{ch}@Example.EDU"),
                    "alice@example.edu",
                )
                self.assertEqual(canonical_report_id(f"RPT-1{ch}"), "rpt-1")
                self.assertEqual(
                    canonical_appeal_via(f"self_asserted{ch}"), "self_asserted"
                )
                self.assertEqual(
                    canonical_claim_kind(f"uncovered_claim{ch}"),
                    "uncovered_claim",
                )
                self.assertEqual(
                    collect_implicated_refs(
                        {f"implicated_refs{ch}": [f"Alice{ch}@Example.EDU"]}
                    ),
                    frozenset({"alice@example.edu"}),
                )
                with self.assertRaises(SubjectAccessValidationError):
                    canonical_identity(f"{REDACTION_MARKER}{ch}")
                with self.assertRaises(SubjectAccessValidationError):
                    canonical_report_id(f"{REDACTION_MARKER}{ch}")
                with self.assertRaises(SubjectAccessValidationError):
                    canonical_token(f"{REDACTION_MARKER}{ch}")


class CanonicalBundleSerializationTest(unittest.TestCase):
    def test_deterministic_bytes_and_sha256_across_key_orderings(self):
        bundle_a = {
            "z": 1,
            "a": {"d": "café", "c": [True, None, 2]},
            "m": "ok",
        }
        bundle_b = {
            "m": "ok",
            "a": {"c": [True, None, 2], "d": "café"},
            "z": 1,
        }
        bytes_a = canonical_bundle_bytes(bundle_a)
        bytes_b = canonical_bundle_bytes(bundle_b)
        self.assertEqual(bytes_a, bytes_b)
        self.assertEqual(
            bytes_a,
            '{"a":{"c":[true,null,2],"d":"café"},"m":"ok","z":1}'.encode(
                "utf-8"
            ),
        )
        sha_a = canonical_bundle_sha256(bundle_a)
        sha_b = canonical_bundle_sha256(bundle_b)
        self.assertEqual(sha_a, sha_b)
        self.assertEqual(sha_a, hashlib.sha256(bytes_a).hexdigest())

    def test_negative_zero_normalizes_to_positive_zero_without_mutation(self):
        import math

        neg_doc = {"x": -0.0, "nested": [-0.0, {"y": -0.0, "z": 1.5}]}
        pos_doc = {"x": 0.0, "nested": [0.0, {"y": 0.0, "z": 1.5}]}
        self.assertEqual(
            canonical_bundle_bytes(neg_doc), canonical_bundle_bytes(pos_doc)
        )
        self.assertEqual(
            canonical_bundle_bytes(neg_doc),
            b'{"nested":[0.0,{"y":0.0,"z":1.5}],"x":0.0}',
        )
        self.assertEqual(
            canonical_bundle_sha256(neg_doc), canonical_bundle_sha256(pos_doc)
        )
        self.assertEqual(canonical_bundle_bytes(-0.0), b"0.0")
        # Caller's original structure must not be mutated
        self.assertLess(math.copysign(1.0, neg_doc["x"]), 0.0)
        self.assertLess(math.copysign(1.0, neg_doc["nested"][0]), 0.0)

    def test_serialization_fails_closed_on_invalid_structures(self):
        cases = (
            ("nan", {"x": float("nan")}),
            ("inf", {"x": float("inf")}),
            ("lone_surrogate", {"x": "lone\ud800surrogate"}),
            ("evil_str", {"x": _EvilStr("sneaky")}),
            ("oversized_int", {"x": 10**MAX_INT_DIGITS}),
        )
        for label, bad in cases:
            with self.subTest(case=label):
                with self.assertRaises(SubjectAccessValidationError):
                    canonical_bundle_bytes(bad)
                with self.assertRaises(SubjectAccessValidationError):
                    canonical_bundle_sha256(bad)


class CollectImplicatedRefsTest(unittest.TestCase):
    def test_collects_nested_provenance_meta_and_implicated_refs_containers(self):
        bundle = {
            "owner": "owner@example.edu",
            "body": "mention of bystander@example.org outside implicated_refs",
            "implicated_refs": ["Alice@Example.EDU"],
            "cards": [
                {
                    "card_id": "card-1",
                    "provenance": {
                        "revision": 42,
                        "verified": True,
                        "note": None,
                        "implicated_refs": [
                            "  Bob\u200b@Example.ORG  ",
                            ["Carol@Example.EDU"],
                        ],
                        "meta": {
                            "IMPLICATED_REFS": {
                                "primary": "reporter-of:RPT-2026-Alpha",
                                "extra": ["Dave@Example.EDU"],
                            }
                        },
                    },
                    "meta": {
                        "implicated_refs\u200b": "Eve@Example.EDU",
                        "\u1680implicated_ref\u1680": "Frank@Example.EDU",
                        "other_count": 3,
                    },
                }
            ],
        }
        got = collect_implicated_refs(bundle)
        self.assertIsInstance(got, frozenset)
        self.assertEqual(
            got,
            frozenset(
                {
                    "alice@example.edu",
                    "bob@example.org",
                    "carol@example.edu",
                    "reporter-of:rpt-2026-alpha",
                    "dave@example.edu",
                    "eve@example.edu",
                    "frank@example.edu",
                }
            ),
        )
        self.assertNotIn("owner@example.edu", got)
        self.assertNotIn("bystander@example.org", got)

    def test_collects_at_max_depth_and_raises_beyond_never_silently_drops(self):
        # Build nested provenance/meta chain placing the ref leaf at exact MAX_DEPTH
        # depth 0: root dict -> ... -> depth 62: {"implicated_refs": ["alice@example.edu"]}
        # leaf string is at depth 64 == MAX_DEPTH
        cur: object = {"implicated_refs": ["Alice@Example.EDU"]}
        for i in range(MAX_DEPTH - 2):
            key = "provenance" if i % 2 == 0 else "meta"
            cur = {key: cur}
        self.assertEqual(
            collect_implicated_refs(cur),
            frozenset({"alice@example.edu"}),
        )

        # One level deeper (depth 65 > MAX_DEPTH) MUST raise, NEVER drop!
        too_deep = {"provenance": cur}
        with self.assertRaises(SubjectAccessValidationError):
            collect_implicated_refs(too_deep)

    def test_empty_implicated_refs_containers_return_empty_frozenset(self):
        self.assertEqual(
            collect_implicated_refs({"implicated_refs": [], "meta": {"implicated_refs": {}}}),
            frozenset(),
        )

    def test_rejects_malformed_non_string_int_or_redacted_implicated_entries(self):
        malformed_bundles = [
            {"implicated_refs": 12345},
            {"implicated_refs": [12345]},
            {"provenance": {"implicated_refs": [True]}},
            {"meta": {"implicated_refs": [1.5]}},
            {"implicated_refs": None},
            {"implicated_refs": [None]},
            {"implicated_refs": {"witness": 99}},
            {"implicated_refs": [""]},
            {"implicated_refs": ["   "]},
            {"implicated_refs": ["\u200b"]},
            {"implicated_refs": [REDACTION_MARKER]},
            {"implicated_refs": ["[redacted]"]},
            {"implicated_refs": [f"reporter-of:{REDACTION_MARKER}"]},
            {"implicated_refs": ["bad\ud800ref"]},
            {"implicated_refs": [_EvilStr("alice@example.edu")]},
        ]
        for bad in malformed_bundles:
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(SubjectAccessValidationError):
                    collect_implicated_refs(bad)

    def test_collect_implicated_refs_enforces_visit_budget_and_cycles(self):
        cyc: dict = {"implicated_refs": ["alice@example.edu"]}
        cyc["self"] = cyc
        with self.assertRaises(SubjectAccessValidationError):
            collect_implicated_refs(cyc)

        dag: list = ["alice@example.edu"]
        for _ in range(20):
            dag = [dag, dag]
        with self.assertRaises(SubjectAccessValidationError):
            collect_implicated_refs({"implicated_refs": dag}, max_visits=1000)

    def test_implicated_scope_in_implicated_ref_keys_and_route_card_routing_exception(self):
        """#2805: `route_card` seals W6-3 elevated chains under `implicated_scope`."""
        self.assertIn("implicated_scope", core.IMPLICATED_REF_KEYS)

        # Realistic `packages/spine/route/apply.py::route_card` `routing_exception` payload
        routing_exception_event = {
            "event_type": "routing_exception",
            "payload": {
                "reason": (
                    "elevated card: the resolved chain is presumptively "
                    "implicated (W6-3), and no shield-cleared assignment "
                    "surface exists yet (0015) — a named human must place this "
                    "card"
                ),
                "issue_class": "safety.access",
                "issue_class_run": "run-2026-01",
                "implicated_scope": [
                    "Backup-Lead@Example.EDU",
                    "Owner-Dean@Example.ORG",
                    "reporter-of:RPT-2805-Elev",
                ],
                "implicated_scope_basis": "presumed_from_resolved_chain",
                "reached": ["hall-north", "entr-west"],
                "unknown_entities": [],
                "graph_release": "rel-2026-12",
                "_actor": {"type": "system_job", "ref": "route.resolve"},
                "intake_distress": True,
            },
        }
        got = collect_implicated_refs(routing_exception_event)
        self.assertEqual(
            got,
            frozenset(
                {
                    "backup-lead@example.edu",
                    "owner-dean@example.org",
                    "reporter-of:rpt-2805-elev",
                }
            ),
        )
        # Sibling metadata keys (`implicated_scope_basis`, `reached`, `_actor`, etc.)
        # must NEVER be swept into the implicated identity set.
        self.assertNotIn("presumed_from_resolved_chain", got)
        self.assertNotIn("route.resolve", got)
        self.assertNotIn("hall-north", got)

    def test_implicated_scope_handles_case_invisibles_nesting_and_empty_containers(self):
        """#2805: `implicated_scope` matches case-folded / invisible-padded keys and nested shapes."""
        bundle = {
            "events": [
                {
                    "payload": {
                        "IMPLICATED_SCOPE": "Single-Seat@Example.EDU",
                        "implicated_scope_basis": "presumed_from_resolved_chain",
                    }
                },
                {
                    "provenance": {
                        "implicated_scope\u200b": [
                            "  Nested-One@Example.EDU  ",
                            ["Nested-Two@Example.ORG"],
                        ],
                        "meta": {
                            "\u1680Implicated_Scope\u1680": {
                                "owner": "Dict-Owner@Example.EDU",
                                "backups": ["Dict-Backup@Example.EDU"],
                            }
                        },
                    }
                },
                {
                    "payload": {
                        "implicated_scope": [],
                    }
                },
            ]
        }
        self.assertEqual(
            collect_implicated_refs(bundle),
            frozenset(
                {
                    "single-seat@example.edu",
                    "nested-one@example.edu",
                    "nested-two@example.org",
                    "dict-owner@example.edu",
                    "dict-backup@example.edu",
                }
            ),
        )
        self.assertEqual(
            collect_implicated_refs({"implicated_scope": [], "meta": {"implicated_scope": {}}}),
            frozenset(),
        )

    def test_implicated_scope_fails_closed_on_malformed_depth_and_budget(self):
        """#2805: malformed values, depth overflow, and DAG blowups under `implicated_scope` fail closed."""
        for bad in (
            {"implicated_scope": None},
            {"implicated_scope": 123},
            {"implicated_scope": [None]},
            {"implicated_scope": [True]},
            {"implicated_scope": [""]},
            {"implicated_scope": ["   "]},
            {"implicated_scope": ["\u200b"]},
            {"implicated_scope": [REDACTION_MARKER]},
            {"implicated_scope": ["[redacted]"]},
            {"implicated_scope": [f"reporter-of:{REDACTION_MARKER}"]},
            {"implicated_scope": ["bad\ud800ref"]},
            {"implicated_scope": [_EvilStr("owner@example.edu")]},
        ):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(SubjectAccessValidationError):
                    collect_implicated_refs(bad)

        cur: object = {"implicated_scope": ["Owner@Example.EDU"]}
        for i in range(MAX_DEPTH - 2):
            cur = {"provenance" if i % 2 == 0 else "meta": cur}
        self.assertEqual(
            collect_implicated_refs(cur),
            frozenset({"owner@example.edu"}),
        )
        with self.assertRaises(SubjectAccessValidationError):
            collect_implicated_refs({"provenance": cur})

        dag: list = ["owner@example.edu"]
        for _ in range(20):
            dag = [dag, dag]
        with self.assertRaises(SubjectAccessValidationError):
            collect_implicated_refs({"implicated_scope": dag}, max_visits=1000)


if __name__ == "__main__":
    unittest.main()
