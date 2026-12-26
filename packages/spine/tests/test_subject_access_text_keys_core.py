"""Core unit tests for PR-504b-1a subject-access text-key primitives.

Covers closed redaction marker validation, linear O(N) text projection and
Unicode idempotence, bounded RFC 3986 percent-decoding, and the frozen
`IdentityKeySet` container. Zero database dependency; fictional data only
(`@example.edu`, `@example.org`, `555-01xx` lines).
"""
from __future__ import annotations

from dataclasses import FrozenInstanceError
import gc
import time
import unicodedata
import unittest

from packages.spine import subject_access_text_keys as tk


class _HostileStr(str):
    """Hostile str subclass attempting to bypass equality/hash invariants."""

    def __eq__(self, other: object) -> bool:
        return True

    def __hash__(self) -> int:
        return 0


class _HostileInt(int):
    pass


class _HostileTuple(tuple):
    pass


class _HostileFrozenset(frozenset):
    pass


class _HostileKeySet(tk.IdentityKeySet):
    pass


class PublicSurfaceTests(unittest.TestCase):
    def test_explicit_all_and_constants(self) -> None:
        expected_all = {
            "DEFAULT_REDACTION_MARKER",
            "MAX_TEXT_BYTES",
            "MAX_UNQUOTE_ROUNDS",
            "IdentityKeySet",
            "ProjectedText",
            "fold_text",
            "has_percent_encoding",
            "project_text",
            "unquote_bounded",
            "validate_redaction_marker",
        }
        self.assertLessEqual(expected_all, set(tk.__all__))
        self.assertEqual(len(tk.__all__), len(set(tk.__all__)))
        self.assertEqual(tk.DEFAULT_REDACTION_MARKER, "[REDACTED]")
        self.assertEqual(tk.MAX_TEXT_BYTES, 1_048_576)
        self.assertEqual(tk.MAX_UNQUOTE_ROUNDS, 4)
        self.assertEqual(tk._EMPTY_KEYS, (frozenset(), frozenset()))
        self.assertTrue(hasattr(tk, "_KeyPair"))


class ClosedMarkerPolicyTests(unittest.TestCase):
    def test_valid_markers_pass_through_unchanged(self) -> None:
        for tag in (
            tk.DEFAULT_REDACTION_MARKER,
            "[A]",
            "[WITHHELD]",
            "[MASKED_PII]",
            "[A-1_Z]",
            "[" + "A" * 32 + "]",
        ):
            with self.subTest(tag=tag):
                self.assertEqual(tk.validate_redaction_marker(tag), tag)

    def test_rejects_malformed_and_hostile_markers_without_reflection(self) -> None:
        secret = "[SECRET_LEAK:alice@example.org]"
        bad: list[object] = [
            None,
            b"[REDACTED]",
            123,
            True,
            _HostileStr("[REDACTED]"),
            "",
            "[]",
            "REDACTED",
            "[redacted]",
            "[Redacted]",
            "[1REDACTED]",
            "[_REDACTED]",
            "[-REDACTED]",
            "[REDACTED ]",
            "[ REDACTED]",
            "[REDACTED]]",
            "[[REDACTED]",
            "[REDACTED]\n",
            "[REDACTED\n]",
            "[REDACTED\x00]",
            "[REDACTED\u200b]",
            "[REDACTED:1]",
            "[REDACTED@1]",
            "[REDACTED.1]",
            "[REDACTED!]",
            "[R\u0415DACTED]",  # Cyrillic capital IE
            "[" + "A" * 33 + "]",
            secret,
        ]
        for candidate in bad:
            with self.subTest(candidate=repr(candidate)):
                with self.assertRaises(ValueError) as ctx:
                    tk.validate_redaction_marker(candidate)
                # Static error text must never reflect untrusted input.
                self.assertNotIn("SECRET_LEAK", str(ctx.exception))
                self.assertNotIn("example.org", str(ctx.exception))


