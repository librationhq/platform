"""Red-first regression tests for `packages.spine.subject_access_core` (#2678, #2736, #2739).

Covers three fail-closed normalization defects:
  - #2739 [P1]: 66 Unicode Noncharacters (`U+FDD0..U+FDEF`, `U+xFFFE..U+xFFFF`)
    and 137,468 Private Use Area (`Co`) code points stripped everywhere
    invisibles are removed, blocking empty and REDACTION_MARKER spoofing and
    obfuscated `implicated_refs` keys.
  - #2736 [P2]: `_maybe_canonical_uuid()` strict RFC-4122 shape enforcement
    (blocking permissive `uuid.UUID()` aliasing of malformed strings) and
    `canonical_identity()` rejection of nested `reporter-of:` prefixes.
  - #2678 [P2]: Unicode §3.13 D145/D146 canonical casefold closure on Greek
    iota-subscript code points (`U+1FB7`, `U+1FC7`, `U+1FF7`) across precomposed,
    decomposed, `.title()`, and `.upper()` forms, plus strict idempotence.
"""
from __future__ import annotations

import unittest

from packages.spine.subject_access_core import (
    REDACTION_MARKER,
    SubjectAccessValidationError,
    canonical_appeal_via,
    canonical_claim_kind,
    canonical_identity,
    canonical_report_id,
    canonical_token,
    collect_implicated_refs,
    nfkc_casefold,
    strip_invisible_chars,
)


class NoncharacterAndPuaInvisibleTest(unittest.TestCase):
    """Regression witnesses for #2739 (66 Unicode Noncharacters & 137,468 Co PUA)."""

    _REPRESENTATIVE_CPS = (
        "\ufdd0",       # BMP noncharacter range start
        "\ufdef",       # BMP noncharacter range end
        "\ufffe",       # Plane 0 noncharacter
        "\uffff",       # Plane 0 noncharacter
        "\U0001ffff",   # Plane 1 noncharacter
        "\U0010ffff",   # Plane 16 noncharacter
        "\ue000",       # BMP PUA (Co) start
        "\uf8ff",       # BMP PUA (Co) end
        "\U000f0000",   # Plane 15 PUA (Co) start
        "\U000ffffd",   # Plane 15 PUA (Co) end
        "\U00100000",   # Plane 16 PUA (Co) start
        "\U0010fffd",   # Plane 16 PUA (Co) end
    )

    def test_all_66_unicode_noncharacters_stripped(self):
        nonchars = [chr(cp) for cp in range(0xFDD0, 0xFDF0)]
        for plane in range(17):
            base = plane << 16
            nonchars.append(chr(base | 0xFFFE))
            nonchars.append(chr(base | 0xFFFF))
        self.assertEqual(len(nonchars), 66)
        self.assertEqual(strip_invisible_chars("".join(nonchars)), "")
        self.assertEqual(strip_invisible_chars("a" + "".join(nonchars) + "b"), "ab")

    def test_all_pua_co_ranges_stripped(self):
        pua_ranges = (
            range(0xE000, 0xF900),
            range(0xF0000, 0xFFFFE),
            range(0x100000, 0x10FFFE),
        )
        total = sum(len(r) for r in pua_ranges)
        self.assertEqual(total, 137_468)
        for r in pua_ranges:
            # Verify full range via batch string strip
            chunk = "".join(chr(cp) for cp in r)
            self.assertEqual(strip_invisible_chars(chunk), "")

    def test_noncharacters_and_pua_blocked_in_identities_reports_tokens_and_refs(self):
        for ch in self._REPRESENTATIVE_CPS:
            with self.subTest(cp=hex(ord(ch))):
                self.assertEqual(strip_invisible_chars(ch), "")
                with self.assertRaises(SubjectAccessValidationError):
                    canonical_identity(ch)
                with self.assertRaises(SubjectAccessValidationError):
                    canonical_report_id(ch)
                with self.assertRaises(SubjectAccessValidationError):
                    canonical_token(ch)

                spoofed_marker = f"[{ch}REDACTED]"
                with self.assertRaises(SubjectAccessValidationError):
                    canonical_identity(spoofed_marker)
                with self.assertRaises(SubjectAccessValidationError):
                    canonical_identity(f"reporter-of:{spoofed_marker}")
                with self.assertRaises(SubjectAccessValidationError):
                    canonical_report_id(spoofed_marker)
                with self.assertRaises(SubjectAccessValidationError):
                    canonical_token(spoofed_marker)
                with self.assertRaises(SubjectAccessValidationError):
                    collect_implicated_refs({"implicated_refs": [spoofed_marker]})

                self.assertEqual(
                    canonical_identity(f"alice{ch}@example.edu"),
                    "alice@example.edu",
                )
                self.assertEqual(
                    canonical_report_id(f"RPT-2026{ch}-Alpha"),
                    "rpt-2026-alpha",
                )
                self.assertEqual(
                    canonical_appeal_via(f"self_asserted{ch}"),
                    "self_asserted",
                )
                self.assertEqual(
                    canonical_claim_kind(f"uncovered_claim{ch}"),
                    "uncovered_claim",
                )
                self.assertEqual(
                    collect_implicated_refs(
                        {f"implicated_refs{ch}": ["alice@example.edu"]}
                    ),
                    frozenset({"alice@example.edu"}),
                )
                self.assertEqual(
                    collect_implicated_refs(
                        {f"implicated_refs{ch}": [f"Alice{ch}@Example.EDU"]}
                    ),
                    frozenset({"alice@example.edu"}),
                )


