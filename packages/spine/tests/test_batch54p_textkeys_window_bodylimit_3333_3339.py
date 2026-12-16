"""Fail-first regression and attack-witness tests for Batch 54P-non-wo
(#3333, #3334, #3335, #3336, #3338, #3339).

Covers:
  - #3333 [P1] (`subject_access_text_keys.py`): RFC 5322 CFWS comment stripping
    inside `_extract_email_from_angle_inner`, quote-aware + quote-blind `<...>`
    pairing (preventing inner quoted `>` truncation), obsolete `@route:`
    source-route stripping, and pre-/post-angle bare token scanning.
  - #3334 [P1] (`subject_access_text_keys.py`): `_is_valid_strict_ulabel` /
    `_is_valid_strict_alabel` rejecting confusable/casefold-divergent (`U+0345`)
    and cross-script `Mn`/`Mc` marks (`U+0591` on `ü`), plus Latin clicks
    (`U+01C0`/`U+01C3`), Lisu (`U+A4D0..U+A4F7`), and Armenian (`h/n/o/u/g`)
    ASCII confusables.
  - #3336 [P1] (`subject_access_text_keys.py`): `mailto:` loose extractors
    scanning quoted local-part prefixes before `"@domain` split on `,`/`;`/`#`/`"`
    for complete embedded `@` email addresses with zero false positives on
    benign quoted locals like `"alice,smith"@example.org`.
  - #3338 [P2] (`subject_access_text_keys.py`): reject `Zl` (`U+2028`) and `Zp`
    (`U+2029`) in `IdentityKeySet._validate_key_entry`, admit leading `(+CC)`
    international phone prefixes, and demote zero-padded 4-octet dotted quads
    in `_is_ipv4_dotted_quad`.
  - #3335 [P1] (`window.py`): exact `datetime` + single-call pinned `utcoffset`
    UTC materialization in `window_at`, and single `REPEATABLE READ READ ONLY`
    `_read_snapshot` transaction lifecycle in `assemble_window`.
  - #3339 [P2] (`api/body_limit.py`): bounded empty `http.request` chunk cap in
    both `RequestBodyLimitMiddleware.limited_receive()` and `read_bounded_body()`.

Zero database dependency; fictional data only (`@example.org`, `@example.edu`,
dialable fictional numbers assembled at runtime).
"""
from __future__ import annotations

import asyncio
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone, tzinfo
import json
import pathlib
import sys
import time
import unittest
from unittest.mock import MagicMock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi import FastAPI, Request  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine import subject_access_text_keys as tk  # noqa: E402
from packages.spine import window as win_mod  # noqa: E402
from packages.spine.api import body_limit  # noqa: E402


def _asm(*parts: str) -> str:
    """Assemble test phone / numeric spellings at runtime to keep source lint-clean."""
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


