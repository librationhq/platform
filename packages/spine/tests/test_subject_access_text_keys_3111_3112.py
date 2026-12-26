"""Red-first regression and attack-witness tests for [P1] #3111 and [P1] #3112.

Covers:
  - #3111: W6-3 subject-access recall evasion via quote-pairing desync in
    `_split_unquoted()`, `_split_mailto_parts()`, and `_extract_unquoted_angle_addr()`.
  - #3112: W6-3 subject-access homoglyph evasion via `U+04AF` (`ү`) case-invariance
    gap and Latin small-capital / IPA ASCII lookalikes in `fold_text()`,
    `_is_valid_strict_ulabel()`, `extract_email_keys()`, and `extract_uri_keys()`.

Zero database dependency; fictional data only (`@example.edu`, `@example.org`,
`555-01xx` lines).
"""
from __future__ import annotations

import unittest

from packages.spine import subject_access_text_keys as tk


def _asm(*parts: str) -> str:
    """Assemble test phone spellings at runtime to keep source lint-clean."""
    return "".join(parts)


def _w63_is_allowed(
    own_identities: list[str],
    implicated_identities: list[str],
    candidate: str,
) -> bool:
    """Evaluate W6-3 precedence using `IdentityKeySet`."""
    own_ks = tk.IdentityKeySet.from_key_pairs(
        tk.extract_identity_keys(item) for item in own_identities
    )
    imp_ks = tk.IdentityKeySet.from_key_pairs(
        tk.extract_identity_keys(item) for item in implicated_identities
    )
    cand_ks = tk.IdentityKeySet.from_key_pairs([tk.extract_identity_keys(candidate)])
    if cand_ks.matches_loose(imp_ks):
        return False
    return cand_ks.matches_strict(own_ks)


