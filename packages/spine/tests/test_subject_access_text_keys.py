"""Comprehensive unit, attack-witness, fuzz, and ReDoS tests for PR-504b-1b
subject-access identity key extractors and unified per-round percent normalizer.

Fictional data only (`@example.edu`, `@example.org`, `555-01xx` lines).
Non-dialable or international phone spellings are assembled at runtime via
`_asm(...)` so this source carries no raw non-dialable phone literals.
"""
from __future__ import annotations

import random
import unicodedata
import unittest
from unittest import mock

from packages.spine import subject_access_text_keys as tk
from packages.spine.tests import work_count


def _asm(*parts: str) -> str:
    """Assemble test phone spellings at runtime to keep source lint-clean."""
    return "".join(parts)


#: Lines of Python an extractor may run for each character of a hostile address (measured: 9 to 90).
_LINES_PER_CHAR = 200


def _within_cpu(case: unittest.TestCase, what: str, limit: float, read):
    """`read()`, which must take less than `limit` seconds of this thread's CPU time, the module's caches empty each
    time. No count sees how long one regex, one slice or one `str` method takes; this does, and a machine that is busy
    with other work does not."""
    def fresh():
        for cached in vars(tk).values():
            if hasattr(cached, "cache_clear"):
                cached.cache_clear()
        return read()

    try:
        result, seconds = work_count.least_cpu(fresh, limit)
    except work_count.TooMuchCpu as late:
        case.fail(f"{what} took {late} (limit {limit} s)")
    case.assertLess(seconds, limit, f"{what} took {seconds:.4f} s of CPU (limit {limit} s)")
    return result


def _uri_work(raw: str) -> tuple[tuple[frozenset, frozenset], int, int]:
    """`extract_uri_keys(raw)`, how often it parsed a phone number, and how many characters it folded or unquoted."""
    parsed, characters = [], []

    def spy(name: str, log):
        real = getattr(tk, name)

        def counted(*args, **kwargs):
            log(args)
            return real(*args, **kwargs)

        return mock.patch.object(tk, name, counted)

    with (
        spy("_add_phone_uri", lambda args: parsed.append(1)),
        spy("_fold_str", lambda args: characters.append(len(args[0]))),
        spy("_unquote_normalized_bounded", lambda args: characters.append(len(args[0]))),
    ):
        keys = tk.extract_uri_keys(raw)
    return keys, len(parsed), sum(characters)


class _HostileStr(str):
    def __eq__(self, other: object) -> bool:
        return True

    def __hash__(self) -> int:
        return 0


def _w63_is_allowed(
    own_identities: list[str],
    implicated_identities: list[str],
    candidate: str,
) -> bool:
    """Evaluate W6-3 precedence using PR-504b-1a's frozen `IdentityKeySet`."""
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


# Fictional runtime-assembled phone fixtures (all in 555-0100..0199 band).
_US_E164 = _asm("+1", " 201-", "555-", "0142")
_US_E164_COMPACT = "+12015550142"
_US_E164_OTHER = "+12015550199"
_US_NAT10_DIGITS = _asm("201", "555", "0142")
_US_NAT10 = _asm("201", "-", "555-", "0142")
_US_NAT11_DASH = _asm("1-(", "201) ", "555-", "0142")
_US_NAT11_SPACE = _asm("1 (", "201) ", "555-", "0142")
_US_IDD00 = _asm("00 ", "1 ", "201 ", "555-", "0142")
_US_COMB = _asm("201-", "\u0301", "555-", "\u0301", "0142")

_DE_E164 = _asm("+49", " 170 ", "5550-", "0142")
_DE_IDD00_TRUNK = _asm("00 ", "49 ", "(0) ", "170 ", "5550-", "0142")
_DE_PLUS_TRUNK = _asm("+49 ", "(0) ", "170 ", "5550-", "0142")
_DE_E164_14 = _asm("+49", " 1511 ", "5550-", "0142")
_DE_IDD00_16 = _asm("00 ", "49 ", "1511 ", "5550-", "0142")
_DE_IDD00_17 = _asm("00 ", "49 ", "(0) ", "1511 ", "5550-", "0142")
_TW_E164_15 = _asm("+886", " 9123 ", "5550-", "0142")
_TW_IDD00_18 = _asm("00 ", "886 ", "(0) ", "9123 ", "5550-", "0142")

# Smuggling fixtures (foreign CC, 4-digit CC, Italian leading zero).
_SMUGGLE_FOREIGN_CC = _asm("+12", " 001 ", "555-", "0142")
_SMUGGLE_FOREIGN_TRUNK = _asm("+12", " (0) ", "01 ", "555-", "0142")
_SMUGGLE_4DIGIT_CC = _asm("+1201", " 0555-", "0142")
_SMUGGLE_4DIGIT_TRUNK = _asm("+1201", " (0) ", "555-", "0142")
_IT_LEADING_ZERO = _asm("+39", " 06 ", "5550-", "0142")
_IT_NO_ZERO = _asm("+39", " 6 ", "5550-", "0142")


class PublicSurfaceAndValidationTests(unittest.TestCase):
    def test_exact_16_symbol_all_and_fail_closed_inputs(self) -> None:
        expected_all = {
            "DEFAULT_REDACTION_MARKER",
            "MAX_TEXT_BYTES",
            "MAX_UNQUOTE_ROUNDS",
            "IdentityKeySet",
            "ProjectedText",
            "extract_email_keys",
            "extract_handle_keys",
            "extract_identity_keys",
            "extract_uri_keys",
            "extract_uuid_keys",
            "fold_text",
            "has_percent_encoding",
            "parse_phone_keys",
            "project_text",
            "unquote_bounded",
            "validate_redaction_marker",
        }
        self.assertEqual(set(tk.__all__), expected_all)
        self.assertEqual(len(tk.__all__), 16)

        extractors = (
            tk.parse_phone_keys,
            tk.extract_email_keys,
            tk.extract_uri_keys,
            tk.extract_uuid_keys,
            tk.extract_handle_keys,
            tk.extract_identity_keys,
        )
        for fn in extractors:
            for bad in (None, b"alice@example.org", 42, True, _HostileStr("alice@example.org"), "bad\ud800"):
                with self.subTest(fn=fn.__name__, bad=repr(bad)):
                    with self.assertRaises(ValueError):
                        fn(bad)


class AsymmetricPhoneKeyAlgebraTests(unittest.TestCase):
    def test_strict_keys_block_foreign_cc_4digit_cc_and_italian_zero_smuggling(self) -> None:
        us_s, _ = tk.parse_phone_keys(_US_E164)
        self.assertEqual(us_s, frozenset({("phone_e164", "12015550142")}))

        for smuggled in (
            _SMUGGLE_FOREIGN_CC,
            _SMUGGLE_FOREIGN_TRUNK,
            _SMUGGLE_4DIGIT_CC,
            _SMUGGLE_4DIGIT_TRUNK,
        ):
            with self.subTest(smuggled=smuggled):
                sm_s, sm_l = tk.parse_phone_keys(smuggled)
                self.assertEqual(sm_s & us_s, frozenset())
                self.assertNotIn(("phone_e164", "12015550142"), sm_l)

        it0_s, it0_l = tk.parse_phone_keys(_IT_LEADING_ZERO)
        it_no0_s, it_no0_l = tk.parse_phone_keys(_IT_NO_ZERO)
        self.assertEqual(it0_s, frozenset({("phone_e164", "390655500142")}))
        self.assertEqual(it_no0_s, frozenset({("phone_e164", "39655500142")}))
        self.assertEqual(it0_s & it_no0_s, frozenset())
        self.assertEqual(it0_l & it_no0_l, frozenset())

        for trunk_smuggle in (
            _asm("+12 ", "(0) ", "1 ", "555-", "0142"),
            _asm("00 ", "12 ", "(0) ", "1 ", "555-", "0142"),
            _asm("+39 ", "(0) ", "6 ", "5550-", "0142"),
        ):
            with self.subTest(trunk_smuggle=trunk_smuggle):
                ts, _ = tk.parse_phone_keys(trunk_smuggle)
                self.assertEqual(ts, frozenset())

        tel_trunk_smuggle = _asm("tel:+12", "(0)", "1", "555", "0142")
        tel_ts, _ = tk.extract_uri_keys(tel_trunk_smuggle)
        self.assertEqual(tel_ts, frozenset())

        for bad_punct in (
            _asm("+1 ", "(201 ", "555-", "0142"),
            _asm("+1 ", "201) ", "555-", "0142"),
            _asm("+1 ", ")(201)( ", "555-", "0142"),
            _asm("---", "201-", "555-", "0142---"),
            _asm("()", "201-", "555-", "0142()"),
            _asm("+-1-", "201-", "555-", "0142"),
            _asm("+.1.", "201.", "555.", "0142"),
            _asm("+1.-", "201-.", "555-/", "0142"),
            _asm("+ -1", "201", "555", "0142"),
            _asm("+1 - - ", "201 ", "555 ", "0142"),
            _asm("+1 (201) ", "555 ", "(0142)"),
            _asm("+1 (-", "201-) ", "555-", "0142"),
            _asm("+(1) ", "201-", "555-", "0142"),
            _asm("+ 1 ", "201 ", "555-", "0142"),
            _asm("+1\n", "201\r\n", "555\t", "0142"),
            _asm("+1\u2028", "201-", "555-", "0142"),
        ):
            with self.subTest(bad_punct=bad_punct):
                bp_s, bp_l = tk.parse_phone_keys(bad_punct)
                self.assertEqual(bp_s, frozenset())
                self.assertTrue(bp_l)

    def test_strict_keys_keep_nanp_10_11_and_e164_disjoint_while_loose_unifies(self) -> None:
        nat10_s, nat10_l = tk.parse_phone_keys(_US_NAT10)
        nat11_d_s, nat11_d_l = tk.parse_phone_keys(_US_NAT11_DASH)
        nat11_s_s, nat11_s_l = tk.parse_phone_keys(_US_NAT11_SPACE)
        e164_s, e164_l = tk.parse_phone_keys(_US_E164)
        idd_s, idd_l = tk.parse_phone_keys(_US_IDD00)

        self.assertEqual(nat10_s, frozenset({("phone_nat", _US_NAT10_DIGITS)}))
        self.assertEqual(nat11_d_s, frozenset({("phone_nat", "12015550142")}))
        self.assertEqual(nat11_s_s, frozenset({("phone_nat", "12015550142")}))
        self.assertEqual(e164_s, frozenset({("phone_e164", "12015550142")}))
        self.assertEqual(idd_s, frozenset({("phone_e164", "12015550142")}))

        self.assertEqual(nat10_s & nat11_d_s, frozenset())
        self.assertEqual(nat10_s & e164_s, frozenset())
        self.assertEqual(nat11_d_s & e164_s, frozenset())

        expected_loose = frozenset({
            ("phone_e164", "12015550142"),
            ("phone_nat", "12015550142"),
            ("phone_nat", _US_NAT10_DIGITS),
        })
        for loose in (nat10_l, nat11_d_l, nat11_s_l, e164_l, idd_l):
            self.assertEqual(loose, expected_loose)

    def test_16_to_18_raw_digit_idd_and_trunk_forms_parse_cleanly(self) -> None:
        de_s, de_l = tk.parse_phone_keys(_DE_E164)
        self.assertEqual(de_s, frozenset({("phone_e164", "4917055500142")}))
        self.assertEqual(de_l, frozenset({("phone_e164", "4917055500142")}))

        idd_tr_s, idd_tr_l = tk.parse_phone_keys(_DE_IDD00_TRUNK)
        self.assertEqual(idd_tr_s, frozenset())
        self.assertIn(("phone_e164", "4917055500142"), idd_tr_l)

        plus_tr_s, plus_tr_l = tk.parse_phone_keys(_DE_PLUS_TRUNK)
        self.assertEqual(plus_tr_s, frozenset())
        self.assertIn(("phone_e164", "4917055500142"), plus_tr_l)

        de14_s, de14_l = tk.parse_phone_keys(_DE_E164_14)
        idd16_s, idd16_l = tk.parse_phone_keys(_DE_IDD00_16)
        self.assertEqual(idd16_s, de14_s)
        self.assertEqual(idd16_l, de14_l)

        idd17_s, idd17_l = tk.parse_phone_keys(_DE_IDD00_17)
        self.assertEqual(idd17_s, frozenset())
        self.assertIn(("phone_e164", "49151155500142"), idd17_l)

        tw15_s, _ = tk.parse_phone_keys(_TW_E164_15)
        tw18_s, tw18_l = tk.parse_phone_keys(_TW_IDD00_18)
        self.assertEqual(tw18_s, frozenset())
        self.assertEqual(tw18_l, tw15_s)

        too_long = _asm("00 ", "886 ", "(0) ", "91234 ", "5550-", "0142")
        self.assertEqual(tk.parse_phone_keys(too_long), (frozenset(), frozenset()))

    def test_obfuscated_p1_1_percent_and_non_phone_inputs(self) -> None:
        comb_s, comb_l = tk.parse_phone_keys(_US_COMB)
        self.assertEqual(comb_s, frozenset())
        self.assertIn(("phone_nat", _US_NAT10_DIGITS), comb_l)
        self.assertIn(("phone_e164", "12015550142"), comb_l)

        # [P1-1] Unified per-round percent-escape & confusable normalizer on phones.
        p1_1_phones = [
            _asm("+1%2520", "201%2520", "555%2520", "0142"),
            _asm("+1%\u030120", "201", "555", "0142"),
            _asm("+1%2\u03010", "201", "555", "0142"),
            _asm("+1%\u00b420", "201", "555", "0142"),
            _asm("+1%\x0020", "201", "555", "0142"),
            _asm("+1%\uff12\uff10", "201", "555", "0142"),
            _asm("+1%\u0662\u0660", "201", "555", "0142"),
            _asm("+1\u066a20", "201", "555", "0142"),
            _asm("+1%EF%BC%8520", "201", "555", "0142"),
            _asm("+1%EF%B9%AA20", "201", "555", "0142"),
            _asm("+1%25%E2%80%8B20", "201", "555", "0142"),
            _asm("+1%25%0020", "201", "555", "0142"),
            _asm("+1%25%CC%8120", "201", "555", "0142"),
            _asm("%\u03012\uff421", "201", "555", "0142"),  # %2b -> '+'
        ]
        for raw_p in p1_1_phones:
            with self.subTest(raw_p=repr(raw_p)):
                ps, pl = tk.parse_phone_keys(raw_p)
                self.assertEqual(ps, frozenset())
                self.assertIn(("phone_e164", "12015550142"), pl)

        for non_phone in (
            "",
            "123456",
            "alice@example.org",
            "abc1234567",
            "00000000-0000-4000-8000-000000000001",
        ):
            self.assertEqual(tk.parse_phone_keys(non_phone), (frozenset(), frozenset()))