class Defect3333AngleCFWSRouteAndBareTokenTests(unittest.TestCase):
    """[P1] #3333: angle CFWS comments, quoted `>`, `@route:`, and bare tokens."""

    def test_cfws_comments_stripped_inside_unclosed_and_multi_angle_spans(self) -> None:
        cases = [
            ('"Unclosed <victim(comment)@example.org>', ("victim@example.org",)),
            (
                "Bob <first@example.org> <victim(comment)@example.org>",
                ("first@example.org", "victim@example.org"),
            ),
            (
                '"Unclosed <victim@(nested (c))example.org>',
                ("victim@example.org",),
            ),
            (
                "Bob <first@example.org> <(lead)victim@example.(tail)org>",
                ("first@example.org", "victim@example.org"),
            ),
        ]
        for raw_em, expected in cases:
            with self.subTest(raw_em=raw_em):
                strict, loose = tk.extract_email_keys(raw_em)
                self.assertEqual(strict, frozenset())
                tk.IdentityKeySet.from_key_pairs([(strict, loose)])
                for em in expected:
                    self.assertIn(("email", em), loose)

    def test_cfws_comment_inside_mailto_to_query_param(self) -> None:
        for uri in (
            'mailto:alice@example.org?to="Unclosed <victim(comment)@example.org>',
            "mailto:alice@example.org?to=Bob <first@example.org> <victim(comment)@example.org>",
        ):
            with self.subTest(uri=uri):
                strict, loose = tk.extract_uri_keys(uri)
                self.assertEqual(strict, frozenset())
                self.assertIn(("email", "alice@example.org"), loose)
                self.assertIn(("email", "victim@example.org"), loose)
                self.assertIn(("uri", "mailto:victim@example.org"), loose)

    def test_quoted_gt_inside_angle_not_truncated(self) -> None:
        cases = [
            ('"Unclosed <"a > b"@example.org>', "a > b@example.org"),
            ('Bob <first@example.org> <"a > b"@example.org>', "a > b@example.org"),
            ('Alice "x < y" <"a > b"@example.org>', "a > b@example.org"),
            ('"Unclosed <"a \\"> b"@example.org>', 'a "> b@example.org'),
        ]
        for raw_em, expected_em in cases:
            with self.subTest(raw_em=raw_em):
                strict, loose = tk.extract_email_keys(raw_em)
                self.assertEqual(strict, frozenset())
                self.assertIn(("email", expected_em), loose)
                tk.IdentityKeySet.from_key_pairs([(strict, loose)])

    def test_obsolete_rfc5322_source_route_stripped_in_loose_mode(self) -> None:
        cases = [
            "Alice <@relay.example.org:victim@example.org>",
            "<@relay.example.org:victim@example.org>",
            "Alice <@r1.example.org,@r2.example.org:victim@example.org>",
            '"Unclosed <@relay.example.org:victim(c)@example.org>',
            'Alice <@relay.example.org:"a > b"@example.org>',
        ]
        expected_targets = [
            "victim@example.org",
            "victim@example.org",
            "victim@example.org",
            "victim@example.org",
            "a > b@example.org",
        ]
        for raw_em, target in zip(cases, expected_targets, strict=True):
            with self.subTest(raw_em=raw_em):
                strict, loose = tk.extract_email_keys(raw_em)
                self.assertEqual(strict, frozenset())
                self.assertIn(("email", target), loose)
                tk.IdentityKeySet.from_key_pairs([(strict, loose)])

    def test_leading_and_trailing_bare_tokens_not_dropped_by_angle_early_return(self) -> None:
        cases = [
            (
                "victim@example.org <other@example.org>",
                ("victim@example.org", "other@example.org"),
            ),
            (
                "<other@example.org> victim@example.org",
                ("victim@example.org", "other@example.org"),
            ),
            (
                "first@example.org <mid@example.org> tail@example.org",
                ("first@example.org", "mid@example.org", "tail@example.org"),
            ),
            (
                '"victim@example.org" <other@example.org>',
                ("victim@example.org", "other@example.org"),
            ),
            # Attacker [P1-1] repros: unclosed `<` or unclosed `"` before/after `<...>`.
            (
                "Foo <bar victim@example.org <other@example.org>",
                ("victim@example.org", "other@example.org"),
            ),
            (
                '"Unclosed victim@example.org <other@example.org>',
                ("victim@example.org", "other@example.org"),
            ),
            (
                '<other@example.org> "unclosed victim@example.org',
                ("victim@example.org", "other@example.org"),
            ),
        ]
        for raw_em, expected in cases:
            with self.subTest(raw_em=raw_em):
                strict, loose = tk.extract_email_keys(raw_em)
                self.assertEqual(strict, frozenset())
                for em in expected:
                    self.assertIn(("email", em), loose)
                tk.IdentityKeySet.from_key_pairs([(strict, loose)])

        # Well-formed quoted local before `<...>` must not emit spurious tail token.
        _, l_quoted = tk.extract_email_keys('"a > b"@example.org <other@example.org>')
        self.assertIn(("email", "a > b@example.org"), l_quoted)
        self.assertIn(("email", "other@example.org"), l_quoted)
        self.assertNotIn(("email", "b@example.org"), l_quoted)

    def test_comments_with_gt_inside_angle_and_quoted_local_domain_comments(self) -> None:
        # Attacker [P1-2] repros: `>` inside CFWS comment & comments inside quoted-local domain.
        cases = [
            (
                "Bob <first@example.org> <victim(a > b)@example.org>",
                ("first@example.org", "victim@example.org"),
            ),
            (
                '"Unclosed <victim(a > b)@example.org>',
                ("victim@example.org",),
            ),
            (
                '<"a > b"@example.(comment)org>',
                ("a > b@example.org",),
            ),
            (
                '<"alice smith"@example.(comment)org>',
                ("alice smith@example.org",),
            ),
            (
                '"alice smith"@example.(comment)org',
                ("alice smith@example.org",),
            ),
        ]
        for raw_em, expected in cases:
            with self.subTest(raw_em=raw_em):
                strict, loose = tk.extract_email_keys(raw_em)
                self.assertEqual(strict, frozenset())
                for em in expected:
                    self.assertIn(("email", em), loose)
                tk.IdentityKeySet.from_key_pairs([(strict, loose)])

    def test_angle_and_comment_scanners_stay_linear_on_adversarial_inputs(self) -> None:
        for payload in (
            '<"' * 5000,
            "(" * 5000,
            "<(" * 5000,
            'a@b ' + "<(" * 2500 + ">",
        ):
            with self.subTest(prefix=payload[:12]):
                t0 = time.perf_counter()
                tk._extract_all_angle_addrs_loose(payload)
                tk._extract_bare_tokens_outside_angles_loose(payload)
                elapsed_ms = (time.perf_counter() - t0) * 1000.0
                self.assertLess(elapsed_ms, 50.0, f"ReDoS / superlinear scan: {elapsed_ms:.1f}ms")

    def test_w63_blocks_disclosure_for_3333_evasions(self) -> None:
        evasions = [
            '"Unclosed <victim(comment)@example.org>',
            'Alice <@relay.example.org:victim@example.org>',
            "victim@example.org <other@example.org>",
        ]
        for raw in evasions:
            with self.subTest(raw=raw):
                self.assertFalse(
                    _w63_is_allowed(["victim@example.org"], [raw], "victim@example.org")
                )