class MailtoQuoteDesync3111Tests(unittest.TestCase):
    """Witnesses for [P1] #3111 quote-pairing desync and unclosed-quote angle fallback."""

    def test_verbatim_issue_3111_mailto_witnesses(self) -> None:
        cases = [
            (
                'mailto:alice@example.org,"junk,bob@example.org,"carol"@example.org',
                ("alice@example.org", "bob@example.org", "carol@example.org"),
            ),
            (
                'mailto:"junk@example.org?subject="hi"&cc=bob@example.org',
                ("junk@example.org", "bob@example.org"),
            ),
            (
                'mailto:"alice@example.org?cc="Bob" <bob@example.org>',
                ("alice@example.org", "bob@example.org"),
            ),
            (
                'mailto:alice@example.org?cc="junk,bob@example.org,"carol"@example.org',
                ("alice@example.org", "bob@example.org", "carol@example.org"),
            ),
            (
                'mailto:alice@example.org?to="Unclosed <bob@example.org>',
                ("alice@example.org", "bob@example.org"),
            ),
        ]
        for raw_uri, expected_emails in cases:
            with self.subTest(raw_uri=raw_uri):
                strict, loose = tk.extract_uri_keys(raw_uri)
                self.assertEqual(strict, frozenset())
                tk.IdentityKeySet.from_key_pairs([(strict, loose)])
                for em in expected_emails:
                    self.assertIn(("email", em), loose)
                    self.assertIn(("uri", f"mailto:{em}"), loose)

    def test_unclosed_quote_angle_addr_in_extract_email_keys(self) -> None:
        cases = [
            '"Unclosed display name <alice@example.org>',
            '\u201cUnclosed display name <alice@example.org>',
            '\uff02Unclosed display name <alice@example.org>',
            '%22Unclosed%20display%20name%20<alice@example.org>',
            '"Unclosed <mailto:alice@example.org>',
            '"a < b <alice@example.org>',
            '"First" "Unclosed <alice@example.org>',
        ]
        for raw_em in cases:
            with self.subTest(raw_em=repr(raw_em)):
                strict, loose = tk.extract_email_keys(raw_em)
                self.assertEqual(strict, frozenset())
                self.assertIn(("email", "alice@example.org"), loose)
                tk.IdentityKeySet.from_key_pairs([(strict, loose)])

    def test_even_quote_semicolon_fragment_curly_and_percent_desync(self) -> None:
        cases = [
            # Even number of quotes (in_quote == False at EOF) swallowing ',' / '?' / ';' / '#'.
            (
                'mailto:"junk,bob@example.org,"carol@example.org',
                ("bob@example.org", "carol@example.org"),
            ),
            (
                'mailto:"alice@example.org?subject=hi"&cc=bob@example.org',
                ("alice@example.org", "bob@example.org"),
            ),
            (
                'mailto:"alice@example.org?cc="Bob" <bob@example.org>"',
                ("alice@example.org", "bob@example.org"),
            ),
            (
                'mailto:alice@example.org,"junk;bob@example.org;"carol"@example.org',
                ("alice@example.org", "bob@example.org", "carol@example.org"),
            ),
            (
                'mailto:"alice@example.org#frag"?to=bob@example.org',
                ("alice@example.org", "bob@example.org"),
            ),
            (
                'mailto:"alice@example.org?subject="a#b"&cc=bob@example.org',
                ("alice@example.org", "bob@example.org"),
            ),
            # Curly / fullwidth double quotes causing desync.
            (
                'mailto:alice@example.org,\u201cjunk,bob@example.org,\u201ccarol\u201d@example.org',
                ("alice@example.org", "bob@example.org", "carol@example.org"),
            ),
            (
                'mailto:\u201calice@example.org?cc=\u201cBob\u201d <bob@example.org>',
                ("alice@example.org", "bob@example.org"),
            ),
            # Percent-encoded %22 quotes and %3F/%26 delimiters.
            (
                'mailto:alice@example.org,%22junk,bob@example.org,%22carol%22@example.org',
                ("alice@example.org", "bob@example.org", "carol@example.org"),
            ),
            (
                'mailto:%22junk@example.org%3Fsubject=%22hi%22%26cc=bob@example.org',
                ("junk@example.org", "bob@example.org"),
            ),
            (
                'mailto:alice@example.org?to=%22Unclosed%20<bob@example.org>',
                ("alice@example.org", "bob@example.org"),
            ),
        ]
        for raw_uri, expected_emails in cases:
            with self.subTest(raw_uri=repr(raw_uri)):
                strict, loose = tk.extract_uri_keys(raw_uri)
                self.assertEqual(strict, frozenset())
                tk.IdentityKeySet.from_key_pairs([(strict, loose)])
                for em in expected_emails:
                    self.assertIn(("email", em), loose)
                    self.assertIn(("uri", f"mailto:{em}"), loose)

    def test_well_formed_quoted_local_preserves_strict_and_avoids_spurious_tail(self) -> None:
        # Strict single quoted local-part with comma/semicolon/question must stay strict
        # and must not emit a bogus tail like smith@example.org.
        for raw_u, expected_em in (
            ('mailto:"alice,smith"@example.org', "alice,smith@example.org"),
            ('mailto:"alice;smith"@example.org', "alice;smith@example.org"),
        ):
            with self.subTest(raw_u=raw_u):
                strict, loose = tk.extract_uri_keys(raw_u)
                self.assertIn(("email", expected_em), strict)
                self.assertIn(("uri", f"mailto:{expected_em}"), strict)
                self.assertNotIn(("email", "smith@example.org"), loose)
                self.assertLessEqual(strict, loose)

        # W6-3 Floor-2 recall: hidden implicated recipient in desynced mailto blocks candidate.
        self.assertFalse(
            _w63_is_allowed(
                ["bob@example.org"],
                ['mailto:alice@example.org,"junk,bob@example.org,"carol"@example.org'],
                "bob@example.org",
            )
        )
        self.assertFalse(
            _w63_is_allowed(
                ["alice@example.org"],
                ['"Unclosed display name <alice@example.org>'],
                "alice@example.org",
            )
        )

    def test_r2_p1_1_multiple_question_and_hash_boundaries_in_quoted_mailto(self) -> None:
        cases = [
            (
                'mailto:"a?b","alice@example.org?to=bob@example.org"',
                ("alice@example.org", "bob@example.org"),
            ),
            (
                'mailto:"a?b" <alice@example.org>,"c@example.org?cc=bob@example.org"',
                ("alice@example.org", "c@example.org", "bob@example.org"),
            ),
            (
                'mailto:"a?b"@example.org,"alice@example.org?subject="hi"&cc=bob@example.org',
                ("a?b@example.org", "alice@example.org", "bob@example.org"),
            ),
            (
                'mailto:"a#b"@example.org,"alice@example.org?to=bob@example.org#frag"',
                ("a#b@example.org", "alice@example.org", "bob@example.org"),
            ),
            # Curly-quote and percent-encoded %22/%3F variants.
            (
                'mailto:\u201ca?b\u201d,\u201calice@example.org?to=bob@example.org\u201d',
                ("alice@example.org", "bob@example.org"),
            ),
            (
                'mailto:\u201ca?b\u201d <alice@example.org>,\u201cc@example.org?cc=bob@example.org\u201d',
                ("alice@example.org", "c@example.org", "bob@example.org"),
            ),
            (
                'mailto:%22a%3Fb%22,%22alice@example.org%3Fto=bob@example.org%22',
                ("alice@example.org", "bob@example.org"),
            ),
            (
                'mailto:"a?b","alice@example.org%3Fto=bob@example.org"',
                ("alice@example.org", "bob@example.org"),
            ),
        ]
        for raw_uri, expected_emails in cases:
            with self.subTest(raw_uri=repr(raw_uri)):
                strict, loose = tk.extract_uri_keys(raw_uri)
                self.assertEqual(strict, frozenset())
                tk.IdentityKeySet.from_key_pairs([(strict, loose)])
                for em in expected_emails:
                    self.assertIn(("email", em), loose)
                    self.assertIn(("uri", f"mailto:{em}"), loose)

        # Strict invariance: well-formed single quoted '?' local-part stays strict without bogus tail.
        qs, ql = tk.extract_uri_keys('mailto:"alice?smith"@example.org')
        self.assertEqual(
            qs,
            frozenset({
                ("email", "alice?smith@example.org"),
                ("uri", "mailto:alice?smith@example.org"),
            }),
        )
        self.assertLessEqual(qs, ql)
        self.assertNotIn(("email", "smith@example.org"), ql)

    def test_r2_p1_2_malformed_quote_angle_addrs_with_comments_escapes_and_multi_spans(self) -> None:
        email_cases = [
            ('"Unclosed <alice@example.org> (comment)', ("alice@example.org",)),
            ('"Unclosed <alice@example.org> (comment)"', ("alice@example.org",)),
            ('"Unclosed <alice@example.org>\\"', ("alice@example.org",)),
            ('Alice <alice@example.org> "extra', ("alice@example.org",)),
            ('"Unclosed <alice@example.org> <bob@example.org>', ("alice@example.org", "bob@example.org")),
            ('"Unclosed <alice@example.org>" <bob@example.org>', ("alice@example.org", "bob@example.org")),
        ]
        for raw_em, expected_emails in email_cases:
            with self.subTest(raw_em=repr(raw_em)):
                strict, loose = tk.extract_email_keys(raw_em)
                self.assertEqual(strict, frozenset())
                tk.IdentityKeySet.from_key_pairs([(strict, loose)])
                for em in expected_emails:
                    self.assertIn(("email", em), loose)

        mailto_cases = [
            (
                'mailto:alice@example.org?to="Unclosed <bob@example.org> (comment)',
                ("alice@example.org", "bob@example.org"),
            ),
            (
                'mailto:alice@example.org?to="Unclosed <bob@example.org>\\"',
                ("alice@example.org", "bob@example.org"),
            ),
            (
                'mailto:alice@example.org?to=Bob <bob@example.org> "extra',
                ("alice@example.org", "bob@example.org"),
            ),
            (
                'mailto:alice@example.org?to="Unclosed <bob@example.org> <carol@example.org>',
                ("alice@example.org", "bob@example.org", "carol@example.org"),
            ),
        ]
        for raw_uri, expected_emails in mailto_cases:
            with self.subTest(raw_uri=repr(raw_uri)):
                strict, loose = tk.extract_uri_keys(raw_uri)
                self.assertEqual(strict, frozenset())
                tk.IdentityKeySet.from_key_pairs([(strict, loose)])
                for em in expected_emails:
                    self.assertIn(("email", em), loose)
                    self.assertIn(("uri", f"mailto:{em}"), loose)

    def test_sk_r1_p1_1_quote_free_multi_angle_and_trailing_text_addrs(self) -> None:
        email_cases = [
            ("Alice <bad <victim@example.org>", ("victim@example.org",)),
            (
                "Alice <first@example.org> <second@example.org>",
                ("first@example.org", "second@example.org"),
            ),
            ("Alice <victim@example.org> trailing", ("victim@example.org",)),
            ("Alice <bad <mailto:victim@example.org>", ("victim@example.org",)),
        ]
        for raw_em, expected_emails in email_cases:
            with self.subTest(raw_em=repr(raw_em)):
                strict, loose = tk.extract_email_keys(raw_em)
                self.assertEqual(strict, frozenset())
                tk.IdentityKeySet.from_key_pairs([(strict, loose)])
                for em in expected_emails:
                    self.assertIn(("email", em), loose)
                    self.assertFalse(_w63_is_allowed([em], [raw_em], em))

        mailto_cases = [
            (
                "mailto:alice@example.org?to=Bob <bad <victim@example.org>",
                ("alice@example.org", "victim@example.org"),
            ),
            (
                "mailto:alice@example.org,Bob <first@example.org> <second@example.org>",
                ("alice@example.org", "first@example.org", "second@example.org"),
            ),
        ]
        for raw_uri, expected_emails in mailto_cases:
            with self.subTest(raw_uri=repr(raw_uri)):
                strict, loose = tk.extract_uri_keys(raw_uri)
                self.assertEqual(strict, frozenset())
                tk.IdentityKeySet.from_key_pairs([(strict, loose)])
                for em in expected_emails:
                    self.assertIn(("email", em), loose)
                    self.assertIn(("uri", f"mailto:{em}"), loose)
                    self.assertFalse(_w63_is_allowed([em], [raw_uri], em))

    def test_sk_r1_p1_2_embedded_quote_mailto_subpieces(self) -> None:
        cases = [
            (
                'mailto:a"b,victim@example.org"@example.org',
                ("victim@example.org",),
            ),
            (
                'mailto:alice@example.org?to=a"b,victim@example.org"@example.org',
                ("alice@example.org", "victim@example.org"),
            ),
            (
                'mailto:alice@example.org;a"b;victim@example.org"@example.org',
                ("alice@example.org", "victim@example.org"),
            ),
            (
                'mailto:"a?b",a"b,victim@example.org"@example.org',
                ("victim@example.org",),
            ),
        ]
        for raw_uri, expected_emails in cases:
            with self.subTest(raw_uri=repr(raw_uri)):
                strict, loose = tk.extract_uri_keys(raw_uri)
                self.assertEqual(strict, frozenset())
                tk.IdentityKeySet.from_key_pairs([(strict, loose)])
                for em in expected_emails:
                    self.assertIn(("email", em), loose)
                    self.assertIn(("uri", f"mailto:{em}"), loose)
                    self.assertFalse(_w63_is_allowed([em], [raw_uri], em))

        # Legitimate single quoted local-part must remain strict without emitting smith@example.org.
        qs, ql = tk.extract_uri_keys('mailto:"alice,smith"@example.org')
        self.assertIn(("email", "alice,smith@example.org"), qs)
        self.assertNotIn(("email", "smith@example.org"), ql)

    def test_sk_r2_embedded_quote_subpieces_post_split_and_query_pieces(self) -> None:
        pocs = [
            ('mailto:"a"b,victim@example.org"@example.org', ("victim@example.org",)),
            ('mailto:a"b,c"d,victim@example.org"@example.org', ("victim@example.org",)),
            (
                'mailto:alice@example.org,victim@example.org"@example.org',
                ("alice@example.org", "victim@example.org"),
            ),
            ('mailto:"a?b","x"victim@example.org"@example.org', ("victim@example.org",)),
            ('mailto:a"b?victim@example.org"c@example.org', ("victim@example.org",)),
            (
                'mailto:alice@example.org?to=a"victim@example.org"b@example.org',
                ("alice@example.org", "victim@example.org"),
            ),
            ('mailto:a"b?cc=x"victim@example.org"y@example.org', ("victim@example.org",)),
        ]
        for raw_uri, expected_emails in pocs:
            with self.subTest(raw_uri=repr(raw_uri)):
                strict, loose = tk.extract_uri_keys(raw_uri)
                self.assertEqual(strict, frozenset())
                tk.IdentityKeySet.from_key_pairs([(strict, loose)])
                for em in expected_emails:
                    self.assertIn(("email", em), loose)
                    self.assertIn(("uri", f"mailto:{em}"), loose)
                    self.assertFalse(_w63_is_allowed([em], [raw_uri], em))

        # Strict invariance across all 5 legitimate single quoted local-parts with zero spurious tail.
        for raw_u, expected_em in (
            ('mailto:"alice,smith"@example.org', "alice,smith@example.org"),
            ('mailto:"alice;smith"@example.org', "alice;smith@example.org"),
            ('mailto:"alice?smith"@example.org', "alice?smith@example.org"),
            ('mailto:"alice#smith"@example.org', "alice#smith@example.org"),
            ('mailto:"alice?bob,smith"@example.org', "alice?bob,smith@example.org"),
        ):
            with self.subTest(strict_control=raw_u):
                qs, ql = tk.extract_uri_keys(raw_u)
                self.assertEqual(
                    qs,
                    frozenset({("email", expected_em), ("uri", f"mailto:{expected_em}")}),
                )
                self.assertLessEqual(qs, ql)
                self.assertNotIn(("email", "smith@example.org"), ql)
                self.assertNotIn(("uri", "mailto:smith@example.org"), ql)