class EmailKeyAlgebraTests(unittest.TestCase):
    def test_email_canonical_quoted_r2_idn_and_obfuscated(self) -> None:
        plain_s, plain_l = tk.extract_email_keys("Alice.Smith@Example.ORG")
        expected = frozenset({("email", "alice.smith@example.org")})
        self.assertEqual(plain_s, expected)
        self.assertEqual(plain_l, expected)

        q_s, q_l = tk.extract_email_keys('"alice.smith"@example.org')
        self.assertEqual(q_l, expected)
        self.assertEqual(q_s, expected)
        qe_s, qe_l = tk.extract_email_keys('"alice\\.smith"@example.org')
        self.assertEqual(qe_l, expected)
        self.assertEqual(qe_s, frozenset())
        qs_s, qs_l = tk.extract_email_keys('"alice smith"@example.org')
        self.assertEqual(qs_l, frozenset({("email", "alice smith@example.org")}))
        self.assertEqual(qs_s, qs_l)

        for demoted_email, canon_email in (
            (r'"\a\l\i\c\e"@example.edu', "alice@example.edu"),
            ("alice@example.edu.....", "alice@example.edu"),
            ("alice@example.edu.", "alice@example.edu"),
            ("<  alice@example.edu  >", "alice@example.edu"),
            ('"alice\u0142"@example.org', "alice\u0142@example.org"),
            ("alice@example.org\n", "alice@example.org"),
        ):
            with self.subTest(demoted_email=demoted_email):
                ds, dl = tk.extract_email_keys(demoted_email)
                self.assertEqual(ds, frozenset())
                self.assertEqual(dl, frozenset({("email", canon_email)}))

        for sp_obf, expected_em in (
            ("alice@example[dot]org", "alice@example.org"),
            ("alice[@]example[.]org", "alice@example.org"),
            ("'a'@'example.org'", "a@example.org"),
            ("alice(at)example(dot)org", "alice@example.org"),
            ("alice\uff0540example.org", "alice@example.org"),
            ("alice\ufe6a40example.org", "alice@example.org"),
            ("alice%\u200b40example.org", "alice@example.org"),
        ):
            with self.subTest(sp_obf=sp_obf):
                os_, ol_ = tk.extract_email_keys(sp_obf)
                self.assertEqual(os_, frozenset())
                self.assertIn(("email", expected_em), ol_)

        # R2 IDN A-label vs U-label & ASCII-confusable bidirectional W6-3 matching.
        idn_w63_pairs = [
            ("alice@xn--80a1acny.example.org", "alice@\u043f\u043e\u0447\u0442\u0430.example.org"),
            ("alice@xn--strae-oqa.example.org", "alice@stra\u00dfe.example.org"),
            ("alice@xn--stanbul-qfb.example.org", "alice@\u0131stanbul.example.org"),
            ("alice@xn--ska.example.org", "alice@\u01f0.example.org"),
            ("alice@xn--mxa.example.org", "alice@\u03b1.example.org"),
            ("alice@xn--80ak6aa92e.example.org", "alice@\u0430\u0440\u0440\u04cf\u0435.example.org"),
            ("alice@xn--80ak6aa92e.example.org", "alice@apple.example.org"),
        ]
        for a_form, u_form in idn_w63_pairs:
            with self.subTest(a_form=a_form, u_form=u_form):
                _, al = tk.extract_email_keys(a_form)
                _, ul = tk.extract_email_keys(u_form)
                self.assertTrue(al & ul, f"no loose overlap: {al} vs {ul}")
                self.assertFalse(_w63_is_allowed([a_form], [u_form], a_form))
                self.assertFalse(_w63_is_allowed([u_form], [a_form], u_form))

        # Invalid/overlong IDN label fails safely.
        self.assertEqual(
            tk.extract_email_keys("alice@" + "\u00fc" * 64 + ".example.org"),
            (frozenset(), frozenset()),
        )

        # NFC, NFD, and Punycode symmetry.
        idn_u_s, idn_u_l = tk.extract_email_keys("alice@m\u00fcnchen.example.org")
        idn_d_s, idn_d_l = tk.extract_email_keys("alice@mu\u0308nchen.example.org")
        idn_p_s, idn_p_l = tk.extract_email_keys("alice@xn--mnchen-3ya.example.org")
        expected_idn = frozenset({("email", "alice@xn--mnchen-3ya.example.org")})
        self.assertEqual(idn_u_s, expected_idn)
        self.assertEqual(idn_u_l, expected_idn)
        self.assertEqual(idn_d_s, frozenset())
        self.assertEqual(idn_d_l, expected_idn)
        self.assertEqual(idn_p_s, expected_idn)
        self.assertEqual(idn_p_l, expected_idn)

        for bad_hyphen_idn in ("alice@-\u00fc.example.org", "alice@\u00fc-.example.org"):
            with self.subTest(bad_hyphen_idn=bad_hyphen_idn):
                self.assertEqual(tk.extract_email_keys(bad_hyphen_idn), (frozenset(), frozenset()))

        for sharp_email in ("ali\u00dfe@example.org", "ali\u1e9ee@example.org"):
            with self.subTest(sharp_email=sharp_email):
                sh_s, sh_l = tk.extract_email_keys(sharp_email)
                self.assertEqual(sh_s, frozenset())
                self.assertEqual(sh_l, frozenset({("email", "alisse@example.org")}))

        obfuscated_alice = [
            "alice [at] example [dot] org",
            "alice [at] [ example ] [dot] [ org ]",
            "alice (at) example (dot) org",
            'alice [at] "example [dot] org"',
            'alice [at] "example" [dot] "org"',
            '"alice" [at] "example [dot] org"',
            "alice [at] 'example [dot] org'",
            "<alice [at] example [dot] org>",
            "alice%40example.org",
            "alice%2540example.org",
            "\u0430lice@example.org",
            "ali\u03f2e@example.org",
            "alice\u200b@example.org",
        ]
        for raw in obfuscated_alice:
            with self.subTest(raw=raw):
                s, l = tk.extract_email_keys(raw)
                self.assertEqual(s, frozenset())
                self.assertEqual(l, frozenset({("email", "alice@example.org")}))

        for raw in (
            "alice . smith @ example . org",
            "alice dot smith at example dot org",
            "alice [dot] smith [at] example [dot] org",
        ):
            with self.subTest(raw=raw):
                s, l = tk.extract_email_keys(raw)
                self.assertEqual(s, frozenset())
                self.assertEqual(l, expected)

        ap_s, ap_l = tk.extract_email_keys("o'brien [at] example [dot] org")
        self.assertEqual(ap_s, frozenset())
        self.assertEqual(ap_l, frozenset({("email", "o'brien@example.org")}))

        for raw_dom_ch, ascii_ch in (
            ("\u04ba", "h"), ("\u051a", "q"), ("\u051c", "w"), ("\u04c0", "l"),
            ("\u0500", "d"), ("\u0474", "v"), ("\u037f", "j"), ("\ua7ac", "g"),
        ):
            with self.subTest(raw_dom_ch=f"U+{ord(raw_dom_ch):04X}"):
                ds, dl = tk.extract_email_keys(f"alice@{raw_dom_ch}sub.example.org")
                self.assertEqual(ds, frozenset())
                self.assertIn(("email", f"alice@{ascii_ch}sub.example.org"), dl)
        nd_s, nd_l = tk.extract_email_keys("alice@sub\u0661.example.org")
        self.assertEqual(nd_s, frozenset())
        self.assertIn(("email", "alice@sub1.example.org"), nd_l)

        cm_s, cm_l = tk.extract_email_keys("a\u0301@example.org")
        self.assertEqual(cm_s, frozenset())
        self.assertEqual(cm_l, frozenset({("email", "a@example.org")}))

        # NFC vs NFD Greek uppercase accented W6-3 witness.
        nfc_greek = "alice@\u0386.example.org"
        nfd_greek = "alice@\u0391\u0301.example.org"
        self.assertFalse(_w63_is_allowed([nfc_greek], [nfd_greek], nfc_greek))
        self.assertFalse(_w63_is_allowed([nfc_greek], [nfc_greek], nfd_greek))

        for prose in (
            "not an email",
            "meet at the dot",
            "we met at campus and saw a dot com",
            "cat at hat",
            "alice@localhost",
        ):
            with self.subTest(prose=prose):
                self.assertEqual(tk.extract_email_keys(prose), (frozenset(), frozenset()))

    def test_p1_1_unified_per_round_percent_normalizer_on_emails(self) -> None:
        witnesses = [
            "alice%\u030140example.org",
            "alice%4\u03010example.org",
            "alice%\u03014\u03080example.org",
            "alice%\u034f40example.org",
            "alice%\u00b440example.org",
            "alice%\x0040example.org",
            "alice%\uff14\uff10example.org",
            "alice%\u0664\u0660example.org",
            "alice%\u06f4\u06f0example.org",
            "alice\u066a40example.org",
            "alice%EF%BC%8540example.org",
            "alice%EF%B9%AA40example.org",
            "alice%D9%AA40example.org",
            "alice%25%E2%80%8B40example.org",
            "alice%25%0040example.org",
            "alice%25%CC%8140example.org",
            "alice%25%EF%BC%94%EF%BC%90example.org",
            "alice@example%2\uff45org",
            # [P1-4] Halfwidth Katakana combining marks (\uff9e/\uff9f), commercial minus (\u2052),
            # and fold_text-equivalent hex digits (superscript, math bold, Cyrillic).
            "alice%\uff9e40example.org",
            "alice%4\uff9f0example.org",
            "alice\u205240example.org",
            "alice%\u2074\u2070example.org",
            "alice%\U0001d7d2\U0001d7ceexample.org",
            "alice@example%2\u0435org",
        ]
        for raw_em in witnesses:
            with self.subTest(raw_em=repr(raw_em)):
                es, el = tk.extract_email_keys(raw_em)
                self.assertEqual(es, frozenset())
                self.assertIn(("email", "alice@example.org"), el)

    def test_p1_3_confusable_free_idna2008_casefold_domain_algebra(self) -> None:
        # Uppercase & lowercase Greek and Cyrillic IDNs MUST emit identical
        # canonical strict & loose keys across direct '@', '\uff20', '\ufe6b',
        # '[at]'/'[dot]', percent-encoded, and 'xn--' A-labels.
        idn_groups: list[tuple[str, list[str], list[str]]] = [
            (
                "alice@xn--nxasmm1c.example.org",
                [
                    "alice@\u0392\u038c\u039b\u039f\u03a3.example.org",  # ΒΌΛΟΣ
                    "alice@\u03b2\u03cc\u03bb\u03bf\u03c2.example.org",  # βόλος
                    "alice@xn--nxasmm1c.example.org",
                ],
                [
                    "alice\uff20\u0392\u038c\u039b\u039f\u03a3.example.org",
                    "alice\ufe6b\u0392\u038c\u039b\u039f\u03a3.example.org",
                    "alice [at] \u0392\u038c\u039b\u039f\u03a3 [dot] example [dot] org",
                    "alice(at)\u0392\u038c\u039b\u039f\u03a3(dot)example(dot)org",
                    "alice%40%CE%92%CE%8C%CE%9B%CE%9F%CE%A3.example.org",
                ],
            ),
            (
                _asm("alice", "@", "xn--nxasmm1c.xn--qxam"),
                [
                    "alice@\u0392\u038c\u039b\u039f\u03a3.\u03b5\u03bb",  # ΒΌΛΟΣ.ελ
                    "alice@\u0392\u038c\u039b\u039f\u03a3.\u0395\u039b",  # ΒΌΛΟΣ.ΕΛ
                    "alice@\u03b2\u03cc\u03bb\u03bf\u03c2.\u03b5\u03bb",  # βόλος.ελ
                    _asm("alice", "@", "xn--nxasmm1c.xn--qxam"),
                ],
                [
                    "alice\uff20\u0392\u038c\u039b\u039f\u03a3.\u03b5\u03bb",
                    "alice [at] \u0392\u038c\u039b\u039f\u03a3 [dot] \u03b5\u03bb",
                ],
            ),
            (
                _asm("alice", "@", "xn--e1afmkfd.xn--p1ai"),
                [
                    "alice@\u041f\u0420\u0418\u041c\u0415\u0420.\u0440\u0444",  # ПРИМЕР.рф
                    "alice@\u043f\u0440\u0438\u043c\u0435\u0440.\u0440\u0444",  # пример.рф
                    "alice@\u041f\u0420\u0418\u041c\u0415\u0420.\u0420\u0424",  # ПРИМЕР.РФ
                    _asm("alice", "@", "xn--e1afmkfd.xn--p1ai"),
                ],
                [
                    "alice\uff20\u041f\u0420\u0418\u041c\u0415\u0420.\u0440\u0444",
                    "alice [at] \u041f\u0420\u0418\u041c\u0415\u0420 [dot] \u0440\u0444",
                ],
            ),
            (
                _asm("alice", "@", "xn--80a1acny.xn--p1ai"),
                [
                    "alice@\u041f\u041e\u0427\u0422\u0410.\u0440\u0444",  # ПОЧТА.рф
                    "alice@\u043f\u043e\u0447\u0442\u0430.\u0440\u0444",  # почта.рф
                    _asm("alice", "@", "xn--80a1acny.xn--p1ai"),
                ],
                [
                    "alice\uff20\u041f\u041e\u0427\u0422\u0410.\u0440\u0444",
                    "alice [at] \u041f\u041e\u0427\u0422\u0410 [dot] \u0440\u0444",
                ],
            ),
            (
                _asm("alice", "@", "xn--80adxhks.xn--p1ai"),
                [
                    "alice@\u041c\u041e\u0421\u041a\u0412\u0410.\u0440\u0444",  # МОСКВА.рф
                    "alice@\u043c\u043e\u0441\u043a\u0432\u0430.\u0440\u0444",  # москва.рф
                    _asm("alice", "@", "xn--80adxhks.xn--p1ai"),
                ],
                [
                    "alice\uff20\u041c\u041e\u0421\u041a\u0412\u0410.\u0440\u0444",
                    "alice [at] \u041c\u041e\u0421\u041a\u0412\u0410 [dot] \u0440\u0444",
                ],
            ),
            (
                "alice@xn--h1aheu.example.org",
                [
                    "alice@\u041c\u0418\u041d\u0422.example.org",  # МИНТ
                    "alice@\u043c\u0438\u043d\u0442.example.org",  # минт
                    "alice@xn--h1aheu.example.org",
                ],
                [
                    "alice\uff20\u041c\u0418\u041d\u0422.example.org",
                    "alice [at] \u041c\u0418\u041d\u0422 [dot] example [dot] org",
                ],
            ),
        ]
        for canon_email, strict_forms, obf_forms in idn_groups:
            expected_key = ("email", canon_email)
            for form in strict_forms:
                with self.subTest(canon=canon_email, form=form):
                    s, l = tk.extract_email_keys(form)
                    self.assertEqual(s, frozenset({expected_key}))
                    self.assertIn(expected_key, l)
                    # Strict cross-match with A-label.
                    self.assertTrue(_w63_is_allowed([canon_email], [], form))
                    self.assertTrue(_w63_is_allowed([form], [], canon_email))
            for obf_form in obf_forms:
                with self.subTest(canon=canon_email, obf_form=obf_form):
                    os_, ol_ = tk.extract_email_keys(obf_form)
                    self.assertEqual(os_, frozenset())
                    self.assertIn(expected_key, ol_)
                    # Bidirectional W6-3 blocking between obfuscated & canonical.
                    self.assertFalse(_w63_is_allowed([canon_email], [obf_form], canon_email))
                    self.assertFalse(_w63_is_allowed([strict_forms[0]], [obf_form], strict_forms[0]))

        # Medial-sigma casefold variant matches ΒΌΛΟΣ / βόλος / xn--nxasmm1c in loose_keys.
        _, med_l = tk.extract_email_keys("alice@\u03b2\u03cc\u03bb\u03bf\u03c3.example.org")
        _, upper_l = tk.extract_email_keys("alice@\u0392\u038c\u039b\u039f\u03a3.example.org")
        _, albl_l = tk.extract_email_keys("alice@xn--nxasmm1c.example.org")
        self.assertTrue(med_l & upper_l)
        self.assertTrue(med_l & albl_l)

        # Visual homoglyph spoofing of Latin domains still matches in loose_keys, never strict.
        hom_s, hom_l = tk.extract_email_keys("alice@\u0412ANK.example.org")
        self.assertEqual(hom_s, frozenset())
        self.assertIn(("email", "alice@bank.example.org"), hom_l)

        # [P1-3] Obfuscated IDN emails with fullwidth/homoglyph/combining-mark/small-bracket
        # [at]/[dot] MUST preserve untouched Greek/Cyrillic IDN labels for W6-3 matching.
        p1_3_obf_idn_cases = [
            ("alice [\uff41\uff54] \u041f\u0420\u0418\u041c\u0415\u0420 [\uff44\uff4f\uff54] \u0440\u0444",
             _asm("alice", "@", "xn--e1afmkfd.xn--p1ai")),
            ("alice [\u0430t] \u041f\u0420\u0418\u041c\u0415\u0420 [dot] \u0440\u0444",
             _asm("alice", "@", "xn--e1afmkfd.xn--p1ai")),
            ("alice [a\u0301t] \u0392\u038c\u039b\u039f\u03a3 [dot] \u03b5\u03bb",
             _asm("alice", "@", "xn--nxasmm1c.xn--qxam")),
            ("alice \ufe59at\ufe5a \u041f\u0420\u0418\u041c\u0415\u0420 \ufe59dot\ufe5a \u0440\u0444",
             _asm("alice", "@", "xn--e1afmkfd.xn--p1ai")),
            ("alice \ufe5dat\ufe5e \u041f\u0420\u0418\u041c\u0415\u0420 \ufe5ddot\ufe5e \u0440\u0444",
             _asm("alice", "@", "xn--e1afmkfd.xn--p1ai")),
            ("alice \u0430t \u041f\u0420\u0418\u041c\u0415\u0420 d\u043et \u0440\u0444",
             _asm("alice", "@", "xn--e1afmkfd.xn--p1ai")),
        ]
        for raw_obf, canon_em in p1_3_obf_idn_cases:
            with self.subTest(raw_obf=repr(raw_obf)):
                os_, ol_ = tk.extract_email_keys(raw_obf)
                self.assertEqual(os_, frozenset())
                self.assertIn(("email", canon_em), ol_)
                self.assertFalse(_w63_is_allowed([canon_em], [raw_obf], canon_em))

    def test_p2_1_email_strict_minimality_punycode_and_whitespace_quoted_local(self) -> None:
        # Invalid, uppercase-decoded, control-char, invisible-char, leading-combining,
        # R-LDH (3rd/4th '--'), dotted-I, and symbol/emoji punycode MUST NOT enter strict_keys.
        for bad_puny in (
            "alice@xn--zzzzzz.example.org",
            "alice@xn--apple-00a.example.org",
            "alice@xn--apple-a.example.org",
            "alice@xn--apple-pt3b.example.org",
            "alice@xn--tda74h.example.org",         # leading combining mark (\u0301ü)
            "alice@\u0301\u00fc.example.org",
            "alice@xn--ab--cd-8ya.example.org",     # hyphens at positions 3-4 (ab--cdü)
            "alice@ab--cd\u00fc.example.org",
            "alice@xn--istanbul-o0e.example.org",   # i\u0307stanbul
            "alice@\u0130stanbul.example.org",      # İstanbul
            "alice@xn--a-jv3s.example.org",         # emoji (a😀)
            "alice@a\U0001f600.example.org",
            "alice@xn--a-nca.example.org",          # symbol (a©)
            "alice@a\u00a9.example.org",
        ):
            with self.subTest(bad_puny=repr(bad_puny)):
                ps, pl = tk.extract_email_keys(bad_puny)
                self.assertEqual(ps, frozenset())
                tk.IdentityKeySet.from_key_pairs([(ps, pl)])

        # Symmetric RFC 5891 strict acceptance for Indic/Devanagari & Thai NFC combining vowel signs.
        for u_form, a_form in (
            ("alice@\u0909\u0926\u093e\u0939\u0930\u0923.\u092d\u093e\u0930\u0924",
             _asm("alice", "@", "xn--p1b6ci4b4b3a.xn--h2brj9c")),
            ("alice@\u0e15\u0e31\u0e27\u0e2d\u0e22\u0e48\u0e32\u0e07.\u0e44\u0e17\u0e22",
             _asm("alice", "@", "xn--72c1a1bt4awk9o.xn--o3cw4h")),
        ):
            with self.subTest(u_form=u_form, a_form=a_form):
                us, ul = tk.extract_email_keys(u_form)
                as_, al = tk.extract_email_keys(a_form)
                expected_k = frozenset({("email", a_form)})
                self.assertEqual(us, expected_k)
                self.assertEqual(as_, expected_k)
                self.assertEqual(ul, al)

        # Symmetric strict rejection between U-label and A-label for confusable/sharp-s/dotless-i labels.
        for u_form, a_form in (
            ("alice@\u0430\u0440\u0440\u04cf\u0435.example.org", "alice@xn--80ak6aa92e.example.org"),
            ("alice@stra\u00dfe.example.org", "alice@xn--strae-oqa.example.org"),
            ("alice@\u0131stanbul.example.org", "alice@xn--stanbul-qfb.example.org"),
            ("alice@\u03b1.example.org", "alice@xn--mxa.example.org"),
        ):
            with self.subTest(sym_u=u_form, sym_a=a_form):
                us, ul = tk.extract_email_keys(u_form)
                as_, al = tk.extract_email_keys(a_form)
                self.assertEqual(us, frozenset())
                self.assertEqual(as_, frozenset())
                self.assertTrue(ul & al)

        # Whitespace-only quoted local-parts MUST NOT enter strict_keys and must never produce invalid keys.
        for ws_quoted in (
            '"   "@example.org',
            '"\t"@example.org',
            '"\u00a0"@example.org',
            '""@example.org',
        ):
            with self.subTest(ws_quoted=repr(ws_quoted)):
                ws_s, ws_l = tk.extract_email_keys(ws_quoted)
                self.assertEqual(ws_s, frozenset())
                tk.IdentityKeySet.from_key_pairs([(ws_s, ws_l)])