class Defect3334StrictULabelAndConfusablesTests(unittest.TestCase):
    """[P1] #3334: Mn/Mc script/casefold/confusable gates and click/Lisu/Armenian confusables."""

    def test_strict_ulabel_rejects_confusable_casefold_divergent_and_cross_script_marks(self) -> None:
        # U+0345 (COMBINING GREEK YPOGEGRAMMENI): RFC 5892 DISALLOWED, casefold()=='ι', in _PRE_CONFUSABLE.
        # U+0591 (HEBREW ACCENT ETNAHTA): cross-script Mn on Latin ü.
        # U+093E (DEVANAGARI VOWEL SIGN AA): cross-script Mc on Latin ü.
        bad_ulabels = [
            "\u00fc\u0345",       # ü + U+0345
            "\u03b1\u0345",       # α + U+0345 (if NFC stays uncomposed or via A-label)
            "\u03b2\u0345",       # β + U+0345 (NFC-stable!)
            "\u00fc\u0591",       # ü + Hebrew U+0591
            "\u00fc\u093e",       # ü + Devanagari Mc U+093E
            "\u00fc\u0e31",       # ü + Thai Mn U+0E31
            "\u043f\u043e\u0447\u0442\u0430\u0591",  # Cyrillic + Hebrew mark
        ]
        for u in bad_ulabels:
            with self.subTest(u=repr(u)):
                self.assertFalse(tk._is_valid_strict_ulabel(u))
                albl = "xn--" + u.encode("punycode").decode("ascii").lower()
                self.assertFalse(tk._is_valid_strict_alabel(albl))
                s_u, _ = tk.extract_email_keys(f"alice@{u}.example.org")
                self.assertEqual(s_u, frozenset())
                s_a, _ = tk.extract_email_keys(f"alice@{albl}.example.org")
                self.assertEqual(s_a, frozenset())

    def test_legitimate_same_script_indic_and_thai_marks_stay_strict(self) -> None:
        # Devanagari `भारत` (contains Mc `ा` U+093E on Devanagari base `भ`)
        # and `परीक्षा` (contains Mn/Mc Devanagari marks).
        for u in ("\u092d\u093e\u0930\u0924", "\u092a\u0930\u0940\u0915\u094d\u0937\u093e", "m\u00fcnchen"):
            with self.subTest(u=u):
                self.assertTrue(tk._is_valid_strict_ulabel(u))
                albl = "xn--" + u.encode("punycode").decode("ascii").lower()
                self.assertTrue(tk._is_valid_strict_alabel(albl))

    def test_latin_clicks_lisu_and_armenian_confusables(self) -> None:
        # Latin dental click U+01C0 (`ǀ`) -> `l`, never strict.
        s_click, l_click = tk.extract_email_keys("alice@paypa\u01c0.example.org")
        self.assertEqual(s_click, frozenset())
        self.assertIn(("email", "alice@paypal.example.org"), l_click)
        albl_click = "xn--" + "paypa\u01c0".encode("punycode").decode("ascii").lower()
        s_click_a, l_click_a = tk.extract_email_keys(f"alice@{albl_click}.example.org")
        self.assertEqual(s_click_a, frozenset())
        self.assertIn(("email", "alice@paypal.example.org"), l_click_a)

        # Latin retroflex click U+01C3 (`ǃ`) excluded from strict U-labels & folded to `!`.
        self.assertFalse(tk._is_valid_strict_ulabel("m\u00fc\u01c3"))
        self.assertFalse(tk._is_valid_strict_ulabel("m\u00fc\u01c0"))
        self.assertEqual(tk.fold_text("\u01c3"), "!")
        self.assertEqual(tk.fold_text("paypa\u01c0"), "paypal")

        # Lisu `ꓐꓮꓠꓗ` (U+A4D0 U+A4EE U+A4E0 U+A4D7) -> `bank`, never strict.
        lisu_bank = "\ua4d0\ua4ee\ua4e0\ua4d7"
        self.assertEqual(tk.fold_text(lisu_bank), "bank")
        self.assertFalse(tk._is_valid_strict_ulabel(lisu_bank))
        s_lisu, l_lisu = tk.extract_email_keys(f"alice@{lisu_bank}.example.org")
        self.assertEqual(s_lisu, frozenset())
        self.assertIn(("email", "alice@bank.example.org"), l_lisu)
        # Every code point in Lisu U+A4D0..U+A4F7 must be excluded from strict U-labels.
        for cp in range(0xA4D0, 0xA4F8):
            self.assertFalse(tk._is_valid_strict_ulabel(chr(cp)), f"U+{cp:04X} leaked into strict")

        # Armenian h/n/o/u/g lookalikes: U+0570 հ, U+0578 ո, U+0585 օ, U+057D ս, U+0581 ց.
        arm_spoof = "\u0570\u0578\u0585\u057d\u0581"
        self.assertEqual(tk.fold_text(arm_spoof), "hnoug")
        self.assertFalse(tk._is_valid_strict_ulabel(arm_spoof))
        s_arm, l_arm = tk.extract_email_keys(f"alice@{arm_spoof}.example.org")
        self.assertEqual(s_arm, frozenset())
        self.assertIn(("email", "alice@hnoug.example.org"), l_arm)
        # Uppercase Armenian lookalikes casefold to the same ASCII targets.
        self.assertEqual(tk.fold_text("\u0540\u0548\u0555\u054d\u0551"), "hnoug")

        # W6-3 recall: spoofing own domain with U+01C0 must block disclosure when implicated.
        self.assertFalse(
            _w63_is_allowed(
                ["alice@paypal.example.org"],
                ["alice@paypa\u01c0.example.org"],
                "alice@paypal.example.org",
            )
        )