class StrictUuidAndNestedReporterOfTest(unittest.TestCase):
    """Regression witnesses for #2736 (strict RFC-4122 UUIDs & nested reporter-of)."""

    _CANONICAL_UUID = "550e8400-e29b-41d4-a716-446655440000"

    def test_valid_rfc4122_uuid_spellings_canonicalize_identically(self):
        valid_spellings = (
            "550e8400-e29b-41d4-a716-446655440000",
            "550E8400-E29B-41D4-A716-446655440000",
            "550e8400e29b41d4a716446655440000",
            "550E8400E29B41D4A716446655440000",
            "{550e8400-e29b-41d4-a716-446655440000}",
            "{550E8400-E29B-41D4-A716-446655440000}",
            "{550e8400e29b41d4a716446655440000}",
            "{550E8400E29B41D4A716446655440000}",
            "urn:uuid:550e8400-e29b-41d4-a716-446655440000",
            "URN:UUID:550E8400-E29B-41D4-A716-446655440000",
            "urn:uuid:550e8400e29b41d4a716446655440000",
            "URN:UUID:550E8400E29B41D4A716446655440000",
        )
        for spelling in valid_spellings:
            with self.subTest(spelling=spelling):
                self.assertEqual(canonical_identity(spelling), self._CANONICAL_UUID)
                self.assertEqual(canonical_report_id(spelling), self._CANONICAL_UUID)
                self.assertEqual(
                    canonical_identity(f"reporter-of:{spelling}"),
                    f"reporter-of:{self._CANONICAL_UUID}",
                )

    def test_malformed_uuid_strings_are_not_aliased_to_canonical_uuid(self):
        malformed_cases = (
            (
                "550e8400-urn:uuid:-e29b-41d4-a716-446655440000",
                self._CANONICAL_UUID,
            ),
            (
                "urn:550e8400e29b41d4a716446655440000",
                self._CANONICAL_UUID,
            ),
            (
                "uuid:550e8400e29b41d4a716446655440000",
                self._CANONICAL_UUID,
            ),
            (
                "{{{550e8400---e29b-41d4-a716-446655440000}",
                self._CANONICAL_UUID,
            ),
            (
                "{{550e8400-e29b-41d4-a716-446655440000}}",
                self._CANONICAL_UUID,
            ),
            (
                "{550e8400-e29b-41d4-a716-446655440000",
                self._CANONICAL_UUID,
            ),
            (
                "550e8400-e29b-41d4-a716-446655440000}",
                self._CANONICAL_UUID,
            ),
            (
                "urn:uuid:{550e8400-e29b-41d4-a716-446655440000}",
                self._CANONICAL_UUID,
            ),
            (
                "{urn:uuid:550e8400-e29b-41d4-a716-446655440000}",
                self._CANONICAL_UUID,
            ),
            (
                "urn:uuid:urn:uuid:550e8400-e29b-41d4-a716-446655440000",
                self._CANONICAL_UUID,
            ),
            (
                "5-5-0-e-8-4-0-0-e-2-9-b-4-1-d-4-a-7-1-6-4-4-6-6-5-5-4-4-0-0-0-0",
                self._CANONICAL_UUID,
            ),
            (
                "dead-beef-cafe-babe-0123-4567-89ab-cdef",
                "deadbeef-cafe-babe-0123-456789abcdef",
            ),
            (
                "550e840-0e29b-41d4-a716-446655440000",
                self._CANONICAL_UUID,
            ),
            (
                "550e8400-e29b-41d4-a716-446655440000-",
                self._CANONICAL_UUID,
            ),
            (
                "-550e8400-e29b-41d4-a716-446655440000",
                self._CANONICAL_UUID,
            ),
        )
        for malformed, forbidden_alias in malformed_cases:
            with self.subTest(malformed=malformed):
                got_id = canonical_identity(malformed)
                got_rid = canonical_report_id(malformed)
                got_rep = canonical_identity(f"reporter-of:{malformed}")
                self.assertEqual(got_id, malformed)
                self.assertEqual(got_rid, malformed)
                self.assertEqual(got_rep, f"reporter-of:{malformed}")
                self.assertNotEqual(got_id, forbidden_alias)
                self.assertNotEqual(got_rid, forbidden_alias)
                self.assertNotEqual(got_rep, f"reporter-of:{forbidden_alias}")

    def test_nested_reporter_of_prefixes_rejected(self):
        nested_cases = (
            f"reporter-of:reporter-of:{REDACTION_MARKER}",
            "reporter-of:reporter-of:[redacted]",
            "reporter-of:reporter-of:",
            "reporter-of:reporter-of:   ",
            "reporter-of:reporter-of:alice@example.edu",
            f"reporter-of:reporter-of:{self._CANONICAL_UUID}",
            "reporter-of:   reporter-of:alice@example.edu",
            "reporter-of:\u00a0reporter-of:alice@example.edu",
            f"reporter-of:re\u200bporter-of:{REDACTION_MARKER}",
            f"reporter-of:re\ufdd0porter-of:\ue000{REDACTION_MARKER}",
            "REPORTER-OF:\u200bREPORTER-OF:alice@example.edu",
            "reporter-of:\uff52eporter-of:alice@example.edu",
            "reporter-of:reporter-of:reporter-of:alice@example.edu",
        )
        for bad in nested_cases:
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(SubjectAccessValidationError):
                    canonical_identity(bad)
                with self.assertRaises(SubjectAccessValidationError):
                    collect_implicated_refs({"implicated_refs": [bad]})

    def test_single_reporter_of_prefix_still_valid_and_idempotent(self):
        valid_single = (
            ("reporter-of:RPT-2026-Alpha", "reporter-of:rpt-2026-alpha"),
            (
                "reporter-of:550E8400E29B41D4A716446655440000",
                f"reporter-of:{self._CANONICAL_UUID}",
            ),
            (
                "reporter-of:  Alice@Example.EDU  ",
                "reporter-of:alice@example.edu",
            ),
        )
        for raw, expected in valid_single:
            with self.subTest(raw=raw):
                got = canonical_identity(raw)
                self.assertEqual(got, expected)
                self.assertEqual(canonical_identity(got), expected)

    def test_canonical_report_id_rejects_reserved_reporter_of_prefix(self):
        reserved_cases = (
            f"reporter-of:{REDACTION_MARKER}",
            "reporter-of:[redacted]",
            f"reporter-of:reporter-of:{REDACTION_MARKER}",
            "reporter-of:",
            "reporter-of:   ",
            "reporter-of:alice@example.edu",
            "reporter-of:RPT-2026-Alpha",
            f"reporter-of:{self._CANONICAL_UUID}",
            "REPORTER-OF:RPT-2026-Alpha",
            "  reporter-of:RPT-2026-Alpha  ",
            f"reporter-of:\u200b{REDACTION_MARKER}",
            "re\u200bporter-of:RPT-2026-Alpha",
            f"re\ufdd0porter-of:\ue000{REDACTION_MARKER}",
            f"reporter-of:\uff52eporter-of:{REDACTION_MARKER}",
            "\uff52eporter-of:RPT-2026-Alpha",
        )
        for bad in reserved_cases:
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(SubjectAccessValidationError):
                    canonical_report_id(bad)

    def test_canonical_report_id_composes_with_reporter_of_identity_invariant(self):
        valid_report_ids = (
            "550E8400-E29B-41D4-A716-446655440000",
            "550E8400E29B41D4A716446655440000",
            "{550E8400-E29B-41D4-A716-446655440000}",
            "urn:uuid:550E8400-E29B-41D4-A716-446655440000",
            "  RPT-2026-Alpha  ",
            "RPT-2026\u200b\ufdd0\ue000-Beta",
            "dean-\u1fb7",
            "dean-\u1fb7".title(),
        )
        for raw in valid_report_ids:
            with self.subTest(raw=repr(raw)):
                rid = canonical_report_id(raw)
                self.assertEqual(
                    canonical_identity(f"reporter-of:{rid}"),
                    f"reporter-of:{rid}",
                )