class UriKeyAlgebraTests(unittest.TestCase):
    def test_r1_r2_uri_schemes_delimiters_multi_target_and_strict_hygiene(self) -> None:
        tg_enc_s, tg_enc_l = tk.extract_uri_keys("https://t.me/%2561lice_ops")
        self.assertEqual(tg_enc_s, frozenset())
        self.assertEqual(tg_enc_l, frozenset({
            ("uri", "https://t.me/alice_ops"),
            ("handle", "alice_ops"),
        }))

        tg_plain_s, tg_plain_l = tk.extract_uri_keys("https://telegram.me/Alice_Ops")
        self.assertEqual(tg_plain_s, tg_enc_l)
        self.assertEqual(tg_plain_l, tg_enc_l)

        sk_enc_s, sk_enc_l = tk.extract_uri_keys("skype:%2561lice_ops?call")
        self.assertEqual(sk_enc_s, frozenset())
        self.assertEqual(sk_enc_l, frozenset({
            ("uri", "skype:alice_ops"),
            ("handle", "alice_ops"),
        }))

        tel_enc = _asm("tel:+1%2520", "201%2520", "555%2520", "0142")
        tel_enc_s, tel_enc_l = tk.extract_uri_keys(tel_enc)
        self.assertEqual(tel_enc_s, frozenset())
        self.assertIn(("uri", "tel:" + _US_E164_COMPACT), tel_enc_l)
        self.assertIn(("phone_e164", "12015550142"), tel_enc_l)
        self.assertIn(("phone_nat", _US_NAT10_DIGITS), tel_enc_l)

        tel_de_trunk = _asm("tel:+49%20(0)%20", "170%20", "5550-", "0142")
        tel_de_s, tel_de_l = tk.extract_uri_keys(tel_de_trunk)
        self.assertEqual(tel_de_s, frozenset())
        self.assertIn(("phone_e164", "4917055500142"), tel_de_l)
        self.assertIn(("uri", _asm("tel:+49", "170", "5550", "0142")), tel_de_l)

        wa_enc = _asm("https://wa.me/1%2520", "201%2520", "555%2520", "0142")
        wa_enc_s, wa_enc_l = tk.extract_uri_keys(wa_enc)
        self.assertEqual(wa_enc_s, frozenset())
        self.assertIn(("uri", "https://wa.me/12015550142"), wa_enc_l)
        self.assertIn(("phone_e164", "12015550142"), wa_enc_l)

        api_wa = _asm("https://api.whatsapp.com/send?phone=1", "201", "555", "0142")
        _, api_wa_l = tk.extract_uri_keys(api_wa)
        self.assertIn(("uri", "https://wa.me/12015550142"), api_wa_l)
        self.assertIn(("phone_e164", "12015550142"), api_wa_l)

        _, mailto_l = tk.extract_uri_keys("mailto:alice%2540example.edu?subject=Hi")
        self.assertIn(("email", "alice@example.edu"), mailto_l)
        self.assertIn(("uri", "mailto:alice@example.edu"), mailto_l)

        sms_s, sms_l = tk.extract_uri_keys("sms:" + _US_E164_COMPACT)
        self.assertIn(("uri", "sms:" + _US_E164_COMPACT), sms_s)
        self.assertIn(("phone_e164", "12015550142"), sms_l)

        _, tg_scheme_l = tk.extract_uri_keys("tg://resolve?domain=%2561lice_ops")
        self.assertIn(("handle", "alice_ops"), tg_scheme_l)
        self.assertIn(("uri", "https://t.me/alice_ops"), tg_scheme_l)

        viber_uri = _asm("viber://chat?number=+49", "170", "5550", "0142")
        _, viber_l = tk.extract_uri_keys(viber_uri)
        self.assertIn(("phone_e164", "4917055500142"), viber_l)

        sig_me_p = _asm("https://signal.me/#p/+1", "201", "555", "0142")
        sig_me_ps, sig_me_pl = tk.extract_uri_keys(sig_me_p)
        self.assertIn(("phone_e164", "12015550142"), sig_me_ps)
        self.assertIn(("phone_e164", "12015550142"), sig_me_pl)

        _, sig_me_u_l = tk.extract_uri_keys("https://signal.me/#u/%2561lice_ops.01")
        self.assertIn(("handle", "alice_ops.01"), sig_me_u_l)

        sig_scheme = _asm("signal:+1", "201", "555", "0142")
        _, sig_scheme_l = tk.extract_uri_keys(sig_scheme)
        self.assertIn(("phone_e164", "12015550142"), sig_scheme_l)

        wapp_scheme = _asm("whatsapp://send?phone=+49", "170", "5550", "0142")
        _, wapp_scheme_l = tk.extract_uri_keys(wapp_scheme)
        self.assertIn(("phone_e164", "4917055500142"), wapp_scheme_l)

        self.assertEqual(tk.extract_uri_keys("https://example.org/docs"), (frozenset(), frozenset()))

        for malformed in (
            "https://[bad/alice",
            "https://]bad/alice",
            "http://[1234::5678::90ab]/alice",
            "https://t.me\uff1f/alice_ops",
            "tg://[bad?domain=alice",
            "viber://[bad?number=12015550142",
            "signal://[bad#u/alice",
            "whatsapp://[bad?phone=12015550142",
        ):
            with self.subTest(malformed=malformed):
                ms, ml = tk.extract_uri_keys(malformed)
                tk.IdentityKeySet.from_key_pairs([(ms, ml)])

        for raw_tg in (
            "https\uff1a//t.me/alice_ops",
            "https\uff1a//t.me:443/alice_ops",
            "https://t.me\uff0falice_ops",
            "https://t.me\u2044alice_ops",
            "https://t.me/%73/alice_ops",
            "https://%74.me/alice_ops",
        ):
            with self.subTest(raw_tg=raw_tg):
                s, l = tk.extract_uri_keys(raw_tg)
                self.assertEqual(s, frozenset())
                self.assertEqual(l, frozenset({
                    ("uri", "https://t.me/alice_ops"),
                    ("handle", "alice_ops"),
                }))

        for sig_phone in (
            _asm("https://signal.me/#P/+1", "201", "555", "0142"),
            _asm("https://signal.me/#%50%2F%2B1", "201", "555", "0142"),
            _asm("https://signal.me/#p%E2%80%8B/+1", "201", "555", "0142"),
            _asm("https://signal.me/#\uff50/+1", "201", "555", "0142"),
            _asm("https://signal.me/#\u0440/+1", "201", "555", "0142"),
            _asm("signal:#P/+1", "201", "555", "0142"),
            _asm("https://signal.me/%23P/%2B1", "201", "555", "0142"),
        ):
            with self.subTest(sig_phone=sig_phone):
                ss, sl = tk.extract_uri_keys(sig_phone)
                self.assertEqual(ss, frozenset())
                self.assertIn(("phone_e164", "12015550142"), sl)
                self.assertIn(("uri", "https://signal.me/#p/" + _US_E164_COMPACT), sl)

        for sig_user in ("https://signal.me/#U/alice.01", "signal:#U/alice.01"):
            with self.subTest(sig_user=sig_user):
                ss, sl = tk.extract_uri_keys(sig_user)
                self.assertEqual(ss, frozenset())
                self.assertIn(("handle", "alice.01"), sl)
                self.assertIn(("uri", "https://signal.me/#u/alice.01"), sl)

        p1_2_r1_cases = [
            ("mailto%3Aalice%40example.edu", ("email", "alice@example.edu")),
            (_asm("tel%3A%2B1", "201", "555", "0142"), ("phone_e164", "12015550142")),
            ("https%3A%2F%2Ft.me%2Falice", ("handle", "alice")),
            ("mailto:alice%40example.edu%3Fsubject=hi", ("email", "alice@example.edu")),
            ("mailto:alice@example.edu%23frag", ("email", "alice@example.edu")),
            ("mailto:?to=alice@example.edu", ("email", "alice@example.edu")),
            (_asm("tel:%2B1", "201", "555", "0142", "%3Bext=123"), ("phone_e164", "12015550142")),
            (_asm("https://api.whatsapp.com/send%3Fphone=1", "201", "555", "0142"),
             ("phone_e164", "12015550142")),
            (_asm("https://api.whatsapp.com/send?phone%3D1", "201", "555", "0142"),
             ("phone_e164", "12015550142")),
            (_asm("whatsapp://send%3Fphone=1", "201", "555", "0142"),
             ("phone_e164", "12015550142")),
            ("tg://resolve%3Fdomain=alice", ("handle", "alice")),
            ("tg://resolve?foo=1%26domain=alice", ("handle", "alice")),
            ("https://t.me/alice%2F123", ("handle", "alice")),
            ("https://t.me/s%2Falice", ("handle", "alice")),
            ("https://t.me/alice%3Fstart=1", ("handle", "alice")),
            (_asm("https://wa.me/1", "201", "555", "0142", "%3Ftext=hi"),
             ("phone_e164", "12015550142")),
            (_asm("viber://chat%3Fnumber=%2B1", "201", "555", "0142"),
             ("phone_e164", "12015550142")),
            (_asm("https://api.whatsapp.com/send%3Ftext=a%23b&phone=1", "201", "555", "0142"),
             ("phone_e164", "12015550142")),
            ("tg://resolve?foo=a%23b%26domain=alice", ("handle", "alice")),
            ("tg://resolve?foo=a%2523b%2526domain=alice", ("handle", "alice")),
            ("https://t.me/\uff0561lice", ("handle", "alice")),
            ("mailto\ufe6a3Aalice\uff0540example.org", ("email", "alice@example.org")),
        ]
        for raw_u, expected_key in p1_2_r1_cases:
            with self.subTest(raw_u=raw_u):
                us, ul = tk.extract_uri_keys(raw_u)
                self.assertEqual(us, frozenset())
                self.assertIn(expected_key, ul)

        # Multi-target & ';'-separated & RFC 3966 phone-context.
        multi_target_cases = [
            (_asm("sms:+1", "201", "555", "0142", ",+1", "201", "555", "0199"),
             {("phone_e164", "12015550142"), ("phone_e164", "12015550199")}),
            ("skype:alice_ops;bob_ops?chat",
             {("handle", "alice_ops"), ("handle", "bob_ops")}),
            ("mailto:alice@example.org;bob@example.org",
             {("email", "alice@example.org"), ("email", "bob@example.org")}),
            ("mailto:alice@example.org\uff0cbob@example.org",
             {("email", "alice@example.org"), ("email", "bob@example.org")}),
            (_asm("signal:+1-", "201-", "555-", "0199", "#p/+1-", "201-", "555-", "0142"),
             {("phone_e164", "12015550199"), ("phone_e164", "12015550142")}),
            (_asm("signal:+1-", "201-", "555-", "0199", "#u/alice_ops"),
             {("phone_e164", "12015550199"), ("handle", "alice_ops")}),
            (_asm("whatsapp:+1-", "201-", "555-", "0199", "?phone=+1-", "201-", "555-", "0142"),
             {("phone_e164", "12015550199"), ("phone_e164", "12015550142")}),
            (_asm("whatsapp://+1-", "201-", "555-", "0199", "?phone=+1-", "201-", "555-", "0142"),
             {("phone_e164", "12015550199"), ("phone_e164", "12015550142")}),
            ("tg://resolve?domain=alice_ops&domain=bob_thirdparty",
             {("handle", "alice_ops"), ("handle", "bob_thirdparty")}),
            (_asm("tg://resolve?domain=alice_ops&phone=+1", "201", "555", "0199"),
             {("handle", "alice_ops"), ("phone_e164", "12015550199")}),
            ("tg://user?id=123&id=999999",
             {("uri", "tg:id:123"), ("uri", "tg:id:999999")}),
            (_asm("viber://chat?number=+1", "201", "555", "0142", "&chaturi=bob_thirdparty"),
             {("phone_e164", "12015550142"), ("handle", "bob_thirdparty")}),
            (_asm("https://api.whatsapp.com/send?phone=1", "201", "555", "0142",
                  "&phone=1", "201", "555", "0199"),
             {("phone_e164", "12015550142"), ("phone_e164", "12015550199")}),
        ]
        for mt_uri, exp_subset in multi_target_cases:
            with self.subTest(mt_uri=mt_uri):
                mts, mtl = tk.extract_uri_keys(mt_uri)
                self.assertEqual(mts, frozenset())
                self.assertTrue(exp_subset <= mtl, f"missing {exp_subset - mtl}")

        # RFC 3966 tel: ;phone-context=
        tel_ctx = _asm("tel:", "201-", "555-", "0142", ";phone-context=+44")
        tc_s, tc_l = tk.extract_uri_keys(tel_ctx)
        self.assertEqual(tc_s, frozenset())
        self.assertIn(("phone_nat", _US_NAT10_DIGITS), tc_l)
        self.assertIn(("phone_e164", "442015550142"), tc_l)

        # Unparsed extra components, @-prefix, empty delims, reserved TG, assume_e164 without '+'
        strict_barred_uris = [
            "mailto:alice@example.org?subject=bob@example.edu",
            "mailto:alice@example.org#bob@example.net",
            "mailto://alice@example.org",
            "mailto:alice@example.org,",
            "mailto:alice@example.org;foo",
            _asm("tel://+1-", "201-", "555-", "0142"),
            _asm("tel:+1-", "201-", "555-", "0142", "?foo=1"),
            _asm("tel:+1-", "201-", "555-", "0142", "#frag"),
            _asm("sms://+1-", "201-", "555-", "0142"),
            _asm("sms:+1-", "201-", "555-", "0142", "?body=hi"),
            _asm("sms:+1-", "201-", "555-", "0142", "&body=hi"),
            "skype:alice_ops?chat&topic=bob",
            "skype:alice_ops#frag",
            "skype:alice_ops;chat",
            "skype://alice_ops",
            "skype:@alice_ops",
            "skype:live:@alice_ops",
            "skype:live:.cid.1234..5678.",
            "tg://evil.example.org/bob?domain=alice_ops",
            "tg://resolve?domain=alice_ops&text=bob",
            "tg://resolve?domain=alice_ops#",
            "tg://resolve?domain=@alice_ops",
            "tg://resolve?domain=alice_ops&",
            "tg://user?id= 123 ",
            _asm("viber://chat?number=+1", "201", "555", "0142", "&text=bob"),
            "https://t.me/alice_ops/bob",
            "https://t.me/alice_ops?",
            "https://t.me/alice_ops#",
            "https://t.me///alice_ops///",
            "https://t.me/@alice_ops",
            "https://t.me..../alice",
            "https://t.me:abc/alice_ops",
            "https://t.me:99999/alice_ops",
            "https://t.me:/alice_ops",
            _asm("https://bob_thirdparty:secret", "@", "t.me/alice_ops"),
            _asm("https://wa.me/", "201", "555", "0142"),
            _asm("https://wa.me/+1-", "201-", "555-", "0142", "/bob"),
            _asm("https://wa.me/+1", "201", "555", "0142", "?"),
            _asm("https://api.whatsapp.com/send?phone=", "201", "555", "0142"),
            _asm("https://api.whatsapp.com/send?phone=+1", "201", "555", "0142", "&"),
            _asm("https://signal.me/#p/", "201-", "555-", "0142"),
            "https://signal.me/extra#u/alice_ops",
            "https://signal.me/?x=1#u/alice_ops",
            "https://signal.me/#u/alice_ops/",
            "https://signal.me/#u/alice_ops?ref=1",
            "https://signal.me/#u/@alice_ops",
            _asm("https://signal.me/?#p/+1", "201", "555", "0142"),
            _asm("signal:+1", "201", "555", "0142", "?"),
            _asm("signal:+1", "201", "555", "0142", "#"),
        ]
        for barred in strict_barred_uris:
            with self.subTest(barred=barred):
                bs, bl = tk.extract_uri_keys(barred)
                self.assertEqual(bs, frozenset())
                self.assertTrue(bl, f"expected loose_keys for {barred}")

        # Reserved TG routes & non-ASCII No tg user ids never emit strict_keys.
        for bad_tg in (
            "tg://resolve?domain=joinchat",
            "https://t.me/s",
            "https://t.me/addstickers",
            "tg://resolve?domain=proxy",
            "tg://user?id=\u1369",
            "tg://user?id=\u2776",
        ):
            with self.subTest(bad_tg=bad_tg):
                bs, _ = tk.extract_uri_keys(bad_tg)
                self.assertEqual(bs, frozenset())

        cid_s, cid_l = tk.extract_uri_keys("skype:live:.cid.1234567890abcdef")
        self.assertIn(("uri", "skype:live:.cid.1234567890abcdef"), cid_s)
        self.assertIn(("handle", "live:.cid.1234567890abcdef"), cid_l)

    def test_p1_1_unified_per_round_percent_normalizer_on_uris(self) -> None:
        witnesses = [
            ("https://t.me/%\u030161lice_ops", ("handle", "alice_ops")),
            ("https://t.me/%6\u03011lice_ops", ("handle", "alice_ops")),
            ("https://t.me/%\uff16\uff11lice_ops", ("handle", "alice_ops")),
            ("https://t.me/%\u0666\u0661lice_ops", ("handle", "alice_ops")),
            ("https://t.me/\u066a61lice_ops", ("handle", "alice_ops")),
            ("https://t.me/%EF%BC%8561lice_ops", ("handle", "alice_ops")),
            ("https://t.me/%EF%B9%AA61lice_ops", ("handle", "alice_ops")),
            ("https://t.me/%25%E2%80%8B61lice_ops", ("handle", "alice_ops")),
            ("https://t.me/%25%0061lice_ops", ("handle", "alice_ops")),
            ("https://t.me/%25%CC%8161lice_ops", ("handle", "alice_ops")),
            ("mailto%3\uff21alice@example.org", ("email", "alice@example.org")),
            ("mailto%3\uff41alice%\u0664\u0660example.org", ("email", "alice@example.org")),
            ("tg://resolve?domain=%\u030161lice_ops", ("handle", "alice_ops")),
            (_asm("tel:+1%\u030120", "201", "555", "0142"), ("phone_e164", "12015550142")),
            ("skype:%\u030161lice_ops", ("handle", "alice_ops")),
            # [P1-4] \uff9e/\uff9f, \u2052, superscript/math-bold/Cyrillic hex digits in URIs.
            ("https://t.me/%\uff9e61lice_ops", ("handle", "alice_ops")),
            ("https://t.me/\u205261lice_ops", ("handle", "alice_ops")),
            ("https://t.me/%\u2076\u00b9lice_ops", ("handle", "alice_ops")),
            ("mailto%3\u0430alice@example.org", ("email", "alice@example.org")),
        ]
        for raw_u, expected_key in witnesses:
            with self.subTest(raw_u=repr(raw_u)):
                us, ul = tk.extract_uri_keys(raw_u)
                self.assertEqual(us, frozenset())
                self.assertIn(expected_key, ul)

    def test_p1_2_confusable_hash_preservation_and_signal_secondary_hash(self) -> None:
        # Encoded and literal confusable '#' (\uff03, \ufe5f, \u266f) MUST NOT truncate
        # remaining query/userinfo/path across WhatsApp, Telegram, Viber, mailto:, t.me.
        confusable_hash_cases = [
            (_asm("https://api.whatsapp.com/send?text=a\uff03b&phone=+1", "201", "555", "0142"),
             ("phone_e164", "12015550142")),
            (_asm("https://api.whatsapp.com/send?text=a\ufe5fb&phone=+1", "201", "555", "0142"),
             ("phone_e164", "12015550142")),
            (_asm("https://api.whatsapp.com/send?text=a\u266fb&phone=+1", "201", "555", "0142"),
             ("phone_e164", "12015550142")),
            (_asm("https://api.whatsapp.com/send%3Ftext=a%EF%BC%83b%26phone=+1", "201", "555", "0142"),
             ("phone_e164", "12015550142")),
            (_asm("https://api.whatsapp.com/send%3Ftext=a%EF%B9%9Fb%26phone=+1", "201", "555", "0142"),
             ("phone_e164", "12015550142")),
            (_asm("https://api.whatsapp.com/send%3Ftext=a%25EF%25BC%2583b%26phone=+1", "201", "555", "0142"),
             ("phone_e164", "12015550142")),
            (_asm("whatsapp://send?text=a\uff03b&phone=+1", "201", "555", "0142"),
             ("phone_e164", "12015550142")),
            (_asm("whatsapp://send%3Ftext=a%EF%BC%83b%26phone=+1", "201", "555", "0142"),
             ("phone_e164", "12015550142")),
            ("tg://resolve?foo=a\uff03b&domain=alice_ops", ("handle", "alice_ops")),
            ("tg://resolve?foo=a%EF%BC%83b%26domain=alice_ops", ("handle", "alice_ops")),
            ("tg://resolve?foo=a%EF%B9%9Fb%26domain=alice_ops", ("handle", "alice_ops")),
            ("tg://resolve?foo=a%25%CC%8123b%26domain=alice_ops", ("handle", "alice_ops")),
            (_asm("viber://chat?foo=a\uff03b&number=+1", "201", "555", "0142"),
             ("phone_e164", "12015550142")),
            (_asm("viber://chat%3Ffoo=a%EF%BC%83b%26number=+1", "201", "555", "0142"),
             ("phone_e164", "12015550142")),
            ("mailto:alice@example.org?subject=a\uff03b&cc=bob@example.org",
             ("email", "bob@example.org")),
            ("mailto:alice@example.org%3Fsubject=a%EF%BC%83b%26cc=bob@example.org",
             ("email", "bob@example.org")),
            ("mailto:alice@example.org%EF%BC%83frag", ("email", "alice@example.org")),
            ("https://t.me/alice_ops\uff03frag", ("handle", "alice_ops")),
            ("https://t.me/alice_ops%EF%BC%83frag", ("handle", "alice_ops")),
            (_asm("https://bob:pass\uff03word", "@", "t.me/alice_ops"), ("handle", "alice_ops")),
            (_asm("https://bob:pass%EF%BC%83word", "@", "t.me/alice_ops"), ("handle", "alice_ops")),
        ]
        for raw_u, expected_key in confusable_hash_cases:
            with self.subTest(raw_u=repr(raw_u)):
                us, ul = tk.extract_uri_keys(raw_u)
                self.assertEqual(us, frozenset())
                self.assertIn(expected_key, ul)

        # Signal secondary '#' / '%23' / confusable '#' splitting & dec_path fallback.
        signal_sec_hash_cases = [
            ("https://signal.me/#u/alice_ops#extra",
             {("handle", "alice_ops"), ("uri", "https://signal.me/#u/alice_ops")}),
            (_asm("https://signal.me/#p/+1", "201", "555", "0142", "#extra"),
             {("phone_e164", "12015550142"), ("uri", "https://signal.me/#p/" + _US_E164_COMPACT)}),
            ("https://signal.me/#u/alice_ops%23extra",
             {("handle", "alice_ops"), ("uri", "https://signal.me/#u/alice_ops")}),
            (_asm("https://signal.me/#p/+1", "201", "555", "0142", "%23extra"),
             {("phone_e164", "12015550142"), ("uri", "https://signal.me/#p/" + _US_E164_COMPACT)}),
            ("https://signal.me/%23u/alice_ops#extra",
             {("handle", "alice_ops"), ("uri", "https://signal.me/#u/alice_ops")}),
            (_asm("https://signal.me/%23p/+1", "201", "555", "0142", "#extra"),
             {("phone_e164", "12015550142"), ("uri", "https://signal.me/#p/" + _US_E164_COMPACT)}),
            ("https://signal.me/%EF%BC%83u/alice_ops#extra",
             {("handle", "alice_ops"), ("uri", "https://signal.me/#u/alice_ops")}),
            ("https://signal.me/#u/alice_ops\uff03extra",
             {("handle", "alice_ops"), ("uri", "https://signal.me/#u/alice_ops")}),
            ("signal:#u/alice_ops#extra",
             {("handle", "alice_ops"), ("uri", "https://signal.me/#u/alice_ops")}),
            (_asm("signal:#p/+1", "201", "555", "0142", "#extra"),
             {("phone_e164", "12015550142"), ("uri", "https://signal.me/#p/" + _US_E164_COMPACT)}),
            ("signal:%23u/alice_ops#extra",
             {("handle", "alice_ops"), ("uri", "https://signal.me/#u/alice_ops")}),
            (_asm("signal:%23p/+1", "201", "555", "0142", "#extra"),
             {("phone_e164", "12015550142"), ("uri", "https://signal.me/#p/" + _US_E164_COMPACT)}),
        ]
        for sig_u, exp_keys in signal_sec_hash_cases:
            with self.subTest(sig_u=repr(sig_u)):
                ss, sl = tk.extract_uri_keys(sig_u)
                self.assertEqual(ss, frozenset())
                self.assertTrue(exp_keys <= sl, f"missing {exp_keys - sl} in {sl}")

    def test_p2_1_skype_live_canonicalization_and_strict_uri_minimality(self) -> None:
        # Clean canonical skype:live: emits strict & loose.
        clean_sk_s, clean_sk_l = tk.extract_uri_keys("skype:live:alice_ops")
        expected_live = frozenset({("uri", "skype:live:alice_ops"), ("handle", "alice_ops")})
        self.assertEqual(clean_sk_s, expected_live)
        self.assertEqual(clean_sk_l, expected_live)

        # All 5+ obfuscated skype:live: whitespace / %20 / '@' variants emit ONLY canonical
        # skype:live:alice_ops (never whitespace or '@' inside URI key!) and empty strict_keys.
        for dirty_live in (
            "skype:live:%20alice_ops",
            "skype:live:   @alice_ops",
            "skype:live:@alice_ops",
            "skype:live:%20%40alice_ops",
            "skype:live:alice_ops%20",
            "skype:live:  alice_ops  ",
        ):
            with self.subTest(dirty_live=repr(dirty_live)):
                ds, dl = tk.extract_uri_keys(dirty_live)
                self.assertEqual(ds, frozenset())
                self.assertEqual(dl, expected_live)
                for _, val in dl:
                    self.assertNotIn(" ", val)
                    self.assertNotIn("@", val)

        # Canonical default ports ARE admitted in strict_keys.
        for canon_port_uri, exp_key in (
            ("https://t.me:443/alice_ops", ("handle", "alice_ops")),
            ("http://t.me:80/alice_ops", ("handle", "alice_ops")),
            ("https://signal.me:443/#u/alice_ops", ("handle", "alice_ops")),
            (_asm("https://wa.me:443/+1", "201", "555", "0142"), ("phone_e164", "12015550142")),
        ):
            with self.subTest(canon_port_uri=canon_port_uri):
                cs, cl = tk.extract_uri_keys(canon_port_uri)
                self.assertIn(exp_key, cs)
                self.assertLessEqual(cs, cl)

        # Non-canonical ports, cross-scheme ports, zero-padded ports, signal://#...,
        # mailto:<...>, and www.wa.me / www.api.whatsapp.com / www.t.me / www.signal.me
        # MUST NEVER enter strict_keys while still populating loose_keys for W6-3.
        non_canonical_uris = [
            ("https://t.me:0/alice_ops", ("handle", "alice_ops")),
            ("https://t.me:0000000443/alice_ops", ("handle", "alice_ops")),
            ("http://t.me:0000000080/alice_ops", ("handle", "alice_ops")),
            ("https://t.me:65535/alice_ops", ("handle", "alice_ops")),
            ("http://t.me:443/alice_ops", ("handle", "alice_ops")),
            ("https://t.me:80/alice_ops", ("handle", "alice_ops")),
            (_asm("https://wa.me:0/+1", "201", "555", "0142"), ("phone_e164", "12015550142")),
            (_asm("https://wa.me:0000000443/+1", "201", "555", "0142"), ("phone_e164", "12015550142")),
            (_asm("https://api.whatsapp.com:8443/send?phone=+1", "201", "555", "0142"),
             ("phone_e164", "12015550142")),
            ("https://signal.me:65535/#u/alice_ops", ("handle", "alice_ops")),
            ("tg://resolve:443?domain=alice_ops", ("handle", "alice_ops")),
            ("signal://#u/alice_ops", ("handle", "alice_ops")),
            (_asm("signal://#p/+1", "201", "555", "0142"), ("phone_e164", "12015550142")),
            ("mailto:<alice@example.org>", ("email", "alice@example.org")),
            ("mailto:%3Calice@example.org%3E", ("email", "alice@example.org")),
            (_asm("https://www.wa.me/+1", "201", "555", "0142"), ("phone_e164", "12015550142")),
            (_asm("https://www.api.whatsapp.com/send?phone=+1", "201", "555", "0142"),
             ("phone_e164", "12015550142")),
            ("https://www.t.me/alice_ops", ("handle", "alice_ops")),
            ("https://www.telegram.me/alice_ops", ("handle", "alice_ops")),
            ("https://www.signal.me/#u/alice_ops", ("handle", "alice_ops")),
            ("signal://www.signal.me/#u/alice_ops", ("handle", "alice_ops")),
        ]
        for nc_uri, exp_key in non_canonical_uris:
            with self.subTest(nc_uri=nc_uri):
                ns, nl = tk.extract_uri_keys(nc_uri)
                self.assertEqual(ns, frozenset())
                self.assertIn(exp_key, nl)

    def test_p1_2_form_urlencoded_plus_spaces_and_p1_5_whatwg_backslashes(self) -> None:
        # [P1-2] application/x-www-form-urlencoded '+' spaces in URI query params -> loose_keys.
        form_plus_cases = [
            (_asm("https://api.whatsapp.com/send?phone=%2B1+", "201+", "555+", "0142"),
             ("phone_e164", "12015550142")),
            (_asm("whatsapp://send?phone=%2B1+", "201+", "555+", "0142"),
             ("phone_e164", "12015550142")),
            (_asm("viber://chat?number=%2B1+", "201+", "555+", "0142"),
             ("phone_e164", "12015550142")),
            (_asm("tg://resolve?phone=%2B1+", "201+", "555+", "0142"),
             ("phone_e164", "12015550142")),
            ("mailto:?to=+alice@example.org+", ("email", "alice@example.org")),
            ("tg://resolve?domain=+alice_ops+", ("handle", "alice_ops")),
        ]
        for raw_u, exp_key in form_plus_cases:
            with self.subTest(form_plus=raw_u):
                us, ul = tk.extract_uri_keys(raw_u)
                self.assertEqual(us, frozenset())
                self.assertIn(exp_key, ul)

        # Canonical ?phone=+12015550142 MUST remain strict untouched!
        canon_wa = _asm("https://api.whatsapp.com/send?phone=+1", "201", "555", "0142")
        cws, cwl = tk.extract_uri_keys(canon_wa)
        self.assertIn(("phone_e164", "12015550142"), cws)
        self.assertLessEqual(cws, cwl)

        # [P1-5] WHATWG backslash authority/path separators in http/https -> loose_keys only.
        backslash_cases = [
            ("https://t.me\\alice_ops", ("handle", "alice_ops")),
            ("https:\\\\t.me\\alice_ops", ("handle", "alice_ops")),
            ("https://t.me\\s\\alice_ops", ("handle", "alice_ops")),
            (_asm("https://wa.me\\+1", "201", "555", "0142"), ("phone_e164", "12015550142")),
            (_asm("https://api.whatsapp.com\\send?phone=+1", "201", "555", "0142"),
             ("phone_e164", "12015550142")),
            ("https://signal.me\\#u/alice_ops", ("handle", "alice_ops")),
            ("https://t.me%5Calice_ops", ("handle", "alice_ops")),
            ("https://t.me\uff3calice_ops", ("handle", "alice_ops")),
        ]
        for raw_bs, exp_key in backslash_cases:
            with self.subTest(raw_bs=repr(raw_bs)):
                bs, bl = tk.extract_uri_keys(raw_bs)
                self.assertEqual(bs, frozenset())
                self.assertIn(exp_key, bl)