class Defect3336MailtoQuotedLocalEmbeddedEmailTests(unittest.TestCase):
    """[P1] #3336: `mailto:` loose extraction inside `_QUOTED_EMAIL_RE` local-parts."""

    def test_recovers_embedded_emails_from_quoted_local_parts(self) -> None:
        cases = [
            (
                'mailto:"a\\"b,victim@example.org"@example.org',
                ("victim@example.org",),
            ),
            (
                'mailto:"alice@example.org,victim@example.org"@evil.example.org',
                ("alice@example.org", "victim@example.org"),
            ),
            (
                'mailto:"a#victim@example.org"@example.org',
                ("victim@example.org",),
            ),
            (
                'mailto:"a;victim@example.org"@example.org',
                ("victim@example.org",),
            ),
            (
                'mailto:"a\\"victim@example.org"@example.org',
                ("victim@example.org",),
            ),
            (
                'mailto:alice@example.org?to="a\\"b,victim@example.org"@example.org',
                ("alice@example.org", "victim@example.org"),
            ),
            (
                'mailto:alice@example.org?cc="a#victim@example.org"@example.org',
                ("alice@example.org", "victim@example.org"),
            ),
            # Attacker [P1-3] repros: whitespace-separated embedded emails in quoted local-parts.
            (
                'mailto:"a\\"b victim@example.org"@example.org',
                ("victim@example.org",),
            ),
            (
                'mailto:"note victim@example.org"@attacker.example.org',
                ("victim@example.org",),
            ),
        ]
        for uri, expected_emails in cases:
            with self.subTest(uri=uri):
                strict, loose = tk.extract_uri_keys(uri)
                tk.IdentityKeySet.from_key_pairs([(strict, loose)])
                for em in expected_emails:
                    self.assertIn(("email", em), loose)
                    self.assertIn(("uri", f"mailto:{em}"), loose)

    def test_zero_false_positives_on_benign_quoted_local_with_delims(self) -> None:
        for uri, expected_em, forbidden_em in (
            ('mailto:"alice,smith"@example.org', "alice,smith@example.org", "smith@example.org"),
            ('mailto:"alice;smith"@example.org', "alice;smith@example.org", "smith@example.org"),
            ('mailto:"alice#smith"@example.org', "alice#smith@example.org", "smith@example.org"),
            ('mailto:"alice smith"@example.org', "alice smith@example.org", "smith@example.org"),
        ):
            with self.subTest(uri=uri):
                strict, loose = tk.extract_uri_keys(uri)
                self.assertIn(("email", expected_em), loose)
                self.assertNotIn(("email", forbidden_em), loose)
                self.assertNotIn(("uri", f"mailto:{forbidden_em}"), loose)
                self.assertLessEqual(strict, loose)
        # Benign comma-containing quoted local stays strict.
        s_comma, _ = tk.extract_uri_keys('mailto:"alice,smith"@example.org')
        self.assertIn(("email", "alice,smith@example.org"), s_comma)