class ProjectedTextAndFoldingTests(unittest.TestCase):
    def _assert_invariants(self, proj: tk.ProjectedText, raw: str) -> None:
        self.assertIs(type(proj), tk.ProjectedText)
        self.assertEqual(proj.text, raw)
        n = len(proj.folded)
        self.assertIs(type(proj.raw_indices), tuple)
        self.assertIs(type(proj.raw_ends), tuple)
        self.assertEqual(len(proj.raw_indices), n)
        self.assertEqual(len(proj.raw_ends), n)
        for i in range(n):
            start = proj.raw_indices[i]
            end = proj.raw_ends[i]
            self.assertIs(type(start), int)
            self.assertIs(type(end), int)
            self.assertGreaterEqual(start, 0)
            self.assertLess(start, end)
            self.assertLessEqual(end, len(raw))
            if i > 0:
                self.assertLessEqual(proj.raw_indices[i - 1], start)
                self.assertLessEqual(proj.raw_ends[i - 1], end)

    def test_empty_ascii_and_exact_slice_reconstruction(self) -> None:
        empty = tk.project_text("")
        self._assert_invariants(empty, "")
        self.assertEqual(empty.folded, "")
        self.assertEqual(empty.raw_span(0, 0), (0, 0))
        self.assertEqual(empty.raw_slice(0, 0), "")

        raw = "Alice@Example.ORG\tline2\r\n"
        proj = tk.project_text(raw)
        self._assert_invariants(proj, raw)
        self.assertEqual(proj.folded, "alice@example.org\tline2\r\n")
        self.assertEqual(tk.fold_text(raw), proj.folded)
        self.assertEqual(proj.raw_slice(0, 17), "Alice@Example.ORG")
        self.assertEqual(proj.raw_span(5, 5), (5, 5))
        self.assertEqual(proj.raw_slice(5, 5), "")
        self.assertEqual(proj.raw_span(len(proj.folded), len(proj.folded)), (len(raw), len(raw)))

    def test_combining_marks_invisibles_controls_and_expansions(self) -> None:
        # Combining marks absorb onto preceding letter or separator.
        raw_sep = "a-\u0301b-\u0301c"
        p_sep = tk.project_text(raw_sep)
        self._assert_invariants(p_sep, raw_sep)
        self.assertEqual(p_sep.folded, "a-b-c")
        self.assertEqual(p_sep.raw_slice(1, 2), "-\u0301")
        self.assertEqual(p_sep.raw_slice(0, 5), raw_sep)

        # Multiple combining marks on an email local char.
        raw_email = "a\u0301\u0308@example.edu"
        p_email = tk.project_text(raw_email)
        self._assert_invariants(p_email, raw_email)
        self.assertEqual(p_email.folded, "a@example.edu")
        self.assertEqual(p_email.raw_slice(0, 1), "a\u0301\u0308")

        # Combining mark after contiguous invisibles or stripped ASCII controls absorbs cleanly.
        for sample in ("a\u200b\u0301", "a\u200b\u200c\u0301\u0308", "a\x00\u0301"):
            with self.subTest(sample=repr(sample)):
                p = tk.project_text(sample)
                self._assert_invariants(p, sample)
                self.assertEqual(p.folded, "a")
                self.assertEqual(p.raw_span(0, 1), (0, len(sample)))
                self.assertEqual(p.raw_slice(0, 1), sample)

        # Trailing invisible without a following combining mark is not absorbed.
        p_inv = tk.project_text("a\u200bb")
        self._assert_invariants(p_inv, "a\u200bb")
        self.assertEqual(p_inv.folded, "ab")
        self.assertEqual(p_inv.raw_slice(0, 1), "a")
        self.assertEqual(p_inv.raw_slice(1, 2), "b")
        self.assertEqual(p_inv.raw_slice(0, 2), "a\u200bb")

        # Leading combining mark and all-invisible input do not crash.
        p_lead = tk.project_text("\u0301abc")
        self._assert_invariants(p_lead, "\u0301abc")
        self.assertEqual(p_lead.folded, "abc")
        self.assertEqual(p_lead.raw_indices[0], 1)

        p_only_inv = tk.project_text("\u200b\u202e\x00\x7f\u0301")
        self._assert_invariants(p_only_inv, "\u200b\u202e\x00\x7f\u0301")
        self.assertEqual(p_only_inv.folded, "")
        self.assertEqual(p_only_inv.raw_span(0, 0), (0, 0))

        # Multi-character expansion + trailing combining mark updates full expansion span.
        raw_lig = "\ufb01\u0301x"
        p_lig = tk.project_text(raw_lig)
        self._assert_invariants(p_lig, raw_lig)
        self.assertEqual(p_lig.folded, "fix")
        self.assertEqual(p_lig.raw_span(0, 1), (0, 2))
        self.assertEqual(p_lig.raw_span(0, 2), (0, 2))
        self.assertEqual(p_lig.raw_slice(0, 2), "\ufb01\u0301")
        self.assertEqual(p_lig.raw_slice(2, 3), "x")

        # High-expansion NFKD character (U+FDFA -> 18 chars) preserves invariants.
        p_fdfa = tk.project_text("\ufdfa")
        self._assert_invariants(p_fdfa, "\ufdfa")
        self.assertEqual(len(p_fdfa.folded), 18)
        self.assertEqual(p_fdfa.raw_slice(0, len(p_fdfa.folded)), "\ufdfa")

        # Halfwidth Katakana combining sound marks (U+FF9E, U+FF9F; category Lm,
        # NFKD -> Mn) absorb into the preceding character's source span.
        for sample, end_idx in (
            ("\uff76\uff9e", 1),
            ("\uff8a\uff9f", 1),
            ("\uff80\uff85\uff76\uff9e", 3),
        ):
            with self.subTest(sample=repr(sample)):
                p_hw = tk.project_text(sample)
                self._assert_invariants(p_hw, sample)
                self.assertEqual(len(p_hw.folded), end_idx)
                self.assertEqual(p_hw.raw_slice(0, end_idx), sample)

    def test_confusables_invisibles_bidi_pua_nonchars_and_digits(self) -> None:
        # Cyrillic/Greek homoglyphs + fullwidth @ + CJK dot + ZWSP + RLO.
        raw = "\u0430lic\u0435\u200b\u202e\uff20\u0435x\u03b1mple\u3002\u03bfrg"
        proj = tk.project_text(raw)
        self._assert_invariants(proj, raw)
        self.assertEqual(proj.folded, "alice@example.org")

        # Math alphanumeric, superscript, punctuation confusables, and non-ASCII Nd digits.
        raw_sym = "\U0001d41a\u00b2\u2795\u2212\u3010\u3011\u201c\u201d\u2018\u2019\u0660\u0669"
        self.assertEqual(tk.fold_text(raw_sym), "a2+-[]\"\"''09")

        # Space separators (NBSP, Zl, Zp, ideographic space) normalize to ASCII space.
        self.assertEqual(tk.fold_text("a\u00a0b\u2028c\u2029d\u3000e"), "a b c d e")

        # Dotted I, sharp S, Kelvin sign, Long S.
        self.assertEqual(tk.fold_text("\u0130\u00df\u1e9e\u212a\u017f"), "issssks")

        # Uppercase Cyrillic & Greek visual homoglyphs.
        self.assertEqual(
            tk.fold_text(
                "\u0410\u0412\u0421\u0415\u041d\u0406\u0408\u041a"
                "\u041c\u041e\u0420\u0405\u0422\u0425\u04ae"
            ),
            "abcehijkmopstxy",
        )
        self.assertEqual(
            tk.fold_text(
                "\u0391\u0392\u0395\u0396\u0397\u0399\u039a\u039c"
                "\u039d\u039f\u03a1\u03a4\u03a5\u03a7"
            ),
            "abezhikmnoptyx",
        )

        # Final/lunate sigmas, double prime, and Unicode §3.13 D145/D146 Greek pairs.
        self.assertEqual(tk.fold_text("ali\u03c2e ali\u03f2e \u03f9 \u2033hi\u2033"),
                         'alice alice c "hi"')
        for lhs, rhs in (
            ("\u0391\u0342\u0345", "\u1fb7"),
            ("\u0391\u0345", "\u1fbc"),
            ("\u03b1\u0345", "\u1fb3"),
            ("\u03a9\u0342\u0345", "\u1ff7"),
        ):
            with self.subTest(lhs=lhs, rhs=rhs):
                self.assertEqual(tk.fold_text(lhs), tk.fold_text(rhs))

        # Spacing diacritics (Sk) do not inject spurious spaces.
        for sk_char in ("\u00b4", "\u00a8", "\u00af", "\u02dc", "\u00b8"):
            with self.subTest(sk=f"U+{ord(sk_char):04X}"):
                self.assertEqual(tk.fold_text("ops-jose" + sk_char), "ops-jose")

        # Private Use Area (Co) and all 66 Unicode noncharacters are stripped.
        all_66_nonchars = "".join(
            [chr(cp) for cp in range(0xFDD0, 0xFDF0)]
            + [chr((plane << 16) | low) for plane in range(17) for low in (0xFFFE, 0xFFFF)]
        )
        self.assertEqual(len(all_66_nonchars), 66)
        pua_nonchar = "a\ue000\uf8ff\U000f0000\U0010fffdl" + all_66_nonchars + "ice@example.org"
        self.assertEqual(tk.fold_text(pua_nonchar), "alice@example.org")

        # Zero dead or overlapping entries in _PRE_CONFUSABLE / _POST_CONFUSABLE.
        self.assertFalse(set(tk._PRE_CONFUSABLE) & set(tk._POST_CONFUSABLE))
        for ch, target in (*tk._PRE_CONFUSABLE.items(), *tk._POST_CONFUSABLE.items()):
            self.assertEqual(tk.fold_text(ch), target, f"dead confusable U+{ord(ch):04X}")

    def test_unicode_idempotence_and_nfc_nfd_equivalence_across_all_planes(self) -> None:
        # Exhaustive check across all 1,112,064 Unicode scalar values proves
        # fold_text(fold_text(s)) == fold_text(s) for arbitrary strings (homomorphism).
        for cp in range(0x110000):
            if 0xD800 <= cp <= 0xDFFF:
                continue
            ch = chr(cp)
            folded = tk.fold_text(ch)
            self.assertEqual(
                tk.fold_text(folded),
                folded,
                f"non-idempotent folding at U+{cp:04X}",
            )
            nfd = unicodedata.normalize("NFD", ch)
            if nfd != ch:
                self.assertEqual(
                    folded,
                    tk.fold_text(nfd),
                    f"NFC/NFD mismatch at U+{cp:04X}",
                )
            if cp >= 0x80 and not folded:
                cat = unicodedata.category(ch)
                if not tk._is_invisible_codepoint(ch, cat):
                    _, is_comb = tk._project_non_ascii_char(ch)
                    self.assertTrue(
                        is_comb,
                        f"non-invisible empty projection must absorb as combining at U+{cp:04X}",
                    )

    def test_projected_text_direct_construction_and_span_fail_closed(self) -> None:
        # Immutability.
        proj = tk.project_text("abc")
        with self.assertRaises(FrozenInstanceError):
            proj.folded = "xyz"  # type: ignore[misc]

        # Direct construction rejects bad types, lone surrogates, wrong lengths,
        # bool-as-int, out-of-bounds, and non-monotone spans.
        bad_ctor_args: list[tuple[object, object, object, object]] = [
            (_HostileStr("a"), "a", (0,), (1,)),
            ("a", _HostileStr("a"), (0,), (1,)),
            ("a\ud800", "a", (0,), (1,)),
            ("a", "a\ud800", (0,), (1,)),
            ("a", "a", [0], (1,)),
            ("a", "a", (0,), [1]),
            ("a", "a", _HostileTuple((0,)), (1,)),
            ("a", "a", (0,), _HostileTuple((1,))),
            ("ab", "ab", (0,), (1, 2)),
            ("ab", "ab", (0, 1), (1,)),
            ("ab", "ab", (False, 1), (1, 2)),
            ("ab", "ab", (0, 1), (True, 2)),
            ("ab", "ab", (_HostileInt(0), 1), (1, 2)),
            ("ab", "ab", (-1,), (1,)),
            ("a", "a", (0,), (0,)),
            ("a", "a", (1,), (1,)),
            ("a", "a", (0,), (2,)),
            ("ab", "ab", (1, 0), (2, 2)),
            ("ab", "ab", (0, 1), (2, 1)),
            ("ab", "ab", (0, 1), (2, 2)),  # overlapping distinct source spans
            ("ab", "ab", (0, 0), (1, 2)),  # inconsistent split-expansion ends
            ("a" * (tk.MAX_TEXT_BYTES + 1), "", (), ()),
        ]
        for args in bad_ctor_args:
            with self.subTest(args=repr(args)[:60]):
                with self.assertRaises(ValueError):
                    tk.ProjectedText(*args)  # type: ignore[arg-type]

        # raw_span / raw_slice reject non-exact int, bool, negative, inverted, and OOB indices.
        for s, e in (
            (False, 1),
            (0, True),
            (_HostileInt(0), 1),
            (0.0, 1),
            (-1, 1),
            (2, 1),
            (0, 4),
            (4, 4),
        ):
            with self.subTest(s=repr(s), e=repr(e)):
                with self.assertRaises(ValueError):
                    proj.raw_span(s, e)  # type: ignore[arg-type]
                with self.assertRaises(ValueError):
                    proj.raw_slice(s, e)  # type: ignore[arg-type]

    def test_project_and_fold_reject_bad_types_surrogates_and_bounds(self) -> None:
        for bad in (None, b"abc", 42, True, _HostileStr("abc")):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(ValueError):
                    tk.project_text(bad)
                with self.assertRaises(ValueError):
                    tk.fold_text(bad)

        with self.assertRaises(ValueError):
            tk.project_text("bad\ud800surrogate")
        with self.assertRaises(ValueError):
            tk.fold_text("bad\udfff")

        # Byte-length enforcement (ASCII and multi-byte UTF-8).
        with self.assertRaises(ValueError):
            tk.project_text("a" * 17, max_bytes=16)
        with self.assertRaises(ValueError):
            tk.project_text("\u00e9" * 9, max_bytes=16)
        # Exact boundary succeeds.
        self.assertEqual(tk.fold_text("\u00e9" * 8, max_bytes=16), "e" * 8)

        # Oversized or invalid max_bytes fail closed.
        for bad_max in (0, -1, True, False, 1.5, _HostileInt(16), "16", tk.MAX_TEXT_BYTES + 1):
            with self.subTest(bad_max=repr(bad_max)):
                with self.assertRaises(ValueError):
                    tk.project_text("ok", max_bytes=bad_max)  # type: ignore[arg-type]
                with self.assertRaises(ValueError):
                    tk.fold_text("ok", max_bytes=bad_max)  # type: ignore[arg-type]

    def test_linear_scaling_100kb_vs_400kb_adversarial_input(self) -> None:
        unit = "\u0430\u0301\u200b\uff20\u2212" + "12345"
        s100 = unit * (100_000 // len(unit.encode("utf-8")))
        s400 = s100 * 4
        tk.project_text(unit)
        gc.collect()

        times_100: list[float] = []
        p100 = tk.project_text(s100)
        for _ in range(3):
            t0 = time.process_time()
            p100 = tk.project_text(s100)
            times_100.append(max(time.process_time() - t0, 1e-6))

        times_400: list[float] = []
        p400 = tk.project_text(s400)
        for _ in range(3):
            t1 = time.process_time()
            p400 = tk.project_text(s400)
            times_400.append(time.process_time() - t1)

        dt100, dt400 = min(times_100), min(times_400)
        self.assertEqual(len(p400.folded), 4 * len(p100.folded))
        self.assertLess(dt400, 2.0)
        self.assertLess(dt400 / dt100, 10.0)


class BoundedPercentDecoderTests(unittest.TestCase):
    def test_has_percent_encoding_boundary_cases(self) -> None:
        for positive in (
            "alice%40example.org",
            "%2561",
            "%ff",
            "%00",
            "%aF",
            "%2G%41",
            "%%41",
        ):
            with self.subTest(positive=positive):
                self.assertTrue(tk.has_percent_encoding(positive))

        for negative in (
            "",
            "%",
            "%2",
            "%2G",
            "%GG",
            "100% clean",
            "alice@example.org",
            "\uff0540",  # fullwidth percent is not RFC 3986 ASCII %XX
        ):
            with self.subTest(negative=negative):
                self.assertFalse(tk.has_percent_encoding(negative))

        for bad in (None, b"%40", 40, _HostileStr("%40"), "bad\ud800%40"):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(ValueError):
                    tk.has_percent_encoding(bad)

        with self.assertRaises(ValueError):
            tk.has_percent_encoding("a" * 17, max_bytes=16)
        for bad_max in (0, -1, True, False, _HostileInt(16), tk.MAX_TEXT_BYTES + 1):
            with self.subTest(bad_max=repr(bad_max)):
                with self.assertRaises(ValueError):
                    tk.has_percent_encoding("ok", max_bytes=bad_max)  # type: ignore[arg-type]

    def test_unquote_bounded_rounds_malformed_and_invalid_utf8(self) -> None:
        # Pure RFC 3986 unquote preserves '+' verbatim (never turns '+' into space).
        self.assertEqual(tk.unquote_bounded("+12015550142"), "+12015550142")
        self.assertEqual(tk.unquote_bounded("a+b%20c"), "a+b c")
        self.assertEqual(tk.unquote_bounded("%C3%A9/%c3%a9"), "\u00e9/\u00e9")

        # Explicit round bounds 1..MAX_UNQUOTE_ROUNDS.
        nested_2 = "%" + "25" * 1 + "61"
        nested_3 = "%" + "25" * 2 + "61"
        nested_4 = "%" + "25" * 3 + "61"
        nested_5 = "%" + "25" * 4 + "61"
        self.assertEqual(tk.unquote_bounded(nested_2, max_rounds=1), "%61")
        self.assertEqual(tk.unquote_bounded(nested_2, max_rounds=2), "a")
        self.assertEqual(tk.unquote_bounded(nested_3, max_rounds=2), "%61")
        self.assertEqual(tk.unquote_bounded(nested_3, max_rounds=3), "a")
        self.assertEqual(tk.unquote_bounded(nested_4, max_rounds=3), "%61")
        self.assertEqual(tk.unquote_bounded(nested_4, max_rounds=4), "a")
        self.assertEqual(tk.unquote_bounded(nested_5, max_rounds=4), "%61")
        self.assertEqual(tk.unquote_bounded(nested_5), "%61")

        # Malformed '%' sequences pass through intact alongside valid escapes.
        self.assertEqual(tk.unquote_bounded("%"), "%")
        self.assertEqual(tk.unquote_bounded("%2"), "%2")
        self.assertEqual(tk.unquote_bounded("%2G"), "%2G")
        self.assertEqual(tk.unquote_bounded("%2G%41"), "%2GA")
        self.assertEqual(tk.unquote_bounded("%%41"), "%A")
        self.assertEqual(tk.unquote_bounded("%25%41"), "%A")

        # Invalid UTF-8 bytes, overlong UTF-8 slash, and UTF-8 surrogate bytes
        # decode via replacement char without crashing or introducing surrogates.
        self.assertEqual(tk.unquote_bounded("%ff%fe"), "\ufffd\ufffd")
        self.assertEqual(tk.unquote_bounded("%c0%af"), "\ufffd\ufffd")
        surr_out = tk.unquote_bounded("%ed%a0%80")
        self.assertEqual(surr_out, "\ufffd\ufffd\ufffd")
        self.assertEqual(surr_out.encode("utf-8"), b"\xef\xbf\xbd" * 3)

    def test_unquote_bounded_fail_closed_validation(self) -> None:
        for bad in (None, b"%40", 40, True, _HostileStr("%40"), "bad\ud800%40"):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(ValueError):
                    tk.unquote_bounded(bad)

        for bad_rounds in (
            0, -1, True, False, 1.5, _HostileInt(2), "2", tk.MAX_UNQUOTE_ROUNDS + 1,
        ):
            with self.subTest(bad_rounds=repr(bad_rounds)):
                with self.assertRaises(ValueError):
                    tk.unquote_bounded("%40", max_rounds=bad_rounds)  # type: ignore[arg-type]

        with self.assertRaises(ValueError):
            tk.unquote_bounded("a" * 17, max_bytes=16)
        for bad_max in (0, -1, True, False, _HostileInt(16), tk.MAX_TEXT_BYTES + 1):
            with self.subTest(bad_max=repr(bad_max)):
                with self.assertRaises(ValueError):
                    tk.unquote_bounded("%40", max_bytes=bad_max)  # type: ignore[arg-type]

    def test_unquote_bounded_linear_scaling(self) -> None:
        unit = "%252541%20"
        s100 = unit * (100_000 // len(unit))
        s400 = s100 * 4
        gc.collect()

        t0 = time.process_time()
        out100 = tk.unquote_bounded(s100)
        dt100 = max(time.process_time() - t0, 1e-6)

        t1 = time.process_time()
        out400 = tk.unquote_bounded(s400)
        dt400 = time.process_time() - t1

        self.assertEqual(out400, out100 * 4)
        self.assertLess(dt400, 2.0)
        self.assertLess(dt400 / dt100, 10.0)


class IdentityKeySetTests(unittest.TestCase):
    def test_empty_construction_immutability_and_basic_matching(self) -> None:
        empty = tk.IdentityKeySet.empty()
        self.assertIs(type(empty), tk.IdentityKeySet)
        self.assertTrue(empty.is_empty)
        self.assertEqual(empty.strict_keys, frozenset())
        self.assertEqual(empty.loose_keys, frozenset())

        k_email = ("email", "alice@example.org")
        k_phone = ("phone_e164", "+12015550142")
        k_uuid = ("uuid", "11111111-2222-4333-8444-55555555aaaa")
        ks = tk.IdentityKeySet(
            strict_keys=frozenset({k_email}),
            loose_keys=frozenset({k_email, k_phone, k_uuid}),
        )
        self.assertFalse(ks.is_empty)
        ks_copy = tk.IdentityKeySet(
            strict_keys=frozenset({k_email}),
            loose_keys=frozenset({k_email, k_phone, k_uuid}),
        )
        self.assertEqual(ks, ks_copy)
        self.assertEqual(hash(ks), hash(ks_copy))
        with self.assertRaises(FrozenInstanceError):
            ks.strict_keys = frozenset()  # type: ignore[misc]

        # Empty set matches nothing (strict or loose).
        self.assertFalse(empty.matches_strict(empty))
        self.assertFalse(empty.matches_loose(empty))
        self.assertFalse(empty.matches_strict(ks))
        self.assertFalse(empty.matches_loose(ks))
        self.assertFalse(ks.matches_strict(empty))
        self.assertFalse(ks.matches_loose(empty))

        # Strict match implies loose match; loose-only overlap matches loose but not strict.
        ks_strict_hit = tk.IdentityKeySet(
            strict_keys=frozenset({k_email}),
            loose_keys=frozenset({k_email}),
        )
        self.assertTrue(ks.matches_strict(ks_strict_hit))
        self.assertTrue(ks_strict_hit.matches_strict(ks))
        self.assertTrue(ks.matches_loose(ks_strict_hit))
        self.assertTrue(ks_strict_hit.matches_loose(ks))

        ks_loose_only = tk.IdentityKeySet(
            strict_keys=frozenset(),
            loose_keys=frozenset({k_phone}),
        )
        self.assertFalse(ks.matches_strict(ks_loose_only))
        self.assertFalse(ks_loose_only.matches_strict(ks))
        self.assertTrue(ks.matches_loose(ks_loose_only))
        self.assertTrue(ks_loose_only.matches_loose(ks))

        # Disjoint sets match neither strict nor loose.
        ks_other = tk.IdentityKeySet(
            strict_keys=frozenset({("email", "bob@example.edu")}),
            loose_keys=frozenset({("email", "bob@example.edu")}),
        )
        self.assertFalse(ks.matches_strict(ks_other))
        self.assertFalse(ks.matches_loose(ks_other))

    def test_from_key_pairs_and_union_preserve_subset_invariant(self) -> None:
        self.assertEqual(tk.IdentityKeySet.from_key_pairs([]), tk.IdentityKeySet.empty())
        self.assertEqual(
            tk.IdentityKeySet.from_key_pairs([tk._EMPTY_KEYS]),
            tk.IdentityKeySet.empty(),
        )

        p1: tk._KeyPair = (
            frozenset({("email", "alice@example.org")}),
            frozenset({("email", "alice@example.org"), ("email", "alice@example.edu")}),
        )
        p2: tk._KeyPair = (
            frozenset(),
            frozenset({("handle", "alice_ops")}),
        )
        p3: tk._KeyPair = (
            frozenset({("uri", "mailto:alice@example.org")}),
            frozenset({("uri", "mailto:alice@example.org")}),
        )

        # Generator input works cleanly.
        combined = tk.IdentityKeySet.from_key_pairs(p for p in (p1, p2))
        self.assertEqual(combined.strict_keys, frozenset({("email", "alice@example.org")}))
        self.assertEqual(
            combined.loose_keys,
            frozenset({
                ("email", "alice@example.org"),
                ("email", "alice@example.edu"),
                ("handle", "alice_ops"),
            }),
        )
        self.assertLessEqual(combined.strict_keys, combined.loose_keys)

        other = tk.IdentityKeySet.from_key_pairs([p3])
        merged = combined.union(other)
        self.assertEqual(
            merged.strict_keys,
            frozenset({("email", "alice@example.org"), ("uri", "mailto:alice@example.org")}),
        )
        self.assertEqual(merged.loose_keys, combined.loose_keys | other.loose_keys)
        self.assertLessEqual(merged.strict_keys, merged.loose_keys)
        self.assertEqual(merged.union(tk.IdentityKeySet.empty()), merged)

    def test_rejects_subset_violation_bad_entries_and_hostile_types(self) -> None:
        k_ok = ("email", "alice@example.org")

        # strict_keys must be a subset of loose_keys.
        with self.assertRaises(ValueError):
            tk.IdentityKeySet(strict_keys=frozenset({k_ok}), loose_keys=frozenset())

        # Non-exact frozenset fields fail closed.
        for bad_s, bad_l in (
            ({k_ok}, frozenset({k_ok})),
            (frozenset(), {k_ok}),
            (frozenset(), [k_ok]),
            (_HostileFrozenset(), frozenset()),
            (frozenset(), _HostileFrozenset()),
            (None, frozenset()),
        ):
            with self.subTest(bad=(type(bad_s).__name__, type(bad_l).__name__)):
                with self.assertRaises(ValueError):
                    tk.IdentityKeySet(strict_keys=bad_s, loose_keys=bad_l)  # type: ignore[arg-type]

        # Invalid (kind, value) entries: non-tuple, wrong arity, non-exact str,
        # bad kind, empty/padded/control/surrogate/oversized value.
        bad_entries: list[object] = [
            "email",
            ("email",),
            ("email", "alice@example.org", "extra"),
            _HostileTuple(("email", "alice@example.org")),
            (_HostileStr("email"), "alice@example.org"),
            ("email", _HostileStr("alice@example.org")),
            (None, "alice@example.org"),
            ("email", None),
            (b"email", "alice@example.org"),
            ("email", b"alice@example.org"),
            ("", "alice@example.org"),
            ("   ", "alice@example.org"),
            ("EMAIL", "alice@example.org"),
            ("1phone", "alice@example.org"),
            ("_phone", "alice@example.org"),
            ("phone-e164", "alice@example.org"),
            ("email\n", "alice@example.org"),
            ("\u0435mail", "alice@example.org"),
            ("a" * 33, "alice@example.org"),
            ("email", ""),
            ("email", "   "),
            ("email", " alice@example.org"),
            ("email", "alice@example.org "),
            ("email", "alice\n@example.org"),
            ("email", "alice\x00@example.org"),
            ("email", "alice\x7f@example.org"),
            ("email", "alice\u0085@example.org"),
            ("email", "alice\u200b@example.org"),
            ("email", "\u200b"),
            ("email", "alice\u202e@example.org"),
            ("email", "alice\ud800@example.org"),
            ("email", "a" * (tk.MAX_TEXT_BYTES + 1)),
        ]
        for entry in bad_entries:
            with self.subTest(entry=repr(entry)[:60]):
                with self.assertRaises(ValueError):
                    tk.IdentityKeySet(
                        strict_keys=frozenset(),
                        loose_keys=frozenset({entry}),  # type: ignore[arg-type]
                    )

        # Hostile str subclass in strict_keys cannot spoof strict_keys <= loose_keys.
        with self.assertRaises(ValueError):
            tk.IdentityKeySet(
                strict_keys=frozenset({(_HostileStr("email"), _HostileStr("spoof"))}),
                loose_keys=frozenset({k_ok}),
            )

        # from_key_pairs fails closed on non-iterables, bare str/bytes/dict,
        # malformed pairs, and individual pair violating strict <= loose even
        # when another pair carries the key in loose_keys.
        for bad_pairs in (
            None,
            123,
            "email",
            b"email",
            {"k": "v"},
            [("not", "a", "pair")],
            [({k_ok}, frozenset({k_ok}))],
            [(frozenset({k_ok}), {k_ok})],
            [_HostileTuple((frozenset(), frozenset()))],
            [(frozenset({k_ok}), frozenset()), (frozenset(), frozenset({k_ok}))],
        ):
            with self.subTest(bad_pairs=repr(bad_pairs)[:60]):
                with self.assertRaises(ValueError):
                    tk.IdentityKeySet.from_key_pairs(bad_pairs)  # type: ignore[arg-type]

        # matches_strict, matches_loose, and union reject non-exact IdentityKeySet.
        ks = tk.IdentityKeySet.empty()
        sub = _HostileKeySet(strict_keys=frozenset(), loose_keys=frozenset())
        for bad_other in (None, frozenset(), (frozenset(), frozenset()), sub):
            with self.subTest(bad_other=type(bad_other).__name__):
                with self.assertRaises(ValueError):
                    ks.matches_strict(bad_other)  # type: ignore[arg-type]
                with self.assertRaises(ValueError):
                    ks.matches_loose(bad_other)  # type: ignore[arg-type]
                with self.assertRaises(ValueError):
                    ks.union(bad_other)  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