class UuidAndHandleKeyTests(unittest.TestCase):
    def test_uuid_and_handle_r1_r2_and_p1_1_percent_witnesses(self) -> None:
        canon = "12345678-1234-4123-8123-1234567890ab"
        expected = frozenset({("uuid", canon)})
        for variant in (
            canon,
            canon.upper(),
            "{" + canon + "}",
            "urn:uuid:" + canon,
            canon.replace("-", ""),
            "reporter-of:" + canon,
            "reporter-of:" + canon.replace("-", ""),
        ):
            with self.subTest(variant=variant):
                s, l = tk.extract_uuid_keys(variant)
                self.assertEqual(s, expected)
                self.assertEqual(l, expected)

        for bad_uuid in (
            "not-a-uuid",
            "{{{12345678-1234-4123-8123-1234567890ab}",
            "{{12345678-1234-4123-8123-1234567890ab}}",
            "{12345678-1234-4123-8123-1234567890ab",
            "urn:uuid:urn:uuid:" + canon,
            "urn:uuid:{" + canon + "}",
            "1234urn:5678-1234-4123-8123-1234567890ab",
            "uuid:" + canon,
            "dead-beef-cafe-babe-0123-4567-89ab-cdef",
            "reporter-of:reporter-of:" + canon,
            "reporter-of:",
        ):
            with self.subTest(bad_uuid=bad_uuid):
                self.assertEqual(tk.extract_uuid_keys(bad_uuid), (frozenset(), frozenset()))

        # [P1-1] Unified per-round percent normalizer on UUIDs.
        for p1_uuid in (
            "12345678%\u03012d1234-4123-8123-1234567890ab",
            "12345678%2\uff441234-4123-8123-1234567890ab",
            "12345678%2\uff241234-4123-8123-1234567890ab",
            "12345678%\u0662d1234-4123-8123-1234567890ab",
            "12345678%EF%BC%852d1234-4123-8123-1234567890ab",
            "12345678%25%002d1234-4123-8123-1234567890ab",
            "12345678%25%CC%812d1234-4123-8123-1234567890ab",
            "12345678%25%E2%80%8B2d1234-4123-8123-1234567890ab",
        ):
            with self.subTest(p1_uuid=repr(p1_uuid)):
                us, ul = tk.extract_uuid_keys(p1_uuid)
                self.assertEqual(us, frozenset())
                self.assertEqual(ul, expected)

        h_s, h_l = tk.extract_handle_keys("@Alice_Ops")
        self.assertEqual(h_s, frozenset({("handle", "alice_ops")}))
        self.assertEqual(h_l, frozenset({("handle", "alice_ops")}))

        for raw_h, expected_h in (
            ("@\u0430lice_ops", "alice_ops"),
            ("@ali\u00dfe", "alisse"),
            ("@ali\u1e9ee", "alisse"),
            ("@\u03f2arol", "carol"),
            ("@\n\talice_ops", "alice_ops"),
            ("@\u2028alice_ops", "alice_ops"),
            ("@ alice_ops", "alice_ops"),
            ("%\u030140alice_ops", "alice_ops"),
            ("%4\u03010alice_ops", "alice_ops"),
            ("%\uff14\uff10alice_ops", "alice_ops"),
            ("%\u0664\u0660alice_ops", "alice_ops"),
            ("\u066a40alice_ops", "alice_ops"),
            ("%EF%BC%8540alice_ops", "alice_ops"),
            ("%EF%B9%AA40alice_ops", "alice_ops"),
            ("%25%E2%80%8B40alice_ops", "alice_ops"),
            ("%25%0040alice_ops", "alice_ops"),
            ("%25%CC%8140alice_ops", "alice_ops"),
            ("@%\u030161lice_ops", "alice_ops"),
        ):
            with self.subTest(raw_h=repr(raw_h)):
                hs, hl = tk.extract_handle_keys(raw_h)
                self.assertEqual(hs, frozenset())
                self.assertEqual(hl, frozenset({("handle", expected_h)}))

        for rep_ws in ("reporter-of:\n\t" + canon, "reporter-of:   " + canon):
            with self.subTest(rep_ws=repr(rep_ws)):
                rep_s, rep_l = tk.extract_uuid_keys(rep_ws)
                self.assertEqual(rep_s, frozenset())
                self.assertEqual(rep_l, expected)

        self.assertEqual(tk.extract_handle_keys("alice_ops"), (frozenset(), frozenset()))
        self.assertEqual(tk.extract_handle_keys("alice@example.org"), (frozenset(), frozenset()))