class Defect3338LineSepParenPlusAndZeroPaddedIPv4Tests(unittest.TestCase):
    """[P2] #3338: Zl/Zp rejection, `(+CC)` phones, and zero-padded IPv4 quads."""

    def test_identity_key_set_rejects_zl_and_zp_separators(self) -> None:
        for bad_val in ("alice\u2028bob@example.org", "alice\u2029bob@example.org"):
            with self.subTest(bad_val=repr(bad_val)):
                with self.assertRaises(ValueError):
                    tk.IdentityKeySet(
                        strict_keys=frozenset(),
                        loose_keys=frozenset({("email", bad_val)}),
                    )

    def test_parenthesized_international_prefix_phone_keys(self) -> None:
        ph_us = _asm("(+1) ", "201-", "555-", "0151")
        s_us, l_us = tk.parse_phone_keys(ph_us)
        exp_e164 = _asm("1", "201", "555", "0151")
        self.assertEqual(s_us, frozenset({("phone_e164", exp_e164)}))
        self.assertIn(("phone_e164", exp_e164), l_us)
        self.assertIn(("phone_nat", _asm("201", "555", "0151")), l_us)

        ph_uk = _asm("(+44) ", "20 ", "7946 ", "0151")
        s_uk, l_uk = tk.parse_phone_keys(ph_uk)
        self.assertEqual(s_uk, frozenset({("phone_e164", _asm("44", "20", "7946", "0151"))}))
        self.assertIn(("phone_e164", _asm("44", "20", "7946", "0151")), l_uk)

        ph_trunk = _asm("(+44) ", "(0)20 ", "7946 ", "0151")
        s_tr, l_tr = tk.parse_phone_keys(ph_trunk)
        self.assertEqual(s_tr, frozenset())
        self.assertIn(("phone_e164", _asm("44", "20", "7946", "0151")), l_tr)

        # Malformed (+0) or mid-string (+1) must fail closed.
        self.assertEqual(tk.parse_phone_keys(_asm("(+0) ", "201-", "555-", "0151")), (frozenset(), frozenset()))
        self.assertEqual(tk.parse_phone_keys(_asm("201 ", "(+1) ", "555-", "0151")), (frozenset(), frozenset()))

    def test_zero_padded_ipv4_dotted_quad_demotes_out_of_strict_keys(self) -> None:
        for ip in (
            _asm("192.", "168.", "01.", "1"),
            _asm("127.", "000.", "000.", "001"),
            _asm("010.", "000.", "000.", "001"),
        ):
            with self.subTest(ip=ip):
                self.assertTrue(tk._is_ipv4_dotted_quad(ip))
                strict, loose = tk.parse_phone_keys(ip)
                self.assertEqual(strict, frozenset())
                self.assertTrue(loose)  # Loose recall preserved while strict demoted.


_DEFAULT_POLICY = object()