class UnicodeD145D146CasefoldTest(unittest.TestCase):
    """Regression witnesses for #2678 (Greek U+1FB7/U+1FC7/U+1FF7 D145/D146 closure)."""

    _GREEK_CASES = (
        ("\u1fb7", "\u0391\u0342\u0345", "\u1fb6\u03b9"),
        ("\u1fc7", "\u0397\u0342\u0345", "\u1fc6\u03b9"),
        ("\u1ff7", "\u03a9\u0342\u0345", "\u1ff6\u03b9"),
    )

    def test_greek_iota_subscript_precomposed_decomposed_and_title_match(self):
        for precomposed, upper_decomposed, expected in self._GREEK_CASES:
            with self.subTest(cp=hex(ord(precomposed))):
                self.assertEqual(nfkc_casefold(upper_decomposed), expected)
                self.assertEqual(nfkc_casefold(precomposed), expected)
                self.assertEqual(
                    nfkc_casefold(upper_decomposed),
                    nfkc_casefold(precomposed),
                )

                base = f"dean-{precomposed}"
                titled = base.title()
                uppered = base.upper()
                expected_id = f"dean-{expected}"

                self.assertEqual(canonical_identity(base), expected_id)
                self.assertEqual(canonical_identity(titled), expected_id)
                self.assertEqual(canonical_identity(uppered), expected_id)
                self.assertEqual(canonical_identity(base), canonical_identity(titled))

                self.assertEqual(canonical_report_id(base), expected_id)
                self.assertEqual(canonical_report_id(titled), expected_id)
                self.assertEqual(
                    collect_implicated_refs({"implicated_refs": [base, titled, uppered]}),
                    frozenset({expected_id}),
                )

    def test_nfkc_casefold_strictly_idempotent(self):
        samples = (
            "\u1fb7",
            "\u1fc7",
            "\u1ff7",
            "\u0391\u0342\u0345",
            "\u0397\u0342\u0345",
            "\u03a9\u0342\u0345",
            "dean-\u1fb7".title(),
            "dean-\u1fc7".title(),
            "dean-\u1ff7".title(),
            "Stra\u00dfe",
            "STRA\u1e9eE",
            "\u0130stanbul",
            "\u017fm\u017f",
            "\u0390",
            "\u03b0",
            "\ufb03",
            "ops-jose\u00b4",
            "ops-jose\u0301",
            "ops-jos\u00e9",
        )
        for sample in samples:
            with self.subTest(sample=repr(sample)):
                once = nfkc_casefold(sample)
                twice = nfkc_casefold(once)
                self.assertEqual(once, twice)
                ci_once = canonical_identity(sample)
                ci_twice = canonical_identity(ci_once)
                self.assertEqual(ci_once, ci_twice)


if __name__ == "__main__":
    unittest.main()