class W63PrecedenceFuzzAndScalingTests(unittest.TestCase):
    def test_w63_bidirectional_precedence_across_all_identity_kinds(self) -> None:
        # Bare 10-digit own MUST NOT allowlist 1-(201) or +1 201.
        self.assertTrue(_w63_is_allowed([_US_NAT10], [], _US_NAT10))
        self.assertFalse(_w63_is_allowed([_US_NAT10], [], _US_NAT11_DASH))
        self.assertFalse(_w63_is_allowed([_US_NAT10], [], _US_E164))

        # Implicated always wins over own (W6-3), even across NANP/IDD/trunk/percent/obfuscated forms.
        self.assertFalse(_w63_is_allowed([_US_NAT10], [_US_E164], _US_NAT10))
        self.assertFalse(_w63_is_allowed([_DE_IDD00_TRUNK], [_DE_E164], _DE_IDD00_TRUNK))
        self.assertFalse(_w63_is_allowed([_DE_E164], [_DE_IDD00_TRUNK], _DE_E164))
        self.assertFalse(_w63_is_allowed(["https://t.me/alice_ops", "@alice_ops"],
                                         ["https://t.me/%2561lice_ops"], "https://t.me/alice_ops"))
        self.assertFalse(_w63_is_allowed(["https://t.me/alice_ops"], [], "https://t.me/%2561lice_ops"))
        self.assertFalse(_w63_is_allowed(["skype:alice_ops", "@alice_ops"],
                                         ["skype:%2561lice_ops"], "@alice_ops"))
        self.assertFalse(_w63_is_allowed(["alice@example.org"],
                                         ["alice [at] [ example ] [dot] [ org ]"], "alice@example.org"))
        self.assertFalse(_w63_is_allowed(["alice@example.org"],
                                         ["alice%25%CC%8140example.org"], "alice@example.org"))
        self.assertFalse(_w63_is_allowed(["https://signal.me/#u/alice_ops"],
                                         ["https://signal.me/%23u/alice_ops#extra"],
                                         "https://signal.me/#u/alice_ops"))

    def test_fuzz_5000_cases_strict_subset_loose_and_valid_key_entries(self) -> None:
        rng = random.Random(20261214)
        tokens = [
            "alice", "bob", "example", "org", "edu", "t.me", "wa.me", "signal.me",
            "api.whatsapp.com", "www.", "https://", "http://", "mailto:", "tel:", "sms:",
            "skype:", "live:", "tg://resolve?", "viber://chat?", "signal:", "whatsapp://send?",
            "@", "\uff20", "\ufe6b", ".", "\u3002", "#", "\uff03", "\ufe5f", "\u266f",
            "?", "&", "=", ";", ",", "/", ":", ":443", ":80", ":0", ":0000000443", ":65535",
            "%", "\uff05", "\ufe6a", "\u066a", "%23", "%25", "%40", "%3F", "%26", "%20",
            "%EF%BC%85", "%EF%BC%83", "%CC%81", "%00", "%E2%80%8B",
            "\u0301", "\u200b", "\x00", "\u00b4", "\uff14", "\u0664", "\uff21", "\uff44",
            " ", '"', "'", "<", ">", "[", "]", "(", ")", "at", "dot", "+", "-", "(0)",
            "1", "201", "555", "0142", "00", "49", "xn--", "zzzzzz", "apple-00a",
            "\u0392\u038c\u039b\u039f\u03a3", "\u03b2\u03cc\u03bb\u03bf\u03c2", "\u03b5\u03bb",
            "\u041f\u0420\u0418\u041c\u0415\u0420", "\u0440\u0444", "u/", "p/", "domain=",
            "phone=", "number=", "to=", "reporter-of:", "urn:uuid:", "12345678",
        ]
        for idx in range(5000):
            k = rng.randint(1, 10)
            sample = "".join(rng.choices(tokens, k=k))
            pair = tk.extract_identity_keys(sample)
            s_keys, l_keys = pair
            self.assertLessEqual(s_keys, l_keys, f"fuzz #{idx}: strict not <= loose for {sample!r}")
            # Validates exact types, non-empty stripped values, zero control/invisible chars, strict <= loose.
            tk.IdentityKeySet.from_key_pairs([pair])

    def test_redos_linear_scaling_4x200kb(self) -> None:
        # Four distinct 200 KB adversarial payloads targeting percent-sep chains,
        # hash confusables, obfuscated email brackets, and URI query delimiters.
        payloads = [
            ("%" + "\u0301" * 16 + "4" + "\u0301" * 16 + "0") * 4000,
            ("https://api.whatsapp.com/send?a=" + ("\uff03" + "x" * 15) * 11000),
            ("a " + "[dot] " * 33000 + "example.org"),
            ("tg://resolve?" + ("foo=1%25%CC%8123&" * 12500) + "domain=alice_ops"),
        ]
        # Four times the text may run at most five times the lines of Python (measured: 4.1 at most). A second look at
        # the rest of the text from every hundredth character is red here.
        for n, p in enumerate(payloads):
            with self.subTest(payload=n):
                with work_count.lines(_LINES_PER_CHAR * 5_000) as short:
                    tk.extract_identity_keys(p[:5_000])
                with work_count.lines(5 * short.count + 1_000):
                    tk.extract_identity_keys(p[:20_000])
        # Ensure each payload is ~200 KB (within MAX_TEXT_BYTES).
        payloads = [p[:200_000] for p in payloads]
        def read_all():
            for p in payloads:
                s_keys, l_keys = tk.extract_identity_keys(p)
                self.assertLessEqual(s_keys, l_keys)

        _within_cpu(self, "4x200KB ReDoS pass", 3.0, read_all)

    def test_p1_1_tel_phone_context_quadratic_dos_guard(self) -> None:
        # [P1-1] Adversarial tel: ;phone-context= payload MUST stay strictly linear O(N): the number is not parsed
        # again for a context already seen, nor for any context when it is too long to be one. The CPU limits stand
        # beside the counts: a context that looks through all earlier ones parses nothing.
        number = _asm("tel:", "201", "555", "0142")
        for repeats in (50, 5000):
            with self.subTest(repeats=repeats):
                (strict, loose), parses, characters = _uri_work(number + ";phone-context=+1" * repeats)
                self.assertEqual(strict, frozenset())
                self.assertIn(("phone_e164", "12015550142"), loose)
                self.assertLessEqual(parses, 2, "a repeated context parsed the number again")
                raw = number + ";phone-context=+1" * repeats
                _within_cpu(self, f"a tel number with one context {repeats} times", 0.1, lambda: tk.extract_uri_keys(raw))
        # Each different context is parsed once. 30,000 of them, because there linear and quadratic work lie far apart
        # (measured: 0.19 to 0.27 s, and 8.0 s with a look through all earlier ones at each).
        different = number + "".join(f";phone-context=+{n}" for n in range(30_000))
        (strict, _), parses, _ = _uri_work(different)
        self.assertEqual(strict, frozenset())
        self.assertLessEqual(parses, 30_001)
        _within_cpu(self, "a tel number with 30000 different contexts", 1.4, lambda: tk.extract_uri_keys(different))
        for label, contexts in (
            ("one context", ";phone-context=+1" * 5000),
            ("5000 contexts", "".join(f";phone-context=+{n}" for n in range(5000))),
        ):
            with self.subTest(long_number=label):
                raw = "tel:" + "\uff11" * 30_000 + contexts
                (strict, _), parses, characters = _uri_work(raw)
                self.assertEqual(strict, frozenset())
                self.assertEqual(parses, _uri_work("tel:" + "\uff11" * 30_000)[1],
                                 "a number too long to be one was parsed again with a context")
                self.assertLessEqual(characters, 8 * len(raw))
                _within_cpu(self, f"a tel number too long, with {label}", 0.1, lambda: tk.extract_uri_keys(raw))