class _FakeConnForWindow:
    """Offline psycopg-shaped connection test double with explicit TransactionStatus."""

    def __init__(
        self,
        *,
        tx_status: TransactionStatus,
        autocommit: bool = False,
        closed: bool = False,
        broken: bool = False,
        tz_name: str | None = "America/New_York",
        policy: object = _DEFAULT_POLICY,
    ) -> None:
        self.autocommit = autocommit
        self.closed = closed
        self.broken = broken
        self.info = type("_Info", (), {"transaction_status": tx_status})()
        self.tz_name = tz_name
        self.policy = (
            {"open_local": "08:00", "close_local": "18:00", "days": "weekdays"}
            if policy is _DEFAULT_POLICY
            else policy
        )
        self.sql_log: list[str] = []
        self.tx_entered = 0
        self.tx_exited = 0
        self._last_result = None

    @contextmanager
    def transaction(self):
        self.tx_entered += 1
        prev = self.info.transaction_status
        self.info.transaction_status = TransactionStatus.INTRANS
        try:
            yield
        finally:
            self.tx_exited += 1
            self.info.transaction_status = prev

    @contextmanager
    def cursor(self):
        conn = self

        class _Cur:
            def execute(self, sql, params=None):
                conn.sql_log.append(sql)
                if "FROM spine.tenants" in sql:
                    conn._last_result = (conn.tz_name,) if conn.tz_name is not None else (None,)
                elif "FROM spine.send_policy" in sql:
                    conn._last_result = (conn.policy,) if conn.policy is not None else None
                else:
                    conn._last_result = None

            def fetchone(self):
                return conn._last_result

        yield _Cur()


class Defect3335WindowAtAndReadSnapshotTests(unittest.TestCase):
    """[P1] #3335: `window_at` exact datetime / pinned utcoffset and `_read_snapshot`."""

    def _assemble_offline(self):
        conn = _FakeConnForWindow(tx_status=TransactionStatus.IDLE, autocommit=False)
        window_at, reason = win_mod.assemble_window(
            conn, tenant_id="00000000-0000-4000-8000-0000000000f3"
        )
        self.assertIsNone(reason)
        return window_at, conn

    def test_window_at_rejects_datetime_subclass_window_flip(self) -> None:
        window_at, _ = self._assemble_offline()

        class EvilDatetime(datetime):
            def astimezone(self, tz=None):
                # Tries to flip Saturday after_hours into Wednesday noon business_hours.
                return datetime(2026, 9, 2, 12, 0, tzinfo=tz)

        evil = EvilDatetime(2026, 9, 5, 16, 0, tzinfo=timezone.utc)
        with self.assertRaises(ValueError):
            window_at(evil)

    def test_window_at_pins_utcoffset_once_and_blocks_tzinfo_toctou(self) -> None:
        window_at, _ = self._assemble_offline()

        class FlippingTz(tzinfo):
            def __init__(self) -> None:
                self.calls = 0

            def utcoffset(self, dt):
                self.calls += 1
                if self.calls == 1:
                    return timedelta(0)
                # Second call would return None (host clock fallback) or flipped offset!
                return None

            def dst(self, dt):
                return timedelta(0)

            def tzname(self, dt):
                return "FLIP"

        tz_obj = FlippingTz()
        # 2026-09-02 12:00 UTC = 08:00 America/New_York (EDT) -> business_hours.
        now = datetime(2026, 9, 2, 12, 0, tzinfo=tz_obj)
        self.assertEqual(window_at(now), "business_hours")
        self.assertEqual(tz_obj.calls, 1, "utcoffset() must be pinned with exactly one call")

    def test_window_at_rejects_none_subclass_and_out_of_range_utcoffset(self) -> None:
        window_at, _ = self._assemble_offline()

        class BadOffsetTz(tzinfo):
            def __init__(self, ret) -> None:
                self._ret = ret

            def utcoffset(self, dt):
                return self._ret

            def dst(self, dt):
                return timedelta(0)

        class SubTimedelta(timedelta):
            pass

        for bad_ret in (None, SubTimedelta(0), timedelta(hours=24), timedelta(hours=-24)):
            with self.subTest(bad_ret=repr(bad_ret)):
                now = datetime(2026, 9, 2, 12, 0, tzinfo=BadOffsetTz(bad_ret))
                with self.assertRaises(ValueError):
                    window_at(now)

        # Overflow at datetime.min + positive offset must raise ValueError, not OverflowError.
        near_min = datetime(1, 1, 1, 0, 30, tzinfo=timezone(timedelta(hours=5)))
        with self.assertRaises(ValueError):
            window_at(near_min)

    def test_assemble_window_wraps_idle_reads_in_repeatable_read_readonly_snapshot(self) -> None:
        for autocommit in (False, True):
            with self.subTest(autocommit=autocommit):
                conn = _FakeConnForWindow(
                    tx_status=TransactionStatus.IDLE, autocommit=autocommit
                )
                w, reason = win_mod.assemble_window(
                    conn, tenant_id="00000000-0000-4000-8000-0000000000f3"
                )
                self.assertIsNone(reason)
                self.assertIsNotNone(w)
                self.assertEqual(conn.tx_entered, 1)
                self.assertEqual(conn.tx_exited, 1)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                self.assertTrue(
                    any("REPEATABLE READ READ ONLY" in s for s in conn.sql_log),
                    conn.sql_log,
                )

        # Early-return unconfigured paths (missing tz or missing policy) must still close tx cleanly.
        for kwargs, needle in (
            ({"tz_name": None}, "no timezone"),
            ({"policy": None}, "no ratified campus_window"),
        ):
            with self.subTest(early_return=kwargs):
                conn = _FakeConnForWindow(
                    tx_status=TransactionStatus.IDLE, autocommit=False, **kwargs
                )
                w, reason = win_mod.assemble_window(
                    conn, tenant_id="00000000-0000-4000-8000-0000000000f3"
                )
                self.assertIsNone(w)
                self.assertIn(needle, reason)
                self.assertEqual(conn.tx_entered, 1)
                self.assertEqual(conn.tx_exited, 1)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_assemble_window_preserves_caller_intrans_and_fails_closed_on_bad_states(self) -> None:
        conn_tx = _FakeConnForWindow(tx_status=TransactionStatus.INTRANS)
        w, reason = win_mod.assemble_window(
            conn_tx, tenant_id="00000000-0000-4000-8000-0000000000f3"
        )
        self.assertIsNone(reason)
        self.assertIsNotNone(w)
        self.assertEqual(conn_tx.tx_entered, 0)
        self.assertFalse(any("REPEATABLE READ" in s for s in conn_tx.sql_log))

        for bad_status in (
            TransactionStatus.INERROR,
            TransactionStatus.ACTIVE,
            TransactionStatus.UNKNOWN,
        ):
            with self.subTest(bad_status=bad_status):
                bad_conn = _FakeConnForWindow(tx_status=bad_status)
                with self.assertRaises(RuntimeError):
                    win_mod.assemble_window(
                        bad_conn, tenant_id="00000000-0000-4000-8000-0000000000f3"
                    )
                self.assertEqual(bad_conn.sql_log, [])

        for flag in ("closed", "broken"):
            with self.subTest(flag=flag):
                bad_conn = _FakeConnForWindow(
                    tx_status=TransactionStatus.IDLE, **{flag: True}
                )
                with self.assertRaises(RuntimeError):
                    win_mod.assemble_window(
                        bad_conn, tenant_id="00000000-0000-4000-8000-0000000000f3"
                    )
                self.assertEqual(bad_conn.sql_log, [])

    def test_assemble_window_is_magicmock_safe(self) -> None:
        mock_conn = MagicMock()
        cur = mock_conn.cursor.return_value.__enter__.return_value
        cur.fetchone.side_effect = [
            ("America/New_York",),
            ({"open_local": "08:00", "close_local": "18:00", "days": "weekdays"},),
        ]
        w, reason = win_mod.assemble_window(
            mock_conn, tenant_id="00000000-0000-4000-8000-0000000000f3"
        )
        self.assertIsNone(reason)
        self.assertIsNotNone(w)
        self.assertEqual(
            w(datetime(2026, 9, 2, 12, 0, tzinfo=timezone.utc)), "business_hours"
        )


