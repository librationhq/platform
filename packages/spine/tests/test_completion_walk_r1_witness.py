"""Zero-database witnesses for the completion walk's #812 step R1 guard
(`walk_case.check_refused_page`).
"""
import unittest

from packages.spine.api import receipt_door as door
from packages.spine.tests import walk_case as case


class RefusedPageGuardTests(unittest.TestCase):
    """Step R1 (#812): `check_refused_page` accepts the product's minimal
    refusal shell and rejects every markup, comment, attribute, end-tag, EOF,
    and entity-encoded leak channel."""

    def setUp(self):
        self.base = door.refused_page()
        self.secrets = (
            "00000000-0000-4000-8000-0000000000aa",
            "A" * 43,
            case.PLACE,
            case.AFTER_HOURS_ROLE,
            case.MEMBER,
        )

    def test_unmodified_refused_page_passes(self):
        self.assertEqual(
            case.check_refused_page(self.base, secrets=self.secrets), [])

    def test_end_tag_payload_smuggling_is_rejected(self):
        cases = [
            ("closing p", self.base.replace(
                "</p>", '</p data-status="Your report is closed. The fix held.">', 1)),
            ("closing html", self.base.replace(
                "</html>", '</html card="card-1" state="closed_verified">')),
            ("closing small", self.base.replace(
                "</small>", '</small status="closed_verified">')),
            ("closing body", self.base.replace(
                "</body>", f'</body place="{case.PLACE}">')),
            ("closing h1", self.base.replace(
                "</h1>", '</h1 leak="routed">')),
            ("closing title", self.base.replace(
                "</title>", '</title secret="yes">')),
            ("whitespace in closing tag", self.base.replace(
                "</p>", "</p >", 1)),
        ]
        for label, html_text in cases:
            with self.subTest(label=label):
                self.assertTrue(
                    case.check_refused_page(html_text, secrets=self.secrets),
                    f"end-tag smuggling passed: {label}")

    def test_trailing_unclosed_eof_tags_are_rejected(self):
        for label, suffix in (
            ("unclosed start tag", '<p data-status="closed_verified"'),
            ("unclosed end tag", "</closed"),
            ("trailing open angle", "<"),
        ):
            with self.subTest(label=label):
                self.assertTrue(
                    case.check_refused_page(
                        self.base + suffix, secrets=self.secrets),
                    f"EOF trailing fragment passed: {label}")

    def test_stray_duplicate_empty_and_missing_tags_are_rejected(self):
        cases = [
            ("stray </p>", self.base.replace("</body>", "</p></body>")),
            ("duplicate <meta charset>", self.base.replace(
                "<meta charset=utf-8>",
                "<meta charset=utf-8><meta charset=utf-8>")),
            ("empty <small> outside <p>", self.base.replace(
                "</body>", "<small></small></body>")),
            ("missing </p>", self.base.replace("</p>", "", 1)),
            ("self-closing <p/>", self.base.replace("</body>", "<p/></body>")),
            ("junk in start tag", self.base.replace("<p>", "<p / >", 1)),
            ("split <p>", self.base.replace(
                "Check that the whole link",
                "</p><p>Check that the whole link")),
            ("merged <p> and <h1>", self.base.replace(
                "</p><h1>Report status</h1><p>", " Report status ")),
            ("<h1> changed to <p>", self.base.replace(
                "<h1>Report status</h1>", "<p>Report status</p>")),
        ]
        for label, html_text in cases:
            with self.subTest(label=label):
                self.assertTrue(
                    case.check_refused_page(html_text, secrets=self.secrets),
                    f"structural anomaly passed: {label}")

    def test_comments_attributes_extra_tags_and_entities_are_rejected(self):
        status = case.SEATED_ROUTED.replace("{place}", case.PLACE).replace(
            "{owner role}", case.AFTER_HOURS_ROLE)
        cases = [
            ("html comment", self.base.replace(
                "</body>", f"<!-- {status} --></body>")),
            ("unclosed comment", self.base.replace(
                "</body>", f"<!-- {status}</body>")),
            ("data attr", self.base.replace(
                "<p>", f'<p data-status="{status}">', 1)),
            ("meta status", self.base.replace(
                "<title>", f'<meta name="status" content="{status}"><title>')),
            ("aria-label", self.base.replace(
                "<h1>", f'<h1 aria-label="{status}">')),
            ("input value", self.base.replace(
                "</body>", f'<input type="hidden" value="{status}"></body>')),
            ("entity-encoded secret", self.base.replace(
                "</body>", "<!-- &#65;spen west door opener --></body>")),
            ("script src", self.base.replace(
                "</body>", '<script src="https://example.edu/x.js"></script></body>')),
            ("body style leak", self.base.replace(
                "overflow-wrap:anywhere",
                "overflow-wrap:anywhere;--x:&#65;spen west door opener")),
        ]
        for label, html_text in cases:
            with self.subTest(label=label):
                self.assertTrue(
                    case.check_refused_page(html_text, secrets=self.secrets),
                    f"leak vector passed: {label}")