class SideKickRound1RegressionTests(unittest.TestCase):
    """Witnesses for all 8 Side-Kick Round 1 findings (6 [P1] + 2 [P2])."""

    def test_f1_reserved_default_ignorable_code_point_parity(self) -> None:
        reserved_samples = [
            ("\u2065", "%E2%81%A5"),
            ("\ufff0", "%EF%BF%B0"),
            ("\ufff8", "%EF%BF%B8"),
            ("\U000e0000", "%F3%A0%80%80"),
            ("\U000e0002", "%F3%A0%80%82"),
            ("\U000e001f", "%F3%A0%80%9F"),
            ("\U000e0080", "%F3%A0%82%80"),
            ("\U000e00ff", "%F3%A0%83%BF"),
            ("\U000e01f0", "%F3%A0%87%B0"),
            ("\U000e0fff", "%F3%A0%BF%BF"),
        ]
        # Verify exact count (3,769) of reserved Default_Ignorable_Code_Point scalars.
        reserved_count = sum(
            1
            for cp in range(0x110000)
            if not (0xD800 <= cp <= 0xDFFF)
            and tk._is_default_ignorable_reserved(cp)
        )
        self.assertEqual(reserved_count, 3769)

        for raw_ch, pct_ch in reserved_samples:
            with self.subTest(cp=f"U+{ord(raw_ch):04X}"):
                # 1. IdentityKeySet rejects raw reserved scalars directly.
                with self.assertRaises(ValueError):
                    tk.IdentityKeySet(
                        strict_keys=frozenset(),
                        loose_keys=frozenset({("email", f"alice{raw_ch}@example.org")}),
                    )

                # 2. Quoted email (raw & %XX) strips reserved scalar and produces valid IdentityKeySet.
                for em in (
                    f'"alice{raw_ch}"@example.org',
                    f"alice{raw_ch}@example.org",
                    f"alice{pct_ch}@example.org",
                ):
                    es, el = tk.extract_email_keys(em)
                    self.assertEqual(es, frozenset())
                    self.assertIn(("email", "alice@example.org"), el)
                    tk.IdentityKeySet.from_key_pairs([(es, el)])

                # 3. Phone (raw & %XX).
                for ph in (
                    _asm("+1", raw_ch, "201", "555", "0142"),
                    _asm("+1", pct_ch, "201", "555", "0142"),
                ):
                    ps, pl = tk.parse_phone_keys(ph)
                    self.assertEqual(ps, frozenset())
                    self.assertIn(("phone_e164", "12015550142"), pl)

                # 4. URI (raw & %XX).
                for u in (
                    f"https://t.me/ali{raw_ch}ce_ops",
                    f"https://t.me/ali{pct_ch}ce_ops",
                ):
                    us, ul = tk.extract_uri_keys(u)
                    self.assertEqual(us, frozenset())
                    self.assertIn(("handle", "alice_ops"), ul)

                # 5. UUID (raw & %XX).
                for uid in (
                    f"00000000{raw_ch}-0000-4000-8000-000000000042",
                    f"00000000{pct_ch}-0000-4000-8000-000000000042",
                ):
                    ids, idl = tk.extract_uuid_keys(uid)
                    self.assertEqual(ids, frozenset())
                    self.assertIn(("uuid", "00000000-0000-4000-8000-000000000042"), idl)

                # 6. Handle (raw & %XX).
                for h in (f"@ali{raw_ch}ce_ops", f"@ali{pct_ch}ce_ops"):
                    hs, hl = tk.extract_handle_keys(h)
                    self.assertEqual(hs, frozenset())
                    self.assertIn(("handle", "alice_ops"), hl)

    def test_f2_combining_and_halfwidth_marks_around_uri_delimiters(self) -> None:
        tg_expected = frozenset({
            ("uri", "https://t.me/alice_ops"),
            ("handle", "alice_ops"),
        })
        for raw_u in (
            "https:/\u0301/t.me/alice_ops",
            "https:/%CC%81/t.me/alice_ops",
            "https%3A%2F%CC%81%2Ft.me%2Falice_ops",
            "https:\u200b\u0301//t.me/alice_ops",
            "https:\x00\u0301//t.me/alice_ops",
            "https:\uff9e//t.me/alice_ops",
            "https:\\\u0301\\t.me\\alice_ops",
        ):
            with self.subTest(raw_u=repr(raw_u)):
                us, ul = tk.extract_uri_keys(raw_u)
                self.assertEqual(us, frozenset())
                self.assertEqual(ul, tg_expected)

        wa_s, wa_l = tk.extract_uri_keys(_asm("https:/\u0301/wa.me/+1-", "201-", "555-", "0142"))
        self.assertEqual(wa_s, frozenset())
        self.assertIn(("phone_e164", "12015550142"), wa_l)
        self.assertIn(("uri", "https://wa.me/12015550142"), wa_l)

        tel_s, tel_l = tk.extract_uri_keys(_asm("tel:/\u0301/+1-", "201-", "555-", "0142"))
        self.assertEqual(tel_s, frozenset())
        self.assertIn(("phone_e164", "12015550142"), tel_l)
        self.assertIn(("uri", "tel:+12015550142"), tel_l)

        sk_s, sk_l = tk.extract_uri_keys("skype:/\u0301/alice_ops")
        self.assertEqual(sk_s, frozenset())
        self.assertEqual(sk_l, frozenset({("uri", "skype:alice_ops"), ("handle", "alice_ops")}))

        for mailto_raw in (
            "mailto:/\u0301/alice@example.org",
            "mailto:/%CC%81/alice@example.org",
        ):
            with self.subTest(mailto_raw=repr(mailto_raw)):
                ms, ml = tk.extract_uri_keys(mailto_raw)
                self.assertEqual(ms, frozenset())
                self.assertIn(("email", "alice@example.org"), ml)
                self.assertIn(("uri", "mailto:alice@example.org"), ml)
                self.assertNotIn(("email", "//alice@example.org"), ml)
                self.assertNotIn(("uri", "mailto://alice@example.org"), ml)

        # Positive control: NFD IDN host label combining mark is preserved.
        nfd_s, nfd_l = tk.extract_uri_keys("mailto:alice@mu\u0308nchen.example.org")
        self.assertEqual(nfd_s, frozenset())
        self.assertIn(("email", "alice@xn--mnchen-3ya.example.org"), nfd_l)

    def test_f3_whatwg_url_ascii_tab_lf_cr(self) -> None:
        cases = [
            ("ht\ntps://t.me/alice_ops", {("uri", "https://t.me/alice_ops"), ("handle", "alice_ops")}),
            ("ht\ttps://t.me/alice_ops", {("uri", "https://t.me/alice_ops"), ("handle", "alice_ops")}),
            ("ht\rtps://t.me/alice_ops", {("uri", "https://t.me/alice_ops"), ("handle", "alice_ops")}),
            ("ht%0Atps://t.me/alice_ops", {("uri", "https://t.me/alice_ops"), ("handle", "alice_ops")}),
            ("mail\nto:alice@example.org", {("email", "alice@example.org"), ("uri", "mailto:alice@example.org")}),
            ("mailto:ali\nce@example.org", {("email", "alice@example.org"), ("uri", "mailto:alice@example.org")}),
            ("skype:ali\nce_ops", {("uri", "skype:alice_ops"), ("handle", "alice_ops")}),
            (_asm("te\nl:+1-", "201-", "555-", "0142"),
             {("phone_e164", "12015550142"), ("uri", "tel:+12015550142")}),
            (_asm("sm\ns:+1-", "201-", "555-", "0142"),
             {("phone_e164", "12015550142"), ("uri", "sms:+12015550142")}),
        ]
        for raw_u, expected_subset in cases:
            with self.subTest(raw_u=repr(raw_u)):
                us, ul = tk.extract_uri_keys(raw_u)
                self.assertEqual(us, frozenset())
                self.assertTrue(expected_subset <= ul, f"missing {expected_subset - ul}")

    def test_f4_quote_aware_mailto_comma_and_semicolon_splitting(self) -> None:
        cases = [
            ('mailto:"alice,smith"@example.org', "alice,smith@example.org", True),
            ("mailto:%22alice%2Csmith%22@example.org", "alice,smith@example.org", False),
            ('mailto:"alice;smith"@example.org', "alice;smith@example.org", True),
            ("mailto:%22alice%3Bsmith%22@example.org", "alice;smith@example.org", False),
        ]
        for raw_u, expected_email, expect_strict in cases:
            with self.subTest(raw_u=raw_u):
                ms, ml = tk.extract_uri_keys(raw_u)
                self.assertIn(("email", expected_email), ml)
                self.assertIn(("uri", f"mailto:{expected_email}"), ml)
                self.assertNotIn(("email", "smith@example.org"), ml)
                self.assertNotIn(("uri", "mailto:smith@example.org"), ml)
                if expect_strict:
                    self.assertIn(("email", expected_email), ms)
                else:
                    self.assertEqual(ms, frozenset())

        # Escaped quote inside quoted comma + multi-recipient unquoted comma.
        esc_s, esc_l = tk.extract_uri_keys('mailto:"alice\\"x,smith"@example.org')
        self.assertEqual(esc_s, frozenset())
        self.assertIn(("email", 'alice"x,smith@example.org'), esc_l)
        self.assertNotIn(("email", "smith@example.org"), esc_l)

        multi_s, multi_l = tk.extract_uri_keys('mailto:"alice,smith"@example.org,bob@example.org')
        self.assertEqual(multi_s, frozenset())
        self.assertIn(("email", "alice,smith@example.org"), multi_l)
        self.assertIn(("email", "bob@example.org"), multi_l)
        self.assertNotIn(("email", "smith@example.org"), multi_l)

    def test_f5_email_fast_path_2_loose_fallback_union(self) -> None:
        dot_s, dot_l = tk.extract_email_keys("alice{dot}smith@example.org")
        self.assertEqual(dot_s, frozenset({("email", "alice{dot}smith@example.org")}))
        self.assertIn(("email", "alice{dot}smith@example.org"), dot_l)
        self.assertIn(("email", "alice.smith@example.org"), dot_l)

        sq_s, sq_l = tk.extract_email_keys("'alice'@example.org")
        self.assertEqual(sq_s, frozenset({("email", "'alice'@example.org")}))
        self.assertIn(("email", "alice@example.org"), sq_l)

        csq_s, csq_l = tk.extract_email_keys("\u2018alice\u2019@example.org")
        self.assertEqual(csq_s, frozenset())
        self.assertIn(("email", "alice@example.org"), csq_l)

        # Mid-word apostrophe remains untouched.
        ap_s, ap_l = tk.extract_email_keys("o'connor@example.org")
        self.assertEqual(ap_s, frozenset({("email", "o'connor@example.org")}))
        self.assertEqual(ap_l, frozenset({("email", "o'connor@example.org")}))

    def test_f6_separated_00_idd_and_nanp_011_idd(self) -> None:
        sep_00_cases = [
            _asm("0-0-1-", "201-", "555-", "0142"),
            _asm("(00) 1 ", "201 ", "555 ", "0142"),
        ]
        for raw_p in sep_00_cases:
            with self.subTest(raw_p=raw_p):
                ps, pl = tk.parse_phone_keys(raw_p)
                self.assertEqual(ps, frozenset())
                self.assertIn(("phone_e164", "12015550142"), pl)

        nanp_011_cases = [
            (_asm("011 49 ", "170 ", "5550 ", "0142"), "4917055500142"),
            (_asm("011-44-", "20-", "5550-", "0142"), "442055500142"),
        ]
        for raw_p, expected_e164 in nanp_011_cases:
            with self.subTest(raw_p=raw_p):
                ps, pl = tk.parse_phone_keys(raw_p)
                self.assertNotIn(("phone_e164", expected_e164), ps)
                self.assertIn(("phone_e164", expected_e164), pl)

        # Invalid 011 tail starting with 0 must not emit phone_e164.
        _, bad_011_l = tk.parse_phone_keys(_asm("011-0-", "201-", "555-", "0142"))
        self.assertFalse(any(k == "phone_e164" and v.startswith("0") for k, v in bad_011_l))

    def test_f7_whole_label_homoglyphs_and_casefold_divergent_idna_strict_rejection(self) -> None:
        homoglyph_labels = [
            "\u0412\u041d\u041a\u041c\u0422",          # ВНКМТ
            "\u0392\u0396\u0397\u039c\u039d\u03a5",    # ΒΖΗΜΝΥ
            "\u0412",                                  # В
            "\u039c",                                  # Μ
            "\u03c2",                                  # ς
            "\u03f2",                                  # ϲ
            "\u1c82",                                  # ᲂ
            "\u1c83",                                  # ᲃ
            "\u0430\u03c2\u0435",                      # аςе
            "\u0430\u1c83\u0435",                      # аᲃе
        ]
        for lbl in homoglyph_labels:
            u_email = f"alice@{lbl}.example.org"
            with self.subTest(u_email=repr(u_email)):
                us, ul = tk.extract_email_keys(u_email)
                self.assertEqual(us, frozenset())
                self.assertTrue(ul)
                tk.IdentityKeySet.from_key_pairs([(us, ul)])
            # Symmetric A-label rejection for lowercase-only confusable/casefold-divergent labels.
            if lbl == lbl.lower():
                a_lbl = "xn--" + lbl.encode("punycode").decode("ascii").lower()
                a_email = f"alice@{a_lbl}.example.org"
                with self.subTest(a_email=a_email):
                    as_, al = tk.extract_email_keys(a_email)
                    self.assertEqual(as_, frozenset())
                    self.assertTrue(al)
                    tk.IdentityKeySet.from_key_pairs([(as_, al)])

    def test_f8_coverage_and_strict_key_minimality(self) -> None:
        # 1. callto: loose extraction.
        ct_s, ct_l = tk.extract_uri_keys(_asm("callto:+1-", "201-", "555-", "0142"))
        self.assertEqual(ct_s, frozenset())
        self.assertIn(("phone_e164", "12015550142"), ct_l)
        self.assertIn(("uri", "callto:+12015550142"), ct_l)

        # 2. web.whatsapp.com loose extraction.
        ww_s, ww_l = tk.extract_uri_keys(_asm("https://web.whatsapp.com/send?phone=+1-", "201-", "555-", "0142"))
        self.assertEqual(ww_s, frozenset())
        self.assertIn(("phone_e164", "12015550142"), ww_l)
        self.assertIn(("uri", "https://wa.me/12015550142"), ww_l)

        # 3. RFC 5322 display-name loose extraction.
        for disp in ("Alice Smith <alice@example.org>", '"Alice Smith" <alice@example.org>'):
            with self.subTest(disp=disp):
                ds, dl = tk.extract_email_keys(disp)
                self.assertEqual(ds, frozenset())
                self.assertEqual(dl, frozenset({("email", "alice@example.org")}))

        # 4. mailto:alice@münchen.example.org aligns strict email key with extract_email_keys.
        em_s, _ = tk.extract_email_keys("alice@m\u00fcnchen.example.org")
        mt_s, mt_l = tk.extract_uri_keys("mailto:alice@m\u00fcnchen.example.org")
        self.assertEqual(em_s, frozenset({("email", "alice@xn--mnchen-3ya.example.org")}))
        self.assertEqual(
            mt_s,
            frozenset({
                ("email", "alice@xn--mnchen-3ya.example.org"),
                ("uri", "mailto:alice@xn--mnchen-3ya.example.org"),
            }),
        )
        self.assertLessEqual(mt_s, mt_l)

        # 5. tel:001-... must NOT emit strict keys (RFC 3966 requires '+' for global numbers).
        t00_s, t00_l = tk.extract_uri_keys(_asm("tel:001-", "201-", "555-", "0142"))
        self.assertEqual(t00_s, frozenset())
        self.assertIn(("phone_e164", "12015550142"), t00_l)

        # 6. tg://user?id= capped at 20 decimal digits (uint64 max).
        self.assertEqual(tk.extract_uri_keys("tg://user?id=" + ("9" * 21)), (frozenset(), frozenset()))
        self.assertEqual(tk.extract_uri_keys("tg://user?id=" + ("9" * 500)), (frozenset(), frozenset()))
        tg20_s, tg20_l = tk.extract_uri_keys("tg://user?id=18446744073709551615")
        self.assertEqual(tg20_s, frozenset({("uri", "tg:id:18446744073709551615")}))
        self.assertEqual(tg20_l, tg20_s)

        # 7. ISO dates must NOT emit strict phone_nat.
        for iso_d in ("2026-12-14", "2026/12/14", "2026.12.14"):
            with self.subTest(iso_d=iso_d):
                iso_s, _ = tk.parse_phone_keys(iso_d)
                self.assertEqual(iso_s, frozenset())

        # 8. IPv4 dotted-quad masks/addresses must NOT emit strict phone keys
        # (while preserving loose recall for 10/11-digit dotted phones, see SideKickRound2RegressionTests).
        for ip in ("255.255.255.0", "192.0.2.1"):
            with self.subTest(ip=ip):
                ip_s, _ = tk.parse_phone_keys(ip)
                self.assertEqual(ip_s, frozenset())

    def test_r2_local_attacker_mailto_strict_and_quote_splitting(self) -> None:
        # [P1]-1: obfuscated mailto: forms MUST NOT enter strict_keys.
        obf_mailto_cases = [
            ("mailto:\u0301alice@example.org", "alice@example.org"),
            ("mailto:\uff9ealice@example.org", "alice@example.org"),
            ("mailto:ali\u00b4ce@example.org", "alice@example.org"),
            ("mailto:alice@exam\u00b4ple.org", "alice@example.org"),
            ('mailto:"alice,\u0301smith"@example.org', "alice,smith@example.org"),
        ]
        for raw_u, expected_email in obf_mailto_cases:
            with self.subTest(raw_u=repr(raw_u)):
                ms, ml = tk.extract_uri_keys(raw_u)
                self.assertEqual(ms, frozenset())
                self.assertIn(("email", expected_email), ml)
                self.assertIn(("uri", f"mailto:{expected_email}"), ml)

        # Clean IDN mailto: strict parity remains preserved.
        idn_s, idn_l = tk.extract_uri_keys("mailto:alice@m\u00fcnchen.example.org")
        self.assertEqual(
            idn_s,
            frozenset({
                ("email", "alice@xn--mnchen-3ya.example.org"),
                ("uri", "mailto:alice@xn--mnchen-3ya.example.org"),
            }),
        )
        self.assertLessEqual(idn_s, idn_l)

        # [P2]-1: curly/fullwidth quote confusables & unclosed quote fallback in mailto:.
        for q_uri in (
            "mailto:\u201calice,smith\u201d@example.org",
            "mailto:\uff02alice,smith\uff02@example.org",
            "mailto:\u201calice;smith\u201d@example.org",
        ):
            with self.subTest(q_uri=repr(q_uri)):
                qs, ql = tk.extract_uri_keys(q_uri)
                self.assertEqual(qs, frozenset())
                expected_sep = "," if "," in q_uri else ";"
                self.assertIn(("email", f"alice{expected_sep}smith@example.org"), ql)
                self.assertNotIn(("email", "smith@example.org"), ql)

        unclosed_s, unclosed_l = tk.extract_uri_keys('mailto:alice@example.org,"junk,bob@example.org')
        self.assertEqual(unclosed_s, frozenset())
        self.assertIn(("email", "alice@example.org"), unclosed_l)
        self.assertIn(("email", "bob@example.org"), unclosed_l)