def _drive_asgi_messages(
    asgi_app,
    messages: list[dict],
    *,
    path: str = "/echo",
) -> tuple[int, bytes, int]:
    idx = 0
    calls = 0

    async def receive():
        nonlocal idx, calls
        calls += 1
        if idx < len(messages):
            msg = messages[idx]
            idx += 1
            return msg
        return {"type": "http.request", "body": b"", "more_body": False}

    status = 0
    body_parts: list[bytes] = []

    async def send(msg):
        nonlocal status
        if msg["type"] == "http.response.start":
            status = msg["status"]
        elif msg["type"] == "http.response.body":
            body_parts.append(msg.get("body", b""))

    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "POST",
        "scheme": "http",
        "path": path,
        "raw_path": path.encode("ascii"),
        "root_path": "",
        "query_string": b"",
        "headers": [(b"content-type", b"application/json")],
        "client": ("127.0.0.1", 50000),
        "server": ("example.edu", 80),
    }
    asyncio.run(asgi_app(scope, receive, send))
    return status, b"".join(body_parts), calls


class Defect3339EmptyChunkSpinTests(unittest.TestCase):
    """[P2] #3339: bounded empty `http.request` chunk cap in middleware & read_bounded_body."""

    def _build_fastapi_app(self, *, with_middleware: bool):
        app = FastAPI()

        @app.post("/echo")
        async def echo(req: Request):
            raw = await body_limit.read_bounded_body(req, max_bytes=1024)
            return {"size": len(raw)}

        @app.post("/stream")
        async def raw_body(req: Request):
            raw = await req.body()
            return {"size": len(raw)}

        if with_middleware:
            return body_limit.RequestBodyLimitMiddleware(app)
        return app

    def test_middleware_aborts_5000_empty_chunks_without_spinning(self) -> None:
        app = self._build_fastapi_app(with_middleware=True)
        flood = [{"type": "http.request", "body": b"", "more_body": True}] * 5000 + [
            {"type": "http.request", "body": b"{}", "more_body": False}
        ]
        status, raw, calls = _drive_asgi_messages(app, flood, path="/stream")
        self.assertIn(status, (400, 413), raw)
        self.assertLess(calls, 100, f"middleware spun for {calls} receive() calls")

        # Also verify raw ASGI app (no FastAPI exception handler) gets clean JSON error.
        async def raw_asgi(scope, receive, send):
            while True:
                msg = await receive()
                if not msg.get("more_body", False):
                    break
            await send({"type": "http.response.start", "status": 200, "headers": []})
            await send({"type": "http.response.body", "body": b"ok"})

        mw = body_limit.RequestBodyLimitMiddleware(raw_asgi)
        raw_status, raw_body, raw_calls = _drive_asgi_messages(mw, flood, path="/raw")
        self.assertEqual(raw_status, 400, raw_body)
        self.assertLess(raw_calls, 100)
        self.assertEqual(
            json.loads(raw_body), {"detail": body_limit.TOO_MANY_EMPTY_CHUNKS_DETAIL}
        )

    def test_read_bounded_body_aborts_5000_empty_chunks_standalone(self) -> None:
        app = self._build_fastapi_app(with_middleware=False)
        flood = [{"type": "http.request", "body": b"", "more_body": True}] * 5000 + [
            {"type": "http.request", "body": b"{}", "more_body": False}
        ]
        status, raw, calls = _drive_asgi_messages(app, flood, path="/echo")
        self.assertIn(status, (400, 413), raw)
        self.assertLess(calls, 100, f"read_bounded_body spun for {calls} receive() calls")

    def test_alternating_1byte_and_empty_chunks_capped(self) -> None:
        app = self._build_fastapi_app(with_middleware=True)
        # 20 non-empty bytes interleaved with 10 empty chunks each -> 200 empty chunks total.
        messages: list[dict] = []
        for _ in range(20):
            messages.append({"type": "http.request", "body": b"a", "more_body": True})
            for _ in range(10):
                messages.append({"type": "http.request", "body": b"", "more_body": True})
        messages.append({"type": "http.request", "body": b"", "more_body": False})
        status, raw, calls = _drive_asgi_messages(app, messages, path="/stream")
        self.assertIn(status, (400, 413), raw)
        self.assertLess(calls, 120)

    def test_normal_streaming_body_with_trailing_empty_chunks_passes(self) -> None:
        msgs = [
            {"type": "http.request", "body": b'{"ok":', "more_body": True},
            {"type": "http.request", "body": b"", "more_body": True},
            {"type": "http.request", "body": b"true}", "more_body": True},
            {"type": "http.request", "body": b"", "more_body": True},
            {"type": "http.request", "body": b"", "more_body": False},
        ]
        for with_mw, path in ((True, "/stream"), (True, "/echo"), (False, "/echo")):
            with self.subTest(with_mw=with_mw, path=path):
                app = self._build_fastapi_app(with_middleware=with_mw)
                status, raw, _calls = _drive_asgi_messages(app, msgs, path=path)
                self.assertEqual(status, 200, raw)
                self.assertEqual(json.loads(raw), {"size": 11})

    def test_read_bounded_body_caps_direct_mock_stream_empty_chunks(self) -> None:
        class _SpinStreamReq:
            scope = {"headers": []}

            async def stream(self):
                for _ in range(5000):
                    yield b""

        with self.assertRaises(body_limit.HTTPException) as ctx:
            asyncio.run(body_limit.read_bounded_body(_SpinStreamReq(), max_bytes=1024))
        self.assertIn(ctx.exception.status_code, (400, 413))


if __name__ == "__main__":
    unittest.main()
