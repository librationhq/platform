"""Regression and soundness tests for road/tier.py walled() and indexed named_by().
    python3 -I -B road/test_tier_named_by_speedup.py"""
import os
import random
import string
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import tier  # noqa: E402


def _plain_named_by(path, tests):
    name = path.rstrip("/").rsplit("/", 1)[-1] or tier._norm(path) or path
    if not name:
        return None
    return next((rel for rel, text in tests.items() if name in text), None)


class TestTierNamedBySpeedup(unittest.TestCase):
    def test_walled_parity_and_unknown_key_error(self):
        for klass, needs in tier.NEEDS.items():
            expected = any(flag in needs for flag in tier.ASKED)
            self.assertEqual(tier.walled(klass), expected, klass)
        with self.assertRaises(KeyError):
            tier.walled("NO_SUCH_CLASS")

    def test_unicode_isspace_matches_str_split_across_all_code_points(self):
        mismatches = []
        for cp in range(0x110000):
            ch = chr(cp)
            if ch.isspace() != (len(("a" + ch + "b").split()) == 2):
                mismatches.append(cp)
        self.assertEqual(mismatches, [])

    def test_named_by_exact_parity_across_edge_inputs_and_ordering(self):
        tests = {
            "packages/spine/tests/test_alpha.py": (
                'open("ARCHITECTURE.md")\n'
                'note = "space\u00a0nbsp.md"\n'
                'line = "sep\u2028line.md"\n'
                'para = "sep\u2029para.md"\n'
                'wide = "ideo\u3000space.md"\n'
                'nel = "next\x85line.md"\n'
                'tab = "has\ttab.md"\n'
                'bom = "with\ufeffbom.md"\n'
                'slash = "/"\n'
                'dup = "SHARED.md"\n'
            ),
            "packages/spine/tests/test_beta.py": (
                'dup = "SHARED.md"\n'
                'only_beta = "BETA_ONLY.md"\n'
                'sub = "prefix_TARGET.md_suffix"\n'
            ),
        }
        paths = [
            "ARCHITECTURE.md",
            "docs/TECTURE.md",
            "docs/SHARED.md",
            "docs/BETA_ONLY.md",
            "docs/TARGET.md",
            "docs/missing_0.md",
            "docs/missing_1.md",
            "docs/missing_2.md",
            "docs/missing_3.md",
            "docs/missing_4.md",
            "docs/missing_5.md",
            "docs/space\u00a0nbsp.md",
            "docs/sep\u2028line.md",
            "docs/sep\u2029para.md",
            "docs/ideo\u3000space.md",
            "docs/next\x85line.md",
            "docs/has\ttab.md",
            "docs/with\ufeffbom.md",
            "docs/missing\u00a0nbsp.md",
            "",
            "/",
            "///",
            "a/",
            "docs/sub_of_bom_\ufeffbom.md",
        ]
        for path in paths:
            with self.subTest(path=path):
                self.assertEqual(tier.named_by(path, tests), _plain_named_by(path, tests))
        # Ordering strictly returns the first matching test file
        self.assertEqual(tier.named_by("x/SHARED.md", tests), "packages/spine/tests/test_alpha.py")
        # Tail bucket for ".md" was promoted after _TAIL_THRESHOLD misses and still finds later hits
        idx = tier._words[id(tests)][1]
        self.assertIn(".md", idx["by_tail"])
        self.assertEqual(tier.named_by("z/TARGET.md", tests), "packages/spine/tests/test_beta.py")

    def test_empty_tests_and_empty_contents(self):
        empty = {}
        blank = {"packages/spine/tests/test_empty.py": ""}
        for tests in (empty, blank):
            for path in ("README.md", "docs/a b.md", "", "/"):
                self.assertIsNone(tier.named_by(path, tests))

    def test_adversarial_random_suffixes_respects_cache_caps(self):
        rng = random.Random(7)
        corpus_tokens = [f"tok_{i}_alpha.py" for i in range(600)]
        tests = {
            "packages/spine/tests/test_a.py": "\n".join(corpus_tokens[:300]),
            "packages/spine/tests/test_b.py": "\n".join(corpus_tokens[300:]) + "\nkeep_hit.zz9\n",
        }
        alphabet = string.ascii_lowercase + string.digits
        for i in range(2000):
            ext = "".join(rng.choices(alphabet, k=3))
            path = f"evidence/gone/item_{i}.{ext}"
            self.assertIsNone(tier.named_by(path, tests))
        self.assertEqual(tier.named_by("x/keep_hit.zz9", tests), "packages/spine/tests/test_b.py")
        idx = tier._words[id(tests)][1]
        self.assertLessEqual(len(idx["by_tail"]), tier._MAX_TAIL_BUCKETS)
        self.assertLessEqual(len(idx["tail_hits"]), tier._MAX_TAIL_TRACKED)
        self.assertLessEqual(len(idx["by_char"]), tier._MAX_CHAR_BUCKETS)

    def test_adversarial_unseen_unicode_allocates_zero_buckets(self):
        tests = {"packages/spine/tests/test_u.py": "plain_ascii_token.md\n"}
        for i in range(2000):
            ch = chr(0x4E00 + i)
            self.assertIsNone(tier.named_by(f"docs/file_{ch}.md", tests))
        idx = tier._words[id(tests)][1]
        self.assertEqual(idx["by_char"], {})
        self.assertEqual(idx["by_tail"], {})
        self.assertIsNone(idx["joined"])

    def test_by_char_cap_and_joined_fallback_preserve_exact_parity(self):
        chars = [chr(0x3400 + i) for i in range(160)]
        tokens = [f"p{ch}aq" for ch in chars]
        # Repeat 'a' and 'b' across enough tokens so every `ch` has lower sampled frequency than 'a'/'b'
        padding = ["ab" * 4 + f"_{i}" for i in range(40)]
        tests = {
            "packages/spine/tests/test_first.py": "\n".join(padding + tokens[:80]),
            "packages/spine/tests/test_second.py": "\n".join(tokens[80:]),
        }
        # Query 2-char names (tail == "") across 160 distinct rare chars so by_char fills to _MAX_CHAR_BUCKETS and spills to joined
        for idx_i, ch in enumerate(chars):
            hit_path = f"docs/{ch}a"
            miss_path = f"docs/{ch}b"
            expected = "packages/spine/tests/test_first.py" if idx_i < 80 else "packages/spine/tests/test_second.py"
            self.assertEqual(tier.named_by(hit_path, tests), expected)
            self.assertIsNone(tier.named_by(miss_path, tests))
        idx = tier._words[id(tests)][1]
        self.assertEqual(len(idx["by_char"]), tier._MAX_CHAR_BUCKETS)
        self.assertIsNotNone(idx["joined"])

    def test_high_frequency_char_falls_back_to_joined_without_allocating_bucket(self):
        # Every token contains 'a' and 'b', so both exceed char_limit (25% of sampled tokens)
        tokens = [f"ab_tok_{i}" for i in range(160)]
        tests = {
            "packages/spine/tests/test_common_a.py": "\n".join(tokens[:80]),
            "packages/spine/tests/test_common_b.py": "\n".join(tokens[80:]) + "\nab_hit\n",
        }
        # 2-char names (tail == "") made solely of high-frequency chars fall back to joined without creating by_char buckets
        self.assertEqual(tier.named_by("docs/ab", tests), "packages/spine/tests/test_common_a.py")
        self.assertIsNone(tier.named_by("docs/ba", tests))
        idx = tier._words[id(tests)][1]
        self.assertEqual(idx["by_char"], {})
        self.assertIsNotNone(idx["joined"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