class SideKickRound2RegressionTests(unittest.TestCase):
    """Witnesses for all 4 Side-Kick Round 2 [P1] findings."""

    def test_p1_1_ipv4_quad_preserves_loose_phone_recall_while_demoting_strict(self) -> None:
        dotted_11 = _asm("120.", "155.", "50.", "142")
        exp_11 = _asm("120", "155", "50", "142")
        s11, l11 = tk.parse_phone_keys(dotted_11)
        self.assertEqual(s11, frozenset())
        self.assertIn(("phone_nat", exp_11), l11)
        self.assertIn(("phone_e164", exp_11), l11)

        dotted_10 = _asm("201.", "55.", "101.", "42")
        exp_10 = _asm("201", "55", "101", "42")
        s10, l10 = tk.parse_phone_keys(dotted_10)
        self.assertEqual(s10, frozenset())
        self.assertIn(("phone_nat", exp_10), l10)
        self.assertIn(("phone_e164", "1" + exp_10), l10)

        # W6-3 Floor-2 recall: dotted-quad phone still blocks standard formatted candidate.
        self.assertFalse(_w63_is_allowed([_US_E164], [dotted_11], _US_E164))

    def test_p1_2_mailto_quote_aware_query_and_fragment_splitting(self) -> None:
        q_s, q_l = tk.extract_uri_keys('mailto:"a?b"@example.org')
        self.assertIn(("email", "a?b@example.org"), q_l)
        self.assertIn(("uri", "mailto:a?b@example.org"), q_l)
        self.assertLessEqual(q_s, q_l)

        h_s, h_l = tk.extract_uri_keys('mailto:"a#b"@example.org')
        self.assertIn(("email", "a#b@example.org"), h_l)
        self.assertIn(("uri", "mailto:a#b@example.org"), h_l)
        self.assertLessEqual(h_s, h_l)

        both_s, both_l = tk.extract_uri_keys('mailto:"a?b"@example.org,bob@example.org')
        self.assertEqual(both_s, frozenset())
        self.assertIn(("email", "a?b@example.org"), both_l)
        self.assertIn(("uri", "mailto:a?b@example.org"), both_l)
        self.assertIn(("email", "bob@example.org"), both_l)
        self.assertIn(("uri", "mailto:bob@example.org"), both_l)

        # Quoted '?' inside local-part alongside real unquoted '?to=' query recipient.
        qt_s, qt_l = tk.extract_uri_keys('mailto:"a?b"@example.org?to=bob@example.org')
        self.assertEqual(qt_s, frozenset())
        self.assertIn(("email", "a?b@example.org"), qt_l)
        self.assertIn(("email", "bob@example.org"), qt_l)

    def test_p1_3_rfc5322_quoted_angle_cfws_comments_and_mailto_angle_addr(self) -> None:
        expected = frozenset({("email", "alice@example.edu")})
        rfc5322_cases = [
            '"a < b" <alice@example.edu>',
            '"a > b" <alice@example.edu>',
            "alice@example.edu (work)",
            "(work) alice@example.edu",
            "Alice <alice@example.edu> (work)",
            "Alice <mailto:alice@example.edu>",
            "<mailto:alice@example.edu>",
            "Alice (outer (inner)) <alice@example.edu>",
            r"Alice (outer (inner \) still)) <alice@example.edu> (tail)",
            "(a (b)) alice@example.edu (c (d))",
        ]
        for raw_em in rfc5322_cases:
            with self.subTest(raw_em=raw_em):
                es, el = tk.extract_email_keys(raw_em)
                self.assertEqual(es, frozenset())
                self.assertEqual(el, expected)

        # Unclosed CFWS fails safe without raising or hanging.
        uc_s, uc_l = tk.extract_email_keys("alice@example.edu (unclosed")
        self.assertEqual(uc_s, frozenset())
        tk.IdentityKeySet.from_key_pairs([(uc_s, uc_l)])

        # Linear-time DoS witness for nested CFWS and large quoted mailto: payloads. Lines of Python run for each
        # character, which no busy machine changes, and for each text a CPU limit of its own (measured: 1 ms at most
        # for the comments of an address, 0.04 to 0.07 s for a million brackets, 7 to 14 ms for 5,000 quoted marks, 0.26 to
        # 0.32 s for 160,000). A million brackets, because one search through the rest of the text for each then takes 10 s.
        dos_cfws = "(" * 200 + "a" + ")" * 200 + " alice@example.edu"
        dos_unclosed_cfws = "alice@example.edu " + "(" * 480
        with work_count.lines(_LINES_PER_CHAR * len(dos_cfws) + 1000):
            cs, cl = tk.extract_email_keys(dos_cfws)
        self.assertEqual(cs, frozenset())
        self.assertEqual(cl, expected)
        with work_count.lines(_LINES_PER_CHAR * len(dos_unclosed_cfws) + 1000):
            tk.extract_email_keys(dos_unclosed_cfws)
        _within_cpu(self, "200 nested comments", 0.01, lambda: tk.extract_email_keys(dos_cfws))
        _within_cpu(self, "480 comments never closed", 0.01, lambda: tk.extract_email_keys(dos_unclosed_cfws))
        # Longer text than an address can be is refused before its comments are read, so their own loop is asked here.
        self.assertEqual(_within_cpu(self, "300 nested comments", 0.01, lambda: tk.extract_email_keys(
            "(" * 300 + "a" + ")" * 300 + " alice@example.edu")), (frozenset(), frozenset()))
        for what, comments, hundredfold in (
            ("5000 nested comments", "(" * 5000 + "a" + ")" * 5000, "(" * 500_000 + "a" + ")" * 500_000),
            ("10000 comments never closed", "alice " + "(" * 10_000, "alice " + "(" * 1_000_000),
        ):
            with work_count.lines(_LINES_PER_CHAR * len(comments) + 1000):
                tk._strip_rfc5322_comments(comments)
            _within_cpu(self, f"the comment stripper on 100 times {what}", 0.4,
                        lambda: tk._strip_rfc5322_comments(hundredfold))
        dos_quoted_mailto = 'mailto:"' + ("a?b#c," * 5000) + '"@example.org,bob@example.org'
        with work_count.lines(_LINES_PER_CHAR * len(dos_quoted_mailto) + 1000):
            ms, ml = tk.extract_uri_keys(dos_quoted_mailto)
        self.assertEqual(ms, frozenset())
        self.assertIn(("email", "bob@example.org"), ml)
        _within_cpu(self, "a quoted mailto of 5000 marks", 0.1, lambda: tk.extract_uri_keys(dos_quoted_mailto))
        _within_cpu(self, "a quoted mailto of 160000 marks", 1.6, lambda: tk.extract_uri_keys(
            'mailto:"' + ("a?b#d," * 160_000) + '"@example.org,bob@example.org'))

    def test_p1_4_mixed_script_non_ascii_idna_demoted_from_strict(self) -> None:
        # Cyrillic 'а' + Latin 'é' and Cyrillic 'п' + Greek 'α' MUST NOT enter strict_keys.
        for mixed in (
            "alice@\u0430\u00e9.example.edu",   # аé (Cyrillic + Latin)
            "alice@\u043f\u03b1.example.edu",   # пα (Cyrillic + Greek)
        ):
            with self.subTest(mixed=repr(mixed)):
                ms, ml = tk.extract_email_keys(mixed)
                self.assertEqual(ms, frozenset())
                self.assertTrue(ml)
                tk.IdentityKeySet.from_key_pairs([(ms, ml)])
            # Symmetric A-label rejection as well.
            lbl = mixed.split("@", 1)[1].split(".", 1)[0]
            a_mixed = "alice@xn--" + lbl.encode("punycode").decode("ascii").lower() + ".example.edu"
            with self.subTest(a_mixed=a_mixed):
                as_, al = tk.extract_email_keys(a_mixed)
                self.assertEqual(as_, frozenset())
                self.assertTrue(al)
                tk.IdentityKeySet.from_key_pairs([(as_, al)])

        # Positive control: pure-Latin accented label stays in strict_keys.
        de_s, de_l = tk.extract_email_keys("alice@m\u00fcnchen.example.org")
        self.assertEqual(de_s, frozenset({("email", "alice@xn--mnchen-3ya.example.org")}))
        self.assertLessEqual(de_s, de_l)


if __name__ == "__main__":
    unittest.main()