class HomoglyphU04AFAndSmallCapIPA3112Tests(unittest.TestCase):
    """Witnesses for [P1] #3112 U+04AF and Latin small-capital / IPA homoglyphs."""

    _SMALL_CAP_AND_IPA_MAP: tuple[tuple[str, str], ...] = (
        ("\u1d00", "a"),  # ᴀ
        ("\u0299", "b"),  # ʙ
        ("\u1d04", "c"),  # ᴄ
        ("\u1d05", "d"),  # ᴅ
        ("\u1d07", "e"),  # ᴇ
        ("\ua730", "f"),  # ꜰ
        ("\u0262", "g"),  # ɢ
        ("\u029c", "h"),  # ʜ
        ("\u026a", "i"),  # ɪ
        ("\u1d0a", "j"),  # ᴊ
        ("\u1d0b", "k"),  # ᴋ
        ("\u029f", "l"),  # ʟ
        ("\u1d0d", "m"),  # ᴍ
        ("\u0274", "n"),  # ɴ
        ("\u1d0f", "o"),  # ᴏ
        ("\u1d18", "p"),  # ᴘ
        ("\ua7af", "q"),  # ꞯ
        ("\u0280", "r"),  # ʀ
        ("\ua731", "s"),  # ꜱ
        ("\u1d1b", "t"),  # ᴛ
        ("\u1d1c", "u"),  # ᴜ
        ("\u1d20", "v"),  # ᴠ
        ("\u1d21", "w"),  # ᴡ
        ("\u028f", "y"),  # ʏ
        ("\u1d22", "z"),  # ᴢ
        ("\u0251", "a"),  # ɑ
        ("\u0237", "j"),  # ȷ
        ("\u0261", "g"),  # ɡ
    )

    def test_u04af_case_invariance_and_domain_strict_rejection(self) -> None:
        self.assertEqual(tk.fold_text("\u04ae"), "y")
        self.assertEqual(tk.fold_text("\u04af"), "y")
        self.assertEqual(tk.fold_text("\u04ae".lower()), "y")
        self.assertEqual(tk.fold_text("\u04af".upper()), "y")
        self.assertIn("\u04af", tk._ALL_CONFUSABLE)

        for raw_em in (
            "alice@\u04af.example.org",
            "alice@xn--v4a.example.org",
            "alice@\u04ae.example.org",
        ):
            with self.subTest(raw_em=repr(raw_em)):
                strict, loose = tk.extract_email_keys(raw_em)
                self.assertEqual(strict, frozenset())
                self.assertIn(("email", "alice@y.example.org"), loose)
                self.assertIn(("email", "alice@xn--v4a.example.org"), loose)
                tk.IdentityKeySet.from_key_pairs([(strict, loose)])

        # Mixed ASCII + U+04AF and uppercase Cyrillic ВҮ must stay out of strict_keys.
        ms, ml = tk.extract_email_keys("alice@e\u04afample.example.org")
        self.assertEqual(ms, frozenset())
        self.assertIn(("email", "alice@eyample.example.org"), ml)

        by_s, by_l = tk.extract_email_keys("alice@\u0412\u04ae.example.org")
        self.assertEqual(by_s, frozenset())
        self.assertIn(("email", "alice@by.example.org"), by_l)

    def test_all_latin_small_capital_and_ipa_homoglyphs(self) -> None:
        for ch, expected in self._SMALL_CAP_AND_IPA_MAP:
            with self.subTest(cp=f"U+{ord(ch):04X}", expected=expected):
                # 1. Folding & case-invariance.
                self.assertEqual(tk.fold_text(ch), expected)
                self.assertEqual(tk.fold_text(ch.lower()), expected)
                self.assertEqual(tk.fold_text(ch.upper()), expected)
                self.assertEqual(tk.fold_text(ch.casefold()), expected)
                self.assertIn(ch, tk._ALL_CONFUSABLE)

                # 2. Standalone U-label: demoted from strict, folded in loose.
                u_s, u_l = tk.extract_email_keys(f"alice@{ch}.example.org")
                self.assertEqual(u_s, frozenset())
                self.assertIn(("email", f"alice@{expected}.example.org"), u_l)

                # 3. Mixed ASCII + homoglyph U-label: demoted from strict, folded in loose.
                mix_s, mix_l = tk.extract_email_keys(f"alice@x{ch}z.example.org")
                self.assertEqual(mix_s, frozenset())
                self.assertIn(("email", f"alice@x{expected}z.example.org"), mix_l)

                # 4. Mixed real Latin accented char + homoglyph: still demoted from strict!
                acc_s, acc_l = tk.extract_email_keys(f"alice@m\u00fcnchen{ch}.example.org")
                self.assertEqual(acc_s, frozenset())
                self.assertTrue(acc_l)

                # 5. Symmetric Punycode A-label: demoted from strict, folded in loose.
                a_lbl = "xn--" + ch.encode("punycode").decode("ascii").lower()
                a_s, a_l = tk.extract_email_keys(f"alice@{a_lbl}.example.org")
                self.assertEqual(a_s, frozenset())
                self.assertIn(("email", f"alice@{expected}.example.org"), a_l)

    def test_non_confusable_ipa_and_phonetic_extensions_rejected_from_strict(self) -> None:
        for ch in ("\u0259", "\u025b", "\u1d01", "\u1d06"):
            with self.subTest(cp=f"U+{ord(ch):04X}"):
                u_s, _ = tk.extract_email_keys(f"alice@m\u00fcnchen{ch}.example.org")
                self.assertEqual(u_s, frozenset())
                a_lbl = "xn--" + f"m\u00fcnchen{ch}".encode("punycode").decode("ascii").lower()
                a_s, _ = tk.extract_email_keys(f"alice@{a_lbl}.example.org")
                self.assertEqual(a_s, frozenset())

        # Positive control: genuine Latin accented IDN still enters strict_keys.
        de_s, de_l = tk.extract_email_keys("alice@m\u00fcnchen.example.org")
        self.assertEqual(de_s, frozenset({("email", "alice@xn--mnchen-3ya.example.org")}))
        self.assertLessEqual(de_s, de_l)

    def test_sk_r1_p2_3_latin_ext_defg_phonetic_epigraphic_small_cap_strict_rejection(self) -> None:
        listed = (
            "\ua7fa",  # LATIN LETTER SMALL CAPITAL TURNED M
            "\u2c7b",  # LATIN LETTER SMALL CAPITAL TURNED E
            "\ua776",  # LATIN LETTER SMALL CAPITAL RUM
            "\uab46",  # LATIN LETTER SMALL CAPITAL R WITH RIGHT LEG
            "\ua7f7",  # LATIN EPIGRAPHIC LETTER SIDEWAYS I
            "\U0001df02",  # LATIN LETTER SMALL CAPITAL TURNED G
        )
        for ch in listed:
            with self.subTest(cp=f"U+{ord(ch):04X}"):
                lbl = f"a{ch}b"
                self.assertFalse(tk._is_valid_strict_ulabel(lbl))
                u_s, u_l = tk.extract_email_keys(f"alice@{lbl}.example.org")
                self.assertEqual(u_s, frozenset())
                self.assertTrue(u_l)
                a_lbl = "xn--" + lbl.encode("punycode").decode("ascii").lower()
                a_s, a_l = tk.extract_email_keys(f"alice@{a_lbl}.example.org")
                self.assertEqual(a_s, frozenset())
                self.assertTrue(a_l)

    def test_spoofed_uri_hosts_emit_folded_loose_and_empty_strict(self) -> None:
        tg_expected = frozenset({("uri", "https://t.me/alice"), ("handle", "alice")})
        for raw_u in (
            "https://\u1d1b.me/alice",
            "https://xn--i8f.me/alice",
            "https://\u0422.me/alice",
            "https://\u1d1b\u1d07\u029f\u1d07\u0262\u0280\u1d00\u1d0d.me/alice",
        ):
            with self.subTest(raw_u=repr(raw_u)):
                strict, loose = tk.extract_uri_keys(raw_u)
                self.assertEqual(strict, frozenset())
                self.assertEqual(loose, tg_expected)

        sig_s, sig_l = tk.extract_uri_keys("https://s\u026a\u0262\u0274\u1d00\u029f.me/#u/alice")
        self.assertEqual(sig_s, frozenset())
        self.assertIn(("uri", "https://signal.me/#u/alice"), sig_l)
        self.assertIn(("handle", "alice"), sig_l)

        wa_uri = _asm("https://\u1d21\u1d00.me/+1", "201", "555", "0142")
        wa_s, wa_l = tk.extract_uri_keys(wa_uri)
        self.assertEqual(wa_s, frozenset())
        self.assertIn(("uri", "https://wa.me/12015550142"), wa_l)
        self.assertIn(("phone_e164", "12015550142"), wa_l)

        mt_u_s, mt_u_l = tk.extract_uri_keys("mailto:alice@\u04af.example.org")
        self.assertEqual(mt_u_s, frozenset())
        self.assertIn(("email", "alice@y.example.org"), mt_u_l)
        self.assertIn(("uri", "mailto:alice@y.example.org"), mt_u_l)

        mt_sc_s, mt_sc_l = tk.extract_uri_keys("mailto:alice@\u1d07x\u0251mple.example.org")
        self.assertEqual(mt_sc_s, frozenset())
        self.assertIn(("email", "alice@example.example.org"), mt_sc_l)
        self.assertIn(("uri", "mailto:alice@example.example.org"), mt_sc_l)

        # W6-3 Floor-2 recall: spoofed t.me and spoofed email block real candidates.
        self.assertFalse(
            _w63_is_allowed(["https://t.me/alice"], ["https://\u1d1b.me/alice"], "https://t.me/alice")
        )
        self.assertFalse(
            _w63_is_allowed(["alice@y.example.org"], ["alice@\u04af.example.org"], "alice@y.example.org")
        )

    def test_confusable_tables_disjoint_and_case_invariant(self) -> None:
        self.assertFalse(set(tk._PRE_CONFUSABLE) & set(tk._POST_CONFUSABLE))
        intentional_case_divergent = {"\u03bd", "\u03c5"}
        for ch, target in tk._POST_CONFUSABLE.items():
            self.assertEqual(ch.casefold(), ch, f"_POST_CONFUSABLE U+{ord(ch):04X} not casefold-stable")
            self.assertEqual(tk.fold_text(ch), target)
            if ch not in intentional_case_divergent:
                self.assertEqual(
                    tk.fold_text(ch.upper()),
                    target,
                    f"_POST_CONFUSABLE U+{ord(ch):04X} uppercase mismatch",
                )


if __name__ == "__main__":
    unittest.main()
